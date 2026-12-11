"""Which Hyperliquid markets could work? Runs the two leads with settings FIXED on Binance 2020-22 (before seeing any
Hyperliquid data) on every Hyperliquid market with hourly data (last ~7 months), with Hyperliquid fees:
  - grid: 2% spacing, 5 lots, stop on   (high_winrate.grid)
  - crash bounce: drop > 8% in 4h, buy 1h late (+0.35% slippage), hold 24h; a coin that vanishes mid-trade = -100%
Also reports, per market, time in the market and a buy-and-hold comparison, so beta isn't mistaken for an edge.
    python3 research/hl_markets.py
"""
import math
import statistics as st
import sys
from datetime import datetime, timezone

sys.argv = [sys.argv[0], "hl"]
import high_winrate as W

H = W.H


def grid_stats(c):
    closed, curve = W.grid(c, 0.02, 5, True)
    if len(curve) < 24 * 30:
        return None
    eq = [e for _, e in curve]
    rets = [eq[i] / eq[i - 1] - 1 for i in range(1, len(eq)) if eq[i - 1] > 0]
    px = c["c"][-len(curve):]
    bh = [px[i] / px[i - 1] - 1 for i in range(1, len(px))]
    sh = lambda r: st.mean(r) / st.pstdev(r) * math.sqrt(24 * 365) if st.pstdev(r) else 0
    peak, mdd = eq[0], 0
    for e in eq:
        peak = max(peak, e); mdd = min(mdd, e / peak - 1)
    bpk, bdd = px[0], 0
    for p in px:
        bpk = max(bpk, p); bdd = min(bdd, p / bpk - 1)
    # exposure: share of hours with at least one open lot (equity moves with price)
    expo = sum(1 for r in rets if abs(r) > 1e-12) / max(1, len(rets))
    return {"ret": eq[-1] / eq[0] - 1, "dd": mdd, "sh": sh(rets), "bh": px[-1] / px[0] - 1, "bdd": bdd, "bsh": sh(bh),
            "win": (sum(x > 0 for _, x in closed) / len(closed)) if closed else 0, "n": len(closed),
            "days": len(curve) / 24, "expo": expo}


def crash_stats(coins, name):
    import crash_robust as R
    tr = R.trades({name: coins[name]}, .08, 24, delay=1, slip=.0025, delist="zero", fee=0.00045)
    return [x for _, x, _ in tr]


def main():
    import crash_robust as R
    coins = W.load()
    print(f"{len(coins)} Hyperliquid markets with >= 300 hours of data\n")
    rows = []
    for n, c in coins.items():
        g = grid_stats(c)
        if g:
            rows.append((n, g))
    rows.sort(key=lambda x: -x[1]["sh"])
    print("GRID 2% / 5 lots / stop, per market, sorted by Sharpe (risk-adjusted). bh = buy & hold over the same hours")
    print(f"{'market':10s} {'days':>5s} {'grid':>8s} {'maxDD':>7s} {'Sharpe':>7s} | {'b&h':>8s} {'maxDD':>7s} {'Sharpe':>7s} | {'win':>4s} {'lots':>5s} {'/day':>5s} {'in mkt':>6s}")
    for n, g in rows:
        print(f"{n:10s} {g['days']:5.0f} {g['ret']*100:+7.1f}% {g['dd']*100:6.0f}% {g['sh']:7.2f} | {g['bh']*100:+7.1f}% {g['bdd']*100:6.0f}% "
              f"{g['bsh']:7.2f} | {g['win']*100:3.0f}% {g['n']:5d} {g['n']/g['days']:5.1f} {g['expo']*100:5.0f}%")
    beat = sum(1 for _, g in rows if g["sh"] > g["bsh"])
    pos = sum(1 for _, g in rows if g["ret"] > 0)
    print(f"\nGrid made money in {pos}/{len(rows)} markets; beat buy & hold on Sharpe in {beat}/{len(rows)}. "
          f"Median grid return {st.median(g['ret'] for _, g in rows)*100:+.1f}% vs median buy & hold {st.median(g['bh'] for _, g in rows)*100:+.1f}%.")
    # equal-weight across all markets
    print(f"Average across all markets: grid {st.mean(g['ret'] for _, g in rows)*100:+.1f}%, buy & hold {st.mean(g['bh'] for _, g in rows)*100:+.1f}%")

    print("\nCRASH BOUNCE per market (only markets with >= 5 trades), net per trade after costs")
    cr = []
    for n in coins:
        if n in W.BIG:
            continue
        r = crash_stats(coins, n)
        if len(r) >= 5:
            cr.append((n, len(r), st.mean(r), sum(x > 0 for x in r) / len(r), min(r)))
    cr.sort(key=lambda x: -x[2])
    for n, k, m, w, mn in cr:
        print(f"  {n:10s} trades {k:3d}  avg {m*100:+6.2f}%  win {w*100:3.0f}%  worst {mn*100:+5.0f}%")
    allr = [x for n in coins if n not in W.BIG for x in crash_stats(coins, n)]
    print(f"  ALL markets: {len(allr)} trades, avg {st.mean(allr)*100:+.2f}%, win {sum(x>0 for x in allr)/len(allr)*100:.0f}%")
    t0 = min(c["t"][0] for c in coins.values()); t1 = max(c["t"][-1] for c in coins.values())
    tr = R.trades(coins, .08, 24, fee=0.00045)
    R.frequency(tr, t0 + 200 * H, t1, "trades per day, Hyperliquid, drop > 8%")


if __name__ == "__main__":
    main()
