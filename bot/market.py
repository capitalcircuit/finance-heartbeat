"""Market snapshot via Yahoo Finance (free, no key)."""
import yfinance as yf
from . import quotes


def _changes(close):
    close = close.dropna()
    if len(close) < 2:
        return None
    last = float(close.iloc[-1])
    pct = lambda n: (last / float(close.iloc[-1 - n]) - 1) * 100 if len(close) > n else None
    return {"last": last, "d1": pct(1), "d5": pct(5), "m1": pct(21)}


def _stats(close, per_year):
    """Monitor table: st. dev. of the 60 daily moves before today, 20-day realized vol (annualized), place in the 1-year range (0-100)."""
    r = close.dropna().pct_change().dropna() * 100
    if len(r) < 62:
        return {}
    lo, hi, last = float(close.min()), float(close.max()), float(close.iloc[-1])
    return {"sd60": round(float(r.iloc[-61:-1].std()), 4), "vol20": round(float(r.iloc[-20:].std()) * per_year ** 0.5, 1),
            "pos52": round((last - lo) / (hi - lo) * 100, 1) if hi > lo else None}


def snapshot(cfg):
    names = dict(cfg["indices"])
    names.update({s: s for s in cfg["watchlist"]})
    syms = list(dict.fromkeys(names.values()))
    df = yf.download(syms, period="1y", interval="1d", group_by="ticker",
                     progress=False, auto_adjust=False, threads=True)
    rows = {"indices": [], "watchlist": []}
    qs = quotes.get(syms)
    for label, sym in names.items():
        try:
            close = quotes.patch(df[sym]["Close"].dropna(), None, qs.get(sym))[0]
            c = _changes(close)
            if c:
                c.update(_stats(close, 365 if sym.endswith("-USD") else 252))
                if sym.endswith("-USD") and len(close.dropna()) > 30:  # coins trade every day: a month is 30 bars, not 21
                    x = close.dropna()
                    c["m1"] = (float(x.iloc[-1]) / float(x.iloc[-31]) - 1) * 100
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
            out[key] = [{"symbol": q.get("symbol"), "name": (q.get("shortName") or "")[:90],
                         "price": q.get("regularMarketPrice"),
                         "chg": q.get("regularMarketChangePercent")} for q in res.get("quotes", [])]
        except Exception as e:
            print(f"  movers {key} failed: {e}")
    return out


def closes(stocks):
    """One table of daily closes (dividend-adjusted): the screener's S&P 500 stocks plus SPY, on SPY's trading days."""
    import pandas as pd
    s = yf.Ticker("SPY").history(period="1y", auto_adjust=True)["Close"].dropna()
    s, _ = quotes.patch(s, None, quotes.get(["SPY"]).get("SPY"))
    day = lambda x: x.set_axis([d.strftime("%Y-%m-%d") for d in x.index])
    C = pd.DataFrame({t: day(c)[lambda y: ~y.index.duplicated(keep="last")] for t, c in {**stocks, "SPY": s}.items()}).reindex([d.strftime("%Y-%m-%d") for d in s.index])
    C.index = pd.to_datetime(C.index)
    return C if C.shape[1] > 400 else None


def spy_gauge():
    """S&P 500 (SPY) dip check and trend line for the Market Signals panel. The record behind it is research/
    backtest_market_dip.py -> bot/market_stats.json. RSI(2) uses Wilder smoothing on dividend-adjusted closes, like the backtest."""
    h = yf.Ticker("SPY").history(period="2y", auto_adjust=True)
    c = h["Close"].dropna()
    q = quotes.get(["SPY"]).get("SPY")
    c, _ = quotes.patch(c, None, q)
    if len(c) < 210:
        return None
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=0.5, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
    r2 = (100 - 100 / (1 + up / dn.replace(0, float("nan")))).fillna(100)
    ma200 = c.rolling(200).mean()
    dips = [i for i in range(len(c) - 260, len(c)) if r2.iloc[i] < 10 and r2.iloc[i - 1] >= 10]
    last_dip = c.index[dips[-1]] if dips else None
    since = len(c) - 1 - dips[-1] if dips else None
    return {
        "price": round(float(c.iloc[-1]), 2), "rsi2": round(float(r2.iloc[-1]), 1),
        "ma200": round(float(ma200.iloc[-1]), 2), "vs200": round((float(c.iloc[-1]) / float(ma200.iloc[-1]) - 1) * 100, 2),
        "above": bool(c.iloc[-1] > ma200.iloc[-1]),
        "last_dip": f"{last_dip:%Y-%m-%d}" if last_dip is not None else None, "days_since_dip": since,
        "last_dip_up": bool(c.iloc[dips[-1]] > ma200.iloc[dips[-1]]) if dips else None,
        "dips_1y": sum(1 for i in dips if i >= len(c) - 252),
        "live": bool(q and q.get("state") == "REGULAR"),
    }
