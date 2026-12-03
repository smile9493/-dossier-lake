# -*- coding: utf-8 -*-
"""Create UnionPay and Shouyu dossiers."""
import json, datetime, os
today = datetime.date.today().isoformat()

# ========== 中国银联 ==========
src = "S-UNIONPAY-KUAICHA"
E = [
 {"id":"co-unionpay","name":"中国银联股份有限公司","short_name":"中国银联","type":"company","status":"current","cluster":"root","importance":5,"summary":"国家级银行卡清算机构(银联商务59.68%母公司)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-mof","name":"中华人民共和国财政部","short_name":"财政部","type":"investor","status":"current","cluster":"up-sh","importance":4,"summary":"穿透14.32%(经六大行/光大/中信/人寿)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-huijin","name":"中央汇金投资有限责任公司","short_name":"中央汇金","type":"investor","status":"current","cluster":"up-sh","importance":4,"summary":"穿透13.75%(经六大行/恒丰/光大)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-cic","name":"中国投资有限责任公司","short_name":"中投公司","type":"investor","status":"current","cluster":"up-sh","importance":3,"summary":"经汇金100%穿透13.75%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-state-council","name":"中华人民共和国国务院","short_name":"国务院","type":"investor","status":"current","cluster":"up-sh","importance":4,"summary":"经中投100%穿透13.75%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"up-sh","importance":3,"summary":"穿透11.73%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-pbc","name":"中国人民银行","short_name":"人民银行","type":"investor","status":"current","cluster":"up-sh","importance":3,"summary":"经印钞造币7.02%+存款保险0.07%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-printing","name":"中国印钞造币集团有限公司","short_name":"印钞造币","type":"investor","status":"current","cluster":"up-sh","importance":3,"summary":"直持7.02%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-ccb","name":"中国建设银行股份有限公司","short_name":"建设银行","type":"investor","status":"current","cluster":"up-sh","importance":3,"summary":"直持6.89%+经建信信托穿透","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-icbc","name":"中国工商银行股份有限公司","short_name":"工商银行","type":"investor","status":"current","cluster":"up-sh","importance":3,"summary":"直持5.54%+经工银投资穿透","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-upms","name":"银联商务支付股份有限公司","short_name":"银联商务","type":"institution","status":"current","cluster":"up-invest","importance":5,"summary":"银联持59.68%(直持4.14%+经联银创投55.54%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-lianyin","name":"上海联银创业投资有限公司","short_name":"联银创投","type":"investor","status":"current","cluster":"up-sub","importance":3,"summary":"银联100%持55.54%","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-u1","from":"gov-mof","to":"co-unionpay","type":"ownership","label":"财政部穿透14.32%","percent":14.3187,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u2","from":"inv-huijin","to":"co-unionpay","type":"ownership","label":"汇金穿透13.75%","percent":13.7486,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u3","from":"inv-cic","to":"inv-huijin","type":"ownership","label":"中投100%持汇金","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u4","from":"gov-state-council","to":"inv-cic","type":"ownership","label":"国务院100%持中投","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u5","from":"gov-state-council","to":"co-unionpay","type":"ownership","label":"国务院穿透13.75%","percent":13.7481,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u6","from":"inv-hkex","to":"co-unionpay","type":"ownership","label":"港交所穿透11.73%","percent":11.732,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u7","from":"gov-pbc","to":"co-printing","type":"ownership","label":"人民银行100%持印钞造币","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u8","from":"co-printing","to":"co-unionpay","type":"ownership","label":"印钞造币持7.02%","percent":7.017,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u9","from":"co-ccb","to":"co-unionpay","type":"ownership","label":"建行持6.92%","percent":6.9159,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u10","from":"co-icbc","to":"co-unionpay","type":"ownership","label":"工行持5.56%","percent":5.5572,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u11","from":"co-unionpay","to":"co-upms","type":"ownership","label":"银联持银联商务59.68%","percent":59.6796,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u12","from":"co-unionpay","to":"co-lianyin","type":"ownership","label":"银联100%持联银创投","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-u13","from":"co-lianyin","to":"co-upms","type":"ownership","label":"联银创投持55.54%","percent":55.5362,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-up-structure","title":"财政部14.32%+汇金13.75%+中投13.75%+国务院13.75%国家层级穿透","text":"中国银联股东穿透链覆盖财政部(经六大行/光大/中信/人寿)、中央汇金(经建行/工行/农行/中行/恒丰/光大)、中投、国务院、港交所、人民银行(经印钞造币7.02%)、建行6.92%、工行5.56%——国家级金融基础设施。银联持银联商务59.68%(经联银创投55.54%)。","sources":[src],"entity_ids":["gov-mof","inv-huijin","gov-state-council","gov-pbc"]},
]
d = {"schema_version":1,"meta":{"title":"中国银联 完整资本网络调查","subtitle":"资本网络穿透调查（扩散圆心·国家级金融基础设施）","root_id":"co-unionpay","as_of":today,"summary":"财政部14.32%+汇金13.75%+中投13.75%+国务院13.75%国家层级穿透；港交所11.73%；人民银行7.10%+印钞造币7.02%；建行6.92%+工行5.56%；持银联商务59.68%","core_ids":["co-unionpay","gov-mof","inv-huijin"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/unionpay",exist_ok=True)
with open("companies/unionpay/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
print("wrote unionpay: %d entities, %d rels" % (len(E),len(R)))

# ========== 首誉光控 ==========
src2 = "S-SHOUYU-KUAICHA"
E2 = [
 {"id":"co-shouyu","name":"首誉光控资产管理有限公司","short_name":"首誉光控","type":"company","status":"current","cluster":"root","importance":4,"summary":"光大系+中邮系合资资管(持光际尚嘉52.01%→银联商务9.34%)","aliases":[],"sources":[src2],"fields":[],"facts":[]},
 {"id":"co-zhongyou","name":"中邮创业基金管理股份有限公司","short_name":"中邮创业","type":"investor","status":"current","cluster":"sy-sh","importance":3,"summary":"持51%(首创证券46.37%持中邮)","aliases":[],"sources":[src2],"fields":[],"facts":[]},
 {"id":"co-guangda-kv","name":"光大控股创业投资(深圳)有限公司","short_name":"光大创投","type":"investor","status":"current","cluster":"sy-sh","importance":3,"summary":"持49%(光大系,经宜兴光控→重庆光控)","aliases":[],"sources":[src2],"fields":[],"facts":[]},
 {"id":"co-guangda-hold","name":"中国光大控股有限公司","short_name":"光大控股","type":"investor","status":"current","cluster":"sy-sh","importance":3,"summary":"持49%(经光大集团(港)→Datten→Honorich→光大控股→创投→宜兴光控→重庆光控)","aliases":[],"sources":[src2],"fields":[],"facts":[]},
 {"id":"co-cq-guangkong","name":"重庆光控企业管理咨询有限公司","short_name":"重庆光控","type":"investor","status":"current","cluster":"sy-sh","importance":2,"summary":"持49%(宜兴光控100%持)","aliases":[],"sources":[src2],"fields":[],"facts":[]},
 {"id":"co-yixing-guangkong","name":"宜兴光控投资有限公司","short_name":"宜兴光控","type":"investor","status":"current","cluster":"sy-sh","importance":2,"summary":"持49%(光大创投100%持)","aliases":[],"sources":[src2],"fields":[],"facts":[]},
 {"id":"co-guangda-group","name":"中国光大集团股份公司","short_name":"光大集团","type":"investor","status":"current","cluster":"sy-sh","importance":3,"summary":"穿透24.37%(经光大集团(港)→Datten→Honorich→光大控股→创投→宜兴光控→重庆光控→49%)","aliases":[],"sources":[src2],"fields":[],"facts":[]},
 {"id":"co-shouchuang","name":"首创证券股份有限公司","short_name":"首创证券","type":"investor","status":"current","cluster":"sy-sh","importance":3,"summary":"经中邮创业46.37%→51%持首誉23.65%","aliases":[],"sources":[src2],"fields":[],"facts":[]},
 {"id":"co-upms","name":"银联商务支付股份有限公司","short_name":"银联商务","type":"institution","status":"current","cluster":"sy-invest","importance":4,"summary":"首誉光控持光际尚嘉→银联商务9.34%","aliases":[],"sources":[src2],"fields":[],"facts":[]},
 {"id":"co-guangji","name":"光际尚嘉咨询(北京)有限公司","short_name":"光际尚嘉","type":"investor","status":"current","cluster":"sy-invest","importance":3,"summary":"首誉光控持52.01%→光际尚嘉持银联商务9.34%","aliases":[],"sources":[src2],"fields":[],"facts":[]},
]
R2 = [
 {"id":"r-s1","from":"co-zhongyou","to":"co-shouyu","type":"ownership","label":"中邮创业持51%","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s2","from":"co-guangda-kv","to":"co-shouyu","type":"ownership","label":"光大创投持49%","percent":49.0,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s3","from":"co-guangda-hold","to":"co-guangda-kv","type":"ownership","label":"光大控股100%持创投","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s4","from":"co-yixing-guangkong","to":"co-guangda-kv","type":"ownership","label":"光大创投100%持宜兴光控","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s5","from":"co-cq-guangkong","to":"co-yixing-guangkong","type":"ownership","label":"宜兴光控100%持重庆光控","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s6","from":"co-guangda-kv","to":"co-cq-guangkong","type":"ownership","label":"重庆光控持49%","percent":49.0,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s7","from":"co-guangda-group","to":"co-guangda-hold","type":"ownership","label":"光大集团持光大控股(经港主体)","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s8","from":"co-guangda-group","to":"co-shouyu","type":"ownership","label":"光大集团穿透24.37%","percent":24.3726,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s9","from":"co-shouchuang","to":"co-zhongyou","type":"ownership","label":"首创证券持中邮46.37%","percent":46.37,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s10","from":"co-shouchuang","to":"co-shouyu","type":"ownership","label":"首创证券穿透23.65%","percent":23.6487,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s11","from":"co-shouyu","to":"co-guangji","type":"ownership","label":"首誉光控持光际尚嘉52.01%","percent":52.0144,"date":today,"status":"current","nature":"capital","sources":[src2]},
 {"id":"r-s12","from":"co-guangji","to":"co-upms","type":"ownership","label":"光际尚嘉持银联商务9.34%","percent":9.3413,"date":today,"status":"current","nature":"capital","sources":[src2]},
]
F2 = [
 {"id":"f-sy-structure","title":"中邮创业51%+光大系49%双GP结构,光大集团穿透24.37%","text":"首誉光控由中邮创业基金51%(首创证券46.37%持中邮)+光大系49%(光大集团→光大控股→创投→宜兴光控→重庆光控)合资设立；光大集团穿透24.37%(经光大集团(港)→Datten→Honorich多层嵌套)；首创证券穿透23.65%。首誉光控持光际尚嘉52.01%→银联商务9.34%。","sources":[src2],"entity_ids":["co-zhongyou","co-guangda-kv","co-guangda-group"]},
]
d2 = {"schema_version":1,"meta":{"title":"首誉光控 完整资本网络调查","subtitle":"资本网络穿透调查（扩散圆心·光大系资管平台）","root_id":"co-shouyu","as_of":today,"summary":"中邮创业51%+光大系49%双GP结构；光大集团穿透24.37%(经港主体多层嵌套)；持光际尚嘉52.01%→银联商务9.34%","core_ids":["co-shouyu","co-zhongyou","co-guangda-kv"],"language":"zh-CN","navigation":[]},"entities":E2,"relationships":R2,"sources":[{"id":src2,"title":"快查 持股穿透(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F2,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/shouyu",exist_ok=True)
with open("companies/shouyu/dossier.json","w",encoding="utf-8") as f: json.dump(d2,f,ensure_ascii=False,indent=1)
print("wrote shouyu: %d entities, %d rels" % (len(E2),len(R2)))