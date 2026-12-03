# -*- coding: utf-8 -*-
"""Create Shanxi Fenjiu (600809) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-600809-KUAICHA"

E = [
 {"id":"co-fenjiu","name":"山西杏花村汾酒厂股份有限公司","short_name":"山西汾酒","type":"company","status":"current","cluster":"root","importance":5,"summary":"清香型白酒龙头上市公司(600809.SH)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fenjiu-group","name":"山西杏花村汾酒集团有限责任公司","short_name":"汾酒集团","type":"investor","status":"current","cluster":"fj-sh","importance":5,"summary":"第一大股东57.33%(直持56.65%+经国际贸易0.68%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-sx-sasac","name":"山西省人民政府国有资产监督管理委员会","short_name":"山西省国资委","type":"investor","status":"current","cluster":"fj-sh","importance":4,"summary":"实控人51.60%(经汾酒集团90%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-sx-finance","name":"山西省财政厅","short_name":"山西省财政厅","type":"investor","status":"current","cluster":"fj-sh","importance":3,"summary":"经汾酒集团10%穿透5.73%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-huachuang","name":"华创鑫睿(香港)有限公司","short_name":"华创鑫睿","type":"investor","status":"current","cluster":"fj-sh","importance":3,"summary":"持9.17%(海航系/华创投资)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fenjiu-intl","name":"山西杏花村国际贸易有限责任公司","short_name":"汾酒国际贸易","type":"investor","status":"current","cluster":"fj-sh","importance":2,"summary":"汾酒集团100%持,持汾酒0.68%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-fj","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"fj-sh","importance":2,"summary":"持1.52%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-fj","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"fj-sh","importance":1,"summary":"经港结算穿透1.52%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-sales","name":"山西杏花村酒销售有限责任公司","short_name":"汾酒销售","type":"company","status":"current","cluster":"fj-sub","importance":3,"summary":"51%/2.35亿,2014-01,核心销售平台","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-city","name":"山西杏花村酒城酒业股份有限公司","short_name":"酒城酒业","type":"company","status":"current","cluster":"fj-sub","importance":3,"summary":"51%/2.04亿,2012-06,原酒生产/仓储","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-yuangliang","name":"山西杏花村汾酒原粮基地管理有限责任公司","short_name":"原粮基地","type":"company","status":"current","cluster":"fj-sub","importance":3,"summary":"95.55%/5255万,2012-03,粮食种植/家畜养殖","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-intl-trade","name":"山西杏花村汾酒国际贸易有限责任公司","short_name":"汾酒国际贸易(上市公司)","type":"company","status":"current","cluster":"fj-sub","importance":3,"summary":"100%/1亿,2018-08,进出口/食品销售","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-series","name":"山西杏花村汾酒厂系列酒有限公司","short_name":"系列酒公司","type":"company","status":"current","cluster":"fj-sub","importance":2,"summary":"100%/5000万,2017-12,系列酒生产/包装","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-testing","name":"山西酒类产品质量检测中心(有限责任公司)","short_name":"酒类产品检测中心","type":"company","status":"current","cluster":"fj-sub","importance":2,"summary":"100%/1000万,2017-01,酒类检测","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-trade","name":"山西杏花村汾酒商贸有限责任公司","short_name":"汾酒商贸","type":"company","status":"current","cluster":"fj-sub","importance":2,"summary":"100%/2000万,2015-12,酒类包装销售","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-tech","name":"山西杏花村汾酒科技开发有限责任公司","short_name":"汾酒科技开发","type":"company","status":"current","cluster":"fj-sub","importance":2,"summary":"100%/2000万,2015-12,研发/生物技术/功能性饮料","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-qinfen","name":"山西沁汾农牧科技开发有限公司","short_name":"沁汾农牧","type":"company","status":"current","cluster":"fj-sub","importance":2,"summary":"100%/2000万,2014-05,肉牛养殖/饲草料","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-jiujia","name":"山西杏花村酒家连锁管理有限公司","short_name":"杏花村酒家连锁","type":"company","status":"current","cluster":"fj-sub","importance":2,"summary":"100%/2000万,2019-04,餐饮连锁管理","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-rongrui-life","name":"瑞众人寿保险有限责任公司","short_name":"瑞众人寿","type":"institution","status":"current","cluster":"fj-sh","importance":2,"summary":"持0.46%(经九州启航基金60%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fj-jiuzhou","name":"九州启航(北京)股权投资基金(有限合伙)","short_name":"九州启航基金","type":"investor","status":"current","cluster":"fj-sh","importance":2,"summary":"瑞众人寿60%持→穿透0.28%","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-f-1","from":"gov-sx-sasac","to":"co-fenjiu-group","type":"ownership","label":"山西省国资委90%持汾酒集团","percent":90.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-2","from":"gov-sx-finance","to":"co-fenjiu-group","type":"ownership","label":"山西省财政厅持汾酒集团10%","percent":10.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-3","from":"co-fenjiu-group","to":"co-fenjiu","type":"ownership","label":"汾酒集团持57.33%","percent":57.33,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-4","from":"gov-sx-sasac","to":"co-fenjiu","type":"ownership","label":"山西省国资委穿透51.60%","percent":51.597,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-5","from":"gov-sx-finance","to":"co-fenjiu","type":"ownership","label":"山西省财政厅穿透5.73%","percent":5.733,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-6","from":"co-huachuang","to":"co-fenjiu","type":"ownership","label":"华创鑫睿持9.17%","percent":9.17,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-7","from":"co-fenjiu-group","to":"co-fenjiu-intl","type":"ownership","label":"汾酒集团100%持国际贸易","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-8","from":"co-fenjiu-intl","to":"co-fenjiu","type":"ownership","label":"国际贸易持0.68%","percent":0.68,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-9","from":"inv-hkscc-fj","to":"co-fenjiu","type":"ownership","label":"港结算持1.52%","percent":1.52,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-10","from":"inv-hkex-fj","to":"inv-hkscc-fj","type":"ownership","label":"港交所100%持港结算","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-11","from":"co-fj-rongrui-life","to":"co-fenjiu","type":"ownership","label":"瑞众人寿持0.46%","percent":0.46,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-12","from":"co-fj-jiuzhou","to":"co-fj-rongrui-life","type":"ownership","label":"九州启航持瑞众人寿60%","percent":60.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-13","from":"co-fj-jiuzhou","to":"co-fenjiu","type":"ownership","label":"九州启航穿透0.28%","percent":0.276,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-14","from":"co-fenjiu","to":"co-fj-sales","type":"ownership","label":"汾酒销售51%/2.35亿","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-15","from":"co-fenjiu","to":"co-fj-city","type":"ownership","label":"酒城酒业51%/2.04亿","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-16","from":"co-fenjiu","to":"co-fj-yuangliang","type":"ownership","label":"原粮基地95.55%/5255万","percent":95.5455,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-17","from":"co-fenjiu","to":"co-fj-intl-trade","type":"ownership","label":"汾酒国际贸易100%/1亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-18","from":"co-fenjiu","to":"co-fj-series","type":"ownership","label":"系列酒公司100%/5000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-19","from":"co-fenjiu","to":"co-fj-testing","type":"ownership","label":"检测中心100%/1000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-20","from":"co-fenjiu","to":"co-fj-trade","type":"ownership","label":"汾酒商贸100%/2000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-21","from":"co-fenjiu","to":"co-fj-tech","type":"ownership","label":"科技开发100%/2000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-22","from":"co-fenjiu","to":"co-fj-qinfen","type":"ownership","label":"沁汾农牧100%/2000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-f-23","from":"co-fenjiu","to":"co-fj-jiujia","type":"ownership","label":"杏花村酒家连锁100%/2000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-fj-structure","title":"汾酒集团57.33%+山西省国资委51.60%实控+华创鑫睿9.17%","text":"山西汾酒由汾酒集团57.33%控股(直持56.65%+经国际贸易0.68%)，山西省国资委经汾酒集团90%穿透51.60%为实控人；山西省财政厅经汾酒集团10%穿透5.73%；华创鑫睿(香港)9.17%为重要民营股东(海航系/华创投资)。","sources":[src],"entity_ids":["co-fenjiu-group","gov-sx-sasac","co-huachuang"]},
 {"id":"f-fj-portfolio","title":"销售体系+原粮基地+检测中心：汾酒全产业链布局","text":"对外投资19条：销售体系(汾酒销售51%/2.35亿、酒城酒业51%/2.04亿、汾酒商贸100%)、原粮基地95.55%(粮食种植/家畜养殖)、检测中心100%(酒类检测)、系列酒100%、科技开发100%(研发/生物技术)、沁汾农牧100%(肉牛养殖)、国际贸易100%(进出口)、杏花村酒家连锁100%(餐饮)。","sources":[src],"entity_ids":["co-fj-sales","co-fj-yuangliang","co-fj-testing"]},
]
d = {"schema_version":1,"meta":{"title":"山西汾酒 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-fenjiu","as_of":today,"summary":"汾酒集团57.33%控股(山西省国资委51.60%实控)+华创鑫睿9.17%；销售体系+原粮基地+检测中心全产业链布局。","core_ids":["co-fenjiu","co-fenjiu-group","gov-sx-sasac"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/600809",exist_ok=True)
with open("companies/600809/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/600809/raw",exist_ok=True)
with open("data/mine/600809/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"山西杏花村汾酒厂股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["山西杏花村汾酒集团有限责任公司",57.33,"直持56.65%+经国际贸易0.68%"],["山西省人民政府国有资产监督管理委员会",51.597,"经汾酒集团90%"],["华创鑫睿(香港)有限公司",9.17,"海航系/华创投资"],["山西省财政厅",5.733,"经汾酒集团10%"],["香港中央结算有限公司",1.52,"港结算"],["山西杏花村国际贸易有限责任公司",0.68,"汾酒集团100%持"],["瑞众人寿保险有限责任公司",0.46,"经九州启航基金60%"],["阿联酋阿布扎比投资局",0.39,"主权基金"]],
      "invest":[["山西杏花村酒销售有限责任公司",51.0,"2.35亿2014-01销售"],["山西杏花村酒城酒业股份有限公司",51.0,"2.04亿2012-06原酒生产"],["山西杏花村汾酒原粮基地管理有限责任公司",95.5455,"5255万2012-03粮食种植"],["山西杏花村汾酒国际贸易有限责任公司",100.0,"1亿2018-08进出口"],["山西杏花村汾酒厂系列酒有限公司",100.0,"5000万2017-12"],["山西酒类产品质量检测中心(有限责任公司)",100.0,"1000万2017-01检测"],["山西杏花村汾酒商贸有限责任公司",100.0,"2000万2015-12"],["山西杏花村汾酒科技开发有限责任公司",100.0,"2000万2015-12研发"],["山西沁汾农牧科技开发有限公司",100.0,"2000万2014-05肉牛"],["山西杏花村酒家连锁管理有限公司",100.0,"2000万2019-04餐饮"]]},f,ensure_ascii=False,indent=1)
print("wrote 600809: %d ents, %d rels" % (len(E),len(R)))