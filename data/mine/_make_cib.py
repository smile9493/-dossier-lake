# -*- coding: utf-8 -*-
"""兴业银行 601166.SH — 资本网络调查 dossier 组装（2026-12-04）。
数据来源：本地行情库(market.duckdb) + domain_search(公司三季报/半年报原文/权威媒体)。
所有实体/关系/发现均挂来源与观察日；无控股股东/无实控人如实标注。
"""
import json, datetime, os

TODAY = "2026-12-04"
Q3 = "2026-09-30"
SRC_MKT = "S-601166-MARKET"
SRC_Q3 = "S-601166-Q3"
SRC_H1 = "S-601166-H1"
SRC_2025H1 = "S-601166-2025H1"
SRC_RATING = "S-601166-RATING"
SRC_NEWS = "S-601166-NEWS"
SRC_CS = "S-601166-CS"

SOURCES = [
 {"id":SRC_MKT,"title":"本地行情库 market.duckdb：2019-2026年度收盘价/PE/PB/股息率 + 流动性","url":"#source-S-601166-MARKET","kind":"analysis","publisher":"本地行情库(实测)","observed_at":TODAY,"locator":"daily_bars + valuation_daily"},
 {"id":SRC_Q3,"title":"兴业银行2026年第三季度报告","url":"https://file.finance.qq.com/finance/hs/pdf/2026/10/30/1225640847.PDF","kind":"official","publisher":"兴业银行(上交所公告)","published_at":"2026-10-30","observed_at":TODAY,"locator":"四、股东信息 / 前十名普通股股东"},
 {"id":SRC_H1,"title":"兴业银行2026年半年度报告","url":"https://file.finance.qq.com/finance/hs/pdf/2026/08/28/1225518025.PDF","kind":"official","publisher":"兴业银行(上交所公告)","published_at":"2026-08-28","observed_at":TODAY,"locator":"6.2.4 主要股东情况 / 第八章财务报告关联方 / 8 主要子公司"},
 {"id":SRC_2025H1,"title":"兴业银行2025年半年度报告","url":"https://file.finance.qq.com/finance/hs/pdf/2025/08/29/1224612907.PDF","kind":"official","publisher":"兴业银行(上交所公告)","published_at":"2025-08-29","observed_at":TODAY,"locator":"关联方持股合计口径注(1)(2)(3)"},
 {"id":SRC_RATING,"title":"兴业银行2026年第一期金融债券信用评级报告","url":"https://www.cnfin.com/announ/detail/index.html?dannoun=lcdetail&id=849437752645","kind":"analysis","publisher":"中国金融信息网","observed_at":TODAY,"locator":"图表1 前十大股东 / 子公司概况"},
 {"id":SRC_NEWS,"title":"九江银行定增方案缩水，兴业银行缘何退出？","url":"https://gu.qq.com/resources/shy/news/detail-v2/index.html#/?id=nesSN2026112712500594e4d96f&s=b","kind":"media","publisher":"21世纪经济报道","published_at":"2026-11-27","observed_at":TODAY},
 {"id":SRC_CS,"title":"兴业银行股份有限公司2026年半年度报告摘要（中国证券报）","url":"https://epaper.cs.com.cn/zgzqb/html/2026-08/28/nw.D110000zgzqb_20260828_2-B153.htm","kind":"media","publisher":"中国证券报","published_at":"2026-08-28","observed_at":TODAY,"locator":"8 主要子公司情况"},
]

def E(i,name,typ,summary,short=None,imp=2,cluster="cib",status="current",fields=None,facts=None):
    d={"id":i,"name":name,"type":typ,"status":status,"cluster":cluster,"importance":imp,
       "summary":summary,"aliases":[],"sources":[SRC_H1,SRC_Q3],"fields":fields or [],"facts":facts or []}
    if short: d["short_name"]=short
    return d

