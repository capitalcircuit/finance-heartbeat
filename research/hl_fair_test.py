"""Fair test of long-term winners, step 2 (rules fixed first: ~/research-data/hl_fair/PRESET_RULES.txt).
    python3 research/hl_fair_test.py <folder from hl_fair_fetch.py>"""
import json, random, statistics as st, sys, time
from pathlib import Path
D = 86400000; now = time.time() * 1000; A = [json.loads(f.read_text()) | {"a": f.stem} for f in Path(sys.argv[1]).glob("0x*.json")]
def at(P, t):
    b = [p for p in P if p[0] <= t]; n = [p for p in P if p[0] > t]
    if not b: return 0.
    if not n: return b[-1][1]
    return b[-1][1] + (n[0][1] - b[-1][1]) * (t - b[-1][0]) / (n[0][0] - b[-1][0])
def good(P, T):
    P = [p for p in P if p[0] <= T] + [[T, at(P, T)]]; m = []; t = T
    while t - 30 * D >= P[0][0]: m.append(at(P, t) - at(P, t - 30 * D)); t -= 30 * D
    act = [x for x in m if abs(x) > 1000]; pk = dd = 0
    for _, v in P: pk = max(pk, v); dd = max(dd, pk - v)
    return len(act) >= 4 and sum(x > 0 for x in act) / len(act) >= .65 and dd <= .5 * pk
def wshare(z): return sum(r["w"] for r in z if r["o"] > 0) / sum(r["w"] for r in z)
def wmed(z):
    s = sorted(z, key=lambda r: r["o"]); h = sum(r["w"] for r in s) / 2; c = 0
    for r in s:
        c += r["w"]
        if c >= h: return r["o"]
def run(T, H):
    U = []
    for x in A:
        P = x["h"]
        if not P or P[0][0] > T - 182 * D or at(P, T) < 1e6: continue
        life = max(30, (now - P[0][0]) / D); U.append({"a": x["a"], "s": x["s"], "w": x["w"], "p": at(P, T), "o": at(P, T + H * D) - at(P, T), "g": good(P, T), "tv": x["pvlm"] / life})
    if not U: print("none"); return
    med = st.median(r["tv"] for r in U)
    for r in U: r["slow"] = r["tv"] < med
    sel = [r for r in U if r["g"] and r["slow"]]; oth = [r for r in U if not (r["g"] and r["slow"])]
    print(f"\ncutoff {time.strftime('%F', time.gmtime(T / 1000))}, next {H} days: up $1M+ then {len(U)} (by group {({k: sum(r['s'] == k for r in U) for k in ('A', 'B1', 'B2', 'B3')})})")
    for n, z in (("PICKED (steady + slow)", sel), ("everyone else", oth), ("steady, any speed", [r for r in U if r["g"]]), ("slow, any record", [r for r in U if r["slow"]]), ("ten biggest picked", sorted(sel, key=lambda r: -r["p"])[:10])):
        if z:
            act = [r for r in z if abs(r["o"]) > 1000]
            print(f"  {n}: n {len(z)}, still trading {len(act)}, up {wshare(z):.0%} weighted / {sum(r['o'] > 0 for r in z) / len(z):.0%} plain" + (f" ({wshare(act):.0%} of those trading)" if act else "") + f", median ${wmed(z) / 1e3:+,.0f}K, kept growing 10%+ {sum(r['o'] > .1 * r['p'] for r in z) / len(z):.0%}, lost half+ {sum(r['o'] < -.5 * r['p'] for r in z) / len(z):.0%}, total ${sum(r['o'] for r in z) / 1e6:+.1f}M")
    if sel and oth:
        d = wshare(sel) - wshare(oth); random.seed(3); k = 0; allr = sel + oth
        for _ in range(4000):
            random.shuffle(allr); k += wshare(allr[:len(sel)]) - wshare(allr[len(sel):]) >= d
        print(f"  difference {100 * d:+.0f} points, p {k / 4000:.3f}")
print("accounts", len(A)); run(now - 365 * D, 365); run(now - 365 * D, 182); run(now - 182 * D, 182)
