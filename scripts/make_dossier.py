#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_dossier.py — 用紧凑 spec 生成合法 dossier.json（不再每次手写 builder 代码）。

spec 只需：meta{title,root_id,summary}, entities[], relationships[], sources[], 以及可选
findings/sections/questions/timeline/metrics/claims。缺失字段自动补默认。

用法：
  py -3 make_dossier.py --input spec.json --out dossier.json
  py -3 make_dossier.py --input spec.json --out dossier.json --no-validate
"""
from __future__ import annotations
import argparse, json, subprocess, sys, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-validate", action="store_true")
    a = ap.parse_args()
    spec = json.load(open(a.input, encoding="utf-8"))

    meta = dict(spec.get("meta") or {})
    meta.setdefault("language", "zh")
    meta.setdefault("as_of", datetime.date.today().isoformat())
    meta.setdefault("navigation", [])
    ents = spec.get("entities") or []
    if "core_ids" not in meta:
        root = meta.get("root_id")
        ids = [e.get("id") for e in ents if e.get("id")]
        meta["core_ids"] = ([root] if root else []) + [i for i in ids if i != root][:4]

    d = {
        "schema_version": 1,
        "meta": meta,
        "entities": ents,
        "relationships": spec.get("relationships") or [],
        "sources": spec.get("sources") or [],
        "findings": spec.get("findings") or [],
        "sections": spec.get("sections") or [],
        "questions": spec.get("questions") or [],
        "timeline": spec.get("timeline") or [],
        "metrics": spec.get("metrics") or [],
        "claims": spec.get("claims") or [],
        "evidence_manifest": spec.get("evidence_manifest") or [],
    }
    # 轻量补默认
    for e in d["entities"]:
        e.setdefault("status", "current")
        e.setdefault("importance", 3)
        e.setdefault("sources", [])
    for r in d["relationships"]:
        r.setdefault("status", "current")
        r.setdefault("nature", "capital")
        r.setdefault("sources", [])
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    json.dump(d, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"written {out} entities={len(d['entities'])} rels={len(d['relationships'])}")

    if not a.no_validate:
        v = subprocess.run([sys.executable, str(HERE / "validate_dossier.py"),
                            str(out), "--json"], capture_output=True, text=True, encoding="utf-8")
        try:
            res = json.loads(v.stdout)
            print("validate ok=%s errors=%d warnings=%d" % (res.get("ok"), len(res.get("errors", [])), len(res.get("warnings", []))))
            for e in res.get("errors", [])[:8]:
                print("  ERR", e.get("code"), e.get("path"), e.get("message"))
            if not res.get("ok"):
                sys.exit(2)
        except Exception:
            print(v.stdout[-800:], v.stderr[-400:])


if __name__ == "__main__":
    main()
