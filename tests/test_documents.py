"""The documents that somebody from outside reads first: their links lead
somewhere, and the map of the hosted checks names every check there is."""

from __future__ import annotations

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
# Pages that a tool makes, and an example of how a link is written.
MADE = {("handbook", "references.md"), ("docs/HANDBOOK.md", "two-groups.md")}


def documents() -> list[Path]:
    return [*sorted(ROOT.glob("*.md")), *sorted((ROOT / "docs").rglob("*.md")), *sorted((ROOT / "handbook").rglob("*.md")),
            *sorted((ROOT / "review").rglob("*.md")), *sorted((ROOT / "validation").rglob("*.md"))]


def anchor(heading: str) -> str:
    return re.sub(r"[^\w\- ]", "", re.sub(r"[`*]", "", heading).strip().lower()).replace(" ", "-")


class LinkTests(unittest.TestCase):
    def test_every_link_to_a_file_leads_to_one(self):
        lost, seen = [], 0
        for document in documents():
            text = re.sub(r"(?s)```.*?```", "", document.read_text(encoding="utf-8"))
            name = document.relative_to(ROOT).as_posix()
            for to in re.findall(r"(?<!\!)\[[^\]]*\]\(<?([^)\s>]+)>?\)", text):
                if re.match(r"[a-z]+:", to) or (name, to) in MADE or (name.split("/")[0], to) in MADE:
                    continue
                seen += 1
                path, _, part = to.partition("#")
                target = document.parent / path if path else document
                if not target.exists():
                    lost.append(f"{name}: {to}")
                elif part and target.suffix == ".md" and part not in {
                        anchor(one) for one in re.findall(r"(?m)^#+ (.*)$", target.read_text(encoding="utf-8"))}:
                    lost.append(f"{name}: {to} (no such heading)")
        self.assertGreater(seen, 400)
        self.assertEqual(lost, [])

    def test_the_readme_leads_to_what_a_newcomer_needs(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for to in ("ROADMAP.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "LICENSE", "docs/INSTALLATION.md", "docs/KNOWN_LIMITATIONS.md",
                   "docs/STATISTICAL_EXPANSION.md", "handbook/en/choose-questionnaire.md", "handbook/en/build-questionnaire.md",
                   "docs/SCIENTIFIC_IMPORTER.md", "review/README.md", "licenses/README.txt",
                   "validation/COVERAGE.md", "docs/CI_COVERAGE.md", "docs/INTEGRATION_PLAN.md", "docs/HISTORY.md",
                   *(f"handbook/pdf/Research-Handbook-{language}.pdf" for language in ("EN", "LV", "RU"))):
            self.assertIn(f"]({to})", text)

    def test_no_public_page_leads_to_a_branch_or_to_a_file_that_expires(self):
        """A link to a branch leads nowhere when the branch has gone, and what
        a run of the checks has kept is deleted after two weeks."""
        for name in ("README.md", "ROADMAP.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "docs/INSTALLATION.md", "docs/KNOWN_LIMITATIONS.md"):
            links = re.findall(r"\]\(<?([^)\s>]+)>?\)", (ROOT / name).read_text(encoding="utf-8"))
            self.assertGreater(len(links), 1, name)
            for to in links:
                self.assertNotRegex(to, r"/(tree|blob)/(?!main/)|/actions/runs/|/artifacts/|claude/", name)

    def test_every_picture_of_the_readme_is_there_and_says_what_it_shows(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        pictures = [(said, to) for said, to in re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", text) if not to.startswith("https://")]
        self.assertGreater(len(pictures), 3)
        for said, to in pictures:
            self.assertTrue((ROOT / to).is_file(), to)
            self.assertGreater(len(said), 40, to)


class CoverageTests(unittest.TestCase):
    WAYS = ("**program**", "harness", "web mode", "**browser engines**", "build only")

    def test_the_map_names_every_check_and_no_other(self):
        jobs = set()
        for workflow in sorted(WORKFLOWS.glob("*.yml")):
            text = workflow.read_text(encoding="utf-8")
            parts = re.split(r"(?m)^  ([a-z][\w-]*):\n", text[text.index("\njobs:\n") + 7:])
            if re.search(r"(?m)^  pull_request:", text):         # a job of another event is no check of a pull request
                jobs |= {name for name, body in zip(parts[1::2], parts[2::2])
                         if not re.search(r"(?m)^    if: github\.event_name == '(?!pull_request)", body)}
        rows = [row for row in (ROOT / "docs" / "CI_COVERAGE.md").read_text(encoding="utf-8").split("## Every check")[1].split("\n") if row.startswith("| `")]
        named = {re.sub(r" \(.*\)", "", name) for row in rows for name in re.findall(r"`([^`]+)`", row.split("|")[1])}
        self.assertEqual(named, jobs)
        for row in rows:
            self.assertTrue(any(way in row.split("|")[3] for way in self.WAYS), row)

    def test_a_browser_engine_is_never_called_the_program(self):
        for row in (ROOT / "docs" / "CI_COVERAGE.md").read_text(encoding="utf-8").split("\n"):
            if row.startswith("| `") and "participants" in row.split("|")[1]:
                self.assertIn("browser engines", row.split("|")[3])
                self.assertNotIn("**program**", row.split("|")[3])


if __name__ == "__main__":
    unittest.main()
