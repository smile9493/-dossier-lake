# dossier-lake

A股公司调查**档案湖**：调查技能产出的 `dossier.json` → DuckDB 事实库（全文 + 向量索引）→ MCP 检索 + Web 浏览。

- **结构化优先，LLM 补叙事**：关系/指标走事实层，向量是派生索引，随时可重建
- **hybrid 检索**：metadata 过滤 → FTS ∪ 向量 → RRF → reranker 精排（评测 recall@5 = 1.0）
- **单容器部署**：TEI embed + rerank + MCP + 浏览页，GPU/CPU 自动适配
- **开箱即跑**：22 家示例档案随仓库分发；商业数据源可留空，网页检索也能做调查
- **MCP + 浏览页同源鉴权**：一个 token 两处用

## 快速开始

```bash
git clone <repo-url> && cd dossier-lake
py -3 -m pip install -r requirements.txt    # 服务器可改用 scripts/bootstrap.py --docker，零宿主依赖
py -3 scripts/bootstrap.py --download-models # 缺模型自动下载（约 4.6GB），也可手动准备
```

完成后打开：

| 入口 | 地址 |
|---|---|
| 浏览页 | http://localhost:8800 （配置自检在 `/config`） |
| MCP | http://localhost:8790/mcp |

- GPU 自动检测：有 GPU 用 CUDA 镜像 + float16，无 GPU 用 CPU 镜像 + float32
- 常用参数：`--rebuild` 强制重建库 / `--no-embed` 纯 FTS / `--no-up` 只建库
- 模型与数据源都不阻塞首跑：模型可手动下载，商业数据源（快查/企查查）**留空即可**

## 日常使用

| 命令 | 作用 |
|---|---|
| `make up` / `make up-cpu` | 日常启动（GPU / 无 GPU） |
| `make bootstrap` | 一键首跑 |
| `make test` | 单元测试 |
| `make server-push` | 挖完数据推送到部署服务器并重建容器 |
| `make verify MCP_URL=... MCP_TOKEN=...` | MCP 部署验收（鉴权 + 检索） |

调查新公司：安装 `skills/` 两个调查技能（见 [skills/README.md](skills/README.md)），产出 `companies/<code>/dossier.json` 后 `make server-push` 即上线。

## 配置

复制 `.env.example` 为 `.env`，最常用：

| 键 | 说明 |
|---|---|
| `TEI_IMAGE` | TEI 镜像（bootstrap 会按显卡自动写入，一般不用改） |
| `MCP_AUTH_TOKENS` | 访问令牌（MCP Bearer + 浏览页登录共用），对外部署必设 |
| `TEI_RERANK_ENABLED` | 内存紧张设 0，检索退化为 RRF（recall 不变） |
| `MARKET_DB` | 行情旁证库路径，可指向自己的库，留空可跑 |

完整键表与降级行为见技能配置表 [skills/capital-network-investigation/references/config-registry.md](skills/capital-network-investigation/references/config-registry.md)。

## 补充数据源：88查（自用账号）

`scripts/88cha/` 提供两种形态（都基于 puppeteer-core 拦截 mtop JSON，不逆向签名；未登录也能查基础信息）：

**容器 sidecar（推荐，已进 `docker compose`）**：`make up` 会一并起 `cha88` 服务（node + chromium，微信扫码登录，profile 存 `data/88cha-profile`；仅绑 127.0.0.1，无鉴权不暴露局域网）

```bash
# 打开登录页：手机号+短信验证码，或微信扫码（实时预览/自动检测/换码）
open http://127.0.0.1:8866/login
# 查询（Windows 控制台请用 UTF-8 文件体，避免中文被按 GBK 发送）
echo '{"q":"贵州茅台"}' > req.json && curl -X POST 127.0.0.1:8866/query -H 'Content-Type: application/json' --data-binary @req.json
# MCP：discover("88查") → call("88cha", '{"q":"贵州茅台"}')
```

**宿主机 CLI（调试用）**：

```bash
cd scripts/88cha && npm install          # 仅首次
node 88cha.mjs --login                  # 有头窗口微信扫码，登录态存 ~/.dossier-lake/88cha-profile
node 88cha.mjs "贵州茅台"                # 无头查询 → JSON（企业卡片×N + AI 概览）
node 88cha.mjs --status                 # 检查登录态
```

- 边界：单账号低频自用；触发滑块/验证码时明确报错（CLI 退出码 2），用 `--headed` 人工处理后重试；不绕过验证

## 文档

- [docs/deployment.md](docs/deployment.md) — 部署细节：TEI 镜像选型、内存调优、ETL、检索评测、MCP 鉴权与反代、数据同步
- [docs/notes.md](docs/notes.md) — 实测坑与兼容性说明（不需要 NAS/通达信，LLM 可选）
- [DESIGN.md](DESIGN.md) — 架构设计（数据模型 / 索引 / 选型 / 实测结论）
- [docs/data-sources.md](docs/data-sources.md) — 数据源适配器契约
- [RUNNER.md](RUNNER.md) — 批量建档流程（状态机 / 断点 / 成本）

## 致谢

- 调查技能原作者：**[ZRainbow1275](https://github.com/ZRainbow1275)**（[ZRainbow1275/skills](https://github.com/ZRainbow1275/skills)）。`skills/company-background-investigation` 出自其仓库；`skills/capital-network-investigation` 为基于同一方法体系的资本网络扩展技能，一并致谢。
- 感谢 [linux.do](https://linux.do) 社区的分享与讨论。

## License

两个调查技能的版权归原作者所有（原作者仓库未附许可证，使用请遵循其意愿）；其余项目代码仅供个人投资研究使用。数据来源以各公司公告/公开报道为准，报告内均标注出处。