E_LIST = [
 E("co-cib","兴业银行股份有限公司","company","全国性股份制银行(601166.SH)，无控股股东、无实际控制人；福建省国资合并持股第一大股东", "兴业银行",5,"root",
   facts=[{"text":"总资产10.29万亿元、归母股东权益9635亿元(2026Q3)；2026前三季营收1615.82亿元、归母净利606.91亿元(同比-3.79%)、ROE(TTM)7.79%","sources":[SRC_Q3],"date":Q3}]),
 E("gov-fj-finance","福建省财政厅","investor","机关法人；福建金投的控股股东/实控人/最终受益人；与福建金投合计持股20.57%为合并第一大股东", "福建省财政厅",5,"cib-sh",
   fields=[{"label":"统一社会信用代码","value":"11350000003591213N","sources":[SRC_H1]}]),
 E("co-fj-jintou","福建省金融投资有限责任公司","investor","福建省财政厅100%出资；直接持兴业银行16.59%，系第一大单一股东", "福建金投",5,"cib-sh",
   facts=[{"text":"2022-08监管批复、2022-09完成过户：财政厅无偿划转35.12亿股至福建金投","sources":[SRC_RATING,SRC_H1],"date":"2022-09"}]),
 E("co-picc","中国人民保险集团股份有限公司","investor","人保财险与人保寿险的控股母公司，二者合计持兴业银行8.27%且为一致行动关系","中国人保集团",3,"cib-sh"),
 E("co-picc-pc","中国人民财产保险股份有限公司-传统-普通保险产品-008C-CT001沪","investor","人保集团子公司，持兴业银行4.48%","人保财险",3,"cib-sh"),
 E("co-picc-life","中国人民人寿保险股份有限公司-分红-个险分红","investor","人保集团子公司，持兴业银行3.79%","人保寿险",3,"cib-sh"),
 E("co-tobacco","中国烟草总公司","investor","直接持兴业银行5.25%；含下属公司合计口径9.71%(2025H1财报附注)","中国烟草",4,"cib-sh"),
 E("co-tobacco-fj","中国烟草总公司福建省公司","investor","中国烟草下属公司，持兴业银行2.71%","福建烟草",2,"cib-sh"),
 E("co-dajia-life","大家人寿保险股份有限公司","investor","持兴业银行3.44%并派驻董事，构成主要股东","大家人寿",3,"cib-sh",
   fields=[{"label":"统一社会信用代码","value":"91110000556828452N","sources":[SRC_H1]},{"label":"注册资本","value":"307.90亿元","sources":[SRC_H1]}]),
 E("co-ruizhong-life","瑞众人寿保险有限责任公司","investor","持兴业银行2.69%并派驻董事；2024-08承接原华夏人寿所持股权","瑞众人寿",3,"cib-sh",
   fields=[{"label":"统一社会信用代码","value":"91110106MACN7CFT3N","sources":[SRC_H1]},{"label":"注册资本","value":"565亿元","sources":[SRC_H1]}]),
 E("co-hkscc","香港中央结算有限公司","investor","陆股通持股3.17%(2026Q3)，单季增持1.777亿股，为前十中唯一显著加仓方","港结算",2,"cib-sh"),
 E("co-fj-invest","福建省投资开发集团有限责任公司","investor","福建省国资委实控；持兴业银行2.89%，与华兴集团合计3.06%并派驻董事","福建投资开发集团",3,"cib-sh",
   fields=[{"label":"统一社会信用代码","value":"9135000068753848X3","sources":[SRC_H1]}]),
 E("co-fj-huaxing","福建省华兴集团有限责任公司","investor","福建投资开发集团子公司，与其合计持兴业银行3.06%","福建华兴集团",2,"cib-sh"),
 E("gov-fj-sasac","福建省人民政府国有资产监督管理委员会","investor","福建投资开发集团/华兴集团的控股股东、实控人及最终受益人","福建省国资委",3,"cib-sh"),
 E("co-cib-lease","兴业金融租赁有限责任公司","institution","兴业银行100%全资；注册资本90亿，2026H1净利10.94亿","兴业金租",3,"cib-sub"),
 E("co-cib-trust","兴业国际信托有限公司","institution","兴业银行持股73%；注册资本100亿，2026H1净亏8.17亿(亏损扩大)","兴业信托",3,"cib-sub"),
 E("co-cib-fund","兴业基金管理有限公司","institution","兴业银行持股90%；注册资本12亿，2026H1净利3.59亿","兴业基金",2,"cib-sub"),
 E("co-cib-consumer","兴业消费金融股份公司","institution","兴业银行持股66%；注册资本53.2亿，2026H1净利7.42亿","兴业消金",2,"cib-sub"),
 E("co-cib-wealth","兴银理财有限责任公司","institution","兴业银行100%全资；注册资本100亿，2026H1净利13.15亿(子公司最高)","兴银理财",3,"cib-sub"),
 E("co-cib-aic","兴银金融资产投资有限公司","institution","兴业银行100%全资；注册资本100亿，2025-11新设(AIC牌照)","兴银AIC",3,"cib-sub"),
 E("co-jj-bank","九江银行股份有限公司","institution","兴业银行参股10.34%(定增前)第三大股东；2026-11终止认购定增，若完成将稀释至8.13%","九江银行",3,"cib-invest",
   facts=[{"text":"2026-11-24终止认购九江银行定增内资股5486万股(约4亿元)；原持股约10.34%，定增完成后稀释至8.13%","sources":[SRC_NEWS],"date":"2026-11-24","status":"current"}]),
 E("co-huafu-sec","华福证券股份有限公司","institution","福建金投关联企业，与兴业银行存在授信类关联交易","华福证券",2,"cib-related"),
 E("co-fj-port","福建省港口集团有限责任公司","institution","主要股东级关联方(曾派驻监事，2025-12-26辞任)；关联交易授信额度441亿元","福建港口集团",2,"cib-related"),
]

