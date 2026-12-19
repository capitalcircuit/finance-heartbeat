"""Stock perps on Hyperliquid (HIP-3 'xyz'): do they overshoot while the real market is closed?
Stock perps trade 24/7; the stock trades 9:30-16:00 ET on weekdays. Off-hours the perp moves on its own (the oracle follows it), then the
real price takes over at the open. If off-hours moves overshoot, a short after a big off-hours rise should pay in the first hours of the session.
Data: research/xyz_data (hourly candles May 17 - Dec 19, 2026), 38 US-listed stocks/ETFs/indexes (Korea, Japan, Hong Kong, pre-IPO names and commodities left out).
Off-hours move M = perp at 9:00 ET / perp at 16:00 ET of the previous session - 1 (weekday nights vs weekends/holidays).
Trades (fixed in advance): at 9:00 ET short if M >= +1/+2/+3%, exit 10:00, 11:00 or 16:00 ET; weekends also from Sunday 20:00 ET.
Costs: 0.09% taker per side (HIP-3 markets charge more) + 0.03% slippage = 0.24% round trip; funding ignored (hours, ~0.001%/h).
Baseline: every stock shorted at the same 9:00 (whatever M was). t on per-day averages (one day's trades move together).
Also the full relationship: next-session return vs M (slope < 0 = overshoot).
    python research/xyz_gap.py   -> research/xyz_gap.txt"""
import json
from math import sqrt
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).parent; OUT = []; RT = 2 * (.0009 + .0003)
US = "AAPL AMD AMZN ANT AVGO BB BE COIN CRCL CRWV EWY EWZ GME GOOGL HOOD INTC IREN KORU META MRNA MRVL MSFT MSTR MU MUU NBIS NET NVDA ORCL PANW PLTR SNDK SOXL SOXS SP500 TSLA TSM XYZ100".split()
HOL = {pd.Timestamp(d).date() for d in ("2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25")}


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def load(n):
    c = json.loads((HERE / "xyz_data" / f"{n}.json").read_text())["candles"]
    df = pd.DataFrame(c, columns=["t", "o", "h", "l", "c", "v"]).drop_duplicates("t")
    df.index = pd.to_datetime(df.t, unit="ms", utc=True).dt.tz_convert("America/New_York"); return df


def main():
    rows = []
    for n in US:
        f = HERE / "xyz_data" / f"{n}.json"
        if not f.exists(): continue
        df = load(n); op = df.o   # price at the start of each hour
        sess = sorted({d for d in df.index.date if pd.Timestamp(d).weekday() < 5 and d not in HOL})
        for prev, cur in zip(sess[:-1], sess[1:]):
            def px(day, hour):
                k = pd.Timestamp(f"{day} {hour:02d}:00", tz="America/New_York")
                return op.get(k, np.nan)
            p16, p9, p10, p11, p1600 = px(prev, 16), px(cur, 9), px(cur, 10), px(cur, 11), px(cur, 16)
            sun = px(cur - pd.Timedelta(days=1), 20) if pd.Timestamp(cur).weekday() == 0 else np.nan
            if not (p16 > 0 and p9 > 0): continue
            kind = "weekend/holiday" if (pd.Timestamp(cur) - pd.Timestamp(prev)).days > 1 else "weeknight"
            rows.append(dict(sym=n, day=cur, kind=kind, M=p9 / p16 - 1, r10=p10 / p9 - 1, r11=p11 / p9 - 1, r16=p1600 / p9 - 1,
                             Msun=sun / p16 - 1 if sun > 0 else np.nan, rsun10=p10 / sun - 1 if sun > 0 else np.nan))
    D = pd.DataFrame(rows).dropna(subset=["r10"])
    say(f"{D.sym.nunique()} stock perps, {D.day.nunique()} sessions ({D.day.min()} - {D.day.max()}), {len(D):,} stock-sessions; round-trip cost {RT*100:.2f}%.")
    say(f"Off-hours move M: median |M| {D.M.abs().median()*100:.2f}% (weeknights {D[D.kind=='weeknight'].M.abs().median()*100:.2f}%, weekends {D[D.kind!='weeknight'].M.abs().median()*100:.2f}%).\n")

    say("Next-session return (from 9:00 ET) vs the off-hours move: pooled slope (per 1% of M) and correlation, t by day clusters")
    for kind in ("weeknight", "weekend/holiday", "all"):
        G = D if kind == "all" else D[D.kind == kind]
        for col, lab in (("r10", "9->10"), ("r11", "9->11"), ("r16", "9->16")):
            g = G.dropna(subset=[col]); x, y = g.M.values, g[col].values
            b = np.polyfit(x, y, 1)[0]
            # cluster by day: regress day-demeaned to remove market moves
            gx = g.M - g.groupby("day").M.transform("mean"); gy = g[col] - g.groupby("day")[col].transform("mean")
            bd = (gx * gy).sum() / (gx ** 2).sum()
            prod = (gx * gy).groupby(g.day).sum(); tt = prod.mean() / prod.std() * sqrt(len(prod)) if len(prod) > 5 else np.nan
            say(f"  {kind:16s} {lab:6s} slope {b:+.3f} | vs same-day average: slope {bd:+.3f} (t {tt:+.2f})  n {len(g)}")

    say("\nShort at 9:00 ET after an off-hours RISE of at least x; per-trade return after costs (gross in brackets); excess = minus all stocks shorted at the same 9:00")
    for kind in ("weeknight", "weekend/holiday", "all"):
        G = D if kind == "all" else D[D.kind == kind]
        for x in (.01, .02, .03):
            for col, lab in (("r10", "exit 10:00"), ("r11", "exit 11:00"), ("r16", "exit 16:00")):
                g = G.dropna(subset=[col]); base = g.groupby("day")[col].mean()
                s = g[g.M >= x]
                if len(s) < 10: say(f"  {kind:16s} M>=+{x*100:.0f}% {lab}: only {len(s)}"); continue
                sr = -s[col] - RT; ex = -(s[col] - s.day.map(base))
                per_day = ex.groupby(s.day).mean(); tt = per_day.mean() / per_day.std() * sqrt(len(per_day)) if len(per_day) > 3 else np.nan
                say(f"  {kind:16s} M>=+{x*100:.0f}% {lab}: n {len(s):4d} on {s.day.nunique():3d} days  short {sr.mean()*100:+6.2f}% ({-s[col].mean()*100:+.2f}% gross)  wins {(sr>0).mean()*100:3.0f}%  excess {ex.mean()*100:+.2f}% t {tt:+.2f}")
    say("\nWeekends, entering Sunday 20:00 ET instead (short if Friday close -> Sunday 20:00 >= x), exit Monday 10:00")
    W = D.dropna(subset=["Msun", "rsun10"])
    for x in (.01, .02, .03):
        s = W[W.Msun >= x]
        if len(s) < 10: say(f"  M>=+{x*100:.0f}%: only {len(s)}"); continue
        sr = -s.rsun10 - RT; say(f"  M>=+{x*100:.0f}%: n {len(s)} on {s.day.nunique()} Mondays, short {sr.mean()*100:+.2f}% ({-s.rsun10.mean()*100:+.2f}% gross), wins {(sr>0).mean()*100:.0f}%")
    say(f"\nBaseline: short every stock perp 9:00->16:00 every session: {(-D.r16.dropna() - RT).mean()*100:+.2f}% per trade ({-D.r16.mean()*100:+.2f}% gross)")
    (HERE / "xyz_gap.txt").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
