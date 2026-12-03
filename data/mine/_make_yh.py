# -*- coding: utf-8 -*-
"""Create Yanghe (002304) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-002304-KUAICHA"

E = [
 {"id":"co-yh","name":"江苏洋河酒厂股份有限公司","short_name":"洋河股份","type":"company","status":"current","cluster":"root","importance":5,"summary":"苏酒龙头上市公司(002304.SZ)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-group","name":"江苏洋河集团有限公司","short_name":"洋河集团","type":"investor","status":"current","cluster":"yh-sh","importance":4,"summary":"第一大股东34.18%(宿迁产业发展集团100%持)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-cz","name":"宿迁产业发展集团有限公司","short_name":"宿迁产发集团","type":"investor","status":"current","cluster":"yh-sh","importance":4,"summary":"洋河集团100%持(宿迁市国资)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-yh-sz","name":"宿迁市人民政府","short_name":"宿迁市政府","type":"investor","status":"current","cluster":"yh-sh","importance":4,"summary":"实控人34.18%(经产发集团100%→洋河集团34.18%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-blue","name":"江苏蓝色同盟股份有限公司","short_name":"江苏蓝色同盟","type":"investor","status":"current","cluster":"yh-sh","importance":3,"summary":"持17.59%(管理层/员工持股平台)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-haiyan","name":"上海海烟物流发展有限公司","short_name":"上海海烟物流","type":"investor","status":"current","cluster":"yh-sh","importance":3,"summary":"持9.67%(中国烟草总公司穿透8.40%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-yh-tobacco","name":"中国烟草总公司","short_name":"中国烟草总公司","type":"investor","status":"current","cluster":"yh-sh","importance":3,"summary":"穿透8.40%(经双维投资30%→海烟物流9.67%+经上海烟草集团38.5%→海烟物流+经捷强20%→海烟物流+经捷强3.97%直持)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-sasac-yh","name":"国务院国有资产监督管理委员会","short_name":"国务院国资委","type":"investor","status":"current","cluster":"yh-sh","importance":3,"summary":"穿透8.40%(经中国烟草总公司100%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-jieqiang","name":"上海捷强烟草糖酒(集团)有限公司","short_name":"上海捷强","type":"investor","status":"current","cluster":"yh-sh","importance":2,"summary":"持5.90%(烟草系,直持3.97%+经海烟物流1.93%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-shtobacco","name":"上海烟草集团有限责任公司","short_name":"上海烟草集团","type":"investor","status":"current","cluster":"yh-sh","importance":2,"summary":"持5.49%(经海烟物流3.72%+经捷强1.19%+经海烟物流0.58%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-tangye","name":"上海市糖业烟酒(集团)有限公司","short_name":"上海糖业烟酒","type":"investor","status":"current","cluster":"yh-sh","importance":2,"summary":"持5.24%(经海烟物流1.11%+经捷强2.78%+经海烟物流1.35%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-bio","name":"江苏洋河生物工程科技有限公司","short_name":"洋河生物工程","type":"company","status":"current","cluster":"yh-sub","importance":3,"summary":"100%/1亿,2026-02,生物工程/发酵技术/工业酶","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-fund","name":"宿迁市智能制造战新产业母基金(有限合伙)","short_name":"宿迁战新母基金","type":"investor","status":"current","cluster":"yh-fund","importance":3,"summary":"20%/15亿,2025-12,智能制造产业基金(宿迁产发创投GP)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-mengxiang","name":"江苏洋河梦想投资管理有限公司","short_name":"洋河梦想投资","type":"investor","status":"current","cluster":"yh-fund","importance":3,"summary":"100%/30亿,2022-08,股权投资平台","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-zhibo","name":"江苏智博酿造科技有限公司","short_name":"智博酿造","type":"company","status":"current","cluster":"yh-sub","importance":2,"summary":"50%/5000万,2023-03,AI/酿造技术","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-hainan","name":"海南洋河贸易有限公司","short_name":"海南洋河贸易","type":"company","status":"current","cluster":"yh-sub","importance":2,"summary":"100%/2000万,2024-07,酒类贸易/免税","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-tibet","name":"西藏地球第三极酒业有限公司","short_name":"地球第三极酒业","type":"company","status":"current","cluster":"yh-sub","importance":3,"summary":"60%/3.4亿,2022-03,青稞酒/西藏特色酒","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-wancang","name":"江苏蔚蓝上饮餐饮管理有限公司","short_name":"蔚蓝上饮餐饮","type":"company","status":"current","cluster":"yh-sub","importance":2,"summary":"100%/1000万,2022-08,餐饮管理","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-packaging","name":"泗阳县天蓝包装服务有限公司","short_name":"天蓝包装","type":"company","status":"current","cluster":"yh-sub","importance":2,"summary":"100%/2400万,2021-11,酒包装","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-tourism-op","name":"江苏洋河文化旅游运营有限公司","short_name":"洋河文旅运营","type":"company","status":"current","cluster":"yh-sub","importance":2,"summary":"100%/2000万,2021-07,文旅运营/景区管理","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-yh-tourism","name":"江苏洋河文化旅游有限公司","short_name":"洋河文旅","type":"company","status":"current","cluster":"yh-sub","importance":2,"summary":"100%/5000万,2021-07,文旅/景区管理","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-y-1","from":"gov-yh-sz","to":"co-yh-cz","type":"ownership","label":"宿迁市政府100%持产发集团","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-2","from":"co-yh-cz","to":"co-yh-group","type":"ownership","label":"产发集团100%持洋河集团","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-3","from":"co-yh-group","to":"co-yh","type":"ownership","label":"洋河集团持34.18%","percent":34.18,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-4","from":"gov-yh-sz","to":"co-yh","type":"ownership","label":"宿迁市政府穿透34.18%","percent":34.18,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-5","from":"co-yh-blue","to":"co-yh","type":"ownership","label":"江苏蓝色同盟持17.59%","percent":17.59,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-6","from":"co-yh-haiyan","to":"co-yh","type":"ownership","label":"上海海烟物流持9.67%","percent":9.67,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-7","from":"gov-yh-tobacco","to":"co-yh-haiyan","type":"ownership","label":"中国烟草总公司持海烟物流38.5%(经上海烟草集团)","percent":38.5,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-8","from":"gov-yh-tobacco","to":"co-yh-jieqiang","type":"ownership","label":"中国烟草总公司持捷强(经上海烟草集团30%→捷强20%→海烟物流)","percent":6.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-9","from":"gov-yh-tobacco","to":"co-yh","type":"ownership","label":"中国烟草总公司穿透8.40%","percent":8.3952,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-10","from":"gov-sasac-yh","to":"gov-yh-tobacco","type":"ownership","label":"国务院国资委100%持中国烟草总公司","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-11","from":"gov-sasac-yh","to":"co-yh","type":"ownership","label":"国务院国资委穿透8.40%","percent":8.3952,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-12","from":"co-yh-jieqiang","to":"co-yh","type":"ownership","label":"上海捷强持5.90%","percent":5.904,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-13","from":"co-yh-shtobacco","to":"co-yh","type":"ownership","label":"上海烟草集团持5.49%","percent":5.4942,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-14","from":"co-yh-tangye","to":"co-yh","type":"ownership","label":"上海糖业烟酒持5.24%","percent":5.2449,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-15","from":"co-yh","to":"co-yh-bio","type":"ownership","label":"洋河生物工程100%/1亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-16","from":"co-yh","to":"co-yh-fund","type":"investment","label":"宿迁战新母基金20%/15亿","percent":20.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-17","from":"co-yh","to":"co-yh-mengxiang","type":"ownership","label":"洋河梦想投资100%/30亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-18","from":"co-yh","to":"co-yh-zhibo","type":"investment","label":"智博酿造50%/5000万","percent":50.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-19","from":"co-yh","to":"co-yh-hainan","type":"ownership","label":"海南洋河贸易100%/2000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-20","from":"co-yh","to":"co-yh-tibet","type":"ownership","label":"地球第三极酒业60%/3.4亿","percent":60.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-21","from":"co-yh","to":"co-yh-wancang","type":"ownership","label":"蔚蓝上饮餐饮100%/1000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-22","from":"co-yh","to":"co-yh-packaging","type":"ownership","label":"天蓝包装100%/2400万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-23","from":"co-yh","to":"co-yh-tourism-op","type":"ownership","label":"洋河文旅运营100%/2000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-y-24","from":"co-yh","to":"co-yh-tourism","type":"ownership","label":"洋河文旅100%/5000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-yh-structure","title":"宿迁市政府34.18%+江苏蓝色同盟17.59%+中国烟草总公司穿透8.40%","text":"洋河股份由宿迁市政府34.18%控股(经产发集团100%→洋河集团34.18%)，江苏蓝色同盟17.59%为管理层/员工持股平台；中国烟草总公司穿透8.40%(经上海海烟物流9.67%+经上海烟草集团38.5%→海烟物流+经捷强20%→海烟物流+经捷强3.97%直持)，国务院国资委经烟草总公司穿透8.40%。上海捷强5.90%+上海烟草集团5.49%+上海糖业烟酒5.24%——烟草系合计约24.7%深度参与。","sources":[src],"entity_ids":["gov-yh-sz","co-yh-blue","gov-yh-tobacco"]},
 {"id":"f-yh-portfolio","title":"洋河生物工程1亿+梦想投资30亿+西藏地球第三极60%+文旅双平台","text":"对外投资48条：洋河生物工程(100%/1亿,2026-02,生物工程/工业酶)、宿迁战新母基金(20%/15亿,2025-12)、洋河梦想投资(100%/30亿,2022-08,股权投资平台)、智博酿造(50%/5000万,AI/酿造)、海南洋河贸易(100%/2000万)、西藏地球第三极酒业(60%/3.4亿,青稞酒)、天蓝包装(100%)、蔚蓝上饮餐饮(100%)、洋河文旅双平台(运营+文旅各100%)。","sources":[src],"entity_ids":["co-yh-bio","co-yh-mengxiang","co-yh-tibet"]},
]
d = {"schema_version":1,"meta":{"title":"洋河股份 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-yh","as_of":today,"summary":"宿迁市政府34.18%+江苏蓝色同盟17.59%+中国烟草总公司穿透8.40%(烟草系合计约24.7%)；洋河生物工程1亿+梦想投资30亿+西藏地球第三极60%+文旅双平台。","core_ids":["co-yh","gov-yh-sz","co-yh-blue"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/002304",exist_ok=True)
with open("companies/002304/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/002304/raw",exist_ok=True)
with open("data/mine/002304/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"江苏洋河酒厂股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["江苏洋河集团有限公司",34.18,"宿迁产发集团100%持"],["宿迁市人民政府",34.18,"经产发集团100%→洋河集团"],["江苏蓝色同盟股份有限公司",17.59,"管理层/员工持股平台"],["上海海烟物流发展有限公司",9.67,"中国烟草总公司穿透8.40%"],["中国烟草总公司",8.3952,"经双维30%→海烟物流+经上海烟草38.5%→海烟物流+经捷强20%→海烟物流+经捷强3.97%直持"],["国务院国有资产监督管理委员会",8.3952,"经中国烟草总公司100%"],["上海捷强烟草糖酒(集团)有限公司",5.904,"直持3.97%+经海烟物流1.93%"],["上海烟草集团有限责任公司",5.4942,"经海烟物流3.72%+经捷强1.19%+经海烟物流0.58%"],["上海市糖业烟酒(集团)有限公司",5.2449,"经海烟物流1.11%+经捷强2.78%+经海烟物流1.35%"]],
      "invest":[["江苏洋河生物工程科技有限公司",100.0,"1亿2026-02生物工程"],["宿迁市智能制造战新产业母基金(有限合伙)",20.0,"15亿2025-12基金"],["江苏洋河梦想投资管理有限公司",100.0,"30亿2022-08投资平台"],["江苏智博酿造科技有限公司",50.0,"5000万2023-03 AI/酿造"],["海南洋河贸易有限公司",100.0,"2000万2024-07贸易"],["西藏地球第三极酒业有限公司",60.0,"3.4亿2022-03青稞酒"],["江苏蔚蓝上饮餐饮管理有限公司",100.0,"1000万2022-08餐饮"],["泗阳县天蓝包装服务有限公司",100.0,"2400万2021-11包装"],["江苏洋河文化旅游运营有限公司",100.0,"2000万2021-07文旅"],["江苏洋河文化旅游有限公司",100.0,"5000万2021-07文旅"]]},f,ensure_ascii=False,indent=1)
print("wrote 002304: %d ents, %d rels" % (len(E),len(R)))