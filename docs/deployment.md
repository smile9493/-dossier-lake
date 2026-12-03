# 部署细节

首页只留快速开始；本文收录全部部署相关细节。

## 单容器架构

一个容器内跑四个进程（`entrypoint.sh` 拉起，任一退出整容器重启）：

| 端口 | 进程 | 用途 |
|---|---|---|
| 8080 | TEI embed（bge-m3） | 入库 embedding / 检索向量化（宿主 `etl.py` 也直连它） |
| 8081 | TEI rerank（bge-reranker-v2-m3） | 检索精排 |
| 8790 | research-mcp | MCP 客户端接入 `/mcp` |
| 8800 | web_ui（Starlette） | 浏览器浏览页：检索 / 公司档案 / 主体反查 / 配置自检 |

`Dockerfile` 是两段式：从 TEI 官方镜像 COPY `text-embeddings-router` 二进制，
基础层用 `python:3.12-slim`——duckdb 2.x 存储版本(69)要求 Python≥3.11，TEI 镜像的 Ubuntu 22.04 只有 3.10。
CPU 版 router 动态链接 `libiomp5.so` 且绝对路径加载 `/usr/local/libfakeintel.so`，构建时用 ldd 自动搬运。

```bash
cp .env.example .env
make up          # GPU 机器（叠加 docker-compose.gpu.yml）
make up-cpu      # 无 GPU（TEI_IMAGE 用 cpu 版）
docker compose logs -f
```

## TEI 镜像选型

`TEI_IMAGE` 的 tag 就是显卡 compute cap 数字：

| 显卡 | compute cap | 镜像 tag |
|---|---|---|
| RTX 4060Ti / 4090（Ada） | **89** | `:89-1.8` |
| RTX 3090 / A10 / A40（Ampere） | 86 | `:86-1.8` |
| A100 | 80 | `:80-1.8` |
| H100（Hopper） | 90 | `:90-1.8` |
| T4（Turing） | 75 | `:75-1.8` |
| 无 GPU | — | `:cpu-1.8` |

bootstrap 会把检测到的镜像与参数持久化进 `.env`（只补缺失键），之后手动 `docker compose up` 也不会回退。

## 模型准备（两种方式）

- **手动下载（推荐，绕开网络问题）**：`huggingface-cli download BAAI/bge-m3 --local-dir models/bge-m3-hf`，
  再 `cp -L models/bge-m3-hf/* models/bge-m3-local/`（HF 缓存是符号链接，`cp -L` 解成真实文件）；
  reranker 同理（BAAI/bge-reranker-v2-m3 → models/bge-reranker-local）。
  一键脚本：`py -3 scripts/download_models.py`（需 `pip install huggingface_hub`，`HF_ENDPOINT` 可配镜像）。
- **在线拉**：`TEI_EMBED_MODEL_DIR=BAAI/bge-m3`（落到挂载的 `./models:/data` 缓存）。国内 hf-mirror 常报 `Header etag is missing`。

## 内存调优

TEI 宿主内存大头是 **tokenizer worker（默认按 CPU 核数起，每个一份完整分词器）**；
本仓库默认 `--tokenization-workers 2`（多核机器省 1-2GB）。权重在 GPU 模式下进显存，CPU 模式驻内存。

- 内存紧张时 `TEI_RERANK_ENABLED=0`：省约 2.6GB 内存 + 1.5GB 显存，检索自动退化为 RRF
  （评测 recall 不变，MRR 0.943 vs 1.0）。
- CPU 机器注意 warmup 峰值：bootstrap 默认 CPU 用 `--max-batch-tokens 4096 --auto-truncate`
  （bge-m3 的 `max_input_length=8192`，CPU 双模型全开实测会全局 OOM）。

## 手动单起 TEI（只要向量服务、不跑 MCP 时）

```bash
docker run -d --name tei-embed --gpus all -p 8080:80 \
  -v "$(cygpath -w "$PWD/models/bge-m3-local")":/model:ro \
  ghcr.io/huggingface/text-embeddings-inference:89-1.8 \
  --model-id /model --pooling cls --dtype float16 --max-batch-tokens 8192
```

验证：`py -3 embed_client.py`（应打印 health ok + dims 1024）。

## 入库（ETL）

