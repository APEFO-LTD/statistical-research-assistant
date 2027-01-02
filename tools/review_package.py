"""The package for an independent statistical review (``review/``, docs D55D).

The program's side of it: every case of ``review/cases.json`` is calculated the
way the workspace calculates it, and every number is written with all its
digits. The other side is ``review/reference``, R alone; ``review/compare.R``
puts the two next to each other. Nothing here is a judgement of the results.
``tools/review_archive.py`` makes the package that a reviewer gets.

    python tools/review_package.py results            # writes review/program
    python tools/review_package.py results --check    # compares, writes nothing
    python tools/review_package.py nist FOLDER        # on the files of NIST's StRD in FOLDER

``tests/test_review_package.py`` compares the program with the stored reference
values at every run of the tests, and needs no R.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import io
import json
import math
import os
from pathlib import Path
import re
import sys
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

REVIEW = ROOT / "review"
FOLDERS = (REVIEW / "datasets", ROOT / "examples")


# ---------------------------------------------------------------- the cases
def cases() -> list[dict]:
    return json.loads((REVIEW / "cases.json").read_text(encoding="utf-8"))


def data_file(name: str) -> Path:
    return next(folder / name for folder in FOLDERS if (folder / name).is_file())


def levels(name: str) -> dict[str, str]:
    """The measurement levels of the variables of one file (``codebook.csv``)."""
    found = {}
    with open(REVIEW / "datasets" / "codebook.csv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["file"] != name:
                continue
            first, _, last = row["variable"].partition(" to ")
            names = [first]
            if last:                                # item_1 to item_6
                stem = first.rstrip("0123456789")
                names = [f"{stem}{k}" for k in range(int(first[len(stem):]),
                                                     int(last[len(stem):]) + 1)]
            found.update(dict.fromkeys(names, row["level"]))
    return found


def _answers(case: dict) -> dict:
    """A question with several answers as the workspace defines it: one 0/1
    column for each answer, one of them perhaps "None of these"."""
    from response_sets import Answer, ResponseSet

    columns = case["roles"]["items"]
    options = dict(case["options"])
    none = options.pop("none", "")
    return {**options, "set": ResponseSet(
        "question", "The question", columns=tuple(columns), none_answer=none,
        answers=tuple(Answer(name, name, name) for name in columns)).to_json()}


def run(case: dict):
    """(the run, the session): one case, as the interface runs a method."""
    from workspace_methods import METHODS, default_options, required_confirmations, run_method
    from workspace_state import ResearchSession

    session = ResearchSession()
    session.set_dataset(pd.read_csv(data_file(case["data"]), encoding="utf-8-sig"), case["data"])
    for name, level in levels(case["data"]).items():
        if name in session.df.columns:
            session.confirm_level(name, level)
    method = METHODS[case["method"]]
    options = _answers(case) if case["method"] == "multiple_response" else case["options"]
    chosen = {**default_options(method), **options}
    confirms = {c.key: True for c in required_confirmations(method, chosen)}
    return run_method(case["method"], session, case["roles"], chosen, confirms), session


# ------------------------------------------------ every number, with a name
def _row(target: dict, prefix: str, **values) -> None:
    for name, value in values.items():
        target[f"{prefix}:{name}" if prefix else name] = value


def _fields(target: dict, prefix: str, source, **names) -> None:
    """Fields of ``source`` under other names: ``low="ci_low"``."""
    _row(target, prefix, **{name: getattr(source, field) for name, field in names.items()})


def structured(result) -> dict:
    """A structured result: value, limits and p of each quantity."""
    out = {}
    for q in (*result.quantities, *result.diagnostics):
        if not q.ok:
            continue
        out[q.key] = q.value
        if q.has_ci:
            out[f"{q.key}:low"], out[f"{q.key}:high"] = q.interval
        for name in ("p", "p_unadjusted", "p_adjusted"):
            if getattr(q, name) is not None:
                out[f"{q.key}:{name}"] = getattr(q, name)
    return out


def _explore(r) -> dict:
    return {"n": r.n_complete, "W": r.shapiro_w, "W:p": r.shapiro_p, "levene": r.levene_w,
            "levene:p": r.levene_p}


def _alpha(r) -> dict:
    low, high = r.interval or (r.ci_low, r.ci_high)
    out = {"n": r.n_complete, "alpha": r.alpha, "alpha:low": low, "alpha:high": high}
    for item, value in (r.alpha_if_deleted or {}).items():
        out[f"alpha_without:{item}"] = value
    return out


def _omega(r) -> dict:
    out = {"n": r.n_complete, "omega": r.omega, "largest_residual": r.largest_residual_corr,
           "eigenvalue:1": r.first_eigenvalue, "eigenvalue:2": r.second_eigenvalue}
    for item in r.diagnostics:
        _row(out, item.name, mean=item.mean, sd=item.sd, item_rest=item.corrected_item_rest_r,
             item_rest_spearman=item.rank_item_rest_r, loading=item.standardized_loading,
             uniqueness=item.uniqueness)
    return out


def _items(r) -> dict:
    out = {"n": r.n_complete, "alpha": r.alpha.value, "omega": r.omega.value}
    for name in ("alpha", "omega"):
        q = getattr(r, name)
        if q.has_ci:
            out[f"{name}:low"], out[f"{name}:high"] = q.interval
    for row in r.rows:
        _row(out, row.name, mean=row.mean, sd=row.sd, item_rest=row.item_total_r.value,
             alpha_without=row.alpha_if_deleted.value, omega_without=row.omega_if_deleted.value,
             loading=row.loading.value, skewness=row.skewness.value, kurtosis=row.kurtosis.value,
             floor_percent=row.floor_percent, ceiling_percent=row.ceiling_percent)
    return out


def _factor(r) -> dict:
    """The order and the direction of factors mean nothing. Here the first is the
    one with the largest sum of squared loadings, and its largest loading is
    positive; the reference script writes them the same way."""
    place = np.argsort(-(r.loadings ** 2).sum(axis=0), kind="stable")
    sign = np.array([np.sign(r.loadings[np.abs(r.loadings[:, k]).argmax(), k]) for k in place])
    loadings = r.loadings[:, place] * sign
    out = {"n": r.n_complete, "kmo": r.kmo, "bartlett": r.bartlett_chi2,
           "bartlett:df": r.bartlett_df, "bartlett:p": r.bartlett_p}
    for k, value in enumerate(r.eigenvalues, 1):
        out[f"eigenvalue:{k}"] = value
        out[f"parallel_threshold:{k}"] = r.parallel_threshold[k - 1]
    for i, item in enumerate(r.items):
        out[f"kmo:{item}"] = r.item_kmo[i]
        if r.uniqueness is not None:
            out[f"uniqueness:{item}"] = r.uniqueness[i]
        for k in range(r.n_components):
            out[f"loading:{item}:{k + 1}"] = loadings[i, k]
            if r.structure_loadings is not None:
                out[f"structure:{item}:{k + 1}"] = (r.structure_loadings[:, place] * sign)[i, k]
    if r.factor_correlations is not None:
        between = r.factor_correlations[np.ix_(place, place)] * np.outer(sign, sign)
        for i in range(r.n_components):
            for j in range(i):
                out[f"factor_correlation:{j + 1}:{i + 1}"] = between[i, j]
    return out


def _correlation(r) -> dict:
    return {"n": r.n_complete, "r": r.coefficient, "r:low": r.ci_low, "r:high": r.ci_high,
            "p": r.p_value}


def _matrix(r) -> dict:
    out = {}
    for i, a in enumerate(r.names):
        for j in range(i + 1, len(r.names)):
            out[f"{a}~{r.names[j]}"] = r.coefficients[i, j]
            out[f"{a}~{r.names[j]}:n"] = r.pair_counts[i, j]
    return out


def _chi(r) -> dict:
    out = {"n": r.n_complete, "chi2": r.chi2, "df": r.df, "p": r.p_value, "V": r.cramers_v,
           "V:low": r.effect_low, "V:high": r.effect_high, "fisher:p": r.fisher_p}
    for i, row in enumerate(r.row_labels):
        for j, column in enumerate(r.column_labels):
            out[f"count:{row}:{column}"] = r.observed[i, j]
            out[f"expected:{row}:{column}"] = r.expected[i, j]
    return out


def _groups(r) -> dict:
    out = {}
    for name, side in ((r.group_a, "a"), (r.group_b, "b")):
        _row(out, name, n=getattr(r, f"n_{side}"), mean=getattr(r, f"mean_{side}"),
             sd=getattr(r, f"sd_{side}"), median=getattr(r, f"median_{side}"))
    out |= {"statistic": r.statistic, "df": r.degrees_of_freedom, "p": r.p_value,
            "difference": r.mean_difference, "difference:low": r.ci_low,
            "difference:high": r.ci_high, "effect": r.effect_size, "effect:low": r.effect_low,
            "effect:high": r.effect_high}
    return out


def _posthoc(comparisons) -> dict:
    out = {}
    for p in comparisons.pairs:
        _row(out, f"{p.first} - {p.second}", difference=p.estimate,
             low=getattr(p, "ci_low", None), high=getattr(p, "ci_high", None),
             statistic=getattr(p, "statistic", None), p_adjusted=p.p_adjusted)
    return out


def _omnibus(r) -> dict:
    from posthoc_analysis import analyze_posthoc

    try:
        after = _posthoc(analyze_posthoc(r))
    except ValueError:                      # a group is too small for the comparisons
        after = {}
    return {"n": r.n_complete, "statistic": r.statistic, "df1": r.df1, "df2": r.df2,
            "p": r.p_value, "p_asymptotic": r.p_asymptotic, "effect": r.effect_size,
            "effect:low": r.effect_low, "effect:high": r.effect_high, **after}


def _paired(r) -> dict:
    return {"n": r.n_complete, "unchanged": r.n_unchanged, "before:mean": r.before_mean,
            "after:mean": r.after_mean, "before:sd": r.before_sd, "after:sd": r.after_sd,
            "before:median": r.before_median, "after:median": r.after_median,
            "change": r.mean_change, "change:low": r.ci_low, "change:high": r.ci_high,
            "change:median": r.median_change, "statistic": r.statistic, "df": r.df,
            "p": r.p_value, "effect": r.effect_size, "effect:low": r.effect_low,
            "effect:high": r.effect_high}


def _repeated(r) -> dict:
    out = {"n": r.n_complete, "statistic": r.statistic, "df1": r.df1, "df2": r.df2,
           "p": r.p_primary, "p_uncorrected": r.p_uncorrected, "epsilon": r.epsilon_gg,
           "effect": r.effect_size}
    for p in r.pairs:
        _row(out, f"{p.before} - {p.after}", difference=p.estimate, statistic=p.statistic,
             p=p.p_raw, p_adjusted=p.p_holm, effect=p.effect_size)
    return out


def _regression(r) -> dict:
    out = {"n": r.n_complete, "r2": r.r_squared, "r2_adjusted": r.adjusted_r_squared,
           "F": r.f_value, "F:df1": r.model_df, "F:df2": r.residual_df, "F:p": r.f_p,
           "breusch_pagan:p": r.bp_p, "shapiro:p": r.shapiro_p, "cook_above": r.high_cook_count}
    for c in r.coefficients:
        _fields(out, c.name, c, b="b", se="se", t="t", p="p", low="ci_low", high="ci_high",
                vif="vif")
    return out


def _logistic(r) -> dict:
    out = {"n": r.n_complete, "events": r.events, "chi2": r.llr, "chi2:p": r.llr_p,
           "mcfadden": r.mcfadden_r2, "aic": r.aic, "auc": r.roc_auc}
    for c in r.coefficients:
        _fields(out, c.name, c, b="b", se="se", z="z", p="p", low="ci_low", high="ci_high",
                odds="odds_ratio", odds_low="or_low", odds_high="or_high")
    return out


def _ancova(r) -> dict:
    out = {"n": r.n_complete, "group:F": r.f_group, "group:df": r.df_group, "error:df": r.df_error,
           "group:p": r.p_group, "group:eta2p": r.eta_squared_partial,
           "interaction:F": r.f_interaction, "interaction:df": r.df_interaction,
           "interaction:p": r.p_interaction, "r2": r.r_squared,
           "shapiro:p": r.residual_shapiro_p, "levene:p": r.residual_levene_p,
           "cook_above": r.high_cook_count}
    for g in r.groups:
        _fields(out, g.label, g, n="n", mean="raw_mean", adjusted="adjusted_mean", se="se",
                low="ci_low", high="ci_high")
    for p in r.pairs:
        _fields(out, f"{p.first} - {p.second}", p, difference="difference", t="t", p="p_raw",
                p_adjusted="p_holm", low="ci_low", high="ci_high")
    return out


def _batch_correlation(r) -> dict:
    out = {}
    for row in r.rows:
        _fields(out, row.y, row, n="n", r="estimate", low="ci_low", high="ci_high", p="p_raw",
                p_adjusted="p_adjusted")
    return out


def _batch_groups(r) -> dict:
    out = {}
    for row in r.rows:
        if hasattr(row, "mean_difference"):             # two groups
            _fields(out, row.outcome, row, statistic="statistic", df="df", p="p_raw",
                    p_adjusted="p_adjusted", effect="effect_size", effect_low="effect_low",
                    effect_high="effect_high", difference="mean_difference", low="ci_low",
                    high="ci_high")
            continue
        _fields(out, row.outcome, row, H="statistic", df="df", p="p_primary",
                p_adjusted="p_adjusted", p_permutation="p_permutation", eta2="eta2_h", epsilon2="epsilon2_r")
        for label, median, rank in zip(row.labels, row.medians, row.mean_ranks):
            _row(out, f"{row.outcome}:{label}", median=median, mean_rank=rank)
        for pair in row.pairs:
            _row(out, f"{row.outcome}:{pair.first} - {pair.second}",
                 **{name: getattr(pair, name) for name in pair.__dataclass_fields__
                    if name not in ("first", "second", "n_first", "n_second")
                    and isinstance(getattr(pair, name), (int, float))})
    return out


def _coefficients(out: dict, prefix: str, coefficients) -> None:
    for c in coefficients:
        _fields(out, f"{prefix}{c.term}", c, b="b", se="se", t="t", p="p", low="ci_low",
                high="ci_high", beta="beta", vif="vif")


def _linear(r) -> dict:
    out = {"n": r.n, "r2": r.r_squared, "r2_adjusted": r.adj_r_squared, "F": r.f_value,
           "F:df1": r.df_model, "F:df2": r.df_resid, "F:p": r.f_p, "breusch_pagan:p": r.bp_p,
           "shapiro:p": r.shapiro_p, "cook_above": r.cooks_over, "cook_largest": r.cooks_max,
           "leverage_above": r.leverage_over, "leverage_largest": r.leverage_max}
    _coefficients(out, "", r.coefficients)
    for b in r.blocks:
        _fields(out, f"block {b.name}", b, r2_change="delta_r2", F="f_value", df1="df1",
                df2="df2", p="p", f2="f2", robust_F="robust_f", robust_p="robust_p")
    return out


def _process(r) -> dict:
    out = {"n": r.n}
    for e in r.equations:
        head = f"[{e.key}] "
        _fields(out, f"{head}model", e, r2="r_squared", F="f_value", df1="df_model",
                df2="df_resid", p="f_p", mse="mse", breusch_pagan_p="bp_p", shapiro_p="shapiro_p",
                cook_above="cooks_over", leverage_above="leverage_over")
        for c in e.coefficients:
            _fields(out, f"{head}{c.key}", c, b="b", se="se", t="t", p="p", low="ci_low",
                    high="ci_high", beta="beta", vif="vif")
    for group in (r.effects, r.indirect, r.conditional):
        for e in group:                     # "cond:x@w.minus:3.529480": the value is w.minus
            _fields(out, re.sub(r"(@w\.\w+):[^:]+$", r"\1", e.key), e, value="value", se="se", t="t", p="p", low="ci_low",
                    high="ci_high")
    for i in r.interactions:
        _fields(out, f"product {i.product} on {i.equation}", i, r2_change="delta_r2", F="f_value",
                df1="df1", df2="df2", p="p", f2="f2", robust_F="robust_f", robust_p="robust_p")
    for w in r.w_points:
        out[w.where] = w.value
    if r.johnson_neyman:
        for k, (point, below) in enumerate(zip(r.johnson_neyman.points, r.johnson_neyman.below), 1):
            _row(out, f"johnson_neyman:{k}", w=point, share_below=below)
    return out


NAMED = {
    "descriptive": lambda r: _descriptive(r), "explore": _explore, "alpha": _alpha, "omega": _omega, "item_diagnostics": _items,
    "factor": _factor, "correlation": _correlation, "matrix": _matrix, "chi": _chi,
    "groups": _groups, "omnibus": _omnibus, "paired": _paired, "repeated": _repeated,
    "regression": _regression, "logistic": _logistic, "ancova": _ancova,
    "batch_correlation": _batch_correlation, "batch_groups": _batch_groups,
    "linear_model": _linear, "mediation": _process, "moderation": _process,
    "conditional_process": _process}


def _descriptive(r) -> dict:
    out = structured(r)
    for table in r.tables:
        if table.columns == ("Category", "n", "%"):     # as displayed: one decimal
            for label, count, percent in table.rows:
                _row(out, f"category {label}", n=float(count), percent=float(percent))
    return out


def numbers(case: dict, made, session) -> dict[str, float]:
    """Every number of a run under the name it has in the package."""
    found = NAMED.get(case["method"], structured)(made.result)
    if case["method"] == "omega" and case["options"].get("ci"):
        from omega_bootstrap import bootstrap_omega     # the run keeps it as a text only

        ci = bootstrap_omega(session.df, case["roles"]["items"], int(case["options"]["ci"]))
        found |= {"omega:low": ci.lower, "omega:high": ci.upper}
    return {name: float(value) for name, value in found.items()
            if value is not None and np.isscalar(value) and not isinstance(value, str)
            and not math.isnan(float(value))}


def _planned(case: dict) -> dict[str, float]:
    from sample_planning import Assumptions, plan

    found = plan(Assumptions(**case["options"]))
    out = {f"people:{k}": n for k, n in enumerate(found.groups, 1)}
    out |= {f"recruit:{k}": n for k, n in enumerate(found.recruit, 1)}
    out |= {"power": found.power, "width": found.width, "as_narrow": found.likely}
    out |= {f"detect:{name}": value for name, value in found.detect.items()}
    return {name: float(value) for name, value in out.items() if value is not None}


def _calculate(case: dict) -> tuple[list[tuple], list[tuple]]:
    warnings.simplefilter("ignore")
    try:
        if case["method"] == "planner":
            return [(case["id"], name, repr(value)) for name, value in _planned(case).items()], []
        made, session = run(case)
    except ValueError as error:
        return [], [(case["id"], case["method"], str(error))]
    return [(case["id"], name, repr(value))
            for name, value in numbers(case, made, session).items()], []


def calculated() -> tuple[list[tuple], list[tuple]]:
    """(numbers, refusals) of all cases, in the order of the list."""
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        found = list(pool.map(_calculate, cases()))
    return [row for rows, _ in found for row in rows], [row for _, rows in found for row in rows]


def as_csv(head: tuple, rows: list[tuple]) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(head)
    writer.writerows(rows)
    return out.getvalue()


def write_results(check: bool = False) -> int:
    results, refusals = calculated()
    folder = REVIEW / "program"
    files = {"results.csv": as_csv(("case", "quantity", "program"), results),
             "refusals.csv": as_csv(("case", "method", "message"), refusals)}
    if not check:
        folder.mkdir(exist_ok=True)
        for name, text in files.items():
            (folder / name).write_bytes(text.encode("utf-8"))
        (REVIEW / "README.md").write_bytes(introduction().encode("utf-8"))
        print(f"{len(results)} numbers of {len({r[0] for r in results})} cases, "
              f"{len(refusals)} refusals")
        return 0
    different = [name for name, text in files.items()
                 if (folder / name).read_text(encoding="utf-8") != text]
    print("ok" if not different else f"not what the program calculates: {different}")
    return 1 if different else 0


# --------------------------------------- the two sides next to each other
def _rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def digits(program: float, reference: float) -> int:
    """How many leading digits agree, at most 15 (McCullough, 1998)."""
    away = abs(program - reference)
    if not away:
        return 15
    return max(0, min(15, math.floor(-math.log10(away / abs(reference) if reference else away))))


def comparison() -> list[dict]:
    """Every number of the program with its reference value, by the rule of
    ``review/compare.R``: it agrees when it differs by no more than ``within``."""
    program = {(r["case"], r["quantity"]): r["program"]
               for r in _rows(REVIEW / "program" / "results.csv")}
    reference = {(r["case"], r["quantity"]): r
                 for path in sorted((REVIEW / "reference").glob("results_*.csv"))
                 for r in _rows(path)}
    about, out = {case["id"]: case for case in cases()}, []
    for key in dict.fromkeys([*program, *reference]):
        ours, theirs = program.get(key, ""), reference.get(key, {})
        row = {"case": key[0], "method": about[key[0]]["method"], "kind": about[key[0]]["kind"],
               "quantity": key[1], "program": ours, "reference": theirs.get("reference", ""),
               "difference": "", "within": theirs.get("within", ""), "digits": "",
               "agrees": "no partner", "how": theirs.get("how", "")}
        if theirs and not theirs["reference"]:
            row["agrees"] = "not defined"
        elif theirs and ours:
            a, b = float(ours), float(theirs["reference"])
            row |= {"difference": f"{a - b:.3g}", "digits": digits(a, b),
                    "agrees": "yes" if abs(a - b) <= float(theirs["within"]) else "NO"}
        out.append(row)
    place = {case["id"]: number for number, case in enumerate(cases())}
    return sorted(out, key=lambda row: place[row["case"]])


def summary() -> list[dict]:
    """One line for each case."""
    found: dict[str, list[dict]] = {}
    for row in comparison():
        found.setdefault(row["case"], []).append(row)
    refused = {r["case"]: r["message"] for r in _rows(REVIEW / "program" / "refusals.csv")}
    in_r = {r["case"]: r["in_R"] for r in _rows(REVIEW / "reference" / "refusals.csv")}
    out = []
    for case in cases():
        rows = found.get(case["id"], [])
        exact = [row["digits"] for row in rows if row["digits"] != "" and not _by_chance(row)]
        out.append({
            "case": case["id"], "method": case["method"], "kind": case["kind"], "data": case["data"],
            "tests": case["why"], "numbers": len(rows),
            "agree": sum(row["agrees"] == "yes" for row in rows),
            "not_defined": sum(row["agrees"] == "not defined" for row in rows),
            "differ": sum(row["agrees"] in ("NO", "no partner") for row in rows),
            "fewest_digits": min(exact, default=""),
            "program_refuses": refused.get(case["id"], ""), "R_does": in_r.get(case["id"], "")})
    return out


def _by_chance(row: dict) -> bool:
    """Whether the reference value came from random samples of its own."""
    return any(word in row["how"] for word in (
        "bootstrap", "random", "simulate", "samples of normal", "divisions into groups"))


def inventory() -> list[dict]:
    """The analyses, with where each is defined, tried and programmed."""
    from workspace_methods import METHODS

    text = (REVIEW / "documents" / "definitions.md").read_text(encoding="utf-8")
    known = json.loads((ROOT / "docs" / "product" / "capabilities.json").read_text(
        encoding="utf-8"))["methods"]
    lines, out = summary(), []
    titles = {key: method.title for key, method in METHODS.items()}
    for key, title in {**titles, "planner": "Planner: people, detectable effect, precision"}.items():
        section = next(part for part in re.split(r"(?m)^(?=#{2,3} \d)", text) if re.match(
            rf"#+ [\d.]+ [^\n]*`{key}`", part))
        mine = [row for row in lines if row["method"] == key]
        out.append({
            "method": key, "title": title,
            "definition": re.match(r"#+ ([\d.]+?)\.? ", section)[1],
            "files": ", ".join(dict.fromkeys(re.findall(r"`(\w+\.py)`", section))),
            "cases": " ".join(row["case"] for row in mine),
            "numbers": sum(row["numbers"] for row in mine),
            "differ": sum(row["differ"] for row in mine),
            "limits": known.get(key, {}).get("limits", ""),
            "tests_in_the_program": ", ".join(known.get(key, {}).get("evidence", ()))})
    return out


KINDS = {"ordinary": "ordinary", "edge": "edge", "missing": "missing values",
         "assumption": "assumption not met", "numerical": "numerical"}


def outcome() -> str:
    """What came out, for the introduction."""
    lines = summary()
    table = ["| Cases | Number | Numbers compared | Agree | Mean nothing in their case | Differ | "
             "Refused by the program |", "|:--|--:|--:|--:|--:|--:|--:|"]
    for kind, name in [*KINDS.items(), (None, "**all**")]:
        rows = [row for row in lines if kind in (None, row["kind"])]
        total = [sum(row[key] for row in rows) for key in ("numbers", "agree", "not_defined",
                                                           "differ")]
        table.append(f"| {name} | {len(rows)} | " + " | ".join(f"{n:,}" for n in total) +
                     f" | {sum(bool(row['program_refuses']) for row in rows)} |")
    chance = sum(_by_chance(row) for row in comparison())
    return "\n".join([*table, "", f"{chance} of the numbers have chance in them and were compared "
                      "within four standard errors. The numbers that mean nothing are statistics of "
                      "rounding errors in data that a model fits exactly; `how` says why for each."])


OUTCOME = re.compile(r"(<!-- outcome: [^\n]*-->\n).*?(<!-- /outcome -->)", re.S)


def introduction() -> str:
    """``review/README.md`` with the outcome that the stored results give."""
    text = (REVIEW / "README.md").read_text(encoding="utf-8")
    return OUTCOME.sub(lambda found: f"{found[1]}{outcome()}\n{found[2]}", text)


# -------------------------------------- data sets with certified answers (NIST)
UNIVARIATE = ("PiDigits", "Lottery", "Lew", "Mavro", "Michelso", "NumAcc1", "NumAcc2", "NumAcc3",
              "NumAcc4")
ONE_WAY = ("SiRstv", "SmLs01", "SmLs02", "SmLs03", "SmLs04", "SmLs05", "SmLs06", "SmLs07",
           "SmLs08", "SmLs09", "AtmWtAg")
POLYNOMIALS = {"Norris": 1, "Pontius": 2, "Longley": 0, "Wampler1": 5, "Wampler2": 5,
               "Wampler3": 5, "Wampler4": 5, "Wampler5": 5, "Filip": 10}


def _certified_data(folder: Path, name: str) -> np.ndarray:
    lines = (folder / f"{name}.dat").read_text(encoding="latin-1").splitlines()[60:]
    return np.array([[float(x) for x in line.split()] for line in lines if line.strip()])


def write_nist(folder: Path) -> int:
    """The program's numbers for the Statistical Reference Datasets of NIST. The
    files themselves are not in the repository: ``reference/10_nist.R`` gets them
    from nist.gov and reads the certified values there."""
    from linear_model import LinearSpec, fit_linear_model
    from stat_results import describe_quantitative

    warnings.simplefilter("ignore")
    rows = []
    for name in UNIVARIATE:
        found = describe_quantitative(pd.Series(_certified_data(folder, name)[:, 0]), name)
        rows += [(name, 1, key, repr(found.quantity(key).value)) for key in ("mean", "sd")]
    for name in ONE_WAY:
        data = _certified_data(folder, name)
        frame = pd.DataFrame({"group": [f"g{int(g):02d}" for g in data[:, 0]], "y": data[:, 1]})
        found = fit_linear_model(frame, LinearSpec("y", (), ("group",)))
        rows += [(name, 1, "F", repr(found.f_value)), (name, 1, "r2", repr(found.r_squared))]
    for name, degree in POLYNOMIALS.items():
        data = _certified_data(folder, name)
        x = np.column_stack([data[:, 1] ** k for k in range(1, degree + 1)]) if degree else data[:, 1:]
        frame = pd.DataFrame(x, columns=[f"x{j + 1}" for j in range(x.shape[1])]).assign(y=data[:, 0])
        spec = LinearSpec("y", tuple(frame.columns[:-1]))
        for times in (1, 2, 3):         # a small file is given again, until the program takes it
            try:
                found = fit_linear_model(pd.concat([frame] * times, ignore_index=True), spec)
            except ValueError as error:
                refused = str(error)
                if "at least" in refused:
                    continue
                rows.append((name, times, "refused", refused))
                break
            for k, c in enumerate(found.coefficients):
                rows += [(name, times, f"b{k}", repr(c.b)), (name, times, f"se{k}", repr(c.se))]
            break
    text = as_csv(("dataset", "times", "quantity", "program"), rows)
    (REVIEW / "program" / "nist.csv").write_bytes(text.encode("utf-8"))
    print(f"{len(rows)} numbers of {len({r[0] for r in rows})} data sets")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    results = commands.add_parser("results", help="the program's numbers for every case")
    results.add_argument("--check", action="store_true", help="compare, write nothing")
    nist = commands.add_parser("nist", help="the program's numbers for the data sets of NIST")
    nist.add_argument("folder", type=Path, help="with the .dat files")
    arguments = parser.parse_args(argv)
    if arguments.command == "nist":
        return write_nist(arguments.folder)
    return write_results(arguments.check)


if __name__ == "__main__":
    raise SystemExit(main())
