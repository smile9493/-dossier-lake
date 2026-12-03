#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bootstrap.py — 全新克隆一键首跑。

流程：检查依赖与模型 →（缺库时）临时起 TEI 建 research.duckdb（embedding 失败自动降级纯 FTS）
     → 构建并启动单容器（自动检测 GPU，无 GPU 用 cpu 镜像 + float32）→ 健康检查 → 打印入口。

用法：
  py -3 scripts/bootstrap.py                 # 一键首跑
  py -3 scripts/bootstrap.py --rebuild       # 强制重建数据库
  py -3 scripts/bootstrap.py --no-embed      # 跳过向量化（纯 FTS）
  py -3 scripts/bootstrap.py --no-up         # 只建库，不启动容器
  py -3 scripts/bootstrap.py --download-models  # 缺模型时用 huggingface_hub 自动下载（需 HF 网络/镜像）
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOTENV: dict[str, str] = {}
_env_file = ROOT / ".env"
if _env_file.exists():
    for line in _env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            DOTENV[k.strip()] = v.strip()


def cfg(key: str, default: str = "") -> str:
    return os.environ.get(key) or DOTENV.get(key) or default


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("+", " ".join(cmd))
    return subprocess.run(cmd, text=True, **kw)


def has_gpu() -> bool:
    try:
        out = subprocess.run(["docker", "info", "--format", "{{json .Runtimes}}"],
                             capture_output=True, text=True, timeout=30).stdout
        return "nvidia" in out.lower()
    except Exception:
        return False


def code_of(dirname: str) -> str:
    if dirname[:1] in ("6", "9"):
        return f"{dirname}.SH"
    if dirname[:1] in ("0", "2", "3"):
        return f"{dirname}.SZ"
    return f"{dirname}.BJ"


def check_model(path: Path, name: str) -> bool:
    has_cfg = (path / "config.json").exists()
    has_w = any((path / f).exists() for f in ("model.safetensors", "pytorch_model.bin"))
    if not (has_cfg and has_w):
        print(f"[缺模型] {name}: {path}（需要 config.json + model.safetensors/pytorch_model.bin）")
        return False
    return True


def download_models(repos: dict[str, Path]) -> bool:
    try:
        import huggingface_hub as hh
    except ImportError:
        print("[!] 未安装 huggingface_hub：py -3 -m pip install huggingface_hub")
        return False
    endpoint = cfg("HF_ENDPOINT", "https://hf-mirror.com")
    print(f"[下载] HF_ENDPOINT={endpoint}")
    for repo, dest in repos.items():
        tmp = dest.parent / (dest.name + "-hf")
        try:
            hh.snapshot_download(repo_id=repo, local_dir=str(tmp), endpoint=endpoint)
        except Exception as e:
            print(f"[!] 下载失败 {repo}: {e}")
            return False
        for f in tmp.iterdir():
            if f.is_file():
                shutil.copy2(f, dest / f.name)
        print(f"[下载] {repo} -> {dest}")
    return True


def start_temp_tei(image: str, model_dir: Path, gpu: bool, args: str) -> tuple[str, str] | None:
    name = "dl-bootstrap-tei"
    run(["docker", "rm", "-f", name], capture_output=True)
    cmd = ["docker", "run", "-d", "--name", name]
    if gpu:
        cmd += ["--gpus", "all"]
    cmd += ["-p", "127.0.0.1::80",
            "-e", "HUGGINGFACE_HUB_CACHE=/data",
            "-v", f"{(ROOT / 'models').as_posix()}:/data",
            "-v", f"{model_dir.as_posix()}:/model:ro",
            image, "--model-id", "/model", *args.split()]
    if run(cmd, capture_output=True).returncode != 0:
        print("[!] 临时 TEI 容器启动失败")
        return None
    try:
        port_line = subprocess.run(["docker", "port", name, "80/tcp"],
                                   capture_output=True, text=True, timeout=20).stdout.strip()
        port = port_line.rsplit(":", 1)[-1]
    except Exception:
        print("[!] 无法获取临时 TEI 端口")
        return None
    base = f"http://127.0.0.1:{port}"
    for _ in range(80):
        try:
            urllib.request.urlopen(base + "/health", timeout=3)
            print(f"[TEI] 就绪 {base}")
            return name, base
        except Exception:
            time.sleep(3)
    print("[!] 临时 TEI 未在超时内就绪")
    return name, ""


