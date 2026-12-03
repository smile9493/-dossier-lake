#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""embed_client.py — TEI(Rust) embedding/rerank 的 Python 调用封装。

设计要点（对应 DESIGN.md §3.3 / §3.4）：
- 只依赖标准库 urllib（不引 requests/torch），ETL 随处可跑。
- query 与 passage 前缀不对称：query 加指令前缀，passage 不加。
- 批量 + 重试 + 尺寸校验；单条失败不拖垮整批（分批降级）。
- 返回的向量是纯 list[float]，由调用方写 DuckDB FLOAT[dim]。

用法：
    from embed_client import EmbedClient, RerankClient
    ec = EmbedClient()                       # 默认 http://127.0.0.1:8080
    vecs = ec.embed_passages(["利润几乎来自投资收益", ...])
    qv   = ec.embed_query("哪些公司利润靠投资？")
    rc = RerankClient()                      # 默认 http://127.0.0.1:8081
    hits = rc.rerank("利润靠投资", docs, top_n=5)

环境变量：
    TEI_EMBED_URL   默认 http://127.0.0.1:8080
    TEI_RERANK_URL  默认 http://127.0.0.1:8081
    TEI_MODEL       默认 BAAI/bge-m3（TEI 多模型时用于 routing，可留空）
    TEI_TIMEOUT     默认 60（秒）
