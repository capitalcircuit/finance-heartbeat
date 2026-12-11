"""Classic day-trading setups on 5-minute crypto perp bars (Binance archive, 8 liquid coins, 2021-2026), Hyperliquid costs.
One trade per coin per day per setup; flat by the end of the session. In-sample 2021-22, out-of-sample 2023-26.
Costs: market orders 0.045% fee + 0.02% slippage per side; limit (take-profit) exits 0.015%. If a bar touches the stop and
the target, the stop counts. Entries are at the CLOSE of the 5-minute bar that triggers (no peeking inside the bar).

Setups (FOLLOW = trade the breakout, stop at the other side of the range, exit at session end;
        FADE   = trade against the breakout, target the middle of the range, stop one range-width beyond, exit at end):
  ORB-US-15/30  : range = first 15/30 min after 9:30 New York; trade until 16:00 New York (weekdays)
  ORB-UTC-30/60 : range = first 30/60 min after 00:00 UTC; trade until 23:55 UTC
  ASIA          : range = 00:00-08:00 UTC; trigger 08:00-16:00 UTC; exit 20:00 UTC
  PDHL          : range = previous UTC day's high/low; trigger any time today; exit 23:55 UTC
  MOM-US        : sign of (yesterday 16:00 NY -> today 10:00 NY) -> hold 15:30-16:00 NY
  MOM-UTC       : sign of (00:00 -> 22:00 UTC) -> hold 22:00-24:00 UTC
    python3 research/daytrade.py
"""
import json
import math
import statistics as st
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).parent
NY = ZoneInfo("America/New_York")
M5 = 300_000
SPLIT = int(datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
TAKER = 0.00045 + 0.0002
MAKER = 0.00015


def load():
    coins = {}
    for f in (HERE / "bn_data_5m").glob("*.json"):
        rows = json.loads(f.read_text())
        coins[f.stem] = {r[0] // M5 * M5: (r[1], r[2], r[3], r[4]) for r in rows}
    return coins


def ms(d):
    return int(d.timestamp() * 1000)


def sessions(kind, first, last):
    """Yields (range_start, range_end, trade_end) in ms for each day."""
    day = first
    while day <= last:
        if kind.startswith("ORB-US") or kind == "MOM-US":
            if day.weekday() < 5:
                o = datetime(day.year, day.month, day.day, 9, 30, tzinfo=NY)
                n = int(kind.split("-")[-1]) if kind.startswith("ORB") else 0
                yield ms(o), ms(o + timedelta(minutes=n)), ms(datetime(day.year, day.month, day.day, 16, 0, tzinfo=NY))
        else:
            o = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
            if kind.startswith("ORB-UTC"):
                n = int(kind.split("-")[-1])
                yield ms(o), ms(o + timedelta(minutes=n)), ms(o + timedelta(hours=23, minutes=55))
            elif kind == "ASIA":
                yield ms(o), ms(o + timedelta(hours=8)), ms(o + timedelta(hours=20))
            elif kind == "PDHL":
                yield ms(o - timedelta(days=1)), ms(o), ms(o + timedelta(hours=23, minutes=55))
            elif kind == "MOM-UTC":
                yield ms(o), ms(o + timedelta(hours=22)), ms(o + timedelta(hours=23, minutes=55))
        day += timedelta(days=1)


def breakout(bars, rs, re, te, fade, trig_end=None):
    rng = [bars[t] for t in range(rs, re, M5) if t in bars]
    if len(rng) < (re - rs) // M5 * 0.9:
        return None
    hi, lo = max(b[1] for b in rng), min(b[2] for b in rng)
    if hi <= lo:
        return None
    w, mid = hi - lo, (hi + lo) / 2
    side = entry = stop = tgt = None
    t = re
    while t <= te:
        b = bars.get(t)
        if b:
            if side is None:
                if trig_end and t >= trig_end:
                    return None
                if b[3] > hi or b[3] < lo:
                    up = b[3] > hi
                    side = (1 if up else -1) * (-1 if fade else 1)
                    entry = b[3]
                    last = b
                    if fade:
                        tgt, stop = mid, (hi + w if up else lo - w)
                    else:
                        stop = lo if up else hi
            else:
                if (side == 1 and b[2] <= stop) or (side == -1 and b[1] >= stop):
                    return t, side * (stop / entry - 1) - 2 * TAKER
                if tgt is not None and ((side == 1 and b[1] >= tgt) or (side == -1 and b[2] <= tgt)):
                    return t, side * (tgt / entry - 1) - TAKER - MAKER
                last = b
        t += M5
    if side is None:
        return None
    return te, side * (last[3] / entry - 1) - 2 * TAKER


def momentum(bars, rs, re, te, kind):
    if kind == "MOM-US":
        a = bars.get(rs - 17 * 3600_000 - 30 * 60_000 - M5)      # ~16:00 NY the previous day (bar that closes at 16:00)
        b = bars.get(rs + 30 * 60_000 - M5)                      # bar closing at 10:00
        e0, e1 = bars.get(te - 30 * 60_000 - M5), bars.get(te - M5)  # 15:30 -> 16:00
    else:
        a, b = bars.get(rs), bars.get(re - M5)
        e0, e1 = bars.get(re - M5), bars.get(te)
    if not (a and b and e0 and e1):
        return None
    side = 1 if b[3] > (a[3] if kind == "MOM-US" else a[0]) else -1
    return te, side * (e1[3] / e0[3] - 1) - 2 * TAKER


def report(name, trades, ndays):
    out = []
    for lab, sel in (("in", lambda t: t < SPLIT), ("out", lambda t: t >= SPLIT)):
        r = [x for t, x in trades if sel(t)]
        if len(r) < 30:
            out.append(f"{lab}: n={len(r)}"); continue
        days = {}
        for t, x in trades:
            if sel(t): days.setdefault(t // 86400_000, []).append(x)
        dm = [st.mean(v) for v in days.values()]
        td = st.mean(dm) / (st.pstdev(dm) / math.sqrt(len(dm))) if st.pstdev(dm) else 0
        eq = 1.0
        for d in sorted(days):
            eq *= 1 + st.mean(days[d])     # equal-weight across the coins that traded that day, 1x
        yrs = len(days) / 365
        out.append(f"{lab}: n={len(r):5d} win {sum(x > 0 for x in r) / len(r) * 100:3.0f}% avg {st.mean(r) * 100:+.3f}% "
                   f"t {td:+5.1f} -> {(eq ** (1 / yrs) - 1) * 100 if yrs and eq > 0 else -100:+6.1f}%/yr")
    print(f"  {name:22s} " + " | ".join(out), flush=True)


def main():
    coins = load()
    first = datetime(2021, 1, 2); last = datetime(2026, 11, 29)
    print(f"{len(coins)} coins, 5-minute bars, {first:%Y-%m-%d} to {last:%Y-%m-%d}. Per-trade returns after costs; "
          f"'%/yr' = all coins equal weight, 1x, compounding by day.\n")
    n = 0
    for kind in ("ORB-US-15", "ORB-US-30", "ORB-UTC-30", "ORB-UTC-60", "ASIA", "PDHL"):
        for fade in (False, True):
            tr = []
            for c in coins.values():
                for rs, re, te in sessions(kind, first, last):
                    r = breakout(c, rs, re, te, fade, trig_end=(re + 8 * 3600_000) if kind == "ASIA" else None)
                    if r:
                        tr.append(r)
            report(f"{kind} {'FADE' if fade else 'FOLLOW'}", tr, 0); n += 1
    for kind in ("MOM-US", "MOM-UTC"):
        tr = []
        for c in coins.values():
            for rs, re, te in sessions(kind, first, last):
                r = momentum(c, rs, re, te, kind)
                if r:
                    tr.append(r)
        report(kind, tr, 0); n += 1
    print(f"\n{n} setups tested; ~{n * 0.05:.1f} could show |t| > 2 by luck in each period.")


if __name__ == "__main__":
    main()
