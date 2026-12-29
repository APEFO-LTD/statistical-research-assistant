"""Conservative repair of letter-spaced PDF text layers.

Designed forms often position every glyph individually (tracking, Type 3
fonts, glyph-by-glyph kerning). Text extractors then produce two opposite
artefacts:

* **spurious spaces inside words** (``sched ule``, ``m arked``): an extractor
  inserted a space at a positioning gap that is visually not a word gap;
* **letter-spaced lines** (``s c h e d u l e  f o r``): a space between
  EVERY glyph, the real word gaps then showing as two spaces.

The repair is deliberately conservative:

* two fragments are re-joined only when BOTH neighbouring characters are
  letters on the same baseline and the horizontal gap between their glyph
  advance boxes is small compared with the advance widths of the line and
  with the real word gaps of lines set in a similar font size;
* a gap that looks like a word gap, a column gap or a line break is never
  closed, and geometry alone never splits a word;
* every changed line keeps its original text in a :class:`SpacingRepair`
  record, so the source wording stays auditable.

Without geometry (PDFium unavailable, or text that cannot be aligned with the
glyphs) a text-only rule handles lines in which an extractor separated every
glyph: single spaces join glyphs, runs of two or more spaces separate words.

No network access, OCR or wording changes beyond whitespace happen here;
joined letters ("ﬁ") are read as the letters they join.
"""

from __future__ import annotations

from collections import Counter
from ctypes import c_double
from dataclasses import dataclass
from math import atan2, pi
from statistics import median
import re
import unicodedata

MAX_CHARS = 120_000
#: gap / median advance width below which a PDFium-generated space between
#: two letters is spurious when no real word gap of a similar font is known.
SPLIT_RATIO_NO_REFERENCE = 0.16
#: Fraction of the real word gap below which a generated space is spurious.
SPLIT_FRACTION_OF_WORD_GAP = 0.7
#: Never join across a gap of at least this ratio (≈ a narrow word space).
JOIN_CEILING = 0.45
#: A gap at least this ratio is a word / column gap that is never closed.
WIDE_RATIO = 0.3
#: Text of another line that begins this far (in line heights) to the left of
#: where the text before it ended is the next line, not a cell beside it.
RETURN_RATIO = 0.15
#: Lines of one sideways label are at most this far apart (in line heights);
#: the label of the next column stands farther away.
LABEL_PITCH = 1.35
#: A page with less upright text than this lies on its side (the number of a
#: page stays upright beside a table that is printed across it).
MIN_UPRIGHT_SHARE = 0.2
#: Joined letters as their letters (U+FB00-FB06): fonts of LaTeX, Google Docs
#: and publishers print "satisﬁed" with one sign that no search finds, and
#: PDFium's glyphs, which a line is compared with, are the letters.
LIGATURES = {code: unicodedata.normalize("NFKC", chr(code)) for code in range(0xFB00, 0xFB07)}


@dataclass(frozen=True)
class SpacingRepair:
    """Provenance of one repaired text line (whitespace only)."""
    page: int
    original: str
    repaired: str
    joins: int            # spaces removed inside words
    splits: int           # word gaps restored (e.g. a glued item number)
    method: str           # "geometry" | "text"


@dataclass(frozen=True)
class Glyph:
    char: str
    # Loose (left, bottom, right, top) in PDF units, as the reader of the text
    # sees them: sideways text (a table's column labels) is turned upright.
    box: tuple[float, float, float, float]
    before: str = ""      # whitespace before it on the same line: "" | "generated" | "real"
    index: int = -1       # PDFium character index
    spaces: tuple[int, ...] = ()  # PDFium indices of the whitespace before it
    direction: int = 0    # quarter turns of its text, see turned_box


