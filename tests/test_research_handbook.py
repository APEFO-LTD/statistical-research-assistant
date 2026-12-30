"""The Research Handbook's source and its PDF manuals (SAI, D29).

One versioned source (``handbook/``) in three languages feeds the program and
the manuals. These tests keep the parts of it from drifting: the languages
from each other, the numbers in the text from the engine that computed them,
the article a method opens from the methods the program has, and the PDF
manuals from the source they were printed from.
"""

from __future__ import annotations

import csv
import datetime
from itertools import groupby
import json
from pathlib import Path
import re
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT, ROOT / "tools"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import research_handbook as rh  # noqa: E402

TOKEN = re.compile(r"\{\{[^}]+\}\}")


def raw(language: str, article: str) -> str:
    return (rh.FOLDER / language / f"{article}.md").read_text(encoding="utf-8")


def shape(article: rh.Article) -> list[tuple]:
    """What a translation must keep: the pieces in order, the links (one that
    holds italics is several runs), the sources, the names in code (variables,
    files) and the size of every list and table."""
    return [(b.kind, b.level, b.tone, len(b.items), len(b.rows), len(b.rows[0]) if b.rows else 0,
             [link for link, _ in groupby(s.link for s in b.every_span()) if link],
             sorted(s.cite for s in b.every_span() if s.cite),
             sorted(s.text for s in b.every_span() if s.code)) for b in article.blocks]


class LanguageTests(unittest.TestCase):
    def test_every_article_exists_in_every_language_and_nothing_else_does(self):
        wanted = set(rh.article_ids())
        self.assertGreaterEqual(len(wanted), 50)
        for language in rh.LANGS:
            found = {p.stem for p in (rh.FOLDER / language).glob("*")}
            self.assertEqual(found, wanted, language)

    def test_the_translations_keep_the_structure_links_and_numbers_of_the_english_text(self):
        for article in rh.article_ids():
            english = rh.read_article(article, "en")
            tokens = sorted(TOKEN.findall(raw("en", article)))
            for language in ("lv", "ru"):
                with self.subTest(article=article, language=language):
                    self.assertEqual(shape(rh.read_article(article, language)), shape(english))
                    self.assertEqual(sorted(TOKEN.findall(raw(language, article))), tokens)

    def test_titles_and_summaries_are_short_and_unlike_in_each_language(self):
        for language in rh.LANGS:
            book = rh.load(language)
            titles = [a.title for a in book.articles.values()]
            self.assertEqual(len(set(titles)), len(titles), language)
            for article in book.articles.values():
                with self.subTest(language=language, article=article.id):
                    self.assertLessEqual(len(article.title), 80)
                    self.assertLessEqual(len(article.summary), 190)
                    self.assertGreaterEqual(len(article.keywords), 3)

    def test_the_text_never_names_the_product(self):
        """D25: the name is a temporary codename kept in app_identity."""
        for language in rh.LANGS:
            for article in rh.article_ids():
                self.assertNotRegex(raw(language, article), r"\bSAI\b", f"{language}/{article}")


class BookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.books = {language: rh.load(language) for language in rh.LANGS}

    def test_every_column_of_a_table_has_a_name(self):
        """A screen reader says it before the value of a cell."""
        for path in sorted((ROOT / "handbook").glob("??/*.md")):
            lines = path.read_text(encoding="utf-8").splitlines()
            for head, rule in zip(lines, lines[1:]):
                if re.fullmatch(r"\|(?:\s*:?-+:?\s*\|)+", rule):
                    self.assertNotIn("", [cell.strip() for cell in head.strip("|").split("|")],
                                     f"{path.parent.name}/{path.name}")

    def test_every_link_leads_to_an_article(self):
        for language, book in self.books.items():
            for article in book.articles.values():
                for target in article.links():
                    self.assertIn(target, book.articles, f"{language}/{article.id}")

    def test_every_source_is_known_used_and_linked(self):
        book = self.books["en"]
        used = {key for article in book.articles.values() for key in article.sources}
        self.assertEqual(used - set(book.sources), set())
        own = json.loads((rh.FOLDER / "references.json").read_text(encoding="utf-8"))["sources"]
        self.assertEqual(set(own) - used, set(), "a reference no article uses")
        for key in used:
            self.assertRegex(book.sources[key].url, r"^https://")
        listed = book.article(rh.REFERENCES).blocks[0].text
        for key in used:
            self.assertIn(book.sources[key].label, listed)
        self.assertEqual(set(book.cited_works()), used)

    def test_the_glossary_is_the_programs_own_list_of_terms(self):
        from statistical_guide import TERMS

        for language, book in self.books.items():
            text = "\n".join(b.text for b in book.article(rh.GLOSSARY).blocks)
            for term in TERMS.values():
                self.assertIn(f"{term.symbol} — {term.explanation(language).removesuffix('.')} "
                              f"({book.sources[term.source].cited}).", text)
            # The words the articles use although no result shows them as a symbol,
            # and the table of names under its heading and a sentence.
            words = rh.manifest()["generated"][rh.GLOSSARY]["words"]
            self.assertEqual(len(book.article(rh.GLOSSARY).blocks), len(TERMS) + len(words) + 3)
            for row in words:
                self.assertIn(f"{row['word'][language]} — {row['text'][language]}", text)

    def test_the_sample_sizes_in_the_text_are_calculated(self):
        """Power .80 at a two-sided α of .05: two groups by the noncentral t
        distribution, a correlation by Fisher's z."""
        import math

        from scipy import stats

        def per_group(d: float) -> int:
            n = 2
            while True:
                df, shift = 2 * n - 2, d * math.sqrt(n / 2)
                limit = stats.t.ppf(0.975, df)
                if stats.nct.sf(limit, df, shift) + stats.nct.cdf(-limit, df, shift) >= 0.80:
                    return n
                n += 1

        z = stats.norm.ppf(0.975) + stats.norm.ppf(0.80)
        people = {r: math.ceil((z / math.atanh(r)) ** 2 + 3) for r in (0.50, 0.30, 0.10)}
        self.assertEqual(people, {0.50: 30, 0.30: 85, 0.10: 783})
        self.assertAlmostEqual(math.tanh(z / math.sqrt(50 - 3)), 0.39, delta=0.005)
        for language, book in self.books.items():
            blocks = book.article("sample-size").blocks
            table = next(b for b in blocks if b.kind == "table").text
            for d in ("0.80", "0.50", "0.20"):
                self.assertRegex(table, rf"{re.escape(d)}\D+{per_group(float(d))}\b")
            text = next(b.text for b in blocks if ".39" in b.text)
            for number in ("30", ".50", "85", ".30", "780", ".10", "50"):
                self.assertIn(number, text, language)
        # The example of the planner (docs D55B), as the planner calculates it.
        import sample_planning as sp

        marks = sp.plan(sp.Assumptions("two_means", values={"difference": 5, "sd": 10}, dropout=15))
        smaller = {round(effect.size * 10, 1): (power, needed)
                   for effect, power, needed in sp.what_if(marks)}[4.0]
        found = sp.plan(sp.Assumptions("two_means", "detect", way="d", n=50)).detect["d"]
        width = [sp.plan(sp.Assumptions("one_proportion", "width", values={"share": 50}, width=w)).total
                 for w in (5, 10)]
        for language, book in self.books.items():
            text = " ".join(b.text for b in book.article("sample-size").blocks)
            for number in (marks.groups[0], marks.total, marks.recruit_total,
                           f"{100 * smaller[0]:.0f}%", 2 * smaller[1], f"{found:.2f}", *width):
                self.assertRegex(text, rf"(?<!\d){re.escape(str(number))}(?!\d)", (language, number))

    def test_every_method_of_the_program_has_an_article(self):
        from workspace_methods import METHODS

        book = self.books["en"]
        self.assertEqual(set(METHODS) - set(book.methods), set())
        self.assertEqual(set(book.methods) - set(METHODS), {"posthoc"},
                         "an article for a method the program does not have")
        for target in (*book.methods.values(), *book.places.values()):
            self.assertIn(target, book.articles)
            self.assertNotIn(target, (rh.GLOSSARY, rh.REFERENCES))

    def test_an_unknown_language_is_read_in_english(self):
        self.assertEqual(rh.load("de").language, "en")
        self.assertEqual(rh.article_title("two-groups", "de"),
                         self.books["en"].article("two-groups").title)

    def test_the_version_and_the_date_are_real(self):
        data = rh.manifest()
        self.assertRegex(data["version"], r"^\d+\.\d+$")
        datetime.date.fromisoformat(data["date"])

    def test_the_program_ships_the_handbook(self):
        """flet build leaves out the folders listed in pyproject.toml."""
        excluded = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
            "tool"]["flet"]["app"]["exclude"]
        self.assertFalse([name for name in excluded if name.startswith(("handbook", "examples"))])


