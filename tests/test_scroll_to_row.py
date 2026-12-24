"""Scrolling to a row after the page was changed (docs D51).

The window takes a change in at once and lays it out with its next frame. A
scroll that came in between went by the old layout: moving down the items of an
import, the open item was a whole editor too high one time in three.
"""

import asyncio
import unittest
from unittest import mock

from workspace_harness import Workspace

import workspace_shell


class Window:
    """What scrolls on screen: it answers in order, and lays a change out only
    with its next frame."""

    FRAME = 1 / 60

    def __init__(self, **tops):
        self.tops, self.at, self.asked = tops, None, []

    def change(self, **tops):
        asyncio.get_running_loop().call_later(self.FRAME, setattr, self, "tops", tops)

    async def scroll_to(self, *, scroll_key=None, delta=None, duration=0):
        self.asked.append((scroll_key, delta, duration))
        if scroll_key is not None:
            self.at = self.tops.get(scroll_key, self.at)


class Unmoving(Window):
    """A page that does not scroll by itself: only a key finds its place."""

    async def scroll_to(self, **where):
        if where.get("delta") is not None:
            raise RuntimeError("the client has nothing to scroll by")
        await super().scroll_to(**where)


class ScrollToRowTests(unittest.TestCase):
    def setUp(self):
        self.ws = Workspace()
        self.addCleanup(self.ws.close)
        self.app = self.ws.app

    def run_in(self, window, *steps):
        """The steps, one right after the other, as a click makes them."""
        async def go():
            for step in steps:
                step()
            tasks = [asyncio.ensure_future(handler(*args, **how))
                     for handler, args, how in self.ws.page.tasks]
            await asyncio.gather(*tasks)

        self.ws.page.tasks.clear()
        with mock.patch.object(type(self.app), "scroll_control", window):
            asyncio.run(go())
        return window

    def test_the_window_as_the_test_has_it(self):
        """Asked at once, it goes to where the row stood before."""
        async def go(window):
            window.change(row=380)
            await window.scroll_to(scroll_key="row")
            return window.at

        self.assertEqual(asyncio.run(go(Window(row=907))), 907)

    def test_a_row_is_found_where_it_stands_after_the_change(self):
        window = Window(row=907)
        self.run_in(window, lambda: window.change(row=380), lambda: self.app.reveal("row"))
        self.assertEqual(window.at, 380)
        self.assertEqual(window.asked, [(None, 0, 0), ("row", None, 150)])

    def test_a_row_that_was_not_there_before(self):
        window = Window()
        self.run_in(window, lambda: window.change(new=500), lambda: self.app.scroll_to_key("new"))
        self.assertEqual(window.at, 500)

    def test_a_slow_window(self):
        """It has the time of three frames."""
        self.assertGreaterEqual(workspace_shell.NEXT_FRAME, 3 * Window.FRAME)

    def test_only_the_last_row_asked_for(self):
        window = Window(first=100, second=200)
        self.run_in(window, lambda: self.app.reveal("first"), lambda: self.app.reveal("second"))
        self.assertEqual([key for key, _, _ in window.asked if key], ["second"])

    def test_another_page_was_opened_meanwhile(self):
        window = Window(row=907)

        async def go():
            asked = asyncio.ensure_future(self.app._scroll_to_section("row"))
            await asyncio.sleep(0)
            self.app.navigate("data")
            await asked

        with mock.patch.object(type(self.app), "scroll_control", window):
            asyncio.run(go())
        self.assertIsNone(window.at)

    def test_a_page_that_does_not_scroll_by_itself(self):
        window = Unmoving(row=300)
        self.run_in(window, lambda: self.app.reveal("row"))
        self.assertEqual(window.at, 300)


if __name__ == "__main__":
    unittest.main()
