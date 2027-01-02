"""How many people a study needs, before there are any data (docs D55B).

Three questions, for a design and assumptions that the researcher states:

==========  =================================================================
``size``    The effect that matters and a power are given: how many people?
``detect``  The number of people is given: which effect can be found with that
            power, and what is the power for the effect that is expected?
``width``   How narrow the confidence interval has to be is given: how many
            people?
==========  =================================================================

No effect, spread or share is proposed: a value that is missing is a
:class:`Problem` with the name of its field. The tests are those that the
program will use on the data, so the plan fits the analysis:

==================  =========================================================
Design              Power
==================  =========================================================
one_mean            t test, non-central t with n − 1 df
two_means           Welch's t test, non-central t with the Welch–Satterthwaite
                    df at the assumed spreads; exact for equal spreads and sizes
paired_means        the t test of the changes
correlation         test of ρ = 0 by Pearson's r in a bivariate normal
                    population: exact, by averaging the non-central t over the
                    distribution of the spread of x
anova               one-way ANOVA, equal groups and spreads, non-central F
one_proportion      exact binomial test: all possible samples are counted
two_proportions     Fisher's exact test, all possible tables counted; or the z
                    test by its normal approximation
paired_proportions  McNemar's exact test: all possible numbers of changes
==================  =========================================================

With an exact test of counts the power goes up and down a little while people
are added. The number given is the one from which on it stays at the goal.

Nothing is calculated from an observed effect after the study: that would only
repeat its p-value (Hoenig & Heisey, 2001). ``tests/test_sample_planning.py``
compares with R's ``pwr``, ``stats``, ``MESS`` and ``exact2x2``, with published
tables and with simulated studies.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
import math

import numpy as np

from lazy_module import OnFirstUse
from proportions import newcombe, wilson

stats = OnFirstUse("scipy.stats")
special = OnFirstUse("scipy.special")
optimize = OnFirstUse("scipy.optimize")

FORMAT = 1
DESIGNS = ("one_mean", "two_means", "paired_means", "correlation", "anova", "one_proportion",
           "two_proportions", "paired_proportions")
QUESTIONS = ("size", "detect", "width")
SIDES = ("two-sided", "one-sided")
LEVELS = (0.90, 0.95, 0.99)
MOST = 100_000                      # people in one group
MOST_FISHER = 1000                  # beyond it counting every table takes too long
MOST_GROUPS = 12
# What a design is stated in: the ways to say how large the effect is.
WAYS = {
    "one_mean": ("raw", "d"), "two_means": ("raw", "d"), "paired_means": ("raw", "sds", "d"),
    "correlation": ("r",), "anova": ("means", "f", "eta2"), "one_proportion": ("shares",),
    "two_proportions": ("shares",), "paired_proportions": ("changes",)}
FIELDS = {
    ("one_mean", "raw"): ("difference", "sd"), ("one_mean", "d"): ("d",),
    ("two_means", "raw"): ("difference", "sd", "sd2"), ("two_means", "d"): ("d",),
    ("paired_means", "raw"): ("difference", "sd"),
    ("paired_means", "sds"): ("difference", "sd", "sd2", "r"), ("paired_means", "d"): ("d",),
    ("correlation", "r"): ("r",), ("anova", "means"): ("means", "sd"), ("anova", "f"): ("f",),
    ("anova", "eta2"): ("eta2",), ("one_proportion", "shares"): ("reference", "share"),
    ("two_proportions", "shares"): ("share", "share2"),
    ("paired_proportions", "changes"): ("gained", "lost")}
OPTIONAL = ("sd2",)                 # the second spread; without it both are the same
NO_WIDTH = ("anova", "paired_proportions")
SOURCES = ("study", "smallest", "pilot", "convention", "other")


class Problem(ValueError):
    """An assumption that cannot be used: its field, what is wrong with it and
    the numbers that the sentence about it needs."""

    def __init__(self, key: str, name: str = "", **values):
        super().__init__(f"{name}: {key}" if name else key)
        self.key, self.field, self.values = key, name, values


@dataclass(frozen=True)
class Assumptions:
    """What the researcher states. Shares are per cent, as they are typed."""

    design: str
    question: str = "size"
    way: str = ""
    values: dict = field(default_factory=dict)      # the fields of FIELDS
    alpha: float = 0.05
    power: float = 0.80
    side: str = "two-sided"
    ratio: float = 1.0              # people in group 2 for each one in group 1
    groups: int = 3                 # one-way ANOVA
    test: str = "fisher"            # two proportions: fisher or z
    dropout: float = 0.0            # per cent of the recruited without usable data
    level: float = 0.95             # of the interval
    width: float | None = None      # half of the interval, in the unit of the estimate
    n: int | None = None            # people (pairs) in the first group that can be reached

    def __post_init__(self):
        object.__setattr__(self, "values", dict(self.values))
        if not self.way and self.design in WAYS:
            object.__setattr__(self, "way", WAYS[self.design][0])


# ================================================================ checks
def _number(a: Assumptions, name: str, low: float, high: float, *, ends: bool = False) -> float:
    value = a.values.get(name)
    if value is None or value == "":
        raise Problem("missing", name)
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise Problem("number", name) from None
    if not math.isfinite(value) or not (low <= value <= high if ends else low < value < high):
        raise Problem("range", name, low=low, high=high)
    return value


def _setting(name: str, value, low: float, high: float) -> None:
    if not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise Problem("range", name, low=low, high=high)


def check(a: Assumptions) -> None:
    """Everything that does not depend on the effect."""
    if a.design not in DESIGNS:
        raise Problem("design", "design")
    if a.question not in QUESTIONS or (a.question == "width" and a.design in NO_WIDTH):
        raise Problem("question", "question")
    if a.way not in WAYS[a.design]:
        raise Problem("way", "way")
    if a.side not in SIDES or (a.design == "anova" and a.side != "two-sided"):
        raise Problem("side", "side")
    if a.test not in ("fisher", "z"):
        raise Problem("test", "test")
    _setting("dropout", a.dropout, 0, 90)
    _setting("ratio", a.ratio, 0.1, 10)
    if a.question == "width":
        if a.level not in LEVELS:
            raise Problem("level", "level")
        if a.width is None:
            raise Problem("missing", "width")
        _setting("width", a.width, 1e-9, 1e9)
    else:
        _setting("alpha", a.alpha, 0.0001, 0.2)
        _setting("power", a.power, 0.5, 0.999)
    if a.design == "anova" and (not isinstance(a.groups, int) or not 2 <= a.groups <= MOST_GROUPS):
        raise Problem("range", "groups", low=2, high=MOST_GROUPS)
    if a.question == "detect":
        if a.n is None:
            raise Problem("missing", "n")
        if not isinstance(a.n, int) or not _least(a) <= a.n <= MOST:
            raise Problem("range", "n", low=_least(a), high=MOST)


def _least(a: Assumptions) -> int:
    """The fewest people of the first group for which the test exists here."""
    return {"one_mean": 3, "paired_means": 3, "correlation": 5, "one_proportion": 5,
            "paired_proportions": 5}.get(a.design, max(3, math.ceil(3 / a.ratio - 1e-9))
                                         if a.design in ("two_means", "two_proportions") else 3)


# ================================================================ the effect
@dataclass(frozen=True)
class Effect:
    """The assumed effect as the calculation needs it. ``size`` is the
    standardized one, always positive; ``unit`` is what turns it back into the
    units of the measure (a spread), when that was given."""

    name: str                       # d, dz, r, f, g (shares)
    size: float
    unit: float | None = None
    spreads: tuple[float, float] = (1.0, 1.0)
    shares: tuple[float, float] = (0.0, 0.0)


def effect(a: Assumptions) -> Effect:
    """The effect of the assumptions; raises :class:`Problem`."""
    big = 1e12
    if a.design in ("one_mean", "two_means", "paired_means") and a.way == "d":
        d = _number(a, "d", -20, 20)
        if d == 0:
            raise Problem("zero", "d")
        return Effect("dz" if a.design == "paired_means" else "d", abs(d))
    if a.design in ("one_mean", "two_means", "paired_means"):
        gap = _number(a, "difference", -big, big)
        if gap == 0:
            raise Problem("zero", "difference")
        sd = _number(a, "sd", 0, big)
        if a.design == "paired_means":
            if a.way == "sds":
                after = _number(a, "sd2", 0, big)
                r = _number(a, "r", -1, 1)
                sd = math.sqrt(sd ** 2 + after ** 2 - 2 * r * sd * after)
            return Effect("dz", abs(gap) / sd, sd)
        if a.design == "one_mean":
            return Effect("d", abs(gap) / sd, sd)
        other = _number(a, "sd2", 0, big) if a.values.get("sd2") not in (None, "") else sd
        common = math.sqrt((sd ** 2 + other ** 2) / 2)
        return Effect("d", abs(gap) / common, common, (sd / common, other / common))
    if a.design == "correlation":
        r = _number(a, "r", -1, 1)
        if r == 0:
            raise Problem("zero", "r")
        return Effect("r", abs(r))
    if a.design == "anova":
        return Effect("f", *_spread_of_means(a))
    if a.design == "one_proportion":
        p0 = _number(a, "reference", 0, 100) / 100
        p1 = _number(a, "share", 0, 100, ends=True) / 100
        if p0 == p1:
            raise Problem("same", "share")
        return Effect("share", abs(p1 - p0), shares=(p0, p1))
    if a.design == "two_proportions":
        p1, p2 = (_number(a, name, 0, 100, ends=True) / 100 for name in ("share", "share2"))
        if p1 == p2:
            raise Problem("same", "share2")
        return Effect("share", abs(p2 - p1), shares=(p1, p2))
    gained, lost = (_number(a, name, 0, 100, ends=True) / 100 for name in ("gained", "lost"))
    if gained == lost:
        raise Problem("same", "lost")
    if gained + lost > 1:
        raise Problem("sum", "lost")
    return Effect("share", abs(gained - lost), shares=(gained, lost))


def _spread_of_means(a: Assumptions) -> tuple[float, float | None]:
    if a.way == "f":
        return _number(a, "f", 0, 20), None
    if a.way == "eta2":
        share = _number(a, "eta2", 0, 1)
        return math.sqrt(share / (1 - share)), None
    means = a.values.get("means")
    if not means:
        raise Problem("missing", "means")
    try:
        means = [float(m) for m in means]
    except (TypeError, ValueError):
        raise Problem("number", "means") from None
    if len(means) != a.groups or not all(map(math.isfinite, means)):
        raise Problem("means", "means", groups=a.groups, given=len(means))
    sd = _number(a, "sd", 0, 1e12)
    spread = float(np.std(means))
    if spread == 0:
        raise Problem("same", "means")
    return spread / sd, sd


# ================================================================ the power
@lru_cache(maxsize=1)
def _nodes():
    return np.polynomial.legendre.leggauss(96)


def _over_chi(df: float):
    """(values, weights) for an average over the χ distribution: a
    Gauss–Legendre sum between its far tails."""
    low, high = stats.chi.ppf(1e-14, df), stats.chi.isf(1e-14, df)
    at, weight = _nodes()
    values = low + (high - low) * (at + 1) / 2
    return values, weight * (high - low) / 2 * stats.chi.pdf(values, df)


def _t_power(shift, df: float, alpha: float, side: str):
    """The chance that a non-central t (one for each ``shift``) is beyond the
    critical value. By averaging the normal distribution over the spread of the
    sample: SciPy's non-central t gives no number in its far tails."""
    cut = stats.t.ppf(1 - alpha / (2 if side == "two-sided" else 1), df)
    spread, weight = _over_chi(df)
    line = cut * spread / math.sqrt(df)
    shift = np.asarray(shift, dtype=float)[..., None]
    found = special.ndtr(shift - line)
    if side == "two-sided":
        found = found + special.ndtr(-shift - line)
    return found @ weight


