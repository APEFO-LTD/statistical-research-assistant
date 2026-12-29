"""Editable, locally produced APA 7-inspired statistical report in Word.

Only a previously computed analysis snapshot is used. Numerical result tables,
headings, interpretation, citations and figure captions are editable Word text;
the plotted chart is an embedded image, replaceable but not vector-editable.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
import textwrap
from typing import TYPE_CHECKING

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu, Inches, Mm, Pt, RGBColor
from PIL import Image

from apa_figures import default_section_figure_note, without_caption
from interpretation_wizard import (
    AnalysisEvidence, evidence_table, interpretation_summary, source_references,
)
from figure_page import WIDTH, Page, parts, size_of, smallest_letters
from output_workspace import PNG_SIGNATURE
from report_layout import APA7, BELOW, JUSTIFY, SIDES, ReportLayout

if TYPE_CHECKING:
    from result_language import Wording

SPELLING = {"lv": "lv-LV", "ru": "ru-RU"}       # what Word calls the languages


def set_language(document: Document, language: str) -> None:
    """Tell Word the language of the document, so that it does not underline
    every Latvian or Russian word as a spelling mistake (docs D36)."""
    if language in SPELLING:
        for mark in document.styles.element.iter(qn("w:lang")):
            mark.set(qn("w:val"), SPELLING[language])


def _style(document: Document, layout: ReportLayout = APA7):
    section = document.sections[0]
    # Stage 37.0b (review D9): A4, the paper size of the researchers this
    # program is made for; the margins are APA's 1 inch unless the researcher
    # has chosen others (D37).
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    for side in SIDES:
        setattr(section, f"{side}_margin", Emu(round(getattr(layout, side) * Mm(1))))
    # The running head and the page number stand in the middle of their margin,
    # as with APA's inch; Word's half inch would push them into the text.
    section.header_distance = min(Mm(12.7), Emu(section.top_margin // 2))
    section.footer_distance = min(Mm(12.7), Emu(section.bottom_margin // 2))

    normal = document.styles["Normal"]
    normal.font.name = layout.font
    normal.font.size = Pt(layout.size)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = layout.spacing
    normal.paragraph_format.space_after = Pt(0)

    for style_name in ("Title", "Heading 1", "Heading 2"):
        style = document.styles[style_name]
        style.font.name = layout.font
        style.font.size = Pt(layout.size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.line_spacing = layout.spacing
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(2)
        style.paragraph_format.keep_with_next = True
    # Word's own Title has a coloured line under it; a thesis has none.
    line = document.styles["Title"].element.pPr.find(qn("w:pBdr"))
    if line is not None:
        document.styles["Title"].element.pPr.remove(line)
    # APA level 3: flush left, bold italic (every result title of a report).
    third = document.styles["Heading 3"]
    third.font.name = layout.font
    third.font.size = Pt(layout.size)
    third.font.bold = True
    third.font.italic = True
    third.font.color.rgb = RGBColor(0, 0, 0)
    third.paragraph_format.line_spacing = layout.spacing
    third.paragraph_format.space_before = Pt(6)
    third.paragraph_format.space_after = Pt(2)
    third.paragraph_format.keep_with_next = True
    # Review R5: the theme font attributes take precedence over w:ascii and
    # w:hAnsi in Word, so the headings would show the theme's Calibri.
    for style_name in ("Title", "Heading 1", "Heading 2", "Heading 3"):
        fonts = document.styles[style_name].element.rPr.find(qn("w:rFonts"))
        if fonts is not None:
            for attribute in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                fonts.attrib.pop(qn(attribute), None)
            fonts.set(qn("w:cs"), layout.font)


def running_text(document: Document, layout: ReportLayout) -> None:
    """The alignment and the first line the researcher chose, on the running
    text of a finished document (docs D54). Heads, captions, notes under a
    table, pictures and cells keep their own; APA's layout changes nothing."""
    if layout.align != JUSTIFY and not layout.indent:
        return
    for paragraph in document.paragraphs:
        form = paragraph.paragraph_format
        if paragraph.style.name not in ("Normal", "List Bullet") or form.keep_with_next or \
                paragraph.alignment is not None or paragraph._p.xpath(".//w:drawing"):
            continue
        if layout.align == JUSTIFY:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if layout.indent and paragraph.style.name == "Normal" and form.line_spacing != 1 and \
                form.first_line_indent is None and paragraph.text.strip():
            form.first_line_indent = Mm(layout.indent)
    compat = document.settings.element.find(qn("w:compat"))
    if layout.align == JUSTIFY and compat is not None:
        # Word also stretches a line that ends in a line break, unless told
        # otherwise; the results have such lines.
        compat.insert(0, OxmlElement("w:doNotExpandShiftReturn"))


