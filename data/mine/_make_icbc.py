# -*- coding: utf-8 -*-
"""Create ICBC (601398) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-601398-KUAICHA"

E = [
 {"id":"co-icbc","name":"中国工商银行股份有限公司","short_name":"工商银行","type":"company","status":"current","cluster":"root","importance":5,"summary":"宇宙行上市公司(601398.SH/1398.HK)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-huijin-icbc","name":"中央汇金投资有限责任公司","short_name":"中央汇金","type":"investor","status":"current","cluster":"icbc-sh","importance":5,"summary":"持35.07%(直持34.79%+经汇金资管0.28%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-cic-icbc","name":"中国投资有限责任公司","short_name":"中投公司","type":"investor","status":"current","cluster":"icbc-sh","importance":4,"summary":"100%持汇金→穿透35.07%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-state-council-icbc","name":"中华人民共和国国务院","short_name":"国务院","type":"investor","status":"current","cluster":"icbc-sh","importance":4,"summary":"100%持中投→汇金→穿透35.07%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-mof-icbc","name":"中华人民共和国财政部","short_name":"财政部","type":"investor","status":"current","cluster":"icbc-sh","importance":4,"summary":"直持31.14%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-icbc","name":"香港中央结算(代理人)有限公司","short_name":"港结算代理人","type":"investor","status":"current","cluster":"icbc-sh","importance":3,"summary":"持24.19%(H股名义)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-icbc","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"icbc-sh","importance":3,"summary":"穿透24.76%(代理人24.19%+港结算0.57%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-hk-icbc","name":"香港特别行政区政府","short_name":"香港特区政府","type":"investor","status":"current","cluster":"icbc-sh","importance":2,"summary":"经港交所6.17%穿透1.53%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-jpm-icbc","name":"摩根大通集团","short_name":"摩根大通","type":"investor","status":"current","cluster":"icbc-sh","importance":2,"summary":"经港交所4.21%穿透1.04%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-ssf-icbc","name":"全国社会保障基金理事会","short_name":"社保基金","type":"investor","status":"current","cluster":"icbc-sh","importance":2,"summary":"持3.46%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-csf-icbc","name":"中国证券金融股份有限公司","short_name":"证金公司","type":"investor","status":"current","cluster":"icbc-sh","importance":1,"summary":"持0.68%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-icbc-licai","name":"工银理财有限责任公司","short_name":"工银理财","type":"institution","status":"current","cluster":"icbc-sub","importance":5,"summary":"100%/160亿,2019-05,银行理财子公司","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-icbc-finance","name":"工银金融资产投资有限公司","short_name":"工银金融资产","type":"institution","status":"current","cluster":"icbc-sub","importance":5,"summary":"100%/270亿,2017-09,债转股/股权投资","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-icbc-lease","name":"工银金融租赁有限公司","short_name":"工银金融租赁","type":"institution","status":"current","cluster":"icbc-sub","importance":5,"summary":"100%/330亿,2007-11,融资租赁","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-icbc-fund","name":"工银瑞信基金管理有限公司","short_name":"工银瑞信基金","type":"institution","status":"current","cluster":"icbc-sub","importance":4,"summary":"80%/2亿,2005-06,公募基金","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-icbc-village-bishan","name":"重庆璧山工银村镇银行有限责任公司","short_name":"璧山工银村镇银行","type":"institution","status":"current","cluster":"icbc-sub","importance":2,"summary":"100%/1亿,2009-12,村镇银行","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-icbc-village-pinghu","name":"浙江平湖工银村镇银行股份有限公司","short_name":"平湖工银村镇银行","type":"institution","status":"current","cluster":"icbc-sub","importance":2,"summary":"60%/1.2亿,2009-12,村镇银行","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-dajijin-icbc","name":"国家集成电路产业投资基金三期股份有限公司","short_name":"国家大基金三期","type":"investor","status":"current","cluster":"icbc-invest","importance":4,"summary":"参股6.25%/215亿,2024-05,半导体产业基金","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-green-fund-icbc","name":"国家绿色发展基金股份有限公司","short_name":"国家绿色发展基金","type":"investor","status":"current","cluster":"icbc-invest","importance":3,"summary":"参股9.04%/80亿,2020-07,绿色产业基金","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-guarantee-fund-icbc","name":"国家融资担保基金有限责任公司","short_name":"国家融资担保基金","type":"institution","status":"current","cluster":"icbc-invest","importance":2,"summary":"参股4.54%/30亿,2018-07","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-i-1","from":"inv-cic-icbc","to":"inv-huijin-icbc","type":"ownership","label":"中投100%持汇金","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-2","from":"gov-state-council-icbc","to":"inv-cic-icbc","type":"ownership","label":"国务院100%持中投","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-3","from":"inv-huijin-icbc","to":"co-icbc","type":"ownership","label":"汇金持34.79%","percent":34.79,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-4","from":"inv-huijin-icbc","to":"co-icbc","type":"ownership","label":"汇金穿透35.07%","percent":35.07,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-5","from":"gov-state-council-icbc","to":"co-icbc","type":"ownership","label":"国务院穿透35.07%","percent":35.07,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-6","from":"gov-mof-icbc","to":"co-icbc","type":"ownership","label":"财政部直持31.14%","percent":31.14,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-7","from":"inv-hkscc-icbc","to":"co-icbc","type":"ownership","label":"港结算代理人持24.19%","percent":24.19,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-8","from":"inv-hkex-icbc","to":"co-icbc","type":"ownership","label":"港交所穿透24.76%","percent":24.76,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-9","from":"gov-hk-icbc","to":"co-icbc","type":"ownership","label":"香港特区政府穿透1.53%","percent":1.5277,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-10","from":"inv-jpm-icbc","to":"co-icbc","type":"ownership","label":"摩根大通穿透1.04%","percent":1.0424,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-11","from":"inv-ssf-icbc","to":"co-icbc","type":"ownership","label":"社保基金持3.46%","percent":3.46,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-12","from":"inv-csf-icbc","to":"co-icbc","type":"ownership","label":"证金公司持0.68%","percent":0.68,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-13","from":"co-icbc","to":"co-icbc-licai","type":"ownership","label":"工银理财100%/160亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-14","from":"co-icbc","to":"co-icbc-finance","type":"ownership","label":"工银金融资产100%/270亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-15","from":"co-icbc","to":"co-icbc-lease","type":"ownership","label":"工银金融租赁100%/330亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-16","from":"co-icbc","to":"co-icbc-fund","type":"ownership","label":"工银瑞信基金80%/2亿","percent":80.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-17","from":"co-icbc","to":"co-icbc-village-bishan","type":"ownership","label":"璧山工银村镇银行100%/1亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-18","from":"co-icbc","to":"co-icbc-village-pinghu","type":"ownership","label":"平湖工银村镇银行60%/1.2亿","percent":60.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-19","from":"co-icbc","to":"inv-dajijin-icbc","type":"investment","label":"国家大基金三期6.25%/215亿","percent":6.25,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-20","from":"co-icbc","to":"inv-green-fund-icbc","type":"investment","label":"国家绿色发展基金9.04%/80亿","percent":9.0395,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-i-21","from":"co-icbc","to":"inv-guarantee-fund-icbc","type":"investment","label":"国家融资担保基金4.54%/30亿","percent":4.5386,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-icbc-structure","title":"汇金35.07%(国务院穿透)+财政部31.14%双国资","text":"工商银行由中央汇金35.07%控股(直持34.79%+经汇金资管0.28%)，国务院经中投100%→汇金穿透35.07%；财政部直持31.14%；港结算代理人24.19%(H股名义)；香港特区政府经港交所穿透1.53%；社保3.46%；摩根大通1.04%。汇金系+财政部双国资结构。","sources":[src],"entity_ids":["inv-huijin-icbc","gov-mof-icbc","gov-state-council-icbc"]},
 {"id":"f-icbc-sub","title":"工银理财160亿+工银金融资产270亿+工银金融租赁330亿+瑞信基金80%+国家大基金三期6.25%","text":"对外投资73条：工银理财(100%/160亿,2019-05)、工银金融资产(100%/270亿,2017-09,债转股)、工银金融租赁(100%/330亿,2007-11)、工银瑞信基金(80%/2亿,2005-06)、璧山/平湖村镇银行；参股国家大基金三期(6.25%/215亿,2024-05)、国家绿色发展基金(9.04%/80亿)、国家融资担保基金(4.54%/30亿)。","sources":[src],"entity_ids":["co-icbc-licai","co-icbc-finance","co-icbc-lease","inv-dajijin-icbc"]},
]
d = {"schema_version":1,"meta":{"title":"工商银行 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-icbc","as_of":today,"summary":"汇金35.07%(国务院穿透)+财政部31.14%双国资；工银理财160亿+工银金融资产270亿+工银金融租赁330亿+瑞信基金80%+国家大基金三期6.25%。","core_ids":["co-icbc","inv-huijin-icbc","gov-mof-icbc"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/601398",exist_ok=True)
with open("companies/601398/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/601398/raw",exist_ok=True)
with open("data/mine/601398/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"中国工商银行股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["中央汇金投资有限责任公司",35.07,"直持34.79%+经汇金资管0.28%"],["中华人民共和国国务院",35.07,"经中投100%→汇金"],["中华人民共和国财政部",31.14,"直持"],["香港中央结算(代理人)有限公司",24.19,"H股名义"],["香港交易及结算所有限公司",24.76,"穿透(代理人24.19%+港结算0.57%)"],["香港特别行政区政府",1.5277,"经港交所6.17%"],["摩根大通集团",1.0424,"经港交所4.21%"],["全国社会保障基金理事会",3.46,"直持"],["中国证券金融股份有限公司",0.68,"直持"]],
      "invest":[["工银理财有限责任公司",100.0,"160亿2019-05"],["工银金融资产投资有限公司",100.0,"270亿2017-09债转股"],["工银金融租赁有限公司",100.0,"330亿2007-11"],["工银瑞信基金管理有限公司",80.0,"2亿2005-06"],["重庆璧山工银村镇银行有限责任公司",100.0,"1亿2009-12"],["浙江平湖工银村镇银行股份有限公司",60.0,"1.2亿2009-12"],["国家集成电路产业投资基金三期股份有限公司",6.25,"215亿2024-05参股"],["国家绿色发展基金股份有限公司",9.0395,"80亿2020-07参股"],["国家融资担保基金有限责任公司",4.5386,"30亿2018-07参股"]]},f,ensure_ascii=False,indent=1)
print("wrote 601398: %d ents, %d rels" % (len(E),len(R)))