# -*- coding: utf-8 -*-
"""Create 4 dossiers: Printing, Shouchuang, GuangdaHold, Zhongyou."""
import json, datetime, os
today = datetime.date.today().isoformat()

def make(code, title, root_id, src_id, src_title, ents, rels, findings, summary, core_ids):
    d = {"schema_version":1,"meta":{"title":title,"subtitle":"资本网络穿透调查（扩散圆心）","root_id":root_id,
         "as_of":today,"summary":summary,"core_ids":core_ids,"language":"zh-CN","navigation":[]},
        "entities":ents,"relationships":rels,
        "sources":[{"id":src_id,"title":src_title,"url":"open.kuaicha365.com","kind":"registry","observed_at":today}],
        "assets":[],"findings":findings,"sections":[],"questions":[],"archives":[],"timeline":[],"claims":[],"evidence_manifest":[],"metrics":[]}
    os.makedirs("companies/%s"%code,exist_ok=True)
    with open("companies/%s/dossier.json"%code,"w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=1)
    print("wrote %s: %d ents, %d rels"%(code,len(ents),len(rels)))

def E(sid,n,sn,t,cl,imp,s,src): return {"id":sid,"name":n,"short_name":sn,"type":t,"status":"current","cluster":cl,"importance":imp,"summary":s,"aliases":[],"sources":[src],"fields":[],"facts":[]}
def R(sid,f,t,ty,p,lab,src): return {"id":sid,"from":f,"to":t,"type":ty,"label":lab,"percent":p,"date":today,"status":"current","nature":"capital","sources":[src]}

# ========== 印钞造币 ==========
src="S-PRINTING-KUAICHA"
ents=[E("co-printing","中国印钞造币集团有限公司","印钞造币","company","root",5,"人民银行全资,持银联7.02%",src),
     E("gov-pbc","中国人民银行","人民银行","investor","printing-sh",4,"100%全资",src),
     E("co-unionpay","中国银联股份有限公司","中国银联","institution","printing-invest",5,"印钞造币持7.02%",src)]
rels=[R("r-p1","gov-pbc","co-printing","ownership",100.0,"人民银行100%持",src),
      R("r-p2","co-printing","co-unionpay","ownership",7.017,"持银联7.02%",src)]
make("printing","印钞造币 完整资本网络调查","co-printing",src,"快查 持股穿透(2026-12-04)",ents,rels,
     [{"id":"f-printing-structure","title":"人民银行100%全资的印钞造币企业","text":"中国印钞造币集团有限公司由中国人民银行100%全资持有，是人民币印制主体；持中国银联7.02%——人民银行经印钞造币间接持银联。","sources":[src],"entity_ids":["gov-pbc","co-printing"]}],
     "人民银行100%全资；持银联7.02%——人民银行经印钞造币间接持银联。",["co-printing","gov-pbc","co-unionpay"])

# ========== 首创证券 ==========
src="S-SHOUCHUANG-KUAICHA"
ents=[E("co-shouchuang","首创证券股份有限公司","首创证券","company","root",5,"北京国资券商(601136.SH),持中邮创业46.37%",src),
     E("gov-bj-sasac","北京市人民政府国有资产监督管理委员会","北京国资委","investor","sc-sh",4,"穿透82.38%(经首创集团53.2%+京投20.87%+京能8.31%)",src),
     E("co-shouchuang-group","北京首都创业集团有限公司","首创集团","investor","sc-sh",3,"直持53.2%",src),
     E("co-jingtou","北京市基础设施投资有限公司","京投公司","investor","sc-sh",3,"直持20.87%",src),
     E("co-jingneng","北京能源集团有限责任公司","京能集团","investor","sc-sh",2,"直持8.31%",src),
     E("inv-hkex-sc","香港交易及结算所有限公司","港交所","investor","sc-sh",1,"经港结算0.49%",src),
     E("co-zhongyou","中邮创业基金管理股份有限公司","中邮创业","institution","sc-invest",4,"持46.37%→首誉光控51%→银联商务9.34%",src),
     E("co-shouyu","首誉光控资产管理有限公司","首誉光控","institution","sc-invest",3,"中邮创业51%持",src)]
rels=[R("r-c1","gov-bj-sasac","co-shouchuang","ownership",82.38,"北京国资委穿透82.38%",src),
      R("r-c2","co-shouchuang-group","co-shouchuang","ownership",53.2,"首创集团持53.2%",src),
      R("r-c3","co-jingtou","co-shouchuang","ownership",20.87,"京投持20.87%",src),
      R("r-c4","co-jingneng","co-shouchuang","ownership",8.31,"京能持8.31%",src),
      R("r-c5","gov-bj-sasac","co-shouchuang-group","ownership",100.0,"北京国资委100%持首创集团",src),
      R("r-c6","gov-bj-sasac","co-jingtou","ownership",100.0,"北京国资委100%持京投",src),
      R("r-c7","gov-bj-sasac","co-jingneng","ownership",100.0,"北京国资委100%持京能(经国资运营)",src),
      R("r-c8","co-shouchuang","co-zhongyou","ownership",46.37,"持中邮创业46.37%",src),
      R("r-c9","co-zhongyou","co-shouyu","ownership",51.0,"中邮创业持首誉光控51%",src)]
make("shouchuang","首创证券 完整资本网络调查","co-shouchuang",src,"快查 持股穿透(2026-12-04)",ents,rels,
     [{"id":"f-sc-structure","title":"北京国资委82.38%实控的国资券商","text":"首创证券由北京国资委82.38%实控(经首创集团53.2%+京投20.87%+京能8.31%)；持中邮创业46.37%→首誉光控51%→银联商务9.34%——北京国资渗透银联商务链条的节点。","sources":[src],"entity_ids":["gov-bj-sasac","co-shouchuang-group","co-zhongyou"]}],
     "北京国资委82.38%实控；持中邮创业46.37%→首誉光控51%→银联商务9.34%。",["co-shouchuang","gov-bj-sasac","co-shouchuang-group"])

# ========== 光大控股 ==========
src="S-GUANGDA-HOLD-KUAICHA"
ents=[E("co-guangda-hold","中国光大控股有限公司","光大控股","company","root",5,"光大系港股上市金融平台(0165.HK),首誉光控49%股东",src),
     E("co-guangda-group","中国光大集团股份公司","光大集团","investor","gd-sh",4,"持49.74%(经光大集团(港)→Datten→Honorich)",src),
     E("co-guangda-limited","中国光大集团有限公司","光大集团(港)","investor","gd-sh",3,"持49.74%(100%持)",src),
     E("co-datten","Datten Investments Limited","Datten","investor","gd-sh",3,"光大集团(港)100%持",src),
     E("co-honorich","Honorich Holdings Limited","Honorich","investor","gd-sh",3,"Datten 100%持49.38%",src),
     E("inv-cic-gd","中国投资有限责任公司","中投","investor","gd-sh",3,"穿透31.43%(经汇金→光大集团→光大控股)",src),
     E("inv-huijin-gd","中央汇金投资有限责任公司","汇金","investor","gd-sh",3,"穿透31.43%(经光大集团63.16%→光大控股)",src),
     E("gov-state-council-gd","中华人民共和国国务院","国务院","investor","gd-sh",3,"穿透31.43%(经中投100%→汇金→光大集团→光大控股)",src),
     E("gov-mof-gd","中华人民共和国财政部","财政部","investor","gd-sh",3,"穿透19.29%(经光大集团16.51%+经中信系2.78%)",src),
     E("co-citic-life","中信保诚人寿保险有限公司","中信保诚人寿","investor","gd-sh",2,"直持9.02%",src),
     E("co-prudential","保诚集团股份有限公司","保诚集团","investor","gd-sh",2,"经中信保诚50%→4.51%",src),
     E("co-shouyu","首誉光控资产管理有限公司","首誉光控","institution","gd-invest",4,"光大系持49%→首誉光控→银联商务9.34%",src)]
rels=[R("r-g1","co-guangda-group","co-guangda-limited","ownership",100.0,"光大集团100%持光大集团(港)",src),
      R("r-g2","co-guangda-limited","co-datten","ownership",100.0,"光大集团(港)100%持Datten",src),
      R("r-g3","co-datten","co-honorich","ownership",100.0,"Datten 100%持Honorich",src),
      R("r-g4","co-honorich","co-guangda-hold","ownership",49.38,"Honorich持光大控股49.38%",src),
      R("r-g5","co-guangda-group","co-guangda-hold","ownership",49.74,"光大集团穿透49.74%",src),
      R("r-g6","inv-huijin-gd","co-guangda-group","ownership",63.1644,"汇金持光大集团63.16%",src),
      R("r-g7","inv-huijin-gd","co-guangda-hold","ownership",31.4344,"汇金穿透光大控股31.43%",src),
      R("r-g8","inv-cic-gd","inv-huijin-gd","ownership",100.0,"中投100%持汇金",src),
      R("r-g9","gov-state-council-gd","inv-cic-gd","ownership",100.0,"国务院100%持中投",src),
      R("r-g10","gov-state-council-gd","co-guangda-hold","ownership",31.4344,"国务院穿透光大控股31.43%",src),
      R("r-g11","gov-mof-gd","co-guangda-group","ownership",33.4315,"财政部持光大集团33.43%",src),
      R("r-g12","gov-mof-gd","co-guangda-hold","ownership",19.2921,"财政部穿透光大控股19.29%",src),
      R("r-g13","co-citic-life","co-guangda-hold","ownership",9.02,"中信保诚持9.02%",src),
      R("r-g14","co-prudential","co-citic-life","ownership",50.0,"保诚持中信保诚50%",src),
      R("r-g15","co-guangda-hold","co-shouyu","ownership",49.0,"光大系持首誉光控49%",src)]
make("guangda-hold","光大控股 完整资本网络调查","co-guangda-hold",src,"快查 持股穿透(2026-12-04)",ents,rels,
     [{"id":"f-gd-structure","title":"光大集团49.74%+中投/汇金/国务院31.43%国家层级穿透","text":"光大控股由光大集团49.74%控股(经光大集团(港)→Datten→Honorich多层嵌套)；中央汇金持光大集团63.16%→穿透光大控股31.43%；中投/国务院经汇金穿透31.43%；财政部穿透19.29%(经光大集团33.43%+经中信系)。中信保诚9.02%+保诚4.51%外资参与。光大系持首誉光控49%→银联商务9.34%。","sources":[src],"entity_ids":["co-guangda-group","inv-huijin-gd","gov-state-council-gd","gov-mof-gd"]}],
     "光大集团49.74%控股+中投/汇金/国务院31.43%国家层级穿透+财政部19.29%；持首誉光控49%→银联商务9.34%。",["co-guangda-hold","co-guangda-group","inv-huijin-gd"])

# ========== 中邮创业基金 ==========
src="S-ZHONGYOU-KUAICHA"
ents=[E("co-zhongyou","中邮创业基金管理股份有限公司","中邮创业","company","root",5,"多方混合基金,持首誉光控51%",src),
     E("co-shouchuang-zy","首创证券股份有限公司","首创证券","investor","zy-sh",4,"持46.37%",src),
     E("gov-bj-sasac-zy","北京市人民政府国有资产监督管理委员会","北京国资委","investor","zy-sh",3,"穿透38.20%(经首创24.67%+京投9.68%+京能3.85%)",src),
     E("co-zhongyou-sec","中邮证券有限责任公司","中邮证券","investor","zy-sh",3,"持28.61%",src),
     E("co-postal","中国邮政集团有限公司","中国邮政","investor","zy-sh",3,"穿透26.39%(经中邮证券17.72%+经中邮资本8.67%)",src),
     E("gov-mof-zy","中华人民共和国财政部","财政部","investor","zy-sh",3,"穿透23.77%(经邮政15.97%+经中邮资本7.81%)",src),
     E("co-smbc","日本三井住友银行","三井住友","investor","zy-sh",3,"直持23.68%",src),
     E("co-jingtou-zy","北京市基础设施投资有限公司","京投公司","investor","zy-sh",2,"经首创20.87%→46.37%穿透9.68%",src),
     E("co-zhongyou-cap","中邮资本管理有限公司","中邮资本","investor","zy-sh",2,"经中邮证券30.29%→28.61%穿透8.67%",src),
     E("co-jingneng-zy","北京能源集团有限责任公司","京能集团","investor","zy-sh",1,"经首创8.31%→46.37%穿透3.85%",src),
     E("co-shouyu-zy","首誉光控资产管理有限公司","首誉光控","institution","zy-invest",4,"中邮创业持51%→光际尚嘉→银联商务9.34%",src)]
rels=[R("r-z1","co-shouchuang-zy","co-zhongyou","ownership",46.37,"首创证券持46.37%",src),
      R("r-z2","gov-bj-sasac-zy","co-zhongyou","ownership",38.1995,"北京国资委穿透38.20%",src),
      R("r-z3","co-zhongyou-sec","co-zhongyou","ownership",28.61,"中邮证券持28.61%",src),
      R("r-z4","co-postal","co-zhongyou","ownership",26.3899,"中国邮政穿透26.39%",src),
      R("r-z5","gov-mof-zy","co-zhongyou","ownership",23.772,"财政部穿透23.77%",src),
      R("r-z6","co-smbc","co-zhongyou","ownership",23.68,"三井住友持23.68%",src),
      R("r-z7","co-postal","co-zhongyou-sec","ownership",61.95,"中国邮政持中邮证券61.95%",src),
      R("r-z8","co-zhongyou-cap","co-zhongyou-sec","ownership",30.29,"中邮资本持中邮证券30.29%",src),
      R("r-z9","co-postal","co-zhongyou-cap","ownership",100.0,"中国邮政100%持中邮资本",src),
      R("r-z10","gov-mof-zy","co-postal","ownership",90.08,"财政部持中国邮政90.08%",src),
      R("r-z11","co-zhongyou","co-shouyu-zy","ownership",51.0,"中邮创业持首誉光控51%",src)]
make("zhongyou","中邮创业基金 完整资本网络调查","co-zhongyou",src,"快查 持股穿透(2026-12-04)",ents,rels,
     [{"id":"f-zy-structure","title":"首创46.37%+北京国资38.20%+邮政26.39%+财政部23.77%+三井住友23.68%多方混合","text":"中邮创业基金股东高度分散：首创证券46.37%(北京国资委38.20%穿透)、中邮证券28.61%(中国邮政26.39%穿透)、财政部23.77%(经邮政90.08%+经中邮资本)、日本三井住友银行23.68%外资直持。中邮创业持首誉光控51%→银联商务9.34%。","sources":[src],"entity_ids":["co-shouchuang-zy","co-postal","gov-mof-zy","co-smbc"]}],
     "首创46.37%+北京国资38.20%+中国邮政26.39%+财政部23.77%+三井住友23.68%多方混合；持首誉光控51%→银联商务9.34%。",["co-zhongyou","co-shouchuang-zy","co-postal"])