def _table_borders(table):
    """Use APA-style horizontal rules, no grid/vertical cell borders."""
    tbl_pr = table._tbl.tblPr
    existing = tbl_pr.find(qn("w:tblBorders"))
    if existing is not None:
        tbl_pr.remove(existing)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "bottom"):
        element = OxmlElement("w:" + edge)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "8")
        borders.append(element)
    for edge in ("left", "right", "insideV", "insideH"):
        element = OxmlElement("w:" + edge)
        element.set(qn("w:val"), "nil")
        borders.append(element)
    tbl_pr.append(borders)

    for cell in table.rows[0].cells:
        properties = cell._tc.get_or_add_tcPr()
        previous = properties.find(qn("w:tcBorders"))
        if previous is not None:
            properties.remove(previous)
        cell_borders = OxmlElement("w:tcBorders")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "5")
        cell_borders.append(bottom)
        properties.append(cell_borders)


def _title(document, label: str, heading: str, *, apart: bool = False):
    """The number of a table or a figure and its title above it, as in APA 7;
    ``apart`` from the last line of a table before it."""
    number = document.add_paragraph()
    if apart:
        number.paragraph_format.space_before = Pt(10)
    number.paragraph_format.keep_with_next = True
    number.add_run(label).bold = True
    title = document.add_paragraph()
    title.paragraph_format.keep_with_next = True
    title.add_run(heading).italic = True


def _note(document, text: str, label: str = "Note.", *, single: bool = False):
    """Accept both plain note text and one that has its label already. The
    note of a table may stand as close as the table (``single``)."""
    body = text.strip()
    for known in {"Note.", label}:
        if body.lower().startswith(known.lower()):
            body = body[len(known):].strip()
    paragraph = document.add_paragraph()
    if single:
        paragraph.paragraph_format.line_spacing = 1
        paragraph.paragraph_format.space_before = Pt(3)
    paragraph.add_run(label).italic = True
    if body:
        paragraph.add_run(" " + body)


CAPTION_ROOM = 1.3         # inches a figure leaves on its page for its number and title
NOTE_LINE = 0.2            # inches; a line of the note under it, 12 points and single spaced


def figure_room(layout: ReportLayout = APA7) -> Page:
    """The room for a figure on a page with these margins (docs D39)."""
    return Page(width=min(WIDTH, layout.text_width),
                height=(297 - layout.top - layout.bottom) / 25.4 - CAPTION_ROOM, line=NOTE_LINE)


def letters_in(picture: bytes, layout: ReportLayout = APA7) -> float:
    """The size in points that the smallest letters of a figure have on such a
    page, or 0 for a figure that was drawn for a screen."""
    size, letters = size_of(picture), smallest_letters(picture)
    return round(letters * min(1.0, layout.text_width / size[0]), 1) if size and letters else 0.0


def place_figure(document, picture: BytesIO, layout: ReportLayout, *, label: str, title: str,
                 note: str = "", note_label: str = "Note.", width: float = WIDTH,
                 height: float | None = None, apart: bool = False,
                 centred: bool = False, continued: str = "") -> None:
    """A figure with its number, title and note where the layout has them.

    Above the figure they are APA's: the number in bold, the title in italics
    under it. Below it they are one centred line in bold, ``1. attēls. Title``,
    as the guides of LU, RTU and DU show it. The title never comes on another
    page than its figure, and a figure is no wider and no taller than the page
    has room for: one of a scale of 40 items ran out of it (D37).

    A figure drawn for the page stands in its own size, so that its letters are
    as large as they were drawn (D39). One with more rows of panels than a page
    has room for goes on over the page, under the name ``continued``."""
    section = document.sections[-1]
    wide = (section.page_width - section.left_margin - section.right_margin) / Inches(1)
    high = (section.page_height - section.top_margin - section.bottom_margin) / Inches(1)
    high = min(height or high, high - CAPTION_ROOM)
    below = layout.figure_title == BELOW
    pieces, drawn = [picture.getvalue()], size_of(picture.getvalue())
    if drawn:
        width = drawn[0]
        if drawn[1] > high and continued:
            pieces = parts(pieces[0], high)
    for number, piece in enumerate(pieces):
        with Image.open(BytesIO(piece)) as image:
            shape = image.height / image.width
        if number and not below:
            line = document.add_paragraph()
            line.paragraph_format.keep_with_next = True
            line.add_run(continued).bold = True
        elif not below:
            _title(document, label, title, apart=apart)
        figure = document.add_paragraph()
        figure.paragraph_format.line_spacing = 1        # of a line of text, not of a picture
        figure.add_run().add_picture(BytesIO(piece),
                                     width=Inches(min(width, wide, high / shape)))
        figure.paragraph_format.keep_with_next = below or (
            piece is pieces[-1] and bool(note.strip()))
        if centred or below:
            figure.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if below:
            if apart:
                figure.paragraph_format.space_before = Pt(10)
            line = document.add_paragraph()
            line.alignment = WD_ALIGN_PARAGRAPH.CENTER
            line.paragraph_format.space_before = Pt(6)
            line.paragraph_format.keep_with_next = piece is pieces[-1] and bool(note.strip())
            line.add_run(continued if number else f"{label}. {title}").bold = True
    if note.strip():
        _note(document, note, note_label, single=True)


