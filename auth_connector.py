#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""auth_connector.py — 可插拔数据源授权连接模块（P7 扩展，DESIGN §4.4 + §12 项 6）。

设计：
  - 每个数据源一个 Provider：无状态描述（kind/token_env/从哪拿 token）；
  - 两种连接形态：
      key    页内弹窗直接填 token（CCTV / 同花顺快查，后端以 Bearer/token 访问）
      manual 宿主已完成授权，仅展示说明（企查查 OAuth）
  - token 只写服务器 .env（运维持有），agent 侧永不接触，本模块只读写 .env 与状态。
"""
from __future__ import annotations

import os
from pathlib import Path

# ── .env 读写（服务器侧持有机密；本地开发回退仓库根 .env） ──

def _env_path() -> Path:
    env = Path(os.environ.get("AUTH_ENV_FILE", ""))
    return env if str(env) not in ("", ".") and env.is_absolute() else Path(".env")


def load_env() -> dict:
    p = _env_path()
    out: dict[str, str] = {}
    try:
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return out


def save_env(key: str, value: str) -> None:
    env = load_env()
    env[key] = value
    _env_path().write_text("".join(f"{k}={v}\n" for k, v in env.items()), encoding="utf-8")


def clear_env(key: str) -> None:
    env = load_env()
    env.pop(key, None)
    _env_path().write_text("".join(f"{k}={v}\n" for k, v in env.items()), encoding="utf-8")


# ── Provider ──

class Provider:
    id = ""
    label = ""
    kind = "manual"          # key / manual
    status_hint = ""
    token_env = ""           # 存 token 的 .env 键
    key_hint = ""            # key: 去哪里获取 token
    key_url = ""             # key: 获取页链接（可选）

    def configured(self) -> bool:
        if not self.token_env:
            return True
        return bool(os.environ.get(self.token_env) or load_env().get(self.token_env))

    def masked(self) -> str:
        """已配置时返回掩码尾 4 位，否则空。"""
        if not self.token_env:
            return ""
        v = os.environ.get(self.token_env) or load_env().get(self.token_env) or ""
        if not v:
            return ""
        return ("•" * max(0, len(v) - 4)) + v[-4:] if len(v) > 4 else "••••"

    def save_token(self, token: str) -> None:
        if not self.token_env:
            raise ValueError("该连接器不接受 token")
        save_env(self.token_env, token.strip())

    def clear_token(self) -> None:
        if self.token_env:
            clear_env(self.token_env)


class CctvProvider(Provider):
    """CCTV · prism-search：Bearer token 直接填（api.cctv.mba 控制台获取）。"""
    id = "cctv"
    label = "CCTV · prism-search"
    kind = "key"
    status_hint = "实时搜索网关（search / read_page / deep_search），以 Bearer token 访问"
    token_env = "CCTV_KEY"
    key_hint = "在 api.cctv.mba 控制台复制 token（形如 pk_…），粘贴后保存即可"
    key_url = "https://api.cctv.mba/"


class KuaichaProvider(Provider):
    """同花顺 · 快查：标准 API key 直接填（open.kuaicha365.com 申请）。"""
    id = "kuaicha"
    label = "同花顺 · 快查"
    kind = "key"
    status_hint = "工商基座 / 股东穿透 / 对外投资 / 控股关系"
    token_env = "KUAICHA_API_KEY"
    key_hint = "在快查开放平台申请标准 API key，粘贴后保存即可"
    key_url = "https://open.kuaicha365.com/api-open/apiMain/"


class QichachaProvider(Provider):
    """企查查 QCC：宿主 OAuth 已完成，服务端只读说明、不持 key。"""
    id = "qichacha"
    label = "企查查 QCC"
    kind = "manual"
    status_hint = "风险 / 司法 / 工商交叉核验；走宿主 Qoder OAuth（服务端不持密钥）"
    token_env = ""

    def configured(self) -> bool:
        return True


class TdxProvider(Provider):
    """通达信 tdx-tq：HTTP bridge 地址（宿主通达信终端），非 token。"""
    id = "tdx"
    label = "通达信 tdx-tq"
    kind = "url"
    status_hint = "A 股实时快照 / K 线 / 板块 / 选股，经宿主 tdx_tq_bridge --http"
    token_env = "TDX_BRIDGE_URL"
    key_hint = ("填宿主 tdx bridge 地址；容器内用 http://host.docker.internal:18765 "
                "（宿主需先跑 tdx_tq_bridge.py --http）")
    key_url = ""


PROVIDERS: list[Provider] = [CctvProvider(), KuaichaProvider(), QichachaProvider(), TdxProvider()]
PROVIDER_MAP = {p.id: p for p in PROVIDERS}


def status_list() -> list[dict]:
    return [{"id": p.id, "label": p.label, "kind": p.kind, "configured": p.configured(),
             "hint": p.status_hint, "masked": p.masked()} for p in PROVIDERS]