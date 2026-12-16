#!/usr/bin/env python3
"""重新生成 sitemap.xml 和 llms.txt：扫描实际生成的 index.html，lastmod 取当天。

用法: python3 scripts/update_sitemap.py
"""
import datetime
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "dist"
OUT = ROOT / "sitemap.xml"
LLMS_OUT = ROOT / "llms.txt"
SITE_URL = "https://aituijian.github.io"

TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""
ENTRY = """  <url>
    <loc>{loc}</loc>
    <lastmod>{today}</lastmod>
    <changefreq>{change}</changefreq>
    <priority>{priority}</priority>
  </url>"""


def urls():
    """Yield (path, changefreq, priority) for every generated page."""
    yield "/", "weekly", "1.0"
    if (ROOT / "stations" / "index.html").exists():
        yield "/stations/", "daily", "0.9"
    if (ROOT / "guides" / "index.html").exists():
        yield "/guides/", "weekly", "0.9"
    for page in sorted((ROOT / "guides").glob("*/index.html")):
        yield f"/guides/{page.parent.name}/", "monthly", "0.8"


def extract_title(html_path: Path) -> str:
    text = html_path.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"<title>(.*?)</title>", text, re.S)
    return m.group(1).strip() if m else html_path.parent.name


def write_llms_txt(today: str):
    guides = sorted((ROOT / "guides").glob("*/index.html"))
    guide_lines = "\n".join(
        f"- [{extract_title(p)}]({SITE_URL}/guides/{p.parent.name}/)"
        for p in guides
    )
    content = f"""# 中转站科普（aituijian.github.io）

> AI API 中转站架构科普（newapi / sub2api / CPA）、避坑指南、17 篇主流编程工具接入与报错排查手册，以及 200 家中转站参考榜（更新于 {today}）。

## 核心入口
- [首页：AI 中转站是什么？三类程序区别与五条避坑标准]({SITE_URL}/)
- [接入与排错指南总览：17 篇实操配置与报错排查]({SITE_URL}/guides/)
- [AI API 中转站推荐榜 Top 200]({SITE_URL}/stations/)

## 工具接入与报错排查手册（{len(guides)} 篇）
{guide_lines}
"""
    LLMS_OUT.write_text(content, encoding="utf-8")


def main():
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    url_list = list(urls())
    entries = "\n".join(
        ENTRY.format(loc=f"{SITE_URL}{path}", today=today, change=change, priority=priority)
        for path, change, priority in url_list
    )
    OUT.write_text(TEMPLATE.format(entries=entries), encoding="utf-8")
    write_llms_txt(today)
    print(f"sitemap.xml 与 llms.txt 已更新，共 {len(url_list)} 个地址，lastmod = {today}")


if __name__ == "__main__":
    main()
