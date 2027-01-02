"""Tests of categories: one share, two shares, change of a share, and a whole
distribution against an expected one (docs D55).

==================  ===========================================================
one_proportion      The share of one category, with an interval, and against a
                    percentage that the researcher names. Exact binomial test
two_proportions     The share of one category in two independent groups:
                    Fisher's exact test or the z test, with the difference, the
                    ratio and the odds ratio
mcnemar             The share of one category at two times for the same people.
                    Only those who changed count for the test
goodness_of_fit     All categories against the shares or counts that the
                    researcher expects. Nothing is expected by itself
==================  ===========================================================

Which category is counted is always the researcher's choice, and every result
names it. Percentages are of the people with a value; how many have none is
said. Codes are read as everywhere in the program (``response_sets.code_text``):
1, 1.0 and "1" are one code, shown by its label where it has one.

The two-group tests are for different people and McNemar's test is for the
same people; each refuses the data of the other as far as it can tell.

``tests/test_categorical_tests.py`` compares every number with R (``stats``,
``contingencytables``, ``exact2x2``) and with counts of all possible tables.
"""

from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

from effect_intervals import cohens_w
from lazy_module import OnFirstUse
from one_sample import ALTERNATIVES, SIDED
from proportions import (
    LEVEL, clopper_pearson, koopman, miettinen_nurminen, newcombe, newcombe_paired, odds_of,
    odds_ratio, wilson,
)
from response_sets import _code_order, codes_of, group_labels
from stat_results import Quantity, StructuredResult, Table, _provenance
from variable_rules import looks_like_identifier

stats = OnFirstUse("scipy.stats")

MAX_CATEGORIES = 30
MONTE_CARLO = 10_000
SEED = 55
FEW_CHANGED = 25                    # below it the χ² of McNemar's test is a poor approximation


# --------------------------------------------------------------------- reading
def categories(column: pd.Series, labels: dict | None = None, also=()) -> dict[str, str]:
    """{code: name} of a categorical column in the order of its codes, with
    the codes ``also`` that nobody has."""
    extra = pd.Series([code for code in also if code], dtype=object)
    return group_labels(pd.concat([column.astype(object), extra], ignore_index=True), labels)


def _names(column: pd.Series, labels: dict | None, category) -> dict[str, str]:
    """The categories of a column; one that nobody has is among them when it
    has a label, such as *Never* in a question that nobody answered so."""
    category = str(category or "")
    return categories(column, labels, also=(category,) if (labels or {}).get(category) else ())


def _column(df: pd.DataFrame, name: str) -> pd.Series:
    if name not in df.columns:
        raise ValueError(f"Unknown variable: {name}")
    if looks_like_identifier(name):
        raise ValueError("Identifiers cannot be analyzed as categories.")
    return codes_of(df[name])


def _chosen(code, names: dict[str, str], variable: str) -> str:
    code = str(code or "")
    if not code:
        raise ValueError("Choose the category that is counted.")
    if code not in names:
        raise ValueError(f"“{code}” is not a category of {variable}.")
    return code


def _side(alternative: str) -> str:
    if alternative not in ALTERNATIVES:
        raise ValueError(f"Unknown alternative: {alternative}")
    return alternative


def _p_cell(p: float) -> str:
    from decimals import p_value

    return "< .001" if p < 0.001 else p_value(p).replace("0.", ".", 1)


def _pair(limits, factor: float = 1, digits: int = 1) -> str:
    """An interval as a cell; a limit that does not exist is ∞."""
    if limits is None:
        return "—"
    return "[" + ", ".join("∞" if math.isinf(x) else f"{factor * x:.{digits}f}"
                           for x in limits) + "]"


def _share(key: str, label: str, count: int, n: int) -> Quantity:
    low, high = wilson(count, n)
    return Quantity(key, label, 100 * count / n, ci_low=100 * low, ci_high=100 * high,
                    ci_level=LEVEL, ci_method="Wilson score interval", digits=1)


def _ratio(key: str, label: str, value: float, limits, method: str) -> Quantity:
    if math.isnan(value) or math.isinf(value):
        return Quantity.missing(key, label, "not_applicable",
                                f"a zero in the table; 95% CI {_pair(limits, digits=2)}")
    finite = not math.isinf(limits[1])
    return Quantity(key, label, value, ci_low=limits[0] if finite else None,
                    ci_high=limits[1] if finite else None, ci_level=LEVEL if finite else None,
                    ci_method=method, note="" if finite else "the interval has no upper limit")


def _number(value: float) -> str:
    return f"{value:.10g}"


