#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_retrieval.py — 入库后验收：跑 research-mcp 检索，确认关键关系边可召回。

用法：
  py -3 verify_retrieval.py --checks "中远海控和东方海外什么关系=>东方海外|75;雅戈尔持宁波银行=>宁波银行|10.00"
  py -3 verify_retrieval.py --db C:/githubprogram/dossier-lake/research.duckdb --checks "..."
退出码：全部 PASS=0，有 FAIL=1。
"""
from __future__ import annotations
import argparse, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ds_config import DS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=DS["PROJECT_ROOT"])
    ap.add_argument("--db", default=None)
    ap.add_argument("--checks", required=True, help="q=>kw1|kw2;q2=>kw3 (分号分隔多条)")
    ap.add_argument("--k", type=int, default=5)
    a = ap.parse_args()
    db = a.db or str(Path(a.project) / DS["RESEARCH_DB"])
    os.environ["RESEARCH_DB"] = db
    if not Path(db).exists():
        raise SystemExit(f"库不存在: {db}")
    sys.path.insert(0, a.project)
    import research_mcp as R

    fails = 0
    for item in [x for x in a.checks.split(";") if x.strip()]:
        if "=>" not in item:
            print("BAD CHECK:", item); fails += 1; continue
        q, kws = item.split("=>", 1)
        kws = [k.strip() for k in kws.split("|") if k.strip()]
        res = R.search(q.strip(), k=a.k)
        texts = [x["text"] for x in res.get("results", [])]
        hit = any(any(kw in t for t in texts) for kw in kws)
        top = (texts[0][:60].replace("\n", " ") if texts else "(空)")
        print(("PASS" if hit else "FAIL"), "|", q.strip(), "| mode=", res.get("mode"),
              "| top=", top)
        if not hit:
            fails += 1
    print("RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAIL")
    sys.exit(0 if fails == 0 else 1)


if __name__ == "__main__":
    main()
