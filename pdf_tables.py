"""The tables of a PDF whose statements print no item numbers (docs D53).

The text of a PDF comes in lines, and a row of a table without item numbers
looks like any other line. Here the words of these lines get their places on
the page (from PDFium's glyphs), :mod:`page_tables` finds the cells, and
:mod:`table_forms` says which tables are questionnaire forms, by the rules
that hold for Word files. The rows of such a form take the place of its lines:

* a statement keeps the text of the lines it was printed in; nothing is
  read from the picture, on which only the rules of the table are looked for;
* a table goes on on the next page when its columns do and no other text
  stands between; its repeated header is not an item, and a statement that a
  page break divides is one;
* every row knows its page and its place there;
* the program numbers the rows and says so. No number is said to be printed.

Tables that print item numbers keep the reading by lines, and get the answers
that are named over their columns. Where the lines do not give all their rows
the rows of the table are read instead, as in a Word file.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from difflib import SequenceMatcher
import re

from ocr_layout import BBox, OCRBlock, OCRLine, OCRPage, OCRWord, box_center, union_box
from page_tables import (
    PICTURE_DPI, Cell, PageRules, PageTable, TableRow, goes_on, is_answer, lines_of, rules_on, tables_on,
    usual_answers, with_whole_words,
)

FOOT, HEAD = 0.9, 0.1       # running lines stand in these margins of a page
_ITEM_NUMBER = re.compile(r"\d{1,3}\s*[.)]?$")
_BOLD = re.compile(r"bold|black|heavy|demi", re.I)


@dataclass(frozen=True)
class RowPlace:
    """Where a row of a form stands: the box of its statement on its page."""
    page: int
    number: int
    prompt: str
    box: BBox


class OwnLine(str):
    """A line of a table that prints item numbers. It stays as it is; the
    table's own rows take its place where the lines do not give them all."""

    table: int

    def __new__(cls, text: str, *, table: int):
        line = super().__new__(cls, text)
        line.table = table
        return line


@dataclass(frozen=True)
class NumberedTable:
    """A form with item numbers, and its rows as lines of text."""
    form: object
    table: int
    lines: tuple[tuple[int, str], ...]


def with_rows_of(lines, tables) -> list[tuple[int, str]]:
    """The lines of a document with the rows of these tables for theirs."""
    rows = {table.table: table.lines for table in tables}
    out, done = [], set()
    for number, line in lines:
        t = getattr(line, "table", None) if isinstance(line, OwnLine) else None
        if t not in rows:
            out.append((number, line))
        elif t not in done:
            done.add(t)
            out += rows[t]
    return out


@dataclass(frozen=True)
class Scan:
    """A page that OCR read: its words, and the rules of its picture."""
    layout: OCRPage
    rules: PageRules = PageRules()


@dataclass
class _Page:
    number: int
    lines: list[str]
    words: list[list[OCRWord]]          # of every line; empty: its place is not known
    layout: OCRPage | None = None
    turn: int = 0                       # degrees from the reading direction to the page as shown
    first: dict[str, int] | None = None     # PDFium's index of the first letter of every word
    bold: frozenset[str] = frozenset()      # the words printed in bold
    scanned: bool = False
    rules: PageRules = PageRules()
    tables: list[PageTable] = ()


@dataclass
class _Table:
    """A table of the document, which can go on over several pages."""
    parts: list[tuple[int, PageTable]]
    rows: list[tuple[int, TableRow]]    # with the page of each
    bold: tuple[bool, ...] = ()
    heads: int = 0                      # first rows that a later page prints again
    joined_words: bool = False          # words of its head were divided between lines

    @property
    def texts(self) -> tuple[tuple[str, ...], ...]:
        return tuple(tuple(cell.text for cell in row.cells) for _, row in self.rows)


