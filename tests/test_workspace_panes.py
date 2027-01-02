"""What D53 did for long labels and narrow windows: the edge between two
panels can be moved, the chips of the top bar keep one row, and a text to
confirm is shown to its end."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402

import synthetic_documents as sd  # noqa: E402
import user_settings as us  # noqa: E402
import workspace_builder as wb  # noqa: E402
import workspace_components as wc  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_scenarios import long_questionnaire  # noqa: E402

LANGUAGES = ("en", "lv", "ru")
WIDTHS = (1024, 1280, 1366, 1600, 1920)


def at(x: float) -> SimpleNamespace:
    return SimpleNamespace(global_position=SimpleNamespace(x=x, y=400))


class Page(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def workspace(self, language: str = "en", width: int = 1366, height: int = 800) -> Workspace:
        ws = Workspace(root=self.root, language=language)
        self.addCleanup(ws.close)
        ws.page.width, ws.page.height = width, height
        ws.app.set_language(language)
        ws.app.render()
        return ws

    def drag(self, ws, name: str, *path: float) -> None:
        """The pointer goes down at the first place and up at the last one. The
        page is drawn again on the way: every event goes to the edge that is on
        the screen then, as the client sends it."""
        def edge():
            return ws.find(f"pane-edge-{name}", ft.GestureDetector)

        ws.dispatch(edge().on_horizontal_drag_down, at(path[0]))
        for x in path[1:]:
            ws.dispatch(edge().on_horizontal_drag_update, at(x))
        ws.dispatch(edge().on_horizontal_drag_end, SimpleNamespace())


class EdgeTests(Page):
    def builder(self, **kwargs) -> Workspace:
        ws = self.workspace(**kwargs)
        page = ws.app.pages["questionnaires"]
        page.load_draft([{**q, "required": False} for q in long_questionnaire(60)], title="Invented")
        page.selected = 30
        ws.app.navigate("questionnaires")
        return ws

    def width(self, ws) -> int:
        pane = ws.find("q-list-pane")
        return next(c.width for c in ws.controls() if isinstance(c, ft.Container)
                    and c.content is pane)

    def test_the_list_of_questions_is_as_wide_as_the_edge_is_moved(self):
        ws = self.builder()
        before = self.width(ws)
        self.drag(ws, "builder", 560, 580, 640)
        self.assertEqual(self.width(ws), before + 80)
        self.drag(ws, "builder", 640, 300, 30)              # further than it can go
        self.assertEqual(self.width(ws), us.PANES["builder"][0])
        ws.dispatch(ws.find("pane-edge-builder").on_double_tap, SimpleNamespace())
        self.assertEqual(self.width(ws), before, "a double click: the usual width")

    def test_the_editor_keeps_its_room(self):
        ws = self.builder(width=1366)
        self.drag(ws, "builder", 560, 2000)
        self.assertEqual(self.width(ws), min(us.PANES["builder"][1],
                                             ws.app.content_width - wb.EDITOR_WIDTH))
        ws.page.width = 1180                                # the window is made smaller
        ws.app.render()
        self.assertGreaterEqual(ws.app.content_width - self.width(ws), wb.EDITOR_WIDTH)

    def test_the_list_is_wider_in_a_wide_window(self):
        for width, usual in ((1180, wb.OUTLINE_WIDTH), (1920, wb.OUTLINE_WIDE)):
            with self.subTest(width=width):
                ws = self.workspace(width=width)
                found = ws.app.pages["questionnaires"]._outline_width()
                self.assertAlmostEqual(found, usual, delta=24)

    def test_without_a_pointer_a_button_changes_the_width(self):
        ws = self.builder()
        before = self.width(ws)
        self.assertEqual(ws.find("q-outline-size").tooltip, "Wider list of questions")
        ws.click("q-outline-size")
        self.assertEqual(self.width(ws), wb.OUTLINE_WIDE)
        self.assertEqual(ws.find("q-outline-size").tooltip, "Narrower list of questions")
        ws.click("q-outline-size")
        self.assertLessEqual(self.width(ws), before)

    def test_the_source_beside_the_items_and_the_next_start(self):
        ws = self.workspace("ru")
        ws.app.navigate("import")
        ws.run(ws.app.pages["import"].open_bytes(sd.numbered_items_pdf(14), "form.pdf"))
        ws.click("imp-step-items")

        def share() -> float:
            return ws.find("imp-source").width / ws.app.content_width

        self.assertAlmostEqual(share(), 0.42, places=2)
        self.drag(ws, "import", 700, 700 + 0.2 * ws.app.content_width)
        self.assertAlmostEqual(share(), 0.62, places=2)
        self.assertEqual(ws.find("imp-source-size").tooltip, ws.app.t("imp.source_smaller"))
        kept = json.loads(ws.app.settings.path.read_text(encoding="utf-8"))["panes"]
        self.assertAlmostEqual(kept["import"], 0.62, places=2)
        ws.click("imp-source-size")
        self.assertAlmostEqual(share(), 0.42, places=2)
        self.drag(ws, "import", 700, 640)
        width = share()
        again = Workspace(root=self.root, language="ru")
        self.addCleanup(again.close)
        self.assertAlmostEqual(again.app.panes.get("import", 0.42), width, places=2)

    def test_a_width_that_no_panel_can_have_is_not_used(self):
        self.assertEqual(us.clean_panes({"import": 0.5, "builder": 300}),
                         {"import": 0.5, "builder": 300})
        self.assertEqual(us.clean_panes({"import": 0.05, "builder": "300", "other": 3}), {})
        self.assertEqual(us.clean_panes({"import": True}), {})
        self.assertIsNone(us.clean_panes([1]))


class AlikeTests(Page):
    HOME = "When I come home in the evening"

    def test_a_question_that_begins_like_the_one_above_shows_what_differs(self):
        from workspace_builder import unlike

        above = f"{self.HOME} I find a quiet place to read"
        for text, shown in (
                (f"{self.HOME} I plan the next day", "… plan the next day"),
                (above, above),                                     # the same question twice
                (self.HOME, self.HOME),                             # nothing would be left
                ("I plan the next day", "I plan the next day"),
                ("When I come late", "When I come late"),           # a few letters
                ("", "")):
            with self.subTest(text=text):
                self.assertEqual(unlike(text, above), shown)
        self.assertEqual(unlike("I cook", ""), "I cook")

    def test_the_list_tells_the_questions_of_a_battery_apart(self):
        ws = self.workspace()
        page = ws.app.pages["questionnaires"]
        ends = ("I find a quiet place to read", "I plan the next day", "I cook something new",
                "I walk for a quarter of an hour")
        page.load_draft([{"key": f"q{i}", "kind": "likert5", "required": False, "page": 1,
                          "section": "Evenings" if i < 3 else "Mornings",
                          "prompt": f"{self.HOME} {end}"} for i, end in enumerate(ends)],
                        title="Invented")
        ws.app.navigate("questionnaires")

        def row(i: int) -> tuple[str, str | None]:
            words = next(c for c in ws.controls(ws.find(f"q-item-{i}"))
                         if isinstance(c, ft.Container) and c.expand and isinstance(c.content, ft.Text))
            return words.content.value, words.tooltip

        self.assertEqual(row(0), (f"{self.HOME} {ends[0]}", None))
        self.assertEqual(row(1), ("… plan the next day", f"{self.HOME} {ends[1]}"))
        self.assertEqual(row(2), ("… cook something new", f"{self.HOME} {ends[2]}"))
        self.assertEqual(row(3)[0], f"{self.HOME} {ends[3]}", "a section begins with the whole text")
        self.assertEqual([q["prompt"] for q in page.draft], [f"{self.HOME} {end}" for end in ends],
                         "the wording itself is as it was")


class TopBarTests(Page):
    NAME = {"en": "Everyday habits of an invented town", "lv": "Izdomātas pilsētas ikdienas paradumi",
            "ru": "Повседневные привычки вымышленного города"}

    def chips(self, ws) -> list[tuple[str, str]]:
        return [(" ".join(c.value for c in ws.controls(chip) if isinstance(c, ft.Text)), chip.tooltip)
                for name in ("context-project", "context-dataset") for chip in [ws.find(name)]]

    def test_long_names_are_shortened_and_the_whole_name_is_the_tooltip(self):
        for language in LANGUAGES:
            ws = self.workspace(language)
            ws.app.projects.create(self.NAME[language])
            ws.run(ws.app.load_sample("sample_scale.csv"))
            for width in WIDTHS:
                ws.page.width = width
                ws.app.render()
                with self.subTest(language=language, width=width):
                    (project, tip), (dataset, counts) = self.chips(ws)
                    self.assertIn(self.NAME[language], tip if "…" in project else project)
                    self.assertIn("sample_scale.csv", dataset)
                    self.assertIn("32", dataset if "32" in dataset else counts)
                    self.assertIsNone(ws.find("workspace-context").height,
                                      "the bar grows with a second row: nothing lies over the page")
            self.assertIn("32", dataset, "a wide window has room for the counts")
            self.assertIn(self.NAME[language], project, "and for the whole name")

    def test_a_short_name_is_shown_whole(self):
        ws = self.workspace("en", width=1920)
        ws.app.projects.create("Pilot")
        self.assertEqual(self.chips(ws)[0][0], "Project: Pilot")


class ConfirmationTests(Page):
    """A check box whose text takes the lines it needs (Issue: the Russian
    statement about the participants' data ended at the edge of the page)."""

    def test_the_statement_about_the_data_is_one_box_with_its_whole_text(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                ws = self.workspace(language)
                ws.app.projects.create("Invented")
                ws.run(ws.app.load_sample("sample_scale.csv"))
                ws.app.navigate("settings")
                text = ws.app.t("ai.anonymous")
                box = ws.find("ai-anonymous", ft.Checkbox)
                self.assertIsNone(box.label, "Flet cuts a label at the end of its line")
                self.assertEqual(wc.label_of(box), text)
                whole = next(c for c in ws.controls() if isinstance(c, ft.MergeSemantics)
                             and any(x is box for x in ws.controls(c)))
                shown = [c for c in ws.controls(whole) if isinstance(c, ft.Text)]
                self.assertEqual([c.value for c in shown], [text])
                self.assertIsNone(shown[0].max_lines)
                beside = next(c for c in ws.controls(whole) if isinstance(c, ft.GestureDetector))
                self.assertTrue(beside.expand, "the text has the rest of the line and breaks there")
                self.assertTrue(beside.exclude_from_semantics, "one stop for a screen reader")
                ws.dispatch(beside.on_tap, SimpleNamespace())
                self.assertTrue(ws.app.projects.project.data_anonymous, "a click on the text")
                ws.check("ai-anonymous", False)
                self.assertFalse(ws.app.projects.project.data_anonymous)

    def test_no_long_text_to_confirm_is_the_label_of_a_box(self):
        """What a researcher states or allows is never a label that Flet keeps
        on one line: 60 letters are the most that a half of a 1024 px window
        shows beside a box."""
        for language in LANGUAGES:
            ws = self.workspace(language, width=1024, height=720)
            ws.app.projects.create("Invented")
            ws.run(ws.app.load_sample("sample_scale.csv"))
            for route in ("home", "project", "data", "questionnaires", "analyze", "results",
                          "reports", "charts", "settings", "help"):
                ws.app.navigate(route)
                for box in (c for c in ws.controls() if isinstance(c, ft.Checkbox)):
                    if isinstance(box.label, str):
                        self.assertLessEqual(len(box.label), 60, (language, route, box.data))

    def test_a_disabled_box_cannot_be_ticked_by_its_text(self):
        ui = wc.Ui(self.workspace().app.ui.p, "en")
        line = wc.check_line(ui, "Rows of data", False, lambda e: None, disabled=True)
        self.assertFalse([c for c in Workspace.controls(self.workspace(), line)
                          if isinstance(c, ft.GestureDetector)])


if __name__ == "__main__":
    unittest.main()
