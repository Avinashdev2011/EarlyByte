#!/usr/bin/env python3
"""Automated Google News / RSS / Atom tech news collector for EarlyByte (Astro).

Fetches curated feeds from scripts/feeds.json, deduplicates against
scripts/seen_items.json, and writes clean Markdown briefs to src/content/news/.
Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
FEEDS_FILE = ROOT_DIR / "scripts" / "feeds.json"
SEEN_FILE = ROOT_DIR / "scripts" / "seen_items.json"
NEWS_DIR = ROOT_DIR / "src" / "content" / "news"

USER_AGENT = "EarlyByteNewsBot/1.0 (+https://earlybyte.pages.dev)"


def extract_image_from_item(item: ET.Element, raw_desc: str) -> str:
    """Extract a unique image URL from RSS media tags or description HTML, if present."""
    for child in item:
        tag = child.tag.lower()
        if tag.endswith("content") or tag.endswith("thumbnail"):
            url = child.attrib.get("url", "").strip()
            if url.startswith("http"):
                return url
        if tag == "enclosure" and child.attrib.get("type", "").startswith("image/"):
            url = child.attrib.get("url", "").strip()
            if url.startswith("http"):
                return url
    match = re.search(r'<img[^>]+src=["\'](https?://[^"\']+)["\']', raw_desc, re.IGNORECASE)
    if match:
        return match.group(1)
    return ""


def strip_html(raw: str) -> str:
    """Remove HTML tags and collapse whitespace."""
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def slugify(text: str, max_len: int = 64) -> str:
    """Create a URL-safe, SEO-friendly slug."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len].rstrip("-")
    return cleaned or "tech-update"


def yaml_escape(value: str) -> str:
    """Escape double quotes and backslashes for YAML frontmatter."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def parse_date(raw: str | None) -> datetime:
    """Parse RFC 2822 or ISO 8601 dates, falling back to UTC now."""
    if not raw:
        return datetime.now(timezone.utc)
    raw = raw.strip()
    try:
        dt = parsedate_to_datetime(raw)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        pass
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return datetime.now(timezone.utc)


def fetch_xml(url: str, timeout: int = 15) -> ET.Element | None:
    """Download and parse an XML RSS/Atom feed."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
        return ET.fromstring(data)
    except (urllib.error.URLError, ET.ParseError, TimeoutError) as exc:
        print(f"[WARN] Failed to fetch {url}: {exc}", file=sys.stderr)
        return None


def clean_google_news_title(title: str, publisher: str) -> str:
    """Strip trailing ' - Publisher' suffix added by Google News."""
    if publisher and title.endswith(f" - {publisher}"):
        return title[: -(len(publisher) + 3)].strip()
    return title


def extract_entries(root: ET.Element, default_source: str) -> list[dict[str, str]]:
    """Extract normalized entries from RSS 2.0 (including Google News) or Atom feeds."""
    entries: list[dict[str, str]] = []

    # RSS 2.0
    for item in root.findall("./channel/item"):
        raw_title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        raw_desc = item.findtext("description") or ""
        desc = strip_html(raw_desc)
        pub = item.findtext("pubDate") or ""
        source_el = item.find("source")
        publisher = (source_el.text or "").strip() if source_el is not None and source_el.text else ""
        title = clean_google_news_title(raw_title, publisher)
        source_name = publisher or default_source
        image_url = extract_image_from_item(item, raw_desc)

        if title and link:
            entries.append(
                {
                    "title": title,
                    "link": link,
                    "summary": desc,
                    "pubDate": pub,
                    "sourceName": source_name,
                    "image": image_url,
                }
            )

    if entries:
        return entries

    # Atom
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    for entry in root.findall("./atom:entry", ns) or root.findall("./entry"):
        title = (entry.findtext("atom:title", namespaces=ns) or entry.findtext("title") or "").strip()
        link_el = entry.find("atom:link[@rel='alternate']", ns) or entry.find("atom:link", ns) or entry.find("link")
        link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
        summary = strip_html(
            entry.findtext("atom:summary", namespaces=ns)
            or entry.findtext("atom:content", namespaces=ns)
            or entry.findtext("summary")
            or ""
        )
        pub = entry.findtext("atom:updated", namespaces=ns) or entry.findtext("updated") or ""
        if title and link:
            entries.append(
                {
                    "title": title,
                    "link": link,
                    "summary": summary,
                    "pubDate": pub,
                    "sourceName": default_source,
                }
            )

    return entries