# ------------------------------------------------------------- words and places
def _placed(number: int, lines: list[str], glyph_lines, size, origin, shown: int) -> _Page:
    """The words of the lines of a page at their places, read upright."""
    from letter_spacing import page_direction, places_of_lines, sideways_labels, turned_box
    from visual_survey_review import _rotate_box

    width, height = size
    direction = page_direction(glyph_lines, shown // 90 % 4)

    def fraction(box, quarter: int) -> BBox:
        left, bottom, right, top = turned_box(box, (4 - quarter) % 4)
        x0, x1 = (left - origin[0]) / width, (right - origin[0]) / width
        y0, y1 = 1 - (top - origin[1]) / height, 1 - (bottom - origin[1]) / height
        return _rotate_box((x0, y0, x1, y1), 90 * direction)

    glyphs = [glyph for line in glyph_lines for glyph in line.glyphs]
    label_of: dict[int, int] = {}
    labels = sideways_labels(glyph_lines, direction)
    for k, (_, indices) in enumerate(labels):
        label_of.update(dict.fromkeys(indices, k))
    page = _Page(number, lines, [[] for _ in lines], turn=(shown - 90 * direction) % 360)
    label_lines: dict[int, int] = {}
    page.first = {}
    for n, words in enumerate(places_of_lines(lines, glyph_lines)):
        for text, places in words or ():
            own = [glyphs[p] for p in places]
            across = {label_of[g.index] for g in own if g.index in label_of}
            if across:                          # a label that runs up the page is one word
                for k in across:
                    label_lines.setdefault(k, n)
                continue
            box = union_box(fraction(g.box, g.direction) for g in own)
            if box[2] - box[0] <= 0 or box[3] - box[1] <= 0:
                continue
            page.words[n].append(OCRWord(f"l{n}-w{len(page.words[n])}", text, box, None, f"l{n}"))
            page.first[page.words[n][-1].id] = own[0].index
    for k, n in label_lines.items():
        text, indices = labels[k]
        own = [g for g in glyphs if g.index in set(indices)]
        box = union_box(fraction(g.box, g.direction) for g in own)
        page.words[n].append(OCRWord(f"l{n}-s{k}", text, box, None, f"l{n}"))
    built = tuple(OCRLine(f"l{n}", "b", tuple(words), union_box(w.box for w in words))
                  for n, words in enumerate(page.words) if words)
    if built:
        block = OCRBlock("b", built, union_box(line.box for line in built))
        page.layout = OCRPage(number, int(width), int(height), (block,), "pdf_text_layer")
    return page


def _picture(pdf, page: _Page, size, origin):
    """``(picture, letters)``: the page upright in its reading direction, as
    grey levels, and where its letters stand; None where it is only text."""
    import numpy as np
    import pypdfium2.raw as pdfium_c

    from visual_survey_review import _rotate_box

    sheet = pdf[page.number - 1]
    try:
        kinds = (pdfium_c.FPDF_PAGEOBJ_PATH, pdfium_c.FPDF_PAGEOBJ_IMAGE,
                 pdfium_c.FPDF_PAGEOBJ_FORM, pdfium_c.FPDF_PAGEOBJ_SHADING)
        count = pdfium_c.FPDFPage_CountObjects(sheet.raw)
        if not any(pdfium_c.FPDFPageObj_GetType(pdfium_c.FPDFPage_GetObject(sheet.raw, k)) in kinds
                   for k in range(count)):
            return None, ()
        bitmap = sheet.render(scale=PICTURE_DPI / 72, rotation=-page.turn % 360, grayscale=True)
        try:
            gray = np.array(bitmap.to_pil().convert("L"))
        finally:
            bitmap.close()
        width, height = size
        upright = (sheet.get_rotation() - page.turn) % 360
        textpage = sheet.get_textpage()
        try:
            boxes = []
            for index in range(min(textpage.count_chars(), 60_000)):
                left, bottom, right, top = textpage.get_charbox(index)
                if right > left and top > bottom:
                    boxes.append(_rotate_box((
                        (left - origin[0]) / width, 1 - (top - origin[1]) / height,
                        (right - origin[0]) / width, 1 - (bottom - origin[1]) / height), upright))
        finally:
            textpage.close()
        return gray, boxes
    finally:
        sheet.close()


def _first_word_of(row: TableRow) -> str | None:
    return next((w.id for cell in row.cells for w in cell.words), None)


def _bold_words(pdf, page: _Page) -> frozenset[str]:
    """The words of a page that are printed in bold, by the name of their type."""
    import ctypes

    import pypdfium2.raw as pdfium_c

    sheet = pdf[page.number - 1]
    textpage = sheet.get_textpage()
    name, flags, found = ctypes.create_string_buffer(160), ctypes.c_int(), []
    try:
        for word, index in page.first.items():
            pdfium_c.FPDFText_GetFontInfo(textpage.raw, index, name, 160, flags)
            if _BOLD.search(name.value.decode("utf-8", "replace")):
                found.append(word)
    finally:
        textpage.close()
        sheet.close()
    return frozenset(found)


# ------------------------------------------------------------ over several pages
def _same_columns(a: PageTable, b: PageTable) -> bool:
    return len(a.columns) == len(b.columns) and all(
        abs(x[0] - y[0]) < 0.015 for x, y in zip(a.columns[1:], b.columns[1:]))


def _running(pages: list[_Page], page: _Page, table: PageTable, below: bool) -> bool:
    """Nothing but running lines stands below (above) a table on its page: a
    page number, or what stands in the margin of another page too."""
    def margin(sheet: _Page, foot: bool) -> dict[int, str]:
        found = {}
        for n, words in enumerate(sheet.words):
            if words:
                y = box_center(union_box(w.box for w in words))[1]
                if y > FOOT if foot else y < HEAD:
                    found[n] = re.sub(r"\d+", "#", " ".join(sheet.lines[n].split()))
        return found

    own = margin(page, below)
    others = {text for sheet in pages if sheet is not page for text in margin(sheet, below).values()}
    for n, words in enumerate(page.words):
        if not words or not any(
                y > table.box[3] if below else y < table.box[1]
                for y in (box_center(w.box)[1] for w in words)):
            continue
        text = own.get(n)
        if text is None or text not in others and re.search(r"[^\W\d_]{4}", text):
            return False
    return True


def _rest_above(page: _Page) -> bool:
    """Only the end of a statement of the page before stands above the first
    table of this one: in its column, and not as a sentence begins."""
    table = page.tables[0]
    k = len(table.columns) - table.answers - 1
    if not table.answers or k < 0:
        return False
    left, right = table.columns[k]
    lines = lines_of(w for w in page.layout.words if 0.02 < box_center(w.box)[1] < table.box[1])
    return (0 < len(lines) <= 3 and lines[0][0].text[:1].islower()
            and all(line[0].box[0] >= left - 0.004 and line[-1].box[2] <= right + 0.002 for line in lines))


def _alike(a: PageTable, b: PageTable) -> bool:
    """The rows of both have the same answers, or have none."""
    x, y = usual_answers(a), usual_answers(b)
    if x[-2:] == y[-2:] or len(a.rows) < 3 or len(b.rows) < 3:
        return True
    # On the last page there can be the end of a statement, one more row and
    # the row of sums: most of them have no answers, and the one has them.
    few, usual = (b, x) if len(b.rows) <= len(a.rows) else (a, y)
    said = {tuple(cell.text.strip() for cell in row.cells)[-len(usual):] for row in few.rows}
    return len(few.rows) < 6 and any(usual) and {s for s in said if s and all(map(is_answer, s))} == {usual}


def _heading_at_foot(pages: list[_Page], page: _Page, table: PageTable) -> list[TableRow] | None:
    """What stands below a table at the foot of its page: nothing ([]), or one
    line that names its rows on the next page. None: other text."""
    if _running(pages, page, table, True):
        return []
    below = [words for words in page.words if words and box_center(
        union_box(w.box for w in words))[1] > table.box[3]]
    words = sorted((w for line in below for w in line), key=lambda w: w.box[0])
    box = union_box(w.box for w in words)
    k = len(table.columns) - table.answers - 1
    high = box[3] - box[1]
    if not table.answers or k < 0 or len(lines_of(words)) > 1 or len(words) > 8 or words[-1].text[-1:] in ".?!" \
            or box[0] < table.columns[k][0] - 0.01 or box[2] > table.columns[k][1] + 0.01 \
            or box[1] - table.box[3] > 1.6 * high:
        return None
    return [TableRow(tuple(Cell(tuple([" ".join(w.text for w in words)]) if n == k else (),
                                tuple(words) if n == k else (), (lo, box[1], hi, box[3]), n, n)
                           for n, (lo, hi) in enumerate(table.columns)), box[1], box[3])]


def _joined(pages: list[_Page]) -> list[_Table]:
    tables: list[_Table] = []
    for page in pages:
        for k, found in enumerate(page.tables):
            last = tables[-1] if tables else None
            before = last.parts[-1] if last else None
            heading = _heading_at_foot(pages, _page(pages, before[0]), before[1]) if before else None
            alike = before is not None and _alike(before[1], found)
            if (last is not None and k == 0 and before[0] == page.number - 1
                    and before[1] is _page(pages, before[0]).tables[-1]
                    and (alike and _same_columns(before[1], found)
                         # The same head over other answers begins another table.
                         or (alike or page.scanned) and len(before[1].columns) == len(found.columns)
                         and _all(last.rows[0][1]) == _all(found.rows[0]) != "")
                    and heading is not None and _running(pages, page, found, False)):
                last.parts.append((page.number, found))
                last.rows += [(before[0], row) for row in heading]
                _go_on(last, page.number, list(found.rows), page.scanned)
            else:
                tables.append(_Table([(page.number, found)], [(page.number, r) for r in found.rows]))
    return tables


def _end_on_next_page(pages: list[_Page], table: _Table) -> None:
    """The last statement of a table that ends at the foot of a page can have
    its last line at the top of the next one, where no row follows."""
    number, part = table.parts[-1]
    after = next((page for page in pages if page.number == number + 1), None)
    where, last = table.rows[-1]
    k = len(part.columns) - part.answers - 1
    if after is None or not part.answers or where != number or not 0 <= k < len(last.cells) \
            or not last.cells[k].words or last.cells[k].text.endswith((".", "?", "!")) \
            or not _running(pages, _page(pages, number), part, True):
        return
    left, right = part.columns[k]
    lines = lines_of(w for w in after.layout.words if w.box[1] > 0.02)
    high = max((w.box[3] - w.box[1] for w in last.cells[k].words), default=0.0)
    said = [line for _, row in table.rows for line in lines_of(row.cells[min(k, len(row.cells) - 1)].words)
            if line[-1].box[2] <= right + 0.002]
    wide = max((line[-1].box[2] - line[0].box[0] for line in said), default=0.0)
    end, above = 0, lines_of(last.cells[k].words)[-1]
    while end < min(3, len(lines)):
        line = lines[end]
        if (line[0].box[0] < left - 0.004 or line[-1].box[2] > right + 0.002
                or not line[0].text[:1].islower() or not goes_on(above, line, wide)
                or end and line[0].box[1] - above[0].box[3] > high):
            break
        end, above = end + 1, line
    below = lines[end][0].box[1] if end < len(lines) else 1.0
    if not end or below - max(w.box[3] for w in above) < 0.8 * high or any(
            t.box[1] < above[0].box[3] for t in after.tables):
        return
    words = [w for line in lines[:end] for w in line]
    top, bottom = min(w.box[1] for w in words), max(w.box[3] for w in words)
    rest = TableRow(tuple(Cell(tuple(" ".join(w.text for w in line) for line in lines[:end])
                               if n == k else (), tuple(words) if n == k else (), (lo, top, hi, bottom), n, n)
                          for n, (lo, hi) in enumerate(part.columns)), top, bottom)
    table.rows[-1] = (where, _one_row(last, rest))
    table.parts.append((after.number, replace(part, page=after.number, box=(left, top, right, bottom),
                                              rows=(rest,))))


def _page(pages: list[_Page], number: int) -> _Page:
    return next(page for page in pages if page.number == number)


def _said(row: TableRow) -> tuple[str, ...]:
    return tuple(" ".join(cell.text.split()) for cell in row.cells)


def _all(row: TableRow) -> str:
    return "".join("".join(cell.text.split()) for cell in dict.fromkeys(row.cells))


def _printed_the_same(a: TableRow, b: TableRow, scanned: bool) -> bool:
    if not scanned:
        return _all(a) == _all(b)
    # OCR reads the same head a little differently on every page.
    letters = [re.sub(r"[\W\d_]", "", "".join(_said(row)[1:])) for row in (a, b)]
    return min(map(len, letters)) >= 6 and SequenceMatcher(None, _all(a), _all(b)).ratio() >= 0.6


def _go_on(table: _Table, page: int, rows: list[TableRow], scanned: bool = False) -> None:
    """The rows of a table on its next page: without the header that is
    printed again, and with the end of a statement at its beginning."""
    # A title right above the table can have become its first row.
    first = next((k for k, (_, row) in enumerate(table.rows[:3]) if _printed_the_same(
        rows[0], row, scanned)), 0)
    k = 0
    while k < min(len(rows), len(table.rows) - first, 4) and _printed_the_same(
            rows[k], table.rows[first + k][1], scanned):
        k += 1
    rows, table.heads = rows[k:], max(first + k if k else 0, table.heads)
    if rows and _is_rest(table.rows[-1][1], rows[0], [*(r for _, r in table.rows), *rows]):
        where, last = table.rows[-1]
        table.rows[-1] = (where, _one_row(last, rows[0]))
        rows = rows[1:]
    table.rows += [(page, row) for row in rows]


def _is_rest(last: TableRow, row: TableRow, rows: list[TableRow]) -> bool:
    """The first row of a page is the end of the last one of the page before."""
    k = 1 if len(row.cells) > 1 and sum(bool(_ITEM_NUMBER.match(_said(r)[0])) for r in rows) \
        >= 0.5 * len(rows) else 0
    text, before = _said(row), _said(last)
    if not text[k] or not before[k] or k and text[0] or not text[k][:1].islower():
        return False
    answered = sum(any(_said(r)[k + 1:]) for r in rows) >= 0.6 * len(rows)
    if answered:
        return any(text[k + 1:]) != any(before[k + 1:]) or not any(text[k + 1:])
    return not before[k].endswith((".", "?", "!"))


def _one_row(a: TableRow, b: TableRow) -> TableRow:
    """A row and its end on the next page. Its number and its answers are
    printed once; the statement goes on."""
    goes_on_in = next(k for k, cell in enumerate(b.cells) if cell.lines)
    return TableRow(tuple(
        replace(x, lines=x.lines + y.lines) if k == goes_on_in or not x.lines else x
        for k, (x, y) in enumerate(zip(a.cells, b.cells))), a.top, a.bottom)


# ---------------------------------------------------------------------- the forms
def _paragraphs(page: _Page, order: list[int]) -> list[str]:
    """Lines of text, those of one paragraph joined."""
    wide = max((words[-1].box[2] - words[0].box[0] for words in map(page.words.__getitem__, order)
                if words), default=1.0)
    out: list[str] = []
    before = None
    for n in order:
        words, text = page.words[n], " ".join(page.lines[n].split())
        if not text:
            before = None
            continue
        if before and words and text[:1].islower() and goes_on(before, words, wide):
            out[-1] += " " + text
        else:
            out.append(text)
        before = words
    return out


def with_forms(source, lines: list[tuple[int, str]], glyphs: dict[int, list],
               scans: dict[int, Scan] | None = None):
    """``(lines, tables, places, left)``: the lines of a PDF with the rows of
    its unnumbered forms in place of theirs, its forms with item numbers, the
    place of every row, and the rows that look like items and are in no form,
    each with its page. ``glyphs``: the classified glyph lines of its pages;
    ``scans``: the pages that OCR read, whose lines are those of the layout."""
    import pypdfium2 as pdfium

    by_page: dict[int, list[str]] = {}
    for number, line in lines:
        by_page.setdefault(number, []).append(line)
    pages: list[_Page] = []
    pdf = pdfium.PdfDocument(source)
    try:
        for number, own in sorted(by_page.items()):
            before = pages[-1].tables[-1:] if pages and pages[-1].number == number - 1 else ()
            if scans and number in scans:
                scan = scans[number]
                page = _Page(number, own, [list(line.words) for line in scan.layout.lines],
                             scan.layout, rules=scan.rules, scanned=True)
                if len(page.words) == len(own):
                    page.tables = tables_on(page.layout, page.rules, before=before, scanned=True)
                    pages.append(page)
                continue
            if not glyphs.get(number):
                continue
            sheet = pdf[number - 1]
            try:
                width, height = sheet.get_size()
                shown = sheet.get_rotation()
                box = sheet.get_bbox()
            finally:
                sheet.close()
            if shown in (90, 270):
                width, height = height, width
            page = _placed(number, own, glyphs[number], (width, height), box[:2], shown)
            if page.layout is not None:
                page.bold = _bold_words(pdf, page)
                gray, letters = _picture(pdf, page, (width, height), box[:2])
                if gray is not None:
                    page.rules = rules_on(page.layout, gray, PICTURE_DPI, letters=letters)
                page.tables = tables_on(page.layout, page.rules, before=before, bold=page.bold)
                pages.append(page)
        for page, after in zip(pages, pages[1:]):
            # A table can begin with one or two rows at the foot of a page,
            # and the last of them can end on the next one.
            if after.number != page.number + 1 or not after.tables:
                continue
            rest = _rest_above(after)
            if (rest or _running(pages, after, after.tables[0], False)) and not (
                    page.tables and _same_columns(page.tables[-1], after.tables[0])
                    and _alike(page.tables[-1], after.tables[0])):
                earlier = next((p for p in pages if p.number == page.number - 1), None)
                page.tables = tables_on(page.layout, page.rules, after=after.tables[:1], bold=page.bold,
                                        before=earlier.tables[-1:] if earlier is not None else (),
                                        scanned=page.scanned)
                if rest and page.tables:
                    after.tables = tables_on(after.layout, after.rules, before=page.tables[-1:],
                                             bold=after.bold, scanned=after.scanned)
        tables = _joined(pages)
        for table in tables:
            _end_on_next_page(pages, table)
        for table in tables:
            table.bold = tuple(_first_word_of(row) in _page(pages, number).bold
                               for number, row in table.rows)
    finally:
        pdf.close()
    if not tables:
        return lines, (), (), ()
    words = {word for _, line in lines for word in line.split()}
    for table in tables:
        _whole_words(table, words)
    return _in_place(lines, pages, tables)


def _whole_words(table: _Table, words: set[str]) -> None:
    """The head of a table with the words joined that a narrow column divides."""
    said = table.texts
    heads = next((k for k, row in enumerate(said) if not any(
        re.search(r"[^\W\d_]", text) for text in row[-2:])), 0)
    if not heads:
        return
    head = PageTable(table.parts[0][0], table.parts[0][1].box, tuple(r for _, r in table.rows[:heads]),
                     table.parts[0][1].columns, table.parts[0][1].ruled)
    fixed, table.joined_words = with_whole_words(head, heads, words)
    table.rows[:heads] = [(n, row) for (n, _), row in zip(table.rows, fixed.rows)]


def _in_place(lines, pages: list[_Page], tables: list[_Table]):
    from form_parts import PartHeading, TableLine
    from scientific_survey_import import (
        WORDS_WERE_DIVIDED, _answered_row, _form_lines, _table_row_lines, rows_by_order,
    )
    from table_forms import DocxBlock, find_forms, rows_in_no_form

    # Which line of a page is in which table: most of its words are.
    inside: dict[tuple[int, int], int] = {}
    for t, table in enumerate(tables):
        for number, part in table.parts:
            used = {w.id for row in part.rows for cell in row.cells for w in cell.words}
            for n, words in enumerate(_page(pages, number).words):
                if words and sum(w.id in used for w in words) > len(words) / 2:
                    inside[number, n] = t
    # The document as Word has it: paragraphs and tables in their order.
    blocks, block_of, texts = [], {}, []
    count: dict[int, int] = {}
    known = {page.number: page for page in pages}

    def text_so_far() -> None:
        for paragraph in texts:
            blocks.append(DocxBlock(len(blocks), "paragraph", paragraph))
        texts.clear()

    pending: list[int] = []
    current = None
    for number, line in [*lines, (None, "")]:
        n = count.get(number, 0)
        count[number] = n + 1
        if number != current:
            if current in known:
                texts.extend(_paragraphs(known[current], pending))
            pending, current = [], number
        t = inside.get((number, n))
        if t is None:
            if number in known:
                pending.append(n)
            elif line.strip():
                texts.append(" ".join(line.split()))
            continue
        if t not in block_of:
            texts.extend(_paragraphs(known[number], pending))
            pending = []
            text_so_far()
            block_of[t] = len(blocks)
            blocks.append(DocxBlock(len(blocks), "table", rows=tables[t].texts, bold=tables[t].bold,
                                    heads=tables[t].heads))
    text_so_far()
    forms = {form.block_index: form for form in find_forms(blocks)}
    table_of = {block: t for t, block in block_of.items()}
    left = tuple((tables[table_of[block]].rows[row - 1][0], text)
                 for block, row, text in rows_in_no_form(blocks, forms.values()))
    out: list = []
    places: list[RowPlace] = []
    numbered: list = []
    done: set[int] = set()
    count.clear()
    for number, line in lines:
        n = count.get(number, 0)
        count[number] = n + 1
        t = inside.get((number, n))
        form = forms.get(block_of[t]) if t is not None else None
        if form is None:
            out.append((number, line))
            continue
        if form.numbered:
            row = _row_of(_page(pages, number), n, tables[t], form)
            if row == "heading":            # it names the items under it
                out.append((number, PartHeading(" ".join(line.split()))))
            elif row != "head":
                out.append((number, OwnLine(line, table=t) if type(line) is str else line))
        if t in done:
            continue
        done.add(t)
        table = tables[t]
        first = table.rows[0][0]
        scale = form.scale and replace(form.scale, page=first, issues=(
            *form.scale.issues, *((WORDS_WERE_DIVIDED,) if table.joined_words else ())))
        form = replace(form, id=f"pdf-table-{t + 1}", scale=scale)
        if form.numbered and known[first].scanned:
            numbered.append(NumberedTable(form, t, tuple(_scanned_rows(table, form))))
        elif form.numbered:
            numbered.append(NumberedTable(form, t, tuple(
                (table.rows[k][0], said if isinstance(said, PartHeading) else TableLine(
                    " ".join(said.split()), table=t, answered=_answered_row(row)))
                for k, row in enumerate(table.texts)
                # The labels over the columns are the scale of the form, not its name.
                if not (k + 1 in form.header_rows and scale and scale.evidence == "header")
                for said in _table_row_lines(row, k + 1 in form.headings))))
        else:
            rows = _form_lines(table.texts, form, rows_by_order(first, len(form.rows)))
            out += [(table.rows[k - 1][0], row) for k, row in rows]
        for row in form.rows:
            where, at = table.rows[row.table_row - 1]
            words = [w.box for cell in at.cells[:len(at.cells) - form.answer_columns]
                     for w in cell.words]
            if words:
                places.append(RowPlace(where, row.number, row.statement,
                                       _shown(union_box(words), known[where].turn)))
    return out, tuple(numbered), tuple(places), left


def _scanned_rows(table: _Table, form) -> list[tuple[int, str]]:
    """The rows of a scanned form with item numbers, each with what OCR made
    of its number where that is not the number itself."""
    from form_parts import PartHeading
    from ocr_table_rows import TableRow as ScannedRow, read_number, structured_row

    items, out = {row.table_row: row for row in form.rows}, []
    for k, (page, row) in enumerate(table.rows, 1):
        item = items.get(k)
        if item is None:
            if k in form.headings:
                out.append((page, PartHeading(next(text for text in map(str.strip, _said(row)) if text))))
            elif k not in form.header_rows:
                out += [(page, " ".join(text for text in dict.fromkeys(_said(row)) if text))]
            continue
        read = " ".join(w.text for w in row.cells[0].words) if len(row.cells) > form.answer_columns + 1 \
            else str(item.number)
        found = read_number(read, item.number)
        source = found[1] if found is not None and found[0] == item.number else "inferred"
        statement = row.cells[-form.answer_columns - 1]
        words = [w for cell in row.cells[:-form.answer_columns] for w in cell.words]
        out.append((page, structured_row(ScannedRow(
            page, item.number, read, source, item.statement, item.cell_text,
            union_box(w.box for w in words), (), max(1, len(statement.lines)), (), form.id),
            {form.id: form.scale}, {form.id: form.title}, {form.id: form.issues})))
    return out


def _row_of(page: _Page, n: int, table: _Table, form) -> str:
    """What the row is that line ``n`` of a page stands in: "head" when it
    names the columns and the form has these labels (read as text they would
    name the answers of later questions), "heading", or ""."""
    if not page.words[n]:
        return ""
    kinds = {}
    for k in form.headings:
        kinds[_plain(table.rows[k - 1][1])] = "heading"
    if form.scale is not None and form.scale.evidence == "header":
        for k in form.header_rows:
            kinds[_plain(table.rows[k - 1][1])] = "head"
    for number, part in table.parts:
        for row in part.rows if number == page.number else ():
            kind = kinds.get(_plain(row))
            if kind:
                ids = {w.id for cell in row.cells for w in cell.words}
                if all(w.id in ids for w in page.words[n]):
                    return kind
    return ""


def _squeezed(texts) -> str:
    return "|".join("".join(text.split()) for text in texts)


def _plain(row: TableRow) -> str:
    return _squeezed(cell.text for cell in row.cells)


def _shown(box: BBox, turn: int) -> BBox:
    from visual_survey_review import _rotate_box

    return _rotate_box(box, turn)


__all__ = ["NumberedTable", "OwnLine", "RowPlace", "Scan", "with_forms", "with_rows_of"]
