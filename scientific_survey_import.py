"""Conservative scientific Word/PDF questionnaire import with version isolation.

This module does NOT validate a published instrument, score respondents,
contact external services, run OCR, or distribute copyrighted test content.
The reader produces candidate instruments with source context and a *proposed*
scoring key that requires explicit researcher approval before draft use.
"""

from __future__ import annotations

from collections import Counter
import copy
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
import re
import shutil
import subprocess

from binary_responses import (
    BinaryScale, expand_with_legend, legend_labels, match_header,
    match_instruction, split_row, strip_noisy_row_pair,
)
from form_parts import (
    AsideLine, PartHeading, PartStart, Reading, SureItem, TableLine, arrange, is_part_heading,
    marked_answers,
)
from form_titles import document_title, heading_above, is_column_head, title_of_the_whole
from item_levels import LevelLine, counted_in, missing_name, numbered_in_levels, with_levels
from item_numbers import (
    MAX_UNREAD, RenumberedLine, item_positions, numbers_with_text, restore_numbers, running_on,
    starts_anew, unread_items,
)
from letter_spacing import SpacingRepair, pdf_page_lines, repair_pdf_text, repair_summary
from plain_questions import (
    MIN_ALONE, PlainQuestion, asks_by_itself, begins_a_question, by_place, option_line,
    printed_choices, questions_of, tells_how,
)
from repeated_choices import (
    BlockItemLine, ChoiceBlock, printed_label, segment_repeated_choices,
)
from response_scales import (
    codes_line, match_legend_header, match_scale_header,
    normalize_tokens, parse_code_legend, parse_legend, split_row_tokens,
    strip_trailing_scale_tokens, whole_legends,
)
from same_look import Printed, from_print
from scoring_evidence import (
    ReviewEvidence, about_reverse, is_sum, parse_scoring_evidence, referenced_missing,
    reverse_items_said, sequence_gaps,
)
from survey_storage import validate_questions

MAX_BYTES = 20_000_000
MAX_PAGES = 80
MAX_QUESTIONS = 200
MAX_NON_ITEMS = 500

LEGACY_DOC_ADVICE = ("Open the file in Word or LibreOffice and save it as .docx or PDF, "
                     "then import that file.")
LEGACY_DOC_UNREADABLE = "Legacy Word .doc files cannot be read on this computer. " + LEGACY_DOC_ADVICE
LEGACY_DOC_FAILED = ("This legacy Word .doc file could not be converted on this computer. "
                     + LEGACY_DOC_ADVICE)


class LegacyDocUnavailable(ValueError):
    """A legacy Word .doc cannot be converted to text here (no converter,
    typical for a packaged Windows build, or the converter failed)."""


class NoQuestionsFound(ValueError):
    """No numbered questionnaire items; carries what the document showed."""

    def __init__(self, message: str, *, non_items=(), expected_count: int | None = None,
                 image_pages=(), ocr_language: str = ""):
        super().__init__(message)
        self.non_items = tuple(non_items)
        self.expected_count = expected_count
        self.image_pages = tuple(image_pages)
        self.ocr_language = ocr_language

NUMBERED = re.compile(
    r"^\s*(?:[_\s]*)(\*?)\s*(\d{1,3}|[lI])\s*([.):]|(?=\s{2,}))\s*(.+)$"
)
CHOICE = re.compile(
    r"^\s*(?:[A-Ha-h][.)]|[□☐◯○●•]|[-–]|\[\s*\])\s*(.{1,120})$"
)
NUMBER_LABEL = re.compile(
    r"(?<!\w)(-?\d{1,2})\s*[-–]\s*([A-Za-z][A-Za-z ]{1,35}?)"
    r"(?=\s+-?\d{1,2}\s*[-–]|\s*$)"
)
MAX_CHOICES = 12                # so many answers can a question have here
MULTIPLE = re.compile(
    r"(?:choose|select|tick)\s+all|multiple answers|"
    r"выберите все|несколько вариантов|atzīmējiet visus", re.I
)
SECTION = re.compile(r"^Section\s+([A-Z])\s*[:.-]\s*(.+)", re.I)
# The section of questions whose document names none.
DEFAULT_SECTION = "Imported questions"
STOP = re.compile(
    r"^(?:scoring|figuring your .* score|references|"
    r"abstracts of selected related articles|"
    r"representative studies using scale|"
    r"tips to help improve|your score)\s*:?\s*$", re.I
)
SCALE_START = re.compile(r"^(?:scale|the perceived stress questionnaire)\s*:\s*$", re.I)
VALID_HEADINGS = (
    (re.compile(r"^UCLA LONELINESS SCALE VERSION 3$", re.I),
     "UCLA Loneliness Scale — Version 3"),
    (re.compile(r"^REVISED UCLA LONELINESS SCALE$", re.I),
     "Revised UCLA Loneliness Scale"),
    (re.compile(r"^UCLA LONELINESS SCALE$", re.I),
     "UCLA Loneliness Scale — original"),
    (re.compile(r"^DIFFERENTIAL LONELINESS SCALE(?:\s*\(DLS\))?$", re.I),
     "Differential Loneliness Scale"),
    (re.compile(r"^INVENTORY OF INTERPERSONAL PROBLEMS(?:\s*\(IIP\))?$", re.I),
     "Inventory of Interpersonal Problems"),
    (re.compile(r"^INVENTORY OF INTERPERSONAL PROBLEMS CIRCUMPLEX SCALES(?:\s*\(IIP-C\))?$", re.I),
     "Inventory of Interpersonal Problems — Circumplex"),
    (re.compile(r"^UCLA Loneliness Scale\s*[–—-]\s*Questionnaire.*$", re.I),
     "UCLA Loneliness Scale — short questionnaire (version unverified)"),
    (re.compile(r"^Perceived Stress Questionnaire\s*\(PSQ\)$", re.I),
     "Perceived Stress Questionnaire"),
    (re.compile(r"^Perceived Stress Scale$", re.I),
     "Perceived Stress Scale — version unverified"),
    (re.compile(r"^Stress Questionnaire$", re.I),
     "Stress Questionnaire — version unverified"),
    (re.compile(r"^RESEARCH QUESTIONNAIRE$", re.I),
     "Research questionnaire — version unverified"),
)


@dataclass(frozen=True)
class Candidate:
    number: int
    question: dict
    page: int
    excerpt: str
    confidence: str  # "review", "low"
    notes: tuple[str, ...] = ()
    # Stable link to the instrument's shared response scale (ResponseScheme.id)
    # and to the reconstructed matrix row ("<matrix id>:<row id>"), if any.
    scheme_id: str | None = None
    matrix_row: str | None = None
    # The number that the source prints when it is not that of the sequence:
    # "2.1" (docs D53). ``number`` counts the items in their order then.
    source_number: str = ""
    # The number it was read with, once an item before it was put in or left
    # out: the notes of the importer name it.
    read_as: int = 0


@dataclass(frozen=True)
class ProposedScoring:
    code_labels: tuple[tuple[str, str], ...] = ()
    reverse_numbers: tuple[int, ...] = ()
    formula_hint: str = ""
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class ResponseFormat:
    """Source evidence for a shared binary answer format (no scoring)."""
    kind: str                       # "true_false" | "yes_no"
    labels: tuple[str, str]         # as printed, e.g. ("T", "F")
    printed: str                    # source text, e.g. "T / F"
    evidence: str                   # "row" | "header" | "instruction"
    page: int
    applied_to: tuple[int, ...] = ()    # item numbers converted on import
    candidates: tuple[int, ...] = ()    # text items a reviewer may convert


@dataclass(frozen=True)
class ResponseScheme:
    """A response scale shared by several items of ONE instrument version.

    Labels are as documented; ``codes`` only as printed (``None`` if not).
    Nothing is scored until the researcher confirms the structure, then
    (separately) the numeric codes and the reverse-keyed items.
    """
    id: str
    labels: tuple[str, ...]
    printed: tuple[str, ...]
    codes: tuple[str | None, ...]
    evidence: str                  # "header" | "row" | "matrix" | "codebook"
    page: int
    source_text: str
    items: tuple[int, ...]         # item numbers detected on this scale
    reverse_items: tuple[int, ...] = ()
    reverse_evidence: str = ""
    matrix_id: str | None = None
    issues: tuple[str, ...] = ()
    structure_confirmed: bool = False
    codes_confirmed: bool = False
    reverse_confirmed: bool = False

    @property
    def size(self) -> int:
        return len(self.labels)

    def label_problems(self) -> tuple[str, ...]:
        problems = []
        if not 2 <= len(self.labels) <= 11:
            problems.append("A shared scale needs 2–11 categories.")
        if any(not label.strip() for label in self.labels):
            problems.append("Every category needs a label.")
        if any(re.fullmatch(r"-?\d+", label.strip()) for label in self.labels if label.strip()):
            problems.append("Category labels are only numbers; enter the documented wording.")
        if self.printed and self.labels == self.printed and any(
            re.fullmatch(r"[A-ZА-Я]{1,3}", p) for p in self.printed
        ):
            problems.append("Abbreviations are not defined in this document; enter the labels.")
        if len({label.strip().casefold() for label in self.labels}) != len(self.labels):
            problems.append("Category labels must be distinct.")
        return tuple(problems)

    @property
    def has_codes(self) -> bool:
        return bool(self.codes) and all(code not in (None, "") for code in self.codes)


@dataclass(frozen=True)
class DocumentedScale:
    """Answer options a questionnaire table documents for ALL its rows.

    Evidence for a shared :class:`ResponseScheme` only: labels as printed
    (header row, instruction sentence or legend), codes only where printed.
    The researcher confirms the scheme; nothing here is confirmed or scored.
    """
    labels: tuple[str, ...]
    codes: tuple[str | None, ...]
    printed: tuple[str, ...]
    evidence: str                  # "header" | "instruction" | "row" | "legend"
    page: int
    source_text: str
    issues: tuple[str, ...] = ()


class StructuredItemLine(str):
    """One item row rebuilt from document STRUCTURE, not from text order.

    A Word table row (numbered by row order when the source prints no
    number) or an OCR'd table row rebuilt from word boxes arrives with its
    number, prompt and evidence already known. :func:`parse_scientific_lines`
    takes them as they are; rows of one ``group`` (one table, possibly
    continued on later pages) form one instrument candidate titled ``title``.
    """
    number: int
    prompt: str
    excerpt: str
    group: str
    title: str
    number_source: str              # "printed" | "row_order" | "normalised" | "inferred" | "levels"
    flags: tuple[str, ...]
    notes: tuple[str, ...]
    scale: DocumentedScale | None
    row_tokens: tuple[str, ...]
    group_notes: tuple[str, ...]
    source_number: str              # "2.1" when the source numbers in two levels

    def __new__(cls, text: str, *, number: int, prompt: str, excerpt: str, group: str,
                title: str = "", number_source: str = "printed", flags=(), notes=(),
                scale: DocumentedScale | None = None, row_tokens=(), group_notes=(),
                source_number: str = ""):
        line = super().__new__(cls, text)
        line.number, line.prompt, line.excerpt = int(number), str(prompt), str(excerpt)
        line.group, line.title, line.number_source = str(group), str(title), number_source
        line.flags, line.notes = tuple(flags), tuple(notes)
        line.scale, line.row_tokens = scale, tuple(row_tokens)
        line.group_notes, line.source_number = tuple(group_notes), str(source_number)
        return line


@dataclass(frozen=True)
class InstrumentCandidate:
    title: str
    questions: tuple[Candidate, ...]
    scoring: ProposedScoring
    warnings: tuple[str, ...]
    first_page: int
    response_formats: tuple[ResponseFormat, ...] = ()
    schemes: tuple[ResponseScheme, ...] = ()
    # Abbreviation legend printed for THIS instrument (e.g. O = Often).
    scale_legend: tuple[tuple[str, str], ...] = ()
    # Review-only evidence for Stage 33: documented scoring groups/statements
    # (never applied), missing item numbers and per-item flags.
    evidence: ReviewEvidence = ReviewEvidence()


@dataclass(frozen=True)
class ScientificDocumentReview:
    source_name: str
    instruments: tuple[InstrumentCandidate, ...]
    warnings: tuple[str, ...]
    page_count: int
    image_only_pages: tuple[int, ...] = ()
    # Optional Stage 32 evidence (ocr_layout.SpatialEvidence) and matrix
    # proposals (matrix_reconstruction.MatrixProposal). Both are review
    # aids only; they never approve scoring, rights or wording.
    spatial: object | None = None
    matrices: tuple = ()
    # Import integrity: numbered lines kept out because they look like
    # bibliography entries ((page, text)), the item count the document's
    # own text states, and the OCR language its letters suggest.
    non_items: tuple[tuple[int, str], ...] = ()
    expected_count: int | None = None
    ocr_language: str = ""
    # Numbered lines that are in no form ((page, text)): the steps of an
    # instruction, and what the reader found no place for.
    asides: tuple[tuple[int, str], ...] = ()
    # For each of them the form that it stands in, or else after (docs D52).
    asides_after: tuple[int, ...] = ()
    # Whitespace repairs of a letter-spaced PDF text layer (original text kept).
    spacing_repairs: tuple[SpacingRepair, ...] = ()
    # repeated_choices.ChoiceLayout when answer choices follow every item:
    # the common block and every item's own printed block (review evidence).
    choice_layout: object | None = None
    # The title at the beginning of the document, or "".
    title: str = ""
    # Where the rows of tables without item numbers stand (RowPlace, D53).
    row_places: tuple = ()
    # Lines without a number that wait for an answer and are in no form
    # (plain_questions.PlainQuestion, D53).
    plain: tuple = ()


def _title(line: str) -> str | None:
    for expression, label in VALID_HEADINGS:
        if expression.fullmatch(line.strip()):
            return label
    return None


def _clean(line: str) -> str:
    return " ".join(str(line).replace("\x00", " ").split()).strip()


def _numbered(line: str, expected: int | None, *,
              sure: bool = False) -> tuple[int, str, bool] | None:
    """(number, item text, starred) of a numbered item line, or None.

    A numbered bibliography entry is never an item, wherever it appears.
    ``sure``: the line begins a list, so its text may be short.
    """
    found = _numbered_line(line, expected, sure)
    if found is not None and _reference_like(found[1]):
        return None
    return found


def _numbered_line(line: str, expected: int | None,
                   sure: bool = False) -> tuple[int, str, bool] | None:
    # Table cells from antiword: |14 | Question? | [ ] Yes |
    if line.lstrip().startswith("|"):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells and re.fullmatch(r"\d{1,3}\*?", cells[0]) and len(cells) >= 2:
            text = cells[1]
            if len(text) >= 5:
                num = int(cells[0].rstrip("*"))
                return num, text, cells[0].endswith("*")
    match = NUMBERED.match(line)
    if not match and expected is not None and expected >= 2:
        # OCR often reads "4." as "4," inside a running sequence.
        comma = re.match(r"^\s*(\d{1,3}),\s+(\S.{2,})$", line)
        if comma and int(comma.group(1)) == expected:
            return expected, comma.group(2)[:300], False
    if not match:
        # Historical UCLA scans contain 4 How often... and 17, How
        # often..., while DLS item labels sometimes use "1.*".
        alternate = re.match(
            r"^\s*(\d{1,3})(?:\.\*|,|\s)\s*"
            r"(How often\b.{5,})$",
            line, re.I,
        )
        if alternate and (
            expected is None or int(alternate.group(1)) == expected
        ):
            return int(alternate.group(1)), alternate.group(2)[:300], (
                ". *" in line or ".*" in line
            )
        return None
    raw = match.group(2)
    n = 1 if raw in ("l", "I") and expected == 1 else (
        int(raw) if raw.isdigit() else -1
    )
    if n < 1 or n > MAX_QUESTIONS:
        return None
    # Avoid references, page numbers, scale-option keys (1- Never). Inside a
    # running sequence (item 2 onwards) short items such as "Divorce" are kept.
    label = match.group(4).strip()
    in_sequence = expected is not None and (expected >= 2 or sure) and n == expected
    if not in_sequence and (len(label) < 5 or (
        len(label.split()) < 3 and not label.endswith("?")
    )):
        return None
    if in_sequence and (len(label) < 3 or not re.search(r"[^\W\d_]{3}", label)):
        return None
    if expected is not None and n != expected:
        return None
    label = re.sub(r"\s+(?:[0-4]\s+){3,}[0-4]\s*$", "", label)
    label = re.sub(r"\s+(?:[OSRN]\s+){2,}[OSRN]\s*$", "", label)
    label = re.sub(r"\s+[Tt]\s+[Ff](?:\s+\S+)?\s*$", "", label)
    return n, label[:300], bool(match.group(1))


