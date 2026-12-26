"""Compare the compact construction with explicit breadth-first source trees."""

import json

from chain_multiplicity_extrema import balanced_sizes
from mixed_ceiling import unrestricted_ceiling_time
from mixed_shallow_subtrees import shallow_subtree_schedule
from tree_multiplicity_ceiling import signed_radix_weight
from verify_minimum_rank_realization import check
from verify_mixed_fastest_rank import direct_rank


def explicit_schedule(d, w, r):
    k = 1 + (d - 1)*w + r
    children = [[] for _ in range(k + w)]
    parent = [None] * (k + w)
    next_id = 1
    for u in range(w):
        for v in range(next_id, next_id + d + (u < r)):
            children[u].append(v)
            parent[v] = u
        next_id += len(children[u])
    time = [0] * (k + w)
    for u in reversed(range(w)):
        time[u] = 1 + max(time[v] for v in children[u])
    rows = [[0, 0] for _ in range(time[0])]
    for u in range(w):
        rows[time[u]-1][0] += 1
        rows[time[u]-1][1] += len(children[u])
    waits = sum(time[p] > time[v] + 1 for v, p in enumerate(parent) if p is not None)
    return tuple(map(tuple, rows)), waits


def profile_rank(d, k, rows):
    pool, old, rises = k, 0, 0
    for b, a in rows:
        assert b > 0 and d*b <= a <= (d+1)*b and a <= pool
        unused = pool - a
        rises += max(0, unused - old)
        pool, old = unused + b, unused
    assert pool == 1 and old == 0
    return rises


def verify():
    trees = replays = optima = lower_checks = 0
    for d in range(2, 8):
        for w in range(1, 36):
            for r in range(w + 1):
                k = 1 + (d-1)*w + r
                plan = shallow_subtree_schedule(d, w, r)
                rows, waits = explicit_schedule(d, w, r)
                assert rows == plan.rounds and waits == plan.waiting_roots
                assert len(rows) == unrestricted_ceiling_time(d, w, r)
                bound, s = 0, plan.shallow_leaves
                while s:
                    bound += d
                    s //= d
                rank = profile_rank(d, k, rows)
                assert rank <= waits <= min(bound, plan.shallow_leaves)
                trees += 1
                if w <= 13 and 0 < r < w:
                    actual = check(k, [balanced_sizes(a, b) for b, a in rows])[1]
                    assert actual == rank
                    replays += 1
                    optimum = direct_rank(d, w, r, len(rows))
                    assert optimum <= rank
                    optima += 1
    examples = []
    for d in range(2, 9):
        for base, residue in ((d, 2), (d+1, 0)):
            for a in range(3, 46):
                if (a-residue) % (base-1):
                    continue
                k = (base**(2*a)-1)//(base**2-1)
                if base == d:
                    w, r = (k-2)//(d-1), 1
                else:
                    w = k//d
                    r = w-1
                assert k == 1+(d-1)*w+r
                assert signed_radix_weight(k, base) == a
                plan = shallow_subtree_schedule(d, w, r)
                rank = profile_rank(d, k, plan.rounds)
                assert (a-1)//2 <= rank <= plan.waiting_roots
                lower_checks += 1
                if d == 2 and a == 12:
                    examples.append(dict(d=d,w=w,r=r,k=k,rounds=len(plan.rounds),
                                         shallow=plan.shallow_leaves,waiting=plan.waiting_roots,
                                         profile_rank=rank,lower_bound=(a-1)//2))
    return dict(explicit_source_trees=trees, simulated_graphs=replays,
                independent_optimum_checks=optima, signed_weight_family_checks=lower_checks,
                examples=examples)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
