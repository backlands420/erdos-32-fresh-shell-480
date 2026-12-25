# Independent exact lower bound for F(N), no SAT.  Lemma used (simpler, no case split):
# odd m>=3 can only be covered by even c (odd+odd = even >= 4), even m>=4 only by odd c (even+even >= 4).
# Hence |C| >= minE(N) + minO(N), where minE = min #even offsets in [0,H] covering all odd m in [3,N],
# minO = min #odd offsets in [1,H] covering all even m in [4,N].  Exact set-cover branch-and-bound below.
import sys, time, json
def isp(n):
    if n<2: return False
    if n%2==0: return n==2
    i=3
    while i*i<=n:
        if n%i==0: return False
        i+=2
    return True
class SC:
    def __init__(s, offs, targets):
        s.offs=offs; s.T=targets; s.n=len(offs)
        s.mask=[sum(1<<j for j,t in enumerate(targets) if isp(t+c)) for c in offs]   # set -> elements
        s.cov=[sum(1<<i for i,c in enumerate(offs) if isp(t+c)) for t in targets]     # element -> sets
        s.nodes=0
    def exists(s, r):
        full=(1<<len(s.T))-1; s.nodes=0
        return s._rec(full, r, (1<<s.n)-1, [])
    def _rec(s, unc, r, allowed, chosen):
        s.nodes+=1
        if unc==0: s.wit=list(chosen); return True
        if r==0: return False
        # bound: sum of r largest residual coverages
        gains=sorted(((unc & s.mask[i]).bit_count() for i in range(s.n) if allowed>>i&1), reverse=True)
        if sum(gains[:r]) < unc.bit_count(): return False
        # branch element: fewest allowed covering sets
        best=None; bc=10**9; u=unc
        while u:
            low=u & -u; j=low.bit_length()-1; u^=low
            c=(s.cov[j] & allowed).bit_count()
            if c<bc:
                bc=c; best=j
                if c==0: return False
        cand=s.cov[best] & allowed
        while cand:
            low=cand & -cand; i=low.bit_length()-1; cand^=low
            chosen.append(i)
            if s._rec(unc & ~s.mask[i], r-1, allowed & ~low, chosen): return True
            chosen.pop()
            allowed &= ~low
        return False
    def minimum(s, start=0):
        r=start
        while not s.exists(r): r+=1
        return r, [s.offs[i] for i in s.wit]
def halves(N):
    H=(N-1)//2
    E=SC(list(range(0,H+1,2)), list(range(3,N+1,2)))
    O=SC(list(range(1,H+1,2)), list(range(4,N+1,2)))
    return E,O
if __name__=='__main__':
    for N in [int(x) for x in sys.argv[1].split(',')]:
        E,O=halves(N); res=[N]
        for X in (E,O):
            t=time.time(); e5=X.exists(5); n5=X.nodes; e6=X.exists(6)
            assert e6 and all(any(isp(t+X.offs[i]) for i in X.wit) for t in X.T)
            res.append(dict(no5=not e5,nodes5=n5,has6=e6,w6=[X.offs[i] for i in X.wit],sec=round(time.time()-t,1)))
        print(json.dumps(res),flush=True)
