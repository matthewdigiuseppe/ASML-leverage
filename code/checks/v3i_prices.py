# Independent check of the extension note (paper/extension/exchange_note.tex): prop:prices (a)-(c) on every monotone decision rule with 2 to 4 members, offers with exact infinitesimals.
# Written by a separate adversarial verifier from the note's statements, to try to refute them.
# Kept as the verifier wrote it apart from this header. Run with: python3 -I <this file>
# Independent brute force of prop:prices. Offers carry an infinitesimal part: value (a,k) = a + k*eps, compared lexicographically.
import itertools, random, sys
random.seed(7)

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

def analyse(n, W, q, offers):
    """offers: tuple of (a,k). Returns (exists_eq_stop, exists_eq_take, exists_eq)."""
    full = (1 << n) - 1
    win = lambda S: (W >> S) & 1
    Z = (0, 0)
    def pay(i, S):  # S = set of supporters
        if win(S): return (q[i], 0)
        return Z if (S >> i) & 1 else offers[i]
    # undominated strategies
    und = []
    for i in range(n):
        others = [S for S in range(1 << n) if not (S >> i) & 1]
        sup = [pay(i, S | (1 << i)) for S in others]
        opp = [pay(i, S) for S in others]
        sup_dom = all(o >= s for o, s in zip(opp, sup)) and any(o > s for o, s in zip(opp, sup))
        opp_dom = all(s >= o for o, s in zip(opp, sup)) and any(s > o for o, s in zip(opp, sup))
        und.append((not sup_dom, not opp_dom))  # (support allowed, oppose allowed)
    st = tk = False
    for S in range(1 << n):
        ok = True
        for i in range(n):
            supp = (S >> i) & 1
            if supp and not und[i][0]: ok = False; break
            if (not supp) and not und[i][1]: ok = False; break
            if pay(i, S ^ (1 << i)) > pay(i, S): ok = False; break
        if ok:
            if win(S): tk = True
            else: st = True
    return st, tk

def formulas(n, W, q):
    full = (1 << n) - 1
    win = lambda S: (W >> S) & 1
    pos = lambda z: max(z, 0)
    PhiN = sum(pos(q[i]) for i in range(n) if win(1 << i))
    PhiC = min(sum(pos(q[i]) for i in range(n) if (J >> i) & 1) for J in range(1 << n) if not win(full ^ J))
    PhiK = pos(sum(q))
    return PhiN, PhiC, PhiK

def brute(n, W, q, amax):
    vals = [(a, k) for a in range(0, amax + 1) for k in (0, 1)]
    bestN = bestC = bestK = None
    full = (1 << n) - 1
    win = lambda S: (W >> S) & 1
    for offers in itertools.product(vals, repeat=n):
        st, tk = analyse(n, W, q, offers)
        # outlay: paid to opposers if stopped. For N: cheapest stopping equilibrium outlay; use total of offers to opposers in eq.
        # Simplify: lower-bound outlay by computing actual payments in the cheapest stopping eq.
        if st:
            # recompute cheapest stopping eq outlay
            c = cheapest_stop_outlay(n, W, q, offers)
            if bestN is None or c < bestN: bestN = c
        if st and not tk:
            c = dearest_stop_outlay(n, W, q, offers)  # worst case eq for Washington (it cannot select)
            c2 = cheapest_stop_outlay(n, W, q, offers)
            if bestC is None or c2 < bestC[0]: bestC = (c2, c)
        # K: members maximise joint payoff, tie -> status quo
        tot = (sum(o[0] for o in offers), sum(o[1] for o in offers))
        if (sum(q), 0) <= tot:
            if bestK is None or tot < bestK: bestK = tot
    return bestN, bestC, bestK

def eqs(n, W, q, offers):
    win = lambda S: (W >> S) & 1
    Z = (0, 0)
    def pay(i, S):
        if win(S): return (q[i], 0)
        return Z if (S >> i) & 1 else offers[i]
    und = []
    for i in range(n):
        others = [S for S in range(1 << n) if not (S >> i) & 1]
        sup = [pay(i, S | (1 << i)) for S in others]
        opp = [pay(i, S) for S in others]
        sup_dom = all(o >= s for o, s in zip(opp, sup)) and any(o > s for o, s in zip(opp, sup))
        opp_dom = all(s >= o for o, s in zip(opp, sup)) and any(s > o for o, s in zip(opp, sup))
        und.append((not sup_dom, not opp_dom))
    out = []
    for S in range(1 << n):
        ok = True
        for i in range(n):
            supp = (S >> i) & 1
            if supp and not und[i][0]: ok = False; break
            if (not supp) and not und[i][1]: ok = False; break
            if pay(i, S ^ (1 << i)) > pay(i, S): ok = False; break
        if ok: out.append(S)
    return out

def outlay(n, offers, S):
    return (sum(offers[i][0] for i in range(n) if not (S >> i) & 1), sum(offers[i][1] for i in range(n) if not (S >> i) & 1))
def cheapest_stop_outlay(n, W, q, offers):
    return min(outlay(n, offers, S) for S in eqs(n, W, q, offers) if not (W >> S) & 1)
def dearest_stop_outlay(n, W, q, offers):
    return max(outlay(n, offers, S) for S in eqs(n, W, q, offers) if not (W >> S) & 1)

bad = 0; cases = 0
stats = dict(dummy=0, single=0)
for n in (2, 3, 4):
    fams = monotone_families(n)
    print("n", n, "monotone simple games", len(fams), flush=True)
    for W in fams:
        reps = {2: 30, 3: 12, 4: 2}[n]
        for _ in range(reps):
            q = tuple(random.choice([-2, -1, 0, 1, 2]) for _ in range(n))
            amax = 2
            bN, bC, bK = brute(n, W, q, amax)
            PN, PC, PK = formulas(n, W, q)
            cases += 1
            # exact check: real part of minimal outlay equals formula
            got = (bN[0], bC[0][0], bK[0])
            if got != (PN, PC, PK):
                bad += 1
                if bad < 15: print("MISMATCH n", n, "W", bin(W), "q", q, "brute", bN, bC, bK, "formula", PN, PC, PK)
print("cases", cases, "mismatches", bad)