class NumberTests(unittest.TestCase):
    def test_every_statistic_comes_from_the_engine(self):
        """The stored values are computed again from the two example files.
        Tolerance: other builds of the numerical libraries differ in the last
        digits, far below the two or three decimals the text shows."""
        import handbook_values

        stored = json.loads((rh.FOLDER / "values.json").read_text(encoding="utf-8"))["values"]
        now = handbook_values.compute()
        self.assertEqual(set(now), set(stored))
        for key, (value, kind) in stored.items():
            with self.subTest(key=key):
                self.assertEqual(now[key][1], kind)
                self.assertAlmostEqual(now[key][0], value, delta=2e-4 * max(1.0, abs(value)))

    def test_the_study_is_the_one_the_generator_writes(self):
        import make_handbook_sample

        self.assertEqual(make_handbook_sample.main(["--check"]), 0)

    def test_no_statistic_is_typed_into_the_text(self):
        """r, t, F, p, g… with a number after "=" in an example must be a
        value of the engine; teaching examples with round numbers are listed."""
        typed = re.compile(r"\*(?:t|F|r|U|W|g|d|M|SD|Mdn|H|B)\*(?:\([^)]*\))? = [−-]?\d*[.,]\d+")
        allowed = {"numbers-apa": 2}          # *r* = −.60 beside *r* = −0,60: how to write it
        for language in rh.LANGS:
            for article in rh.article_ids():
                found = typed.findall(raw(language, article))
                self.assertLessEqual(len(found), allowed.get(article, 0),
                                     f"{language}/{article}: {found}")

    def test_how_a_value_is_written(self):
        cases = ((0.0134, "p", "= .013", "= 0,013"), (0.00004, "p", "< .001", "< 0,001"),
                 (-0.6, "r2", "−.60", "−0,60"), (1.0, "r2", "1.00", "1,00"),
                 (2.5, "f2", "2.50", "2,50"), (-0.001, "f2", "0.00", "0,00"),
                 (32.3, "f1", "32.3", "32,3"), (160.0, "n", "160", "160"))
        for value, kind, screen, local in cases:
            with self.subTest(value=value, kind=kind):
                self.assertEqual(rh.format_value(value, kind), screen)
                self.assertEqual(rh.format_value(value, kind, "local", "lv"), local)
                self.assertEqual(rh.format_value(value, kind, "local", "ru"), local)
                self.assertEqual(rh.format_value(value, kind, "local", "en"), screen,
                                 "English keeps the point")


class SourceFormatTests(unittest.TestCase):
    """A mistake in a file is an error here, never something a reader sees."""

    def test_the_marks(self):
        spans = rh.parse_inline(r"**Welch’s *t* test** in `exam_2`, G\*Power, [read](two-groups.md)")
        self.assertEqual([(s.text, s.bold, s.italic, s.code, s.link) for s in spans], [
            ("Welch’s ", True, False, False, ""), ("t", True, True, False, ""),
            (" test", True, False, False, ""), (" in ", False, False, False, ""),
            ("exam_2", False, False, True, ""), (", G", False, False, False, ""),
            ("*", False, False, False, ""), ("Power, ", False, False, False, ""),
            ("read", False, False, False, "two-groups")])

    def test_the_blocks(self):
        blocks = rh.parse_blocks("Text\nin two lines.\n\n## A\n\n- one\n- two\n\n1. first\n2. second\n\n"
                                 "| X | Y |\n|---|---|\n| 1 | 2 |\n\n> [!TIP]\n> Do it.\n\n> Said.\n\n### A")
        self.assertEqual([b.kind for b in blocks], ["paragraph", "heading", "bullets", "steps",
                                                    "table", "note", "quote", "heading"])
        self.assertEqual(blocks[0].text, "Text in two lines.")
        self.assertEqual((blocks[1].anchor, blocks[-1].anchor), ("a", "a-2"), "no anchor twice")
        self.assertEqual(blocks[5].tone, "success")

    def test_mistakes_are_errors(self):
        for text in ("**open", "a `b", "# Title", "#### Four", "[x](http://plain.example)",
                     "[x](../else.md)", "1. one\n3. three", "- one\n  more", "| A |\n| 1 |",
                     "| A | B |\n|---|---|\n| 1 |", "> [!HINT]\n> text", "text\n- item", " indented"):
            with self.subTest(text=text), self.assertRaises(rh.HandbookError):
                rh.parse_blocks(text, "a test")
        for text in ("{{no.such.value}}", "{{Welch.t}}"):
            with self.subTest(text=text), self.assertRaises(rh.HandbookError):
                rh.fill_values(text, {"welch.t": [2.5, "f2"]}, "en")
        for text in ("title: no dashes", "---\ntitle: only\n---\nx", "---\ntitle: a\nauthor: b\n---\nx"):
            with self.subTest(text=text), self.assertRaises(rh.HandbookError):
                rh.parse_front_matter(text, "a test")


