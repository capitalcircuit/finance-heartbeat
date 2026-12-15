"""Best entry x take-profit x stop-loss for crypto perps, on 1-minute candles (the order of target and stop is exact to the minute).
Data: 156 random Binance USDT perpetuals (delisted kept), Dec 2024 - Nov 2026, folder of <COIN>-<YYYY-MM>.npy (open time, o, h, l, c, quote volume).
Entries (on 5-minute / 15-minute / 1-hour clock candles, $2M+ traded in the 24 h before, one per coin per rule every 6 hours):
  random moments; 3-6 green or red candles in a row; up or down 2/5% in 1 h, 5/10% in 4 h, 10/20% in 24 h (first time).
Trade: enter at the next minute's open; out at +TP, -SL (if both in the same minute: the stop), or after 24 h. Long and short.
Cost 0.15% per trade (fees + slippage). Funding is NOT included (no funding history at minute level; it is small over 24 h except on extreme coins).
Picked on TRAIN (Dec 2024 - Nov 2025), judged on TEST (Dec 2025 - Nov 2026). t = weekly averages.
    python research/tp_sl_search.py <minute folder>  -> research/tp_sl_search.txt"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd

M = 60_000; W = 1440; COOL = 360; VOL = 2e6; COST = .0015
LV = np.array([.01, .02, .03, .05, .08, .10, .15, .20, .30, .50])   # take-profit and stop levels
TP = [0, 1, 2, 3, 4, 5, 6, 7]; SL = list(range(10))                 # indexes into LV
SPLIT = pd.Timestamp("2025-12-01").value // 10 ** 6


def grid(k):
    k = k[np.argsort(k[:, 0])]; k = k[np.r_[True, np.diff(k[:, 0]) > 0]]
    g = np.arange(k[0, 0], k[-1, 0] + M, M); A = np.full((len(g), 5), np.nan); A[np.searchsorted(g, k[:, 0])] = k[:, 1:6]; return g, A.T


def cool(E, gap):
    out, last = [], -10 ** 9
    for e in E:
        if e - last >= gap: out.append(e); last = e
    return np.array(out, int)


def entries(o, c, n):
    R = {"random": np.arange(1440, n - W - 1, COOL)}
    for tf in (5, 15, 60):
        s0 = 0; m = n // tf; ii = np.arange(m) * tf; O = o[ii]; C = c[ii + tf - 1]; z = np.arange(m)
        G = C > O; Rd = C < O
        g = z - np.maximum.accumulate(np.where(~G, z, -1)); r = z - np.maximum.accumulate(np.where(~Rd, z, -1))
        for q in (3, 4, 5, 6):
            R[f"{tf}m green x{q}"] = ii[np.flatnonzero(g == q)] + tf; R[f"{tf}m red x{q}"] = ii[np.flatnonzero(r == q)] + tf
        if tf == 5:
            for k, lab, levels in ((12, "1h", (.02, .05)), (48, "4h", (.05, .10)), (288, "24h", (.10, .20))):
                x = np.full(m, np.nan); x[k - 1:] = C[k - 1:] / O[:m - k + 1] - 1
                for lv in levels:
                    for sg, nm in ((1, "up"), (-1, "down")):
                        hit = np.flatnonzero(np.nan_to_num(sg * x) >= lv); E = []; last = -10 ** 9
                        for e in hit:
                            if e - last > k: E.append(e)
                            last = e
                        R[f"{nm} {lv:.0%} in {lab}"] = ii[np.array(E, int)] + tf if E else np.array([], int)
    return R


def first(cm):
    """minute at which each row's running maximum first reaches each level (W = never): one sorted search over all rows."""
    k = len(cm); off = np.arange(k)[:, None] * 20.0; flat = (np.clip(cm, -1, 9) + off).ravel()
    pos = np.searchsorted(flat, (LV[None, :] + off).ravel(), side="left").reshape(k, len(LV)) - np.arange(k)[:, None] * W
    return np.minimum(pos, W).astype(np.int16)


def coin(a):
    folder, cn = a; F = sorted(Path(folder).glob(f"{cn}-20*.npy"))
    if not F: return None
    g, (o, h, l, c, v) = grid(np.vstack([np.load(f) for f in F])); n = len(g)
    cv = np.concatenate([[0], np.cumsum(np.nan_to_num(v))]); v24 = np.full(n, np.nan); v24[1440:] = cv[1440:n] - cv[:n - 1440]
    hw = np.lib.stride_tricks.sliding_window_view(np.nan_to_num(h, nan=-np.inf), W); lw = np.lib.stride_tricks.sliding_window_view(np.nan_to_num(l, nan=np.inf), W)
    out = []
    for rid, (name, E) in enumerate(entries(o, c, n).items()):
        E = E[(E >= 1440) & (E < n - W - 1)]
        if not len(E): continue
        E = E[(v24[E] >= VOL) & np.isfinite(o[E]) & np.isfinite(o[E + W])]
        E = cool(E, COOL)
        if not len(E): continue
        p = o[E][:, None]
        up = np.maximum.accumulate(hw[E] / p - 1, axis=1); dn = np.maximum.accumulate(1 - lw[E] / p, axis=1)
        tU, tD = first(up), first(dn)
        out.append(pd.DataFrame({"rule": name, "coin": cn, "t": g[E], "fin": (o[E + W] / o[E] - 1).astype(np.float32),
                                 **{f"u{j}": tU[:, j] for j in range(len(LV))}, **{f"d{j}": tD[:, j] for j in range(len(LV))}}))
    return pd.concat(out) if out else None


