#!/usr/bin/env python3
"""拉取最新的中转站公开数据，覆盖 data/source-data.json。

优先直接读取上游 awesome-ai-api 快照，失败时回退到 apizhongzhuan.github.io。
会先校验返回内容是合法 JSON 且包含足够多的 sites 记录，避免临时故障冲坏本地缓存。

用法: python3 scripts/fetch_source.py
"""
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_URLS = [
    "https://raw.githubusercontent.com/hvoyai/awesome-ai-api/main/data.json",
    "https://apizhongzhuan.github.io/data.json",
]
OUT = ROOT / "data" / "source-data.json"
MIN_SITES = 100


def fetch(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; aituijian-directory-bot/1.0)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def main():
    last_err = None
    data = None
    used_url = None
    for url in SOURCE_URLS:
        try:
            raw_text = fetch(url)
            parsed = json.loads(raw_text)
            sites = parsed.get("sites")
            if not isinstance(sites, list) or len(sites) < MIN_SITES:
                raise ValueError(f"sites 数量不足 ({len(sites) if isinstance(sites, list) else 'N/A'})")
            data = parsed
            used_url = url
            break
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            print(f"拉取 {url} 失败: {exc}")

    if data is None:
        print(f"所有数据源均失败: {last_err}")
        sys.exit(1)

    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"抓取成功（{used_url}），共 {len(data['sites'])} 条记录，更新日期 {data.get('updatedDate')} -> {OUT}")


if __name__ == "__main__":
    main()
