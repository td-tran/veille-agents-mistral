import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
VEILLE_DIR = ROOT / "veille"

USER_AGENT = "veille-agents-mistral/1.0"


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def strip_html(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    return unescape(re.sub(r"\s+", " ", text)).strip()


def parse_date(value):
    if not value:
        return None
    try:
        return parsedate_to_datetime(value).astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError):
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(value.replace("Z", "+0000"), fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc).isoformat()
        except ValueError:
            continue
    return None


def make_item(title, link, source, published, summary):
    return {
        "title": title,
        "link": link,
        "source": source,
        "published": published,
        "summary": summary,
    }


def parse_feed(xml_bytes, source):
    items = []
    root = ET.fromstring(xml_bytes)
    for item in root.findall("./channel/item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        published = parse_date(item.findtext("pubDate"))
        summary = strip_html(item.findtext("description") or "")
        if title and link:
            items.append(make_item(title, link, source, published, summary))
    ns = "{http://www.w3.org/2005/Atom}"
    for entry in root.findall(f"{ns}entry"):
        title = (entry.findtext(f"{ns}title") or "").strip()
        link_el = entry.find(f"{ns}link")
        link = link_el.get("href", "") if link_el is not None else ""
        published = parse_date(
            entry.findtext(f"{ns}published") or entry.findtext(f"{ns}updated")
        )
        summary = strip_html(
            entry.findtext(f"{ns}summary") or entry.findtext(f"{ns}content") or ""
        )
        if title and link:
            items.append(make_item(title, link, source, published, summary))
    return items


def collect(feeds, topic, limit=30):
    all_items = []
    errors = []
    for name, url in feeds:
        try:
            items = parse_feed(fetch(url), name)
            all_items.extend(items)
            print(f"[{topic}] {name}: {len(items)} articles")
        except Exception as exc:
            errors.append(f"{name}: {exc}")
            print(f"[{topic}] ERREUR {name}: {exc}")
    all_items.sort(key=lambda it: it.get("published") or "", reverse=True)
    all_items = all_items[:limit]
    payload = {
        "topic": topic,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(all_items),
        "items": all_items,
    }
    DATA_DIR.mkdir(exist_ok=True)
    out = DATA_DIR / f"veille_{topic}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    if errors:
        print(f"[{topic}] flux en erreur (ignorés): {errors}")
    print(f"[{topic}] -> {out} ({payload['count']} articles)")
    return payload
