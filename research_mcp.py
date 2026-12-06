#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""research_mcp.py — 检索 + 写路径 + 数据源聚合 MCP 服务（DESIGN.md §4）。

**唯一 MCP 入口**：agent 只连本服务（:8790/mcp），所有检索/入库/数据源工具经此出口。
数据源工具按需暴露（discover/call 元工具），不进 tools/list，省 agent 的 schema token。

工具（核心，直连）：
  search(query, kind?, company?, k?)    hybrid：FTS ∪ 向量 → RRF 融合（无向量时退化为 FTS）
  multi_search(query, k)                查询改写(实体+关系类型多路) → 各路 hybrid+rerank → RRF 融合
  answer(query, k)                      RAG：多路召回→拼上下文→LLM 生成带 [C#] 引用的答案
  get_company(code)                     该司完整结构化档案
  get_entity(name)                      主体跨记录（按名字模糊）
  list_companies(q?)                    公司清单 + 关键指标
  similar(code, k)                      相似公司（向量；无向量则不可用）

工具（写，默认关闭，MCP_ENABLE_WRITE=1 开启）：
  submit_dossier(code, dossier_json)    服务端校验→入库→索引（P6 最小闭环，见 DESIGN.md §4.4/§5.4）

工具（数据源聚合，按需）：
  discover(query)                       按能力发现数据源工具（返回 name/用途/参数签名，不含完整 schema）
  call(tool, args_json)                 执行 discover 返回的任一数据源工具
  注册表 TOOL_REGISTRY：search_web(CCTV) / enterprise_query(企查查·快查) /
    tdx_query(通达信实时) / gupiao_query(NAS 行情 API) / market_query(本地库) /
    render_report(HTML) / context7(库文档) / deepwiki(GitHub wiki)

传输：streamable-http，路径 /mcp（与 dsh 现有 mcp-* 一致）。
数据库连接：检索线程每线程一个只读连接；写工具独占使用进程内写连接（单写者收敛）。

启动：
  py -3 research_mcp.py --db research.duckdb --host 0.0.0.0 --port 8790
环境：
  RESEARCH_DB     默认 research.duckdb
  MCP_AUTH_TOKENS 可选，Bearer 鉴权：'token' 或 'name:token,name2:token2'，逗号分隔多客户端；
                  未设置=不鉴权（仅限内网）。服务端只存 sha256 哈希，常量时间比较。
  MCP_PUBLIC_URL  可选，本服务的对外完整地址（默认 http://127.0.0.1:8790/mcp）。
                  启用鉴权时令牌绑定该地址（resource），部署到域名后必须改成公网 https 地址。
  MCP_ENABLE_WRITE 可选，=1 时注册 submit_dossier 写工具（默认 0 关闭）。
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import threading
import urllib.error
import urllib.request
from pathlib import Path

import duckdb
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer

from etl import ingest_dossier
from validate_dossier import validate_dossier
from agent_tools import enterprise_query as _entq
from agent_tools import gupiao_query as _gpq
from agent_tools import market_query as _mktq
from agent_tools import render_report_html as _render_html
from agent_tools import search_web as _search_web
from agent_tools import tdx_query as _tdxq
from agent_tools import context7_query as _ctx7
from agent_tools import deepwiki_query as _dwiki
from agent_tools import cninfo_query as _cninfo
from agent_tools import sec_edgar as _sec
from agent_tools import fund_query as _fundq
from agent_tools import aqc_query as _aqc
from agent_tools import fengniao_query as _fnq
from agent_tools import cha88_query as _cha88

DB_PATH = os.environ.get("RESEARCH_DB", "research.duckdb")
MCP_ENABLE_WRITE = os.environ.get("MCP_ENABLE_WRITE", "0") == "1"


def _auth_config():
    raw = os.environ.get("MCP_AUTH_TOKENS", "").strip()
    if not raw:
        return None, None
    public_url = os.environ.get("MCP_PUBLIC_URL", "http://127.0.0.1:8790/mcp").rstrip("/")
    entries: dict[str, str] = {}
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        name, sep, token = item.partition(":")
        if not sep:
            name, token = "default", item
        entries[hashlib.sha256(token.encode()).hexdigest()] = name

    class _HashTokenVerifier(TokenVerifier):
        async def verify_token(self, token: str) -> AccessToken | None:
            th = hashlib.sha256(token.encode()).hexdigest()
            for h, name in entries.items():
                if hmac.compare_digest(h, th):
                    return AccessToken(token=token, client_id=name, scopes=["read"],
                                       resource=public_url)
            return None

    settings = AuthSettings(issuer_url=public_url, resource_server_url=public_url)
    return _HashTokenVerifier(), settings


_verifier, _auth = _auth_config()
mcp = MCPServer(name="research", instructions="A股公司调查档案库只读检索（事实层+FTS+向量）",
                token_verifier=_verifier, auth=_auth)

_local = threading.local()


def con() -> duckdb.DuckDBPyConnection:
    """每线程一个只读连接（DuckDB 连接非线程安全；多进程并发读须全部只读）。
    写路径 submit_dossier 单独开读写连接（单写者，与读互斥）。"""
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


# ── RAG：查询改写 + 多路召回 + 带引用答案 ─────────────────────────────
_LLM_BASE = (os.environ.get("LLM_BASE_URL") or os.environ.get("AI_BASE_URL") or "").rstrip("/")
_LLM_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("AI_API_KEY") or ""
_LLM_MODEL = os.environ.get("LLM_MODEL") or os.environ.get("AI_MODEL") or "deepseek-chat"

_REL_TYPES = {
    "持股": ("持股", "持有", "参股", "股权"),
    "控股": ("控股", "控制", "实控", "实际控制人", "控制权"),
    "股东": ("股东", "十大股东", "大股东"),
    "子公司": ("子公司", "控股子公司"),
    "交叉持股": ("交叉持股", "互持"),
    "投资平台": ("平台", "基金", "投资公司", "创投"),
}
_STOP = {"哪些", "什么", "多少", "是否", "如何", "请问", "有关", "相关", "情况",
         "公司", "股票", "股份", "的了", "吗", "呢", "？", "?", "，", "、", "。"}


def _rewrite(query: str) -> list[str]:
    """长问句拆成 原问 + 关系类型扩展 + 实体/关键词 多路子查询（去重保序）。"""
    subs = [query]
    for typ, kws in _REL_TYPES.items():
        if any(w in query for w in kws):
            subs.append(f"{query} {typ}")
    try:
        import jieba
        toks = [t for t in jieba.cut_for_search(query) if len(t) >= 2 and t not in _STOP]
        if toks:
            subs.append(" ".join(toks))
    except Exception:
        pass
    seen, out = set(), []
    for s in subs:
        s = s.strip()
        if s and s not in seen:
            seen.add(s); out.append(s)
    return out[:5]


def multi_search_core(query: str, k: int) -> tuple[list[dict], list[str]]:
    """多路召回：各子查询走 hybrid+rerank，再按 chunk_id 做 RRF 融合。"""
    subs = _rewrite(query)
    orders, rowmap = [], {}
    for q in subs:
        try:
            r = search(q, k=k)
        except Exception:
            continue
        ids = [x["chunk_id"] for x in r.get("results", [])]
        orders.append(ids)
        for x in r.get("results", []):
            rowmap.setdefault(x["chunk_id"], x)
    if not rowmap:
        return [], subs
    sc = _rrf(orders)
    order = sorted(sc, key=sc.get, reverse=True)[:k]
    return [rowmap[c] for c in order if c in rowmap], subs


@mcp.tool()
def multi_search(query: str, k: int = 8) -> dict:
    """查询改写 + 多路召回：把长问句拆成「实体 + 关系类型」多路子查询，
    各走 hybrid+rerank 召回后 RRF 融合，返回 merged 结果与 used_queries。"""
    k = max(1, min(k, 30))
    merged, subs = multi_search_core(query, k)
    return {"query": query, "mode": "multi-route", "used_queries": subs,
            "count": len(merged), "results": merged}


_ANSWER_SYS = (
    "你是资本关系档案检索助手。严格只依据用户提供的[片段]回答，不得推测、不得引入片段外知识，"
    "不得给出买卖点/涨跌预测/目标价等任何猜测。每条论断后用 [C#] 标注引用来源；"
    "若片段不足以回答，明确回复『档案未收录』，不要编造。回答用中文、简洁、只讲关系事实（谁持谁/控股/股东/被投）。"
)


def _llm_answer(query: str, context: str) -> str | None:
    """调用 OpenAI 兼容 LLM 生成带引用答案；未配置或失败返回 None。"""
    if not (_LLM_BASE and _LLM_KEY):
        return None
    url = _LLM_BASE + "/chat/completions"
    body = {
        "model": _LLM_MODEL, "temperature": 0.0,
        "messages": [
            {"role": "system", "content": _ANSWER_SYS},
            {"role": "user", "content": f"问题：{query}\n\n档案片段：\n{context}"},
        ],
    }
    headers = {"Content-Type": "application/json",
               "Authorization": "Bearer " + _LLM_KEY}
    try:
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers)
        with urllib.request.urlopen(req, timeout=90) as resp:
            j = json.loads(resp.read().decode("utf-8"))
            return (j["choices"][0]["message"]["content"] or "").strip() or None
    except Exception:
        return None


