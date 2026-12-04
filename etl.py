#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""etl.py — dossier.json → research.duckdb（事实层 + FTS + 向量）。

对应 DESIGN.md §2（事实层 schema）、§3（索引层）、§5（生产层幂等）。
依赖：duckdb, jieba（可选，缺则 FTS 退化）；embed 服务可选（TEI 未起则跳过向量）。

用法：
    py -3 etl.py --dossier dossier.json --code 600177.SH --db research.duckdb
    py -3 etl.py --dossier dossier.json --code 600177.SH --db research.duckdb --no-embed
    # 批量：py -3 scripts/bootstrap.py（全新克隆首跑）或 py -3 runner.py ingest --root .
    # 注意：etl.py 本身一次只处理一家公司，没有 --all/--root 参数
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import duckdb

from chunk_builder import build_chunks, diff_chunks
from embed_client import EmbedClient, TeiError

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
  company_code VARCHAR PRIMARY KEY, company_name VARCHAR, root_id VARCHAR,
  as_of DATE, schema_version INTEGER, title VARCHAR, summary TEXT, language VARCHAR,
  raw_json TEXT, source_hash VARCHAR, report_path VARCHAR, built_at TIMESTAMP,
  embed_status VARCHAR DEFAULT 'pending', summary_seg TEXT
);
CREATE TABLE IF NOT EXISTS entities (
  company_code VARCHAR, entity_id VARCHAR, name VARCHAR, short_name VARCHAR,
  type VARCHAR, status VARCHAR, cluster VARCHAR, importance INTEGER,
  summary TEXT, aliases JSON, fields_json JSON,
  PRIMARY KEY (company_code, entity_id)
);
CREATE TABLE IF NOT EXISTS relationships (
  company_code VARCHAR, rel_id VARCHAR, from_id VARCHAR, to_id VARCHAR,
  type VARCHAR, label VARCHAR, nature VARCHAR, status VARCHAR,
  percent DOUBLE, date DATE, sources JSON,
  PRIMARY KEY (company_code, rel_id)
);
CREATE TABLE IF NOT EXISTS sources (
  company_code VARCHAR, source_id VARCHAR, title VARCHAR, url VARCHAR,
  kind VARCHAR, publisher VARCHAR, published_at DATE, observed_at DATE,
  locator VARCHAR, excerpt TEXT,
  PRIMARY KEY (company_code, source_id)
);
CREATE TABLE IF NOT EXISTS findings (
  company_code VARCHAR, finding_id VARCHAR, title VARCHAR, text TEXT,
  sources JSON, entity_ids JSON, PRIMARY KEY (company_code, finding_id)
);
CREATE TABLE IF NOT EXISTS questions (
  company_code VARCHAR, question_id VARCHAR, question TEXT, answer TEXT,
  why_it_matters TEXT, sources JSON, evidence_json JSON,
  PRIMARY KEY (company_code, question_id)
);
CREATE TABLE IF NOT EXISTS timeline (
  company_code VARCHAR, seq INTEGER, date DATE, title VARCHAR, text TEXT,
  sources JSON, entity_ids JSON, PRIMARY KEY (company_code, seq)
);
CREATE TABLE IF NOT EXISTS claims (
  company_code VARCHAR, claim_id VARCHAR, text TEXT, kind VARCHAR,
  published_at DATE, effective_at DATE, as_of DATE, accessed_at DATE,
  entity_ids JSON, source_ids JSON, PRIMARY KEY (company_code, claim_id)
);
CREATE TABLE IF NOT EXISTS claim_evidence (
  company_code VARCHAR, claim_id VARCHAR, source_id VARCHAR, locator VARCHAR,
  snapshot_id VARCHAR, published_at DATE, accessed_at DATE
);
CREATE TABLE IF NOT EXISTS evidence (
  company_code VARCHAR, snapshot_id VARCHAR, source_id VARCHAR,
  representation VARCHAR, status VARCHAR, captured_at DATE, path VARCHAR,
  sha256 VARCHAR, bytes BIGINT, PRIMARY KEY (company_code, snapshot_id)
);
CREATE TABLE IF NOT EXISTS metrics (
  company_code VARCHAR, seq INTEGER, label VARCHAR, value VARCHAR,
  detail VARCHAR, sources JSON, PRIMARY KEY (company_code, seq)
);
CREATE TABLE IF NOT EXISTS chunks (
  chunk_id VARCHAR PRIMARY KEY, company_code VARCHAR, kind VARCHAR,
  entity_id VARCHAR, text TEXT, seg TEXT, text_sha VARCHAR,
  embedding FLOAT[1024], model VARCHAR, built_at TIMESTAMP
);
CREATE TABLE IF NOT EXISTS ingest_log (
  ts TIMESTAMP, company_code VARCHAR, stage VARCHAR, status VARCHAR, detail VARCHAR
);
"""


def _j(v):
    return json.dumps(v, ensure_ascii=False) if v is not None else None


def _date(v):
    return v if v else None


def init_db(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("INSTALL fts; LOAD fts;")
    con.execute("INSTALL vss; LOAD vss;")
    con.execute("SET hnsw_enable_experimental_persistence=true;")
    con.execute(SCHEMA)


def _log(con, code, stage, status, detail=""):
    con.execute("INSERT INTO ingest_log VALUES (now(),?,?,?,?)", [code, stage, status, detail])


def load_dossier(con, dossier: dict, code: str, report_path: str | None = None) -> None:
    meta = dossier.get("meta", {})
    raw = json.dumps(dossier, ensure_ascii=False)
    import hashlib
    sh = hashlib.sha256(raw.encode("utf-8")).hexdigest()

    # documents
    con.execute("DELETE FROM documents WHERE company_code=?", [code])
    try:
        import jieba
        summary_seg = " ".join(jieba.cut_for_search(meta.get("summary") or ""))
    except Exception:  # noqa: BLE001
        summary_seg = meta.get("summary")
    con.execute("""INSERT INTO documents
      (company_code, company_name, root_id, as_of, schema_version, title, summary,
       language, raw_json, source_hash, report_path, built_at, embed_status, summary_seg)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,now(),'pending',?)""",
      [code, meta.get("title", ""), meta.get("root_id"), _date(meta.get("as_of")),
       dossier.get("schema_version"), meta.get("title"), meta.get("summary"),
       meta.get("language"), raw, sh, report_path, summary_seg])

    # entities
    con.execute("DELETE FROM entities WHERE company_code=?", [code])
    for e in dossier.get("entities", []):
        con.execute("""INSERT INTO entities VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
          [code, e.get("id"), e.get("name"), e.get("short_name"), e.get("type"),
           e.get("status"), e.get("cluster"), e.get("importance"), e.get("summary"),
           _j(e.get("aliases")), _j(e.get("fields"))])

    # relationships
    con.execute("DELETE FROM relationships WHERE company_code=?", [code])
    for r in dossier.get("relationships", []):
        con.execute("""INSERT INTO relationships VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
          [code, r.get("id"), r.get("from"), r.get("to"), r.get("type"), r.get("label"),
           r.get("nature"), r.get("status"), r.get("percent"), _date(r.get("date")),
           _j(r.get("sources"))])

    # sources
    con.execute("DELETE FROM sources WHERE company_code=?", [code])
    for s in dossier.get("sources", []):
        con.execute("""INSERT INTO sources VALUES (?,?,?,?,?,?,?,?,?,?)""",
          [code, s.get("id"), s.get("title"), s.get("url"), s.get("kind"),
           s.get("publisher"), _date(s.get("published_at")), _date(s.get("observed_at")),
           s.get("locator"), s.get("excerpt")])

    # findings
    con.execute("DELETE FROM findings WHERE company_code=?", [code])
    for f in dossier.get("findings", []):
        con.execute("INSERT INTO findings VALUES (?,?,?,?,?,?)",
          [code, f.get("id"), f.get("title"), f.get("text"),
           _j(f.get("sources")), _j(f.get("entity_ids"))])

    # questions
    con.execute("DELETE FROM questions WHERE company_code=?", [code])
    for q in dossier.get("questions", []):
        con.execute("INSERT INTO questions VALUES (?,?,?,?,?,?,?)",
          [code, q.get("id"), q.get("question"), q.get("answer"), q.get("why_it_matters"),
           _j(q.get("sources")), _j(q.get("evidence"))])

    # timeline
    con.execute("DELETE FROM timeline WHERE company_code=?", [code])
    for i, t in enumerate(dossier.get("timeline", [])):
        con.execute("INSERT INTO timeline VALUES (?,?,?,?,?,?,?)",
          [code, i, _date(t.get("date")), t.get("title"), t.get("text"),
           _j(t.get("sources")), _j(t.get("entity_ids"))])

    # claims + claim_evidence
    con.execute("DELETE FROM claims WHERE company_code=?", [code])
    con.execute("DELETE FROM claim_evidence WHERE company_code=?", [code])
    for c in dossier.get("claims", []):
        con.execute("INSERT INTO claims VALUES (?,?,?,?,?,?,?,?,?,?)",
          [code, c.get("id"), c.get("text"), c.get("kind"), _date(c.get("published_at")),
           _date(c.get("effective_at")), _date(c.get("as_of")), _date(c.get("accessed_at")),
           _j(c.get("entity_ids")), _j(c.get("source_ids"))])
        for ev in c.get("evidence", []):
            con.execute("INSERT INTO claim_evidence VALUES (?,?,?,?,?,?,?)",
              [code, c.get("id"), ev.get("source_id"), ev.get("locator"),
               ev.get("snapshot_id"), _date(ev.get("published_at")), _date(ev.get("accessed_at"))])

    # evidence
    con.execute("DELETE FROM evidence WHERE company_code=?", [code])
    for e in dossier.get("evidence_manifest", []):
        con.execute("INSERT INTO evidence VALUES (?,?,?,?,?,?,?,?,?)",
          [code, e.get("id"), e.get("source_id"), e.get("representation"), e.get("status"),
           _date(e.get("captured_at")), e.get("path"), e.get("sha256"), e.get("bytes")])

    # metrics
    con.execute("DELETE FROM metrics WHERE company_code=?", [code])
    for i, m in enumerate(dossier.get("metrics", [])):
        con.execute("INSERT INTO metrics VALUES (?,?,?,?,?,?)",
          [code, i, m.get("label"), m.get("value"), m.get("detail"), _j(m.get("sources"))])


def rebuild_fts(con) -> None:
    """对 chunks.seg / documents.summary_seg（jieba 预分词列）建 FTS。overwrite 全量重建。"""
    con.execute("PRAGMA create_fts_index('chunks','chunk_id','seg',overwrite=1)")
    con.execute("PRAGMA create_fts_index('documents','company_code','summary_seg',overwrite=1)")


def sync_chunks(con, dossier: dict, code: str, ec: EmbedClient | None) -> dict:
    """增量同步 chunks：新增/变更→embed，移除→delete，缺向量→backfill，其余复用。"""
    new_chunks = build_chunks(dossier, code)
    by_id = {c["chunk_id"]: c for c in new_chunks}
    existing = {row[0]: {"sha": row[1], "has_emb": bool(row[2])} for row in
                con.execute("SELECT chunk_id, text_sha, (embedding IS NOT NULL) "
                            "FROM chunks WHERE company_code=?", [code]).fetchall()}
    need_vectors = ec is not None
    to_embed, to_delete, backfill = diff_chunks(new_chunks, existing, need_vectors)
    for cid in to_delete:
        con.execute("DELETE FROM chunks WHERE chunk_id=?", [cid])

    stats = {"total": len(new_chunks), "embedded": 0, "reused": 0,
             "backfilled": 0, "deleted": len(to_delete), "vector_ok": False}

    def _write(chunk: dict, emb):
        con.execute("DELETE FROM chunks WHERE chunk_id=?", [chunk["chunk_id"]])
        con.execute("INSERT INTO chunks VALUES (?,?,?,?,?,?,?,?,?,now())",
          [chunk["chunk_id"], code, chunk["kind"], chunk["entity_id"], chunk["text"],
           chunk["seg"], chunk["text_sha"], emb, ec.model if (ec and emb) else None])

    # 1) 新增/变更块：写文本 + 向量（有 embed 能力时）
    if to_embed:
        vecs = None
        if ec is not None:
            try:
                vecs = ec.embed_passages([c["text"] for c in to_embed])
                stats["vector_ok"] = True
            except TeiError as e:
                _log(con, code, "embed", "error", str(e)[:200])
                vecs = None
        for idx, c in enumerate(to_embed):
            emb = vecs[idx] if vecs else None
            _write(c, emb)
            if emb:
                stats["embedded"] += 1
    stats["reused"] = len(new_chunks) - len(to_embed) - len(backfill)

    # 2) 文本未变但缺向量：补向量（backfill），避免 --no-embed 后再带 embed 仍不补的缺陷
    if backfill and ec is not None:
        try:
            bvecs = ec.embed_passages([by_id[cid]["text"] for cid in backfill])
            for cid, emb in zip(backfill, bvecs):
                con.execute("UPDATE chunks SET embedding=?, model=? WHERE chunk_id=?",
                            [emb, ec.model, cid])
                stats["backfilled"] += 1
            stats["vector_ok"] = True
        except TeiError as e:
            _log(con, code, "backfill", "error", str(e)[:200])

    if ec is not None:
        n_missing = con.execute("SELECT count(*) FROM chunks WHERE company_code=? AND embedding IS NULL", [code]).fetchone()[0]
        stats["vector_ok"] = (n_missing == 0)
    status = "done" if stats["vector_ok"] else ("partial" if ec else "no_embed")
    con.execute("UPDATE documents SET embed_status=? WHERE company_code=?", [status, code])
    return stats


def build_hnsw(con) -> None:
    """HNSW 索引（命名！DuckDB 要求）。已有则重建。"""
    try:
        con.execute("DROP INDEX IF EXISTS chunks_hnsw")
    except Exception:
        pass
    con.execute("CREATE INDEX chunks_hnsw ON chunks USING HNSW (embedding) WITH (metric='cosine')")


def ingest_dossier(con, dossier: dict, code: str, do_embed: bool = True,
                   report_path: str | None = None) -> dict:
    """服务端可 import 的入库核心：校验由调用方完成，此处只做「拆表 + 索引 + HNSW」。
    与 run() 共享同一序列；run() 负责开连接，服务端传入写连接。"""
    init_db(con)
    load_dossier(con, dossier, code, report_path)
    ec = EmbedClient() if do_embed else None
    stats = sync_chunks(con, dossier, code, ec)
    rebuild_fts(con)
    nvec = con.execute("SELECT count(*) FROM chunks WHERE embedding IS NOT NULL").fetchone()[0]
    if nvec > 0:
        build_hnsw(con)
    stats["doc_vectors"] = nvec
    _log(con, code, "etl", "ok", json.dumps(stats, ensure_ascii=False))
    return stats


def run(dossier_path: Path, code: str, db: Path, do_embed: bool, report_path: str | None):
    dossier = json.load(open(dossier_path, encoding="utf-8"))
    con = duckdb.connect(str(db))
    try:
        stats = ingest_dossier(con, dossier, code, do_embed, report_path)
        print(f"[OK] {code}  chunks={stats['total']} embedded={stats['embedded']} "
              f"reused={stats['reused']} deleted={stats['deleted']} vectors={stats['doc_vectors']}")
    finally:
        con.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dossier", required=True)
    ap.add_argument("--code", required=True, help="如 600177.SH")
    ap.add_argument("--db", default="research.duckdb")
    ap.add_argument("--report", default=None)
    ap.add_argument("--no-embed", action="store_true")
    args = ap.parse_args()
    run(Path(args.dossier), args.code, Path(args.db), not args.no_embed, args.report)


if __name__ == "__main__":
    main()
