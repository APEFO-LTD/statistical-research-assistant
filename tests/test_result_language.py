"""D35: the engine's results in the language of a report.

* The rule (``result_language``): a sentence is recognised as a whole and its
  numbers and names go over unchanged; one that is not recognised stays in
  English and is counted; the researcher's words are never translated.
* The table (``result_phrases``): every entry can be recognised, has the same
  fields and the same numbers in three languages, and no text the engine can
  write is missing from it.
* Every method of the program: nothing is left in English in its texts,
  tables and figures, and every number of the English text is in the others.
* The report: Word, plain text, captions, figures, what is wide or outdated.

Synthetic data only.
"""

from __future__ import annotations

import ast
import asyncio
from collections import Counter
from dataclasses import replace
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest import mock
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("MPLBACKEND", "Agg")

from docx import Document  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import analysis_runs  # noqa: E402
import figure_numbers  # noqa: E402
from handbook_values import ENGAGEMENT, STRESS  # noqa: E402
from number_style import COMMA, POINT, NumberStyle  # noqa: E402
import research_report as rr  # noqa: E402
import result_language  # noqa: E402
from result_language import KINDS, Wording  # noqa: E402
import result_phrases as phrases  # noqa: E402
from test_number_style import (  # noqa: E402
    LEVELS, REPORT_JOBS, ReportCase, calculate, document_texts, every_run, read_comma, read_point,
)
from workspace_harness import Workspace  # noqa: E402
from workspace_state import ResearchSession  # noqa: E402

LANGUAGES = ("lv", "ru")
# What the study of these tests calls its variables and groups.
NAMES = [*STRESS, *ENGAGEMENT, *LEVELS, "on site", "online", "Business", "Engineering",
         "Social sciences", "What applies to you?", "I work", "I passed"]
# Words no Latvian or Russian sentence holds, once the names, what stands in
# quotes and the odds ratio (OR) are taken out.
ENGLISH = re.compile(r"\b(?:the|of|and|is|are|was|were|not|with|without|for|from|this|that|does|do"
                     r"|these|each|between|by|be|an|in|or|than|as|on|at|if|it)\b", re.I)
KEPT = re.compile("|".join(sorted(map(re.escape, NAMES), key=len, reverse=True))
                  + r"|“[^”]*”|«[^»]*»|\bOR\b")
MILESTONE = re.compile(r"Stage \d+\.\d+")
# Latin words a Russian text may hold: names of people, methods and libraries.
LATIN = frozenset("""
    Bartlett Bonferroni Box Cook Factor Fan Fisher Games Hayes Howell Hyndman McFadden McKelvey
    KDE LOWESS Oblimin Phi SciPy Varimax Wald Yates ml post hoc statsmodels
    """.split())


def english_in(text: str) -> str | None:
    """An English word left in a Latvian or Russian text."""
    found = ENGLISH.search(KEPT.sub(" ", text))
    return found and text[:300]


def latin_in(text: str) -> str | None:
    """A Latin word left in a Russian text. It finds a single word ("Items = 6")
    that :func:`english_in` cannot tell from a Latvian one."""
    words = re.findall(r"[A-Za-z][A-Za-z’']+", KEPT.sub(" ", text))
    left = [w for w in words if w.strip("’'") not in LATIN and w not in phrases.SYMBOLS]
    return f"{left}: {text[:300]}" if left else None


def wording(language: str, *names, notation: str = POINT) -> Wording:
    return Wording(language, NumberStyle(notation).naming(*names))


def report_texts(run):
    """What a report writes of a run, with the way it is translated."""
    yield from ((text, None) for text in (run.title, run.report, run.interpretation,
                                          *run.warnings) if text)
    for row in run.evidence().rows:
        yield row.parameter, None
    for table in run.tables:
        yield table.title, table


