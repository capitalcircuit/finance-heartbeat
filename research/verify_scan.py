"""Checks bot/scan.py's technicals against straightforward pandas versions on the full history. Usage: verify_scan.py scan.json SYM ..."""
import json, sys
import numpy as np, pandas as pd, yfinance as yf
J = json.load(open(sys.argv[1])); R = {r[0]: dict(zip(J["cols"], r)) for r in J["rows"]}
spy = yf.download("SPY", period="2y", progress=False, auto_adjust=True, multi_level_index=False)["Close"]
bad = tot = 0
for s in sys.argv[2:]:
    d = yf.download(s, start=(pd.Timestamp.now() - pd.Timedelta(days=400)).strftime("%Y-%m-%d"), progress=False, auto_adjust=True, multi_level_index=False).dropna()
    d = d[d.index <= J["sess"]]
    o, h, l, c, v = d.Open, d.High, d.Low, d.Close, d.Volume
    p = c.iloc[-1]; w = lambda x, n: x.ewm(alpha=1 / n, adjust=False).mean()
    dc = c.diff().iloc[1:]; rsi = lambda n: 100 - 100 / (1 + w(dc.clip(lower=0), n).iloc[-1] / w(-dc.clip(upper=0), n).iloc[-1])
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1).iloc[1:]
    sma = lambda n: c.rolling(n).mean().iloc[-1]
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean(); sig = macd.ewm(span=9, adjust=False).mean()
    sd = c.iloc[-20:].std(ddof=0)
    e = {"t20": (p / sma(20) - 1) * 100, "t50": (p / sma(50) - 1) * 100, "t150": (p / sma(150) - 1) * 100, "t200": (p / sma(200) - 1) * 100, "rsi": rsi(14), "rsi2": rsi(2),
         "atr": w(tr, 14).iloc[-1], "w1": (p / c.iloc[-6] - 1) * 100, "m1": (p / c.iloc[-22] - 1) * 100, "m6": (p / c.iloc[-127] - 1) * 100, "y1": (p / c.iloc[-253] - 1) * 100,
         "hi": (p / h.iloc[-252:].max() - 1) * 100, "lo": (p / l.iloc[-252:].min() - 1) * 100, "mh": (macd - sig).iloc[-1] / p * 100,
         "bb": (p - (sma(20) - 2 * sd)) / (4 * sd) * 100, "sk": (p - l.iloc[-14:].min()) / (h.iloc[-14:].max() - l.iloc[-14:].min()) * 100,
         "rv": v.iloc[-1] / v.iloc[-21:-1].mean(), "b20": (p / h.iloc[-21:-1].max() - 1) * 100, "gap": (o.iloc[-1] / c.iloc[-2] - 1) * 100,
         "t9": (p / c.ewm(span=9, adjust=False).mean().iloc[-1] - 1) * 100, "sl200": (sma(200) / c.rolling(200).mean().iloc[-21] - 1) * 100, "t21": (p / c.ewm(span=21, adjust=False).mean().iloc[-1] - 1) * 100}
    r2 = pd.concat([c.pct_change(), spy.pct_change()], axis=1).dropna().iloc[-253:-1]; e["beta"] = r2.cov().iloc[0, 1] / r2.iloc[:, 1].var()
    for k, x in e.items():
        got = R[s].get(k); tot += 1
        if got is None or abs(got - x) > max(0.06, 0.012 * abs(x)):
            bad += 1; print(s, k, "scan", got, "check", round(float(x), 3))
print(f"{tot - bad}/{tot} match")
