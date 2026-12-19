"""Backtest of three strategies from a pasted suggestion (2026-12-19).
A  Hyperliquid cash-and-carry: buy spot (UBTC/UETH/USOL/HYPE) + equal 1x short perp; enter only when funding would repay the round-trip maker fees
   (~0.11%: spot 0.04% x2 + perp 0.015% x2) within ~12 h, i.e. last hour's funding >= 0.11%/12 = 0.0092% per hour (~80%/yr).
   Exits: (X1) last hour's funding < 0, (X2) last hour's funding < half the entry level. Also: always on; taker fees (0.23% round trip).
   +0.02% basis/slippage per round trip. Hyperliquid hourly funding (research/hl_data). Spot leg exists from: HYPE 2024-12, BTC/ETH 2025-03, SOL 2025-06 (approx.).
   Capital = spot + 1x perp margin = 2x notional.
B  Spot grid (fixed, and re-centered on the price after 7 days without a fill): post-only buys every g below, sells every g above (g = 1%, 2%), $250 per order on $10,000, start 50% coin / 50% cash; spot maker fee 0.04%.
   Binance 5-minute candles 2021-2026 (BTC, ETH, SOL) as the price; an order fills only if price trades THROUGH it. Compared with holding 50/50 and 100% coin.
C  RSI(2) dip buying: SPY, QQQ, GLD daily (Yahoo, research use), buy at the close when RSI(2) < 10 and close > 200-day average;
   exit at the close when close > 5-day average (Connors), or RSI(2) > 70. 0.02% per side; cash earns the T-bill rate (^IRX) while out. vs buy and hold.
    python research/paste_strats.py   -> research/paste_strats.txt"""
import json, pickle
from math import sqrt, log, floor
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).parent; OUT = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def part_a():
    say("A. Hyperliquid spot + 1x short perp (funding carry). % per year; 'on capital' = half of 'on notional'.")
    starts = {"HYPE": "2024-12-01", "BTC": "2025-03-01", "ETH": "2025-03-01", "SOL": "2025-06-01"}
    RTm, RTt, BAS = .0011, .0023, .0002
    thr = RTm / 12
    for c, st in starts.items():
        f = json.load(open(HERE / "hl_data" / f"{c}.json"))["funding"]
        s = pd.Series({pd.to_datetime(t, unit="ms").floor("h"): r for t, r, *_ in f}).sort_index()
        s = s[~s.index.duplicated()]; s = s[s.index >= st]
        r = s.to_numpy(); prev = np.r_[np.nan, r[:-1]]
        res = {}
        for nm, rule in (("always on (maker)", "on"), ("enter >= 0.0092%/h, exit < 0 (maker)", "x1"), ("enter >= 0.0092%/h, exit < half (maker)", "x2"),
                         ("enter >= 0.0092%/h, exit < 0 (taker fees)", "x1t")):
            pos = np.zeros(len(r)); cur = 0; trips = 0
            for i in range(len(r)):
                p = prev[i]
                if rule == "on": new = 1
                elif not np.isfinite(p): new = 0
                elif cur == 0: new = 1 if p >= thr else 0
                else: new = 0 if (p < 0 if rule in ("x1", "x1t") else p < thr / 2) else 1
                if new and not cur: trips += 1
                cur = new; pos[i] = cur
            cost = trips * ((RTt if rule == "x1t" else RTm) + BAS)
            earn = (pos * r).sum(); yrs = len(r) / 8760
            ser = pd.Series(pos * r, index=s.index)
            by = ser.groupby(ser.index.year).sum() / ser.groupby(ser.index.year).size() * 8760
            res[nm] = (earn - cost) / yrs
            say(f"  {c:4s} {nm:42s} on notional {(earn-cost)/yrs*100:+6.1f}%/yr (funding {earn/yrs*100:+.1f}, costs {cost/yrs*100:.1f}), on capital {(earn-cost)/yrs*50:+5.1f}%/yr,"
                f" in position {pos.mean()*100:3.0f}% of hours, {trips} round trips | by year (gross, notional): " + " ".join(f"{y} {v*100:+.1f}" for y, v in by.items()))
    say("  Also: always-on carry in the funding table above includes negative-funding hours (shorts pay longs).")


