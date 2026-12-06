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
| `CCTV_KEY` | CCTV 搜索网关（prism-search，api.cctv.mba/mcp，Bearer 鉴权） | 空 | 是 | 用其它检索通道（见 §4） |
| `CCTV_MCP_URL` | 同上网关的 MCP 端点 | `https://api.cctv.mba/mcp` | 否 | 同上 |
| `KUAICHA_API_KEY` | 同花顺·快查 MCP 密钥 | MCP 客户端自行读取 | 是 | 快查工具不可用 → 用企查查 QCC MCP 或网页检索替代 |
| `AQC_API_KEY` | 爱企查企业数据 MCP 密钥（Bearer，`aqc` 工具） | 空 | 是 | aqc 工具返回未配置 → 用风鸟/快查/企查查替代 |
| `FN_API_KEY` | 风鸟 Riskbird 企业查询密钥（REST URL 参数 `apikey`，`fengniao` 工具 / `skills/fengniao-search`） | 空 | 是 | fengniao 工具返回未配置 → 用爱企查 aqc/快查替代 |
| `FN_API_BASE_URL` | 风鸟接口地址覆盖（仅内部联调） | `https://m.riskbird.com/prod-qbb-api` | 否 | 用官方生产地址 |

> **下方服务端/容器键**（`TEI_*`/`MCP_*`/`PIP_INDEX_URL`/`HF_ENDPOINT`/`WEB_SESSION_HOURS`/`DOSSIER_IMAGE`）与完整键总表统一在
> `config/schema.json`（机器可读，`/setup` 页与 ds_config.py 共用，DESIGN §4.5）。下表为容器侧摘要：

| 键 / 环境变量 | 用途 | 默认 | 机密 | 缺失时 |
|---|---|---|---|---|
| `TEI_IMAGE` | TEI 官方基础镜像 tag（GPU compute cap 或 cpu） | `…:89-1.8` | 否 | 无 GPU 用 cpu-1.8 |
| `TEI_MODEL_DIR` / `TEI_RERANK_MODEL_DIR` | embedding / rerank 模型本地目录 | `./models/bge-m3-local` / `./models/bge-reranker-local` | 否 | 缺模型容器无法出向量，检索退 FTS |
| `TEI_RERANK_ENABLED` | rerank 进程开关（0 省 ~2.6G 内存+1.5G 显存） | `1` | 否 | 0 时退化 RRF 排序（MRR 0.943） |
| `TEI_EMBED_ARGS` / `TEI_RERANK_ARGS` | TEI 进程参数 | 空 | 否 | 默认参数 |
| `MCP_AUTH_TOKENS` | MCP 鉴权 Bearer token（`'name:token'` 或裸 token，逗号分隔） | 空 | 是 | 留空不鉴权（仅限内网） |
| `MCP_ENABLE_WRITE` | 写路径开关：=1 注册 `submit_dossier` 写工具 | `0` | 否 | 0 时写工具可见但调用返回 disabled |
| `MCP_PUBLIC_URL` | 启用鉴权时的对外完整 MCP 地址（令牌绑定 resource） | `http://127.0.0.1:8790/mcp` | 否 | 内网默认 |
| `WEB_SESSION_HOURS` | 浏览页登录会话有效期（小时） | `168` | 否 | 默认 7 天 |
| `PIP_INDEX_URL` | 构建时 pip 镜像（国内可填清华源） | 空 | 否 | 官方 pypi.org |
| `HF_ENDPOINT` | 在线拉模型的 HuggingFace 镜像 | `https://hf-mirror.com` | 否 | 用本地模型目录时不需要 |
| `RESEARCH_DB_FILE` | 事实层库文件（容器挂到 `/app/db/research.duckdb`） | `./research.duckdb` | 否 | 不存在容器启动即报错 |
| `DOSSIER_IMAGE` | 构建产物镜像名 | `dossier-lake:local` | 否 | -- |
| `DOSSIER_LAKE_CONFIG` | 用户配置文件路径覆盖 | `~/.dossier-lake.local.json` | 否 | 默认路径即可 |
| `TDX_BRIDGE_URL` | 通达信 tdx bridge HTTP 地址（容器内 host.docker.internal:18765） | `http://host.docker.internal:18765` | 否 | tdx_query 不可达，用 MARKET_DB |
| `GUPIAO_BASE_URL` / `GUPIAO_USER` | NAS gupiao-core 行情 API 基址/账号 | 空 / `admin` | 否 | gupiao_query 未配置 |
| `GUPIAO_PASS` | gupiao-core 登录密码 | 空 | 是 | 同上 |
| `AUTH_ENV_FILE` / `AUTH_PUBLIC_URL` | 配置面写 .env 路径 / OAuth 回调对外地址 | `/app/.env` / `http://127.0.0.1:8801` | 否 | 网页授权连接不可用 |
| `CONTEXT7_URL` / `DEEPWIKI_URL` | 公网 MCP 端点覆盖（默认官方） | `https://mcp.context7.com/mcp` / `https://mcp.deepwiki.com/mcp` | 否 | 用官方默认 |

