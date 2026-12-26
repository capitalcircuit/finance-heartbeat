"""Random sample of Hyperliquid wallets up $1M+ (leaderboard): profit history, open positions and last ~120 days of perp fills. Public API, read-only, paced.
    python3 research/hl_sharp_fetch.py <leaderboard json> <out folder> [n]"""
import json,sys,time,random,threading,urllib.request as u
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor as T
O=Path(sys.argv[2]); N=int(sys.argv[3]) if len(sys.argv)>3 else 170; DAY=86400000; now=int(time.time()*1000); CO={"BTC","ETH","HYPE","SOL","ZEC","PUMP","XRP"}
lk=threading.Lock(); bud=[500.,time.time()]
def take(w):
    while True:
        with lk:
            t=time.time(); bud[0]=min(500,bud[0]+(t-bud[1])*15); bud[1]=t
            if bud[0]>=w: bud[0]-=w; return
        time.sleep(.3)
def post(b,w):
    for _ in range(6):
        take(w)
        try: return json.load(u.urlopen(u.Request("https://api.hyperliquid.xyz/info",json.dumps(b).encode(),{"Content-Type":"application/json"}),timeout=30))
        except Exception as x: e=x; time.sleep(15 if getattr(x,"code",0)==429 else 3)
    print("FAIL",b,e,flush=True); return None
g=lambda x,w,k:float(dict(x["windowPerformances"])[w][k])
L=[x for x in json.load(open(sys.argv[1]))["leaderboardRows"] if g(x,"allTime","pnl")>=1e6 and float(x["accountValue"])>=5e4 and 1e6<=g(x,"month","vlm")<=3e8]
L.sort(key=lambda x:x["ethAddress"]); random.seed(7); W=random.sample(L,min(N,len(L))); print("eligible",len(L),"sample",len(W),flush=True)
def one(x):
    a=x["ethAddress"]; f=O/(a+".json")
    if f.exists(): return
    st=now-120*DAY; b=post({"type":"userFillsByTime","user":a,"startTime":st,"aggregateByTime":True},120)
    if b is None: return
    if len(b)>=2000 and b[-1]["time"]-b[0]["time"]<5*DAY: f.write_text(json.dumps({"fast":True})); return
    A=list(b); done=len(b)<2000
    for _ in range(3):
        if done: break
        b=post({"type":"userFillsByTime","user":a,"startTime":A[-1]["time"]+1,"aggregateByTime":True},120)
        if b is None: return
        A+=b; done=len(b)<2000
    pf=dict(post({"type":"portfolio","user":a},20) or []).get("perpAllTime",{}).get("pnlHistory"); c=post({"type":"clearinghouseState","user":a},2)
    if pf is None or c is None: return
    f.write_text(json.dumps({"pnl":[[t,float(v)] for t,v in pf],"start":st,"trunc":bool(A) and A[0]["time"]-st>3*DAY and len(A)>=7900,"complete":done,
      "last":A[-1]["time"] if A else now,"pos":{p["position"]["coin"]:float(p["position"]["szi"]) for p in c["assetPositions"]},
      "fills":[[x["coin"],x["time"],float(x["startPosition"]),float(x["sz"])*(1 if x["side"]=="B" else -1),float(x["px"])] for x in A if x["coin"] in CO]}))
    print(a[:8],len(A),done,flush=True)
with T(6) as ex: list(ex.map(one,W))
print("DONE",len(list(O.glob("0x*.json"))))
