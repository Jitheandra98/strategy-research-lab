import re
A="./research/loss_audit_2026-12-28/audit.py"
s=open(A).read(); exec(s[:s.index("def walk(")])
from tvie.hypotheses.spec import HypothesisSpec
HO,LO,CL,OP,NS=X.h,X.l,X.c,X.o,X.ns; M=60*10**9
atr=np.asarray(fs.atr,float); dns=df.index.as_unit("ns").asi8; dh,dl=df.high.to_numpy(),df.low.to_numpy()
SPLIT=pd.Timestamp("2021-01-01",tz="UTC").value
def out(a,ep,d,A,same):   # gross result in ATR and points; same=True: filled during minute a
    b=min(len(NS),int(np.searchsorted(NS,NS[a]+1440*M)))
    adv=(ep-LO[a:b]) if d==1 else (HO[a:b]-ep); fav=(HO[a:b]-ep) if d==1 else (ep-LO[a:b])
    if same: fav=fav.copy(); fav[0]=-1e9
    js=np.flatnonzero(adv>=A); jt=np.flatnonzero(fav>=A)
    s_=js[0] if len(js) else 10**9; t_=jt[0] if len(jt) else 10**9
    if s_<=t_ and s_<10**9: return -A
    if t_<10**9: return A
    return (CL[b-1]-ep)*d
ev=[]; twins=[]
for q,d in(("7_any_ob_first_touch_buy",1),("7_any_ob_first_touch_sell",-1)):
    sp=HypothesisSpec(**json.load(open(f"rules/owner/{q}.json"))); tr=signals(df,fs,sp)
    for sd in range(20):
        w=twin_trades(df,fs,tr,horizon=96,seed=50+sd,max_end_ns=CUT.value)
        for i in range(sd%10,len(w.start),10): twins.append((int(w.t_entry[i]),float(w.ep[i]),d,float(w.atr[i])))
    for i in range(len(tr.start)): ev.append((int(tr.t_entry[i]),float(tr.ep[i]),d,float(tr.atr[i]),int(tr.start[i])))
R={k:[] for k in("A","B","B-","C","D")}; feat=[]; give=[]; gone=0; nB=0
for t,ep,d,A,s0 in ev:
    if not A>0: continue
    a=int(np.searchsorted(NS,t)); e=min(len(NS),a+15)
    hit=np.flatnonzero((LO[a:e]<=ep) if d==1 else (HO[a:e]>=ep))
    if not len(hit) or a+hit[0]<300: continue
    a+=int(hit[0])
    if a+300>=len(NS) or NS[a+5]-NS[a]>10*M: continue
    r=out(a,ep,d,A,True); R["A"].append((t,r,A))
    pre=(CL[a-1]-CL[a-16])*-d/A
    lv=(dl if d==1 else dh)[max(0,s0-193):s0-1]; w=int((abs(lv-ep)<=.1*A).sum()); feat.append((t,r,A,pre,w))
    p=OP[a+5]; k="B" if (p-ep)*d>0 else "B-"; R[k].append((t,out(a+5,p,d,A,False),A)); nB+=1
    if k=="B": give.append((p-ep)*d/A)
    if d==1 and HO[a+1:a+5].max()-ep>=A or d==-1 and ep-LO[a+1:a+5].min()>=A: gone+=1
    L=LO[a-240:a].min() if d==1 else HO[a-240:a].max(); sw=np.flatnonzero((LO[a:a+30]<L) if d==1 else (HO[a:a+30]>L))
    if len(sw):
        z=a+int(sw[0]); bk=np.flatnonzero((CL[z:z+15]>L) if d==1 else (CL[z:z+15]<L))
        if len(bk): z+=int(bk[0])+1; R["C"].append((t,out(z,OP[z],d,A,False),A))
    fv=(HO[a+1:a+240]-ep) if d==1 else (ep-LO[a+1:a+240]); ad=(ep-LO[a:a+239]) if d==1 else (HO[a:a+239]-ep)
    j=np.flatnonzero(fv>=A)
    if len(j) and not (ad[:j[0]+1]>=A).any():
        z=a+1+int(j[0])+1; lim=ep+d*A/2; x=np.flatnonzero((LO[z:z+240]<=lim) if d==1 else (HO[z:z+240]>=lim))
        if len(x): z+=int(x[0]); R["D"].append((t,out(z,lim,d,A,True),A))
