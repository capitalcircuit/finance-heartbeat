"""Headlines from free finance RSS feeds."""
import email.utils
import hashlib
import time
import xml.etree.ElementTree as ET

from .util import http


def fetch(cfg, state, limit=15, feeds=None, key="seen_news"):
    seen = dict.fromkeys(state.get(key, []))
    items, every = [], {}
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
            try:
                ts = email.utils.parsedate_to_datetime(it.findtext("pubDate")).timestamp()
            except Exception:
                ts = 0
            every[h] = {"title": title, "link": link, "ts": ts}
            if h not in seen:
                seen[h] = 1; items.append(every[h])
    state[key] = list(seen)[-3000:]
    items.sort(key=lambda i: -i["ts"])
    # the page shows the latest headlines of the last 3 days, not only the ones that are new in this run (runs are minutes apart)
    lk = key.removeprefix("seen_") + "_log"   # news_log, crypto_news_log
    cut = time.time() - 3 * 86400
    log = {i["title"].lower(): i for i in [*state.get(lk, []), *every.values()] if i["ts"] > cut}
    state[lk] = sorted(log.values(), key=lambda i: -i["ts"])[:40]
    return items[:limit]
