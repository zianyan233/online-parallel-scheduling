from fractions import Fraction
from game import win_tree

PHASES = [
    [123] * 6,
    [299] * 4 + [327, 545],
    [3227] * 6,
    [11249] * 5 + [11847],
    [27464] * 5 + [46283],
    [201825] * 5 + [202546],
    [692922] * 5 + [747850],
    [1708505] * 5 + [2844530],
    [3417010],
]

if __name__ == "__main__":
    assert win_tree(6, [sum(PHASES, [])], Fraction(26745, 15074), "tree6.json")
