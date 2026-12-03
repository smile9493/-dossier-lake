# -*- coding: utf-8 -*-
"""Create Hengrui (600276) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-HENGRUI-KUAICHA"

E = [
 {"id":"co-hr","name":"江苏恒瑞医药股份有限公司","short_name":"恒瑞医药","type":"company","status":"current","cluster":"root","importance":5,"summary":"创新药龙头上市公司(600276.SH)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-group","name":"江苏恒瑞医药集团有限公司","short_name":"恒瑞集团","type":"investor","status":"current","cluster":"hr-sh","importance":4,"summary":"第一大股东23.16%(孙飘扬89.22%持集团)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-sun","name":"孙飘扬","short_name":"孙飘扬","type":"person","status":"current","cluster":"hr-sh","importance":5,"summary":"创始人/实控人21.48%(直持10%+经集团20.66%+经海润0.19%+经宏大0.63%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-qichuang","name":"上海启创达远企业管理有限公司","short_name":"启创达远","type":"investor","status":"current","cluster":"hr-sh","importance":3,"summary":"持14.35%(岑均达系顶层)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-qianying","name":"上海芊盈企业管理合伙企业(有限合伙)","short_name":"芊盈合伙","type":"investor","status":"current","cluster":"hr-sh","importance":3,"summary":"持11.36%(经启创达远79.17%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-yaoye","name":"上海曜业科技有限公司","short_name":"曜业科技","type":"investor","status":"current","cluster":"hr-sh","importance":3,"summary":"持11.25%(经芊盈99%)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-jieyuan","name":"香港捷远投资有限公司","short_name":"香港捷远","type":"investor","status":"current","cluster":"hr-sh","importance":3,"summary":"持11.14%(经曜业99%→芊盈79.17%→启创达远)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-hr","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"hr-sh","importance":2,"summary":"港结算代理人3.89%+港结算4.2%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-cen","name":"岑均达","short_name":"岑均达","type":"person","status":"current","cluster":"hr-sh","importance":3,"summary":"经启创达远多条链穿透3.21%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-yuankang","name":"恒瑞远核(上海)医药有限公司","short_name":"恒瑞远核","type":"company","status":"current","cluster":"hr-sub","importance":2,"summary":"2026-08新设5000万,药品生产","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-zhejiang","name":"浙江恒瑞医药有限公司","short_name":"浙江恒瑞","type":"company","status":"current","cluster":"hr-sub","importance":2,"summary":"2026-07新设5000万","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-shandong","name":"山东瑞远医药有限公司","short_name":"山东瑞远","type":"company","status":"current","cluster":"hr-sub","importance":2,"summary":"2025-01设1亿,原料药制造","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-wuhan","name":"武汉医行数字科技有限公司","short_name":"医行数字","type":"company","status":"current","cluster":"hr-sub","importance":2,"summary":"2022-10数字科技/软件","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-shengdi","name":"上海盛迪生物医药私募投资基金合伙企业(有限合伙)","short_name":"盛迪基金","type":"investor","status":"current","cluster":"hr-fund","importance":3,"summary":"48.54%基金LP,20.6亿","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-ruihongdi","name":"上海瑞宏迪医药有限公司","short_name":"瑞宏迪医药","type":"company","status":"current","cluster":"hr-sub","importance":2,"summary":"38%参股2.3亿","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-bohe","name":"苏州工业园区薄荷三期创业投资合伙企业(有限合伙)","short_name":"薄荷三期基金","type":"investor","status":"current","cluster":"hr-fund","importance":2,"summary":"10%基金LP,5亿","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-shengdi-tech","name":"江苏盛迪医药科技有限公司","short_name":"盛迪医药科技","type":"company","status":"current","cluster":"hr-sub","importance":2,"summary":"全资研发","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-hainan","name":"海南恒瑞医药有限公司","short_name":"海南恒瑞","type":"company","status":"current","cluster":"hr-sub","importance":2,"summary":"全资5000万","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-hr-lianyungang","name":"连云港医药人才创业投资基金(有限合伙)","short_name":"连云港人才基金","type":"investor","status":"current","cluster":"hr-fund","importance":2,"summary":"7.33%基金LP,2.7亿","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-hr-1","from":"person-sun","to":"co-hr-group","type":"ownership","label":"孙飘扬持恒瑞集团89.22%","percent":89.22,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-2","from":"co-hr-group","to":"co-hr","type":"ownership","label":"恒瑞集团持23.16%","percent":23.16,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-3","from":"person-sun","to":"co-hr","type":"ownership","label":"孙飘扬穿透21.48%","percent":21.4844,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-4","from":"co-hr-qichuang","to":"co-hr","type":"ownership","label":"启创达远持14.35%","percent":14.35,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-5","from":"co-hr-qianying","to":"co-hr-qichuang","type":"ownership","label":"芊盈持启创达远79.17%","percent":79.1667,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-6","from":"co-hr-yaoye","to":"co-hr-qianying","type":"ownership","label":"曜业持芊盈99%","percent":99.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-7","from":"co-hr-jieyuan","to":"co-hr-yaoye","type":"ownership","label":"香港捷远持曜业99%","percent":99.0099,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-8","from":"co-hr-qianying","to":"co-hr","type":"ownership","label":"芊盈穿透11.36%","percent":11.3604,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-9","from":"co-hr-yaoye","to":"co-hr","type":"ownership","label":"曜业穿透11.25%","percent":11.2468,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-10","from":"co-hr-jieyuan","to":"co-hr","type":"ownership","label":"香港捷远穿透11.14%","percent":11.1355,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-11","from":"inv-hkscc-hr","to":"co-hr","type":"ownership","label":"港结算8.09%","percent":8.09,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-12","from":"person-cen","to":"co-hr","type":"ownership","label":"岑均达穿透3.21%","percent":3.2146,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-hr-13","from":"person-cen","to":"co-hr-qichuang","type":"ownership","label":"岑均达直持启创达远16.67%","percent":16.6667,"date":today,"status":"current","nature":"capital","sources":[src]},
]
for i, (eid, pct) in enumerate([("co-hr-yuankang",100.0),("co-hr-zhejiang",100.0),("co-hr-shandong",100.0),("co-hr-wuhan",100.0),("co-hr-ruihongdi",38.0),("co-hr-shengdi-tech",100.0),("co-hr-hainan",100.0)]):
    R.append({"id":"r-hr-s%d"%i,"from":"co-hr","to":eid,"type":"ownership" if pct==100.0 else "investment","label":"持股%.1f%%"%pct,"percent":pct,"date":today,"status":"current","nature":"capital","sources":[src]})
R.append({"id":"r-hr-f1","from":"co-hr","to":"co-hr-shengdi","type":"investment","label":"盛迪基金48.54%","percent":48.5437,"date":today,"status":"current","nature":"capital","sources":[src]})
R.append({"id":"r-hr-f2","from":"co-hr","to":"co-hr-bohe","type":"investment","label":"薄荷三期10%","percent":10.0,"date":today,"status":"current","nature":"capital","sources":[src]})
R.append({"id":"r-hr-f3","from":"co-hr","to":"co-hr-lianyungang","type":"investment","label":"连云港人才基金7.33%","percent":7.3333,"date":today,"status":"current","nature":"capital","sources":[src]})

F = [
 {"id":"f-hr-structure","title":"孙飘扬经集团23.16%+岑均达系(启创达远14.35%→芊盈→曜业→香港捷远11.14%)双管理层","text":"恒瑞医药由孙飘扬经恒瑞集团23.16%(孙飘扬持集团89.22%)为第一大股东；岑均达系经上海启创达远14.35%→芊盈79.17%→曜业99%→香港捷远99.01%穿透11.14%为第二大股东集群；港结算8.09%；岑均达个人穿透3.21%。","sources":[src],"entity_ids":["co-hr-group","person-sun","co-hr-qichuang"]},
 {"id":"f-hr-portfolio","title":"对外投资45条：制造基地+基金矩阵+数字科技","text":"制造基地：恒瑞远核(上海2026-08)/浙江恒瑞(2026-07)/山东瑞远(2025-01)/海南恒瑞全资；基金矩阵：上海盛迪生物医药基金48.54%(20.6亿)/薄荷三期10%(5亿)/连云港人才基金7.33%(2.7亿)；数字科技：武汉医行数字科技；研发：瑞宏迪38%/盛迪医药科技全资。","sources":[src],"entity_ids":["co-hr-shengdi","co-hr-yuankang","co-hr-wuhan"]},
]
d = {"schema_version":1,"meta":{"title":"恒瑞医药 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-hr","as_of":today,"summary":"孙飘扬经恒瑞集团23.16%+岑均达系(启创达远14.35%→芊盈→曜业→香港捷远11.14%)双管理层；对外投资45条=制造基地+基金矩阵+数字科技。","core_ids":["co-hr","co-hr-group","person-sun"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/600276",exist_ok=True)
with open("companies/600276/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
# 存档
os.makedirs("data/mine/600276/raw",exist_ok=True)
with open("data/mine/600276/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"江苏恒瑞医药股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["江苏恒瑞医药集团有限公司",23.16,"第一大股东(孙飘扬89.22%持集团)"],["孙飘扬",21.4844,"实控人"],["上海启创达远企业管理有限公司",14.35,"岑均达系"],["上海芊盈企业管理合伙企业(有限合伙)",11.3604,"经启创达远79.17%"],["上海曜业科技有限公司",11.2468,"经芊盈99%"],["香港捷远投资有限公司",11.1355,"经曜业99%→芊盈79.17%→启创达远"],["香港中央结算有限公司",8.09,"港结算代理人3.89%+港结算4.2%"],["岑均达",3.2146,"经启创达远多条链"]],
      "invest":[["恒瑞远核(上海)医药有限公司",100.0,"2026-08新设5000万"],["浙江恒瑞医药有限公司",100.0,"2026-07新设5000万"],["山东瑞远医药有限公司",100.0,"2025-01设1亿"],["武汉医行数字科技有限公司",100.0,"2022-10数字科技"],["上海盛迪生物医药私募投资基金合伙企业(有限合伙)",48.5437,"20.6亿基金LP"],["上海瑞宏迪医药有限公司",38.0,"2.3亿"],["苏州工业园区薄荷三期创业投资合伙企业(有限合伙)",10.0,"5亿基金LP"],["江苏盛迪医药科技有限公司",100.0,"研发"],["海南恒瑞医药有限公司",100.0,"5000万"],["连云港医药人才创业投资基金(有限合伙)",7.3333,"2.7亿基金LP"]]},f,ensure_ascii=False,indent=1)
print("wrote 600276: %d ents, %d rels" % (len(E),len(R)))