A="./research/loss_audit_2026-12-28/audit.py"
s=open(A).read(); exec(s[:s.index("def walk(")])
np.savez(sys.argv[1],ns=X.ns,o=X.o,h=X.h,l=X.l,c=X.c,t15=df.index.as_unit("ns").asi8,atr=np.asarray(fs.atr,float))