def second(a: Assumptions, n: int) -> int:
    """People in the second group, when there are ``n`` in the first."""
    return math.ceil(a.ratio * n - 1e-9)


def _welch(spreads, n1: float, n2: float) -> tuple[float, float]:
    """(standard error of the difference, degrees of freedom) in units of the
    common spread."""
    a, b = spreads[0] ** 2 / n1, spreads[1] ** 2 / n2
    return math.sqrt(a + b), (a + b) ** 2 / (a ** 2 / (n1 - 1) + b ** 2 / (n2 - 1))


def _correlation_power(rho: float, n: int, alpha: float, side: str) -> float:
    """Exact for a bivariate normal population: given the values of x, t is
    non-central t with ρ/√(1 − ρ²)·√S, and √S, the length of the centred values
    in units of the SD, follows the χ distribution with n − 1 degrees of freedom."""
    length, weight = _over_chi(n - 1)
    return float(_t_power(rho / math.sqrt(1 - rho * rho) * length, n - 2, alpha, side) @ weight)


def _binomial_power(p0: float, p1: float, n: int, alpha: float, side: str) -> float:
    """The exact binomial test of the program (``binom.test`` in R): two-sided
    p is the sum of all outcomes that are no more likely than the observed."""
    counts = np.arange(n + 1)
    chance = stats.binom.pmf(counts, n, p0)
    if side == "two-sided":
        order = np.argsort(chance, kind="stable")
        ranked = chance[order]
        # Outcomes as likely as each other belong together.
        upto = np.searchsorted(ranked, ranked * (1 + 1e-7), "right") - 1
        p = np.empty(n + 1)
        p[order] = np.cumsum(ranked)[upto]
    else:
        p = stats.binom.sf(counts - 1, n, p0) if p1 > p0 else stats.binom.cdf(counts, n, p0)
    return float(stats.binom.pmf(counts[p <= alpha], n, p1).sum())


