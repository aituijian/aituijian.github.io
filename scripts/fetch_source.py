#!/usr/bin/env python3
"""使用 EXPORT_DATA_API_KEY 同步禾维 AI 站点目录，失败时保留原快照。"""
import json
import os
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path

SOURCE = "https://www.hvoyai.com/api/exports/v1/relay-sites"
OUT = Path(__file__).resolve().parent.parent / "data" / "source-data.json"
MIN_SITES = 100
MAX_BYTES = 16_000_000


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(key):
    key = key.strip()
    if not key:
        raise ValueError("Missing EXPORT_DATA_API_KEY")
    try:
        req = urllib.request.Request(SOURCE, headers={
            "Accept": "application/json",
            "User-Agent": "aituijian-directory-bot/1.0 (+https://aituijian.github.io/)",
        })
        req.add_unredirected_header("Authorization", f"Bearer {key}")
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=30) as resp:
            if resp.status != 200:
                raise ValueError()
            body = resp.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES or key.encode() in body:
            raise ValueError()
        data = json.loads(body.decode("utf-8"))
        sites = data["sites"]
        if not isinstance(sites, list) or len(sites) < MIN_SITES:
            raise ValueError()
        if not all(isinstance(s, dict) and s.get("name") and s.get("url") for s in sites):
            raise ValueError()
        date.fromisoformat(data["updatedDate"])
        datetime.fromisoformat(data["generatedAt"].replace("Z", "+00:00"))
        return data
    except urllib.error.HTTPError as error:
        raise ValueError(f"Directory export failed (HTTP {error.code})") from None
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        raise ValueError("Directory export failed or invalid snapshot") from None


def main():
    data = fetch(os.environ.get("EXPORT_DATA_API_KEY", ""))
    if OUT.exists():
        current = json.loads(OUT.read_text(encoding="utf-8"))
        if data["updatedDate"] < current.get("updatedDate", "") or data["generatedAt"] < current.get("generatedAt", ""):
            raise ValueError("拒绝旧快照")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUT.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(OUT)
    print(f"已同步 {len(data['sites'])} 条记录，更新日期 {data['updatedDate']}")


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error)) from None
