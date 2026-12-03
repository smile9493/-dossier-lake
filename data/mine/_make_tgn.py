# -*- coding: utf-8 -*-
"""Create Three Gorges New Energy (600905) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-600905-KUAICHA"

E = [
 {"id":"co-tgn","name":"中国三峡新能源(集团)股份有限公司","short_name":"三峡能源","type":"company","status":"current","cluster":"root","importance":5,"summary":"新能源发电龙头上市公司(600905.SH)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-sg-group","name":"中国长江三峡集团有限公司","short_name":"三峡集团","type":"investor","status":"current","cluster":"tgn-sh","importance":5,"summary":"第一大股东53.62%(直持29.66%+经长江三峡投资20.99%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-sasac-tgn","name":"国务院国有资产监督管理委员会","short_name":"国务院国资委","type":"investor","status":"current","cluster":"tgn-sh","importance":4,"summary":"穿透56.27%(经三峡集团100%→53.62%+经电建→水电设计→水利咨询1%+经电建直持1.93%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-ct-group","name":"中国电力建设集团有限公司","short_name":"电建集团","type":"investor","status":"current","cluster":"tgn-sh","importance":3,"summary":"持2.93%(经水电规划设计总院→水利水电建设咨询1%+直持1.93%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cq-invest","name":"长江三峡投资管理有限公司","short_name":"长江三峡投资","type":"investor","status":"current","cluster":"tgn-sh","importance":4,"summary":"持22.39%(三峡集团100%持,直持三峡能源20.99%+经三峡资本1.40%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-sg-capital","name":"三峡资本控股有限责任公司","short_name":"三峡资本","type":"investor","status":"current","cluster":"tgn-sh","importance":3,"summary":"持3.49%(三峡集团30%持)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-tgn","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"tgn-sh","importance":2,"summary":"持2.04%(直持2.02%+经华泰资管0.01%+经长江电力0.02%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-tgn","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"tgn-sh","importance":2,"summary":"穿透2.04%(港结算2.02%+经中国人寿→云南能源0.01%+经华泰0.01%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-qingdao","name":"三峡新能源发电(青岛)有限公司","short_name":"青岛三峡新能源","type":"company","status":"current","cluster":"tgn-sub","importance":3,"summary":"99%/755万,2026-10,风电/光伏发电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-qinghai","name":"三峡集团青海能源投资有限公司","short_name":"青海三峡能源","type":"company","status":"current","cluster":"tgn-sub","importance":3,"summary":"34%/3.4亿,2026-09,风光储/生态修复","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-qinglong","name":"三峡秦能(青龙满族自治县)科技发展有限公司","short_name":"青龙三峡秦能","type":"company","status":"current","cluster":"tgn-sub","importance":2,"summary":"100%/1300万,2026-08,储能/检验检测","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-pingxiang","name":"三峡(平乡)科技发展有限公司","short_name":"平乡三峡科技","type":"company","status":"current","cluster":"tgn-sub","importance":2,"summary":"100%/1520万,2026-08,企业管理/软件","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-changshun","name":"三峡新能源发电(长顺)有限公司","short_name":"长顺三峡新能源","type":"company","status":"current","cluster":"tgn-sub","importance":2,"summary":"100%/200万,2026-06,风光储/生物质能","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-chengcheng","name":"三峡(澄城)新能源发电有限公司","short_name":"澄城三峡新能源","type":"company","status":"current","cluster":"tgn-sub","importance":2,"summary":"100%/1100万,2025-11,风电/光伏","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-rudong","name":"三峡(如东)风力发电有限公司","short_name":"如东三峡风电","type":"company","status":"current","cluster":"tgn-sub","importance":3,"summary":"80%/5600万,2025-09,海上风电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-qingdao-marine","name":"三峡(青岛)海洋发展有限公司","short_name":"青岛三峡海洋","type":"company","status":"current","cluster":"tgn-sub","importance":3,"summary":"51%/1.49亿,2025-09,海洋工程/海洋能","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-liaoning","name":"三峡(辽宁)能源投资有限公司","short_name":"辽宁三峡能源投资","type":"company","status":"current","cluster":"tgn-sub","importance":3,"summary":"100%/5亿,2025-07,风光储/海水淡化","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tgn-wuqiao","name":"三峡(吴桥)咨询有限公司","short_name":"吴桥三峡咨询","type":"company","status":"current","cluster":"tgn-sub","importance":2,"summary":"100%/100万,2025-06,企业管理咨询","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-t-1","from":"gov-sasac-tgn","to":"co-sg-group","type":"ownership","label":"国务院国资委100%持三峡集团","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-2","from":"co-sg-group","to":"co-tgn","type":"ownership","label":"三峡集团持53.62%","percent":53.6228,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-3","from":"gov-sasac-tgn","to":"co-tgn","type":"ownership","label":"国务院国资委穿透56.27%","percent":56.2689,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-4","from":"co-sg-group","to":"co-cq-invest","type":"ownership","label":"三峡集团100%持长江三峡投资","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-5","from":"co-cq-invest","to":"co-tgn","type":"ownership","label":"长江三峡投资持22.39%","percent":22.3865,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-6","from":"co-sg-group","to":"co-sg-capital","type":"ownership","label":"三峡集团30%持三峡资本","percent":30.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-7","from":"co-sg-capital","to":"co-tgn","type":"ownership","label":"三峡资本持3.49%","percent":3.49,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-8","from":"co-ct-group","to":"co-tgn","type":"ownership","label":"电建集团持2.93%","percent":2.93,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-9","from":"inv-hkscc-tgn","to":"co-tgn","type":"ownership","label":"港结算持2.04%","percent":2.0385,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-10","from":"inv-hkex-tgn","to":"co-tgn","type":"ownership","label":"港交所穿透2.04%","percent":2.0448,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-11","from":"co-tgn","to":"co-tgn-qingdao","type":"ownership","label":"青岛三峡新能源99%/755万","percent":99.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-12","from":"co-tgn","to":"co-tgn-qinghai","type":"ownership","label":"青海三峡能源34%/3.4亿","percent":34.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-13","from":"co-tgn","to":"co-tgn-qinglong","type":"ownership","label":"青龙三峡秦能100%/1300万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-14","from":"co-tgn","to":"co-tgn-pingxiang","type":"ownership","label":"平乡三峡科技100%/1520万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-15","from":"co-tgn","to":"co-tgn-changshun","type":"ownership","label":"长顺三峡新能源100%/200万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-16","from":"co-tgn","to":"co-tgn-chengcheng","type":"ownership","label":"澄城三峡新能源100%/1100万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-17","from":"co-tgn","to":"co-tgn-rudong","type":"ownership","label":"如东三峡风电80%/5600万","percent":80.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-18","from":"co-tgn","to":"co-tgn-qingdao-marine","type":"ownership","label":"青岛三峡海洋51%/1.49亿","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-19","from":"co-tgn","to":"co-tgn-liaoning","type":"ownership","label":"辽宁三峡能源投资100%/5亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-t-20","from":"co-tgn","to":"co-tgn-wuqiao","type":"ownership","label":"吴桥三峡咨询100%/100万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-tgn-structure","title":"三峡集团53.62%+国务院国资委56.27%穿透+电建集团2.93%","text":"三峡能源由三峡集团53.62%控股(直持29.66%+经长江三峡投资20.99%+经三峡资本1.40%)；国务院国资委经三峡集团100%穿透56.27%；中国电建集团2.93%(经水电规划设计总院→水利水电建设咨询1%+直持1.93%)；港结算2.04%。","sources":[src],"entity_ids":["co-sg-group","gov-sasac-tgn","co-ct-group"]},
 {"id":"f-tgn-portfolio","title":"全国新能源项目公司矩阵524条：风光储项目公司网络","text":"对外投资524条以全国新能源项目公司为主：青岛三峡新能源99%/755万(2026-10)、青海三峡能源34%/3.4亿(2026-09)、青龙/平乡/长顺/澄城各100%、如东三峡风电80%/5600万(海上风电2025-09)、青岛三峡海洋51%/1.49亿(海洋工程2025-09)、辽宁三峡能源投资100%/5亿(2025-07)、吴桥咨询100%。覆盖风电/光伏/储能/生物质/海洋能/海水淡化。","sources":[src],"entity_ids":["co-tgn-qingdao","co-tgn-qinghai","co-tgn-rudong","co-tgn-liaoning"]},
]
d = {"schema_version":1,"meta":{"title":"三峡能源 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-tgn","as_of":today,"summary":"三峡集团53.62%控股(国务院国资委56.27%穿透)+电建集团2.93%；全国新能源项目公司矩阵524条(风光储/海洋能/海水淡化)。","core_ids":["co-tgn","co-sg-group","gov-sasac-tgn"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/600905",exist_ok=True)
with open("companies/600905/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/600905/raw",exist_ok=True)
with open("data/mine/600905/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"中国三峡新能源(集团)股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["中国长江三峡集团有限公司",53.6228,"直持29.66%+经长江三峡投资20.99%+经三峡资本1.40%"],["国务院国有资产监督管理委员会",56.2689,"经三峡集团100%→53.62%+经电建→水电设计→水利咨询1%+经电建直持1.93%"],["中国电力建设集团有限公司",2.93,"经水电规划设计总院→水利水电建设咨询1%+直持1.93%"],["长江三峡投资管理有限公司",22.3865,"三峡集团100%持,直持20.99%+经三峡资本1.40%"],["三峡资本控股有限责任公司",3.49,"三峡集团30%持"],["香港中央结算有限公司",2.0385,"直持2.02%+经华泰0.01%+经长江电力0.02%"]],
      "invest":[["三峡新能源发电(青岛)有限公司",99.0,"755万2026-10风电/光伏"],["三峡集团青海能源投资有限公司",34.0,"3.4亿2026-09风光储"],["三峡秦能(青龙满族自治县)科技发展有限公司",100.0,"1300万2026-08储能"],["三峡(平乡)科技发展有限公司",100.0,"1520万2026-08"],["三峡新能源发电(长顺)有限公司",100.0,"200万2026-06"],["三峡(澄城)新能源发电有限公司",100.0,"1100万2025-11"],["三峡(如东)风力发电有限公司",80.0,"5600万2025-09海上风电"],["三峡(青岛)海洋发展有限公司",51.0,"1.49亿2025-09海洋工程"],["三峡(辽宁)能源投资有限公司",100.0,"5亿2025-07风光储/海水淡化"],["三峡(吴桥)咨询有限公司",100.0,"100万2025-06"]]},f,ensure_ascii=False,indent=1)
print("wrote 600905: %d ents, %d rels" % (len(E),len(R)))