"""The essential methods (docs D55A) and base R on random small tables.

    python tools/compare_essentials_with_r.py [--tables 40] [--seed 1] [--small]
    python tools/compare_essentials_with_r.py --answers 200 | --effects 120

Ties, zeros, gaps, unequal groups and few people: each table is analysed with
every method of D55A and random options, and the R code that the program writes
into the export bundle calculates the same table again, with base R alone.
Every number that the bundle lists for a script is compared (1e-8 relative).
``--small`` takes 3 to 15 people, where most refusals are. An error that is no
reason in words counts as a failure.

Two things of D55A are not in the R code of the bundle. ``--answers``: random
questions with several answers, tested by the R package MRCV
(``tests/reference/d55_random_answers.R``). ``--effects``: the intervals of g,
d_z, both rank-biserial r, η² and V on random data
(``tests/reference/d55_random_effects.R``). Needs Rscript with jsonlite; the
results of the last runs are in docs/STATISTICAL_EXPANSION.md.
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

from chi_square import analyze_chi_square  # noqa: E402
import data_export as de  # noqa: E402
import export_bundle as eb  # noqa: E402
from group_comparison import compare_independent_groups  # noqa: E402
from omnibus_analysis import analyze_omnibus  # noqa: E402
from paired_analysis import analyze_paired  # noqa: E402
import response_sets as rs  # noqa: E402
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


def in_r(script: str, name: str, cases: list, folder: Path) -> int:
    (folder / name).write_text(json.dumps(cases), encoding="utf-8")
    return subprocess.run(["Rscript", str(ROOT / "tests" / "reference" / script)], cwd=folder,
                          check=False).returncode


def answers(count: int, seed: int, folder: Path) -> int:
    """Random questions with several answers in uneven groups, for MRCV."""
    rng, cases = np.random.default_rng(seed), []
    while len(cases) < count:
        n, groups, k = int(rng.integers(20, 260)), int(rng.integers(2, 6)), int(rng.integers(2, 8))
        group = rng.choice(groups, n, p=rng.dirichlet(np.ones(groups) * 2.5))
        likely = np.clip(rng.uniform(0.08, 0.8, k) + rng.normal(0, 0.08, (groups, k)), 0.02, 0.97)
        chosen = (rng.random((n, k)) < likely[group]).astype(int)
        chosen[:, -1] |= chosen[:, 0] & (rng.random(n) < 0.5)       # answers that go together
        chosen[chosen.sum(axis=1) == 0, 0] = 1
        if len(set(group)) < 2 or not chosen.std(axis=0).all():
            continue
        columns = [f"q_{at + 1}" for at in range(k)]
        frame = pd.DataFrame(chosen, columns=columns).assign(group=[f"g{one}" for one in group])
        definition = rs.ResponseSet("q", "A question", columns=tuple(columns), answers=tuple(
            rs.Answer(str(at), name, name) for at, name in enumerate(columns, start=1)))
        result = rs.analyze(frame, definition, group="group", compare="asymptotic", adjust="bonferroni")
        whole = result.quantity("whole_corrected")
        cases.append({"group": group.tolist(), "chosen": chosen.tolist(), "sum": result.quantity("whole").value,
                      "corrected": whole.value, "df": result.quantity("whole_df").value, "p": whole.p,
                      "each": [result.quantity(f"compare:{at + 1}").p for at in range(k)]})
    return in_r("d55_random_answers.R", "answers.json", cases, folder)


def effects(count: int, seed: int, folder: Path) -> int:
    """Random groups, pairs and tables for the intervals of effect sizes."""
    rng, cases, refused = np.random.default_rng(seed), [], Counter()

    def values(n: int, shift: float, kind: int):
        return (np.round(rng.normal(shift, 1, n), 3), np.clip(np.round(rng.normal(3 + shift, 1.1, n)), 1, 5),
                np.round(rng.exponential(1, n) + shift, 2), np.round(rng.normal(100 + 15 * shift, 15, n)))[kind]

    def add(kind: str, call, a, b) -> None:
        try:
            found = call()
        except ValueError as error:
            refused[f"{kind}: {re.sub(r'[0-9]+', '#', str(error))[:70]}"] += 1
            return
        size = found.cramers_v if kind == "chi2" else found.effect_size
        cases.append({"kind": kind, "effect": size, "low": found.effect_low, "high": found.effect_high,
                      "a": a.tolist(), "b": b.tolist()})

    for _ in range(count):
        shift, kind = float(rng.choice([0, 0, 0.3, 0.8, 2, 4])), int(rng.integers(4))
        a, b = (values(int(rng.integers(2, 90)), by, kind) for by in (0.0, shift))
        two = pd.DataFrame({"group": ["a"] * len(a) + ["b"] * len(b), "value": np.r_[a, b]})
        for method, scale in (("welch", "scale"), ("mannwhitney", "ordinal")):
            add(method, lambda: compare_independent_groups(two, "group", "value", method, scale, True, True), a, b)
        before = values(int(rng.integers(3, 80)), 0.0, kind)
        after = np.round(before + rng.normal(shift / 2, rng.uniform(0.3, 2), len(before)), int(rng.integers(3)))
        pairs = pd.DataFrame({"before": before, "after": after})
        for method, scale in (("paired_t", "scale"), ("wilcoxon", "ordinal")):
            add(method, lambda: analyze_paired(pairs, "before", "after", method, scale, True, True), before, after)
        sizes = rng.integers(4, 40, int(rng.integers(3, 7)))
        y = np.concatenate([np.round(rng.normal(shift / 2 * rng.normal(), 1, size), 3) for size in sizes])
        group = np.repeat([f"g{at}" for at in range(len(sizes))], sizes)
        add("anova", lambda: analyze_omnibus(pd.DataFrame({"group": group, "value": y}), "group", "value", "anova",
                                             "scale", True, True), y, group)
        n, rows, columns = int(rng.integers(10, 400)), int(rng.integers(2, 6)), int(rng.integers(2, 6))
        u = rng.integers(rows, size=n)
        v = np.where(rng.random(n) < rng.uniform(0, 0.9), u % columns, rng.integers(columns, size=n))
        u, v = np.char.add("u", u.astype(str)), np.char.add("v", v.astype(str))
        add("chi2", lambda: analyze_chi_square(pd.DataFrame({"u": u, "v": v}), "u", "v", True), u, v)
    print(f"{len(cases)} effect sizes, {sum(one['low'] is None for one in cases)} of them without an interval; refused:",
          dict(refused))
    return in_r("d55_random_effects.R", "effects.json", cases, folder)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tables", type=int, default=40)
    parser.add_argument("--seed", type=int, default=1, help="of the first table")
    parser.add_argument("--small", action="store_true", help="3 to 15 people")
    parser.add_argument("--answers", type=int, default=0, metavar="N",
                        help="instead: N random questions with several answers, with the package MRCV")
    parser.add_argument("--effects", type=int, default=0, metavar="N",
                        help="instead: the intervals of effect sizes, N times on random data")
    options = parser.parse_args(argv)
    warnings.simplefilter("ignore")
    if options.answers or options.effects:
        with TemporaryDirectory() as folder:
            return (answers(options.answers, options.seed, Path(folder)) if options.answers else
                    effects(options.effects, options.seed, Path(folder)))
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
