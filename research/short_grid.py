"""Short only: every entry x take-profit x stop-loss. 841+ Binance USDT perpetuals incl. delisted, hourly candles + real funding, Dec 2023 - Nov 2026.
Signal at an hourly close ($2M+ traded in the 24 h before), short at the next open; out at -TP (profit), +SL (loss) or after 7 days. If target and stop fall in the same hour it counts
as the stop (hourly candles can't tell the order; this is strict for small targets). 0.15% per trade + real funding (shorts receive positive rates). One signal per coin per rule per 24 h.
Compared with shorting at random times (one per coin per day) with the same TP/SL, which removes the market's drift.
Picked on TRAIN (Dec 2023 - Jun 2025), judged on TEST (Jul 2025 - Nov 2026). t = weekly averages.
    python research/short_grid.py <folder of <COIN>.npz>  -> research/short_grid.txt"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd

HR = 3_600_000; W = 168; COST = .0015; VOL = 2e6; COOL = 24
TPL = np.array([.01, .02, .03, .05, .08, .10, .15, .20]); SLL = np.array([.03, .05, .08, .10, .15, .20, .25, .35, .50])
T0 = pd.Timestamp("2023-11-27").value // 10 ** 6; NW = 160; SPLITW = (pd.Timestamp("2025-07-01").value // 10 ** 6 - T0) // (7 * 24 * HR)
RULES = ["random (once a day)", "3 green hours", "4 green hours", "5 green hours", "6 green hours", "3 green hours, below 7-day avg", "3 green hours, BTC down 24 h",
         "4 green hours, volume 3x", "up 2% in 1 h", "up 3% in 1 h", "up 5% in 1 h", "up 5% in 4 h", "up 10% in 4 h", "up 10% in 24 h", "up 20% in 24 h", "up 30% in 24 h",
         "new 7-day high", "funding high", "funding high, up 10% in 24 h", "down 10% in 24 h", "below 7-day avg, down 5% in 24 h", "5 green hours, below 7-day avg"]


def first(cm, L):   # first hour each row's running max reaches each level (W = never), one sorted search
    k = len(cm); off = np.arange(k)[:, None] * 20.0; flat = (np.clip(cm, -1, 9) + off).ravel()
    pos = np.searchsorted(flat, (L[None, :] + off).ravel(), side="left").reshape(k, len(L)) - np.arange(k)[:, None] * W
    return np.minimum(pos, W)


def cool(E):
    out, last = [], -10 ** 9
    for e in E:
        if e - last >= COOL: out.append(e); last = e
    return np.array(out, int)


def coin(a):
    f, btc24 = a; z = np.load(f); k = z["k"]
    if len(k) < 2000 or f.stem in ("BTCDOMUSDT", "USDCUSDT"): return None
    k = k[np.argsort(k[:, 0])]; k = k[np.r_[True, np.diff(k[:, 0]) > 0]]
    T = np.arange(k[0, 0], k[-1, 0] + HR, HR); n = len(T); ix = ((k[:, 0] - T[0]) // HR).astype(int)
    o, h, l, c, v = (np.full(n, np.nan) for _ in range(5))
    for A, j in ((o, 1), (h, 2), (l, 3), (c, 4), (v, 5)): A[ix] = k[:, j]
    F = np.zeros(n + 1); fu = z["f"]
    if len(fu): np.add.at(F, np.clip(((fu[:, 0] - T[0]) // HR).astype(int), 0, n - 1) + 1, fu[:, 1])
    F = np.cumsum(F)
    v24 = pd.Series(np.nan_to_num(v)).rolling(24).sum().to_numpy(); bt = pd.Series(btc24).reindex(T.astype(np.int64)).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        G = c > o; zz = np.arange(n); g = zz - np.maximum.accumulate(np.where(~G, zz, -1))
        sh = lambda x, s: np.r_[np.full(s, np.nan), x[:-s]]
        r1 = c / o - 1; r4 = c / sh(c, 4) - 1; r24 = c / sh(c, 24) - 1
        ma = pd.Series(c).rolling(168, min_periods=160).mean().to_numpy(); hi7 = pd.Series(h).rolling(168, min_periods=160).max().to_numpy()
        f8 = F[1:] - np.r_[np.full(8, np.nan), F[1:-8]]; vr = v / (sh(v24, 1) / 24)
        S = [zz % 24 == 0, g == 3, g == 4, g == 5, g == 6, (g == 3) & (c < ma), (g == 3) & (bt < 0), (g == 4) & (vr >= 3),
             r1 >= .02, r1 >= .03, r1 >= .05, r4 >= .05, r4 >= .10, r24 >= .10, r24 >= .20, r24 >= .30, h >= hi7, f8 > .0003, (f8 > .0003) & (r24 >= .10),
             r24 <= -.10, (c < ma) & (r24 <= -.05), (g == 5) & (c < ma)]
    hw = np.lib.stride_tricks.sliding_window_view(np.nan_to_num(h, nan=-np.inf), W); lw = np.lib.stride_tricks.sliding_window_view(np.nan_to_num(l, nan=np.inf), W)
    out = np.zeros((4, len(RULES), len(TPL), len(SLL), NW), np.float32)   # sum, count, wins, sum of squares
    for ri, sig in enumerate(S):
        E = np.flatnonzero(sig & (v24 >= VOL)) + 1; E = E[(E < n - W - 1)]; E = E[np.isfinite(o[E]) & np.isfinite(o[E + W - 1])]; E = cool(E)
        if not len(E): continue
        p = o[E][:, None]
        down = np.maximum.accumulate(1 - lw[E] / p, axis=1); up = np.maximum.accumulate(hw[E] / p - 1, axis=1)
        tT = first(down, TPL); tS = first(up, SLL); fin = -(c[E + W - 1] / o[E] - 1)
        wk = np.clip((T[E] - T0) // (7 * 24 * HR), 0, NW - 1).astype(int)
        for a in range(len(TPL)):
            for b in range(len(SLL)):
                ta, tb = tT[:, a], tS[:, b]
                win = (ta < tb); loss = (tb <= ta) & (tb < W); x = np.where(win, ta, np.where(loss, tb, W - 1))
                r = np.where(win, TPL[a], np.where(loss, -SLL[b], fin)) + (F[E + x + 1] - F[E]) - COST
                np.add.at(out[0, ri, a, b], wk, r); np.add.at(out[1, ri, a, b], wk, 1); np.add.at(out[2, ri, a, b], wk, win); np.add.at(out[3, ri, a, b], wk, r * r)
    return out


def main(folder):
    bz = np.load(Path(folder) / "BTCUSDT.npz")["k"]; bz = bz[np.argsort(bz[:, 0])]
    btc24 = pd.Series(bz[:, 4], index=bz[:, 0].astype(np.int64)); btc24 = btc24 / btc24.shift(24) - 1
    files = sorted(Path(folder).glob("*.npz")); A = np.zeros((4, len(RULES), len(TPL), len(SLL), NW))
    with ProcessPoolExecutor(10) as ex:
        for x in ex.map(coin, [(f, btc24) for f in files]):
            if x is not None: A += x
    np.save("/tmp/claude-1000/s/672103586184/scratchpad/short_grid.npy", A)
    return A


def table(A):
    rows = []
    for ri, rn in enumerate(RULES):
        for a, tp in enumerate(TPL):
            for b, sl in enumerate(SLL):
                rec = {"entry": rn, "tp": tp * 100, "sl": sl * 100}
                for part, sel in (("train", slice(0, SPLITW)), ("test", slice(SPLITW, NW))):
                    s, n, w = A[0, ri, a, b, sel], A[1, ri, a, b, sel], A[2, ri, a, b, sel]
                    wm = s[n > 0] / n[n > 0]
                    rec[f"n_{part}"] = int(n.sum()); rec[f"avg_{part}"] = s.sum() / max(n.sum(), 1) * 100; rec[f"won_{part}"] = w.sum() / max(n.sum(), 1) * 100
                    rec[f"t_{part}"] = wm.mean() / wm.std() * len(wm) ** .5 if len(wm) > 5 else np.nan
                rows.append(rec)
    D = pd.DataFrame(rows); base = D[D.entry == RULES[0]].set_index(["tp", "sl"])
    for part in ("train", "test"): D[f"edge_{part}"] = D[f"avg_{part}"] - base[f"avg_{part}"].reindex(pd.MultiIndex.from_frame(D[["tp", "sl"]])).to_numpy()
    return D


if __name__ == "__main__":
    A = np.load("/tmp/claude-1000/s/672103586184/scratchpad/short_grid.npy") if "reuse" in sys.argv else main(sys.argv[1])
    D = table(A); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
    c = ["entry", "tp", "sl", "n_train", "won_train", "avg_train", "t_train", "edge_train", "n_test", "won_test", "avg_test", "t_test", "edge_test"]
    Q = D[(D.n_train >= 300) & (D.n_test >= 300)]
    L = [f"Short only. {len(Q)} entry x take-profit x stop combinations with 300+ trades per half. Out after 7 days at most. 0.15% + real funding. Train to Jun 2025, test from Jul 2025.",
         "avg = % per trade; edge = avg minus shorting at random times with the same take-profit and stop (removes the market's drift).",
         f"profitable in train (t >= 2.5): {((Q.avg_train > 0) & (Q.t_train >= 2.5)).sum()}, in test: {((Q.avg_test > 0) & (Q.t_test >= 2.5)).sum()}, in both: {((Q.avg_train > 0) & (Q.t_train >= 2.5) & (Q.avg_test > 0) & (Q.t_test >= 2.5)).sum()}  (luck: about {len(Q) * .006:.0f} per half)",
         f"edge over random shorts > 0 in BOTH halves: {((Q.edge_train > 0) & (Q.edge_test > 0)).sum()} of {len(Q[Q.entry != RULES[0]])}"]
    L += ["\nRANDOM SHORTS, every take-profit / stop (what TP and SL alone do):", Q[Q.entry == RULES[0]].sort_values("avg_train", ascending=False)[c[1:]].round(2).to_string(index=False)]
    L += ["\nTOP 25 BY TRAIN AVERAGE, and their test:", Q.sort_values("avg_train", ascending=False)[c].head(25).round(2).to_string(index=False)]
    B = Q[(Q.entry != RULES[0])].assign(worse=lambda d: d[["edge_train", "edge_test"]].min(axis=1))
    L += ["\nTOP 25 BY EDGE OVER RANDOM SHORTS IN THE WORSE HALF (consistent across both):", B.sort_values("worse", ascending=False)[c].head(25).round(2).to_string(index=False)]
    E = Q[Q.entry != RULES[0]].groupby("entry")[["edge_train", "edge_test"]].mean().sort_values("edge_test", ascending=False)
    L += ["\nEACH ENTRY, edge averaged over all 72 take-profit/stop pairs:", E.round(2).to_string()]
    Path(__file__).with_name("short_grid.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
