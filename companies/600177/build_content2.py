#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dossier content layer 2: meta, findings, sections, questions, archives, timeline, claims, metrics."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
data = json.load(open(BASE/"dossier.json", encoding="utf-8"))

data["meta"] = {
    "title":"雅戈尔时尚股份有限公司｜深度背景调查",
    "subtitle":"男装主业、地产收缩与股权投资驱动的资本结构",
    "root_id":"co-youngor",
    "as_of":"2026-12-03",
    "summary":"雅戈尔（600177.SH）是一家以男装起家、深度绑定宁波的民营控股上市公司。名义主业为品牌服装，2025年时尚板块营收74.33亿元却只贡献0.96亿元净利；地产结转41.57亿元并首次亏损1.06亿元；公司24.47亿元归母净利润几乎全部来自对宁波银行、中信股份等蓝筹的股权投资（投资净利24.71亿元）。2026年5月完成代际传承，李如成卸任、其女李寒穷接任董事长兼总裁，控股股东雅戈尔控股持股40.33%。",
    "core_ids":["co-youngor","person-li-rucheng","person-li-hanqiong","co-holding","co-nbcb","co-citic","brand-youngor","co-yintai"],
    "language":"zh-CN",
    "navigation":[
        {"label":"先认识公司","target":"overview"},
        {"label":"关联公司主线","target":"network"},
        {"label":"资本与股东","target":"section-capital"},
        {"label":"三大板块与资金","target":"section-segments"},
        {"label":"品牌与渠道","target":"section-brand"},
        {"label":"人物与传承","target":"section-people"},
        {"label":"核心问题","target":"questions"},
        {"label":"完整资料档案","target":"archives"},
    ],
}

# ---------------- findings ----------------
data["findings"] = [
    {"id":"finding-profit-source","title":"利润几乎全部来自投资，而非服装","text":"2025年归母净利润24.47亿元中，投资业务贡献24.71亿元，超过净利润总额；时尚板块净利仅0.96亿元（同比-77.75%），地产板块转为亏损1.06亿元。公司的盈利结构本质是“股权投资 + 分红/权益法”，而非服装经营。","sources":["S001","S002","S003"],"entity_ids":["co-youngor","co-nbcb","co-citic"]},
    {"id":"finding-realestate-loss","title":"地产板块2025年首次年度亏损","text":"2025年地产结转营收41.57亿元（同比-44.36%），归母净利润由2024年盈利1.54亿元转为亏损1.06亿元；尾盘预售收入9.56亿元（同比-68.46%）。地产业务处于收缩尾声。","sources":["S002"],"entity_ids":["co-youngor"]},
    {"id":"finding-succession","title":"2026年5月完成代际传承","text":"2026-05-21年度股东大会选举李寒穷为第十二届董事，李如成不再参选、退出日常经营；李寒穷任董事长兼总裁、法定代表人。李如成仍为实际控制人。","sources":["S004"],"entity_ids":["person-li-hanqiong","person-li-rucheng","co-youngor"]},
    {"id":"finding-control","title":"控股股东持股40.33%，实控人为李如成","text":"截至2026-09-30，宁波雅戈尔控股持股40.33%，昆仑信托8.70%，证金5.43%，李如成直接持股2.82%。雅戈尔控股由李如成设立并控制，形成稳定的家族控制结构。","sources":["S005"],"entity_ids":["co-holding","person-li-rucheng","co-youngor"]},
    {"id":"finding-fashion-mix","title":"时尚板块靠多品牌与渠道扩张对冲主品牌压力","text":"2025年时尚营收74.33亿元（+9.33%）但净利大跌，主因毛利率与费用压力；多品牌营收16.27亿元占比升至24.54%，直营门店1884家。2026H1时尚营收37.95亿元（+3%），多品牌占比26.15%，趋势延续。","sources":["S002","S003","S007"],"entity_ids":["co-youngor","brand-youngor","brand-multi"]},
]

