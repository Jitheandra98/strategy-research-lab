# Checks after the main run. (1) re-walk 400 random trades with separate plain code. (2) UNPLANNED look: only big zones, like the ones in the video.
import sys
src=open("run.py").read(); exec(src[:src.index("for mind in(0.,10.):")])
V={(f,md):np.array(sim(ns,o,h,l,c,atr,end3,Z,f,md,LIFE,DAY)) for md in(0.,10.) for f in(0.,-1.,-.5,.5,1.)}
R=V[0.,0.]; rng=np.random.default_rng(1); bad=0; early=0; stale=0
born=ns[Z[:,0].astype(int)]
for r in R[rng.choice(len(R),400,replace=False)]:
    m=int(r[9]);d=r[1]
    cand=np.flatnonzero((Z[:,0]<=m)&(Z[:,1]==d)&(Z[:,5]==r[8])&(ns[m]-born<=LIFE)); hit=False
    for i in cand[::-1]:
        e=Z[i,2] if d>0 else Z[i,3]; far=Z[i,3] if d>0 else Z[i,2]; a=int(Z[i,0]); px=min(e,o[m]) if d>0 else max(e,o[m])
        if abs(abs(px-far)-r[6])>1e-9 or not ((l[m]<=e) if d>0 else (h[m]>=e)): continue
        if ((l[a:m]<=e).any() if d>0 else (h[a:m]>=e).any()): continue
        tgt=px+d*r[3]; res=None
        for x in range(m,len(ns)):
            if ns[x]>=ns[m]+DAY: res=(c[x-1]-px)*d;break
            if x>m and (h[x]>=tgt if d>0 else l[x]<=tgt): res=r[3];break
            last=x+1==len(ns) or ns[x+1]//(3*MN)!=ns[x]//(3*MN)
            if last and (c[x]-far)*d<0: res=(c[x]-px)*d;break
        if abs(res-r[2])<1e-6: hit=True;break
    bad+=not hit
print("400 random trades re-walked separately; not matching:",bad)
for md in(0.,10.):
    for H in(.5,1.):
        print(f"\nUNPLANNED: zone height at least {H} ATR(15m), target at least ${md*10:.0f}")
        for nm,f in PER:
            G={}
            for w,ks in(("REAL",[0.]),("fake",[-1.,-.5,.5,1.])):
                v=np.concatenate([V[k,md][f(V[k,md][:,0])] for k in ks]); v=v[v[:,6]>=H*atr[v[:,9].astype(int)]]; G[w]=v; p=v[:,2]*10
                print(f"  {nm} {w} n {len(v):5d} target {np.mean(v[:,4]==1):.1%} broken {np.mean(v[:,4]==2):.1%} before {p.mean():+.2f}$ after {p.mean()-4:+.2f}$ (t before {tt(dm(p,v[:,0])):+.1f}) med zone ${np.median(v[:,6])*10:.0f} target ${np.median(v[:,3])*10:.0f}")
            d=(dm(G["REAL"][:,2]*10,G["REAL"][:,0])-dm(G["fake"][:,2]*10,G["fake"][:,0])).dropna(); print(f"     real minus fake {d.mean():+.2f}$ t {tt(d):+.1f}")