## 2. 同花顺·快查（工商/股东数据通道）

- 数据是什么：同花顺 iFinD 商业库的 MCP 封装（企业基座 / 股东穿透 / 对外投资 / 控股关系）。
- **密钥从哪找**：iFinD 终端 → 工具 → 常用工具 → 数据 MCP → 开通试用 → 仅密钥；或官网 https://open.kuaicha365.com/skills/ 。
- 密钥写哪（三选一，MCP 服务端读取）：环境变量 `KUAICHA_API_KEY`；MCP server 目录 `config.json`（`{"api_key": "..."}`）；`~/.kuaicha/config`。
- 工具怎么调：`discover("企业基本信息")` → `call(tool_id, {orgid|creditcode|corp_name})`；**单企业必须先模糊搜索归一主体**，禁止拿简称直查详情。
- 常用 tool_id（见 `ds_config.KUAICHA_TOOLS`）：`basic_get_enterprise_associate`、`basic_get_penetrate_holder_info`、`basic_get_invest_abroad`、`basic_get_share_holder_newest`、`basic_get_relation`。

## 3. 企查查 / 快查 / TDX / moomoo（工商与行情 MCP）

- **企查查 QCC MCP**：在宿主的 MCP 设置里添加 qcc server 并完成 OAuth 授权（无本地密钥、无环境变量）；
  searchKey 必须是**完整登记名**或 **18 位统一社会信用代码**，简称先做实体检索再查。
- **同花顺·快查 MCP**：密钥见 §2（KUAICHA_API_KEY）。
- **tdx-tq / moomoo**：行情接口，配置在宿主 MCP 客户端（tdx-tq 连本地通达信终端；moomoo 需其 OpenAPI 账号），不在本技能；不可用时行情改用 `MARKET_DB` 离线数据。

## 3.5 已接入 MCP 连接器总览（两调查 skill 共用，按用途登记）

> 本节是**连接器登记表**（schema 层）：记录「可用哪些、各自职责、入口怎么找、缺失降级到哪」。
> 本地已授权的实例值（token/端点/OAuth）不入仓库——复用本地宿主配置即可；从 0 部署时按此表逐项配置。

### 调查数据源（工商 / 股权 / 股债 / 关联）

| 连接器 | 职责 · 两 skill 用途 | 入口 · 授权形态 | 缺失时降级 |
|---|---|---|---|
| 企查查 QCC | 登记/实控人/受益所有人/风险司法/交叉核验（双库比对主源） | 宿主 MCP OAuth（无本地密钥） | 工商细节退回快查或公开页面 |
| 同花顺·快查 | 工商基座/股东穿透/对外投资/控股关系，主结构性数据 | 宿主 MCP + `KUAICHA_API_KEY` | 用企查查 QCC 或网页替代 |
| 风鸟 Fengniao | 工商/股东/董监高/对外投资/变更/风险司法（被执行人/失信/限高/经营异常/严重违法/行政处罚） | 服务端 REST + `FN_API_KEY`（`fengniao` 工具；宿主侧可装 `skills/fengniao-search` 走 Node） | 用爱企查 aqc/快查替代 |
| 88查 sidecar | 企业检索/企业卡片/AI 概览（补充源，非法定披露） | compose 服务 `cha88`（无头 Chrome，微信扫码登录） | 用风鸟/爱企查替代 |
| 通达信 tdx-tq | A 股实时快照/板块成分/选股，资本网络下探起点 | 宿主 MCP 连本机通达信终端 | 用 `MARKET_DB` 离线行情 |