def _heading_like(line: str) -> bool:
    """A title-like line (e.g. "REVISED SYNTHETIC CONNECTEDNESS INVENTORY")."""
    words = line.split()
    if not 2 <= len(words) <= 12 or len(line) > 90:
        return False
    if line.endswith((".", "?", ":", ",", ";")) or re.match(r"^\W*\d", line):
        return False
    letters = [w for w in words if re.search(r"[^\W\d_]", w)]
    if len(letters) < 2:
        return False
    capitals = sum(1 for w in letters if w[:1].isupper())
    return line.upper() == line or capitals >= max(2, round(0.6 * len(letters)))


def _scale_or_legend_line(line: str, legend: dict | None = None) -> bool:
    return bool(match_scale_header(line, legend)) or _explains_answers(str(line)) \
        if legend else _explains_answers(str(line))


@lru_cache(maxsize=4096)
def _explains_answers(line: str) -> bool:
    """The same line is asked about several times while a document is read."""
    return bool(match_scale_header(line) or parse_legend(line)
                or parse_code_legend(line) or match_header(line))


def _title_line(line: str) -> bool:
    return (_heading_like(line) and not _scale_or_legend_line(line) and "=" not in line
            and not is_column_head(line) and not _ROOM_TO_ANSWER.search(line))


def is_title_line(line: str) -> bool:
    """A heading-like line that can title an instrument (not a legend or form field)."""
    text = _clean(line)
    return _title_line(text) and not _form_field_line(text)


# Shapes of a bibliography entry; any one of them is enough because
# questionnaire items do not carry them: a year in parentheses (not one
# that ends a question: "… election (2022)?"), a DOI, "et al.", page
# numbers, journal volume (issue) pages, Vancouver "1993;37(1):19",
# "(Eds.)", ISBN, and GOST "//" or "С. 19–32".
_REFERENCE_SHAPES = re.compile(
    r"\(\s*\d{4}[a-z]?\s*\)(?!\s*\?)"
    r"|\bdoi\b|\b10\.\d{4,9}/\S"
    r"|\bet\s+al\b|\bи\s+др\."
    r"|\bpp?\.\s*\d|\blpp\.\s*\d"
    r"|\b\d{1,4}\s*\(\s*\d{1,4}(?:\s*[-–—/]\s*\d{1,4})?\s*\)\s*[,:.]?\s*\d{1,5}\s*[-–—]\s*\d{1,5}"
    r"|\b\d{4}\s*;\s*\d{1,4}\s*(?:\(\s*[\d-]{1,9}\s*\))?\s*:\s*\d{1,5}"
    r"|\((?:eds?|hrsg|red)\.?\)|\bISBN\b|\s//\s|\bС\.\s*\d{1,5}\s*[-–—]\s*\d{1,5}",
    re.I,
)
_SURNAME = r"[A-ZÀ-ÖØ-ÞĀ-ŽА-ЯЁ][^\W\d_]+(?:[-'’][^\W\d_]+)*"
_INITIALS = r"(?:[A-ZÀ-ÖØ-ÞĀ-ŽА-ЯЁ]\.\s*(?:-\s*[A-ZÀ-ÖØ-ÞĀ-ŽА-ЯЁ]\.\s*)?){1,3}"
_ENTRY_NUMBER = r"^\W*(?:\[\d{1,3}\]|\d{1,3}[.)])?\s*"
# Author lists at the start of an entry: APA "Surname, A. B., & …" or
# "Surname, A. (2000)", GOST "Surname A. B., Other C." and Vancouver
# "Surname AB, Other C." (initials end the author list with a period).
_AUTHOR_LIST = re.compile(
    rf"{_ENTRY_NUMBER}{_SURNAME},\s+{_INITIALS}(?:,|&|\band\b|\bun\b|\bи\b|\(|$)"
    rf"|{_ENTRY_NUMBER}{_SURNAME}\s+{_INITIALS},\s*{_SURNAME}\s+{_INITIALS}"
    rf"|{_ENTRY_NUMBER}{_SURNAME}\s+[A-Z]{{1,3}}(?:,\s*{_SURNAME}\s+[A-Z]{{1,3}})+\.(?:\s|$)"
)
# A numbered entry as printed in a list: "1.", "1)", "1:", "[1]" or "1   ".
_NUMBERED_ENTRY = re.compile(r"^\s*(?:\[\d{1,3}\]|\d{1,3}\s*[.):]|\d{1,3}(?=\s{2,}))\s*\S")
_FIRST_LETTER = re.compile(r"[^\W\d_]")
_WAITS_FOR_ANSWER = re.compile(r"[?:]\s*$|_{3,}|\.{5,}")
_TO_FILL_IN = re.compile(r"(?:_{3,}|\.{5,}|…)\s*$")   # "Your age: ______"
# No heading leaves room for an answer; a scan has "[]" or "1)" for a box.
_ROOM_TO_ANSWER = re.compile(r"_{2,}|…{2,}|[□☐◯○]|[:?].*(?:[\[\]]|\s\d\)\s)")
_TICK_CELLS = re.compile(r"(?:[□☐◯○●◻▢]\s*){2,}$")
_REFERENCES_HEADING = re.compile(
    r"(?:(?:list\s+of|cited|notes\s+and)\s+)?(?:references?|bibliography|literature|sources)"
    r"(?:\s+(?:cited|list|and\s+notes))?|works\s+cited"
    r"|(?:izmantot[āa]\s+|citēt[āa]\s+)?literat[ūu]r(?:a|as\s+saraksts)(?:\s+un\s+avoti)?"
    r"|(?:izmantotie\s+)?avoti"
    r"|(?:список\s+(?:использованной\s+|цитируемой\s+)?)?литератур[аы]"
    r"|использованная\s+литература|библиография|(?:список\s+)?источник(?:и|ов)",
    re.I,
)


def _reference_like(line: str) -> bool:
    """True for a bibliography-shaped line (citation, not a question)."""
    return bool(_REFERENCE_SHAPES.search(line) or _AUTHOR_LIST.search(line))


def _no_item(line: str) -> bool:
    """Its number is not one of an item: a citation, or the name of a part."""
    return isinstance(line, (AsideLine, PartHeading, PartStart)) or _reference_like(line) \
        or is_part_heading(line)


def _has_cells(line: str) -> bool:
    """Printed answer cells stand at the end of the line."""
    return bool(split_row(line)[1] or split_row_tokens(line)[1] or _TICK_CELLS.search(line))


# A numbered line with a text of its own: "7. I feel rested", "2.1. Your age".
_NUMBERED_TEXT = re.compile(
    r"^[\s_]*\*?\s*(?:\d{1,3}(?:\.\d{1,3})*\s*[.):]|\d{1,3}(?:\.\d{1,3})+)\s*(?P<text>\S.*)$")


def _row_without_number(line: str) -> bool:
    """A row of a table that prints no item numbers: the header above it is
    that of the table, and not of the questions after it."""
    return bool(_NUMBERED_TEXT.match(line) is None and starts_anew(line)
                and split_row_tokens(line)[1])


def _left_over(lines, instruments, cited) -> list[tuple[int, str, int]]:
    """Lines that look like items and are none: numbered lines for which the
    reader found no place, and rows of a table without item numbers. Each with
    its page and the form that it stands in, or else after."""
    items: dict[tuple[int, str], list[int]] = {}
    for k, instrument in enumerate(instruments):
        for row in instrument.questions:
            items.setdefault((row.page, row.excerpt), []).append(k)
    known = {*items, *cited}
    found, rows, form = [], [], 0
    above, answered = [], False         # the lines of a row, and whether an item has its cells
    for order, (page, raw) in enumerate(lines):
        line = _clean(getattr(raw, "printed", raw))
        following = instruments[form + 1:form + 2]
        if following and (isinstance(raw, PartStart) or line[:75] == following[0].title):
            form += 1
        places = items.get((page, line[:300]), items.get((page, line[:240]), ()))
        form = next((k for k in places if k >= form), form)
        if isinstance(raw, (PartHeading, PartStart, StructuredItemLine, BlockItemLine)) or \
                _scale_or_legend_line(line):
            above, answered = [], True
            continue
        match = _NUMBERED_TEXT.match(line)
        if match is not None:
            above, answered = [], _has_cells(line)
            words = re.findall(r"[^\W\d_]{2,}", match["text"])
            if not ((page, line[:300]) in known or (page, line[:240]) in known
                    or len(NUMBER_LABEL.findall(line)) >= 2 or _reference_like(line)) and (
                    len(words) >= 2 or words and _WAITS_FOR_ANSWER.search(line)):
                found.append((order, page, line[:240], form))
        elif _ONLY_CELLS.fullmatch(line) or split_row_tokens(line)[1]:
            row = " ".join([*above, line]) if not starts_anew(line) else line
            if (answered or starts_anew(line)) and len(re.findall(r"[^\W\d_]{2,}", row)) >= 2:
                rows.append((order, page, row[:240], form))
            above, answered = [], True
        elif starts_anew(line) or not above:
            above = [line] if _FIRST_LETTER.search(line) else []
        else:
            above.append(line)
    if len(rows) >= 3:
        found += rows
    return [(page, line, form) for _, page, line, form in sorted(found)][:MAX_NON_ITEMS]


def _plain_questions(lines, instruments, cited, scanned=()) -> tuple[PlainQuestion, ...]:
    """The questions without a number that are in no form, each with the form
    that it stands in, before or after, and its place among its items.
    ``scanned``: the pages that OCR has read."""
    scanned = {row.page for form in instruments for row in form.questions} & set(scanned)
    said = {_fold_text(row.question["prompt"]) for form in instruments for row in form.questions}
    items: dict[tuple[int, str], list[tuple[int, int]]] = {}
    for k, form in enumerate(instruments):
        for i, row in enumerate(form.questions):
            items.setdefault((row.page, row.excerpt[:240]), []).append((k, i))
    own, places, at = [], [], (0, 0)
    below = False                       # under an item, where its answers stand
    for page, raw in lines:
        line = _clean(getattr(raw, "printed", raw))
        following = instruments[at[0] + 1:at[0] + 2]
        if following and (isinstance(raw, PartStart) or line[:75] == following[0].title):
            at, below = (at[0] + 1, 0), False
        excerpt = _clean(getattr(raw, "excerpt", "") or line)
        place = next((x for x in items.get((page, excerpt[:240]), ()) if x >= at), None)
        if place is not None:
            at, below = (place[0], place[1] + 1), True
        folded = _fold_text(line)
        answer = option_line(line) is not None
        told = below and not answer and tells_how(line)     # "Please tick one box:"
        own.append(
            place is not None or isinstance(raw, (PartHeading, PartStart, StructuredItemLine, BlockItemLine))
            or (page, line[:300]) in cited or (page, line[:240]) in cited or _reference_like(line)
            or not answer and (_scale_or_legend_line(line) or folded in said or len(folded) >= 12
                               and any(folded in other for other in said)) or not folded
            or below and (answer or told or _OTHER_ANSWER.match(line) is not None))
        places.append(at)
        below = below and (place is not None or answer or told or not folded)
    return tuple(PlainQuestion(page, text[:300], prompt[:300], options, *places[k])
                 for k, page, text, prompt, options in questions_of(
                     lines, own.__getitem__, scanned.__contains__))[:MAX_QUESTIONS]


_OTHER_ANSWER = re.compile(r"\W*(?:other|another|cits|cita|cits variants|друг\w+|ино\w+|сво[йё]\w*)\b", re.I)


def _form_of_plain(plain, source_name: str, lines) -> InstrumentCandidate | None:
    """A form made of questions without numbers, for a document that has no
    other: every one has to be compared with the source."""
    if len(plain) < MIN_ALONE:
        return None
    rows = []
    for k, found in enumerate(plain, 1):
        question = {"key": f"import_q{k:03d}", "prompt": found.prompt, "kind": "short_text",
                    "required": False, "section": DEFAULT_SECTION, "page": 1}
        if found.options:
            question.update(kind="multiple_choice" if MULTIPLE.search(found.prompt) else "single_choice",
                            options=list(found.options))
        rows.append(Candidate(k, question, found.page, found.text, "low"))
    above = []
    for _, line in lines:
        if _clean(line)[:300] == plain[0].text:
            break
        above.append(_clean(line))
    return InstrumentCandidate(
        _stem_title(source_name, above), tuple(rows), ProposedScoring(), (by_place(len(rows)),),
        rows[0].page, evidence=ReviewEvidence(by_order=True))


@dataclass
class _Lines:
    """How the statements of a form are printed: those with answer cells
    stand in a column of a table, the others across the page."""
    column: bool = False
    longest: int = 0            # characters of a statement on one line
    count: int = 0
    wrapped: int = 0            # those that go on under it in small letters


_ONLY_CELLS = re.compile(r"(?:\d{1,2}|[○◯□☐●])(?:\s+(?:\d{1,2}|[○◯□☐●])){2,10}")


def _item_lines(lines) -> list[_Lines]:
    """For every line of the document the statements like the one it is in."""
    starts = [k for k, (_, raw) in enumerate(lines)
              if isinstance(raw, PartStart) or not isinstance(raw, (AsideLine, PartHeading))
              and _NUMBERED_TEXT.match(_clean(raw))]
    found = [_Lines()] * len(lines)
    across, column = _Lines(), _Lines(column=True)
    for start, end in zip(starts, [*starts[1:], len(lines)]):
        if isinstance(lines[start][1], PartStart):
            across, column = _Lines(), _Lines(column=True)
            continue
        texts = [_clean(raw) for _, raw in lines[start:min(end, start + 6)]]
        text = _TICK_CELLS.sub("", split_row_tokens(split_row(texts[0])[0])[0]).strip()
        form = column if text != texts[0] or any(map(_ONLY_CELLS.fullmatch, texts[1:])) else across
        form.longest, form.count = max(form.longest, len(text)), form.count + 1
        letter = _FIRST_LETTER.search(texts[1]) if len(texts) > 1 else None
        form.wrapped += letter is not None and letter.group().islower()
        found[start:end] = [form] * (end - start)
    return found


# Words that have a capital letter inside a sentence too.
_CAPITAL_ANYWHERE = re.compile(r"(?:I|I['’]\w+|Jūs\w*|Jums|Вы|Вас|Вам\w*|Ваш\w*)\W*")


def _begins_something(line: str, above: str, form: _Lines, others) -> bool | None:
    """Whether a line under a statement is not its wrapped end; None: that
    cannot be told. It begins with a capital letter, and its first word had
    room on the line above, or no statement of the form is wrapped, or it is
    written in another way than ``others``, the statements before."""
    letter = _FIRST_LETTER.search(line)
    if letter is None or not letter.group().isupper():
        return False
    others = [text for text in others if not _WAITS_FOR_ANSWER.search(text)]
    if (_had_room(line, above, form)
            or form.count >= 5 and not form.wrapped and len(above) < form.longest
            or line.endswith((".", "!", "?", ":")) and len(others) >= 3
            and not any(text.endswith((".", "!")) for text in others)
            or line.upper() == line and above.upper() != above and len(line) > 3):
        return True
    if _CAPITAL_ANYWHERE.fullmatch(line.split()[0]) or form.wrapped < 2:
        return False
    return None


def _had_room(line: str, above: str, form: _Lines) -> bool:
    """The first word of a line had room at the end of the one above it."""
    return len(above) + 1 + len(line.split()[0]) <= 0.85 * form.longest


def _closes(line: str) -> bool:
    """A heading after which no items follow: scoring notes, references."""
    return bool(STOP.match(line) or _references_heading(line) or _title_line(line) and re.search(
        r"referenc|bibliograph|studies using", line, re.I))


