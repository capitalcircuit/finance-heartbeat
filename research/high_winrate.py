"""High-hit-rate 24/7 designs, judged on EXPECTANCY and drawdown, not on win rate alone. Hourly bars.

B. Crash bounce with a profit target: after an alt drops > 8% in 4h, buy 1 hour later; take profit at +TP (limit order, maker
   fee), optional stop (taker + 0.25% slippage), else exit at 48h. If one bar touches both, the STOP counts (conservative).
C. Grid / ladder on BTC, ETH, SOL with limit orders: when flat, anchor at the price; buy a lot every S% lower (up to N lots);
   each lot sells at +S% from its fill. Optional stop: close everything if price falls one more step below the last lot.
   Capital = N lots at 1x. A lot bought in a bar can't also sell in that bar. Funding charged on open lots.

    python3 research/high_winrate.py bn     (Binance 2020-2026, out-of-sample from 2023)
    python3 research/high_winrate.py hl     (Hyperliquid, last ~7 months)
"""
import json
import math
import statistics as st
import sys
from datetime import datetime, timezone
from pathlib import Path

SRC = sys.argv[1] if len(sys.argv) > 1 else "bn"
HERE = Path(__file__).parent
H = 3600_000
SPLIT = int(datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
TAKER = 0.0005 if SRC == "bn" else 0.00045
MAKER = 0.0002 if SRC == "bn" else 0.00015
BIG = {"BTC", "ETH"}


def load():
    coins = {}
    d1h = HERE / ("bn_data_1h" if SRC == "bn" else "hl_data_1h")
    for f in d1h.glob("*.json"):
        rows = json.loads(f.read_text())
        if len(rows) < 300:
            continue
        fund = {}
        if SRC == "bn" and (HERE / "bn_data" / f.name).exists():
            fund = {t // H * H: r for t, r in json.loads((HERE / "bn_data" / f.name).read_text())["funding"]}
        if SRC == "hl" and (HERE / "hl_data" / f.name).exists():
            fund = {t // H * H: r for t, r, _ in json.loads((HERE / "hl_data" / f.name).read_text())["funding"]}
        t = [r[0] // H * H for r in rows]
        base = 0.0000125 if SRC == "hl" and not fund else 0.0
        coins[f.stem] = {"t": t, "o": [r[1] for r in rows], "h": [r[2] for r in rows], "l": [r[3] for r in rows],
                         "c": [r[4] for r in rows], "fund": fund, "base": base}
    return coins


def fund_at(c, k):
    return c["fund"].get(c["t"][k], c["base"])


def is_live(c):
    return datetime.now(timezone.utc).timestamp() * 1000 - c["t"][-1] < 3 * H


# ---------------- B ----------------
def crash_tp(coins, tp, stop, drop=0.08, maxh=48, slip=0.0010, xslip=0.0025):
    out = []
    for n, c in coins.items():
        if n in BIG:
            continue
        t, cl, hi, lo = c["t"], c["c"], c["h"], c["l"]
        i, N = 5, len(t)
        while i < N - 2:
            if not (cl[i] / cl[i - 4] - 1 < -drop and t[i] - t[i - 4] == 4 * H):
                i += 1
                continue
            e = i + 1
            px = cl[e] * (1 + slip + xslip)        # market buy, 1 hour late, crash slippage
            cost_in = TAKER
            tp_px, st_px = px * (1 + tp), (px * (1 - stop) if stop else None)
            fund, r, k = 0.0, None, e
            while k + 1 < N and t[k + 1] - t[e] <= maxh * H:
                k += 1
                fund += fund_at(c, k)
                if st_px and lo[k] <= st_px:
                    r = (st_px * (1 - slip - xslip)) / px - 1 - TAKER; break
                if hi[k] >= tp_px:
                    r = tp - MAKER; break
            if r is None:
                if k + 1 >= N and not is_live(c):     # data ended: delisted mid-trade -> count as -100%
                    r = -1.0
                elif k + 1 >= N:
                    break                              # still open at the end of the data
                else:
                    r = cl[k] * (1 - slip) / px - 1 - TAKER
            out.append((t[e], r - cost_in - fund, n, (t[k] - t[e]) / H))
            i = k + 1
    return out


# ---------------- C ----------------
def grid(c, s, nlots, use_stop):
    """Returns (closed_lot_returns [(t, r)], equity curve [(t, eq)]) for one coin; equity per $1 of capital."""
    t, hi, lo, cl = c["t"], c["h"], c["l"], c["c"]
    lot = 1.0 / nlots
    cash, lots, anchor, closed, curve = 1.0, [], None, [], []
    for k in range(len(t)):
        if anchor is None:
            anchor = cl[k]
            continue
        if not lots:
            lot = max(cash, 0) / nlots      # resize lots from current equity whenever the grid is flat
        # sells first for lots bought in earlier bars (limit at +s)
        keep = []
        for (fill, tk) in lots:
            if hi[k] >= fill * (1 + s) and tk < k:
                cash += lot * (1 + s) * (1 - MAKER)   # (every lot of one cycle has the same size)
                closed.append((t[k], s - 2 * MAKER))
            else:
                keep.append((fill, tk))
        lots = keep
        # buys: limit levels anchor*(1-s)^j for j = len(lots)+1..nlots that the low reached
        while len(lots) < nlots:
            lvl = anchor * (1 - s) ** (len(lots) + 1)
            if lo[k] > lvl:
                break
            cash -= lot * (1 + MAKER)
            lots.append((lvl, k))
        # funding on open lots (longs pay positive funding)
        cash -= sum(lot * cl[k] / f for f, _ in lots) * fund_at(c, k)
        # stop: price fell one more step below the deepest possible lot
        if use_stop and len(lots) == nlots and cl[k] < anchor * (1 - s) ** (nlots + 1):
            for f, _ in lots:
                cash += lot * cl[k] / f * (1 - TAKER - 0.0010)
                closed.append((t[k], cl[k] / f - 1 - TAKER - 0.0010 - MAKER))
            lots = []
        if not lots:
            anchor = cl[k]
        curve.append((t[k], cash + sum(lot * cl[k] / f for f, _ in lots)))
    return closed, curve


def curve_stats(curve, sel):
    pts = [(t, e) for t, e in curve if sel(t)]
    if len(pts) < 48:
        return None
    eq0, peak, mdd = pts[0][1], pts[0][1], 0.0
    for _, e in pts:
        peak = max(peak, e); mdd = min(mdd, e / peak - 1)
    yrs = (pts[-1][0] - pts[0][0]) / (365 * 24 * H)
    return (pts[-1][1] / eq0) ** (1 / yrs) - 1 if yrs > 0 and pts[-1][1] > 0 else -1, mdd


def main():
    coins = load()
    periods = ((("2020-22 (in)", lambda t: t < SPLIT), ("2023-26 (out)", lambda t: t >= SPLIT)) if SRC == "bn"
               else (("all (out)", lambda t: True),))
    t0 = min(c["t"][0] for c in coins.values()); t1 = max(c["t"][-1] for c in coins.values())
    print(f"{SRC}: {len(coins)} coins, {datetime.fromtimestamp(t0/1000, timezone.utc):%Y-%m-%d} to "
          f"{datetime.fromtimestamp(t1/1000, timezone.utc):%Y-%m-%d}\n")

    print("B. Crash bounce (alt drops > 8% in 4h) with a profit target; entry 1h late + 0.35% slippage; exit at 48h if neither hits")
    for tp in (0.02, 0.03, 0.05):
        for stop in (None, 0.05, 0.10):
            tr = crash_tp(coins, tp, stop)
            line = f"  TP +{tp*100:.0f}% stop {('-%d%%' % (stop*100)) if stop else 'none':5s}"
            for lab, sel in periods:
                r = [x for t, x, _, _ in tr if sel(t)]
                if len(r) < 10:
                    line += f" | {lab}: n={len(r)}"; continue
                days = {}
                for t, x, _, _ in tr:
                    if sel(t): days.setdefault(t // 86400_000, []).append(x)
                dm = [st.mean(v) for v in days.values()]
                td = st.mean(dm) / (st.pstdev(dm) / math.sqrt(len(dm))) if len(dm) > 2 and st.pstdev(dm) else 0
                line += (f" | {lab}: n={len(r):5d} WIN {sum(x > 0 for x in r)/len(r)*100:3.0f}% avg {st.mean(r)*100:+.2f}% "
                         f"worst {min(r)*100:+.0f}% t(days) {td:+.1f}")
            print(line)

    print("\nC. Grid (limit orders) on BTC, ETH, SOL: buy every S% lower (max N lots), sell each lot at +S%. Capital = N lots, 1x")
    print("   'win' = share of closed lots with a profit; CAGR and max drawdown include open (unrealized) lots")
    for s in (0.01, 0.02, 0.03):
        for nlots in (5, 10):
            for stop in (False, True):
                for lab, sel in periods:
                    res = []
                    for n in ("BTC", "ETH", "SOL"):
                        if n not in coins:
                            continue
                        closed, curve = grid(coins[n], s, nlots, stop)
                        cs = curve_stats(curve, sel)
                        cr = [x for t, x in closed if sel(t)]
                        span = sum(1 for t, _ in curve if sel(t)) / 24
                        if cs and cr:
                            res.append((n, cs[0], cs[1], sum(x > 0 for x in cr) / len(cr), len(cr) / max(span, 1)))
                    if res:
                        print(f"  S {s*100:.0f}% N {nlots:2d} stop {'yes' if stop else 'no ':3s} {lab:14s} " + "  ".join(
                            f"{n}: CAGR {cg*100:+6.1f}% DD {dd*100:5.0f}% win {w*100:3.0f}% {tpd:.1f}/day" for n, cg, dd, w, tpd in res))

    print("\nBuy & hold for comparison (same periods):")
    for lab, sel in periods:
        out = []
        for n in ("BTC", "ETH", "SOL"):
            if n in coins:
                c = coins[n]; pts = [(t, x) for t, x in zip(c["t"], c["c"]) if sel(t)]
                yrs = (pts[-1][0] - pts[0][0]) / (365 * 24 * H)
                peak, mdd = pts[0][1], 0
                for _, x in pts:
                    peak = max(peak, x); mdd = min(mdd, x / peak - 1)
                out.append(f"{n}: CAGR {((pts[-1][1]/pts[0][1])**(1/yrs)-1)*100:+6.1f}% DD {mdd*100:5.0f}%")
        print(f"  {lab:14s} " + "  ".join(out))


if __name__ == "__main__":
    main()
