#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""clean_speculation.py — 从 dossier 移除『股票猜测/推演』记录，只保留关系拓扑事实。"""
import json, shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # 仓库根
JOBS = {
 str(BASE / "companies/601899/dossier.json"): {
   "findings":{"finding-decline","finding-correlation"},
   "metric_kw":["beta","金价","铜价","回撤","估值双杀","分位","相关","日均","自由流通"]},
 str(BASE / "companies/601318/dossier.json"): {
   "findings":{"f-liqbeta","f-grid"},
   "metric_kw":["beta","日均","自由流通"]},
 str(BASE / "companies/601919/dossier.json"): {
   "findings":{"f-deep-cosco"},"metric_kw":["beta","日均","自由流通"]},
 str(BASE / "companies/601225/dossier.json"): {
   "findings":{"f-deep-sxcoal"},"metric_kw":["beta","日均","自由流通"]},
 str(BASE / "companies/601000/dossier.json"): {
   "findings":{"f-deep-tsport"},"metric_kw":["beta","日均","自由流通"]},
}

for path, cfg in JOBS.items():
    p = Path(path)
    if not p.exists(): print("SKIP(no file)", path); continue
    shutil.copy(p, p.with_suffix(".json.specbak"))
    d = json.load(open(p, encoding="utf-8"))
    n0 = len(d.get("findings", [])); m0 = len(d.get("metrics", []))
    d["findings"] = [f for f in d.get("findings", []) if f.get("id") not in cfg["findings"]]
    d["metrics"] = [m for m in d.get("metrics", []) if not any(k in (m.get("label","")+m.get("detail","")+m.get("value","")) for k in cfg["metric_kw"])]
    # 移除空章节
    d["sections"] = [s for s in d.get("sections", []) if s.get("blocks")]
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{Path(path).parent.name}: findings {n0}->{len(d['findings'])}, metrics {m0}->{len(d['metrics'])}")
