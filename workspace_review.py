"""Supervisor review (SAI Phase 5, decisions D5 and D19).

A supervisor opens a student's project package (``.sra``) and writes
comments on the project, its hypotheses and its results. The package is
only read (``supervisor_review``): it stays byte-for-byte unchanged, nothing
is added to the supervisor's projects, and the comments are kept in
``<package>.sra-review.json`` next to it, the file the supervisor sends
back. A comment is never edited or removed by the program.

The page says whether the package is the one the comments were written
for ("verified unchanged since the review was written", by SHA-256), and
that a SHA-256 shows only whether content differs: neither file is signed,
and nothing here is called tamper-proof.
"""

from __future__ import annotations

import asyncio
from datetime import datetime
from pathlib import Path

import flet as ft

from number_style import NumberStyle, usual
from result_language import Wording
import supervisor_review as sr
import workspace_components as wc
import workspace_handbook
import workspace_tokens as tk


def _when(stamp: str) -> str:
    """A stored UTC time as local time, to the minute ("" when unreadable)."""
    try:
        return f"{datetime.fromisoformat(stamp).astimezone():%Y-%m-%d %H:%M}"
    except (TypeError, ValueError):
        return stamp


def _size(size: int) -> str:
    return f"{size / 1024 ** 2:.1f} MB" if size >= 1024 ** 2 else f"{max(size, 1) / 1024:.0f} KB"


