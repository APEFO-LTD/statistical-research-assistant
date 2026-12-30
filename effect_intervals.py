"""Intervals of effect sizes, each by a method of its own (docs D55).

An effect size is an estimate like any other: without an interval a reader
cannot tell 0.40 ± 0.05 from 0.40 ± 0.50. There is no one formula for all of
them. What each interval is about, and when it holds:

=====================  =========================  ==============================
Effect size            What the interval is for   Method
=====================  =========================  ==============================
Hedges' g, Cohen's d   δ, the difference of the   The non-central t distribution
(two groups)           means in units of the      turned round. Exact for normal
                       common SD                  values with equal variances
Cohen's d, d_z (one    δ, the mean difference in  The same with n − 1 degrees
sample, pairs)         units of its SD            of freedom
η² of one-way ANOVA    the share of the variance  The non-central F distribution
                       between the groups of the  turned round (Steiger, 2004).
                       population                 The same assumptions
Cramér's V, Cohen's w  their value in the         The non-central χ²
                       population                 distribution turned round
                                                  (Smithson, 2003). Large
                                                  samples
Rank-biserial r        P(A > B) − P(B > A)        DeLong's variance on the logit
(two groups)                                      scale. Nothing is assumed of
                                                  the distributions
Rank-biserial r        the same of the signed     The jackknife variance on the
(signed ranks)         ranks                      logit scale
=====================  =========================  ==============================

"Turned round" means: the interval holds every size of the effect with which
the observed statistic would be neither among its lowest nor among its highest
2.5 %. So the interval of g is about δ itself and does not depend on the
correction that makes g of d; some programs multiply its limits by that
correction as well.

For the two rank-biserial correlations the usual interval (Fisher's z with the
variance that holds when there is no difference) was tried first: with a large
difference it held the true value in 65 to 85 of 100 samples instead of 95.
``docs/measurements/d55/README.md`` has the simulation.

An interval that a method cannot give is ``None``, and the result says why.
"""

from __future__ import annotations

from dataclasses import replace
import math

import numpy as np

from lazy_module import OnFirstUse
from proportions import LEVEL, Z95

stats = OnFirstUse("scipy.stats")
optimize = OnFirstUse("scipy.optimize")

Interval = tuple[float, float]

# What a result says of the interval of its effect size, or why it has none.
NOTES = {
    "g": "The interval of Hedges’ g is about the difference of the means in units of the SD that both "
         "populations share; it assumes normal distributions with equal variances.",
    "dz": "The interval of Cohen’s dz is about the mean change in units of the SD of the changes; it "
          "assumes normally distributed changes.",
    "eta2": "The interval of η² assumes normal distributions with equal variances. It is the 95% one, "
            "and the F test at .05 matches the 90% interval, so its lower end can be 0 although p is "
            "below .05.",
    "eta2_welch": "η² has no interval here: the usual one assumes equal variances, which Welch’s test "
                  "does not.",
    "rank_eta2": "The rank-based effect size has no interval here: no method for it was validated.",
    "r": "The interval of the rank-biserial r assumes nothing of the distributions; it is approximate in "
         "groups of fewer than ten.",
    "r_none": "The rank-biserial r has no interval, because the values of the two groups do not overlap.",
    "r_paired": "Ties/zero differences affect exact inference. SciPy selects the p-value method "
                "automatically. The interval of the rank-biserial r comes from leaving out one pair at "
                "a time; it is approximate for fewer than ten changes.",
    "r_paired_none": "Ties/zero differences affect exact inference. SciPy selects the p-value method "
                     "automatically. The rank-biserial r has no interval, because every change goes the "
                     "same way.",
    "v": "The interval of Cramér’s V rests on the same approximation as the χ² test and is about the "
         "population; the V of a sample is a little too large on average.",
    "v_none": "Cramér’s V has no interval: χ² is smaller than chance alone would make it in 39 of 40 "
              "tables without any association.",
    "failed": "The interval of the effect size could not be calculated.",
}


