# -*- coding: utf-8 -*-
"""Create SPDB (600000) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-600000-KUAICHA"

E = [
 {"id":"co-spdb","name":"上海浦东发展银行股份有限公司","short_name":"浦发银行","type":"company","status":"current","cluster":"root","importance":5,"summary":"全国性股份行上市公司(600000.SH)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-sh-intl","name":"上海国际集团有限公司","short_name":"上海国际集团","type":"investor","status":"current","cluster":"spdb-sh","importance":5,"summary":"第一大股东28.31%(直持21.28%+经国鑫2.84%+经国际投资4.19%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-sh-sasac","name":"上海市国有资产监督管理委员会","short_name":"上海市国资委","type":"investor","status":"current","cluster":"spdb-sh","importance":4,"summary":"实控人28.31%(经上海国际集团100%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-spdb-guoxin","name":"上海国鑫投资发展有限公司","short_name":"上海国鑫","type":"investor","status":"current","cluster":"spdb-sh","importance":3,"summary":"持2.84%(上海国际集团100%持)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-spdb-intl-invest","name":"上海国际集团投资有限公司","short_name":"上海国际投资","type":"investor","status":"current","cluster":"spdb-sh","importance":3,"summary":"持4.19%(上海国际集团100%持)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cm-bvi","name":"中国移动通信(BVI)有限公司","short_name":"中国移动BVI","type":"investor","status":"current","cluster":"spdb-sh","importance":4,"summary":"穿透18.18%(经中国移动有限100%→广东移动18.18%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cm-co","name":"中国移动通信有限公司","short_name":"中国移动有限","type":"investor","status":"current","cluster":"spdb-sh","importance":3,"summary":"BVI 100%持,持广东移动100%→浦发18.18%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cm-guangdong","name":"中国移动通信集团广东有限公司","short_name":"广东移动","type":"investor","status":"current","cluster":"spdb-sh","importance":3,"summary":"直持浦发18.18%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-sh-govt","name":"中华人民共和国","short_name":"中华人民共和国","type":"investor","status":"current","cluster":"spdb-sh","importance":3,"summary":"经中国移动BVI穿透18.18%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-fude-life","name":"富德生命人寿保险股份有限公司","short_name":"富德生命人寿","type":"investor","status":"current","cluster":"spdb-sh","importance":3,"summary":"持8.35%(传统产品)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-orient-am","name":"中国东方资产管理股份有限公司","short_name":"中国东方资产","type":"investor","status":"current","cluster":"spdb-sh","importance":3,"summary":"持4.51%(四大AMC之一)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-spdb-xinda","name":"信达投资有限公司","short_name":"信达投资","type":"investor","status":"current","cluster":"spdb-sh","importance":2,"summary":"持3.94%(信达系)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-spdb-licai","name":"浦银理财有限责任公司","short_name":"浦银理财","type":"institution","status":"current","cluster":"spdb-sub","importance":5,"summary":"100%/50亿,2022-01,银行理财子公司","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-spdb-xingqi","name":"上海星启恒泰企业管理合伙企业(有限合伙)","short_name":"星启恒泰","type":"investor","status":"current","cluster":"spdb-fund","importance":4,"summary":"58.33%/106.4亿,2025-12,企业管理(上海瑞景恒GP)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-green-spdb","name":"国家绿色发展基金股份有限公司","short_name":"国家绿色发展基金","type":"investor","status":"current","cluster":"spdb-invest","importance":3,"summary":"参股7.91%/885亿,2020-07,绿色产业基金","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-guarantee-spdb","name":"国家融资担保基金有限责任公司","short_name":"国家融资担保基金","type":"institution","status":"current","cluster":"spdb-invest","importance":2,"summary":"参股3.03%/66.1亿,2018-07","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-spdb-village-fengfeng","name":"扶风浦发村镇银行股份有限公司","short_name":"扶风浦发村镇银行","type":"institution","status":"current","cluster":"spdb-sub","importance":2,"summary":"51%/5000万,2017-09,村镇银行","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-spdb-village-yanlong","name":"黔西南义龙浦发村镇银行股份有限公司","short_name":"义龙浦发村镇银行","type":"institution","status":"current","cluster":"spdb-sub","importance":2,"summary":"51%/5000万,2017-04,村镇银行","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-spdb-village-tongliang","name":"重庆铜梁浦发村镇银行股份有限公司","short_name":"铜梁浦发村镇银行","type":"institution","status":"current","cluster":"spdb-sub","importance":2,"summary":"100%/5000万,2017-03,村镇银行","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-s-1","from":"gov-sh-sasac","to":"co-sh-intl","type":"ownership","label":"上海市国资委100%持上海国际集团","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-2","from":"co-sh-intl","to":"co-spdb","type":"ownership","label":"上海国际集团持28.31%","percent":28.31,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-3","from":"gov-sh-sasac","to":"co-spdb","type":"ownership","label":"上海市国资委穿透28.31%","percent":28.31,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-4","from":"co-sh-intl","to":"co-spdb-guoxin","type":"ownership","label":"上海国际集团100%持国鑫","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-5","from":"co-spdb-guoxin","to":"co-spdb","type":"ownership","label":"国鑫持2.84%","percent":2.84,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-6","from":"co-sh-intl","to":"co-spdb-intl-invest","type":"ownership","label":"上海国际集团100%持国际投资","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-7","from":"co-spdb-intl-invest","to":"co-spdb","type":"ownership","label":"国际投资持4.19%","percent":4.19,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-8","from":"co-cm-bvi","to":"co-cm-co","type":"ownership","label":"中国移动BVI 100%持中国移动有限","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-9","from":"co-cm-co","to":"co-cm-guangdong","type":"ownership","label":"中国移动有限100%持广东移动","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-10","from":"co-cm-guangdong","to":"co-spdb","type":"ownership","label":"广东移动持18.18%","percent":18.18,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-11","from":"gov-sh-govt","to":"co-cm-bvi","type":"ownership","label":"中华人民共和国持中国移动BVI","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-12","from":"gov-sh-govt","to":"co-spdb","type":"ownership","label":"中华人民共和国穿透18.18%","percent":18.18,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-13","from":"co-fude-life","to":"co-spdb","type":"ownership","label":"富德生命人寿持8.35%","percent":8.35,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-14","from":"co-orient-am","to":"co-spdb","type":"ownership","label":"中国东方资产持4.51%","percent":4.51,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-15","from":"co-spdb-xinda","to":"co-spdb","type":"ownership","label":"信达投资持3.94%","percent":3.94,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-16","from":"co-spdb","to":"co-spdb-licai","type":"ownership","label":"浦银理财100%/50亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-17","from":"co-spdb","to":"co-spdb-xingqi","type":"ownership","label":"星启恒泰58.33%/106.4亿","percent":58.331,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-18","from":"co-spdb","to":"inv-green-spdb","type":"investment","label":"国家绿色发展基金7.91%/885亿","percent":7.9096,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-19","from":"co-spdb","to":"inv-guarantee-spdb","type":"investment","label":"国家融资担保基金3.03%/66.1亿","percent":3.0257,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-20","from":"co-spdb","to":"co-spdb-village-fengfeng","type":"ownership","label":"扶风浦发村镇银行51%/5000万","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-21","from":"co-spdb","to":"co-spdb-village-yanlong","type":"ownership","label":"义龙浦发村镇银行51%/5000万","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-s-22","from":"co-spdb","to":"co-spdb-village-tongliang","type":"ownership","label":"铜梁浦发村镇银行100%/5000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-spdb-structure","title":"上海国际集团28.31%(上海国资委)+中国移动18.18%(经BVI)+富德生命8.35%+东方资产4.51%","text":"浦发银行由上海国际集团28.31%控股(直持21.28%+经国鑫2.84%+经国际投资4.19%)，上海市国资委实控；中国移动通信(BVI)穿透18.18%(经中国移动有限→广东移动)；富德生命人寿8.35%；中国东方资产管理4.51%(四大AMC)；信达投资3.94%(信达系)。上海国资+央企(移动)+险资+AMC多方参与。","sources":[src],"entity_ids":["co-sh-intl","co-cm-bvi","co-fude-life","co-orient-am"]},
 {"id":"f-spdb-sub","title":"浦银理财50亿+星启恒泰106亿+国家绿色发展基金7.91%+村镇银行矩阵","text":"对外投资46条：浦银理财(100%/50亿,2022-01,银行理财子公司)、上海星启恒泰企业管理(58.33%/106.4亿,2025-12,上海瑞景恒GP)、国家绿色发展基金(7.91%/885亿)、国家融资担保基金(3.03%/66.1亿)、村镇银行矩阵(扶风51%/义龙51%/铜梁100%)。","sources":[src],"entity_ids":["co-spdb-licai","co-spdb-xingqi","inv-green-spdb"]},
]
d = {"schema_version":1,"meta":{"title":"浦发银行 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-spdb","as_of":today,"summary":"上海国际集团28.31%(上海国资委)+中国移动18.18%(经BVI)+富德生命8.35%+东方资产4.51%；浦银理财50亿+星启恒泰106亿+国家绿色发展基金7.91%+村镇银行矩阵。","core_ids":["co-spdb","co-sh-intl","co-cm-bvi"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/600000",exist_ok=True)
with open("companies/600000/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/600000/raw",exist_ok=True)
with open("data/mine/600000/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"上海浦东发展银行股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["上海国际集团有限公司",28.31,"直持21.28%+经国鑫2.84%+经国际投资4.19%"],["上海市国有资产监督管理委员会",28.31,"经上海国际集团100%"],["中国移动通信(BVI)有限公司",18.18,"经中国移动有限100%→广东移动18.18%"],["富德生命人寿保险股份有限公司",8.35,"传统产品"],["中国东方资产管理股份有限公司",4.51,"四大AMC"],["上海国际集团投资有限公司",4.19,"上海国际集团100%持"],["信达投资有限公司",3.94,"信达系"]],
      "invest":[["浦银理财有限责任公司",100.0,"50亿2022-01"],["上海星启恒泰企业管理合伙企业(有限合伙)",58.331,"106.4亿2025-12企业管理"],["国家绿色发展基金股份有限公司",7.9096,"885亿2020-07参股"],["国家融资担保基金有限责任公司",3.0257,"66.1亿2018-07参股"],["扶风浦发村镇银行股份有限公司",51.0,"5000万2017-09"],["黔西南义龙浦发村镇银行股份有限公司",51.0,"5000万2017-04"],["重庆铜梁浦发村镇银行股份有限公司",100.0,"5000万2017-03"]]},f,ensure_ascii=False,indent=1)
print("wrote 600000: %d ents, %d rels" % (len(E),len(R)))