#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""network_from_market.py — 从行情库（market.duckdb）反查持股网络 + 绩效。

用途：给 capital-network-investigation skill 一个「结构化优先」的数据源适配器——
不靠网页转述，直接从本地行情库的股东增减持流水 + 日线，还原一家公司的资本网络。

数据来源（表）：
  stk_holdertrade  股东增减持（ann_date, holder_name, in_de, change_ratio, after_ratio…）
  stock_basic      代码→名称
  daily_bars       日线（raw_close 原始价算绩效）
  pledge_stat      股权质押（按报告期）
  share_float      限售解禁

能力边界：
  - 只有「变动过的持股」（增减持公告），没有某时点完整前十大快照；
    静默持股（从未达披露线或未变动）会漏。需要完整前十大请用 NAS 冷库 top10_holders。
  - 方向双向：OUT=本司投了谁；IN=谁持有/增持了本司。

用法：
  py -3 network_from_market.py --db <market.duckdb> --code 600177.SH
  py -3 network_from_market.py --db <market.duckdb> --code 600177 --json out.json
  py -3 network_from_market.py --db <market.duckdb> --holder 雅戈尔   # 按股东名反查其全部持仓标的

库函数：
  from network_from_market import load_network, holder_positions
  net = load_network(con, "600177.SH")          # {"code","name","outbound":[...],"inbound":[...]}
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import duckdb

# 视为「本体系」的股东名关键字（公司 + 实控人个人），用于归并对外持股、过滤入向
SYSTEM_HINTS = ("雅戈尔", "李如成", "李寒穷")


def _sym(code: str) -> str:
    """'600177.SH' / '600177' / 'SH600177' → 'SH600177'（库内 symbol 格式）。"""
    code = code.strip().upper()
    m = re.match(r"^(\d{6})\.(SH|SZ|BJ)$", code)
    if m:
        return f"{m.group(2)}{m.group(1)}"
    m = re.match(r"^(SH|SZ|BJ)(\d{6})$", code)
    if m:
        return code
    m = re.match(r"^(\d{6})$", code)
    if m:
        d = m.group(1)
        pre = "SH" if d[0] in "5689" else ("BJ" if d[0] in "48" else "SZ")
        return f"{pre}{d}"
    raise ValueError(f"无法识别的代码: {code}")


def _name(con, sym: str) -> str:
    r = con.execute("SELECT name FROM stock_basic WHERE symbol=?", [sym]).fetchone()
    return r[0] if r else sym


def _perf(con, sym: str) -> dict:
    """用 raw_close 算 2025 自然年涨跌 + 最新价/日期。"""
    row = con.execute(
        """SELECT
             arg_max(raw_close, date) FILTER (WHERE date<=DATE '2024-12-31') AS p0,
             arg_max(raw_close, date) FILTER (WHERE date<=DATE '2025-12-31') AS p1,
             arg_max(raw_close, date) AS lastc,
             max(date) AS lastd
           FROM daily_bars WHERE symbol=?""", [sym]).fetchone()
    if not row or row[0] is None or row[1] is None:
        return {}
    p0, p1, lastc, lastd = row
    return {
        "price_2024_close": round(p0, 2),
        "price_2025_close": round(p1, 2),
        "chg_2025_pct": round((p1 / p0 - 1) * 100, 1),
        "last_close": round(lastc, 2) if lastc else None,
        "last_date": str(lastd) if lastd else None,
    }


def _pledge(con, sym: str) -> dict:
    r = con.execute(
        """SELECT end_date, pledge_ratio FROM pledge_stat
           WHERE symbol=? ORDER BY end_date DESC LIMIT 1""", [sym]).fetchone()
    return {"pledge_ratio_pct": r[1], "as_of": str(r[0])} if r else {}


def load_network(con, code: str, hints: tuple[str, ...] = SYSTEM_HINTS) -> dict:
    """反查一家公司的持股网络（OUT 出向 + IN 入向）与绩效。

    出向（outbound）：本司/本体系作为 holder_name 去持有别家，按标的聚合。
    入向（inbound） ：别家作为 holder_name 持有本司。
    """
    sym = _sym(code)
    name = _name(con, sym)

    # 出向：holder_name 含体系关键字，且标的不同于本司
    hint_like = " OR ".join(["holder_name LIKE ?"] * len(hints))
    hint_params = [f"%{h}%" for h in hints]
    out_rows = con.execute(
        f"""SELECT symbol, holder_name, in_de, change_ratio, after_ratio, ann_date
            FROM stk_holdertrade
            WHERE ({hint_like}) AND symbol<>?
            ORDER BY symbol, ann_date DESC""",
        hint_params + [sym]).fetchall()

    # 按标的聚合：最新状态 + 峰值 + 首末次 + 次数
    # out_rows 已按 symbol, ann_date DESC 排序 → 每个标的首条即最新
    by_target: dict[str, dict] = {}
    for tgt, holder, inde, chg, after, ann in out_rows:
        d = by_target.get(tgt)
        if d is None:
            d = by_target[tgt] = {
                "symbol": tgt, "name": _name(con, tgt),
                "holders": set(), "peak_ratio": 0.0,
                "first_seen": str(ann), "last_seen": str(ann),
                "last_dir": inde, "last_after_ratio": after, "events": 0,
            }
        d["holders"].add(holder)
        if after is not None:
            d["peak_ratio"] = max(d["peak_ratio"], float(after))
        d["first_seen"] = min(d["first_seen"], str(ann))
        d["last_seen"] = max(d["last_seen"], str(ann))
        d["events"] += 1
    outbound = []
    for d in by_target.values():
        d["holders"] = sorted(d["holders"])
        d["peak_ratio"] = round(d["peak_ratio"], 2)
        d["last_after_ratio"] = round(d["last_after_ratio"], 2) if d["last_after_ratio"] else None
        d.update(_perf(con, d["symbol"]))
        outbound.append(d)
    outbound.sort(key=lambda x: x["peak_ratio"], reverse=True)

    # 入向：别家持有本司（排除本体系自身）
    in_rows = con.execute(
        f"""SELECT holder_name, in_de, change_ratio, after_ratio, ann_date
            FROM stk_holdertrade WHERE symbol=? ORDER BY ann_date DESC""",
        [sym]).fetchall()
    inbound = []
    seen = set()
    for holder, inde, chg, after, ann in in_rows:
        if any(h in holder for h in hints):
            continue
        if holder in seen:
            continue
        seen.add(holder)
        inbound.append({"holder": holder, "last_dir": inde,
                        "last_change_ratio": chg, "last_after_ratio": after,
                        "last_date": str(ann)})

    return {
        "code": sym, "name": name,
        "self_perf": _perf(con, sym),
        "self_pledge": _pledge(con, sym),
        "outbound": outbound,          # 本体系投了谁
        "inbound": inbound[:15],       # 谁持有本司（近期）
        "coverage_note": "仅含发生过增减持披露的持股；无某时点完整前十大快照（需 NAS top10_holders）。",
    }


