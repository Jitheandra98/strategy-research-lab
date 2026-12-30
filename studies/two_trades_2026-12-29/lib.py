import os,sys,json
HERE=os.getcwd();os.chdir("../sweep_first_2026-12-29");src=open("run.py").read();exec(src[:src.index("V={k:F")].replace("HERE=os.getcwd()","H0=os.getcwd()").replace("os.chdir(HERE)","os.chdir(H0)"));os.chdir(HERE)
EX=((10.,7.),(10.,10.),(25.,7.),(25.,10.))
@njit
def t2(ns,o,h,l,c,x,px,g,S_,T_,DAY):
    n=len(ns);y=x;st=px-g*S_
    while y<n and ns[y]<ns[x]+DAY:
        if (l[y]<=st if g>0 else h[y]>=st): return -S_ if y==x else (min(st,o[y])-px if g>0 else px-max(st,o[y]))
        if y>x and ((h[y]-px) if g>0 else (px-l[y]))>=T_: return T_
        y+=1
    return (c[y-1]-px)*g
@njit
def ent(ns,o,h,l,c,end3,end5,b3,s3,H3,L3,PH,PL,B,r,off,lo_,DAY):
    n=len(ns);out=np.full((len(r),4,2),np.nan);two=np.zeros(len(r))
    for q in range(len(r)):
        i=int(r[q,13]);f=int(r[q,14]);d=r[q,1];A=r[q,15];s=off*0.
        near0=B[i,2] if d>0 else B[i,3];far0=B[i,3] if d>0 else B[i,2]
        m0=int(B[i,0]);s=off*atr_[m0];near=near0+s;far=far0+s;e=f
        while e<n and ns[e]<ns[f]+DAY: e+=1
        out[q,0,0]=f;out[q,0,1]=min(near,o[f]) if d>0 else max(near,o[f])
        if r[q,3]==r[q,3]:
            L=near-d*r[q,3]*A;done=False
            for x in range(f,e-1):
                if (l[x]<=L if d>0 else h[x]>=L): done=True
                if done and end3[x] and (c[x]-L)*d>0: out[q,1,0]=x+1;out[q,1,1]=o[x+1];break
        pk=False
        for x in range(f,e-1):
            if (l[x]<far if d>0 else h[x]>far): pk=True
            if end5[x]:
                if (c[x]-far)*d<0: pk=True
                elif pk: out[q,2,0]=x+1;out[q,2,1]=o[x+1];break
        P=PH if d>0 else PL;k=np.searchsorted(P,b3[f]-10)-1;lv=np.nan;k0=k
        while k>=0 and ns[s3[P[k]]]>=ns[f]-DAY:
            v=H3[P[k]] if d>0 else L3[P[k]]
            if (v-near)*d>=.5*A and (lv!=lv or (lv-v)*d>0): lv=v
            k-=1
        if lv!=lv: continue
        cnt=0;k=k0
        while k>=0 and ns[s3[P[k]]]>=ns[f]-DAY:
            v=H3[P[k]] if d>0 else L3[P[k]]
            cnt+=abs(v-lv)<=.25*A;k-=1
        two[q]=cnt>=2;lv+=lo_*A;st=0
        for x in range(f,e):
            if st==0:
                if end5[x] and (c[x]-lv)*d>0: st=1
            elif st==1:
                if ((h[x]-lv) if d>0 else (lv-l[x]))>=.5*A: st=2
            elif (l[x]<=lv if d>0 else h[x]>=lv):
                out[q,3,0]=x;out[q,3,1]=min(lv,o[x]) if d>0 else max(lv,o[x]);break
    return out,two
@njit
def score(ns,o,h,l,c,x,p,d,S_,T_,DAY):
    r=np.full(len(x),np.nan)
    for i in range(len(x)):
        if x[i]==x[i]: r[i]=t2(ns,o,h,l,c,int(x[i]),p[i],d[i],S_,T_,DAY)*10-4
    return r
import inspect
# numba needs atr as a global constant array
atr_=atr
R={k:F(k,0.) for k in(0.,-1.,-.5,.5,1.)}
E={k:ent(ns,o,h,l,c,end3,end5,b3,s3,H3,L3,PH,PL,B,R[k],k,0.,DAY) for k in R}
LV=[ent(ns,o,h,l,c,end3,end5,b3,s3,H3,L3,PH,PL,B,R[0.],0.,v,DAY)[0] for v in(-.5,.5)]
