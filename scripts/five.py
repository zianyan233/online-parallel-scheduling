"""Rational five-machine reproduction of Xiao--Tan's algebraic seed."""

from fractions import Fraction as F
from game import win_tree


def root_interval():
    def f(x):
        return (((16 * x - 46) * x - 32) * x - 13) * x + 42

    lo, hi = F(0), F(1)
    for _ in range(75):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    assert f(lo) > 0 > f(hi)
    return lo, hi


def sequence():
    lo, hi = root_interval()
    b = (lo + hi) / 2
    s = 15 * b * (2 * b - 1)
    u = (6 - 4 * b) * s / (5 * b)
    v = (u + s) / (2 * b - 1)
    t = (2 * b + 1) * s - u
    w = 4 * (v - s) - 5 * u - t
    r4 = b * u
    r3 = (2 * (v - s) - 5 * r4 - t) / 3
    r2 = s / 5 - r3
    r1 = u - r2 - r3 - r4
    return [
        round(j * 10**10)
        for j in [r1] * 5 + [r2] * 5 + [r3] * 5 + [r4] * 5 + [s] * 4 + [t] + [v] * 4 + [w, 2 * v]
    ]


if __name__ == "__main__":
    lo, hi = root_interval()
    print("beta interval", lo, hi)
    q = [sequence()]
    assert win_tree(5, q, F("1.74915961"), "tree5.json")
    assert not win_tree(5, q, F("1.74916"))