class SentenceTests(unittest.TestCase):
    """The rule, on sentences of the engine."""

    WELCH = ("A two-sided Welch’s independent-samples t test comparing {a} and {b} yielded "
             "t(153.72) = 2.50, p = .013.")

    def test_numbers_and_names_go_over_unchanged(self):
        text = self.WELCH.format(a="on site", b="online")
        self.assertEqual(wording("lv", "on site", "online")(text),
                         "Divpusējs Velča t tests neatkarīgām izlasēm, grupas on site un online: "
                         "t(153.72) = 2.50, p = .013.")
        self.assertEqual(wording("ru", "on site", "online")(text),
                         "Двусторонний t-критерий Уэлча для независимых выборок, группы on site и "
                         "online: t(153.72) = 2.50, p = .013.")

    def test_the_notation_of_the_report_is_applied_afterwards(self):
        words = wording("lv", notation=COMMA)
        self.assertEqual(words("Cronbach’s α = 0.83, 95% CI [0.79, 0.87]"),
                         "Kronbaha α = 0,83, 95% TI [0,79; 0,87]")
        self.assertEqual(words("At the conventional .05 level, the result is not statistically "
                               "significant."),
                         "Pie ierastā nozīmības līmeņa 0,05 rezultāts nav statistiski nozīmīgs.")

    def test_a_value_below_a_limit_has_one_sign(self):
        """The engine writes "p (Holm) = < .001" in the text of a family."""
        text = ("a and b: ρ = -.51, 95% CI [-.62, -.38], p (Holm) = < .001. A negative "
                "association in this sample; it does not show causation.")
        self.assertEqual(wording("lv", "a", "b", notation=COMMA)(text),
                         "a un b: ρ = -0,51, 95% TI [-0,62; -0,38], p (Holma korekcija) < 0,001. "
                         "Šajā izlasē negatīva sakarība; tā nepierāda cēloņsakarību.")
        self.assertEqual(wording("en", "a", "b")(text), text)

    def test_a_name_with_and_in_it_is_not_cut(self):
        text = self.WELCH.format(a="Food and drink", b="Rent")
        self.assertIn("grupas Food and drink un Rent:",
                      wording("lv", "Food and drink", "Rent")(text))
        # Without the names the sentence can be read in two ways: it is left alone.
        words = wording("lv")
        self.assertEqual(words(text), text)
        self.assertEqual(list(words.unknown), [text])

    def test_a_question_as_a_name_stays_one_name(self):
        name = "Q1. How old are you? (years)"
        words = wording("lv", name, "stress")
        self.assertEqual(words(f"Outcome: {name} | Grouping variable: stress"),
                         f"Rezultāta mainīgais: {name} | Grupu mainīgais: stress")
        self.assertEqual(words(f"{name}: n = 53, M = 59.00, SD = 10.14, Mdn = 60.00"),
                         f"{name}: n = 53, M = 59.00, SD = 10.14, Mdn = 60.00")
        self.assertEqual(words.unknown, {})

    def test_a_name_does_not_run_into_the_next_sentence(self):
        words = wording("lv")
        self.assertEqual(
            words("VIF above 5: hours, stress. Products of uncentred variables are collinear with "
                  "their components by construction."),
            "VIF virs 5: hours, stress. Necentrētu mainīgo reizinājumi jau pēc uzbūves ir "
            "kolineāri ar saviem komponentiem.")

    def test_what_is_not_recognised_stays_in_english_as_a_whole(self):
        new = "The new test of 2031 found a difference between a and b."
        words = wording("lv", notation=COMMA)
        self.assertEqual(words(new), new)
        # Between two known sentences only the new one is left.
        self.assertEqual(words(f"Correlation does not establish causation. {new} This does not "
                               "establish causality."),
                         f"Korelācija nepierāda cēloņsakarību. {new} Tas nepierāda cēloņsakarību.")
        self.assertEqual(list(words.unknown), [new], "counted once")

    def test_a_longer_text_that_only_begins_like_a_known_one_is_left(self):
        text = "Distribution of stress Across Independent Groups"
        self.assertEqual(wording("lv", "stress")(text), text)

    def test_a_table_in_the_text_is_read_under_its_heads(self):
        text = ("Pair | Mean diff. | 95% CI | p adj. | Sig.\n"
                "No - Yes | +2.08 | [-2.88, 7.04] | 0.581 | No")
        self.assertEqual(wording("lv", "No", "Yes")(text),
                         "Pāris | Vidējo starpība | 95% TI | Koriģētā p | Nozīmīgs\n"
                         "No - Yes | +2.08 | [-2.88, 7.04] | 0.581 | Nē")

    def test_words_of_the_data_are_never_taken_for_the_engines(self):
        words = wording("lv", "Mean", "small", "Group")
        title, heads, rows = words.table("Correlation matrix", ("Variable", "Mean", "small"), (
            ("Mean", "1.000", ".31"), ("Not applicable", "Not applicable", "—"),
            ("Calculation failed", "Calculation failed", "Unavailable")))
        self.assertEqual((title, heads), ("Korelāciju matrica", ("Mainīgais", "Mean", "small")))
        self.assertEqual(rows, (("Mean", "1.000", ".31"),
                                ("Not applicable", "Nav piemērojams", "—"),
                                ("Calculation failed", "Neizdevās aprēķināt", "Nav pieejams")))
        # An answer "Not applicable" beside a column of the data stays an answer.
        self.assertEqual(words("diet / sport | Yes | No\nNot applicable | 3 (2.10) | 4 (4.90)"),
                         "diet / sport | Yes | No\nNot applicable | 3 (2.10) | 4 (4.90)")
        self.assertEqual(words("small"), "small")

    def test_a_group_whose_name_is_a_number(self):
        """A tick label 1.0 is a number, whether or not a group is called so."""
        words = wording("lv", "1.0", "dose 1.5 mg", notation=COMMA)
        self.assertEqual((words("1.0"), words("dose 1.5 mg")), ("1,0", "dose 1.5 mg"))

    def test_a_category_that_is_a_number_has_the_marks_of_the_language(self):
        """D55: a cell without any word was left alone, with English marks."""
        for language, marks in (("lv", "“1”, %"), ("ru", "«1», %")):
            words = wording(language)
            _, _, rows = words.table("", ("Measure", "Estimate"), (("“1”, %", "45.6"),))
            self.assertEqual(rows, ((marks, "45.6"),))
            self.assertEqual((words("“1”, %"), words.cell("“1”, %")), (marks, marks))

    def test_a_name_or_a_symbol_inside_a_sentence_needs_no_translation(self):
        words = wording("lv", "stress", "exam 1", notation=COMMA)
        for name in ("r(stress, exam 1)", "stress (b1)", "exam 1"):
            self.assertEqual(words(f"{name}: 0.67, 95% CI [0.57, 0.75], p < .001."),
                             f"{name}: 0,67, 95% TI [0,57; 0,75], p < 0,001.")
        self.assertEqual(words.unknown, {})
        text = "The new thing: 0.67."
        self.assertEqual(words(text), "The new thing: 0,67.")
        self.assertEqual(list(words.unknown), [text])

    def test_a_list_of_names_keeps_the_names_whole(self):
        """"and" between two names is translated, inside a name it is not."""
        words = wording("lv", "Food and drink", "Rent", "3 of 9")
        self.assertEqual(
            words("Boxplots in 3 panels, one per variable: Food and drink, Rent and 3 of 9 "
                  "(n = 5 each)."),
            "Kastes diagrammas (paneļu skaits: 3), katram mainīgajam savs panelis: Food and drink, "
            "Rent un 3 of 9 (katrā n = 5).")
        # A name the report does not know could be read in two ways: left alone.
        text = "Small groups of Rent: other and more (n = 3)."
        self.assertEqual(words(text), text)

    def test_several_flags_in_one_cell(self):
        flags = "possibly reverse-keyed, not recoded, floor effect"
        _, _, rows = wording("lv", "i4").table("Item diagnostics", ("Item", "Flags"),
                                               (("i4", flags),))
        self.assertEqual(rows, (("i4", "iespējams, apgriezts, nav pārkodēts, grīdas efekts"),))

    def test_an_english_report_is_not_touched(self):
        words = wording("en")
        self.assertFalse(words.changes)
        for name, run in every_run():
            if not name.endswith(("lv", "ru")):
                self.assertEqual(words(run.report), run.report, name)

    def test_a_result_calculated_in_a_latvian_interface_is_read_too(self):
        runs = dict(every_run())
        kinds = [name[:-3] for name in runs if name.endswith(" lv")]
        self.assertTrue(kinds)
        for kind in kinds:
            english = runs[f"{kind} en"]
            for language in LANGUAGES:
                saved = runs[f"{kind} {language}"]
                self.assertNotEqual((saved.report, saved.interpretation),
                                    (english.report, english.interpretation))
                for target in ("en", *LANGUAGES):
                    words = wording(target, NAMES)
                    self.assertEqual(words(saved.report), words(english.report), (kind, target))
                    self.assertEqual(words(saved.interpretation), words(english.interpretation))
                    self.assertEqual(words.unknown, {})