def _fisher_power(p1: float, p2: float, n1: int, n2: int, alpha: float, side: str) -> float:
    """Fisher's exact test on every possible table of n1 and n2 people."""
    x1, total = np.arange(n1 + 1)[:, None], np.arange(n1 + n2 + 1)[None, :]
    x2 = total - x1
    there = (x2 >= 0) & (x2 <= n2)
    lg = special.gammaln(np.arange(n1 + n2 + 2) + 1.0)
    inside = np.clip(x2, 0, n2)
    log = np.where(there, lg[n1] - lg[x1] - lg[n1 - x1] + lg[n2] - lg[inside] - lg[n2 - inside]
                   - (lg[n1 + n2] - lg[total] - lg[n1 + n2 - total]), -np.inf)
    chance = np.exp(log)                        # of each table, given its total
    if side == "two-sided":
        order = np.argsort(chance, axis=0, kind="stable")
        ranked = np.take_along_axis(chance, order, axis=0)
        running = np.cumsum(ranked, axis=0)
        # The sum up to the last table that is as likely as this one.
        same = ranked[1:] <= ranked[:-1] * (1 + 1e-7)
        for row in range(n1 - 1, -1, -1):
            running[row] = np.where(same[row], running[row + 1], running[row])
        p = np.empty_like(chance)
        np.put_along_axis(p, order, running, axis=0)
    elif p1 > p2:
        p = np.cumsum(chance[::-1], axis=0)[::-1]
    else:
        p = np.cumsum(chance, axis=0)
    first = stats.binom.pmf(np.arange(n1 + 1), n1, p1)[:, None]
    other = np.where(there, stats.binom.pmf(np.arange(n2 + 1), n2, p2)[inside], 0.0)
    return float((first * other * (p <= alpha)).sum())


