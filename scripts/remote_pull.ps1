# remote_pull.ps1 — 从远程库(容器,如 docker exec)拉公司事实，UTF-8 安全落盘。
# 全部连接信息与库路径走环境变量（见 references/config-registry.md）：
#   SSH_HOST / SSH_USER / SSH_PASS / SSH_CONTAINER / SSH_DB / SSH_STATE_DIR
# 用法：
#   $env:SSH_PASS="***"; $env:SSH_HOST="..."; $env:SSH_USER="..."; $env:SSH_CONTAINER="..."; $env:SSH_DB="/path/in/container/market.duckdb"
#   pwsh -NoProfile -File remote_pull.ps1 -Symbols "SH601318,SZ000001" -Out C:\tmp\pa.json
# 产物：{ "<SYM>": {series, top10, natural_float, liquidity}, ... }
param(
  [Parameter(Mandatory=$true)][string]$Symbols,
  [Parameter(Mandatory=$true)][string]$Out,
  [string]$HostName = $env:SSH_HOST,
  [string]$User = $env:SSH_USER,
  [string]$Container = $env:SSH_CONTAINER,
  [string]$DbPath = $env:SSH_DB,
  [string]$PassEnv = "SSH_PASS",
  [string]$StateDir = $(if($env:SSH_STATE_DIR){$env:SSH_STATE_DIR}else{"/tmp"})
)
$ErrorActionPreference = "Stop"
if ([string]::IsNullOrEmpty($HostName)) { throw "SSH_HOST 未设置（远程主机）" }
if ([string]::IsNullOrEmpty($User)) { throw "SSH_USER 未设置" }
if ([string]::IsNullOrEmpty($Container)) { throw "SSH_CONTAINER 未设置（库所在容器名）" }
if ([string]::IsNullOrEmpty($DbPath)) { throw "SSH_DB 未设置（容器内行情库绝对路径）" }
Import-Module Posh-SSH -ErrorAction Stop
$pwPlain = [Environment]::GetEnvironmentVariable($PassEnv)
if ([string]::IsNullOrEmpty($pwPlain)) { throw "环境变量 $PassEnv 未设置（远程密码）" }
$pw = ConvertTo-SecureString $pwPlain -AsPlainText -Force
$cred = New-Object System.Management.Automation.PSCredential($User, $pw)
$s = New-SSHSession -ComputerName $HostName -Credential $cred -AcceptKey -ConnectionTimeout 10

$symList = ($Symbols -split ",") | ForEach-Object { $_.Trim().ToUpper() } | Where-Object { $_ }
$symJson = ($symList | ConvertTo-Json -Compress)
if ($symList.Count -eq 1) { $symJson = "[$symJson]" }

$py = @'
import duckdb,json,sys,os
syms=json.loads(sys.argv[1])
c=duckdb.connect(os.environ["DB_PATH"], read_only=True)
t={r[0] for r in c.execute("SELECT table_name FROM information_schema.tables").fetchall()}
out={}
for sym in syms:
    o={}
    ser=[]
    for y in range(2019,2027):
        row={"y":y}
        p=c.execute("SELECT raw_close FROM daily_bars WHERE symbol=? AND strftime(date,'%Y')=? ORDER BY date DESC LIMIT 1",[sym,str(y)]).fetchone()
        if p and p[0]: row["px"]=round(p[0],2)
        v=c.execute("SELECT pe_ttm,pb,dv_ttm FROM valuation_daily WHERE symbol=? AND strftime(trade_date,'%Y')=? ORDER BY trade_date DESC LIMIT 1",[sym,str(y)]).fetchone()
        if v: row.update(pe=round(v[0],1) if v[0] else None,pb=v[1],dv=v[2])
        f=c.execute("SELECT round(revenue/1e8,1),round(n_income_attr_p/1e8,1) FROM finance_income WHERE symbol=? AND report_type='1' AND strftime(end_date,'%Y')=? AND strftime(end_date,'%m')='12' LIMIT 1",[sym,str(y)]).fetchone()
        if f: row.update(rev=f[0],np=f[1])
        if len(row)>1: ser.append(row)
    o["series"]=ser
    if "top10_holders" in t:
        ed=c.execute("SELECT max(end_date) FROM top10_holders WHERE symbol=?",[sym]).fetchone()[0]
        if ed: o["top10"]={"end_date":str(ed),"rows":[{"name":r[0],"ratio":r[1],"type":r[2]} for r in c.execute("SELECT holder_name,hold_ratio,holder_type FROM top10_holders WHERE symbol=? AND end_date=? ORDER BY hold_ratio DESC NULLS LAST",[sym,ed]).fetchall()]}
    if "top10_floatholders" in t:
        edf=c.execute("SELECT max(end_date) FROM top10_floatholders WHERE symbol=?",[sym]).fetchone()[0]
        if edf: o["natural_float"]=[{"name":r[0],"ratio":r[2]} for r in c.execute("SELECT holder_name,holder_type,hold_ratio FROM top10_floatholders WHERE symbol=? AND end_date=?",[sym,edf]).fetchall() if "自然人" in (r[1] or "")]
    liq=c.execute("""SELECT round(avg(amount)/1e8,2),round(avg(turnover_rate),3),round(max(circ_mv)/1e4,0)
      FROM (SELECT d.amount,v.turnover_rate,v.circ_mv FROM daily_bars d JOIN valuation_daily v
      ON d.symbol=v.symbol AND d.date=v.trade_date WHERE d.symbol=? ORDER BY d.date DESC LIMIT 120) x""",[sym]).fetchone()
    if liq: o["liquidity"]={"avg_amount_yi":liq[0],"avg_turnover":liq[1],"circ_mv_yi":liq[2]}
    out[sym]=o
json.dump(out,open(os.path.join(os.environ.get("PULL_DIR","/tmp"),"_pull.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("WROTE")
'@
$b64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($py))
$cmd = "echo $b64 | base64 -d | docker exec -i -e PULL_DIR=$StateDir -e DB_PATH=$DbPath $Container python - '$symJson'"
try {
  $r = Invoke-SSHCommand -SessionId $s.SessionId -Command $cmd -TimeOut 120
  if ($r.Output -notmatch "WROTE") { throw "远端执行失败: $($r.Error -join ';')" }
  $stamp = Get-Date -Format "yyyyMMddHHmmss"
  $remote = "$StateDir/_pull_$stamp.json"
  Invoke-SSHCommand -SessionId $s.SessionId -Command "cp $StateDir/_pull.json $remote" -TimeOut 30 | Out-Null
  New-Item -ItemType Directory -Force -Path (Split-Path $Out) | Out-Null
  Get-SCPItem -ComputerName $HostName -Credential $cred -AcceptKey -Path $remote -Destination (Split-Path $Out) -PathType File -ConnectionTimeout 10 | Out-Null
  $dl = Join-Path (Split-Path $Out) (Split-Path $remote -Leaf)
  Move-Item -Force $dl $Out
  Write-Output "OK -> $Out"
} finally {
  Remove-SSHSession -SessionId $s.SessionId | Out-Null
}
