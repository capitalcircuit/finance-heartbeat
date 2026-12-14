"""docs/flow.json for three pages: Signals now (which tested signals fire today and how they did lately), Earnings reactions, and Public flow
(insider and Congress buying against similar companies, concentration, and how late reports arrive). Everything comes from files the other modules made in the same run.

How a signal's recent record is measured, the same for every stock signal: S&P 500 stocks, bought at the first close after the signal is public, minus the average S&P 500 stock over
the same days. "Last 4 weeks" = signals of the last 20 trading days, held to the latest close. Months = signals of that month, each held 21 trading days."""
import json
import statistics as st
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

H = 21


def _read(p):
    return json.loads(p.read_text()) if p.exists() else {}


def _mid(a):
    n = [int(x.replace(",", "")) for x in (a or "").replace("$", " ").replace("-", " ").split() if x.replace(",", "").isdigit()]
    return sum(n[:2]) / 2 if len(n) > 1 else n[0] * 1.0 if n else 0


def _rsi(C, n):
    d = C.diff()
    up, dn = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(), (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def signals(C, I, T, G, R):
    """{signal: {now: [tickers], n, wk: {...}, mo: {...}}}. C = closes of S&P 500 stocks."""
    D = [x.strftime("%Y-%m-%d") for x in C.index]
    v, col, N = C.values, {c: k for k, c in enumerate(C.columns)}, len(C)
    first = lambda on: np.vstack([np.zeros((1, on.shape[1]), bool), on[1:] & ~on[:-1]])
    r21 = (C / C.shift(H) - 1).values
    over, rs14, rs2, m50, m200 = r21 <= -.15, _rsi(C, 14).values < 30, _rsi(C, 2).values < 10, C.rolling(50).mean(), C.rolling(200).mean()
    rs14[:60] = False
    up200 = (C > m200).values
    hi = (C >= C.rolling(252, min_periods=240).max()).values
    gold = first(((m50 > m200) & m200.notna()).values)
    gold[:200] = False
    with np.errstate(invalid="ignore"):
        E = {"oversold": first(over), "rsi": first(rs14), "rsi2": first(rs2 & up200), "setups": gold | first(hi)}
    E = {k: [(i + 1, j) for i, j in zip(*np.where(x))] for k, x in E.items()}   # the next close
    after = lambda d: next((i for i in range(N - 1, -1, -1) if D[i] <= d), -1) + 1   # first close after the day it became public
    B = [(r["f"], r["t"].replace(".", "-"), r["o"]) for r in I if r["ty"] == "B" and r["f"]]
    E["insider"] = [(after(f), col[t]) for f, t, _ in B if t in col]
    E["cluster"], by = [], {}
    for f, t, o in sorted(B):
        if t in col:
            L = by.setdefault(t, []); L.append((f, o))
            if len({x for g, x in L if (date.fromisoformat(f) - date.fromisoformat(g)).days < 14}) >= 2:
                E["cluster"].append((after(f), col[t]))
    E["congress"] = [(after(t["f"]), col[t["t"].replace(".", "-")]) for t in T if t["ty"] == "BUY" and (t["t"] or "").replace(".", "-") in col]
    E["contracts"] = [(after(a["d"]), col[a["t"]]) for a in G if a.get("new") and a["a"] >= 25e6 and a["t"] in col]
    sue = sorted((r[2] - r[1]) / r[3] for L in R.values() for r in L[:4] if r[3])
    cut = sue[int(len(sue) * .8)] if sue else 9
    E["pead"] = [(after(r[0]) - 1, col[t]) for t, L in R.items() if t in col for r in L[:5] if r[3] and (r[2] - r[1]) / r[3] >= cut and r[0] >= D[0]]
    month = sorted({d[:7] for d in D})
    out = {}
    for k, ev in E.items():
        seen, keep = {}, []
        for i, j in sorted(set(ev)):
            if i <= N and i >= 1 and i - seen.get(j, -99) >= H:
                keep.append((i, j)); seen[j] = i

        def ret(sel, end):
            x = []
            for i, j in sel:
                e = end(i)
                if e < N and e > i and v[i, j] == v[i, j] and v[e, j] == v[e, j]:
                    x.append((v[e, j] / v[i, j] - 1 - np.nanmean(v[e] / v[i] - 1)) * 100)
            return {"n": len(x), "ex": round(float(np.mean(x)), 2), "beat": round(sum(y > 0 for y in x) / len(x) * 100)} if len(x) >= 5 else {"n": len(x)}
        full = {d[:7] for i, d in enumerate(D) if i + H < N} - {d[:7] for i, d in enumerate(D) if i + H >= N}   # months whose every signal has had its 21 days
        mo = {m: ret([(i, j) for i, j in keep if i < N and D[i][:7] == m], lambda i: i + H) for m in month if m in full}
        if k == "contracts" and G:   # our award list is short
            mo = {m: x for m, x in mo.items() if m > min(a["d"] for a in G)[:7]}
        out[k] = {"wk": ret([(i, j) for i, j in keep if N - H <= i < N], lambda i: N - 1), "mo": mo}
    names = C.columns
    act = lambda on: [names[j] for j in np.where(on)[0]]
    wk = D[-5]   # public in the last week
    rec = lambda xs: list(dict.fromkeys(x for x in xs if x in col))
    now = {"oversold": act(over[-1]), "rsi": act(rs14[-1]), "rsi2": act(rs2[-1] & up200[-1]), "setups": act((gold[-5:].any(axis=0)) | hi[-1]),
           "insider": rec(t for f, t, _ in sorted(B, reverse=True) if f >= wk), "congress": rec((t["t"] or "").replace(".", "-") for t in sorted(T, key=lambda t: t["f"], reverse=True) if t["ty"] == "BUY" and t["f"] >= wk),
           "contracts": rec(a["t"] for a in G if a.get("new") and a["a"] >= 25e6 and a["d"] >= wk), "cluster": [], "pead": [t for t, L in R.items() if L and L[0][0] >= wk and L[0][3] and (L[0][2] - L[0][1]) / L[0][3] >= cut]}
    now["cluster"] = [t for t, L in by.items() if L[-1][0] >= wk and len({o for f, o in L if (date.fromisoformat(L[-1][0]) - date.fromisoformat(f)).days < 14}) >= 2]
    for k in out:
        out[k].update(now=now[k][:60], n=len(now[k]))
    return out, sorted(full)[-6:]


def markets(gauge, cx, http):
    """Index and Bitcoin signals: on or off today."""
    M = {}
    if gauge:
        M["dip"] = {"on": gauge["rsi2"] < 10 and gauge["above"], "t": f"2-day RSI {gauge['rsi2']:.0f}, " + ("above" if gauge["above"] else "below") + " the 200-day average"}
        M["trend200"] = {"on": not gauge["above"], "t": f"S&P 500 {abs(gauge['vs200']):.1f}% {'above' if gauge['above'] else 'below'} its 200-day average"}
    try:
        K = sorted(json.loads(http("https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400", timeout=20)))
        c = [k[4] for k in K if datetime.fromtimestamp(k[0], ZoneInfo("UTC")).date() < datetime.now(ZoneInfo("UTC")).date()]
        a = sum(c[-50:]) / 50
        M["btctrend"] = {"on": c[-1] > a, "t": f"Bitcoin {abs(c[-1] / a - 1) * 100:.1f}% {'above' if c[-1] > a else 'below'} its 50-day average"}
    except Exception as e:
        print(f"  bitcoin trend: {str(e)[:80]}")
    try:
        x = json.loads(http("https://api.hyperliquid.xyz/info", data={"type": "fundingHistory", "coin": "BTC", "startTime": int((datetime.now().timestamp() - 7 * 86400) * 1000)}, timeout=20))
        f = sum(float(r["fundingRate"]) for r in x) / len(x) * 24 * 365 * 100
        M["carry"] = {"on": f > 0, "t": f"Bitcoin funding pays {f:+.1f}% a year before fees, average of the last 7 days"}
    except Exception as e:
        print(f"  bitcoin funding: {str(e)[:80]}")
    return M


def divergence(I, T, S, today):
    """Companies whose insiders or Congress members are buying, next to a similar company where nobody is."""
    A = {r["s"]: r for r in S if r.get("cap") and r["cap"] >= 1e9 and r.get("ind") and r.get("rs") is not None}
    d90, d180 = ((today - timedelta(days=n)).isoformat() for n in (90, 180))
    F = {}
    for r in I:
        if (r["f"] or r["d"]) >= d90 and r["t"] in A:
            x = F.setdefault(r["t"], {"b": 0, "s": 0, "w": set(), "cb": set(), "cs": set()})
            if r["ty"] == "B":
                if not r["r"].replace("10% Owner", "").strip(" ,"):
                    continue   # a fund that owns over 10% isn't an officer or director
                if r["v"] > 25e6:
                    continue   # nearly always a share offering
                x["b"] += r["v"]; x["w"].add(r["o"])
            elif not r["pl"]:
                x["s"] += r["v"]
    for t in T:
        if t["f"] >= d180 and t["t"] in A:
            x = F.setdefault(t["t"], {"b": 0, "s": 0, "w": set(), "cb": set(), "cs": set()})
            x["cb" if t["ty"] == "BUY" else "cs"].add(t["p"])
    z = {"b": 0, "s": 0, "w": (), "cb": (), "cs": ()}
    by = {}
    for s, r in A.items():
        by.setdefault(r["ind"], []).append(s)
    out = []
    for s, x in F.items():
        ins, con = x["b"] >= 5e5 and len(x["w"]) >= 2 or x["b"] >= 2e6, len(x["cb"]) >= 3 and len(x["cb"]) >= 2 * len(x["cs"])
        if not (ins or con):
            continue
        quiet = [p for p in by[A[s]["ind"]] if p != s and A[p].get("n") != A[s].get("n") and not F.get(p, z)["b"] and not (con and F.get(p, z)["cb"])]
        if not quiet:
            continue
        p = min(quiet, key=lambda q: abs(np.log(A[q]["cap"] / A[s]["cap"])))
        if not 1 / 8 <= A[p]["cap"] / A[s]["cap"] <= 8:
            continue
        y, q = F.get(p, z), lambda k: [k, A[k].get("n"), round(A[k]["cap"]), A[k]["rs"], A[k].get("m3"), A[k].get("m1")]
        out.append({"a": q(s), "b": q(p), "ind": A[s]["ind"], "sec": A[s].get("sec"), "ins": round(x["b"]), "nw": len(x["w"]), "cb": len(x["cb"]), "cs": len(x["cs"]), "bs": round(y["s"]), "k": "both" if ins and con else "ins" if ins else "con"})
    return sorted(out, key=lambda r: (-r["ins"], -r["cb"]))[:120]


def concentration(T, M, today, stocks):
    y = (today - timedelta(days=365)).isoformat()
    by, seen = {}, set()
    for t in T:
        k = (t["p"], t["t"], t["d"], t["ty"], t["amt"], t.get("o"))
        if t["f"] >= y and t["t"] and k not in seen:
            seen.add(k)
            m = by.setdefault(t["t"], {}).setdefault(t["p"], [0, 0, 0]); m[0] += _mid(t["amt"]); m[1 if t["ty"] == "BUY" else 2] += 1
    con = []
    for t, P in by.items():
        tot, n = sum(m[0] for m in P.values()), sum(m[1] + m[2] for m in P.values())
        p, m = max(P.items(), key=lambda x: x[1][0])
        if n >= 5 and tot >= 250e3 and m[0] / tot >= .6:
            con.append([t, p, round(m[0] / tot * 100), round(tot), len(P), n, m[1], m[2]])
    inst = []
    for t, m in M.items():
        if t in stocks and m.get("ab") and m["ab"] >= 1e9 and m["up"] + m["dn"] >= 10 and m["top"] and abs(m["top"][0][2]) / m["ab"] >= .4:
            inst.append([t, m["n"], *m["top"][0][:2], round(abs(m["top"][0][2]) / m["ab"] * 100), m["top"][0][2], m["ab"], m["up"] + m["dn"]])
    return {"con": sorted(con, key=lambda r: -r[3])[:60], "inst": sorted(inst, key=lambda r: -abs(r[5]))[:60]}


def delays(I, T, today):
    """Form 4: due two business days after the trade. Congress: 45 days at most. One report counts once however many trades it lists."""
    bd = lambda a, b: int(np.busday_count(a, b, holidays=HOL))
    F = {(r["a"], r["d"]): r for r in I if not r.get("am") and r["f"] and r["f"] >= r["d"] and r["t"].replace("-", "").isalnum() and not r["t"].endswith("-")}
    f4 = [(r["f"], bd(r["d"], r["f"]), r) for r in F.values()]
    C = {}
    for t in T:
        k = (t["p"], t["f"])
        lag = (date.fromisoformat(t["f"]) - date.fromisoformat(t["d"])).days
        if lag >= 0 and (k not in C or lag > C[k][0]):
            C[k] = (lag, t)   # the oldest trade in the report
    out = {"mo": []}
    ms = sorted({f[:7] for f, *_ in f4})[-12:]
    for m in ms:
        a, b = [l for f, l, _ in f4 if f[:7] == m], [l for (p, f), (l, _) in C.items() if f[:7] == m]
        out["mo"].append([m, len(a), round(sum(x > 2 for x in a) / len(a) * 100, 1), len(b), round(st.median(b)) if b else None, round(sum(x > 45 for x in b) / len(b) * 100) if b else None])
    d90, y = (today - timedelta(days=90)).isoformat(), (today - timedelta(days=365)).isoformat()
    late = sorted((x for x in f4 if x[0] >= d90 and x[1] > 5), key=lambda x: -x[1])
    one = {}
    for x in late:
        one.setdefault((x[2]["t"], x[2]["o"]), x)
    out["f4"] = [[r["t"], r["n"], r["o"], r["ty"], r["v"], r["d"], r["f"], l, r["a"]] for _, l, r in list(one.values())[:40]]
    P = {}
    for (p, f), (l, t) in C.items():
        if f >= y:
            P.setdefault(p, []).append(l)
    out["mem"] = sorted(([p, len(L), round(st.median(L)), max(L), sum(x > 45 for x in L)] for p, L in P.items() if len(L) >= 3), key=lambda r: (-r[4], -r[2]))[:40]
    now4, nowc = [l for f, l, _ in f4 if f >= (today - timedelta(days=30)).isoformat()], [l for (p, f), (l, _) in C.items() if f >= (today - timedelta(days=30)).isoformat()]
    out["now"] = {"f4": [len(now4), round(sum(x > 2 for x in now4) / max(len(now4), 1) * 100, 1), st.median(now4) if now4 else None], "con": [len(nowc), round(st.median(nowc)) if nowc else None, sum(x > 45 for x in nowc)]}
    return out


HOL = ["2025-01-01", "2025-01-20", "2025-02-17", "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-10-13", "2025-11-11", "2025-11-27", "2025-12-25", "2026-01-01", "2026-01-19", "2026-02-16",
       "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-10-12", "2026-11-11", "2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-10-11", "2027-11-11", "2027-11-25", "2027-12-24"]   # federal holidays: the SEC is closed


def reactions(R, names):
    """Across all companies, and the newest reports."""
    A = [(t, r) for t, L in R.items() for r in L if r[3]]
    sue = lambda r: (r[2] - r[1]) / r[3]
    q = sorted(sue(r) for _, r in A)
    lo, hi = (q[int(len(q) * k)] for k in (.2, .8)) if q else (0, 0)
    ave = lambda X, k: [round(float(np.mean([r[k] for r in X if r[k] is not None])), 2), round(sum(r[k] > 0 for r in X if r[k] is not None) / max(1, sum(r[k] is not None for r in X)) * 100)]
    B = []
    for nm, f in (("Big beat", lambda r: sue(r) >= hi), ("Small beat", lambda r: 0 < sue(r) < hi), ("In line or small miss", lambda r: lo <= sue(r) <= 0), ("Big miss", lambda r: sue(r) < min(lo, 0))):
        X = [r for _, r in A if f(r)]
        if len(X) >= 30:
            B.append([nm, len(X), *ave(X, 4), *ave(X, 5), *ave(X, 6)])
    X = [r for _, r in A]
    B.append(["All reports", len(X), *ave(X, 4), *ave(X, 5), *ave(X, 6)])
    last = sorted(([t, names.get(t), *L[0]] for t, L in R.items() if L), key=lambda r: r[2], reverse=True)[:150]
    typ = {t: round(float(np.mean([abs(r[4]) for r in L])), 1) for t, L in R.items() if len(L) >= 6}
    P = [(abs(r[4]), r[7]) for _, r in A if len(r) > 7 and r[7]]
    return {"b": B, "last": [[*r[:10], typ.get(r[0])] for r in last], "typ": sorted(([t, names.get(t), v, len(R[t]), round(sum(r[4] > 0 for r in R[t]) / len(R[t]) * 100)] for t, v in typ.items()), key=lambda r: -r[2]),
            "n": len(A), "from": min(r[0] for _, r in A) if A else None, "priced": {"n": len(P), "real": round(float(np.mean([a for a, _ in P])), 1), "px": round(float(np.mean([p for _, p in P])), 1)} if len(P) >= 20 else {"n": len(P)}}


def run(docs, C, gauge, cx, R, http):
    I, Cg, M, G, S = (_read(docs / f) for f in ("insiders.json", "congress.json", "inst/_moves.json", "gov.json", "scan.json"))
    I = [dict(zip(I["cols"], r)) for r in I.get("rows", [])]
    T, S = [t for t in Cg.get("trades", []) if t.get("t")], [dict(zip(S["cols"], r)) for r in S.get("rows", [])]
    today, R = datetime.now(ZoneInfo("America/New_York")).date(), (R or {}).get("q") or {}
    names = {r["s"]: r.get("n") for r in S}
    sig, months = signals(C.drop(columns="SPY"), I, T, G.get("aw", []), R)
    J = {"at": datetime.now(ZoneInfo("UTC")).isoformat(timespec="minutes"), "day": C.index[-1].strftime("%Y-%m-%d"), "from4": C.index[-H].strftime("%Y-%m-%d"), "sig": sig, "months": months, "mk": markets(gauge, cx, http), "ern": reactions(R, names),
         "div": divergence(I, T, S, today), "conc": {**concentration(T, M.get("m") or {}, today, {r["s"] for r in S if r.get("ind")}), "period": M.get("period")}, "lag": delays(I, T, today)}
    (docs / "flow.json").write_text(json.dumps(J, separators=(",", ":")))
    print(f"  flow: {sum(bool(x['n']) for x in sig.values())} stock signals firing, {len(J['div'])} divergences, {len(J['conc']['con'])}+{len(J['conc']['inst'])} concentrated, months {months}")
