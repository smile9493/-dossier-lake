# 实测坑与兼容性

## 实测坑（改代码前必读）

1. **FTS 中文必须 jieba 预分词**：入库 `seg` 列、查询侧都要分词，否则整句被当一词（0 命中）。
2. **HNSW 索引必须命名**：`CREATE INDEX chunks_hnsw ON chunks USING HNSW (embedding)`，不命名报 `NotImplemented`。
3. DuckDB 只读连接可跑 FTS（read_only 下 `match_bm25` 正常）。
4. **纯 FTS 排序 summary 霸榜**（长文本覆盖词多）→ 必须 hybrid + reranker 纠偏。
5. **embed 失败必须抛错**，绝不写零向量（`embed_client.py` 的契约）。
6. **bm25 相关性必须 `ORDER BY score DESC`**：不排序时 `LIMIT` 取到任意行。
7. **DuckDB 2.0 存储版本(69) duckdb 1.x 读不了**：凡是要读这个库的 Python 必须 ≥3.11（容器基础层为此用 `python:3.12-slim`）。
8. **入库会与只读 MCP 抢文件锁**：host 端跑 `etl.py` 前先 `docker compose stop`，入库后再 `up -d`。
9. **TEI 宿主内存**：tokenizer worker 按核数复制、CPU 模式权重驻内存、warmup 批越大峰值越高——三者的量级与对策见 [deployment.md](deployment.md#内存调优)。

## 适用范围与兼容性（开源说明）

本项目是**本地参考实现/最小可跑样例**，不是绑定某套私有基础设施的产品。换机器/换环境时按需替换适配器即可：

- **不需要 NAS**：事实层是单文件 DuckDB（`research.duckdb`），任意 Linux/Windows 目录即可；换 Postgres/SQLite 也可（见 [data-sources.md](data-sources.md)）。
- **不需要通达信**：`fetch_market.py` 可对接任意含日线/估值/股东表的数据库；无行情库时仅做「关系拓扑」也成立。
- **向量可选**：任何 TEI 兼容 `/embed`、`/rerank` 服务可替换；不部署则自动退化为纯 FTS。
- **LLM 可选**：`answer()` 走 OpenAI 兼容接口；不配则返回「带引用的抽取式证据」，绝不编造。
- **工商数据可选**：默认给的是「同花顺·快查 MCP」示例，也可换其它登记数据源或手工录入 dossier。
- **私有地址/路径**：写入 `~/.dossier-lake.local.json` 或环境变量（见 `scripts/ds_config.py`），**不入库**。

> 我们的实现只验证了「本地 + DuckDB + TEI + 一个工商 MCP」这一条最小链路；更多环境适配属于使用者按上述接口自行替换。
