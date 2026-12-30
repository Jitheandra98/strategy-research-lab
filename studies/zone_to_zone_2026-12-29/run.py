import sys,numpy as np,pandas as pd
from numba import njit
z=np.load(sys.argv[1]); ns,o,h,l,c=(z[k] for k in("ns","o","h","l","c")); MN=60*10**9; assert ns[-1]<pd.Timestamp("2023-07-01").value
k15=np.searchsorted(z["t15"],ns,side="right")-2; atr=np.where(k15>=0,z["atr"][np.maximum(k15,0)],np.nan)
ny=pd.DatetimeIndex(ns).tz_localize("UTC").tz_convert("America/New_York"); hr=ny.hour.to_numpy(); loc=ny.tz_localize(None).as_unit("ns").asi8
print("NY hours with no data (expect 17):",[x for x in range(24) if (hr==x).mean()<.01])
src=open("./research/tokyo_obfvg_2026-11-08/qf_zones.py").read()
src=src.replace("from common import O, H, L, C, N, ATR","").split('if __name__ ==')[0]
def bars(key):
    s=np.flatnonzero(np.r_[True,key[1:]!=key[:-1]]); e=np.r_[s[1:],len(ns)]; return s,e
def zones(key,tf):
    s,e=bars(key); O,H,L,C=o[s],np.maximum.reduceat(h,s),np.minimum.reduceat(l,s),c[e-1]
    pc=np.r_[C[0],C[:-1]]; A=pd.Series(np.maximum(H,pc)-np.minimum(L,pc)).ewm(alpha=1/14,adjust=False).mean().to_numpy()
    g=dict(O=O,H=H,L=L,C=C,N=len(O),ATR=A,__name__="z"); exec(src,g); g["run"]()
    cr=np.array(g["created"]); return np.c_[e[cr],g["side"],g["top"],g["bot"],np.array(g["kind"])==2,np.full(len(cr),tf)].astype(float)
