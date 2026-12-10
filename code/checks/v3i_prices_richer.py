# Independent check of the extension note (paper/extension/exchange_note.tex): prop:prices (f), offers that depend on the whole vote profile.
# Written by a separate adversarial verifier from the note's statements, to try to refute them.
# Kept as the verifier wrote it apart from this header. Run with: python3 -I <this file>
# prop:prices(f): profile-contingent offers b_i(v) >= 0 at stopping profiles. Values (a,k) = a + k*eps, lexicographic.
import itertools, random

def monotone_families(n):
    subsets = list(range(1 << n))
    full = (1 << n) - 1
    fams = []
    # enumerate monotone boolean functions by brute force (n<=4: 2^16 candidates)
    for mask in range(1 << (1 << n)):
        if not (mask >> full) & 1: continue
        if mask & 1: continue
        ok = True
        for S in subsets:
            if (mask >> S) & 1:
                for i in range(n):
                    T = S | (1 << i)
                    if not (mask >> T) & 1: ok = False; break
                if not ok: break
        if ok: fams.append(mask)
    return fams

def formulas(n, W, q):
    full = (1 << n) - 1
    win = lambda S: (W >> S) & 1
    pos = lambda z: max(z, 0)
    PhiN = sum(pos(q[i]) for i in range(n) if win(1 << i))
    PhiC = min(sum(pos(q[i]) for i in range(n) if (J >> i) & 1) for J in range(1 << n) if not win(full ^ J))
    PhiK = pos(sum(q))
    return PhiN, PhiC, PhiK

random.seed(11)
Z = (0, 0)
def add(xs):
    xs = list(xs); return (sum(x[0] for x in xs), sum(x[1] for x in xs))
def solve(n, W, q, off):
    """off[(i,S)] for stopping profiles S (S = supporters bitmask). Returns list of undominated-NE profiles."""
    win = lambda S: (W >> S) & 1
    def pay(i, S):
        return (q[i], 0) if win(S) else off[(i, S)]
    und = []
    for i in range(n):
        others = [S for S in range(1 << n) if not (S >> i) & 1]
        sup = [pay(i, S | (1 << i)) for S in others]; opp = [pay(i, S) for S in others]
        sd = all(o >= s for o, s in zip(opp, sup)) and any(o > s for o, s in zip(opp, sup))
        od = all(s >= o for o, s in zip(opp, sup)) and any(s > o for o, s in zip(opp, sup))
        und.append((not sd, not od))
    out = []
    for S in range(1 << n):
        if all((und[i][0] if (S >> i) & 1 else und[i][1]) and pay(i, S ^ (1 << i)) <= pay(i, S) for i in range(n)):
            out.append(S)
    return out
def evaluate(n, W, q, off):
    win = lambda S: (W >> S) & 1
    E = solve(n, W, q, off)
    stops = [S for S in E if not win(S)]; takes = [S for S in E if win(S)]
    outl = lambda S: add(off[(i, S)] for i in range(n))
    rN = min(outl(S) for S in stops) if stops else None
    rC = max(outl(S) for S in stops) if (stops and not takes) else None
    best = max(outl(S) for S in range(1 << n) if not win(S))
    rK = best if best >= (sum(q), 0) else None
    return rN, rC, rK
vals = [(a, k) for a in (0, 1, 2) for k in (0, 1)]
# 1. exhaustive n=2
bad = 0; cases = 0
for W in monotone_families(2):
    stopping = [S for S in range(4) if not (W >> S) & 1]
    keys = [(i, S) for i in range(2) for S in stopping]
    for q in itertools.product([-1, 0, 1, 2], repeat=2):
        bN = bC = bK = None
        for combo in itertools.product(vals, repeat=len(keys)):
            off = dict(zip(keys, combo))
            rN, rC, rK = evaluate(2, W, q, off)
            if rN is not None and (bN is None or rN < bN): bN = rN
            if rC is not None and (bC is None or rC < bC): bC = rC
            if rK is not None and (bK is None or rK < bK): bK = rK
        PN, PC, PK = formulas(2, W, q); cases += 1
        if (bN[0], bC[0], bK[0]) != (PN, PN, PK):
            bad += 1; print("MISMATCH n=2", bin(W), q, bN, bC, bK, "formula N,C(simple),K", PN, PC, PK)
print("n=2 exhaustive richer offers: cases", cases, "mismatches", bad)
# 2. construction of (f) on all monotone games n<=4, random stakes; plus random search for cheaper offers (n=3)
badc = 0; cc = 0; cheaper = 0; tried = 0
for n in (2, 3, 4):
    for W in monotone_families(n):
        win = lambda S: (W >> S) & 1
        stopping = [S for S in range(1 << n) if not win(S)]
        for _ in range(6 if n < 4 else 2):
            q = tuple(random.choice([-2, -1, 0, 1, 2]) for _ in range(n))
            off = {}
            for S in stopping:
                for i in range(n):
                    if (S >> i) & 1: off[(i, S)] = Z
                    elif win(S | (1 << i)): off[(i, S)] = (max(q[i], 0), 1)
                    else: off[(i, S)] = (0, 1)
            E = solve(n, W, q, off)
            PN, PC, PK = formulas(n, W, q); cc += 1
            outl = add(off[(i, 0)] for i in range(n))
            if E != [0] or outl[0] != PN: badc += 1; print("CONSTRUCTION FAILS", n, bin(W), q, E, outl, PN)
            if n == 3:
                keys = [(i, S) for i in range(n) for S in stopping]
                for _ in range(4000):
                    off2 = {k: random.choice(vals) for k in keys}
                    rN, rC, rK = evaluate(n, W, q, off2); tried += 1
                    if (rN is not None and rN[0] < PN) or (rC is not None and rC[0] < PN) or (rK is not None and rK[0] < PK):
                        cheaper += 1; print("CHEAPER THAN BOUND", bin(W), q, off2, rN, rC, rK)
print("construction checked on", cc, "games; failures", badc, "| random richer offers tried (n=3)", tried, "below lower bound", cheaper)
