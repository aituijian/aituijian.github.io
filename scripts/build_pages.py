#!/usr/bin/env python3
"""Build a clean Pages tree; neither the checkout nor API inputs are publishable."""
import re
import shutil
import subprocess
from pathlib import Path
from xml.etree import ElementTree

import build_guides
import build_stations
import submit_indexnow
import update_sitemap

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
STATIC = {
    ".nojekyll", "robots.txt", "BingSiteAuth.xml", "ByteDanceVerify.html",
    f"{submit_indexnow.KEY}.txt", "assets/favicon.svg", "assets/style.css",
    *(f"{slug}/index.html" for slug, _ in build_guides.PAGES),
}
EXPECTED = STATIC | {"index.html", "stations/index.html", "sitemap.xml", "llms.txt"}


def check_tracked(files=None):
    if files is None:
        files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT, text=True).split("\0")
    for name in files:
        if re.search(r"(^|/)(data|dist)(/|$)|\.(json[5l]?|ndjson)(\.|$)", name, re.I):
            raise ValueError(f"不允许跟踪数据快照或构建产物：{name}")


def verify_tree(directory, expected=EXPECTED):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("无效的发布目录")
    directories = {str(parent) for name in expected for parent in Path(name).parents}
    found = set()
    for entry in directory.rglob("*"):
        name = entry.relative_to(directory).as_posix()
        if not entry.is_symlink() and entry.is_dir() and name in directories:
            continue
        if entry.is_symlink() or not entry.is_file() or entry.stat().st_nlink != 1 or name not in expected:
            raise ValueError(f"不允许发布：{name}")
        text = entry.read_text(encoding="utf-8")
        if re.search(r'^\s*[\[{]|"(?:sites|stations|generatedAt|updatedDate|sourceUpdatedDate)"\s*:', text):
            raise ValueError(f"疑似数据快照：{name}")
        found.add(name)
    if found != expected:
        raise ValueError(f"缺少发布文件：{expected - found}")


def verify_pages():
    verify_tree(DIST)
    urls = set()
    for name in EXPECTED:
        if not name.endswith("index.html"):
            continue
        url = f"{update_sitemap.SITE_URL}/{name.removesuffix('index.html')}"
        html = (DIST / name).read_text(encoding="utf-8")
        if f'<link rel="canonical" href="{url}">' not in html:
            raise ValueError(f"规范地址错误：{name}")
        urls.add(url)
    sitemap = ElementTree.parse(DIST / "sitemap.xml")
    locations = [node.text for node in sitemap.findall("{*}url/{*}loc")]
    if set(locations) != urls or len(locations) != len(urls):
        raise ValueError("sitemap 与实际页面不一致")
    stations = (DIST / "stations/index.html").read_text(encoding="utf-8")
    home = (DIST / "index.html").read_text(encoding="utf-8")
    if stations.count('class="station-card"') != build_stations.TOP_N or 'id="station-search"' not in stations:
        raise ValueError("榜单或搜索缺失")
    if home.count('class="pick-card"') != 12:
        raise ValueError("首页精选卡片缺失")
    print(f"已核验 {len(EXPECTED)} 个发布文件、{len(urls)} 个规范地址")


def main():
    check_tracked()
    if DIST.exists():
        shutil.rmtree(DIST)
    for name in sorted(STATIC):
        source = ROOT / name
        if source.is_symlink() or not source.is_file() or source.resolve() != source:
            raise ValueError(f"无效的静态源文件：{name}")
        target = DIST / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    build_stations.main()
    update_sitemap.main()
    verify_pages()


if __name__ == "__main__":
    main()
