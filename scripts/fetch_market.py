#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fetch_market.py — 从 DuckDB 行情库拉「公司事实」：年度序列/十大股东/自然人/流动性。

本地库(18表)缺 top10/财务时自动跳过；全量冷库(82表)全部可用（远程拉取用 remote_pull.ps1 更省事）。
只输出事实数据，不做任何投资判断。

用法：
  py -3 fetch_market.py --code 601318.SH --out C:/tmp/pa.json
  py -3 fetch_market.py --code 601318.SH --db <market.duckdb> --beta
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ds_config import DS
import duckdb


def norm(code: str) -> str:
    code = code.strip().upper()
    m = re.match(r"^(\d{6})\.(SH|SZ|BJ)$", code)
    if m: return f"{m.group(2)}{m.group(1)}"
    if re.match(r"^(SH|SZ|BJ)\d{6}$", code): return code
    m = re.match(r"^(\d{6})$", code)
    if m:
        d = m.group(1)
        return ("SH" if d[0] in "5689" else "BJ" if d[0] in "48" else "SZ") + d
    raise SystemExit(f"代码无法识别: {code}")


def tables(con) -> set[str]:
    return {r[0] for r in con.execute(
        "SELECT table_name FROM information_schema.tables").fetchall()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True)
    ap.add_argument("--db", default=DS["MARKET_DB"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--beta", action="store_true", help="附带相对沪深300的beta(分析用,默认不算)")
    a = ap.parse_args()
    if not a.db:
        raise SystemExit("请用 --db 指定行情库，或设置环境变量 MARKET_DB")
    sym = norm(a.code)
    con = duckdb.connect(a.db, read_only=True)
    t = tables(con)
    out = {"code": sym, "db": a.db, "tables_has": sorted(t & {
        "daily_bars", "valuation_daily", "top10_holders", "top10_floatholders",
        "finance_income", "fina_mainbz", "dividend", "index_bars"})}
    # 年度序列
    ser = []
    for y in range(2019, 2027):
        row = {"y": y}
        if "daily_bars" in t:
            p = con.execute("SELECT raw_close FROM daily_bars WHERE symbol=? AND strftime(date,'%Y')=? ORDER BY date DESC LIMIT 1",
                            [sym, str(y)]).fetchone()
            row["px"] = round(p[0], 2) if p and p[0] else None
        if "valuation_daily" in t:
            v = con.execute("SELECT pe_ttm,pb,dv_ttm FROM valuation_daily WHERE symbol=? AND strftime(trade_date,'%Y')=? ORDER BY trade_date DESC LIMIT 1",
                            [sym, str(y)]).fetchone()
            if v: row.update(pe=round(v[0], 1) if v[0] else None, pb=v[1], dv=v[2])
        if "finance_income" in t:
            f = con.execute("SELECT round(revenue/1e8,1),round(n_income_attr_p/1e8,1) FROM finance_income WHERE symbol=? AND report_type='1' AND strftime(end_date,'%Y')=? AND strftime(end_date,'%m')='12' LIMIT 1",
                            [sym, str(y)]).fetchone()
            if f: row.update(rev=f[0], np=f[1])
        if any(k in row for k in ("px", "pe", "rev", "np")):
            ser.append(row)
    out["series"] = ser
    # 十大股东
    if "top10_holders" in t:
        ed = con.execute("SELECT max(end_date) FROM top10_holders WHERE symbol=?", [sym]).fetchone()[0]
        if ed:
            out["top10"] = {"end_date": str(ed), "rows": [
                {"name": r[0], "ratio": r[1], "type": r[2]} for r in con.execute(
                    "SELECT holder_name,hold_ratio,holder_type FROM top10_holders WHERE symbol=? AND end_date=? ORDER BY hold_ratio DESC NULLS LAST",
                    [sym, ed]).fetchall()]}
    # 十大流通里的自然人
    if "top10_floatholders" in t:
        edf = con.execute("SELECT max(end_date) FROM top10_floatholders WHERE symbol=?", [sym]).fetchone()[0]
        if edf:
            out["natural_float"] = [
                {"name": r[0], "ratio": r[2]} for r in con.execute(
                    "SELECT holder_name,holder_type,hold_ratio FROM top10_floatholders WHERE symbol=? AND end_date=?",
                    [sym, edf]).fetchall() if "自然人" in (r[1] or "")]
    # 流动性(近120日)
    if {"daily_bars", "valuation_daily"} <= t:
        liq = con.execute("""SELECT round(avg(amount)/1e8,2),round(avg(turnover_rate),3),round(max(circ_mv)/1e4,0)
          FROM (SELECT d.amount,v.turnover_rate,v.circ_mv FROM daily_bars d JOIN valuation_daily v
          ON d.symbol=v.symbol AND d.date=v.trade_date WHERE d.symbol=? ORDER BY d.date DESC LIMIT 120) x""", [sym]).fetchone()
        if liq: out["liquidity"] = {"avg_amount_yi": liq[0], "avg_turnover": liq[1], "circ_mv_yi": liq[2]}
    # beta(可选,分析用)
    if a.beta and {"daily_bars", "index_bars"} <= t or a.beta and "daily_bars" in t:
        def rets_series(s, idx=False):
            tbl = "index_bars" if idx else "daily_bars"
            rows = con.execute(f"SELECT date,close FROM {tbl} WHERE symbol=? AND date>=DATE '2024-01-01' ORDER BY date", [s]).fetchall()
            d, prev = {}, None
            for _, cl in rows:
                if prev: d[_] = cl / prev - 1
                prev = cl
            return d
        try:
            mkt = rets_series("000300", True) if "index_bars" in t else {}
            sr = rets_series(sym)
            xs = [(sr[k], mkt[k]) for k in sr if k in mkt]
            if len(xs) > 30:
                mx = sum(x for x, _ in xs) / len(xs); my = sum(y for _, y in xs) / len(xs)
                cov = sum((x - mx) * (y - my) for x, y in xs) / len(xs)
                var = sum((y - my) ** 2 for _, y in xs) / len(xs)
                out["beta"] = {"beta": round(cov / var, 2) if var else None, "n": len(xs)}
        except Exception:
            pass
    con.close()
    js = json.dumps(out, ensure_ascii=False, indent=1)
    if a.out:
        Path(a.out).write_text(js, encoding="utf-8"); print("OK ->", a.out)
    else:
        print(js)


if __name__ == "__main__":
    main()
