"""What markets expect: Fed rate odds from 30-day fed funds futures, and price ranges from option prices. Payload "expect", at most once an hour.
No prediction-market data: Kalshi's developer agreement bars any use but a member's own trading, Polymarket's terms bar automated collection and market data distributors (read 2026-12-13)."""
import json, math, re, time
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from . import quotes
from .util import http

NY = ZoneInfo("America/New_York"); M = "FGHJKMNQUVXZ"
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
ASSETS = [("SPY", "S&P 500", "^GSPC"), ("QQQ", "Nasdaq-100", "^NDX"), ("IWM", "Russell 2000", "^RUT"), ("IBIT", "Bitcoin", "BTC-USD"), ("ETHA", "Ether", "ETH-USD"), ("GLD", "Gold (GLD fund)", None), ("USO", "Oil (USO fund)", None), ("TLT", "Long Treasuries (TLT fund)", None)]


def meetings():
    """Decision days of scheduled FOMC meetings, from the Fed's calendar page."""
    t = http("https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm", timeout=30).decode("utf8", "ignore"); out = []
    for y, blk in re.findall(r"(\d{4}) FOMC Meetings</a></h4>(.*?)(?=\d{4} FOMC Meetings</a></h4>|$)", t, re.S):
        for m, d in re.findall(r"fomc-meeting__month[^>]*><strong>([^<]+)</strong>.*?fomc-meeting__date[^>]*>([^<]+)<", blk, re.S):
            if not re.search("unscheduled|notation|cancel", d):
                out.append(date(int(y), MON[re.split("[/-]", m)[-1].strip()[:3]], int(re.findall(r"\d+", d)[-1])).isoformat())
    return sorted(out)


