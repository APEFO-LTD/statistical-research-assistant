"""The place of a rule's sentence on the page of its document (docs D54)."""

from __future__ import annotations

from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import requirement_places as places  # noqa: E402
import requirement_store as store  # noqa: E402
from requirement_fixtures import pdf, scan  # noqa: E402

PAGE = ["Formatting", "Chapters begin on a new page and have a number of their own in the contents.",
        "The text must be set in Times New Roman, 12 pt, with a line spacing of 1.5 and with margins "
        "that are the same on every page of the work, from the first chapter to the last one.",
        "The left margin must be 30 mm.", "Tables have their title above them."]


def words(*lines):
    """Words as the page readers give them."""
    return [SimpleNamespace(text=text, line_id=str(row), box=(0.1 * n, 0.1 * row, 0.1 * n + 0.08, 0.1 * row + 0.05))
            for row, line in enumerate(lines) for n, text in enumerate(line.split())]


class PlaceTests(unittest.TestCase):
    def test_a_sentence_over_two_lines_has_two_boxes(self):
        found = places.lines_of(words("First. The left margin", "must be 30 mm. Last."), "The left margin must be 30 mm.")
        self.assertEqual([tuple(round(v, 2) for v in box) for box in found],
                         [(0.1, 0.0, 0.38, 0.05), (0.0, 0.1, 0.38, 0.15)])

    def test_hyphens_marks_and_accents_do_not_matter(self):
        self.assertEqual(len(places.lines_of(words("Darba pamat-", "tekstam jālieto 12 punktu burti."),
                                             "Darba pamat- tekstam jālieto 12 punktu burti")), 2)

    def test_a_note_in_the_middle_does_not_hide_it(self):
        long = "The text of the thesis must be set in one typeface and one size from the first page to the last page"
        found = places.lines_of(words("The text of the thesis must be set in one typeface 17 see the note below",
                                      "and one size from the first page to the last page"), long)
        self.assertEqual(len(found), 2)

    def test_the_first_part_of_a_sentence_that_goes_on_over_the_page(self):
        found = places.lines_of(words("Before.", "The margins of every page must be thirty millimetres"),
                                "The margins of every page must be thirty millimetres wide on the left side only.")
        self.assertEqual(len(found), 1)

    def test_what_is_not_there_is_not_marked(self):
        self.assertEqual(places.lines_of(words("Something else stands here."), "The left margin must be 30 mm."), [])
        self.assertEqual(places.lines_of([], "The left margin must be 30 mm."), [])
        self.assertEqual(places.lines_of(words("a b"), "a"), [])

    def test_on_a_page_of_a_pdf(self):
        data = pdf([PAGE])
        read = store.read_document("guide.pdf", data)
        for rule in read.rules:
            found = places.lines_of(places.words_on(data, rule.where["page"]), rule.words)
            with self.subTest(rule.kind):
                self.assertTrue(found)
                self.assertTrue(all(0 <= v <= 1 for box in found for v in box))
        left = next(rule for rule in read.rules if rule.kind == "margin_left")
        size = next(rule for rule in read.rules if rule.kind == "font_size")
        one, more = (places.lines_of(places.words_on(data, 1), rule.words) for rule in (left, size))
        self.assertEqual(len(one), 1)
        self.assertGreater(len(more), 1)
        self.assertGreater(one[0][1], more[-1][1], "it stands under the other sentence")

    def test_on_a_scanned_page(self):
        from research_library import ocr_available

        if not ocr_available():
            self.skipTest("no local OCR here")
        data = scan([PAGE])
        found = places.lines_of(places.words_on(data, 1, "eng"), "The left margin must be 30 mm.")
        self.assertEqual(len(found), 1)

    def test_a_page_far_into_a_long_document(self):
        import visual_survey_review as visual
        from unittest import mock

        data = pdf([["Guide"], PAGE])
        with mock.patch.object(visual, "MAX_PAGES", 1):
            found = places.lines_of(places.words_on(data, 2), "The left margin must be 30 mm.")
        self.assertEqual(len(found), 1)

    def test_signs_that_one_reader_does_not_know(self):
        found = places.lines_of(words("left margin 20 mm; right margin 20 mm; top margin 30 mm"),
                                "ð left margin – 20 mm; ï right margin – 20 mm; ñ top margin – 30 mm")
        self.assertEqual(len(found), 1)
        self.assertGreater(found[0][2], 0.9)

    def test_a_page_that_cannot_be_read_has_no_words(self):
        self.assertEqual(places.words_on(b"no pdf", 1), ())
        self.assertEqual(places.words_on(pdf([PAGE]), 9), ())


if __name__ == "__main__":
    unittest.main()