class TableTests(unittest.TestCase):
    """The table of phrases itself."""

    FIELD = re.compile(r"\{(\w+)(?::(\w+))?\}")
    # What a field of each kind can hold, and how it is written afterwards.
    NESTED = "Fisher z transformation"
    SAMPLES = {"": "x_1", "k": "x_1", "n": "1.25", "v": "< .001", "p": "p = .013", "l": "1.25, 2.50",
               "pv": "= .031",
               "terms": "x_1, x_2 × x_1", "plus": "x_1 + x_2 × x_1", "own": "x_1: the first one"}
    # Lists of names, in English, Latvian and Russian.
    LISTS = {"names": ("x_2, x_1 and x_2", "x_2, x_1 un x_2", "x_2, x_1 и x_2"),
             "sizes": ("x_1 and x_2 (n = 5 each)", "x_1 un x_2 (katrā n = 5)",
                       "x_1 и x_2 (в каждой n = 5)"),
             "parts": ("x_1 3 of 9, x_2 4 of 9", "x_1 3 no 9, x_2 4 no 9", "x_1 3 из 9, x_2 4 из 9"),
             "pairs": ("x_1 and x_2; and 2 more pairs", "x_1 un x_2; un vēl pāri: 2",
                       "x_1 и x_2; и ещё пар: 2")}

    def fill(self, template, language, kinds=None, nested=None):
        """(the text with a value in every field, the kinds of the fields)."""
        kinds = kinds if kinds is not None else {
            field: kind for field, kind in self.FIELD.findall(template)}
        nested = nested or {"en": self.NESTED,
                            **dict(zip(LANGUAGES, phrases.SENTENCES[self.NESTED]))}
        place = {"en": 0, "lv": 1, "ru": 2}[language]

        def value(match):
            kind = kinds[match.group(1)]
            if kind in ("t", "s"):
                return nested[language]
            if kind in self.SAMPLES:
                return self.SAMPLES[kind]
            if kind in self.LISTS:
                return self.LISTS[kind][place]
            return phrases.words()[kind][0][place]
        return self.FIELD.sub(value, template), kinds

    def test_no_text_is_written_twice(self):
        tree = ast.parse((ROOT / "result_phrases.py").read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Dict):
                keys = Counter(ast.literal_eval(key) for key in node.keys
                               if isinstance(key, ast.Constant))
                self.assertEqual([key for key, count in keys.items() if count > 1], [])

    def test_the_fields_are_the_same_in_three_languages(self):
        known = {"", *KINDS, "k", *result_language.LISTS, *result_language._TERMS, *phrases.words()}
        self.assertEqual(set(self.LISTS), set(result_language.LISTS))
        for table in (phrases.sentences(), phrases.CELLS):
            for english, translations in table.items():
                fields = self.FIELD.findall(english)
                self.assertLessEqual({kind for _, kind in fields}, known, english)
                for text in translations:
                    self.assertEqual({(name, "") for name, _ in fields},
                                     set(self.FIELD.findall(text)), english)
                    self.assertEqual(text.count("{"), text.count("}"), english)

    def test_every_entry_is_recognised_and_loses_nothing(self):
        """Each sentence with a value in every field comes out as its
        translation with the same values: no other entry catches it first."""
        for language in LANGUAGES:
            for names in (("x_1", "x_2"), ()):
                words = wording(language, *names)
                for english, translations in phrases.sentences().items():
                    if not names and {"k", *self.LISTS} & {
                            kind for _, kind in self.FIELD.findall(english)}:
                        continue                 # only with names the report knows
                    text, kinds = self.fill(english, "en")
                    wanted, _ = self.fill(translations[LANGUAGES.index(language)], language, kinds)
                    self.assertEqual(words(text), wanted.replace(" = < ", " < "), english)
                self.assertEqual(words.unknown, {})

    def test_what_the_engine_writes_in_three_languages_is_recognised_in_all(self):
        from process_text import TEXT

        mean = {language: TEXT[language]["w.mean"] for language in ("en", *LANGUAGES)}
        words = {language: wording(language, "x_1", "x_2") for language in mean}
        for written, wanted in phrases.engine_sentences():
            for place, language in enumerate(mean):
                text, kinds = self.fill(written[place], language, nested=mean)
                for goal, target in enumerate(mean):
                    result, _ = self.fill(wanted[goal], target, kinds, mean)
                    if target != "en":
                        result = result.replace(" = < ", " < ")
                    self.assertEqual(words[target](text), result, written[0])

    def test_the_numbers_of_a_sentence_are_the_same_in_three_languages(self):
        """``.05``, ``1,999``, ``95%``: the numbers of the wording itself."""
        read = lambda text: sorted(re.findall(  # noqa: E731
            r"\d+(?:[.,]\d+)*", MILESTONE.sub("", self.FIELD.sub("", text))))
        for table in (phrases.sentences(), phrases.CELLS, phrases.STATUS):
            for english, translations in table.items():
                for text in translations:
                    self.assertEqual(read(text), read(english), english)

    def test_no_translation_is_missing_or_in_another_alphabet(self):
        rows = [(e, *t) for table in (phrases.sentences(), phrases.CELLS, phrases.STATUS,
                                      *phrases.COLUMNS.values()) for e, t in table.items()]
        rows += [row for words in phrases.WORDS.values() for row in words]
        for english, latvian, russian in rows:
            plain = self.FIELD.sub(" ", english)
            self.assertIsNone(re.search("[А-Яа-яЁё]", latvian), english)
            self.assertIsNone(re.search("[ĀāČčĒēĢģĪīĶķĻļŅņŠšŪūŽž]", russian), english)
            if not result_language.same_everywhere(plain):
                for text in (latvian, russian):
                    self.assertTrue(text.strip(), english)
                    if len(plain.split()) > 3:
                        self.assertNotEqual(text, english)
                        self.assertIsNone(english_in(self.FIELD.sub(" ", text)))


