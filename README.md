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
| `deploy/tei-gpu/` | 自编译 GPU TEI 构建与发布脚本 |
| `docker-compose.yml` | TEI(embed/rerank) + research-mcp 一键编排 |
| `.github/workflows/build-tei-gpu.yml` | GHCR 自动构建 sm_89 TEI |

## 依赖

```bash
py -3 -m pip install -r requirements.txt   # duckdb jieba mcp[cli] pytest
```

## 一、起 embedding / rerank 服务（TEI，Rust）

### 直接用官方预编译镜像（免自编译）

**关键：TEI 官方镜像的 tag 就是显卡 compute cap 数字**，无需自己编译。

| 显卡 | compute cap | 镜像 tag |
|---|---|---|
| RTX 4060Ti / 4090（Ada） | **89** | `:89-1.8` |
| RTX 3090 / A10 / A40（Ampere） | 86 | `:86-1.8` |
| A100 | 80 | `:80-1.8` |
| H100（Hopper） | 90 | `:90-1.8` |
| T4（Turing） | 75 | `:75-1.8` |

```bash
docker pull ghcr.io/huggingface/text-embeddings-inference:89-1.8   # 本机 4060Ti=sm_89
```

> 早期误用 `turing`/`hopper` 标签（=sm_75/sm_90）才报 "compute cap 89 not compatible"，
> 其实官方早就有 `89` 标签。`deploy/tei-gpu/` 的自编译脚本已不再需要，仅留作特殊架构备用。

### 启动（docker compose 一把起，推荐）

```bash
cp .env.example .env      # 填 TEI_IMAGE（默认 89-1.8）与本地模型目录
docker compose up -d
docker compose logs -f tei-embed
```

模型两种加载方式：
- **在线拉**：`--model-id BAAI/bge-m3`，容器设 `HF_ENDPOINT`。国内 hf-mirror 常报 `Header etag is missing`。
- **本地目录（推荐，绕开下载）**：先用 `huggingface-cli download BAAI/bge-m3 --local-dir models/bge-m3-hf`，
  再 `cp -L models/bge-m3-hf/* models/bge-m3-local/`（HF 缓存是符号链接，`cp -L` 解成真实文件），
  容器挂 `./models/bge-m3-local:/model:ro` 且 `--model-id /model`。

或手动（Windows Git Bash 注意用 `MSYS_NO_PATHCONV=1` + `cygpath -w` 避免路径被转换）：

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

MCP 客户端接入示例（以 dsh 的 cordis.patch.yml 为例）：

```yaml
- id: mcp-research
  name: '@deepseek-ai/dsh-mcp-client'
  config:
    serverName: research
    url: http://<nas-ip>:8790/mcp
```

## 四、实测坑（必读）

1. **FTS 中文必须 jieba 预分词**：入库 `seg` 列、查询侧都要分词，否则整句被当一词（0 命中）。
2. **HNSW 索引必须命名**：`CREATE INDEX chunks_hnsw ON chunks USING HNSW (embedding)`。
3. **DuckDB 只读连接可跑 FTS**（实测 OK）。
4. **纯 FTS 排序 summary 霸榜**（长文本覆盖词多）→ 需 hybrid + reranker 纠偏。
5. **embed 失败必须抛错**，绝不写零向量。
6. TEI 预编译镜像与显卡 compute cap 必须匹配（见上）。

## 五、验收（第 0 号样本 雅戈尔 600177.SH）

- ETL：13 表入库，chunks=68（含 relationship / holding_profile），幂等重跑复用。
- FTS：`投资` / `中信证券` / `股东 控制` / `格力电器持股比例` 均正确命中。
- 网络关系可检索：`relationship` 块文本含两端主体名，FTS 与向量均召回。
- MCP 5 工具全部通过；`similar` 无向量时优雅降级。

## License

仅供个人投资研究使用。数据来源以各公司公告/公开报道为准，报告内均标注出处。


## 适用范围与兼容性（开源说明）

本项目是**本地参考实现/最小可跑样例**，不是绑定某套私有基础设施的产品。换机器/换环境时按需替换适配器即可：

- **不需要 NAS**：事实层是单文件 DuckDB（`research.duckdb`），任意 Linux/Windows 目录即可；换 Postgres/SQLite 也可（见 `docs/data-sources.md`）。
- **不需要通达信**：`fetch_market.py` 可对接任意含日线/估值/股东表的数据库；无行情库时仅做「关系拓扑」也成立。
- **向量可选**：任何 TEI 兼容 `/embed`、`/rerank` 服务可替换；不部署则自动退化为纯 FTS。
- **LLM 可选**：`answer()` 走 OpenAI 兼容接口；不配则返回「带引用的抽取式证据」，绝不编造。
- **工商数据可选**：默认给的是「同花顺·快查 MCP」示例，也可换其它登记数据源或手工录入 dossier。
- **私有地址/路径**：写入 `~/.dossier-lake.local.json` 或环境变量（见 `scripts/ds_config.py`），**不入库**。

> 我们的实现只验证了「本地+DuckDB+TEI+一个工商 MCP」这一条最小链路；更多环境适配属于使用者按上述接口自行替换。
