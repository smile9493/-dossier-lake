#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pack_skills.py — 把 skills/ 打包为可导入的技能 zip（排除缓存）。"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "skills"
OUT = ROOT / "dist" / "dossier-lake-skills.zip"


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(SRC.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(SRC)
            if "__pycache__" in rel.parts or p.suffix == ".pyc":
                continue
            z.write(p, arcname=str(Path("skills") / rel))
            n += 1
    print(f"[OK] {OUT}  ({n} files, {OUT.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
