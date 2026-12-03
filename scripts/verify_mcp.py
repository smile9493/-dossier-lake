#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_mcp.py — 对已部署的 MCP 端点做鉴权与协议自检（仅标准库）。

用法：
  py -3 scripts/verify_mcp.py --url http://127.0.0.1:8790/mcp --token <token>
  py -3 scripts/verify_mcp.py --url https://mcp.example.com/mcp --token <token> --query 宁波银行

检查项：
  1. 无 token initialize → 期望 401（对公网部署这是硬性要求；内网可用 --allow-anon 放宽）
  2. 带 token initialize → 期望返回 serverInfo，并拿到 Mcp-Session-Id
  3. tools/list → 期望包含 search / get_company
  4. --query 时再调 search，打印 top1 块
退出码：全部通过=0，任一失败=1。
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROTO_VERSIONS = ["2025-06-18", "2025-03-26", "2024-11-05"]


def post(url: str, payload: dict, token: str = "", session: str = "", proto: str = ""):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json, text/event-stream")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    if session:
        req.add_header("Mcp-Session-Id", session)
    if proto:
        req.add_header("MCP-Protocol-Version", proto)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace"), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), e.headers
    except Exception as e:
        return 0, f"{type(e).__name__}: {e}", {}


def parse_body(body: str) -> dict | None:
    body = body.strip()
    if not body:
        return None
    if body.startswith("{"):
        try:
            return json.loads(body)
        except Exception:
            return None
    data_lines = [ln[5:].strip() for ln in body.splitlines() if ln.startswith("data:")]
    for chunk in reversed(data_lines):
        try:
            return json.loads(chunk)
        except Exception:
            continue
    return None


def rpc(url: str, payload: dict, token="", session="", proto=""):
    status, body, headers = post(url, payload, token, session, proto)
    return status, parse_body(body), body, headers


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="MCP 端点，例如 https://host/mcp")
    ap.add_argument("--token", default="", help="Bearer token（MCP_AUTH_TOKENS 中的值）")
    ap.add_argument("--query", default="", help="可选：额外跑一次 search 验证")
    ap.add_argument("--allow-anon", action="store_true", help="允许目标未开鉴权（内网自检用）")
    args = ap.parse_args()

    ok = True

    status, _, _, _ = rpc(args.url, {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                                     "params": {"protocolVersion": PROTO_VERSIONS[0],
                                                "capabilities": {},
                                                "clientInfo": {"name": "verify-mcp", "version": "0.1"}}})
    if status == 401:
        print("[PASS] 无 token 被拒绝 (401)")
    elif args.allow_anon:
        print(f"[WARN] 无 token 未被拒绝 (HTTP {status})，已按 --allow-anon 放行")
    else:
        print(f"[FAIL] 无 token 未被拒绝 (HTTP {status})：对外部署必须先启用 MCP_AUTH_TOKENS")
        ok = False

    if not args.token:
        print("[FAIL] 未提供 --token，无法继续握手检查")
        return 1

    result = None
    status = 0
    headers = {}
    for pv in PROTO_VERSIONS:
        status, body, _, headers = rpc(args.url, {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                                                  "params": {"protocolVersion": pv,
                                                             "capabilities": {},
                                                             "clientInfo": {"name": "verify-mcp", "version": "0.1"}}},
                                       token=args.token)
        if status == 200 and body and "result" in body:
            result = body["result"]
            proto = pv
            break
    if result is None:
        print(f"[FAIL] initialize 失败 (HTTP {status})")
        return 1
    sid = headers.get("Mcp-Session-Id", "")
    server = (result.get("serverInfo") or {}).get("name", "?")
    print(f"[PASS] initialize 成功：server={server} protocol={result.get('protocolVersion', proto)} session={bool(sid)}")

    rpc(args.url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, token=args.token,
        session=sid, proto=proto)
    status, body, _, _ = rpc(args.url, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                             token=args.token, session=sid, proto=proto)
    tools = [t.get("name") for t in ((body or {}).get("result") or {}).get("tools", [])]
    need = {"search", "get_company", "get_entity"}
    if status == 200 and need <= set(tools):
        print(f"[PASS] tools/list：{len(tools)} 个工具 {sorted(tools)}")
    else:
        print(f"[FAIL] tools/list 异常 (HTTP {status}) tools={tools}")
        ok = False

    if args.query:
        status, body, _, _ = rpc(args.url, {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                            "params": {"name": "search",
                                                       "arguments": {"query": args.query, "k": 3}}},
                                 token=args.token, session=sid, proto=proto)
        content = ((body or {}).get("result") or {}).get("content") or []
        if status == 200 and content:
            text = content[0].get("text", "")
            try:
                data = json.loads(text)
                top = (data.get("results") or [{}])[0]
                print(f"[PASS] search「{args.query}」top1={top.get('chunk_id')} ({top.get('company_code')})")
            except Exception:
                print(f"[PASS] search 返回 {len(text)} 字符")
        else:
            print(f"[FAIL] search 调用失败 (HTTP {status})")
            ok = False

    print("RESULT:", "ALL PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
