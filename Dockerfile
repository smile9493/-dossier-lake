# dossier-lake 单容器镜像：TEI embed(:8080) + TEI rerank(:8081) + research-mcp(:8790)
#
# 为什么这么拼：
#   - TEI 官方镜像里的 text-embeddings-router 是静态链接的独立二进制（已含 CUDA/cuDNN，
#     运行时只需系统 libc/libssl/libstdc++ 和驱动注入的 libcuda.so.1），可直接 COPY；
#   - 基础层必须 Python>=3.11：duckdb 2.x 的存储版本(69)不被 1.x 读取，而 TEI 镜像的
#     Ubuntu 22.04 只有 Python 3.10；
#   - python:3.12-slim 自带 libssl3/libstdc++6，glibc 2.36 ≥ TEI 构建基线 2.35。
#   - CPU 机器：--build-arg TEI_IMAGE=ghcr.io/huggingface/text-embeddings-inference:cpu-1.8

ARG TEI_IMAGE=ghcr.io/huggingface/text-embeddings-inference:89-1.8

FROM ${TEI_IMAGE} AS tei

# GPU 版 router 全静态；CPU 版动态链接 libiomp5.so 且绝对路径加载 /usr/local/libfakeintel.so，
# 必须一并搬进最终镜像（ldd 自动发现非系统库；系统库用基础层自带的）。
RUN mkdir -p /tei-root/opt/tei-libs /tei-root/usr/local \
 && ldd /usr/local/bin/text-embeddings-router \
   | awk '/=> \/.*\.so/ && !/libstdc\+\+|libssl|libcrypto|libgcc_s|libm\.so|libc\.so/ {print $3}' \
   | sort -u | xargs -r -I{} cp {} /tei-root/opt/tei-libs/ \
 && cp /usr/local/libfakeintel.so /tei-root/usr/local/ 2>/dev/null || true

FROM python:3.12-slim

COPY --from=tei /tei-root/ /
ENV LD_LIBRARY_PATH=/opt/tei-libs
COPY --from=tei /usr/local/bin/text-embeddings-router /usr/local/bin/text-embeddings-router

WORKDIR /app
COPY requirements.txt /app/
ARG PIP_INDEX_URL=
RUN if [ -n "$PIP_INDEX_URL" ]; then \
      pip install --no-cache-dir --index-url "$PIP_INDEX_URL" -r requirements.txt; \
    else \
      pip install --no-cache-dir -r requirements.txt; \
    fi

COPY research_mcp.py agent_tools.py auth_connector.py admin_ui.py etl.py chunk_builder.py validate_dossier.py embed_client.py web_ui.py /app/
COPY static /app/static
COPY skills/company-background-investigation/assets /app/skills/company-background-investigation/assets
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh && mkdir -p /app/db

ENV RESEARCH_DB=/app/db/research.duckdb \
    TEI_EMBED_URL=http://127.0.0.1:8080 \
    TEI_RERANK_URL=http://127.0.0.1:8081 \
    TEI_EMBED_MODEL_DIR=/models/embed \
    TEI_RERANK_MODEL_DIR=/models/rerank \
    TEI_EMBED_PORT=8080 \
    TEI_RERANK_PORT=8081 \
    MCP_PORT=8790 \
    WEB_PORT=8800 \
    HUGGINGFACE_HUB_CACHE=/data

EXPOSE 8080 8081 8790 8800

HEALTHCHECK --start-period=300s --interval=20s --timeout=10s --retries=30 CMD \
  python -c "import os,socket,urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=3); os.environ.get('TEI_RERANK_ENABLED','1')!='0' and urllib.request.urlopen('http://127.0.0.1:8081/health', timeout=3); urllib.request.urlopen('http://127.0.0.1:8800/healthz', timeout=3); socket.create_connection(('127.0.0.1', 8790), 3).close()"

ENTRYPOINT ["/entrypoint.sh"]
