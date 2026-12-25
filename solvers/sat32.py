# Referee's independent exact solver: SAT (CaDiCaL 1.9.5 via pysat) + totalizer cardinality.
# mode 'full': one model over all offsets 0..H.  mode 'par': parity decomposition (proved by referee).
import sys, json, time
from pysat.solvers import Solver
from pysat.card import ITotalizer
def isprime(n):
    if n < 2: return False
    if n % 2 == 0: return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0: return False
        i += 2
    return True
PR = [isprime(i) for i in range(4000)]

def minimum(offs, targets, forced_in=(), forced_out=(), start=0):
    """exact min |S|, S subset offs, every t in targets has s in S with t+s prime.
    returns (min, witness, list of k proved UNSAT)"""
    if not offs: return (0, [], []) if not targets else (None, None, [])
    var = {c: i + 1 for i, c in enumerate(offs)}
    cls = []
    for t in targets:
        cl = [var[c] for c in offs if PR[t + c]]
        if not cl: return None, None, []
        cls.append(cl)
    tot = ITotalizer(lits=list(var.values()), ubound=len(offs), top_id=len(offs))
    s = Solver(name='cadical195', bootstrap_with=cls + tot.cnf.clauses)
    for c in forced_in: s.add_clause([var[c]])
    for c in forced_out: s.add_clause([-var[c]])
    unsat = []
    for k in range(start, len(offs) + 1):
        ass = [-tot.rhs[k]] if k < len(offs) else []
        if s.solve(assumptions=ass):
            model = set(l for l in s.get_model() if l > 0)
            S = [c for c in offs if var[c] in model]
            assert len(S) <= k
            assert all(any(PR[t + c] for c in S) for t in targets)
            assert all(c in S for c in forced_in) and not any(c in S for c in forced_out)
            s.delete()
            return len(S), S, unsat
        unsat.append(k)
    s.delete()
    return None, None, unsat

def F_full(N):
    H = (N - 1) // 2
    v, S, uns = minimum(list(range(H + 1)), list(range(1, N + 1)))
    assert uns == list(range(v))
    return v, S

def F_par(N):
    H = (N - 1) // 2
    ev = list(range(0, H + 1, 2)); od = list(range(1, H + 1, 2))
    best = None; detail = {}
    for x0 in (0, 1):
        for x1 in (0, 1):
            # even offsets cover odd m (m=1 may instead be covered by offset 1 iff x1)
            tA = [m for m in range(1, N + 1, 2) if not (m == 1 and x1)]
            A = minimum(ev, tA, forced_in=[0] if x0 else [], forced_out=[] if x0 else [0])
            # odd offsets cover even m (m=2 may instead be covered by offset 0 iff x0)
            tB = [m for m in range(2, N + 1, 2) if not (m == 2 and x0)]
            B = minimum(od, tB, forced_in=[1] if x1 else [], forced_out=[] if x1 else [1])
            detail[(x0, x1)] = (A[0], B[0])
            if A[0] is None or B[0] is None: continue
            tot = A[0] + B[0]
            if best is None or tot < best[0]: best = (tot, sorted(A[1] + B[1]))
    # final direct check of combined witness
    C = best[1]
    assert all(any(PR[m + c] for c in C) for m in range(1, N + 1)) and max(C) <= H
    return best[0], C, {str(k): v for k, v in detail.items()}

if __name__ == '__main__':
    mode = sys.argv[1]; Ns = [int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] else list(range(int(sys.argv[2]), int(sys.argv[3]) + 1))
    out = open(sys.argv[-1], 'a')
    for N in Ns:
        t = time.time()
        r = F_full(N) if mode == 'full' else F_par(N)
        out.write(json.dumps([N, r[0], r[1], round(time.time() - t, 2)]) + '\n'); out.flush()
