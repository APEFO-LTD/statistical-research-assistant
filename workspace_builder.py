"""The questionnaire workspace (docs D45): start or continue a questionnaire,
then build it, look at its rules, try it as a respondent and collect answers.

One questionnaire is open at a time, in one of five views. What is written is
saved as a draft at every change (``questionnaire_drafts``), so opening another
questionnaire never replaces this one. Publishing makes a version that never
changes (``survey_storage``); the next change starts the version after it.

The page fills the window: the list of the questions and the editor scroll by
themselves, and the title, the state, the views and *Publish* stay in sight.
"""

from __future__ import annotations

import contextlib
import copy
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
from typing import NamedTuple

import flet as ft

import question_groups as groups
import questionnaire_drafts as drafts
import one_window
import questionnaire_logic as logic
import same_look
import survey_forms
from workspace_appearance import About, AppearanceView, readable
from workspace_collection import CollectionView
import workspace_components as wc
from workspace_exchange import QuestionnaireFiles
import workspace_handbook
import workspace_tokens as tk
from workspace_questionnaires import (
    CHOICE_KINDS, KINDS, SCALE_KINDS, TEMPLATES, respondent_question, scale_library,
)
from workspace_text import count_text, source_name

MODES = ("build", "logic", "appearance", "preview", "responses")
OUTLINE_WIDTH, OUTLINE_WIDE = 300, 440       # of the list of questions; the edge can be moved
EDITOR_WIDTH = 480           # what the editor beside it keeps
NARROW = 860                 # below it the list and the editor take turns
LINKED = 1000                # from here the link to the Handbook fits beside the views
BESIDE = 1240                # from here the respondent's view fits beside the editor
FIND_FROM = 12               # so many questions have a search field
KEPT = ("source", "based_on", "imported", "language", "needed")     # what a version knows of its draft
ROW, HEAD = 36, 26           # heights in the list: a question, a page or section above it
PHONE, DESKTOP = 390, 760    # the widths of the preview


class Undo(NamedTuple):
    """The draft before the last action, and what that action was."""

    draft: list[dict]
    selected: int | None
    chosen: set[int] | None
    said: tuple[tuple[str, dict], ...] = ()     # texts and what they name


def unlike(text: str, above: str) -> str:
    """``text`` as the list of questions shows it under ``above``: without the
    words that both begin with. Statements with one beginning ("When I come
    home in the evening …") looked all the same in a list that has room for a
    few words (docs D53)."""
    words, others = text.split(), above.split()
    same = next((i for i, (one, other) in enumerate(zip(words, others)) if one != other),
                min(len(words), len(others)))
    if words == others or same == len(words) or same < 3 or len(" ".join(words[:same])) < 20:
        return text
    return "… " + " ".join(words[same:])


