"""The two models with categories (docs D55C) and R on random uneven data.

    python tools/compare_models_with_r.py [--sets 60] [--seed 551230]

The stored cases of ``tests/reference/d55c_reference.json`` are few. Here the
engine calculates random data sets for each model: 2 to 5 categories of uneven
size, missing values, each kind of product with and without centring, both ways
to average, each correction. ``tests/reference/d55c_random.R`` calculates the same data with glm,
car and emmeans, compares every number and fails if one differs. Needs R with
jsonlite, car and emmeans, so no check runs it by itself; the result of the
last run is in docs/STATISTICAL_EXPANSION.md. Data that the engine refuses are
counted and drawn again.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import warnings

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import factorial_anova  # noqa: E402
import logistic_model  # noqa: E402

PRODUCTS = (None, ("x", "z"), ("f", "x"), ("f", "g"))
ADJUST = ("holm", "bh", "bonferroni", "none")
AVERAGED = ("equal", "proportional")


def categories(rng, n: int, codes: str) -> np.ndarray:
    return rng.choice(list(codes), size=n, p=rng.dirichlet(np.ones(len(codes)) * 3))


def shifts(rng, codes: str, spread: float) -> dict[str, float]:
    return dict(zip(codes, rng.normal(0, spread, len(codes))))


def written(result) -> list:
    return [[q.key, q.value, q.ci_low, q.ci_high, q.p] for q in result.quantities]


def logistic(rng, turn: int) -> tuple[pd.DataFrame, dict, object]:
    n, f, g = int(rng.integers(90, 420)), "abcd"[:rng.integers(2, 5)], "pqr"[:rng.integers(2, 4)]
    df = pd.DataFrame({"x": np.round(rng.normal(50, 12, n), 1), "z": np.round(rng.exponential(3, n), 2),
                       "f": categories(rng, n, f), "g": categories(rng, n, g)})
    line = (-0.3 + rng.normal(0, 0.03) * (df.x - 50) + rng.normal(0, 0.2) * (df.z - 3)
            + df.f.map(shifts(rng, f, 0.6)) + df.g.map(shifts(rng, g, 0.6)))
    df["y"] = np.where(rng.random(n) < 1 / (1 + np.exp(-line)), "yes", "no")
    df.loc[rng.random(n) < 0.04, "z"] = np.nan
    df.loc[rng.random(n) < 0.03, "f"] = None
    case = {"kind": "logistic", "product": list(PRODUCTS[turn % 4] or ()), "weights": AVERAGED[turn // 4 % 2],
            "centre": turn // 5 % 2 == 1,
            "adjust": ADJUST[turn // 8 % 4], "refs": {"f": str(rng.choice(list(f))), "g": str(rng.choice(list(g)))}}
    return df, case, lambda: logistic_model.analyze(
        df, "y", "yes", predictors=["x", "z"], factors=["f", "g"], references=case["refs"],
        product=PRODUCTS[turn % 4], compare="f", weights=case["weights"], adjust=case["adjust"],
        centre=case["centre"], confirmed=True)


def factorial(rng, turn: int) -> tuple[pd.DataFrame, dict, object]:
    n, a, b = int(rng.integers(40, 260)), "abcde"[:rng.integers(2, 6)], "pqrs"[:rng.integers(2, 5)]
    df = pd.DataFrame({"a": categories(rng, n, a), "b": categories(rng, n, b)})
    df["y"] = np.round(rng.normal(20, 4, n) + df.a.map(shifts(rng, a, 2)) + df.b.map(shifts(rng, b, 2)), 2)
    df.loc[rng.random(n) < 0.03, "y"] = np.nan
    compare = ("marginal", "simple")[turn // 2 % 2]
    case = {"kind": "factorial", "squares": ("II", "III")[turn % 2], "compare": compare,
            "focus": "ab"[turn // 4 % 2], "weights": AVERAGED[turn // 8 % 2], "adjust": ADJUST[turn % 3]}
    return df, case, lambda: factorial_anova.analyze(
        df, "y", "a", "b", squares=case["squares"], compare=compare, focus=case["focus"],
        weights=case["weights"] if compare == "marginal" else "", adjust=case["adjust"], confirmed=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sets", type=int, default=60, help="data sets for each model")
    parser.add_argument("--seed", type=int, default=551230)
    options = parser.parse_args(argv)
    warnings.simplefilter("ignore")
    rng, cases, refused = np.random.default_rng(options.seed), [], Counter()
    with tempfile.TemporaryDirectory() as folder:
        for draw in (logistic, factorial):
            done = turn = 0
            while done < options.sets:
                df, case, calculate = draw(rng, turn)
                turn += 1
                try:
                    result = calculate()
                except ValueError as error:
                    refused[str(error).split(":")[0].split(",")[0]] += 1
                    continue
                name = f"{case['kind']}{done:03d}"
                df.to_csv(Path(folder) / f"{name}.csv", index=False)
                cases.append({**case, "name": name, "q": written(result)})
                done += 1
        (Path(folder) / "cases.json").write_text(json.dumps(cases), encoding="utf-8")
        print("refused and drawn again:", dict(refused))
        return subprocess.run(["Rscript", str(ROOT / "tests" / "reference" / "d55c_random.R")], cwd=folder,
                              env={**os.environ, "LC_ALL": "C.UTF-8"}, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())
