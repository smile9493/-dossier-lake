#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""push_data.py — 把挖矿数据（research.duckdb + companies/*/dossier.json）推送到部署服务器。

用法：
  py -3 scripts/push_data.py            # 推送并重建远端容器
  py -3 scripts/push_data.py --dry-run  # 只做新鲜度检查，不传输
  py -3 scripts/push_data.py --force    # 跳过旧盖新防护（危险）

推送内容：research.duckdb + companies/<code>/dossier.json（evidence 与报告不推，走 git）。
远端收到后 force-recreate 容器重新挂载 DB（单文件 bind mount 换 inode 必须重建）。

防护（--force 才能跳过）：
  1. 本地 DB 比最新 dossier 旧  → 先跑 build_db 再推；
  2. 远端存在本地没有的 dossier → 直接推库会回退，先 git pull。
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "research.duckdb"


def sh(cmd: list[str], capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, text=True, capture_output=capture)


def ssh_base(args) -> list[str]:
    key = args.key or os.environ.get("DOSSIER_PUSH_KEY") or str(
        Path.home() / "Desktop" / "id_ed25519_1panel")
    return ["ssh", "-i", key, "-p", str(args.port), "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=accept-new", f"{args.user}@{args.host}"]


def remote_codes(args) -> set[str]:
    r = sh(ssh_base(args) + ["ls /root/dossier-lake/companies 2>/dev/null"], capture=True)
    return {ln.strip() for ln in (r.stdout or "").splitlines() if ln.strip()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=os.environ.get("DOSSIER_PUSH_HOST", "admin.wumingaicg.website"))
    ap.add_argument("--port", type=int, default=2222)
    ap.add_argument("--user", default="root")
    ap.add_argument("--key", default="", help="SSH 私钥路径（默认 ~/Desktop/id_ed25519_1panel）")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-db", action="store_true", help="只推 dossier.json，不推 DB")
    ap.add_argument("--no-restart", action="store_true", help="传输后不重建远端容器")
    ap.add_argument("--force", action="store_true", help="跳过旧盖新防护")
    args = ap.parse_args()

    dossiers = sorted(ROOT.glob("companies/*/dossier.json"))
    if not dossiers:
        print("[!] 本地没有 companies/*/dossier.json")
        return 1
    newest_dossier = max(p.stat().st_mtime for p in dossiers)
    db_ok = DB.exists() and not args.skip_db

    problems = []
    if db_ok and DB.stat().st_mtime < newest_dossier:
        problems.append(
            f"本地 research.duckdb 比最新 dossier 旧（DB {time.strftime('%m-%d %H:%M', time.localtime(DB.stat().st_mtime))}"
            f" < dossier {time.strftime('%m-%d %H:%M', time.localtime(newest_dossier))}）→ 先跑："
            f"py -3 scripts/build_db.py --embed --tei-url http://127.0.0.1:8080")
    local_codes = {p.parent.name for p in dossiers}
    remote = remote_codes(args)
    extra = remote - local_codes
    if extra:
        problems.append(f"远端有本地没有的档案 {sorted(extra)} → 先 git pull 同步，否则推库会回退")
    if problems and not args.force:
        for p in problems:
            print("[阻断]", p)
        return 2

    payload = [f"companies/{p.parent.name}/dossier.json" for p in dossiers]
    if db_ok:
        payload.append("research.duckdb")
    size_mb = sum(Path(ROOT, rel).stat().st_size for rel in payload if (ROOT / rel).exists()) / 2**20
    print(f"[推送] {len(dossiers)} 份 dossier + {'DB ' if db_ok else ''}共 {size_mb:.1f}MB → {args.user}@{args.host}:/root/dossier-lake/")
    if args.dry_run:
        for rel in payload:
            print("  -", rel)
        print("[dry-run] 未传输")
        return 0

    tar = subprocess.Popen(["tar", "-cf", "-", *payload], stdout=subprocess.PIPE, cwd=ROOT)
    ssh = subprocess.Popen(ssh_base(args) + ["tar -xf - -C /root/dossier-lake"], stdin=tar.stdout)
    tar.stdout.close()
    rc = ssh.wait()
    if rc != 0 or tar.wait() != 0:
        print(f"[!] 传输失败 tar={tar.returncode} ssh={rc}")
        return 1
    print("[OK] 传输完成")

    if not args.no_restart:
        print("[远端] force-recreate 容器重挂 DB ...")
        r = sh(ssh_base(args) + ["cd /root/dossier-lake && docker compose up -d --force-recreate 2>&1 | tail -1"])
        for i in range(40):
            st = sh(ssh_base(args) + ["docker inspect dossier-lake --format '{{.State.Health.Status}}'"],
                    capture=True).stdout.strip()
            if st == "healthy":
                print("[OK] 远端容器 healthy")
                break
            time.sleep(5)
        else:
            print("[!] 远端健康检查未通过：ssh 后跑 docker logs dossier-lake")
            return 1
    print("[完成] 服务器已是最新数据；公网验收：py -3 scripts/verify_mcp.py --url "
          "http://admin.wumingaicg.website:8790/mcp --token <token>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
