"""The new stock page labels as signals: S&P 500 stocks (today's list, so only compare a stock with the others), every 21 days since 2014."""
import pickle,numpy as np,pandas as pd
S="research/data/"; Q=pickle.load(open(S+"px10.pkl","rb")); spy=Q.pop("SPY").Close; C=pd.DataFrame({t:x.Close for t,x in Q.items() if len(x)>300}).reindex(spy.index); L=np.log(C); R=C.pct_change(fill_method=None); n=63
x=np.arange(n)-(n-1)/2; k=x/(x**2).sum(); A=L.values; sl=np.full(A.shape,np.nan)
for i in range(n-1,len(A)): sl[i]=k@A[i-n+1:i+1]
sl=pd.DataFrame(sl,C.index,C.columns); se=R.rolling(126).std()*np.sqrt(6/(5*n)); z=sl/se; dz=(sl-sl.shift(20))/(se*2**.5); rs=lambda m:(C/C.shift(m)).sub(spy/spy.shift(m),axis=0)*100
m6,m1=rs(126),rs(21); sn=lambda m:(C/C.shift(m)-1)/(R.rolling(m).std()*m**.5)
G={"Uptrend":z>=1,"Downtrend":z<=-1,"Uptrend, accelerating":(z>=1)&(dz>.5),"Uptrend, slowing":(z>=1)&(dz<-.5),"Downtrend, accelerating":(z<=-1)&(dz<-.5),"Downtrend, easing":(z<=-1)&(dz>.5),"RS Leading":(m6>=2)&(m1>=1),"RS Weakening":(m6>=2)&(m1<=-1),"RS Improving":(m6<=-2)&(m1>=1),"RS Lagging":(m6<=-2)&(m1<=-1),"S/N 1 year over 2":sn(252)>=2,"S/N 1 year under -1":sn(252)<=-1,"S/N 1 month over 2":sn(21)>=2,"S/N 1 month under -2":sn(21)<=-2}
days=range(270,len(C)-64,21); print(C.shape,C.index[270].date(),len(list(days)),"dates")
for nm,g in G.items():
    o=[]
    for H in (21,63):
        F=(C.shift(-H)/C-1); e=[]
        for d in days:
            a=g.iloc[d]&F.iloc[d].notna()&z.iloc[d].notna(); u=F.iloc[d][z.iloc[d].notna()]
            if a.sum()>=5: e.append((C.index[d],F.iloc[d][a].mean()-u.mean(),a.sum()))
        e=pd.DataFrame(e,columns="d x n".split()); t=e.x.mean()/e.x.std()*len(e)**.5/(H/21)**.5; h=e.d.dt.year<2021; o.append(f"{H}d {e.x.mean()*100:+.2f}% t{t:+.1f} ({e.x[h].mean()*100:+.2f}/{e.x[~h].mean()*100:+.2f})")
    print(f"{nm:26} ~{e.n.mean():4.0f} stocks"," | ".join(o))