# Boundary classes (between a glyph and its predecessor on the same line):
#   start  – first glyph of a line
#   join   – no whitespace in the text layer
#   tight  – no whitespace and a narrow gap between two letters: whitespace
#            another extractor puts there is spurious (joined by the repair)
#   split  – spurious whitespace inside a word (joined by the repair)
#   space  – whitespace kept, but the gap is narrow (punctuation, tracking)
#   word   – a real word / column gap (never joined)
@dataclass(frozen=True)
class GlyphLine:
    glyphs: tuple[Glyph, ...]
    classes: tuple[str, ...]

    @property
    def text(self) -> str:
        """Repaired text: spurious splits joined, every other gap kept."""
        out = []
        for glyph, kind in zip(self.glyphs, self.classes):
            if kind in ("space", "word"):
                out.append(" ")
            out.append(glyph.char)
        return "".join(out)

    @property
    def raw_text(self) -> str:
        return "".join((" " if g.before else "") + g.char for g in self.glyphs)

    @property
    def joins(self) -> int:
        return sum(1 for kind in self.classes if kind == "split")


def _norm_char(char: str) -> str:
    """One-to-one comparison form (circled digits → digits, quote and hyphen
    variants; PDFium gives U+0002 for a hyphen at the end of a line)."""
    folded = unicodedata.normalize("NFKC", char)
    if len(folded) != 1:
        folded = char
    return {"’": "'", "ʼ": "'", "‘": "'", "`": "'", "“": '"', "”": '"',
            "\x02": "-", "‐": "-"}.get(folded, folded)


# --------------------------------------------------------------- PDFium side

def _charbox(textpage, index: int):
    try:
        return textpage.get_charbox(index, loose=True)
    except TypeError:  # very old pypdfium2: tight boxes only
        return textpage.get_charbox(index)


def _turned(x: float, y: float, quarter: int) -> tuple[float, float]:
    """A point as the reader of text sees it that runs to the right (0), up
    the page (1), to the left (2) or down the page (3)."""
    return ((x, y), (y, -x), (-x, -y), (-y, x))[quarter]


def turned_box(box, quarter: int) -> tuple[float, float, float, float]:
    """A box (left, bottom, right, top) as the reader of such text sees it."""
    (x0, y0), (x1, y1) = _turned(*box[:2], quarter), _turned(*box[2:], quarter)
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)


def _advance_box(textpage, index: int) -> tuple[int, tuple[float, float, float, float]]:
    """The direction of a glyph's text and its advance box in that direction.

    A type without an italic of its own is slanted by the program that wrote
    the PDF. PDFium's box holds the slanted corners, so that the gap between
    two words looked like the gap between two letters: the slant is taken off.
    """
    import pypdfium2.raw as pdfium_c

    box = _charbox(textpage, index)
    matrix = pdfium_c.FS_MATRIX()
    if not pdfium_c.FPDFText_GetMatrix(textpage.raw, index, matrix):
        return 0, box
    quarter = round(atan2(matrix.b, matrix.a) / (pi / 2)) % 4
    left, bottom, right, top = turned_box(box, quarter)
    across, up = _turned(matrix.c, matrix.d, quarter)
    x, y = c_double(), c_double()
    if up > 0 and across / up > 0.05 and pdfium_c.FPDFText_GetCharOrigin(
            textpage.raw, index, x, y):
        baseline = _turned(x.value, y.value, quarter)[1]
        left += across / up * (baseline - bottom)
        right -= across / up * (top - baseline)
    return quarter, (left, bottom, right, top)


