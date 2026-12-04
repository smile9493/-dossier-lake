# v2 阶段性落地：P6 写路径 submit_dossier

状态：**已实现（本地验收通过待容器重建）**｜日期 2026-12-04｜对应 DESIGN.md §4.4/§5.4/§10 P6

## 目标

让「挖完入库」从宿主手工 etl 收敛到容器服务端：agent 通过 MCP 把 dossier.json 交给服务器，服务端完成 校验 → 拆表入库 → 重建 FTS/HNSW 索引，宿主不再触碰库文件（单写者收敛）。

## 接口

```
submit_dossier(code: str, dossier_json: str) → dict
```

- `code`：6 位代码（如 `601166`），服务端自动补 `.SH/.SZ/.BJ` 后缀（与 build_db 同规则）。
- `dossier_json`：完整 dossier.json 的 JSON 字符串。

返回：

| 字段 | 说明 |
|---|---|
| `ok` | 是否成功入库 |
| `stage` | `disabled(写未开)` / `parse(JSON不合法)` / `validate(校验不过)` / `ingest(入库失败)` / `ingested(成功)` |
| `errors/warnings` | 校验报告（逐条 code+path+message） |
| `stats` | 入库统计（chunks/embedded/reused/deleted/doc_vectors） |
| `counts` | entities/relationships/sources 数 |

## 启用

写工具**默认关闭**（public 部署默认只读，安全边界）：

```bash
MCP_ENABLE_WRITE=1 docker compose up -d --build   # 本机/内网开写
MCP_ENABLE_WRITE=0                                # 默认；公开部署保持 0
```

公开部署建议：`MCP_AUTH_TOKENS` 配独立 token 给写接口；读 token 与写 token 尚未分级（§12 待拍板项 6），先用同一 token + 网络边界（服务器上不开公网 8790 写）。

## 幂等与错误

- 重复提交同一 code：`INSERT OR REPLACE` + 向量 `text_sha` 增量，无害（与宿主 etl 相同语义）。
- 校验失败返回全部 errors 且**不入库**；入库异常返回 `ingest_error` 与错误摘要（不无限重试）。
- 资产文件校验：提交形态为纯 JSON，`base_dir="."` 下本地文件类 assets 会正确报 `asset_invalid`（数据 URI 类 assets 不受影响）。档案只含来源锚点时无影响。

## 代码位置

- `etl.py`：抽出 `ingest_dossier(con, dossier, code, do_embed, report_path)`（服务端可 import；`run()` 保留 CLI 壳）。
- `validate_dossier.py`：校验器上移到仓库根做**唯一权威副本**；skill 原路径改为薄壳 re-export（服务端与 skill 共享一份，杜绝漂移）。
- `research_mcp.py`：注册 `submit_dossier`；写锁 `WRITE_LOCK` 串行化；`MCP_ENABLE_WRITE` 开关。
- `Dockerfile`：新增 COPY `etl.py chunk_builder.py validate_dossier.py`（镜像需这三模块才能服务端入库）。
- `docker-compose.yml`：DB 挂载 `:ro` → `:rw`；透传 `MCP_ENABLE_WRITE`。

## 验收

- `validate_dossier.py`（根）CLI 兼容 skill 原调用（薄壳验证）。
- 本地：`etl.py --dossier companies/601601/... --code 601166` 等价入库。
- 容器重建后：`submit_dossier` 提交一家真实档案 → `ok:true` → `get_company` 立即可查。
- 回归：`submit_dossier` 提交同一档案两次，第二次 reused>0 且幂等。

## 后续（P7/P8）

- `render_report` / `market_query` / `search_web` / `enterprise_query` 四代理（§4.4.2）。
- 配置系统 + `/setup` 页（§4.5）：单配置收敛 + 从零部署一张表。
- 写 token 分级（§12 项 6）。
- skill 的 `scripts/` 退役，SKILL.md 只留方法论（P7 完成后）。