@mcp.tool()
def answer(query: str, k: int = 6) -> dict:
    """基于档案的 RAG 问答：多路召回(查询改写∪FTS∪向量∪精排) → 拼上下文 →
    LLM 生成带 [C#] 引用的答案（严格只依据档案、禁止猜测）。
    未配置 LLM 时降级为『带引用的抽取式证据』。返回 answer / citations / used_queries / mode。"""
    k = max(1, min(k, 12))
    merged, subs = multi_search_core(query, k)
    if not merged:
        return {"query": query, "mode": "empty", "answer": "档案未收录与该问题相关的记录。",
                "citations": [], "used_queries": subs}
    ctx_lines, cites = [], []
    for i, x in enumerate(merged, 1):
        tag = f"C{i}"
        ctx_lines.append(f"[{tag}] ({x['company_code']}/{x['kind']}) {x['text']}")
        cites.append({"tag": tag, "chunk_id": x["chunk_id"], "company_code": x["company_code"],
                      "kind": x["kind"], "excerpt": x["text"][:160]})
    context = "\n".join(ctx_lines)
    ans = _llm_answer(query, context)
    mode = "llm" if ans else "extractive"
    if not ans:
        ans = ("【抽取式·未配置LLM】以下为档案原文证据，未生成推断，请据 [C#] 自行判读：\n" + context)
    return {"query": query, "mode": mode, "answer": ans, "citations": cites, "used_queries": subs}


