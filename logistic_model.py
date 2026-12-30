"""Binary logistic regression with categorical predictors (docs D55C).

``logit P(event) = b0 + Σ b·x (quantitative) + Σ 0/1 columns (categorical) +
one product`` by maximum likelihood on the complete rows. The method
``logistic`` for quantitative predictors alone stays as it is
(``logistic_analysis``).

What the researcher decides and the program never does by itself: which of the
two categories of the outcome is the event, the reference category of every
categorical predictor, how categories are averaged in adjusted percentages, and
which predictors are in the model. There is no stepwise selection.

* **Coefficients**: b with Wald's z, and the odds ratio with its Wald interval
  (the interval of b, exponentiated).
* **Predictors**: each predictor, and the product, as a whole by a likelihood
  ratio test: twice the difference of the log likelihoods with and without its
  columns. A predictor that is part of the product is tested together with it,
  because beside its product it has no meaning of its own.
* **Separation**: before the model is fitted a linear programme looks for a
  combination of predictors that splits events from non-events (Konis, 2007).
  If there is one, at least one odds ratio is infinite and maximum likelihood
  gives no estimate; the analysis stops and names the predictors. Where the
  outcomes are almost separated it says which odds ratios the data hardly
  determine (:func:`unsettled`).
* **Zero**: beside a product, the odds ratio of a predictor holds where the
  other one is 0. If nobody has that value, the result says so; the researcher
  can have the quantitative predictors of the product mean-centred.
* **Collinearity**: the generalized variance inflation factor (Fox & Monette,
  1992) of each term, and its value for one column, GVIF^(1/(2·df)).
* **Adjusted percentages** of one categorical predictor, on request: the
  probability of the event for each category with the quantitative predictors at
  their means and the other categories averaged as the researcher chose; from
  the log odds and their covariances, turned back into percentages. Between the
  categories: odds ratios with intervals and adjusted p.

``tests/test_logistic_model.py`` compares with R's ``glm``, ``car`` and
``emmeans``.
"""

from __future__ import annotations

from itertools import combinations, product as every_pair
import math

import numpy as np
import pandas as pd

from lazy_module import OnFirstUse
import model_design as md
from multiple_comparisons import INDIVIDUAL, family
from proportions import LEVEL, Z95
from response_sets import group_labels
from stat_results import Quantity, StructuredResult, Table, _provenance

stats = OnFirstUse("scipy.stats")
optimize = OnFirstUse("scipy.optimize")
special = OnFirstUse("scipy.special")

MAX_COLUMNS = 24
STEPS, TOLERANCE = 100, 1e-12
OVERLAP = 5                     # GVIF^(1/df) from which a predictor is called hard to tell apart
# Standard error of a log odds ratio from which the data hardly determine it: the
# upper limit of its 95% interval is then e^(2 · 1.96 · 2), more than 2500 times the lower.
UNSETTLED = 2.0
FURTHEST = 700.0                # of a log odds ratio: e^709 is the largest number a computer holds


# ------------------------------------------------------------- the calculation
def unsettled(design: md.Design, covariance: np.ndarray) -> list[str]:
    """The odds ratios that these data hardly determine, because the predictors
    almost separate the outcomes (complete separation has no estimate at all).
    Each is looked at where the data are and in a step that they have: for one
    standard deviation, or against the reference category, with the
    quantitative predictors at their means. So the answer does not depend on
    the unit of a predictor or on where its zero is."""
    centred, product = design.matrix.copy(), design.product()
    for term in design.terms:
        if term.kind == "quantitative":
            values = centred[:, term.columns[0]]
            centred[:, term.columns[0]] = (values - design.means[term.name]) / design.spreads[term.name]
    if product:
        parts = {term.name: term.columns for term in design.terms}
        for place, (i, j) in zip(product.columns, every_pair(*(parts[name] for name in product.sources))):
            centred[:, place] = centred[:, i] * centred[:, j]
    turned = np.linalg.lstsq(centred, design.matrix, rcond=None)[0]     # the same model in these columns
    errors = np.sqrt(np.diag(turned @ covariance @ turned.T).clip(0))
    return [name for name, error in zip(design.names[1:], errors[1:]) if error > UNSETTLED]


