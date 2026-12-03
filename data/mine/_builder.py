# -*- coding: utf-8 -*-
"""紧凑 dossier 组装器：把每家的简表数据转成项目标准 dossier.json。
用法：在 spec 脚本里 from _builder import build, S, E, R, F, T, M
"""
import json, os, datetime, re

def _norm_date(v):
    """把 YYYYQn 规范成季度末日期；其它原样返回。"""
    if not isinstance(v, str): return v
    m = re.fullmatch(r"(\d{4})Q([1-4])", v.strip())
    if m:
        y, q = int(m.group(1)), int(m.group(2))
        return f"{y}-{q*3:02d}-{31 if q*3 in (3,12) else 30:02d}"
    return v.strip()

def _norm_ids(obj):
    for k in ("entity_ids", "source_ids", "claim_ids"):
        if k in obj and isinstance(obj[k], list):
            obj[k] = [x.strip() if isinstance(x, str) else x for x in obj[k]]
    if "date" in obj: obj["date"] = _norm_date(obj["date"])

AS_OF = "2026-12-04"
Q3 = "2026-09-30"
MKT = "file-MARKET"  # 运行时替换为内部锚点

def S(sid, title, url, kind, pub, locator="", observed=AS_OF):
    """来源简表。url 必须是 https 或 #source- 锚点。"""
    d = {"id": sid, "title": title, "url": url, "kind": kind, "observed_at": observed}
    if pub: d["publisher"] = pub
    if locator: d["locator"] = locator
    return d

def E(eid, name, typ, short, summary, imp=2, cluster="sub", facts=None, fields=None):
    d = {"id": eid, "name": name, "type": typ, "status": "current", "cluster": cluster,
         "importance": imp, "summary": summary, "aliases": [], "sources": ["SRC_ALL"],
         "fields": fields or [], "facts": facts or []}
    if short: d["short_name"] = short
    return d

def R(rid, frm, to, label, pct=None, typ="ownership", nature="capital", date=AS_OF, status="current", detail=None):
    d = {"id": rid, "from": frm.strip(), "to": to.strip(), "type": typ, "label": label,
         "date": _norm_date(date), "status": status, "nature": nature, "sources": ["SRC_ALL"]}
    if pct is not None: d["percent"] = float(pct)
    if detail: d["detail"] = detail
    return d

def F(fid, title, text, ents):
    return {"id": fid, "title": title, "text": text, "sources": ["SRC_ALL"], "entity_ids": ents}

def T(date, title, text, ents):
    return {"date": date, "title": title, "text": text, "sources": ["SRC_ALL"], "entity_ids": ents}

def M(label, value, detail):
    return {"label": label, "value": value, "detail": detail, "sources": ["SRC_ALL"]}

def build(code, name, market_src, extra_sources, entities, rels, findings, timeline, metrics,
          title=None, summary=None, core_ids=None, subtitle=None):
    """market_src: 来源简表(dict)。extra_sources: 来源简表列表。"""
    sources = [dict(market_src)] + [dict(s) for s in extra_sources]
    sids = [sources[0]["id"]] + [s["id"] for s in extra_sources]
    all_src = sids  # 简化：所有条目挂全部来源；后续可按需要细化
    for e in entities:
        e["sources"] = all_src; _norm_ids(e)
    for r in rels:
        r["sources"] = all_src; _norm_ids(r)
    for f in findings:
        f["sources"] = all_src; _norm_ids(f)
    for t in timeline:
        t["sources"] = all_src; _norm_ids(t)
    for m in metrics:
        m["sources"] = all_src; _norm_ids(m)
    root = entities[0]["id"]
    d = {
        "schema_version": 1,
        "meta": {
            "title": title or f"{name} 完整资本网络调查",
            "subtitle": subtitle or "资本网络穿透调查（ETF成分股）",
            "root_id": root, "as_of": AS_OF, "snapshot_at": AS_OF,
            "summary": summary or "", "core_ids": core_ids or [root],
            "language": "zh-CN", "navigation": []
        },
        "entities": entities, "relationships": rels, "sources": sources, "assets": [],
        "findings": findings, "sections": [], "questions": [], "archives": [],
        "timeline": timeline, "claims": [], "evidence_manifest": [], "metrics": metrics,
    }
    os.makedirs(f"companies/{code}", exist_ok=True)
    out = f"companies/{code}/dossier.json"
    with open(out, "w", encoding="utf-8") as fp:
        json.dump(d, fp, ensure_ascii=False, indent=1)
    print(f"wrote {code}: {len(entities)}E {len(rels)}R {len(sources)}S {len(findings)}F")
    return out

def mkt_source(code, name):
    return S(f"S-{code}-MARKET", f"本地行情库 market.duckdb：{name} 年度收盘价/PE/PB/股息率 + 流动性",
             "#source-MARKET", "analysis", "本地行情库(实测)", "daily_bars + valuation_daily")