def is_reference_line(line: str) -> bool:
    """A bibliography-shaped line (author list, year in parentheses, DOI …)."""
    return _reference_like(_clean(line))


def _references_heading(line: str) -> bool:
    """A references section heading, also decorated ("— References —",
    "6. REFERENCES:", "R E F E R E N C E S") and in Latvian or Russian."""
    text = _clean(line)
    if not text or len(text) > 60:
        return False
    text = re.sub(r"\s*\(\s*(?:continued|cont\.?)\s*\)\W*$", "", text, flags=re.I)
    core = re.sub(r"^[\W_]*(?:(?:\d{1,2}(?:\.\d{1,2})*|[IVX]{1,4})[.)]?\s+)?|[\W_]+$", "", text)
    if re.fullmatch(r"(?:[^\W\d_]\s){3,}[^\W\d_]", core):
        core = core.replace(" ", "")
    return bool(_REFERENCES_HEADING.fullmatch(core))


def _resumes_questionnaire(line: str, numbered_text: str, legend: dict | None) -> bool:
    """Evidence that a references section has ended: instructions, a
    section, a response header or legend, or a numbered QUESTION that is
    not shaped like a citation."""
    if (SCALE_START.match(line) or re.match(r"instructions?\b", line, re.I)
            or SECTION.match(line) or _scale_or_legend_line(line, legend)
            or (legend and match_legend_header(line, legend))
            or len(NUMBER_LABEL.findall(line)) >= 2):
        return True
    return bool(re.match(r"\s*\d{1,3}\s*[.):]\s*\S.*\?\s*$", numbered_text)
                and not _reference_like(numbered_text))


_NUMBER_WORDS = {
    "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90, "hundred": 100, "one": 1,
}
_COUNT = (r"(\d{1,3}|(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)"
          r"(?:[-\s](?:one|two|three|four|five|six|seven|eight|nine)\b)?"
          r"|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen"
          r"|nineteen|two|three|four|five|six|seven|eight|nine|(?:one\s+)?hundred)")
_COUNTED = (r"(?:items?|statements?|questions?|apgalvojum\w*|jautājum\w*"
            r"|пункт\w*|вопрос\w*|утверждени\w*)")
_COUNT_STATED = re.compile(
    r"\b(?:consists?|consisting|comprises?|comprising|composed|contains?|containing"
    r"|includes?|including|made\s+up|sastāv|satur|ietver|состоит|содержит|включает)"
    rf"\s+(?:of\s+|no\s+|из\s+)?(?:a\s+total\s+of\s+|kopā\s+|всего\s+)?\b{_COUNT}"
    rf"\s+(?:[\w-]+\s+){{0,2}}?{_COUNTED}(?!\w)", re.I)
_COUNT_HYPHENATED = re.compile(rf"\b{_COUNT}\s*[-‐–]\s*(?:items?|questions?|statements?)\b", re.I)
_COUNT_MENTIONED = re.compile(rf"\b{_COUNT}\s+(?:[\w-]+\s+)?{_COUNTED}(?!\w)", re.I)
# "these 4 questions" in scoring notes ("On these 4 questions, change the
# scores ...") refers to a subset just named, not to the whole form.
_SUBSET_BEFORE = re.compile(r"\b(?:first|last|next|remaining|other|additional|extra|further"
                            r"|these|those|such|šiem|šo|šie|этих|эти|этим)\s+$", re.I)
_SUBSET_AFTER = re.compile(r"\s*(?:\(|(?:are|were|is)\s+(?:reverse|reversed|positively|negatively|keyed)"
                           r"|reverse|each\b|per\b)", re.I)
# A count in a clause that distributes over parts of the form ("15 subscales,
# each with four items", "each dimension sums four statements", "subscales
# of 4 items") is the size of a part (a scoring note), not the form length.
# "each of the 20 items" still counts.
_DISTRIBUTIVE = re.compile(
    r"\b(?:each|every|per|katr[a-zāēīūšž]*|кажд\w*)\b(?!\s+(?:of|one\s+of|no|из)\b)", re.I)
_PART_BEFORE = re.compile(
    r"\b(?:sub-?scales?|dimensions?|factors?|domains?|facets?|clusters?|apakšskal\w*"
    r"|dimensij\w*|faktor\w*|подшкал\w*|шкал\w*|фактор\w*)"
    r"\s+(?:of|with|containing|comprising|having|ar|из|по)?\s*$", re.I)


def _describes_a_part(text: str, start: int) -> bool:
    clause = re.split(r"[.;:!?](?:\s|$)", text[max(0, start - 160):start])[-1]
    near = " ".join(clause.split()[-5:])
    return bool(_DISTRIBUTIVE.search(near) or _PART_BEFORE.search(clause))


def _count_value(text: str) -> int:
    if text.isdigit():
        return int(text)
    words = re.split(r"[-\s]+", text.lower())
    return 100 if "hundred" in words else sum(_NUMBER_WORDS.get(word, 0) for word in words)


def expected_item_count(texts) -> int | None:
    """The number of items the document's text says the form has, or None.

    Reads statements such as "consists of 30 items", "a 30-item scale" or
    "30 statements" (also Latvian and Russian). Sub-counts such as "the
    first 10 items", "8 items are reverse scored", "15 items each" or a
    scoring note "15 subscales, each with four items" are ignored: a count
    only counts when it describes the form, otherwise the result is None.
    Different counts resolve by weight (a "consists of" phrase counts most,
    then "N-item", then a plain mention), ties to the earliest. The file
    name is never used.
    """
    text = " ".join(_clean(t) for t in texts)[:400_000]
    found = [(match.start(), match.group(1), 2)
             for pattern in (_COUNT_STATED, _COUNT_HYPHENATED) for match in pattern.finditer(text)
             if not _describes_a_part(text, match.start())]
    found += [(match.start(), match.group(1), 1) for match in _COUNT_MENTIONED.finditer(text)
              if not _SUBSET_BEFORE.search(text[max(0, match.start() - 20):match.start()])
              and not _SUBSET_AFTER.match(text, match.end())
              and not _describes_a_part(text, match.start())]
    weight, first = Counter(), {}
    for position, number, points in sorted(found):
        value = _count_value(number)
        if 2 <= value <= MAX_QUESTIONS:
            weight[value] += points
            first.setdefault(value, position)
    if not weight:
        return None
    best = max(weight.values())
    return min((first[value], value) for value in weight if weight[value] == best)[1]


def _ocr_language_hint(texts) -> str:
    """Tesseract languages suggested by the letters of the document's text."""
    sample = " ".join(texts)[:200_000]
    cyrillic = len(re.findall(r"[А-Яа-яЁё]", sample))
    latin = len(re.findall(r"[A-Za-zĀ-ž]", sample))
    latvian = len(re.findall(r"[āčēģīķļņšūžĀČĒĢĪĶĻŅŠŪŽ]", sample))
    if cyrillic >= 20 and cyrillic >= 0.3 * (cyrillic + latin):
        return "rus+eng"
    if latvian >= 10 and latvian >= 0.02 * latin:
        return "lav+eng"
    return "eng"


def _count_evidence(lines) -> list[str]:
    """Document text for the stated item count without the bibliography
    (prose that cites a source, "… et al. (2001) …", is kept)."""
    kept, references = [], False
    for _, raw in lines:
        line = _clean(raw)
        if not line:
            continue
        if _references_heading(line):
            references = True
            continue
        if references and not _resumes_questionnaire(line, line, None):
            continue
        references = False
        if not (_NUMBERED_ENTRY.match(line) and _reference_like(line)):
            kept.append(line)
    return kept


FORM_FIELD_WORDS = {
    "name", "date", "clinician", "respondent", "participant", "patient", "client",
    "signature", "id", "age", "sex", "gender", "dob", "birth", "examiner",
    "therapist", "rater", "vārds", "uzvārds", "datums", "vecums", "dzimums",
    "имя", "фамилия", "дата", "возраст", "пол",
}


def _form_field_line(line: str) -> bool:
    """Respondent name / date / clinician fields printed above the items."""
    words = [w.strip(":_.·|").casefold() for w in line.split()]
    words = [w for w in words if w and not set(w) <= set("_-")]
    return bool(words) and sum(w in FORM_FIELD_WORDS for w in words) >= max(2, round(0.6 * len(words)))


def _stem_title(source_name: str, preamble_lines: list[str], otherwise: str = "",
                several: bool = False, table: int | None = None, title: str = "") -> str:
    """A heading printed just before the items, else ``otherwise`` or the
    file name stem. ``several``: the document, whose title is ``title``, has
    more than one form."""
    return (heading_above(preamble_lines, is_title_line, nearest=several, table=table, title=title)
            or otherwise or Path(source_name).stem[:75])


def named_by_its_file(title: str, source_name: str) -> bool:
    """The document has no heading for the form: its title is the file's name."""
    stem = Path(source_name).stem
    return title == stem[:75] or re.fullmatch(
        re.escape(stem[:60]) + r" — part \d+", title) is not None


def _about_reverse(line: str) -> bool:
    return bool(re.search(r"revers|circled number", line, re.I)) or about_reverse(line)


def _scoring_from_lines(
    context: list[str], codes: dict[str, str], explicit_reverse: set[int],
    star_reverse: set[int], count: int,
) -> ProposedScoring:
    # Never infer scores from instrument names (PSS, UCLA etc.).
    notes = []
    combined = " ".join(context)
    reverse = set(explicit_reverse) | set(star_reverse)
    for m in re.finditer(
        r"(?:reverse\s+(?:your\s+)?scores?\s+for\s+(?:questions|items)|"
        r"items?)\s+((?:\d{1,3}\s*[,;]?\s*(?:and\s+)?)+)"
        r"(?:\s+are\s+(?:all\s+)?reverse\s+scored)?",
        combined, re.I,
    ):
        nearby = combined[m.start():m.end()+60]
        if "reverse" in nearby.lower():
            reverse.update(int(x) for x in re.findall(r"\d{1,3}", m.group(1)))
    # "Score 5 - circled number for items 1, 7, 10" is a reverse rule too.
    for m in re.finditer(
        r"score\s+(\d{1,2})\s*[-–]\s*(?:the\s+)?circled\s+(?:number|answer)\s+"
        r"for\s+(?:items?|questions?)\s+((?:\d{1,3}\s*(?:,|and)?\s*)+)",
        combined, re.I,
    ):
        reverse.update(int(x) for x in re.findall(r"\d{1,3}", m.group(2)))
        notes.append(
            f"The source scores some items as {m.group(1)} minus the circled "
            "number (reverse keying); confirm it before applying."
        )
    for line in context:                    # in the words of the three languages (docs D53)
        reverse.update(reverse_items_said(line))
    if reverse and (min(reverse) < 1 or max(reverse) > count):
        notes.append("Scoring text refers to items outside this candidate; "
                     "reverse-key proposal has been suppressed.")
        reverse = set()
    if not reverse and ("reverse" in combined.lower() or any(map(about_reverse, context))):
        notes.append("Reverse coding is mentioned but could not be bound "
                     "safely to item numbers; review the original.")
    if "index" in combined.lower() and "raw score" in combined.lower():
        notes.append("Source discusses a transformed index; verify the "
                     "formula and version manually, do not infer cutoffs.")
    return ProposedScoring(
        code_labels=tuple(sorted(codes.items(), key=lambda x: int(x[0]))),
        reverse_numbers=tuple(sorted(reverse)),
        warnings=tuple(notes),
    )


def _read_pdf_pages(path: Path, glyphs: dict | None = None):
    from pypdf import PdfReader
    reader = PdfReader(str(path))
    if reader.is_encrypted:
        raise ValueError("Password-protected PDF cannot be imported.")
    if len(reader.pages) > MAX_PAGES:
        raise ValueError("PDF exceeds the 80-page limit.")
    pages = []
    image_pages = []
    for i, page in enumerate(reader.pages, 1):
        pages.append((i, pdf_page_lines(page)))
        # An image-backed page with no question text may hide its scale table
        # even when it has a readable footer/bibliography.
        try:
            if len(page.images):
                image_pages.append(i)
        except (ValueError, KeyError):
            pass
    # Letter-spaced text layers ("sched ule", "s c h e d u l e") are
    # repaired conservatively from PDFium glyph geometry (whitespace only).
    with_text = [(i, page_lines) for i, page_lines in pages if any(s.strip() for s in page_lines)]
    fixed, repairs = repair_pdf_text(path, with_text, glyphs=glyphs)
    by_page = dict(fixed)
    lines = [(i, s) for i, page_lines in pages for s in by_page.get(i, page_lines)]
    return lines, len(reader.pages), tuple(image_pages), repairs


def _read_pdf(path: Path) -> tuple[list[tuple[int, str]], int, tuple[int, ...]]:
    lines, pages, images, _repairs = _read_pdf_pages(path)
    return lines, pages, images


def _with_pdf_tables(path: Path, lines, glyphs):
    """The lines of a PDF with the rows of its unnumbered tables (D53). What
    goes wrong here never keeps a document from being read by its lines."""
    from pdf_tables import with_forms

    try:
        return with_forms(str(path), lines, glyphs)
    except Exception:
        return lines, (), (), ()


def _read_docx(path: Path):
    """Structure-first DOCX reading: ``(lines, 1, (), forms, left)``.

    Paragraphs, headings and tables are read in document order
    (:mod:`table_forms`). Rows of a questionnaire table WITHOUT printed item
    numbers become :class:`StructuredItemLine` items numbered by row order;
    every other table keeps the established row flattening.
    """
    from docx import Document
    from table_forms import find_forms, read_docx_blocks, rows_in_no_form
    from word_text import WordText

    word = WordText(Document(str(path)))
    blocks = read_docx_blocks(word)
    forms = find_forms(blocks)
    unnumbered = {form.block_index: form for form in forms if not form.numbered}
    headings = {(form.block_index, k) for form in forms if form.numbered for k in form.headings}
    lines = []
    for block in blocks:
        if block.kind == "paragraph":
            lines.extend((1, line) for line in block.text.splitlines())
        elif block.index in unnumbered:
            form = unnumbered[block.index]
            lines.extend((1, line) for _, line in _form_lines(
                block.rows, form, numbered_by_order(form.table_number, len(form.rows))))
        else:
            lines.extend(
                (1, line if isinstance(line, PartHeading) else
                 TableLine(line, table=block.index, answered=_answered_row(row)))
                for k, row in enumerate(block.rows, 1)
                for line in _table_row_lines(row, (block.index, k) in headings))
    left = tuple((1, text) for _, _, text in rows_in_no_form(blocks, forms))
    return lines, 1, (), forms, left + tuple((1, text) for text in word.set_apart())


def _answered_row(row) -> bool:
    """The row has columns for the answers beside its statement."""
    number = bool(re.fullmatch(r"\d{1,3}\s*[.)]?", str(row[0]).strip()))
    return len(row) - number >= 3


def _table_row_lines(row, names_the_rows_below: bool = False) -> list[str]:
    """One Word table row as text lines (the established flattening)."""
    from table_forms import one_cell

    heading = one_cell(row)
    if not heading and names_the_rows_below:
        heading = next(text for text in map(_clean, row) if text)
    if heading:
        # One cell across the table names the rows under it, unless it is a
        # sentence that explains them.
        return [heading if len(heading) > 80 or heading.endswith((".", "?", "!", ":", ";"))
                else PartHeading(heading)]
    values = [str(text).strip() for text in row]
    nonempty = [v for v in values if v]
    # Native table structure: a header row "No. | Statement | T | F" or an
    # item row ending in its own T / F cells.
    joined = " ".join(nonempty)
    if nonempty and match_header(joined):
        return [joined]
    if len(nonempty) >= 3 and match_header(" ".join(nonempty[-2:])):
        head = nonempty[:-2]
        if len(head) >= 2 and re.fullmatch(r"\d{1,3}", head[0]):
            out = [f"{head[0]}. {head[1]}", *head[2:]]
        else:
            out = list(head)
        return [*out, " ".join(nonempty[-2:])]
    number = re.fullmatch(r"(\d{1,3})\s*[.)]?", values[0]) if len(values) >= 2 else None
    if number and (values[1] or values[0].isdigit()):
        out = [f"{number[1]}. {values[1]}"]
        for value in values[2:]:
            if value:
                out.extend(_cell_lines(value))
        return out
    return [v for value in values if value for v in _cell_lines(value)]


