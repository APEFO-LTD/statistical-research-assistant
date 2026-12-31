"""The judge of a start on a Mac (tools/check_macos_app.py), without a Mac:
which window is the program's, and what counts as a start."""

from __future__ import annotations

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import check_macos_app as mac  # noqa: E402

WINDOW = {"id": 7, "owner": "Flet", "pid": 70, "title": "", "layer": 0, "width": 1200, "height": 720}
RIGHT = {"outcome": "ok", "workspace_present": True, "splash_present": False, "failure_present": False}


class WindowTests(unittest.TestCase):
    def test_the_window_that_came_with_the_start_is_the_programs(self):
        finder = {**WINDOW, "id": 1, "owner": "Finder", "width": 3000}
        bar = {**WINDOW, "id": 8, "layer": 25, "width": 3000}
        panel = {**WINDOW, "id": 9, "width": 300, "height": 200}
        self.assertEqual(mac.of_the_program([finder], [finder, bar, panel, WINDOW]), WINDOW)
        self.assertIsNone(mac.of_the_program([finder], [finder, bar, panel]))

    def test_a_packaged_program_has_one_file_to_start(self):
        with TemporaryDirectory() as folder:
            inside = Path(folder) / "Program.app" / "Contents" / "MacOS"
            inside.mkdir(parents=True)
            with self.assertRaises(SystemExit):
                mac.command(str(inside.parents[1]))
            (inside / "Program").write_text("")
            (inside / "Program").chmod(0o755)
            self.assertEqual(mac.command(str(inside.parents[1])), [str(inside / "Program")])


class VerdictTests(unittest.TestCase):
    def test_a_start_is_right_only_when_everything_is(self):
        light, black = (.01, 240.0), (.99, 3.0)
        self.assertEqual(mac.errors(RIGHT, WINDOW, light, 0, 240), [])
        for case, said in (((({}), WINDOW, light), "said nothing"), (({**RIGHT, "outcome": "failed"}, WINDOW, light), "startup outcome"),
                           (({**RIGHT, "workspace_present": False}, WINDOW, light), "workspace is not on screen"),
                           (({**RIGHT, "splash_present": True}, WINDOW, light), "still on the screen"), ((RIGHT, None, light), "no window"),
                           ((RIGHT, WINDOW, None), "no picture"), ((RIGHT, WINDOW, black), "not the light interface")):
            with self.subTest(said=said):
                found = mac.errors(*case, 1, 240)
                self.assertEqual(len(found), 1, found)
                self.assertIn(said, found[0])


if __name__ == "__main__":
    unittest.main()