def separated(matrix: np.ndarray, event: np.ndarray) -> tuple[str, list[int]]:
    """("", []) or ("complete" / "quasi", the columns whose estimate would be
    infinite): whether some combination of the columns splits the outcomes.

    With s = ±1 for event and no event, the data are separated when there is a
    b ≠ 0 with s·(x·b) ≥ 0 for every person; completely, when > 0."""
    signed = np.unique(np.where(event, 1.0, -1.0)[:, None] * matrix /
                       np.maximum(np.abs(matrix).max(axis=0), 1e-300), axis=0)
    width = signed.shape[1]
    box = [(-1, 1)] * width

    def solve(aim, rows, limits):
        return optimize.linprog(aim, A_ub=rows, b_ub=np.zeros(len(rows)), bounds=limits,
                                method="highs")

    found = solve(-signed.sum(axis=0), -signed, box)
    if found.status != 0:
        raise ValueError("The check for separation did not finish; inspect the predictors.")
    if -found.fun < 1e-7:
        return "", []
    # As far as every person can be on the right side at once.
    margin = solve(np.append(np.zeros(width), -1.0),
                   np.column_stack([-signed, np.ones(len(signed))]), [*box, (0, 1)])
    kind = "complete" if margin.status == 0 and -margin.fun > 1e-7 else "quasi"
    infinite = []
    for place in range(width):
        for step in (1.0, -1.0):
            aim = np.zeros(width)
            aim[place] = step
            if abs(solve(aim, -signed, box).fun) > 1e-7:
                infinite.append(place)
                break
    return kind, infinite


def fit(matrix: np.ndarray, event: np.ndarray) -> tuple[np.ndarray, np.ndarray, float, int]:
    """(coefficients, their covariances, log likelihood, steps) by Newton's
    method; raises when it does not converge."""
    y, b = event.astype(float), np.zeros(matrix.shape[1])
    share = y.mean()
    b[0] = math.log(share / (1 - share))
    height = _likelihood(matrix, y, b)

    def curve() -> np.ndarray:
        p = special.expit(matrix @ b)
        return (matrix * (p * (1 - p))[:, None]).T @ matrix

    for step in range(1, STEPS + 1):
        slope = matrix.T @ (y - special.expit(matrix @ b))
        try:
            move = np.linalg.solve(curve(), slope)
        except np.linalg.LinAlgError as error:
            raise ValueError("The model could not be estimated: its predictors determine one "
                             "another.") from error
        size = 1.0
        while size > 1e-6 and _likelihood(matrix, y, b + size * move) < height - 1e-10:
            size /= 2                       # never downhill
        b = b + size * move
        height = _likelihood(matrix, y, b)
        if float(slope @ move) < TOLERANCE:         # twice the gain that was still possible
            return b, np.linalg.inv(curve()), height, step
    raise ValueError(f"Maximum likelihood did not converge in {STEPS} steps.")


def _likelihood(matrix, y, b) -> float:
    line = matrix @ b
    return float(y @ line - np.logaddexp(0.0, line).sum())


def gvif(covariance: np.ndarray, columns) -> float:
    """Generalized variance inflation factor of the ``columns`` (without the
    constant, which is 0) from the covariances of the estimates."""
    inner = covariance[1:, 1:]
    spread = np.sqrt(np.diag(inner))
    related = inner / np.outer(spread, spread)
    mine = [c - 1 for c in columns]
    rest = [c for c in range(len(related)) if c not in mine]
    if not rest:
        return 1.0

    def volume(places) -> float:
        return np.linalg.slogdet(related[np.ix_(places, places)])[1]

    return math.exp(volume(mine) + volume(rest) - np.linalg.slogdet(related)[1])


