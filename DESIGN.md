# A股公司调查档案库 · 数据与检索架构设计

> 目标：用 `company-background-investigation` skill 批量调查数百只 A 股并建档，产出一个可被任意 MCP 客户端通过 MCP 检索的「事实层 + 全文 + 向量」数据底座；v2 扩展为「读写 + 工具聚合 + 单配置开箱」的研究工作台。
> 版本：v2 设计稿（待评审）｜v1 日期：2026-12-03（第 0 号样本：雅戈尔 600177）｜v2 日期：2026-12-04
> **v1 → v2 范围变化**：服务层由「只读 5 工具」扩展为「只读检索（保留）× 写路径 `submit_dossier` × 工具聚合代理 render/market/search/enterprise」；新增 §4.5 配置系统（单配置收敛 + `/setup` 页面）；§5 生产层写入路径从「宿主手工 etl」演进为「服务端提交即入库」；§10 新增 P6–P8（见阶段表）。

---

## 0. 设计原则（先定这几条，后面全部推导自它）

1. **事实层是唯一真相（Source of Truth）**。结构化表 = 可审计、可 SQL 的源；全文与向量都是**派生索引**，随时可从事实层一键重建。
2. **解耦四层**：生产层（runner）｜事实层（DB）｜索引层（FTS + Vector）｜服务层（MCP）。任一层可单独替换。
3. **结构化优先，LLM 补叙事**。财务/股东/高管/分红走 Tushare/akshare；LLM 只做叙事综合、证据核验、口径纠错、关系推断。这是控制 token 成本的分水岭。
4. **hybrid 检索**：先 metadata 过滤，再向量相似；纯向量 top-k 在几百只规模会召回噪声。
5. **契约先行**：dossier.json 的 schema 一旦冻结，未来从 DuckDB 迁到 Postgres/Qdrant 只是重跑 ETL + 改连接串。
6. **可重建性**：每个派生索引记录 `model / built_at / source_hash`，换 embedding 模型能精确识别并重建。
7. **密钥只在服务端**：商业数据源（快查/企查查/搜索引擎/NAS）密钥只存服务器 `.env`，agent 侧永不接触真值——「口令不落盘」纪律的规模化形态。
8. **工具聚合优先于技能携带**：校验/渲染/取数等确定性能力一律收敛为服务端 MCP 工具，skill 只留方法论——降低 skill 复杂度的唯一手段（v2 §4.4）。

---

## 1. 数据分层总览

```
┌─────────────────────────────────────────────────────────────┐
│ 生产层  runner（批量、断点续跑、幂等）                          │
│   ├─ 结构化采集：Tushare/akshare → facts（近零 token）          │
│   └─ LLM 调查：company-background-investigation → dossier.json │
└───────────────┬─────────────────────────────────────────────┘
                │ 归一化 ETL（dossier.json → 扁平表）
┌───────────────▼─────────────────────────────────────────────┐
│ 事实层  research.duckdb（单文件，NAS 卷）                       │
│   companies / people / relationships / sources / findings /   │
│   questions / sections / timeline / claims / evidence /        │
│   facts（结构化财务股东）/ documents（元数据）                  │
└───────────────┬─────────────────────────────────────────────┘
                │ 派生（可全量重建）
┌───────────────▼─────────────────────────────────────────────┐
│ 索引层  ┌ FTS 倒排（DuckDB FTS 扩展）                          │
│         └ Vectors（DuckDB VSS 扩展 / HNSW；chunk 级）          │
└───────────────┬─────────────────────────────────────────────┘
                │ 只读查询
┌───────────────▼─────────────────────────────────────────────┐
│ 服务层  research-mcp（只读 MCP server）                        │
│   search / get_company / get_entity / list / similar          │
│   ← dsh（mcp-research）、gupiao-core 调用                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. 事实层 Schema（DuckDB）

### 2.1 设计取舍
- **一司一 dossier.json**：skill 天然产出这个同构文件，是 ETL 的唯一输入。
- **扁平化**：dossier 是嵌套 JSON（sections.blocks、entity.fields、claims.evidence），入库时**拆成关系表**，保留 `company_code` 外键 + `json_extract` 存原始块。
- **原始 JSON 也留一份**：`documents.raw_json` 存完整 dossier，便于重建与追溯（体积可控：单司 ~60KB）。

### 2.2 表结构

```sql
-- 文档主表（一司一行）
CREATE TABLE documents (
  company_code   VARCHAR PRIMARY KEY,   -- '600177.SH'
  company_name   VARCHAR,
  root_id        VARCHAR,               -- dossier.meta.root_id
  as_of          DATE,                  -- 数据截至日
  schema_version INTEGER,
  title          VARCHAR,
  summary        TEXT,                  -- meta.summary（叙事摘要）
  language       VARCHAR,
  raw_json       TEXT,                  -- 完整 dossier.json（可重建）
  source_hash    VARCHAR,               -- raw_json 的 sha256
  report_path    VARCHAR,               -- 成品 HTML 路径
  built_at       TIMESTAMP,
  embed_status   VARCHAR                -- pending / done / stale
);