### 行情与港美股

| 连接器 | 职责 · 两 skill 用途 | 入口 · 授权形态 | 缺失时降级 |
|---|---|---|---|
| moomoo（富途） | 港股/美股股东、机构持仓、实时 K 线、财报 | 宿主 MCP + moomoo OpenAPI 账号 | 港美股股东回退公开检索 |
| 本地行情库 `MARKET_DB` | 十大股东/财务/绩效结构化核验（离线旁证） | 本地擦盘文件（ds_config 登记路径） | 跳过行情富化，标注「无行情」 |

### 搜索 / 网页 / 文档

| 连接器 | 职责 · 两 skill 用途 | 入口 · 授权形态 | 缺失时降级 |
|---|---|---|---|
| CCTV prism-search | 实时搜索 + 回原文（`search`/`read_page`/`deep_search`） | MCP 网关 `Bearer <CCTV_KEY>`（见 §4） | 走其它搜索通道 |
| firecrawl | 深爬/批量抓取/crawl/map 站点结构 | 宿主 MCP（Firecrawl 账号或免费档） | 单页回退浏览器直读 |
| 宿主浏览器/内置浏览 | 打开报告验收、登录态页面、图片核对 | 宿主能力 | 纯文件交付，标注未过浏览器验收 |

### 办公 / 建模（可选，用于交付物加工）

| 连接器 | 职责 · 用途 | 入口 · 授权形态 | 缺失时降级 |
|---|---|---|---|
| office-docx/excel/slides | 把调查产出转 Word/Excel/PPT 交付 | 宿主 MCP | 交付纯 HTML/JSON |
| qoder-qmind | 调查结论沉淀为可检索知识库 | 宿主 MCP + 知识库授权 | 直接入 dossier 库，不额外沉淀 |
| site（Qoder Sites） | 把公开版报告发布为站点 | 宿主 MCP + 站点权限 | 本地交付 HTML |

> 登记原则：**只登记两 skill 真正用的上、且已在宿主授权的连接器**；未授权/无关的不占位。
> 从 0 部署：按上表逐行配置，最小可用组合见 §6（无任何 MCP 也能跑，质量降级）。

## 3.6 dossier-lake 服务端聚合 MCP（**单入口 discover/call**）

agent 取数**优先走这一个 MCP 入口**（`http://<host>:8790/mcp`，Bearer = `MCP_AUTH_TOKENS` 冒号后 token），
服务端已把校验/入库/渲染/数据源全部收敛，skill 只留方法论：

- **核心工具（直连，常驻 tools/list）**：`search` / `multi_search` / `answer` / `get_company` / `get_entity` /
  `list_companies` / `similar`（数据湖检索）+ `submit_dossier`（校验→入库，需 `MCP_ENABLE_WRITE=1`）。
- **数据源工具（按需，省 token）**：先 `discover(query)` 按能力找 tool 名+参数签名，再 `call(tool, args_json)` 执行。