```bash
# 批量（推荐）：companies/ 全量入库，带向量（TEI 已起）
py -3 scripts/build_db.py --embed --tei-url http://127.0.0.1:8080

# 单公司
py -3 etl.py --dossier path/dossier.json --code 600177.SH --db research.duckdb [--no-embed]
```

- 幂等：同 code 重跑替换事实层，按 `text_sha` 增量 embed（复用旧向量、自动补缺失向量）。
- 首次入库自动建 FTS（`chunks.seg` / `documents.summary_seg`）与 HNSW（`chunks_hnsw`）。
- **文件锁**：host 端跑 `etl.py`（读写下）前先 `docker compose stop`，入库后再 `up -d`；
  `scripts/push_data.py` 会自动处理远端的这个步骤（force-recreate）。

## 检索评测

```bash
py -3 eval_recall.py --db research.duckdb --k 5 --modes fts,vec,hybrid,rerank
```

实测（雅戈尔+吉林敖东，14 条网络/纵向查询，k=5）：

| 模式 | recall@5 | MRR |
|---|---|---|
| fts | 0.929 | 0.871 |
| vec (bge-m3) | 1.000 | 0.917 |
| hybrid (RRF) | 1.000 | 0.943 |
| **rerank** | **1.000** | **1.000** |

向量召回覆盖 FTS 漏检；RRF 提升排序；reranker 把 gold 全部排到首位。纯向量对泛化主题查询会被长文本块带偏，reranker 可纠正。

## MCP 访问与鉴权

- 地址：`http://<server>:8790/mcp`（streamable-http）。TLS/域名由部署方反代负责，本仓库不内置。
- 鉴权：`.env` 设 `MCP_AUTH_TOKENS="alice:<token>,bob:<token>"`（生成：`py -3 -c "import secrets; print(secrets.token_hex(32))"`）。
  未设置=不鉴权，**仅限内网**；对外部署必须设置。服务端只存 sha256 哈希，常量时间比较。
- 客户端示例（需支持自定义 header）：

```yaml
- id: mcp-research
  name: '@deepseek-ai/dsh-mcp-client'
  config:
    serverName: research
    url: https://mcp.example.com/mcp
    headers:
      Authorization: Bearer <token>
```

- 部署验收（要求：无 token 401 + 握手/工具/检索全通）：

```bash
py -3 scripts/verify_mcp.py --url https://mcp.example.com/mcp --token <token> --query 宁波银行
```

- **浏览页鉴权**：与 MCP 共用 `MCP_AUTH_TOKENS`。设置后 :8800 未登录会跳登录页（HMAC 签名 Cookie，
  默认 7 天，`WEB_SESSION_HOURS` 可调）；未配置=内网免登录模式。
- **反代要点**：streamable-http 要关闭响应缓冲、放宽读超时（Caddy `flush_interval -1` + `read_timeout 15m`）；
  TEI 的 8080/8081 不对外；给 MCP/浏览页加限流与访问日志。

## 服务器部署与数据同步

服务器（CPU 机）从零部署，宿主只需 python3 标准库 + Docker：

```bash
git clone <repo-url> && cd dossier-lake
python3 scripts/bootstrap.py --docker --download-models
```

**挖完数据同步**（标准流程）：

```bash
py -3 scripts/build_db.py --embed --tei-url http://127.0.0.1:8080   # 本地重建库（GPU 快）
make server-push                                                     # 直推 research.duckdb + companies/*/dossier.json
py -3 scripts/verify_mcp.py --url http://<server>:8790/mcp --token <token> --query <关键词>
```

`push_data.py` 内置旧盖新防护（本地 DB 过旧 / 远端有本地没有的档案会阻断），远端自动 force-recreate
重挂 DB（单文件 bind mount 换 inode 必须重建容器）。

## 验收样本（第 0 号 雅戈尔 600177.SH）

- ETL：13 表入库，chunks 全部含 relationship / holding_profile，幂等重跑复用向量。
- FTS：`投资` / `中信证券` / `股东 控制` / `格力电器持股比例` 均正确命中。
- 网络关系可检索：`relationship` 块文本含两端主体名，FTS 与向量均召回。
- MCP 全部工具通过；`similar` 无向量时优雅降级。