WRITE_LOCK = threading.Lock()


def _norm_code(code: str) -> str:
    """入参 code 规范化为带交易所后缀的 company_code（与 build_db.code_of 同规则）。
    已是 'XXXX.SH/.SZ/.BJ' 形态原样返回；6 位裸码按首数字补后缀；其他原样放行。"""
    c = code.strip()
    if "." in c:
        return c
    if len(c) == 6 and c.isdigit():
        return f"{c}.SH" if c[0] in ("6", "9") else (f"{c}.SZ" if c[0] in ("0", "2", "3") else f"{c}.BJ")
    return c


@mcp.tool()
def submit_dossier(code: str, dossier_json: str) -> dict:
    """服务端写入（P6）：校验 dossier → 拆表入库 → 重建 FTS/HNSW 索引。
    幂等：同 code 重复提交走 INSERT OR REPLACE + 向量增量，无害。
    code 支持 6 位裸码（自动补 .SH/.SZ/.BJ）或带后缀形态。
    MCP_ENABLE_WRITE=0（默认）时工具始终在列表可见但调用返回 disabled；
    =1 时执行写入。返回 ok/errors/warnings/stats。"""
    if not MCP_ENABLE_WRITE:
        return {"ok": False, "stage": "disabled", "errors": [{"code": "write_disabled",
                "path": "$", "message": "MCP_ENABLE_WRITE 未开启，写工具未注册"}]}
    code = _norm_code(code)
    try:
        dossier = json.loads(dossier_json)
    except json.JSONDecodeError as exc:
        return {"ok": False, "stage": "parse", "errors": [{"code": "bad_json", "path": "$",
                "message": f"JSON 解析失败: {exc}"}]}
    if not isinstance(dossier, dict):
        return {"ok": False, "stage": "parse", "errors": [{"code": "bad_type", "path": "$",
                "message": "dossier_json 根必须是对象"}]}
    report = validate_dossier(dossier, base_dir=".")
    if not report["ok"]:
        return {"ok": False, "stage": "validate",
                "errors": report["errors"], "warnings": report["warnings"],
                "counts": report["counts"]}
    try:
        with WRITE_LOCK:
            c = duckdb.connect(DB_PATH)
            try:
                stats = ingest_dossier(c, dossier, code, do_embed=True)
            finally:
                c.close()
    except Exception as exc:  # noqa: BLE001 —— 透出服务端入库错误，避免无限重试
        return {"ok": False, "stage": "ingest", "errors": [{"code": "ingest_error", "path": "$",
                "message": str(exc)[:500]}]}
    return {"ok": True, "stage": "ingested", "code": code, "stats": stats,
            "warnings": report["warnings"],
            "counts": {"entities": len(dossier.get("entities", [])),
                       "relationships": len(dossier.get("relationships", [])),
                       "sources": len(dossier.get("sources", []))}}


