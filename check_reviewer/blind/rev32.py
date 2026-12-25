#!/usr/bin/env python3
"""Independent reviewer for Erdos #32 fresh-shell claim F(N)=12, 421<=N<=480.
Usage: rev32.py witness TABLE.json | rev32.py lb N [N...] | rev32.py logs SAT BNB TABLE
"""
import sys, json, time

def sieve(n):
    s = bytearray([1])*(n+1); s[0]=s[1]=0
    for i in range(2,int(n**.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return s
P = sieve(5000)

def covers(N, C):
    return [m for m in range(1,N+1) if not any(P[m+c] for c in C)]

def witness(path):
    T = json.load(open(path)); bad=[]
    keys = sorted(int(k) for k in T)
    assert keys == list(range(421,481)), keys
    for N in keys:
        C = T[str(N)]; R=(N-1)//2
        ok = (len(C)==12 and len(set(C))==12 and all(isinstance(c,int) and 0<=c<=R for c in C)
              and not covers(N,C))
        if not ok: bad.append((N,C,covers(N,C)))
    print("witness: checked", len(keys), "bad:", bad)

def min_cover_atmost(N, parity, k, timeout=600):
    """Is there a set of <=k offsets c in [0,(N-1)//2] with c%2==parity covering
    every m in [3..N] (if parity==0: odd m) / [4..N] (parity==1: even m)?
    Returns (status, solution)."""
    from ortools.sat.python import cp_model
    R=(N-1)//2
    offs=[c for c in range(R+1) if c%2==parity]
    ms=[m for m in range(3 if parity==0 else 4, N+1) if m%2!=parity]
    mdl=cp_model.CpModel(); x={c:mdl.NewBoolVar(f"x{c}") for c in offs}
    for m in ms:
        cand=[x[c] for c in offs if P[m+c]]
        if not cand: return ("INFEASIBLE-trivial",None)
        mdl.AddBoolOr(cand)
    mdl.Add(sum(x.values())<=k)
    s=cp_model.CpSolver(); s.parameters.num_workers=1; s.parameters.max_time_in_seconds=timeout
    st=s.Solve(mdl)
    sol=[c for c in offs if s.Value(x[c])] if st in (cp_model.OPTIMAL,cp_model.FEASIBLE) else None
    return (s.StatusName(st), sol)

def lb(Ns):
    for N in Ns:
        out={"N":N}
        for par,name in ((0,"E"),(1,"O")):
            t=time.time(); st,sol=min_cover_atmost(N,par,5)
            out[name+"5"]=st; out[name+"5_t"]=round(time.time()-t,1)
            if sol is not None: out[name+"5_sol"]=sol
            # sanity: 6 should be feasible (consistent with UB 12)
            t=time.time(); st6,sol6=min_cover_atmost(N,par,6)
            out[name+"6"]=st6; out[name+"6_t"]=round(time.time()-t,1)
        print(json.dumps(out), flush=True)

if __name__=="__main__":
    if sys.argv[1]=="witness": witness(sys.argv[2])
    elif sys.argv[1]=="lb": lb([int(a) for a in sys.argv[2:]])

# ---- Own exact search (no external solver): can k sets cover the universe? ----
def build(N, parity):
    R=(N-1)//2
    offs=[c for c in range(R+1) if c%2==parity]
    ms=[m for m in range(3 if parity==0 else 4, N+1) if m%2!=parity]
    idx={m:i for i,m in enumerate(ms)}
    sets={c: sum(1<<idx[m] for m in ms if P[m+c]) for c in offs}
    return ms, sets

def can_cover(U, sets, k, stats):
    """Exact DFS. U: bitmask of uncovered elements; sets: dict name->mask (allowed sets).
    Branch on the uncovered element contained in the fewest allowed sets; every cover
    must contain one of those sets, so branching is complete. After trying set s and
    failing, s is removed from later sibling branches (complete: any cover using s
    was already explored)."""
    stats[0]+=1
    if U==0: return []
    if k==0: return None
    live={c:m&U for c,m in sets.items() if m&U}
    if not live: return None
    cnt=U.bit_count()
    best=sorted((m.bit_count() for m in live.values()), reverse=True)
    if sum(best[:k])<cnt: return None
    # element with fewest covering sets
    bestE=None; bestN=10**9; u=U
    while u:
        low=u&-u; u^=low
        n=sum(1 for m in live.values() if m&low)
        if n<bestN: bestN=n; bestE=low
        if n==0: return None
    cands=sorted((c for c,m in live.items() if m&bestE), key=lambda c:-live[c].bit_count())
    avail=dict(live)
    for c in cands:
        r=can_cover(U & ~live[c], avail, k-1, stats)
        if r is not None: return [c]+r
        del avail[c]
    return None

def lb_dfs(Ns):
    for N in Ns:
        out={"N":N}
        for par,name in ((0,"E"),(1,"O")):
            ms,sets=build(N,par); U=(1<<len(ms))-1
            for k in (5,6):
                st=[0]; t=time.time(); r=can_cover(U,sets,k,st)
                if r is not None:  # independently re-check the found cover
                    assert all(any(P[m+c] for c in r) for m in ms)
                out[f"{name}{k}"]="SAT" if r is not None else "UNSAT"
                out[f"{name}{k}_nodes"]=st[0]; out[f"{name}{k}_t"]=round(time.time()-t,1)
        print(json.dumps(out), flush=True)

if __name__=="__main__" and sys.argv[1]=="dfs": lb_dfs([int(a) for a in sys.argv[2:]])
