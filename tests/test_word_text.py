"""The text of a Word document as Word prints it (docs D53): the numbers of
its lists, boxes that are symbols or form controls, text in content controls
and tracked insertions. The expected numbers are those that LibreOffice
prints for the same lists."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import docx  # noqa: E402
from docx.oxml import OxmlElement, parse_xml  # noqa: E402
from docx.oxml.ns import nsdecls, qn  # noqa: E402

from import_session import ImportSession  # noqa: E402
from word_text import WordText  # noqa: E402

W14 = 'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"'


def lists(document, *abstracts, nums) -> None:
    """The numbering of a document: ``abstracts`` are the levels
    ``(format, text, start)`` of each list, ``nums`` is
    ``(list, {level: start again})``."""
    root = document.part.numbering_part.element
    for child in list(root):
        root.remove(child)
    for k, levels in enumerate(abstracts):
        rows = "".join(
            f'<w:lvl w:ilvl="{i}"><w:start w:val="{start}"/><w:numFmt w:val="{form}"/>'
            f'<w:lvlText w:val="{text}"/>' + (
                '<w:rPr><w:rFonts w:ascii="Wingdings" w:hAnsi="Wingdings"/></w:rPr>'
                if form == "bullet" and text != "•" else "") + "</w:lvl>"
            for i, (form, text, start) in enumerate(levels))
        root.append(parse_xml(f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{k}">{rows}</w:abstractNum>'))
    for k, (abstract, again) in enumerate(nums, 1):
        rows = "".join(f'<w:lvlOverride w:ilvl="{level}"><w:startOverride w:val="{start}"/></w:lvlOverride>'
                       for level, start in again.items())
        root.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="{k}"><w:abstractNumId w:val="{abstract}"/>'
                              f"{rows}</w:num>"))


def listed(paragraph, num: int, level: int = 0):
    paragraph._p.get_or_add_pPr().append(parse_xml(
        f'<w:numPr {nsdecls("w")}><w:ilvl w:val="{level}"/><w:numId w:val="{num}"/></w:numPr>'))
    return paragraph


def symbol(paragraph, char: str = "F0A8", font: str = "Wingdings") -> None:
    sign = OxmlElement("w:sym")
    sign.set(qn("w:font"), font)
    sign.set(qn("w:char"), char)
    paragraph.add_run()._r.append(sign)


def check_box(paragraph) -> None:
    paragraph._p.append(parse_xml(
        f'<w:sdt {nsdecls("w")} {W14}><w:sdtPr><w14:checkbox><w14:checked w14:val="0"/></w14:checkbox></w:sdtPr>'
        "<w:sdtContent><w:r><w:t>☐</w:t></w:r></w:sdtContent></w:sdt>"))


def field(paragraph, kind: str) -> None:
    for mark in ("begin", None, "end"):
        run = paragraph.add_run()._r
        if mark is None:
            code = OxmlElement("w:instrText")
            code.text = f" {kind} "
            run.append(code)
        else:
            char = OxmlElement("w:fldChar")
            char.set(qn("w:fldCharType"), mark)
            run.append(char)


def said(document) -> list[str]:
    word = WordText(document)
    return [word.paragraph(block) for block in word.blocks() if hasattr(block, "_p")]


def read(document):
    stream = BytesIO()
    document.save(stream)
    session = ImportSession()
    session.open(stream.getvalue(), "form.docx")
    return session


class NumbersTests(unittest.TestCase):
    def test_levels_restarts_and_formats(self):
        document = docx.Document()
        lists(document,
              [("decimal", "%1.", 1), ("decimal", "%1.%2.", 1), ("lowerLetter", "%3)", 1)],
              [("upperRoman", "%1", 1), ("russianLower", "%2)", 1), ("decimalZero", "%3", 1)],
              nums=[(0, {}), (0, {0: 1}), (1, {})])
        for num, level in ((1, 0), (1, 1), (1, 1), (1, 2), (1, 2), (1, 0), (1, 1), (3, 0), (3, 1), (3, 1),
                           (3, 2), (1, 0), (2, 0), (2, 0), (2, 1)):
            listed(document.add_paragraph("text"), num, level)
        self.assertEqual(said(document), [f"{label} text" for label in (
            "1.", "1.1.", "1.2.", "a)", "b)", "2.", "2.1.", "I", "а)", "б)", "01", "3.", "1.", "2.", "2.1.")])

    def test_by_the_style_of_the_paragraph(self):
        document = docx.Document()
        lists(document, [("decimal", "%1.", 4)], nums=[(0, {})])
        style = document.styles.add_style("Questions", 1)
        style.element.get_or_add_pPr().append(parse_xml(
            f'<w:numPr {nsdecls("w")}><w:numId w:val="1"/></w:numPr>'))
        below = document.styles.add_style("More questions", 1)
        below.base_style = style
        document.add_paragraph("one", style="Questions")
        listed(document.add_paragraph("none", style="Questions"), 0)        # taken out of its list
        document.add_paragraph("two", style="More questions")
        self.assertEqual(said(document), ["4. one", "none", "5. two"])

    def test_the_chapters_of_a_text_have_none(self):
        """A text with numbered headings is no questionnaire; the name of a
        part whose questions are in the same list keeps its number."""
        document = docx.Document()
        lists(document, [("decimal", "%1.", 1), ("decimal", "%1.%2.", 1)],
              [("decimal", "%1.", 1), ("decimal", "%1.%2.", 1)], nums=[(0, {}), (1, {})])
        listed(document.add_heading("Theory", 1), 1)
        listed(document.add_heading("Earlier studies", 2), 1, 1)
        listed(document.add_heading("About you", 1), 2)
        listed(document.add_paragraph("Your age: ____"), 2, 1)
        self.assertEqual(said(document), ["Theory", "Earlier studies", "1. About you", "1.1. Your age: ____"])

    def test_the_first_column_of_a_table(self):
        document = docx.Document()
        lists(document, [("decimal", "%1.", 1)], nums=[(0, {})])
        table = document.add_table(rows=0, cols=2)
        for text in ("I walk to work", "I drink tea"):
            cells = table.add_row().cells
            listed(cells[0].paragraphs[0], 1)
            cells[1].text = text
        word = WordText(document)
        self.assertEqual([[word.cell(c) for c in row.cells] for row in table.rows],
                         [["1.", "I walk to work"], ["2.", "I drink tea"]])


class SignsTests(unittest.TestCase):
    def one(self, *steps) -> str:
        document = docx.Document()
        paragraph = document.add_paragraph()
        for step in steps:
            step(paragraph) if callable(step) else paragraph.add_run(step)
        return said(document)[0]

    def test_boxes(self):
        for box in (symbol, check_box, lambda p: field(p, "FORMCHECKBOX"),
                    lambda p: symbol(p, "00A3", "Wingdings 2")):
            self.assertRegex(self.one("Do you work? ", box, " yes ", box, " no"),
                             "^Do you work\\? [□☐] yes [□☐] no$")

        def typed(paragraph):
            run = paragraph.add_run("o")
            run.font.name = "Wingdings"
        self.assertEqual(self.one(typed, " yes"), "□ yes")

    def test_room_for_an_answer(self):
        def underlined(paragraph):
            paragraph.add_run("\t\t").underline = True

        def placeholder(paragraph):
            paragraph._p.append(parse_xml(
                f'<w:sdt {nsdecls("w")}><w:sdtPr><w:showingPlcHdr/><w:text/></w:sdtPr><w:sdtContent><w:r>'
                "<w:t>Click or tap here to enter text.</w:t></w:r></w:sdtContent></w:sdt>"))

        def choice(paragraph):
            paragraph._p.append(parse_xml(
                f'<w:sdt {nsdecls("w")}><w:sdtPr><w:dropDownList><w:listItem w:displayText="Choose an item."/>'
                '<w:listItem w:displayText="female"/><w:listItem w:displayText="male"/></w:dropDownList></w:sdtPr>'
                "<w:sdtContent><w:r><w:t>Choose an item.</w:t></w:r></w:sdtContent></w:sdt>"))
        for step in (underlined, placeholder, lambda p: field(p, "FORMTEXT")):
            self.assertEqual(self.one("Your age: ", step), "Your age: ______")
        self.assertEqual(self.one("Your gender: ", choice), "Your gender: ☐ female ☐ male")

    def test_changes_that_are_tracked(self):
        def inserted(paragraph):
            paragraph._p.append(parse_xml(
                f'<w:ins {nsdecls("w")} w:id="1" w:author="A"><w:r><w:t>in the morning</w:t></w:r></w:ins>'))

        def deleted(paragraph):
            paragraph._p.append(parse_xml(
                f'<w:del {nsdecls("w")} w:id="2" w:author="A"><w:r><w:delText>at night</w:delText></w:r></w:del>'))
        self.assertEqual(self.one("I drink tea ", deleted, inserted), "I drink tea in the morning")


class SetApartTests(unittest.TestCase):
    """Text boxes and tables in a cell have no place in the order of the text."""

    BOX = ('<w:r {ns}><w:pict><v:shape xmlns:v="urn:schemas-microsoft-com:vml"><v:textbox><w:txbxContent>{rows}'
           "</w:txbxContent></v:textbox></v:shape></w:pict></w:r>")

    def document(self, boxed=(), nested=()):
        document = docx.Document()
        for text in ("Survey of days", "1. I plan the weekend", "2. I like a quiet morning",
                     "3. I remember the exams", "4. I walk home"):
            document.add_paragraph(text)
        if boxed:
            rows = "".join(f"<w:p><w:r><w:t>{line}</w:t></w:r></w:p>" for line in boxed)
            document.add_paragraph()._p.append(parse_xml(self.BOX.format(ns=nsdecls("w"), rows=rows)))
        if nested:
            inner = document.add_table(rows=1, cols=2).cell(0, 1).add_table(rows=len(nested), cols=2)
            for row, line in zip(inner.rows, nested):
                row.cells[0].text = line
        return document

    def opened(self, document) -> ImportSession:
        out = BytesIO()
        document.save(out)
        session = ImportSession()
        session.open(out.getvalue(), "form.docx")
        return session

    def test_they_are_named_and_not_read(self):
        session = self.opened(self.document(("5. I read in the library", "Name"), ("6. I meet my friends",)))
        self.assertEqual([row.number for row in session.instrument.questions], [1, 2, 3, 4])
        self.assertEqual([text for _, text in session.asides],
                         ["5. I read in the library", "6. I meet my friends"])

    def test_nothing_is_named_without_them(self):
        document = self.document()
        document.add_table(rows=2, cols=2).cell(0, 0).text = "Place of the study"
        document.add_table(rows=2, cols=2).cell(0, 0).text = "Date of the study"
        self.assertEqual(WordText(document).set_apart(), ())
        self.assertEqual(self.opened(document).asides, ())


class QuestionnaireTests(unittest.TestCase):
    def test_numbers_that_word_counts(self):
        """The questions are a numbered list, their answers its second level,
        or a list with boxes: nothing of it was read before."""
        document = docx.Document()
        document.add_heading("Survey of days", 1)
        lists(document, [("decimal", "%1.", 1), ("lowerLetter", "%2)", 1)],
              [("bullet", "\uf0a8", 1)], nums=[(0, {}), (1, {})])
        listed(document.add_paragraph("Your age: ______ years"), 1)
        listed(document.add_paragraph("Do you work?"), 1)
        for text in ("yes", "no"):
            listed(document.add_paragraph(text), 1, 1)
        listed(document.add_paragraph("Where do you live?"), 1)
        for text in ("in a town", "in the country"):
            listed(document.add_paragraph(text), 2)
        listed(document.add_paragraph("What do you like about it?"), 1)
        form, = read(document).instruments
        self.assertEqual([(r.number, r.question["prompt"], r.question.get("options")) for r in form.questions], [
            (1, "Your age: ______ years", None), (2, "Do you work?", ["yes", "no"]),
            (3, "Where do you live?", ["in a town", "in the country"]), (4, "What do you like about it?", None)])
        self.assertEqual(form.title, "Survey of days")

    def test_two_levels_that_word_counts(self):
        document = docx.Document()
        lists(document, [("decimal", "%1.", 1), ("decimal", "%1.%2.", 1)], nums=[(0, {})])
        for level, text in ((0, "About you"), (1, "Your age: ____"), (1, "Your town: ____"), (0, "Your work"),
                            (1, "Do you work?"), (1, "Do you like your work?")):
            listed(document.add_paragraph(text), 1, level)
        form, = read(document).instruments
        self.assertEqual([(r.source_number, r.question["prompt"], r.question["section"]) for r in form.questions], [
            ("1.1", "Your age: ____", "1. About you"), ("1.2", "Your town: ____", "1. About you"),
            ("2.1", "Do you work?", "2. Your work"), ("2.2", "Do you like your work?", "2. Your work")])


if __name__ == "__main__":
    unittest.main()
