# Separate plain re-walk of 300 random blocks: first-visit result, far-edge stop, 1 ATR stop.
import sys
src=open("inside.py").read(); exec(src[:src.index('if __name__=="__main__":')])
r=np.array(walk(ns,o,h,l,c,atr,end5,sid,b3,e3,O3,C3,H3,L3,B,flag,0.,LIFE,DAY)); bad=[0,0,0]
for q in r[np.random.default_rng(3).choice(len(r),300,replace=False)]:
    z=B[int(q[13])];d=z[1];a=int(z[0]);g=1 if d>0 else -1
    lo,hi=(l,h) if d>0 else (-h,-l); cl=c*g; near=z[2] if d>0 else -z[3]; far=z[3] if d>0 else -z[2]
    f=a+int(np.argmax(lo[a:]<=near)); px=min(near,o[f]*g); A=atr[f]; e=int(np.searchsorted(ns,ns[f]+DAY)); I=np.arange(f,e)
    first=lambda m:(int(I[np.argmax(m)]) if m.any() else 10**12)
    up=first((hi[I]-near>=A)&(I>f)); br=first(end5[I]&(cl[I]<far)); k=0. if min(up,br)==10**12 else (3. if br<up else 1.+float((lo[f:up+1]<far).any()))
    bad[0]+=k!=q[1] or f!=int(q[14])
    for n,st,col in((1,far,7),(2,far-A,10)):
        t=first((hi[I]-px>=10)&(I>f)); s=first(lo[I]<st); v=cl[e-1]-px if min(t,s)==10**12 else (10. if t<s else ((min(st,o[s]*g) if s>f else st)-px)); bad[n]+=abs(v-q[col])>1e-6
print("mismatches out of 300 (visit result, far-edge stop, 1 ATR stop):",bad)
