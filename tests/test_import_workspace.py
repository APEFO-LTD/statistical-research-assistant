"""The import review fills the window (docs D45): the source and what was read
from it scroll side by side, the open item is marked on its page, and the
steps, what is still open and the main action stay in sight. Synthetic
documents only."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import flet as ft  # noqa: E402

from synthetic_documents import numbered_items_pdf  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

COUNT = 45                                          # two pages of thirty


class ImportWorkspaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = numbered_items_pdf(COUNT)

    def review(self, width: int = 1440, height: int = 900, language: str = "en"):
        ws = Workspace(width, language=language)
        self.addCleanup(ws.close)
        ws.page.height = height
        ws.app.navigate("import")
        page = ws.app.pages["import"]
        ws.run(page.open_bytes(self.document, "synthetic_45_items.pdf"))
        return ws, page

    def test_the_source_stands_beside_the_items_on_a_usual_screen(self):
        """1366 pixels with the open sidebar: the two were below each other."""
        ws, page = self.review(1366, 690)
        self.assertTrue(page.fills)
        ws.click("imp-step-items")
        self.assertIsNone(ws.app.page_control.scroll, "the page does not scroll")
        self.assertIs(ws.app.scroll_control, page.scroll_area)
        self.assertEqual(page.scroll_area.scroll, ft.ScrollMode.AUTO)
        inside = ws.controls(page.scroll_area)
        self.assertIn(ws.find("imp-item-0"), inside)
        for name in ("imp-steps", "imp-status", "imp-filter", "imp-source", "imp-create-draft"):
            self.assertNotIn(ws.find(name), inside, f"{name} stays in sight")
        self.assertIn(f"{COUNT} items", ws.find("imp-counts").value)

    def test_a_low_or_narrow_window_scrolls_the_whole_page(self):
        for width, height in ((1366, 560), (1000, 900)):
            ws, page = self.review(width, height)
            ws.click("imp-step-items")
            self.assertFalse(page.fills, (width, height))
            self.assertIs(ws.app.scroll_control, ws.app.page_control)
            self.assertEqual(ws.app.page_control.scroll, ft.ScrollMode.AUTO)
            self.assertTrue(ws.find("imp-source") and ws.find("imp-item-0"))
        # A window that becomes higher is laid out again.
        ws, page = self.review(1366, 560)
        ws.page.height = 900
        ws.app._on_resize()
        self.assertTrue(page.fills)
        self.assertIsNone(ws.app.page_control.scroll)

    def test_the_open_item_is_marked_where_it_stands_in_the_source(self):
        ws, page = self.review()
        ws.click("imp-step-items")
        self.assertFalse(ws.find_all("imp-source-mark"))
        tops = []
        for index in (0, 1, 29, 31):
            ws.click(f"imp-item-{index}")
            mark = ws.find("imp-source-mark")
            image = next(c for c in ws.controls(ws.find("imp-source")) if isinstance(c, ft.Image))
            self.assertTrue(0 < mark.top < image.height and 0 < mark.left < image.width)
            self.assertLess(mark.height, 40, "one line of the page")
            tops.append((page.page_number, mark.top))
        self.assertEqual(tops, sorted(tops), "further down, or on the next page")
        self.assertEqual([number for number, _ in tops], [1, 1, 1, 2])
        # Another page of the source is only looked at: nothing is marked there.
        page._page(-1)
        self.assertFalse(ws.find_all("imp-source-mark"))

    def test_a_larger_source_keeps_the_mark_on_the_line(self):
        ws, page = self.review()
        ws.click("imp-step-items")
        ws.click("imp-item-4")

        def share():
            image = next(c for c in ws.controls(ws.find("imp-source")) if isinstance(c, ft.Image))
            return image.width, round((ws.find("imp-source-mark").top + 4) / image.height, 3)

        width, place = share()
        ws.click("imp-source-size")
        larger, same = share()
        self.assertGreater(larger, width * 1.3)
        self.assertEqual(place, same)
        ws.click("imp-source-size")
        self.assertEqual(share(), (width, place))

    def test_the_answers_are_named_and_the_respondents_view_is_opened_on_request(self):
        ws, page = self.review()
        ws.click("imp-step-items")
        ws.click("imp-item-2")
        self.assertIn("Almost never", ws.find("imp-answers").value)
        groups = [c for c in ws.controls() if isinstance(c, ft.RadioGroup)]
        self.assertEqual(groups, [])
        ws.expand("imp-preview")
        ws.app.render()
        self.assertEqual(len([c for c in ws.controls() if isinstance(c, ft.RadioGroup)]), 1)
        ws.click("imp-item-3")
        self.assertTrue([c for c in ws.controls() if isinstance(c, ft.RadioGroup)],
                        "it stays open for the next item")

    def test_the_draft_knows_its_source(self):
        ws, page = self.review()
        scheme = page.session.instrument.schemes[0]
        ws.click("imp-step-scale")
        ws.check(f"scale-{scheme.id}-structure")
        ws.check(f"scale-{scheme.id}-numeric")
        ws.click(f"scale-{scheme.id}-apply")
        ws.click("imp-step-confirm")
        for key in ("version", "rights", "items"):
            ws.check(f"imp-check-{key}")
        sha = page.sha
        ws.click("imp-create-draft")
        builder = ws.app.pages["questionnaires"]
        source = builder.about["source"]
        self.assertEqual((source["file"], source["sha256"], source["pages"], source["confirmed"]),
                         ("synthetic_45_items.pdf", sha, [1, 2], ["items", "rights", "version"]))
        survey = builder._publish()
        self.assertEqual(survey.about["source"], source)


if __name__ == "__main__":
    unittest.main()
