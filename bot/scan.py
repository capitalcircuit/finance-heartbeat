"""Market scanner: ~3,300 US stocks x ~100 metrics for day traders, swing traders and long-term / fund-style screening.

Writes docs/scan.json (what the screener page loads), docs/scan/<first letter>.json (stock pages) and docs/scan_state.json (working state; both live on the `live` branch).
How it stays fast enough for a run every 10 minutes:
  - universe: one Nasdaq request a day (all listed stocks), filtered to real companies people can trade;
  - live bar (price, open, high, low, volume, pre-market): Yahoo quotes, every run;
  - daily history: each stock's year of candles is boiled down to a small "base" after each trading day (within a time budget per
    run). Today's live bar is added to that base, so moving averages, RSI, ATR etc. are exact and current without re-downloading;
  - company stats (float, short interest, margins, estimates): refreshed on a rolling basis, oldest first;
  - SEC-statement scores (Piotroski, Altman, ROIC, accruals) exist for S&P 500 companies only, from docs/fin.
Rule: a value that can't be computed honestly is None (shown as a dash and never matches a filter). Nothing is estimated silently.
"""
import json
import math
import re
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from . import fundamentals, quotes
from .util import http

ET = ZoneInfo("America/New_York")
FUNDS = re.compile(r"\bfunds?\b|\bSPAC\b|\bacquisitions? |acquisition$|opportunity vehicle|^sprott physical|^(blackrock|nuveen|eaton vance|invesco|abrdn|aberdeen|virtus|pimco|john hancock|gabelli|calamos|western asset|allspring|flaherty|franklin|putnam|mfs|dws|blackstone|kkr|tortoise|guggenheim|first trust)\b.*\btrust\b", re.I)
NOT_COMMON = re.compile(r"\b(warrants?|rights?|units?|preferred|preference|debentures?|notes? due|subordinated|% |blank check|acquisition (corp|co|inc|company)|"
                        r"(municipal|income|bond|credit|opportunit\w+|equity|dividend|high yield|term) (fund|trust)|closed.end|etf|etn)\b", re.I)
GICS = {"Technology": "Information Technology", "Financial Services": "Financials", "Finance": "Financials", "Consumer Cyclical": "Consumer Discretionary",
        "Consumer Defensive": "Consumer Staples", "Healthcare": "Health Care", "Basic Materials": "Materials", "Telecommunications": "Communication Services"}
SUFFIX = re.compile(r"\s+(New York Registry|NY Registry|(Un)?spon?s\w+|Sponos\w+|ADRs?\b|Common Stock|Class [A-Z]|Ordinary Shares?|Common Shares?|American Depositary|ADS|Depositary|\(|Subordinate|Series [A-Z]).*$", re.I)
PER_RUN = 600             # company lookups per run: Yahoo blocks an address that asks for thousands in a row (seen 2026-12-12)
BASE_V, STATS_V = 1, 2     # bump when base() / one_stats() gain fields
num = lambda v: float(re.sub(r"[$,%]", "", str(v or "")) or 0)


def _finite(v):
    return v is not None and not isinstance(v, str) and math.isfinite(v)


def universe(sp, old=None):
    """{symbol: [name, sector, industry, country]}: S&P 500 (always) + listed common stocks with enough trading to matter.
    From Yahoo's screener (Nasdaq's stock list stopped answering GitHub on 2026-12-17). A stock already on the list stays
    until Yahoo shows it below the limits: the screener leaves a few out (no market value on file that day)."""
    import yfinance as yf
    Q = yf.EquityQuery
    want = Q("and", [Q("eq", ["region", "us"]), Q("is-in", ["exchange", "NMS", "NYQ", "NGM", "NCM", "ASE"]), Q("gte", ["intradayprice", 0.01])])
    page = lambda at: yf.screen(want, size=250, offset=at, sortField="ticker", sortAsc=True)
    first = page(0)
    rows = {x["symbol"]: x for x in first["quotes"]}
    with ThreadPoolExecutor(4) as ex:
        for p in ex.map(page, range(250, min(first["total"], 12000), 250)):
            rows.update((x["symbol"], x) for x in p["quotes"])
    if len(rows) < 3000:
        raise RuntimeError(f"stock list looks wrong: {len(rows)} stocks")
    old, out = old or {}, {}
    for s in {*rows, *old}:
        x = rows.get(s)
        cap, px = num((x or {}).get("marketCap")), num((x or {}).get("regularMarketPrice"))
        if not x or not cap or not px:
            if s in old:
                out[s] = old[s]
            continue
        dv, n = px * max(num(x.get("averageDailyVolume3Month")), num(x.get("regularMarketVolume"))), x.get("longName") or x.get("shortName") or ""
        k = .5 if s in old else 1     # stocks near a limit don't come and go every day
        if s not in sp and not (px >= k and ((cap >= 3e8 * k and dv >= 5e5 * k) or (cap >= 2e7 * k and dv >= 3e6 * k))):
            continue
        if s in old:
            out[s] = old[s]
        elif s in sp or re.fullmatch(r"[A-Z]{1,5}", s) and n and not NOT_COMMON.search(n) and not FUNDS.search(n) \
                and not (num(x.get("fiftyTwoWeekLow")) >= 9 and num(x.get("fiftyTwoWeekHigh")) <= 12.5 and not num(x.get("trailingAnnualDividendRate"))):   # a shell still at its $10 trust value
            out[s] = [SUFFIX.sub("", n).strip(" ,-")[:90] or s, "", "", ""]   # sector, industry and country come with the company stats
    if len(out) < 1500:
        raise RuntimeError(f"universe looks wrong: {len(out)} stocks")
    for s, (n, sec) in sp.items():
        out[s] = [n, sec, out.get(s, ["", "", "", ""])[2], out.get(s, ["", "", "", "United States"])[3]]
    return out


