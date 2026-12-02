#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""runner.py — 批量建档编排器（DESIGN.md §5，P4 骨架）。

设计原则：
- 把「确定性阶段」和「LLM 调查阶段」解耦。runner 负责状态机/断点/成本/批量 ETL；
  LLM 调查（company-background-investigation）由 agent 跑，runner 只发任务、收结果。
- 结构化优先：财务/股东/高管走 adapter（Tushare/akshare 可插），近零 token；
  LLM 只补叙事层。
- 幂等 + 断点：每只股票有明确 stage；重跑只推进未完成的阶段。

状态机（jobs.stage）：
  discovered → structured → investigated → ingested → indexed
  （任一阶段可 failed，记录 last_error 与 attempts，可重试）

命令：
  init     从 universe 列表/文件初始化 jobs
  plan     输出下一批待办（哪些要调查、哪些可入库），供 agent/人消费
  ingest   批量：对已有 dossier.json 的跑 ETL（+可选 embed）
  mark     标记某只的调查阶段完成（agent 跑完 skill 后调用）
  status   进度 + 成本汇总
  retry    重置 failed 的股票以便重跑

用法示例：
  py -3 runner.py --db research.duckdb init --codes 600177.SH,600519.SH --names 雅戈尔,贵州茅台
  py -3 runner.py --db research.duckdb init --universe universe.csv
  py -3 runner.py --db research.duckdb plan --limit 10
  py -3 runner.py --db research.duckdb mark --code 600177.SH --stage investigated --dossier path/dossier.json --tokens 42000
  py -3 runner.py --db research.duckdb ingest --root companies --embed
  py -3 runner.py --db research.duckdb status
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path

import duckdb

RUNNER_SCHEMA = """
CREATE TABLE IF NOT EXISTS universe (
  code VARCHAR PRIMARY KEY, name VARCHAR, sector VARCHAR,
  priority INTEGER DEFAULT 100, source VARCHAR, added_at TIMESTAMP DEFAULT now()
);
CREATE TABLE IF NOT EXISTS jobs (
  code VARCHAR PRIMARY KEY,
  name VARCHAR, sector VARCHAR,
  stage VARCHAR DEFAULT 'discovered',      -- discovered/structured/investigated/ingested/indexed
  status VARCHAR DEFAULT 'pending',        -- pending/running/done/failed
  attempts INTEGER DEFAULT 0,
  tokens_used INTEGER DEFAULT 0,
  dossier_path VARCHAR, report_path VARCHAR,
  last_error VARCHAR,
  updated_at TIMESTAMP DEFAULT now()
);
CREATE TABLE IF NOT EXISTS run_events (
  ts TIMESTAMP DEFAULT now(), code VARCHAR, stage VARCHAR, event VARCHAR, detail VARCHAR
);
"""

STAGES = ["discovered", "structured", "investigated", "ingested", "indexed"]


def con_db(db: Path) -> duckdb.DuckDBPyConnection:
    c = duckdb.connect(str(db))
    c.execute(RUNNER_SCHEMA)
    return c


def _event(c, code, stage, event, detail=""):
    c.execute("INSERT INTO run_events (code, stage, event, detail) VALUES (?,?,?,?)",
              [code, stage, event, detail])


