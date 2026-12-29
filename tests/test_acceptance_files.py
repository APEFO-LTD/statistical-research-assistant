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
        cls.guides = {}
        for path in files.write(Path(cls.folder.name)):
            if path.name[0] >= "6":             # requirements (D54), no questionnaire
                cls.guides[path.name] = path.read_bytes()
                continue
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

    def test_the_guides_of_a_faculty_and_a_journal(self):
        """Scenarios 14, 17, 21 and 22 (D54)."""
        import requirement_apply as ra
        import requirement_store as store
        from requirement_rules import CONFIRMED, PROPOSED, Profile

        profile = Profile(name="Fictional")
        faculty = store.add_document(profile, store.read_document("6.pdf", self.guides["6_guide_of_a_faculty_ru.pdf"]))
        self.assertEqual((len(profile.rules), {r.state for r in profile.rules}), (26, {PROPOSED}))
        self.assertEqual({r.kind: r.value for r in profile.rules if r.kind in ("margin_left", "margin_right")},
                         {"margin_left": 30, "margin_right": 15})
        for rule in profile.rules:
            rule.decide(CONFIRMED)
        store.add_document(profile, store.read_document("7.pdf", self.guides["7_instructions_of_a_journal_en.pdf"]))
        self.assertEqual(len(ra.conflicts(profile)), 5)
        newer = store.read_document("9.pdf", self.guides["9_newer_guide_of_the_faculty_ru.pdf"])
        self.assertEqual(store.replace_document(profile, faculty, newer), {"same": 24, "changed": 1, "new": 1, "gone": 1})
        self.assertEqual({r.state for r in profile.active}, {PROPOSED})

    def test_a_scan_has_no_text_of_its_own(self):
        import requirement_store as store
        from research_library import LibraryError, ocr_available

        data = self.guides["8_scanned_guide_lv.pdf"]
        with self.assertRaises(LibraryError):
            store.read_document("8.pdf", data)
        ready, languages = ocr_available()
        if not ready or "lav" not in languages:
            self.skipTest("Latvian OCR is not installed here")
        self.assertGreaterEqual(len(store.read_document("8.pdf", data, ocr=True, ocr_language="lav").rules), 8)

    def test_the_checklist_names_every_file(self):
        for name in files.FILES:
            self.assertIn(name, CHECKLIST)

    def test_the_names_in_it_are_those_on_the_screen(self):
        shown = {re.sub(r"\s*\(?\{\w+\}\)?", "", text[0]).strip(" :") for text in T.values()}
        named = {name for piece in re.findall(r"(?<![*\w])\*([^*|\n]+)\*(?!\*)", CHECKLIST)
                 for name in piece.split(" → ")}
        named = {re.sub(r"\s*\(\d+\)$", "", name) for name in named}
        self.assertGreater(len(named), 25)
        self.assertEqual(named - shown - {"n", "M", "SD", "2, 4"}, set())


if __name__ == "__main__":
    unittest.main()
