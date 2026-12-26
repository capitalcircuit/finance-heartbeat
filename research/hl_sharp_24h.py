"""When wallets already up $1M+ (perp profit, as of that day) lean short or ADD shorts in a coin, does it fall in the next 24 h?
Positions at 00:00 UTC rebuilt from fills; only information from before the entry is used. p = share of 2000 random date shifts doing as well.
    python3 research/hl_sharp_24h.py <hl_sharp folder> <1h candle folder> [min profit, default 1e6]"""
import json,sys,time,bisect,collections,random,statistics as st
from itertools import groupby
from pathlib import Path
DAY=86400000; now=int(time.time()*1000); MINP=float(sys.argv[3]) if len(sys.argv)>3 else 1e6
C={c:{z[0]//DAY:z[1] for z in json.load(open(Path(sys.argv[2])/f"{c}.json")) if z[0]%DAY==0} for c in "BTC ETH HYPE SOL ZEC PUMP XRP".split()}
last=max(C["BTC"]); D0=last-117; W=[json.loads(f.read_text()) for f in Path(sys.argv[1]).glob("0x*.json")]; ok=[w for w in W if "fast" not in w]
print(f"{len(W)} wallets read, {len(ok)} rebuildable; perp profit now >= threshold: {sum(bool(w['pnl']) and w['pnl'][-1][1]>=MINP for w in ok)}; threshold ${MINP/1e6:g}M; {time.strftime('%Y-%m-%d',time.gmtime(D0*86400))}..{time.strftime('%Y-%m-%d',time.gmtime(last*86400))}")
Q=collections.defaultdict(list)                      # (coin,day) -> [(position $ today, position $ yesterday)]
for w in ok:
    pt=[t for t,_ in w["pnl"]]; pv=[v for _,v in w["pnl"]]; by=collections.defaultdict(list)
    for c,t,s,d,p in w["fills"]: by[c].append((t,s,d))
    lo=min((x[0][0] for x in by.values()),default=0) if w["trunc"] else 0; hi=now if w["complete"] else w["last"]
    for c in C:
        T=[];E=[];first=cur=None
        for t,G in groupby(by.get(c,[]),key=lambda x:x[0]):
            G=list(G); tot=sum(x[2] for x in G); s=cur if cur is not None and any(abs(x[1]-cur)<=1e-6*max(1,abs(cur)) for x in G) else (min if tot>0 else max)(x[1] for x in G)
            first=s if first is None else first; cur=s+tot; T.append(t);E.append(cur)
        def at(t):
            if not T: return w["pos"].get(c,0.)
            j=bisect.bisect_left(T,t)-1; return E[j] if j>=0 else first
        for d in range(D0,last+1):
            t=d*DAY
            if t-DAY<lo or t>hi or d not in C[c]: continue
            i=bisect.bisect_right(pt,t)-1
            if i<0 or pv[i]<MINP: continue
            Q[(c,d)].append((at(t)*C[c][d],at(t-DAY)*C[c][d]))
sig=collections.defaultdict(dict); cnt=[]
for (c,d),q in Q.items():
    L=sum(a>=25000 for a,_ in q); S=sum(a<=-25000 for a,_ in q); cnt.append(L+S); B=[a-b for a,b in q if abs(a-b)>=25000]; sl=sum(x<0 for x in B); by_=len(B)-sl; net=sum(B); gross=sum(map(abs,B)) or 1
    if L+S>=5: sig["more wallets SHORT than long"][(c,d)]=S>L; sig["more wallets LONG than short"][(c,d)]=L>S; sig["70%+ of wallets short"][(c,d)]=S>=.7*(L+S)
    if len(B)>=3:
        sig["ADDING SHORTS: more sellers than buyers (24h)"][(c,d)]=sl>by_ and net<0; sig["ADDING LONGS: more buyers than sellers (24h)"][(c,d)]=by_>sl and net>0
        sig["strong selling: 70%+ sell, $1M+ net"][(c,d)]=sl>=.7*len(B) and net<=-1e6; sig["strong buying: 70%+ buy, $1M+ net"][(c,d)]=by_>=.7*len(B) and net>=1e6
print("wallets holding $25K+ per coin-day: median",st.median(cnt),"max",max(cnt))
random.seed(1)
def run(lab,coins,h=1):
    s=sig[lab]; k=1 if ("LONG" in lab and "SHORT" not in lab.split("than")[0]) or "buying" in lab else -1
    U=[(c,d) for c,d in s if c in coins and d+h in C[c]]; X=[(c,d) for c,d in U if s[(c,d)]]
    if len(X)<10: return
    r=lambda c,d:k*(C[c][d+h]/C[c][d]-1); x=[r(*z) for z in X]; u=[r(*z) for z in U]; av=st.mean(x); n=0
    for _ in range(2000):
        o=random.randrange(3,114); v=[]
        for c,d in X:
            e=D0+(d-D0+o)%(last-D0-h+1)
            if e in C[c] and e+h in C[c]: v.append(r(c,e))
        n+=st.mean(v)>=av
    print(f"{lab:46s} {h}d n={len(x):3d} right {100*sum(z>0 for z in x)/len(x):.0f}% avg {100*av:+.2f}% (same side any day: {100*sum(z>0 for z in u)/len(u):.0f}%, {100*st.mean(u):+.2f}%) worst {100*min(x):+.1f}% p={n/2000:.2f}")
A=list(C)
for l in list(sig): run(l,A)
print("by coin, next 24 h")
for c in A:
    for l in ("more wallets SHORT than long","ADDING SHORTS: more sellers than buyers (24h)"): print(f"{c:5s}",end=""); run(l,[c]) if sum(v and k[0]==c for k,v in sig[l].items())>=10 else print(" too few:",l)
print("longer"); [run(l,A,h) for l in ("more wallets SHORT than long","ADDING SHORTS: more sellers than buyers (24h)") for h in (3,7)]