def pdfium_glyph_lines(textpage, *, max_chars: int = MAX_CHARS) -> list[list[Glyph]]:
    """Glyphs of one PDFium text page grouped into text lines.

    A new line starts at a line break reported by PDFium or when the next
    glyph clearly moves back to the left or to another baseline, or its text
    runs in another direction.
    """
    import pypdfium2.raw as pdfium_c

    generated = getattr(pdfium_c, "FPDFText_IsGenerated", None)
    count = min(textpage.count_chars(), max_chars)
    lines: list[list[Glyph]] = []
    current: list[Glyph] = []
    pending, spaces, direction = "", [], 0
    for index in range(count):
        char = chr(pdfium_c.FPDFText_GetUnicode(textpage.raw, index) or 32)
        if char in "\r\n":
            if direction and generated is not None and generated(textpage.raw, index):
                # PDFium ends a line between the letters of sideways text;
                # there only their boxes tell where a line really ends.
                pending = pending or "generated"
                spaces.append(index)
                continue
            if current:
                lines.append(current)
            current, pending, spaces = [], "", []
            continue
        if char.isspace() or char == "\x00":
            real = generated is not None and generated(textpage.raw, index) == 0
            pending = "real" if real or pending == "real" else "generated"
            spaces.append(index)
            continue
        quarter, (left, bottom, right, top) = _advance_box(textpage, index)
        if right < left or top < bottom:
            continue
        if current and quarter != direction:
            lines.append(current)
            current, pending, spaces = [], "", []
        direction = quarter
        if current:
            last = current[-1].box
            height = max(top - bottom, last[3] - last[1], 0.1)
            moved_back = left < last[0] - 0.5 * height
            other_line = (abs(bottom - last[1]) > 0.6 * height
                          and abs(top - last[3]) > 0.6 * height)
            if moved_back or other_line:
                lines.append(current)
                current, pending, spaces = [], "", []
        current.append(Glyph(char, (left, bottom, right, top),
                             pending if current else "", index, tuple(spaces), quarter))
        pending, spaces = "", []
    if current:
        lines.append(current)
    return lines


def _advance_scale(glyphs) -> float | None:
    letters = [g.box[2] - g.box[0] for g in glyphs if g.char.isalpha() and g.box[2] > g.box[0]]
    if len(letters) >= 3:
        return median(letters)
    widths = [g.box[2] - g.box[0] for g in glyphs if g.box[2] > g.box[0]]
    return median(widths) if len(widths) >= 2 else None


def _same_baseline(a: Glyph, b: Glyph) -> bool:
    height = max(a.box[3] - a.box[1], b.box[3] - b.box[1], 0.1)
    return (abs(a.box[1] - b.box[1]) <= 0.35 * height
            or abs(a.box[3] - b.box[3]) <= 0.35 * height)


def classify_lines(lines: list[list[Glyph]]) -> list[GlyphLine]:
    """Label every glyph boundary (see the class list above :class:`GlyphLine`)."""
    prepared = []
    for glyphs in lines:
        scale = _advance_scale(glyphs)
        ratios: list[float | None] = [None]
        for prev, glyph in zip(glyphs, glyphs[1:]):
            ratios.append((glyph.box[0] - prev.box[2]) / scale if scale else None)
        real = [r for g, r in zip(glyphs, ratios) if g.before == "real" and r is not None]
        prepared.append((glyphs, scale, ratios, real))
    result = []
    for glyphs, scale, ratios, line_real in prepared:
        # Only real space characters of the SAME line are a word-gap
        # reference: other lines may use another font or justification.
        word_gap = median(line_real) if line_real else None
        wide = max(WIDE_RATIO, 0.7 * word_gap) if word_gap is not None else WIDE_RATIO
        limit = (SPLIT_FRACTION_OF_WORD_GAP * word_gap if word_gap is not None
                 else SPLIT_RATIO_NO_REFERENCE)
        limit = min(limit, JOIN_CEILING)
        classes = ["start"]
        for k in range(1, len(glyphs)):
            prev, glyph, ratio = glyphs[k - 1], glyphs[k], ratios[k]
            if glyph.before == "real":
                classes.append("word")
            elif ratio is None or not _same_baseline(prev, glyph):
                classes.append("word" if glyph.before else "join")
            elif ratio >= wide:
                classes.append("word" if glyph.before or ratio >= 1.5 else "join")
            elif not glyph.before:
                # PDFium's own space threshold differs from other extractors':
                # a letter gap it keeps closed may still get a space from pypdf.
                letters = prev.char.isalpha() and glyph.char.isalpha()
                classes.append("tight" if letters and -0.3 <= ratio <= limit else "join")
            elif prev.char.isalpha() and glyph.char.isalpha() and -0.3 <= ratio <= limit:
                classes.append("split")
            else:
                classes.append("space")
        result.append(GlyphLine(tuple(glyphs), tuple(classes)))
    return result


