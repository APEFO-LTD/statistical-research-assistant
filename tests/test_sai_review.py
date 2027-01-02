"""SAI Phase 5: supervisor review of a project package (D5, D19).

The package is only read and stays byte-for-byte unchanged; comments are
added to ``<package>.sra-review.json`` next to it, each naming the
package's SHA-256, the project and what it is about. A review file the
program cannot use is never overwritten. Fictional data only."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from types import SimpleNamespace  # noqa: E402

import flet as ft  # noqa: E402

import project_store as ps  # noqa: E402
import supervisor_review as sr  # noqa: E402
from test_sai_phase3 import run_groups  # noqa: E402
from test_sai_phase5 import planned_workspace  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_text import T  # noqa: E402


def student_package(test: unittest.TestCase):
    """A fictional student's project with H1 and one result, exported as a
    package into a folder of its own. Returns (workspace, package, hypothesis
    id, run id)."""
    ws, hypothesis = planned_workspace(test)
    ws.app.pages["analyze"].create_for_hypothesis(hypothesis)
    entry = run_groups(ws)
    folder = Path(tempfile.mkdtemp(prefix="sai-review-test-"))
    test.addCleanup(shutil.rmtree, folder, ignore_errors=True)
    project_id = ws.app.projects.info().id
    package = ws.app.projects.export(project_id, folder / "Fictional study.sra", None)
    return ws, Path(package), hypothesis, entry.record_id


def comment_all(package: sr.Package, hypothesis: str, run_id: str) -> sr.Review:
    sr.add_comment(package, author="Dr. Fictional", text="Clear question.", label="The project")
    sr.add_comment(package, author="Dr. Fictional", text="State the expected direction.",
                   kind="hypothesis", target=hypothesis, label="H1")
    return sr.add_comment(package, author="Dr. Fictional", text="Report the effect size.",
                          kind="run", target=run_id, label="Result 1")


class PackageTests(unittest.TestCase):
    def test_the_package_is_read_and_never_written(self):
        ws, path, hypothesis, run_id = student_package(self)
        before = path.read_bytes()
        stamp = path.stat().st_mtime_ns
        projects = [info.id for info in ws.app.projects.projects()]
        package = sr.read_package(path)
        self.assertEqual(package.sha256, ps.sha256_bytes(before))
        self.assertEqual(package.title, "Fictional trace study")
        self.assertEqual([(h.number, h.id) for h in package.hypotheses], [(1, hypothesis)])
        self.assertEqual([(r.number, r.id, r.hypothesis_id) for r in package.runs],
                         [(1, run_id, hypothesis)])
        self.assertEqual(package.runs[0].title, ws.app.session.results[0].title)
        self.assertTrue(package.runs[0].report)
        comment_all(package, hypothesis, run_id)
        self.assertEqual(path.read_bytes(), before, "the package stays byte-for-byte unchanged")
        self.assertEqual(path.stat().st_mtime_ns, stamp)
        self.assertEqual([info.id for info in ws.app.projects.projects()], projects,
                         "a review adds no project")
        self.assertEqual(sorted(p.name for p in path.parent.iterdir()),
                         ["Fictional study.sra", "Fictional study.sra-review.json"])

    def test_a_damaged_package_is_refused(self):
        _, path, _, _ = student_package(self)
        data = bytearray(path.read_bytes())
        broken = path.with_name("broken.sra")
        with zipfile.ZipFile(path) as archive:
            name = next(n for n in archive.namelist() if n.endswith(".sqlite3"))
            with zipfile.ZipFile(broken, "w") as copy:
                for item in archive.infolist():
                    content = archive.read(item.filename)
                    if item.filename == name:
                        content = content[:-1] + bytes([content[-1] ^ 1])
                    copy.writestr(item, content)
        with self.assertRaisesRegex(sr.ReviewError, "Checksum mismatch"):
            sr.read_package(broken)
        text = path.with_name("notes.sra")
        text.write_text("not a package", encoding="utf-8")
        with self.assertRaises(sr.ReviewError):
            sr.read_package(text)
        self.assertEqual(path.read_bytes(), bytes(data))
        self.assertFalse(sr.review_path(broken).exists())


class ReviewFileTests(unittest.TestCase):
    def test_each_comment_names_what_it_was_written_for(self):
        _, path, hypothesis, run_id = student_package(self)
        package = sr.read_package(path)
        review = comment_all(package, hypothesis, run_id)
        self.assertEqual(review.path, path.with_name("Fictional study.sra-review.json"))
        document = json.loads(review.path.read_text(encoding="utf-8"))
        self.assertEqual((document["format"], document["format_version"]), ("sai-review", 1))
        self.assertEqual(document["package"]["sha256"], package.sha256)
        self.assertEqual(document["package"]["project_id"], package.project_id)
        self.assertEqual([(c["anchor"]["kind"], c["anchor"]["id"], c["package_sha256"])
                          for c in document["comments"]],
                         [("project", "", package.sha256), ("hypothesis", hypothesis, package.sha256),
                          ("run", run_id, package.sha256)])
        self.assertEqual({c["author"] for c in document["comments"]}, {"Dr. Fictional"})
        self.assertEqual([c.text for c in review.about("run", run_id)], ["Report the effect size."])
        self.assertTrue(review.unchanged(package))

    def test_another_version_of_the_package_is_named_and_earlier_comments_kept(self):
        ws, path, hypothesis, run_id = student_package(self)
        comment_all(sr.read_package(path), hypothesis, run_id)
        written = json.loads(sr.review_path(path).read_text(encoding="utf-8"))["comments"]
        ws.app.projects.project.set_note(run_id, "A fictional note added later.")
        ws.app.projects.export(ws.app.projects.info().id, path, None)
        package = sr.read_package(path)
        review = sr.load_review(package)
        self.assertEqual(review.state, "ready")
        self.assertFalse(review.unchanged(package), "the package is not the one reviewed")
        self.assertFalse(any(c.verified(package) for c in review.comments))
        review = sr.add_comment(package, author="Dr. Fictional", text="Seen the new version.")
        comments = json.loads(review.path.read_text(encoding="utf-8"))["comments"]
        self.assertEqual(comments[:3], written, "earlier comments are kept as written")
        self.assertEqual(comments[3]["package_sha256"], package.sha256)
        self.assertEqual([c.verified(package) for c in review.comments],
                         [False, False, False, True])

    def test_a_package_changed_after_opening_takes_no_comment(self):
        ws, path, _, run_id = student_package(self)
        package = sr.read_package(path)
        ws.app.projects.project.set_note(run_id, "Changed while the review was open.")
        ws.app.projects.export(ws.app.projects.info().id, path, None)
        with self.assertRaises(sr.PackageChanged):
            sr.add_comment(package, author="Dr. Fictional", text="Too late.")
        self.assertFalse(sr.review_path(path).exists())

    def test_a_review_file_the_program_cannot_use_is_never_overwritten(self):
        _, path, _, _ = student_package(self)
        package = sr.read_package(path)
        target = sr.review_path(path)
        other = {"format": "sai-review", "format_version": 1,
                 "package": {"project_id": "another-project"}, "comments": []}
        newer = {"format": "sai-review", "format_version": 2,
                 "package": {"project_id": package.project_id}, "comments": []}
        for content, state in (("{damaged", "unreadable"),
                               (json.dumps({"format": "something else"}), "unreadable"),
                               (json.dumps(other), "other_project"),
                               (json.dumps(newer), "newer")):
            target.write_text(content, encoding="utf-8")
            self.assertEqual(sr.load_review(package).state, state, content)
            with self.assertRaises(sr.ReviewLocked):
                sr.add_comment(package, author="Dr. Fictional", text="Not saved.")
            self.assertEqual(target.read_text(encoding="utf-8"), content)

    def test_a_comment_needs_its_author_its_text_and_a_target_in_the_package(self):
        _, path, _, _ = student_package(self)
        package = sr.read_package(path)
        for kwargs in ({"author": " ", "text": "x"}, {"author": "Dr. Fictional", "text": " "},
                       {"author": "Dr. Fictional", "text": "x", "kind": "run", "target": "nope"},
                       {"author": "Dr. Fictional", "text": "x", "kind": "hypothesis",
                        "target": "000000000000"},
                       {"author": "Dr. Fictional", "text": "x" * (sr.MAX_COMMENT + 1)}):
            with self.assertRaises(sr.ReviewError, msg=str(kwargs)):
                sr.add_comment(package, **kwargs)
        self.assertFalse(sr.review_path(path).exists())



class ReviewPageTests(unittest.TestCase):
    """The supervisor's side: another person, with a data folder of their own."""

    def supervisor(self, language: str = "en") -> Workspace:
        ws = Workspace(language=language)
        self.addCleanup(ws.close)
        return ws

    def open(self, ws: Workspace, package: Path) -> bool:
        return ws.run(ws.app.pages["review"].open_files(
            [SimpleNamespace(path=str(package), name=package.name)]))

    def notice(self, ws: Workspace, data: str) -> str:
        return " ".join(c.value for c in ws.controls(ws.find(data)) if isinstance(c, ft.Text))

    def test_home_offers_a_review_that_reads_the_package(self):
        _, path, _, _ = student_package(self)
        ws = self.supervisor()
        ws.find("project-review-package")
        self.assertIsInstance(ws.app.pages["review"].open_action, ft.PickFiles)
        self.assertTrue(self.open(ws, path))
        self.assertEqual(ws.app.route, "review")
        self.assertEqual(ws.app.area, "home")
        texts = ws.texts()
        self.assertIn("Fictional trace study", texts)
        self.assertIn("H1: Group A reports more stress than group B (fictional).", texts)
        self.assertIn(f"Result 1: {sr.read_package(path).runs[0].title}", texts)
        self.assertIn("Tests H1", texts)
        self.assertEqual(self.notice(ws, "review-state"),
                         "No comments yet. They will be saved in Fictional study.sra-review.json;"
                         " the package is not changed.")
        self.assertEqual([ws.find(f"review-{t}-note").label for t in ("project", "h1", "r1")],
                         ["Comment on the project", "Comment on H1", "Comment on result 1"],
                         "each comment field names what it is about")
        self.assertEqual(ws.app.projects.projects(), [], "the package is not added as a project")

    def test_comments_are_added_and_the_package_stays_unchanged(self):
        _, path, _, _ = student_package(self)
        before = path.read_bytes()
        ws = self.supervisor()
        self.open(ws, path)
        ws.type("review-author", "Dr. Fictional")
        for target, text in (("review-project", "Clear question."),
                             ("review-h1", "State the expected direction."),
                             ("review-r1", "Report the effect size.")):
            ws.type(f"{target}-note", text)
            ws.click(f"{target}-add")
            self.assertEqual(ws.find(f"{target}-note").value, "", "the field is emptied")
        self.assertEqual(self.notice(ws, "review-feedback"),
                         "Comment saved in Fictional study.sra-review.json. "
                         "The package was not changed.")
        self.assertEqual(ws.app.status_text.value, self.notice(ws, "review-feedback"),
                         "the status line says it too, next to the button far below")
        self.assertEqual(self.notice(ws, "review-state"), T["review.verified"][0])
        self.assertIn("Verified unchanged since the review was written", T["review.verified"][0])
        result = ws.find("review-r1")
        texts = [c.value for c in ws.controls(result) if isinstance(c, ft.Text)]
        self.assertIn("Report the effect size.", texts)
        self.assertIn("This version", texts)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(len(sr.load_review(sr.read_package(path)).comments), 3)

    def test_the_name_and_the_comment_are_asked_for(self):
        _, path, _, _ = student_package(self)
        ws = self.supervisor()
        self.open(ws, path)
        ws.type("review-project-note", "Clear question.")
        ws.click("review-project-add")
        self.assertEqual(self.notice(ws, "review-feedback"), T["review.author_needed"][0])
        ws.type("review-author", "Dr. Fictional")
        ws.type("review-h1-note", "   ")
        ws.click("review-h1-add")
        self.assertEqual(self.notice(ws, "review-feedback"), T["review.comment_empty"][0])
        self.assertEqual(ws.find("review-project-note").value, "Clear question.",
                         "what was typed is kept")
        self.assertFalse(sr.review_path(path).exists())

    def test_a_new_version_of_the_package_is_named(self):
        student, path, _, run_id = student_package(self)
        ws = self.supervisor()
        self.open(ws, path)
        ws.type("review-author", "Dr. Fictional")
        ws.type("review-r1-note", "Report the effect size.")
        ws.click("review-r1-add")
        student.app.projects.project.set_note(run_id, "A fictional note added later.")
        student.app.projects.export(student.app.projects.info().id, path, None)
        ws.type("review-r1-note", "Too late.")
        ws.click("review-r1-add")
        self.assertEqual(self.notice(ws, "review-feedback"), T["review.changed"][0])
        self.open(ws, path)
        self.assertEqual(self.notice(ws, "review-state"), T["review.other_version"][0].format(
            count=1))
        texts = [c.value for c in ws.controls(ws.find("review-r1")) if isinstance(c, ft.Text)]
        self.assertIn("Another version", texts)
        self.assertEqual(ws.find("review-author").value, "Dr. Fictional",
                         "the name is kept for the next comment")

    def test_a_review_file_of_another_project_is_left_alone(self):
        _, path, _, _ = student_package(self)
        other = json.dumps({"format": "sai-review", "format_version": 1,
                            "package": {"project_id": "another-project"},
                            "comments": [{"id": "1" * 32, "at": "2026-12-01T10:00:00+00:00",
                                          "author": "Someone", "anchor": {"kind": "project"},
                                          "text": "About another project.",
                                          "package_sha256": "0" * 64}]})
        sr.review_path(path).write_text(other, encoding="utf-8")
        ws = self.supervisor()
        self.open(ws, path)
        self.assertEqual(self.notice(ws, "review-state"), T["review.state.other_project"][0].format(
            name="Fictional study.sra-review.json"))
        self.assertEqual(ws.find_all("review-author"), [])
        self.assertEqual(ws.find_all("review-project-add"), [])
        self.assertNotIn("About another project.", ws.texts())
        self.assertEqual(sr.review_path(path).read_text(encoding="utf-8"), other)

    def test_a_browser_file_without_a_path_is_not_reviewed(self):
        ws = self.supervisor()
        self.assertFalse(ws.run(ws.app.pages["review"].open_files(
            [SimpleNamespace(path=None, name="study.sra", bytes=b"PK")])))
        self.assertEqual(ws.app.route, "review")
        self.assertEqual(self.notice(ws, "review-feedback"), T["review.desktop_only"][0])

    def test_a_damaged_package_is_named_and_nothing_is_written(self):
        folder = Path(tempfile.mkdtemp(prefix="sai-review-test-"))
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        broken = folder / "broken.sra"
        broken.write_bytes(b"not a package")
        ws = self.supervisor()
        self.assertFalse(self.open(ws, broken))
        self.assertTrue(self.notice(ws, "review-feedback").startswith(
            "The package could not be opened for review:"))
        self.assertEqual(sorted(p.name for p in folder.iterdir()), ["broken.sra"])

    def test_the_palette_opens_the_review_and_the_page_is_translated(self):
        ws = self.supervisor()
        ws.key("K", ctrl=True)
        ws.type("palette-field", "supervisor")
        # The page first; the Handbook's article on the same matter follows it (D29).
        self.assertEqual([c.data for c in ws.find_all("palette-item-")],
                         ["palette-item-page-review", "palette-item-handbook-reproducibility"])
        ws.click("palette-item-page-review")
        self.assertEqual(ws.app.route, "review")
        for language, index in (("lv", 1), ("ru", 2)):
            other = self.supervisor(language)
            other.app.navigate("review")
            self.assertIn(T["nav.review"][index], other.texts())
            self.assertIn(T["review.body"][index], other.texts())

    def test_no_text_calls_the_review_tamper_proof(self):
        for key, values in T.items():
            if key.startswith("review.") or key == "nav.review":
                for value in values:
                    self.assertNotIn("tamper", value.lower(), key)
                    self.assertNotIn("guarantee", value.lower(), key)


if __name__ == "__main__":
    unittest.main()
