"""D42: the packaged-program journey `several-answers`, on the harness.

`tools/windows_gui_e2e.py` drives the real Windows program by the texts UI
Automation exposes. This test runs the journey's own code on the workspace
harness (`harness_gui`): each text it waits for and each control it presses
are there, and the numbers of the page, the project's database and the Word
file are those that the driver counts itself from the CSV. Synthetic data
only.
"""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests", ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from harness_gui import HarnessGui, run_journey  # noqa: E402
from test_stage368_acceptance import folder_of  # noqa: E402
import windows_gui_e2e as e2e  # noqa: E402  (imports nothing Windows-only)


class CountsOfTheDriverTests(unittest.TestCase):
    """The driver's own count, on tables small enough to count by eye."""

    def test_who_answered_and_what_was_selected(self):
        count = e2e.count_answers_here(
            [{"A": True, "B": False}, {"A": True, "B": True}, {"A": False, "B": False}, None],
            ["A", "B"], rows=6)
        self.assertEqual(count["people"], {"rows": 6, "asked": 4, "no_answer": 1, "incomplete": 0,
                                           "answered": 3, "nothing": 1})
        self.assertEqual((count["n"], count["responses"]), ({"A": 2, "B": 1}, 3))

    def test_a_comma_in_brackets_belongs_to_the_answer(self):
        self.assertEqual(e2e.cell_answers("Shop, Delivery (courier, parcel locker), Returns"),
                         ["Shop", "Delivery (courier, parcel locker)", "Returns"])
        self.assertEqual(e2e.cell_answers(""), [])

    def test_wilson_s_interval_against_statsmodels(self):
        from statsmodels.stats.proportion import proportion_confint

        for k, n in ((3, 133), (68, 133), (0, 20), (150, 150)):
            low, high = proportion_confint(k, n, method="wilson")
            self.assertEqual(e2e.wilson_here(k, n), f"[{100 * low:.1f}, {100 * high:.1f}]")


class SeveralAnswersJourneyTests(unittest.TestCase):
    """The journey's own code, on the harness (`harness_gui`)."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        cls.work = cls.root / "work"
        cls.work.mkdir()
        cls.gui = HarnessGui(cls.root)
        cls.addClassCleanup(lambda: cls.gui.ws.close())
        cls.journey = run_journey("several-answers", cls.gui, cls.work)
        students, customers = e2e.answers_files(cls.work)
        cls.students = e2e.student_questions(students)
        cls.questions = {**cls.students, **e2e.customer_questions(customers)}

    def test_it_reaches_its_end(self):
        self.assertEqual([step["step"] for step in self.journey.steps if not step["ok"]], [])
        self.assertIn("after the restart", self.journey.steps[-1]["step"])

    def test_it_does_where_windows_lists_the_whole_page(self):
        with tempfile.TemporaryDirectory() as folder:
            gui = HarnessGui(Path(folder), near=1_000_000)
            try:
                journey = run_journey("several-answers", gui, Path(folder) / "work")
            finally:
                gui.ws.close()
        self.assertEqual(journey.facts["counted_here"], self.journey.facts["counted_here"])

    def test_what_it_counts_itself(self):
        """The numbers of the files in examples/, for a reader of this test."""
        self.assertEqual([(question, count["people"]["answered"], count["responses"])
                          for question, count in self.questions.items()],
                         [("Where did you look for literature last month?", 133, 328),
                          ("Why do you work?", 79, 135), (e2e.IMPROVE, 150, 156),
                          (e2e.SERVICES, 146, 319)])
        counted = self.journey.facts["counted_here"]
        self.assertEqual(counted, {q: c["n"] for q, c in self.questions.items()})
        self.assertEqual(counted["Why do you work?"]["To pay for living"], 69)

    def test_one_changed_number_stops_it(self):
        """The journey over the response form passed while the form lost what
        was typed (D43), because it did not compare what was stored."""
        import shutil
        import sqlite3

        from docx import Document

        report = self.work / "changed.docx"
        shutil.copy(self.work / "several_answers.docx", report)
        e2e.check_answers_report(report, self.students)
        document = Document(str(report))
        cell = next(row.cells[1] for table in document.tables for row in table.rows
                    if row.cells[0].text == "Course materials")
        self.assertEqual(cell.text, "84")
        cell.paragraphs[0].runs[0].text = "85"
        document.save(str(report))
        with self.assertRaises(e2e.StepFailure):
            e2e.check_answers_report(report, self.students)

        copy = self.root / "copy"
        shutil.copytree(self.root / "projects", copy / "projects")
        e2e.check_stored_answers(folder_of(copy), self.questions)
        database = e2e.project_database(folder_of(copy), e2e.ANSWERS_PROJECT)
        connection = sqlite3.connect(database)
        with connection:
            connection.execute("UPDATE runs SET tables = replace(tables, '\"84\"', '\"85\"')")
        connection.close()
        with self.assertRaises(e2e.StepFailure):
            e2e.check_stored_answers(folder_of(copy), self.questions)


if __name__ == "__main__":
    unittest.main()
