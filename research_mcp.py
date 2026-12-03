#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""research_mcp.py — 只读检索 MCP 服务（DESIGN.md §4）。

工具：
  search(query, kind?, company?, k?)    hybrid：FTS ∪ 向量 → RRF 融合（无向量时退化为 FTS）
  get_company(code)                     该司完整结构化档案
  get_entity(name)                      主体跨记录（按名字模糊）
  list_companies(q?)                    公司清单 + 关键指标
  similar(code, k)                      相似公司（向量；无向量则不可用）

传输：streamable-http，路径 /mcp（与 dsh 现有 mcp-* 一致）。
数据库只读打开；向量查询在无 embedding 时自动跳过。

启动：
  py -3 research_mcp.py --db research.duckdb --host 0.0.0.0 --port 8790
环境：
  RESEARCH_DB  默认 research.duckdb
"""
from __future__ import annotations

import argparse
import os
import threading
from pathlib import Path

import duckdb
from mcp.server.mcpserver import MCPServer

DB_PATH = os.environ.get("RESEARCH_DB", "research.duckdb")
mcp = MCPServer(name="research", instructions="A股公司调查档案库只读检索（事实层+FTS+向量）")

_local = threading.local()


def con() -> duckdb.DuckDBPyConnection:
    """每线程一个只读连接（DuckDB 连接非线程安全；MCP 并发请求会跨线程）。"""
    c = getattr(_local, "con", None)
    if c is None:
        c = duckdb.connect(DB_PATH, read_only=True)
        for ext in ("fts", "vss"):
            try:
                c.execute(f"LOAD {ext};")
            except Exception:
                pass
        _local.con = c
    return c


def _has_vectors() -> bool:
    try:
        return con().execute(
            "SELECT count(*) FROM chunks WHERE embedding IS NOT NULL").fetchone()[0] > 0
    except Exception:
        return False


def _seg_query(query: str) -> str:
    """查询侧也要 jieba 分词，否则 FTS 把整句当一个词（与入库 seg 列口径一致）。"""
    try:
        import jieba
        toks = [t for t in jieba.cut_for_search(query) if t.strip()]
        return " ".join(toks) if toks else query
    except Exception:
        return query


def _fts_chunks(query: str, where: str, params: list, k: int) -> list[tuple]:
    """FTS 检索：DuckDB match_bm25 分数越高越相关，按 DESC 排序取 top-k。
    注意参数顺序：WHERE 占位符在前，ORDER BY 占位符在 where 参数之后。"""
    seg = _seg_query(query)
    sql = f"""SELECT chunk_id, company_code, kind, entity_id, text
      FROM chunks
      WHERE fts_main_chunks.match_bm25(chunk_id, ?) IS NOT NULL {where}
      ORDER BY fts_main_chunks.match_bm25(chunk_id, ?) DESC
      LIMIT ?"""
    try:
        return con().execute(sql, [seg] + params + [seg, k]).fetchall()
    except Exception:
        # FTS 索引缺失时退化为 LIKE
        sql = f"""SELECT chunk_id, company_code, kind, entity_id, text
          FROM chunks WHERE text LIKE ? {where} LIMIT ?"""
        return con().execute(sql, [f"%{query}%"] + params + [k]).fetchall()


def _vec_chunks(qvec: list[float], where: str, params: list, k: int) -> list[tuple]:
    sql = f"""SELECT chunk_id, company_code, kind, entity_id, text,
        array_cosine_distance(embedding, ?::FLOAT[1024]) AS d
      FROM chunks WHERE embedding IS NOT NULL {where}
      ORDER BY d LIMIT ?"""
    return con().execute(sql, [qvec] + params + [k]).fetchall()


def _rrf(rank_lists: list[list[str]], k_const: int = 60) -> dict[str, float]:
    """Reciprocal Rank Fusion：多路排序列表 → {id: score}。"""
    scores: dict[str, float] = {}
    for ranks in rank_lists:
        for rank, cid in enumerate(ranks):
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k_const + rank + 1)
    return scores


@mcp.tool()
def search(query: str, kind: str = "", company: str = "", k: int = 8, rerank: bool = True) -> dict:
    """检索公司调查档案。query 自然语言或关键词；kind 限定块类型
    (summary/finding/question/entity_summary/section)；company 限定 6 位代码。
    rerank=True 时对候选做 bge-reranker 精排（需 :8081 服务），失败自动降级为 RRF。"""
    k = max(1, min(k, 50))
    where, params = "", []
    if kind:
        where += " AND kind = ?"; params.append(kind)
    if company:
        where += " AND company_code LIKE ?"; params.append(f"{company}%")

    # 召回阶段：扩大候选池（向量/RRF 各取 max(k*3,20)），供精排
    pool = max(k * 3, 20)
    fts_rows = _fts_chunks(query, where, params, pool)
    fts_ids = [r[0] for r in fts_rows]
    vec_rows, vec_ids = [], []
    used_vec = False
    if _has_vectors():
        try:
            from embed_client import EmbedClient
            qv = EmbedClient().embed_query(query)
            vec_rows = _vec_chunks(qv, where, params, pool)
            vec_ids = [r[0] for r in vec_rows]
            used_vec = True
        except Exception:
            used_vec = False

    # 融合：有向量则 RRF，否则纯 FTS
    if used_vec:
        scores = _rrf([fts_ids, vec_ids])
        order = sorted(scores, key=scores.get, reverse=True)[:pool]
    else:
        order = fts_ids[:pool]

    rowmap = {}
    for r in fts_rows + vec_rows:
        rowmap.setdefault(r[0], r)
    cand = [(cid, rowmap[cid]) for cid in order if cid in rowmap]

    # 精排阶段：bge-reranker 对候选重打分；失败降级为原序
    mode = "hybrid" if used_vec else "fts"
    if rerank and cand:
        try:
            from embed_client import RerankClient
            rc = RerankClient()
            texts = [r[4] for _, r in cand]
            rr = rc.rerank(query, texts, top_n=k)
            reranked = []
            for item in rr:
                cid, r = cand[item["index"]]
                reranked.append({"chunk_id": cid, "company_code": r[1], "kind": r[2],
                                 "entity_id": r[3], "text": r[4], "score": round(item["score"], 4)})
            mode += "+rerank"
            return {"query": query, "mode": mode, "count": len(reranked), "results": reranked}
        except Exception:
            pass  # 降级

    results = [{"chunk_id": cid, "company_code": r[1], "kind": r[2],
                "entity_id": r[3], "text": r[4]} for cid, r in cand[:k]]
    return {"query": query, "mode": mode, "count": len(results), "results": results}


@mcp.tool()
def search_by_company(query: str, k: int = 5, per_company: int = 2) -> dict:
    """公司级检索：按公司聚合而非文本块混排。回答"哪几家公司与 query 最相关"，
    每家返回最佳证据 + 命中块数。用于多公司库（如"参股券商"同时命中雅戈尔/吉林敖东）时区分。
    k=返回公司数；per_company=每家公司附证据条数。"""
    k = max(1, min(k, 20))
    pool = max(k * 6, 30)
    fts_rows = _fts_chunks(query, "", [], pool)
    fts_ids = [r[0] for r in fts_rows]
    vec_rows, vec_ids, used_vec = [], [], False
    if _has_vectors():
        try:
            from embed_client import EmbedClient
            qv = EmbedClient().embed_query(query)
            vec_rows = _vec_chunks(qv, "", [], pool)
            vec_ids = [r[0] for r in vec_rows]
            used_vec = True
        except Exception:
            used_vec = False
    order = sorted(_rrf([fts_ids, vec_ids]), key=_rrf([fts_ids, vec_ids]).get, reverse=True)[:pool] \
        if used_vec else fts_ids[:pool]
    rowmap = {}
    for r in fts_rows + vec_rows:
        rowmap.setdefault(r[0], r)
    cand = [(cid, rowmap[cid]) for cid in order if cid in rowmap]

    # rerank 全部候选，得到 chunk 级分数
    scored = []
    mode = "hybrid" if used_vec else "fts"
    if cand:
        try:
            from embed_client import RerankClient
            rc = RerankClient()
            rr = rc.rerank(query, [r[4] for _, r in cand], top_n=len(cand))
            scored = [(item["score"], cand[item["index"]][0], cand[item["index"]][1]) for item in rr]
            mode += "+rerank"
        except Exception:
            scored = [(0.0, cid, r) for cid, r in cand]
    else:
        scored = [(0.0, cid, r) for cid, r in cand]

    # 按公司聚合：最佳分 + 命中块数 + 每司 top 证据
    from collections import defaultdict
    agg = defaultdict(lambda: {"best": 0.0, "hits": 0, "evidence": [], "title": ""})
    for score, cid, r in scored:
        cc = r[1]
        a = agg[cc]
        a["hits"] += 1
        if score > a["best"]:
            a["best"] = score
        a["evidence"].append({"score": round(score, 4), "kind": r[2], "text": r[4][:200]})
    # 取每家最高分的 per_company 条证据
    companies = []
    for cc, a in sorted(agg.items(), key=lambda x: -x[1]["best"])[:k]:
        ev = sorted(a["evidence"], key=lambda x: -x["score"])[:per_company]
        title = con().execute("SELECT title FROM documents WHERE company_code=?", [cc]).fetchone()
        companies.append({
            "company_code": cc,
            "title": title[0] if title else cc,
            "best_score": round(a["best"], 4),
            "matched_chunks": a["hits"],
            "evidence": ev,
        })
    return {"query": query, "mode": mode, "company_count": len(companies), "companies": companies}


@mcp.tool()
def get_company(code: str) -> dict:
    """按 6 位代码取一家公司的完整结构化档案（摘要/核心问题/判断/关键关系/指标）。"""
    code_like = f"{code}%"
    doc = con().execute(
        "SELECT company_code, title, summary, as_of, embed_status FROM documents WHERE company_code LIKE ?",
        [code_like]).fetchone()
    if not doc:
        return {"found": False, "code": code}
    cc = doc[0]
    qs = con().execute("SELECT question, answer FROM questions WHERE company_code=? ORDER BY question_id", [cc]).fetchall()
    fs = con().execute("SELECT title, text FROM findings WHERE company_code=? ORDER BY finding_id", [cc]).fetchall()
    ms = con().execute("SELECT label, value, detail FROM metrics WHERE company_code=? ORDER BY seq", [cc]).fetchall()
    rels = con().execute("""SELECT from_id, to_id, type, label, percent FROM relationships
        WHERE company_code=? ORDER BY rel_id""", [cc]).fetchall()
    return {
        "found": True, "company_code": cc, "title": doc[1], "as_of": str(doc[3]),
        "summary": doc[2],
        "questions": [{"q": q, "a": a} for q, a in qs],
        "findings": [{"title": t, "text": x} for t, x in fs],
        "metrics": [{"label": l, "value": v, "detail": d} for l, v, d in ms],
        "relationships": [{"from": f, "to": t, "type": ty, "label": lb, "percent": p}
                          for f, t, ty, lb, p in rels],
    }


@mcp.tool()
def get_entity(name: str) -> dict:
    """按名字（模糊）查主体，返回其在各公司档案中的记录。"""
    rows = con().execute("""SELECT company_code, entity_id, name, type, summary
        FROM entities WHERE name LIKE ? OR short_name LIKE ? LIMIT 20""",
        [f"%{name}%", f"%{name}%"]).fetchall()
    return {"name": name, "count": len(rows),
            "results": [{"company_code": c, "entity_id": e, "name": n, "type": t, "summary": s}
                        for c, e, n, t, s in rows]}


@mcp.tool()
def list_companies(q: str = "") -> dict:
    """列出已建档公司；q 可选关键词过滤（名称/摘要）。"""
    if q:
        rows = con().execute("""SELECT company_code, title, as_of FROM documents
            WHERE title LIKE ? OR summary LIKE ? ORDER BY company_code""",
            [f"%{q}%", f"%{q}%"]).fetchall()
    else:
        rows = con().execute("SELECT company_code, title, as_of FROM documents ORDER BY company_code").fetchall()
    return {"count": len(rows),
            "companies": [{"code": c, "title": t, "as_of": str(a)} for c, t, a in rows]}


@mcp.tool()
def similar(code: str, k: int = 5) -> dict:
    """找与某公司相似的其它公司（基于 summary 向量）。需已建向量。"""
    if not _has_vectors():
        return {"available": False, "reason": "尚未建立向量（先启动 TEI 并跑 etl 带 embed）"}
    row = con().execute("""SELECT embedding FROM chunks
        WHERE company_code LIKE ? AND kind='summary' AND embedding IS NOT NULL LIMIT 1""",
        [f"{code}%"]).fetchone()
    if not row:
        return {"available": False, "reason": f"{code} 无 summary 向量"}
    vec = row[0]
    rows = con().execute("""SELECT company_code, array_cosine_distance(embedding, ?::FLOAT[1024]) d
        FROM chunks WHERE kind='summary' AND embedding IS NOT NULL AND company_code NOT LIKE ?
        ORDER BY d LIMIT ?""", [vec, f"{code}%", k]).fetchall()
    return {"available": True, "code": code,
            "similar": [{"code": c, "distance": round(float(d), 4)} for c, d in rows]}


def main():
    global DB_PATH
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_PATH)
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8790)
    ap.add_argument("--transport", default="streamable-http", choices=["streamable-http", "stdio", "sse"])
    args = ap.parse_args()
    DB_PATH = args.db
    if not Path(DB_PATH).exists():
        raise SystemExit(f"数据库不存在: {DB_PATH}")
    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host=args.host, port=args.port, streamable_http_path="/mcp")


if __name__ == "__main__":
    main()