class EveryMethodTests(unittest.TestCase):
    """What the engine writes for every method of the program (the jobs of
    ``test_number_style``), as a report in Latvian or Russian writes it."""

    def test_no_sentence_or_cell_is_left_in_english(self):
        for language in LANGUAGES:
            for name, run in every_run():
                words, left = wording(language, NAMES), []
                for text, table in report_texts(run):
                    parts = [words(text)]
                    if table is not None:
                        _, heads, rows = words.table(text, table.columns, table.rows)
                        parts += [*heads, *(cell for row in rows for cell in row)]
                    left += filter(None, map(english_in, parts))
                    if language == "ru":
                        left += filter(None, map(latin_in, parts))
                self.assertEqual((list(words.unknown), left), ([], []), (name, language))

    def test_the_numbers_are_those_of_the_english_text(self):
        read = 0
        for language in LANGUAGES:
            for name, run in every_run():
                words = wording(language, NAMES, notation=COMMA)
                for text, table in report_texts(run):
                    pairs = [(text, words(text))]
                    if table is not None:
                        _, heads, rows = words.table(text, table.columns, table.rows)
                        pairs += zip(table.columns, heads)
                        pairs += [(str(old), new) for before, after in zip(table.rows, rows)
                                  for old, new in zip(before, after)]
                    for old, new in pairs:
                        self.assertEqual(old.count("\n"), new.count("\n"), name)
                        for before, after in zip(old.split("\n"), new.split("\n")):
                            self.assertEqual(Counter(read_point(before)), Counter(read_comma(after)),
                                             (name, language, before[:200], after[:200]))
                            read += len(read_comma(after))
        self.assertGreater(read, 8000)

    def test_names_are_never_changed(self):
        """Every name of the study stands in the translation as often as in
        the English text."""
        name_of = re.compile(r"(?<!\w)(?:%s)(?!\w)" % "|".join(
            sorted(map(re.escape, NAMES), key=len, reverse=True)))
        for language in LANGUAGES:
            for name, run in every_run():
                words = wording(language, NAMES)
                for text, _ in report_texts(run):
                    self.assertEqual(Counter(name_of.findall(words(text))),
                                     Counter(name_of.findall(text)), (name, language, text[:200]))

    def test_the_words_inside_the_figures(self):
        """What a report shows of a figure (its own caption is cut off)."""
        from matplotlib.text import Text

        from apa_figures import section_embeds_figure_header

        seen = []

        def look(figure, style):
            figure.canvas.draw()                       # the tick labels are made here
            height = figure.bbox.height
            for text in figure.findobj(Text):
                if text.get_text().strip() and text.get_visible():
                    box = text.get_window_extent()
                    seen.append((text.get_text(), (box.y0 + box.y1) / 2 / height))

        count = 0
        with mock.patch.object(figure_numbers, "rewrite", look):
            for name, run in every_run():
                if run.png is None or name.endswith(LANGUAGES):
                    continue
                seen.clear()
                with figure_numbers.written(NumberStyle(COMMA)):
                    run.draw()
                self.assertTrue(seen, name)
                cut = section_embeds_figure_header(name.split()[0])
                kept = [text for text, place in seen if not cut or place < 0.885]
                for language in LANGUAGES:
                    words = wording(language, NAMES, notation=COMMA)
                    written = [figure_numbers._text(text, words) for text in kept]
                    self.assertEqual(list(words.unknown), [], (name, language))
                    self.assertEqual(list(filter(None, map(english_in, written))), [], name)
                    for old, new in zip(kept, written):
                        self.assertEqual(Counter(read_point(old)), Counter(read_comma(new)), name)
                count += len(kept)
        self.assertGreater(count, 500)

    def test_the_words_of_a_figure_have_room(self):
        """No text or legend of a translated figure touches another one or
        leaves the picture, unless it did so in English. The note a chart prints
        under its plot counts too: the Results page shows it (D36)."""
        import matplotlib
        from matplotlib.legend import Legend
        from matplotlib.text import Text

        from apa_figures import section_embeds_figure_header

        rewrite = figure_numbers.rewrite

        def beyond(figure):
            """Labels of ticks past the end of an axis: matplotlib keeps them
            (``4.5`` on an axis that ends at 4.3) and does not draw them."""
            for axes in figure.axes:
                for axis in (axes.xaxis, axes.yaxis):
                    drawn = {id(tick) for tick in axis._update_ticks()}
                    for tick in (*axis.get_major_ticks(), *axis.get_minor_ticks()):
                        if id(tick) not in drawn:
                            yield from (tick.label1, tick.label2)

        def crowded(figure):
            """(pairs that touch, what is outside) by place in the figure."""
            figure.canvas.draw()
            width, height = figure.bbox.width, figure.bbox.height
            texts, boxes, inside, unseen = figure.findobj(Text), {}, {}, set(beyond(figure))
            for place, text in enumerate(texts):
                if text.get_text().strip() and text.get_visible() and text not in unseen:
                    box = text.get_window_extent()
                    if not cut or (box.y0 + box.y1) / 2 / height < 0.885:
                        boxes[place] = box
            for number, legend in enumerate(figure.findobj(Legend)):
                key, own = f"legend {number}", legend.findobj(Text)
                boxes[key] = legend.get_window_extent()
                inside[key] = {place for place, text in enumerate(texts) if text in own}
            touch = {(a, b) for a, one in boxes.items() for b, two in boxes.items()
                     if str(a) < str(b) and b not in inside.get(a, ()) and a not in inside.get(b, ())
                     and min(one.x1, two.x1) - max(one.x0, two.x0) > 2
                     and min(one.y1, two.y1) - max(one.y0, two.y0) > 3}
            outside = {place for place, box in boxes.items()
                       if box.x0 < 0 or box.x1 > width or box.y0 < 0 or box.y1 > height}
            return touch, outside, [text.get_text() for text in texts]

        def look(figure, style):
            before = crowded(figure)
            rewrite(figure, style)
            touch, outside, texts = crowded(figure)
            say = lambda place: texts[place] if isinstance(place, int) else place  # noqa: E731
            found.extend([tuple(map(say, pair)) for pair in touch - before[0]])
            found.extend([say(place) for place in outside - before[1]])

        # The font matplotlib brings, as on a researcher's computer and on CI.
        with mock.patch.object(figure_numbers, "rewrite", look), \
                matplotlib.rc_context({"font.family": "DejaVu Sans"}):
            for name, run in every_run():
                if run.png is None or name.endswith(LANGUAGES):
                    continue
                key = name.split()[0]
                cut = section_embeds_figure_header(key)
                for language in LANGUAGES:
                    found = []
                    with figure_numbers.written(wording(language, NAMES, notation=COMMA)):
                        run.draw()
                    self.assertEqual(found, [], (name, language))

    def test_a_note_longer_than_the_picture_goes_on_a_second_line(self):
        from matplotlib.figure import Figure

        figure = Figure(figsize=(9, 3), dpi=100)
        name = "a very long name of a group of people in a survey"
        note = figure.text(0.02, 0.05, f"Outcomes by {name}. The dashed line marks no association. "
                           "Points are complete cases.", fontsize=9)
        short = figure.text(0.02, 0.5, "Before", fontsize=9)
        self.assertLess(note.get_window_extent().x1, figure.bbox.width)
        note.set_text(note.get_text() + " Correlation does not establish causation.")
        figure_numbers.rewrite(figure, wording("ru", name))
        self.assertGreater(note.get_text().count("\n"), 0)
        self.assertLessEqual(note.get_window_extent().x1, figure.bbox.width)
        self.assertEqual(short.get_text(), "До")

    def test_the_checks_before_an_analysis_are_translated(self):
        from interpretation_i18n import translate_assumption
        from interpretation_wizard import METHOD_PROFILES

        checks = {check for profile in METHOD_PROFILES.values() for check in profile.assumptions}
        checks |= {check for _, run in every_run() for check in run.evidence().assumptions}
        for language in LANGUAGES:
            self.assertEqual([c for c in checks if translate_assumption(c, language) == c], [])


