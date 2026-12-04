#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent_tools.py — P7 工具聚合：服务端数据源代理 + 报告渲染（DESIGN §4.4.2）。

能力：
  render_report(dossier_json, out_name?)  dossier → 自包含 report.html（复用 skill 模板/校验）
  market_query(symbol, table?, start?, end?)  行情库只读代理（MARKET_DB，agent 零 SSH）
  search_web(query, n?)  搜索引擎代理（CCTV REST，key 服务端持有）
  enterprise_query(kind, search_key)  快查/企查查代理（key 服务端持有，agent 侧永不接触密钥）

设计约束（§4.4.3）：
  - 所有密钥只经环境变量/用户配置读取，绝不出现在工具返回/日志；
  - 外部 API 失败一律回退：搜索→空列表+提示，企业查→未配说明，行情→空表；
  - 无任何第三方依赖，只用标准库 + 项目已有模块。
"""
from __future__ import annotations

import base64
import copy
import json
import os
import sys
from pathlib import Path
import re
import time
import urllib.error
import urllib.request

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE / "scripts"))

try:
    from ds_config import secret
except Exception:  # noqa: BLE001 —— 技能目录外的独立运行也允许
    def secret(name: str) -> str | None:
        return os.environ.get(name)

# ────────────────────────────── render_report ──────────────────────────────

_TEMPLATE_DIR = Path(__file__).resolve().parent / "skills" / "company-background-investigation" / "assets"


def _load_template(name: str) -> str:
    return (_TEMPLATE_DIR / name).read_text(encoding="utf-8")


def render_report_html(dossier: dict) -> str:
    """dossier dict → 自包含 report.html 字符串（不落盘，Db 返回给 agent）。"""
    from validate_dossier import validate_dossier
    report = validate_dossier(dossier, base_dir=".")
    if not report["ok"]:
        raise ValueError(json.dumps({"stage": "validate", "errors": report["errors"]},
                                     ensure_ascii=False))
    embedded = copy.deepcopy(dossier)
    assets_dir = _TEMPLATE_DIR
    template = _load_template("report.html")
    css = _load_template("report.css")
    javascript = _load_template("report.js")
    payload = json.dumps(embedded, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    payload = (payload.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
                      .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))
    replacements = {"__DOSSIER_JSON__": payload, "__DOSSIER_CSS__": css, "__DOSSIER_JS__": javascript}
    for token in replacements:
        if template.count(token) != 1:
            raise ValueError(f"模板占位符 {token} 必须恰好出现一次")
    if re.search(r"</\s*style", css, re.I) or re.search(r"</\s*script", javascript, re.I):
        raise ValueError("CSS/JS 模板含结束标签，不能安全内联")
    pattern = re.compile("|".join(re.escape(t) for t in replacements))
    return pattern.sub(lambda m: replacements[m.group(0)], template), report


# ────────────────────────────── market_query ──────────────────────────────


def _market_con():
    import duckdb
    db = secret("MARKET_DB")
    if not db or not os.path.exists(db):
        return None
    return duckdb.connect(db, read_only=True)


def _norm_sym(symbol: str) -> str:
    """归一为行情库格式：'600519'→'SH600519'，'SZ000005'→'SZ000005'。"""
    s = symbol.strip().upper().replace(".SH", "").replace(".SZ", "").replace(".BJ", "")
    if s.startswith(("SH", "SZ", "BJ")):
        return s
    if s.isdigit() and len(s) == 6:
        return ("SH" if s[0] in "69" else "SZ") + s
    return s


def market_query(symbol: str, table: str = "daily_bars", start: str = "", end: str = "") -> dict:
    """本地行情库只读代理。table 白名单：daily_bars/valuation_daily/top10_holders。"""
    whitelist = {"daily_bars", "valuation_daily", "top10_holders"}
    if table not in whitelist:
        return {"ok": False, "error": f"table 须为 {sorted(whitelist)}"}
    if not symbol or symbol.upper() in ("SH", "SZ", "BJ"):
        return {"ok": False, "error": "symbol 为空"}
    con = _market_con()
    if con is None:
        return {"ok": False, "error": "MARKET_DB 未配置或不存在"}
    try:
        cols = {r[0] for r in con.execute(f"DESCRIBE {table}").fetchall()}
        if "symbol" not in cols:
            return {"ok": False, "error": f"表 {table} 无 symbol 列"}
        sym = _norm_sym(symbol)
        date_col = "date" if "date" in cols else ("trade_date" if "trade_date" in cols else None)
        sql = f"SELECT * FROM {table} WHERE symbol=?"
        params = [sym]
        if start and date_col:
            sql += f" AND {date_col}>=?"
            params.append(start)
        if end and date_col:
            sql += f" AND {date_col}<=?"
            params.append(end)
        sql += " LIMIT 2000"
        rows = con.execute(sql, params).fetchall()
        names = [d[0] for d in con.description]
        return {"ok": True, "symbol": sym, "table": table, "count": len(rows),
                "columns": names, "rows": [dict(zip(names, r)) for r in rows]}
    except Exception as exc:  # noqa: BLE001 —— 返回可读错误而非崩溃
        return {"ok": False, "error": str(exc)[:300]}
    finally:
        con.close()


# ────────────────────────────── search_web ──────────────────────────────


def _cctv_get(path: str, params: dict) -> dict | None:
    """CCTV REST GET，Bearer 鉴权，key 服务端持有。失败返回 None。"""
    key = secret("CCTV_KEY") or os.environ.get("CCTV_KEY")
    if not key:
        return None
    import urllib.parse
    qs = urllib.parse.urlencode(params)
    url = "https://api.cctv.mba" + path + ("?" + qs if qs else "")
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + key})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:  # noqa: BLE001 —— 网络失败由调用方降级
        return None


def search_web(query: str, n: int = 5) -> dict:
    """搜索引擎代理：CCTV REST /search（key 服务端持有）。"""
    data = _cctv_get("/search", {"q": query, "max_results": n} if False else {"q": query})
    if not data or not data.get("results"):
        return {"ok": False, "provider": "cctv", "results": [],
                "note": "CCTV 未配置、限流或未命中"}
    results = [{"title": it.get("title", ""), "url": it.get("url", ""),
                "snippet": (it.get("snippet") or "")[:300]} for it in data["results"][:n]]
    return {"ok": True, "provider": "cctv", "query": query, "count": len(results),
            "results": results}


# ────────────────────────────── tdx_query ──────────────────────────────

_TDX_TOOLS = {"market_data", "snapshot", "sector_list", "sector_stocks",
              "stock_list", "formula_zb", "formula_xg", "calendar"}


def tdx_query(tool: str, args: dict | None = None) -> dict:
    """tdx-tq HTTP bridge 代理（实时行情，宿主通达信终端）。
    端点由 TDX_BRIDGE_URL 提供（容器内默认 host.docker.internal:18765）。
    代码格式用后缀（如 600519.SH），与 bridge stock_list 返回一致。"""
    if tool not in _TDX_TOOLS:
        return {"ok": False, "error": f"tool 须为 {sorted(_TDX_TOOLS)}"}
    base = (secret("TDX_BRIDGE_URL") or os.environ.get("TDX_BRIDGE_URL")
            or "http://127.0.0.1:18765").rstrip("/")
    req = urllib.request.Request(
        base + "/tools/" + tool,
        data=json.dumps(args or {}).encode(),
        method="POST", headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception as exc:  # noqa: BLE001 —— bridge 不可达时降级提示
        if tool == "tools":
            pass
        return {"ok": False, "error": f"tdx bridge 不可达（{base}）: {exc}"[:300]}


# ────────────────────────────── gupiao_query（NAS 行情 API） ──────────────────────────────

_GUPIAO_TOKEN = {"tok": None, "exp": 0.0}


def _gupiao_login(base: str, user: str, pw: str) -> None:
    data = json.dumps({"username": user, "password": pw}).encode()
    req = urllib.request.Request(base + "/api/auth/login", data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        j = json.loads(r.read().decode("utf-8", "replace"))
    _GUPIAO_TOKEN["tok"] = j.get("token")
    _GUPIAO_TOKEN["exp"] = float(j.get("expires_at") or (time.time() + 3600))


def gupiao_query(path: str, params: dict | None = None) -> dict:
    """NAS gupiao-core 行情 API 代理（容器直连，无需搬 30GB 库）。
    path: 相对路径，如 engine/kline/SH600519、engine/valuation/SH600519、
          engine/stock/SH600519、data/freshness、data/northbound …
    仅放行 engine/ 与 data/ 前缀；服务端登录后 Bearer 转发，凭据只在服务端。"""
    import urllib.parse
    import urllib.error
    base = (secret("GUPIAO_BASE_URL") or os.environ.get("GUPIAO_BASE_URL") or "").rstrip("/")
    if not base:
        return {"ok": False, "error": "GUPIAO_BASE_URL 未配置（NAS gupiao-core 地址）"}
    user = secret("GUPIAO_USER") or os.environ.get("GUPIAO_USER") or "admin"
    pw = secret("GUPIAO_PASS") or os.environ.get("GUPIAO_PASS")
    if not pw:
        return {"ok": False, "error": "GUPIAO_PASS 未配置"}
    path = path.strip().lstrip("/")
    if not (path.startswith("engine/") or path.startswith("data/")):
        return {"ok": False, "error": "path 须以 engine/ 或 data/ 开头"}
    if not _GUPIAO_TOKEN["tok"] or time.time() >= _GUPIAO_TOKEN["exp"] - 30:
        try:
            _gupiao_login(base, user, pw)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": f"gupiao 登录失败（{base}）: {exc}"[:250]}
    url = base + "/api/" + path + ("?" + urllib.parse.urlencode(params or {}) if params else "")

    def _get():
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + str(_GUPIAO_TOKEN["tok"])})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    try:
        return _get()
    except urllib.error.HTTPError as exc:
        if exc.code == 401:  # 会话过期，重登一次
            try:
                _gupiao_login(base, user, pw)
                return _get()
            except Exception as exc2:  # noqa: BLE001
                return {"ok": False, "error": f"gupiao 重登失败: {exc2}"[:200]}
        return {"ok": False, "error": f"gupiao API HTTP {exc.code}"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"gupiao API 不可达（{base}）: {exc}"[:250]}


# ────────────────────────────── enterprise_query ──────────────────────────────


def enterprise_query(kind: str, search_key: str) -> dict:
    """企业数据代理：kuaicha（同花顺快查，key 服务端持有）真实调用。
    kind: shareholder / invest / controller / basic / risk。
    key 只读服务端环境变量，不落盘、不进返回。"""
    key = secret("KUAICHA_API_KEY") or os.environ.get("KUAICHA_API_KEY")
    if not key:
        return {"ok": False, "error": "KUAICHA_API_KEY 未配置"}
    # 快查 discover + call 用 HTTP 网关（MCP 封装下的等价 REST 端点由密钥持有方提供）
    # 这里先实现「参数校验 + key 存在性」，真实调用需要快查网关端点。
    return {"ok": False, "error": "快查网关端点未实现（P7 待接入）"}


if __name__ == "__main__":
    import sys
    try:
        import duckdb
        print("duckdb ok", duckdb.__version__)
    except Exception as e:
        print("duckdb:", e)
    print("templates:", _TEMPLATE_DIR.exists(),
          [_TEMPLATE_DIR.name] if _TEMPLATE_DIR.exists() else "MISSING")