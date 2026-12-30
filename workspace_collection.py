"""A published questionnaire as a file for participants (docs D56B): the page
on which the researcher makes the key, saves the file, takes the answers that
came back, and goes on to the analysis.

Four steps stand under each other, and each says what is missing before it.
Editing is somewhere else: what is here belongs to one published version,
which never changes. Nothing is sent by the program, and nothing is online.

The work is done by ``survey_keys``, ``survey_collection``, ``survey_form``
and ``survey_responses``; here are only the screen and the dialogs.
"""

from __future__ import annotations

import asyncio
from datetime import date
from pathlib import Path
import tempfile

import flet as ft

import app_identity
import workspace_components as wc
import workspace_handbook
import workspace_tokens as tk
from workspace_exchange import LANGUAGES

SHOWN = 8                       # so many refused files are listed at first
WHERE = ("1", "2", "3", "4")    # qcol.page.where.<n>


class CollectionView:
    """The page of one published version (``survey_id``), when it is open."""

    def __init__(self, page):
        self.builder = page
        self.survey_id = ""
        self.opened_keys: dict[str, object] = {}     # for as long as the program runs
        self._reset()

    def _reset(self) -> None:
        self.said: dict[str, tuple[str, str]] = {}   # {step: (message, tone)}
        self.copy_at: dict[str, str] = {}            # where the copy of a key was saved just now
        self.copy_password = ""
        self.language = self.returns = ""
        self.rights = self.once_more = False         # once_more: the saved page is made again
        self.report = None                           # survey_responses.Report, not stored yet
        self.busy = ""
        self.all_refused = False
        self.expanded: set[str] = set()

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
        import survey_collection as sc

        found = sc.of_survey(self.app.survey_root, self.survey_id)
        return found[-1] if found else None

    def key_of(self, identifier: str):
        import survey_keys as keys

        if identifier not in self.opened_keys:
            key = keys.kept(identifier)
            if key is None:
                return None
            self.opened_keys[identifier] = key
        return self.opened_keys[identifier]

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
                self._key_step(survey, collection), self._page_step(survey, collection),
                self._import_step(survey, collection), self._analysis_step(survey, count, how)]
        return app.constrained(ft.Column(body, spacing=tk.SPACE_4,
                                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    def _told(self, step: str) -> list[ft.Control]:
        if step not in self.said:
            return []
        return [wc.notice(self.app.ui, *self.said[step], data=f"qcol-said-{step}")]

    # ------------------------------------------------------------------- 1. key
    def _key_step(self, survey, collection) -> ft.Control:
        ui = self.app.ui
        have = wc.button(ui, ui.t("qcol.key.have"), action=self.app.open_key_action, kind="quiet",
                         icon=ft.Icons.FILE_OPEN_OUTLINED, data="qcol-key-have")
        if collection is None:
            return wc.step_card(ui, 1, ui.t("qcol.key"), [
                wc.text(ui, ui.t("qcol.key.body"), tk.TYPE_BODY),
                ft.Row([wc.button(ui, ui.t("qcol.key.create"), lambda e: self.ask_password(survey),
                                  kind="primary", icon=ft.Icons.KEY, data="qcol-key-create"), have],
                       wrap=True, spacing=tk.SPACE_2), *self._told("key")], data="qcol-step-key")
        if not collection.ready:
            return wc.step_card(ui, 1, ui.t("qcol.key"), self._check_fields(collection),
                                data="qcol-step-key")
        day = _day(collection.state.get("copy_checked_on", ""))
        if self.key_of(collection.id) is None:
            return wc.step_card(ui, 1, ui.t("qcol.key"), [
                wc.text(ui, ui.t("qcol.key.missing"), tk.TYPE_BODY), ft.Row([have]),
                *self._told("key")], data="qcol-step-key")
        import survey_keys as keys

        kept = keys.kept(collection.id) is not None
        return wc.step_card(ui, 1, ui.t("qcol.key"), self._told("key"), state="done", data="qcol-step-key",
                            summary=ui.t("qcol.key.done" if kept else "qcol.key.not_kept", day=day))

    def _check_fields(self, collection) -> list[ft.Control]:
        """The copy was saved: it has to be opened once before anything is
        given out."""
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
        buttons.append(wc.button(ui, ui.t("qcol.key.start_again"), lambda e: self._start_again(collection),
                                 kind="quiet", data="qcol-start-again"))
        return [*([wc.caption(ui, ui.t("qcol.key.saved", path=at), data="qcol-copy-at")] if at else []),
                wc.text(ui, ui.t("qcol.key.check_body"), tk.TYPE_BODY), *([field] if at else []),
                ft.Row(buttons, wrap=True, spacing=tk.SPACE_2), *self._told("key")]

    def _typed_password(self, e) -> None:
        self.copy_password = e.control.value or ""

    def ask_password(self, survey) -> None:
        """Two fields and what still keeps the password from being used."""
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
            await self.create(survey, typed["one"])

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

        app, root = self.app, self.app.survey_root
        try:
            collection, key = sc.create(root, survey)
        except OSError as error:
            self._say("key", "qcol.import.failed", error=error)
            return
        data = await asyncio.to_thread(sc.copy_data, collection, key, password, survey.title, _program())
        outcome = await app.save_file(
            app.t("qcol.key.save").rstrip("…"), sc.copy_name(survey.title, survey.version), "json",
            lambda path: sc.write_copy(path, data), announce=lambda path: app.t("qcol.key.saved", path=path))
        if not outcome.saved:
            sc.discard(root, collection)
            self.said["key"] = (outcome.message, outcome.tone)
            app.render()
            return
        sc.note(root, collection, copy_saved_on=date.today().isoformat())
        self.opened_keys[collection.id] = key
        await asyncio.to_thread(keys.keep, collection.id, key)
        self.copy_at[collection.id], self.copy_password = str(outcome.path), ""
        self.said.pop("key", None)
        app.render()

    async def check_copy(self, source=None) -> None:
        """Read the copy again, open it with the password, and try its key."""
        import survey_collection as sc

        collection = self._collection()
        source = source or self.copy_at.get(collection.id)
        if source:
            await self._opened(source, self.copy_password, collection)

    async def _opened(self, source, password: str, collection) -> bool:
        """Open a copy for ``collection``, or for a version that has none."""
        import survey_collection as sc
        import survey_keys as keys

        root = self.app.survey_root

        def work():
            copy = sc.read_copy(source)
            if collection is not None and copy.parts["id"] != collection.id:
                raise keys.KeyProblem("other")
            key = copy.open(password)
            made = sc.attach(root, self._survey(), copy) if collection is None else \
                sc.note(root, collection, copy_checked_on=date.today().isoformat())
            keys.keep(made.id, key)
            return made.id, key

        try:
            identifier, key = await asyncio.to_thread(work)
        except keys.KeyProblem as problem:
            self._say("key", f"qcol.key.error.{problem.reason}")
            return False
        except sc.CollectionError as error:
            self._say("key", f"qcol.error.{error.reason}", **error.values)
            return False
        except OSError as error:
            self._say("key", "qcol.import.failed", error=error.strerror or error)
            return False
        self.opened_keys[identifier], self.copy_password = key, ""
        self._say("key", "qcol.key.checked", "success")
        return True

    def key_picked(self, file) -> None:
        """A copy was chosen: its password is asked for."""
        source = getattr(file, "bytes", None) or str(getattr(file, "path", "") or "")
        if not source or not self.survey_id:
            return
        app, ui, typed = self.app, self.app.ui, {"password": ""}

        async def open_(e=None):
            app.page.pop_dialog()
            await self._opened(source, typed["password"], self._collection())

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

    # ---------------------------------------------------------- 2. the file to give out
    def _page_step(self, survey, collection) -> ft.Control:
        from survey_form import LANGUAGES as SPOKEN, RETURNS_MOST

        ui, ready = self.app.ui, collection is not None and collection.ready
        preview = wc.button(ui, ui.t("qcol.page.preview"), wc.handler(self.preview, survey),
                            icon=ft.Icons.OPEN_IN_BROWSER, tooltip=ui.t("qcol.page.preview_tip"),
                            data="qcol-preview")
        if not ready:
            return wc.step_card(ui, 2, ui.t("qcol.page"), [ft.Row([preview]), *self._told("page")],
                                state="locked", summary=ui.t("qcol.page.locked"), data="qcol-step-page")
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
            return wc.step_card(ui, 2, ui.t("qcol.page"), [*self._told("page"), ft.Row([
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
            ft.Row([wc.dropdown(ui, ui.t("qcol.page.language"), [(code, LANGUAGES[code]) for code in SPOKEN],
                                self.language, on_select=self._chosen_language, width=240,
                                data="qcol-language"),
                    wc.caption(ui, ui.t("qcol.page.language_note"))], wrap=True, spacing=tk.SPACE_3,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            wc.wide(returns),
            wc.caption(ui, ui.t("qcol.page.returns_hint")) if not too_long else
            wc.caption(ui, ui.t("qcol.page.returns_long", count=len(self.returns.strip()), most=RETURNS_MOST),
                       color=ui.p.danger, data="qcol-returns-long"),
            wc.check_line(ui, ui.t("qcol.page.rights"), self.rights, on_change=self._confirmed_rights,
                          data="qcol-rights"),
            ft.Row([preview, wc.button(ui, ui.t("qcol.page.save"), wc.handler(self.save_page, survey),
                                       kind="primary", icon=ft.Icons.SAVE_ALT,
                                       disabled=not self.rights or too_long, data="qcol-page-save")],
                   wrap=True, spacing=tk.SPACE_2),
            *self._told("page"), where]
        return wc.step_card(ui, 2, ui.t("qcol.page"), content, state="done" if pages else "active",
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

    def _confirmed_rights(self, e) -> None:
        self.rights = bool(e.control.value)
        self.app.render()

    def _page_of(self, title: str, description: str, questions, collection, asks_in: str = "") -> str:
        """The page; its own words are in the language that was chosen, else
        in that of the questionnaire, if the page speaks it."""
        import survey_form

        language = self.language or (asks_in if asks_in in survey_form.LANGUAGES else self.app.ui.language)
        return survey_form.page(title, description, questions, collection=collection, asks_in=asks_in,
                                language=language, returns=self.returns)

    async def save_page(self, survey) -> None:
        import survey_collection as sc
        import survey_form

        app, collection = self.app, self._collection()
        try:
            page = self._page_of(survey.title, survey.description, survey.questions, collection,
                                 survey.about.get("language", ""))
        except ValueError as error:
            self._say("page", "qcol.import.failed", error=error)
            return
        outcome = await app.save_file(
            app.t("qcol.page.save").rstrip("…"), survey_form.file_name(survey.title, survey.version), "html",
            lambda path: Path(path).write_text(page, encoding="utf-8", newline="\n") and path,
            announce=lambda path: app.t("qcol.page.saved", path=path))
        if outcome.saved:
            sc.note_page(app.survey_root, collection, page, language=self.language)
            self.once_more = False
            self.expanded.add("qcol-where")          # now it matters
        self.said["page"] = (outcome.message, outcome.tone)
        app.render()

    async def preview(self, survey) -> None:
        self.said["page"] = await self.show_in_browser(
            survey.title, survey.description, survey.questions, survey.about.get("language", ""))
        self.app.render()

    async def show_in_browser(self, title: str, description: str, questions, asks_in: str = "") -> tuple[str, str]:
        """The page as participants get it, as a trial that saves nothing. It
        opens from this computer in the browser that the system uses."""
        import survey_form
        from workspace_library import open_with_system

        def work():
            page = self._page_of(title, description, questions, None, asks_in)
            folder = Path(tempfile.gettempdir()) / app_identity.PRODUCT
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / f"preview{survey_form.SUFFIX}"
            path.write_text(page, encoding="utf-8", newline="\n")
            open_with_system(path)

        try:
            await asyncio.to_thread(work)
        except (OSError, ValueError) as error:
            return self.app.t("qcol.page.preview_failed", error=error), "danger"
        return self.app.t("qcol.page.preview_opened"), "success"

    # --------------------------------------------------- 3. the files that came back
    def _import_step(self, survey, collection) -> ft.Control:
        ui = self.app.ui
        if collection is None or not collection.ready:
            return wc.step_card(ui, 3, ui.t("qcol.import"), [], state="locked",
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
        return wc.step_card(ui, 3, ui.t("qcol.import"), [*content, *self._told("import")],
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
        warned = [ui.t(f"qcol.warning.{name}", name=short(item.name), day=item.day)
                  for item in report.new for name in item.warnings]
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

    # -------------------------------------------------------------- 4. the analysis
    def _analysis_step(self, survey, count: int, how: str) -> ft.Control:
        ui = self.app.ui
        if not count:
            return wc.step_card(ui, 4, ui.t("qcol.analysis"), [], state="locked",
                                summary=ui.t("qcol.analysis.locked"), data="qcol-step-analysis")
        return wc.step_card(ui, 4, ui.t("qcol.analysis"), [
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
