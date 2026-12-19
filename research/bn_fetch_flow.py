"""Positioning and order-flow history for Binance USDT perps (data.binance.vision, public archive), Dec 2023 - Nov 2026.
For each symbol already in <klines folder> (the 904 perps used by the other crypto tests):
  - monthly 1h klines -> taker-buy quote volume and trade count per hour
  - monthly 1h premiumIndexKlines -> perp premium over the index (basis), hourly close
  - daily metrics (5-minute snapshots) ONLY for days the coin is in the test universe ($5M+ 30d volume, 21+ days) plus 10 days before:
    open interest (contracts, $) first/last of the day, and daily means of the top-trader long/short ratios (by accounts, by position),
    the all-accounts long/short ratio and the taker buy/sell volume ratio.
Output: <out>/<SYM>.npz with h (hourly: ts, taker_buy_quote, trades, premium) and m (daily: day_ts, oi_first, oi_last, oiv_last, top_acc, top_pos, all_acc, taker_ratio, n_snapshots).
    python research/bn_fetch_flow.py <klines folder> <out folder>"""
import sys, io, zipfile, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

B = "https://data.binance.vision/"
M = [f"{y}-{m:02d}" for y in range(2023, 2027) for m in range(1, 13) if "2023-12" <= f"{y}-{m:02d}" <= "2026-11"]


def get(u, n=4):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script"}), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 * (i + 1))
        except Exception: time.sleep(2 * (i + 1))
    return None


def rows(b):
    z = zipfile.ZipFile(io.BytesIO(b)); t = z.read(z.namelist()[0]).decode().splitlines()
    return [l.split(",") for l in t if l[:1].isdigit()]


def days_needed(k):
    t = k[:, 0]; d = (t // 86_400_000).astype(int); qv = k[:, 5]
    ud = np.unique(d); vol = np.array([qv[d == x].sum() for x in ud])
    v30 = np.array([vol[max(0, i - 29):i + 1].mean() if i >= 19 else 0 for i in range(len(ud))])
    ok = (v30 >= 5e6) & (np.arange(len(ud)) >= 21)
    need = set()
    for i in np.flatnonzero(ok): need.update(ud[max(0, i - 10):i + 1].tolist())
    return sorted(need)


def one(args):
    f, out = args; s = f.stem; o = out / f"{s}.npz"
    if o.exists(): return 0
    try:
        k = np.load(f)["k"]; k = k[np.argsort(k[:, 0])]
        Hr = {}
        for m in M:
            b = get(f"{B}data/futures/um/monthly/klines/{s}/1h/{s}-1h-{m}.zip")
            if b:
                for r in rows(b): Hr.setdefault(float(r[0]), [np.nan, np.nan, np.nan])[:2] = [float(r[10]), float(r[8])]
            b = get(f"{B}data/futures/um/monthly/premiumIndexKlines/{s}/1h/{s}-1h-{m}.zip")
            if b:
                for r in rows(b): Hr.setdefault(float(r[0]), [np.nan, np.nan, np.nan])[2] = float(r[4])
        def md(dd):
            day = time.strftime("%Y-%m-%d", time.gmtime(dd * 86400))
            b = get(f"{B}data/futures/um/daily/metrics/{s}/{s}-metrics-{day}.zip")
            if not b: return None
            rr = rows_metrics(b)
            if not rr: return None
            a = np.array([[float(x) if x else np.nan for x in r[2:8]] for r in rr])
            return [dd * 86_400_000, a[0, 0], a[-1, 0], a[-1, 1], *np.nanmean(a[:, 2:6], 0), len(a)]
        with ThreadPoolExecutor(4) as ix:
            Md = [r for r in ix.map(md, days_needed(k)) if r]
        h = np.array([[t, *v] for t, v in sorted(Hr.items())]) if Hr else np.zeros((0, 4))
        np.savez_compressed(o, h=h, m=np.array(Md) if Md else np.zeros((0, 9)))
        return len(Md)
    except Exception as e:
        print("skip", s, str(e)[:100], flush=True); return 0


def rows_metrics(b):
    z = zipfile.ZipFile(io.BytesIO(b)); t = z.read(z.namelist()[0]).decode().splitlines()
    return [l.split(",") for l in t[1:] if l[:2] == "20"]


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    fs = sorted(src.glob("*.npz")); t0 = time.time(); tot = 0
    with ThreadPoolExecutor(16) as ex:
        for i, n in enumerate(ex.map(one, [(f, out) for f in fs])):
            tot += n
            if i % 25 == 0: print(f"{i}/{len(fs)} symbols, {tot} metric days, {time.time()-t0:.0f}s", flush=True)
    print("done", len(list(out.glob("*.npz"))), "files", tot, "metric days")
