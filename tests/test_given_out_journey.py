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

import questionnaire_drafts  # noqa: E402
import secret_store  # noqa: E402
import windows_gui_e2e as e2e  # noqa: E402  (imports nothing Windows-only)
from harness_gui import HarnessGui, run_journey  # noqa: E402
from test_survey_keys import FakeStore  # noqa: E402


class GivenOutJourneyTests(unittest.TestCase):
    def test_from_the_file_of_a_questionnaire_to_two_responses(self):
        """Beside a questionnaire that an earlier journey published, and a
        draft of no project that another one left: on the installed program it
        was open after the restart instead of the last one (2026-12-31)."""
        store = FakeStore()
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(secret_store, "_BACKEND", store):
            gui = HarnessGui(Path(folder))
            self.addCleanup(lambda: gui.ws.close())
            work = Path(folder) / "work"
            work.mkdir()
            questionnaire_drafts.save(e2e.data_folder(gui) / "surveys", questionnaire_drafts.Draft(
                title="An older form about ordinary days", questions=[{"key": "tea", "kind": "yes_no", "prompt": "Tea in the morning?"}]))
            with mock.patch("page_preview.open_address") as opened:
                walked = [run_journey(name, gui, work) for name in ("portable-questionnaire", "given-out", "care-of-answers", "questionnaire-look")]
        for journey in walked:
            self.assertEqual([s["step"] for s in journey.steps if not s["ok"]], [])
        self.assertEqual([len(journey.steps) for journey in walked[1:]], [8, 8, 5])
        self.assertGreater(walked[1].facts["page"]["bytes"], 40_000)
        self.assertEqual(store.kept, {}, "the key of the trial is taken away again")


class BrowserTests(unittest.TestCase):
    def test_no_greeting_stands_in_front_of_the_page(self):
        """The first run of *questionnaire-look* on Windows: the browser was
        open and showed the greeting of Edge, because nobody had ever used it
        on that computer. The page behind it could not be seen."""
        for name, step in (("windows-gui-e2e.yml", "Researcher journeys on the packaged application"),
                           ("windows-installer.yml", "Researcher journeys on the installed program")):
            text = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
            self.assertLess(text.index("HideFirstRunExperience"), text.index(step), name)


if __name__ == "__main__":
    unittest.main()