# ---------------- sections ----------------
data["sections"] = [
    {"id":"section-capital","title":"资本与股东结构","kicker":"资本",
     "intro":"家族控股 + 机构/信托并存的稳定股权结构，控股股东持股近年小幅上升。",
     "blocks":[
        {"title":"前十大股东（2026-09-30）","text":"宁波雅戈尔控股40.33%、昆仑信托·添盈一号8.70%、证金公司5.43%、李如成2.82%、香港中央结算2.42%；其余为ETF与雅戈尔投资等。","sources":["S005"],"entity_ids":["co-holding","inv-kunlun","inv-csf","person-li-rucheng"]},
        {"title":"控制链","text":"李如成设立并控制宁波雅戈尔控股，后者为上市公司控股股东；李如成另直接持股2.82%。家族通过“控股平台+个人直持”双重持股。","sources":["S005","S002"],"entity_ids":["person-li-rucheng","co-holding","co-youngor"]},
     ]},
    {"id":"section-segments","title":"三大板块与资金","kicker":"业务",
     "intro":"时尚、地产、投资三足鼎立，但利润来源高度集中在投资。",
     "blocks":[
        {"title":"2025年板块表现","text":"整体营收115.82亿元（-18.37%）、归母净利24.47亿元（-11.57%）。时尚营收74.33亿元（+9.33%）/净利0.96亿元（-77.75%）；地产结转41.57亿元（-44.36%）/亏1.06亿元；投资归母净利24.71亿元。","sources":["S001","S002","S003"],"entity_ids":["co-youngor"],
         "chart":{"title":"2025年板块营收与净利（亿元）","unit":"亿元","decimals":2,
            "rows":[
              {"label":"时尚板块","segments":[{"name":"营收","value":74.33},{"name":"净利","value":0.96}]},
              {"label":"地产板块","segments":[{"name":"营收","value":41.57},{"name":"净利","value":-1.06}]},
              {"label":"投资业务","segments":[{"name":"净利","value":24.71}]},
            ],
            "note":"净利为负表示亏损；投资业务仅列净利。数据口径见2025年报与媒体整理。","sources":["S002","S003"]}},
        {"title":"投资资产构成","text":"长期持有宁波银行约10%、中信股份约9.61%，以权益法核算并获取分红。2025年减持部分收回现金77.14亿元，期末证券账面价值合计56.47亿元（期初88.29亿元）。","sources":["S012","S002"],"entity_ids":["co-nbcb","co-citic","co-youngor"]},
        {"title":"2026年最新经营","text":"2026Q1营收28.82亿元（+3.10%）、归母净利9.22亿元（+14.73%），经营现金流同比-55.83%。2026H1营收51.49亿元（+0.73%）、归母净利21.23亿元（+23.79%），时尚营收37.95亿元（+3%）。","sources":["S006","S007"],"entity_ids":["co-youngor"]},
     ]},
    {"id":"section-brand","title":"品牌、产品与渠道","kicker":"产品",
     "intro":"以男装主品牌为基本盘，多品牌与直营渠道扩张是当前增长抓手。",
     "blocks":[
        {"title":"主品牌与渠道","text":"主品牌YOUNGOR覆盖衬衫、西服、休闲；直营渠道占比95%以上，截至2025年末直营门店1884家（净增13家）。","sources":["S002","S010"],"entity_ids":["brand-youngor","co-youngor"]},
        {"title":"多品牌矩阵","text":"MAYOR、HART MARX、汉麻世家HANP等高端/细分品牌；2025年1月收购法国童装Bonpoint 100%，另持美国潮牌Undefeated 40%。2025年多品牌营收16.27亿元、占比24.54%。","sources":["S010","S011","S003"],"entity_ids":["brand-multi","co-youngor"]},
        {"title":"渠道并购","text":"2024年12月以约74亿元从阿里巴巴收购银泰百货100%股权，2025年2月获无条件批准，强化时尚零售渠道版图。","sources":["S013"],"entity_ids":["co-yintai","co-youngor"]},
     ]},
    {"id":"section-people","title":"人物与代际传承","kicker":"人物",
     "intro":"创始人李如成创业四十余年，2026年将经营权交给其女李寒穷。",
     "blocks":[
        {"title":"创始人","text":"李如成1951年生，1981年起经营青春服装厂，把2万元起家的小作坊做成上市公司；2026-05卸任董事长、退出日常经营，仍为实际控制人。","sources":["S009","S004"],"entity_ids":["person-li-rucheng"]},
        {"title":"接棒者","text":"李寒穷1977年生，李如成之女；历任副董事长、总经理、总裁，2026-05-21当选董事长兼总裁、法定代表人。","sources":["S004","S002"],"entity_ids":["person-li-hanqiong"]},
     ]},
]