def _z_power(p1: float, p2: float, n1: int, n2: int, alpha: float, side: str) -> float:
    """The z test with the pooled share, by the normal distribution, without
    the chance of finding the wrong direction (``power.prop.test`` in R)."""
    pooled = (n1 * p1 + n2 * p2) / (n1 + n2)
    cut = stats.norm.ppf(1 - alpha / (2 if side == "two-sided" else 1))
    null = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    real = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    beyond = abs(p1 - p2) - cut * null
    # Nobody against everybody: no chance is left, and the test rejects always or never.
    return float(stats.norm.cdf(beyond / real)) if real else float(beyond >= 0)


def _mcnemar_power(gained: float, lost: float, n: int, alpha: float, side: str) -> float:
    """McNemar's exact test over every number of people who change."""
    changing = gained + lost
    share = max(gained, lost) / changing
    m = np.arange(n + 1)
    tail = alpha / (2 if side == "two-sided" else 1)
    # The fewest changes in the expected direction that reach significance.
    need = stats.binom.isf(tail, m, 0.5) + 1
    found = stats.binom.sf(need - 1, m, share)
    if side == "two-sided":
        found = found + stats.binom.cdf(m - need, m, share)
    return float((stats.binom.pmf(m, n, changing) * found).sum())


def power(a: Assumptions, n: int, assumed: Effect | None = None) -> float:
    """The power with ``n`` people (pairs) in the first group."""
    found = _power(a, n, assumed or effect(a))
    if not -1e-9 <= found <= 1 + 1e-9:          # also "not a number": never a plan
        raise Problem("calculation", "", n=n)
    return min(1.0, max(0.0, found))


