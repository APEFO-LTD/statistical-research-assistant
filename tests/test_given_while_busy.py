"""What the researcher gives while the program is busy is not lost.

The window shows a tick or a choice at once and sends it: the field's new
value, then the event. While the program is busy with the one before, the
next ones wait. The page it draws then is the page as it knew it before
them, so it put their fields back, and a handler that read its field found
the old value. CI run 51383745323 (installer, journey import-scan-lv): three
confirmations ticked, the third one gone.

These tests give the messages to Flet's own session in the order in which
Flet's server gives them (``FletSocketServer.__on_message``: the values are
written as they arrive, the events run after). Synthetic data only.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
import warnings

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests", ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import flet as ft  # noqa: E402
from flet.controls.base_control import BaseControl  # noqa: E402
from flet.messaging.connection import Connection  # noqa: E402
from flet.messaging.protocol import configure_encode_object_for_msgpack  # noqa: E402
from flet.messaging.session import Session  # noqa: E402
from flet.pubsub.pubsub_hub import PubSubHub  # noqa: E402
import msgpack  # noqa: E402

from synthetic_documents import numbered_items_pdf  # noqa: E402
from user_settings import UserSettings, path_for  # noqa: E402
import workspace_components as wc  # noqa: E402
from workspace_shell import ClassicBridge, WorkspaceApp  # noqa: E402
import workspace_tokens as tk  # noqa: E402


class _Window(Connection):
    """The window's end of the connection. What it is sent is packed as
    Flet's server packs it: the next page is compared with that."""

    def __init__(self, loop):
        super().__init__()
        self.loop, self.pubsubhub = loop, PubSubHub(loop=loop)
        self.encode = configure_encode_object_for_msgpack(BaseControl)

    def register(self) -> Session:
        session = Session(self)
        msgpack.packb(session.get_page_patch(), default=self.encode)
        return session

    def send_message(self, message):
        msgpack.packb([message.action, message.body], default=self.encode)

    def dispose(self):
        pass


class GivenWhileBusy:
    """The program on Flet's own session, and what a window sends it."""

    async def asyncSetUp(self):
        warnings.simplefilter("ignore")
        asyncio.get_running_loop().slow_callback_duration = 60      # no notes on slow tasks
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.session = _Window(asyncio.get_running_loop()).register()
        self.app = WorkspaceApp(self.session.page, bridge=ClassicBridge(survey_root=root / "surveys"),
                                language="en", settings=UserSettings.load(path_for(root),
                                                                          migrate=False))
        self.app.mount()

    def field(self, data: str):
        """The field on screen now (a page drawn again has new ones)."""
        found = [c for c in list(self.session.index.values()) if getattr(c, "data", None) == data]
        self.assertEqual(len(found), 1, data)
        return found[0]

    def give(self, data: str, value, event: str = "change"):
        """What the window sends when the researcher ticks or chooses."""
        control = self.field(data)
        self.session.apply_patch(control._i, {"value": value})
        return asyncio.create_task(self.session.dispatch_event(control._i, event, value))


