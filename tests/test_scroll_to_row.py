"""Scrolling to a row after the page was changed (docs D51).

The window takes a change in at once and lays it out with a later frame. A
scroll that came sooner went by the old layout: moving down the items of an
import in the desktop window, the open item was a whole editor too high every
time. How long the frame takes depends on the computer, so the window itself
says when it has laid the change out.
"""

import asyncio
from types import SimpleNamespace
import unittest
from unittest import mock

from workspace_harness import Workspace

import workspace_shell


class Window:
    """What scrolls on screen, and the strip that tells when a change has been
    laid out. It lays out what it has taken in with its next frame, which comes
    late, as on a busy computer; what it reports is on its way for a while."""

    FRAME, WAY = 0.12, 0.03

    def __init__(self, app, **tops):
        self.app, self.tops, self.at, self.asked = app, tops, None, []
        self.changed, self.strip, self.frame = None, None, None

    def change(self, **tops):
        self.changed = tops
        self.draw()

    def update_strip(self):
        self.strip = self.app._strip.height
        self.draw()

    def draw(self):
        if self.frame is None:
            self.frame = asyncio.get_running_loop().call_later(self.FRAME, self.lay_out)

    def lay_out(self):
        self.frame = None
        if self.changed is not None:
            self.tops, self.changed = self.changed, None
        if self.strip is not None:
            height, self.strip = self.strip, None
            asyncio.get_running_loop().call_later(self.WAY, lambda: asyncio.ensure_future(
                self.app._strip_laid_out(SimpleNamespace(height=height))))

    async def scroll_to(self, *, scroll_key, duration=0):
        self.asked.append((scroll_key, duration))
        self.at = self.tops.get(scroll_key, self.at)


class ScrollToRowTests(unittest.TestCase):
    def setUp(self):
        self.ws = Workspace()
        self.addCleanup(self.ws.close)
        self.app = self.ws.app

    def run_in(self, window, *steps, limit: float = 0.6):
        """The steps, one right after the other, as a click makes them; a number
        is a pause in seconds."""
        async def go():
            done, tasks = 0, []
            for step in steps:
                if isinstance(step, float):
                    await asyncio.sleep(step)
                    continue
                step()
                asked, done = self.ws.page.tasks[done:], len(self.ws.page.tasks)
                tasks += [asyncio.ensure_future(handler(*args, **how))
                          for handler, args, how in asked]
            await asyncio.gather(*tasks)

        self.ws.page.tasks.clear()
        with mock.patch.object(type(self.app), "scroll_control", window), \
                mock.patch.object(self.app._strip, "update", window.update_strip), \
                mock.patch.object(workspace_shell, "LAYOUT_LIMIT", limit):
            asyncio.run(go())
        self.assertEqual(self.app._awaited, {})
        return window

    def test_the_window_as_the_test_has_it(self):
        """Asked at once, it goes to where the row stood before."""
        async def go(window):
            window.change(row=380)
            await window.scroll_to(scroll_key="row")
            return window.at

        self.assertEqual(asyncio.run(go(Window(self.app, row=907))), 907)

    def test_a_row_is_found_where_it_stands_after_the_change(self):
        window = Window(self.app, row=907)
        self.run_in(window, lambda: window.change(row=380), lambda: self.app.reveal("row"))
        self.assertEqual((window.at, window.asked), (380, [("row", 150)]))

    def test_a_row_that_was_not_there_before(self):
        window = Window(self.app)
        self.run_in(window, lambda: window.change(new=500), lambda: self.app.scroll_to_key("new"))
        self.assertEqual((window.at, window.asked), (500, [("new", 250)]))

    def test_only_the_last_row_asked_for(self):
        """A key held down: many changes in one frame, and one scroll."""
        window, steps = Window(self.app), []
        for number in range(1, 9):
            steps += [lambda n=number: window.change(**{f"row{n}": 38 * n}),
                      lambda n=number: self.app.reveal(f"row{n}")]
        self.run_in(window, *steps)
        self.assertEqual((window.at, window.asked), (304, [("row8", 150)]))

    def test_the_answer_to_an_earlier_change_is_not_taken_for_this_one(self):
        """The report of the first change arrives while the window still has the
        second one before it."""
        window = Window(self.app, row=907)
        self.run_in(window, lambda: window.change(row=380), lambda: self.app.reveal("row"),
                    Window.FRAME + 0.01, lambda: window.change(row=418),
                    lambda: self.app.reveal("row"))
        self.assertEqual((window.at, window.asked), (418, [("row", 150)]))

    def test_every_change_gives_the_strip_another_height(self):
        """The same height twice would not be reported."""
        window, heights = Window(self.app, row=1), []

        def seen():
            heights.append(self.app._strip.height)

        with mock.patch.object(Window, "FRAME", 0.001), mock.patch.object(Window, "WAY", 0.0):
            for _ in range(62):
                self.run_in(window, lambda: self.app.reveal("row"), 0.005, seen)
        self.assertTrue(all(a != b for a, b in zip(heights, heights[1:])), heights)
        self.assertEqual((min(heights), max(heights)), (1, 60))

    def test_another_page_was_opened_meanwhile(self):
        window = Window(self.app, row=907)
        self.run_in(window, lambda: self.app.reveal("row"), 0.01,
                    lambda: setattr(self.app, "route", "data"))
        self.assertEqual(window.asked, [])

    def test_a_window_that_does_not_draw(self):
        """Minimized, or not there: the scroll is asked for all the same."""
        window = Window(self.app, row=907)
        with mock.patch.object(window, "draw", lambda: None):
            self.run_in(window, lambda: self.app.reveal("row"), limit=0.05)
        self.assertEqual(window.asked, [("row", 150)])

    def test_the_strip_is_above_the_page_once(self):
        page = SimpleNamespace(overlay=[], controls=[], add=lambda *c: None)
        with mock.patch.object(self.app, "page", page), mock.patch.object(self.app, "render"), \
                mock.patch.object(self.app, "adopt_classic_dataset"):
            self.app.mount()
            self.app.mount()
        self.assertEqual([c.data for c in page.overlay], ["workspace-strip"])
        self.assertIsNone(page.overlay[0].bgcolor)


if __name__ == "__main__":
    unittest.main()
