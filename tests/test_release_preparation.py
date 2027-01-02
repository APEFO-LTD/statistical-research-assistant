"""What a first public preview needs and nobody may forget (docs/INTEGRATION_PLAN.md):
updates come from the repository where releases are published, the sources of
the libraries under the GPL and the LGPL go with the program, every part of it
comes with the text of its licence, the page of a
release says what is experimental and that nothing is independently validated,
a rehearsal cannot publish anything, and a draft waits for every check of its
own commit."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import app_identity  # noqa: E402
import check_installed_app  # noqa: E402
import known_weaknesses  # noqa: E402
import ocr_sources  # noqa: E402
import product_facts  # noqa: E402
import release_checks  # noqa: E402
import release_page  # noqa: E402

WORKFLOWS = ROOT / ".github" / "workflows"


class AddressTests(unittest.TestCase):
    def test_updates_come_from_where_releases_are_published(self):
        """An address that works only because GitHub forwards it could be taken
        away by whoever holds the old name."""
        self.assertEqual(f"https://github.com/{app_identity.REPOSITORY}", app_identity.SOURCE_URL)
        for endpoint in app_identity.UPDATE_ENDPOINTS.values():
            self.assertTrue(endpoint.startswith(app_identity.RELEASES_URL + "/"), endpoint)
        script = (ROOT / "packaging" / "windows" / "StatisticalResearchAssistant.iss").read_text(encoding="utf-8")
        self.assertIn(f'#define Repository "{app_identity.SOURCE_URL}"', script)


class SourceTests(unittest.TestCase):
    """The GPL and the LGPL: whoever gets a library gets its source."""

    def test_every_such_library_of_the_engine_has_its_source_in_the_lock(self):
        wanted = ocr_sources.wanted()
        names = {package for one in wanted for package in one["packages"]}
        self.assertLessEqual({"jbigkit", "libiconv", "gettext-runtime", "libunistring", "libidn2", "libgcc"}, names)
        lock = json.loads(ocr_sources.LOCK.read_text(encoding="utf-8"))
        self.assertEqual([{key: one[key] for key in ("filename", "packages", "licence")} for one in lock["files"]], wanted,
                         "python tools/ocr_sources.py update")
        for one in lock["files"]:
            self.assertRegex(one["sha256"], r"^[0-9a-f]{64}$")
            self.assertGreater(one["size"], 100_000)

    def test_a_source_that_is_not_the_one_of_the_lock_is_refused(self):
        lock = {"files": [{"filename": "a-1.src.tar.zst", "sha256": "0" * 64, "size": 3, "packages": ["a"], "licence": "GPL"}]}
        with TemporaryDirectory() as folder, mock.patch.object(ocr_sources, "read", return_value=b"abc"):
            with self.assertRaises(SystemExit):
                ocr_sources.fetch(Path(folder) / "sources.zip", lock)
            self.assertEqual(list(Path(folder).iterdir()), [])
            import hashlib
            lock["files"][0]["sha256"] = hashlib.sha256(b"abc").hexdigest()
            made = ocr_sources.fetch(Path(folder) / "sources.zip", lock)
            with zipfile.ZipFile(made) as archive:
                self.assertEqual(sorted(archive.namelist()), ["README.txt", "a-1.src.tar.zst"])
                self.assertIn("a-1.src.tar.zst", archive.read("README.txt").decode())


class NoticeTests(unittest.TestCase):
    """Whoever gets the program gets the licence of every part of it."""

    TEXT = (ROOT / "licenses" / "README.txt").read_text(encoding="utf-8")

    def test_a_package_brings_its_licence_or_is_named_here(self):
        from importlib import metadata

        without, seen = [], 0
        for name, version in re.findall(r"(?m)^([\w.-]+)==([\w.]+)", (ROOT / "requirements.txt").read_text(encoding="utf-8")):
            try:
                files = [Path(str(one)) for one in metadata.distribution(name).files or []]
            except metadata.PackageNotFoundError:
                continue                                    # for another system
            seen += 1
            if not any(check_installed_app.LICENCE_TEXT.search(one.as_posix().split(".dist-info/")[1])
                       for one in files if ".dist-info/" in one.as_posix()):
                without.append(f"{name} {version}")
        self.assertGreater(seen, 30)
        self.assertEqual([one for one in without if one.lower() not in self.TEXT.lower()], [])

    def test_the_notices_are_those_of_the_versions_in_the_lock(self):
        lock = json.loads((ROOT / "packaging" / "build_toolchain.lock.json").read_text(encoding="utf-8"))
        self.assertIn(f"Python {lock['python']['embedded']}", self.TEXT)
        self.assertIn(f"Flet {lock['flet']['version']}", self.TEXT)
        there = {one.name for one in (ROOT / "licenses").iterdir()} - {"README.txt"}
        self.assertEqual(set(re.findall(r"app\\licenses\\([\w.-]+\.txt)", self.TEXT)), there)
        self.assertIn("Python Software Foundation", (ROOT / "licenses" / "Python.txt").read_text(encoding="utf-8"))
        self.assertIn("Apache License", (ROOT / "licenses" / "Apache-2.0.txt").read_text(encoding="utf-8"))
        self.assertIn(app_identity.RELEASES_URL, self.TEXT)
        self.assertNotIn("licenses", re.search(r"(?s)\nexclude = \[(.*?)\]", (ROOT / "pyproject.toml").read_text(encoding="utf-8"))[1])

    def test_an_installation_without_one_of_them_is_refused(self):
        with TemporaryDirectory() as folder:
            place = Path(folder)
            self.assertIn("app/licenses/README.txt", check_installed_app.without_licence(place))
            for name in check_installed_app.NOTICES:
                (place / name).parent.mkdir(parents=True, exist_ok=True)
                (place / name).write_text("text", encoding="utf-8")
            for one in (ROOT / "licenses").iterdir():
                (place / "app" / "licenses" / one.name).write_bytes(one.read_bytes())
            for package, brings in (("numpy-9.9.dist-info", "licenses/LICENSE.txt"), ("flet-1.1.2.dist-info", "METADATA")):
                (place / "site-packages" / package / brings).parent.mkdir(parents=True)
                (place / "site-packages" / package / brings).write_text("text", encoding="utf-8")
            self.assertEqual(check_installed_app.without_licence(place), [])
            (place / "site-packages" / "forgotten-2.0.dist-info").mkdir()
            (place / "app" / "licenses" / "Python.txt").unlink()
            self.assertEqual(check_installed_app.without_licence(place), ["app/licenses/Python.txt", "site-packages/forgotten-2.0.dist-info"])


class WeaknessTests(unittest.TestCase):
    """The first release would have brought Pillow 12.3.0 with more than forty
    known weaknesses, and nobody would have been told (2026-12-31)."""

    OPENSSL = "<table>" + "".join(f"""<tr><td>CVE-2026-{1000 + n}</td></tr><tr><td>Severity</td><td>{how}</td></tr>
        <tr><td>Affected</td><td><ul><li>from 3.5.0 before {end}</li><li>from 3.0.0 before 3.0.99</li></ul></td></tr>"""
                                  for n, (how, end) in enumerate([("High", "3.5.3")] * 16 + [("High", "3.5.12"), ("Low", "3.5.12")])) + "</table>"
    SQLITE = "<table>" + "".join(f"<tr><td><a>CVE-2026-{2000 + n}</a> CVE-2026-{3000 + n}<td>{end} (2026-01-01)<td>A word</tr>"
                                 for n, end in enumerate(["3.50.2"] * 15 + ["3.99.0"])) + "</table>"

    def ask(self, url, body=None):
        if url == known_weaknesses.OSV:
            self.asked = json.loads(body)["queries"]
            return json.dumps({"results": [{"vulns": [{"id": "GHSA-x"}, {"id": "PYSEC-x"}]} if one["package"]["name"] == "pillow" else {}
                                           for one in self.asked]}).encode()
        if url.startswith("https://api.osv.dev/v1/vulns/"):
            return json.dumps({"aliases": ["CVE-2026-9", *({"GHSA-x", "PYSEC-x"} - {url.rsplit("/", 1)[1]})], "summary": "A word"}).encode()
        return {known_weaknesses.PAGES["OpenSSL"]: self.OPENSSL, known_weaknesses.PAGES["SQLite"]: self.SQLITE}[url].encode()

    def run_with(self, accepted: list[str]) -> tuple[int, str]:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "accepted.json"
            path.write_text(json.dumps({"accepted": [{"id": one, "reason": "A reason."} for one in accepted]}), encoding="utf-8")
            told = io.StringIO()
            with mock.patch.object(known_weaknesses, "ACCEPTED", path), mock.patch.object(known_weaknesses, "fetch", self.ask), \
                    mock.patch.object(known_weaknesses.weaknesses, "__defaults__", (self.ask,)), contextlib.redirect_stdout(told):
                return known_weaknesses.main(), told.getvalue()

    def test_every_part_is_asked_about_and_an_open_weakness_stops_a_release(self):
        code, told = self.run_with([])
        self.assertEqual(code, 1)
        self.assertEqual(told.count("::error::"), 3, told)        # Pillow once, OpenSSL once, SQLite once with two names
        for said in ("CVE-2026-9", "CVE-2026-1016", "CVE-2026-2015", "low: OpenSSL"):
            self.assertIn(said, told)
        self.assertNotIn("CVE-2026-1001", told, "repaired long ago")
        locked = {one["package"]["name"]: one["version"] for one in self.asked}
        self.assertGreater(len(locked), 35)
        self.assertTrue(all(set(one) == {"package", "version"} for one in self.asked), "names and versions, nothing else")

    def test_a_reason_lets_it_pass_and_an_old_reason_is_named(self):
        code, told = self.run_with(["CVE-2026-9", "CVE-2026-1016", "CVE-2026-2015", "CVE-2020-1111"])
        self.assertEqual(code, 0, told)
        self.assertIn("::warning::CVE-2020-1111", told)

    def test_a_list_that_looks_different_stops_everything(self):
        self.SQLITE = "<p>We have a new page.</p>"
        with self.assertRaises(SystemExit) as caught:
            self.run_with([])
        self.assertIn("looks different", str(caught.exception))

    def test_what_is_accepted_has_a_reason_that_holds(self):
        for one in json.loads(known_weaknesses.ACCEPTED.read_text(encoding="utf-8"))["accepted"]:
            self.assertGreater(len(one["reason"]), 40)
        self.assertEqual([path.name for path in ROOT.glob("*.py") if "ImageMath" in path.read_text(encoding="utf-8")], [])

    def test_it_is_asked_before_anything_is_built(self):
        text = (ROOT / ".github" / "actions" / "build-release" / "action.yml").read_text(encoding="utf-8")
        self.assertLess(text.index("tools/known_weaknesses.py"), text.index("flet build windows"))


class PageTests(unittest.TestCase):
    META = {"file": "StatisticalResearchAssistant-1.0.0-preview.9-Setup.exe", "size": 103_338_578, "sha256": "a" * 64, "signed": False}

    def page(self, **more) -> str:
        return release_page.page(version="1.0.0-preview.9", channel="preview", meta={**self.META, **more}, commit="b" * 40, run="77")

    def test_it_says_what_the_register_says(self):
        text, data = self.page(), product_facts.registry()
        for one in data["capabilities"]:
            if one["status"] in ("experimental", "planned"):
                self.assertIn(one["title"], text)
        self.assertIn("Nothing in it is independently validated", text)
        for one in data["not_verified"]:
            self.assertIn(one["text"], text)

    def test_an_unsigned_preview_is_called_that(self):
        text = self.page()
        for said in ("SAYVIQ 1.0.0-preview.9", "Not a stable release", "not signed", "SmartScreen", "a" * 64, "98.6 MiB", "MIT",
                     "ocr-engine-sources", "invented", "%LOCALAPPDATA%\\StatisticalResearchAssistant", "b" * 40):
            self.assertIn(said, text)
        self.assertNotIn("not signed", self.page(signed=True, publisher="APEFO LTD"))
        self.assertNotRegex(text, r"(?i)production|approved by|certified|guarantee")

    def test_the_draft_of_the_notes_says_the_same_in_three_languages(self):
        notes = json.loads((ROOT / "release-notes" / "unreleased.json").read_text(encoding="utf-8"))
        for part in ("changelog", "known_limitations"):
            self.assertEqual(sorted(notes[part]), ["en", "lv", "ru"])
            for language, text in notes[part].items():
                self.assertGreater(len(text), 200, (part, language))
        for language, words in (("en", "No independent"), ("lv", "neatkarīg"), ("ru", "независим")):
            self.assertIn(words.lower(), notes["known_limitations"][language].lower())


class PreparedTests(unittest.TestCase):
    """The version that is prepared for the owner: its notes are there when the
    draft is made, and the page of changes says the same."""

    def test_the_notes_of_the_prepared_version_are_the_draft(self):
        changes = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        for version in re.findall(r"(?m)^## (\S+) \(prepared, not published\)$", changes):
            self.assertEqual(app_identity.parse_version(version).prerelease[0], "preview")
            notes = [json.loads((ROOT / "release-notes" / f"{name}.json").read_text(encoding="utf-8")) for name in (version, "unreleased")]
            self.assertEqual(notes[0], notes[1], f"release-notes/{version}.json is the draft of unreleased.json")
            # Higher than every installer that was handed out for testing, or nobody who tried one is offered it.
            self.assertGreaterEqual(int(version.rsplit(".", 1)[1]), 300)

    def test_the_root_folder_brings_nothing_into_the_program(self):
        """The public pages of the repository are not read by the program."""
        left_out = re.search(r"(?s)\nexclude = \[(.*?)\]", (ROOT / "pyproject.toml").read_text(encoding="utf-8"))[1]
        for path in ROOT.glob("*.md"):
            self.assertIn(f'"{path.name}"', left_out)


class RehearsalTests(unittest.TestCase):
    def setUp(self):
        self.text = (WORKFLOWS / "release.yml").read_text(encoding="utf-8")
        jobs = re.split(r"(?m)^  ([a-z-]+):\n", self.text[self.text.index("\njobs:\n") + 7:])
        self.jobs = dict(zip(jobs[1::2], jobs[2::2]))

    def test_only_the_owners_start_can_write_a_release(self):
        self.assertEqual(sorted(self.jobs), ["draft", "preview-channel", "rehearsal"])
        self.assertRegex(self.text, r"(?m)^permissions:\n  contents: read\n")
        self.assertIn("if: github.event_name == 'workflow_dispatch'", self.jobs["draft"])
        self.assertIn("if: github.event_name == 'pull_request'", self.jobs["rehearsal"])
        self.assertNotIn("contents: write", self.jobs["rehearsal"])
        self.assertNotIn("secrets.", self.jobs["rehearsal"])
        self.assertNotIn("gh release", self.jobs["rehearsal"])
        for name in ("draft", "preview-channel"):
            self.assertIn("contents: write", self.jobs[name])

    def test_a_release_is_a_draft_and_comes_from_main(self):
        self.assertIn('"--draft"', self.jobs["draft"])
        self.assertIn("refs/heads/main", self.jobs["draft"])

    def test_both_do_the_same_steps(self):
        for name in ("draft", "rehearsal"):
            self.assertIn("uses: ./.github/actions/build-release", self.jobs[name])


def checks_of(workflow: Path) -> set[str]:
    """The names of a workflow's checks as GitHub shows them: "build (a)"."""
    text = workflow.read_text(encoding="utf-8")
    parts = re.split(r"(?m)^  ([a-z][\w-]*):\n", text[text.index("\njobs:\n") + 7:])
    names = set()
    for name, body in zip(parts[1::2], parts[2::2]):
        legs = re.search(r"(?m)^      matrix:\n        \w+: \[(.*)\]\n", body)
        names |= {f"{name} ({leg.strip()})" for leg in legs[1].split(",")} if legs else {name}
    return names


