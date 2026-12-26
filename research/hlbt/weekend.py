"""Trying to break the weekend fade on stock perps: entry hour, exit hour, other weekdays as placebo, one market per stock, best weekends removed.  PYTHONPATH=~/research-data/pylib python3 -W ignore research/hlbt/weekend.py"""
from structural import *
CR = {"XMR", "HYPE", "BTC", "ETH", "SOL", "XRP", "ZEC", "PUMP", "DOGE", "BNB", "SUI", "LIT", "FARTCOIN", "ENA", "ADA", "LINK"}; tick = lambda c: c.split(":")[1]
def weekly(day=6, back=2, q=.01, stock=True, uniq=True, cost=TAKER):
    """one row per trade: decide at the close of `day`, trade the next day open -> close"""
    out = []
    for i, d in enumerate(ix[:-1]):
        if d.dayofweek != day or d < S0: continue
        s = (C.iloc[i] / C.iloc[i - back] - 1).where(U.iloc[i]).dropna(); s = s[s.abs() > q]
        if stock: s = s[[c for c in s.index if tick(c) not in CR]]
        if uniq: s = s[~pd.Index([tick(c) for c in X["v30"].iloc[i][s.index].sort_values(ascending=False).index]).duplicated()] if False else s.loc[pd.Series({c: X["v30"].iat[i, C.columns.get_loc(c)] for c in s.index}, dtype=float).sort_values(ascending=False).index].groupby(lambda c: tick(c)).head(1)
        r = C.iloc[i + 1][s.index] / O.iloc[i + 1][s.index] - 1
        out += [(d, c, s[c], -np.sign(s[c]) * r[c] - 2 * cost) for c in s.index if np.isfinite(r[c])]
    return pd.DataFrame(out, columns=["d", "c", "move", "net"])
def line(n, T):
    w = T.groupby("d").net.mean(); a, b = w[w.index <= MID], w[w.index > MID]; t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 2 else np.nan
    print(f"{n:46s} trades {len(T):5d} win {(T.net > 0).mean():.0%} avg {T.net.mean():+.2%} | per weekend {w.mean():+.2%} t {t(w):+.2f} (first {a.mean():+.2%}, second {b.mean():+.2%}) up {(w > 0).mean():.0%} of {len(w)}, without best 3 {w.sort_values().iloc[:-3].mean():+.2%}")
for q in (.01, .02, .03): line(f"weekend move over {q:.0%}, stocks, one per name", weekly(q=q))
line("  same, double costs", weekly(q=.02, cost=STRESS)); T = weekly(q=.02); line("  fading rises (short)", T[T.move > 0]); line("  fading falls (long)", T[T.move < 0])
print("PLACEBO: the same rule on other days (move over the 2 days before, traded the next day)")
for k, n in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat")): line(f"  2-day move ending {n}", weekly(day=k, q=.02))
B = {}
for m in META:
    p = SD / f"{fn(m['name'])}.1h.json"
    if p.exists() and m["name"] in C.columns and tick(m["name"]) not in CR: d = unsplit(json.loads(p.read_text())); B[m["name"]] = pd.DataFrame([r[1:6] for r in d], index=[r[0] // H for r in d], columns=list("ohlcv"))
print(f"HOURLY ({len(B)} markets, since {pd.Timestamp(min(b.index[0] for b in B.values()) * H, unit='ms'):%F}); move from Friday 20:00 UTC to the hour before entry; times UTC (New York is 4-5 h behind)")
def hr(ent, ex, q=.02, cost=TAKER):
    out = []
    for i, d in enumerate(ix):
        if d.dayofweek != 6 or d < S0: continue
        t = int(d.value // 10**6 // H); seen = set()
        for c in X["v30"].iloc[i][U.iloc[i]].sort_values(ascending=False).index:
            b = B.get(c)
            if b is None or tick(c) in seen: continue
            try: a, z, e, x = b.c[t - 28], b.c[t + ent - 1], b.o[t + ent], b.o[t + ex]
            except KeyError: continue
            seen.add(tick(c)); m = z / a - 1
            if abs(m) > q: out.append((d, c, m, -np.sign(m) * (x / e - 1) - 2 * cost))
    return pd.DataFrame(out, columns=["d", "c", "move", "net"])
for a, n in ((12, "Sun 12:00"), (22, "Sun 22:00"), (24, "Mon 00:00"), (25, "Mon 01:00"), (26, "Mon 02:00"), (28, "Mon 04:00"), (32, "Mon 08:00"), (37, "Mon 13:00")): line(f"  in {n}, out Mon 21:00", hr(a, 45))
for x, n in ((28, "Mon 04:00"), (32, "Mon 08:00"), (38, "Mon 14:00"), (48, "Tue 00:00"), (72, "Wed 00:00")): line(f"  in Mon 00:00, out {n}", hr(24, x))
