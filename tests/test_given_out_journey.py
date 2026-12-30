"""D56B: the packaged-program journey *given-out* on the harness.

The journey's own code (``tools/windows_gui_e2e.py``) runs on the stand-in
window (``harness_gui``): each text it waits for and each control it presses
are there, and what it reads from the files and the storage is what it
expects. **This is no run on Windows.** Synthetic data only.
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

import secret_store  # noqa: E402
import windows_gui_e2e as e2e  # noqa: E402  (imports nothing Windows-only)
from harness_gui import HarnessGui, run_journey  # noqa: E402
from test_survey_keys import FakeStore  # noqa: E402


class GivenOutJourneyTests(unittest.TestCase):
    def test_from_the_file_of_a_questionnaire_to_two_responses(self):
        """Beside a questionnaire that an earlier journey published."""
        store = FakeStore()
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(secret_store, "_BACKEND", store):
            gui = HarnessGui(Path(folder))
            self.addCleanup(lambda: gui.ws.close())
            work = Path(folder) / "work"
            work.mkdir()
            walked = [run_journey(name, gui, work) for name in ("portable-questionnaire", "given-out")]
        for journey in walked:
            self.assertEqual([s["step"] for s in journey.steps if not s["ok"]], [])
        self.assertEqual(len(walked[1].steps), 8)
        self.assertGreater(walked[1].facts["page"]["bytes"], 40_000)
        self.assertEqual(store.kept, {}, "the key of the trial is taken away again")

    def test_it_says_that_it_has_not_run_on_windows(self):
        """To be taken out with the first run in the hosted checks, and then
        here and in the status document at the same time."""
        self.assertIn("not run then", e2e.journey_given_out.__doc__)
        status = (ROOT / "docs" / "product" / "sai" / "IMPLEMENTATION_STATUS.md").read_text(encoding="utf-8")
        self.assertIn("The journey *given-out* has not run on Windows", status)


if __name__ == "__main__":
    unittest.main()