def pdf_page_glyph_lines(pdf, page_number: int) -> list[GlyphLine]:
    """Classified glyph lines of one page of an open ``pypdfium2.PdfDocument``."""
    page = pdf[page_number - 1]
    try:
        textpage = page.get_textpage()
        try:
            return classify_lines(pdfium_glyph_lines(textpage))
        finally:
            textpage.close()
    finally:
        page.close()


def spurious_space_indices(lines: list[GlyphLine]) -> set[int]:
    """PDFium indices of whitespace characters that split a word spuriously.

    The positioned-word builder skips them, so ``sched ule`` becomes one
    word with one box.
    """
    return {index for line in lines for glyph, kind in zip(line.glyphs, line.classes)
            if kind == "split" for index in glyph.spaces}


def page_direction(lines: list[GlyphLine], shown: int = 0) -> int:
    """The direction a page is read in (quarters, see turned_box): the one that
    is upright as the page is shown (``shown``: its /Rotate in quarters), or,
    for a page that lies on its side, the one of most of its text."""
    counts = Counter(glyph.direction for line in lines for glyph in line.glyphs)
    if counts[shown] >= MIN_UPRIGHT_SHARE * sum(counts.values()):
        return shown
    return max(counts, key=counts.get)


def sideways_labels(lines: list[GlyphLine], direction: int) -> list[tuple[str, tuple[int, ...]]]:
    """What runs across the page's own direction, a table's column labels:
    each text with the PDFium indices of its characters. The lines of one
    label stand close below each other and are joined from the first to the
    last, whatever their order in the file."""
    found = []
    for line in lines:
        turn, boxes = line.glyphs[0].direction, [glyph.box for glyph in line.glyphs]
        if turn != direction:
            found.append((turn, (min(b[0] for b in boxes), min(b[1] for b in boxes),
                                 max(b[2] for b in boxes), max(b[3] for b in boxes)), line))
    labels: list[list] = []
    for turn, box, line in sorted(found, key=lambda item: -item[1][3]):
        height = box[3] - box[1]
        for label in labels:
            last_turn, last, _ = label[-1]
            if (last_turn == turn and 0.5 * height < last[1] - box[1] <= LABEL_PITCH * height
                    and min(last[2], box[2]) > max(last[0], box[0])):
                label.append((turn, box, line))
                break
        else:
            labels.append([(turn, box, line)])
    return [(" ".join(line.text for *_, line in label),
             tuple(glyph.index for *_, line in label for glyph in line.glyphs))
            for label in labels]


# ------------------------------------------------------------ text-only rule

def marks_apart(text: str) -> bool:
    """Whether the letters with marks stand apart from their words ("Ma ģistra
    darba tehnisk ās"): files of older word processors draw them in another
    font, and an extractor takes the change for a gap. In a text that is
    whole, few words begin with such a letter."""
    marked = sum(char.isalpha() and "À" <= char <= "ž" for char in text)
    return marked >= 20 and len(re.findall(r"(?<=[^\W\d_]) (?=[À-ÖØ-öø-ž])", text)) > marked / 2


def letter_spaced_page(text: str) -> bool:
    """An extractor put a space between most glyphs of this page."""
    words = text.split()
    if len(words) < 40:
        return False
    singles = sum(1 for w in words if len(w) == 1 and w.isalpha())
    return singles / len(words) >= 0.35


def letter_spaced_line(line: str) -> bool:
    words = line.split()
    singles = sum(1 for w in words if len(w) == 1 and w.isalpha())
    if "  " in line.strip() and singles >= 2:
        return True
    return len(words) >= 3 and singles >= 2 and singles / len(words) >= 0.5


