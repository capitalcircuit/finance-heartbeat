"""Perpetual-futures methods: funding carry, funding as a contrarian signal, trend following, cross-coin funding carry.

Usage: python research/backtest_perps.py data_dir       (files from research/fetch_perps.py)

Funding = fraction of the position longs pay shorts (negative: shorts pay). Signals use data up to a UTC day's close and are held
from that close to the next one (perps trade around the clock). Costs 0.05% of the position per side (fee + slippage), BTC/ETH;
0.10% per side for the cross-coin test. Percentiles only look back (365 days), never ahead.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DAY = 86400_000


def day_frame(d, tag):
    px = pd.read_csv(Path(d) / f"{tag}_px.csv", header=None, names=["t", "c"])
    f = pd.read_csv(Path(d) / f"{tag}_funding.csv", header=None, names=["t", "r", "i"])
    # a payment stamped exactly at midnight belongs to the day that just ended; Hyperliquid stamps arrive a few ms late
    f["day"] = (f.t - 60_000) // DAY
    px["day"] = px.t // DAY
    x = pd.DataFrame({"c": px.groupby("day").c.last()})
    x["f"] = f.groupby("day").r.sum()
    x.index = pd.to_datetime(x.index * DAY, unit="ms")
    return x.iloc[1:-1].assign(f=lambda z: z.f.fillna(0))          # first and last days are partial


def perf(r):
    r = r.dropna(); eq = (1 + r).cumprod()
    return dict(yr=eq.iloc[-1] ** (365 / len(r)) - 1, vol=r.std() * 365 ** .5,
                sh=r.mean() / r.std() * 365 ** .5 if r.std() else np.nan, dd=(eq / eq.cummax() - 1).min())


def show(name, r, cut):
    p, a, b = perf(r), perf(r[:cut]), perf(r[cut:])
    print(f"{name:52} {p['yr']*100:+7.1f}% {p['vol']*100:5.0f}% {p['sh']:6.2f} {p['dd']*100:+6.0f}% | {a['yr']*100:+7.1f}% {b['yr']*100:+7.1f}%")


def majors(d):
    for coin in ("BTC", "ETH"):
        x = day_frame(d, f"deribit_{coin}")
        ret = x.c.pct_change()
        cut = x.index[len(x) // 2]
        print(f"\n################ {coin} (Deribit), {x.index[0].date()} .. {x.index[-1].date()}; halves split at {cut.date()} ################")
        print("\n1) FUNDING CARRY: hold the coin, short the same amount of perp, collect funding (no price exposure)")
        y = x.f.groupby(x.index.year).sum() * 100
        print("   funding collected per year: " + "  ".join(f"{k}: {v:+.1f}%" for k, v in y.items()))
        eq = x.f.cumsum()
        print(f"   average {x.f.mean()*365*100:+.1f}% a year; worst give-back {(eq-eq.cummax()).min()*100:.1f}%; days with positive funding {(x.f>0).mean()*100:.0f}%; "
              f"last 12 months {x.f[-365:].sum()*100:+.1f}%")
        print("\n2) FUNDING AS A SIGNAL: price change after extreme 3-day funding (vs the previous 365 days)")
        f3 = x.f.rolling(3).sum()
        pc = f3.rolling(365).apply(lambda w: (w[:-1] < w[-1]).mean(), raw=True)
        print(f"   {'':38}{'days':>5} " + " ".join(f"{f'next {h}d':>10} {'up':>4}" for h in (1, 7, 30)) + "   | 30d by half")
        for nm, m in (("any day", pc.notna()), ("very high funding (top 10%)", pc >= .9), ("very low / negative (bottom 10%)", pc <= .1)):
            s = f"   {nm:38}{int(m.sum()):5d} "
            for h in (1, 7, 30):
                g = (x.c.shift(-h) / x.c - 1)[m].dropna(); s += f"{g.mean()*100:+9.2f}% {(g>0).mean()*100:3.0f}% "
            g = (x.c.shift(-30) / x.c - 1)[m].dropna()
            print(s + f"  | {g[:cut].mean()*100:+.1f}% / {g[cut:].mean()*100:+.1f}%")
        print("\n3) TREND FOLLOWING on the perp, funding and costs included")
        print(f"{'':52} {'per yr':>8} {'vol':>6} {'Sharpe':>6} {'maxDD':>7} | {'1st half':>8} {'2nd half':>8}")
        st = x.index[200]
        def run(pos):
            pos = pos.astype(float)
            r = pos.shift(1) * (ret - x.f) - pos.diff().abs().shift(1) * .0005
            return r[st:]
        show("Hold the coin (spot, no funding)", ret[st:], cut)
        show("Hold the perp long (pays funding)", run(pd.Series(1.0, x.index)), cut)
        for n in (20, 50, 100, 200):
            up = x.c > x.c.rolling(n).mean()
            show(f"Long above the {n}-day average, else flat", run(up), cut)
            show(f"Long above / short below the {n}-day average", run(up * 2.0 - 1), cut)
        mom = x.c > x.c.shift(28)
        show("Long if up over 28 days, else flat", run(mom), cut)
        show("Long if up / short if down over 28 days", run(mom * 2.0 - 1), cut)


def cross(d):
    from fetch_perps import MEMES
    X = {}
    for p in sorted(Path(d).glob("hl_*_funding.csv")):
        c = p.stem[3:-8]
        if c not in MEMES or c in ("DOGE", "kPEPE"):              # the first coins listed; not the hand-made meme list
            X[c] = day_frame(d, f"hl_{c}")
    if len(X) < 15:
        print(f"\n4) cross-coin carry: only {len(X)} coins downloaded, skipped"); return
    C = pd.DataFrame({k: v.c for k, v in X.items()}); F = pd.DataFrame({k: v.f for k, v in X.items()}).reindex(C.index)
    print(f"\n################ 4) CROSS-COIN CARRY, Hyperliquid, {len(X)} first-listed coins (delisted included), {C.index[0].date()} .. {C.index[-1].date()} ################")
    print("   every 7 days: short the 30% with the highest 7-day funding, long the 30% with the lowest, equal amounts")
    print("   funding per year: " + "  ".join(f"{c} {F[c].mean()*36500:+.0f}%" for c in ("BTC", "ETH", "SOL", "DOGE") if c in F))
    f7, res = F.rolling(7, min_periods=7).sum(), []
    old = pd.Series(0.0, C.columns)
    for i in range(7, len(C) - 7, 7):
        s = f7.iloc[i][C.iloc[i].notna()].dropna()
        if len(s) < 10:
            continue
        k = int(len(s) * .3); s = s.sort_values()
        w = pd.Series(0.0, C.columns); w[s.index[:k]] = 1 / k; w[s.index[-k:]] = -1 / k
        end = C.iloc[i:i + 8].ffill().iloc[-1]                     # a coin delisted mid-week exits at its last price
        price, fund = (w * (end / C.iloc[i] - 1)).sum(), -(w * F.iloc[i + 1:i + 8].sum()).sum()
        res.append((C.index[i], price, fund, (w - old).abs().sum() * .001)); old = w
    R = pd.DataFrame(res, columns=["d", "price", "fund", "cost"]).set_index("d")
    net = R.price + R.fund - R.cost
    h = len(R) // 2
    for nm, r in (("price moves", R.price), ("funding", R.fund), ("costs", -R.cost), ("NET", net)):
        print(f"   {nm:12} {r.mean()*52*100:+7.1f}% a year  (halves {r[:h].mean()*5200:+.1f}% / {r[h:].mean()*5200:+.1f}%)  t {r.mean()/r.std()*len(r)**.5:+.1f}")
    e = net.cumsum(); print(f"   worst losing stretch {(e-e.cummax()).min()*100:.0f}%, winning weeks {(net>0).mean()*100:.0f}% of {len(net)}")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    majors(sys.argv[1]); cross(sys.argv[1])
