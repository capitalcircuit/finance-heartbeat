"""Daily stock screener over the S&P 500 (+ your watchlist) using free Yahoo Finance data."""
import csv
import io

import yfinance as yf

from .util import http
from . import quotes

SP500_CSV = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"


def universe(cfg):
    rows = list(csv.DictReader(io.StringIO(http(SP500_CSV, timeout=30).decode())))
    info = {r["Symbol"].replace(".", "-"): {"name": r.get("Security", ""), "sector": r.get("GICS Sector", "")}
            for r in rows}
    for s in cfg["watchlist"]:
        info.setdefault(s, {"name": s, "sector": "Watchlist"})
    return info


CLOSES = {}   # daily closes of the last run, S&P 500 members only, for bot/flow.py


def run(cfg):
    CLOSES.clear()
    info = universe(cfg)
    syms = list(info)
    df = yf.download(syms, period="1y", interval="1d", group_by="ticker",
                     progress=False, auto_adjust=True, threads=True)
    qs = quotes.get(syms)  # daily history often lacks today's bar: patch in the current quote
    print(f"  screener: {len(qs)}/{len(syms)} live quotes")
    stocks = []
    for s in syms:
        try:
            d = df[s][["Close", "Volume"]].dropna()
        except KeyError:
            continue
        if len(d) < 30:
            continue
        c, v = quotes.patch(d["Close"], d["Volume"], qs.get(s))
        if info[s]["sector"] != "Watchlist":
            CLOSES[s] = c
        last = float(c.iloc[-1])
        ch = lambda n: round((last / float(c.iloc[-1 - n]) - 1) * 100, 2) if len(c) > n else None
        hi = float(c.max())
        avg_vol = float(v.iloc[-21:-1].mean()) or 1
        # oversold readings (see research/backtest_oversold.py for what they did over the next 30 days)
        dc = c.diff()
        up_, dn_ = dc.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean().iloc[-1], (-dc.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean().iloc[-1]
        rsi14 = 100 - 100 / (1 + up_ / dn_) if dn_ > 0 else 100.0
        sd20 = float(c.iloc[-20:].std())
        stocks.append({
            "symbol": s, "name": info[s]["name"][:90], "sector": info[s]["sector"], "price": round(last, 2),
            "d1": ch(1), "d5": ch(5), "m1": ch(21), "m3": ch(63), "ytd_ish": ch(len(c) - 1),
            "off_high": round((last / hi - 1) * 100, 2), "rel_vol": round(float(v.iloc[-1]) / avg_vol, 2),
            "dollar_vol": round(float(v.iloc[-1]) * last), "mcap": (qs.get(s) or {}).get("mcap"),
            "b30": round((last / float(c.iloc[-30:].mean()) - 1) * 100, 2), "rsi": round(float(rsi14), 1),
            "z20": round((last - float(c.iloc[-20:].mean())) / sd20, 2) if sd20 > 0 else None,
            "t200": round((last / float(c.iloc[-200:].mean()) - 1) * 100, 2) if len(c) >= 200 else None,
            "spark": [round(float(x), 2) for x in c.iloc[-30:]],
        })

    def top(key, n=15, rev=True):
        return sorted((x for x in stocks if x[key] is not None), key=lambda x: x[key], reverse=rev)[:n]

    sectors = {}
    for x in stocks:
        if x["sector"] and x["sector"] != "Watchlist" and x["d1"] is not None:
            sectors.setdefault(x["sector"], []).append(x)
    sector_rows = sorted(({"sector": k, "d1": round(sum(i["d1"] for i in v) / len(v), 2),
                           "d5": round(sum(i["d5"] or 0 for i in v) / len(v), 2), "count": len(v)}
                          for k, v in sectors.items()), key=lambda r: -r["d1"])
    breadth_up = sum(1 for x in stocks if (x["d1"] or 0) > 0)
    return {
        "count": len(stocks), "advancers": breadth_up, "decliners": len(stocks) - breadth_up,
        "gainers": top("d1"), "losers": top("d1", rev=False),
        "week_winners": top("d5"), "month_momentum": top("m1"),
        "near_highs": sorted((x for x in stocks if x["off_high"] >= -1), key=lambda x: -(x["m1"] or 0))[:15],
        "unusual_volume": top("rel_vol"), "sectors": sector_rows,
        "watchlist": [x for x in stocks if x["symbol"] in cfg["watchlist"]],
        "all": stocks,  # used for analysis; removed before the dashboard is written
    }
