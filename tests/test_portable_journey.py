"""D45 and D46: the packaged-program journeys of the questionnaires, on the
harness.

The journeys' own code (`tools/windows_gui_e2e.py`) runs on the stand-in
window (`harness_gui`): each text they wait for and each control they press
are there, in a page that scrolls in parts and under dialogs, and what they
read from files and the storage is what they expect. Synthetic data only.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests", ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import harness_gui  # noqa: E402
from harness_gui import HarnessGui, Rect, run_journey  # noqa: E402
import questionnaire_file as qf  # noqa: E402
import windows_gui_e2e as e2e  # noqa: E402  (imports nothing Windows-only)

EDGES = ("left", "top", "right", "bottom")


class QuestionnairePageJourneysTests(unittest.TestCase):
    """The journeys that begin on *Questionnaires*, one after another in one
    program, as on Windows: each finds the draft of the one before open there.
    In CI run 51595448410 (3cdc6f1) five of them stopped at that, because the
    stand-in window had listed an icon by its own name and Windows does not."""

    def test_each_finds_its_way_from_the_draft_of_the_one_before(self):
        with tempfile.TemporaryDirectory() as folder:
            gui = HarnessGui(Path(folder))
            self.addCleanup(lambda: gui.ws.close())
            work = Path(folder) / "work"
            work.mkdir()
            walked = {name: run_journey(name, gui, work) for name in (
                "project-a", "import-30", "responses", "import-cope-docx",
                "portable-questionnaire", "import-damaged", "import-gap", "import-parts",
                "import-whole", "import-unnumbered")}
        for name, journey in walked.items():
            self.assertEqual([s["step"] for s in journey.steps if not s["ok"]], [], name)
        self.assertEqual(walked["responses"].facts["stored_answers"],
                         [("30", "A", "2"), ("31", "B", "4"), ("32", "A", "3")])
        self.assertEqual(walked["import-30"].facts["saved_draft"]["questions"], 30)
        self.assertEqual(walked["import-cope-docx"].facts["saved_draft"]["questions"], 60)
        self.assertEqual(walked["import-gap"].facts["added"], {
            9: "Synthetic coworkers leave me feeling calm.",
            21: "Made-up relatives leave me feeling calm."})
        self.assertEqual(walked["import-parts"].facts["draft"], {
            "questions": 20, "last": "Made-up relatives leave me feeling hurried."})
        self.assertEqual(walked["import-whole"].facts["draft"], {
            "questions": 17, "names": ["import_p1_q001", "import_p3_q002"],
            "pages": [["About You", 3], ["Synthetic Daily Strain Form", 12], ["Your Day", 2]]})
        self.assertEqual(walked["import-unnumbered"].facts["draft"]["questions"], 11)
        self.assertEqual(walked["import-unnumbered"].facts["draft"]["items"]["not_compared"], 9)

    def test_an_icon_is_listed_as_windows_lists_it(self):
        """A group with the tooltip's text, and a button without a name."""
        with tempfile.TemporaryDirectory() as folder:
            gui = HarnessGui(Path(folder))
            self.addCleanup(lambda: gui.ws.close())
            gui.ws.app.pages["questionnaires"].load_draft([], title="Fictional")
            gui.ws.app.navigate("questionnaires")
            back = e2e.T("q.all")
            self.assertEqual(gui.query(back, control_type="Button"), [])
            group, = gui.query(back, control_type="Group")
            self.assertTrue([e for e in gui.query("", control_type="Button")
                             if e.control is group.control])
            e2e.questionnaires(gui)
            self.assertTrue(gui.has_text(e2e.T("q.start.title")))