CONFIRM_INDEPENDENT = "Confirm categorical measurement scales and independent observations."
ONE_SIDED = ("The test is one-sided, as chosen before the result; the intervals are still the "
             "two-sided ones of 95%.")


# -------------------------------------------------------------- one proportion
def one_proportion(df: pd.DataFrame, variable: str, category: str, *,
                   reference: float | None = None, alternative: str = "two-sided",
                   labels: dict | None = None, confirmed: bool = False):
    """The share of ``category`` among the values of ``variable``, in percent;
    with ``reference`` (0–100, both ends out) also the exact binomial test."""
    if not confirmed:
        raise ValueError(CONFIRM_INDEPENDENT)
    _side(alternative)
    if reference is not None:
        reference = float(reference)
        if not 0 < reference < 100:
            raise ValueError("Enter a reference percentage above 0 and below 100.")
    codes = _column(df, variable)
    names = _names(df[variable], labels, category)
    category = _chosen(category, names, variable)
    n, count = int((codes != "").sum()), int((codes == category).sum())
    if n < 5:
        raise ValueError(f"At least five values are required; {variable} has {n}.")
    name, missing = names[category], len(df) - n
    share, exact = _share("share", f"“{name}”, %", count, n), clopper_pearson(count, n)
    quantities = [
        Quantity("n", "N", n, integer=True), Quantity("count", f"“{name}”, n", count, integer=True),
        share,
        Quantity("share_exact", f"“{name}”, %, exact interval", 100 * count / n,
                 ci_low=100 * exact[0], ci_high=100 * exact[1], ci_level=LEVEL,
                 ci_method="Clopper–Pearson, exact", digits=1)]
    tables = [Table(f"“{name}” among the values of {variable}",
                    ("Category", "n", "%", "95% CI (Wilson)", "95% CI (exact)"),
                    ((name, str(count), f"{share.value:.1f}",
                      _pair((share.ci_low, share.ci_high)), _pair(exact, 100)),
                     ("All other values", str(n - count), f"{100 * (n - count) / n:.1f}", "—", "—"),
                     ("Total", str(n), "100.0", "—", "—")))]
    notes = ["Wilson’s interval is the one to report; the exact one is never too narrow and often "
             "wider than it has to be."]
    p_method = ""
    if reference is not None:
        p = float(stats.binomtest(count, n, reference / 100, alternative=alternative).pvalue)
        p_method = f"exact binomial test, {SIDED[alternative]}"
        difference = share.value - reference
        quantities += [
            Quantity("reference", "Reference percentage", reference, digits=1),
            Quantity("difference", "Difference from the reference, percentage points", difference,
                     ci_low=share.ci_low - reference, ci_high=share.ci_high - reference,
                     ci_level=LEVEL, ci_method="Wilson score interval", digits=1, p=p,
                     p_method=p_method)]
        tables.append(Table("Exact binomial test",
                            ("Reference, %", "Difference, percentage points", "95% CI", "p"),
                            ((_number(reference), f"{difference:.1f}",
                              _pair((share.ci_low - reference, share.ci_high - reference)),
                              _p_cell(p)),)))
        notes.append("The p-value is exact: the probability of the results that are no more likely "
                     "than this one if the reference percentage is true."
                     if alternative == "two-sided" else
                     "The p-value is exact: it comes from the binomial distribution.")
        if alternative != "two-sided":
            notes.append(ONE_SIDED)
    if n < 30:
        notes.append(f"Small sample: one person is {100 / n:.1f} percentage points.")
    if missing:
        notes.append(f"Left out because {variable} is missing: n = {missing}.")
    against = "" if reference is None else f" against {_number(reference)}%"
    return StructuredResult(
        "one_proportion", f"One proportion: “{name}” in {variable}{against}",
        {"n_total": int(len(df)), "n_used": n, "n_missing": missing},
        {"variable": variable, "category": category, "category_name": name, "reference": reference,
         "alternative": alternative, "level": LEVEL, "p_method": p_method},
        tuple(quantities), warnings=tuple(notes), tables=tuple(tables), provenance=_provenance())


