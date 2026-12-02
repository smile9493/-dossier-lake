# dossier-lake

A股公司调查**档案湖**：`dossier.json` → DuckDB（事实层 + FTS + 向量）→ MCP 检索服务。

> 以 `company-background-investigation` / `capital-network-investigation` skill 的产出为输入，
> 批量归档数百只 A 股的公司档案，供 NAS 上的 dsh / gupiao-core 通过 MCP 只读检索。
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

### 为什么自编译

官方预编译镜像只有 `turing`(sm_75) / `hopper`(sm_90)；本机 **RTX 4060 Ti 是 Ada(sm_89)**，
两者都不匹配，会报 `Runtime compute cap 89 is not compatible with compile time compute cap 75/90`。
TEI 的 `Dockerfile-cuda` 支持 `sm_80..89` 分支（nvprune 保留 sm_80+sm_89），自编译即可。

### 方式 A：拉 GHCR 现成镜像（推荐，免编译）

```bash
docker pull ghcr.io/smile9493/dossier-lake-tei:1.8.0-cu122-sm89
```

### 方式 B：本地自编译（约 10–20 分钟）

```bash
cd deploy/tei-gpu
CUDA_COMPUTE_CAP=89 IMAGE=ghcr.io/smile9493/dossier-lake-tei ./build.sh
```

### 方式 C：从 HF 备份恢复 tar

```bash
huggingface-cli download smile9493/dossier-lake-tei-images \
  dossier-lake-tei-1.8.0-cu122-sm89.tar.gz --repo-type dataset --local-dir .
gunzip -c dossier-lake-tei-1.8.0-cu122-sm89.tar.gz | docker load
```

### 启动（docker compose 一把起）

```bash
cp .env.example .env      # 填 TEI_IMAGE
docker compose up -d
docker compose logs -f tei-embed     # 首次会拉 bge-m3(~2.3G)
```

或手动：

```bash
# embed :8080
docker run -d --name tei-embed --gpus all -p 8080:80 -v $PWD/models:/data \
  -e HF_ENDPOINT=https://hf-mirror.com \
  ghcr.io/smile9493/dossier-lake-tei:1.8.0-cu122-sm89 \
  --model-id BAAI/bge-m3 --pooling cls --dtype float16 --max-batch-tokens 8192

# rerank :8081
docker run -d --name tei-rerank --gpus all -p 8081:80 -v $PWD/models:/data \
  -e HF_ENDPOINT=https://hf-mirror.com \
  ghcr.io/smile9493/dossier-lake-tei:1.8.0-cu122-sm89 \
  --model-id BAAI/bge-reranker-v2-m3 --dtype float16
```

验证：`py -3 embed_client.py`（应打印 health ok + dims 1024）。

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
py -3 research_mcp.py --db research.duckdb --host 0.0.0.0 --port 8790   # /mcp
py -3 eval_recall.py --db research.duckdb --k 5                          # recall/MRR
```

dsh 接入（cordis.patch.yml 加一段，仿 mcp-gupiao-core）：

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