def repair_letter_spaced_line(line: str) -> tuple[str, int, int]:
    """Text-only rule: single spaces join glyphs, two or more separate words.

    A digit next to a letter keeps its space (``1 8 D u r i n g`` → ``18 During``).
    Returns ``(text, joins, kept_spaces)``.
    """
    joins = kept = 0
    chunks = []
    for chunk in re.split(r" {2,}|\t", line.strip()):
        parts = [p for p in chunk.split(" ") if p]
        if not parts:
            continue
        out = parts[0]
        for part in parts[1:]:
            if (out[-1].isdigit() and part[0].isalpha()
                    or out[-1].isalpha() and part[0].isdigit()):
                out += " " + part
                kept += 1
            else:
                out += part
                joins += 1
        chunks.append(out)
    return " ".join(chunks), joins, kept


# --------------------------------------------------- extractor text + glyphs

def _segments(line: str) -> tuple[str, list[int]]:
    """Non-space characters of a line and the whitespace run before each."""
    chars, runs = [], []
    run = 0
    for char in line:
        if char.isspace():
            run += 1
            continue
        runs.append(run if chars else 0)
        chars.append(char)
        run = 0
    return "".join(chars), runs


class _PageGeometry:
    """Classified glyphs of a page, searchable by their non-space characters."""

    def __init__(self, glyph_lines: list[GlyphLine]):
        chars, classes, boxes = [], [], []
        self.lines: dict[str, list[int]] = {}   # where each physical line begins
        for line in glyph_lines:
            start = len(chars)
            for k, (glyph, kind) in enumerate(zip(line.glyphs, line.classes)):
                chars.append(_norm_char(glyph.char))
                classes.append("break" if k == 0 else kind)
                boxes.append(glyph.box)
            self.lines.setdefault("".join(chars[start:]), []).append(start)
        self.text = "".join(chars)
        self.classes = classes
        self.boxes = boxes
        self.cursor = 0

    def align(self, needle: str) -> int | None:
        """Where the needle stands on the page, in reading order. A physical
        line with exactly this text comes first: a form repeats its wording,
        and "up travel" also stands in "made-up" + "travel plans"."""
        if len(needle) < 2:
            return None
        key = "".join(_norm_char(c) for c in needle)
        whole = self.lines.get(key)
        if whole:
            found = next((start for start in whole if start >= self.cursor), whole[0])
        else:
            found = self._find(key)
        if found < 0:
            return None
        self.cursor = found + len(key)
        return found

    def _find(self, key: str) -> int:
        found = self.text.find(key, self.cursor)
        return found if found >= 0 else self.text.find(key)

    def _returns(self, before: int, after: int) -> bool:
        """Glyph ``after`` begins to the left of the end of glyph ``before``."""
        a, b = self.boxes[before], self.boxes[after]
        height = max(a[3] - a[1], b[3] - b[1], 0.1)
        return b[0] < a[2] - RETURN_RATIO * height

    def classes_for(self, needle: str) -> list[str] | None:
        """Geometry class of every character of an extractor line, or None.

        A change of the line is ``return`` where the text goes back to the
        left (the next physical line) and ``break`` where it goes on to the
        right (a label or a cell beside it, on another baseline).
        """
        places = self._places(needle)
        if places is None:
            return None
        classes = [self.classes[place] for place in places]
        for k in range(1, len(places)):
            if places[k] != places[k - 1] + 1 or classes[k] == "break":
                classes[k] = "return" if self._returns(places[k - 1], places[k]) else "break"
        return classes

    def _places(self, needle: str) -> list[int] | None:
        """The page's glyph of every character of an extractor line, or None.

        Normally the line is one contiguous run of the page's glyph order.
        When an extractor merged physical lines in a different order (e.g.
        on rotated pages), the line is covered by the longest matching runs
        instead, and the start of every further run counts as a line change.
        """
        start = self.align(needle)
        if start is not None:
            return list(range(start, start + len(needle)))
        if len(needle) < 2:
            return None
        key = "".join(_norm_char(c) for c in needle)
        places: list[int] = []
        offset = runs = 0
        cursor = self.cursor
        while offset < len(key):
            low, high, best = 1, len(key) - offset, None
            while low <= high:  # longest prefix of the remainder on this page
                middle = (low + high) // 2
                found = self._find(key[offset:offset + middle])
                if found >= 0:
                    best, low = (middle, found), middle + 1
                else:
                    high = middle - 1
            runs += 1
            if best is None or runs > 40:  # not this page's text: leave it alone
                self.cursor = cursor
                return None
            length, found = best
            end = found + length
            if (offset + length < len(key) and end < len(self.classes)
                    and self.classes[end] != "break"):
                # The run ran on into another glyph line and stopped inside
                # it: repeated wording ("During the invented week I kept")
                # matched there by coincidence. Keep it to its last complete
                # line, so the remainder is matched where it really continues.
                starts = [i for i in range(1, length) if self.classes[found + i] == "break"]
                if starts:
                    length = starts[-1]
            places += range(found, found + length)
            offset += length
            self.cursor = found + length
        return places


