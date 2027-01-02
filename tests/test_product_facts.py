"""What the program tells the website about itself (docs D47): the registry of
capabilities holds, the lists are those of the code, and nothing private is
among the facts."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import product_facts as pf  # noqa: E402


class RegistryTests(unittest.TestCase):
    def test_every_status_has_its_evidence(self):
        self.assertEqual(pf.problems(), [])

    def spoilt(self, change) -> list[str]:
        data = pf.registry()
        change(data)
        with mock.patch.object(pf, "registry", return_value=data):
            return pf.problems()

    def test_what_does_not_hold_is_found(self):
        first = lambda d: d["capabilities"][0]  # noqa: E731
        partial = lambda d: next(c for c in d["capabilities"]  # noqa: E731
                                 if c["status"] == "partial")
        for change, said in (
                (lambda d: first(d).update(status="great"), "unknown status"),
                (lambda d: first(d).update(evidence=["tests/test_gone.py"]), "is not there"),
                (lambda d: first(d).update(evidence=["journey:gone"]), "is not there"),
                (lambda d: first(d).update(evidence=["ROADMAP.md"]), "by a document only"),
                (lambda d: first(d).update(evidence=[]), "no evidence"),
                (lambda d: partial(d).update(limits=""), "without its limits"),
                (lambda d: d["capabilities"].append(dict(first(d))), "listed twice"),
                (lambda d: d["methods"].pop("alpha"), "method alpha: not in the registry"),
                (lambda d: d["methods"].update(gone={"status": "verified", "evidence": [
                    "tests/test_omega.py"]}), "method gone: not in the program")):
            with self.subTest(said=said):
                found = self.spoilt(change)
                self.assertTrue(any(said in line for line in found), found)


class IndependentTests(unittest.TestCase):
    """What the project has checked itself is not what somebody outside it has
    validated, and nobody may take one for the other."""

    ENTRY = {"who": "A statistician at an invented institute", "date": "2027-02-01", "commit": "a" * 40,
             "scope": ["analysis.advice", "method:alpha"], "document": "review/README.md"}

    def spoilt(self, **changes) -> list[str]:
        data = pf.registry()
        data["independent_validation"]["entries"] = [{**self.ENTRY, **changes}]
        with mock.patch.object(pf, "registry", return_value=data):
            return pf.problems()

    def test_an_entry_says_who_when_what_and_where_it_is_written(self):
        self.assertEqual(self.spoilt(), [])
        for changes, said in (({"who": ""}, "who"), ({"date": "soon"}, "date"), ({"commit": "main"}, "commit"),
                              ({"scope": []}, "scope"), ({"scope": ["analysis.gone"]}, "scope"),
                              ({"document": "ROADMAP.md"}, "document"), ({"document": "review/gone.md"}, "document")):
            with self.subTest(said=said, changes=changes):
                found = self.spoilt(**changes)
                self.assertTrue(any("independent validation" in line and said in line for line in found), found)

    def test_the_word_verified_says_whose_check_it_was(self):
        self.assertIn("the project's own check", pf.registry()["statuses"]["verified"])
        self.assertIn("no independent validation", pf.registry()["statuses"]["verified"])

    def test_the_readme_shows_the_registry_as_it_is(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        table = pf.status_table(pf.registry())
        self.assertIn(table, text)
        for capability in pf.registry()["capabilities"]:
            self.assertEqual(table.count(capability["title"]), 1, capability["title"])
        self.assertRegex(table, r"\*\*Independently validated\*\* \| [^|]+ \| \*\*Nothing yet")


class WrittenTests(unittest.TestCase):
    """What the public pages say of the program is written by the tool from the
    registries, so that nobody has to keep a second list."""

    def test_every_written_part_is_the_one_of_today(self):
        for page, parts in pf.WRITTEN.items():
            text = page.read_text(encoding="utf-8")
            for part in parts:
                self.assertEqual(text.count(f"<!-- {part}: "), 2, (page.name, part))
            self.assertEqual(pf.with_parts(page, text), text, "python tools/product_facts.py --readme")

    def test_every_method_stands_in_the_readme_once_beside_its_article(self):
        from workspace_methods import METHODS
        from workspace_text import label

        text = pf.method_list(pf.registry())
        self.assertIn(f"**{len(METHODS)} analyses", text)
        for method in METHODS.values():
            self.assertEqual(text.count(f"[{label('en', method.title)}]("), 1, method.key)
        for to in re.findall(r"\]\(([^)]+)\)", text):
            self.assertTrue((ROOT / to).is_file(), to)

    def test_a_family_without_a_name_is_found(self):
        from workspace_methods import METHODS
        import dataclasses

        odd = dataclasses.replace(next(iter(METHODS.values())), key="odd", family="odd")
        with mock.patch.dict(METHODS, {"odd": odd}), self.assertRaises(KeyError):
            pf.method_list(pf.registry())

    def test_every_limit_is_told(self):
        data, text = pf.registry(), (ROOT / "docs" / "KNOWN_LIMITATIONS.md").read_text(encoding="utf-8")
        for item in (*data["capabilities"], *(m for key, m in data["methods"].items() if key != "_")):
            self.assertIn(item.get("limits", ""), text)
        for item in data["not_verified"]:
            self.assertIn(item["text"], text)

    def test_a_limit_names_as_many_items_as_the_program_takes(self):
        from workspace_methods import METHODS

        named = {key: one.get("limits", "") for key, one in pf.registry()["methods"].items() if key != "_"}
        counted = {key: role for key, method in METHODS.items() for role in method.roles
                   if role.key == "items" and role.maximum and "items" in named[key]}
        self.assertLessEqual({"omega", "item_diagnostics", "factor"}, set(counted))
        for key, role in counted.items():
            self.assertIn(f"{role.minimum} to {role.maximum} items", named[key], key)

    def test_what_is_planned_stands_in_the_roadmap_by_its_name(self):
        text = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        planned = [c["title"] for c in pf.registry()["capabilities"] if c["status"] == "planned"]
        self.assertGreater(len(planned), 10)
        self.assertEqual([title for title in planned if title not in text], [])


class FactsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = pf.facts(source={"repository": pf.REPOSITORY, "commit": "a" * 40,
                                     "date": "2026-12-24"})

    def test_the_lists_are_those_of_the_program(self):
        from workspace_methods import METHODS
        import research_handbook as rh
        from survey_storage import ALLOWED_TYPES

        self.assertEqual([m["id"] for m in self.facts["methods"]], list(METHODS))
        self.assertEqual(set(self.facts["questionnaires"]["question_types"]), set(ALLOWED_TYPES))
        self.assertEqual([a["id"] for a in self.facts["handbook"]["en"]["articles"]],
                         list(rh.load("en").articles))
        self.assertEqual(self.facts["languages"]["interface"], ["en", "lv", "ru"])
        for method in self.facts["methods"]:
            self.assertTrue(all(method["title"][lang] for lang in ("en", "lv", "ru")))
        self.assertIn({"path": "docs/QUESTIONNAIRE_EXCHANGE.md", "title": (
            ROOT / "docs" / "QUESTIONNAIRE_EXCHANGE.md").read_text(encoding="utf-8")
            .splitlines()[0][2:]}, self.facts["documents"])
        self.assertEqual({a["part"] for a in self.facts["handbook"]["en"]["articles"]
                          if a["id"].startswith("tutorial-")}, {"tutorials"})

    def test_an_article_that_changed_has_another_digest(self):
        import dataclasses
        import research_handbook as rh

        book = rh.load("en")
        article = next(iter(book.articles.values()))
        changed = dataclasses.replace(article, summary=article.summary + " More.")
        with mock.patch.dict(book.articles, {article.id: changed}):
            now = {a["id"]: a["digest"] for a in pf.handbook()["en"]["articles"]}
        before = {a["id"]: a["digest"] for a in self.facts["handbook"]["en"]["articles"]}
        self.assertEqual({k for k in now if now[k] != before[k]}, {article.id})

    def test_no_preview_is_offered_and_nothing_private_is_told(self):
        text = json.dumps(self.facts, ensure_ascii=False)
        self.assertNotRegex(text, r"[A-Za-z]:\\\\|/home/|/Users/|@[a-z]+\.")
        self.assertEqual(set(re.findall(r"https?://[^\"]+", text)), {pf.REPOSITORY})
        self.assertNotIn("Setup.exe", text)
        self.assertIn(self.facts["product"]["channel"], pf.CHANNELS)
        self.assertFalse(self.facts["platforms"][0]["signed"])

    def test_it_is_written_only_for_a_commit(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / "facts.json"
            changed = mock.Mock(stdout=" M chi_square.py\n")
            with mock.patch.object(pf.subprocess, "run", return_value=changed), \
                    self.assertRaises(SystemExit):
                pf.main(["--out", str(target)])
            self.assertFalse(target.exists())
            source = {"repository": pf.REPOSITORY, "commit": "b" * 40, "date": "2026-12-24"}
            with mock.patch.object(pf, "provenance", return_value=source):
                self.assertEqual(pf.main(["--out", str(target)]), 0)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["source"], source)

    def test_the_document_names_every_part(self):
        text = (ROOT / "docs" / "product" / "PRODUCT_FACTS.md").read_text(encoding="utf-8")
        for name in (*self.facts, "made_at", *pf.registry()["statuses"]):
            self.assertIn(f"`{name}`", text)


if __name__ == "__main__":
    unittest.main()
