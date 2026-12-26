"""Backtest engine for research/hlbt: data checks, a daily rebalancing simulator, an hourly event simulator, and the statistics. Rules: RULES.md.
A decision made at the close of candle i trades at the OPEN of candle i+1 (plus any extra delay). Money is tracked in fractions of the starting capital."""
import json, math
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parent.parent; DD, HD = R / "hl_data", R / "hl_data_1h"; D, H = 86400000, 3600000
TAKER, STRESS, MAKER = .00095, .0020, .00015; BASEF = .0000125                # cost per side; funding used when an hour is missing (Hyperliquid's resting rate)
START, END = pd.Timestamp("2023-06-01"), pd.Timestamp("2026-12-26")
PER = {"train": ("2023-06-01", "2024-12-31"), "validation": ("2025-01-01", "2025-12-31"), "test": ("2026-01-01", "2026-12-25")}
PERH = {"train": ("2026-05-24", "2026-08-31"), "test": ("2026-09-01", "2026-12-25")}

def load():
    names = [u["name"] for u in json.loads((DD / "_meta.json").read_text())]; F = {k: {} for k in "ohlcv"}; FU, MISS, chk = {}, {}, []
    for c in names:
        f = DD / f"{c}.daily.json"
        d = [r for r in json.loads(f.read_text()) if r[0] >= 1682899200000] if f.exists() else []
        if len(d) < 2: chk.append((c, "no candles")); continue
        t = [r[0] for r in d]
        if len(set(t)) < len(t) or t != sorted(t): chk.append((c, "duplicate or unsorted times"))
        g = sum((b - a) // D - 1 for a, b in zip(t, t[1:]));
        if g: chk.append((c, f"{g} missing days"))
        bad = sum(not (r[3] <= min(r[1], r[4]) and r[2] >= max(r[1], r[4]) and r[3] > 0) for r in d)
        if bad: chk.append((c, f"{bad} impossible candles"))
        ix = pd.to_datetime(t, unit="ms")
        for j, k in enumerate("ohlcv", 1): F[k][c] = pd.Series([r[j] for r in d], index=ix)
        p = DD / f"{c}.fund.json"
        if p.exists():
            m = json.loads(p.read_text()); s = pd.Series({int(k): v for k, v in m.items()}, dtype=float).sort_index()
            s.index = pd.to_datetime(s.index * H, unit="ms"); FU[c] = s
    X = {k: pd.DataFrame(v).sort_index() for k, v in F.items()}; ix = pd.date_range(X["c"].index[0], X["c"].index[-1]); X = {k: v.reindex(ix) for k, v in X.items()}
    n = pd.DataFrame({c: s.resample("1D").count() for c, s in FU.items()}).reindex(index=ix, columns=X["c"].columns).fillna(0)
    X["f"] = pd.DataFrame({c: s.resample("1D").sum() for c, s in FU.items()}).reindex(index=ix, columns=X["c"].columns).fillna(0) + (24 - n.clip(upper=24)) * BASEF
    X["fn"] = n; v = X["v"].rolling(30, min_periods=30).mean(); X["u"] = (v >= 5e6) & (X["c"].notna().cumsum() >= 60) & X["c"].notna(); X["v30"] = v; X["check"] = chk; X["FU"] = FU
    return X

def daily(X, W, cost=TAKER, delay=0, funding=True, cap=None, start=START):
    """W = {decision day: Series of target weights}; decided at that day's close, traded at the open `delay`+1 days later. Returns a result dict."""
    O, C, Fd, N = X["o"].to_numpy(), X["c"].to_numpy(), X["f"].to_numpy(), X["fn"].to_numpy(); ix, cols = X["o"].index, X["o"].columns; pos = np.zeros(len(cols)); nav = 1.; rows = []; T = []; op = {}
    plan = {ix.get_loc(d) + 1 + delay: w.reindex(cols).fillna(0).to_numpy() for d, w in W.items() if ix.get_loc(d) + 1 + delay < len(ix)}; miss = held = 0; P = np.zeros((len(cols), 3))
    for i in range(max(ix.get_loc(start), min(plan) if plan else 0), len(ix)):
        n0 = nav; tr = 0.; fee = 0.
        if i in plan:
            w = np.where(np.isfinite(O[i]), plan[i], 0.); new = w * nav; x = np.abs(new - pos); fee = x * cost; tr = x.sum() / nav; ref = pos; pos = new
            for j in np.nonzero(x > 0)[0]:
                k = op.get(j)
                if k and (new[j] * k[0] <= 0): k[1] -= abs(ref[j]) * cost; T.append((cols[j], k[0], k[2], i, k[1] / k[3])); op.pop(j); k = None
                if new[j] and not k: op[j] = [np.sign(new[j]), 0., i, abs(new[j])]; op[j][1] -= abs(new[j]) * cost
                elif k and new[j]: k[1] -= x[j] * cost; k[3] = max(k[3], abs(new[j]))
        end = O[i + 1] if i + 1 < len(ix) else C[i]; gone = ~np.isfinite(end) & np.isfinite(C[i]); end = np.where(gone, C[i], end)
        r = np.where((pos != 0) & np.isfinite(end) & np.isfinite(O[i]), end / O[i] - 1, 0.)
        if cap: r = np.clip(r, -cap, cap)
        fu = -pos * (Fd[i] if funding else 0.); pr = pos * r; h = pos != 0; held += h.sum() * 24; miss += (24 - N[i][h]).clip(0).sum(); fe = fee.sum() if tr else 0.
        for j in np.nonzero(h)[0]: op[j][1] += pr[j] + fu[j]
        P[:, 0] += np.where(pos > 0, pr + fu, 0); P[:, 1] += np.where(pos < 0, pr + fu, 0); P[:, 2] -= fee if tr else 0
        q = h & gone; ex = np.abs(pos[q] * (1 + r[q])).sum() * cost; pos = pos * (1 + r)
        for j in np.nonzero(q)[0]: k = op.pop(j); T.append((cols[j], k[0], k[2], i + 1, k[1] / k[3])); pos[j] = 0
        nav += pr.sum() + fu.sum() - fe - ex; rows.append((ix[i], nav / n0 - 1, pr.sum() / n0, fu.sum() / n0, -(fe + ex) / n0, tr, np.abs(pos).sum() / max(nav, 1e-9)))
        if nav <= .02: break
    S = pd.DataFrame(rows, columns=["d", "net", "price", "fund", "cost", "turn", "gross"]).set_index("d")
    return {"s": S, "t": pd.DataFrame(T, columns=["coin", "side", "a", "b", "net"]), "coin": pd.DataFrame(P, index=cols, columns=["long", "short", "cost"]), "miss": miss / max(held, 1), "day": 1., "ix": ix}

def hourly():
    B = {}
    for f in HD.glob("*.json"):
        d = json.loads(f.read_text())
        if len(d) < 200: continue
        a = np.array(d, float); i = (a[:, 0] / H).astype(int); n = i[-1] - i[0] + 1; z = np.full((n, 5), np.nan); z[i - i[0]] = a[:, 1:6]; B[f.stem] = (i[0], z)
    return B

def events(B, FU, sig, tp=None, sl=None, hold=168, cost=TAKER, slots=20, delay=0, t0=None, t1=None):
    """sig = [(hour index of the completed candle, coin, side)]; enters at the open 1+delay hours later; one position per coin, `slots` at once, each 1/slots of current equity.
    Stop is assumed to fill first when target and stop fall in the same hour, and at the open if the hour opens past it. Marked every hour."""
    fu = {}; by = {}
    for t, c, s in sig: by.setdefault(t + 1 + delay, []).append((c, s))
    t0, t1 = t0 or min(by), t1 or max(b0 + len(z) for b0, z in B.values()); nav = 1.; op = {}; rows = []; T = []; skip = 0; done = 0.
    for t in range(t0, t1):
        pr = fp = fe = 0.; n0 = nav
        for c, s in by.get(t, []):
            b0, z = B[c]; k = t - b0
            if c in op or not 0 <= k < len(z) or not np.isfinite(z[k, 0]): continue
            if len(op) >= slots: skip += 1; continue
            q = nav / slots; op[c] = [s, z[k, 0], q, t, z[k, 0], -q * cost]; fe -= q * cost
        for c in list(op):
            s, e, q, ta, last, acc = op[c]; b0, z = B[c]; k = t - b0; out = None
            if k >= len(z): out = last
            elif np.isfinite(z[k, 0]):
                o, h, l, cl = z[k, :4]; up, dn = (h, l) if s > 0 else (l, h)       # up = best price for us, dn = worst
                if sl and s * (dn / e - 1) <= -sl: x = e * (1 - s * sl); out = o if s * (o - x) < 0 else x
                elif tp and s * (up / e - 1) >= tp: out = e * (1 + s * tp)
                elif t - ta + 1 >= hold: out = cl
                m = out if out is not None else cl; pr += s * q * (m - last) / e; acc += s * q * (m - last) / e; op[c][4] = m
                if c not in fu: fu[c] = {int(i.value // 10**6 // H): v for i, v in FU[c].items()} if c in FU else {}
                g = -s * q * fu[c].get(t, BASEF); fp += g; acc += g; op[c][5] = acc
            if out is not None: x = q * cost * out / e; fe -= x; T.append((c, s, ta, t + 1, (acc - x) / q)); op.pop(c)
        nav += pr + fp + fe; rows.append((pd.Timestamp(t * H, unit="ms"), nav / n0 - 1, pr / n0, fp / n0, fe / n0, 0., len(op) / slots))
    S = pd.DataFrame(rows, columns=["d", "net", "price", "fund", "cost", "turn", "gross"]).set_index("d")
    S = S.resample("1D").agg({"net": lambda x: (1 + x).prod() - 1, "price": "sum", "fund": "sum", "cost": "sum", "turn": "sum", "gross": "mean"}); S["turn"] = -S["cost"] / cost
    return {"s": S, "t": pd.DataFrame(T, columns=["coin", "side", "a", "b", "net"]), "skip": skip, "day": 24.}

def stats(R_, a=None, b=None):
    s = R_["s"].loc[a:b] if a else R_["s"]; r = s["net"]
    if len(r) < 20: return None
    e = (1 + r).cumprod(); y = len(r) / 365; dn = np.sqrt((np.minimum(r, 0) ** 2).mean()); t = R_["t"]
    if a and len(t): base = R_["s"].index[0]; lo, hi = pd.Timestamp(a), pd.Timestamp(b) + pd.Timedelta(days=1); ex = pd.to_datetime(t["b"] * H, unit="ms") if R_["day"] == 24 else pd.Series(R_["ix"][np.minimum(t["b"], len(R_["ix"]) - 1)], index=t.index); t = t[(ex >= lo) & (ex < hi)]
    w, l = t["net"][t["net"] > 0], t["net"][t["net"] <= 0]
    return {"ret": e.iloc[-1] - 1, "ann": e.iloc[-1] ** (1 / y) - 1 if e.iloc[-1] > 0 else -1, "sharpe": r.mean() / r.std() * math.sqrt(365) if r.std() else 0, "sortino": r.mean() / dn * math.sqrt(365) if dn else 0,
            "mdd": (e / np.maximum(e.cummax(), 1) - 1).min(), "price": s["price"].sum(), "fund": s["fund"].sum(), "cost": s["cost"].sum(), "turn_yr": s["turn"].sum() / y, "n": len(t), "win": len(w) / len(t) if len(t) else None,
            "pf": w.sum() / -l.sum() if len(l) and l.sum() else None, "exp": t["net"].mean() if len(t) else None, "hold": ((t["b"] - t["a"]) / R_["day"]).median() if len(t) else None,
            "exp_long": t["net"][t["side"] > 0].mean() if (t["side"] > 0).any() else None, "exp_short": t["net"][t["side"] < 0].mean() if (t["side"] < 0).any() else None, "days": len(r)}

def boot(r, block=28, n=3000, seed=1):
    """90% interval of the average daily return x 365, blocks of 4 weeks"""
    x = r.to_numpy(); g = np.random.default_rng(seed); k = max(1, len(x) // block); i = g.integers(0, max(1, len(x) - block), (n, k)); m = np.stack([x[i + j] for j in range(block)], -1).mean((1, 2)) * 365
    return np.percentile(m, 5), np.percentile(m, 95), (m <= 0).mean()