class _Places(_PageGeometry):
    """The glyphs of a page, each given to one line only. A table prints the
    same answers in every row, and an extractor can list them in another
    order than PDFium does."""

    def __init__(self, glyph_lines: list[GlyphLine]):
        super().__init__(glyph_lines)
        self.taken = bytearray(len(self.text))
        self.line: tuple[int, int] | None = None        # the first and the last glyph of a line

    def _free(self, start: int, length: int) -> bool:
        return not any(self.taken[start:start + length])

    def _find(self, key: str) -> int:
        for begin in (self.cursor, 0):
            found = self.text.find(key, begin)
            while found >= 0:
                if self._free(found, len(key)):
                    return found
                found = self.text.find(key, found + 1)
        return -1

    def _nearest(self, key: str, last: int) -> int:
        """The free place of a text that stands nearest to glyph ``last``."""
        x, y = self.boxes[last][2], self.boxes[last][1]
        best, found, count = (0.0, -1), self.text.find(key), 0
        while found >= 0 and count < 200:
            if self._free(found, len(key)):
                box = self.boxes[found]
                far = abs(box[1] - y) + 0.2 * abs(box[0] - x)
                if best[1] < 0 or far < best[0]:
                    best = (far, found)
            found, count = self.text.find(key, found + 1), count + 1
        return best[1]

    def of(self, chars: str) -> list[int] | None:
        """The glyphs of a line, from the place where the line before ended.
        A line of several pieces has them near each other on the page."""
        key = "".join(_norm_char(c) for c in chars)
        beside = self._before_the_text(key) if len(key) == 1 and not key.isalnum() else None
        if beside is not None:                          # what comes next goes on from the text
            self.taken[beside] = 1
            return [beside]
        free = [s for s in self.lines.get(key, ()) if self._free(s, len(key))]
        start = next((s for s in free if s >= self.cursor), free[0]) if free else self._find(key)
        places = list(range(start, start + len(key))) if start >= 0 else self._pieces(key)
        if places is None:
            return None
        for place in places:
            self.taken[place] = 1
        self.line = (places[0], places[-1])
        self.cursor = places[-1] + 1
        return places

    def _before_the_text(self, mark: str) -> int | None:
        """The box that stands to the left of the line before, in the same
        line of the page: some programs print it after its text."""
        if self.line is None:
            return None
        first, last = (self.boxes[k] for k in self.line)
        middle, high = (first[1] + first[3]) / 2, first[3] - first[1]
        if abs((last[1] + last[3]) / 2 - middle) > high:
            return None
        found, start = None, self.text.find(mark)
        while start >= 0:
            box = self.boxes[start]
            if self._free(start, 1) and abs((box[1] + box[3]) / 2 - middle) <= 0.6 * high \
                    and -0.5 * high <= first[0] - box[2] <= 3 * high \
                    and (found is None or box[0] > self.boxes[found][0]):
                found = start
            start = self.text.find(mark, start + 1)
        return found

    def _pieces(self, key: str) -> list[int] | None:
        places: list[int] = []
        while len(places) < len(key):
            rest = key[len(places):]
            low, high, best = 1, len(rest), None
            while low <= high:                      # the longest beginning that is on the page
                middle = (low + high) // 2
                found = self._nearest(rest[:middle], places[-1]) if places else self._find(rest[:middle])
                if found >= 0:
                    best, low = (middle, found), middle + 1
                else:
                    high = middle - 1
            if best is None or len(places) > 4 * len(key):
                return None
            length, found = best
            if length < len(rest):                  # not beyond the end of a line of the page
                cut = [i for i in range(1, length) if self.classes[found + i] == "break"]
                if cut and found + length < len(self.classes) and self.classes[found + length] != "break":
                    length = cut[-1]
            places += range(found, found + length)
        return places


