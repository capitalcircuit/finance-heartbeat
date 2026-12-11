"""Pre-market snapshot (weekdays 6:00-9:30 AM ET): index futures, overnight markets, S&P 500 pre-market movers with their
news, and today's calendar. Returns {} outside the pre-market window, so the normal brief is unchanged the rest of the day.
Every number here goes into FACTS, so the brief's fact-check can verify it."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from . import quotes

ET = ZoneInfo("America/New_York")
FUTURES = [("ES=F", "S&P 500 futures"), ("NQ=F", "Nasdaq 100 futures"), ("YM=F", "Dow futures"), ("RTY=F", "Russell 2000 futures"),
           ("CL=F", "Oil (WTI) futures"), ("GC=F", "Gold futures"), ("^TNX", "10-year Treasury yield"), ("DX-Y.NYB", "Dollar index"),
           ("BTC-USD", "Bitcoin")]
OVERSEAS = [("^N225", "Japan Nikkei 225"), ("^HSI", "Hong Kong Hang Seng"), ("000001.SS", "Shanghai Composite"),
            ("^STOXX50E", "Euro Stoxx 50"), ("^GDAXI", "Germany DAX"), ("^FTSE", "UK FTSE 100")]


def window(now=None):
    """True on weekdays between 6:00 and 9:30 AM New York time (before 6 the overnight brief runs)."""
    now = (now or datetime.now(timezone.utc)).astimezone(ET)
    return now.weekday() < 5 and (6, 0) <= (now.hour, now.minute) < (9, 30)


def _pct(q):
    if not q or not q.get("prev"):
        return None
    return (q["price"] / q["prev"] - 1) * 100


def snapshot(stock_syms, calendar=None, now=None):
    if not window(now):
        return {}
    now = (now or datetime.now(timezone.utc)).astimezone(ET)
    q = quotes.get([s for s, _ in FUTURES + OVERSEAS])
    fut = [{"symbol": s, "name": n, "last": q[s]["price"], "pct": round(_pct(q[s]), 2)} for s, n in FUTURES if s in q and _pct(q[s]) is not None]
    # overseas: only sessions that traded today (Asia has closed, Europe is open)
    today = now.date()
    ovs = [{"symbol": s, "name": n, "last": q[s]["price"], "pct": round(_pct(q[s]), 2)} for s, n in OVERSEAS
           if s in q and _pct(q[s]) is not None and datetime.fromtimestamp(q[s]["time"], ET).date() >= today - timedelta(days=0)]
    sq = quotes.get(stock_syms)
    movers = [{"symbol": s, "pre": v["pre"], "pct": round(v["pre_pct"], 2), "prev_close": v.get("prev"), "pre_volume": v.get("pre_volume")}
              for s, v in sq.items() if v.get("pre") and v.get("pre_pct") is not None]
    movers.sort(key=lambda m: m["pct"])
    losers = [m for m in movers[:8] if m["pct"] <= -1.5]
    gainers = [m for m in movers[::-1][:8] if m["pct"] >= 1.5]
    _news(gainers + losers)
    cal = calendar or {}
    d = today.isoformat()
    earn = [e for e in cal.get("earnings", []) if e.get("date") == d]
    eco, seen = [], set()
    for e in cal.get("economy", []):
        if e.get("date") == d and e.get("country") == "United States" and e.get("event") not in seen:
            seen.add(e.get("event")); eco.append(e)
    return {"time": now.strftime("%I:%M %p ET").lstrip("0"), "futures": fut, "overseas": ovs, "gainers": gainers, "losers": losers,
            "earnings_before_open": [e for e in earn if "before" in (e.get("time") or "").lower() or e.get("time") in ("bmo", "pre-market")],
            "earnings_after_close": [e for e in earn if "after" in (e.get("time") or "").lower() or e.get("time") in ("amc", "after-hours")],
            "economy": eco}


def _news(rows, max_age_hours=36):
    import yfinance as yf
    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
    for r in rows:
        try:
            for n in yf.Ticker(r["symbol"]).news[:5]:
                c = n.get("content") or n
                when = datetime.fromisoformat((c.get("pubDate") or "").replace("Z", "+00:00"))
                if when >= cutoff and c.get("title"):
                    r["news"] = c["title"]
                    break
        except Exception as e:
            print(f"  pre-market news {r['symbol']} failed: {e}")


def facts(pm):
    """FACTS lines for the brief (each number stated once, next to its name, so the fact-check can match it)."""
    if not pm:
        return []
    sg = lambda v: f"{'+' if v >= 0 else ''}{v:.2f}%"
    out = [f"PRE-MARKET as of {pm['time']} (the regular session has not opened yet; these are pre-market moves, not today's close)"]
    for f in pm["futures"]:
        out.append(f"{f['name']} {sg(f['pct'])} at {f['last']:,.2f}")
    if pm["overseas"]:
        out.append("Overseas: " + "; ".join(f"{o['name']} {sg(o['pct'])}" for o in pm["overseas"]))
    for lab, rows in (("Pre-market gainer", pm["gainers"]), ("Pre-market loser", pm["losers"])):
        for m in rows[:6]:
            out.append(f"{lab}: {m['symbol']} {sg(m['pct'])} pre-market at ${m['pre']:,.2f}" + (f" - latest headline (may be unrelated to the move): {m['news']}" if m.get("news") else ""))
    if pm["economy"]:
        out.append("Today's U.S. economic releases (ET): " + "; ".join(f"{e['et']} {e['event']}" + (f" (expected {e['consensus']})" if e.get("consensus") else "")
                                                       for e in pm["economy"][:8]))
    if pm["earnings_before_open"]:
        out.append("Reporting earnings before the open today: " + ", ".join(e["symbol"] for e in pm["earnings_before_open"][:12]))
    if pm["earnings_after_close"]:
        out.append("Reporting earnings after the close today: " + ", ".join(e["symbol"] for e in pm["earnings_after_close"][:12]))
    return out


def meta_moves(pm):
    """Up/down signs the fact-check should use for pre-market sentences (tickers and futures)."""
    out = {m["symbol"]: m["pct"] for m in pm.get("gainers", []) + pm.get("losers", [])}
    return out
