"""Two answers of a questionnaire stay two answers, on every road to the table
(docs D56B.2, finding A).

The expected columns are written here by hand. They are not taken from the
program, and no test compares one road with another only: both could be wrong
in the same way, as they were.
"""

from __future__ import annotations

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import pandas as pd  # noqa: E402

import questionnaire_file as qf  # noqa: E402
import questionnaire_logic as ql  # noqa: E402
import response_sets as rs  # noqa: E402
import same_look  # noqa: E402
import survey_storage as ss  # noqa: E402

NONE = -1.0             # an empty cell, for the comparison


def uses(options, **more) -> dict:
    return {"key": "uses", "prompt": "Which of these do you use?", "kind": "multiple_choice",
            "options": list(options), **more}


# Pairs that a reader cannot tell apart, and why.
ALIKE = (
    ("spaces", "A B", "A  B"),
    ("spaces", "A B", "A\u00a0B"),              # a space that does not break
    ("spaces", "A B", "A\u2009B"),              # a thin space
    ("spaces", "A B", "A\tB"),
    ("spaces", "A B", "A\nB"),
    ("invisible", "AB", "A\u200bB"),            # a space of no width
    ("invisible", "reuse", "re\u00aduse"),      # a hyphen that is not shown
    ("invisible", "AB", "\ufeffAB"),
    ("composed", "caf\u00e9", "cafe\u0301"),    # one character, or a letter and an accent
    ("composed", "\u0123imene", "g\u0327imene"),
    ("letters", "CEO", "\u0421\u0415\u041e"),   # Latin and Cyrillic
    ("signs", "1-2", "1\u20132"),
    ("signs", "Don't know", "Don\u2019t know"),
    ("signs", '"Other"', "\u201cOther\u201d"),
    ("signs", "Other...", "Other\u2026"),
)
# Pairs that look different: each is a question somebody can answer.
DISTINCT = (("us", "US"), ("A.B", "A,B"), ("Yes", "Yes."), ("10\u00b2", "102"), ("A;B", "A; B;"),
            ("C", "C+"), ("+1", "-1"), ("caf\u00e9", "cafe"), ("\u0161", "s"), ("0", "O"), ("1", "l"),
            ("\u0451", "\u0435"), ("A/B", "A|B"), ("[A]", "(A)"))


class LookTests(unittest.TestCase):
    """Which labels a reader cannot tell apart."""

    def test_labels_that_look_the_same_are_found_and_the_reason_is_named(self):
        for reason, one, other in ALIKE:
            with self.subTest(one=one, other=other):
                self.assertEqual(same_look.alike([one, "Something else", other]), [(0, 2)])
                self.assertEqual(same_look.difference(one, other), reason)

    def test_labels_that_look_different_are_left_alone(self):
        for one, other in DISTINCT:
            with self.subTest(one=one, other=other):
                self.assertEqual(same_look.alike([one, other]), [])

    def test_signs_that_change_what_is_seen_are_kept(self):
        # Joiners shape emoji and some scripts; without them something else is seen.
        family, people = "\U0001f468\u200d\U0001f469\u200d\U0001f467", "\U0001f468\U0001f469\U0001f467"
        self.assertEqual(same_look.alike([family, people]), [])
        self.assertEqual(same_look.alike(["A\u200dB", "AB"]), [(0, 1)])


