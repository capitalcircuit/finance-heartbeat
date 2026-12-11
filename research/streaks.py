"""Rebound after a streak of same-color candles, with filters. Perps (Binance archive), Hyperliquid costs.

Event: the last N candles all green (close > open) -> SHORT at that close (bet on a pullback); all red -> LONG.
Hold 1 or 3 candles, exit at the close (market orders both ways).
Costs per round trip: BTC/ETH 0.13%, other coins 0.25% (taker 0.045% + slippage, both sides). One trade per coin at a time.
Timeframes: 5m, 15m (8 coins, 2021-26, from 5-minute data); 1h, 4h, 1d (40 coins, 2020-26, from hourly data).
Filters (each alone): none | trend-with (fade green only below the 200-candle average, red only above) |
  trend-against (fade green only above it, red only below) | big (streak move > 2x a typical N-candle move) |
  climax (last candle volume > 2x the 50-candle average) | rsi (RSI14 > 70 after green, < 30 after red) |
  funding (hourly+ only: fade green only if the latest funding > 0.01%/8h, red only if < 0).
Gate: a combination "wins" in-sample (before 2023) if its net average > 0 with t (by day) > 2. Then: how many of those
in-sample winners are still net positive with t > 2 out-of-sample (2023 on)?
    python3 research/streaks.py
"""
import json
import math
import statistics as st
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
SPLIT = int(datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
BIG = {"BTC", "ETH"}
FILTERS = ("none", "trend-with", "trend-against", "big", "climax", "rsi", "funding")


def agg(rows, tf_ms):
    out = {}
    for t, o, h, l, c, v in rows:
        k = t // tf_ms * tf_ms
        a = out.get(k)
        if a is None:
            out[k] = [k, o, h, l, c, v]
        else:
            a[2] = max(a[2], h); a[3] = min(a[3], l); a[4] = c; a[5] += v
    return [out[k] for k in sorted(out)]


def load(tf):
    src, base = (("bn_data_5m", 300_000) if tf in ("5m", "15m") else ("bn_data_1h", 3600_000))
    tf_ms = {"5m": 300_000, "15m": 900_000, "1h": 3600_000, "4h": 14400_000, "1d": 86400_000}[tf]
    coins = {}
    for f in (HERE / src).glob("*.json"):
        rows = json.loads(f.read_text())
        bars = rows if tf_ms == base else agg(rows, tf_ms)
        fund = []
        ff = HERE / "bn_data" / f.name
        if ff.exists():
            fund = sorted(json.loads(ff.read_text())["funding"])
        coins[f.stem] = (bars, fund)
    return coins


def events(bars, fund, N, coin, tf_ms):
    """Yields (time, side, ret1, ret3, filter flags) for each streak event (non-overlapping per coin)."""
    n = len(bars)
    o = [b[1] for b in bars]; c = [b[4] for b in bars]; v = [b[5] for b in bars]; t = [b[0] for b in bars]
    # running helpers
    cs = [0.0]
    for x in c:
        cs.append(cs[-1] + x)
    vs = [0.0]
    for x in v:
        vs.append(vs[-1] + x)
    ar = [0.0] + [abs(c[i] / c[i - 1] - 1) for i in range(1, n)]
    ars = [0.0]
    for x in ar:
        ars.append(ars[-1] + x)
    # RSI14 (Wilder)
    rsi = [50.0] * n
    g = l_ = 0.0
    for i in range(1, n):
        d = c[i] - c[i - 1]
        up, dn = max(d, 0), max(-d, 0)
        if i <= 14:
            g += up / 14; l_ += dn / 14
        else:
            g = (g * 13 + up) / 14; l_ = (l_ * 13 + dn) / 14
        rsi[i] = 100 - 100 / (1 + g / l_) if l_ > 0 else 100.0
    fi, fnow = 0, 0.0
    nxt = 0
    for i in range(201, n - 3):
        while fi < len(fund) and fund[fi][0] <= t[i] + tf_ms:   # funding known by the close of bar i
            fnow = fund[fi][1]; fi += 1
        if i < nxt:
            continue
        if t[i + 3] - t[i] != 3 * tf_ms or t[i] - t[i - N] != N * tf_ms:
            continue
        greens = all(c[j] > o[j] for j in range(i - N + 1, i + 1))
        reds = all(c[j] < o[j] for j in range(i - N + 1, i + 1))
        if not (greens or reds):
            continue
        side = -1 if greens else 1
        ma200 = (cs[i + 1] - cs[i - 199]) / 200
        move = abs(c[i] / c[i - N] - 1)
        typical = (ars[i + 1] - ars[i - 199]) / 200 * math.sqrt(N)    # average 1-bar move scaled to N bars
        vavg = (vs[i] - vs[i - 50]) / 50
        flags = {
            "none": True,
            "trend-with": (c[i] < ma200) if greens else (c[i] > ma200),
            "trend-against": (c[i] > ma200) if greens else (c[i] < ma200),
            "big": move > 2 * typical,
            "climax": vavg > 0 and v[i] > 2 * vavg,
            "rsi": (rsi[i] > 70) if greens else (rsi[i] < 30),
            "funding": (fnow > 0.0001) if greens else (fnow < 0),
        }
        r1 = side * (c[i + 1] / c[i] - 1)
        r3 = side * (c[i + 3] / c[i] - 1)
        yield t[i], r1, r3, flags, c[i + 1] != c[i] and ((c[i + 1] < c[i]) if greens else (c[i + 1] > c[i]))
        nxt = i + 1


def tstat(trades):
    days = {}
    for t, x in trades:
        days.setdefault(t // 86400_000, []).append(x)
    dm = [st.mean(v) for v in days.values()]
    return st.mean(dm) / (st.pstdev(dm) / math.sqrt(len(dm))) if len(dm) > 2 and st.pstdev(dm) else 0.0


def main():
    combos = []   # (tf, N, filter, hold, in_avg, in_t, out_avg, out_t, n_in, n_out)
    for tf in ("5m", "15m", "1h", "4h", "1d"):
        coins = load(tf)
        tf_ms = {"5m": 300_000, "15m": 900_000, "1h": 3600_000, "4h": 14400_000, "1d": 86400_000}[tf]
        print(f"=== {tf}: {len(coins)} coins ===", flush=True)
        for N in (3, 4, 5, 6, 7):
            ev = {f: {1: [], 3: []} for f in FILTERS}
            rebound = []
            for name, (bars, fund) in coins.items():
                cost = 0.0013 if name in BIG else 0.0025
                for t, r1, r3, flags, flip in events(bars, fund, N, name, tf_ms):
                    rebound.append(flip)
                    for f in FILTERS:
                        if flags[f] and (f != "funding" or tf not in ("5m", "15m")):
                            ev[f][1].append((t, r1 - cost, r1))
                            ev[f][3].append((t, r3 - cost, r3))
            base = ev["none"][1]
            if not base:
                continue
            gross1 = st.mean(g for _, _, g in base)
            print(f"  {N} in a row: {len(base):6d} events, next candle flips {sum(rebound) / len(rebound) * 100:4.1f}% of the time, "
                  f"avg next-candle move toward a rebound {gross1 * 100:+.3f}% (before costs)", flush=True)
            for f in FILTERS:
                for h in (1, 3):
                    tr = ev[f][h]
                    a = [(t, x) for t, x, _ in tr if t < SPLIT]; b = [(t, x) for t, x, _ in tr if t >= SPLIT]
                    if len(a) < 30 or len(b) < 30:
                        continue
                    combos.append((tf, N, f, h, st.mean(x for _, x in a), tstat(a), st.mean(x for _, x in b), tstat(b), len(a), len(b),
                                   st.mean(g for t, _, g in tr if t >= SPLIT)))
    print(f"\n{len(combos)} combinations with >= 30 trades in each period.")
    win_in = [c for c in combos if c[4] > 0 and c[5] > 2]
    win_both = [c for c in win_in if c[6] > 0 and c[7] > 2]
    print(f"In-sample winners (net > 0, t > 2): {len(win_in)} (luck alone would give ~{len(combos) * 0.025:.0f})")
    print(f"...still winning out-of-sample (net > 0, t > 2): {len(win_both)}")
    for c in sorted(win_in, key=lambda c: -c[7]):
        print(f"  {c[0]:3s} {c[1]} in a row, filter {c[2]:13s} hold {c[3]}: in {c[4] * 100:+.3f}%/trade (t {c[5]:+.1f}, n {c[8]}) | "
              f"out {c[6] * 100:+.3f}%/trade (t {c[7]:+.1f}, n {c[9]})")
    print("\nBest 10 out-of-sample by net per trade (for reference, whatever their in-sample result):")
    for c in sorted(combos, key=lambda c: -c[6])[:10]:
        print(f"  {c[0]:3s} {c[1]} in a row, filter {c[2]:13s} hold {c[3]}: out {c[6] * 100:+.3f}%/trade gross {c[10] * 100:+.3f}% (t {c[7]:+.1f}, n {c[9]}) | "
              f"in {c[4] * 100:+.3f}% (t {c[5]:+.1f})")


if __name__ == "__main__":
    main()
