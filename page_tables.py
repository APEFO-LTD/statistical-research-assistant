"""The tables of a page, read from where their text and rules stand (docs D53).

A PDF and a scan have no tables, only words and lines at places. Read line
by line, the rows of a questionnaire table are told apart by their item
numbers, and a table that prints none was not read at all. This module gives
such a page what a Word file has: rows of cells. :mod:`table_forms` then says
which of these tables are questionnaire forms, by the same rules for both.

1. **Ruled tables.** The rules are found on the picture of the page, so it
   does not matter how a program draws them, and a scan is read like a
   digital PDF. What the rules enclose is a cell; a cell over several columns
   or rows is one, as in Word.
2. **Tables without rules between their columns** are found by their answers:
   the same codes or boxes, in the same columns, at the end of three or more
   lines. Rules between the rows and shaded rows part them. Where there are
   none, the room between the lines does, and where that is even, the place
   of the answers beside the lines of their statement. A table for which none
   of this holds is not read.
3. **Scans** (:func:`settled`). OCR reads the same printed "2" as "2", "|2" or
   "ai" and an empty box as "O" or a whole word. An answer cell has what most
   rows of its column show: a code only where most of them do, and otherwise
   an empty box. The wording of the statements is not touched.

Nothing is read here that is not printed: a cell keeps its text line by line.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from statistics import median
from typing import Iterable
import re

from ocr_layout import BBox, OCRPage, OCRWord, box_center, union_box

MIN_ROWS = 3
MAX_COLUMNS = 14
PICTURE_DPI = 110            # of the picture on which the rules of a PDF page are found
_RULE_INCH = 0.045           # a rule is at most this thick (a little over 1 mm)
_CONTRAST = 24               # grey levels by which a rule differs from its surroundings
_MIN_RULE_INCH = 0.16        # the shortest rule: the side of a narrow answer cell
_LONG_RULE_INCH = 0.9        # no word has serifs that stand in a line as long as this
_MIN_CELL_INCH = 0.09

MARKS = frozenset("○◯◦●□☐■▢◻◽⬜❍❏❑⃝")
_CODE = re.compile(r"-?\d{1,2}$")
_NUMBER = re.compile(r"\d{1,3}\s*[.):]?$")


@dataclass(frozen=True)
class Cell:
    """What stands between the rules, or in a column of a table without them."""
    lines: tuple[str, ...]
    words: tuple[OCRWord, ...]
    box: BBox                    # of the cell
    first: int = 0               # the columns that it stands in
    last: int = 0

    @property
    def text(self) -> str:
        return "\n".join(self.lines)


@dataclass(frozen=True)
class TableRow:
    cells: tuple[Cell, ...]      # one for each column; a cell over several stands in each
    top: float
    bottom: float


@dataclass(frozen=True)
class PageTable:
    page: int
    box: BBox
    rows: tuple[TableRow, ...]
    columns: tuple[tuple[float, float], ...]
    ruled: bool                  # rules enclose the cells
    parted: bool = True          # rules, shading or room part the rows
    answers: int = 0             # columns for the answers, the last ones (0: not known)

    @property
    def texts(self) -> tuple[tuple[str, ...], ...]:
        return tuple(tuple(cell.text for cell in row.cells) for row in self.rows)


# ------------------------------------------------------------ rules on a picture
def _runs(mask, shortest: int):
    """The pixels of the rows of ``mask`` that stand in a run of this length."""
    import numpy as np

    from ocr_rules import _run_lengths

    found = np.zeros_like(mask)
    rows = np.flatnonzero(mask.sum(axis=1) >= shortest)
    if rows.size:
        found[rows] = _run_lengths(mask[rows]) >= shortest
    return found


def _thin(gray, size: int, light: bool = False):
    """Where a level line that is thinner than ``size`` pixels stands: darker
    (lighter) than what is above and below it."""
    import numpy as np

    height, width = gray.shape
    found = np.zeros(gray.shape, bool)
    if height <= 2 * size:
        return found
    values = gray.astype(np.int16)
    if light:
        values = 255 - values
    middle = values[size:-size]
    near = sorted({2, (size + 2) // 2, size})
    above = np.maximum.reduce([values[size - k:height - size - k] for k in near])
    below = np.maximum.reduce([values[size + k:height - size + k] for k in near])
    found[size:-size] = np.minimum(above, below) - middle > _CONTRAST
    return found


def without_text(gray, boxes):
    """The picture without its letters: the serifs of a word stand in a line
    like a rule. ``boxes``: what the letters cover, as fractions of the page."""
    import numpy as np

    gray = np.array(gray)
    height, width = gray.shape
    for x0, y0, x1, y1 in boxes:
        left, top = max(0, int(x0 * width) - 1), max(0, int(y0 * height) - 1)
        right, bottom = min(width, int(x1 * width) + 2), min(height, int(y1 * height) + 2)
        around = gray[top:bottom, max(0, left - 1):right + 1]
        if around.size:
            gray[top:bottom, left:right] = around.max()
    return gray


def rule_masks(gray, dpi: float, *, letters: Iterable[BBox] = (), scanned: bool = False):
    """``(horizontal, vertical, edges)``: the pixels of the rules of a page,
    and the upper and lower edges of its shaded bands. ``gray``: a 2-D uint8
    array; ``letters``: where its letters stand."""
    import numpy as np

    gray = np.ascontiguousarray(gray)
    height, width = gray.shape
    size = max(2, int(round(dpi * _RULE_INCH)))
    if scanned:
        # The rules of a scan are rarely quite level, and it has specks: only
        # long, nearly straight ones, as they are whitened for the OCR.
        from ocr_rules import INK, _horizontal_rules

        ink = gray < INK
        level = _horizontal_rules(ink, min_length=int(width * 0.12), max_thickness=float(size))
        upright = _horizontal_rules(np.ascontiguousarray(ink.T), min_length=int(dpi * 0.3),
                                    max_thickness=float(size)).T
        # The sides of one low row are short: they go from rule to rule.
        reach = max(3, int(dpi * 0.05))
        for x0, y0, x1, y1 in _segments(upright.T, int(dpi * 0.3)):
            beside = slice(max(0, x0 - reach), x1 + reach)
            if y1 - y0 < dpi * 0.55 and not all(
                    level[max(0, y - reach):y + reach + 1, beside].any() for y in (y0, y1)):
                upright[y0:y1, x0:x1] = False
        return level, upright, np.zeros_like(level)
    bare = without_text(gray, letters)
    level, upright, edges = (np.zeros(gray.shape, bool) for _ in range(3))
    rows, columns = np.flatnonzero((bare < 250).any(axis=1)), np.flatnonzero((bare < 250).any(axis=0))
    if rows.size < 2 or columns.size < 2:
        return level, upright, edges
    margin = 2 * size + 1
    area = (slice(max(0, rows[0] - margin), rows[-1] + margin + 1),
            slice(max(0, columns[0] - margin), columns[-1] + margin + 1))
    drawn, bare = gray[area], bare[area]
    shortest = max(12, int(dpi * _MIN_RULE_INCH))
    long, high = int(dpi * _LONG_RULE_INCH), int(dpi * 0.3)
    dark = float((bare < 200).mean()) > 0.02               # filled cells can have light rules
    level[area] = _level_rules(drawn, bare, size, shortest, long, None, dark)
    upright[area] = _level_rules(np.ascontiguousarray(drawn.T), np.ascontiguousarray(bare.T), size,
                                 shortest, high, level[area].T, dark).T
    steps = np.zeros(bare.shape, bool)
    steps[1:] = np.abs(np.diff(bare.astype(np.int16), axis=0)) >= 8
    edges[area] = _runs(steps, int(width * 0.25)) & ~level[area]
    return level, upright, edges


def _level_rules(drawn, bare, size: int, shortest: int, long: int, across, dark: bool):
    """The level rules of a picture: short ones as they stand without the
    letters (``bare``), long ones where letters may touch them (``drawn``).
    ``across``: the rules that cross them, where neither is thin."""
    import numpy as np

    from ocr_rules import _run_lengths

    across = np.zeros(bare.shape, bool) if across is None else across
    thin = _thin(bare, size)
    found = _runs(thin | across, shortest) & thin
    if dark:
        thin = _thin(bare, size, light=True)
        found |= _runs(thin | across, 3 * shortest) & thin
    # A rule that letters touch has a piece left where none does.
    rows = np.flatnonzero(found.any(axis=1))
    if rows.size:
        near = np.unique(np.clip(np.concatenate([rows - 1, rows, rows + 1]), 0, len(found) - 1))
        thin = _thin(drawn, size)[near]
        # "p" and "ļ" make the rule thick where they touch it.
        thin |= (_run_lengths(~thin) <= 3 * size) & ~thin & (drawn[near] < 200)
        found[near] |= _runs(thin | across[near], long) & thin
    return found


def _segments(mask, shortest: int) -> list[tuple[int, int, int, int]]:
    """The level lines of a mask as ``(top, left, bottom, right)`` in pixels."""
    import numpy as np
    from scipy import ndimage

    labels, _ = ndimage.label(mask, structure=np.ones((3, 3), bool))
    found = [(ys.start, xs.start, ys.stop, xs.stop) for ys, xs in ndimage.find_objects(labels)]
    return sorted(s for s in found if s[3] - s[1] >= shortest)


def _with_ends(level, upright, reach: int):
    """The level rules, with one where three or more upright rules end at the
    same height without it: a row that goes on on the next page is drawn open."""
    height, width = level.shape
    sides = [(top, x, bottom) for x, top, _, bottom in _segments(upright.T, max(8, height // 90))]
    found = level.copy()
    for end in (0, 2):
        near: list[list[tuple[int, int, int]]] = []
        for side in sorted(sides, key=lambda s: s[end]):
            if near and side[end] - near[-1][-1][end] <= reach:
                near[-1].append(side)
            else:
                near.append([side])
        for group in near:
            left, right = min(s[1] for s in group), max(s[1] for s in group)
            y = int(median(s[end] for s in group))
            if len({s[1] // (2 * reach) for s in group}) < 3 or level[
                    max(0, y - 2 * reach):y + 2 * reach + 1, left:right].any(axis=0).mean() > 0.5:
                continue
            found[max(0, y - 2):min(height, y + 2), left:right + 2] = True
    return found


def _of_one_width(level, reach: int) -> list[list[tuple[int, int, int, int]]]:
    """The level rules that begin and end at the same places, from the top."""
    groups: list[list[tuple[int, int, int, int]]] = []
    for s in _segments(level, int(level.shape[1] * 0.2)):
        for group in groups:
            if abs(group[-1][1] - s[1]) <= reach and abs(group[-1][3] - s[3]) <= reach:
                group.append(s)
                break
        else:
            groups.append([s])
    return groups


def _with_sides(level, upright, reach: int):
    """The rules, with the left and right sides that a table is often drawn
    without: three or more level rules of the same width, one below the other,
    and no upright rule at their ends."""
    groups = _of_one_width(level, reach)
    mask = level | upright
    for group in groups:
        if len(group) < 3:
            continue
        left, right = min(s[1] for s in group), max(s[3] for s in group)
        sides = [slice(max(0, x - reach), x + reach + 1) for x in (left, right)]
        between = [(a[2], b[0]) for a, b in zip(group, group[1:]) if b[0] - a[2] > 2 * reach]
        open_ = [not between or sum(upright[top:bottom, side].any(axis=1).mean() > 0.8
                                    for top, bottom in between) <= 0.2 * len(between) for side in sides]
        for is_open, x in zip(open_, (left, max(0, right - 2))):
            if is_open:
                mask[group[0][0]:group[-1][2], x:x + 2] = True
        if any(open_):
            for s in group:                        # the rules reach the sides
                mask[(s[0] + s[2] - 1) // 2, left:right] = True
    return mask


def enclosed(mask, dpi: float) -> list[BBox]:
    """What the lines of ``mask`` enclose, as fractions of the page."""
    import numpy as np
    from scipy import ndimage

    height, width = mask.shape
    rows, columns = np.flatnonzero(mask.any(axis=1)), np.flatnonzero(mask.any(axis=0))
    if rows.size < 3 or columns.size < 3:
        return []
    top, left = max(0, rows[0] - 3), max(0, columns[0] - 3)
    walls = np.pad(mask[top:rows[-1] + 4, left:columns[-1] + 4], 1)
    walls[1:] |= walls[:-1].copy()
    walls[:-1] |= walls[1:].copy()
    walls[:, 1:] |= walls[:, :-1].copy()
    walls[:, :-1] |= walls[:, 1:].copy()
    labels, count = ndimage.label(~walls)
    if count < 2:
        return []
    sizes = np.bincount(labels.ravel())
    smallest = dpi * _MIN_CELL_INCH
    found = []
    for index, (ys, xs) in enumerate(ndimage.find_objects(labels), 1):
        high, wide = ys.stop - ys.start, xs.stop - xs.start
        if (high < smallest or wide < smallest or ys.start == 0 or xs.start == 0
                or ys.stop == labels.shape[0] or xs.stop == labels.shape[1]
                or sizes[index] < 0.8 * high * wide):
            continue
        x, y = left - 1, top - 1
        found.append(((xs.start + x) / width, (ys.start + y) / height,
                      (xs.stop + x) / width, (ys.stop + y) / height))
    return found


# ------------------------------------------------------------------ ruled tables
def _next_to(a: BBox, b: BBox, reach_x: float, reach_y: float) -> bool:
    """The two cells share a side."""
    beside = min(a[3], b[3]) - max(a[1], b[1]) > reach_y
    below = min(a[2], b[2]) - max(a[0], b[0]) > reach_x
    return (beside and (abs(a[2] - b[0]) <= reach_x or abs(b[2] - a[0]) <= reach_x)
            or below and (abs(a[3] - b[1]) <= reach_y or abs(b[3] - a[1]) <= reach_y))


def _tables_of(cells: list[BBox], reach_x: float, reach_y: float) -> list[list[BBox]]:
    """The cells that touch each other, table by table."""
    left = sorted(cells, key=lambda c: (c[1], c[0]))
    tables = []
    while left:
        table, open_ = [left.pop(0)], [0]
        while open_:
            cell = table[open_.pop()]
            near = [c for c in left if _next_to(cell, c, reach_x, reach_y)]
            for c in near:
                left.remove(c)
                open_.append(len(table))
                table.append(c)
        tables.append(sorted(table, key=lambda c: (c[1], c[0])))
    return tables


def _starts(values: list[float], reach: float) -> list[float]:
    found: list[list[float]] = []
    for value in sorted(values):
        if found and value - found[-1][-1] <= reach:
            found[-1].append(value)
        else:
            found.append([value])
    return [median(group) for group in found]


def _place(value: float, starts: list[float]) -> int:
    return min(range(len(starts)), key=lambda k: abs(starts[k] - value))


def lines_of(words) -> list[list[OCRWord]]:
    """Words as lines: those that stand at one height, from left to right."""
    lines: list[list[OCRWord]] = []
    for word in sorted(words, key=lambda w: box_center(w.box)[1]):
        middle, high = box_center(word.box)[1], word.box[3] - word.box[1]
        if lines:
            above = [box_center(w.box)[1] for w in lines[-1]]
            tall = max(high, *(w.box[3] - w.box[1] for w in lines[-1]))
            if middle - sum(above) / len(above) <= 0.36 * tall:
                lines[-1].append(word)
                continue
        lines.append([word])
    return [sorted(line, key=lambda w: w.box[0]) for line in lines]


# Words of answer scales, by which a word that a narrow column divides is told
# from two words below each other.
_SCALE_WORDS = frozenset("""
never almost rarely seldom sometimes occasionally fairly often very always usually once twice year
month week every day daily weekly monthly hour hours strongly disagree somewhat slightly neither agree
nor neutral undecided not at all little moderately quite a bit extremely much completely totally
partly mostly rather important unimportant satisfied dissatisfied true false yes no hardly ever good
bad poor excellent average fits fit me well describes describe applies apply likely unlikely difficult
easy know sure
nekad gandrīz reti dažreiz dažkārt bieži ļoti vienmēr parasti reizi gadā mēnesī nedēļā dienā katru dienu
pilnībā pilnīgi nepiekrītu drīzāk grūti pateikt piekrītu daļēji nemaz nedaudz diezgan daudz neatbilst
atbilst svarīgi nav nesvarīgi mazsvarīgi neapmierināts apmierināts jā nē nezinu vidēji vāji labi slikti
teicami noteikti maz stipri nedz gan
никогда почти редко иногда часто очень всегда обычно раз в год месяц неделю день каждый совершенно не
согласен согласна несогласен скорее затрудняюсь ответить полностью частично совсем нет немного довольно
сильно подходит важно неважно да знаю средне плохо хорошо отлично удовлетворён удовлетворен абсолютно
категорически верно неверно
""".split())


def _word(text: str) -> str:
    return re.sub(r"[^\w]", "", text).casefold()


def _undivided(lines: list[list[OCRWord]], wide: float, known: frozenset[str]) -> list[str]:
    """The lines of a label, with the words joined that a narrow column has
    divided: a word alone on its line that no further letter had room beside,
    and that goes on in small letters."""
    out = [" ".join(w.text for w in line) for line in lines]
    joined: list[str] = []
    for k, line in enumerate(lines):
        above = lines[k - 1] if k else None
        if above is not None and len(above) == 1 and joined and line[0].text[:1].islower() \
                and above[0].text[-1:].isalpha():
            box, own = above[0].box, line[0]
            letter = (own.box[2] - own.box[0]) / max(1, len(own.text))
            first, second = _word(joined[-1].split()[-1]), _word(own.text)
            whole = first + second
            if box[2] - box[0] + 0.8 * letter > wide and (
                    whole in known or not (first in known and second in known)):
                joined[-1] += out[k]
                continue
        joined.append(out[k])
    return joined


def with_whole_words(table: PageTable, heads: int, known: Iterable[str] = ()) -> tuple[PageTable, bool]:
    """The table with the divided words of its first rows joined, and whether
    there were any. ``known``: the words of the document."""
    known = _SCALE_WORDS | frozenset(map(_word, known))
    rows, found = list(table.rows), False
    held = [cell for row in rows[:heads] for cell in row.cells[1:] if cell.words and cell.first == cell.last]

    def wide(cell: Cell) -> float:
        """The longest line of the cells that are as wide as this one."""
        own = cell.box[2] - cell.box[0]
        return max(line[-1].box[2] - line[0].box[0] for c in held if abs(
            c.box[2] - c.box[0] - own) <= 0.15 * own for line in lines_of(c.words))

    for r in range(min(heads, len(rows))):
        cells = []
        for cell in rows[r].cells:
            lines = _undivided(lines_of(cell.words), wide(cell), known) if cell in held \
                else list(cell.lines)
            found = found or len(lines) < len(cell.lines)
            cells.append(replace(cell, lines=tuple(lines)))
        rows[r] = replace(rows[r], cells=tuple(cells))
    return replace(table, rows=tuple(rows)), found


def _cell(words, box: BBox, first: int, last: int) -> Cell:
    lines = lines_of(words)
    return Cell(tuple(" ".join(w.text for w in line) for line in lines),
                tuple(w for line in lines for w in line), box, first, last)


def _grid(page: OCRPage, boxes: list[BBox], reach_x: float, reach_y: float) -> PageTable | None:
    """A table of the cells that the rules enclose."""
    lefts = _starts([b[0] for b in boxes], reach_x)
    tops = _starts([b[1] for b in boxes], reach_y)
    if len(lefts) < 3 or len(lefts) > MAX_COLUMNS:
        return None
    rights = [median([b[2] for b in boxes if _place(b[0], lefts) == k]) for k in range(len(lefts))]
    held: list[list[Cell | None]] = [[None] * len(lefts) for _ in tops]
    area = union_box(boxes)
    inside = [w for w in page.words if area[0] <= box_center(w.box)[0] <= area[2]
              and area[1] <= box_center(w.box)[1] <= area[3]]
    for box in boxes:
        first, top = _place(box[0], lefts), _place(box[1], tops)
        last = max(k for k, left in enumerate(lefts) if left < box[2] - reach_x)
        end = max(k for k, start in enumerate(tops) if start < box[3] - reach_y)
        words = [w for w in inside if box[0] <= box_center(w.box)[0] <= box[2]
                 and box[1] <= box_center(w.box)[1] <= box[3]]
        cell = _cell(words, box, first, last)
        for r in range(top, end + 1):
            for c in range(first, last + 1):
                held[r][c] = held[r][c] or cell
    bottoms = [*tops[1:], area[3]]
    rows = []
    for r, cells in enumerate(held):
        if all(cell is None for cell in cells):
            continue
        rows.append(TableRow(tuple(
            cell or Cell((), (), (lefts[c], tops[r], rights[c], bottoms[r]), c, c)
            for c, cell in enumerate(cells)), tops[r], bottoms[r]))
    return PageTable(page.page_number, area, tuple(rows),
                     tuple(zip(lefts, [*lefts[1:], area[2]])), True)


# --------------------------------------------------- tables without such rules
@dataclass(frozen=True)
class _Line:
    """A line of a table: its text left of the answers, and the answers."""
    words: tuple[OCRWord, ...]
    answers: tuple[OCRWord | None, ...]
    top: float
    bottom: float

    @property
    def middle(self) -> float:
        return (self.top + self.bottom) / 2


def is_answer(text: str) -> bool:
    """A printed code or an empty box: what a cell for an answer holds."""
    text = text.strip()
    return bool(text) and (bool(_CODE.match(text)) or all(ch in MARKS for ch in text))


def _tail(words, scanned: bool = False) -> list[OCRWord]:
    """The answers at the end of a line."""
    if scanned:
        words = [replace(w, text=read) if (read := ocr_answer(w.text)) else w for w in words]
    k = len(words)
    while k and is_answer(words[k - 1].text):
        k -= 1
    return list(words[k:])


_AROUND = "|[](){}!/\\'\"`´‘’“”„«»°*.,:;_~^-–—"


def ocr_answer(text: str) -> str | None:
    """What an answer cell of a scan holds: its code, a mark ("☐") for what
    OCR makes of a box or a circle, "" when it is empty; None for a word."""
    text = "".join(text.split())
    code = text.strip(_AROUND)
    if _CODE.match(code):
        return code
    if len(text) > 4 or re.search(r"[^\W\d_]{3}", text) and not re.fullmatch(r"[oOоО0QС]+", code):
        return None
    return "☐" if text else ""


def usual_answers(table: PageTable) -> tuple[str, ...]:
    """What stands in the answer cells of most rows of a table."""
    tails = []
    for row in table.rows:
        said = [" ".join(cell.text.split()) for cell in row.cells[1:]]
        if len({id(cell) for cell in row.cells}) == 1 or any(
                re.search(r"[^\W\d_]{2}", text) for text in said[-2:]):
            continue                            # a heading or the head says nothing about them
        k = len(said)
        while k and is_answer(said[k - 1]):
            k -= 1
        tails.append(tuple(said[k:]))
    answered = [tail for tail in tails if tail]
    return max(answered, key=answered.count) if len(answered) >= max(1, 0.5 * len(tails)) else ()


@dataclass(frozen=True)
class _Family:
    """Lines that end with the same answers in the same columns."""
    texts: tuple[str, ...]
    centres: tuple[float, ...]
    rows: dict[int, tuple[OCRWord | None, ...]]     # the answers of each line, None: a cell is empty

    @property
    def answers_from(self) -> float:
        return min(w.box[0] for answers in self.rows.values() for w in answers[:1] if w is not None)


def _by_place(line: list[OCRWord], family: dict) -> tuple[OCRWord | None, ...] | None:
    """The answers of a scanned line by their places: nothing else stands in
    the columns of a family, whatever OCR read there."""
    centres, reach = family["centres"], 1.5 * family["reach"]
    right = [w for w in line if box_center(w.box)[0] >= centres[0] - reach]
    if 2 * len(right) < len(centres) or any(ocr_answer(w.text) is None for w in right):
        return None
    held: dict[int, OCRWord] = {}
    for word in right:
        n = min(range(len(centres)), key=lambda n: abs(centres[n] - box_center(word.box)[0]))
        if abs(centres[n] - box_center(word.box)[0]) > reach:
            return None
        held.setdefault(n, word)
    return tuple(held.get(n) for n in range(len(centres)))


def _in_one_series(a: str, b: str) -> bool:
    """Two answers of one series: 0 and 1, or two boxes."""
    if _CODE.match(a) and _CODE.match(b):
        return int(a) + 1 == int(b)
    return not _CODE.match(a) and not _CODE.match(b)


def _families(lines: list[list[OCRWord]], near: Iterable[PageTable] = (),
              scanned: bool = False) -> list[_Family]:
    """The answer columns of a page: their centres, and the lines that have
    the same answers in them. ``near``: tables of the pages before and after
    that can have a few rows here."""
    known = [(usual, [(a + b) / 2 for a, b in table.columns[-len(usual):]])
             for table in near if (usual := usual_answers(table))]
    tails = {k: tail for k, words in enumerate(lines) if (tail := _tail(words, scanned))}
    said = {k: tuple(w.text for w in tail) for k, tail in tails.items() if len(tail) >= 2}
    # The answers that most lines have come first: the head of a table can
    # print some of its codes on a line of their own.
    order = sorted(said, key=lambda k: (-list(said.values()).count(said[k]), k))
    found: list[dict] = []
    for k in order:
        tail = tails[k]
        for family in found:
            size = len(family["texts"])
            own = tail[-size:]
            if len(tail) > size and _in_one_series(tail[-size - 1].text, own[0].text):
                continue                            # of a table with one more column
            if len(own) == size and tuple(w.text for w in own) == family["texts"] and all(
                    abs(box_center(w.box)[0] - x) <= family["reach"]
                    for w, x in zip(own, family["centres"])):
                family["rows"][k] = tuple(own)
                break
        else:
            codes = [int(w.text) for w in tail if _CODE.match(w.text)]
            # "number 2 1 2 3 4": the item's own number is not an answer.
            while len(codes) == len(tail) > 2 and codes[1] != codes[0] + 1 and codes[1] in (0, 1):
                tail, codes = tail[1:], codes[1:]
            centres = [box_center(w.box)[0] for w in tail]
            room = min(b - a for a, b in zip(centres, centres[1:]))
            if room > 0:
                found.append({"texts": tuple(w.text for w in tail), "centres": centres,
                              "reach": max(0.006, min(0.02, room * 0.3)), "rows": {k: tuple(tail)}})
    kept = [f for f in found if len(f["rows"]) >= MIN_ROWS or any(
        texts == f["texts"] and all(abs(a - b) <= 0.012 for a, b in zip(columns, f["centres"]))
        for texts, columns in known)]
    taken = {k for f in kept for k in f["rows"]}
    for family in kept:                             # rows in which a cell is empty
        first, last = min(family["rows"]), max(family["rows"])
        for k, tail in tails.items():
            if k in taken or not first < k < last or len(tail) >= len(family["texts"]):
                continue
            places = [min(range(len(family["centres"])), key=lambda n: abs(
                family["centres"][n] - box_center(w.box)[0])) for w in tail]
            if len(set(places)) == len(places) and all(
                    abs(box_center(w.box)[0] - family["centres"][n]) <= family["reach"]
                    and w.text == family["texts"][n] for w, n in zip(tail, places)):
                held = dict(zip(places, tail))
                family["rows"][k] = tuple(held.get(n) for n in range(len(family["texts"])))
                taken.add(k)
        k = max(0, first - 3)
        while scanned and k < min(len(lines), max(family["rows"]) + 5):
            if k not in taken and (own := _by_place(lines[k], family)):     # OCR misread some
                family["rows"][k] = own
                taken.add(k)
            k += 1
    kept.sort(key=lambda f: min(f["rows"]))
    return [_Family(f["texts"], tuple(f["centres"]), dict(sorted(f["rows"].items()))) for f in kept]


def goes_on(above, below, wide: float) -> bool:
    """The first word of a line had no room at the end of the one above it, in
    a column of this width: the sentence goes on, and no new one begins."""
    first = below[0].box
    gaps = [b.box[0] - a.box[2] for line in (above, below) for a, b in zip(line, line[1:])]
    space = median(gaps) if gaps else 0.25 * (above[-1].box[3] - above[-1].box[1])
    return above[-1].box[2] - above[0].box[0] + space + first[2] - first[0] > wide - 0.002


def _parted(lines: list[_Line], separators: list[float], wide: float
            ) -> tuple[list[list[_Line]], bool]:
    """The lines of a table as rows, and whether that is sure.

    Rules part the rows. So does the room between them where it is larger
    than between the lines of one statement. Otherwise a line goes on in the
    next one when the next word had no room in it; and where that cannot part
    two rows, the answers do: they stand beside the first line of a statement,
    in its middle or beside its last line, in all rows alike.
    """
    pieces: list[list[_Line]] = [[]]
    for line in lines:
        if pieces[-1] and any(pieces[-1][-1].middle < y < line.middle for y in separators):
            pieces.append([])
        pieces[-1].append(line)
    rows = [piece for piece in pieces if piece and len(pieces) > 1 and _answered(piece) <= 1]
    pieces = [piece for piece in pieces if piece and piece not in rows]
    if not pieces:
        return rows, True
    found, sure = _by_room(pieces), True
    if found is None:
        found, sure = _by_wrapping(pieces, wide)
    return sorted([*rows, *found], key=lambda row: row[0].middle), sure


def _answered(row: list[_Line]) -> int:
    return sum(bool(x.answers) for x in row)


def _by_room(pieces: list[list[_Line]]) -> list[list[_Line]] | None:
    texts = [[x for x in piece if x.words] for piece in pieces]
    steps = sorted(b.middle - a.middle for text in texts for a, b in zip(text, text[1:]))
    if not all(texts):
        return None
    # The steps inside a statement and those between two rows: the widest
    # jump between two steps parts them.
    limits = [(b / a, (a + b) / 2) for a, b in zip(steps, steps[1:]) if a > 0 and b / a >= 1.12]
    for _, limit in sorted(limits, reverse=True)[:4]:
        placed: list[list[_Line]] = []
        for piece, text in zip(pieces, texts):
            rows: list[list[_Line]] = [[text[0]]]
            for a, b in zip(text, text[1:]):
                if b.middle - a.middle > limit:
                    rows.append([])
                rows[-1].append(b)
            own = _with_answers(rows, [x for x in piece if not x.words])
            if own is None:
                break
            placed += own
        else:
            if max(map(_answered, placed)) <= 1 and sum(map(_answered, placed)) >= 0.6 * len(placed):
                return placed
    return None


def _with_answers(rows: list[list[_Line]], alone: list[_Line]) -> list[list[_Line]] | None:
    """The rows, with the answers that stand between two lines of a statement."""
    for line in alone:
        home = next((row for row in rows if row[0].top <= line.middle <= row[-1].bottom), None)
        if home is None:
            return None
        home.append(line)
        home.sort(key=lambda x: x.middle)
    return rows


def _by_wrapping(pieces: list[list[_Line]], wide: float) -> tuple[list[list[_Line]], bool]:
    found: list[list[_Line]] = []
    # Where statements begin with a capital, a line in small letters goes on.
    begins = [x.words[0].text[:1] for piece in pieces for x in piece if x.words]
    capitals = sum(c.isupper() for c in begins) >= 0.5 * len(begins)
    for lines in pieces:
        text = [x for x in lines if x.words]
        if not text:
            return [[x] for piece in pieces for x in piece], False
        rows: list[list[_Line]] = [[text[0]]]
        for a, b in zip(text, text[1:]):
            small = capitals and b.words[0].text[:1].islower() and not (a.answers and b.answers)
            if not small and not goes_on(a.words, b.words, wide):
                rows.append([])
            rows[-1].append(b)
        alone = [x for x in lines if not x.words]
        placed = _with_answers(rows, [x for x in alone if any(
            row[0].top <= x.middle <= row[-1].bottom for row in rows)])
        found += sorted([*(placed or rows), *([x] for x in alone if not any(x in row for row in rows))],
                        key=lambda row: row[0].middle)
    # Where the answers stand in the rows that are certainly one.
    places = [_place_of_answers(row) for row in found if _answered(row) == 1 and len(row) > 1]
    usual = max(set(places), key=places.count) if places else "first"
    out, sure = [], not places or places.count(usual) >= 0.8 * len(places)
    for row in found:
        if _answered(row) <= 1:
            out.append(row)
        else:
            out += _cut(row, usual)
            sure = sure and bool(places)
    return out, sure


def _place_of_answers(row: list[_Line]) -> str:
    k = next(k for k, x in enumerate(row) if x.answers)
    return "first" if k == 0 else "last" if k == len(row) - 1 else "middle"


def _cut(row: list[_Line], place: str) -> list[list[_Line]]:
    """Statements that stand below each other without a sign between them."""
    answered = [k for k, x in enumerate(row) if x.answers]
    if place == "first":
        cuts = answered[1:]
    elif place == "last":
        cuts = [k + 1 for k in answered[:-1]]
    else:
        cuts, start = [], 0
        for k in answered[:-1]:
            start = min(len(row), k + 1 + sum(bool(x.words) for x in row[start:k]))
            cuts.append(start)
    bounds = [0, *cuts, len(row)]
    return [row[a:b] for a, b in zip(bounds, bounds[1:]) if a < b]


def _top(words) -> float:
    return min(w.box[1] for w in words)


def _foot(words) -> float:
    return max(w.box[3] for w in words)


def _line_height(words, scanned: bool) -> float:
    """How high the words of a page are. OCR draws its boxes around the ink,
    a digital page from the foot of "p" to the top of "b"."""
    return (1.5 if scanned else 1.0) * median(w.box[3] - w.box[1] for w in words)


_LEGEND = re.compile(r"(?:^|\s)[(]?(?:\d{1,2}|[A-ZА-ЯĀ-Ž]{1,3})[)]?\s*(?:=|(?<=\d)\s*[–-])\s*[^\W\d_]")


def _in_head(words, answers_from: float, room: float, high: float) -> bool:
    """A line of the head of a table has words over the answers, with room
    between them and what stands over the statements. A paragraph has none,
    and what explains the codes ("1 = never  2 = rarely") is no head."""
    if len(_LEGEND.findall(" ".join(w.text for w in words))) >= 2:
        return False
    tail = _tail(words)
    if len(tail) >= 2 and (len(words) - len(tail) > 4 or not any(_CODE.match(w.text) for w in tail)
                           or len(words) > len(tail) and _NUMBER.match(words[0].text)):
        return False                                # a row of the table above
    over = [k for k, w in enumerate(words) if box_center(w.box)[0] > answers_from - room / 2]
    high = max(high, median(w.box[3] - w.box[1] for w in words))
    # Where the answers stand at the left of their columns, the last words
    # over the statements can be as near as a label: the room is after them.
    last = next((k for k in over if box_center(words[k].box)[0] > answers_from), over[-1]) if over else 0
    return bool(over) and (over[0] == 0 or max(
        b.box[0] - a.box[2] for a, b in zip(words[:last + 1], words[1:last + 1])) >= 0.7 * high)


def _above(lines, first: int, answers_from: float, room: float, high: float) -> tuple[int, int]:
    """``(head, body)``: the line at which the head of a table begins, and
    the one after its last; the same number where it has none. ``first``: the
    first line with answers. Between them stands a heading in the table, or
    the beginning of its first statement."""
    k = first - 1
    near = lambda k: _top(lines[k + 1]) - _foot(lines[k]) <= max(         # noqa: E731
        1.9 * high, 0.7 * max(w.box[3] - w.box[1] for w in lines[k]))    # labels that stand upright
    inside = lambda k: max(w.box[2] for w in lines[k]) < answers_from    # noqa: E731
    while k >= max(0, first - 6) and near(k) and inside(k):
        k -= 1
    start = end = k + 1
    # Labels of more lines than others stand between their lines, and so do
    # the words over the statements. In narrow columns a label is broken into
    # syllables, and the head has many lines.
    while k >= max(0, end - 24) and near(k):
        if _in_head(lines[k], answers_from, room, high):
            if start < end and len(_tail(lines[k])) >= 2 and _top(lines[start]) - _foot(lines[k]) > 1.2 * high:
                break                   # a row of the table that ends above the heading of this one
            start = k
        elif not inside(k) or start - k > 2:
            break
        k -= 1
    while 0 < start < end and inside(start - 1) and _foot(lines[start - 1]) > _top(lines[start]) \
            + 0.25 * high:
        start -= 1
    # "How often does this / happen to you?" can end below the last label.
    while start < end < first and _top(lines[end]) - _foot(lines[end - 1]) + 0.2 * high < \
            _top(lines[end + 1]) - _foot(lines[end]):
        end += 1
    return (start, end) if start < end else (first, first)


def _columns_of(lines, high: float) -> list[list[OCRWord]]:
    """The words of a head by its columns: those of one cell stand below each
    other, and those of two cells never do."""
    phrases: list[tuple[list[float], list[OCRWord]]] = []
    for line in lines:
        for k, word in enumerate(line):
            if k and word.box[0] - line[k - 1].box[2] <= 0.6 * high:
                phrases[-1][0][1] = max(phrases[-1][0][1], word.box[2])
                phrases[-1][1].append(word)
            else:
                phrases.append(([word.box[0], word.box[2]], [word]))
    cells: list[tuple[list[float], list[OCRWord]]] = []
    for (left, right), words in sorted(phrases, key=lambda x: x[0][0]):
        if cells and left < cells[-1][0][1]:
            cells[-1][0][1] = max(cells[-1][0][1], right)
            cells[-1][1].extend(words)
        else:
            cells.append(([left, right], list(words)))
    return [words for _, words in cells]


def _groups(line: list[OCRWord], centres, high: float) -> bool:
    """A line of the head that stands over several columns at once ("How often
    in the last month?") and labels none of them."""
    phrases: list[list[OCRWord]] = []
    for word in line:
        if phrases and word.box[0] - phrases[-1][-1].box[2] <= 0.6 * high:
            phrases[-1].append(word)
        else:
            phrases.append([word])
    return any(len(p) > 1 and sum(p[0].box[0] < x < p[-1].box[2] for x in centres) > 1 for p in phrases)


def _head_rows(lines, centres, columns, high: float) -> list[TableRow]:
    """The head of a table: what stands over every column, line by line."""
    first = columns[-len(centres)][0]
    groups = [line for line in lines if _groups(line, centres, high)]
    lines = [line for line in lines if line not in groups]
    rows = []
    for line in groups:
        over = [w for w in line if box_center(w.box)[0] > first]
        beside = [w for w in line if w not in over]
        top, bottom = _top(line), _foot(line)
        cell = _cell(over, (first, top, columns[-1][1], bottom), len(columns) - len(centres),
                     len(columns) - 1)
        rows.append(TableRow((*(_cell(beside if k == len(columns) - len(centres) - 1 else (),
                                      (lo, top, hi, bottom), k, k)
                                for k, (lo, hi) in enumerate(columns[:-len(centres)])),
                              *(cell,) * len(centres)), top, bottom))
    if not lines:
        return rows
    held = _columns_of(lines, high)
    if len(held) == len(centres):
        held = [[] for _ in columns[len(centres):]] + held
    elif len(held) == len(centres) + 1:
        held = [[] for _ in columns[len(centres) + 1:]] + held
    if len(held) != len(columns):
        held = [[] for _ in columns]
        for word in (w for line in lines for w in line):
            x = box_center(word.box)[0]
            held[len(columns) - len(centres) - 1 if x < first else len(columns) - len(centres) + min(
                range(len(centres)), key=lambda k: abs(centres[k] - x))].append(word)
    top, bottom = min(map(_top, lines)), max(map(_foot, lines))
    rows.append(TableRow(tuple(_cell(words, (columns[k][0], top, columns[k][1], bottom), k, k)
                               for k, words in enumerate(held)), top, bottom))
    return rows


def _without_columns(page: OCRPage, taken: list[BBox], separators: list[tuple[float, float, float]],
                     near: Iterable[PageTable], bold: frozenset[str],
                     scanned: bool = False) -> list[PageTable]:
    """Tables whose answers stand in columns that no rule encloses."""
    words = [w for w in page.words if not any(
        b[0] <= box_center(w.box)[0] <= b[2] and b[1] <= box_center(w.box)[1] <= b[3] for b in taken)]
    lines = lines_of(words)
    if not lines:
        return []
    high = _line_height(words, scanned)
    tables: list[PageTable] = []
    families = _families(lines, near, scanned)
    highest = min((min(family.rows) for family in families), default=0)
    for family in sorted(families, key=lambda family: -len(family.rows)):
        for part in _stretches(lines, family, high):
            before = _goes_on_from(page, part, near) if highest in part.rows else None
            table = _answer_table(page, lines, part, separators, high, before, bold, scanned)
            if table is not None and not any(
                    t.box[1] < table.box[3] - 0.001 and t.box[3] > table.box[1] + 0.001 for t in tables):
                tables.append(table)
    return tables


def _stretches(lines, family: _Family, high: float) -> list[_Family]:
    """The answered lines of one table each: the head of another table, a
    paragraph or much room stands between two of them."""
    rows, limit = list(family.rows), family.answers_from
    parts, labelled = [[rows[0]]], 0
    for a, b in zip(rows, rows[1:]):
        between = [lines[k] for k in range(a + 1, b)]
        over = [line for line in between if any(
            box_center(w.box)[0] > limit and not is_answer(w.text) for w in line)]
        labelled += bool(over)
        # One line across the table can name the rows under it.
        room = max(_top(lines[k + 1]) - _foot(lines[k]) for k in range(a, b))
        if len(over) > 1 or over and len(between) > 1 or room > 7 * high:
            parts.append([])
        parts[-1].append(b)
    if labelled > 2 and labelled > 0.5 * (len(rows) - 1):
        return []       # every item prints its answers with their labels: repeated_choices
    return [replace(family, rows={k: family.rows[k] for k in part}) for part in parts if part]


def _numbers(held: list[_Line], rows: int = 0, scanned: bool = False, titled: bool = False
             ) -> tuple[list[OCRWord], float]:
    """The item numbers in a column of their own, and where the text begins.
    Of "1. I feel rested" the next line begins below the number: no column.
    ``titled``: the head says that there is one ("No."), or the page before
    has it, so one number is enough."""
    start = min(x.words[0].box[0] for x in held if x.words)
    titled = titled or any(x.words and _NUMBERS.fullmatch(x.words[0].text.rstrip(".")) for x in held[:2])
    if scanned:
        found, left = _short_column(held, start)
        if len(found) >= 0.6 * (rows or _answered(held)):
            return found, left
    found = [x.words[0] for x in held if x.words and _NUMBER.match(x.words[0].text)
             and x.words[0].box[0] <= start + 0.015]
    if len(found) < (1 if titled else 0.6 * (rows or _answered(held))) or not found:
        return [], start
    ids, right = {w.id for w in found}, max(w.box[2] for w in found)
    beside = [x.words[1].box[0] for x in held if len(x.words) > 1 and x.words[0].id in ids]
    others = [x.words[0].box[0] for x in held if x.words and x.words[0].id not in ids]
    left = median(beside or [x for x in others if x > right] or [start])
    high = median(w.box[3] - w.box[1] for w in found)
    if left <= right or left - right < 0.55 * high \
            and sum(abs(x - left) < 0.006 for x in others) < 0.5 * len(others):
        return [], start
    # What else stands in the column of the numbers is one that OCR misread.
    found += [x.words[0] for x in held if len(x.words) > 1 and x.words[0].id not in ids
              and x.words[0].box[2] <= right + 0.3 * high and x.words[1].box[0] >= left - 0.3 * high]
    return found, left


def _short_column(held: list[_Line], start: float) -> tuple[list[OCRWord], float]:
    """What stands where the numbers of a scanned table do, though OCR read
    "1s" or "We": one short word, then more room than between two words, and
    the statements all begin at the same place."""
    first = [(x.words[0], x.words[1]) for x in held if len(x.words) > 1
             and x.words[0].box[0] <= start + 0.015 and len(x.words[0].text) <= 4]
    if len(first) < 3:
        return [], start
    left = median(b.box[0] for _, b in first)
    high = median(b.box[3] - b.box[1] for _, b in first)
    found = [a for a, b in first if abs(b.box[0] - left) < 0.008 and b.box[0] - a.box[2] > 1.2 * high]
    return (found, left) if len(found) >= 0.7 * len(first) else ([], start)


def _left_out(held: list[_Line]) -> list[float]:
    """Where an item stands that has lost its number and its answers: the
    numbers of the rows around it leave out one, and a line between them
    begins like a statement."""
    found = []
    answered = [(k, int(re.match(r"\d+", x.words[0].text)[0])) for k, x in enumerate(held)
                if x.answers and x.words and _NUMBER.match(x.words[0].text)]
    for (a, n), (b, m) in zip(answered, answered[1:]):
        if m == n + 2:
            k = next((k for k in range(a + 1, b) if held[k].words
                      and held[k].words[0].text[:1].isupper()), None)
            if k is not None:
                found.append((held[k - 1].middle + held[k].middle) / 2)
    return found


def _with_heading(lines, body: int, held: list[_Line], limit: float, high: float) -> list[_Line]:
    """The line right above a table without a head when it names its first
    rows: it stands as close as the rows do, and what is above it does not."""
    above = lines[body - 1]
    room = held[0].top - _foot(above)
    steps = [b.top - a.bottom for a, b in zip(held, held[1:]) if a.words and b.words]
    if (not steps or above[-1].box[2] > limit or room > max(steps) + 0.25 * high
            or len(above) > 8 or above[-1].text[-1:] in ".?!"
            or body > 1 and _top(above) - _foot(lines[body - 2]) < room + 0.25 * high):
        return []
    return [_Line(tuple(above), (), _top(above), _foot(above))]


def _width(held: list[_Line], limit: float, bold: frozenset[str]) -> float:
    """The width of the statement column: that of its longest line. A heading
    in bold can go beyond the column."""
    said = [x for x in held if x.words and x.words[-1].box[2] <= limit]
    plain = [x for x in said if x.answers or not all(w.id in bold for w in x.words)]
    return max((x.words[-1].box[2] - x.words[0].box[0] for x in plain or said), default=0.0)


def _goes_on_from(page: OCRPage, family: _Family, near: Iterable[PageTable]) -> PageTable | None:
    """The table of the page before that has the same columns. One whose rows
    have nothing where these have answers is another table: two questionnaires
    of one width can follow each other."""
    size = len(family.centres)

    def prints_none(table: PageTable) -> bool:
        said = [[cell.text.strip() for cell in row.cells[-size:]] for row in table.rows]
        return any(not any(row) for row in said) and not any(all(map(is_answer, row)) for row in said)

    return next((t for t in near if t.page == page.page_number - 1 and len(t.columns) > size and all(
        abs((a + b) / 2 - c) <= 0.012 for (a, b), c in zip(t.columns[-size:], family.centres))
        and not prints_none(t)), None)


def _printed_again(lines, first: int, table: PageTable) -> tuple[int, int] | None:
    """``(from, to)``: the lines of the head of a table that this page prints
    again above its first answers (line ``first``)."""
    said = Counter()
    for row in table.rows[:3]:
        said.update(w.text for cell in dict.fromkeys(row.cells) for w in cell.words)
        for start in range(min(first + 1, 6)):
            words, end = Counter(), start
            while end <= first and words.total() < said.total():
                words.update(w.text for w in lines[end])
                end += 1
            if words == said:
                return start, end
    return None


def _ruled(lines, k: int, limit: float, separators) -> bool:
    """A rule over the column of the statements stands between line ``k`` and
    the one above it."""
    left = min(lines[k - 1][0].box[0], lines[k][0].box[0])
    return any(_foot(lines[k - 1]) - 0.002 <= y <= _top(lines[k]) + 0.002 and x0 <= left + 0.02
               and x1 >= limit - 0.05 for y, x0, x1 in separators)


def _begun_above(lines, first: int, held: list[_Line], limit: float) -> bool:
    """The first line with answers is not the first one of its statement: it
    has nothing but a number, or goes on in the middle of a sentence. The
    answers in the middle of a statement of two lines stand beside either."""
    if first == 0:
        return False
    above, *said = [line[1:] if line and _NUMBER.match(line[0].text) else line      # without its number
                    for line in (lines[first - 1], *(x.words for x in held))]
    if not said[0]:
        return True
    wide = max(line[-1].box[2] - line[0].box[0] for line in (above, *said) if line and line[-1].box[2] <= limit)
    return bool(above) and said[0][0].text[:1].islower() and goes_on(above, said[0], wide)


def _rest_from(lines, first: int, table: PageTable, size: int, limit: float, high: float,
               separators=()) -> int:
    """The line at the top of a page with which the last statement of the page
    before goes on (``first`` when it was whole). The table has no head here."""
    left, _ = table.columns[-size - 1]
    k = first

    def near() -> bool:
        """A row of the table stands above: close by, or behind a rule."""
        return _top(lines[k]) - _foot(lines[k - 1]) <= high * (
            2.5 if _ruled(lines, k, limit, separators) else 1.2)

    while k and first - k < 10 and lines[k - 1][0].box[0] >= left - 0.004 \
            and lines[k - 1][-1].box[2] <= limit and near():
        k -= 1
    last = lines_of(table.rows[-1].cells[-size - 1].words)
    if k == first or not last or k and _top(lines[k]) - _foot(lines[k - 1]) <= 2 * high:
        return first
    said = [line for row in table.rows for cell in row.cells[-size - 1:-size]
            for line in lines_of(cell.words)] + lines[k:first]
    wide = max(line[-1].box[2] - line[0].box[0] for line in said if line[-1].box[2] <= limit)
    return k if goes_on(last[-1], lines[k], wide) else first


def _answer_table(page: OCRPage, lines, family: _Family, separators, high: float,
                  before: PageTable | None, bold: frozenset[str],
                  scanned: bool = False) -> PageTable | None:
    """``before``: the table of the page before that goes on here."""
    centres, rows, size = family.centres, list(family.rows), len(family.centres)
    room = min(b - a for a, b in zip(centres, centres[1:]))
    answers_from = family.answers_from
    limit = answers_from - 0.001
    head, body = _above(lines, rows[0], answers_from, room, high)
    goes_on_here = False
    if before is not None:
        again = _printed_again(lines, rows[0], before)
        # A head of its own nearer to the rows: that one belongs to another table.
        if again is not None and again[1] <= rows[-1] and not again[1] <= head < body:
            head, body = again
            rows, goes_on_here = [k for k in rows if k >= body], True
        elif head == body:
            head = _rest_from(lines, body, before, size, limit, high, separators)
            goes_on_here, body = head < body, head
    held = []
    for k in range(body, rows[-1] + 1):
        answers = family.rows.get(k, ())
        ids = {w.id for w in answers if w is not None}
        held.append(_Line(tuple(w for w in lines[k] if w.id not in ids), answers,
                          _top(lines[k]), _foot(lines[k])))
    if body == rows[0] and head == body and _begun_above(lines, body, held, limit):
        # The answers stand below the first line of their statement.
        while body > max(0, rows[0] - 6) and lines[body - 1][-1].box[2] <= limit \
                and _top(lines[body]) - _foot(lines[body - 1]) <= 0.75 * high \
                and not _ruled(lines, body, limit, separators):
            body -= 1
            held.insert(0, _Line(tuple(lines[body]), (), _top(lines[body]), _foot(lines[body])))
        head = body
    said = [x.words for x in held if x.words and x.words[-1].box[2] <= limit]
    if len(said) < 0.8 * len(rows):
        return None
    left_out = _left_out(held)
    numbers, start = _numbers(held, scanned=scanned)
    if numbers:
        ids = {w.id for w in numbers}
        held = [_Line(tuple(w for w in x.words if w.id not in ids), x.answers, x.top, x.bottom)
                for x in held]
        held = [x for x in held if x.words or x.answers]
    wide = _width(held, limit, bold)
    for k in range(rows[-1] + 1, min(len(lines), rows[-1] + 16)):      # the last statement goes on
        line, text = lines[k], next(x.words for x in reversed(held) if x.words)
        if (line[-1].box[2] > limit or line[0].box[0] < start - 0.01
                or _top(line) - held[-1].bottom > 0.75 * high or not goes_on(text, line, wide)
                or all(w.id in bold for w in line) and not all(w.id in bold for w in text)):
            break
        held.append(_Line(tuple(line), (), _top(line), _foot(line)))
    if head == body and body > 0 and not goes_on_here:
        held = _with_heading(lines, body, held, limit, high) + held
    level = [y for y, x0, x1 in separators if x0 <= start + 0.02 and x1 >= limit - 0.05]
    level += left_out
    # A heading in bold between the rows is no part of the statement above it.
    heavy = [bool(x.words) and all(w.id in bold for w in x.words) for x in held]
    level += [(a.middle + b.middle) / 2 for a, b, m, n in zip(held, held[1:], heavy, heavy[1:])
              if a.words and b.words and m != n and not (a if m else b).answers]
    grouped, sure = _parted(held, level, wide)
    columns = [(start - 0.004, limit), *((c - room / 2, c + room / 2) for c in centres)]
    if numbers:
        columns.insert(0, (min(w.box[0] for w in numbers) - 0.004, start - 0.004))
    found = _head_rows(lines[head:body], centres, columns, high) if head < body else []
    for row in grouped:
        words = [w for x in row for w in x.words]
        beside = next((x.answers for x in row if x.answers), ())
        top, bottom = min(x.top for x in row), max(x.bottom for x in row)
        if words and not beside and max(w.box[2] for w in words) > limit + 0.01:
            cell = _cell(words, (columns[0][0], top, columns[-1][1], bottom), 0, len(columns) - 1)
            found.append(TableRow((cell,) * len(columns), top, bottom))
            continue
        texts = [words, *((beside[k],) if beside and beside[k] else () for k in range(size))]
        if numbers:
            texts.insert(0, [w for w in numbers if top - 0.002 <= box_center(w.box)[1] <= bottom + 0.002])
        found.append(TableRow(tuple(_cell(inside, (lo, top, hi, bottom), k, k) for k, ((lo, hi), inside)
                                    in enumerate(zip(columns, texts))), top, bottom))
    return PageTable(page.page_number, (columns[0][0], found[0].top, columns[-1][1], found[-1].bottom),
                     tuple(found), tuple(columns), False, sure, size)


_NUMBERS = re.compile(r"\W*(?:nr|no|№|n)\b|№", re.I)


_STATEMENTS = re.compile(r"\W*(?:statement|item|question|prompt|apgalvojum|jautājum|утвержден|вопрос)", re.I)


def _labels_answers(label: list[OCRWord], below: list[OCRWord]) -> bool:
    """A label of the head with nothing under it: the first of the answers,
    where the column of the statements has no name."""
    left = min(w.box[0] for w in label)
    return not label[-1].text.endswith("?") and not _STATEMENTS.match(label[0].text) \
        and bool(below) and max(w.box[2] for w in below) < left


def _banded(page: OCRPage, bands: list[BBox], high: float,
            near: Iterable[PageTable] = (), scanned: bool = False) -> list[PageTable]:
    """Tables with rules between their rows only and nothing in the cells for
    the answers. ``bands``: what stands between two such rules, from the top;
    two tables below each other have the room between them among theirs. A
    table of the page before (``near``) goes on here without its head."""
    inside = [(band, [w for w in page.words if band[0] <= box_center(w.box)[0] <= band[2]
                      and band[1] <= box_center(w.box)[1] <= band[3]]) for band in bands]

    def head(k: int) -> list[list[OCRWord]]:
        """The labels over the columns when band ``k`` is the head of a table,
        that over the statements first ([] when nothing stands there)."""
        band, words = inside[k]
        if len(_LEGEND.findall(" ".join(w.text for line in lines_of(words) for w in line))) >= 2:
            return []
        cells = _columns_of(lines_of(words), high)
        if len(cells) > 2 and (_NUMBER.match(cells[0][0].text) and min(w.box[0] for w in cells[0]) < band[0]
                               + 0.05 * (band[2] - band[0]) or all(
                                   set(w.text) <= MARKS for cell in cells[-2:] for w in cell)):
            return []           # a row with its number, or with its empty boxes, names nothing
        if cells and min(w.box[0] for w in cells[0]) > band[0] + 0.12 * (band[2] - band[0]):
            cells.insert(0, [])
        if len(cells) > 3 and cells[0] and _NUMBERS.match(cells[0][0].text) and max(
                w.box[2] for w in cells[0]) < band[0] + 0.1 * (band[2] - band[0]) and not _labels_answers(
                cells[1], [w for _, below in inside[k + 1:k + 4] for w in below]):
            cells[:2] = [cells[0] + cells[1]]           # "Nr." stands over the numbers
        return cells if 3 <= len(cells) <= MAX_COLUMNS else []

    def printed_again(labels: list[list[OCRWord]]) -> bool:
        said = sorted(w.text for cell in labels for w in cell)
        return any(said == sorted(w.text for cell in dict.fromkeys(table.rows[0].cells) for w in cell.words)
                   for table in near)

    def rows_from(k: int, limit: float) -> int:
        end = k
        while end < len(inside) and inside[end][1] and max(
                w.box[2] for w in inside[end][1]) < limit:
            end += 1
        if end < len(inside) and inside[end][1] and head(end):
            end -= 1                                    # the room between two tables
        return end

    found, k = [], 0
    for table in near:
        area = union_box(bands)
        if (table.answers and abs(table.box[0] - area[0]) < 0.012 and abs(table.box[2] - area[2]) < 0.012
                and len(table.columns) > 2 and not head(0)):
            k = rows_from(0, table.columns[-table.answers][0])
            if k:
                found.append(_band_table(page, inside[:k], [], table.columns, table.answers, scanned))
                break
    while k < len(inside):
        labels = head(k)
        end = rows_from(k + 1, min(w.box[0] for w in labels[1])) if labels else k
        # At the foot of the page the rows can be on the next one, and under
        # the head that is printed again there can be the last row alone.
        if labels and (end - k > MIN_ROWS or end == len(inside) or k == 0 and end > 1 and printed_again(labels)):
            found.append(_band_table(page, inside[k:end], labels, scanned=scanned))
            k = end
        else:
            k += 1
    return found


def _band_table(page: OCRPage, inside, cells, columns=(), answers: int = 0,
                scanned: bool = False) -> PageTable:
    """Its columns are those of the labels in its head (``cells``), or those
    of the page before."""
    bands, rows, found = [band for band, _ in inside], inside, []
    if cells:
        (first, _), rows = inside[0], inside[1:]
        title, beside = cells[0], cells[1:]
        answers = len(beside)
        limit = min(w.box[0] for w in beside[0]) - 0.001
        edges = [limit, *((max(w.box[2] for w in a) + min(w.box[0] for w in b)) / 2
                          for a, b in zip(beside, beside[1:])), bands[0][2]]
        columns = ((bands[0][0], limit), *zip(edges, edges[1:]))
        found = [TableRow(tuple(_cell(words, (columns[k][0], first[1], columns[k][1], first[3]), k, k)
                                for k, words in enumerate([title, *beside])), first[1], first[3])]
    held = [_Line(tuple(line), (), _top(line), _foot(line)) for _, words in rows
            for line in lines_of(words)]
    titled = bool(_NUMBERS.match(cells[0][0].text)) if cells and cells[0] else len(columns) > answers + 1
    numbers, start = _numbers(held, len(rows), scanned, titled) if held else ([], 0.0)
    if numbers and cells:
        columns = ((columns[0][0], start - 0.004), (start - 0.004, columns[0][1]), *columns[1:])
        head = found[0].cells
        left = [w for w in head[0].words if box_center(w.box)[0] < start]
        found = [TableRow((_cell(left, (*columns[0][:1], first[1], columns[0][1], first[3]), 0, 0), _cell(
            [w for w in head[0].words if w not in left], (columns[1][0], first[1], columns[1][1], first[3]),
            1, 1), *(replace(cell, first=k, last=k) for k, cell in enumerate(head[1:], 2))),
            first[1], first[3])]
    ids = {w.id for w in numbers}
    text = len(columns) - answers - 1           # after the numbers, where there are any
    for band, words in rows:
        said = {0: [w for w in words if w.id in ids], text: [w for w in words if w.id not in ids]}
        found.append(TableRow(tuple(
            _cell(said.get(k, ()), (lo, band[1], hi, band[3]), k, k)
            for k, (lo, hi) in enumerate(columns)), band[1], band[3]))
    return PageTable(page.page_number, union_box(bands), tuple(found), tuple(columns), False, True,
                     answers)


def _head_at_foot(lines, near: Iterable[PageTable], taken: list[BBox], high: float,
                  page: OCRPage) -> PageTable | None:
    """The head of a table whose rows begin on the next page."""
    for table in near:
        size = max(len(_tail([w for cell in row.cells for w in cell.words])) for row in table.rows)
        answers = [cell.words[0].box for row in table.rows for cell in row.cells[-size or None:]
                   if cell.words and is_answer(cell.text)]
        if table.ruled or size < 2 or not answers or len(lines) < 2 or any(
                cell.words and not is_answer(cell.text) for cell in table.rows[0].cells[-size:]):
            continue
        centres = [(a + b) / 2 for a, b in table.columns][-size:]
        room = min((b - a for a, b in zip(centres, centres[1:])), default=0.0)
        end = len(lines)
        while end and _top(lines[end - 1]) > 0.93:
            end -= 1                                    # the number of the page
        foot = max((box[3] for box in taken), default=0.0)
        limit = min(box[0] for box in answers)
        named = None                                    # a heading of the first rows
        if end > 1 and lines[end - 1][-1].box[2] < limit and len(lines[end - 1]) <= 8 and not _in_head(
                lines[end - 1], limit, room, high) and lines[end - 1][-1].text[-1:] not in ".?!":
            end -= 1
            named = lines[end]
        start = end
        while start > max(0, end - 9) and _top(lines[start - 1]) > foot and _in_head(
                lines[start - 1], min(box[0] for box in answers), room, high):
            start -= 1
        if start < end and len(_columns_of(lines[start:end], high)) in (
                size, size + 1, len(table.columns)):
            rows = _head_rows(lines[start:end], centres, table.columns, high)
            if named:
                k = len(table.columns) - size - 1
                top, bottom = _top(named), _foot(named)
                rows.append(TableRow(tuple(_cell(named if n == k else (), (lo, top, hi, bottom), n, n)
                                           for n, (lo, hi) in enumerate(table.columns)), top, bottom))
            return PageTable(page.page_number, (table.box[0], rows[0].top, table.box[2], rows[-1].bottom),
                             tuple(rows), table.columns, False, True, size)
    return None


@dataclass(frozen=True)
class PageRules:
    """What the rules of a page say about its tables."""
    ruled: tuple[PageTable, ...] = ()
    separators: tuple[tuple[float, float, float], ...] = ()    # y, x0, x1 of its level rules
    bands: tuple[tuple[BBox, ...], ...] = ()                   # between level rules only


def _between_two(level, upright, reach: int, taken: Iterable[BBox]) -> list[BBox]:
    """What stands between two level rules of one width that have no third:
    the head of a table at the foot of a page, or its last row at the top of
    the next one. No frame around a text, and nothing as high as a page."""
    height, width = level.shape
    found = []
    for group in _of_one_width(level, reach):
        if len(group) != 2:
            continue
        top, bottom, left, right = group[0][2], group[1][0], group[0][1], group[0][3]
        sides = upright[top:bottom, max(0, left - reach):left + reach + 1]
        box = (left / width, top / height, right / width, bottom / height)
        if 2 * reach < bottom - top <= 0.12 * height and (sides > 0).any(axis=1).mean() < 0.5 and not any(
                b[1] < box[3] and b[3] > box[1] for b in taken):
            found.append(box)
    return found


def rules_on(page: OCRPage, gray, dpi: float, *, letters: Iterable[BBox] = (),
             scanned: bool = False) -> PageRules:
    """The rules of a page and the tables that they enclose. ``gray``: its
    picture as a 2-D uint8 array; ``letters``: where the letters stand on it."""
    level, upright, edges = rule_masks(gray, dpi, letters=letters, scanned=scanned)
    height, width = level.shape
    reach = max(3, int(dpi * 0.05))
    separators = tuple(((a + b) / 2 / height, x0 / width, x1 / width) for a, x0, b, x1 in
                       _segments(level | edges, int(width * 0.2)))
    reach_x, reach_y = 2.5 * reach / width, 1.5 * reach / height
    ruled, bands = [], []
    level = _with_ends(level, upright, reach)
    for cells in _tables_of(enclosed(_with_sides(level, upright, reach), dpi), reach_x, reach_y):
        table = _grid(page, cells, reach_x, reach_y)
        if table is not None:
            ruled.append(table)
        elif len(cells) > 1:
            bands.append(tuple(cells))
    alone = _between_two(level, upright, reach, (*(t.box for t in ruled), *(b for x in bands for b in x)))
    return PageRules(tuple(ruled), separators, (*bands, *((band,) for band in alone)))


def tables_on(page: OCRPage, rules: PageRules = PageRules(), *, before: Iterable[PageTable] = (),
              after: Iterable[PageTable] = (), bold: frozenset[str] = frozenset(),
              scanned: bool = False) -> list[PageTable]:
    """The tables of one page, from the top. ``before`` and ``after``: the
    last table of the page before and the first one of the page after, of
    which a few rows, or the head, can stand here. ``bold``: the words
    printed in bold, by their ids, where that is known. ``scanned``: the
    words were read by OCR."""
    if not page.has_geometry or not page.words:
        return []
    before, after = tuple(before), tuple(after)
    found = _rejoined(rules.ruled, page) if scanned else list(rules.ruled)
    found += _without_columns(page, [t.box for t in found], rules.separators, before + after, bold,
                              scanned)
    high = _line_height(page.words, scanned)
    for bands in rules.bands:
        # What stands right above another table is no row of this one.
        free = [b for b in bands if not any(t.box[1] < b[3] + 1.5 * high and t.box[3] > b[1] + 0.002
                                            for t in found)]
        if free:
            first = not any(t.box[1] < free[0][1] for t in found)
            found += _banded(page, free, high, before if first else (), scanned)
    if after:
        taken = [t.box for t in found]
        head = _head_at_foot(lines_of(w for w in page.words if not any(
            b[0] <= box_center(w.box)[0] <= b[2] and b[1] <= box_center(w.box)[1] <= b[3]
            for b in taken)), after, taken, high, page)
        found += [head] if head is not None else []
    if scanned:
        found = [settled(table) for table in found]
    return sorted(found, key=lambda t: t.box[1])


# --------------------------------------------------------------- scanned tables
def _rejoined(tables: Iterable[PageTable], page: OCRPage) -> list[PageTable]:
    """The ruled tables of a scan, whole again where a broken rule cost it a
    row: what stands between two parts of the same columns is that row."""
    out: list[PageTable] = []
    for table in sorted(tables, key=lambda t: t.box[1]):
        above = out[-1] if out else None
        if above is None or len(above.columns) != len(table.columns) or any(
                abs(a[0] - b[0]) > 0.012 for a, b in zip(above.columns[1:], table.columns[1:])):
            out.append(table)
            continue
        heights = [row.bottom - row.top for row in (*above.rows, *table.rows)]
        top, bottom = above.box[3], table.box[1]
        if bottom - top > 1.6 * max(heights):
            out.append(table)
            continue
        words = [w for w in page.words if top < box_center(w.box)[1] < bottom
                 and table.box[0] <= box_center(w.box)[0] <= table.box[2]]
        rows = [TableRow(tuple(_cell([w for w in words if lo <= box_center(w.box)[0] < hi],
                                     (lo, top, hi, bottom), k, k)
                               for k, (lo, hi) in enumerate(above.columns)), top, bottom)] if words else []
        out[-1] = replace(above, box=(above.box[0], above.box[1], above.box[2], table.box[3]),
                          rows=(*above.rows, *rows, *table.rows))
    return out


def settled(table: PageTable) -> PageTable:
    """A scanned table with the answers that most of its rows have in every
    column. OCR reads the same printed "2" as "2", "|2" or "ai", and an empty
    box as "O" or "[]"; what is printed in a column is the same in all rows.
    Words are not touched, but for "|", which OCR reads for the word "I".
    """
    letters = [sum(len(re.findall(r"[^\W\d_]", row.cells[k].text)) for row in table.rows
                   if len({id(c) for c in row.cells}) > 1) for k in range(len(table.columns))]
    text = max(range(len(letters)), key=letters.__getitem__)
    size = len(table.columns) - text - 1
    if size < 2:
        return table
    said = [[" ".join(cell.text.split()) for cell in row.cells[-size:]] for row in table.rows]
    head = _head_of_scan(table, said, text)
    body = [k for k, row in enumerate(table.rows) if k >= head and len({id(c) for c in row.cells}) > 1
            and re.search(r"[^\W\d_]{2}", row.cells[text].text)
            and not (head and sum(a == b != "" and ocr_answer(a) is None
                                  for a, b in zip(said[k], said[0])) >= 0.5 * size)]
    answered = [k for k in body if any(said[k])]
    printed: list[str] = [""] * size
    if len(answered) >= 0.4 * len(body) and answered:
        columns = [[said[k][n] for k in answered] for n in range(size)]
        labels = [max(set(column), key=column.count) for column in columns]
        if all(re.search(r"[^\W\d_]{3}", label) and column.count(label) >= 0.5 * len(column)
               for label, column in zip(labels, columns)):
            printed = labels                            # the answers stand in every row
        else:
            printed = _codes_of_columns([[ocr_answer(x) for x in column] for column in columns]) \
                or ["☐"] * size
    numbers = _numbers_of_rows([(k, table.rows[k].cells[0].text) for k in body
                                if any(said[k]) or not answered]) if text == 1 else {}
    rows = []
    for k, row in enumerate(table.rows):
        whole = len({id(c) for c in row.cells}) == 1
        cells = []
        for n, cell in enumerate(row.cells):
            at = n - (len(row.cells) - size)
            if at >= 0 and k in body:
                own = printed[at] if any(said[k]) else ""
                cells.append(replace(cell, lines=(own,) if own else ()))
            elif n == text or at >= 0 or whole:
                cells.append(replace(cell, lines=without_specks(cell.lines)))
            elif n == 0 and k in numbers:
                cells.append(replace(cell, lines=(f"{numbers[k]}.",)))
            else:
                cells.append(cell)
        rows.append(TableRow((cells[0],) * len(cells) if whole else tuple(cells), row.top, row.bottom))
    return replace(table, rows=tuple(rows))


def _head_of_scan(table: PageTable, said: list[list[str]], text: int) -> int:
    """How many rows at the top of a scanned table name its columns: their
    cells hold more letters than OCR ever makes of boxes and circles."""
    def letters(k: int) -> int:
        return sum(len(re.findall(r"[^\W\d_]", x)) for x in said[k])

    usual, count = median(letters(k) for k in range(len(said))), 0
    while count < min(3, len(said) - 1) and len({id(c) for c in table.rows[count].cells}) > 1 \
            and sum(bool(re.search(r"[^\W\d_]{2}", x)) for x in said[count]) >= 0.5 * len(said[count]) \
            and letters(count) >= 1.5 * usual:
        count += 1
    if not count and len(said) > 1 and _codes_of_columns([[ocr_answer(x)] * 2 for x in said[0]]) \
            and not re.search(r"[^\W\d_]{2}", table.rows[0].cells[text].text):
        count = 1                                       # "· | 0 | 1 | 2 | 3"
    return count


def _numbers_of_rows(cells: list[tuple[int, str]]) -> dict[int, int]:
    """The item numbers of the rows of a scanned table (``(row, text read)``)
    when most of those that can be read follow each other; {} otherwise."""
    read = [(place, int(found[1])) for place, (_, text) in enumerate(cells)
            if (found := re.match(r"\W*(\d{1,3})(?![^\W_])", text))]
    short = all(len("".join(text.split())) <= 5 for _, text in cells)
    if len(cells) < MIN_ROWS or not short or not any(text.strip() for _, text in cells):
        return {}
    first, count = Counter(number - place for place, number in read).most_common(1)[0] if read else (1, 0)
    if read and count < 0.7 * len(read) or first < 0:
        return {}
    return {k: place + first for place, (k, _) in enumerate(cells)}


def _codes_of_columns(columns: list[list[str | None]]) -> list[str] | None:
    """The codes 1 2 3 4 (or 4 3 2 1) of a scanned table when most of its
    columns show theirs in most rows. One that OCR never reads right stands
    between the others; a circle that is read as "5" now and then is no code."""
    found = {}
    for n, column in enumerate(columns):
        codes = [text for text in column if text and _CODE.match(text)]
        usual = max(set(codes), key=codes.count) if codes else None
        if usual is not None and codes.count(usual) >= max(2, 0.5 * len(column)):
            found[n] = int(usual)
    if len(found) < max(2, 0.6 * len(columns)):
        return None
    for step in (1, -1):
        starts = {code - step * n for n, code in found.items()}
        if len(starts) == 1:
            start = starts.pop()
            codes = [start + step * n for n in range(len(columns))]
            return [str(code) for code in codes] if min(codes) >= 0 else None
    return None


def without_specks(lines: tuple[str, ...]) -> tuple[str, ...]:
    """The lines of a cell without the pieces of rules that OCR reads as "|"
    or "_". Before a word in small letters "|" is the English word "I"."""
    out = []
    for line in lines:
        words = line.split()
        kept = ["I" if word == "|" and re.match(r"[a-z]{2}|'", after) else word
                for word, after in zip(words, [*words[1:], ""])]
        kept = [word.strip("|¦") for word in kept if not re.fullmatch(r"[|_\\~¦]+", word)]
        if kept:
            out.append(" ".join(kept))
    return tuple(out)


__all__ = [
    "Cell", "PageRules", "PageTable", "TableRow", "enclosed", "goes_on", "is_answer", "lines_of",
    "ocr_answer", "rule_masks", "rules_on", "settled", "tables_on", "usual_answers",
    "with_whole_words", "without_specks", "without_text",
]
