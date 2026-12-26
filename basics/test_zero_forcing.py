"""Examples and a target-by-target reference check."""
from itertools import combinations
import unittest

from zero_forcing import graph, propagation_time


def reference(n, edges, seeds):
    # Build an independent adjacency representation from the edge list.
    neighbors = [0] * n
    for u, v in edges:
        neighbors[u] |= 1 << v
        neighbors[v] |= 1 << u
    white = ((1 << n) - 1) ^ seeds
    for step in range(n + 1):
        if not white:
            return step
        targets = 0
        for v in range(n):
            if white & (1 << v) and any(
                not (white & (1 << u)) and (neighbors[u] & white) == (1 << v)
                for u in range(n)
            ):
                targets |= 1 << v
        if not targets:
            return None
        white ^= targets
    raise AssertionError("each nonempty round must shrink the white set")


class ZeroForcingTests(unittest.TestCase):
    def test_examples(self):
        path = graph(5, [(0, 1), (1, 2), (2, 3), (3, 4)])
        self.assertEqual(propagation_time(path, [0]), 4)
        self.assertEqual(propagation_time(path, [0, 4]), 2)
        self.assertIsNone(propagation_time(path, [2]))
        self.assertEqual(propagation_time(path, range(5)), 0)
        self.assertIsNone(propagation_time(graph(3, [(0, 1)]), [0]))
        self.assertEqual(propagation_time(graph(0, []), []), 0)

    def test_invalid_input(self):
        for edges in [[(0, 0)], [(0, 2)], [(-1, 1)]]:
            with self.assertRaises(ValueError):
                graph(2, edges)
        with self.assertRaises(ValueError):
            propagation_time(graph(2, []), [2])

    def test_all_graphs_through_five_vertices(self):
        count = 0
        for n in range(6):
            possible = list(combinations(range(n), 2))
            for mask in range(1 << len(possible)):
                edges = [e for i, e in enumerate(possible) if mask & (1 << i)]
                adj = graph(n, edges)
                for seeds in range(1 << n):
                    blue = [v for v in range(n) if seeds & (1 << v)]
                    self.assertEqual(propagation_time(adj, blue), reference(n, edges, seeds))
                    count += 1
        self.assertEqual(count, 33867)


if __name__ == "__main__":
    unittest.main()
