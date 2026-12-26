"""Recognize and construct trees attaining the absolute source-product ceiling."""

from tree_chain_multiplicity_extrema import TreeExtremum
from two_round_tree_extrema import balanced_product
from chain_multiplicity_extrema import balanced_sizes, connect_through_seeds
from mixed_ceiling import mixed_tree_levels


def ceiling_levels(order, initial_size, deadline):
    """Return the root-to-leaf level widths of a ceiling tree, if one exists."""
    if not 1 <= initial_size < order or deadline < 0:
        raise ValueError("expected 1 <= initial_size < order and deadline >= 0")
    white = order - initial_size
    deadline = min(deadline, white)
    arity, remainder = divmod(order - 1, white)
    if not remainder:
        if arity == 1:
            return (1,) * order if deadline == white else None
        widths = [1]
        while widths[-1] < initial_size and len(widths) <= deadline:
            widths.append(widths[-1] * arity)
        return tuple(widths) if widths[-1] == initial_size else None

    if arity >= 2:
        return mixed_tree_levels(arity, initial_size, white, deadline)

    first = (1, 1)
    levels = [{first: None}]
    for depth in range(1, deadline + 1):
        current = {}
        for state in levels[-1]:
            used, width = state
            low, high = arity * width, (arity + 1) * width
            if used == white and low <= initial_size <= high:
                widths = [initial_size]
                for previous in reversed(levels):
                    widths.append(state[1])
                    state = previous[state]
                return tuple(reversed(widths))
            if depth < deadline:
                for next_width in range(low, min(high, white - used, initial_size) + 1):
                    candidate = used + next_width, next_width
                    current.setdefault(candidate, state)
        if not current:
            break
        levels.append(current)
    return None


def build_ceiling_tree(order, initial_size, deadline):
    widths = ceiling_levels(order, initial_size, deadline)
    if widths is None:
        return None
    adjacency = [[] for _ in range(order)]
    start = 0
    for width, following in zip(widths, widths[1:]):
        child = start + width
        for parent, arity in zip(range(start, start + width), balanced_sizes(following, width)):
            for _ in range(arity):
                adjacency[parent].append(child)
                adjacency[child].append(parent)
                child += 1
        start += width
    return TreeExtremum(balanced_product(order - 1, order - initial_size),
                        tuple(tuple(row) for row in adjacency),
                        tuple(range(start, order)), len(widths) - 1)


def uniform_ceiling_graph_rounds(initial_size, arity):
    """Return a minimum-round graph profile with every target of given arity."""
    if initial_size < 1 or arity < 2 or (initial_size - 1) % (arity - 1):
        raise ValueError("expected arity >= 2 and positive initial_size congruent to 1")
    rounds = []
    while initial_size > 1:
        groups = initial_size // arity
        rounds.append((arity,) * groups)
        initial_size -= (arity - 1) * groups
    return tuple(rounds)


def signed_radix_weight(value, radix=2):
    """Minimum number of signed nonnegative powers of radix summing to value."""
    if value < 0 or radix < 2:
        raise ValueError("expected a nonnegative value and radix >= 2")
    direct, carry = 0, None
    while value:
        value, digit = divmod(value, radix)
        costs = [None, None]
        for previous_carry, cost in enumerate((direct, carry)):
            if cost is None:
                continue
            amount = digit + previous_carry
            if amount == radix:
                candidates = ((1, cost),)
            elif amount:
                candidates = ((0, cost + amount), (1, cost + radix - amount))
            else:
                candidates = ((0, cost),)
            for next_carry, new_cost in candidates:
                if costs[next_carry] is None or new_cost < costs[next_carry]:
                    costs[next_carry] = new_cost
        direct, carry = costs
    return direct if carry is None else min(direct, carry + 1)


def build_binary_lower_witness(initial_size):
    """Build a subcubic tree on 2k-1 vertices attaining the bit-count lower bound."""
    if initial_size < 1:
        raise ValueError("expected at least one initial vertex")
    adjacency = []
    seeds = []
    highest = initial_size.bit_length() - 1
    for height in range(highest, -1, -1):
        if not initial_size & (1 << height):
            continue
        start = len(adjacency)
        count = (1 << (height + 1)) - 1
        adjacency.extend(set() for _ in range(count))
        for relative in range(1, count):
            child, parent = start + relative, start + (relative - 1) // 2
            adjacency[parent].add(child)
            adjacency[child].add(parent)
        seeds.extend(range(start + (1 << height) - 1, start + count))
        if height != highest:
            adjacency[start].add(len(adjacency))
            adjacency.append({start})
    connect_through_seeds(adjacency, seeds)
    multiplicity = 1 << (initial_size - initial_size.bit_count())
    return TreeExtremum(multiplicity, tuple(tuple(sorted(row)) for row in adjacency),
                        tuple(seeds), highest)
