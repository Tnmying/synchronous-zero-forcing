"""Replay the synchronous zero forcing examples and archived computations."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def run(relative):
    args = [sys.executable, "-B", "-E", "-s", "-S", str(ROOT / relative)]
    return subprocess.run(args, cwd=ROOT, check=True, stdout=subprocess.PIPE,
                          text=True).stdout


def examples():
    sys.path.insert(0, str(ROOT / "code"))
    from minimum_rank_realization import realize_minimum_rank
    from verify_cycle_rank_profiles import connected, minimum_rank, observe

    for k, profile, expected in [
        (2, ((1,), (1,)), 0),
        (2, ((1,), (2,)), 1),
        (3, ((1,), (2,)), 1),
        (2, ((1,), (1, 1), (1,), (1, 1)), 1),
        (1, ((2,),), None),
    ]:
        rank = minimum_rank(k, profile)
        if rank != expected:
            raise AssertionError((k, profile, rank, expected))
        if rank is not None:
            graph = realize_minimum_rank(k, profile)
            masks = tuple(sum(1 << v for v in row) for row in graph)
            replay = observe(masks, (1 << k) - 1)
            edges = sum(map(len, graph)) // 2
            if not connected(masks) or replay != profile or edges - len(graph) + 1 != rank:
                raise AssertionError((k, profile, graph))
        label = "infeasible" if rank is None else f"minimum cycle rank {rank}"
        print(f"k={k}, profile={profile} -> {label}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true",
                        help="run only the worked examples and basic graph tests")
    args = parser.parse_args()
    if not __debug__:
        parser.error("run without -O or -OO to keep all assertions active")
    examples()
    run("basics/test_zero_forcing.py")
    print("Basic tests passed (33,867 graph/seed pairs).", flush=True)
    if args.quick:
        return
    print("Running the five archived verification suites...", flush=True)
    report = json.loads(run("code/verify_profile_paper.py"))
    saved = ROOT / "results" / "profile_paper_audit_2026-11-22.json"
    if report != json.loads(saved.read_text(encoding="utf-8-sig")):
        raise AssertionError(f"Output differs from {saved.name}")
    for name in report["suites"]:
        print(f"  {name}: matched")
    leaks = json.loads(run("code/verify_layer_preserving_leaks.py"))
    if leaks != {"successful_nontrivial_graph_seed_pairs_through_five": 13896,
                 "leak_sets_replayed": 438488, "mixed_witness_leak_sets": 64}:
        raise AssertionError(leaks)
    print("Layer preservation passed (438,488 leak sets plus 64 on one witness).")
    print("All checks passed.")


if __name__ == "__main__":
    main()
