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


__all__ = ["DIGITS", "EXACT", "nothing_left", "places", "tidy"]
