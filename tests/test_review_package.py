"""The package for an independent statistical review (``review/``, docs D55D).

* The program calculates every case again and is compared with the reference
  values that R alone calculated (``review/reference``): 3,763 numbers of every
  analysis and of the planner. R is not needed here.
* The two sides stay apart: nothing in the scripts of R reads the program's
  numbers, and nothing in the program reads the reference.
* The package says what it is: no text of it calls the program reviewed.

The numbers of another computer can differ in their last digits, so the stored
results are compared with a tolerance and not as text.
"""

from __future__ import annotations

from collections import Counter
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
os.environ.setdefault("MPLBACKEND", "Agg")

import review_package as rp  # noqa: E402
from workspace_methods import METHODS  # noqa: E402

REVIEW = ROOT / "review"
RSCRIPT = shutil.which("Rscript")


def text(name: str) -> str:
    return (REVIEW / name).read_text(encoding="utf-8")


class NumbersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        results, refusals = rp.calculated()
        cls.program = {(case, name): float(value) for case, name, value in results}
        cls.refused = {case: message for case, _method, message in refusals}
        cls.reference = {
            (row["case"], row["quantity"]): row
            for path in sorted((REVIEW / "reference").glob("results_*.csv"))
            for row in rp._rows(path)}

    def test_every_number_agrees_with_the_reference(self):
        self.assertEqual(set(self.program) - set(self.reference), set())
        self.assertEqual(set(self.reference) - set(self.program), set())
        wrong = [f"{key}: {self.program[key]!r} is not {row['reference']}"
                 for key, row in self.reference.items() if row["reference"]
                 and abs(self.program[key] - float(row["reference"])) > float(row["within"])]
        self.assertEqual(wrong, [], f"{len(wrong)} of {len(self.reference)}")
        self.assertGreater(sum(bool(row["reference"]) for row in self.reference.values()), 3700)

    def test_the_stored_numbers_are_those_of_the_program(self):
        stored = {(row["case"], row["quantity"]): float(row["program"])
                  for row in rp._rows(REVIEW / "program" / "results.csv")}
        self.assertEqual(set(stored), set(self.program))
        nothing = {key for key, row in self.reference.items() if not row["reference"]}
        # Another processor adds in another order. Where data are made to lose
        # digits, as many may change as the reference itself allows.
        hard = {case["id"] for case in rp.cases() if case["kind"] == "numerical"}
        for key in set(stored) - nothing:
            within = float(self.reference[key]["within"])
            near = max(1e-9, 1e-7 * abs(stored[key]), within * (1 if key[0] in hard else 0.05))
            self.assertAlmostEqual(self.program[key], stored[key], delta=near, msg=str(key))

    def test_what_is_refused_and_what_is_not(self):
        expected = {case["id"] for case in rp.cases() if "refused" in case}
        self.assertEqual(set(self.refused), expected)
        self.assertEqual(self.refused, {row["case"]: row["message"] for row in rp._rows(
            REVIEW / "program" / "refusals.csv")})
        self.assertEqual({row["case"] for row in rp._rows(REVIEW / "reference" / "refusals.csv")},
                         expected)
        for message in self.refused.values():
            self.assertGreater(len(message), 20)

    def test_a_shift_of_the_values_changes_no_test(self):
        """Without any reference: 1,000,000,000 added to every value moves the
        means and leaves differences, tests and effect sizes alone."""
        for moved, plain in (("GRP-06", "GRP-07"), ("ONE-05", "ONE-06"), ("OMN-08", "OMN-07")):
            for (case, name), value in self.program.items():
                if case != plain or name.endswith(("mean", "median", "reference")):
                    continue
                other = self.program[moved, name]
                self.assertAlmostEqual(other, value, delta=max(1e-5, 1e-5 * abs(value)),
                                       msg=f"{moved} {name}")