| 数据源 tool | 用途（一手源） | 调用示例 |
|---|---|---|
| `cninfo` | 巨潮：十大股东 / 北向(香港中央结算) / 股东户数 / 公告关键词检索 | `call("cninfo",'{"tool":"holders","args_json":"{\"code\":\"600519\"}"}')`；`tool` 取 `holders`/`northbound`/`announcements`(带 `keyword`)。**本地缓存**：orgId 映射一次性下载(6269档,30天)+holders/northbound 结果缓存24h（`refresh:true` 强刷），不每次爬巨潮（反爬/限速） |
| `sec_edgar` | 美股/中概：company / filings(20-F等) / facts(us-gaap 财报数值) | `call("sec_edgar",'{"tool":"facts","args_json":"{\"ticker\":\"BABA\",\"tag\":\"Revenues\"}"}')` |
| `aqc` | **爱企查企业数据 MCP**（一手商业源）：工商/股东/对外投资、风险司法(失信/执行/限高)、知产(商标/专利/ICP/软著)、经营、高管 | `call("aqc",'{"server":"company","tool":"aqc_search_companies","args_json":"{\"keyword\":\"贵州茅台\"}"}')`；`server` ∈ company/risk/ipr/operation/executives/common，`tool`:工具体名或 `__list__` 列该 server 全部工具 |
| `fengniao` | **风鸟 Riskbird 企业查询 REST**（`FN_API_KEY`）：模糊搜索→工商/股东/董监高/对外投资/变更/被执行/失信/限高/经营异常/严重违法/行政处罚 | `call("fengniao",'{"tool":"biz_fuzzy_search","args_json":"{\"key\":\"贵州茅台\"}"}')` 取 entid，再 `call("fengniao",'{"tool":"biz_executives","args_json":"{\"entid\":\"...\"}"}')`；维度 tool：`biz_basic_info/biz_shareholders/biz_executives/biz_investments/biz_changes/risk_executed/risk_dishonest/risk_limit_consumption/risk_abnormal_operation/risk_serious_illegal/risk_admin_penalty` |
| `88cha` | **88查 sidecar**（compose 服务 `cha88`，无头 Chrome）：企业检索 + 企业卡片 + AI 概览；登录（手机号验证码/微信扫码 `:8866/login`）解锁更多 | `call("88cha",'{"q":"贵州茅台"}')`；登录态存 `data/88cha-profile`，未登录也能查基础信息 |
| `fund` | 公募基金季报十大重仓（`search`→`holdings`） | `search{keyword}` 得 code/org_id → `holdings{code,org_id}` |
| `tdx_query` | 通达信实时快照/K线/板块/选股（后缀码 600519.SH） | `call("tdx_query",'{"tool":"snapshot","args_json":"{\"stock_code\":\"600519.SH\"}"}')` |
| `gupiao_query` | NAS 行情 API：历史K线/估值/北向/两融/行业 | `call("gupiao_query",'{"path":"engine/kline/SH600519","params_json":"{\"days\":60}"}')` |
| `market_query` | 本地行情库（日线/估值/股东持股，离线旁证） | — |
| `search_web` | CCTV 联网搜索（title/url/snippet） | — |
| `context7` / `deepwiki` | 库/框架文档 · GitHub 仓库 wiki（公网 MCP） | — |
| `render_report` | dossier JSON 渲染自包含 report.html | — |

**第二独立源原则（重要）**：快照类数据公告/年报不披露 → 交叉必须换**原始提供方**：
北向 = 巨潮「香港中央结算」/ 交易所股通（**CCASS 排除沪股通/深股通，不可用**）；股东明细 = 巨潮定期报告；
工商/风险 = 爱企查 MCP(`aqc`，一手商业源) vs 快查/企查查(宿主 MCP) 交叉；国家公示系统 gsxt 程序化反爬阻断。**akshare/东财/同花顺等二次封装不算独立源**。

**服务器边界**：数据湖 + 公网源（CCTV/context7/deepwiki/SEC/巨潮）服务器全通；`tdx_query`（本地通达信）、
`gupiao_query`（NAS 内网）在服务器需先打通跨网（内网穿透/同步）才可用。

## 4. 搜索通道（不固定，按宿主能力）

检索只做「发现来源」，结论必须回原文（交易所公告/年报 > 权威媒体 > 普通媒体）。常用通道：WebSearch、gsearch、alibabacloud-iqs-search、firecrawl、CCTV（`CCTV_KEY`，在 api.cctv.mba 控制台申请/购买后写入配置）。任何通道都要记录 URL + 访问日期。

### CCTV prism-search（已验证可用，本地已配 token）

- 形态：**MCP 网关**（非 REST），端点 `https://api.cctv.mba/mcp`，Authorization: `Bearer <CCTV_KEY>`。
- 工具：`search`（实时搜索，腾讯元宝 wsa，返回 title/url/snippet）、`read_page`（拉网页为 markdown）、`deep_search`（30-90s 多源综合答案）、`asr`（语音转文字）。
- key 命中时有 60/小时 滑动窗口（仅成功调用计数）；无 key 限 10/小时/IP。
- 实测：`search("贵州茅台 2025 三季报 营收")` 返回官方季报 PDF 全文链接。
- 走 MCP 客户端直连即可，与 firecrawl/gsearch 同为「已授权连接器」，无需服务端再包一层 REST 适配。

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