def with_interval(result, limits: Interval | None, note: str, why_not: str = "failed",
                  before: str = ""):
    """``result`` (one of the engine's dataclasses) with the interval of its
    effect size, and with the sentence about it among its warnings, in the
    place of the sentence ``before`` that earlier versions had there."""
    said = NOTES[note if limits else why_not]
    warnings = [said if w == before else w for w in result.warnings] if before else \
        [*result.warnings, said]
    return replace(result, effect_low=limits and limits[0], effect_high=limits and limits[1],
                   effect_note=said, effect_before=before, warnings=warnings)


def without_interval(result):
    """The result as a version before docs D55 had it."""
    warnings = [result.effect_before if w == result.effect_note else w for w in result.warnings]
    return replace(result, effect_low=None, effect_high=None, effect_note="", effect_before="",
                   warnings=[w for w in warnings if w])


def text(result, write) -> str:
    """``, 95% CI [0.08, 0.72]`` after an effect size, or nothing."""
    if result.effect_low is None:
        return ""
    return f", 95% CI [{write(result.effect_low)}, {write(result.effect_high)}]"


# ------------------------------------------------ non-central distributions
def _solve(share, wanted: float, start: float, least: float | None) -> float:
    """The non-centrality at which ``share`` (falling in it) is ``wanted``."""
    def here(x: float) -> float:
        found = share(x)
        if not math.isfinite(found):        # beyond what the library can calculate
            raise ArithmeticError("no value of the non-central distribution")
        return found

    low = high = start
    step = 1.0 + abs(start) / 4
    while here(high) > wanted:
        low, high, step = high, high + step, step * 2
    while here(low) < wanted:
        if least is not None and low <= least:
            return least
        high, low, step = low, low - step if least is None else max(least, low - step), step * 2
    return optimize.brentq(lambda x: here(x) - wanted, low, high, xtol=1e-11, rtol=8.9e-16)


def noncentral_t(t: float, df: float, level: float = LEVEL) -> Interval:
    """The non-centralities of a t distribution that an observed ``t`` allows."""
    tail = (1 - level) / 2
    share = lambda nc: float(stats.nct.cdf(t, df, nc)) if nc else float(stats.t.cdf(t, df))  # noqa: E731
    return _solve(share, 1 - tail, t, None), _solve(share, tail, t, None)


def noncentral_f(f: float, df1: float, df2: float, level: float = LEVEL) -> Interval:
    """The same for F; a limit below 0 is 0."""
    tail = (1 - level) / 2
    share = lambda nc: float(stats.ncf.cdf(f, df1, df2, nc) if nc > 0 else  # noqa: E731
                             stats.f.cdf(f, df1, df2))
    start = max(0.0, f * df1 - df1)
    return _solve(share, 1 - tail, start, 0.0), _solve(share, tail, start, 0.0)


def noncentral_chi2(chi2: float, df: float, level: float = LEVEL) -> Interval:
    """The same for χ²; a limit below 0 is 0."""
    tail = (1 - level) / 2
    share = lambda nc: float(stats.ncx2.cdf(chi2, df, nc) if nc > 0 else  # noqa: E731
                             stats.chi2.cdf(chi2, df))
    start = max(0.0, chi2 - df)
    return _solve(share, 1 - tail, start, 0.0), _solve(share, tail, start, 0.0)


# -------------------------------------------------- differences between means
def _standardized(estimate: float, scale: float, df: int, level: float) -> Interval | None:
    try:
        return tuple(x / scale for x in noncentral_t(estimate * scale, df, level))
    except ArithmeticError:
        return None


def standardized_two(difference: float, pooled_sd: float, n1: int, n2: int,
                     level: float = LEVEL) -> Interval | None:
    """The interval of δ = (μ1 − μ2) / σ of two groups with the same σ."""
    return _standardized(difference / pooled_sd, math.sqrt(n1 * n2 / (n1 + n2)), n1 + n2 - 2, level)


def standardized_one(mean: float, sd: float, n: int, level: float = LEVEL) -> Interval | None:
    """The interval of δ = μ / σ of one sample, or of the differences of pairs."""
    return _standardized(mean / sd, math.sqrt(n), n - 1, level)


