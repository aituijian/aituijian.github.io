#!/usr/bin/env python3
"""重新生成 sitemap.xml：扫描实际生成的 index.html，lastmod 取当天。

用法: python3 scripts/update_sitemap.py
"""
import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sitemap.xml"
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
    yield "/", "weekly", "0.9"
    if (ROOT / "stations" / "index.html").exists():
        yield "/stations/", "daily", "1.0"
    if (ROOT / "guides" / "index.html").exists():
        yield "/guides/", "monthly", "0.8"
    for page in sorted((ROOT / "guides").glob("*/index.html")):
        yield f"/guides/{page.parent.name}/", "monthly", "0.7"


def main():
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    entries = "\n".join(
        ENTRY.format(loc=f"{SITE_URL}{path}", today=today, change=change, priority=priority)
        for path, change, priority in urls()
    )
    OUT.write_text(TEMPLATE.format(entries=entries), encoding="utf-8")
    print(f"sitemap.xml 已更新，{len(list(urls()))} 个地址，lastmod = {today}")


if __name__ == "__main__":
    main()
