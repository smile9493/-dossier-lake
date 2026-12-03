#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""download_models.py — 拉取 bge-m3 / bge-reranker-v2-m3 到 models/（宿主或容器均可跑）。

依赖：huggingface_hub（bootstrap --docker 模式会在 python:3.12-slim 容器里临时安装）。
跳过 onnx 等非必需文件；已有权重的目录自动跳过。
"""
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = ["config.json", "tokenizer.json", "tokenizer_config.json", "sentence_bert_config.json",
            "config_sentence_transformers.json", "modules.json", "special_tokens_map.json",
            "sentencepiece.bpe.model", "pytorch_model.bin", "model.safetensors"]
JOBS = [("BAAI/bge-m3", "models/bge-m3-local"),
        ("BAAI/bge-reranker-v2-m3", "models/bge-reranker-local")]


def have_weights(d: Path) -> bool:
    return (d / "config.json").exists() and any(
        (d / w).exists() for w in ("model.safetensors", "pytorch_model.bin"))


def main() -> int:
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        print("[!] pip install huggingface_hub", flush=True)
        return 1
    endpoint = os.environ.get("HF_ENDPOINT") or None
    for repo, dest in JOBS:
        d = ROOT / dest
        if have_weights(d):
            print(f"[skip] {repo} 已存在 -> {d}", flush=True)
            continue
        d.mkdir(parents=True, exist_ok=True)
        tmp = ROOT / (dest + "-hf")
        print(f"[download] {repo} -> {tmp}", flush=True)
        kw = {"repo_id": repo, "local_dir": str(tmp), "allow_patterns": PATTERNS}
        if endpoint:
            kw["endpoint"] = endpoint
        snapshot_download(**kw)
        n = 0
        for f in tmp.rglob("*"):
            if f.is_file() and ".cache" not in f.parts and f.name in PATTERNS:
                shutil.copy2(f, d / f.name)
                n += 1
        shutil.rmtree(tmp, ignore_errors=True)
        print(f"[done] {repo}: {n} files -> {d}", flush=True)
    ok = all(have_weights(ROOT / dest) for _, dest in JOBS)
    print("ALL_MODELS_OK" if ok else "MODELS_INCOMPLETE", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
