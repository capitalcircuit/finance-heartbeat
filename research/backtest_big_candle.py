"""What happens after a big gain candle? Every Binance USDT perpetual (delisted ones included), hourly, 2023-12..2026-11, funding included.
Signal: an hourly candle closes X% above its open, $2M+ traded in the 24 h before and including it. Enter at the next hour's open, hold H hours, 0.15% cost per side.
One position per coin at a time. 'Any hour' = the same trade on the same coins at every 24th hour. t = weekly averages (trades in one week move together).
    python research/backtest_big_candle.py <folder with npz from fetch_big_candle.py>"""
import sys, numpy as np, pandas as pd
from pathlib import Path
H=3600_000; COST=.003; BK=[(.05,.1),(.1,.2),(.2,9)]; HOLD=(1,4,24,72)
def load(f):
    z=np.load(f); k=z["k"]; k=k[np.argsort(k[:,0])]; k=k[np.r_[True,np.diff(k[:,0])>0]]; return k,z["f"]
def run(folder):
    out=[];base=[]
    for f in sorted(Path(folder).glob("*.npz")):
        k,fu=load(f); n=len(k)
        if n<200 or f.stem in("BTCDOMUSDT","USDCUSDT"): continue
        t,o,h,l,c,v=k.T; ok=np.r_[np.diff(t)==H,False]; v24=pd.Series(v).rolling(24).sum().values; g=c/o-1
        fc=np.zeros(n)
        if len(fu):
            j=np.searchsorted(t,fu[:,0]-5000); j=np.clip(j,0,n-1); np.add.at(fc,j,fu[:,1])
        F=np.r_[0,np.cumsum(fc)]
        for nm,arr in (("s",out),("b",base)):
            for lo,hi in (BK if nm=="s" else [(None,None)]):
                S=np.where((g>=lo)&(g<hi)&(v24>=2e6)&ok)[0] if nm=="s" else np.arange(24,n-1,24)
                if nm=="b": S=S[(v24[S]>=2e6)&ok[S]]
                for H_ in HOLD:
                    free=-1
                    for i in S:
                        e=i+1; x=min(e+H_-1,n-1)
                        if i<free or t[x]-t[e]>H*(H_+2): continue
                        free=x; px=o[e]; r=c[x]/px-1
                        arr.append((f.stem,t[i],lo or 0,H_,r,F[x+1]-F[e+1 if e+1<=x else x+1],h[e:x+1].max()/px-1,l[e:x+1].min()/px-1,v24[i],x-e+1))
    C=["coin","t","lo","H","r","fund","up","dn","v24","bars"]; return pd.DataFrame(out,columns=C),pd.DataFrame(base,columns=C)
def row(T,side=-1,stop=None):
    r=side*T.r-COST-side*T.fund
    if stop: adv=T.up if side<0 else -T.dn; r=np.where(adv>=stop,-stop-COST,r); r=pd.Series(r,index=T.index)
    r=r.clip(lower=-5); wk=r.groupby(T.t//(7*24*H)).mean(); t_=wk.mean()/wk.std()*len(wk)**.5; y=pd.to_datetime(T.t,unit="ms").dt.year
    return dict(n=len(T),avg=r.mean()*100,med=r.median()*100,won=(r>0).mean()*100,t=t_,worst=r.min()*100,**{str(a):round(b*100,2) for a,b in r.groupby(y).mean().items()})
if __name__=="__main__":
    A,B=run(sys.argv[1]); pass
    pd.set_option("display.width",220); print(A.coin.nunique(),"coins with a signal")
    L=[]
    for lo,hi in BK:
        for h in HOLD:
            T=A[(A.lo==lo)&(A.H==h)]
            for nm,sd in (("short",-1),("long",1)): L.append(dict(gain=f"{lo:.0%}+",hold=h,side=nm,**row(T,sd)))
    for h in HOLD:
        T=B[B.H==h]; L+= [dict(gain="any hour",hold=h,side=nm,**row(T,sd)) for nm,sd in (("short",-1),("long",1))]
    print(pd.DataFrame(L).round(2).to_string(index=False))
    T=A[(A.H==24)&(A.lo>=.1)]
    print("\n10%+ candles, 24 h short with stops"); print(pd.DataFrame([dict(stop=s,**row(T,-1,s)) for s in (None,.05,.1,.2,.3)]).round(2).to_string(index=False))
    print("\n10%+ by volume"); print(pd.DataFrame([dict(vol=f"{a/1e6:.0f}-{b/1e6:.0f}M",**row(T[(T.v24>=a)&(T.v24<b)])) for a,b in ((2e6,1e7),(1e7,5e7),(5e7,2e8),(2e8,1e12))]).round(2).to_string(index=False))
    print("\nran against the short first:",{f"{x:.0%}":f"{(T.up>=x).mean():.1%}" for x in (.1,.2,.5,1)}, "avg funding paid by shorts", round(-T.fund.mean()*100,3))
    print("equal weight per coin:",round((-T.r-COST+T.fund).groupby(T.coin).mean().mean()*100,2))
