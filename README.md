# dossier-lake

A股公司调查**档案湖**：`dossier.json` → DuckDB（事实层 + FTS + 向量）→ MCP 检索服务。

> 以 `company-background-investigation` / `capital-network-investigation` skill 的产出为输入，
> 批量归档数百只 A 股的公司档案，供任意 MCP 客户端（如 dsh 等）只读检索。
> 设计见 [DESIGN.md](DESIGN.md)。

## 架构（四层解耦）

```
生产层 runner        dossier.json（skill 产出 / Tushare·akshare 结构化）
      │
事实层 DuckDB        research.duckdb（13 表，唯一真相，可 SQL 审计）
      │  派生（可全量重建）
索引层 FTS + 向量    chunks.seg（jieba 分词）+ chunks.embedding（bge-m3/HNSW）
      │  只读
服务层 MCP           research_mcp.py（search/get_company/get_entity/list_companies/similar）
```

原则：**结构化优先、LLM 补叙事**；向量是派生索引，随时可重建；hybrid 检索（metadata 过滤 → FTS ∪ 向量 → RRF）。

## 零、全新克隆首跑（约 5 分钟 + 模型下载）

```bash
cp .env.example .env                 # 可选：改模型目录 / 端口 / TEI_RERANK_ENABLED
py -3 -m pip install -r requirements.txt
py -3 scripts/bootstrap.py --download-models   # 或 make bootstrap；缺模型时自动下载（约 4.5GB）
```

bootstrap 会：检查依赖与模型 → 临时起 TEI 把 `companies/*/dossier.json` 建库到 `research.duckdb`
（embedding 失败自动降级纯 FTS）→ 构建镜像并启动单容器 → 健康检查 → 打印入口：

- 浏览页 http://localhost:8800/ ；配置自检 http://localhost:8800/config ；MCP http://localhost:8790/mcp
- GPU 自动检测：有 GPU 用 `89-1.8` 镜像 + float16；无 GPU 用 `cpu-1.8` + float32
- 常用参数：`--rebuild`（强制重建库）、`--no-embed`（纯 FTS）、`--no-up`（只建库）

**模型与数据源（都可选，不阻塞开箱）**：
- 模型下载可自己动手（README 下方有手动命令），`--download-models` 只是省事的可选项；
- **商业数据源（快查/企查查）留空即可跑**：基础调查用网页检索 + 公告就能做，配置后质量更高；
- 行情旁证库 `MARKET_DB` 同样可换使用者自己的库（接口契约见 [docs/data-sources.md](docs/data-sources.md)）。

已有库时日常启动：`make up`（GPU）/ `make up-cpu`（无 GPU）。调查新公司需要安装 `skills/`（见 [skills/README.md](skills/README.md)）。

**挖完数据同步**（标准流程）：本地 `py -3 scripts/build_db.py --embed --tei-url http://127.0.0.1:8080` 重建库
→ `make server-push` 直推 `research.duckdb + companies/*/dossier.json` 到部署服务器并自动重建容器；
脚本带旧盖新防护（本地 DB 过旧 / 远端有本地没有的档案会阻断）。

## 目录

| 路径 | 作用 |
|---|---|
| `DESIGN.md` | 架构设计（数据模型/索引/服务/选型/实测结论） |
| `chunk_builder.py` | dossier.json → 可检索块（jieba 预分词 + text_sha 增量） |
| `embed_client.py` | TEI embedding/rerank 的 HTTP 封装（失败即抛错，不写零向量） |
| `etl.py` | dossier.json → research.duckdb（13 表 + FTS + 向量 + HNSW） |
| `research_mcp.py` | 只读 MCP 服务（5 工具） |
| `runner.py` | 批量编排状态机（discovered→…→indexed，断点续跑） |
| `eval_recall.py` | recall@k / MRR 评测（FTS / 向量 / hybrid 对比） |
| `Dockerfile` / `entrypoint.sh` | 单容器镜像：TEI embed + rerank + research-mcp + 浏览页 |
| `web_ui.py` | 只读浏览页（Starlette，:8800；检索/公司档案/主体反查/配置自检） |
| `docker-compose.yml` | 单容器编排（8080/8081/8790/8800；默认不占 GPU） |
| `docker-compose.gpu.yml` | GPU 加速覆盖（与上文件叠加） |
| `scripts/bootstrap.py` | 全新克隆一键首跑（建库→起容器→健康检查） |
| `scripts/verify_mcp.py` | MCP 部署自检（鉴权 401 + 握手/工具/检索） |
| `skills/` | 配套调查技能包（安装方式与数据源开通清单） |
| `deploy/tei-gpu/` | 特殊架构备用：自编译 GPU TEI（官方镜像已覆盖，通常不需要） |
| `.github/workflows/build-tei-gpu.yml` | GHCR 自动构建 sm_89 TEI（备用） |

## 依赖