# ---------------------------------------------------------------- the analysis
def analyze(df: pd.DataFrame, outcome: str, event: str, *, predictors=(), factors=(),
            references: dict | None = None, product=None, compare: str | None = None,
            weights: str = "", adjust: str = "holm", labels: dict | None = None,
            centre: bool = False, confirmed: bool = False) -> StructuredResult:
    """The model of ``event`` against the other category of ``outcome``.
    ``labels``: {variable: {code: label}}; ``centre``: the quantitative
    predictors of the product are mean-centred."""
    if not confirmed:
        raise ValueError("Confirm independent observations, straight relations with the log odds, and that "
                         "the event, the reference categories and the predictors were chosen before you "
                         "saw the result.")
    labels, event = labels or {}, str(event)
    answers = md.codes(df, outcome)
    answers.name = outcome
    names = group_labels(df[outcome], labels.get(outcome))
    if len(names) != 2:
        raise ValueError(f"The outcome needs exactly two categories; {outcome} has {len(names)}. "
                         "Recode it first.")
    if event not in names:
        raise ValueError(f"Choose which category of {outcome} is the event.")
    design = md.build(df, answers, predictors, factors, references=references or {},
                      product=product, labels=labels, centre=centre)
    if compare and compare not in design.labels:
        raise ValueError(f"{compare} is no category variable of the model.")
    product_of = design.product()
    averaged = bool(compare) and any(        # neither compared nor the one they are compared within
        name != compare and not (product_of and {name, compare} <= set(product_of.sources))
        for name in design.labels)
    if averaged and weights not in md.WEIGHTS:
        raise ValueError("Choose how the other category variables are averaged.")
    y = (design.frame[""] == event).to_numpy()
    n, width, events = design.n, design.matrix.shape[1] - 1, int(y.sum())
    fewest, needed = min(events, n - events), max(10, 5 * width)
    if width > MAX_COLUMNS:
        raise ValueError(f"The model has {width} columns; at most {MAX_COLUMNS} are supported.")
    if fewest < needed:
        raise ValueError(f"Too few people for this model: {fewest} in the smaller category of the "
                         f"outcome, and {width} columns need at least {needed}. Leave out predictors "
                         "or join categories.")
    kind, infinite = separated(design.matrix, y)
    if kind:
        said = ", ".join(design.names[c] for c in infinite if c) or design.names[0]
        raise ValueError(
            ("Complete separation: " if kind == "complete" else "Quasi-complete separation: ") +
            "predictors split the people with the event from those without it, and these odds ratios "
            f"have no finite estimate: {said}. Join categories or leave a predictor out; a penalized "
            "model needs another program.")
    b, covariance, height, steps = fit(design.matrix, y)
    loose = unsettled(design, covariance)
    share = events / n
    empty = n * (share * math.log(share) + (1 - share) * math.log(1 - share))
    chi2 = 2 * (height - empty)
    ranks = stats.rankdata(special.expit(design.matrix @ b))
    auc = float((ranks[y].sum() - events * (events + 1) / 2) / (events * (n - events)))
    quantities = [
        Quantity("n", "N", n, integer=True),
        Quantity("events", f"People with “{names[event]}”", events, integer=True),
        Quantity("chi2", "All predictors together: χ²", chi2, p=float(stats.chi2.sf(chi2, width)),
                 p_method=f"Likelihood ratio test with {width} df")]
    # After what is read first, the odds ratios.
    beyond = []
    whole = [Quantity("df", "Degrees of freedom", width, integer=True),
             Quantity("mcfadden", "McFadden R²", 1 - height / empty),
             Quantity("auc", "AUC in this sample", auc),
             Quantity("aic", "AIC", 2 * (width + 1) - 2 * height, digits=1)]
    rows = []
    for place, title in enumerate(design.names):
        value, se = float(b[place]), math.sqrt(covariance[place, place])
        low, high, chance = value - Z95 * se, value + Z95 * se, 2 * float(stats.norm.sf(abs(value / se)))
        rows.append([title, f"{value:.2f}", f"{se:.2f}", f"{value / se:.2f}", _p(chance)])
        if place:
            quantities.append(_odds(f"or:{title}", f"Odds ratio of {title}", value, se, p=chance,
                                    note=f"b = {value:.4f}, SE = {se:.4f}"))
            rows[-1] += _odds_cells(quantities[-1])
            if not quantities[-1].ok:
                beyond.append(title)
        else:
            whole.insert(0, Quantity("constant", "Constant (b)", value, note=f"SE = {se:.4f}",
                                     ci_low=low, ci_high=high, ci_level=LEVEL,
                                     ci_method="Wald interval of b", p=chance, p_method="Wald z test"))
            rows[-1] += ["—", "—"]
    tables = [Table(f"Odds ratios of “{names[event]}” in {outcome}",
                    ("Predictor", "b", "SE", "z", "p", "Odds ratio", "95% CI of the odds ratio"),
                    tuple(map(tuple, rows)))]
    tests, table, overlapping = _terms(design, y, height, covariance)
    quantities += tests
    tables.append(table)
    if design.references:
        tables.append(Table("Reference categories",
                            ("Variable", "Reference category", "Categories (n)"),
                            tuple((name, design.labels[name][code], _counted(design, name))
                                  for name, code in design.references.items())))
    named, used = [], ""
    if compare:
        more, made, named, used = _compared(design, compare, weights or "equal", b, covariance,
                                            adjust, names[event])
        quantities += more
        tables += made
    tables.append(Table("The model as a whole", (
        "N", f"“{names[event]}”, n", "χ²", "df", "p", "McFadden R²", "AUC in this sample",
        "Steps to convergence"), ((str(n), str(events), f"{chi2:.2f}", str(width),
                                   _p(float(stats.chi2.sf(chi2, width))), _share(1 - height / empty),
                                   _share(auc), str(steps)),)))
    return StructuredResult(
        "logistic_model", f"Logistic regression: “{names[event]}” in {outcome}",
        {"n_total": design.n_total, "n_used": n, "n_missing": design.n_total - n},
        {"outcome": outcome, "event": event, "event_name": names[event],
         "predictors": list(predictors), "factors": list(factors),
         "references": dict(design.references), "columns": [list(c) for c in design.columns],
         "codes": {name: list(known) for name, known in design.labels.items()},
         "product": list(product or ()), "compare": compare or "",
         "weights": weights if averaged else "", "adjust": used,
         "pairs": named, "unsettled": loose, "beyond": beyond,
         "centred": dict(design.centred)},
        (*quantities, *whole), (),
        (*_loose_said(loose), *_beyond_said(beyond), *_notes(
            design, names[event], fewest, width, overlapping, compare, averaged, weights)),
        tuple(tables), _provenance())


