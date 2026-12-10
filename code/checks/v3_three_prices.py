# Brute-force check of the three-prices proposition (prop:prices) in the extension note
# "Coordination, compensation and exchange".
#
# A European action alpha is taken iff the set of supporting members is winning (family W).
# Member i gets q_i if alpha is taken. Washington promises b_i >= 0 to member i, paid iff alpha is
# NOT taken and i opposed. Members then vote simultaneously.
#
# Claims checked (as infima over offers, checked on a grid of offers with step DELTA):
#   Phi_N = sum over members who can take alpha alone ({i} in W) of [q_i]^+
#           = least cost at which alpha is blocked in SOME Nash equilibrium in weakly undominated
#             strategies (no coordination: Washington's preferred equilibrium is played)
#   Phi_C = min over blocking coalitions J of sum_{i in J} [q_i]^+
#           = least cost at which alpha is blocked in EVERY such equilibrium (coordination)
#   (f)   with offers that depend on the whole vote profile, the pivotal offers of the proof
#         make opposing dominant and cost Phi_N + n*eps (so Phi_C falls to Phi_N)
#   Phi_K = [sum_i q_i]^+
#           = least cost at which a Europe that maximises its joint payoff does not take alpha
#             (compensation; ties go to the status quo)
# The solver enumerates vote profiles and tests dominance and best responses from the payoff
# function directly; it does not use the formulas it checks.
#
# Run: python3 -I v3_three_prices.py
import itertools
import random

DELTA = 0.5
TOL = 1e-9


def payoff(i, votes, winning, q, b):
    """votes: tuple of 0/1 (1 = support)."""
    supporters = frozenset(j for j, v in enumerate(votes) if v)
    if supporters in winning:
        return q[i]
    return b[i] if votes[i] == 0 else 0.0


def analyse(n, winning, q, b):
    """Return (exists blocked undominated NE, exists passing undominated NE, joint-max blocks)."""
    others = list(itertools.product((0, 1), repeat=n - 1))

    def prof(i, vi, rest):
        return rest[:i] + (vi,) + rest[i:]

    # weak dominance, computed from payoffs
    dominated = [[False, False] for _ in range(n)]
    for i in range(n):
        diffs = [payoff(i, prof(i, 1, r), winning, q, b) - payoff(i, prof(i, 0, r), winning, q, b)
                 for r in others]  # support minus oppose
        if all(d <= TOL for d in diffs) and any(d < -TOL for d in diffs):
            dominated[i][1] = True   # support is weakly dominated
        if all(d >= -TOL for d in diffs) and any(d > TOL for d in diffs):
            dominated[i][0] = True   # oppose is weakly dominated
    blocked_eq = passing_eq = False
    for votes in itertools.product((0, 1), repeat=n):
        if any(dominated[i][votes[i]] for i in range(n)):
            continue
        nash = True
        for i in range(n):
            dev = votes[:i] + (1 - votes[i],) + votes[i + 1:]
            if payoff(i, dev, winning, q, b) > payoff(i, votes, winning, q, b) + TOL:
                nash = False
                break
        if not nash:
            continue
        if frozenset(j for j, v in enumerate(votes) if v) in winning:
            passing_eq = True
        else:
            blocked_eq = True
    # joint maximisation: alpha taken iff sum q > best blocked total (ties -> status quo)
    best_blocked = max(sum(b[i] for i in range(n) if votes[i] == 0)
                       for votes in itertools.product((0, 1), repeat=n)
                       if frozenset(j for j, v in enumerate(votes) if v) not in winning)
    joint_blocks = sum(q) <= best_blocked + TOL
    return blocked_eq, passing_eq, joint_blocks


