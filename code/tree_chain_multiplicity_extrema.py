"""Exact tree extrema parameterized by the number of initially white vertices."""

from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations
from math import prod

from chain_multiplicity_extrema import balanced_sizes, connect_through_seeds


@dataclass(frozen=True)
class TreeExtremum:
    multiplicity: int
    adjacency: tuple[tuple[int, ...], ...]
    seeds: tuple[int, ...]
    completion: int


@cache
def rooted_trees(white, blue, connector):
    """Canonical rooted syntax trees. A connector root will have a white parent."""
    if connector:
        if not blue or not white:
            return ()
        children = rooted_forests(white, blue - 1, white_roots=True)
    else:
        if not white:
            return ()
        children = rooted_forests(white - 1, blue, white_roots=False)
    return tuple((white, blue, connector, forest) for forest in children)


@cache
def rooted_forests(white, blue, white_roots):
    if white == blue == 0:
        return ((),)
    candidates = sorted(
        tree
        for w in range(white + 1)
        for b in range(blue + 1)
        for connector in ((False,) if white_roots else (False, True))
        for tree in rooted_trees(w, b, connector)
    )

    def fill(w, b, start):
        if w == b == 0:
            yield ()
            return
        for index in range(start, len(candidates)):
            child = candidates[index]
            cw, cb, _, _ = child
            if cw <= w and cb <= b:
                for suffix in fill(w - cw, b - cb, index):
                    yield (child, *suffix)

    return tuple(fill(white, blue, 0))


def unpack_core(forest, white, blue):
    adjacency = [set() for _ in range(white + blue)]
    labels = (iter(range(white)), iter(range(white, white + blue)))

    def visit(tree):
        _, _, connector, children = tree
        root = next(labels[connector])
        for child in children:
            neighbor = visit(child)
            adjacency[neighbor].add(root)
            adjacency[root].add(neighbor)
        return root

    for tree in forest:
        visit(tree)
    return adjacency


def completion_after_first(adjacency, white, first, deadline):
    """Simulate the retained core after leaves have forced the first targets."""
    remaining = set(range(white)).difference(first)
    completion = 1
    multiplicity = 1
    while remaining and completion < deadline:
        incoming = Counter()
        for source, neighbors in enumerate(adjacency):
            if source in remaining:
                continue
            targets = neighbors & remaining
            if len(targets) == 1:
                incoming[next(iter(targets))] += 1
        if not incoming:
            break
        multiplicity *= prod(incoming.values())
        remaining.difference_update(incoming)
        completion += 1
    return None if remaining else (completion, multiplicity)


def maximize_tree_multiplicity(order, initial_size, deadline):
    """Return the tree maximum and a realizing tree, or None if infeasible."""
    if not 1 <= initial_size <= order or deadline < 0:
        raise ValueError("expected 1 <= initial_size <= order and deadline >= 0")
    white = order - initial_size
    if white == 0:
        path = tuple(tuple(u for u in (v - 1, v + 1) if 0 <= u < order)
                     for v in range(order))
        return TreeExtremum(1, path, tuple(range(order)), 0)
    if white > initial_size * deadline:
        return None
    deadline = min(deadline, white)
    best = 0
    for blue in range(min(white - 1, initial_size - 1) + 1):
        leaves = initial_size - blue
        for forest in rooted_forests(white, blue, white_roots=True):
            core = unpack_core(forest, white, blue)
            for size in range(1, min(white, leaves) + 1):
                allocation = balanced_sizes(leaves, size)
                first_factor = prod(allocation)
                for first in combinations(range(white), size):
                    result = completion_after_first(core, white, first, deadline)
                    if result is None:
                        continue
                    completion, later = result
                    if first_factor * later > best:
                        best = first_factor * later
                        winner = core, first, allocation, completion

    if not best:
        return None
    adjacency, first, allocation, completion = winner
    for target, count in zip(first, allocation):
        for _ in range(count):
            leaf = len(adjacency)
            adjacency.append({target})
            adjacency[target].add(leaf)
    seeds = tuple(range(white, order))
    connect_through_seeds(adjacency, seeds)
    return TreeExtremum(best, tuple(tuple(sorted(row)) for row in adjacency),
                        seeds, completion)
