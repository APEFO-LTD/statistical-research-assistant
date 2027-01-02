"""Two-way analysis of variance: two categorical variables and their
interaction (docs D55C).

Every person belongs to one category of each of the two variables. The model
has a mean for each combination of them; it is fitted by least squares on the
complete rows, on the design of ``model_design``.

What the researcher decides and the program never does by itself:

* **The sums of squares.** With unequal combinations the two usual kinds answer
  different questions, and with equal ones they agree:

  - *Type II*: each variable after the other one, without the interaction. For
    a question about each variable where no interaction is expected;
  - *Type III*: each variable after the other one *and* the interaction, with
    every combination counting the same (sum-to-zero coding). It compares
    unweighted means, as SPSS does by default.

* **Which means are compared**: the categories of one variable averaged over the
  other (all alike, or as they occur in the data), or within each category of
  the other (simple effects), or none.

There is no Type I, whose answer depends on the order in which the variables
were chosen. Effect sizes are partial η² with the interval of its value in the
population, λ / (λ + N) (Steiger, 2004). ``tests/test_factorial_anova.py``
compares with R's ``car`` and ``emmeans``.
"""

from __future__ import annotations

from itertools import combinations
import math

import numpy as np
import pandas as pd

from effect_intervals import NOTES, eta_squared
from lazy_module import OnFirstUse
import model_design as md
from multiple_comparisons import INDIVIDUAL, family
from proportions import LEVEL
from response_sets import group_labels
from stat_results import Quantity, StructuredResult, Table, _provenance

stats = OnFirstUse("scipy.stats")

TYPES = ("II", "III")
COMPARISONS = ("none", "marginal", "simple")
MAX_CATEGORIES = 6


# ------------------------------------------------------------- the calculation
def _residual(matrix: np.ndarray, y: np.ndarray) -> float:
    fitted = matrix @ np.linalg.lstsq(matrix, y, rcond=None)[0]
    return float(((y - fitted) ** 2).sum())


def _sum_coded(design: md.Design, name: str) -> np.ndarray:
    """Columns that add up to zero over the categories."""
    order = list(design.labels[name])
    places = design.frame[name].map({code: k for k, code in enumerate(order)}).to_numpy()
    return np.vstack([np.eye(len(order) - 1), -np.ones(len(order) - 1)])[places]


def sums_of_squares(design: md.Design, y: np.ndarray, a: str, b: str, kind: str
                    ) -> tuple[tuple[float, float, float], float, int]:
    """((of a, of b, of the interaction), of the residuals, their df)."""
    one = np.ones((len(y), 1))
    first, second = _sum_coded(design, a), _sum_coded(design, b)
    both = (first[:, :, None] * second[:, None, :]).reshape(len(y), -1)

    def rest(*parts) -> float:
        return _residual(np.hstack([one, *parts]), y)

    full, main = rest(first, second, both), rest(first, second)
    found = (rest(second) - main, rest(first) - main) if kind == "II" else \
        (rest(second, both) - full, rest(first, both) - full)
    df = len(y) - len(design.labels[a]) * len(design.labels[b])
    return tuple(max(0.0, x) for x in (*found, main - full)), full, df