def pivotal_scheme_check(n, winning, q, eps=0.01):
    """Part (f): offers that depend on the whole vote profile. Member i is promised
    [q_i]^+ + eps if it opposes and is pivotal, eps if it opposes and is not, 0 if it supports.
    Returns (supporting weakly dominated for all, set of undominated Nash profiles, outlay at
    the all-oppose profile)."""
    def taken(votes):
        return frozenset(j for j, v in enumerate(votes) if v) in winning

    def pay(i, votes):
        if taken(votes):
            return q[i]
        if votes[i] == 1:
            return 0.0
        flipped = votes[:i] + (1,) + votes[i + 1:]
        return (max(q[i], 0.0) + eps) if taken(flipped) else eps

    others = list(itertools.product((0, 1), repeat=n - 1))
    all_dominated = True
    for i in range(n):
        diffs = [pay(i, r[:i] + (1,) + r[i:]) - pay(i, r[:i] + (0,) + r[i:]) for r in others]
        if not (all(d <= TOL for d in diffs) and any(d < -TOL for d in diffs)):
            all_dominated = False
    eqs = []
    for votes in itertools.product((0, 1), repeat=n):
        if all_dominated and any(votes):
            continue                      # supporting is dominated for everyone
        if all(pay(i, votes[:i] + (1 - votes[i],) + votes[i + 1:]) <= pay(i, votes) + TOL
               for i in range(n)):
            eqs.append(votes)
    zero = tuple([0] * n)
    outlay = sum(pay(i, zero) for i in range(n))
    return all_dominated, eqs, outlay


def families(n):
    """A few monotone winning families on n members."""
    subsets = [frozenset(s) for r in range(n + 1) for s in itertools.combinations(range(n), r)]
    fams = {}
    fams["dictator(0)"] = frozenset(s for s in subsets if 0 in s)
    fams["unanimity"] = frozenset(s for s in subsets if len(s) == n)
    fams["majority"] = frozenset(s for s in subsets if len(s) > n / 2)
    fams["two keys(0,1)"] = frozenset(s for s in subsets if 0 in s and 1 in s)
    fams["either of 0,1"] = frozenset(s for s in subsets if 0 in s or 1 in s)
    w = [3, 2, 2, 1, 1][:n]
    quota = 0.65 * sum(w)
    fams["weighted 65%"] = frozenset(s for s in subsets if sum(w[i] for i in s) >= quota)
    return subsets, fams


def formulas(n, subsets, winning, q):
    everyone = frozenset(range(n))
    blocking = [s for s in subsets if (everyone - s) not in winning]
    phi_n = sum(max(q[i], 0.0) for i in range(n) if frozenset([i]) in winning)
    phi_c = min(sum(max(q[i], 0.0) for i in s) for s in blocking)
    phi_k = max(sum(q), 0.0)
    return phi_n, phi_c, phi_k