def _counted(design: md.Design, name: str) -> str:
    return ", ".join(f"{label} ({design.counts[name][code]})"
                     for code, label in design.labels[name].items())


def _terms(design: md.Design, y, height: float, covariance):
    """Each predictor as a whole: likelihood ratio test and GVIF; and the names
    of those that overlap strongly with the others."""
    product, quantities, rows, overlapping = design.product(), [], [], []
    share = y.mean()
    alone = float(len(y) * (share * math.log(share) + (1 - share) * math.log(1 - share)))
    for term in design.terms:
        out, name = list(term.columns), term.name
        inside = product is not None and (term.kind == "product" or term.name in product.sources)
        if inside and term.kind != "product":
            out, name = [*out, *product.columns], f"{term.name} and its product"
        kept = [c for c in range(design.matrix.shape[1]) if c not in out]
        without = fit(design.matrix[:, kept], y)[2] if len(kept) > 1 else alone
        chi2 = max(0.0, 2 * (height - without))
        chance = float(stats.chi2.sf(chi2, len(out)))
        inflation = gvif(covariance, term.columns)
        one = inflation ** (1 / (2 * len(term.columns)))
        if one ** 2 > OVERLAP and not inside:       # a product overlaps with its parts by its nature
            overlapping.append(term.name)
        quantities += [Quantity(f"lr:{term.name}", f"{name}: χ²", chi2, p=chance,
                                p_method=f"Likelihood ratio test with {len(out)} df"),
                       Quantity(f"df:{term.name}", f"{name}: df", len(out), integer=True),
                       Quantity(f"gvif:{term.name}", f"GVIF of {term.name}", inflation)]
        rows.append((name, str(len(out)), f"{chi2:.2f}", _p(chance), f"{inflation:.2f}", f"{one:.2f}"))
    return quantities, Table("Each predictor as a whole (likelihood ratio tests)",
                             ("Predictor", "df", "χ²", "p", "GVIF", "GVIF^(1/(2·df))"),
                             tuple(rows)), overlapping


