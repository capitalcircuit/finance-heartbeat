"""Deep quant search for SHORT methods on crypto perps: the full feature library a systematic fund screens, with discovery,
validation and a holdout, multiple-testing control, risk-weighted books, walk-forward machine learning and market timing.

Data: 904 Binance USDT perps incl. delisted, hourly + real funding, Dec 2023 - Nov 2026 -> daily features (UTC close).
Universe each day: $5M+ 30-day average dollar volume, 21+ days listed.
Periods: P1 discovery 2023-12..2024-12, P2 validation 2025, P3 holdout 2026 (used once, at the end).
  (Honesty note: earlier sessions already looked at 2024-26 for ~25 of these features, so P3 is only clean for the new ones.)

Part 1  Feature screen: ~85 features x horizons 1/3/7 days, Spearman rank IC with the forward return (price + funding), t-stats on
        non-overlapping periods, entered at the signal close and one day late. Benjamini-Hochberg on P1.
        PASS = same sign and |t| >= 2 in P1, in P2, and in P2 one day late. Only passing features go on.
Part 2  Short books for passing features: short the worst 10%, rebalance every h days, 0.075%/side on turnover + funding.
        Weighting: equal and inverse-volatility (risk weighting, how a fund would size). Benchmark: whole universe short, same weighting.
        Also a volatility-neutral version of the signal (rank residual after removing the volatility rank), because
        quant_ic.py showed the high-vol tail is what breaks shorts.
Part 3  Machine learning: gradient-boosted trees and ridge on all features (cross-sectional ranks), target = rank of next-7-day return,
        retrained every month on an expanding window with an 8-day gap (no overlap leakage); predicts 2025 and 2026 out of sample.
Part 4  Market timing: when does shorting the whole universe pay? 16 market-level variables vs next week's universe-short return.
    python research/quant_deep.py <folder of <COIN>.npz>   -> research/quant_deep.txt"""
import sys, time
from math import sqrt
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats as sst
sys.path.insert(0, str(Path(__file__).parent))
from screen_search import load

SIDE = .00075
P1E, P2E = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-01-01")
OUT = []; T0 = time.time()


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def roll(A, w, fn, mp=None):
    r = pd.DataFrame(A.T).rolling(w, min_periods=mp or max(3, int(w * .7)))
    return getattr(r, fn)().to_numpy().T


def lagd(A, k):
    B = np.full_like(A, np.nan); B[:, k:] = A[:, :-k]; return B