class CitationTests(unittest.TestCase):
    """APA 7 (D41): the text cites by author and year, the list has the entries,
    and neither is typed twice."""

    @classmethod
    def setUpClass(cls):
        cls.sources = rh.all_sources()

    def cite(self, text: str) -> str:
        return rh.plain(rh.parse_inline(rh.fill_citations(text, self.sources, "a test")))

    def test_whom_and_when_an_entry_names(self):
        for label, wanted in (
                ("Spearman, C. (1904). The proof.", ("Spearman", "1904")),
                ("Shapiro, S. S., & Wilk, M. B. (1965). An analysis.", ("Shapiro & Wilk", "1965")),
                ("Delacre, M., Lakens, D., & Leys, C. (2017). Why.", ("Delacre et al.", "2017")),
                ("American Psychological Association. (2020). Manual.",
                 ("American Psychological Association", "2020")),
                ("Hodges, J. L., Jr., & Lehmann, E. L. (1963). Estimates.",
                 ("Hodges & Lehmann", "1963")),
                ("IBM. (n.d.). Documentation.", ("IBM", "n.d."))):
            with self.subTest(label=label):
                self.assertEqual(rh.author_year(label), wanted)

    def test_how_the_text_cites(self):
        for written, shown in (
                ("so [@holm].", "so (Holm, 1979)."),
                ("so [@nosek2018].", "so (Nosek et al., 2018)."),
                ("so [@pvalue].", "so (Wasserstein & Lazar, 2016)."),
                ("two [@shaffer1995; @holm].", "two (Holm, 1979; Shaffer, 1995)."),
                ("a law [@gdpr, Art. 6].", "a law (GDPR, 2016, Art. 6)."),
                ("shares [@newcombe1998b].", "shares (Newcombe, 1998a)."),
                ("Newcombe [-@newcombe1998]", "Newcombe (1998b)"),
                ("Stevens [-@stevens1946] kept", "Stevens (1946) kept")):
            with self.subTest(written=written):
                self.assertEqual(self.cite(written), shown)
        for wrong in ("[@nobody2020]", "[@holm; shaffer1995]", "[@]", "[-@nobody]"):
            with self.subTest(wrong=wrong), self.assertRaises(rh.HandbookError):
                rh.fill_citations(wrong, self.sources, "a test")

    def test_every_entry_is_written_as_apa_7_asks(self):
        for key, source in self.sources.items():
            with self.subTest(source=key):
                self.assertTrue(any(s.italic for s in source.spans) or key == "gdpr",
                                "the journal and its volume, or the book, in italics")
                self.assertRegex(source.label, r"(?:[.?!…]| from)$")
                self.assertNotIn("*", source.label.replace("G*Power", ""))
                self.assertNotRegex(source.label, r"\d-\d+\.$|doi:|Retrieved from",
                                    "an en dash in a range, no old forms")
                if "doi.org" in source.url:
                    self.assertRegex(source.url, r"^https://doi\.org/10\.\d{4,}/\S+$")
                if "(n.d.)" in source.label and "[Computer software]" not in source.label:
                    self.assertRegex(source.label, r"Retrieved \w+ \d{1,2}, \d{4}, from$")

    def test_the_list_is_in_order_and_undated_works_come_first(self):
        listed = rh.load("en").cited_works()
        labels = [self.sources[key].label for key in listed]
        self.assertEqual(listed, rh.in_order(listed, self.sources))
        self.assertLess(labels.index(self.sources["jars"].label), labels.index(self.sources["apa"].label))
        self.assertLess(listed.index("benjamini1995"), listed.index("benjamini2001"))
        self.assertLess(listed.index("cohen1988"), listed.index("cohen2003"),
                        "one author before the same author with others")
        # Two works of one person in one year: a and b, in the order of the titles.
        self.assertIn("(1998a). Improved", self.sources["newcombe1998b"].label)
        self.assertIn("(1998b). Interval", self.sources["newcombe1998"].label)
        self.assertEqual([k for k in listed if k.startswith("newcombe")],
                         ["newcombe1998b", "newcombe1998"])

    def test_the_articles_that_claim_something_say_where_it_comes_from(self):
        book = rh.load("en")
        silent = {a for part in book.parts for a in part.articles
                  if part.id not in (rh.TUTORIALS, "reference") and not book.article(a).sources}
        self.assertEqual(silent, {"prepare-file", "university-requirements", "own-requirements", "spss-checklist"})

    def test_every_term_of_the_program_names_a_source_about_it(self):
        """D41: χ², V, VIF, the odds ratio and others used to cite works on
        other subjects."""
        from statistical_guide import SOURCES, TERMS

        about = {"chi": "χ² tests", "cramer": "Statistical power analysis", "vif": "variance inflation",
                 "or": "odds ratios", "roc": "receiver operating", "levene": "equality of variances",
                 "alphadelete": "eliminating scale items", "itemrest": "item-total correlations",
                 "adjusted": "marginal means", "w": "rankings", "r": "correlation coefficient",
                 "parallel": "number of factors", "u": "fails as a test of medians"}
        for key, words in about.items():
            with self.subTest(term=key):
                self.assertIn(words, SOURCES[TERMS[key].source].label)
        self.assertEqual({t.source for t in TERMS.values()} - set(SOURCES), set())