# ---------------------------------------------------------------- the analysis
def analyze(df: pd.DataFrame, outcome: str, a: str, b: str, *, squares: str, compare: str = "none",
            focus: str | None = None, weights: str = "", adjust: str = "holm",
            labels: dict | None = None, confirmed: bool = False) -> StructuredResult:
    """``outcome`` by the categories of ``a`` and ``b``. ``squares``: "II" or
    "III"; ``compare``: which means of ``focus``; ``weights``: how the other
    variable is averaged; ``labels``: {variable: {code: label}}."""
    if not confirmed:
        raise ValueError("Confirm that every person is in one combination of the two variables, that the "
                         "observations are independent, and that you reviewed the distributions and spreads.")
    if squares not in TYPES:
        raise ValueError("Choose Type II or Type III sums of squares.")
    if compare not in COMPARISONS:
        raise ValueError("Choose which means are compared.")
    if compare != "none" and focus not in (a, b):
        raise ValueError("Choose the variable whose categories are compared.")
    if compare == "marginal" and weights not in md.WEIGHTS:
        raise ValueError("Choose how the categories of the other variable are averaged.")
    values = md.numbers(df, outcome)
    values.name, labels = outcome, labels or {}
    design = _design(df, values, a, b, labels)
    y = design.frame[""].to_numpy(dtype=float)
    if np.unique(y).size < 3:
        raise ValueError(f"{outcome} needs at least three different values.")
    cells = {(i, j): y[((design.frame[a] == i) & (design.frame[b] == j)).to_numpy()]
             for i in design.labels[a] for j in design.labels[b]}
    if min(map(len, cells.values())) < 2:
        raise ValueError("Every combination of the two variables needs at least two people.")
    found, error, df_error = sums_of_squares(design, y, a, b, squares)
    if error <= 1e-12 * float(((y - y.mean()) ** 2).sum()):
        raise ValueError("The values do not vary within the combinations.")
    mean_square, n, both = error / df_error, design.n, f"{a} × {b}"
    k1, k2 = len(design.labels[a]) - 1, len(design.labels[b]) - 1
    quantities, rows, no_interval = [Quantity("n", "N", n, integer=True)], [], False
    for name, square, df1 in zip((a, b, both), found, (k1, k2, k1 * k2)):
        f = square / df1 / mean_square
        chance, eta = float(stats.f.sf(f, df1, df_error)), square / (square + error)
        limits = eta_squared(f, df1, df_error, n)
        low, high = limits or (None, None)
        no_interval |= limits is None
        quantities += [
            Quantity(f"f:{name}", f"{name}: F({df1}, {df_error})", f, p=chance,
                     p_method="F test, Type II sums of squares" if squares == "II" else
                     "F test, Type III sums of squares"),
            Quantity(f"eta:{name}", f"Partial η² of {name}", eta, ci_low=low, ci_high=high,
                     ci_level=LEVEL if limits else None,
                     ci_method="Non-central F distribution" if limits else "")]
        rows.append((name, _number(square), str(df1), _number(square / df1), f"{f:.2f}", _p(chance),
                     _share(eta), f"[{_share(low)}, {_share(high)}]" if limits else "—"))
    rows.append(("Within the combinations", _number(error), str(df_error), _number(mean_square),
                 "—", "—", "—", "—"))
    levene = stats.f_oneway(*(np.abs(cell - np.median(cell)) for cell in cells.values()))
    spread = float(levene.pvalue) if math.isfinite(levene.pvalue) else None
    tables = [
        Table(f"Two-way ANOVA of {outcome}, Type {squares} sums of squares",
              ("Effect", "Sum of squares", "df", "Mean square", "F", "p", "Partial η²",
               "95% CI of partial η²"), tuple(rows)),
        Table(f"{outcome} by {a} and {b}", (a, b, "n", "M", "SD"), tuple(
            (design.labels[a][i], design.labels[b][j], str(len(cell)), f"{cell.mean():.2f}",
             f"{cell.std(ddof=1):.2f}") for (i, j), cell in cells.items()))]
    named, used = [], ""
    if compare != "none":
        more, made, named, used = _compared(design, cells, mean_square, df_error, a, b, focus, compare,
                                            weights, adjust, outcome)
        quantities += more
        tables += made
    diagnostics = () if spread is None else (Quantity(
        "levene", "Levene’s test (medians)", float(levene.statistic), p=spread, p_method="F test"),)
    return StructuredResult(
        "factorial", f"Two-way ANOVA: {outcome} by {a} and {b}",
        {"n_total": design.n_total, "n_used": n, "n_missing": design.n_total - n},
        {"outcome": outcome, "a": a, "b": b, "squares": squares, "compare": compare,
         "focus": focus if compare != "none" else "", "weights": weights if compare == "marginal" else "",
         "adjust": used, "pairs": named,
         "codes": {name: list(design.labels[name]) for name in (a, b)},
         "cells": [[design.labels[a][i], design.labels[b][j], len(cell), float(cell.mean()),
                    float(cell.std(ddof=1))] for (i, j), cell in cells.items()],
         "mean_square": mean_square, "df_error": df_error},
        tuple(quantities), diagnostics,
        _notes(design, cells, b if focus == a else a, squares, compare, weights, spread, no_interval),
        tuple(tables), _provenance())


