"""The closest things to 'guaranteed' profit on Hyperliquid, tested with real history.

1. Cross-exchange funding spread (no price risk): hold the SAME coin short on one venue and long on the other, collect the funding difference.
   Hyperliquid hourly funding (research/hl_data/<COIN>.json, 15 coins, May 2023 - Dec 2026) vs Binance USD-M funding (<klines folder>/<COIN>USDT.npz).
   Rules fixed in advance:  A always short Hyperliquid / long Binance;  B side = sign of the trailing 7-day funding spread, checked daily;
   C like B but only when the trailing 7-day spread is worth >= 10%/yr, else flat.
   Costs per switch: closing + opening two legs = 4 x (0.045% fee + 0.03% slippage); one open at the start. Returns are per $ of notional per leg;
   capital needed is about 2x notional at 1x per leg (each venue holds margin), so return on capital is about half.
2. HLP (Hyperliquid's own market-making vault, anyone can deposit): its daily account history from the public API, one request.
    python research/hl_arb.py <binance klines folder>   -> research/hl_arb.txt"""
import sys, json, urllib.request
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).parent; OUT = []
SW = 4 * (.00045 + .0003)


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)


def spread_test(bn):
    rows = []
    for f in sorted((HERE / "hl_data").glob("*.json")):
        if ".daily" in f.name: continue
        c = f.stem; z = Path(bn) / f"{c}USDT.npz"
        if not z.exists(): z = Path(bn) / f"1000{c}USDT.npz"
        if not z.exists(): say(f"  {c}: no Binance perp"); continue
        hl = json.load(open(f))["funding"]
        h = pd.Series({int(t // 3_600_000): r for t, r, *_ in hl}).sort_index()
        bf = np.load(z)["f"]; b = pd.Series({int(t // 3_600_000): r for t, r in bf}).groupby(level=0).sum().sort_index()
        if "1000" in z.stem: pass   # funding rate is per contract value, the multiplier does not change it
        lo, hi = max(h.index[0], b.index[0]), min(h.index[-1], b.index[-1])
        idx = np.arange(lo, hi + 1)
        H = h.reindex(idx).fillna(0).to_numpy(); B = b.reindex(idx).fillna(0).to_numpy()
        sp = H - B                                    # short HL / long BN earns this each hour
        t = pd.to_datetime(idx * 3_600_000, unit="ms")
        tr7 = pd.Series(sp).rolling(168, min_periods=168).sum().to_numpy()   # trailing 7-day spread
        for rule in "ABC":
            pos = np.zeros(len(sp)); cur = 0; cost = np.zeros(len(sp)); first = True
            for i in range(len(sp)):
                if i % 24 == 0:
                    if rule == "A": new = 1
                    elif not np.isfinite(tr7[i]): new = 0
                    elif rule == "B": new = 1 if tr7[i] > 0 else -1
                    else: new = (1 if tr7[i] > 0 else -1) if abs(tr7[i]) * 365 / 7 >= .10 else 0
                    if new != cur:
                        cost[i] = (SW / 2 if (cur == 0 or new == 0) else SW); cur = new
                pos[i] = cur
            pnl = np.r_[0, pos[:-1]] * sp - cost      # position set at hour i earns from hour i+1
            s = pd.Series(pnl, index=t)
            for y, g in s.groupby(s.index.year):
                rows.append(dict(coin=c, rule=rule, year=y, ret=g.sum() * 365 * 24 / len(g), switches=int((cost[(t.year == y)] > 0).sum()),
                                 in_mkt=(np.r_[0, pos[:-1]][t.year == y] != 0).mean()))
            rows.append(dict(coin=c, rule=rule, year="all", ret=s.sum() * 365 * 24 / len(s), switches=int((cost > 0).sum()), in_mkt=(pos != 0).mean(),
                             worst_month=s.resample("ME").sum().min(), months_up=(s.resample("ME").sum() > 0).mean()))
    D = pd.DataFrame(rows)
    say("1. Cross-exchange funding spread, % of notional per year (after switch costs), by coin and rule")
    for rule, nm in (("A", "always short HL / long Binance"), ("B", "side by trailing 7-day spread"), ("C", "B, only when spread >= 10%/yr")):
        say(f"\n  Rule {rule}: {nm}")
        al = D[(D.rule == rule) & (D.year == "all")].set_index("coin")
        yrs = sorted(y for y in D.year.unique() if y != "all")
        say(f"  {'coin':9s} " + " ".join(f"{y:>7}" for y in yrs) + "     all  months up  worst month  switches  in market")
        for c in al.index:
            g = D[(D.rule == rule) & (D.coin == c)].set_index("year")
            say(f"  {c:9s} " + " ".join(f"{g.ret.get(y, np.nan)*100:+7.1f}" for y in yrs) +
                f"  {al.ret[c]*100:+6.1f}  {al.months_up[c]*100:8.0f}%  {al.worst_month[c]*100:+10.2f}%  {al.switches[c]:8d}  {al.in_mkt[c]*100:8.0f}%")
        say(f"  {'average':9s} " + " ".join(f"{D[(D.rule == rule) & (D.year == y)].ret.mean()*100:+7.1f}" for y in yrs) + f"  {al.ret.mean()*100:+6.1f}")


def hlp():
    say("\n2. HLP vault (public API, vaultDetails)")
    body = json.dumps({"type": "vaultDetails", "vaultAddress": "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303"}).encode()
    d = json.loads(urllib.request.urlopen(urllib.request.Request("https://api.hyperliquid.xyz/info", data=body, headers={"Content-Type": "application/json"}), timeout=30).read())
    say(f"  name: {d.get('name')}; apr field: {d.get('apr')}")
    port = dict(d.get("portfolio", []))
    at = port.get("allTime") or {}
    av = pd.Series({pd.to_datetime(t, unit="ms"): float(v) for t, v in at.get("accountValueHistory", [])}).sort_index()
    pn = pd.Series({pd.to_datetime(t, unit="ms"): float(v) for t, v in at.get("pnlHistory", [])}).sort_index()
    if len(av) < 10: say("  no history returned"); return
    # return per period = change in cumulative pnl / account value at the start (deposits/withdrawals don't count as return)
    df = pd.DataFrame({"av": av, "pnl": pn}).dropna(); df = df[df.av > 1e6]
    r = (df.pnl.diff() / df.av.shift()).dropna()
    say(f"  history {df.index[0].date()} - {df.index[-1].date()}, {len(df)} points (spacing ~{(df.index[-1]-df.index[0]).days/len(df):.1f} days); account value now ${df.av.iloc[-1]/1e6:,.0f}M")
    eq = (1 + r).cumprod(); dd = (eq / eq.cummax() - 1)
    for y, g in r.groupby(r.index.year):
        say(f"  {y}: {((1+g).prod()-1)*100:+6.1f}%  periods down {(g<0).mean()*100:3.0f}%  worst period {g.min()*100:+.2f}% ({g.idxmin().date()})")
    say(f"  whole history: {(eq.iloc[-1]-1)*100:+.1f}% total, worst drawdown {dd.min()*100:.1f}% (to {dd.idxmin().date()})")
    worst = r.nsmallest(5); say("  5 worst periods: " + ", ".join(f"{t.date()} {v*100:+.2f}%" for t, v in worst.items()))


if __name__ == "__main__":
    spread_test(sys.argv[1])
    try: hlp()
    except Exception as e: say(f"  HLP request failed: {e}")
    (HERE / "hl_arb.txt").write_text("\n".join(OUT) + "\n")