def _power(a: Assumptions, n: int, e: Effect) -> float:
    if a.design in ("one_mean", "paired_means"):
        return float(_t_power(e.size * math.sqrt(n), n - 1, a.alpha, a.side))
    if a.design == "two_means":
        error, df = _welch(e.spreads, n, second(a, n))
        return float(_t_power(e.size / error, df, a.alpha, a.side))
    if a.design == "correlation":
        return _correlation_power(e.size, n, a.alpha, a.side)
    if a.design == "anova":
        df1, df2 = a.groups - 1, a.groups * (n - 1)
        shift = e.size ** 2 * a.groups * n
        cut = stats.f.isf(a.alpha, df1, df2)
        return 1.0 if shift > 1e4 else float(stats.ncf.sf(cut, df1, df2, shift))
    if a.design == "one_proportion":
        return _binomial_power(*e.shares, n, a.alpha, a.side)
    if a.design == "two_proportions":
        test = _z_power if a.test == "z" else _fisher_power
        return test(*e.shares, n, second(a, n), a.alpha, a.side)
    return _mcnemar_power(*e.shares, n, a.alpha, a.side)


# ================================================================ the interval
def _critical(a: Assumptions, df: float | None = None) -> float:
    at = 0.5 + a.level / 2
    return float(stats.norm.ppf(at) if df is None else stats.t.ppf(at, df))


def half_width(a: Assumptions, n: int, assumed: Effect | None = None) -> float:
    """Half of the interval that is to be expected, in the unit of ``width``:
    that of the measure (or of the spread, when only d was given), of r, or
    percentage points."""
    e = assumed or _width_effect(a)
    unit = e.unit or 1.0
    if a.design in ("one_mean", "paired_means"):
        return unit * _critical(a, n - 1) / math.sqrt(n)
    if a.design == "two_means":
        error, df = _welch(e.spreads, n, second(a, n))
        return unit * _critical(a, df) * error
    if a.design == "correlation":
        middle, half = math.atanh(e.size), _critical(a) / math.sqrt(n - 3)
        return (math.tanh(middle + half) - math.tanh(middle - half)) / 2
    z = _critical(a)
    if a.design == "one_proportion":
        low, high = _wilson(e.shares[1], n, z)
        return 100 * (high - low) / 2
    n2 = second(a, n)
    (l1, u1), (l2, u2) = _wilson(e.shares[0], n, z), _wilson(e.shares[1], n2, z)
    p1, p2 = e.shares
    low = math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    high = math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return 100 * (low + high) / 2


