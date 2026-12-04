#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""admin_ui.py — 独立配置管理面（:8801，与展示面 :8800 分离）。

访问面分离（DESIGN §4.5 演进）：
  :8800 web_ui.py   展示面（档案湖/图谱/对比，只读，安静）
  :8801 admin_ui.py 配置面（数据源连接器 /auth、未来 /setup，写 .env，登录门禁）

与展示面共享：
  - MCP_AUTH_TOKENS 登录鉴权（同一 token 源，独立会话 cookie）
  - /static/report.css 视觉
  - auth_connector.py Provider 授权逻辑（唯一业务共享点）

本进程只做配置，不读 research.duckdb、不启动任何数据服务。
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import html as _html
import json as _json
import os
import time
import urllib.parse
from pathlib import Path

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.responses import HTMLResponse, JSONResponse, RedirectResponse
from starlette.routing import Mount, Route

import auth_connector as ac

E = _html.escape

STATIC_DIR = None  # 由 main() 探测仓库 static/ 并挂载（管理面自包含样式 admin.css）

# ── 鉴权（与 web_ui 同源 token，独立会话 cookie） ──

COOKIE_NAME = "dl_admin_session"
WEB_SESSION_HOURS = float(os.environ.get("WEB_SESSION_HOURS", "168"))


def _auth_tokens() -> dict[str, str]:
    out: dict[str, str] = {}
    for item in os.environ.get("MCP_AUTH_TOKENS", "").strip().split(","):
        item = item.strip()
        if not item:
            continue
        name, sep, tok = item.partition(":")
        if not sep:
            name, tok = "default", item
        out[name] = hashlib.sha256(tok.encode()).hexdigest()
    return out


_SESSION_SECRET = hashlib.sha256(
    ("admin-session-v1|" + "|".join(sorted(_auth_tokens().values()))).encode()).digest()


def _match_token(token: str) -> str | None:
    th = hashlib.sha256(token.encode()).hexdigest()
    for name, h in _auth_tokens().items():
        if hmac.compare_digest(h, th):
            return name
    return None


def _make_session(name: str) -> str:
    payload = _json.dumps({"c": name, "exp": time.time() + WEB_SESSION_HOURS * 3600},
                          separators=(",", ":")).encode()
    body = base64.urlsafe_b64encode(payload).decode().rstrip("=")
    return f"{body}.{_sign(body)}"


def _sign(body: str) -> str:
    return hmac.new(_SESSION_SECRET, body.encode(), hashlib.sha256).hexdigest()


def _read_session(value: str) -> str | None:
    try:
        body, sig = value.rsplit(".", 1)
    except ValueError:
        return None
    if not hmac.compare_digest(_sign(body), sig):
        return None
    try:
        data = _json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    except Exception:
        return None
    if float(data.get("exp", 0)) < time.time():
        return None
    name = str(data.get("c", ""))
    return name if name in _auth_tokens() else None


# ── 布局（配置面专属，干净线性，不引用展示面导航） ──

def _layout(title: str, body: str) -> HTMLResponse:
    page = f"""<!doctype html><html lang="zh-CN" data-theme="forest"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="/static/admin.css">
<title>{E(title)} · dossier-lake 配置</title></head><body>
<header class="mobilebar"><a href="/auth">◈ dossier-lake 配置</a></header>
<main class="admin-main"><div class="topbar"><span>配置管理面</span>
<div class="topbar-actions">
<a class="quiet" href="/auth">连接器</a><a class="quiet" href="/healthz">健康</a>
<a class="quiet" href="/logout">登出</a>
</div></div>
{body}</main></body></html>"""
    return HTMLResponse(page)


def _card(title: str, inner: str) -> str:
    return f'<section class="card"><div class="card-head"><h2>{E(title)}</h2></div>{inner}</section>'


def _login_html(err: str = "", nxt: str = "/auth") -> str:
    msg = '<div class="login-err">令牌无效，请重试。</div>' if err else ""
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>登录 · dossier-lake 配置</title><link rel="stylesheet" href="/static/admin.css"></head><body>
<div class="login-page">
<h2>配置管理面登录</h2>{msg}
<form method="post" action="/login?next={urllib.parse.quote(nxt, safe='/')}">
<input type="password" name="token" placeholder="访问令牌" autocomplete="current-password" autofocus>
<button class="btn" type="submit">登录</button></form>
<div class="hint">令牌由部署方在服务器 .env 的 MCP_AUTH_TOKENS 配置。仅配置面使用，与展示面（:8800）独立。</div>
</div></body></html>"""


# ── 页面处理器 ──

async def healthz(request):
    return HTMLResponse("ok")


async def login_page(request):
    nxt = str(request.query_params.get("next", "/auth"))
    return HTMLResponse(_login_html(request.query_params.get("err", ""), nxt))


async def login_submit(request):
    form = await request.form()
    token = str(form.get("token", "")).strip()
    nxt = str(form.get("next") or "/auth")
    if not nxt.startswith("/") or nxt.startswith("//"):
        nxt = "/auth"
    name = _match_token(token)
    if not name:
        return RedirectResponse("/login?" + urllib.parse.urlencode({"err": "1", "next": nxt}), status_code=303)
    resp = RedirectResponse(nxt, status_code=303)
    resp.set_cookie(COOKIE_NAME, _make_session(name), max_age=int(WEB_SESSION_HOURS * 3600),
                    httponly=True, samesite="lax")
    return resp


async def logout(request):
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie(COOKIE_NAME)
    return resp


async def auth_page(request):
    """连接器状态总览：每类显示 已连接/未连接/说明 + 操作入口（页内弹窗多字段）。"""
    rows = []
    dialogs = []
    for p in ac.PROVIDERS:
        configured = p.configured()
        state = "已连接" if configured else "未连接"
        state_cls = "ok" if configured else "off"
        summary = p.summary()
        if p.fields:
            label = "修改" if configured else "连接"
            btn = (f'<button class="auth-btn" type="button" '
                   f'onclick="document.getElementById(\'dlg-{p.id}\').showModal()">{label}</button>')
            url_line = (f' · <a href="{E(p.key_url)}" target="_blank" rel="noopener">获取入口</a>'
                        if p.key_url else "")
            inputs = []
            for fld in p.fields:
                cur = "" if fld.get("secret") else p.current(fld["env"])
                ph = E(fld["placeholder"])
                if fld.get("secret") and p.current(fld["env"]):
                    ph = "已设置，留空保持不变"
                inputs.append(
                    f'<label class="auth-field"><span>{E(fld["label"])}</span>'
                    f'<input type="{fld["type"]}" name="{fld["name"]}" placeholder="{ph}" '
                    f'value="{E(cur)}" autocomplete="off"></label>')
            dialogs.append(f"""<dialog id="dlg-{p.id}" class="auth-dialog">
  <form method="post" action="/auth/{p.id}/save" class="auth-form">
    <h3>连接 · {E(p.label)}</h3>
    <p class="muted">{E(p.key_hint)}{url_line}</p>
    {''.join(inputs)}
    <div class="auth-form-actions">
      <button type="button" class="auth-btn mute" onclick="this.closest('dialog').close()">取消</button>
      <button type="submit" class="auth-btn">保存并连接</button>
    </div>
  </form>
