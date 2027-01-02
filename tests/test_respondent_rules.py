"""One questionnaire, two readers (docs D56B): the rules in ``survey_rules.py``
and those of the page for respondents in ``respondent/rules.mjs`` have to judge
alike. Both get the same random questionnaires and answers, right and wrong
ones, and have to ask the same questions, take the same answers, store the same
values, and refuse for the same reason.

    SRA_RULE_CASES=200000 SRA_SEED=7 python -m unittest tests.test_respondent_rules

makes more of them, and others.
"""

from __future__ import annotations

import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tests"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import respondent_cases as cases  # noqa: E402
import survey_rules as rules  # noqa: E402

NODE = shutil.which("node")
SEED = int(os.environ.get("SRA_SEED", 20261230))
COUNT = int(os.environ.get("SRA_RULE_CASES", 12_000))
NUMBERS = ("12", "12.5", "12,5", " 7 ", "-3", "\u22123", "\u20133", "+4", "0", "0,125", "0.125", ".5", ",5",
           "5.", "5,", "12 500", "12\u00a0500", "12\u202f500", "1 234 567,8", "1000000", "1e3", "1_000",
           "\uff11\uff12", "0x10", "nan", "inf", "1,000", "1.250", "12.500", "1.000.000", "1,234.5",
           "1'000.5", "5-6", "about 5", "25 years", "", "--5", "1..2", "1,2,3", "12 50",
           "9007199254740993", "999999999999", "0.1", "-0", "007", "00,5")
TEXTS = ("", "  a  ", "a\r\nb\rc", "a\x0bb\x00", "\ud83d broken", "\ufeffx\ufeff", "\x85x\x85", "ā" * 3,
         "😀" * 4, "x\u2028", "tab\there", "\x1cx")


def ask(data: dict) -> dict:
    with tempfile.TemporaryDirectory() as folder:
        there, back = Path(folder) / "cases.json", Path(folder) / "judged.json"
        there.write_text(json.dumps(data), encoding="ascii")
        subprocess.run([NODE, str(ROOT / "tests" / "respondent_rules.mjs"), str(there), str(back)],
                       check=True, capture_output=True, timeout=300)
        return json.loads(back.read_text(encoding="utf-8"))


def judge(questions, answers) -> dict:
    try:
        return {"stored": rules.clean_answers(questions, answers, exact=True)}
    except rules.AnswerError as error:
        return {"question": error.question, "reason": error.reason}


