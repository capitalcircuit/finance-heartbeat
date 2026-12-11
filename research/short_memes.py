"""Shorting memecoins on Hyperliquid (daily candles since 2023, delisted coins included). Is it an edge, or just a bear market?

MEMES (fixed list, chosen by name/category before looking at results; delisted ones marked * on Hyperliquid are included).
Strategies (daily, close to close; costs: 0.045% taker + 0.10% slippage per side on every position change;
funding: shown at 0 and with shorts PAYING 20%/yr, since crowded meme shorts often pay):
  1 BASKET     : short every listed meme, equal weight, rebalanced on the 1st of each month
  2 NEW        : short each meme from day 7 after listing to day 97 (equal weight across active ones)
  3 DOWNTREND  : short a meme only while its close is below its 50-day average
  4 NEUTRAL    : strategy 1 plus an equal-dollar LONG in BTC (does meme underperformance beat the market's move?)
  5 CONTROL    : strategy 1 on NON-meme alts (is it memes, or any alt?)
A coin that stops trading (delisted) is closed at its last price. In-sample 2023-2024, out-of-sample 2025-2026.
    python3 research/short_memes.py
"""
import json
import math
import statistics as st
from datetime import datetime, timezone
from pathlib import Path

D = Path(__file__).with_name("hl_data")
DAY = 86400_000
SPLIT = int(datetime(2025, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
MEMES = set("""DOGE kPEPE kSHIB kBONK kFLOKI kNEIRO kLUNC kDOGS WIF POPCAT MEME MYRO BOME MEW TURBO BRETT NEIROETH
GOAT MOODENG PNUT CHILLGUY PENGU FARTCOIN AI16Z ZEREBRO GRIFFAIN SPX TRUMP MELANIA VINE TST DOOD LAUNCHCOIN PUMP YZY
USELESS CASHCAT PONS PEOPLE SHIA CATI HMSTR NOT PURR""".split())
EXCLUDE = {"BTC", "ETH", "PAXG"}
COST = 0.00045 + 0.0010


def load():
    out = {}
    for f in D.glob("*.daily.json"):
        rows = json.loads(f.read_text())
        if len(rows) >= 30:
            out[f.name[:-11]] = {r[0] // DAY * DAY: r[4] for r in rows}
    return out


def run(px, days, pick, btc_hedge=False, fund=0.0):
    """pick(name, day, i_since_listing, closes) -> True to be short that coin today. Returns [(day, ret)]."""
    prev_w, out = {}, []
    for k in range(1, len(days)):
        d, y = days[k], days[k - 1]
        active = [n for n, p in px.items() if y in p and d in p and pick(n, y, p)]
        w = {n: 1 / len(active) for n in active} if active else {}
        r = 0.0
        for n in active:
            r += w[n] * -(px[n][d] / px[n][y] - 1) - w[n] * fund / 365
        if btc_hedge and active and y in px["BTC"] and d in px["BTC"]:
            r = 0.5 * r + 0.5 * (px["BTC"][d] / px["BTC"][y] - 1)
        turn = sum(abs(w.get(n, 0) - prev_w.get(n, 0)) for n in set(w) | set(prev_w))
        r -= turn * COST * (0.5 if btc_hedge else 1)
        prev_w = w
        out.append((d, r, len(active)))
    return out


def stats(r):
    r = [x for x in r]
    if len(r) < 30:
        return "n/a"
    eq, pk, dd = 1.0, 1.0, 0.0
    for x in r:
        eq *= 1 + x; pk = max(pk, eq); dd = min(dd, eq / pk - 1)
    yrs = len(r) / 365
    sd = st.pstdev(r)
    return (f"{(eq ** (1 / yrs) - 1) * 100 if eq > 0 else -100:+7.1f}%/yr  Sharpe {st.mean(r) / sd * math.sqrt(365) if sd else 0:+.2f}  "
            f"maxDD {dd * 100:5.0f}%  worst day {min(r) * 100:+.1f}%")


def main():
    px = load()
    days = sorted({d for p in px.values() for d in p})
    first = {n: min(p) for n, p in px.items()}
    memes = MEMES & set(px)
    others = set(px) - MEMES - EXCLUDE
    print(f"{len(memes)} memecoins with data ({', '.join(sorted(memes))})\n{len(others)} other alts as a control\n")

    def ma50(p, y):
        v = [p.get(y - i * DAY) for i in range(50)]
        v = [x for x in v if x]
        return sum(v) / len(v) if len(v) >= 45 else None

    month_set = {}
    ath = {}

    def dying(n, y, p):
        """Down >= 60% from its highest close so far (known by yesterday) and below its 50-day average."""
        h = ath.get((n, y))
        if h is None:
            h = max(v for d, v in p.items() if d <= y)
            ath[(n, y)] = h
        m = ma50(p, y)
        return m is not None and p[y] <= 0.4 * h and p[y] < m

    def basket(group):
        def pick(n, y, p):
            if n not in group:
                return False
            m = datetime.fromtimestamp(y / 1000, timezone.utc).strftime("%Y-%m")
            key = (n, m)
            if key not in month_set:       # membership fixed at the first day of the month it appears
                month_set[key] = True
            return True
        return pick

    strategies = {
        "1 BASKET short all memes": dict(pick=basket(memes)),
        "2 NEW memes, days 7-97": dict(pick=lambda n, y, p: n in memes and 7 * DAY <= y - first[n] <= 97 * DAY),
        "3 DOWNTREND memes (< 50d avg)": dict(pick=lambda n, y, p: n in memes and (m := ma50(p, y)) is not None and p[y] < m),
        "4 NEUTRAL memes short + BTC long": dict(pick=basket(memes), btc_hedge=True),
        "5 CONTROL short non-meme alts": dict(pick=basket(others)),
        "6 DYING memes (-60% from high, <50d)": dict(pick=lambda n, y, p: n in memes and dying(n, y, p)),
        "7 DYING any alt (-60% from high, <50d)": dict(pick=lambda n, y, p: n not in EXCLUDE and dying(n, y, p)),
        "8 DYING any alt + BTC long hedge": dict(pick=lambda n, y, p: n not in EXCLUDE and dying(n, y, p), btc_hedge=True),
    }
    for name, kw in strategies.items():
        for fund in (0.0, 0.20):
            r = run(px, days, fund=fund, **kw)
            a = [x for d, x, _ in r if d < SPLIT and _ > 0]; b = [x for d, x, _ in r if d >= SPLIT and _ > 0]
            print(f"{name:34s} funding {'0     ' if not fund else 'pay20%'} | 2023-24: {stats(a)} | 2025-26: {stats(b)}")
        print()

    # yearly view for the plain basket, plus the worst squeezes
    r = run(px, days, pick=basket(memes), fund=0.10)
    by = {}
    for d, x, n in r:
        if n:
            by.setdefault(datetime.fromtimestamp(d / 1000, timezone.utc).year, []).append(x)
    print("Basket short, shorts paying 10%/yr funding, by year: " + "  ".join(
        f"{y}: {(math.prod(1 + x for x in v) - 1) * 100:+.0f}%" for y, v in sorted(by.items())))
    sq = []
    for n in memes:
        p = px[n]; ks = sorted(p)
        for i in range(len(ks) - 7):
            sq.append((p[ks[i + 7]] / p[ks[i]] - 1, n, ks[i]))
    sq.sort(reverse=True)
    seen, top = set(), []
    for x, n, d in sq:
        if n not in seen:
            seen.add(n); top.append((x, n, d))
        if len(top) == 8:
            break
    for n in ("MELANIA", "TRUMP", "FARTCOIN", "PNUT"):
        if n in px:
            rr = run(px, days, pick=lambda m, y, p, n=n: m == n and dying(m, y, p), fund=0.10)
            act = [x for d, x, k in rr if k]
            if act:
                print(f"  {n} alone, short only while 'dying' (10%/yr funding): {len(act)} days short, "
                      f"total {(math.prod(1 + x for x in act) - 1) * 100:+.0f}%, worst day {min(act) * 100:+.1f}%")
    print("Biggest 7-day squeezes against a short: " + ", ".join(
        f"{n} +{x * 100:.0f}% ({datetime.fromtimestamp(d / 1000, timezone.utc):%Y-%m-%d})" for x, n, d in top))


if __name__ == "__main__":
    main()