def numbered_by_order(table: int, count: int) -> str:
    """The note of a Word table without item numbers."""
    return (f"Word table {table} prints no item numbers: its {count} statement rows "
            f"were numbered 1–{count} in table order (the header row is not an item). "
            "Check the order against the source.")


WORDS_WERE_DIVIDED = ("Words of the column labels stand divided between two lines of a narrow column; "
                      "they were joined. Compare the labels with the source page.")
MAY_BE_A_HEADING = ("This row is much shorter than the others and has no answers printed; it may be a "
                    "heading of the rows under it. Check the source page.")


def rows_by_order(page: int, count: int) -> str:
    """The note of a table without item numbers in a PDF or a scan."""
    return (f"The table on page {page} prints no item numbers: its {count} statement rows "
            f"were numbered 1–{count} in their order (the header row is not an item). "
            "Check the order against the source.")


def _form_lines(rows, form, by_order: str, excerpt=None) -> list[tuple[int, str]]:
    """Rows of an unnumbered questionnaire table as structured items, each
    with the number of its table row (from 1). ``by_order``: the note that the
    source prints no item numbers."""
    counted = any(row.source_number for row in form.rows)
    notes = (*(() if counted else (by_order,)), *form.issues)
    items = {row.table_row: row for row in form.rows}
    out: list[tuple[int, str]] = []
    for k, raw in enumerate(rows, 1):
        row = items.get(k)
        if row is not None:
            out.append((k, StructuredItemLine(
                row.statement, number=row.number, prompt=row.statement,
                excerpt=excerpt(k) if excerpt else row.cell_text,
                group=form.id, title=form.title,
                number_source="levels" if row.source_number else "row_order",
                notes=(MAY_BE_A_HEADING,) if row.may_be_heading else (),
                scale=form.scale, row_tokens=row.answers, group_notes=notes,
                source_number=row.source_number,
            )))
        elif k in form.headings:
            out += [(k, line) for line in _table_row_lines(raw, True)]
        elif k not in form.header_rows or form.header != tuple(map(_clean, raw)):
            # The header row is evidence (DocumentedScale), not text.
            out += [(k, line) for line in dict.fromkeys(_table_row_lines(raw))]
    return out


def _cell_lines(value: str) -> list[str]:
    """A choice cell printed as ``1`` + ``NOT AT ALL`` keeps its code line."""
    parts = [p.strip() for p in value.splitlines() if p.strip()]
    if len(parts) >= 2 and re.fullmatch(r"[(\[]?\d{1,2}[)\].]?|[①-⑳]", parts[0]):
        return parts
    return [value]


