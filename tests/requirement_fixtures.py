"""Guides written for the tests of own requirement profiles (docs D54): no
text of a university is in them. The same call gives the same bytes."""

from __future__ import annotations

from io import BytesIO
import textwrap

STYLE = {"pdf.fonttype": 42, "font.family": "DejaVu Sans", "text.parse_math": False}


def _figure(lines, title_first: bool, width: int):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.figure import Figure

    figure, y = Figure(figsize=(8.27, 11.69)), 0.93
    for number, line in enumerate(lines):
        head = title_first and not number or line.startswith("# ")
        for part in textwrap.wrap(line.removeprefix("# "), width) or [""]:
            figure.text(0.1, y, part, fontsize=15 if head else 11)
            y -= 0.022
        y -= 0.012
    return figure


def pdf(pages, *, width: int = 82) -> bytes:
    """A PDF with a text layer: ``pages`` are lists of paragraphs, one that
    begins with ``# `` is a heading, the first of all is the title."""
    import matplotlib
    from matplotlib.backends.backend_pdf import PdfPages

    stream = BytesIO()
    with matplotlib.rc_context(STYLE), PdfPages(stream, metadata={"CreationDate": None}) as out:
        for number, lines in enumerate(pages):
            out.savefig(_figure(lines, not number, width))
    return stream.getvalue()


def scan(pages, *, width: int = 82, dpi: int = 200) -> bytes:
    """The same pages as pictures: nothing in the file is text."""
    import matplotlib
    from PIL import Image

    pictures = []
    with matplotlib.rc_context(STYLE):
        for number, lines in enumerate(pages):
            stream = BytesIO()
            _figure(lines, not number, width).savefig(stream, format="png", dpi=dpi)
            pictures.append(Image.open(stream).convert("RGB"))
    stream = BytesIO()
    pictures[0].save(stream, "PDF", resolution=dpi, save_all=True, append_images=pictures[1:])
    return stream.getvalue()


def docx(paragraphs, table=()) -> bytes:
    """A Word file: (text, style or None) of every paragraph, then a table."""
    from docx import Document

    document = Document()
    for text, style in paragraphs:
        document.add_paragraph(text, style=style)
    if table:
        cells = document.add_table(rows=len(table), cols=len(table[0]))
        for row, values in enumerate(table):
            for column, value in enumerate(values):
                cells.cell(row, column).text = value
    stream = BytesIO()
    document.save(stream)
    return stream.getvalue()