R["R"]=[(t,out(int(np.searchsorted(NS,t)),ep,d,A,False),A) for t,ep,d,A in twins if A>0]
def show(n,v):
    v=np.array(v,float); o=[]
    for m in(v[:,0]<SPLIT,v[:,0]>=SPLIT):
        g=v[m]; x=g[:,1]*10; nt=x-4
        o.append(f"n {len(g):5d} win {np.mean(x>0):.1%} before {x.mean():+6.2f}$ ({np.mean(g[:,1]/g[:,2]):+.3f} ATR, t {np.mean(g[:,1]/g[:,2])/np.std(g[:,1]/g[:,2])*len(g)**.5:+.1f}) after {nt.mean():+6.2f}$")
    print(f"{n:28s}"," | ".join(o),flush=True)
for k,n in(("R","random"),("A","A touch"),("B","B 5m reaction for us"),("B-","B- 5m against us"),("C","C sweep and back"),("D","D half-way dip")): show(n,R[k])
print("5-min reaction: with us",len(R["B"])/nB,"price given up by waiting (ATR) median",np.median(give),"mean",np.mean(give),"| full 1 ATR move finished within 5 min",gone/nB)
F=np.array(feat); q=np.quantile(F[F[:,0]<SPLIT,3],[1/3,2/3])
for n,m in(("E slow arrival",F[:,3]<=q[0]),("E middle",(F[:,3]>q[0])&(F[:,3]<=q[1])),("E fast arrival",F[:,3]>q[1]),("F no wick match",F[:,4]==0),("F 1 wick",F[:,4]==1),("F 2+ wicks",F[:,4]>=2)): show(n,F[m])
print("median ATR points dev/val",[round(float(np.median(F[m,2])),2) for m in(F[:,0]<SPLIT,F[:,0]>=SPLIT)])
# G Asia zone
ix=pd.to_datetime(NS,utc=True).tz_convert("America/New_York"); hr=ix.hour.to_numpy(); day=(ix+pd.Timedelta(hours=6)).tz_localize(None).normalize()
g=pd.DataFrame(dict(h=HO,l=LO,c=CL,o=OP,hr=hr,day=day)); D=[]
for dd,x in g.groupby("day"):
    a_=x[(x.hr>=18)|(x.hr<3)]; lo_=x[(x.hr>=3)&(x.hr<8)]; ny=x[(x.hr>=8)&(x.hr<16)]
    if len(a_)<300 or len(lo_)<200 or len(ny)<300: continue
    D.append((dd,a_.h.max(),a_.l.min(),lo_.h.max(),lo_.l.min(),ny.o.iloc[0],x.h.max()-x.l.min(),ny.h.to_numpy(),ny.l.to_numpy(),ny.c.iloc[-1]))
def brk(H,L,z): 
    u=np.flatnonzero(z[7]>H); w=np.flatnonzero(z[8]<L); iu=u[0] if len(u) else 10**9; iw=w[0] if len(w) else 10**9
    if min(iu,iw)==10**9: return 0,None
    return (1,z[9]-H) if iu<=iw else (-1,L-z[9])
real=[brk(z[1],z[2],z) for z in D]; med=pd.Series([z[6] for z in D]).rolling(20,min_periods=1).median().shift(1).bfill().to_numpy(); fake=[]
for i,z in enumerate(D):
    for _ in range(10):
        j=int(rng.integers(len(D))); y=D[j]; fake.append(brk(z[5]+(y[1]-y[5])/med[j]*med[i],z[5]+(y[2]-y[5])/med[j]*med[i],z))
ld=[z[3]>z[1] or z[4]<z[2] for z in D]; r=np.array([a!=0 for a,_ in real])
print("\nG days",len(D),"NY outside Asia zone",r.mean(),"| other day's zone",np.mean([a!=0 for a,_ in fake]),"| London already outside",np.mean(ld),"| NY breaks when London did not",r[~np.array(ld)].mean(), "n",(~np.array(ld)).sum())
new=[(b,m) for (a,b),z,m in zip(real,D,med) if a!=0 and z[2]<=z[5]<=z[1]]
v=np.array([b/m for b,m in new]); print("NY opens inside, then breaks: n",len(v),"ends beyond the level",np.mean(v>0),"mean move (share of a day's range)",v.mean(),"t",v.mean()/v.std()*len(v)**.5)
