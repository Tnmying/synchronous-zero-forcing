"""Replay permanent leaks and compare counts with the source-set polynomial."""

from itertools import combinations
from math import comb
import json

from verify_cycle_rank_profiles import connected


def replay(adj, initial, leaks):
    white = (1 << len(adj)) - 1 - initial
    layers = []
    counts = []
    while white:
        sources = {}
        for u, neighbors in enumerate(adj):
            if (white | leaks) & (1 << u):
                continue
            v = neighbors & white
            if v.bit_count() == 1:
                sources[v] = sources.get(v, 0) + 1
        if not sources:
            return None, ()
        layer = sum(sources)
        layers.append(layer)
        counts.extend(sources.values())
        white ^= layer
    return layers, counts


def polynomial(n, sizes):
    unused = n - sum(sizes)
    coefficients = [comb(unused, j) for j in range(unused + 1)]
    for size in sizes:
        result = [0] * (len(coefficients) + size - 1)
        for i, value in enumerate(coefficients):
            for j in range(size):
                result[i + j] += value * comb(size, j)
        coefficients = result
    return coefficients


def check(adj, seeds):
    baseline, sizes = replay(adj, seeds, 0)
    if baseline is None or not sizes:
        return 0
    n = len(adj)
    counts = [0] * (n + 1)
    for leaks in range(1 << n):
        if replay(adj, seeds, leaks)[0] == baseline:
            counts[leaks.bit_count()] += 1
    coeff = polynomial(n, sizes)
    assert counts == coeff + [0] * (len(counts) - len(coeff))
    d, r = divmod(n - 1, len(sizes))
    maximum = polynomial(n, [d] * (len(sizes) - r) + [d + 1] * r)
    assert all(a <= b for a, b in zip(coeff, maximum))
    assert (coeff == maximum) == (sorted(sizes) == [d] * (len(sizes) - r) + [d + 1] * r)
    return 1 << n


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    pairs = leak_sets = 0
    for n in range(2, 6):
        edges = list(combinations(range(n), 2))
        for mask in range(1 << len(edges)):
            adj = [0] * n
            for i, (u, v) in enumerate(edges):
                if mask & (1 << i):
                    adj[u] |= 1 << v
                    adj[v] |= 1 << u
            if connected(adj):
                for initial in range(1, (1 << n) - 1):
                    total = check(adj, initial)
                    pairs += bool(total)
                    leak_sets += total
    # Two children of the root, one an internal vertex with three seed children.
    # Delay the other child (seed 0) by attaching it to that internal vertex.
    adj = [48, 16, 16, 16, 47, 17]
    # Seed 0 would itself be another source for vertex 4 only if 5 were blue.
    assert replay(adj, 15, 0)[1] == [3, 2]
    assert check(adj, 15) == 64
    print(json.dumps(dict(successful_nontrivial_graph_seed_pairs_through_five=pairs,
                          leak_sets_replayed=leak_sets, mixed_witness_leak_sets=64)))


if __name__ == "__main__":
    main()
