"""How many decimals a number of a result is written with (docs D40).

The engine writes a p value with three decimals and most other numbers with
two; those of a regression, of a factor analysis and of some effect sizes have
three. Guides for theses, and APA 7, ask for two and allow three for p. So a
report is written inside :func:`at_most`: the functions that wrote the texts of
a result write them once more, and each number is rounded once, from its exact
value. Rounding the finished text could be wrong by one: 0.3449 is written
0.345, and that would become 0.35.

Outside :func:`at_most` every number is what it always was.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar

TWO = 2                         # what a report has, unless the researcher chooses otherwise
CALCULATED = "calculated"       # the other choice: as the engine writes them
# A number that is zero with so many decimals is one that a computer could not
# reach exactly, such as the mean of a standardized variable.
FINEST = 6

_MOST: ContextVar[int | None] = ContextVar("decimals", default=None)


@contextmanager
def at_most(most: int | None):
    """Numbers written in this block have at most ``most`` decimals, but for
    p values; None: as many as the engine gives them."""
    token = _MOST.set(most)
    try:
        yield
    finally:
        _MOST.reset(token)


def wanted() -> int | None:
    return _MOST.get()


def number(value: float, usual: int = 3, sign: str = "", finest: int = FINEST) -> str:
    """A coefficient or a bound of its interval, which the engine writes with
    ``usual`` decimals. In a report one that is not zero is never written 0.00:
    it keeps its first digit, so that 0.003 is not taken for nothing."""
    most = _MOST.get()
    if most is None:
        return f"{value:{sign}.{usual}f}"
    fewest = min(usual, most)
    for places in range(fewest, finest + 1):
        text = f"{value:{sign}.{places}f}"
        if float(text) != 0:
            return text
    return f"{0:.{fewest}f}"


def size(value: float, usual: int = 3, sign: str = "") -> str:
    """The size of an effect or a share, such as η² or R²: 0.003 stays here
    too, but nothing finer than the engine writes, for it has no unit that
    could make 0.0001 matter."""
    return number(value, usual, sign, finest=usual)


def cell(value: float, usual: int = 3, sign: str = "") -> str:
    """A number among others of its kind, such as a loading or a correlation
    in a matrix: in a report all have the same decimals, and zero has no sign."""
    most = _MOST.get()
    if most is None:
        return f"{value:{sign}.{usual}f}"
    text = f"{value:{sign}.{min(usual, most)}f}"
    return text if float(text) != 0 else f"{0:.{min(usual, most)}f}"
