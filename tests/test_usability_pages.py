"""The materials for a trial with people (docs/USABILITY_TRIAL_D57.md)."""

from __future__ import annotations

from pathlib import Path
import re
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import questionnaire_flow as flow  # noqa: E402
import questionnaire_presentation as qp  # noqa: E402
import usability_pages as pages  # noqa: E402


class PagesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        cls.files = pages.write(cls.folder)

    def test_everything_that_the_document_names_is_made(self):
        names = {path.name for path in self.files}
        self.assertEqual(names, {"index.html", *(f"{letter}_{language}.html" for letter in "ABCD" for language in ("en", "lv", "ru")),
                                 *(f"observer_sheet_{language}.docx" for language in ("en", "lv", "ru"))})
        self.assertEqual(set(re.findall(r'href="([^"]+)"', (self.folder / "index.html").read_text(encoding="utf-8"))), {name for name in names if re.match(r"[A-D]_", name)})

    def test_the_pages_are_previews_that_keep_nothing(self):
        for path in self.files:
            if re.match(r"[A-D]_", path.name):
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("sayviq-collection", re.search(r'id="study">(.*?)</script>', text, re.S)[1], path.name)
                self.assertIn('"preview":true', re.search(r'id="study">(.*?)</script>', text, re.S)[1].replace(" ", ""), path.name)

    def test_the_same_questionnaire_in_three_languages_and_four_ways(self):
        shape = [[(q["key"], q["kind"], len(q.get("options") or q.get("value_labels") or ())) for q in pages.questions(language)] for language in pages.LANGUAGES]
        self.assertEqual((shape[0], len(shape[0])), (shape[1], 16))
        self.assertEqual(shape[0], shape[2])
        asked = pages.questions("en")
        self.assertEqual([len(flow.screens(asked, qp.checked(way, asked))) for way in pages.WAYS.values()], [3, 3, 16, 3])

    def test_it_hands_out_and_takes_nothing(self):
        server = pages.serve(self.folder, 0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        address = f"http://127.0.0.1:{server.server_port}"
        with urllib.request.urlopen(f"{address}/B_lv.html") as answer:
            self.assertIn("Izdomāts pētījums", answer.read().decode("utf-8"))
        for request in (urllib.request.Request(address + "/", data=b"x"), urllib.request.Request(address + "/../tools/")):
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(request)

    def test_nothing_is_claimed_that_nobody_did(self):
        text = (ROOT / "docs" / "USABILITY_TRIAL_D57.md").read_text(encoding="utf-8")
        self.assertIn("**Prepared, not done.**", text)
        self.assertIn("*None yet.*", text)
        self.assertGreaterEqual(text.count("*pending"), 9)


if __name__ == "__main__":
    unittest.main()