class ReviewPage:
    """The review of one package; opened from Home or the command palette."""

    def __init__(self, app):
        self.app = app
        self.package: sr.Package | None = None
        self.review: sr.Review | None = None
        self.author = ""
        self.drafts: dict[str, str] = {}      # what is typed for each target, until added
        self.feedback: tuple[str, str] | None = None
        self.opened: set[str] = set()         # folded report texts the supervisor opened
        self._wordings: dict[tuple[str, str], Wording] = {}
        self.picker = ft.FilePicker(on_result=self._on_picked)
        app.page.services.append(self.picker)
        # A review is written next to the package: the desktop program's
        # dialog gives its path (a browser gives only its content).
        self.open_action = ft.PickFiles(
            self.picker, allow_multiple=False, file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["sra"])

    # ------------------------------------------------------------ opening
    async def _on_picked(self, e):
        await self.open_files(getattr(e, "files", None))

    async def open_files(self, files) -> bool:
        """Open the chosen package for review and show this page."""
        app = self.app
        if not files:
            return False
        path = getattr(files[0], "path", None)
        if not path:
            self.feedback = (app.t("review.desktop_only"), "warning")
            app.navigate("review")
            return False
        try:
            package = await asyncio.to_thread(sr.read_package, Path(path))
            review = await asyncio.to_thread(sr.load_review, package)
        except sr.ReviewError as error:
            self.feedback = (app.t("review.open_failed", error=error), "danger")
            app.navigate("review")
            return False
        self.package, self.review, self.drafts, self._wordings = package, review, {}, {}
        if not self.author and review.comments:
            self.author = review.comments[-1].author     # the name used last in this review
        self.feedback = None
        app.navigate("review")
        return True

    def _words(self, run: sr.ReviewRun) -> Wording:
        """The supervisor reads a result in their own language, whatever the
        student's was (docs D36). The package holds the engine's text."""
        language = self.app.ui.language
        return self._wordings.setdefault((run.id, language), Wording(
            language, NumberStyle(usual(language)).naming(*run.names)))

    # ------------------------------------------------------------- adding
    def _label(self, kind: str, target: str) -> str:
        ui, package = self.app.ui, self.package
        if kind == "hypothesis":
            number = next((h.number for h in package.hypotheses if h.id == target), 0)
            return f"H{number}"
        if kind == "run":
            run = next((r for r in package.runs if r.id == target), None)
            return ui.t("review.result", number=run.number,
                        title=self._words(run)(run.title)) if run else ""
        return ui.t("review.about_project")

    async def add(self, kind: str, target: str = "") -> bool:
        app, key = self.app, f"{kind}:{target}"
        text = (self.drafts.get(key) or "").strip()
        if not self.author.strip():
            self.feedback = (app.t("review.author_needed"), "warning")
        elif not text:
            self.feedback = (app.t("review.comment_empty"), "warning")
        else:
            try:
                self.review = await asyncio.to_thread(
                    sr.add_comment, self.package, author=self.author, text=text, kind=kind,
                    target=target, label=self._label(kind, target))
            except sr.PackageChanged:
                self.feedback = (app.t("review.changed"), "danger")
            except sr.ReviewError as error:
                self.feedback = (app.t("review.failed", error=error), "danger")
            else:
                self.drafts.pop(key, None)
                self.feedback = (app.t("review.added", name=self.review.path.name), "success")
        app.render()
        # Also in the status line: the button may be far below the notice.
        app.status(*self.feedback)
        return self.feedback[1] == "success"

    # --------------------------------------------------------------- view
    def build(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        controls: list[ft.Control] = [
            wc.page_header(ui, ui.t("nav.review"), ui.t("review.body"),
                           badge=workspace_handbook.link(app), actions=[
                wc.button(ui, ui.t("review.open"), action=self.open_action,
                          kind="secondary" if self.package else "primary",
                          icon=ft.Icons.FOLDER_OPEN_OUTLINED, data="review-open")]),
        ]
        if self.feedback:
            controls.append(wc.notice(ui, self.feedback[0], self.feedback[1],
                                      data="review-feedback"))
        if self.package is not None:
            controls += self._package()
        return app.constrained(ft.Column(controls, spacing=tk.SPACE_5,
                                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                               tk.READING_MAX_WIDTH + 200)

    def _package(self) -> list[ft.Control]:
        ui, package, review = self.app.ui, self.package, self.review
        name = review.path.name
        facts = [
            wc.labeled(ui, ui.t("review.file"), f"{package.path.name} · {_size(package.size)}"),
            wc.labeled(ui, ui.t("review.exported"), _when(package.exported_at)),
            wc.labeled(ui, "SHA-256", package.sha256),
            wc.labeled(ui, ui.t("review.saved_in"), name),
        ]
        if not review.writable:
            state = wc.notice(ui, ui.t(f"review.state.{review.state}", name=name,
                                       detail=review.detail), "danger", data="review-state")
        elif not review.comments:
            state = wc.notice(ui, ui.t("review.none", name=name), "info", data="review-state")
        elif review.unchanged(package):
            state = wc.notice(ui, ui.t("review.verified"), "success", data="review-state")
        else:
            other = sum(not c.verified(package) for c in review.comments)
            state = wc.notice(ui, ui.t("review.other_version", count=other), "warning",
                              data="review-state")
        cards = [wc.card(ui, [*facts, state, wc.caption(ui, ui.t("review.sha_note"))],
                         title=package.title, data="review-package")]
        if review.writable:
            field = wc.text_field(ui, ui.t("review.author"), self.author,
                                  hint=ui.t("review.author_hint"), data="review-author",
                                  on_change=lambda e: setattr(self, "author", e.control.value or ""))
            cards.append(wc.card(ui, [ft.Row([field], data="review-author-row")],
                                 data="review-author-card"))
        cards.append(self._section("project", "", "review-project", ui.t("review.about_project"), [
            wc.text(ui, ui.t("review.question", text=package.question) if package.question
                    else ui.t("review.no_question"), tk.TYPE_BODY, selectable=True)]))
        hypotheses = [self._target("hypothesis", h.id, f"review-h{h.number}",
                                   [wc.text(ui, f"H{h.number}: {h.text}", tk.TYPE_BODY,
                                            weight=ft.FontWeight.W_600, selectable=True)])
                      for h in package.hypotheses]
        cards.append(wc.card(ui, hypotheses or [wc.caption(ui, ui.t("review.no_hypotheses"))],
                             title=ui.t("review.hypotheses"), data="review-hypotheses"))
        cards.append(wc.card(ui, [self._run(run) for run in package.runs]
                             or [wc.caption(ui, ui.t("review.no_results"))],
                             title=ui.t("review.results"), data="review-results"))
        elsewhere = [c for c in review.comments if not package.has(c.kind, c.target)]
        if elsewhere and review.state == "ready":
            cards.append(wc.card(ui, [wc.caption(ui, ui.t("review.elsewhere_body")),
                                      *[self._comment(c) for c in elsewhere]],
                                 title=ui.t("review.elsewhere"), data="review-elsewhere"))
        return cards

    def _run(self, run: sr.ReviewRun) -> ft.Control:
        ui, words = self.app.ui, self._words(run)
        number = next((h.number for h in self.package.hypotheses if h.id == run.hypothesis_id), 0)
        chips = [wc.chip(ui, ui.t("review.calculated", date=_when(run.created_at)), "neutral",
                         icon=ft.Icons.SCHEDULE)]
        if number:
            chips.append(wc.chip(ui, ui.t("review.tests", h=number), "info"))
        if run.stale:
            chips.append(wc.chip(ui, ui.t("review.stale"), "warning", icon=ft.Icons.UPDATE))
        key = f"report-{run.id}"
        report = wc.expansion(
            ui, wc.text(ui, ui.t("review.report_text"), tk.TYPE_LABEL, weight=ft.FontWeight.W_600),
            [ft.Container(wc.text(ui, words(run.report), tk.TYPE_BODY, selectable=True),
                          padding=tk.SPACE_3)],
            key=key, opened=self.opened, data=f"review-report-r{run.number}")
        return self._target("run", run.id, f"review-r{run.number}", [
            wc.text(ui, ui.t("review.result", number=run.number, title=words(run.title)),
                    tk.TYPE_BODY, weight=ft.FontWeight.W_600, selectable=True),
            ft.Row(chips, wrap=True, spacing=tk.SPACE_2), report])

    def _section(self, kind: str, target: str, data: str, title: str,
                 content: list[ft.Control]) -> ft.Control:
        return wc.card(self.app.ui, self._entries(kind, target, data, content), title=title,
                       data=data)

    def _target(self, kind: str, target: str, data: str, content: list[ft.Control]) -> ft.Control:
        ui = self.app.ui
        return ft.Container(ft.Column(self._entries(kind, target, data, content),
                                      spacing=tk.SPACE_2),
                            border=ft.Border.all(1, ui.p.border), border_radius=ui.radius("card"),
                            padding=tk.SPACE_3, data=data)

    def _entries(self, kind: str, target: str, data: str,
                 content: list[ft.Control]) -> list[ft.Control]:
        """What a target shows: its content, its comments, and a field for a
        new comment while the review file takes one."""
        ui, key = self.app.ui, f"{kind}:{target}"
        # A review file of another project shows none of its comments here.
        shown = self.review.about(kind, target) if self.review.state == "ready" else ()
        controls = list(content) + [self._comment(c) for c in shown]
        if self.review.writable:
            field = wc.text_field(ui, self._field_label(kind, target), self.drafts.get(key, ""),
                                  multiline=True, expand=True, data=f"{data}-note",
                                  on_change=lambda e: self.drafts.__setitem__(
                                      key, e.control.value or ""))
            controls.append(ft.Row([field, wc.button(
                ui, ui.t("review.add"), wc.handler(self.add, kind, target),
                icon=ft.Icons.ADD_COMMENT_OUTLINED, data=f"{data}-add")],
                vertical_alignment=ft.CrossAxisAlignment.END, spacing=tk.SPACE_3))
        return controls

    def _field_label(self, kind: str, target: str) -> str:
        """Each comment field names what it is about (one name per field,
        also for screen readers)."""
        ui, package = self.app.ui, self.package
        if kind == "hypothesis":
            return ui.t("review.comment_h", h=next(
                (h.number for h in package.hypotheses if h.id == target), 0))
        if kind == "run":
            return ui.t("review.comment_result", number=next(
                (r.number for r in package.runs if r.id == target), 0))
        return ui.t("review.comment_project")

    def _comment(self, comment: sr.Comment) -> ft.Control:
        ui = self.app.ui
        current = comment.verified(self.package)
        mark = comment.id[:8]
        return ft.Container(ft.Column([
            ft.Row([wc.caption(ui, f"{comment.author} · {_when(comment.at)}"),
                    wc.chip(ui, ui.t("review.this_version" if current
                                     else "review.another_version"),
                            "success" if current else "warning",
                            tooltip=None if current else ui.t("review.another_version_body"),
                            data=f"review-version-{mark}")],
                   wrap=True, spacing=tk.SPACE_2,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            wc.text(ui, comment.text, tk.TYPE_BODY, selectable=True),
        ], spacing=tk.SPACE_1), padding=ft.Padding.only(left=tk.SPACE_3),
            border=ft.Border(left=ft.BorderSide(3, ui.p.accent)),
            data=f"review-comment-{mark}")
