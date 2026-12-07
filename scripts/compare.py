"""Exact record comparisons and phase compatibility for the coprime lift."""

from fractions import Fraction as F
from pathlib import Path
from five import root_interval

DATA = Path(__file__).with_name("data")


def minima(m):
    rows = {}
    for line in (DATA / f"certificate_{m}.txt").read_text().splitlines():
        i, p, k = map(int, line.split())
        rows.setdefault(i, p)
    return rows


def main():
    a = minima(8192)
    b = minima(8193)
    assert a == b and len(a) == 38
    R = F(18883, 10000)
    f = a[38]
    s = sum(a[i] for i in range(1, 38))
    assert s == 1132053215134816833866863203
    assert f == 1274404159782524860820514694
    assert F(s + f, f) >= R
    print("matched all 37 phase minima and final job", f)
    print("sum of phase minima", s, "terminal ratio at least", F(s + f, f))
    print("coprime lift valid for every m >=", 8192 * 8191)
    values = [
        (4, F(4304999, 2484899), F(14350, 8283)),
        (6, F(26745, 15074), F("1.77424016")),
        (8192, R, F("1.887111")),
    ]
    for m, new, old in values:
        assert new > old
        print(f"m={m} certified={new} comparison={old} gain={new - old}")
    lo, hi = root_interval()
    replica = F(195899221709, 111996194980)
    assert replica < 1 + lo and 1 + hi < F("1.74916")
    print(f"m=5 exact root bracket ({lo},{hi}); replica below algebraic bound")


if __name__ == "__main__":
    main()
