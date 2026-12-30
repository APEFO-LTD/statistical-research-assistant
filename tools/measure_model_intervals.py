"""How often do the intervals of the models with categories hold the true
value? (docs D55C)

Two-way ANOVA: partial η² of each effect with both kinds of sums of squares,
and the difference of two estimated means, with equal and unequal combinations
and, where the method does not promise it, with unequal spreads. Logistic
regression: odds ratios of categories and adjusted percentages, from few events
to many. Samples are drawn from populations whose effects are known; the
program's own functions give the intervals.

    python tools/measure_model_intervals.py             # writes the result, about a minute
    python tools/measure_model_intervals.py --quick     # a tenth of the samples, writes nothing

The seeds are fixed. ``docs/measurements/d55/README.md`` explains the result.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TARGET = ROOT / "docs" / "measurements" / "d55" / "model_intervals.json"
SAMPLES, Z = 1200, 1.959963984540054

# Rows: three categories of one variable; columns: two of the other.
MEANS = {"no difference": [[0, 0], [0, 0], [0, 0]],
         "both variables": [[0, 0.4], [0.3, 0.7], [0.6, 1.0]],
         "interaction": [[0, 0], [0.2, 0.2], [0, 1.0]]}
SIZES = {"equal": [[20, 20], [20, 20], [20, 20]], "unequal": [[35, 18], [20, 31], [25, 8]]}
SPREADS = {"equal": 1.0, "twice as large in the smallest": 2.0}


def _two_way(place: tuple, samples: int) -> list[dict]:
    import factorial_anova as fa
    import model_design as md
    from effect_intervals import eta_squared
    from scipy import stats

    means, sizes, spreads = place
    mu, n = np.array(MEANS[means], dtype=float), np.array(SIZES[sizes])
    a, b = (index.ravel() for index in np.indices(n.shape))
    a, b = np.repeat(a, n.ravel()), np.repeat(b, n.ravel())
    rng = np.random.default_rng([55, *(list(x).index(y) for x, y in zip((MEANS, SIZES, SPREADS), place))])
    df = pd.DataFrame({"a": a, "b": b})
    design = md.build(df, pd.Series(np.arange(len(df)), name="y"), (), ("a", "b"),
                      references={"a": "0", "b": "0"}, product=("a", "b"))
    true, rows = mu[a, b], []
    spread = np.where(n[a, b] == n.min(), SPREADS[spreads], 1.0)
    degrees, kinds = (2, 1, 2), fa.TYPES
    held, given = {}, {}
    average = np.full(3, 1 / 3)
    gap_true = float(average @ (mu[:, 0] - mu[:, 1]))
    weights = float((average ** 2) @ (1 / n[:, 0] + 1 / n[:, 1]))
    for _ in range(samples):
        y = true + spread * rng.normal(size=len(true))
        for kind in kinds:
            found, error, rest = fa.sums_of_squares(design, y, "a", "b", kind)
            for name, square, df1 in zip(("first", "second", "interaction"), found, degrees):
                limits = eta_squared(square / df1 / (error / rest), df1, rest, len(y))
                key = (f"partial η², Type {kind}", name)
                given[key] = given.get(key, 0) + (limits is not None)
                if limits is not None:
                    size = held.setdefault(("true", *key), _true(fa, design, true, kind, name))
                    held[key] = held.get(key, 0) + (limits[0] <= size <= limits[1])
        cell = np.array([[y[(a == i) & (b == j)].mean() for j in range(2)] for i in range(3)])
        gap, half = float(average @ (cell[:, 0] - cell[:, 1])), \
            stats.t.ppf(0.975, rest) * math.sqrt(error / rest * weights)
        key = ("difference of two estimated means", "second")
        given[key] = given.get(key, 0) + 1
        held[key] = held.get(key, 0) + (abs(gap - gap_true) <= half)
    for (what, name), count in given.items():
        rows.append({"what": what, "effect": name, "scenario": list(place), "samples": samples,
                     "without interval": samples - count, "held": round(held[what, name] / count, 3),
                     "true": round(held.get(("true", what, name), gap_true), 3)})
    return rows


def _true(fa, design, means, kind: str, name: str) -> float:
    """The partial η² of the population: the sum of squares of its means."""
    found = fa.sums_of_squares(design, means, "a", "b", kind)[0]
    square = dict(zip(("first", "second", "interaction"), found))[name]
    return square / (square + len(means))


LOGISTIC = [(n, base, ratios) for n in (120, 240, 600) for base in (0.5, 0.2)
            for ratios in ((1.0, 1.0), (2.0, 4.0))]


def _logistic(place: tuple, samples: int) -> list[dict]:
    """The category's odds ratios and adjusted percentages; one quantitative
    predictor beside a variable with categories of 50, 30 and 20 % of the people."""
    import logistic_model as lm

    n, base, ratios = place
    rng = np.random.default_rng([55, LOGISTIC.index(place)])
    group = np.repeat([0, 1, 2], [n // 2, round(0.3 * n), n - n // 2 - round(0.3 * n)])
    x = rng.normal(size=n)
    matrix = np.column_stack([np.ones(n), x, group == 1, group == 2]).astype(float)
    b = np.array([math.log(base / (1 - base)), 0.5, *map(math.log, ratios)])
    chance = 1 / (1 + np.exp(-matrix @ b))
    lines = {("odds ratio of a category", 1): np.array([0, 0, 1, 0.0]),
             ("odds ratio of a category", 2): np.array([0, 0, 0, 1.0]),
             **{("adjusted percentage", k): np.array([1, x.mean(), k == 1, k == 2], dtype=float)
                for k in range(3)}}
    held, used, refused, split = dict.fromkeys(lines, 0), 0, 0, 0
    for _ in range(samples):
        y = rng.random(n) < chance
        if min(y.sum(), n - y.sum()) < 15:          # as the program: ten, and five for each column
            refused += 1
            continue
        if lm.separated(matrix, y)[0]:
            split += 1
            continue
        found, covariance, *_ = lm.fit(matrix, y)
        used += 1
        for key, line in lines.items():
            half = Z * math.sqrt(line @ covariance @ line)
            held[key] += abs(line @ (found - b)) <= half
    return [{"what": what, "effect": str(k), "scenario": [n, base, list(ratios)], "samples": samples,
             "refused": refused, "separated": split, "held": round(count / used, 3) if used else None}
            for (what, k), count in held.items()]


def measure(job: tuple) -> list[dict]:
    kind, place, samples = job
    return (_two_way if kind == "two-way" else _logistic)(place, samples)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quick", action="store_true", help="a tenth of the samples; no file")
    quick = parser.parse_args(argv).quick
    samples = SAMPLES // 10 if quick else SAMPLES
    jobs = [("two-way", (means, sizes, spreads), samples) for means in MEANS for sizes in SIZES
            for spreads in SPREADS if sizes == "unequal" or spreads == "equal"]
    jobs += [("logistic", place, samples) for place in LOGISTIC]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        rows = [row for found in pool.map(measure, jobs) for row in found]
    for what in dict.fromkeys(row["what"] for row in rows):
        for spread in (False, True):
            values = [row["held"] for row in rows if row["what"] == what and row["held"] is not None and
                      ("twice as large in the smallest" in row["scenario"]) == spread]
            if values:
                print(f"{what:36} {'unequal spreads' if spread else 'as assumed':16} least {min(values):.3f}  "
                      f"mean {np.mean(values):.3f}  most {max(values):.3f}  ({len(values)} scenarios)")
    if not quick:
        TARGET.write_text(json.dumps({"samples": SAMPLES, "seed": 55, "scenarios": rows},
                                     ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("written", TARGET.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
