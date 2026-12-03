# -*- coding: utf-8 -*-
"""Create CATL (300750) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-300750-KUAICHA"

E = [
 {"id":"co-catl","name":"宁德时代新能源科技股份有限公司","short_name":"宁德时代","type":"company","status":"current","cluster":"root","importance":5,"summary":"动力电池全球龙头上市公司(300750.SZ/3750.HK)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-ruiting","name":"厦门瑞庭投资有限公司","short_name":"厦门瑞庭","type":"investor","status":"current","cluster":"catl-sh","importance":5,"summary":"第一大股东22.04%(曾毓群100%持)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-zeng","name":"曾毓群","short_name":"曾毓群","type":"person","status":"current","cluster":"catl-sh","importance":5,"summary":"创始人/实控人,经厦门瑞庭22.04%+经香港瑞华9.92%合计约22.04%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hk-ruihua","name":"香港瑞华投资有限公司","short_name":"香港瑞华","type":"investor","status":"current","cluster":"catl-sh","importance":4,"summary":"持9.92%(曾毓群100%持→厦门瑞庭45%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-huang","name":"黄世霖","short_name":"黄世霖","type":"person","status":"current","cluster":"catl-sh","importance":4,"summary":"联合创始人9.09%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-nb-lianhe","name":"宁波联合创新新能源投资管理合伙企业(有限合伙)","short_name":"宁波联合创新","type":"investor","status":"current","cluster":"catl-sh","importance":3,"summary":"持4.89%(裴振华79.91%持合伙企业)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-pei","name":"裴振华","short_name":"裴振华","type":"person","status":"current","cluster":"catl-sh","importance":3,"summary":"持宁波联合创新79.91%→穿透3.91%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-li-ping","name":"李平","short_name":"李平","type":"person","status":"current","cluster":"catl-sh","importance":2,"summary":"持4.27%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-catl","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"catl-sh","importance":3,"summary":"穿透22.02%(港结算17.30%+代理人4.72%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-catl","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"catl-sh","importance":2,"summary":"持17.30%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-storage","name":"宁德时代储能科技有限公司","short_name":"宁德时代储能","type":"company","status":"current","cluster":"catl-sub","importance":5,"summary":"100%/50亿,2026-10新设,储能系统集成/光伏/风电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-dianfu","name":"时代电服(厦门)控股有限公司","short_name":"时代电服","type":"company","status":"current","cluster":"catl-sub","importance":4,"summary":"100%/63亿,2026-08,换电/充电/整车销售平台","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-qirui","name":"宁德时代奇瑞(芜湖)新能源科技有限公司","short_name":"宁德时代奇瑞","type":"company","status":"current","cluster":"catl-sub","importance":4,"summary":"51%/5.1亿,2026-10,与奇瑞合资电池制造","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-fuding","name":"宁德时代(福鼎)新材料科技有限公司","short_name":"福鼎新材料","type":"company","status":"current","cluster":"catl-sub","importance":3,"summary":"100%/1.2亿,2026-11,新材料","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-suzhou","name":"宁德时代(苏州)储能技术有限公司","short_name":"苏州储能","type":"company","status":"current","cluster":"catl-sub","importance":3,"summary":"100%/3500万,2026-12,电池制造","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-yaan","name":"宁德时代(雅安)新材料科技有限公司","short_name":"雅安新材料","type":"company","status":"current","cluster":"catl-sub","importance":3,"summary":"100%/4亿,2026-08,有色金属冶炼/新材料","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-eeds","name":"宁德时代数据科技(鄂尔多斯)有限公司","short_name":"鄂尔多斯数据科技","type":"company","status":"current","cluster":"catl-sub","importance":3,"summary":"100%/1000万,2026-10,云计算/大数据/AI","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-yalong","name":"雅砻江牙根(甘孜州)水电开发有限公司","short_name":"雅砻江牙根水电","type":"company","status":"current","cluster":"catl-invest","importance":3,"summary":"10%参股5亿,2026-10,水力发电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-huaneng","name":"华能澜沧江古学(芒康)水电有限公司","short_name":"华能澜沧江水电","type":"company","status":"current","cluster":"catl-invest","importance":3,"summary":"11%参股6.16亿,2026-09,水力发电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-catl-chenyuan","name":"上海时代宸远创业投资合伙企业(有限合伙)","short_name":"时代宸远创投","type":"investor","status":"current","cluster":"catl-fund","importance":3,"summary":"26.64%参股4亿,2026-10,创业投资(厦门溥泉私募GP)","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-c-1","from":"person-zeng","to":"co-catl-ruiting","type":"ownership","label":"曾毓群持厦门瑞庭100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-2","from":"co-catl-ruiting","to":"co-catl","type":"ownership","label":"厦门瑞庭持22.04%","percent":22.04,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-3","from":"person-zeng","to":"co-hk-ruihua","type":"ownership","label":"曾毓群持香港瑞华45%→瑞庭","percent":45.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-4","from":"co-hk-ruihua","to":"co-catl","type":"ownership","label":"香港瑞华持9.92%","percent":9.918,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-5","from":"person-huang","to":"co-catl","type":"ownership","label":"黄世霖持9.09%","percent":9.09,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-6","from":"person-pei","to":"co-nb-lianhe","type":"ownership","label":"裴振华持宁波联合创新79.91%","percent":79.9075,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-7","from":"co-nb-lianhe","to":"co-catl","type":"ownership","label":"宁波联合创新持4.89%","percent":4.89,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-8","from":"person-pei","to":"co-catl","type":"ownership","label":"裴振华穿透3.91%","percent":3.9075,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-9","from":"person-li-ping","to":"co-catl","type":"ownership","label":"李平持4.27%","percent":4.27,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-10","from":"inv-hkscc-catl","to":"co-catl","type":"ownership","label":"港结算持17.30%","percent":17.3,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-11","from":"inv-hkex-catl","to":"co-catl","type":"ownership","label":"港交所穿透22.02%","percent":22.02,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-12","from":"co-catl","to":"co-catl-storage","type":"ownership","label":"宁德时代储能100%/50亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-13","from":"co-catl","to":"co-catl-dianfu","type":"ownership","label":"时代电服100%/63亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-14","from":"co-catl","to":"co-catl-qirui","type":"ownership","label":"宁德时代奇瑞51%/5.1亿","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-15","from":"co-catl","to":"co-catl-fuding","type":"ownership","label":"福鼎新材料100%/1.2亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-16","from":"co-catl","to":"co-catl-suzhou","type":"ownership","label":"苏州储能100%/3500万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-17","from":"co-catl","to":"co-catl-yaan","type":"ownership","label":"雅安新材料100%/4亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-18","from":"co-catl","to":"co-catl-eeds","type":"ownership","label":"鄂尔多斯数据科技100%/1000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-19","from":"co-catl","to":"co-catl-yalong","type":"investment","label":"雅砻江水电10%","percent":10.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-20","from":"co-catl","to":"co-catl-huaneng","type":"investment","label":"华能澜沧江水电11%","percent":11.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-c-21","from":"co-catl","to":"co-catl-chenyuan","type":"investment","label":"时代宸远创投26.64%","percent":26.6398,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-catl-structure","title":"曾毓群22.04%+黄世霖9.09%+裴振华系3.91%创始人团队控股","text":"宁德时代由曾毓群经厦门瑞庭22.04%(曾毓群100%持)+经香港瑞华9.92%合计约22.04%为第一大股东；黄世霖9.09%联合创始人；宁波联合创新4.89%(裴振华79.91%持→3.91%)；李平4.27%；港交所22.02%(港结算17.30%+代理人4.72%)。","sources":[src],"entity_ids":["co-catl-ruiting","person-huang","person-pei"]},
 {"id":"f-catl-portfolio","title":"储能科技50亿+时代电服63亿+奇瑞合资51%+水电参股(雅砻江/华能澜沧江)","text":"对外投资164条：宁德时代储能科技100%(50亿,2026-10新设,储能系统集成)、时代电服控股100%(63亿,换电/充电)、宁德时代奇瑞51%(10亿,与奇瑞合资)、福鼎/苏州/雅安/鄂尔多斯制造基地；参股雅砻江水电10%(5亿)/华能澜沧江11%(6.16亿)切入水电；时代宸远创投26.64%(厦门溥泉私募GP)。","sources":[src],"entity_ids":["co-catl-storage","co-catl-dianfu","co-catl-yalong"]},
]
d = {"schema_version":1,"meta":{"title":"宁德时代 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-catl","as_of":today,"summary":"曾毓群22.04%+黄世霖9.09%+裴振华系3.91%创始人团队控股；储能科技50亿+时代电服63亿+奇瑞合资51%+水电参股。","core_ids":["co-catl","co-catl-ruiting","person-zeng"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/300750",exist_ok=True)
with open("companies/300750/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/300750/raw",exist_ok=True)
with open("data/mine/300750/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"宁德时代新能源科技股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["厦门瑞庭投资有限公司",22.04,"曾毓群100%持"],["香港瑞华投资有限公司",9.918,"曾毓群100%持→瑞庭45%"],["黄世霖",9.09,"联合创始人"],["宁波联合创新新能源投资管理合伙企业(有限合伙)",4.89,"裴振华79.91%持"],["香港中央结算有限公司",17.3,"港结算"],["李平",4.27,"自然人"],["裴振华",3.9075,"经宁波联合创新79.91%"]],
      "invest":[["宁德时代储能科技有限公司",100.0,"50亿2026-10新设储能"],["时代电服(厦门)控股有限公司",100.0,"63亿2026-08换电"],["宁德时代奇瑞(芜湖)新能源科技有限公司",51.0,"5.1亿2026-10奇瑞合资"],["宁德时代(福鼎)新材料科技有限公司",100.0,"1.2亿2026-11"],["宁德时代(苏州)储能技术有限公司",100.0,"3500万2026-12"],["宁德时代(雅安)新材料科技有限公司",100.0,"4亿2026-08"],["宁德时代数据科技(鄂尔多斯)有限公司",100.0,"1000万2026-10"],["雅砻江牙根(甘孜州)水电开发有限公司",10.0,"5亿2026-10参股"],["华能澜沧江古学(芒康)水电有限公司",11.0,"6.16亿2026-09参股"],["上海时代宸远创业投资合伙企业(有限合伙)",26.6398,"4亿2026-10创投"]]},f,ensure_ascii=False,indent=1)
print("wrote 300750: %d ents, %d rels" % (len(E),len(R)))