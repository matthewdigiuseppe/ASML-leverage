# Independent check of the extension note (paper/extension/exchange_note.tex): prop:pooling accounting and rem:capacity (partners acting as one, and examples with partners acting separately).
# Written by a separate adversarial verifier from the note's statements, to try to refute them.
# Kept as the verifier wrote it apart from this header. Run with: python3 -I <this file>
import random, itertools
from fractions import Fraction as Fr
random.seed(5)
pos = lambda z: max(z, 0)
# identity
bad = 0
for _ in range(200000):
    z = Fr(random.randint(-50, 50), 7); t = Fr(random.randint(0, 60), 5)
    if pos(z) - min(t, pos(-z)) != pos(z+t) - t: bad += 1
print("identity failures", bad, "of 200000")
# prop:pooling (a),(b),(c) from primitives: rent paid to decider = pos(premium of decider); loss of a member = fall in aligned payoff less rise in rent received
cnt = dict(pos=0, neg=0, zero=0); bad = 0; N = 20000
for _ in range(N):
    n = random.randint(2, 4)
    Q = [Fr(random.randint(-8, 8), 2) for _ in range(n)]; u = [Fr(random.randint(0, 6), 2) for _ in range(n)]; d = [Fr(random.randint(0, 8), 2) for _ in range(n)]
    g = 0
    # national: withdraw everything; decider g gets rent pos(Q_g) before, pos(Q_g+d_g) after
    lossN = sum(u) + sum(d) - (pos(Q[g] + d[g]) - pos(Q[g]))
    BN = sum(u) + sum(d[1:]) + min(d[g], pos(-Q[g]))
    lossK = sum(u) + sum(d) - (pos(sum(Q) + sum(d)) - pos(sum(Q)))
    BK = sum(u) + min(sum(d), pos(-sum(Q)))
    if lossN != BN or lossK != BK: bad += 1
    payN = pos(Q[g]) - lossN; payK = pos(sum(Q)) - lossK
    Qw = sum(Q) + sum(d); Qwg = Q[g] + d[g]; Qwm = Qw - Qwg
    G = payK - payN
    if G != pos(Qw) - pos(Qwg) or payN != pos(Qwg) - sum(u) - sum(d): bad += 1
    if (G > 0) != (Qw > 0 and Qwm > 0) or (G < 0) != (Qwg > 0 and Qwm < 0) or abs(G) > abs(Qwm): bad += 1
    cnt['pos' if G > 0 else 'neg' if G < 0 else 'zero'] += 1
    # reversible concessions: partner T -> no price change; gatekeeper T -> rent rises
    T = Fr(random.randint(0, 10), 2)
    if T - (pos(Q[g]+T) - pos(Q[g])) != min(T, pos(-Q[g])): bad += 1
    if T - (pos(sum(Q)+T) - pos(sum(Q))) != min(T, pos(-sum(Q))): bad += 1
print("pooling accounting failures", bad, "of", N, cnt)


# rem:capacity with the partners acting as one: three-stage game on exact grids.
def least_P_unitary(Qg, Qm, m, step, top=12):
    k = 0
    while True:
        P = step*k; k += 1
        best = None
        for kind in ('x', 'a'):
            for i in range(int(m/step)+1):
                t = step*i
                exit_ = (Qg + (t if kind == 'x' else 0)) > (P + (t if kind == 'a' else 0))
                pay = (Qm - (t if kind == 'x' else 0)) if exit_ else (-(t if kind == 'a' else 0))
                key = (pay, not exit_, -t)
                if best is None or key > best[0]: best = (key, exit_)
        if not best[1]: return P
tot = 0; exact = 0; onestep = 0; other = 0; interior = 0
for _ in range(400):
    Qg = Fr(random.randint(-12, 16), 4); Qm = Fr(random.randint(-16, 16), 4); m = Fr(random.randint(0, 16), 4)
    f = pos(Qg + max(-m, min(Qm, m)))
    for step in (Fr(1, 4), Fr(1, 16)):
        b = least_P_unitary(Qg, Qm, m, step); tot += 1
        if b == f: exact += 1
        elif f - step <= b < f and Qm > 0 and m > 0: onestep += 1
        else: other += 1; print("REAL MISMATCH", Qg, Qm, m, step, b, f)
    if 0 < m < abs(Qm): interior += 1
print("unitary partners:", tot, "comparisons; exact", exact, "; below formula by one grid step (strict-inequality tie when partners gain from exit)", onestep, "; other", other, "; interior-cap draws", interior)

# rem:capacity does not cover partners that choose side payments separately.
def least_P_separate(Qg, qs, m, step=Fr(1, 2), top=12):
    # partners act non-cooperatively, each with its own cap m: simultaneous choice, look for pure NE; W-pessimistic and W-optimistic selection
    grid = [step*i for i in range(int(top/step)+1)]
    acts = [(kind, step*i) for kind in ('x', 'a') for i in range(int(m/step)+1)]
    out = {}
    for sel in ('some eq aligned', 'all eq aligned'):
        for P in grid:
            eqs = []
            for prof in itertools.product(acts, repeat=len(qs)):
                tx = sum(t for k, t in prof if k == 'x'); ta = sum(t for k, t in prof if k == 'a')
                ex = (Qg + tx) > (P + ta)
                def payoff(j, a, prof=prof):
                    pr = list(prof); pr[j] = a
                    tx = sum(t for k, t in pr if k == 'x'); ta = sum(t for k, t in pr if k == 'a')
                    e = (Qg + tx) > (P + ta)
                    k, t = a
                    return (qs[j] - (t if k == 'x' else 0)) if e else (-(t if k == 'a' else 0))
                if all(payoff(j, prof[j]) >= max(payoff(j, a) for a in acts) for j in range(len(qs))): eqs.append(ex)
            if eqs and ((sel == 'some eq aligned' and not all(eqs)) or (sel == 'all eq aligned' and not any(eqs))):
                out[sel] = P; break
    return out
# heterogeneous partners with individual caps: formula uses Q_{-g} and one cap
for (Qg, qs, m) in ((Fr(1), (Fr(5), Fr(-3)), Fr(4)), (Fr(1), (Fr(5), Fr(-3)), Fr(8)), (Fr(2), (Fr(3), Fr(3)), Fr(2)), (Fr(4), (Fr(-3), Fr(-3)), Fr(6))):
    Qm = sum(qs)
    print("partners", [float(q) for q in qs], "Qg", float(Qg), "cap each", float(m), "| note formula with m_E=cap:", float(pos(Qg + max(-m, min(Qm, m)))),
          "with m_E=2*cap:", float(pos(Qg + max(-2*m, min(Qm, 2*m)))), "| non-cooperative partners:", {k: float(v) for k, v in least_P_separate(Qg, qs, m).items()})