# ---------------- questions ----------------
data["questions"] = [
    {"id":"question-profit","question":"雅戈尔的钱到底从哪里赚？","answer":"主要来自股权投资而非服装。2025年归母净利24.47亿元中投资业务贡献24.71亿元，时尚板块净利仅0.96亿元，地产亏损1.06亿元。","why_it_matters":"判断公司本质是“时尚公司”还是“投资控股平台”，直接影响估值逻辑。","sources":["S001","S002","S003"],
     "evidence":[{"text":"分板块净利：投资24.71亿 > 整体净利24.47亿；时尚0.96亿；地产-1.06亿。","sources":["S002","S003"],"entity_ids":["co-youngor","co-nbcb","co-citic"]}]},
    {"id":"question-control","question":"谁控制公司，接班后控制权是否稳定？","answer":"李如成为实际控制人，通过宁波雅戈尔控股持股40.33%并个人直持2.82%。2026年5月其女李寒穷接任董事长兼总裁，控制权在家族内平稳交接。","why_it_matters":"家族控制与代际传承是长期治理与战略连续性的核心变量。","sources":["S005","S004"],
     "evidence":[{"text":"前十大股东与董事会换届公告。","sources":["S005","S004"],"entity_ids":["co-holding","person-li-rucheng","person-li-hanqiong"]}]},
    {"id":"question-realestate","question":"地产板块是否已见底？","answer":"2025年地产结转41.57亿元（-44.36%）并首次年度亏损1.06亿元，尾盘预售9.56亿元（-68.46%），处于收缩尾声但尚未完全出清。","why_it_matters":"地产拖累与资金占用是时尚主业投入的约束条件。","sources":["S002"],
     "evidence":[{"text":"地产结转、亏损与预售数据。","sources":["S002"],"entity_ids":["co-youngor"]}]},
    {"id":"question-fashion","question":"服装主业能否独立支撑盈利？","answer":"暂不能。2025年时尚营收74.33亿元（+9.33%）但净利仅0.96亿元（-77.75%）；2026H1时尚营收37.95亿元（+3%），多品牌占比升至26.15%，修复仍需时间。","why_it_matters":"“回归主业”战略能否兑现，取决于时尚板块利润率修复。","sources":["S002","S007"],
     "evidence":[{"text":"时尚板块营收/净利与多品牌占比。","sources":["S002","S007"],"entity_ids":["co-youngor","brand-youngor","brand-multi"]}]},
]

# ---------------- archives ----------------
data["archives"] = [
    {"id":"archive-people","title":"人物档案","intro":"创始人、接棒者及家族关系。",
     "entity_ids":["person-li-rucheng","person-li-hanqiong"],
     "source_ids":["S002","S004","S009"],
     "blocks":[{"title":"任职与传承","text":"李如成1981年起经营青春服装厂，2026-05卸任；李寒穷2016年任总经理、2017年副董事长、2023年副董事长兼总裁、2026-05董事长兼总裁。二人为父女。","sources":["S004","S009","S002"]}]},
    {"id":"archive-capital","title":"资本与投资档案","intro":"控股股东、机构股东与长期股权投资标的。",
     "entity_ids":["co-holding","inv-kunlun","inv-csf","co-nbcb","co-citic"],
     "source_ids":["S005","S012","S002"],
     "blocks":[{"title":"持股与投资","text":"控股股东40.33%；持宁波银行约10%、中信股份约9.61%；2025年减持收回77.14亿元，期末证券账面56.47亿元。","sources":["S005","S012","S002"]}]},
    {"id":"archive-business","title":"业务与并购档案","intro":"品牌矩阵、渠道与重大并购。",
     "entity_ids":["brand-youngor","brand-multi","co-yintai","co-youngor"],
     "source_ids":["S002","S003","S010","S011","S013"],
     "blocks":[{"title":"品牌与渠道","text":"主品牌YOUNGOR + 多品牌矩阵；2025年1月收购Bonpoint；2024年12月约74亿元收购银泰100%。","sources":["S002","S011","S013"]}]},
]

# ---------------- timeline ----------------
data["timeline"] = [
    {"date":"1979-01-01","title":"青春服装厂成立","text":"宁波鄞县成立青春服装厂，2万元知青安置费起家的小作坊。","sources":["S009"],"entity_ids":["co-youngor","person-li-rucheng"]},
    {"date":"1981-01-01","title":"李如成开始经营","text":"李如成自1981年起经营青春服装厂。","sources":["S009"],"entity_ids":["person-li-rucheng"]},
    {"date":"2023-12-28","title":"更名雅戈尔时尚股份","text":"完成公司名称变更，聚焦时尚主业，简称与代码不变。","sources":["S008"],"entity_ids":["co-youngor"]},
    {"date":"2024-12-17","title":"约74亿元收购银泰","text":"雅戈尔集团及银泰管理团队财团从阿里巴巴收购银泰100%股权。","sources":["S013"],"entity_ids":["co-youngor","co-yintai"]},
    {"date":"2025-01-01","title":"收购Bonpoint 100%","text":"从EPI手中收购法国童装品牌Bonpoint全部股权。","sources":["S011"],"entity_ids":["co-youngor","brand-multi"]},
    {"date":"2026-04-28","title":"披露2025年年报","text":"2025年营收115.82亿元、归母净利24.47亿元；投资净利24.71亿元。","sources":["S001","S003"],"entity_ids":["co-youngor"]},
    {"date":"2026-05-21","title":"二代接班","text":"李寒穷当选第十二届董事长兼总裁、法定代表人，李如成退出日常经营。","sources":["S004"],"entity_ids":["person-li-hanqiong","person-li-rucheng","co-youngor"]},
    {"date":"2026-08-30","title":"2026年半年报","text":"营收51.49亿元(+0.73%)、归母净利21.23亿元(+23.79%)。","sources":["S007"],"entity_ids":["co-youngor"]},
]

