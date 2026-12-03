# -*- coding: utf-8 -*-
"""Create ABC (601288) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-601288-KUAICHA"

E = [
 {"id":"co-abc","name":"中国农业银行股份有限公司","short_name":"农业银行","type":"company","status":"current","cluster":"root","importance":5,"summary":"国有大行上市公司(601288.SH/1288.HK)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-huijin-abc","name":"中央汇金投资有限责任公司","short_name":"中央汇金","type":"investor","status":"current","cluster":"abc-sh","importance":5,"summary":"持40.54%(直持40.14%+经汇金资管0.36%+经平安0.04%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-cic-abc","name":"中国投资有限责任公司","short_name":"中投公司","type":"investor","status":"current","cluster":"abc-sh","importance":4,"summary":"100%持汇金→穿透40.54%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-state-council-abc","name":"中华人民共和国国务院","short_name":"国务院","type":"investor","status":"current","cluster":"abc-sh","importance":4,"summary":"100%持中投→汇金→穿透40.54%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-mof-abc","name":"中华人民共和国财政部","short_name":"财政部","type":"investor","status":"current","cluster":"abc-sh","importance":4,"summary":"直持35.29%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-abc","name":"香港中央结算(代理人)有限公司","short_name":"港结算代理人","type":"investor","status":"current","cluster":"abc-sh","importance":3,"summary":"持9.33%(含经平安0.60%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-abc","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"abc-sh","importance":3,"summary":"穿透9.82%(代理人9.33%+港结算0.44%+经平安0.05%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-hk-abc","name":"香港特别行政区政府","short_name":"香港特区政府","type":"investor","status":"current","cluster":"abc-sh","importance":2,"summary":"经港交所6.17%穿透0.61%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-ssf-abc","name":"全国社会保障基金理事会","short_name":"社保基金","type":"investor","status":"current","cluster":"abc-sh","importance":2,"summary":"持6.72%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-pa-life-abc","name":"中国平安人寿保险股份有限公司","short_name":"平安人寿","type":"investor","status":"current","cluster":"abc-sh","importance":3,"summary":"持1.67%(经汇金资管2.60%→平安99.54%穿透0.04%+直持1.67%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-pa-group-abc","name":"中国平安保险(集团)股份有限公司","short_name":"中国平安","type":"investor","status":"current","cluster":"abc-sh","importance":3,"summary":"经平安人寿99.54%持1.66%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-sasac-abc","name":"国务院国有资产监督管理委员会","short_name":"国务院国资委","type":"investor","status":"current","cluster":"abc-sh","importance":2,"summary":"穿透1.08%(经中远海运→中国远洋运输0.01%+经中国烟草总公司0.72%+经上海烟草0.36%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-licai","name":"农银理财有限责任公司","short_name":"农银理财","type":"institution","status":"current","cluster":"abc-sub","importance":5,"summary":"100%/120亿,2019-07,银行理财子公司","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-finance","name":"农银金融资产投资有限公司","short_name":"农银金融资产","type":"institution","status":"current","cluster":"abc-sub","importance":5,"summary":"100%/200亿,2017-08,债转股/股权投资","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-lease","name":"农银金融租赁有限公司","short_name":"农银金租","type":"institution","status":"current","cluster":"abc-sub","importance":5,"summary":"100%/95亿,2010-09,融资租赁","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-xingye","name":"农银报业股份有限公司","short_name":"农银报业","type":"institution","status":"current","cluster":"abc-sub","importance":2,"summary":"100%/1.2亿,2019-07,媒体/出版","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-jingxian","name":"农银金融资产投资有限公司(京)","short_name":"京农银金融资产","type":"institution","status":"current","cluster":"abc-sub","importance":2,"summary":"100%/1亿,2017-08","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-village-taian","name":"泰安岱银农银村镇银行股份有限公司","short_name":"岱银村镇银行","type":"institution","status":"current","cluster":"abc-sub","importance":2,"summary":"100%/1亿,2012-05,村镇银行","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-village-taian2","name":"泰安岱岳农银村镇银行股份有限公司","short_name":"岱岳村镇银行","type":"institution","status":"current","cluster":"abc-sub","importance":2,"summary":"100%/8000万,2012-05,村镇银行","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-village-tongan","name":"厦门同安农银村镇银行有限责任公司","short_name":"同安农银村镇银行","type":"institution","status":"current","cluster":"abc-sub","importance":2,"summary":"51%/1.5亿,2012-05,村镇银行","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-village-yongkang","name":"浙江永康农银村镇银行有限责任公司","short_name":"永康农银村镇银行","type":"institution","status":"current","cluster":"abc-sub","importance":2,"summary":"100%/2.1亿,2012-04,村镇银行","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-dajijin-abc","name":"国家集成电路产业投资基金三期股份有限公司","short_name":"国家大基金三期","type":"investor","status":"current","cluster":"abc-invest","importance":4,"summary":"参股6.25%/215亿,2024-05,半导体产业基金","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-green-fund-abc","name":"国家绿色发展基金股份有限公司","short_name":"国家绿色发展基金","type":"investor","status":"current","cluster":"abc-invest","importance":3,"summary":"参股9.04%/885亿,2020-07,绿色产业基金","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-guarantee-fund-abc","name":"国家融资担保基金有限责任公司","short_name":"国家融资担保基金","type":"institution","status":"current","cluster":"abc-invest","importance":2,"summary":"参股4.54%/66.1亿,2018-07","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-abc-honghui","name":"荆州慧和股权投资合伙企业(有限合伙)","short_name":"荆州慧和基金","type":"investor","status":"current","cluster":"abc-invest","importance":2,"summary":"94.57%/25.9亿,2018-03,股权投资(贵州友宏商贸GP)","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-a-1","from":"inv-cic-abc","to":"inv-huijin-abc","type":"ownership","label":"中投100%持汇金","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-2","from":"gov-state-council-abc","to":"inv-cic-abc","type":"ownership","label":"国务院100%持中投","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-3","from":"inv-huijin-abc","to":"co-abc","type":"ownership","label":"汇金持40.14%","percent":40.14,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-4","from":"inv-huijin-abc","to":"co-abc","type":"ownership","label":"汇金穿透40.54%","percent":40.5432,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-5","from":"gov-state-council-abc","to":"co-abc","type":"ownership","label":"国务院穿透40.54%","percent":40.5432,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-6","from":"gov-mof-abc","to":"co-abc","type":"ownership","label":"财政部直持35.29%","percent":35.29,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-7","from":"inv-hkscc-abc","to":"co-abc","type":"ownership","label":"港结算代理人持9.33%","percent":9.3276,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-8","from":"inv-hkex-abc","to":"co-abc","type":"ownership","label":"港交所穿透9.82%","percent":9.8163,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-9","from":"gov-hk-abc","to":"co-abc","type":"ownership","label":"香港特区政府穿透0.61%","percent":0.6054,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-10","from":"inv-ssf-abc","to":"co-abc","type":"ownership","label":"社保基金持6.72%","percent":6.72,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-11","from":"inv-pa-life-abc","to":"co-abc","type":"ownership","label":"平安人寿持1.67%","percent":1.67,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-12","from":"inv-pa-group-abc","to":"inv-pa-life-abc","type":"ownership","label":"中国平安99.54%持平安人寿","percent":99.5379,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-13","from":"inv-pa-group-abc","to":"co-abc","type":"ownership","label":"中国平安穿透1.66%","percent":1.6623,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-14","from":"gov-sasac-abc","to":"co-abc","type":"ownership","label":"国务院国资委穿透1.08%","percent":1.0802,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-15","from":"co-abc","to":"co-abc-licai","type":"ownership","label":"农银理财100%/120亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-16","from":"co-abc","to":"co-abc-finance","type":"ownership","label":"农银金融资产100%/200亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-17","from":"co-abc","to":"co-abc-lease","type":"ownership","label":"农银金租100%/95亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-18","from":"co-abc","to":"co-abc-xingye","type":"ownership","label":"农银报业100%/1.2亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-19","from":"co-abc","to":"co-abc-jingxian","type":"ownership","label":"京农银金融资产100%/1亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-20","from":"co-abc","to":"co-abc-village-taian","type":"ownership","label":"岱银村镇银行100%/1亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-21","from":"co-abc","to":"co-abc-village-taian2","type":"ownership","label":"岱岳村镇银行100%/8000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-22","from":"co-abc","to":"co-abc-village-tongan","type":"ownership","label":"同安农银村镇银行51%/1.5亿","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-23","from":"co-abc","to":"co-abc-village-yongkang","type":"ownership","label":"永康农银村镇银行100%/2.1亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-24","from":"co-abc","to":"inv-dajijin-abc","type":"investment","label":"国家大基金三期6.25%/215亿","percent":6.25,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-25","from":"co-abc","to":"inv-green-fund-abc","type":"investment","label":"国家绿色发展基金9.04%/885亿","percent":9.0395,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-26","from":"co-abc","to":"inv-guarantee-fund-abc","type":"investment","label":"国家融资担保基金4.54%/66.1亿","percent":4.5386,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-a-27","from":"co-abc","to":"co-abc-honghui","type":"investment","label":"荆州慧和基金94.57%/25.9亿","percent":94.57,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-abc-structure","title":"汇金40.54%(国务院穿透)+财政部35.29%双国资+平安人寿1.67%","text":"农业银行由中央汇金40.54%控股(直持40.14%+经汇金资管0.36%+经平安0.04%)，国务院经中投100%→汇金穿透40.54%；财政部直持35.29%；港结算代理人9.33%(H股名义)；社保6.72%；平安人寿1.67%(经平安集团99.54%)；国务院国资委经中远海运/中国烟草穿透1.08%。汇金系+财政部双国资结构。","sources":[src],"entity_ids":["inv-huijin-abc","gov-mof-abc","inv-pa-life-abc"]},
 {"id":"f-abc-sub","title":"农银理财120亿+农银金融资产200亿+农银金租95亿+村镇银行矩阵+国家大基金三期6.25%","text":"对外投资113条：农银理财(100%/120亿,2019-07)、农银金融资产(100%/200亿,2017-08,债转股)、农银金租(100%/95亿,2010-09)、农银报业(100%/1.2亿)、村镇银行矩阵(岱银/岱岳/同安51%/永康)；参股国家大基金三期(6.25%/215亿)、国家绿色发展基金(9.04%/885亿)、国家融资担保基金(4.54%/66.1亿)、荆州慧和基金(94.57%/25.9亿)。","sources":[src],"entity_ids":["co-abc-licai","co-abc-finance","co-abc-lease","inv-dajijin-abc"]},
]
d = {"schema_version":1,"meta":{"title":"农业银行 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-abc","as_of":today,"summary":"汇金40.54%(国务院穿透)+财政部35.29%双国资+平安人寿1.67%；农银理财120亿+农银金融资产200亿+农银金租95亿+村镇银行矩阵+国家大基金三期6.25%。","core_ids":["co-abc","inv-huijin-abc","gov-mof-abc"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/601288",exist_ok=True)
with open("companies/601288/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/601288/raw",exist_ok=True)
with open("data/mine/601288/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"中国农业银行股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["中央汇金投资有限责任公司",40.5432,"直持40.14%+经汇金资管0.36%+经平安0.04%"],["中华人民共和国国务院",40.5432,"经中投100%→汇金"],["中华人民共和国财政部",35.29,"直持"],["香港中央结算(代理人)有限公司",9.3276,"H股名义(含经平安0.60%)"],["香港交易及结算所有限公司",9.8163,"穿透(代理人9.33%+港结算0.44%+经平安0.05%)"],["香港特别行政区政府",0.6054,"经港交所6.17%"],["全国社会保障基金理事会",6.72,"直持"],["中国平安人寿保险股份有限公司",1.67,"直持1.67%+经汇金资管2.60%→平安99.54%穿透0.04%"],["中国平安保险(集团)股份有限公司",1.6623,"经平安人寿99.5379%"],["国务院国有资产监督管理委员会",1.0802,"经中远海运→中国远洋运输0.01%+经中国烟草总公司0.72%+经上海烟草0.36%"]],
      "invest":[["农银理财有限责任公司",100.0,"120亿2019-07"],["农银金融资产投资有限公司",100.0,"200亿2017-08债转股"],["农银金融租赁有限公司",100.0,"95亿2010-09"],["农银报业股份有限公司",100.0,"1.2亿2019-07"],["泰安岱银农银村镇银行股份有限公司",100.0,"1亿2012-05"],["泰安岱岳农银村镇银行股份有限公司",100.0,"8000万2012-05"],["厦门同安农银村镇银行有限责任公司",51.0,"1.5亿2012-05"],["浙江永康农银村镇银行有限责任公司",100.0,"2.1亿2012-04"],["国家集成电路产业投资基金三期股份有限公司",6.25,"215亿2024-05参股"],["国家绿色发展基金股份有限公司",9.0395,"885亿2020-07参股"],["国家融资担保基金有限责任公司",4.5386,"66.1亿2018-07参股"],["荆州慧和股权投资合伙企业(有限合伙)",94.57,"25.9亿2018-03"]]},f,ensure_ascii=False,indent=1)
print("wrote 601288: %d ents, %d rels" % (len(E),len(R)))