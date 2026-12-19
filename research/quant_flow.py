"""Positioning and order flow for SHORTS: open interest, long/short ratios, taker flow, trade size, perp premium (basis).
Data: research/bn_fetch_flow.py output (data.binance.vision metrics + 1h klines + premium index) joined to the 904 perps of quant_deep.py.
Same setup as quant_deep.py: universe $5M+ 30d volume, 21+ days; P1 = Dec 2023-Dec 2024, P2 = 2025, P3 = 2026 holdout;
forward returns include funding; entered at the UTC close the feature uses and one day late.
Part 1  rank-IC screen of ~35 new features (1/3/7 days); PASS = |t| >= 2 same sign in P1, P2, P2 late.
Part 2  short books (equal / inverse-vol / vol-neutral) for passing features vs shorting the whole universe.
Part 3  crowded-long events (fixed in advance), shorted at the close with hourly stops, vs 20 random universe shorts at the same close:
        E1 OI +20% in 3 days and price +10% in 3 days;  E2 E1 and premium in the top 10% of the day;  E3 OI +30% in 7 days, price flat (-5%..+5%);
        E4 all-accounts long/short ratio in the top 5% of the day and price +10% in 7 days;  E5 taker buy share 1d >= 55% and price +15% in 1 day;
        E6 OI falls 15%+ in a day after a 7-day rise of 20%+ (longs leaving).
Part 4  does adding these features to the walk-forward trees (quant_deep Part 3) improve the short book in 2025/2026?
    python research/quant_flow.py <klines folder> <flow folder>   -> research/quant_flow.txt"""
import sys, time
from math import sqrt
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from quant_deep import build, features, fwd, ic_series, tst, book, roll, lagd

