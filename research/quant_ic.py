"""Quant-style signal research for SHORT entries on crypto perps (the way a systematic desk screens factors).
Data: Binance USDT perps incl. delisted, hourly + real funding, Dec 2023 - Nov 2026, turned into daily bars (UTC).
Universe each day: 21+ days listed, $5M+ average daily volume over 30 days.

Step 1  Information coefficient (IC): each day, Spearman rank correlation between a signal and the NEXT 7 days' return
        (price + funding, from the close the signal uses, and again from one day later). IC < 0 = high values fall more.
        t-stat on non-overlapping weeks. Train Dec 2023 - Jun 2025, test Jul 2025 - Nov 2026.
Step 2  Short portfolio per signal: every week short the 10% of the universe the signal (sign fixed on TRAIN) ranks worst,
        equal weight, 1x, 0.075% per side + funding. Compared with shorting the whole universe (= "is it better than random").
Step 3  Composite: z-scores of the signals with |train t| >= 2.5, signed by train IC, summed. Judged on TEST only,
        with robustness checks (one day late, capped weeks, best/worst 1% removed, $20M+ floor, year by year)
        and a Deflated Sharpe Ratio (Bailey & Lopez de Prado) for the number of signals tried.
    python research/quant_ic.py <folder of <COIN>.npz>   -> research/quant_ic.txt"""
import sys
from math import erf, sqrt, log
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from factor_search import daily

SIDE = .00075; SPLIT = pd.Timestamp("2025-07-01"); H = 7
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def roll(A, w, fn, mp=None):
    r = pd.DataFrame(A.T).rolling(w, min_periods=mp or max(3, int(w * .7)))
    return getattr(r, fn)().to_numpy().T


def features(P, Vd, Fd, btc):
    m, nd = P.shape
    lag = lambda A, k: np.concatenate([np.full((m, k), np.nan), A[:, :-k]], axis=1)
    R = np.full_like(P, np.nan); R[:, 1:] = P[:, 1:] / P[:, :-1] - 1
    b = R[btc]; F = {}
    for k in (1, 3, 7, 28, 56): F[f"return {k}d"] = P / lag(P, k) - 1
    F["return 28d skip 7d"] = lag(P, 7) / lag(P, 28) - 1
    F["vs 7d avg"] = P / roll(P, 7, "mean") - 1
    F["vs 28d avg"] = P / roll(P, 28, "mean") - 1
    F["off 28d high"] = P / roll(P, 28, "max") - 1
    F["off all-time high"] = P / np.fmax.accumulate(np.nan_to_num(P, nan=-np.inf), axis=1) - 1
    F["biggest day 28d (MAX)"] = roll(R, 28, "max")
    F["skew 28d"] = roll(R, 28, "skew")
    F["volatility 28d"] = roll(R, 28, "std")
    Bm = np.broadcast_to(b, R.shape)
    cov = roll(R * Bm, 56, "mean") - roll(R, 56, "mean") * roll(Bm, 56, "mean")
    beta = cov / roll(Bm, 56, "var"); F["beta to BTC 56d"] = beta
    F["idio volatility 28d"] = roll(R - np.nan_to_num(beta) * Bm, 28, "std")
    v30 = roll(Vd, 30, "mean", 20)
    F["volume 3d / 30d"] = roll(Vd, 3, "mean") / v30
    F["size (log volume)"] = np.log(v30)
    F["illiquidity (Amihud)"] = roll(np.abs(R) / Vd * 1e9, 28, "mean")
    F["funding 3d"] = roll(Fd, 3, "mean"); F["funding 28d"] = roll(Fd, 28, "mean")
    F["funding change 3d-28d"] = F["funding 3d"] - F["funding 28d"]
    up, dn = np.clip(np.nan_to_num(R), 0, None), np.clip(-np.nan_to_num(R), 0, None)
    F["RSI 14"] = 100 - 100 / (1 + roll(up, 14, "mean") / (roll(dn, 14, "mean") + 1e-12))
    F["up days of last 7"] = roll((R > 0).astype(float), 7, "sum")
    age = np.cumsum(np.isfinite(P), axis=1).astype(float); age[~np.isfinite(P)] = np.nan
    F["age (log days listed)"] = np.log(age)
    return F, R, age, v30