def places_of_lines(lines: list[str], geometry: list[GlyphLine]
                    ) -> list[list[tuple[str, list[int]]] | None]:
    """The words of an extractor's lines, each with the places of its
    characters among the glyphs of the page (counted over all its lines).
    None for a line that does not stand on the page."""
    page = _Places(geometry)
    found = []
    for line in lines:
        chars, runs = _segments(line)
        places = page.of(chars) if chars else []
        if places is None:
            found.append(None)
            continue
        words: list[tuple[str, list[int]]] = []
        for char, run, place in zip(chars, runs, places):
            if run or not words:
                words.append(("", []))
            words[-1] = (words[-1][0] + char, [*words[-1][1], place])
        found.append(words)
    return found


def repair_page_lines(
    page: int, lines: list[str], geometry: list[GlyphLine] | None,
) -> tuple[list[str], list[SpacingRepair]]:
    """Repair an extractor's lines of one page; returns lines and provenance.

    ``geometry`` (classified PDFium glyph lines) may be ``None``; then only the
    text-only rule for letter-spaced lines applies. Lines that need no change
    are returned exactly as given.
    """
    spaced_page = letter_spaced_page("\n".join(lines))
    reference = _PageGeometry(geometry) if geometry else None
    repaired, repairs = [], []
    for line in lines:
        if not line.strip():
            repaired.append(line)
            continue
        chars, runs = _segments(line)
        classes = reference.classes_for(chars) if reference is not None else None
        if classes is None:
            if spaced_page and letter_spaced_line(line):
                text, joins, kept = repair_letter_spaced_line(line)
                if joins:
                    repairs.append(SpacingRepair(page, line, text, joins, 0, "text"))
                    repaired.append(text)
                    continue
            repaired.append(line)
            continue
        # An extractor keeps text of nearby baselines on one line, and so
        # merges physically separate lines (wrapped prompt lines, answer cells
        # beside a prompt): "invented" + "garden" became "inventedgarden" in
        # pypdf 6.21 and "invented garden" since 7.0. PDFium's glyphs show
        # where the baseline really changes. Text that goes back to the left
        # there is another physical line; then every line change of that line
        # is restored. A raised or lowered sign goes on without a space
        # ("kg/m" + "2"): no line change. On a letter-spaced page a single
        # space is only a letter gap, so it says nothing against a merge.
        changes = [k for k in range(1, len(chars))
                   if classes[k] == "return" or (classes[k] == "break" and runs[k])]
        merged = any(classes[k] == "return" or (spaced_page and runs[k] == 1) for k in changes)
        cuts = changes if merged else []
        bounds = [0, *cuts, len(chars)]
        pieces = [_repair_piece(chars[a:b], runs[a:b], classes[a:b], spaced_page)
                  for a, b in zip(bounds, bounds[1:])]
        if cuts:
            for index, (text, joins, splits) in enumerate(pieces):
                repairs.append(SpacingRepair(page, line, text, joins,
                                             splits + (len(cuts) if index == 0 else 0),
                                             "geometry"))
                repaired.append(text)
            continue
        text, joins, splits = pieces[0]
        if joins or splits:
            repairs.append(SpacingRepair(page, line, text, joins, splits, "geometry"))
            repaired.append(text)
        else:
            repaired.append(line)
    return repaired, repairs