# ------------------------------------------------- two independent proportions
def two_proportions(df: pd.DataFrame, group: str, outcome: str, category: str, *,
                    test: str = "fisher", alternative: str = "two-sided",
                    group_names: dict | None = None, outcome_names: dict | None = None,
                    confirmed: bool = False):
    """The share of ``category`` of ``outcome`` in the two groups of ``group``.
    The difference is that of the first group minus the second."""
    if not confirmed:
        raise ValueError(CONFIRM_INDEPENDENT)
    _side(alternative)
    if test not in ("fisher", "z"):
        raise ValueError("Choose Fisher’s exact test or the z test.")
    if group == outcome:
        raise ValueError("Choose two different categorical variables.")
    in_group, answers = _column(df, group), _column(df, outcome)
    names = _names(df[outcome], outcome_names, category)
    category = _chosen(category, names, outcome)
    complete = (in_group != "") & (answers != "")
    groups = categories(df.loc[complete, group], group_names)
    if len(groups) != 2:
        raise ValueError(f"Exactly two groups with an answer are required; {group} has "
                         f"{len(groups)}.")
    counts = [(int(((in_group == code) & (answers == category)).sum()),
               int(((in_group == code) & complete).sum())) for code in groups]
    (x1, n1), (x2, n2) = counts
    name, (first, second) = names[category], tuple(groups.values())
    if min(n1, n2) < 3:
        raise ValueError("At least three people per group are required.")
    if x1 + x2 in (0, n1 + n2):
        raise ValueError(f"Everyone or no one in both groups has “{name}”, so there is nothing to "
                         "compare.")
    p1, p2, n = x1 / n1, x2 / n2, n1 + n2
    pooled = (x1 + x2) / n
    smallest = min(n1, n2) * min(pooled, 1 - pooled)
    table = [[x1, n1 - x1], [x2, n2 - x2]]
    exact = float(stats.fisher_exact(table, alternative=alternative).pvalue)
    difference, ratio = p1 - p2, math.inf if x2 == 0 else p1 / p2
    apart = newcombe(x1, n1, x2, n2)
    quantities = [
        Quantity("n", "N", n, integer=True),
        _share("share:0", f"“{name}” in {first}, %", x1, n1),
        _share("share:1", f"“{name}” in {second}, %", x2, n2)]
    if test == "z":
        z = difference / math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
        p = {"two-sided": 2 * float(stats.norm.sf(abs(z))), "greater": float(stats.norm.sf(z)),
             "less": float(stats.norm.cdf(z))}[alternative]
        p_method = ("z test with the pooled share (Pearson’s χ² without correction), "
                    f"{SIDED[alternative]}")
        head, row = ("z", "p"), (f"{z:.2f}", _p_cell(p))
        quantities += [Quantity("difference", f"Difference {first} − {second}, percentage points",
                                100 * difference, ci_low=100 * apart[0], ci_high=100 * apart[1],
                                ci_level=LEVEL, ci_method="Newcombe hybrid score interval", digits=1),
                       Quantity("z", "z", z, p=p, p_method=p_method)]
    else:
        p, p_method = exact, f"Fisher’s exact test, {SIDED[alternative]}"
        head, row = ("p (Fisher)",), (_p_cell(p),)
        quantities.append(Quantity(
            "difference", f"Difference {first} − {second}, percentage points", 100 * difference,
            ci_low=100 * apart[0], ci_high=100 * apart[1], ci_level=LEVEL,
            ci_method="Newcombe hybrid score interval", digits=1, p=p, p_method=p_method))
    ratio_limits, odds = koopman(x1, n1, x2, n2), odds_ratio(x1, n1, x2, n2)
    odds_limits = miettinen_nurminen(x1, n1, x2, n2)
    quantities += [
        _ratio("ratio", f"Ratio “{first}” / “{second}”", ratio, ratio_limits,
               "Koopman asymptotic score interval"),
        _ratio("odds_ratio", "Odds ratio", odds, odds_limits,
               "Miettinen–Nurminen asymptotic score interval"),
        Quantity("smallest", "Smallest expected count", smallest)]
    sparse = smallest < 5
    if test == "z" and sparse:
        quantities.append(Quantity("fisher", "Fisher’s exact test beside the z test", exact, p=exact,
                                   p_method=f"Fisher’s exact test, {SIDED[alternative]}", digits=3))
    rows = tuple((label, str(x), str(size), f"{100 * x / size:.1f}", _pair(wilson(x, size), 100))
                 for label, (x, size) in zip((first, second), counts))
    show = lambda value: "—" if math.isnan(value) else "∞" if math.isinf(value) else f"{value:.2f}"  # noqa: E731
    tables = [
        Table(f"“{name}” by “{group}”", ("Group", f"“{name}”, n", "n", "%", "Individual 95% CI"),
              rows),
        Table(f"{first} compared with {second}", ("Measure", "Estimate", "95% CI"),
              (("Difference, percentage points", f"{100 * difference:.1f}", _pair(apart, 100)),
               ("Ratio of the shares", show(ratio), _pair(ratio_limits, digits=2)),
               ("Odds ratio", show(odds), _pair(odds_limits, digits=2)))),
        Table("Test of the difference", (*head, "Smallest expected count"),
              ((*row, f"{smallest:.1f}"),))]
    excluded = int(len(df) - complete.sum())
    notes = [f"The difference is {first} minus {second}; the groups must be different people.",
             "An odds ratio is not a ratio of shares: the two are close only when the category is "
             "rare."]
    if test == "z" and sparse:
        notes.append(f"The smallest expected count is {smallest:.1f}. Below 5 the z test is a poor "
                     "approximation: use Fisher’s exact test, whose p-value stands beside it.")
    if test == "fisher":
        notes.append("Fisher’s test is exact for any group sizes and rather cautious: its p-value is "
                     "a little larger than that of the z test. The interval of the difference is "
                     "made in another way, so near .05 the two can disagree.")
    if alternative != "two-sided":
        notes.append(ONE_SIDED)
    if excluded:
        notes.append(f"Excluded {excluded} records missing the group or the answer.")
    if len(names) > 2:
        notes.append(f"{outcome} has {len(names)} categories; all but “{name}” are counted together.")
    return StructuredResult(
        "two_proportions", f"Two independent proportions: “{name}” by {group}",
        {"n_total": int(len(df)), "n_used": n, "n_missing": excluded},
        {"group": group, "outcome": outcome, "category": category, "category_name": name,
         "groups": [first, second], "group_codes": list(groups),
         "counts": [list(pair) for pair in counts], "test": test,
         "alternative": alternative, "level": LEVEL, "p_method": p_method},
        tuple(quantities), warnings=tuple(notes), tables=tuple(tables), provenance=_provenance())


