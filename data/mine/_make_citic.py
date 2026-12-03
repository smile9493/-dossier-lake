# -*- coding: utf-8 -*-
"""Create CITIC Securities (600030) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-600030-KUAICHA"

E = [
 {"id":"co-citic-sec","name":"中信证券股份有限公司","short_name":"中信证券","type":"company","status":"current","cluster":"root","importance":5,"summary":"券商龙头上市公司(600030.SH/6030.HK)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-citic-group","name":"中国中信集团有限公司","short_name":"中信集团","type":"investor","status":"current","cluster":"citic-sh","importance":5,"summary":"穿透12.62%(经中信盛荣25.6%+经中信盛星27.52%+经中信金融资产5.01%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-citic-co","name":"中国中信股份有限公司","short_name":"中信股份","type":"investor","status":"current","cluster":"citic-sh","importance":4,"summary":"持中信集团100%(经中信有限)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-citic-limited","name":"中国中信有限公司","short_name":"中信有限","type":"investor","status":"current","cluster":"citic-sh","importance":4,"summary":"中信股份100%持,持中信金融控股100%→中信证券22.64%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-citic-finance","name":"中国中信金融控股有限公司","short_name":"中信金融控股","type":"investor","status":"current","cluster":"citic-sh","importance":4,"summary":"持中信证券22.64%(2022-03新设金融控股平台)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-mof-citic","name":"中华人民共和国财政部","short_name":"财政部","type":"investor","status":"current","cluster":"citic-sh","importance":4,"summary":"穿透13.38%(经中信集团26.46%→中信金融资产→中信股份→中信有限→中信金融控股22.64%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-citic","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"citic-sh","importance":3,"summary":"穿透17.44%(港结算代理人13.99%+港结算3.35%+经平安/国寿/越秀等通道)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-citic","name":"香港中央结算(代理人)有限公司","short_name":"港结算代理人","type":"investor","status":"current","cluster":"citic-sh","importance":2,"summary":"持中信证券13.99%(含经平安/国寿/工行→中信金融资产通道)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-citic-sheng rong","name":"中信盛荣有限公司","short_name":"中信盛荣","type":"investor","status":"current","cluster":"citic-sh","importance":3,"summary":"持中信证券5.80%(中信集团100%持25.6%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-citic-shengxing","name":"中信盛星有限公司","short_name":"中信盛星","type":"investor","status":"current","cluster":"citic-sh","importance":3,"summary":"持中信证券6.23%(中信集团100%持27.52%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yuexiu","name":"广州越秀资本控股集团股份有限公司","short_name":"越秀资本","type":"investor","status":"current","cluster":"citic-sh","importance":3,"summary":"持中信证券5.78%(直持1.77%+经越秀资本控股4.01%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-citic-amc","name":"中国中信金融资产管理股份有限公司","short_name":"中信金融资产","type":"institution","status":"current","cluster":"citic-sh","importance":4,"summary":"财政部24.76%+中信集团26.46%持; 经国际控股持中信证券4.88%/5.01%通道","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-citic-amc-intl","name":"中国中信金融资产国际控股有限公司","short_name":"中信金融资产国际","type":"investor","status":"current","cluster":"citic-sh","importance":3,"summary":"中信金融资产100%持,持中信证券4.88%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-citic-baox","name":"中保融信私募基金有限公司","short_name":"中保融信","type":"investor","status":"current","cluster":"citic-sh","importance":2,"summary":"平安人寿13.51%+中国人寿19.59%合资持18.08%→中信金融资产→中信证券通道","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-chengdu-rc","name":"成都润成信商业管理有限公司","short_name":"成都润成信","type":"company","status":"current","cluster":"citic-sub","importance":3,"summary":"100%/23.3亿,2026-05新设,商业综合体管理","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tj-aochen","name":"天津奥宸科技有限公司","short_name":"天津奥宸","type":"company","status":"current","cluster":"citic-sub","importance":2,"summary":"100%/5.8亿,2026-05,信息技术服务","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hf-weineng","name":"合肥蔚能创新电池科技有限公司","short_name":"合肥蔚能电池","type":"company","status":"current","cluster":"citic-sub","importance":3,"summary":"100%/7亿,2026-04,动力电池/储能/充电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-tj-diantou","name":"天津电投豫能新能源投资合伙企业(有限合伙)","short_name":"电投豫能新能源","type":"investor","status":"current","cluster":"citic-fund","importance":3,"summary":"79.54%/38.4亿,2026-03,新能源投资平台","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuhan-weineng","name":"蔚科壹号(武汉)新能源技术有限公司","short_name":"蔚科壹号武汉","type":"company","status":"current","cluster":"citic-sub","importance":2,"summary":"100%/1.67亿,2025-10,储能/电池回收/充电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-sanya-lm","name":"三亚峦茂酒店管理有限公司","short_name":"三亚峦茂酒店","type":"company","status":"current","cluster":"citic-sub","importance":2,"summary":"100%/7.6亿,2025-08,酒店管理/园区","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hetian-xinhua","name":"和田新华能源开发有限责任公司","short_name":"和田新华能源","type":"company","status":"current","cluster":"citic-sub","importance":2,"summary":"100%/5亿,2025-06,水力发电","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-cs-1","from":"co-citic-group","to":"co-citic-co","type":"ownership","label":"中信集团持中信股份","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-2","from":"co-citic-co","to":"co-citic-limited","type":"ownership","label":"中信股份100%持中信有限","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-3","from":"co-citic-limited","to":"co-citic-finance","type":"ownership","label":"中信有限100%持中信金融控股","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-4","from":"co-citic-finance","to":"co-citic-sec","type":"ownership","label":"中信金融控股持22.64%","percent":22.64,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-5","from":"gov-mof-citic","to":"co-citic-group","type":"ownership","label":"财政部100%持中信集团","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-6","from":"gov-mof-citic","to":"co-citic-sec","type":"ownership","label":"财政部穿透13.38%","percent":13.3786,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-7","from":"co-citic-group","to":"co-citic-sheng rong","type":"ownership","label":"中信集团100%持中信盛荣","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-8","from":"co-citic-sheng rong","to":"co-citic-sec","type":"ownership","label":"中信盛荣持5.80%","percent":5.7958,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-9","from":"co-citic-group","to":"co-citic-shengxing","type":"ownership","label":"中信集团100%持中信盛星","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-10","from":"co-citic-shengxing","to":"co-citic-sec","type":"ownership","label":"中信盛星持6.23%","percent":6.2305,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-11","from":"gov-mof-citic","to":"co-citic-amc","type":"ownership","label":"财政部持中信金融资产24.76%","percent":24.76,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-12","from":"co-citic-group","to":"co-citic-amc","type":"ownership","label":"中信集团持中信金融资产26.46%","percent":26.46,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-13","from":"co-citic-amc","to":"co-citic-amc-intl","type":"ownership","label":"中信金融资产100%持国际控股","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-14","from":"co-citic-amc-intl","to":"co-citic-sec","type":"ownership","label":"国际控股持中信证券4.88%","percent":4.88,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-15","from":"inv-hkscc-citic","to":"co-citic-sec","type":"ownership","label":"港结算代理人持13.99%","percent":13.99,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-16","from":"inv-hkex-citic","to":"co-citic-sec","type":"ownership","label":"港交所穿透17.44%","percent":17.4444,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-17","from":"co-yuexiu","to":"co-citic-sec","type":"ownership","label":"越秀资本持5.78%","percent":5.78,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-18","from":"co-citic-sec","to":"co-chengdu-rc","type":"ownership","label":"成都润成信100%/23.3亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-19","from":"co-citic-sec","to":"co-tj-aochen","type":"ownership","label":"天津奥宸100%/5.8亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-20","from":"co-citic-sec","to":"co-hf-weineng","type":"ownership","label":"合肥蔚能电池100%/7亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-21","from":"co-citic-sec","to":"co-tj-diantou","type":"ownership","label":"电投豫能79.54%/38.4亿","percent":79.536,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-22","from":"co-citic-sec","to":"co-wuhan-weineng","type":"ownership","label":"蔚科壹号武汉100%/1.67亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-23","from":"co-citic-sec","to":"co-sanya-lm","type":"ownership","label":"三亚峦茂酒店100%/7.6亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cs-24","from":"co-citic-sec","to":"co-hetian-xinhua","type":"ownership","label":"和田新华能源100%/5亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-cs-structure","title":"中信集团22.64%(经中信金融控股)+财政部13.38%穿透+港交所17.44%","text":"中信证券由中信集团22.64%控股(经中信股份→中信有限→中信金融控股22.64%)；财政部经中信集团100%穿透13.38%(含经中信金融资产→国际控股4.88%通道)；港交所17.44%(港结算代理人13.99%含平安/国寿→中保融信→中信金融资产通道)；越秀资本5.78%。","sources":[src],"entity_ids":["co-citic-finance","gov-mof-citic","inv-hkex-citic"]},
 {"id":"f-cs-portfolio","title":"对外投资274条：新能源基金+不动产平台+商业管理矩阵","text":"对外投资274条以基建/能源基金+不动产平台为主：2026年成都润成信(23.3亿商业管理)/天津奥宸(5.8亿科技)/合肥蔚能电池(7亿)/电投豫能新能源(38.4亿)；2025年三亚峦茂酒店(7.6亿)/和田新华能源(5亿水力发电)；2023-24年山高滨莱高速(79.8亿)/盐城电投粤西(81亿)等基建能源基金+住房租赁/物业/仓储平台矩阵。","sources":[src],"entity_ids":["co-chengdu-rc","co-hf-weineng","co-tj-diantou"]},
]
d = {"schema_version":1,"meta":{"title":"中信证券 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-citic-sec","as_of":today,"summary":"中信集团22.64%(经中信金融控股)+财政部13.38%穿透+港交所17.44%；对外投资274条=新能源基金+不动产平台+商业管理矩阵。","core_ids":["co-citic-sec","co-citic-finance","gov-mof-citic"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/600030",exist_ok=True)
with open("companies/600030/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/600030/raw",exist_ok=True)
with open("data/mine/600030/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"中信证券股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["中国中信金融控股有限公司",22.64,"中信有限100%持→中信股份100%持→中信集团"],["中华人民共和国财政部",13.3786,"经中信集团100%穿透(含经中信金融资产→国际控股4.88%)"],["香港交易及结算所有限公司",17.4444,"穿透(港结算代理人13.99%+港结算3.35%+经平安/国寿通道)"],["香港中央结算(代理人)有限公司",13.99,"含经平安/国寿→中保融信→中信金融资产通道"],["中信盛荣有限公司",5.7958,"中信集团100%持25.6%"],["中信盛星有限公司",6.2305,"中信集团100%持27.52%"],["广州越秀资本控股集团股份有限公司",5.78,"直持1.77%+经越秀资本控股4.01%"],["中国中信集团有限公司",12.6187,"经中信盛荣+中信盛星+中信金融资产多链"]],
      "invest":[["成都润成信商业管理有限公司",100.0,"23.3亿2026-05新设"],["天津奥宸科技有限公司",100.0,"5.8亿2026-05"],["合肥蔚能创新电池科技有限公司",100.0,"7亿2026-04电池/储能"],["天津电投豫能新能源投资合伙企业(有限合伙)",79.536,"38.4亿2026-03新能源"],["蔚科壹号(武汉)新能源技术有限公司",100.0,"1.67亿2025-10储能"],["三亚峦茂酒店管理有限公司",100.0,"7.6亿2025-08酒店"],["和田新华能源开发有限责任公司",100.0,"5亿2025-06水力发电"]]},f,ensure_ascii=False,indent=1)
print("wrote 600030: %d ents, %d rels" % (len(E),len(R)))