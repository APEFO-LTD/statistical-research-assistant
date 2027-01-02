"""Where a sentence stands on a page of its document (docs D54).

The text of a rule came from one reader (``research_library``), the boxes of
the words on a page come from another (``visual_survey_review``: PDFium for a
text layer, the local OCR for a picture), so the sentence is looked for by its
letters and digits alone. What is not found is not marked; the page is shown
all the same.
"""

from __future__ import annotations

from requirement_reading import fold

Box = tuple[float, float, float, float]         # shares of the page: left, top, right, bottom
_PIECE, _STEP = 12, 3                           # letters of a sentence that are looked for on their own


def _bare(text: str) -> str:
    return "".join(char for char in fold(text) if char.isalnum())


def lines_of(words, sentence: str) -> list[Box]:
    """A box for every line of the sentence. ``words`` are those of the page
    in reading order, with ``text``, ``box`` and ``line_id``."""
    words, target = list(words), _bare(sentence)
    if len(target) < 4:
        return []
    letters, owner = [], []
    for place, word in enumerate(words):
        bare = _bare(word.text)
        letters.append(bare)
        owner += [place] * len(bare)
    begin, end = _found("".join(letters), target)
    lines: dict[str, list[float]] = {}
    for place in sorted({owner[at] for at in range(begin, min(end, len(owner)))}):
        left, top, right, bottom = words[place].box
        line = lines.setdefault(words[place].line_id, [left, top, right, bottom])
        line[:] = min(line[0], left), min(line[1], top), max(line[2], right), max(line[3], bottom)
    return [tuple(line) for line in lines.values()]


def _found(page: str, target: str) -> tuple[int, int]:
    """From where to where the sentence stands in the letters of the page. A
    mark that the readers see differently, a note or the edge of the page can
    stand in between: then the pieces of it that are there, as long as they
    keep their order and their distance."""
    if (whole := page.find(target)) >= 0:
        return whole, whole + len(target)
    pieces = [(page.find(target[at:at + _PIECE]), at) for at in range(0, max(1, len(target) - _PIECE + 1), _STEP)]
    pieces = [(place, at) for place, at in pieces if place >= 0]
    if not pieces:
        return 0, 0
    shifts = sorted(place - at for place, at in pieces)
    usual, apart = shifts[len(shifts) // 2], max(_PIECE, len(target) // 3)
    kept = [place for place, at in pieces if abs(place - at - usual) <= apart]
    return min(kept), max(kept) + _PIECE


def words_on(data: bytes, page: int, ocr_language: str = "", cancel=None) -> tuple:
    """The words of a PDF page with their boxes: from its text layer, or, for
    a page that was read by OCR, from the local OCR again (some seconds). An
    empty tuple when there are none."""
    import visual_survey_review as visual

    try:
        if not ocr_language:
            if page > visual.MAX_PAGES:         # as far as a questionnaire goes
                data, page = _alone(data, page), 1
            return visual.pdf_text_layer_page(data, page).words
        from research_library import render_pdf_page

        png, dpi = render_pdf_page(data, page, scale=2.0, max_width=1800)
        return visual.recognize_page_layout(png, ocr_language, page_number=page, dpi=dpi,
                                            cancel=cancel).words
    except Exception:           # the page is shown without a mark
        return ()


def _alone(data: bytes, page: int) -> bytes:
    """One page of a long document as a document of its own."""
    from io import BytesIO

    import pypdfium2 as pdfium

    whole, single = pdfium.PdfDocument(data), pdfium.PdfDocument.new()
    try:
        single.import_pages(whole, [page - 1])
        out = BytesIO()
        single.save(out)
        return out.getvalue()
    finally:
        single.close()
        whole.close()