def _figure_body(image: bytes, section: str) -> BytesIO:
    if not isinstance(image, bytes) or not image.startswith(PNG_SIGNATURE):
        raise ValueError("Report chart must be a valid PNG.")
    if len(image) > 25_000_000:
        raise ValueError("Chart exceeds the 25 MB report limit.")
    if size_of(image):
        return BytesIO(image)               # drawn for a page: it has no caption of its own
    with Image.open(BytesIO(image)) as opened:
        if opened.width * opened.height > 24_000_000:
            raise ValueError("Chart is too large.")
        graphic = opened.convert("RGB").copy()
    # The Word heading and note take the place of the chart's own caption, so
    # they can be edited and renumbered.
    graphic = without_caption(graphic, section)
    output = BytesIO()
    graphic.save(output, format="PNG")
    output.seek(0)
    return output


def build_apa_docx(
    evidence: AnalysisEvidence,
    *,
    reviewed: set[str] | tuple[str, ...] = (),
    researcher_notes: str = "",
    study_title: str = "",
    figure_title: str = "",
    figure_note: str = "",
    include_original_report: bool = True,
    figure_number: int = 1,
    figure_section: str = "",
    words: "Wording | None" = None,
    page_layout: ReportLayout = APA7,
) -> Document:
    """Create a reviewable Word document, not a claimed journal-ready manuscript.

    ``figure_number`` is the number the researcher gave the figure (the
    Results page's field, 1–999), printed above it (SAI Phase 1, audit N9);
    ``figure_section`` the key of the method that drew it (``without_caption``).
    ``words`` gives the document another language and notation (docs D36): what
    the program writes follows it; the study title and the researcher's own
    interpretation stay as they are, and so do the figure's title and note,
    which the page gives in that language already. ``page_layout`` are the
    margins, the spacing and the place of the figure's title (docs D37)."""
    if not isinstance(evidence, AnalysisEvidence):
        raise ValueError("A calculated analysis snapshot is required.")
    if isinstance(figure_number, bool) or not isinstance(figure_number, int) \
            or not 1 <= figure_number <= 999:
        raise ValueError("Figure number must be a whole number from 1 to 999.")
    if len(researcher_notes) > 10_000:
        raise ValueError("Researcher interpretation is too long (limit: 10,000 characters).")
    if len(study_title) > 250 or len(figure_title) > 250 or len(figure_note) > 1000:
        raise ValueError("Report titles or figure note are too long.")
    say = words or str
    cell = words.cell if words else str
    document = Document()
    _style(document, page_layout)
    set_language(document, getattr(words, "language", "en"))
    document.core_properties.title = study_title.strip() or say(evidence.title)
    document.core_properties.subject = say("Draft statistical analysis / APA 7-style")
    document.core_properties.author = ""
    document.core_properties.keywords = say("research statistics; working draft")

    title_paragraph = document.add_paragraph(style="Title")
    title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_paragraph.add_run(study_title.strip() or say("Statistical Analysis Report"))
    document.add_paragraph(say(
        "Editable APA 7-style research draft · Verify statistical assumptions "
        "and journal-specific requirements before submission."
    ))
    document.add_heading(say("Method and research design"), level=1)
    document.add_paragraph(say(f"Selected analysis: {evidence.method}."))
    document.add_paragraph(say(evidence.rationale))

    document.add_heading(say("Assumption and data-quality review"), level=1)
    reviewed_set = set(reviewed) & set(evidence.assumptions)
    for assumption in evidence.assumptions:
        mark = "Reviewed by researcher" if assumption in reviewed_set else "Not reviewed"
        document.add_paragraph(say(f"{mark}: {assumption}"))
    document.add_paragraph(say(
        "A checked item records that it was reviewed; it does not establish "
        "that the assumption is satisfied. Retain the underlying diagnostics."
    ))
    if evidence.warnings:
        document.add_heading(say("Warnings and limitations"), level=2)
        for warning in evidence.warnings:
            document.add_paragraph(say(warning))
    document.add_paragraph(say(evidence.limitation))

    document.add_heading(say("Results"), level=1)
    document.add_paragraph(
        interpretation_summary(evidence, reviewed_set, words=words)
    )
    _title(document, say("Table 1"), say("Verified Statistics From the Current Analysis"))
    # In Latvian and Russian the first head is the report's word for it; there
    # "Statistic" is the value of a test.
    first = "Statistic" if words is None or words.language == "en" else "Parameter"
    heads, rows = evidence_table(evidence.rows, first)
    table = document.add_table(rows=1, cols=len(heads))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for place, label in zip(table.rows[0].cells, heads):
        place.text = say(label)
        for para in place.paragraphs:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.line_spacing = 1
    for parameter, estimate, interval, *ps in rows:
        cells = table.add_row().cells
        for place, value in zip(
            cells, (say(parameter), *map(cell, (estimate, interval,
                                                *(p.removeprefix("= ") for p in ps))))
        ):
            place.text = value
            place.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for para in place.paragraphs:
                para.paragraph_format.line_spacing = 1
                if place is not cells[0]:
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _table_borders(table)
    _note(document, say(
        "N and individual estimates are taken from the completed calculation "
        "object; 'Not calculated' means the quantity was not provided. "
        "Confidence intervals refer only to their labeled estimate, and "
        "a researcher's assumption review is not a model-fit test."), say("Note."))

    if evidence.figure_png is not None:
        document.add_heading(say("Figure"), level=1)
        place_figure(document, _figure_body(evidence.figure_png, figure_section or evidence.section),
                     page_layout, label=say(f"Figure {figure_number}"),
                     title=figure_title.strip() or say(evidence.title),
                     note=figure_note.strip() or
                     say(default_section_figure_note(evidence.section)), note_label=say("Note."),
                     width=6.25, height=6.8, centred=True)

    document.add_heading(say("Researcher interpretation"), level=1)
    if researcher_notes.strip():
        for line in researcher_notes.strip().splitlines():
            document.add_paragraph(line)
    else:
        document.add_paragraph(say(
            "[Write the substantive conclusion in the context of the "
            "hypothesis, design, effect size, uncertainty, and limitations.]"
        ))

    document.add_heading(say("References"), level=1)
    for source in source_references(evidence.section):
        paragraph = document.add_paragraph(source)
        paragraph.paragraph_format.left_indent = Inches(.5)
        paragraph.paragraph_format.first_line_indent = Inches(-.5)

    if include_original_report:
        document.add_heading(say("Appendix: Original calculation output"), level=1)
        document.add_paragraph(say(
            "The following is the original application output, retained "
            "without editing or additional numerical interpretation."
        ))
        for line in say(evidence.source_report).splitlines():
            if line.strip():
                document.add_paragraph(line)

    running_text(document, page_layout)
    return document


def save_apa_docx(
    path: str | Path, evidence: AnalysisEvidence, *,
    reviewed: set[str] | tuple[str, ...] = (),
    researcher_notes: str = "",
    study_title: str = "",
    figure_title: str = "",
    figure_note: str = "",
    include_original_report: bool = True,
    figure_number: int = 1,
    figure_section: str = "",
    words: "Wording | None" = None,
    page_layout: ReportLayout = APA7,
) -> Path:
    """Write only to a user-chosen local .docx destination."""
    destination = Path(path).expanduser()
    if destination.suffix.lower() != ".docx":
        raise ValueError("Choose a .docx destination.")
    if not destination.parent.is_dir():
        raise FileNotFoundError("Destination folder does not exist.")
    document = build_apa_docx(
        evidence, reviewed=reviewed, researcher_notes=researcher_notes,
        study_title=study_title, figure_title=figure_title,
        figure_note=figure_note, include_original_report=include_original_report,
        figure_number=figure_number, figure_section=figure_section, words=words,
        page_layout=page_layout,
    )
    document.save(destination)
    return destination