"""
from __future__ import annotations

import json
import os
import time
import urllib.request
import urllib.error

DEFAULT_EMBED_URL = os.environ.get("TEI_EMBED_URL", "http://127.0.0.1:8080").rstrip("/")
DEFAULT_RERANK_URL = os.environ.get("TEI_RERANK_URL", "http://127.0.0.1:8081").rstrip("/")
DEFAULT_MODEL = os.environ.get("TEI_MODEL", "BAAI/bge-m3")
DEFAULT_TIMEOUT = float(os.environ.get("TEI_TIMEOUT", "60"))

# bge 中文系查询指令前缀（passage 不加）。换模型时按模型文档调整。
QUERY_INSTRUCTION = "为这个句子生成表示以用于检索相关文章："


class TeiError(RuntimeError):
    pass


def _post_json(url: str, payload: dict, timeout: float) -> dict:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        raise TeiError(f"HTTP {e.code} {url}: {body}") from e
    except (urllib.error.URLError, TimeoutError) as e:
        raise TeiError(f"连接失败 {url}: {e}") from e


class EmbedClient:
    def __init__(self, base_url: str = DEFAULT_EMBED_URL, model: str = DEFAULT_MODEL,
                 timeout: float = DEFAULT_TIMEOUT, batch_size: int = 32,
                 retries: int = 3, dim: int | None = 1024):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.batch_size = max(1, batch_size)
        self.retries = max(1, retries)
        self.dim = dim

    # ---- low level ----
    def _embed_batch(self, texts: list[str]) -> list[list[float]]:
        # TEI 原生 /embed：{"inputs":[...]} → [[...],[...]]；兼容单条字符串
        payload = {"inputs": texts, "truncate": True}
        last_err = None
        for attempt in range(self.retries):
            try:
                resp = _post_json(f"{self.base_url}/embed", payload, self.timeout)
                # 原生返回 [[...],[...]]；单条文本可能返回 [[...]] 或 [...]
                if isinstance(resp, list):
                    if resp and isinstance(resp[0], (int, float)):
                        vecs = [resp]              # 单条 → [[...]]
                    else:
                        vecs = resp
                else:
                    vecs = None
                if vecs is None or len(vecs) != len(texts):
                    raise TeiError(f"返回条数不符: 期望 {len(texts)} 实际 {0 if not vecs else len(vecs)}")
                if self.dim is not None:
                    for v in vecs:
                        if len(v) != self.dim:
                            raise TeiError(f"维度不符: 期望 {self.dim} 实际 {len(v)}")
                return vecs
            except TeiError as e:
                last_err = e
                if attempt < self.retries - 1:
                    time.sleep(1.5 * (attempt + 1))
        raise TeiError(f"embed 失败（{self.retries} 次重试）: {last_err}")

    def embed(self, texts: list[str]) -> list[list[float]]:
        """批量 embed，内部按 batch_size 切分。任一批彻底失败即抛错（绝不静默返回零向量）。"""
        out: list[list[float]] = []
        failures: list[int] = []
        for i in range(0, len(texts), self.batch_size):
            chunk = texts[i:i + self.batch_size]
            try:
                out.extend(self._embed_batch(chunk))
            except TeiError:
                # 降级：二分到单条定位坏样本；坏样本记下标，最后统一报错
                for j, t in enumerate(chunk):
                    try:
                        out.extend(self._embed_batch([t]))
                    except TeiError:
                        failures.append(i + j)
                        out.append([0.0] * (self.dim or 0))
        if failures:
            raise TeiError(
                f"embed 有 {len(failures)} 条失败（下标 {failures[:10]}"
                f"{'...' if len(failures) > 10 else ''}）；已中止，避免写入零向量"
            )
        return out

    # ---- semantic helpers ----
    def embed_passages(self, texts: list[str]) -> list[list[float]]:
        """入库文本：不加指令前缀。"""
        return self.embed(texts)

    def embed_query(self, query: str) -> list[float]:
        """检索查询：加指令前缀（仅 bge 中文系；换模型改 QUERY_INSTRUCTION）。"""
        prefix = QUERY_INSTRUCTION if self.model and "bge" in self.model.lower() else ""
        return self._embed_batch([prefix + query])[0]

    def health(self) -> dict:
        try:
            with urllib.request.urlopen(f"{self.base_url}/health", timeout=5) as r:
                return {"ok": r.status == 200, "status": r.status}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": str(e)}


class RerankClient:
    def __init__(self, base_url: str = DEFAULT_RERANK_URL, model: str | None = None,
                 timeout: float = DEFAULT_TIMEOUT, retries: int = 3):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.retries = max(1, retries)

    def rerank(self, query: str, documents: list[str], top_n: int | None = None,
               return_documents: bool = False) -> list[dict]:
        """返回 [{"index":i, "score":s}]，按 score 降序（TEI 原生 /rerank）。"""
        payload = {"query": query, "texts": documents, "raw_scores": False}
        if self.model:
            payload["model"] = self.model
        if top_n:
            payload["top_n"] = top_n
        if return_documents:
            payload["return_text"] = True
        last_err = None
        for attempt in range(self.retries):
            try:
                resp = _post_json(f"{self.base_url}/rerank", payload, self.timeout)
                # TEI 原生返回 list[{"index","score"}]；部分版本 {"results":[...]}
                out = resp.get("results", []) if isinstance(resp, dict) else resp
                # TEI 1.8 的 top_n 字段可能被忽略，客户端兜底截断
                if top_n:
                    out = out[:top_n]
                return out
            except TeiError as e:
                last_err = e
                if attempt < self.retries - 1:
                    time.sleep(1.5 * (attempt + 1))
        raise TeiError(f"rerank 失败（{self.retries} 次重试）: {last_err}")

    def health(self) -> dict:
        try:
            with urllib.request.urlopen(f"{self.base_url}/health", timeout=5) as r:
                return {"ok": r.status == 200, "status": r.status}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": str(e)}


def _demo():
    """冒烟：服务未起时会打印连接失败提示，不抛异常。"""
    ec, rc = EmbedClient(), RerankClient()
    print("embed health:", ec.health())
    print("rerank health:", rc.health())
    try:
        vs = ec.embed_passages(["利润几乎全部来自投资收益而非服装", "白酒龙头高毛利"])
        print("embed ok, dims:", [len(v) for v in vs])
        hits = rc.rerank("利润靠投资", ["利润几乎全部来自投资收益", "白酒高毛利"], top_n=2)
        print("rerank:", hits)
    except TeiError as e:
        print("TEI 未就绪（先按 DESIGN §3.3 起服务）:", e)


if __name__ == "__main__":
    _demo()