# --------------------------------------------------------- the same people twice
MCNEMAR = {
    "exact": "exact binomial test of those who changed",
    "midp": "mid-p binomial test of those who changed",
    "chi2": "McNemar’s χ² without continuity correction",
    "corrected": "McNemar’s χ² with Edwards’ continuity correction",
}


def mcnemar_p(gained: int, lost: int, test: str = "exact",
              alternative: str = "two-sided") -> tuple[float, float | None]:
    """(p, χ² or None) from the people who changed. *greater*: more gained."""
    n = gained + lost
    if test in ("chi2", "corrected"):
        gap = abs(gained - lost) - (test == "corrected")
        chi2 = max(gap, 0) ** 2 / n
        return float(stats.chi2.sf(chi2, 1)), chi2
    half = float(stats.binom.pmf(gained, n, 0.5)) / 2 if test == "midp" else 0.0
    above = float(stats.binom.sf(gained - 1, n, 0.5)) - half
    below = float(stats.binom.cdf(gained, n, 0.5)) - half
    p = {"greater": above, "less": below, "two-sided": 2 * min(above, below)}[alternative]
    return min(1.0, p), None


def mcnemar(df: pd.DataFrame, before: str, after: str, category: str, *, test: str = "exact",
            alternative: str = "two-sided", labels: dict | None = None,
            same_people: bool = False):
    """The share of ``category`` before and after for the same people."""
    if before == after:
        raise ValueError("Choose different before and after columns.")
    if not same_people:
        raise ValueError("Confirm that each row represents the same participant.")
    if test not in MCNEMAR:
        raise ValueError("Choose how the p-value of McNemar’s test is calculated.")
    if _side(alternative) != "two-sided" and test in ("chi2", "corrected"):
        raise ValueError("The χ² versions of McNemar’s test are two-sided. For a one-sided "
                         "hypothesis choose the exact or the mid-p test.")
    first, second = _column(df, before), _column(df, after)
    names = _names(pd.concat([df[before], df[after]], ignore_index=True), labels, category)
    category = _chosen(category, names, f"{before} and {after}")
    if len(names) > 2:
        raise ValueError(f"McNemar’s test compares two categories; {before} and {after} have "
                         f"{len(names)}. Combine categories only for a reason from the study, or use "
                         "another method.")
    complete = (first != "") & (second != "")
    n = int(complete.sum())
    if n < 5:
        raise ValueError(f"At least five complete pairs are required; there are {n}.")
    was, now = first[complete] == category, second[complete] == category
    both, lost = int((was & now).sum()), int((was & ~now).sum())
    gained, neither = int((~was & now).sum()), int((~was & ~now).sum())
    name = names[category]
    other = next((label for code, label in names.items() if code != category), f"not “{name}”")
    changed, change = gained + lost, (gained - lost) / n
    apart = newcombe_paired(both, lost, gained, neither)
    quantities = [
        Quantity("n", "Complete pairs", n, integer=True),
        _share("before", f"“{name}” in {before}, %", both + lost, n),
        _share("after", f"“{name}” in {after}, %", both + gained, n),
        Quantity("gained", f"Changed to “{name}”, n", gained, integer=True),
        Quantity("lost", f"Changed from “{name}”, n", lost, integer=True),
        Quantity("unchanged", "Unchanged, n", both + neither, integer=True)]
    difference = dict(ci_low=100 * apart[0], ci_high=100 * apart[1], ci_level=LEVEL, digits=1,
                      ci_method="Newcombe square-and-add interval for pairs")
    label = f"Change {after} − {before}, percentage points"
    notes = ["Only the people who changed say anything about a change; those who gave the same answer "
             "twice count for the percentages.",
             "The rows must be the same people at both times. For two groups of different people "
             "compare two independent proportions."]
    p_method = f"{MCNEMAR[test]}, {SIDED[alternative]}"
    if changed:
        p, chi2 = mcnemar_p(gained, lost, test, alternative)
        quantities.append(Quantity("change", label, 100 * change, p=p, p_method=p_method,
                                   **difference))
        if chi2 is not None:
            quantities.append(Quantity("chi2", "χ²", chi2))
        odds, limits = math.inf if lost == 0 else gained / lost, odds_of(
            clopper_pearson(gained, changed))
        quantities.append(_ratio("odds_ratio", f"Changed to “{name}” for one changed from it", odds,
                                 limits, "Clopper–Pearson limits as odds, exact"))
        tested = ((*(("χ²",) if chi2 is not None else ()), "Changed, n", "p",
                   "Odds ratio of the changes", "95% CI"),
                  ((*((f"{chi2:.2f}",) if chi2 is not None else ()), str(changed), _p_cell(p),
                    "∞" if math.isinf(odds) else f"{odds:.2f}", _pair(limits, digits=2)),))
    else:
        p = None
        quantities.append(Quantity("change", label, 0.0, **difference))
        notes.append("Nobody changed, so there is nothing to test: no p-value exists.")
        tested = (("Changed, n", "p"), (("0", "—"),))
    if test in ("chi2", "corrected") and 0 < changed < FEW_CHANGED:
        notes.append(f"Only {changed} people changed. Below {FEW_CHANGED} the χ² is a poor "
                     "approximation: the exact or the mid-p test fits better.")
    if test == "corrected":
        notes.append("The continuity correction makes the p-value larger; it comes close to that of "
                     "the exact test.")
    if test == "midp":
        notes.append("The mid-p test counts half of the probability of the observed result, so it is "
                     "less cautious than the exact test.")
    if alternative != "two-sided":
        notes.append(ONE_SIDED)
    if n < len(df):
        notes.append(f"Excluded {len(df) - n} records without both answers.")
    tables = [
        Table(f"The same people: {before} in the rows, {after} in the columns",
              ("Category", f"“{name}”", f"“{other}”", "Total"),
              ((f"“{name}”", str(both), str(lost), str(both + lost)),
               (f"“{other}”", str(gained), str(neither), str(gained + neither)),
               ("Total", str(both + gained), str(lost + neither), str(n)))),
        Table(f"Share of “{name}”", ("Measurement", "%", "Individual 95% CI"),
              ((before, f"{100 * (both + lost) / n:.1f}", _pair(wilson(both + lost, n), 100)),
               (after, f"{100 * (both + gained) / n:.1f}", _pair(wilson(both + gained, n), 100)),
               ("Change, percentage points", f"{100 * change:.1f}", _pair(apart, 100)))),
        Table("McNemar’s test", *tested)]
    return StructuredResult(
        "mcnemar", f"McNemar’s test: “{name}” in {before} and {after}",
        {"n_total": int(len(df)), "n_used": n, "n_missing": len(df) - n},
        {"before": before, "after": after, "category": category, "category_name": name,
         "other_name": other, "table": [both, lost, gained, neither], "test": test,
         "alternative": alternative, "level": LEVEL, "p_method": p_method if changed else ""},
        tuple(quantities), warnings=tuple(notes), tables=tuple(tables), provenance=_provenance())