class GateTests(unittest.TestCase):
    """A draft is made from a commit on main whose own checks have passed. On
    2026-12-31 only the tests of Python ran there: nobody would have walked
    through the packaged program, and the rule would not have noticed."""

    PASSED = [(name, "completed", "success") for name in release_checks.NEEDED]

    def test_every_check_is_needed_or_the_reason_is_written_down(self):
        everything = set().union(*(checks_of(workflow) for workflow in WORKFLOWS.glob("*.yml")))
        self.assertIn("build (a)", everything)
        self.assertEqual(set(release_checks.NEEDED) | set(release_checks.NOT_NEEDED), everything)
        self.assertEqual(set(release_checks.NEEDED) & set(release_checks.NOT_NEEDED), set())
        for reason in release_checks.NOT_NEEDED.values():
            self.assertGreater(len(reason), 20)

    def test_every_needed_check_runs_on_main_whatever_a_merge_changed(self):
        for workflow in sorted(WORKFLOWS.glob("*.yml")):
            if checks_of(workflow) & set(release_checks.NEEDED):
                on = re.split(r"(?m)^(?=\S)", workflow.read_text(encoding="utf-8").split("\non:\n")[1])[0]
                push = re.search(r"(?m)^  push:\n((?:    .*\n)+)", on)
                self.assertIsNotNone(push, f"{workflow.name} does not run on main")
                self.assertEqual(push[1].strip(), "branches: [main]", workflow.name)

    def test_the_rule_for_main_asks_for_checks_that_every_pull_request_has(self):
        """A check that does not start for a change of some files would keep
        its pull request waiting for ever. And one person has to be able to
        work here: nobody else has to approve anything."""
        rule = json.loads((ROOT / ".github" / "rulesets" / "main.json").read_text(encoding="utf-8"))
        rules = {one["type"]: one.get("parameters", {}) for one in rule["rules"]}
        self.assertEqual(rule["conditions"]["ref_name"]["include"], ["~DEFAULT_BRANCH"])
        self.assertLessEqual({"deletion", "non_fast_forward", "pull_request"}, set(rules))
        self.assertEqual(rules["pull_request"]["required_approving_review_count"], 0)
        self.assertEqual([one["bypass_mode"] for one in rule["bypass_actors"]], ["pull_request"])
        always = set()
        for workflow in WORKFLOWS.glob("*.yml"):
            on = re.split(r"(?m)^(?=\S)", workflow.read_text(encoding="utf-8").split("\non:\n")[1])[0]
            if re.search(r"(?m)^  pull_request:\n(?!    paths:)|^  pull_request:\Z", on):
                always |= checks_of(workflow)
        wanted = {one["context"] for one in rules["required_status_checks"]["required_status_checks"]}
        self.assertIn("unittest", wanted)
        self.assertLessEqual(wanted, always & set(release_checks.NEEDED))

    def test_all_passed_lets_a_draft_begin(self):
        self.assertEqual(release_checks.problems(self.PASSED), [])
        self.assertEqual(release_checks.problems(self.PASSED + [("packaging-ab", "completed", "failure"), ("draft", "in_progress", "")]), [])

    def test_a_missing_a_failed_and_a_running_check_stop_it(self):
        without = [row for row in self.PASSED if row[0] != "gui-journeys"]
        for more, said in (([], "has not run"), ([("gui-journeys", "in_progress", "")], "in_progress"),
                           ([("gui-journeys", "completed", "failure")], "failure"),
                           ([("gui-journeys", "completed", "skipped")], "skipped"),
                           ([("gui-journeys", "completed", "success"), ("gui-journeys", "completed", "failure")], "failure")):
            with self.subTest(said=said, rows=len(more)):
                found = release_checks.problems(without + more)
                self.assertEqual(len(found), 1, found)
                self.assertIn("gui-journeys", found[0])
                self.assertIn(said, found[0])
        self.assertEqual(len(release_checks.problems([])), len(release_checks.NEEDED))

    def test_the_draft_asks_before_it_builds(self):
        text = (WORKFLOWS / "release.yml").read_text(encoding="utf-8").split("\n  draft:\n")[1]
        self.assertLess(text.index("refs/heads/main"), text.index("tools/release_checks.py"))
        self.assertLess(text.index("tools/release_checks.py"), text.index("build-release"))
        self.assertIn("checks: read", text)


if __name__ == "__main__":
    unittest.main()
