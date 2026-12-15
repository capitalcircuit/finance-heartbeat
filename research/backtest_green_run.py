"""After green candles in a row, or a quick +2% rise, how often is a coin LOWER later? Compared with any moment on the same coins.
Two data sets, both with delisted coins kept and $2M+ traded in the 24 h before the signal:
  minute  156 random Binance USDT perpetuals, 1-minute candles Dec 2024 - Nov 2026 (folder of <COIN>-<YYYY-MM>.npy: open time, o, h, l, c, quote volume)
          -> 5- and 15-minute candles on the clock
  hour    919 Binance USDT perpetuals, hourly candles Dec 2023 - Nov 2026 (folder of <COIN>.npz, key k: open time, o, h, l, c, quote volume)
Rules fixed before looking:
  streak  the run of green candles (close above open) REACHES n (3, 4, 5, 6); one signal per run length
  rise    the price is 2%+ (or 5%+) above the open k candles earlier (15 minutes, 1 hour, 4 hours) for the first time, none in the k candles before
  entry   the next candle's open; 'lower' = the open H later is below the entry. No costs: this measures direction, not a trade.
t = weekly averages (signals in one week move together), for the difference from 'any moment'.
    python research/backtest_green_run.py <minute folder> <hour folder>   -> research/green_run.txt"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd

M = 60_000; NS = (3, 4, 5, 6); VOL = 2e6
HM = (15, 60, 240, 1440)           # minutes after, minute data
HH = (1, 4, 24, 72)                # hours after, hourly data


def grid(k, step):
    k = k[np.argsort(k[:, 0])]; k = k[np.r_[True, np.diff(k[:, 0]) > 0]]
    g = np.arange(k[0, 0], k[-1, 0] + step, step); A = np.full((len(g), 5), np.nan); A[np.searchsorted(g, k[:, 0])] = k[:, 1:6]
    return g, A.T


def signals(t, O, C, base_every):
    """t: candle open times, O/C: opens/closes of one candle size. -> list of (kind, n, candle index e, run %)"""
    m = len(O); G = C > O; z = np.arange(m); st = z - np.maximum.accumulate(np.where(~G, z, -1)); out = []
    for q in NS:
        e = np.where(st == q)[0]; out += [("streak", q, e, C[e] / O[e - q + 1] - 1)]
    return out, G


def rises(O, C, ks, levels=(.02, .05)):
    out = []
    for k in ks:
        r = np.full(len(C), np.nan); r[k - 1:] = C[k - 1:] / O[:len(O) - k + 1] - 1
        for lv in levels:
            hit = np.nan_to_num(r) >= lv; last = -10 ** 9; E = []
            for e in np.flatnonzero(hit):
                if e - last > k: E.append(e)
                last = e
            E = np.array(E, int); out.append((f"rise{k}", lv, E, r[E]))
    return out


def minute(f_list):
    k = np.vstack([np.load(f) for f in f_list]); g, (o, h, l, c, v) = grid(k, M); n = len(g)
    cv = np.concatenate([[0], np.cumsum(np.nan_to_num(v))]); v24 = np.full(n, np.nan); v24[1440:] = cv[1440:n] - cv[:n - 1440]
    rows = []
    for tf in (5, 15):
        s0 = int((-(g[0] // M)) % tf); mm = (n - s0) // tf; ii = s0 + np.arange(mm) * tf
        O = o[ii]; C = c[ii + tf - 1]
        S, _ = signals(g[ii], O, C, 0)
        S += rises(O, C, {5: (3, 12), 15: (4, 16)}[tf])   # 5m: 15 min, 1 h; 15m: 1 h, 4 h
        for kind, q, e, run in S:
            i = ii[e] + tf; ok = (i >= 1440) & (i < n - max(HM) - 1); i, run = i[ok], run[ok]
            rows.append(pd.DataFrame({"tf": f"{tf}m", "kind": kind, "q": q, "i": i, "run": run}))
    b = np.arange(1440, n - max(HM) - 1, 37); rows.append(pd.DataFrame({"tf": "any", "kind": "any", "q": 0, "i": b, "run": 0.}))
    E = pd.concat(rows); i = E.i.to_numpy(); E = E[v24[i] >= VOL]; i = E.i.to_numpy(); p = o[i]
    for H in HM: E[f"r{H}"] = o[i + H] / p - 1
    E["t"] = g[i]; return E.drop(columns="i").dropna()


def hour(f):
    z = np.load(f); k = z["k"]
    if len(k) < 300: return None
    g, (o, h, l, c, v) = grid(k, 60 * M); n = len(g)
    v24 = pd.Series(np.nan_to_num(v)).rolling(24).sum().to_numpy()
    S, _ = signals(g, o, c, 0); S += rises(o, c, (1, 4))
    rows = []
    for kind, q, e, run in S:
        i = e + 1; ok = (i >= 24) & (i < n - max(HH) - 1); rows.append(pd.DataFrame({"tf": "1h", "kind": kind, "q": q, "i": i[ok], "run": run[ok]}))
    rows.append(pd.DataFrame({"tf": "any", "kind": "any", "q": 0, "i": np.arange(24, n - max(HH) - 1, 7), "run": 0.}))
    E = pd.concat(rows); i = E.i.to_numpy(); E = E[v24[i - 1] >= VOL]; i = E.i.to_numpy(); p = o[i]
    for H in HH: E[f"r{H}"] = o[i + H] / p - 1
    E["t"] = g[i]; E["coin"] = f.stem; return E.drop(columns="i").dropna()


def mcoin(a):
    folder, c = a; F = sorted(Path(folder).glob(f"{c}-20*.npy"))
    if not F: return None
    E = minute(F); E["coin"] = c; return E


def table(E, Hs, label):
    wk = E.t // (7 * 24 * 60 * M); yr = pd.to_datetime(E.t, unit="ms").dt.year
    A = E[E.kind == "any"]; base = {H: (A[f"r{H}"] < 0).mean() for H in Hs}; bavg = {H: A[f"r{H}"].mean() for H in Hs}
    L = [f"\n{label}: any moment ({len(A):,}) lower after " + ", ".join(f"{H}: {base[H] * 100:.1f}% (avg {bavg[H] * 100:+.2f}%)" for H in Hs)]
    L.append(f"{'signal':28s}{'cases':>9s} " + "".join(f"{'lower ' + str(H):>22s}" for H in Hs) + "   by year, lower at " + str(Hs[1]))
    for (tf, kind, q), T in E[E.kind != "any"].groupby(["tf", "kind", "q"], sort=True):
        s = f"{tf} {kind} {q if kind == 'streak' else f'{q * 100:.0f}%+'}"
        cells = ""
        for H in Hs:
            d = (T[f"r{H}"] < 0).astype(float) - base[H]; w = d.groupby(T.t // (7 * 24 * 60 * M)).mean()
            tt = w.mean() / w.std() * len(w) ** .5 if len(w) > 2 else np.nan
            cells += f"{(T[f'r{H}'] < 0).mean() * 100:6.1f}% {T[f'r{H}'].mean() * 100:+6.2f}% t{tt:+5.1f}"
        by = (T[f"r{Hs[1]}"] < 0).groupby(pd.to_datetime(T.t, unit="ms").dt.year).mean() * 100
        L.append(f"{s:28s}{len(T):9,d} {cells}   " + " ".join(f"{y}:{v:.0f}%" for y, v in by.items()))
    return L


def site(Em, Eh, out):
    """bot/evidence_green.json for the Crypto page: per signal and horizon (1 h, 4 h, 24 h) [cases, % lower, average %, average % when higher, average % when lower]."""
    import json
    def cell(T, H):
        r = T[f"r{H}"] * 100
        return [round((r < 0).mean() * 100, 1), round(r.mean(), 2), round(r[r > 0].mean(), 2), round(r[r < 0].mean(), 2)]
    def rows(E, Hs, pick):
        o = {}
        for key, (tf, kind, q) in pick.items():
            T = E[(E.tf == tf) & (E.kind == kind) & (abs(E.q - q) < 1e-9)]
            o[key] = {"n": len(T), "h": [cell(T, H) for H in Hs]}
        A = E[E.kind == "any"]; o["any"] = {"n": len(A), "h": [cell(A, H) for H in Hs]}
        return o
    pm = {**{f"5m_s{q}": ("5m", "streak", q) for q in NS}, **{f"15m_s{q}": ("15m", "streak", q) for q in NS},
          "r15_2": ("5m", "rise3", .02), "r15_5": ("5m", "rise3", .05), "r60_2": ("5m", "rise12", .02), "r60_5": ("5m", "rise12", .05)}
    ph = {**{f"1h_s{q}": ("1h", "streak", q) for q in NS}, "r240_2": ("1h", "rise4", .02), "r240_5": ("1h", "rise4", .05)}
    J = {"min": {"what": f"{Em.coin.nunique()} Binance perpetual futures, 1-minute candles, Dec 2024 to Nov 2026", **rows(Em, (60, 240, 1440), pm)},
         "hour": {"what": f"{Eh.coin.nunique()} Binance perpetual futures, hourly candles, Dec 2023 to Nov 2026", **rows(Eh, (1, 4, 24), ph)}}
    out.write_text(json.dumps(J, separators=(",", ":")) + "\n"); print("wrote", out)


if __name__ == "__main__":
    mf, hf = sys.argv[1], sys.argv[2]
    coins = sorted({p.name.split("-20")[0] for p in Path(mf).glob("*.npy")})
    with ProcessPoolExecutor(12) as ex: Em = pd.concat([x for x in ex.map(mcoin, [(mf, c) for c in coins]) if x is not None], ignore_index=True)
    with ProcessPoolExecutor(12) as ex: Eh = pd.concat([x for x in ex.map(hour, sorted(Path(hf).glob("*.npz"))) if x is not None], ignore_index=True)
    Em.to_pickle("/tmp/claude-1000/s/672103586184/scratchpad/gr_min.pkl"); Eh.to_pickle("/tmp/claude-1000/s/672103586184/scratchpad/gr_hour.pkl")
    L = [f"minute data: {Em.coin.nunique()} coins; hourly data: {Eh.coin.nunique()} coins. Columns per horizon: % lower, average change, t of the difference from any moment."]
    L += table(Em, HM, "MINUTE DATA (Dec 2024-Nov 2026), minutes after")
    L += table(Eh, HH, "HOURLY DATA (Dec 2023-Nov 2026), hours after")
    Path(__file__).with_name("green_run.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
    site(Em, Eh, Path(__file__).parent.parent / "bot" / "evidence_green.json")

