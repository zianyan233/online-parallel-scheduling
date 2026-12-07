"""Input trie based on Janke, Tables 3(b,c), with a modified 3a endgame."""

from fractions import Fraction
from game import win_tree

# Each row lists the penultimate layer, gap, first three probes, the options
# for the fourth job and for the final job.
CASES = [
    (
        [4620, 4578, 4666, 4666],
        46,
        [12510, 12534, 12556],
        [14152, 14181, 14194],
        [24974, 25014, 25044],
    ),
    (
        [4620, 4586, 4674, 4674],
        46,
        [12529, 12550, 12575],
        [14170, 14196, 14210],
        [25007, 25045, 25079],
    ),
    (
        [4620, 4578, 4535, 4620],
        42,
        [12413, 12436, 12455],
        [14051, 14074, 14091],
        [24787, 24823, 24849],
    ),
    (
        [4620, 4586, 4546, 4628],
        42,
        [12427, 12450, 12469],
        [14064, 14089, 14103],
        [24814, 24851, 24877],
    ),
    (
        [4620, 4578, 4535, 4452],
        43,
        [12321, 12345, 12364],
        [13951, 13968, 13982],
        [24604, 24640, 24666],
    ),
    (
        [4620, 4578, 4535, 4460],
        35,
        [12323, 12344, 12358],
        [13955, 13974, 13985],
        [24615, 24648, 24667],
    ),
    (
        [4620, 4578, 4535, 4468],
        51,
        [12330, 12359, 12381],
        [13954, 13979, 13998],
        [24614, 24659, 24689],
    ),
    (
        [4620, 4586, 4546, 4468],
        40,
        [12339, 12362, 12379],
        [13971, 13990, 14005],
        [24642, 24677, 24701],
    ),
]


def sequences(modified=True):
    pre = [4] * 4 + [19] * 4 + [59] * 3 + [67] + [286] * 4 + [800] * 3 + [918]
    seqs = [[v * 100 for v in pre + [4620] + [4730] * 3 + [12652] * 3 + [14348, 25304]]]
    for a, (layer, g, s, b, f) in enumerate(CASES):
        for k in range(3):
            seq = pre + layer + s[: k + 1] + [s[k] - g] * (2 - k) + [b[k], f[k]]
            seq = [v * 100 for v in seq]
            if modified and a == 2 and k >= 1:
                seq[25] -= 1
                if k == 2:
                    seq[27] -= 1
                    seq[28] -= 1
            seqs.append(seq)
    return seqs


if __name__ == "__main__":
    assert win_tree(4, sequences(), Fraction(4304999, 2484899), "tree4.json")
