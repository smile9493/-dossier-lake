#!/usr/bin/env bash
# 单容器入口：并行拉起 TEI embed / TEI rerank / research-mcp，任一退出则整容器退出（交给 restart 策略）。
set -uo pipefail

: "${TEI_EMBED_MODEL_DIR:=/models/embed}"
: "${TEI_RERANK_MODEL_DIR:=/models/rerank}"
: "${TEI_EMBED_PORT:=8080}"
: "${TEI_RERANK_PORT:=8081}"
: "${MCP_PORT:=8790}"
: "${WEB_PORT:=8800}"
: "${ADMIN_PORT:=8801}"
: "${TEI_RERANK_ENABLED:=1}"
: "${RESEARCH_DB:=/app/db/research.duckdb}"
: "${TEI_EMBED_ARGS:=--pooling cls --dtype float16 --max-batch-tokens 8192 --tokenization-workers 2}"
: "${TEI_RERANK_ARGS:=--dtype float16 --tokenization-workers 2}"

if [ ! -f "$RESEARCH_DB" ]; then
  echo "[entrypoint] 数据库不存在: $RESEARCH_DB（先把 research.duckdb 挂载/入库）" >&2
  exit 1
fi

# shellcheck disable=SC2086  # TEI_*_ARGS 需要按空格拆分
text-embeddings-router --model-id "$TEI_EMBED_MODEL_DIR" --port "$TEI_EMBED_PORT" $TEI_EMBED_ARGS &
PIDS=($!)
if [ "$TEI_RERANK_ENABLED" = "0" ]; then
  echo "[entrypoint] rerank 已禁用（TEI_RERANK_ENABLED=0）：检索退化为 RRF 排序" >&2
else
  # shellcheck disable=SC2086
  text-embeddings-router --model-id "$TEI_RERANK_MODEL_DIR" --port "$TEI_RERANK_PORT" $TEI_RERANK_ARGS &
  PIDS+=($!)
fi
python /app/research_mcp.py --db "$RESEARCH_DB" --host 0.0.0.0 --port "$MCP_PORT" &
PIDS+=($!)
python /app/web_ui.py --db "$RESEARCH_DB" --host 0.0.0.0 --port "$WEB_PORT" &
PIDS+=($!)
python /app/admin_ui.py --host 0.0.0.0 --port "$ADMIN_PORT" &
PIDS+=($!)

echo "[entrypoint] pids=${PIDS[*]} (rerank=$TEI_RERANK_ENABLED)"

term() {
  echo "[entrypoint] 收到停止信号，正在关闭..." >&2
  kill -TERM "${PIDS[@]}" 2>/dev/null
  wait
  exit 0
}
trap term TERM INT

wait -n
code=$?
echo "[entrypoint] 子进程退出 (status=$code)，停止整容器" >&2
kill -TERM "${PIDS[@]}" 2>/dev/null
wait
exit 1
