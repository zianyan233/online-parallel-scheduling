"""Exact prefix game on a finite trie of integer job sequences."""

import subprocess
from fractions import Fraction
from functools import cache
from pathlib import Path


class Offline:
    def __init__(self, m):
        self.m = m
        self.process = subprocess.Popen(
            [str(Path.cwd() / "packing")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
        )

    @cache
    def __call__(self, jobs):
        self.process.stdin.write(" ".join(map(str, (self.m, len(jobs), *jobs))) + "\n")
        self.process.stdin.flush()
        return int(self.process.stdout.readline())

    def close(self):
        self.process.stdin.close()
        assert self.process.wait() == 0


def win_tree(m, sequences, target, outfile=None):
    import json

    children = {}
    for seq in sequences:
        for i, v in enumerate(seq):
            children.setdefault(tuple(seq[:i]), set()).add(v)
    offline = Offline(m)
    policy = {}

    @cache
    def win(prefix, loads):
        if prefix and loads[-1] * target.denominator >= target.numerator * offline(prefix):
            policy[prefix, loads] = 0
            return True
        for job in sorted(children.get(prefix, ()), reverse=True):
            for i, old in enumerate(loads):
                if i and old == loads[i - 1]:
                    continue
                nxt = tuple(sorted(loads[:i] + (old + job,) + loads[i + 1 :]))
                if not win(prefix + (job,), nxt):
                    break
            else:
                policy[prefix, loads] = job
                return True
        return False

    root = ((), (0,) * m)
    won = win(*root)
    seen = {}
    leaf_ratios = []
    if won:

        def visit(prefix, loads):
            key = (prefix, loads)
            if key in seen:
                return
            job = policy[key]
            if job:
                seen[key] = job
                for i, old in enumerate(loads):
                    if not i or old != loads[i - 1]:
                        nxt = tuple(sorted(loads[:i] + (old + job,) + loads[i + 1 :]))
                        visit(prefix + (job,), nxt)
            else:
                seen[key] = -offline(prefix)
                leaf_ratios.append(Fraction(loads[-1], offline(prefix)))

        visit(*root)
        if outfile:
            # Node IDs are positions. An edge label is the pre-placement load.
            keys = list(seen)
            ids = {key: i for i, key in enumerate(keys)}
            nodes = []
            for p, l in keys:
                v = seen[p, l]
                if v < 0:
                    nodes.append({"opt": -v})
                else:
                    edges = {}
                    for i, old in enumerate(l):
                        nl = tuple(sorted(l[:i] + (old + v,) + l[i + 1 :]))
                        edges[old] = ids[p + (v,), nl]
                    nodes.append({"job": v, "edges": edges})
            with open(outfile, "w") as f:
                json.dump(dict(m=m, nodes=nodes), f, separators=(",", ":"))
    print(
        "game",
        m,
        "target",
        target,
        "won",
        won,
        "visited",
        win.cache_info().currsize,
        "offline prefixes",
        offline.__call__.cache_info().currsize,
        "certificate nodes",
        len(seen),
        "leaves",
        len(leaf_ratios),
        "minimum",
        min(leaf_ratios, default=None),
        flush=True,
    )
    offline.close()
    offline.__call__.cache_clear()
    return won
