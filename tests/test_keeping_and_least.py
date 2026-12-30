"""How long answers are kept, and asking for as little as needed (docs D56C,
sections 5 and 7)."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
import random
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import respondent_cases as cases  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_forms as sf  # noqa: E402
import survey_history as history  # noqa: E402
import survey_information as si  # noqa: E402
import survey_keeping as sk  # noqa: E402
import survey_least as least  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as ss  # noqa: E402


class KeepingTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root, self.r = Path(folder.name), random.Random(5)
        self.survey = ss.create_survey(self.root, "An invented survey", "", [{"key": "a", "kind": "yes_no", "prompt": "Yes?"}])
        self.collection, self.key = sc.create(self.root, self.survey)

    def answer(self, until: str) -> None:
        """Somebody saw a text with this day and sent a file."""
        text = si.checked({**cases.INFORMATION, "kept_until": until, "withdraw_until": "", "choices": []})
        kept = sf.keep(self.root, self.survey.survey_id, "information", text)
        file = cases.response_text(self.collection, {"a": "Yes"}, cases.identifier(self.r), information=kept.fingerprint, choices={}).encode()
        report = sr.examine(self.root, self.survey, [("a.txt", file)], key_of=lambda _: self.key)
        self.assertEqual(sr.take(self.root, self.survey, report)["taken"], 1, report.items[0].reason)

    def now(self, day: str = "2030-01-01") -> sk.Keeping:
        return sk.keeping(self.root, self.survey.survey_id, date.fromisoformat(day))

    def test_nothing_is_said_of_a_questionnaire_without_answers(self):
        sf.keep(self.root, self.survey.survey_id, "information", cases.INFORMATION)
        self.assertEqual((self.now().state, sk.due(self.root)), ("none", []))

    def test_the_earliest_day_that_somebody_was_told_counts(self):
        self.answer("2030-06-30")
        self.answer("2032-12-31")
        ss.submit_response(self.root, self.survey.survey_id, {"a": "No"})
        now = self.now()
        self.assertEqual((now.until, now.told, now.state, now.undated, now.responses), ("2030-06-30", "2030-06-30", "running", 1, 3))
        self.assertEqual([self.now(day).state for day in ("2030-05-30", "2030-05-31", "2030-06-30", "2030-07-01")], ["running", "soon", "soon", "over"])
        self.assertEqual(self.now("2030-07-01").days, -1)

    def test_longer_needs_a_later_day_and_a_reason_and_is_noted(self):
        self.answer("2030-06-30")
        root, name = self.root, self.survey.survey_id
        for until, reason, why in (("30.06.2031", "x", "day"), ("2030-06-30", "x", "earlier"), ("2031-06-30", " ", "reason"), ("2031-06-30", "x" * 2001, "reason_long")):
            self.assertEqual(sk.problem(root, name, until, reason), why)
            with self.assertRaises(ValueError):
                sk.keep_longer(root, name, until, reason)
        sk.keep_longer(root, name, "2031-06-30", "A second wave was approved.")
        now = self.now()
        self.assertEqual((now.until, now.told, now.longer["reason"]), ("2031-06-30", "2030-06-30", "A second wave was approved."))
        self.assertEqual(sk.problem(root, name, "2031-01-01", "back"), "earlier")
        entry = history.listed(root, name)[-1]
        self.assertEqual((entry.kind, entry.detail), ("longer", {"until": "2031-06-30", "reason": "A second wave was approved."}))
        self.assertEqual(sf.settings(root, name)["longer"]["until"], "2031-06-30")

    def test_what_is_due_is_named_and_nothing_is_deleted(self):
        soon = (date.today() + timedelta(days=10)).isoformat()
        self.answer(soon)
        other = ss.create_survey(self.root, "Another one", "", [{"key": "a", "kind": "yes_no", "prompt": "Yes?"}])
        ss.submit_response(self.root, other.survey_id, {"a": "Yes"})
        (survey, now), = sk.due(self.root)
        self.assertEqual((survey.title, now.state, now.days), ("An invented survey", "soon", 10))
        sk.due(self.root, date.today() + timedelta(days=5000))
        self.assertEqual(ss.response_count(self.root, self.survey.survey_id), 1)


class AsksForTests(unittest.TestCase):
    """Known cases are found, and ordinary questions are left alone."""

    FOUND = {
        "name": ("What is your full name?", "First name", "Surname", "Vārds, uzvārds", "Lūdzu, norādiet savu vārdu", "Ваше имя", "Фамилия, имя", "ФИО"),
        "contact": ("Your e-mail address", "Phone number", "What is your home address?", "Jūsu e-pasta adrese", "Tālruņa numurs", "Dzīvesvietas adrese", "Номер телефона", "Адрес электронной почты", "Ваш домашний адрес"),
        "code": ("Personal code", "Student ID", "Passport number", "Personas kods", "Персональный код", "Номер паспорта"),
        "birth": ("Date of birth", "When were you born?", "Dzimšanas datums", "Kad Jūs esat dzimis?", "Дата рождения"),
        "age": ("How old are you?", "Your age", "Age", "Cik Jums gadu?", "Jūsu vecums", "Сколько вам лет?", "Возраст"),
        "place": ("Where do you live?", "In which town were you today?", "Kur Jūs dzīvojat?", "Dzīvesvieta", "Где вы живёте?", "Место работы"),
    }
    ALONE = ("How often do you check your phone?", "The word “surprise” sounds friendly.", "Cik stundas dienā lietojat telefonu?", "Kuru vārdu Jūs dzirdējāt?", "Как часто вы пользуетесь телефоном?",
             "I feel calm when I am at home.", "Teaching at an early age is useful.", "Does the text address the reader?", "Имя героя запомнилось легко?", "How many names did you remember?")

    def test_known_cases_are_found(self):
        for what, prompts in self.FOUND.items():
            for prompt in prompts:
                kind = "number" if what == "age" else "date" if what == "birth" else "short_text"
                self.assertEqual(least.asks_for([{"key": "q", "kind": kind, "prompt": prompt}]), [least.Asks(0, what)], prompt)

    def test_ordinary_questions_are_left_alone(self):
        for prompt in self.ALONE:
            self.assertEqual(least.asks_for([{"key": "q", "kind": "rating_scale", "prompt": prompt}]), [], prompt)

    def test_a_group_instead_of_the_exact_value_is_enough(self):
        questions = [{"key": "age", "kind": "single_choice", "prompt": "How old are you?", "options": ["18–29", "30–49", "50 or older"]},
                     {"key": "town", "kind": "single_choice", "prompt": "Where do you live?", "options": ["Rīga", "Elsewhere"]}, {"key": "yes", "kind": "consent", "prompt": "I give my full name."}]
        self.assertEqual(least.asks_for(questions), [])
        self.assertEqual(least.asks_for([{"key": "w", "kind": "long_text", "prompt": "Anything else?"}]), [least.Asks(0, "open")])


class SmallTests(unittest.TestCase):
    def test_against_counting_by_hand(self):
        rows = [{"sex": "w", "town": "Rīga", "age": 20.0}] * 6 + [{"sex": "m", "town": "Rīga", "age": 20.0}] * 5 + \
               [{"sex": "m", "town": "Cēsis", "age": 20.0}, {"sex": "w", "town": "Cēsis", "age": 91.0}, {"sex": "w", "town": None, "age": 20.0}, {"sex": "w", "town": float("nan"), "age": 20.0}]
        found = least.small_groups(rows, ["sex", "town", "age"])
        self.assertEqual((found.of, found.people, found.alone, found.groups), (15, 4, 2, 3))
        self.assertEqual(dict(found.without), {"sex": 4, "town": 1, "age": 4})
        self.assertEqual(found.smallest[0], (("m", "Cēsis", "20"), 1))
        self.assertEqual(least.small_groups(rows, ["sex"]).people, 0)
        self.assertEqual(least.small_groups(rows, ["sex"], 7).people, 6)
        self.assertEqual((least.small_groups([], ["sex"]).people, least.small_groups(rows, ["sex"]).without), (0, ()))

    def test_against_another_way_of_counting(self):
        import pandas as pd

        r = random.Random(11)
        rows = [{name: r.choice([1.0, 2.0, 3.0, None]) for name in "abcd"} for _ in range(400)]
        frame = pd.DataFrame(rows).fillna(-1)
        for size in (2, 5, 9):
            for names in (["a"], ["a", "b"], ["a", "b", "c", "d"]):
                sizes = frame.groupby(names)[names[0]].transform("size")
                self.assertEqual(least.small_groups(rows, names, size).people, int((sizes < size).sum()), (size, names))


if __name__ == "__main__":
    unittest.main()
