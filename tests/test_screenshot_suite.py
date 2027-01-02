"""How the pictures of the workspace are judged (tools/workspace_screenshot_suite.py).

On one CI run a picture showed the loading screen: the browser without a
graphics card had delivered no later frame. The page is waited for now, and a
second browser is tried and named. A program that hangs still fails.
"""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from PIL import Image  # noqa: E402

from workspace_scenarios import READY  # noqa: E402
import workspace_screenshot_suite as suite  # noqa: E402


class PictureTests(unittest.TestCase):
    def problems(self, draw) -> list[str]:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "page.png"
            image = Image.new("RGB", (400, 400), "white")
            draw(image)
            image.save(path)
            return suite.check_image(path)

    def test_the_loading_screen_is_no_page(self):
        spot = lambda image: [image.putpixel((x, 200), (x, 90, 150)) for x in range(180, 220)]  # noqa: E731
        self.assertIn("loading screen?", " ".join(self.problems(spot)))
        self.assertIn("almost blank", " ".join(self.problems(lambda image: None)))

    def test_a_drawn_page(self):
        stripes = lambda image: [image.paste((y // 2, 255 - y // 2, 40), (0, y, 400, y + 4))  # noqa: E731
                                 for y in range(0, 400, 4)]
        self.assertEqual(self.problems(stripes), [])


class SecondBrowserTests(unittest.TestCase):
    LATE = "nothing drawn after 72 s; a second browser; drawn"

    def test_the_browser_was_stuck_and_the_program_was_not(self):
        self.assertEqual(suite.unfinished(self.LATE, f"{READY}\nsomething\n{READY}\n"), [])

    def test_a_program_that_hung_for_the_first_browser_fails(self):
        for output, said in (("", "0 time(s)"), (READY, "1 time(s)")):
            with self.subTest(said):
                self.assertIn(said, suite.unfinished(self.LATE, output)[0])

    def test_other_notes_say_nothing_about_the_program(self):
        for note in ("", "drawn only after 19 s", "Page crashed; a second browser; drawn"):
            with self.subTest(note):
                self.assertEqual(suite.unfinished(note, READY), [])


if __name__ == "__main__":
    unittest.main()