def fwd(P, Fd, h, skip):  # long return incl. funding from close d+skip to close d+skip+h
    m, nd = P.shape; out = np.full_like(P, np.nan); cf = np.cumsum(np.nan_to_num(Fd), axis=1)
    a, e = np.arange(nd) + skip, np.arange(nd) + skip + h; ok = e < nd
    out[:, ok] = P[:, e[ok]] / P[:, a[ok]] - 1 - (cf[:, e[ok]] - cf[:, a[ok]])
    return out


def ic_series(S, Y, uni, days):
    S = np.where(uni, S, np.nan); Y = np.where(uni, Y, np.nan)
    rs = pd.DataFrame(S).rank(); ry = pd.DataFrame(Y).rank()
    ok = rs.notna() & ry.notna(); rs = rs.where(ok); ry = ry.where(ok)
    rs = rs.rank(); ry = ry.rank()  # rerank on common set
    c = (rs - rs.mean()) * (ry - ry.mean()); n = ok.sum()
    ic = c.sum() / (np.sqrt(((rs - rs.mean()) ** 2).sum() * ((ry - ry.mean()) ** 2).sum()))
    return pd.Series(np.where(n >= 30, ic, np.nan), index=days)


def tstat(x):
    x = pd.Series(x).dropna(); return (x.mean() / x.std() * len(x) ** .5) if len(x) > 5 else np.nan


def short_book(score, uni, R, Fd, days, top=.1, skip=0, cap=None, trim=False):
    """Weekly: short the `top` fraction with the HIGHEST score (score = predicted to fall). Returns weekly net returns."""
    m, nd = R.shape; Rn = np.nan_to_num(R); Fn = np.nan_to_num(Fd); w = np.zeros(m); wk = []
    cw = []  # coin-week returns for trimming
    for d in range(60, nd - H - skip, H):
        u = uni[:, d] & np.isfinite(score[:, d]); ix = np.flatnonzero(u)
        if len(ix) < 30: continue
        k = max(3, int(len(ix) * top)); pick = ix[np.argsort(-score[ix, d])[:k]]
        new = np.zeros(m); new[pick] = 1 / k; cost = np.abs(new - w).sum() * SIDE
        a = d + skip; e = a + H
        g = np.prod(1 + Rn[pick, a + 1:e + 1], axis=1) - 1; fu = Fn[pick, a + 1:e + 1].sum(axis=1)
        cr = -g + fu
        if cap: cr = np.clip(cr, -cap, cap)
        cw.append((days[a], cr))
        wk.append((days[a], cr.mean() - cost)); w = new
    s = pd.Series(dict(wk))
    if trim:
        allr = np.concatenate([c for _, c in cw]); lo, hi = np.quantile(allr, [.01, .99])
        s = pd.Series({t: np.clip(c, lo, hi).mean() for t, c in cw}) - (s - pd.Series({t: c.mean() for t, c in cw})).abs()
    return s


def all_short(uni, R, Fd, days, skip=0):
    m, nd = R.shape; Rn = np.nan_to_num(R); Fn = np.nan_to_num(Fd); wk = {}
    for d in range(60, nd - H - skip, H):
        ix = np.flatnonzero(uni[:, d])
        if len(ix) < 30: continue
        a = d + skip; e = a + H
        g = np.prod(1 + Rn[ix, a + 1:e + 1], axis=1) - 1; fu = Fn[ix, a + 1:e + 1].sum(axis=1)
        wk[days[a]] = (-g + fu).mean() - 2 * SIDE * .3   # ~30% turnover a week for the whole universe
    return pd.Series(wk)


def st(s):
    s = s.dropna()
    if len(s) < 10: return "n/a"
    sh = s.mean() / s.std() * sqrt(52); eq = (1 + s).cumprod(); dd = (eq / eq.cummax() - 1).min()
    return f"{s.mean()*5200:+7.1f}%/yr  Sharpe {sh:+.2f}  t {tstat(s):+.2f}  worst drop {dd*100:6.1f}%  weeks up {(s>0).mean()*100:3.0f}%"