```bash
py -3 -m pip install -r requirements.txt   # duckdb jieba mcp[cli] pytest
```

## 一、部署（单容器：TEI×2 + research-mcp）

一个容器内跑四个进程（`entrypoint.sh` 拉起，任一退出整容器重启）：

| 端口 | 进程 | 用途 |
|---|---|---|
| 8080 | TEI embed（bge-m3） | 入库 embedding / 检索向量化（宿主 `etl.py` 也直连它） |
| 8081 | TEI rerank（bge-reranker-v2-m3） | 检索精排 |
| 8790 | research-mcp | MCP 客户端接入 `/mcp` |
| 8800 | web_ui（Starlette） | 浏览器浏览页：检索 / 公司档案 / 主体反查 |

`Dockerfile` 是两段式：从 TEI 官方镜像 COPY 静态 `text-embeddings-router` 二进制（含 CUDA），
基础层用 `python:3.12-slim`——duckdb 2.x 存储版本(69)要求 Python≥3.11，TEI 镜像的 Ubuntu 22.04 只有 3.10。

```bash
cp .env.example .env      # 按需改 TEI_IMAGE / 模型目录 / RESEARCH_DB_FILE
make bootstrap            # 或 make up（GPU 机器）/ make up-cpu（无 GPU，需 cpu 镜像）
docker compose logs -f    # 看启动日志
```

起好后浏览器打开 `http://<host>:8800/` 即可检索/浏览档案。

**关键：TEI_IMAGE 的 tag 就是显卡 compute cap 数字**（只作为二进制来源）：

| 显卡 | compute cap | 镜像 tag |
|---|---|---|
| RTX 4060Ti / 4090（Ada） | **89** | `:89-1.8` |
| RTX 3090 / A10 / A40（Ampere） | 86 | `:86-1.8` |
| A100 | 80 | `:80-1.8` |
| H100（Hopper） | 90 | `:90-1.8` |
| T4（Turing） | 75 | `:75-1.8` |
| 无 GPU | — | `:cpu-1.8`（同时删 compose 里 GPU 预留段） |

模型两种加载方式：
- **本地目录（推荐，绕开下载）**：`huggingface-cli download BAAI/bge-m3 --local-dir models/bge-m3-hf`，
  再 `cp -L models/bge-m3-hf/* models/bge-m3-local/`（HF 缓存是符号链接，`cp -L` 解成真实文件），
  compose 默认挂到容器 `/models/embed`。
- **在线拉**：`TEI_EMBED_MODEL_DIR=BAAI/bge-m3`（落到挂载的 `./models:/data` 缓存）。国内 hf-mirror 常报 `Header etag is missing`。

> 内存提示：TEI 的宿主内存大头是 **tokenizer worker（默认按 CPU 核数起，每个一份完整分词器）** 和模型加载路径，
> 权重本身在显存里。本仓库默认 `--tokenization-workers 2`（32 核机器上可省 1-2GB）；
> 内存仍紧张时设 `TEI_RERANK_ENABLED=0`：省约 2.6GB 内存 + 1.5GB 显存，检索自动退化为 RRF 排序（recall 不变，MRR 0.943 vs 1.0）。

> 只想要 TEI、不跑 MCP 时，也可手动单起（Windows Git Bash 用 `MSYS_NO_PATHCONV=1` + `cygpath -w`）：

```bash
docker run -d --name tei-embed --gpus all -p 8080:80 \
  -v "$(cygpath -w "$PWD/models/bge-m3-local")":/model:ro \
  ghcr.io/huggingface/text-embeddings-inference:89-1.8 \
  --model-id /model --pooling cls --dtype float16 --max-batch-tokens 8192
```

验证：`py -3 embed_client.py`（应打印 health ok + dims 1024）。embed_client 走 TEI 原生 `/embed` 端点。

## 二、入库（ETL）

```bash
# 带向量（TEI 已起）
py -3 etl.py --dossier path/dossier.json --code 600177.SH --db research.duckdb

# 不带向量（只建事实层+FTS）
py -3 etl.py --dossier ... --code 600177.SH --db research.duckdb --no-embed
```

- 幂等：同 code 重跑替换事实层，按 `text_sha` 增量 embed（复用旧向量、自动补缺失向量）。
- 首次入库后建 FTS（chunks.seg / documents.summary_seg）与 HNSW（chunks_hnsw）。

## 三、检索服务 + 评测

```bash
py -3 research_mcp.py --db research.duckdb --host 0.0.0.0 --port 8790   # /mcp（search 默认 rerank）
py -3 eval_recall.py --db research.duckdb --k 5 --modes fts,vec,hybrid,rerank   # recall/MRR
```

`search` 采用「向量+FTS 召回候选池 → RRF 融合 → bge-reranker 精排」；rerank 服务不可用时自动降级为 RRF。

**实测（雅戈尔+吉林敖东两档，14 条网络/纵向查询，k=5）：**

