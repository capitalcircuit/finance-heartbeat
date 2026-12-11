"""Market snapshot via Yahoo Finance (free, no key)."""
import yfinance as yf
from . import quotes


def _changes(close):
    close = close.dropna()
    if len(close) < 2:
        return None
    last = float(close.iloc[-1])
    pct = lambda n: (last / float(close.iloc[-1 - n]) - 1) * 100 if len(close) > n else None
    return {"last": last, "d1": pct(1), "d5": pct(5), "m1": (last / float(close.iloc[0]) - 1) * 100}


def snapshot(cfg):
    names = dict(cfg["indices"])
    names.update({s: s for s in cfg["watchlist"]})
    syms = list(dict.fromkeys(names.values()))
    df = yf.download(syms, period="1mo", interval="1d", group_by="ticker",
                     progress=False, auto_adjust=False, threads=True)
    rows = {"indices": [], "watchlist": []}
    qs = quotes.get(syms)
    for label, sym in names.items():
        try:
            c = _changes(quotes.patch(df[sym]["Close"].dropna(), None, qs.get(sym))[0])
        except KeyError:
            c = None
        if c:
            group = "watchlist" if label == sym and sym in cfg["watchlist"] else "indices"
            rows[group].append({"name": label, "symbol": sym, **c})
    rows["watchlist"].sort(key=lambda r: -abs(r["d1"] or 0))
    rows["movers"] = movers()
    return rows


def movers():
    out = {}
    for key in ("day_gainers", "day_losers", "most_actives"):
        try:
            res = yf.screen(key, count=8)
            out[key] = [{"symbol": q.get("symbol"), "name": (q.get("shortName") or "")[:30],
                         "price": q.get("regularMarketPrice"),
                         "chg": q.get("regularMarketChangePercent")} for q in res.get("quotes", [])]
        except Exception as e:
            print(f"  movers {key} failed: {e}")
    return out
