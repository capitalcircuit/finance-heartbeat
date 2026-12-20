"""Part B of leadlag.py redone with exact timing: a Binance hourly close belongs to the END of its hour (open time + 1 h).
Stock bar [HH:30, HH+1:30) vs crypto return over the next full hour that starts after the bar ends, and crypto hour that ENDS
before the stock bar starts vs that bar. Discovery < 2025 <= validation < 2026 <= holdout. Also: big-move version (|move| >= 2 sd)."""
import pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from screen_search import load
OUT = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)
names, T, O, H, L, C, V, FU = load(Path.home() / "pump-fade/data/binance")
END = pd.to_datetime(T, unit="ms", utc=True) + pd.Timedelta(hours=1)
ix = {s: i for i, s in enumerate(names)}
cser = {c: pd.Series(np.log(C[ix[c + "USDT"]].astype(float)), index=END) for c in ("BTC", "ETH", "SOL", "DOGE")}
S = pickle.load(open(Path.home() / "research-data/stocks_1h.pkl", "rb"))
D0, D1 = pd.Timestamp("2025-01-01", tz="UTC"), pd.Timestamp("2026-01-01", tz="UTC")
per = lambda t: np.where(t < D0, 0, np.where(t < D1, 1, 2))
def cc(x, y, p, m):
    return [np.corrcoef(x[m & (p == k)], y[m & (p == k)])[0, 1] if (m & (p == k)).sum() > 50 else np.nan for k in range(3)]
say("STOCK HOUR -> CRYPTO NEXT HOUR (starts at the first full hour after the bar ends: 30 min later)   corr disc/val/hold")
for st, df in S.items():
    b0 = df.index.tz_convert("UTC"); sr = np.log(df["Close"] / df["Open"]).values; e = b0 + pd.Timedelta(hours=1)
    s0 = e.ceil("h"); row = []
    for c, ser in cser.items():
        fwd = ser.reindex(s0 + pd.Timedelta(hours=1)).values - ser.reindex(s0).values
        m = np.isfinite(fwd) & np.isfinite(sr); row.append(f"{c}:" + "/".join(f"{x:+.3f}" for x in cc(sr, fwd, per(b0), m)))
    say(f"  {st:<5} " + "  ".join(row))
say("\nCRYPTO HOUR ENDING 30 MIN BEFORE THE STOCK BAR -> THAT STOCK BAR")
for st, df in S.items():
    b0 = df.index.tz_convert("UTC"); sr = np.log(df["Close"] / df["Open"]).values
    e = b0.floor("h"); row = []   # crypto hour [e-1h, e), e = bar start - 30 min
    for c, ser in cser.items():
        prev = ser.reindex(e).values - ser.reindex(e - pd.Timedelta(hours=1)).values
        m = np.isfinite(prev) & np.isfinite(sr); row.append(f"{c}:" + "/".join(f"{x:+.3f}" for x in cc(prev, sr, per(b0), m)))
    say(f"  {st:<5} " + "  ".join(row))
(Path(__file__).parent / "leadlag_b.txt").write_text("\n".join(OUT) + "\n")
