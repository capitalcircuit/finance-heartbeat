"""Overnight snapshot (7:00 PM - 6:00 AM ET, nights before a U.S. trading day): how Asia (Japan, China, Hong Kong, Korea,
Taiwan, Australia, India) and Europe traded, U.S. index futures, the yen/yuan/euro, oil, gold, bitcoin, and overseas business
news from the last 18 hours. The brief written from it is the "overnight sum-up" that is up before 6 AM ET.
Every number goes into FACTS so the brief's fact-check can verify it."""
import email.utils
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from . import quotes
from .news import http

NY = ZoneInfo("America/New_York")
ASIA = [("^N225", "Japan Nikkei 225"), ("^HSI", "Hong Kong Hang Seng"), ("000001.SS", "China Shanghai Composite"),
        ("399001.SZ", "China Shenzhen Component"), ("^KS11", "South Korea KOSPI"), ("^TWII", "Taiwan TAIEX"),
        ("^AXJO", "Australia ASX 200"), ("^BSESN", "India Sensex")]
EUROPE = [("^STOXX50E", "Euro Stoxx 50"), ("^GDAXI", "Germany DAX"), ("^FTSE", "UK FTSE 100"), ("^FCHI", "France CAC 40")]
MACRO = [("ES=F", "S&P 500 futures"), ("NQ=F", "Nasdaq 100 futures"), ("YM=F", "Dow futures"), ("JPY=X", "Dollar-yen (USD/JPY)"),
         ("CNY=X", "Dollar-yuan (USD/CNY)"), ("EURUSD=X", "Euro (EUR/USD)"), ("CL=F", "Oil (WTI) futures"), ("GC=F", "Gold futures"),
         ("^TNX", "10-year Treasury yield"), ("BTC-USD", "Bitcoin")]
FEEDS = [("Japan & Asia", "https://www.japantimes.co.jp/business/feed/"),
         ("China", "https://www.scmp.com/rss/92/feed"), ("China", "https://www.scmp.com/rss/318421/feed"),
         ("Global", "https://www.cnbc.com/id/100727362/device/rss/rss.html"), ("Europe", "https://feeds.bbci.co.uk/news/business/rss.xml")]


def window(now=None):
    """True from 7:00 PM to 6:00 AM ET on nights that lead into a U.S. weekday (Sunday evening through Friday morning)."""
    now = (now or datetime.now(timezone.utc)).astimezone(NY)
    if now.hour >= 19:
        return now.weekday() in (6, 0, 1, 2, 3)        # Sun-Thu evening
    return now.hour < 6 and now.weekday() < 5            # Mon-Fri early morning


def _rows(q, pairs, since):
    out = []
    for s, n in pairs:
        x = q.get(s)
        if not x or not x.get("prev"):
            continue
        out.append({"symbol": s, "name": n, "last": x["price"], "pct": round((x["price"] / x["prev"] - 1) * 100, 2),
                    "fresh": datetime.fromtimestamp(x["time"], NY) >= since})
    return out


def news(max_age_hours=18, per_region=6):
    cutoff = time.time() - max_age_hours * 3600
    seen, out = set(), {}
    for region, url in FEEDS:
        try:
            root = ET.fromstring(http(url, timeout=20))
        except Exception as e:
            print(f"  overnight feed failed {url}: {e}")
            continue
        for it in root.iter("item"):
            title = " ".join((it.findtext("title") or "").split())
            try:
                ts = email.utils.parsedate_to_datetime(it.findtext("pubDate")).timestamp()
            except Exception:
                continue
            k = title.lower()[:60]
            if not title or ts < cutoff or k in seen:
                continue
            seen.add(k)
            out.setdefault(region, []).append((ts, title))
    return {r: [t for _, t in sorted(v, reverse=True)[:per_region]] for r, v in out.items()}


def snapshot(now=None, force=False):
    if not (force or window(now)):
        return {}
    now = (now or datetime.now(timezone.utc)).astimezone(NY)
    since = now - timedelta(hours=14)        # a session counts as "overnight" if it traded in the last 14 hours
    q = quotes.get([s for s, _ in ASIA + EUROPE + MACRO])
    return {"time": now.strftime("%I:%M %p ET").lstrip("0"), "asia": _rows(q, ASIA, since), "europe": _rows(q, EUROPE, since),
            "macro": _rows(q, MACRO, since), "news": news()}


def facts(on):
    if not on:
        return []
    sg = lambda v: f"{'+' if v >= 0 else ''}{v:.2f}%"
    out = [f"OVERNIGHT as of {on['time']} (U.S. stock market closed; this is how overseas markets traded overnight)"]
    asia = [r for r in on["asia"] if r["fresh"]]
    if asia:
        out.append("Asia closed/trading: " + "; ".join(f"{r['name']} {sg(r['pct'])} at {r['last']:,.2f}" for r in asia))
    eu = [r for r in on["europe"] if r["fresh"]]
    if eu:
        out.append("Europe: " + "; ".join(f"{r['name']} {sg(r['pct'])} at {r['last']:,.2f}" for r in eu))
    for r in on["macro"]:
        out.append(f"{r['name']} {sg(r['pct'])} at {r['last']:,.4g}" if r["last"] < 10 else f"{r['name']} {sg(r['pct'])} at {r['last']:,.2f}")
    for region, titles in on["news"].items():
        for t in titles:
            out.append(f"{region} headline: {t}")
    return out
