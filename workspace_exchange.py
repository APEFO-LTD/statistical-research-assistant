"""Saving a questionnaire as a file and opening one (docs D46).

The dialogs of the questionnaire page around ``questionnaire_file``: what is
in the file, whether it may be passed on, what a file from somebody else
holds, and what the researcher has to confirm before publishing it.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import uuid

import flet as ft

import app_identity
import questionnaire_file as qf
import questionnaire_logic as logic
import workspace_components as wc
import workspace_tokens as tk
from workspace_text import count_text

# Languages by their own names; the file has the code.
LANGUAGES = {"en": "English", "lv": "Latviešu", "ru": "Русский", "de": "Deutsch",
             "lt": "Lietuvių", "et": "Eesti", "pl": "Polski", "uk": "Українська",
             "fr": "Français", "es": "Español"}
LISTED = 6                   # so many findings are named in the summary, the others counted


class QuestionnaireFiles:
    def __init__(self, page):
        self.builder = page

    @property
    def app(self):
        return self.builder.app

    # ------------------------------------------------------------------ save
    def ask_save(self, e=None, *, survey=None) -> None:
        """Before saving: what the file holds, and whether it may be passed on.
        Nothing is chosen for the researcher."""
        app, ui, builder = self.app, self.app.ui, self.builder
        if survey is None and builder.published is not None:
            survey = self._own(builder.about.get("based_on"))
        about = survey.about if survey is not None else builder.about
        chosen = {"rights": "", "note": "", "language": about.get("language", "")}

        def ready() -> bool:
            return bool(chosen["rights"]) and (chosen["rights"] != "permission"
                                               or bool(chosen["note"].strip()))

        async def save(e=None):
            app.page.pop_dialog()
            await self._save(survey, chosen)

        def changed(name, value):
            chosen[name] = value or ""
            note.visible = chosen["rights"] == "permission"
            button.disabled = not ready()
            app.page.update()

        note = wc.text_field(ui, ui.t("qfile.rights_note"), "", width=520, data="qfile-note",
                             on_change=lambda e: changed("note", e.control.value))
        note.visible = False
        button = wc.button(ui, ui.t("qfile.save"), save, kind="primary", icon=ft.Icons.SAVE_ALT,
                           disabled=True, data="qfile-save")
        rights = ft.RadioGroup(
            value=None, data="qfile-rights",
            on_change=lambda e: changed("rights", e.control.value),
            content=ft.Column([ft.Radio(value=key, label=ui.t(f"qfile.rights.{key}"),
                                        label_style=ft.TextStyle(size=ui.size(14),
                                                                 color=ui.p.text))
                               for key in qf.RIGHTS], spacing=0))
        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("qfile.save").rstrip("…"), tk.TYPE_TITLE_S),
            content=ft.Container(ft.Column([
                wc.text(ui, ui.t("qfile.save_body"), tk.TYPE_BODY),
                wc.notice(ui, ui.t("qfile.rights_warning"), "warning"),
                wc.section_label(ui, ui.t("qfile.rights")), rights, note,
                wc.dropdown(ui, ui.t("qfile.language"),
                            [("-", ui.t("qfile.language.none")), *LANGUAGES.items()],
                            chosen["language"] or "-", width=260, data="qfile-language",
                            on_select=lambda e: changed(
                                "language", "" if e.control.value == "-" else e.control.value))],
                spacing=tk.SPACE_3, tight=True), width=560), scrollable=True,
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(),
                               kind="quiet", data="qfile-cancel", autofocus=True), button]))

    def _own(self, survey_id):
        from survey_storage import get_survey

        try:
            return get_survey(self.app.survey_root, str(survey_id))
        except (OSError, ValueError):
            return None

    async def _save(self, survey, chosen: dict) -> None:
        app, builder = self.app, self.builder
        more = {"language": chosen["language"], "rights": chosen["rights"],
                "note": chosen["note"] if chosen["rights"] == "permission" else "",
                "program": f"{app_identity.PRODUCT} {app_identity.build_info().version}"}
        if survey is not None:
            data, name = qf.of_survey(survey, **more), qf.file_name(survey.title, survey.version)
        else:
            # From here on the draft and the file are the same questionnaire:
            # both sides see it when their versions differ later.
            builder.about.setdefault("family", uuid.uuid4().hex)
            if chosen["language"]:
                builder.about["language"] = chosen["language"]
            builder._save()
            data = qf.contents(builder.title, builder.description, builder.draft,
                               about=builder.about, **more)
            name = qf.file_name(builder.title)
        outcome = await app.save_file(app.t("qfile.save").rstrip("…"), name, "json",
                                      lambda path: qf.write(path, data),
                                      announce=lambda path: app.t("qfile.saved", path=path))
        builder.feedback = (outcome.message, outcome.tone)
        app.render()

    # ------------------------------------------------------------------ open
    def open_picked(self, file) -> None:
        """A file from the Open dialog: its bytes in a browser, its path here."""
        data = getattr(file, "bytes", None)
        self.open(data if data else str(getattr(file, "path", "") or ""),
                  str(getattr(file, "name", "") or ""))

    def open(self, source, name: str = "") -> None:
        app = self.app
        try:
            reading = qf.read(source)
        except qf.QuestionnaireFileError as error:
            self._refused(app.t(f"qfile.error.{error.key}", **error.values))
            return
        except OSError as error:
            self._refused(str(error))
            return
        self._ask_open(reading, name or Path(str(source)).name)

    def _refused(self, reason: str) -> None:
        self.builder.feedback = (self.app.t("qfile.error", reason=reason), "danger")
        self.app.status(self.builder.feedback[0], "danger")
        self.app.render()

    def summary(self, reading: qf.Reading) -> list[ft.Control]:
        """What the file says, what it does not, and what stands in the way."""
        ui, t, items = self.app.ui, self.app.t, reading.questions
        scales = {(q["kind"], tuple((q.get("value_labels") or {}).items())) for q in items
                  if q.get("value_labels")}
        what = t("qfile.what.published", version=reading.version,
                 date=reading.published_at[:10] or "—") if reading.version else \
            t("qfile.what.draft")
        lines = [
            wc.heading(ui, reading.title or t("q.untitled"), tk.TYPE_TITLE_S, data="qfile-title"),
            wc.text(ui, t("qfile.what.parts",
                          questions=count_text(ui.language, len(items), "questions"),
                          rules=sum(bool(q.get("condition")) for q in items),
                          pages=len({q.get("page", 1) for q in items}),
                          sections=len({q["section"] for q in items if q.get("section")}),
                          scales=len(scales), reverse=sum(bool(q.get(qf.SCORED)) for q in items)),
                    tk.TYPE_BODY, data="qfile-parts"),
            wc.caption(ui, " · ".join(filter(None, [
                what, LANGUAGES.get(reading.language, reading.language),
                t("qfile.what.made", program=reading.made_with) if reading.made_with else ""])))]
        if reading.source.get("instrument"):
            lines.append(wc.caption(ui, t("qfile.what.source", name=reading.source["instrument"])))
        rights = t("qfile.rights_unsaid")
        if reading.rights:
            said = t(f"qfile.rights.{reading.rights['statement']}")
            note = reading.rights.get("note")
            rights = t("qfile.rights_said", statement=f"{said} ({note})" if note else said)
        lines.append(wc.text(ui, rights, tk.TYPE_BODY, data="qfile-rights-said"))
        state = {True: ("yes", "success"), False: ("no", "danger"), None: ("unknown", "warning")}
        key, tone = state[reading.intact]
        lines.append(wc.notice(ui, t(f"qfile.intact.{key}"), tone, data="qfile-intact"))
        standing, values = qf.standing(self.app.survey_root, reading)
        if standing != "new":
            lines.append(wc.notice(ui, t(f"qfile.standing.{standing}", **values), "info",
                                   data="qfile-standing"))
        left = []
        for part, place, name in reading.left_out:
            of = part == "field" and place is not None
            left.append(t(f"qfile.left.{part}{'_of' if of else ''}", name=name,
                          number=(place + 1 if part in ("field", "rule") else place)
                          if place is not None else ""))
        lines += self._listed("qfile.left_title", left, "qfile-left")
        wrong = []
        for problem in reading.problems():
            text = logic.said(problem, t)
            wrong.append(text if problem.index is None else
                         t("qfile.problem", number=problem.index + 1, text=text))
        lines += self._listed("qfile.problems_title", wrong, "qfile-problems")
        lines.append(wc.caption(ui, t("qfile.read_then")))
        return lines

    def _listed(self, title: str, found: list[str], data: str) -> list[ft.Control]:
        if not found:
            return []
        shown = [f"• {text}" for text in found[:LISTED]]
        if len(found) > LISTED:
            shown.append(self.app.t("qfile.left_more", count=len(found) - LISTED))
        return [wc.notice(self.app.ui, "\n".join(shown), "warning", title=self.app.t(title),
                          data=data)]

    def _ask_open(self, reading: qf.Reading, name: str) -> None:
        app, ui = self.app, self.app.ui

        def open_draft(e=None):
            app.page.pop_dialog()
            self.builder.confirm_replace(reading.title, len(reading.questions),
                                         lambda: self._open(reading, name))

        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("qfile.read_title"), tk.TYPE_TITLE_S),
            content=ft.Container(ft.Column(self.summary(reading), spacing=tk.SPACE_2, tight=True),
                                 width=620, data="qfile-summary"), scrollable=True,
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(),
                               kind="quiet", data="qfile-open-cancel", autofocus=True),
                     wc.button(ui, ui.t("qfile.read_open"), open_draft, kind="primary",
                               data="qfile-open")]))

    def _open(self, reading: qf.Reading, name: str) -> None:
        app, builder = self.app, self.builder
        builder.load_draft(reading.questions, title=reading.title, description=reading.description,
                           origin=name, about=qf.draft_about(reading))
        builder.selected, builder.outline_shown = None, False      # what has to be confirmed
        builder._save()
        builder.feedback = (app.t("qfile.opened", title=reading.title or app.t("q.untitled")),
                            "success")
        app.render()

    # --------------------------------------------------------------- confirm
    def confirmations(self) -> list[ft.Control]:
        """What the researcher confirms of a questionnaire from a file: what
        the sender confirmed counts for the sender."""
        asked = self.builder.about.get("imported") and self._asked()
        if not asked:
            return []
        ui, open_ = self.app.ui, set(self.builder.about.get("to_confirm") or ())
        return [ft.Container(ft.Column([
            wc.text(ui, ui.t("qfile.confirm_title"), tk.TYPE_BODY, weight=ft.FontWeight.W_600),
            *(wc.check_line(ui, ui.t(f"qfile.confirm.{key}"), key not in open_,
                            on_change=lambda e, k=key: self._confirm(k, bool(e.control.value)),
                            data=f"qfile-confirm-{key}") for key in asked)], spacing=0),
            bgcolor=ui.p.warning_subtle if open_ else ui.p.success_subtle, padding=tk.SPACE_3,
            border_radius=ui.radius("control"), data="qfile-confirm")]

    def _asked(self) -> list[str]:
        """Of a version that was published from the file, nothing is asked."""
        about = self.builder.about
        confirmed = about["imported"].get("confirmed") or []
        return [key for key in ("version", "scoring", "rights")
                if key in confirmed or key in (about.get("to_confirm") or ())]

    def _confirm(self, key: str, value: bool) -> None:
        about = self.builder.about
        still, done = about.get("to_confirm") or [], about["imported"].get("confirmed") or []
        about["to_confirm"] = [k for k in still if k != key] + ([] if value else [key])
        about["imported"]["confirmed"] = [k for k in done if k != key] + ([key] if value else [])
        about["imported"]["confirmed_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.builder._done()