-- 主体（人/公司/机构/品牌/投资方）
CREATE TABLE entities (
  company_code VARCHAR,                 -- 所属调查
  entity_id    VARCHAR,                 -- dossier 内稳定 ID
  name         VARCHAR, short_name VARCHAR,
  type         VARCHAR,                 -- company/person/investor/institution/brand/product
  status       VARCHAR, cluster VARCHAR,
  importance   INTEGER,
  summary      TEXT,
  aliases      JSON,                    -- 数组
  fields_json  JSON,                    -- 结构化字段（label/value/sources）
  PRIMARY KEY (company_code, entity_id)
);

-- 关系（图谱边）
CREATE TABLE relationships (
  company_code VARCHAR,
  rel_id       VARCHAR,
  from_id      VARCHAR, to_id VARCHAR,
  type         VARCHAR,                 -- ownership/control/employment/family/investment/acquisition/operation
  label        VARCHAR, nature VARCHAR, status VARCHAR,
  percent      DOUBLE,                  -- 持股比例（可空）
  date         DATE,
  sources      JSON,
  PRIMARY KEY (company_code, rel_id)
);

-- 来源
CREATE TABLE sources (
  company_code VARCHAR, source_id VARCHAR,
  title VARCHAR, url VARCHAR, kind VARCHAR, publisher VARCHAR,
  published_at DATE, observed_at DATE, locator VARCHAR, excerpt TEXT,
  PRIMARY KEY (company_code, source_id)
);

-- 判断（findings）
CREATE TABLE findings (
  company_code VARCHAR, finding_id VARCHAR,
  title VARCHAR, text TEXT, sources JSON, entity_ids JSON,
  PRIMARY KEY (company_code, finding_id)
);

-- 核心问题（questions）—— 高价值叙事，重点 embed
CREATE TABLE questions (
  company_code VARCHAR, question_id VARCHAR,
  question TEXT, answer TEXT, why_it_matters TEXT,
  sources JSON, evidence_json JSON,
  PRIMARY KEY (company_code, question_id)
);

-- 时间线
CREATE TABLE timeline (
  company_code VARCHAR, seq INTEGER,
  date DATE, title VARCHAR, text TEXT, sources JSON, entity_ids JSON,
  PRIMARY KEY (company_code, seq)
);

-- 主张 + 证据（可追溯性核心）
CREATE TABLE claims (
  company_code VARCHAR, claim_id VARCHAR,
  text TEXT, kind VARCHAR,                 -- fact/analysis
  published_at DATE, effective_at DATE, as_of DATE, accessed_at DATE,
  entity_ids JSON, source_ids JSON,
  PRIMARY KEY (company_code, claim_id)
);
CREATE TABLE claim_evidence (
  company_code VARCHAR, claim_id VARCHAR,
  source_id VARCHAR, locator VARCHAR, snapshot_id VARCHAR,
  published_at DATE, accessed_at DATE
);

-- 证据留存（原始材料哈希）
CREATE TABLE evidence (
  company_code VARCHAR, snapshot_id VARCHAR,
  source_id VARCHAR, representation VARCHAR, status VARCHAR,
  captured_at DATE, path VARCHAR, sha256 VARCHAR, bytes BIGINT,
  PRIMARY KEY (company_code, snapshot_id)
);

