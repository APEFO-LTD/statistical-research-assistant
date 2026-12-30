"""Runs the scenarios, compares, and writes down what came out.

``validation/reference/values.csv`` holds what R calculated, with the SHA-256
of the data that R saw (``data.csv``), so that a run without R compares with
the same values, and notices when the invented data are not the same any more.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import csv
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from validation_lab import analyses, program
from validation_lab.program import ROOT

LAB = ROOT / "validation"
REFERENCE = LAB / "reference"
VALUES, DATA, VERSIONS = REFERENCE / "values.csv", REFERENCE / "data.csv", REFERENCE / "versions.txt"
MANIFEST, REPORT = LAB / "manifest.json", LAB / "COVERAGE.md"
WORKERS = max(1, min(8, os.cpu_count() or 1))
# How a scenario can end. Only the first three are as they should be.
AGREES, ALONE, REFUSED = "agrees with the reference", "as expected, without a reference", "refused as expected"
GOOD = (AGREES, ALONE, REFUSED)
BAD = ("differs from the reference", "a result where a refusal was expected", "a refusal where a result was expected",
       "refused for another reason", "a warning is missing", "an error instead of a reason", "no reference value",
       "other data than at the reference", "not as expected")

# What a number is, by the end of its name: for the list of compared metrics.
KINDS = (("p", r"(^|[:_ ])(p|robust_p|shapiro_p|breusch_pagan_p)(_\w+)?$|^shapiro|^breusch"), ("interval", r"(low|high)$"),
         ("standard error", r"(^|:)(se|se_mean)$"), ("degrees of freedom", r"(^|:)(df\d?|F:df\d|whole_df)$|^df:"),
         ("test statistic", r"(^|:)(t|z|F|H|W|w|statistic|chi2|f|levene|whole|whole_corrected|bartlett|robust_F|mse)$|^(f|lr):"),
         ("effect size", r"(^|:)(effect|d|V|eta\w*|epsilon2|f2|r2\w*|beta|mcfadden|kendall)$|^eta:"),
         ("check of an assumption", r"cook|leverage|vif|kmo|epsilon|smallest|parallel|eigenvalue|largest_residual|gvif"),
         ("count", r"(^|:)(n|count|missing|people:\d+|recruit:\d+|events|gained|lost|unchanged|rows)$|^n:|:n$|^count:"))


def kind_of(quantity: str) -> str:
    return next((name for name, pattern in KINDS if re.search(pattern, quantity)), "estimate")


# --------------------------------------------------------------- the reference side
def _told(scenario, table: dict, name: str) -> dict:
    from workspace_methods import METHODS, default_options

    options = {} if scenario.method == "planner" else default_options(METHODS[scenario.method])
    return {"id": scenario.id, "method": scenario.method, "roles": scenario.roles,
            "options": {**options, **scenario.options}, "loose": scenario.loose, "seed": scenario.seed % 2147483647,
            "words": scenario.given.get("words", ""), "csv": name, "level": {n: program._level(scenario, n, values) for n, values in table.items()}}


def calculate_references(only: str = "") -> int:
    """Lets R calculate every reference value again, in parts at the same time.
    ``only``: the scenarios whose name begins so."""
    rscript = shutil.which("Rscript")
    if not rscript:
        raise SystemExit("Rscript was not found: the reference values stay as they are.")
    wanted = [s for s in analyses.scenarios() if s.expect == "result" and s.id.startswith(only)]
    data = {row["scenario"]: row for row in _rows(DATA)} if only and DATA.exists() else {}
    values = [row for row in _rows(VALUES) if not row["scenario"].startswith(only)] if only and VALUES.exists() else []
    with TemporaryDirectory() as folder:
        work, told = Path(folder), []
        for scenario in wanted:
            table = program.made(scenario)
            name = scenario.id.replace("/", "__") + ".csv" if table else ""
            if table:
                (work / name).write_text(program.as_csv(table), encoding="utf-8", newline="")
            told.append(_told(scenario, table, name))
            data[scenario.id] = {"scenario": scenario.id, "seed": scenario.seed, "sha256": program.fingerprint(table) if table else ""}
        (work / "scenarios.json").write_text(json.dumps(told), encoding="utf-8")
        parts = [subprocess.Popen([rscript, str(REFERENCE / "references.R"), str(work), str(k), str(WORKERS)])
                 for k in range(1, WORKERS + 1)]
        if any([part.wait() for part in parts]):
            raise SystemExit("R stopped with an error.")
        failed = [line for k in range(1, WORKERS + 1) for line in (work / f"failed_{k}.txt").read_text(
            encoding="utf-8").splitlines() if line]
        for k in range(1, WORKERS + 1):
            values += _rows(work / f"references_{k}.csv")
        versions = (work / "versions.txt").read_text(encoding="utf-8")
    order = {s.id: place for place, s in enumerate(analyses.scenarios())}
    values.sort(key=lambda row: order.get(row["scenario"], 0))
    _write(VALUES, ("scenario", "quantity", "reference", "within", "how"), values)
    _write(DATA, ("scenario", "seed", "sha256"), sorted(data.values(), key=lambda row: order.get(row["scenario"], 0)))
    VERSIONS.write_text(versions, encoding="utf-8", newline="\n")
    print(f"{len(values)} reference values of {len({row['scenario'] for row in values})} scenarios")
    for line in failed:
        print("  without a reference:", line)
    return 1 if failed else 0


def _rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _write(path: Path, head: tuple, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, head, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


# --------------------------------------------------------------- comparing
def _one(scenario):
    table = program.made(scenario)
    return scenario.id, program.run(scenario, table), len(next(iter(table.values()), [])) if table else 0, \
        program.fingerprint(table) if table else ""


def judge(scenario, found: dict, sha256: str, values: dict, data: dict) -> dict:
    """What came of a scenario, next to what was expected of it."""
    numbers, compared, wrong, kinds, digits = found["numbers"], 0, [], {}, []
    ended, said = AGREES, " | ".join([*found["warnings"], *found["notes"]])
    if found["broken"]:
        ended = "an error instead of a reason"
    elif scenario.expect == "refusal":
        ended = "a result where a refusal was expected" if not found["refused"] else \
            REFUSED if all(part in found["refused"] for part in scenario.says) else "refused for another reason"
    elif found["refused"]:
        ended = "a refusal where a result was expected"
    else:
        known = values.get(scenario.id, {})
        if sha256 != data.get(scenario.id, {}).get("sha256", ""):
            ended = "other data than at the reference"
        for name, value in numbers.items():
            if scenario.apart and re.search(scenario.apart, name):
                continue
            row = known.get(name)
            if row is None:
                wrong.append((name, value, None))
                continue
            compared += 1
            kinds[kind_of(name)] = kinds.get(kind_of(name), 0) + 1
            reference, within = float(row["reference"]), float(row["within"])
            away = abs(value - reference)
            if away > within:
                wrong.append((name, value, reference))
            elif not any(word in row["how"] for word in ("bootstrap", "random", "simulate")) and away:
                digits.append(round(min(15, max(0, -_log10(away / (abs(reference) or 1))))))
        missing = [name for name in known if name not in numbers and not (scenario.apart and re.search(scenario.apart, name))]
        wrong += [(name, None, float(known[name]["reference"])) for name in missing]
        if ended == AGREES and wrong:
            ended = "no reference value" if all(row[2] is None for row in wrong) else "differs from the reference"
        elif ended == AGREES and not all(part in said for part in scenario.says):
            ended = "a warning is missing"
        elif ended == AGREES and not compared:
            ended = ALONE
    return {"classification": ended, "compared": compared, "metrics": dict(sorted(kinds.items())),
            "fewest_digits": min(digits, default=None), "wrong": wrong[:12], "said": found["refused"] or "", "warnings": found["warnings"],
            "seconds": found["seconds"], "broken": found["broken"]}


def _log10(value: float) -> float:
    import math

    return math.log10(value)


def smoke(scenarios: list) -> list:
    """A part of every method: its first two results and its first refusal."""
    chosen, count = [], {}
    for one in scenarios:
        key = (one.method, one.expect)
        count[key] = count.get(key, 0) + 1
        slow = one.method in ("mediation", "conditional_process") or one.options.get("ci") not in (None, "0")
        if count[key] <= (2 if one.expect == "result" and not slow else 1):
            chosen.append(one)
    return chosen


def statistics(suite: str = "regression", only: str = "") -> list[dict]:
    """The records of the statistical scenarios."""
    wanted = [s for s in analyses.scenarios() if s.id.startswith(only)]
    wanted = smoke(wanted) if suite == "smoke" else wanted
    values: dict[str, dict] = {}
    for row in _rows(VALUES):
        values.setdefault(row["scenario"], {})[row["quantity"]] = row
    data = {row["scenario"]: row for row in _rows(DATA)}
    with ProcessPoolExecutor(WORKERS) as pool:
        found = {name: rest for name, *rest in pool.map(_one, wanted, chunksize=2)}
    records = []
    for s in wanted:
        out, people, sha256 = found[s.id]
        how = sorted({row["how"] for row in values.get(s.id, {}).values()})
        records.append({
            "id": s.id, "kind": "statistics", "design": s.design, "questionnaire": None, "method": s.method,
            "options": s.options, "roles": s.roles, "data": {"generator": s.maker, "told": s.given, "seed": s.seed,
                                                             "people": people, "sha256": sha256},
            "expected": {"outcome": s.expect, "says": list(s.says)}, "configuration": s.configuration,
            "reference": how if s.expect == "result" else ["what the definitions of the method say"],
            "tolerance": f"{s.loose:g} times that of the reference value" if s.loose != 1 else "that of the reference value",
            "limits": s.why if s.apart or s.loose != 1 else "", "why": s.why, "quantities": sorted(out["numbers"]), "notes": out["notes"], **judge(s, out, sha256, values, data)})
    return records


def machine() -> dict:
    import numpy
    import scipy
    import statsmodels

    return {"python": platform.python_version(), "system": platform.system(), "numpy": numpy.__version__,
            "scipy": scipy.__version__, "statsmodels": statsmodels.__version__,
            "reference": VERSIONS.read_text(encoding="utf-8").strip().splitlines() if VERSIONS.exists() else []}


def tell(records: list[dict]) -> int:
    """Prints what is not as it should be."""
    bad = [r for r in records if r["classification"] not in GOOD]
    for r in bad:
        print(f"  {r['classification'].upper()}  {r['id']}: {r['broken'] or r['said'] or r['wrong'][:4] or r['warnings'][:3]}")
    print(f"{len(records)} scenarios, {len(records) - len(bad)} as expected, {len(bad)} not; "
          f"{sum(r['compared'] for r in records)} numbers compared")
    return 1 if bad else 0


__all__ = ["AGREES", "ALONE", "BAD", "GOOD", "REFUSED", "calculate_references", "judge", "machine", "smoke", "statistics", "tell"]
