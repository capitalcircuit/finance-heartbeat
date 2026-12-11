"""Stress tests for the one short-term lead in backtest_short.py: buy an alt after it drops > X% in 4 hours, hold N hours.

Checks: (1) trades on coins whose data ENDS mid-trade (delisted / collapsed) are counted at the last price, or as -100%;
(2) entry delayed 1 hour; (3) extra crash slippage; (4) results clustered by day (crashes hit many coins at once);
(5) a real portfolio (fixed slots, capital split) with yearly returns and max drawdown; (6) thresholds/holds around it.
    python3 research/crash_robust.py [bn|hl]
"""
import math
import statistics as st
import sys
from datetime import datetime, timezone

import backtest_short as S

SRC = sys.argv[1] if len(sys.argv) > 1 else "bn"
H = S.H


def trades(coins, x, hold, delay=0, slip=0.0, delist="last", names=None, fee=S.FEE, base_slip=0.0010):
    """Returns [(entry_ms, net, coin)]. Entry at the close of hour i+delay after the 4h drop at hour i; one trade per coin at a time."""
    out = []
    for n, c in coins.items():
        if n in S.BIG or (names and n not in names):
            continue
        t, cl = c["t"], c["c"]
        nxt = 0
        for i in range(5, len(t)):
            if i < nxt or cl[i] / cl[i - 4] - 1 >= -x or t[i] - t[i - 4] != 4 * H:
                continue
            e = i + delay
            if e >= len(t):
                break
            # exit at the first bar at or after entry + hold hours; if the data ends first, the coin died mid-trade
            target = t[e] + hold * H
            j = e
            while j + 1 < len(t) and t[j] < target:
                j += 1
            if t[j] < target:   # data ended (delisted)
                if t[-1] > 0 and (datetime.now(timezone.utc).timestamp() * 1000 - t[-1]) < 3 * H:
                    break       # still live, just the end of the data: skip
                r = -1.0 if delist == "zero" else cl[j] / cl[e] - 1
            else:
                r = cl[j] / cl[e] - 1
            fund = sum(c["fund"].get(t[k], 0) for k in range(e + 1, j + 1))   # long pays positive funding
            cost = 2 * (fee + base_slip + slip)
            out.append((t[e], r - fund - cost, n))
            nxt = j
    return out