def evaluate(X):
    wk = (X.t.to_numpy() // (7 * 86400 * 1000)); te = X.t.to_numpy() >= SPLIT; fin = X.fin.to_numpy()
    U = X[[f"u{j}" for j in range(len(LV))]].to_numpy(); Dn = X[[f"d{j}" for j in range(len(LV))]].to_numpy(); rules = X.rule.to_numpy()
    rows = []
    for side in ("long", "short"):
        F, A = (U, Dn) if side == "long" else (Dn, U)   # favorable, adverse
        for a in TP:
            for b in SL:
                win = F[:, a] < A[:, b]; loss = (A[:, b] <= F[:, a]) & (A[:, b] < W)
                net = np.where(win, LV[a], np.where(loss, -LV[b], fin if side == "long" else -fin)) - COST
                d = pd.DataFrame({"rule": rules, "net": net, "w": wk, "te": te, "win": win})
                for (rule, tt), g in d.groupby(["rule", "te"]):
                    wm = g.groupby("w").net.mean()
                    rows.append({"rule": rule, "side": side, "tp": LV[a], "sl": LV[b], "part": "test" if tt else "train", "n": len(g), "avg": g.net.mean() * 100,
                                 "win": g.win.mean() * 100, "t": wm.mean() / wm.std() * len(wm) ** .5 if len(wm) > 5 else np.nan})
    R = pd.DataFrame(rows)
    return R.pivot_table(index=["rule", "side", "tp", "sl"], columns="part", values=["n", "avg", "win", "t"]).reset_index()


def report(P):
    P.columns = ["_".join(c).strip("_") for c in P.columns]
    base = P[P.rule == "random"].set_index(["side", "tp", "sl"])
    P["vs_rand_tr"] = P.avg_train - base.avg_train.reindex(pd.MultiIndex.from_frame(P[["side", "tp", "sl"]])).to_numpy()
    P["vs_rand_ts"] = P.avg_test - base.avg_test.reindex(pd.MultiIndex.from_frame(P[["side", "tp", "sl"]])).to_numpy()
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
    cols = ["rule", "side", "tp", "sl", "n_train", "win_train", "avg_train", "t_train", "n_test", "win_test", "avg_test", "t_test", "vs_rand_tr", "vs_rand_ts"]
    Q = P[(P.n_train >= 300) & (P.n_test >= 300)].copy(); Q[["tp", "sl"]] = Q[["tp", "sl"]] * 100
    L = [f"{len(Q)} combinations (entry x side x take-profit x stop) with 300+ trades in each half. Cost 0.15% per trade, no funding. Train Dec 2024-Nov 2025, test Dec 2025-Nov 2026."]
    L.append(f"profitable in TRAIN with t >= 2.5: {((Q.avg_train > 0) & (Q.t_train >= 2.5)).sum()};  in TEST with t >= 2.5: {((Q.avg_test > 0) & (Q.t_test >= 2.5)).sum()};  in BOTH: {((Q.avg_train > 0) & (Q.t_train >= 2.5) & (Q.avg_test > 0) & (Q.t_test >= 2.5)).sum()}  (luck alone: about {len(Q) * .006:.0f} per half)")
    L.append("\nRANDOM entry, every take-profit/stop pair (the baseline: what TP/SL alone does):")
    L.append(Q[Q.rule == "random"].sort_values("avg_train", ascending=False)[cols[1:12]].round(2).to_string(index=False))
    L.append("\nTop 30 by TRAIN average (t >= 2), and their TEST result:")
    L.append(Q[(Q.t_train >= 2)].sort_values("avg_train", ascending=False)[cols].head(30).round(2).to_string(index=False))
    L.append("\nTop 30 by TRAIN edge over a random entry with the same TP/SL, and their TEST edge:")
    L.append(Q[Q.rule != "random"].sort_values("vs_rand_tr", ascending=False)[cols].head(30).round(2).to_string(index=False))
    L.append("\nProfitable in BOTH halves (avg > 0, t >= 2 each), sorted by the worse half:")
    B = Q[(Q.avg_train > 0) & (Q.avg_test > 0) & (Q.t_train >= 2) & (Q.t_test >= 2)].copy(); B["worse"] = B[["avg_train", "avg_test"]].min(axis=1)
    L.append(B.sort_values("worse", ascending=False)[cols].head(40).round(2).to_string(index=False))
    return L


if __name__ == "__main__":
    folder = sys.argv[1]; coins = sorted({p.name.split("-20")[0] for p in Path(folder).glob("*.npy")})
    with ProcessPoolExecutor(8) as ex: X = pd.concat([x for x in ex.map(coin, [(folder, c) for c in coins]) if x is not None], ignore_index=True)
    print(len(X), "trades", X.rule.nunique(), "entries", flush=True)
    X.to_pickle("/tmp/claude-1000/s/672103586184/scratchpad/tpsl_events.pkl")
    P = evaluate(X); L = report(P)
    Path(__file__).with_name("tp_sl_search.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