def _repair_piece(chars: str, runs: list[int], classes: list[str],
                  spaced_page: bool) -> tuple[str, int, int]:
    """Whitespace of one physical line: (text, spaces removed, gaps restored)."""
    out, joins, splits = [], 0, 0
    for k, char in enumerate(chars):
        if k:
            kind = classes[k]
            gap = runs[k]
            if spaced_page:
                # Real word gaps: two spaces from the extractor, or a wide
                # gap / line change in the glyph geometry.
                if gap >= 2 or kind in ("word", "break"):
                    out.append(" ")
                    splits += int(gap == 0)
                else:
                    joins += int(gap == 1)
            elif gap == 1 and kind in ("split", "tight"):
                joins += 1
            else:
                out.append(" " * gap)
        out.append(char)
    text = "".join(out)
    if spaced_page:
        text = " ".join(text.split())
    return text, joins, splits


def pdf_page_lines(page) -> list[str]:
    """The text layer of a pypdf page in lines, joined letters as letters."""
    return (page.extract_text() or "").translate(LIGATURES).splitlines()


def repair_pdf_text(source, pages: list[tuple[int, list[str]]], *,
                    glyphs: dict[int, list[GlyphLine]] | None = None) -> tuple[
    list[tuple[int, list[str]]], tuple[SpacingRepair, ...]
]:
    """Repair the extracted lines of PDF pages using PDFium glyph geometry.

    ``source`` is a path or bytes; ``pages`` holds ``(page number, lines)``;
    ``glyphs`` takes the classified glyph lines of every page, for its tables.
    If PDFium cannot read the document, the text-only rule is used for
    letter-spaced pages and nothing else changes.
    """
    try:
        import pypdfium2 as pdfium

        pdf = pdfium.PdfDocument(source)
    except Exception:  # missing engine or unreadable file: text-only rule
        pdf = None
    out, repairs = [], []
    try:
        for number, lines in pages:
            geometry = None
            if pdf is not None and 1 <= number <= len(pdf):
                try:
                    geometry = pdf_page_glyph_lines(pdf, number)
                except Exception:
                    geometry = None
            if glyphs is not None and geometry:
                glyphs[number] = geometry
            fixed, found = repair_page_lines(number, lines, geometry)
            out.append((number, fixed))
            repairs += found
    finally:
        if pdf is not None:
            pdf.close()
    return out, tuple(repairs)


def repair_summary(repairs) -> str:
    """One-line description for document warnings (no source wording)."""
    repairs = tuple(repairs)
    if not repairs:
        return ""
    pages = sorted({r.page for r in repairs})
    joins = sum(r.joins for r in repairs)
    methods = sorted({r.method for r in repairs})
    return (
        f"Letter-spacing in the PDF text layer was repaired on page(s) "
        f"{', '.join(map(str, pages))}: {len(repairs)} line(s), {joins} split(s) "
        f"inside words joined ({' + '.join(methods)} evidence). Only whitespace was "
        "changed; compare the wording with the source page."
    )


__all__ = [
    "SpacingRepair", "Glyph", "GlyphLine", "classify_lines", "letter_spaced_line",
    "letter_spaced_page", "marks_apart", "page_direction", "pdf_page_glyph_lines", "pdf_page_lines",
    "pdfium_glyph_lines", "places_of_lines", "repair_letter_spaced_line", "repair_page_lines",
    "repair_pdf_text", "repair_summary", "sideways_labels", "spurious_space_indices",
    "turned_box",
]
