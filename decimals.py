"""How many decimals a number of a result is written with (docs D40).

The engine writes a p value with three decimals and most other numbers with
two; those of a regression, of a factor analysis and of some effect sizes have
three. Guides for theses, and APA 7, ask for two and allow three for p. So a
report is written inside :func:`at_most`: the functions that wrote the texts of
a result write them once more, and each number is rounded once, from its exact
value. Rounding the finished text could be wrong by one: 0.3449 is written
0.345, and that would become 0.35.

Outside :func:`at_most` every number is what it always was.

A p value has three decimals in a report too. Only one that they would put on
a level of significance has more (:func:`p_value`, docs D41).
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar

TWO = 2                         # what a report has, unless the researcher chooses otherwise
CALCULATED = "calculated"       # the other choice: as the engine writes them
# A number that is zero with so many decimals is one that a computer could not
# reach exactly, such as the mean of a standardized variable.
FINEST = 6

# The levels at which the program calls a result significant: its tests use .05,
# and a table of correlations has stars for .01 as well. (Below .001 a p value
# is written "< .001", so that one cannot be mistaken.)
LEVELS = (0.05, 0.01)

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


def p_value(value: float) -> str:
    """A p value with three decimals. One that is not .05 but would be written
    0.050 keeps the decimals that show on which side of .05 it is: 0.0497 is
    significant at that level and 0.0503 is not, and nobody could see why if
    both were 0.050. The same goes for .01."""
    text = f"{value:.3f}"
    if float(text) not in LEVELS or value == float(text):
        return text
    for places in range(4, 8):
        exact = f"{value:.{places}f}"
        if float(exact) not in LEVELS:
            return exact
    return text


def p_text(value: float) -> str:
    """``p = 0.013``; a p value is never written as zero."""
    if value < 0.001:
        return "p < 0.001"
    return f"p = {p_value(value)}"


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
