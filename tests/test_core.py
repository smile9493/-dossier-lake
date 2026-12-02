#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""核心逻辑单测：chunk 抽取、增量 diff、ETL 往返、FTS、runner 状态机。
不依赖 TEI（向量相关用 fake embed 或跳过）。"""
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import chunk_builder as cb
import etl


MINI_DOSSIER = {
    "schema_version": 1,
    "meta": {
        "title": "测试公司｜调查", "root_id": "co-t", "as_of": "2026-12-03",
        "summary": "测试公司主营测试，利润来自投资收益。", "language": "zh-CN",
        "core_ids": ["co-t", "p-1"],
    },
    "entities": [
        {"id": "co-t", "name": "测试公司", "type": "company", "status": "current",
         "cluster": "company", "importance": 5, "summary": "测试公司摘要。", "sources": ["S001"]},
        {"id": "p-1", "name": "张三", "type": "person", "status": "current",
         "cluster": "people", "importance": 4, "summary": "张三人物摘要。", "sources": ["S001"]},
    ],
    "relationships": [
        {"id": "r1", "from": "p-1", "to": "co-t", "type": "ownership", "label": "持股50%",
         "percent": 50, "date": "2020-01-01", "status": "current", "nature": "capital", "sources": ["S001"]},
    ],
    "sources": [
        {"id": "S001", "title": "测试来源", "url": "https://example.com/a", "kind": "media",
         "publisher": "x", "published_at": "2026-01-01", "observed_at": "2026-12-03",
         "locator": "正文", "excerpt": "摘录"},
    ],
    "assets": [],
    "findings": [{"id": "f1", "title": "利润靠投资", "text": "利润几乎全部来自投资收益。",
                  "sources": ["S001"], "entity_ids": ["co-t"]}],
    "sections": [{"id": "s1", "title": "资本", "kicker": "资本", "intro": "简介",
                  "blocks": [{"title": "股东", "text": "张三持股50%。", "sources": ["S001"]}]}],
    "questions": [{"id": "q1", "question": "钱从哪来？", "answer": "来自投资。",
                   "why_it_matters": "x", "sources": ["S001"],
                   "evidence": [{"text": "证据", "sources": ["S001"], "entity_ids": ["co-t"]}]}],
    "archives": [], "timeline": [], "claims": [], "evidence_manifest": [], "metrics": [],
}


def test_build_chunks_kinds():
    cs = cb.build_chunks(MINI_DOSSIER, "000001.SZ")
    kinds = {c["kind"] for c in cs}
    assert {"summary", "finding", "question", "entity_summary", "section"} <= kinds
    # chunk_id 前缀正确
    assert all(c["chunk_id"].startswith("000001.SZ:") for c in cs)
    # 每块都有 sha 与 seg
    assert all(c["text_sha"] and c["seg"] for c in cs)


def test_chunk_id_stable_and_deterministic():
    a = cb.build_chunks(MINI_DOSSIER, "000001.SZ")
    b = cb.build_chunks(MINI_DOSSIER, "000001.SZ")
    assert [c["chunk_id"] for c in a] == [c["chunk_id"] for c in b]
    assert [c["text_sha"] for c in a] == [c["text_sha"] for c in b]


def test_diff_chunks_new_and_delete():
    new = cb.build_chunks(MINI_DOSSIER, "000001.SZ")
    to_embed, to_delete, backfill = cb.diff_chunks(new, existing={}, need_vectors=False)
    assert len(to_embed) == len(new)
    assert to_delete == [] and backfill == []
    # existing 有一个已不存在的块 → 进 to_delete
    existing = {"000001.SZ:summary:0": {"sha": new[0]["text_sha"], "has_emb": False},
                "000001.SZ:ghost:99": {"sha": "x", "has_emb": True}}
    te, td, bf = cb.diff_chunks(new, existing, need_vectors=False)
    assert "000001.SZ:ghost:99" in td
    assert len(te) == len(new) - 1  # summary 未变


def test_diff_chunks_backfill_missing_vectors():
    new = cb.build_chunks(MINI_DOSSIER, "000001.SZ")
    # 全部已存在、sha 相同、但无向量 → need_vectors 时进 backfill
    existing = {c["chunk_id"]: {"sha": c["text_sha"], "has_emb": False} for c in new}
    te, td, bf = cb.diff_chunks(new, existing, need_vectors=True)
    assert te == [] and td == []
    assert len(bf) == len(new)
    # need_vectors=False 则不补
    te2, td2, bf2 = cb.diff_chunks(new, existing, need_vectors=False)
    assert bf2 == []


def test_diff_chunks_sha_change_reembeds():
    new = cb.build_chunks(MINI_DOSSIER, "000001.SZ")
    existing = {c["chunk_id"]: {"sha": c["text_sha"], "has_emb": True} for c in new}
    # 改一个块的 sha
    existing[new[0]["chunk_id"]]["sha"] = "changed"
    te, td, bf = cb.diff_chunks(new, existing, need_vectors=True)
    assert len(te) == 1 and te[0]["chunk_id"] == new[0]["chunk_id"]


def test_etl_roundtrip_and_idempotent(tmp_path):
    db = tmp_path / "t.duckdb"
    dpath = tmp_path / "dossier.json"
    dpath.write_text(json.dumps(MINI_DOSSIER, ensure_ascii=False), encoding="utf-8")

    etl.run(dpath, "000001.SZ", db, do_embed=False, report_path=None)

    import duckdb
    c = duckdb.connect(str(db), read_only=True)
    assert c.execute("SELECT count(*) FROM documents").fetchone()[0] == 1
    assert c.execute("SELECT count(*) FROM entities").fetchone()[0] == 2
    assert c.execute("SELECT count(*) FROM relationships").fetchone()[0] == 1
    n_chunks = c.execute("SELECT count(*) FROM chunks").fetchone()[0]
    assert n_chunks > 0
    c.close()

    # 幂等重跑：块数不翻倍
    etl.run(dpath, "000001.SZ", db, do_embed=False, report_path=None)
    c = duckdb.connect(str(db), read_only=True)
    assert c.execute("SELECT count(*) FROM chunks").fetchone()[0] == n_chunks
    assert c.execute("SELECT count(*)-count(distinct chunk_id) FROM chunks").fetchone()[0] == 0
    c.close()


def test_fts_chinese_after_etl(tmp_path):
    """FTS 中文检索：入库后 '投资' 应命中（验证 jieba 预分词链路）。"""
    pytest.importorskip("jieba")
    db = tmp_path / "t.duckdb"
    dpath = tmp_path / "dossier.json"
    dpath.write_text(json.dumps(MINI_DOSSIER, ensure_ascii=False), encoding="utf-8")
    etl.run(dpath, "000001.SZ", db, do_embed=False, report_path=None)

    import duckdb
    c = duckdb.connect(str(db), read_only=True)
    c.execute("LOAD fts;")
    n = c.execute("SELECT count(*) FROM chunks "
                  "WHERE fts_main_chunks.match_bm25(chunk_id,'投资') IS NOT NULL").fetchone()[0]
    c.close()
    assert n >= 1, "FTS 中文检索失败，检查 jieba 预分词"


def test_runner_state_machine(tmp_path):
    import runner
    db = tmp_path / "r.duckdb"
    c = runner.con_db(db)
    try:
        runner.cmd_init(c, ["000001.SZ"], "测试", "测试", "", 100, "manual")
        rows = c.execute("SELECT code, stage FROM jobs").fetchall()
        assert rows == [("000001.SZ", "discovered")]

        runner.cmd_mark(c, "000001.SZ", "investigated", "d.json", None, 1000)
        stage, status = c.execute("SELECT stage, status FROM jobs WHERE code='000001.SZ'").fetchone()
        assert stage == "investigated" and status == "done"

        plan = runner.cmd_plan(c, 10, [])
        assert any(x["code"] == "000001.SZ" for x in plan["to_ingest"])
        assert not any(x["code"] == "000001.SZ" for x in plan["to_investigate"])

        # 失败 → failed 桶 → retry
        runner.cmd_mark(c, "000001.SZ", "investigated", None, None, 0, status="failed")
        plan = runner.cmd_plan(c, 10, [])
        assert any(x["code"] == "000001.SZ" for x in plan["failed"])
        runner.cmd_retry(c, "000001.SZ")
        st = c.execute("SELECT status FROM jobs WHERE code='000001.SZ'").fetchone()[0]
        assert st == "pending"
    finally:
        c.close()


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))


def test_relationships_and_holdings_chunked():
    """网络关系必须被 chunk 化，否则向量/FTS 检索不到。"""
    d = dict(MINI_DOSSIER)
    d = json.loads(json.dumps(MINI_DOSSIER))  # deep copy
    d["entities"].append({"id": "co-x", "name": "某某银行", "short_name": "某银行",
                          "type": "institution", "status": "current", "cluster": "capital",
                          "importance": 3, "summary": "某城商行。", "sources": ["S001"],
                          "fields": [{"label": "持股", "value": "10%", "sources": ["S001"]}]})
    d["relationships"].append({"id": "r2", "from": "co-t", "to": "co-x", "type": "investment",
                               "label": "持股10%", "percent": 10, "status": "current",
                               "nature": "capital", "sources": ["S001"]})
    cs = cb.build_chunks(d, "000001.SZ")
    kinds = {c["kind"] for c in cs}
    assert "relationship" in kinds, "关系未 chunk 化"
    assert "holding_profile" in kinds, "被投公司档案未 chunk 化"
    # 关系块应含两端名称
    rel = [c for c in cs if c["kind"] == "relationship" and "某银行" in c["text"]]
    assert rel and "测试公司" in rel[0]["text"]


def test_fts_ranking_relevance_desc(tmp_path):
    """FTS 必须按 bm25 降序取 top-k；关系块应能排到与查询最相关的位置。"""
    pytest.importorskip("jieba")
    db = tmp_path / "t.duckdb"
    d = json.loads(json.dumps(MINI_DOSSIER))
    d["entities"].append({"id": "co-g", "name": "格力电器", "short_name": "格力电器",
                          "type": "institution", "status": "current", "cluster": "capital",
                          "importance": 3, "summary": "家电龙头。", "sources": ["S001"],
                          "fields": [{"label": "持股", "value": "1.65%", "sources": ["S001"]}]})
    d["relationships"].append({"id": "rg", "from": "co-t", "to": "co-g", "type": "investment",
                               "label": "持股1.65%", "percent": 1.65, "status": "current",
                               "nature": "capital", "sources": ["S001"]})
    dp = tmp_path / "d.json"
    dp.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    etl.run(dp, "000001.SZ", db, do_embed=False, report_path=None)

    import duckdb, jieba
    c = duckdb.connect(str(db), read_only=True); c.execute("LOAD fts;")
    seg = " ".join(jieba.cut_for_search("格力电器持股比例"))
    rows = c.execute("""SELECT kind FROM chunks
        WHERE fts_main_chunks.match_bm25(chunk_id,?) IS NOT NULL
        ORDER BY fts_main_chunks.match_bm25(chunk_id,?) DESC LIMIT 1""", [seg, seg]).fetchall()
    c.close()
    assert rows and rows[0][0] == "relationship", f"最相关应是关系块，实际 {rows}"


# ── network_from_market 适配器（自建内存库，不依赖外部 market.duckdb） ──
def test_network_from_market(tmp_path):
    import duckdb
    import network_from_market as nfm

    db = tmp_path / "mkt.duckdb"
    c = duckdb.connect(str(db))
    c.execute("CREATE TABLE stock_basic(symbol VARCHAR, code VARCHAR, name VARCHAR, market VARCHAR, list_date DATE)")
    c.execute("CREATE TABLE stk_holdertrade(symbol VARCHAR, ann_date DATE, holder_name VARCHAR, holder_type VARCHAR,"
              " in_de VARCHAR, change_vol DOUBLE, change_ratio DOUBLE, after_share DOUBLE, after_ratio DOUBLE,"
              " avg_price DOUBLE, total_share DOUBLE, source VARCHAR)")
    c.execute("CREATE TABLE daily_bars(symbol VARCHAR, date DATE, close DOUBLE, raw_close DOUBLE, factor DOUBLE)")
    c.execute("CREATE TABLE pledge_stat(symbol VARCHAR, end_date DATE, pledge_ratio DOUBLE)")
    c.executemany("INSERT INTO stock_basic VALUES (?,?,?,?,?)", [
        ("SH600177", "600177", "雅戈尔", "A", None),
        ("SH605138", "605138", "盛泰集团", "A", None),
    ])
    c.executemany("INSERT INTO stk_holdertrade VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", [
        ("SH605138", "2023-04-05", "雅戈尔服装控股有限公司", "P", "IN", 0, 2.0, 0, 31.5, 0, 0, "tushare"),
        ("SH605138", "2026-04-14", "雅戈尔服装控股有限公司", "P", "DE", 0, 0.2, 0, 12.4, 0, 0, "tushare"),
        ("SH600177", "2026-05-09", "昆仑信托一号", "P", "DE", 0, 1.3, 0, 8.9, 0, 0, "tushare"),
    ])
    c.executemany("INSERT INTO daily_bars VALUES (?,?,?,?,?)", [
        ("SH605138", "2024-12-31", 0, 5.52, 1),
        ("SH605138", "2025-12-31", 0, 6.96, 1),
        ("SH605138", "2026-11-20", 0, 4.84, 1),
    ])
    c.execute("INSERT INTO pledge_stat VALUES ('SH600177', DATE '2026-09-30', 0.03)")
    c.close()

    con = duckdb.connect(str(db), read_only=True)
    net = nfm.load_network(con, "600177.SH")
    con.close()

    assert net["code"] == "SH600177" and net["name"] == "雅戈尔"
    out = {d["symbol"]: d for d in net["outbound"]}
    assert "SH605138" in out
    st = out["SH605138"]
    assert st["peak_ratio"] == 31.5           # 峰值
    assert st["last_after_ratio"] == 12.4     # 最新（已减持）
    assert st["last_dir"] == "DE"
    assert st["chg_2025_pct"] == round((6.96 / 5.52 - 1) * 100, 1)  # +26.1
    # 入向应排除雅戈尔系自身，只留外部持有人
    assert any("昆仑" in x["holder"] for x in net["inbound"])
    assert all("雅戈尔" not in x["holder"] for x in net["inbound"])


# ── 十大股东快照：体系持股识别 ──
def test_top10_network():
    import network_from_market as nfm
    snap = {"generated": "2026-12-03", "targets": {
        "SH600177": {"end_date": "2026-09-30", "holders": [
            {"name": "宁波雅戈尔控股有限公司", "ratio": 40.33, "amount": 1.86e9, "change": 3.7e7},
            {"name": "李如成", "ratio": 2.82, "amount": 1.3e8, "change": 0},
            {"name": "昆仑信托一号", "ratio": 8.70, "amount": 4.0e8, "change": -1.3e7},
        ]},
        "SZ002142": {"end_date": "2026-09-30", "holders": [
            {"name": "雅戈尔时尚股份有限公司", "ratio": 10.0, "amount": 6.6e8, "change": 0},
            {"name": "新加坡华侨银行", "ratio": 18.69, "amount": 1.2e9, "change": 0},
        ]},
    }}
    r = nfm.top10_network(snap)
    hits = {x["target"]: x for x in r["system_hits"]}
    # 600177 应含 控股+李如成 两席，合计 43.15%，不含昆仑信托
    assert abs(hits["SH600177"]["total_ratio"] - 43.15) < 0.01
    names = [h["holder"] for h in hits["SH600177"]["holders"]]
    assert "李如成" in names and all("昆仑" not in n for n in names)
    # 002142 雅戈尔时尚 10%
    assert hits["SZ002142"]["total_ratio"] == 10.0