class ListUnderItsOwnHeadTests(unittest.TestCase):
    """A list that scrolls by itself hides rows behind its own head. Windows
    lists such a row as if it were on screen; the driver clicked it, the item
    that was open before stayed open and was ticked in place of the one asked
    for (run 52424769322). The numbers are those of that run."""

    LIST = ("Group", "", (958, 235, 1888, 935))
    PAGE = ("Group", "", (0, 23, 1920, 1032))

    def element(self, name: str, box: tuple, *above, kind: str = "Text"):
        """An element as pywinauto gives it, with the groups that hold it."""
        parent = None
        for of, called, place in reversed(above):
            parent = SimpleNamespace(control_type=of, name=called, parent=parent,
                                     rectangle=Rect(**dict(zip(EDGES, place))))
        return SimpleNamespace(element_info=SimpleNamespace(
            control_type=kind, name=name, automation_id="", parent=parent,
            rectangle=Rect(**dict(zip(EDGES, box)))))

    def gui(self, folder: str) -> HarnessGui:
        gui = HarnessGui(Path(folder))
        self.addCleanup(lambda: gui.ws.close())
        return gui

    def test_a_row_behind_the_head_is_not_in_view(self):
        row = "1. Your age: ______ years"
        with tempfile.TemporaryDirectory() as folder:
            gui = self.gui(folder)
            for top, in_view in ((141, False), (220, False), (234, True), (600, True)):
                with self.subTest(top=top):
                    shown = self.element(row, (959, top, 1887, top + 42), self.LIST, self.PAGE)
                    self.assertEqual(gui.clickable(shown), in_view)
            filters = self.element("Needs attention (3)", (1054, 191, 1226, 223), self.PAGE,
                                   kind="Button")
            self.assertTrue(gui.clickable(filters), "the head itself")

    def test_an_element_without_a_parent_is_judged_by_the_page(self):
        class Gone(SimpleNamespace):
            @property
            def parent(self):
                raise OSError("the element is gone")

        with tempfile.TemporaryDirectory() as folder:
            gui = self.gui(folder)
            box = Rect(**dict(zip(EDGES, (959, 141, 1887, 183))))
            info = Gone(control_type="Text", name="a line", automation_id="", rectangle=box)
            self.assertTrue(gui.clickable(SimpleNamespace(element_info=info)))

    def test_the_items_are_opened_whatever_the_height_of_the_window(self):
        for bottom in (640, 720, 850, 900):
            with self.subTest(bottom=bottom), tempfile.TemporaryDirectory() as folder, \
                    mock.patch.object(harness_gui, "BOTTOM", bottom):
                work = Path(folder) / "work"
                work.mkdir()
                journey = run_journey("import-unnumbered", self.gui(folder), work)
                self.assertEqual(journey.facts["counts"]["checked"], 2)


class PortableQuestionnaireJourneyTests(unittest.TestCase):
    def walk(self, folder: str, near: int = 250) -> e2e.Journey:
        gui = HarnessGui(Path(folder), near=near)
        self.addCleanup(lambda: gui.ws.close())
        work = Path(folder) / "work"
        work.mkdir(exist_ok=True)
        return run_journey("portable-questionnaire", gui, work)

    def test_it_reaches_its_end(self):
        with tempfile.TemporaryDirectory() as folder:
            journey = self.walk(folder)
            data = json.loads((Path(folder) / "work" / "stress.questionnaire.json").read_text(
                encoding="utf-8"))
        self.assertEqual([step["step"] for step in journey.steps if not step["ok"]], [])
        self.assertEqual(journey.facts["versions"],
                         {1: e2e.PORTABLE, 2: e2e.PORTABLE + ", second wave"})
        self.assertEqual(data["questions"][5]["prompt"], e2e.PORTABLE_ITEM)
        self.assertEqual(data["rights"], {"statement": "own"})

    def test_it_does_where_windows_lists_the_whole_page(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(self.walk(folder, near=1_000_000).facts["confirmed"],
                             ["rights", "scoring", "version"])

    def test_a_file_that_loses_a_field_stops_it(self):
        """The journey compares what came back, it does not only press buttons."""
        real = qf.contents

        def forgetful(*args, **kwargs):
            data = real(*args, **kwargs)
            data["questions"][7].pop("scale_id")
            data["fingerprint"] = qf._seal(data)
            return data

        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(qf, "contents", forgetful), self.assertRaises(Exception):
            self.walk(folder)


if __name__ == "__main__":
    unittest.main()
