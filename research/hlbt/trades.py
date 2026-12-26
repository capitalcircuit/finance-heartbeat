"""Rebuilds every trade (flat to flat) of the sampled accounts and describes it. Rules: RULES_TRADERS.md.
    PYTHONPATH=~/research-data/pylib python3 -W ignore research/hlbt/trades.py [folder] [out]      -> ~/research-data/hl_trades.pkl (one row per trade), about a minute
Entry facts use only candles that had closed before the first fill."""
import glob, json, multiprocessing, os, sys
import numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from engine import hourly, load, H, D
HB = hourly(); P = {}
for c, (b0, z) in HB.items():
    d = pd.DataFrame(z, columns=list("ohlcv"), index=range(b0, b0 + len(z))); cl = d.c.ffill(); a = pd.DataFrame(index=d.index)
    for k in (1, 4, 24, 72, 168): a[f"r{k}"] = cl / cl.shift(k) - 1
    a["avg7"] = cl / cl.rolling(168, min_periods=100).mean() - 1; a["hi30"] = cl / d.h.rolling(720, min_periods=168).max() - 1; a["lo30"] = cl / d.l.rolling(720, min_periods=168).min() - 1
    a["vol"] = (cl / cl.shift(1) - 1).rolling(72, min_periods=48).std() * 24 ** .5; a["volx"] = d.v.rolling(4).mean() / d.v.rolling(168, min_periods=100).mean(); P[c] = (b0, a.to_numpy(np.float32), d.h.to_numpy(), d.l.to_numpy(), cl.to_numpy())
COL = ["r1", "r4", "r24", "r72", "r168", "avg7", "hi30", "lo30", "vol", "volx"]; bb, ba = P["BTC"][0], P["BTC"][1]
def account(f):
    j = json.loads(Path(f).read_text()); out = []; by = {}; A = Path(f).stem
    if j.get("state") == "fast" or not j.get("f"): return out, (A, j.get("w", 1), j.get("s"), j.get("state"), 0, 0, 0, 0)
    for x in j["f"]: by.setdefault(x[0], []).append(x)
    n = len(j["f"]); mk = np.array([[abs(x[3]) * x[4], 1 - x[8] if len(x) > 8 else np.nan] for x in j["f"]])
    for c, z in by.items():
        if c not in P: continue
        z.sort(key=lambda x: x[1]); T = None; b0, a, hi, lo, cl = P[c]
        for _, t, sp, q, px, pnl, fee, *rest in z:
            tol = max(abs(sp), abs(sp + q)) * 1e-4 + 1e-9; end = sp + q; mk_ = 1 - rest[1] if len(rest) > 1 else np.nan
            if T and abs(T["p"] - sp) > max(tol, abs(q) * .02): T = None                                  # a gap (TWAP or missing fills): drop the trade
            if T is None or T["s"] * (1 if end > tol else -1 if end < -tol else 0) < 0:
                if T:                                                                                  # flipped through zero: this fill closes the old one
                    T["xq"] += abs(sp); T["xv"] += abs(sp) * px; T["pnl"] += pnl; T["fee"] += fee * abs(sp) / abs(q); T["end"] = t; out.append(fin(T, c, A)); T = None; pnl = 0; fee = fee * abs(end) / abs(q)
                    if abs(end) <= tol: continue
                elif abs(sp) > tol: continue                                                           # already in a position when we first see it
                T = {"s": 1 if end > 0 else -1, "t0": t, "eq": abs(end), "ev": abs(end) * px, "px0": px, "p": end, "xq": 0., "xv": 0., "pnl": 0., "fee": fee, "n": 1, "up": 0., "down": 0., "x1": None, "mk": mk_ * abs(end) * px, "tv": abs(end) * px, "mx": abs(end), "liq": 0, "w": j.get("w", 1)}; continue
            v = abs(q) * px; T["tv"] += v; T["mk"] += mk_ * v; T["fee"] += fee; T["n"] += 1; T["liq"] |= rest[0] if rest else 0
            if q * T["s"] > 0:
                T["down" if T["s"] * (px - T["ev"] / T["eq"]) < 0 else "up"] += v; T["eq"] += abs(q); T["ev"] += v
            else:
                if T["x1"] is None: T["x1"] = (t, T["s"] * (px / (T["ev"] / T["eq"]) - 1))
                T["xq"] += abs(q); T["xv"] += v; T["pnl"] += pnl
            T["p"] = end; T["mx"] = max(T["mx"], abs(end))
            if abs(end) <= tol: T["end"] = t; out.append(fin(T, c, A)); T = None
    v = mk[:, 0].sum(); return [o for o in out if o], (A, j.get("w", 1), j.get("s"), j.get("state"), n, v, float(np.nansum(mk[:, 0] * mk[:, 1]) / v), float(sum(x[5] - x[6] for x in j["f"])))
