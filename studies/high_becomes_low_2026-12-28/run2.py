import sys, numpy as np, pandas as pd
from numba import njit
z=np.load(sys.argv[1]); ns,h,l,c=z["ns"],z["h"],z["l"],z["c"]; M=60*10**9; assert ns[-1]<pd.Timestamp("2023-07-01").value
b=ns//(3*M); st=np.flatnonzero(np.r_[True,b[1:]!=b[:-1]]); en=np.r_[st[1:],len(ns)]
H3=np.maximum.reduceat(h,st); L3=np.minimum.reduceat(l,st)
k15=np.searchsorted(z["t15"],ns,side="right")-2; atr=np.where(k15>=0,z["atr"][np.maximum(k15,0)],np.nan)   # last finished 15m bar
@njit
def go(ns,h,l,c,atr,en,H3,L3,K,off,MIN,RUN):
    out=[]
    for i in range(K,len(H3)-K-1):
        for d in (1,-1):
            ok=True
            for j in range(1,K+1):
                if d==1 and (H3[i-j]>=H3[i] or H3[i+j]>H3[i]) or d==-1 and (L3[i-j]<=L3[i] or L3[i+j]<L3[i]): ok=False;break
            if not ok: continue
            a=en[i+K]
            if a>=len(ns): continue
            A=atr[a]
            if not A>0: continue
            lv=(H3[i] if d==1 else L3[i])+d*off*A
            if (c[a-1]-lv)*d>=0: continue                      # must start on the far side, then break
            T=ns[a]+1440*MIN; state=0; f=-1; q=a
            while q<len(ns) and ns[q]<T:
                up=(h[q]-lv) if d==1 else (lv-l[q]); dn=(l[q]-lv) if d==1 else (lv-h[q])
                if state==0:
                    if up>=RUN*A: state=1
                elif dn<=0: f=q;break
                q+=1
            if f<0: continue
            r1=9.;r2=99.;deep=0.;ex=-1; e=f
            while e<len(ns) and ns[e]<ns[f]+1440*MIN:
                adv=(lv-l[e]) if d==1 else (h[e]-lv); fav=(h[e]-lv) if d==1 else (lv-l[e])
                if e==f: fav=-1.
                if r1==9.:
                    deep=max(deep,adv)
                    if adv>=A: r1=-1.;ex=0
                    elif fav>=A: r1=1.;ex=1 if deep<=.1*A else 0
                if r2==99.:
                    if adv>=10: r2=-10.
                    elif fav>=10: r2=10.
                if r1!=9. and r2!=99.: break
                e+=1
            last=(c[min(e,len(ns)-1)]-lv)*d
            if r1==9.: r1=last/A;ex=0
            if r2==99.: r2=last
            out.append((float(ns[f]),r1,r2,float(ex),A,float(d)))
    return out
S=pd.Timestamp("2021-01-01").value
def line(v,m):
    g=v[m]; day=(g[:,0]//(86400*10**9)); q=pd.DataFrame(dict(d=day,r=g[:,1],u=g[:,2]*10)).groupby("d").mean(); t=lambda x:x.mean()/x.std()*len(x)**.5
    return f"n {len(g):6d} win {np.mean(g[:,1]>0):.1%} avg {g[:,1].mean():+.3f} ATR (t {t(q.r):+.1f}) exact {g[:,3].mean():.1%} | $100/$100 win {np.mean(g[:,2]>0):.1%} net {g[:,2].mean()*10-4:+.2f}$"

import pandas as pd
def asia(v):
    hr=pd.to_datetime(v[:,0].astype("int64"),utc=True).tz_convert("America/New_York").hour; return np.asarray((hr>=18)|(hr<3))
G={o:np.array(go(ns,h,l,c,atr,en,H3,L3,3,o,M,3.)) for o in(0.,-1.,-.5,.5,1.)}
for nm,sel in(("run>=3ATR",lambda v:np.ones(len(v),bool)),("run>=3ATR Asia",asia)):
    for p,f in(("2012-20",lambda v:v[:,0]<S),("2021-23",lambda v:v[:,0]>=S)):
        r=G[0.]; fk=np.concatenate([G[o] for o in G if o]); mr,mf=sel(r)&f(r),sel(fk)&f(fk)
        print(nm,p,"REAL",line(r,mr)); print(nm,p,"FAKE",line(fk,mf))
        D=lambda v,m,k:pd.Series(v[m,k]).groupby(v[m,0]//(86400*10**9)).mean()
        for k,w in((1,"ATR"),(3,"exact")): x=(D(r,mr,k)-D(fk,mf,k)).dropna(); print(f"    real minus fake {w}: {x.mean():+.4f} t {x.mean()/x.std()*len(x)**.5:+.1f}")