def ncdf(x): return .5 * (1 + erf(x / sqrt(2)))


def deflated_sharpe(s, trials, sr_var):
    """Probability the true weekly Sharpe > 0 after picking the best of `trials` (Bailey & Lopez de Prado 2014)."""
    s = s.dropna(); n = len(s); sr = s.mean() / s.std()
    g3 = ((s - s.mean()) ** 3).mean() / s.std() ** 3; g4 = ((s - s.mean()) ** 4).mean() / s.std() ** 4
    em = .5772156649; from statistics import NormalDist; iv = NormalDist().inv_cdf
    sr0 = sqrt(sr_var) * ((1 - em) * iv(1 - 1 / trials) + em * iv(1 - 1 / (trials * np.e)))
    z = (sr - sr0) * sqrt(n - 1) / sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
    return ncdf(z), sr0 * sqrt(52)


def main(folder):
    names, days, P, Vd, Fd = daily(folder); m, nd = P.shape
    btc = names.index("BTCUSDT")
    F, R, age, v30 = features(P, Vd, Fd, btc)
    uni = (age >= 21) & (v30 >= 5e6) & np.isfinite(P)
    tr = days < SPLIT
    say(f"{m} coins, {nd} days {days[0].date()} - {days[-1].date()}; universe median {int(np.median(uni.sum(0)[60:]))} coins/day")
    say(f"Train {days[0].date()} - 2025-06-30, test 2025-07-01 - {days[-1].date()}. Forward horizon {H} days, price + funding.\n")

    Y0, Y1 = fwd(P, Fd, H, 0), fwd(P, Fd, H, 1)
    rows = []
    for name, S in F.items():
        ic0 = ic_series(S, Y0, uni, days); ic1 = ic_series(S, Y1, uni, days)
        wk = np.arange(60, nd, H)   # non-overlapping weeks
        a, b = ic0.iloc[wk], ic1.iloc[wk]
        rows.append(dict(signal=name,
                         ic_tr=a[a.index < SPLIT].mean(), t_tr=tstat(a[a.index < SPLIT]),
                         ic_te=a[a.index >= SPLIT].mean(), t_te=tstat(a[a.index >= SPLIT]),
                         ic_te_late=b[b.index >= SPLIT].mean(), t_te_late=tstat(b[b.index >= SPLIT])))
    T = pd.DataFrame(rows).set_index("signal")
    say("STEP 1  Rank IC with next-7-day return (negative = high values fall more). t on non-overlapping weeks.")
    say(f"{len(T)} signals tested; at |t| >= 2.5 chance alone gives about {len(T)*.0124:.1f} per half.")
    say(f"{'signal':26s} {'IC train':>9s} {'t':>6s} {'IC test':>9s} {'t':>6s} {'test 1d late':>13s} {'t':>6s}  same sign?")
    for s, r in T.sort_values("t_tr").iterrows():
        same = "yes" if np.sign(r.ic_tr) == np.sign(r.ic_te) == np.sign(r.ic_te_late) else "no"
        say(f"{s:26s} {r.ic_tr:+9.3f} {r.t_tr:+6.2f} {r.ic_te:+9.3f} {r.t_te:+6.2f} {r.ic_te_late:+13.3f} {r.t_te_late:+6.2f}  {same}")

    say("\nSTEP 2  Weekly short book per signal: short the worst-ranked 10% (direction set by TRAIN IC), 1x, costs + funding.")
    base_tr = all_short(uni, R, Fd, days); say(f"{'short the whole universe':34s} train {st(base_tr[base_tr.index < SPLIT])}")
    say(f"{'':34s} test  {st(base_tr[base_tr.index >= SPLIT])}")
    books = {}
    for s, r in T.iterrows():
        sc = -np.sign(r.ic_tr) * F[s]   # high score = predicted to fall
        bk = short_book(sc, uni, R, Fd, days); books[s] = bk
        ex = bk - base_tr.reindex(bk.index)
        say(f"{s:26s} train {bk[bk.index<SPLIT].mean()*5200:+6.1f}%/yr (vs all {ex[ex.index<SPLIT].mean()*5200:+6.1f}, t {tstat(ex[ex.index<SPLIT]):+.2f})"
            f"  test {bk[bk.index>=SPLIT].mean()*5200:+6.1f}%/yr (vs all {ex[ex.index>=SPLIT].mean()*5200:+6.1f}, t {tstat(ex[ex.index>=SPLIT]):+.2f})")

    pick = T[T.t_tr.abs() >= 2.5].index.tolist()
    say(f"\nSTEP 3  Composite of the {len(pick)} signals with |train t| >= 2.5 (chosen on train only): {', '.join(pick)}")
    if not pick: return
    Z = np.zeros_like(P); cnt = np.zeros_like(P)
    for s in pick:
        S = np.where(uni, F[s], np.nan)
        z = (S - np.nanmean(S, 0)) / np.nanstd(S, 0); z = np.clip(z, -3, 3)
        Z += np.nan_to_num(-np.sign(T.loc[s, "ic_tr"]) * z); cnt += np.isfinite(z)
    comp = np.where(cnt >= len(pick) * .6, Z / np.maximum(cnt, 1), np.nan)
    ic = ic_series(-comp, Y0, uni, days).iloc[np.arange(60, nd, H)]
    say(f"composite IC (vs return, want < 0 for the score): train {-ic[ic.index<SPLIT].mean():+.3f}... "
        f"test {ic[ic.index>=SPLIT].mean():+.3f} (t {tstat(ic[ic.index>=SPLIT]):+.2f})")
    variants = {"base (10%, enter at signal close)": dict(),
                "enter one day late": dict(skip=1),
                "short worst 20%": dict(top=.2),
                "each coin-week capped at +-50%": dict(cap=.5),
                "best/worst 1% coin-weeks clipped": dict(trim=True)}
    test_books = {}
    for nm, kw in variants.items():
        bk = short_book(comp, uni, R, Fd, days, **kw); b2 = all_short(uni, R, Fd, days, skip=kw.get("skip", 0))
        ex = (bk - b2.reindex(bk.index)); te = bk[bk.index >= SPLIT]; test_books[nm] = te
        say(f"  {nm:36s} test {st(te)} | vs whole universe {ex[ex.index>=SPLIT].mean()*5200:+6.1f}%/yr t {tstat(ex[ex.index>=SPLIT]):+.2f}")
    big = uni & (v30 >= 2e7)
    bk = short_book(comp, big, R, Fd, days); b2 = all_short(big, R, Fd, days); ex = bk - b2.reindex(bk.index)
    say(f"  {'$20M+ volume coins only':36s} test {st(bk[bk.index>=SPLIT])} | vs universe {ex[ex.index>=SPLIT].mean()*5200:+6.1f}%/yr t {tstat(ex[ex.index>=SPLIT]):+.2f}")
    base = short_book(comp, uni, R, Fd, days); exb = base - base_tr.reindex(base.index)
    say("  by year (composite short / whole-universe short / difference, % per year):")
    for y in sorted(set(base.index.year)):
        a = base[base.index.year == y]; c = base_tr.reindex(a.index); say(f"    {y}: {a.mean()*5200:+7.1f} / {c.mean()*5200:+7.1f} / {(a-c).mean()*5200:+7.1f}  ({len(a)} weeks)")
    srs = np.array([books[s][books[s].index >= SPLIT].pipe(lambda x: x.mean() / x.std()) for s in books])
    p, sr0 = deflated_sharpe(exb[exb.index >= SPLIT], trials=len(T) + 1, sr_var=np.nanvar(srs))
    say(f"  Deflated Sharpe on the excess over the universe short: P(real) = {p:.2f} (luck threshold Sharpe {sr0:.2f}/yr for {len(T)+1} tries)")
    Path(__file__).with_name("quant_ic.txt").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
