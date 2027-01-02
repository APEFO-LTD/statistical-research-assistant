"""Questionnaire forms in tables, read from the structure of a document.

A Word file keeps its paragraphs, headings and tables in document order, so
a DOCX questionnaire is read structure-first (paragraphs, tables, rows,
cells, headings) before any text heuristics. The tables of a PDF and of a
scan are read by the same rules once :mod:`page_tables` has found their cells
(docs D53):

* A table whose statement column holds statements and whose other columns
  print the same short answer codes or labels on most rows is a
  questionnaire FORM. Item numbers printed in the cells (or in a number
  column) are kept; without them the items are numbered by row order, the
  header row excluded.
* A row that names the items under it is not one of them: one cell across the
  table ("Part B: at work"), the header printed again, or a row without the
  answers that the others have. Neither is a row of sums.
* Without item numbers a form may also have boxes (☐ ○) or nothing in its
  answer cells. Empty cells say little: such a table is a form only when its
  header or its instruction names an answer for every column. A row of it that
  is much shorter than the others is an item and says that it may be a heading.
* Each form is titled by the nearest heading before its table.
* Each form documents its OWN answer options: the labels of its header row
  ("Hardly ever | Now and then | ..."), the instruction just before the
  table ("1 = Not at all; 2 = Slightly; ...") or labels printed in every
  row's own cells. They become a
  :class:`scientific_survey_import.DocumentedScale` — evidence for a shared
  response scale that the researcher still has to confirm.

In a table WITH item numbers, binary answer cells (True/False), marker cells
(○ □) and cells printing a code with its label on two lines keep their
established handling (:mod:`binary_responses`, :mod:`matrix_reconstruction`,
:mod:`repeated_choices`). Pure data processing; no OCR, network or UI.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from io import BytesIO
from pathlib import Path
import re
from statistics import median

from binary_responses import match_header
from response_scales import code_label_pairs
from form_parts import is_part_heading
from form_titles import is_plain_heading
from item_levels import counts_up, in_order, level_cell, level_text
from scientific_survey_import import DocumentedScale, is_title_line
from scoring_evidence import is_sum

MIN_FORM_ROWS = 3
MAX_ANSWER_COLUMNS = 11
# Share of statement rows that must print the same answer cells.
SIGNATURE_SHARE = 0.6
_NUMBER_CELL = re.compile(r"^\s*(\d{1,3})\s*[.)]?\s*\*?\s*$")
_INLINE_NUMBER = re.compile(r"^\s*(\d{1,3})\s*[.)]\s*(\S.*)$", re.S)
_MARKER_CHARS = set("○◯◦●□☐■▢◻◽⬜❍·•[]() ")
_MARK = "☐"             # stands for any empty box in what is compared
_CODE_CELL = re.compile(r"[(\[]?(-?\d{1,2})[)\].]?")
_COLUMN_TITLE_WORDS = {
    "statement", "statements", "item", "items", "question", "questions", "prompt",
    "no", "no.", "nr", "nr.", "#", "№", "apgalvojums", "apgalvojumi", "jautājums",
    "jautājumi", "utverždenie", "утверждение", "утверждения", "вопрос", "вопросы",
}


@dataclass(frozen=True)
class DocxBlock:
    """A paragraph or a table, in document order."""
    index: int
    kind: str                                   # "paragraph" | "table"
    text: str = ""                              # paragraph text
    style: str = ""                             # paragraph style name
    heading_level: int | None = None            # 0 = Title, 1 = Heading 1, ...
    rows: tuple[tuple[str, ...], ...] = ()      # table cell texts per row
    bold: tuple[bool, ...] = ()                 # rows whose first text is bold
    heads: int = 0                              # first rows that every page prints again


@dataclass(frozen=True)
class FormRow:
    number: int
    printed: bool          # the number is printed in the source (cell or column)
    statement: str
    cell_text: str         # the statement cell exactly as printed (whitespace normalised)
    table_row: int         # 1-based row of the table
    answers: tuple[str, ...]
    may_be_heading: bool = False
    source_number: str = ""        # "2.1" when the source numbers in two levels


@dataclass(frozen=True)
class TableForm:
    id: str
    block_index: int
    table_number: int
    title: str
    instruction: str
    header: tuple[str, ...]
    rows: tuple[FormRow, ...]
    answer_columns: int
    scale: DocumentedScale | None
    numbered: bool
    issues: tuple[str, ...] = ()
    header_rows: tuple[int, ...] = ()           # 1-based, as FormRow.table_row
    headings: tuple[int, ...] = ()              # rows that name the rows under them
    left_out: tuple[int, ...] = ()              # rows with a statement and no answers


def _clean(text: str) -> str:
    return " ".join(str(text).replace("\x00", " ").split())


def _heading_level(style: str) -> int | None:
    name = style.strip().casefold()
    if name in {"title", "nosaukums", "название"}:
        return 0
    match = re.match(r"(?:heading|virsraksts|заголовок)\s*(\d)$", name)
    return int(match.group(1)) if match else None


def read_docx_blocks(source) -> tuple[DocxBlock, ...]:
    """Paragraphs and tables of a DOCX file (path, bytes or
    :class:`word_text.WordText`) in document order, with the numbers and boxes
    that Word prints."""
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    from word_text import WordText

    word = source if isinstance(source, WordText) else WordText(Document(
        BytesIO(source) if isinstance(source, (bytes, bytearray)) else str(Path(source))))
    blocks = []
    for index, part in enumerate(word.blocks()):
        if isinstance(part, Paragraph):
            try:
                style = part.style.name if part.style is not None else ""
            except (AttributeError, KeyError, ValueError):
                style = ""
            blocks.append(DocxBlock(index, "paragraph", word.paragraph(part), style or "",
                                    _heading_level(style or "")))
        elif isinstance(part, Table):
            cells = [row.cells for row in part.rows]
            blocks.append(DocxBlock(index, "table",
                                    rows=tuple(tuple(word.cell(cell) for cell in row) for row in cells),
                                    bold=tuple(_bold(row) for row in cells), heads=_heads(part)))
    return tuple(blocks)


def _heads(table) -> int:
    """The first rows of a Word table that are marked to be printed again on
    every page."""
    from docx.oxml.ns import qn

    count = 0
    for row in table._tbl.tr_lst:
        marks = row.xpath("./w:trPr/w:tblHeader")
        if not marks or marks[0].get(qn("w:val")) in ("0", "false", "off"):
            break
        count += 1
    return count


def _bold(cells) -> bool:
    """The first cell of a row that has a text prints it in bold."""
    cell = next((c for c in cells if c.text.strip()), None)
    if cell is None:
        return False
    runs = [(run, paragraph) for paragraph in cell.paragraphs for run in paragraph.runs
            if run.text.strip()]
    return bool(runs) and all(
        run.bold if run.bold is not None else run.style.font.bold if run.style is not None
        and run.style.font.bold is not None else paragraph.style is not None
        and bool(paragraph.style.font.bold) for run, paragraph in runs)


def _answer_cell(text: str) -> bool:
    """A short printed answer code or label (one line), not a marker."""
    clean = _clean(text)
    return (bool(clean) and "\n" not in text.strip() and len(clean) <= 30
            and len(clean.split()) <= 4 and not set(clean) <= _MARKER_CHARS)


def _column_title(text: str) -> bool:
    words = [w.strip(":.").casefold() for w in _clean(text).split()]
    return not words or (len(words) <= 4 and any(w in _COLUMN_TITLE_WORDS for w in words))


def _compared(cells) -> tuple[str, ...]:
    """Answer cells as they are compared: any empty box is the same."""
    return tuple(_MARK if text and set(text) <= _MARKER_CHARS else text for text in map(_clean, cells))


def _coded_label(text: str) -> tuple[str | None, str]:
    """The code and the label of a cell that prints both on lines of their
    own ("1" over "NEVER"), or ``(None, text)``."""
    lines = [line for line in map(_clean, str(text).splitlines()) if line]
    for code, label in ((lines[:1], lines[1:]), (lines[-1:], lines[:-1])):
        found = _CODE_CELL.fullmatch(code[0]) if code else None
        if found and label and not any(map(_CODE_CELL.fullmatch, label)):
            return found[1], " ".join(label)
    return None, _clean(text)


def _statement(text: str) -> bool:
    return len(re.findall(r"[^\W\d_]", text)) >= 3


def one_cell(row) -> str:
    """The text of a row that is one cell across the table, or "". Word
    repeats the text of such a cell for each of the columns."""
    filled = [text for text in map(_clean, row) if text]
    return filled[0] if (len(filled) >= 3 and len(set(filled)) == 1
                         and _statement(filled[0])) else ""


def _names_the_rows_below(row, statement: int, header, dominant) -> bool:
    """A row of a form that is a heading and not an item: one cell across the
    table, or the answer options of the header printed again."""
    answers = tuple(_clean(c) for c in row[statement + 1:])
    return bool(one_cell(row)) or (
        bool(header) and answers == tuple(header[statement + 1:]) and any(answers)
        and answers != dominant)


def find_forms(blocks) -> tuple[TableForm, ...]:
    """Questionnaire forms among the tables of ``blocks`` (document order)."""
    forms = []
    previous_table = -1
    table_number = 0
    blocks = list(blocks)
    for position, block in enumerate(blocks):
        if block.kind != "table":
            continue
        table_number += 1
        before = [b for b in blocks[previous_table + 1:position] if b.kind == "paragraph"]
        previous_table = position
        form = _table_form(block, table_number, before)
        if form is not None:
            forms.append(form)
    return tuple(forms)


def rows_in_no_form(blocks, forms) -> list[tuple[int, int, str]]:
    """``(block, row, statement)`` of what looks like an item in the tables of
    ``blocks`` and is in none of their forms: a statement without answers, and
    the rows of a table whose answer cells differ too much to call it a form."""
    by_block = {form.block_index: form for form in forms}
    found = []
    for block in blocks:
        if block.kind != "table":
            continue
        form = by_block.get(block.index)
        if form is not None:
            statement = 1 if form.numbered and _number_column(block.rows) else 0
            found += [(block.index, k, _clean(block.rows[k - 1][statement])) for k in form.left_out]
            continue
        width = max((len(row) for row in block.rows), default=0)
        letters = [sum(len(re.findall(r"[^\W\d_]", row[k])) for row in block.rows
                       if len(row) == width and not one_cell(row)) for k in range(width)]
        text = max(range(width), key=letters.__getitem__, default=0)
        if width - text - 1 < 2:
            continue
        rows = []
        for k, row in enumerate(block.rows, 1):
            answers = [_clean(cell) for cell in row[text + 1:]]
            said = _clean(row[text])
            if len(row) == width and len(answers) > 2 and _statement(answers[-1]):
                said, answers = f"{said} … {answers[-1]}", answers[:-1]     # "calm 1 2 3 tense"
            if len(row) == width and not one_cell(row) and _statement(row[text]) \
                    and all(len(cell) <= 5 for cell in answers) \
                    and sum(map(bool, answers)) >= 0.5 * len(answers):
                rows.append((block.index, k, said))
        found += rows if len(rows) >= MIN_FORM_ROWS else []
    return found


def _number_column(rows) -> bool:
    numbered = [r for r in rows if len(r) >= 3 and _NUMBER_CELL.match(r[0] or "")
                and _statement(r[1])]
    # A row that names the rows under it has no number, nor any answers.
    answered = [r for r in rows if len(r) >= 3 and any(_clean(c) for c in r[2:]) and not one_cell(r)]
    if len(numbered) >= max(MIN_FORM_ROWS, min(0.8 * len(rows) - 1, 0.8 * len(answered) - 1
                                               if len(answered) >= MIN_FORM_ROWS else len(rows))):
        return True
    # Where the answer cells are empty the headings cannot be told by theirs:
    # numbers that count up without a gap say it (docs D53).
    values = [int(_NUMBER_CELL.match(r[0])[1]) for r in numbered]
    others = [r for r in answered if not _NUMBER_CELL.match(r[0] or "")]
    return len(values) >= max(MIN_FORM_ROWS, 0.8 * (len(values) + len(others)) - 1) \
        and values == list(range(values[0], values[0] + len(values)))


def _levels(rows) -> tuple[int, dict[int, tuple[int, str]]]:
    """``(1, {row: (3, "2.1")})`` for a table that numbers its items 1.1, 1.2,
    2.1 in a column of their own, with 0 for numbers before the statements;
    the first number is that of the order."""
    column = {k: named for k, r in enumerate(rows) if len(r) >= 4 and _statement(r[1])
              and (named := level_cell(r[0]))}
    inline = {k: said[0] for k, r in enumerate(rows) if (said := level_text(r[0]))}
    for place, found in ((1, column), (0, inline)):
        if len(found) >= MIN_FORM_ROWS and counts_up(found.values()):
            return place, dict(zip(found, zip(in_order(found.values()), found.values())))
    return 0, {}


def _answers_are(cells, dominant: tuple[str, ...], numbered: bool) -> str:
    """What most rows have in their answer cells: "printed" codes or labels,
    "coded" labels, "boxes", nothing ("empty"), or "" where another reader
    is responsible or no answers can be told."""
    if not any(dominant):
        return "empty"
    if all(cell == _MARK for cell in dominant):
        return "boxes"
    if all(map(_answer_cell, cells)):
        # A table with item numbers and True / False cells: binary_responses.
        return "" if numbered and match_header(" ".join(dominant)) is not None else "printed"
    codes = [_coded_label(cell)[0] for cell in cells]
    return "coded" if not numbered and all(codes) and len(set(codes)) == len(codes) else ""


SEVERAL_ANSWERS = ("The answer columns of this table repeat: it asks more than one question about "
                   "every statement. No scale was proposed. Compare the form with the source page.")


def _sets_of_answers(answers, labels) -> int:
    """How often the same answers follow each other in a row: "1 2 3 1 2 3"
    asks two questions ("How important is it? How satisfied are you?")."""
    for said in (tuple(answers), tuple(_coded_label(x)[1] for x in labels)):
        size = len(said)
        for count in (2, 3, 4):
            part = size // count
            if part >= 2 and part * count == size and len(set(said[:part])) == part \
                    and all(said[:part]) and said[:part] * count == said:
                return count
    return 1


def _numbers_around(rows, k: int, statement: int, number_column: bool) -> int:
    """How far the number printed after row ``k`` is from the one before it:
    1 where the items go on around the row, 2 where its own is left out."""
    def number(row) -> int | None:
        found = _NUMBER_CELL.match(row[0] or "") if number_column else \
            _INLINE_NUMBER.match(_clean(row[statement]))
        return int(found.group(1)) if found else None

    before = next((n for n in map(number, reversed(rows[:k])) if n is not None), None)
    after = next((n for n in map(number, rows[k + 1:]) if n is not None), None)
    return after - before if before is not None and after is not None else 0


def _marked_as_head(block: DocxBlock, k: int, statements) -> bool:
    """Row ``k`` names the columns though it prints the same codes as the
    items ("How often does this happen to you? | 1 | 2 | 3"): it is printed
    again on every page, or it alone is bold."""
    if block.heads > k:
        return True
    others = [n for n, _ in statements if n > k and any(map(_clean, block.rows[n][1:]))]
    return len(block.bold) == len(block.rows) and block.bold[k] and len(others) >= MIN_FORM_ROWS \
        and not any(block.bold[n] for n in others)


def _nearly_an_item(block: DocxBlock, k: int, row, statement: int, dominant) -> bool:
    """A row above the first item with the usual answers that is one as well:
    it has a statement, some of the usual cells, and no labels in the others."""
    text, cells = _clean(row[statement]), [_clean(x) for x in row[statement + 1:]]
    same = sum(bool(a) and a == b for a, b in zip(_compared(cells), dominant))
    return (same >= 1 and _statement(text) and len(text.split()) >= 2 and not text.endswith(("?", ":"))
            and not _column_title(text) and block.heads <= k
            and not (len(block.bold) == len(block.rows) and block.bold[k])
            and all(len(cell) <= 3 for cell, own in zip(cells, dominant) if cell != own))


def _table_form(block: DocxBlock, table_number: int, before) -> TableForm | None:
    raw_rows = [tuple(block.rows[r]) for r in range(len(block.rows))]
    if len(raw_rows) < MIN_FORM_ROWS or max((len(r) for r in raw_rows), default=0) < 3:
        return None
    width = max(len(r) for r in raw_rows)
    raw_rows = [r + ("",) * (width - len(r)) for r in raw_rows]
    number_column = _number_column(raw_rows)
    levels_in, levels = _levels(raw_rows)
    if levels and not levels_in:                # "2.1. I sleep well" in one cell
        raw_rows = [(level_text(r[0])[1], *r[1:]) if k in levels else r for k, r in enumerate(raw_rows)]
    stmt = 1 if number_column or levels_in else 0
    answer_count = width - stmt - 1
    if not 2 <= answer_count <= MAX_ANSWER_COLUMNS:
        return None
    statements = [(k, r) for k, r in enumerate(raw_rows) if _statement(r[stmt])]
    signatures = Counter(_compared(r[stmt + 1:]) for _, r in statements)
    if not signatures:
        return None
    dominant, count = signatures.most_common(1)[0]
    # A heading or a note across the table, a row of sums and the title of the
    # column say nothing against it: in a small table they were too many.
    others = [r for _, r in statements if not one_cell(r) and not _column_title(r[stmt])
              and not is_sum(_clean(r[stmt]))]
    if count < max(MIN_FORM_ROWS, SIGNATURE_SHARE * len(others)):
        return None
    first_body = next(k for k, r in statements if _compared(r[stmt + 1:]) == dominant)
    usual = raw_rows[first_body][stmt + 1:]
    # The first statement can have a cell that is empty or was read wrongly
    # ("al | 2 | sj | 4"); it is no head for that.
    while first_body and _nearly_an_item(block, first_body - 1, raw_rows[first_body - 1], stmt, dominant):
        first_body -= 1
    inline = [_INLINE_NUMBER.match(_clean(r[stmt])) for _, r in statements]
    numbered = number_column or sum(1 for m in inline if m) >= 0.8 * len(statements)
    kind = _answers_are(usual, dominant, numbered)
    if not kind:
        return None
    # A row above the first item that has nothing over the answers names the
    # items under it, unless it is the title of the column.
    named = [k for k in range(first_body) if one_cell(raw_rows[k]) or _clean(raw_rows[k][stmt])
             and not any(map(_clean, raw_rows[k][stmt + 1:])) and not _column_title(raw_rows[k][stmt])
             and _short_name(_clean(raw_rows[k][stmt]))]
    header_rows = [k for k in range(first_body) if k not in named]
    if numbered and not number_column and not _INLINE_NUMBER.match(_clean(raw_rows[first_body][stmt])):
        header_rows.append(first_body)   # an unnumbered first row above numbered items
    elif not numbered and first_body + 1 < len(raw_rows) and (
            _column_title(raw_rows[first_body][stmt])
            or kind == "printed" and _marked_as_head(block, first_body, statements)):
        header_rows.append(first_body)   # "Statement | 1 | 2 | 3 | 4"
    header = next((tuple(_clean(c) for c in raw_rows[k]) for k in reversed(header_rows)
                   if not one_cell(raw_rows[k])), ())
    title, instruction = _title_and_instruction(before)
    sets = _sets_of_answers(dominant, header[stmt + 1:])
    scale = None if sets > 1 else _documented_scale(
        raw_rows, header_rows, stmt, usual, kind, instruction)
    if scale is None and kind == "empty" and sets < 2:
        return None   # nothing says that these cells are answers
    rows, issues, headings, left_out, order = [], [], [], [], 0
    if sets > 1:
        issues.append(SEVERAL_ANSWERS)
    last = max(k for k, _ in statements)
    for k, raw in enumerate(raw_rows):
        cell = _clean(raw[stmt])
        if k in named:
            headings.append(k + 1)
            issues.append(f"Table row {k + 1} names the rows under it (“{(one_cell(raw) or cell)[:80]}”); "
                          "it was not counted as an item.")
        if k in header_rows or k < first_body:
            continue
        answers = tuple(_clean(c) for c in raw[stmt + 1:])
        if not _statement(cell):
            continue
        number, printed, statement = levels.get(k, (order + 1, ""))[0], k in levels, cell
        if number_column and _NUMBER_CELL.match(raw[0] or ""):
            number, printed = int(_NUMBER_CELL.match(raw[0]).group(1)), True
        elif numbered:
            match = _INLINE_NUMBER.match(cell)
            if match:
                number, printed, statement = int(match.group(1)), True, _clean(match.group(2))
        if not printed and is_sum(cell) and (k == last or _compared(answers) != dominant):
            issues.append(f"Table row {k + 1} is a row of sums (“{cell[:80]}”); it was not counted "
                          "as an item.")
            continue
        # Empty cells, or lines to write on ("Total score | ____").
        empty = not any(re.search(r"[^\W_]|[^\w\s.…-]", a) for a in answers)
        if numbered and not printed and empty and k != last and any(dominant) \
                and _numbers_around(raw_rows, k, stmt, number_column) == 2:
            issues.append(f"Table row {k + 1} prints no answer cells; it was not counted as an item.")
            left_out.append(k + 1)
            continue                    # the item between 4 and 6, not a heading
        if _names_the_rows_below(raw, stmt, header, dominant) or not printed and k != last and (
                empty and any(dominant) and _short_name(cell)
                or not any(dominant) and (_set_apart(block, k, statements, cell) or numbered and _short_name(
                    cell) and _numbers_around(raw_rows, k, stmt, number_column) == 1)):
            headings.append(k + 1)
            issues.append(f"Table row {k + 1} names the rows under it (“{cell[:80]}”); it was not "
                          "counted as an item.")
            continue
        if not printed and empty and any(dominant):
            issues.append(f"Table row {k + 1} prints no answer cells; it was not counted as an item.")
            left_out.append(k + 1)
            continue
        order = max(order + 1, number)
        if _compared(answers) != dominant:
            issues.append(f"Table row {k + 1} prints different answer cells ("
                          + " | ".join(a or "—" for a in answers) + ").")
        rows.append(FormRow(number, printed, statement, cell, k + 1, answers,
                            source_number=levels.get(k, (0, ""))[1]))
    if len(rows) < MIN_FORM_ROWS:
        return None
    if not any(dominant) and not numbered:
        rows = _with_doubts(rows)
    return TableForm(
        f"docx-table-{table_number}", block.index, table_number, title, instruction,
        header, tuple(rows), answer_count, scale, numbered, tuple(issues),
        tuple(k + 1 for k in header_rows), tuple(headings), tuple(left_out),
    )


def _short_name(text: str) -> bool:
    """It can name the rows under it: a few words, and no sentence."""
    return len(text) <= 80 and not text.endswith((".", "?", "!", ";"))


def _set_apart(block: DocxBlock, k: int, statements, text: str) -> bool:
    """In a table whose answer cells are empty a heading in the table is told
    by its look: it is bold, or ends with a colon, and the other rows do not."""
    bold = [block.bold[n] if n < len(block.bold) else False for n, _ in statements]
    colons = sum(_clean(row[0]).endswith(":") or _clean(row[-1]).endswith(":") for _, row in statements)
    return _short_name(text) and (
        k < len(block.bold) and block.bold[k] and sum(bold) <= 0.4 * len(bold)
        or text.endswith(":") and colons <= 0.4 * len(statements))


def _with_doubts(rows: list[FormRow]) -> list[FormRow]:
    """Rows without answer cells that are much shorter than the others: they
    are items, and may be headings."""
    words = [len(row.statement.split()) for row in rows]
    usual = median(words)
    doubtful = [k for k, n in enumerate(words) if n <= 4 and n <= 0.5 * usual and k + 1 < len(rows)
                and _short_name(rows[k].statement)]
    if len(doubtful) > 0.3 * len(rows):
        return rows
    return [replace(row, may_be_heading=True) if k in doubtful else row
            for k, row in enumerate(rows)]


def _title_and_instruction(before) -> tuple[str, str]:
    """The nearest heading before the table and the instruction after it."""
    paragraphs = [b for b in before if _clean(b.text)]
    heading_at = next((k for k in range(len(paragraphs) - 1, -1, -1)
                       if paragraphs[k].heading_level is not None
                       or is_part_heading(paragraphs[k].text)), None)
    if heading_at is None:
        heading_at = next((k for k in range(len(paragraphs) - 1, -1, -1)
                           if is_title_line(paragraphs[k].text)), None)
    if heading_at is None:
        # "Vispārīga informācija" without the style of a heading, near the table.
        heading_at = next((k for k in range(len(paragraphs) - 1, max(-1, len(paragraphs) - 4), -1)
                           if is_plain_heading(paragraphs[k].text,
                                               paragraphs[k - 1].text if k else "")), None)
    title = _clean(paragraphs[heading_at].text)[:120] if heading_at is not None else ""
    after = paragraphs[heading_at + 1:] if heading_at is not None else paragraphs[-2:]
    instruction = next((_clean(b.text) for b in reversed(after) if code_label_pairs(b.text)), "")
    if not instruction and heading_at and not after and code_label_pairs(paragraphs[heading_at - 1].text):
        # "1 = never …" and then "At home": the heading names the first rows,
        # and the form has the one above the instruction.
        title, _ = _title_and_instruction(paragraphs[:heading_at - 1])
        return title, _clean(paragraphs[heading_at - 1].text)
    return title, instruction


def _documented_scale(rows, header_rows, stmt, sample, kind, instruction) -> DocumentedScale | None:
    """The answers that the table itself names: over its columns, in the
    instruction before it, or in the cells of every row."""
    size = len(sample)
    dominant = _compared(sample)
    body_codes = dominant if all(re.fullmatch(r"-?\d{1,2}", c) for c in dominant) else None
    labels, header_codes = None, None
    for k in header_rows:
        cells = [_coded_label(c) for c in rows[k][stmt + 1:]]
        words = tuple(label for _, label in cells)
        if all(re.fullmatch(r"-?\d{1,2}", c) for c in words):
            header_codes = words
        elif all(re.search(r"[^\W\d_]", c) for c in words) and len(set(words)) == size:
            labels = words
            if all(code for code, _ in cells):
                header_codes = tuple(code for code, _ in cells)
    legend = code_label_pairs(instruction) if instruction else ()
    issues = []
    if legend and len(legend) != size:
        issues.append(f"The instruction lists {len(legend)} answer options but the table "
                      f"has {size} answer columns; check the source.")
        legend = ()
    if labels is not None:
        codes = body_codes or header_codes
        if legend:
            same = [_fold(l) for _, l in legend] == [_fold(l) for l in labels]
            if not same:
                issues.append("The instruction (" + "; ".join(f"{c} = {l}" for c, l in legend)
                              + ") names other answer options than the table header ("
                              + " / ".join(labels) + "); check which the form uses.")
            elif codes is None:
                codes = tuple(c for c, _ in legend)
        codes = tuple(codes) if codes else (None,) * size
        source = " · ".join(f"{c} {l}" if c else l for c, l in zip(codes, labels))
        return DocumentedScale(labels, codes, labels, "header", 1, source[:160], tuple(issues))
    if legend:
        codes = tuple(c for c, _ in legend)
        printed_codes = body_codes or header_codes
        if printed_codes and tuple(printed_codes) != codes:
            issues.append("The table cells print the codes " + " / ".join(printed_codes)
                          + " but the instruction numbers the options "
                          + " / ".join(codes) + "; check the source.")
        labels = tuple(label for _, label in legend)
        return DocumentedScale(labels, codes, labels, "instruction", 1, instruction[:160],
                               tuple(issues))
    if kind == "coded":
        cells = [_coded_label(c) for c in sample]
        labels = tuple(label for _, label in cells)
        return DocumentedScale(labels, tuple(code for code, _ in cells), labels, "row", 1,
                               " · ".join(f"{c} {l}" for c, l in cells)[:160], tuple(issues))
    if kind == "printed" and body_codes is None \
            and all(re.search(r"[^\W\d_]{2}", c) for c in dominant) \
            and len({_fold(c) for c in dominant}) == size:
        # The answer labels are printed in every row's own cells.
        return DocumentedScale(tuple(dominant), (None,) * size, tuple(dominant), "row", 1,
                               " · ".join(dominant)[:160], tuple(issues))
    return None


def _fold(label: str) -> str:
    return re.sub(r"\s+", "", label).casefold()


__all__ = ["DocxBlock", "FormRow", "TableForm", "find_forms", "one_cell", "read_docx_blocks"]
