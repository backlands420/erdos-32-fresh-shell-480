# Erdős #32: exact fresh-shell minima F(N) = 12 for every 421 ≤ N ≤ 480

Partial, computational result. It does **not** touch the asymptotic question of #32.

As in the Erdős Problem a Day working report on #32 (§2), in our verified table for 3 ≤ N ≤ 320 (submission r5qbv2,
backlands420/erdos-32-fresh-shell-table) and in our extension to 321 ≤ N ≤ 420 (backlands420/erdos-32-fresh-shell-420),
for N ≥ 3 let

F(N) = min { |C| : C ⊆ {0, …, ⌊(N−1)/2⌋}, every 1 ≤ m ≤ N has some c ∈ C with m + c prime }.

**Result.** **F(N) = 12 for every N from 421 to 480** (60 new exact values). F is now known exactly for all 3 ≤ N ≤ 480,
and equals 12 on the whole range 319–480. An optimal 12-element C for every N is in `table_421_480.json`
(e.g. N = 480: C = {16, 20, 24, 47, 51, 55, 118, 120, 149, 151, 182, 213}).

## Lower bounds

Parity relaxation (re-proved by the blind reviewer): for odd m ≥ 3 and even m ≥ 4, m + c prime forces m + c odd, so c has
the opposite parity of m. Hence |C| ≥ minE(N) + minO(N), where minE is the fewest even offsets covering all odd 3 ≤ m ≤ N
and minO the fewest odd offsets covering all even 4 ≤ m ≤ N.

For every N in 421…480 the bound F(N) ≥ 12 is established by three independent exact methods (`RESULT.txt`):

1. **CaDiCaL 1.9.5 + totalizer** (pysat) on the full parity decomposition with the cases for offsets 0 and 1
   (`solvers/sat32.py`, `logs/sat_421_480.jsonl`; about 6 CPU-hours).
2. **Branch-and-bound** (pure Python, no SAT/LP; written by the reviewer of our 321–420 submission): exact minE = minO = 6
   for every N (`check_reviewer/bnb.py`, `check_reviewer/bnbrun.py`, `check_reviewer/bnb_421_480.jsonl`).
3. **Blind reviewer's own exact search** written from scratch for this range (separate Claude instance, no shared code):
   no 5 even and no 5 odd offsets suffice for any N; self-tested against brute force for every N = 5…89 (0 mismatches);
   HiGHS ILP agrees at N = 421 and 480 (`check_reviewer/blind/`).

`verify.py` (standard library) checks all 60 witnesses and that every N has three lower-bound methods; it writes `RESULT.txt`.

**Blind reviewer verdict: CORRECT** (witnesses, relaxation, own lower bound for all 60 N, consistency of both logs).

**Trust boundary:** no proof certificate (DRAT) for this range; the bound rests on three independent exact solvers.

Observation (not proved): F(N) = 12 on 319–480; the branch-and-bound alone also gives minE = minO = 6 with a 12-element cover
for every N up to 520 (not claimed here).

Reproduce: `pip install python-sat && python3 solvers/sat32.py par 421,422,...,480 x out.jsonl`;
`python3 check_reviewer/bnbrun.py 421 480 out.jsonl`; `python3 check_reviewer/blind/rev32.py dfs 421 422 ... 480`; `python3 verify.py`.

Tools: Claude Opus wrote and ran the programs. No human check is claimed.

## Second session (independent recheck, 25 Dec 2026)

A separate session, on another machine, ran `verify.py` (witnesses OK for all 60 N; output identical to `RESULT.txt`) and its own
exhaustive search (cover by the fewest even / odd offsets, written for the 321–420 extension): no 5 even offsets cover the odd
3 ≤ m ≤ N and no 5 odd offsets cover the even 4 ≤ m ≤ N, for N = 421 and N = 480 (about 36 and 61 million nodes per side).
It did not rerun the SAT solver or the other searches.