class EngineSourceTests(unittest.TestCase):
    """The runs above bring out only some of what the engine can write. Here
    its source is read: every text with words is in the table, or stands where
    no report takes it from. A new sentence of the engine fails this test
    until it is translated."""

    MODULES = """
        ancova_reporting chi_square_reporting correlation_reporting factor_reporting
        group_comparison_reporting logistic_reporting omega_reporting omnibus_reporting
        paired_reporting posthoc_reporting regression_reporting reliability_reporting
        repeated_reporting paired_presentation interpretation_wizard interpretation_docx
        apa_figures analysis_runs batch_correlation batch_groups item_diagnostics
        explore_analysis variable_tables linear_model multiple_comparisons correlation
        correlation_matrix chi_square group_comparison omnibus_analysis paired_analysis
        posthoc_analysis repeated_analysis regression_analysis logistic_analysis ancova_analysis
        factor_exploration omega_analysis reliability omega_bootstrap process_models
        process_reporting ancova_charts batch_charts chi_square_charts correlation_charts
        correlation_matrix_charts descriptive_charts factor_charts group_comparison_charts
        logistic_charts omega_charts omnibus_charts paired_charts process_charts
        regression_charts reliability_charts repeated_charts
        effect_intervals one_sample categorical_tests partial_correlation response_tests
        essential_charts model_design logistic_model factorial_anova model_charts
    """.split()
    # Where a text stands (a function, "=" and a name it is given to, "()" and
    # the call it is given to) and why no report has it.
    ELSEWHERE = frozenset({
        # shown by the classic interface only
        "=ALPHA_GUIDE", "ALPHA_GUIDE", "paired_descriptives",
        # styles of a Word document and what a picture file says of itself
        "_style", "running_text", "=title_paragraph", "()fig.savefig",
        # what the program says before a method runs: advice, refusals, choices
        "recommend_method", "recommend_group_test", "recommend_omnibus_test",
        "recommend_paired_test", "=CONFIRM_INDEPENDENT", "=CONSTRUCT_MESSAGE", "=LINEAR_MODEL_MESSAGE",
        "=TOTALS_MESSAGE", "=MAGNITUDE_RULES", "item_response_problems",
        "confirmed_reverse_keys", "_check_inputs",
        # how a saved number was obtained: kept in the project, not in a report
        "structured", "structured_result", "from_dict", "_quantity", "=provenance",
        "_change_of", "_omega_without", "=ci_fields", "=omega_fit", "=alpha", "=alpha_ci",
        "=r", "=a_del", "=loading", "=method", "BootstrapInfo", "OmegaBootstrapCI",
        "()notes.append", "_omega_full =note", "()_provenance",
        # a chart in words and the data of its file; names of the program itself
        "describe_chart", "()savefig", "=__all__",
        # tables of their own in three languages (result_phrases reads them)
        "=TEMPLATES", "=GROUP_TEMPLATES",
        # settings of the drawing library
        "()matplotlib.use", "=style", "()any",
    })
    DRAWING = frozenset({"Blues", "lower left", "offset points", "DejaVu Sans"})
    # The number and title these modules draw into their charts: a page and a
    # report cut them off. The note under the plot stays on the page (D36).
    CAPTION = frozenset({"()fig.text"})
    CUT = frozenset("""
        ancova_charts chi_square_charts correlation_charts correlation_matrix_charts factor_charts
        group_comparison_charts logistic_charts omega_charts omnibus_charts paired_charts
        regression_charts reliability_charts repeated_charts explore_analysis
    """.split())
    # Refusals that a table quotes when one pair, outcome or coefficient could
    # not be calculated; the rest of them stop the whole method before it runs.
    QUOTED = ("omega_analysis", "omega_bootstrap", "correlation", "group_comparison",
              "batch_correlation", "batch_groups")
    BEFORE = re.compile(
        r"Choose |Confirm |Select |Unknown |Identifiers |Use at least |Spearman p: "
        r"|Pearson requires |Welch’s t test requires |Bootstrap replications |Seed must "
        r"|Confidence level |alpha and the CI |The batch group |The bootstrap interval is used "
        r"|\x00 (?:holds text|is an identifier)")
    # The methods of docs D55 say why they refuse data in every language. What
    # the page asks for before it runs them is a text of the interface.
    REFUSING = ("one_sample", "categorical_tests", "partial_correlation", "response_tests",
                "model_design", "logistic_model", "factorial_anova")
    ASKED = re.compile(
        r"Choose |Confirm |Unknown |Identifiers |An identifier |A one-sample t test requires |Enter "
        r"|Say what you expect|The expected |At least two categories with an expected "
        r"|At most \x00 categories |A variable was chosen twice|A product needs "
        r"|The answers of one question |“\x00” occurs in the data"
        r"|\x00 (?:is an identifier|looks like an identifier|is no category variable)")
    GAP = "\x00"

    def texts(self, module, raised=False):
        """(places, line, text with a gap for each value) in a module: what it
        writes, or (``raised``) what it refuses with."""
        gap = self.GAP

        def walk(node, places):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                places = (*places, node.name)
                node = ast.Module(body=node.body, type_ignores=[])
            elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                target = node.targets[0] if isinstance(node, ast.Assign) else node.target
                places = (*places, "=" + ast.unparse(target))
            elif isinstance(node, ast.Raise):
                if not raised:
                    return
                places = (*places, "raise")
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                return                                  # a docstring
            elif isinstance(node, ast.Call):
                places = (*places, "()" + ast.unparse(node.func))
            elif isinstance(node, ast.JoinedStr):
                yield places, node.lineno, "".join(
                    part.value if isinstance(part, ast.Constant) else gap for part in node.values)
                return
            elif isinstance(node, ast.Constant):
                if isinstance(node.value, str):
                    yield places, node.lineno, node.value
                return
            for child in ast.iter_child_nodes(node):
                yield from walk(child, places)

        yield from walk(ast.parse((ROOT / f"{module}.py").read_text(encoding="utf-8")), ())

    def missing(self, texts):
        """The parts of ``texts`` that no entry of the table holds."""
        field = re.compile(r"\{\w+(?::\w+)?\}")
        plain = lambda text: field.sub(self.GAP, text).replace(  # noqa: E731
            self.GAP + "%", self.GAP)
        known = [plain(text) for text in (*phrases.sentences(), *phrases.CELLS, *phrases.STATUS)]
        known += [plain(text) for rows in (phrases.engine_sentences(), phrases.engine_cells())
                  for written, _ in rows for text in written]
        known += [word for rows in (*phrases.words().values(),) for row in rows for word in row]
        known += [word for rows in phrases.columns().values() for word in rows]
        known = "\n".join(known)
        phrase = re.compile(r"[A-Za-z]{2,}[ :\x00].*[A-Za-z]{2,}|^[A-Z][a-z]{2,}")
        words = wording("lv")
        for where, text in texts:
            for part in re.split(r"\n|(?<=[.!?])\s+| \| ", plain(text)):
                whole, part = part, part.strip(" ;.,:(|")
                bits = [bit for bit in part.split(self.GAP) if bit.strip()]
                if not bits or not phrase.search(part) or part in self.DRAWING or \
                        result_language.same_everywhere(part):
                    continue
                if self.GAP not in whole and words.sentence(whole) is not None:
                    continue                         # a number stands in it as a field
                if not re.search(r"[^\n]*?".join(map(re.escape, bits)), known):
                    yield f"{where} {part}".replace(self.GAP, "{}")

    def test_every_text_of_the_engine_has_a_translation(self):
        read = []
        for module in self.MODULES:
            left_out = self.ELSEWHERE | (self.CAPTION if module in self.CUT else frozenset())
            for places, line, text in self.texts(module):
                if left_out.isdisjoint((*places, *map(" ".join, zip(places, places[1:])))):
                    read.append((f"{module}.py:{line} {places}", text))
        self.assertGreater(len(read), 1000)
        missing = list(self.missing(read))
        self.assertEqual(missing, [], "\n".join(missing))

    # Chart Studio puts these together from parts; the views of OwnChartTests
    # bring out each of them whole.
    PARTS = frozenset({
        f"{GAP}s of {GAP} variables on one axis, each split by {GAP} ({GAP}): {GAP}",
        f"The line for {GAP} uses {GAP} of {GAP} rows; rows lacking {GAP}, {GAP}{GAP} are left out.",
        f"; and {GAP} more pairs"})

    def test_every_text_about_a_chart_of_chart_studio_has_a_translation(self):
        read = [(f"chart_studio.py:{line} {places}", text)
                for places, line, text in self.texts("chart_studio")
                if places and (re.fullmatch(r"_\w+_(?:sentences?|warnings)|chart_warnings", places[0])
                               or places[0] in ("=STANDARDIZE_WARNING", "=CASE_HANDLING",
                                                "_default_title", "_sentences"))
                and text not in self.PARTS]
        self.assertGreater(len(read), 100)
        missing = list(self.missing(read))
        self.assertEqual(missing, [], "\n".join(missing))

    def test_every_refusal_that_a_table_quotes_has_a_translation(self):
        read = [(f"{module}.py:{line}", text) for module in self.QUOTED
                for places, line, text in self.texts(module, raised=True)
                if "raise" in places and not self.BEFORE.match(text)]
        self.assertGreater(len(read), 15)
        missing = list(self.missing(read))
        self.assertEqual(missing, [], "\n".join(missing))

    def test_every_refusal_of_the_new_methods_has_a_translation(self):
        """They are read on the page as well (tests/test_refusals.py)."""
        read = [(f"{module}.py:{line}", text) for module in self.REFUSING
                for places, line, text in self.texts(module, raised=True)
                if "raise" in places and not self.ASKED.match(text)]
        self.assertGreater(len(read), 35)
        missing = list(self.missing(read))
        self.assertEqual(missing, [], "\n".join(missing))


