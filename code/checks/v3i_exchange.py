# Independent check of the extension note (paper/extension/exchange_note.tex): lem:threat, prop:exchange and prop:enforce, including engineered edge cases and bribes to stop a release (takes about two minutes).
# Written by a separate adversarial verifier from the note's statements, to try to refute them.
# Kept as the verifier wrote it apart from this header. Run with: python3 -I <this file>
# Independent brute force for lem:threat, prop:exchange, prop:enforce. Primitives only: u_E=y-s(b), u_U=-tau(y)-h(x), no-exit y>=Q0-b-x.
import numpy as np, random, math, sys
random.seed(3); np.random.seed(3)
NX = 8001
def make(c, a, p, k, m, nu, xbar, bbar):
    h = lambda x: c*x + a*np.power(x, p)/p
    hp = lambda x: c + a*np.power(x, p-1)
    s = lambda b: k*b + m*b*b/2
    tau = lambda y: np.maximum(y, nu*y)
    return h, hp, s, tau
def xt(t, c, a, p, xbar):
    if c >= t: return 0.0
    x = ((t-c)/a)**(1/(p-1))
    return min(x, xbar)
def threat_bf(q, h, tau, xbar, extra=()):
    xs = np.concatenate([np.linspace(0, xbar, NX), [min(max(e, 0), xbar) for e in extra]])
    F = -tau(q-xs) - h(xs)
    i = int(np.argmax(F)); return xs[i], F[i]
def best_agreement_bf(b, Q0, ystar, h, s, tau, xbar, extra=()):
    # W's best (x,y) at binding b with Europe >= ystar and no-exit: for each x the least feasible y is W-optimal (tau nondecreasing);
    # also sample higher y to confirm nothing better.
    xs = np.concatenate([np.linspace(0, xbar, NX), [min(max(e, 0), xbar) for e in extra]])
    ylo = np.maximum(ystar + s(b), Q0 - b - xs)
    U = -tau(ylo) - h(xs)
    best = U.max()
    for dy in (1e-3, 1e-2, 0.1, 1.0):
        best = max(best, (-tau(ylo+dy) - h(xs)).max())
    return best
res = dict(lem=0, lem_bad=0, a_bad=0, a2_bad=0, b_bad=0, c_cnt=0, c_maxerr=0.0, d_yes=0, d_no=0, d_bad=0, d_skip=0, enf_bad=0, enf_cnt=0, slope_bad=0)
regimes = {}
def run(c, a, p, k, m, nu, xbar, bbar, Q0, tag=""):
    h, hp, s, tau = make(c, a, p, k, m, nu, xbar, bbar)
    xnu, x1 = xt(nu, c, a, p, xbar), xt(1.0, c, a, p, xbar)
    # lemma
    xs_f = max(xnu, min(Q0, x1)); ys_f = Q0 - xs_f; Pi_f = float(-tau(ys_f) - h(xs_f))
    xb, Pb = threat_bf(Q0, h, tau, xbar, extra=(Q0,))
    res['lem'] += 1
    if abs(Pb - Pi_f) > 2e-5 or abs(xb - xs_f) > 3*xbar/NX + 1e-9:
        res['lem_bad'] += 1; print("LEMMA MISMATCH", tag, (c,a,p,k,m,nu,xbar,bbar,Q0), xb, xs_f, Pb, Pi_f)
    reg = 'slack' if Q0 < xnu else ('zero' if Q0 <= x1 else 'rent'); regimes[reg] = regimes.get(reg, 0) + 1
    xstar, ystar, Pi = xb, Q0 - xb, Pb     # use brute-force threat outcome downstream
    xstar, ystar, Pi = xs_f, ys_f, Pi_f    # (identical up to grid; formula value avoids grid noise in the comparisons below)
    # slope bounds and monotonicity
    for bb in (0.01, 0.1, 0.5, 2.0):
        _, P2 = threat_bf(Q0-bb, h, tau, xbar, extra=(Q0-bb,))
        if not (nu*bb - 1e-6 <= P2 - Pb <= bb + 1e-6): res['slope_bad'] += 1; print("SLOPE BAD", tag, P2-Pb, nu*bb, bb)
    # (a) b=0
    xs = np.linspace(0, xbar, NX)
    for dy in (0, 1e-4, 1e-3, 1e-2, 0.1, 1):
        y = np.maximum(ystar, Q0 - xs) + dy
        if ((-tau(y) - h(xs)) > Pi + 1e-9).any(): res['a_bad'] += 1; print("(a) first half fails", tag)
    if nu > 0:
        for dy in (1e-3, 1e-2, 0.1, 1):
            y = np.maximum(ystar + dy, Q0 - xs)
            if ((-tau(y) - h(xs)) >= Pi - 1e-12).any(): res['a2_bad'] += 1; print("(a) second half fails", tag, (c,a,p,k,m,nu,xbar,bbar,Q0), dy)
    # (b) unilateral binding
    for bb in np.linspace(0, bbar, 41)[1:]:
        xx, _ = threat_bf(Q0-bb, h, tau, xbar, extra=(Q0-bb,))
        if (Q0 - bb - xx) - s(bb) > ystar + 2*xbar/NX + 1e-9: res['b_bad'] += 1; print("(b) fails", tag)
    # (c) and (d)
    bs = np.concatenate([np.linspace(0, bbar, 61)[1:], bbar*np.logspace(-6, -1, 11)])
    gain_bf = -1e9
    for bb in bs:
        xc = max(xstar - bb - s(bb), 0.0)
        Psi = float(-tau(ystar + s(bb)) - h(xc))
        bf = best_agreement_bf(bb, Q0, ystar, h, s, tau, xbar, extra=(xc, Q0-bb, xstar-bb))
        res['c_cnt'] += 1; res['c_maxerr'] = max(res['c_maxerr'], abs(bf - Psi))
        if abs(bf - Psi) > 1e-7: print("(c) MISMATCH", tag, (c,a,p,k,m,nu,xbar,bbar,Q0), bb, bf, Psi)
        gain_bf = max(gain_bf, bf - Pi)
    tp = nu if ystar < 0 else 1.0
    lhs = float(hp(xstar))*(1+k) - tp*k
    cond = (bbar > 0) and (xstar > 0) and (lhs > 0)
    found = gain_bf > 1e-11
    if xstar > 0 and abs(lhs) < 1e-9:   # exact boundary: no gains should exist
        if found: res['d_bad'] += 1; print("(d) gains at boundary", tag, gain_bf)
        else: res['d_no'] += 1
    elif xstar > 0 and abs(lhs) < 2e-3: res['d_skip'] += 1
    else:
        if cond != found: res['d_bad'] += 1; print("(d) MISMATCH", tag, (c,a,p,k,m,nu,xbar,bbar,Q0), "cond", cond, "lhs", lhs, "gain", gain_bf, "x*", xstar, "y*", ystar)
        elif cond: res['d_yes'] += 1
        else: res['d_no'] += 1
    # enforcement: at 3 bindings, departures
    for bb in (0.1*bbar, 0.5*bbar, bbar):
        xc = max(xstar - bb - s(bb), 0.0); Psi = float(-tau(ystar + s(bb)) - h(xc))
        # (a) no snap-back: any (x',y') with no-exit
        _, dep_a = threat_bf(Q0-bb, h, tau, xbar, extra=(Q0-bb,))
        # direct search on (x',y') grid for (b): release iff y'-s(b) < ystar
        xs2 = np.linspace(0, xbar, 801); ys2 = np.concatenate([np.linspace(min(Q0-bb-xbar, ystar)-1, max(Q0, ystar+s(bb))+1, 1601), [ystar+s(bb)]])
        X, Y = np.meshgrid(np.concatenate([xs2, [xc]]), ys2)
        feas = Y >= Q0 - bb - X - 1e-12
        norel = (Y - s(bb) >= ystar - 1e-12)
        val = np.where(feas & norel, -tau(Y) - h(X), np.where(feas, Pi, -1e9))
        dep_b = val.max()
        # (c) compensation: bribe p>=0 at par stops release; Europe must still not exit/release
        P = np.maximum(ystar + s(bb) - Y, 0)
        ok = (Y + P >= Q0 - bb - X - 1e-12)
        val_c = np.where(ok, -tau(Y) - h(X) - P, -1e9).max()
        res['enf_cnt'] += 1
        if abs(dep_b - max(Pi, Psi)) > 6e-3 or dep_b > max(Pi, Psi) + 1e-9 or val_c > max(Pi, Psi) + 1e-9 or dep_a < dep_b - 1e-6 or abs(dep_a - threat_formula(Q0-bb, h, tau, xnu, x1)) > 2e-5:
            res['enf_bad'] += 1; print("ENFORCE MISMATCH", tag, (c,a,p,k,m,nu,xbar,bbar,Q0), bb, dep_a, dep_b, val_c, Pi, Psi)