# ---------------------------------------------------------------- daily history -> a small base the live bar is added to
def _wilder(a, n):
    e = a[0]
    for x in a[1:]:
        e += (x - e) / n
    return float(e)


def _ema(a, n):
    k, e, out = 2 / (n + 1), a[0], []
    for x in a:
        e += (x - e) * k
        out.append(e)
    return out


def base(d, o, h, l, c, v, spy):
    """Everything needed to add one more bar. Arrays end at the last COMPLETED day `d[-1]`. spy = {date: close}."""
    n = len(c)
    if n < 30:
        return None
    dc = np.diff(c)
    ret = dc / c[:-1]
    up, dn = np.clip(dc, 0, None), np.clip(-dc, 0, None)
    tr = np.maximum(h[1:] - l[1:], np.maximum(abs(h[1:] - c[:-1]), abs(l[1:] - c[:-1])))
    hm, lm = h[1:] - h[:-1], l[:-1] - l[1:]
    pdm, ndm = np.where((hm > lm) & (hm > 0), hm, 0), np.where((lm > hm) & (lm > 0), lm, 0)
    trs, ps, ns, adx = tr[0], pdm[0], ndm[0], None
    for i in range(1, len(tr)):
        trs, ps, ns = trs + (tr[i] - trs) / 14, ps + (pdm[i] - ps) / 14, ns + (ndm[i] - ns) / 14
        if i >= 14 and trs > 0 and ps + ns > 0:
            dx = 100 * abs(ps - ns) / (ps + ns)
            adx = dx if adx is None else adx + (dx - adx) / 14
    e12, e26 = _ema(c, 12), _ema(c, 26)
    sig = _ema([a - b for a, b in zip(e12, e26)], 9)[-1]
    back = lambda k: float(c[-k]) if n >= k else None          # the close k bars before the NEXT bar
    tail = lambda a, k: float(a[-(k - 1):].sum()) if n >= k - 1 else None   # k-bar sum minus the bar still to come
    v50 = v[-50:]
    updays, dndays = v50[1:][dc[-(len(v50) - 1):] > 0].sum(), v50[1:][dc[-(len(v50) - 1):] < 0].sum()
    streak = 0
    for x in dc[::-1]:
        if x == 0 or (streak and (x > 0) != (streak > 0)):
            break
        streak += 1 if x > 0 else -1
    b = {"d": d[-1], "n": n, "c": float(c[-1]), "h": float(h[-1]), "l": float(l[-1]),
         "s": {k: tail(c, k) for k in (10, 20, 50, 150, 200)}, "q20": float((c[-19:] ** 2).sum()),
         "e9": _ema(c, 9)[-1], "e21": _ema(c, 21)[-1], "e12": e12[-1], "e26": e26[-1], "sig": sig,
         "u": _wilder(up, 14), "w": _wilder(dn, 14), "u2": _wilder(up, 2), "w2": _wilder(dn, 2),
         "atr": _wilder(tr, 14), "ps": float(ps), "ns": float(ns), "adx": adx, "h13": float(h[-13:].max()), "l13": float(l[-13:].min()),
         "b": {k: back(k) for k in (5, 10, 21, 63, 126, 189, 252)},
         "hi": float(h[-251:].max()), "lo": float(l[-251:].min()), "full": n >= 245, "h20": float(h[-20:].max()), "l20": float(l[-20:].min()), "h50": float(h[-50:].max()),
         "v20": float(v[-20:].mean()), "adr": float((h[-20:] / l[-20:] - 1).mean() * 100),
         "m200": float(c[-220:-20].mean()) if n >= 220 else None, "ud": float(updays / dndays) if dndays > 0 else None, "st": streak,
         "r6": float((h[-6:] - l[-6:]).min()), "t10": float((h[-10:].max() - l[-10:].min()) / c[-1] * 100),
         "vc": float(ret[-10:].std() / ret[-60:].std()) if n > 60 and ret[-60:].std() > 0 else None,
         "v30": float(ret[-30:].std() * math.sqrt(252) * 100), "v1": float(ret[-251:].std() * math.sqrt(252) * 100) if n >= 200 else None,
         "ma30": tail(c, 30)}
    yr = [x for dd, x in zip(d, c) if dd < d[-1][:4]]
    b["y0"] = float(yr[-1]) if yr else None
    b["yr"] = d[-1][:4]
    pk = np.maximum.accumulate(c[-252:])
    b["dd"] = float(((c[-252:] / pk) - 1).min() * 100) if n >= 200 else None
    sr = [(ret[i], spy[d[i + 1]] / spy[d[i]] - 1) for i in range(max(0, n - 253), n - 1) if d[i] in spy and d[i + 1] in spy]
    if len(sr) >= 150:
        a, m = np.array(sr).T
        b["beta"] = float(np.cov(a, m)[0, 1] / m.var(ddof=1))
        b["cor"] = float(np.corrcoef(a, m)[0, 1]) if a.std() > 0 else None
        b["ivol"] = float((a - b["beta"] * m).std() * math.sqrt(252) * 100)
    b["sp"] = [float(x) for x in c[-47:]]
    return _slim(b)