# ------------------------------------------------------------- goodness of fit
SHARE_OFF = 0.005                   # 33.3 + 33.3 + 33.3 is meant to be 100


class ExpectedProblem(ValueError):
    """What is wrong with the expected values; ``key`` and ``params`` name it
    for the page, which says it in the researcher's language."""

    def __init__(self, key: str, message: str, **params):
        super().__init__(message)
        self.key, self.params = key, params


def read_expected(text) -> dict:
    """What the researcher expects, as the options keep it: ``{"kind":
    "equal", "codes": [...]}``, or ``{"kind": "share" | "count", "values":
    {code: number}}``."""
    try:
        found = json.loads(text) if isinstance(text, str) else dict(text or {})
    except json.JSONDecodeError:
        found = {}
    if not isinstance(found, dict) or found.get("kind") not in ("equal", "share", "count"):
        raise ExpectedProblem("kind", "Say what you expect: equal shares, your own shares or your "
                                      "own counts.")
    return found


def _typed(value) -> float:
    """A number as it was typed: with a decimal point or a decimal comma."""
    return float(str(value).strip().replace(",", "."))


def settled_expected(expected) -> str:
    """The expected values as they are kept with a result: the same JSON
    whatever the notation they were typed in; a text that says nothing yet
    stays as it is."""
    try:
        found = read_expected(expected)
        if found["kind"] == "equal":
            kept = {"kind": "equal", "codes": sorted(map(str, found.get("codes") or ()),
                                                     key=_code_order)}
        else:
            values = {str(code): _typed(value) for code, value in (found.get("values") or {}).items()
                      if str(value).strip()}
            kept = {"kind": found["kind"],
                    "values": {code: values[code] for code in sorted(values, key=_code_order)}}
    except (ValueError, TypeError):
        return expected if isinstance(expected, str) else json.dumps(expected, ensure_ascii=False)
    return json.dumps(kept, ensure_ascii=False)


