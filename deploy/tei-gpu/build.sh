#!/usr/bin/env bash
# dossier-lake · 自编译 GPU TEI（按目标显卡 compute cap）
#
# 背景：官方预编译镜像仅 turing(sm_75)/hopper(sm_90)，Ada 卡(4060Ti=sm_89)两者都不匹配。
# 本脚本 clone 指定 tag 的 TEI 源码，用其官方 Dockerfile-cuda 的 grpc 阶段编译，
# 通过 CUDA_COMPUTE_CAP 指定目标架构（80–89 走 nvprune 保留 sm_80+sm_89 分支）。
#
# 用法：
#   ./build.sh                 # 默认 sm_89 / tag v1.8.0 / 镜像名 dossier-lake-tei
#   CUDA_COMPUTE_CAP=86 ./build.sh
#   IMAGE=ghcr.io/you/dossier-lake-tei ./build.sh
set -euo pipefail

CUDA_COMPUTE_CAP="${CUDA_COMPUTE_CAP:-89}"
TEI_TAG="${TEI_TAG:-v1.8.0}"
IMAGE="${IMAGE:-ghcr.io/$(whoami)/dossier-lake-tei}"
TAG="${TAG:-1.8.0-cu122-sm${CUDA_COMPUTE_CAP}}"
SRC_DIR="${SRC_DIR:-.tei-src}"
CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-4}"

if [[ ! -d "$SRC_DIR" ]]; then
  git clone --depth 1 --branch "$TEI_TAG" https://github.com/huggingface/text-embeddings-inference "$SRC_DIR"
fi

echo "[build] TEI $TEI_TAG  compute_cap=$CUDA_COMPUTE_CAP  -> $IMAGE:$TAG"
docker build -f "$SRC_DIR/Dockerfile-cuda" --target grpc \
  -t "$IMAGE:$TAG" \
  --build-arg "CUDA_COMPUTE_CAP=$CUDA_COMPUTE_CAP" \
  --build-arg "CARGO_BUILD_JOBS=$CARGO_BUILD_JOBS" \
  "$SRC_DIR"

echo "[build] done: $IMAGE:$TAG"
echo "[build] 运行: docker run -d --gpus all -p 8080:80 -v \$PWD/models:/data $IMAGE:$TAG \\"
echo "         --model-id BAAI/bge-m3 --pooling cls --dtype float16 --max-batch-tokens 8192"
