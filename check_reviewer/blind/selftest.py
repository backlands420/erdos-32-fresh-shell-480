import sys, itertools
sys.path.insert(0,'/tmp/rev32/code')
from rev32 import build, can_cover, P
def brute_min(N,par):
    ms,sets=build(N,par); offs=list(sets)
    for k in range(0,len(offs)+1):
        for comb in itertools.combinations(offs,k):
            if all(any(P[m+c] for c in comb) for m in ms): return k
def dfs_min(N,par):
    ms,sets=build(N,par); U=(1<<len(ms))-1
    k=0
    while can_cover(U,sets,k,[0]) is None: k+=1
    return k
bad=0
for N in range(5,90):
    for par in (0,1):
        b=brute_min(N,par); d=dfs_min(N,par)
        if b!=d: bad+=1; print("MISMATCH",N,par,b,d)
print("selftest done, mismatches:",bad, "example mins at N=89:",dfs_min(89,0),dfs_min(89,1))
