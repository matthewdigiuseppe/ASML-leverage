# Brute-force check of the pooling proposition (prop:pooling) and the capacity remark
# (rem:capacity) in the extension note "Coordination, compensation and exchange".
#
# Europe is a gatekeeper g (member 0), who alone decides exit, and partners. Member i's exit
# premium is Q_i. Partners can stake side payments to the gatekeeper of at most m (the
# intra-European transfer capacity): t_X paid if it exits, t_A paid if it stays.
#   stage 1: Washington names a payment P >= 0 to the gatekeeper for staying aligned;
#   stage 2: the partners choose (t_X, t_A) in [0, m]^2 to maximise their own joint payoff;
#   stage 3: the gatekeeper exits iff Q_g + t_X > P + t_A (an indifferent gatekeeper stays).
# The rent is the least P on a grid at which the gatekeeper stays. The solver searches P and the
# partners' offers on grids; it does not use the formulas it checks.
#
# Claims checked:
#  (1) rent = [Qtilde]^+ with Qtilde = Q_g + clip(Q_-g, -m, m); m = 0 gives [Q_g]^+ (national
#      regime), m >= |Q_-g| gives [Q]^+ (Coasean regime).
#  (2) bite of a withdrawal with member-level parts (u_i, d_i):
#        national regime  B^N = u + d_-g + min{d_g, [-Q_g]^+}
#        Coasean regime   B^K = u + min{d, [-Q]^+}
#  (3) reversible concessions T_i: Europe's net loss is T_-g + min{T_g, [-Q_g]^+} (national) and
#      min{T, [-Q]^+} (Coasean).
#  (4) under full extraction Europe's joint payoff is [Q^w]^+ - Delta^A with the stripped premium
#      Q^w = Q + d (Coasean) or Q_g^w = Q_g + d_g (national); the gain from pooling
#      G = [Q^w]^+ - [Q_g^w]^+ is > 0 iff Q^w > 0 and Q^w_-g > 0, and < 0 iff Q_g^w > 0 and
#      Q^w_-g < 0.
#
# Run: python3 -I v3_pooled_slack.py
import random

STEP = 0.125           # all primitives are multiples of STEP, so grids are exact
TOL = 1e-9


def pos(z):
    return max(z, 0.0)


def clip(z, m):
    return max(-m, min(z, m))


def grid(lo, hi):
    k = int(round((hi - lo) / STEP))
    return [lo + STEP * j for j in range(k + 1)]


def stays(P, Qg, Qrest, m):
    """Partners best-respond to P with (t_X, t_A); return True if the gatekeeper stays."""
    best_val, best_exit = None, None
    for tX in grid(0.0, m):
        for tA in grid(0.0, m):
            exits = Qg + tX > P + tA + TOL
            val = (Qrest - tX) if exits else (-tA)
            # partners break ties in favour of the outcome they weakly prefer without payments
            key = (round(val, 9), (exits if Qrest > 0 else not exits))
            if best_val is None or key > best_val:
                best_val, best_exit = key, exits
    return not best_exit


def rent(Qg, Qrest, m, pmax=40.0):
    for P in grid(0.0, pmax):
        if stays(P, Qg, Qrest, m):
            return P
    raise RuntimeError("no retaining payment on the grid")


def draw(rng, n):
    r = lambda lo, hi: STEP * rng.randint(int(lo / STEP), int(hi / STEP))
    omega = [r(0, 4) for _ in range(n)]            # value of China's offer to member i
    eta = [r(0, 2) for _ in range(n)]              # intrinsic cost of exit
    k = [r(0, 2) for _ in range(n)]                # conditional parts Washington cannot threaten
    u = [r(0, 2) for _ in range(n)]                # unconditional parts of the credible set
    d = [r(0, 3) for _ in range(n)]                # conditional parts of the credible set
    Q = [omega[i] - eta[i] - k[i] - d[i] for i in range(n)]
    return Q, u, d