-- 结构化事实（来自 Tushare/akshare，非 LLM）
CREATE TABLE facts (
  company_code VARCHAR, metric VARCHAR, period VARCHAR,
  value DOUBLE, unit VARCHAR, src VARCHAR, as_of DATE,
  PRIMARY KEY (company_code, metric, period, src)
);

-- 指标卡（展示用）
CREATE TABLE metrics (
  company_code VARCHAR, seq INTEGER,
  label VARCHAR, value VARCHAR, detail VARCHAR, sources JSON,
  PRIMARY KEY (company_code, seq)
);
```

### 2.3 关系表（跨公司通用图谱）
把 `entities`/`relationships` 再抽一层**全局图**，用于跨公司查询（如"哪些公司被同一实控人控制"）：

```sql
-- 全局主体（去重后的自然人/机构，跨公司唯一）
CREATE TABLE global_entities (
  global_id VARCHAR PRIMARY KEY,          -- 归一化标识（见 §6 消歧）
  canonical_name VARCHAR, type VARCHAR,
  aliases JSON, first_seen DATE
);
-- 主体映射：调查内 ID → 全局 ID
CREATE TABLE entity_links (
  company_code VARCHAR, entity_id VARCHAR, global_id VARCHAR,
  confidence DOUBLE, PRIMARY KEY (company_code, entity_id)
);
```

---

## 3. 索引层

### 3.1 全文索引（FTS）
```sql
INSTALL fts; LOAD fts;
PRAGMA create_fts_index('documents', 'company_code',
  'company_name, summary, title', overwrite=1);
-- 正文级：把 questions.answer / findings.text / sections 文本拼成一个 search_docs 视图再建索引
```
- 用途：关键词/短语检索（"股权质押""中信证券"）。
- 中文分词：DuckDB FTS 对中文默认按空白，需在入库前**预分词**（用 jieba 生成 `search_text` 字段，空格连接），或退而用 `LIKE`/`contains`。**设计上先在 ETL 里做 jieba 预分词落一列**，稳妥。

### 3.2 向量索引（VSS）
```sql
INSTALL vss; LOAD vss;
SET hnsw_enable_experimental_persistence = true;
CREATE TABLE chunks (
  chunk_id     VARCHAR PRIMARY KEY,       -- '{company_code}:{kind}:{seq}'
  company_code VARCHAR, kind VARCHAR,     -- finding/question/entity_summary/section/summary
  entity_id    VARCHAR,                   -- 可选，主体级 chunk
  text         TEXT,                      -- 被 embed 的原文
  text_sha     VARCHAR,                   -- 内容指纹，增量判断
  embedding    FLOAT[1024],               -- bge-m3 = 1024 维
  model        VARCHAR,                   -- 'bge-m3'
  built_at     TIMESTAMP
);
CREATE INDEX chunks_vec ON chunks USING HNSW (embedding) WITH (metric='cosine');
```

**分块策略**（决定检索质量）：
| kind | 来源 | 粒度 |
|---|---|---|
| `summary` | meta.summary | 整段（1 块/司） |
| `finding` | findings.text | 每条 1 块 |
| `question` | questions.question+answer | 每条 1 块（**最重要**） |
| `entity_summary` | entity.summary | 每个核心实体 1 块 |
| `section` | sections.blocks 文本 | 每 block 1 块 |

- 500 司 × ~30 块 ≈ **1.5 万向量**；全 A 股 5000 司 ≈ **15 万**。DuckDB VSS 完全够用。
- **不 embed**：纯数字/表格（facts/metrics）、evidence 原文（走 FTS）。

### 3.3 推理服务：Rust 原生（TEI）

**选型**：Hugging Face **Text Embeddings Inference（TEI）**——Rust + Candle 编写，专为 embedding/rerank 推理，非 Python 框架套壳。单进程、显存低、启动快，消费卡友好；原生 OpenAI 兼容 `/v1/embeddings` 与 `/rerank`，ETL 与 research-mcp 走 HTTP，不背 torch 依赖。

**本机硬件**：RTX 4060 Ti **16GB**（Ada, sm_89）。16G 可同时常驻 embed + rerank 两服务并留 batch 余量。

| 角色 | 模型 | 参数 | 显存(fp16) | 备注 |
|---|---|---|---|---|
| embed | `BAAI/bge-m3` | 568M | ~1.2G | 1024 维、8192 上下文、中文强、含 sparse |
| rerank | `BAAI/bge-reranker-v2-m3` | 568M | ~1.2G | top50→top5 |
| embed(对比轨) | `Qwen3-Embedding-0.6B` | 0.6B | ~1.5G | MTEB 多语第一梯队，同 1024 维 |

**部署（Docker，Ada 用 turing tag，勿用 latest）**：
```bash
# embed :8080
docker run --gpus all -p 8080:80 -v %CD%/models:/data \
  -e HF_ENDPOINT=https://hf-mirror.com \
  ghcr.io/huggingface/text-embeddings-inference:turing-1.8 \
  --model-id BAAI/bge-m3 --pooling cls --max-batch-tokens 8192