class OwnChartTests(unittest.TestCase):
    """Charts the researcher made for the report in Chart Studio."""

    XY = ("study_hours", "exam_2")
    VIEWS = (
        dict(kind="histogram", variables=("exam_1",)),
        dict(kind="histogram", variables=("exam_1", "exam_2"), density="kde"),
        dict(kind="histogram", variables=("exam_1",), group="faculty", density="normal"),
        dict(kind="frequency_polygon", variables=("exam_1",)),
        dict(kind="frequency_polygon", variables=("exam_1", "exam_2")),
        dict(kind="frequency_polygon", variables=("exam_1",), group="course_format"),
        dict(kind="boxplot", variables=("exam_2",)),
        dict(kind="boxplot", variables=("exam_2",), group="faculty", show_points=True),
        dict(kind="boxplot", variables=("exam_1", "exam_2"), show_outliers=False),
        dict(kind="boxplot", variables=("exam_1", "study_hours"), standardize=True),
        dict(kind="violin", variables=("exam_2",)),
        dict(kind="violin", variables=("exam_1", "exam_2")),
        dict(kind="violin", variables=("exam_2",), group="faculty", show_points=True),
        dict(kind="multi_boxplot", variables=("exam_1", "exam_2"), multibox_layout="panels"),
        dict(kind="multi_boxplot", variables=("exam_1", "exam_2"), multibox_layout="sequential"),
        dict(kind="multi_boxplot", variables=("exam_1", "exam_2"), multibox_layout="sequential",
             group="faculty"),
        dict(kind="multi_boxplot", variables=("exam_1", "exam_2"), multibox_layout="by_group",
             group="faculty"),
        dict(kind="scatter", variables=XY), dict(kind="scatter", variables=XY, trend="ols"),
        dict(kind="scatter", variables=XY, trend="lowess", group="faculty"),
        dict(kind="heatmap", variables=("exam_1", "exam_2", "stress")),
        dict(kind="heatmap", variables=("exam_1", "exam_2", "stress"),
             correlation_method="spearman"),
        dict(kind="heatmap", variables=("exam_1", "exam_2", "stress"),
             correlation_method="kendall"),
        dict(kind="qq", variables=("exam_1",)), dict(kind="qq", variables=("exam_1", "exam_2")),
        dict(kind="qq", variables=("exam_1",), group="faculty"),
        dict(kind="line", variables=("stress_1", "exam_2")),
        dict(kind="line", variables=("stress_1", "exam_1", "exam_2")),
        dict(kind="line", variables=("stress_1", "exam_2"), group="course_format"),
        dict(kind="faceted", variables=("exam_1",), group="faculty"),
        dict(kind="faceted", variables=("exam_1", "exam_2"), group="faculty",
             facet_kind="boxplot"),
    )

    @classmethod
    def setUpClass(cls):
        import chart_studio
        from chart_views import ChartState
        from test_number_style import study

        cls.cs, frame, cls.states = chart_studio, study(), []
        cls.frame = frame
        for view in cls.VIEWS:
            spec = chart_studio.ChartSpec(**view)
            source = chart_studio.snapshot(frame, spec.variables, spec.group)
            cls.states.append(ChartState(source=source, views=[spec], report=0))

    def test_every_kind_is_here(self):
        self.assertEqual({view["kind"] for view in self.VIEWS}, set(self.cs.KINDS))
        self.assertEqual({view.get("multibox_layout", "single") for view in self.VIEWS},
                         set(self.cs.MULTIBOX_LAYOUTS))

    def test_titles_notes_and_words_are_translated(self):
        from matplotlib.text import Text

        drawn, rewrite = [], figure_numbers.rewrite

        def look(figure, style):
            rewrite(figure, style)
            figure.canvas.draw()
            drawn.extend(text.get_text() for text in figure.findobj(Text))

        with mock.patch.object(figure_numbers, "rewrite", look):
            for place, (view, state) in enumerate(zip(self.VIEWS, self.states)):
                english = state.report_figure()
                self.assertFalse(drawn, "an English report draws the chart as it was")
                language = LANGUAGES[place % 2]       # each picture is drawn in one of them
                words = wording(language, NAMES)
                _, title, note = state.report_figure(words)
                self.assertTrue(drawn)
                self.assertEqual(list(words.unknown), [], view)
                self.assertEqual(list(filter(None, map(english_in, (title, note, *drawn)))), [])
                self.assertNotEqual((title, note), english[1:], view)
                self.assertEqual(Counter(read_point(english[1] + " " + english[2])),
                                 Counter(read_point(title + " " + note)), view)
                other = wording(LANGUAGES[1 - place % 2], NAMES)
                for text in english[1:]:
                    self.assertIsNone(english_in(other(text)))
                self.assertEqual(list(other.unknown), [], view)
                drawn.clear()

    # Views that warn of something: small, empty and constant groups, ranges, units.
    WARNING = (
        dict(kind="boxplot", variables=("exam_2",), group="pair"),
        dict(kind="boxplot", variables=("exam_1", "big")),
        dict(kind="boxplot", variables=("exam_1", "exam_2"),
             units=(("exam_1", "points"), ("exam_2", "marks"))),
        dict(kind="boxplot", variables=("exam_1", "hole"), standardize=True),
        dict(kind="boxplot", variables=("exam_1",), group="two_faculties"),
        dict(kind="multi_boxplot", variables=("exam_1", "exam_2"), group="faculty",
             multibox_layout="single"),
        dict(kind="violin", variables=("exam_1", "constant")),
        dict(kind="violin", variables=("few", "exam_1")),
        dict(kind="violin", variables=("exam_1",), group="faculty"),
        dict(kind="histogram", variables=("constant",), density="kde"),
        dict(kind="histogram", variables=("few",), density="normal"),
        dict(kind="qq", variables=("few",)),
        dict(kind="scatter", variables=("few", "exam_1"), trend="ols"),
        dict(kind="scatter", variables=("constant", "exam_1"), trend="lowess"),
        dict(kind="scatter", variables=("hole", "exam_2"), group="two_faculties"),
        dict(kind="heatmap", variables=("exam_1", "constant", "hole", "few"), standardize=True),
        dict(kind="line", variables=("year", "exam_1", "hole")),
        dict(kind="line", variables=("year", "hole"), group="two_faculties"),
        dict(kind="faceted", variables=("exam_1", "exam_2"), group="faculty", facet_kind="boxplot"))

    def warned(self):
        frame = self.frame.copy()
        frame["pair"] = ["one"] * 3 + ["two"] * (len(frame) - 3)
        frame["two_faculties"] = frame["faculty"].where(frame["faculty"] != "Business")
        frame["constant"], frame["year"] = 5.0, frame["age"] % 4
        frame["big"] = frame["exam_1"] * 100
        frame["few"] = [1.0, 2.0] + [np.nan] * (len(frame) - 2)
        frame["hole"] = frame["exam_1"].where(frame.index % 7 > 0)
        for view in self.WARNING:
            spec = self.cs.ChartSpec(**view)
            yield type(self.states[0])(source=self.cs.snapshot(frame, spec.variables, spec.group),
                                       views=[spec])

    def test_a_chart_in_words_and_its_warnings_are_translated(self):
        """Docs D36: what Chart Studio says of a chart, for screen readers too."""
        own = re.compile(r"\b(?:two_faculties|constant|points|marks|pair|year|hole|few|big|one|two)\b")
        said = 0
        for state in (*self.states, *self.warned()):
            for language in LANGUAGES:
                words = wording(language, NAMES, notation=COMMA)
                for index in (0, None):             # one figure; the PDF with all of them
                    english = [state.describe(index), *state.warnings()]
                    texts = [state.describe(index, words=words), *state.warnings(words=words)]
                    said += len(texts)
                    self.assertEqual(list(words.unknown), [], state.view)
                    self.assertEqual(len(texts), len(english))
                    for old, new in zip(english, texts):
                        self.assertNotEqual(old, new)
                        self.assertIsNone(english_in(own.sub(" ", new)), state.view)
                        if language == "ru":
                            self.assertIsNone(latin_in(own.sub(" ", new)), state.view)
                        self.assertEqual(Counter(read_point(old)), Counter(read_comma(new)))
        self.assertGreater(said, 200)

    def test_an_english_page_draws_and_describes_as_before(self):
        for state in self.states[::5]:
            spec, data = state.view, state.data()
            self.assertEqual(state.describe(0), self.cs.describe(spec, data, 0))
            self.assertEqual(state.warnings(), self.cs.chart_warnings(spec, data))
            for form in ("png", "svg"):
                self.assertEqual(state.render(form), self.cs.render(spec, data, form))
            self.assertEqual(state.render_document(), self.cs.render_pdf_pages(spec, data))

    def test_a_saved_chart_says_what_it_is_in_the_language_of_the_page(self):
        state = self.states[0]
        words = wording("lv", NAMES, notation=COMMA)
        svg = state.render("svg", words=words).decode("utf-8")
        self.assertIn("<title>Sadalījums: exam_1</title>", svg)
        self.assertIn("<desc>Sadalījums: exam_1. Histogramma: exam_1 (N = 160);", svg)
        for form, start in (("png", b"\x89PNG"), ("pdf", b"%PDF")):
            data = state.render(form, words=words)
            self.assertTrue(data.startswith(start))
            self.assertNotEqual(data, state.render(form))
        self.assertNotEqual(state.render_document(words=words), state.render_document())

    def test_the_researchers_own_title_note_and_labels_stay(self):
        state = self.states[0]
        own = dict(title="Frequency of the exam 1.5", note="Note. Mean 2.5 of the group.",
                   x_label="Mean score", y_label="Frequency")
        chart = replace(state, views=[replace(state.views[0], **own)])
        for language in LANGUAGES:
            words = wording(language, NAMES, notation=COMMA)
            _, title, note = chart.report_figure(words)
            self.assertEqual((title, note), (own["title"], own["note"]))
            self.assertTrue(chart.describe(0, words=words).startswith(own["title"] + ". "))
            self.assertEqual(list(words.unknown), [])


