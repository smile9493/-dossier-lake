# 配置表（Config Registry）

> 本技能包**不保存**任何私有路径、地址、端口或密钥。所有本机取值走统一配置：
> **解析优先级：环境变量 > 用户配置文件 `~/.dossier-lake.local.json`（可用 `DOSSIER_LAKE_CONFIG` 指向其他文件）> 默认值。**
> 查看生效配置：`py -3 <skill-dir>/scripts/ds_config.py`（只打印非机密键；机密用 `secret("KEY")` 单独取，不出屏）。
> 缺失处理：按「缺失时」列降级；仍阻塞调查时**向用户询问一次**，写入用户配置文件——不要写进技能目录、仓库或 dossier。

## 1. 键值总表

| 键 / 环境变量 | 用途 | 默认 | 机密 | 缺失时 |
|---|---|---|---|---|
| `DOSSIER_LAKE`（或 `PROJECT_ROOT`） | dossier-lake 仓库根（etl.py / research.duckdb 所在） | 技能根目录（通常不适用） | 否 | 跳过入库与检索验收，只交付 dossier.json + HTML |
| `RESEARCH_DB` | 事实层库文件 | `research.duckdb` | 否 | 同上 |
| `MARKET_DB` | 行情旁证库（daily_bars / valuation_daily / top10_holders / finance_*） | 空 | 否 | 跳过行情富化；`fetch_market.py` 自动降级 |
| `EMBED_BASE_URL` | TEI embedding 服务 | `http://127.0.0.1:8080` | 否 | 检索退化为纯 FTS（不影响建档） |
| `RERANK_BASE_URL` | TEI rerank 服务 | `http://127.0.0.1:8081` | 否 | 用 RRF 排序，不精排 |
| `LLM_BASE_URL` / `LLM_MODEL` | OpenAI 兼容回答服务 | 空 | 否 | answer() 降级为带引用的抽取式 |
| `LLM_API_KEY` | 上面的密钥 | 空 | 是 | 同上 |
| `SSH_HOST` / `SSH_USER` | remote_pull.ps1 远程主机 | 空 | 否 | 不用远程库，改用本地 `MARKET_DB` 或公开行情接口 |
| `SSH_CONTAINER` | 远程库所在容器名 | 空（脚本强制要求） | 否 | 不执行远程拉取 |
| `SSH_DB` | 远程库在容器内的绝对路径 | 空（脚本强制要求） | 否 | 不执行远程拉取 |
| `SSH_PASS` | 远程密码 | 空 | 是 | 不执行远程拉取 |
| `SSH_STATE_DIR` | 远端临时目录 | `/tmp` | 否 | 同上 |
| `CCTV_KEY` | CCTV 搜索 API（api.cctv.mba） | 空 | 是 | 用其它检索通道（见 §4） |
| `KUAICHA_API_KEY` | 同花顺·快查 MCP 密钥 | MCP 客户端自行读取 | 是 | 快查工具不可用 → 用企查查 QCC MCP 或网页检索替代 |

## 2. 同花顺·快查（工商/股东数据通道）

- 数据是什么：同花顺 iFinD 商业库的 MCP 封装（企业基座 / 股东穿透 / 对外投资 / 控股关系）。
- **密钥从哪找**：iFinD 终端 → 工具 → 常用工具 → 数据 MCP → 开通试用 → 仅密钥；或官网 https://open.kuaicha365.com/skills/ 。
- 密钥写哪（三选一，MCP 服务端读取）：环境变量 `KUAICHA_API_KEY`；MCP server 目录 `config.json`（`{"api_key": "..."}`）；`~/.kuaicha/config`。
- 工具怎么调：`discover("企业基本信息")` → `call(tool_id, {orgid|creditcode|corp_name})`；**单企业必须先模糊搜索归一主体**，禁止拿简称直查详情。
- 常用 tool_id（见 `ds_config.KUAICHA_TOOLS`）：`basic_get_enterprise_associate`、`basic_get_penetrate_holder_info`、`basic_get_invest_abroad`、`basic_get_share_holder_newest`、`basic_get_relation`。

## 3. 企查查 / TDX / moomoo（宿主 MCP，技能内无配置）

- **企查查 QCC MCP**：在宿主的 MCP 设置里添加 qcc server 并完成 OAuth 授权（无本地密钥、无环境变量）；
  searchKey 必须是**完整登记名**或 **18 位统一社会信用代码**，简称先做实体检索再查。
- **tdx-tq / moomoo**：行情接口，配置在宿主 MCP 客户端（tdx-tq 连本地通达信终端；moomoo 需其 OpenAPI 账号），不在本技能；不可用时行情改用 `MARKET_DB` 离线数据。

## 4. 搜索通道（不固定，按宿主能力）

检索只做「发现来源」，结论必须回原文（交易所公告/年报 > 权威媒体 > 普通媒体）。常用通道：WebSearch、gsearch、alibabacloud-iqs-search、firecrawl、CCTV（`CCTV_KEY`，在 api.cctv.mba 控制台申请/购买后写入配置）。任何通道都要记录 URL + 访问日期。

## 5. 用户配置文件写法

`~/.dossier-lake.local.json`（键名同上；机密也可放这里，权限自行控制）：

```json
{
  "MARKET_DB": "D:/data/market.duckdb",
  "SSH_HOST": "your-host",
  "SSH_USER": "your-user",
  "SSH_CONTAINER": "your-container",
  "SSH_DB": "/path/in/container/market.duckdb",
  "KUAICHA_API_KEY": "<从 iFinD 终端获取>"
}
```

> 不要把上面任何真实值写进技能目录、仓库或 dossier；技能分发时该文件不存在属正常。

## 6. 最小可用组合（按数据源逐级启用）

| 组合 | 能力 | 适用 |
|---|---|---|
| 无任何 MCP（仅网页检索 + 公告） | 基础调查，工商细节靠公开页面，质量下降 | 个人试用 |
| + 同花顺快查（`KUAICHA_API_KEY`） | 工商基座/股东穿透/对外投资，核心结构化数据 | **推荐最小组合** |
| + 企查查 QCC（OAuth） | 风险/司法/工商交叉核验，双库比对 | 尽调质量要求高 |
| + `MARKET_DB`（行情库） | 十大股东/财务/绩效结构化核验 | 资本网络调查 |
| + tdx-tq / moomoo | 实时行情、港美股股东 | 行情时效要求高 |

> 数据源不可用时按 SKILL.md 的「降级路径」继续，并在来源处标注实际使用通道。