# ---------------- claims ----------------
def ev(src, loc, pub, snap):
    return {"source_id":src,"locator":loc,"published_at":pub,"accessed_at":"2026-12-03","snapshot_id":snap}

data["claims"] = [
    {"id":"claim-2025-profit","text":"2025年归母净利润24.47亿元，其中投资业务贡献24.71亿元，时尚板块0.96亿元，地产板块-1.06亿元。","kind":"fact",
     "entity_ids":["co-youngor","co-nbcb","co-citic"],"source_ids":["S002","S003","S001"],"locator":"2025年报分板块数据",
     "published_at":"2026-04-28","effective_at":None,"as_of":"2025-12-31","accessed_at":"2026-12-03",
     "evidence":[ev("S002","正文分板块段","2026-05-04","snap-sohu-2025"),ev("S003","年报要点","2026-05-28","snap-ef360")]},
    {"id":"claim-control","text":"宁波雅戈尔控股持股40.33%，李如成直接持股2.82%，为实际控制人。","kind":"fact",
     "entity_ids":["co-holding","person-li-rucheng","co-youngor"],"source_ids":["S005"],"locator":"前十大股东表(2026-09-30)",
     "published_at":"2026-10-31","effective_at":None,"as_of":"2026-09-30","accessed_at":"2026-12-03",
     "evidence":[ev("S005","前十大股东表","2026-10-31","snap-shareholders")]},
    {"id":"claim-succession","text":"2026-05-21李寒穷当选董事长兼总裁、法定代表人，李如成不再参选董事。","kind":"fact",
     "entity_ids":["person-li-hanqiong","person-li-rucheng","co-youngor"],"source_ids":["S004"],"locator":"股东会/董事会决议",
     "published_at":"2026-05-22","effective_at":"2026-05-21","as_of":"2026-05-21","accessed_at":"2026-12-03",
     "evidence":[ev("S004","决议段","2026-05-22","snap-jfdaily")]},
    {"id":"claim-investments","text":"长期持有宁波银行约10%、中信股份约9.61%，以权益法核算并获取分红。","kind":"fact",
     "entity_ids":["co-youngor","co-nbcb","co-citic"],"source_ids":["S012"],"locator":"正文",
     "published_at":"2026-05-25","effective_at":None,"as_of":"2025-12-31","accessed_at":"2026-12-03",
     "evidence":[ev("S012","正文","2026-05-25","snap-cbn")]},
    {"id":"claim-h1-2026","text":"2026H1营收51.49亿元(+0.73%)、归母净利21.23亿元(+23.79%)。","kind":"fact",
     "entity_ids":["co-youngor"],"source_ids":["S007"],"locator":"半年报要点",
     "published_at":"2026-08-30","effective_at":None,"as_of":"2026-06-30","accessed_at":"2026-12-03",
     "evidence":[ev("S007","要点","2026-08-30","snap-h1")]},
]

# ---------------- metrics ----------------
data["metrics"] = [
    {"label":"2025年营业收入","value":"115.82亿元","detail":"同比 -18.37%","sources":["S001","S003"]},
    {"label":"2025年归母净利润","value":"24.47亿元","detail":"同比 -11.57%","sources":["S001","S003"]},
    {"label":"投资业务净利","value":"24.71亿元","detail":"2025年，超过整体净利","sources":["S002","S003"]},
    {"label":"控股股东持股","value":"40.33%","detail":"宁波雅戈尔控股，2026-09-30","sources":["S005"]},
    {"label":"实际控制人","value":"李如成","detail":"直接持股2.82%","sources":["S005"]},
    {"label":"2026H1归母净利","value":"21.23亿元","detail":"同比 +23.79%","sources":["S007"]},
]

json.dump(data, open(BASE/"dossier.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("full dossier written")
print("counts:", {k:len(data[k]) for k in ["entities","relationships","sources","findings","sections","questions","archives","timeline","claims","evidence_manifest","metrics"]})
