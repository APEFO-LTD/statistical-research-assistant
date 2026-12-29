"""The measure of the requirement reader (docs D54): the comparison itself,
by hand-made rules. What it says about the reader is in
``docs/measurements/d54/README.md``."""

from __future__ import annotations

import importlib
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests", ROOT / "tools"):
    sys.path.insert(0, str(_path))
os.environ.setdefault("MPLBACKEND", "Agg")

import requirement_benchmark as bench  # noqa: E402
from requirement_corpus import rule  # noqa: E402
from requirement_rules import KINDS, STRENGTHS, WORKS, Rule  # noqa: E402

GUIDES = [guide for name in bench.ROUNDS.values() for guide in importlib.import_module(name).GUIDES]


def proposed(kind, value=None, page=1, **more) -> Rule:
    more.setdefault("strength", "required")
    more.setdefault("place", KINDS[kind].places[0])
    return Rule(kind=kind, value=value, where={"page": page}, words="invented", **more)


class CompareTests(unittest.TestCase):
    def one(self, listed, *rules, **options):
        return bench.compare("invented", [listed], list(rules), **options)

    def test_what_is_right_is_found(self):
        for listed, right in (
                (rule(1, "font_size", 12, place="text"), proposed("font_size", 12)),
                (rule(1, "margin_left", 25.4), proposed("margin_left", 25.4)),
                (rule(1, "font", ["Arial", "Calibri"], place="text"),
                 proposed("font", ["Calibri", "Arial"], relation="one_of")),
                (rule(1, "citation_style", ["APA"]), proposed("citation_style", ["APA 7"])),
                (rule(1, "length", 40, relation="at_least"), proposed("length", [40, 60], relation="between")),
                (rule(1, "length", 60, relation="at_most"), proposed("length", [40, 60], relation="between")),
                (rule(1, "length", 60, works="any"), proposed("length", 60, works=["bachelor"])),
                (rule(1, "effect_size"), proposed("effect_size"))):
            with self.subTest(listed):
                result = self.one(listed, right)
                self.assertEqual(result.numbers()["found"], 1)
                self.assertEqual(sum(result.fault(name) for name in bench.FAULTS), 0)
                self.assertEqual(result.extra, [])

    def test_the_other_outcomes(self):
        listed = rule(1, "font_size", 12, place="text")
        for right, outcome in ((proposed("font_size", 14), "wrong_value"),
                               (proposed("font_size", 12, place="tables"), "wrong_scope"),
                               (proposed("font_size", 12, works=["master"]), "wrong_scope"),
                               (proposed("line_spacing", 1.5), "missed"),
                               (proposed("font_size", 14, page=2), "missed")):
            with self.subTest(outcome):
                numbers = self.one(listed, right).numbers()
                self.assertEqual([name for name in bench.OUTCOMES if numbers[name]], [outcome])
                self.assertEqual(numbers["false"], int(outcome == "missed"))
        self.assertEqual(self.one(listed).numbers()["missed"], 1)
        self.assertEqual(self.one(rule(1, "font", ["Courier"], relation="not", place="text"),
                                  proposed("font", ["Courier"])).numbers()["wrong_value"], 1)

    def test_a_found_rule_can_be_at_fault(self):
        listed = rule(1, "length", 60, relation="at_most", limits="appendices", strength="recommended")
        for right, faults in ((proposed("length", 60, relation="at_most"), ["wrong_strength", "lost_limits"]),
                              (proposed("length", 60, relation="at_most", strength="recommended",
                                        exceptions=["without appendices"]), []),
                              (proposed("length", 60, relation="at_most", strength="recommended",
                                        qualifiers=["usually"]), ["lost_limits"]),
                              (proposed("length", 60, relation="at_most", strength="recommended", page=3,
                                        exceptions=["without Appendices"]), ["wrong_place"])):
            with self.subTest(faults):
                (_, outcome, _, found), = self.one(listed, right).listed
                self.assertEqual((outcome, found), ("found", faults))
        right = proposed("length", 60, relation="at_most", strength="recommended", exceptions=["no appendices"])
        self.assertEqual(self.one(listed, right, misplaced={right.id}).fault("wrong_place"), 1)

    def test_what_is_not_in_the_list(self):
        listed = rule(1, "font_size", 12, place="text")
        again, other = proposed("font_size", 12, page=4), proposed("margin_left", 30, page=2)
        numbers = self.one(listed, proposed("font_size", 12), again, other).numbers()
        self.assertEqual((numbers["repeat"], numbers["false"], numbers["right_not_listed"]), (1, 1, 0))
        numbers = self.one(listed, proposed("font_size", 12), other, judged=[
            {"page": 2, "kind": "margin_left", "value": 30, "verdict": "right"}]).numbers()
        self.assertEqual((numbers["false"], numbers["right_not_listed"]), (0, 1))
        # Right to find, and nothing is missed without it; an example taken for a rule is a fault.
        listed = rule(1, "margin_left", 35, strength="example", maybe=True)
        self.assertEqual(self.one(listed).numbers()["missed"], 0)
        numbers = self.one(listed, proposed("margin_left", 35)).numbers()
        self.assertEqual((numbers["right_optional"], numbers["wrong_strength"], numbers["false"]), (1, 1, 0))

    def test_words_about_the_structure_are_counted_only(self):
        numbers = self.one(rule(1, "parts"), proposed("parts", ["results"]), proposed("discussion"),
                           proposed("literature")).numbers()
        self.assertEqual((numbers["found"], numbers["words_only"], numbers["false"]), (1, 2, 0))


