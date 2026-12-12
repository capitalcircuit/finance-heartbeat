"""Current quotes from Yahoo's quote API (the same source as the site's live prices).

Yahoo's DAILY history often lacks today's bar for stocks and funds until the next morning (indices have it), so a
change computed from history alone can be yesterday's move. `patch()` puts the current quote onto the end of a
history series so "today" really is today.
"""
import http.cookiejar
import json
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
ET = ZoneInfo("America/New_York")
_opener = None
_crumb = None


def _session():
    global _opener, _crumb
    if _crumb:
        return _opener, _crumb
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    op.addheaders = [("User-Agent", UA)]
    try:
        op.open("https://fc.yahoo.com/", timeout=20)
    except urllib.error.HTTPError:
        pass  # it answers 404 but sets the cookie
    crumb = op.open("https://query2.finance.yahoo.com/v1/test/getcrumb", timeout=20).read().decode().strip()
    if not crumb or "<" in crumb or len(crumb) > 40:
        raise RuntimeError("no Yahoo crumb")
    _opener, _crumb = op, crumb
    return op, crumb


def _batch(syms):
    op, crumb = _session()
    url = "https://query2.finance.yahoo.com/v7/finance/quote?symbols=" + urllib.parse.quote(",".join(syms)) + "&crumb=" + urllib.parse.quote(crumb)
    for attempt in range(2):
        try:
            return json.loads(op.open(url, timeout=30).read())["quoteResponse"]["result"]
        except Exception:
            if attempt:
                raise
    return []


def get(symbols):
    """{symbol: {"price", "prev", "time" (epoch), "volume", "state"}} for as many symbols as Yahoo answers."""
    symbols = list(dict.fromkeys(s for s in symbols if s))
    chunks = [symbols[i:i + 50] for i in range(0, len(symbols), 50)]
    out = {}
    try:
        _session()
    except Exception as e:
        print(f"  quotes: no session ({e})")
        return out
    with ThreadPoolExecutor(4) as ex:
        for res in ex.map(lambda c: _safe(c), chunks):
            for x in res:
                if x.get("regularMarketPrice") is None or not x.get("regularMarketTime"):
                    continue
                out[x["symbol"]] = {"price": float(x["regularMarketPrice"]), "prev": x.get("regularMarketPreviousClose"),
                                    "time": int(x["regularMarketTime"]), "volume": x.get("regularMarketVolume"),
                                    "state": x.get("marketState"), "mcap": x.get("marketCap"),
                                    "pre": x.get("preMarketPrice"), "pre_pct": x.get("preMarketChangePercent"),
                                    "pre_volume": x.get("preMarketVolume")}
    return out


def raw(symbols):
    """{symbol: Yahoo's full quote record}, for the market scanner (every field: open, high, low, averages, estimates...)."""
    symbols = list(dict.fromkeys(symbols))
    _session()
    with ThreadPoolExecutor(6) as ex:
        return {x["symbol"]: x for res in ex.map(_safe, [symbols[i:i + 100] for i in range(0, len(symbols), 100)]) for x in res}


def _safe(chunk):
    try:
        return _batch(chunk)
    except Exception as e:
        print(f"  quotes batch failed ({len(chunk)} symbols): {str(e)[:80]}")
        return []


def patch(close, volume=None, q=None):
    """Return (close, volume) with the current quote as the last bar: replaces today's bar if history has it,
    appends it if history stops at an earlier day. Unchanged when there's no quote."""
    if not q or close is None or not len(close):
        return close, volume
    qday = datetime.fromtimestamp(q["time"], ET).date()
    last_day = pd.Timestamp(close.index[-1]).date()
    if qday < last_day:
        return close, volume
    ts = close.index[-1] if qday == last_day else pd.Timestamp(qday).tz_localize(close.index.tz) if close.index.tz else pd.Timestamp(qday)
    close = close.copy()
    close.loc[ts] = q["price"]
    if volume is not None:
        volume = volume.copy()
        volume.loc[ts] = q["volume"] if q.get("volume") is not None else (volume.loc[ts] if ts in volume.index else 0)
    return close, volume


def balance(symbols, path, max_age_h=20):
    """Total cash and total debt per stock (Yahoo financialData; includes all borrowings, which SEC tags often split
    across many concepts). Cached in `path` for a day. {symbol: {"cash", "debt"}}"""
    import time as _t
    from pathlib import Path
    path = Path(path)
    if path.exists():
        old = json.loads(path.read_text())
        if _t.time() - old.get("t", 0) < max_age_h * 3600 and set(symbols) <= set(old["d"]):
            return old["d"]
    op, crumb = _session()

    def one(s):
        for _ in range(3):
            try:
                j = json.loads(op.open(f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{urllib.parse.quote(s)}"
                                       f"?modules=financialData&crumb={urllib.parse.quote(crumb)}", timeout=20).read())
                fd = j["quoteSummary"]["result"][0]["financialData"]
                raw = lambda k: (fd.get(k) or {}).get("raw")
                return s, {"cash": raw("totalCash"), "debt": raw("totalDebt")}
            except Exception:
                _t.sleep(1)
        return s, None
    with ThreadPoolExecutor(6) as ex:
        d = {s: v for s, v in ex.map(one, symbols) if v}
    path.write_text(json.dumps({"t": _t.time(), "d": d}, separators=(",", ":")))
    print(f"  balance sheet (Yahoo): {len(d)}/{len(symbols)}")
    return d
