"""Numbers without the noise of the computer's arithmetic.

48.2 − 43.2 and 53.2 − 48.2 are both 5 to a person. A processor keeps about 16
digits of every number, and to it the two differ in the last of them. Where
only the size of a difference or a sum matters, this does nothing; where equal
ones count, as in ranks, or where everybody changed by the same, it decides
the result. :func:`tidy` leaves those last digits out.

How large the noise is goes with the size of the numbers and not with a unit:
a fixed number of decimals would take concentrations in mol/L for equal and
leave the noise of large incomes in.
"""

from __future__ import annotations

import math

import numpy as np

DIGITS = 14                 # of 15.95: enough for every measurement, and coarser than the noise of a sum


def places(*inputs) -> int | None:
    """To how many decimals a sum or a difference of these numbers can be
    known. None: there is no number other than 0."""
    largest = max((float(np.max(np.abs(part))) for part in map(np.asarray, inputs) if part.size), default=0.0)
    if not 0 < largest < math.inf:
        return None
    return DIGITS - 1 - math.floor(math.log10(largest))


def tidy(values, *inputs) -> np.ndarray:
    """``values``, sums or differences of ``inputs``, without that noise."""
    values = np.asarray(values, dtype=float)
    decimals = places(*(inputs or (values,)))
    return values if decimals is None else np.round(values, decimals)


# What a model of an outcome that is calculated from its predictors has to say.
EXACT = ("The model gives the outcome exactly: nothing is left over. Its standard errors, tests and checks "
         "describe rounding errors only. Is the outcome calculated from these variables, as a total is from "
         "its parts?")


def nothing_left(residuals, outcome) -> bool:
    """Whether a model leaves only rounding errors of the outcome over."""
    left, y = np.asarray(residuals, dtype=float), np.asarray(outcome, dtype=float)
    size = float(np.sqrt(np.mean(left ** 2)))
    return size <= 1e-9 * float(np.std(y)) or size <= 1e-14 * float(np.max(np.abs(y)))


# A person with a leverage of 1 alone decides a coefficient. The model gives the
# answer of this person exactly: 0 is left over, and Cook's distance and HC3
# divide it by 0 as well. What a processor makes of 0/0 is noise. R's sandwich
# package draws the line at the same place.
_ALONE = 1 - 1e-8
ALONE = ("{n} person(s) alone decide a coefficient: the only one of a category, or the only one with another "
         "value. The model gives their answer exactly, the coefficient rests on them, and Cook's distance is "
         "not defined for them.")
NO_ROBUST = ("Robust standard errors (HC3) cannot be calculated: {n} person(s) alone decide a coefficient, as "
             "the only one of a category or the only one with another value, and nothing is left over for them. "
             "Join the category with another one, or leave the variable out.")


def alone(leverage) -> np.ndarray:
    return np.asarray(leverage, dtype=float) > _ALONE


def influence(model) -> tuple[np.ndarray, np.ndarray, int]:
    """Cook's distances of a fitted model of statsmodels (nan for a person who
    alone decides a coefficient), the leverages, and how many such people."""
    with np.errstate(all="ignore"):
        found = model.get_influence()
        leverage = np.array(found.hat_matrix_diag, dtype=float)
        cooks = np.array(found.cooks_distance[0], dtype=float)
    deciding = alone(leverage)
    cooks[deciding], leverage[deciding] = np.nan, 1.0
    return cooks, leverage, int(deciding.sum())


__all__ = ["ALONE", "DIGITS", "EXACT", "NO_ROBUST", "alone", "influence", "nothing_left", "places", "tidy"]
