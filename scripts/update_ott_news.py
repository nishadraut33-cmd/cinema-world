import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
import re

FEEDS = [
    "https://news.google.com/rss/search?q=India+OTT+releases+movies+web+series&hl=en-IN&gl=IN&ceid=IN:en",
    "https://news.google.com/rss/search?q=Netflix+Prime+Video+JioHotstar+ZEE5+new+releases+India&hl=en-IN&gl=IN&ceid=IN:en",
]
items, seen = [], set()
for url in FEEDS:
    req = urllib.request.Request(url, headers={"User-Agent": "CinemaWorldNewsBot/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            root = ET.fromstring(response.read())
        for node in root.findall("./channel/item"):
            title = re.sub(r"\\s+", " ", unescape(node.findtext("title", ""))).strip()
            link = node.findtext("link", "").strip()
            source = node.findtext("source", "News source")
            pub = node.findtext("pubDate", "")
            if not title or not link or link in seen:
                continue
            seen.add(link)
            try:
                published = parsedate_to_datetime(pub).astimezone(timezone.utc).isoformat()
            except Exception:
                published = ""
            items.append({"title": title, "url": link, "source": source, "published": published})
    except Exception as exc:
        print("Feed unavailable:", url, exc)

items.sort(key=lambda x: x["published"], reverse=True)
payload = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "source_note": "Headlines are collected automatically from Google News RSS search results. Verify film availability on the official streaming service.",
    "items": items[:30],
}
with open("updates.json", "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)
print("Saved", len(payload["items"]), "news items")
