"""Intervals of a proportion, and of what two proportions differ by (docs D55).

One place for all of them: a question with several answers (D42), the tests of
proportions, McNemar's test and the sign test take their intervals from here.
Every function takes counts and gives shares between 0 and 1.

==========================  ===================================================
What                        Method
==========================  ===================================================
one share                   Wilson (1927); Clopper & Pearson (1934), exact
difference, two groups      Newcombe (1998a), method 10: Wilson's limits added
                            in squares
ratio, two groups           Koopman (1984), asymptotic score
odds ratio, two groups      Miettinen & Nurminen (1985), asymptotic score
difference, the same people Newcombe (1998b), method 10
==========================  ===================================================

None of them is the textbook interval (estimate ± 1.96 standard errors), which
goes below 0 % and above 100 % and is too narrow for small samples and for
shares near an end. A zero in the table is no special case: a limit that does
not exist is 0 or infinite, never a made-up number.

The methods are compared with R's ``contingencytables`` (the programs of
Fagerland, Lydersen & Laake, 2017) in ``tests/test_proportions.py``.
"""

from __future__ import annotations

import math

from lazy_module import OnFirstUse

# Read when an interval first needs it: the program starts without SciPy (D20).
stats = OnFirstUse("scipy.stats")
optimize = OnFirstUse("scipy.optimize")

Z95 = 1.959963984540054
LEVEL = 0.95
INFINITE = math.inf


def _counts(*pairs) -> None:
    for count, n in pairs:
        if n < 1 or not 0 <= count <= n or int(count) != count or int(n) != n:
            raise ValueError("A proportion needs a whole number of cases out of at least one.")


