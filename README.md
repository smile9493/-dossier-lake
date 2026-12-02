# research-archive 运行手册

A股公司调查档案库：dossier.json → DuckDB（事实层 + FTS + 向量）→ MCP 检索服务。

## 文件

| 文件 | 作用 |
|---|---|
| `DESIGN.md` | 架构设计（数据模型/索引/服务/选型） |
| `chunk_builder.py` | dossier.json → 可检索块（含 jieba 预分词 + text_sha 增量） |
| `embed_client.py` | TEI(Rust) embedding/rerank 的 HTTP 封装（失败即抛错，不写零向量） |
| `etl.py` | dossier.json → research.duckdb（13 表 + FTS + 向量 + HNSW） |
| `research_mcp.py` | 只读 MCP 服务（search/get_company/get_entity/list_companies/similar） |
| `research.duckdb` | 事实层数据库（单文件） |

## 依赖

```bash
py -3 -m pip install duckdb jieba "mcp[cli]"
```

## 一、启动 embedding/rerank 服务（TEI，Rust）

需 NVIDIA Docker runtime。本机 RTX 4060 Ti 16G，Ada 架构用 `turing` tag。

```bash
# 前置：GPU 容器通路
docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi

# embed :8080
docker run -d --name tei-embed --gpus all -p 8080:80 -v %CD%/models:/data \
  -e HF_ENDPOINT=https://hf-mirror.com \
  ghcr.io/huggingface/text-embeddings-inference:turing-1.8 \
  --model-id BAAI/bge-m3 --pooling cls --max-batch-tokens 8192

# rerank :8081
docker run -d --name tei-rerank --gpus all -p 8081:80 -v %CD%/models:/data \
  -e HF_ENDPOINT=https://hf-mirror.com \
  ghcr.io/huggingface/text-embeddings-inference:turing-1.8 \
  --model-id BAAI/bge-reranker-v2-m3
```

验证：`py -3 embed_client.py`（应打印 health ok + dims 1024）。

## 二、入库（ETL）

```bash
# 带向量（TEI 已起）
py -3 etl.py --dossier path/to/dossier.json --code 600177.SH --db research.duckdb --report companies/600177.SH/report.html

# 不带向量（只建事实层+FTS，先跑通结构）
py -3 etl.py --dossier ... --code 600177.SH --db research.duckdb --no-embed
```

- 幂等：同 code 重跑会替换事实层、按 text_sha 增量 embed（复用旧向量）。
- 首次入库后自动建 FTS（chunks.seg / documents.summary_seg）与 HNSW（chunks_hnsw）。

## 三、启动检索服务

```bash
py -3 research_mcp.py --db research.duckdb --host 0.0.0.0 --port 8790
# 端点：http://<host>:8790/mcp  (streamable-http)
```

### dsh 接入（NAS cordis.patch.yml 加一段，仿现有 mcp-gupiao-core）

```yaml
- id: mcp-research
  name: '@deepseek-ai/dsh-mcp-client'
  config:
    serverName: research
    url: http://192.168.2.156:8790/mcp
```

## 四、已知结论与坑（实测）

1. **FTS 中文必须 jieba 预分词**：入库 `seg` 列、查询侧也要分词，否则整句被当一词（0 命中）。
2. **HNSW 索引必须命名**：`CREATE INDEX chunks_hnsw ON chunks USING HNSW ...`。
3. **DuckDB 只读连接可跑 FTS**（实测 OK）。
4. **纯 FTS 排序会 summary 霸榜**（长文本覆盖词多）→ 需 hybrid + reranker 纠偏，这正是设计 §3.3/§4.2 的理由。
5. **embed 失败必须抛错**，绝不写零向量（已修）。
6. Windows 改端口要 `netstat -ano | grep :8790` 找 PID 再 `taskkill //F //PID`。

## 五、验收记录（第 0 号样本 雅戈尔 600177.SH）

- ETL：13 表入库，chunks=33，幂等重跑 reused=33、无重复。
- FTS：'投资'/'中信证券'/'股东 控制' 均正确命中。
- MCP 5 工具：search / get_company / get_entity / list_companies / similar 全部通过；similar 在无向量时优雅降级。