def stats_line(lab, tr):
    for per, sel in (("in ", lambda t: t < S.SPLIT), ("out", lambda t: t >= S.SPLIT)):
        r = [x for t, x, _ in tr if sel(t)]
        if len(r) < 10:
            lab += f" | {per}: n={len(r)}"; continue
        # cluster by UTC day: average the trades that started that day, then t-test across days
        days = {}
        for t, x, _ in tr:
            if sel(t):
                days.setdefault(t // 86400_000, []).append(x)
        dm = [st.mean(v) for v in days.values()]
        td = st.mean(dm) / (st.pstdev(dm) / math.sqrt(len(dm))) if len(dm) > 2 and st.pstdev(dm) else 0
        lab += f" | {per}: n={len(r):5d} ({len(dm):4d} days) avg {st.mean(r)*100:+.2f}% win {sum(v > 0 for v in r)/len(r)*100:3.0f}% t(days) {td:+.2f}"
    print(lab)


def portfolio(tr, slots=10):
    """Capital split into `slots` equal slots; a trade takes a free slot (first come); P&L compounds per closed trade."""
    by_year, eq, peak, mdd, open_until = {}, 1.0, 1.0, 0.0, []
    for t, r, n in sorted(tr):
        open_until = [u for u in open_until if u > t]
        if len(open_until) >= slots:
            continue
        open_until.append(t + 24 * H)
        y = datetime.fromtimestamp(t / 1000, timezone.utc).year
        by_year.setdefault(y, [eq, eq])
        eq += eq * r / slots
        by_year[y][1] = eq
        peak = max(peak, eq)
        mdd = min(mdd, eq / peak - 1)
    return eq, mdd, {y: b / a - 1 for y, (a, b) in by_year.items()}


def load_hl():
    """Hyperliquid hourly candles (last ~7 months) + hourly funding where hl_fetch.py has it, else the base rate."""
    import json
    coins = {}
    for f in (S.HERE / "hl_data_1h").glob("*.json"):
        rows = json.loads(f.read_text())
        if len(rows) < 200:
            continue
        fund = {}
        ff = S.HERE / "hl_data" / f.name
        if ff.exists():
            fund = {t // H * H: r for t, r, _ in json.loads(ff.read_text())["funding"]}
        t = [r[0] // H * H for r in rows]
        if not fund:   # Hyperliquid's base funding (interest part) is 0.00125%/hour when nothing else is known
            fund = {x: 0.0000125 for x in t}
        coins[f.stem] = {"t": t, "c": [r[4] for r in rows], "fund": fund}
    return coins


def frequency(tr, first, last, label):
    """Trades per day between first and last (ms), and how many positions are open at once (24h holds)."""
    days = {}
    for t, _, _ in tr:
        if first <= t <= last:
            days[t // 86400_000] = days.get(t // 86400_000, 0) + 1
    n_days = int((last - first) // 86400_000) + 1
    counts = sorted(list(days.values()) + [0] * (n_days - len(days)))
    total = sum(counts)
    # open positions, sampled every hour
    opens = []
    starts = sorted(t for t, _, _ in tr if first <= t <= last)
    j = 0
    for hr in range(int(first), int(last), H):
        opens.append(sum(1 for t in starts if hr - 24 * H < t <= hr))
    q = lambda v, p: v[min(len(v) - 1, int(p * len(v)))]
    ov = sorted(opens)
    print(f"  {label}: {total} trades in {n_days} days = {total / n_days:.1f}/day on average; "
          f"{counts.count(0) / n_days * 100:.0f}% of days have none; median day {q(counts, .5)}, busiest 10% of days >= {q(counts, .9)}, "
          f"max {counts[-1]} in one day. Open at once: median {q(ov, .5)}, 90th pct {q(ov, .9)}, max {ov[-1]}")


def main():
    if SRC == "hl":
        return main_hl()
    coins = S.load()
    print(f"{len(coins)} coins. Alts only. Costs: fee {S.FEE*100:.3f}% + slippage 0.10% per side unless stated.\n")
    print("Base rule: drop > 8% in 4h, hold 24h")
    stats_line("  as before (dead coins at last price)", trades(coins, .08, 24))
    stats_line("  dead coins = -100%                  ", trades(coins, .08, 24, delist="zero"))
    stats_line("  enter 1 hour later                  ", trades(coins, .08, 24, delay=1))
    stats_line("  +0.25% extra slippage per side      ", trades(coins, .08, 24, slip=.0025))
    stats_line("  1h later AND +0.25% slippage        ", trades(coins, .08, 24, delay=1, slip=.0025))

    print("\nNeighbouring settings (sensitivity, not selection)")
    for x in (.06, .08, .10, .15):
        for hold in (12, 24, 48):
            stats_line(f"  drop >{x*100:2.0f}% hold {hold:2d}h                 ", trades(coins, x, hold))

    print("\nPortfolio: 10 equal slots, drop > 8% in 4h, hold 24h, entry 1h late + 0.25% extra slippage, dead coins -100%")
    tr = trades(coins, .08, 24, delay=1, slip=.0025, delist="zero")
    eq, mdd, by = portfolio(tr)
    print("  by year (% of capital): " + "  ".join(f"{y}: {v*100:+.1f}%" for y, v in sorted(by.items())))
    print(f"  ending equity x{eq:.2f}, max drawdown {mdd*100:.1f}%")
    print("\nHow often it trades (drop > 8% in 4h, alts):")
    frequency(tr, S.SPLIT, max(t for t, _, _ in tr), "2023-2026, 39 alts")
    worst = sorted(tr, key=lambda x: x[1])[:5]
    print("  worst trades: " + ", ".join(f"{n} {datetime.fromtimestamp(t/1000, timezone.utc):%Y-%m-%d} {r*100:+.0f}%" for t, r, n in worst))


def main_hl():
    coins = load_hl()
    S.BIG.clear(); S.BIG.update({"BTC", "ETH"})
    hl_fee = 0.00045
    t0 = min(c["t"][0] for c in coins.values()); t1 = max(c["t"][-1] for c in coins.values())
    from datetime import datetime as D
    print(f"Hyperliquid: {len(coins)} coins with hourly data, {D.fromtimestamp(t0/1000, timezone.utc):%Y-%m-%d} to "
          f"{D.fromtimestamp(t1/1000, timezone.utc):%Y-%m-%d}. The rule was fixed on Binance data, so ALL of this is out-of-sample.")
    print("Costs: taker 0.045% + slippage per side; hourly funding (base rate where history wasn't downloaded).\n")
    def line(lab, tr):
        r = [x for _, x, _ in tr]
        if len(r) < 5:
            print(f"  {lab}: n={len(r)}"); return
        days = {}
        for t, x, _ in tr:
            days.setdefault(t // 86400_000, []).append(x)
        dm = [st.mean(v) for v in days.values()]
        td = st.mean(dm) / (st.pstdev(dm) / math.sqrt(len(dm))) if len(dm) > 2 and st.pstdev(dm) else 0
        print(f"  {lab}: n={len(r):4d} ({len(dm):3d} days) avg {st.mean(r)*100:+.2f}% median {st.median(r)*100:+.2f}% "
              f"win {sum(v > 0 for v in r)/len(r)*100:3.0f}% t(days) {td:+.2f}")
    for x in (.06, .08, .10, .15):
        line(f"drop >{x*100:2.0f}% in 4h, hold 24h, 0.10% slip     ", trades(coins, x, 24, fee=hl_fee))
    print()
    line("drop > 8%, 1h late + 0.25% extra slip, dead=-100%", trades(coins, .08, 24, delay=1, slip=.0025, delist="zero", fee=hl_fee))
    line("drop > 8%, same, but only the top-30 volume coins ", trades(coins, .08, 24, delay=1, slip=.0025, delist="zero", fee=hl_fee,
                                                                        names=set(json_top())))
    tr = trades(coins, .08, 24, delay=1, slip=.0025, delist="zero", fee=hl_fee)
    for slots in (20, 40):
        eq, mdd, _ = portfolio(tr, slots)
        print(f"  portfolio {slots} slots: x{eq:.2f} over the period, max drawdown {mdd*100:.1f}%")
    print("\nHow often it trades:")
    frequency(trades(coins, .08, 24, fee=hl_fee), t0 + 200 * H, t1, "Hyperliquid, drop > 8%")
    frequency(trades(coins, .10, 24, fee=hl_fee), t0 + 200 * H, t1, "Hyperliquid, drop > 10%")
    worst = sorted(tr, key=lambda x: x[1])[:6]
    print("  worst trades: " + ", ".join(f"{n} {datetime.fromtimestamp(t/1000, timezone.utc):%m-%d} {r*100:+.0f}%" for t, r, n in worst))
    best = sorted(tr, key=lambda x: -x[1])[:6]
    print("  best trades:  " + ", ".join(f"{n} {datetime.fromtimestamp(t/1000, timezone.utc):%m-%d} {r*100:+.0f}%" for t, r, n in best))


def json_top():
    import json
    return json.loads((S.HERE / "hl_data" / "_top.json").read_text())


if __name__ == "__main__":
    main()
