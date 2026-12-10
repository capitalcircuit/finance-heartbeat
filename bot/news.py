"""Headlines from free finance RSS feeds."""
import email.utils
import hashlib
import xml.etree.ElementTree as ET

from .util import http


def fetch(cfg, state, limit=15, feeds=None, key="seen_news"):
    seen = set(state.get(key, []))
    items = []
    for url in feeds or cfg["news_feeds"]:
        try:
            root = ET.fromstring(http(url, timeout=20))
        except Exception as e:
            print(f"  feed failed {url}: {e}")
            continue
        for it in root.iter("item"):
            title = (it.findtext("title") or "").strip()
            link = (it.findtext("link") or "").strip()
            if not title:
                continue
            h = hashlib.sha1(title.lower().encode()).hexdigest()[:12]
            if h in seen:
                continue
            seen.add(h)
            try:
                ts = email.utils.parsedate_to_datetime(it.findtext("pubDate")).timestamp()
            except Exception:
                ts = 0
            items.append({"title": title, "link": link, "ts": ts})
    state[key] = list(seen)[-3000:]
    items.sort(key=lambda i: -i["ts"])
    return items[:limit]
