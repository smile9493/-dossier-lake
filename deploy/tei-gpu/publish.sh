#!/usr/bin/env bash
# dossier-lake · 发布自编译 GPU TEI 镜像
#
#   1) 推到 GHCR（主）：可 docker pull 直接复现
#   2) 同时 docker save 成 tar.gz 上传 HuggingFace（备份归档，需下载后 docker load）
#
# 前置：
#   echo $GITHUB_TOKEN | docker login ghcr.io -u <user> --password-stdin
#   pip install -U "huggingface_hub[cli]" && huggingface-cli login
#
# 用法：
#   ./publish.sh                                   # 用本地已构建镜像
#   IMAGE=ghcr.io/you/dossier-lake-tei TAG=1.8.0-cu122-sm89 ./publish.sh
#   HF_REPO=you/dossier-lake-tei-images ./publish.sh
set -euo pipefail

IMAGE="${IMAGE:-ghcr.io/$(whoami)/dossier-lake-tei}"
TAG="${TAG:-1.8.0-cu122-sm89}"
HF_REPO="${HF_REPO:-$(whoami)/dossier-lake-tei-images}"

full="$IMAGE:$TAG"
echo "[publish] image = $full"

# 1) GHCR
echo "[publish] docker push $full"
docker push "$full"

# 2) HF 备份：docker save | gzip
tmp="$(mktemp -d)"
tar="$tmp/dossier-lake-tei-${TAG}.tar.gz"
echo "[publish] docker save -> $tar （约 7–10G，耗时较久）"
docker save "$full" | gzip -1 > "$tar"

echo "[publish] upload to huggingface repo: $HF_REPO"
python - "$HF_REPO" "$tar" <<'PY'
import sys
from huggingface_hub import HfApi, create_repo
repo, path = sys.argv[1], sys.argv[2]
api = HfApi()
create_repo(repo_id=repo, repo_type="dataset", exist_ok=True)
api.upload_file(path_or_fileobj=path, path_in_repo=path.split("/")[-1],
                repo_id=repo, repo_type="dataset")
print("[publish] uploaded:", repo)
PY

rm -rf "$tmp"
echo "[publish] done."
echo "[publish] 复现："
echo "  docker pull $full"
echo "  # 或从 HF 备份恢复："
echo "  huggingface-cli download $HF_REPO dossier-lake-tei-${TAG}.tar.gz --repo-type dataset --local-dir ."
echo "  gunzip -c dossier-lake-tei-${TAG}.tar.gz | docker load"