def fin(T, c, A):
    b0, a, hi, lo, cl = P[c]; k = T["t0"] // H - b0; e = T["ev"] / T["eq"]; x = T["xv"] / max(T["xq"], 1e-12); k1 = T["end"] // H - b0
    if not 0 < k < len(a) or T["ev"] < 500: return None
    h, l = np.nanmax(hi[k:k1 + 1]) if k1 >= k and np.isfinite(hi[k:k1 + 1]).any() else np.nan, np.nanmin(lo[k:k1 + 1]) if k1 >= k and np.isfinite(lo[k:k1 + 1]).any() else np.nan; s = T["s"]; kb = T["t0"] // H - bb - 1; q = lambda n: s * (cl[min(k + n, len(cl) - 1)] / T["px0"] - 1) if k + n < len(cl) else np.nan
    return (A, T["w"], c, s, T["t0"], (T["end"] - T["t0"]) / H, T["ev"], T["pnl"] - T["fee"], (T["pnl"] - T["fee"]) / T["ev"], T["n"], T["mk"] / T["tv"], T["down"] / T["ev"], T["up"] / T["ev"], T["x1"][1] if T["x1"] else np.nan, (T["x1"][0] - T["t0"]) / H if T["x1"] else np.nan,
            min(s * (l / e - 1), s * (h / e - 1)), max(s * (l / e - 1), s * (h / e - 1)), T["liq"], q(1), q(4), q(24), q(72), q(168), ba[kb, 2] if 0 <= kb < len(ba) else np.nan, ba[kb, 5] if 0 <= kb < len(ba) else np.nan, *a[k - 1])
NAMES = ["acc", "w", "coin", "side", "t0", "hours", "usd", "net", "ret", "fills", "maker", "down", "up", "exit1", "exit1_h", "mae", "mfe", "liq", "f1", "f4", "f24", "f72", "f168", "btc24", "btcavg7", *COL]
if __name__ == "__main__":
    I = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / "research-data/hl_whale_shorts"; O = Path(sys.argv[2]).expanduser() if len(sys.argv) > 2 else Path.home() / "research-data/hl_trades.pkl"
    with multiprocessing.get_context("fork").Pool(14) as p: R = p.map(account, sorted(map(str, I.glob("0x*.json"))), 4)
    T = pd.DataFrame([t for r, _ in R for t in r], columns=NAMES); A = pd.DataFrame([a for _, a in R], columns=["acc", "w", "s", "state", "fills", "usd", "maker", "net"]); T.to_pickle(O); A.to_pickle(str(O).replace(".pkl", "_acc.pkl"))
    print(f"accounts {len(A)}: {A.state.value_counts().to_dict()}, trades {len(T)}, accounts with trades {T.acc.nunique()}, median hold {T.hours.median():.1f} h, win {(T.net > 0).mean():.0%}"); print(T.describe().T[["50%", "mean"]].round(4).to_string())
