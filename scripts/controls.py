"""Replay the unmodified four- and six-machine seeds at the improved targets."""

from fractions import Fraction

from four import sequences
from game import win_tree


def original_six_jobs():
    # Xiao and Tan, supplementary instance I1, in units of 1/100000.
    return (
        [100000] * 6
        + [269055] * 4
        + [285871, 463172]
        + [2607081] * 6
        + [9167978] * 5
        + [9708907]
        + [22396767] * 5
        + [37747920]
        + [164845561] * 5
        + [165401639]
        + [565968130] * 5
        + [610758996]
        + [1395409359] * 5
        + [2323356582]
        + [2790818718]
    )


if __name__ == "__main__":
    assert not win_tree(4, sequences(modified=False), Fraction(4304999, 2484899))
    assert not win_tree(6, [original_six_jobs()], Fraction(26745, 15074))
