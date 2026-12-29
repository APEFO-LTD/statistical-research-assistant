"""D37: margins, line spacing and the place of a figure's title in Word files.

* APA 7 is the default and the file it gives is the one it always gave.
* A chosen layout reaches every Word file of the program: the report, the one
  in the bundle, and the file of a single result. It changes the look of the
  pages, and no number, word, table or picture.
* A figure keeps its title on its page, and no figure is larger than a page.
* The choice belongs to the project, and an older version ignores it.
* What the program says of the guides is what the inventory of them says.

Synthetic data only.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import fields, replace
from datetime import datetime
from io import BytesIO
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
os.environ.setdefault("MPLBACKEND", "Agg")

from docx import Document  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
import flet as ft  # noqa: E402
from PIL import Image  # noqa: E402

import apa_figures  # noqa: E402
from interpretation_docx import build_apa_docx  # noqa: E402
import report_docx  # noqa: E402
from report_layout import (  # noqa: E402
    ABOVE, APA7, BELOW, OWN, PRESETS, SIDES, SPACINGS, THESIS, ReportLayout, margin, written,
)
import research_handbook as rh  # noqa: E402
import research_report as rr  # noqa: E402
from test_number_style import document_texts, prepare  # noqa: E402
from test_result_screen import add, jobs  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_state import ReportSettings, ResearchSession  # noqa: E402
from workspace_text import t  # noqa: E402

# As the guide of RTU DITEF has it, and one that leaves little room.
DITEF = ReportLayout(31.8, 31.8, 25.4, 25.4, 1.5, BELOW)
NARROW = ReportLayout(50, 50, 50, 50, 1.15, ABOVE)
LAYOUTS = {"apa7": APA7, "thesis": THESIS, "ditef": DITEF, "narrow": NARROW}
WHEN = datetime(2026, 1, 1)
MM = 36000                  # English Metric Units, as in the file; a margin is kept in
TWIP = 635                  # twentieths of a point


def picture(width: int, height: int) -> bytes:
    output = BytesIO()
    Image.new("RGB", (width, height), "white").save(output, "PNG")
    return output.getvalue()


def plan(language="lv", figures=()):
    """A report with a wide table, an ordinary one and figures with a note."""
    tables = (rr.Item("table", title="Plata tabula", columns=tuple(f"Kolonna {n}" for n in range(16)),
                      rows=(tuple(f"{n},123" for n in range(16)),)),
              rr.Item("table", title="Tabula", columns=("A", "B"), rows=(("1,5", "x"),)))
    items = [rr.Item("figure", image=image, title=title, note=note, studio=True)
             for image, title, note in figures or ((picture(900, 500), "Divas grupas", ""),
                                                  (picture(900, 600), "Viena skala", "Punkti."))]
    return rr.ReportPlan("Darbs", "", language, (
        rr.Section("tests", "Testi", (rr.Item("heading", "Virsraksts"),
                                      rr.Item("subheading", "Rezultāts"),
                                      rr.Item("paragraph", "p = 0,013"), *tables)),
        rr.Section("figures", "Attēli", tuple(items))), (), 1)


def written_with(layout, **kwargs) -> Document:
    """The report as Word gets it: saved and opened again."""
    output = BytesIO()
    report_docx.build_research_docx(plan(**kwargs), version="1", generated=WHEN,
                                    page_layout=layout).save(output)
    return Document(BytesIO(output.getvalue()))


def pictures(document) -> list[tuple[int, object]]:
    """(place, paragraph) of every picture."""
    return [(place, paragraph) for place, paragraph in enumerate(document.paragraphs)
            if paragraph._p.findall(".//" + qn("w:drawing"))]


def size(paragraph) -> tuple[int, int]:
    extent = next(paragraph._p.iter("{http://schemas.openxmlformats.org/drawingml/2006/"
                                    "wordprocessingDrawing}extent"))
    return int(extent.get("cx")), int(extent.get("cy"))


class LayoutTests(unittest.TestCase):
    def test_apa_is_the_default_and_leaves_nothing_in_the_project(self):
        self.assertIs(ReportSettings().layout, APA7)
        self.assertEqual((APA7.name, THESIS.name, DITEF.name), ("apa7", "thesis", OWN))
        self.assertNotIn("layout", ReportSettings(title="A").to_dict())

    def test_a_layout_is_read_as_it_was_saved(self):
        for layout in LAYOUTS.values():
            kept = ReportSettings(layout=layout)
            self.assertEqual(ReportSettings.from_dict(kept.to_dict()), kept)

    def test_what_a_project_of_another_version_says(self):
        for data in (None, "wide", [], {}, {"left": "30"}, {"left": True}, {"left": 3},
                     {"left": 400}, {"spacing": 3}, {"figure_title": "beside"}, {"gutter": 5}):
            self.assertEqual(ReportSettings.from_dict({"layout": data}).layout, APA7, data)
        half = ReportLayout.from_dict({"left": 30, "right": None, "spacing": 1.5, "gutter": 5})
        self.assertEqual(half, ReportLayout(left=30, spacing=1.5))

    def test_a_margin_as_a_person_types_it(self):
        for text, value in {"30": 30, " 25,4 ": 25.4, "25.4 mm": 25.4, "20 мм": 20, "10": 10,
                            "50": 50, "31.75": 31.75}.items():
            self.assertEqual(margin(text), value, text)
        for text in ("", " ", "9", "51", "-20", "3 cm", "2.54 cm", "abc", "1e1", "20,,5", "20 20",
                     None):
            self.assertIsNone(margin(text), text)
        self.assertEqual([written(25.4, language) for language in ("en", "lv", "ru")],
                         ["25.4", "25,4", "25,4"])

    def test_the_thesis_has_the_values_the_guides_name_most_often(self):
        """The page says so, and says that faculties differ."""
        settings = [profile["settings"] for profile in rh.requirements()["profiles"]]
        margins = Counter(tuple(s["margins_mm"][side] for side in SIDES)
                          for s in settings if "margins_mm" in s)
        self.assertEqual(margins.most_common(1)[0][0], tuple(getattr(THESIS, s) for s in SIDES))
        self.assertGreater(len(margins), 1)
        self.assertEqual({s["line_spacing"] for s in settings if "line_spacing" in s}, {1.5})
        places = Counter(s["figure_title"] for s in settings if "figure_title" in s)
        self.assertEqual(places.most_common(1)[0][0], THESIS.figure_title)
        self.assertEqual(set(places), {ABOVE, BELOW}, "nobody can be given one for all")
        for place in places:
            self.assertTrue(any(place in rule["text"]["en"] for profile in
                                rh.requirements()["profiles"] for rule in profile["rules"]
                                if profile["settings"].get("figure_title") == place))


class WordTests(unittest.TestCase):
    def test_the_margins_and_the_spacing(self):
        for name, layout in LAYOUTS.items():
            document = written_with(layout)
            self.assertGreater(len(document.sections), 1, "the wide table has its own page")
            for section in document.sections:
                self.assertEqual([round(getattr(section, f"{side}_margin") / MM, 1)
                                  for side in SIDES], [getattr(layout, side) for side in SIDES], name)
                head, foot = (round(distance / MM, 1) for distance in
                              (section.header_distance, section.footer_distance))
                self.assertEqual((head, foot), tuple(
                    min(12.7, round(getattr(layout, side) / 2, 1)) for side in ("top", "bottom")))
            for style in ("Normal", "Title", "Heading 1", "Heading 2", "Heading 3"):
                self.assertAlmostEqual(
                    document.styles[style].paragraph_format.line_spacing, layout.spacing, 2)
            for table in document.tables:                       # as every guide wants them
                for cell in table._cells:
                    self.assertEqual({p.paragraph_format.line_spacing for p in cell.paragraphs}, {1})

    def test_the_title_of_a_figure_above_it(self):
        document = written_with(APA7)
        for place, paragraph in pictures(document):
            number, title = document.paragraphs[place - 2:place]
            self.assertRegex(number.text, r"^\d\. attēls$")
            self.assertTrue(number.runs[0].bold and title.runs[0].italic)
            self.assertTrue(number.paragraph_format.keep_with_next and
                            title.paragraph_format.keep_with_next)
            self.assertIsNone(paragraph.alignment)
        self.assertEqual(document.paragraphs[-1].text, "Piezīme. Punkti.")

    def test_the_title_of_a_figure_below_it(self):
        for language, words in {"en": ("Figure 1. Divas grupas", "Figure 2. Viena skala", "Note."),
                                "lv": ("1. attēls. Divas grupas", "2. attēls. Viena skala",
                                       "Piezīme."),
                                "ru": ("Рисунок 1. Divas grupas", "Рисунок 2. Viena skala",
                                       "Примечание.")}.items():
            document = written_with(THESIS, language=language)
            (first, chart), (second, other) = pictures(document)
            lines = [document.paragraphs[place + 1] for place in (first, second)]
            self.assertEqual([line.text for line in lines], list(words[:2]))
            for line in lines:
                self.assertEqual(line.alignment, WD_ALIGN_PARAGRAPH.CENTER)
                self.assertTrue(all(run.bold for run in line.runs))
            for paragraph in (chart, other):
                self.assertEqual(paragraph.alignment, WD_ALIGN_PARAGRAPH.CENTER)
                self.assertTrue(paragraph.paragraph_format.keep_with_next)
            self.assertEqual([bool(line.paragraph_format.keep_with_next) for line in lines],
                             [False, True], "the note stays with its figure too")
            self.assertEqual(document.paragraphs[second + 2].text, f"{words[2]} Punkti.")
            # The titles of tables stay above them, as in every guide.
            self.assertNotIn(". Tabula", "\n".join(p.text for p in document.paragraphs))

    def test_nothing_else_changes(self):
        """The same words, numbers, tables and pictures in every layout."""
        def content(layout):
            document, saved = written_with(layout), BytesIO()
            document.save(saved)
            texts = " ".join(document_texts(BytesIO(saved.getvalue())))
            return Counter(texts.replace("attēls. ", "attēls ").split()), sorted(
                part.blob for part in document.part.package.iter_parts()
                if part.partname.startswith("/word/media"))

        apa = content(APA7)
        self.assertEqual(len(apa[1]), 2)
        for name, layout in LAYOUTS.items():
            self.assertEqual(content(layout), apa, name)

    def test_no_figure_is_larger_than_its_page(self):
        """The chart of a scale of 40 items is 1.6 times as tall as wide: at
        its usual width it ran out of the page and pushed its title off it."""
        shapes = ((1155, 1881), (1000, 4000), (3000, 300), (900, 500))
        for name, layout in LAYOUTS.items():
            document = written_with(layout, figures=[(picture(*s), "Attēls", "") for s in shapes])
            wide = (210 - layout.left - layout.right) * MM
            high = (297 - layout.top - layout.bottom) * MM
            for (_, paragraph), shape in zip(pictures(document), shapes):
                width, height = size(paragraph)
                self.assertLessEqual(width, wide + 2 * TWIP, (name, shape))
                self.assertLessEqual(height, high - 1.2 * 914400, "with room for its title")
                self.assertAlmostEqual(height / width, shape[1] / shape[0], 2)
                self.assertEqual(paragraph.paragraph_format.line_spacing, 1)
        ordinary = size(pictures(written_with(APA7))[0][1])
        self.assertEqual(ordinary[0], 6 * 914400, "what fitted is as wide as it was")

    def test_the_file_of_one_result(self):
        run = next(run for key, _, _, run in jobs() if key == "groups")
        for name, layout in LAYOUTS.items():
            document = build_apa_docx(run.evidence(), figure_section="groups", figure_number=7,
                                      page_layout=layout)
            self.assertEqual(round(document.sections[0].left_margin / MM, 1), layout.left)
            self.assertAlmostEqual(document.styles["Normal"].paragraph_format.line_spacing,
                                   layout.spacing, 2)
            (place, paragraph), = pictures(document)
            after = document.paragraphs[place + 1].text
            if layout.figure_title == BELOW:
                self.assertEqual(after, f"Figure 7. {run.title}")
            else:
                self.assertEqual([p.text for p in document.paragraphs[place - 2:place]],
                                 ["Figure 7", run.title])
                self.assertTrue(after.startswith("Note."))
            self.assertLessEqual(size(paragraph)[0],
                                 (210 - layout.left - layout.right) * MM + 2 * TWIP)
            reference = next(p for p in document.paragraphs if "doi.org" in p.text)
            self.assertIn(reference.paragraph_format.line_spacing, (None, layout.spacing), name)

    def test_a_figure_is_called_what_its_result_is_called(self):
        """"1. attēls. Rezultāta “…” attēls" said the same twice."""
        info = rr.ResultInfo(id=1, title="Two groups", method="groups", report="r",
                             figure=picture(9, 5))
        for language in ("en", "lv", "ru"):
            self.assertEqual(rr._figure(info, language).title, "Two groups")

    def test_the_item_chart_gives_its_own_title_to_the_caption(self):
        import numpy as np
        import pandas as pd

        import analysis_runs

        rng = np.random.default_rng(3)
        for count in (3, 40):
            names = [f"i{n}" for n in range(count)]
            factor = rng.normal(size=(90, 1))
            frame = pd.DataFrame(np.clip(np.round(
                3 + factor + rng.normal(size=(90, count)) * .8), 1, 5), columns=names)
            png = analysis_runs.run_item_diagnostics(frame, names, True).png
            whole = Image.open(BytesIO(png))
            plot = Image.open(BytesIO(apa_figures.plot_only(png, "item_diagnostics")))
            cut = whole.height - plot.height
            blank = apa_figures._blank(whole.convert("RGB"))
            self.assertTrue(0 < cut < whole.height * .1, count)
            self.assertTrue(all(blank[cut:cut + 9]) and not all(blank[:cut]))
            self.assertEqual(sum(not row for row in apa_figures._blank(plot.convert("RGB"))),
                             sum(not row for row in blank[cut:]), "the plot and its note are whole")


# Every value that D54 added, none of them APA's.
TYPED = ReportLayout(30, 20, 20, 20, 1.5, BELOW, "Arial", 11, "justify", 12.5, "top_right")


class TypeTests(unittest.TestCase):
    """The type, the alignment, the first line and the page number (docs D54)."""

    TEXT = ("Grupu vidējie atšķīrās, F(2, 152) = 5,21, p = 0,006. " * 4 + "\nOtrā rinda.").strip()

    def written(self, layout):
        report = rr.ReportPlan("Darbs", "", "lv", (rr.Section("tests", "Testi", (
            rr.Item("heading", "Virsraksts"), rr.Item("paragraph", self.TEXT),
            rr.Item("list", "viens\ndivi"),
            rr.Item("table", title="Tabula", columns=("A", "B"), rows=(("1,5", "x"),), note="Punkti."),
            rr.Item("figure", image=picture(900, 400), title="Divas grupas", note="Punkti.", studio=True),
            rr.Item("table", title="Plata", columns=tuple(f"Kolonna {n}" for n in range(16)),
                    rows=(tuple(f"{n},123" for n in range(16)),)))),), (), 1)
        output = BytesIO()
        report_docx.build_research_docx(report, version="1", generated=WHEN, page_layout=layout).save(output)
        return Document(BytesIO(output.getvalue())), output.getvalue()

    def test_the_type_of_the_text_and_its_heads(self):
        document, _ = self.written(TYPED)
        for name in ("Normal", "Title", "Heading 1", "Heading 2", "Heading 3"):
            style = document.styles[name]
            self.assertEqual((style.font.name, style.font.size.pt), ("Arial", 11), name)

    def test_only_running_text_is_justified_and_indented(self):
        document, _ = self.written(TYPED)
        kinds = {}
        for paragraph in document.paragraphs:
            indent = paragraph.paragraph_format.first_line_indent
            kinds[paragraph.text[:12]] = (paragraph.alignment, round(indent / MM, 1) if indent else 0)
        justified, centred = WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.CENTER
        self.assertEqual({key: kinds[key] for key in (
            "Grupu vidēji", "viens", "Darbs", "1. Testi", "Virsraksts", "1. tabula", "Tabula", "1. attēls. D",
            "Piezīme. Pun")}, {
            "Grupu vidēji": (justified, 12.5), "viens": (justified, 0), "Darbs": (centred, 0),
            "1. Testi": (None, 0), "Virsraksts": (None, 0), "1. tabula": (None, 0), "Tabula": (None, 0),
            "1. attēls. D": (centred, 0), "Piezīme. Pun": (justified, 0)})
        for table in document.tables:
            for cell in table._cells:
                for paragraph in cell.paragraphs:
                    self.assertNotEqual(paragraph.alignment, justified)
                    self.assertIsNone(paragraph.paragraph_format.first_line_indent)

    def test_a_line_that_ends_in_a_break_is_not_stretched(self):
        for layout, there in ((TYPED, True), (THESIS, False)):
            _, data = self.written(layout)
            with zipfile.ZipFile(BytesIO(data)) as package:
                self.assertEqual(b"doNotExpandShiftReturn" in package.read("word/settings.xml"), there)

    def test_where_the_page_number_stands(self):
        for place in ("bottom_center", "bottom_right", "bottom_left", "top_center", "top_right", "top_left"):
            document, _ = self.written(replace(THESIS, page_number=place))
            section = document.sections[0]
            head, foot = section.header.paragraphs[0], section.footer.paragraphs[0]
            edge, side = place.split("_")
            number, other = (foot, head) if edge == "bottom" else (head, foot)
            with self.subTest(place):
                self.assertEqual(number._p.xml.count("PAGE"), 1)
                self.assertNotIn("PAGE", other._p.xml)
                self.assertEqual(head.text.startswith("DARBS"), edge == "bottom" or side == "right")
                if place == "top_right":
                    self.assertIn('w:ptab w:relativeTo="margin" w:alignment="right"', head._p.xml)
                else:
                    self.assertEqual(number.alignment, getattr(WD_ALIGN_PARAGRAPH, side.upper()))
                self.assertTrue(all(s.header.is_linked_to_previous for s in document.sections[1:]))

    def test_tables_are_no_larger_than_the_text_and_fit_in_wider_letters(self):
        from table_layout import layout as fit

        columns, rows = ("Kolonna", "Standartnovirze", "Ticamības intervāls"), (("a", "0,12", "[0,31; 0,62]"),)
        for size in (10, 11, 12, 14):
            found = fit(columns, rows, portrait=6.3, landscape=9, size=size, wider=1.12)
            self.assertEqual(found.size, min(size, 12))
        times, arial = (fit(columns * 2, (rows[0] * 2,), portrait=6.3, landscape=9, wider=wider)
                        for wider in (1.0, 1.12))
        self.assertLessEqual(arial.size, times.size)
        self.assertAlmostEqual(sum(arial.widths), 6.3, 3)

    def test_values_of_another_version_are_apas(self):
        self.assertEqual(ReportLayout.from_dict(TYPED.to_dict()), TYPED)
        self.assertEqual(APA7.to_dict(), {"left": 25.4, "right": 25.4, "top": 25.4, "bottom": 25.4,
                                          "spacing": 2.0, "figure_title": "above"})
        for bad in ({"font": "Comic Sans MS"}, {"font": ["Arial"]}, {"size": 40}, {"size": True}, {"align": "x"},
                    {"indent": 99}, {"indent": "5"}, {"page_number": "middle"}, {"page_number": {}}):
            self.assertEqual(ReportLayout.from_dict(bad), APA7, bad)

    def test_the_file_of_one_result_has_it_too(self):
        run = next(run for key, _, _, run in jobs() if key == "groups")
        document = build_apa_docx(run.evidence(), figure_section="groups", page_layout=TYPED)
        self.assertEqual(document.styles["Normal"].font.name, "Arial")
        running = [p for p in document.paragraphs if p.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY]
        self.assertGreater(len(running), 3)


class PageTests(unittest.TestCase):
    def workspace(self, language="lv", root=None):
        ws = Workspace(1440, language=language, root=root)
        self.addCleanup(ws.close)
        if root is not None:
            ws.app.projects.create("Izdomāts darbs")
        session = prepare(ws.app.session)
        for key, roles, options, run in jobs():
            if key == "groups":
                session.toggle_report(add(session, key, roles, options, run).id)
                break
        ws.app.navigate("reports")
        return ws

    def leave(self, ws, side, text):
        """A margin typed and its field left."""
        ws.type(f"reports-margin-{side}", text)
        ws.dispatch(ws.find(f"reports-margin-{side}", ft.TextField).on_blur, None)

    def shown(self, ws, side):
        return ws.find(f"reports-margin-{side}", ft.TextField).value

    def test_a_ready_layout(self):
        ws = self.workspace()
        session, choice = ws.app.session, lambda: ws.find("reports-layout", ft.Dropdown)
        self.assertEqual((choice().value, [o.key for o in choice().options]),
                         ("apa7", [*PRESETS, OWN]))
        self.assertEqual(ws.find_all("reports-margin-"), [])
        ws.choose("reports-layout", "thesis")
        self.assertEqual((session.report.layout, choice().value), (THESIS, "thesis"))
        self.assertTrue(ws.has_text(t("lv", "reports.layout.thesis.hint")))
        self.assertEqual(ws.find_all("reports-margin-"), [], "no field that is not needed")
        ws.choose("reports-layout", "apa7")
        self.assertEqual(session.report.layout, APA7)

    def test_ones_own_values(self):
        ws = self.workspace()
        session = ws.app.session
        ws.choose("reports-layout", "thesis")
        ws.choose("reports-layout", OWN)
        self.assertEqual(session.report.layout, THESIS, "they start from what was chosen")
        self.assertEqual([self.shown(ws, side) for side in SIDES], ["30", "20", "20", "20"])
        self.leave(ws, "right", "15,5")
        self.leave(ws, "left", "31.8 mm")
        self.assertEqual((session.report.layout.left, session.report.layout.right), (31.8, 15.5))
        self.assertEqual((self.shown(ws, "left"), self.shown(ws, "right")), ("31,8", "15,5"))
        self.assertEqual([o.key for o in ws.find("reports-spacing", ft.Dropdown).options],
                         [f"{value:g}" for value in SPACINGS])
        ws.choose("reports-spacing", "1.15")
        ws.choose("reports-figure-title", ABOVE)
        self.assertEqual(session.report.layout, ReportLayout(31.8, 15.5, 20, 20, 1.15, ABOVE))
        ws.app.set_language("en")
        ws.app.navigate("reports")
        self.assertEqual(self.shown(ws, "left"), "31.8")

    def test_what_is_not_a_margin_is_explained_and_the_last_one_holds(self):
        ws = self.workspace()
        ws.choose("reports-layout", OWN)
        self.leave(ws, "top", "3 cm")
        field = ws.find("reports-margin-top", ft.TextField)
        self.assertEqual((field.value, field.error),
                         ("3 cm", t("lv", "reports.layout.invalid")))
        self.assertEqual(ws.app.session.report.layout, APA7)
        self.leave(ws, "top", "30")
        self.assertIsNone(ws.find("reports-margin-top", ft.TextField).error)
        self.assertEqual(ws.app.session.report.layout.top, 30)

    def test_what_is_wrong_is_said_where_flet_shows_it(self):
        """The reason under *Figure number* was set in a property this version
        of Flet does not know, and nobody saw it."""
        ws, known = self.workspace(), {}
        ws.choose("reports-layout", OWN)
        self.leave(ws, "top", "3 cm")
        for route in ("reports", "results", "home", "data", "analyze", "settings"):
            ws.app.navigate(route)
            if route == "results":
                ws.type("export-figure-number", "0")
                ws.dispatch(ws.find("export-figure-number").on_blur, None)
                self.assertEqual(ws.find("export-figure-number").error,
                                 t("lv", "results.figure_number_invalid"))
            for control in ws.controls():
                names = known.setdefault(type(control), {f.name for f in fields(control)})
                unknown = {name for name in vars(control) if name[0] != "_"} - names
                self.assertEqual(unknown, set(), (type(control).__name__, route))

    def test_typing_does_not_build_the_page_again(self):
        ws = self.workspace()
        ws.choose("reports-layout", OWN)
        with mock.patch.object(ws.app, "render") as render:
            for text in ("3", "30"):
                ws.type("reports-margin-left", text)
            render.assert_not_called()
        self.assertEqual(ws.app.session.report.layout, APA7, "only when the field is left")

    def test_the_word_files_have_the_layout(self):
        ws = self.workspace()
        ws.choose("reports-layout", OWN)
        ws.choose("reports-figure-title", BELOW)
        ws.type("reports-margin-left", "35")              # exported without leaving the field
        ws.click("reports-export-docx")
        ws.click("export-save-reports")
        with zipfile.ZipFile(ws.saved[-1]) as bundle:
            name = next(n for n in bundle.namelist() if n.endswith(".docx"))
            files = [Document(str(ws.saved[-2])), Document(BytesIO(bundle.read(name)))]
        ws.app.navigate("results")
        self.assertIn(t("lv", "prov.export_layout", name=t("lv", "reports.layout.own")),
                      ws.find("result-export-settings", ft.Text).value)
        ws.click("export-docx")
        files.append(Document(str(ws.saved[-1])))
        for document in files:
            self.assertEqual(round(document.sections[0].left_margin / MM), 35)
            (place, _), = pictures(document)
            self.assertEqual(document.paragraphs[place + 1].text,
                             "1. attēls. Divu neatkarīgu grupu salīdzinājums")

    def test_the_choice_belongs_to_the_project(self):
        with TemporaryDirectory() as folder:
            ws = self.workspace(root=Path(folder))
            project = ws.app.projects.info().id
            ws.choose("reports-layout", OWN)
            self.assertNotIn("layout", ws.app.projects.project.report_settings())
            self.leave(ws, "left", "31,8")
            saved = ws.app.projects.project.report_settings()["layout"]
            self.assertEqual((saved["left"], saved["figure_title"]), (31.8, ABOVE))
            ws.type("reports-margin-top", "99")
            other = ws.app.projects.create("Cits darbs")
            ws.app.pages["reports"].reset()
            ws.app.navigate("reports")
            page = ws.app.pages["reports"]
            self.assertEqual((other.title, ws.app.session.report.layout, page.own_layout,
                              page._margins), ("Cits darbs", APA7, False, {}))
            ws.close()
            again = Workspace(1440, language="lv", root=Path(folder))
            self.addCleanup(again.close)
            again.app.projects.open(project)
            again.app.navigate("reports")
            self.assertEqual(again.find("reports-layout", ft.Dropdown).value, OWN)
            self.assertEqual(self.shown(again, "left"), "31,8")

    def test_the_guides_are_one_click_away(self):
        ws = self.workspace()
        ws.click("reports-layout-requirements")
        handbook = ws.app.pages["handbook"]
        self.assertIn("university-requirements", (handbook.pane_article, handbook.article_id))

    def test_the_words_of_the_choice(self):
        for language in ("lv", "ru"):
            for key in ("apa7", "thesis"):
                text = t(language, f"reports.layout.{key}.choice")
                self.assertNotRegex(text, r"\d\.\d", "a decimal comma")
        for language in ("en", "lv", "ru"):
            for value in (THESIS.left, THESIS.spacing):
                self.assertIn(written(value, language),
                              t(language, "reports.layout.thesis.choice"))
            self.assertIn(written(THESIS.right, language),
                          t(language, "reports.layout.thesis.hint"))
            self.assertIn(written(APA7.left, language), t(language, "reports.layout.apa7.choice"))


if __name__ == "__main__":
    unittest.main()