def render_report(dossier_json: str) -> dict:
    """（内部）dossier JSON → 自包含 report.html。"""
    try:
        dossier = json.loads(dossier_json)
    except json.JSONDecodeError as exc:
        return {"ok": False, "errors": [{"code": "bad_json", "message": str(exc)}]}
    if not isinstance(dossier, dict):
        return {"ok": False, "errors": [{"code": "bad_type", "message": "dossier_json 根必须是对象"}]}
    try:
        html, report = _render_html(dossier)
        return {"ok": True, "html": html, "warnings": report.get("warnings", [])}
    except ValueError as exc:
        import json as _jj
        try:
            parsed = _jj.loads(str(exc))
            return {"ok": False, "errors": parsed.get("errors", [{"message": str(exc)}])}
        except Exception:
            return {"ok": False, "errors": [{"code": "render_error", "message": str(exc)[:300]}]}


def market_query(symbol: str, table: str = "daily_bars", start: str = "", end: str = "") -> dict:
    """（内部）本地行情库只读代理（MARKET_DB）。"""
    try:
        return _mktq(symbol, table, start, end)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"market_query 内部错误: {exc}"[:300]}


def search_web(query: str, n: int = 5) -> dict:
    """（内部）搜索引擎代理（CCTV REST，key 服务端持有）。"""
    try:
        return _search_web(query, max(1, min(n, 10)))
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"search_web 内部错误: {exc}"[:300]}


def enterprise_query(kind: str, search_key: str) -> dict:
    """（内部）企业数据代理（企查查/快查，key 服务端持有）。"""
    return _entq(kind, search_key)


def tdx_query(tool: str, args_json: str = "{}") -> dict:
    """（内部）tdx-tq 实时行情代理（HTTP bridge）。"""
    try:
        args = json.loads(args_json) if args_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"args_json 解析失败: {exc}"}
    if not isinstance(args, dict):
        return {"ok": False, "error": "args_json 根必须是对象"}
    return _tdxq(tool, args)