def load_top10_snapshot(path: str) -> dict:
    """读取 NAS 导出的十大股东快照 JSON（data/top10_export.json）。

    结构：{"generated","source","targets":{symbol:{"end_date","holders":[{name,amount,ratio,change,type}]}}}
    这是「某时点完整前十大」，能补上增减持流水看不到的静默持股。
    """
    return json.load(open(path, encoding="utf-8"))


def top10_network(snapshot: dict, system_hints: tuple[str, ...] = SYSTEM_HINTS) -> dict:
    """从十大股东快照识别「本体系持股」：哪些标的前十大里有体系成员，各持多少。"""
    hits = []
    for sym, d in snapshot.get("targets", {}).items():
        for h in d.get("holders", []):
            if any(k in (h.get("name") or "") for k in system_hints):
                hits.append({
                    "target": sym, "holder": h["name"],
                    "ratio": h.get("ratio"), "amount": h.get("amount"),
                    "change": h.get("change"), "end_date": d.get("end_date"),
                })
    # 按标的聚合
    agg: dict[str, dict] = {}
    for h in hits:
        a = agg.setdefault(h["target"], {"target": h["target"], "end_date": h["end_date"],
                                         "holders": [], "total_ratio": 0.0})
        a["holders"].append({"holder": h["holder"], "ratio": h["ratio"],
                             "amount": h["amount"], "change": h["change"]})
        if h["ratio"]:
            a["total_ratio"] += h["ratio"]
    out = list(agg.values())
    for a in out:
        a["total_ratio"] = round(a["total_ratio"], 2)
    out.sort(key=lambda x: x["total_ratio"], reverse=True)
    return {"generated": snapshot.get("generated"), "system_hits": out}


def holder_positions(con, holder_kw: str) -> list[dict]:
    """按股东名关键字反查其持有过的全部标的（用于「某投资集团投了哪些上市公司」）。"""
    rows = con.execute(
        """SELECT symbol, holder_name, in_de, change_ratio, after_ratio, ann_date
           FROM stk_holdertrade WHERE holder_name LIKE ? ORDER BY symbol, ann_date DESC""",
        [f"%{holder_kw}%"]).fetchall()
    agg: dict[str, dict] = {}
    for tgt, holder, inde, chg, after, ann in rows:
        d = agg.setdefault(tgt, {"symbol": tgt, "name": _name(con, tgt),
                                 "holders": set(), "peak_ratio": 0.0,
                                 "last_dir": inde, "last_after_ratio": after,
                                 "last_date": str(ann), "events": 0})
        d["holders"].add(holder)
        if after is not None:
            d["peak_ratio"] = max(d["peak_ratio"], float(after))
        d["last_dir"] = inde
        d["last_after_ratio"] = after
        d["last_date"] = max(d["last_date"], str(ann))
        d["events"] += 1
    out = []
    for d in agg.values():
        d["holders"] = sorted(d["holders"])
        d["peak_ratio"] = round(d["peak_ratio"], 2)
        d.update(_perf(con, d["symbol"]))
        out.append(d)
    out.sort(key=lambda x: x["peak_ratio"], reverse=True)
    return out


def main():
    ap = argparse.ArgumentParser(description="从行情库反查持股网络+绩效")
    ap.add_argument("--db", default=r"quantlab/data/duckdb/market.duckdb")
    ap.add_argument("--code", help="标的代码，如 600177.SH 或 600177")
    ap.add_argument("--holder", help="按股东名关键字反查其全部持仓标的，如 雅戈尔")
    ap.add_argument("--top10", help="十大股东快照 JSON（NAS 导出），识别体系持股")
    ap.add_argument("--json", help="输出 JSON 文件路径")
    args = ap.parse_args()

    if args.top10:
        res = top10_network(load_top10_snapshot(args.top10))
        if args.json:
            json.dump(res, open(args.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"[OK] -> {args.json}")
        else:
            print(json.dumps(res, ensure_ascii=False, indent=1))
        return

    if not Path(args.db).exists():
        raise SystemExit(f"数据库不存在: {args.db}")
    con = duckdb.connect(args.db, read_only=True)

    if args.holder:
        res = {"holder_kw": args.holder, "positions": holder_positions(con, args.holder)}
    elif args.code:
        res = load_network(con, args.code)
    else:
        raise SystemExit("需指定 --code 或 --holder")

    if args.json:
        json.dump(res, open(args.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"[OK] -> {args.json}")
    else:
        print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
