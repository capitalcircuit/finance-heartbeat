"""Events on public records, entered at the first close AFTER the filing day. Compared with IWM/SPY and with a same-size bucket: the average of all
other event tickers... Costs: half-spread proxy by dollar volume. Significance by filing week."""
import json,pickle,numpy as np,pandas as pd
S="research/data/"; P=pickle.load(open(S+"px2.pkl","rb"))
spy=P["SPY"].Close; idx=spy.index.tz_localize(None).normalize(); C=pd.DataFrame({t:x.Close for t,x in P.items()}).reindex(P["SPY"].index); V=pd.DataFrame({t:x.Volume for t,x in P.items()}).reindex(P["SPY"].index)
DV=(C*V).rolling(20,min_periods=5).median(); v=C.ffill(limit=5).values; col={c:i for i,c in enumerate(C.columns)}; iwm=C["IWM"].values; sp=C["SPY"].values; dv=DV.values
raw=C.values
def run(name,E,Hs=(21,63,126)):
    E=E.drop_duplicates(["t","f"]).copy(); n0=len(E); E["t"]=E.t.str.replace(".","-"); E=E[E.t.isin(col)]; E["i"]=idx.searchsorted(pd.to_datetime(E.f),side="right"); E=E[E.i<len(idx)]; E["k"]=E.t.map(col)
    E["p"]=raw[E.i,E.k]; E["dv"]=dv[np.maximum(E.i-1,0),E.k]; miss=n0-len(E)
    for lab,g in (("all, $3+ and $200K/day",E[(E.p>=3)&(E.dv>=2e5)]),("  small: $0.2-5M a day",E[(E.p>=3)&(E.dv>=2e5)&(E.dv<5e6)]),("  large: $20M+ a day",E[(E.p>=3)&(E.dv>=2e7)])):
        out=[]
        for H in Hs:
            x=g[g.i+H<len(idx)]
            if len(x)<25: continue
            r=v[x.i+H,x.k]/v[x.i,x.k]-1; b=iwm[x.i+H]/iwm[x.i]-1; cost=np.where(x.dv<1e6,.02,np.where(x.dv<5e6,.01,np.where(x.dv<2e7,.004,.001))); e=pd.Series(r-b-cost,index=pd.to_datetime(x.f)).dropna(); e=e.clip(-1,3)
            w=e.groupby(e.index.to_period("M")).mean(); t=w.mean()/w.std()*len(w)**.5/max(1,H/21)**.5 if len(w)>2 else float("nan"); mid=len(w)//2
            out.append(f"{H}d n{len(e)} avg{e.mean()*100:+.1f}% med{e.median()*100:+.1f}% win{(e>0).mean()*100:.0f}% t{t:+.1f} halves {w[:mid].mean()*100:+.1f}/{w[mid:].mean()*100:+.1f}")
        print(f"{name+' '+lab:52}"," | ".join(out) or "too few")
    print(f"   ({n0} events, {miss} without prices)")
I=json.load(open(S+"insiders.json")); I=pd.DataFrame(I["rows"],columns=I["cols"]); I["f"]=I.f.where(I.f!="",I.d); B=I[(I.ty=="B")].sort_values("f")
print("insider rows from",B.f.min(),"| excess over IWM (small-company fund), after trading costs, t by filing month")
run("Insider buys $100K+",B[B.v>=1e5]); run("Insider buys $1M+",B[B.v>=1e6]); ceo=B.r.str.contains("Chief Exec|CEO|Chief Fin|CFO|President",case=False,na=False); run("CEO/CFO buys $100K+",B[ceo&(B.v>=1e5)])
b=B[B.v>=2.5e4].copy(); b["fd"]=pd.to_datetime(b.f); rows=[]
for t,g in b.groupby("t"):
    last=None
    for r in g.itertuples():
        w=g[(g.fd<=r.fd)&(g.fd>=r.fd-pd.Timedelta(days=14))]
        if w.o.nunique()>=3 and (last is None or (r.fd-last).days>60): rows.append((t,r.f)); last=r.fd
run("Cluster: 3+ insiders in 14 days",pd.DataFrame(rows,columns=["t","f"])); run("Insider sales $2M+",I[(I.ty=="S")])
F=pd.DataFrame(json.load(open(S+"filings.json"))["own"],columns="f t n h k am p s a".split()); run("New 13D (activist) stakes",F[(F.k=="D")&(F.am==0)]); run("New 13D, 5-15% stakes",F[(F.k=="D")&(F.am==0)&(F.p<15)])
T=pd.DataFrame(json.load(open("data/congress_history.json"))); T=T.rename(columns={"ticker":"t","filed":"f"})
for ch in("Senate","House"):
    for ty in("BUY","SELL"): run(f"{ch} {ty.lower()}s",T[(T.chamber==ch)&(T.type==ty)])
x=T[(T.chamber=="Senate")&(T.type=="BUY")]; run("Senate buys without Armstrong",x[x.politician!="Alan Armstrong"]); run("Congress buys $50K+",T[(T.type=="BUY")&(T.amount_low>=50001)])
