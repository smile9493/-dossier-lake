#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bootstrap.py — 全新克隆一键首跑（宿主模式 / Docker 模式）。

流程：检查依赖与模型 →（缺库时）临时起 TEI 建 research.duckdb（embedding 失败自动降级纯 FTS）
     → 构建并启动单容器（自动检测 GPU，无 GPU 用 cpu 镜像 + float32）→ 健康检查 → 打印入口。

用法：
  py -3 scripts/bootstrap.py                  # 宿主模式：需 pip install -r requirements.txt
  py -3 scripts/bootstrap.py --docker         # Docker 模式：宿主只需 python3(标准库)+docker CLI，
                                              # 模型下载与建库都在容器里跑（服务器部署推荐）
  py -3 scripts/bootstrap.py --rebuild        # 强制重建数据库
  py -3 scripts/bootstrap.py --no-embed       # 跳过向量化（纯 FTS）
  py -3 scripts/bootstrap.py --no-up          # 只建库，不启动容器
  py -3 scripts/bootstrap.py --download-models  # 缺模型时自动下载（需 HF 网络/镜像）
"""
from __future__ import annotations

import argparse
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
    print("+", " ".join(cmd), flush=True)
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


def download_models_docker() -> bool:
    cmd = ["docker", "run", "--rm", "-v", f"{ROOT.as_posix()}:/work", "-w", "/work"]
    if cfg("HF_ENDPOINT"):
        cmd += ["-e", f"HF_ENDPOINT={cfg('HF_ENDPOINT')}"]
    cmd += ["python:3.12-slim", "sh", "-c",
            "pip install -q --progress-bar off huggingface_hub && python scripts/download_models.py"]
    return run(cmd).returncode == 0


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
    for i in range(200):
        try:
            urllib.request.urlopen(base + "/health", timeout=3)
            print(f"[TEI] 就绪 {base}（{i * 3}s）")
            return name, base
        except Exception:
            time.sleep(3)
    print("[!] 临时 TEI 未在超时内就绪，容器日志：")
    subprocess.run(["docker", "logs", "--tail", "15", name], text=True)
    return name, ""


def build_db_host(embed: bool) -> bool:
    os.environ.setdefault("PYTHONPATH", str(ROOT))
    sys.path.insert(0, str(ROOT))
    import etl

    ok = True
    for d in sorted((ROOT / "companies").glob("*/dossier.json")):
        code = code_of(d.parent.name)
        try:
            etl.run(d, code, ROOT / cfg("RESEARCH_DB", "research.duckdb"), embed, None)
        except Exception as e:
            print(f"[!] {code} 入库失败: {e}")
            ok = False
    return ok


def build_db_docker(image: str, embed: bool, tei_url: str) -> bool:
    cmd = ["docker", "run", "--rm", "--network", "host",
           "-v", f"{ROOT.as_posix()}:/work", "-w", "/work",
           "--entrypoint", "python", image,
           "scripts/build_db.py", "--db", "research.duckdb"]
    if embed:
        cmd += ["--embed", "--tei-url", tei_url]
    return run(cmd).returncode == 0


def persist_env_defaults(keys: dict[str, str]) -> None:
    """把检测到的关键默认值补写进 .env（只补缺失键），保证后续手动 compose up 不回退到 GPU 默认。"""
    path = ROOT / ".env"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    present = {ln.split("=", 1)[0].strip() for ln in lines if "=" in ln}
    added = []
    for k, v in keys.items():
        if k not in present:
            lines.append(f"{k}={v}")
            added.append(k)
    if added:
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"[env] 已写入 .env 默认值: {', '.join(added)}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docker", action="store_true",
                    help="宿主不装任何 Python 依赖：模型下载/建库全在容器里跑（服务器部署推荐）")
    ap.add_argument("--rebuild", action="store_true", help="强制重建数据库")
    ap.add_argument("--no-embed", action="store_true", help="跳过向量化（纯 FTS）")
    ap.add_argument("--no-up", action="store_true", help="只建库，不启动容器")
    ap.add_argument("--download-models", action="store_true", help="缺模型时自动下载")
    args = ap.parse_args()

    if args.docker:
        if shutil.which("docker") is None:
            print("[!] 未找到 docker CLI")
            return 1
    else:
        try:
            import duckdb  # noqa: F401
            import jieba  # noqa: F401
        except ImportError:
            print("[!] 依赖缺失：py -3 -m pip install -r requirements.txt（或改用 --docker）")
            return 1

    embed_dir = ROOT / cfg("TEI_MODEL_DIR", "./models/bge-m3-local")
    rerank_dir = ROOT / cfg("TEI_RERANK_MODEL_DIR", "./models/bge-reranker-local")
    models_ok = check_model(embed_dir, "embed") & check_model(rerank_dir, "rerank")
    if not models_ok:
        if args.download_models:
            embed_dir.mkdir(parents=True, exist_ok=True)
            rerank_dir.mkdir(parents=True, exist_ok=True)
            if args.docker:
                models_ok = download_models_docker()
            else:
                models_ok = download_models({"BAAI/bge-m3": embed_dir,
                                             "BAAI/bge-reranker-v2-m3": rerank_dir})
            models_ok = models_ok and check_model(embed_dir, "embed") and check_model(rerank_dir, "rerank")
        if not models_ok:
            print("""