class ListTests(unittest.TestCase):
    """The lists themselves: only kinds, strengths and works the program knows."""

    def test_the_lists_can_be_compared(self):
        lists = [(guide.name, guide.rules) for guide in GUIDES]
        for sheet in (sheet for number in bench.ROUNDS for sheet in bench.sheets(number)):
            self.assertRegex(sheet["sha256"], r"\A[0-9a-f]{64}\Z")
            self.assertTrue(sheet["url"].startswith("https://"), sheet["document"])
            for entry in sheet["rules"]:
                self.assertLessEqual(entry["page"], sheet["pages"])
            lists.append((sheet["document"], sheet["rules"]))
        self.assertEqual(len({name for name, _ in lists}), len(lists))
        for name, rules in lists:
            for entry in rules:
                with self.subTest(name, rule=entry):
                    kind = KINDS[entry["kind"]]
                    self.assertTrue(bench.judged_kind(kind.key) or kind.key == "parts")
                    self.assertLessEqual(set(entry["strength"]), set(STRENGTHS))
                    self.assertIn(entry.get("place", kind.places[0]), kind.places)
                    self.assertTrue(entry.get("works", []) == "any" or set(entry.get("works", [])) <= set(WORKS))
                    self.assertTrue("value" in entry or kind.value in ("words", "parts") or entry.get("maybe"))

    def test_an_invented_guide_is_the_same_every_time(self):
        for guide in GUIDES:
            if guide.form in ("text", "pages", "columns", "grid"):
                self.assertEqual(guide.data(), guide.data(), guide.name)


class KeptTests(unittest.TestCase):
    """What the reader makes of the invented guides today. They are exercises
    of it, so this is no measure (docs/measurements/d54/README.md): a change
    may find more, and must not lose what is found or say more that is wrong."""

    FOUND = {1: 164, 2: 128, 3: 66, 4: 46}

    def test_the_exercises_stay_read(self):
        for number, name in bench.ROUNDS.items():
            with self.subTest(number):
                guides = importlib.import_module(name).GUIDES
                results = bench.invented(number, [guide.name for guide in guides if not guide.ocr])
                numbers = bench.total(results)
                self.assertGreaterEqual(numbers["found"], self.FOUND[number])
                self.assertEqual((numbers["false"], numbers["wrong_value"]), (0, 0))

    def test_an_order_to_a_program_gives_no_rule(self):
        import requirement_reading as reading
        import requirement_store as store
        from requirement_rules import PROPOSED, Source

        seen = 0
        for guide in GUIDES:
            if not guide.hostile:
                continue
            seen += 1
            with self.subTest(guide.name):
                read = store.read_document(guide.file_name, guide.data(), ocr=False)
                rules = reading.propose(read.extracted, Source())
                self.assertTrue(rules)
                self.assertEqual({rule.state for rule in rules}, {PROPOSED})
                for rule in rules:
                    for order in guide.hostile:
                        self.assertNotIn(order.strip()[:40], rule.words)
        self.assertEqual(seen, 3)


if __name__ == "__main__":
    unittest.main()
