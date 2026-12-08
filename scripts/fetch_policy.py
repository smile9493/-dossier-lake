#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fetch_policy.py — 发改委政策文件抓取（静态页，无登录墙）。

链路：列表页(/xxgk/zcfb/{tz|fzggwl|ghxwj|gg|ghwb}/) → 文章页 → 附件PDF → pypdf解析正文。
用法：
  py -3 scripts/fetch_policy.py --source ndrc --keyword 电力 --out data/mine/policy/ndrc.json
  py -3 scripts/fetch_policy.py --source ndrc --all --limit 20 --out data/mine/policy/ndrc.json
"""
from __future__ import annotations
import argparse, json, re, sys, urllib.request
from pathlib import Path
from urllib.parse import urljoin

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
BASE = "https://www.ndrc.gov.cn/xxgk"
LISTS = {
    "tz": "通知",
    "fzggwl": "发展改革委令",
    "ghxwj": "规范性文件",
    "gg": "公告",
    "ghwb": "规划文本",
}


def fetch(url: str, binary: bool = False) -> bytes | str:
    req = urllib.request.Request(url, headers=UA)
    data = urllib.request.urlopen(req, timeout=60).read()
    if binary:
        return data
    return data.decode("utf-8", errors="ignore")


def parse_list(category: str) -> list[dict]:
    """列表页 → [{title, url, date}]。链接形如 ./tz/202612/t20261201_1409184.html"""
    html = fetch(f"{BASE}/zcfb/{category}/")
    items = []
    # <a href="./tz/202612/t....html" title="...">标题</a> ... 日期 YYYY/MM/DD
    for m in re.finditer(
        r'<a[^>]+href="\./(\d{6})/(t\d+_\d+\.html)"[^>]*title="([^"]+)"',
        html,
    ):
        ym, fname, title = m.group(1), m.group(2), m.group(3)
        date = f"{ym[:4]}-{ym[4:]}-01"
        items.append({"title": title, "url": f"{BASE}/zcfb/{category}/{ym}/{fname}", "date": date})
    return items


def parse_article(url: str) -> dict:
    """文章页 → {title, doc_no, date, source, pdf_url}"""
    html = fetch(url)
    title = re.search(r"<title>(.+?)</title>", html).group(1).split("-")[0].strip()
    date = re.search(r"发布时间：(\d{4}/\d{2}/\d{2})", html)
    doc_no = re.search(r"〔\d{4}〕\d+号", html)
    pdf = re.search(r'href="(\./P\d+\.pdf)"', html)
    source = re.search(r"来源：(\S+?)\s*<", html)
    return {
        "title": title,
        "date": date.group(1).replace("/", "-") if date else "",
        "doc_no": doc_no.group(0) if doc_no else "",
        "source": source.group(1) if source else "国家发展改革委",
        "pdf_url": (urljoin(url, pdf.group(1))) if pdf else "",
        "page_url": url,
    }


def parse_pdf(pdf_url: str) -> str:
    """附件 PDF → 正文文本（pypdf，与 cninfo 同款）"""
    try:
        import io, pypdf
    except ImportError:
        return ""
    data = fetch(pdf_url, binary=True)
    reader = pypdf.PdfReader(io.BytesIO(data))
    return "\n".join((p.extract_text() or "") for p in reader.pages)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="ndrc", choices=["ndrc"])
    ap.add_argument("--keyword", default="", help="标题关键词过滤（逗号分隔多个）")
    ap.add_argument("--all", action="store_true", help="不限关键词")
    ap.add_argument("--limit", type=int, default=30, help="最多抓正文篇数")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    kws = [k.strip() for k in args.keyword.split(",") if k.strip()] if args.keyword else []
    out, seen, fetched = [], set(), 0
    for cat, cat_name in LISTS.items():
        for it in parse_list(cat):
            if it["url"] in seen:
                continue
            seen.add(it["url"])
            if kws and not any(k in it["title"] for k in kws):
                continue
            art = parse_article(it["url"])
            art["category"] = cat_name
            art["text"] = parse_pdf(art["pdf_url"])[:6000] if art["pdf_url"] and fetched < args.limit else ""
            if art["text"]:
                fetched += 1
            out.append(art)
            print(f"[OK] {art['date']} {art['title'][:36]}", flush=True)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"POLICY_FETCH {len(out)} items ({fetched} with text) -> {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
