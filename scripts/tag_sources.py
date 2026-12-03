#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tag_sources.py — 给 7 份 dossier 批量打来源类型标注 + 清理猜测措辞。

来源类型五类（写进 source 的 src_type 字段）：
  官方登记   工商穿透/企查查/交易所股东名册
  交易所公告/年报 巨潮/公告PDF/公司公告
  数据库实测 NAS market.duckdb / 本地行情库 / 接口计算
  权威媒体   东方财富/新浪财经/财联社/证券时报/21世纪/财新/解放日报
  普通媒体   网易/搜狐/雪球/知乎/自媒体/其他网络来源
同时清理 findings/questions/sections/timeline/metrics 里的猜测类措辞。
"""
import json, re, io, sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = Path(__file__).resolve().parent.parent  # 仓库根
CASES = {
    "雅戈尔":   (str(BASE / "companies/600177/dossier.json"), "600177.SH"),
    "吉林敖东": (str(BASE / "companies/000623/dossier.json"), "000623.SZ"),
    "紫金矿业": (str(BASE / "companies/601899/dossier.json"), "601899.SH"),
    "中远海控": (str(BASE / "companies/601919/dossier.json"), "601919.SH"),
    "陕西煤业": (str(BASE / "companies/601225/dossier.json"), "601225.SH"),
    "唐山港":   (str(BASE / "companies/601000/dossier.json"), "601000.SH"),
    "中国平安": (str(BASE / "companies/601318/dossier.json"), "601318.SH"),
}

AUTH_MEDIA = ("东方财富", "新浪财经", "财联社", "证券时报", "21世纪", "财新", "解放日报", "中国新闻网", "人民日报", "上证报", "中金", "君合", "紫金矿业官网", "官网", "公告", "年报", "巨潮", "每日经济新闻", "界面", "新华")
NORMAL_MEDIA = ("网易", "搜狐", "雪球", "知乎", "腾讯", "百度", "虎嗅", "钛媒体", "格隆汇", "同花顺·快查")

def classify(s: dict) -> str:
    blob = (s.get("publisher") or "") + " " + (s.get("title") or "") + " " + (s.get("locator") or "") + " " + (s.get("excerpt") or "")
    kind = s.get("kind") or ""
    url = s.get("url") or ""
    if any(k in blob for k in ("快查", "企查查", "QCC", "穿透股东", "top10", "工商")) or kind == "registry" and "market.duckdb" not in blob:
        # registry 可能是工商也可能是行情库，再分
        if any(k in blob for k in ("market.duckdb", "Tushare", "daily_bars", "valuation", "corr", "finance_income", "本地", "NAS", "moomoo", "tdx")):
            return "数据库实测"
        return "官方登记"
    if any(k in blob for k in ("market.duckdb", "Tushare", "daily_bars", "valuation_daily", "corr", "finance_income", "本地行情", "NAS", "moomoo", "tdx", "OpenAPI")):
        return "数据库实测"
    if any(k in blob for k in ("巨潮", "公告", "年报", "招股书", "募集说明书")) or url.endswith(".PDF"):
        return "交易所公告/年报"
    if any(k in blob for k in AUTH_MEDIA):
        return "权威媒体"
    if any(k in blob for k in NORMAL_MEDIA):
        return "普通媒体"
    if kind == "analysis":
        return "数据库实测"
    if kind == "official":
        return "官方登记"
    return "普通媒体"

# 猜测措辞修正表（精确替换）
FIXES = [
    ("市场把它当\"低估值高股息的服装+地产股\"", "其估值特征为低PE高股息（PE5-8、PB<1，2019-2023区间）"),
    ("市场把它当“低估值高股息的服装+地产股”", "其估值特征为低PE高股息（PE5-8、PB<1，2019-2023区间）"),
    ("以宁波银行为压舱石、中信/格力为高股息", "以宁波银行为最大权益法持仓、中信/格力为高股息持仓"),
    ("逆周期抄底卡莫阿", "低价区间收购卡莫阿（2015年铜价低谷）"),
    ("抄底卡莫阿", "低价区间收购卡莫阿"),
    ("投资者把它当影子股", "其股价与广发证券高度相关（ corr=0.83）"),
    ("最适合抄底", "价格处于低位区间"),
    ("是机会还是还有下跌空间", ""),
]

for name, (path, code) in CASES.items():
    p = Path(path)
    if not p.exists():
        print(f"[{name}] 跳过(不存在): {path}")
        continue
    d = json.load(open(p, encoding="utf-8"))
    n_typed = 0
    for s in d.get("sources", []):
        if not s.get("src_type"):
            s["src_type"] = classify(s)
            n_typed += 1
    # 清理猜测措辞（scrub2 递归替换）
    n_fix = 0
    def scrub2(o):
        nonlocal_ = None
        return o
    def _scrub(o, counter):
        if isinstance(o, dict):
            return {k: _scrub(v, counter) for k, v in o.items()}
        if isinstance(o, list):
            return [_scrub(v, counter) for v in o]
        if isinstance(o, str):
            for old, new in FIXES:
                if old and old in o:
                    o = o.replace(old, new)
                    counter["n"] += 1
            return o
        return o
    counter = {"n": 0}
    for coll in ("findings", "questions", "sections", "timeline", "metrics", "meta", "claims"):
        if coll in d: d[coll] = _scrub(d[coll], counter)
    n_fix = counter["n"]

    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"[{name}] src_type 新标注 {n_typed}/{len(d.get('sources',[]))}，措辞修正 {n_fix} 处")

print("\nDONE")
