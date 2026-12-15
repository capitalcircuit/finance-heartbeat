"""Search for a profitable crypto screen built from candles and % moves. Hourly candles of Binance USDT perpetuals (delisted kept), Dec 2023 - Nov 2026, real funding.
Rules = one move condition x one filter x side (long/short) x hold (1, 4, 24 h). Entry at the next hour's open, exit at the open H hours later.
Cost 0.15% per round trip (fees + slippage) plus the real funding. $2M+ traded in the 24 h before. One trade per coin per rule at a time (a signal within H hours of the last is skipped).
Picked on TRAIN (Dec 2023 - Jun 2025), judged on TEST (Jul 2025 - Nov 2026). t = weekly averages (trades in one week move together).
    python research/screen_search.py <folder of <COIN>.npz with k = [open ms, o, h, l, c, quote volume], f = [time ms, funding rate]>  -> research/screen_search.txt"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

HR = 3_600_000; COST = .0015; VOL = 2e6; SPLIT = pd.Timestamp("2025-07-01").value // 10 ** 6
HOLD = (1, 4, 24)


def load(folder):
    F = [f for f in sorted(Path(folder).glob("*.npz")) if f.stem not in ("BTCDOMUSDT", "USDCUSDT")]
    ks = {}; t0, t1 = 9e18, 0
    for f in F:
        z = np.load(f); k = z["k"]
        if len(k) < 500: continue
        k = k[np.argsort(k[:, 0])]; k = k[np.r_[True, np.diff(k[:, 0]) > 0]]; ks[f.stem] = (k, z["f"]); t0 = min(t0, k[0, 0]); t1 = max(t1, k[-1, 0])
    T = np.arange(t0, t1 + HR, HR); n = len(T); names = list(ks)
    O, H, L, C, V = (np.full((len(names), n), np.nan, np.float32) for _ in range(5)); FU = np.zeros((len(names), n + 1), np.float64)
    for j, s in enumerate(names):
        k, fu = ks[s]; ix = ((k[:, 0] - t0) // HR).astype(int)
        for A, c in ((O, 1), (H, 2), (L, 3), (C, 4), (V, 5)): A[j, ix] = k[:, c]
        if len(fu):
            fi = np.clip(((fu[:, 0] - t0) // HR).astype(int), 0, n - 1); np.add.at(FU[j], fi + 1, fu[:, 1])
    FU = np.cumsum(FU, axis=1)   # FU[:, i] = funding paid before hour i
    return names, T, O, H, L, C, V, FU


def shift(A, k):   # value k hours earlier
    B = np.full_like(A, np.nan); B[:, k:] = A[:, :-k]; return B


def rsum(A, w):   # sum of the last w hours including this one
    c = np.cumsum(np.nan_to_num(A, nan=0.0), axis=1, dtype=np.float64); out = c.copy(); out[:, w:] = c[:, w:] - c[:, :-w]; out[:, :w - 1] = np.nan; return out


def main(folder):
    names, T, O, H, L, C, V, FU = load(folder); m, n = O.shape; print(m, "coins", n, "hours")
    G = C > O; Rd = C < O; z = np.arange(n)
    g = z - np.maximum.accumulate(np.where(~G, z, -1), axis=1); r = z - np.maximum.accumulate(np.where(~Rd, z, -1), axis=1)
    r1 = C / O - 1; r4 = C / shift(C, 4) - 1; r24 = C / shift(C, 24) - 1
    v24 = rsum(V, 24); vr = V / (shift(v24, 1) / 24)
    cnt = rsum(np.isfinite(C).astype(np.float32), 168); ma = rsum(C, 168) / cnt; ma[cnt < 160] = np.nan
    hi = pd.DataFrame(H.T).rolling(168, min_periods=160).max().to_numpy().T; lo = pd.DataFrame(L.T).rolling(168, min_periods=160).min().to_numpy().T
    f8 = FU[:, 1:] - np.concatenate([np.full((m, 8), np.nan), FU[:, 1:-8]], axis=1)   # funding of the last 8 hours
    b = names.index("BTCUSDT"); btc = np.broadcast_to(r24[b], (m, n))
    ok = (v24 >= VOL) & np.isfinite(C)
    with np.errstate(invalid="ignore"):
        COND = {}
        for q in (3, 4, 5, 6, 8): COND[f"green x{q}"] = g == q; COND[f"red x{q}"] = r == q
        for x in (.02, .03, .05, .10): COND[f"1h +{x:.0%}"] = r1 >= x; COND[f"1h -{x:.0%}"] = r1 <= -x
        for x in (.03, .05, .10, .20): COND[f"4h +{x:.0%}"] = r4 >= x; COND[f"4h -{x:.0%}"] = r4 <= -x
        for x in (.05, .10, .20, .30): COND[f"24h +{x:.0%}"] = r24 >= x; COND[f"24h -{x:.0%}"] = r24 <= -x
        FILT = {"-": np.ones((m, n), bool), "volume 3x": vr >= 3, "above 7d avg": C > ma, "below 7d avg": C < ma, "BTC 24h up": btc > 0, "BTC 24h down": btc < 0,
                "at 7d high": H >= hi, "at 7d low": L <= lo, "funding high": f8 > .0003, "funding negative": f8 < 0}
    wk = (T // (168 * HR)); test = T >= SPLIT
    FWD = {}
    for Hh in HOLD:
        e = np.arange(n) + 1; x = np.minimum(e + Hh, n - 1); ent = np.full((m, n), np.nan); ex = np.full((m, n), np.nan)
        ent[:, :-1] = O[:, 1:]; ex[:, : n - 1 - Hh] = O[:, 1 + Hh:]
        fund = np.full((m, n), np.nan); fund[:, : n - 1 - Hh] = FU[:, 1 + Hh: n] - FU[:, 1: n - Hh]
        FWD[Hh] = (ex / ent - 1, fund)
    rows = []
    for cn, cm in COND.items():
        for fn, fm in FILT.items():
            S0 = cm & fm & ok
            if S0.sum() < 100: continue
            for Hh in HOLD:
                cs = np.cumsum(S0, axis=1); prev = cs - np.concatenate([np.zeros((m, Hh + 1), cs.dtype), cs[:, :-Hh - 1]], axis=1) - S0   # signals in the H hours before
                S = S0 & (prev == 0)
                ret, fund = FWD[Hh]; jj, ii = np.nonzero(S & np.isfinite(ret)); R = ret[jj, ii]; Fd = fund[jj, ii]
                for side in (1, -1):
                    net = side * R - side * Fd - COST; net = np.maximum(net, -1.0)
                    d = pd.DataFrame({"net": net, "w": wk[ii], "te": test[ii]})
                    rec = {"cond": cn, "filt": fn, "H": Hh, "side": "long" if side > 0 else "short"}
                    for nm, part in (("tr", d[~d.te]), ("ts", d[d.te])):
                        w = part.groupby("w").net.mean(); rec[nm + "_n"] = len(part); rec[nm + "_avg"] = part.net.mean() * 100 if len(part) else np.nan
                        rec[nm + "_t"] = w.mean() / w.std() * len(w) ** .5 if len(w) > 5 else np.nan; rec[nm + "_win"] = (part.net > 0).mean() * 100 if len(part) else np.nan
                    rows.append(rec)
        print(cn, len(rows), flush=True)
    R = pd.DataFrame(rows); R.to_pickle("/tmp/claude-1000/s/672103586184/scratchpad/screen_search.pkl"); return R


def report(R):
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    L = [f"{len(R)} rules (move x filter x side x hold). Cost 0.15% per trade + real funding. Train Dec 2023-Jun 2025, test Jul 2025-Nov 2026."]
    good = R[(R.tr_n >= 200) & (R.ts_n >= 100)]
    L.append(f"rules with 200+ train trades and 100+ test trades: {len(good)}")
    w = good[(good.tr_avg > 0) & (good.tr_t >= 2.5)]
    L.append(f"profitable in TRAIN (avg > 0, t >= 2.5): {len(w)}; of those still profitable in TEST: {(w.ts_avg > 0).sum()}; with test t >= 2: {((w.ts_avg > 0) & (w.ts_t >= 2)).sum()}")
    L.append(f"profitable in TEST alone (t >= 2.5): {((good.ts_avg > 0) & (good.ts_t >= 2.5)).sum()}  (pure luck would give about {len(good) * .006:.0f})")
    cols = ["cond", "filt", "side", "H", "tr_n", "tr_avg", "tr_t", "tr_win", "ts_n", "ts_avg", "ts_t", "ts_win"]
    L.append("\nTop 30 in TRAIN by t, and what they did in TEST:"); L.append(w.sort_values("tr_t", ascending=False)[cols].head(30).round(2).to_string(index=False))
    both = good[(good.tr_avg > 0) & (good.ts_avg > 0) & (good.tr_t >= 2) & (good.ts_t >= 2)]
    L.append(f"\nProfitable in BOTH halves with t >= 2 in each: {len(both)}"); L.append(both.sort_values("ts_t", ascending=False)[cols].head(40).round(2).to_string(index=False))
    return L


if __name__ == "__main__":
    R = main(sys.argv[1]); L = report(R)
    Path(__file__).with_name("screen_search.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