def _read_legacy_doc(path: Path) -> tuple[list[tuple[int, str]], int, tuple[int, ...]]:
    # The only converter is a locally installed antiword; packaged Windows
    # builds have none, so the error must say how to continue.
    binary = shutil.which("antiword")
    if not binary:
        raise LegacyDocUnavailable(LEGACY_DOC_UNREADABLE)
    try:
        result = subprocess.run(
            [binary, "-w", "140", str(path)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, errors="replace", timeout=12,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise LegacyDocUnavailable(LEGACY_DOC_FAILED) from error
    if result.returncode or not result.stdout.strip():
        raise LegacyDocUnavailable(LEGACY_DOC_FAILED)
    return [(1, line) for line in result.stdout.splitlines()], 1, ()


def read_scientific_document(path: str | Path) -> ScientificDocumentReview:
    file = Path(path).expanduser().resolve()
    ext = file.suffix.lower()
    if ext not in (".docx", ".doc", ".pdf"):
        raise ValueError("Choose a PDF, DOCX or legacy DOC questionnaire.")
    size = file.stat().st_size
    if size < 1 or size > MAX_BYTES:
        raise ValueError("Source must be nonempty and at most 20 MB.")
    repairs: tuple[SpacingRepair, ...] = ()
    forms, places, left, glyphs = (), (), (), {}
    if ext == ".pdf":
        lines, pages, images, repairs = _read_pdf_pages(file, glyphs)
        lines, forms, places, left = _with_pdf_tables(file, whole_legends(lines), glyphs)
        source = "pdf_text_layer"
    elif ext == ".docx":
        lines, pages, images, forms, left = _read_docx(file)
        source = "docx"
    else:
        lines, pages, images = _read_legacy_doc(file)
        source = "doc"
    def read(said) -> ScientificDocumentReview:
        return parse_scientific_lines(said, file.name, page_count=pages, image_pages=images,
                                      text_source=source)

    if ext == ".pdf" and forms:
        review = _checked_by_tables(read, lines, forms)
    else:
        review = read(lines)
        if forms:
            review = attach_form_scales(review, forms)
    return with_spacing_repairs(
        with_rows_left_out(replace(review, row_places=places), left), repairs)


def with_rows_left_out(review: ScientificDocumentReview, rows, ends: bool = False
                       ) -> ScientificDocumentReview:
    """The review with those table rows (``(page, text)``) that look like
    items and are in no form among the lines that the researcher looks at.
    ``ends``: they are ends of statements, which others can have too."""
    said = [] if ends else [_fold_text(q.question.get("prompt", "")) for form in review.instruments
                            for q in form.questions]
    said += [_fold_text(text) for _, text in review.asides]
    said += [_fold_text(u.text) for form in review.instruments for u in form.evidence.unread]
    found = []
    for page, text in rows:
        own = _fold_text(text)
        if own and not any(own in other for other in said):
            said.append(own)
            found.append((page, text[:240]))
    if not found:
        return review
    after = [max((k for k, form in enumerate(review.instruments) if form.first_page <= page), default=0)
             for page, _ in found]
    together = sorted([*zip(review.asides, review.asides_after), *zip(found, after)],
                      key=lambda x: x[0][0])
    return replace(review, asides=tuple(line for line, _ in together),
                   asides_after=tuple(k for _, k in together))


_BOX = re.compile(r"[○◯◦□☐▢◻◽⬜❍]")


def gives_whole(review: ScientificDocumentReview, table) -> bool:
    """A form of the review has every row of this table (:class:`NumberedTable`),
    word for word and without its answers."""
    rows = {row.number: row for row in table.form.rows}

    def whole(question) -> bool:
        prompt, row = str(question.question["prompt"]), rows[question.number]
        return (len(_BOX.findall(prompt)) == len(_BOX.findall(row.statement))
                and _fold_text(prompt) == _fold_text(row.statement))

    for instrument in review.instruments:
        found = [instrument.questions[k] for k in _form_matches(instrument, table.form)]
        if len(found) == len(rows) and all(map(whole, found)):
            return True
    return False


def _more_said(by_lines: ScientificDocumentReview, by_rows: ScientificDocumentReview, tables
               ) -> list[tuple[int, str]]:
    """What the reading by lines has after a statement and the rows of the
    tables have not, each with its page. Usually it is no part of the
    statement ("Please check every row"). The researcher sees it, so that no
    end of a sentence is lost without a word."""
    prompt = lambda question: str(question.question["prompt"])  # noqa: E731
    cells = {_fold_text(" ".join(row.answers)) for table in tables for row in table.form.rows}
    statements = {_fold_text(prompt(q)): len(prompt(q).split()) for form in by_rows.instruments
                  for q in form.questions if q.number in {row.number for t in tables for row in t.form.rows}}
    found = []
    for form in by_lines.instruments:
        for question in form.questions:
            said = _fold_text(prompt(question))
            begun = "" if said in statements else max(
                (s for s in statements if s and said.startswith(s + " ")), key=len, default="")
            more = " ".join(prompt(question).split()[statements.get(begun, 0):]) if begun else ""
            if re.search(r"[^\W\d_]{2}", more) and not is_sum(more) and _fold_text(more) not in cells:
                found.append((question.page, more))
    return found


def _checked_by_tables(read, lines, tables) -> ScientificDocumentReview:
    """The review of a PDF whose tables print item numbers: read by its
    lines, or by the rows of those tables that the lines do not give whole."""
    from pdf_tables import with_rows_of

    review, failure = None, None
    try:
        review = read(lines)
    except NoQuestionsFound as error:
        failure = error
    broken = [table for table in tables if review is None or not gives_whole(review, table)]
    if broken:
        try:
            again = read(with_rows_of(lines, broken))
        except NoQuestionsFound:
            again = None
        if again is not None and (review is None or sum(gives_whole(again, t) for t in tables)
                                  > sum(gives_whole(review, t) for t in tables)):
            review = again if review is None else with_rows_left_out(
                again, _more_said(review, again, broken), ends=True)
    if review is None:
        raise failure
    return attach_form_scales(review, [table.form for table in tables])


def _fold_text(text: str) -> str:
    return re.sub(r"[^\w]+", " ", str(text).casefold()).strip()


def _form_matches(instrument: InstrumentCandidate, form) -> list[int]:
    """Indices of questions that are rows of a numbered Word-table form."""
    rows = {(row.number, _fold_text(row.statement)) for row in form.rows}
    numbers = {number for number, _ in rows}
    matched = []
    for index, candidate in enumerate(instrument.questions):
        if candidate.number not in numbers:
            continue
        prompt = _fold_text(candidate.question.get("prompt", ""))
        if any(number == candidate.number and prompt and statement
               and (prompt == statement or prompt.startswith(statement)
                    or statement.startswith(prompt))
               for number, statement in rows):
            matched.append(index)
    return matched


def attach_form_scales(review: ScientificDocumentReview, forms) -> ScientificDocumentReview:
    """Evidence of NUMBERED Word-table forms for the items the parser found.

    The line parser keeps the items of a table whose cells carry numbers;
    the form's own documented answer options (header labels or the
    instruction before the table) are proposed — not confirmed — for those
    of its items that found no answer options, and an instrument that has only
    the name of the file or of the document takes the heading of its table.
    """
    instruments = list(review.instruments)
    # The rows of tables with the same answers, by the instrument that has them.
    tables: dict[tuple, list[tuple]] = {}
    for form in forms:
        if not form.numbered:
            continue
        best = None
        for index, instrument in enumerate(instruments):
            matched = _form_matches(instrument, form)
            if len(matched) >= max(2, len(form.rows) // 2) and (
                    best is None or len(matched) > len(best[1])):
                best = (index, matched)
        if best is None:
            continue
        index, matched = best
        instrument = instruments[index]
        whole = form.title[:75] == review.title         # it names the whole document
        if form.title and not (index and whole) and len(matched) >= 0.8 * len(instrument.questions) and (
                instrument.title == review.title
                or named_by_its_file(instrument.title, review.source_name)):
            instruments[index] = replace(instrument, title=form.title[:75])
        if form.scale is not None:
            same = (index, form.scale.labels, form.scale.codes, form.scale.evidence)
            tables.setdefault(same, []).append((form, matched))
    for (index, *_), parts in tables.items():
        instrument, scale = instruments[index], parts[0][0].scale
        matched = sorted({k for _, rows in parts for k in rows})
        read_with = [s for s in instrument.schemes if s.id in {
            instrument.questions[k].scheme_id for k in matched}]
        codes = {s.codes for s in read_with if s.has_codes}
        instrument = _named_by_its_table(instrument, scale, matched)
        if not any(scale.codes) and len(codes) == 1 and len(min(codes)) == len(scale.labels):
            scale = replace(scale, codes=min(codes))    # printed in the rows of the table
        rows = [row for form, _ in parts for row in form.rows]
        blank = {row.number for row in rows if not any(row.answers)}
        instruments[index] = _with_documented_scale(
            instrument, scale, matched,
            next((s.reverse_evidence for s in read_with if s.reverse_evidence), ""),
            blank if len(blank) < len(rows) else ())
    return replace(review, instruments=tuple(instruments))


NO_ANSWERS_IN_ROW = ("The table prints no answers in this row; those of the other rows were taken. "
                     "Check the source page.")
SHARED_SCALE_WARNING = (
    "Shared response scale(s) detected and proposed for the linked questions — NOT "
    "verified. Confirm each scale in Response scale review before importing; numeric "
    "codes and reverse keys need separate confirmation."
)


def _scheme_note(scheme: ResponseScheme) -> str:
    shown = " / ".join(scheme.labels) if any(scheme.labels) else "labels missing"
    return (f"Shared scale {scheme.id} ({shown}) "
            f"from {scheme.evidence} evidence on page {scheme.page} — proposed, not verified.")


def proposes_scheme(note: str, scheme: ResponseScheme) -> bool:
    """Whether a question's note says that this scale is proposed for it: true
    until the researcher has confirmed the scale."""
    return note.startswith(f"Shared scale {scheme.id} (") or note.endswith(
        f"shared scale {scheme.id} proposed, not verified.")


def renewed_scheme_notes(notes: tuple[str, ...], scheme: ResponseScheme) -> tuple[str, ...]:
    """A question's notes after its scale changed: the note about that scale
    names the labels the scale has now."""
    return tuple(_scheme_note(scheme) if note.startswith(f"Shared scale {scheme.id} (") else note
                 for note in notes)


def _with_documented_scale(instrument: InstrumentCandidate, scale: DocumentedScale,
                           indices, reverse_evidence: str = "", blank=()) -> InstrumentCandidate:
    """Link items without answer options to a documented (unconfirmed) scale.
    ``reverse_evidence``: what the document says about reversed items;
    ``blank``: the numbers of rows whose answer cells are empty, unlike those
    of the others."""
    eligible = [k for k in indices
                if instrument.questions[k].scheme_id is None
                and instrument.questions[k].question.get("kind") == "short_text"]
    shared = {instrument.questions[k].scheme_id for k in indices} - {None}
    if eligible and len(shared) == 1:
        return _on_scale_of_the_table(instrument, shared.pop(), eligible,
                                      {instrument.questions[k].number for k in eligible})
    if len(eligible) < 2:
        return instrument
    same = next((s for s in instrument.schemes if not s.structure_confirmed and s.codes == scale.codes
                 and [_fold_text(x) for x in s.labels] == [_fold_text(x) for x in scale.labels]), None)
    if same is not None:                    # the table goes on on another page
        return _on_scale_of_the_table(instrument, same.id, eligible, blank)
    taken = {scheme.id for scheme in instrument.schemes}
    number = len(instrument.schemes) + 1
    while f"s{number}" in taken:
        number += 1
    numbers = tuple(instrument.questions[k].number for k in eligible)
    scheme = ResponseScheme(
        f"s{number}", scale.labels, scale.printed, scale.codes, scale.evidence, scale.page,
        scale.source_text[:160], numbers,
        tuple(n for n in instrument.scoring.reverse_numbers if n in numbers),
        (next((w for w in instrument.scoring.warnings if "revers" in w.lower()), "")
         or reverse_evidence)[:200],
        issues=scale.issues,
    )
    questions = list(instrument.questions)
    for k in eligible:
        row = questions[k]
        questions[k] = replace(row, scheme_id=scheme.id,
                               question=proposed_scheme_question(row.question, scheme),
                               notes=(*row.notes, *((NO_ANSWERS_IN_ROW,) if row.number in blank else ()),
                                      _scheme_note(scheme)))
    warnings = instrument.warnings
    if SHARED_SCALE_WARNING not in warnings:
        warnings = (*warnings, SHARED_SCALE_WARNING)
    return replace(instrument, questions=tuple(questions),
                   schemes=(*instrument.schemes, scheme), warnings=warnings)


def _named_by_its_table(instrument: InstrumentCandidate, scale: DocumentedScale,
                        indices) -> InstrumentCandidate:
    """The items of a table on the one scale that its own columns name: not
    on one without labels, on that of another table, or on several."""
    said = [_fold_text(x) for x in scale.labels]
    if all(re.fullmatch(r"[A-ZА-ЯĀ-Ž]{1,3}", label.strip()) for label in scale.labels):
        return instrument                       # abbreviations, which a legend may explain
    rows = [instrument.questions[k] for k in indices]
    schemes = {s.id: s for s in instrument.schemes}
    own = [schemes[key] for key in dict.fromkeys(row.scheme_id for row in rows) if key in schemes]
    named = [s for s in own if any(label.strip() for label in s.labels)]
    if named and scale.evidence != "header":
        return instrument                       # the instruction before the table says less
    if len(own) == 1 and named and [_fold_text(x) for x in own[0].labels] == said:
        return instrument
    if any(s.structure_confirmed for s in own):
        return instrument
    questions, off = list(instrument.questions), set()
    for k in indices:
        row = questions[k]
        if row.scheme_id is None and row.question["kind"] not in ("rating_scale", "short_text"):
            continue                            # answers of its own
        off.add(row.number)
        question = {name: value for name, value in row.question.items()
                    if name not in ("options", "value_labels", "scale_id")}
        questions[k] = replace(row, scheme_id=None, question={**question, "kind": "short_text"},
                               notes=tuple(note for note in row.notes if not any(
                                   note.startswith(f"Shared scale {s.id} (") for s in own)))
    left = tuple(replace(s, items=tuple(n for n in s.items if n not in off))
                 if s in own else s for s in instrument.schemes)
    return replace(instrument, questions=tuple(questions), schemes=tuple(s for s in left if s.items))


def _on_scale_of_the_table(instrument: InstrumentCandidate, scheme_id: str, indices,
                           blank) -> InstrumentCandidate:
    """More rows of a table on its scale: those on another page, and those
    (``blank``, by their numbers) whose answer cells are empty."""
    scheme = next(s for s in instrument.schemes if s.id == scheme_id)
    questions = list(instrument.questions)
    for k in indices:
        row = questions[k]
        questions[k] = replace(
            row, scheme_id=scheme.id, question=proposed_scheme_question(row.question, scheme),
            notes=(*row.notes, *((NO_ANSWERS_IN_ROW,) if row.number in blank else ()),
                   _scheme_note(scheme)))
    items = tuple(sorted({*scheme.items, *(questions[k].number for k in indices)}))
    reverse = tuple(n for n in items if n in {*scheme.reverse_items, *instrument.scoring.reverse_numbers})
    schemes = tuple(replace(s, items=items, reverse_items=reverse) if s is scheme else s
                    for s in instrument.schemes)
    return replace(instrument, questions=tuple(questions), schemes=schemes)


def with_spacing_repairs(
    review: ScientificDocumentReview, repairs,
) -> ScientificDocumentReview:
    """Record whitespace repairs (provenance) and flag the affected items."""
    repairs = tuple(repairs)
    if not repairs:
        return review
    changed: dict[int, list[str]] = {}
    for repair in repairs:
        changed.setdefault(repair.page, []).append(" ".join(repair.repaired.split()))
    instruments = []
    for instrument in review.instruments:
        rows, flagged = [], []
        for row in instrument.questions:
            prompt = " ".join(row.question.get("prompt", "").split())
            excerpt = " ".join(row.excerpt.split())
            hit = sum(1 for text in changed.get(row.page, ())
                      if len(text) >= 3 and (text in prompt or text in excerpt))
            if hit:
                flagged.append(row.number)
                row = replace(row, notes=(*row.notes, (
                    f"Letter-spacing of the PDF text layer was repaired in {hit} "
                    "source line(s) of this item (whitespace only); the original "
                    "text is kept in the import review.")))
            rows.append(row)
        evidence = instrument.evidence
        if flagged:
            flags = dict(evidence.item_flags)
            for number in flagged:
                flags[number] = (*flags.get(number, ()), "spacing repaired")
            evidence = replace(evidence, item_flags=tuple(sorted(flags.items())))
        instruments.append(replace(instrument, questions=tuple(rows), evidence=evidence))
    return replace(
        review, instruments=tuple(instruments), spacing_repairs=repairs,
        warnings=(*review.warnings, repair_summary(repairs)),
    )


def proposed_scheme_question(question: dict, scheme: ResponseScheme) -> dict:
    """Proposal shown for an item on a shared scale (never scored)."""
    q = dict(question)
    for name in ("options", "value_labels", "scale_id"):
        q.pop(name, None)
    q["reverse_scored"] = False
    labels = [label.strip() for label in scheme.labels]
    if not scheme.label_problems() and len(labels) <= 12:
        q["kind"] = "single_choice"
        q["options"] = labels
    else:
        q["kind"] = "short_text"  # labels still missing — blocked until reviewed
    return q


def _majority(values):
    values = [v for v in values if v]
    if not values:
        return None, 0
    best = max(set(values), key=values.count)
    return best, values.count(best)


def _block_scheme(scheme_id: str, group: dict, rows, scoring, context,
                  codebook=None, header=None) -> ResponseScheme:
    """Shared scale from answer choices printed after every linked item.

    When the blocks print codes only, a code legend (``1 = …``) or a scale
    header of THIS instrument supplies the labels; a legend that disagrees
    with printed labels is reported.
    """
    template: ChoiceBlock = group["template"]
    labels = tuple(template.labels)
    numbers = tuple(row.number for row in rows)
    issues = []
    evidence = "item_block"
    legend = {str(code): printed_label(label) for code, label in (codebook or {}).items()}
    covered = bool(legend) and all(code in legend for code in template.codes)
    if not any(labels) and covered:
        labels, evidence = tuple(legend[code] for code in template.codes), "item_block+legend"
    elif not any(labels) and header is not None and len(header.labels) == template.size:
        labels, evidence = tuple(printed_label(l) for l in header.labels), "item_block+header"
    elif covered and [re.sub(r"\s+", "", legend[c]).casefold() for c in template.codes] != [
            re.sub(r"\s+", "", l).casefold() for l in labels]:
        issues.append(
            "The code legend printed for this instrument ("
            + " / ".join(f"{c} = {legend[c]}" for c in template.codes)
            + ") differs from the answer choices printed after every item; "
            "check which labels the source uses."
        )
    differing = [(n, d) for n, d in group["deviations"] if d]
    if differing:
        detail = "; ".join(f"item {n}: {d[0]}" for n, d in differing[:4])
        issues.append(
            "Printed answer choices differ on item(s) "
            + ", ".join(str(n) for n, _ in differing[:15])
            + f" ({detail}); check them on the source page before confirming."
        )
    if not all(labels):
        issues.append("Some answer choices have no printed label; enter the labels.")
    if group.get("fuzzy"):
        issues.append("Answer choices were read by OCR; compare every label with the source.")
    pages = sorted({row.page for row in rows})
    source = " · ".join(f"{c} {l}".strip() for c, l in zip(template.codes, labels))
    reverse = tuple(n for n in scoring.reverse_numbers if n in numbers)
    reverse_text = next((line for line in context
                         if _about_reverse(line)), "")
    return ResponseScheme(
        scheme_id, labels, tuple(template.labels) if any(template.labels) else tuple(template.codes),
        tuple(template.codes), evidence,
        pages[0] if pages else template.page, source[:160],
        numbers, reverse, reverse_text[:200], issues=tuple(issues),
    )


def _build_schemes(current: dict, scoring: "ProposedScoring"):
    """Shared scales from header / legend / row-token evidence of ONE instrument."""
    schemes, assignments = [], {}
    legend = current["scale_legend"]
    codebook = current["codes"]
    rows = current["rows"]
    for key, group in current["scale_groups"].items():
        indices = [i for i, k in current["links"] if k == key]
        if len(indices) < 2:
            continue
        if key[0] == "structured":
            documented = group["documented"]
            numbers = tuple(rows[i].number for i in indices)
            scheme = ResponseScheme(
                f"s{len(schemes) + 1}", documented.labels, documented.printed,
                documented.codes, documented.evidence, documented.page,
                documented.source_text[:160], numbers,
                tuple(n for n in scoring.reverse_numbers if n in numbers),
                next((line for line in current["context"]
                      if _about_reverse(line)), "")[:200],
                issues=documented.issues,
            )
            schemes.append(scheme)
            for i in indices:
                assignments[i] = scheme
            continue
        if key[0] == "block":
            scale = current["scale"]
            scheme = _block_scheme(f"s{len(schemes) + 1}", group, [rows[i] for i in indices],
                                   scoring, current["context"], codebook,
                                   scale["header"] if scale else None)
            schemes.append(scheme)
            for i in indices:
                assignments[i] = scheme
            continue
        header = group["header"]
        tokens, agreeing = _majority([tuple(t) for t in group["tokens"]])
        issues = []
        if header is not None:
            printed = header.printed
            if header.abbreviated:
                defined = all(p in legend for p in printed)
                labels = tuple(legend[p] for p in printed) if defined else printed
                if not defined:
                    issues.append("Abbreviations " + " / ".join(printed)
                                  + " are not defined in this document; enter the labels.")
            else:
                labels = printed
            if header.uncertain and header.abbreviated:
                issues.append("OCR read the header as “" + header.text + "”; it was matched to "
                              "this document's legend (" + " / ".join(printed) + ") — verify.")
            elif header.uncertain:
                issues.append("Header label(s) " + ", ".join(f"“{u}”" for u in header.uncertain)
                              + " may be incomplete (two-line header?); check the source.")
            size = len(printed)
            source = header.text
            evidence = "header"
        else:
            printed = tokens or ()
            size = len(printed)
            source = " ".join(printed)
            evidence = "row"
            if all(re.fullmatch(r"-?\d{1,2}", t) for t in printed):
                labels = tuple(codebook.get(t, "") for t in printed)
            elif all(t in legend for t in printed):
                labels = tuple(legend[t] for t in printed)
            elif all(t in "○◯□☐●" for t in printed):
                labels = ("",) * size
            else:
                labels = printed
                issues.append("Answer letters " + " / ".join(printed)
                              + " are not defined in this document; enter the labels.")
            if not all(labels):
                issues.append("Category labels were not printed in a header; enter them.")
        codes: tuple = (None,) * size
        scale = group.get("scale")
        if scale is not None and scale.get("codes"):
            codes = tuple(scale["codes"])
        elif tokens and len(tokens) == size and all(re.fullmatch(r"-?\d{1,2}", t) for t in tokens):
            codes = tuple(tokens)
        elif codebook and len(codebook) == size:
            by_label = {v.strip().casefold(): k for k, v in codebook.items()}
            if all(l.strip().casefold() in by_label for l in labels):
                codes = tuple(by_label[l.strip().casefold()] for l in labels)
        numbers = tuple(rows[i].number for i in indices)
        odd = [rows[i].number for i, t in zip(indices, group["tokens"])
               if t and tokens and tuple(t) != tokens]
        if odd:
            issues.append("Printed answer cells differ on item(s) "
                          + ", ".join(map(str, odd[:12])) + "; check them on the source page.")
        reverse = tuple(n for n in scoring.reverse_numbers if n in numbers)
        reverse_text = next((line for line in current["context"]
                             if _about_reverse(line)), "")
        scheme = ResponseScheme(
            f"s{len(schemes) + 1}", tuple(labels), tuple(printed), codes, evidence,
            group["page"], source[:160], numbers, reverse, reverse_text[:200],
            issues=tuple(issues),
        )
        schemes.append(scheme)
        for i in indices:
            assignments[i] = scheme
    return schemes, assignments


def _review_evidence(current: dict, rows, evidence_for) -> ReviewEvidence:
    """Documented scoring, missing item numbers and per-item flags (review only)."""
    numbers = [row.number for row in rows]
    lines, printed = current["evidence_lines"], {}
    if any(row.source_number for row in rows):      # "items 2.1 and 2.3" by their numbers here
        counted = [(page, counted_in(_clean(line), rows)) for page, line in lines]
        printed = {text[:240]: _clean(line)[:240] for (_, text), (_, line) in zip(counted, lines)}
        lines = counted
    groups, statements, issues = parse_scoring_evidence(lines, numbers, evidence_for=evidence_for)
    groups = tuple(replace(x, source_line=printed.get(x.source_line, x.source_line)) for x in groups)
    statements = tuple(replace(x, text=printed.get(x.text, x.text)) for x in statements)
    top = max(numbers) if numbers else 0
    missing = set(sequence_gaps(numbers)) | (current["skipped"] - set(numbers)) | {
        n for n in referenced_missing(groups, numbers) if n <= top + 5
    }
    flags: dict[int, list[str]] = {n: list(v) for n, v in current["flags"].items()}
    for row in rows:
        if evidence_for(row.page) == "ocr":
            flags.setdefault(row.number, []).append("read by OCR")
    item_flags = tuple(
        (number, tuple(dict.fromkeys(values)))
        for number, values in sorted(flags.items()) if values
    )
    return ReviewEvidence(groups, statements, tuple(sorted(missing)), item_flags, issues,
                          unread=tuple(x for x in current["unread"] if x.number not in numbers),
                          by_order=bool(rows) and current["by_order"] == len(rows))


def parse_scientific_lines(
    lines: list[tuple[int, str]], source_name: str, *,
    page_count: int = 1, image_pages: tuple[int, ...] = (),
    ocr_pages: tuple[int, ...] = (), text_source: str = "text",
) -> ScientificDocumentReview:
    """Candidate instruments from ``(page, line)`` text.

    ``ocr_pages`` marks pages whose text came from local OCR (evidence is
    labelled as OCR-only and repeated answer labels are compared tolerantly);
    ``text_source`` names the source of the other pages ("pdf_text_layer",
    "docx", "doc" or "text").
    """
    if len(lines) > 30000:
        raise ValueError("Document has too many text lines.")
    instruments: list[InstrumentCandidate] = []
    document_notes = [
        "Unvalidated source: check instrument name/version, rights, "
        "translation, item wording, scoring and respondent consent.",
    ]
    if image_pages:
        document_notes.append(
            "Image-backed content on PDF page(s) "
            + ", ".join(map(str, image_pages))
            + " may include table questions the text layer does not contain; "
            "read those pages with local OCR and compare them with the source."
        )
    ocr_set = set(ocr_pages)

    def evidence_for(page: int) -> str:
        return "ocr" if page in ocr_set else text_source

    # Items that are numbered 1.1, 1.2, 2.1 count in their order (D53).
    lines = with_levels(lines, is_reference=_no_item, has_cells=_has_cells,
                        explains_answers=_explains_answers)
    levels = {(page, _clean(line)): line for page, line in lines if isinstance(line, LevelLine)}
    # Answer choices repeated after every item (coping-inventory layouts):
    # each item becomes ONE line carrying its parsed block of choices.
    lines, choice_layout = segment_repeated_choices(list(lines), fuzzy_pages=ocr_pages)
    layouts = list({id(raw.layout): raw.layout for _, raw in lines
                    if isinstance(raw, BlockItemLine)}.values())
    lines = numbers_with_text(lines, is_reference=_no_item)
    stated = expected_item_count(_count_evidence(lines))
    # Numbers a font or a scan has spoiled (D50), every numbered list in its
    # place (D51), and where the numbers of a list go on.
    lines = arrange(
        restore_numbers(marked_answers(lines, _has_cells), is_reference=_no_item, stated=stated),
        Reading(_reference_like, _has_cells, _title_line, _scale_or_legend_line, _closes), stated)
    goes_on = running_on(item_positions(lines, is_reference=_no_item), stated)
    printed = _item_lines(lines)
    # The title of the document, and whether its forms have their own.
    numbered = lambda line: _NUMBERED_TEXT.match(line) is not None  # noqa: E731
    title_of_all = document_title((raw for _, raw in lines), is_title_line, numbered)
    tables = {raw.group for _, raw in lines if isinstance(raw, StructuredItemLine)}
    several = len(tables) > 1 or any(isinstance(raw, PartStart) for _, raw in lines) or (
        bool(tables) and any(not isinstance(raw, StructuredItemLine) and _NUMBERED_TEXT.match(raw)
                             for _, raw in lines))
    # What stands under many items is an answer or a heading, not a statement.
    times = Counter(_clean(line) for _, line in lines)
    recurring = {line for line, count in times.items() if count >= 3}
    document_notes += dict.fromkeys(
        f"Answer choices printed after every item were recognized "
        f"({len(layout.items)} items, {layout.template.size} choices "
        "each); item numbers were joined with their prompts. Verify against the source."
        for layout in layouts)
    current = None
    # A references section: from its heading until the questionnaire
    # visibly resumes, numbered lines are bibliography, never items.
    # "title" is the zone's last title-like line (a new form may follow).
    references = {"page": None, "title": None}
    non_items: list[tuple[int, str]] = []
    # Binary answer evidence seen before the first numbered item (headers,
    # instructions and legends usually precede the items).
    # "title" is that of a part whose own lines give none; "taken_over" says
    # that its answers are explained before the part that it follows; "table":
    # how many of the lines stand above the head of its table.
    nothing = {"binary": None, "hint": None, "legend": {}, "scale": None,
               "scale_legend": {}, "lines": [], "codes": {}, "title": "", "taken_over": False,
               "table": None}
    preamble = copy.deepcopy(nothing)
    parts = 1
    place = {"item": 0}         # the line of the item that is read

    def non_item(page: int, line: str) -> None:
        if len(non_items) < MAX_NON_ITEMS:
            non_items.append((page, line[:240]))

    def name_of_the_form(lines=None, table=None) -> str:
        """The heading above its first item, the title of the document for the
        first form, or a name made of the file's."""
        lines, table = (preamble["lines"], preamble["table"]) if lines is None else (lines, table)
        return _stem_title(source_name, lines, preamble["title"] or (
            "" if instruments else title_of_all), several, table, title_of_all)

    def begin(title: str, page: int, collection=False, group: str | None = None,
              notes=()):
        names = [x for x in preamble["lines"] if isinstance(x, PartHeading) and x.is_section]
        if several and len(names) > 1:
            whole = names[0][:75]           # "Part 2", and under it "At home"
        else:
            whole = ("" if several else title_of_all) or name_of_the_form(
                [x for x in preamble["lines"][:preamble["table"]] if not isinstance(x, PartHeading)])
        state = {
            "title": title, "page": page, "rows": [], "codes": dict(preamble["codes"]),
            # The name of its first part, and the title of a form of several.
            "part": names[-1][:80] if names else "",
            "whole": whole,
            "reverse": set(), "context": [], "pending": None,
            "section": DEFAULT_SECTION, "capture": not collection,
            "collection": collection, "warnings": list(notes),
            "binary": preamble["binary"], "hint": preamble["hint"],
            "legend": dict(preamble["legend"]), "formats": {},
            "scale": preamble["scale"], "scale_legend": dict(preamble["scale_legend"]),
            "buffer": [], "links": [], "scale_groups": {},
            "evidence_lines": [], "flags": {}, "group": group,
            # Item numbers that could not be read, what the source has there,
            # and the lines between two items while that is found out.
            "skipped": set(), "unread": [], "left_out": [], "before": [],
            "by_order": 0,          # items that have the number of their place
        }
        preamble.update(copy.deepcopy(nothing))
        return state

    # A differing block printed identically after two or more items is a
    # different scale; a one-off difference stays on the common scale and is
    # reported as an issue of that scale (never silently replaced).
    other_scales: dict[int, set] = {}
    for layout in layouts:
        counts = Counter(item.block.key for item in layout.items
                         if item.block.size == layout.template.size
                         and any("OCR variant" not in d for d in item.deviations))
        other_scales[id(layout)] = {key for key, count in counts.items() if count >= 2}

    def block_link(pending):
        """Shared-scale key for an item whose answer choices follow it."""
        item, layout = pending["block_item"], pending["layout"]
        own = item.block.key in other_scales[id(layout)]
        template = item.block if own else layout.template
        key = ("block", template.key)
        group = current["scale_groups"].setdefault(key, {
            "header": None, "page": pending["page"], "scale": None, "tokens": [],
            "template": template, "deviations": [], "fuzzy": layout.fuzzy,
        })
        group["deviations"].append((item.number, () if own else item.deviations))
        return key

    def scale_link(pending):
        """Key of the shared scale this text item belongs to, or None."""
        tokens = normalize_tokens(tuple(pending.get("row_tokens") or ()))
        markers = bool(tokens) and all(t in "○◯□☐●" for t in tokens)
        scale = current["scale"]
        header = scale["header"] if scale else None
        if header is not None:
            size = len(header.printed)
            fits = not tokens and not scale.get("taken") or len(tokens) == size and (
                markers or [t.casefold() for t in tokens] == [p.casefold() for p in header.printed]
                or all(re.fullmatch(r"-?\d{1,2}", t) for t in tokens)
            )
            trusted = not header.abbreviated or header.defined or (
                tokens and [t.casefold() for t in tokens] == [p.casefold() for p in header.printed]
            )
            if fits and trusted:
                key = ("header", id(scale))
                current["scale_groups"].setdefault(key, {
                    "header": header, "page": scale["page"], "scale": scale,
                    "tokens": [],
                })["tokens"].append(tokens)
                return key
        if len(tokens) >= 3:
            digits = all(re.fullmatch(r"-?\d{1,2}", t) for t in tokens)
            shape = ("markers" if markers else "digits" if digits else tokens, len(tokens))
            key = ("row", shape)
            current["scale_groups"].setdefault(key, {
                "header": None, "page": pending["page"], "scale": None, "tokens": [],
            })["tokens"].append(tokens)
            return key
        return None

    def record_format(scale: BinaryScale, evidence: str, page: int, number=None):
        key = (scale.kind, scale.labels, evidence)
        entry = current["formats"].setdefault(key, {
            "scale": scale, "page": page, "applied": [], "candidates": [],
        })
        if number is not None:
            entry["applied"].append(number)
        return entry

    def binary_options(pending):
        """Options from row/shared evidence, or None. Never numeric codes."""
        scale = pending.get("binary")
        evidence = "row"
        if scale is None and current["binary"] is not None:
            scale, evidence = current["binary"]["scale"], "header"
        if scale is None:
            return None
        scale = expand_with_legend(scale, current["legend"])
        page = pending["page"] if evidence == "row" else current["binary"]["page"]
        record_format(scale, evidence, page, pending["number"])
        pending["notes"].append(
            f"Binary answers {scale.description} from "
            + ("this item's own row" if evidence == "row" else
               f"the shared header “{current['binary']['scale'].printed}” on page {page}")
            + "; labels kept as printed, no codes assigned."
        )
        return list(scale.labels)

    def finish_question():
        if current is None or current["pending"] is None:
            return
        pending = current["pending"]
        prompt = pending["prompt"].strip()
        if not prompt or len(prompt) > 300:
            current["warnings"].append(
                f"Question {pending['number']} is empty or too long and was not imported."
            )
            current["pending"] = None
            return
        opts, twice = from_print(pending["options"])
        for label in twice:
            current["warnings"].append(
                f"Question {pending['number']}: the answer “{label}” is printed twice; it was taken once.")
        if len(opts) > MAX_CHOICES:
            current["warnings"].append(
                f"Question {pending['number']} has {len(opts)} printed answers; the first {MAX_CHOICES} were "
                "taken. Not taken: " + "; ".join(opts[MAX_CHOICES:]) + ".")
            opts = opts[:MAX_CHOICES]
        link = None
        structured = pending.get("structured")
        if pending.get("block_item") is not None:
            link = block_link(pending)
        elif structured is not None and structured.scale is not None:
            # A table form documents its own answer options for every row.
            link = ("structured", structured.group)
            current["scale_groups"].setdefault(link, {
                "header": None, "page": structured.scale.page, "scale": None,
                "tokens": [], "documented": structured.scale,
            })["tokens"].append(tuple(structured.row_tokens))
        elif len(opts) < 2:
            binary = binary_options(pending)
            if binary:
                opts = binary
            else:
                link = scale_link(pending)
                if link is None and (choices := printed_choices(prompt)):
                    prompt, opts = choices[0], list(choices[1])
        kind = (
            "multiple_choice" if MULTIPLE.search(prompt)
            else "single_choice"
        ) if len(opts) >= 2 else "short_text"
        if len(opts) == 1:
            current["warnings"].append(
                f"Question {pending['number']} has only one detected option."
            )
        question = {
            "key": f"import_q{len(current['rows'])+1:03d}",
            "prompt": prompt, "kind": kind, "required": False,
            "section": current["section"][:80], "page": 1,
        }
        if kind in ("single_choice", "multiple_choice"):
            question["options"] = opts
        if link is not None:
            current["links"].append((len(current["rows"]), link))
        current["rows"].append(
            Candidate(pending["number"], question, pending["page"],
                      pending["excerpt"], pending["confidence"],
                      tuple(pending["notes"]), source_number=pending.get("source_number", ""))
        )
        current["pending"] = None

    def finish_instrument():
        nonlocal current
        if current is None:
            return
        finish_question()
        if current["rows"]:
            if len(current["rows"]) > MAX_QUESTIONS:
                raise ValueError("One instrument exceeds the 200-item limit.")
            # Reject bibliographic runs and numbering far from 1.
            if current["rows"][0].number != 1:
                current["warnings"].append(LATE_START)
            context, count = current["context"], len(current["rows"])
            if any(row.source_number for row in current["rows"]):
                context = [counted_in(line, current["rows"]) for line in context]
                count = current["rows"][-1].number
            scoring = _scoring_from_lines(
                context, current["codes"], current["reverse"], set(), count)
            formats = []
            for (kind, labels, evidence), entry in current["formats"].items():
                formats.append(ResponseFormat(
                    kind, labels, entry["scale"].printed, evidence,
                    entry["page"], tuple(entry["applied"]),
                ))
            converted = {n for f in formats for n in f.applied_to}
            if converted:
                described = "; ".join(
                    f"{len(f.applied_to)} item(s) {f.labels[0]} / {f.labels[1]} "
                    f"from {'their own rows' if f.evidence == 'row' else 'a shared header'}"
                    for f in formats
                )
                current["warnings"].append(
                    f"Binary answer columns converted to labelled choices ({described}). "
                    "Labels are kept as printed; numeric 1/0 codes, answer keys "
                    "and reverse scoring are NOT applied automatically."
                )
                keyed = set(scoring.reverse_numbers) & converted
                if keyed:
                    scoring = replace(
                        scoring,
                        reverse_numbers=tuple(sorted(set(scoring.reverse_numbers) - converted)),
                        warnings=(*scoring.warnings,
                                  "Marked binary items may indicate keyed answers; "
                                  "keying is not applied — use the official manual."),
                    )
            text_items = tuple(
                r.number for r in current["rows"]
                if r.question["kind"] == "short_text"
            )
            if current["hint"] is not None and text_items and not converted:
                hint = current["hint"]["scale"]
                formats.append(ResponseFormat(
                    hint.kind, expand_with_legend(hint, current["legend"]).labels,
                    hint.printed, "instruction", current["hint"]["page"],
                    (), text_items,
                ))
                current["warnings"].append(
                    f"The instructions mention {hint.description} answers, but no "
                    f"answer columns were found. {len(text_items)} item(s) stay text "
                    "until you review and apply the binary format."
                )
            schemes, assignments = _build_schemes(current, scoring)
            rows = []
            safe_homogeneous_scale = (
                len(current["rows"]) >= 3
                and all(q.question["kind"] == "short_text"
                        for q in current["rows"])
                and not schemes
            )
            # A table form whose every item is on its documented scale keeps
            # the printed codes in that scale's review instead.
            documented = current["group"] is not None and len(assignments) == len(current["rows"])
            if scoring.code_labels and not safe_homogeneous_scale and not documented:
                current["warnings"].append(
                    "Numeric anchors were found in a mixed or short "
                    "questionnaire; automatic rating conversion disabled."
                )
            for index, row in enumerate(current["rows"]):
                question = dict(row.question)
                notes, scheme_id = row.notes, None
                if index in assignments:
                    scheme = assignments[index]
                    scheme_id = scheme.id
                    question = proposed_scheme_question(question, scheme)
                    notes = (*notes, _scheme_note(scheme))
                elif (
                    safe_homogeneous_scale
                    and len(scoring.code_labels) >= 2
                    and question["kind"] == "short_text"
                ):
                    # Numeric rating is a *candidate* in the review.
                    question["kind"] = "rating_scale"
                    question["value_labels"] = dict(scoring.code_labels)
                    question["scale_id"] = "import_scale"
                    question["reverse_scored"] = False
                rows.append(replace(row, question=question, notes=notes, scheme_id=scheme_id))
            if schemes:
                current["warnings"].append(SHARED_SCALE_WARNING)
            try:
                validate_questions([r.question for r in rows])
            except ValueError as error:
                current["warnings"].append(
                    f"Candidates must be edited before publishing: {error}"
                )
            sections = {row.question["section"] for row in rows}
            if len(sections) > 1 and current["part"]:
                # A form of several parts: the first one has its name too, and
                # the form the title of the document.
                for row in rows:
                    if row.question["section"] == DEFAULT_SECTION:
                        row.question["section"] = current["part"]
                current["title"] = current["whole"]
            evidence = _review_evidence(current, rows, evidence_for)
            named = [row.source_number for row in rows if row.source_number]
            if named:
                current["warnings"].append(numbered_in_levels(named[0], named[-1]))
            if evidence.missing_items:
                current["warnings"].append(missing_warning(rows, evidence.missing_items))
            current["warnings"].extend(evidence.issues)
            instruments.append(InstrumentCandidate(
                current["title"], tuple(rows), scoring,
                tuple(current["warnings"]), current["page"], tuple(formats),
                tuple(schemes), tuple(sorted(current["scale_legend"].items())),
                evidence,
            ))
        current = None

    def item_text(raw):
        """Item text with printed answer tokens removed (binary or scale)."""
        row_text, row_scale = split_row(raw)
        if row_scale is None:
            row_text, row_scale = strip_noisy_row_pair(raw)
        numbered_text = row_text if row_scale is not None else raw
        tokens = ()
        if row_scale is None:
            header = current["scale"]["header"] if current and current["scale"] else None
            size = len(header.printed) if header else None
            if header is not None and header.abbreviated:
                stripped, removed = strip_trailing_scale_tokens(numbered_text, header.printed)
                if removed:  # tolerant copy of the header letters (OCR noise)
                    return stripped, row_scale, tuple(header.printed)
            rest, tokens = split_row_tokens(numbered_text)
            digits = [int(t) for t in tokens if t.isdigit()]
            if size and len(tokens) > size and digits and digits != list(
                    range(min(1, digits[0]), len(digits) + min(1, digits[0]))):
                # "… number 2 1 2 3 4": the item's own number is text, not a code.
                rest = rest + " " + " ".join(tokens[:-size])
                tokens = tokens[-size:]
            if tokens:
                numbered_text = rest
            elif header is not None:
                stripped, removed = strip_trailing_scale_tokens(numbered_text, header.printed)
                if removed:
                    numbered_text = stripped
        return numbered_text, row_scale, tokens

    def leave_unread(numbers):
        """Items whose number could not be read, before the one just found:
        reported, with what the source has in their place."""
        current["warnings"] += map(not_recognized, numbers)
        current["skipped"].update(numbers)
        keep_unread(numbers)

    def keep_unread(numbers):
        current["unread"] += unread_items(
            numbers, current["left_out"], lambda line: item_text(line)[0])
        current["left_out"] = []

    def expected_number():
        return (
            current["pending"]["number"] + 1 if current["pending"] else
            current["rows"][-1].number + 1 if current["rows"] else 1
        )

    def handle_block_item(page, raw: BlockItemLine):
        """An item whose answer choices were printed right after it."""
        item = raw.item
        current["context"].append(_clean(raw))
        finish_question()
        current["capture"] = True
        if current["scale"] is not None:
            current["scale"]["fresh"] = False
        flags = current["flags"].setdefault(item.number, [])
        if item.number_source == "inferred":
            flags.append("item number inferred from order")
        if item.deviations:
            flags.append("answer choices differ from the common scale")
        if item.prompt_lines > 1:
            flags.append(f"prompt joined from {item.prompt_lines} lines")
        notes = list(item.notes)
        if item.deviations:
            notes.append("Printed answer choices differ: " + "; ".join(item.deviations) + ".")
        level = levels.get((item.page, _clean(item.excerpt)))
        current["pending"] = {
            "number": item.number, "prompt": item.prompt[:300], "page": item.page,
            "excerpt": (level.printed if level else item.excerpt)[:300], "confidence": "review",
            "options": [], "notes": [*notes, *(level.notes if level else ())], "binary": None,
            "lines": 0, "row_tokens": (), "block_item": item, "layout": raw.layout,
            "source_number": level.source_number if level else "",
        }
        finish_question()  # the printed choices end the item: no wrapped text follows

    def handle_structured_item(page, raw: StructuredItemLine):
        """A table row rebuilt from document structure (number, prompt known)."""
        current["context"].append(_clean(raw))
        finish_question()
        current["capture"] = True
        if current["scale"] is not None:
            current["scale"]["fresh"] = False
        if raw.flags:
            current["flags"].setdefault(raw.number, []).extend(raw.flags)
        current["by_order"] += raw.number_source == "row_order"
        current["pending"] = {
            "number": raw.number, "prompt": raw.prompt[:300], "page": page,
            "excerpt": raw.excerpt[:300], "confidence": "review",
            "options": [], "notes": list(raw.notes), "binary": None, "lines": 0,
            "row_tokens": tuple(raw.row_tokens), "structured": raw,
            "source_number": raw.source_number,
        }
        finish_question()  # wrapped lines were already joined from the structure

    def handle(page, raw, ahead=None, unread=()):
        """Process one non-title line inside the current instrument.

        ``ahead``: the number of an item before which others are missing, when
        the numbers after it go on. ``unread``: the line stands before such an
        item, where these numbers are missing."""
        if isinstance(raw, BlockItemLine):
            handle_block_item(page, raw)
            return
        if isinstance(raw, StructuredItemLine):
            handle_structured_item(page, raw)
            return
        line = _clean(raw)
        numbered_text, row_scale, row_tokens = item_text(raw)
        current["context"].append(line)
        if len(current["context"]) > 10000:
            raise ValueError("Document text exceeds safety limit.")
        if _references_heading(line):
            finish_question()
            references.update(page=page, title=None)
            if current["collection"]:
                current["capture"] = False
            return
        if references["page"] is not None:
            if not _resumes_questionnaire(line, numbered_text, current["scale_legend"]):
                if _NUMBERED_ENTRY.match(numbered_text):
                    non_item(page, line)
                return
            references["page"] = None
        if _NUMBERED_ENTRY.match(numbered_text) and _reference_like(numbered_text):
            finish_question()  # its wrapped lines must not join the last item
            non_item(page, line)
            return
        if isinstance(raw, PartHeading):
            finish_question()
            if raw.is_section:
                current["section"] = line[:80]
            current["capture"] = True
            return
        if isinstance(raw, AsideLine):
            finish_question()
            current["evidence_lines"].append((page, line))
            return
        if current["collection"] and (
            SCALE_START.match(line) or line.lower().startswith("instructions:")
        ):
            current["capture"] = True
            return
        if STOP.match(line):
            finish_question()
            current["capture"] = False
            return
        sect = SECTION.match(line)
        if sect:
            finish_question()
            current["section"] = (
                "Section " + sect.group(1) + ": " + sect.group(2)
            )[:80]
            current["capture"] = True
            return
        if current["collection"] and not current["capture"]:
            return

        labels = NUMBER_LABEL.findall(line)
        if labels and len(labels) >= 2:
            maybe = {code: label.strip() for code, label in labels}
            nums = sorted(map(int, maybe))
            if nums == list(range(nums[0], nums[-1]+1)) and 2 <= len(nums) <= 11:
                current["codes"] = maybe
                current["binary"] = None  # a numeric scale replaces it
                return
        code_legend = parse_code_legend(line)
        if code_legend and all(re.search(r"[^\W\d_]{3}", v) for v in code_legend.values()):
            nums = sorted(map(int, code_legend))
            if nums == list(range(nums[0], nums[-1] + 1)) and 2 <= len(nums) <= 11:
                current["codes"] = dict(code_legend)
                current["binary"] = None
                return
        # A short UCLA form writes anchors one per line: 1- Never.
        single_code = re.fullmatch(
            r"([0-9]|10)\s*[-–]\s*([A-Za-z][A-Za-z ]{2,25})", line
        )
        if single_code:
            current["codes"][single_code.group(1)] = single_code.group(2)
            return
        legend = parse_legend(line)
        if legend:
            current["scale_legend"].update(legend)
        header = match_header(line)
        if header is not None:
            pending = current["pending"]
            repeated = (
                current["binary"] is not None
                and current["binary"]["scale"].labels == header.labels
            )
            if repeated:
                return  # the same header printed again on a new page
            if pending is not None and not pending["options"] and not pending["lines"]:
                # Directly under its item (a table row's own answer cells).
                pending["binary"] = header
            else:
                finish_question()  # earlier items never inherit a later header
            current["binary"] = {"scale": header, "page": page}
            current["scale"] = None
            return
        scale_header = match_scale_header(line, current["scale_legend"])
        if scale_header is None and current["scale_legend"] and not current["rows"]:
            scale_header = match_legend_header(line, current["scale_legend"])
        if scale_header is not None:
            previous = current["scale"]
            if previous is not None and previous["header"].printed == scale_header.printed:
                return  # repeated header on a continuation page
            finish_question()  # earlier items never inherit a later header
            current["scale"] = {"header": scale_header, "page": page, "codes": None,
                                "fresh": True}
            current["binary"] = None
            return
        scale = current["scale"]
        if scale is not None and scale["fresh"] and scale["codes"] is None:
            printed_codes = codes_line(line, len(scale["header"].printed))
            if printed_codes:
                scale["codes"] = printed_codes
                return
        hint = match_instruction(line)
        if hint is not None and current["hint"] is None:
            current["hint"] = {"scale": hint, "page": page}
        current["legend"].update(legend_labels(line))
        if re.search(r"copyright|for researchers only|purchase only", line, re.I):
            current["warnings"].append(
                "Review copyright/licensing before reproducing this scale."
            )
        if re.search(
            r"\bif\s+yes\s+to\s+question\s+\d+", line, re.I
        ):
            current["warnings"].append(
                "A conditional instruction was detected. "
                "Its skip logic must be configured manually."
            )
        if "reverse" in line.lower() or re.search(
            r"\bitems?\s+\d+(?:\s*,\s*\d+)+\s+are", line, re.I
        ):
            current["context"].append(line)

        expected = expected_number()
        # An item of two levels was found by its list: it may be short.
        detected = _numbered(numbered_text, expected, sure=isinstance(raw, (SureItem, LevelLine)))
        if detected is None and ahead is not None:
            detected = _numbered(numbered_text, ahead)
            if detected is not None:
                leave_unread(range(expected, ahead))
        elif detected is None and (
            current["rows"] or (expected == 1 and current["pending"] is None)
        ):
            # One unreadable item must not hide every following item.
            skipped = _numbered(numbered_text, expected + 1)
            if skipped is not None and len(skipped[1].split()) >= 3:
                detected = skipped
                if expected == 1:
                    current["left_out"] = [(page, line) for line in current["before"]
                                           if not _title_line(line)]
                leave_unread([expected])
        if not detected:
            current["evidence_lines"].append((page, line))
            if scale is not None and _row_without_number(line):
                scale["taken"] = True
        if detected:
            finish_question()
            n, prompt, starred = detected
            if starred:
                current["reverse"].add(n)
            if current["scale"] is not None:
                current["scale"]["fresh"] = False
            notes = []
            if isinstance(raw, RenumberedLine):
                line = _clean(raw.printed)
                notes.append(
                    f"The item number was read as “{raw.mark}”; it was taken as {n} because it "
                    "continues the numbered sequence. Check this number on the source page."
                )
                current["flags"].setdefault(n, []).append(f"check this number: “{raw.mark}”")
            level = levels.get((page, line))
            if level is not None:
                line = _clean(level.printed)
                notes += level.notes
                if "." not in level.source_number:      # "2. Do you work?" is in no part
                    current["section"] = ""
            current["pending"] = {
                "number": n, "prompt": prompt, "page": page,
                "above": numbered_text.strip(), "unsure": False, "printed": printed[place["item"]],
                "excerpt": line[:300], "confidence": "review",
                "options": [], "notes": notes, "binary": row_scale, "lines": 0,
                "row_tokens": row_tokens,
                "source_number": level.source_number if level is not None else "",
            }
            # Inline checkbox on antiword table row.
            if "|" in raw and "[ " in raw:
                labels = re.findall(r"\[\s*\]\s*([^|]+)", raw)
                current["pending"]["options"].extend(
                    x.strip() for x in labels if x.strip()
                )
            return
        if unread:
            # Numbers are missing before the next item: a line that begins
            # like a statement is one of theirs, not the end of this one. The
            # answers under it are not part of its text.
            answer = bool(CHOICE.match(line)) or (line in recurring and starts_anew(line))
            if current["left_out"] or (starts_anew(line) and not answer):
                if not answer:
                    current["left_out"].append((page, line))
                return
        if current["pending"] is None:
            return
        current["pending"]["lines"] += 1
        answer = CHOICE.match(line)
        if not answer and not current["pending"]["options"] and begins_a_question(line) and (
                current["pending"]["row_tokens"] or current["pending"]["binary"]
                or current["pending"]["prompt"].endswith("?") or _TO_FILL_IN.search(current["pending"]["prompt"])):
            current["pending"]["closed"] = True     # what is under this line answers it
            return
        if answer and current["pending"].get("closed"):
            return
        if answer:
            written = CHOICE.match(str(raw).strip())
            current["pending"]["options"].append(Printed(
                answer.group(1).strip(), written.group(1).strip() if written else None))
            return
        if line.lstrip().startswith("|") and "[ " in line:
            labels = re.findall(r"\[\s*\]\s*([^|]+)", line)
            current["pending"]["options"].extend(
                x.strip() for x in labels if x.strip()
            )
            return
        # Conservative continuation: question is visibly wrapped and still
        # incomplete. Do not attach scoring instructions to the last item.
        # One word goes on when it ends the sentence ("week?"), or when the
        # line above it is full.
        above, room = current["pending"]["above"], current["pending"]["printed"]
        if (current["pending"]["row_tokens"] or current["pending"]["binary"]) and asks_by_itself(line):
            return                  # it has its answers, and this line has its own
        if (
            not current["pending"]["prompt"].endswith(("?", ".", "!"))
            and not _TO_FILL_IN.search(current["pending"]["prompt"])
            and (len(line.split()) >= 2
                 or line[:1].islower() and (line.endswith(("?", ".", "!")) or (
                     (room.column or line not in recurring) and _FIRST_LETTER.search(line)
                     and not _had_room(line, above, room))))
            and not line.lower().startswith((
                "score", "instructions", "the following",
                "scoring", "your score", "copyright",
            ))
            and not _reference_like(line)
            and not reverse_items_said(line)
            and (line[:1].islower() or not is_sum(line))   # "we work / kopā" goes on
        ):
            begins = _begins_something(
                line, above, room, [row.question["prompt"] for row in current["rows"][-20:]])
            if begins is None and not current["pending"]["unsure"]:
                current["pending"]["unsure"] = True
                current["pending"]["notes"].append(
                    f"The line “{line[:80]}” under this item was not taken for its text; compare "
                    "the wording with the source page.")
            if begins is not False or current["pending"]["unsure"]:
                return
            current["pending"]["above"] = line
            combined = current["pending"]["prompt"] + " " + line
            if current["pending"]["binary"] is None and not current["pending"]["row_tokens"]:
                # The answers of a table row stand beside any line of a
                # wrapped statement, often after its last one.
                (combined, current["pending"]["binary"],
                 current["pending"]["row_tokens"]) = item_text(combined)
            if len(combined) <= 300:
                current["pending"]["prompt"] = combined
            else:
                current["pending"]["notes"].append(
                    "Possible wrapped text omitted: question exceeded limit."
                )

    def flush(unread=()):
        """Read the lines since the last item; ``unread``: the numbers that
        are missing before the item that follows them."""
        while current is not None and current["buffer"]:
            page_, raw_ = current["buffer"].pop(0)
            handle(page_, raw_, unread=unread)

    def restart_split(page):
        """Index where a NEW instrument version starts in the buffer, or None.

        Numbering restarting at 1 after a heading (or a new response-scale
        header/legend, or a new page) starts a separate instrument, so the
        original and a revised version are never merged.
        """
        buffer = current["buffer"]
        last_page = current["rows"][-1].page if current["rows"] else (
            current["pending"]["page"] if current["pending"] else page)
        headings = [i for i, (_, r) in enumerate(buffer)
                    if isinstance(r, PartHeading) or _title_line(_clean(r))]
        if any(STOP.match(_clean(buffer[i][1])) or _references_heading(buffer[i][1]) or re.search(
                r"referenc|bibliograph|studies using", _clean(buffer[i][1]), re.I)
               for i in headings):
            return None  # references / scoring notes, not a new instrument
        if headings:
            return headings[-1]
        for i, (p, r) in enumerate(buffer):
            text = _clean(r)
            if (match_scale_header(text, current["scale_legend"]) or parse_legend(text)
                    or match_header(text)):
                return i
        if page != last_page:
            moved = [i for i, (p, _) in enumerate(buffer) if p == page]
            return moved[0] if moved else len(buffer)
        return None

    def before_row(number):
        """The lines before a row that arrives with its number: where numbers
        are missing between two rows, they are kept for them."""
        unread = range(expected_number(), number)
        if not 0 < len(unread) <= MAX_UNREAD:
            flush()
            return
        flush(unread)
        keep_unread(unread)

    def structured_row(page, raw: StructuredItemLine):
        """Rows of one table form are one instrument; a new table starts another."""
        nonlocal current
        if current is not None and current["group"] == raw.group:
            before_row(raw.number)
            handle(page, raw)
            return
        after = []
        if current is not None:
            buffer = current["buffer"]
            heading = _clean(raw.title)
            cut = next((i for i, (_, r) in enumerate(buffer)
                        if heading and _clean(r) == heading), None)
            if cut is None and (current["rows"] or current["pending"]):
                cut = restart_split(page)
            cut = len(buffer) if cut is None else cut
            current["buffer"], after = buffer[:cut], buffer[cut:]
            flush()
            finish_instrument()
            if after and heading and _clean(after[0][1]) == heading:
                after = after[1:]  # the heading titles the form
        references.update(page=None, title=None)  # a table row is questionnaire content
        current = begin(
            title if (title := raw.title[:75]) and not (instruments and title == title_of_all)
            else name_of_the_form(), page, group=raw.group, notes=raw.group_notes)
        for page_, raw_ in after:
            handle(page_, raw_)
        handle(page, raw)

    def next_part(title: str) -> None:
        """A form of its own begins. What explains the answers stands often
        once, before a part that has none: it is taken over."""
        nonlocal parts
        said = current
        flush()
        if said is not None and (said["rows"] or said["pending"]):
            parts += 1
        finish_instrument()
        if said is None or not (said["rows"] or preamble["lines"]):
            return
        references.update(page=None, title=None)
        preamble.update(copy.deepcopy(nothing))
        preamble["title"] = title or f"{Path(source_name).stem[:60]} — part {parts}"
        kept = ["codes", "legend", "scale_legend"]
        if not said["links"] and not said["formats"]:
            kept += ["binary", "scale", "hint"]
        preamble.update({name: copy.deepcopy(said[name]) for name in kept}, taken_over=True)

    for position, (page, raw) in enumerate(lines):
        line = _clean(raw)
        place["item"] = position
        if isinstance(raw, PartStart):
            next_part(line)
            continue
        if not line:
            continue
        if isinstance(raw, StructuredItemLine):
            structured_row(page, raw)
            continue
        title = _title(line)
        if title:
            if current is not None and current["title"] == title:
                continue
            flush()
            finish_instrument()
            references.update(page=None, title=None)  # a known instrument begins
            collection = "Self_Measures" in source_name or (
                "LONELINESS_AND_INTERPERSONAL" in source_name.upper()
            )
            current = begin(title, page, collection=collection)
            continue
        block = isinstance(raw, BlockItemLine)
        numbered_text = str(raw) if block else item_text(raw)[0]
        if current is None and block:
            current = begin(name_of_the_form(), page)
            handle(page, raw)
            continue
        if current is None:
            if _references_heading(line):
                references.update(page=page, title=None)
                continue
            if references["page"] is not None:
                # A titled form numbered from 1 after the bibliography.
                titled = references["title"] is not None and _numbered(numbered_text, 1)
                if not (titled or _resumes_questionnaire(
                        line, numbered_text, preamble["scale_legend"])):
                    if _NUMBERED_ENTRY.match(numbered_text):
                        non_item(page, line)
                    references["title"] = (line if _title_line(line) and not _reference_like(line)
                                           else None)
                    continue
                if titled:
                    preamble["lines"].append(references["title"])
                references.update(page=None, title=None)
            header = match_header(line)
            if header is not None:
                preamble["binary"] = {"scale": header, "page": page}
                preamble["table"] = len(preamble["lines"])
                continue
            legend = parse_legend(line)
            if legend:
                preamble["scale_legend"].update(legend)
            anchors = dict(NUMBER_LABEL.findall(line)) if len(NUMBER_LABEL.findall(line)) >= 2 else {}
            anchors = anchors or parse_code_legend(line)
            single = re.fullmatch(r"([0-9]|10)\s*[-–]\s*([A-Za-z][A-Za-z ]{2,25})", line)
            if (anchors or single) and preamble["taken_over"]:
                preamble.update(codes={}, taken_over=False)     # the part has its own
            if anchors or single:
                preamble["codes"].update(anchors or {single.group(1): single.group(2)})
                continue
            scale_header = match_scale_header(line, preamble["scale_legend"])
            if scale_header is None and preamble["scale_legend"]:
                scale_header = match_legend_header(line, preamble["scale_legend"])
            if scale_header is not None:
                preamble["scale"] = {"header": scale_header, "page": page,
                                     "codes": None, "fresh": True}
                preamble["table"] = len(preamble["lines"])
                continue
            if preamble["scale"] is not None and preamble["scale"]["codes"] is None:
                printed_codes = codes_line(line, len(preamble["scale"]["header"].printed))
                if printed_codes:
                    preamble["scale"]["codes"] = printed_codes
                    continue
            hint = match_instruction(line)
            if hint is not None:
                preamble["hint"] = {"scale": hint, "page": page}
            preamble["legend"].update(legend_labels(line))
            if _NUMBERED_ENTRY.match(numbered_text) and _reference_like(numbered_text):
                non_item(page, line)  # a citation never opens a candidate
                continue
            if preamble["scale"] is not None and _row_without_number(line):
                preamble["scale"]["taken"] = True
            if isinstance(raw, TableLine) and preamble["table"] is None:
                preamble["table"] = len(preamble["lines"])
            preamble["lines"].append(raw if isinstance(raw, PartHeading) else
                                     AsideLine(line) if isinstance(raw, AsideLine) else line)
            if not isinstance(raw, (AsideLine, PartHeading)) and re.match(
                    r"^\s*(?:\d{1,3}[.):]\s*.+|\d{1,3}\s{2,}.+)" if isinstance(raw, SureItem) else
                    r"^\s*(?:\d{1,3}[.):]\s+.+|\d{1,3}\s{2,}.+)", numbered_text):
                before = preamble["lines"][-2:-1]
                current = begin(name_of_the_form(), page)
                current["before"] = before
                handle(page, raw)
            continue
        if not (current["rows"] or current["pending"]):
            handle(page, raw)
            if not (current["rows"] or current["pending"]):
                current["before"] = [line]
            continue
        expected, ahead = expected_number(), None
        if block:
            # Items with printed choices continue the instrument (gaps are
            # reported); numbering restarting at 1 starts another version.
            continues = raw.item.number != 1
        elif isinstance(raw, (AsideLine, PartHeading)):
            continues = None
        else:
            continues = _numbered(numbered_text, expected) or (
                _numbered(numbered_text, expected + 1)
            )
            if expected < goes_on.get(position, 0) <= expected + MAX_UNREAD:
                ahead = goes_on[position]
                continues = _numbered(numbered_text, ahead)
        restart = None
        if block and not continues:
            restart = restart_split(page)
            if restart is None:
                restart = len(current["buffer"])
        elif not continues and not isinstance(raw, AsideLine) and expected > 3 and _numbered(numbered_text, 1) and not _reference_like(line):
            restart = restart_split(page)
        if restart is not None:
            buffer = current["buffer"]
            before, after = buffer[:restart], buffer[restart:]
            heading = _clean(after[0][1]) if after and _title_line(_clean(after[0][1])) else None
            current["buffer"] = before
            flush()
            finish_instrument()
            parts += 1
            if heading:
                references.update(page=None, title=None)  # a new titled form
            current = begin(heading[:75] if heading else
                            f"{Path(source_name).stem[:60]} — part {parts}", page)
            for page_, raw_ in (after[1:] if heading else after):
                handle(page_, raw_)
            handle(page, raw)
            continue
        if continues:
            if block:
                before_row(raw.item.number)
            else:
                flush(range(expected, continues[0]))
            handle(page, raw, ahead=ahead)
        else:
            current["buffer"].append((page, raw))
    if stated and not instruments and current is not None and (
        current["rows"] or current["pending"]
    ):
        # The document says how many items there are, and the last ones are not
        # among them: what follows may be theirs.
        last = range(expected_number(), stated + 1)
        if 0 < len(last) <= MAX_UNREAD:
            flush(last)
            keep_unread(last)
    flush()
    finish_instrument()

    plain = _plain_questions(lines, instruments, set(non_items), ocr_pages)
    if not instruments and (form := _form_of_plain(plain, source_name, lines)) is not None:
        instruments, plain = [form], ()
    expected = stated
    language = _ocr_language_hint(text for _, text in lines)
    if non_items:
        pages = ", ".join(str(p) for p in sorted({p for p, _ in non_items}))
        document_notes.append(
            f"Non-item material: {len(non_items)} numbered line(s) on page(s) {pages} "
            "look like bibliography references, not questions, and were not imported."
        )
    if not instruments:
        if non_items:
            reason = (
                f"No numbered questions found: the {len(non_items)} numbered lines look like "
                "references (a bibliography), not questionnaire items."
                if len(non_items) > 1 else
                "No numbered questions found: the numbered line looks like a reference "
                "(a bibliography entry), not a questionnaire item."
            )
            if image_pages:
                reason += (" Image-backed page(s) " + ", ".join(map(str, image_pages))
                           + " may hold the questionnaire; read them with local OCR.")
        else:
            reason = ("No numbered questions found in selectable text. "
                      "Image-only forms need OCR and manual review.")
        raise NoQuestionsFound(reason, non_items=non_items, expected_count=expected,
                               image_pages=image_pages, ocr_language=language)

    if len(instruments) > 1:
        document_notes.append(
            f"Found {len(instruments)} different candidate instruments. "
            "Select ONE instrument/version; never merge them automatically."
        )
    lines = [(page, levels.get((page, _clean(raw)), raw)) for page, raw in lines]
    asides = _left_over(lines, instruments, non_items)
    _explains_answers.cache_clear()                 # nothing of the document is kept
    if asides:
        pages = ", ".join(str(p) for p in sorted({p for p, *_ in asides}))
        document_notes.append(f"{len(asides)} line(s) that look like items are in no form (page(s) "
                              f"{pages}); check them against the source.")
    document_notes.append(count_statement(instruments, expected))
    return ScientificDocumentReview(
        source_name, tuple(instruments), tuple(document_notes),
        page_count, image_pages, non_items=tuple(non_items),
        asides=tuple((page, line) for page, line, _ in asides),
        asides_after=tuple(form for *_, form in asides), plain=plain,
        expected_count=expected, ocr_language=language, choice_layout=choice_layout,
        title=title_of_the_whole(
            title_of_all, (raw for _, raw in lines), numbered, instruments[0].title,
            [form.title for form in instruments[1:]
             if not named_by_its_file(form.title, source_name)]) if len(instruments) > 1 else
        title_of_all,
    )


def count_statement(instruments, expected: int | None) -> str:
    """What was found next to what the document states (counts only).

    Candidate items are proposals for review, not verified questions; the
    stated count comes from the document's own text (never the file name).
    """
    sizes = [len(instrument.questions) for instrument in instruments]
    if len(sizes) == 1:
        found = f"{sizes[0]} candidate item{'' if sizes[0] == 1 else 's'}"
    else:
        found = (f"{sum(sizes)} candidate items in {len(sizes)} instruments ("
                 + ", ".join(map(str, sizes)) + ")")
    if expected is None:
        return (f"Found {found}. The document text states no item count, so the "
                "count cannot be checked against it; compare the list with the source.")
    if expected in sizes:
        return f"Found {found}; the document text states {expected} items."
    return (f"Found {found}, but the document text states {expected} items; compare "
            "the list with the source before importing.")


def linked_questions(candidate: InstrumentCandidate, scheme_id: str) -> list[int]:
    """Indices of questions currently linked to a shared scale."""
    return [i for i, row in enumerate(candidate.questions) if row.scheme_id == scheme_id]


def unconfirmed_schemes(candidate: InstrumentCandidate) -> list[ResponseScheme]:
    return [
        s for s in candidate.schemes
        if linked_questions(candidate, s.id) and not s.structure_confirmed
    ]


def scheme_banner(candidate: InstrumentCandidate) -> str | None:
    """Blocking message for unverified shared scales, or None."""
    pending = unconfirmed_schemes(candidate)
    if not pending:
        return None
    parts = []
    for scheme in pending:
        count = len(linked_questions(candidate, scheme.id))
        labels = " / ".join(scheme.labels) if not scheme.label_problems() else "labels missing"
        parts.append(f"{count} questions use an unverified {scheme.size}-choice scale ({labels})")
    return "; ".join(parts) + ". Review and confirm the response scale before importing."


LATE_START = ("Candidate sequence does not begin at item 1. "
              "It may be incomplete; verify the source.")


def not_recognized(number: int) -> str:
    """The warning about one item whose number could not be read."""
    return f"Item {number} was not recognized; check the source page."


def missing_warning(rows, missing) -> str:
    """The warning that names every number missing from the sequence, as the
    source has it."""
    numbers = [row.number for row in rows]
    if any(row.source_number for row in rows):
        return ("Item number(s) " + ", ".join(missing_name(rows, n) for n in missing)
                + " missing from the numbers of the source; check the source page.")
    return ("Item number(s) " + ", ".join(map(str, missing))
            + f" missing from the numbered sequence {min(numbers)}–"
            f"{max([*numbers, *missing])}; check the source page.")


def missing_items_banner(candidate: InstrumentCandidate) -> str | None:
    """Blocking message for item numbers missing from the sequence, or None."""
    evidence = candidate.evidence
    if not evidence.missing_items or evidence.missing_acknowledged:
        return None
    numbers = [row.number for row in candidate.questions]
    last = max([*numbers, *evidence.missing_items]) if numbers else max(evidence.missing_items)
    first = min([*numbers, *evidence.missing_items])
    missing = ", ".join(missing_name(candidate.questions, n) for n in evidence.missing_items)
    sequence = "the numbers of the source" if any(row.source_number for row in candidate.questions) \
        else f"the numbered sequence {first}–{last}"
    return (
        f"Item {missing} {'is' if len(evidence.missing_items) == 1 else 'are'} missing "
        f"from {sequence}. Check the source page, add the "
        "item(s) or confirm that the source omits them before importing."
    )


def review_banner(candidate: InstrumentCandidate) -> str | None:
    """Every blocking review message of a candidate (scale, then sequence)."""
    parts = [text for text in (scheme_banner(candidate), missing_items_banner(candidate)) if text]
    return " ".join(parts) or None


def acknowledge_missing_items(candidate: InstrumentCandidate) -> InstrumentCandidate:
    """Researcher decision: the reported item numbers are absent in the source."""
    if not candidate.evidence.missing_items:
        raise ValueError("No item numbers are missing from this candidate.")
    return replace(candidate, evidence=replace(candidate.evidence, missing_acknowledged=True))


def approve_scoring_evidence(
    candidate: InstrumentCandidate, group_ids=None, *, ocr_checked: bool = False,
) -> InstrumentCandidate:
    """Mark documented scoring groups as checked by the researcher.

    Approval is review metadata for a later scoring step: it NEVER changes a
    question, a code or a reverse key, and :func:`reviewed_draft` ignores it.
    Every listed item must already be on a shared scale whose numeric codes
    were confirmed; OCR-only evidence additionally needs ``ocr_checked``.
    """
    evidence = candidate.evidence
    if not evidence.scoring_groups:
        raise ValueError("This candidate has no documented scoring groups.")
    wanted = set(group_ids) if group_ids is not None else {g.id for g in evidence.scoring_groups}
    unknown = wanted - {g.id for g in evidence.scoring_groups}
    if unknown:
        raise KeyError("Unknown scoring group: " + ", ".join(sorted(unknown)))
    confirmed = {
        row.number for row in candidate.questions
        if row.scheme_id and any(s.id == row.scheme_id and s.codes_confirmed
                                 for s in candidate.schemes)
    }
    groups = []
    for group in evidence.scoring_groups:
        if group.id in wanted:
            if group.ocr_only and not ocr_checked:
                raise ValueError(f"Scoring group “{group.name}” was read by OCR only; "
                                 "compare it with the source page first.")
            missing = [n for n in group.items if n not in confirmed]
            if missing:
                raise ValueError(
                    f"Confirm the numeric codes of the shared scale before approving "
                    f"“{group.name}” (item(s) {', '.join(map(str, missing[:10]))} not confirmed)."
                )
            group = replace(group, approved=True)
        groups.append(group)
    return replace(candidate, evidence=replace(evidence, scoring_groups=tuple(groups)))


def reviewed_draft(
    candidate: InstrumentCandidate, *,
    accept_numeric: bool = False,
    accept_reverse: bool = False,
) -> list[dict]:
    """Only apply a scoring proposal with explicit confirmation.

    Items on a shared response scale (``Candidate.scheme_id``) follow THAT
    scale's separate confirmations; an unconfirmed scale blocks the draft
    instead of silently producing free-text questions, and so do item numbers
    missing from the sequence until they are added or acknowledged.
    ``accept_numeric``/``accept_reverse`` apply to the remaining items with
    a parsed text codebook. Documented scoring groups are never applied.
    """
    if accept_reverse and not accept_numeric:
        raise ValueError(
            "Confirm numeric response codes before applying reverse keys."
        )
    banner = scheme_banner(candidate)
    if banner:
        raise ValueError(banner)
    missing = missing_items_banner(candidate)
    if missing:
        raise ValueError(missing)
    return draft_questions(candidate, accept_numeric=accept_numeric,
                           accept_reverse=accept_reverse)


def draft_questions(
    candidate: InstrumentCandidate, *,
    accept_numeric: bool = False,
    accept_reverse: bool = False,
) -> list[dict]:
    """The validated draft WITHOUT the review gates of :func:`reviewed_draft`.

    Used to check a partial review (one confirmed scale of several, a
    sequence that still has a gap). Unconfirmed scales keep their proposal.
    """
    from copy import deepcopy
    schemes = {s.id: s for s in candidate.schemes}
    reversed_numbers = set(candidate.scoring.reverse_numbers)
    raw = []
    for row in candidate.questions:
        q = deepcopy(row.question)
        scheme = schemes.get(row.scheme_id) if row.scheme_id else None
        if scheme is not None and not scheme.structure_confirmed:
            raw.append(q)
            continue
        if scheme is not None:
            for name in ("options", "value_labels", "scale_id"):
                q.pop(name, None)
            labels = [label.strip() for label in scheme.labels]
            if scheme.codes_confirmed:
                q["kind"] = "rating_scale"
                q["value_labels"] = dict(zip(scheme.codes, labels))
                q["scale_id"] = f"import_{scheme.id}"
                q["reverse_scored"] = bool(
                    scheme.reverse_confirmed and row.number in scheme.reverse_items
                )
            else:
                q["kind"] = "single_choice"
                q["options"] = labels
                q["reverse_scored"] = False
        elif q["kind"] == "rating_scale" and not accept_numeric:
            q["kind"] = "single_choice"
            q["options"] = [
                f"{code}: {label}"
                for code, label in candidate.scoring.code_labels
            ]
            q.pop("value_labels", None)
            q.pop("scale_id", None)
            q["reverse_scored"] = False
        elif q["kind"] == "rating_scale" and accept_reverse:
            q["reverse_scored"] = row.number in reversed_numbers
        raw.append(q)
    return validate_questions(raw)
