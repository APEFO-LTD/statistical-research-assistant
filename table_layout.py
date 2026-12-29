"""How a table fits on a page of the Word report.

Word gives every column of a table the same width and breaks the words that
do not fit: *korekcij-a*, *study_ho-urs*, *[-0.31, --0.01]*. Here each column
is at least as wide as its longest word, and what is left of the page goes to
the columns whose cells would otherwise need several lines. A table too wide
for that is set in smaller type, and one that is still too wide goes on a
page turned on its side.

The widths of the letters are those of Times New Roman, the usual type of a
report; another one is ``wider`` by a factor. They only have to be right
enough to choose a width: Word sets the text itself.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata

# Thousandths of the type size (the metrics of Times Roman).
_WIDTHS = {
    **dict.fromkeys("0123456789$_–", 500), **dict.fromkeys(".,", 250), **dict.fromkeys(":;/ij", 278),
    " ": 250, "-": 333, "−": 564, "=": 564, "+": 564, "<": 564, ">": 564, "×": 564, "±": 564,
    "(": 333, ")": 333, "[": 333, "]": 333, "%": 833, "—": 1000, "→": 1000, "|": 200, "’": 333,
    "“": 444, "”": 444, "«": 500, "»": 500, "²": 300,
    **dict.fromkeys("acez", 444), **dict.fromkeys("bdghknopquvxy", 500), "f": 333, "l": 278,
    "m": 778, "r": 333, "s": 389, "t": 278, "w": 722,
    **dict.fromkeys("ADGHKNOQUVXY", 722), **dict.fromkeys("BCR", 667), **dict.fromkeys("EFLPSTZ", 600),
    "I": 333, "J": 389, "M": 889, "W": 944,
    **dict.fromkeys("жмшщыюфЖМШЩЫЮФ", 800),
}
_OTHER = 540
_PADDING = 0.16                       # inches: what Word leaves beside the text of a cell
_LONGEST_LINE = 2.4                   # inches: a longer cell is meant to wrap
_LINE = 1.15                          # a line of text, in its type size
# Where a line may break: at a space, but not inside an interval, a pair of
# degrees of freedom (2, 153) or a statement (< 0,001), and after a dash
# between two words (Šapiro–Vilka).
_BREAK = re.compile(r"(?<![<>=≤≥])(?<!\d[,;])\s+(?![<>=≤≥]|[^\[]*\])"
                    r"|(?<=[^\W\d_][–-])(?=[^\W\d_])")

PORTRAIT_SIZES, LANDSCAPE_SIZES = (12, 11, 10, 9), (11, 10, 9, 8, 7)


@dataclass(frozen=True)
class Layout:
    widths: tuple[float, ...]         # inches
    size: int                         # points
    landscape: bool = False
    wider: float = 1.0                # than Times New Roman


def text_width(text: str, size: float) -> float:
    """The width of ``text`` in inches."""
    letters = unicodedata.normalize("NFD", text)
    units = sum(_WIDTHS.get(letter, _OTHER) for letter in letters
                if not unicodedata.combining(letter))
    return units / 1000 * size / 72


def measure(columns, rows) -> list[tuple[float, float]]:
    """For each column the widths of its longest word and its longest cell,
    in type of one point."""
    found = []
    for place, head in enumerate(columns):
        cells = [str(head), *(str(row[place]) for row in rows if place < len(row))]
        found.append((max(text_width(word, 1) for text in cells for word in _BREAK.split(text)),
                      max(text_width(text, 1) for text in cells)))
    return found


def _lines(text: str, width: float, size: float) -> int:
    """How many lines a cell of this width needs, its words set one by one;
    ``size`` is that of Times New Roman with letters as wide."""
    count, used = 1, 0.0
    for word in _BREAK.split(text):
        needed = text_width(word, size)
        if used and used + needed > width - _PADDING:
            count, used = count + 1, 0.0
        used += needed + text_width(" ", size)
    return count


def height(columns, rows, fit: Layout) -> float:
    """About how tall the table is, in inches, single-spaced."""
    return sum(max(_lines(str(cell), width, fit.size * fit.wider)
                   for cell, width in zip(row, fit.widths))
               for row in (columns, *rows)) * fit.size * _LINE / 72


def needs(measured: list[tuple[float, float]], size: float) -> tuple[list[float], list[float]]:
    """For each column in type of ``size`` points: the least width without a
    broken word, and the width at which every cell is on one line."""
    least = [_PADDING + word * size for word, _ in measured]
    ample = [_PADDING + min(_LONGEST_LINE, cell * size) for _, cell in measured]
    return least, [max(pair) for pair in zip(least, ample)]


def layout(columns, rows, *, portrait: float, landscape: float, size: int = 12,
           wider: float = 1.0) -> Layout:
    """Widths and type size for a table on a page ``portrait`` inches wide
    between its margins (``landscape`` when it is turned), in a type no larger
    than the text's (``size``)."""
    if not columns:
        return Layout((), min(size, PORTRAIT_SIZES[0]), wider=wider)
    measured = [(word * wider, cell * wider) for word, cell in measure(columns, rows)]
    for width, sizes, turned in ((portrait, PORTRAIT_SIZES, False),
                                 (landscape, LANDSCAPE_SIZES, True)):
        for tried in (known for known in sizes if known <= size):
            least, ample = needs(measured, tried)
            if sum(least) <= width:
                return Layout(_shared(least, ample, width), tried, turned, wider)
    scale = landscape / sum(least)              # so many columns that a word must break
    return Layout(tuple(value * scale for value in least), LANDSCAPE_SIZES[-1], True, wider)


def _shared(least: list[float], ample: list[float], width: float) -> tuple[float, ...]:
    """The whole ``width`` over the columns."""
    left, wanted = width - sum(least), [b - a for a, b in zip(least, ample)]
    if sum(wanted) <= left:                     # one line for every cell, and room besides
        rest = (left - sum(wanted)) / len(least)
        return tuple(value + rest for value in ample)
    return tuple(value + left * want / sum(wanted) for value, want in zip(least, wanted))
