import sys
src=open("run.py").read(); exec(src[:src.index("@njit\ndef sim(")])
s5,e5=bars(ns//(5*MN)); end5=np.zeros(len(ns),bool); end5[e5-1]=True
O3,C3,H3,L3=o[s3],c[e3-1],np.maximum.reduceat(h,s3),np.minimum.reduceat(l,s3); b3=np.searchsorted(s3,np.arange(len(ns)),side="right")-1
H5,L5=np.maximum.reduceat(h,s5),np.minimum.reduceat(l,s5); b5=np.searchsorted(s5,np.arange(len(ns)),side="right")-1
sid=np.where((hr>=18)|(hr<3),0,np.where(hr<8,1,2))+3*((loc+6*60*MN)//(1440*MN))
B=Z[(Z[:,5]==5)&(Z[:,4]==0)]; G=Z[(Z[:,5]==3)&(Z[:,4]==1)]
# drop exact duplicate blocks (internal and swing versions of the same candle)
B=B[np.sort(np.unique(B[:,1:4],axis=0,return_index=True)[1])]; B=B[np.argsort(B[:,0],kind="stable")]
flag=np.zeros(len(B)); g0=G[:,0]
for i,(cr,d,t,bt) in enumerate(B[:,:4]):
    k=b5[int(cr)-1]
    while k>0 and not(H5[k]==t and L5[k]==bt): k-=1
    a,b=np.searchsorted(g0,[s5[k],cr+1]); q=G[a:b]; flag[i]=((q[:,1]==d)&(q[:,3]<=t)&(q[:,2]>=bt)).any()
print("5m order blocks",len(B),"with 3m gap",f"{flag.mean():.1%}")
@njit
def walk(ns,o,h,l,c,atr,end5,sid,b3,e3,O3,C3,H3,L3,B,flag,off,LIFE,DAY):
    n=len(ns);out=[]
    for i in range(len(B)):
        m0=int(B[i,0]);d=B[i,1]
        if m0>=n or not atr[m0]>0: continue
        s=off*atr[m0];near=(B[i,2] if d>0 else B[i,3])+s;far=(B[i,3] if d>0 else B[i,2])+s
        if (c[m0-1]-near)*d<=0: continue
        f=-1
        for x in range(m0,n):
            if ns[x]-ns[m0]>LIFE: break
            if (d>0 and l[x]<=near) or (d<0 and h[x]>=near): f=x;break
        if f<0 or (o[f]-far)*d<=0 or not atr[f]>0: continue
        A=atr[f];px=min(near,o[f]) if d>0 else max(near,o[f])
        poke=0.;kind=0.;x=f                                   # 1 inside+moved 2 wicked+moved 3 cancelled 0 undecided
        while x<n and ns[x]<ns[f]+DAY:
            if (l[x]<far if d>0 else h[x]>far): poke=1.
            if x>f and ((h[x]-near) if d>0 else (near-l[x]))>=A: kind=1.+poke;break
            if end5[x] and (c[x]-far)*d<0: kind=3.;break
            x+=1
        stopx=x
        late=-9.                                              # cancelled then touched again in a later session
        if kind==3.:
            y=x+1;away=False
            while y<n and ns[y]-ns[m0]<=LIFE:
                if away and sid[y]!=sid[x] and (l[y]<=near if d>0 else h[y]>=near):
                    late=0.;w=y
                    while w<n and ns[w]<ns[y]+DAY:
                        if ((near-l[w]) if d>0 else (h[w]-near))>=A: late=-1.;break
                        if w>y and ((h[w]-near) if d>0 else (near-l[w]))>=A: late=1.;break
                        w+=1
                    break
                if ((h[y]-near) if d>0 else (near-l[y]))>=.5*A: away=True
                elif away and (l[y]<=near if d>0 else h[y]>=near): away=False   # same-session touch: needs to leave again
                y+=1
        R=np.zeros(6)
        for v in range(5):
            stp=far-d*(0. if v<2 else (.5 if v==2 else (1. if v==3 else 2.)))*A;y=f;r=np.nan
            while y<n and ns[y]<ns[f]+DAY:
                if v!=1 and (l[y]<stp if d>0 else h[y]>stp): r=((min(stp,o[y]) if d>0 else max(stp,o[y]))-px)*d if y>f else (stp-px)*d;break
                if y>f and ((h[y]-px) if d>0 else (px-l[y]))>=10: r=10.;break
                if v==1 and end5[y] and (c[y]-far)*d<0: r=(c[y]-px)*d;break
                y+=1
            if r!=r: r=(c[min(y,n)-1]-px)*d
            R[v]=r
        sw=0.;R[5]=np.nan;k=b3[f]                              # my swing: red then green (buy), green then red (sell)
        while k+1<len(e3) and e3[k+1]<=stopx+1:
            if (C3[k]-O3[k])*d<0 and (C3[k+1]-O3[k+1])*d>0:
                ex=min(L3[k],L3[k+1]) if d>0 else max(H3[k],H3[k+1])
                if (ex-near)*d<=0:
                    sw=2. if (ex-far)*d<0 else 1.
                    y=e3[k+1]
                    if y<n:
                        p=o[y];st=ex;r=np.nan;t0=ns[y]
                        while y<n and ns[y]<t0+DAY:
                            if (l[y]<st if d>0 else h[y]>st): r=((min(st,o[y]) if d>0 else max(st,o[y]))-p)*d;break
                            if ((h[y]-p) if d>0 else (p-l[y]))>=10: r=10.;break
                            y+=1
                        R[5]=r if r==r else (c[min(y,n)-1]-p)*d
                    break
            k+=1
        out.append((float(ns[f]),kind,late,sw,flag[i],abs(px-far),A,R[0],R[1],R[2],R[3],R[4],R[5],float(i),float(f)))
    return out
S=pd.Timestamp("2021-01-01").value; day=lambda t:(t//(86400*10**9)).astype(int)
dm=lambda v,t:pd.Series(v).groupby(day(t)).mean()
def cmp(r,q,fn,sel=None):
    if sel is not None: r=r[sel(r)];q=q[sel(q)]
    x=(dm(fn(r),r[:,0])-dm(fn(q),q[:,0])).dropna(); return x.mean()/x.std()*len(x)**.5
if __name__=="__main__":
    V={k:np.array(walk(ns,o,h,l,c,atr,end5,sid,b3,e3,O3,C3,H3,L3,B,flag,k,LIFE,DAY)) for k in(0.,-1.,-.5,.5,1.)}
    N=["stop at far edge","5m close past edge","0.5 ATR past","1 ATR past","2 ATR past","3m swing entry"]
    for nm,f in(("2012-20",lambda t:t<S),("2021-23",lambda t:t>=S)):
        r=V[0.][f(V[0.][:,0])];q=np.concatenate([V[k][f(V[k][:,0])] for k in V if k])
        print(f"\n=== {nm}: real {len(r)} fake {len(q)} | median block ${np.median(r[:,5])*10:.0f}, 1 ATR ${np.median(r[:,6])*10:.0f}")
        def row(lab,fn,sel=None):
            a=r if sel is None else r[sel(r)];b=q if sel is None else q[sel(q)]
            print(f"  {lab:48s} real {fn(a).mean():.1%} fake {fn(b).mean():.1%} t {cmp(r,q,fn,sel):+.1f} n {len(a)}")
        for v,lab in((1,"stayed inside, then moved"),(2,"wicked out, then moved"),(3,"cancelled"),(0,"undecided in 24h")): row(lab,lambda x,v=v:(x[:,1]==v).astype(float))
        row("cancelled -> touched again in a later session",lambda x:(x[:,2]>-9).astype(float),lambda x:x[:,1]==3)
        row("   ...and then moved our way",lambda x:(x[:,2]==1).astype(float),lambda x:(x[:,1]==3)&(np.abs(x[:,2])==1))
        row("3m swing formed at the block",lambda x:(x[:,3]>0).astype(float))
        for g in(1,0):
            row(f"moved ({'with' if g else 'no'} 3m gap)",lambda x:np.isin(x[:,1],(1,2)).astype(float),lambda x,g=g:x[:,4]==g)
        for g in(None,1,0):
            print("  $100 target,", "all blocks" if g is None else("with 3m gap" if g else "no 3m gap"))
            for j,lab in enumerate(N):
                sel=lambda x:~np.isnan(x[:,7+j])&((x[:,4]==g) if g is not None else True)
                a,b=r[sel(r)],q[sel(q)];y=dm(a[:,7+j]*10-4,a[:,0])
                print(f"    {lab:20s} win {np.mean(a[:,7+j]>0):.1%} net {a[:,7+j].mean()*10-4:+.2f}$ (day t {y.mean()/y.std()*len(y)**.5:+.1f}) fake {b[:,7+j].mean()*10-4:+.2f}$ real-fake t {cmp(r,q,lambda x:x[:,7+j]*10,sel):+.1f} n {len(a)}")