def _wilson(p: float, n: int, z: float) -> tuple[float, float]:
    """Wilson's limits for the expected share, whose count need not be whole."""
    middle, spread = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + (z / (2 * n)) ** 2)
    return max(0.0, (middle - spread) / (1 + z * z / n)), min(1.0, (middle + spread) / (1 + z * z / n))


def _width_effect(a: Assumptions) -> Effect:
    """What a width depends on: the spreads, the expected share or r; never the
    size of a difference."""
    if a.design in ("one_mean", "two_means", "paired_means"):
        if a.way == "d":
            return Effect("dz" if a.design == "paired_means" else "d", 1.0)
        given = {**a.values, "difference": 1.0}
        return effect(Assumptions(a.design, "size", a.way, given))
    if a.design == "correlation":
        r = _number(a, "r", -1, 1)
        return Effect("r", abs(r))
    if a.design == "one_proportion":
        p = _number(a, "share", 0, 100, ends=True) / 100
        return Effect("share", p, shares=(p, p))
    p1, p2 = (_number(a, name, 0, 100, ends=True) / 100 for name in ("share", "share2"))
    return Effect("share", abs(p2 - p1), shares=(p1, p2))


def as_narrow(a: Assumptions, n: int) -> float | None:
    """How likely the interval of the study will not be wider than planned: its
    width depends on the spread that the sample happens to have. Exact for
    normal values; None where the width does not depend on a spread."""
    if a.design not in ("one_mean", "paired_means"):
        return None
    e = _width_effect(a)
    most = (a.width * math.sqrt(n) / (_critical(a, n - 1) * (e.unit or 1.0))) ** 2
    return float(stats.chi2.cdf((n - 1) * most, n - 1))


# ================================================================ the search
def _first(reaches, least: int) -> int:
    """The smallest n at or above ``least`` with ``reaches(n)``, for a
    condition that stays true once it is."""
    if reaches(least):
        return least
    low, high = least, max(least + 1, 2 * least)
    while not reaches(high):
        low, high = high, 2 * high
        if low >= MOST:
            raise Problem("too_many", "", most=MOST)
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (low, middle) if reaches(middle) else (middle, high)
    if high > MOST:
        raise Problem("too_many", "", most=MOST)
    return high


def _settled(value, target: float, least: int, most: int) -> int:
    """For a power that goes up and down: the smallest n from which on it does
    not fall below ``target`` again, among the sizes around the crossing."""
    @lru_cache(maxsize=None)
    def at(n: int) -> float:
        return value(n)

    near = _first(lambda n: n >= most or at(n) >= target, least)
    span = max(12, math.ceil(0.05 * near))
    end = min(most, near + span)
    while True:
        below = next((n for n in range(end, least - 1, -1) if at(n) < target), None)
        if below is None:
            return least
        if below < end or end >= most:
            break
        end = min(most, end + span)
    if below >= most:
        raise Problem("too_many", "", most=most)
    return below + 1


def _exact(a: Assumptions) -> bool:
    """Whether the power is a count of possible samples, which goes up and down."""
    return a.design in ("one_proportion", "paired_proportions") or \
        (a.design == "two_proportions" and a.test == "fisher")


def _most(a: Assumptions) -> int:
    if a.design == "two_proportions" and a.test == "fisher":
        return max(3, int(MOST_FISHER / max(1.0, a.ratio)))
    return 20_000 if _exact(a) else MOST


def people(a: Assumptions) -> int:
    """People (pairs) needed in the first group."""
    least = _least(a)
    if a.question == "width":
        e = _width_effect(a)
        least = max(least, 5 if a.design == "correlation" else least)
        return _first(lambda n: half_width(a, n, e) <= a.width * (1 + 1e-12), least)
    e = effect(a)
    if _exact(a):
        return _settled(lambda n: power(a, n, e), a.power, least, _most(a))
    return _first(lambda n: power(a, n, e) >= a.power, least)


