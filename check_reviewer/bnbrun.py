# exact half minima minE(N), minO(N) with the reviewer's branch-and-bound; lower bound F(N) >= minE+minO; witness union patched for m=1,2.
import sys, json, time
from bnb import halves, isp
a,b=int(sys.argv[1]),int(sys.argv[2]); out=open(sys.argv[3],'a')
for N in range(a,b+1):
    t=time.time(); E,O=halves(N); mE,wE=E.minimum(4); mO,wO=O.minimum(4); H=(N-1)//2
    ok=lambda C: all(any(isp(m+c) for c in C) for m in range(1,N+1))
    C=sorted(set(wE+wO)); patched=False
    if not ok(C):
        patched=True
        for x in range(H+1):
            if ok(C+[x]): C=sorted(C+[x]); break
    out.write(json.dumps(dict(N=N,minE=mE,minO=mO,lb=mE+mO,ub=len(C),C=C,patched=patched,sec=round(time.time()-t,1)))+'\n'); out.flush()