# rerank :8081
docker run --gpus all -p 8081:80 -v %CD%/models:/data \
  -e HF_ENDPOINT=https://hf-mirror.com \
  ghcr.io/huggingface/text-embeddings-inference:turing-1.8 \
  --model-id BAAI/bge-reranker-v2-m3
```
- 前置校验：`docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi` 须能出卡。
- 坑：镜像 tag 按 GPU 代际（cpu/turing/hopper），Ada 用 `turing-*`；bge-m3 必须 `--pooling cls`；国内设 `HF_ENDPOINT=hf-mirror`。

**Rust 备选**（按场景）：`fastembed-rs`（进程内库，ETL 若改 Rust 时用）、`mistral.rs`（需同进程 LLM+embed 时）。

**调用契约**（ETL 用 Python `embed_client.py`，见 §5.4）：
```
POST :8080/v1/embeddings   {model, input:[...]} → {data:[{embedding:[1024]}]}
POST :8081/rerank          {query, documents:[...], top_n} → {results:[{index, score}]}
```
- **query/passage 前缀不对称**：bge-zh 系查询加指令前缀，passage 不加；搞反召回掉一截。
- **只 embed 变化块**：`text_sha` 比对，命中则复用旧向量。

### 3.4 向量是派生数据的铁律
- `chunks.model` + `documents.embed_status` 支持"换模型→标记 stale→只重建受影响块"。
- 每次 ETL 用 `text_sha` 比对，**只 embed 变化的块**。
- 选型不拍死：bge-m3 vs Qwen3-Embedding、开/关 reranker、纯向量 vs hybrid，用 30–50 条带答案查询集测 `recall@10 / MRR` 后裁决（§7）。

---

## 4. 服务层：research-mcp（v1 只读 + v2 读写/聚合）

### 4.1 工具集（5 个，够用不贪多）
| 工具 | 输入 | 输出 | 走哪条 |
|---|---|---|---|
| `search(query, filters?, k?)` | 自然语言/关键词 + 过滤（行业/代码/kind/日期） | 命中块 + 来源 + 公司 | hybrid：metadata 预过滤 → FTS ∪ 向量 → 重排 |
| `get_company(code)` | 6 位代码 | 该司完整 dossier（结构化摘要 + 核心问题 + 判断 + 关键关系） | 事实层直取 |
| `get_entity(global_id or name)` | 主体 | 跨公司的关联记录、持股、任职 | 全局图 |
| `list(filters)` | 行业/板块/标签/是否有地产… | 公司清单 + 关键指标 | 事实层 SQL |
| `similar(code or text, k)` | 公司或一段话 | 相似公司（向量） | 向量 |

### 4.2 hybrid 检索流程（search 内部）
```
1. filters → WHERE 子句缩小 company 集合（ticker/行业/日期/kind）
2. 若 query 是短词 → FTS(jieba 分词) top-N
3. 若 query 是语义句 → 向量 top-N（仅在上一步子集内）
4. 两路结果按 RRF（Reciprocal Rank Fusion）融合
5. 返回 chunk + company_code + 来源 + 命中片段
```

### 4.3 部署形态
- **单容器（现行）**：`Dockerfile` 两段式——从 TEI 官方镜像 COPY 静态 `text-embeddings-router`（含 CUDA），
  基础层用 `python:3.12-slim`（duckdb 2.x 存储版本要求 Python≥3.11）；`entrypoint.sh` 并行拉起
  embed(:8080) / rerank(:8081) / research-mcp(:8790) / web_ui(:8800)，任一退出整容器重启。编排见 `docker-compose.yml`。
- **浏览页**：`web_ui.py`（Starlette，:8800）提供检索/公司档案/主体反查的只读 HTML 界面，复用同一套检索函数与事实层。
- research-mcp 也可单独跑（`python research_mcp.py`，streamable-http /mcp），指向任意 TEI 兼容服务。
- MCP 客户端接入示例（以 dsh 为例）：
  ```yaml
  - id: mcp-research
    name: '@deepseek-ai/dsh-mcp-client'
    config:
      serverName: research
      url: http://<your-host>:<port>/mcp
  ```
- 其他 MCP 客户端同理加工具。

---

## 4.4 服务层 v2：写路径与工具聚合（待评审）

### 4.4.1 动机：为什么从只读升级

v1 服务层只读，写入靠宿主手工 etl。规模化（640 只清单、多会话并行、多通道数据源）暴露出三类成本：

1. **脚本蔓延**：每个会话各写各的 `_make_*.py` 组装脚本、skill 自带 validate/build_report 重复实现；
2. **密钥分裂**：快查/企查查/NAS 凭证在 agent 侧各自为政，有的环境有、有的环境没有，口令落盘的诱惑始终存在；
3. **入库舞蹈**：宿主 etl → 库文件被两个进程碰 → 锁冲突、单文件 bind 容器看不到 WAL、stop/checkpoint/start 流程。

v2 目标：**服务器成为 agent 侧的工具聚合枢纽**——校验/入库/渲染/数据源代理全部收敛进服务层，skill 只留方法论。

### 4.4.2 新增工具（v1 只读 5 工具保留不动）

| 工具 | 方向 | 输入 → 输出 | 说明 |
|---|---|---|---|
| `submit_dossier` | 写 | dossier_json → 校验报告 + 入库结果 | 服务端跑 validate_dossier 全套（复用 skill 校验逻辑），通过才入库；DuckDB 单写者在服务进程内串行，宿主不再触碰库文件 |
| `render_report` | 写 | dossier_json → report.html | 服务端模板渲染（build_report.py 逻辑内嵌），报告挂 :8800 静态路由，agent 不再跑渲染脚本 |
| `market_query` | 读代理 | symbol/table/区间 → JSON 序列 | 服务端挂 MARKET_DB（本地行情库或 NAS 冷库），agent 零 SSH |
| `search_web` | 读代理 | query/n → 结果列表 | 可配置搜索引擎聚合（CCTV API 等），key 服务端持有 |
| `enterprise_query` | 读代理 | 维度 + 企业 → JSON | 快查/企查查代理：key 只存服务器 .env，agent 侧永不接触商业密钥 |

### 4.4.3 设计约束

- **写权分级**：`MCP_AUTH_TOKENS` 拆读写两类 token；公开部署只放开读 token；写 token 仅本机/内网使用。
- **幂等**：submit_dossier 内部走 etl 的 INSERT OR REPLACE + text_sha 增量，重复提交无害；失败入 ingest_log 并返回可读错误（HTTP 4xx）。
- **单写者收敛**：服务进程持有库写锁，彻底淘汰「宿主 stop 容器 → 手工 checkpoint → start」流程；v1 §4.3 的 WAL 不可见问题随单写者消失。
- **离线重建保留**：`scripts/build_db.py` 保留为离线批量重建工具（换 embedding 模型/全量回填用），与在线写路径隔离。

---

## 4.5 配置系统：单配置收敛 + /setup 页面（待评审）

### 4.5.1 现状问题

配置散四处：容器 `.env`、用户级 `~/.dossier-lake.local.json`、环境变量、`MCP_AUTH_TOKENS`。同键多处配（如 MARKET_DB）、密钥跨环境分裂。

### 4.5.2 收敛目标

- **单一 schema 化配置**：键全表以 `skills/*/references/config-registry.md` 为源（键名/默认/机密标记/缺失降级已是现成 schema，新增键只改表）。
- **解析优先级不变**：环境变量 > 配置文件 > 默认值（ds_config.py 既有实现，只把多源读取收敛到一处）。
- **载体待拍板**：`dossier-lake.yaml`（结构化、可注释） vs 维持 `.env` + 页面生成器（改动最小）。

### 4.5.3 `/setup` 配置页（web_ui 新增，:8800）

- 表单从 config-registry 生成，分组：服务运行（TEI/端口/token）/ 数据源（MARKET_DB/NAS/快查/企查查/搜索引擎）/ LLM。
- 机密字段掩码显示、写回只进服务器 `.env`（口令不落盘纪律的规模化形态）。
- 保存 → 校验 → 重启容器 → 调 /config 体检页绿 = 开箱即用完成。
- **从零部署路径**（增强 `make bootstrap`）：`git clone → cp 示例配置 → 浏览器打开 /setup 填一张表 → 保存 → 绿`。

### 4.5.4 与工具聚合的耦合

引擎（§4.4）没落地时 /setup 只能配服务运行项；聚合工具每新增一族，config-registry 加一行键、页面自动多一组表单——驾驶舱与引擎同步演进。

---

## 5. 生产层：批量 runner

### 5.1 分层采集（控 token 的核心）
```
for code in universe:              # 几百只 A 股
    if done(code): continue        # 幂等：documents 已存在且 as_of 够新 → 跳过
    # A. 结构化（近零 token）
    facts = tushare_fetch(code)    # 财务/股东/高管/分红/主营构成
    upsert facts
    # B. LLM 调查（token 大头，仅叙事层）
    dossier = run_skill(code, facts_hint=facts)   # company-background-investigation
    validate_dossier(dossier)      # 复用 skill 自带校验
    write dossier.json + report.html + evidence/
    # C. 入库 + 索引
    etl_to_duckdb(dossier)
    embed_changed_chunks()
```

### 5.2 幂等与断点
- 以 `company_code` 为键；`documents.as_of` 判断是否需重跑（财报季后重跑）。
- ETL 用 `INSERT OR REPLACE`；向量按 `text_sha` 增量。
- 失败入 `ingest_log`（code, stage, error, ts），可单独重试。

### 5.3 成本预估（按雅戈尔实测）
- 单司 LLM ≈ 3–5 万 token（深调）；结构化 ≈ 0。
- 500 只纯 LLM ≈ 1.5–2.5 亿 token；**分层后**（结构化铺底、LLM 只做叙事）目标压到 **2000–5000 万**。
- 双轨建议：**全量结构化建档（几百只，近零 token）+ 重点股 LLM 深调**。

### 5.4 写入路径演进（v1 → v2）

- **v1（现状）**：宿主手工跑 `scripts/build_db.py` / `etl.py` → 库文件被宿主与容器两个进程碰 → 锁冲突 + 单文件 bind 容器看不到 WAL → 需 stop/checkpoint/start。
- **v2（目标）**：写入唯一入口 `submit_dossier`（服务进程内串行单写者）；宿主管线退役；`build_db.py` 保留为离线批量重建工具（换模型/全量回填，与在线写隔离）。
- **迁移期**：两条路径并存时以 `documents.ingest_log` 互不干扰；v2 上线后新档案一律走 submit_dossier。

---

## 6. 实体消歧（跨公司图谱的关键）

跨几百家公司时，同一个人/机构会在不同 dossier 里以不同 ID 出现（李如成 / 李如成(600177) / person-li-rucheng）。归一化策略：

1. **优先用强标识**：统一社会信用代码（公司）、身份证不可得时用"姓名+关联公司"。
2. **名称归一**：去后缀（有限公司/股份有限公司）、去括号注释、简繁统一。
3. **规则 + 人工确认**：同 type + 同归一化名 → 候选合并；高 importance 的（实控人/大股东）人工抽检。
4. `entity_links.confidence` 记录合并置信度，低置信保留 candidate 状态，不强行合并。

> 这一步决定"李如成控制的公司"能不能查全，是全局图的价值所在。

---

## 7. 技术选型与对比（按你"不确定就双轨对比"的偏好）

| 维度 | 方案 A：DuckDB 单文件 | 方案 B：SQLite+FTS5 | 方案 C：Postgres+pgvector |
|---|---|---|---|
| 部署 | 单文件，挂卷 | 单文件 | 服务进程 |
| 结构化聚合 | ★★★ 列存 | ★★ | ★★★ |
| 全文 | FTS 扩展（需预分词） | ★★★ FTS5 | ★★ |
| 向量 | VSS/HNSW 扩展 | 需 sqlite-vss | ★★★ pgvector |
| 并发写 | 单写者 | 单写者 | ★★★ |
| 迁移成本 | 低 | 低 | 高（但可后置） |
| 适用 | **现在（<5000 司）** | 全文优先场景 | 专用服务器/多用户后 |

**裁决建议**：先在 10 只样本上同时建 **A(DuckDB-VSS)** 与 **B(sqlite-vss 或 LanceDB)**，用 `recall@10 / p50 延迟 / 运维复杂度` 三指标对比，再定量产方案。不现在拍板。

---

## 8. 目录布局（NAS 与本地一致）

```
/path/to/dossier-lake/          # NAS 卷（挂给 dsh + research-mcp）
  db/research.duckdb                    # 事实层 + FTS + 向量（单文件）
  companies/<code>/dossier.json
  companies/<code>/report.html
  companies/<code>/evidence/*.txt|*.md
  manifest.json                         # 每司一行索引（人可读 + 未来检索源）
  logs/ingest_log.jsonl
  settings/dossier-lake.yaml            # v2 单配置（/setup 生成；密钥仅进 .env）
```

- MCP 客户端通过挂载 `/workspace` 读取 `companies/`。
- research-mcp 读 `db/research.duckdb`（只读连接）；v2 写路径由服务进程独占写连接（§4.4）。
- web_ui：:8800 新增 `/setup` 配置页（v2，读 config-registry 生成表单、写配置/`.env`）。

---

## 9. 第 0 号样本：雅戈尔 600177

现有产出即可作为首个样本验证 schema：
- `dossier.json`（13 实体 / 16 关系 / 17 来源 / 6 判断 / 5 问题 / 9 时间线 / 6 主张 / 16 证据）
- `report.html`（151KB 自包含）
- `evidence/`（16 份带 sha256 快照）

验证清单：ETL 能否无损拆表 → FTS 能否搜到"中信证券口径纠错" → 向量能否召回"利润靠投资收益的公司" → MCP `get_company('600177')` 能否返回完整摘要。

---

## 10. 分阶段落地（每阶段可独立验收）

| 阶段 | 交付 | 验收 |
|---|---|---|
| P0 | 本文档 + schema 冻结 | 评审通过 |
| P1 | ETL：dossier.json → DuckDB（表 + FTS） | 雅戈尔入库，SQL 可查 |
| P2 | 向量：分块 + bge-m3 + VSS | 语义搜"利润靠投资"命中雅戈尔 |
| P3 | research-mcp 5 工具 | dsh 能调 search/get_company |
| P4 | 批量 runner（10 只 → 几百只） | 断点续跑、幂等、成本达标 |
| P5 | 全局图消歧 | "李如成控制的公司"查全 |
| P6 | 写路径：submit_dossier 服务端入库 | 并行会话 12 家档案远程提交 → MCP 立即可查（宿主 etl 退役） |
| P7 | 工具聚合：render/market/search/enterprise 四代理 | skill 的 scripts/ 退役，SKILL.md 只留方法论 |
| P8 | 配置系统：单配置 + /setup 页 | 全新 clone → 填一张表 → /config 绿 = 开箱即用 |

---

## 10.5 本机实测结论（2026-12-03，py3 + duckdb 2.0.0）

- `INSTALL/LOAD fts` ✅、`INSTALL/LOAD vss` ✅、`SET hnsw_enable_experimental_persistence=true` ✅ 均可用。
- **FTS 中文必须预分词**：对原始中文 `match_bm25('投资')` 返回空；建 `seg` 列（jieba 空格分词）后正常命中 `600177`。→ ETL 必须落 `seg` 列。**查询侧也必须 jieba 分词**（"利润靠投资"不分词=0 命中，"利润 靠 投资"=14 命中）。
- **HNSW 索引必须命名**：`CREATE INDEX <name> ON chunks USING HNSW (embedding) WITH (metric='cosine')`；不命名报 `NotImplemented`。
- **DuckDB 只读连接可跑 FTS**（read_only 下 match_bm25 正常）。
- **纯 FTS 排序 summary 霸榜**：长摘要覆盖词多、bm25 天然占优，导致不同 query 的 top1 都是 summary。→ 印证 hybrid+reranker 的必要性；短期可给 summary 降权，正解是 reranker 重排。
- 最小闭环（建表→FTS→HNSW→查询）已跑通，方案 A（DuckDB 单文件）本机可行。

## 10.6 已落地代码（P1–P3 完成）

| 文件 | 阶段 | 状态 |
|---|---|---|
| `chunk_builder.py` | P2 分块 | ✅ 33 块/司，jieba 预分词，text_sha 增量 |
| `embed_client.py` | P2 推理 | ✅ TEI HTTP 封装，失败即抛错（不写零向量） |
| `etl.py` | P1 事实层 | ✅ 13 表 + FTS + HNSW，幂等（reused 复用） |
| `research_mcp.py` | P3 服务 | ✅ 5 工具全通，streamable-http /mcp |
| `Dockerfile`+`entrypoint.sh` | 部署 | ✅ 单容器（TEI embed+rerank + MCP + 浏览页 四进程） |
| `web_ui.py` | 服务 | ✅ 只读浏览页 :8800（检索/公司/主体） |
| `research.duckdb` | 事实层 | ✅ 雅戈尔第 0 号样本已入库 |


## 10.7 网络关系检索修复（2026-12-03）

问题：横向/纵向网络关系（relationships）原先未 chunk 化，只间接散落在 entity_summary/section 文本中，网络类查询（"格力持股比例""谁控制公司"）召回差。

修复：
1. **新增 2 类 chunk**：`relationship`（每条关系一句自然语言，含两端名称+label+比例+状态）与 `holding_profile`（被投上市公司：持股+绩效+股息）。chunk 总数 40→68。
2. **FTS 排序 bug**：`match_bm25` 分数**越高越相关**，但原查询未 ORDER BY，`LIMIT` 取到任意行。改为 `ORDER BY match_bm25(...) DESC`，并把查询侧 jieba 分词。修复后"格力电器持股比例"top1=关系块、"中信股份 vs 中信证券"top2/3=两条区分关系。
3. 新增回归测试 `test_relationships_and_holdings_chunked` / `test_fts_ranking_relevance_desc` 锁定。

验证：关系块同时可被 FTS（bm25 DESC）与向量（VSS cosine）召回；纯向量与纯 FTS 均能命中关系块，hybrid 进一步稳定。

## 11. 待你拍板的点

1. **结构化源**：财务/股东/高管走 Tushare 还是 akshare？（决定 ETL 代码量）
2. **首期规模**：先 10 只试点还是直接铺 50–100 只？
3. **embedding 模型**：本地 bge-m3（零成本、需 GPU/CPU 跑）还是 API？
4. **向量后端**：P2 阶段先 DuckDB-VSS 单轨，还是按 §7 双轨对比？
5. **服务器**：那台 v4（124.230.24.206）最终承载 DB 还是只承载 research-mcp？（决定 §4.3 部署）

---

## 12. v2 待你拍板的点

6. **写路径权限模型**：`MCP_AUTH_TOKENS` 是否单 token 双接口起步（先不拆读/写，运维简单），等 P6 稳定再分级？
7. **配置载体**：`dossier-lake.yaml`（结构化、可注释）vs 维持 `.env` + `/setup` 页面生成器（改动最小）？决定 4.5.2 的写回逻辑与机密存储形态。
8. **搜索引擎代理首期接哪个**：CCTV API（本地已有 key）还是通用 WebSearch 网关？（决定 search_web 的 provider 抽象第一实现）
9. **企业查询代理的 key 归口**：快查/企查查 key 迁移到服务器 `.env` 的节奏——随 P7 一起搬，还是先在本机 ds_config 里统一收口？
10. **P6 验收样本**：并行会话 12 家（B 族 3 家已过校验、A 族 9 家需先修为过校验）是否作为 `submit_dossier` 的验收用例？
