"""Hourly Hyperliquid candles (only the last ~5000 hours are served) for the top-30 coins picked by hl_fetch.py (research/hl_data/_top.json).
Output: hl_data_1h/<COIN>.json = [[open_ms, open, high, low, close, volume_usd], ...]. Uses hl_fetch's rate-limited post().
    python3 research/hl_fetch_1h.py"""
import json
import time
from pathlib import Path
from hl_fetch import post

OUT = Path(__file__).with_name("hl_data_1h")
H = 3600_000


def main():
    OUT.mkdir(exist_ok=True)
    meta = json.loads((Path(__file__).with_name("hl_data") / "_meta.json").read_text())
    top = [u["name"] for u in meta]   # every coin, delisted included (those delisted > 7 months ago come back empty)
    for i, coin in enumerate(top, 1):
        now = int(time.time() * 1000)   # the API only serves the most recent 5000 candles (~7 months of hours)
        d = post({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": now - 5000 * H, "endTime": now}}) or []
        rows = [[c["t"], float(c["o"]), float(c["h"]), float(c["l"]), float(c["c"]), float(c["v"]) * float(c["c"])] for c in d]
        if not d:
            continue
        rows = sorted({r[0]: r for r in rows}.values())
        (OUT / f"{coin}.json").write_text(json.dumps(rows, separators=(",", ":")))
        print(f"{i}/{len(top)} {coin}: {len(rows)} hours", flush=True)


if __name__ == "__main__":
    main()
