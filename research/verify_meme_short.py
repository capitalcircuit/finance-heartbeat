"""Independent plain-Python recomputation of one row of backtest_meme_short.py (up 20%+, target X%, optional stop, 7 days, no funding).
Usage: python research/verify_meme_short.py data_dir"""
import csv
import glob
import sys

H4 = 14_400_000
for target, stop in ((3, None), (5, None), (5, 20), (10, 20)):
    results = []
    for path in glob.glob(sys.argv[1] + "/hl4h_*.csv"):
        bars = {int(float(r[0])): [float(x) for x in r[1:]] for r in csv.reader(open(path))}
        busy_until, final = -1, max(bars)
        for t in sorted(bars):
            day = [bars.get(t - k * H4) for k in range(7)]
            if t < busy_until or None in day or t + H4 not in bars:
                continue
            if sum(b[3] * b[4] for b in day[:6]) < 1_000_000 or day[0][3] < 1.2 * day[6][3] * (1 - 1e-12):
                continue
            entry, stamps = bars[t + H4][0], [x for x in sorted(x for x in bars if t < x <= t + 60 * H4)][:42]
            for x in stamps:
                op, hi, lo, cl, _ = bars[x]
                if stop and hi >= entry * (1 + stop / 100):
                    exit_ = max(op, entry * (1 + stop / 100)); break
                if lo <= entry * (1 - target / 100):
                    exit_ = min(op, entry * (1 - target / 100)); break
            else:
                exit_ = cl
            results.append((entry - exit_) / entry - 0.001 - 0.001 * exit_ / entry)
            busy_until = x + H4
    n = len(results)
    print(f"target {target}%, stop {stop}: {n} trades, won {sum(r > 0 for r in results) / n * 100:.0f}%, avg {sum(results) / n * 100:+.2f}%, worst {min(results) * 100:+.0f}%")