# ================================================================ the smallest effect
def detectable(a: Assumptions, n: int) -> dict[str, float]:
    """The smallest effect that ``n`` people find with the wanted power:
    {name: value}. For shares one is given and the other is looked for, upwards
    and downwards; for paired shares the share of people who change is given."""
    if a.design in ("one_mean", "two_means", "paired_means", "correlation", "anova"):
        spreads = _width_effect(a).spreads if a.design == "two_means" else (1.0, 1.0)
        name = {"paired_means": "dz", "correlation": "r", "anova": "f"}.get(a.design, "d")
        top = 0.999999 if name == "r" else 60.0
        gap = lambda x: power(a, n, Effect(name, x, spreads=spreads)) - a.power  # noqa: E731
        return {} if gap(top) < 0 else {name: float(optimize.brentq(gap, 1e-9, top, xtol=1e-10))}
    if a.design == "paired_proportions":
        changing = sum(effect(a).shares)
        gap = lambda x: power(a, n, Effect("share", x, shares=((changing + x) / 2,  # noqa: E731
                                                              (changing - x) / 2))) - a.power
        return {"changing": changing} | ({} if gap(changing) < 0 else {"difference": float(
            optimize.brentq(gap, 1e-9, changing, xtol=1e-8))})
    given = _number(a, "reference" if a.design == "one_proportion" else "share", 0, 100,
                    ends=a.design == "two_proportions") / 100
    found = {"given": given}
    for name, end in (("above", 1.0), ("below", 0.0)):
        gap = lambda p: power(a, n, Effect("share", abs(p - given), shares=(given, p))) - a.power  # noqa: E731
        near = given + (1e-9 if end else -1e-9)
        if abs(end - given) > 1e-9 and gap(end) >= 0:
            found[name] = float(optimize.brentq(gap, near, end, xtol=1e-8))
    return found


# ================================================================ the plan
@dataclass(frozen=True)
class Planning:
    """An answer with everything that is needed to repeat it."""

    assumptions: Assumptions
    groups: tuple[int, ...]         # people (pairs) to analyse, per group
    recruit: tuple[int, ...]        # people to recruit, per group
    effect: Effect | None = None
    power: float | None = None      # with these people, for the assumed effect
    width: float | None = None      # half of the interval to be expected
    likely: float | None = None     # chance that the interval is as narrow as planned
    detect: dict = field(default_factory=dict)
    notes: tuple[str, ...] = ()     # keys of the texts in planning_text

    @property
    def total(self) -> int:
        return sum(self.groups)

    @property
    def recruit_total(self) -> int:
        return sum(self.recruit)


def recruit(n: int, dropout: float) -> int:
    """People to recruit so that ``n`` are left when ``dropout`` per cent have
    no usable data."""
    return math.ceil(n / (1 - dropout / 100) - 1e-9)


def _sizes(a: Assumptions, n: int) -> tuple[int, ...]:
    if a.design in ("two_means", "two_proportions"):
        return n, second(a, n)
    return (n,) * a.groups if a.design == "anova" else (n,)


def _notes(a: Assumptions, e: Effect | None, groups) -> tuple[str, ...]:
    notes = [f"method.{a.design}" + (f".{a.test}" if a.design == "two_proportions" and
                                     a.question != "width" else "") +
             (".width" if a.question == "width" else "")]
    if a.question != "width":
        if _exact(a) and a.question == "size":
            notes.append("steps")
        if a.side == "one-sided":
            notes.append("one_sided")
        if a.design == "two_means" and e is not None and e.spreads[0] != e.spreads[1]:
            notes.append("spreads")
        if a.design == "anova":
            notes.append("anova_equal")
        if a.design == "two_proportions" and a.test == "z" and e is not None and min(
                min(p, 1 - p) * n for p, n in zip(e.shares, groups)) < 5:
            notes.append("z_small")
    elif a.design in ("one_mean", "two_means", "paired_means"):
        notes.append("width_spread")
    if min(groups) < 10 and a.question != "detect":
        notes.append("tiny")
    if a.dropout == 0:
        notes.append("no_dropout")
    return tuple(notes)


