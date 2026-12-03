# -*- coding: utf-8 -*-
"""Create East Money (300059) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-300059-KUAICHA"

E = [
 {"id":"co-em","name":"东方财富信息股份有限公司","short_name":"东方财富","type":"company","status":"current","cluster":"root","importance":5,"summary":"互联网券商龙头上市公司(300059.SZ)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-qishi","name":"其实","short_name":"其实","type":"person","status":"current","cluster":"em-sh","importance":5,"summary":"创始人/董事长19.23%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-lulili","name":"陆丽丽","short_name":"陆丽丽","type":"person","status":"current","cluster":"em-sh","importance":2,"summary":"持1.01%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-bao","name":"鲍一青","short_name":"鲍一青","type":"person","status":"current","cluster":"em-sh","importance":2,"summary":"持0.97%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-shijia","name":"史佳","short_name":"史佳","type":"person","status":"current","cluster":"em-sh","importance":2,"summary":"持0.89%(兼哈富网络法人)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-em","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"em-sh","importance":2,"summary":"持1.56%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-em","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"em-sh","importance":1,"summary":"经港结算穿透1.56%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-hk-govt","name":"香港特别行政区政府","short_name":"香港特区政府","type":"investor","status":"current","cluster":"em-sh","importance":1,"summary":"经港交所6.17%穿透0.10%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-jpm-em","name":"摩根大通集团","short_name":"摩根大通","type":"investor","status":"current","cluster":"em-sh","importance":1,"summary":"经港交所4.21%穿透0.07%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-fund","name":"东财基金管理有限公司","short_name":"东财基金","type":"institution","status":"current","cluster":"em-sub","importance":4,"summary":"99.99%公募基金,注册资本10.1亿","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-yunfeng","name":"上海云锋元创私募基金中心(有限合伙)","short_name":"云锋元创","type":"investor","status":"current","cluster":"em-fund","importance":3,"summary":"8.51%云锋基金系(马云系)参股,2025-12新设23.5亿","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-qsmx","name":"奇思妙想数字科技股份有限公司","short_name":"奇思妙想数字","type":"company","status":"current","cluster":"em-sub","importance":3,"summary":"80%数字科技/大数据/AI,2023-10设1亿","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-shanghai","name":"上海哈富网络科技有限公司","short_name":"哈富网络","type":"company","status":"current","cluster":"em-sub","importance":2,"summary":"100%/5000万,2021-05(史佳法人)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-chengdu","name":"成都东方财富信息技术有限公司","short_name":"成都东财信息","type":"company","status":"current","cluster":"em-sub","importance":2,"summary":"100%/5000万,2021-07","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-chengdu-jinghe","name":"成都京合企业管理有限责任公司","short_name":"成都京合","type":"company","status":"current","cluster":"em-sub","importance":2,"summary":"100%/5000万,2019-03,AI/大数据","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-shuyue","name":"上海沪阅信息技术有限公司","short_name":"沪阅信息","type":"company","status":"current","cluster":"em-sub","importance":2,"summary":"70%/2亿,2017-07","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-nanjing","name":"南京东方财富信息技术有限公司","short_name":"南京东财信息","type":"company","status":"current","cluster":"em-sub","importance":2,"summary":"100%/500万,2016-10","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-langke","name":"浪客网络科技有限公司","short_name":"浪客网络","type":"company","status":"current","cluster":"em-sub","importance":2,"summary":"100%/5000万,2016-09","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-em-shengzhu","name":"上海胜祝商业管理有限公司","short_name":"胜祝商业","type":"company","status":"current","cluster":"em-sub","importance":2,"summary":"100%/5000万,2025-10商业管理","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-em-1","from":"person-qishi","to":"co-em","type":"ownership","label":"其实持19.23%","percent":19.23,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-2","from":"person-lulili","to":"co-em","type":"ownership","label":"陆丽丽持1.01%","percent":1.01,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-3","from":"person-bao","to":"co-em","type":"ownership","label":"鲍一青持0.97%","percent":0.97,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-4","from":"person-shijia","to":"co-em","type":"ownership","label":"史佳持0.89%","percent":0.89,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-5","from":"inv-hkscc-em","to":"co-em","type":"ownership","label":"港结算持1.56%","percent":1.56,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-6","from":"inv-hkex-em","to":"inv-hkscc-em","type":"ownership","label":"港交所100%持港结算","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-7","from":"gov-hk-govt","to":"inv-hkex-em","type":"ownership","label":"香港特区政府持港交所6.17%","percent":6.17,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-8","from":"gov-hk-govt","to":"co-em","type":"ownership","label":"香港特区政府穿透0.10%","percent":0.0963,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-9","from":"inv-jpm-em","to":"inv-hkex-em","type":"ownership","label":"摩根大通持港交所4.21%","percent":4.21,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-10","from":"inv-jpm-em","to":"co-em","type":"ownership","label":"摩根大通穿透0.07%","percent":0.0657,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-11","from":"co-em","to":"co-em-fund","type":"ownership","label":"持东财基金99.99%","percent":99.9999,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-12","from":"co-em","to":"co-em-yunfeng","type":"investment","label":"云锋元创8.51%","percent":8.5106,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-13","from":"co-em","to":"co-em-qsmx","type":"ownership","label":"奇思妙想数字80%","percent":80.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-14","from":"co-em","to":"co-em-shanghai","type":"ownership","label":"哈富网络100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-15","from":"co-em","to":"co-em-chengdu","type":"ownership","label":"成都东财信息100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-16","from":"co-em","to":"co-em-chengdu-jinghe","type":"ownership","label":"成都京合100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-17","from":"co-em","to":"co-em-shuyue","type":"ownership","label":"沪阅信息70%","percent":70.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-18","from":"co-em","to":"co-em-nanjing","type":"ownership","label":"南京东财信息100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-19","from":"co-em","to":"co-em-langke","type":"ownership","label":"浪客网络100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-em-20","from":"co-em","to":"co-em-shengzhu","type":"ownership","label":"胜祝商业100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-em-structure","title":"其实19.23%创始人控股+管理层自然人合计约3.9%","text":"东方财富由其实(创始人/董事长)19.23%控股；陆丽丽1.01%、鲍一青0.97%、史佳0.89%等管理层自然人合计约3.9%；港结算1.56%；香港特区政府经港交所穿透0.10%、摩根大通0.07%。","sources":[src],"entity_ids":["person-qishi","person-lulili","person-bao"]},
 {"id":"f-em-portfolio","title":"东财基金99.99%公募牌照+云锋元创8.51%(马云系)+奇思妙想数字80%","text":"对外投资35条：东财基金(99.99%/10.1亿公募牌照)、上海云锋元创私募基金8.51%(云锋基金系/马云系,2025-12新设23.5亿)、奇思妙想数字科技80%(AI/大数据)、哈富网络/成都东财/成都京合/沪阅信息70%/南京东财/浪客网络/胜祝商业等全资信息技术与商业管理平台。","sources":[src],"entity_ids":["co-em-fund","co-em-yunfeng","co-em-qsmx"]},
]
d = {"schema_version":1,"meta":{"title":"东方财富 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-em","as_of":today,"summary":"其实19.23%创始人控股+管理层自然人约3.9%；东财基金99.99%公募牌照+云锋元创8.51%(马云系)+奇思妙想数字80%。","core_ids":["co-em","person-qishi"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/300059",exist_ok=True)
with open("companies/300059/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/300059/raw",exist_ok=True)
with open("data/mine/300059/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"东方财富信息股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["其实",19.23,"创始人/董事长"],["陆丽丽",1.01,"自然人"],["鲍一青",0.97,"自然人"],["史佳",0.89,"自然人(兼哈富法人)"],["香港中央结算有限公司",1.56,"港结算"],["香港特别行政区政府",0.0963,"经港交所6.17%"],["摩根大通集团",0.0657,"经港交所4.21%"]],
      "invest":[["东财基金管理有限公司",99.9999,"公募基金10.1亿"],["上海云锋元创私募基金中心(有限合伙)",8.5106,"云锋基金系2025-12新设23.5亿"],["奇思妙想数字科技股份有限公司",80.0,"AI/大数据2023-10设1亿"],["上海哈富网络科技有限公司",100.0,"2021-05设5000万"],["成都东方财富信息技术有限公司",100.0,"2021-07设5000万"],["成都京合企业管理有限责任公司",100.0,"2019-03设5000万"],["上海沪阅信息技术有限公司",70.0,"2017-07设2亿"],["南京东方财富信息技术有限公司",100.0,"2016-10设500万"],["浪客网络科技有限公司",100.0,"2016-09设5000万"],["上海胜祝商业管理有限公司",100.0,"2025-10设5000万"]]},f,ensure_ascii=False,indent=1)
print("wrote 300059: %d ents, %d rels" % (len(E),len(R)))