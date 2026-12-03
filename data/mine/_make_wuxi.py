# -*- coding: utf-8 -*-
"""Create WuXi AppTec (603259) dossier."""
import json, datetime, os
today = datetime.date.today().isoformat()
src = "S-603259-KUAICHA"

E = [
 {"id":"co-wuxi","name":"无锡药明康德新药开发股份有限公司","short_name":"药明康德","type":"company","status":"current","cluster":"root","importance":5,"summary":"CXO龙头上市公司(603259.SH/2359.HK)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"person-ge-li","name":"Ge Li(李革)","short_name":"李革","type":"person","status":"current","cluster":"wuxi-sh","importance":5,"summary":"创始人/实控人,经多层BVI/开曼主体穿透约5.98%+4.37%+4.19%+3.07%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-gc-iv","name":"G&C IV Limited","short_name":"G&C IV","type":"investor","status":"current","cluster":"wuxi-sh","importance":3,"summary":"开曼主体,持3.07%(经G&C VIII→G&C IV HK)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-gc-vi","name":"G&C VI Limited","short_name":"G&C VI","type":"investor","status":"current","cluster":"wuxi-sh","importance":3,"summary":"开曼主体,持4.19%","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-gc-i","name":"G&C I Limited","short_name":"G&C I","type":"investor","status":"current","cluster":"wuxi-sh","importance":3,"summary":"开曼主体,持4.19%(经G&C VI)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-gc-ii","name":"G&C II Limited","short_name":"G&C II","type":"investor","status":"current","cluster":"wuxi-sh","importance":2,"summary":"开曼主体(经NEW WUXI ESOP→G&C VII)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-weixi","name":"上海韦熙投资管理中心(有限合伙)","short_name":"韦熙投资","type":"investor","status":"current","cluster":"wuxi-sh","importance":3,"summary":"员工持股平台4.06%(经嘉兴宇祥2.52%/厚锦0.05%/厚毓0.31%/宇民0.82%等)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-xiaozhong","name":"上海晓钟投资中心(有限合伙)","short_name":"晓钟投资","type":"investor","status":"current","cluster":"wuxi-sh","importance":3,"summary":"员工持股平台3.31%(经韦熙81.71%→嘉兴厚毅/厚毓/宇民等)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"inv-hkscc-wx","name":"香港中央结算有限公司","short_name":"港结算","type":"investor","status":"current","cluster":"wuxi-sh","importance":2,"summary":"名义28.59%(港结算代理人18.39%+港结算10.21%,含民生银行→民生加银→韦熙/晓钟通道)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-shanghai","name":"上海药明康德新药开发有限公司","short_name":"上海药明康德","type":"company","status":"current","cluster":"wuxi-sub","importance":4,"summary":"100%/25.8亿,2002-04成立,核心研发中心","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-suzhou","name":"苏州药明康德新药开发有限公司","short_name":"苏州药明康德","type":"company","status":"current","cluster":"wuxi-sub","importance":3,"summary":"80.06%/10.5亿,2006-10,检测/研发","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-tianjin","name":"天津药明康德新药开发有限公司","short_name":"天津药明康德","type":"company","status":"current","cluster":"wuxi-sub","importance":3,"summary":"100%/8亿,2006-06","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-chengdu","name":"成都药明康德新药开发有限公司","short_name":"成都药明康德","type":"company","status":"current","cluster":"wuxi-sub","importance":3,"summary":"100%/5.5亿,2017-09","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-wuhan","name":"武汉药明康德新药开发有限公司","short_name":"武汉药明康德","type":"company","status":"current","cluster":"wuxi-sub","importance":3,"summary":"60%/1.96亿,2010-11","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-shanghai-2025","name":"药明康德(上海)医药研发有限公司","short_name":"上海药明研发","type":"company","status":"current","cluster":"wuxi-sub","importance":4,"summary":"100%/145.3亿,2025-06新设,最大单体研发平台","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-shengji","name":"上海药明生基医药科技有限公司","short_name":"药明生基","type":"company","status":"current","cluster":"wuxi-sub","importance":4,"summary":"100%/6亿,2020-09,细胞与基因治疗(CGT)","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-nanjing","name":"南京明德新药研发有限公司","short_name":"南京明德","type":"company","status":"current","cluster":"wuxi-sub","importance":2,"summary":"10%参股3000万,2011-12","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-js-testing","name":"江苏药明康德检测检验有限公司","short_name":"江苏药明检测","type":"company","status":"current","cluster":"wuxi-sub","importance":2,"summary":"80%/3500万,2010-11","aliases":[],"sources":[src],"fields":[],"facts":[]},
 {"id":"co-wuxi-touzi","name":"无锡药明康德生物医药投资管理企业(有限合伙)","short_name":"药明投资管理","type":"investor","status":"current","cluster":"wuxi-fund","importance":2,"summary":"33.33%投资管理平台","aliases":[],"sources":[src],"fields":[],"facts":[]},
]
R = [
 {"id":"r-w-1","from":"person-ge-li","to":"co-gc-iv","type":"ownership","label":"李革持G&C IV(经G&C VIII)","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-2","from":"co-gc-iv","to":"co-wuxi","type":"ownership","label":"G&C IV持3.07%","percent":3.0688,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-3","from":"person-ge-li","to":"co-gc-i","type":"ownership","label":"李革持G&C I","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-4","from":"co-gc-i","to":"co-wuxi","type":"ownership","label":"G&C I持4.19%","percent":4.1948,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-5","from":"co-gc-vi","to":"co-wuxi","type":"ownership","label":"G&C VI持4.19%","percent":4.1948,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-6","from":"person-ge-li","to":"co-wuxi","type":"ownership","label":"李革穿透合计(各层累加)","percent":5.977,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-7","from":"co-weixi","to":"co-wuxi","type":"ownership","label":"韦熙投资持4.06%","percent":4.056,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-8","from":"co-xiaozhong","to":"co-wuxi","type":"ownership","label":"晓钟投资持3.31%","percent":3.314,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-9","from":"inv-hkscc-wx","to":"co-wuxi","type":"ownership","label":"港结算名义28.59%","percent":28.5939,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-10","from":"co-wuxi","to":"co-wuxi-shanghai","type":"ownership","label":"上海药明康德100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-11","from":"co-wuxi","to":"co-wuxi-suzhou","type":"ownership","label":"苏州药明80.06%","percent":80.0574,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-12","from":"co-wuxi","to":"co-wuxi-tianjin","type":"ownership","label":"天津药明100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-13","from":"co-wuxi","to":"co-wuxi-chengdu","type":"ownership","label":"成都药明100%","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-14","from":"co-wuxi","to":"co-wuxi-wuhan","type":"investment","label":"武汉药明60%","percent":60.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-15","from":"co-wuxi","to":"co-wuxi-shanghai-2025","type":"ownership","label":"上海药明研发100%/145.3亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-16","from":"co-wuxi","to":"co-wuxi-shengji","type":"ownership","label":"药明生基100%/6亿","percent":100.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-17","from":"co-wuxi","to":"co-wuxi-nanjing","type":"investment","label":"南京明德10%","percent":10.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-18","from":"co-wuxi","to":"co-wuxi-js-testing","type":"ownership","label":"江苏药明检测80%","percent":80.0,"date":today,"status":"current","nature":"capital","sources":[src]},
 {"id":"r-w-19","from":"co-wuxi","to":"co-wuxi-touzi","type":"investment","label":"药明投资管理33.33%","percent":33.3333,"date":today,"status":"current","nature":"capital","sources":[src]},
]
F = [
 {"id":"f-wx-structure","title":"李革经多层BVI/开曼主体(G&C I-VIII)穿透+员工平台(韦熙4.06%/晓钟3.31%)","text":"药明康德由创始人李革(Ge Li)通过G&C Limited→G&C I-VIII Limited等多层BVI/开曼主体穿透合计约5.98%；员工持股平台上海韦熙4.06%+晓钟3.31%(经民生加银基金通道)；港结算名义28.59%。离岸架构复杂，境内穿透链经民生银行→民生加银→韦熙/晓钟→嘉兴宇民/宇祥/厚毓/厚毅多层基金。","sources":[src],"entity_ids":["person-ge-li","co-weixi","co-xiaozhong"]},
 {"id":"f-wx-portfolio","title":"研发矩阵:上海145亿(2025新设)+苏州10.5亿+天津8亿+成都5.5亿+生基CGT 6亿","text":"对外投资21条：上海药明康德(25.8亿,2002)+2025-06新设上海药明研发(145.3亿,最大单体平台)+苏州80%(10.5亿)+天津100%(8亿)+成都100%(5.5亿)+武汉60%；药明生基(100%/6亿,细胞基因治疗CGT)；南京明德10%参股；江苏药明检测80%。","sources":[src],"entity_ids":["co-wuxi-shanghai-2025","co-wuxi-shengji","co-wuxi-suzhou"]},
]
d = {"schema_version":1,"meta":{"title":"药明康德 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分扩散）","root_id":"co-wuxi","as_of":today,"summary":"李革经多层BVI/开曼主体(G&C I-VIII)穿透约5.98%+员工平台(韦熙4.06%/晓钟3.31%)；研发矩阵上海145亿+苏州10.5亿+天津8亿+生基CGT 6亿。","core_ids":["co-wuxi","person-ge-li","co-weixi"],"language":"zh-CN","navigation":[]},"entities":E,"relationships":R,"sources":[{"id":src,"title":"快查 持股穿透+对外投资(2026-12-04)","url":"open.kuaicha365.com","kind":"registry","observed_at":today}],"assets":[],"findings":F,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
os.makedirs("companies/603259",exist_ok=True)
with open("companies/603259/dossier.json","w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
os.makedirs("data/mine/603259/raw",exist_ok=True)
with open("data/mine/603259/raw/holders_invest.json","w",encoding="utf-8") as f:
    json.dump({"entity":"无锡药明康德新药开发股份有限公司","fetch_time":datetime.datetime.now().isoformat(),
      "holders":[["Ge Li(李革)",5.977,"经G&C I-VIII多层BVI/开曼主体"],["G&C IV Limited",3.0688,"开曼"],["G&C VI Limited",4.1948,"开曼"],["G&C I Limited",4.1948,"开曼(经G&C VI)"],["上海韦熙投资管理中心(有限合伙)",4.056,"员工平台(经嘉兴宇祥/厚毓/宇民等)"],["上海晓钟投资中心(有限合伙)",3.314,"员工平台(经韦熙81.71%)"],["香港中央结算有限公司",28.5939,"名义(港结算代理人18.39%+港结算10.21%)"]],
      "invest":[["上海药明康德新药开发有限公司",100.0,"25.8亿2002-04"],["药明康德(上海)医药研发有限公司",100.0,"145.3亿2025-06新设"],["苏州药明康德新药开发有限公司",80.0574,"10.5亿2006-10"],["天津药明康德新药开发有限公司",100.0,"8亿2006-06"],["成都药明康德新药开发有限公司",100.0,"5.5亿2017-09"],["武汉药明康德新药开发有限公司",60.0,"1.96亿2010-11"],["上海药明生基医药科技有限公司",100.0,"6亿2020-09 CGT"],["南京明德新药研发有限公司",10.0,"3000万2011-12"],["江苏药明康德检测检验有限公司",80.0,"3500万2010-11"],["无锡药明康德生物医药投资管理企业(有限合伙)",33.3333,"投资管理"]]},f,ensure_ascii=False,indent=1)
print("wrote 603259: %d ents, %d rels" % (len(E),len(R)))