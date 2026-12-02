# P4 批量建档：runner + agent 协作流程

runner 只做**确定性编排**（状态机/断点/成本/批量 ETL），LLM 调查由 agent 跑。二者通过 `jobs` 表 + `runner mark` 解耦。

## 状态机

```
discovered ──(agent 跑 skill)──> investigated ──(runner ingest)──> ingested ──> indexed
     │                                                                   
     └─(可选) structured：先跑结构化采集，再进 LLM 调查
```

| stage | 谁推进 | 动作 |
|---|---|---|
| discovered | runner init | 已列入 universe，待调查 |
| structured | adapter（Tushare/akshare，可选） | 结构化事实入库（近零 token） |
| investigated | **agent** | 跑 company-background-investigation，产出 dossier.json |
| ingested | runner ingest | dossier → DuckDB（复用 etl.py） |
| indexed | runner ingest | FTS + HNSW（etl 内自动） |

## 一轮完整循环（以 10 只为例）

```bash
# 1. 初始化
py -3 runner.py --db research.duckdb init --universe universe.csv
#    universe.csv 列: code,name,sector,priority

# 2. 看下一批待办（供 agent 消费）
py -3 runner.py --db research.duckdb plan --limit 10
#    → {"to_investigate":[...], "to_ingest":[...], "failed":[...]}

# 3. 对 to_investigate 里的每只，agent 跑 skill 产出 dossier.json
#    （agent 层：读 plan → 逐个调 company-background-investigation → 存到
#     companies/<code>/dossier.json + report.html）
#    跑完回写状态：
py -3 runner.py --db research.duckdb mark \
   --code 600177.SH --stage investigated \
   --dossier companies/600177.SH/dossier.json \
   --report companies/600177.SH/report.html \
   --tokens 42000

# 4. 批量入库（确定性阶段，可无 agent）
py -3 runner.py --db research.duckdb ingest --root . --embed
#    有 TEI → --embed；无 → 去掉（事实层+FTS 仍可用）

# 5. 看进度与成本
py -3 runner.py --db research.duckdb status --budget 5000000
```

## 为什么 LLM 调查不塞进 runner

1. **调查是 agent 会话驱动的**：skill 需要检索、读网页、多轮综合，不是一次函数调用。
2. **runner 要能在无 LLM 环境跑**：ETL/索引/检索是纯确定性，不该依赖模型。
3. **断点粒度不同**：agent 单只可能跑几分钟到几十分钟，runner 只关心"这只调查完没有"，不干预过程。
4. **成本可审计**：`tokens_used` 由 agent 回写，runner 汇总，便于按预算闸门。

## 成本控制（结构化优先）

- **纯 LLM 深调**：单只 ≈ 3–5 万 token（雅戈尔实测 ~4.2 万）。
- **500 只纯 LLM** ≈ 1.5–2.5 亿 token。
- **分层**（structured 先铺、LLM 只补叙事）目标压到 2000–5000 万。
- runner 的 `plan --stages` 支持只挑某阶段，方便"先全量结构化、再挑重点深调"的双轨。

## 规模化前必做

1. **universe 准备**：全 A 股清单（code/name/sector），priority 标记重点股。
2. **结构化 adapter**：Tushare/akshare 拉财务/股东/高管 → facts 表（待接入，见 DESIGN §5.1）。
3. **成本闸门**：`status --budget` 到阈值即停，避免失控。
4. **失败重试**：`retry` 重置 failed，配合 `plan` 的 failed 桶。

## 断点续跑保证

- `jobs` 表是唯一状态源；中断后重跑 `plan` 从当前 stage 继续。
- `init` 对已存在的 code 只更新 universe、不重置 jobs 进度。
- `ingest` 幂等（etl 内 DELETE+INSERT + text_sha 复用向量）。