def gupiao_query(path: str, params_json: str = "{}") -> dict:
    """（内部）NAS gupiao-core 行情 API 代理。"""
    try:
        params = json.loads(params_json) if params_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"params_json 解析失败: {exc}"}
    if not isinstance(params, dict):
        return {"ok": False, "error": "params_json 根必须是对象"}
    return _gpq(path, params)


# ── 数据源工具注册表（按需经 discover/call 暴露，不进 tools/list，省 token）──

TOOL_REGISTRY: dict[str, dict] = {
    "search_web": {"provider": "cctv", "fn": search_web,
                   "desc": "联网搜索，返回 title/url/snippet",
                   "keywords": ["搜索", "检索", "网页", "search", "web", "找资料"],
                   "params": "query:str, n:int=5"},
    "enterprise_query": {"provider": "qcc/kuaicha", "fn": enterprise_query,
                         "desc": "企业工商/股东/对外投资/风险（服务端持 key）",
                         "keywords": ["企业", "工商", "股东", "穿透", "风险", "司法", "企查查", "快查"],
                         "params": "kind:str(shareholder/invest/controller/basic/risk), search_key:str"},
    "tdx_query": {"provider": "tdx_tq", "fn": tdx_query,
                  "desc": "通达信实时行情：快照/K线/板块/选股（后缀码 600519.SH）",
                  "keywords": ["实时", "快照", "k线", "板块", "选股", "tdx", "通达信", "行情"],
                  "params": "tool:str(market_data/snapshot/sector_list/sector_stocks/stock_list/formula_zb/formula_xg/calendar), args_json:str"},
    "gupiao_query": {"provider": "gupiao_core", "fn": gupiao_query,
                     "desc": "NAS 行情 API：历史K线/估值/北向/两融/行业（30GB 库直查）",
                     "keywords": ["历史", "估值", "北向", "两融", "行业", "龙虎榜", "资金面", "gupiao"],
                     "params": "path:str(engine/kline/SH600519 或 data/northbound), params_json:str"},
    "market_query": {"provider": "local_market_db", "fn": market_query,
                     "desc": "本地行情库只读（日线/估值/股东持股，离线旁证）",
                     "keywords": ["本地", "行情库", "日线", "估值", "股东持股", "离线"],
                     "params": "symbol:str, table:str=daily_bars, start:str, end:str"},
    "render_report": {"provider": "report", "fn": render_report,
                      "desc": "dossier JSON 渲染为自包含 report.html（不落盘）",
                      "keywords": ["报告", "html", "渲染", "report", "成稿"],
                      "params": "dossier_json:str"},
    "context7": {"provider": "context7", "fn": _ctx7,
                 "desc": "库/框架官方文档检索（Context7 MCP，公网）",
                 "keywords": ["文档", "库", "框架", "api", "docs", "context7", "怎么用"],
                 "params": "tool:resolve-library-id(args: libraryName,query) | query-docs(args: libraryId,query)"},
    "deepwiki": {"provider": "deepwiki", "fn": _dwiki,
                 "desc": "GitHub 仓库 wiki 问答/结构（DeepWiki MCP，公网）",
                 "keywords": ["仓库", "github", "wiki", "源码", "deepwiki", "代码库", "readme"],
                 "params": "tool:str(read_wiki_structure/read_wiki_contents/ask_wiki_question), args_json:str"},
    "cninfo": {"provider": "cninfo", "fn": _cninfo,
               "desc": "巨潮资讯：十大股东/北向持股(香港中央结算)/股东户数/公告检索（一手）",
               "keywords": ["巨潮", "公告", "定期报告", "年报", "季报", "cninfo", "披露", "十大股东",
                            "股东明细", "北向", "香港中央结算", "陆股通", "股东户数", "筹码", "分红"],
               "params": "tool:'holders'|'northbound'|'announcements', args_json:{code, category?, keyword?}"},
    "sec_edgar": {"provider": "sec_edgar", "fn": _sec,
                  "desc": "SEC EDGAR 一手：美股/中概财报(us-gaap 数值)/申报/公司信息",
                  "keywords": ["美股", "中概", "sec", "edgar", "10-K", "10-Q", "13F", "财报", "美股申报"],
                  "params": "tool:'company'|'filings'|'facts', args_json:{ticker|cik, form?, tag?}"},
    "fund": {"provider": "cninfo_fund", "fn": _fundq,
             "desc": "公募基金季报十大重仓股（巨潮一手，PDF 解析）",
             "keywords": ["基金", "重仓", "基金持仓", "十大重仓", "公募", "重仓股", "基金季报"],
             "params": "tool:'search'(args:keyword) | 'holdings'(args:code,org_id)"},
    "aqc": {"provider": "aiqicha", "fn": _aqc,
            "desc": "爱企查企业数据 MCP（工商·股东·对外投资·风险司法·知产·高管，一手商业源）",
            "keywords": ["企业", "工商", "股东", "对外投资", "风险", "司法", "失信", "被执行", "限高",
                         "商标", "专利", "爱企查", "aqc", "实控人", "高管"],
            "params": "server:company/risk/ipr/operation/executives/common, tool:工具体名|'__list__'列工具, args_json"},
    "fengniao": {"provider": "fengniao", "fn": _fnq,
                 "desc": "风鸟(Riskbird)企业查询 REST：工商/股东/董监高/对外投资/变更/被执行/失信/限高/经营异常/严重违法/行政处罚",
                 "keywords": ["企业", "工商", "股东", "董监高", "高管", "对外投资", "变更", "被执行人",
                             "失信", "限高", "经营异常", "严重违法", "行政处罚", "风鸟", "fengniao", "riskbird"],
                 "params": "tool:biz_fuzzy_search(先取 entid) | biz_basic_info/biz_shareholders/biz_executives/biz_investments/biz_changes/risk_*(entid), args_json"},
    "88cha": {"provider": "88cha", "fn": _cha88,
              "desc": "88查（容器 sidecar 无头浏览器）：企业检索+企业卡片(法人/资本/状态/信用码)+AI 概览，微信扫码登录可解锁更多",
              "keywords": ["88查", "88cha", "企业", "工商", "AI概览", "企业背调", "查公司", "股东", "主要成员"],
              "params": "q:str(公司简称或全称，如 \"贵州茅台\")"},
}