def expected_shares(expected, observed: dict[str, int]) -> tuple[dict[str, float], list[str]]:
    """({code: expected share}, notes) after every check: nothing is guessed,
    and only a rounding of the shares is put right."""
    expected, n = read_expected(expected), sum(observed.values())
    if expected["kind"] == "equal":
        codes = [str(code) for code in expected.get("codes") or ()]
        values = dict.fromkeys(codes, 1.0)
    else:
        values = {}
        for code, value in (expected.get("values") or {}).items():
            if not str(value).strip():
                continue                    # an empty field is no value
            try:
                values[str(code)] = _typed(value)
            except (TypeError, ValueError):
                raise ExpectedProblem("number", f"The expected value of “{code}” is not a number.",
                                      code=str(code)) from None
    bad = [code for code, value in values.items() if not math.isfinite(value) or value < 0]
    if bad:
        raise ExpectedProblem("negative", f"The expected value of “{bad[0]}” must be 0 or more.",
                              code=bad[0])
    unexpected = [code for code, count in observed.items() if count and not values.get(code)]
    if unexpected:
        raise ExpectedProblem(
            "missing", f"“{unexpected[0]}” occurs in the data and has no expected value. A category "
            "that is there cannot be expected never to occur.", code=unexpected[0])
    values = {code: value for code, value in values.items() if value > 0}
    if len(values) < 2:
        raise ExpectedProblem("two", "At least two categories with an expected value are required.")
    if len(values) > MAX_CATEGORIES:
        raise ExpectedProblem("many", f"At most {MAX_CATEGORIES} categories are supported.",
                              most=MAX_CATEGORIES)
    total, notes = sum(values.values()), []
    if expected["kind"] == "share":
        whole = 1 if abs(total - 1) <= SHARE_OFF * 2 else 100
        if abs(total - whole) > SHARE_OFF * whole:
            raise ExpectedProblem("sum", f"The expected shares add up to {_number(round(total, 4))}; "
                                  "they must add up to 100 (percent) or to 1.",
                                  total=_number(round(total, 4)))
        if abs(total - whole) > 1e-9 * whole:
            notes.append(f"The expected shares add up to {_number(round(total, 4))} and were scaled "
                         f"to {whole}.")
    elif expected["kind"] == "count" and abs(total - n) > SHARE_OFF * n:
        raise ExpectedProblem("count", f"The expected counts add up to {_number(round(total, 4))}, "
                              f"and there are {n} values. Enter counts for this sample, or enter "
                              "shares.", total=_number(round(total, 4)), n=n)
    return {code: values[code] / total for code in sorted(values, key=_code_order)}, notes


