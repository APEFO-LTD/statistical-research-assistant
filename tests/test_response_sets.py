"""Questions with several answers (docs D42): the definition, the counts and
their denominators, SPSS files, codebooks and projects.

The counts are compared with a second implementation written here, person by
person in plain Python, and the intervals with statsmodels. The SPSS example
was written by PSPP, not by this program.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import analysis_runs  # noqa: E402
from data_loader import load_dataset_with_report  # noqa: E402
import response_sets as rs  # noqa: E402
from response_sets import Answer, ResponseSet  # noqa: E402
from workspace_state import ResearchSession  # noqa: E402

EXAMPLES = ROOT / "examples"
NONE = float("nan")
MEDIA = ResponseSet("media", "Which media do you use?", columns=("tv", "radio", "web"), answers=(
    Answer("1", "Television", "tv"), Answer("2", "Radio", "radio"), Answer("3", "Web", "web")))
# Ten people, one for each thing that can happen.
PEOPLE = pd.DataFrame([
    (1, 0, 0),              # one answer
    (1, 1, 0),              # two
    (1, 1, 1),              # all
    (0, 0, 1),
    (0, 0, 0),              # answered, nothing selected
    (NONE, NONE, NONE),     # no answer
    (1, NONE, 0),           # incomplete, with an answer
    (0, NONE, 0),           # incomplete, without one
    (0, 1, 0),
    (0, 0, 0),
], columns=["tv", "radio", "web"])


def by_hand(df, d):
    """(people per answer, {group: people}) counted one person at a time."""
    counts = {answer.code: 0 for answer in d.answers if answer.code != d.none_answer}
    groups = dict.fromkeys(("not_asked", "no_answer", "incomplete", "nothing", "selecting"), 0)

    def text(value):
        if value is None or value != value:
            return ""
        return str(int(value)) if isinstance(value, float) and value == int(value) else str(value)

    for _, row in df.iterrows():
        if d.asked and text(row[d.asked["column"]]) != text(d.asked["value"]):
            groups["not_asked"] += 1
            continue
        cells = [text(row[column]) for column in d.columns]
        if d.kind == rs.DICHOTOMY:
            chosen = {a.code for a, cell in zip(d.answers, cells) if cell == d.selected}
            unknown = [cell for cell in cells if cell == "" or cell in d.missing]
        else:
            chosen = {cell for cell in cells if cell and cell not in d.missing}
            unknown = [cell for cell in cells if cell == "" or cell in d.missing]
        none = d.none_answer in chosen
        chosen.discard(d.none_answer)
        if len(unknown) == len(cells):
            said = any(cell in d.missing for cell in cells if cell)
            group = "nothing" if d.empty == "none" and not said else "no_answer"
        elif d.kind == rs.DICHOTOMY and unknown and d.partial == "exclude" and (chosen or not none):
            group = "incomplete"
        elif chosen:
            group = "selecting"
        elif none or d.nothing == "none":
            group = "nothing"
        else:
            group = "no_answer"
        groups[group] += 1
        if group == "selecting":
            for code in chosen:
                counts[code] += 1
    return tuple(counts.values()), groups


def groups_of(found):
    return {name: getattr(found, name) for name in
            ("not_asked", "no_answer", "incomplete", "nothing", "selecting")}


class CountTests(unittest.TestCase):
    def test_everyone_is_in_one_group_and_every_answer_is_counted(self):
        found = rs.tally(PEOPLE, MEDIA)
        self.assertEqual(found.counts, (3, 3, 2))
        self.assertEqual(groups_of(found), {"not_asked": 0, "no_answer": 1, "incomplete": 2,
                                            "nothing": 2, "selecting": 5})
        self.assertEqual(sum(groups_of(found).values()), len(PEOPLE))
        self.assertEqual((found.asked, found.answered, found.responses), (10, 7, 8))

    def test_an_answer_that_was_not_selected_is_not_a_missing_answer(self):
        """Zeros keep a person in the base; empty cells take them out."""
        zeros = PEOPLE.copy()
        zeros.loc[5] = 0
        self.assertEqual(rs.tally(zeros, MEDIA).answered, rs.tally(PEOPLE, MEDIA).answered + 1)
        self.assertEqual(rs.tally(zeros, MEDIA).counts, rs.tally(PEOPLE, MEDIA).counts)

    def test_the_rules_say_what_a_row_without_a_selection_means(self):
        from dataclasses import replace

        cases = (({"nothing": "missing"}, (3, 3, 2), 5, 3, 0, 2),
                 ({"empty": "none"}, (3, 3, 2), 8, 0, 3, 2),
                 ({"partial": "unselected"}, (4, 3, 2), 9, 1, 3, 0),
                 ({"unselected": ""}, None, None, None, None, None))
        for rule, counts, answered, no_answer, nothing, incomplete in cases[:3]:
            with self.subTest(rule):
                found = rs.tally(PEOPLE, replace(MEDIA, **rule))
                self.assertEqual((found.counts, found.answered, found.no_answer, found.nothing,
                                  found.incomplete),
                                 (counts, answered, no_answer, nothing, incomplete))
        # Where only "selected" has a code, an empty cell says "not selected".
        ticks = PEOPLE.where(PEOPLE == 1)
        found = rs.tally(ticks, replace(MEDIA, unselected=""))
        self.assertEqual((found.counts, found.incomplete, found.no_answer), ((4, 3, 2), 0, 4))
        found = rs.tally(ticks, replace(MEDIA, unselected="", empty="none"))
        self.assertEqual((found.answered, found.nothing, found.no_answer), (10, 4, 0))

    def test_a_code_for_no_answer_is_never_nothing(self):
        """"Don't know" (9) stays a missing answer, whatever an empty row means."""
        from dataclasses import replace

        df = pd.DataFrame({"tv": [1, 9, 0, 9], "radio": [0, 9, 0, 1], "web": [9, 9, 0, 0]})
        for empty in ("missing", "none"):
            found = rs.tally(df, replace(MEDIA, missing=("9",), empty=empty))
            self.assertEqual((found.no_answer, found.nothing, found.incomplete), (1, 1, 2), empty)

    def test_none_of_these_is_an_answer_and_not_one_of_the_answers(self):
        from dataclasses import replace

        df = pd.DataFrame({"tv": [1, 0, 0, 1], "radio": [0, 0, 0, 0], "web": [0, 1, 0, 1]})
        d = replace(MEDIA, none_answer="3", nothing="missing")
        found = rs.tally(df, d)
        self.assertEqual([a.label for a in d.counted_answers()], ["Television", "Radio"])
        self.assertEqual(found.counts, (2, 0))
        self.assertEqual((found.nothing, found.no_answer, found.selecting), (1, 1, 2))
        self.assertEqual(found.contradictory, 1, "both an answer and “none of these”")

    def test_only_those_who_were_asked_can_have_answered(self):
        from dataclasses import replace

        df = PEOPLE.assign(user=["yes"] * 7 + ["no", None, "yes"])
        found = rs.tally(df, replace(MEDIA, asked={"column": "user", "operator": "equals",
                                                   "value": "yes"}))
        self.assertEqual((found.not_asked, found.asked), (2, 8))
        self.assertEqual(found.counts, (3, 2, 2), "the answer of a person who was not asked is out")
        self.assertEqual(found.unasked, 1, "and it is reported")
        for operator, value, asked in (("not_equals", "yes", 1), ("in", ["yes", "no"], 9)):
            rule = {"column": "user", "operator": operator, "value": value}
            self.assertEqual(rs.tally(df, replace(MEDIA, asked=rule)).asked, asked, operator)
        ages = PEOPLE.assign(age=[20, 30, NONE, 40, 50, 60, 70, 80, 10, 18])
        rule = {"column": "age", "operator": "greater", "value": 18}
        self.assertEqual(rs.tally(ages, replace(MEDIA, asked=rule)).asked, 7)

    def test_mentions_are_counted_once_a_person(self):
        df = pd.DataFrame({"first": [2, 1, 9, NONE, 3, 2], "second": [1, 1, NONE, NONE, 2, NONE],
                           "third": [NONE, 3, NONE, NONE, 1, NONE]})
        d = rs.with_columns(ResponseSet("why", "Why?", rs.CATEGORY, missing=("9",)), df.columns, df,
                            {}, {"first": {1: "Price", 2: "Quality", 3: "Service", 9: "Refused"}})
        self.assertEqual([(a.code, a.label) for a in d.answers],
                         [("1", "Price"), ("2", "Quality"), ("3", "Service")])
        found = rs.tally(df, d)
        self.assertEqual(found.counts, (3, 3, 2))
        self.assertEqual((found.no_answer, found.selecting, found.repeated), (2, 4, 1))

    def test_random_tables_are_counted_as_by_hand(self):
        random.seed(42)
        for case in range(300):
            n, columns = random.randint(1, 25), ("a", "b", "c", "d")[:random.randint(2, 4)]
            dichotomy = random.random() < .6
            codes = [1, 0, NONE, 9] if dichotomy else [1, 2, 3, NONE, 9]
            weights = [4, 5, random.choice((0, 2)), random.choice((0, 1))] if dichotomy else \
                [4, 3, 2, 5, random.choice((0, 1))]
            df = pd.DataFrame([random.choices(codes, weights, k=len(columns)) for _ in range(n)],
                              columns=columns, dtype=float)
            df["user"] = random.choices((1, 2, NONE), (6, 2, 1), k=n)
            answers = tuple(Answer(str(i), f"Answer {i}", c if dichotomy else "")
                            for i, c in enumerate(columns if dichotomy else "xyz", 1))
            d = ResponseSet(
                "q", "Question?", rs.DICHOTOMY if dichotomy else rs.CATEGORY, columns, answers,
                missing=("9",), none_answer=random.choice(("", "", answers[-1].code)),
                nothing=random.choice(("none", "missing")) if dichotomy else "none",
                empty=random.choice(("none", "missing")),
                partial=random.choice(("exclude", "unselected")),
                asked=random.choice((None, {"column": "user", "operator": "equals", "value": 1})))
            found = rs.tally(df, d)
            self.assertEqual((found.counts, groups_of(found)), by_hand(df, d),
                             f"case {case}: {d}\n{df}")


class DefinitionTests(unittest.TestCase):
    def test_a_code_is_the_same_as_a_number_and_as_a_text(self):
        for value, code in ((1, "1"), (1.0, "1"), ("1", "1"), (" 1 ", "1"), (True, "1"),
                            (False, "0"), (2.5, "2.5"), (None, ""), (NONE, ""), (pd.NA, ""),
                            (np.int64(3), "3"), ("Jā", "Jā")):
            self.assertEqual(rs.code_text(value), code, repr(value))

    def test_a_code_that_the_question_does_not_know_stops_the_count(self):
        """Neither an answer nor a missing one: the researcher has to say."""
        from dataclasses import replace

        df = PEOPLE.copy()
        df.loc[0, "web"], df.loc[1, "web"] = 2, 2
        found = dict(rs.problems(MEDIA, df))
        self.assertIn("web: 2 (n = 2)", found["answers.need.codes"]["codes"])
        with self.assertRaisesRegex(ValueError, "web: 2"):
            rs.analyze(df, MEDIA)
        self.assertEqual(rs.problems(replace(MEDIA, missing=("2",)), df), [])
        # In columns of mentions a code without an answer is unknown as well.
        mentions = ResponseSet("why", "Why?", rs.CATEGORY, ("first", "second"),
                               (Answer("1", "Price"), Answer("2", "Quality")))
        self.assertIn("answers.need.codes", dict(rs.problems(mentions, pd.DataFrame(
            {"first": [1, 2, 7], "second": [2, NONE, NONE]}))))

    def test_what_a_definition_still_needs_is_said(self):
        from dataclasses import replace

        cases = (({"name": "2nd"}, "answers.need.name"), ({"label": " "}, "answers.need.label"),
                 ({"columns": ("tv",)}, "answers.need.columns"),
                 ({"columns": ("tv", "radio", "gone")}, "answers.need.present"),
                 ({"selected": ""}, "answers.need.selected"),
                 ({"selected": "0"}, "answers.need.two_codes"),
                 ({"missing": ("0",)}, "answers.need.two_codes"),
                 ({"answers": (Answer("1", "A", "tv"), Answer("2", "", "radio"))},
                  "answers.need.labels"),
                 ({"answers": (Answer("1", "A", "tv"), Answer("2", "a", "radio"))},
                  "answers.need.distinct"),
                 ({"asked": {"column": "tv", "operator": "in", "value": []}},
                  "answers.need.asked"))
        import workspace_text as wt

        self.assertEqual(rs.problems(MEDIA, PEOPLE), [])
        for change, key in cases:
            found = rs.problems(replace(MEDIA, **change), PEOPLE)
            self.assertIn(key, dict(found), change)
            for language in ("en", "lv", "ru"):         # every one has words
                for text_key, values in found:
                    self.assertNotIn(text_key, wt.t(language, text_key, **values))

    def test_a_confirmation_holds_for_exactly_what_was_confirmed(self):
        from dataclasses import replace

        confirmed = MEDIA.confirm()
        self.assertTrue(confirmed.holds)
        self.assertTrue(replace(confirmed, name="other", label="Reworded?").holds)
        for change in ({"answers": confirmed.answers[:2]}, {"columns": ("tv", "radio")},
                       {"selected": "0", "unselected": "1"}, {"missing": ("9",)},
                       {"none_answer": "3"}, {"nothing": "missing"}, {"empty": "none"},
                       {"partial": "unselected"},
                       {"asked": {"column": "x", "operator": "equals", "value": 1}},
                       {"answers": (replace(confirmed.answers[0], label="TV"),
                                    *confirmed.answers[1:])}):
            self.assertFalse(replace(confirmed, **change).holds, change)

    def test_a_definition_is_stored_and_read_back(self):
        from dataclasses import replace

        rule = {"column": "user", "operator": "in", "value": ["1", "2"]}
        d = replace(MEDIA, missing=("9", "DK"), none_answer="3", asked=rule, source="spss").confirm()
        self.assertEqual(ResponseSet.from_dict(json.loads(json.dumps(d.to_dict()))), d)
        self.assertEqual(ResponseSet.from_json(d.to_json()), replace(d, source="user", confirmed={}))
        self.assertEqual(rs.register_from_json(json.loads(json.dumps(rs.register_json([d])))), [d])
        # A rule of a later version would change the percentages: not guessed.
        later = {**d.to_dict(), "nothing": "half"}
        with self.assertRaisesRegex(ValueError, "does not know"):
            ResponseSet.from_dict(later)
        self.assertEqual(rs.register_from_json({"sets": [later, d.to_dict()]}), [d])

    def test_answers_are_labelled_from_the_data(self):
        """From the variable labels, without what all of them share."""
        for labels, own in (
                (("Which media? [Radio]", "Which media? [Radar]"), ["Radio", "Radar"]),
                (("Uses: TV", "Uses: Web"), ["TV", "Web"]),
                (("Media – Social networks (X)", "Media – Social networks (Y)"), ["X", "Y"]),
                (("Laikraksts", "Tīmeklis"), ["Laikraksts", "Tīmeklis"])):
            made = rs.with_columns(ResponseSet(), ("a", "b"), None, dict(zip("ab", labels)))
            self.assertEqual([a.label for a in made.answers], own)
        # An answer keeps its number and its label when another column goes.
        made = rs.with_columns(MEDIA, ("radio", "web", "tablet"))
        self.assertEqual([(a.code, a.label) for a in made.answers],
                         [("2", "Radio"), ("3", "Web"), ("1", "tablet")])


class SuggestionTests(unittest.TestCase):
    def test_columns_that_look_like_one_question_are_offered(self):
        n = 40
        rng = np.random.RandomState(1)
        df = pd.DataFrame({"id": range(n), "age": rng.randint(18, 60, n),
                           **{f"q5_{i}": rng.randint(0, 2, n) for i in range(1, 5)},
                           "sex": rng.randint(1, 3, n),
                           **{f"What do you use? [{name}]": rng.choice(["Yes", ""], n)
                              for name in ("Shop", "Web")},
                           "note": ["text"] * n})
        found = rs.propose(df)
        self.assertEqual([(d.columns, d.selected, d.unselected) for d in found],
                         [(("q5_1", "q5_2", "q5_3", "q5_4"), "1", "0"),
                          (("What do you use? [Shop]", "What do you use? [Web]"), "Yes", "")])
        self.assertEqual([a.label for a in found[1].answers], ["Shop", "Web"])
        self.assertEqual([d.label for d in found], ["", "What do you use?"],
                         "a name such as q5 is no question")
        self.assertTrue(all(not d.holds for d in found), "only suggestions")
        self.assertEqual(len(rs.propose(df, taken=["q5_1"])[0].columns), 3)

    def test_the_items_of_a_scale_are_not_offered(self):
        rng = np.random.RandomState(2)
        df = pd.DataFrame({f"stress_{i}": rng.randint(1, 6, 60) for i in range(1, 7)})
        self.assertEqual(rs.propose(df), [])

    def test_the_codes_of_common_questionnaires_are_recognised(self):
        for codes, pair in (((1, 0), ("1", "0")), (("Yes", "No"), ("Yes", "No")),
                            ((1, 2), ("1", "2")), (("Jā", "Nē"), ("Jā", "Nē")),
                            ((1, NONE), ("1", "")), (("Checked", "Unchecked"),
                                                     ("Checked", "Unchecked")),
                            ((1, 5), None), ((3, 4), None)):
            columns = [pd.Series(codes * 3), pd.Series(codes[::-1] * 3)]
            self.assertEqual(rs.dichotomy_codes(columns), pair, codes)
        texts = [pd.Series(["Radio", None]), pd.Series([None, "Web"])]
        self.assertEqual(rs.dichotomy_codes(texts), (rs.ANYTHING, ""))

    def test_several_answers_in_one_cell_become_columns(self):
        df = pd.DataFrame({"uses": ["Shop, Delivery (courier, post)", "Shop", None, "",
                                    "Delivery (courier, post)", "Shop, Shop", "Web"]})
        self.assertEqual(rs.answers_in(df["uses"], ","),
                         {"Delivery (courier, post)": 2, "Shop": 3, "Web": 1})
        frame, record, made = rs.split_answers(df, "uses", ",", label="What do you use?")
        self.assertEqual(list(frame.columns), ["uses", "uses_1", "uses_2", "uses_3"])
        self.assertTrue(frame["uses"].equals(df["uses"]), "the source stays as it is")
        self.assertEqual(frame["uses_2"].fillna(-1).tolist(), [1, 1, -1, -1, 0, 1, 0])
        self.assertEqual(record["kind"], "split_answers")
        self.assertEqual(record["params"]["answers"], {"uses_1": "Delivery (courier, post)",
                                                       "uses_2": "Shop", "uses_3": "Web"})
        found = rs.tally(frame, made)
        self.assertEqual((found.counts, found.no_answer, found.answered), ((2, 3, 1), 2, 5))
        with self.assertRaisesRegex(ValueError, "Not in the list"):
            rs.split_answers(df, "uses", ",", answers=["Shop", "Web"])

    def test_the_lists_of_older_questionnaires_are_read_too(self):
        """Before D42 a dataset had only a cell like ["Price", "Service"]."""
        cells = ['["Price", "Service"]', '["Price"]', None, '["Service, fast", "Price"]'] * 4
        df = pd.DataFrame({"features": cells, "group": ["a", "b"] * 8})
        self.assertEqual(list(rs.splittable(df)), ["features"])
        frame, _, made = rs.split_answers(df, "features", ";")
        self.assertEqual([a.label for a in made.answers], ["Price", "Service", "Service, fast"])
        self.assertEqual(rs.tally(frame, made).counts, (12, 4, 4))

    def test_sentences_and_numbers_are_not_lists_of_answers(self):
        df = pd.DataFrame({"note": [f"I came, I saw number {i}, I left" for i in range(30)],
                           "size": ["1,5", "2,5", "3,0", "1,5", "2,5"] * 6,
                           "city": ["Riga", "Liepaja"] * 15})
        self.assertEqual(rs.splittable(df), {})


class ResultTests(unittest.TestCase):
    """The numbers of the result and what each percentage is a percentage of."""

    def result(self, df=PEOPLE, d=MEDIA, **options):
        return rs.analyze(df, d, **options)

    def test_every_base_is_named_and_gives_its_own_percentages(self):
        for base, people, said in (
                ("answered", 7, "everyone who answered the question"),
                ("selecting", 5, "everyone who selected at least one answer"),
                ("asked", 10, "everyone who was asked")):
            found = self.result(base=base)
            self.assertEqual(found.quantity("respondents").value, people)
            for code, n in zip("123", (3, 3, 2)):
                self.assertAlmostEqual(found.quantity(f"respondents:{code}").value,
                                       100 * n / people)
                self.assertAlmostEqual(found.quantity(f"responses:{code}").value, 100 * n / 8)
            self.assertIn(f"n = {people}, {said}", found.warnings[0])
            self.assertAlmostEqual(found.quantity("mean").value, 8 / people)

    def test_percentages_of_responses_add_up_and_those_of_respondents_need_not(self):
        table = self.result().tables[0]
        self.assertEqual(table.columns, ("Answer", "n", "% of responses", "% of respondents",
                                         "Individual 95% CI"))
        rows = {row[0]: row[1:] for row in table.rows}
        self.assertEqual(rows["Total"], ("8", "100.0", "114.3", "—"))
        self.assertEqual(rows["Nothing selected"][:3], ("2", "—", "28.6"))
        self.assertNotIn("Nothing selected", {r[0] for r in self.result(
            base="selecting").tables[0].rows}, "nobody in that base selected nothing")

    def test_the_way_from_the_rows_to_the_base_is_in_the_result(self):
        from dataclasses import replace

        rows = dict(self.result().tables[1].rows)
        self.assertEqual(rows, {"Rows in the data": "10", "No answer": "1",
                                "Incomplete answer, left out": "2", "Answered the question": "7",
                                "of these, nothing selected": "2",
                                "of these, at least one answer": "5"})
        df = PEOPLE.assign(user=[1] * 8 + [0, 0])
        asked = self.result(df, replace(MEDIA, asked={"column": "user", "operator": "equals",
                                                      "value": 1}))
        self.assertEqual(dict(asked.tables[1].rows)["Not asked"], "2")
        self.assertEqual((asked.sample["n_total"], asked.sample["n_used"]), (8, 5))

    def test_the_intervals_are_wilsons(self):
        from statsmodels.stats.proportion import proportion_confint

        for count, n in ((0, 7), (1, 7), (3, 7), (7, 7), (50, 1000), (1, 1), (0, 1)):
            low, high = proportion_confint(count, n, method="wilson")
            np.testing.assert_allclose(rs.wilson(count, n), (max(low, 0), min(high, 1)),
                                       rtol=1e-12, atol=1e-12)
        shown = self.result().quantity("respondents:1")
        low, high = proportion_confint(3, 7, method="wilson")
        self.assertAlmostEqual(shown.ci_low, 100 * low)
        self.assertAlmostEqual(shown.ci_high, 100 * high)
        self.assertEqual(shown.ci_method, "Wilson score interval")

    def test_each_group_is_counted_as_if_the_others_were_not_there(self):
        """A second way to the same numbers: the rows of one group alone,
        without groups. On 60 random tables, for every base."""
        chance = random.Random(42)
        for _ in range(60):
            n = chance.randint(1, 40)
            df = pd.DataFrame({name: [chance.choice([1, 0, 0, NONE]) for _ in range(n)]
                               for name in ("tv", "radio", "web")})
            df["town"] = [chance.choice(["Riga", "Liepaja", "Cesis", None]) for _ in range(n)]
            for base in rs.BASES:
                alone = {}
                for town in ("Cesis", "Liepaja", "Riga"):
                    rows = df[df["town"] == town]
                    if len(rows) and rs.tally(rows, MEDIA).base(base):
                        alone[town] = self.result(rows, base=base)
                if not alone:
                    continue
                found = self.result(df, base=base, group="town")
                self.assertEqual(found.inputs["groups"], list(alone))
                self.assertEqual(found.tables[:2], self.result(df, base=base).tables,
                                 "the first tables are about everyone, as before")
                rows = {(r[0], r[1]): r[2:] for r in found.tables[-1].rows}
                side = found.tables[2]
                self.assertEqual(side.columns, ("Answer", *alone, "All"))
                self.assertEqual(side.rows[0], ("Respondents, n", *(
                    str(one.quantity("respondents").value) for one in alone.values()),
                    str(found.quantity("respondents").value)))
                for number, (town, one) in enumerate(alone.items()):
                    self.assertEqual(found.quantity(f"by:{number}").value,
                                     one.quantity("respondents").value)
                    for row in one.tables[0].rows:
                        if row[0] != "Total":
                            self.assertEqual(rows[row[0], town], (row[1], row[3], row[4]))
                            self.assertEqual(dict((r[0], r[1 + number]) for r in side.rows)[row[0]],
                                             row[3])
                everyone = {r[0]: r[3] for r in found.tables[0].rows}
                for row in side.rows[1:]:
                    self.assertEqual(row[-1], everyone[row[0]])

    def test_what_has_to_be_known_of_the_groups_is_said(self):
        df = PEOPLE.assign(town=["Riga"] * 4 + ["Cesis"] + ["Liepaja"] + ["Riga"] * 2 + [None] * 2)
        found = self.result(df, group="town")
        said = " ".join(found.warnings)
        self.assertIn("Groups of “town”: 2. The percentages of a group are of its own", said)
        self.assertIn("No group in “town”: n = 2. They are counted among all", said)
        self.assertIn("Fewer than 10 respondents in: Cesis (n = 1), Riga (n = 4).", said)
        self.assertIn("Nobody in the base, left out: Liepaja.", said)
        self.assertIn("differences between them were not tested", " ".join(rs.interpretation(found)))
        self.assertEqual(found.title, "Answers to “Which media do you use?”, by “town”")
        without = self.result()
        self.assertNotIn("group", without.inputs, "a result without groups is what it was")
        with self.assertRaisesRegex(ValueError, "Nobody in the base has a value of “empty”"):
            self.result(PEOPLE.assign(empty=[NONE] * 10), group="empty")
        with self.assertRaisesRegex(ValueError, "has 13 different values; at most 12"):
            self.result(pd.concat([PEOPLE] * 2).assign(
                many=[str(i % 13) for i in range(20)]), group="many")

    def test_groups_have_the_labels_of_their_codes(self):
        df = PEOPLE.assign(g=[10, 2, 1] * 3 + [2])
        labels = {"1": "City", "2": "Town", "10": "Town"}
        self.assertEqual(self.result(df, group="g", labels=labels).inputs["groups"],
                         ["City", "Town (2)", "Town (10)"], "in the order of the codes")
        run = analysis_runs.run_multiple_response(df, MEDIA, group="g", labels=labels,
                                                  confirmed=True)
        self.assertIn("Town (10)", run.report)
        self.assertNotEqual(run.png, analysis_runs.run_multiple_response(
            df, MEDIA, confirmed=True).png, "the figure shows the groups")

    def test_many_groups_are_a_table_and_no_crowd(self):
        df = pd.concat([PEOPLE] * 4).assign(g=[i % 8 for i in range(40)])
        found = self.result(df, group="g")
        self.assertEqual([t.title for t in found.tables[2:]],
                         ["Answers by “g”: numbers and intervals"])

    def test_nobody_selected_anything(self):
        df = pd.DataFrame({"tv": [0, 0, 0], "radio": [0, 0, 0], "web": [0, 0, 0]})
        found = self.result(df)
        self.assertEqual(found.tables[0].rows[0][:4], ("Television", "0", "—", "0.0"))
        self.assertEqual(found.quantity("nothing").value, 100)
        with self.assertRaisesRegex(ValueError, "Nobody answered"):
            self.result(df, base="selecting")
        with self.assertRaisesRegex(ValueError, "Nobody answered"):
            self.result(df * NONE)

    def test_the_order_changes_nothing_but_the_order(self):
        listed, frequent = self.result(), self.result(order="frequency")
        self.assertEqual([r[0] for r in listed.tables[0].rows[:3]], ["Television", "Radio", "Web"])
        df = PEOPLE.rename(columns={"tv": "web", "web": "tv"})[["tv", "radio", "web"]]
        self.assertEqual([r[0] for r in self.result(df, order="frequency").tables[0].rows[:3]],
                         ["Radio", "Web", "Television"], "equals keep the order of the question")
        self.assertEqual({q.key: q.value for q in listed.quantities},
                         {q.key: q.value for q in frequent.quantities})

    def test_it_must_be_confirmed_and_only_describes(self):
        with self.assertRaisesRegex(ValueError, "Confirm"):
            analysis_runs.run_multiple_response(PEOPLE, MEDIA)
        run = analysis_runs.run_multiple_response(PEOPLE, MEDIA, confirmed=True)
        self.assertIn("not tested", run.summary)
        self.assertNotIn("p =", run.report)
        self.assertIsNotNone(run.png)
        self.assertEqual({row.p for row in run.evidence().rows}, {"Not calculated"})


class SpssTests(unittest.TestCase):
    """Multiple response sets of SPSS files, in and out."""

    def load(self, path=EXAMPLES / "sample_volunteering.sav"):
        return load_dataset_with_report(path)

    def test_the_sets_of_a_file_that_pspp_wrote(self):
        frame, report = self.load()
        why, news = report.response_sets
        self.assertEqual((why.name, why.label, why.kind, why.columns, why.missing),
                         ("why", "Why did you volunteer?", rs.CATEGORY,
                          ("why_1", "why_2", "why_3"), ("9",)))
        self.assertEqual([a.label for a in why.answers][:2],
                         ["To help other people", "To meet people"])
        self.assertEqual((news.kind, news.selected, news.unselected, news.missing),
                         (rs.DICHOTOMY, "1", "2", ("9",)))
        self.assertEqual([a.label for a in news.answers],
                         ["Television", "Radio", "Newspapers", "News websites", "Social networks"])
        self.assertFalse(why.holds or news.holds, "read, but not confirmed by the researcher")
        # The counts, straight from the file's cells.
        import pyreadstat

        raw, _ = pyreadstat.read_sav(str(EXAMPLES / "sample_volunteering.sav"), user_missing=True)
        self.assertEqual(rs.tally(frame, news).counts,
                         tuple(int((raw[c] == 1).sum()) for c in news.columns))
        self.assertEqual(rs.tally(frame, news).no_answer, int((raw["news_tv"] == 9).sum()))
        given = raw[list(why.columns)]
        self.assertEqual(rs.tally(frame, why).counts, tuple(
            int((given == code).any(axis=1).sum()) for code in range(1, 7)))

    def exported(self, folder, sets, frame=None, metadata=None):
        """(the changes announced before saving, the path) of an SPSS export."""
        from data_export import export_sav, plan_sav
        from export_bundle import codebook_for

        frame = PEOPLE if frame is None else frame
        session = ResearchSession()
        session.set_dataset(frame, "people.csv")
        if metadata:
            session.set_metadata(metadata)
        session.set_response_sets(sets)
        book = codebook_for(session)
        plan = plan_sav(frame, book)
        path = Path(folder) / "people.sav"
        export_sav(path, frame, book, plan=plan)
        return {key: values for _, key, values in plan.changes}, path

    def test_confirmed_sets_go_to_an_spss_file_and_come_back(self):
        from dataclasses import replace

        long_names = {"tv": "Kuros plašsaziņas līdzekļus lietojat: televīzija",
                      "radio": "Kuros plašsaziņas līdzekļus lietojat: radio",
                      "web": "Kuros plašsaziņas līdzekļus lietojat: tīmeklis"}
        frame = PEOPLE.rename(columns=long_names)
        media = replace(MEDIA, label="Kādus medijus jūs lietojat?", columns=tuple(long_names.values()),
                        answers=tuple(replace(a, column=long_names[a.column])
                                      for a in MEDIA.answers)).confirm()
        why = pd.DataFrame({"first": [1, 2, 3, 1, 2, NONE, 1, 2, 3, 1],
                            "second": [2, NONE, 1, NONE, 3, NONE, 2, NONE, NONE, 3]})
        reasons = rs.with_columns(ResponseSet("why", "Why?", rs.CATEGORY), why.columns, why, {},
                                  {"first": {"1": "Price", "2": "Quality", "3": "Service"}}).confirm()
        with TemporaryDirectory() as folder:
            changes, path = self.exported(folder, [media, reasons], pd.concat([frame, why], axis=1))
            self.assertNotIn("export.change.sets_left_out", changes)
            self.assertIn("export.change.set_rules", changes, "what SPSS has no place for is said")
            back, report = self.load(path)
            found = {d.name: d for d in report.response_sets}
            self.assertEqual(set(found), {"media", "why"})
            self.assertEqual((found["media"].label, found["media"].columns, found["media"].selected),
                             (media.label, media.columns, "1"))
            self.assertEqual(found["why"].columns, ("first", "second"))
            self.assertEqual(rs.tally(back, found["media"]).counts, rs.tally(frame, media).counts)
            self.assertFalse(found["media"].holds, "another program may have changed the file")

    def test_what_an_spss_file_cannot_hold_as_a_set_is_said(self):
        from dataclasses import replace

        ticks = PEOPLE.where(PEOPLE == 1)
        cases = ((MEDIA, PEOPLE, "not confirmed"),
                 (replace(MEDIA, selected=rs.ANYTHING, unselected="").confirm(), ticks,
                  "any entry is selected"))
        for definition, frame, reason in cases:
            with self.subTest(reason), TemporaryDirectory() as folder:
                changes, path = self.exported(folder, [definition], frame)
                self.assertIn("export.change.sets_left_out", changes)
                back, report = self.load(path)
                self.assertEqual(report.response_sets, ())
                self.assertEqual(list(back.columns)[:3], list(frame.columns)[:3])

    def test_two_questions_never_share_a_name(self):
        from dataclasses import replace

        twin = replace(MEDIA, name="Media", columns=("tv", "radio"),
                       answers=MEDIA.answers[:2]).confirm()
        with TemporaryDirectory() as folder:
            changes, path = self.exported(folder, [MEDIA.confirm(), twin])
            self.assertEqual(changes["export.change.sets_left_out"]["names"], "Media")
            self.assertEqual([d.name for d in self.load(path)[1].response_sets], ["media"])
        session = ResearchSession()
        session.set_dataset(PEOPLE, "people.csv")
        session.offer_sets([MEDIA, twin])
        self.assertEqual([d.name for d in session.response_sets], ["media", "Media_2"])

    @unittest.skipUnless(shutil.which("pspp"), "PSPP is not installed")
    def test_pspp_reads_the_sets_that_this_program_writes(self):
        with TemporaryDirectory() as folder:
            _, path = self.exported(folder, [MEDIA.confirm()])
            Path(folder, "show.sps").write_text(
                f"GET FILE='{path}'.\nMRSETS /DISPLAY NAME=ALL.\n", encoding="utf-8")
            done = subprocess.run(["pspp", "-O", "format=csv", "show.sps"], cwd=folder,
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            for part in ("$media", "Which media do you use?", "Dichotomies", "tv", "radio", "web"):
                self.assertIn(part, done.stdout)

    @unittest.skipIf(os.name == "nt", "a CSV has the line ends of its system")
    def test_the_examples_are_as_their_tool_makes_them(self):
        """The SPSS one only where PSPP is installed: another program made it."""
        done = subprocess.run([sys.executable, str(ROOT / "tools" / "make_answer_examples.py"),
                               "--check"], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class CodebookTests(unittest.TestCase):
    def test_a_codebook_has_the_questions_and_gives_them_back_to_confirm(self):
        from data_export import export_csv
        from export_bundle import codebook_for

        people = PEOPLE.assign(person=range(1, 11))     # no row is completely blank
        session = ResearchSession()
        session.set_dataset(people, "people.csv")
        with TemporaryDirectory() as folder:
            path = Path(folder) / "people.csv"
            session.set_response_sets([MEDIA.confirm()])
            export_csv(path, people, codebook_for(session))
            frame, report = load_dataset_with_report(path)
            self.assertEqual([d.to_json() for d in report.response_sets], [MEDIA.to_json()])
            self.assertEqual((report.response_sets[0].source, report.response_sets[0].holds),
                             ("codebook", False))
            self.assertEqual(rs.tally(frame, report.response_sets[0]), rs.tally(PEOPLE, MEDIA))

    def test_a_workbook_has_a_sheet_that_explains_them(self):
        from openpyxl import load_workbook

        from data_export import export_xlsx
        from export_bundle import codebook_for

        session = ResearchSession()
        session.set_dataset(PEOPLE, "people.csv")
        session.set_response_sets([MEDIA.confirm()])
        with TemporaryDirectory() as folder:
            path = Path(folder) / "people.xlsx"
            export_xlsx(path, PEOPLE, codebook_for(session))
            sheet = load_workbook(path)["Several answers"]
            rows = list(sheet.iter_rows(values_only=True))
        self.assertEqual(len(rows), 4)
        first = dict(zip(rows[0], rows[1]))
        self.assertEqual((first["Question"], first["Column"], first["Answer"], first["Selected"],
                          first["Not selected"], first["Confirmed by the researcher"]),
                         ("Which media do you use?", "tv", "Television", "1", "0", "yes"))

    def test_a_dataset_without_such_questions_is_exported_as_before(self):
        from export_bundle import codebook_for

        session = ResearchSession()
        session.set_dataset(PEOPLE, "people.csv")
        self.assertNotIn("response_sets", json.dumps(codebook_for(session).to_dict(), default=str))


class SessionTests(unittest.TestCase):
    """The questions belong to the dataset (docs D42)."""

    def session(self):
        session = ResearchSession()
        session.set_dataset(PEOPLE, "people.csv", path="/data/people.csv")
        session.set_response_sets([MEDIA.confirm()])
        return session

    def test_a_prepared_version_and_the_same_file_keep_the_confirmation(self):
        session = self.session()
        session.add_prepared_columns(PEOPLE.assign(total=PEOPLE.sum(axis=1)), [])
        self.assertTrue(session.response_sets[0].holds)
        session = self.session()
        session.set_dataset(PEOPLE.head(8), "people.csv", path="/data/people.csv")
        self.assertTrue(session.response_sets[0].holds, "the same file, read again")

    def test_another_table_with_the_same_columns_has_to_be_compared_again(self):
        session = self.session()
        session.set_dataset(1 - PEOPLE, "wave2.csv", path="/data/wave2.csv")
        self.assertEqual([d.to_json() for d in session.response_sets], [MEDIA.to_json()])
        self.assertFalse(session.response_sets[0].holds)
        session.set_dataset(PEOPLE[["tv", "radio"]], "other.csv", path="/data/other.csv")
        self.assertEqual(session.response_sets, [], "a column of the question is not there")

    def test_what_the_data_says_of_its_columns_goes_first(self):
        from dataclasses import replace
        from types import SimpleNamespace

        session = self.session()
        own = replace(MEDIA, label="Which media do you own?", source="spss")
        session.set_dataset(PEOPLE.head(5), "own.sav", path="/data/own.sav",
                            report=SimpleNamespace(metadata=None, response_sets=(own,)))
        self.assertEqual(session.response_sets, [own])

    def test_a_project_keeps_them_with_their_dataset(self):
        from project_session import ProjectBinding

        with TemporaryDirectory() as folder:
            session = ResearchSession()
            binding = ProjectBinding(session, Path(folder))
            project = binding.create("Media").id
            session.set_dataset(PEOPLE, "people.csv")
            session.set_response_sets([MEDIA.confirm()])
            first = binding.dataset_id
            session.set_dataset(1 - PEOPLE, "wave2.csv")
            self.assertFalse(session.response_sets[0].holds)
            second = binding.dataset_id
            session.set_response_sets([])
            binding.activate_dataset(first)
            self.assertEqual(session.response_sets, [MEDIA.confirm()])
            binding.activate_dataset(second)
            self.assertEqual(session.response_sets, [])
            # The same table again is the first dataset again, as it was left.
            session.set_dataset(PEOPLE, "people.csv")
            self.assertEqual((binding.dataset_id, session.response_sets), (first, [MEDIA.confirm()]))
            session.add_prepared_columns(PEOPLE.assign(total=1), [])
            self.assertEqual(session.response_sets, [MEDIA.confirm()])
            binding.close()

            again = ResearchSession()
            reopened = ProjectBinding(again, Path(folder))
            reopened.open(project)
            self.assertEqual(again.response_sets, [MEDIA.confirm()])
            reopened.close()

    def test_a_project_without_them_opens_as_before(self):
        from project_session import ProjectBinding

        with TemporaryDirectory() as folder:
            session = ResearchSession()
            binding = ProjectBinding(session, Path(folder))
            project = binding.create("Plain").id
            session.set_dataset(PEOPLE, "people.csv")
            kinds = {event["kind"] for event in binding.project.events()} \
                if hasattr(binding.project, "events") else set()
            self.assertNotIn("response_sets", kinds, "nothing is written that is not there")
            binding.close()
            binding.open(project)
            self.assertEqual(session.response_sets, [])
            binding.close()


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    unittest.main()