@mcp.tool()
def discover(query: str = "") -> dict:
    """按能力发现数据源工具（按需暴露，省 token）。
    返回工具名 + 一句用途 + 参数签名（不含完整 JSON schema），随后用 call 执行。
    query 为空返回全部；如 "行情"/"企业"/"搜索"/"报告"。"""
    q = (query or "").strip().lower()
    out = []
    for name, spec in TOOL_REGISTRY.items():
        hay = (name + " " + spec["desc"] + " " + " ".join(spec["keywords"])).lower()
        if q and q not in hay:
            continue
        out.append({"tool": name, "provider": spec["provider"],
                    "desc": spec["desc"], "params": spec["params"]})
    return {"ok": True, "count": len(out), "tools": out}


@mcp.tool()
def call(tool: str, args_json: str = "{}") -> dict:
    """执行 discover 返回的任一数据源工具。args_json 为参数 JSON 字符串。
    例：call("search_web", '{"query":"贵州茅台 三季报"}')、
        call("tdx_query", '{"tool":"snapshot","args_json":"{\\"stock_code\\":\\"600519.SH\\"}"}')。"""
    spec = TOOL_REGISTRY.get(tool)
    if not spec:
        return {"ok": False, "error": f"未知工具 {tool}；先调 discover 查可用工具"}
    try:
        args = json.loads(args_json) if args_json else {}
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"args_json 解析失败: {exc}"}
    if not isinstance(args, dict):
        return {"ok": False, "error": "args_json 根必须是对象"}
    try:
        return spec["fn"](**args)
    except TypeError as exc:
        return {"ok": False, "error": f"参数不匹配 {tool}: {exc}（参考 params: {spec['params']}）"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"{tool} 执行错误: {exc}"[:300]}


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