def build_db(embed: bool) -> bool:
    db = ROOT / cfg("RESEARCH_DB", "research.duckdb")
    dossiers = sorted((ROOT / "companies").glob("*/dossier.json"))
    if not dossiers:
        print("[!] companies/*/dossier.json 不存在，无可入库数据")
        return False
    os.environ.setdefault("PYTHONPATH", str(ROOT))
    sys.path.insert(0, str(ROOT))
    import etl  # 放在 TEI_URL 设置之后导入，确保 embed_client 读到正确地址

    ok = True
    for d in dossiers:
        code = code_of(d.parent.name)
        try:
            etl.run(d, code, db, embed, None)
        except Exception as e:
            print(f"[!] {code} 入库失败: {e}")
            ok = False
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true", help="强制重建数据库")
    ap.add_argument("--no-embed", action="store_true", help="跳过向量化（纯 FTS）")
    ap.add_argument("--no-up", action="store_true", help="只建库，不启动容器")
    ap.add_argument("--download-models", action="store_true", help="缺模型时自动下载")
    args = ap.parse_args()

    try:
        import duckdb  # noqa: F401
        import jieba  # noqa: F401
    except ImportError:
        print("[!] 依赖缺失：py -3 -m pip install -r requirements.txt")
        return 1

    embed_dir = ROOT / cfg("TEI_MODEL_DIR", "./models/bge-m3-local")
    rerank_dir = ROOT / cfg("TEI_RERANK_MODEL_DIR", "./models/bge-reranker-local")
    embed_dir, rerank_dir = Path(embed_dir), Path(rerank_dir)
    models_ok = check_model(embed_dir, "embed") & check_model(rerank_dir, "rerank")
    if not models_ok:
        if args.download_models:
            embed_dir.mkdir(parents=True, exist_ok=True)
            rerank_dir.mkdir(parents=True, exist_ok=True)
            ok = download_models({"BAAI/bge-m3": embed_dir,
                                  "BAAI/bge-reranker-v2-m3": rerank_dir})
            models_ok = ok and check_model(embed_dir, "embed") and check_model(rerank_dir, "rerank")
        if not models_ok:
            print("""
请先准备模型（约 4.5GB），任选其一：
  A. 自动下载：py -3 scripts/bootstrap.py --download-models   （需 HF 网络/镜像）
  B. 手动：
     py -3 -m pip install huggingface_hub
     $env:HF_ENDPOINT="https://hf-mirror.com"   # 国内镜像
     python -c "from huggingface_hub import snapshot_download as s; s('BAAI/bge-m3', local_dir='models/bge-m3-hf'); s('BAAI/bge-reranker-v2-m3', local_dir='models/bge-reranker-v2-m3-hf')"
     然后把文件复制/解软链到 models/bge-m3-local 与 models/bge-reranker-local
""")
            return 1

    gpu = has_gpu()
    tei_image = cfg("TEI_IMAGE") or ("ghcr.io/huggingface/text-embeddings-inference:89-1.8" if gpu
                                     else "ghcr.io/huggingface/text-embeddings-inference:cpu-1.8")
    dtype = "float16" if gpu else "float32"
    embed_args = f"--pooling cls --dtype {dtype} --max-batch-tokens {8192 if gpu else 4096} --tokenization-workers 2"
    rerank_args = f"--dtype {dtype} --tokenization-workers 2"
    print(f"[环境] gpu={gpu} image={tei_image} dtype={dtype}")

    db = ROOT / cfg("RESEARCH_DB", "research.duckdb")
    need_db = args.rebuild or not db.exists()
    if need_db and args.no_embed:
        print("[建库] 跳过向量化（--no-embed）")
        if not build_db(False):
            return 1
    elif need_db:
        print("[建库] 启动临时 TEI 计算向量 ...")
        started = start_temp_tei(tei_image, embed_dir, gpu, embed_args)
        try:
            if started and started[1]:
                os.environ["TEI_EMBED_URL"] = started[1]
                if not build_db(True):
                    print("[建库] 带向量入库失败，回退为纯 FTS 重建 ...")
                    db.unlink(missing_ok=True)
                    if not build_db(False):
                        return 1
            else:
                print("[建库] TEI 不可用，降级为纯 FTS（检索可用，向量召回稍后可用 etl 补齐）")
                if not build_db(False):
                    return 1
        finally:
            if started:
                run(["docker", "rm", "-f", started[0]], capture_output=True)
    else:
        print(f"[建库] 已存在 {db}（--rebuild 可强制重建）")

    if args.no_up:
        print("[完成] 数据库就绪（--no-up）：", db)
        return 0

    compose = ["docker", "compose", "-f", "docker-compose.yml"]
    if gpu:
        compose += ["-f", "docker-compose.gpu.yml"]
    env = os.environ.copy()
    env.setdefault("TEI_IMAGE", tei_image)
    env.setdefault("TEI_EMBED_ARGS", embed_args)
    env.setdefault("TEI_RERANK_ARGS", rerank_args)
    env.setdefault("TEI_RERANK_ENABLED", DOTENV.get("TEI_RERANK_ENABLED", "1"))
    print("[启动] docker compose up -d --build ...")
    r = subprocess.run(compose + ["up", "-d", "--build"], cwd=ROOT, env=env)
    if r.returncode != 0:
        return 1

    for _ in range(72):
        try:
            st = subprocess.run(["docker", "inspect", "dossier-lake", "--format",
                                 "{{.State.Health.Status}}"],
                                capture_output=True, text=True, timeout=15).stdout.strip()
            if st == "healthy":
                print("[完成] 容器 healthy")
                break
        except Exception:
            pass
        time.sleep(5)
    else:
        print("[!] 健康检查未通过：docker compose logs --tail 80 dossier-lake")
        return 1

    print(f"""
[入口]
  浏览页    http://localhost:8800/
  配置自检  http://localhost:8800/config
  MCP       http://localhost:8790/mcp
  下次启动  make up（GPU）/ make up-cpu（无 GPU）
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