# ---------------- init ----------------
def cmd_init(c, codes, names, sectors, universe_path, priority, source):
    rows = []
    if universe_path:
        p = Path(universe_path)
        if p.suffix == ".csv":
            with open(p, encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    rows.append((r["code"].strip(), r.get("name", "").strip(),
                                 r.get("sector", "").strip(), int(r.get("priority", priority)), "csv"))
        elif p.suffix == ".json":
            for r in json.load(open(p, encoding="utf-8")):
                rows.append((r["code"], r.get("name", ""), r.get("sector", ""),
                             int(r.get("priority", priority)), "json"))
    if codes:
        nl = names.split(",") if names else [""] * len(codes)
        sl = sectors.split(",") if sectors else [""] * len(codes)
        for i, code in enumerate(codes):
            rows.append((code.strip(), nl[i].strip() if i < len(nl) else "",
                         sl[i].strip() if i < len(sl) else "", priority, source or "manual"))

    added = 0
    for code, name, sector, prio, src in rows:
        if not code:
            continue
        c.execute("INSERT OR REPLACE INTO universe VALUES (?,?,?,?,?,now())",
                  [code, name, sector, prio, src])
        # jobs 只在不存在时建，避免重置进度
        exists = c.execute("SELECT 1 FROM jobs WHERE code=?", [code]).fetchone()
        if not exists:
            c.execute("INSERT INTO jobs (code, name, sector) VALUES (?,?,?)", [code, name, sector])
            added += 1
    total = c.execute("SELECT count(*) FROM jobs").fetchone()[0]
    print(f"[init] 新增 {added}，jobs 总数 {total}")


# ---------------- plan ----------------
def cmd_plan(c, limit, stages_filter):
    """输出下一批待办。按 priority, code 排序。"""
    stage_clause = ""
    params = []
    if stages_filter:
        stage_clause = f"AND stage IN ({','.join(['?']*len(stages_filter))})"
        params = stages_filter
    sql = f"""SELECT j.code, j.name, j.sector, j.stage, j.status, j.attempts,
                     u.priority
        FROM jobs j LEFT JOIN universe u USING(code)
        WHERE NOT (j.stage='indexed' AND j.status='done') {stage_clause}
        ORDER BY COALESCE(u.priority,100), j.code LIMIT ?"""
    rows = c.execute(sql, params + [limit]).fetchall()

    todo = {"to_investigate": [], "to_ingest": [], "failed": []}
    for code, name, sector, stage, status, attempts, prio in rows:
        item = {"code": code, "name": name, "sector": sector, "stage": stage,
                "attempts": attempts, "priority": prio}
        if status == "failed":
            todo["failed"].append(item)
        elif stage in ("discovered", "structured"):
            todo["to_investigate"].append(item)
        elif stage == "investigated":
            todo["to_ingest"].append(item)
    out = {"generated_at": datetime.now().isoformat(), "limit": limit, **todo}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return out


# ---------------- mark ----------------
def cmd_mark(c, code, stage, dossier, report, tokens, status="done"):
    if stage not in STAGES:
        raise SystemExit(f"未知 stage: {stage}，应为 {STAGES}")
    upd = "UPDATE jobs SET stage=?, status=?, updated_at=now(), tokens_used=tokens_used+?"
    params = [stage, status, tokens or 0]
    if dossier:
        upd += ", dossier_path=?"
        params.append(dossier)
    if report:
        upd += ", report_path=?"
        params.append(report)
    if status == "failed":
        upd += ", attempts=attempts+1"
    upd += " WHERE code=?"
    params.append(code)
    c.execute(upd, params)
    _event(c, code, stage, status, f"tokens={tokens or 0}")
    print(f"[mark] {code} → stage={stage} status={status} tokens+={tokens or 0}")


# ---------------- ingest ----------------
def cmd_ingest(c, db, root: Path, embed: bool):
    """对 stage=investigated 且有 dossier 的批量入库。复用 etl.run。"""
    import etl as etl_mod
    rows = c.execute("""SELECT code, dossier_path, report_path FROM jobs
        WHERE stage='investigated' AND status!='failed' AND dossier_path IS NOT NULL
        ORDER BY code""").fetchall()
    if not rows:
        print("[ingest] 无待入库（stage=investigated）")
        return
    ok = fail = 0
    for code, dossier_path, report_path in rows:
        dp = Path(dossier_path)
        # 支持 root 相对路径
        if not dp.is_absolute() and root:
            dp = root / dossier_path
        if not dp.exists():
            print(f"[ingest] {code} 跳过：dossier 不存在 {dp}")
            cmd_mark(c, code, "investigated", None, None, 0, status="failed")
            c.execute("UPDATE jobs SET last_error=? WHERE code=?", [f"dossier 缺失: {dp}", code])
            fail += 1
            continue
        try:
            etl_mod.run(dp, code, db, embed, report_path)
            cmd_mark(c, code, "ingested", None, None, 0)
            ok += 1
        except Exception as e:  # noqa: BLE001
            c.execute("UPDATE jobs SET status='failed', last_error=?, attempts=attempts+1 WHERE code=?",
                      [str(e)[:300], code])
            _event(c, code, "ingested", "failed", str(e)[:200])
            print(f"[ingest] {code} 失败: {e}")
            fail += 1
    print(f"[ingest] 完成 ok={ok} fail={fail}")


# ---------------- status ----------------
def cmd_status(c, budget):
    print("=== 阶段分布 ===")
    rows = c.execute("SELECT stage, status, count(*) FROM jobs GROUP BY stage, status ORDER BY stage").fetchall()
    for stage, status, n in rows:
        print(f"  {stage:14} {status:8} {n}")
    total = c.execute("SELECT count(*) FROM jobs").fetchone()[0]
    done = c.execute("SELECT count(*) FROM jobs WHERE status='done'").fetchone()[0]
    failed = c.execute("SELECT count(*) FROM jobs WHERE status='failed'").fetchone()[0]
    tokens = c.execute("SELECT COALESCE(sum(tokens_used),0) FROM jobs").fetchone()[0]
    print(f"\n总计 {total}｜完成 {done}｜失败 {failed}｜累计 tokens {tokens:,}")
    if budget:
        pct = 100.0 * tokens / budget if budget else 0
        print(f"预算 {budget:,}｜已用 {pct:.1f}%｜剩余 {budget - tokens:,}")
    if failed:
        print("\n=== 失败明细（前10）===")
        for code, name, err in c.execute(
                "SELECT code, name, last_error FROM jobs WHERE status='failed' LIMIT 10").fetchall():
            print(f"  {code} {name}: {(err or '')[:80]}")


def cmd_retry(c, code=None):
    if code:
        c.execute("UPDATE jobs SET status='pending', last_error=NULL WHERE code=? AND status='failed'", [code])
        print(f"[retry] {code}")
    else:
        n = c.execute("SELECT count(*) FROM jobs WHERE status='failed'").fetchone()[0]
        c.execute("UPDATE jobs SET status='pending', last_error=NULL WHERE status='failed'")
        print(f"[retry] 重置 {n} 只 failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="research.duckdb")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init")
    p.add_argument("--codes", default="")
    p.add_argument("--names", default="")
    p.add_argument("--sectors", default="")
    p.add_argument("--universe", default="")
    p.add_argument("--priority", type=int, default=100)
    p.add_argument("--source", default="manual")

    p = sub.add_parser("plan")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--stages", default="")

    p = sub.add_parser("mark")
    p.add_argument("--code", required=True)
    p.add_argument("--stage", required=True)
    p.add_argument("--dossier", default=None)
    p.add_argument("--report", default=None)
    p.add_argument("--tokens", type=int, default=0)
    p.add_argument("--status", default="done")

    p = sub.add_parser("ingest")
    p.add_argument("--root", default=".")
    p.add_argument("--embed", action="store_true")

    p = sub.add_parser("status")
    p.add_argument("--budget", type=int, default=0)

    p = sub.add_parser("retry")
    p.add_argument("--code", default=None)

    args = ap.parse_args()
    c = con_db(Path(args.db))
    try:
        if args.cmd == "init":
            cmd_init(c, args.codes.split(",") if args.codes else [],
                     args.names, args.sectors, args.universe, args.priority, args.source)
        elif args.cmd == "plan":
            cmd_plan(c, args.limit, args.stages.split(",") if args.stages else [])
        elif args.cmd == "mark":
            cmd_mark(c, args.code, args.stage, args.dossier, args.report, args.tokens, args.status)
        elif args.cmd == "ingest":
            cmd_ingest(c, Path(args.db), Path(args.root), args.embed)
        elif args.cmd == "status":
            cmd_status(c, args.budget)
        elif args.cmd == "retry":
            cmd_retry(c, args.code)
    finally:
        c.close()


if __name__ == "__main__":
    main()
