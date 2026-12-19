"""Tick data for limit-order (maker) backtests: Binance USD-M aggTrades (data.binance.vision, free), boiled down to 1-second bars.
Candles can't say whether a resting limit order would have filled; trades can. Each second keeps: open, high, low, close, buy volume
(taker buys = aggressors lifting asks), sell volume, trade count. A sell limit at P is filled in a second whose high > P (trades went
through it; '>=' would assume you were first in the queue).
Files are big (SOL ~115 MB a month zipped, mid alts 10-20 MB), so pick symbols and months.
Output: <out>/<SYM>-<YYYY-MM>.npz with s (unix second), o, h, l, c, bv, sv, n
    python research/bn_fetch_ticks.py <out folder> <YYYY-MM> <YYYY-MM> SYM [SYM ...]      e.g. ... 2026-09 2026-11 WIFUSDT SOLUSDT"""
import sys, io, zipfile, time, urllib.request, urllib.error
from pathlib import Path
import numpy as np, pandas as pd

B = "https://data.binance.vision/data/futures/um/monthly/aggTrades"


def months(a, b):
    return [p.strftime("%Y-%m") for p in pd.period_range(a, b, freq="M")]


def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script"}), timeout=300).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(5 * (i + 1))
        except Exception: time.sleep(5 * (i + 1))
    return None


def one(out, sym, m):
    f = out / f"{sym}-{m}.npz"
    if f.exists(): return "cached"
    b = get(f"{B}/{sym}/{sym}-aggTrades-{m}.zip")
    if not b: return "missing"
    z = zipfile.ZipFile(io.BytesIO(b)); raw = z.read(z.namelist()[0])
    head = raw[:200].decode(errors="ignore").split("\n")[0]
    df = pd.read_csv(io.BytesIO(raw), header=0 if head[:1].isalpha() else None,
                     names=["id", "price", "qty", "first", "last", "time", "buyer_maker"], usecols=[1, 2, 5, 6])
    t = df["time"].to_numpy()
    if t.max() > 1e14: t = t // 1000          # microseconds in some files
    s = t // 1000; px = df["price"].to_numpy(float); q = df["qty"].to_numpy(float) * px
    bm = df["buyer_maker"].astype(str).str.lower().isin(["true", "1"]).to_numpy()
    g = pd.DataFrame({"s": s, "p": px, "bv": np.where(bm, 0, q), "sv": np.where(bm, q, 0)}).groupby("s")
    o = g.p.first(); h = g.p.max(); l = g.p.min(); c = g.p.last(); bv = g.bv.sum(); sv = g.sv.sum(); n = g.size()
    np.savez_compressed(f, s=o.index.to_numpy(np.int64), o=o.to_numpy(np.float64), h=h.to_numpy(np.float64), l=l.to_numpy(np.float64),
                        c=c.to_numpy(np.float64), bv=bv.to_numpy(np.float32), sv=sv.to_numpy(np.float32), n=n.to_numpy(np.int32))
    return f"{len(df):,} trades -> {len(o):,} seconds, {len(b)/1e6:.0f} MB zip -> {f.stat().st_size/1e6:.1f} MB"


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for sym in sys.argv[4:]:
        for m in months(sys.argv[2], sys.argv[3]):
            t0 = time.time(); print(sym, m, one(out, sym, m), f"{time.time()-t0:.0f}s", flush=True)