class ExampleTests(unittest.TestCase):
    """Every worked example names its synthetic dataset and can be repeated."""

    NAMES = {"handbook_study.csv": "sample.handbook", "sample_repeated.csv": "sample.repeated",
             "sample_students.csv": "sample.students", "sample_workshop.csv": "sample.workshop"}
    MADE = {"stress", "engagement", "stress_4_reverse"}         # Tutorial 2 makes them

    def test_an_article_with_computed_values_names_the_data(self):
        from workspace_text import t

        # "Rokasgrāmatas pētījums" and its cases: the stem is enough.
        # What the students' list of samples says after the dot is about the file.
        stems = {language: [t(language, key).split(" · ")[0].rsplit(" ", 1)[0]
                            for key in self.NAMES.values()] for language in rh.LANGS}
        stems["ru"] = ["сследовани", t("ru", "sample.repeated"), "Студенты",
                       t("ru", "sample.workshop")]
        for article in rh.article_ids():
            for language in rh.LANGS:
                text = raw(language, article).split("---", 2)[2]
                if TOKEN.search(text.replace("{{requirements}}", "")):
                    with self.subTest(article=article, language=language):
                        self.assertTrue([s for s in stems[language] if s in text], stems[language])

    def test_the_data_open_beside_the_example_and_have_its_variables(self):
        for article in rh.article_ids():
            made = rh.read_article(article, "en")
            has_values = bool(TOKEN.search(raw("en", article).replace("{{requirements}}", "")))
            if not made.sample:
                self.assertFalse(has_values and article not in (
                    "variances", "p-values", "regression-diagnostics", "numbers-apa",
                    "spss-checklist"), article)
                continue
            with open(ROOT / "examples" / made.sample, encoding="utf-8") as file:
                columns = set(next(csv.reader(file))) | self.MADE
            named = {s.text for b in made.blocks for s in b.every_span() if s.code}
            with self.subTest(article=article):
                self.assertTrue(named & columns, "no variable of the dataset is named")
                self.assertEqual({n for n in named if n.startswith(("exam_", "stress_", "engagement_"))}
                                 - columns, set())

    def test_the_numbers_typed_as_explanations_are_right(self):
        """Not from data: the chance of a false alarm in 10 and 20 tests, and
        Feldt's interval for α = .72 with 6 items and 40 people."""
        from scipy import stats

        self.assertEqual(round(100 * (1 - 0.95 ** 10)), 40)
        self.assertEqual(round(100 * (1 - 0.95 ** 20)), 64)
        df1, df2 = 39, 39 * 5
        low, high = (1 - 0.28 * stats.f.ppf(q, df1, df2) for q in (0.975, 0.025))
        self.assertEqual((f"{low:.2f}"[1:], f"{high:.2f}"[1:]), (".56", ".84"))
        for language in rh.LANGS:
            self.assertRegex(raw(language, "multiple-tests"), r"40%")
            self.assertRegex(raw(language, "confirmatory-exploratory"), r"64%")
            self.assertRegex(raw(language, "reliability"), r"\.56\D+\.84")


