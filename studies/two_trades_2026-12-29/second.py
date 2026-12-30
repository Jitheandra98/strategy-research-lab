exec(open("lib.py").read())
@njit
def sec(ns,o,h,l,c,atr,end5,b3,s3,H3,L3,PH,PL,r,x0s,lo_,DAY):
    out=np.full((len(r),4),np.nan)
    for q in range(len(r)):
        if x0s[q]!=x0s[q]: continue
        x0=int(x0s[q]);d=r[q,1];A=atr[x0];P=PH if d>0 else PL;b=b3[x0];g=-d          # d<0 sell: look at lows
        if not A>0: continue
        k=np.searchsorted(P,b-10)-1;lv=np.nan;cnt=0;ext=1e18;j=b-1
        while k>=0 and ns[s3[P[k]]]>=ns[x0]-DAY:
            p=P[k];v=-H3[p] if d>0 else L3[p]
            while j>p: ext=min(ext,(-H3[j] if d>0 else L3[j]));j-=1
            if ext>v and ((-o[x0] if d>0 else o[x0])-v)>=.5*A:
                if lv!=lv: lv=v;cnt=1
                elif lv-v<=.25*A: cnt+=1
            k-=1
        if lv!=lv: continue
        L=(-lv if d>0 else lv)+lo_*A;st=0;x=x0;out[q,2]=cnt;out[q,3]=L
        while x<len(ns) and ns[x]<ns[x0]+DAY:
            if st==0:
                if end5[x] and (c[x]-L)*d>0: st=1
            elif st==1:
                if ((h[x]-L) if d>0 else (L-l[x]))>=A: st=2
            elif (l[x]<=L if d>0 else h[x]>=L): out[q,0]=x;out[q,1]=min(L,o[x]) if d>0 else max(L,o[x]);break
            x+=1
    return out
r=R[0.];en=E[0.][0];G={k:sec(ns,o,h,l,c,atr,end5,b3,s3,H3,L3,PH,PL,r,en[:,2,0],k,DAY) for k in(0.,-.5,.5)};s=G[0.]
A=json.load(open("../block_picker_2026-12-29/answers.json"));T=np.array([x.split(":")[1][0]=="T" for x in open("../block_picker_2026-12-29/picks_round1.txt").read().split("\n") if x])
idx=np.array([(lambda q:q[np.argmin([abs(r[u,9]*10-4-a["net"]) for u in q])])(np.flatnonzero(r[:,0]==a["ns"])) for a in A])
q=idx[31];x=int(s[q,0]);print("block 32 second trade:",ny[x],"sell",round(s[q,1],2),"lows",s[q,2],"worst after",h[x:x+1380].max(),"low after",l[x:x+1380].min())
rng=np.random.default_rng(4);tt=lambda v,y:(lambda m:m.mean()/m.std()*len(m)**.5)(pd.Series(v).groupby((y//(86400*10**9)).astype(int)).mean())
for nm,w in(("2012-20",r[:,0]<S),("2021-23",r[:,0]>=S)):
    lo,hi=(1500,np.searchsorted(ns,S)) if nm=="2012-20" else (np.searchsorted(ns,S),len(ns)-1500);print("===",nm)
    for S_,T_ in EX:
        for lab,mn in(("E nearest low",1),("E2 two lows",2)):
            m=w&~np.isnan(s[:,0])&(s[:,2]>=mn);v=score(ns,o,h,l,c,s[m,0],s[m,1],r[m,1],S_,T_,DAY);y=ns[s[m,0].astype(int)].astype(float)
            cc=np.concatenate([(lambda a,mm:score(ns,o,h,l,c,a[mm,0],a[mm,1],r[mm,1],S_,T_,DAY))(G[k],w&~np.isnan(G[k][:,0])&(G[k][:,2]>=mn)) for k in(-.5,.5)])
            rx=rng.integers(lo,hi,60000);z=score(ns,o,h,l,c,rx.astype(float),o[rx],rng.choice(r[m,1],60000),S_,T_,DAY)
            print(f" ${S_*10:.0f}/${T_*10:.0f} {lab:14s} n {len(v)} win {np.mean(v>0):.1%} net {v.mean():+.2f}$ (t {tt(v,y):+.1f}) | random {np.mean(z>0):.1%} {z.mean():+.2f}$ | moved level {cc.mean():+.2f}$ (z {(v.mean()-cc.mean())/(v.var()/len(v)+cc.var()/len(cc))**.5:+.1f})")
for S_,T_ in EX:
    v=score(ns,o,h,l,c,s[idx,0],s[idx,1],r[idx,1],S_,T_,DAY);print(f"my exits ${S_*10:.0f}/${T_*10:.0f} E: takes {np.nansum(v[T]):+.0f} ({(~np.isnan(v[T])).sum()}, {(v[T]>0).sum()} wins) skips {np.nansum(v[~T]):+.0f} ({(~np.isnan(v[~T])).sum()}, {(v[~T]>0).sum()} wins)")
# separate plain re-walk of exits and of E's break-run-return on random cases
bad=[0,0]
for q in rng.choice(np.flatnonzero(~np.isnan(s[:,0])),200,replace=False):
    x0=int(en[q,2,0]);d=r[q,1];L=s[q,3];at=atr[x0];e=int(np.searchsorted(ns,ns[x0]+DAY));sg=1 if d>0 else -1
    c_,h_,l_=(c*sg,h,l) if 0 else (None,h,l); a=[y for y in range(x0,e) if end5[y] and (c[y]-L)*d>0][0]
    b_=[y for y in range(a+1,e) if ((h[y]-L) if d>0 else (L-l[y]))>=at][0]; z=[y for y in range(b_+1,e) if (l[y]<=L if d>0 else h[y]>=L)][0]; bad[0]+=z!=int(s[q,0])
    px=s[q,1];e=int(np.searchsorted(ns,ns[z]+DAY));res=None
    for y in range(z,e):
        if (px-l[y] if d>0 else h[y]-px)>=25: res=-25. if y==z else min(-25.,(o[y]-px)*d);break
        if y>z and (h[y]-px if d>0 else px-l[y])>=10: res=10.;break
    if res is None: res=(c[e-1]-px)*d
    bad[1]+=abs(res*10-4-score(ns,o,h,l,c,s[q:q+1,0],s[q:q+1,1],r[q:q+1,1],25.,10.,DAY)[0])>1e-6
print("mismatches out of 200 (second-trade entry, $250/$100 result):",bad)