class StoredAnswerTests(unittest.TestCase):
    """Answers of a questionnaire that was published before labels were
    checked: what people chose is kept apart and counted apart."""

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def older(self, questions, title="An invented older study"):
        """Published by a program that did not check how labels look."""
        return ss.create_survey(self.root, title, "", questions, about={"restored": True})

    def table(self, questions, answers):
        survey = self.older(questions)
        for one in answers:
            ss.submit_response(self.root, survey.survey_id, one)
        return survey, ss.response_table(self.root, survey.survey_id)

    def columns(self, frame, *names):
        return [frame[name].fillna(NONE).tolist() for name in names]

    def test_three_people_who_choose_three_different_answers(self):
        _, table = self.table([uses(["A B", "A  B", "C"])],
                              [{"uses": ["A B"]}, {"uses": ["A  B"]}, {"uses": ["C"]}])
        self.assertEqual(self.columns(table.frame, "uses_1", "uses_2", "uses_3"),
                         [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
        found = rs.tally(table.frame, table.response_sets[0])
        self.assertEqual((found.counts, found.selecting, found.nothing), ((1, 1, 1), 3, 0))

    def test_two_answers_that_differ_in_spaces_only(self):
        """It could not even be opened: one column is no question."""
        _, table = self.table([uses(["A B", "A  B"])],
                              [{"uses": ["A B"]}, {"uses": ["A  B"]}, {"uses": ["A B", "A  B"]}, {}])
        self.assertEqual(self.columns(table.frame, "uses_1", "uses_2"),
                         [[1, 0, 1, NONE], [0, 1, 1, NONE]])

    def test_every_pair_has_two_columns_in_the_order_of_the_questionnaire(self):
        for one, other in [pair[1:] for pair in ALIKE] + list(DISTINCT):
            with self.subTest(one=one, other=other):
                _, table = self.table([uses(["First", one, other])], [
                    {"uses": [one]}, {"uses": [other]}, {"uses": ["First", other]}, {"uses": [one, other]}])
                self.assertEqual(self.columns(table.frame, "uses_1", "uses_2", "uses_3"),
                                 [[0, 0, 1, 0], [1, 0, 0, 1], [0, 1, 1, 1]])
                self.assertEqual(rs.tally(table.frame, table.response_sets[0]).counts, (1, 2, 3))

    def test_an_answer_may_hold_any_sign_that_separates_answers_elsewhere(self):
        options = ["A;B", "A", "B", "A, B", "A|B", '["A", "B"]', "[A", "B]", "(A; B"]
        _, table = self.table([uses(options)], [{"uses": [one]} for one in options])
        for place in range(len(options)):
            self.assertEqual(self.columns(table.frame, f"uses_{place + 1}"),
                             [[float(person == place) for person in range(len(options))]])

    def test_the_question_can_be_counted_and_its_rows_told_apart(self):
        for pair in (("A B", "A  B"), ("us", "US"), ("caf\u00e9", "cafe\u0301")):
            with self.subTest(pair=pair):
                _, table = self.table([uses([*pair, "Other"])],
                                      [{"uses": [pair[0]]}, {"uses": [pair[1]]}, {"uses": [pair[1]]}])
                made = table.response_sets[0]
                self.assertEqual(rs.problems(made, table.frame), [])
                self.assertTrue(made.holds)
                result = rs.analyze(table.frame, made)
                self.assertEqual([result.quantity(f"responses:{code}").value for code in "123"],
                                 [100 / 3, 200 / 3, 0])
                shown = [row[0] for row in result.tables[0].rows][:3]
                self.assertEqual(len({same_look.look(name).casefold() for name in shown}), 3, shown)
                self.assertTrue(shown[0].startswith(pair[0]) and "1" in shown[0], shown)

    def test_the_answer_that_excludes_the_others_is_the_right_one(self):
        _, table = self.table([uses(["None", "Radio", "None "[:4] + "\u00a0of these", "None of these"],
                                    none_option="None of these")],
                              [{"uses": ["None of these"]}, {"uses": ["None\u00a0of these"]}])
        made = table.response_sets[0]
        self.assertEqual(made.none_answer, "4")
        found = rs.tally(table.frame, made)
        self.assertEqual((found.counts, found.nothing, found.selecting), ((0, 0, 1), 1, 1))

    def test_questions_whose_names_begin_the_same_keep_their_own_columns(self):
        stem = "a" * 45
        questions = [{**uses(["x", "y"]), "key": f"{stem}{end}"} for end in ("1", "2")]
        questions.append({"key": f"{'a' * 40}_1", "prompt": "Something else", "kind": "number"})
        _, table = self.table(questions, [{f"{stem}1": ["x"], f"{stem}2": ["y"], f"{'a' * 40}_1": 7}])
        first, second = table.response_sets
        self.assertEqual(len({*first.columns, *second.columns, f"{'a' * 40}_1"}), 5)
        self.assertEqual([table.frame[c][0] for c in (*first.columns, *second.columns)], [1, 0, 0, 1])
        self.assertEqual(table.frame[f"{'a' * 40}_1"][0], 7)

    def test_the_codebook_names_every_column_with_its_own_answer(self):
        survey, _ = self.table([uses(["A B", "A  B", "C"])], [{"uses": ["A  B"]}])
        book = ss.survey_codebook(self.root, survey.survey_id)
        question = book["questions"][0]
        self.assertEqual(question["options"], ["A B", "A  B", "C"])
        self.assertEqual(list(question["answer_columns"]), ["uses_1", "uses_2", "uses_3"])
        self.assertEqual(len(set(question["answer_columns"].values())), 3)
        self.assertEqual([entry["reason"] for entry in book["labels_that_look_the_same"]], ["spaces"])
        self.assertEqual(book["labels_that_look_the_same"][0]["columns"], ["uses_1", "uses_2"])

    def test_the_file_of_the_responses_gives_the_same_columns_back(self):
        from data_loader import load_dataset

        survey, table = self.table([uses(["A B", "A  B", "A\u00a0B"])],
                                   [{"uses": ["A B"]}, {"uses": ["A  B"]}, {"uses": ["A\u00a0B", "A B"]}])
        written, _ = ss.export_survey_responses(self.root, survey.survey_id, self.root / "answers.csv")
        again = load_dataset(written)
        for place, column in enumerate(([1, 0, 1], [0, 1, 0], [0, 0, 1]), 1):
            self.assertEqual(pd.to_numeric(again[f"uses_{place}"]).tolist(), column)
            self.assertEqual(table.frame[f"uses_{place}"].tolist(), column)

    def test_a_single_choice_keeps_its_answers_apart(self):
        question = {"key": "way", "prompt": "Which way do you prefer?", "kind": "single_choice",
                    "options": ["A B", "A  B", "A\u00a0B"]}
        _, table = self.table([question], [{"way": text} for text in question["options"] * 2])
        self.assertEqual(rs.counted(table.frame["way"]), {"A B": 2, "A  B": 2, "A\u00a0B": 2})
        self.assertEqual(sorted(rs.group_labels(table.frame["way"]).values()),
                         ["A  B [1]", "A B [2]", "A\u00a0B [3]"], "groups can be told apart in a table")


class PublishingTests(unittest.TestCase):
    """No questionnaire goes out with answers that look the same."""

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def refused(self, questions, key):
        found = [p for p in ql.problems(questions, "An invented study") if p.key == key]
        self.assertTrue(found, key)
        with self.assertRaisesRegex(ValueError, "look the same"):
            ss.create_survey(self.root, "An invented study", "", questions)
        self.assertEqual(ss.list_surveys(self.root), [])
        return found[0]

    def test_answers_that_look_the_same_are_not_published(self):
        for kind in ("single_choice", "multiple_choice"):
            for reason, one, other in ALIKE:
                with self.subTest(kind=kind, one=one, other=other):
                    problem = self.refused([{**uses(["First", one, other]), "kind": kind}], "options_alike")
                    self.assertEqual((problem.values["first"], problem.values["second"],
                                      problem.values["reason"]), (2, 3, reason))

    def test_answers_that_look_different_are_published(self):
        for one, other in DISTINCT:
            with self.subTest(one=one, other=other):
                questions = [uses([one, other])]
                self.assertEqual(ql.problems(questions, "An invented study"), [])
                survey = ss.create_survey(self.root, "An invented study", "", questions)
                self.assertEqual(survey.questions[0]["options"], [one.strip(), other.strip()])

    def test_the_labels_of_a_scale_and_its_reasons_for_no_answer_too(self):
        scale = {"key": "calm", "prompt": "I feel calm", "kind": "rating_scale"}
        self.refused([{**scale, "value_labels": {"0": "Never", "1": "Not at all", "2": "Not  at all"}}],
                     "labels_alike")
        self.refused([{**scale, "value_labels": {"0": "Never", "1": "Do not know"},
                       "missing_options": {"DK": "Do not\u00a0know"}}], "labels_alike")
        self.refused([{**scale, "value_labels": {"0": "Never", "1": "Always"},
                       "missing_options": {"DK": "No answer", "PNA": "No  answer"}}], "labels_alike")

    def test_the_reason_has_words_in_every_language(self):
        import workspace_text as wt

        for reason, one, other in ALIKE:
            problem = ql.problems([uses([one, other])])[0]
            for language in ("en", "lv", "ru"):
                said = ql.said(problem, lambda key, **values: wt.t(language, key, **values))
                self.assertNotIn("qcheck.", said)
                self.assertNotIn("{", said)
                self.assertIn("1", said)
                self.assertIn("2", said)

    def test_a_published_version_from_before_opens_and_is_named(self):
        older = ss.create_survey(self.root, "An invented older study", "",
                                 [uses(["A B", "A  B", "C"])], about={"restored": True})
        self.assertEqual([s.survey_id for s in ss.list_surveys(self.root)], [older.survey_id])
        found = same_look.in_questions(older.questions)
        self.assertEqual([(one.index, one.part, one.first, one.second, one.reason) for one in found],
                         [(0, "options", 1, 2, "spaces")])

    def test_it_is_not_given_out_to_anybody_new(self):
        import survey_collection as sc

        older = ss.create_survey(self.root, "An invented older study", "",
                                 [uses(["A B", "A  B", "C"])], about={"restored": True})
        with self.assertRaises(sc.CollectionError) as error:
            sc.create(self.root, older)
        self.assertEqual(error.exception.reason, "alike")
        self.assertEqual(sc.of_survey(self.root, older.survey_id), [])


class ImportTests(unittest.TestCase):
    """Documents and files with such answers become drafts that hold them all."""

    LINES = ("Fictional drinks survey", "1. Which of these do you drink?", "A) Tea hot", "B) Tea  hot",
             "C) Coffee", "2. How often do you drink them?", "A) Daily", "B) Weekly",
             "3. Where do you drink them?", "A) Home", "B) Work")

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def word(self, lines) -> Path:
        from docx import Document

        document = Document()
        for line in lines:
            document.add_paragraph(line)
        path = self.root / "printed.docx"
        document.save(path)
        return path

    def held(self, question):
        """Every printed answer is there, and the check says which look alike."""
        self.assertEqual([same_look.look(x) for x in question["options"]], ["Tea hot", "Tea hot", "Coffee"])
        self.assertEqual(len(set(question["options"])), 3)
        problem = next(p for p in ql.problems([{**question, "page": 1}]) if p.key == "options_alike")
        self.assertEqual((problem.values["first"], problem.values["second"]), (1, 2))

    def test_the_simple_reader_of_documents(self):
        from survey_document_import import read_survey_document

        self.held(read_survey_document(self.word(self.LINES)).questions[0])

    def test_the_reader_of_scientific_documents(self):
        from scientific_survey_import import read_scientific_document

        found = read_scientific_document(self.word(self.LINES))
        self.held(found.instruments[0].questions[0].question)

    def test_both_readers_of_a_pdf(self):
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        from scientific_survey_import import read_scientific_document
        from survey_document_import import read_survey_document

        path, figure = self.root / "printed.pdf", plt.figure(figsize=(7, 6))
        for place, line in enumerate(self.LINES):
            figure.text(.07, .95 - .07 * place, line, fontsize=12)
        figure.savefig(path, format="pdf")
        plt.close(figure)
        self.held(read_survey_document(path).questions[0])
        self.held(read_scientific_document(path).instruments[0].questions[0].question)

    def test_an_answer_that_is_printed_twice_is_said_to_be(self):
        """The same words twice are one answer. It is not left out in silence."""
        from scientific_survey_import import read_scientific_document
        from survey_document_import import read_survey_document

        path = self.word([line.replace("Tea  hot", "Tea hot") for line in self.LINES])
        simple = read_survey_document(path)
        self.assertEqual(simple.questions[0]["options"], ["Tea hot", "Coffee"])
        self.assertTrue(any("twice" in note and "Tea hot" in note for note in simple.notes), simple.notes)
        instrument = read_scientific_document(path).instruments[0]
        self.assertEqual(instrument.questions[0].question["options"], ["Tea hot", "Coffee"])
        self.assertTrue(any("twice" in note and "Tea hot" in note for note in instrument.warnings),
                        instrument.warnings)

    def test_more_answers_than_a_question_can_have_are_named(self):
        from scientific_survey_import import read_scientific_document

        letters = "ABCDEFGHIJKLMN"
        lines = ["Fictional city survey", "1. Which city do you live in?",
                 *(f"□ City {letter}" for letter in letters),
                 "2. How often do you travel?", "A) Daily", "B) Weekly",
                 "3. Where do you travel?", "A) Home", "B) Work"]
        instrument = read_scientific_document(self.word(lines)).instruments[0]
        self.assertEqual(len(instrument.questions[0].question["options"]), 12)
        self.assertTrue(any("City M" in note and "City N" in note for note in instrument.warnings),
                        instrument.warnings)

    def test_a_questionnaire_file_keeps_them_and_cannot_be_published_unseen(self):
        survey = ss.create_survey(self.root, "An invented older study", "",
                                  [uses(["A B", "A  B", "C"])], about={"restored": True})
        reading = qf.read(qf.write(self.root / "older.questionnaire.json", qf.of_survey(survey)))
        self.assertEqual(reading.questions[0]["options"], ["A B", "A  B", "C"])
        self.assertTrue(reading.intact)
        self.assertEqual([p.key for p in ql.problems(reading.questions)], ["options_alike"])

    def test_typed_answers_stay_as_they_were_typed(self):
        """The field of the builder has one answer on a line."""
        from workspace_builder import QuestionnairesPage

        class Page:                      # what the field needs of the page
            draft, selected = [uses([])], 0
            _choices = staticmethod(QuestionnairesPage._choices)

        page = Page()
        QuestionnairesPage._set_choices(page, lines=["A B", "A  B", " C ", ""])
        self.assertEqual(page.draft[0]["options"], ["A B", "A  B", "C"])


class ListsInCellsTests(unittest.TestCase):
    """A table from elsewhere with several answers in one cell."""

    CELLS = pd.DataFrame({"uses": ["Social networks; Radio", "Social  networks", "Radio",
                                   "Social\u00a0networks;Radio", None]})

    def test_forms_that_look_the_same_are_not_joined_in_silence(self):
        self.assertEqual(rs.answers_in(self.CELLS["uses"], ";"),
                         {"Radio": 3, "Social  networks": 1, "Social networks": 1, "Social\u00a0networks": 1})
        self.assertEqual(rs.written_ways(self.CELLS["uses"], ";"),
                         {"Social networks": ["Social  networks", "Social networks", "Social\u00a0networks"]})
        with self.assertRaisesRegex(ValueError, "look the same"):
            rs.split_answers(self.CELLS, "uses", ";")

    def test_the_researcher_decides_that_they_are_one_answer(self):
        frame, record, made = rs.split_answers(self.CELLS, "uses", ";", together=True)
        self.assertEqual([a.label for a in made.answers], ["Radio", "Social networks"])
        self.assertEqual(frame["uses_1"].fillna(NONE).tolist(), [1, 0, 1, 1, NONE])
        self.assertEqual(frame["uses_2"].fillna(NONE).tolist(), [1, 1, 0, 1, NONE])
        self.assertEqual(record["params"]["joined"],
                         {"Social  networks": "Social networks", "Social\u00a0networks": "Social networks"})
        from data_export import _describe_step

        said = _describe_step(record["kind"], record["params"])
        self.assertIn("written in more than one way", said)

    def test_or_that_they_are_not(self):
        frame, record, made = rs.split_answers(self.CELLS, "uses", ";", together=False)
        self.assertEqual(len(made.answers), 4)
        self.assertEqual(frame[[f"uses_{n}" for n in (1, 2, 3, 4)]].iloc[:4].to_numpy().tolist(),
                         [[1, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [1, 0, 0, 1]])
        self.assertNotIn("joined", record["params"])
        self.assertEqual(rs.problems(made, frame), [], "their labels can be told apart")

    def test_a_list_of_this_program_is_read_as_it_was_written(self):
        """Before D42 a table had the list alone: its answers are exact."""
        df = pd.DataFrame({"uses": ['["A B"]', '["A  B", "C"]', '["C"]']})
        frame, _, made = rs.split_answers(df, "uses", ";", together=False)
        self.assertEqual(frame[["uses_1", "uses_2", "uses_3"]].to_numpy().tolist(),
                         [[0, 1, 0], [1, 0, 1], [0, 0, 1]])


class PageTests(unittest.TestCase):
    """What the researcher sees of it, in the program itself."""

    def setUp(self):
        from workspace_harness import Workspace

        self.ws = Workspace()
        self.addCleanup(self.ws.close)
        self.root = Path(self.ws.app.survey_root)

    def older(self, answers=("A B", "A  B", "C")):
        survey = ss.create_survey(self.root, "An invented older study", "", [uses(["A B", "A  B", "C"])],
                                  about={"restored": {"on": "2026-12-30"}})
        for one in answers:
            ss.submit_response(self.root, survey.survey_id, {"uses": [one]})
        return survey

    def there(self, data) -> bool:
        return bool(self.ws.find_all(data))

    def said(self, data) -> str:
        """The words of one part of the page."""
        return " ".join(str(value) for control in self.ws.controls(self.ws.find(data))
                        if isinstance(value := getattr(control, "value", None), str))

    def answers_view(self):
        self.ws.app.navigate("data")
        self.ws.segment("data-view", "data-view-answers")

    def test_a_version_from_before_is_named_where_it_is_used(self):
        survey = self.older()
        self.ws.app.navigate("questionnaires")
        self.assertIn("“A B”", self.said(f"q-alike-{survey.survey_id}"))
        self.ws.click(f"give-out-{survey.survey_id}")
        self.assertIn("look the same", self.said(f"q-alike-{survey.survey_id}"))
        self.assertFalse(self.there("qcol-key-create"), "nothing new is given out")

    def test_a_draft_says_at_its_question_what_is_wrong(self):
        self.ws.app.navigate("questionnaires")
        self.ws.app.pages["questionnaires"].load_draft([uses(["A B", "A\u00a0B"])], title="An invented study")
        for language, word in (("en", "spaces"), ("lv", "atstarpēm"), ("ru", "пробелах")):
            self.ws.app.set_language(language)
            self.ws.app.render()
            self.ws.click("q-item-0")
            self.assertIn(word, self.said("editor-problems"))
            self.assertTrue(self.ws.find("q-publish").disabled or self.there("q-problems"))

    def test_the_researcher_is_asked_about_forms_that_look_the_same(self):
        cells = ["Social networks; Radio", "Social  networks; Radio", "Radio", "Social networks",
                 "Social networks; Radio", "Radio; Social networks"] * 2
        for how, count in (("together", 2), ("apart", 3)):
            with self.subTest(how=how):
                session = self.ws.app.session
                session.clear()
                session.set_dataset(pd.DataFrame({"uses": cells, "age": range(12)}), "invented.csv")
                self.answers_view()
                self.ws.click("answers-split-uses")
                self.assertEqual(list(session.df.columns), ["uses", "age"], "nothing is decided yet")
                self.assertIn("“Social networks” (2)", self.said("answers-ways-uses"))
                self.ws.click(f"answers-{how}-uses")
                made = session.response_sets[0]
                self.assertEqual(len(made.answers), count)
                self.assertEqual(rs.problems(made, session.df), [])
                people = [int(session.df[a.column].sum()) for a in made.answers]
                self.assertEqual(sorted(people), [10, 10] if how == "together" else [2, 8, 10])

    def test_a_table_in_which_answers_were_joined_is_named_and_made_again(self):
        """As the program made it until D56B.2: two people in one column."""
        survey, session = self.older(), self.ws.app.session
        old = pd.DataFrame({"response_id": ["a", "b", "c"], "uses": ['["A B"]', '["A  B"]', '["C"]'],
                            "uses_1": [1.0, 1.0, 0.0], "uses_2": [0.0, 0.0, 1.0]})
        session.set_dataset(old, "Responses", origin="survey", survey_id=survey.survey_id)
        session.offer_sets([rs.ResponseSet(
            "uses", "Which of these do you use?", rs.DICHOTOMY, ("uses_1", "uses_2"),
            (rs.Answer("1", "A  B", "uses_1"), rs.Answer("2", "C", "uses_2")), source="questionnaire").confirm()])
        self.answers_view()
        self.assertIn("as one answer", self.said("answers-joined"))
        self.ws.app.navigate("questionnaires")
        self.ws.click(f"analyze-{survey.survey_id}")
        self.assertEqual([[a.label for a in d.answers] for d in session.response_sets],
                         [["A B [1]", "A  B [2]", "C"]], "the old definition named other columns")
        self.assertEqual(session.df[["uses_1", "uses_2", "uses_3"]].to_numpy().tolist(),
                         [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
        self.answers_view()
        self.assertFalse(self.there("answers-joined"))
        self.ws.click("answers-count")
        counted = session.results[0].run.result
        self.assertEqual([counted.quantity(f"respondents:{code}").value for code in "123"], [100 / 3] * 3)
        self.assertTrue(session.response_sets[0].holds, "counting does not change the words of the question")


if __name__ == "__main__":
    unittest.main()