class ScientificWordingTests(unittest.TestCase):
    """The corrections of D41 (docs/HANDBOOK_CORRECTIONS.md): what each article
    must say, and what must not come back. The other languages follow by the
    test of structure, links, sources and numbers."""

    SAYS = (
        ("confirmatory-exploratory", "can contain tests, intervals and models", "Exploratory* work looks for"),
        ("hypotheses", "You may test it", "not a test"),
        ("confirmatory-exploratory", "A saved plan is not a preregistration", "serves the same purpose"),
        ("tutorial-report", "not a preregistration", ""),
        ("missing-data", "The percentage alone does not answer this", "A few per cent without a pattern"),
        ("choose-method", "The number of people is not in this table", "fewer than five values |"),
        ("assumptions", "A small sample is no reason to change the method", "Strong skew in a small sample"),
        ("several-groups", "a limit of the program, not advice", "the risks add up"),
        ("paired-measurements", "*symmetrically around zero*", "the differences contain extreme values"),
        ("ancova", "this does not prove that the slopes are equal", "**Fairness.**"),
        ("ancova", "It is not the effect of the group", ""),
        ("mediation", "The same structure is not the same program", "computes the same model as PROCESS"),
        ("confidence-intervals", "not the middle of the interval", "**The middle** is the best"),
        ("confidence-intervals", "almost every interval is *individual*", "means *p* < .05 for the same test"),
        ("multiple-tests", "*global null hypothesis*", "Ten such tests together have a risk"),
        ("multiple-tests", "Tests that are independent, or related in a positive way", ""),
        ("reliability", "No number holds for every scale and every use", "consistency of the six-item stress scale was good"),
        ("reliability", "Test–retest reliability", "Decisions about single people need more, .90"),
        ("scale-scoring", "the rule belongs to the instrument", "for example 5 of 6"),
        ("factor-analysis", "also when you chose EFA", "it is not a factor analysis"),
        ("ethics-data", "No program makes a study comply with the GDPR", "Nothing is uploaded"),
        ("ethics-data", "one of several; a university may rely on", ""),
        ("reporting-checklist", "None of the first three makes a study valid", ""),
        ("several-answers", "The table cannot tell you which", "a 0 is a missing answer"),
        ("several-answers", "Say in words who is in the base", ""),
        ("several-answers", "An ordinary chi-square test on the counts of the answers is not valid", ""),
        ("several-answers", "The table describes the groups; it does not compare them", ""),
        # D55: what the program calculates now, and what it still does not.
        ("several-answers", "counts people, not answers", "which the program does not have"),
        ("one-sample", "They are not three grades of one test", ""),
        ("one-sample", "It never changes one into another because of the data", ""),
        ("goodness-of-fit", "The program does not guess the expected distribution", ""),
        ("change-of-share", "The program does not split them for you", ""),
        ("partial-correlation", "the partial correlation shows no cause", ""),
        ("confidence-intervals", "No interval stands beside η² of Welch’s ANOVA",
         "are shown without an interval in this version"),
        ("paired-measurements", "the right tool is the sign test", "which this program does not have"),
        ("build-questionnaire", "They were *not asked*, and that is not a missing answer", ""),
        ("build-questionnaire", "Permission to use an instrument is not permission to pass it on", ""),
        ("about-handbook", "No independent methodologist has reviewed the text yet", "Every worked example uses one"),
    )

    def test_the_corrected_statements_stand(self):
        for article, says, gone in self.SAYS:
            text = raw("en", article)
            with self.subTest(article=article, says=says):
                self.assertIn(says, text)
                if gone:
                    self.assertNotIn(gone, text)

    def test_a_review_that_has_not_happened_is_not_claimed(self):
        from workspace_text import t

        for language in rh.LANGS:
            text = " ".join(b.text for a in rh.load(language).articles.values() for b in a.blocks)
            for claim in ("reviewed by a statistician", "peer-reviewed by", "clinically validated"):
                self.assertNotIn(claim, text)
        self.assertIn("No independent methodologist has reviewed", t("en", "handbook.review"))


