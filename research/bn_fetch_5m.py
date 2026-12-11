"""5-minute Binance USD-M perp candles from the public archive, 2021-01 on, for 8 liquid coins.
Output: bn_data_5m/<COIN>.json = [[open_ms, open, high, low, close, quote_volume], ...]   python3 research/bn_fetch_5m.py"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from bn_fetch import BASE, MONTHS, rows, ms

OUT = Path(__file__).with_name("bn_data_5m")
COINS = "BTC ETH SOL DOGE XRP AVAX LINK LTC".split()


def month(args):
    sym, m = args
    return [[ms(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])]
            for r in rows(f"{BASE}/futures/um/monthly/klines/{sym}/5m/{sym}-5m-{m}.zip")]


def main():
    OUT.mkdir(exist_ok=True)
    months = [m for m in MONTHS if m >= "2021-01"]
    with ThreadPoolExecutor(12) as ex:
        for i, coin in enumerate(COINS, 1):
            if (OUT / f"{coin}.json").exists():
                continue
            data = sorted(x for part in ex.map(month, [(f"{coin}USDT", m) for m in months]) for x in part)
            (OUT / f"{coin}.json").write_text(json.dumps(data, separators=(",", ":")))
            print(f"{i}/{len(COINS)} {coin}: {len(data)} bars", flush=True)


if __name__ == "__main__":
    main()
