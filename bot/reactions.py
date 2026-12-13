"""How S&P 500 stocks moved after each earnings report -> docs/earnings_hist.json (on the live branch; the bot's memory, never delete it there):
{"q": {TICKER: [[day the market reacted, EPS estimate, EPS reported, close before, move that day %, next 21 trading days vs SPY %, next 63 vs SPY %, move priced in by options % or null], ... newest first]},
 "t": {TICKER: last time we asked}, "p": {TICKER: [report day, options expiry, priced move %]}}.
Seeded on 2026-12-13 with 16 reports per company (Yahoo, via yfinance). New reports are added by asking for at most a few due companies per run. Yahoo keeps no old option prices, so the
priced-in move is recorded by us, from 2026-12-13 on, in the two days before a report: the nearest-the-money call plus put of the first expiry after it."""
import json
import time
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

KEEP, PER_RUN, PRICED = 16, 8, 12
ET = ZoneInfo("America/New_York")


def days(c):
    return [x.strftime("%Y-%m-%d") for x in c.index]


def row(day, hour, est, rep, D, c, s):
    """D = trading days, c = this stock's closes, s = SPY's closes. After-hours reports count from the next day."""
    i = next((k for k, d in enumerate(D) if (d > day if hour >= 15 else d >= day)), None)
    if not i or not c[i] or not c[i - 1] or c[i] != c[i] or c[i - 1] != c[i - 1]:
        return None
    x = lambda h: round(((c[i + h] / c[i]) - (s[i + h] / s[i])) * 100, 2) if i + h < len(D) and c[i + h] == c[i + h] else None
    return [D[i], round(est, 3), round(rep, 3), round(c[i - 1], 2), round((c[i] / c[i - 1] - 1) * 100, 2), x(21), x(63), None]


def _ask(t, D, c, s, n=8):
    import yfinance as yf
    e = yf.Ticker(t).get_earnings_dates(limit=n)
    out = []
    for d, r in (e.dropna(subset=["EPS Estimate", "Reported EPS"]) if e is not None else pd.DataFrame()).iterrows():
        x = row(d.strftime("%Y-%m-%d"), d.hour, float(r["EPS Estimate"]), float(r["Reported EPS"]), D, c, s)
        if x:
            out.append(x)
    return out


def _priced(t, day, after):
    """Cost of the nearest-the-money call plus put of the first expiry that includes the reaction, % of the price."""
    import yfinance as yf
    k = yf.Ticker(t)
    e = next((x for x in k.options if (x > day if after else x >= day)), None)
    if not e or (date.fromisoformat(e) - date.fromisoformat(day)).days > 9:
        return None
    ch = k.option_chain(e)
    px = ch.underlying.get("regularMarketPrice")
    K = sorted(set(ch.calls.strike) & set(ch.puts.strike), key=lambda x: abs(x - px))
    if not px or not K:
        return None
    m = 0
    for df in (ch.calls, ch.puts):
        x = df[df.strike == K[0]].iloc[0]
        if not (x.bid > 0 and x.ask > 0) or x.ask - x.bid > .4 * (x.ask + x.bid) / 2:
            return None
        m += (x.bid + x.ask) / 2
    return [day, e, round(m / px * 100, 1)]


def run(path, C, calendar=None):
    """C = daily closes (columns = tickers, with SPY), about a year."""
    J = json.loads(path.read_text()) if path.exists() else {"q": {}, "t": {}, "p": {}}
    D, s, today, now = days(C), C["SPY"].tolist(), datetime.now(ET).date().isoformat(), time.time()
    pos, filled = {d: i for i, d in enumerate(D)}, 0
    for t, R in J["q"].items():   # fill in the months after a report as they pass
        if t in C:
            c = None
            for r in R[:3]:
                i = pos.get(r[0])
                for k, h in ((5, 21), (6, 63)):
                    if r[k] is None and i is not None and i + h < len(D):
                        c = c or C[t].tolist()
                        if c[i + h] == c[i + h] and c[i] == c[i]:
                            r[k] = round((c[i + h] / c[i] - s[i + h] / s[i]) * 100, 2); filled += 1
    last = lambda t: (J["q"].get(t) or [["2000-01-01"]])[0][0]
    ern = {e["symbol"]: e for e in (calendar or {}).get("earnings", [])}
    due = [t for t in C.columns if t != "SPY" and now - J["t"].get(t, 0) > 20 * 3600 and (date.today() - date.fromisoformat(last(t))).days >= 80 and not (t in ern and ern[t]["date"] > today)]
    due.sort(key=lambda t: J["t"].get(t, 0))
    new = 0
    for t in due[:PER_RUN]:
        J["t"][t] = int(now)
        try:
            for r in _ask(t, D, C[t].tolist(), s):
                if r[0] > last(t):
                    p = J["p"].get(t)
                    if p and 0 <= (date.fromisoformat(r[0]) - date.fromisoformat(p[0])).days <= 4:
                        r[7] = p[2]
                    J["q"].setdefault(t, []).append(r); new += 1
            J["q"][t] = sorted(J["q"].get(t, []), key=lambda r: r[0], reverse=True)[:KEEP]
        except Exception as e:
            print(f"  earnings {t}: {str(e)[:70]}")
    soon = (datetime.now(ET).date() + timedelta(days=4)).isoformat()   # over a weekend too; the last value before the report stays
    up = sorted((e for e in ern.values() if e["symbol"] in C and today <= e["date"] <= soon and (J["p"].get(e["symbol"]) or ["", "", 0, ""])[-1] != today), key=lambda e: -(e.get("cap") or 0))
    got = 0
    if 10 <= datetime.now(ET).hour < 16 and datetime.now(ET).weekday() < 5:   # quotes are only good while options trade
        for e in up[:PRICED]:
            try:
                p = _priced(e["symbol"], e["date"], (e.get("time") or "").startswith("After"))
                if p:
                    J["p"][e["symbol"]] = p + [today]; got += 1
            except Exception as x:
                print(f"  priced move {e['symbol']}: {str(x)[:70]}")
    J["p"] = {t: p for t, p in J["p"].items() if p[0] >= (date.today() - timedelta(days=120)).isoformat()}
    path.write_text(json.dumps(J, separators=(",", ":")))
    print(f"  earnings reactions: {sum(map(len, J['q'].values()))} reports, {len(due)} companies due, {new} new reports, {filled} later moves filled in, {got} priced moves noted")
    return J