def main():
    rng = random.Random(20261210)
    n_draws = 0
    err = {"rent": 0.0, "biteN": 0.0, "biteK": 0.0, "revN": 0.0, "revK": 0.0, "joint": 0.0}
    signs = {"G>0": 0, "G<0": 0, "G=0": 0}
    capped = 0
    for _ in range(400):
        n = rng.choice((2, 3, 4))
        Q, u, d = draw(rng, n)
        Qg, Qrest = Q[0], sum(Q[1:])
        U, D = sum(u), sum(d)
        dg, drest = d[0], sum(d[1:])
        T = [STEP * rng.randint(0, 16) for _ in range(n)]   # reversible concessions, used in (3)
        Tg, Trest = T[0], sum(T[1:])
        # capacity at which no cap binds at any premium used below (Coasean regime)
        big = STEP * round((abs(Qrest) + D + Trest + 1.0) / STEP + 1)
        # (1) rent at capacities 0, an interior value, and uncapped
        for m in (0.0, STEP * rng.randint(0, 16), big):
            got = rent(Qg, Qrest, m)
            want = pos(Qg + clip(Qrest, m))
            err["rent"] = max(err["rent"], abs(got - want))
            capped += (0 < m < abs(Qrest))
        # (2) bite: loss from refusing = Delta^A - (rent after - rent before)
        for m, key, want in ((0.0, "biteN", U + drest + min(dg, pos(-Qg))),
                             (big, "biteK", U + min(D, pos(-(Qg + Qrest))))):
            before = rent(Qg, Qrest, m)
            after = rent(Qg + dg, Qrest + drest, m)
            got = (U + D) - (after - before)
            err[key] = max(err[key], abs(got - want))
        # (3) reversible concessions T_i (they lower aligned payoffs only)
        for m, key, want in ((0.0, "revN", Trest + min(Tg, pos(-Qg))),
                             (big, "revK", min(Tg + Trest, pos(-(Qg + Qrest))))):
            before = rent(Qg, Qrest, m)
            after = rent(Qg + Tg, Qrest + Trest, m)
            got = (Tg + Trest) - (after - before)
            err[key] = max(err[key], abs(got - want))
        # (4) joint payoff under full extraction, and the sign of the gain from pooling
        UN = rent(Qg, Qrest, 0.0) - (U + drest + min(dg, pos(-Qg)))
        UK = rent(Qg, Qrest, big) - (U + min(D, pos(-(Qg + Qrest))))
        Qw, Qgw, Qrw = Qg + Qrest + D, Qg + dg, Qrest + drest
        err["joint"] = max(err["joint"], abs(UN - (pos(Qgw) - (U + D))),
                           abs(UK - (pos(Qw) - (U + D))))
        G = UK - UN
        assert abs(G - (pos(Qw) - pos(Qgw))) < 1e-9
        if G > TOL:
            assert Qw > 0 and Qrw > 0, (Q, d)
            signs["G>0"] += 1
        elif G < -TOL:
            assert Qgw > 0 and Qrw < 0, (Q, d)
            signs["G<0"] += 1
        else:
            assert not (Qw > 0 and Qrw > 0) and not (Qgw > 0 and Qrw < 0), (Q, d)
            signs["G=0"] += 1
        n_draws += 1
    for key, val in err.items():
        assert val < 1e-9, (key, val)
    print(f"draws: {n_draws}; rent comparisons with a binding interior cap: {capped}")
    print("largest absolute errors:", {k: float(f"{v:.1e}") for k, v in err.items()})
    print("sign of the gain from pooling under full extraction:", signs)
    # worked example used in the note
    Qg, Qrest, dg, drest, U = -0.5, -1.5, 1.0, 2.5, 0.0
    print("example: Q_g = -0.5, Q_-g = -1.5, d_g = 1, d_-g = 2.5:",
          "B^N =", U + drest + min(dg, pos(-Qg)), " B^K =", U + min(dg + drest, pos(-(Qg + Qrest))),
          " stripped premia Q_g^w =", Qg + dg, " Q^w =", Qg + Qrest + dg + drest)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
