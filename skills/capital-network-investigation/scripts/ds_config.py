#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ds_config.py — 数据源/端点/路径（开源通用版，去私有化）。

取值优先级：环境变量 > 用户级私有配置 ~/.dossier-lake.local.json > 通用默认值。
私有地址/路径放用户配置或环境变量，绝不写进仓库。

用法：
  from ds_config import DS, secret
"""
from __future__ import annotations
import json
import os
from pathlib import Path

_CFG_PATH = os.environ.get("DOSSIER_LAKE_CONFIG") or str(Path.home() / ".dossier-lake.local.json")
try:
    LOCAL = json.load(open(_CFG_PATH, encoding="utf-8")) if Path(_CFG_PATH).exists() else {}
except Exception:
    LOCAL = {}


def _v(key: str, default=None, env: str | None = None):
    env = env or key
    return os.environ.get(env) or LOCAL.get(key) or default


# 脚本所在仓库/技能的上一级（scripts/ 的父目录）
_ROOT = str(Path(__file__).resolve().parent.parent)

DS = {
    # 事实库项目根（默认=本脚本所在项目；可被环境/用户配置覆盖）
    "PROJECT_ROOT": _v("PROJECT_ROOT", _ROOT, env="DOSSIER_LAKE"),
    "SKILL_DIR": os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    # 可选「行情旁证库」（任意含 daily_bars/valuation_daily 的库；缺表自动降级）
    "MARKET_DB": _v("MARKET_DB", ""),
    # 可选远程库拉取（参考脚本 remote_pull.ps1 使用；其它方式可无视）
    "SSH_HOST": _v("SSH_HOST", ""),
    "SSH_USER": _v("SSH_USER", ""),
    "SSH_CONTAINER": _v("SSH_CONTAINER", ""),
    "SSH_DB": _v("SSH_DB", ""),
    "SSH_STATE_DIR": _v("SSH_STATE_DIR", "/storage/state"),
    # 向量/精排（TEI 兼容；默认本机）
    "EMBED_BASE_URL": _v("EMBED_BASE_URL", "http://127.0.0.1:8080"),
    "RERANK_BASE_URL": _v("RERANK_BASE_URL", "http://127.0.0.1:8081"),
    # LLM（OpenAI 兼容；未配则 answer 降级抽取式）
    "LLM_BASE_URL": _v("LLM_BASE_URL", ""),
    "LLM_MODEL": _v("LLM_MODEL", ""),
    # 工商穿透 MCP tool_ids（示例：同花顺·快查；可换你的数据源）
    "KUAICHA_TOOLS": {
        "associate": "basic_get_enterprise_associate",
        "penetrate": "basic_get_penetrate_holder_info",
        "invest": "basic_get_invest_abroad",
        "shareholder": "basic_get_share_holder_newest",
        "relation": "basic_get_relation",
    },
    # 入库/验收
    "ETL": "etl.py",
    "RESEARCH_DB": _v("RESEARCH_DB", "research.duckdb"),
}


def secret(name: str) -> str | None:
    """机密只从环境变量或用户配置取；返回 None=未配置。"""
    return os.environ.get(name) or LOCAL.get(name)


if __name__ == "__main__":
    import json as _j
    print(_j.dumps(DS, ensure_ascii=False, indent=1))
