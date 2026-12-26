"""Check labeled profiles, connectivity and minimal edge count on constructed graphs."""

import json
from random import Random

from minimum_rank_realization import blocker_components, realize_minimum_rank
from verify_cycle_rank_profiles import minimum_rank, profiles


def check(k, profile):
    graph = realize_minimum_rank(k, profile)
    n = k + sum(map(len, profile))
    assert len(graph) == n
    assert all(len(row) == len(set(row)) and u not in row and
               all(u in graph[v] for v in row) for u, row in enumerate(graph))
    reached = {0}
    queue = [0]
    for u in queue:
        for v in graph[u]:
            if v not in reached:
                reached.add(v)
                queue.append(v)
    assert len(reached) == n
    rank = sum(map(len, graph)) // 2 - n + 1
    assert rank == minimum_rank(k, profile), (k, profile, rank)
    blue = set(range(k))
    for row in profile:
        counts = {}
        for u in blue:
            white = set(graph[u]) - blue
            if len(white) == 1:
                v = white.pop()
                counts[v] = counts.get(v, 0) + 1
        assert counts == dict(enumerate(row, start=len(blue))), (k, profile, counts)
        blue.update(counts)
    assert len(blue) == n
    return n, rank


def main():
    assert blocker_components([2, 1], [[0, 1], [0, 2]], 0).count(0) == 1
    small = 0
    for n in range(1, 13):
        for k in range(1, n + 1):
            for profile in profiles(k, n - k):
                check(k, profile)
                small += 1

    rng = Random(20261122)
    max_order = max_rank = 0
    for _ in range(1000):
        pool = k = rng.randint(2, 100)
        profile = []
        for _ in range(rng.randint(2, 40)):
            width = rng.randint(1, pool)
            sources = rng.randint(width, min(pool, width + 3))
            row = [1] * width
            for _ in range(sources - width):
                row[rng.randrange(width)] += 1
            profile.append(row)
            pool -= sources - width
        n, rank = check(k, profile)
        max_order = max(max_order, n)
        max_rank = max(max_rank, rank)
    print(json.dumps(dict(exhaustive_profiles_through_order_12=small,
                          random_seed=20261122, random_profiles=1000,
                          random_max_order=max_order, random_max_rank=max_rank), indent=2))


if __name__ == "__main__":
    main()
