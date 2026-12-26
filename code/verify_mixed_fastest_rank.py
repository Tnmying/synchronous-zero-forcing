"""Independent forward optimum and graph replays for the fastest mixed ceiling."""

from fractions import Fraction
from functools import cache
import json

from chain_multiplicity_extrema import balanced_sizes
from mixed_ceiling import unrestricted_ceiling_time, width_interval
from mixed_fastest_rank import fastest_profile
from verify_minimum_rank_realization import check


def direct_rank(d, w, r, height):
    @cache
    def search(low, high, prev, steps):
        if not low + high:
            return 0
        if not steps:
            return float("inf")
        pool = 1 + (d-1)*low + d*high
        best = float("inf")
        for a in range(min(low, pool // d) + 1):
            for b in range(min(high, (pool - d*a) // (d+1)) + 1):
                if a + b:
                    cost = max(0, d*a + (d+1)*b - prev)
                    best = min(best, cost + search(low-a, high-b, a+b, steps-1))
        return best
    return search(w-r, r, 1 + (d-1)*w + r, height)


def verify():
    grids = replays = sharp = cap_checks = 0
    examples = []
    for d in range(2, 7):
        for w in range(2, 21):
            for r in range(1, w):
                k = 1 + (d-1)*w + r
                t = unrestricted_ceiling_time(d, w, r)
                optimum = direct_rank(d, w, r, t)
                if optimum:
                    assert fastest_profile(d, w, r, optimum-1) is None
                rows = fastest_profile(d, w, r, optimum)
                assert len(rows) == t and sum(b for b, _ in rows) == w
                assert sum(a - d*b for b, a in rows) == r
                assert all(d*b <= a <= (d+1)*b for b, a in rows)
                assert check(k, [balanced_sizes(a,b) for b,a in rows])[1] == optimum
                grids += 1
    for d in range(2, 8):
        for m in range(1, 5):
            s = (d+1)**m
            for p in range(1, d):
                r = (s-1)//d
                w, k = r + (d+1)*s - p, d*d*s - (d-1)*p
                t = unrestricted_ceiling_time(d, w, r)
                assert t == m+2
                schedule = [(d*s-p, d*(d*s-p)), (s, d*s)]
                schedule += [((d+1)**i, (d+1)**(i+1)) for i in reversed(range(m))]
                if k+w <= 4000:
                    assert check(k, [balanced_sizes(a,b) for b,a in schedule])[1] == p
                    replays += 1
                # Wide cases test the explicit family witness. For smaller budgets
                # independently exhaust every lower-budget wait pattern.
                if p <= 3:
                    assert fastest_profile(d, w, r, p-1) is None
                    assert fastest_profile(d, w, r, p) is not None
                    sharp += 1
                if m == 2 and d in (3,4) and p == d-1:
                    examples.append(dict(d=d,k=k,w=w,r=r,t=t,rank=p))
    for d in range(2,7):
        for w in range(2,160):
            for r in range(1,w):
                k = 1+(d-1)*w+r
                t = unrestricted_ceiling_time(d,w,r)
                bounds = width_interval(d,1,k,t)
                if bounds is None or w <= bounds[1]:
                    continue
                j = max(i for i in range(t+1) if (d+1)**i*d**(t-i) <= k)
                tail = t-j
                assert tail > 0
                real_upper = sum(min((d+1)**i, Fraction(k,d**(t-i))) for i in range(t))
                slots = 0
                for _ in range(t):
                    slots = 1+d*slots+min(slots,r)
                assert 0 <= slots-w <= d**(tail-1)*(real_upper-w)
                cap_checks += 1
    return dict(independent_minimum_rank_and_graph_grid=grids, family_graph_replays=replays,
                family_threshold_searches=sharp, fringe_bound_checks=cap_checks,examples=examples)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
