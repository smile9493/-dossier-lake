# 数据源适配器（开源通用版）

> 本项目是**本地参考实现**：内置适配器只是「一种可用组合」，不是硬依赖。
> 可用任意 SQL 数据库、任意 TEI 兼容向量服务、任意 OpenAI 兼容 LLM、任意行情来源。
> 私有取值（地址/路径/端口）请放 `.env` 或用户级配置 `~/.dossier-lake.local.json`（不入库）。

**本文件不保存实际取值。** 键名、默认值、缺失降级与密钥去向见 [config-registry.md](config-registry.md)（配置表，开工先读）。

## 1. 事实层数据库（必需，可替换）
默认 DuckDB 单文件 `research.duckdb`（`etl.py` 写入、`research_mcp.py` 只读）。
- 只要满足 `etl.py` 的表结构（documents/entities/relationships/sources/findings/questions/chunks…），
  换成 Postgres/MySQL/SQLite 也可，只需实现等价的读写适配。
- 可选「行情旁证库」：任意含日线/估值/股东表的库，用 `scripts/fetch_market.py --db <path>` 读取；
  表可缺（脚本自动降级）。**该库只用于取事实，不做投资判断。**

## 2. 向量与精排（可选，可替换）
- 默认 [TEI](https://github.com/huggingface/text-embeddings-inference) 兼容 HTTP：
  `EMBED_BASE_URL`（默认 `http://127.0.0.1:8080`）、`RERANK_BASE_URL`（默认 `http://127.0.0.1:8081`）。
- 任意提供 `/embed`、`/rerank` 的服务均可替换；不部署也不影响 FTS 检索（自动退化为纯全文）。

## 3. LLM（可选）
- `answer()` 走 **OpenAI 兼容** 接口：`LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL`。
- 任何 OpenAI 兼容服务（自建 vLLM/Ollama/LiteLLM/云厂商）都可；未配置时自动降级为「带引用的抽取式答案」。

## 4. 工商/股东数据（可选适配器）
- 示例用「同花顺·快查」MCP：`basic_get_enterprise_associate / penetrate_holder_info /
  invest_abroad / share_holder_newest / relation`（先归一主体再查，防同名）。
- 快查密钥从哪找、写到哪（iFinD 终端 / `KUAICHA_API_KEY` / `~/.kuaicha/config`）：见 [config-registry.md](config-registry.md) §2。
- 无此服务时，可改用你所在地的登记库、或手工录入 dossier 的 `entities/relationships`。

## 5. 行情/终端（可选，非必需）
- 示例含两类适配器：①本地/DuckDB 行情库（`fetch_market.py`）；②参考拉取脚本 `remote_pull.ps1`（SSH+容器导出）。
- **Linux 服务器**用户：无需通达信/Windows，直接用数据库或公开行情 API 替换即可。
- 远程拉取仅是「SSH + 导出 JSON + SCP」的一种参考；换 scp/rsync/对象存储/直连数据库都行。

## 6. 环境变量一览（值不入库，完整定义见配置表）
`DOSSIER_LAKE` `RESEARCH_DB` `MARKET_DB` `EMBED_BASE_URL` `RERANK_BASE_URL`
`LLM_BASE_URL` `LLM_API_KEY` `LLM_MODEL`
`SSH_HOST` `SSH_USER` `SSH_PASS` `SSH_CONTAINER` `SSH_DB` `SSH_STATE_DIR`
`CCTV_KEY` `KUAICHA_API_KEY` `AQC_API_KEY` `FN_API_KEY` `FN_API_BASE_URL`

## 7. 本地私有覆盖
把私有取值写进 `~/.dossier-lake.local.json`（不在仓库内），键名同环境变量（`DOSSIER_LAKE_CONFIG` 可改路径）；
`scripts/ds_config.py` 会读取它，无需改代码、也不会把地址提交到 git。逐键说明见 [config-registry.md](config-registry.md)。
