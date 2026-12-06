#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent_tools.py — P7 工具聚合：服务端数据源代理 + 报告渲染（DESIGN §4.4.2）。

能力：
  render_report(dossier_json, out_name?)  dossier → 自包含 report.html（复用 skill 模板/校验）
  market_query(symbol, table?, start?, end?)  行情库只读代理（MARKET_DB，agent 零 SSH）
  search_web(query, n?)  搜索引擎代理（CCTV REST，key 服务端持有）
  enterprise_query(kind, search_key)  快查/企查查代理（key 服务端持有，agent 侧永不接触密钥）

设计约束（§4.4.3）：
  - 所有密钥只经环境变量/用户配置读取，绝不出现在工具返回/日志；
  - 外部 API 失败一律回退：搜索→空列表+提示，企业查→未配说明，行情→空表；
  - 无任何第三方依赖，只用标准库 + 项目已有模块。
"""
from __future__ import annotations

import base64
import copy
import json
import os
import sys
from pathlib import Path
import re
import time
import urllib.error
import urllib.request

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE / "scripts"))

try:
    from ds_config import secret
except Exception:  # noqa: BLE001 —— 技能目录外的独立运行也允许
    def secret(name: str) -> str | None:
        return os.environ.get(name)

# ────────────────────────────── render_report ──────────────────────────────

_TEMPLATE_DIR = Path(__file__).resolve().parent / "skills" / "company-background-investigation" / "assets"


def _load_template(name: str) -> str:
    return (_TEMPLATE_DIR / name).read_text(encoding="utf-8")


def render_report_html(dossier: dict) -> str:
    """dossier dict → 自包含 report.html 字符串（不落盘，Db 返回给 agent）。"""
    from validate_dossier import validate_dossier
    report = validate_dossier(dossier, base_dir=".")
    if not report["ok"]:
        raise ValueError(json.dumps({"stage": "validate", "errors": report["errors"]},
                                     ensure_ascii=False))
    embedded = copy.deepcopy(dossier)
    assets_dir = _TEMPLATE_DIR
    template = _load_template("report.html")
    css = _load_template("report.css")
    javascript = _load_template("report.js")
    payload = json.dumps(embedded, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    payload = (payload.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
                      .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))
    replacements = {"__DOSSIER_JSON__": payload, "__DOSSIER_CSS__": css, "__DOSSIER_JS__": javascript}
    for token in replacements:
        if template.count(token) != 1:
            raise ValueError(f"模板占位符 {token} 必须恰好出现一次")
    if re.search(r"</\s*style", css, re.I) or re.search(r"</\s*script", javascript, re.I):
        raise ValueError("CSS/JS 模板含结束标签，不能安全内联")
    pattern = re.compile("|".join(re.escape(t) for t in replacements))
    return pattern.sub(lambda m: replacements[m.group(0)], template), report


# ────────────────────────────── market_query ──────────────────────────────


def _market_con():
    import duckdb
    db = secret("MARKET_DB")
    if not db or not os.path.exists(db):
        return None
    return duckdb.connect(db, read_only=True)


def _norm_sym(symbol: str) -> str:
    """归一为行情库格式：'600519'→'SH600519'，'SZ000005'→'SZ000005'。"""
    s = symbol.strip().upper().replace(".SH", "").replace(".SZ", "").replace(".BJ", "")
    if s.startswith(("SH", "SZ", "BJ")):
        return s
    if s.isdigit() and len(s) == 6:
        return ("SH" if s[0] in "69" else "SZ") + s
    return s


def market_query(symbol: str, table: str = "daily_bars", start: str = "", end: str = "") -> dict:
    """本地行情库只读代理。table 白名单：daily_bars/valuation_daily/top10_holders。"""
    whitelist = {"daily_bars", "valuation_daily", "top10_holders"}
    if table not in whitelist:
        return {"ok": False, "error": f"table 须为 {sorted(whitelist)}"}
    if not symbol or symbol.upper() in ("SH", "SZ", "BJ"):
        return {"ok": False, "error": "symbol 为空"}
    con = _market_con()
    if con is None:
        return {"ok": False, "error": "MARKET_DB 未配置或不存在"}
    try:
        cols = {r[0] for r in con.execute(f"DESCRIBE {table}").fetchall()}
        if "symbol" not in cols:
            return {"ok": False, "error": f"表 {table} 无 symbol 列"}
        sym = _norm_sym(symbol)
        date_col = "date" if "date" in cols else ("trade_date" if "trade_date" in cols else None)
        sql = f"SELECT * FROM {table} WHERE symbol=?"
        params = [sym]
        if start and date_col:
            sql += f" AND {date_col}>=?"
            params.append(start)
        if end and date_col:
            sql += f" AND {date_col}<=?"
            params.append(end)
        sql += " LIMIT 2000"
        rows = con.execute(sql, params).fetchall()
        names = [d[0] for d in con.description]
        return {"ok": True, "symbol": sym, "table": table, "count": len(rows),
                "columns": names, "rows": [dict(zip(names, r)) for r in rows]}
    except Exception as exc:  # noqa: BLE001 —— 返回可读错误而非崩溃
        return {"ok": False, "error": str(exc)[:300]}
    finally:
        con.close()


# ────────────────────────────── search_web ──────────────────────────────


def _cctv_get(path: str, params: dict) -> dict | None:
    """CCTV REST GET，Bearer 鉴权，key 服务端持有。失败返回 None。"""
    key = secret("CCTV_KEY") or os.environ.get("CCTV_KEY")
    if not key:
        return None
    import urllib.parse
    qs = urllib.parse.urlencode(params)
    url = "https://api.cctv.mba" + path + ("?" + qs if qs else "")
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + key})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:  # noqa: BLE001 —— 网络失败由调用方降级
        return None


def search_web(query: str, n: int = 5) -> dict:
    """搜索引擎代理：CCTV REST /search（key 服务端持有）。"""
    data = _cctv_get("/search", {"q": query, "max_results": n} if False else {"q": query})
    if not data or not data.get("results"):
        return {"ok": False, "provider": "cctv", "results": [],
                "note": "CCTV 未配置、限流或未命中"}
    results = [{"title": it.get("title", ""), "url": it.get("url", ""),
                "snippet": (it.get("snippet") or "")[:300]} for it in data["results"][:n]]
    return {"ok": True, "provider": "cctv", "query": query, "count": len(results),
            "results": results}


# ────────────────────────────── tdx_query ──────────────────────────────

_TDX_TOOLS = {"market_data", "snapshot", "sector_list", "sector_stocks",
              "stock_list", "formula_zb", "formula_xg", "calendar"}


def tdx_query(tool: str, args: dict | None = None) -> dict:
    """tdx-tq HTTP bridge 代理（实时行情，宿主通达信终端）。
    端点由 TDX_BRIDGE_URL 提供（容器内默认 host.docker.internal:18765）。
    代码格式用后缀（如 600519.SH），与 bridge stock_list 返回一致。"""
    if tool not in _TDX_TOOLS:
        return {"ok": False, "error": f"tool 须为 {sorted(_TDX_TOOLS)}"}
    base = (secret("TDX_BRIDGE_URL") or os.environ.get("TDX_BRIDGE_URL")
            or "http://127.0.0.1:18765").rstrip("/")
    req = urllib.request.Request(
        base + "/tools/" + tool,
        data=json.dumps(args or {}).encode(),
        method="POST", headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception as exc:  # noqa: BLE001 —— bridge 不可达时降级提示
        if tool == "tools":
            pass
        return {"ok": False, "error": f"tdx bridge 不可达（{base}）: {exc}"[:300]}


# ────────────────────────────── gupiao_query（NAS 行情 API） ──────────────────────────────

_GUPIAO_TOKEN = {"tok": None, "exp": 0.0}


def _gupiao_login(base: str, user: str, pw: str) -> None:
    data = json.dumps({"username": user, "password": pw}).encode()
    req = urllib.request.Request(base + "/api/auth/login", data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        j = json.loads(r.read().decode("utf-8", "replace"))
    _GUPIAO_TOKEN["tok"] = j.get("token")
    _GUPIAO_TOKEN["exp"] = float(j.get("expires_at") or (time.time() + 3600))


def gupiao_query(path: str, params: dict | None = None) -> dict:
    """NAS gupiao-core 行情 API 代理（容器直连，无需搬 30GB 库）。
    path: 相对路径，如 engine/kline/SH600519、engine/valuation/SH600519、
          engine/stock/SH600519、data/freshness、data/northbound …
    仅放行 engine/ 与 data/ 前缀；服务端登录后 Bearer 转发，凭据只在服务端。"""
    import urllib.parse
    import urllib.error
    base = (secret("GUPIAO_BASE_URL") or os.environ.get("GUPIAO_BASE_URL") or "").rstrip("/")
    if not base:
        return {"ok": False, "error": "GUPIAO_BASE_URL 未配置（NAS gupiao-core 地址）"}
    user = secret("GUPIAO_USER") or os.environ.get("GUPIAO_USER") or "admin"
    pw = secret("GUPIAO_PASS") or os.environ.get("GUPIAO_PASS")
    if not pw:
        return {"ok": False, "error": "GUPIAO_PASS 未配置"}
    path = path.strip().lstrip("/")
    if not (path.startswith("engine/") or path.startswith("data/")):
        return {"ok": False, "error": "path 须以 engine/ 或 data/ 开头"}
    if not _GUPIAO_TOKEN["tok"] or time.time() >= _GUPIAO_TOKEN["exp"] - 30:
        try:
            _gupiao_login(base, user, pw)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": f"gupiao 登录失败（{base}）: {exc}"[:250]}
    url = base + "/api/" + path + ("?" + urllib.parse.urlencode(params or {}) if params else "")

    def _get():
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + str(_GUPIAO_TOKEN["tok"])})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    try:
        return _get()
    except urllib.error.HTTPError as exc:
        if exc.code == 401:  # 会话过期，重登一次
            try:
                _gupiao_login(base, user, pw)
                return _get()
            except Exception as exc2:  # noqa: BLE001
                return {"ok": False, "error": f"gupiao 重登失败: {exc2}"[:200]}
        return {"ok": False, "error": f"gupiao API HTTP {exc.code}"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"gupiao API 不可达（{base}）: {exc}"[:250]}


# ────────────────────────────── 远程 MCP 代理（context7 / deepwiki） ──────────────────────────────

import ssl as _ssl
_SSL_CTX = _ssl.create_default_context()


def _remote_mcp_call(url: str, tool: str | None, args: dict, auth_token: str | None = None) -> dict:
    """最小 MCP-over-HTTP 客户端：initialize → initialized → tools/call（tool=None 时 tools/list）。
    auth_token 非空则以 Bearer 鉴权（如爱企查 MCP）。"""
    def post(method: str, params: dict, sid: str = ""):
        hd = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if auth_token:
            hd["Authorization"] = "Bearer " + auth_token
        if sid:
            hd["Mcp-Session-Id"] = sid
        req = urllib.request.Request(
            url, method="POST",
            data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
            headers=hd)
        with urllib.request.urlopen(req, timeout=40, context=_SSL_CTX) as r:
            return r.headers.get("Mcp-Session-Id"), r.read().decode("utf-8", "replace")

    def parse(b: str):
        t = b.strip()
        if t.startswith("{"):
            return json.loads(t)
        out = []
        for ln in b.splitlines():
            if ln.startswith("data:"):
                try:
                    out.append(json.loads(ln[5:].strip()))
                except Exception:
                    pass
        return out[-1] if out else None

    try:
        sid, _ = post("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                     "clientInfo": {"name": "dossier-lake", "version": "1"}})
        post("notifications/initialized", {}, sid)
        if tool is None:  # 列工具
            _, body = post("tools/list", {}, sid)
            r = parse(body)
            if not r:
                return {"ok": False, "error": "远程 MCP 无响应"}
            if "error" in r:
                return {"ok": False, "error": str(r["error"])[:200]}
            tools = r.get("result", {}).get("tools", [])
            return {"ok": True, "count": len(tools),
                    "tools": [{"name": t.get("name"), "desc": (t.get("description") or "")[:100]}
                              for t in tools]}
        _, body = post("tools/call", {"name": tool, "arguments": args}, sid)
        r = parse(body)
        if not r:
            return {"ok": False, "error": "远程 MCP 无响应"}
        if "error" in r:
            return {"ok": False, "error": str(r["error"])[:200]}
        res = r.get("result", {})
        texts = [c.get("text", "") for c in res.get("content", []) if c.get("type") == "text"]
        return {"ok": not res.get("isError", False), "text": "\n".join(texts)[:8000]}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"远程 MCP 调用失败（{url}）: {exc}"[:250]}


def context7_query(tool: str, args_json: str = "{}") -> dict:
    """Context7 MCP：库/框架文档检索。tool: resolve-library-id / query-docs。"""
    if tool not in ("resolve-library-id", "query-docs"):
        return {"ok": False, "error": "tool 须为 resolve-library-id 或 query-docs"}
    try:
        args = json.loads(args_json) if args_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"args_json 解析失败: {exc}"}
    url = (secret("CONTEXT7_URL") or os.environ.get("CONTEXT7_URL") or "https://mcp.context7.com/mcp")
    return _remote_mcp_call(url, tool, args)


def deepwiki_query(tool: str, args_json: str = "{}") -> dict:
    """DeepWiki MCP：GitHub 仓库 wiki 问答。tool: read_wiki_structure / read_wiki_contents / ask_wiki_question。"""
    if tool not in ("ask_wiki_question", "read_wiki_contents", "read_wiki_structure"):
        return {"ok": False, "error": "tool 须为 ask_wiki_question/read_wiki_contents/read_wiki_structure"}
    try:
        args = json.loads(args_json) if args_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"args_json 解析失败: {exc}"}
    url = (secret("DEEPWIKI_URL") or os.environ.get("DEEPWIKI_URL") or "https://mcp.deepwiki.com/mcp")
    return _remote_mcp_call(url, tool, args)


# ────────────────────────────── aqc_query（爱企查企业数据 MCP） ──────────────────────────────

_AQC_SERVERS = {"company", "risk", "ipr", "operation", "executives", "common"}


def aqc_query(server: str, tool: str, args_json: str = "{}") -> dict:
    """爱企查企业数据 MCP（一手商业源，Bearer AQC_API_KEY）。
    server: company(工商/股东/对外投资) / risk(司法/失信/执行/限高) /
            ipr(商标/专利/ICP/软著) / operation(品牌/荣誉/许可) /
            executives(高管个人维度) / common(地区/行业)
    tool: 该 server 的工具体名；传 "__list__" 列出该 server 全部工具。
    args_json: 工具参数 JSON。"""
    key = secret("AQC_API_KEY") or os.environ.get("AQC_API_KEY")
    if not key:
        return {"ok": False, "error": "AQC_API_KEY 未配置"}
    if server not in _AQC_SERVERS:
        return {"ok": False, "error": "server 须为 " + "/".join(sorted(_AQC_SERVERS))}
    url = "https://agent.aiqicha.com/mcp/aqc-" + server
    if tool in ("__list__", "list", ""):
        return _remote_mcp_call(url, None, {}, auth_token=key)
    try:
        args = json.loads(args_json) if args_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"args_json 解析失败: {exc}"}
    return _remote_mcp_call(url, tool, args, auth_token=key)


# ────────────────────────────── fengniao_query（风鸟 Riskbird 企业查询） ──────────────────────────────

_FN_BASE_DEFAULT = "https://m.riskbird.com/prod-qbb-api"

# tool_id → dataDimension 的 version 参数（风鸟维度编码）
_FN_DIMENSIONS = {
    "biz_basic_info": "B1", "biz_shareholders": "B2", "biz_executives": "B3",
    "biz_investments": "B4", "biz_changes": "B5",
    "risk_executed": "C2", "risk_dishonest": "C3", "risk_limit_consumption": "C4",
    "risk_abnormal_operation": "D1", "risk_serious_illegal": "D2",
    "risk_admin_penalty": "D11",
}


def fengniao_query(tool: str, args_json: str = "{}") -> dict:
    """风鸟（Riskbird）企业查询 REST 代理，key 服务端持有（FN_API_KEY）。
    先 biz_fuzzy_search{"key"} 取 entid（主体消歧后再继续），
    再按维度 tool{"entid"} 查询：工商/股东/董监高/对外投资/变更/被执行/失信/限高/经营异常/严重违法/行政处罚。"""
    key = secret("FN_API_KEY") or os.environ.get("FN_API_KEY")
    if not key:
        return {"ok": False, "error": "FN_API_KEY 未配置"}
    if tool == "biz_fuzzy_search":
        path, required, allowed = "/skills/searchHint", ["key"], {"key"}
    elif tool in _FN_DIMENSIONS:
        path, required = "/skills/dataDimension", ["entid"]
        allowed = {"entid"}
    else:
        return {"ok": False, "error": "tool 须为 biz_fuzzy_search 或 " + "/".join(sorted(_FN_DIMENSIONS))}
    try:
        args = json.loads(args_json) if args_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"args_json 解析失败: {exc}"}
    if not isinstance(args, dict):
        return {"ok": False, "error": "args_json 根必须是对象"}
    missing = [k for k in required if not str(args.get(k) or "").strip()]
    if missing:
        return {"ok": False, "error": f"缺少参数 {','.join(missing)}"}

    import urllib.parse
    base = (secret("FN_API_BASE_URL") or os.environ.get("FN_API_BASE_URL")
            or _FN_BASE_DEFAULT).rstrip("/")
    q = {"apikey": key}
    if tool in _FN_DIMENSIONS:
        q["version"] = _FN_DIMENSIONS[tool]
    q.update({k: str(args[k]) for k in allowed if args.get(k) is not None})
    url = base + path + "?" + urllib.parse.urlencode(q)
    try:
        with urllib.request.urlopen(url, timeout=25) as r:
            body = json.loads(r.read().decode("utf-8", "replace"))
    except Exception as exc:  # noqa: BLE001 —— 网络/限流失败统一降级为错误说明
        msg = str(exc).replace(key, "***")  # 异常文本可能带 URL，抹掉 apikey
        return {"ok": False, "provider": "fengniao", "tool": tool,
                "error": f"{type(exc).__name__}: {msg}"[:200]}
    ok = str(body.get("code")) in ("0", "20000") or bool(body.get("success"))
    return {"ok": ok, "provider": "fengniao", "tool": tool,
            "code": body.get("code"), "msg": body.get("msg", ""), "data": body.get("data")}


# ────────────────────────────── cha88_query（88查 sidecar，无头 Chrome） ──────────────────────────────


def cha88_query(q: str, timeout: int = 120) -> dict:
    """88查（compose 服务 cha88，sidecar 无头 Chrome）：企业检索 + 企业卡片 + AI 概览。
    登录（手机号+验证码 或 微信扫码）见 http://<宿主>:8866/login 登录页，登录态存 data/88cha-profile 卷；
    未登录也能查基础信息。"""
    base = (secret("CHA88_URL") or os.environ.get("CHA88_URL") or "http://cha88:8866").rstrip("/")
    body = json.dumps({"q": q}).encode("utf-8")
    req = urllib.request.Request(base + "/query", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return {"ok": False, "error": f"88cha HTTP {exc.code}"}
    except Exception as exc:  # noqa: BLE001 —— sidecar 未起/超时统一降级
        return {"ok": False, "error": f"88cha sidecar 不可达: {type(exc).__name__}"}


# ────────────────────────────── cninfo_query（巨潮公告/定期报告） ──────────────────────────────

_CNINFO_CAT = {
    "年报": "category_ndbg_szsh", "半年报": "category_bndbg_szsh",
    "一季报": "category_yjdbg_szsh", "三季报": "category_sjdbg_szsh",
    "分红": "category_fxts_szsh", "业绩预告": "category_yjygjxz_szsh",
}


_CNINFO_STOCKLIST_URL = "http://www.cninfo.com.cn/new/data/szse_stock.json"


def _cninfo_db():
    """cninfo 专用缓存库（独立文件，research_mcp 独占读写，不碰共享 fact 库，避免跨进程锁冲突）。"""
    import duckdb
    base = secret("RESEARCH_DB") or os.environ.get("RESEARCH_DB") or "research.duckdb"
    cache_path = os.path.join(os.path.dirname(base) or ".", "cninfo_cache.duckdb")
    return duckdb.connect(cache_path)


def _cninfo_ensure_orgmap(con) -> None:
    """一次性下载巨潮股票清单(code→真实 orgId) 落本地库，30 天刷新（改掉不可靠的拼码规则）。"""
    con.execute("CREATE TABLE IF NOT EXISTS cninfo_orgid("
                "code VARCHAR PRIMARY KEY, org_id VARCHAR, name VARCHAR, synced_at TIMESTAMP)")
    try:
        n = con.execute("SELECT count(*) FROM cninfo_orgid").fetchone()[0]
        stale = con.execute("SELECT count(*) FROM cninfo_orgid "
                            "WHERE synced_at < now() - INTERVAL 30 DAY").fetchone()[0]
    except Exception:  # noqa: BLE001
        n, stale = 0, 0
    if n > 0 and stale == 0:
        return
    req = urllib.request.Request(_CNINFO_STOCKLIST_URL,
        headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json",
                 "Referer": "https://www.cninfo.com.cn/"})
    d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace"))
    lst = d.get("stockList") if isinstance(d, dict) else d
    rows = [(x.get("code"), x.get("orgId"), x.get("zwjc"))
            for x in (lst or []) if x.get("code") and x.get("orgId")]
    if rows:
        con.executemany("INSERT OR REPLACE INTO cninfo_orgid(code,org_id,name,synced_at) "
                        "VALUES (?,?,?,now())", rows)


def _cninfo_resolve(con, code: str):
    c = code.strip().upper().replace(".SH", "").replace(".SZ", "").replace(".BJ", "")
    org = None
    if con is not None:
        try:
            row = con.execute("SELECT org_id FROM cninfo_orgid WHERE code=?", [c]).fetchone()
            org = row[0] if row else None
        except Exception:  # noqa: BLE001
            org = None
    if not org:  # 兜底（仅少数恰好等于拼码的股票有效）
        org = ("gssh0" + c) if c.startswith("6") else ("gssz0" + c)
    column = "sse" if c.startswith("6") else "szse"
    return c, org, column


def _cninfo_cache_get(con, code, kind, ttl_hours=24):
    con.execute("CREATE TABLE IF NOT EXISTS cninfo_cache("
                "code VARCHAR, kind VARCHAR, payload TEXT, fetched_at TIMESTAMP, PRIMARY KEY(code,kind))")
    row = con.execute("SELECT payload, fetched_at FROM cninfo_cache WHERE code=? AND kind=?",
                      [code, kind]).fetchone()
    if not row:
        return None
    import datetime as _dt
    try:
        age = (_dt.datetime.now() - row[1]).total_seconds()
    except Exception:  # noqa: BLE001
        return None
    return json.loads(row[0]) if age < ttl_hours * 3600 else None


def _cninfo_cache_put(con, code, kind, obj) -> None:
    con.execute("CREATE TABLE IF NOT EXISTS cninfo_cache("
                "code VARCHAR, kind VARCHAR, payload TEXT, fetched_at TIMESTAMP, PRIMARY KEY(code,kind))")
    con.execute("INSERT OR REPLACE INTO cninfo_cache VALUES (?,?,?,now())",
                [code, kind, json.dumps(obj, ensure_ascii=False)])


_CNINFO_NATURE = re.compile(r"(国有法人|境内非国有法人|境内自然人|境外法人|境外自然人|自然人|未知|其他)")
_CNINFO_HEADER = re.compile(r"(股东名称|股东性质|持股数量|持股比例|持股比|质押|冻结|限售|报告期末|股份状态|"
                            r"持有有|件股份|数量|状态|标记|情况|单位|总数|表决权|出借|不含|持有)")
_CNINFO_NOISE = re.compile(r"(季度报告|半年度报告|年度报告|第?\s*\d+\s*[/／]\s*\d+|\d{4}年|^\d+$)")


def _cninfo_query(stock_param: str, column: str, cat_code: str, page: int = 1,
                  page_size: int = 20, searchkey: str = "") -> list:
    import urllib.parse
    form = {
        "pageNum": str(page), "pageSize": str(page_size), "column": column, "tabName": "fulltext",
        "plate": "", "stock": stock_param, "searchkey": searchkey, "secid": "", "category": cat_code,
        "trade": "", "seDate": "", "sortName": "", "sortType": "", "isHLtitle": "true",
    }
    c6 = stock_param.split(",", 1)[0]
    req = urllib.request.Request(
        "http://www.cninfo.com.cn/new/hisAnnouncement/query",
        data=urllib.parse.urlencode(form).encode(), method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                 "User-Agent": "Mozilla/5.0", "Accept": "application/json",
                 "Referer": f"https://www.cninfo.com.cn/new/disclosure/stock?stockCode={c6}"})
    with urllib.request.urlopen(req, timeout=25) as r:
        d = json.loads(r.read().decode("utf-8", "replace"))
    return d.get("announcements") or []


def _cninfo_split_share_ratio(nums: list) -> tuple[str, str]:
    """自适应列序：比例是含小数点且 <100 的百分比，其余为持股数量。"""
    if not nums:
        return "", ""
    if len(nums) == 1:
        v = nums[0]
        return ("", v) if ("." in v and float(v.replace(",", "")) < 100) else (v, "")

    def is_pct(x: str) -> bool:
        return "." in x and float(x.replace(",", "")) < 100

    a, b = nums[0], nums[1]
    if is_pct(a) and not is_pct(b):
        return b, a
    return a, b


def _parse_holders(text: str) -> list:
    """从定期报告 PDF 文本解析「前十名股东持股情况」表（规则解析，无需模型）。"""
    starts = [text.find(k) for k in ("前十名股东", "前 10 名股东", "前10名股东")]
    starts = [s for s in starts if s >= 0]
    if not starts:
        return []
    st = min(starts)
    ends = [text.find(k, st + 8) for k in ("前十名无限售条件股东", "前 10 名无限售条件股东",
                                           "上述股东关联关系", "上述股东")]
    ends = [e for e in ends if e > st]
    seg = text[st:(min(ends) if ends else st + 4000)]
    lines = [ln.strip() for ln in seg.splitlines() if ln.strip()]
    holders: list = []
    buf: list = []
    for ln in lines:
        m = _CNINFO_NATURE.search(ln)
        if m:
            raw = _CNINFO_HEADER.sub("", "".join(buf) + ln[:m.start()])
            name = re.sub(r"\s+", "", raw)
            rest = ln[m.start():]
            nums = re.findall(r"[\d,]+\.?\d*", rest)
            shares, ratio = _cninfo_split_share_ratio(nums)
            if len(name) >= 2:
                holders.append({"name": name, "nature": m.group(1),
                                "shares": shares, "ratio": ratio})
            buf = []
        else:
            if _CNINFO_HEADER.search(ln) or _CNINFO_NOISE.search(ln):
                buf = []
            else:
                buf.append(ln)
    return holders[:10]


def cninfo_query(tool: str, args_json: str = "{}") -> dict:
    """巨潮资讯（cninfo）——股东明细等的一手披露源。
    tool:
      announcements: args {code, category?(年报/半年报/一季报/三季报/分红/业绩预告),
                     keyword?(质押/回购/减持/担保/诉讼…全文检索), page?, page_size?}
                     → 公告列表 title/date/pdf_url
      holders:       args {code} → 自动取最新定期报告 PDF，规则解析「前十名股东」→
                     {report_title, report_date, total_holders(股东户数), holders:[...]}
      northbound:    args {code} → 同上解析，取「香港中央结算有限公司」行（=北向持股，
                     HKSCC 经沪深股通），{report_date, total_holders, northbound:{shares,ratio}}"""
    try:
        args = json.loads(args_json) if args_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"args_json 解析失败: {exc}"}
    code = str(args.get("code", "")).strip()
    if not code:
        return {"ok": False, "error": "缺少 code"}
    refresh = bool(args.get("refresh"))
    con = None
    try:
        con = _cninfo_db()
        _cninfo_ensure_orgmap(con)
        c6, org, column = _cninfo_resolve(con, code)

        if tool == "announcements":
            cat = args.get("category", "")
            cat_code = _CNINFO_CAT.get(cat, cat if str(cat).startswith("category_") else "")
            kw = str(args.get("keyword", "")).strip()
            anns = _cninfo_query(f"{c6},{org}", column, cat_code,
                                 args.get("page", 1), args.get("page_size", 20), kw)
            import datetime as _dt
            out = []
            for a in anns:
                ts = a.get("announcementTime")
                date = _dt.datetime.fromtimestamp(ts / 1000).strftime("%Y-%m-%d") if ts else ""
                adj = a.get("adjunctUrl", "")
                title = re.sub(r"</?em>", "", a.get("announcementTitle", ""))
                out.append({"title": title, "date": date,
                            "pdf_url": ("https://static.cninfo.com.cn/" + adj) if adj else ""})
            return {"ok": True, "code": c6, "keyword": kw, "count": len(out), "announcements": out}

        if tool in ("holders", "northbound"):
            if not refresh:
                cached = _cninfo_cache_get(con, c6, tool)
                if cached is not None:
                    cached["cached"] = True
                    return cached
            anns = _cninfo_query(f"{c6},{org}", column, "", 1, 50)
            cands = []
            for a in anns:
                t = a.get("announcementTitle", "")
                if any(k in t for k in ("季度报告", "半年度报告", "年度报告")) \
                        and "摘要" not in t and "英文" not in t:
                    cands.append((a.get("announcementTime", 0), a))
            if not cands:
                return {"ok": False, "error": "未找到该司定期报告"}
            cands.sort(key=lambda x: x[0], reverse=True)
            ts, a0 = cands[0]
            title = a0.get("announcementTitle", "")
            pdf = "https://static.cninfo.com.cn/" + a0.get("adjunctUrl", "")
            import datetime as _dt
            report_date = _dt.datetime.fromtimestamp(ts / 1000).strftime("%Y-%m-%d") if ts else ""
            try:
                from pypdf import PdfReader
            except Exception:  # noqa: BLE001
                return {"ok": False, "error": "服务端缺 pypdf，无法解析 PDF"}
            import tempfile
            tmp = os.path.join(tempfile.gettempdir(), f"cn_{c6}.pdf")
            urllib.request.urlretrieve(pdf, tmp)
            try:
                text = "\n".join((pg.extract_text() or "") for pg in PdfReader(tmp).pages)
            finally:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            hs = _parse_holders(text)
            m_cnt = re.search(r"(?:普通股)?股东总数[^0-9]{0,12}([\d,]+)", text)
            total_holders = m_cnt.group(1) if m_cnt else ""
            if tool == "holders":
                result = {"ok": True, "code": c6, "report_title": title, "report_date": report_date,
                          "pdf_url": pdf, "total_holders": total_holders,
                          "count": len(hs), "holders": hs}
            else:
                nb = next((h for h in hs if "香港中央结算" in h["name"]), None)
                result = {"ok": True, "code": c6, "report_title": title, "report_date": report_date,
                          "pdf_url": pdf, "total_holders": total_holders, "northbound": nb,
                          "note": ("香港中央结算=北向持股(HKSCC 经沪深股通)，取自定期报告原文，独立于东财"
                                   if nb else "北向未进入该司前十名股东（占比小或已退出）")}
            _cninfo_cache_put(con, c6, tool, result)
            return result

        return {"ok": False, "error": "tool 须为 announcements / holders / northbound"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"cninfo 查询失败: {exc}"[:250]}
    finally:
        if con is not None:
            try:
                con.close()
            except Exception:  # noqa: BLE001
                pass


# ────────────────────────────── fund_query（公募基金季报十大重仓） ──────────────────────────────

def _fund_ann(query_stock: str = "", searchkey: str = "", page_size: int = 40) -> list:
    import urllib.parse
    form = {"pageNum": "1", "pageSize": str(page_size), "column": "fund", "tabName": "fulltext",
            "plate": "fund", "stock": query_stock, "searchkey": searchkey, "secid": "",
            "category": "", "trade": "", "seDate": "", "sortName": "", "sortType": "", "isHLtitle": "true"}
    req = urllib.request.Request(
        "http://www.cninfo.com.cn/new/hisAnnouncement/query",
        data=urllib.parse.urlencode(form).encode(), method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                 "User-Agent": "Mozilla/5.0", "Accept": "application/json",
                 "Referer": "https://www.cninfo.com.cn/"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8", "replace")).get("announcements") or []


def _parse_fund_holdings(text: str) -> list:
    """解析基金季报「前十名股票投资明细」表：序号 代码 名称 数量 公允价值 占净值比例。"""
    idx = None
    for m in re.finditer("股票代码", text):
        seg = text[m.start():m.start() + 80]
        if "数量" in seg and "公允价值" in seg:
            idx = m.start()
            break
    if idx is None:
        return []
    rows = []
    for ln in text[idx:].splitlines():
        ln = ln.strip()
        m = re.match(r"^(\d{1,3})\s+(\d{6})\s+(\S+)\s+([\d,]+)\s+([\d,]+\.\d+)\s+([\d.]+)$", ln)
        if m:
            rows.append({"code": m.group(2), "name": re.sub(r"\s+", "", m.group(3)),
                         "qty": m.group(4), "value": m.group(5), "ratio": m.group(6)})
            if len(rows) >= 10:
                break
        elif rows and not re.match(r"^\d", ln):
            break
    return rows


def fund_query(tool: str, args_json: str = "{}") -> dict:
    """公募基金定期报告（季报/年报）十大重仓股——巨潮一手。
    tool:
      search:   args {keyword(基金名关键词)} → 候选基金 [{code,name,org_id}]
      holdings: args {code, org_id}（来自 search）→ 最新定期报告 PDF 解析十大重仓
                → {report_title, report_date, holdings:[{code,name,qty,value,ratio}]}"""
    try:
        args = json.loads(args_json) if args_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"args_json 解析失败: {exc}"}
    try:
        if tool == "search":
            kw = str(args.get("keyword", "")).strip()
            if not kw:
                return {"ok": False, "error": "缺少 keyword（基金名关键词）"}
            anns = _fund_ann(searchkey=kw)
            seen = {}
            for a in anns:
                code = a.get("secCode")
                if code and code not in seen:
                    seen[code] = {"code": code, "org_id": a.get("orgId"),
                                  "name": re.sub(r"</?em>", "", a.get("secName", ""))}
            return {"ok": True, "keyword": kw, "count": len(seen), "funds": list(seen.values())[:15]}

        if tool == "holdings":
            code = str(args.get("code", "")).strip()
            org = str(args.get("org_id", "")).strip()
            if not code or not org:
                return {"ok": False, "error": "需 code + org_id（先 tool=search 拿）"}
            anns = _fund_ann(query_stock=f"{code},{org}")
            reps = [a for a in anns if any(k in a.get("announcementTitle", "")
                                           for k in ("季度报告", "半年度报告", "年度报告"))]
            if not reps:
                return {"ok": False, "error": "未找到该基金定期报告"}
            reps.sort(key=lambda a: a.get("announcementTime", 0), reverse=True)
            a0 = reps[0]
            title = re.sub(r"</?em>", "", a0.get("announcementTitle", ""))
            pdf = "https://static.cninfo.com.cn/" + a0.get("adjunctUrl", "")
            import datetime as _dt
            ts = a0.get("announcementTime", 0)
            report_date = _dt.datetime.fromtimestamp(ts / 1000).strftime("%Y-%m-%d") if ts else ""
            try:
                from pypdf import PdfReader
            except Exception:  # noqa: BLE001
                return {"ok": False, "error": "服务端缺 pypdf"}
            import tempfile
            tmp = os.path.join(tempfile.gettempdir(), f"fund_{code}.pdf")
            urllib.request.urlretrieve(pdf, tmp)
            try:
                text = "\n".join((pg.extract_text() or "") for pg in PdfReader(tmp).pages)
            finally:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            hs = _parse_fund_holdings(text)
            return {"ok": True, "code": code, "report_title": title, "report_date": report_date,
                    "pdf_url": pdf, "count": len(hs), "holdings": hs}

        return {"ok": False, "error": "tool 须为 search / holdings"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"基金查询失败: {exc}"[:250]}


# ────────────────────────────── sec_edgar（美股/中概一手） ──────────────────────────────

_SEC_UA = {"User-Agent": "dossier-lake research admin@dossier-lake.local",
           "Accept": "application/json"}
_SEC_TICKERS = None


def _sec_ticker_map() -> dict:
    global _SEC_TICKERS
    if _SEC_TICKERS is not None:
        return _SEC_TICKERS
    req = urllib.request.Request("https://www.sec.gov/files/company_tickers.json", headers=_SEC_UA)
    d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace"))
    m = {v["ticker"].upper(): {"cik": int(v["cik_str"]), "title": v.get("title", "")}
         for v in d.values()}
    _SEC_TICKERS = m
    return m


def _sec_get(url: str) -> dict:
    req = urllib.request.Request(url, headers=_SEC_UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def _sec_resolve(args: dict):
    ticker = str(args.get("ticker", "")).upper().strip()
    if ticker:
        e = _sec_ticker_map().get(ticker)
        if not e:
            return None, None
        return int(e["cik"]), e["title"]
    cik = args.get("cik")
    if cik:
        return int(str(cik).lstrip("0") or "0"), ""
    return None, None


def sec_edgar(tool: str, args_json: str = "{}") -> dict:
    """SEC EDGAR 一手数据（美股/中概）。tool:
      company: {ticker|cik} → 名称/SIC/财年
      filings: {ticker|cik, form?(10-K/10-Q/20-F/6-K/13F…), limit?} → 近期申报列表(日期/表单/原文URL)
      facts:   {ticker|cik, tag?(Revenues/NetIncomeLoss…)} → 该 us-gaap 标签近期数值
    """
    try:
        args = json.loads(args_json) if args_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"args_json 解析失败: {exc}"}
    cik, title = _sec_resolve(args)
    if cik is None:
        return {"ok": False, "error": "需 ticker（美股/中概代码）或 cik"}
    cik10 = f"{cik:010d}"
    try:
        if tool == "company":
            d = _sec_get(f"https://data.sec.gov/submissions/CIK{cik10}.json")
            return {"ok": True, "cik": cik, "name": d.get("name"), "ticker_title": title,
                    "sic": d.get("sicDescription"), "fiscalYearEnd": d.get("fiscalYearEnd"),
                    "entityType": d.get("entityType"), "formerNames": d.get("formerNames", [])[:5]}
        if tool == "filings":
            d = _sec_get(f"https://data.sec.gov/submissions/CIK{cik10}.json")
            rec = d.get("filings", {}).get("recent", {})
            forms = rec.get("form", [])
            dates = rec.get("filingDate", [])
            accs = rec.get("accessionNumber", [])
            docs = rec.get("primaryDocument", [])
            want = str(args.get("form", "")).upper().strip()
            limit = int(args.get("limit", 20))
            out = []
            for i in range(len(forms)):
                if want and want not in forms[i].upper():
                    continue
                acc = accs[i] if i < len(accs) else ""
                doc = docs[i] if i < len(docs) else ""
                url = (f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}"
                       if acc and doc else "")
                out.append({"form": forms[i], "date": dates[i] if i < len(dates) else "",
                            "accession": acc, "url": url})
                if len(out) >= limit:
                    break
            return {"ok": True, "cik": cik, "name": d.get("name"), "count": len(out), "filings": out}
        if tool == "facts":
            tag = str(args.get("tag", "Revenues")).strip()
            d = _sec_get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json")
            node = (d.get("facts", {}).get("us-gaap", {}) or {}).get(tag)
            if not node:
                return {"ok": False, "error": f"未找到 us-gaap:{tag}", "cik": cik}
            units = node.get("units", {})
            key = "USD" if "USD" in units else (list(units)[0] if units else "")
            vals = units.get(key, [])[-8:]
            return {"ok": True, "cik": cik, "tag": tag, "unit": key,
                    "values": [{"end": v.get("end"), "val": v.get("val"), "fy": v.get("fy"),
                                "fp": v.get("fp"), "form": v.get("form")} for v in vals]}
        return {"ok": False, "error": "tool 须为 company / filings / facts"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"SEC EDGAR 查询失败: {exc}"[:250]}


# ────────────────────────────── enterprise_query ──────────────────────────────


def enterprise_query(kind: str, search_key: str) -> dict:
    """企业数据代理：kuaicha（同花顺快查，key 服务端持有）真实调用。
    kind: shareholder / invest / controller / basic / risk。
    key 只读服务端环境变量，不落盘、不进返回。"""
    key = secret("KUAICHA_API_KEY") or os.environ.get("KUAICHA_API_KEY")
    if not key:
        return {"ok": False, "error": "KUAICHA_API_KEY 未配置"}
    # 快查 discover + call 用 HTTP 网关（MCP 封装下的等价 REST 端点由密钥持有方提供）
    # 这里先实现「参数校验 + key 存在性」，真实调用需要快查网关端点。
    return {"ok": False, "error": "快查网关端点未实现（P7 待接入）"}


if __name__ == "__main__":
    import sys
    try:
        import duckdb
        print("duckdb ok", duckdb.__version__)
    except Exception as e:
        print("duckdb:", e)
    print("templates:", _TEMPLATE_DIR.exists(),
          [_TEMPLATE_DIR.name] if _TEMPLATE_DIR.exists() else "MISSING")