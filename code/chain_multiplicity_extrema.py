"""Maximize the number of synchronous chain representations for fixed n, k, T."""

from dataclasses import dataclass
from math import prod


@dataclass(frozen=True)
class Extremum:
    multiplicity: int
    rounds: tuple[tuple[int, ...], ...]


def balanced_sizes(sources, targets):
    small, extra = divmod(sources, targets)
    return (small,) * (targets - extra) + (small + 1,) * extra


def maximize_multiplicity(order, initial_size, deadline, *, prefer_early=False):
    """Return the maximum and a profile, optionally preferring earlier targets on ties."""
    if not 1 <= initial_size <= order or deadline < 0:
        raise ValueError("expected 1 <= initial_size <= order and deadline >= 0")
    white = order - initial_size
    if white == 0:
        return Extremum(1, ())
    if white > initial_size * deadline:
        return None

    weights = {
        (sources, targets): prod(balanced_sizes(sources, targets))
        for sources in range(1, initial_size + 1)
        for targets in range(1, min(sources, white) + 1)
    }
    current = {(0, initial_size): (1, 0)}
    history = []
    best = (0, 0)
    limit = min(deadline, white)
    for step in range(1, limit + 1):
        # Fixed place values make round-width vectors comparable across lengths.
        place = (white + 1) ** (limit - step) if prefer_early else 0
        updated = {}
        predecessor = {}
        for (colored, available), (multiplicity, timing) in current.items():
            for targets in range(1, min(white - colored, available) + 1):
                for sources in range(targets, available + 1):
                    state = (colored + targets, available - sources + targets)
                    value = multiplicity * weights[sources, targets], timing + targets * place
                    if value > updated.get(state, (0, 0)):
                        updated[state] = value
                        predecessor[state] = (colored, available), (sources, targets)
        history.append(predecessor)
        current = {}
        for state, value in updated.items():
            if state[0] < white:
                current[state] = value
            elif value > best:
                best, last_step, last_state = value, step, state
        if not current:
            break

    if not best[0]:
        return None
    rounds = []
    for predecessor in reversed(history[:last_step]):
        last_state, (sources, targets) = predecessor[last_state]
        rounds.append(balanced_sizes(sources, targets))
    return Extremum(best[0], tuple(reversed(rounds)))


def assign_sources(initial_size, rounds, *, prefer_recent=False):
    """Assign sources and record waits, optionally using fresh vertices before old FIFO."""
    if initial_size < 1:
        raise ValueError("expected at least one initial vertex")
    layers = [tuple(range(initial_size))]
    arcs = []
    waits = []
    time = [0] * initial_size
    available = list(layers[0])

    for round_number, arities in enumerate(rounds, start=1):
        if not arities or min(arities) < 1 or sum(arities) > len(available):
            raise ValueError(f"infeasible round {round_number}")
        next_targets = []
        used = 0
        for arity in arities:
            target = len(time)
            time.append(round_number)
            next_targets.append(target)
            for source in available[used:used + arity]:
                arcs.append((source, target))
                if time[source] < round_number - 1:
                    waits.append((source, round_number - 1))
            used += arity
        unused = available[used:]
        available = next_targets + sorted(unused) if prefer_recent else unused + next_targets
        layers.append(tuple(next_targets))
    return layers, arcs, waits


def realize_profile(initial_size, rounds):
    """Build a connected graph realizing the listed source counts in each round."""
    layers, arcs, waits = assign_sources(initial_size, rounds)
    adjacency = [set() for _ in range(sum(map(len, layers)))]
    for source, target in arcs:
        adjacency[source].add(target)
        adjacency[target].add(source)
    for source, layer in waits:
        blocker = layers[layer][0]
        adjacency[source].add(blocker)
        adjacency[blocker].add(source)

    connect_through_seeds(adjacency, range(initial_size))
    return tuple(tuple(sorted(neighbors)) for neighbors in adjacency)


def connect_through_seeds(adjacency, seeds):
    """Join components of a mutable graph when each contains an initial vertex."""
    visited = set()
    prior = None
    for seed in seeds:
        if seed in visited:
            continue
        stack = [seed]
        visited.add(seed)
        while stack:
            for v in adjacency[stack.pop()]:
                if v not in visited:
                    stack.append(v)
                    visited.add(v)
        if prior is not None:
            adjacency[prior].add(seed)
            adjacency[seed].add(prior)
        prior = seed
