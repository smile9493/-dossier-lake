#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construct the Youngor dossier.json (data model v1) — content layer."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
data = json.load(open(BASE/"dossier.json", encoding="utf-8"))

A = "2026-12-03"  # accessed / as_of

def field(label, value, srcs=None):
    return {"label":label, "value":value, "sources":srcs or []}

# ---------------- entities ----------------
entities = [
    {
        "id":"co-youngor","name":"雅戈尔时尚股份有限公司","short_name":"雅戈尔",
        "type":"company","status":"current","cluster":"company","importance":5,
        "summary":"上交所主板上市公司（600177.SH），前身1979年青春服装厂。业务横跨品牌服装（时尚）、地产开发与股权投资三大板块；2023年12月由“雅戈尔集团股份有限公司”更名为现名，2026年5月完成代际传承，李寒穷接任董事长兼总裁。",
        "aliases":["雅戈尔集团股份有限公司（旧名）","YOUNGOR"],
        "sources":["S001","S008","S004"],
        "fields":[
            field("证券代码","600177.SH（上交所主板）",["S001"]),
            field("公司全称","雅戈尔时尚股份有限公司（2023-12 更名）",["S008"]),
            field("注册/办公地","浙江省宁波市海曙区鄞县大道西段2号",["S001"]),
            field("法定代表人","李寒穷（2026-05 起，董事长兼总裁）",["S004"]),
            field("实际控制人","李如成",["S005"]),
            field("2025年营业收入","115.82 亿元，同比 -18.37%",["S001","S003"]),
            field("2025年归母净利润","24.47 亿元，同比 -11.57%",["S001","S003"]),
        ],
        "facts":[
            {"text":"三大板块：时尚（品牌服装）、地产开发、股权投资。2025年归母净利润几乎全部来自投资业务。","date":"2026-04-28","sources":["S001","S002"]},
            {"text":"2023年12月完成名称变更，聚焦时尚主业，证券简称仍为“雅戈尔”。","date":"2023-12-28","sources":["S008"]},
        ],
        "sections":[
            {"title":"公司是什么","text":"一家以男装起家、深度绑定宁波的民营控股上市公司。名义主业为品牌服装，但盈利高度依赖对宁波银行、中信股份等金融/蓝筹资产的长期股权投资，被市场称为“服装界的伯克希尔”。","sources":["S002","S012"]},
        ],
    },
    {
        "id":"person-li-rucheng","name":"李如成","type":"person","status":"current",
        "role":"创始人、实际控制人（2026-05 卸任董事长）","cluster":"people","importance":5,
        "summary":"1951年生，雅戈尔创始人。1981年起经营青春服装厂，把2万元起家的小作坊做成横跨服装、地产、投资的上市公司。2026年5月董事会换届后不再参选董事、退出日常经营，仍为公司实际控制人。",
        "sources":["S004","S005","S009"],
        "career":[
            {"date":"1981-01-01","title":"经营青春服装厂","text":"自1981年起经营前身青春服装厂，后创立雅戈尔。","sources":["S009"]},
            {"date":"2026-05-21","title":"卸任董事长","text":"不再参选第十二届董事，届满后退出日常经营决策。","sources":["S004"]},
        ],
        "fields":[
            field("直接持股","2.82%（2026-09-30）",["S005"]),
            field("控制路径","通过宁波雅戈尔控股间接控制上市公司",["S005"]),
        ],
    },
    {
        "id":"person-li-hanqiong","name":"李寒穷","type":"person","status":"current",
        "role":"董事长兼总裁、法定代表人（2026-05 起）","cluster":"people","importance":5,
        "summary":"1977年生，李如成之女。曾任雅戈尔(香港)实业副总经理、上海凯石投资副总经理；历任公司副董事长、总经理、总裁。2026年5月21日当选第十二届董事长兼总裁，成为公司法定代表人，完成二代接班。",
        "sources":["S004","S002"],
        "career":[
            {"date":"2016-01-01","title":"兼任总经理","text":"2016年兼任公司总经理。","sources":["S004"]},
            {"date":"2017-01-01","title":"任副董事长","text":"2017年任公司副董事长。","sources":["S004"]},
            {"date":"2023-01-01","title":"副董事长兼总裁","text":"2023年起任副董事长兼总裁。","sources":["S004"]},
            {"date":"2026-05-21","title":"董事长兼总裁","text":"当选第十二届董事长兼总裁、法定代表人。","sources":["S004"]},
        ],
        "fields":[field("直接持股","约0.09%（媒体口径）",["S002"])],
    },
    {
        "id":"co-holding","name":"宁波雅戈尔控股有限公司","short_name":"雅戈尔控股",
        "type":"investor","status":"current","cluster":"capital","importance":4,
        "summary":"上市公司控股股东，李如成设立并控制。2026-09-30持有上市公司40.33%股份。",
        "sources":["S005"],
        "fields":[
            field("持股比例","40.33%（2026-09-30）",["S005"]),
            field("历史持股","2026-06-30 为39.52%；2025-12-31 为38.90%",["S005"]),
        ],
    },
    {
        "id":"inv-kunlun","name":"昆仑信托·添盈投资一号集合资金信托计划",
        "type":"investor","status":"current","cluster":"capital","importance":3,
        "summary":"第二大股东，2026-09-30持股8.70%。持股比例较2025年末的9.24%略有下降。",
        "sources":["S005"],
        "fields":[field("持股比例","8.70%（2026-09-30）",["S005"])],
    },
    {
        "id":"inv-csf","name":"中国证券金融股份有限公司","short_name":"证金公司",
        "type":"institution","status":"current","cluster":"capital","importance":2,
        "summary":"国家队机构股东，2026-09-30持股5.43%，多个季度保持稳定。",
        "sources":["S005"],
        "fields":[field("持股比例","5.43%（2026-09-30）",["S005"])],
    },
    {
        "id":"co-nbcb","name":"宁波银行股份有限公司","short_name":"宁波银行",
        "type":"institution","status":"current","cluster":"capital","importance":4,
        "summary":"雅戈尔长期重仓持有的城商行（002142.SZ），持股约10%，以权益法核算并获取分红，是投资收益的重要来源。",
        "sources":["S012"],
        "fields":[field("持股比例","约10%（媒体口径）",["S012"])],
    },
    {
        "id":"co-citic","name":"中国中信股份有限公司","short_name":"中信股份",
        "type":"institution","status":"current","cluster":"capital","importance":4,
        "summary":"港股蓝筹（0267.HK），雅戈尔持股约9.61%，2025年通过减持部分收回现金，期末证券账面价值合计56.47亿元。",
        "sources":["S012","S002"],
        "fields":[field("持股比例","约9.61%（媒体口径）",["S012"])],
    },
    {
        "id":"co-yintai","name":"银泰商业（银泰百货）","short_name":"银泰",
        "type":"company","status":"current","cluster":"business","importance":3,
        "summary":"2024年12月由雅戈尔集团及银泰管理团队组成的财团以约74亿元从阿里巴巴收购100%股权，2025年2月获市场监管总局无条件批准，用于拓展时尚零售渠道。",
        "sources":["S013"],
        "fields":[field("交易金额","约74亿元（100%股权）",["S013"])],
    },
    {
        "id":"brand-youngor","name":"YOUNGOR（雅戈尔）","type":"brand","status":"current",
        "cluster":"product","importance":4,
        "summary":"主品牌，男装（衬衫、西服、休闲）为核心。直营渠道占比95%以上，截至2025年末直营门店1884家。",
        "sources":["S002","S010"],
    },
    {
        "id":"brand-multi","name":"多品牌矩阵（MAYOR / HART MARX / HANP / Bonpoint / Undefeated等）",
        "type":"brand","status":"current","cluster":"product","importance":3,
        "summary":"高端及细分品牌组合：MAYOR、HART MARX、汉麻世家HANP；2025年1月收购法国童装Bonpoint 100%；另持美国潮牌Undefeated 40%股权。2025年多品牌营收16.27亿元，占比24.54%。",
        "sources":["S010","S011","S003"],
        "fields":[field("多品牌营收","16.27亿元，占比24.54%（2025年）",["S003"])],
    },
]
data["entities"] = entities