def load_seen() -> set[str]:
    if not SEEN_FILE.exists():
        return set()
    try:
        data = json.loads(SEEN_FILE.read_text(encoding="utf-8"))
        return set(data.get("seen", []))
    except Exception:
        return set()


def save_seen(seen: set[str]) -> None:
    SEEN_FILE.write_text(json.dumps({"seen": sorted(seen)}, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch tech news feeds into Astro Markdown posts.")
    parser.add_argument("--limit", type=int, default=2, help="Max new items per feed (default: 2).")
    parser.add_argument("--publish", action="store_true", help="Set draft: false instead of draft: true.")
    args = parser.parse_args()

    if not FEEDS_FILE.exists():
        print(f"[ERROR] Missing {FEEDS_FILE}", file=sys.stderr)
        return 1

    feeds = json.loads(FEEDS_FILE.read_text(encoding="utf-8")).get("feeds", [])
    seen = load_seen()
    NEWS_DIR.mkdir(parents=True, exist_ok=True)

    created = 0
    for feed in feeds:
        feed_name = feed["name"]
        url = feed["url"]
        category = feed.get("category", "devtools")

        root = fetch_xml(url)
        if root is None:
            continue

        items = extract_entries(root, feed_name)
        added_for_feed = 0

        for item in items:
            if added_for_feed >= args.limit:
                break

            item_hash = hashlib.sha256(item["link"].encode("utf-8")).hexdigest()[:16]
            if item_hash in seen:
                continue

            dt = parse_date(item["pubDate"])
            date_prefix = dt.strftime("%Y-%m-%d")
            slug = f"{date_prefix}-{slugify(item['title'])}-{item_hash[:6]}"
            out_path = NEWS_DIR / f"{slug}.md"

            raw_summary = item["summary"]
            # Google News RSS descriptions often repeat the title + publisher; provide a clean editorial summary if identical
            if not raw_summary or raw_summary.lower().startswith(item["title"].lower()[:30]):
                summary = (
                    f"Latest coverage reported by {item['sourceName']}: {item['title']}. "
                    f"Read the key highlights and primary report below."
                )
            else:
                summary = raw_summary[:220].rstrip()
                if len(raw_summary) > 220:
                    summary += "..."

            draft_flag = "false" if args.publish else "true"
            image_lines = ""
            if item.get("image"):
                image_lines = (
                    f'image: "{yaml_escape(item["image"])}"\n'
                    f'imageAlt: "{yaml_escape(item["title"])}"\n'
                )
            md = (
                f"---\n"
                f'title: "{yaml_escape(item["title"])}"\n'
                f'description: "{yaml_escape(summary)}"\n'
                f"pubDate: {dt.strftime('%Y-%m-%dT%H:%M:%SZ')}\n"
                f'category: "{category}"\n'
                f'tags: ["{category}", "tech-news", "google-news"]\n'
                f'author: "EarlyByte Editorial"\n'
                f"{image_lines}"
                f'sourceName: "{yaml_escape(item["sourceName"])}"\n'
                f'sourceUrl: "{yaml_escape(item["link"])}"\n'
                f"featured: false\n"
                f"draft: {draft_flag}\n"
                f"---\n\n"
                f"{summary}\n\n"
                f"## Key Highlights\n\n"
                f"- **Topic:** {item['title']}\n"
                f"- **Reported By:** {item['sourceName']}\n"
                f"- **Category:** {category.upper()}\n\n"
                f"Review the primary source link below for the full announcement and technical details.\n"
            )

            out_path.write_text(md, encoding="utf-8")
            seen.add(item_hash)
            added_for_feed += 1
            created += 1
            print(f"[OK] Created {out_path.name} (draft={draft_flag})")

    save_seen(seen)
    print(f"Done. Created {created} new post(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
