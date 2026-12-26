"""Compare the cycle-rank formula with all labeled simple graphs up to order six."""

import json
from itertools import combinations


def minimum_rank(k, profile):
    pool = previous = k
    waits = max_old = 0
    for row in profile:
        sources, width = sum(row), len(row)
        if sources > pool:
            return None
        waits += max(0, sources - previous)
        pool += width - sources
        max_old = max(max_old, pool - width)
        previous = width
    return max(0, 1 + max(waits, max_old) - pool)


def rows(pool, remaining, smallest=1):
    if remaining:
        for first in range(smallest, pool + 1):
            yield (first,)
            for tail in rows(pool - first, remaining - 1, first):
                yield (first,) + tail


def profiles(pool, remaining):
    if not remaining:
        yield ()
    for row in rows(pool, remaining):
        for tail in profiles(pool - sum(row) + len(row), remaining - len(row)):
            yield (row,) + tail


def observe(adj, blue):
    white = ((1 << len(adj)) - 1) ^ blue
    profile = []
    while white:
        counts = {}
        for i, neighbors in enumerate(adj):
            if blue & (1 << i):
                target = neighbors & white
                if target and target & (target - 1) == 0:
                    counts[target] = counts.get(target, 0) + 1
        if not counts:
            return None
        profile.append(tuple(sorted(counts.values())))
        changed = sum(counts)
        white ^= changed
        blue |= changed
    return tuple(profile)


def connected(adj):
    reached = frontier = 1
    while frontier:
        vertex = frontier & -frontier
        frontier ^= vertex
        fresh = adj[vertex.bit_length() - 1] & ~reached
        reached |= fresh
        frontier |= fresh
    return reached.bit_count() == len(adj)


def verify(n):
    pairs = list(combinations(range(n), 2))
    best, exactly_one = {}, set()
    graphs = checks = 0
    for m in range(n - 1, len(pairs) + 1):
        for edges in combinations(pairs, m):
            adj = [0] * n
            for i, j in edges:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            if not connected(adj):
                continue
            graphs += 1
            for blue in range(1, 1 << n):
                checks += 1
                profile = observe(adj, blue)
                if profile is not None:
                    key = (blue.bit_count(), profile)
                    best.setdefault(key, m - n + 1)
                    if m == n:
                        exactly_one.add(key)
    predicted, predicted_one = {}, set()
    for k in range(1, n + 1):
        for profile in profiles(k, n - k):
            key = (k, profile)
            rank = minimum_rank(k, profile)
            predicted[key] = rank
            if rank <= 1 and k >= 2 and n >= 3 and key != (2, ((1,),)):
                predicted_one.add(key)
    assert best == predicted, (n, best.items() ^ predicted.items())
    assert exactly_one == predicted_one, (n, exactly_one ^ predicted_one)
    return dict(n=n, connected_graphs=graphs, initial_sets_checked=checks,
                profiles=len(best), exactly_unicyclic_profiles=len(exactly_one),
                minimum_rank_histogram={r: list(best.values()).count(r)
                                        for r in sorted(set(best.values()))})


if __name__ == "__main__":
    print(json.dumps([verify(n) for n in range(1, 7)], indent=2))