class ConfirmationTests(GivenWhileBusy, unittest.IsolatedAsyncioTestCase):
    """A page that is drawn again after each tick or choice."""

    async def review(self):
        """Step 4 of the import of a questionnaire (with a text layer: no OCR)."""
        page = self.app.pages["import"]
        self.app.navigate("import")
        await page.open_bytes(numbered_items_pdf(12), "synthetic_12_items.pdf")
        page.step = "confirm"
        self.app.render()
        return page

    async def test_three_ticks_in_a_row_are_three_ticks(self):
        review = await self.review()
        boxes = [f"imp-check-{key}" for key in ("version", "rights", "items")]
        await asyncio.gather(*(self.give(box, True) for box in boxes))
        self.assertEqual({k: review.session.checks[k] for k in ("version", "rights", "items")},
                         {"version": True, "rights": True, "items": True})
        self.assertEqual([self.field(box).value for box in boxes], [True] * 3, "on the screen")

    async def test_the_last_word_counts(self):
        review = await self.review()
        await asyncio.gather(self.give("imp-check-version", True), self.give("imp-check-items", True),
                             self.give("imp-check-items", False))
        self.assertTrue(review.session.checks["version"])
        self.assertFalse(review.session.checks["items"])
        self.assertFalse(self.field("imp-check-items").value)

    async def test_two_choices_in_a_row_are_two_choices(self):
        self.assertTrue(await self.app.load_sample("sample_ancova.csv"))
        page = self.app.pages["analyze"]
        page.mode = "all"
        page._open_method("groups")
        self.app.navigate("analyze")
        fields = [self.field(f"form-{role}") for role in ("outcome", "group")]
        chosen = {f.data: next(o.key for o in f.options if o.key and o.key != f.value)
                  for f in fields}
        self.assertEqual([f.value for f in fields], [None, None])
        await asyncio.gather(*(self.give(data, key, "select") for data, key in chosen.items()))
        self.assertEqual({f"form-{role}": name for role, name in page.form_roles.items()}, chosen)
        self.assertEqual({data: self.field(data).value for data in chosen}, chosen, "on the screen")


SCALE = {"kind": "likert5", "value_labels": {str(i): f"Answer {i}" for i in range(1, 6)}}
QUESTIONS = [
    {"key": "stress", "prompt": "How stressed were you?", "required": True, **SCALE},
    {"key": "why", "prompt": "Why?", "kind": "short_text", "required": True,
     "condition": {"question": "stress", "operator": "greater", "value": 3}},
    {"key": "support", "prompt": "How much support did you have?", **SCALE},
    {"key": "sources", "prompt": "Where did you look?", "kind": "multiple_choice",
     "options": ["Library", "Search engine", "Journals", "None of these"],
     "none_option": "None of these"},
    {"key": "hours", "prompt": "Hours a week", "kind": "number"},
    {"key": "tired", "prompt": "Were you tired?", "kind": "yes_no",
     "condition": {"question": "hours", "operator": "greater", "value": 40}},
]


class ResponseFormTests(GivenWhileBusy, unittest.IsolatedAsyncioTestCase):
    """The form in which a response is given (Questionnaires → Collect). It
    made all its fields again after every letter and every tick: the window
    then had other fields, so of a typed answer only the first letter was
    kept, and answers given before the form was drawn again were lost. A
    question that depends on a scale's answer was never asked."""

    async def asyncSetUp(self):
        await super().asyncSetUp()
        from survey_storage import create_survey

        self.survey = create_survey(self.app.survey_root, "Fictional form", "", QUESTIONS)
        self.page = self.app.pages["questionnaires"]
        self.page._collect(self.survey)
        self.answers, self.submit = self.page._collect_state

    def asked(self) -> list[str]:
        return [q["key"] for q in QUESTIONS if self.field(f"preview-{q['key']}").visible]

    async def test_answers_given_quickly_are_all_kept(self):
        await asyncio.gather(self.give("answer-stress", "2"), self.give("answer-support", "4"),
                             self.give("answer-sources-Library", True),
                             self.give("answer-sources-Journals", True),
                             self.give("answer-hours", "12"))
        self.assertEqual(self.answers, {"stress": "2", "support": "4", "hours": "12",
                                        "sources": ["Library", "Journals"]})
        self.assertEqual([self.field(f"answer-{key}").value for key in ("stress", "support", "hours")],
                         ["2", "4", "12"], "on the screen")
        self.assertEqual([self.field(f"answer-sources-{o}").value for o in QUESTIONS[3]["options"]],
                         [True, False, True, False])

    async def test_a_field_stays_while_a_person_types(self):
        field = self.field("answer-hours")
        for typed in ("4", "45", "45.", "45.5"):
            await self.give("answer-hours", typed)
            self.assertIs(self.field("answer-hours"), field, "the caret would be lost")
        self.assertEqual(self.answers["hours"], "45.5")

    async def test_a_question_is_asked_where_its_condition_holds(self):
        self.assertEqual(self.asked(), ["stress", "support", "sources", "hours"])
        await self.give("answer-stress", "4")
        self.assertEqual(self.asked(), ["stress", "why", "support", "sources", "hours"])
        await self.give("answer-hours", "41")
        self.assertIn("tired", self.asked())
        await self.give("answer-hours", "4")
        self.assertNotIn("tired", self.asked())
        await self.give("answer-stress", "3")
        self.assertNotIn("why", self.asked())

    async def test_none_of_these_takes_the_others_back_and_they_it(self):
        def ticked():
            return [o for o in QUESTIONS[3]["options"] if self.field(f"answer-sources-{o}").value]

        await self.give("answer-sources-Library", True)
        await self.give("answer-sources-None of these", True)
        self.assertEqual((ticked(), self.answers["sources"]), (["None of these"],) * 2)
        await self.give("answer-sources-Journals", True)
        self.assertEqual((ticked(), self.answers["sources"]), (["Journals"],) * 2)
        await self.give("answer-sources-Journals", False)
        self.assertEqual((ticked(), self.answers["sources"]), ([], []))

    async def test_the_response_is_stored_as_it_was_given(self):
        from survey_storage import responses_dataframe

        await self.give("answer-stress", "5")
        await self.give("answer-why", "Exams and a move")
        await self.give("answer-sources-Search engine", True)
        self.submit()
        row = responses_dataframe(self.app.survey_root, self.survey.survey_id).iloc[0]
        self.assertEqual((row["stress"], row["why"]), (5, "Exams and a move"))


