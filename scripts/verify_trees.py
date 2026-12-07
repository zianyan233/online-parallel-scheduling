"""Verify a scheduling decision DAG, including the offline optimum at each leaf."""

import gzip
import json
from fractions import Fraction
from functools import cache
from math import gcd
from pathlib import Path
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fits(jobs, machines, capacity):
    """Try every placement up to permutation of bins with equal free space."""
    if capacity < max(jobs) or sum(jobs) > machines * capacity:
        return False
    descending = sorted(jobs, reverse=True)

    @cache
    def place(index, space):
        if index == len(descending):
            return True
        job = descending[index]
        for bin_index, free in enumerate(space):
            if free < job or (bin_index and free == space[bin_index - 1]):
                continue
            remaining = list(space)
            remaining[bin_index] -= job
            if place(index + 1, tuple(sorted(remaining))):
                return True
        return False

    feasible = place(0, (capacity,) * machines)
    place.cache_clear()
    return feasible


def verify(path, machines, target):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        tree = json.load(stream)
    require(tree["m"] == machines, "unexpected machine count")
    nodes = tree["nodes"]
    seen = {}
    tested = {}
    ratios = []

    def visit(index, prefix, loads):
        require(type(index) is int and 0 <= index < len(nodes), "invalid node ID")
        if index in seen:
            require(seen[index] == (prefix, loads), "inconsistent shared state")
            return
        seen[index] = (prefix, loads)
        node = nodes[index]
        if set(node) == {"opt"}:
            optimum = node["opt"]
            require(prefix and type(optimum) is int and optimum > 0, "invalid leaf")
            if prefix not in tested:
                unit = gcd(*prefix)
                require(optimum % unit == 0, "off-lattice optimum")
                jobs = tuple(job // unit for job in prefix)
                capacity = optimum // unit
                require(fits(jobs, machines, capacity), "infeasible optimum")
                require(not fits(jobs, machines, capacity - 1), "smaller optimum exists")
                tested[prefix] = optimum
            require(tested[prefix] == optimum, "inconsistent optimum")
            ratios.append(Fraction(loads[-1], optimum))
            return

        require(set(node) == {"job", "edges"}, "invalid internal node")
        job = node["job"]
        require(type(job) is int and job > 0, "invalid job size")
        edges = node["edges"]
        require(set(edges) == {str(load) for load in loads}, "incomplete placement edges")
        for label, child in edges.items():
            updated = list(loads)
            updated[loads.index(int(label))] += job
            visit(child, prefix + (job,), tuple(sorted(updated)))

    visit(0, (), (0,) * machines)
    require(len(seen) == len(nodes), "unreachable nodes")
    minimum = min(ratios)
    require(minimum == target, "unexpected minimum leaf ratio")
    depth = max(len(prefix) for prefix, _ in seen.values())
    print(
        f"m={machines} nodes={len(nodes)} leaves={len(ratios)} distinct_leaf_OPT={len(tested)} "
        f"max_depth={depth} minimum={minimum}",
        flush=True,
    )


if __name__ == "__main__":
    data = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name("data")
    verify(data / "tree4.json", 4, Fraction(4304999, 2484899))
    verify(data / "tree5.json", 5, Fraction(195899221709, 111996194980))
    verify(data / "tree6.json.gz", 6, Fraction(26745, 15074))
