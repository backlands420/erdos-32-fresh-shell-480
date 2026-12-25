# Standard library only: checks every witness in table_421_480.json and that, for every N in 421..480, the lower bound 12
# is established by three independent methods in the logs.
import json
def isprime(n):
    if n<2: return False
    i=2
    while i*i<=n:
        if n%i==0: return False
        i+=1
    return True
T={int(k):v for k,v in json.load(open('table_421_480.json')).items()}
for N in range(421,481):
    C=T[N]; H=(N-1)//2
    assert len(C)==12 and len(set(C))==12 and all(0<=c<=H for c in C)
    assert all(any(isprime(m+c) for c in C) for m in range(1,N+1)), N
lb={N:set() for N in range(421,481)}
for l in open('logs/sat_421_480.jsonl'):
    r=json.loads(l); assert r[1]==12; lb[r[0]].add('CaDiCaL+totalizer')
for l in open('check_reviewer/bnb_421_480.jsonl'):
    r=json.loads(l); assert r['minE']==6 and r['minO']==6  # exact minima: >=6 even offsets for odd m>=3, >=6 odd offsets for even m>=4
    lb[r['N']].add('branch-and-bound')
for l in open('check_reviewer/blind/dfs_all.jsonl'):
    r=json.loads(l); assert r['E5']=='UNSAT' and r['O5']=='UNSAT'; lb[r['N']].add('blind reviewer DFS')
for N in lb: assert len(lb[N])==3, (N,lb[N])
print('witnesses OK for N=421..480 (all F=12); every N has 3 independent lower-bound methods')
open('RESULT.txt','w').write('F(N)=12 for all 421<=N<=480\n'+'\n'.join('%d 12 %s'%(N,', '.join(sorted(lb[N]))) for N in sorted(lb))+'\n')