def _slim(x, k=6):
    if isinstance(x, dict):
        return {a: _slim(b, k) for a, b in x.items()}
    if isinstance(x, list):
        return [_slim(b, k) for b in x]
    return float(f"{x:.{k}g}") if isinstance(x, float) and math.isfinite(x) else (None if isinstance(x, float) else x)


def _bars(df):
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    df = df[(df["Close"] > 0) & (df["Low"] > 0)]
    return [x.strftime("%Y-%m-%d") for x in df.index], *(df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close", "Volume"))


def history(syms, q, sess, closed, bases, budget):
    """Refresh bases for stocks that need it, `budget` seconds at most. A base pair: "a" ends the day before the current session,
    "b" (after the close) includes it, ready for the next session."""
    import yfinance as yf
    t0, start, done = time.time(), (date.today() - timedelta(days=400)).isoformat(), 0
    spy_df = yf.download("SPY", start=start, interval="1d", progress=False, auto_adjust=True, multi_level_index=False)
    sd, *_, sc, _v = _bars(spy_df)
    spy = dict(zip(sd, map(float, sc)))
    prev = max(x for x in sd if x < sess)
    split = lambda s: (lambda r: r is not None and not 0.8 < r < 1.25)(_ratio(q.get(s, {}).get("regularMarketPreviousClose"), _pick(bases.get(s), sess)))
    need = [s for s in syms if s in q and (lambda b: not b or b.get("v") != BASE_V or (b.get("a") or {}).get("d") != prev and (b.get("b") or {}).get("d") != prev
            or (closed and (b.get("b") or {}).get("d") != sess) or (split(s) and b.get("t") != date.today().isoformat()))(bases.get(s))
            and (bases.get(s) or {}).get("x") != sess + str(closed)]
    need.sort(key=lambda s: -(q[s].get("regularMarketPrice") or 0) * (q[s].get("regularMarketVolume") or 0))   # busiest stocks first
    for i in range(0, len(need), 120):
        if time.time() - t0 > budget:
            break
        chunk = need[i:i + 120]
        df = yf.download(chunk, start=start, interval="1d", group_by="ticker", progress=False, auto_adjust=True, threads=12)
        got = 0
        for s in chunk:
            try:
                d, o, h, l, c, v = _bars(df[s])
            except Exception:
                continue
            k = len([x for x in d if x < sess])
            if not k:
                continue
            a = base(d[:k], o[:k], h[:k], l[:k], c[:k], v[:k], spy)
            rec = {"v": BASE_V, "t": date.today().isoformat(), "a": a, "x": None if a and a["d"] == prev else sess + str(closed)}   # x: nothing better today
            if closed and a:
                x = q[s]
                if len(d) == k and _day(x) == sess and all(x.get(f) for f in ("regularMarketOpen", "regularMarketDayHigh", "regularMarketDayLow")):   # not in the history yet: use the quote
                    d = d + [sess]
                    o, h, l, c, v = (np.append(arr, float(x[f] or 0)) for arr, f in ((o, "regularMarketOpen"), (h, "regularMarketDayHigh"), (l, "regularMarketDayLow"),
                                                                                   (c, "regularMarketPrice"), (v, "regularMarketVolume")))
                if d[-1] == sess:
                    rec["b"] = base(d, o, h, l, c, v, spy)
                else:
                    rec["x"] = sess + str(closed)
            bases[s] = rec
            got += 1
        done += got
        if got < len(chunk) * 0.3:   # Yahoo is refusing: stop, keep the old bases, try again next run
            print(f"  scan: history stopped, {got}/{len(chunk)} answered")
            break
    print(f"  scan: history {done}/{len(need)} refreshed in {time.time() - t0:.0f}s")


def _day(x):
    return datetime.fromtimestamp(x["regularMarketTime"], ET).strftime("%Y-%m-%d")


def _pick(rec, sess):
    """The newest base that ends before the current session."""
    c = [b for b in ((rec or {}).get("a"), (rec or {}).get("b")) if b and b["d"] < sess]
    return max(c, key=lambda b: b["d"]) if c else None


def _ratio(prev, b):
    return prev / b["c"] if prev and b and b["c"] else None


# ---------------------------------------------------------------- company stats (rolling refresh)
def one_stats(s, op, crumb, profile):
    mods = "financialData,defaultKeyStatistics,earningsTrend,earningsHistory,summaryDetail,calendarEvents" + (",assetProfile" if profile else "")
    j = json.loads(op.open(f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{urllib.parse.quote(s)}?modules={mods}"
                           f"&crumb={urllib.parse.quote(crumb)}", timeout=15).read())["quoteSummary"]["result"][0]
    raw = lambda m, k: (lambda x: x.get("raw") if isinstance(x, dict) else x)((j.get(m) or {}).get(k))
    F, K = (lambda k: raw("financialData", k)), (lambda k: raw("defaultKeyStatistics", k))
    r = {k: F(y) for k, y in dict(cash="totalCash", debt="totalDebt", ebitda="ebitda", rev="totalRevenue", gp="grossProfits", fcf="freeCashflow", ocf="operatingCashflow",
         de="debtToEquity", cr="currentRatio", qr="quickRatio", roa="returnOnAssets", roe="returnOnEquity", gm="grossMargins", om="operatingMargins", nm="profitMargins",
         em="ebitdaMargins", rg="revenueGrowth", eg="earningsGrowth", tgt="targetMeanPrice", rec="recommendationMean", na="numberOfAnalystOpinions", cur="financialCurrency").items()}
    r.update({k: K(y) for k, y in dict(fl="floatShares", so="sharesOutstanding", ss="sharesShort", ssp="sharesShortPriorMonth", sr="shortRatio", sf="shortPercentOfFloat",
              ih="heldPercentInsiders", nh="heldPercentInstitutions", peg="pegRatio", sd="dateShortInterest", ld="lastDividendValue", ldd="lastDividendDate").items()})
    r.update(xd=raw("calendarEvents", "exDividendDate") or raw("summaryDetail", "exDividendDate"), pd=raw("calendarEvents", "dividendDate"), dr=raw("summaryDetail", "dividendRate"))   # for the calendar
    for t in (j.get("earningsTrend") or {}).get("trend") or []:
        e = t.get("epsTrend") or {}
        g = lambda k: (e.get(k) or {}).get("raw") if isinstance(e.get(k), dict) else e.get(k)
        if t.get("period") == "0y" and g("current") is not None and g("30daysAgo") and abs(g("30daysAgo")) >= 0.1:
            r["rv"] = (g("current") - g("30daysAgo")) / abs(g("30daysAgo")) * 100
    old = min(((x["quarter"]["raw"], x["epsActual"]["raw"]) for x in (j.get("earningsHistory") or {}).get("history") or []
               if (x.get("quarter") or {}).get("raw") and (x.get("epsActual") or {}).get("raw") is not None), default=None)
    if old:   # EPS of the oldest quarter on file: last year's figure for the next report (the calendar checks the date)
        r["yq"], r["ye"] = old
    h = [x for x in (j.get("earningsHistory") or {}).get("history") or [] if (x.get("surprisePercent") or {}).get("raw") is not None]
    if h:
        r["su"] = h[-1]["surprisePercent"]["raw"] * 100
    if profile:
        p = j.get("assetProfile") or {}
        r["sec"], r["ind"], r["co"] = GICS.get(p.get("sector"), p.get("sector")), p.get("industry"), p.get("country")
    return {k: v for k, v in r.items() if v is not None}


def stats(syms, st, budget):
    now, t0 = time.time(), time.time()
    due = sorted((s for s in syms if now - st.get(s, {}).get("t", 0) > 22 * 3600 or st[s].get("v") != STATS_V), key=lambda s: st.get(s, {}).get("t", 0))[:PER_RUN]
    op, crumb = quotes._session()
    fails = []

    def one(s):
        if time.time() - t0 > budget or len(fails) > 60:
            return s, None
        old = st.get(s, {})
        prof = not old.get("sec") or now - old.get("pt", 0) > 30 * 86400
        try:
            r = one_stats(s, op, crumb, prof)
            r.update(t=round(now), v=STATS_V, pt=round(now) if prof else old.get("pt"))
            return s, {**{k: old[k] for k in ("sec", "ind", "co") if k in old}, **r}
        except Exception as e:
            fails.append(str(e)[:60])
            if "404" in str(e):
                return s, {**old, "t": round(now), "v": STATS_V}
            return s, None
    with ThreadPoolExecutor(4) as ex:
        new = {s: r for s, r in ex.map(one, due) if r}
    st.update(new)
    print(f"  scan: company stats {len(new)}/{len(due)} refreshed in {time.time() - t0:.0f}s, {len(fails)} failed {fails[:2]}")


# ---------------------------------------------------------------- SEC statement scores (S&P 500)
def sec_scores(f, cap, sector, debt=None, cash=None):
    """Piotroski F (needs all 9 tests), Altman Z (not for financials, real estate or utilities), ROIC, gross profit / assets, accruals, 3-year growth."""
    A, T = f["annual"]["rows"], f["ttm"]
    y = lambda k, i=-1: (A.get(k) or [None] * 9)[i] if len(A.get(k) or []) >= -i else None
    div = lambda a, b: a / b if a is not None and b else None
    out = {}
    a0, a1, a2 = y("assets"), y("assets", -2), y("assets", -3)
    lev = lambda i: div(y("ltdebt", i), y("assets", i))
    t = [(div(y("netinc"), a1), 0), (y("ocf"), 0), (div(y("netinc"), a1), div(y("netinc", -2), a2)), (y("ocf"), y("netinc")),
         (div(y("cur_assets"), y("cur_liab")), div(y("cur_assets", -2), y("cur_liab", -2))), (div(y("gross"), y("revenue")), div(y("gross", -2), y("revenue", -2))),
         (div(y("revenue"), a1), div(y("revenue", -2), a2))]
    sh, lv = (y("shares"), y("shares", -2)), (lev(-1), lev(-2))
    if all(p is not None and q is not None for p, q in t + [sh, lv]):
        out["fs"] = sum(p > q for p, q in t) + (sh[0] <= sh[1] * 1.001) + (lv[0] <= lv[1])
    if sector not in ("Financials", "Real Estate", "Utilities"):
        if None not in (T.get("cur_assets"), T.get("cur_liab"), T.get("retained"), T.get("opinc"), T.get("revenue"), T.get("liab"), cap) and T.get("assets") and T["liab"] > 0:
            out["az"] = (1.2 * (T["cur_assets"] - T["cur_liab"]) + 1.4 * T["retained"] + 3.3 * T["opinc"] + T["revenue"]) / T["assets"] + 0.6 * cap / T["liab"]
        tax, pre = y("tax"), y("pretax")
        rate = min(max(tax / pre, 0), 0.35) if tax is not None and pre and pre > 0 else 0.21
        # debt and cash from the quote provider: SEC debt tags miss whole units (Ford Credit)
        ic = T["equity"] + debt - cash if T.get("equity") and debt is not None and cash is not None else 0
        if T.get("opinc") is not None and ic > 0.1 * (T.get("assets") or 1e18):
            out["ri"] = T["opinc"] * (1 - rate) / ic * 100
        if T.get("gross") is not None and T.get("assets"):
            out["ga"] = T["gross"] / T["assets"] * 100
    if None not in (T.get("netinc"), T.get("ocf")) and T.get("assets") and sector != "Financials":
        out["ac"] = (T["netinc"] - T["ocf"]) / T["assets"] * 100
    r0, r3 = y("revenue"), y("revenue", -4)
    if r0 and r3 and r0 > 0 and r3 > 0:
        out["r3"] = ((r0 / r3) ** (1 / 3) - 1) * 100
    if sh[0] and sh[1] and 0.5 < sh[0] / sh[1] < 2:
        out["shc"] = (sh[0] / sh[1] - 1) * 100
    return out


def managers(inst_dir):
    """{ticker: managers that added minus managers that cut last quarter}, among the large 13F filers we track."""
    net = {}
    for p in Path(inst_dir).glob("[a-z0-9]*.json"):
        for h in json.loads(p.read_text()).get("h") or []:
            t, sh, ps = h.get("t"), h.get("sh"), h.get("psh")
            if t and sh and (ps is None or abs(sh / ps - 1 if ps else 1) > 0.02):
                net[t] = net.get(t, 0) + (1 if not ps or sh > ps else -1)
    return net


# ---------------------------------------------------------------- intraday (busiest names only)
def intraday(syms):
    """VWAP and the first-15-minute range from today's 5-minute candles."""
    import yfinance as yf
    out = {}
    df = yf.download(syms, period="1d", interval="5m", group_by="ticker", progress=False, auto_adjust=False, prepost=False, threads=12)
    for s in syms:
        try:
            d, o, h, l, c, v = _bars(df[s])
        except Exception:
            continue
        if len(c) >= 3 and v.sum() > 0:
            out[s] = {"d": d[-1], "vw": float(((h + l + c) / 3 * v).sum() / v.sum()), "oh": float(h[:3].max()), "ol": float(l[:3].min()), "k": len(c)}
    return out


# Share of a normal day's volume traded by each half hour after the open (measured with research/volume_curve.py)
VOL_CURVE = [0, .1, .169, .228, .282, .333, .379, .417, .455, .496, .543, .591, .648, .822]


def vol_share(now, sess, closed):
    if closed or now.strftime("%Y-%m-%d") != sess:
        return 1.0
    m = (now.hour * 60 + now.minute) - 570 - 15   # Yahoo's volume can lag 15 minutes
    if m < 10:
        return None
    i = min(m / 30, 13)
    k = int(i)
    return 1.0 if k >= 13 else VOL_CURVE[k] + (VOL_CURVE[k + 1] - VOL_CURVE[k]) * (i - k)


# ---------------------------------------------------------------- one row
def row(s, u, x, b, st, share, sess):
    p, o, h, l, v = (x.get(k) for k in ("regularMarketPrice", "regularMarketOpen", "regularMarketDayHigh", "regularMarketDayLow", "regularMarketVolume"))
    prev = x.get("regularMarketPreviousClose")
    pc = lambda a, c: (a / c - 1) * 100 if a is not None and c else None
    cap = x.get("marketCap")
    r = {"s": s, "n": u[0], "sec": st.get("sec") if not u[4] and st.get("sec") else u[1], "ind": st.get("ind") or u[2], "co": st.get("co") or u[3], "sp": 1 if u[4] else 0,
         "p": p, "d1": x.get("regularMarketChangePercent"), "cap": cap, "v": v, "dv": v * p if v is not None else None,
         "gap": pc(o, prev) if o else None, "chgo": pc(p, o) if o else None, "pos": (p - l) / (h - l) * 100 if h and l and h > l else None,
         "rng": (h / l - 1) * 100 if h and l else None, "pm": x.get("preMarketChangePercent") if x.get("preMarketTime") else None,
         "ah": x.get("postMarketChangePercent") if x.get("postMarketTime") and x["postMarketTime"] > x["regularMarketTime"] else None}
    # --- price history + today's bar
    if b and h and l and not (_ratio(prev, b) and not 0.8 < _ratio(prev, b) < 1.25):
        sma = lambda k: (b["s"][k] + p) / k if b["s"].get(k) is not None else None
        atr = b["atr"] + (max(h - l, abs(h - b["c"]), abs(l - b["c"])) - b["atr"]) / 14
        ch = p - b["c"]
        rsi = lambda u_, w_, n: (lambda a, z: 100 * a / (a + z) if a + z > 0 else 50)(u_ + (max(ch, 0) - u_) / n, w_ + (max(-ch, 0) - w_) / n)
        hi, lo = max(b["hi"], h), min(b["lo"], l)
        s20, s50, s150, s200 = sma(20), sma(50), sma(150), sma(200)
        sd = math.sqrt(max((b["q20"] + p * p) / 20 - s20 * s20, 0)) if s20 else 0
        e12, e26 = b["e12"] + (p - b["e12"]) * 2 / 13, b["e26"] + (p - b["e26"]) * 2 / 27
        macd, pm = e12 - e26, b["e12"] - b["e26"]
        sig = b["sig"] + (macd - b["sig"]) * 2 / 10
        bk = b["b"]
        h14, l14 = max(b["h13"], h), min(b["l13"], l)
        r.update(w1=pc(p, bk[5]), m1=pc(p, bk[21]), m3=pc(p, bk[63]), m6=pc(p, bk[126]), y1=pc(p, bk[252]), ytd=pc(p, b["y0"] if b["yr"] == sess[:4] else b["c"]),
                 mom=pc(bk[21], bk[252]), atr=atr, atrp=atr / p * 100, adr=b["adr"], rat=(h - l) / b["atr"] * 100 if b["atr"] else None,
                 rv=v / (b["v20"] * share) if v is not None and b["v20"] and share else None, av=b["v20"], adv=b["v20"] * p,
                 t9=pc(p, b["e9"] + (p - b["e9"]) * 0.2), t21=pc(p, b["e21"] + (p - b["e21"]) * 2 / 22), t20=pc(p, s20), t50=pc(p, s50), t150=pc(p, s150), t200=pc(p, s200),
                 x50=pc(s50, s200), sl200=pc(s200, b["m200"]), rsi=rsi(b["u"], b["w"], 14), rsi2=rsi(b["u2"], b["w2"], 2),
                 sk=(p - l14) / (h14 - l14) * 100 if h14 > l14 else None, mh=(macd - sig) / p * 100, mx=1 if macd > sig and pm <= b["sig"] else -1 if macd < sig and pm >= b["sig"] else 0,
                 bb=(p - (s20 - 2 * sd)) / (4 * sd) * 100 if sd else None, bw=4 * sd / s20 * 100 if sd else None,
                 hi=pc(p, hi) if b["full"] else None, lo=pc(p, lo) if b["full"] else None, b20=pc(p, b["h20"]), b20l=pc(p, b["l20"]),
                 tt10=b["t10"], vc=b["vc"], ud=b["ud"], vol=b["v30"], vol1=b["v1"], beta=b.get("beta"), cor=b.get("cor"), iv=b.get("ivol"), dd=b["dd"],
                 nr7=1 if h - l < b["r6"] else 0, isd=1 if h < b["h"] and l > b["l"] else 0, b30=pc(p, sma(30) if b["s"].get(30) else (b["ma30"] + p) / 30 if b.get("ma30") else None),
                 st=(b["st"] + 1 if b["st"] > 0 else 1) if ch > 0 else (b["st"] - 1 if b["st"] < 0 else -1) if ch < 0 else 0)
        up, dm = h - b["h"], b["l"] - l
        tr = max(h - l, abs(h - b["c"]), abs(l - b["c"]))
        ps, ns = b["ps"] + ((up if up > dm and up > 0 else 0) - b["ps"]) / 14, b["ns"] + ((dm if dm > up and dm > 0 else 0) - b["ns"]) / 14
        if b["adx"] is not None and ps + ns > 0 and tr:
            r["adx"] = b["adx"] + (100 * abs(ps - ns) / (ps + ns) - b["adx"]) / 14
        if None not in (bk[63], bk[126], bk[189], bk[252]):
            r["_rs"] = 2 * p / bk[63] + p / bk[126] + p / bk[189] + p / bk[252]
        if None not in (s50, s150, s200, b["m200"]) and b["full"]:   # trend template, rules 1-7; the 8th (relative strength >= 70) is added later
            r["tt"] = sum([p > s150 and p > s200, s150 > s200, s200 > b["m200"], s50 > s150 and s50 > s200, p > s50, p >= lo * 1.3, p >= hi * 0.75])
        cl = b["sp"] + [p]
        mn, mx = min(cl), max(cl)
        r["k"] = "".join(chr(48 + round((z - mn) / (mx - mn) * 74)) if mx > mn else "U" for z in cl)   # 48-point sparkline, one character each
    # --- company stats
    usd = st.get("cur", "USD") == "USD"      # foreign filers report in their own currency: dollar ratios would be wrong
    g = lambda k, m=1: st[k] * m if _finite(st.get(k)) else None
    fl = g("fl") if g("fl") and cap and 0.02 <= g("fl") * p / cap <= 1.05 else None   # outside that = share classes mixed up (BRK-B)
    fin = r["sec"] == "Financials"
    ev = cap + g("debt") - g("cash") if usd and cap and g("debt") is not None and g("cash") is not None and not fin else None
    pos = lambda a, c, hi_=1e4: a / c if a is not None and c and c > 0 and abs(a / c) < hi_ else None
    eps, ef, ec = x.get("epsTrailingTwelveMonths"), x.get("epsForward"), x.get("epsCurrentYear")
    sf = g("sf", 100) or (g("ss") / fl * 100 if g("ss") and fl else None)
    r.update(fl=fl, ft=v / fl * 100 if v is not None and fl else None, sf=sf if sf is not None and sf < 150 else None, dtc=g("sr"),
             ssc=(g("ss") / g("ssp") - 1) * 100 if g("ss") and g("ssp") else None, ih=g("ih", 100), nh=min(g("nh", 100), 100) if g("nh") else None,
             pe=x.get("trailingPE") if usd and (eps or 0) > 0 else None, fpe=pos(p, ef) if usd else None, peg=g("peg") if (g("peg") or 0) > 0 else None,
             ps=pos(cap, g("rev")) if usd else None, pb=x.get("priceToBook") if usd and (x.get("priceToBook") or 0) > 0 else None,
             ee=pos(ev, g("ebitda")) if ev and ev > 0 else None, es=pos(ev, g("rev")) if ev and ev > 0 else None,
             ey=eps / p * 100 if eps is not None and usd else None, fy=g("fcf") / cap * 100 if usd and cap and g("fcf") is not None and not fin else None,
             dy=x.get("dividendYield"), gm=g("gm", 100) if not fin and g("gm") else None, om=g("om", 100), nm=g("nm", 100), em=g("em", 100) if not fin else None,
             roe=g("roe", 100), roa=g("roa", 100), rg=g("rg", 100), eg=g("eg", 100), fg=pc(ef, ec) if ef is not None and ec and ec > 0 else None,
             de=g("de", .01), cr=g("cr"), qr=g("qr"), nd=(g("debt") - g("cash")) / g("ebitda") if ev is not None and (g("ebitda") or 0) > 0 else None,
             up=pc(g("tgt"), p) if usd and g("na") and g("na") >= 3 else None, rec=g("rec") if (g("na") or 0) >= 3 else None, na=g("na"), er=g("rv"), su=g("su"))
    for k in ("gm", "om", "nm", "em"):
        if r[k] is not None and not -1000 <= r[k] <= 100:
            r[k] = None
    if r["roe"] is not None and abs(r["roe"]) > 500:
        r["roe"] = None
    for k in ("rg", "eg", "fg"):
        if r[k] is not None and abs(r[k]) > 2000:
            r[k] = None
    t = x.get("earningsTimestampStart") or x.get("earningsTimestamp")
    if t:
        n = (datetime.fromtimestamp(t, ET).date() - datetime.now(ET).date()).days
        r["ed"] = n if 0 <= n <= 120 else None
        r["ede"] = 1 if x.get("isEarningsDateEstimate") else 0
    return r


def _ranks(rows, val, put, floor=None):
    """Percentile 1-99 among stocks that have the value."""
    v = sorted((val(r), i) for i, r in enumerate(rows) if val(r) is not None and (floor is None or floor(r)))
    for k, (_, i) in enumerate(v):
        rows[i][put] = 1 + round(98 * k / max(len(v) - 1, 1))


def scores(rows):
    _ranks(rows, lambda r: r.get("_rs"), "rs")
    for r in rows:
        if r.get("tt") is not None and r.get("rs") is not None:
            r["tt"] += r["rs"] >= 70
        else:
            r["tt"] = None
    big = lambda r: (r.get("cap") or 0) >= 3e8
    inv = lambda k: lambda r: -r[k] if r.get(k) is not None else None
    get = lambda k: lambda r: r.get(k)
    parts = {"fv": [get("ey"), get("fy"), inv("ee"), inv("ps")], "fq": [get("roe"), get("roa"), get("om"), inv("de")], "fm": [get("mom"), get("m6")],
             "flv": [inv("vol1"), inv("beta")], "fgr": [get("rg"), get("eg"), get("fg")]}
    for name, fs in parts.items():
        for j, f in enumerate(fs):
            _ranks(rows, f, f"_{name}{j}", big)
        for r in rows:
            g = [r.pop(f"_{name}{j}") for j in range(len(fs)) if f"_{name}{j}" in r]
            r["_" + name] = sum(g) / len(g) if len(g) >= max(2, len(fs) - 1) else None
        _ranks(rows, get("_" + name), name)
    for r in rows:
        g = [r.get(k) for k in parts]
        r["_all"] = sum(g) / 5 if None not in g else None
    _ranks(rows, get("_all"), "fa")
    for r in rows:
        for k in [k for k in r if k.startswith("_")]:
            del r[k]


def peers(rows, n=6):
    """{symbol: [[symbol, name, cap, P/E, forward P/E, revenue growth, operating margin, 1-year change, RS rank], ...]}: the closest
    companies by market value in the same industry, at most 12x larger or smaller; if fewer than 4, filled up from the same sector."""
    groups, out = {}, {}
    for r in rows:
        if r.get("cap"):
            for k in ("ind", "sec"):
                if r.get(k):
                    groups.setdefault((k, r[k]), []).append(r)
    for r in rows:
        if not r.get("cap"):
            continue
        seen, best = {r["n"].split()[0].lower()}, []   # first word of the name: one share class per company
        for k, wide in (("ind", 12), ("sec", 12), ("sec", 100)):
            if k == "sec" and len(best) >= 4:
                break
            for x in sorted(groups.get((k, r.get(k))) or [], key=lambda x: abs(math.log(x["cap"] / r["cap"]))):
                if len(best) >= n or abs(math.log(x["cap"] / r["cap"])) > math.log(wide):
                    break
                if x["s"] != r["s"] and x["n"].split()[0].lower() not in seen:
                    seen.add(x["n"].split()[0].lower())
                    best.append(x)
        if best:
            out[r["s"]] = [[x.get(k) for k in ("s", "n", "cap", "pe", "fpe", "rg", "om", "y1", "rs")] for x in sorted(best, key=lambda x: -x["cap"])]
    return out


WHOLE = {"cap", "v", "dv", "av", "adv", "fl"}


def run(docs, sp, buys=(), congress=(), budget=(100, 40)):
    """sp = {symbol: (name, GICS sector)}; buys = insider purchases (30 days); congress = disclosed trades."""
    docs, now = Path(docs), datetime.now(ET)
    sf = docs / "scan_state.json"
    S = json.loads(sf.read_text()) if sf.exists() else {}
    if S.get("ud") != now.strftime("%Y-%m-%d") or not S.get("u"):
        try:
            S["u"], S["ud"] = universe(sp, S.get("u")), now.strftime("%Y-%m-%d")
        except Exception as e:
            print(f"  scan: universe kept from before ({e})")
            if not S.get("u"):
                raise
    U, bases, st = S["u"], S.setdefault("b", {}), S.setdefault("st", {})
    for b in bases.values():   # JSON turns number keys into text
        for side in ("a", "b"):
            if b.get(side):
                for k in ("s", "b"):
                    b[side][k] = {int(a): z for a, z in b[side][k].items()}
    q = quotes.raw(["SPY", *U])
    if len(q) < 0.6 * len(U):
        raise RuntimeError(f"only {len(q)}/{len(U)} quotes: keeping the last scan")
    sess = _day(q["SPY"])
    closed = now.strftime("%Y-%m-%d") > sess or now.hour * 60 + now.minute >= 16 * 60 + 20
    live = {s: x for s, x in q.items() if s in U and x.get("regularMarketPrice") and x.get("regularMarketTime") and _day(x) == sess and x.get("quoteType") == "EQUITY"}
    history(list(live), live, sess, closed, bases, budget[0])
    stats(list(live), st, budget[1])
    share = vol_share(now, sess, closed)
    rows = []
    for s, x in live.items():
        try:
            rows.append(row(s, U[s] + [s in sp], x, _pick(bases.get(s), sess), st.get(s, {}), share, sess))
        except Exception as e:
            print(f"  scan {s}: {type(e).__name__} {e}")
    R = {r["s"]: r for r in rows}
    busy = sorted((r for r in rows if r.get("rv") and (r.get("dv") or 0) > 5e6), key=lambda r: -(min(r["rv"], 10) * abs(r.get("d1") or 0) + math.log10(r["dv"])))[:200]
    try:
        for s, i in (intraday([r["s"] for r in busy]) if busy else {}).items():
            if i["d"] == sess:
                p = R[s]["p"]
                R[s]["vw"] = (p / i["vw"] - 1) * 100
                if i["k"] > 3:
                    R[s]["orb"] = 1 if p > i["oh"] else -1 if p < i["ol"] else 0
    except Exception as e:
        print(f"  scan: no intraday data ({e})")
    try:
        fundamentals.more([r["s"] for r in sorted(rows, key=lambda r: (r.get("co") != "United States", -(r.get("cap") or 0))) if not r["sp"] and "fund" not in (r.get("ind") or "").lower()], docs / "fin")
    except Exception as e:
        print(f"  scan: no new statements ({e})")
    for s in R:
        f = docs / "fin" / f"{s}.json"
        if f.exists():
            try:
                F = json.loads(f.read_text())
                rev, y = F["ttm"].get("revenue"), st.get(s, {})
                # outside the S&P 500: no scores if our SEC revenue and the quote provider's are far apart (wrong tag, other currency)
                if s not in sp and not (rev and y.get("rev") and y.get("cur", "USD") == "USD" and 0.75 < rev / y["rev"] < 1.33):
                    continue
                R[s].update(sec_scores(F, R[s].get("cap"), R[s]["sec"], st.get(s, {}).get("debt"), st.get(s, {}).get("cash")))
            except Exception as e:
                print(f"  scan SEC {s}: {type(e).__name__} {e}")
    for e in buys:
        if e.get("ticker") in R:
            r = R[e["ticker"]]
            r["ib"] = r.get("ib", 0) + (e.get("value") or 0)
            r.setdefault("_who", set()).add(e.get("owner"))
            r["inb"] = len(r["_who"])
    cut = (now.date() - timedelta(days=45)).isoformat()
    for t in congress:
        s = (t.get("ticker") or "").replace(".", "-")
        if s in R and t.get("type") == "BUY" and (t.get("filed") or "") >= cut:
            R[s].setdefault("_cg", set()).add(t.get("politician"))
            R[s]["cg"] = len(R[s]["_cg"])
    for s, k in managers(docs / "inst").items():
        if s in R and R[s]["sp"]:
            R[s]["mg"] = k
    scores(rows)
    for r in rows:
        for k, z in list(r.items()):
            if isinstance(z, float):
                r[k] = None if not math.isfinite(z) else round(z, 4 if z < 1 else 2) if k == "p" else round(z, 2 if abs(z) < 10 else 1 if abs(z) < 1000 else 0)
            if k in WHOLE and r[k]:
                r[k] = int(float(f"{z:.4g}"))
    rows.sort(key=lambda r: -(r.get("cap") or 0))
    cols = sorted({k for r in rows for k in r}, key=lambda k: (k != "s", k))
    (docs / "scan.json").write_text(json.dumps({"t": datetime.now(timezone.utc).isoformat(timespec="seconds"), "sess": sess, "closed": closed, "tech": sum("rsi" in r for r in rows),
                                                "stats": sum(1 for s in live if st.get(s)), "cols": cols, "rows": [[r.get(k) for k in cols] for r in rows]}, separators=(",", ":"), ensure_ascii=False))
    by = {}   # one small file per first letter, for the stock pages
    for r in rows:
        by.setdefault(r["s"][0], {})[r["s"]] = {k: z for k, z in r.items() if z is not None and k not in ("s", "k", "ind", "co")}
    for s, p in peers(rows).items():
        by[s[0]][s]["pr"] = p
    (docs / "scan").mkdir(exist_ok=True)
    for a, d in by.items():
        (docs / "scan" / f"{a}.json").write_text(json.dumps({"sess": sess, "r": d}, separators=(",", ":")))
    for d in (bases, st):
        for s in [s for s in d if s not in U]:
            del d[s]
    sf.write_text(json.dumps(S, separators=(",", ":")))
    print(f"  scan: {len(rows)} stocks, {len(cols)} columns, session {sess} {'closed' if closed else 'open'}")
    return rows