def _design(df, values, a: str, b: str, labels: dict) -> md.Design:
    # The reference categories name the columns only: no result depends on them.
    whole = {name: md.codes(df, name) for name in (a, b)}
    rows = values.notna() & whole[a].notna() & whole[b].notna()
    first = {}
    for name in (a, b):
        there = group_labels(df[name][rows], labels.get(name))
        if len(there) > MAX_CATEGORIES:
            raise ValueError(f"{name} has {len(there)} categories; at most {MAX_CATEGORIES} are "
                             "supported here.")
        first[name] = next(iter(there), "")
    met = set(zip(whole[a][rows], whole[b][rows]))
    sizes = [len({pair[place] for pair in met}) for place in (0, 1)]
    if min(sizes, default=0) >= 2 and len(met) < sizes[0] * sizes[1]:
        raise ValueError(f"Some combination of {a} and {b} has nobody in it, so the interaction and the "
                         "means cannot be estimated. Join categories, or compare one variable at a "
                         "time.")
    return md.build(df, values, (), (a, b), references=first, product=(a, b), labels=labels)


def _compared(design, cells, mean_square, df_error, a, b, focus, compare, weights, method, outcome):
    """The means of ``focus`` and the differences between them, from the means
    of the combinations; every difference shown belongs to one family. With
    them the names of each pair and where it is compared, and the adjustment
    used."""
    other = b if focus == a else a
    labels, others = design.labels[focus], design.labels[other]
    cell = {(i, j): cells[(i, j) if focus == a else (j, i)] for i in labels for j in others}
    if compare == "simple":
        places = [(f"{other} = {others[j]}", {j: 1.0}) for j in others]
    elif weights == "equal":
        places = [("", {j: 1 / len(others) for j in others})]
    else:
        places = [("", {j: design.counts[other][j] / design.n for j in others})]
    t = float(stats.t.ppf(0.5 + LEVEL / 2, df_error))
    quantities, means, pairs = [], [], []
    for number, (words, share) in enumerate(places):
        told = f" ({words})" if words else ""
        value = {i: sum(w * float(cell[i, j].mean()) for j, w in share.items()) for i in labels}
        spread = {i: mean_square * sum(w * w / len(cell[i, j]) for j, w in share.items()) for i in labels}
        for i in labels:
            half = t * math.sqrt(spread[i])
            quantities.append(Quantity(
                f"mean:{number}:{i}", f"Estimated mean of {outcome} in “{labels[i]}”{told}", value[i],
                ci_low=value[i] - half, ci_high=value[i] + half, ci_level=LEVEL,
                ci_method="t distribution"))
            means.append((words, labels[i], f"{value[i]:.2f}", f"{math.sqrt(spread[i]):.2f}",
                          f"[{value[i] - half:.2f}, {value[i] + half:.2f}]"))
        pairs += [(number, words, told, i, j, value[i] - value[j], math.sqrt(spread[i] + spread[j]))
                  for i, j in combinations(labels, 2)]
    chances = [2 * float(stats.t.sf(abs(gap / se), df_error)) for *_, gap, se in pairs]
    adjusted, method, heads = family(chances, method)
    lines = []
    for (number, words, told, i, j, gap, se), raw, corrected in zip(pairs, chances, adjusted):
        low, high = gap - t * se, gap + t * se
        quantities.append(Quantity(
            f"pair:{number}:{i}:{j}", f"Difference “{labels[i]}” − “{labels[j]}”{told}", gap, ci_low=low,
            ci_high=high, ci_level=LEVEL, ci_method="t distribution", p=corrected,
            p_method="t test with the spread within the combinations", **({
                "adjustment": method, "p_unadjusted": raw, "p_adjusted": corrected} if method else {})))
        lines.append((words, f"{labels[i]} − {labels[j]}", f"{gap:.2f}", f"{se:.2f}",
                      f"[{low:.2f}, {high:.2f}]", *(_p(raw), _p(corrected))[:len(heads)]))
    first = 0 if compare == "simple" else 1         # one situation needs no column of its own
    return quantities, [
        Table(f"Estimated means of {outcome} by {focus}",
              ("Where", "Category", "Estimated mean", "SE", "Individual 95% CI")[first:],
              tuple(row[first:] for row in means)),
        Table(f"Differences of {outcome} between the categories of {focus}",
              ("Where", "Categories", "Difference", "SE", "Individual 95% CI" if method else "95% CI",
               *heads)[first:], tuple(row[first:] for row in lines))], [
        [labels[i], labels[j], words] for _, words, _, i, j, *_ in pairs], method