def R(i,frm,to,label,typ="ownership",pct=None,sources=None,date=TODAY,status="current",nature="capital",detail=None):
    d={"id":i,"from":frm,"to":to,"type":typ,"label":label,"date":date,"status":status,"nature":nature,
       "sources":sources or [SRC_H1,SRC_Q3]}
    if pct is not None: d["percent"]=pct
    if detail: d["detail"]=detail
    return d

R_LIST = [
 R("r-cib-1","gov-fj-finance","co-fj-jintou","福建省财政厅100%持福建金投",pct=100.0,sources=[SRC_H1]),
 R("r-cib-2","co-fj-jintou","co-cib","福建金投持兴业银行16.59%",pct=16.59,sources=[SRC_Q3]),
 R("r-cib-3","gov-fj-finance","co-cib","福建省财政厅直持兴业银行3.98%",pct=3.98,sources=[SRC_Q3]),
 R("r-cib-4","gov-fj-finance","co-cib","福建省财政厅合并穿透持兴业银行20.57%(第一大股东)",pct=20.57,sources=[SRC_H1,SRC_RATING],detail="福建金投为财政厅全额出资平台；公司无控股股东/无实控人"),
 R("r-cib-5","co-picc-pc","co-cib","人保财险持兴业银行4.48%",pct=4.48,sources=[SRC_Q3]),
 R("r-cib-6","co-picc-life","co-cib","人保寿险持兴业银行3.79%",pct=3.79,sources=[SRC_Q3]),
 R("r-cib-7","co-picc","co-cib","中国人保集团合计8.27%(财险+寿险一致行动)",pct=8.27,sources=[SRC_2025H1]),
 R("r-cib-8","co-tobacco","co-cib","中国烟草总公司直持兴业银行5.25%",pct=5.25,sources=[SRC_Q3]),
 R("r-cib-9","co-tobacco-fj","co-cib","福建烟草持兴业银行2.71%",pct=2.71,sources=[SRC_Q3]),
 R("r-cib-10","co-tobacco","co-cib","中国烟草系合计9.71%(2025H1财报附注，含湖南中烟/广东烟草等)",pct=9.71,sources=[SRC_2025H1]),
 R("r-cib-11","co-dajia-life","co-cib","大家人寿持兴业银行3.44%并派驻董事",pct=3.44,sources=[SRC_Q3,SRC_H1]),
 R("r-cib-12","co-ruizhong-life","co-cib","瑞众人寿持兴业银行2.69%并派驻董事",pct=2.69,sources=[SRC_Q3,SRC_H1]),
 R("r-cib-13","co-hkscc","co-cib","香港中央结算(陆股通)持兴业银行3.17%",pct=3.17,sources=[SRC_Q3]),
 R("r-cib-14","co-fj-invest","co-cib","福建投资开发集团持兴业银行2.89%",pct=2.89,sources=[SRC_Q3]),
 R("r-cib-15","co-fj-huaxing","co-cib","福建华兴集团持兴业银行(与投资开发集团合计3.06%)",sources=[SRC_H1]),
 R("r-cib-16","gov-fj-sasac","co-fj-invest","福建省国资委为福建投资开发集团实控人",pct=100.0,sources=[SRC_H1]),
 R("r-cib-17","co-fj-invest","co-fj-huaxing","福建投资开发集团控股华兴集团",sources=[SRC_H1]),
 R("r-cib-18","co-fj-jintou","co-huafu-sec","福建金投关联华福证券(授信类关联交易)",typ="partnership",nature="business",sources=[SRC_H1]),
 R("r-cib-19","co-cib","co-cib-lease","兴业银行100%持兴业金租",pct=100.0,sources=[SRC_H1,SRC_CS]),
 R("r-cib-20","co-cib","co-cib-trust","兴业银行持兴业信托73%",pct=73.0,sources=[SRC_H1,SRC_CS]),
 R("r-cib-21","co-cib","co-cib-fund","兴业银行持兴业基金90%",pct=90.0,sources=[SRC_H1,SRC_CS]),
 R("r-cib-22","co-cib","co-cib-consumer","兴业银行持兴业消金66%",pct=66.0,sources=[SRC_H1,SRC_CS]),
 R("r-cib-23","co-cib","co-cib-wealth","兴业银行100%持兴银理财",pct=100.0,sources=[SRC_H1,SRC_CS]),
 R("r-cib-24","co-cib","co-cib-aic","兴业银行100%持兴银AIC(2025-11新设)",pct=100.0,date="2025-11",sources=[SRC_H1,SRC_CS]),
 R("r-cib-25","co-cib","co-jj-bank","兴业银行参股九江银行约10.34%(定增前，第三大股东)",pct=10.34,typ="investment",sources=[SRC_NEWS]),
 R("r-cib-26","co-cib","co-fj-port","兴业银行对福建港口集团关联方授信额度441亿元",typ="partnership",nature="business",sources=[SRC_2025H1,SRC_NEWS]),
]

