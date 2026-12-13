"""Short a Hyperliquid alt/meme coin after a big run, take 3% and leave. Hourly candles, ~7 months, every listed coin (research/hl_data_1h, from hl_fetch_1h.py).
Entry: next hour's open after the signal at an hourly close. Costs: 0.15% per side (0.045% taker fee + about half of a 20 bp spread). Funding not included.
If one candle touches both stop and target, the stop is assumed first (kind version printed too). One position per coin; 'any time' = the same trade on the same coins every 24 h.
    python research/backtest_pump_fade.py"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

H, COST = 3600_000, .0015
MAJOR = {"BTC", "ETH", "SOL", "BNB", "XRP", "PAXG", "LTC", "BCH", "TRX", "LINK", "ADA", "XMR", "XLM"}
D = {}
for p in sorted(Path(__file__).with_name("hl_data_1h").glob("*.json")):
    a = np.array(json.loads(p.read_text()), float)
    if p.stem not in MAJOR and len(a) > 200:
        D[p.stem] = a


def trades(sig, tp=.03, sl=None, bars=72, minvol=2e6, liq=None, kind=False):
    R = []
    for c, a in D.items():
        t, o, h, l, cl, v = a.T; n = len(t)
        v24 = pd.Series(v).rolling(24).sum().values
        r24 = np.full(n, np.nan); r24[24:] = cl[24:] / cl[:-24] - 1
        r1 = np.full(n, np.nan); r1[1:] = cl[1:] / cl[:-1] - 1
        S = sig(r24, r1, cl, h) & (v24 >= minvol); i = 24
        while i < n - 1:
            if not S[i] or t[i + 1] - t[i] != H:
                i += 1; continue
            e, px, out, worst = i + 1, o[i + 1], None, 0
            last = min(e + bars - 1, n - 1); X = px * (1 + (liq or sl)) if (liq or sl) else np.inf; T = px * (1 - tp)
            for j in range(e, last + 1):
                if h[j] >= X and not (kind and l[j] <= T and o[j] < X):
                    out = max(X, o[j]); worst = max(worst, X / px - 1); break
                worst = max(worst, h[j] / px - 1)
                if l[j] <= T:
                    out = T; break
            if out is None: out = cl[last]; j = last
            R.append((c, t[i], 1 - out / px - COST * 2, worst, j - e + 1)); i = max(j, i + 24) if sig is ANY else j + 1
    return pd.DataFrame(R, columns=["coin", "t", "r", "worst", "hours"]).sort_values("t").reset_index(drop=True)


ANY = lambda r24, r1, c, h: np.ones(len(c), bool)
day = lambda x: lambda r24, r1, c, h: r24 >= x
hour = lambda x: lambda r24, r1, c, h: r1 >= x


def line(name, T):
    if len(T) < 20: print(f"{name:44}{len(T):6}  too few"); return
    w = T.groupby(T.t // (7 * 24 * H)).r.mean(); t = w.mean() / w.std() * len(w) ** .5; mid = (T.t.iloc[0] + T.t.iloc[-1]) / 2
    W, L = T.r[T.r > 0], T.r[T.r <= 0]
    print(f"{name:44}{len(T):6}{len(W)/len(T)*100:6.1f}%{T.r.mean()*100:+8.2f}%{W.mean()*100:+7.1f}%{L.mean()*100:+8.1f}%{T.r.min()*100:+8.0f}%{t:+6.1f}{T.hours.median():5.0f}h | {T.r[T.t<mid].mean()*100:+.2f}% {T.r[T.t>=mid].mean()*100:+.2f}%")


if __name__ == "__main__":
    print(len(D), "coins", *(pd.to_datetime(f(x[g, 0] for x in D.values()), unit="ms").date() for f, g in ((min, 0), (max, -1))))
    print(f"{'':44}{'n':>6}{'won':>7}{'avg':>9}{'win':>8}{'loss':>9}{'worst':>9}{'t':>6}{'hold':>6} | halves")
    for nm, s in (("up 10%+ in 24h", day(.1)), ("up 20%+ in 24h", day(.2)), ("up 30%+ in 24h", day(.3)), ("up 50%+ in 24h", day(.5)), ("up 5%+ in 1h", hour(.05)), ("up 10%+ in 1h", hour(.1)), ("any time", ANY)):
        for bars, sl in ((4, None), (24, None), (72, None), (168, None), (72, .03), (72, .05), (72, .1), (72, .2)):
            line(f"{nm}, max {bars}h, stop {sl or 'none'}", trades(s, sl=sl, bars=bars))
        print()
    line("up 20%+, stop 5%, target first", trades(day(.2), sl=.05, kind=True)); line("up 20%+, stop 10%, target first", trades(day(.2), sl=.1, kind=True))
    for v in (5e6, 2e7, 1e8): line(f"up 20%+, 72h, volume ${v/1e6:.0f}M+", trades(day(.2), minvol=v))
    T = trades(day(.2), bars=168)
    print("\nran against the short first:", {f"{x:.0%}": f"{(T.worst >= x).mean():.1%}" for x in (.05, .1, .2, .3, .5, 1)}); print(T.nsmallest(8, "r").assign(t=lambda x: pd.to_datetime(x.t, unit="ms")).to_string())
    w = (T.r > 0).mean(); print("chance of n wins in a row:", {n: f"{w**n:.0%}" for n in (5, 10, 20, 30)})
    for L in (2, 3, 5, 10):
        q = (1 / L - .05) / 1.05; T = trades(day(.2), bars=168, liq=q); lq = T.worst >= q - 1e-9; r = np.where(lq, -1, T.r * L)
        print(f"{L}x isolated, no stop: liquidated {lq.mean():.1%}, avg {r.mean():+.1%} of margin per trade, won {(r > 0).mean():.0%}")