def _notes(design, cells, other, squares, compare, weights, levene, no_interval) -> tuple[str, ...]:
    sizes, notes = sorted(map(len, cells.values())), []
    if sizes[0] == sizes[-1]:
        notes.append("Every combination has the same number of people, so Type II and Type III sums of "
                     "squares give the same result.")
    elif squares == "II":
        notes.append("Type II sums of squares test each variable after the other one, as if there were no "
                     "interaction.")
    else:
        notes.append("Type III sums of squares test each variable after the other one and the interaction; "
                     "every combination counts the same, however many people are in it.")
    notes.append("With an interaction the difference between the categories of one variable depends on the "
                 "other: look at the means of the combinations before writing about one variable alone.")
    if design.n_total > design.n:
        notes.append(f"Rows left out because a value of the model is missing: {design.n_total - design.n} "
                     f"of {design.n_total}.")
    if sizes[0] < 5:
        notes.append(f"The smallest combination has n = {sizes[0]}: its mean is very uncertain.")
    if sizes[-1] > 2 * sizes[0]:
        notes.append(f"Smallest combination: n = {sizes[0]}; largest: n = {sizes[-1]}. With such unequal "
                     "combinations, unequal spreads can distort the F tests.")
    if levene is not None and levene < 0.05:
        notes.append("Levene’s test: the spreads of the combinations differ, and the F tests assume equal "
                     "ones.")
    if compare == "marginal":
        notes.append(f"The estimated means average the categories of {other} with the same weight." if
                     weights == "equal" else
                     f"The estimated means average the categories of {other} as often as they occur in the "
                     "data.")
    if compare != "none":
        notes.append("The standard errors use the spread within all combinations together. Intervals: "
                     f"{INDIVIDUAL}.")
    notes.append(NOTES["eta2"])
    if no_interval:
        notes.append("A partial η² without an interval: F is smaller than chance alone would make it in 39 "
                     "of 40 studies without any difference.")
    return tuple(notes)


def sentences(result: StructuredResult) -> list[str]:
    from correlation_reporting import apa_p_value

    i, q = result.inputs, result.quantity
    a, b, outcome = i["a"], i["b"], i["outcome"]
    both = f"{a} × {b}"
    said = [f"Two-way ANOVA of {outcome} by {a} and {b}, Type {i['squares']} sums of squares: N = "
            f"{q('n').value}."]
    for name in (a, b, both):
        f, eta = q(f"f:{name}"), q(f"eta:{name}")
        limits = f", 95% CI [{_share(eta.ci_low)}, {_share(eta.ci_high)}]" if eta.has_ci else ""
        said.append(f"{f.label} = {f.value:.2f}, {apa_p_value(f.p)}, partial η² = {_share(eta.value)}"
                    f"{limits}.")
    said.append(f"The interaction is significant at .05: how {outcome} differs by {a} depends on {b}."
                if q(f"f:{both}").p < 0.05 else
                "The interaction is not significant at .05. This does not show that there is none.")
    if i["compare"] != "none":
        pairs = [one for one in result.quantities if one.key.startswith("pair:")]
        differ = []
        for one, (first, second, words) in zip(pairs, i["pairs"]):
            if one.p >= 0.05:
                continue
            where = f" ({words})" if words else ""
            differ.append(
                f"At the .05 level the mean of {outcome} is {'higher' if one.value > 0 else 'lower'} in "
                f"“{first}” than in “{second}”{where}: difference = {one.value:.2f}, 95% CI "
                f"[{one.ci_low:.2f}, {one.ci_high:.2f}], {apa_p_value(one.p)}"
                f"{'' if one.adjustment in ('', 'none') else ' (adjusted)'}.")
        said += differ or [f"No two categories of {i['focus']} differ significantly at the .05 level. This "
                           "does not show that they are the same."]
    return said


def _p(value: float) -> str:
    from decimals import p_value

    return "< .001" if value < 0.001 else p_value(value).replace("0.", ".", 1)


def _share(value: float) -> str:
    text = f"{value:.2f}"
    return text.replace("0.", ".", 1) if abs(value) < 1 else text


def _number(value: float) -> str:
    return f"{value:.2f}" if value < 1e6 else f"{value:.4g}"
