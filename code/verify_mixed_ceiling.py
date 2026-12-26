"""Check width intervals by sorted-level search and by independent graph optimization."""

import json
from collections import defaultdict

from chain_multiplicity_extrema import maximize_multiplicity
from mixed_ceiling import mixed_tree_levels, unrestricted_ceiling_time, width_interval
from verify_minimum_rank_realization import check


def check_intervals():
    intervals = witnesses = 0
    for d in range(2, 9):
        layer = {1: {0}}
        for t in range(1, 9):
            following = defaultdict(set)
            for width, totals in layer.items():
                for child in range(d * width, min(280, (d + 1) * width) + 1):
                    following[child].update(s + width for s in totals)
            layer = following
            for k in range(1, 281):
                interval = width_interval(d, 1, k, t)
                expected = set() if interval is None else set(range(interval[0], interval[1] + 1))
                assert expected == layer.get(k, set()), (d, k, t)
                intervals += 1
                if expected:
                    for w in {min(expected), max(expected), (min(expected) + max(expected)) // 2}:
                        levels = mixed_tree_levels(d, k, w, t)
                        assert levels[0] == 1 and levels[-1] == k and sum(levels[:-1]) == w
                        assert all(d*a <= b <= (d+1)*a for a, b in zip(levels, levels[1:]))
                        witnesses += 1
    return intervals, witnesses


def verify():
    intervals, witnesses = check_intervals()
    graph_checks = sharp = replays = 0
    for d in range(2, 6):
        for w in range(2, 9):
            for r in range(1, w):
                k = 1 + (d - 1) * w + r
                t = unrestricted_ceiling_time(d, w, r)
                target = d**(w-r) * (d+1)**r
                for deadline in (t - 1, t):
                    best = maximize_multiplicity(k + w, k, deadline)
                    assert (best is not None and best.multiplicity == target) == (deadline == t)
                    graph_checks += 1
    examples = []
    for d in range(2, 8):
        for m in range(1, 6):
            D = d + 1
            top = D**m
            r = (top - 1) // d
            w = r + (d + 1)*top - 1
            k = d*d*top - (d-1)
            t = m + 2
            assert unrestricted_ceiling_time(d, w, r) == t
            assert mixed_tree_levels(d, k, w, t) is None
            later = mixed_tree_levels(d, k, w, t + 1)
            if later is not None:
                assert len(later) == t + 2
            if d == 2 and m in (2, 5):
                examples.append(dict(d=d,m=m,k=k,w=w,graph_rounds=t,tree_levels=later))
            if k + w <= 2000:
                rows = [(d,) * (d*top - 1), (d,) * top]
                rows.extend((D,) * D**j for j in reversed(range(m)))
                assert check(k, rows) == (w + k, 1)
                replays += 1
            sharp += 1
    # Huge mixed case: verify every inequality on the compact certificate.
    d, m = 2, 120
    top = 3**m
    k, w = 4*top-1, (top-1)//2 + 3*top-1
    levels = mixed_tree_levels(d, k, w, m + 3)
    assert len(levels) == m+4 and sum(levels[:-1]) == w and levels[-1] == k
    assert all(2*a <= b <= 3*a for a,b in zip(levels, levels[1:]))
    return dict(interval_comparisons=intervals, compact_witnesses=witnesses,
                unrestricted_extremum_checks=graph_checks, sharp_family_parameters=sharp,
                unicyclic_graph_replays=replays, examples=examples, large_leaf_digits=len(str(k)))


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