def monte_carlo_p(chi2: float, shares, n: int, draws: int = MONTE_CARLO, seed: int = SEED) -> float:
    """The share of samples of the expected distribution with a χ² at least as
    large, the observed one counted among them (as R's simulated p)."""
    expected = n * np.asarray(shares)
    drawn = np.random.default_rng(seed).multinomial(n, np.asarray(shares), size=draws)
    found = ((drawn - expected) ** 2 / expected).sum(axis=1)
    return (1 + int((found >= chi2 * (1 - 1e-9)).sum())) / (draws + 1)


def goodness_of_fit(df: pd.DataFrame, variable: str, expected, *, p_value: str = "asymptotic",
                    labels: dict | None = None, confirmed: bool = False):
    """The observed counts of ``variable`` against what the researcher expects."""
    if not confirmed:
        raise ValueError(CONFIRM_INDEPENDENT)
    if p_value not in ("asymptotic", "monte_carlo"):
        raise ValueError("Choose the χ² distribution or the simulation for the p-value.")
    codes = _column(df, variable)
    found = codes[codes != ""].value_counts()
    observed = {str(code): int(count) for code, count in found.items()}
    n = sum(observed.values())
    if n < 5:
        raise ValueError(f"At least five values are required; {variable} has {n}.")
    shares, notes = expected_shares(expected, observed)
    names = categories(df[variable], labels, also=tuple(shares))
    k, counts = len(shares), np.array([observed.get(code, 0) for code in shares], dtype=float)
    chances = np.array(list(shares.values()))
    wanted = n * chances
    chi2, dof = float(((counts - wanted) ** 2 / wanted).sum()), k - 1
    if p_value == "asymptotic":
        p, p_method = float(stats.chi2.sf(chi2, dof)), "Pearson’s χ² distribution"
    else:
        p = monte_carlo_p(chi2, chances, n)
        p_method = (f"simulation of {MONTE_CARLO:,} samples of the expected distribution, seed "
                    f"{SEED}")
    residuals = (counts - wanted) / np.sqrt(wanted * (1 - chances))
    w, limits = math.sqrt(chi2 / n), cohens_w(chi2, dof, n)
    quantities = [
        Quantity("n", "N", n, integer=True), Quantity("chi2", "χ²", chi2, p=p, p_method=p_method),
        Quantity("df", "Degrees of freedom", dof, integer=True),
        Quantity("w", "Cohen’s w", w, ci_level=LEVEL if limits else None,
                 ci_low=limits and limits[0], ci_high=limits and limits[1],
                 ci_method="non-central χ² distribution",
                 note="" if limits else "χ² is too small for an interval")]
    rows = []
    for code, count, want, chance, residual in zip(shares, counts, wanted, chances, residuals):
        share = _share(f"share:{code}", f"“{names[code]}”, %", int(count), n)
        quantities.append(share)
        rows.append((names[code], str(int(count)), f"{want:.1f}", f"{share.value:.1f}",
                     _pair((share.ci_low, share.ci_high)), f"{100 * chance:.1f}", f"{residual:.2f}"))
    rows.append(("Total", str(n), f"{n:.1f}", "100.0", "—", "100.0", "—"))
    tables = [
        Table(f"{variable}: observed and expected",
              ("Category", "Observed, n", "Expected, n", "Observed, %", "Individual 95% CI", "Expected, %",
               "Adjusted residual"), tuple(rows)),
        Table("Chi-square test of goodness of fit", ("χ²", "df", "p", "Cohen’s w", "95% CI of w"),
              ((f"{chi2:.2f}", str(dof), _p_cell(p), f"{w:.2f}", _pair(limits, digits=2)),))]
    kind = read_expected(expected)["kind"]
    notes = [{"equal": f"Expected: the same share for each of the {k} categories, as the researcher "
                       "chose.",
              "share": "Expected: the shares that the researcher entered.",
              "count": "Expected: the counts that the researcher entered."}[kind], *notes,
             "The test asks whether the whole distribution differs from the expected one. An "
             "adjusted residual beyond ±2 shows a category that stands out; it is no test of its "
             "own."]
    small, tiny = int((wanted < 5).sum()), bool((wanted < 1).any())
    if small and p_value == "asymptotic":
        notes.append(f"{small} of {k} expected counts are below 5"
                     + (" and at least one is below 1" if tiny else "")
                     + ". The χ² distribution is then a poor approximation: choose the simulated "
                     "p-value.")
    if limits is None:
        notes.append("Cohen’s w has no interval: χ² is smaller than chance alone would make it in 39 of 40 "
                     "samples of the expected distribution.")
    missing = len(df) - n
    if missing:
        notes.append(f"Left out because {variable} is missing: n = {missing}.")
    return StructuredResult(
        "goodness_of_fit", f"Goodness of fit: {variable}",
        {"n_total": int(len(df)), "n_used": n, "n_missing": missing},
        {"variable": variable, "expected": json.loads(settled_expected(expected)),
         "p_value": p_value,
         "codes": list(shares), "categories": [names[code] for code in shares],
         "observed": [int(c) for c in counts],
         "expected_counts": [float(x) for x in wanted], "level": LEVEL, "p_method": p_method,
         **({"seed": SEED, "resamples": MONTE_CARLO} if p_value == "monte_carlo" else {})},
        tuple(quantities), warnings=tuple(notes), tables=tuple(tables), provenance=_provenance())


