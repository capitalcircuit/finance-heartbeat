"""What wallets already up in perps did in every coin over the last 24 h: net $ added per side, and current positions. Public data, read-only.
    python3 research/hl_sharp_now.py <hl_sharp folder> <leaderboard json>"""
import json,sys,time,threading,collections,urllib.request as u
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor as T
lk=threading.Lock(); bud=[500.,time.time()]; DAY=86400000; now=int(time.time()*1000)
def post(b,w):
    for _ in range(5):
        while True:
            with lk:
                t=time.time(); bud[0]=min(500,bud[0]+(t-bud[1])*16); bud[1]=t
                if bud[0]>=w: bud[0]-=w; break
            time.sleep(.2)
        try: return json.load(u.urlopen(u.Request("https://api.hyperliquid.xyz/info",json.dumps(b).encode(),{"Content-Type":"application/json"}),timeout=30))
        except Exception as x: e=x; time.sleep(12 if getattr(x,"code",0)==429 else 2)
    print("FAIL",b.get("type"),e); return None
m,cx=post({"type":"metaAndAssetCtxs"},20); X={a["name"]:x for a,x in zip(m["universe"],cx) if x.get("midPx")}
W={}
for f in Path(sys.argv[1]).glob("0x*.json"):
    j=json.loads(f.read_text())
    if "fast" not in j and j["pnl"] and j["pnl"][-1][1]>=2.5e5: W[f.stem]=j["pnl"][-1][1]
g=lambda x,w,k:float(dict(x["windowPerformances"])[w][k]); n0=len(W)
big=sorted([x for x in json.load(open(sys.argv[2]))["leaderboardRows"] if g(x,"allTime","pnl")>=2e7 and 1e6<=g(x,"month","vlm")<=1.5e9 and float(x["accountValue"])>=1e5],key=lambda x:-g(x,"allTime","pnl"))
for x in big:
    if x["ethAddress"] in W: continue
    p=dict(post({"type":"portfolio","user":x["ethAddress"]},20) or []).get("perpAllTime",{}).get("pnlHistory") or [[0,0]]
    if float(p[-1][1])>=1e6: W[x["ethAddress"]]=float(p[-1][1])
print(time.strftime("%F %T UTC",time.gmtime()),"wallets",len(W),"(random sample",n0,"+ biggest winners",len(W)-n0,")")
def one(a):
    f=post({"type":"userFillsByTime","user":a,"startTime":now-DAY,"aggregateByTime":True},45); c=post({"type":"clearinghouseState","user":a},2)
    if f is None or c is None: return None
    P={p["position"]["coin"]:float(p["position"]["szi"]) for p in c["assetPositions"]}; F={}
    for x in f: F.setdefault(x["coin"],(x["time"],float(x["startPosition"])))
    out={}
    for k in set(P)|set(F):
        if k not in X: continue
        if k not in F and len(f)>=2000: continue
        q=P.get(k,0.); px=float(X[k]["midPx"]); out[k]=(q*px,(q-(F[k][1] if k in F else q))*px)
    return a,out
R=[r for r in T(6).map(one,list(W)) if r]; print("read",len(R))
A=collections.defaultdict(list)
for a,o in R:
    for k,(q,d) in o.items(): A[k].append((a,q,d))
rows=[]
for k,z in A.items():
    s=[x for x in z if x[2]<=-25000]; b=[x for x in z if x[2]>=25000]; L=sum(x[1]>=25000 for x in z); Sh=sum(x[1]<=-25000 for x in z)
    new=sum(1 for x in s if x[1]<=-25000); net=sum(x[2] for x in s+b); c=X[k]; px=float(c["midPx"])
    if len(s)+len(b)<3: continue
    top=max((abs(x[2]) for x in s),default=0)/max(1,sum(abs(x[2]) for x in s))
    rows.append((len(s)>len(b) and net<0,net,k,len(s),len(b),new,top,L,Sh,sum(x[1] for x in z),100*(px/float(c["prevDayPx"])-1),float(c["funding"])*876000,float(c["dayNtlVlm"])/1e6,px,[(x[0][:6]+".."+x[0][-4:],round(x[2]/1e3),round(x[1]/1e3)) for x in sorted(s,key=lambda x:x[2])[:4]]))
rows.sort(key=lambda r:(-r[0],r[1])); print("SIGNAL coin net$K sellers buyers (sellers now short) biggest-seller-share | wallets long/short net pos $M | 24h% funding%/yr vol$M price | top sellers ($K change, $K position)")
for r in rows: print("SHORT " if r[0] else "  -   ",r[2],f"{r[1]/1e3:+.0f} {r[3]} {r[4]} ({r[5]}) {r[6]:.2f} | {r[7]}/{r[8]} {r[9]/1e6:+.1f} | {r[10]:+.1f}% {r[11]:+.0f}% {r[12]:.0f} {r[13]:g} |",r[14])