def eta_squared(f: float, df1: float, df2: float, n: int, level: float = LEVEL) -> Interval | None:
    """The interval of the share of variance between the groups, λ / (λ + N),
    of a one-way ANOVA with equal variances. ``None`` when F is so small that
    every share above 0 is ruled out."""
    try:
        low, high = noncentral_f(f, df1, df2, level)
    except ArithmeticError:
        return None
    return None if high <= 0 else (low / (low + n), high / (high + n))


# ------------------------------------------------------------------- tables
def cramers_v(chi2: float, df: int, n: int, smaller: int, level: float = LEVEL) -> Interval | None:
    """The interval of Cramér's V of the population, √(λ / (N · (m − 1))), with
    ``smaller`` = m, the smaller number of categories. ``None`` when χ² is so
    small that every value above 0 is ruled out: the table fits independence
    better than chance alone would let it."""
    low, high = noncentral_chi2(chi2, df, level)
    if high <= 0:
        return None
    return tuple(min(1.0, math.sqrt(x / (n * (smaller - 1)))) for x in (low, high))


def cohens_w(chi2: float, df: int, n: int, level: float = LEVEL) -> Interval | None:
    """The interval of Cohen's w of the population, √(λ / N)."""
    low, high = noncentral_chi2(chi2, df, level)
    return None if high <= 0 else tuple(math.sqrt(x / n) for x in (low, high))


# ---------------------------------------------------------------- rank effects
def _logit_interval(share: float, variance: float, z: float) -> Interval | None:
    """The interval of 2p − 1 from a share p and its variance."""
    if variance <= 0 or not 0 < share < 1:
        return None                     # everyone on one side: the data give no variance
    middle = math.log(share / (1 - share))
    half = z * math.sqrt(variance) / (share * (1 - share))
    return tuple(math.tanh((middle + side * half) / 2) for side in (-1, 1))


def rank_biserial(a, b, z: float = Z95) -> Interval | None:
    """The interval of the rank-biserial r of two independent groups: positive
    when values of ``a`` tend to be the higher ones. ``None`` when the groups
    do not overlap at all."""
    a, b = np.sort(np.asarray(a, dtype=float)), np.sort(np.asarray(b, dtype=float))
    # For each value the share of the other group that it exceeds, ties half.
    over = (np.searchsorted(b, a, "left") + np.searchsorted(b, a, "right")) / (2 * len(b))
    under = 1 - (np.searchsorted(a, b, "left") + np.searchsorted(a, b, "right")) / (2 * len(a))
    variance = over.var(ddof=1) / len(a) + under.var(ddof=1) / len(b)
    return _logit_interval(float(over.mean()), float(variance), z)


def signed_share(differences) -> float:
    """The part of the rank sum that belongs to positive differences; zeros
    must be out."""
    d = np.asarray(differences, dtype=float)
    ranks = stats.rankdata(np.abs(d))
    return float(ranks[d > 0].sum() / ranks.sum())


def rank_biserial_paired(differences, z: float = Z95) -> Interval | None:
    """The interval of the matched-pairs rank-biserial r of non-zero
    ``differences``. ``None`` when all of them have the same sign."""
    d = np.sort(np.asarray(differences, dtype=float))
    n = len(d)
    if n < 3:
        return None
    # W+ is the number of sums d_i + d_j (i <= j) above zero, halves for zero.
    above = 1 - (np.searchsorted(d, -d, "left") + np.searchsorted(d, -d, "right")) / (2 * n)
    wins = n * above                                        # over all j, j = i as well
    own = (d > 0).astype(float)
    total = (wins.sum() + own.sum()) / 2                    # the W+ of the sample
    without = (total - wins) / (n * (n - 1) / 2)            # its share when one is left out
    variance = (n - 1) / n * float(((without - without.mean()) ** 2).sum())
    return _logit_interval(float(total / (n * (n + 1) / 2)), variance, z)
