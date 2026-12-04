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
    kind = "key"          # key / url / manual（key/url 可编辑；manual 只读）
    status_hint = ""
    key_hint = ""
    key_url = ""
    fields: list[dict] = []   # 每项: {name, env, type, placeholder, label, secret}

    def configured(self) -> bool:
        if not self.fields:
            return True
        return all(bool(os.environ.get(f["env"]) or load_env().get(f["env"])) for f in self.fields)

    def current(self, env: str) -> str:
        return os.environ.get(env) or load_env().get(env) or ""

    def summary(self) -> str:
        if not self.fields:
            return ""
        fld = self.fields[0]
        v = self.current(fld["env"])
        if not v:
            return ""
        if fld.get("secret"):
            return ("•" * max(0, len(v) - 4)) + v[-4:] if len(v) > 4 else "••••"
        return v

    def save(self, values: dict) -> None:
        for fld in self.fields:
            v = str(values.get(fld["name"], "")).strip()
            if v:
                save_env(fld["env"], v)

    def clear(self) -> None:
        for fld in self.fields:
            clear_env(fld["env"])


class CctvProvider(Provider):
    """CCTV · prism-search：Bearer token 直接填（api.cctv.mba 控制台获取）。"""
    id = "cctv"
    label = "CCTV · prism-search"
    kind = "key"
    status_hint = "实时搜索网关（search / read_page / deep_search），以 Bearer token 访问"
    key_hint = "在 api.cctv.mba 控制台复制 token（形如 pk_…），粘贴后保存即可"
    key_url = "https://api.cctv.mba/"
    fields = [{"name": "token", "env": "CCTV_KEY", "type": "password",
               "placeholder": "粘贴 token", "label": "Token", "secret": True}]


class KuaichaProvider(Provider):
    """同花顺 · 快查：标准 API key 直接填（open.kuaicha365.com 申请）。"""
    id = "kuaicha"
    label = "同花顺 · 快查"
    kind = "key"
    status_hint = "工商基座 / 股东穿透 / 对外投资 / 控股关系"
    key_hint = "在快查开放平台申请标准 API key，粘贴后保存即可"
    key_url = "https://open.kuaicha365.com/api-open/apiMain/"
    fields = [{"name": "token", "env": "KUAICHA_API_KEY", "type": "password",
               "placeholder": "粘贴 API key", "label": "API Key", "secret": True}]


class QichachaProvider(Provider):
    """企查查 QCC：宿主 OAuth 已完成，服务端只读说明、不持 key。"""
    id = "qichacha"
    label = "企查查 QCC"
    kind = "manual"
    status_hint = "风险 / 司法 / 工商交叉核验；走宿主 Qoder OAuth（服务端不持密钥）"
    fields = []

    def configured(self) -> bool:
        return True


class TdxProvider(Provider):
    """通达信 tdx-tq：HTTP bridge 地址（宿主通达信终端），非 token。"""
    id = "tdx"
    label = "通达信 tdx-tq"
    kind = "url"
    status_hint = "A 股实时快照 / K 线 / 板块 / 选股，经宿主 tdx_tq_bridge --http"
    key_hint = ("填宿主 tdx bridge 地址；容器内用 http://host.docker.internal:18765 "
                "（宿主需先跑 tdx_tq_bridge.py --http）")
    fields = [{"name": "base_url", "env": "TDX_BRIDGE_URL", "type": "text",
               "placeholder": "http://host.docker.internal:18765", "label": "Bridge 地址"}]


class GupiaoProvider(Provider):
    """NAS gupiao-core 行情 API：地址 + 登录凭据（容器直连 30GB 库的 REST 门面）。"""
    id = "gupiao"
    label = "NAS · gupiao-core"
    kind = "key"
    status_hint = "历史行情 / 估值 / 资金面（北向·两融·龙虎榜）/ 行业，容器直连 NAS API"
    key_hint = "填 NAS 上 gupiao-core 服务地址与登录账号（凭据只写服务器 .env）"
    fields = [
        {"name": "base_url", "env": "GUPIAO_BASE_URL", "type": "text",
         "placeholder": "http://192.168.2.156:8501", "label": "接口地址"},
        {"name": "username", "env": "GUPIAO_USER", "type": "text",
         "placeholder": "admin", "label": "用户名"},
        {"name": "password", "env": "GUPIAO_PASS", "type": "password",
         "placeholder": "登录密码", "label": "密码", "secret": True},
    ]


PROVIDERS: list[Provider] = [CctvProvider(), KuaichaProvider(), QichachaProvider(),
                             TdxProvider(), GupiaoProvider()]
PROVIDER_MAP = {p.id: p for p in PROVIDERS}


def status_list() -> list[dict]:
    return [{"id": p.id, "label": p.label, "kind": p.kind, "configured": p.configured(),
             "hint": p.status_hint, "masked": p.summary()} for p in PROVIDERS]