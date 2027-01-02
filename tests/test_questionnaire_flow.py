"""Which screens a questionnaire has in each way of showing (docs D57, S1): the
program and the page for participants say the same, and no way of showing
changes what is asked, in which order, or what an answer is."""

from __future__ import annotations

import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import questionnaire_flow as flow  # noqa: E402
import questionnaire_presentation as qp  # noqa: E402
import respondent_cases as cases  # noqa: E402
from survey_rules import questions_asked, validate_questions  # noqa: E402

AGREE = dict(zip("12345", ("no", "rather no", "so-so", "rather yes", "yes")))


def rated(key: str, section: str = "", page: int = 1, labels=AGREE, **more) -> dict:
    return {"key": key, "prompt": f"How much, {key}?", "kind": "rating_scale", "value_labels": dict(labels), "section": section, "page": page, **more}


def shown(questions, **presentation) -> list:
    return [(s.way, s.page, list(s.keys)) for s in flow.screens(validate_questions(questions), qp.checked(presentation))]


class ScreenTests(unittest.TestCase):
    QUESTIONS = [
        {"key": "a", "prompt": "First?", "kind": "yes_no", "section": "One"}, {"key": "b", "prompt": "Second?", "kind": "number", "section": "One"},
        rated("c", "Two"), rated("d", "Two"),
        rated("e", "Two", 2), {"key": "f", "prompt": "Words?", "kind": "long_text", "section": "Three", "page": 2}]

    def test_classic_is_a_page_as_it_was_written(self):
        self.assertEqual(shown(self.QUESTIONS, way="classic"), [("classic", 1, list("abcd")), ("classic", 2, list("ef"))])

    def test_a_section_is_a_screen(self):
        """The same name on the next page is another section."""
        expected = [list("ab"), list("cd"), ["e"], ["f"]]
        for way in ("section", "compact"):
            self.assertEqual(shown(self.QUESTIONS, way=way), [(way, 1 if n < 2 else 2, keys) for n, keys in enumerate(expected)])

    def test_one_question_is_a_screen(self):
        self.assertEqual([keys for _, _, keys in shown(self.QUESTIONS, way="single")], [[k] for k in "abcdef"])

    def test_each_section_in_its_own_way(self):
        """A section is named by its first question: a name of a section can
        stand twice, a key cannot."""
        self.assertEqual(shown(self.QUESTIONS, way="classic", sections={"c": "compact", "f": "single"}), [
            ("classic", 1, list("ab")), ("compact", 1, list("cd")), ("classic", 2, ["e"]), ("single", 2, ["f"])])

    def test_neighbours_with_the_same_answers_stand_under_one_scale(self):
        other = dict(zip("0123", ("never", "seldom", "often", "always")))
        questions = validate_questions([rated("a", "S"), rated("b", "S"), {"key": "n", "prompt": "Number?", "kind": "number", "section": "S"}, rated("c", "S"), rated("d", "S", labels=other),
                                        rated("e", "S", labels=other), rated("f", "S", labels=other, missing_options={"DK": "?"})])
        screen, = flow.screens(questions, qp.checked({"way": "compact"}))
        self.assertEqual([(g.scale, list(g.keys)) for g in flow.groups(screen)], [
            (True, ["a", "b"]), (False, ["n"]), (False, ["c"]), (True, ["d", "e"]), (False, ["f"])])
        screen, = flow.screens(questions, qp.checked({"way": "section"}))
        self.assertEqual({g.scale for g in flow.groups(screen)}, {False}, "a list stays a list")

    def test_where_the_page_can_go_on_by_itself(self):
        """After one answer that ends the question, and nowhere else: not
        after words, not after several answers, not after a consent."""
        questions = validate_questions([
            {"key": "agree", "prompt": "I take part.", "kind": "consent", "required": True}, {"key": "one", "prompt": "One?", "kind": "single_choice", "options": ["x", "y"]},
            {"key": "many", "prompt": "Many?", "kind": "multiple_choice", "options": ["x", "y"]}, {"key": "yes", "prompt": "Yes?", "kind": "yes_no"}, rated("r"),
            {"key": "five", "prompt": "Five?", "kind": "likert5"}, {"key": "text", "prompt": "Text?", "kind": "short_text"}, {"key": "n", "prompt": "How many?", "kind": "number"},
            {"key": "day", "prompt": "When?", "kind": "date"}])
        single = flow.screens(questions, qp.checked({"way": "single"}))
        self.assertEqual([s.keys[0] for s in single if flow.goes_on(s)], ["one", "yes", "r", "five"])
        self.assertFalse(any(map(flow.goes_on, flow.screens(questions, qp.checked({"way": "section"})))))

    def test_every_question_is_on_one_screen_and_in_its_order(self):
        r = random.Random(57)
        for _ in range(150):
            questions = cases.questionnaire(r)
            for way in qp.WAYS:
                blocks = [b.keys[0] for b in flow.blocks(questions)]
                mixed = {key: r.choice(qp.WAYS) for key in blocks if r.random() < .5}
                screens = flow.screens(questions, qp.checked({"way": way, "sections": mixed}, questions))
                self.assertEqual([key for s in screens for key in s.keys], [q["key"] for q in questions])

    def test_a_screen_without_a_question_for_this_person_is_left_out(self):
        questions = validate_questions([{"key": "a", "prompt": "First?", "kind": "yes_no", "section": "One"},
                                        {"key": "b", "prompt": "Second?", "kind": "number", "section": "Two", "condition": {"question": "a", "operator": "equals", "value": "Yes"}},
                                        {"key": "c", "prompt": "Third?", "kind": "number", "section": "Three"}])
        screens = flow.screens(questions, qp.checked({"way": "section"}))
        self.assertEqual(flow.open_places(screens, questions_asked(questions, {"a": "No"})), [0, 2])
        self.assertEqual(flow.open_places(screens, questions_asked(questions, {"a": "Yes"})), [0, 1, 2])


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TwinTests(unittest.TestCase):
    """respondent/flow.mjs and questionnaire_flow.py on the same questionnaires."""

    def test_both_make_the_same_screens(self):
        r, sent, expected = random.Random(570), [], []
        for number in range(300):
            questions = cases.questionnaire(r, r.choice((3, 8, 20)))
            if number % 3 == 0:                 # scales, which random questionnaires seldom have side by side
                questions = validate_questions([rated(f"r{n}", r.choice(("A", "A", "B")), 1 + n // 6, {"0": "no", "2": "yes"} if n % 5 == 4 else AGREE) for n in range(12)])
            first = [b.keys[0] for b in flow.blocks(questions)]
            presentation = qp.checked({"way": r.choice(qp.WAYS), "sections": {key: r.choice(qp.WAYS) for key in first if r.random() < .4}}, questions)
            people = [cases.person(r, questions) for _ in range(4)]
            sent.append({"questions": questions, "presentation": presentation, "people": people})
            screens = flow.screens(questions, presentation)
            expected.append({"screens": [[s.way, s.page, list(s.keys)] for s in screens], "groups": [[[g.scale, list(g.keys)] for g in flow.groups(s)] for s in screens],
                             "open": [flow.open_places(screens, questions_asked(questions, given)) for given in people], "alone": [flow.goes_on(s) for s in screens]})
        with tempfile.TemporaryDirectory() as folder:
            there, back = Path(folder) / "there.json", Path(folder) / "back.json"
            there.write_text(json.dumps(sent), encoding="utf-8")
            subprocess.run([shutil.which("node"), str(ROOT / "tests" / "respondent_flow.mjs"), str(there), str(back)], check=True)
            told = json.loads(back.read_text(encoding="utf-8"))
        for number, (one, other) in enumerate(zip(told, expected, strict=True)):
            self.assertEqual(one, other, number)
        self.assertGreater(sum(len(one["screens"]) for one in told), 1000)


class PresentationTests(unittest.TestCase):
    """The format ``sayviq-presentation``, version 1."""

    def test_what_is_not_said_has_a_value(self):
        self.assertEqual(qp.checked({}), {"format": "sayviq-presentation", "format_version": 1, "way": "section", "sections": {}, "auto_advance": False, "progress": True, "limits": {}})

    def test_auto_advance_is_off_unless_it_is_switched_on(self):
        self.assertFalse(qp.checked({"way": "single"})["auto_advance"])

    def test_only_what_the_format_knows(self):
        for wrong, reason in (({"way": "smileys"}, "way"), ({"sections": {"a": "grid"}}, "sections"), ({"sections": ["a"]}, "sections"), ({"auto_advance": 1}, "auto_advance"), ({"progress": "yes"}, "progress"),
                              ({"style": "body{}"}, "unknown"), ({"format": "sayviq-theme"}, "format"), ({"format_version": 2}, "newer"), ({"format_version": True}, "format"), ([], "format"), ({"limits": {"x": 1}}, "limits")):
            with self.assertRaises(qp.PresentationError, msg=wrong) as caught:
                qp.checked(wrong)
            self.assertEqual(caught.exception.reason, reason, wrong)

    def test_a_section_that_is_not_there_is_no_mistake_of_the_file(self):
        """A draft changes: what was said about a section that is gone is
        left out, and what is about a section that is there stays."""
        questions = validate_questions([rated("a", "One"), rated("b", "One"), rated("c", "Two")])
        found = qp.checked({"sections": {"a": "compact", "b": "single", "gone": "single"}}, questions)
        self.assertEqual(found["sections"], {"a": "compact"})

    def test_what_the_program_proposes(self):
        """Compact for ten or more neighbours with the same answers. It is a
        proposal: the way of a questionnaire is never changed by itself."""
        questions = validate_questions([rated(f"a{n}", "Long") for n in range(10)] + [rated(f"b{n}", "Short") for n in range(9)])
        self.assertEqual(flow.proposed(questions), {"a0": "compact"})


if __name__ == "__main__":
    unittest.main()
