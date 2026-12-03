# -*- coding: utf-8 -*-
"""Create China Nuclear Power (601985) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-601985-KUAICHA"

E = [
 {"id":"co-cnp","name":"中国核能电力股份有限公司","short_name":"中国核电","type":"company","status":"current","cluster":"root","importance":5,"summary":"核电运营龙头上市公司(601985.SH)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cncg","name":"中国核工业集团有限公司","short_name":"中核集团","type":"investor","status":"current","cluster":"cnp-sh","importance":5,"summary":"第一大股东55.67%(国务院国资委93.69%持)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-sasac-cnp","name":"国务院国有资产监督管理委员会","short_name":"国务院国资委","type":"investor","status":"current","cluster":"cnp-sh","importance":4,"summary":"穿透57.32%(经中核集团93.69%→55.67%+经国新→国新产业4.83%+经三峡0.24%+经中远/平安等)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-ssf","name":"全国社会保障基金理事会","short_name":"社保基金","type":"investor","status":"current","cluster":"cnp-sh","importance":3,"summary":"持10.54%(经中核集团3.51%+直持7.02%+经华能/浙能0.01%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-cn-xinc","name":"中国国新控股有限责任公司","short_name":"中国国新","type":"investor","status":"current","cluster":"cnp-sh","importance":3,"summary":"经国新产业资本4.83%穿透","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-gx-cycap","name":"国新产业资本管理有限公司","short_name":"国新产业资本","type":"investor","status":"current","cluster":"cnp-sh","importance":3,"summary":"中国国新100%持,持中国核电4.83%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-pingan-life","name":"中国平安人寿保险股份有限公司","short_name":"平安人寿","type":"investor","status":"current","cluster":"cnp-sh","importance":3,"summary":"持4.36%(直持4.28%+经浙能0.08%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-pa-group","name":"中国平安保险(集团)股份有限公司","short_name":"中国平安","type":"investor","status":"current","cluster":"cnp-sh","importance":3,"summary":"经平安人寿99.54%持4.34%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-zj-power","name":"浙江浙能电力股份有限公司","short_name":"浙能电力","type":"investor","status":"current","cluster":"cnp-sh","importance":2,"summary":"持2.26%(平安人寿经浙能穿透)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-sanxia","name":"中国长江三峡集团有限公司","short_name":"三峡集团","type":"investor","status":"current","cluster":"cnp-sh","importance":2,"summary":"穿透0.24%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-cnp","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"cnp-sh","importance":2,"summary":"穿透3.29%(港结算1.73%+经平安多条通道)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-cnp","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"cnp-sh","importance":2,"summary":"持1.73%(经平安通道0.12%+直持1.58%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-maoming","name":"中核(茂名)核能有限公司","short_name":"茂名核能","type":"company","status":"current","cluster":"cnp-sub","importance":3,"summary":"60%/3亿,2026-11新设,核电项目","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-shandong","name":"中核(山东)能源发展有限公司","short_name":"山东核能","type":"company","status":"current","cluster":"cnp-sub","importance":3,"summary":"100%/5亿,2025-09,核电项目","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-beijing","name":"中核核能开发(北京)有限公司","short_name":"北京核能开发","type":"company","status":"current","cluster":"cnp-sub","importance":3,"summary":"100%/5亿,2025-01,发电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-yulin","name":"中核玉林核电有限公司","short_name":"玉林核电","type":"company","status":"current","cluster":"cnp-sub","importance":3,"summary":"51%/4.03亿,2024-03,核电项目","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-zhuanghe","name":"中核大唐庄河核电有限公司","short_name":"庄河核电","type":"company","status":"current","cluster":"cnp-sub","importance":3,"summary":"51%/2.55亿,2023-04,与大唐合资核电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-maoming-green","name":"中核东华茂名绿能有限公司","short_name":"茂名绿能","type":"company","status":"current","cluster":"cnp-sub","importance":3,"summary":"51%/2.55亿,2022-10,热力/发电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-ops","name":"中核运维技术有限公司","short_name":"中核运维","type":"company","status":"current","cluster":"cnp-sub","importance":3,"summary":"51%/1.53亿,2023-09,核电运维/检修","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-shandong-tech","name":"中核(山东)技术服务有限公司","short_name":"山东技术服务","type":"company","status":"current","cluster":"cnp-sub","importance":2,"summary":"100%/2亿,2022-05,技术服务/物业","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-tianwan-fund","name":"中核田湾(北京)核电股权投资基金合伙企业(有限合伙)","short_name":"田湾核电基金","type":"investor","status":"current","cluster":"cnp-fund","importance":3,"summary":"18.59%/2.79亿,2025-06,股权投资基金(广州金宏GP)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cnp-carbon","name":"中核碳资产经营有限公司","short_name":"中核碳资产","type":"company","status":"current","cluster":"cnp-invest","importance":3,"summary":"12.95%/1500万,2022-05,碳资产/碳减排","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-cn-1","from":"gov-sasac-cnp","to":"co-cncg","type":"ownership","label":"国务院国资委93.69%持中核集团","percent":93.69,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-2","from":"co-cncg","to":"co-cnp","type":"ownership","label":"中核集团持55.67%","percent":55.67,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-3","from":"gov-sasac-cnp","to":"co-cnp","type":"ownership","label":"国务院国资委穿透57.32%","percent":57.3176,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-4","from":"inv-ssf","to":"co-cncg","type":"ownership","label":"社保基金持中核集团6.31%","percent":6.31,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-5","from":"inv-ssf","to":"co-cncg","type":"ownership","label":"社保持中核集团穿透","percent":3.5128,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-6","from":"inv-ssf","to":"co-cnp","type":"ownership","label":"社保穿透10.54%","percent":10.5424,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-7","from":"inv-cn-xinc","to":"co-gx-cycap","type":"ownership","label":"中国国新100%持国新产业资本","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-8","from":"co-gx-cycap","to":"co-cnp","type":"ownership","label":"国新产业资本持4.83%","percent":4.83,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-9","from":"inv-pa-group","to":"inv-pingan-life","type":"ownership","label":"中国平安99.54%持平安人寿","percent":99.5379,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-10","from":"inv-pingan-life","to":"co-cnp","type":"ownership","label":"平安人寿持4.36%","percent":4.36,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-11","from":"inv-pa-group","to":"co-cnp","type":"ownership","label":"中国平安穿透4.34%","percent":4.3398,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-12","from":"co-sanxia","to":"co-cnp","type":"ownership","label":"三峡集团穿透0.24%","percent":0.2431,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-13","from":"inv-hkscc-cnp","to":"co-cnp","type":"ownership","label":"港结算持1.73%","percent":1.7342,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-14","from":"inv-hkex-cnp","to":"co-cnp","type":"ownership","label":"港交所穿透3.29%","percent":3.2943,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-15","from":"co-cnp","to":"co-cnp-maoming","type":"ownership","label":"茂名核能60%/3亿","percent":60.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-16","from":"co-cnp","to":"co-cnp-shandong","type":"ownership","label":"山东核能100%/5亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-17","from":"co-cnp","to":"co-cnp-beijing","type":"ownership","label":"北京核能开发100%/5亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-18","from":"co-cnp","to":"co-cnp-yulin","type":"ownership","label":"玉林核电51%/4.03亿","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-19","from":"co-cnp","to":"co-cnp-zhuanghe","type":"ownership","label":"庄河核电51%/2.55亿","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-20","from":"co-cnp","to":"co-cnp-maoming-green","type":"ownership","label":"茂名绿能51%/2.55亿","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-21","from":"co-cnp","to":"co-cnp-ops","type":"ownership","label":"中核运维51%/1.53亿","percent":51.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-22","from":"co-cnp","to":"co-cnp-shandong-tech","type":"ownership","label":"山东技术服务100%/2亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-23","from":"co-cnp","to":"co-cnp-tianwan-fund","type":"investment","label":"田湾核电基金18.59%","percent":18.5876,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-cn-24","from":"co-cnp","to":"co-cnp-carbon","type":"investment","label":"中核碳资产12.95%","percent":12.947,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-cnp-structure","title":"中核集团55.67%+国务院国资委57.32%穿透+社保10.54%+国新4.83%","text":"中国核电由中核集团55.67%控股(国务院国资委93.69%持中核集团)；国务院国资委穿透57.32%(含经国新→国新产业4.83%+经三峡0.24%+经中远/平安通道)；社保基金10.54%(经中核集团3.51%+直持7.02%)；中国国新4.83%(经国新产业资本)；平安人寿4.36%(经平安集团99.54%)。","sources":[src],"entity_ids":["co-cncg","gov-sasac-cnp","inv-ssf"]},
 {"id":"f-cnp-portfolio","title":"核电项目公司矩阵：茂名60%/山东100%/玉林51%/庄河51%+田湾基金18.59%+碳资产12.95%","text":"对外投资51条：核电项目公司矩阵(茂名核能60%/3亿2026-11、山东核能100%/5亿2025-09、玉林核电51%/4.03亿、庄河核电51%/2.55亿与大唐合资、茂名绿能51%、中核运维51%/1.53亿运维)、北京核能开发100%/5亿、田湾核电股权投资基金18.59%/2.79亿、中核碳资产12.95%/1500万。","sources":[src],"entity_ids":["co-cnp-maoming","co-cnp-shandong","co-cnp-yulin"]},
]
d = {"schema_version":1,"meta":{"title":"中国核电 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-cnp","as_of":today,"summary":"中核集团55.67%控股(国务院国资委57.32%穿透)+社保10.54%+国新4.83%；核电项目公司矩阵(茂名/山东/玉林/庄河)+田湾基金+碳资产。","core_ids":["co-cnp","co-cncg","gov-sasac-cnp"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/601985",exist_ok=True)
with open("companies/601985/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/601985/raw",exist_ok=True)
with open("data/mine/601985/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"中国核能电力股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["中国核工业集团有限公司",55.67,"国务院国资委93.69%持"],["国务院国有资产监督管理委员会",57.3176,"经中核集团93.69%→55.67%+经国新→国新产业4.83%+经三峡0.24%"],["全国社会保障基金理事会",10.5424,"经中核集团3.51%+直持7.02%"],["中国国新控股有限责任公司",4.83,"经国新产业资本100%"],["国新产业资本管理有限公司",4.83,"中国国新100%持"],["中国平安人寿保险股份有限公司",4.36,"直持4.28%+经浙能0.08%"],["中国平安保险(集团)股份有限公司",4.3398,"经平安人寿99.5379%"],["浙江浙能电力股份有限公司",2.26,"平安人寿经浙能穿透"],["中国长江三峡集团有限公司",0.2431,"穿透"],["香港中央结算有限公司",1.7342,"港结算"]],
      "invest":[["中核(茂名)核能有限公司",60.0,"3亿2026-11新设"],["中核(山东)能源发展有限公司",100.0,"5亿2025-09"],["中核核能开发(北京)有限公司",100.0,"5亿2025-01"],["中核玉林核电有限公司",51.0,"4.03亿2024-03"],["中核大唐庄河核电有限公司",51.0,"2.55亿2023-04大唐合资"],["中核东华茂名绿能有限公司",51.0,"2.55亿2022-10"],["中核运维技术有限公司",51.0,"1.53亿2023-09运维"],["中核(山东)技术服务有限公司",100.0,"2亿2022-05"],["中核田湾(北京)核电股权投资基金合伙企业(有限合伙)",18.5876,"2.79亿2025-06基金"],["中核碳资产经营有限公司",12.947,"1500万2022-05碳资产"]]},f,ensure_ascii=False,indent=1)
print("wrote 601985: %d ents, %d rels" % (len(E),len(R)))