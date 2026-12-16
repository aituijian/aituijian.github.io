#!/usr/bin/env python3
"""将 sitemap.xml 中的全部规范 URL 提交至 Bing IndexNow。

用法: python3 scripts/submit_indexnow.py
"""
import json
import sys
import urllib.request
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
HOST = "aituijian.github.io"
ORIGIN = f"https://{HOST}"
KEY = "cafcd1c9e7af3c17dac75bebc74b9822"
KEY_LOCATION = f"{ORIGIN}/{KEY}.txt"


def load_sitemap_urls():
    # Deployments do not write generated files back into the checkout.
    with urllib.request.urlopen(f"{ORIGIN}/sitemap.xml", timeout=30) as response:
        tree = ElementTree.parse(response)
    urls = [loc.text.strip() for loc in tree.findall("{*}url/{*}loc") if loc.text]
    if not urls or not all(u.startswith(f"{ORIGIN}/") for u in urls):
        raise ValueError("sitemap.xml 中缺少合法的规范 URL")
    return urls


def main():
    key_file = (ROOT / f"{KEY}.txt").read_text(encoding="utf-8").strip()
    if key_file != KEY:
        raise ValueError("本地 IndexNow key 文件内容不匹配")
    urls = load_sitemap_urls()
    payload = json.dumps(
        {"host": HOST, "key": KEY, "keyLocation": KEY_LOCATION, "urlList": urls}
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=payload,
        method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        status = resp.status
        if status not in (200, 202):
            raise RuntimeError(f"IndexNow 返回异常状态码 HTTP {status}")
        print(f"IndexNow HTTP {status}: 已为 {HOST} 提交 {len(urls)} 个 URL")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"IndexNow 提交失败: {exc}", file=sys.stderr)
        sys.exit(1)
