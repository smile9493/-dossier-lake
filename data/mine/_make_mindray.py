# -*- coding: utf-8 -*-
"""Create Mindray (300760) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-300760-KUAICHA"

E = [
 {"id":"co-mindray","name":"深圳迈瑞生物医疗电子股份有限公司","short_name":"迈瑞医疗","type":"company","status":"current","cluster":"root","importance":5,"summary":"医疗器械龙头上市公司(300760.SZ)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-smartco","name":"Smartco Development Limited","short_name":"Smartco","type":"investor","status":"current","cluster":"mr-sh","importance":4,"summary":"持26.99%(李西廷100%持→QUIET WELL新加坡→Smartco)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-quietwell","name":"QUIET WELL SINGAPORE PTE. LTD","short_name":"QUIET WELL新加坡","type":"investor","status":"current","cluster":"mr-sh","importance":3,"summary":"李西廷100%持→Smartco 26.99%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-li-xt","name":"李西廷","short_name":"李西廷","type":"person","status":"current","cluster":"mr-sh","importance":5,"summary":"创始人/实控人27.07%(经Smartco 26.99%+直持0.08%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-magnifice","name":"Magnifice (HK) Limited","short_name":"Magnifice HK","type":"investor","status":"current","cluster":"mr-sh","importance":4,"summary":"持24.50%(徐航持66.32%→Magnifice HK 24.50%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-xu-h","name":"徐航","short_name":"徐航","type":"person","status":"current","cluster":"mr-sh","importance":4,"summary":"联合创始人16.25%(经Magnifice HK 66.32%→24.50%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-everunion","name":"Ever Union (H.K.) Limited","short_name":"Ever Union HK","type":"investor","status":"current","cluster":"mr-sh","importance":2,"summary":"持3.84%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-mr","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"mr-sh","importance":2,"summary":"持7.45%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"gov-hk-mr","name":"香港特别行政区政府","short_name":"香港特区政府","type":"investor","status":"current","cluster":"mr-sh","importance":1,"summary":"经港交所6.17%穿透0.46%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-tongsheng","name":"珠海彤昇投资合伙企业(有限合伙)","short_name":"珠海彤昇","type":"investor","status":"current","cluster":"mr-fund","importance":4,"summary":"99.88%/8.5亿,2023-04,投资平台(深圳迈瑞科技控股GP)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-industrial","name":"深圳迈瑞工业智能科技有限公司","short_name":"迈瑞工业智能","type":"company","status":"current","cluster":"mr-sub","importance":3,"summary":"100%/1000万,2023-03,工业智能/电子器件","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-research","name":"深圳迈瑞科学研究有限公司","short_name":"迈瑞科学研究","type":"company","status":"current","cluster":"mr-sub","importance":3,"summary":"100%/5000万,2022-03,研发/软件开发","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-zhengzhou","name":"郑州迈瑞医疗科技有限公司","short_name":"郑州迈瑞","type":"company","status":"current","cluster":"mr-sub","importance":2,"summary":"100%/500万,2026-07,医疗器械制造","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-jinan","name":"济南迈瑞科技有限公司","short_name":"济南迈瑞","type":"company","status":"current","cluster":"mr-sub","importance":2,"summary":"100%/2000万,2025-12,医疗器械制造","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-nanchang","name":"南昌迈瑞电子科技有限公司","short_name":"南昌迈瑞","type":"company","status":"current","cluster":"mr-sub","importance":2,"summary":"100%/500万,2024-09,医疗器械制造","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-shanghai","name":"上海迈瑞企业发展有限公司","short_name":"上海迈瑞","type":"company","status":"current","cluster":"mr-sub","importance":2,"summary":"100%/500万,2023-09,医疗器械销售","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-tianjin","name":"天津迈瑞科技有限公司","short_name":"天津迈瑞","type":"company","status":"current","cluster":"mr-sub","importance":2,"summary":"100%/500万,2023-08,医疗器械销售","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-hangzhou","name":"杭州迈瑞医疗电子有限公司","short_name":"杭州迈瑞","type":"company","status":"current","cluster":"mr-sub","importance":2,"summary":"100%/1000万,2023-08,医疗器械制造/销售","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-mr-guangzhou","name":"广州迈瑞医疗科技有限公司","short_name":"广州迈瑞","type":"company","status":"current","cluster":"mr-sub","importance":2,"summary":"100%/1000万,2023-07,医疗器械制造","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-m-1","from":"person-li-xt","to":"co-mr-quietwell","type":"ownership","label":"李西廷持QUIET WELL新加坡100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-2","from":"co-mr-quietwell","to":"co-mr-smartco","type":"ownership","label":"QUIET WELL 100%持Smartco","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-3","from":"co-mr-smartco","to":"co-mindray","type":"ownership","label":"Smartco持26.99%","percent":26.99,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-4","from":"person-li-xt","to":"co-mindray","type":"ownership","label":"李西廷穿透27.07%","percent":27.07,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-5","from":"person-xu-h","to":"co-mr-magnifice","type":"ownership","label":"徐航持Magnifice HK 66.32%","percent":66.32,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-6","from":"co-mr-magnifice","to":"co-mindray","type":"ownership","label":"Magnifice HK持24.50%","percent":24.5,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-7","from":"person-xu-h","to":"co-mindray","type":"ownership","label":"徐航穿透16.25%","percent":16.2484,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-8","from":"co-mr-everunion","to":"co-mindray","type":"ownership","label":"Ever Union HK持3.84%","percent":3.84,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-9","from":"inv-hkscc-mr","to":"co-mindray","type":"ownership","label":"港结算持7.45%","percent":7.45,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-10","from":"gov-hk-mr","to":"co-mindray","type":"ownership","label":"香港特区政府穿透0.46%","percent":0.4597,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-11","from":"co-mindray","to":"co-mr-tongsheng","type":"ownership","label":"珠海彤昇99.88%/8.5亿","percent":99.8825,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-12","from":"co-mindray","to":"co-mr-industrial","type":"ownership","label":"迈瑞工业智能100%/1000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-13","from":"co-mindray","to":"co-mr-research","type":"ownership","label":"迈瑞科学研究100%/5000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-14","from":"co-mindray","to":"co-mr-zhengzhou","type":"ownership","label":"郑州迈瑞100%/500万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-15","from":"co-mindray","to":"co-mr-jinan","type":"ownership","label":"济南迈瑞100%/2000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-16","from":"co-mindray","to":"co-mr-nanchang","type":"ownership","label":"南昌迈瑞100%/500万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-17","from":"co-mindray","to":"co-mr-shanghai","type":"ownership","label":"上海迈瑞100%/500万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-18","from":"co-mindray","to":"co-mr-tianjin","type":"ownership","label":"天津迈瑞100%/500万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-19","from":"co-mindray","to":"co-mr-hangzhou","type":"ownership","label":"杭州迈瑞100%/1000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-m-20","from":"co-mindray","to":"co-mr-guangzhou","type":"ownership","label":"广州迈瑞100%/1000万","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-mr-structure","title":"李西廷27.07%(经Smartco新加坡)+徐航16.25%(经Magnifice HK)双创始人","text":"迈瑞医疗由李西廷经QUIET WELL新加坡→Smartco Development Limited持26.99%+直持0.08%合计27.07%为第一大股东；徐航经Magnifice (HK) Limited持24.50%(徐航持Magnifice HK 66.32%)穿透16.25%为第二大股东；Ever Union HK 3.84%；港结算7.45%；香港特区政府经港交所穿透0.46%。","sources":[src],"entity_ids":["co-mr-smartco","person-li-xt","person-xu-h"]},
 {"id":"f-mr-portfolio","title":"区域子公司矩阵+珠海彤昇8.5亿投资平台+工业智能+科学研究","text":"对外投资34条：区域子公司矩阵(郑州2026-07/济南2025-12/南昌/上海/天津/杭州/广州各100%)、珠海彤昇投资合伙99.88%(8.5亿,深圳迈瑞科技控股GP)、深圳迈瑞工业智能100%(1000万)、深圳迈瑞科学研究100%(5000万)。","sources":[src],"entity_ids":["co-mr-tongsheng","co-mr-industrial","co-mr-research"]},
]
d = {"schema_version":1,"meta":{"title":"迈瑞医疗 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-mindray","as_of":today,"summary":"李西廷27.07%(经Smartco新加坡)+徐航16.25%(经Magnifice HK)双创始人；区域子公司矩阵+珠海彤昇8.5亿投资平台。","core_ids":["co-mindray","co-mr-smartco","person-li-xt"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/300760",exist_ok=True)
with open("companies/300760/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/300760/raw",exist_ok=True)
with open("data/mine/300760/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"深圳迈瑞生物医疗电子股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["Smartco Development Limited",26.99,"李西廷100%持→QUIET WELL新加坡→Smartco"],["Magnifice (HK) Limited",24.5,"徐航持66.32%→Magnifice HK→24.50%"],["李西廷",27.07,"经Smartco 26.99%+直持0.08%"],["徐航",16.2484,"经Magnifice HK 66.32%→24.50%"],["Ever Union (H.K.) Limited",3.84,"香港主体"],["香港中央结算有限公司",7.45,"港结算"],["香港特别行政区政府",0.4597,"经港交所6.17%"]],
      "invest":[["珠海彤昇投资合伙企业(有限合伙)",99.8825,"8.5亿2023-04投资平台"],["深圳迈瑞工业智能科技有限公司",100.0,"1000万2023-03"],["深圳迈瑞科学研究有限公司",100.0,"5000万2022-03研发"],["郑州迈瑞医疗科技有限公司",100.0,"500万2026-07"],["济南迈瑞科技有限公司",100.0,"2000万2025-12"],["南昌迈瑞电子科技有限公司",100.0,"500万2024-09"],["上海迈瑞企业发展有限公司",100.0,"500万2023-09"],["天津迈瑞科技有限公司",100.0,"500万2023-08"],["杭州迈瑞医疗电子有限公司",100.0,"1000万2023-08"],["广州迈瑞医疗科技有限公司",100.0,"1000万2023-07"]]},f,ensure_ascii=False,indent=1)
print("wrote 300760: %d ents, %d rels" % (len(E),len(R)))