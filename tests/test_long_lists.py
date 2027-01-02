"""A list that shows its first entries says how many more there are, and shows them.

Until 2026-12-31 the page Questionnaires listed twelve drafts and twenty
published versions of each kind, without a word. The thirteenth draft could not
be opened any more, and neither could the twenty-first questionnaire with its
answers. Synthetic data only.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import questionnaire_drafts as drafts  # noqa: E402
import survey_storage as store  # noqa: E402
from import_review import ReviewRecord  # noqa: E402
from test_dropped_items import Page, form_pdf  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

ASKED = [{"key": "tea", "kind": "yes_no", "prompt": "Tea in the morning (fictional)?"}]


class Base(unittest.TestCase):
    language = "en"

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def started(self) -> Workspace:
        self.ws = Workspace(1440, language=self.language, root=self.root)
        self.addCleanup(self.ws.close)
        return self.ws

    def rows(self, begins: str) -> int:
        return len({c.data for c in self.ws.find_all(begins)})

    def whole(self, button: str, rows: str, first: int, every: int) -> None:
        """``first`` of ``every`` rows are there, the button tells of the rest
        and brings it, and pressed again takes it away."""
        self.assertEqual(self.rows(rows), first)
        self.assertIn(f"({every - first})", str(self.ws.find(button).content))
        self.ws.click(button)
        self.assertEqual(self.rows(rows), every)
        self.ws.click(button)
        self.assertEqual(self.rows(rows), first)
        self.ws.click(button)


class QuestionnaireTests(Base):
    def test_every_draft_can_be_opened_and_deleted(self):
        for number in range(14):
            drafts.save(self.root / "surveys", drafts.Draft(title=f"Fictional draft {number}", questions=ASKED))
        ws = self.started()
        ws.app.navigate("questionnaires")
        ws.click("q-all")
        self.whole("q-drafts-rest", "q-draft-open-", 12, 14)
        ws.click("q-draft-open-13")
        self.assertEqual(ws.app.pages["questionnaires"].title, "Fictional draft 0")
        ws.click("q-all")
        for _ in range(2):
            ws.click("q-draft-delete-13" if ws.find_all("q-draft-delete-13") else "q-draft-delete-12")
            ws.click("q-draft-delete-confirm")
        self.assertEqual(self.rows("q-draft-open-"), 12)
        self.assertFalse(ws.find_all("q-drafts-rest"), "nothing more, no button")

    def test_every_published_questionnaire_can_be_reached(self):
        for number in range(22):
            store.create_survey(self.root / "surveys", f"Fictional survey {number}", "", ASKED)
        ws = self.started()
        ws.app.navigate("questionnaires")
        self.whole("q-published-rest", "survey-facts-", 20, 22)
        for number in range(22):
            self.assertTrue(ws.has_text(f"Fictional survey {number}"), number)

    def test_a_short_list_has_no_button(self):
        for number in range(12):
            drafts.save(self.root / "surveys", drafts.Draft(title=f"Fictional draft {number}", questions=ASKED))
        ws = self.started()
        ws.app.navigate("questionnaires")
        ws.click("q-all")
        self.assertEqual((self.rows("q-draft-open-"), ws.find_all("q-drafts-rest")), (12, []))


class ProjectTests(Base):
    def test_every_deleted_project_can_be_restored(self):
        ws = self.started()
        binding = ws.app.projects
        for number in range(12):
            info = binding.create(f"Fictional project {number}")
            ws.run(ws.app.hub.close())
            binding.store.delete(info.id)
        self.assertEqual(len(binding.deleted_projects()), 12)
        ws.app.navigate("home")
        ws.expand("project-deleted")
        self.whole("project-deleted-rest", "project-undelete-", 10, 12)


class ImportTests(Base):
    def test_every_unfinished_review_can_be_continued(self):
        ws = self.started()
        page = ws.app.pages["import"]
        kept = [ReviewRecord(sha256=f"{number:064x}", filename=f"fictional_{number}.pdf") for number in range(10)]
        with mock.patch.object(page, "resume_offers", return_value=kept):
            ws.app.navigate("import")
            self.whole("imp-resume-rest", "imp-resume-discard-", 8, 10)


class DataTests(Base):
    def test_every_column_with_several_answers_can_be_split(self):
        """A form with eight questions of this kind is nothing unusual."""
        import pandas as pd

        ws = self.started()
        cells = ["Bus; Tram", "Tram", "Bus", "Train; Bus", "Bus; Tram; Train", "Train"] * 4
        ws.app.session.set_dataset(pd.DataFrame({f"way_{n}": cells for n in range(8)} | {"age": range(24)}), "invented.csv")
        ws.app.navigate("data")
        ws.segment("data-view", "data-view-answers")
        self.assertEqual(len(ws.app.pages["data"].answers.offers()[1]), 8)
        self.whole("answers-split-rest", "answers-split-way_", 6, 8)


class HomeTests(Base):
    def test_every_study_whose_time_is_over_is_named(self):
        import survey_keeping

        ws = self.started()
        over = [(SimpleNamespace(title=f"Fictional survey {n}", survey_id=f"s{n}"),
                 SimpleNamespace(state="over", until="2026-01-01", days=0)) for n in range(7)]
        with mock.patch.object(survey_keeping, "due", return_value=over):
            ws.app.navigate("home")
            self.assertTrue(ws.has_text("Fictional survey 4") and not ws.has_text("Fictional survey 5"))
            self.assertIn("(2)", str(ws.find("home-due-rest").content))
            ws.click("home-due-rest")
            self.assertTrue(ws.has_text("Fictional survey 5") and ws.has_text("Fictional survey 6"))


class LineTests(Page):
    language = "en"

    def test_every_line_that_is_in_no_form_can_be_read_and_added(self):
        """The page asks to check that no item is among them."""
        self.open(form_pdf(20))
        ws, page = self.ws, self.page
        page.session.asides = tuple((1, f"{number}. A line like an item.") for number in range(75))
        ws.click("imp-step-source")
        page.opened.add("imp-asides")
        ws.app.render()
        self.assertEqual(len(ws.find_all("imp-aside-add-")), 60)
        self.assertIn("(15)", str(ws.find("imp-asides-rest").content))
        ws.click("imp-asides-rest")
        self.assertEqual(len(ws.find_all("imp-aside-add-")), 75)


del Page        # its own module runs it


if __name__ == "__main__":
    unittest.main()
