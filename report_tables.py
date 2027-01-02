"""The tables of a Word report: each one a table, and each one once (docs D38).

The engine writes a result as text, and in it a table is a few lines of cells,
``Intercept | 60.174 | 4.019 | …``. Most results give the same numbers as a
table too. A thesis wants a table with a number, a title and horizontal lines,
and the guides ask not to repeat it in the text. So, for the Word report:

* :func:`parts` takes the lines of cells out of the text and puts a table in
  their place. A table of the result that holds the same numbers is not
  written again; when the text has more columns (a standard error, an
  unadjusted p), its version is the one that stays;
* :func:`triangle` writes a correlation matrix as APA and the guides show it:
  every coefficient once, a dash on the diagonal, numbers for heads.

Nothing is calculated. Every cell is one the engine has written, and the stars
of a triangle come from the engine's own p-values.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import re

GAPS = ("\t", " | ")
DASH = "–"
LEVELS = ((0.001, "***"), (0.01, "**"), (0.05, "*"))
DESCRIBED = ("Variable", "n", "M", "SD")        # the second table of a correlation table (D55)
# The eigenvalues of a factor analysis are the one table without heads.
EIGENVALUES = ("Component", "Eigenvalue", "Simulated 95th percentile")
# What a regression says of itself: "Multiple linear regression: y ~ a + b".
_MODEL = re.compile(r"^[^|:]+: \S.* ~ \S.*$")
_P = re.compile(r"p (?:= )?(?=[<>]|[\d.])")


@dataclass(frozen=True)
class ReportTable:
    title: str
    columns: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    note: str = ""


def _table(table) -> ReportTable:
    return ReportTable(str(table.title or ""), tuple(map(str, table.columns)),
                       tuple(tuple(map(str, row)) for row in table.rows))


def _cells(line: str) -> tuple[str, ...]:
    """The cells of one line; an empty last cell may have lost its space."""
    line += " " if line.endswith(" |") else ""
    return next((tuple(line.split(gap)) for gap in GAPS if line.count(gap) > 1), ())


def _block(lines: list[str], at: int) -> list[tuple[str, ...]]:
    """The lines of cells that begin at ``at``: a head and its rows, or nothing."""
    rows = []
    while at < len(lines) and (cells := _cells(lines[at])) and \
            (not rows or len(cells) == len(rows[0])):
        rows.append(cells)
        at += 1
    if len(rows) > 1 and re.fullmatch(r"Component \d+", rows[0][0]) and len(rows[0]) == 3:
        return [EIGENVALUES, *rows]
    return rows if len(rows) > 1 and not any("=" in cell for cell in rows[0]) else []


def _plain(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace(DASH, "-").replace("−", "-")).strip()


def _same(block: ReportTable, table: ReportTable) -> bool:
    """The same table: the same rows by name, and a column with the same numbers."""
    if [_plain(row[0]) for row in block.rows] != [_plain(row[0]) for row in table.rows]:
        return False
    if not all(len(row) == len(t.columns) for t in (block, table) for row in t.rows):
        return False
    columns = [{tuple(map(_plain, column)) for column in list(zip(*t.rows))[1:]}
               for t in (block, table)]
    return bool(columns[0] & columns[1])


def _without_p(table: ReportTable) -> ReportTable:
    """``p = .013`` in a column of p-values is ``.013``: the head says p."""
    columns = [tuple(_P.sub("", cell) for cell in column)
               if all(cell == "—" or _P.match(cell) for cell in column) else column
               for column in zip(*table.rows)]
    return replace(table, rows=tuple(zip(*columns)))


def _word_for_word(lines: list[str], at: int, table: ReportTable) -> bool:
    """Whether the lines from ``at`` on are this table, cell for cell."""
    return any([gap.join(row) for row in (table.columns, *table.rows)]
               == lines[at:at + len(table.rows) + 1] for gap in GAPS)


def parts(report: str, tables=()) -> tuple["str | ReportTable", ...]:
    """The text of a result and its tables, in reading order. A title keeps
    the colon it has in the text of the engine."""
    lines, left = (report or "").split("\n"), [_table(t) for t in tables]
    found: list[str | ReportTable] = []
    text: list[str] = []
    at = 0
    while at < len(lines):
        same = next((t for t in left if _word_for_word(lines, at, t)), None)
        rows = [same.columns, *same.rows] if same else _block(lines, at)
        if not rows:
            text.append(lines[at])
            at += 1
            continue
        at += len(rows) - (rows[0] is EIGENVALUES)
        block = ReportTable("", rows[0], tuple(rows[1:]))
        same = same or next((t for t in left if _same(block, t)), None)
        title = same.title if same else ""
        if text and (text[-1].endswith(":") or title and text[-1].strip() == title):
            title = text.pop()
        elif not title:                 # its model names the variables, as a title should
            title = next((line for line in reversed(text) if _MODEL.match(line)), "")
        if same is not None:
            left.remove(same)
        found += ["\n".join(text), _without_p(replace(block, title=title))]
        text = []
    found.append("\n".join(text))
    return tuple(part for part in (*found, *left)
                 if isinstance(part, ReportTable) or part.strip())


# ------------------------------------------------------------- correlations
@dataclass(frozen=True)
class Triangle:
    """The coefficients of a matrix below its diagonal, as the engine wrote
    them, with the level of each one's p, where there is one."""

    names: tuple[str, ...]
    cells: dict                       # {(row, column): (coefficient, "**")}
    levels: tuple[tuple[float, str], ...] = ()       # the levels in the table, * first
    n: tuple[int, ...] = ()           # the smallest and the largest number of pairs
    # n, M and SD of each variable, as the engine wrote them (docs D55).
    described: tuple[tuple[str, str, str], ...] = ()

    @property
    def one_n(self) -> bool:
        """Whether every mean and every correlation is of the same number of
        people, so that one N says it for the whole table."""
        return len({*map(str, self.n), *(row[0] for row in self.described)}) == 1


