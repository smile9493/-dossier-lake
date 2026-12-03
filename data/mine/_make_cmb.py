# -*- coding: utf-8 -*-
"""Create China Merchants Bank (600036) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-600036-KUAICHA"

E = [
 {"id":"co-cmb","name":"招商银行股份有限公司","short_name":"招商银行","type":"company","status":"current","cluster":"root","importance":5,"summary":"全国性股份行龙头上市公司(600036.SH/3968.HK)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-zhaoshang-group","name":"招商局集团有限公司","short_name":"招商局集团","type":"investor","status":"current","cluster":"cmb-sh","importance":5,"summary":"第一大股东26.32%(直持13.04%+经招商局金融控股13.28%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-zs-ship","name":"招商局轮船有限公司","short_name":"招商局轮船","type":"investor","status":"current","cluster":"cmb-sh","importance":4,"summary":"招商局100%持,直持招行13.04%+经金融控股13.28%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-zs-finance","name":"招商局金融控股有限公司","short_name":"招商局金融控股","type":"investor","status":"current","cluster":"cmb-sh","importance":4,"summary":"持招行13.28%(直持4.55%+晏清4.99%+楚源3.74%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-sasac","name":"国务院国有资产监督管理委员会","short_name":"国务院国资委","type":"investor","status":"current","cluster":"cmb-sh","importance":4,"summary":"穿透31.85%(经招商局90%→轮船→金融控股→晏清/楚源等)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-zs-yanqing","name":"深圳市晏清投资发展有限公司","short_name":"晏清投资","type":"investor","status":"current","cluster":"cmb-sh","importance":3,"summary":"金融控股100%持,持招行4.99%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-zs-chuyuan","name":"深圳市楚源投资发展有限公司","short_name":"楚源投资","type":"investor","status":"current","cluster":"cmb-sh","importance":3,"summary":"金融控股100%持,持招行3.74%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-cosco","name":"中国远洋海运集团有限公司","short_name":"中远海运","type":"investor","status":"current","cluster":"cmb-sh","importance":3,"summary":"持招行9.07%(直持6.24%+经中远广州2.76%+经上汽0.07%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-zy-trans","name":"中国远洋运输有限公司","short_name":"中国远洋运输","type":"investor","status":"current","cluster":"cmb-sh","importance":2,"summary":"中远海运100%持,直持招行6.24%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-cmb","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"cmb-sh","importance":3,"summary":"穿透23.30%(港结算代理人18.07%+港结算5.21%+经上汽0.02%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-cmb","name":"香港中央结算(代理人)有限公司","short_name":"港结算代理人","type":"investor","status":"current","cluster":"cmb-sh","importance":2,"summary":"持招行18.07%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cmb-asset","name":"招银金融资产投资有限公司","short_name":"招银金融资产","type":"institution","status":"current","cluster":"cmb-sub","importance":4,"summary":"100%/150亿,2025-11新设,非银行金融业务","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cmb-licai","name":"招银理财有限责任公司","short_name":"招银理财","type":"institution","status":"current","cluster":"cmb-sub","importance":4,"summary":"90%/55.6亿,2019-11,银行理财子公司","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cmb-lease","name":"招银金融租赁有限公司","short_name":"招银金租","type":"institution","status":"current","cluster":"cmb-sub","importance":4,"summary":"100%/180亿,2008-03,融资租赁","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cmb-fund","name":"招商基金管理有限公司","short_name":"招商基金","type":"institution","status":"current","cluster":"cmb-sub","importance":3,"summary":"55%/13.1亿,2002-12,公募基金","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cmb-xinnuo","name":"招商信诺人寿保险有限公司","short_name":"招商信诺","type":"institution","status":"current","cluster":"cmb-sub","importance":3,"summary":"50%/28亿,2003-08,人寿保险(合资)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cmb-xuelian","name":"招联消费金融股份有限公司","short_name":"招联消金","type":"institution","status":"current","cluster":"cmb-sub","importance":3,"summary":"50%/100亿,2015-03,消费金融(合资)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cmb-guarantee","name":"国家融资担保基金有限责任公司","short_name":"国家融资担保基金","type":"institution","status":"current","cluster":"cmb-invest","importance":2,"summary":"参股3.03%/20亿,2018-07","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cmb-yinguo","name":"英诺赛科(苏州)科技股份有限公司","short_name":"英诺赛科","type":"institution","status":"current","cluster":"cmb-invest","importance":3,"summary":"参股2.99%/2736万股,半导体功率器件,2017-07","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cmb-dandong","name":"丹东临港荣发企业管理有限合伙企业(有限合伙)","short_name":"丹东荣发","type":"investor","status":"current","cluster":"cmb-invest","importance":2,"summary":"17.86%参股,建信金投基金GP(2020-09)","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-c-1","from":"co-zhaoshang-group","to":"co-zs-ship","type":"ownership","label":"招商局100%持轮船","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-2","from":"co-zs-ship","to":"co-zs-finance","type":"ownership","label":"轮船100%持金融控股","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-3","from":"co-zs-ship","to":"co-cmb","type":"ownership","label":"轮船直持招行13.04%","percent":13.04,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-4","from":"co-zs-finance","to":"co-cmb","type":"ownership","label":"金融控股持招行13.28%","percent":13.28,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-5","from":"co-zs-yanqing","to":"co-cmb","type":"ownership","label":"晏清持招行4.99%","percent":4.99,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-6","from":"co-zs-chuyuan","to":"co-cmb","type":"ownership","label":"楚源持招行3.74%","percent":3.74,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-7","from":"co-zs-finance","to":"co-zs-yanqing","type":"ownership","label":"金融控股100%持晏清","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-8","from":"co-zs-finance","to":"co-zs-chuyuan","type":"ownership","label":"金融控股100%持楚源","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-9","from":"gov-sasac","to":"co-zhaoshang-group","type":"ownership","label":"国务院国资委90%持招商局","percent":90.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-10","from":"gov-sasac","to":"co-cmb","type":"ownership","label":"国务院国资委穿透31.85%","percent":31.8535,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-11","from":"co-zhaoshang-group","to":"co-cmb","type":"ownership","label":"招商局合计26.32%","percent":26.32,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-12","from":"inv-cosco","to":"co-zy-trans","type":"ownership","label":"中远海运100%持中国远洋运输","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-13","from":"co-zy-trans","to":"co-cmb","type":"ownership","label":"中国远洋运输直持招行6.24%","percent":6.24,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-14","from":"inv-cosco","to":"co-cmb","type":"ownership","label":"中远海运穿透9.07%","percent":9.0727,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-15","from":"inv-hkscc-cmb","to":"co-cmb","type":"ownership","label":"港结算代理人持18.07%","percent":18.07,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-16","from":"inv-hkex-cmb","to":"co-cmb","type":"ownership","label":"港交所穿透23.30%","percent":23.3013,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-17","from":"co-cmb","to":"co-cmb-asset","type":"ownership","label":"招银金融资产100%/150亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-18","from":"co-cmb","to":"co-cmb-licai","type":"ownership","label":"招银理财90%/55.6亿","percent":90.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-19","from":"co-cmb","to":"co-cmb-lease","type":"ownership","label":"招银金租100%/180亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-20","from":"co-cmb","to":"co-cmb-fund","type":"ownership","label":"招商基金55%/13.1亿","percent":55.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-21","from":"co-cmb","to":"co-cmb-xinnuo","type":"ownership","label":"招商信诺50%/28亿","percent":50.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-22","from":"co-cmb","to":"co-cmb-xuelian","type":"ownership","label":"招联消金50%/100亿","percent":50.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-23","from":"co-cmb","to":"co-cmb-guarantee","type":"investment","label":"国家融资担保基金3.03%","percent":3.0257,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-24","from":"co-cmb","to":"co-cmb-yinguo","type":"ownership","label":"英诺赛科2.99%","percent":2.9899,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-25","from":"co-cmb","to":"co-cmb-dandong","type":"ownership","label":"丹东荣发17.86%","percent":17.8601,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-cmb-structure","title":"招商局集团26.32%+国务院国资委31.85%穿透+中远海运9.07%","text":"招商银行由招商局集团26.32%控股(直持13.04%+经招商局金融控股13.28%含晏清4.99%/楚源3.74%)，国务院国资委经招商局90%穿透31.85%；中远海运9.07%(经中国远洋运输6.24%+经中远广州2.76%)；港交所23.30%(港结算代理人18.07%+港结算5.21%)。","sources":[src],"entity_ids":["co-zhaoshang-group","gov-sasac","inv-cosco"]},
 {"id":"f-cmb-sub","title":"四金融牌照子公司+招银金融资产150亿(2025新设)+英诺赛科半导体参股","text":"对外投资25条：招银金融资产投资100%(150亿,2025-11新设,非银行金融)、招银理财90%(55.6亿)、招银金租100%(180亿)、招商基金55%(13.1亿)、招商信诺人寿50%(28亿)、招联消金50%(100亿)；参股国家融资担保基金3.03%、英诺赛科2.99%(半导体功率器件)、丹东荣发17.86%。","sources":[src],"entity_ids":["co-cmb-asset","co-cmb-licai","co-cmb-lease"]},
]
d = {"schema_version":1,"meta":{"title":"招商银行 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-cmb","as_of":today,"summary":"招商局集团26.32%控股(国务院国资委31.85%穿透)+中远海运9.07%+港交所23.30%；四金融牌照子公司+招银金融资产150亿(2025新设)。","core_ids":["co-cmb","co-zhaoshang-group","gov-sasac"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/600036",exist_ok=True)
with open("companies/600036/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/600036/raw",exist_ok=True)
with open("data/mine/600036/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"招商银行股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["招商局集团有限公司",26.32,"直持13.04%+经金融控股13.28%"],["国务院国有资产监督管理委员会",31.8535,"经招商局90%穿透"],["中国远洋海运集团有限公司",9.0727,"直持6.24%+经中远广州2.76%+经上汽0.07%"],["香港中央结算(代理人)有限公司",18.07,"港结算代理人"],["香港交易及结算所有限公司",23.3013,"穿透(含代理人18.07%+港结算5.21%+经上汽0.02%)"],["中国远洋运输有限公司",6.24,"中远海运100%持"],["深圳市晏清投资发展有限公司",4.99,"金融控股100%持"],["深圳市楚源投资发展有限公司",3.74,"金融控股100%持"]],
      "invest":[["招银金融资产投资有限公司",100.0,"150亿2025-11新设"],["招银理财有限责任公司",90.0,"55.6亿2019-11"],["招银金融租赁有限公司",100.0,"180亿2008-03"],["招商基金管理有限公司",55.0,"13.1亿2002-12"],["招商信诺人寿保险有限公司",50.0,"28亿2003-08"],["招联消费金融股份有限公司",50.0,"100亿2015-03"],["国家融资担保基金有限责任公司",3.0257,"20亿2018-07参股"],["英诺赛科(苏州)科技股份有限公司",2.9899,"半导体参股2017-07"],["丹东临港荣发企业管理有限合伙企业(有限合伙)",17.8601,"建信金投基金GP2020-09"]]},f,ensure_ascii=False,indent=1)
print("wrote 600036: %d ents, %d rels" % (len(E),len(R)))