F_LIST = [
 {"id":"f-cib-control","title":"无控股股东、无实际控制人；福建省国资20.57%合并第一大股东","text":"兴业银行历次定期报告与权益变动报告均表述『不存在控股股东或实际控制人』。福建省财政厅与其全额出资的福建金投合计持有43.54亿股、占20.57%，为合并持股第一大股东；财政厅是福建金投的控股股东、实控人和最终受益人，并向公司派驻董事。前十大合计48.98%(2026Q3)，国资+险资多方制衡。","sources":[SRC_Q3,SRC_H1,SRC_RATING],"entity_ids":["co-cib","gov-fj-finance","co-fj-jintou"]},
 {"id":"f-cib-shareholders","title":"股东结构：福建国资20.57%+人保8.27%+烟草9.71%+险资+陆股通","text":"2026Q3前十大：福建金投16.59%、中国烟草5.25%、人保财险4.48%、福建省财政厅3.98%、人保寿险3.79%、大家人寿3.44%、港结算3.17%、福建投资开发集团2.89%、福建烟草2.71%、瑞众人寿2.69%。人保系合计8.27%、烟草系合计9.71%(2025H1附注口径)、险资合计约14.4%。港结算Q3增持1.777亿股为唯一显著加仓方。","sources":[SRC_Q3,SRC_2025H1],"entity_ids":["co-picc","co-tobacco","co-hkscc"]},
 {"id":"f-cib-subs","title":"七牌照金融集团：兴银理财/金租/消金为主要利润子公司，兴业信托连亏","text":"兴业银行控股/全资六家金融子公司(2026H1)：兴业金租100%(净利10.94亿)、兴业信托73%(净亏8.17亿，亏损扩大)、兴业基金90%(3.59亿)、兴业消金66%(7.42亿)、兴银理财100%(13.15亿)、兴银AIC100%(2025-11新设)。叠加银行本体形成银行+信托+基金+金租+消金+理财+AIC七牌照综合金融集团。","sources":[SRC_H1,SRC_CS],"entity_ids":["co-cib-wealth","co-cib-lease","co-cib-trust"]},
 {"id":"f-cib-jjbank","title":"参股九江银行10.34%，2026-11终止认购定增","text":"兴业银行自2008年作为战略投资者入股九江银行(06190.HK)，长期为第三大股东、定增前直接持股约10.34%。2026-11-24终止认购原拟认购的5486万股内资股(约4亿元)，若定增完成持股稀释至8.13%。","sources":[SRC_NEWS],"entity_ids":["co-jj-bank"]},
 {"id":"f-cib-market","title":"2019-2026估值与股息：PB长期下行、股息率2023年见顶7.33%","text":"本地行情库年度序列：收盘价19.80(2019)→20.87(2020)→19.04(2021)→17.59(2022)→16.21(2023)→19.16(2024)→21.06(2025)→20.30(2026)；PE 6.3→5.7、PB 0.866→0.505、股息率3.48%→5.25%(2023峰值7.33%)。日均成交额18.66亿、换手率0.48%、流通市值4296亿。","sources":[SRC_MKT],"entity_ids":["co-cib"]},
]

