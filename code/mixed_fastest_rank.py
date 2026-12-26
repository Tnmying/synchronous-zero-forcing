"""Fixed-budget decision for the fastest mixed ceiling, using compact layer counts."""

from itertools import combinations_with_replacement

from mixed_ceiling import mixed_tree_levels, unrestricted_ceiling_time
from mixed_shallow_subtrees import shallow_subtree_schedule


def idle_patterns(height, units):
    """Generate each nonnegative bridge of total rise 'units' by its jumps."""
    if units == 0:
        yield (0,) * (height + 1)
        return
    for ups in combinations_with_replacement(range(1, height), units):
        up_times = set(ups)
        candidates = [j for j in range(2, height + 1) if j not in up_times]
        for downs in combinations_with_replacement(candidates, units):
            if any(a >= b for a, b in zip(ups, downs)):
                continue
            jumps = [0] * (height + 1)
            for a, b in zip(ups, downs):
                jumps[a] += 1
                jumps[b] -= 1
            for i in range(1, height + 1):
                jumps[i] += jumps[i-1]
            yield tuple(jumps)


def levels_for_idle(d, leaves, white, idle):
    h = len(idle) - 1
    shift = [a - b for a, b in zip(idle, idle[1:])]
    # For the fixed leaf count, which individual widths can reach it?
    bounds = [(leaves, leaves)] * (h + 1)
    for i in reversed(range(h)):
        low, high = bounds[i+1]
        offset = shift[i]
        bounds[i] = max(1, (low - offset + d) // (d + 1)), (high - offset) // d
        if bounds[i][0] > bounds[i][1]:
            return None
    if not bounds[0][0] <= 1 <= bounds[0][1]:
        return None

    def children(i, width):
        low, high = bounds[i+1]
        return max(low, d*width + shift[i]), min(high, (d+1)*width + shift[i])

    def sum_bounds(i, width):
        small = large = width
        low_sum = high_sum = 0
        for j in range(i, h):
            low_sum += small
            high_sum += large
            small = children(j, small)[0]
            large = children(j, large)[1]
        return low_sum, high_sum

    peak = max(idle)
    stack = [(0, 1, white, (1,))]
    while stack:
        i, width, left, prefix = stack.pop()
        minimum, maximum = sum_bounds(i, width)
        if not minimum <= left <= maximum:
            continue
        left -= width
        low, high = children(i, width)
        if i == h - 1:
            return prefix + (leaves,)
        if width + idle[i] >= peak + d:
            # Every subsequent width is >= d, so sums form an integer interval.
            while low < high:
                mid = (low + high + 1) // 2
                if sum_bounds(i + 1, mid)[0] <= left:
                    low = mid
                else:
                    high = mid - 1
            high = low
        for child in range(high, low - 1, -1):
            stack.append((i + 1, child, left, prefix + (child,)))
    return None


def fastest_profile(d, white, high_count, budget):
    """Return (targets,sources) per round at fastest time, or None for this budget."""
    if budget < 0:
        raise ValueError("expected nonnegative budget")
    height = unrestricted_ceiling_time(d, white, high_count)
    leaves = 1 + (d-1)*white + high_count
    tree = mixed_tree_levels(d, leaves, white, height)
    if tree is not None:
        return tuple(reversed(tuple(zip(tree, tree[1:]))))
    grouped = shallow_subtree_schedule(d, white, high_count)
    previous_width = leaves
    grouped_rank = 0
    for width, sources in grouped.rounds:
        grouped_rank += max(0, sources - previous_width)
        previous_width = width
    for units in range(1, min(budget, grouped_rank - 1) + 1):
        for idle in idle_patterns(height, units):
            levels = levels_for_idle(d, leaves, white, idle)
            if levels is not None:
                return tuple((levels[i], levels[i+1] + idle[i+1] - idle[i])
                             for i in reversed(range(height)))
    return grouped.rounds if grouped_rank <= budget else None
