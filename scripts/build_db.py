#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_db.py — companies/*/dossier.json → research.duckdb（宿主或容器内均可跑）。

用法（docker 模式）：
  docker run --rm --network host -v "$PWD":/work -w /work \
    --entrypoint python dossier-lake:local \
    scripts/build_db.py --embed --tei-url http://127.0.0.1:18080 --db research.duckdb
"""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def code_of(dirname: str) -> str:
    if dirname[:1] in ("6", "9"):
        return f"{dirname}.SH"
    if dirname[:1] in ("0", "2", "3"):
        return f"{dirname}.SZ"
    return f"{dirname}.BJ"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="research.duckdb")
    ap.add_argument("--embed", action="store_true", help="计算向量（需 TEI）")
    ap.add_argument("--tei-url", default=os.environ.get("TEI_EMBED_URL", ""),
                    help="TEI embedding 服务地址")
    args = ap.parse_args()
    if args.tei_url:
        os.environ["TEI_EMBED_URL"] = args.tei_url.rstrip("/")
    import etl

    dossiers = sorted((ROOT / "companies").glob("*/dossier.json"))
    if not dossiers:
        print("[FAIL] companies/*/dossier.json 不存在", flush=True)
        return 1
    fail = 0
    for p in dossiers:
        code = code_of(p.parent.name)
        try:
            etl.run(p, code, ROOT / args.db, args.embed, None)
        except Exception as e:
            print(f"[FAIL] {code}: {e}", flush=True)
            fail += 1
    print(f"BUILD_DB {'OK' if not fail else str(fail) + ' FAILED'}", flush=True)
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())
