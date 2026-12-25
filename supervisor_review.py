"""Supervisor review of a project package (SAI Phase 5, decision D5).

A supervisor opens a student's ``.sra`` package for review. The package is
only read: it is validated as an import validates it (every file against
the SHA-256 in its manifest), and its project is read from a temporary copy
that is deleted afterwards. The package stays byte-for-byte unchanged, and
nothing is added to the supervisor's projects.

Comments are kept in a separate file next to the package,
``<name>.sra-review.json``. Each comment names what it was written for: the
package's SHA-256, the project id, and what it is about (the project, a
hypothesis by its id, or a result by its run id). When the review is opened
again, the package's SHA-256 is computed anew and compared:

* the same: the package is *verified unchanged since the comment was
  written*;
* another: the comment was written for another version of the package.

A SHA-256 shows that content differs. It does not prove who made a file, or
that nobody changed the package and the review file together: neither file
is signed, and the program never calls them tamper-proof.

The program only adds to a review file. A comment is never edited or
removed, and a review file the program cannot use (damaged, of another
project, or written by a newer version) is never overwritten.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import tempfile
import uuid

import app_identity
import project_store as ps

REVIEW_FORMAT = "sai-review"
REVIEW_VERSION = 1
REVIEW_SUFFIX = "-review.json"          # study.sra → study.sra-review.json
ANCHORS = ("project", "hypothesis", "run")
MAX_COMMENT = 4000                      # characters of one comment
MAX_AUTHOR = 120
MAX_REVIEW_BYTES = 16 * 1024 ** 2
MAX_COMMENTS = 10_000


class ReviewError(Exception):
    """The review could not be read or written; no file was changed."""


class PackageChanged(ReviewError):
    """The package on disk is no longer the one opened for review."""


class ReviewLocked(ReviewError):
    """The review file is one the program leaves alone (see ``Review.state``)."""

    def __init__(self, review: "Review"):
        super().__init__(f"The review file {review.path.name} was left unchanged: "
                         f"{review.detail or review.state}.")
        self.review = review


def review_path(package: Path) -> Path:
    """The review file of a package: next to it, named after it."""
    package = Path(package)
    return package.with_name(package.name + REVIEW_SUFFIX)


# ------------------------------------------------------------- the package
@dataclass(frozen=True)
class ReviewHypothesis:
    id: str
    number: int                         # H1 = 1, in the order of the plan
    text: str


@dataclass(frozen=True)
class ReviewRun:
    id: str                             # the run id, which a comment names
    number: int                         # in the order calculated, from 1
    title: str
    created_at: str
    report: str
    hypothesis_id: str = ""             # the hypothesis it was calculated for
    stale: bool = False                 # its data changed after it was calculated
    names: tuple = ()                   # what the student called its variables and groups


@dataclass(frozen=True)
class Package:
    """What a review shows of a package, read once when it is opened."""

    path: Path
    sha256: str
    size: int
    project_id: str
    title: str
    exported_at: str
    question: str = ""
    hypotheses: tuple[ReviewHypothesis, ...] = ()
    runs: tuple[ReviewRun, ...] = ()

    def has(self, kind: str, target: str) -> bool:
        if kind == "project":
            return not target
        if kind == "hypothesis":
            return any(h.id == target for h in self.hypotheses)
        if kind == "run":
            return any(r.id == target for r in self.runs)
        return False


def read_package(path: Path) -> Package:
    """Open a package for review. Raises ``ReviewError`` for a file that is
    not a valid package; the file is never written."""
    path = Path(path)
    try:
        data = path.read_bytes()
    except OSError as error:
        raise ReviewError(f"{path.name} could not be read: {error}") from error
    try:
        entries = ps._read_package(path, data)
    except ps.ProjectError as error:
        raise ReviewError(str(error)) from error
    manifest = entries["manifest.json"]
    project_id = str(manifest["project"]["id"])
    with tempfile.TemporaryDirectory(prefix="sai-review-", ignore_cleanup_errors=True) as temp:
        root = Path(temp)
        folder = root / project_id
        folder.mkdir()
        (folder / ps.DB_NAME).write_bytes(entries[f"project/{ps.DB_NAME}"])
        try:
            ps.migrate(folder / ps.DB_NAME, root / ps.BACKUPS)    # the copy, never the package
            with ps.Project(ps.ProjectStore(root), folder, read_only=True) as project:
                info = project.info()
                questions = project.questions()
                saved = project.plan() or {}
                runs = project.runs()
                stale = {run.id: project.run_status(run).stale for run in runs}
        except Exception as error:      # a newer format, or a database that cannot be read
            raise ReviewError(f"{path.name} could not be read: {error}") from error
    from research_report import names_in

    plan = saved.get("plan") or {}
    hypotheses = tuple(
        ReviewHypothesis(str(h.get("id") or ""), number, str(h.get("text") or ""))
        for number, h in enumerate(plan.get("hypotheses") or [], start=1))
    return Package(
        path=path, sha256=ps.sha256_bytes(data), size=len(data), project_id=project_id,
        title=info.title, exported_at=str(manifest.get("exported_at") or ""),
        question=questions[0]["text"] if questions else "",
        hypotheses=hypotheses,
        runs=tuple(ReviewRun(run.id, number, run.title, run.created_at, run.report,
                             str((run.hypothesis or {}).get("id") or ""), stale[run.id],
                             names_in([run]))
                   for number, run in enumerate(runs, start=1)))


# -------------------------------------------------------------- the review
@dataclass(frozen=True)
class Comment:
    id: str
    at: str                             # UTC, ISO 8601
    author: str
    kind: str                           # "project" | "hypothesis" | "run"
    target: str                         # the hypothesis or run id ("" for the project)
    label: str                          # what it was about, as named when written
    text: str
    package_sha256: str                 # the package it was written for

    def verified(self, package: Package) -> bool:
        """The package is the one the comment was written for (same SHA-256)."""
        return self.package_sha256 == package.sha256


@dataclass(frozen=True)
class Review:
    """The review file of a package, as read now.

    ``state``: "none" (no review file yet), "ready", or a reason the file is
    left alone: "unreadable", "newer" (a later version wrote it) or
    "other_project" (it names another project). Only "none" and "ready"
    accept a comment."""

    path: Path
    state: str
    comments: tuple[Comment, ...] = ()
    detail: str = ""
    document: dict | None = None        # the file's content, kept as read

    @property
    def writable(self) -> bool:
        return self.state in ("none", "ready")

    def unchanged(self, package: Package) -> bool:
        """Every comment was written for this package: it is verified
        unchanged since the review was written (False with no comments)."""
        return bool(self.comments) and all(c.verified(package) for c in self.comments)

    def about(self, kind: str, target: str = "") -> tuple[Comment, ...]:
        return tuple(c for c in self.comments if c.kind == kind and c.target == target)


def _comment(raw: dict) -> Comment:
    if not isinstance(raw, dict):
        raise ValueError("a comment is a set of named values")
    kind = str(raw.get("anchor", {}).get("kind") or "")
    if kind not in ANCHORS:
        raise ValueError(f"unknown comment target {kind!r}")
    return Comment(id=str(raw["id"]), at=str(raw["at"]), author=str(raw.get("author") or ""),
                   kind=kind, target=str(raw["anchor"].get("id") or ""),
                   label=str(raw["anchor"].get("label") or ""), text=str(raw["text"]),
                   package_sha256=str(raw["package_sha256"]))


def load_review(package: Package) -> Review:
    """Read the review file next to the package; never raises for its
    content (the state says what is wrong) and never writes."""
    path = review_path(package.path)
    if not path.exists():
        return Review(path, "none")
    try:
        if path.stat().st_size > MAX_REVIEW_BYTES:
            return Review(path, "unreadable", detail="the review file is too large")
        document = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(document, dict) or document.get("format") != REVIEW_FORMAT:
            return Review(path, "unreadable",
                          detail=f"it is not a {app_identity.PRODUCT} review file")
        if int(document.get("format_version", 0)) > REVIEW_VERSION:
            return Review(path, "newer", detail="it was written by a newer version")
        raw = document.get("comments")
        if not isinstance(raw, list):
            return Review(path, "unreadable", detail="it lists no comments")
        comments = tuple(_comment(item) for item in raw)
        project = str((document.get("package") or {}).get("project_id") or "")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return Review(path, "unreadable", detail=str(error))
    if project != package.project_id:
        return Review(path, "other_project", comments, detail=project, document=document)
    return Review(path, "ready", comments, document=document)


def add_comment(package: Package, *, author: str, text: str, kind: str = "project",
                target: str = "", label: str = "") -> Review:
    """Add one comment to the package's review file and return the review
    as written. Nothing else in the file changes; the package is only read
    (to check that it is still the one opened)."""
    author, text = " ".join(str(author or "").split()), str(text or "").strip()
    if not author:
        raise ReviewError("Write your name: it is saved with the comment.")
    if not text:
        raise ReviewError("The comment is empty.")
    if len(text) > MAX_COMMENT:
        raise ReviewError(f"A comment holds at most {MAX_COMMENT} characters.")
    if len(author) > MAX_AUTHOR:
        raise ReviewError(f"A name holds at most {MAX_AUTHOR} characters.")
    if kind not in ANCHORS or not package.has(kind, target):
        raise ReviewError("The comment is about something that is not in this package.")
    try:
        current = ps.sha256_file(package.path)
    except OSError as error:
        raise ReviewError(f"{package.path.name} could not be read: {error}") from error
    if current != package.sha256:
        raise PackageChanged("The package changed after it was opened. Open it again to "
                             "review the version that is there now.")
    review = load_review(package)        # read again now: the file is only added to
    if not review.writable:
        raise ReviewLocked(review)
    if len(review.comments) >= MAX_COMMENTS:
        raise ReviewError("The review file holds as many comments as this version keeps.")
    document = review.document or {
        "format": REVIEW_FORMAT, "format_version": REVIEW_VERSION,
        "package": {"name": package.path.name, "sha256": package.sha256,
                    "size": package.size, "project_id": package.project_id,
                    "title": package.title, "exported_at": package.exported_at},
        "comments": [],
    }
    document["comments"] = list(document.get("comments") or []) + [{
        "id": uuid.uuid4().hex, "at": ps.now(), "author": author,
        "anchor": {"kind": kind, "id": target, "label": label[:200]},
        "text": text, "package_sha256": package.sha256,
    }]
    data = (json.dumps(document, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    try:
        ps._atomic_write(review.path, data)
    except OSError as error:
        raise ReviewError(f"The review file could not be saved: {error}") from error
    return load_review(package)
