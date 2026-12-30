"""One sample against a value that the researcher names (docs D55).

Three tests that answer three questions. None replaces another by itself:

* **One-sample t test**: is the mean of the population the reference value?
  Quantitative values. Student's t with n − 1 degrees of freedom; the
  interval of the mean difference; Cohen's d with the interval of δ.
* **Wilcoxon signed-rank test**: are the values distributed symmetrically
  around the reference value? It ranks distances from it, so the distances
  must mean something. Values equal to the reference are left out
  (Wilcoxon's own way), equal distances share their mean rank. The p-value is
  exact, also with equal distances: from all 2ⁿ ways to give the observed
  ranks a sign, up to 400 values, and by the normal approximation with the
  correction for ties beyond. Its estimate is the pseudomedian of Hodges and
  Lehmann with the interval of the test turned round.
* **Sign test**: are values above and below the reference value equally
  likely, as they are around a median? It only counts who is above and who is
  below, so an order is enough. Exact binomial p. Its estimate is the median
  with its exact interval from the ordered values. Where many values equal the
  reference, the test can be significant while the median is that very value:
  the sentence says what was tested, more above than below.

The alternative is the researcher's: *different*, *greater* or *less*. The
intervals are two-sided 95 % intervals in every case; with a one-sided test
at .05 the matching interval would be the one of 90 %.

``tests/test_one_sample.py`` compares every number with R and with
calculations from the definitions.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from effect_intervals import rank_biserial_paired, standardized_one
from lazy_module import OnFirstUse
from proportions import clopper_pearson
from stat_results import Quantity, StructuredResult, Table, _provenance
from rounding import tidy
from variable_rules import looks_like_identifier

stats = OnFirstUse("scipy.stats")

METHODS = ("t", "wilcoxon", "sign")
ALTERNATIVES = ("two-sided", "greater", "less")
# How a side is called in a text; "greater" alone says too little.
SIDED = {"two-sided": "two-sided", "greater": "one-sided (greater)", "less": "one-sided (less)"}
LEVEL = 0.95
EXACT_RANKS = 400                   # 2 · 400 · 401 / 2 steps of the exact distribution
WALSH = 5000                        # 12.5 million averages of two values
TITLES = {"t": "One-sample t test", "wilcoxon": "One-sample Wilcoxon signed-rank test",
          "sign": "Sign test"}


# ------------------------------------------------------------ the signed ranks
def signed_rank_shares(ranks) -> np.ndarray:
    """The distribution of the rank sum of the positive values when each rank
    has either sign with the same chance: ``shares[k]`` is that of 2W⁺ = k."""
    doubled = np.rint(2 * np.asarray(ranks, dtype=float)).astype(int)
    shares = np.zeros(int(doubled.sum()) + 1)
    shares[0], reach = 1.0, 0
    for rank in doubled:
        shares[rank:reach + rank + 1] += shares[:reach + 1].copy()
        reach += int(rank)
        shares[:reach + 1] *= 0.5
    return shares


def signed_rank_test(differences, alternative: str = "two-sided") -> tuple[float, float, str]:
    """(W⁺, p, how p was calculated) of non-zero ``differences``."""
    d = np.asarray(differences, dtype=float)
    n = len(d)
    ranks = stats.rankdata(np.abs(d))
    plus = float(ranks[d > 0].sum())
    if n <= EXACT_RANKS:
        shares, at = signed_rank_shares(ranks), int(round(2 * plus))
        below, above = float(shares[:at + 1].sum()), float(shares[at:].sum())
        how = "exact"
    else:
        ties = np.unique(ranks, return_counts=True)[1].astype(float)
        variance = n * (n + 1) * (2 * n + 1) / 24 - float((ties ** 3 - ties).sum()) / 48
        z = (plus - n * (n + 1) / 4) / math.sqrt(variance)
        below, above = float(stats.norm.cdf(z)), float(stats.norm.sf(z))
        how = "asymptotic"
    p = {"less": below, "greater": above, "two-sided": 2 * min(below, above)}[alternative]
    return plus, min(1.0, p), how


def pseudomedian(values) -> tuple[float, tuple[float, float] | None]:
    """The median of all averages of two values (Hodges & Lehmann, 1963), a
    value with itself included, and its 95 % interval; the interval needs
    six values."""
    x = np.sort(np.asarray(values, dtype=float))
    n = len(x)
    row, column = np.triu_indices(n)
    averages = np.sort((x[row] + x[column]) / 2)
    estimate, count = float(np.median(averages)), len(averages)
    if n < 6:
        return estimate, None
    if n <= EXACT_RANKS:
        below = np.cumsum(signed_rank_shares(np.arange(1, n + 1))[::2])
        cut = int(np.searchsorted(below, (1 - LEVEL) / 2, "left"))
    else:
        spread = math.sqrt(n * (n + 1) * (2 * n + 1) / 24)
        cut = math.floor(n * (n + 1) / 4 - float(stats.norm.ppf(0.5 + LEVEL / 2)) * spread)
    cut = max(1, cut)
    return estimate, (float(averages[cut - 1]), float(averages[count - cut]))


# ------------------------------------------------------------------- the median
def median_interval(values) -> tuple[float, float] | None:
    """The exact 95 % interval of the median from the ordered values."""
    x = np.sort(np.asarray(values, dtype=float))
    n = len(x)
    if n < 6:
        return None                     # even the smallest and the largest hold less than 95 %
    cut = max(1, int(stats.binom.ppf((1 - LEVEL) / 2, n, 0.5)))
    return float(x[cut - 1]), float(x[n - cut])


# ---------------------------------------------------------------- the analysis
def _sample(df: pd.DataFrame, variable: str) -> np.ndarray:
    if variable not in df.columns:
        raise ValueError(f"Unknown variable: {variable}")
    if looks_like_identifier(variable):
        raise ValueError("An identifier is not a research measurement.")
    raw = df[variable]
    numeric = pd.to_numeric(raw, errors="coerce")
    if (raw.notna() & numeric.isna()).any():
        raise ValueError(f"{variable} holds text, not numbers.")
    values = numeric.dropna().to_numpy(dtype=float)
    if np.isinf(values).any():
        raise ValueError("Infinite values are not supported.")
    return values


def analyze(df: pd.DataFrame, variable: str, *, method: str, reference: float, scale: str,
            alternative: str = "two-sided", assumptions_confirmed: bool = False):
    """The chosen test of one variable against ``reference``, as a
    :class:`stat_results.StructuredResult`."""
    if method not in METHODS:
        raise ValueError("Choose the one-sample t test, the Wilcoxon signed-rank test or the "
                         "sign test.")
    if alternative not in ALTERNATIVES:
        raise ValueError(f"Unknown alternative: {alternative}")
    reference = float(reference)
    if not math.isfinite(reference):
        raise ValueError("Enter the reference value as a number.")
    if scale not in ("scale", "ordinal"):
        raise ValueError("Confirm an ordinal or quantitative measurement scale.")
    if method == "t" and scale != "scale":
        raise ValueError("A one-sample t test requires a quantitative variable.")
    if not assumptions_confirmed:
        raise ValueError("Confirm that you reviewed the distribution and the reference value.")
    values = _sample(df, variable)
    n = len(values)
    if n < 3:
        raise ValueError(f"At least three values are required; {variable} has {n}.")
    found = {"t": _t, "wilcoxon": _wilcoxon, "sign": _sign}[method](
        values, variable, reference, alternative)
    missing = len(df) - n
    notes = [*found["notes"]]
    if missing:
        notes.append(f"Left out because {variable} is missing: n = {missing}.")
    if alternative != "two-sided":
        notes.append("The test is one-sided, as chosen before the result; the interval is still the "
                     "two-sided one of 95%.")
    return StructuredResult(
        "one_sample", f"{TITLES[method]}: {variable} against {_plain(reference)}",
        {"n_total": int(len(df)), "n_used": n, "n_missing": missing},
        {"variable": variable, "method": method, "reference": reference,
         "alternative": alternative, "level": LEVEL, "p_method": found["p_method"]},
        tuple(found["quantities"]), warnings=tuple(notes), tables=tuple(found["tables"]),
        provenance=_provenance())


def _plain(value: float) -> str:
    """A number the researcher typed, as it was meant: 3, 3.5."""
    return f"{value:.10g}"


def _described(values) -> list[Quantity]:
    q1, median, q3 = np.percentile(values, [25, 50, 75])
    return [Quantity("n", "N", len(values), integer=True),
            Quantity("mean", "Mean", float(values.mean())),
            Quantity("sd", "SD", float(values.std(ddof=1)), note="sample SD (n - 1)"),
            Quantity("median", "Median", float(median)),
            Quantity("iqr", "IQR", float(q3 - q1))]


def _interval(limits) -> str:
    return "—" if limits is None else f"[{limits[0]:.2f}, {limits[1]:.2f}]"


def _p_cell(p: float) -> str:
    from decimals import p_value

    return "< .001" if p < 0.001 else p_value(p).replace("0.", ".", 1)


def _t(values, variable, reference, alternative) -> dict:
    n, mean, sd = len(values), float(values.mean()), float(values.std(ddof=1))
    if not sd > 1e-12 * abs(mean):
        raise ValueError(f"All values of {variable} are the same, so its mean cannot be tested.")
    difference, error = mean - reference, sd / math.sqrt(n)
    t, df = difference / error, n - 1
    p = {"two-sided": 2 * float(stats.t.sf(abs(t), df)), "greater": float(stats.t.sf(t, df)),
         "less": float(stats.t.cdf(t, df))}[alternative]
    half = float(stats.t.ppf(0.5 + LEVEL / 2, df)) * error
    d, d_limits = difference / sd, standardized_one(difference, sd, n)
    around = (difference - half, difference + half)
    p_method = f"one-sample Student t test, {SIDED[alternative]}, df = {df}"
    quantities = [
        *_described(values),
        Quantity("reference", "Reference value", reference),
        Quantity("difference", "Difference from the reference value", difference,
                 ci_low=around[0], ci_high=around[1], ci_level=LEVEL,
                 ci_method="t distribution, df = n - 1"),
        Quantity("t", "t", t, p=p, p_method=p_method),
        Quantity("df", "Degrees of freedom", df, integer=True),
        Quantity("d", "Cohen’s d (one sample)", d, ci_level=LEVEL if d_limits else None,
                 ci_low=d_limits and d_limits[0], ci_high=d_limits and d_limits[1],
                 ci_method="non-central t distribution")]
    tables = [
        Table(f"{variable} against the reference value",
              ("n", "M", "SD", "Reference value", "Difference", "95% CI"),
              ((str(n), f"{mean:.2f}", f"{sd:.2f}", _plain(reference), f"{difference:.2f}",
                _interval(around)),)),
        Table("One-sample t test", ("t", "df", "p", "Cohen’s d", "95% CI of d"),
              ((f"{t:.2f}", str(df), _p_cell(p), f"{d:.2f}", _interval(d_limits)),))]
    notes = ["The test is about the mean. It assumes independent observations; with few values it "
             "also needs a distribution without strong skew or outliers.",
             "Cohen’s d is the difference divided by the SD of the sample; its interval assumes a "
             "normal distribution."]
    if n < 30:
        notes.append(f"Small sample (n = {n}): look at the distribution before trusting the "
                     "interval and the p-value.")
    return {"quantities": quantities, "tables": tables, "notes": notes, "p_method": p_method}


def _wilcoxon(values, variable, reference, alternative) -> dict:
    # Rounded, so that two distances that are equal by hand share a rank.
    differences = tidy(values - reference, values, reference)
    used = differences[differences != 0]
    n, zeros = len(used), len(values) - len(used)
    if n < 5:
        raise ValueError("The Wilcoxon signed-rank test needs at least five values that differ from "
                         f"the reference value; {variable} has {n}.")
    plus, p, how = signed_rank_test(used, alternative)
    total = n * (n + 1) / 2
    r, r_limits = 2 * plus / total - 1, rank_biserial_paired(used)
    exact = how == "exact"
    side = SIDED[alternative]
    p_method = (f"Wilcoxon signed-rank test, {side}, exact distribution of the observed ranks"
                if exact else
                f"Wilcoxon signed-rank test, {side}, normal approximation corrected for ties")
    centre, around = (pseudomedian(values) if len(values) <= WALSH else (None, None))
    middle = Quantity("pseudomedian", "Hodges–Lehmann pseudomedian", centre,
                      ci_low=around and around[0], ci_high=around and around[1],
                      ci_level=LEVEL if around else None,
                      ci_method="signed-rank test turned round, conservative with ties") \
        if centre is not None else Quantity.missing(
            "pseudomedian", "Hodges–Lehmann pseudomedian", "not_calculated",
            f"more than {WALSH:,} values")
    quantities = [
        *_described(values),
        Quantity("reference", "Reference value", reference),
        middle,
        Quantity("w", "W⁺, sum of the ranks above the reference value", plus, p=p, p_method=p_method),
        Quantity("n_ranked", "Values that were ranked", n, integer=True),
        Quantity("zeros", "Values equal to the reference value, left out", zeros, integer=True),
        Quantity("r", "Matched-pairs rank-biserial r", r, ci_level=LEVEL if r_limits else None,
                 ci_low=r_limits and r_limits[0], ci_high=r_limits and r_limits[1],
                 ci_method="jackknife variance, logit scale")]
    tables = [
        Table(f"{variable} against the reference value",
              ("n", "Mdn", "Pseudomedian", "95% CI", "Reference value"),
              ((str(len(values)), f"{np.median(values):.2f}",
                "—" if centre is None else f"{centre:.2f}", _interval(around), _plain(reference)),)),
        Table("Wilcoxon signed-rank test",
              ("Ranked", "Equal, left out", "W⁺", "p", "Rank-biserial r", "95% CI of r"),
              ((str(n), str(zeros), f"{plus:.1f}", _p_cell(p), f"{r:.2f}", _interval(r_limits)),))]
    notes = ["The test asks whether the values are distributed symmetrically around the reference "
             "value. It is a test of the median only when the distribution is symmetric.",
             "The distances from the reference value are ranked, so equal steps of the scale must "
             "mean the same. When only the order counts, the sign test fits."]
    if zeros:
        notes.append(f"Values equal to the reference value: n = {zeros}. They say nothing about a "
                     "direction and were left out of the ranks.")
    if around is None and centre is not None:
        notes.append("An interval of 95% for the pseudomedian needs at least six values.")
    return {"quantities": quantities, "tables": tables, "notes": notes, "p_method": p_method}


def _sign(values, variable, reference, alternative) -> dict:
    differences = tidy(values - reference, values, reference)
    above, below = int((differences > 0).sum()), int((differences < 0).sum())
    equal, n = len(values) - above - below, above + below
    if n < 5:
        raise ValueError("The sign test needs at least five values that differ from the reference "
                         f"value; {variable} has {n}.")
    p = float(stats.binomtest(above, n, 0.5, alternative=alternative).pvalue)
    p_method = f"exact binomial test, {SIDED[alternative]}"
    limits, around = clopper_pearson(above, n), median_interval(values)
    quantities = [
        *(q if q.key != "median" else Quantity(
            "median", "Median", q.value, ci_low=around and around[0], ci_high=around and around[1],
            ci_level=LEVEL if around else None, ci_method="exact, from the ordered values")
          for q in _described(values)),
        Quantity("reference", "Reference value", reference),
        Quantity("above", "Above the reference value, n", above, integer=True),
        Quantity("below", "Below the reference value, n", below, integer=True),
        Quantity("equal", "Equal to the reference value, left out", equal, integer=True),
        Quantity("share", "Above the reference value, % of those that differ", 100 * above / n,
                 ci_low=100 * limits[0], ci_high=100 * limits[1], ci_level=LEVEL,
                 ci_method="Clopper–Pearson, exact", p=p, p_method=p_method, digits=1)]
    tables = [
        Table(f"{variable} against the reference value", ("n", "Mdn", "95% CI", "Reference value"),
              ((str(len(values)), f"{np.median(values):.2f}", _interval(around),
                _plain(reference)),)),
        Table("Sign test", ("Above", "Below", "Equal, left out", "Above, %", "95% CI", "p"),
              ((str(above), str(below), str(equal), f"{100 * above / n:.1f}",
                f"[{100 * limits[0]:.1f}, {100 * limits[1]:.1f}]", _p_cell(p)),))]
    notes = ["The test counts how many values are above and how many below the reference value. It "
             "asks whether both are equally likely, as they are around a median, and needs no more "
             "than an order.",
             "It uses less of the data than the other two tests, so it finds a difference less "
             "easily."]
    if equal:
        notes.append(f"Values equal to the reference value: n = {equal}. They were left out of the "
                     "test and are counted in the median.")
    if around is None:
        notes.append("An interval of 95% for the median needs at least six values.")
    return {"quantities": quantities, "tables": tables, "notes": notes, "p_method": p_method}


# ------------------------------------------------------------------- in words
SIDES = {"two-sided": "A two-sided", "greater": "A one-sided (greater)", "less": "A one-sided (less)"}


def sentences(result) -> list[str]:
    """The result in words, for the report and the page."""
    from correlation_reporting import apa_p_value

    q, i = (lambda key: result.quantity(key)), result.inputs
    name, reference, side = i["variable"], _plain(i["reference"]), SIDES[i["alternative"]]
    limits = lambda x: f", 95% CI {_interval(x.interval)}" if x.has_ci else ""  # noqa: E731
    if i["method"] == "t":
        test = q("t")
        found = [
            f"{side} one-sample t test compared the mean of {name} (n = {q('n').value}, M = "
            f"{q('mean').value:.2f}, SD = {q('sd').value:.2f}) with the reference value {reference}: "
            f"t({q('df').value}) = {test.value:.2f}, {apa_p_value(test.p)}.",
            f"Difference (M − {reference}) = {q('difference').value:.2f}"
            f"{limits(q('difference'))}; Cohen’s d = "
            f"{q('d').value:.2f}{limits(q('d'))}."]
        thing, sign = "mean", q("difference").value
    elif i["method"] == "wilcoxon":
        test, middle = q("w"), q("pseudomedian")
        found = [
            f"{side} Wilcoxon signed-rank test compared {name} (n = {q('n').value}, Mdn = "
            f"{q('median').value:.2f}) with the reference value {reference}: W⁺ = {test.value:.1f}, "
            f"{apa_p_value(test.p)}, ranked values: {q('n_ranked').value}.",
            *([f"Pseudomedian = {middle.value:.2f}{limits(middle)}."] if middle.ok else []),
            f"Rank-biserial r = {q('r').value:.2f}{limits(q('r'))}; positive when the larger "
            "distances are above the reference value."]
        thing, sign = "centre", q("r").value
    else:
        test = q("share")
        found = [
            f"{side} sign test compared the median of {name} (n = {q('n').value}, Mdn = "
            f"{q('median').value:.2f}{limits(q('median'))}) with the reference value {reference}: "
            f"{q('above').value} values above and {q('below').value} below it, "
            f"{apa_p_value(test.p)}."]
        thing, sign = "median", q("above").value - q("below").value
    if test.p < 0.05:
        found.append({
            ("mean", True): f"At the .05 level the mean of {name} is higher than {reference}.",
            ("mean", False): f"At the .05 level the mean of {name} is lower than {reference}.",
            ("centre", True): f"At the .05 level the values of {name} tend to be higher than {reference}.",
            ("centre", False): f"At the .05 level the values of {name} tend to be lower than {reference}.",
            ("median", True): f"At the .05 level more values of {name} are above {reference} than "
                              "below it.",
            ("median", False): f"At the .05 level more values of {name} are below {reference} than "
                               "above it.",
        }[thing, sign > 0])
    else:
        found.append("The test is not significant at .05. This does not show that the reference value "
                     "is the true one: the interval says which values the data allow.")
    return found
