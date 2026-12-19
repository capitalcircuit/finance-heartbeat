"""Can a real stop-loss capture the 'lottery coin' short found in quant_ic.py?
quant_ic.py: high-volatility / big-single-day coins rank worse next week (rank IC t -5 to -7 in train AND test), but a plain
weekly short loses because a few of them explode; capping each coin-week at +-50% turned it into +160%/yr. A cap is not tradable,
a stop is. Here every short is simulated on HOURLY bars: stop when the hourly high reaches entry x (1 + stop); filled at the stop
price, or at the open if the hour gapped past it, plus 0.10% extra slippage; otherwise out after 7 days. 0.15% round trip + real funding.
Weekly: short the 10% of the universe ($5M+ 30d volume, 21+ days listed) with the highest score, equal weight, 1x.
Signals fixed by quant_ic.py's TRAIN results: idio volatility 28d, biggest day 28d (MAX), volatility 28d, and the composite.
Compared with shorting the whole universe with the same stop.
    python research/quant_stop.py <folder of <COIN>.npz>   -> research/quant_stop.txt"""
import sys
from math import sqrt
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from screen_search import load
from quant_ic import features, tstat

SPLIT = pd.Timestamp("2025-07-01"); HOLD = 168; COST = .0015; SLIP = .001
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def main(folder):
    names, T, O, H, L, C, V, FU = load(folder); m, n = O.shape
    d0 = int((T[0] // 3_600_000) % 24); s0 = (24 - d0) % 24; nd = (n - s0) // 24
    idx = s0 + np.arange(nd) * 24
    P = C[:, idx + 23].astype(np.float64)
    Vd = np.add.reduceat(np.nan_to_num(V[:, s0:s0 + nd * 24]), np.arange(0, nd * 24, 24), axis=1)
    Fd = FU[:, idx + 24] - FU[:, idx]
    days = pd.to_datetime(T[idx], unit="ms").normalize()
    F, R, age, v30 = features(P, Vd, Fd, names.index("BTCUSDT"))
    uni = (age >= 21) & (v30 >= 5e6) & np.isfinite(P)

    # composite exactly as quant_ic.py picked it on train (|t| >= 2.5), signs from train IC
    picks = {"biggest day 28d (MAX)": 1, "skew 28d": 1, "volatility 28d": 1, "idio volatility 28d": 1,
             "size (log volume)": 1, "funding 3d": 1, "age (log days listed)": -1}   # +1 = high value falls more
    Z = np.zeros_like(P); cnt = np.zeros_like(P)
    for k, sg in picks.items():
        S = np.where(uni, F[k], np.nan); z = np.clip((S - np.nanmean(S, 0)) / np.nanstd(S, 0), -3, 3)
        Z += np.nan_to_num(sg * z); cnt += np.isfinite(z)
    SC = {"idio volatility 28d": F["idio volatility 28d"], "biggest day 28d (MAX)": F["biggest day 28d (MAX)"],
          "volatility 28d": F["volatility 28d"], "composite (7 signals)": np.where(cnt >= 4.2, Z / np.maximum(cnt, 1), np.nan)}

    def trade(j, h0, stop):
        e = C[j, h0]
        if not np.isfinite(e) or e <= 0: return np.nan
        hs = slice(h0 + 1, min(h0 + 1 + HOLD, n)); hh = H[j, hs]; oo = O[j, hs]; cc = C[j, hs]
        ok = np.isfinite(cc)
        if not ok.any(): return np.nan
        last = np.flatnonzero(ok)[-1]
        x = None
        if stop:
            lvl = e * (1 + stop); hit = np.flatnonzero(np.nan_to_num(hh, nan=0) >= lvl)
            if len(hit) and hit[0] <= last:
                i = hit[0]; px = max(lvl, oo[i] if np.isfinite(oo[i]) else lvl) * (1 + SLIP); x = (i, px)
        if x is None: x = (last, cc[last])
        i, px = x
        fund = FU[j, h0 + 2 + i] - FU[j, h0 + 1]          # paid by longs while short = received
        return -(px / e - 1) + fund - COST

    def book(score, stop, top=.1, skip=0, u=uni):
        wk = {}
        for d in range(60, nd - 8 - skip, 7):
            ix = np.flatnonzero(u[:, d] & np.isfinite(score[:, d]))
            if len(ix) < 30: continue
            k = max(3, int(len(ix) * top)); pick = ix[np.argsort(-score[ix, d])[:k]] if top < 1 else ix
            h0 = idx[d + skip] + 23
            r = np.array([trade(j, h0, stop) for j in pick]); r = r[np.isfinite(r)]
            if len(r): wk[days[d + skip]] = (r.mean(), (r <= -stop + 1e-9 - COST - .05).mean() if stop else 0)
        s = pd.Series({t: v[0] for t, v in wk.items()}); return s

    def line(s, base):
        ex = s - base.reindex(s.index); out = []
        for nm, msk in (("train", s.index < SPLIT), ("test", s.index >= SPLIT)):
            a = s[msk]; e = ex[msk]; eq = (1 + a).cumprod(); dd = (eq / eq.cummax() - 1).min()
            out.append(f"{nm} {a.mean()*5200:+7.1f}%/yr Sh {a.mean()/a.std()*sqrt(52):+.2f} dd {dd*100:5.0f}% | vs all {e.mean()*5200:+6.1f} t {tstat(e):+.2f}")
        return "  ".join(out)

    say(f"{m} coins; weekly from {days[60].date()}; train to 2025-06-30, test after. Hourly stops with gap fills, 0.15% + 0.10% stop slippage + funding.\n")
    keep = {}
    for stop in (None, .5, .35, .25, .15):
        base = book(SC["volatility 28d"], stop, top=1.0)
        say(f"=== stop {'none' if stop is None else f'+{int(stop*100)}%'} ===   whole universe short: "
            f"train {base[base.index<SPLIT].mean()*5200:+.1f}%/yr  test {base[base.index>=SPLIT].mean()*5200:+.1f}%/yr")
        for nm, sc in SC.items():
            s = book(sc, stop); keep[(nm, stop)] = (s, base)
            say(f"  {nm:24s} {line(s, base)}")
    # robustness on the best-looking stop for the composite and idio vol
    say("\nRobustness (one day late, worst 20%, $20M+ coins, by year):")
    big = uni & (v30 >= 2e7)
    for nm in ("idio volatility 28d", "composite (7 signals)"):
        for stop in (.35, .25):
            b1 = book(SC["volatility 28d"], stop, top=1.0, skip=1); s1 = book(SC[nm], stop, skip=1)
            b2 = book(SC["volatility 28d"], stop, top=1.0, u=big); s2 = book(SC[nm], stop, u=big)
            s3 = book(SC[nm], stop, top=.2)
            say(f"  {nm} stop +{int(stop*100)}%  1 day late: {line(s1, b1)}")
            say(f"  {nm} stop +{int(stop*100)}%  $20M+:      {line(s2, b2)}")
            say(f"  {nm} stop +{int(stop*100)}%  worst 20%:  {line(s3, keep[(nm, stop)][1])}")
            s, base = keep[(nm, stop)]
            yrs = "  ".join(f"{y}: {s[s.index.year==y].mean()*5200:+.0f}/{base.reindex(s.index)[s.index.year==y].mean()*5200:+.0f}" for y in sorted(set(s.index.year)))
            say(f"     by year (book/all, %/yr): {yrs}   months up {(s.resample('ME').sum()>0).mean()*100:.0f}%")
    Path(__file__).with_name("quant_stop.txt").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
