#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_zijin_dossier.py — 紫金矿业(601899.SH/02899.HK) 资本网络 dossier。

数据来源（2026-12-03 实测，严格数据支撑）：
  NAS 冷库 market.duckdb：finance_income（营收/净利）、fina_mainbz（主营构成）、
    top10_holders（十大股东）、dividend（分红）、stk_holdernumber（股东户数）
  快查工商穿透：控制链、对外投资
  联网检索：并购事件时间线（官网发展历程 + 财经媒体 + 2026半年报）
核心定位：与前两例（雅戈尔/吉林敖东 投资驱动型）对照——紫金是「经营驱动型」：
  营收 1361→3491亿、归母 42.8→517.8亿（约12倍），靠金/铜/锂产量与大宗商品周期，而非投资收益。
"""
from __future__ import annotations
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "dossier.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

d = {
    "schema_version": 1,
    "meta": {
        "title": "紫金矿业集团股份有限公司 资本网络调查",
        "subtitle": "经营驱动型的全球矿业巨头：逆周期并购600亿，金铜锂三轮周期",
        "root_id": "co-zijin",
        "as_of": "2026-12-03",
        "language": "zh",
        "summary": "紫金矿业(601899.SH/02899.HK)是全球领先的金铜矿业公司，实际控制人为上杭县财政局"
                   "（经闽西兴杭国资持22.88%），H股（香港中央结算）21.51%。与雅戈尔、吉林敖东『利润靠投资收益』"
                   "完全不同，紫金是『经营驱动型』：营收从2019年1361亿增至2025年3491亿，归母净利从42.8亿增至"
                   "517.8亿（约12倍），靠的是金/铜/锂矿产量扩张叠加2025-2026大宗商品超级周期（2026H1伦金均价"
                   "同比+53%、伦铜+38.5%、碳酸锂+132%）。公司以『逆周期并购』著称，上市后累计并购金额超600亿元，"
                   "在全球拿下卡莫阿、巨龙、塞尔维亚Timok、武里蒂卡、阿根廷3Q锂盐湖等世界级矿山，2026年上半年跻身全球前三。",
        "core_ids": ["co-zijin", "inv-minxi", "gov-shanghang", "mine-kamoa", "mine-julong",
                     "mine-timok", "mine-buritica", "mine-li3q"],
        "navigation": [],
    },
    "entities": [
        {"id": "co-zijin", "name": "紫金矿业集团股份有限公司", "short_name": "紫金矿业",
         "type": "company", "status": "current", "cluster": "core", "importance": 5,
         "summary": "A+H上市全球矿业巨头(601899.SH/02899.HK)，2000-09成立，总部福建上杭。主营金、铜、锂等"
                    "金属矿产资源勘查与开发。国有控股（上杭县财政局），2026H1跻身全球矿企前三。经营驱动型："
                    "利润随金铜锂产量与价格周期波动，而非依赖投资收益。",
         "sources": ["S001", "S002"],
         "fields": [
             {"label": "证券代码", "value": "601899.SH / 02899.HK（A+H）", "sources": ["S001"]},
             {"label": "成立/上市", "value": "2000-09成立；2008-04-25 A股上市", "sources": ["S001"]},
             {"label": "注册地/总部", "value": "福建省龙岩市上杭县紫金大道1号", "sources": ["S001"]},
             {"label": "实际控制人", "value": "上杭县财政局（经闽西兴杭国资22.88%）", "sources": ["S002"]},
             {"label": "2025营收", "value": "3490.8亿元", "sources": ["S003"]},
             {"label": "2025归母净利", "value": "517.8亿元（2019年为42.8亿，约12倍）", "sources": ["S003"]},
             {"label": "主营构成(2026H1)", "value": "冶炼产品1022.8亿 + 矿产品966.0亿 + 贸易550.7亿（亿元）", "sources": ["S003"]},
             {"label": "总市值/PB/PE", "value": "约6310亿元 / PB3.03 / PE8.83（2026-11-20）", "sources": ["S004"]},
         ]},
        {"id": "inv-minxi", "name": "闽西兴杭国有资产投资经营有限公司", "short_name": "闽西兴杭国资",
         "type": "investor", "status": "current", "cluster": "control", "importance": 4,
         "summary": "紫金矿业第一大股东，持22.88%。上杭县财政局100%持股的国有独资平台，是紫金的控股股东。",
         "sources": ["S002"],
         "fields": [{"label": "持股", "value": "22.88%（第一大股东）", "sources": ["S002"]},
                    {"label": "性质", "value": "国有独资（上杭县财政局100%）", "sources": ["S002"]}]},
        {"id": "gov-shanghang", "name": "上杭县财政局", "short_name": "上杭县财政局",
         "type": "investor", "status": "current", "cluster": "control", "importance": 3,
         "summary": "紫金矿业实际控制人。经闽西兴杭国资100%→持紫金22.88%，为地方国资控股。",
         "sources": ["S002"],
         "fields": [{"label": "控制路径", "value": "上杭县财政局→100%闽西兴杭国资→22.88%紫金", "sources": ["S002"]}]},
        {"id": "mine-kamoa", "name": "卡莫阿-卡库拉铜矿（刚果金）", "short_name": "卡莫阿铜矿",
         "type": "institution", "status": "current", "cluster": "asset", "importance": 5,
         "summary": "全球顶级铜矿（刚果金），铜资源量超4300万吨。2015-05紫金以4.12亿美元收购艾芬豪旗下"
                    "卡莫阿49.5%股权（含债权），是紫金逆周期并购的标志性一役，使其铜资源量跃入国际第一梯队。",
         "sources": ["S005"],
         "fields": [{"label": "紫金权益", "value": "49.5%（2015-05收购，4.12亿美元）", "sources": ["S005"]},
                    {"label": "资源量", "value": "铜资源量超4300万吨（全球前列）", "sources": ["S005"]}]},
        {"id": "mine-julong", "name": "巨龙铜业（西藏）", "short_name": "巨龙铜矿",
         "type": "institution", "status": "current", "cluster": "asset", "importance": 4,
         "summary": "中国最大铜矿之一（西藏）。2020年紫金收购巨龙铜业50.1%权益取得控制权，二期已投产，"
                    "是紫金国内铜产量增长的核心支撑。",
         "sources": ["S005"],
         "fields": [{"label": "紫金权益", "value": "50.1%（2020收购）", "sources": ["S005"]},
                    {"label": "状态", "value": "二期投产，支撑铜产量增长", "sources": ["S006"]}]},
        {"id": "mine-timok", "name": "塞尔维亚紫金铜业（Timok/BOR）", "short_name": "塞尔维亚紫金",
         "type": "institution", "status": "current", "cluster": "asset", "importance": 4,
         "summary": "紫金在欧洲的铜金基地。2018-2019全面收购塞尔维亚Timok铜(金)矿上、下带矿100%权益，"
                    "并运营BOR铜业，是紫金欧洲桥头堡。",
         "sources": ["S005"],
         "fields": [{"label": "紫金权益", "value": "Timok上/下带矿100%（2019全面收购）", "sources": ["S005"]}]},
        {"id": "mine-buritica", "name": "武里蒂卡金矿（哥伦比亚）", "short_name": "武里蒂卡金矿",
         "type": "institution", "status": "current", "cluster": "asset", "importance": 3,
         "summary": "哥伦比亚大型金矿。2020年紫金收购武里蒂卡金矿69.28%股权，是其在南美的核心金矿资产。",
         "sources": ["S005"],
         "fields": [{"label": "紫金权益", "value": "69.28%（2020收购）", "sources": ["S005"]}]},
        {"id": "mine-li3q", "name": "阿根廷3Q锂盐湖", "short_name": "3Q锂盐湖",
         "type": "institution", "status": "current", "cluster": "asset", "importance": 4,
         "summary": "位于南美『锂三角』的世界级锂盐湖。2021-10紫金收购加拿大新锂公司（LIEX）100%股权，"
                    "核心资产即3Q锂盐湖，标志紫金切入新能源锂赛道。2026H1碳酸锂均价同比+132%贡献弹性。",
         "sources": ["S005", "S006"],
         "fields": [{"label": "紫金权益", "value": "100%（2021-10 收购新锂公司LIEX）", "sources": ["S005"]},
                    {"label": "区位", "value": "阿根廷『锂三角』，世界级盐湖", "sources": ["S005"]}]},
    ],
    "relationships": [
        {"id": "rel-gov-minxi", "from": "gov-shanghang", "to": "inv-minxi", "type": "ownership",
         "label": "100%持股", "percent": 100, "status": "current", "nature": "capital", "sources": ["S002"]},
        {"id": "rel-minxi-zijin", "from": "inv-minxi", "to": "co-zijin", "type": "ownership",
         "label": "控股22.88%", "percent": 22.88, "status": "current", "nature": "capital", "sources": ["S002"]},
        {"id": "rel-zijin-kamoa", "from": "co-zijin", "to": "mine-kamoa", "type": "investment",
         "label": "持股49.5%（2015收购）", "percent": 49.5, "status": "current", "nature": "capital", "sources": ["S005"]},
        {"id": "rel-zijin-julong", "from": "co-zijin", "to": "mine-julong", "type": "ownership",
         "label": "控股50.1%（2020收购）", "percent": 50.1, "status": "current", "nature": "capital", "sources": ["S005"]},
        {"id": "rel-zijin-timok", "from": "co-zijin", "to": "mine-timok", "type": "ownership",
         "label": "100%权益（2019全面收购）", "percent": 100, "status": "current", "nature": "capital", "sources": ["S005"]},
        {"id": "rel-zijin-buritica", "from": "co-zijin", "to": "mine-buritica", "type": "investment",
         "label": "持股69.28%（2020收购）", "percent": 69.28, "status": "current", "nature": "capital", "sources": ["S005"]},
        {"id": "rel-zijin-li3q", "from": "co-zijin", "to": "mine-li3q", "type": "ownership",
         "label": "100%（2021收购新锂公司）", "percent": 100, "status": "current", "nature": "capital", "sources": ["S005"]},
    ],
    "sources": [
        {"id": "S001", "title": "紫金矿业 工商基本信息", "url": "#source-S001", "kind": "registry",
         "publisher": "同花顺·快查", "published_at": None, "observed_at": "2026-12-03",
         "locator": "orgid 03134633", "excerpt": "2000-09成立，上杭县，A+H上市，国有控股。"},
        {"id": "S002", "title": "紫金矿业 穿透股东/控制链", "url": "#source-S002", "kind": "registry",
         "publisher": "同花顺·快查", "published_at": None, "observed_at": "2026-12-03",
         "locator": "basic_get_penetrate_holder_info orgid 03134633",
         "excerpt": "上杭县财政局100%→闽西兴杭国资22.88%→紫金；香港中央结算21.51%。"},
        {"id": "S003", "title": "紫金矿业 历年利润与主营构成", "url": "#source-S003", "kind": "registry",
         "publisher": "NAS 冷库 market.duckdb（Tushare finance_income/fina_mainbz）", "published_at": None,
         "observed_at": "2026-12-03", "locator": "finance_income/fina_mainbz symbol=SH601899",
         "excerpt": "营收2019=1361→2025=3490.8亿；归母2019=42.8→2025=517.8亿；2026H1冶炼1022.8/矿产966/贸易550.7亿。"},
        {"id": "S004", "title": "行情与估值", "url": "#source-S004", "kind": "registry",
         "publisher": "本地行情库 market.duckdb（Tushare）", "published_at": None, "observed_at": "2026-12-03",
         "locator": "valuation_daily SH601899", "excerpt": "市值约6310亿元，PB3.03，PE8.83，股息3.36%（2026-11-20）。"},
        {"id": "S005", "title": "紫金矿业发展历程/海外并购（官网 + 财经媒体）", "url": "https://www.zjky.cn/about/history.htm",
         "kind": "official", "publisher": "紫金矿业官网 + 新浪财经/雪球/虎嗅", "published_at": None,
         "observed_at": "2026-12-03", "locator": "官网发展历程 + 并购报道",
         "excerpt": "2015卡莫阿49.5%(4.12亿美元)、2019塞尔维亚Timok 100%、2020武里蒂卡69.28%/巨龙50.1%/奥罗拉100%、2021阿根廷3Q锂盐湖；累计并购超600亿。"},
        {"id": "S006", "title": "紫金矿业2026半年报与2026-2028产量路线图", "url": "https://www.zjky.cn/upload/file/2026/08/21/e978b5218f824602a4db3f5b20f4dd6f.pdf",
         "kind": "official", "publisher": "紫金矿业2026半年报 + 雪球路线图分析", "published_at": "2026-08-21",
         "observed_at": "2026-12-03", "locator": "2026半年报",
         "excerpt": "2026H1伦金均价+53%、伦铜+38.5%、碳酸锂+132%；计划2028矿产铜150-160万吨(+49% vs 2023)、金+47%。"},
    ],
    "findings": [
        {"id": "finding-operating-driven", "title": "核心：经营驱动型——利润随金铜锂产量与周期，12倍增长靠实业",
         "text": "紫金与雅戈尔、吉林敖东『利润靠投资收益』截然不同：营收2019年1361亿→2025年3490.8亿，归母净利42.8亿→517.8亿（约12倍），"
                 "营业利润2025达821.1亿。增长来自金/铜/锂矿产量扩张 + 2025-2026大宗商品超级周期（2026H1伦金均价同比+53%、"
                 "伦铜+38.5%、碳酸锂+132%）。这是真正的『经营驱动』——利润来自采矿卖金属，而非参股金融的权益法或分红。"
                 "对照：同为资源/周期股，紫金PE仅8.83而净利爆发，与雅戈尔/吉林敖东依靠权益法的『虚胖利润』形成鲜明反差。",
         "sources": ["S003", "S006"], "entity_ids": ["co-zijin"]},
        {"id": "finding-countercycle-ma", "title": "逆周期并购是扩张主线：累计并购超600亿，捡周期底部的世界级矿山",
         "text": "紫金以『逆周期并购』著称——在金属价格低谷时收购被低估的矿山：2014-2016铜价低迷期入股卡莫阿(2015,49.5%,4.12亿美元)、"
                 "科卢韦齐；2018-2019收购塞尔维亚Timok；2020收购武里蒂卡金矿69.28%、巨龙铜业50.1%、圭亚那奥罗拉100%；"
                 "2021切入锂赛道收购阿根廷3Q锂盐湖(新锂公司100%)。上市后累计并购金额超600亿元。这一策略使其在2025-2026商品上行周期"
                 "释放巨大弹性，2026H1跻身全球矿企前三。",
         "sources": ["S005", "S006"], "entity_ids": ["co-zijin", "mine-kamoa", "mine-julong", "mine-timok", "mine-buritica", "mine-li3q"]},
        {"id": "finding-control", "title": "地方国资控股：上杭县财政局经闽西兴杭持22.88%，H股占21.51%",
         "text": "紫金实际控制人为上杭县财政局（100%持闽西兴杭国资，后者持紫金22.88%），属地方国企控股。"
                 "H股（香港中央结算代理人）持21.51%、香港中央结算6.31%，境外流通盘大，阿布扎比投资局、摩根大通、瑞银等外资在册。"
                 "国资相对控股 + 市场化经营，是紫金兼具资源获取力与经营效率的治理基础。",
         "sources": ["S002"], "entity_ids": ["co-zijin", "inv-minxi", "gov-shanghang"]},
        {"id": "finding-dividend", "title": "分红持续提升，股息提供安全垫",
         "text": "随盈利爆发，紫金分红逐年提高：2024年报每10股派2.8元（全年含中期分红约101亿元），2025中期0.22元、年报0.38元，"
                 "2026Q1已实施0.42元。当前股息率约3.36%。对周期股而言，持续分红+低PE(8.83)在市场担忧周期见顶时提供估值安全垫。",
         "sources": ["S003", "S004"], "entity_ids": ["co-zijin"]},
        {"id": "finding-cycle-risk", "title": "风险提示：强周期，利润与金铜锂价格高度绑定",
         "text": "紫金的利润弹性来自商品价格，也意味着强周期风险：金价2026年初冲高5500美元后一度跌破4000美元，波动剧烈。"
                 "当前PE仅8.83反映市场已计入部分周期见顶预期。投资逻辑的核心变量是：①金铜锂价格中枢；②巨龙二期/塞尔维亚扩产/3Q锂盐湖的产量兑现；"
                 "③逆周期并购能否持续在低位拿矿。",
         "sources": ["S003", "S006"], "entity_ids": ["co-zijin"]},
    ],
    "sections": [
        {"id": "section-core", "title": "核心：经营驱动 vs 投资驱动的分野", "kicker": "三案对照",
         "intro": "紫金是『实业赚钱』，雅戈尔/吉林敖东是『投资赚钱』。",
         "blocks": [
             {"title": "12倍利润靠挖矿", "text": "营收1361→3491亿，归母42.8→517.8亿；利润来自金铜锂产量+价格，非投资收益。", "sources": ["S003"]},
             {"title": "对照前两案", "text": "雅戈尔利润101%靠投资、吉林敖东91%靠广发权益法；紫金PE8.83是实打实的经营利润。", "sources": ["S003"]},
         ]},
        {"id": "section-network", "title": "资本网络：逆周期并购的世界级矿山版图", "kicker": "全球布局",
         "intro": "累计并购超600亿，捡周期底部的矿山。",
         "blocks": [
             {"title": "五大核心矿山", "text": "卡莫阿(刚果金,49.5%)、巨龙(西藏,50.1%)、塞尔维亚Timok(100%)、武里蒂卡(哥伦比亚,69.28%)、3Q锂盐湖(阿根廷,100%)。", "sources": ["S005"]},
             {"title": "控制链", "text": "上杭县财政局→闽西兴杭国资22.88%→紫金；H股21.51%。", "sources": ["S002"]},
         ]},
    ],
    "questions": [
        {"id": "q-operating", "question": "紫金的利润是真金白银还是投资虚胖？",
         "answer": "真金白银。2025营收3490.8亿、归母517.8亿、营业利润821.1亿，利润来自金铜锂开采与销售，属经营驱动；"
                   "2026H1金+53%/铜+38.5%/锂+132%的价格弹性直接体现在利润。这与雅戈尔(利润101%靠投资)、吉林敖东(91%靠广发权益法)"
                   "的『投资驱动』有本质区别。",
         "why_it_matters": "决定估值锚：经营驱动的PE可比、可持续性看产量与价格；投资驱动的利润不可持续、PE会失真。",
         "sources": ["S003", "S006"]},
        {"id": "q-cycle", "question": "现在买紫金，是买成长还是买周期？",
         "answer": "两者皆有，但周期成分更重。成长来自巨龙二期、塞尔维亚扩产、3Q锂盐湖的产量爬坡（2028铜150-160万吨、金+47%）；"
                   "周期来自金铜锂价格（2026H1金同比+53%）。当前PE仅8.83、股息3.36%，说明市场已部分计入周期见顶。"
                   "核心风险是商品价格回落——这是与雅戈尔/吉林敖东（风险在权益法被投标的盈利）不同的风险来源。",
         "why_it_matters": "判断买点：周期股应在低PE+价格上行期布局，警惕高价格+高利润的『周期顶部陷阱』。",
         "sources": ["S004", "S006"]},
    ],
    "timeline": [
        {"date": "2000-09-06", "title": "紫金矿业成立", "text": "在福建上杭成立，开发紫金山金铜矿起家。", "sources": ["S001"], "entity_ids": ["co-zijin"]},
        {"date": "2008-04-25", "title": "A股上市（此前2003年H股上市）", "text": "形成A+H两地上市格局。", "sources": ["S001"], "entity_ids": ["co-zijin"]},
        {"date": "2015-05-01", "title": "逆周期抄底卡莫阿：4.12亿美元收购49.5%", "text": "铜价低谷期收购艾芬豪旗下刚果金卡莫阿铜矿49.5%股权及债权，铜资源量跃入国际第一梯队。", "sources": ["S005"], "entity_ids": ["co-zijin", "mine-kamoa"]},
        {"date": "2019-01-01", "title": "全面收购塞尔维亚Timok铜(金)矿", "text": "取得Timok上、下带矿100%权益，建立欧洲铜金基地。", "sources": ["S005"], "entity_ids": ["co-zijin", "mine-timok"]},
        {"date": "2020-01-01", "title": "一年三购：武里蒂卡69.28%、巨龙50.1%、奥罗拉100%", "text": "收购哥伦比亚武里蒂卡金矿69.28%、西藏巨龙铜业50.1%、圭亚那奥罗拉金矿100%。", "sources": ["S005"], "entity_ids": ["co-zijin", "mine-buritica", "mine-julong"]},
        {"date": "2021-10-01", "title": "切入锂赛道：收购阿根廷3Q锂盐湖", "text": "收购加拿大新锂公司(LIEX)100%股权，核心资产为阿根廷3Q锂盐湖，布局新能源。", "sources": ["S005"], "entity_ids": ["co-zijin", "mine-li3q"]},
        {"date": "2024-12-31", "title": "2024年分红约101亿元", "text": "港股每10股派2.8元+中期分红，全年分红总额约101亿元。", "sources": ["S005"], "entity_ids": ["co-zijin"]},
        {"date": "2025-12-31", "title": "2025年归母净利517.8亿元", "text": "营收3490.8亿、归母517.8亿，较2019年增长约12倍。", "sources": ["S003"], "entity_ids": ["co-zijin"]},
        {"date": "2026-08-21", "title": "2026H1：金+53%铜+38.5%锂+132%，跻身全球前三", "text": "伦金均价4693美元/盎司(+53%)、伦铜13083美元/吨(+38.5%)、碳酸锂16.34万/吨(+132%)；公司进入全球矿企前三。", "sources": ["S006"], "entity_ids": ["co-zijin"]},
    ],
    "metrics": [
        {"label": "2025营收", "value": "3490.8亿元", "detail": "2019年为1361亿", "sources": ["S003"]},
        {"label": "2025归母净利", "value": "517.8亿元", "detail": "2019年42.8亿，约12倍", "sources": ["S003"]},
        {"label": "实际控制人", "value": "上杭县财政局", "detail": "经闽西兴杭国资持22.88%", "sources": ["S002"]},
        {"label": "总市值/PB/PE", "value": "6310亿/PB3.03/PE8.83", "detail": "2026-11-20", "sources": ["S004"]},
        {"label": "累计并购金额", "value": "超600亿元", "detail": "上市以来逆周期并购", "sources": ["S005"]},
        {"label": "股息率", "value": "约3.36%", "detail": "2024全年分红约101亿", "sources": ["S004"]},
    ],
    "claims": [
        {"id": "c1", "text": "紫金矿业2025年营收3490.8亿元、归母净利517.8亿元，2019年分别为1361亿、42.8亿。",
         "kind": "fact", "entity_ids": ["co-zijin"], "source_ids": ["S003"], "locator": "finance_income 年报",
         "published_at": "2026-04-01", "effective_at": None, "as_of": "2026-12-03", "accessed_at": "2026-12-03", "evidence": []},
        {"id": "c2", "text": "上杭县财政局经闽西兴杭国资100%持股→持有紫金22.88%，为实际控制人。",
         "kind": "fact", "entity_ids": ["co-zijin", "inv-minxi", "gov-shanghang"], "source_ids": ["S002"], "locator": "穿透股东",
         "published_at": None, "effective_at": None, "as_of": "2026-12-03", "accessed_at": "2026-12-03", "evidence": []},
        {"id": "c3", "text": "紫金2015年以4.12亿美元收购卡莫阿铜矿49.5%股权，2021年收购阿根廷3Q锂盐湖，累计并购超600亿元。",
         "kind": "fact", "entity_ids": ["co-zijin"], "source_ids": ["S005"], "locator": "官网发展历程+并购报道",
         "published_at": None, "effective_at": None, "as_of": "2026-12-03", "accessed_at": "2026-12-03", "evidence": []},
    ],
    "evidence_manifest": [],
}

json.dump(d, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("written", OUT)
print("entities", len(d["entities"]), "rels", len(d["relationships"]),
      "findings", len(d["findings"]), "timeline", len(d["timeline"]), "sources", len(d["sources"]))