def plan(a: Assumptions) -> Planning:
    """The answer to the question of ``a``; raises :class:`Problem`."""
    check(a)
    if a.question == "detect":
        groups, assumed, found = _sizes(a, a.n), None, None
        limit = _most(a)
        if max(groups) > limit:
            raise Problem("range", "n", low=_least(a), high=limit)
        try:
            assumed = effect(a)
            found = power(a, a.n, assumed)
        except Problem as problem:
            # Without an expected effect the answer is the smallest one only.
            if problem.key != "missing" or a.design == "paired_proportions":
                raise
        return Planning(a, groups, tuple(recruit(n, a.dropout) for n in groups), assumed, found,
                        detect=detectable(a, a.n), notes=_notes(a, assumed, groups))
    n = people(a)
    groups = _sizes(a, n)
    enlarged = tuple(recruit(size, a.dropout) for size in groups)
    if a.question == "width":
        return Planning(a, groups, enlarged, _width_effect(a), width=half_width(a, n),
                        likely=as_narrow(a, n), notes=_notes(a, None, groups))
    e = effect(a)
    return Planning(a, groups, enlarged, e, power(a, n, e), notes=_notes(a, e, groups))


# ================================================================ other sizes and effects
def smaller(e: Effect, share: float) -> Effect:
    """An effect of the same kind, ``share`` times as large. Shares move towards
    the first of them, paired shares towards each other."""
    if e.name != "share":
        return Effect(e.name, e.size * share, e.unit, e.spreads)
    first, other = e.shares
    return Effect(e.name, e.size * share, shares=(first, first + (other - first) * share))


def _scaled(a: Assumptions, e: Effect, share: float) -> Effect:
    if a.design == "paired_proportions":
        gained, lost = e.shares
        middle, half = (gained + lost) / 2, (gained - lost) / 2 * share
        return Effect("share", abs(2 * half), shares=(middle + half, middle - half))
    return smaller(e, share)


def curves(planning: Planning, parts=(1.0, 0.8, 0.6), points: int = 40
           ) -> list[tuple[Effect, list[tuple[int, float]]]]:
    """Power by the number of people of the first group, for the assumed effect
    and for smaller ones: [(effect, [(n, power)])]."""
    a, e = planning.assumptions, planning.effect
    if e is None or a.question == "width":
        return []
    least, here = _least(a), planning.groups[0]
    most = min(_most(a), max(least + 10, math.ceil(here * 2.2)))
    if _exact(a) and a.design != "two_proportions" and most <= 400:
        points = most                           # its ups and downs belong to the picture
    sizes = sorted({least, here, most, *np.unique(np.linspace(least, most, points).round()
                                                  .astype(int)).tolist()})
    return [(part, [(n, power(a, n, part)) for n in sizes])
            for part in (_scaled(a, e, share) for share in parts)]


def what_if(planning: Planning, parts=(1.0, 0.9, 0.8, 0.7, 0.6, 0.5)) -> list[tuple]:
    """How the answer hangs on the assumption: [(effect, power with the people
    planned, people of the first group that this effect would need or None)]."""
    a, e = planning.assumptions, planning.effect
    if e is None or a.question == "width":
        return []
    found = []
    for share in parts:
        part = _scaled(a, e, share)
        try:
            needed = _settled(lambda n: power(a, n, part), a.power, _least(a), _most(a)) if _exact(a) \
                else _first(lambda n: power(a, n, part) >= a.power, _least(a))
        except Problem:
            needed = None
        found.append((part, power(a, planning.groups[0], part), needed))
    return found


__all__ = ["Assumptions", "DESIGNS", "Effect", "FIELDS", "Planning", "Problem", "QUESTIONS", "WAYS",
           "curves", "detectable", "effect", "half_width", "newcombe", "people", "plan", "power",
           "recruit", "what_if", "wilson"]
