# 配套调查技能包（Skills）

> **来源致谢**：技能原作者 [ZRainbow1275](https://github.com/ZRainbow1275)（[skills 仓库](https://github.com/ZRainbow1275/skills)），
> `company-background-investigation` 出自其仓库，`capital-network-investigation` 为基于同一方法体系的扩展；
> 版权归原作者所有（原作者仓库未附许可证，使用请遵循其意愿）。同时感谢 [linux.do](https://linux.do) 社区的分享。
> 本目录是其在 dossier-lake 项目中的发布副本（含项目化适配与配置表）。

本目录内置三个技能，供支持 Agent Skills 的宿主（Qoder / Claude 等）使用：

| 技能 | 用途 |
|---|---|
| `company-background-investigation` | 单公司深度背景调查（人物/产品/经营/证据 → dossier.json + HTML） |
| `capital-network-investigation` | 资本网络深挖（持股/控股链/实控人/被投绩效） |
| `fengniao-search` | 风鸟（Riskbird）企业查询数据源 skill（工商/股东/董监高/对外投资/风险司法；Node ≥18，需 `FN_API_KEY`） |

## 安装

任选其一：

- **复制**：把下面两个目录整体复制到宿主的用户技能目录
  - Qoder：`~/.qoder/skills/`
  - Claude Code：`~/.claude/skills/`（或项目内 `.claude/skills/`）
- **打包导入**：`make skills-zip` 生成 `dist/dossier-lake-skills.zip`，在宿主技能管理界面导入。

## 配置与数据源（重要）

- 开工先读技能内 `references/config-registry.md`（配置表）：**环境变量 > `~/.dossier-lake.local.json` > 默认值**。
- 密钥不入包：快查 `KUAICHA_API_KEY` 从 iFinD 终端获取（工具→常用工具→数据 MCP→开通试用→仅密钥；
  或 https://open.kuaicha365.com/skills/ ）；企查查 QCC 走宿主 MCP OAuth；CCTV 在 api.cctv.mba 申请。
- 最小可用组合与逐级增强见配置表 §6：没有任何 MCP 也能做基础调查（质量下降）；推荐最小组合 = 网页检索 + 同花顺快查。
- 技能产出的 `dossier.json` 可直接用仓库根目录 `scripts/bootstrap.py` / `etl.py` 入库检索。

## 维护

仓库内是发布副本；个人改动请改用户技能目录后同步回本目录（或以本目录为准分发）。
`make skills-zip` 打包时自动排除 `__pycache__`。
