"""Shorting meme-coin perps after a strong run, taking small profits: does it make money?

Usage: python research/backtest_meme_short.py data_dir      (files from research/fetch_perps.py memes)

Rules (4-hour candles, Hyperliquid, 41 meme listings incl. delisted ones):
- Signal: the last 24 h return reaches the threshold at a candle close, with $1M+ traded in those 24 h.
- Entry: short at the next candle's open. One position per coin at a time.
- Exit: take-profit, stop-loss, or time limit (close of the last candle). If a candle touches both the stop and the target, the
  STOP is assumed to have come first. Stops and targets that gap are filled at the candle's open.
- Costs: 0.10% of the position per side (fee + slippage). Funding is added where its history has been downloaded.
- A short with no stop can lose more than 100% of the position (the coin can more than double).
- "Any time" = the same exits entered every 24 h whatever the price did: meme coins fell a lot in this period, so shorting at random
  is the fair yardstick, not zero.
- t-stat on weekly averages, since pumps come in clusters.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

COST, BAR = 0.001, 4 * 3600_000


def load(d):
    out = {}
    for p in sorted(Path(d).glob("hl4h_*.csv")):
        a = pd.read_csv(p, header=None).values.astype(float)
        c = p.stem[5:]
        f = Path(d) / f"hl_{c}_funding.csv"
        cum = None
        if f.exists():
            x = pd.read_csv(f, header=None)
            cum = (x[0].values, np.concatenate([[0], np.cumsum(x[1].values)]))
        out[c] = (a, cum)
    return out


def trades(data, thr, tp, sl, bars, anytime=False, target_first=False, rollover=False, liq_loss=None):
    """target_first: the kind assumption when a candle touches both. rollover: wait for the first 4 h candle that closes below the
    previous candle's low, within 2 days of the pump. liq_loss: loss booked when `sl` is a liquidation price (the whole margin)."""
    rows = []
    for c, (a, cum) in data.items():
        t, o, h, l, cl, v = a.T
        n, i = len(t), 6
        dv = pd.Series(v * cl).rolling(6).sum().values
        while i < n - 1:
            contiguous = t[i] - t[i - 6] == 6 * BAR and t[i + 1] - t[i] == BAR
            if not contiguous or dv[i] < 1e6 or not (anytime or cl[i] / cl[i - 6] - 1 >= thr):
                i += 1
                continue
            if rollover:
                k = next((k for k in range(i + 1, min(i + 13, n - 1)) if cl[k] < l[k - 1]), None)
                if k is None:
                    i += 12
                    continue
                i = k
            e, px = i + 1, o[i + 1]
            last = min(e + bars - 1, n - 1)
            out, worst = None, 0.0
            for j in range(e, last + 1):
                S, T = px * (1 + sl) if sl else np.inf, px * (1 - tp) if tp else 0
                worst = max(worst, min(h[j], S) / px - 1)
                if h[j] >= S and not (target_first and l[j] <= T and o[j] < S):
                    out = max(S, o[j]) if liq_loss is None else px * (1 + liq_loss); break
                if l[j] <= T:
                    out = min(T, o[j]); break
            if out is None:
                out = cl[last]; j = last
            r = 1 - out / px - COST * (1 + out / px)
            fund = np.nan
            if cum is not None:
                k0, k1 = np.searchsorted(cum[0], [t[e], t[j] + BAR])
                fund = cum[1][k1] - cum[1][k0]          # longs pay shorts when positive
                r += fund
            rows.append((c, t[i], r, worst, (j - e + 1) * 4, fund))
            i = max(j, i + 6) if anytime else j + 1
    T = pd.DataFrame(rows, columns=["coin", "t", "r", "worst", "hours", "fund"])
    T["date"] = pd.to_datetime(T.t, unit="ms")
    return T.sort_values("t").reset_index(drop=True)


def line(name, T):
    if len(T) < 15:
        print(f"{name:46} {len(T):5d}  too few"); return
    w = T.groupby(T.date.dt.to_period("W")).r.mean()
    t = w.mean() / w.std(ddof=1) * np.sqrt(len(w))
    win, los = T.r[T.r > 0], T.r[T.r <= 0]
    eq = T.r.cumsum(); dd = (eq - eq.cummax().clip(lower=0)).min()
    mid = T.date.iloc[0] + (T.date.iloc[-1] - T.date.iloc[0]) / 2
    print(f"{name:46} {len(T):5d} {(T.r>0).mean()*100:4.0f}% {T.r.mean()*100:+6.2f}% {win.mean()*100:+6.1f}% {los.mean()*100:+7.1f}% "
          f"{T.r.min()*100:+7.0f}% {t:+5.1f} {T.r.sum()*100:+8.0f}% {dd*100:+7.0f}% {T.hours.mean():5.0f}h | "
          f"{T.r[T.date<mid].mean()*100:+6.2f}% {T.r[T.date>=mid].mean()*100:+6.2f}%")


