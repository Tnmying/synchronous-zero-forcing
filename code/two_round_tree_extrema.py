"""Exact synchronous chain multiplicity extrema by round two."""

from chain_multiplicity_extrema import Extremum, balanced_sizes, connect_through_seeds


def balanced_product(sources, targets):
    small, extra = divmod(sources, targets)
    return small ** (targets - extra) * (small + 1) ** extra


def maximize_two_round_tree(order, initial_size):
    """Return the optimum and its arities, or None when a tree cannot finish."""
    return maximize_two_round(order, initial_size, tree=True)


def maximize_two_round_graph(order, initial_size):
    """Return the optimum on connected graphs and its arities."""
    return maximize_two_round(order, initial_size, tree=False)


def maximize_two_round(order, initial_size, *, tree):
    if not 1 <= initial_size <= order:
        raise ValueError("expected 1 <= initial_size <= order")
    white = order - initial_size
    if not white:
        return Extremum(1, ())
    if white > 2 * initial_size:
        return None

    best = balanced_product(initial_size, white) if white <= initial_size else 0
    winner = (white, 0)
    high = min(initial_size, white - 1) if tree else initial_size
    for first in range(1, min(initial_size, white - 1) + 1):
        second = white - first
        low = max(first, second)
        if low > high:
            continue

        # In this range all arities share a total budget of initial_size + first.
        # Project the left end of the globally balanced range to [low, high].
        quotient, extra = divmod(initial_size + first, white)
        balanced_low = second * quotient + max(0, extra - first)
        second_sources = min(high, max(low, balanced_low))
        connectors = second_sources - first
        value = (balanced_product(initial_size - connectors, first)
                 * balanced_product(second_sources, second))
        if value > best:
            best = value
            winner = first, second_sources

    first, second_sources = winner
    if not second_sources:
        rounds = (balanced_sizes(initial_size, first),)
    else:
        connectors = max(0, second_sources - first)
        rounds = (balanced_sizes(initial_size - connectors, first),
                  balanced_sizes(second_sources, white - first))
    return Extremum(best, rounds)


def realize_two_round_tree(initial_size, rounds):
    """Turn feasible one- or two-round source arities into a tree and seeds."""
    if initial_size < 1 or len(rounds) > 2 or any(
        not arities or min(arities) < 1 for arities in rounds
    ):
        raise ValueError("expected a positive seed count and up to two nonempty rounds")
    first = rounds[0] if rounds else ()
    second = rounds[1] if len(rounds) == 2 else ()
    white = len(first) + len(second)
    overlap = max(0, sum(second) - len(first))
    if sum(first) + overlap > initial_size or (second and (
        sum(second) > white - 1 or max(second) > len(first)
    )):
        raise ValueError("infeasible arities for a tree")

    adjacency = [set() for _ in range(initial_size + white)]
    next_blue = white
    next_first = 0

    def join(u, v):
        adjacency[u].add(v)
        adjacency[v].add(u)

    for j, arity in enumerate(second):
        target = len(first) + j
        if 0 < j <= overlap:
            join(0, next_blue)
            join(next_blue, target)
            next_blue += 1
            arity -= 1
        for _ in range(arity):
            join(next_first, target)
            next_first += 1
    for target, arity in enumerate(first):
        for _ in range(arity):
            join(next_blue, target)
            next_blue += 1

    seeds = tuple(range(white, len(adjacency)))
    connect_through_seeds(adjacency, seeds)
    return tuple(tuple(sorted(row)) for row in adjacency), seeds


def one_round_threshold(white, strict=False):
    """Least seed count for a one-round optimum on trees with deadline T >= 2."""
    if white < 1:
        raise ValueError("expected at least one white vertex")
    if white == 1:
        return 1
    low = white
    high = 4 * (white - 1) ** 2 + 1
    while low < high:
        middle = (low + high) // 2
        simultaneous = balanced_product(middle, white)
        star = (white - 1) * balanced_product(middle, white - 1)
        if simultaneous > star or (not strict and simultaneous == star):
            high = middle
        else:
            low = middle + 1
    return low
