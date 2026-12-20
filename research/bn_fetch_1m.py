"""Binance USDT-M perps 1-minute klines from data.binance.vision (public monthly zips, no key) -> ~/research-data/bn_1m/<SYM>.npz
k = [open_time_ms, open, high, low, close, quote_volume, taker_buy_quote_volume] (float64). Missing months (not listed yet) are skipped.
    python research/bn_fetch_1m.py symbols.txt 2025-01 2026-10"""
import io, sys, time, zipfile, urllib.request
from pathlib import Path
import numpy as np, pandas as pd

OUT = Path.home() / "research-data/bn_1m"; OUT.mkdir(parents=True, exist_ok=True)
syms = [s.strip() for s in open(sys.argv[1]) if s.strip()]
y0, m0 = map(int, sys.argv[2].split("-")); y1, m1 = map(int, sys.argv[3].split("-"))
months = []
y, m = y0, m0
while (y, m) <= (y1, m1):
    months.append(f"{y}-{m:02d}"); m += 1
    if m == 13: y, m = y + 1, 1
for s in syms:
    f = OUT / f"{s}.npz"
    if f.exists(): continue
    parts = []
    for mo in months:
        url = f"https://data.binance.vision/data/futures/um/monthly/klines/{s}/1m/{s}-1m-{mo}.zip"
        for attempt in range(3):
            try:
                raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script"}), timeout=60).read(); break
            except urllib.error.HTTPError as e:
                raw = None
                if e.code == 404: break
                time.sleep(3)
            except Exception:
                raw = None; time.sleep(3)
        time.sleep(.25)
        if not raw: continue
        z = zipfile.ZipFile(io.BytesIO(raw)); d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None, usecols=[0, 1, 2, 3, 4, 7, 10])
        d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)   # some files have a header row
        a = d.values
        if len(a) and a[0, 0] > 1e14: a[:, 0] //= 1000   # some files are in microseconds
        parts.append(a)
    if parts:
        k = np.concatenate(parts); k = k[np.argsort(k[:, 0])]
        np.savez_compressed(f, k=k)
        print(s, len(k), flush=True)
    else:
        print(s, "none", flush=True)
