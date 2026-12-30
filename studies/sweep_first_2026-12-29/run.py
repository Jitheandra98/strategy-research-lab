import os,sys,json,re
HERE=os.getcwd(); os.chdir("../zone_to_zone_2026-12-29"); src=open("inside.py").read(); exec(src[:src.index('if __name__=="__main__":')]); os.chdir(HERE)
end3=np.zeros(len(ns),bool); end3[e3-1]=True
def piv(H,K=10):
    w=pd.Series(H).rolling(2*K+1,center=True).max().to_numpy(); return np.flatnonzero(H==w)
PH,PL=piv(H3),piv(-L3)
@njit
def tr(ns,o,h,l,c,x,px,g,st,e):
    y=x
    while y<e:
        if (l[y]<=st if g>0 else h[y]>=st):
            f=st if y==x else (min(st,o[y]) if g>0 else max(st,o[y])); return (f-px)*g
        if y>x and ((h[y]-px) if g>0 else (px-l[y]))>=10: return 10.
        y+=1
    return (c[e-1]-px)*g
@njit
def go(ns,o,h,l,c,atr,end3,b3,e3,s3,H3,L3,PH,PL,B,off,lo_,LIFE,DAY):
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
        if f<1500 or (o[f]-far)*d<=0 or not atr[f]>0: continue
        A=atr[f];px=min(near,o[f]) if d>0 else max(near,o[f])
        if abs(near-far)<.5: continue
        e=f
        while e<n and ns[e]<ns[f]+DAY: e+=1
        # old high/low beyond the block, confirmed (10 later 3m candles closed) and not passed since
        P=PL if d>0 else PH; k=np.searchsorted(P,b3[f])-1; lv=np.nan; ext=-1e18; j=b3[f]-1; swept=0.
        while k>=0 and ns[s3[P[k]]]>=ns[f]-DAY:
            p=P[k]
            v=L3[p] if d>0 else H3[p]
            while j>p: ext=max(ext,(-L3[j] if d>0 else H3[j])); j-=1
            vv=-v if d>0 else v; nn=(-near) if d>0 else near; ff=(-far) if d>0 else far
            if p+10<b3[f]:
                if ext<vv and vv>ff and vv-nn<=2*A and (lv!=lv or vv<lv): lv=vv
            k-=1
        # a 24h-old pivot passed during the last hour?
        q=b3[f]; rec=-1e18
        for w in range(max(0,q-20),q): rec=max(rec,(-L3[w] if d>0 else H3[w]))
        k=np.searchsorted(P,q-20)-1; ext=-1e18; j=q-21
        while k>=0 and ns[s3[P[k]]]>=ns[f]-DAY:
            p=P[k]; vv=-L3[p] if d>0 else H3[p]
            while j>p: ext=max(ext,(-L3[j] if d>0 else H3[j])); j-=1
            if p+10<q-20 and ext<vv and rec>vv: swept=1.;break
            k-=1
        R=np.full(6,np.nan); R[0]=tr(ns,o,h,l,c,f,px,d,far-d*.5*A,e); tm=np.nan
        sym=0.
        for x in range(f,e):
            if ((px-l[x]) if d>0 else (h[x]-px))>=A: sym=-1.;break
            if x>f and ((h[x]-px) if d>0 else (px-l[x]))>=A: sym=1.;break
        if lv==lv:
            L=(-lv if d>0 else lv)-d*lo_*A          # lo_ moves the level away from the block (control)
            R[1]=tr(ns,o,h,l,c,f,px,d,L-d*.25*A,e)
            done=False
            for x in range(f,e):
                if not done and (l[x]<=L if d>0 else h[x]>=L):
                    done=True; q0=min(L,o[x]) if d>0 else max(L,o[x]); R[3]=tr(ns,o,h,l,c,x,q0,d,L-d*A if (q0-(L-d*A))*d>0 else q0-d*A,e); sx=l[x] if d>0 else h[x]; tm=x-f
                if done:
                    sx=min(sx,l[x]) if d>0 else max(sx,h[x])
                    if end3[x] and (c[x]-L)*d>0 and x+1<e: R[2]=tr(ns,o,h,l,c,x+1,o[x+1],d,sx-d*.01,e);break
        out.append((float(ns[f]),d,sym,abs(lv-(-near if d>0 else near))/A if lv==lv else np.nan,swept,(c[f-1]-c[f-15])*-d/A,float(ns[f]-ns[m0])/3.6e12,abs(near-far)/A,(o[f]-o[f-1380])*d/A,R[0],R[1],R[2],R[3],float(i),float(f),A,tm,(1. if lv==lv else 0.)))
    return out