def _compared(design: md.Design, focus: str, weights: str, b, covariance, method: str, event: str):
    """Adjusted percentages of the categories of ``focus`` and the odds ratios
    between them; all pairs of all situations are one family. With them the
    names of each pair and where it is compared, and the adjustment used."""
    quantities, shares, pairs, labels = [], [], [], design.labels[focus]
    places = md.situations(design, focus)
    for number, where in enumerate(places):
        rows, told = md.grid(design, focus, weights, where), f" ({where.words})" if where.words else ""
        for code, line in rows.items():
            middle, half = float(line @ b), Z95 * math.sqrt(line @ covariance @ line)
            share, low, high = (100 * float(special.expit(middle + step * half)) for step in (0, -1, 1))
            quantities.append(Quantity(
                f"share:{number}:{code}", f"“{event}” in “{labels[code]}”, adjusted %{told}", share,
                ci_low=low, ci_high=high, ci_level=LEVEL,
                ci_method="Wald interval of the log odds, as percentages", digits=1))
            shares.append((where.words, labels[code], f"{share:.1f}", f"[{low:.1f}, {high:.1f}]"))
        for one, two in combinations(labels, 2):
            line = rows[one] - rows[two]
            pairs.append((number, where.words, told, one, two, float(line @ b),
                          math.sqrt(line @ covariance @ line)))
    chances = [2 * float(stats.norm.sf(abs(estimate / se))) for *_, estimate, se in pairs]
    adjusted, method, heads = family(chances, method)
    lines = []
    for (number, words, told, one, two, estimate, se), raw, corrected in zip(pairs, chances, adjusted):
        quantities.append(_odds(
            f"pair:{number}:{one}:{two}", f"Odds ratio “{labels[one]}” / “{labels[two]}”{told}", estimate,
            se, p=corrected, **({"adjustment": method, "p_unadjusted": raw, "p_adjusted": corrected}
                                if method else {})))
        lines.append((words, f"{labels[one]} / {labels[two]}", *_odds_cells(quantities[-1]),
                      *(_p(raw), _p(corrected))[:len(heads)]))
    first = 0 if places[0].words else 1             # one situation needs no column of its own
    return quantities, [
        Table(f"Adjusted percentages of “{event}” by {focus}",
              ("Where", "Category", "Adjusted %", "Individual 95% CI")[first:],
              tuple(row[first:] for row in shares)),
        Table(f"Comparison of the categories of {focus}: odds ratios of “{event}”",
              ("Where", "Categories", "Odds ratio", "Individual 95% CI" if method else "95% CI",
               *heads)[first:], tuple(row[first:] for row in lines))], [
        [labels[one], labels[two], words] for _, words, _, one, two, *_ in pairs], method


def _odds(key: str, label: str, b: float, se: float, **more) -> Quantity:
    """An odds ratio with its Wald interval. One that no number can hold is not
    given, and an upper limit that none can hold is left out."""
    low, high = b - Z95 * se, b + Z95 * se
    if abs(b) > FURTHEST:
        return Quantity.missing(key, label, "unavailable", f"b = {b:.4g} is too far from 0 to be turned "
                                                           "into an odds ratio")
    return Quantity(key, label, math.exp(b), ci_low=math.exp(low),
                    ci_high=math.exp(high) if high <= FURTHEST else None, ci_level=LEVEL,
                    ci_method="Wald interval of b, exponentiated", p_method="Wald z test", **more)


