"""Answers from people who do not have the program (docs D56A): a decision on
paper. Nothing of it may look like a function, nothing of the prototype may
travel with the program, and no document may promise more than was tried.

When D56B is built, the first two tests change with it, in the same commit.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = (ROOT / "docs" / "REMOTE_COLLECTION.md").read_text(encoding="utf-8")
SECURITY = (ROOT / "docs" / "REMOTE_COLLECTION_SECURITY.md").read_text(encoding="utf-8")
PROTOTYPE = ROOT / "docs" / "measurements" / "d56" / "prototype"


class NotAFunctionTests(unittest.TestCase):
    def test_the_registry_says_planned(self):
        registry = json.loads((ROOT / "docs" / "product" / "capabilities.json").read_text(
            encoding="utf-8"))["capabilities"]
        for key in ("questionnaire.offline_form", "questionnaire.online"):
            entry, = [item for item in registry if item["id"] == key]
            self.assertEqual(entry["status"], "planned", key)
            self.assertIn("There is no", entry["limits"], key)
            self.assertIn("docs/REMOTE_COLLECTION.md", entry["evidence"], key)

    def test_nothing_of_it_is_in_the_program(self):
        for path in sorted(ROOT.glob("*.py")):
            source = path.read_text(encoding="utf-8")
            for word in ("sayviq-response", "sayviq-collection", "http.server", "socketserver",
                         "measurements/d56"):
                self.assertNotIn(word, source, path.name)

    def test_the_prototype_stays_on_this_computer(self):
        """It listens on the loopback address, asks nobody else and names no
        folder of the computer it was written on."""
        hosts = set()
        for path in PROTOTYPE.iterdir():
            source = path.read_text(encoding="utf-8") if path.is_file() else ""
            hosts |= set(re.findall(r"https?://([^/\"'`:$)]+)", source))
            self.assertNotRegex(source, r"/home/|/tmp/|/root/|[A-Z]:\\\\", path.name)
        self.assertLessEqual(hosts, {"127.0.0.1", "example.org"})   # the second must be blocked
        self.assertEqual(re.findall(r'HTTPServer\(\("([^"]+)"', (PROTOTYPE / "box.py").read_text(
            encoding="utf-8")), ["127.0.0.1"])


class DocumentTests(unittest.TestCase):
    def test_every_question_of_the_owner_has_its_answer(self):
        for heading in ("Sharing with people", "Browser and phone", "Anonymous and pseudonymous",
                        "Versions", "Information and consent", "Conditional questions and validation",
                        "Secure collection and import", "Definitions, codes, scoring, provenance",
                        "Local only, or hosted", "A web version of SAYVIQ later"):
            self.assertRegex(PLAN, rf"(?m)^### 5\.\d+ {re.escape(heading)}")
        for heading in ("Threats", "What European law asks", "How long, and how things are deleted",
                        "How it is tested, with invented answers only",
                        "The gate before the first real participant", "Sources"):
            self.assertRegex(SECURITY, rf"(?m)^## \d+\. {re.escape(heading)}")

    def test_every_threat_has_a_state(self):
        section = SECURITY.split("## 3. Threats", 1)[1].split("## 4.", 1)[0]
        rows = re.findall(r"(?m)^\| (\d+) \| (.+) \| (.+) \| (.+) \|$", section)
        self.assertEqual([int(row[0]) for row in rows], list(range(1, len(rows) + 1)))
        self.assertGreaterEqual(len(rows), 15)
        for number, _, answer, state in rows:
            self.assertTrue(answer.strip(), number)
            self.assertRegex(state, r"^(Covered|Partly covered|Planned|Box covered|Size covered|As today)",
                             number)

    def test_nobody_is_said_to_have_reviewed_it(self):
        self.assertIn("no lawyer, no data protection officer and no independent security reviewer "
                      "has read it", SECURITY)
        for text in (PLAN, SECURITY):
            self.assertNotRegex(text, r"(?i)GDPR[- ]compliant|fully anonymous|guaranteed|certified")


if __name__ == "__main__":
    unittest.main()