P1E, P2E = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-01-01")
OUT = []; T0 = time.time(); COST = .0015; SLIP = .001


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def main(kf, ff):
    raw = build(kf); names, days, P, Op, Hd, Ld, Vd, Fd, Rh, Hh, Lh, Vh, Ch = raw
    F0, R, v30, age, vol28, btc = features(*raw)
    m, nd = P.shape; uni = (age >= 21) & (v30 >= 5e6) & np.isfinite(P)
    per = {"P1": days < P1E, "P2": (days >= P1E) & (days < P2E), "P3": days >= P2E}
    d0 = days[0].value // 10 ** 6
    TB = np.full((m, nd, 24), np.nan); TR = np.full((m, nd, 24), np.nan); PR = np.full((m, nd, 24), np.nan)
    MT = np.full((m, nd, 8), np.nan); have = 0
    for j, s in enumerate(names):
        f = Path(ff) / f"{s}.npz"
        if not f.exists(): continue
        z = np.load(f); h, md = z["h"], z["m"]; have += 1
        if len(h):
            di = ((h[:, 0] - d0) // 86_400_000).astype(int); hi = ((h[:, 0] // 3_600_000) % 24).astype(int); ok = (di >= 0) & (di < nd)
            TB[j, di[ok], hi[ok]] = h[ok, 1]; TR[j, di[ok], hi[ok]] = h[ok, 2]; PR[j, di[ok], hi[ok]] = h[ok, 3]
        if len(md):
            di = ((md[:, 0] - d0) // 86_400_000).astype(int); ok = (di >= 0) & (di < nd)
            MT[j, di[ok]] = md[ok, 1:9]
    say(f"{m} coins, flow files for {have}; metric coverage on universe days: {np.isfinite(MT[:, :, 1])[uni].mean()*100:.0f}%, premium {np.isfinite(PR[:, :, 23])[uni].mean()*100:.0f}%, taker {np.isfinite(TB[:, :, 23])[uni].mean()*100:.0f}%")
    np.seterr(all="ignore")
    oi = MT[:, :, 1]; oiv = MT[:, :, 2]; top_acc, top_pos, all_acc, tk = (MT[:, :, k] for k in (3, 4, 5, 6))
    def nsum(A): return np.where(np.isfinite(A).any(2), np.nansum(A, 2), np.nan)
    tbs = nsum(TB) / Vd; trades = nsum(TR); trades[trades <= 0] = np.nan
    prem_d = np.nanmean(PR, 2); prem_last = PR[:, :, 23]
    X = {}
    for k in (1, 3, 7): X[f"OI change {k}d"] = oi / lagd(oi, k) - 1
    X["OI value / 30d volume"] = oiv / v30
    X["OI value / 30d volume change 7d"] = X["OI value / 30d volume"] / lagd(X["OI value / 30d volume"], 7) - 1
    r3 = P / lagd(P, 3) - 1; r7 = P / lagd(P, 7) - 1
    X["OI 3d x price 3d (both up = crowded)"] = np.where((X["OI change 3d"] > 0) & (r3 > 0), X["OI change 3d"] * r3, 0) + np.where(np.isfinite(X["OI change 3d"] + r3), 0, np.nan)
    X["OI change 7d - price change 7d"] = X["OI change 7d"] - r7
    for nm, a in (("top-trader acct L/S", top_acc), ("top-trader position L/S", top_pos), ("all-accounts L/S", all_acc), ("taker buy/sell ratio", tk)):
        X[nm] = np.log(a); X[nm + " change 3d"] = np.log(a / lagd(a, 3)); X[nm + " z vs 30d"] = (np.log(a) - roll(np.log(a), 30, "mean", 10)) / roll(np.log(a), 30, "std", 10)
    X["top position / all accounts"] = np.log(top_pos / all_acc)
    X["taker buy share 1d"] = tbs; X["taker buy share 7d"] = roll(nsum(TB), 7, "sum", 5) / roll(Vd, 7, "sum")
    X["taker buy share 1d - 30d"] = tbs - roll(tbs, 30, "mean", 10)
    ats = Vd / trades; X["avg trade size vs 30d"] = np.log(ats / roll(ats, 30, "mean", 10)); X["trades 1d / 30d"] = trades / roll(trades, 30, "mean", 10)
    X["premium 1d avg"] = prem_d; X["premium last hour"] = prem_last; X["premium 3d avg"] = roll(prem_d, 3, "mean")
    X["premium z vs 30d"] = (prem_d - roll(prem_d, 30, "mean", 10)) / roll(prem_d, 30, "std", 10)
    X["premium change 3d"] = prem_d - lagd(prem_d, 3)
    X["premium minus funding"] = prem_d - Fd / 3
    X["premium rank x return 7d"] = pd.DataFrame(np.where(uni, prem_d, np.nan)).rank(pct=True).to_numpy() * np.sign(r7)

    # ---- Part 1
    Y = {(h, s): fwd(P, Fd, h, s) for h in (1, 3, 7) for s in (0, 1)}
    rows = []
    for name, S in X.items():
        for h in (1, 3, 7):
            i0 = ic_series(S, Y[(h, 0)], uni); i1 = ic_series(S, Y[(h, 1)], uni)
            step = np.zeros(nd, bool); step[90::h] = True; rec = dict(f=name, h=h)
            for p, msk in per.items():
                t, mu, k = tst(i0[step & msk]); rec[f"ic_{p}"] = mu; rec[f"t_{p}"] = t
                t, mu, k = tst(i1[step & msk]); rec[f"t_{p}_late"] = t
            rows.append(rec)
    T = pd.DataFrame(rows); sg = np.sign(T.ic_P1)
    T["pass"] = (T.t_P1.abs() >= 2) & (np.sign(T.ic_P2) == sg) & (T.t_P2.abs() >= 2) & (T.t_P2_late * sg >= 2)
    # how much is just volatility? IC after removing the vol rank
    say(f"\nPART 1  {len(T)} tests; PASS: {T['pass'].sum()} (chance ~{len(T)*.05*.025*.6:.1f}). IC < 0 = high values fall more.")
    say(f"{'feature':40s} {'h':>2s} {'P1 IC':>7s} {'t':>6s} {'P2 IC':>7s} {'t':>6s} {'P2 late':>7s} | {'P3 IC':>7s} {'t':>6s} {'late':>6s}")
    for _, r in T.sort_values(["h", "t_P1"]).iterrows():
        mark = " PASS" if r["pass"] else ""
        say(f"{r.f:40s} {r.h:2d} {r.ic_P1:+7.3f} {r.t_P1:+6.2f} {r.ic_P2:+7.3f} {r.t_P2:+6.2f} {r.t_P2_late:+7.2f} | {r.ic_P3:+7.3f} {r.t_P3:+6.2f} {r.t_P3_late:+6.2f}{mark}")
    T.to_csv(Path(__file__).with_name("quant_flow_ic.csv"), index=False, float_format="%.4f")

    # ---- Part 2
    say("\nPART 2  Short books for passing features (worst 10%, every h days, 0.075%/side + funding); excess vs whole-universe short, same weighting; late = one day old picks.")
    volrank = pd.DataFrame(np.where(uni, vol28, np.nan)).rank(pct=True).to_numpy()
    base = {(wt, h): book(np.where(uni, 1.0, np.nan), uni, R, Fd, vol28, h, top=1.0, wt=wt) for wt in ("ew", "iv") for h in (1, 3, 7)}
    surv = []
    for _, r in T[T["pass"]].iterrows():
        S = -np.sign(r.ic_P1) * X[r.f]; h = int(r.h)
        Sr = pd.DataFrame(np.where(uni, S, np.nan)).rank(pct=True).to_numpy(); vn = np.full_like(Sr, np.nan)
        for d in range(nd):
            ok = np.isfinite(Sr[:, d]) & np.isfinite(volrank[:, d])
            if ok.sum() >= 30: bb = np.polyfit(volrank[ok, d], Sr[ok, d], 1); vn[ok, d] = Sr[ok, d] - np.polyval(bb, volrank[ok, d])
        say(f"  {r.f} (h={h}, short {'HIGH' if r.ic_P1 < 0 else 'LOW'})"); res = {}
        for tag, sc, wt in (("ew", S, "ew"), ("iv", S, "iv"), ("vn", vn, "iv")):
            r0, hd = book(sc, uni, R, Fd, vol28, h, wt=wt); late = sc.copy(); late[:, 1:] = sc[:, :-1]; late[:, 0] = np.nan
            rl, hl = book(late, uni, R, Fd, vol28, h, wt=wt); b0, _ = base[(wt, h)]; parts = []
            for p, msk in per.items():
                x = (r0 - b0)[msk & hd]; xl = (rl - b0)[msk & hl]; tt = x.mean() / x.std() * sqrt(len(x) / h) if len(x) > 30 else np.nan
                parts.append(f"{p} {r0[msk & hd].mean()*36500:+6.0f}% ex {x.mean()*36500:+5.0f} t{tt:+.1f} late {xl.mean()*36500:+5.0f}"); res[p] = (x.mean(), tt, xl.mean())
            say(f"    {tag}: " + " | ".join(parts))
            if all(res[p][0] > 0 and res[p][2] > 0 for p in ("P1", "P2")): surv.append((r.f, h, tag, res["P3"]))
    say("  Positive excess on time and late in P1 and P2 -> P3 holdout:")
    for f, h, tag, (mu, tt, ml) in surv: say(f"    {f} h={h} {tag}: P3 {mu*36500:+.0f}%/yr t {tt:+.2f}, late {ml*36500:+.0f}%/yr")
    if not surv: say("    none")

    # ---- Part 3 events
    say("\nPART 3  Crowded-long events: short at the UTC close, hourly stop (gap fill), 0.15% + 0.10% stop slippage + funding; vs 20 random universe shorts at the same close.")
    Hf = Hh.reshape(m, -1); Cf = Ch.reshape(m, -1); n = Hf.shape[1]
    FUd = np.cumsum(np.nan_to_num(Fd), axis=1)   # daily funding (hourly not needed for 7-day holds)
    rng = np.random.default_rng(3)

    def trade(j, d, hold_d, stop):
        h0 = d * 24 + 23; e = Cf[j, h0]
        if not np.isfinite(e) or e <= 0 or h0 + 1 >= n: return np.nan
        hs = slice(h0 + 1, min(h0 + 1 + hold_d * 24, n)); cc = Cf[j, hs]; ok = np.isfinite(cc)
        if not ok.any(): return np.nan
        last = np.flatnonzero(ok)[-1]; i, px = last, cc[last]
        if stop:
            lvl = e * (1 + stop); hit = np.flatnonzero(np.nan_to_num(Hf[j, hs], nan=0) >= lvl)
            if len(hit) and hit[0] <= last:
                i = hit[0]; o = Cf[j, h0 + i] if np.isfinite(Cf[j, h0 + i]) else lvl; px = max(lvl, o) * (1 + SLIP)
        de = min(d + 1 + i // 24, nd - 1)
        return -(px / e - 1) + (FUd[j, de] - FUd[j, d]) - COST

    def run(label, E, hold_d, stop):
        busy = {}; rows = []; bc = {}
        for d in range(60, nd - 1):
            for j in np.flatnonzero(E[:, d] & uni[:, d]):
                if busy.get(j, -1) >= d: continue
                r = trade(j, d, hold_d, stop)
                if not np.isfinite(r): continue
                busy[j] = d + hold_d
                if d not in bc:
                    ix = np.flatnonzero(uni[:, d]); bc[d] = np.nanmean([trade(k, d, hold_d, stop) for k in rng.choice(ix, min(20, len(ix)), replace=False)])
                rows.append((days[d], r, bc[d]))
        if len(rows) < 20: say(f"  {label:62s} only {len(rows)} trades"); return
        df = pd.DataFrame(rows, columns=["t", "r", "b"]).set_index("t"); df["x"] = df.r - df.b; parts = []
        for p, (a, b_) in (("P1", (days[0], P1E)), ("P2", (P1E, P2E)), ("P3", (P2E, days[-1] + pd.Timedelta(days=1)))):
            q = df[(df.index >= a) & (df.index < b_)]
            if len(q) < 8: parts.append(f"{p} n {len(q)}"); continue
            w = q.x.resample("W").mean().dropna(); t = w.mean() / w.std() * sqrt(len(w)) if len(w) > 3 and w.std() > 0 else np.nan
            parts.append(f"{p} n {len(q):4d} {q.r.mean()*100:+6.2f}% ex {q.x.mean()*100:+6.2f}% t {t:+5.2f} med {q.r.median()*100:+5.1f}%")
        say(f"  {label:62s} " + " | ".join(parts))

    def xrank(A): return pd.DataFrame(np.where(uni, A, np.nan)).rank(pct=True).to_numpy()
    oc3 = X["OI change 3d"]; oc7 = X["OI change 7d"]; oc1 = X["OI change 1d"]; r1 = P / lagd(P, 1) - 1
    EV = {"E1 OI +20% in 3d and price +10% in 3d": (oc3 >= .2) & (r3 >= .1),
          "E2 E1 and premium in top 10% of the day": (oc3 >= .2) & (r3 >= .1) & (xrank(prem_d) >= .9),
          "E3 OI +30% in 7d, price -5%..+5%": (oc7 >= .3) & (np.abs(r7) <= .05),
          "E4 all-accounts L/S top 5% and price +10% in 7d": (xrank(all_acc) >= .95) & (r7 >= .1),
          "E5 taker buy share >= 55% and price +15% in 1d": (tbs >= .55) & (r1 >= .15),
          "E6 OI -15% in a day after +20% in 7d": (oc1 <= -.15) & (lagd(r7, 1) >= .2)}
    for nm, E in EV.items():
        E = np.nan_to_num(E.astype(float)) > 0
        for hold, stop in ((3, None), (7, None), (7, .35), (7, .2)):
            run(f"{nm} | {hold}d stop {stop}", E, hold, stop)

    # ---- Part 4 ML with and without flow features
    say("\nPART 4  Walk-forward trees: price features only vs price + flow features (target rank of next-7-day return), short worst 10% weekly.")
    from sklearn.ensemble import HistGradientBoostingRegressor
    Y7 = fwd(P, Fd, 7, 0); Yr = pd.DataFrame(np.where(uni, Y7, np.nan)).rank(pct=True).to_numpy()
    def stackr(D): return np.stack([pd.DataFrame(np.where(uni, D[k], np.nan)).rank(pct=True).to_numpy() for k in D], -1)
    XA = stackr(F0); XB = np.concatenate([XA, stackr(X)], -1)
    months = pd.date_range("2025-01-01", days[-1], freq="MS")
    for tag, XX in (("price only", XA), ("price + flow", XB)):
        pr = np.full_like(P, np.nan)
        for mo in months:
            trd = np.flatnonzero((days < mo - pd.Timedelta(days=8)) & (np.arange(nd) >= 90)); ted = np.flatnonzero((days >= mo) & (days < mo + pd.offsets.MonthBegin(1)))
            jj, dd = np.nonzero(uni[:, trd] & np.isfinite(Yr[:, trd])); dd = trd[dd]; sub = np.arange(len(jj))
            if len(sub) > 250_000: sub = np.random.default_rng(0).choice(len(sub), 250_000, replace=False)
            mdl = HistGradientBoostingRegressor(max_iter=300, learning_rate=.04, max_leaf_nodes=15, min_samples_leaf=500, l2_regularization=1.0, random_state=0)
            mdl.fit(np.nan_to_num(XX[jj[sub], dd[sub]], nan=.5), Yr[jj[sub], dd[sub]])
            for d in ted:
                j = np.flatnonzero(uni[:, d])
                if len(j): pr[j, d] = mdl.predict(np.nan_to_num(XX[j, d], nan=.5))
        ic = ic_series(pr, Y7, uni); step = np.zeros(nd, bool); step[90::7] = True
        for wt in ("ew", "iv"):
            r0, hd = book(-pr, uni, R, Fd, vol28, 7, wt=wt); b0, _ = base[(wt, 7)]; parts = []
            for p in ("P2", "P3"):
                msk = per[p]; t, mu, k = tst(ic[step & msk]); x = (r0 - b0)[msk & hd]; tt = x.mean() / x.std() * sqrt(len(x) / 7)
                parts.append(f"{p}: IC {mu:+.3f} (t {t:+.1f}) book {r0[msk & hd].mean()*36500:+5.0f}%/yr ex {x.mean()*36500:+5.0f} t {tt:+.1f}")
            say(f"  {tag:13s} {wt}: " + " | ".join(parts))
    say(f"\nDone in {time.time()-T0:.0f}s")
    Path(__file__).with_name("quant_flow.txt").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