# -------------------------------------------------------------- one proportion
def wilson(count: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Wilson's (1927) score interval of a proportion: unlike the one of the
    textbook, it stays between 0 and 1 and holds for small numbers too."""
    share, square = count / n, z * z
    middle = (share + square / (2 * n)) / (1 + square / n)
    half = z * math.sqrt(share * (1 - share) / n + square / (4 * n * n)) / (1 + square / n)
    return (0.0 if count == 0 else max(0.0, middle - half),
            1.0 if count == n else min(1.0, middle + half))


def clopper_pearson(count: int, n: int, level: float = LEVEL) -> tuple[float, float]:
    """The exact interval (Clopper & Pearson, 1934): the values that a
    two-sided binomial test with equal tails does not reject. It is at least
    as wide as it has to be."""
    _counts((count, n))
    tail = (1 - level) / 2
    return (0.0 if count == 0 else float(stats.beta.ppf(tail, count, n - count + 1)),
            1.0 if count == n else float(stats.beta.ppf(1 - tail, count + 1, n - count)))


# ------------------------------------------------- two independent proportions
def newcombe(x1: int, n1: int, x2: int, n2: int, z: float = Z95) -> tuple[float, float]:
    """The hybrid score interval of p1 − p2 (Newcombe, 1998a, method 10)."""
    _counts((x1, n1), (x2, n2))
    p1, p2 = x1 / n1, x2 / n2
    (l1, u1), (l2, u2) = wilson(x1, n1, z), wilson(x2, n2, z)
    return (p1 - p2 - math.hypot(p1 - l1, u2 - p2), p1 - p2 + math.hypot(u1 - p1, p2 - l2))


def _root(outside, start: float) -> float:
    """Where ``outside`` (negative inside the interval) becomes zero on the way
    from ``log`` ``start`` outwards; the sign of the way is in ``outside``."""
    step, near, far = 0.5, start, start
    for _ in range(80):
        far += math.copysign(step, outside.way)
        if outside(far) > 0:
            return optimize.brentq(outside, near, far, xtol=1e-13, rtol=8.9e-16, maxiter=200)
        near, step = far, step * 1.6
    return math.copysign(INFINITE, outside.way)


class _Outside:
    """How far a score statistic at ``exp(x)`` is beyond its limit."""

    def __init__(self, statistic, limit: float, way: int):
        self.statistic, self.limit, self.way = statistic, limit, way

    def __call__(self, x: float) -> float:
        return self.statistic(math.exp(x)) - self.limit


def _limits(statistic, estimate: float, square: float) -> tuple[float, float]:
    """(low, high) of a ratio whose score statistic is ``statistic``: 0 at the
    estimate, and it grows towards both ends."""
    inside = 0.0 if estimate in (0, INFINITE) else math.log(estimate)
    if estimate == 0:                       # begins inside: where the statistic is small
        while statistic(math.exp(inside)) > square:
            inside -= 1
    elif estimate == INFINITE:
        while statistic(math.exp(inside)) > square:
            inside += 1
    low = 0.0 if estimate == 0 else math.exp(_root(_Outside(statistic, square, -1), inside))
    high = INFINITE if estimate == INFINITE else \
        math.exp(_root(_Outside(statistic, square, 1), inside))
    return low, high


def koopman(x1: int, n1: int, x2: int, n2: int, z: float = Z95) -> tuple[float, float]:
    """The asymptotic score interval of p1 / p2 (Koopman, 1984). Without any
    case in both groups nothing is known about the ratio: (0, ∞)."""
    _counts((x1, n1), (x2, n2))
    if x1 == x2 == 0:
        return 0.0, INFINITE
    total, cases = n1 + n2, x1 + x2

    def statistic(ratio: float) -> float:
        # The most likely shares when p1 = ratio · p2.
        b = ratio * (n1 + x2) + x1 + n2
        p2 = 2 * cases / (b + math.sqrt(max(0.0, b * b - 4 * ratio * total * cases)))
        p1 = min(ratio * p2, 1.0)
        found = 0.0
        for x, n, p in ((x1, n1, p1), (x2, n2, p2)):
            found += _squared(x - n * p, n * p * (1 - p))
        return found

    estimate = INFINITE if x2 == 0 else (x1 / n1) / (x2 / n2)
    return _limits(statistic, estimate, z * z)


def odds_ratio(x1: int, n1: int, x2: int, n2: int) -> float:
    """The odds ratio of the sample; NaN when it is 0/0."""
    up, down = x1 * (n2 - x2), (n1 - x1) * x2
    return math.nan if up == down == 0 else INFINITE if down == 0 else up / down


def miettinen_nurminen(x1: int, n1: int, x2: int, n2: int, z: float = Z95) -> tuple[float, float]:
    """The asymptotic score interval of the odds ratio (Miettinen & Nurminen,
    1985), with their factor N / (N − 1) of the variance."""
    _counts((x1, n1), (x2, n2))
    total, cases = n1 + n2, x1 + x2
    estimate = odds_ratio(x1, n1, x2, n2)
    if math.isnan(estimate) or cases in (0, total):
        return 0.0, INFINITE

    def statistic(ratio: float) -> float:
        # The most likely shares when the odds differ by this ratio.
        a, b = n2 * (ratio - 1), n1 * ratio + n2 - cases * (ratio - 1)
        root = math.sqrt(max(0.0, b * b + 4 * a * cases))
        p2 = 2 * cases / (b + root)             # the same as (−b + √) / 2a, and for a = 0 too
        p1 = p2 * ratio / (1 + p2 * (ratio - 1))
        within = 1 / _spread(n1, p1) + 1 / _spread(n2, p2)
        return (x1 - n1 * p1) ** 2 * within * (total - 1) / total

    return _limits(statistic, estimate, z * z)


def _spread(n: int, p: float) -> float:
    return max(n * p * (1 - p), 1e-300)


def _squared(difference: float, variance: float) -> float:
    if abs(difference) < 1e-12:
        return 0.0
    return difference * difference / max(variance, 1e-300)


# ------------------------------------------- two proportions of the same people
def newcombe_paired(both: int, first: int, second: int, neither: int,
                    z: float = Z95) -> tuple[float, float]:
    """The interval of (share the second time) − (share the first time) for the
    same people (Newcombe, 1998b, method 10): ``first`` and ``second`` are the
    people who have it only the first and only the second time."""
    n = both + first + second + neither
    _counts((both, n), (first, n), (second, n), (neither, n))
    was, now = both + first, both + second
    p1, p2 = was / n, now / n
    (l1, u1), (l2, u2) = wilson(was, n, z), wilson(now, n, z)
    margins = was * (n - was) * now * (n - now)
    if margins == 0:
        phi = 0.0
    else:                                       # the correlation, corrected for continuity
        cross = both * neither - first * second
        phi = (max(cross - n / 2, 0.0) if cross > 0 else cross) / math.sqrt(margins)

    def far(one: float, other: float) -> float:
        return math.sqrt(max(0.0, one * one - 2 * phi * one * other + other * other))

    return p2 - p1 - far(p2 - l2, u1 - p1), p2 - p1 + far(u2 - p2, p1 - l1)


def odds_of(limits: tuple[float, float]) -> tuple[float, float]:
    """The limits of a share as limits of its odds p / (1 − p)."""
    return tuple(INFINITE if p >= 1 else p / (1 - p) for p in limits)
