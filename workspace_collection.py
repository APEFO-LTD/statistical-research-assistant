"""A published questionnaire as a file for participants (docs D56B): the page
on which the researcher makes the key, writes what participants are told (docs
D56C), chooses how it looks (docs D57), saves the file, takes the answers that
came back, and goes on to the analysis.

Six steps stand under each other, and each says what is missing before it; the
last one is the care of the answers (docs D56C).
Editing is somewhere else: what is here belongs to one published version,
which never changes. Nothing is sent by the program, and nothing is online.

The work is done by ``survey_keys``, ``survey_collection``, ``survey_form``
and ``survey_responses``; here are only the screen and the dialogs.
"""

from __future__ import annotations

import asyncio
from datetime import date
from pathlib import Path
import sqlite3

import flet as ft

import app_identity
import survey_forms
from workspace_appearance import About, AppearanceView, beyond_said, readable
from workspace_care import CareStep
import workspace_components as wc
import workspace_handbook
import workspace_tokens as tk
from workspace_exchange import LANGUAGES
from workspace_information import InformationStep

SHOWN = 8                       # so many refused files are listed at first
WHERE = ("1", "2", "3", "4")    # qcol.page.where.<n>


class CollectionView:
    """The page of one published version (``survey_id``), when it is open."""

    def __init__(self, page):
        self.builder = page
        self.survey_id = ""
        self.opened_keys: dict[str, object] = {}     # for as long as the program runs
        self.told = InformationStep(self)
        self.care = CareStep(self)
        self.look = AppearanceView(self.app, self._about_look, self._look, self._keep_look, published=True)
        self._reset()

    def _reset(self) -> None:
        self.said: dict[str, tuple[str, str]] = {}   # {step: (message, tone)}
        self.copy_at: dict[str, str] = {}            # where the copy of a key was saved just now
        self.copy_password = ""
        self.language = self.returns = ""
        self.asks_in: str | None = None              # language of the questions; None: as the questionnaire says
        self.rights = self.once_more = False         # once_more: the saved page is made again
        self.report = None                           # survey_responses.Report, not stored yet
        self.busy = ""
        self.all_refused = False
        self.expanded: set[str] = set()
        self.designing = False                       # the look is on the page
        self._kept_look: dict | None = None
        self.told.reset()
        self.care.reset()
        self.look.said = None

    @property
    def app(self):
        return self.builder.app

    # ----------------------------------------------------------- open and close
    def visit(self, survey) -> None:
        """Show the page of a published version."""
        if survey.survey_id != self.survey_id:
            self._reset()
        self.survey_id = survey.survey_id
        from survey_form import LANGUAGES as SPOKEN

        asks_in = survey.about.get("language", "")
        self.language = self.language or (asks_in if asks_in in SPOKEN else self.app.ui.language)
        self.builder.feedback = None
        self.app.render()

    def close(self, e=None) -> None:
        self.survey_id = ""
        self._reset()
        self.app.render()

    def _survey(self):
        from survey_storage import get_survey

        try:
            return get_survey(self.app.survey_root, self.survey_id)
        except (OSError, ValueError):
            return None

    def _collection(self):
        """The one that was made last; earlier ones keep their keys, and
        their files are still taken."""
        found, _ = self._collections()
        return found[-1] if found else None

    def _collections(self) -> tuple[list, list]:
        """Those of this version, and those that stand here though their
        participants answered another one (an early trial version did that)."""
        import survey_collection as sc

        survey, right, wrong = self._survey(), [], []
        for one in sc.of_survey(self.app.survey_root, self.survey_id):
            (right if sc.belongs(one, survey) else wrong).append(one)
        return right, wrong

    def key_of(self, identifier: str):
        import survey_keys as keys

        if identifier not in self.opened_keys:
            key = keys.kept(identifier)
            if key is None:
                return None
            self.opened_keys[identifier] = key
        return self.opened_keys[identifier]

    def _fitting_key(self, collection):
        """The key of this collection, or None: also when the store holds
        another one under its name."""
        import survey_keys as keys

        key = self.key_of(collection.id)
        return key if key is not None and keys.public_text(key) == collection.public_key else None

    def _say(self, step: str, key: str, tone: str = "danger", **values) -> None:
        self.said[step] = (self.app.t(key, **values), tone)
        self.app.status(self.said[step][0], tone)
        self.app.render()

    # -------------------------------------------------------------------- build
    def build(self) -> ft.Control:
        import survey_collection as sc
        from survey_storage import response_count

        app, ui = self.app, self.app.ui
        survey = self._survey()
        if survey is None:
            self.survey_id = ""
            return self.builder.build()
        if self.designing:
            return self._designing(survey)
        collection = self._collection()
        count = response_count(app.survey_root, survey.survey_id)
        files = len(sc.origins(app.survey_root, survey.survey_id))
        how = ui.t("qcol.how", here=count - files, files=files)
        head = ft.Row([
            wc.icon_button(ui, ft.Icons.ARROW_BACK, ui.t("qcol.back"), self.close, data="qcol-back"),
            wc.heading(ui, ui.t("qcol.title"), tk.TYPE_TITLE_L),
            wc.chip(ui, ui.t("qcol.experimental"), "warning", icon=ft.Icons.SCIENCE_OUTLINED,
                    data="qcol-experimental"),
            *([link] if (link := workspace_handbook.link(app)) else [])],
            wrap=True, spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        about = wc.facts(ui, [
            (ui.t("qcol.fact.questionnaire"), survey.title, "qcol-title"),
            (ui.t("qcol.fact.version"), str(survey.version), "qcol-version"),
            (ui.t("qcol.fact.responses"), f"{count} ({how})" if count else "0", "qcol-count")],
            data="qcol-facts")
        body = [head, about,
                wc.notice(ui, ui.t("qcol.notice"), "warning", title=ui.t("qcol.notice_title"),
                          data="qcol-notice"),
                self._key_step(survey, collection), self.told.build(survey, 2, collection is not None and collection.ready),
                self._page_step(survey, collection),
                self._import_step(survey, collection), self._analysis_step(survey, count, how), self.care.build(survey, 6, count)]
        return app.constrained(ft.Column(body, spacing=tk.SPACE_4,
                                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    # ----------------------------------------------------------------- the look
    def _look(self) -> dict:
        """The look of the next file: what was chosen for this version, else
        that of the version before, else the one that it always had."""
        if self._kept_look is None:
            from survey_storage import get_survey, list_surveys

            root = self.app.survey_root
            survey, kept = get_survey(root, self.survey_id), survey_forms.settings(root, self.survey_id)
            if "theme" not in kept:
                before = [one for one in list_surveys(root) if one.family == survey.family and one.version < survey.version]
                for one in sorted(before, key=lambda one: one.version, reverse=True):
                    if "theme" in (earlier := survey_forms.settings(root, one.survey_id)):
                        kept = earlier
                        break
            self._kept_look = readable(kept, list(survey.questions), before=True)
        return self._kept_look

    def _keep_look(self, look: dict) -> None:
        self._kept_look = look
        survey_forms.choose(self.app.survey_root, self.survey_id, **look)

    def _about_look(self) -> About:
        survey = self._survey()
        information = self.told.now(survey)
        return About(survey.title, survey.description, list(survey.questions), self._asks_in(survey), self.returns, self.language,
                     information if information["fields"] or information["choices"] else None)

    def design(self, e=None) -> None:
        self.designing = True
        self.app.render()

    def _designing(self, survey) -> ft.Control:
        ui = self.app.ui

        def back(e=None):
            self.designing, self.look.said = False, None
            self.app.render()

        head = ft.Row([wc.icon_button(ui, ft.Icons.ARROW_BACK, ui.t("qlook.back"), back, data="qlook-back"),
                       wc.heading(ui, ui.t("qlook.title"), tk.TYPE_TITLE_L), wc.caption(ui, ui.t("qcol.recover.version", title=survey.title, version=survey.version))],
                      wrap=True, spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        return self.app.constrained(ft.Column([head, self.look.build()], spacing=tk.SPACE_4, horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    def _look_line(self) -> ft.Control:
        """How the next file will look, in a line, and the way to change it."""
        ui, look = self.app.ui, self._look()
        ways = dict.fromkeys([look["presentation"]["way"], *look["presentation"]["sections"].values()])
        return ft.Row([wc.text(ui, f"{ui.t('qlook.title')}: {', '.join(ui.t(f'qlook.way.{way}') for way in ways)} · {look['theme']['name']}", tk.TYPE_BODY, data="qcol-look"),
                       wc.button(ui, ui.t("qlook.open"), self.design, kind="quiet", icon=ft.Icons.PALETTE_OUTLINED, data="qcol-look-open")],
                      wrap=True, spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _told(self, step: str) -> list[ft.Control]:
        if step not in self.said:
            return []
        return [wc.notice(self.app.ui, *self.said[step], data=f"qcol-said-{step}")]

    # ------------------------------------------------------------------- 1. key
    def _key_step(self, survey, collection) -> ft.Control:
        ui = self.app.ui
        have = wc.button(ui, ui.t("qcol.key.have"), action=self.app.open_key_action, kind="quiet",
                         icon=ft.Icons.FILE_OPEN_OUTLINED, data="qcol-key-have")
        misplaced = [*self._misplaced(), *(alike := self._alike(survey))]
        if collection is None and alike:            # nothing new is given out (docs D56B.2)
            return wc.step_card(ui, 1, ui.t("qcol.key"), [*misplaced, ft.Row([have]), *self._told("key")],
                                data="qcol-step-key")
        if collection is None:
            return wc.step_card(ui, 1, ui.t("qcol.key"), [
                *misplaced, wc.text(ui, ui.t("qcol.key.body"), tk.TYPE_BODY),
                ft.Row([wc.button(ui, ui.t("qcol.key.create"), lambda e: self.ask_password(survey),
                                  kind="primary", icon=ft.Icons.KEY, data="qcol-key-create"), have],
                       wrap=True, spacing=tk.SPACE_2), *self._told("key")], data="qcol-step-key")
        if not collection.ready:
            return wc.step_card(ui, 1, ui.t("qcol.key"), self._check_fields(collection),
                                data="qcol-step-key")
        day = _day(collection.state.get("copy_checked_on", ""))
        if self._fitting_key(collection) is None:
            return wc.step_card(ui, 1, ui.t("qcol.key"), [
                wc.text(ui, ui.t("qcol.key.missing"), tk.TYPE_BODY), ft.Row([have]),
                *self._told("key")], data="qcol-step-key")
        import survey_keys as keys

        kept = keys.kept(collection.id) is not None
        content = [*misplaced, *([wc.notice(ui, ui.t("qcol.key.unprotected"), "warning", data="qcol-unprotected")]
                                 if not collection.copy_protected else [])]
        again = wc.button(ui, ui.t("qcol.key.copy_again"), lambda e: self.ask_password(survey, collection),
                          kind="quiet", icon=ft.Icons.SAVE_ALT, tooltip=ui.t("qcol.key.copy_again_tip"),
                          data="qcol-copy-again")
        if collection.state.get("copy_waits"):       # the newer copy was not opened yet
            content += [wc.notice(ui, ui.t("qcol.key.waits", day=_day(collection.state.get("copy_saved_on", ""))),
                                  "warning", data="qcol-copy-waits"), *self._password_and_check(collection)]
        return wc.step_card(ui, 1, ui.t("qcol.key"), [
            *content, *self._told("key"), ft.Row([again, have], wrap=True, spacing=tk.SPACE_2)], state="done",
            data="qcol-step-key", summary=ui.t("qcol.key.done" if kept else "qcol.key.not_kept", day=day))

    def _alike(self, survey) -> list[ft.Control]:
        from workspace_builder import alike_notices

        return alike_notices(self.app.ui, survey)

    def _misplaced(self) -> list[ft.Control]:
        """What an early trial version left here: a key under a version that
        its participants did not answer, and perhaps some of their answers."""
        import survey_collection as sc

        ui, root, shown = self.app.ui, self.app.survey_root, []
        for one in self._collections()[1]:
            place, known = sc.find(root, one.id)
            back, count = sc.belongs(known, place), sc.count(root, one)
            if back and not count:
                continue
            words = [ui.t("qcol.key.misplaced_back" if back else "qcol.key.misplaced", version=one.version)]
            if count:
                words.append(ui.t("qcol.key.misplaced_count", version=one.version, count=count))
            shown.append(wc.notice(ui, "\n".join(words), "warning", data="qcol-misplaced"))
        return shown

    def _check_fields(self, collection) -> list[ft.Control]:
        """The copy was saved: it has to be opened once before anything is
        given out."""
        ui = self.app.ui
        *shown, buttons = self._password_and_check(collection)
        buttons.controls.append(wc.button(ui, ui.t("qcol.key.start_again"), lambda e: self._start_again(collection),
                                          kind="quiet", data="qcol-start-again"))
        return [wc.text(ui, ui.t("qcol.key.check_body"), tk.TYPE_BODY), *shown, buttons, *self._told("key")]

    def _password_and_check(self, collection) -> list[ft.Control]:
        """Where the copy lies, its password, and the buttons."""
        ui, at = self.app.ui, self.copy_at.get(collection.id, "")
        field = wc.text_field(ui, ui.t("qcol.key.open_password"), self.copy_password, width=360,
                              on_change=self._typed_password, data="qcol-check-password")
        field.password = field.can_reveal_password = True
        field.on_submit = wc.handler(self.check_copy)
        buttons = [wc.button(ui, ui.t("qcol.key.check"), wc.handler(self.check_copy), kind="primary",
                             icon=ft.Icons.TASK_ALT, data="qcol-check")] if at else []
        buttons.append(wc.button(ui, ui.t("qcol.key.other_file") if at else ui.t("qcol.key.have"),
                                 action=self.app.open_key_action, kind="quiet" if at else "primary",
                                 data="qcol-check-other"))
        return [*([wc.caption(ui, ui.t("qcol.key.saved", path=at), data="qcol-copy-at"), field] if at else []),
                ft.Row(buttons, wrap=True, spacing=tk.SPACE_2)]

    def _typed_password(self, e) -> None:
        self.copy_password = e.control.value or ""

    def ask_password(self, survey, collection=None) -> None:
        """Two fields and what still keeps the password from being used.
        ``collection``: one that has a copy and gets another."""
        import survey_keys as keys

        app, ui, typed = self.app, self.app.ui, {"one": "", "two": ""}
        left = wc.caption(ui, ui.t("qcol.key.hint"), data="qcol-password-left")

        def problem() -> tuple[str, dict]:
            reason = keys.password_problem(typed["one"])
            if reason:
                return reason, {"count": len(typed["one"]), "least": keys.PASSWORD_LEAST,
                                "most": keys.PASSWORD_MOST}
            return ("", {}) if typed["one"] == typed["two"] else ("differ", {})

        def changed(name):
            def handle(e):
                typed[name] = e.control.value or ""
                reason, values = problem()
                wc.set_text(left, ui.t(f"qcol.key.problem.{reason}", **values) if reason else "✓")
                button.disabled = bool(reason)
                app.page.update()
            return handle

        async def save(e=None):
            if problem()[0]:
                return
            app.page.pop_dialog()
            if collection is None:
                await self.create(survey, typed["one"])
            else:
                await self.save_copy(survey, collection, self.key_of(collection.id), typed["one"], waits=True)

        fields = []
        for name, label in (("one", ui.t("qcol.key.password", least=keys.PASSWORD_LEAST)),
                            ("two", ui.t("qcol.key.again"))):
            field = wc.text_field(ui, label, "", width=440, on_change=changed(name),
                                  data=f"qcol-password-{name}")
            field.password = field.can_reveal_password = True
            field.on_submit = save
            fields.append(field)
        fields[0].autofocus = True
        button = wc.button(ui, ui.t("qcol.key.save"), save, kind="primary", icon=ft.Icons.SAVE_ALT,
                           disabled=True, data="qcol-password-save")
        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("qcol.key.dialog"), tk.TYPE_TITLE_S),
            content=ft.Container(ft.Column([
                wc.text(ui, ui.t("qcol.key.dialog_body"), tk.TYPE_BODY), *fields, left],
                spacing=tk.SPACE_3, tight=True), width=520), scrollable=True,
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(), kind="quiet",
                               data="qcol-password-cancel"), button]))

    async def create(self, survey, password: str) -> None:
        """A key pair, its copy in a file, and the key in the store of this
        computer. Without a saved copy nothing of it stays."""
        import survey_collection as sc
        import survey_keys as keys

        root = self.app.survey_root
        try:
            collection, key = sc.create(root, survey)
        except sc.CollectionError as error:
            self._say("key", f"qcol.error.{error.reason}", **error.values)
            return
        except OSError as error:
            self._say("key", "qcol.import.failed", error=error)
            return
        if not await self.save_copy(survey, collection, key, password):
            sc.discard(root, collection)
            self.app.render()
            return
        self.opened_keys[collection.id] = key
        await asyncio.to_thread(keys.keep, collection.id, key)
        self.app.render()

    async def save_copy(self, survey, collection, key, password: str, *, waits: bool = False) -> bool:
        """The key in a file with this password. ``waits``: there is a copy
        that is known to open; this one is not yet."""
        import survey_collection as sc

        app = self.app
        data = await asyncio.to_thread(sc.copy_data, collection, key, password, survey.title, _program())
        outcome = await app.save_file(
            app.t("qcol.key.save").rstrip("…"), sc.copy_name(survey.title, survey.version, again=waits), "json",
            lambda path: sc.write_copy(path, data), announce=lambda path: app.t("qcol.key.saved", path=path))
        if not outcome.saved:
            self.said["key"] = (outcome.message, outcome.tone)
            app.render()
            return False
        sc.note(app.survey_root, collection, copy_saved_on=date.today().isoformat(), **({"copy_waits": True} if waits
                                                                                        else {}))
        self.copy_at[collection.id], self.copy_password = str(outcome.path), ""
        self.said.pop("key", None)
        app.render()
        return True

    async def check_copy(self) -> None:
        """Read the copy again, open it with the password, and try its key."""
        if source := self.copy_at.get(self._collection().id):
            await self.open_copy(source, self.copy_password)

    async def open_copy(self, source, password: str) -> None:
        """Open a copy and find out what it can do here; what needs a yes is
        asked before anything is changed."""
        import survey_collection as sc

        root, survey = self.app.survey_root, self._survey()
        found = await self._tried(lambda: sc.recovery(root, survey, sc.read_copy(source), password))
        if found is None:
            return
        if found.asks:
            self.ask_recovery(found)
        else:
            await self.bring_back(found)

    async def _tried(self, work):
        """What ``work`` gives, or None after its problem was told. The key
        that is here and everything else stay as they are."""
        import survey_collection as sc
        import survey_keys as keys

        try:
            return await asyncio.to_thread(work)
        except keys.KeyProblem as problem:
            self._say("key", f"qcol.key.error.{problem.reason}")
        except sc.CollectionError as error:
            self._say("key", f"qcol.error.{error.reason}", **error.values)
        except (OSError, sqlite3.Error) as error:
            self._say("key", "qcol.import.failed", error=getattr(error, "strerror", None) or error)
        return None

    def ask_recovery(self, found) -> None:
        """What the copy says and what is open here, and what a yes would do."""
        app, ui, parts, here = self.app, self.app.ui, found.copy.parts, found.survey
        restore = "restore" in found.asks

        def named(title, version):
            return ui.t("qcol.recover.version", title=title, version=version)

        async def yes(e=None):
            app.page.pop_dialog()
            await self.bring_back(found, agreed=set(found.asks))

        words = [wc.facts(ui, [(ui.t("qcol.recover.copy"), named(found.copy.title, parts["version"]), "qcol-recover-copy"),
                               (ui.t("qcol.recover.here"), named(here.title, here.version), "qcol-recover-here")])]
        if restore:
            why = "other_version" if parts["identity"] == here.family else "other_study"
            words.append(wc.text(ui, ui.t(f"qcol.recover.{why}", version=parts["version"]), tk.TYPE_BODY))
        words.append(wc.notice(ui, ui.t("qcol.recover.unprotected"), "warning") if "unprotected" in found.asks else
                     wc.caption(ui, ui.t("qcol.recover.protected")))
        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("qcol.recover.title"), tk.TYPE_TITLE_S), scrollable=True,
            content=ft.Container(ft.Column(words, spacing=tk.SPACE_3, tight=True), width=560),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(), kind="quiet",
                               data="qcol-recover-cancel"),
                     wc.button(ui, ui.t("qcol.recover.put_back", version=parts["version"]) if restore else
                               ui.t("qcol.recover.use"), yes, kind="primary", data="qcol-recover-yes")]))

    async def bring_back(self, found, agreed=frozenset()) -> None:
        """Do it, all of it or nothing, and show the version that it is about."""
        import survey_collection as sc

        app = self.app
        made = await self._tried(lambda: sc.recover(app.survey_root, found, agreed=agreed))
        if made is None:
            return
        self.opened_keys[made.id], self.copy_password = found.key, ""
        if found.action == "restore":
            # The version belongs to the project that the other one belongs to.
            if app.projects.active and self.survey_id in app.projects.questionnaire_ids():
                app.projects.link_questionnaire(made.survey_id, found.survey.title, "published")
            self.visit(sc.get_survey(app.survey_root, made.survey_id))
        self._say("key", {"known": "qcol.key.checked", "attach": "qcol.recover.attached",
                          "restore": "qcol.recover.restored"}[found.action], "success", version=made.version)

    def key_picked(self, file) -> None:
        """A copy was chosen: its password is asked for."""
        source = getattr(file, "bytes", None) or str(getattr(file, "path", "") or "")
        if not source or not self.survey_id:
            return
        app, ui, typed = self.app, self.app.ui, {"password": ""}

        async def open_(e=None):
            app.page.pop_dialog()
            await self.open_copy(source, typed["password"])

        field = wc.text_field(ui, ui.t("qcol.key.open_password"), "", width=440, data="qcol-open-password",
                              on_change=lambda e: typed.update(password=e.control.value or ""))
        field.password = field.can_reveal_password = field.autofocus = True
        field.on_submit = open_
        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("qcol.key.open"), tk.TYPE_TITLE_S),
            content=ft.Container(ft.Column([
                wc.caption(ui, str(getattr(file, "name", "") or Path(str(source)).name)), field],
                spacing=tk.SPACE_3, tight=True), width=460),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(), kind="quiet",
                               data="qcol-open-cancel"),
                     wc.button(ui, ui.t("qcol.key.open"), open_, kind="primary", data="qcol-open")]))

    def _start_again(self, collection) -> None:
        import survey_collection as sc

        try:
            sc.discard(self.app.survey_root, collection)
        except sc.CollectionError as error:
            self._say("key", f"qcol.error.{error.reason}")
            return
        self.opened_keys.pop(collection.id, None)
        self.said.pop("key", None)
        self.app.render()

    # ---------------------------------------------------------- 3. the file to give out
    def _page_step(self, survey, collection) -> ft.Control:
        from survey_form import LANGUAGES as SPOKEN, RETURNS_MOST

        ui, ready = self.app.ui, collection is not None and collection.ready
        preview = wc.button(ui, ui.t("qcol.page.preview"), wc.handler(self.preview, survey),
                            icon=ft.Icons.OPEN_IN_BROWSER, tooltip=ui.t("qcol.page.preview_tip"),
                            data="qcol-preview")
        if not ready or self.told.missing(survey):
            return wc.step_card(ui, 3, ui.t("qcol.page"), [self._look_line(), ft.Row([preview]), *self._told("page")],
                                state="locked", summary=ui.t("qinfo.first" if ready else "qcol.page.locked"), data="qcol-step-page")
        import questionnaire_theme as qt

        look = self._look()
        beyond = beyond_said(ui, look) if not look["presentation"]["limits"].get("opened") else ""
        stopped = [wc.notice(ui, f"{beyond} {ui.t('qlook.limits.stops')}", "danger", data="qcol-beyond")] if beyond else []
        if qt.unreadable(look["theme"]):
            stopped.append(wc.notice(ui, ui.t("qlook.contrast.stops"), "danger", title=ui.t("qlook.contrast.title"), data="qcol-unreadable"))
        low = qt.contrast(look["theme"]) if not stopped else []
        low_said = [wc.notice(ui, "\n".join(f"• {ui.t(f'qlook.colour.{one['front']}')} / {ui.t(f'qlook.colour.{one['behind']}')}" for one in low), "warning",
                              title=ui.t("qlook.contrast.title"), data="qcol-contrast")] if low else []
        too_long = len(self.returns.strip()) > RETURNS_MOST
        returns = wc.text_field(ui, ui.t("qcol.page.returns"), self.returns, multiline=True,
                                on_change=self._typed_returns, data="qcol-returns")
        returns.min_lines = 2
        where = wc.expansion(ui, wc.text(ui, ui.t("qcol.page.where"), tk.TYPE_BODY), [ft.Container(ft.Column(
            [wc.text(ui, f"• {ui.t(f'qcol.page.where.{n}')}", tk.TYPE_BODY) for n in WHERE],
            spacing=tk.SPACE_2), padding=tk.SPACE_4)], key="qcol-where", opened=self.expanded,
            data="qcol-where")
        pages = collection.pages
        if pages and not self.once_more:             # done: what is next stands below
            return wc.step_card(ui, 3, ui.t("qcol.page"), [*self._told("page"), self._look_line(), ft.Row([
                preview, wc.button(ui, ui.t("qcol.page.once_more"), self._make_again, kind="quiet",
                                   data="qcol-page-again")], wrap=True, spacing=tk.SPACE_2), where],
                state="done", summary=ui.t("qcol.page.made", day=_day(pages[-1].get("on", ""))),
                data="qcol-step-page")
        if pages:
            made = ui.t("qcol.page.made", day=_day(pages[-1].get("on", "")))
        else:
            made = ui.t("qcol.page.attached") if collection.state.get("attached_on") else ""
        content = [
            wc.text(ui, ui.t("qcol.page.body"), tk.TYPE_BODY),
            wc.notice(ui, ui.t("qcol.page.limits"), "warning", title=ui.t("qcol.page.limits_title"),
                      data="qcol-limits"),
            ft.Row([wc.dropdown(ui, ui.t("qcol.page.asks_in"),
                                [("", ui.t("qcol.page.asks_in.unknown")), *LANGUAGES.items()],
                                self._asks_in(survey), on_select=self._chosen_asks_in, width=240,
                                data="qcol-asks-in"),
                    wc.dropdown(ui, ui.t("qcol.page.language"), [(code, LANGUAGES[code]) for code in SPOKEN],
                                self.language, on_select=self._chosen_language, width=240,
                                data="qcol-language")], wrap=True, spacing=tk.SPACE_3),
            wc.caption(ui, ui.t("qcol.page.language_note")),
            wc.wide(returns),
            wc.caption(ui, ui.t("qcol.page.returns_hint")) if not too_long else
            wc.caption(ui, ui.t("qcol.page.returns_long", count=len(self.returns.strip()), most=RETURNS_MOST),
                       color=ui.p.danger, data="qcol-returns-long"),
            self._look_line(), *stopped, *low_said,
            wc.check_line(ui, ui.t("qcol.page.rights"), self.rights, on_change=self._confirmed_rights,
                          data="qcol-rights"),
            ft.Row([preview, wc.button(ui, ui.t("qcol.page.save"), wc.handler(self.save_page, survey),
                                       kind="primary", icon=ft.Icons.SAVE_ALT,
                                       disabled=not self.rights or too_long or bool(stopped), data="qcol-page-save")],
                   wrap=True, spacing=tk.SPACE_2),
            *self._told("page"), where]
        return wc.step_card(ui, 3, ui.t("qcol.page"), content, state="done" if pages else "active",
                            summary=made, data="qcol-step-page")

    def _make_again(self, e=None) -> None:
        self.once_more = True
        self.said.pop("page", None)
        self.app.render()

    def _typed_returns(self, e) -> None:
        from survey_form import RETURNS_MOST

        before, self.returns = self.returns, e.control.value or ""
        if (len(before.strip()) > RETURNS_MOST) != (len(self.returns.strip()) > RETURNS_MOST) or \
                len(self.returns.strip()) > RETURNS_MOST:
            self.app.render()

    def _chosen_language(self, e) -> None:
        self.language = e.control.value or self.language
        self.app.render()

    def _asks_in(self, survey) -> str:
        """The language of the questions: what the researcher says now, else
        what the questionnaire knows of itself."""
        known = survey.about.get("language", "")
        return (known if known in LANGUAGES else "") if self.asks_in is None else self.asks_in

    def _chosen_asks_in(self, e) -> None:
        self.asks_in = e.control.value or ""
        self.app.render()

    def _confirmed_rights(self, e) -> None:
        self.rights = bool(e.control.value)
        self.app.render()

    async def save_page(self, survey) -> None:
        """The file for participants. The form and the text that it shows are
        kept first: a response can name them even when the program stops
        between the two steps."""
        import survey_collection as sc
        import survey_form

        app, collection, root = self.app, self._collection(), self.app.survey_root
        information = self.told.now(survey)
        try:
            page, form = survey_form.made(survey.title, survey.description, survey.questions, collection=collection, asks_in=self._asks_in(survey),
                                          language=self.language or self.app.ui.language, returns=self.returns, information=information, **self._look())
            text = survey_forms.keep(root, survey.survey_id, "information", information)
            kept = survey_forms.keep(root, survey.survey_id, "form", form)
        except (OSError, sqlite3.Error, ValueError) as error:
            self._say("page", "qcol.import.failed", error=error)
            return
        outcome = await app.save_file(
            app.t("qcol.page.save").rstrip("…"), survey_form.file_name(survey.title, survey.version), "html",
            lambda path: Path(path).write_text(page, encoding="utf-8", newline="\n") and path,
            announce=lambda path: app.t("qcol.page.saved", path=path))
        if outcome.saved:
            sc.note_page(root, collection, page, language=self.language, asks_in=self._asks_in(survey), form=kept.number, information=text.number)
            self.once_more = self.told.editing = False
            self.expanded.add("qcol-where")          # now it matters
        self.said["page"] = (outcome.message, outcome.tone)
        app.render()

    async def preview(self, survey) -> None:
        """The page as participants get it, as a trial that saves nothing."""
        self.said["page"] = await self.look.show()
        self.app.render()

    # --------------------------------------------------- 4. the files that came back
    def _import_step(self, survey, collection) -> ft.Control:
        ui = self.app.ui
        if collection is None or not collection.ready:
            return wc.step_card(ui, 4, ui.t("qcol.import"), [], state="locked",
                                summary=ui.t("qcol.page.locked"), data="qcol-step-import")
        choose = wc.button(ui, ui.t("qcol.import.again" if self.report else "qcol.import.choose"),
                           action=self.app.open_responses_action, icon=ft.Icons.FILE_OPEN_OUTLINED,
                           kind="secondary" if self.report or not collection.pages else "primary",
                           data="qcol-import-choose")
        content = [wc.text(ui, ui.t("qcol.import.body"), tk.TYPE_BODY)]
        if self.busy:
            content.append(wc.notice(ui, self.busy, "info", data="qcol-busy"))
        elif self.report is not None:
            content += self._reported()
            choose = None
        if choose is not None:
            content.append(ft.Row([choose]))
        # It stays open, but is not the next thing to do before a file is out.
        expected = collection.pages or collection.state.get("attached_on") or self.report or self.busy
        return wc.step_card(ui, 4, ui.t("qcol.import"), [*content, *self._told("import")],
                            state="active" if expected else "locked", data="qcol-step-import")

    def _reported(self) -> list[ft.Control]:
        """What was found in the files. Nothing of it is stored yet."""
        ui, report = self.app.ui, self.report
        numbers = report.numbers()
        refused = report.refused
        chips = [wc.chip(ui, ui.t("qcol.n.received", count=numbers["received"]), data="qcol-n-received"),
                 wc.chip(ui, ui.t("qcol.n.new", count=numbers["taken"]), "success" if numbers["taken"] else "neutral",
                         data="qcol-n-new")]
        chips += [wc.chip(ui, ui.t(f"qcol.n.{state}", count=numbers[state]), "info", data=f"qcol-n-{state}")
                  for state in ("known", "twice") if numbers[state]]
        if refused:
            chips.append(wc.chip(ui, ui.t("qcol.n.refused", count=len(refused)), "danger", data="qcol-n-refused"))
        shown: list[ft.Control] = [ft.Row(chips, wrap=True, spacing=tk.SPACE_2)]
        unknown = ("form_unknown", "information_unknown")      # of a page they are said once, not for each file
        warned = [ui.t(f"qcol.warning.{name}", name=short(item.name), day=item.day)
                  for item in report.new for name in item.warnings if name not in unknown]
        warned += [ui.t(f"qcol.warning.{name}", count=count) for name in unknown
                   if (count := sum(name in item.warnings for item in report.new))]
        shown += self._list("qcol.import.warnings_title", warned, "warning", "qcol-warnings")
        shown += self._list("qcol.import.refused_title", [
            f"{short(item.name)} — {ui.t(f'qcol.refused.{item.reason}', **item.values)}" for item in refused],
            "danger", "qcol-refused")
        fresh = numbers["taken"]
        shown.append(wc.caption(ui, ui.t("qcol.import.looked" if fresh else "qcol.import.nothing"),
                                data="qcol-not-stored"))
        shown.append(ft.Row([
            *([wc.button(ui, ui.t("qcol.import.take", count=fresh), wc.handler(self.take), kind="primary",
                         icon=ft.Icons.PLAYLIST_ADD_CHECK, data="qcol-take")] if fresh else []),
            wc.button(ui, ui.t("qcol.import.again"), action=self.app.open_responses_action,
                      data="qcol-import-choose"),
            *([wc.button(ui, ui.t("qcol.import.drop"), self._drop, kind="quiet", data="qcol-drop")]
              if fresh else [])], wrap=True, spacing=tk.SPACE_2))
        return shown

    def _list(self, title: str, lines: list[str], tone: str, data: str) -> list[ft.Control]:
        if not lines:
            return []
        ui, most = self.app.ui, len(lines) if self.all_refused else SHOWN
        text, actions = "\n".join(f"• {line}" for line in lines[:most]), []
        if len(lines) > most:
            text += "\n" + ui.t("qcol.import.more", count=len(lines) - most)
            actions = [wc.button(ui, ui.t("qcol.import.all"), self._show_all, kind="quiet", data=f"{data}-all")]
        return [wc.notice(ui, text, tone, title=ui.t(title), actions=actions, data=data)]

    def _show_all(self, e=None) -> None:
        self.all_refused = True
        self.app.render()

    def _drop(self, e=None) -> None:
        self.report = None
        self.said.pop("import", None)
        self.app.render()

    async def files_picked(self, files) -> None:
        """Read the chosen files and say what they hold. A name is used on
        this screen only; it is not stored, because it can name a person."""
        import survey_responses as sr

        chosen = [(str(getattr(one, "name", "") or Path(str(getattr(one, "path", ""))).name),
                   getattr(one, "bytes", None) or str(getattr(one, "path", "") or "")) for one in files or ()]
        survey = self._survey()
        if not chosen or survey is None:
            return
        self.report, self.all_refused = None, False
        self.said.pop("import", None)
        self.busy = self.app.t("qcol.import.reading", count=len(chosen))
        self.app.render()
        try:
            self.report = await asyncio.to_thread(sr.examine, self.app.survey_root, survey, chosen,
                                                  key_of=self.key_of)
        except Exception as error:
            self.said["import"] = (self.app.t("qcol.import.failed", error=error), "danger")
        finally:
            self.busy = ""
        self.app.render()

    async def take(self) -> None:
        """Store what is new, all of it or nothing."""
        import survey_responses as sr

        report, survey = self.report, self._survey()
        if report is None or survey is None:
            return
        try:
            numbers = await asyncio.to_thread(sr.take, self.app.survey_root, survey, report)
        except Exception as error:
            self._say("import", "qcol.import.failed", error=error)
            return
        self.report = None
        self._say("import", "qcol.import.taken", "success", count=numbers["taken"])

    # -------------------------------------------------------------- 5. the analysis
    def _analysis_step(self, survey, count: int, how: str) -> ft.Control:
        ui = self.app.ui
        if not count:
            return wc.step_card(ui, 5, ui.t("qcol.analysis"), [], state="locked",
                                summary=ui.t("qcol.analysis.locked"), data="qcol-step-analysis")
        return wc.step_card(ui, 5, ui.t("qcol.analysis"), [
            wc.text(ui, ui.t("qcol.analysis.body", how=how), tk.TYPE_BODY),
            ft.Row([wc.button(ui, ui.t("q.analyze_responses"), lambda e: self.builder._analyze(survey),
                              kind="primary" if self.report is None else "secondary",
                              icon=ft.Icons.QUERY_STATS, data="qcol-analyze"),
                    wc.button(ui, ui.t("q.export_responses"), wc.handler(self._export, survey), kind="quiet",
                              icon=ft.Icons.FILE_DOWNLOAD_OUTLINED, data="qcol-export")],
                   wrap=True, spacing=tk.SPACE_2), *self._told("analysis")], data="qcol-step-analysis")

    async def _export(self, survey) -> None:
        self.said.pop("analysis", None)
        await self.builder._export(survey)
        if self.builder.feedback:
            self.said["analysis"], self.builder.feedback = self.builder.feedback, None
        self.app.render()


def short(name: str, most: int = 60) -> str:
    """A name of a file on one line; its beginning and its end are kept.
    Signs that would turn the direction of the line are left out."""
    name = "".join(sign for sign in name if sign.isprintable())
    return name if len(name) <= most else f"{name[:most - 18]}…{name[-17:]}"


def _day(text: str) -> str:
    return text[:10] or "—"


def _program() -> str:
    return f"{app_identity.PRODUCT} {app_identity.build_info().version}"
