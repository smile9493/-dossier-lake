# -*- coding: utf-8 -*-
"""Create Huayou Cobalt (603799) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-603799-KUAICHA"

E = [
 {"id":"co-hy","name":"浙江华友钴业股份有限公司","short_name":"华友钴业","type":"company","status":"current","cluster":"root","importance":5,"summary":"钴/锂/镍新能源材料龙头上市公司(603799.SH)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-holding","name":"华友控股集团有限公司","short_name":"华友控股集团","type":"investor","status":"current","cluster":"hy-sh","importance":5,"summary":"第一大股东16.30%(陈雪华60%持)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-chen-xh","name":"陈雪华","short_name":"陈雪华","type":"person","status":"current","cluster":"hy-sh","importance":5,"summary":"创始人/实控人14.14%(直持4.36%+经华友控股60%→16.30%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-tma","name":"TMA国际私人有限公司","short_name":"TMA国际","type":"investor","status":"current","cluster":"hy-sh","importance":3,"summary":"持5.43%(华友控股33.33%持外资)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkex-hy","name":"香港交易及结算所有限公司","short_name":"港交所","type":"investor","status":"current","cluster":"hy-sh","importance":3,"summary":"穿透2.80%(港结算2.80%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-hy","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"hy-sh","importance":2,"summary":"持2.80%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-qiu-jh","name":"邱锦华","short_name":"邱锦华","type":"person","status":"current","cluster":"hy-sh","importance":2,"summary":"经华友控股6.67%→1.09%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-abu-dhabi-hy","name":"阿联酋阿布扎比投资局","short_name":"阿布扎比投资局","type":"investor","status":"current","cluster":"hy-sh","importance":2,"summary":"直持0.47%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-testing","name":"浙江华友检测科技有限公司","short_name":"华友检测","type":"company","status":"current","cluster":"hy-sub","importance":3,"summary":"100%/1000万,2026-10,检验检测/计量","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-guangxi","name":"广西华友科技发展有限公司","short_name":"广西华友科技","type":"company","status":"current","cluster":"hy-sub","importance":3,"summary":"100%/4200万,2026-10,储能/新材料/有色冶炼","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-zhiyou","name":"衢州智友国际贸易有限公司","short_name":"衢州智友贸易","type":"company","status":"current","cluster":"hy-sub","importance":3,"summary":"50%/6亿,2025-06,矿产品/化工贸易","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-yongyuan","name":"华雍智远信息技术咨询(北京)有限公司","short_name":"华雍智远信息","type":"company","status":"current","cluster":"hy-sub","importance":2,"summary":"100%/20万,2025-04,信息技术/AI","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-hualan","name":"桐乡华岚信息技术咨询有限公司","short_name":"桐乡华岚信息","type":"company","status":"current","cluster":"hy-sub","importance":2,"summary":"100%/20万,2025-04,信息技术/软件","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-longmen-power","name":"玉林市华龙电力有限公司","short_name":"玉林华龙电力","type":"company","status":"current","cluster":"hy-sub","importance":2,"summary":"5%/4213万,2024-07,水力发电","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-property","name":"浙江华友物业管理有限公司","short_name":"华友物业","type":"company","status":"current","cluster":"hy-sub","importance":2,"summary":"100%/2100万,2024-05,物业管理","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-catering","name":"浙江华友餐业管理有限公司","short_name":"华友餐业","type":"company","status":"current","cluster":"hy-sub","importance":2,"summary":"100%/3300万,2024-05,餐饮管理","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hy-material","name":"浙江华友新材料有限公司","short_name":"华友新材料","type":"company","status":"current","cluster":"hy-sub","importance":2,"summary":"100%/2000万,2024-03,石墨/非金属矿物","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-cgn-yulin","name":"中广核新能源(玉林)有限公司","short_name":"中广核玉林新能源","type":"company","status":"current","cluster":"hy-invest","importance":2,"summary":"3%参股11.77亿,2024-05,风力/太阳能发电","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-hy-1","from":"person-chen-xh","to":"co-hy-holding","type":"ownership","label":"陈雪华持华友控股60%","percent":60.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-2","from":"co-hy-holding","to":"co-hy","type":"ownership","label":"华友控股持16.30%","percent":16.3,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-3","from":"person-chen-xh","to":"co-hy","type":"ownership","label":"陈雪华穿透14.14%","percent":14.14,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-4","from":"person-chen-xh","to":"co-hy","type":"ownership","label":"陈雪华直持4.36%","percent":4.36,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-5","from":"co-hy-holding","to":"co-hy-tma","type":"ownership","label":"华友控股33.33%持TMA国际","percent":33.3333,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-6","from":"co-hy-tma","to":"co-hy","type":"ownership","label":"TMA国际持5.43%","percent":5.4333,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-7","from":"inv-hkscc-hy","to":"co-hy","type":"ownership","label":"港结算持2.80%","percent":2.8,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-8","from":"inv-hkex-hy","to":"co-hy","type":"ownership","label":"港交所穿透2.80%","percent":2.8,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-9","from":"person-qiu-jh","to":"co-hy-holding","type":"ownership","label":"邱锦华持华友控股6.67%","percent":6.67,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-10","from":"person-qiu-jh","to":"co-hy","type":"ownership","label":"邱锦华穿透1.09%","percent":1.0867,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-11","from":"inv-abu-dhabi-hy","to":"co-hy","type":"ownership","label":"阿布扎比投资局持0.47%","percent":0.47,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-12","from":"co-hy","to":"co-hy-testing","type":"ownership","label":"华友检测100%/1000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-13","from":"co-hy","to":"co-hy-guangxi","type":"ownership","label":"广西华友科技100%/4200万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-14","from":"co-hy","to":"co-hy-zhiyou","type":"ownership","label":"衢州智友贸易50%/6亿","percent":50.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-15","from":"co-hy","to":"co-hy-yongyuan","type":"ownership","label":"华雍智远信息100%/20万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-16","from":"co-hy","to":"co-hy-hualan","type":"ownership","label":"桐乡华岚信息100%/20万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-17","from":"co-hy","to":"co-hy-longmen-power","type":"investment","label":"玉林华龙电力5%/4213万","percent":5.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-18","from":"co-hy","to":"co-hy-property","type":"ownership","label":"华友物业100%/2100万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-19","from":"co-hy","to":"co-hy-catering","type":"ownership","label":"华友餐业100%/3300万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-20","from":"co-hy","to":"co-hy-material","type":"ownership","label":"华友新材料100%/2000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hy-21","from":"co-hy","to":"co-cgn-yulin","type":"investment","label":"中广核玉林新能源3%/11.77亿","percent":3.0,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-hy-structure","title":"陈雪华14.14%(直持4.36%+经华友控股60%→16.30%)+TMA国际5.43%+港结算2.80%","text":"华友钴业由陈雪华14.14%为第一大股东(直持4.36%+经华友控股集团60%→16.30%穿透)；TMA国际私人5.43%(华友控股33.33%持外资)；港结算2.80%；邱锦华经华友控股6.67%→1.09%；阿布扎比投资局0.47%。","sources":[src],"entity_ids":["co-hy-holding","person-chen-xh","co-hy-tma"]},
 {"id":"f-hy-portfolio","title":"检测科技+广西华友科技+衢州智友贸易50%+信息技术+水电参股","text":"对外投资62条：华友检测(100%/1000万,2026-10,检验检测)、广西华友科技(100%/4200万,2026-10,储能/新材料)、衢州智友国际贸易(50%/6亿,2025-06,矿产品贸易)、华雍智远/桐乡华岚信息技术(各100%/20万,2025-04)、玉林华龙电力(5%/4213万,水力发电)、华友物业/餐业/新材料(各100%)、中广核玉林新能源(3%/11.77亿参股)。","sources":[src],"entity_ids":["co-hy-testing","co-hy-guangxi","co-hy-zhiyou"]},
]
d = {"schema_version":1,"meta":{"title":"华友钴业 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-hy","as_of":today,"summary":"陈雪华14.14%(直持4.36%+经华友控股60%→16.30%)+TMA国际5.43%+港结算2.80%；检测科技+广西华友科技+衢州智友贸易50%+信息技术+水电参股。","core_ids":["co-hy","co-hy-holding","person-chen-xh"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/603799",exist_ok=True)
with open("companies/603799/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/603799/raw",exist_ok=True)
with open("data/mine/603799/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"浙江华友钴业股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["华友控股集团有限公司",16.3,"陈雪华60%持"],["陈雪华",14.14,"直持4.36%+经华友控股60%→16.30%"],["TMA国际私人有限公司",5.4333,"华友控股33.33%持外资"],["香港中央结算有限公司",2.8,"港结算"],["香港交易及结算所有限公司",2.8,"经港结算100%"],["邱锦华",1.0867,"经华友控股6.67%"],["阿联酋阿布扎比投资局",0.47,"直持"]],
      "invest":[["浙江华友检测科技有限公司",100.0,"1000万2026-10检测"],["广西华友科技发展有限公司",100.0,"4200万2026-10储能/新材料"],["衢州智友国际贸易有限公司",50.0,"6亿2025-06矿产品贸易"],["华雍智远信息技术咨询(北京)有限公司",100.0,"20万2025-04信息技术"],["桐乡华岚信息技术咨询有限公司",100.0,"20万2025-04信息技术"],["玉林市华龙电力有限公司",5.0,"4213万2024-07水力发电"],["浙江华友物业管理有限公司",100.0,"2100万2024-05物业"],["浙江华友餐业管理有限公司",100.0,"3300万2024-05餐饮"],["浙江华友新材料有限公司",100.0,"2000万2024-03石墨"],["中广核新能源(玉林)有限公司",3.0,"11.77亿2024-05参股"]]},f,ensure_ascii=False,indent=1)
print("wrote 603799: %d ents, %d rels" % (len(E),len(R)))