import sys
s=open('run.py').read(); exec(s[:s.index("@njit")])
@njit
def go(ns,h,l,c,atr,en,H3,L3,K,MIN):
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
            lv=H3[i] if d==1 else L3[i]
            if (c[a-1]-lv)*d>=0: continue
            q=a; top=0.; T=ns[a]+1440*MIN; st=False
            while q<len(ns) and ns[q]<T:
                up=(h[q]-lv) if d==1 else (lv-l[q]); dn=(l[q]-lv) if d==1 else (lv-h[q])
                if top>=3*A and top-dn>=A and up<=top: st=True;break
                top=max(top,up); q+=1
            if not st: continue
            low=1e9; e=q; new=0; T=ns[q]+1440*MIN
            while e<len(ns) and ns[e]<T:
                up=(h[e]-lv) if d==1 else (lv-l[e]); dn=(l[e]-lv) if d==1 else (lv-h[e])
                if up>top: new=1;break
                low=min(low,dn); e+=1
            out.append((float(ns[q]),low/A,top/A,float(new)))
    return out
v=np.array(go(ns,h,l,c,atr,en,H3,L3,10,M)); S=pd.Timestamp("2021-01-01").value
v=pd.DataFrame(v,columns=["t","low","top","new"]).drop_duplicates(["t"]); 
for n,x in(("2012-20",v[v.t<S]),("2021-23",v[v.t>=S])):
    r=x[x.new==1]; dep=1-r.low/r.top
    print(n,"pullbacks",len(x),"went back over the top",round(x.new.mean(),3))
    print("  all: turned before old high & new top",round(((x.new==1)&(x.low>.1)).mean(),3),"at it (+-0.1 ATR)",round(((x.new==1)&(x.low.abs()<=.1)).mean(),3),"past it then new top",round(((x.new==1)&(x.low<-.1)).mean(),3),"no new top in 24h",round((x.new==0).mean(),3))
    print("  turning depth quartiles %",(dep.quantile([.25,.5,.75])*100).round().tolist())
    hst=np.histogram(dep*100,bins=np.arange(10,161,5))[0]/len(dep)*100; print("  share per 5% depth from 10%:",hst.round(1).tolist())
    g=lambda c0:np.mean(abs(r.low-(1-c0)*r.top)<=.1)
    for nm,c0 in(("38.2",.382),("50",.5),("61.8",.618),("78.6",.786),("old high",1.)):
        near=np.mean([g(c0+o) for o in(-.08,-.05,.05,.08)]); print(f"  within 0.1 ATR of {nm}: {g(c0):.2%} vs neighbours {near:.2%}")
s2=s[s.index("@njit"):s.index("S=pd.Timestamp")].replace("float(ex),A,float(d)))","float(ex),deep,float(d)))"); exec(s2)
w=np.array(go(ns,h,l,c,atr,en,H3,L3,3,0.,M)); W=w[w[:,1]==1,4]
print("touches that then moved 1 ATR our way",len(W),"depth past level, ATR quartiles",np.quantile(W,[.25,.5,.75]).round(2),"| share of all touches that broke 1 ATR first",round((w[:,1]==-1).mean(),3))
