#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_aodong_dossier.py — 吉林敖东(000623) 资本网络 dossier。

数据来源（2026-12-03 实测）：
  本地行情库 market.duckdb（日线/估值/股东增减持）+ 同花顺快查工商穿透。
核心逻辑（与雅戈尔同构、且更极端）：
  吉林敖东是「券商影子股」——主业医药，利润几乎全靠参股广发证券16.01%的权益法收益；
  自身总市值198亿 < 所持广发16.01%对应市值231亿（=自身116.6%），深度折价。
"""
from __future__ import annotations
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "dossier.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

d = {
    "schema_version": 1,
    "meta": {
        "title": "吉林敖东药业集团股份有限公司 资本网络调查",
        "subtitle": "券商影子股的深度折价：医药主业 + 广发证券16%权益法压舱",
        "root_id": "co-aodong",
        "as_of": "2026-12-03",
        "language": "zh",
        "summary": "吉林敖东(000623.SZ)是A股典型「券商影子股」：主业为医药（中成药/鹿茸/保健品），"
                   "但利润几乎全部来自参股广发证券16.01%（第二大股东，权益法核算）的投资收益。"
                   "2026-11-20自身总市值仅198亿元，而其持有的广发16.01%股权对应市值约231亿元——"
                   "持股市值已达自身市值的116.6%，即市场按『八五折买广发+白送全部医药资产』定价。"
                   "控制权为敦化金诚实业(27.35%)领衔的管理层集体控股，李秀林任董事长。"
                   "广发证券另反向持有吉林敖东3.6%，形成交叉持股。",
        "core_ids": ["co-aodong", "co-gf-sec", "co-holding-jc", "person-li-xiulin",
                     "co-liaoning-chengda", "co-zs-utility"],
        "navigation": [],
    },
    "entities": [
        {"id": "co-aodong", "name": "吉林敖东药业集团股份有限公司", "short_name": "吉林敖东",
         "type": "company", "status": "current", "cluster": "core", "importance": 5,
         "summary": "深交所主板(000623.SZ)，1993年成立，注册地吉林敦化。主业医药（中成药、鹿茸制品、保健品、"
                    "医药商业），同时是广发证券第二大股东(16.01%)。利润高度依赖广发权益法投资收益，"
                    "是A股老牌「券商影子股」。董事长李秀林，管理层通过敦化金诚实业集体控股。",
         "sources": ["S001", "S002", "S003"],
         "fields": [
             {"label": "证券代码", "value": "000623.SZ（深交所主板）", "sources": ["S001"]},
             {"label": "成立/上市", "value": "1993-03-20 成立", "sources": ["S001"]},
             {"label": "注册地", "value": "吉林省敦化市敖东大街2158号", "sources": ["S001"]},
             {"label": "董事长", "value": "李秀林", "sources": ["S002"]},
             {"label": "总市值", "value": "约198亿元（2026-11-20）", "sources": ["S003"]},
             {"label": "PB", "value": "0.61（2026-11-20，长期破净）", "sources": ["S003"]},
             {"label": "核心资产", "value": "广发证券16.01%股权（对应市值约231亿元）", "sources": ["S003", "S004"]},
         ]},
        {"id": "co-gf-sec", "name": "广发证券股份有限公司", "short_name": "广发证券",
         "type": "institution", "status": "current", "cluster": "capital", "importance": 5,
         "summary": "头部券商(000776.SZ/1776.HK)。吉林敖东持16.01%（12.53亿股，第二大股东，权益法核算），"
                    "是吉林敖东利润的主要来源。同时反向持吉林敖东3.6%，形成交叉持股。"
                    "与辽宁成大(12.4%)、中山公用(8.78%)合称「广发三剑客」，三家均为影子股。",
         "sources": ["S004", "S005", "S003"],
         "fields": [
             {"label": "吉林敖东持股", "value": "16.01%（12.53亿股，第二大股东）", "sources": ["S004"]},
             {"label": "会计分类", "value": "长期股权投资·权益法（进损益）", "sources": ["S005"]},
             {"label": "广发持吉林敖东", "value": "3.6%（反向交叉持股）", "sources": ["S002"]},
             {"label": "总市值", "value": "约1444亿元（2026-11-20）", "sources": ["S003"]},
             {"label": "PB", "value": "1.02", "sources": ["S003"]},
         ]},
        {"id": "co-holding-jc", "name": "敦化市金诚实业有限责任公司", "short_name": "敦化金诚实业",
         "type": "investor", "status": "current", "cluster": "control", "importance": 4,
         "summary": "吉林敖东控股股东，持27.35%。由修刚、李秀林、郭淑芹等管理层自然人持股，"
                    "是管理层集体控股平台（非单一实控人）。另有敦化金源投资持7.90%为一致行动。",
         "sources": ["S002"],
         "fields": [
             {"label": "持股", "value": "27.35%（控股股东）", "sources": ["S002"]},
             {"label": "性质", "value": "管理层自然人持股平台（修刚/李秀林/郭淑芹等）", "sources": ["S002"]},
             {"label": "一致行动", "value": "敦化金源投资7.90%", "sources": ["S002"]},
         ]},
        {"id": "person-li-xiulin", "name": "李秀林", "short_name": "李秀林",
         "type": "person", "status": "current", "cluster": "control", "importance": 3,
         "summary": "吉林敖东董事长，管理层核心。通过敦化金诚实业间接控制吉林敖东，"
                    "穿透持股约5.73%，并直接持上市公司少量股份。",
         "sources": ["S002"],
         "fields": [{"label": "职务", "value": "董事长", "sources": ["S002"]},
                    {"label": "间接持股", "value": "约5.73%（经金诚实业20.96%×27.35%）", "sources": ["S002"]}]},
        {"id": "co-liaoning-chengda", "name": "辽宁成大股份有限公司", "short_name": "辽宁成大",
         "type": "institution", "status": "current", "cluster": "capital", "importance": 3,
         "summary": "广发三剑客之一(600739.SH)，持广发证券12.4%。同为影子股，自身市值145亿 < 持广发179亿，"
                    "折价率124%，是折价最深的一家。",
         "sources": ["S004", "S003"],
         "fields": [{"label": "持广发", "value": "12.4%", "sources": ["S004"]},
                    {"label": "折价率", "value": "持广发179亿/自身145亿=124%", "sources": ["S003"]}]},
        {"id": "co-zs-utility", "name": "中山公用事业集团股份有限公司", "short_name": "中山公用",
         "type": "institution", "status": "current", "cluster": "capital", "importance": 3,
         "summary": "广发三剑客之一(000685.SZ)，持广发证券8.78%。主业为水务/环保较重，"
                    "自身市值148亿 > 持广发127亿，折价率86%，是三剑客中影子属性最弱的一家。",
         "sources": ["S004", "S003"],
         "fields": [{"label": "持广发", "value": "8.78%", "sources": ["S004"]},
                    {"label": "折价率", "value": "持广发127亿/自身148亿=86%", "sources": ["S003"]}]},
        {"id": "co-guangfa-xinde", "name": "珠海广发信德敖东医药产业股权投资中心(有限合伙)", "short_name": "广发信德敖东医药基金",
         "type": "investor", "status": "current", "cluster": "capital", "importance": 2,
         "summary": "吉林敖东的医药产业基金平台，认缴2亿元。与广发乾和投资、贝克(珠海)私募共同设立，"
                    "医药投资仍与广发系深度绑定。",
         "sources": ["S006"],
         "fields": [{"label": "吉林敖东出资", "value": "认缴2亿元", "sources": ["S006"]},
                    {"label": "合作方", "value": "广发乾和投资 + 贝克(珠海)私募", "sources": ["S006"]}]},
    ],
    "relationships": [
        {"id": "rel-aodong-gf", "from": "co-aodong", "to": "co-gf-sec", "type": "investment",
         "label": "持股16.01%（第二大股东，权益法）", "percent": 16.01, "status": "current",
         "nature": "capital", "sources": ["S004"]},
        {"id": "rel-gf-aodong", "from": "co-gf-sec", "to": "co-aodong", "type": "ownership",
         "label": "反向持股3.6%（交叉持股）", "percent": 3.6, "status": "current",
         "nature": "capital", "sources": ["S002"]},
        {"id": "rel-jc-aodong", "from": "co-holding-jc", "to": "co-aodong", "type": "ownership",
         "label": "控股27.35%", "percent": 27.35, "status": "current", "nature": "capital", "sources": ["S002"]},
        {"id": "rel-lixiulin-jc", "from": "person-li-xiulin", "to": "co-holding-jc", "type": "ownership",
         "label": "间接持股（管理层）", "status": "current", "nature": "capital", "sources": ["S002"]},
        {"id": "rel-aodong-guangfa-xinde", "from": "co-aodong", "to": "co-guangfa-xinde", "type": "investment",
         "label": "认缴2亿元（医药基金）", "status": "current", "nature": "capital", "sources": ["S006"]},
        {"id": "rel-chengda-gf", "from": "co-liaoning-chengda", "to": "co-gf-sec", "type": "investment",
         "label": "持股12.4%（三剑客）", "percent": 12.4, "status": "current", "nature": "capital", "sources": ["S004"]},
        {"id": "rel-zs-gf", "from": "co-zs-utility", "to": "co-gf-sec", "type": "investment",
         "label": "持股8.78%（三剑客）", "percent": 8.78, "status": "current", "nature": "capital", "sources": ["S004"]},
    ],
    "sources": [
        {"id": "S001", "title": "吉林敖东 工商基本信息", "url": "#source-S001", "kind": "registry",
         "publisher": "同花顺·快查", "published_at": None, "observed_at": "2026-12-03",
         "locator": "orgid 01000623", "excerpt": "成立1993-03-20，吉林敦化，董事长李秀林，医药制造。"},
        {"id": "S002", "title": "吉林敖东 穿透股东/控制链", "url": "#source-S002", "kind": "registry",
         "publisher": "同花顺·快查", "published_at": None, "observed_at": "2026-12-03",
         "locator": "basic_get_penetrate_holder_info orgid 01000623",
         "excerpt": "敦化金诚实业27.35%、金源投资7.90%、广发证券3.6%反向持股；李秀林/郭淑芹/修刚管理层控股。"},
        {"id": "S003", "title": "行情/估值时间序列", "url": "#source-S003", "kind": "registry",
         "publisher": "本地行情库 market.duckdb（Tushare）", "published_at": None, "observed_at": "2026-12-03",
         "locator": "daily_bars/valuation_daily 000623/000776/600739/000685",
         "excerpt": "吉林敖东市值198亿PB0.61；广发1444亿PB1.02；三剑客折价率117%/124%/86%。"},
        {"id": "S004", "title": "广发证券 最新股东（三剑客）", "url": "#source-S004", "kind": "registry",
         "publisher": "同花顺·快查", "published_at": None, "observed_at": "2026-12-03",
         "locator": "basic_get_share_holder_newest orgid 01000776",
         "excerpt": "吉林敖东16.01%(12.53亿股)、辽宁成大12.4%、中山公用8.78%。"},
        {"id": "S005", "title": "会计口径：权益法核算", "url": "#source-S005", "kind": "analysis",
         "publisher": "本调查分析", "published_at": None, "observed_at": "2026-12-03",
         "locator": "长期股权投资权益法", "excerpt": "持广发16.01%按权益法计入投资收益，股价波动不影响损益。"},
        {"id": "S006", "title": "广发信德敖东医药基金 出资结构", "url": "#source-S006", "kind": "registry",
         "publisher": "同花顺·快查", "published_at": None, "observed_at": "2026-12-03",
         "locator": "basic_get_share_holder_newest T000667841",
         "excerpt": "吉林敖东认缴2亿 + 广发乾和 + 贝克(珠海)私募。"},
    ],
    "findings": [
        {"id": "finding-shadow-stock", "title": "核心：券商影子股的极端折价——持广发市值达自身116.6%",
         "text": "吉林敖东2026-11-20总市值仅198亿元，但其持有的广发证券16.01%（12.53亿股）对应市值约231亿元，"
                 "达自身市值的116.6%。即市场给吉林敖东的定价，相当于『按八五折买广发证券，再白送全部医药资产』。"
                 "这是A股经典的『券商影子股深度折价』：影子股因主业拖累、流动性、治理折价，长期跑输被持股券商本身。",
         "sources": ["S003", "S004"], "entity_ids": ["co-aodong", "co-gf-sec"]},
        {"id": "finding-profit-source", "title": "利润几乎全部来自广发权益法，医药主业贡献有限",
         "text": "吉林敖东PE长期在6.6~18之间剧烈波动，而非稳定——正说明利润由广发权益法投资收益主导（随广发净利波动），"
                 "医药主业利润占比低且不稳定。这与雅戈尔『利润靠宁波银行权益法』高度同构，是典型的『主业弱、投资强』结构。",
         "sources": ["S003", "S005"], "entity_ids": ["co-aodong", "co-gf-sec"]},
        {"id": "finding-three-swordsmen", "title": "广发三剑客：吉林敖东/辽宁成大/中山公用，折价率117%/124%/86%",
         "text": "广发证券三大影子股东：吉林敖东16.01%、辽宁成大12.4%、中山公用8.78%。"
                 "持广发市值/自身市值：吉林敖东117%、辽宁成大124%、中山公用86%。前两家『持股市值已超自身全部市值』，"
                 "中山公用因水务主业较重影子属性最弱。2025年广发涨+35.8%，三剑客仅+8~26%，涨幅被折价稀释。",
         "sources": ["S003", "S004"], "entity_ids": ["co-aodong", "co-gf-sec", "co-liaoning-chengda", "co-zs-utility"]},
        {"id": "finding-control", "title": "管理层集体控股，非单一实控人；与广发交叉持股",
         "text": "吉林敖东由敦化金诚实业(27.35%)控股，金诚实业由修刚、李秀林、郭淑芹等管理层自然人持股，"
                 "属『管理层集体控股』而非单一实控人。另有敦化金源投资(7.90%)为一致行动。"
                 "广发证券反向持吉林敖东3.6%，形成交叉持股，进一步绑定双方利益。",
         "sources": ["S002"], "entity_ids": ["co-aodong", "co-holding-jc", "person-li-xiulin", "co-gf-sec"]},
    ],
    "sections": [
        {"id": "section-core", "title": "核心：为什么说吉林敖东是『打折的广发证券』",
         "kicker": "影子股折价", "intro": "一句话：买吉林敖东≈八五折买广发+白送医药资产。",
         "blocks": [
             {"title": "持股市值已超自身市值", "text": "自身市值198亿，持广发16.01%值231亿（116.6%）。", "sources": ["S003"]},
             {"title": "利润靠广发权益法", "text": "PE 6.6~18剧烈波动，由广发净利主导，医药主业贡献有限。", "sources": ["S003"]},
         ]},
        {"id": "section-network", "title": "资本网络：三剑客与交叉持股",
         "kicker": "广发系", "intro": "吉林敖东不是孤例，是广发三大影子股之一。",
         "blocks": [
             {"title": "广发三剑客", "text": "吉林敖东16.01%、辽宁成大12.4%、中山公用8.78%，合计持广发37.19%。", "sources": ["S004"]},
             {"title": "交叉持股", "text": "广发反向持吉林敖东3.6%，利益深度绑定。", "sources": ["S002"]},
         ]},
    ],
    "questions": [
        {"id": "q-shadow", "question": "吉林敖东到底值多少钱？为什么PB只有0.61？",
         "answer": "它的价值锚是广发证券股权：持广发16.01%对应231亿，已超自身198亿市值。PB 0.61反映市场对『医药主业拖累+影子股折价』的定价，"
                   "也意味着下行有广发股权托底、上行受主业拖累。",
         "why_it_matters": "判断是价值洼地还是价值陷阱——关键看广发盈利可持续性与医药主业能否改善。",
         "sources": ["S003", "S004"]},
        {"id": "q-vs-youngor", "question": "吉林敖东和雅戈尔的『投资驱动』有何异同？",
         "answer": "同：都是主业弱、利润靠参股金融（雅戈尔靠宁波银行权益法，吉林敖东靠广发权益法）。"
                   "异：雅戈尔持股分散（银行+保险+券商+消费），且控股股东连续5年增持；吉林敖东高度集中于单一券商，"
                   "折价更深（持股市值>自身市值），且管理层集体控股、增持稀疏。吉林敖东是『更纯粹的券商影子股』。",
         "why_it_matters": "两者可作『投资驱动型公司』的对照样本，折价程度与持股集中度正相关。",
         "sources": ["S003", "S002"]},
    ],
    "timeline": [
        {"date": "1993-03-20", "title": "吉林敖东成立", "text": "在吉林敦化成立，后于深交所上市(000623)。", "sources": ["S001"], "entity_ids": ["co-aodong"]},
        {"date": "2021-11-11", "title": "控股股东敦化金诚实业增持至28.19%", "text": "2021年9-11月两次增持，控股比例升至28.19%。", "sources": ["S003"], "entity_ids": ["co-aodong", "co-holding-jc"]},
        {"date": "2025-12-31", "title": "2025年股价+13.1%，仍跑输广发+35.8%", "text": "影子股涨幅被折价稀释，是当年三剑客共性。", "sources": ["S003"], "entity_ids": ["co-aodong", "co-gf-sec"]},
        {"date": "2026-11-20", "title": "持广发市值达自身116.6%，折价极致", "text": "自身198亿 vs 持广发231亿，深度折价。", "sources": ["S003"], "entity_ids": ["co-aodong", "co-gf-sec"]},
    ],
    "metrics": [
        {"label": "总市值", "value": "约198亿元", "detail": "2026-11-20", "sources": ["S003"]},
        {"label": "持广发比例", "value": "16.01%", "detail": "12.53亿股，第二大股东", "sources": ["S004"]},
        {"label": "持广发市值", "value": "约231亿元", "detail": "=自身市值116.6%", "sources": ["S003"]},
        {"label": "PB", "value": "0.61", "detail": "长期破净", "sources": ["S003"]},
        {"label": "控股股东", "value": "敦化金诚实业27.35%", "detail": "管理层集体控股", "sources": ["S002"]},
        {"label": "广发反向持股", "value": "3.6%", "detail": "交叉持股", "sources": ["S002"]},
    ],
    "claims": [
        {"id": "c1", "text": "吉林敖东持有广发证券16.01%股权（12.53亿股），为第二大股东，按权益法核算。",
         "kind": "fact", "entity_ids": ["co-aodong", "co-gf-sec"], "source_ids": ["S004"], "locator": "广发最新股东",
         "published_at": None, "effective_at": None, "as_of": "2026-12-03", "accessed_at": "2026-12-03", "evidence": []},
        {"id": "c2", "text": "2026-11-20吉林敖东总市值198亿，所持广发16.01%对应市值231亿，达自身116.6%。",
         "kind": "analysis", "entity_ids": ["co-aodong", "co-gf-sec"], "source_ids": ["S003"], "locator": "市值计算",
         "published_at": None, "effective_at": None, "as_of": "2026-12-03", "accessed_at": "2026-12-03", "evidence": []},
    ],
    "evidence_manifest": [],
}

json.dump(d, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("written", OUT)
print("entities", len(d["entities"]), "rels", len(d["relationships"]),
      "findings", len(d["findings"]), "sources", len(d["sources"]))