@unittest.skipUnless(NODE, "node is not installed")
class SameRulesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r, made = random.Random(SEED), []
        while len(made) < COUNT:
            questions = cases.questionnaire(r) if made else cases.every_kind()
            for _ in range(12):
                given = cases.person(r, questions)
                made.append({"questions": questions,
                             "answers": cases.broken(r, questions, given) if r.random() < .6 else given})
        cls.responses = made
        several = [q for one in made for q in one["questions"] if q["kind"] == "multiple_choice"][:400]
        cls.choices = [{"question": q, "steps": [[r.choice(q["options"]), r.random() < .7]
                                                 for _ in range(8)]} for q in several]
        cls.back = ask({"responses": made, "choices": cls.choices, "numbers": NUMBERS, "texts": TEXTS})

    def test_the_same_questions_are_asked(self):
        for one, back in zip(self.responses, self.back["responses"], strict=True):
            if "stored" in back:
                self.assertEqual(rules.questions_asked(one["questions"], one["answers"]), set(back["seen"]))

    def test_the_same_answers_are_taken_and_refused(self):
        seen, taken = Counter(), 0
        for number, (one, back) in enumerate(zip(self.responses, self.back["responses"], strict=True)):
            mine = judge(one["questions"], one["answers"])
            where = f"seed {SEED}, case {number}: {one['answers']!r}"[:600]
            if "stored" in mine:
                taken += 1
                self.assertEqual(mine["stored"], back.get("stored"), where)
                continue
            self.assertNotIn("stored", back, where)
            self.assertEqual(mine["question"], back["question"], where)
            # "2.50" is a number to Python that the page does not write in this
            # way, and no number at all to the page. Both refuse it.
            if mine["reason"] != "form":
                self.assertEqual(mine["reason"], back["reason"], where)
            seen[mine["reason"]] += 1
        self.assertGreater(taken, len(self.responses) // 3)
        self.assertEqual(set(seen), {"required", "code", "option", "distinct", "none", "number", "text", "date",
                                     "consent", "unknown", "not_asked", "form"})

    def test_every_kind_of_question_took_part(self):
        kinds = Counter(q["kind"] for one in self.responses for q in one["questions"])
        self.assertEqual(set(kinds), rules.ALLOWED_TYPES)
        operators = Counter(q["condition"]["operator"] for one in self.responses
                            for q in one["questions"] if q["condition"])
        self.assertEqual(set(operators), rules.CONDITION_OPS)

    def test_none_of_these_takes_back_the_others(self):
        for one, back in zip(self.choices, self.back["choices"], strict=True):
            chosen: list[str] = []
            for (option, ticked), theirs in zip(one["steps"], back, strict=True):
                chosen = rules.choose_answer(one["question"], chosen, option, ticked)
                self.assertEqual(chosen, theirs)

    def test_a_space_is_the_same_in_both(self):
        mine = [code for code in range(0x10000) if chr(code).isspace()]
        self.assertEqual(mine, self.back["spaces"])

    def test_a_text_is_measured_and_tidied(self):
        for text, size, tidy in zip(TEXTS, self.back["sizes"], self.back["texts"], strict=True):
            self.assertEqual(len(text), size, repr(text))
            question = {"key": "t", "kind": "long_text", "required": False}
            self.assertEqual(rules.clean_answers([question], {"t": tidy} if tidy else {}, exact=True),
                             {"t": tidy or None})

    def test_a_typed_number(self):
        """What the page takes is what the program would read, except the
        comma and the spaces between thousands. What can be read in two ways
        is asked again: which that is depends on the language of the page."""
        asked = {}
        for sign in ("numbers", "comma"):
            back = dict(zip(NUMBERS, self.back[sign], strict=True))
            for text, one in back.items():
                if "value" in one:
                    plain = "".join(text.split()).replace(",", ".")
                    self.assertEqual(float(plain.replace("\u2212", "-").replace("\u2013", "-")), one["value"], text)
            asked[sign] = {t for t, one in back.items() if one.get("reason") == "thousands"}
            self.assertEqual({t for t, one in back.items() if one.get("reason") == "number"},
                             {"1e3", "1_000", "\uff11\uff12", "0x10", "nan", "inf", "5-6", "about 5", "25 years", "",
                              "--5", "1..2", "1,2,3", "12 50"})
        always = {"1.000.000", "1,234.5", "1'000.5"}
        self.assertEqual(asked, {"numbers": always | {"1,000"}, "comma": always | {"1.250", "12.500"}})


class RefusalTests(unittest.TestCase):
    """What the program says of answers that come from elsewhere."""

    QUESTIONS = cases.every_kind()
    GIVEN = {"consent": True, "programme": "Business", "works": "No", "sources": ["None of these"],
             "calm_1": 4, "calm_2": "DK", "calm_3": 2, "sure": 7}

    def reason(self, **changed) -> str:
        answers = {key: value for key, value in {**self.GIVEN, **changed}.items() if value is not ...}
        with self.assertRaises(rules.AnswerError) as caught:
            rules.clean_answers(self.QUESTIONS, answers, exact=True)
        return caught.exception.reason

    def test_a_right_response_is_kept_as_it_is(self):
        stored = rules.clean_answers(self.QUESTIONS, self.GIVEN, exact=True)
        self.assertEqual({k: v for k, v in stored.items() if v is not None}, {**self.GIVEN, "consent": 1})
        self.assertEqual(list(stored), [q["key"] for q in self.QUESTIONS])

    def test_nothing_is_put_right(self):
        self.assertEqual(self.reason(calm_1="4"), "form")              # a code written as a text
        self.assertEqual(self.reason(programme=" Business"), "option")
        self.assertEqual(self.reason(hours=10), "not_asked")           # works: No
        self.assertEqual(self.reason(consent=1), "consent")
        self.assertEqual(self.reason(consent=...), "required")
        self.assertEqual(self.reason(calm_1=9), "code")
        self.assertEqual(self.reason(sources=["None of these", "University library"]), "none")
        self.assertEqual(self.reason(sources=["Open-access journals", "University library"]), "form")
        self.assertEqual(self.reason(examined="20261230"), "form")
        self.assertEqual(self.reason(admin=1), "unknown")
        self.assertEqual(self.reason(works="Yes", hours="12"), "form")
        self.assertEqual(self.reason(works="Yes", hours=True), "number")

    def test_what_is_given_on_this_computer_is_read_as_before(self):
        """The form of the program sends texts, and hidden answers go."""
        stored = rules.clean_answers(self.QUESTIONS, {**self.GIVEN, "calm_1": "4", "hours": "12",
                                                      "programme": "Something else", "other": " Datu zinātne "})
        self.assertEqual((stored["calm_1"], stored["hours"], stored["other"]), (4, None, "Datu zinātne"))


if __name__ == "__main__":
    unittest.main()
