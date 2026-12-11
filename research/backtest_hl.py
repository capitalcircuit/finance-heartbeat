"""Hyperliquid perp backtests (data from hl_fetch.py). Plain Python, no pandas.

A. Funding carry (market-neutral): short the perp, hold the same coin spot elsewhere. Earn funding, pay/earn the change in
   the perp's premium over the oracle (spot index), pay fees on both legs.
B. Funding extremes (directional): after the most crowded longs / shorts, what do prices do next week (vs the average coin)?
C. Trend following on liquid coins: long above / short below a moving-average, after fees and funding.

Rules and the grid are fixed before looking at results. In-sample = through 2024-12-31, out-of-sample = 2025-01-01 on.
Every variant is printed. Delisted coins stay in (no survivorship filter).

    python3 research/backtest_hl.py
"""
import json
import math
import statistics as st
from datetime import datetime, timezone
from pathlib import Path

import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "hl"          # hl = Hyperliquid, bn = Binance archive
DATA = Path(__file__).with_name(f"{SRC}_data")
DAY = 86400_000
SPLIT = int(datetime(2025 if SRC == "hl" else 2023, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)

# costs per side, as a fraction of notional
PERP_FEE = 0.00045 if SRC == "hl" else 0.0005   # base-tier taker fee
SPOT_FEE = 0.0010       # typical spot taker (e.g. Binance without discounts)
SLIP_BIG, SLIP_ALT = 0.0002, 0.0010   # BTC/ETH vs everything else, per side per leg
BIG = {"BTC", "ETH"}


def load():
    return load_hl() if SRC == "hl" else load_bn()


def load_bn():
    """Binance: 8-hourly funding; basis = perp close / spot close - 1 (None when the coin has no spot market that day)."""
    coins = {}
    for f in DATA.glob("*.json"):
        d = json.loads(f.read_text())
        if not d["perp"] or not d["funding"]:
            continue
        spot = {t // DAY * DAY: c for t, c in d["spot"]}
        px = {t // DAY * DAY: [t, c, c, c, c, qv] for t, c, qv in d["perp"]}
        by_day = {}
        for t, rate in d["funding"]:
            k = t // DAY * DAY
            x = by_day.setdefault(k, [0.0, 0, None])
            x[0] += rate
            x[1] += 1
        for k, x in by_day.items():
            if k in px and spot.get(k):
                x[2] = px[k][4] / spot[k] - 1
        coins[f.stem] = {"fund": by_day, "px": px}
    return coins


def load_hl():
    coins = {}
    for f in DATA.glob("*.json"):
        if f.name.startswith("_") or f.name.endswith(".daily.json"):
            continue
        d = json.loads(f.read_text())
        if not d["daily"] or not d["funding"]:
            continue
        by_day = {}
        for t, rate, prem in d["funding"]:
            k = t // DAY * DAY
            x = by_day.setdefault(k, [0.0, 0, None])
            x[0] += rate
            x[1] += 1
            x[2] = prem           # last premium of the day = basis at the daily rebalance
        daily = {c[0] // DAY * DAY: c for c in d["daily"]}
        coins[f.stem] = {"fund": by_day, "px": daily}
    return coins


def days_of(coins):
    ks = set()
    for c in coins.values():
        ks |= set(c["px"])
    return sorted(ks)


def stats(rets, per_year=365):
    """rets = daily portfolio returns (fractions). Returns a dict of the usual numbers."""
    if len(rets) < 20:
        return None
    eq, peak, mdd = 1.0, 1.0, 0.0
    for r in rets:
        eq *= 1 + r
        peak = max(peak, eq)
        mdd = min(mdd, eq / peak - 1)
    mu, sd = st.mean(rets), st.pstdev(rets)
    yrs = len(rets) / per_year
    return {"days": len(rets), "cagr": eq ** (1 / yrs) - 1 if eq > 0 else -1, "vol": sd * math.sqrt(per_year),
            "sharpe": mu / sd * math.sqrt(per_year) if sd else 0, "maxdd": mdd,
            "t": mu / (sd / math.sqrt(len(rets))) if sd else 0, "pos_days": sum(r > 0 for r in rets) / len(rets)}


def fmt(s):
    if not s:
        return "n/a"
    return (f"CAGR {s['cagr']*100:6.1f}%  vol {s['vol']*100:5.1f}%  Sharpe {s['sharpe']:5.2f}  maxDD {s['maxdd']*100:6.1f}%  "
            f"t {s['t']:5.2f}  up-days {s['pos_days']*100:3.0f}%  ({s['days']} d)")


def split(days, rets):
    a = [r for d, r in zip(days, rets) if d < SPLIT]
    b = [r for d, r in zip(days, rets) if d >= SPLIT]
    return stats(a), stats(b)


def avg_vol(c, d, n=7):
    v = [c["px"][d - i * DAY][5] for i in range(1, n + 1) if d - i * DAY in c["px"]]
    return sum(v) / len(v) if len(v) >= n - 1 else 0


def trailing_funding(c, d, n):
    """Average daily funding over the n days BEFORE day d (fraction per day), or None."""
    v = [c["fund"][d - i * DAY][0] for i in range(1, n + 1) if d - i * DAY in c["fund"]]
    return sum(v) / len(v) if len(v) >= max(1, n - 1) else None


# ---------------- A. funding carry ----------------
def carry(coins, days, entry_apr, exit_apr, look, top_n=10, min_vol=5e6, universe=None):
    """Each day (decided with data up to yesterday): hold short-perp/long-spot in up to top_n coins whose trailing funding
    is above entry_apr (annualized); keep a held coin until it drops below exit_apr. Equal weight of the carry book.
    Capital = spot notional + 1/3 of it as perp margin (3x), so returns are per $ of capital."""
    held, rets, out_days, turnover_total, n_held = set(), [], [], 0.0, []
    for d in days:
        cand = {}
        for name, c in coins.items():
            if universe and name not in universe:
                continue
            if d not in c["fund"] or d - DAY not in c["fund"] or c["fund"][d][2] is None or c["fund"][d - DAY][2] is None:
                continue
            f = trailing_funding(c, d, look)
            if f is None or avg_vol(c, d) < min_vol:
                continue
            cand[name] = f * 365
        keep = {n for n in held if cand.get(n, -1) > exit_apr}
        new = sorted((n for n, a in cand.items() if a > entry_apr and n not in keep), key=lambda n: -cand[n])
        book = set(list(keep) + new[: max(0, top_n - len(keep))])
        w_new = 1 / len(book) if book else 0
        w_old = 1 / len(held) if held else 0
        # P&L today: funding received by the short + basis change (short perp gains when premium falls)
        pnl = 0.0
        for n in book:
            c = coins[n]
            if d not in c["fund"] or c["fund"][d][2] is None or c["fund"].get(d - DAY, [0, 0, None])[2] is None:
                continue   # coin vanished (delisted): no P&L today, exit cost charged below
            fd = c["fund"][d][0]
            basis = -(c["fund"][d][2] - c["fund"][d - DAY][2])
            pnl += w_new * (fd + basis)
        # costs: both legs, enter + exit, on weight changes
        cost = 0.0
        for n in book | held:
            dw = abs((w_new if n in book else 0) - (w_old if n in held else 0))
            slip = SLIP_BIG if n in BIG else SLIP_ALT
            cost += dw * (PERP_FEE + SPOT_FEE + 2 * slip)
            turnover_total += dw
        held = book
        if out_days or book:
            rets.append((pnl - cost) / (1 + 1 / 3) if book or cost else 0.0)
            out_days.append(d)
            n_held.append(len(book))
    return out_days, rets, turnover_total, n_held


# ---------------- B. funding extremes, directional ----------------
def extremes(coins, days, look=7, hold=7, min_vol=5e6, q=0.1):
    """Every `hold` days: rank liquid coins by trailing funding. Next-`hold`-day return of the top / bottom decile minus the
    average liquid coin, and the P&L of shorting the top decile (price move + funding the short receives, minus fees)."""
    rows = []
    for i in range(30, len(days) - hold, hold):
        d = days[i]
        sc = []
        for name, c in coins.items():
            f = trailing_funding(c, d, look)
            if f is None or avg_vol(c, d) < min_vol or d - DAY not in c["px"] or d + (hold - 1) * DAY not in c["px"]:
                continue
            p0 = c["px"][d - DAY][4]
            p1 = c["px"][d + (hold - 1) * DAY][4]
            fwd_fund = sum(c["fund"].get(d + j * DAY, [0])[0] for j in range(hold))
            sc.append((f, p1 / p0 - 1, fwd_fund, name))
        if len(sc) < 20:
            continue
        sc.sort()
        k = max(2, int(len(sc) * q))
        avg = st.mean(x[1] for x in sc)
        top, bot = sc[-k:], sc[:k]
        short_top = st.mean(-x[1] + x[2] for x in top) - 2 * (PERP_FEE + SLIP_ALT)
        long_bot = st.mean(x[1] - x[2] for x in bot) - 2 * (PERP_FEE + SLIP_ALT)
        rows.append((d, st.mean(x[1] for x in top) - avg, st.mean(x[1] for x in bot) - avg, short_top, long_bot, avg))
    return rows


# ---------------- C. trend following ----------------
def trend(coins, days, ma, names, long_short=True):
    """Each liquid coin in `names`: long when yesterday's close > its `ma`-day average, else short (or flat).
    Equal weight, daily, pays/receives funding, fees + slippage on position flips. 1x notional per $ of capital."""
    pos, rets, out_days = {}, [], []
    for d in days:
        live = []
        for n in names:
            c = coins.get(n)
            if not c or d not in c["px"] or d - DAY not in c["px"]:
                continue
            if ma == 0:               # buy and hold (still pays funding)
                live.append((n, 1)); continue
            closes = [c["px"][d - i * DAY][4] for i in range(1, ma + 1) if d - i * DAY in c["px"]]
            if len(closes) < ma:
                continue
            sig = 1 if closes[0] > sum(closes) / ma else (-1 if long_short else 0)
            live.append((n, sig))
        if not live:
            continue
        w = 1 / len(live)
        pnl = cost = 0.0
        newpos = {}
        for n, sig in live:
            c = coins[n]
            r = c["px"][d][4] / c["px"][d - DAY][4] - 1
            f = c["fund"].get(d, [0])[0]
            pnl += w * sig * (r - f)          # longs pay positive funding, shorts receive it
            newpos[n] = w * sig
        for n in set(newpos) | set(pos):
            dw = abs(newpos.get(n, 0) - pos.get(n, 0))
            cost += dw * (PERP_FEE + (SLIP_BIG if n in BIG else SLIP_ALT))
        pos = newpos
        rets.append(pnl - cost)
        out_days.append(d)
    return out_days, rets


def main():
    coins = load()
    days = days_of(coins)
    meta = json.loads((DATA / "_meta.json").read_text()) if (DATA / "_meta.json").exists() else []
    delisted = {u["name"] for u in meta if u.get("isDelisted")}
    print(f"{len(coins)} coins with data ({len(delisted & set(coins))} delisted), "
          f"{datetime.fromtimestamp(days[0]/1000, timezone.utc):%Y-%m-%d} to {datetime.fromtimestamp(days[-1]/1000, timezone.utc):%Y-%m-%d}")
    print(f"In-sample = before {datetime.fromtimestamp(SPLIT/1000, timezone.utc):%Y-%m-%d} | out-of-sample = from then on\n")

    # how big is funding at all? (annualized average across liquid coin-days)
    allf = [v[0] * 365 for c in coins.values() for v in c["fund"].values() if v[1] >= (20 if SRC == "hl" else 3)]
    print(f"Average funding, all coin-days: {st.mean(allf)*100:.1f}%/yr (median {st.median(allf)*100:.1f}%)\n")

    print("=== A. Funding carry (short perp + long spot), per $ of capital, after fees on both legs ===")
    variants = 0
    best = None
    for look in (1, 7):
        for entry, exit_ in ((0.10, 0.03), (0.20, 0.05), (0.40, 0.10)):
            dd, rr, to, nh = carry(coins, days, entry, exit_, look)
            variants += 1
            a, b = split(dd, rr)
            print(f"look {look}d, enter >{entry*100:.0f}%/yr exit <{exit_*100:.0f}%:  avg coins held {st.mean(nh):.1f}")
            print(f"   in-sample : {fmt(a)}\n   out-sample: {fmt(b)}")
            if a and (best is None or a["sharpe"] > best[0]["sharpe"]):
                best = (a, b, look, entry, exit_)
    print(f"\nPicked on in-sample Sharpe: look {best[2]}d, enter {best[3]*100:.0f}%, exit {best[4]*100:.0f}%  ->  "
          f"out-of-sample {fmt(best[1])}")
    dd, rr, _, _ = carry(coins, days, -1, -1, 7, universe={"BTC", "ETH"})
    variants += 1
    a, b = split(dd, rr)
    print(f"Baseline: always short BTC+ETH perps vs spot:\n   in-sample : {fmt(a)}\n   out-sample: {fmt(b)}")

    print("\n=== B. Funding extremes, next 7 days (vs the average liquid coin) ===")
    rows = extremes(coins, days)
    variants += 1
    for name, sel in (("in-sample", lambda d: d < SPLIT), ("out-sample", lambda d: d >= SPLIT)):
        r = [x for x in rows if sel(x[0])]
        if len(r) < 5:
            print(f"   {name}: too few weeks"); continue
        tt = lambda v: st.mean(v) / (st.pstdev(v) / math.sqrt(len(v))) if st.pstdev(v) else 0
        top, bot, s, l = [x[1] for x in r], [x[2] for x in r], [x[3] for x in r], [x[4] for x in r]
        print(f"   {name} ({len(r)} weeks): highest-funding decile {st.mean(top)*100:+.2f}% vs avg (t {tt(top):.2f}); "
              f"lowest decile {st.mean(bot)*100:+.2f}% (t {tt(bot):.2f})")
        print(f"      short the top decile, after funding+fees: {st.mean(s)*100:+.2f}%/week, wins {sum(x>0 for x in s)/len(s)*100:.0f}% (t {tt(s):.2f}); "
              f"long the bottom decile: {st.mean(l)*100:+.2f}%/week (t {tt(l):.2f})")

    print("\n=== C. Trend following (long above / short below the moving average), after funding + fees ===")
    liquid = [n for n, c in coins.items() if st.mean([x[5] for x in c["px"].values()] or [0]) > 20e6]
    print(f"   universe: {len(liquid)} coins averaging > $20M/day volume")
    for ma in (20, 50, 100):
        for ls, lab in ((True, "long/short"), (False, "long/flat")):
            for names, un in ((["BTC", "ETH"], "BTC+ETH"), (liquid, "liquid alts")):
                dd, rr = trend(coins, days, ma, names, ls)
                variants += 1
                a, b = split(dd, rr)
                print(f"   MA{ma} {lab:10s} {un:11s} in : {fmt(a)}\n   {'':31s} out: {fmt(b)}")
    for names, un in ((["BTC", "ETH"], "BTC+ETH"), (liquid, "liquid alts")):
        dd, rr = trend(coins, days, 0, names)
        a, b = split(dd, rr)
        print(f"   Buy & hold {un:11s} in : {fmt(a)}\n   {'':22s} out: {fmt(b)}")
    print(f"\nVariants tested: {variants}. With this many, expect ~{variants*0.05:.0f} to look 'significant' (t > 2) by luck.")


if __name__ == "__main__":
    main()
