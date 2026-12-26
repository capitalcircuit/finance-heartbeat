"""Known-answer checks for engine.py.   PYTHONPATH=~/research-data/pylib python3 research/hlbt/test_engine.py"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from engine import *
ix = pd.date_range("2024-01-01", periods=10); f = lambda v: pd.DataFrame(v, index=ix, dtype=float); near = lambda a, b: abs(a - b) < 1e-9 or sys.exit(f"FAILED {a} != {b}")
flat = {"A": [100.] * 10, "B": [50.] * 10}; X = {"o": f(flat), "c": f(flat), "f": f({"A": [0.] * 10, "B": [0.] * 10}), "fn": f({"A": [24.] * 10, "B": [24.] * 10})}; S0 = ix[0]
W = {ix[1]: pd.Series({"A": .5, "B": -.5})}
r = daily(X, W, cost=.001, start=S0); near((1 + r["s"].net).prod(), .999)                                    # flat prices: only the entry cost, 1x traded
r = daily({**X, "f": f({"A": [.01] * 10, "B": [.01] * 10})}, {ix[1]: pd.Series({"A": 1.})}, cost=0, start=S0); near((1 + r["s"].net).prod(), 1 - .01 * 8)     # a long pays positive funding on its position each day
r = daily({**X, "f": f({"A": [.01] * 10, "B": [.01] * 10})}, {ix[1]: pd.Series({"A": -1.})}, cost=0, start=S0); near((1 + r["s"].net).prod(), 1 + .01 * 8)    # a short receives it
up = f({"A": [100., 100, 100, 110, 121, 121, 121, 121, 121, 121], "B": [50.] * 10}); X2 = {**X, "o": up, "c": up.shift(-1).ffill()}
r = daily(X2, W, cost=0, start=S0); near((1 + r["s"].net).prod(), 1 + .5 * .21)                                # decided on day 1's close, in at day 2's open (100), A +21%
r = daily(X2, W, cost=0, delay=1, start=S0); near((1 + r["s"].net).prod(), 1 + .5 * .10)                       # a day later: in at 110
dead = up.copy(); dead.loc[ix[5]:, "A"] = np.nan; c = X2["c"].copy(); c.loc[ix[4], "A"] = 60.5; c.loc[ix[5]:, "A"] = np.nan
r = daily({**X2, "o": dead, "c": c}, W, cost=0, start=S0); near((1 + r["s"].net).prod(), 1 + .5 * (60.5 / 100 - 1)); assert len(r["t"]) == 1      # delisted: out at the last close
def z(rows): return {"A": (1000, np.array([[*q, 1.] for q in rows], float))}
B = z([[100, 101, 99, 100]] * 2 + [[100, 109, 94, 100]] + [[100, 101, 99, 100]] * 5); k = dict(tp=.05, sl=.08, cost=0, slots=1)
near(events(B, {"A": pd.Series(dtype=float)}, [(1001, "A", -1)], **k)["t"]["net"][0], -.08 + BASEF)                # target and stop in one hour: the stop counts
B = z([[100, 101, 99, 100]] * 3 + [[120, 121, 119, 120]] + [[100, 101, 99, 100]] * 5); near(events(B, {"A": pd.Series(dtype=float)}, [(1001, "A", -1)], **k)["t"]["net"][0], -.20 + 2 * BASEF)   # gap past the stop: out at the open
B = z([[100, 101, 99, 100]] * 3 + [[100, 101, 94, 96]] + [[100, 101, 99, 100]] * 5); r = events(B, {"A": pd.Series(dtype=float)}, [(1001, "A", -1)], tp=.05, sl=.08, cost=.001, slots=1); near(r["t"]["net"][0], .05 - .001 - .00095 + 2 * BASEF)
r = events(B, {"A": pd.Series(dtype=float)}, [(1000, "A", 1)], hold=2, cost=0, slots=1); assert r["t"]["b"][0] - r["t"]["a"][0] == 2
print("all checks passed")