class CompletenessTests(unittest.TestCase):
    def test_every_analysis_has_cases_and_a_definition(self):
        cases = rp.cases()
        self.assertEqual(len({case["id"] for case in cases}), len(cases))
        self.assertEqual({case["method"] for case in cases}, {*METHODS, "planner"})
        self.assertEqual({case["kind"] for case in cases}, set(rp.KINDS))
        definitions = text("documents/definitions.md")
        for key in METHODS:
            self.assertRegex(definitions, rf"(?m)^### .*`{key}`", key)
        for row in rp.inventory():
            self.assertTrue(row["cases"], row["method"])
            self.assertEqual(row["differ"], 0, row["method"])
            for name in filter(None, row["files"].split(", ")):
                self.assertTrue((ROOT / name).is_file(), name)

    def test_every_variable_of_a_case_is_in_its_file_and_in_the_codebook(self):
        import pandas as pd

        for case in rp.cases():
            if not case["data"]:
                continue
            frame = pd.read_csv(rp.data_file(case["data"]), encoding="utf-8-sig", nrows=1)
            known = rp.levels(case["data"])
            for role in case["roles"].values():
                for name in [role] if isinstance(role, str) else role:
                    self.assertIn(name, frame.columns, case["id"])
                    self.assertIn(name, known, case["id"])

    def test_the_references_are_named(self):
        definitions = text("documents/definitions.md")
        body, references = definitions.split("## 9. References")
        for line in re.findall(r"(?m)^- (.+)$", references):
            author = re.match(r"[A-ZÅØÖÄŠ][\w’'\-]+", line)[0]
            self.assertIn(author, body, line[:60])
            self.assertRegex(line, r"https://|Guilford|Erlbaum", line[:60])

    def test_the_introduction_has_the_current_outcome(self):
        self.assertEqual(text("README.md"), rp.introduction())

    def test_the_new_data_can_be_made_again(self):
        if RSCRIPT is None:
            self.skipTest("R is not installed")
        with TemporaryDirectory() as folder:
            subprocess.run([RSCRIPT, str(REVIEW / "datasets" / "make_datasets.R"), folder],
                           check=True, capture_output=True, timeout=120)
            made = sorted(Path(folder).glob("*.csv"))
            self.assertEqual({path.name for path in made} | {"codebook.csv"},
                             {path.name for path in (REVIEW / "datasets").glob("*.csv")})
            for path in made:
                self.assertEqual(path.read_text(encoding="utf-8"),
                                 text(f"datasets/{path.name}"), path.name)


class IndependenceTests(unittest.TestCase):
    def test_the_scripts_do_not_read_the_program(self):
        for path in sorted((REVIEW / "reference").glob("*.R")):
            code = "\n".join(line.split("#")[0] for line in
                             path.read_text(encoding="utf-8").splitlines())
            for word in ("results.csv", "python", "reticulate", "statistical-research"):
                self.assertNotIn(word, code, path.name)
            if path.name != "10_nist.R":            # it counts the digits of both
                self.assertNotIn("../program", code, path.name)

    def test_the_program_does_not_read_the_reference(self):
        for path in ROOT.glob("*.py"):
            self.assertNotIn("review/reference", path.read_text(encoding="utf-8"), path.name)

    def test_nothing_of_nist_is_in_the_repository(self):
        """Its data belong to the Standard Reference Data programme."""
        self.assertEqual([p.name for p in REVIEW.rglob("*.dat")], [])
        self.assertNotIn("518.958730158730", text("program/nist.csv"))


class HonestyTests(unittest.TestCase):
    def test_the_review_is_pending(self):
        introduction = text("README.md")
        self.assertIn("**Status of the review: pending.**", introduction)
        self.assertIn("No independent statistician has examined SAYVIQ yet", introduction)
        self.assertRegex(text("VERSION"), r"^\d+\.\d+ 20\d\d-\d\d-\d\d$")

    def test_no_text_claims_an_approval(self):
        claims = re.compile(r"(?i)\b(scientifically|independently|externally) "
                            r"(validated|approved|certified|verified)|\bpeer[- ]reviewed|"
                            r"\bapproved by\b|\bcertified by\b")
        for path in [*REVIEW.rglob("*.md"), *REVIEW.rglob("*.R"), REVIEW / "cases.json"]:
            self.assertIsNone(claims.search(path.read_text(encoding="utf-8")), path.name)

    def test_the_same_in_the_registry_of_capabilities(self):
        registry = json.loads((ROOT / "docs" / "product" / "capabilities.json").read_text(
            encoding="utf-8"))
        open_points = {point["id"]: point["text"] for point in registry["not_verified"]}
        self.assertIn("No independent statistician", open_points["human.statistician"])
        counted = Counter(entry["status"] for key, entry in registry["methods"].items()
                          if key != "_")
        self.assertEqual(set(counted), {"verified"}, "every method was compared with R")

    def test_the_checklist_asks_about_every_method_and_the_reviewer(self):
        checklist = text("documents/checklist.md")
        for part in ("Relation to APEFO LTD", "Is the review paid?", "Not judged",
                     "What your conclusion does not cover"):
            self.assertIn(part, checklist)
        stems = {case["id"].split("-")[0] for case in rp.cases()}
        asked = checklist[checklist.index("## C."):checklist.index("## D.")]
        self.assertEqual({s for s in stems if not re.search(rf"\b{s}\b", asked)}, set())
        for section in re.findall(r"\| (\d(?:\.\d)?)(?:, (\d\.\d))?: [A-Z]", asked):
            for number in filter(None, section):
                self.assertRegex(text("documents/definitions.md"),
                                 rf"(?m)^#+ {re.escape(number)}\.? ", number)


if __name__ == "__main__":
    unittest.main()