def account(T, size, slots=5, start=1000.0):
    """Account balance: each trade's position = `size` x the balance at entry, at most `slots` open at once; booked at exit."""
    bal, open_, curve = start, [], []
    for r in T.itertuples():
        for x in sorted(x for x in open_ if x[0] <= r.t):
            bal += x[1]; curve.append(bal)
        open_ = [x for x in open_ if x[0] > r.t]
        if bal <= start * .02:
            return 0.0, -1.0
        if len(open_) < slots:
            open_.append((r.t + r.hours * 3600_000, bal * size * r.r))
    for x in sorted(open_):
        bal += x[1]; curve.append(bal)
    e = np.maximum(np.array([start] + curve), 0)
    return max(bal, 0.0), (e / np.maximum.accumulate(e) - 1).min()


def main(d):
    D = load(d)
    have = sum(1 for v in D.values() if v[1] is not None)
    print(f"{len(D)} meme coins ({have} with funding), {pd.to_datetime(min(v[0][0,0] for v in D.values()),unit='ms').date()} .. "
          f"{pd.to_datetime(max(v[0][-1,0] for v in D.values()),unit='ms').date()}\n")
    hdr = (f"{'':46} {'n':>5} {'won':>5} {'avg':>7} {'avgwin':>7} {'avgloss':>8} {'worst':>8} {'t':>5} {'sum':>9} {'drawdn':>8} {'hold':>6} | 1st half 2nd half")
    print("sum / drawdn: total result and worst losing stretch, in % of ONE position size (same dollar amount each trade)\n")
    print("=== A. No target, no stop: what happens after a pump? (short, held for a fixed time) ===\n" + hdr)
    for bars, lab in ((6, "1 day"), (18, "3 days"), (42, "7 days")):
        for thr in (.2, .3, .5):
            line(f"up {thr*100:.0f}%+ in 24h, hold {lab}", trades(D, thr, None, None, bars))
        line(f"any time, hold {lab}", trades(D, 0, None, None, bars, True))
    print("\n=== B. Small profit target, up to 7 days ===\n" + hdr)
    for thr in (.2, .3):
        for tp in (.03, .05, .10):
            for sl in (None, .10, .20):
                line(f"up {thr*100:.0f}%+, target {tp*100:.0f}%, stop {'none' if not sl else f'{sl*100:.0f}%'}", trades(D, thr, tp, sl, 42))
    for tp in (.03, .05, .10):
        for sl in (None, .10, .20):
            line(f"any time, target {tp*100:.0f}%, stop {'none' if not sl else f'{sl*100:.0f}%'}", trades(D, 0, tp, sl, 42, True))
    print("\n=== C. How far it went AGAINST the short first (up 20%+, target 5%, no stop, 7 days) ===")
    T = trades(D, .2, .05, None, 42)
    for x in (.05, .1, .2, .3, .5, 1):
        print(f"  ran another {x*100:.0f}%+ higher: {(T.worst>=x).mean()*100:5.1f}% of trades ({int((T.worst>=x).sum())})")
    print("  worst five:", "; ".join(f"{r.coin} {r.date.date()} {r.r*100:+.0f}%" for r in T.nsmallest(5, "r").itertuples()))
    if T.fund.notna().any():
        print(f"  funding received per trade: avg {T.fund.mean()*100:+.2f}%, worst {T.fund.min()*100:+.2f}%")
    print("\n=== D. Kind assumption instead: target first when a candle touches both ===\n" + hdr)
    for tp in (.03, .05, .10):
        for sl in (.10, .20):
            line(f"up 20%+, target {tp*100:.0f}%, stop {sl*100:.0f}%", trades(D, .2, tp, sl, 42, target_first=True))
    print("\n=== E. Leverage, isolated margin, no stop: liquidation loses the whole margin (5% maintenance) ===")
    print("    result per trade as % of the margin put up")
    for tp in (.03, .05, .10):
        for L in (1, 2, 3, 5, 10):
            T = trades(D, .2, tp, (1 / L - .05) / 1.05, 42, liq_loss=1 / L)
            lq = (T.r < -.97 / L).mean()
            print(f"  target {tp*100:.0f}%, {L:2d}x: won {(T.r>0).mean()*100:3.0f}%, liquidated {lq*100:4.1f}% of trades (1 in {1/max(lq,1e-9):.0f}), "
                  f"avg {T.r.mean()*L*100:+6.2f}% of margin, wins needed to pay for one liquidation: {1/L/T.r[T.r>0].mean():.0f}")
    print("\n=== F. $1,000 account, at most 5 trades open, position = share of the balance ===")
    for tp, sl in ((.03, None), (.05, None), (.10, None), (.05, .2), (.10, .2)):
        T = trades(D, .2, tp, sl, 42)
        print(f"  target {tp*100:.0f}%, stop {'none' if not sl else f'{sl*100:.0f}%':4}: " + " | ".join(
            f"{z*100:.0f}% each: ${account(T, z)[0]:,.0f} (worst drop {account(T, z)[1]*100:.0f}%)" for z in (.05, .10, .25, .5, 1)))
    print("\n=== G. Wait until it starts falling (4 h close below the previous candle's low) ===\n" + hdr)
    for tp in (.03, .05, .10, None):
        for sl in (None, .10, .20):
            line(f"up 20%+ then rolls over, target {'none' if not tp else f'{tp*100:.0f}%'}, stop {'none' if not sl else f'{sl*100:.0f}%'}",
                 trades(D, .2, tp, sl, 42, rollover=True))


if __name__ == "__main__":
    main(sys.argv[1])
