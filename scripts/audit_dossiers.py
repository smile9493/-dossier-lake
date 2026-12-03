#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audit_dossiers.py — 按新规审计五份 dossier：猜测残留 + 来源类型覆盖。"""
import json, re, io, sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = Path(__file__).resolve().parent.parent  # 仓库根
CASES = {
    "雅戈尔": BASE / "companies/600177/dossier.json",
    "吉林敖东": BASE / "companies/000623/dossier.json",
    "紫金矿业": BASE / "companies/601899/dossier.json",
    "中远海控": BASE / "companies/601919/dossier.json",
    "陕西煤业": BASE / "companies/601225/dossier.json",
    "唐山港": BASE / "companies/601000/dossier.json",
    "中国平安": BASE / "companies/601318/dossier.json",
    "贵州茅台": BASE / "companies/600519/dossier.json",
    "五粮液": BASE / "companies/000858/dossier.json",
}

# 猜测类关键词（出现在 dossier 正文=违规；来源标题/摘要引用媒体观点需区分）
SPEC_PAT = re.compile(
    r"(买点|卖点|目标价|建议(买入|卖出|配置|仓位)|配置含义|仓位上限|机会区|抄底|接飞刀|"
    r"未来会|还将(下跌|上涨)|下跌空间|上涨空间|风险提示|投资逻辑|适合(买入|配置)|"
    r"值得(买入|关注|投资)|安全垫|压舱石|估值修复空间|看多|看空)")

SRC_TYPE_PAT = re.compile(r"(官方登记|交易所公告|年报|数据库实测|权威媒体|普通媒体|接口实测)")

for name, path in CASES.items():
    p = Path(path)
    if not p.exists():
        print(f"[{name}] 文件不存在: {path}")
        continue
    d = json.load(open(p, encoding="utf-8"))
    issues, checked = [], 0

    # 1) 扫正文文本字段
    counter = {"n": 0}

    def walk(o, where):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{where}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{where}[{i}]")
        elif isinstance(o, str):
            counter["n"] += 1
            m = SPEC_PAT.search(o)
            if m:
                issues.append((where, m.group(0), o[:80]))

    for coll in ("findings", "questions", "sections", "timeline", "metrics", "meta", "claims"):
        walk(d.get(coll, []), coll)

    # 2) 来源类型标注覆盖
    srcs = d.get("sources", [])
    typed = sum(1 for s in srcs if SRC_TYPE_PAT.search((s.get("publisher") or "") + (s.get("title") or "") + (s.get("excerpt") or "")))
    # questions 里的 answer 是否含建议
    q_spec = 0
    for q in d.get("questions", []):
        if SPEC_PAT.search(q.get("answer") or ""):
            q_spec += 1

    print(f"\n===== {name} =====")
    print(f"  实体{len(d.get('entities',[]))} 关系{len(d.get('relationships',[]))} 来源{len(srcs)}(带类型标注{typed}) findings{len(d.get('findings',[]))}")
    print(f"  猜测类命中: {len(issues)} 处 (questions里{q_spec}处)")
    for where, kw, ctx in issues[:12]:
        print(f"    - [{where}] 命中「{kw}」: {ctx}...")
    if typed < len(srcs):
        print(f"  ⚠ {len(srcs)-typed} 个来源未标注类型")