def fed(meet, today):
    """Same arithmetic as the published FedWatch method: a contract settles at the month's average rate, a decision counts from the day after."""
    r = json.loads(http("https://markets.newyorkfed.org/api/rates/unsecured/effr/last/1.json", timeout=30))["refRates"][0]
    now, lo, hi = r["percentRate"], r["targetRateFrom"], r["targetRateTo"]
    L = [date.fromisoformat(m) for m in meet if m >= today.isoformat()][:8]
    add = lambda y, m, k: ((y * 12 + m - 1 + k) // 12, (y * 12 + m - 1 + k) % 12 + 1); sym = lambda y, m: f"ZQ{M[m - 1]}{y % 100}.CBT"
    months = [add(today.year, today.month, k) for k in range(16)]; Q = quotes.raw([sym(*x) for x in months])
    avg = {x: 100 - Q[sym(*x)]["regularMarketPrice"] for x in months if (Q.get(sym(*x)) or {}).get("regularMarketPrice")}
    last = max(((Q.get(sym(*x)) or {}).get("regularMarketTime") or 0) for x in months)
    if r["effectiveDate"] <= max([m for m in meet if m < today.isoformat()] or [""]):
        raise ValueError("the overnight rate is still from before the last Fed meeting")
    cur, dist, rows, has = now, {0: 1.0}, [], {(d.year, d.month) for d in L}
    for d in L:
        k = (d.year, d.month); nx = add(*k, 1); n = (date(*nx, 1) - date(*k, 1)).days
        if nx in avg and nx not in has:
            after = avg[nx]
        elif k in avg and n - d.day >= 7:
            after = (avg[k] - cur * d.day / n) / ((n - d.day) / n)
        else:
            break
        x = (after - cur) / .25; a = math.floor(x); p = x - a; step = {a: 1 - p, a + 1: p}; new = {}
        for i, u in dist.items():
            for j, v in step.items(): new[i + j] = new.get(i + j, 0) + u * v
        dist, cur = new, after; best = max(dist, key=dist.get); pc = lambda f: round(100 * sum(v for i, v in dist.items() if f(i)))
        rows.append({"d": d.isoformat(), "r": round(after, 2), "step": [round(100 * sum(v for i, v in step.items() if f(i))) for f in (lambda i: i < 0, lambda i: i == 0, lambda i: i > 0)],
                     "vs": [pc(lambda i: i < 0), pc(lambda i: i == 0), pc(lambda i: i > 0)], "best": [round(lo + .25 * best, 2), round(hi + .25 * best, 2), round(100 * dist[best])]})
    return {"now": now, "lo": lo, "hi": hi, "on": r["effectiveDate"], "ts": last, "rows": rows}


N = lambda x: .5 * (1 + math.erf(x / 2 ** .5))


def _call(F, K, v):   # undiscounted Black price, v = sd to expiry
    d = math.log(F / K) / v + v / 2; return F * N(d) - K * N(d - v)


def curve(C, P, px, days):
    """C, P: {strike: mid price}. -> function P(price at expiry > K), or None. Out-of-the-money quotes -> volatility smile (quadratic) -> slope of the call price."""
    import numpy as np
    K = [k for k in C if k in P and abs(k / px - 1) < .04] or sorted((k for k in C if k in P), key=lambda k: abs(k - px))[:2]
    if not K: return None
    F = float(np.median([k + C[k] - P[k] for k in sorted(K, key=lambda k: abs(k - px))[:5]]))
    X, Y = [], []
    for k in sorted({*C, *P}):
        m = P.get(k) if k < F else C.get(k) + 0 if k in C else None
        if not m: continue
        c = m + F - k if k < F else m; lo, hi = 1e-4, 3.0
        for _ in range(50):
            v = (lo + hi) / 2; lo, hi = (v, hi) if _call(F, k, v) < c else (lo, v)
        if .002 < v < 2.9: X.append(math.log(k / F)); Y.append(v)
    X, Y = np.array(X), np.array(Y)
    if len(X) < 6: return None
    s = float(np.interp(0, X, Y)); ok = abs(X) < 2.2 * s; X, Y = X[ok], Y[ok]
    if len(X) < 6 or X.min() > -.8 * s or X.max() < .8 * s: return None
    w = np.exp(-(X / s) ** 2 / 4); co = np.polyfit(X, Y, 2, w=w); a, b = X.min(), X.max()
    vol = lambda k: max(float(np.polyval(co, min(max(math.log(k / F), a), b))), .3 * s)
    def above(k):
        h = k * s * .02; return min(max(-(_call(F, k + h, vol(k + h)) - _call(F, k - h, vol(k - h))) / (2 * h), 0), 1)
    return above


def _quant(above, p, px):
    lo, hi = px * .2, px * 4
    for _ in range(50):
        m = (lo + hi) / 2; lo, hi = (m, hi) if above(m) > p else (lo, m)
    return lo


def ranges(today, spot):
    import yfinance as yf
    out, ex = [], {}
    for sym, name, idx in ASSETS:
        try:
            t = yf.Ticker(sym); E = [date.fromisoformat(e) for e in t.options]; row = {"s": sym, "n": name, "px": None, "e": {}}
            third = lambda e: e.weekday() in (3, 4) and 14 <= e.day <= 21
            pick = {"w": next((e for e in E if (e - today).days >= 4 and (e.weekday() == 4 or e.weekday() == 3 and e + timedelta(days=1) not in E)), None), "m": min((e for e in E if third(e)), key=lambda e: abs((e - today).days - 30), default=None), "q": min((e for e in E if third(e)), key=lambda e: abs((e - today).days - 91), default=None)}
            for lab, e in pick.items():
                if not e: continue
                ch = t.option_chain(e.isoformat()); px = ch.underlying.get("regularMarketPrice"); ts = ch.underlying.get("regularMarketTime"); mids = []
                for df in (ch.calls, ch.puts):
                    mids.append({float(x.strike): (x.bid + x.ask) / 2 for x in df.itertuples() if x.bid > 0 and x.ask > x.bid and x.ask - x.bid <= max(.08, .25 * (x.bid + x.ask) / 2)})
                f = curve(*mids, px, (e - today).days)
                if not f: continue
                row.update(px=px, ts=ts); ex[lab] = e.isoformat()
                row["e"][lab] = {"d": e.isoformat(), "lo": round((_quant(f, .84, px) / px - 1) * 100, 1), "hi": round((_quant(f, .16, px) / px - 1) * 100, 1),
                                 "p": [round(100 * (1 - f(px * .9))), round(100 * (1 - f(px * .95))), round(100 * f(px * 1.05)), round(100 * f(px * 1.1))]}
            if row["e"]:
                row["lv"] = (spot(idx, row["ts"]) if idx else None) or (row["px"] if not idx else None); out.append(row)
        except Exception as e:
            print(f"  expected range {sym}: {str(e)[:90]}")
    return {"ex": ex, "rows": out}


def _spot(sym, ts):
    """Index or coin level at the moment the fund was last quoted."""
    if sym.startswith("^"):
        return (quotes.raw([sym]).get(sym) or {}).get("regularMarketPrice")
    import yfinance as yf
    h = yf.Ticker(sym).history(period="5d", interval="5m")["Close"].dropna(); h = h[[x.timestamp() <= ts for x in h.index]]
    return float(h.iloc[-1]) if len(h) else None


def build(data_dir):
    p = data_dir / "expect.json"; now = datetime.now(NY); today = now.date()
    try: J = json.loads(p.read_text())
    except Exception: J = {}
    if time.time() - J.get("at", 0) < 55 * 60: return J
    if now.hour >= 18: today += timedelta(days=1)
    try:
        if J.get("mday") != today.isoformat()[:7] or not J.get("meet"): J["meet"], J["mday"] = meetings(), today.isoformat()[:7]
        f = fed(J["meet"], today)
        if f["rows"]: J["fed"] = f
    except Exception as e: print(f"  fed odds: {str(e)[:90]}")
    # option quotes are only two-sided and fresh during and right after the session
    live = now.weekday() < 5 and (10, 0) <= (now.hour, now.minute) <= (16, 30)
    if live or not J.get("opt"):
        o = ranges(today, _spot)
        if len(o["rows"]) >= 4 or not J.get("opt"): J["opt"] = o
    J["at"] = int(time.time()); p.write_text(json.dumps(J, separators=(",", ":")))
    print(f"  expectations: {len((J.get('fed') or {}).get('rows', []))} Fed meetings, {len((J.get('opt') or {}).get('rows', []))} assets"); return J
