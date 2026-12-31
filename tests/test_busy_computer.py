"""The packaged-program journeys on a busy computer.

On 2026-12-31 three journeys stopped on Windows, each once: the program
answered a second later than usual, and the driver was already at the next
step. It had pressed a button that was still grey, taken the words about an
earlier count for those about the new one, and ticked a box of the form before.
A person waits for the page. Here the program answers three seconds after each
click, choice and word (``harness_gui.LateGui``), and the journeys that can run
without Windows have to come to the same end.

**This is no run on Windows.** Synthetic data only.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests", ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import questionnaire_drafts  # noqa: E402
import secret_store  # noqa: E402
import windows_gui_e2e as e2e  # noqa: E402  (imports nothing Windows-only)
from harness_gui import Clock, LateGui, run_journey  # noqa: E402
from test_survey_keys import FakeStore  # noqa: E402


class BusyComputerTests(unittest.TestCase):
    def walk(self, *names: str, before=None) -> list[e2e.Journey]:
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(secret_store, "_BACKEND", FakeStore()), mock.patch("page_preview.open_address"):
            gui = LateGui(Path(folder))
            self.addCleanup(lambda: gui.ws.close())
            work = Path(folder) / "work"
            work.mkdir()
            if before is not None:
                before(gui)
            walked = [run_journey(name, gui, work) for name in names]
        for name, journey in zip(names, walked):
            self.assertEqual([s["step"] for s in journey.steps if not s["ok"]], [], name)
        return walked

    def test_a_project_and_the_answers_typed_into_it(self):
        self.walk("project-a", "responses")

    def test_a_questionnaire_from_a_pdf(self):
        self.walk("import-30", "import-damaged")

    def test_the_second_form_of_a_word_file(self):
        self.walk("import-cope-docx")

    def test_items_that_are_missing(self):
        self.walk("import-gap")

    def test_a_document_in_parts(self):
        self.walk("import-parts")

    def test_a_document_as_one_questionnaire(self):
        self.walk("import-whole")

    def test_items_without_numbers(self):
        walked, = self.walk("import-unnumbered")
        self.assertEqual(walked.facts["counts"]["checked"], 2)

    def test_from_the_file_of_a_questionnaire_to_its_look(self):
        def older(gui):
            questionnaire_drafts.save(e2e.data_folder(gui) / "surveys", questionnaire_drafts.Draft(
                title="An older form about ordinary days", questions=[{"key": "tea", "kind": "yes_no", "prompt": "Tea in the morning?"}]))

        self.walk("portable-questionnaire", "given-out", "care-of-answers", "questionnaire-look", before=older)

    def test_the_requirements_of_a_programme(self):
        self.walk("requirements-own")

    def test_several_answers(self):
        """The words "Questions counted: 2" stood there from the count before."""
        self.walk("several-answers")

    def test_the_statistics(self):
        self.walk("essential-methods", "sample-plan")

    def test_the_models_with_categories(self):
        """The levels are confirmed when the button is ready, and the variables
        are ticked in the form of the new question."""
        self.walk("category-models")

    def test_the_stand_in_refuses_a_click_on_a_grey_button(self):
        """Otherwise it would show nothing: on Windows such a click is lost."""
        import pandas as pd

        with tempfile.TemporaryDirectory() as folder:
            gui = LateGui(Path(folder))
            self.addCleanup(lambda: gui.ws.close())
            gui.ws.app.session.set_dataset(pd.DataFrame({"group": ["a", "b"] * 10, "score": range(20)}), "invented.csv")
            gui.ws.app.navigate("data")
            with mock.patch.object(e2e, "time", gui.clock):
                gui.check(e2e.T("data.accept_confirm"))
                grey = gui.find(e2e.T("data.accept_suggestions"), control_type="Button")
                self.assertTrue(gui.grey(grey))
                with self.assertRaisesRegex(AssertionError, "still grey"):
                    grey.click_input()
                gui.click(e2e.T("data.accept_suggestions"), control_type="Button")
                gui.wait_text(e2e.T("next.analyze"))


class GreyTests(unittest.TestCase):
    """Windows does not say that a button is switched off, so the driver looks
    at its picture. The colours were measured on pictures of the program there."""

    def drawn(self, fill: tuple, words: tuple) -> Image.Image:
        import matplotlib

        font = ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf"), 14)
        image = Image.new("RGB", (190, 34), fill)
        ImageDraw.Draw(image).text((24, 8), "Count the answers (2)", fill=words, font=font)
        return image

    def test_a_grey_button_and_the_others(self):
        for name, fill, words, grey in (("main, switched off", (233, 237, 242), (201, 203, 206), True),
                                        ("other, switched off", (255, 255, 255), (91, 102, 118), True),
                                        ("main", (31, 91, 196), (255, 255, 255), False),
                                        ("other", (255, 255, 255), (26, 32, 44), False),
                                        ("quiet", (246, 247, 249), (31, 91, 196), False),
                                        ("in the sidebar", (240, 242, 245), (64, 74, 90), False)):
            with self.subTest(name):
                self.assertEqual(e2e.is_grey(self.drawn(fill, words)), grey, e2e.words_on(self.drawn(fill, words)))

    def test_every_kind_of_button_is_grey_in_the_muted_colour(self):
        """The driver looks for that colour: should the program draw a button
        that is switched off in another one, this says so."""
        import flet as ft

        import workspace_components as wc
        from harness_gui import Workspace

        with tempfile.TemporaryDirectory() as folder:
            ws = Workspace(root=Path(folder))
            self.addCleanup(ws.close)
            for kind in ("primary", "secondary", "quiet"):
                with self.subTest(kind):
                    style = wc._button_style(ws.app.ui, kind=kind)
                    self.assertEqual(style.color[ft.ControlState.DISABLED], ws.app.ui.p.text_muted)
                    self.assertNotEqual(style.color[ft.ControlState.DEFAULT], ws.app.ui.p.text_muted)

    def test_a_speck_is_no_word(self):
        image = Image.new("RGB", (190, 34), (233, 237, 242))
        image.putpixel((3, 3), (0, 0, 0))
        self.assertTrue(e2e.is_grey(image))

    def test_nothing_is_photographed_without_a_window(self):
        """On a Windows computer the unit tests would photograph the screen."""
        gui = e2e.Gui(Path("nowhere"), Path("nowhere"), Path("nowhere"))
        self.assertIsNone(gui.handle)
        self.assertFalse(gui.grey(None))


class ReplacedFileTests(unittest.TestCase):
    """On Windows a file cannot be read in the moment in which the program
    replaces it. The last step of *questionnaire-look* met that moment on
    2026-12-31, left the draft out without a word and stopped."""

    def test_a_draft_that_is_replaced_is_read_again(self):
        import pathlib

        with tempfile.TemporaryDirectory() as folder:
            gui = LateGui(Path(folder))
            self.addCleanup(lambda: gui.ws.close())
            questionnaire_drafts.save(e2e.data_folder(gui) / "surveys", questionnaire_drafts.Draft(
                title="Fictional", questions=[{"key": "tea", "kind": "yes_no", "prompt": "Tea in the morning?"}]))
            read, refused = pathlib.Path.read_text, [PermissionError("in use")] * 3

            def busy(path, *args, **kwargs):
                if refused:
                    raise refused.pop()
                return read(path, *args, **kwargs)

            with mock.patch.object(e2e, "time", gui.clock), mock.patch.object(pathlib.Path, "read_text", busy):
                self.assertEqual([one["title"] for one in e2e.saved_drafts(gui)], ["Fictional"])
            self.assertEqual(refused, [])

    def test_a_file_that_is_not_there_is_not_waited_for(self):
        clock = Clock()
        with mock.patch.object(e2e, "time", clock), self.assertRaises(FileNotFoundError):
            e2e.read_json(Path("nowhere") / "at all.json")
        self.assertEqual(clock.now, 0)


if __name__ == "__main__":
    unittest.main()
