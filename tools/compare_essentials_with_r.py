"""The essential methods (docs D55A) and base R on random small tables.

    python tools/compare_essentials_with_r.py [--tables 40] [--seed 1] [--small]

Ties, zeros, gaps, unequal groups and few people: each table is analysed with
every method of D55A and random options, and the R code that the program writes
into the export bundle calculates the same table again, with base R alone.
Every number that the bundle lists for a script is compared (1e-8 relative).
``--small`` takes 3 to 15 people, where most refusals are. An error that is no
reason in words counts as a failure. Needs Rscript; the results of the last runs
are in docs/STATISTICAL_EXPANSION.md.
"""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import random
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import warnings
import zipfile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import data_export as de  # noqa: E402
import export_bundle as eb  # noqa: E402
from workspace_methods import (  # noqa: E402
    METHODS, RoleProblems, default_options, required_confirmations, run_method, settled_options,
)
from workspace_state import ResearchSession  # noqa: E402

LEVELS = {"score": "scale", "z": "scale", "w": "scale", "item": "ordinal", "yes": "nominal",
          "later": "nominal", "grp": "nominal", "cat": "nominal"}
SIDES = ("two-sided", "greater", "less")


def table(seed: int, small: bool) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n, share = int(rng.integers(*((3, 16) if small else (6, 90)))), rng.uniform(0.03, 0.97)
    df = pd.DataFrame({
        "score": np.round(rng.normal(10, rng.uniform(0.5, 6), n), int(rng.integers(0, 3))),
        "item": rng.integers(1, 6, n).astype(float), "z": np.round(rng.normal(0, 1, n), 1),
        "yes": np.where(rng.random(n) < share, "yes", "no"),
        "grp": rng.choice(["g1", "g2"], n, p=[0.3, 0.7]),
        "cat": rng.choice(list("abcd")[:int(rng.integers(2, 5))], n)})
    df["later"] = np.where(rng.random(n) < 0.7, df.yes, np.where(rng.random(n) < 0.5, "yes", "no"))
    df["w"] = np.round(df.score * 0.5 + rng.normal(0, 3, n), 1)
    for column in df.columns:
        if rng.random() < 0.6:
            df.loc[rng.random(n) < 0.08, column] = None
    return df


def jobs(df: pd.DataFrame, pick: random.Random):
    one, side = pick.choice, lambda: pick.choice(SIDES)
    codes = sorted(df["cat"].dropna().unique())
    shares = [round(100 / max(1, len(codes)), 3)] * len(codes)
    shares[-1:] = [round(100 - sum(shares[:-1]), 3)] if shares else []
    yield "one_sample", {"variable": "score"}, {
        "method": "t", "reference": str(one([8, 9.5, 10])), "alternative": side()}
    for test in ("wilcoxon", "sign"):
        yield "one_sample", {"variable": one(["score", "item"])}, {
            "method": test, "reference": str(one([3, 10])), "alternative": side()}
    yield "one_proportion", {"variable": "yes"}, {
        "category": "yes", "reference": str(one([5, 30, 50, 90])), "alternative": side()}
    yield "two_proportions", {"outcome": "yes", "group": "grp"}, {
        "category": one(["yes", "no"]), "test": one(["fisher", "z"]), "alternative": side()}
    pair = {"before": "yes", "after": "later"}
    yield "mcnemar", pair, {"category": "yes", "test": one(["exact", "midp"]), "alternative": side()}
    yield "mcnemar", pair, {"category": "no", "test": one(["chi2", "corrected"])}
    yield "goodness_of_fit", {"variable": "cat"}, {"expected": json.dumps(
        {"kind": "share", "values": dict(zip(codes, map(str, shares)))})}
    yield "partial_correlation", {"x": "score", "ys": ["w", "z"], "controls": ["item"]}, {
        "method": "pearson", "adjust": one(["holm", "bh", "bonferroni"])}
    yield "partial_correlation", {"x": "score", "ys": ["w"], "controls": ["item", "z"]}, {
        "method": "spearman"}


def analysed(seed: int, small: bool, refused: Counter, broken: list) -> ResearchSession:
    session = ResearchSession()
    session.set_dataset(table(seed, small), "random.csv")
    for name, level in LEVELS.items():
        session.confirm_level(name, level)
    for key, roles, options in jobs(session.df, random.Random(seed)):
        spec = METHODS[key]
        chosen = settled_options(spec, {**default_options(spec), **options}, roles)
        given = {c.key: True for c in required_confirmations(spec, chosen)}
        try:
            run = run_method(key, session, roles, chosen, given)
        except RoleProblems:
            refused[f"{key}: by the page"] += 1
        except ValueError as error:
            refused[f"{key}: {re.sub(r'[0-9]+', '#', str(error))[:70]}"] += 1
        except Exception as error:              # what the researcher would not understand
            broken.append((seed, key, options, repr(error)))
        else:
            session.add_result(run, method=key, roles=roles, options=chosen, confirms=given)
    return session


def compared(seed: int, session: ResearchSession, folder: Path) -> tuple[int, list]:
    """(numbers compared, those that differ) for one table."""
    bundle, there = folder / f"{seed}.zip", folder / str(seed)
    eb.write_bundle(bundle, df=session.df, codebook=de.build_codebook(session.df, "random"),
                    entries=session.results, app={"version": "random"})
    with zipfile.ZipFile(bundle) as archive:
        archive.extractall(there)
        analyses = json.loads(archive.read("manifest.json"))["analyses"]
    lines = [f'commandArgs <- function(...) "{there.as_posix()}"']
    for number, one in enumerate(analyses):
        lines += [f'cat("### {number}\\n")',
                  f'tryCatch(source("{(there / one["syntax"]["r"]).as_posix()}", local = new.env()), '
                  'error = function(e) cat("ERROR", conditionMessage(e), "\\n"))']
    output = subprocess.run(["Rscript", "-e", "; ".join(lines)], capture_output=True, text=True, check=False).stdout
    parts = dict(re.findall(r"### (\d+)\n(.*?)(?=### \d+\n|\Z)", output, flags=re.S))
    count, differ = 0, []
    for number, one in enumerate(analyses):
        found = dict(re.findall(r"^(\S+) = (\S+)$", parts.get(str(number), ""), flags=re.M))
        for name, wanted in one["syntax"]["check_values"].items():
            count += 1
            got = float(found[name]) if found.get(name) not in (None, "NA") else math.nan
            if not math.isclose(got, wanted, rel_tol=1e-8, abs_tol=1e-10):
                differ.append((seed, one["method"], name, got, wanted))
    return count, differ


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tables", type=int, default=40)
    parser.add_argument("--seed", type=int, default=1, help="of the first table")
    parser.add_argument("--small", action="store_true", help="3 to 15 people")
    options = parser.parse_args(argv)
    warnings.simplefilter("ignore")
    refused, broken = Counter(), []
    sessions = {seed: analysed(seed, options.small, refused, broken)
                for seed in range(options.seed, options.seed + options.tables)}
    with TemporaryDirectory() as folder, ThreadPoolExecutor(4) as pool:
        found = list(pool.map(lambda item: compared(*item, Path(folder)), sessions.items()))
    differ = [one for _, some in found for one in some]
    print(f"{len(sessions)} tables, {sum(count for count, _ in found)} numbers compared, {len(differ)} differ, "
          f"{len(broken)} analyses ended without a reason in words")
    for line in (*differ[:10], *broken[:10], *(f"{times} × {why}" for why, times in refused.most_common(12))):
        print("  ", line)
    return 1 if differ or broken else 0


if __name__ == "__main__":
    sys.exit(main())
