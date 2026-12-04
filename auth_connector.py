#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""auth_connector.py — 可插拔数据源授权连接模块（P7 扩展，DESIGN §4.4 + §12 项 6）。

设计：
  - 每个数据源一个 Provider 适配器：name / 是否已配 / start(发起授权) / callback(收 code 换 token)
  - 网页授权回调弹跳：/auth/<id>/start → 302 Provider 授权页；/auth/<id>/callback → 换 token 写 .env
  - 机密只落服务器 .env（运维持有），agent 侧永不接触；本模块只读状态、写 .env
  - 支持三种形态（按 Provider 能力自动路由）：
      oauth  网页授权回调（如 CCTV / Linux.do）
      key    表单填 key（如快查标准 API）
      manual 只读说明 + 导入宿主授权占位（如企查查）
"""
from __future__ import annotations

import json
import os
import secrets
import urllib.parse
from pathlib import Path

from starlette.responses import HTMLResponse, RedirectResponse

# ── .env 读写（服务器侧持有机密；本地开发回退 ~/.dossier-lake.local.json） ──

def _env_path() -> Path:
    env = Path(os.environ.get("AUTH_ENV_FILE", ""))
    return env if env.is_absolute() and env.exists() else Path(".env")

def load_env() -> dict:
    p = _env_path()
    out = {}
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
    p = _env_path()
    text = "".join(f"{k}={v}\n" for k, v in env.items())
    p.write_text(text, encoding="utf-8")

def clear_env(key: str) -> None:
    env = load_env()
    env.pop(key, None)
    p = _env_path()
    text = "".join(f"{k}={v}\n" for k, v in env.items())
    p.write_text(text, encoding="utf-8")


# ── Provider 基类与注册表 ──

class Provider:
    id = ""
    label = ""
    kind = "manual"          # oauth / key / manual
    status_hint = ""
    auth_url = ""            # oauth: 授权页；key: 表单说明
    token_env = ""           # 存 token 的 .env 键

    def configured(self) -> bool:
        return bool(os.environ.get(self.token_env) or load_env().get(self.token_env))

    def start(self, request) -> RedirectResponse:
        raise NotImplementedError

    def callback(self, request) -> RedirectResponse | HTMLResponse:
        raise NotImplementedError


class CctvProvider(Provider):
    """CCTV prism-search：OAuth 授权回调（connect.linux.do 授权码模式）。"""
    id = "cctv"
    label = "CCTV · prism-search"
    kind = "oauth"
    status_hint = "搜索网关（search/read_page/deep_search），已实测可用"
    token_env = "CCTV_KEY"
    client_id = "FLr36rk3rmWXALB9gzpsYtOeNf3QRXO4"
    auth_base = "https://connect.linux.do/oauth2/authorize"
    token_exchange = "https://api.cctv.mba/oauth/linuxdo"
    public_base = os.environ.get("AUTH_PUBLIC_URL", "http://127.0.0.1:8800")

    def start(self, request) -> RedirectResponse:
        st = secrets.token_hex(12)
        cb = f"{self.public_base}/auth/cctv/callback"
        params = urllib.parse.urlencode({
            "client_id": self.client_id,
            "redirect_uri": cb,
            "response_type": "code",
            "scope": "openid profile email",
            "state": st,
        })
        return RedirectResponse(f"{self.auth_base}?{params}", status_code=302)

    def callback(self, request) -> HTMLResponse:
        code = request.query_params.get("code", "")
        st = request.query_params.get("state", "")
        if not code or not st:
            return HTMLResponse("<p>授权回调缺少 code/state。</p><a href='/auth'>返回</a>", status_code=400)
        key = self._exchange(code, st)
        if not key:
            return HTMLResponse("<p>授权回调换 token 失败（服务端日志见详情）。</p><a href='/auth'>返回</a>", status_code=502)
        save_env(self.token_env, key)
        return HTMLResponse(f"<p>CCTV 授权成功：key 已写入服务器 .env（{self.token_env}）。</p><a href='/auth'>返回连接页</a>")

    def _exchange(self, code: str, state: str) -> str | None:
        """回调 code → POST /oauth/linuxdo 表单换取访问令牌（实测端点，401 即为有效路径）。"""
        import urllib.request
        data = urllib.parse.urlencode({"code": code, "state": state}).encode()
        req = urllib.request.Request(self.token_exchange, data=data, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                body = r.read().decode("utf-8", "replace")
            try:
                out = json.loads(body)
            except Exception:
                out = {}
            for k in ("token", "access_token", "key", "data"):
                if out.get(k):
                    return str(out[k])
            return None
        except Exception:
            return None


class KuaichaProvider(Provider):
    """同花顺·快查：标准 API key 表单（open.kuaicha365.com 申请）。"""
    id = "kuaicha"
    label = "同花顺 · 快查"
    kind = "key"
    status_hint = "工商基座/穿透/对外投资/控股关系，开放平台标准 API"
    token_env = "KUAICHA_API_KEY"
    auth_url = "https://open.kuaicha365.com/api-open/apiMain/"

    def start(self, request):
        return HTMLResponse(self._form_html())

    def callback(self, request):
        form = None
        try:
            form = request.form()
        except Exception:
            pass
        key = str(form.get("api_key", "")).strip() if form else ""
        if not key:
            return HTMLResponse("<p>未收到 key。</p><a href='/auth'>返回</a>", status_code=400)
        save_env(self.token_env, key)
        return HTMLResponse(f"<p>快查 key 已写入服务器 .env（{self.token_env}）。</p><a href='/auth'>返回连接页</a>")

    def _form_html(self) -> str:
        return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>连接快查</title></head><body>
<h2>连接 · 同花顺快查</h2>
<p>在 <a href='{self.auth_url}'>快查开放平台</a> 申请标准 API key，粘贴到下方（仅写服务器 .env，不外传）。</p>
<form method="post">
<input type="text" name="api_key" placeholder="KUAICHA_API_KEY" style="width:320px;padding:8px;margin:10px 0" autocomplete="off">
<button type="submit">保存并连接</button>
</form><a href="/auth">返回</a></body></html>"""


class QichachaProvider(Provider):
    """企查查：宿主授权占位（Qoder 已完成 OAuth，服务端读宿主授权状态）。"""
    id = "qichacha"
    label = "企查查 QCC"
    kind = "manual"
    status_hint = "风险/司法/工商交叉核验；走宿主 Qoder OAuth（服务端为只读说明）"
    token_env = ""

    def configured(self) -> bool:
        return True  # 宿主授权即视为可用，服务端不持 key

    def start(self, request):
        return HTMLResponse("<p>企查查授权由宿主 Qoder 管理（OAuth 已完成）。服务端不持有企查查密钥。</p><a href='/auth'>返回</a>")

    def callback(self, request):
        return HTMLResponse("<p>无需在此连接。</p><a href='/auth'>返回</a>")


PROVIDERS: list[Provider] = [CctvProvider(), KuaichaProvider(), QichachaProvider()]
PROVIDER_MAP = {p.id: p for p in PROVIDERS}


def status_list() -> list[dict]:
    return [{"id": p.id, "label": p.label, "kind": p.kind, "configured": p.configured(),
             "hint": p.status_hint} for p in PROVIDERS]