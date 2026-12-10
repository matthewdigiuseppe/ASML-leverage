# Independent check of the extension note (paper/extension/exchange_note.tex): the Council rows of tab:xprices and every entry of tab:xexample.
# Written by a separate adversarial verifier from the note's statements, to try to refute them.
# Kept as the verifier wrote it apart from this header. Run with: python3 -I <this file>
import itertools, numpy as np
P = dict(DE=18.47, FR=15.18, IT=13.19, ES=10.86, PL=8.29, RO=4.21, NL=4.02, BE=2.63, CZ=2.42, PT=2.38,
         SE=2.34, GR=2.30, HU=2.11, AT=2.03, BG=1.42, DK=1.32, FI=1.24, SK=1.21, IE=1.20, HR=0.86,
         LT=0.64, SI=0.47, LV=0.41, EE=0.30, CY=0.22, LU=0.15, MT=0.13)
names = list(P); n = len(names)
w = {k: int(round(P[k]*100)) for k in P}
print("members", n, "sum pop", sum(w.values())/100)
def phiC(q):
    """exact: min cost of blocking coalition: >=13 members, or >=4 members with pop > 35.00. DP over (count capped at 13, pop capped at 3501)."""
    INF = 1e18
    dp = {(0, 0): (0.0, ())}
    for k in names:
        new = dict(dp)
        for (c_, s_), (cost, mem) in dp.items():
            key = (min(c_+1, 13), min(s_+w[k], 3501))
            v = cost + max(q[k], 0)
            if v < new.get(key, (INF,))[0] - 1e-15: new[key] = (v, mem + (k,))
        dp = new
    best = min(((v, mem, key) for key, (v, mem) in dp.items() if key[0] >= 13 or (key[0] >= 4 and key[1] > 3500)), key=lambda t: t[0])
    return best
front = ["PL", "LT", "LV", "EE", "FI", "RO"]; east13 = front + ["SE", "DK", "CZ", "SK", "HU", "BG", "HR"]
print("frontline pop", sum(P[k] for k in front), "east13 pop", round(sum(P[k] for k in east13), 2))
qe = {k: 1/27 for k in P}; b = phiC(qe); print("equal:", round(b[0], 4), b[1], b[2])
tot = sum(P.values())
qp = {k: P[k]/tot for k in P}; b = phiC(qp); print("pop-prop:", round(b[0], 4), b[1])
rest = sum(P[k] for k in P if k not in front)
qf = {k: (0 if k in front else P[k]/rest) for k in P}; b = phiC(qf); print("frontline zero (renormalised):", round(b[0], 4), b[1], "| not renormalised:", round(b[0]*rest/100, 4))
rest = sum(P[k] for k in P if k not in east13)
q13 = {k: (0 if k in east13 else P[k]/rest) for k in P}; b = phiC(q13); print("east13 zero:", round(b[0], 4))
# full enumeration cross-check of the DP for the equal-stakes and pop cases restricted to sizes: brute force all 2^27 too big; check 4-member coalitions directly
four = [cmb for cmb in itertools.combinations(names, 4) if sum(w[k] for k in cmb) > 3500]
print("4-member blocking coalitions:", len(four), "| containing DE,FR,IT:", sum(1 for c in four if {"DE","FR","IT"} <= set(c)),
      "| not containing all three:", sum(1 for c in four if not {"DE","FR","IT"} <= set(c)), "e.g.", [c for c in four if not {"DE","FR","IT"} <= set(c)][:3])
three = [cmb for cmb in itertools.combinations(names, 3) if sum(w[k] for k in cmb) > 3500]; print("3-member sets >35% (do not block):", len(three))
# pop-prop: cheapest pop-route coalition cost
INFp = min(sum(w[k] for k in cmb) for r in (4,) for cmb in itertools.combinations(names, r) if sum(w[k] for k in cmb) > 3500)
print("cheapest 4-member >35 pop:", INFp/100)

# ---- Table 2
h = lambda x: x*x/2; s = lambda b: b/2; nu = 0.5
tau = lambda y: np.maximum(y, nu*y)
def threat(q):
    xs = np.append(np.linspace(0, 6, 600001), q if 0 <= q <= 6 else 0)
    F = -tau(q-xs) - h(xs); i = F.argmax(); return xs[i], q-xs[i], F[i]
def bestex(Q0):
    xs_, ys_, Pi = threat(Q0)
    best = (-1e9,)
    for b in np.linspace(0, 2, 18001):
        xs = np.linspace(0, 2, 6001)
        y = np.maximum(ys_ + s(b), Q0 - b - xs)
        U = -tau(y) - h(xs); i = U.argmax()
        if U[i] > best[0]: best = (U[i], b, xs[i], y[i])
    return xs_, ys_, Pi, best
for Q0 in (-1.0, 0.8, 1.6):
    xs_, ys_, Pi, (Psi, b, x, y) = bestex(Q0)
    tempt = threat(Q0 - b)[2] - Psi
    print(f"Q0={Q0}: x*={xs_:.3f} y*={ys_:.3f} Pi*={Pi:.3f} | b={b:.3f} x={x:.3f} y={y:.3f} gain={Psi-Pi:.3f} temptation={tempt:.3f}")
