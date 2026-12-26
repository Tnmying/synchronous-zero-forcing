"""Fast ceiling schedule from maximal subtrees whose leaves are all shallow."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ShallowSchedule:
    rounds: tuple[tuple[int, int], ...]  # (target count, total legal sources)
    shallow_leaves: int
    waiting_roots: int


def shallow_subtree_schedule(d, white, high_count):
    if d < 2 or not 0 <= high_count <= white or white < 1:
        raise ValueError("invalid arity or target counts")
    layers = []
    width = 1
    left, high_left = white, high_count
    while left:
        internal = min(width, left)
        high = min(internal, high_left)
        layers.append((width, internal, high))
        width = d * internal + high
        left -= internal
        high_left -= high

    width, internal, high = layers[-1]
    shallow = width - internal
    targets = [0] * len(layers)
    sources = [0] * len(layers)
    targets[0], sources[0] = internal, d * internal + high
    # At each depth the vertices with a deep descendant form a prefix.
    deep_children = internal
    waiting = 0
    for step, (width, _, high) in enumerate(reversed(layers[:-1]), 1):
        if deep_children <= (d + 1) * high:
            deep = (deep_children + d) // (d + 1)
        else:
            deep = (deep_children - high + d - 1) // d
        deep_sources = d * deep + min(high, deep)
        waiting += deep_sources - deep_children
        targets[step] += deep
        sources[step] += deep_sources
        targets[step - 1] += width - deep
        sources[step - 1] += d * width + high - deep_sources
        deep_children = deep
    return ShallowSchedule(tuple(zip(targets, sources)), shallow, waiting)
