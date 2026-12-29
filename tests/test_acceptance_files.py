"""The documents of the owner's checklist show what the checklist says
(docs/OWNER_ACCEPTANCE.md, D53)."""

from __future__ import annotations

from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import acceptance_files as files  # noqa: E402
import table_questionnaires as tq  # noqa: E402
from import_session import ImportSession  # noqa: E402
from item_levels import numbers_text, shown_number  # noqa: E402
from workspace_text import T  # noqa: E402

CHECKLIST = (ROOT / "docs" / "OWNER_ACCEPTANCE.md").read_text(encoding="utf-8")


class AcceptanceFilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.read = {}
        for path in files.write(Path(cls.folder.name)):
            session = ImportSession()
            session.open(path.read_bytes(), path.name)
            cls.read[path.name] = session

    def sizes(self, name: str) -> list[int]:
        return [len(form.questions) for form in self.read[name].instruments]

    def test_a_table_without_numbers(self):
        for kind in ("pdf", "docx"):
            name = f"1_table_without_numbers_ru.{kind}"
            with self.subTest(name):
                self.assertEqual(self.sizes(name), [9])
                self.assertEqual([x.text for x in self.read[name].review.plain], list(tq.ASKED["ru"]))
                self.assertIn(tq.THANKS["ru"], self.read[name].instrument.questions[-1].question["prompt"])

    def test_two_items_without_a_number(self):
        name = "2_two_items_without_a_number_en.pdf"
        self.assertEqual(self.sizes(name), [26])
        self.assertEqual(self.read[name].instrument.evidence.missing_items, (9, 21))

    def test_three_parts(self):
        self.assertEqual(self.sizes("3_three_parts_en.pdf"), [3, 12, 2])

    def test_reverse_keyed_items(self):
        form = self.read["4_reverse_keyed_items_lv.docx"].instrument
        self.assertEqual(len(form.questions), 12)
        self.assertEqual(numbers_text(form.questions, form.schemes[0].reverse_items), "2, 4")
        self.assertEqual(len(form.evidence.scoring_statements), 2)

    def test_numbers_of_two_levels(self):
        name = "5_numbers_of_two_levels_ru.docx"
        self.assertEqual(self.sizes(name), [8])
        self.assertEqual([shown_number(row) for row in self.read[name].instrument.questions],
                         ["1.1", "1.2", *(f"2.{k}" for k in range(1, 7))])

    def test_the_checklist_names_every_file(self):
        for name in files.FILES:
            self.assertIn(name, CHECKLIST)

    def test_the_names_in_it_are_those_on_the_screen(self):
        shown = {re.sub(r"\s*\(?\{\w+\}\)?", "", text[0]).strip() for text in T.values()}
        named = {name for piece in re.findall(r"(?<![*\w])\*([^*|\n]+)\*(?!\*)", CHECKLIST)
                 for name in piece.split(" → ")}
        named = {re.sub(r"\s*\(\d+\)$", "", name) for name in named}
        self.assertGreater(len(named), 25)
        self.assertEqual(named - shown - {"n", "M", "SD", "2, 4"}, set())


if __name__ == "__main__":
    unittest.main()
