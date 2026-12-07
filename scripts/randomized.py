"""Finite oblivious prefix distributions. Exact dual separation by backward DP."""

from fractions import Fraction as F
from functools import cache
from math import lcm
from game import Offline


def inputs(m):
    base = [1] * m + [2] * m
    # Approximate geometric growth, starting with the size that would
    # make total load equal to m times the new job size.
    total = sum(base)
    seq = base.copy()
    for _ in range(m):
        p = round(F(total, m - 1))
        seq.append(p)
        total += p
    return seq, [m, 2 * m] + list(range(2 * m + 1, 3 * m + 1))


def payoff(m, prob):
    seq, stops = inputs(m)
    opt = Offline(m)
    costs = [opt(tuple(seq[:t])) for t in stops]
    opt.close()
    opt.__call__.cache_clear()
    # coef[t] * makespan is the unconditional contribution to expected ratio.
    w = [F(p, c) for p, c in zip(prob, costs)]
    den = lcm(*(v.denominator for v in w))
    coef = {t: int(v * den) for t, v in zip(stops, w)}

    @cache
    def value(t, loads):
        here = coef.get(t, 0) * loads[-1]
        if t == len(seq):
            return here
        p = seq[t]
        return here + min(
            value(t + 1, tuple(sorted(loads[:i] + (x + p,) + loads[i + 1 :])))
            for i, x in enumerate(loads)
            if not i or x != loads[i - 1]
        )

    loads = (0,) * m
    val = F(value(0, loads), den)
    profile = []
    for t, p in enumerate(seq):
        candidates = [
            tuple(sorted(loads[:i] + (x + p,) + loads[i + 1 :])) for i, x in enumerate(loads)
        ]
        loads = min(candidates, key=lambda nxt: value(t + 1, nxt))
        if t + 1 in stops:
            profile.append(F(loads[-1], costs[len(profile)]))
    value.cache_clear()
    assert sum(x * y for x, y in zip(prob, profile)) == val
    return val, profile


def discover(m):
    from scipy.optimize import linprog

    n = len(inputs(m)[1])
    prob = [F(1, n)] * n
    profiles = []
    for _ in range(80):
        val, row = payoff(m, prob)
        if row in profiles:
            break
        profiles.append(row)
        res = linprog(
            [0] * n + [-1],
            A_ub=[[-float(x) for x in r] + [1] for r in profiles],
            b_ub=[0] * len(profiles),
            A_eq=[[1] * n + [0]],
            b_eq=[1],
            bounds=(0, None),
        )
        assert res.success
        weights = [F(float(x)).limit_denominator(10**6) for x in res.x[:-1]]
        prob = [x / sum(weights) for x in weights]
    return prob


if __name__ == "__main__":
    import sys

    if "--search" in sys.argv:
        for m in (3, 4, 5):
            d = discover(m)
            print(m, [str(x) for x in d], str(payoff(m, d)[0]), flush=True)
    else:
        weights = {3: [0, 0, 5, 7, 10], 4: [0, 3, 4, 6, 7, 0], 5: [0, 3, 4, 5, 6, 8, 0]}
        for m, nums in weights.items():
            prob = [F(x, sum(nums)) for x in nums]
            assert min(prob) >= 0 and sum(prob) == 1
            value, _ = payoff(m, prob)
            classical = F(m**m, m**m - (m - 1) ** m)
            assert value < classical
            print(
                f"m={m} jobs={inputs(m)[0]} stops={inputs(m)[1]} masses={nums}/{sum(nums)} "
                f"exact_dual={value} classical={classical}"
            )