请先准备模型（约 4.6GB）：
  py -3 scripts/bootstrap.py --docker --download-models   # Docker 模式，自动下载
""")
            return 1

    gpu = has_gpu()
    tei_image = cfg("TEI_IMAGE") or ("ghcr.io/huggingface/text-embeddings-inference:89-1.8" if gpu
                                     else "ghcr.io/huggingface/text-embeddings-inference:cpu-1.8")
    dtype = "float16" if gpu else "float32"
    embed_args = f"--pooling cls --dtype {dtype} --max-batch-tokens 8192 --tokenization-workers 2" if gpu \
        else "--pooling cls --dtype float32 --max-batch-tokens 4096 --auto-truncate --tokenization-workers 2"
    rerank_args = f"--dtype {dtype} --tokenization-workers 2"
    persist_env_defaults({"TEI_IMAGE": tei_image,
                          "TEI_EMBED_ARGS": embed_args,
                          "TEI_RERANK_ARGS": rerank_args,
                          "TEI_RERANK_ENABLED": DOTENV.get("TEI_RERANK_ENABLED", "1")})
    print(f"[环境] docker_mode={args.docker} gpu={gpu} image={tei_image} dtype={dtype}")

    image = cfg("DOSSIER_IMAGE", "dossier-lake:local")
    db = ROOT / cfg("RESEARCH_DB", "research.duckdb")
    need_db = args.rebuild or not db.exists()
    if need_db and args.docker:
        print("[建库] 构建镜像 ...")
        if run(["docker", "compose", "-f", "docker-compose.yml", "build"], cwd=ROOT).returncode != 0:
            return 1

    if need_db and args.no_embed:
        print("[建库] 跳过向量化（--no-embed）")
        ok = build_db_docker(image, False, "") if args.docker else build_db_host(False)
        if not ok:
            return 1
    elif need_db:
        print("[建库] 启动临时 TEI 计算向量 ...")
        started = start_temp_tei(tei_image, embed_dir, gpu, embed_args)
        try:
            if started and started[1]:
                ok = (build_db_docker(image, True, started[1]) if args.docker
                      else (os.environ.__setitem__("TEI_EMBED_URL", started[1]) or build_db_host(True)))
                if not ok:
                    print("[建库] 带向量入库失败，回退为纯 FTS 重建 ...")
                    db.unlink(missing_ok=True)
                    ok = build_db_docker(image, False, "") if args.docker else build_db_host(False)
                    if not ok:
                        return 1
            else:
                print("[建库] TEI 不可用，降级为纯 FTS（向量稍后可用 etl 补齐）")
                ok = build_db_docker(image, False, "") if args.docker else build_db_host(False)
                if not ok:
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
