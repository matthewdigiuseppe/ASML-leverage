# Brute-force check of the exchange results (lem:threat, prop:exchange, prop:enforce) in the
# extension note "Coordination, compensation and exchange".
#
# Outcome (b, x, y): Europe binds by b at cost s(b); Washington stakes conditionality x at
# assurance cost h(x); y is the net flow to Europe (y > 0 a rent paid at par, y < 0 concessions
# that cost Europe |y| and are worth nu*|y| to Washington).
#     u_E = y - s(b),   u_U = -tau(y) - h(x),   tau(y) = max{y, nu*y},
#     no-exit constraint: y >= Q0 - x - b.
# Threat system: b = 0 and Washington picks x to maximise -tau(Q0 - x) - h(x).
#
# Claims checked by grid search (the solver never uses the closed forms it checks):
#  (T) x* = max{x_nu, min{Q0, x_1}}; Europe's payoff Q*(q) is nondecreasing and Washington's
#      Pi*(q) nonincreasing in the baseline premium q; nu*b <= Pi*(Q0-b) - Pi*(Q0) <= b.
#  (A) with b = 0 no agreement leaves Europe at least its threat payoff and gives Washington
#      strictly more; if nu > 0, none leaves Washington at least its threat payoff and gives
#      Europe strictly more.
#  (U) unilateral binding never raises Europe's payoff.
#  (B) for each b, Washington's best agreement that leaves Europe its threat payoff is
#      Psi(b) = -tau(y* + s(b)) - h([x* - b - s(b)]^+).
#  (C) gains from exchange exist iff x* > 0 and h'(x*)(1 + s'(0)) > tau'_+(y*) s'(0).
#  (E) with a snap-back, Washington's best deviation from an agreement with binding b is worth
#      max{Pi*(Q0), Psi(b)}; without one it is worth Pi*(Q0 - b).
#
# Run: python3 -I v3_exchange.py
import numpy as np

NX, NB = 2001, 201


def make(nu, a, p, c, k, m):
    h = lambda x: c * x + a * np.power(x, p) / p
    hp = lambda x: c + a * np.power(x, p - 1.0)
    s = lambda b: k * b + 0.5 * m * b * b
    tau = lambda y: np.maximum(y, nu * y)
    return h, hp, s, tau


def hp_inv(t, a, p, c, xbar):
    if t <= c:
        return 0.0
    return float(min(((t - c) / a) ** (1.0 / (p - 1.0)), xbar))


def threat(q, h, tau, xs):
    """Grid argmax of Washington's payoff at baseline premium q."""
    F = -tau(q - xs) - h(xs)
    j = int(np.argmax(F))
    return xs[j], F[j]


