"""Construct an edge-minimal connected realization of a synchronous profile."""

from chain_multiplicity_extrema import assign_sources, connect_through_seeds


def match_requests(options):
    """Maximum matching, adding one left vertex at a time by a BFS augmentation."""
    owner = {}
    assigned = [None] * len(options)
    for start in range(len(options)):
        parent = {}
        queue = [start]
        for request in queue:
            for vertex in options[request]:
                if vertex in parent:
                    continue
                parent[vertex] = request
                if vertex in owner:
                    queue.append(owner[vertex])
                    continue
                while vertex is not None:
                    request = parent[vertex]
                    owner[vertex] = request
                    assigned[request], vertex = vertex, assigned[request]
                break
            else:
                continue
            break
    return assigned


def blocker_components(origins, targets, hub):
    options = [sorted(({origin} | set(row)) - {hub})
               for origin, row in zip(origins, targets)]
    assigned = match_requests(options)
    destination = [hub] * len(origins)
    # Orient the chosen forest edge from its matched vertex. Unmatched requests
    # are completed at the hub after the forest has been determined.
    outgoing = {}
    for request, vertex in enumerate(assigned):
        if vertex is None:
            continue
        origin = origins[request]
        if origin == vertex:
            outgoing[vertex] = (hub, request)
        else:
            destination[request] = vertex
            outgoing[vertex] = (origin, request)

    visited = set()
    for start in outgoing:
        path = set()
        vertex = start
        while vertex in outgoing and vertex not in visited:
            path.add(vertex)
            visited.add(vertex)
            vertex = outgoing[vertex][0]
        if vertex in path:
            # Replace one cycle edge by the same request's edge to the hub.
            destination[outgoing[vertex][1]] = hub
    return destination


def realize_minimum_rank(initial_size, rounds):
    """Return sorted adjacency lists. Target labels follow the input row order."""
    layers, arcs, waits = assign_sources(initial_size, rounds, prefer_recent=True)
    graph = [set() for layer in layers for _ in layer]
    # Reversed arc order gives the final root of each source in one pass.
    component = list(range(len(graph)))
    for u, v in reversed(arcs):
        graph[u].add(v)
        graph[v].add(u)
        component[u] = component[v]

    representatives = {j: {component[v]: v for v in layers[j]}
                       for j in {layer for _, layer in waits}}
    origins = [component[u] for u, _ in waits]
    targets = [representatives[j] for _, j in waits]
    destinations = blocker_components(origins, targets, component[0])
    for (source, layer), target in zip(waits, destinations):
        blocker = representatives[layer][target]
        graph[source].add(blocker)
        graph[blocker].add(source)
    connect_through_seeds(graph, layers[0])
    return tuple(tuple(sorted(neighbors)) for neighbors in graph)
