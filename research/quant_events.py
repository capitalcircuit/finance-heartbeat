"""Other short methods, event-driven (the kinds a systematic desk tests besides factor ranks). All fixed BEFORE looking at results.
Data: Binance USDT perps incl. delisted, hourly + real funding, Dec 2023 - Nov 2026. Universe = previous day's $5M+ 30d volume, 21+ days listed
(except the listing tests). Every short: entry at the close of the signal hour, hourly stop with gap fill at the open (+0.10% slippage),
else out after the hold; 0.15% round trip + real funding.
Benchmark: at the SAME hour, 20 random coins from the universe shorted with the same hold/stop. Excess = trade - that average,
so a falling market doesn't count as skill. t is over weekly averages (trades in one week are not independent).
Train Dec 2023 - Jun 2025, test Jul 2025 - Nov 2026. A method counts only if excess > 0 with t >= 2 in BOTH halves.
Methods
  A new listing: short a newly listed perp k days after its first candle (coins that start in the first 30 days of the data are skipped)
  B BTC lead-lag: BTC hour <= -1.5% and the coin's same hour > -0.3% (hasn't followed yet)
  C relative weakness: UTC day BTC >= +2% and the coin <= -3%; short at that day's close
  D funding settlement: last funding >= +0.05% per 8h; short 2 h before the next settlement, out 2 h after (price drift around paying)
  E day of week: short at the UTC close of each weekday, hold 24 h (7 tests)
  F blow-off exhaustion: up >= 50% in 7 days, then the first red day; short at that close
  G breakdown in a downtrend: daily close below the 28-day low while BTC is below its 50-day average
    python research/quant_events.py <folder of <COIN>.npz>   -> research/quant_events.txt"""
import sys
from math import sqrt
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from screen_search import load