def _level(p: float | None) -> str:
    return next((stars for limit, stars in LEVELS if p is not None and p < limit), "")


def _number(text: str) -> float | None:
    """A p-value from the text of a table: ``< .001`` lies under it."""
    match = re.fullmatch(r"(< )?(\d*\.\d+)", text.strip())
    return None if match is None else float(match[2]) - (1e-9 if match[1] else 0)


def triangle(method: str, tables, quantities=()) -> Triangle | None:
    """The triangle of a result that is a correlation matrix, else None.

    ``quantities`` are the saved numbers of ``correlation_table``: a star needs
    the exact p, because .0497 is written ``.050``. Its p-values are the ones
    adjusted for the whole table."""
    table = next(iter(tables), None)
    if table is None:
        return None
    rows = [tuple(map(str, row)) for row in table.rows]
    if method == "matrix":
        names = tuple(map(str, table.columns[1:]))
        if [row[0] for row in rows] != list(names):
            return None
        return Triangle(names, {(i, j): (rows[i][j + 1], "")
                                for i in range(len(names)) for j in range(i)})
    # Two names, N, the coefficient, its interval, and one p or two: before the
    # adjustment and after it.
    if method != "correlation_table" or any(len(row) not in (6, 7) for row in rows):
        return None
    names = tuple(dict.fromkeys(name for row in rows for name in row[:2]))
    if len(rows) != len(names) * (len(names) - 1) // 2:
        return None
    exact = {q.key: q.p for q in quantities if q.p is not None}
    cells = {}
    for x, y, _, coefficient, _, *_, adjusted in rows:
        p = exact.get(f"{x}~{y}", _number(adjusted))
        cells[names.index(y), names.index(x)] = coefficient, _level(p)
    counts = [int(row[2]) for row in rows if row[2].isdigit()]
    used = {stars for _, stars in cells.values()}
    own = {str(row[0]): tuple(map(str, row[1:])) for other in tables[1:]
           if tuple(other.columns) == DESCRIBED for row in other.rows}
    return Triangle(names, cells, tuple(level for level in reversed(LEVELS) if level[1] in used),
                    (min(counts), max(counts)) if counts else (),
                    tuple(own[name] for name in names) if set(names) <= set(own) else ())


def written(found: Triangle, *, title: str, head: str, number: str = "{}",
            note: str = "", described: tuple[str, ...] = ()) -> ReportTable:
    """The triangle as a table: ``1. stress | –``, ``2. exam | -0.16* | –``.
    ``described``: the heads of n, M and SD, which then stand between the name
    and the coefficients (APA 7, Table 7.10); n is left out where one N is
    said for the whole table."""
    size = range(len(found.names))
    first = 1 if found.one_n else 0
    shown = described[first:] if found.described else ()
    return ReportTable(
        title, (head, *shown, *(number.format(i + 1) for i in size)),
        tuple((f"{i + 1}. {found.names[i]}", *(found.described[i][first:] if shown else ()),
               *("".join(found.cells.get((i, j), ("—", ""))) if j < i else DASH if j == i else ""
                 for j in size)) for i in size), note)