def threat_formula(q, h, tau, xnu, x1):
    x = max(xnu, min(q, x1)); return float(-tau(q-x) - h(x))
n = 0
# random draws
for _ in range(260):
    c = random.choice([0, 0, 0.1, 0.3, 0.6, 1.2]); a = random.uniform(0.3, 3); p = random.choice([1.5, 2, 3])
    k = random.choice([0, 0, 0.2, 0.5, 1, 3, 8]); m = random.choice([0, 0.5, 2]); nu = random.choice([0, 0.25, 0.5, 0.75, 1])
    xbar = random.choice([0.2, 0.6, 1.5, 5]); bbar = random.choice([0.05, 0.5, 3]); Q0 = random.uniform(-2, 3)
    run(c, a, p, k, m, nu, xbar, bbar, Q0); n += 1
# engineered edge cases
for nu in (0, 0.5, 1):
    for (c, a, p) in ((0, 1, 2), (0.3, 1, 2), (0, 2, 3)):
        for xbar in (0.3, 4):
            xnu, x1 = xt(nu, c, a, p, xbar), xt(1.0, c, a, p, xbar)
            for Q0 in (0.0, xnu, x1, (xnu+x1)/2, xbar, -1e-9, x1 + 1e-9):
                for (k, m) in ((0, 0), (0.5, 0), (0, 1), (4, 0)):
                    run(c, a, p, k, m, nu, xbar, 1.0, Q0, tag="edge"); n += 1
# exact boundary of (d)(ii): zero-premium regime, s'(0) = h'(Q0)/(1-h'(Q0))
for Q0 in (0.6, 0.8, 0.9):
    for kk in (Q0/(1-Q0), Q0/(1-Q0)*0.99, Q0/(1-Q0)*1.01):
        run(0, 1, 2, kk, 0, 0.5, 5, 1.0, Q0, tag="bdry-ii"); n += 1
# (d)(iii): cap binds
for xbar in (0.2, 0.4):
    for Q0 in (-1, 2):
        tp = 0.5 if Q0 < 0 else 1
        for kk in (xbar/(tp-xbar), xbar/(tp-xbar)*0.98, xbar/(tp-xbar)*1.02):
            run(0, 1, 2, kk, 0, 0.5, xbar, 1.0, Q0, tag="bdry-iii"); n += 1
print("draws", n, "regimes", regimes); print(res)
