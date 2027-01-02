"""The planner of samples (docs D55B) and R on random assumptions.

    python tools/compare_plans_with_r.py [--plans 260] [--seed 1]

Random effects, levels, powers, sides and ratios for each design. Of every
answer it is asked that the planned people reach the wanted power, that one
person fewer in a group does not (where the power grows with every person), and
that no fewer are recruited than analysed. ``tests/reference/d55b_random.R``
calculates the power of the planned sample with pwr, power.t.test, an integral
over the χ² distribution, or by looking at every possible sample with R's own
tests, and compares (1e-6). Needs Rscript with jsonlite and pwr; the results of
the last run are in docs/STATISTICAL_EXPANSION.md.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import warnings

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import sample_planning as sp  # noqa: E402

# Designs whose power grows with every person: there the number is the smallest.
SMOOTH = ("one_mean", "two_means", "paired_means", "anova", "correlation")


def draw(rng) -> sp.Assumptions:
    def some(low: float, high: float, digits: int = 2) -> float:
        return round(float(rng.uniform(low, high)), digits)

    design = str(rng.choice(sp.DESIGNS))
    common = {"alpha": float(rng.choice([0.05, 0.01, 0.1])), "power": float(rng.choice([0.7, 0.8, 0.9, 0.95])),
              "dropout": float(rng.choice([0, 10, 25]))}
    if design != "anova":
        common["side"] = str(rng.choice(sp.SIDES))
    if design == "anova":
        return sp.Assumptions(design, way="f", values={"f": some(0.1, 0.6)}, groups=int(rng.integers(3, 8)),
                              **common)
    if design in ("one_mean", "paired_means", "two_means"):
        ratio = {"ratio": float(rng.choice([1, 1, 1.5, 2]))} if design == "two_means" else {}
        return sp.Assumptions(design, way="d", values={"d": some(0.15, 1.6)}, **ratio, **common)
    values = {"correlation": {"r": some(0.1, 0.85)},
              "one_proportion": {"reference": some(10, 90, 0), "share": some(5, 95, 0)},
              "two_proportions": {"share": some(5, 95, 0), "share2": some(5, 95, 0)},
              "paired_proportions": {"gained": some(5, 50, 0), "lost": some(1, 30, 0)}}[design]
    test = {"test": str(rng.choice(["z", "fisher"]))} if design == "two_proportions" else {}
    return sp.Assumptions(design, values=values, **test, **common)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--plans", type=int, default=260)
    parser.add_argument("--seed", type=int, default=1)
    options = parser.parse_args(argv)
    warnings.simplefilter("ignore")
    rng, cases, wrong, refused = np.random.default_rng(options.seed), [], [], Counter()
    for _ in range(options.plans):
        a = draw(rng)
        try:
            plan = sp.plan(a)
        except sp.Problem as problem:
            refused[f"{a.design}: {problem.key}"] += 1
            continue
        n = plan.groups[0]
        if plan.power < a.power - 1e-9:
            wrong.append(("below the wanted power", a))
        if a.design in SMOOTH and n > 5 and sp.power(a, n - 1) >= a.power:
            wrong.append(("one person fewer is enough", a))
        if any(more < few for more, few in zip(plan.recruit, plan.groups)):
            wrong.append(("fewer recruited than analysed", a))
        cases.append({"design": a.design, "values": a.values, "alpha": a.alpha, "side": a.side, "groups": a.groups,
                      "test": a.test, "sizes": list(plan.groups), "power": plan.power})
    print(len(cases), "plans; refused:", dict(refused), "; wrong:", wrong[:5])
    with TemporaryDirectory() as folder:
        (Path(folder) / "plans.json").write_text(json.dumps(cases), encoding="utf-8")
        compared = subprocess.run(["Rscript", str(ROOT / "tests" / "reference" / "d55b_random.R")], cwd=folder,
                                  check=False).returncode
    return 1 if wrong else compared


if __name__ == "__main__":
    sys.exit(main())