class SearchTests(unittest.TestCase):
    CASES = {
        "en": (("correlation", "correlation"), ("which test for two groups", "two-groups"),
               ("cronbach", "reliability"), ("p value", "p-values"), ("spss por", "spss-files"),
               ("reverse items", "scale-scoring"), ("missing answers", "missing-data"),
               ("effect size", "effect-sizes"), ("decimal comma", "numbers-apa"),
               ("gdpr", "ethics-data"), ("RSU", "university-requirements"),
               ("games-howell", "several-groups"), ("mcnemar", "change-of-share"),
               ("one sample t test", "one-sample"), ("sign test", "one-sample"),
               ("goodness of fit", "goodness-of-fit"), ("partial correlation", "partial-correlation"),
               ("percentage points", "proportions")),
        "lv": (("korelācija", "correlation"), ("divas grupas", "two-groups"),
               ("kronbaha alfa", "reliability"), ("p vērtība", "p-values"),
               ("izlases lielums", "sample-size"), ("datu aizsardzība", "ethics-data"),
               ("normalitate", "normality"), ("trūkstošās atbildes", "missing-data"),
               ("maknemara", "change-of-share"), ("atsauces vērtība", "one-sample"),
               ("atbilstības tests", "goodness-of-fit"), ("parciālā korelācija", "partial-correlation")),
        "ru": (("корреляция", "correlation"), ("две группы", "two-groups"),
               ("альфа кронбаха", "reliability"), ("p-значение", "p-values"),
               ("объем выборки", "sample-size"), ("защита данных", "ethics-data"),
               ("обратные пункты", "scale-scoring"), ("выбросы", "outliers"),
               ("мак-немар", "change-of-share"), ("опорное значение", "one-sample"),
               ("критерий согласия", "goodness-of-fit"), ("частная корреляция", "partial-correlation")),
    }

    def test_the_article_a_reader_means_comes_first(self):
        for language, cases in self.CASES.items():
            book = rh.load(language)
            for query, wanted in cases:
                with self.subTest(language=language, query=query):
                    hits = book.search(query)
                    self.assertTrue(hits)
                    self.assertEqual(hits[0].article.id, wanted, [h.article.id for h in hits[:4]])

    def test_a_result_shows_where_the_words_are(self):
        from research_library import snippet_parts

        hits = rh.load("en").search("Holm correction")
        marked = [text for text, found in snippet_parts(hits[0].snippet) if found]
        self.assertTrue(any("Holm" in text for text in marked))
        shown = [h.article.id for h in hits]
        self.assertTrue(all(shown.count(a) <= 2 for a in shown), "one article never fills the list")

    def test_nothing_is_found_for_words_that_are_not_there(self):
        book = rh.load("en")
        for query in ("", "   ", "the of and", "xylophone", "🙂", '"' * 40):
            with self.subTest(query=query):
                self.assertEqual(book.search(query), ())


class RequirementTests(unittest.TestCase):
    """The inventory of university documents: evidence, never advice in the
    universities' name (docs/ACADEMIC_REQUIREMENTS.md)."""

    @classmethod
    def setUpClass(cls):
        cls.data = rh.requirements()

    def test_every_profile_says_whose_document_it_is_and_when_it_was_read(self):
        ids = [p["id"] for p in self.data["profiles"]]
        self.assertEqual(len(set(ids)), len(ids))
        universities = {u["id"] for u in self.data["universities"]}
        self.assertEqual({p["university"] for p in self.data["profiles"]}, universities)
        self.assertEqual(universities, {"lu", "rsu", "rtu", "du"})
        read = datetime.date.fromisoformat(self.data["read_on"])
        for profile in self.data["profiles"]:
            with self.subTest(profile=profile["id"]):
                document = profile["document"]
                self.assertIn(profile["scope"], ("institution", "faculty", "programme"))
                self.assertRegex(document["url"], r"^https://")
                self.assertTrue(document["title"])
                for value in (document["approved_on"], document["amended_on"]):
                    if value and len(value) == 10:
                        self.assertLessEqual(datetime.date.fromisoformat(value), read)
                for texts in (profile["title"], profile["applies"], document["approved"]):
                    self.assertEqual(set(texts), set(rh.LANGS))
                for rule in profile["rules"]:
                    self.assertTrue(all(rule["text"][lang] and rule["where"][lang]
                                        for lang in rh.LANGS))

    def test_a_value_says_how_strictly_its_document_asks_for_it(self):
        """``terms``: a value the document only recommends, softens by an
        exception or shows in an example is never kept as a plain rule."""
        for profile in self.data["profiles"]:
            for key, term in profile.get("terms", {}).items():
                with self.subTest(profile=profile["id"], setting=key):
                    self.assertIn(key, profile["settings"])
                    self.assertIn(term["strength"], ("required", "usual", "recommended"))
                    self.assertIn(term.get("basis", "rule"), ("rule", "example"))
                    self.assertLessEqual(set(term), {"strength", "basis", "note"})
                    if "note" in term:
                        self.assertTrue(all(term["note"][lang] for lang in rh.LANGS))
        qualified = {(p["id"], key) for p in self.data["profiles"] for key in p.get("terms", {})}
        for profile in self.data["profiles"]:
            for key in ("minimum_sample", "minimum_statistics"):
                if key in profile["settings"]:
                    self.assertIn((profile["id"], key), qualified, "the guides soften these")

    def test_the_inventory_document_shows_this_data(self):
        import requirements_table

        self.assertEqual(requirements_table.main(["--check"]), 0,
                         "run python tools/requirements_table.py")
        document = requirements_table.DOCUMENT.read_text(encoding="utf-8")
        self.assertIn(f"{len(self.data['profiles'])} documents of 4 universities, "
                      f"{sum(len(p['rules']) for p in self.data['profiles'])} rules", document)
        for key in {key for profile in self.data["profiles"] for key in profile["settings"]}:
            self.assertIn(f"`{key}`", document, "a setting the design does not name")

    def test_the_article_says_what_it_is_not(self):
        text = "\n".join(b.text for b in rh.load("en").article("university-requirements").blocks)
        self.assertIn("not an official source", text)
        self.assertRegex(text, r"universities have not reviewed or approved")
        for claim in ("endorsed by", "accredited", "guarantee"):
            self.assertNotIn(claim, text.lower())
        for profile in self.data["profiles"]:
            self.assertIn(profile["document"]["title"], text)


