#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""chunk_builder.py — 从 dossier.json 抽取可检索块（chunks）。

对应 DESIGN.md §3.2 分块策略。产出纯 Python 结构，不依赖 DuckDB，
便于单测与复用；入库（写 chunks 表 + 向量）由 etl.py 负责。

每个 chunk：
    chunk_id     '{company_code}:{kind}:{seq}'
    company_code 6 位代码（含 .SH/.SZ 后缀前 6 位；调用方传）
    kind         summary/finding/question/entity_summary/section
    entity_id    可选
    text         被 embed 的原文
    text_sha     text 的 sha256（增量判断用）
    seg          供 FTS 的中文预分词（jieba；缺失时退化为原文）
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

try:
    import jieba  # 可选；无则 seg=text
    _HAS_JIEBA = True
except Exception:  # noqa: BLE001
    _HAS_JIEBA = False


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _seg(text: str) -> str:
    if _HAS_JIEBA:
        return " ".join(jieba.cut_for_search(text))
    return text


def _emit(chunks: list[dict], company_code: str, kind: str, seq: int, text: str,
          entity_id: str | None = None) -> None:
    text = (text or "").strip()
    if not text:
        return
    chunks.append({
        "chunk_id": f"{company_code}:{kind}:{seq}",
        "company_code": company_code,
        "kind": kind,
        "entity_id": entity_id,
        "text": text,
        "text_sha": _sha(text),
        "seg": _seg(text),
    })


def build_chunks(dossier: dict, company_code: str) -> list[dict]:
    """按 DESIGN §3.2 策略抽取。返回 chunk 列表（已去空、带 sha/seg）。"""
    chunks: list[dict] = []
    meta = dossier.get("meta", {})

    # 1. 公司级摘要（1 块）
    _emit(chunks, company_code, "summary", 0,
          "。".join(x for x in [meta.get("title", ""), meta.get("summary", "")] if x))

    # 2. findings（每条 1 块）
    for i, f in enumerate(dossier.get("findings", [])):
        _emit(chunks, company_code, "finding", i, f"{f.get('title','')}。{f.get('text','')}")

    # 3. questions（问题+答案，最重要）
    for i, q in enumerate(dossier.get("questions", [])):
        _emit(chunks, company_code, "question", i,
              f"问：{q.get('question','')}\n答：{q.get('answer','')}")

    # 4. 核心实体摘要（entity.summary）；institution 走第 7 步的 holding_profile，此处跳过避免重复
    core = set(meta.get("core_ids", []))
    seq = 0
    for e in dossier.get("entities", []):
        if core and e.get("id") not in core:
            continue
        if e.get("type") == "institution":
            continue
        name = e.get("short_name") or e.get("name", "")
        text = f"{name}（{e.get('type','')}）。{e.get('summary','')}"
        _emit(chunks, company_code, "entity_summary", seq, text, entity_id=e.get("id"))
        seq += 1

    # 5. sections.blocks（每 block 1 块）
    seq = 0
    for s in dossier.get("sections", []):
        for b in s.get("blocks", []):
            text = f"[{s.get('title','')}] {b.get('title','')}。{b.get('text','')}"
            _emit(chunks, company_code, "section", seq, text)
            seq += 1

    # 6. relationships（每条关系一句自然语言，带两端名称——解决网络关系检索）
    id2name = {}
    for e in dossier.get("entities", []):
        id2name[e.get("id")] = e.get("short_name") or e.get("name") or e.get("id", "")
    for i, r in enumerate(dossier.get("relationships", [])):
        a = id2name.get(r.get("from"), r.get("from", ""))
        b = id2name.get(r.get("to"), r.get("to", ""))
        status = "（已退出/历史）" if r.get("status") == "historical" else ""
        label = r.get("label", "")
        # label 通常已含比例，避免再拼 percent 造成重复
        text = f"关系：{a} 对 {b} —— {label}{status}。类型 {r.get('type','')}。"
        if r.get("detail"):
            text += f"{r['detail']}"
        _emit(chunks, company_code, "relationship", i, text,
              entity_id=r.get("from"))

    # 7. 被投/关联上市公司档案块（持股+绩效，解决"XX持股比例/绩效"类检索）
    #    entity.fields 已含 持股/2025业绩/股息率 等结构化字段
    for i, e in enumerate(dossier.get("entities", [])):
        if e.get("type") != "institution":
            continue
        name = e.get("short_name") or e.get("name", "")
        parts = [f"{name}（{e.get('type','')}，{e.get('status','')}）"]
        if e.get("summary"):
            parts.append(e["summary"])
        flds = e.get("fields") or []
        if flds:
            kv = "；".join(f"{f.get('label','')}={f.get('value','')}" for f in flds)
            parts.append(f"字段：{kv}")
        _emit(chunks, company_code, "holding_profile", i, "。".join(parts), entity_id=e.get("id"))

    return chunks


def diff_chunks(new_chunks: list[dict], existing: dict[str, dict],
                need_vectors: bool = False) -> tuple[list[dict], list[str], list[str]]:
    """增量：返回 (需 embed 的块, 需删除的 chunk_id, 需补向量但文本未变的 chunk_id)。

    existing: {chunk_id: {"sha": text_sha, "has_emb": bool}}（来自 DuckDB chunks 表）。
    - 新增或 sha 变化 → 需 embed（to_embed）
    - sha 相同但缺向量，且 need_vectors=True → 需补向量（backfill），不必重写文本
    - existing 有但新集合没有 → 需删除
    """
    existing_ids = set(existing)
    to_embed, backfill, seen = [], [], set()
    for c in new_chunks:
        seen.add(c["chunk_id"])
        prev = existing.get(c["chunk_id"])
        if prev is None or prev.get("sha") != c["text_sha"]:
            to_embed.append(c)
        elif need_vectors and not prev.get("has_emb", False):
            backfill.append(c["chunk_id"])
    to_delete = list(existing_ids - seen)
    return to_embed, to_delete, backfill


if __name__ == "__main__":
    import sys
    p = Path(sys.argv[1] if len(sys.argv) > 1 else
             r"C:\githubprogram\dossier-lake\companies\600177\dossier.json")
    d = json.load(open(p, encoding="utf-8"))
    cs = build_chunks(d, "600177.SH")
    print(f"dossier: {p.name}")
    print(f"chunks: {len(cs)}  (jieba={_HAS_JIEBA})")
    from collections import Counter
    print("by kind:", dict(Counter(c["kind"] for c in cs)))
    print("\n--- sample question chunk ---")
    q = next((c for c in cs if c["kind"] == "question"), None)
    if q:
        print(q["chunk_id"], "|", q["text"][:100].replace("\n", " "))
        print("seg:", q["seg"][:80])