def _odds_cells(one: Quantity) -> list[str]:
    if not one.ok:
        return ["—", "—"]
    return [_ratio(one.value), _limits(one)]


def _limits(one: Quantity) -> str:
    return f"[{_ratio(one.ci_low)}, {'∞' if one.ci_high is None else _ratio(one.ci_high)}]"


def _beyond_said(names: list[str]) -> list[str]:
    return [] if not names else [
        f"Too large or too small to be written as a number: the odds ratio of {', '.join(names)}. Give the "
        "predictors a unit and a zero that occur in the data."]


def _loose_said(names: list[str]) -> list[str]:
    """What stands first among the cautions, and in the summary."""
    return [] if not names else [
        f"Hardly determined by these data: {', '.join(names)}. The predictors almost separate the "
        "outcomes there: the upper limit of the 95% interval of the odds ratio is more than 2500 times "
        "the lower one (for a quantitative predictor: per standard deviation, the others at their "
        "means). Do not read these odds ratios as sizes; join categories, or leave a predictor or the "
        "product out."]


def _notes(design, event, fewest, width, overlapping, compare, averaged, weights) -> tuple[str, ...]:
    notes = [f"The event is “{event}”: an odds ratio above 1 goes with more frequent events, below 1 with "
             "rarer ones. An odds ratio is not a ratio of percentages.",
             "Each odds ratio holds the other predictors of the model constant. It is an association and "
             "does not show a cause."]
    if design.n_total > design.n:
        notes.append(f"Rows left out because a value of the model is missing: {design.n_total - design.n} "
                     f"of {design.n_total}.")
    if fewest < 10 * width:
        notes.append(f"People in the smaller category of the outcome for each column of the model: "
                     f"{fewest / width:.1f}. Below 10 the odds ratios can come out too far from 1 and "
                     "their intervals can be unreliable.")
    small = [f"{name} = {label} ({design.counts[name][code]})" for name in design.labels
             for code, label in design.labels[name].items()
             if design.counts[name][code] < md.SMALL_CATEGORY]
    if small:
        notes.append(f"Categories with fewer than {md.SMALL_CATEGORY} people: {', '.join(small)}. Their "
                     "odds ratios are very uncertain.")
    if overlapping:
        notes.append(f"Hard to tell apart from the other predictors: {', '.join(overlapping)} "
                     f"(GVIF^(1/(2·df)) above {math.sqrt(OVERLAP):.2f}). Their odds ratios are uncertain, "
                     "whatever their p-values say.")
    if (product := design.product()) is not None:
        notes.append("With a product, the odds ratio of each of its two predictors holds only where the "
                     "other one is 0 or in its reference category.")
        if design.centred:
            notes.append("Mean-centred before forming products: " + ", ".join(
                f"{name} (mean {mean:.2f})" for name, mean in design.centred.items()) + ".")
        for name, other in (product.sources, product.sources[::-1]):
            if name in design.means and name not in design.centred and not (
                    design.frame[name].min() <= 0 <= design.frame[name].max()):
                notes.append(
                    f"Nobody has {name} = 0: its values run from {design.frame[name].min():g} to "
                    f"{design.frame[name].max():g}. The odds ratios of {other} hold there and describe "
                    f"nobody in these data: mean-centre {name}" + (
                        ", or read the adjusted percentages." if other in design.labels else "."))
    if compare:
        notes.append("Adjusted percentages come from the model" + (
            ", with the quantitative predictors at their means." if design.means else ".") + (
            "" if not averaged else " The other category variables are averaged with every combination "
            "counting the same." if weights == "equal" else " The other category variables are averaged "
            "as often as their combinations occur in the data."))
        notes.append(f"Intervals of the percentages and of their comparisons: {INDIVIDUAL}.")
    notes.append("McFadden R² and the AUC describe this sample; they do not say how well the model "
                 "predicts new people.")
    return tuple(notes)