class ManualTests(unittest.TestCase):
    """handbook/pdf/: printed by tools/build_handbook_pdf.py."""

    def test_the_manuals_were_printed_from_this_source(self):
        import build_handbook_pdf as builder

        digest = rh.source_digest()[:builder.DIGEST_SHOWN]
        for language in rh.LANGS:
            with self.subTest(language=language):
                self.assertEqual(builder.printed_digest(rh.pdf_path(language)), digest,
                                 "run python tools/build_handbook_pdf.py")

    def test_a_manual_is_a_whole_book_with_an_outline_tags_and_its_language(self):
        import pypdfium2 as pdfium

        import app_identity
        import build_handbook_pdf as builder
        from workspace_text import t

        for language in rh.LANGS:
            with self.subTest(language=language):
                data = rh.pdf_path(language).read_bytes()
                book = rh.load(language)
                titles = [title for level, title, _ in builder.headings(data) if level == 1]
                self.assertEqual(titles, [book.article(a).title for a in book.order()])
                self.assertIn(b"/StructTreeRoot", data)
                self.assertIn(f"/Lang ({language})".encode("ascii"), data)
                builder.check_fonts(data)
                document = pdfium.PdfDocument(data)
                try:
                    self.assertGreater(len(document), 50)
                    cover = document[0].get_textpage().get_text_bounded()
                finally:
                    document.close()
                self.assertIn(" ".join(t(language, "nav.handbook").split()),
                              " ".join(cover.split()))
                self.assertIn(" ".join(app_identity.display_name(language).split()),
                              " ".join(cover.split()))
                self.assertIn(book.version, cover)

    def test_the_digest_follows_the_text_and_the_product_name(self):
        from unittest import mock

        import app_identity

        before = rh.source_digest()
        with mock.patch.object(app_identity, "PRODUCT", "Another name"):
            self.assertNotEqual(rh.source_digest(), before)
        self.assertEqual(rh.source_digest(), before)

    def test_every_link_in_a_manual_leads_somewhere(self):
        """Links from the contents, between articles and from a citation to
        its entry: each names a place that the file has on some page."""
        for language in rh.LANGS:
            data = rh.pdf_path(language).read_bytes()
            number = re.search(rb"/Dests (\d+) 0 R", data).group(1)
            start = data.index(b"\n" + number + b" 0 obj")
            places = set(re.findall(rb"/([\w-]+) \[\d+ 0 R /XYZ", data[start:data.index(b"endobj", start)]))
            wanted = set(re.findall(rb"/Dest /([\w-]+)", data))
            book = rh.load(language)
            with self.subTest(language=language):
                self.assertEqual(wanted - places, set())
                self.assertLessEqual({a.encode("ascii") for a in book.order()}, wanted)
                self.assertLessEqual({b"source-" + k.encode("ascii") for k in book.cited_works()},
                                     wanted)


if __name__ == "__main__":
    unittest.main()