s3,e3=bars(ns//(3*MN)); end3=np.zeros(len(ns),bool); end3[e3-1]=True
Z=np.concatenate([zones(ns//(3*MN),3),zones(ns//(5*MN),5),zones((loc-2*60*MN)//(240*MN),240)]); Z=Z[np.argsort(Z[:,0],kind="stable")]; Z=Z[Z[:,0]<len(ns)]
print("zones",len(Z),{t:int((Z[:,5]==t).sum()) for t in(3,5,240)},flush=True)
LIFE=14*1440*MN; DAY=1440*MN
@njit
def sim(ns,o,h,l,c,atr,end3,Z,off,mind,LIFE,DAY):
    """off: entry zones shifted; targets always the real fresh map"""
    n=len(ns); nz=len(Z); tr=[]; act=np.empty(200000,np.int64); na=0; p=0
    fk=np.empty(200000,np.int64); fs=np.empty(200000); nf=0
    for m in range(n):
        while p<nz and Z[p,0]<=m:
            act[na]=p;na+=1
            A=atr[m]
            if A>0:
                d=Z[p,1];e=(Z[p,2] if d>0 else Z[p,3])+off*A
                if (c[m-1]-e)*d>0: fk[nf]=p;fs[nf]=off*A;nf+=1
            p+=1
        k=0
        for q in range(na):                                       # keep only fresh, before this minute's entries use them as targets
            i=act[q]
            if ns[m]-ns[int(Z[i,0])]>LIFE: continue
            act[k]=i;k+=1
        na=k
        k=0
        for q in range(nf):
            i=fk[q];s=fs[q]
            if ns[m]-ns[int(Z[i,0])]>LIFE: continue
            d=Z[i,1];top=Z[i,2]+s;bot=Z[i,3]+s;e=top if d>0 else bot;far=bot if d>0 else top
            if (d>0 and l[m]<=e) or (d<0 and h[m]>=e):
                if (o[m]-far)*d<=0: continue
                px=min(e,o[m]) if d>0 else max(e,o[m])
                best=1e18
                for r in range(na):
                    j=act[r]
                    if Z[j,1]==-d:
                        te=Z[j,3] if d>0 else Z[j,2]; g=(te-px)*d
                        if g>=mind and g<best: best=g
                if best>1e17: continue
                res=np.nan;poke=0.;x=m;why=0.
                while x<n and ns[x]<ns[m]+DAY:
                    if (d>0 and l[x]<far) or (d<0 and h[x]>far): poke=1.
                    if x>m and ((h[x]-px) if d>0 else (px-l[x]))>=best: res=best;why=1.;break
                    if end3[x] and (c[x]-far)*d<0: res=(c[x]-px)*d;why=2.;break
                    x+=1
                if why==0.: res=(c[min(x,n)-1]-px)*d
                tr.append((float(ns[m]),d,res,best,why,poke,abs(px-far),Z[i,4],Z[i,5],float(m)))
                continue
            fk[k]=i;fs[k]=s;k+=1
        nf=k
        k=0
        for q in range(na):                                       # touched zones leave the map
            i=act[q]
            if (Z[i,1]>0 and l[m]<=Z[i,2]) or (Z[i,1]<0 and h[m]>=Z[i,3]): continue
            act[k]=i;k+=1
        na=k
    return tr
@njit
def first(ns,o,h,l,c,atr,Z,LIFE,DAY):
    n=len(ns);nz=len(Z);out=[];act=np.empty(200000,np.int64);na=0;p=0;last=0.
    for m in range(1441,n):
        while p<nz and Z[p,0]<=m: act[na]=p;na+=1;p+=1
        k=0
        smp=ns[m]//(DAY//24)!=ns[m-1]//(DAY//24) and atr[m]>0
        u=1e18;w=1e18;u4=1e18;w4=1e18;nu=0;nd=0;px=o[m]
        for q in range(na):
            i=act[q]
            if ns[m]-ns[int(Z[i,0])]>LIFE: continue
            if smp:
                if Z[i,1]<0:
                    g=Z[i,3]-px
                    if g>0:
                        u=min(u,g); nu+=g<3*atr[m]
                        if Z[i,5]==240: u4=min(u4,g)
                else:
                    g=px-Z[i,2]
                    if g>0:
                        w=min(w,g); nd+=g<3*atr[m]
                        if Z[i,5]==240: w4=min(w4,g)
            act[k]=i;k+=1
        na=k
        if smp and u<1e17 and w<1e17:
            x=m;r=np.nan
            while x<n and ns[x]<ns[m]+2*DAY:
                a=h[x]>=px+u;b=l[x]<=px-w
                if a and b: break
                if a: r=1.;break
                if b: r=0.;break
                x+=1
            if r==r:
                s4=0. if (u4>1e17 and w4>1e17) else (1. if u4<w4 else -1.)
                out.append((float(ns[m]),r,w/(u+w),last,np.sign(px-c[m-60]),np.sign(px-c[m-1380]),s4,np.sign(float(nu-nd)),u,w,float(m)))
        k=0
        for q in range(na):
            i=act[q]
            if (Z[i,1]>0 and l[m]<=Z[i,2]) or (Z[i,1]<0 and h[m]>=Z[i,3]): last=Z[i,1];continue
            act[k]=i;k+=1
        na=k
    return out
S=pd.Timestamp("2021-01-01").value
PER=(("2012-20",lambda t:t<S),("2021-23",lambda t:t>=S))
day=lambda t:(t//(86400*10**9)).astype(int)
def tt(x): return x.mean()/x.std()*len(x)**.5
def dm(v,t): return pd.Series(v).groupby(day(t)).mean()
def ses(m): q=hr[m.astype(int)]; return np.where((q>=18)|(q<3),"Asia",np.where(q<8,"London","NewYork"))
for mind in(0.,10.):
    K={f:np.array(sim(ns,o,h,l,c,atr,end3,Z,f,mind,LIFE,DAY)) for f in(0.,-1.,-.5,.5,1.)}
    print(f"\n== TRADE, target at least ${mind*10:.0f} away")
    for nm,f in PER:
        for off,v in K.items():
            g=v[f(v[:,0])]; p=g[:,2]*10
            print(f"{nm} {'REAL' if off==0 else 'fake%+.1f'%off:9s} n {len(g):6d} reach target {np.mean(g[:,4]==1):.1%} broken {np.mean(g[:,4]==2):.1%} | before cost {p.mean():+.2f}$ (t {tt(dm(p,g[:,0])):+.1f}) after {p.mean()-4:+.2f}$ | med target ${np.median(g[:,3])*10:.0f} med zone ${np.median(g[:,6])*10:.0f}",flush=True)
        r=K[0.][f(K[0.][:,0])]; q=np.concatenate([K[k][f(K[k][:,0])] for k in K if k])
        d=(dm(r[:,2]*10,r[:,0])-dm(q[:,2]*10,q[:,0])).dropna(); print(f"   real minus fake {d.mean():+.2f}$ t {tt(d):+.1f}")
        for w,x in(("REAL",r),("fake",q)):
            a=x[x[:,5]==1]; print(f"   {w} poked past block {len(a)/len(x):.1%}; of those still reached target {np.mean(a[:,4]==1):.1%}")
        for lab,key in(("session",ses),("tf",None),("type",None)):
            kr=ses(r[:,9]) if lab=="session" else (r[:,8] if lab=="tf" else np.where(r[:,7]==1,"FVG","OB")); kq=ses(q[:,9]) if lab=="session" else (q[:,8] if lab=="tf" else np.where(q[:,7]==1,"FVG","OB"))
            print("   by",lab,{str(u):f"{r[kr==u,2].mean()*10:+.2f} vs fake {q[kq==u,2].mean()*10:+.2f} (n {(kr==u).sum()})" for u in np.unique(kr)})
F=np.array(first(ns,o,h,l,c,atr,Z,LIFE,DAY)); np.save(sys.argv[2],F)
print("\n== WHICH ZONE FIRST")
CL=["last touched zone","1h move","24h move","nearer 4h zone","side with more zones"]
for nm,f in PER:
    g=F[f(F[:,0])]; near=np.where(g[:,2]>.5,g[:,1],1-g[:,1]); ex=np.maximum(g[:,2],1-g[:,2])
    print(f"{nm} n {len(g)} nearer zone hit first {near.mean():.1%}, fair odds from distance {ex.mean():.1%} (t {tt(dm(near-ex,g[:,0])):+.1f})")
    for j,w in enumerate(CL):
        s=g[:,3+j]; m=s!=0; e=s[m]*(g[m,1]-g[m,2]); hit=np.where(s[m]>0,g[m,1],1-g[m,1]).mean(); fair=np.where(s[m]>0,g[m,2],1-g[m,2]).mean()
        print(f"   {w:22s} right {hit:.1%} fair {fair:.1%} edge {e.mean()*100:+.2f} pts t {tt(dm(e,g[m,0])):+.1f} n {m.sum()}")
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss,roc_auc_score
lg=np.log(F[:,2]/(1-F[:,2])); X=np.c_[lg,F[:,3:8]]; a=F[:,0]<S
M=LogisticRegression(C=1.).fit(X[a],F[a,1]); p=M.predict_proba(X[~a])[:,1]; y=F[~a,1]; q=F[~a,2]
print(f"model 2021-23: log loss {log_loss(y,p):.5f} vs distance only {log_loss(y,q):.5f}; AUC {roc_auc_score(y,p):.4f} vs {roc_auc_score(y,q):.4f}; accuracy {np.mean((p>.5)==y):.2%} vs {np.mean((q>.5)==y):.2%}")