| 模式 | recall@5 | MRR |
|---|---|---|
| fts | 0.929 | 0.871 |
| vec (bge-m3) | 1.000 | 0.917 |
| hybrid (RRF) | 1.000 | 0.943 |
| **rerank** | **1.000** | **1.000** |

结论：向量召回覆盖 FTS 漏检；RRF 融合提升排序；reranker 把 gold 全部排到首位（MRR=1.0）。纯向量对"泛化主题查询"会因长文本块占优而排序偏差（如"参股券商投资收益"top2 被更长的块吸走），reranker 可纠正。

### MCP 访问与鉴权（服务器部署）

- 地址：`http://<server>:8790/mcp`（streamable-http）。TLS/域名由部署方的反代层负责，本仓库不内置。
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

- 部署自检（要求：无 token 401 + 握手/工具/检索全通）：

```bash
py -3 scripts/verify_mcp.py --url https://mcp.example.com/mcp --token <token> --query 宁波银行
```

- **浏览页鉴权**：与 MCP 共用 `MCP_AUTH_TOKENS`。设置后浏览器打开 :8800 会先跳登录页（输入任一 token，
  HMAC 签名 Cookie 会话，默认 7 天，`WEB_SESSION_HOURS` 可调）；未配置=内网免登录模式。

- 反代要点：streamable-http 要关闭响应缓冲、放宽读超时（Caddy 用 `flush_interval -1` + `read_timeout 15m`）；
  TEI 的 8080/8081 不对外；给 MCP/浏览页加限流与访问日志。

## 四、实测坑（必读）

1. **FTS 中文必须 jieba 预分词**：入库 `seg` 列、查询侧都要分词，否则整句被当一词（0 命中）。
2. **HNSW 索引必须命名**：`CREATE INDEX chunks_hnsw ON chunks USING HNSW (embedding)`。
3. **DuckDB 只读连接可跑 FTS**（实测 OK）。
4. **纯 FTS 排序 summary 霸榜**（长文本覆盖词多）→ 需 hybrid + reranker 纠偏。
5. **embed 失败必须抛错**，绝不写零向量。
6. TEI 预编译镜像与显卡 compute cap 必须匹配（见上）。
7. **DuckDB 2.0 存储版本(69) duckdb 1.x 读不了**：容器 Python 必须 ≥3.11，故单容器基础层用 `python:3.12-slim`（不沿用 TEI 镜像的 py3.10）。
8. **入库会与只读 MCP 抢文件锁**：host 端跑 `etl.py`（读写下）前先 `docker compose stop`，入库后再 `up -d`。

## 五、验收（第 0 号样本 雅戈尔 600177.SH）

- ETL：13 表入库，chunks=68（含 relationship / holding_profile），幂等重跑复用。
- FTS：`投资` / `中信证券` / `股东 控制` / `格力电器持股比例` 均正确命中。
- 网络关系可检索：`relationship` 块文本含两端主体名，FTS 与向量均召回。
- MCP 5 工具全部通过；`similar` 无向量时优雅降级。

## 致谢

- 调查技能原作者：**[ZRainbow1275](https://github.com/ZRainbow1275)**（[ZRainbow1275/skills](https://github.com/ZRainbow1275/skills)）。`skills/company-background-investigation` 出自其仓库；`skills/capital-network-investigation` 为基于同一方法体系的资本网络扩展技能，一并致谢。
- 感谢 [linux.do](https://linux.do) 社区的分享与讨论。

## License

两个调查技能的版权归原作者所有（原作者仓库未附许可证，使用请遵循其意愿）；其余项目代码仅供个人投资研究使用。数据来源以各公司公告/公开报道为准，报告内均标注出处。


## 适用范围与兼容性（开源说明）

本项目是**本地参考实现/最小可跑样例**，不是绑定某套私有基础设施的产品。换机器/换环境时按需替换适配器即可：

- **不需要 NAS**：事实层是单文件 DuckDB（`research.duckdb`），任意 Linux/Windows 目录即可；换 Postgres/SQLite 也可（见 `docs/data-sources.md`）。
- **不需要通达信**：`fetch_market.py` 可对接任意含日线/估值/股东表的数据库；无行情库时仅做「关系拓扑」也成立。
- **向量可选**：任何 TEI 兼容 `/embed`、`/rerank` 服务可替换；不部署则自动退化为纯 FTS。
- **LLM 可选**：`answer()` 走 OpenAI 兼容接口；不配则返回「带引用的抽取式证据」，绝不编造。
- **工商数据可选**：默认给的是「同花顺·快查 MCP」示例，也可换其它登记数据源或手工录入 dossier。
- **私有地址/路径**：写入 `~/.dossier-lake.local.json` 或环境变量（见 `scripts/ds_config.py`），**不入库**。

> 我们的实现只验证了「本地+DuckDB+TEI+一个工商 MCP」这一条最小链路；更多环境适配属于使用者按上述接口自行替换。