# ---------------- relationships ----------------
relationships = [
    {"id":"rel-holding-co","from":"co-holding","to":"co-youngor","type":"ownership",
     "label":"控股股东，持股40.33%","percent":40.33,"date":"2026-09-30","status":"current",
     "nature":"capital","sources":["S005"]},
    {"id":"rel-li-control","from":"person-li-rucheng","to":"co-holding","type":"control",
     "label":"设立并控制雅戈尔控股","date":"2020-09-21","status":"current","nature":"capital",
     "sources":["S005","S002"]},
    {"id":"rel-li-direct","from":"person-li-rucheng","to":"co-youngor","type":"ownership",
     "label":"直接持股2.82%","percent":2.82,"date":"2026-09-30","status":"current",
     "nature":"capital","sources":["S005"]},
    {"id":"rel-kunlun","from":"inv-kunlun","to":"co-youngor","type":"ownership",
     "label":"持股8.70%","percent":8.70,"date":"2026-09-30","status":"current",
     "nature":"capital","sources":["S005"]},
    {"id":"rel-csf","from":"inv-csf","to":"co-youngor","type":"ownership",
     "label":"持股5.43%","percent":5.43,"date":"2026-09-30","status":"current",
     "nature":"capital","sources":["S005"]},
    {"id":"rel-hanqiong-chair","from":"person-li-hanqiong","to":"co-youngor","type":"employment",
     "label":"董事长兼总裁、法定代表人","date":"2026-05-21","status":"current",
     "nature":"business","sources":["S004"]},
    {"id":"rel-rucheng-hanqiong","from":"person-li-rucheng","to":"person-li-hanqiong","type":"family",
     "label":"父女","status":"current","nature":"business","sources":["S004","S002"]},
    {"id":"rel-youngor-nbcb","from":"co-youngor","to":"co-nbcb","type":"investment",
     "label":"持股约10%，权益法核算","percent":10,"date":"2026-05-25","status":"current",
     "nature":"capital","sources":["S012"]},
    {"id":"rel-youngor-citic","from":"co-youngor","to":"co-citic","type":"investment",
     "label":"持股约9.61%，权益法核算","percent":9.61,"date":"2026-05-25","status":"current",
     "nature":"capital","sources":["S012"]},
    {"id":"rel-youngor-yintai","from":"co-youngor","to":"co-yintai","type":"acquisition",
     "label":"财团收购100%股权（约74亿元）","date":"2024-12-17","status":"current",
     "nature":"business","sources":["S013"]},
    {"id":"rel-youngor-brand","from":"co-youngor","to":"brand-youngor","type":"operation",
     "label":"运营主品牌YOUNGOR","date":"2023-12-28","status":"current",
     "nature":"business","sources":["S002","S010"]},
    {"id":"rel-youngor-multi","from":"co-youngor","to":"brand-multi","type":"operation",
     "label":"运营多品牌矩阵","date":"2025-01-01","status":"current",
     "nature":"business","sources":["S010","S003"]},
]
data["relationships"] = relationships

json.dump(data, open(BASE/"dossier.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("entities", len(entities), "relationships", len(relationships))