class GivenTests(unittest.TestCase):
    """The handler of one field."""

    def setUp(self):
        self.seen, self.drawn = [], 0

    def ui(self):
        def redraw():
            self.drawn += 1

        return wc.Ui(tk.palette("light"), redraw=redraw)

    def test_the_usual_event_reaches_the_handler_as_it_is(self):
        for control, handler in ((wc.checkbox(self.ui(), "Tick", True, self.seen.append), "on_change"),
                                 (wc.dropdown(self.ui(), "Choose", [("a", "A")], "a",
                                              self.seen.append), "on_select")):
            for data in (control.value, None):
                event = SimpleNamespace(control=control, data=data)
                getattr(control, handler)(event)
                self.assertIs(self.seen[-1], event)
        self.assertEqual(self.drawn, 0, "nothing is drawn twice")

    def test_a_field_that_was_put_back_is_read_as_it_was_left(self):
        box = wc.checkbox(self.ui(), "Tick", False, self.seen.append, data="box")
        box.on_change(SimpleNamespace(control=box, data=True))
        self.assertIs(self.seen[-1].control.value, True)
        self.assertEqual((self.seen[-1].control.data, self.seen[-1].control.label), ("box", "Tick"))
        self.assertFalse(box.value, "the field itself is not touched: the page is drawn again")
        self.assertEqual(self.drawn, 1)

    def test_a_handler_that_waits_is_awaited(self):
        async def slow(e):
            await asyncio.sleep(0)
            self.seen.append(e.control.value)

        field = wc.dropdown(self.ui(), "Choose", [("a", "A"), ("b", "B")], "a", slow)
        self.assertTrue(asyncio.iscoroutinefunction(field.on_select))
        asyncio.run(field.on_select(SimpleNamespace(control=field, data="b")))
        self.assertEqual((self.seen, self.drawn), (["b"], 1))

    def test_a_field_without_a_handler_has_none(self):
        self.assertIsNone(wc.checkbox(self.ui(), "Tick").on_change)
        self.assertIsNone(wc.dropdown(self.ui(), "Choose", [], None).on_select)


if __name__ == "__main__":
    unittest.main()
