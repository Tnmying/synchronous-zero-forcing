# Synchronous zero forcing

A short Python example for simulating standard zero forcing on a simple undirected graph. This example uses Python 3.10 or later and the standard library.

Start with a set of blue vertices. Every blue vertex with exactly one white neighbor turns that neighbor blue. Apply all changes at the end of the round. If several vertices select the same neighbor, it turns blue once.

```python
from zero_forcing import graph, propagation_time

path = graph(5, [(0, 1), (1, 2), (2, 3), (3, 4)])
print(propagation_time(path, [0]))     # 4
print(propagation_time(path, [0, 4]))  # 2
print(propagation_time(path, [2]))     # None
```

Vertices are numbered from 0 to n - 1. The return value is the number of rounds needed to turn every vertex blue. It is zero if every vertex starts blue. A result of `None` means propagation stopped with white vertices remaining.

From the directory containing the two scripts, run

```sh
python -B zero_forcing.py
python -B test_zero_forcing.py
```

The tests compare the simulation with a separate implementation that visits each potential target. They cover all 33,867 pairs of a labeled simple graph on zero through five vertices and an initial blue set.
