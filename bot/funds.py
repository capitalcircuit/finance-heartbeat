"""ETF & mutual fund screener (free Yahoo data): returns, expense ratio, size, yield, plus fund news."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import json
from pathlib import Path
import yfinance as yf
from . import quotes

# Fund details (fee, yield, size, rating) barely change, and Yahoo rate-limits the runner now and then (HTTP 429 /
# "Invalid Crumb"), which used to blank the Expense/Size/Yield columns. So they're cached here and refreshed once a day;
# when a refresh fails, the last good copy is kept.
INFO_CACHE = Path(__file__).resolve().parent.parent / "data" / "fund_info.json"
INFO_MAX_AGE = timedelta(hours=20)

# Edit freely: category -> tickers. Mutual funds work too (e.g. FXAIX).
FUNDS = {
    "Core Index": ["VOO", "SPY", "IVV", "VTI", "QQQ", "VUG", "VTV", "SCHD", "IWM", "VXUS", "VEA", "VWO", "DIA", "RSP"],
    "Sectors": ["XLK", "SMH", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU", "XLRE", "XLC", "KRE"],
    "Defense": ["ITA", "XAR", "PPA", "SHLD"],
    "Bonds & Cash": ["SGOV", "BIL", "SHY", "IEF", "TLT", "BND", "AGG", "TIP", "LQD", "HYG", "MUB", "JEPI"],
    "Gold & Commodities": ["GLD", "IAU", "SLV", "GDX", "USO", "DBC", "CPER", "URA"],
    "Crypto ETFs": ["IBIT", "FBTC", "GBTC", "ARKB", "BITB", "ETHA", "FETH", "BITO"],
    "Thematic": ["ARKK", "BOTZ", "AIQ", "ICLN", "TAN", "IBB", "XBI", "CIBR", "LIT", "PAVE"],
    "Mutual Funds": ["FXAIX", "VFIAX", "SWPPX", "VTSAX", "FSKAX", "VTIAX", "FCNTX", "FBGRX", "VWELX", "VBTLX"],
}

# Index Funds tab: funds grouped by the index they track. Funds on the same index perform almost the same,
# so the expense ratio is what separates them. ETFs and mutual funds side by side. Override with config "index_funds".
INDEX_FUNDS = {
    "S&P 500": ["VOO", "SPY", "IVV", "SPYM", "FXAIX", "VFIAX", "SWPPX"],
    "Total US Market": ["VTI", "ITOT", "SCHB", "VTSAX", "FSKAX", "FZROX", "SWTSX"],
    "Nasdaq-100": ["QQQ", "QQQM"],
    "Dow 30": ["DIA"],
    "Mid Caps": ["IJH", "VO", "MDY", "SCHM"],
    "Small Caps": ["IWM", "VTWO", "IJR", "VB", "SCHA"],
    "International": ["VXUS", "IXUS", "VEA", "IEFA", "VTIAX", "FTIHX", "FZILX"],
    "Emerging Markets": ["VWO", "IEMG", "SCHE", "FPADX"],
    "Total Bond": ["BND", "AGG", "SCHZ", "VBTLX", "FXNAX"],
    "Dividend": ["SCHD", "VYM", "VIG", "DGRO"],
    "Growth & Value": ["VUG", "SCHG", "IWF", "VTV", "SCHV", "IWD"],
    "Equal Weight S&P 500": ["RSP"],
}


def _pct(v):
    return round(v * 100, 2) if isinstance(v, (int, float)) else None


def _info(sym):
    try:
        i = yf.Ticker(sym).info
    except Exception:
        return sym, {}
    if not (i.get("longName") or i.get("shortName")) or not i.get("quoteType"):
        return sym, {}  # blocked or empty answer: the caller keeps the cached copy
    y = i.get("yield")
    if y is None and i.get("dividendYield") is not None:
        y = i["dividendYield"] / 100
    ms = i.get("morningStarOverallRating")  # Yahoo only has it for mutual funds, not ETFs
    return sym, {
        "name": (i.get("longName") or i.get("shortName") or sym)[:46],
        "expense": i.get("netExpenseRatio"),  # already in percent, e.g. 0.03 = 0.03%
        "aum": i.get("totalAssets"),
        "yield": round(y * 100, 2) if y is not None else None,
        "fund_cat": i.get("category"),
        "family": i.get("fundFamily"),
        "type": i.get("quoteType"),
        "r3": _pct(i.get("threeYearAverageReturn")),  # average yearly return over 3 / 5 years, in %
        "r5": _pct(i.get("fiveYearAverageReturn")),
        "ms": int(ms) if isinstance(ms, (int, float)) and 1 <= ms <= 5 else None,
    }


def _infos(syms):
    """Fund details for syms: fresh from Yahoo once a day, otherwise (or when Yahoo blocks us) the cached copy."""
    try:
        cache = json.loads(INFO_CACHE.read_text())
    except Exception:
        cache = {}
    now = datetime.now(timezone.utc)
    def stale(s):
        try:
            return now - datetime.fromisoformat(cache[s]["at"]) > INFO_MAX_AGE
        except Exception:
            return True
    todo = [s for s in syms if stale(s)]
    ok = 0
    if todo:
        with ThreadPoolExecutor(4) as ex:
            for s, inf in ex.map(_info, todo):
                if inf:
                    cache[s] = {**inf, "at": now.isoformat(timespec="seconds")}; ok += 1
    print(f"  fund details: {len(syms) - len(todo)} cached, {ok}/{len(todo)} refreshed"
          + (f", {len(todo) - ok} kept from cache or missing" if len(todo) > ok else ""))
    try:
        INFO_CACHE.write_text(json.dumps(cache, separators=(",", ":"), sort_keys=True))
    except Exception as e:
        print(f"  fund details cache not saved: {e}")
    return {s: {k: v for k, v in cache[s].items() if k != "at"} for s in syms if s in cache}


def _news(sym, days=3):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    try:
        for n in yf.Ticker(sym).news[:5]:
            c = n.get("content") or n
            when = datetime.fromisoformat((c.get("pubDate") or "").replace("Z", "+00:00"))
            if when >= cutoff and c.get("title"):
                return {"title": c["title"], "summary": (c.get("summary") or "")[:220],
                        "url": ((c.get("canonicalUrl") or {}).get("url") or ""),
                        "source": ((c.get("provider") or {}).get("displayName") or "")}
    except Exception:
        pass
    return None


def run(cfg):
    groups = cfg.get("funds") or FUNDS
    index_groups = cfg.get("index_funds") or INDEX_FUNDS
    cat_of = {s: c for c, syms in groups.items() for s in syms}
    for s in (s for v in index_groups.values() for s in v):
        cat_of.setdefault(s, "Index Funds")  # only on the Index Funds tab
    syms = list(cat_of)
    df = yf.download(syms, period="1y", interval="1d", group_by="ticker",
                     progress=False, auto_adjust=True, threads=True)
    qs = quotes.get(syms)  # today's price (daily history can stop at yesterday)
    infos = _infos(syms)

    year = str(datetime.now().year)
    rows = []
    for s in syms:
        try:
            c = df[s]["Close"].dropna()
        except KeyError:
            continue
        c, _ = quotes.patch(c, None, qs.get(s))
        if len(c) < 22:
            continue
        last = float(c.iloc[-1])
        ch = lambda n: round((last / float(c.iloc[-1 - n]) - 1) * 100, 2) if len(c) > n else None
        ytd_base = c[c.index.strftime("%Y") == year]
        rows.append({
            "symbol": s, "category": cat_of[s], "price": round(last, 2),
            "d1": ch(1), "d5": ch(5), "m1": ch(21), "m3": ch(63),
            "ytd": round((last / float(ytd_base.iloc[0]) - 1) * 100, 2) if len(ytd_base) > 1 else None,
            "y1": round((last / float(c.iloc[0]) - 1) * 100, 2),
            "spark": [round(float(x), 2) for x in c.iloc[-30:]],
            **infos.get(s, {}),
        })

    def top(key, n=12, rev=True, where=lambda r: True):
        return sorted((r for r in rows if r.get(key) is not None and where(r)), key=lambda r: r[key], reverse=rev)[:n]

    # news for the funds that moved most today
    movers = sorted((r for r in rows if r["d1"] is not None), key=lambda r: -abs(r["d1"]))[:6]
    with ThreadPoolExecutor(6) as ex:
        for r, n in zip(movers, ex.map(lambda r: _news(r["symbol"]), movers)):
            if n:
                r["news"] = n

    by_cat = {}
    for r in rows:
        by_cat.setdefault(r["category"], []).append(r)
    cat_rows = [{"category": k, "d1": round(sum(x["d1"] or 0 for x in v) / len(v), 2),
                 "m1": round(sum(x["m1"] or 0 for x in v) / len(v), 2), "count": len(v)}
                for k, v in by_cat.items() if k in groups]
    return {
        "all": rows, "categories": list(groups), "by_category": cat_rows, "index_groups": index_groups,
        "best_1m": top("m1", where=lambda r: r["category"] != "Index Funds"),
        "best_1y": top("y1", where=lambda r: r["category"] != "Index Funds"),
        "best_ytd": top("ytd", where=lambda r: r["category"] != "Index Funds"),
        "lowest_cost": top("expense", 12, rev=False, where=lambda r: r["category"] in ("Core Index", "Mutual Funds", "Bonds & Cash")),
        "top_yield": top("yield", where=lambda r: r["category"] != "Index Funds"),
    }


def facts(f):
    """Short verified lines for the AI brief."""
    if not f.get("all"):
        return []
    idx = {r["symbol"]: r for r in f["all"]}
    F = []
    cats = sorted(f["by_category"], key=lambda c: -c["d1"])
    F.append("Fund categories today: " + ", ".join(f"{c['category']} {c['d1']:+.2f}%" for c in cats) + ".")
    for s in ("IBIT", "ETHA"):
        if s in idx and idx[s]["d1"] is not None:
            r = idx[s]
            F.append(f"{s} ({r.get('name', s)}) {r['d1']:+.2f}% today, {r['m1']:+.2f}% 1M.")
    for s, label in (("TLT", "long Treasuries"), ("GLD", "gold"), ("HYG", "junk bonds")):
        if s in idx and idx[s]["d1"] is not None and abs(idx[s]["d1"]) >= 0.8:
            F.append(f"{s} ({label}) moved {idx[s]['d1']:+.2f}% - notable for a {label} fund.")
    b = f.get("best_1m") or []
    if b:
        F.append("Best funds over 1 month: " + ", ".join(f"{r['symbol']} {r['m1']:+.1f}%" for r in b[:4]) + ".")
    for r in [r for r in f["all"] if r.get("news")][:3]:
        F.append(f"Fund news: {r['symbol']} {r['d1']:+.2f}% - \"{r['news']['title']}\".")
    return F
