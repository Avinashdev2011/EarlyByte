#!/usr/bin/env python3
"""Submit all URLs from dist/sitemap.xml to IndexNow for instant Bing/Yandex/DuckDuckGo indexing."""

import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HOST = "earlybyte.pages.dev"
KEY = "e4b7c9d2a1f8403e9b5c6d7a8f1e2b3c"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"
SITEMAP_PATH = Path(__file__).resolve().parent.parent / "dist" / "sitemap.xml"


def main() -> int:
    if not SITEMAP_PATH.exists():
        print(f"Sitemap not found at {SITEMAP_PATH}. Run 'npm run build' first.", file=sys.stderr)
        return 1

    tree = ET.parse(SITEMAP_PATH)
    root = tree.getroot()
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [loc.text.strip() for loc in root.findall("sm:url/sm:loc", ns) if loc.text]

    if not urls:
        print("No URLs found in sitemap.xml", file=sys.stderr)
        return 1

    payload = json.dumps(
        {
            "host": HOST,
            "key": KEY,
            "keyLocation": KEY_LOCATION,
            "urlList": urls,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=payload,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            print(f"IndexNow submitted {len(urls)} URLs -> HTTP {resp.status}")
            return 0
    except Exception as exc:
        print(f"IndexNow submission failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