# ------------------------------------------------------------------- in words
NOT_SHOWN = ("The test is not significant at .05. This does not show that there is no difference: the "
             "interval says which differences the data allow.")


def sentences(result) -> list[str]:
    """The result in words, for the report and the page."""
    from correlation_reporting import apa_p_value

    q, i = result.quantity, result.inputs
    interval = lambda x: f"95% CI {_pair((x.ci_low, x.ci_high))}"  # noqa: E731
    if result.method_id == "one_proportion":
        name, share = i["category_name"], q("share")
        found = [f"{q('count').value} of {q('n').value} people ({share.value:.1f}%, {interval(share)}) "
                 f"have “{name}”."]
        gap = q("difference")
        if gap is not None:
            found.append(f"Exact binomial test, {SIDED[i['alternative']]}, against "
                         f"{_number(i['reference'])}%: {apa_p_value(gap.p)}. Difference = "
                         f"{gap.value:.1f} percentage points, {interval(gap)}.")
            found.append(NOT_SHOWN if gap.p >= 0.05 else
                         f"At the .05 level the share of “{name}” is "
                         f"{'higher' if gap.value > 0 else 'lower'} than {_number(i['reference'])}%.")
        return found
    if result.method_id == "two_proportions":
        name, (first, second) = i["category_name"], i["groups"]
        a, b, gap = q("share:0"), q("share:1"), q("difference")
        test = q("z") if i["test"] == "z" else gap
        said = f"z = {test.value:.2f}, " if i["test"] == "z" else ""
        kind = "z test" if i["test"] == "z" else "Fisher’s exact test"
        # A sentence that ends with a name of the researcher's stands alone.
        return [f"“{name}”: {a.value:.1f}% in {first} and {b.value:.1f}% in {second}.",
                f"Difference = {gap.value:.1f} percentage points, {interval(gap)}.",
                f"{kind}, {SIDED[i['alternative']]}: {said}{apa_p_value(test.p)}.",
                *([NOT_SHOWN] if test.p >= 0.05 else [
                    f"At the .05 level “{name}” is {'more' if gap.value > 0 else 'less'} frequent in "
                    f"{first} than in {second}.", "This does not show why."])]
    if result.method_id == "mcnemar":
        name, change = i["category_name"], q("change")
        found = [f"“{name}”: {q('before').value:.1f}% in {i['before']} and {q('after').value:.1f}% in "
                 f"{i['after']} for the same {q('n').value} people.",
                 f"Change = {change.value:.1f} percentage points, {interval(change)}.",
                 f"Changed to “{name}”: n = {q('gained').value}; changed from it: n = "
                 f"{q('lost').value}."]
        if change.p is None:
            return [*found, "Nobody changed, so there is nothing to test."]
        chi2 = q("chi2")
        found.append(f"McNemar’s test ({MCNEMAR[i['test']]}), {SIDED[i['alternative']]}: "
                     + (f"χ²(1) = {chi2.value:.2f}, " if chi2 is not None else "")
                     + f"{apa_p_value(change.p)}.")
        found.append(NOT_SHOWN if change.p >= 0.05 else
                     f"At the .05 level the share of “{name}” {'rose' if change.value > 0 else 'fell'}. "
                     "A change alone does not show what caused it.")
        return found
    chi2, w = q("chi2"), q("w")
    around = f", 95% CI {_pair((w.ci_low, w.ci_high), digits=2)}" if w.has_ci else ""
    return [f"Chi-square test of goodness of fit for {i['variable']}: χ²({q('df').value}, N = "
            f"{q('n').value}) = {chi2.value:.2f}, {apa_p_value(chi2.p)}, Cohen’s w = "
            f"{w.value:.2f}{around}.",
            "At the .05 level the distribution differs from the expected one. The adjusted residuals "
            "show where." if chi2.p < 0.05 else
            "The test is not significant at .05. This does not show that the distribution is the "
            "expected one."]
