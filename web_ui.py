#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""web_ui.py — 只读投研情报台（Starlette + uvicorn，默认 :8800）。

与 research-mcp 共用同一份 research.duckdb 和检索函数（research_mcp），单容器内第四个进程：
  /                 公司清单（筛选 + 勾选对比）+ 检索工作台（块检索 / 按公司聚合 / 带引用问答）
  /company/{code}   公司档案（摘要/指标/判断/事实核验台/交互关系网络/问答/时间线/关系明细/来源/相似公司）
  /atlas            档案湖全景图谱（跨公司星座图，支持按公司筛选与缩放拖拽）
  /hubs             资本枢纽榜（跨档桥梁排行 + 扩散雷达 + ETF 待挖队列）
  /compare?codes=   多公司并排对比台（2~3 家公司摘要/指标/规模条/核心判断）
  /entity?name=     主体反查（精确命中=跨档案合并星图+关系总账；否则模糊匹配）
  /config           配置自检（服务状态 + 档案体检 + 新用户配置指引）
  /api/quick        Cmd+K 命令面板轻量索引接口
  /static/*         静态资源（report.css / app.js）
  /healthz          健康检查
支持 5 套全站主题切换（松烟纸绿 / 象牙金融 / 藏蓝档案 / 暗夜情报 / 宣纸朱砂）。
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import html
import json as _json
import math
import os
import re
import time
import urllib.request
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote, urlencode

import uvicorn
from starlette.applications import Starlette
from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

import research_mcp as rm

E = html.escape
HERE = Path(__file__).resolve().parent
STATIC_DIR = HERE / "static"

_THEMES = [
    ("forest", "松烟纸绿", "#f7f8f3", "#173c35"),
    ("ivory", "象牙金融", "#faf6f0", "#8c2d3b"),
    ("cobalt", "藏蓝档案", "#f4f7fb", "#1d63b8"),
    ("obsidian", "暗夜情报", "#0d1312", "#34d399"),
    ("ink", "宣纸朱砂", "#f9f8f4", "#b9382c"),
]

_KIND_LABELS = [
    ("", "全部"),
    ("summary", "摘要"),
    ("finding", "关键判断"),
    ("question", "核心问答"),
    ("relationship", "关系"),
    ("holding_profile", "持股画像"),
    ("entity_summary", "主体"),
]
_KIND_MAP = dict(_KIND_LABELS)

_TYPE_LABEL = {"company": "公司", "institution": "机构", "person": "人物", "investor": "投资方", "brand": "品牌"}
_TYPE_VAR = {
    "company": "var(--net-company)",
    "institution": "var(--net-institution)",
    "person": "var(--net-person)",
    "investor": "var(--net-investor)",
    "brand": "var(--net-brand)",
}
_REL_LABEL = {
    "ownership": "持股",
    "investment": "投资",
    "control": "控制",
    "employment": "任职",
    "family": "家族",
    "acquisition": "并购",
    "operation": "运营",
    "business": "业务",
}

_THEME_BOOT_JS = (
    "<script>(function(){try{var t=localStorage.getItem('dossier-theme');"
    "if(t)document.documentElement.setAttribute('data-theme',t);}catch(e){}})();</script>"
)


def _fmt(v) -> str:
    if v is None:
        return ""
    if isinstance(v, (date, datetime)):
        return E(str(v))
    return E(str(v))


def _pad(i: int) -> str:
    return f"{i:02d}"


def _scalar(sql: str, params: tuple = ()):
    try:
        return rm.con().execute(sql, list(params)).fetchone()[0]
    except Exception:
        return 0


def _safe_json_embed(obj) -> str:
    return _json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def _co_link(company_code: str, label: str | None = None) -> str:
    short = str(company_code).split(".")[0]
    text = label if label is not None else str(company_code)
    return f'<a href="/company/{quote(short, safe="")}">{E(text)}</a>'


def _entity_link(name: str, label: str | None = None) -> str:
    raw = str(name or "").strip()
    if not raw:
        return ""
    text = label if label is not None else raw
    return f'<a href="/entity?name={quote(raw, safe="")}">{E(text)}</a>'


def _search_url(q: str, mode: str = "chunks", kind: str = "", company: str = "") -> str:
    params = [("q", q)]
    if mode and mode != "chunks":
        params.append(("mode", mode))
    if kind:
        params.append(("kind", kind))
    if company:
        params.append(("company", company))
    return "/?" + urlencode(params)


def _highlight(text: str, query: str) -> str:
    esc = E(text or "")
    q = (query or "").strip()
    if not q:
        return esc
    try:
        import jieba
        toks = [t.strip() for t in jieba.cut_for_search(q) if len(t.strip()) >= 2]
    except Exception:
        toks = [t for t in re.split(r"\s+", q) if len(t) >= 2]
    if not toks and len(q) >= 1:
        toks = [q]
    uniq = sorted({E(t) for t in toks if t}, key=len, reverse=True)[:10]
    if not uniq:
        return esc
    pat = re.compile("|".join(re.escape(t) for t in uniq), re.IGNORECASE)
    return pat.sub(lambda m: f"<mark>{m.group(0)}</mark>", esc)


def _link_citations(text: str) -> str:
    esc = E(text or "")
    return re.sub(r"\[(C\d+)\]", r'<a class="cite-ref" href="#cite-\1">[\1]</a>', esc)


def _theme_dock() -> str:
    swatches = "".join(
        f'<button type="button" class="swatch" data-theme-id="{tid}" title="{E(name)}" '
        f'aria-label="切换主题：{E(name)}" style="background:{bg}">'
        f'<i style="background:{dot}"></i></button>'
        for tid, name, bg, dot in _THEMES
    )
    return (
        '<div class="theme-dock">'
        '<div class="theme-dock-label"><span>主题风格</span><span id="theme-current-name">松烟纸绿</span></div>'
        f'<div class="theme-swatches">{swatches}</div></div>'
    )


def _side(entries: list[tuple[str, str, bool]]) -> str:
    nav = "".join(
        f'<a{" class=active" if active else ""} href="{E(href)}"><span>{_pad(i)}</span>{E(label)}</a>'
        for i, (label, href, active) in enumerate(entries, 1)
    )
    return f"""<aside class="sidebar">
<a class="brand" href="/"><span class="brand-mark" aria-hidden="true">◈</span><span>dossier-lake<small>人物 · 资本 · 业务</small></span></a>
<div class="nav-caption">浏览目录</div>
<nav aria-label="页面目录">{nav}</nav>
{_theme_dock()}
<div class="nav-footer"><span class="live-dot"></span>{date.today().isoformat()}<br><small>只读 · DuckDB 事实层</small></div>
</aside>"""


def _drawer_and_cmd() -> str:
    return """
<div class="drawer-backdrop" id="drawer-backdrop"></div>
<aside class="inspector-drawer" id="inspector-drawer" aria-label="详情检查器">
  <div class="drawer-head">
    <div><div class="eyebrow" id="drawer-eyebrow">详情</div><h3 id="drawer-title"></h3></div>
    <button type="button" class="drawer-close" id="drawer-close" aria-label="关闭">×</button>
  </div>
  <div class="drawer-body" id="drawer-body"></div>
  <div class="drawer-foot" id="drawer-foot"></div>
</aside>
<div class="cmd-modal" id="cmd-modal" role="dialog" aria-modal="true" aria-label="命令面板">
  <div class="cmd-box">
    <div class="cmd-input-wrap">
      <span style="color:var(--teal);font-weight:700">◈</span>
      <input id="cmd-input" type="search" placeholder="输入公司、关键词、主体名，或切换主题…">
      <span class="kbd">ESC</span>
    </div>
    <div class="cmd-list" id="cmd-list"></div>
    <div class="cmd-footer"><span>↑↓ 选择 · Enter 执行</span><span>⌘K / Ctrl+K 随时呼出</span></div>
  </div>
</div>"""


def _layout(title: str, body: str, sidebar: str, extra_scripts: str = "") -> HTMLResponse:
    css_tag = '<link rel="stylesheet" href="/static/report.css">' if STATIC_DIR.is_dir() else ""
    js_tag = (
        '<script defer src="/static/app.js"></script>'
        '<script defer src="/static/graph.js"></script>'
    ) if STATIC_DIR.is_dir() else ""
    page = f"""<!doctype html><html lang="zh-CN" data-theme="forest"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} · dossier-lake</title>{_THEME_BOOT_JS}{css_tag}</head><body>
<header class="mobilebar"><a href="/">◈ dossier-lake</a><button type="button" class="cmd-trigger" data-open-cmd>检索 / 主题 <span class="kbd">⌘K</span></button></header>
{sidebar}
<main>
<div class="topbar"><span>调查档案湖 · 只读</span><div class="topbar-actions">
<button type="button" class="cmd-trigger" data-open-cmd><span>快速检索 / 切换主题…</span><span class="kbd">⌘K</span></button>
<a class="quiet" href="/">公司清单</a>
<a class="quiet" href="/atlas">全景图谱</a>
<a class="quiet" href="/hubs">资本枢纽榜</a>
<a class="quiet" href="/compare">公司对比</a>
<a class="quiet" href="/entity">主体反查</a>
<button class="quiet" onclick="window.print()">打印 ↗</button>
</div></div>
{body}
<footer class="report-footer"><span>dossier-lake · 事实层 + FTS + 向量</span><span>检索 = 全文 ∪ 向量 → RRF → 精排</span></footer>
</main>{_drawer_and_cmd()}{extra_scripts}{js_tag}</body></html>"""
    return HTMLResponse(page)


def _search_form(q: str = "", mode: str = "chunks") -> str:
    hidden = f'<input type="hidden" name="mode" value="{E(mode)}">' if mode and mode != "chunks" else ""
    return (
        '<form class="searchbar" action="/" method="get">'
        f'{hidden}<input type="search" name="q" placeholder="检索：公司、关系、持股、主体…（按 / 聚焦，⌘K 呼出命令面板）" value="{E(q)}">'
        '<button class="btn" type="submit">检索</button></form>'
    )


def _mode_tabs(q: str, mode: str) -> str:
    tabs = [("chunks", "块检索（精排）"), ("company", "按公司聚合"), ("answer", "档案问答（带引用）")]
    items = "".join(
        f'<a class="{"active" if m == mode else ""}" href="{E(_search_url(q, mode=m))}">{E(lbl)}</a>'
        for m, lbl in tabs
    )
    return f'<div class="mode-tabs" role="tablist">{items}</div>'


def _stat_html(pairs: list[tuple[int, str]]) -> str:
    items = "".join(f'<div class="stat"><strong>{n}</strong><span>{E(label)}</span></div>' for n, label in pairs)
    return f'<div class="stats">{items}</div>'


def _company_counts() -> dict[str, tuple[int, int, int]]:
    out: dict[str, tuple[int, int, int]] = {}
    try:
        rows = rm.con().execute("""
            SELECT d.company_code,
                   (SELECT count(*) FROM entities e WHERE e.company_code = d.company_code),
                   (SELECT count(*) FROM relationships r WHERE r.company_code = d.company_code),
                   (SELECT count(*) FROM sources s WHERE s.company_code = d.company_code)
            FROM documents d
        """).fetchall()
        for cc, ec, rc, sc in rows:
            out[cc] = (ec, rc, sc)
    except Exception:
        pass
    return out


def _doc_kind(company_code: str) -> tuple[str, str]:
    """双轨类型：上市（.SH/.SZ）与非上市资本圆心（构建时目录名.BJ）。"""
    code = str(company_code or "")
    if code.endswith(".SH") or code.endswith(".SZ"):
        return ("listed", "上市")
    return ("circle", "圆心")


def _self_entity_names(con) -> dict[str, str]:
    """每份档案的根主体名：优先 company 类型，取度数最大、名称最长者。"""
    deg: dict[tuple[str, str], int] = {}
    for cc, f, t in con.execute(
            "SELECT company_code, from_id, to_id FROM relationships").fetchall():
        if f:
            deg[(cc, f)] = deg.get((cc, f), 0) + 1
        if t:
            deg[(cc, t)] = deg.get((cc, t), 0) + 1
    best: dict[str, tuple[int, int, int, str]] = {}
    for cc, eid, name, typ in con.execute(
            "SELECT company_code, entity_id, name, type FROM entities").fetchall():
        nm = name or ""
        pri = 1 if (typ or "") == "company" else 0
        cand = (pri, deg.get((cc, eid), 0), len(nm), nm)
        if cc not in best or cand > best[cc]:
            best[cc] = cand
    return {cc: v[3] for cc, v in best.items()}


def _is_built_name(name: str, built_names: set[str]) -> bool:
    """判定主体名是否属于已建档公司（含简称/全名双向包含，避开 <4 字的噪声）。"""
    if not name:
        return False
    if name in built_names:
        return True
    for sn in built_names:
        if len(name) >= 4 and name in sn:
            return True
        if len(sn) >= 4 and sn in name:
            return True
    return False


def _hub_data() -> dict:
    """跨档案枢纽统计：documents>=2 的主体按跨档数/连接度排序，区分已建档与待挖。"""
    con = rm.con()
    cov_rows = con.execute(
        "SELECT name, min(type) AS type, count(DISTINCT company_code) AS docs "
        "FROM entities WHERE name IS NOT NULL AND name <> '' "
        "GROUP BY name HAVING docs >= 2").fetchall()
    deg = dict(con.execute(
        "SELECT e.name, count(DISTINCT e.company_code || ':' || CAST(r.rel_id AS VARCHAR)) "
        "FROM entities e JOIN relationships r "
        "ON r.company_code = e.company_code "
        "AND (r.from_id = e.entity_id OR r.to_id = e.entity_id) "
        "GROUP BY e.name").fetchall())
    codes: dict[str, list[str]] = {}
    for name, cc in con.execute(
            "SELECT name, company_code FROM entities GROUP BY name, company_code"
    ).fetchall():
        codes.setdefault(name, []).append(cc)
    self_names = _self_entity_names(con)
    built_names = {n for n in self_names.values() if n}
    cov = {r[0]: r[2] for r in cov_rows}
    bridges, radar = [], []
    for name, typ, docs in cov_rows:
        item = {
            "name": name,
            "type": typ or "",
            "docs": int(docs),
            "deg": int(deg.get(name, 0)),
            "codes": sorted(codes.get(name, [])),
            "built": _is_built_name(name, built_names),
        }
        bridges.append(item)
        if not item["built"]:
            radar.append(item)
    bridges.sort(key=lambda x: (-x["docs"], -x["deg"], x["name"]))
    radar.sort(key=lambda x: (-x["docs"], -x["deg"], x["name"]))
    return {"bridges": bridges, "radar": radar,
            "self_names": self_names, "cov": cov}


def _etf_pending(k: int = 8) -> list[dict]:
    """data/mine/etf_pending.json 中的待挖 ETF 成分股（按权重去重取前 k）。"""
    try:
        arr = _json.loads((HERE / "data" / "mine" / "etf_pending.json").read_text(encoding="utf-8"))
    except Exception:
        return []
    best: dict[str, dict] = {}
    for it in arr if isinstance(arr, list) else []:
        code = str(it.get("stock_ts_code") or "").strip()
        if not code:
            continue
        try:
            w = float(it.get("weight_pct") or 0)
        except (TypeError, ValueError):
            w = 0.0
        cur = best.get(code)
        if cur is None or w > cur["weight"]:
            best[code] = {"code": code, "name": str(it.get("stock_name") or ""),
                          "weight": w, "etf": str(it.get("etf_name") or "")}
    return sorted(best.values(), key=lambda x: -x["weight"])[:k]


def _company_table(lst: dict) -> str:
    counts = _company_counts()
    try:
        hub = _hub_data()
        cov, self_names = hub["cov"], hub["self_names"]
    except Exception:
        cov, self_names = {}, {}
    rows = []
    for c in lst.get("companies", []):
        cc = c["code"]
        short = cc.split(".")[0]
        ec, rc, sc = counts.get(cc, (0, 0, 0))
        kind, kind_label = _doc_kind(cc)
        is_bridge = cov.get(self_names.get(cc, ""), 0) >= 2
        badge = (f'<span class="type-tag track-{kind}">{kind_label}</span>'
                 + ('<span class="type-tag track-bridge">枢纽</span>' if is_bridge else ""))
        rows.append(
            f'<tr data-kind="{kind}" data-bridge="{1 if is_bridge else 0}">'
            f'<td class="nowrap"><input type="checkbox" class="compare-chk" value="{E(short)}" aria-label="勾选对比 {E(cc)}"></td>'
            f'<td class="nowrap">{_co_link(cc)}</td>'
            f'<td>{_co_link(cc, c["title"])} {badge}</td>'
            f'<td class="num nowrap">{ec}</td>'
            f'<td class="num nowrap">{rc}</td>'
            f'<td class="num nowrap">{sc}</td>'
            f'<td class="nowrap"><a href="/company/{quote(short, safe="")}#dorg" title="董监高名单">名单 ↗</a></td>'
            f'<td class="muted nowrap">{_fmt(c["as_of"])}</td></tr>'
        )
    if not rows:
        return '<p class="muted">尚无建档公司。</p>'
    track_pills = (
        '<div class="filter-pills track-pills" id="co-track-pills">'
        '<button type="button" class="active" data-track="all">全部</button>'
        '<button type="button" data-track="listed">上市公司</button>'
        '<button type="button" data-track="circle">资本圆心</button>'
        '<button type="button" data-track="bridge">桥梁枢纽</button>'
        '</div>'
    )
    return (
        '<div class="table-toolbar">'
        '<div class="table-filter">'
        '<input id="co-filter" type="search" placeholder="筛选公司代码或名称…" aria-label="筛选公司">'
        '<span id="co-filter-count" class="muted"></span></div>'
        '<div class="compare-bar" id="compare-bar"><span id="compare-count">已选 2 家</span>'
        '<a class="primary" id="compare-go" href="/compare" style="padding:5px 12px;font-size:11.5px">并排对比 ↗</a></div>'
        '</div>'
        f'{track_pills}'
        '<div class="table-scroll"><table id="co-table"><thead>'
        '<tr><th>对比</th><th>代码</th><th>档案标题</th><th>主体</th><th>关系</th><th>来源</th><th>董监高</th><th>as_of</th></tr>'
        f'</thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def _render_search_chunks(q: str, kind: str, company: str) -> tuple[str, str]:
    res = rm.search(q, kind=kind, company=company, k=12)
    mode_str = str(res.get("mode", ""))
    pills = "".join(
        f'<a class="{"active" if k == kind else ""}" href="{E(_search_url(q, mode="chunks", kind=k, company=company))}">{E(lbl)}</a>'
        for k, lbl in _KIND_LABELS
    )
    co_filter_note = f' · 限定公司 {E(company)} (<a href="{E(_search_url(q, mode="chunks", kind=kind))}">取消</a>)' if company else ""
    cards = []
    for i, h in enumerate(res.get("results", []), 1):
        score = h.get("score")
        score_s = f'<span class="score">score {_fmt(score)}</span>' if score is not None else ""
        hk = str(h.get("kind", ""))
        cc = str(h.get("company_code", ""))
        cards.append(
            f'<article class="hit-card">'
            f'<div class="hit-head"><span class="item-number">{_pad(i)}</span>'
            f'<span class="type-tag">{E(_KIND_MAP.get(hk, hk))}</span>'
            f'{_co_link(cc)}{score_s}</div>'
            f'<div class="hit-body">{_highlight(str(h.get("text", "")), q)}</div></article>'
        )
    if not cards:
        cards.append('<p class="muted">无命中。换个说法、放宽类型筛选或只给关键词试试。</p>')
    body = f"""<section class="section hero">
<div class="eyebrow">块检索结果 <span>mode {E(mode_str)}</span></div>
<h1>{E(q)}</h1>
<p class="hero-subtitle">命中 {res.get("count", 0)} 块{co_filter_note} · <a class="muted" href="/">清除检索</a></p>
{_search_form(q, "chunks")}
{_mode_tabs(q, "chunks")}
<div class="filter-pills">{pills}</div>
</section>
<section class="section last"><div class="hit-list">{"".join(cards)}</div></section>"""
    return f"检索：{q}", body


def _render_search_company(q: str) -> tuple[str, str]:
    res = rm.search_by_company(q, k=10, per_company=3)
    mode_str = str(res.get("mode", ""))
    cards = []
    for i, c in enumerate(res.get("companies", []), 1):
        cc = str(c.get("company_code", ""))
        evs = "".join(
            f'<div class="co-hit-ev-item">'
            f'<span class="type-tag">{E(_KIND_MAP.get(str(e.get("kind", "")), str(e.get("kind", ""))))}</span> '
            f'<span class="num">score {_fmt(e.get("score"))}</span><br>'
            f'{_highlight(str(e.get("text", "")), q)}</div>'
            for e in c.get("evidence", [])
        )
        cards.append(
            f'<article class="co-hit">'
            f'<div class="co-hit-head"><span class="item-number">{_pad(i)}</span>'
            f'<h3>{_co_link(cc, c.get("title") or cc)}</h3>'
            f'<span class="num">{E(cc)}</span>'
            f'<span class="type-tag">命中 {c.get("matched_chunks", 0)} 块 · best {_fmt(c.get("best_score"))}</span></div>'
            f'<div class="co-hit-ev">{evs}</div></article>'
        )
    if not cards:
        cards.append('<p class="muted">未命中相关公司。</p>')
    body = f"""<section class="section hero">
<div class="eyebrow">公司级聚合检索 <span>mode {E(mode_str)}</span></div>
<h1>{E(q)}</h1>
<p class="hero-subtitle">命中 {res.get("company_count", 0)} 家公司 · <a class="muted" href="/">清除检索</a></p>
{_search_form(q, "company")}
{_mode_tabs(q, "company")}
</section>
<section class="section last"><div class="hit-list">{"".join(cards)}</div></section>"""
    return f"公司检索：{q}", body


def _render_search_answer(q: str) -> tuple[str, str]:
    res = rm.answer(q, k=6)
    ans_mode = str(res.get("mode", ""))
    used_q = res.get("used_queries") or []
    used_html = "".join(f'<span class="type-tag">{E(u)}</span>' for u in used_q)
    cites = []
    for c in res.get("citations", []):
        tag = str(c.get("tag", ""))
        cc = str(c.get("company_code", ""))
        hk = str(c.get("kind", ""))
        cites.append(
            f'<article class="hit-card" id="cite-{E(tag)}">'
            f'<div class="hit-head"><span class="item-number">[{E(tag)}]</span>'
            f'<span class="type-tag">{E(_KIND_MAP.get(hk, hk))}</span>'
            f'{_co_link(cc)}</div>'
            f'<div class="hit-body">{_highlight(str(c.get("excerpt", "")), q)}</div></article>'
        )
    cites_section = (
        '<section class="section last">'
        '<div class="section-head"><div><span class="eyebrow">引用依据</span><h2>档案证据片段</h2></div>'
        '<p>点击上方回答中的 [C#] 可直达对应原文</p></div>'
        f'<div class="hit-list">{"".join(cites)}</div></section>'
    ) if cites else ""
    body = f"""<section class="section hero">
<div class="eyebrow">档案问答 <span>mode {E(ans_mode)}</span></div>
<h1>{E(q)}</h1>
<p class="hero-subtitle">严格基于已建档事实作答 · <a class="muted" href="/">清除检索</a></p>
{_search_form(q, "answer")}
{_mode_tabs(q, "answer")}
<article class="judgment"><div class="eyebrow">问答结论 <span>{E(ans_mode)}</span></div><p>{_link_citations(str(res.get("answer", "")))}</p></article>
{f'<div class="filter-pills"><span class="muted">多路子查询：</span>{used_html}</div>' if used_html else ''}
</section>{cites_section}"""
    return f"问答：{q}", body


def _home_side(active_path: str) -> str:
    entries = [
        ("公司清单", "/", active_path == "/"),
        ("全景图谱", "/atlas", active_path == "/atlas"),
        ("资本枢纽榜", "/hubs", active_path == "/hubs"),
        ("公司对比", "/compare", active_path == "/compare"),
        ("主体反查", "/entity", active_path == "/entity"),
        ("配置自检", "/config", active_path == "/config"),
    ]
    if WEB_AUTH_ENABLED:
        entries.append(("退出登录", "/logout", False))
    return _side(entries)


def home(request):
    q = (request.query_params.get("q") or "").strip()
    mode = (request.query_params.get("mode") or "chunks").strip()
    if mode not in ("chunks", "company", "answer"):
        mode = "chunks"
    kind = (request.query_params.get("kind") or "").strip()
    company_code = (request.query_params.get("company") or "").strip()
    if q:
        try:
            if mode == "company":
                title, body = _render_search_company(q)
            elif mode == "answer":
                title, body = _render_search_answer(q)
            else:
                title, body = _render_search_chunks(q, kind, company_code)
        except Exception as e:
            body = (f'<section class="section hero"><div class="eyebrow">检索结果</div><h1>{E(q)}</h1>'
                    f'<p class="hero-subtitle">检索失败：{E(str(e))}</p>{_search_form(q, mode)}</section>')
            return _layout("检索失败", body, _home_side(""))
        return _layout(title, body, _home_side(""))

    pairs = [
        (_scalar("SELECT count(*) FROM documents"), "家建档公司"),
        (_scalar("SELECT count(*) FROM entities"), "个实体主体"),
        (_scalar("SELECT count(*) FROM relationships"), "条关系事实"),
        (_scalar("SELECT count(*) FROM sources"), "份原始来源"),
    ]
    try:
        lst = rm.list_companies()
    except Exception as e:
        body = f'<section class="section hero"><h1>调查档案湖</h1><p class="hero-subtitle">读取失败：{E(str(e))}</p></section>'
        return _layout("公司清单", body, _home_side("/"))
    body = f"""<section class="section hero">
<div class="eyebrow">投研情报台 <span>{date.today().isoformat()}</span></div>
<h1>调查档案湖</h1>
<p class="hero-subtitle">A 股公司深度调查档案：事实层 DuckDB + 全文 + 向量精排。支持 5 套主题、交互图谱、抽屉式证据溯源与多公司横向对比。</p>
{_search_form()}
<div class="hero-actions">
  <a class="primary" href="/atlas">进入全景图谱 <span>→</span></a>
  <a class="secondary" href="/hubs">资本枢纽榜</a>
  <a class="secondary" href="/compare">多公司对比</a>
  <a class="secondary" href="/entity">主体反查</a>
</div>
{_stat_html(pairs)}
</section>
<section class="section last">
<div class="section-head"><div><span class="eyebrow">已建档</span><h2>公司清单</h2></div><p>勾选 2–3 家可一键并排对比 · 点击进入完整档案</p></div>
{_company_table(lst)}
</section>"""
    return _layout("公司清单", body, _home_side("/"))


def hubs(request):
    """资本枢纽榜：跨档案桥梁主体排行 + 扩散雷达（未建档高价值边界主体）+ ETF 待挖队列。"""
    side = _home_side("/hubs")
    try:
        data = _hub_data()
    except Exception as e:
        body = (f'<section class="section hero"><div class="eyebrow">网络红利</div><h1>资本枢纽榜</h1>'
                f'<p class="hero-subtitle">统计失败：{E(str(e))}</p></section>')
        return _layout("资本枢纽榜", body, side)
    bridges, radar, self_names = data["bridges"], data["radar"], data["self_names"]
    doc_title: dict[str, str] = {}
    try:
        for cc, t in rm.con().execute("SELECT company_code, title FROM documents").fetchall():
            doc_title[cc] = t or cc
    except Exception:
        pass

    def _hub_doc(name: str) -> str:
        for cc, sn in self_names.items():
            if sn == name:
                return cc
            if len(name) >= 4 and (name in sn or (len(sn) >= 4 and sn in name)):
                return cc
        return ""

    def _chips(codes: list[str], limit: int = 8) -> str:
        parts = []
        for cc in codes[:limit]:
            short = cc.split(".")[0]
            parts.append(
                f'<a class="doc-chip" href="/company/{quote(short, safe="")}" '
                f'title="{E(doc_title.get(cc, cc))}">{E(short)}</a>')
        if len(codes) > limit:
            parts.append(f'<span class="doc-chip more">+{len(codes) - limit}</span>')
        return "".join(parts)

    def _status_html(h: dict) -> str:
        if h["built"]:
            hcc = _hub_doc(h["name"])
            kind, kind_lbl = _doc_kind(hcc) if hcc else ("", "")
            track = f' <span class="type-tag track-{kind}">{kind_lbl}</span>' if kind else ""
            return f'<span class="type-tag hub-built">已建档</span>{track}'
        return '<span class="type-tag hub-edge">待挖</span>'

    def _ops_html(name: str) -> str:
        return (f'<span class="hub-ops">{_entity_link(name, "反查")}'
                f' · <a href="/atlas?focus={quote(name, safe="")}">图谱</a></span>')

    max_docs = bridges[0]["docs"] if bridges else 1
    rows1 = []
    for i, h in enumerate(bridges[:60], 1):
        pct = round(100 * h["docs"] / max_docs)
        rows1.append(
            f'<tr data-hub-kind="{E(h["type"] or "other")}">'
            f'<td class="hub-rank num">{_pad(i)}</td>'
            f'<td>{_entity_link(h["name"])}</td>'
            f'<td><span class="type-tag">{E(_TYPE_LABEL.get(h["type"], h["type"] or "其他"))}</span></td>'
            f'<td class="nowrap">{_status_html(h)}</td>'
            f'<td class="nowrap"><span class="hub-bar"><i style="width:{pct}%"></i></span> <b class="num">{h["docs"]}</b></td>'
            f'<td class="num">{h["deg"]}</td>'
            f'<td>{_chips(h["codes"])}</td>'
            f'<td class="nowrap">{_ops_html(h["name"])}</td></tr>')
    table1 = (
        '<div class="table-scroll"><table class="hub-table"><thead><tr>'
        '<th>#</th><th>主体</th><th>类型</th><th>状态</th><th>跨档</th><th>连接度</th><th>覆盖档案</th><th>操作</th>'
        f'</tr></thead><tbody>{"".join(rows1)}</tbody></table></div>'
    ) if rows1 else '<p class="muted">尚无跨档主体（每份档案至少需要与另一份共享主体）。</p>'
    more1 = (f'<p class="muted">显示前 60 / 共 {len(bridges)} 个跨档主体；完整明细可直接查 DuckDB 或使用块检索。</p>'
             if len(bridges) > 60 else "")

    grp_of = {"institution": "org", "investor": "org", "company": "company", "person": "person"}
    rows2 = []
    for i, h in enumerate(radar[:80], 1):
        rows2.append(
            f'<tr data-hub-kind="{grp_of.get(h["type"], "other")}">'
            f'<td class="hub-rank num">{_pad(i)}</td>'
            f'<td>{_entity_link(h["name"])}</td>'
            f'<td><span class="type-tag">{E(_TYPE_LABEL.get(h["type"], h["type"] or "其他"))}</span></td>'
            f'<td><span class="hub-bar"><i style="width:{round(100 * h["docs"] / max_docs)}%"></i></span> <b class="num">{h["docs"]}</b></td>'
            f'<td class="num">{h["deg"]}</td>'
            f'<td>{_chips(h["codes"])}</td>'
            f'<td class="nowrap"><span class="hub-ops">{_entity_link(h["name"], "反查")}'
            f' · <a href="/atlas?focus={quote(h["name"], safe="")}">图谱</a>'
            f' · <a href="/?q={quote(h["name"], safe="")}">检索</a></span></td></tr>')
    radar_pills = (
        '<div class="filter-pills" id="hub-kind-pills">'
        '<button type="button" class="active" data-hub-filter="all">全部</button>'
        '<button type="button" data-hub-filter="org">机构与投资方</button>'
        '<button type="button" data-hub-filter="company">公司</button>'
        '<button type="button" data-hub-filter="person">人物</button>'
        '</div>'
    )
    table2 = (radar_pills +
              '<div class="table-scroll"><table class="hub-table" id="radar-table"><thead><tr>'
              '<th>#</th><th>主体</th><th>类型</th><th>被指向档案</th><th>连接度</th><th>覆盖档案</th><th>操作</th>'
              f'</tr></thead><tbody>{"".join(rows2)}</tbody></table></div>'
              ) if rows2 else '<p class="muted">没有未建档的跨档主体——所有高频边界都已建档。</p>'
    more2 = (f'<p class="muted">显示前 80 / 共 {len(radar)} 个边界主体 · 判定口径：同名主体跨 ≥2 档出现且不属于任何已建档公司；各简称变体会以全名单独成行，下一轮挖完即并入。</p>'
             if len(radar) > 0 else "")

    etf = _etf_pending(8)
    etf_rows = "".join(
        f'<tr><td>{_co_link(e["code"], e["name"] or e["code"])}</td>'
        f'<td class="muted">{E(e["etf"])}</td>'
        f'<td class="num">{e["weight"]:.2f}%</td>'
        f'<td><a href="/?q={quote(e["name"] or e["code"], safe="")}">检索</a>'
        f' · <a href="/atlas?focus={quote(e["name"] or e["code"], safe="")}">图谱</a></td></tr>'
        for e in etf)
    etf_sec = (
        '<section class="section last"><div class="section-head"><div><span class="eyebrow">待挖队列</span>'
        '<h2>ETF 成分股候挖</h2></div><p>来自 data/mine/etf_pending.json · 按最新权重去重</p></div>'
        '<div class="table-scroll"><table><thead><tr><th>股票</th><th>所属 ETF</th><th>权重</th><th>操作</th></tr></thead>'
        f'<tbody>{etf_rows}</tbody></table></div></section>'
    ) if etf_rows else ""

    stats = _stat_html([
        (len(bridges), "个跨档主体"),
        (len(bridges) - len(radar), "个已建档枢纽"),
        (len(radar), "个待挖边界主体"),
        (bridges[0]["docs"] if bridges else 0, "最高跨档数"),
    ])
    body = f"""<section class="section hero">
<div class="eyebrow">网络红利 <span>{date.today().isoformat()}</span></div>
<h1>资本枢纽榜</h1>
<p class="hero-subtitle">跨档案出现 ≥2 次的主体按跨档数与连接度排行——它们是档案湖从"单司报告集"长成"资本网络"的桥梁。点主体进合并视图，「图谱」直达全景图聚焦。</p>
<div class="hero-actions">
  <a class="primary" href="/atlas">进入全景图谱 <span>→</span></a>
  <a class="secondary" href="/">公司清单</a>
</div>
{stats}
</section>
<section class="section">
<div class="section-head"><div><span class="eyebrow">跨档枢纽</span><h2>已涌现的网络桥梁</h2></div>
<p>跨档 = 出现的档案数 · 连接度 = 参与的关系边（全库去重）</p></div>
{table1}
{more1}
</section>
<section class="section">
<div class="section-head"><div><span class="eyebrow">扩散雷达</span><h2>下一轮圆心候选</h2></div>
<p>频繁被已建档公司指向、但自身尚未独立建档的边界主体</p></div>
{table2}
{more2}
</section>
{etf_sec}"""
    return _layout("资本枢纽榜", body, side)


def _network_panel(cc: str) -> str:
    """单司出版物级关系网络工作台（左 HiDPI Canvas + 右 300px 常驻详情栏 + 底实时路径链）。"""
    try:
        cnt = rm.con().execute(
            "SELECT count(*) FROM relationships WHERE company_code=?", [cc]
        ).fetchone()[0]
    except Exception:
        cnt = 0
    if not cnt:
        return ""
    short = cc.split(".")[0]
    legend = "".join(
        f'<span><i style="background:{_TYPE_VAR.get(t, "var(--muted)")}"></i>{E(_TYPE_LABEL.get(t, t))}</span>'
        for t in ("company", "person", "institution", "investor", "brand")
    )
    return (
        f'<div class="network-panel graph-canvas-panel" data-scope="company" '
        f'data-company-code="{E(cc)}" data-default-layout="force" '
        f'data-graph-url="/api/graph/company/{quote(short, safe="")}">'
        '<div class="net-toolbar">'
        '<div class="net-views">'
        '<button type="button" class="active" data-layout="force">神经网络</button>'
        '<button type="button" data-layout="hierarchy">股权穿透树</button>'
        '<button type="button" data-layout="radial">星环视图</button>'
        '</div>'
        '<div class="net-search-box">'
        '<input type="search" class="net-search-input" placeholder="搜索主体、人物、机构…">'
        '<div class="net-search-dd" hidden></div>'
        '</div>'
        '<button type="button" class="net-toolbar-btn" data-net-action="export">PNG ↓</button>'
        '<button type="button" class="net-toolbar-btn" data-net-action="fullscreen">全屏 ↗</button>'
        '</div>'
        '<div class="net-subbar"><div class="net-filters net-rel-filters"></div></div>'
        '<div class="network-main">'
        '<div class="network-canvas-col">'
        f'<div class="net-legend">{legend}'
        '<span><i class="legend-edge"></i>实线=股权/投资 · 虚线=家族/任职 · 线宽=持股%</span></div>'
        '<div class="canvas-stage">'
        '<canvas aria-label="交互式关系网络"></canvas>'
        '<div class="zoom-tools">'
        '<button type="button" data-net-zoom="in" title="放大">＋</button>'
        '<button type="button" data-net-zoom="out" title="缩小">−</button>'
        '<button type="button" data-net-zoom="reset" title="适配画布">适配</button>'
        '<button type="button" data-net-zoom="root" title="回到中心">中心</button>'
        '</div>'
        '<div class="canvas-hint">点节点看右栏与路径 · 点连线查口径 · Shift+点两点算穿透 · 拖拽重排</div>'
        '</div>'
        '<div class="network-path"></div>'
        '</div>'
        '<aside class="network-inspector" aria-label="主体与关系详情"></aside>'
        '</div></div>'
    )


def _claims_html(cc: str, name_map: dict[str, str]) -> str:
    try:
        rows = rm.con().execute(
            "SELECT claim_id, text, kind, effective_at, as_of, entity_ids, source_ids "
            "FROM claims WHERE company_code=? ORDER BY claim_id", [cc]).fetchall()
    except Exception:
        return ""
    if not rows:
        return ""
    cards = []
    for cid, text, kind, eff, asof, eids_raw, sids_raw in rows:
        k = (kind or "fact").lower()
        k_lbl = "FACT · 事实" if k == "fact" else "ANALYSIS · 分析"
        dt = _fmt(eff or asof)
        e_chips = ""
        try:
            eids = _json.loads(eids_raw) if eids_raw else []
            e_chips = "".join(
                f'<button type="button" class="entity-chip" data-inspect-entity="{E(str(eid))}">'
                f'{E(name_map.get(str(eid), str(eid)))}</button>'
                for eid in eids[:5]
            )
        except Exception:
            pass
        s_chips = ""
        try:
            sids = _json.loads(sids_raw) if sids_raw else []
            s_chips = "".join(
                f'<button type="button" class="type-tag" data-inspect-source="{E(str(sid))}">{E(str(sid))}</button>'
                for sid in sids[:5]
            )
        except Exception:
            pass
        cards.append(
            f'<article class="claim-card" data-kind="{E(k)}">'
            f'<div class="claim-top"><span class="claim-badge">{E(k_lbl)}</span>'
            f'{f"<span class=num>{dt}</span>" if dt else ""}</div>'
            f'<div class="claim-text">{E(text or "")}</div>'
            f'<div class="claim-foot">{e_chips}{s_chips}</div></article>'
        )
    return (
        '<div class="filter-pills" style="margin:0 0 18px">'
        '<button type="button" class="active" data-claim-filter="">全部主张</button>'
        '<button type="button" data-claim-filter="fact">仅看事实 (FACT)</button>'
        '<button type="button" data-claim-filter="analysis">仅看分析 (ANALYSIS)</button>'
        '</div>'
        f'<div class="claims-grid">{"".join(cards)}</div>'
    )


def _entity_ego_svg(name: str, records: list[dict]) -> str:
    cos, seen = [], set()
    for r in records:
        cc = str(r.get("company_code", ""))
        if cc and cc not in seen:
            seen.add(cc)
            cos.append((cc, str(r.get("type", "")), str(r.get("summary", "") or "")))
    if not cos:
        return ""
    W, H = 900.0, 260.0 if len(cos) <= 4 else 340.0
    cx, cy = W / 2, H / 2
    rx, ry = W * 0.34, H * 0.34
    lines, nodes = [], []
    for k, (cc, typ, summary) in enumerate(cos):
        ang = (2 * math.pi * k / len(cos)) - math.pi / 2
        x = cx + rx * math.cos(ang)
        y = cy + ry * math.sin(ang)
        lines.append(
            f'<line class="net-edge" data-u="0" data-v="{k + 1}"'
            f' x1="{cx:.1f}" y1="{cy:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke-width="1.5" opacity="0.65"></line>'
        )
        tip = f"{cc}（{_TYPE_LABEL.get(typ, typ)}）" + (f"：{summary[:80]}" if summary else "")
        short = cc.split(".")[0]
        nodes.append(
            f'<a class="net-node" data-idx="{k + 1}" data-tip="{E(tip)}" href="/company/{quote(short, safe="")}">'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="var(--net-institution)"><title>{E(tip)}</title></circle>'
            f'<text x="{x + 12:.1f}" y="{y + 4:.1f}" font-size="12">{E(cc)}</text></a>'
        )
    center_lbl = name if len(name) <= 14 else name[:14] + "…"
    nodes.append(
        f'<g class="net-node" data-idx="0" data-tip="{E(name)}（命中 {len(cos)} 家公司）">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="12" fill="var(--net-company)" stroke="var(--paper)" stroke-width="3"></circle>'
        f'<text x="{cx:.1f}" y="{cy + 27:.1f}" text-anchor="middle" font-size="12" font-weight="600">{E(center_lbl)}</text></g>'
    )
    return (
        '<div class="network-panel"><div class="net-stage">'
        f'<svg viewBox="0 0 {int(W)} {int(H)}" role="img" aria-label="主体跨公司关联图">'
        f'<g class="net-viewport"><g>{"".join(lines)}</g><g>{"".join(nodes)}</g></g></svg></div>'
        '<div class="net-hint"><span>拖拽节点重排 · 点击周边公司直达对应档案</span><span class="net-hover-info"></span></div></div>'
    )


def _timeline_html(cc: str) -> str:
    try:
        rows = rm.con().execute(
            "SELECT date, title, text, sources FROM timeline "
            "WHERE company_code=? ORDER BY date", [cc]).fetchall()
    except Exception:
        return ""
    if not rows:
        return ""
    items = []
    for dt, title, text, srcs in rows:
        refs = ""
        try:
            ids = _json.loads(srcs) if srcs else []
            refs = "".join(
                f'<button type="button" class="type-tag" data-inspect-source="{E(str(s))}">{E(str(s))}</button>'
                for s in ids[:6]
            )
        except Exception:
            pass
        refs_html = f'<div class="tl-refs">{refs}</div>' if refs else ""
        items.append(
            f'<div class="timeline-item"><time>{_fmt(dt)}</time>'
            f'<h3>{_fmt(title)}</h3><p>{E(text or "")}</p>{refs_html}</div>')
    return f'<div class="timeline">{"".join(items)}</div>'


def _build_dossier_json(cc: str, rels: list[dict]) -> tuple[dict[str, str], str]:
    """组装供右侧全息检查器抽屉消费的 JSON（实体字段 + 来源摘录 + 关系）。"""
    name_map: dict[str, str] = {}
    ent_dict: dict[str, dict] = {}
    src_dict: dict[str, dict] = {}
    try:
        for eid, name, typ, summary, aliases_raw, fields_raw in rm.con().execute(
            "SELECT entity_id, name, type, summary, aliases, fields_json "
            "FROM entities WHERE company_code=?", [cc]
        ).fetchall():
            name_map[eid] = name
            try:
                aliases = _json.loads(aliases_raw) if aliases_raw else []
            except Exception:
                aliases = []
            try:
                fields = _json.loads(fields_raw) if fields_raw else []
            except Exception:
                fields = []
            ent_dict[eid] = {
                "entity_id": eid,
                "name": name,
                "type": typ or "",
                "type_label": _TYPE_LABEL.get(typ or "", typ or ""),
                "summary": summary or "",
                "aliases": aliases if isinstance(aliases, list) else [],
                "fields": fields if isinstance(fields, list) else [],
            }
    except Exception:
        pass
    try:
        for sid, title, pub, kind, pd, url, loc, exc in rm.con().execute(
            "SELECT source_id, title, publisher, kind, published_at, url, locator, excerpt "
            "FROM sources WHERE company_code=?", [cc]
        ).fetchall():
            src_dict[str(sid)] = {
                "source_id": str(sid),
                "title": title or "",
                "publisher": pub or "",
                "kind": kind or "",
                "published_at": str(pd) if pd else "",
                "url": url or "",
                "locator": loc or "",
                "excerpt": exc or "",
            }
    except Exception:
        pass
    payload = {"entities": ent_dict, "sources": src_dict, "relationships": rels}
    script = f'<script type="application/json" id="dossier-data">{_safe_json_embed(payload)}</script>'
    return name_map, script


def _render_raw_refs(sids) -> str:
    if not sids or not isinstance(sids, list):
        return ""
    seen, out = set(), []
    for s in sids:
        k = str(s or "").strip()
        if k and k not in seen:
            seen.add(k)
            out.append(f'<button type="button" class="source-ref" data-inspect-source="{E(k)}">{E(k)} ↗</button>')
    return f'<div class="source-refs">{"".join(out)}</div>' if out else ""


def _render_raw_entity_links(eids, name_map: dict[str, str], type_map: dict[str, str]) -> str:
    if not eids or not isinstance(eids, list):
        return ""
    seen, out = set(), []
    for eid in eids:
        k = str(eid or "").strip()
        if not k or k in seen or k not in name_map:
            continue
        seen.add(k)
        c = _TYPE_VAR.get(type_map.get(k, ""), "var(--muted)")
        out.append(
            f'<button type="button" class="entity-link" data-inspect-entity="{E(k)}">'
            f'<i class="dot" style="background:{c}"></i>{E(name_map[k])} ↗</button>'
        )
    return f'<div class="entity-links">{"".join(out)}</div>' if out else ""


def _render_raw_chart(chart: dict) -> str:
    if not isinstance(chart, dict) or not chart.get("rows"):
        return ""
    palette = ["#126c60", "#b77b57", "#7194ad", "#9ca276", "#93809c"]
    rows = chart.get("rows") or []
    labels = []
    max_tot = 1.0
    for row in rows:
        tot = 0.0
        for s in (row.get("segments") or []):
            try:
                v = float(s.get("value", 0))
                if v >= 0:
                    tot += v
                    nm = str(s.get("name", ""))
                    if nm and nm not in labels:
                        labels.append(nm)
            except Exception:
                pass
        if tot > max_tot:
            max_tot = tot
    unit = str(chart.get("unit") or "")
    legend = "".join(
        f'<span><i style="background:{palette[i % len(palette)]}"></i>{E(lb)}</span>'
        for i, lb in enumerate(labels)
    )
    bar_rows = []
    for row in rows:
        segs = row.get("segments") or []
        tot = sum(float(s.get("value", 0)) for s in segs if isinstance(s.get("value"), (int, float)) and s.get("value") >= 0)
        seg_html = []
        for s in segs:
            try:
                v = float(s.get("value", 0))
            except Exception:
                continue
            if v < 0:
                continue
            nm = str(s.get("name", ""))
            ci = labels.index(nm) if nm in labels else 0
            pct = v / max_tot * 100.0
            txt = f"{v:g}" if pct > 13 else ""
            seg_html.append(
                f'<span class="chart-bar-seg" style="width:{pct:.1f}%;background:{palette[ci % len(palette)]}" '
                f'title="{E(nm)}：{v:g} {E(unit)}">{E(txt)}</span>'
            )
        bar_rows.append(
            f'<div class="chart-bar-row"><span class="chart-bar-label">{E(str(row.get("label", "")))}</span>'
            f'<div class="chart-bar-track">{"".join(seg_html)}</div><strong>{tot:g}</strong></div>'
        )
    note = f'<p class="muted" style="font-size:11px;margin-top:10px">{E(str(chart.get("note")))}</p>' if chart.get("note") else ""
    return (
        f'<figure class="data-chart"><figcaption>{E(str(chart.get("title", "")))}'
        f'{f"<small>单位：{E(unit)}</small>" if unit else ""}</figcaption>'
        f'<div class="chart-legend">{legend}</div>{"".join(bar_rows)}{note}'
        f'{_render_raw_refs(chart.get("sources"))}</figure>'
    )


def _render_raw_table(tbl: dict) -> str:
    if not isinstance(tbl, dict) or not tbl.get("headers"):
        return ""
    ths = "".join(f"<th>{E(str(h))}</th>" for h in tbl.get("headers", []))
    trs = []
    for row in (tbl.get("rows") or []):
        cells = row.get("cells") if isinstance(row, dict) else row
        if not isinstance(cells, list):
            continue
        tds = "".join(f"<td>{E(str(c if c is not None else ''))}</td>" for c in cells)
        if isinstance(row, dict) and row.get("sources"):
            tds += f'<td>{_render_raw_refs(row.get("sources"))}</td>'
        trs.append(f"<tr>{tds}</tr>")
    return f'<div class="table-scroll"><table><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def _render_raw_sections(raw_sections: list, name_map: dict[str, str], type_map: dict[str, str]) -> tuple[list[tuple[str, str, bool]], str, str]:
    """将 raw_json.sections 渲染为原作者风格的研报章节、流程轴、堆叠条形图与阅读入口。"""
    if not raw_sections:
        return [], "", ""
    nav_items = []
    reading_links = []
    sec_htmls = []
    for i, sec in enumerate(raw_sections, 1):
        sid = str(sec.get("id") or f"sec-{i}")
        title = str(sec.get("title") or f"章节 {i}")
        kicker = str(sec.get("kicker") or "调查方向")
        nav_items.append((title, f"#{sid}", False))
        reading_links.append(f'<a class="reading-entry" href="#{E(sid)}"><span>{_pad(i)}</span>{E(title)}</a>')
        intro = f'<p class="section-intro">{E(str(sec.get("intro")))}</p>' if sec.get("intro") else ""
        blocks = []
        for b in (sec.get("blocks") or []):
            is_wide = bool(b.get("steps") or b.get("chart") or b.get("table"))
            bparts = []
            if b.get("title"):
                bparts.append(f'<h3>{E(str(b["title"]))}</h3>')
            if b.get("text"):
                bparts.append(f'<p>{E(str(b["text"]))}</p>')
            if b.get("chart"):
                bparts.append(_render_raw_chart(b["chart"]))
            if b.get("table"):
                bparts.append(_render_raw_table(b["table"]))
            if b.get("steps"):
                st_items = []
                for st in b["steps"]:
                    sh = f'<h4>{E(str(st["title"]))}</h4>' if st.get("title") else ""
                    sp = f'<p>{E(str(st["text"]))}</p>' if st.get("text") else ""
                    st_items.append(f'<li>{sh}{sp}{_render_raw_refs(st.get("sources"))}</li>')
                bparts.append(f'<ol class="steps">{"".join(st_items)}</ol>')
            bparts.append(_render_raw_entity_links(b.get("entity_ids"), name_map, type_map))
            bparts.append(_render_raw_refs(b.get("sources")))
            blocks.append(f'<article class="content-block{" wide" if is_wide else ""}">{"".join(bparts)}</article>')
        sec_htmls.append(
            f'<section class="section" id="{E(sid)}">'
            f'<div class="section-head"><div><span class="eyebrow">{_pad(i)} · {E(kicker)}</span>'
            f'<h2>{E(title)}</h2></div></div>{intro}'
            f'<div class="block-grid">{"".join(blocks)}</div></section>'
        )
    reading_grid = f'<div class="reading-grid">{"".join(reading_links)}</div>' if reading_links else ""
    return nav_items, reading_grid, "".join(sec_htmls)


def _dorg_section(raw_doc: dict) -> str:
    """从档案事实渲染「董监高名单」：person 实体 + 任职(employment)/持股关系。
    薪酬/风险库内无则显示 —（挖掘入库后可补）。"""
    ents = raw_doc.get("entities") or []
    rels = raw_doc.get("relationships") or []
    persons = [e for e in ents if isinstance(e, dict) and str(e.get("type")) == "person"]
    if not persons:
        return (
            '<section class="section" id="dorg">'
            '<div class="section-head"><div><span class="eyebrow">董事会 · 监事 · 高管</span><h2>董监高名单</h2></div>'
            '<p>本档案暂未收录董监高（person）实体；补录后在此按职务展列姓名/任职起止/持股/薪酬/风险</p></div>'
            '<p class="muted">（本档案未收录人物实体，暂无名单）</p></section>')
    by_id = {str(e.get("id")): e for e in ents if isinstance(e, dict)}
    emp: dict[str, list] = {}
    hold: dict[str, list] = {}
    for r in rels:
        if not isinstance(r, dict):
            continue
        frm = str(r.get("from") or "")
        p = by_id.get(frm)
        if not p or str(p.get("type")) != "person":
            continue
        typ = str(r.get("type") or "")
        lbl = str(r.get("label") or "")
        if typ in ("employment", "任职", "position"):
            emp.setdefault(frm, []).append((lbl, _fmt(r.get("date"))))
        elif typ in ("ownership", "control", "investment"):
            hold.setdefault(frm, []).append((lbl, r.get("percent")))

    def pick(e, keys):
        for f in (e.get("fields") or []):
            if isinstance(f, dict) and any(k in str(f.get("label") or "") for k in keys):
                return str(f.get("value") or "")
        return ""

    def _imp(e):
        try:
            return -float(e.get("importance") or 0)
        except (TypeError, ValueError):
            return 0
    persons.sort(key=_imp)
    rows = []
    for e in persons[:40]:
        pid = str(e.get("id"))
        nm = str(e.get("name") or pid)
        duties = "；".join(l for l, _ in emp.get(pid, []) if l) or pick(e, ["职务", "职位", "角色"]) or str(e.get("role") or "")
        dates = "；".join(d for _, d in emp.get(pid, []) if d)
        holds = "；".join(f"{l}{' ' + str(p) + '%' if isinstance(p, (int, float)) else ''}"
                         for l, p in hold.get(pid, [])) or pick(e, ["持股", "间接持股", "直接持股"])
        salary = pick(e, ["薪酬", "报酬"])
        risk = pick(e, ["风险", "失信", "被执行", "限高", "涉诉"])
        link = f'<a href="/entity?name={quote(nm, safe="")}">{E(nm)}</a>'
        rows.append(
            f'<tr><td>{link}</td><td>{E(duties) or "—"}</td>'
            f'<td class="muted nowrap">{E(dates) or "—"}</td><td>{E(holds) or "—"}</td>'
            f'<td class="num">{E(salary) or "—"}</td><td>{E(risk) or "—"}</td></tr>')
    return (
        '<section class="section" id="dorg">'
        '<div class="section-head"><div><span class="eyebrow">董事会 · 监事 · 高管</span><h2>董监高名单</h2></div>'
        '<p>按档案事实展列：职务 / 任职起止 / 持股；薪酬·风险未入库的显示 —（挖掘后可补）。点姓名进个人档案</p></div>'
        '<div class="table-scroll"><table><thead><tr><th>姓名</th><th>职务</th><th>任职起止</th>'
        '<th>持股</th><th>薪酬</th><th>风险</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div></section>')


def company(request):
    code = request.path_params["code"]
    try:
        d = rm.get_company(code)
    except Exception as e:
        body = f'<section class="section hero"><h1>读取失败</h1><p class="hero-subtitle">{E(str(e))}</p></section>'
        return _layout("读取失败", body, _home_side(""))
    if not d.get("found"):
        body = (f'<section class="section hero"><div class="eyebrow">公司档案</div><h1>未找到 {E(code)}</h1>'
                '<p class="hero-subtitle"><a href="/">返回公司清单</a></p></section>')
        return _layout("未找到", body, _home_side(""))

    cc = d["company_code"]
    rels = d.get("relationships") or []
    name_map, dossier_script = _build_dossier_json(cc, rels)

    # 读取 raw_json 恢复原作者研报级富内容（sections / why_it_matters / entity_ids / sources / hero_card）
    raw_doc: dict = {}
    type_map: dict[str, str] = {}
    try:
        r_row = rm.con().execute("SELECT raw_json FROM documents WHERE company_code=?", [cc]).fetchone()
        if r_row and r_row[0]:
            raw_doc = _json.loads(r_row[0])
        for eid, typ in rm.con().execute("SELECT entity_id, type FROM entities WHERE company_code=?", [cc]).fetchall():
            type_map[str(eid)] = str(typ or "")
    except Exception:
        pass

    raw_meta = raw_doc.get("meta") or {}
    findings = raw_doc.get("findings") or d.get("findings") or []
    questions = raw_doc.get("questions") or d.get("questions") or []
    metrics = raw_doc.get("metrics") or d.get("metrics") or []

    def nm_btn(eid) -> str:
        eid_s = str(eid or "")
        name = str(name_map.get(eid_s, eid_s)).strip()
        if not name:
            return ""
        if eid_s in name_map:
            return (
                f'<button type="button" class="inspect-link" data-inspect-entity="{E(eid_s)}">{E(name)}</button> '
                f'<a class="muted" href="/entity?name={quote(name, safe="")}" title="跨公司反查">↗</a>'
            )
        return _entity_link(name)

    try:
        srcs = rm.con().execute(
            "SELECT source_id, title, publisher, kind, published_at, url, locator, excerpt FROM sources "
            "WHERE company_code=? ORDER BY source_id", [cc]).fetchall()
    except Exception:
        srcs = []
    net_html = _network_panel(cc)
    dorg_html = _dorg_section(raw_doc)
    claims_html = _claims_html(cc, name_map)
    tl_html = _timeline_html(cc)
    sec_nav, reading_grid, raw_sections_html = _render_raw_sections(raw_doc.get("sections") or [], name_map, type_map)
    try:
        sim = rm.similar(str(cc).split(".")[0])
    except Exception:
        sim = {"available": False}
    has_sim = bool(sim.get("available") and sim.get("similar"))

    entries = [("公司判断", "#overview", True)]
    if net_html:
        entries.append(("关系网络", "#network", False))
    if dorg_html:
        entries.append(("董监高名单", "#dorg", False))
    entries.extend(sec_nav)
    if claims_html:
        entries.append(("事实核验台", "#claims", False))
    if questions:
        entries.append(("核心问答", "#questions", False))
    if tl_html:
        entries.append(("时间线", "#timeline", False))
    if rels:
        entries.append(("关系明细", "#relations", False))
    if srcs:
        entries.append(("资料来源", "#sources", False))
    if has_sim:
        entries.append(("相似公司", "#similar", False))
    if WEB_AUTH_ENABLED:
        entries.append(("退出登录", "/logout", False))

    # 首屏右侧主体概览卡（hero-card，吸收原作者首屏视觉重心）
    root_id = str(raw_meta.get("root_id") or "")
    root_ent = next((e for e in (raw_doc.get("entities") or []) if str(e.get("id")) == root_id), None)
    hero_card_html = ""
    if root_ent:
        rt = str(root_ent.get("type") or "company")
        role_html = f'<p>{E(str(root_ent["role"]))}</p>' if root_ent.get("role") else ""
        hero_card_html = (
            f'<div class="hero-card">'
            f'<span class="type-tag"><i class="dot" style="background:{_TYPE_VAR.get(rt, "var(--teal)")}"></i>{E(_TYPE_LABEL.get(rt, rt))}</span>'
            f'<h3>{E(str(root_ent.get("name") or d.get("title", "")))}</h3>'
            f'{role_html}'
            f'{_render_raw_refs(root_ent.get("sources"))}'
            f'<div style="margin-top:14px;display:flex;gap:8px;flex-wrap:wrap">'
            f'<button type="button" class="entity-link" data-inspect-entity="{E(root_id)}">完整主体档案 ↗</button>'
            f'<a class="entity-link" href="/compare?codes={quote(cc.split(".")[0], safe="")}">加入对比 ↗</a></div></div>'
        )

    subtitle = str(raw_meta.get("subtitle") or f"{cc} · 深度背景调查档案")
    hero_left = f'''<div>
<h1>{E(d.get("title", ""))}</h1>
<p class="hero-subtitle">{E(subtitle)}</p>
<div class="hero-actions">
  <a class="primary" href="#network">探索关系网络 <span>↓</span></a>
  <a class="secondary" href="#questions">核心问答 ↓</a>
  <a class="secondary" href="/compare?codes={quote(cc.split(".")[0], safe="")}">并排对比</a>
</div></div>'''

    hero = [f'''<section class="section hero" id="overview">
<div class="eyebrow">公司画像与关键判断 <span>截至 {_fmt(d.get("as_of"))}</span></div>
<div class="{"hero-grid" if hero_card_html else ""}">{hero_left}{hero_card_html}</div>''']

    if d.get("summary"):
        hero.append(f'<article class="judgment"><div class="eyebrow">公司判断</div><p>{E(d["summary"])}</p></article>')
    if metrics:
        cells = "".join(
            f'<div class="business-metric"><span>{_fmt(m.get("label"))}</span>'
            f'<strong>{_fmt(m.get("value"))}</strong>'
            f'{"<small>" + _fmt(m.get("detail")) + "</small>" if m.get("detail") else ""}'
            f'{_render_raw_refs(m.get("sources"))}</div>'
            for m in metrics)
        hero.append(f'<div class="business-metrics">{cells}</div>')
    hero.append(_stat_html([
        (_scalar("SELECT count(*) FROM entities WHERE company_code=?", (cc,)), "个主体"),
        (len(rels), "条关系事实"),
        (len(srcs), "个来源"),
        (len(questions), "组核心问答"),
    ]))
    if findings:
        items = "".join(
            f'<article class="finding"><span class="item-number">{_pad(i)}</span>'
            f'<h3>{_fmt(f.get("title"))}</h3><p>{E(f.get("text") or "")}</p>'
            f'{_render_raw_entity_links(f.get("entity_ids"), name_map, type_map)}'
            f'{_render_raw_refs(f.get("sources"))}</article>'
            for i, f in enumerate(findings, 1))
        hero.append(f'<div id="findings"></div><div class="findings">{items}</div>')
    if reading_grid:
        hero.append(reading_grid)
    hero.append("</section>")

    secs = ["".join(hero)]
    if net_html:
        secs.append('<section class="section" id="network">'
                    '<div class="section-head"><div><span class="eyebrow">神经网络式拓扑</span><h2>关系网络</h2></div>'
                    '<p>左侧探索图谱，右侧常驻详情栏，底部实时展示回到中心主体的传导路径</p></div>' + net_html + "</section>")
    if dorg_html:
        secs.append(dorg_html)
    if raw_sections_html:
        secs.append(raw_sections_html)
    if claims_html:
        secs.append('<section class="section" id="claims">'
                    '<div class="section-head"><div><span class="eyebrow">可核验主张</span><h2>事实核验台</h2></div>'
                    '<p>区分客观事实（FACT）与分析推断（ANALYSIS），点芯片看原始证据</p></div>'
                    + claims_html + "</section>")
    if questions:
        q_items = []
        for i, q in enumerate(questions, 1):
            q_txt = q.get("question") or q.get("q") or ""
            a_txt = q.get("answer") or q.get("a") or ""
            why = f'<div class="why"><strong>为什么重要</strong>{E(str(q["why_it_matters"]))}</div>' if q.get("why_it_matters") else ""
            ev_list = ""
            if q.get("evidence") and isinstance(q["evidence"], list):
                lis = "".join(
                    f'<li>{E(str(ev.get("text") or ""))}'
                    f'{_render_raw_entity_links(ev.get("entity_ids"), name_map, type_map)}'
                    f'{_render_raw_refs(ev.get("sources"))}</li>'
                    for ev in q["evidence"] if isinstance(ev, dict)
                )
                if lis:
                    ev_list = f'<ul class="evidence-list">{lis}</ul>'
            q_items.append(
                f'<details class="question"{" open" if i == 1 else ""}>'
                f'<summary><span class="item-number">{_pad(i)}</span><span>{E(str(q_txt))}</span></summary>'
                f'<div class="answer">{E(str(a_txt))}{_render_raw_refs(q.get("sources"))}{why}{ev_list}</div></details>'
            )
        secs.append('<section class="section" id="questions">'
                    f'<div class="section-head"><div><span class="eyebrow">{len(questions)} 个核心问题</span><h2>读懂这家公司</h2></div></div>'
                    f'<div class="questions">{"".join(q_items)}</div></section>')
    if tl_html:
        secs.append('<section class="section" id="timeline">'
                    '<div class="section-head"><div><span class="eyebrow">事件与时间</span><h2>时间线</h2></div>'
                    '<p>点击来源编号可在右侧抽屉即时查阅原文摘录</p></div>'
                    + tl_html + "</section>")
    if rels:
        rows = "".join(
            f'<tr><td>{nm_btn(r.get("from"))}</td><td><span class="type-tag">{E(_REL_LABEL.get(str(r.get("type", "")), str(r.get("type", ""))))}</span></td>'
            f'<td>{nm_btn(r.get("to"))}</td><td>{_fmt(r.get("label"))}</td><td class="nowrap num">{_fmt(r.get("percent"))}</td></tr>'
            for r in rels)
        secs.append('<section class="section" id="relations">'
                    '<div class="section-head"><div><span class="eyebrow">逐条关系</span><h2>关系明细</h2></div>'
                    '<p>点击主体名开抽屉详情，点 ↗ 跨公司反查</p></div>'
                    '<div class="table-scroll"><table><thead><tr><th>从</th><th>类型</th><th>指向</th>'
                    f'<th>标注</th><th>比例</th></tr></thead><tbody>{rows}</tbody></table></div></section>')
    if srcs:
        cards = []
        for sid, t, pub, kind, pd, u, loc, exc in srcs:
            title = E(t or "")
            if u and str(u).lower().startswith(("http://", "https://")):
                title = f'<a href="{E(u)}" target="_blank" rel="noopener">{title} ↗</a>'
            meta = "".join(f"<span>{x}</span>" for x in (_fmt(pub), _fmt(kind), _fmt(pd)) if x)
            loc_html = f'<p class="source-locator">定位：{_fmt(loc)}</p>' if loc else ""
            exc_html = f'<p class="source-excerpt">{E(str(exc))}</p>' if exc else ""
            cards.append(
                f'<div class="source-card" id="src-{E(str(sid))}"><div class="source-heading">'
                f'<button type="button" class="source-ref" data-inspect-source="{E(str(sid))}">{E(str(sid))} ↗</button>'
                f'<h3>{title}</h3><span class="type-tag">{_fmt(kind)}</span></div>'
                f'<div class="source-meta">{meta}</div>{loc_html}{exc_html}</div>'
            )
        src_tools = (
            '<div class="source-tools">'
            '<input id="source-filter" type="search" placeholder="筛选来源标题、发布方、摘录或编号…">'
            f'<span id="source-filter-count" class="muted">{len(srcs)} 条</span></div>'
        )
        secs.append('<section class="section" id="sources">'
                    '<div class="section-head"><div><span class="eyebrow">证据来源</span><h2>资料来源</h2></div>'
                    '<p>支持实时关键词过滤与原文摘录查阅</p></div>' + src_tools + "".join(cards) + "</section>")

    if has_sim:
        links = "".join(
            f'<a class="reading-entry" href="/company/{quote(str(s["code"]).split(".")[0], safe="")}">'
            f'<span>{_pad(i)}</span>{_fmt(s["code"])} · 距离 {_fmt(s["distance"])}</a>'
            for i, s in enumerate(sim["similar"], 1))
        secs.append('<section class="section" id="similar">'
                    '<div class="section-head"><div><span class="eyebrow">向量近邻</span><h2>相似公司</h2></div></div>'
                    f'<div class="reading-grid">{links}</div></section>')

    return _layout(d.get("title", cc), "".join(secs), _side(entries), extra_scripts=dossier_script)


def atlas(request):
    """档案湖全景图谱：面向万级公司的按需子图 Canvas 2D 视图 + 常驻右栏 + 底部路径链。"""
    focus = (request.query_params.get("focus") or "").strip()
    total_cos = _scalar("SELECT count(*) FROM documents")
    total_ents = _scalar("SELECT count(*) FROM entities")
    legend = "".join(
        f'<span><i style="background:{_TYPE_VAR.get(t, "var(--muted)")}"></i>{E(_TYPE_LABEL.get(t, t))}</span>'
        for t in ("company", "person", "institution", "investor", "brand")
    )
    panel = (
        '<div class="network-panel graph-canvas-panel" data-scope="atlas" '
        f'data-focus="{E(focus)}" '
        'data-default-layout="radial" data-graph-url="/api/graph/atlas?limit=300">'
        '<div class="net-toolbar">'
        '<div class="net-views">'
        '<button type="button" class="active" data-layout="radial">星环星座</button>'
        '<button type="button" data-layout="force">力导向</button>'
        '</div>'
        '<button type="button" class="net-toolbar-btn" data-net-action="bridges">仅看跨档桥梁</button>'
        '<div class="net-search-box">'
        '<input type="search" class="net-search-input" placeholder="搜索全库主体或公司…">'
        '<div class="net-search-dd" hidden></div>'
        '</div>'
        '<button type="button" class="net-toolbar-btn" data-net-action="export">PNG ↓</button>'
        '<button type="button" class="net-toolbar-btn" data-net-action="fullscreen">全屏 ↗</button>'
        '</div>'
        '<div class="net-subbar">'
        '<div class="net-filters net-co-filters"></div>'
        '<span class="net-status-text">正在加载全景图谱…</span>'
        '</div>'
        '<div class="net-subbar net-pathfinder">'
        '<span class="pf-label">查关系</span>'
        '<input type="search" class="pf-input pf-a" placeholder="主体 A（如 雅戈尔）" aria-label="路径起点主体">'
        '<span class="pf-arrow">⇄</span>'
        '<input type="search" class="pf-input pf-b" placeholder="主体 B（如 浙江省财政厅）" aria-label="路径终点主体">'
        '<button type="button" class="pf-go">追踪路径</button>'
        '<span class="pf-status"></span>'
        '</div>'
        '<div class="network-main">'
        '<div class="network-canvas-col">'
        f'<div class="net-legend">{legend}'
        '<span><i style="background:var(--amber)"></i>琥珀外环=跨公司桥梁主体</span></div>'
        '<div class="canvas-stage tall">'
        '<canvas aria-label="档案湖全景图谱"></canvas>'
        '<div class="zoom-tools">'
        '<button type="button" data-net-zoom="in" title="放大">＋</button>'
        '<button type="button" data-net-zoom="out" title="缩小">−</button>'
        '<button type="button" data-net-zoom="reset" title="适配画布">适配</button>'
        '</div>'
        '<div class="canvas-hint">单击看右栏 · 双击异步展开全库 1 跳邻居 · Shift+点两点算跨司穿透</div>'
        '</div>'
        '<div class="network-path"></div>'
        '</div>'
        '<aside class="network-inspector" aria-label="全景主体详情"></aside>'
        '</div></div>'
    )
    body = f"""<section class="section hero">
<div class="eyebrow">全局视野 <span>Scalable Atlas · Canvas 2D</span></div>
<h1>档案湖全景图谱</h1>
<p class="hero-subtitle">当前全库 {total_cos} 份档案 / {total_ents} 个主体。采用按需子图裁剪 + LOD 分层渲染，支持合并跨公司桥梁主体、双击渐进展开与两点传导路径追踪。</p>
</section>
<section class="section last">{panel}</section>"""
    return _layout("全景图谱", body, _home_side("/atlas"))


def compare(request):
    """多公司并排对比台：支持 2~3 家公司核心摘要、规模条、指标与判断对照。"""
    raw = (request.query_params.get("codes") or "").strip()
    all_cos = rm.list_companies().get("companies", [])
    if raw:
        codes = [c.strip() for c in raw.split(",") if c.strip()][:3]
    else:
        codes = [c["code"].split(".")[0] for c in all_cos[:2]]

    dossiers = []
    counts = _company_counts()
    for code in codes:
        d = rm.get_company(code)
        if d.get("found"):
            cc = d["company_code"]
            ec, rc, sc = counts.get(cc, (0, 0, 0))
            d["_counts"] = (ec, rc, sc)
            dossiers.append(d)

    max_e = max([d["_counts"][0] for d in dossiers] + [1])
    max_r = max([d["_counts"][1] for d in dossiers] + [1])
    max_s = max([d["_counts"][2] for d in dossiers] + [1])

    # 快速增减对比公司胶囊
    cur_shorts = [d["company_code"].split(".")[0] for d in dossiers]
    pills = []
    for c in all_cos:
        sh = c["code"].split(".")[0]
        if sh in cur_shorts:
            nxt = [x for x in cur_shorts if x != sh]
            cls = "active"
        else:
            nxt = (cur_shorts + [sh])[:3]
            cls = ""
        href = "/compare?codes=" + quote(",".join(nxt), safe=",")
        lbl = c["title"].split("·")[0].split("（")[0].strip()[:10]
        pills.append(f'<a class="{cls}" href="{href}">{E(sh)} {E(lbl)}</a>')

    cols_html = []
    for d in dossiers:
        cc = d["company_code"]
        ec, rc, sc = d["_counts"]
        bars = (
            f'<div class="bar-row"><div class="bar-row-top"><span>主体数</span><strong class="num">{ec}</strong></div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{ec / max_e * 100:.0f}%"></div></div></div>'
            f'<div class="bar-row"><div class="bar-row-top"><span>关系事实</span><strong class="num">{rc}</strong></div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{rc / max_r * 100:.0f}%"></div></div></div>'
            f'<div class="bar-row"><div class="bar-row-top"><span>证据来源</span><strong class="num">{sc}</strong></div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{sc / max_s * 100:.0f}%"></div></div></div>'
        )
        ms = "".join(
            f'<div class="kv-item"><div class="kv-label">{_fmt(m.get("label"))}</div>'
            f'<div class="kv-val"><strong>{_fmt(m.get("value"))}</strong>'
            f'{f" <span class=muted>{_fmt(m.get(chr(100)+chr(101)+chr(116)+chr(97)+chr(105)+chr(108)))}</span>" if m.get("detail") else ""}</div></div>'
            for m in (d.get("metrics") or [])[:6]
        )
        fs = "".join(
            f'<div class="kv-item"><div class="kv-label">{_fmt(f.get("title"))}</div>'
            f'<div class="kv-val">{E((f.get("text") or "")[:140])}</div></div>'
            for f in (d.get("findings") or [])[:3]
        )
        cols_html.append(
            f'<div class="compare-col">'
            f'<div class="compare-col-head"><div class="eyebrow">{E(cc)} <span>as of {_fmt(d.get("as_of"))}</span></div>'
            f'<h3>{_co_link(cc, d.get("title") or cc)}</h3></div>'
            f'<div><div class="drawer-sec-title">核心摘要</div><p style="font-size:13px;line-height:1.8">{E((d.get("summary") or "")[:260])}</p></div>'
            f'<div><div class="drawer-sec-title">档案体量对比</div>{bars}</div>'
            f'{f"<div><div class=drawer-sec-title>关键指标</div><div class=kv-list>{ms}</div></div>" if ms else ""}'
            f'{f"<div><div class=drawer-sec-title>核心判断</div><div class=kv-list>{fs}</div></div>" if fs else ""}'
            f'</div>'
        )

    grid = (
        f'<div class="compare-grid" style="--cols:{max(len(cols_html), 1)}">{"".join(cols_html)}</div>'
        if cols_html else '<p class="muted">请从上方选择至少 1 家建档公司。</p>'
    )
    body = f"""<section class="section hero">
<div class="eyebrow">横向研究 <span>Compare</span></div>
<h1>多公司并排对比</h1>
<p class="hero-subtitle">点击下方胶囊自由组合（最多 3 家），横向对照核心摘要、档案体量、关键指标与核心判断。</p>
<div class="filter-pills">{"".join(pills)}</div>
</section>
<section class="section last">{grid}</section>"""
    return _layout("多公司对比", body, _home_side("/compare"))


def _entity_merged_data(con, name: str) -> dict:
    """聚合某主体在全库的关系：邻居（分持股方向）、按司分组的关系总账。"""
    rows = con.execute(
        "SELECT r.company_code, r.type, r.label, r.percent, r.date, r.status, "
        "ef.name AS fn, et.name AS tn, ef.type AS ft, et.type AS tt "
        "FROM relationships r "
        "JOIN entities ef ON ef.company_code = r.company_code AND ef.entity_id = r.from_id "
        "JOIN entities et ON et.company_code = r.company_code AND et.entity_id = r.to_id "
        "WHERE ef.name = ? OR et.name = ? "
        "ORDER BY r.company_code, r.rel_id", [name, name]).fetchall()
    nb: dict[tuple[str, str], dict] = {}
    groups: dict[str, list[dict]] = {}
    codes: set[str] = set()
    for cc, typ, lab, pct, dt, st, fn, tn, ft, tt in rows:
        codes.add(cc)
        direction = "out" if fn == name else ("in" if tn == name else "other")
        other = tn if fn == name else fn
        other_type = tt if fn == name else ft
        key = (other, direction)
        e = nb.setdefault(key, {"name": other, "dir": direction, "type": other_type or "",
                                "pcts": [], "codes": set()})
        if pct is not None:
            try:
                e["pcts"].append(float(pct))
            except (TypeError, ValueError):
                pass
        e["codes"].add(cc)
        groups.setdefault(cc, []).append({
            "from": fn, "to": tn, "type": typ or "other",
            "label": lab or "", "percent": pct, "date": dt, "status": st or "",
        })
    neighbors = []
    for (other, _d), e in nb.items():
        neighbors.append({
            "name": other, "dir": e["dir"], "type": e["type"],
            "pct": max(e["pcts"]) if e["pcts"] else None,
            "codes": sorted(e["codes"]),
        })
    neighbors.sort(key=lambda x: (0 if x["dir"] != "other" else 1, -(x["pct"] or 0)))
    return {"name": name, "rows": len(rows), "codes": sorted(codes),
            "neighbors": neighbors, "groups": groups}


def _entity_merged_svg(name: str, neighbors: list[dict]) -> str:
    """跨档案合并星图：左列=持股来源（他人→主体），右列=对外持股（主体→他人）。"""
    left = [n for n in neighbors if n["dir"] == "in"]
    right = [n for n in neighbors if n["dir"] == "out"]
    if not left and not right:
        return ""
    W = 960.0
    rows = max(len(left), len(right), 1)
    H = max(300.0, 110.0 + rows * 44.0)
    cx, cy = W / 2, H / 2 + 14
    parts = [
        '<text x="170" y="30" text-anchor="middle" font-size="11" fill="var(--muted)">持股来源 → 本主体</text>',
        f'<text x="{W - 170:.0f}" y="30" text-anchor="middle" font-size="11" fill="var(--muted)">本主体 → 对外持股</text>',
    ]

    def _pct_lbl(p) -> str:
        if p is None:
            return ""
        return (f"{p:.2f}".rstrip("0").rstrip(".")) + "%"

    def place(nodes: list[dict], side: str) -> None:
        for k, n in enumerate(nodes):
            y = 84.0 + (k + 0.5) * ((H - 130.0) / max(len(nodes), 1))
            x = 170.0 if side == "in" else W - 170.0
            color = _TYPE_VAR.get(n["type"], "var(--net-institution)")
            tip = (n["name"] + f"（{_TYPE_LABEL.get(n['type'], n['type'] or '主体')}）"
                   + f" · 跨 {len(n['codes'])} 档 · " + (_pct_lbl(n["pct"]) or "比例未披露"))
            short = n["name"] if len(n["name"]) <= 17 else n["name"][:17] + "…"
            anchor = "end" if side == "in" else "start"
            tx = x - 13 if side == "in" else x + 13
            pct_lbl = _pct_lbl(n["pct"])
            mid_x = (cx + x) / 2
            mid_y = (cy + y) / 2
            if pct_lbl:
                parts.append(
                    f'<text x="{mid_x:.1f}" y="{mid_y - 4:.1f}" text-anchor="middle" '
                    f'font-size="10.5" fill="var(--teal)" font-weight="600">{E(pct_lbl)}</text>')
            parts.append(
                f'<line class="net-edge" x1="{cx:.1f}" y1="{cy:.1f}" x2="{x:.1f}" y2="{y:.1f}" '
                f'stroke-width="1.6" opacity="0.55"></line>')
            parts.append(
                f'<a class="net-node" data-tip="{E(tip)}" href="/entity?name={quote(n["name"], safe="")}">'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="{color}"><title>{E(tip)}</title></circle>'
                f'<text x="{tx:.1f}" y="{y + 4:.1f}" text-anchor="{anchor}" font-size="11.5">{E(short)}</text>'
                f'<text x="{tx:.1f}" y="{y + 17:.1f}" text-anchor="{anchor}" font-size="9.5" '
                f'fill="var(--muted)">{E(n["codes"][0].split(".")[0] + (" +%d" % (len(n["codes"]) - 1) if len(n["codes"]) > 1 else ""))}</text></a>')

    place(left, "in")
    place(right, "out")
    center_lbl = name if len(name) <= 16 else name[:16] + "…"
    parts.append(
        f'<g class="net-node" data-tip="{E(name)}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="13" '
        f'fill="var(--net-company)" stroke="var(--paper)" stroke-width="3"></circle>'
        f'<text x="{cx:.1f}" y="{cy + 30:.1f}" text-anchor="middle" font-size="12" font-weight="600">'
        f'{E(center_lbl)}</text></g>')
    return (
        '<div class="network-panel entity-merged-svg"><div class="net-stage">'
        f'<svg viewBox="0 0 {int(W)} {int(H)}" role="img" aria-label="主体跨档案合并星图">'
        f'<g class="net-viewport"><g>{"".join(parts)}</g></g></svg></div>'
        '<div class="net-hint"><span>左＝向本主体持股的来源主体，右＝本主体对外持股 · 点周边主体继续反查</span>'
        '<span class="net-hover-info"></span></div></div>'
    )


def entity(request):
    name = (request.query_params.get("name") or "").strip()
    ent_form = (
        '<form class="searchbar" action="/entity" method="get">'
        f'<input type="search" name="name" placeholder="输入自然人、机构、品牌或公司名反查…" value="{E(name)}">'
        '<button class="btn" type="submit">反查主体</button></form>'
    )
    side = _home_side("/entity")
    if not name:
        body = (f'<section class="section hero"><div class="eyebrow">主体反查</div><h1>跨公司主体反查</h1>'
                f'<p class="hero-subtitle">按主体名称模糊匹配，汇总其在全库所有公司档案中的关联记录；精确命中时升级为跨档案合并视图。</p>{ent_form}</section>')
        return _layout("主体反查", body, side)
    merged = None
    try:
        exact = rm.con().execute(
            "SELECT company_code, entity_id, name, type, summary FROM entities WHERE name = ? LIMIT 200",
            [name]).fetchall()
        if exact:
            merged = _entity_merged_data(rm.con(), name)
            merged["records"] = [
                {"company_code": cc, "entity_id": eid, "name": nm, "type": t, "summary": s or ""}
                for cc, eid, nm, t, s in exact]
    except Exception:
        merged = None

    if merged is not None and merged["rows"] > 0:
        docs_n = len(merged["codes"])
        n_in = sum(1 for n in merged["neighbors"] if n["dir"] == "in")
        n_out = sum(1 for n in merged["neighbors"] if n["dir"] == "out")
        svg = _entity_merged_svg(name, merged["neighbors"])
        doc_title: dict[str, str] = {}
        try:
            for cc, t in rm.con().execute(
                    "SELECT company_code, title FROM documents").fetchall():
                doc_title[cc] = t or cc
        except Exception:
            pass
        group_cards = []
        for cc in sorted(merged["groups"]):
            rels = merged["groups"][cc]
            lines = []
            for rel in rels:
                pct_lbl = ""
                if rel["percent"] is not None:
                    try:
                        pct_txt = (f"{float(rel['percent']):.2f}").rstrip("0").rstrip(".")
                        pct_lbl = f"<b>{pct_txt}%</b> "
                    except (TypeError, ValueError):
                        pct_lbl = ""
                lines.append(
                    f'<div class="entity-rel-line">{pct_lbl}{_entity_link(rel["from"])} → {_entity_link(rel["to"])} '
                    f'<span class="type-tag">{E(_REL_LABEL.get(rel["type"], rel["type"]))}</span>'
                    + (f' {E(rel["label"])}' if rel["label"] else "")
                    + (f' <span class="muted">{_fmt(rel["date"])}</span>' if rel["date"] else "")
                    + "</div>")
            group_cards.append(
                f'<div class="entity-group"><div class="entity-group-head">'
                f'{_co_link(cc)}<span class="co-code">{E(doc_title.get(cc, cc))}</span>'
                f'<span class="muted">{len(rels)} 条关系</span></div>{"".join(lines)}</div>')
        rec_rows = "".join(
            f'<tr><td class="nowrap">{_co_link(r["company_code"])}</td>'
            f'<td><span class="type-tag">{E(_TYPE_LABEL.get(r["type"], r["type"]))}</span></td>'
            f'<td>{_fmt(r["summary"])}</td></tr>'
            for r in merged["records"])
        stats = _stat_html([
            (docs_n, "份档案"),
            (merged["rows"], "条跨档关系"),
            (n_in + n_out, "个持股邻居"),
            (len(merged["neighbors"]) - n_in - n_out, "个其他关联主体"),
        ])
        body = f"""<section class="section hero">
<div class="eyebrow">主体反查 · 合并视图 <span>{date.today().isoformat()}</span></div>
<h1>{E(name)}</h1>
<p class="hero-subtitle">该主体在全库 {docs_n} 份档案中精确命中，以下为跨档案合并后的关系总账与星图。</p>
{ent_form}
{stats}
</section>
<section class="section"><div class="section-head"><div><span class="eyebrow">跨档案合并星图</span><h2>持股来源与对外持股</h2></div>
<p>比例取该方向的最大披露值 · 悬停看档数与备注</p></div>{svg if svg else '<p class="muted">该主体暂无带方向的持股关系（仅出现于其他关系类型）。</p>'}</section>
<section class="section"><div class="section-head"><div><span class="eyebrow">关系总账</span><h2>按公司档案分组</h2></div></div>{"".join(group_cards)}</section>
<section class="section last"><div class="section-head"><div><span class="eyebrow">原始记录</span><h2>各档案中的实体条目</h2></div></div>
<div class="table-scroll"><table><thead><tr><th>公司</th><th>类型</th><th>摘要</th></tr></thead><tbody>{rec_rows}</tbody></table></div></section>"""
        return _layout(f"主体：{name}", body, side)

    try:
        res = rm.get_entity(name)
    except Exception as e:
        body = f'<section class="section hero"><h1>查询失败</h1><p class="hero-subtitle">{E(str(e))}</p>{ent_form}</section>'
        return _layout("查询失败", body, side)
    records = res.get("results", [])
    ego_html = _entity_ego_svg(name, records)
    cand_names = sorted({str(r.get("name") or "") for r in records if r.get("name")})
    cands_html = ""
    if cand_names:
        cands_html = ('<div class="entity-cands">' + "".join(
            f'<a class="type-tag" href="/entity?name={quote(n, safe="")}">{E(n)}</a>'
            for n in cand_names[:12]) + '</div><p class="muted">点候选全名进入跨档案合并视图（精确命中）。</p>')
    rows = "".join(
        f'<tr><td class="nowrap">{_co_link(r.get("company_code", ""))}</td>'
        f'<td>{_entity_link(r.get("name", ""))}</td>'
        f'<td><span class="type-tag">{E(_TYPE_LABEL.get(str(r.get("type", "")), str(r.get("type", ""))))}</span></td>'
        f'<td>{_fmt(r.get("summary"))}</td></tr>'
        for r in records)
    table = ('<div class="table-scroll"><table><thead><tr><th>公司</th><th>主体名</th><th>类型</th>'
             f'<th>摘要</th></tr></thead><tbody>{rows}</tbody></table></div>') if rows else '<p class="muted">无命中。</p>'
    ego_sec = (
        '<section class="section"><div class="section-head"><div><span class="eyebrow">跨公司辐射</span>'
        '<h2>关联分布</h2></div></div>' + ego_html + '</section>'
    ) if ego_html else ""
    body = f"""<section class="section hero">
<div class="eyebrow">主体反查 <span>{date.today().isoformat()}</span></div>
<h1>{E(name)}</h1>
<p class="hero-subtitle">模糊命中 {res.get("count", 0)} 条跨公司记录——输入完整名称可进入跨档案合并视图。</p>
{ent_form}
{cands_html}
</section>
{ego_sec}
<section class="section last"><div class="section-head"><div><span class="eyebrow">明细</span><h2>关联记录</h2></div></div>{table}</section>"""
    return _layout(f"主体：{name}", body, side)


async def api_quick(request):
    try:
        lst = rm.list_companies()
        return JSONResponse({"companies": lst.get("companies", [])})
    except Exception:
        return JSONResponse({"companies": []})


def _parse_json_list(raw) -> list:
    if not raw:
        return []
    if isinstance(raw, list):
        return raw
    try:
        v = _json.loads(raw)
        return v if isinstance(v, list) else []
    except Exception:
        return []


async def api_graph_company(request):
    """单司结构化子图接口（供 Canvas 2D 引擎消费，含边来源与持股比例）。"""
    code = request.path_params["code"]
    try:
        doc = rm.con().execute(
            "SELECT company_code, title FROM documents WHERE company_code LIKE ? LIMIT 1",
            [f"{code}%"],
        ).fetchone()
        if not doc:
            return JSONResponse({"found": False, "nodes": [], "edges": []})
        cc, title = doc
        ents = rm.con().execute(
            "SELECT entity_id, name, short_name, type, summary FROM entities "
            "WHERE company_code=? ORDER BY entity_id", [cc],
        ).fetchall()
        rels = rm.con().execute(
            "SELECT rel_id, from_id, to_id, type, label, percent, date, status, sources "
            "FROM relationships WHERE company_code=? ORDER BY rel_id", [cc],
        ).fetchall()
    except Exception as e:
        return JSONResponse({"found": False, "error": str(e), "nodes": [], "edges": []}, status_code=500)

    valid_ids = {e[0] for e in ents}
    deg: dict[str, int] = {e[0]: 0 for e in ents}
    rel_counts: dict[str, int] = {}
    edges = []
    for rid, f, t, typ, lab, pct, dt, st, srcs in rels:
        if f not in valid_ids or t not in valid_ids or f == t:
            continue
        deg[f] = deg.get(f, 0) + 1
        deg[t] = deg.get(t, 0) + 1
        rt = typ or "other"
        rel_counts[rt] = rel_counts.get(rt, 0) + 1
        edges.append({
            "id": str(rid),
            "source": str(f),
            "target": str(t),
            "type": rt,
            "type_label": _REL_LABEL.get(rt, rt),
            "label": lab or "",
            "percent": float(pct) if pct is not None else None,
            "date": str(dt) if dt else "",
            "status": st or "",
            "sources": _parse_json_list(srcs),
        })
    root_id = max(deg, key=lambda k: deg[k]) if deg else ""
    nodes = []
    for eid, name, short, typ, summary in ents:
        nodes.append({
            "id": str(eid),
            "eid": str(eid),
            "name": name or str(eid),
            "short": (short or name or str(eid)).strip(),
            "type": typ or "company",
            "type_label": _TYPE_LABEL.get(typ or "", typ or ""),
            "summary": (summary or "")[:200],
            "company_code": cc,
            "deg": deg.get(eid, 0),
            "is_root": (eid == root_id),
        })
    rel_types = [
        {"id": k, "label": _REL_LABEL.get(k, k), "count": v}
        for k, v in sorted(rel_counts.items(), key=lambda x: -x[1])
    ]
    return JSONResponse({
        "found": True,
        "scope": "company",
        "company_code": cc,
        "title": title,
        "root_id": root_id,
        "nodes": nodes,
        "edges": edges,
        "rel_types": rel_types,
    })


async def api_graph_atlas(request):
    """全景按需子图接口：支持万级库度数裁剪、跨公司桥梁主体合并与关键词/公司切片。"""
    q = (request.query_params.get("q") or "").strip()
    co_filter = (request.query_params.get("company") or "").strip()
    bridges_only = request.query_params.get("bridges_only") in ("1", "true", "yes")
    try:
        limit = max(30, min(2000, int(request.query_params.get("limit") or 260)))
    except ValueError:
        limit = 260

    try:
        con = rm.con()
        total_cos = con.execute("SELECT count(*) FROM documents").fetchone()[0]
        total_ents = con.execute("SELECT count(*) FROM entities").fetchone()[0]
        total_rels = con.execute("SELECT count(*) FROM relationships").fetchone()[0]

        where_co = ""
        params: list = []
        if co_filter:
            where_co = "WHERE company_code LIKE ?"
            params.append(f"{co_filter}%")
        docs = con.execute(
            f"SELECT company_code, title FROM documents {where_co} ORDER BY company_code LIMIT 200",
            params,
        ).fetchall()
        doc_map = {c: t for c, t in docs}
        if not doc_map:
            return JSONResponse({
                "scope": "atlas", "nodes": [], "edges": [], "companies": [],
                "stats": {"total_companies": total_cos, "total_entities": total_ents, "total_edges": total_rels, "bridges": 0},
            })

        # 统计跨公司共享主体（桥梁节点）
        bridge_rows = con.execute("""
            SELECT name, count(DISTINCT company_code) AS cc_cnt
            FROM entities GROUP BY name HAVING cc_cnt >= 2
        """).fetchall()
        bridge_counts = {r[0]: r[1] for r in bridge_rows}

        co_list = list(doc_map.keys())
        ph = ",".join("?" for _ in co_list)
        ent_rows = con.execute(
            f"SELECT company_code, entity_id, name, short_name, type, summary "
            f"FROM entities WHERE company_code IN ({ph})", co_list,
        ).fetchall()
        rel_rows = con.execute(
            f"SELECT company_code, rel_id, from_id, to_id, type, label, percent, date, status, sources "
            f"FROM relationships WHERE company_code IN ({ph})", co_list,
        ).fetchall()
    except Exception as e:
        return JSONResponse({"error": str(e), "nodes": [], "edges": []}, status_code=500)

    # 按归一化主体名合并跨公司节点，单司内部节点用 name 作为全局 ID
    eid_to_canon: dict[tuple[str, str], str] = {}
    node_map: dict[str, dict] = {}
    for cc, eid, name, short, typ, summary in ent_rows:
        cname = (name or str(eid)).strip()
        nid = f"ent:{cname}"
        eid_to_canon[(cc, eid)] = nid
        if nid not in node_map:
            node_map[nid] = {
                "id": nid,
                "name": cname,
                "short": (short or cname).strip(),
                "type": typ or "company",
                "type_label": _TYPE_LABEL.get(typ or "", typ or ""),
                "summary": (summary or "")[:180],
                "company_code": cc,
                "companies": [cc],
                "deg": 0,
                "is_bridge": bridge_counts.get(cname, 0) >= 2,
                "is_hub": False,
            }
        else:
            if cc not in node_map[nid]["companies"]:
                node_map[nid]["companies"].append(cc)
                node_map[nid]["is_bridge"] = len(node_map[nid]["companies"]) >= 2

    # 边构建与度数统计
    raw_edges = []
    for cc, rid, f, t, typ, lab, pct, dt, st, srcs in rel_rows:
        u = eid_to_canon.get((cc, f))
        v = eid_to_canon.get((cc, t))
        if not u or not v or u == v:
            continue
        node_map[u]["deg"] += 1
        node_map[v]["deg"] += 1
        rt = typ or "other"
        raw_edges.append({
            "id": f"{cc}:{rid}",
            "source": u,
            "target": v,
            "type": rt,
            "type_label": _REL_LABEL.get(rt, rt),
            "label": lab or "",
            "percent": float(pct) if pct is not None else None,
            "date": str(dt) if dt else "",
            "status": st or "",
            "company_code": cc,
            "sources": _parse_json_list(srcs),
        })

    # 标记每家公司的中心节点（度数最高）
    for cc in doc_map:
        cands = [n for n in node_map.values() if cc in n["companies"]]
        if cands:
            top = max(cands, key=lambda x: x["deg"])
            top["is_hub"] = True

    # 按条件筛选 + 优先级裁剪（桥梁节点 > 中心节点 > 关键词命中 > 高连接度）
    nodes_all = list(node_map.values())
    if q:
        ql = q.lower()
        hit_ids = {n["id"] for n in nodes_all if ql in n["name"].lower() or ql in n["company_code"].lower()}
        # 保留命中节点的 1 跳邻居
        nbr_ids = set(hit_ids)
        for e in raw_edges:
            if e["source"] in hit_ids:
                nbr_ids.add(e["target"])
            elif e["target"] in hit_ids:
                nbr_ids.add(e["source"])
        nodes_all = [n for n in nodes_all if n["id"] in nbr_ids]
    if bridges_only:
        b_ids = {n["id"] for n in nodes_all if n["is_bridge"]}
        keep = set(b_ids)
        for e in raw_edges:
            if e["source"] in b_ids or e["target"] in b_ids:
                keep.add(e["source"]); keep.add(e["target"])
        nodes_all = [n for n in nodes_all if n["id"] in keep]

    nodes_all.sort(key=lambda n: (1 if n["is_bridge"] else 0, 1 if n["is_hub"] else 0, n["deg"]), reverse=True)
    kept_nodes = nodes_all[:limit]
    kept_ids = {n["id"] for n in kept_nodes}
    kept_edges = [e for e in raw_edges if e["source"] in kept_ids and e["target"] in kept_ids]

    rel_counts: dict[str, int] = {}
    for e in kept_edges:
        rel_counts[e["type"]] = rel_counts.get(e["type"], 0) + 1
    rel_types = [{"id": k, "label": _REL_LABEL.get(k, k), "count": v}
                 for k, v in sorted(rel_counts.items(), key=lambda x: -x[1])]

    return JSONResponse({
        "scope": "atlas",
        "nodes": kept_nodes,
        "edges": kept_edges,
        "rel_types": rel_types,
        "companies": [{"code": c, "title": t.split("·")[0].split("（")[0].strip()[:12]} for c, t in docs],
        "stats": {
            "total_companies": total_cos,
            "total_entities": total_ents,
            "total_edges": total_rels,
            "loaded_nodes": len(kept_nodes),
            "loaded_edges": len(kept_edges),
            "bridges": len(bridge_counts),
        },
    })


async def api_graph_expand(request):
    """渐进式展开：按主体名查询全库 1 跳关联，动态合并到前端画布。"""
    name = (request.query_params.get("name") or "").strip()
    if not name:
        return JSONResponse({"nodes": [], "edges": []})
    try:
        con = rm.con()
        hits = con.execute(
            "SELECT company_code, entity_id, name, short_name, type, summary "
            "FROM entities WHERE name = ? OR short_name = ? LIMIT 30",
            [name, name],
        ).fetchall()
        if not hits:
            hits = con.execute(
                "SELECT company_code, entity_id, name, short_name, type, summary "
                "FROM entities WHERE name LIKE ? LIMIT 20",
                [f"%{name}%"],
            ).fetchall()
        if not hits:
            return JSONResponse({"nodes": [], "edges": []})

        nodes_out: dict[str, dict] = {}
        edges_out: list[dict] = []
        seen_edges: set[str] = set()
        for cc, eid, ename, short, typ, summary in hits:
            rels = con.execute(
                "SELECT rel_id, from_id, to_id, type, label, percent, date, status, sources "
                "FROM relationships WHERE company_code=? AND (from_id=? OR to_id=?) LIMIT 40",
                [cc, eid, eid],
            ).fetchall()
            need_eids = {eid}
            for _, f, t, *_ in rels:
                need_eids.add(f); need_eids.add(t)
            ph = ",".join("?" for _ in need_eids)
            einfo = {
                r[0]: r for r in con.execute(
                    f"SELECT entity_id, name, short_name, type, summary FROM entities "
                    f"WHERE company_code=? AND entity_id IN ({ph})",
                    [cc] + list(need_eids),
                ).fetchall()
            }
            for _id, (oeid, oname, oshort, otyp, osum) in einfo.items():
                nid = f"ent:{(oname or oeid).strip()}"
                if nid not in nodes_out:
                    nodes_out[nid] = {
                        "id": nid,
                        "name": (oname or oeid).strip(),
                        "short": (oshort or oname or oeid).strip(),
                        "type": otyp or "company",
                        "type_label": _TYPE_LABEL.get(otyp or "", otyp or ""),
                        "summary": (osum or "")[:180],
                        "company_code": cc,
                        "deg": 1,
                    }
            for rid, f, t, rtyp, lab, pct, dt, st, srcs in rels:
                if f not in einfo or t not in einfo or f == t:
                    continue
                u = f"ent:{(einfo[f][1] or f).strip()}"
                v = f"ent:{(einfo[t][1] or t).strip()}"
                ekey = f"{cc}:{rid}"
                if ekey in seen_edges:
                    continue
                seen_edges.add(ekey)
                rt = rtyp or "other"
                edges_out.append({
                    "id": ekey,
                    "source": u,
                    "target": v,
                    "type": rt,
                    "type_label": _REL_LABEL.get(rt, rt),
                    "label": lab or "",
                    "percent": float(pct) if pct is not None else None,
                    "date": str(dt) if dt else "",
                    "status": st or "",
                    "company_code": cc,
                    "sources": _parse_json_list(srcs),
                })
        return JSONResponse({"nodes": list(nodes_out.values()), "edges": edges_out})
    except Exception as e:
        return JSONResponse({"error": str(e), "nodes": [], "edges": []}, status_code=500)


async def api_graph_resolve(request):
    """主体名 → 全库同名主体候选（精确命中优先，再按跨档数与名称长度）。"""
    q = (request.query_params.get("q") or "").strip()
    if not q:
        return JSONResponse({"found": False, "candidates": []})
    try:
        rows = rm.con().execute(
            "SELECT name, min(type) AS type, count(DISTINCT company_code) AS docs "
            "FROM entities WHERE name LIKE ? GROUP BY name "
            "ORDER BY CASE WHEN name = ? THEN 0 WHEN name LIKE ? THEN 1 ELSE 2 END, "
            "docs DESC, length(name) ASC LIMIT 8",
            [f"%{q}%", q, f"{q}%"]).fetchall()
    except Exception as e:
        return JSONResponse({"found": False, "error": str(e), "candidates": []}, status_code=500)
    return JSONResponse({
        "found": bool(rows),
        "candidates": [{"name": n, "type": t or "",
                        "type_label": _TYPE_LABEL.get(t or "", t or ""),
                        "docs": int(d)} for n, t, d in rows],
    })


async def api_graph_path(request):
    """后端 BFS 计算两点间最短关联路径（支持穿透比例乘积），返回节点/边明细供前端并图高亮。"""
    src = (request.query_params.get("from") or "").strip()
    dst = (request.query_params.get("to") or "").strip()
    cc = (request.query_params.get("company") or "").strip()
    if not src or not dst or src == dst:
        return JSONResponse({"found": False, "nodes": [], "edges": []})
    try:
        con = rm.con()
        if cc:
            rels = con.execute(
                "SELECT rel_id, from_id, to_id, type, label, percent FROM relationships WHERE company_code=?",
                [cc],
            ).fetchall()
            adj: dict[str, list[tuple]] = {}
            for rid, f, t, typ, lab, pct in rels:
                adj.setdefault(str(f), []).append((str(t), str(rid), typ or "", lab or "", pct))
                adj.setdefault(str(t), []).append((str(f), str(rid), typ or "", lab or "", pct))
        else:
            ent_map = {
                (c, e): f"ent:{(n or e).strip()}"
                for c, e, n in con.execute("SELECT company_code, entity_id, name FROM entities").fetchall()
            }
            rels = con.execute(
                "SELECT company_code, rel_id, from_id, to_id, type, label, percent FROM relationships"
            ).fetchall()
            adj = {}
            for c, rid, f, t, typ, lab, pct in rels:
                u, v = ent_map.get((c, f)), ent_map.get((c, t))
                if not u or not v or u == v:
                    continue
                ek = f"{c}:{rid}"
                adj.setdefault(u, []).append((v, ek, typ or "", lab or "", pct))
                adj.setdefault(v, []).append((u, ek, typ or "", lab or "", pct))
        # BFS 最短路径（最多 6 跳）
        from collections import deque
        q = deque([(src, [src], [])])
        visited = {src}
        while q:
            cur, pnodes, pedges = q.popleft()
            if len(pedges) >= 6:
                continue
            for nxt, ek, typ, lab, pct in adj.get(cur, []):
                if nxt in visited:
                    continue
                nn = pnodes + [nxt]
                ne = pedges + [{"id": ek, "source": cur, "target": nxt,
                                "type": typ, "label": lab, "percent": pct}]
                if nxt == dst:
                    pcts = [e["percent"] for e in ne if e["percent"] is not None]
                    eff = None
                    if pcts and len(pcts) == len(ne):
                        prod = 1.0
                        for p in pcts:
                            prod *= float(p) / 100.0
                        eff = round(prod * 100.0, 2)
                    if cc:
                        eids = [i for i in nn]
                        nodes_out = []
                        if eids:
                            marks = ",".join("?" * len(eids))
                            rows = con.execute(
                                f"SELECT entity_id, name, type, summary FROM entities "
                                f"WHERE company_code=? AND entity_id IN ({marks})", [cc] + eids,
                            ).fetchall()
                            emap = {str(e): {"id": str(e), "name": nm or str(e),
                                             "type": typ2 or "other",
                                             "type_label": _TYPE_LABEL.get(typ2 or "", typ2 or ""),
                                             "summary": (sm or "")[:180]}
                                    for e, nm, typ2, sm in rows}
                            nodes_out = [emap.get(i, {"id": i, "name": i, "type": "other"}) for i in eids]
                    else:
                        names = [i.split("ent:", 1)[1] if i.startswith("ent:") else i for i in nn]
                        marks = ",".join("?" * len(names))
                        rows = con.execute(
                            f"SELECT name, min(type) AS t, count(DISTINCT company_code) AS d "
                            f"FROM entities WHERE name IN ({marks}) GROUP BY name", names,
                        ).fetchall()
                        nmap = {n: {"id": f"ent:{n}", "name": n, "type": t or "other",
                                    "type_label": _TYPE_LABEL.get(t or "", t or ""),
                                    "docs": int(d)} for n, t, d in rows}
                        nodes_out = [nmap.get(i, {"id": i, "name": i, "type": "other"}) for i in nn]
                    return JSONResponse({
                        "found": True,
                        "hops": len(ne),
                        "node_ids": nn,
                        "edge_ids": [e["id"] for e in ne],
                        "nodes": nodes_out,
                        "edges": ne,
                        "effective_percent": eff,
                    })
                visited.add(nxt)
                q.append((nxt, nn, ne))
        return JSONResponse({"found": False, "node_ids": [], "edge_ids": []})
    except Exception as e:
        return JSONResponse({"found": False, "error": str(e)}, status_code=500)


async def healthz(request):
    return PlainTextResponse("ok")


def _alive(url: str) -> bool:
    try:
        urllib.request.urlopen(url.rstrip("/") + "/health", timeout=2)
        return True
    except Exception:
        return False


def _tag(ok: bool, yes: str = "正常", no: str = "未就绪") -> str:
    style = "" if ok else ' style="color:#a17739;border-color:#e3d3b4;background:#f7f1e3"'
    return f'<span class="type-tag"{style}>{E(yes if ok else no)}</span>'


def config_page(request):
    db = os.environ.get("RESEARCH_DB", "research.duckdb")
    docs = _scalar("SELECT count(*) FROM documents")
    chunks = _scalar("SELECT count(*) FROM chunks")
    vectors = _scalar("SELECT count(*) FROM chunks WHERE embedding IS NOT NULL")
    embed_up = _alive("http://127.0.0.1:8080")
    rerank_on = os.environ.get("TEI_RERANK_ENABLED", "1") != "0"
    rerank_up = _alive("http://127.0.0.1:8081") if rerank_on else False
    llm_on = bool(os.environ.get("LLM_BASE_URL") or os.environ.get("AI_BASE_URL"))

    def row(name: str, key: str, ok: bool, hint: str, yes: str = "正常", no: str = "未就绪") -> str:
        return (f"<tr><td>{E(name)}</td><td><code>{E(key)}</code></td><td>{_tag(ok, yes, no)}</td>"
                f'<td class="muted">{E(hint)}</td></tr>')

    status_rows = "".join([
        row("事实层数据库", db, docs > 0, f"{docs} 家公司 / {chunks} 块 / {vectors} 条向量"),
        row("TEI embedding", "TEI_EMBED_URL", embed_up,
            ":8080 正常" if embed_up else "不可用：检索退化为纯 FTS"),
        row("TEI rerank", "TEI_RERANK_ENABLED", rerank_up or not rerank_on,
            "已关闭（RRF 排序，省内存）" if not rerank_on else
            (":8081 正常" if rerank_up else "已启用但不可达：检索退化为 RRF")),
        row("RAG LLM", "LLM_BASE_URL / LLM_MODEL", llm_on,
            "未配置：answer 降级为带引用的抽取式"),
        row("浏览页鉴权", "MCP_AUTH_TOKENS", True,
            "已启用（登录后免重输，见 /login）" if WEB_AUTH_ENABLED else "未配置：内网免登录模式",
            "已启用", "未启用"),
    ])

    guide = [
        ("模型（约 4.5GB）", ".env: TEI_MODEL_DIR / TEI_RERANK_MODEL_DIR",
         "README「全新克隆首跑」有下载命令；或 scripts/bootstrap.py --download-models"),
        ("同花顺·快查密钥", "KUAICHA_API_KEY（宿主侧）",
         "iFinD 终端→工具→常用工具→数据 MCP→开通试用→仅密钥；见 skills/capital-network-investigation/references/config-registry.md §2"),
        ("风鸟企业查询", "FN_API_KEY（服务端 .env）",
         "风鸟 Web 端「账户设置 > API Key」生成；MCP 里 discover(\"风鸟\") 后 call(\"fengniao\")"),
        ("爱企查 MCP", "AQC_API_KEY（服务端 .env）",
         "agent.aiqicha.com 开通；MCP 里 discover(\"企业\") 后 call(\"aqc\")"),
        ("88查 sidecar", "http://127.0.0.1:8866/login（手机号/微信扫码，自动检测）",
         "compose 服务 cha88；登录态存 data/88cha-profile；MCP 里 call(\"88cha\") 查询，未登录也能查基础信息"),
        ("企查查 QCC", "宿主 MCP 设置（OAuth）", "无需本地密钥；授权后以完整登记名/18 位代码查询"),
        ("CCTV 搜索", "CCTV_KEY（api.cctv.mba）", "该服务控制台申请/购买；可选通道"),
        ("行情旁证库", "MARKET_DB（~/.dossier-lake.local.json）", "可选：十大股东/财务结构化核验"),
        ("调查技能包", "skills/ 目录", "安装到 ~/.qoder/skills 或 ~/.claude/skills；见 skills/README.md"),
        ("内存控制", "TEI_RERANK_ENABLED / TEI_*_ARGS",
         "不跑 rerank 省约 2.6GB；tokenization-workers 默认已压到 2"),
    ]
    guide_rows = "".join(
        f'<tr><td>{E(a)}</td><td><code>{E(b)}</code></td><td class="muted">{E(c)}</td></tr>'
        for a, b, c in guide)

    # ── 档案体检：逐档完整度（实体/关系/claims/来源/向量）与 as_of 新鲜度 ──
    today_d = date.today()
    health_rows: list[str] = []
    n_stale = n_noclaim = n_nosrc = n_bademb = 0
    try:
        doc_rows = rm.con().execute("""
            SELECT d.company_code, d.as_of, d.embed_status,
                   (SELECT count(*) FROM entities e WHERE e.company_code = d.company_code),
                   (SELECT count(*) FROM relationships r WHERE r.company_code = d.company_code),
                   (SELECT count(*) FROM chunks c WHERE c.company_code = d.company_code),
                   (SELECT count(*) FROM chunks c WHERE c.company_code = d.company_code
                      AND c.embedding IS NULL),
                   (SELECT count(*) FROM claims cl WHERE cl.company_code = d.company_code),
                   (SELECT count(*) FROM sources s WHERE s.company_code = d.company_code)
            FROM documents d ORDER BY d.as_of ASC, d.company_code""").fetchall()
    except Exception:
        doc_rows = []
    for cc, as_of, est, ne, nr, nc, nnull, ncl, ns in doc_rows:
        age = (today_d - as_of).days if as_of else 9999
        flags: list[str] = []
        emb_bad = (est != "done") or nnull > 0
        if emb_bad:
            flags.append(f"向量缺失 {nnull} 块" if nnull else f"embed={est}")
            n_bademb += 1
        if age > 90:
            flags.append(f"as_of 超期 {age}d")
            n_stale += 1
        elif age > 30:
            flags.append(f"as_of 偏旧 {age}d")
            n_stale += 1
        if ncl == 0:
            flags.append("缺 claims")
            n_noclaim += 1
        if ns == 0:
            flags.append("缺来源")
            n_nosrc += 1
        flag_span = (f' <span class="muted" style="font-size:10.5px">{E("；".join(flags))}</span>'
                     if flags else "")
        health_rows.append(
            f'<tr><td class="nowrap">{_co_link(cc)}</td>'
            f'<td class="num">{ne}</td><td class="num">{nr}</td><td class="num">{nc}</td>'
            f'<td class="num">{ncl}</td><td class="num">{ns}</td>'
            f'<td class="nowrap">{"⚠ " + str(nnull) if nnull else "✓"}</td>'
            f'<td class="muted nowrap">{_fmt(as_of)} · {age}d</td>'
            f'<td class="nowrap">{_tag(not flags, "健康", f"{len(flags)} 项注意")}{flag_span}</td></tr>')
    vec_pct = round(100 * vectors / chunks) if chunks else 0
    health_stats = _stat_html([
        (len(doc_rows), "份档案体检"),
        (f"{vec_pct}%", "向量覆盖"),
        (n_noclaim, "份缺 claims"),
        (n_stale, "份 as_of 超 30 天"),
    ])
    verify_note = ""
    vp = HERE / "data" / "mine" / "web_cross_verify.md"
    if vp.exists():
        excerpt = ""
        try:
            for ln in vp.read_text(encoding="utf-8").splitlines():
                ln = ln.strip()
                if ln and not ln.startswith("#"):
                    excerpt = ln[:150]
                    break
        except Exception:
            pass
        mt = time.strftime("%Y-%m-%d %H:%M", time.localtime(vp.stat().st_mtime))
        verify_note = (f'<p class="muted">交叉验证笔记 <code>data/mine/web_cross_verify.md</code>'
                       f'（更新于 {mt}）：{E(excerpt)}…</p>')

    body = f"""<section class="section hero">
<div class="eyebrow">配置自检 <span>{date.today().isoformat()}</span></div>
<h1>配置</h1>
<p class="hero-subtitle">服务器侧配置实时状态 + 档案体检 + 新用户配置指引。密钥只显示是否就绪，不显示内容。</p>
</section>
<section class="section">
<div class="section-head"><div><span class="eyebrow">运行状态</span><h2>服务与数据</h2></div></div>
<div class="table-scroll"><table><thead><tr><th>项</th><th>键</th><th>状态</th><th>说明</th></tr></thead>
<tbody>{status_rows}</tbody></table></div>
</section>
<section class="section">
<div class="section-head"><div><span class="eyebrow">档案体检</span><h2>逐档完整度与新鲜度</h2></div>
<p>按 as_of 升序 · 缺向量 / 缺 claims / 缺来源 / as_of 超期都标注意</p></div>
{health_stats}
<div class="table-scroll"><table><thead><tr><th>公司</th><th>实体</th><th>关系</th><th>块</th>
<th>claims</th><th>来源</th><th>向量</th><th>as_of</th><th>体检</th></tr></thead>
<tbody>{"".join(health_rows)}</tbody></table></div>
{verify_note}
</section>
<section class="section last">
<div class="section-head"><div><span class="eyebrow">新用户指引</span><h2>这些配置在哪配</h2></div></div>
<div class="table-scroll"><table><thead><tr><th>配置项</th><th>键 / 位置</th><th>说明</th></tr></thead>
<tbody>{guide_rows}</tbody></table></div>
</section>"""
    side = _home_side("/config")
    return _layout("配置", body, side)


# ── 浏览页鉴权：与 MCP 共用 MCP_AUTH_TOKENS；未配置=内网免登录 ──
COOKIE_NAME = "dl_session"


def _auth_tokens() -> dict[str, str]:
    """name -> sha256(token)，与 research_mcp 同一配置源。"""
    out: dict[str, str] = {}
    for item in os.environ.get("MCP_AUTH_TOKENS", "").strip().split(","):
        item = item.strip()
        if not item:
            continue
        name, sep, tok = item.partition(":")
        if not sep:
            name, tok = "default", item
        out[name] = hashlib.sha256(tok.encode()).hexdigest()
    return out


WEB_AUTH_ENABLED = bool(_auth_tokens())
WEB_SESSION_HOURS = float(os.environ.get("WEB_SESSION_HOURS", "168"))
_SESSION_SECRET = hashlib.sha256(
    ("web-session-v1|" + "|".join(sorted(_auth_tokens().values()))).encode()).digest()


def _match_token(token: str) -> str | None:
    th = hashlib.sha256(token.encode()).hexdigest()
    for name, h in _auth_tokens().items():
        if hmac.compare_digest(h, th):
            return name
    return None


def _sign(body: str) -> str:
    return hmac.new(_SESSION_SECRET, body.encode(), hashlib.sha256).hexdigest()


def _make_session(name: str) -> str:
    payload = _json.dumps({"c": name, "exp": time.time() + WEB_SESSION_HOURS * 3600},
                          separators=(",", ":")).encode()
    body = base64.urlsafe_b64encode(payload).decode().rstrip("=")
    return f"{body}.{_sign(body)}"


def _read_session(value: str) -> str | None:
    try:
        body, sig = value.rsplit(".", 1)
    except ValueError:
        return None
    if not hmac.compare_digest(_sign(body), sig):
        return None
    try:
        data = _json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    except Exception:
        return None
    if float(data.get("exp", 0)) < time.time():
        return None
    name = str(data.get("c", ""))
    return name if name in _auth_tokens() else None


def _login_html(err: str = "", nxt: str = "/") -> str:
    msg = '<div class="login-err">令牌无效，请重试。</div>' if err else ""
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>登录 · dossier-lake</title><link rel="stylesheet" href="/static/report.css"><style>
body{{display:grid;place-items:center;min-height:100vh}}
.login-card{{background:white;border:1px solid var(--line);border-radius:16px;padding:34px 36px;width:min(420px,92vw);box-shadow:0 12px 40px #173c3512}}
.login-brand{{display:flex;gap:11px;align-items:center;font-weight:750;font-size:18px;color:var(--ink)}}
.login-mark{{display:grid;place-items:center;width:38px;height:42px;border-radius:10px 3px 10px 3px;background:var(--ink);color:var(--lime);font-size:30px;box-shadow:4px 4px 0 #dfe9ce}}
.login-sub{{font-size:12px;color:var(--muted);margin:10px 0 22px}}
.login-card input{{width:100%;padding:11px 13px;border:1px solid var(--line);border-radius:9px;font-size:14px;margin-bottom:14px}}
.login-card button{{width:100%;background:var(--ink);color:#fff;border:0;border-radius:9px;padding:11px;font-size:14px;font-weight:600;cursor:pointer}}
.login-err{{color:#a17739;background:#f7f1e3;border:1px solid #e3d3b4;border-radius:8px;padding:8px 12px;font-size:12px;margin-bottom:14px}}
.login-hint{{font-size:11px;color:var(--muted);margin-top:16px;line-height:1.7}}
</style></head><body>
<div class="login-card">
<div class="login-brand"><span class="login-mark">◈</span>dossier-lake</div>
<div class="login-sub">调查档案湖 · 请输入访问令牌</div>
{msg}
<form method="post" action="/login">
<input type="hidden" name="next" value="{E(nxt)}">
<input type="password" name="token" placeholder="访问令牌" autofocus autocomplete="current-password">
<button type="submit">登录</button>
</form>
<div class="login-hint">令牌由部署方在服务器 .env 的 MCP_AUTH_TOKENS 中配置；登录后 {int(WEB_SESSION_HOURS / 24)} 天内免重输。</div>
</div></body></html>"""


async def login_page(request):
    if not WEB_AUTH_ENABLED:
        return RedirectResponse("/", status_code=302)
    nxt = request.query_params.get("next") or "/"
    if not nxt.startswith("/") or nxt.startswith("//"):
        nxt = "/"
    return HTMLResponse(_login_html(request.query_params.get("err", ""), nxt))


async def login_submit(request):
    form = await request.form()
    token = str(form.get("token", "")).strip()
    nxt = str(form.get("next") or "/")
    if not nxt.startswith("/") or nxt.startswith("//"):
        nxt = "/"
    name = _match_token(token)
    if not name:
        return RedirectResponse("/login?" + urlencode({"err": "1", "next": nxt}), status_code=303)
    resp = RedirectResponse(nxt, status_code=303)
    resp.set_cookie(COOKIE_NAME, _make_session(name), max_age=int(WEB_SESSION_HOURS * 3600),
                    httponly=True, samesite="lax")
    return resp


async def logout(request):
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie(COOKIE_NAME)
    return resp


PUBLIC_PATHS = {"/login", "/logout", "/healthz"}
PUBLIC_PREFIXES = ("/static/",)


class WebAuthMiddleware:
    """未登录 → /login（页面 302，API 401）；登录页/登出/健康检查/静态资源放行。"""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not WEB_AUTH_ENABLED:
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "/")
        if path in PUBLIC_PATHS or path.startswith(PUBLIC_PREFIXES):
            await self.app(scope, receive, send)
            return
        cookies: dict[str, str] = {}
        for key, val in scope.get("headers", []):
            if key == b"cookie":
                for kv in val.decode("latin-1").split(";"):
                    k, _, v = kv.strip().partition("=")
                    cookies[k] = v
        name = _read_session(cookies.get(COOKIE_NAME, "")) if cookies.get(COOKIE_NAME) else None
        if name is None:
            if path.startswith("/api/"):
                resp = JSONResponse({"error": "unauthorized"}, status_code=401)
            else:
                nxt = quote(path, safe="/")
                if scope.get("query_string"):
                    nxt += "?" + scope["query_string"].decode("latin-1")
                resp = RedirectResponse("/login?" + urlencode({"next": nxt}), status_code=302)
            await resp(scope, receive, send)
            return
        await self.app(scope, receive, send)


routes = [
    Route("/", home),
    Route("/company/{code}", company),
    Route("/atlas", atlas),
    Route("/hubs", hubs),
    Route("/compare", compare),
    Route("/entity", entity),
    Route("/config", config_page),
    Route("/api/quick", api_quick),
    Route("/api/graph/company/{code}", api_graph_company),
    Route("/api/graph/atlas", api_graph_atlas),
    Route("/api/graph/expand", api_graph_expand),
    Route("/api/graph/path", api_graph_path),
    Route("/api/graph/resolve", api_graph_resolve),
    Route("/login", login_page, methods=["GET"]),
    Route("/login", login_submit, methods=["POST"]),
    Route("/logout", logout, methods=["GET", "POST"]),
    Route("/healthz", healthz),
]
if STATIC_DIR.is_dir():
    routes.append(Mount("/static", app=StaticFiles(directory=str(STATIC_DIR)), name="static"))

app = Starlette(routes=routes)
app.add_middleware(WebAuthMiddleware)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=rm.DB_PATH)
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8800)
    args = ap.parse_args()
    if not Path(args.db).exists():
        raise SystemExit(f"数据库不存在: {args.db}")
    rm.DB_PATH = args.db
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