SPLIT = pd.Timestamp("2025-07-01"); COST = .0015; SLIP = .001
OUT = []; rng = np.random.default_rng(7)


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def main(folder):
    names, T, O, H, L, C, V, FU = load(folder); m, n = O.shape
    times = pd.to_datetime(T, unit="ms")
    d0 = int((T[0] // 3_600_000) % 24); s0 = (24 - d0) % 24; nd = (n - s0) // 24
    idx = s0 + np.arange(nd) * 24; P = C[:, idx + 23].astype(np.float64)
    Vd = np.add.reduceat(np.nan_to_num(V[:, s0:s0 + nd * 24]), np.arange(0, nd * 24, 24), axis=1)
    v30 = pd.DataFrame(Vd.T).rolling(30, min_periods=20).mean().to_numpy().T
    age = np.cumsum(np.isfinite(P), axis=1)
    uni = (age >= 21) & (v30 >= 5e6) & np.isfinite(P)
    btc = names.index("BTCUSDT")
    first = np.array([np.flatnonzero(np.isfinite(C[j]))[0] if np.isfinite(C[j]).any() else n for j in range(m)])

    def day_of(h): return (h - s0) // 24   # UTC day index containing hour h

    def trade(j, h0, hold, stop):
        e = C[j, h0]
        if h0 + 1 >= n or not np.isfinite(e) or e <= 0: return np.nan
        hs = slice(h0 + 1, min(h0 + 1 + hold, n)); cc = C[j, hs]; ok = np.isfinite(cc)
        if not ok.any(): return np.nan
        last = np.flatnonzero(ok)[-1]; i, px = last, cc[last]
        if stop:
            lvl = e * (1 + stop); hit = np.flatnonzero(np.nan_to_num(H[j, hs], nan=0) >= lvl)
            if len(hit) and hit[0] <= last:
                i = hit[0]; o = O[j, h0 + 1 + i]; px = max(lvl, o if np.isfinite(o) else lvl) * (1 + SLIP)
        return -(px / e - 1) + (FU[j, h0 + 2 + i] - FU[j, h0 + 1]) - COST

    def bench(h0, hold, stop):
        d = day_of(h0) - 1
        if d < 0: return np.nan
        ix = np.flatnonzero(uni[:, d])
        if len(ix) < 20: return np.nan
        r = [trade(j, h0, hold, stop) for j in rng.choice(ix, 20, replace=False)]
        return np.nanmean(r)

    cache = {}

    def evaluate(label, ev, hold, stop):
        """ev = list of (coin, hour). One trade per coin at a time."""
        busy = {}; rows = []
        for j, h0 in sorted(ev, key=lambda x: x[1]):
            if busy.get(j, -1) >= h0: continue
            r = trade(j, h0, hold, stop)
            if not np.isfinite(r): continue
            busy[j] = h0 + hold
            key = (h0, hold, stop)
            if key not in cache: cache[key] = bench(h0, hold, stop)
            rows.append((times[h0], r, cache[key]))
        if len(rows) < 30: say(f"  {label:58s} only {len(rows)} trades"); return None
        df = pd.DataFrame(rows, columns=["t", "r", "b"]).set_index("t"); df["x"] = df.r - df.b
        parts = []; good = 0
        for nm, msk in (("train", df.index < SPLIT), ("test", df.index >= SPLIT)):
            a = df[msk]
            if len(a) < 15: parts.append(f"{nm} n/a"); continue
            w = a.x.resample("W").mean().dropna(); t = w.mean() / w.std() * sqrt(len(w)) if len(w) > 3 else np.nan
            parts.append(f"{nm} n {len(a):5d} {a.r.mean()*100:+6.2f}% (random {a.b.mean()*100:+6.2f}%, excess {a.x.mean()*100:+6.2f}% t {t:+5.2f}, wins {(a.r>0).mean()*100:3.0f}%)")
            good += (a.x.mean() > 0) and t >= 2
        say(f"  {label:58s} " + " | ".join(parts) + ("   <== BOTH" if good == 2 else ""))
        return df

    R1 = C / np.concatenate([np.full((m, 1), np.nan), C[:, :-1]], axis=1) - 1   # hourly close-to-close
    Rd = np.full_like(P, np.nan); Rd[:, 1:] = P[:, 1:] / P[:, :-1] - 1
    say(f"{m} coins, {n} hours. Excess = short minus 20 random universe shorts at the same hour, same hold/stop.\n")

    say("A  new listing (k days after the first candle)")
    newc = [j for j in range(m) if first[j] > s0 + 30 * 24 and j != btc]
    say(f"   {len(newc)} coins listed inside the data")
    for k in (1, 3, 7, 14):
        ev = [(j, first[j] + k * 24) for j in newc if first[j] + k * 24 < n]
        for hold, stop in ((7 * 24, None), (7 * 24, .5), (30 * 24, None), (30 * 24, .5)):
            evaluate(f"day {k}, hold {hold//24}d, stop {'none' if stop is None else '+50%'}", ev, hold, stop)

    say("\nB  BTC lead-lag (BTC hour <= -1.5%, coin hour > -0.3%)")
    bh = np.flatnonzero(R1[btc] <= -.015)
    ev = []
    for h in bh:
        d = day_of(h) - 1
        if d < 0: continue
        ok = uni[:, d] & (R1[:, h] > -.003); ok[btc] = False
        ev += [(j, h) for j in np.flatnonzero(ok)]
    say(f"   {len(bh)} BTC hours, {len(ev)} coin events")
    for hold in (1, 4, 24): evaluate(f"hold {hold}h", ev, hold, None)

    say("\nC  relative weakness (BTC day >= +2%, coin day <= -3%)")
    ev = []
    for d in np.flatnonzero(Rd[btc] >= .02):
        if d < 1: continue
        ok = uni[:, d - 1] & (Rd[:, d] <= -.03); ev += [(j, idx[d] + 23) for j in np.flatnonzero(ok)]
    for hold, stop in ((24, None), (7 * 24, None), (7 * 24, .25)): evaluate(f"hold {hold}h stop {stop}", ev, hold, stop)

    say("\nD  funding settlement (last funding >= +0.05%)")
    FH = np.diff(FU, axis=1)   # FH[:, h] = funding paid at hour h
    ev = []
    for j in range(m):
        if j == btc: pass
        st = np.flatnonzero(FH[j] != 0)
        for a, b in zip(st[:-1], st[1:]):
            if FH[j, a] >= .0005 and b - 2 > a and b - (s0) > 24:
                d = day_of(b) - 1
                if d >= 0 and uni[j, d]: ev.append((j, b - 2))
    say(f"   {len(ev)} events")
    evaluate("short 2h before settlement, out 2h after (hold 4h)", ev, 4, None)
    evaluate("short 2h before settlement, out after 24h", ev, 24, None)

    say("\nE  day of week (short at the UTC close, hold 24 h), all universe coins")
    for wd in range(7):
        ev = []
        for d in range(1, nd - 1):
            if times[idx[d]].weekday() != wd: continue
            ev += [(j, idx[d] + 23) for j in rng.choice(np.flatnonzero(uni[:, d - 1]), min(30, uni[:, d - 1].sum()), replace=False)] if uni[:, d - 1].sum() else []
        evaluate(f"{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][wd]} close -> next day", ev, 24, None)

    say("\nF  blow-off exhaustion (up >= 50% in 7 days, then first red day)")
    up7 = P / np.concatenate([np.full((m, 7), np.nan), P[:, :-7]], axis=1) - 1
    ev = []
    for j in range(m):
        armed = -99
        for d in range(8, nd):
            if up7[j, d - 1] >= .5: armed = d
            if armed >= d - 3 and Rd[j, d] < 0 and uni[j, d - 1]: ev.append((j, idx[d] + 23)); armed = -99
    for hold, stop in ((7 * 24, None), (7 * 24, .35), (14 * 24, .5)): evaluate(f"hold {hold//24}d stop {stop}", ev, hold, stop)

    say("\nG  breakdown below 28-day low while BTC < 50-day average")
    lo28 = pd.DataFrame(P.T).rolling(28, min_periods=20).min().shift(1).to_numpy().T
    bma = pd.Series(P[btc]).rolling(50).mean().to_numpy()
    ev = []
    for d in range(60, nd):
        if not P[btc, d] < bma[d]: continue
        ok = uni[:, d - 1] & (P[:, d] < lo28[:, d]); ev += [(j, idx[d] + 23) for j in np.flatnonzero(ok)]
    for hold, stop in ((7 * 24, None), (7 * 24, .25)): evaluate(f"hold {hold//24}d stop {stop}", ev, hold, stop)
    Path(__file__).with_name("quant_events.txt").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
