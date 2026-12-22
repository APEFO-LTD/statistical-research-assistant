"""The Research Handbook's source and its PDF manuals (SAI, D29).

One versioned source (``handbook/``) in three languages feeds the program and
the manuals. These tests keep the parts of it from drifting: the languages
from each other, the numbers in the text from the engine that computed them,
the article a method opens from the methods the program has, and the PDF
manuals from the source they were printed from.
"""

from __future__ import annotations

import datetime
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
    """What a translation must keep: the pieces in order, the links, the names
    in code (variables, files) and the size of every list and table."""
    return [(b.kind, b.level, b.tone, len(b.items), len(b.rows), len(b.rows[0]) if b.rows else 0,
             [s.link for s in b.every_span() if s.link],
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

    def test_the_glossary_is_the_programs_own_list_of_terms(self):
        from statistical_guide import TERMS

        for language, book in self.books.items():
            text = "\n".join(b.text for b in book.article(rh.GLOSSARY).blocks)
            for term in TERMS.values():
                self.assertIn(f"{term.symbol} — {term.explanation(language)}", text)
            # The words the articles use although no result shows them as a symbol.
            words = rh.manifest()["generated"][rh.GLOSSARY]["words"]
            self.assertEqual(len(book.article(rh.GLOSSARY).blocks), len(TERMS) + len(words))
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


class SearchTests(unittest.TestCase):
    CASES = {
        "en": (("correlation", "correlation"), ("which test for two groups", "two-groups"),
               ("cronbach", "reliability"), ("p value", "p-values"), ("spss por", "spss-files"),
               ("reverse items", "scale-scoring"), ("missing answers", "missing-data"),
               ("effect size", "effect-sizes"), ("decimal comma", "numbers-apa"),
               ("gdpr", "ethics-data"), ("RSU", "university-requirements"),
               ("games-howell", "several-groups"), ("mcnemar", "spss-menus")),
        "lv": (("korelācija", "correlation"), ("divas grupas", "two-groups"),
               ("kronbaha alfa", "reliability"), ("p vērtība", "p-values"),
               ("izlases lielums", "sample-size"), ("datu aizsardzība", "ethics-data"),
               ("normalitate", "normality"), ("trūkstošās atbildes", "missing-data")),
        "ru": (("корреляция", "correlation"), ("две группы", "two-groups"),
               ("альфа кронбаха", "reliability"), ("p-значение", "p-values"),
               ("объем выборки", "sample-size"), ("защита данных", "ethics-data"),
               ("обратные пункты", "scale-scoring"), ("выбросы", "outliers")),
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
                self.assertIn(app_identity.DISPLAY_NAME, cover)
                self.assertIn(book.version, cover)

    def test_the_digest_follows_the_text_and_the_product_name(self):
        from unittest import mock

        import app_identity

        before = rh.source_digest()
        with mock.patch.object(app_identity, "DISPLAY_NAME", "Another name"):
            self.assertNotEqual(rh.source_digest(), before)
        self.assertEqual(rh.source_digest(), before)

    def test_a_source_is_cited_as_the_text_cites_it(self):
        import build_handbook_pdf as builder

        self.assertEqual(builder.cited("Spearman, C. (1904). The proof."), "Spearman (1904)")
        self.assertEqual(builder.cited("Shapiro, S. S., & Wilk, M. B. (1965). An analysis."),
                         "Shapiro & Wilk (1965)")
        self.assertEqual(builder.cited("Delacre, M., Lakens, D., & Leys, C. (2017). Why."),
                         "Delacre et al. (2017)")
        self.assertEqual(builder.cited("American Psychological Association. (2020). Manual."),
                         "American Psychological Association (2020)")


if __name__ == "__main__":
    unittest.main()
