#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""eval_recall.py — 向量/混合检索 recall 评测。

用真实 bge-m3（TEI）把 chunks 嵌入，对一组带"标准答案"的关系/网络查询，
测 recall@k、MRR，并对比 纯FTS / 纯向量 / hybrid 三种模式。

查询集设计：覆盖横向（持股/控制/被投）与纵向（分板块/口径）两类网络问题。
gold 用 chunk 的 kind+关键词匹配判定（避免手标每条 id）。

用法：
  py -3 eval_recall.py --db research.duckdb --k 5
  py -3 eval_recall.py --db research.duckdb --k 5 --modes fts,vec,hybrid
"""
from __future__ import annotations

import argparse
import json
import math
import sys

import duckdb

from embed_client import EmbedClient, RerankClient, TeiError

# 评测集：query + 判定 gold 的规则（kind 限定 + 必须含的关键词）
# gold 判定：chunk.kind in kinds 且 text 含任一 must 关键词
EVAL_SET = [
    # 横向：持股/被投/绩效
    {"q": "格力电器持股比例", "kinds": {"relationship", "holding_profile"}, "must": ["格力"]},
    {"q": "雅戈尔持有哪些上市公司", "kinds": {"holding_profile", "section", "question"}, "must": ["宁波银行", "中信", "格力"]},
    {"q": "宁波银行的业绩和股价", "kinds": {"holding_profile", "section"}, "must": ["宁波银行"]},
    {"q": "中信股份和中信证券的区别", "kinds": {"relationship", "finding"}, "must": ["中信"]},
    {"q": "银泰百货收购金额", "kinds": {"relationship", "entity_summary", "section"}, "must": ["银泰"]},
    {"q": "林清轩什么时候入股的", "kinds": {"relationship", "holding_profile"}, "must": ["林清轩"]},
    # 横向：控制链/实控人
    {"q": "李如成怎么控制雅戈尔", "kinds": {"relationship", "section", "entity_summary", "finding"}, "must": ["李如成"]},
    {"q": "控股股东持股多少", "kinds": {"relationship", "finding", "section"}, "must": ["控股", "40.33"]},
    {"q": "雅戈尔集团和雅戈尔控股的关系", "kinds": {"relationship", "section", "entity_summary"}, "must": ["雅戈尔集团"]},
    # 纵向：板块/口径
    {"q": "雅戈尔利润主要来自哪里", "kinds": {"finding", "question", "summary"}, "must": ["投资", "利润"]},
    {"q": "地产板块是否亏损", "kinds": {"finding", "section", "question"}, "must": ["地产"]},
    {"q": "集团营收和上市公司营收的差别", "kinds": {"question", "finding", "section"}, "must": ["1812", "集团"]},
    {"q": "时尚板块为什么增收不增利", "kinds": {"finding", "section", "question"}, "must": ["时尚"]},
    {"q": "李寒穷什么时候接任董事长", "kinds": {"finding", "timeline", "section", "question"}, "must": ["李寒穷"]},
]


def is_gold(text: str, kind: str, kinds: set, must: list[str]) -> bool:
    if kind not in kinds:
        return False
    return any(m in text for m in must)


def _fts_ids(con, query, k):
    import jieba
    seg = " ".join(jieba.cut_for_search(query))
    try:
        return [r[0] for r in con.execute(
            """SELECT chunk_id FROM chunks
               WHERE fts_main_chunks.match_bm25(chunk_id,?) IS NOT NULL
               ORDER BY fts_main_chunks.match_bm25(chunk_id,?) DESC LIMIT ?""",
            [seg, seg, k]).fetchall()]
    except Exception:
        return []


def _vec_ids(con, qvec, k):
    return [r[0] for r in con.execute(
        """SELECT chunk_id FROM chunks WHERE embedding IS NOT NULL
           ORDER BY array_cosine_distance(embedding, ?::FLOAT[1024]) LIMIT ?""",
        [qvec, k]).fetchall()]


def _rrf(rank_lists, c=60):
    s = {}
    for ranks in rank_lists:
        for i, cid in enumerate(ranks):
            s[cid] = s.get(cid, 0.0) + 1.0 / (c + i + 1)
    return [cid for cid, _ in sorted(s.items(), key=lambda x: -x[1])]


def metrics(hit_flags):
    """hit_flags: list[bool]（每个 query 的 top-k 是否含 gold）。"""
    n = len(hit_flags)
    if n == 0:
        return 0.0, 0.0
    recall = sum(hit_flags) / n
    return recall, recall  # 单 gold 近似，MRR 用 rank 另算


def run(db, k, modes):
    con = duckdb.connect(str(db), read_only=True)
    try:
        con.execute("LOAD fts;")
        con.execute("LOAD vss;")
    except Exception:
        pass
    # 检查向量是否就绪
    has_vec = con.execute("SELECT count(*) FROM chunks WHERE embedding IS NOT NULL").fetchone()[0] > 0
    ec = EmbedClient()
    if not has_vec:
        print("⚠ 库里无向量：向量/hybrid 模式将不可用（先带 embed 跑 etl）")
    # 预取所有 chunk 元数据用于 gold 判定
    meta = {r[0]: (r[1], r[2]) for r in
            con.execute("SELECT chunk_id, kind, text FROM chunks").fetchall()}

    results = {}
    for mode in modes:
        if mode in ("vec", "hybrid", "rerank") and not has_vec:
            continue
        hits, mrrs = [], []
        for item in EVAL_SET:
            q = item["q"]
            fts_ids = _fts_ids(con, q, k) if mode in ("fts", "hybrid", "rerank") else []
            vec_ids = []
            if mode in ("vec", "hybrid", "rerank") and has_vec:
                try:
                    qv = ec.embed_query(q)
                    vec_ids = _vec_ids(con, qv, k)
                except TeiError as e:
                    print(f"  embed 失败 {q}: {e}")
            if mode == "fts":
                order = fts_ids
            elif mode == "vec":
                order = vec_ids
            elif mode == "hybrid":
                order = _rrf([fts_ids, vec_ids])[:k]
            else:  # rerank：扩大召回池→RRF→精排取k
                pool = max(k * 3, 20)
                fts_p = _fts_ids(con, q, pool)
                vec_p = []
                if has_vec:
                    try:
                        qv_p = ec.embed_query(q)
                        vec_p = _vec_ids(con, qv_p, pool)
                    except TeiError:
                        vec_p = vec_ids
                cand = _rrf([fts_p, vec_p])[:pool]
                try:
                    rc = RerankClient()
                    texts = [meta.get(cid, ("", ""))[1] for cid in cand]
                    rr = rc.rerank(q, texts, top_n=k)
                    order = [cand[it["index"]] for it in rr]
                except TeiError:
                    order = cand[:k]
            # 计算 gold 是否命中 + 最佳 rank
            gold_pos = None
            for pos, cid in enumerate(order):
                kind, text = meta.get(cid, ("", ""))
                if is_gold(text, kind, item["kinds"], item["must"]):
                    gold_pos = pos
                    break
            hits.append(gold_pos is not None)
            mrrs.append(1.0 / (gold_pos + 1) if gold_pos is not None else 0.0)
        results[mode] = {
            "recall@k": sum(hits) / len(hits),
            "mrr": sum(mrrs) / len(mrrs),
            "hits": sum(hits), "n": len(hits),
        }
    con.close()
    return results, has_vec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="research.duckdb")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--modes", default="fts,vec,hybrid,rerank")
    args = ap.parse_args()
    modes = args.modes.split(",")
    res, has_vec = run(args.db, args.k, modes)
    print(f"\n=== Recall 评测 (k={args.k}, has_vector={has_vec}) ===")
    print(f"{'mode':10} {'recall@k':>10} {'MRR':>8} {'hits':>8}")
    for m, r in res.items():
        print(f"{m:10} {r['recall@k']:>10.3f} {r['mrr']:>8.3f} {r['hits']:>4}/{r['n']}")


if __name__ == "__main__":
    main()
