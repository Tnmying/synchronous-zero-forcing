"""One-command reproduction of the two candidate paper theorems' finite checks."""

import json
from pathlib import Path
import subprocess
import sys

from verify_cycle_rank_profiles import minimum_rank, observe


def audit_examples():
    # Two selected chains and their round labels agree after adding edge 2--3.
    # Seeds 0,1; targets 2,3. Only the number of round-two sources changes.
    assert observe((4, 12, 3, 2), 3) == ((1,), (1,))
    assert observe((4, 12, 11, 6), 3) == ((1,), (2,))
    # On the four-vertex path, 2 can force 1 if force 0->1 is delayed.
    # In eager round one each of the two middle vertices has only one source.
    assert observe((2, 5, 10, 4), 9) == ((1, 1),)
    assert minimum_rank(3, ((1,), (2,))) == 1  # suffix constraint alone
    assert minimum_rank(2, ((1,), (1, 1), (1,), (1, 1))) == 1  # total alone
    assert minimum_rank(1, ((2,),)) is None


def main():
    if not __debug__:
        raise RuntimeError("run without -O so all verification assertions are active")
    audit_examples()
    here = Path(__file__).resolve().parent
    results = here.parent / "results"
    suites = ("cycle_rank_profiles", "minimum_rank_realization", "mixed_ceiling",
              "mixed_fastest_rank", "mixed_shallow_subtrees")
    report = {"targeted_assertions": 6, "suites": {}}
    for suite in suites:
        run = subprocess.run([sys.executable, "-E", "-B", str(here / f"verify_{suite}.py")],
                             capture_output=True, text=True)
        if run.returncode:
            raise RuntimeError(f"{suite}: {run.stderr or run.stdout}")
        actual = json.loads(run.stdout)
        if suite == "minimum_rank_realization":
            assert actual["exhaustive_profiles_through_order_12"] == 25876
            assert actual["random_profiles"] == 1000
        else:
            saved = json.loads((results / f"{suite}_2026-11-22.json").read_text(encoding="utf-8-sig"))
            if actual != saved:
                raise AssertionError(f"archived result differs: {suite}")
        report["suites"][suite] = actual
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
