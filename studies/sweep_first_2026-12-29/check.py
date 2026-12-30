import sys
src=open("run.py").read(); exec(src[:src.index("V={k:F")]); r=F(0.,0.); q=np.concatenate([F(k,0.) for k in(-1.,-.5,.5,1.)])
bad=[0,0]; rng=np.random.default_rng(5)
for x in r[rng.choice(len(r),250,replace=False)]:      # separate plain code: old high, then sweep entry
    f=int(x[14]);d=x[1];A=x[15];z=B[int(x[13])];g=1 if d>0 else -1
    H=(-L3 if d>0 else H3); near=(-z[2] if d>0 else z[3]); far=(-z[3] if d>0 else z[2]); q3=b3[f]; best=None
    a=int(np.searchsorted(ns[s3],ns[f]-DAY))
    for p in range(max(a,10),q3-10):
        v=H[p]
        if v>far and v-near<=2*A and v==H[p-10:p+11].max() and H[p+1:q3].max()<v and (best is None or v<best): best=v
    want=x[3]
    if (best is None)!=(want!=want) or best is not None and abs((best-near)/A-want)>1e-6: bad[0]+=1;continue
    if best is None: continue
    e=int(np.searchsorted(ns,ns[f]+DAY)); hi,lo=(-l,-h) if d>0 else (h,l); cc=-c if d>0 else c; oo=-o if d>0 else o; res=np.nan
    w=[y for y in range(f,e) if hi[y]>=best]
    if w:
        for y in range(w[0],e-1):
            if end3[y] and cc[y]<best:
                st=hi[w[0]:y+1].max()+.01;px=oo[y+1]
                for m in range(y+1,e):
                    if hi[m]>=st: res=px-(st if m==y+1 else max(st,oo[m]));break
                    if m>y+1 and px-lo[m]>=10: res=10.;break
                else: res=px-cc[e-1]
                break
    if not(res!=res and x[11]!=x[11]) and not abs(res-x[11])<1e-6: bad[1]+=1
print("mismatches out of 250 (old high, sweep entry):",bad)
def reach(v):
    a=[];b=[];first=[]
    for x in v:
        f=int(x[14]);d=x[1];px=B[int(x[13])][2 if d>0 else 3] if v is R else o[f]
        e=max(f+2,int(np.searchsorted(ns,ns[f]+DAY)));up=(h[f+1:e].max()-px if d>0 else px-l[f+1:e].min());dn=(px-l[f:e].min() if d>0 else h[f:e].max()-px);a.append(up>=5);b.append(dn>=5)
    return np.mean(a),np.mean(b)
R=r[r[:,0]>=S]; print("2021-23 all blocks: went $50 our way at some point in 24h %.0f%%, $50 against %.0f%%"%tuple(100*v for v in reach(R)))
Q=q[q[:,0]>=S];Q=Q[rng.choice(len(Q),6000,replace=False)]; print("moved blocks: our way %.0f%%, against %.0f%%"%tuple(100*v for v in reach(Q)))
x=[v for v in r if abs(v[0]-pd.Timestamp("2021-02-18 11:36").value)<1 and v[1]<0][0];f=int(x[14]);print("block 32 old high",B[int(x[13])][3]+x[3]*x[15],"sweep trade",x[11]*10-4)