class WordingTests(unittest.TestCase):
    def test_what_has_no_translation_is_counted_for_each_report(self):
        page = wording("lv")
        first, second = page.afresh(), page.afresh()
        new = "A new sentence of the engine."
        self.assertEqual((first(new), first(new)), (new, new))
        self.assertEqual((list(first.unknown), list(second.unknown)), ([new], []))
        second("Correlation does not establish causation.")
        self.assertEqual(list(second.unknown), [])
        self.assertEqual(list(page.afresh().unknown), [])
        third = page.afresh()                        # remembered, and counted all the same
        third(new)
        third.table("Item diagnostics", ("Item", "A brand new head"), (("x_1", ".31"),))
        self.assertEqual(list(third.unknown), [new, "A brand new head"])

    def test_the_title_of_a_questionnaire_may_be_any_text(self):
        for title in ("Satisfaction with Life Scale", "The needs of a student 2.5"):
            words = wording("lv", "i4", notation=COMMA).naming([title])
            self.assertEqual(
                words(f"Reverse-keyed items from confirmed reverse scoring of “{title}”: i4."),
                f"Apgrieztie apgalvojumi – apstiprināta “{title}” apgrieztā vērtēšana: i4.")
            self.assertEqual(words.unknown, {})


class PlanTests(unittest.TestCase):
    """The sections of the research report."""

    def plan(self, language, results, **more):
        return rr.plan_report(rr.ReportInputs(language=language, results=results, **more))

    def text(self, plan, key):
        section = plan.section(key)
        return "" if section is None else "\n".join(
            "\n".join([item.title, item.text, *(" | ".join(row) for row in item.rows)])
            for item in section.items)

    def test_a_new_sentence_stays_in_english_and_the_appendix_counts_it(self):
        new = "The new test of 2031 needs a new sentence."
        info = rr.ResultInfo(1, "Independent-group comparison", "groups",
                             f"APA 7-style reporting\n{new}", warnings=(
                                 new, "Correlation does not establish causation."))
        for language in LANGUAGES:
            plan = self.plan(language, [replace(info)])
            self.assertIn(new, self.text(plan, "tests"))
            self.assertIn(rr.text(language, "words_translated"), self.text(plan, "appendix"))
            self.assertIn(rr.text(language, "words_left", count=1), self.text(plan, "appendix"))
        plan = self.plan("en", [replace(info)])
        for key in ("words_translated", "words_left"):
            self.assertNotIn(rr.text("en", key, count=1), self.text(plan, "appendix"))

    def test_the_limits_are_found_in_every_language(self):
        """They are read in the engine's own words, not in the translation."""
        warnings_ = ("Groups with fewer than five values: a (2).",
                     "Very unequal group sizes: the test is dominated by the largest group.")
        info = rr.ResultInfo(1, "ANOVA / Kruskal–Wallis", "omnibus", "p = .013",
                             warnings=warnings_)
        for language in ("en", *LANGUAGES):
            plan = self.plan(language, [replace(info)])
            title = wording(language)("ANOVA / Kruskal–Wallis")
            for key in ("limit.small_groups", "limit.unequal"):
                self.assertIn(rr.text(language, key, titles=title), self.text(plan, "limitations"))

    def test_every_method_has_a_name_in_the_language_of_the_report(self):
        """The hypotheses and the tasks of a report name the method that ran."""
        from research_workflow import method_title, task_title
        from workspace_methods import METHODS

        titles = {(key, value): method_title(key, {"method": value})
                  for key, spec in METHODS.items() for option in spec.options
                  if option.key == "method" for value, _ in option.choices}
        titles |= {(key, None): method_title(key) for key in METHODS}
        self.assertGreater(len(titles), 25)
        for language in LANGUAGES:
            for (key, value), title in titles.items():
                with self.subTest(title, language=language):
                    options = {"method": value} if value else {}
                    written = [rr.calculation(language, key, options),
                               task_title(language, key, {"x": "a", "y": "b"}, options)]
                    self.assertNotIn(title, " ".join(written))
                    self.assertEqual(list(filter(None, map(english_in, written))), [])
        self.assertEqual(rr.calculation("en", "chi", {}), "Chi-square test of independence")

    def test_why_a_result_is_outdated(self):
        """The reasons the project store and the session write, in English."""
        from workspace_text import stale_reason

        reasons = ["dataset removed", "data changed after this result", "removed from the project",
                   "recalculated report differs from the saved one",
                   "measurement level of stress changed (scale → ordinal)",
                   "measurement level of Food and drink changed (nominal → None)"]
        source = "\n".join((ROOT / name).read_text(encoding="utf-8")
                           for name in ("project_store.py", "project_session.py"))
        for reason in reasons[:4]:
            self.assertIn(f'"{reason}"', source)
        for language in LANGUAGES:
            written = [stale_reason(language, reason) for reason in reasons]
            self.assertEqual([r for r in written if r in reasons or english_in(
                r.replace("Food and drink", ""))], [])
            self.assertIn("stress", written[4])
            self.assertIn("Food and drink", written[5])
            info = rr.ResultInfo(1, "Independent-group comparison", "groups", "p = .013",
                                 stale=tuple(reasons))
            text = self.text(self.plan(language, [info]), "tests")
            self.assertIn("; ".join(written), text)
            self.assertNotIn(reasons[0], text)

    def test_the_steps_of_the_data_preparation(self):
        import scale_groups

        kinds = set(re.findall(r'kind == "(\w+)"', (ROOT / "data_export.py").read_text(
            encoding="utf-8"))) & {"mark_missing", "recode_column", "reverse_item", "score_scale",
                                   "scale_groups"}
        self.assertEqual(len(kinds), 5)
        self.assertIn(scale_groups.KIND, kinds)
        steps = [{"dataset": "study.csv", "kind": kind, "outputs": ["stress"]}
                 for kind in (*sorted(kinds), "a_newer_kind")]
        for language in LANGUAGES:
            text = self.text(self.plan(language, [], transformations=steps), "preparation")
            self.assertEqual([kind for kind in kinds if kind in text], [])
            self.assertIn("a_newer_kind", text)


