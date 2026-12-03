# -*- coding: utf-8 -*-
"""Create Inovance (300124) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-300124-KUAICHA"

E = [
 {"id":"co-inovance","name":"深圳市汇川技术股份有限公司","short_name":"汇川技术","type":"company","status":"current","cluster":"root","importance":5,"summary":"工业自动化龙头上市公司(300124.SZ)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-inv","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"inv-sh","importance":3,"summary":"持14.76%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-inv","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"inv-sh","importance":2,"summary":"经港结算100%穿透14.76%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-liu-gw","name":"刘国伟","short_name":"刘国伟","type":"person","status":"current","cluster":"inv-sh","importance":3,"summary":"持2.87%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-li-jt","name":"李俊田","short_name":"李俊田","type":"person","status":"current","cluster":"inv-sh","importance":3,"summary":"持2.80%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-zhao-jr","name":"赵锦荣","short_name":"赵锦荣","type":"person","status":"current","cluster":"inv-sh","importance":2,"summary":"持2.39%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-tang-zx","name":"唐柱学","short_name":"唐柱学","type":"person","status":"current","cluster":"inv-sh","importance":2,"summary":"持2.20%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-liu-yx","name":"刘迎新","short_name":"刘迎新","type":"person","status":"current","cluster":"inv-sh","importance":2,"summary":"持1.94%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-li-f","name":"李芬","short_name":"李芬","type":"person","status":"current","cluster":"inv-sh","importance":2,"summary":"持1.53%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-yang-cl","name":"杨春禄","short_name":"杨春禄","type":"person","status":"current","cluster":"inv-sh","importance":2,"summary":"持1.52%(兼多区域子公司法人)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-liu-yc","name":"刘宇川","short_name":"刘宇川","type":"person","status":"current","cluster":"inv-sh","importance":2,"summary":"持1.42%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-suzhou","name":"苏州汇川智能装备有限公司","short_name":"苏州汇川智能装备","type":"company","status":"current","cluster":"inv-sub","importance":3,"summary":"100%/1.5亿,2026-09,智能装备制造","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-chuangxin","name":"江苏汇创睿昇创业投资合伙企业(有限合伙)","short_name":"汇创睿昇基金","type":"investor","status":"current","cluster":"inv-fund","importance":3,"summary":"42.80%/3亿,2026-01,创业投资(南通泽涌GP)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-suzhou-dianqi","name":"苏州汇川电气系统科技有限公司","short_name":"苏州汇川电气系统","type":"company","status":"current","cluster":"inv-sub","importance":3,"summary":"100%/2亿,2025-05,电线电缆/电气系统","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-beijing","name":"北京汇川技术有限公司","short_name":"北京汇川","type":"company","status":"current","cluster":"inv-sub","importance":3,"summary":"100%/3亿,2024-12,AI/电机/风电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-xian","name":"西安汇川技术有限公司","short_name":"西安汇川","type":"company","status":"current","cluster":"inv-sub","importance":3,"summary":"100%/5亿,2023-07,储能/电池/电机","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-xian-rd","name":"西安汇川技术研发中心有限公司","short_name":"西安汇川研发中心","type":"company","status":"current","cluster":"inv-sub","importance":2,"summary":"100%/1亿,2023-07,研发/软件","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-jinan","name":"济南汇川技术有限公司","short_name":"济南汇川","type":"company","status":"current","cluster":"inv-sub","importance":3,"summary":"100%/5.5亿,2023-01,工业自动控制/仪器仪表","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-nanjing-rd","name":"南京汇川技术研发中心有限公司","short_name":"南京汇川研发中心","type":"company","status":"current","cluster":"inv-sub","importance":2,"summary":"100%/4000万,2022-06,研发/软件","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-beijing-online","name":"北京汇川在线技术有限责任公司","short_name":"汇川在线","type":"company","status":"current","cluster":"inv-sub","importance":2,"summary":"100%/100万,2022-08,充电桩/储能/碳资产","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-inv-yingnuo","name":"苏州英诺汇创工业技术有限公司","short_name":"英诺汇创","type":"company","status":"current","cluster":"inv-sub","importance":2,"summary":"100%/3400万,2022-12,投资咨询/管理","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-v-1","from":"inv-hkscc-inv","to":"co-inovance","type":"ownership","label":"港结算持14.76%","percent":14.76,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-2","from":"inv-hkex-inv","to":"inv-hkscc-inv","type":"ownership","label":"港交所100%持港结算","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-3","from":"inv-hkex-inv","to":"co-inovance","type":"ownership","label":"港交所穿透14.76%","percent":14.76,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-4","from":"person-liu-gw","to":"co-inovance","type":"ownership","label":"刘国伟持2.87%","percent":2.87,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-5","from":"person-li-jt","to":"co-inovance","type":"ownership","label":"李俊田持2.80%","percent":2.8,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-6","from":"person-zhao-jr","to":"co-inovance","type":"ownership","label":"赵锦荣持2.39%","percent":2.39,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-7","from":"person-tang-zx","to":"co-inovance","type":"ownership","label":"唐柱学持2.20%","percent":2.2,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-8","from":"person-liu-yx","to":"co-inovance","type":"ownership","label":"刘迎新持1.94%","percent":1.94,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-9","from":"person-li-f","to":"co-inovance","type":"ownership","label":"李芬持1.53%","percent":1.53,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-10","from":"person-yang-cl","to":"co-inovance","type":"ownership","label":"杨春禄持1.52%","percent":1.52,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-11","from":"person-liu-yc","to":"co-inovance","type":"ownership","label":"刘宇川持1.42%","percent":1.42,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-12","from":"co-inovance","to":"co-inv-suzhou","type":"ownership","label":"苏州汇川智能装备100%/1.5亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-13","from":"co-inovance","to":"co-inv-chuangxin","type":"investment","label":"汇创睿昇基金42.80%/3亿","percent":42.796,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-14","from":"co-inovance","to":"co-inv-suzhou-dianqi","type":"ownership","label":"苏州汇川电气系统100%/2亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-15","from":"co-inovance","to":"co-inv-beijing","type":"ownership","label":"北京汇川100%/3亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-16","from":"co-inovance","to":"co-inv-xian","type":"ownership","label":"西安汇川100%/5亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-17","from":"co-inovance","to":"co-inv-xian-rd","type":"ownership","label":"西安汇川研发中心100%/1亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-18","from":"co-inovance","to":"co-inv-jinan","type":"ownership","label":"济南汇川100%/5.5亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-19","from":"co-inovance","to":"co-inv-nanjing-rd","type":"ownership","label":"南京汇川研发中心100%/4000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-20","from":"co-inovance","to":"co-inv-beijing-online","type":"ownership","label":"汇川在线100%/100万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-v-21","from":"co-inovance","to":"co-inv-yingnuo","type":"ownership","label":"英诺汇创100%/3400万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-inv-structure","title":"港结算14.76%+创始团队自然人分散持股(刘国伟2.87%/李俊田2.80%/赵锦荣2.39%等)无控股股东","text":"汇川技术由香港中央结算14.76%为第一大股东(名义)；创始团队自然人分散持股：刘国伟2.87%、李俊田2.80%、赵锦荣2.39%、唐柱学2.20%、刘迎新1.94%等合计约14.6%；无控股股东，管理层自然人合计持股分散。","sources":[src],"entity_ids":["inv-hkscc-inv","person-liu-gw","person-li-jt"]},
 {"id":"f-inv-portfolio","title":"区域子公司矩阵(苏州/北京/西安/济南/南京)+汇创睿昇基金42.80%","text":"对外投资65条：区域子公司矩阵(苏州汇川智能装备100%/1.5亿2026-09、苏州汇川电气系统100%/2亿2025-05、北京汇川100%/3亿2024-12、西安汇川100%/5亿2023-07、济南汇川100%/5.5亿2023-01、南京研发中心100%/4000万)；汇创睿昇创业投资基金42.80%/3亿(2026-01,南通泽涌GP)；汇川在线(充电桩/储能/碳资产)；英诺汇创(投资咨询)。","sources":[src],"entity_ids":["co-inv-suzhou","co-inv-xian","co-inv-beijing","co-inv-chuangxin"]},
]
d = {"schema_version":1,"meta":{"title":"汇川技术 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-inovance","as_of":today,"summary":"港结算14.76%+创始团队自然人分散持股(刘国伟2.87%/李俊田2.80%等)无控股股东；区域子公司矩阵(苏州/北京/西安/济南)+汇创睿昇基金42.80%。","core_ids":["co-inovance","inv-hkscc-inv","person-liu-gw"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/300124",exist_ok=True)
with open("companies/300124/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/300124/raw",exist_ok=True)
with open("data/mine/300124/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"深圳市汇川技术股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["香港中央结算有限公司",14.76,"港结算"],["香港交易及结算所有限公司",14.76,"经港结算100%"],["刘国伟",2.87,"自然人"],["李俊田",2.80,"自然人"],["赵锦荣",2.39,"自然人"],["唐柱学",2.20,"自然人"],["刘迎新",1.94,"自然人"],["李芬",1.53,"自然人"],["杨春禄",1.52,"自然人(兼多区域子公司法人)"],["刘宇川",1.42,"自然人"]],
      "invest":[["苏州汇川智能装备有限公司",100.0,"1.5亿2026-09智能装备"],["江苏汇创睿昇创业投资合伙企业(有限合伙)",42.796,"3亿2026-01基金"],["苏州汇川电气系统科技有限公司",100.0,"2亿2025-05电气系统"],["北京汇川技术有限公司",100.0,"3亿2024-12 AI/电机"],["西安汇川技术有限公司",100.0,"5亿2023-07储能"],["西安汇川技术研发中心有限公司",100.0,"1亿2023-07研发"],["济南汇川技术有限公司",100.0,"5.5亿2023-01工业自动控制"],["苏州英诺汇创工业技术有限公司",100.0,"3400万2022-12投资咨询"],["北京汇川在线技术有限责任公司",100.0,"100万2022-08充电桩/碳资产"],["南京汇川技术研发中心有限公司",100.0,"4000万2022-06研发"]]},f,ensure_ascii=False,indent=1)
print("wrote 300124: %d ents, %d rels" % (len(E),len(R)))