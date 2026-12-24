"""D46: the packaged-program journey `portable-questionnaire`, on the harness.

The journey's own code (`tools/windows_gui_e2e.py`) runs on the stand-in
window (`harness_gui`): each text it waits for and each control it presses
are there, in a page that scrolls in parts and under dialogs, and what it
reads from the file and the storage is what it expects. Synthetic data only.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests", ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from harness_gui import HarnessGui, run_journey  # noqa: E402
import questionnaire_file as qf  # noqa: E402
import windows_gui_e2e as e2e  # noqa: E402  (imports nothing Windows-only)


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