def build(folder):
    names, T, O, H, L, C, V, FU = load(folder); m, n = O.shape
    d0 = int((T[0] // 3_600_000) % 24); s0 = (24 - d0) % 24; nd = (n - s0) // 24
    sl = slice(s0, s0 + nd * 24)
    rs = lambda A: A[:, sl].astype(np.float64).reshape(m, nd, 24)
    Oh, Hh, Lh, Ch, Vh = rs(O), rs(H), rs(L), rs(C), np.nan_to_num(rs(V))
    idx = s0 + np.arange(nd) * 24
    P = Ch[:, :, 23]; Op = Oh[:, :, 0]
    with np.errstate(all="ignore"):
        Hd = np.nanmax(Hh, 2); Ld = np.nanmin(Lh, 2)
    Vd = Vh.sum(2); Fd = FU[:, idx + 24] - FU[:, idx]
    days = pd.to_datetime(T[idx], unit="ms").normalize()
    Rh = np.full((m, nd * 24), np.nan); Cf = Ch.reshape(m, -1); Rh[:, 1:] = Cf[:, 1:] / Cf[:, :-1] - 1
    Rh = Rh.reshape(m, nd, 24)
    return names, days, P, Op, Hd, Ld, Vd, Fd, Rh, Hh, Lh, Vh, Ch


def features(names, days, P, Op, Hd, Ld, Vd, Fd, Rh, Hh, Lh, Vh, Ch):
    m, nd = P.shape; btc = names.index("BTCUSDT"); F = {}
    np.seterr(all="ignore")
    R = np.full_like(P, np.nan); R[:, 1:] = P[:, 1:] / P[:, :-1] - 1
    lr = np.log(P)
    for k in (1, 2, 3, 5, 7, 14, 21, 28, 56, 90): F[f"ret {k}d"] = P / lagd(P, k) - 1
    F["ret 28d skip 7d"] = lagd(P, 7) / lagd(P, 28) - 1
    F["ret 56d skip 7d"] = lagd(P, 7) / lagd(P, 56) - 1
    vol28 = roll(R, 28, "std"); F["ret 28d / vol"] = F["ret 28d"] / (vol28 * sqrt(28))
    b = np.broadcast_to(R[btc], R.shape)
    def beta(w):
        return (roll(R * b, w, "mean") - roll(R, w, "mean") * roll(b, w, "mean")) / roll(b, w, "var")
    be56 = beta(56); be14 = beta(14)
    res = R - np.nan_to_num(be56) * b
    F["residual mom 7d"] = roll(res, 7, "sum"); F["residual mom 28d"] = roll(res, 28, "sum")
    F["alpha vs BTC 28d"] = roll(res, 28, "mean")
    for w in (7, 28, 90): F[f"vs {w}d avg"] = P / roll(P, w, "mean") - 1
    F["avg 7d / avg 28d"] = roll(P, 7, "mean") / roll(P, 28, "mean") - 1
    hi28 = roll(P, 28, "max"); lo28 = roll(P, 28, "min")
    F["range position 28d"] = (P - lo28) / (hi28 - lo28)
    F["off 28d high"] = P / hi28 - 1; F["off 90d high"] = P / roll(P, 90, "max") - 1
    F["above 28d low"] = P / lo28 - 1
    F["off all-time high"] = P / np.fmax.accumulate(np.nan_to_num(P, nan=-np.inf), axis=1) - 1
    # days since 28d high / low
    def since(cond_fn):
        out = np.full_like(P, np.nan)
        for j in range(m):
            s = pd.Series(P[j]); w = s.rolling(28, min_periods=20)
            out[j] = w.apply(cond_fn, raw=True).to_numpy()
        return out
    F["days since 28d high"] = since(lambda x: len(x) - 1 - np.nanargmax(x))
    F["days since 28d low"] = since(lambda x: len(x) - 1 - np.nanargmin(x))
    eq = P / roll(P, 28, "max"); F["max drawdown 28d"] = roll(eq, 28, "min")
    # trend quality: R^2 and t of log-price slope over 28d
    x = np.arange(28) - 13.5; sx = (x ** 2).sum()
    LR = pd.DataFrame(lr.T)
    slope = LR.rolling(28, min_periods=28).apply(lambda y: (x * (y - y.mean())).sum() / sx, raw=True).to_numpy().T
    lv = roll(lr, 28, "var", 28) * 27
    r2 = slope ** 2 * sx / lv; F["trend R2 28d"] = r2; F["trend slope x R2 28d"] = slope * r2
    F["up days of 14"] = roll((R > 0).astype(float), 14, "sum")
    F["daily autocorr 28d"] = roll(R * lagd(R, 1), 28, "mean") / roll(R, 28, "var")
    # volatility & distribution (daily)
    for w in (7, 28, 90): F[f"vol {w}d"] = roll(R, w, "std")
    F["vol 7d / 28d"] = F["vol 7d"] / F["vol 28d"]
    F["idio vol 28d"] = roll(res, 28, "std")
    F["idio share of variance"] = roll(res, 28, "var") / roll(R, 28, "var")
    F["MAX day 28d"] = roll(R, 28, "max"); F["MIN day 28d"] = roll(R, 28, "min")
    F["MAX avg top3 28d"] = pd.DataFrame(R.T).rolling(28, min_periods=20).apply(lambda z: np.sort(z[np.isfinite(z)])[-3:].mean(), raw=True).to_numpy().T
    F["skew 28d"] = roll(R, 28, "skew"); F["kurt 28d"] = roll(R, 28, "kurt")
    # hourly-derived (realized measures)
    rh = Rh; rh2 = np.nan_to_num(rh) ** 2
    up2 = np.where(rh > 0, rh2, 0).sum(2); dn2 = np.where(rh < 0, rh2, 0).sum(2); rv = rh2.sum(2)
    F["realized vol 7d (hourly)"] = np.sqrt(roll(rv, 7, "mean"))
    F["downside semivol share 7d"] = roll(dn2, 7, "sum") / roll(rv, 7, "sum")
    F["upside semivol 7d"] = np.sqrt(roll(up2, 7, "mean"))
    rs3 = np.nansum(rh ** 3, 2); F["realized skew 7d"] = roll(rs3, 7, "sum") / roll(rv, 7, "sum") ** 1.5 * sqrt(168)
    rk = np.nansum(rh ** 4, 2); F["realized kurt 7d"] = roll(rk, 7, "sum") / roll(rv, 7, "sum") ** 2 * 168
    park = (np.log(Hh / Lh) ** 2).sum(2) / (4 * np.log(2)); F["Parkinson vol 7d"] = np.sqrt(roll(park, 7, "mean"))
    F["realized / daily vol"] = F["realized vol 7d (hourly)"] / F["vol 7d"]
    F["day range"] = Hd / Ld - 1
    F["close location in day"] = (P - Ld) / (Hd - Ld)
    F["close location 7d avg"] = roll(F["close location in day"], 7, "mean")
    F["MAX hour 7d"] = roll(np.nanmax(rh, 2), 7, "max")
    F["last 4h return"] = Ch[:, :, 23] / Ch[:, :, 19] - 1
    F["last hour return"] = Ch[:, :, 23] / Ch[:, :, 22] - 1
    F["up hours of 24"] = (rh > 0).sum(2).astype(float)
    ac = np.nansum(rh[:, :, 1:] * rh[:, :, :-1], 2); F["hourly autocorr 7d"] = roll(ac, 7, "sum") / roll(rv, 7, "sum")
    # variance ratio: daily variance vs 24 x hourly variance (7d)
    F["variance ratio 7d"] = roll(R ** 2, 7, "mean") / roll(rv, 7, "mean")
    # volume & liquidity
    v30 = roll(Vd, 30, "mean", 20)
    F["log dollar volume 30d"] = np.log(v30)
    F["volume 1d / 30d"] = Vd / v30; F["volume 7d / 30d"] = roll(Vd, 7, "mean") / v30
    F["volume 30d / 90d"] = v30 / roll(Vd, 90, "mean", 40)
    F["volume variation 30d"] = roll(Vd, 30, "std", 20) / v30
    F["Amihud illiquidity 28d"] = roll(np.abs(R) / Vd * 1e9, 28, "mean")
    F["price-volume corr 28d"] = (roll(R * np.log(Vd + 1), 28, "mean") - roll(R, 28, "mean") * roll(np.log(Vd + 1), 28, "mean")) / (vol28 * roll(np.log(Vd + 1), 28, "std"))
    sv = (np.sign(np.nan_to_num(rh)) * Vh).sum(2)
    F["signed volume 1d"] = sv / Vd; F["signed volume 7d"] = roll(sv, 7, "sum") / roll(Vd, 7, "sum")
    F["volume share change 7d"] = np.log(roll(Vd, 7, "mean") / np.nansum(np.where(np.isfinite(P), roll(Vd, 7, "mean"), 0), 0)) - np.log(v30 / np.nansum(np.where(np.isfinite(P), v30, 0), 0))
    F["abs return per volume 1d"] = np.abs(R) / np.log(Vd + 10)
    # funding
    for w in (1, 3, 7, 28): F[f"funding {w}d"] = roll(Fd, w, "mean", 1 if w == 1 else None)
    F["funding 3d - 28d"] = F["funding 3d"] - F["funding 28d"]
    F["funding vol 28d"] = roll(Fd, 28, "std")
    F["funding z vs own 90d"] = (F["funding 3d"] - roll(Fd, 90, "mean", 40)) / roll(Fd, 90, "std", 40)
    F["funding minus market median"] = F["funding 3d"] - np.nanmedian(np.where(np.isfinite(P), F["funding 3d"], np.nan), 0)
    F["funding sign flips 28d"] = roll((np.sign(Fd) != np.sign(lagd(Fd, 1))).astype(float), 28, "sum")
    F["funding x 7d return"] = np.sign(F["funding 3d"]) * F["ret 7d"]
    # market relations
    F["beta 56d"] = be56; F["beta 14d - 56d"] = be14 - be56
    F["corr with BTC 28d"] = (roll(R * b, 28, "mean") - roll(R, 28, "mean") * roll(b, 28, "mean")) / (vol28 * roll(b, 28, "std"))
    bd = np.where(b < 0, b, np.nan); rdn = np.where(b < 0, R, np.nan)
    F["downside beta 56d"] = (roll(rdn * bd, 56, "mean", 15) - roll(rdn, 56, "mean", 15) * roll(bd, 56, "mean", 15)) / roll(bd, 56, "var", 15)
    bz = b - roll(b, 56, "mean")
    F["coskew with BTC 56d"] = roll((R - roll(R, 56, "mean")) * bz ** 2, 56, "mean") / (roll(R, 56, "std") * roll(b, 56, "var"))
    # price level, age, seasonality
    F["log price"] = np.log(P)
    age = np.cumsum(np.isfinite(P), axis=1).astype(float); age[~np.isfinite(P)] = np.nan
    F["log age"] = np.log(age)
    wd = np.array([d.weekday() for d in days])
    sw = np.full_like(P, np.nan)   # average return on the weekday that comes next, past 12 such days
    Rdf = pd.DataFrame(R.T)
    for k in range(7):
        cols = np.flatnonzero(wd == k)
        avg = Rdf.iloc[cols].rolling(12, min_periods=6).mean().shift(1)
        for i, c in enumerate(cols):
            if c - 1 >= 0: sw[:, c - 1] = avg.iloc[i].to_numpy()
    F["same-weekday seasonality"] = sw
    hs = np.full_like(P, np.nan)   # coin's own average return over the NEXT 24 hours' clock window? -> same-hour seasonality
    F["day return vs 28d avg day"] = R - roll(R, 28, "mean")
    return F, R, v30, age, vol28, btc


def fwd(P, Fd, h, skip):
    m, nd = P.shape; out = np.full_like(P, np.nan); cf = np.cumsum(np.nan_to_num(Fd), axis=1)
    a = np.arange(nd) + skip; e = a + h; ok = e < nd
    out[:, ok] = P[:, e[ok]] / P[:, a[ok]] - 1 - (cf[:, e[ok]] - cf[:, a[ok]])
    return out


def ic_series(S, Y, uni):
    S = np.where(uni & np.isfinite(Y), S, np.nan); Y = np.where(np.isfinite(S), Y, np.nan)
    rs = pd.DataFrame(S).rank(); ry = pd.DataFrame(Y).rank()
    n = rs.notna().sum()
    a = rs - rs.mean(); c = ry - ry.mean()
    ic = (a * c).sum() / np.sqrt((a ** 2).sum() * (c ** 2).sum())
    return np.where(n >= 30, ic.to_numpy(), np.nan)


def tst(x):
    x = x[np.isfinite(x)]
    return (x.mean() / x.std() * sqrt(len(x)), x.mean(), len(x)) if len(x) > 8 and x.std() > 0 else (np.nan, np.nan, len(x))


def book(score, uni, R, Fd, vol, h, top=.1, wt="ew", skip=0, start=90):
    """short the top `top` by score every h days. returns daily net return series (index = day position)."""
    m, nd = R.shape; Rn = np.nan_to_num(R); Fn = np.nan_to_num(Fd); w = np.zeros(m); out = np.zeros(nd); held = np.zeros(nd, bool)
    for d in range(start, nd - 1):
        if (d - start) % h == 0:
            u = uni[:, d] & np.isfinite(score[:, d]) & np.isfinite(vol[:, d]) & (vol[:, d] > 0)
            ix = np.flatnonzero(u); new = np.zeros(m)
            if len(ix) >= 30:
                k = max(3, int(len(ix) * top)) if top < 1 else len(ix)
                pick = ix[np.argsort(-score[ix, d])[:k]]
                ww = 1 / vol[pick, d] if wt == "iv" else np.ones(len(pick))
                new[pick] = ww / ww.sum()
            cost = np.abs(new - w).sum() * SIDE; w = new
        else: cost = 0
        if skip and (d - start) % h == 0:   # one day late: earn nothing the first day, keep the same picks
            pass
        out[d + 1] = -(w * Rn[:, d + 1]).sum() + (w * Fn[:, d + 1]).sum() - cost; held[d + 1] = w.sum() > 0
    return out, held


def perf(r, held, days, msk):
    x = r[msk & held]
    if len(x) < 30: return "n/a", np.nan, np.nan
    sh = x.mean() / x.std() * sqrt(365); eq = np.cumprod(1 + x); dd = (eq / np.maximum.accumulate(eq) - 1).min()
    return f"{x.mean()*36500:+7.1f}%/yr Sh {sh:+.2f} dd {dd*100:4.0f}%", x.mean() * 365, sh


def main(folder):
    raw = build(folder); names, days = raw[0], raw[1]; P, Fd = raw[2], raw[7]
    F, R, v30, age, vol28, btc = features(*raw)
    m, nd = P.shape; uni = (age >= 21) & (v30 >= 5e6) & np.isfinite(P)
    per = {"P1": days < P1E, "P2": (days >= P1E) & (days < P2E), "P3": days >= P2E}
    say(f"{m} coins, {nd} days ({days[0].date()} - {days[-1].date()}); universe median {int(np.median(uni.sum(0)[90:]))}; {len(F)} features; built in {time.time()-T0:.0f}s")
    say("P1 = Dec 2023-Dec 2024 (discovery), P2 = 2025 (validation), P3 = 2026 (holdout).\n")

    # ---------- Part 1: IC screen
    rows = []
    Y = {(h, s): fwd(P, Fd, h, s) for h in (1, 3, 7) for s in (0, 1)}
    for name, S in F.items():
        for h in (1, 3, 7):
            i0 = ic_series(S, Y[(h, 0)], uni); i1 = ic_series(S, Y[(h, 1)], uni)
            step = np.zeros(nd, bool); step[90::h] = True
            rec = dict(f=name, h=h)
            for p, msk in per.items():
                t, mu, k = tst(i0[step & msk]); rec[f"ic_{p}"] = mu; rec[f"t_{p}"] = t
                t, mu, k = tst(i1[step & msk]); rec[f"ic_{p}_late"] = mu; rec[f"t_{p}_late"] = t
            rows.append(rec)
    T = pd.DataFrame(rows)
    p1 = 2 * sst.norm.sf(T.t_P1.abs().fillna(0)); order = np.argsort(p1); N = len(p1)
    bh = np.zeros(N, bool); thr = .1 * np.arange(1, N + 1) / N; ok = p1[order] <= thr
    if ok.any(): bh[order[:np.flatnonzero(ok)[-1] + 1]] = True
    T["bh_P1"] = bh
    sg = np.sign(T.ic_P1)
    T["pass"] = (T.t_P1.abs() >= 2) & (np.sign(T.ic_P2) == sg) & (T.t_P2.abs() >= 2) & (np.sign(T.ic_P2_late) == sg) & (T.t_P2_late.abs() >= 2)
    say(f"PART 1  Rank IC screen: {N} feature x horizon tests. Benjamini-Hochberg (10% FDR) on P1 keeps {bh.sum()}.")
    say(f"PASS (|t|>=2 same sign in P1, P2 and P2 one day late): {T['pass'].sum()}. Under pure chance ~{N*.05*.025*.6:.1f} would pass.")
    say("IC < 0 = high values fall more (good to short high); IC > 0 = short LOW values.")
    say(f"{'feature':30s} {'h':>2s} {'P1 IC':>7s} {'t':>6s} {'P2 IC':>7s} {'t':>6s} {'P2 late t':>9s} | {'P3 IC':>7s} {'t':>6s} {'P3 late t':>9s}")
    for _, r in T[T["pass"]].sort_values(["h", "t_P2"]).iterrows():
        say(f"{r.f:30s} {r.h:2d} {r.ic_P1:+7.3f} {r.t_P1:+6.2f} {r.ic_P2:+7.3f} {r.t_P2:+6.2f} {r.t_P2_late:+9.2f} | {r.ic_P3:+7.3f} {r.t_P3:+6.2f} {r.t_P3_late:+9.2f}")
    T.to_csv(Path(__file__).with_name("quant_deep_ic.csv"), index=False, float_format="%.4f")
    say("(all tests: research/quant_deep_ic.csv)\n")

    # ---------- Part 2: books
    say("PART 2  Short books for each passing feature (worst 10%, rebalanced every h days, 0.075%/side + funding). Excess = book - whole-universe short with the same weighting.")
    say("        ew = equal weight, iv = inverse-volatility weight, vn = volatility-neutral signal (+ iv weight). 'late' = picks one day old.")
    volrank = pd.DataFrame(np.where(uni, vol28, np.nan)).rank(pct=True).to_numpy()
    base = {}
    for wt in ("ew", "iv"):
        for h in (1, 3, 7):
            base[(wt, h, 0)] = book(np.where(uni, 1.0, np.nan), uni, R, Fd, vol28, h, top=1.0, wt=wt)
    say("  whole-universe short: " + "  ".join(f"{wt}/{h}d: " + " ".join(f"{p} {perf(*base[(wt,h,0)], days, msk)[1]*100:+.0f}%" for p, msk in per.items()) for wt in ("ew", "iv") for h in (7,)))
    survivors = []
    for _, r in T[T["pass"]].iterrows():
        S = -np.sign(r.ic_P1) * F[r.f]; h = int(r.h)
        Sr = pd.DataFrame(np.where(uni, S, np.nan)).rank(pct=True).to_numpy()
        # vol-neutral: residual of signal rank on vol rank, per day
        vn = np.full_like(Sr, np.nan)
        for d in range(nd):
            ok = np.isfinite(Sr[:, d]) & np.isfinite(volrank[:, d])
            if ok.sum() >= 30:
                bb = np.polyfit(volrank[ok, d], Sr[ok, d], 1); vn[ok, d] = Sr[ok, d] - np.polyval(bb, volrank[ok, d])
        line = []; ex_ok = True; res = {}
        for tag, sc, wt in (("ew", S, "ew"), ("iv", S, "iv"), ("vn", vn, "iv")):
            r0, hd = book(sc, uni, R, Fd, vol28, h, wt=wt)
            sh_late = sc.copy(); sh_late[:, 1:] = sc[:, :-1]; sh_late[:, 0] = np.nan
            rl, hl = book(sh_late, uni, R, Fd, vol28, h, wt=wt)
            b0, bh0 = base[(wt, h, 0)]
            ex = r0 - b0; exl = rl - b0
            parts = []
            for p, msk in per.items():
                x = ex[msk & hd]; xl = exl[msk & hl]
                tt = x.mean() / x.std() * sqrt(len(x) / h) if len(x) > 30 else np.nan
                parts.append(f"{p} {r0[msk & hd].mean()*36500:+6.0f}% ex {x.mean()*36500:+5.0f} t{tt:+.1f} late {xl.mean()*36500:+5.0f}")
                res[(tag, p)] = (x.mean(), tt, xl.mean())
            line.append(f"    {tag}: " + " | ".join(parts))
        say(f"  {r.f} (h={h}, short {'HIGH' if r.ic_P1 < 0 else 'LOW'} values)"); [say(l) for l in line]
        for tag in ("ew", "iv", "vn"):
            if all(res[(tag, p)][0] > 0 and res[(tag, p)][2] > 0 for p in ("P1", "P2")):
                survivors.append((r.f, h, tag, res[(tag, "P3")]))
    say("\n  Books with positive excess (on time AND one day late) in P1 and P2, and their P3 holdout:")
    for f, h, tag, (mu, tt, ml) in survivors:
        say(f"    {f} h={h} {tag}: P3 excess {mu*36500:+.0f}%/yr t {tt:+.2f}, one day late {ml*36500:+.0f}%/yr")
    if not survivors: say("    none")

    # ---------- Part 3: ML
    say("\nPART 3  Walk-forward models on all features (cross-sectional percentile ranks), target = rank of next-7-day return.")
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.linear_model import Ridge
    names_f = list(F); X = np.stack([pd.DataFrame(np.where(uni, F[k], np.nan)).rank(pct=True).to_numpy() for k in names_f], -1)  # m x nd x K
    Y7 = fwd(P, Fd, 7, 0); Yr = pd.DataFrame(np.where(uni, Y7, np.nan)).rank(pct=True).to_numpy()
    pred = {"trees": np.full_like(P, np.nan), "ridge": np.full_like(P, np.nan)}
    months = pd.date_range("2025-01-01", days[-1], freq="MS")
    for mo in months:
        tr_days = np.flatnonzero((days < mo - pd.Timedelta(days=8)) & (np.arange(nd) >= 90))
        te_days = np.flatnonzero((days >= mo) & (days < mo + pd.offsets.MonthBegin(1)))
        jj, dd = np.nonzero(uni[:, tr_days] & np.isfinite(Yr[:, tr_days])); dd = tr_days[dd]
        sub = np.arange(len(jj))
        if len(sub) > 250_000: sub = np.random.default_rng(0).choice(len(sub), 250_000, replace=False)
        Xt = np.nan_to_num(X[jj[sub], dd[sub]], nan=.5); yt = Yr[jj[sub], dd[sub]]
        mt = HistGradientBoostingRegressor(max_iter=300, learning_rate=.04, max_leaf_nodes=15, min_samples_leaf=500, l2_regularization=1.0, random_state=0).fit(Xt, yt)
        mr = Ridge(alpha=10.0).fit(Xt - .5, yt)
        for d in te_days:
            j = np.flatnonzero(uni[:, d])
            if not len(j): continue
            xx = np.nan_to_num(X[j, d], nan=.5)
            pred["trees"][j, d] = mt.predict(xx); pred["ridge"][j, d] = mr.predict(xx - .5)
        print("  model month", mo.date(), len(sub), f"{time.time()-T0:.0f}s", flush=True)
    imp = None
    for nm, pr in pred.items():
        ic = ic_series(pr, Y7, uni); step = np.zeros(nd, bool); step[90::7] = True
        sc = -pr   # low predicted rank = short
        for wt in ("ew", "iv"):
            r0, hd = book(sc, uni, R, Fd, vol28, 7, wt=wt); b0, _ = base[(wt, 7, 0)]
            late = sc.copy(); late[:, 1:] = sc[:, :-1]; rl, hl = book(late, uni, R, Fd, vol28, 7, wt=wt)
            parts = []
            for p in ("P2", "P3"):
                msk = per[p]; t, mu, k = tst(ic[step & msk]); x = (r0 - b0)[msk & hd]; xl = (rl - b0)[msk & hl]
                tt = x.mean() / x.std() * sqrt(len(x) / 7)
                parts.append(f"{p}: IC {mu:+.3f} (t {t:+.1f}) book {r0[msk & hd].mean()*36500:+6.0f}%/yr ex {x.mean()*36500:+5.0f} t {tt:+.1f} late ex {xl.mean()*36500:+5.0f}")
            say(f"  {nm:5s} {wt}: " + " | ".join(parts))
    # which features the trees lean on (permutation-free proxy: correlation of prediction with each feature rank in 2025)
    msk = per["P2"]; jj, dd = np.nonzero(uni[:, msk] & np.isfinite(pred["trees"][:, msk])); dd = np.flatnonzero(msk)[dd]
    pv = pred["trees"][jj, dd]
    cor = sorted(((abs(np.corrcoef(np.nan_to_num(X[jj, dd, k], nan=.5), pv)[0, 1]), names_f[k], np.corrcoef(np.nan_to_num(X[jj, dd, k], nan=.5), pv)[0, 1]) for k in range(len(names_f))), reverse=True)[:10]
    say("  trees lean most on: " + ", ".join(f"{n} ({c:+.2f})" for _, n, c in cor))

    # ---------- Part 4: market timing
    say("\nPART 4  Market timing: market-level variables vs NEXT week's whole-universe short (inverse-vol weighted), weekly, non-overlapping.")
    rb, hb = base[("iv", 1, 0)]
    wk = np.arange(90, nd - 8, 7); nxt = np.array([np.prod(1 + rb[d + 1:d + 8]) - 1 for d in wk])
    pb = P[btc]; uniP = np.where(uni, P, np.nan)
    with np.errstate(all="ignore"):
        ma = lambda w: pd.Series(pb).rolling(w).mean().to_numpy()
        alt = np.nanmean(np.where(uni, R, np.nan), 0); alt_idx = np.cumprod(1 + np.nan_to_num(alt))
        M = {"BTC vs 20d avg": pb / ma(20) - 1, "BTC vs 50d avg": pb / ma(50) - 1, "BTC vs 200d avg": pb / ma(200) - 1,
             "BTC 7d return": pb / np.r_[np.full(7, np.nan), pb[:-7]] - 1, "BTC 28d return": pb / np.r_[np.full(28, np.nan), pb[:-28]] - 1,
             "BTC 28d vol": pd.Series(R[btc]).rolling(28).std().to_numpy(),
             "alt index 28d return": alt_idx / np.r_[np.full(28, np.nan), alt_idx[:-28]] - 1,
             "alts vs BTC 28d": alt_idx / np.r_[np.full(28, np.nan), alt_idx[:-28]] - pb / np.r_[np.full(28, np.nan), pb[:-28]],
             "% coins above 28d avg": np.nanmean(np.where(uni, (P > roll(P, 28, "mean")).astype(float), np.nan), 0),
             "avg funding 7d": np.nanmean(np.where(uni, F["funding 7d"], np.nan), 0),
             "funding dispersion": np.nanstd(np.where(uni, F["funding 7d"], np.nan), 0),
             "return dispersion 7d": np.nanstd(np.where(uni, F["ret 7d"], np.nan), 0),
             "avg correlation with BTC": np.nanmean(np.where(uni, F["corr with BTC 28d"], np.nan), 0),
             "total volume 7d / 30d": pd.Series(np.nansum(np.where(uni, raw[6], 0), 0)).rolling(7).mean().to_numpy() / pd.Series(np.nansum(np.where(uni, raw[6], 0), 0)).rolling(30).mean().to_numpy(),
             "universe size change 28d": pd.Series(uni.sum(0).astype(float)).pct_change(28).to_numpy(),
             "avg MAX day 28d": np.nanmean(np.where(uni, F["MAX day 28d"], np.nan), 0)}
    wkd = days[wk]
    for nm, v in M.items():
        x = v[wk]; parts = []
        for p, (a, b_) in (("P1", (days[0], P1E)), ("P2", (P1E, P2E)), ("P3", (P2E, days[-1] + pd.Timedelta(days=1)))):
            mk = (wkd >= a) & (wkd < b_) & np.isfinite(x) & np.isfinite(nxt)
            if mk.sum() < 15: parts.append(f"{p} n/a"); continue
            rho, pv_ = sst.spearmanr(x[mk], nxt[mk]); parts.append(f"{p} rho {rho:+.2f} (p {pv_:.2f})")
        say(f"  {nm:28s} " + " | ".join(parts))
    say(f"\nDone in {time.time()-T0:.0f}s")
    Path(__file__).with_name("quant_deep.txt").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
