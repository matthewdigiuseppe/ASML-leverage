# Independent check of the extension note (paper/extension/exchange_note.tex): a three-member example in which coordination raises the price and lowers Europe's joint payoff.
# Written by a separate adversarial verifier from the note's statements, to try to refute them.
# Kept as the verifier wrote it apart from this header and the path of the file it reuses. Run with: python3 -I <this file>
import itertools
import os
# reuse the definitions of v3i_prices.py (everything above its main loop)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v3i_prices.py')).read().split("bad = 0; cases = 0")[0]
exec(src)
n = 3; W = sum(1 << S for S in range(8) if bin(S).count('1') >= 2)   # simple majority
q = (5, 5, -20); vU = 4
print("formulas (N,C,K):", formulas(n, W, q))
vals = [(a, k) for a in range(0, 7) for k in (0, 1)]
bestN = bestC = None
for off in itertools.product(vals, repeat=3):
    E = eqs(n, W, q, off)
    st = [S for S in E if not (W >> S) & 1]; tk = [S for S in E if (W >> S) & 1]
    if st:
        c = min(outlay(n, off, S) for S in st)
        if bestN is None or c < bestN[0]: bestN = (c, off)
        if not tk and (bestC is None or c < bestC[0]): bestC = (c, off)
print("brute: cheapest stop in some eq", bestN, "| in every eq", bestC)
E0 = eqs(n, W, q, ((0,0),)*3)
print("zero offers: undominated NE supporter sets", [bin(S) for S in E0], "-> alpha taken:", [bool((W >> S) & 1) for S in E0], "joint payoff if taken", sum(q))
print(f"v_U={vU}: under N Washington stops at ~0 -> Europe ~0; under C price 5 > v_U -> not stopped -> Europe {sum(q)}; 'value of coordination' = {sum(q)} vs Phi_C-Phi_N = 5")
