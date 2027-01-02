"""Drafts, versions and the checks of a questionnaire (docs D45): what is
written is saved, a published version never changes, and what the page says
is missing is exactly what the validator refuses."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import random
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import questionnaire_drafts as qd  # noqa: E402
import questionnaire_logic as ql  # noqa: E402
import survey_storage as ss  # noqa: E402

AGREE = {"1": "Never", "2": "Rarely", "3": "Sometimes", "4": "Often", "5": "Always"}


def question(key, kind="number", **more) -> dict:
    return {"key": key, "kind": kind, "prompt": f"Question {key}?", "required": False, "page": 1,
            **more}


def questionnaire() -> list[dict]:
    """One question of every kind, with rules, pages and a scale."""
    return [
        question("consent", "consent", required=True),
        question("works", "yes_no"),
        question("hours", condition={"question": "works", "operator": "equals", "value": "Yes"}),
        question("town", "single_choice", options=["Riga", "Liepāja", "Cēsis"]),
        question("media", "multiple_choice", options=["TV", "Radio", "None"], none_option="None",
                 condition={"question": "town", "operator": "not_equals", "value": "Riga"}),
        question("calm_1", "likert5", value_labels=dict(AGREE), scale_id="calm", section="Rest",
                 page=2, page_title="Part two"),
        question("calm_2", "likert5", value_labels=dict(AGREE), scale_id="calm", section="Rest",
                 reverse_scored=True, page=2, missing_options={"DK": "I do not know"}),
        question("mood", "rating_scale", value_labels={"-1": "Bad", "0": "Neither", "1": "Good"},
                 page=2, condition={"question": "calm_1", "operator": "greater", "value": 3}),
        question("day", "date", page=2),
        question("remarks", "long_text", page=2,
                 condition={"question": "mood", "operator": "less", "value": 1}),
    ]


class ProblemTests(unittest.TestCase):
    def accepted(self, questions) -> bool:
        try:
            ss.validate_questions(copy.deepcopy(questions))
        except (ValueError, TypeError):
            return False
        return True

    def test_a_complete_questionnaire_has_no_problem(self):
        self.assertTrue(self.accepted(questionnaire()))
        self.assertEqual(ql.problems(questionnaire(), "Rest and work"), [])

    def test_there_are_problems_exactly_where_the_validator_refuses(self):
        """1,500 questionnaires, each spoilt (or not) in one to three places."""
        chance = random.Random(45)
        spoil = [
            lambda q: q.update(key=chance.choice(["", "1a", "a b", "response_id", "works", "town"])),
            lambda q: q.update(prompt=chance.choice(["", "?", "x" * 301, "x" * 300])),
            lambda q: q.update(kind=chance.choice(sorted(ss.ALLOWED_TYPES) + ["slider"])),
            lambda q: q.update(options=chance.choice([[], ["A"], ["A", "A"], ["A", " "], ["A", "B"],
                                                      ["x" * 121, "B"], list("ABCDEFGHIJKLM")])),
            lambda q: q.update(none_option=chance.choice(["", "None", "Nobody"])),
            lambda q: q.update(required=not q["required"]),
            lambda q: q.update(section="x" * chance.choice([80, 81])),
            lambda q: q.update(page=chance.choice([0, 1, 2, 3, 21, True])),
            lambda q: q.update(page_title=chance.choice(["", "Part two", "Other", "x" * 81])),
            lambda q: q.update(scale_id=chance.choice(["", "calm", "a b"])),
            lambda q: q.update(reverse_scored=chance.choice([True, False])),
            lambda q: q.update(value_labels=chance.choice([
                {}, {"1": "a", "2": "b"}, {"1": "a", "2": "a"}, {"1": "a", "x": "b"}, dict(AGREE),
                {**AGREE, "5": ""}, {"1": "a", "101": "b"}, {str(n): str(n) for n in range(12)}])),
            lambda q: q.update(missing_options=chance.choice([
                {}, {"DK": "No idea"}, {"DK": "x", "PNA": "x"}, {"NA": "x"}, {"DK": ""}])),
            lambda q: q.update(min_label="x" * chance.choice([80, 81])),
            lambda q: q.update(condition=chance.choice([
                None, {}, {"question": "works", "operator": "equals", "value": "Yes"},
                {"question": "works", "operator": "greater", "value": "Yes"},
                {"question": "works", "operator": "equals", "value": "Maybe"},
                {"question": "remarks", "operator": "equals", "value": "x"},
                {"question": "hours", "operator": "greater", "value": "ten"},
                {"question": "hours", "operator": "greater", "value": 10},
                {"question": "calm_1", "operator": "equals", "value": 6},
                {"question": "mood", "operator": "equals", "value": 0.5},
                {"question": "media", "operator": "equals", "value": "TV"},
                {"question": "works", "operator": "equals"}])),
        ]
        refused = 0
        for _ in range(1500):
            questions = questionnaire()
            for _ in range(chance.randint(0, 3)):
                chance.choice(spoil)(chance.choice(questions))
            if chance.random() < 0.1:
                chance.shuffle(questions)
            accepted, found = self.accepted(questions), ql.problems(questions)
            self.assertEqual(accepted, not found, (found, questions))
            refused += not accepted
        self.assertGreater(refused, 400)
        self.assertLess(refused, 1300)

    def test_every_problem_is_at_its_question(self):
        questions = questionnaire()
        questions[3]["options"] = ["Riga", "Riga"]
        questions[5]["key"] = "works"
        found = ql.problems(questions, "ab")
        self.assertEqual([(p.index, p.key) for p in found], [
            (None, "title_short"), (3, "option_twice"), (5, "key_taken"), (7, "rule_parent")])
        self.assertEqual(found[1].values, {"option": "Riga"})
        self.assertEqual([p.key for p in ql.problems([], "Title")], ["none"])

    def test_the_title_and_the_information_are_checked_as_when_publishing(self):
        with TemporaryDirectory() as folder:
            for title, text in (("ab", ""), ("abc", ""), ("x" * 120, ""), ("x" * 121, ""),
                                ("abc", "x" * 2000), ("abc", "x" * 2001)):
                try:
                    ss.create_survey(folder, title, text, questionnaire())
                    accepted = True
                except ValueError:
                    accepted = False
                self.assertEqual(accepted, not ql.problems(questionnaire(), title, text),
                                 (len(title), len(text)))


class RuleTests(unittest.TestCase):
    def test_the_rules_name_their_questions(self):
        self.assertEqual(ql.rules(questionnaire()), [
            (2, 1, "equals", "Yes"), (4, 3, "not_equals", "Riga"), (7, 5, "greater", 3),
            (9, 7, "less", 1)])
        self.assertEqual(ql.dependants(questionnaire(), "works"), [2])
        self.assertEqual(ql.rules([question("a", condition={
            "question": "gone", "operator": "equals", "value": 1})])[0].parent, None)

    def test_a_question_that_nobody_can_see_is_found(self):
        questions = questionnaire()
        self.assertEqual(ql.never_shown(questions), {})
        questions[7]["condition"] = {"question": "calm_1", "operator": "greater", "value": 5}
        self.assertEqual(ss.validate_questions(copy.deepcopy(questions))[7]["condition"]["value"], 5.0,
                         "it may be published")
        self.assertEqual(ql.never_shown(questions), {7: None, 9: 7}, "nor the one after it")

    def test_never_shown_agrees_with_every_answer_tried(self):
        """Every answer to the question of a rule, tried with the function that
        shows the questions to a respondent."""
        chance, seen = random.Random(7), {True: 0, False: 0}
        parents = [question("p", "yes_no"), question("p", "single_choice", options=["A", "B"]),
                   question("p", "likert5"), question("p", "rating_scale", value_labels={
                       "-2": "a", "0": "b", "3": "c"})]
        for _ in range(400):
            parent = chance.choice(parents)
            value = chance.choice(["Yes", "No", "A", "B"]) if parent["kind"] in {
                "yes_no", "single_choice"} else chance.choice([-2, 0, 1, 2.5, 3, 5])
            child = question("c", condition={"question": "p", "value": value, "operator":
                             chance.choice(["equals", "not_equals", "greater", "less"])})
            if ql.problems([parent, child]):
                continue
            answers = ql.answers_of(parent)
            shown = any("c" in ss.questions_asked([parent, child], {"p": a}) for a in answers)
            self.assertEqual(shown, not ql.never_shown([parent, child]), (parent, child))
            seen[shown] += 1
        self.assertTrue(all(seen.values()), seen)


class DraftTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_a_draft_comes_back_as_it_was_also_unfinished(self):
        draft = qd.Draft(title="Atpūta un darbs", description="Informācija «кратко»",
                         questions=[*questionnaire(), {"key": "", "prompt": "", "kind": "likert5"}],
                         about={"origin": "An import"}, place={"selected": 3, "mode": "logic"})
        qd.save(self.root, draft)
        self.assertEqual(qd.load(self.root, draft.id), draft)
        self.assertEqual([p.name for p in qd.folder(self.root).iterdir()], [f"{draft.id}.json"])

    def test_the_draft_saved_last_is_the_first_of_the_list(self):
        drafts = [qd.Draft(title=t) for t in ("First", "Second", "Third")]
        for number, draft in enumerate([*drafts, drafts[0]]):
            path = qd.save(self.root, draft)
            data = json.loads(path.read_text(encoding="utf-8"))
            data["saved_at"] = f"2026-12-24T10:00:0{number}+00:00"
            path.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual([d.title for d in qd.list_drafts(self.root)[0]], ["First", "Third", "Second"])
        qd.delete(self.root, drafts[0].id)
        self.assertEqual([d.title for d in qd.list_drafts(self.root)[0]], ["Third", "Second"])

    def test_a_file_that_cannot_be_read_is_named_and_left_alone(self):
        good = qd.Draft(title="Good")
        qd.save(self.root, good)
        broken = {"0" * 32: "{", "1" * 32: json.dumps({"format": 2, "id": "1" * 32}),
                  "2" * 32: json.dumps({"format": 1, "id": "2" * 32, "questions": "x"}),
                  "3" * 32: json.dumps({"format": 1, "id": good.id, "questions": []})}
        for name, text in broken.items():
            (qd.folder(self.root) / f"{name}.json").write_text(text, encoding="utf-8")
        drafts, unread = qd.list_drafts(self.root)
        self.assertEqual(([d.title for d in drafts], len(unread)), (["Good"], 4))
        for name, text in broken.items():
            self.assertEqual((qd.folder(self.root) / f"{name}.json").read_text("utf-8"), text)

    def test_a_name_never_leads_out_of_the_folder(self):
        for name in ("../../etc/passwd", "", "x" * 32, "A" * 32):
            with self.assertRaises(ValueError):
                qd.load(self.root, name)
            with self.assertRaises(ValueError):
                qd.delete(self.root, name)

    def test_published_questionnaires_and_drafts_do_not_mix(self):
        qd.save(self.root, qd.Draft(title="Draft"))
        ss.create_survey(self.root, "Published", "", questionnaire())
        self.assertEqual([s.title for s in ss.list_surveys(self.root)], ["Published"])
        self.assertEqual(len(qd.list_drafts(self.root)[0]), 1)


class VersionTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_a_version_knows_the_ones_before_it(self):
        first = ss.create_survey(self.root, "Rest", "", questionnaire())
        self.assertEqual((first.version, first.family), (1, first.survey_id))
        self.assertEqual(ss.next_version(self.root, first.family), 2)
        second = ss.create_survey(self.root, "Rest", "", questionnaire()[:3], about={
            "family": first.family, "version": 2, "based_on": first.survey_id})
        again = {s.survey_id: s for s in ss.list_surveys(self.root)}
        self.assertEqual(again[first.survey_id], first, "the first version is what it was")
        self.assertEqual(again[second.survey_id], second)
        self.assertEqual((again[second.survey_id].version, again[second.survey_id].family),
                         (2, first.survey_id))
        self.assertEqual(ss.next_version(self.root, first.family), 3)

    def test_the_fingerprint_is_of_the_content(self):
        first = ss.create_survey(self.root, "Rest", "", questionnaire())
        same = ss.create_survey(self.root, " Rest ", "", questionnaire())
        self.assertEqual(first.about["fingerprint"], same.about["fingerprint"])
        other = questionnaire()
        other[1]["prompt"] += " Really?"
        self.assertNotEqual(first.about["fingerprint"], ss.fingerprint("Rest", "", other))

    def test_a_questionnaire_from_before_versions_is_the_first_one(self):
        survey = ss.create_survey(self.root, "Old", "", questionnaire())
        with sqlite3.connect(self.root / f"survey_{survey.survey_id}.sqlite3") as db:
            db.execute("DROP TABLE about")
        db.close()
        old = ss.get_survey(self.root, survey.survey_id)
        self.assertEqual((old.about, old.version, old.family), ({}, 1, survey.survey_id))
        ss.submit_response(self.root, survey.survey_id, {"consent": True, "works": "No",
                                                         "town": "Riga", "calm_1": 2})
        self.assertEqual(ss.response_count(self.root, survey.survey_id), 1)


class WindowsTests(unittest.TestCase):
    def test_a_file_that_is_read_for_a_moment_is_still_replaced(self):
        """Windows refuses to replace a file while a virus scanner reads it."""
        import os
        from unittest import mock

        real, refused = os.replace, []

        def replace(*paths):
            if len(refused) < 2:
                refused.append(paths)
                raise PermissionError("in use")
            real(*paths)

        with TemporaryDirectory() as root, \
                mock.patch.object(qd.os, "replace", side_effect=replace), \
                mock.patch.object(qd.time, "sleep"):
            draft = qd.Draft(title="Fictional")
            qd.save(root, draft)
            self.assertEqual(qd.load(root, draft.id).title, "Fictional")
            self.assertEqual(len(refused), 2)
            refused.clear()
            with mock.patch.object(qd.os, "replace", side_effect=PermissionError("in use")), \
                    self.assertRaises(PermissionError):
                qd.save(root, draft)


if __name__ == "__main__":
    unittest.main()