TIMELINE = [
 {"date":"2007-02-05","title":"上交所主板上市","text":"发行价15.98元/股，首发10.01亿股、募资159.96亿元。","sources":[SRC_RATING],"entity_ids":["co-cib"]},
 {"date":"2021-12-31","title":"发行500亿元兴业转债","text":"兴业转债(113052.SH)发行总额500亿，转股期2022-06-30至2027-12-26，最新转股价20.13元。","sources":[SRC_RATING],"entity_ids":["co-cib"]},
 {"date":"2022-09","title":"福建省财政厅划转35.12亿股至福建金投完成过户","text":"2022-08银保监会批复(银保监复〔2022〕549号)，2022-09完成股份划转登记。","sources":[SRC_RATING,SRC_H1],"entity_ids":["gov-fj-finance","co-fj-jintou"]},
 {"date":"2024-08-20","title":"华夏人寿所持股权转移至瑞众人寿","text":"华夏人寿将持有的兴业银行股权转移至瑞众人寿，原派驻董事顺延。","sources":[SRC_H1],"entity_ids":["co-ruizhong-life"]},
 {"date":"2025-05","title":"福建省财政厅可转债全额转股","text":"2025-05-14及05-27将86.44亿元兴业转债转为3.88亿股普通股，总股本增至211.63亿股，福建国资话语权提升。","sources":[SRC_2025H1],"entity_ids":["gov-fj-finance","co-cib"]},
 {"date":"2025-11","title":"兴银金融资产投资(AIC)成立","text":"注册资本100亿元，兴业银行100%全资，2025年获批筹建。","sources":[SRC_H1,SRC_CS],"entity_ids":["co-cib-aic"]},
 {"date":"2025-12-26","title":"福建港口集团派驻监事辞任","text":"辞任后仍构成关联方，但不构成主要股东。","sources":[SRC_H1],"entity_ids":["co-fj-port"]},
 {"date":"2026-11-24","title":"终止认购九江银行定增内资股","text":"与九江银行签订内资股认购终止协议，不再认购5486万股(约4亿元)。","sources":[SRC_NEWS],"entity_ids":["co-jj-bank"]},
]

METRICS = [
 {"label":"合并持股第一大股东","value":"福建省国资 20.57%","detail":"福建省财政厅3.98%+福建金投16.59%，2026Q3","sources":[SRC_Q3,SRC_H1]},
 {"label":"无控股股东/无实控人","value":"是","detail":"历次定期报告一致表述，2026Q3","sources":[SRC_Q3]},
 {"label":"总资产","value":"10.29万亿元","detail":"2026Q3末","sources":[SRC_Q3]},
 {"label":"归母净利润","value":"606.91亿元(同比-3.79%)","detail":"2026年前三季度","sources":[SRC_Q3]},
 {"label":"PB / 股息率(TTM)","value":"0.49倍 / 5.45%","detail":"2026-12-03收盘19.55元，行情库+评级报告","sources":[SRC_MKT,SRC_RATING]},
]

d = {
 "schema_version":1,
 "meta":{"title":"兴业银行 完整资本网络调查","subtitle":"资本网络穿透调查（ETF成分股·华宝银行ETF权重10.97%）",
   "root_id":"co-cib","as_of":TODAY,"snapshot_at":TODAY,
   "summary":"无控股股东/无实控人；福建省财政厅+福建金投合并20.57%为第一大股东，人保8.27%+烟草9.71%+险资约14.4%多方制衡；六家金融子公司成七牌照集团，参股九江银行10.34%且2026-11终止认购定增。",
   "core_ids":["co-cib","gov-fj-finance","co-fj-jintou"],"language":"zh-CN","navigation":[]},
 "entities":E_LIST,"relationships":R_LIST,"sources":SOURCES,"assets":[],
 "findings":F_LIST,"sections":[],"questions":[],"archives":[],"timeline":TIMELINE,
 "claims":[],"evidence_manifest":[],"metrics":METRICS,
}

os.makedirs("companies/601166",exist_ok=True)
with open("companies/601166/dossier.json","w",encoding="utf-8") as f:
    json.dump(d,f,ensure_ascii=False,indent=1)
print("wrote 601166: %d entities, %d rels, %d sources, %d findings" %
      (len(E_LIST),len(R_LIST),len(SOURCES),len(F_LIST)))
