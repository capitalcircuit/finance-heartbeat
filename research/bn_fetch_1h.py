"""Hourly Binance USD-M perp candles from the public archive, same 40 coins as bn_fetch.py (survivors AND collapses).
Output: bn_data_1h/<COIN>.json = [[open_ms, open, high, low, close, quote_volume], ...]   python3 research/bn_fetch_1h.py"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from bn_fetch import BASE, COINS, MONTHS, rows, ms

OUT = Path(__file__).with_name("bn_data_1h")


def month(args):
    sym, m = args
    return [[ms(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])]
            for r in rows(f"{BASE}/futures/um/monthly/klines/{sym}/1h/{sym}-1h-{m}.zip")]


def main():
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(12) as ex:
        for i, coin in enumerate(COINS, 1):
            data = sorted(x for part in ex.map(month, [(f"{coin}USDT", m) for m in MONTHS]) for x in part)
            (OUT / f"{coin}.json").write_text(json.dumps(data, separators=(",", ":")))
            print(f"{i}/{len(COINS)} {coin}: {len(data)} hours", flush=True)


if __name__ == "__main__":
    main()
