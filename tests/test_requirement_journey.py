"""D54: the packaged-program journey of one's own requirements, on the harness.

The journey's own code (`tools/windows_gui_e2e.py`) runs on the stand-in window
(`harness_gui`): each text it waits for and each control it presses are there,
and what it reads from the profile, the project and the Word file is what it
expects. A Linux harness is no Windows test: that is the journey in CI. The
guides are invented (`requirement_fixtures`).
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


class OwnRequirementsJourneyTests(unittest.TestCase):
    def test_from_a_document_to_a_report_that_can_be_made_again(self):
        with tempfile.TemporaryDirectory() as folder:
            gui = HarnessGui(Path(folder))
            self.addCleanup(lambda: gui.ws.close())
            work = Path(folder) / "work"
            work.mkdir()
            journey = run_journey("requirements-own", gui, work)
        self.assertEqual([s["step"] for s in journey.steps if not s["ok"]], [])
        self.assertEqual(journey.facts["corrected"]["read"], 15, "what the document says stays")
        self.assertEqual(journey.facts["layout"], {"left": 30, "right": 25.4, "top": 25.4, "bottom": 25.4, "spacing": 1.5},
                         "a contradiction nobody settled changes nothing")
        self.assertEqual(journey.facts["word_report"], {"margins": [30, 25.4, 25.4, 25.4], "spacing": 1.5})


if __name__ == "__main__":
    unittest.main()