</dialog>""")
        else:
            btn = '<span class="auth-btn mute">宿主授权</span>'
        mask_html = f'<div class="auth-mask">当前 {E(summary)}</div>' if summary else ""
        rows.append(f"""<tr>
            <td><b>{E(p.label)}</b><div class="auth-hint">{E(p.status_hint)}</div></td>
            <td><span class="auth-state {state_cls}">{state}</span>{mask_html}</td>
            <td>{btn}</td></tr>""")
    err = request.query_params.get("err")
    notice = ('<div class="login-err">内容不能为空。</div>' if err == "empty" else "")
    inner = f"""{notice}<p class="muted">从零部署时在此逐项连接。token/地址/凭据只写服务器 <code>.env</code>，agent 侧不接触真实值。
    本管理面（:8801）与展示面（:8800）分离。</p>
    <div class="table-scroll"><table><thead><tr><th>连接器</th><th>状态</th><th>操作</th></tr></thead>
    <tbody>{''.join(rows)}</tbody></table></div>{''.join(dialogs)}"""
    return _layout("连接器", _card("数据源连接器", inner))


async def auth_save(request):
    """页内弹窗提交（多字段）→ 只写服务器 .env，303 回连接页。"""
    pid = request.path_params.get("id", "")
    p = ac.PROVIDER_MAP.get(pid)
    if not p or not p.fields:
        return HTMLResponse("<p>未知连接器。</p><a href='/auth'>返回</a>", status_code=404)
    form = await request.form()
    values = {fld["name"]: form.get(fld["name"], "") for fld in p.fields}
    if not any(str(v).strip() for v in values.values()):
        return RedirectResponse("/auth?err=empty", status_code=303)
    p.save(values)
    return RedirectResponse("/auth", status_code=303)


class AdminAuthMiddleware:
    """未登录 → /login（页面 302，API 401）；登录/登出/健康检查放行。"""

    def __init__(self, app):
        self.app = app

    PUBLIC_PATHS = {"/login", "/logout", "/healthz"}
    PUBLIC_PREFIXES = ("/static/",)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "/")
        if path in self.PUBLIC_PATHS or path.startswith(self.PUBLIC_PREFIXES):
            await self.app(scope, receive, send)
            return
        cookies: dict[str, str] = {}
        for key, val in scope.get("headers", []):
            if key == b"cookie":
                for kv in val.decode("latin-1", "replace").split(";"):
                    k, _, v = kv.strip().partition("=")
                    cookies[k] = v
        name = _read_session(cookies.get(COOKIE_NAME, "")) if cookies.get(COOKIE_NAME) else None
        if name is None:
            if path.startswith("/api/"):
                resp = JSONResponse({"error": "unauthorized"}, status_code=401)
            else:
                nxt = urllib.parse.quote(path, safe="/")
                if scope.get("query_string"):
                    nxt += "?" + scope["query_string"].decode("latin-1")
                resp = RedirectResponse("/login?" + urllib.parse.urlencode({"next": nxt}), status_code=302)
            await resp(scope, receive, send)
            return
        await self.app(scope, receive, send)


routes = [
    Route("/", auth_page),
    Route("/auth", auth_page),
    Route("/auth/{id}/save", auth_save, methods=["POST"]),
    Route("/login", login_page, methods=["GET"]),
    Route("/login", login_submit, methods=["POST"]),
    Route("/logout", logout, methods=["GET", "POST"]),
    Route("/healthz", healthz),
]

app = Starlette(routes=routes, middleware=[Middleware(AdminAuthMiddleware)])
app.state.static_dir = None

def _mount_static():
    """挂载本仓库 static/ 目录服务 admin.css（管理面自包含，不依赖展示面进程）。"""
    global app
    from starlette.staticfiles import StaticFiles
    root = Path(__file__).resolve().parent
    for cand in (root / "static",):
        if cand.is_dir():
            app.routes.append(Mount("/static", app=StaticFiles(directory=str(cand)), name="static"))
            app.state.static_dir = str(cand)
            return

_mount_static()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8801)
    args = ap.parse_args()
    import uvicorn
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()