class ReportTests(ReportCase):
    """The report as the researcher gets it."""

    SOFTWARE = re.compile(r"numpy \d")

    def left(self, texts):
        """English left in a document, but for the versions of the software."""
        return [found for text in texts if not self.SOFTWARE.search(text)
                for found in [english_in(text)] if found]

    def test_a_word_report_in_latvian(self):
        ws = self.workspace("lv")
        saved = [(e.run.report, e.run.title, e.run.tables) for e in ws.app.session.report_entries()]
        path = self.word(ws)
        texts = document_texts(path)
        self.assertEqual(self.left(texts), [])
        captions = [text for text in texts if re.fullmatch(r"\d+\. (tabula|attēls)", text)]
        tables = [text for text in captions if text.endswith("tabula")]
        self.assertEqual(tables, [f"{n}. tabula" for n in range(1, len(tables) + 1)])
        figures = [text for text in captions if text.endswith("attēls")]
        self.assertEqual(figures, [f"{n}. attēls" for n in range(1, 6)])
        self.assertIn(rr.text("lv", "words_translated"), texts)
        self.assertFalse([text for text in texts if text.startswith(
            rr.text("lv", "words_left", count=1).split(":")[0])])
        for part in ("Divpusējs Velča t tests neatkarīgām izlasēm, grupas on site un online: "
                     "t(153,72) = 2,50, p = 0,013.", "Rezultāts", "Apgalvojumu diagnostika"):
            self.assertTrue([text for text in texts if part in text], part)
        effects = next(table for table in Document(path).tables
                       if table.rows[0].cells[1].text == "Novērtējums")
        # D41: the results have families too, so each p says whether it is adjusted.
        for column, head, number in ((4, "p (bez korekcijas)", r"0,\d{3}"),
                                     (5, "p (Holma korekcija)", r"0,\d{3}")):
            cells = [cell.text for cell in effects.columns[column].cells if cell.text != "—"]
            self.assertEqual(set(cells) - {head, "< 0,001"},
                             {text for text in cells if re.fullmatch(number, text)})
            self.assertGreater(len(cells), 2)
        footer = "".join(Document(path).sections[0].footer._element.itertext())
        self.assertIn(". lpp.", footer)
        self.assertEqual([(e.run.report, e.run.title, e.run.tables)
                          for e in ws.app.session.report_entries()], saved,
                         "the project keeps the engine's own texts")

    def test_the_text_file_and_the_preview_in_russian(self):
        ws = self.workspace("ru")
        ws.click("reports-export")
        written = ws.saved[-1].read_text(encoding="utf-8")
        self.assertEqual(self.left(written.split("\n")), [])
        self.assertIn("t(153,72) = 2,50, p = 0,013", written)
        self.assertEqual(ws.find("reports-preview-text").value, written)
        page = ws.app.pages["reports"]
        kept = page.wording()
        ws.type("reports-study-title", "Другое название")
        self.assertIs(page.wording(), kept, "the preview translates each text once")
        ws.choose("reports-language", "lv")
        self.assertIsNot(page.wording(), kept)

    def test_the_language_is_the_reports_and_not_the_interfaces(self):
        jobs = [job for job in REPORT_JOBS if job[0] in ("moderation", "groups")]
        english = self.workspace("en", jobs=jobs)
        latvian = self.workspace("lv", jobs=jobs)
        self.assertNotEqual(*(ws.app.session.results[0].run.report for ws in (english, latvian)))
        latvian.choose("reports-language", "en")

        def body(ws):
            ws.click("reports-export")
            text = ws.saved[-1].read_text(encoding="utf-8")
            return re.sub(r"\d{4}-\d\d-\d\d \d\d:\d\d", "", text)
        self.assertEqual(body(english), body(latvian))
        for ws in (english, latvian):
            ws.choose("reports-language", "lv")
            ws.choose("reports-numbers", COMMA)
        self.assertEqual(body(english), body(latvian))

    def test_a_table_of_sixteen_columns_has_a_page_on_its_side(self):
        jobs = [job for job in REPORT_JOBS if job[0] in ("item_diagnostics", "chi")]
        path = self.word(self.workspace("lv", jobs=jobs))
        document = Document(path)
        turned = [section.page_width > section.page_height for section in document.sections]
        self.assertEqual(turned, [False, True, False], "and the page after it stands again")
        for section in document.sections:
            self.assertEqual({round(section.page_width.mm), round(section.page_height.mm)},
                             {210, 297})
        for table in document.tables:
            wide = len(table.columns) == 16
            page = document.sections[1 if wide else 0]
            room = page.page_width - page.left_margin - page.right_margin
            widths = [column.width for column in table.columns]
            self.assertLessEqual(sum(widths), room + 635 * len(widths))      # 1/20 point each
            self.assertGreater(sum(widths), room * 0.98)


class LayoutTests(unittest.TestCase):
    """The widths of the columns (``table_layout``)."""

    PAGE = dict(portrait=6.27, landscape=9.69)

    def test_no_word_of_a_result_is_broken(self):
        """Every table of every method, in every language."""
        from table_layout import layout, measure, needs

        turned = Counter()
        for language in ("en", *LANGUAGES):
            words = wording(language, NAMES, notation=COMMA)
            for name, run in every_run():
                for table in run.tables:
                    _, heads, rows = words.table(table.title, table.columns, table.rows)
                    found = layout(heads, rows, **self.PAGE)
                    room = self.PAGE["landscape" if found.landscape else "portrait"]
                    self.assertAlmostEqual(sum(found.widths), room, places=6)
                    least, _ = needs(measure(heads, rows), found.size)
                    for width, need in zip(found.widths, least):
                        self.assertGreaterEqual(width + 1e-9, need, (name, language, heads))
                    turned[language, found.landscape] += 1
        for language in ("en", *LANGUAGES):
            self.assertLessEqual(turned[language, True], turned[language, False] / 10)

    def test_a_short_table_keeps_the_size_of_the_text(self):
        from table_layout import layout

        found = layout(("Item", "M", "SD"), (("stress_1", "3.03", "1.11"),), **self.PAGE)
        self.assertEqual((found.size, found.landscape), (12, False))
        self.assertGreater(found.widths[0], found.widths[1])

    def test_a_table_that_cannot_fit_still_gets_a_page(self):
        from table_layout import layout

        found = layout(["a_very_long_variable_name"] * 30, [], **self.PAGE)
        self.assertTrue(found.landscape)
        self.assertAlmostEqual(sum(found.widths), self.PAGE["landscape"], places=6)

    def test_the_letters_are_as_wide_as_in_times(self):
        from table_layout import text_width

        # The advance widths of Times New Roman, 12 pt, in inches.
        for text, width in (("0,013", 0.375), ("Mainīgais", 0.63), ("Vērtība", 0.52),
                            ("[−0,31; −0,01]", 0.94)):
            self.assertAlmostEqual(text_width(text, 12), width, delta=0.06, msg=text)


if __name__ == "__main__":
    unittest.main()