def main():
    rng = np.random.default_rng(20261210)
    n = 0
    worst = {"x*": 0.0, "Psi": 0.0, "Pi bounds": 0.0, "dev": 0.0}
    tally = {"gains predicted and found": 0, "no gains predicted, none found": 0,
             "skipped (near a boundary)": 0}
    regimes = {"slack": 0, "zero premium": 0, "rent": 0}
    max_gain_A = 0.0
    max_unilateral = -np.inf
    for _ in range(160):
        nu = float(rng.choice([0.0, 0.25, 0.5, 0.75, 1.0]))
        a = float(rng.uniform(0.5, 2.0))
        p = float(rng.choice([1.5, 2.0, 3.0]))
        c = float(rng.choice([0.0, 0.0, 0.2, 0.6, 1.2]))
        k = float(rng.choice([0.0, 0.25, 0.5, 1.0, 2.0, 4.0]))
        m = float(rng.choice([0.0, 0.5, 2.0]))
        xbar = float(rng.choice([0.4, 1.0, 3.0]))
        bbar = float(rng.choice([0.5, 2.0]))
        Q0 = float(rng.uniform(-2.0, 2.5))
        h, hp, s, tau = make(nu, a, p, c, k, m)
        xs = np.linspace(0.0, xbar, NX)
        bs = np.linspace(0.0, bbar, NB)
        dx = xs[1] - xs[0]

        # ---- (T) threat system ----
        x_nu, x_1 = hp_inv(nu, a, p, c, xbar), hp_inv(1.0, a, p, c, xbar)
        x_star = max(x_nu, min(Q0, x_1))
        x_bf, Pi_bf = threat(Q0, h, tau, xs)
        worst["x*"] = max(worst["x*"], abs(x_bf - x_star))
        assert abs(x_bf - x_star) <= 2 * dx + 1e-9, (nu, a, p, c, xbar, Q0, x_bf, x_star)
        y_star = Q0 - x_star
        Pi_star = float(-tau(y_star) - h(x_star))
        uE = y_star
        regime = "slack" if y_star < -1e-12 else ("rent" if y_star > 1e-12 else "zero premium")
        regimes[regime] += 1
        qs = np.linspace(Q0 - 2.0, Q0 + 2.0, 41)
        Qstar = np.array([q - threat(q, h, tau, xs)[0] for q in qs])
        Pistar = np.array([threat(q, h, tau, xs)[1] for q in qs])
        assert np.all(np.diff(Qstar) >= -2 * dx - 1e-9)
        assert np.all(np.diff(Pistar) <= 1e-9)
        for b in (0.1, 0.5, 1.0):
            diff = threat(Q0 - b, h, tau, xs)[1] - Pi_bf
            viol = max(nu * b - diff, diff - b)
            worst["Pi bounds"] = max(worst["Pi bounds"], viol)
            assert viol <= 1e-5, (nu, b, diff)

        # ---- (A) no gains without binding: search (x, y) on a grid ----
        ys = np.linspace(-6.0, 6.0, 1201)
        X, Y = np.meshgrid(xs[::4], ys, indexing="ij")
        feas = (Y >= Q0 - X - 1e-12) & (Y >= uE - 1e-12)
        UU = np.where(feas, -tau(Y) - h(X), -np.inf)
        gainU = UU - Pi_star
        gainE = np.where(feas, Y - uE, -np.inf)
        both = (gainU >= -1e-12) & (gainE >= -1e-12)
        # Washington can never gain strictly; Europe can gain strictly only if nu = 0, when
        # Washington is indifferent to the concessions it extracts
        strict = both & ((gainU > 1e-7) | ((gainE > 1e-7) & (nu > 0)))
        max_gain_A = max(max_gain_A, float(np.max(np.where(both, gainU, -np.inf), initial=-np.inf)))
        assert not strict.any(), (nu, a, p, c, Q0)

        # ---- (U) unilateral binding ----
        for b in bs[1::10]:
            xb, _ = threat(Q0 - b, h, tau, xs)
            change = (Q0 - b - xb) - float(s(b)) - (Q0 - x_bf)
            max_unilateral = max(max_unilateral, change)
            assert change <= 2 * dx + 1e-9, (b, change)

        # ---- (B) Washington's best agreement at each b, Europe held to its threat payoff ----
        B, X2 = np.meshgrid(bs, xs, indexing="ij")
        Ymin = np.maximum(uE + s(B), Q0 - X2 - B)
        UU2 = -tau(Ymin) - h(X2)
        Psi_bf = UU2.max(axis=1)
        Psi = -tau(y_star + s(bs)) - h(np.maximum(x_star - bs - s(bs), 0.0))
        errPsi = float(np.max(np.abs(Psi_bf - Psi)))
        worst["Psi"] = max(worst["Psi"], errPsi)
        assert errPsi <= 5 * dx * (1.0 + float(hp(xbar))) + 1e-9, (errPsi,)

        # ---- (C) existence of gains ----
        gain_bf = float(Psi_bf.max() - Pi_star)
        tau_plus = 1.0 if y_star >= -1e-12 else nu
        margin = float(hp(x_star)) * (1.0 + k) - tau_plus * k
        near = (0.0 < x_star < 0.1) or abs(margin) < 0.1 or (0.0 < abs(y_star) < 0.1)
        if near:
            tally["skipped (near a boundary)"] += 1
        elif x_star > 0 and margin > 0:
            assert gain_bf > 1e-6, (nu, a, p, c, k, m, Q0, x_star, margin, gain_bf)
            tally["gains predicted and found"] += 1
        else:
            assert gain_bf < 1e-6, (nu, a, p, c, k, m, Q0, x_star, margin, gain_bf)
            tally["no gains predicted, none found"] += 1

        # ---- (E) deviations from an agreement with binding b ----
        for j in (20, 100, 200):
            b = bs[j]
            # without a snap-back Washington best-responds to a Europe bound by b
            no_snap = threat(Q0 - b, h, tau, xs)[1]
            # with a snap-back any deviation that leaves Europe below its threat payoff is
            # answered by release (threat payoffs); the best deviation that avoids release
            # is searched over (x, y) directly
            Xd, Yd = np.meshgrid(xs[::4], ys, indexing="ij")
            ok = (Yd >= Q0 - Xd - b - 1e-12) & (Yd - float(s(b)) >= uE - 1e-12)
            stay = float(np.max(np.where(ok, -tau(Yd) - h(Xd), -np.inf)))
            snap = max(Pi_star, stay)
            want = max(Pi_star, float(Psi[j]))
            worst["dev"] = max(worst["dev"], abs(snap - want))
            assert abs(snap - want) <= 0.03 * (1.0 + float(hp(xbar))), (snap, want)
            assert no_snap >= snap - 0.03 * (1.0 + float(hp(xbar)))
        n += 1

    print(f"draws: {n}; regimes of the threat system: {regimes}")
    print("largest errors:", {k_: float(f"{v:.1e}") for k_, v in worst.items()})
    print(f"(A) largest gain to Washington without binding, Europe no worse off: {max_gain_A:.1e}")
    print(f"(U) largest change in Europe's payoff from unilateral binding: {max_unilateral:.1e}")
    print("(C) existence of gains:", tally)

    # ---- worked examples reported in the note ----
    def example(label, nu, a, k, Q0, xbar=3.0, bbar=1.0, stakes=()):
        h, hp, s, tau = make(nu, a, 2.0, 0.0, k, 0.0)
        xs = np.linspace(0.0, xbar, 30001)
        bs = np.linspace(0.0, bbar, 10001)
        x_star, Pi_star = threat(Q0, h, tau, xs)
        y_star = Q0 - x_star
        Psi = -tau(y_star + s(bs)) - h(np.maximum(x_star - bs - s(bs), 0.0))
        j = int(np.argmax(Psi))
        b = bs[j]
        x_e, y_e = max(x_star - b - s(b), 0.0), y_star + s(b)
        tempt = threat(Q0 - b, h, tau, xs)[1] - Psi[j]
        print(f"{label}: threat x*={x_star:.3f}, y*={y_star:.3f}, Pi*={Pi_star:.4f}, "
              f"deadweight={-(y_star + Pi_star):.4f}")
        print(f"   Washington-optimal exchange: b={b:.3f}, x={x_e:.3f}, y={y_e:.3f}, "
              f"Psi={Psi[j]:.4f}, gain={Psi[j] - Pi_star:.4f}, "
              f"temptation without snap-back={tempt:.4f}")
        # Europe-optimal exchange: maximise y - s(b) with Washington held to Pi*.
        # For each (b, x) the largest y Washington accepts solves tau(y) = -Pi* - h(x).
        best = (-np.inf, None)
        for bb in bs[::25]:
            room = -Pi_star - h(xs)
            ymax = np.where(room >= 0, room, room / nu)
            ok = ymax >= Q0 - xs - bb - 1e-12            # no-exit constraint
            if ok.any():
                vals = np.where(ok, ymax - s(bb), -np.inf)
                jj = int(np.argmax(vals))
                if vals[jj] > best[0]:
                    best = (float(vals[jj]), (float(bb), float(xs[jj]), float(ymax[jj])))
        print(f"   Europe-optimal exchange (Washington held to Pi*): u_E={best[0]:.4f} "
              f"vs threat {y_star:.4f}; (b, x, y)=({best[1][0]:.3f}, {best[1][1]:.3f}, {best[1][2]:.3f})")
        # Europe's best agreement under a snap-back when Washington's stake is m: Washington must
        # be left at least max(Pi*, Psi(b) - m), the condition of the enforcement proposition (b).
        if stakes:
            psi_at = dict(zip(bs.tolist(), Psi.tolist()))
            for m_U in stakes:
                top = (-np.inf, None)
                for bb in bs[::25]:
                    floor = max(Pi_star, psi_at[float(bb)] - m_U)
                    room = -floor - h(xs)
                    ymax = np.where(room >= 0, room, room / nu)
                    ok = ymax >= Q0 - xs - bb - 1e-12
                    if ok.any():
                        vals = np.where(ok, ymax - s(bb), -np.inf)
                        jj = int(np.argmax(vals))
                        if vals[jj] > top[0]:
                            top = (float(vals[jj]), float(bb))
                gain_E = top[0] - y_star
                assert gain_E >= -1e-3 and (m_U > 0 or gain_E <= 2e-3), (m_U, gain_E)
                print(f"   snap-back with US stake {m_U:.4f}: Europe's best gain over the threat "
                      f"payoff = {gain_E:.4f} (at b={top[1]:.3f})")

    example("slack regime  (nu=0.5, h=x^2/2, s=0.5b, Q0=-1)", 0.5, 1.0, 0.5, -1.0,
            stakes=(0.0, 0.005, 1.0 / 24.0))
    example("slack regime, costly binding (s=10b)", 0.5, 1.0, 10.0, -1.0)
    example("zero-premium regime (Q0=0.8)", 0.5, 1.0, 0.5, 0.8)
    example("rent regime (Q0=1.6)", 0.5, 1.0, 0.5, 1.6)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