def part_b():
    say("\nB. Spot grid (5-minute candles, trade-through fills, maker 0.04%), $10,000, $250 per order, start 50/50.")
    for c in ("BTC", "ETH", "SOL"):
        k = np.array(json.load(open(HERE / "bn_data_5m" / f"{c}.json")))
        t = pd.to_datetime(k[:, 0], unit="ms"); o, h, l, cl = k[:, 1], k[:, 2], k[:, 3], k[:, 4]
        for g, rec in ((.01, False), (.02, False), (.01, True), (.02, True)):
            lg = log(1 + g); P0 = o[0]; last_fill = 0
            cash, coin = 5000.0, 5000.0 / P0; q = 250.0; fee = .0004
            a = 0   # anchor level index relative to P0
            lvl = lambda kk: P0 * (1 + g) ** kk
            buys = sells = 0; grid_pnl = 0.0
            eq = np.empty(len(o)); held = []   # stack of (buy level, coins) for matched profit
            for i in range(len(o)):
                if rec and i - last_fill > 7 * 288:      # re-center: no fill for 7 days -> grid moves to the current price
                    a = floor(log(cl[i] / P0) / lg); held = []; last_fill = i
                seq = ("d", "u") if cl[i] >= o[i] else ("u", "d")
                for side in seq:
                    if side == "d":
                        while l[i] < lvl(a - 1) and cash >= q:
                            p = lvl(a - 1); u = q * (1 - fee) / p; cash -= q; coin += u; a -= 1; buys += 1; held.append((a, u)); last_fill = i
                    else:
                        while h[i] > lvl(a + 1):
                            p = lvl(a + 1); u = held[-1][1] if held else q / p
                            if coin < u: break
                            coin -= u; cash += u * p * (1 - fee); a += 1; sells += 1; last_fill = i
                            if held: b = held.pop(); grid_pnl += u * (p - lvl(b[0])) - u * p * fee - q * fee
                eq[i] = cash + coin * cl[i]
            e = pd.Series(eq, index=t); hold5050 = 5000 + 5000 / P0 * pd.Series(cl, index=t); hold100 = 10000 / P0 * pd.Series(cl, index=t)
            def dd(x): return (x / x.cummax() - 1).min() * 100
            yrs = (t[-1] - t[0]).days / 365.25
            cagr = lambda x: ((x.iloc[-1] / 10000) ** (1 / yrs) - 1) * 100
            say(f"  {c} step {g*100:.0f}%{' re-centered' if rec else ' fixed      '}: grid {e.iloc[-1]/100-100:+7.0f}% total ({cagr(e):+.1f}%/yr, worst drop {dd(e):.0f}%), {buys:,} buys / {sells:,} sells, matched-trade profit ${grid_pnl:,.0f};"
                  f" 50/50 hold {hold5050.iloc[-1]/100-100:+.0f}% ({cagr(hold5050):+.1f}%/yr, {dd(hold5050):.0f}%); 100% coin {hold100.iloc[-1]/100-100:+.0f}% ({dd(hold100):.0f}%)")
            ye = e.resample("YE").last(); yh = hold5050.resample("YE").last()
            say("     by year, grid vs 50/50 hold: " + " ".join(f"{d.year} {(ye.iloc[j]/(ye.iloc[j-1] if j else 10000)-1)*100:+.0f}/{(yh.iloc[j]/(yh.iloc[j-1] if j else 10000)-1)*100:+.0f}" for j, d in enumerate(ye.index)))


def rsi2(c):
    d = c.diff(); up = d.clip(lower=0); dn = -d.clip(upper=0)
    au = up.ewm(alpha=.5, adjust=False).mean(); ad = dn.ewm(alpha=.5, adjust=False).mean()
    return 100 - 100 / (1 + au / ad)


def part_c():
    say("\nC. RSI(2) < 10 above the 200-day average, buy at the close; cash earns T-bills while out; 0.02% per side.")
    px = pickle.load(open(HERE / "methods_data" / "px.pkl", "rb")); C = px["Close"]
    irx = (C["^IRX"].ffill() / 100 / 252).fillna(0)
    for sym in ("SPY", "QQQ", "GLD"):
        c = C[sym].dropna(); r = c.pct_change().fillna(0); rs = rsi2(c); ma200 = c.rolling(200).mean(); ma5 = c.rolling(5).mean()
        cash = irx.reindex(c.index).fillna(0)
        for exit_nm in ("close > 5-day avg", "RSI(2) > 70"):
            inpos = np.zeros(len(c), bool); cur = False; trades = []; ent = None
            for i in range(200, len(c)):
                if not cur and rs.iloc[i] < 10 and c.iloc[i] > ma200.iloc[i]: cur = True; ent = i
                elif cur and ((c.iloc[i] > ma5.iloc[i]) if exit_nm.startswith("close") else rs.iloc[i] > 70):
                    cur = False; trades.append((c.iloc[i] / c.iloc[ent] - 1 - .0004, i - ent))
                inpos[i] = cur
            held = pd.Series(np.r_[False, inpos[:-1]], index=c.index)   # position decided at close i earns day i+1
            strat = np.where(held, r, cash); n_sw = np.abs(np.diff(held.astype(int))).sum()
            st = pd.Series(strat, index=c.index).iloc[200:]; st.iloc[:] = st.values; st -= 0  # costs below
            eq = (1 + st).cumprod() * (1 - .0002) ** n_sw; bh = (1 + r.iloc[200:]).cumprod()
            yrs = len(st) / 252; cg = lambda x: (x.iloc[-1] ** (1 / yrs) - 1) * 100; dd = lambda x: (x / x.cummax() - 1).min() * 100
            tr = np.array([x for x, _ in trades]); hd = np.mean([d for _, d in trades])
            half = st.index[len(st) // 2]
            h1 = (1 + st[:half]).prod() ** (252 / len(st[:half])) - 1; h2 = (1 + st[half:]).prod() ** (252 / len(st[half:])) - 1
            b1 = (1 + r.iloc[200:][:half]).prod() ** (252 / len(st[:half])) - 1; b2 = (1 + r.iloc[200:][half:]).prod() ** (252 / len(st[half:])) - 1
            say(f"  {sym} exit {exit_nm:17s}: {cg(eq):+5.1f}%/yr, worst drop {dd(eq):4.0f}% | buy & hold {cg(bh):+5.1f}%/yr, {dd(bh):4.0f}% | {len(tr)} trades, wins {(tr>0).mean()*100:.0f}%,"
                f" avg {tr.mean()*100:+.2f}%, {hd:.1f} days, invested {held.iloc[200:].mean()*100:.0f}% of days | halves {h1*100:+.1f}/{h2*100:+.1f} vs hold {b1*100:+.1f}/{b2*100:+.1f}"
                f" ({c.index[200].year}-{half.year}, {half.year}-{c.index[-1].year})")


if __name__ == "__main__":
    part_a(); part_b(); part_c()
    (HERE / "paste_strats.txt").write_text("\n".join(OUT) + "\n")