def _told_alone(result) -> list:
    """The odds ratios, each with its column, that one number describes. Those
    of the two predictors of a product hold at one value of the other only."""
    i, ratios = result.inputs, [one for one in result.quantities if one.key.startswith("or:")]
    return [(one, column) for one, column in zip(ratios, i["columns"])
            if not i["product"] or column[0] not in i["product"] and (column[1] or column[0] in i["predictors"])]


def first_estimates(result, count: int = 6) -> list[int]:
    """The places of the quantities that the page shows beside the summary: the
    first ones, but with a product term the tests instead of the odds ratios
    that no single number describes."""
    keys = [one.key for one in result.quantities]
    if not result.inputs["product"]:
        return list(range(min(count, len(keys))))
    tests = [key for key in keys if key.startswith("lr:")]
    wanted = [*keys[:3], *(one.key for one, _ in _told_alone(result)), *tests[-1:], *tests[:-1]]
    return [keys.index(key) for key in wanted[:count]]


def sentences(result: StructuredResult) -> list[str]:
    from correlation_reporting import apa_p_value

    i, q = result.inputs, result.quantity
    event, chi2 = i["event_name"], q("chi2")
    said = [f"Logistic regression of “{event}” in {i['outcome']}: N = {q('n').value}, people with "
            f"“{event}”: {q('events').value}.",
            f"All predictors together: χ²({q('df').value}) = {chi2.value:.2f}, {apa_p_value(chi2.p)}, "
            f"McFadden R² = {_share(q('mcfadden').value)}."]
    for one in result.quantities:
        if one.key.startswith("lr:"):
            said.append(f"{one.label.removesuffix(': χ²')}: χ²({q('df:' + one.key[3:]).value}) = "
                        f"{one.value:.2f}, {apa_p_value(one.p)}.")
    for one, (variable, category, reference) in _told_alone(result):
        if not one.ok:
            continue
        found = f"{_ratio(one.value)}, 95% CI {_limits(one)}, {apa_p_value(one.p)}."
        said.append(f"{variable}, “{category}” against “{reference}”: odds ratio of “{event}” = {found}"
                    if category else f"{variable}, one unit more: odds ratio of “{event}” = {found}")
    if i["product"]:
        said.append(f"The odds ratios of {i['product'][0]} and {i['product'][1]} depend on one another, so "
                    "no single number describes them.")
    said += _loose_said(i.get("unsettled") or []) + _beyond_said(i.get("beyond") or [])
    if i["compare"]:
        said += _pairs_said(result)
    return said


def _pairs_said(result) -> list[str]:
    """The categories that differ after the adjustment, in words."""
    from correlation_reporting import apa_p_value

    event, focus, said = result.inputs["event_name"], result.inputs["compare"], []
    pairs = [one for one in result.quantities if one.key.startswith("pair:")]
    for one, (a, b, words) in zip(pairs, result.inputs["pairs"]):
        if not one.ok or one.p >= 0.05:
            continue
        where = f" ({words})" if words else ""
        said.append(f"At the .05 level “{event}” is {'more' if one.value > 1 else 'less'} frequent in “{a}” "
                    f"than in “{b}”{where}: odds ratio = {_ratio(one.value)}, 95% CI {_limits(one)}, "
                    f"{apa_p_value(one.p)}"
                    f"{'' if one.adjustment in ('', 'none') else ' (adjusted)'}.")
    return said or [f"No two categories of {focus} differ significantly at the .05 level. This does "
                    "not show that they are the same."]


def _p(value: float) -> str:
    from decimals import p_value

    return "< .001" if value < 0.001 else p_value(value).replace("0.", ".", 1)


def _ratio(value: float) -> str:
    """An odds ratio: two decimals, on the screen as in a report (docs D40). One
    that they would make 0.00 keeps its first digit; a large one has no decimals."""
    from decimals import TWO, at_most, number

    if value >= 1000:
        return f"{value:.0f}" if value < 1e6 else f"{value:.2e}"
    if 0 < value < 1e-5:
        return f"{value:.2e}"
    with at_most(TWO):
        return number(value)


def _share(value: float) -> str:
    text = f"{value:.2f}"
    return text.replace("0.", ".", 1) if abs(value) < 1 else text
