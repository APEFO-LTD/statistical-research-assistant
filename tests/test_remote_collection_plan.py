"""Answers from people who do not have the program (docs D56A, D56B): what is
there, what is only planned, and that no document promises more than was
tried. The form as a file is experimental; a box on a server is on paper.
"""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
PLAN = (ROOT / "docs" / "REMOTE_COLLECTION.md").read_text(encoding="utf-8")
SECURITY = (ROOT / "docs" / "REMOTE_COLLECTION_SECURITY.md").read_text(encoding="utf-8")
PROTOTYPE = ROOT / "docs" / "measurements" / "d56" / "prototype"


class WhatIsThereTests(unittest.TestCase):
    def test_the_registry_says_what_is_tried_and_what_is_planned(self):
        registry = {item["id"]: item for item in json.loads(
            (ROOT / "docs" / "product" / "capabilities.json").read_text(encoding="utf-8"))["capabilities"]}
        form, online = registry["questionnaire.offline_form"], registry["questionnaire.online"]
        self.assertEqual((form["status"], online["status"]), ("experimental", "planned"))
        for word in ("invented answers", "security", "legal", "phone"):
            self.assertIn(word, form["limits"])
        self.assertIn("There is no service", online["limits"])
        self.assertIn("docs/REMOTE_COLLECTION.md", online["evidence"])

    def test_the_program_offers_no_service(self):
        """No server, no address to send to, nothing of the prototype. The
        one thing that listens is the preview of the researcher's own page
        (docs D57 S4): on the loopback address, for who has its random word,
        and it takes no answers."""
        for path in sorted(ROOT.glob("*.py")):
            source = path.read_text(encoding="utf-8")
            for word in ("http.server", "socketserver", "measurements/d56", "ThreadingHTTPServer"):
                if path.name != "page_preview.py" or word == "measurements/d56":
                    self.assertNotIn(word, source, path.name)
        preview = (ROOT / "page_preview.py").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'HTTPServer\(\(([^,]+),', preview), ['"127.0.0.1"'])
        self.assertNotIn("do_POST", preview)
        for path in (ROOT / "respondent").iterdir():
            source = path.read_text(encoding="utf-8")
            for word in ("fetch(", "XMLHttpRequest", "http://", "https://"):
                self.assertNotIn(word, source, path.name)

    def test_the_page_says_that_it_is_a_trial(self):
        """It may be switched off only when the gate of the security document
        was passed, and then this test changes with the document."""
        import survey_form

        self.assertTrue(survey_form.TRIAL)
        self.assertIn("## 7. The gate before the first real participant", SECURITY)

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
            self.assertRegex(state, r"^(Covered|Not covered|Partly covered|Planned|Box covered|Size covered|As today|"
                                    r"A copy of a response)", number)

    def test_a_covered_threat_names_the_tests_that_hold_it(self):
        section = SECURITY.split("## 3. Threats", 1)[1].split("## 4.", 1)[0]
        states = dict(re.findall(r"(?m)^\| (\d+) \| .+ \| .+ \| (.+) \|$", section))
        held = dict(re.findall(r"(?m)^\| (\d+) \| (`test_.+`) \|$", section))
        self.assertEqual({number for number, state in states.items()
                          if state.startswith(("Covered", "Partly covered"))}, set(held))
        for number, text in held.items():
            for part in text.split("; "):
                module, *tests = re.findall(r"`(\w+)`", part)
                source = (ROOT / "tests" / f"{module}.py").read_text(encoding="utf-8")
                self.assertTrue(tests, number)
                for name in tests:
                    self.assertIn(f"def {name}(self", source, number)

    def test_nobody_is_said_to_have_reviewed_it(self):
        self.assertIn("no lawyer and no data protection officer has read it, and no independent "
                      "security specialist has approved it", SECURITY)
        # An independent local review found three faults; that is no approval.
        self.assertIn("It is no approval of the security", SECURITY)
        for text in (PLAN, SECURITY):
            self.assertNotRegex(text, r"(?i)GDPR[- ]compliant|fully anonymous|guaranteed|certified|"
                                      r"security[- ](approved|audited)|passed (the|a|an independent) (security )?review")


if __name__ == "__main__":
    unittest.main()
