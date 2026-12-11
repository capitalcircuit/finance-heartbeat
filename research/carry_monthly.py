"""The exact bot rule, month by month on Hyperliquid hourly funding: short perp + hold the same coin on Hyperliquid spot.
Rules: (a) always on; (b) on only while the trailing 7-day average funding is above 5%/yr (checked daily; exit/enter costs
paid). Costs per switch: perp taker 0.045% + spot 0.07% + 0.02% slippage per leg. Basis = change in the perp's premium.
Capital = spot value + perp margin at 2x (so return per $ = carry / 1.5).
    python3 research/carry_monthly.py"""
import sys
from datetime import datetime, timezone
sys.argv = [sys.argv[0], "hl"]
import backtest_hl as B

DAY = B.DAY
COST = 0.00045 + 0.0007 + 2 * 0.0002   # one switch (enter OR exit), both legs
CAP = 1.5
coins = B.load()
mon = lambda d: datetime.fromtimestamp(d / 1000, timezone.utc).strftime("%Y-%m")


def run(name, filt):
    c = coins[name]
    days = sorted(c["fund"])
    on, out = False, {}
    for d in days[8:]:
        if d - DAY not in c["fund"] or c["fund"][d][2] is None or c["fund"][d - DAY][2] is None:
            continue
        f7 = B.trailing_funding(c, d, 7)
        want = True if not filt else (f7 is not None and f7 * 365 > 0.05)
        pnl = -COST if want != on else 0.0
        on = want
        if on:
            pnl += c["fund"][d][0] - (c["fund"][d][2] - c["fund"][d - DAY][2])
        out.setdefault(mon(d), []).append(pnl / CAP)
    return out


res = {(n, f): run(n, f) for n in ("BTC", "ETH", "SOL", "HYPE") if n in coins for f in (False, True)}
months = sorted({m for v in res.values() for m in v})
print("% return on capital per month (both legs on Hyperliquid, 2x margin). a = always on, f = on when 7d funding > 5%/yr")
print("month    " + "".join(f"{n+(' f' if f else ' a'):>9s}" for n, f in res))
tot = {k: 1.0 for k in res}
neg = {k: 0 for k in res}
for m in months:
    row = []
    for k, v in res.items():
        r = sum(v.get(m, [])) if m in v else None
        if r is not None:
            tot[k] *= 1 + r
            neg[k] += r < 0
        row.append(f"{r*100:+8.2f}%" if r is not None else f"{'':>9s}")
    print(f"{m}  " + "".join(row))
print("\ntotal    " + "".join(f"{(tot[k]-1)*100:+8.1f}%" for k in res))
print("months<0 " + "".join(f"{neg[k]:>9d}" for k in res))
for k, v in res.items():
    last12 = [m for m in months if m in v][-12:]
    g = 1.0
    for m in last12:
        g *= 1 + sum(v[m])
    print(f"  {k[0]} {'filtered' if k[1] else 'always  '}: last 12 months {(g-1)*100:+.1f}%")