class RespondentForm:
    """The questions as a respondent sees them. Every field is made once and
    stays: a person who types keeps the caret, and one who answers quickly
    keeps every answer (D43). ``update`` sends what changed on the screen."""

    def __init__(self, ui, questions, update, *, width: int | None = None, data=None):
        self.questions, self.update = list(questions), update
        self.answers: dict = {}
        titles = {q.get("page", 1): q["page_title"] for q in self.questions if q.get("page_title")}
        pages = {q.get("page", 1) for q in self.questions}
        self.fields: dict[str, ft.Control] = {}
        self.heads: dict[int, ft.Control] = {}
        controls: list[ft.Control] = []
        for number, q in enumerate(self.questions, 1):
            page = q.get("page", 1)
            if len(pages) > 1 and page not in self.heads:
                name = ui.t("q.page", number=page)
                self.heads[page] = ft.Container(
                    wc.heading(ui, f"{name} · {titles[page]}" if page in titles else name,
                               tk.TYPE_TITLE_S), padding=ft.Padding.only(top=tk.SPACE_4))
                controls.append(self.heads[page])
            self.fields[q["key"]] = respondent_question(ui, q, None, self._answered, number=number,
                                                        width=width, stays=True)
            controls.append(self.fields[q["key"]])
        self.control = ft.Column(controls, spacing=tk.SPACE_2, data=data,
                                 horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        self._show()

    def _answered(self, key: str, value) -> None:
        self.answers[key] = value
        self._show()
        self.update()

    def _show(self) -> None:
        from survey_storage import questions_asked

        asked = questions_asked(self.questions, self.answers)
        for key, field in self.fields.items():
            if field.visible != (key in asked):
                field.visible = key in asked
        for page, head in self.heads.items():
            shown = any(q["key"] in asked for q in self.questions if q.get("page", 1) == page)
            if head.visible != shown:
                head.visible = shown


class QuestionnairesPage:
    def __init__(self, app):
        self.app = app
        self.open = False                    # a questionnaire is on the page
        self.draft_id = ""
        self.title = ""
        self.description = ""
        self.draft: list[dict] = []          # its questions
        self.about: dict = {}                # where it comes from (questionnaire_drafts)
        self.selected: int | None = None     # None: the title and the information
        self.mode = "build"
        self.saved, self.save_error = False, ""
        self.published: int | None = None    # the version it is, unchanged since
        self.undo: Undo | None = None        # the way back from the last action
        self.chosen: set[int] | None = None  # several questions at once (docs D53)
        self.scale_name, self.page_choice = "", ""      # what is typed and chosen for them
        self._listed: list[int] = []         # the questions that the list shows
        self.find, self.only_problems = "", False
        self.outline_shown = True            # in a narrow window
        self.beside = False
        self.preview_width = "desktop"
        self.rule_open: int | None = None    # the rule that is being changed (Logic)
        self.codes: list[list[str]] | None = None    # a scale that is no table yet
        self.opened: set[str] = set()
        self.feedback: tuple[str, str] | None = None
        self.template = TEMPLATES[0]
        self.scale_choice: str | None = None
        self.hosted_now: list[ft.Control] = []
        self.scroll_area: ft.Control | None = None
        self._form: tuple | None = None      # (for what, the form of the preview)
        self._looked: tuple | None = None    # (for what, the look of it)
        self._shown: tuple = ()              # what the last render said beside the fields
        self._list: ft.Control | None = None
        self._tops: list[int] = []           # where each question starts in the list
        self._reopened: set = set()          # the projects whose last draft was opened
        self.reveal = False                  # the list has to show the chosen question
        self.files = QuestionnaireFiles(self)
        self.given_out = CollectionView(self)    # a version as a file for participants
        self.look = AppearanceView(app, self._about_look, self._look, self._keep_look)

    # ------------------------------------------------- a questionnaire opens
    @property
    def fills(self) -> bool:
        return self.open and not self.given_out.survey_id

    @property
    def origin(self) -> str:
        return self.about.get("origin", "")

    def handbook_article(self) -> str | None:
        """The article about what is on the page now."""
        import research_handbook

        return research_handbook.article_for(
            place="questionnaires/appearance" if self.given_out.designing or not self.given_out.survey_id and self.open and self.mode == "appearance"
            else "questionnaires/file" if self.given_out.survey_id else "questionnaires")

    def load_draft(self, questions: list[dict], *, title: str = "", description: str = "",
                   origin: str = "", about: dict | None = None) -> None:
        """A new draft from ``questions`` (an import, a template, a published
        version). The one that was open stays in the list of drafts."""
        self._show(drafts.Draft(
            title=title, description=description, questions=copy.deepcopy(questions),
            about={**(about or {}), **({"origin": origin} if origin else {})},
            place={"selected": 0 if questions else None}))
        self._belongs()
        self._save()

    def open_draft(self, draft_id: str) -> None:
        try:
            draft = drafts.load(self.app.survey_root, draft_id)
        except (OSError, ValueError, TypeError) as error:
            self.feedback = (self.app.t("data.load_failed", error=error), "danger")
            self.app.render()
            return
        self._show(draft)
        self.saved = True
        self.app.render()

    def _show(self, draft: drafts.Draft) -> None:
        self.open, self.draft_id = True, draft.id
        self.title, self.description = draft.title, draft.description
        self.draft, self.about = draft.questions, draft.about
        place = draft.place.get("selected")
        self.selected = place if isinstance(place, int) and 0 <= place < len(self.draft) else None
        self.mode = draft.place.get("mode") if draft.place.get("mode") in MODES else "build"
        self.saved, self.save_error, self.published = False, "", None
        self.undo = self.codes = self.rule_open = self._form = self.chosen = None
        self.scale_name = self.page_choice = ""
        self.find, self.only_problems, self.outline_shown = "", False, self.selected is None
        self.feedback, self.scale_choice, self.reveal = None, None, True

    def _project(self) -> str:
        projects = self.app.projects
        return projects.info().id if projects.active else ""

    def project_changed(self) -> None:
        """Another project is on screen. The questionnaire of the former one is
        put away (it is saved, and in the list of drafts); one that belongs to
        no project stays, and so does one that could not be saved."""
        if self.open and not self._at_risk() and \
                self.about.get("project", "") not in ("", self._project()):
            self.open, self.feedback, self._form = False, None, None

    def show_care(self, survey) -> None:
        """The care of the answers of a published version (docs D56C)."""
        self.app.navigate("questionnaires")
        self.given_out.visit(survey)
        self.app.request_focus("qcare-step", first_inside=True)
        self.app.render()

    def project_drafts(self) -> list[drafts.Draft]:
        """What was written in the open project, the last one first."""
        project = self._project()
        return [draft for draft in drafts.list_drafts(self.app.survey_root)[0]
                if project and draft.about.get("project") == project]

    def _new(self, e=None) -> None:
        self.load_draft([])
        self.app.request_focus("q-title")
        self.app.render()

    def close(self, e=None) -> None:
        """Back to the start; the draft is in the list. One that could not be
        saved would be lost: that is asked first."""
        if not self._at_risk():
            self._put_away()
            return
        app, ui = self.app, self.app.ui

        def leave(e=None):
            app.page.pop_dialog()
            self._put_away()

        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("q.leave_title"), tk.TYPE_TITLE_S),
            content=ft.Container(wc.text(ui, ui.t(
                "q.leave_body", title=self.title.strip() or ui.t("q.untitled"),
                error=self.save_error), tk.TYPE_BODY), width=500),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(),
                               kind="quiet", data="q-leave-cancel", autofocus=True),
                     wc.button(ui, ui.t("q.leave_confirm"), leave, kind="primary",
                               data="q-leave-confirm")]))

    def _put_away(self) -> None:
        self.open, self.feedback, self._form = False, None, None
        self.app.render()

    def _at_risk(self) -> bool:
        """The questionnaire on the page could not be saved."""
        return bool(self.open and self.save_error and (self.draft or self.title.strip()))

    def confirm_replace(self, incoming: str, count: int, replace) -> None:
        """Open something else. The questionnaire on the page is saved, so
        nothing is asked; only one that could not be saved would be lost."""
        if not self._at_risk():
            replace()
            return
        app, ui = self.app, self.app.ui

        def confirm(e=None):
            app.page.pop_dialog()
            replace()

        app.page.show_dialog(ft.AlertDialog(
            modal=True,
            title=wc.heading(ui, ui.t("q.replace_title"), tk.TYPE_TITLE_S),
            content=ft.Container(wc.text(ui, ui.t(
                "q.replace_body", current=self.title.strip() or ui.t("q.untitled"),
                current_count=len(self.draft), incoming=incoming, count=count), tk.TYPE_BODY),
                width=500),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(),
                               kind="quiet", data="q-replace-cancel", autofocus=True),
                     wc.button(ui, ui.t("q.replace_confirm"), confirm, kind="primary",
                               data="q-replace-confirm")],
        ))

    # ---------------------------------------------------------------- saving
    def _save(self) -> None:
        draft = drafts.Draft(self.draft_id, self.title, self.description, self.draft, self.about,
                             {"selected": self.selected, "mode": self.mode})
        if draft.empty and not self.saved:
            return                                  # nothing was written yet
        try:
            drafts.save(self.app.survey_root, draft)
            self.saved, self.save_error = True, ""
        except OSError as error:
            self.save_error = str(error)

    def _belongs(self) -> None:
        """What is written while a project is open is part of it."""
        if (project := self._project()) and not self.about.get("project"):
            self.about["project"] = project

    def _changed(self, *, keep_undo: bool = False) -> None:
        """Something was written: it is saved at once."""
        self._belongs()
        if self.published is not None:
            self.published = None
            self.draft_id = drafts.Draft().id       # the version after the published one
            self.saved = False
        if not keep_undo:
            self.undo = None
        self._save()

    def _signature(self) -> tuple:
        """What the page says beside the fields: while it stays the same, a
        keystroke draws nothing again (SAI Phase 1, N3)."""
        return (tuple((p.index, p.key) for p in self.problems()), bool(self.save_error),
                self.published, self.saved, self.undo is not None)

    def _typed(self) -> None:
        self._changed()
        if self._signature() != self._shown:
            self.app.render()

    def _done(self) -> None:
        """A choice or an action: saved and shown."""
        self._changed()
        self.app.render()

    def _left(self, e=None) -> None:
        """A field was left: the list has its text now."""
        self.app.render()

    def problems(self) -> list[logic.Problem]:
        found = logic.problems(self.draft, self.title, self.description)
        if self.about.get("to_confirm"):            # it came from a file (docs D46)
            found.insert(0, logic.Problem(None, "confirm", {}))
        return found

    # ----------------------------------------------------------------- build
    def build(self) -> ft.Control:
        self._reopen()
        self.hosted_now, self.scroll_area = [], None
        if self.given_out.survey_id:
            return self.given_out.build()
        page = self._workspace() if self.open else self._start()
        if self.reveal:
            self.reveal = False
            self._bring_into_view()
        return page

    def _reopen(self) -> None:
        """The draft that was open last, once for each project (and once
        without one): after a restart the work goes on where it was. Without a
        project the last one may belong to one: then the list is shown, with it
        on top, and no older draft stands in for it."""
        project = self._project()
        if project in self._reopened:
            return
        self._reopened.add(project)
        if self.open:
            return
        found = drafts.list_drafts(self.app.survey_root)[0]
        for draft in found if project else found[:1]:
            if draft.about.get("project", "") == project:
                self._show(draft)
                self.saved = True
                return

    # ----------------------------------------------------------------- start
    def _start(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        wide = app.content_width >= NARROW
        begin = wc.card(ui, [
            ft.Row([wc.button(ui, ui.t("q.start.blank"), self._new, kind="primary",
                              icon=ft.Icons.ADD, data="q-new"),
                    wc.button(ui, ui.t("q.import"), action=app.open_document_action,
                              icon=ft.Icons.DOCUMENT_SCANNER_OUTLINED, data="q-import"),
                    wc.button(ui, ui.t("qfile.open"), action=app.open_questionnaire_action,
                              icon=ft.Icons.FILE_OPEN_OUTLINED, data="q-open-file")],
                   wrap=True, spacing=tk.SPACE_2),
            ft.Row([wc.dropdown(ui, ui.t("q.template"),
                                [(k, ui.t(f"q.template.{k}")) for k in TEMPLATES], self.template,
                                on_select=lambda e: setattr(self, "template", e.control.value),
                                width=300, data="q-template"),
                    wc.button(ui, ui.t("q.template.use"), self._load_template,
                              icon=ft.Icons.AUTO_AWESOME_MOSAIC_OUTLINED, data="q-template-load")],
                   wrap=True, spacing=tk.SPACE_2,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
        ], title=ui.t("q.start.title"), expand=wide, padding=tk.SPACE_4, data="q-start")
        going = self._drafts_card(expand=wide)
        both = ft.Row([begin, going], spacing=tk.SPACE_4,
                      vertical_alignment=ft.CrossAxisAlignment.START) if wide else \
            ft.Column([begin, going], spacing=tk.SPACE_4,
                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        body = [wc.page_header(ui, ui.t("q.title"), ui.t("q.subtitle"),
                               badge=workspace_handbook.link(app)),
                *self._resume_notice(), both]
        if self.feedback:
            body.append(wc.notice(ui, self.feedback[0], self.feedback[1], data="q-feedback"))
        body.append(self._published())
        return app.constrained(ft.Column(body, spacing=tk.SPACE_4,
                                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                               wide=True)

    def _drafts_card(self, expand) -> ft.Control:
        ui = self.app.ui
        found, unread = drafts.list_drafts(self.app.survey_root)
        if project := self._project():          # its own come first; without one, the last
            found.sort(key=lambda draft: draft.about.get("project", "") != project)
        rows: list[ft.Control] = []
        shown, rest = wc.first_of(ui, found, 12, key="q-drafts-rest", opened=self.opened, render=self.app.render)
        for number, draft in enumerate(shown):
            facts = " · ".join(filter(None, [
                count_text(ui.language, len(draft.questions), "questions"),
                ui.t("q.drafts.saved", when=_when(draft.saved_at)), draft.about.get("origin", "")]))
            rows.append(ft.Row([
                ft.Icon(ft.Icons.EDIT_NOTE, size=18, color=ui.p.text_secondary),
                ft.Column([wc.text(ui, draft.title or ui.t("q.untitled"), tk.TYPE_BODY,
                                   weight=ft.FontWeight.W_600, max_lines=1),
                           wc.caption(ui, facts)], spacing=0, expand=True),
                wc.button(ui, ui.t("q.drafts.continue"),
                          lambda e, i=draft.id: self.open_draft(i),
                          kind="primary" if number == 0 else "secondary",
                          data=f"q-draft-open-{number}"),
                wc.icon_button(ui, ft.Icons.DELETE_OUTLINE, ui.t("q.drafts.delete"),
                               lambda e, d=draft: self._ask_delete_draft(d),
                               data=f"q-draft-delete-{number}")],
                spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER))
        rows += rest or ([] if rows else [wc.caption(ui, ui.t("q.drafts.none"))])
        if unread:
            rows.append(wc.notice(ui, ui.t("q.drafts.unread", names=", ".join(unread)), "warning",
                                  data="q-drafts-unread"))
        return wc.card(ui, rows, title=ui.t("q.drafts"), expand=expand, padding=tk.SPACE_4,
                       data="q-drafts")

    def _ask_delete_draft(self, draft) -> None:
        app, ui = self.app, self.app.ui

        def delete(e=None):
            app.page.pop_dialog()
            drafts.delete(app.survey_root, draft.id)
            app.render()

        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("q.drafts.delete"), tk.TYPE_TITLE_S),
            content=ft.Container(wc.text(ui, ui.t(
                "q.drafts.delete_body", title=draft.title or ui.t("q.untitled"),
                questions=count_text(ui.language, len(draft.questions), "questions")),
                tk.TYPE_BODY), width=480),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(),
                               kind="quiet", data="q-draft-keep", autofocus=True),
                     wc.button(ui, ui.t("q.drafts.delete"), delete, kind="primary",
                               data="q-draft-delete-confirm")]))

    def _resume_notice(self) -> list[ft.Control]:
        """An unfinished import review (kept on this computer) can be
        continued from here, where imports start, also after a restart."""
        importer = self.app.pages.get("import")
        offers = importer.resume_offers(include_open=True) if importer is not None else []
        if not offers:
            return []
        ui = self.app.ui
        actions = [wc.button(ui, importer.resume_label(record),
                             wc.handler(importer.resume_review, record.sha256),
                             kind="primary" if number == 0 else "secondary",
                             icon=ft.Icons.HISTORY, tooltip=record.path,
                             data=f"q-resume-{number}")
                   for number, record in enumerate(offers[:3])]
        return [wc.notice(ui, ui.t("imp.resume_note"), "info", title=ui.t("imp.resume_title"),
                          actions=actions, data="q-resume")]

    def _load_template(self, e=None):
        from survey_ui import _template_questions

        questions = copy.deepcopy(_template_questions(self.template))

        def replace():
            self.load_draft(questions)
            self.app.render()

        self.confirm_replace(self.template, len(questions), replace)

    # ------------------------------------------------------------- workspace
    def _workspace(self) -> ft.Control:
        ui = self.app.ui
        self._shown = self._signature()
        found = self.problems()
        view = {"build": self._build_view, "logic": self._logic_view, "appearance": self._appearance_view,
                "preview": self._preview_view, "responses": self._responses_view}[self.mode](found)
        messages = [wc.notice(ui, self.feedback[0], self.feedback[1], data="q-feedback")] \
            if self.feedback else []
        return ft.Column([self._toolbar(found), self._modes(found), *messages, view],
                         spacing=tk.SPACE_2, expand=True,
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH, data="q-workspace")

    def _toolbar(self, found) -> ft.Control:
        ui = self.app.ui
        title = wc.text_field(ui, ui.t("q.survey_title"), self.title, expand=True,
                              on_change=lambda e: self._set_title(e.control.value or ""),
                              data="q-title")
        title.key, title.dense, title.on_blur = "q-title", True, self._left
        state, tone = self._state()
        return ft.Row([
            wc.icon_button(ui, ft.Icons.ARROW_BACK, ui.t("q.all"), self.close, data="q-all"),
            ft.Container(ft.Row([ft.Container(title, expand=True, expand_loose=True,
                                              max_width=620)]), expand=True),
            # In a small window "saved" is an icon: the title needs the room.
            ft.Container(ft.Icon(ft.Icons.CLOUD_DONE_OUTLINED, size=20, color=ui.p.success,
                                 semantics_label=state), tooltip=state, data="q-state")
            if tone == "success" and self.app.content_width < NARROW else
            wc.chip(ui, state, tone, data="q-state",
                    icon=ft.Icons.CLOUD_DONE_OUTLINED if tone == "success" else None),
            wc.icon_button(ui, ft.Icons.SAVE_ALT, ui.t("qfile.save"), self.files.ask_save,
                           disabled=not self.draft, data="q-save-file"),
            wc.button(ui, ui.t("q.publish"), self._ask_publish, kind="primary",
                      icon=ft.Icons.PUBLISH, disabled=not self.draft,
                      tooltip=None if self.draft else ui.t("disabled.no_questions"),
                      data="q-publish"),
        ], spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            data="q-toolbar")

    def _state(self) -> tuple[str, str]:
        t = self.app.t
        if self.save_error:
            return t("q.state.unsaved", error=self.save_error), "danger"
        if self.published is not None:
            return t("q.state.published", version=self.published, next=self.published + 1), "info"
        return (t("q.state.saved"), "success") if self.saved else (t("q.state.new"), "neutral")

    def _modes(self, found) -> ft.Control:
        ui, facts, link = self.app.ui, [], None
        if found:
            facts.append(wc.chip(ui, ui.t("q.to_correct", count=len(found)), "warning",
                                 tooltip=ui.t("q.to_correct_tip"),
                                 on_click=lambda e: self._to_problem(found[0]), data="q-problems"))
        facts.append(wc.caption(ui, count_text(ui.language, len(self.draft), "questions"),
                                data="q-size"))
        if self.app.content_width >= BESIDE and self.mode == "build" and self.chosen is None:
            facts.append(wc.checkbox(ui, ui.t("q.beside"), self.beside,
                                     on_change=lambda e: self._set_beside(bool(e.control.value)),
                                     data="q-beside"))
        if self.app.content_width >= LINKED:
            link = workspace_handbook.link(self.app)
        return ft.Row([
            wc.segmented(ui, [(mode, ui.t(f"q.mode.{mode}")) for mode in MODES], self.mode,
                         self._set_mode, data="q-mode", compact=True),
            ft.Row(facts, spacing=tk.SPACE_3, expand=True,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            *([link] if link else []),
        ], spacing=tk.SPACE_4, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _set_title(self, value: str) -> None:
        self.title = value
        self._typed()

    def _set_mode(self, mode: str) -> None:
        self.mode, self.feedback, self.rule_open, self.chosen = mode, None, None, None
        if self.saved:
            self._save()                            # the view it is opened at again
        self.app.render()

    def _set_beside(self, value: bool) -> None:
        self.beside = value
        self.app.render()

    def _to_problem(self, problem: logic.Problem) -> None:
        self.mode, self.find, self.only_problems = "build", "", False
        self._go(problem.index)

    def _scrolling(self, controls: list[ft.Control], **more) -> ft.Control:
        """What scrolls in a view, below the toolbar."""
        room = ft.Container(height=1)       # the name on the first field's frame is not cut
        self.scroll_area = ft.Column(
            [room, *controls], scroll=ft.ScrollMode.AUTO, expand=True, spacing=tk.SPACE_3,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, key=f"q-area-{self.mode}", **more)
        return self.scroll_area

    # ================================================================ Build
    def _build_view(self, found) -> ft.Control:
        wide, several = self.app.content_width >= NARROW, self.chosen is not None
        outline = self._outline(found)
        editor = self._several_pane() if several else self._editor(found)
        if not wide:
            return outline if self.outline_shown else editor
        width = self._outline_width()
        panes = [ft.Container(outline, width=width), self.app.panes.edge("builder", width),
                 ft.Container(editor, expand=True)]
        if self.beside and self.app.content_width >= BESIDE and self.selected is not None \
                and not several:
            panes += [ft.Container(width=tk.SPACE_3), ft.Container(self._question_beside(), width=PHONE)]
        return ft.Row(panes, spacing=0, expand=True,
                      vertical_alignment=ft.CrossAxisAlignment.STRETCH)

    def _outline_width(self) -> int:
        """The list of questions: a quarter of a wide window, so that long
        questions can be told apart, or what the researcher has set. The
        editor keeps the room it needs."""
        room = self.app.content_width
        usual = min(OUTLINE_WIDE, max(OUTLINE_WIDTH, 0.26 * room))
        return int(min(self.app.panes.get("builder", usual), room - EDITOR_WIDTH))

    def _resize_outline(self, e=None) -> None:
        wide = self._outline_width() > (OUTLINE_WIDTH + OUTLINE_WIDE) / 2
        self.app.panes.set("builder", OUTLINE_WIDTH if wide else OUTLINE_WIDE)
        self.app.render()

    def _question_beside(self) -> ft.Control:
        ui, q = self.app.ui, logic.usable([self.draft[self.selected]])[0]
        return wc.card(ui, [respondent_question(ui, q, None, lambda k, v: None,
                                                number=self.selected + 1, width=PHONE - 60)],
                       title=ui.t("q.preview"), padding=tk.SPACE_4, data="q-question-beside")

    # ------------------------------------------------------------- the list
    def _outline(self, found) -> ft.Control:
        ui, several = self.app.ui, self.chosen is not None
        wrong = {p.index for p in found}
        head = self._several_head() if several else [ft.Row([
            wc.button(ui, ui.t("q.add"), self._add, kind="primary", icon=ft.Icons.ADD,
                      data="q-add"),
            ft.PopupMenuButton(
                icon=ft.Icons.ARROW_DROP_DOWN, tooltip=ui.t("q.add_kind"), data="q-add-kind",
                menu_position=ft.PopupMenuPosition.UNDER, padding=0,
                items=[ft.PopupMenuItem(content=ui.t(f"kind.{kind}"), data=f"q-add-{kind}",
                                        on_click=lambda e, k=kind: self._add(kind=k))
                       for kind in KINDS]),
            ft.Container(expand=True),
            *([wc.icon_button(ui, ft.Icons.CHECKLIST, ui.t("q.several"), self._choose_several,
                              data="q-several")] if len(self.draft) > 1 else []),
            *([wc.icon_button(
                ui, ft.Icons.WIDTH_NORMAL if self._outline_width() > (OUTLINE_WIDTH + OUTLINE_WIDE) / 2
                else ft.Icons.WIDTH_WIDE,
                ui.t("q.outline_narrower" if self._outline_width() > (OUTLINE_WIDTH + OUTLINE_WIDE) / 2
                     else "q.outline_wider"), self._resize_outline, data="q-outline-size")]
              if self.app.content_width >= NARROW + 60 else [])], spacing=tk.SPACE_1)]
        words = self.find.casefold().split()
        narrowed = bool(words) or self.only_problems
        if len(self.draft) >= FIND_FROM or narrowed or several:
            field = wc.text_field(ui, ui.t("q.find"), self.find, expand=True, data="q-find",
                                  on_change=lambda e: self._set_find(e.control.value or ""))
            field.key, field.dense = "q-find", True
            # A row of its own: beside "Pievienot jautājumu" it had 45 pixels.
            head.append(ft.Row([field]))
        if wrong or self.only_problems:
            head.append(wc.checkbox(ui, ui.t("q.only_problems"), self.only_problems,
                                    on_change=lambda e: self._set_only(bool(e.control.value)),
                                    data="q-only-problems"))
        rows, tops, top = [], [], 0
        self._listed = []
        page = section = None
        last = ""                   # the text of the question in the row above
        for index, q in enumerate(self.draft):
            text = f"{q.get('prompt', '')} {q.get('key', '')} {q.get('section', '')}".casefold()
            above = []
            if self._paged() and q.get("page", 1) != page:
                name = ui.t("q.page", number=q.get("page", 1))
                above.append(f"{name} · {q['page_title']}" if q.get("page_title") else name)
            if (q.get("section") or "") != (section or "") and q.get("section"):
                above.append(q["section"])
            page, section = q.get("page", 1), q.get("section") or ""
            if words and not all(w in text for w in words) or \
                    self.only_problems and index not in wrong:
                continue
            tops.append(top)
            top += ROW + HEAD * len(above) + 2
            rows.append(self._outline_row(index, q, above, index in wrong,
                                          drag=not (narrowed or several),
                                          after="" if above else last))
            self._listed.append(index)
            last = q.get("prompt") or ""
        self._tops = tops if not narrowed else []
        listing: ft.Control
        if not rows:
            listing = ft.Container(wc.caption(ui, ui.t("q.no_match" if self.draft else "q.empty")),
                                   expand=True)
        elif narrowed or several:
            listing = ft.ListView(rows, spacing=2, expand=True, data="q-list")
        else:
            listing = ft.ReorderableListView(controls=rows, on_reorder=self._reorder, spacing=2,
                                             expand=True, data="q-list",
                                             show_default_drag_handles=False)
        self._list = listing
        start = [] if several else [self._start_row(None in wrong)]
        return ft.Container(ft.Column([*head, *start, listing],
                                      spacing=tk.SPACE_2, expand=True,
                                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                            bgcolor=ui.p.surface, border=ft.Border.all(1, ui.p.border),
                            border_radius=ui.radius("card"), padding=tk.SPACE_3, expand=True,
                            data="q-list-pane")

    def _paged(self) -> bool:
        return any(q.get("page", 1) != 1 or q.get("page_title") for q in self.draft)

    def _row(self, content: list[ft.Control], selected: bool, on_click, *, data: str,
             above: list[str] = (), key: str | None = None, box: bool = False) -> ft.Control:
        ui = self.app.ui
        row = ft.Container(
            ft.Row(content, spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ui.p.accent_subtle if selected else ui.p.surface, height=ROW,
            border=ft.Border.all(1, ui.p.accent if selected else ui.p.surface),
            border_radius=ui.radius("control"), ink=True, on_click=on_click, data=data,
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_2))
        row = ft.Semantics(content=row, checked=selected) if box else \
            ft.Semantics(content=row, button=True, selected=selected)
        if not above:
            row.key = key
            return row
        return ft.Container(ft.Column([*(ft.Container(
            wc.text(ui, text, tk.TYPE_CAPTION, color=ui.p.text_secondary, max_lines=1,
                    weight=ft.FontWeight.W_600), height=HEAD,
            alignment=ft.Alignment.BOTTOM_LEFT, padding=ft.Padding.only(left=tk.SPACE_2, bottom=2))
            for text in above), row], spacing=0), key=key)

    def _start_row(self, wrong: bool) -> ft.Control:
        ui = self.app.ui
        return self._row([ft.Icon(ft.Icons.INFO_OUTLINE, size=16, color=ui.p.text_secondary),
                          ft.Container(wc.text(ui, ui.t("q.start_item"), tk.TYPE_BODY, max_lines=1),
                                       expand=True), *self._mark(wrong)],
                         self.selected is None, lambda e: self._go(None), data="q-item-start")

    def _mark(self, wrong: bool) -> list[ft.Control]:
        ui = self.app.ui
        return [ft.Icon(ft.Icons.WARNING_AMBER, size=16, color=ui.p.warning,
                        semantics_label=ui.t("q.to_correct", count=""))] if wrong else []

    def _outline_row(self, index: int, q: dict, above: list[str], wrong: bool,
                     drag: bool, after: str = "") -> ft.Control:
        ui, prompt = self.app.ui, q.get("prompt") or ""
        shown = unlike(prompt, after)
        flags, several = self._mark(wrong), self.chosen is not None
        for name, icon, label in (("condition", ft.Icons.CALL_SPLIT, "q.condition"),
                                  ("reverse_scored", ft.Icons.SWAP_VERT, "q.reversed"),
                                  ("required", ft.Icons.EMERGENCY, "q.required")):
            if q.get(name):
                flags.append(ft.Icon(icon, size=14, color=ui.p.text_muted, tooltip=ui.t(label)))
        if drag:
            flags.append(ft.ReorderableDragHandle(ft.Icon(
                ft.Icons.DRAG_INDICATOR, size=18, color=ui.p.text_muted,
                tooltip=ui.t("q.drag_hint"))))
        taken = several and index in self.chosen
        return self._row([
            *([ft.Icon(ft.Icons.CHECK_BOX if taken else ft.Icons.CHECK_BOX_OUTLINE_BLANK, size=20,
                       color=ui.p.accent if taken else ui.p.text_secondary)] if several else []),
            ft.Container(wc.text(ui, str(index + 1), tk.TYPE_LABEL, color=ui.p.text_muted),
                         width=26),
            ft.Container(wc.text(ui, shown or ui.t("qcheck.prompt_short"), tk.TYPE_BODY,
                                 max_lines=1, color=None if prompt else ui.p.text_muted),
                         expand=True, tooltip=prompt if shown != prompt else None),
            *flags], taken if several else index == self.selected,
            (lambda e, i=index: self._toggle(i)) if several else
            (lambda e, i=index: self._go(i, clicked=True)),
            data=f"q-item-{index}", above=above, key=f"q-{index}-{q.get('key')}",
            box=several)

    def _set_find(self, value: str) -> None:
        self.find = value
        self.app.render()

    def _set_only(self, value: bool) -> None:
        self.only_problems = value
        self.app.render()

    def _go(self, index: int | None, *, clicked: bool = False) -> None:
        """Another question (None: the title and the information)."""
        self.selected, self.codes, self.scale_choice = index, None, None
        self.chosen = None
        self.outline_shown, self.feedback = False, None
        if self.saved:
            self._save()                            # the place it is opened at again
        self.reveal = not clicked
        self.app.render()

    def _select(self, index: int) -> None:
        self._go(index, clicked=True)

    def step(self, by: int) -> None:
        """The question before or after this one; the first item is the title."""
        place = (-1 if self.selected is None else self.selected) + by
        if -1 <= place < len(self.draft):
            self._go(None if place < 0 else place)

    def _bring_into_view(self) -> None:
        """Scroll the list to the question that was reached from elsewhere."""
        if self.selected is None or self.selected >= len(self._tops) or self._list is None:
            return
        try:
            self.app.page.run_task(self._list.scroll_to, duration=0,
                                   offset=max(0, self._tops[self.selected] - 3 * ROW))
        except Exception:       # no client (tests, a page that is closing)
            pass

    def shortcut(self, e) -> bool:
        """Alt+arrows: another question; with Shift: this one moves. (No key adds
        a question: letters typed before the program answers would be lost.)"""
        by = {"ARROW UP": -1, "ARROW DOWN": 1}.get(str(getattr(e, "key", "")).upper())
        if not (self.open and self.mode == "build" and self.chosen is None and by and e.alt
                and not e.ctrl):
            return False
        if e.shift:
            self._move(by)
        else:
            self.step(by)
        return True

    # ------------------------------------------------- questions come and go
    def _unique_key(self, base: str = "q") -> str:
        """``calm_2`` after ``calm_1``; ``town_2`` for a copy of ``town``."""
        keys = {str(q.get("key", "")).casefold() for q in self.draft}
        stem = re.sub(r"\d+$", "", base) or "q"
        if stem == base and base != "q":
            stem = base.rstrip("_") + "_"
        number = 2 if stem != "q" else len(self.draft) + 1
        while f"{stem}{number}".casefold() in keys:
            number += 1
        return f"{stem}{number}"

    def _add(self, e=None, *, kind: str | None = None) -> None:
        """A question after the one on the page. After a rating it is another
        item of the same scale, with the same answers, unless its kind is
        chosen."""
        before = self.draft[self.selected] if self.selected is not None and self.draft else \
            self.draft[-1] if self.draft else {}
        rating = before.get("kind") in SCALE_KINDS and kind in (None, before.get("kind"))
        item = rating and before.get("scale_id")
        made = {"key": self._unique_key(before["key"] if item else "q"),
                "prompt": "", "kind": before["kind"] if rating else "likert5", "required": False,
                "page": before.get("page", 1), "section": before.get("section", ""),
                "value_labels": dict(before.get("value_labels") or {}) if rating else {}}
        if item:
            made["scale_id"] = before["scale_id"]
        place = len(self.draft) if self.selected is None else self.selected + 1
        self.draft.insert(place, made)
        if kind and kind != made["kind"]:
            self.selected = place
            self._put_kind(kind)
        self.find, self.only_problems = "", False
        self.app.request_focus("editor-prompt")
        self._changed()
        self._go(place)

    def _duplicate(self, e=None) -> None:
        made = copy.deepcopy(self.draft[self.selected])
        made["key"] = self._unique_key(str(made.get("key") or "q"))
        self.draft.insert(self.selected + 1, made)
        self._changed()
        self._go(self.selected + 1)

    def _delete(self, e=None) -> None:
        before = self._before()
        prompt = self.draft[self.selected].get("prompt") or ""
        freed = groups.delete(self.draft, {self.selected})
        self.selected = min(self.selected, len(self.draft) - 1) if self.draft else None
        self._did(before, ("q.deleted", {"prompt": prompt[:80]}), *self._freed(freed))

    @staticmethod
    def _freed(freed: list[int]) -> list[tuple[str, dict]]:
        return [("q.deleted_rules", {"numbers": groups.numbers(freed)})] if freed else []

    def _before(self) -> Undo:
        """The draft as it is, for the way back."""
        return Undo(copy.deepcopy(self.draft), self.selected,
                    None if self.chosen is None else set(self.chosen))

    def _did(self, before: Undo, *said: tuple[str, dict]) -> None:
        """An action is done: it is saved, said, and can be undone until the
        next change."""
        self.undo = before._replace(said=said)
        self._changed(keep_undo=True)
        self.codes = None
        self.app.render()

    def _take_back(self, e=None) -> None:
        if self.undo:
            self.draft, self.selected, chosen = self.undo[:3]
            self.chosen = None if self.chosen is None else chosen or set()
            self.reveal, self.codes = True, None
            self._done()

    def _reorder(self, e) -> None:
        old, new = e.old_index, e.new_index
        if old is None or new is None or old == new:
            return
        self._move_to(old, new - 1 if new > old else new)

    def _move(self, step: int) -> None:
        if self.selected is not None and 0 <= self.selected + step < len(self.draft):
            self.reveal = True
            self._move_to(self.selected, self.selected + step)

    def _move_to(self, old: int, new: int) -> None:
        """A question moves to the page and the section where it stands now. A
        rule that is broken by it is not dropped but named."""
        question = self.draft.pop(old)
        self.draft.insert(new, question)
        beside = self.draft[new - 1] if new else self.draft[1] if len(self.draft) > 1 else question
        question["page"] = beside.get("page", 1)
        question["page_title"] = beside.get("page_title", "")
        groups.settle_pages(self.draft)
        self.selected, self.codes = new, None
        self._done()

    # --------------------------------------------- several questions at once
    def _choose_several(self, e=None) -> None:
        """The list has a box at every question now (docs D53)."""
        self.chosen = set()
        self.outline_shown = self.reveal = True     # at the question that was open
        self.app.render()

    def _end_several(self, e=None) -> None:
        self.chosen, self.outline_shown = None, False
        self.find, self.reveal = "", True
        self.app.render()

    def _toggle(self, index: int) -> None:
        self.chosen ^= {index}
        self.app.render()

    def _choose_shown(self, e=None) -> None:
        """All that the list shows now; again: none of them."""
        shown = set(self._listed)
        self.chosen = self.chosen - shown if shown <= self.chosen else self.chosen | shown
        self.app.render()

    def _several_head(self) -> list[ft.Control]:
        ui = self.app.ui
        head = [wc.button(ui, ui.t("q.several.done"), self._end_several, kind="primary",
                          icon=ft.Icons.CHECK, data="q-several-done"),
                wc.button(ui, ui.t("q.several.all"), self._choose_shown, kind="quiet",
                          data="q-several-all")]
        if self.app.content_width < NARROW:         # the list and the actions take turns
            head.append(wc.button(ui, ui.t("q.several.actions", count=len(self.chosen)),
                                  self._show_actions, disabled=not self.chosen,
                                  data="q-several-actions"))
        return [ft.Row(head, wrap=True, spacing=tk.SPACE_1, run_spacing=tk.SPACE_1)]

    def _show_actions(self, e=None) -> None:
        self.outline_shown = False
        self.app.render()

    def _several_pane(self) -> ft.Control:
        """What can be done with the chosen questions."""
        ui, chosen, count = self.app.ui, self.chosen, len(self.chosen)
        t, rating = ui.t, groups.rating(self.draft, self.chosen)
        head = [wc.heading(ui, t("q.several.title", count=count, total=len(self.draft)),
                           tk.TYPE_TITLE_S)]
        if self.app.content_width < NARROW:
            head.insert(0, wc.icon_button(ui, ft.Icons.LIST, t("q.questions"), self._show_outline,
                                          data="q-show-list"))
        body: list[ft.Control] = [*self._undo_notice(), wc.caption(ui, t("q.several.hint"))]

        def block(title: str, controls: list[ft.Control], note: str = "") -> None:
            body.append(ft.Column([wc.section_label(ui, title),
                                   ft.Row(controls, wrap=True, spacing=tk.SPACE_2,
                                          vertical_alignment=ft.CrossAxisAlignment.CENTER),
                                   *([wc.caption(ui, note)] if note else [])],
                                  spacing=tk.SPACE_2))

        if rating:
            others = count - len(rating)
            block(t("q.several.scale"), [
                wc.dropdown(ui, t("q.scales_library"),
                            [(i, label) for i, label, _ in scale_library(ui.language, self.draft)],
                            self.scale_choice, width=320, data="several-scale",
                            on_select=lambda e: setattr(self, "scale_choice", e.control.value)),
                wc.button(ui, t("q.several.apply"), lambda e: self._scale_for(chosen),
                          data="several-scale-apply")],
                t("q.several.scale_note", count=len(rating)) + (
                    " " + t("q.several.others", count=others) if others else ""))
            name = wc.text_field(ui, t("q.scale_id"), self.scale_name, width=220,
                                 hint=t("q.scale_id_hint"), data="several-scale-name",
                                 on_change=lambda e: setattr(self, "scale_name",
                                                             e.control.value or ""))
            name.key = "several-scale-name"
            reverse = [i for i in rating if self.draft[i].get("reverse_scored")]
            block(t("q.several.reverse"), [
                wc.button(ui, t("q.several.reverse_on"), lambda e: self._reverse(True),
                          icon=ft.Icons.SWAP_VERT, data="several-reverse"),
                wc.button(ui, t("q.several.reverse_off"), lambda e: self._reverse(False),
                          kind="quiet", disabled=not reverse, data="several-straight"),
                name, wc.button(ui, t("q.several.set"), self._name_scale, kind="quiet",
                                data="several-scale-name-apply")],
                t("q.several.reverse_now", numbers=groups.numbers(reverse)) if reverse
                else t("q.several.reverse_none"))
        if count:
            pages = groups.pages(self.draft)
            block(t("q.several.page"), [
                wc.dropdown(ui, t("q.several.page_which"),
                            [(str(n), " · ".join(filter(None, (t("q.page", number=n), title))))
                             for n, title in pages.items()] + [("", t("q.several.page_new"))],
                            self.page_choice if self.page_choice in map(str, pages) else "",
                            on_select=lambda e: setattr(self, "page_choice", e.control.value),
                            width=320, data="several-page"),
                wc.button(ui, t("q.several.move"), self._to_page, data="several-page-apply")])
            body.append(ft.Row([
                wc.button(ui, t("q.several.copy"), self._copy_several,
                          icon=ft.Icons.CONTENT_COPY, data="several-copy"),
                wc.button(ui, t("q.several.delete"), self._delete_several, kind="quiet",
                          icon=ft.Icons.DELETE_OUTLINE, data="several-delete")],
                wrap=True, spacing=tk.SPACE_2))
        body += self._scales_overview()
        return ft.Container(ft.Column([ft.Row(head, spacing=tk.SPACE_1), self._scrolling(
            [ft.Column(body, spacing=tk.SPACE_4)])], spacing=tk.SPACE_3, expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            bgcolor=ui.p.surface, border=ft.Border.all(1, ui.p.border),
            border_radius=ui.radius("card"), padding=tk.SPACE_4, expand=True,
            data="q-several-pane")

    def _scales_overview(self) -> list[ft.Control]:
        """Every scale of the questionnaire with its reverse-keyed items, to
        be compared with the instrument at one look."""
        ui, found = self.app.ui, groups.scales(self.draft)
        if not found:
            return []
        return [ft.Column([wc.section_label(ui, ui.t("q.several.scales")), *(
            wc.text(ui, ui.t("q.several.scale_line", name=scale.name or "–",
                             items=groups.numbers(scale.questions),
                             reverse=groups.numbers(scale.reverse) or "–"), tk.TYPE_BODY)
            for scale in found)], spacing=tk.SPACE_1, data="several-scales")]

    def _reverse(self, on: bool) -> None:
        before = self._before()
        self._changed_by(before, "q.did.reverse" if on else "q.did.straight",
                         groups.set_reverse(self.draft, self.chosen, on))

    def _name_scale(self, e=None) -> None:
        before = self._before()
        self._changed_by(before, "q.did.scale_name",
                         groups.set_scale_name(self.draft, self.chosen, self.scale_name))

    def _to_page(self, e=None) -> None:
        before = self._before()
        page = int(self.page_choice) if self.page_choice.isdigit() \
            and int(self.page_choice) in groups.pages(self.draft) else None
        self.chosen = groups.to_page(self.draft, self.chosen, page)
        self._changed_by(before, "q.did.page",
                         len(self.chosen) if self.draft != before.draft else 0)

    def _copy_several(self, e=None) -> None:
        before = self._before()
        self.chosen = groups.duplicate(self.draft, self.chosen, self._unique_key)
        self._changed_by(before, "q.did.copy", len(self.chosen))

    def _delete_several(self, e=None) -> None:
        before, count = self._before(), len(self.chosen)
        freed = groups.delete(self.draft, self.chosen)
        self.chosen = set()
        self.selected = None if not self.draft or self.selected is None \
            else min(self.selected, len(self.draft) - 1)
        self._did(before, ("q.did.delete", {"questions": count_text(
            self.app.ui.language, count, "questions")}), *self._freed(freed))

    # ------------------------------------------------------------ the editor
    def _editor(self, found) -> ft.Control:
        ui = self.app.ui
        if self.selected is not None and self.selected >= len(self.draft):
            self.selected = len(self.draft) - 1 if self.draft else None
        body = self._start_editor() if self.selected is None else self._question_editor()
        mine = [p for p in found if p.index == self.selected]
        if mine:
            body.append(wc.notice(ui, "\n".join(logic.said(p, ui.t) for p in mine),
                                  "warning", data="editor-problems"))
        body[:0] = self._undo_notice()
        return ft.Container(ft.Column([self._editor_head(), self._scrolling(body)],
                                      spacing=tk.SPACE_3, expand=True,
                                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                            bgcolor=ui.p.surface, border=ft.Border.all(1, ui.p.border),
                            border_radius=ui.radius("card"), padding=tk.SPACE_4, expand=True,
                            data="q-editor-pane")

    def _undo_notice(self) -> list[ft.Control]:
        """What was just done to one question or to several, and the way back."""
        ui = self.app.ui
        return [] if not self.undo else [wc.notice(
            ui, " ".join(ui.t(key, **values) for key, values in self.undo.said), "info",
            data="q-undo", actions=[wc.button(ui, ui.t("q.undo"), self._take_back,
                                              icon=ft.Icons.UNDO, data="q-undo-button")])]

    def _editor_head(self) -> ft.Control:
        ui, place, count = self.app.ui, self.selected, len(self.draft)
        left = [wc.heading(ui, ui.t("q.start_item") if place is None else
                           ui.t("q.position", number=place + 1, count=count), tk.TYPE_TITLE_S),
                wc.icon_button(ui, ft.Icons.KEYBOARD_ARROW_UP, ui.t("q.previous"),
                               lambda e: self.step(-1), disabled=place is None, data="editor-prev"),
                wc.icon_button(ui, ft.Icons.KEYBOARD_ARROW_DOWN, ui.t("q.next"),
                               lambda e: self.step(1),
                               disabled=(place if place is not None else -1) >= count - 1,
                               data="editor-next")]
        if self.app.content_width < NARROW:
            left.insert(0, wc.icon_button(ui, ft.Icons.LIST, ui.t("q.questions"),
                                          self._show_outline, data="q-show-list"))
        right = [] if place is None else [
            wc.icon_button(ui, ft.Icons.ADD, ui.t("q.add_here"), self._add, data="editor-add"),
            wc.icon_button(ui, ft.Icons.CONTENT_COPY, ui.t("q.duplicate"), self._duplicate,
                           data="editor-duplicate"),
            wc.icon_button(ui, ft.Icons.ARROW_UPWARD, ui.t("reports.move_up"),
                           lambda e: self._move(-1), disabled=place == 0, data="editor-up"),
            wc.icon_button(ui, ft.Icons.ARROW_DOWNWARD, ui.t("reports.move_down"),
                           lambda e: self._move(1), disabled=place == count - 1,
                           data="editor-down"),
            wc.icon_button(ui, ft.Icons.DELETE_OUTLINE, ui.t("q.delete"), self._delete,
                           data="editor-delete")]
        return ft.Row([ft.Row(left, spacing=tk.SPACE_1, expand=True,
                              vertical_alignment=ft.CrossAxisAlignment.CENTER),
                       ft.Row(right, spacing=0)],
                      vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _show_outline(self, e=None) -> None:
        self.outline_shown = True
        self.app.render()

    def _start_editor(self) -> list[ft.Control]:
        ui = self.app.ui
        information = wc.text_field(ui, ui.t("q.instructions"), self.description, multiline=True,
                                    expand=True, data="q-description",
                                    on_change=lambda e: self._describe(e.control.value))
        information.key, information.on_blur = "q-description", self._left
        found = [*self.files.confirmations(), wc.caption(ui, ui.t("q.start_body")),
                 ft.Row([information])]
        if self.origin:
            found.append(wc.chip(ui, self.origin, "info", icon=ft.Icons.SOURCE_OUTLINED,
                                 data="q-origin"))
        if said := self._origin_counts():
            found.append(wc.caption(ui, said, data="q-origin-items"))
        if not self.draft:
            found.append(ft.Row([wc.button(ui, ui.t("q.add"), self._add, icon=ft.Icons.ADD,
                                           data="q-add-first")]))
        return found

    def _origin_counts(self) -> str:
        """What became of the items of the document that it was made from; the
        questions can have been changed since."""
        items = (self.about.get("source") or {}).get("items") or {}
        if not all(isinstance(items.get(name), int) for name in ("read", "left_out", "added", "taken", "compared")):
            return ""
        t, now = self.app.t, len(self.draft)
        said = t("q.origin.items", **{name: items[name] for name in (
            "read", "left_out", "added", "taken", "compared")})
        return said if now == items["taken"] else f"{said} {t('q.origin.now', count=now)}"

    def _describe(self, value) -> None:
        self.description = value or ""
        self._typed()

    def _field(self, name: str, label: str, value, *, change=None, **more) -> ft.TextField:
        """A field of the question: every letter is saved, the list and the
        checks follow when they change."""
        def typed(e):
            (change or (lambda text: self._put(name, text)))(e.control.value or "")
            self._typed()

        field = wc.text_field(self.app.ui, label, str(value or ""), on_change=typed,
                              data=f"editor-{name}", **more)
        field.key, field.on_blur = f"editor-{name}", self._left
        return field

    def _put(self, name: str, value) -> None:
        self.draft[self.selected][name] = value

    def _question_editor(self) -> list[ft.Control]:
        ui, q = self.app.ui, self.draft[self.selected]
        kind = q.get("kind")
        prompt = self._field("prompt", ui.t("q.prompt"), q.get("prompt"), multiline=True,
                             expand=True)
        prompt.min_lines, prompt.max_lines = 2, 6
        body: list[ft.Control] = [
            ft.Row([prompt]),
            ft.Row([wc.dropdown(ui, ui.t("q.kind"), [(k, ui.t(f"kind.{k}")) for k in KINDS], kind,
                                on_select=lambda e: self._set_kind(e.control.value), width=260,
                                data="editor-kind"),
                    ft.Container(wc.checkbox(
                        ui, ui.t("q.required"), bool(q.get("required")),
                        on_change=lambda e: self._choose("required", bool(e.control.value)),
                        data="editor-required"), expand=True)],
                   spacing=tk.SPACE_4, vertical_alignment=ft.CrossAxisAlignment.CENTER)]
        if kind in CHOICE_KINDS:
            body += self._choice_editor(q, kind)
        if kind in SCALE_KINDS:
            body += self._scale_editor(q, kind)
        if kind != "consent":
            body.append(ft.Row(self._rule_editor(self.selected), wrap=True, spacing=tk.SPACE_3))
        body.append(wc.expansion(
            ui, wc.text(ui, ui.t("q.more"), tk.TYPE_BODY, weight=ft.FontWeight.W_600),
            key="q-more", opened=self.opened, data="editor-more", build=self._more_settings,
            subtitle=wc.caption(ui, ui.t("q.more.body")), on_open=self.app.render))
        body.append(wc.caption(ui, ui.t("q.keys"), data="q-keys"))
        return body

    def _choose(self, name: str, value) -> None:
        self._put(name, value)
        self._done()

    # --------------------------------------------------------------- choices
    @staticmethod
    def _choices(q: dict) -> list[str]:
        """The choices without "None of these", which has a field of its own."""
        return [option for option in q.get("options", []) if option != q.get("none_option")]

    def _choice_editor(self, q: dict, kind: str) -> list[ft.Control]:
        ui = self.app.ui
        options = self._field("options", ui.t("q.options"), "\n".join(self._choices(q)),
                              multiline=True, expand=True,
                              change=lambda text: self._set_choices(lines=text.splitlines()))
        options.min_lines, options.max_lines = 3, 12
        if kind != "multiple_choice":
            return [ft.Row([options])]
        none = [ft.Row([self._field("none", ui.t("q.none_option"), q.get("none_option"),
                                    expand=True, hint=ui.t("q.none_hint"),
                                    change=lambda text: self._set_choices(none=text))]),
                wc.caption(ui, ui.t("q.none_body"))]
        if self.app.content_width < NARROW:
            return [ft.Row([options]), *none]
        return [ft.Row([ft.Container(ft.Row([options]), expand=3),
                        ft.Container(ft.Column(none, spacing=tk.SPACE_1), expand=2)],
                       spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.START)]

    def _set_choices(self, lines=None, none=None) -> None:
        """The choices as typed; "None of these" is the last of them (D42)."""
        q = self.draft[self.selected]
        lines = [x.strip() for x in lines if x.strip()] if lines is not None else self._choices(q)
        none = (q.get("none_option") or "") if none is None else none.strip()
        q["options"] = [*(line for line in lines if line != none), *([none] if none else [])]
        if none:
            q["none_option"] = none
        else:
            q.pop("none_option", None)

    def _set_kind(self, kind: str) -> None:
        self._put_kind(kind)
        self._done()

    def _put_kind(self, kind: str) -> None:
        q = self.draft[self.selected]
        before, labels = q.get("kind"), dict(q.get("value_labels") or {})
        q["kind"], self.codes = kind, None
        if kind != "multiple_choice":
            q.pop("none_option", None)
        if kind not in CHOICE_KINDS:
            q.pop("options", None)
        else:
            q.setdefault("options", [])
        if kind not in SCALE_KINDS:
            for name in ("value_labels", "scale_id", "missing_options", "min_label", "max_label"):
                q.pop(name, None)
            q["reverse_scored"] = False
        elif kind == "rating_scale":
            q["value_labels"] = labels or {"1": "", "2": "", "3": ""}
        elif before != kind and set(labels) != {str(n) for n in range(1, int(kind[-1]) + 1)}:
            q["value_labels"] = {}
        if kind == "consent":
            q["required"] = True
            q.pop("condition", None)

    # ----------------------------------------------------- codes and labels
    def _scale_editor(self, q: dict, kind: str) -> list[ft.Control]:
        ui = self.app.ui
        library = scale_library(ui.language, self.draft)
        own = kind == "rating_scale"
        pairs = self.codes if self.codes is not None else \
            [[code, label] for code, label in (q.get("value_labels") or {}).items()] if own else \
            [[str(n), (q.get("value_labels") or {}).get(str(n), "")]
             for n in range(1, int(kind[-1]) + 1)]
        cells = []
        longest = max([len(label) for _, label in pairs] or [0])
        room = min(300, max(140, 40 + round(7.2 * longest)))
        for place, (code, label) in enumerate(pairs):
            row: list[ft.Control] = []
            if own:
                row.append(self._field(f"code-{place}", ui.t("q.code"), code, width=76,
                                       change=lambda text, i=place: self._set_code(i, 0, text)))
            row.append(self._field(f"label-{place}", ui.t("q.code.label", code=code or "?"), label,
                                   width=room,
                                   change=lambda text, i=place: self._set_code(i, 1, text)))
            if own:
                row.append(wc.icon_button(ui, ft.Icons.CLOSE, ui.t("q.code.remove", code=code),
                                          lambda e, i=place: self._remove_code(i),
                                          data=f"editor-code-remove-{place}"))
            cells.append(ft.Row(row, spacing=tk.SPACE_1, tight=True))
        found: list[ft.Control] = [
            ft.Row([wc.section_label(ui, ui.t("q.codes")), wc.caption(ui, ui.t("q.codes.body"))],
                   wrap=True, spacing=tk.SPACE_3),
            ft.Row(cells, wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_2)]
        twice = [code for code, _ in pairs if sum(c == code for c, _ in pairs) > 1]
        if twice:
            found.append(wc.notice(ui, ui.t("q.code.twice", code=twice[0]), "warning",
                                   data="editor-code-twice"))
        reuse = [wc.dropdown(ui, ui.t("q.scales_library"), [(i, label) for i, label, _ in library],
                             self.scale_choice, on_select=lambda e: setattr(
                                 self, "scale_choice", e.control.value), width=320,
                             data="editor-scale"),
                 wc.button(ui, ui.t("q.scale.here"), lambda e: self._apply_scale(False),
                           data="editor-scale-apply"),
                 wc.button(ui, ui.t("q.scale.section"), lambda e: self._apply_scale(True),
                           kind="quiet", data="editor-scale-all")]
        if own and len(pairs) < 11:
            reuse.insert(0, wc.button(ui, ui.t("q.code.add"), self._add_code, kind="quiet",
                                      icon=ft.Icons.ADD, data="editor-code-add"))
        found.append(ft.Row(reuse, wrap=True, spacing=tk.SPACE_2,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER))
        return found

    def _pairs(self) -> list[list[str]]:
        q = self.draft[self.selected]
        labels = q.get("value_labels") or {}
        if self.codes is not None:
            return self.codes
        if q.get("kind") == "rating_scale":
            return [[code, label] for code, label in labels.items()]
        return [[str(n), labels.get(str(n), "")] for n in range(1, int(q["kind"][-1]) + 1)]

    def _keep_pairs(self, pairs: list[list[str]]) -> None:
        """The table as it is typed. While two answers have one code it is no
        scale: it stays here, and the scale before it in the draft."""
        q = self.draft[self.selected]
        if len({code for code, _ in pairs}) < len(pairs):
            self.codes = pairs
            return
        self.codes = None
        labels = {code: label for code, label in pairs}
        if q.get("kind") != "rating_scale" and not any(labels.values()):
            labels = {}                             # numbers without labels
        q["value_labels"] = labels

    def _set_code(self, place: int, part: int, text: str) -> None:
        pairs = [list(pair) for pair in self._pairs()]
        pairs[place][part] = text.strip() if part == 0 else text
        was = self.codes is not None
        self._keep_pairs(pairs)
        if was != (self.codes is not None):         # the message about it comes or goes
            self._changed()
            self.app.render()

    def _add_code(self, e=None) -> None:
        pairs = [list(pair) for pair in self._pairs()]
        codes = [int(code) for code, _ in pairs if re.fullmatch(r"-?\d+", code)]
        pairs.append([str(max(codes, default=0) + 1), ""])
        self._keep_pairs(pairs)
        self.app.request_focus(f"editor-label-{len(pairs) - 1}")
        self._done()

    def _remove_code(self, place: int) -> None:
        self._keep_pairs([pair for i, pair in enumerate(self._pairs()) if i != place])
        self._done()

    def _apply_scale(self, all_in_section: bool) -> None:
        section = self.draft[self.selected].get("section", "")
        self._scale_for([i for i, q in enumerate(self.draft) if q.get("section", "") == section]
                        if all_in_section else [self.selected])

    def _scale_for(self, places) -> None:
        """The scale chosen in the library, for these questions. It takes the
        place of the one they had: that can be undone (docs D53)."""
        library = {i: spec for i, _, spec in scale_library(self.app.ui.language, self.draft)}
        spec = library.get(self.scale_choice or "")
        if spec is not None:
            before = self._before()
            self._changed_by(before, "q.did.scale", groups.set_scale(self.draft, places, spec))

    def _changed_by(self, before: Undo, key: str, count: int) -> None:
        """``count`` questions were changed; none: the page says so, and an
        earlier step can still be undone."""
        if count:
            self._did(before, (key, {"questions": count_text(self.app.ui.language, count,
                                                             "questions")}))
        else:
            self.app.status(self.app.t("q.did.nothing"))
            self.app.render()

    # --------------------------------------------------------- more settings
    def _more_settings(self) -> list[ft.Control]:
        ui, q = self.app.ui, self.draft[self.selected]
        page, first = q.get("page", 1), self.selected == 0
        starts = first or self.draft[self.selected - 1].get("page", 1) != page
        rows: list[ft.Control] = [ft.Row([
            self._field("key", ui.t("q.key"), q.get("key"), width=220,
                        change=self._rename_key),
            self._field("section", ui.t("q.section"), q.get("section"), width=260,
                        change=lambda text: self._name_block("section", text)),
            wc.button(ui, ui.t("q.new_section"), self._start_section, kind="quiet",
                      icon=ft.Icons.SEGMENT, data="editor-new-section")],
            wrap=True, spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)]
        pages: list[ft.Control] = []
        if self._paged():
            pages.append(self._field("page-title", ui.t("q.page_title", number=page),
                                     q.get("page_title"), width=320,
                                     change=lambda text: self._name_page(page, text)))
        if not starts:
            pages.append(wc.button(ui, ui.t("q.new_page"), self._start_page, kind="quiet",
                                   icon=ft.Icons.NOTE_ADD_OUTLINED, data="editor-new-page"))
        elif not first:
            pages.append(wc.button(ui, ui.t("q.join_page"), self._join_page, kind="quiet",
                                   icon=ft.Icons.CALL_MERGE, data="editor-join-page"))
        if pages:
            rows.append(ft.Row(pages, wrap=True, spacing=tk.SPACE_3,
                               vertical_alignment=ft.CrossAxisAlignment.CENTER))
        if q.get("kind") in SCALE_KINDS:
            missing = q.get("missing_options") or {}
            rows += [
                ft.Row([self._field("scale_id", ui.t("q.scale_id"), q.get("scale_id"), width=220,
                                    hint=ui.t("q.scale_id_hint")),
                        # What "reverse" means is read to its end (docs D53).
                        ft.Container(wc.check_line(
                            ui, ui.t("q.reverse"), bool(q.get("reverse_scored")),
                            on_change=lambda e: self._choose(
                                "reverse_scored", bool(e.control.value)),
                            data="editor-reverse"), expand=True)],
                       spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Row([self._field(f"missing-{code}", ui.t(f"q.missing.{code}"), missing.get(code),
                                    width=340,
                                    change=lambda text, c=code: self._set_missing(c, text))
                        for code in ("DK", "PNA")], wrap=True, spacing=tk.SPACE_3)]
            if q["kind"] != "rating_scale" and not q.get("value_labels"):
                rows.append(ft.Row([self._field(name, ui.t(f"q.anchor.{end}"), q.get(name),
                                                width=300)
                                    for name, end in (("min_label", "min"), ("max_label", "max"))],
                                   wrap=True, spacing=tk.SPACE_3))
        return [ft.Container(ft.Column(rows, spacing=tk.SPACE_3), padding=tk.SPACE_3)]

    def _rename_key(self, text: str) -> None:
        """The rules that look at this question follow its new name."""
        old = self.draft[self.selected].get("key")
        self.draft[self.selected]["key"] = text.strip()
        if old and sum(q.get("key") == old for q in self.draft) == 0:
            for index in logic.dependants(self.draft, old):
                self.draft[index]["condition"]["question"] = text.strip()

    def _block(self) -> range:
        """The questions around this one that stand in the same section."""
        name = self.draft[self.selected].get("section", "")
        first = last = self.selected
        while first > 0 and self.draft[first - 1].get("section", "") == name:
            first -= 1
        while last + 1 < len(self.draft) and self.draft[last + 1].get("section", "") == name:
            last += 1
        return range(first, last + 1)

    def _name_block(self, name: str, text: str) -> None:
        for index in self._block():
            self.draft[index][name] = text

    def _start_section(self, e=None) -> None:
        names, name = {q.get("section") for q in self.draft}, self.app.t("q.new_section_name")
        number = 1
        while (made := name if number == 1 else f"{name} {number}") in names:
            number += 1
        for index in range(self.selected, self._block().stop):
            self.draft[index]["section"] = made
        self.app.request_focus("editor-section")
        self._done()

    def _name_page(self, page: int, text: str) -> None:
        for q in self.draft:
            if q.get("page", 1) == page:
                q["page_title"] = text

    def _start_page(self, e=None) -> None:
        page = self.draft[self.selected].get("page", 1)
        for q in self.draft[self.selected:]:
            if q.get("page", 1) == page:
                q["page_title"] = ""
            q["page"] = q.get("page", 1) + 1
        self._done()

    def _join_page(self, e=None) -> None:
        page = self.draft[self.selected].get("page", 1)
        title = self.draft[self.selected - 1].get("page_title", "")
        for q in self.draft[self.selected:]:
            if q.get("page", 1) == page:
                q["page_title"] = title
            q["page"] = q.get("page", 1) - 1
        self._done()

    def _set_missing(self, code: str, text: str) -> None:
        q = self.draft[self.selected]
        missing = {c: label for c, label in (q.get("missing_options") or {}).items() if c != code}
        if text.strip():
            missing[code] = text
        q["missing_options"] = missing

    # ------------------------------------------------------------- the rules
    def _name(self, index: int, most: int = 60) -> str:
        prompt = self.draft[index].get("prompt") or self.draft[index].get("key", "")
        return f"{index + 1}. {prompt[:most]}{'…' if len(prompt) > most else ''}"

    def _answer_name(self, question: dict, value) -> str:
        ui = self.app.ui
        if question.get("kind") == "yes_no":
            return {"Yes": ui.t("common.yes"), "No": ui.t("common.no")}.get(str(value), str(value))
        number = logic.as_number(value)
        code = str(int(number)) if number is not None and number.is_integer() else str(value)
        label = (question.get("value_labels") or {}).get(code)
        return f"{code} ({label})" if label else code

    def _rule_editor(self, index: int, prefix: str = "editor") -> list[ft.Control]:
        """*Show only when*: an earlier question, and which answer to it."""
        ui, rule = self.app.ui, self.draft[index].get("condition") or {}
        place = {q.get("key"): i for i, q in reversed(list(enumerate(self.draft[:index])))}
        offered = [(q["key"], self._name(i, 48)) for i, q in enumerate(self.draft[:index])
                   if q.get("kind") in logic.PARENTS and q.get("key") and place[q["key"]] == i]
        now = rule.get("question", "")
        if now and now not in dict(offered):
            offered.append((now, now))
        found = [wc.dropdown(ui, ui.t("q.condition"),
                             [("-", ui.t("q.condition_always")), *offered], now or "-",
                             on_select=lambda e: self._set_rule(
                                 index, "question",
                                 "" if e.control.value == "-" else e.control.value),
                             width=330, data=f"{prefix}-condition")]
        if not now:
            return found
        parent = self.draft[place[now]] if now in place else {}
        signs = ("equals", "not_equals") if parent.get("kind") in {"single_choice", "yes_no"} \
            else tuple(logic.SIGNS)
        found.append(wc.dropdown(
            ui, ui.t("q.condition_operator"),
            [(name, f"{logic.SIGNS[name]}  {ui.t(f'q.operator.{name}')}") for name in signs],
            rule.get("operator", "equals"),
            on_select=lambda e: self._set_rule(index, "operator", e.control.value), width=160,
            data=f"{prefix}-condition-operator"))
        answers = logic.answers_of(parent)
        value = "" if rule.get("value") is None else rule.get("value")
        if answers:
            number = logic.as_number(value)
            shown = str(int(number)) if parent["kind"] in logic.RATING and number is not None \
                and number.is_integer() else str(value)
            found.append(wc.dropdown(
                ui, ui.t("q.condition_value"),
                [(a, self._answer_name(parent, a)) for a in answers], shown,
                on_select=lambda e: self._set_rule(index, "value", e.control.value), width=210,
                data=f"{prefix}-condition-value"))
        else:
            field = wc.text_field(ui, ui.t("q.condition_value"), str(value), width=160,
                                  on_change=lambda e: self._type_rule(index, e.control.value),
                                  data=f"{prefix}-condition-value")
            field.key, field.on_blur = f"{prefix}-condition-value", self._left
            found.append(field)
        return found

    def _set_rule(self, index: int, name: str, value) -> None:
        q = self.draft[index]
        if name == "question":
            if value:
                parent = next(p for p in self.draft if p.get("key") == value)
                answers = logic.answers_of(parent)
                q["condition"] = {"question": value, "operator": "equals",
                                  "value": answers[0] if answers else ""}
            else:
                q.pop("condition", None)
        else:
            q["condition"] = {**q["condition"], name: value}
        self._done()

    def _type_rule(self, index: int, value) -> None:
        self.draft[index]["condition"] = {**self.draft[index]["condition"], "value": value or ""}
        self._typed()

    # ================================================================ Logic
    def _logic_view(self, found) -> ft.Control:
        ui = self.app.ui
        wrong = {}
        for p in found:
            if p.key.startswith("rule") or p.key == "consent_rule":
                wrong.setdefault(p.index, []).append(logic.said(p, ui.t))
        never = logic.never_shown(self.draft)
        rows = [self._rule_card(rule, wrong.get(rule.index, []), never)
                for rule in logic.rules(self.draft)]
        free = [(str(i), self._name(i, 70)) for i, q in enumerate(self.draft)
                if i and not q.get("condition") and q.get("kind") != "consent"
                and any(p.get("kind") in logic.PARENTS for p in self.draft[:i])]
        add = [ft.Row([wc.dropdown(ui, ui.t("q.logic.add"), free, None,
                                   on_select=lambda e: self._add_rule(int(e.control.value)),
                                   width=460, data="logic-add")])] if free else []
        return self._scrolling([
            wc.heading(ui, ui.t("q.logic.title"), tk.TYPE_TITLE_S),
            wc.readable(wc.text(ui, ui.t("q.logic.body"), tk.TYPE_BODY, color=ui.p.text_secondary)),
            *(rows or [wc.caption(ui, ui.t("q.logic.none"), data="logic-none")]), *add],
            data="q-logic")

    def _rule_card(self, rule: logic.Rule, wrong: list[str], never: dict) -> ft.Control:
        ui, index = self.app.ui, rule.index
        rule_text = str(self.draft[index]["condition"].get("question", "")) if rule.parent is None \
            else self._name(rule.parent, 90)
        parent = self.draft[rule.parent] if rule.parent is not None else {}
        lines = [wc.text(ui, self._name(index, 110), tk.TYPE_BODY, weight=ft.FontWeight.W_600),
                 wc.text(ui, f"{ui.t('q.logic.shown_if')}  {rule_text}  "
                             f"{logic.SIGNS.get(rule.operator, rule.operator)}  "
                             f"{self._answer_name(parent, rule.value)}", tk.TYPE_BODY,
                         color=ui.p.text_secondary, data=f"logic-text-{index}")]
        messages = list(wrong)
        if not wrong and index in never:
            messages.append(ui.t("q.logic.never") if never[index] is None else
                            ui.t("q.logic.never_after", number=never[index] + 1))
        if self.rule_open == index:
            lines.append(ft.Row(self._rule_editor(index, "logic"), wrap=True, spacing=tk.SPACE_3))
        if messages:
            lines.append(wc.text(ui, " ".join(messages), tk.TYPE_BODY, color=ui.p.warning,
                                 data=f"logic-problem-{index}"))
        actions = [wc.button(ui, ui.t("q.logic.done" if self.rule_open == index
                                      else "q.logic.change"),
                             lambda e: self._open_rule(None if self.rule_open == index else index),
                             kind="quiet", icon=ft.Icons.EDIT_OUTLINED,
                             data=f"logic-change-{index}"),
                   wc.button(ui, ui.t("q.logic.open", number=index + 1),
                             lambda e: self._open_question(index), kind="quiet",
                             icon=ft.Icons.ARROW_FORWARD, data=f"logic-open-{index}")]
        if rule.parent is not None:
            actions.append(wc.button(ui, ui.t("q.logic.open", number=rule.parent + 1),
                                     lambda e, i=rule.parent: self._open_question(i), kind="quiet",
                                     icon=ft.Icons.ARROW_FORWARD, data=f"logic-parent-{index}"))
        actions.append(wc.button(ui, ui.t("q.condition_always"),
                                 lambda e: self._set_rule(index, "question", ""), kind="quiet",
                                 icon=ft.Icons.CLOSE, data=f"logic-remove-{index}"))
        return ft.Container(ft.Column([*lines, ft.Row(actions, wrap=True, spacing=tk.SPACE_1)],
                                      spacing=tk.SPACE_1),
                            bgcolor=ui.p.surface, border=ft.Border.all(
                                1, ui.p.warning if messages else ui.p.border),
                            border_radius=ui.radius("card"), padding=tk.SPACE_3,
                            data=f"logic-rule-{index}", key=f"logic-rule-{index}")

    def _open_rule(self, index: int | None) -> None:
        self.rule_open = index
        self.app.render()

    def _open_question(self, index: int) -> None:
        self.mode = "build"
        self._go(index)

    def _add_rule(self, index: int) -> None:
        """The nearest question before it that a rule can look at."""
        parent = next(q for q in reversed(self.draft[:index]) if q.get("kind") in logic.PARENTS)
        self.rule_open = index
        self._set_rule(index, "question", parent["key"])

    # ============================================================== Preview
    def _preview_view(self, found) -> ft.Control:
        ui = self.app.ui
        phone = self.preview_width == "phone"
        room = max(280, self.app.content_width - 2 * tk.SPACE_5)
        width = min(PHONE if phone else DESKTOP, room)
        key = (json.dumps(self.draft, ensure_ascii=False, sort_keys=True), ui.language,
               ui.p.surface, width, self.app.text_scale)
        if self._form is None or self._form[0] != key:
            form = RespondentForm(ui, logic.usable(self.draft), lambda: None,
                                  width=width - 2 * tk.SPACE_5, data="q-preview-form")
            form.update = lambda: self.app.update_hosted(form.control)
            self._form = key, form
        self.hosted_now.append(self._form[1].control)
        paper: list[ft.Control] = [
            wc.heading(ui, self.title or ui.t("q.untitled"), tk.TYPE_TITLE_M)]
        if self.description.strip():
            paper.append(wc.text(ui, self.description, tk.TYPE_BODY, color=ui.p.text_secondary))
        if not self.draft:
            paper.append(wc.caption(ui, ui.t("q.empty")))
        paper += [self._form[1].control, wc.divider(ui), wc.caption(ui, ui.t("q.preview.end"))]
        controls = ft.Row([
            wc.segmented(ui, [("desktop", ui.t("q.preview_desktop")),
                              ("phone", ui.t("q.preview_phone"))], self.preview_width,
                         self._set_preview_width, data="q-preview-width", compact=True),
            wc.button(ui, ui.t("q.preview.again"), self._again, icon=ft.Icons.REPLAY,
                      data="q-preview-again"),
            wc.button(ui, ui.t("qcol.page.preview"), wc.handler(self._in_browser),
                      icon=ft.Icons.OPEN_IN_BROWSER, disabled=not self.draft,
                      tooltip=ui.t("qcol.page.preview_tip"), data="q-preview-browser"),
            wc.caption(ui, ui.t("q.preview.note"), data="q-preview-note")],
            wrap=True, spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        frame = ft.Container(ft.Column(paper, spacing=tk.SPACE_3,
                                       horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                             width=width, bgcolor=ui.p.surface, padding=tk.SPACE_5,
                             border=ft.Border.all(1, ui.p.border), border_radius=ui.radius("card"),
                             data="q-preview-pane")
        return self._scrolling([controls, ft.Row([frame],
                                                 alignment=ft.MainAxisAlignment.CENTER)])

    # =========================================================== Appearance
    def _appearance_view(self, found) -> ft.Control:
        return self._scrolling([self.look.build()], data="q-appearance")

    def _look(self) -> dict:
        """The look that is kept with the draft (docs D57), or with the version
        that was published just now: a look makes no new version."""
        version = self.about.get("based_on") if self.published is not None else None
        key = (self.draft_id, version, id(self.about.get("appearance")), tuple(q.get("key") for q in self.draft))
        if self._looked is None or self._looked[0] != key:
            kept = survey_forms.settings(self.app.survey_root, version) if version else self.about.get("appearance")
            self._looked = key, readable(kept, logic.usable(self.draft))
        return self._looked[1]

    def _keep_look(self, look: dict) -> None:
        self._looked = None
        if self.published is not None:
            survey_forms.choose(self.app.survey_root, self.about["based_on"], **look)
            return
        self.about["appearance"] = look
        self._save()

    def _about_look(self) -> About:
        return About(self.title.strip() or self.app.t("q.untitled"), self.description, logic.complete(self.draft), self.about.get("language", ""),
                     information=self.about.get("information"))

    def _set_preview_width(self, value: str) -> None:
        self.preview_width = value
        self.app.render()

    def _again(self, e=None) -> None:
        self._form = None
        self.app.render()

    async def _in_browser(self) -> None:
        """The draft on the page that participants get (docs D56B). It has to
        be complete: the page asks what would be published."""
        found = [p for p in self.problems() if p.key != "confirm"]
        if found:
            self._to_problem(found[0])
            return
        self.feedback = await self.look.show()
        self.app.render()

    # ============================================================ Responses
    def _responses_view(self, found) -> ft.Control:
        return self._scrolling([self._published(mine=True)], data="q-responses")

    def _ask_publish(self, e=None) -> None:
        """What keeps the questionnaire from being published is shown at its
        place; a complete one is confirmed first, because it never changes."""
        found = self.problems()
        if found:
            self._to_problem(found[0])
            return
        ui = self.app.ui
        asks = self._asks_for_much()
        self.app.page.show_dialog(ft.AlertDialog(
            modal=True, scrollable=True,
            title=wc.heading(ui, ui.t("q.publish").rstrip("…"), tk.TYPE_TITLE_S),
            content=ft.Container(ft.Column([wc.text(ui, ui.t("q.publish_confirm"), tk.TYPE_BODY_L), *asks], spacing=tk.SPACE_4, tight=True),
                                 width=600 if asks else 480),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: self.app.page.pop_dialog(),
                               kind="quiet"),
                     wc.button(ui, ui.t("q.publish").rstrip("…"), self._publish, kind="primary",
                               data="q-publish-confirm", autofocus=True)]))

    def _asks_for_much(self) -> list[ft.Control]:
        """Questions that ask for what names a person, what would be enough,
        and room for the reason (docs D56C, section 7). It forbids nothing."""
        import survey_least

        ui, found = self.app.ui, survey_least.asks_for(self.draft)
        if not found:
            return []
        rows: list[ft.Control] = [wc.section_label(ui, ui.t("qleast.title")), wc.text(ui, ui.t("qleast.body"), tk.TYPE_BODY)]
        for one in [one for one in found if one.what != "open"]:
            question = self.draft[one.index]
            field = wc.text_field(ui, ui.t("qleast.needed"), (self.about.get("needed") or {}).get(question["key"], ""), data=f"q-least-{question['key']}",
                                  on_change=lambda e, key=question["key"]: self._needed(key, e.control.value or ""))
            field.max_length = 300
            rows.append(ft.Column([wc.text(ui, f"{one.index + 1}. {question['prompt']} — {ui.t(f'qleast.{one.what}')}", tk.TYPE_BODY, weight=ft.FontWeight.W_600),
                                   wc.caption(ui, ui.t(f"qleast.{one.what}.instead")), wc.wide(field)], spacing=tk.SPACE_1))
        if open_ := [str(one.index + 1) for one in found if one.what == "open"]:
            rows.append(ft.Column([wc.text(ui, f"{', '.join(open_)}. {ui.t('qleast.open')}", tk.TYPE_BODY, weight=ft.FontWeight.W_600),
                                   wc.caption(ui, ui.t("qleast.open.instead"))], spacing=tk.SPACE_1))
        return [ft.Column([*rows, wc.caption(ui, ui.t("qleast.not_found"))], spacing=tk.SPACE_3, data="q-least")]

    def _needed(self, key: str, text: str) -> None:
        """What a question is needed for goes with the draft and with the
        version; it is no part of the questionnaire that people see."""
        self.about["needed"] = {**(self.about.get("needed") or {}), key: text}
        if not text.strip():
            self.about["needed"].pop(key)
        self._save()

    def _publish(self, e=None):
        import questionnaire_file
        from survey_storage import create_survey

        try:
            self.app.page.pop_dialog()
        except Exception:
            pass
        root, family = self.app.survey_root, self.about.get("family")
        about = {name: self.about[name] for name in KEPT if self.about.get(name)}
        try:
            with one_window.alone():            # no other window gives this number meanwhile
                if family:
                    about |= {"family": family, "version": questionnaire_file.number(
                        root, self.title, self.description, self.draft, self.about)}
                survey = create_survey(root, self.title, self.description, self.draft, about=about)
        except one_window.Busy:
            self.feedback = (self.app.t("qcol.error.busy"), "danger")
            self.app.render()
            return None
        except (ValueError, OSError) as error:
            self.feedback = (self.app.t("q.invalid", error=error), "danger")
            self.app.render()
            return None
        # The next file for participants looks as it was chosen for the draft.
        with contextlib.suppress(OSError, sqlite3.Error):
            survey_forms.choose(root, survey.survey_id, **self._look(), **({"information": self.about["information"]} if self.about.get("information") else {}))
        # Published while a project is open: the form belongs to that project.
        try:
            self.app.projects.link_questionnaire(survey.survey_id, survey.title, "published")
        except Exception:
            pass   # the questionnaire itself is saved; linking is a convenience
        self.about.update(family=survey.family, based_on=survey.survey_id)
        # The version has it all now; a change starts the next draft.
        if self.draft_id:
            drafts.delete(root, self.draft_id)
        self.published, self.saved, self.undo = survey.version, False, None
        self.mode = "responses"
        self.feedback = (self.app.t("q.publish_ok", title=survey.title), "success")
        self.app.render()
        return survey

    def _new_version(self, survey) -> None:
        """A draft with the questions of a published version, which stays. Its
        look and the information for participants come along."""
        kept = survey_forms.settings(self.app.survey_root, survey.survey_id)
        look = {name: kept[name] for name in ("presentation", "theme", "welcome", "end") if name in kept}
        self.load_draft(list(survey.questions), title=survey.title, description=survey.description,
                        about={**{name: survey.about[name] for name in KEPT
                                  if survey.about.get(name)},
                               **({"appearance": look} if look else {}),
                               **({"information": kept["information"]} if "information" in kept else {}),
                               "family": survey.family, "based_on": survey.survey_id})
        self.app.render()

    def _published(self, *, mine: bool = False) -> ft.Control:
        """The published questionnaires; ``mine``: the versions of the open
        one first."""
        from survey_storage import list_surveys, response_count

        ui, projects = self.app.ui, self.app.projects
        try:
            surveys = list_surveys(self.app.survey_root)
        except OSError:
            surveys = []
        surveys.sort(key=lambda s: (s.about.get("published_at", ""), s.version), reverse=True)
        linked = projects.questionnaire_ids()
        family = self.about.get("family") if mine else None
        parts = [("q.version_of", [s for s in surveys if family and s.family == family])]
        rest = [s for s in surveys if not (family and s.family == family)]
        if projects.active:
            parts += [("q.in_project", [s for s in rest if s.survey_id in linked]),
                      ("q.other_surveys", [s for s in rest if s.survey_id not in linked])]
        else:
            parts.append(("q.other_surveys" if mine else "", rest))
        rows: list[ft.Control] = []
        if mine and not parts[0][1]:
            rows.append(wc.caption(ui, ui.t("q.version_none"), data="q-version-none"))
        for label, group in parts:
            if group and label:
                rows.append(wc.section_label(ui, ui.t(label)))
            shown, rest = wc.first_of(ui, group, 20, opened=self.opened, render=self.app.render,
                                      key=f"{label.replace('.', '-') or 'q-published'}-rest")
            rows += [self._survey_row(s, response_count(self.app.survey_root, s.survey_id)) for s in shown] + rest
        return wc.card(ui, rows or [wc.caption(ui, ui.t("home.saved_none"))],
                       title=ui.t("q.saved_list"), description=ui.t("q.responses.body"),
                       padding=tk.SPACE_4, data="q-published")

    def _survey_row(self, survey, count: int) -> ft.Control:
        """A published version: what it is, and under it what can be done with
        it, in the order of the work: collect, use, go on writing."""
        ui, name = self.app.ui, survey.survey_id
        facts = [ui.t("q.version", number=survey.version),
                 count_text(ui.language, len(survey.questions), "questions"),
                 ui.t("q.collected", count=count)]
        if survey.about.get("restored"):
            facts.insert(1, ui.t("q.restored_on", date=survey.about["restored"].get("on", "")))
        elif survey.about.get("published_at"):
            facts.insert(1, ui.t("q.published_on", date=_when(survey.about["published_at"])))
        # The icon stands beside the title: under it, it would wrap onto a line of its own.
        head = ft.Row([
            ft.Column([wc.text(ui, survey.title, tk.TYPE_BODY, weight=ft.FontWeight.W_600),
                       wc.caption(ui, " · ".join(facts), data=f"survey-facts-{name}")],
                      spacing=0, expand=True),
            wc.icon_button(ui, ft.Icons.SAVE_ALT, ui.t("qfile.save"),
                           lambda e: self.files.ask_save(survey=survey),
                           data=f"save-file-{name}")], spacing=tk.SPACE_2)
        buttons = ft.Row([
            wc.button(ui, ui.t("q.collect"), lambda e: self._collect(survey),
                      icon=ft.Icons.EDIT_NOTE, data=f"collect-{name}"),
            wc.button(ui, ui.t("qcol.open"), lambda e: self.given_out.visit(survey),
                      icon=ft.Icons.OUTGOING_MAIL, tooltip=ui.t("qcol.open_tip"),
                      data=f"give-out-{name}"),
            wc.button(ui, ui.t("q.analyze_responses"), lambda e: self._analyze(survey),
                      kind="quiet", icon=ft.Icons.QUERY_STATS, disabled=count == 0,
                      tooltip=None if count else ui.t("q.no_responses_yet"),
                      data=f"analyze-{name}"),
            wc.button(ui, ui.t("q.export_responses"), wc.handler(self._export, survey),
                      kind="quiet", icon=ft.Icons.FILE_DOWNLOAD_OUTLINED, disabled=count == 0,
                      data=f"export-responses-{name}"),
            wc.button(ui, ui.t("q.new_version"), lambda e: self._new_version(survey), kind="quiet",
                      icon=ft.Icons.CONTENT_COPY, tooltip=ui.t("q.new_version_tip"),
                      data=f"new-version-{name}")], wrap=True, spacing=tk.SPACE_1)
        return ft.Container(ft.Column([head, *alike_notices(ui, survey), buttons], spacing=tk.SPACE_1),
                            data=f"survey-{name}",
                            key=f"survey-{name}", padding=ft.Padding.symmetric(vertical=tk.SPACE_2))

    # -------------------------------------------------- a response, by hand
    def _collect(self, survey) -> None:
        """The form in which a response is given (:class:`RespondentForm`)."""
        from survey_storage import submit_response

        app, ui = self.app, self.app.ui
        message = ft.Text("", size=ui.size(13), color=ui.p.danger)
        form = RespondentForm(ui, survey.questions, app.page.update, width=540)

        def submit(e=None):
            try:
                submit_response(app.survey_root, survey.survey_id, form.answers)
            except ValueError as error:
                wc.set_text(message, str(error))
                app.page.update()
                return
            app.page.pop_dialog()
            self.feedback = (ui.t("run.done"), "success")
            app.render()

        holder = ft.Column([form.control], scroll=ft.ScrollMode.AUTO, height=460, width=560)
        app.page.show_dialog(ft.AlertDialog(
            title=wc.heading(ui, survey.title, tk.TYPE_TITLE_S),
            content=ft.Column([holder, message], tight=True),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(),
                               kind="quiet"),
                     wc.button(ui, ui.t("q.collect"), submit, kind="primary",
                               data="collect-submit")]))
        self._collect_state = (form.answers, submit)

    async def _export(self, survey) -> None:
        from survey_storage import export_survey_responses

        app = self.app

        def codebook(csv_path: Path) -> Path:
            return csv_path.with_name(csv_path.stem + "_codebook.json")

        def write(csv_path: Path) -> Path:
            return export_survey_responses(app.survey_root, survey.survey_id, csv_path)[0]

        outcome = await app.save_file(
            app.t("q.export_responses"), f"{survey.survey_id}_responses.csv", "csv", write,
            announce=lambda path: app.t("q.exported", path=path, codebook=codebook(path).name))
        self.feedback = (outcome.message, outcome.tone)
        app.render()

    def _analyze(self, survey) -> None:
        """Analyze collected responses as their own, explicitly named dataset.

        The dataset in use is never replaced without asking: in a project it
        stays among the project's data sources; without one, the researcher
        is told that it will be closed."""
        from survey_storage import response_table

        app, s = self.app, self.app.session
        try:
            table = response_table(app.survey_root, survey.survey_id,
                                   selected=app.t("answers.value.selected"),
                                   unselected=app.t("answers.value.unselected"))
        except (OSError, ValueError) as error:
            self.feedback = (app.t("data.load_failed", error=error), "danger")
            app.render()
            return
        name = app.t("responses.name", title=survey.title)
        same = s.dataset_origin == "survey" and s.dataset_survey_id == survey.survey_id
        if not s.has_data or same:
            self._use_responses(survey, table, name)
            return
        ui = app.ui

        def use(e=None):
            app.page.pop_dialog()
            self._use_responses(survey, table, name)

        body = ui.t("responses.body_project" if app.projects.active else "responses.body_alone",
                    name=name, current=source_name(ui.language, s.source_name),
                    count=len(table.frame))
        app.page.show_dialog(ft.AlertDialog(
            modal=True,
            title=wc.heading(ui, ui.t("responses.title", title=survey.title), tk.TYPE_TITLE_S),
            content=ft.Container(wc.text(ui, body, tk.TYPE_BODY), width=500),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(),
                               kind="quiet", data="responses-cancel"),
                     wc.button(ui, ui.t("responses.use"), use, kind="primary",
                               icon=ft.Icons.QUERY_STATS, data="responses-use")]))

    def _use_responses(self, survey, table, name: str) -> None:
        """The responses as the dataset, with the questions as its labels and
        the questions with several answers as the questionnaire defines them."""
        app, s = self.app, self.app.session
        s.set_dataset(table.frame, name, origin="survey", survey_id=survey.survey_id)
        s.set_metadata(table.metadata)
        s.offer_sets(table.response_sets)
        for made in table.response_sets:        # their columns hold codes by definition
            for column in made.columns:
                if s.variables[column].confirmed == "unknown":
                    s.confirm_level(column, "nominal", "answers")
        app.pages["analyze"].reset()
        app.status(app.t("responses.loaded", name=name, count=len(table.frame)), "success")
        app.navigate("data")


def alike_notices(ui, survey) -> list[ft.Control]:
    """What is said of a published version with answers that look the same
    (``same_look``): it was published before this was asked for."""
    return [wc.notice(ui, ui.t("q.alike", number=pair.index + 1, first=pair.first, second=pair.second,
                               label=same_look.look(pair.texts[0])), "warning",
                      data=f"q-alike-{survey.survey_id}") for pair in same_look.in_questions(survey.questions)[:3]]


def _when(moment: str) -> str:
    """The local date and time of a moment that was kept in UTC."""
    try:
        return f"{datetime.fromisoformat(moment).astimezone():%Y-%m-%d %H:%M}"
    except ValueError:
        return ""
