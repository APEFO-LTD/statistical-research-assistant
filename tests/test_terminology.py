"""One word for one thing in the program, its reports and the Handbook (D41).

``handbook/terminology.json`` holds the names of methods and terms in the three
languages; the Handbook's glossary shows them. These tests look for the other
words that were used for the same things before, in every text the program has
(``tools/locale_audit.py`` knows the tables) and in every article.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT, ROOT / "tools"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import research_handbook as rh  # noqa: E402

LANGS = ("en", "lv", "ru")


def terms() -> list[dict]:
    return json.loads((rh.FOLDER / "terminology.json").read_text(encoding="utf-8"))["terms"]


class TerminologyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import locale_audit

        entries, errors = locale_audit.load_tables(ROOT)
        assert not errors and len(entries) > 3000, (errors, len(entries))
        cls.texts = {language: [(f"{e.table}[{e.key!r}]", getattr(e, language) or "")
                                for e in entries] for language in LANGS}
        for language in LANGS:
            for article in rh.article_ids():
                text = (rh.FOLDER / language / f"{article}.md").read_text(encoding="utf-8")
                # The search finds an article by other names too: keywords may hold them.
                cls.texts[language].append((f"handbook/{language}/{article}.md", "\n".join(
                    line for line in text.split("\n") if not line.startswith("keywords:"))))
            generated = rh.manifest()["generated"]["glossary"]
            cls.texts[language] += [("manifest.json", row["word"][language] + " " + row["text"][language])
                                    for row in generated["words"]]

    def test_every_term_has_its_name_in_three_languages_once(self):
        found = terms()
        self.assertGreaterEqual(len(found), 40)
        for language in LANGS:
            names = [row[language] for row in found]
            self.assertTrue(all(name.strip() for name in names))
            self.assertEqual(len(set(names)), len(names), language)
        for row in found:
            self.assertLessEqual(set(row), {*LANGS, "avoid"})
            self.assertLessEqual(set(row.get("avoid", {})), {"lv", "ru"})

    def test_no_text_uses_another_word_for_the_same_thing(self):
        for row in terms():
            for language, patterns in row.get("avoid", {}).items():
                for pattern in patterns:
                    wrong = re.compile(pattern)
                    self.assertNotRegex(row[language], wrong, "the chosen name is one to avoid")
                    with self.subTest(term=row["en"], language=language, avoid=pattern):
                        self.assertEqual([where for where, text in self.texts[language]
                                          if wrong.search(text)], [])

    def test_the_chosen_words_are_the_ones_in_use(self):
        """The stem of the longest word: both languages inflect their names."""
        for language in ("lv", "ru"):
            everything = "\n".join(text for _, text in self.texts[language]).casefold()
            for row in terms():
                word = max(re.findall(r"[^\W\d_]+", row[language]), key=len).casefold()
                with self.subTest(term=row["en"], language=language):
                    self.assertIn(word[:max(4, len(word) - 3)], everything)

    def test_the_glossary_shows_them_with_the_readers_language_first(self):
        for language in LANGS:
            table = rh.load(language).article(rh.GLOSSARY).blocks[-1]
            rows = [tuple(rh.plain(cell) for cell in row) for row in table.rows]
            self.assertEqual(len(rows), len(terms()) + 1)
            others = [other for other in LANGS if other != language]
            for row in terms():
                self.assertIn((row[language], *(row[other] for other in others)), rows)


if __name__ == "__main__":
    unittest.main()
