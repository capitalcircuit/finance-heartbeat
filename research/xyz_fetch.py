"""Hyperliquid HIP-3 'xyz' markets (stocks, ETFs, indexes, FX, commodities): hourly candles (last 5000 h) and full hourly
funding history (with premium = perp vs oracle, the real asset's price) for every market trading >= $5M/day.
Output: xyz_data/<NAME>.json {"candles": [[t,o,h,l,c,vol_usd]], "funding": [[t, rate, premium]]}   python3 research/xyz_fetch.py"""
import json
import time
from pathlib import Path
from hl_fetch import post

OUT = Path(__file__).with_name("xyz_data")
H = 3600_000


def main():
    OUT.mkdir(exist_ok=True)
    meta, ctx = post({"type": "metaAndAssetCtxs", "dex": "xyz"})
    mk = [(u["name"], float(c["dayNtlVlm"])) for u, c in zip(meta["universe"], ctx) if not u.get("isDelisted")]
    mk = [n for n, v in sorted(mk, key=lambda x: -x[1]) if v >= 5e6]
    (OUT / "_meta.json").write_text(json.dumps({"universe": meta["universe"], "picked": mk}))
    print(f"{len(mk)} markets >= $5M/day", flush=True)
    now = int(time.time() * 1000)
    for i, n in enumerate(mk, 1):          # candles first (one call each)
        d = post({"type": "candleSnapshot", "req": {"coin": n, "interval": "1h", "startTime": now - 5000 * H, "endTime": now}}) or []
        f = OUT / f"{n.split(':')[1]}.json"
        old = json.loads(f.read_text()) if f.exists() else {"funding": []}
        old["candles"] = [[c["t"], float(c["o"]), float(c["h"]), float(c["l"]), float(c["c"]), float(c["v"]) * float(c["c"])] for c in d]
        f.write_text(json.dumps(old, separators=(",", ":")))
    print("candles done", flush=True)
    for i, n in enumerate(mk, 1):
        f = OUT / f"{n.split(':')[1]}.json"
        d = json.loads(f.read_text())
        fund = d.get("funding", [])
        t = fund[-1][0] + 1 if fund else 1735689600000   # 2025-01-01; HIP-3 history starts later
        while t < now - H:
            rows = post({"type": "fundingHistory", "coin": n, "startTime": t})
            if not rows:
                break
            fund += [[r["time"], float(r["fundingRate"]), float(r["premium"])] for r in rows]
            t = rows[-1]["time"] + 1
            if len(rows) < 500:
                break
        d["funding"] = fund
        f.write_text(json.dumps(d, separators=(",", ":")))
        print(f"{i}/{len(mk)} {n}: {len(d['candles'])} hours of candles, {len(fund)} funding hours", flush=True)


if __name__ == "__main__":
    main()
