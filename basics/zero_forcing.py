"""Synchronous standard zero forcing on finite simple undirected graphs."""


def graph(n, edges):
    """Make adjacency sets for vertices 0 through n-1. Repeated edges are harmless."""
    if type(n) is not int or n < 0:
        raise ValueError("n must be a nonnegative integer")
    adjacency = [set() for _ in range(n)]
    for u, v in edges:
        if type(u) is not int or type(v) is not int or not (0 <= u < n and 0 <= v < n):
            raise ValueError("edge endpoint outside the vertex set")
        if u == v:
            raise ValueError("no self-loops")
        adjacency[u].add(v)
        adjacency[v].add(u)
    return adjacency


def propagation_time(adjacency, seeds):
    """Return the completion round, or None if no more vertices can turn blue."""
    blue = set(seeds)
    if any(type(v) is not int or not 0 <= v < len(adjacency) for v in blue):
        raise ValueError("initial vertex outside the vertex set")
    step = 0
    while len(blue) < len(adjacency):
        newly_blue = set()
        for source in blue:
            white = adjacency[source] - blue
            if len(white) == 1:
                newly_blue.update(white)
        if not newly_blue:
            return None
        blue.update(newly_blue)
        step += 1
    return step


if __name__ == "__main__":
    path = graph(5, [(0, 1), (1, 2), (2, 3), (3, 4)])
    for initial in ([0], [0, 4], [2]):
        print(initial, propagation_time(path, initial))