def main():
    random.seed(20261210)
    n_games = 0
    worst = [0.0, 0.0, 0.0]
    order_violations = 0
    k_below_c = k_above_c = 0
    n_pivotal = 0
    for n in (3, 4):
        subsets, fams = families(n)
        grid = [DELTA * k for k in range(0, 8)]          # offers 0 .. 3.5
        for name, winning in fams.items():
            draws = [[float(random.randint(-2, 3)) for _ in range(n)]
                     for _ in range(6 if n == 3 else 3)]
            # one designed draw per family: the first member gains, the others lose
            draws.append([3.0] + [-1.0] * (n - 1))
            for q in draws:
                phi_n, phi_c, phi_k = formulas(n, subsets, winning, q)
                best_some = best_every = best_joint = None
                for b in itertools.product(grid, repeat=n):
                    cost = sum(b)
                    blocked_eq, passing_eq, joint_blocks = analyse(n, winning, q, b)
                    if blocked_eq and (best_some is None or cost < best_some):
                        best_some = cost
                    if blocked_eq and not passing_eq and (best_every is None or cost < best_every):
                        best_every = cost
                    if joint_blocks and (best_joint is None or cost < best_joint):
                        best_joint = cost
                # grid minima must lie in [formula, formula + n*DELTA]
                for idx, (found, formula) in enumerate(((best_some, phi_n), (best_every, phi_c),
                                                        (best_joint, phi_k))):
                    assert found is not None, (name, q, idx)
                    gap = found - formula
                    assert -TOL <= gap <= n * DELTA + TOL, (name, q, idx, found, formula)
                    worst[idx] = max(worst[idx], gap)
                # part (f): pivotal offers stop alpha in every equilibrium at Phi_N + n*eps
                dom, eqs, outlay = pivotal_scheme_check(n, winning, q)
                assert dom and eqs == [tuple([0] * n)], (name, q, dom, eqs)
                assert abs(outlay - (phi_n + n * 0.01)) < 1e-9, (name, q, outlay, phi_n)
                n_pivotal += 1
                if phi_n > phi_c + TOL:
                    order_violations += 1
                k_below_c += phi_k < phi_c - TOL
                k_above_c += phi_k > phi_c + TOL
                n_games += 1
    print(f"games checked: {n_games}; offers per game: 8^n on a grid with step {DELTA}")
    print("largest excess of the grid minimum over the formula (must be <= n*DELTA):")
    print(f"  Phi_N (some equilibrium): {worst[0]:.2f}   Phi_C (every equilibrium): {worst[1]:.2f}"
          f"   Phi_K (joint payoff): {worst[2]:.2f}")
    print(f"violations of Phi_N <= Phi_C: {order_violations}")
    print(f"pivotal offers (part f): all-oppose is the unique undominated equilibrium at outlay "
          f"Phi_N + n*eps in {n_pivotal} of {n_games} games")
    print(f"games with Phi_K < Phi_C: {k_below_c}; with Phi_K > Phi_C: {k_above_c}"
          "  (compensation can lower or raise Washington's price)")

    # ---- Council illustration with 2026 population weights (shares from pop_check.py) ----
    P = dict(DE=18.47, FR=15.18, IT=13.19, ES=10.86, PL=8.29, RO=4.21, NL=4.02, BE=2.63, CZ=2.42,
             PT=2.38, SE=2.34, GR=2.30, HU=2.11, AT=2.03, BG=1.42, DK=1.32, FI=1.24, SK=1.21,
             IE=1.20, HR=0.86, LT=0.64, SI=0.47, LV=0.41, EE=0.30, CY=0.22, LU=0.15, MT=0.13)
    names = sorted(P, key=lambda k: P[k])
    tot = sum(P.values())

    def phi_c_council(qmap):
        """min over blocking coalitions (>=13 members, or >=4 members with >35% of population)
        of the sum of [q_i]^+, by exact dynamic programming over (members, population)."""
        w = {k: int(round(P[k] * 100)) for k in P}
        best = {(0, 0): 0.0}
        for k in P:
            new = dict(best)
            for (c, s), val in best.items():
                key = (min(c + 1, 13), min(s + w[k], 3501))
                v2 = val + max(qmap[k], 0.0)
                if v2 < new.get(key, float("inf")) - 1e-12:
                    new[key] = v2
            best = new
        return min(v for (c, s), v in best.items() if c >= 13 or (c >= 4 and s > 3500))

    equal = {k: 1.0 / 27 for k in P}
    bypop = {k: P[k] / tot for k in P}
    print("\nCouncil determination (qualified majority), joint stake normalised to 1:")
    print(f"  equal stakes:            Phi_N = 0, Phi_C = {phi_c_council(equal):.4f}, Phi_K = 1")
    print(f"  stakes by population:    Phi_N = 0, Phi_C = {phi_c_council(bypop):.4f}, Phi_K = 1")
    small13 = names[:13]
    print(f"  13 smallest members hold {sum(P[k] for k in small13):.2f}% of population")
    front = ["PL", "LT", "LV", "EE", "FI", "RO"]
    qf = dict(bypop)
    scale = 1.0
    for k in front:
        qf[k] = 0.0
    s = sum(qf.values())
    qf = {k: v / s for k, v in qf.items()}
    print(f"  stakes by population, six frontline members at zero: Phi_C = {phi_c_council(qf):.4f}")
    east13 = ["PL", "LT", "LV", "EE", "FI", "RO", "SE", "DK", "CZ", "SK", "HU", "BG", "HR"]
    qe = dict(bypop)
    for k in east13:
        qe[k] = 0.0
    s = sum(qe.values())
    qe = {k: v / s for k, v in qe.items()}
    print(f"  stakes by population, thirteen eastern and Nordic members at zero: "
          f"Phi_C = {phi_c_council(qe):.4f}")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