F=lambda off,lo_:np.array(go(ns,o,h,l,c,atr,end3,b3,e3,s3,H3,L3,PH,PL,B,off,lo_,LIFE,DAY))
V={k:F(k,0.) for k in(0.,-1.,-.5,.5,1.)}; Lm,Lp=F(0.,-.3),F(0.,.3)
N=["1 touch, stop past block","2 touch, stop past old high","3 wait for the sweep","4 sell at the old high"]
def t(x,ti): y=dm(x,ti); return y.mean()/y.std()*len(y)**.5
def diff(a,b,j):
    a=a[~np.isnan(a[:,j])];b=b[~np.isnan(b[:,j])];x=(dm(a[:,j]*10,a[:,0])-dm(b[:,j]*10,b[:,0])).dropna();return x.mean()/x.std()*len(x)**.5
if __name__=="__main__":
    PER=(("2012-20",lambda v:v[v[:,0]<S]),("2021-23",lambda v:v[v[:,0]>=S]))
    for nm,p in PER:
        r=p(V[0.]);q=np.concatenate([p(V[k]) for k in V if k]);hv=r[r[:,17]==1];qh=q[q[:,17]==1]; lq=np.concatenate([p(Lm),p(Lp)])
        print(f"\n=== {nm}: {len(r)} blocks, old high/low waiting beyond the block in {len(hv)/len(r):.0%}")
        for j in range(4):
            a=hv[~np.isnan(hv[:,9+j])];b=qh[~np.isnan(qh[:,9+j])];g=lq[~np.isnan(lq[:,9+j])]
            s=f"  {N[j]:28s} n {len(a)} win {np.mean(a[:,9+j]>0):.0%} net {a[:,9+j].mean()*10-4:+.2f}$ (t {t(a[:,9+j]*10-4,a[:,0]):+.1f}) | moved block {b[:,9+j].mean()*10-4:+.2f}$ (real-moved t {diff(a,b,9+j):+.1f})"
            print(s+(f" | moved high {g[:,9+j].mean()*10-4:+.2f}$ (t {diff(a,g,9+j):+.1f})" if j else ""))
        z=hv[hv[:,9]<0]; print(f"  losing touches later saved by waiting: of {len(z)}, sweep entry won {np.mean(z[:,11]>0):.0%}, no entry {np.mean(np.isnan(z[:,11])):.0%}")
        print("  WHAT CANCELS (1 ATR for before 1 ATR against)  all",f"{np.mean(r[r[:,2]!=0,2]>0):.1%} moved blocks {np.mean(q[q[:,2]!=0,2]>0):.1%}")
        r=r[r[:,2]!=0]; w=r[:,2]>0; u=r[:,14].astype(int); se=np.where((hr[u]>=18)|(hr[u]<3),0,np.where(hr[u]<8,1,2))
        def two(lab,a,b): 
            x,y=w[a],w[b];print(f"    {lab:52s} {x.mean():.1%} vs {y.mean():.1%}  z {(x.mean()-y.mean())/(x.var()/len(x)+y.var()/len(y))**.5:+.1f}")
        two("old high waiting beyond / none",r[:,17]==1,r[:,17]==0); two("high swept in last hour / not",r[:,4]==1,r[:,4]==0)
        for lab,k in(("fast / slow into block",5),("old / young block",6),("tall / thin block",7),("with / against the 24h move",8)):
            a,b=np.quantile(r[:,k],[1/3,2/3]);two(lab,r[:,k]>=b,r[:,k]<=a)
        for k,lab in enumerate(("Asia","London","New York")): two(lab+" / other sessions",se==k,se!=k)
    A=json.load(open("../block_picker_2026-12-29/answers.json"));T=[x.split(":")[1][0]=="T" for x in open("../block_picker_2026-12-29/picks_round1.txt").read().split("\n") if x]
    r=V[0.];tot=np.zeros((2,4));cnt=np.zeros((2,4),int);print("\nMy blocks: # pick | high waiting | rule1 rule2 rule3 rule4 ($ net)")
    for i,(a,b) in enumerate(zip(A,T)):
        x=r[r[:,0]==a["ns"]]; x=x[np.argmin([abs(v[9]*10-4-a["net"]) for v in x])]; vals=x[9:13]*10-4
        for j in range(4):
            if vals[j]==vals[j]: tot[int(b),j]+=vals[j];cnt[int(b),j]+=1
        print(i+1,"T" if b else "S","yes" if x[17] else "no",np.round(vals,0),"sweep after min" if x[17] else "",x[16])
    print("takes total/count",np.round(tot[1]),cnt[1],"skips",np.round(tot[0]),cnt[0])
    x=np.searchsorted(ns,A[31]["ns"]);y=x+np.argmax(h[x:x+240]);print("block 32: touch",ny[x],"left highs 24h max",h[x-1380:x].max(),"after high",h[y],ny[y],"24h low",l[x:x+1380].min())
