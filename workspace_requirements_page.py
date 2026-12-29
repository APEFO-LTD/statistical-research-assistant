"""Requirements from the researcher's own documents (docs D54): a page of
*Reports*.

A profile holds documents and the rules found in them. The page has four
views of one profile: its documents, the rules beside the document, the
contradictions, and what the confirmed rules would change in the report. The
program proposes; every rule is confirmed, corrected, rejected or put off by
the researcher, one at a time and with its sentence in view. Applying a
profile is a step of its own and touches only how a report looks.

The parts: ``workspace_requirement_source`` shows the document,
``workspace_requirement_dialogs`` asks, ``workspace_requirement_report``
compares with the report. The rules themselves are in ``requirement_rules``,
``requirement_apply`` and ``requirement_store``, which know no window.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
import threading

import flet as ft

import requirement_apply as ra
import requirement_store as rs
import requirement_words as words
from requirement_rules import (
    CONFIRMED, DEFERRED, GROUPS, KINDS, PROPOSED, REJECTED, REQUIRED, STATES, Profile, RequirementError,
    Rule, Source,
)
import workspace_components as wc
import workspace_handbook
from workspace_requirement_dialogs import RequirementDialogs
from workspace_requirement_report import ReportView
from workspace_requirement_source import SourceView
import workspace_tokens as tk
from workspace_text import count_text

DOCUMENTS = ["pdf", "docx", "txt", "md"]
STATE_ICONS = {PROPOSED: ft.Icons.CIRCLE_OUTLINED, CONFIRMED: ft.Icons.CHECK_CIRCLE,
               REJECTED: ft.Icons.CANCEL_OUTLINED, DEFERRED: ft.Icons.SCHEDULE}
SUPPORT_LOOK = {ra.SETTING: ("info", ft.Icons.TUNE), ra.ALWAYS: ("neutral", ft.Icons.CHECK),
                ra.CHECK: ("neutral", ft.Icons.CHECKLIST), ra.UNSUPPORTED: ("neutral", ft.Icons.BLOCK)}


class RequirementsPage:
    TABS = ("documents", "rules", "conflicts", "report")
    SIDE_BY_SIDE = 900          # from here the document stands beside the rules
    SHARE, LARGE = 0.44, 0.60   # what it takes of the page
    STEP = 40                   # rules on screen before "show more"

    def __init__(self, app):
        self.app = app
        self.store = rs.Store(app.requirement_root)
        self.add_action = self._picker(self._on_added, DOCUMENTS)
        self.file_action = self._picker(self._on_file, ["json"])
        self._replacers: dict[str, ft.PickFiles] = {}       # one for every document
        self.view = SourceView(self)
        self.dialogs = RequirementDialogs(self)
        self.report = ReportView(self)
        self.profile: Profile | None = None
        self.reset()

    def _picker(self, handler, extensions) -> ft.PickFiles:
        picker = ft.FilePicker(on_result=handler)
        self.app.page.services.append(picker)
        return ft.PickFiles(picker, allow_multiple=False, file_type=ft.FilePickerFileType.CUSTOM,
                            allowed_extensions=extensions, with_data=bool(getattr(self.app.page, "web", False)))

    def reset(self) -> None:
        """What is on screen; the profiles themselves belong to no project."""
        self.tab = "documents"
        self.kind, self.state, self.only = "all", "open", "all"      # the filters of the rules
        self.selected: str | None = None
        self.shown = self.STEP
        self.feedback: tuple[str, str] | None = None
        self.busy = False
        self.progress = ""
        self._cancel: threading.Event | None = None
        self.pending: dict | None = None        # a document whose pages wait for OCR
        self.scroll_area = None
        self.view.reset()
        self.report.reset()

    # -------------------------------------------------------------- the profile
    def open_profile(self, profile_id: str, tab: str = "") -> None:
        try:
            self.profile = self.store.load(profile_id)
        except (RequirementError, OSError):
            self.profile = None
        self.reset()
        self.tab = tab or ("rules" if self.profile and self.profile.rules else "documents")
        if self.profile is not None and self.tab == "rules":
            self._first_open()
        self.app.navigate("requirements")

    def leave(self, e=None) -> None:
        self.profile = None
        self.reset()
        self.app.render()

    def commit(self) -> bool:
        """Every change is written at once. A profile that cannot be written
        says so: what is on screen would be lost with the program."""
        try:
            self.store.save(self.profile)
            return True
        except OSError as error:
            self.feedback = (str(error), "danger")
            return False

    def title_of(self, source: Source | None) -> str:
        t = self.app.t
        if source is None:
            return ""
        return source.title or source.file_name or t(
            "req.source.own_list" if source.kind == "manual" else "req.source.untitled")

    def report_language(self) -> str:
        return self.app.pages["reports"].report_language()

    # ---------------------------------------------------------------- the page
    @property
    def fills(self) -> bool:
        """A profile fills the window: its views stay in sight above the part
        that scrolls (docs D45)."""
        return self.profile is not None and not self.app.low and self.app.content_width >= self.SIDE_BY_SIDE

    def build(self) -> ft.Control:
        self.scroll_area = None
        if self.profile is None:
            return self._profiles()
        self.conflicts = ra.conflicts(self.profile)
        self._held = {rule.id: conflict for conflict in self.conflicts for rule in conflict.rules}
        head = [self._toolbar(), self._tabs(), *self._notices()]
        content = {"documents": self._documents, "rules": self._rules, "conflicts": self._contradictions,
                   "report": self.report.build}[self.tab]()
        if not self.fills:
            return self.app.constrained(ft.Column([*head, content], spacing=tk.SPACE_3,
                                                  horizontal_alignment=ft.CrossAxisAlignment.STRETCH), wide=True)
        if self.tab != "rules":
            limit = min(self.app.content_width, tk.CONTENT_MAX_WIDTH)
            self.scroll_area = ft.Column([ft.Row([ft.Container(content, width=limit)])], expand=True,
                                         scroll=ft.ScrollMode.AUTO, key=f"req-area-{self.tab}")
            content = self.scroll_area
        return ft.Column([*head, content], spacing=tk.SPACE_2, expand=True,
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH, data="req-workspace")

    def _notices(self) -> list[ft.Control]:
        ui, notices = self.app.ui, []
        if self.busy:
            notices.append(ft.Row([
                ft.ProgressRing(width=18, height=18, stroke_width=2, color=ui.p.accent),
                wc.text(ui, self.progress, data="req-progress"),
                wc.button(ui, ui.t("imp.cancel_ocr"), self.cancel, kind="quiet", dense=True,
                          icon=ft.Icons.CLOSE, data="req-cancel")], spacing=tk.SPACE_2))
        if self.pending is not None:
            notices.append(self._ocr_question())
        if self.feedback is not None:
            notices.append(ft.Semantics(live_region=True, content=wc.notice(
                ui, *self.feedback, data="req-feedback")))
        return notices

    # ------------------------------------------------------------- all profiles
    def _profiles(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        profiles, unread = self.store.profiles()
        header = wc.page_header(ui, ui.t("req.page.title"), ui.t("req.page.subtitle"),
                                badge=workspace_handbook.link(app), stacked=app.compact, actions=[
            wc.button(ui, ui.t("req.new"), lambda e: self.dialogs.ask_new(profiles),
                      kind="primary" if profiles else "secondary", icon=ft.Icons.ADD, data="req-new"),
            wc.button(ui, ui.t("req.open_file"), action=self.file_action, icon=ft.Icons.FOLDER_OPEN,
                      data="req-open-file"),
            wc.button(ui, ui.t("nav.reports"), lambda e: app.navigate("reports"), kind="quiet",
                      icon=ft.Icons.ARROW_BACK, data="req-to-reports")])
        body: list[ft.Control] = [header, *self._notices()]
        if not profiles:
            body.append(wc.empty_state(ui, ft.Icons.RULE, ui.t("req.empty.title"), ui.t("req.empty.body"), actions=[
                wc.button(ui, ui.t("req.add_document"), action=self.add_action, kind="primary",
                          icon=ft.Icons.UPLOAD_FILE, disabled=self.busy, data="req-add")], data="req-empty"))
        applied = app.session.report.profile
        body += [self._profile_row(profile, applied is not None and applied.id == profile.id)
                 for profile in profiles]
        if unread:
            body.append(wc.notice(ui, ui.t("req.list.unread", names=", ".join(unread)), "warning", data="req-unread"))
        body.append(wc.readable(wc.caption(ui, ui.t("req.page.limits"), data="req-limits")))
        return app.constrained(ft.Column(body, spacing=tk.SPACE_4,
                                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    def _profile_row(self, profile: Profile, applied: bool) -> ft.Control:
        ui, counts = self.app.ui, profile.counts()
        active = [source for source in profile.sources if not source.replaced]
        said = ui.t("req.list.counts", documents=count_text(ui.language, len(active), "documents"),
                    open=counts[PROPOSED], confirmed=counts[CONFIRMED])
        if open_ := sum(conflict.open for conflict in ra.conflicts(profile)):
            said += " · " + ui.t("req.list.conflicts", count=open_)
        name = profile.name or ui.t("req.untitled")
        tools = [
            wc.button(ui, ui.t("req.list.open"), lambda e: self.open_profile(profile.id), kind="primary", dense=True,
                      data=f"req-open-{profile.id}"),
            wc.icon_button(ui, ft.Icons.CONTENT_COPY, ui.t("req.list.copy"), lambda e: self.copy_profile(profile),
                           data=f"req-copy-{profile.id}"),
            wc.icon_button(ui, ft.Icons.SAVE_ALT, ui.t("req.list.save"), lambda e: self.dialogs.ask_save(profile),
                           data=f"req-save-{profile.id}"),
            wc.icon_button(ui, ft.Icons.DELETE_OUTLINE, ui.t("req.list.delete"),
                           lambda e: self.dialogs.ask_delete(profile), data=f"req-delete-{profile.id}")]
        texts = ft.Column([
            wc.text(ui, name, tk.TYPE_BODY_L, weight=ft.FontWeight.W_600),
            wc.caption(ui, said),
            *([wc.chip(ui, ui.t("req.list.applied"), "info", icon=ft.Icons.DESCRIPTION_OUTLINED)] if applied else [])],
            spacing=tk.SPACE_1, expand=True)
        return wc.card(ui, [ft.Row([texts, *tools], spacing=tk.SPACE_1,
                                   vertical_alignment=ft.CrossAxisAlignment.CENTER)],
                       padding=tk.SPACE_4, data=f"req-profile-{profile.id}")

    def create(self, name: str, begin: str = "") -> Profile:
        """``begin``: "" for an empty one, ``programme:<id>`` or ``own:<id>``."""
        import requirement_profiles as rp

        what, _, key = begin.partition(":")
        if what == "programme" and (programme := rp.find(key)) is not None:
            profile = rs.copy_of_programme(programme, self.app.ui.language)
        elif what == "own":
            profile = rs.copy_of(self.store.load(key), "")
        else:
            profile = Profile()
        profile.name = name.strip() or profile.name or self.app.t("req.untitled")
        self.profile = profile
        self.commit()
        self.open_profile(profile.id)
        return profile

    def copy_profile(self, profile: Profile) -> None:
        self.create(self.app.t("req.copy_name", name=profile.name), f"own:{profile.id}")

    def delete(self, profile: Profile) -> None:
        try:
            self.store.remove(profile)
        except OSError as error:
            self.feedback = (str(error), "danger")
        self.app.render()

    # ------------------------------------------------------------- one profile
    def _toolbar(self) -> ft.Control:
        ui = self.app.ui
        bar = [wc.icon_button(ui, ft.Icons.ARROW_BACK, ui.t("req.all_profiles"), self.leave, data="req-leave"),
               ft.Container(ft.Row([
                   wc.heading(ui, self.profile.name or ui.t("req.untitled"), tk.TYPE_TITLE_S, max_lines=1,
                              data="req-name"),
                   wc.icon_button(ui, ft.Icons.EDIT_OUTLINED, ui.t("req.rename"),
                                  lambda e: self.dialogs.ask_rename(), data="req-rename")],
                   spacing=tk.SPACE_1), expand=True)]
        if self.app.content_width >= 1000 and (link := workspace_handbook.link(self.app)):
            bar.append(link)
        bar.append(wc.icon_button(ui, ft.Icons.SAVE_ALT, ui.t("req.list.save"),
                                  lambda e: self.dialogs.ask_save(self.profile), data="req-save-file"))
        bar.append(wc.button(ui, ui.t("req.add_document"), action=self.add_action, icon=ft.Icons.UPLOAD_FILE,
                             disabled=self.busy, dense=True, data="req-add"))
        return ft.Row(bar, spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER, data="req-toolbar")

    def _tabs(self) -> ft.Control:
        ui, open_ = self.app.ui, self.profile.counts()[PROPOSED]
        documents = sum(not source.replaced for source in self.profile.sources)
        waiting = sum(conflict.open for conflict in self.conflicts)
        labels = [("documents", ui.t("req.tab.documents", count=documents)),
                  ("rules", ui.t("req.tab.rules", count=open_) if open_ else ui.t("req.tab.rules_done")),
                  ("conflicts", ui.t("req.tab.conflicts", count=waiting)),
                  ("report", ui.t("req.tab.report"))]
        return ft.Row([wc.segmented(ui, labels, self.tab, self.go, data="req-tabs", compact=True, wrap=True)], wrap=True)

    def go(self, tab: str) -> None:
        self.tab, self.feedback = tab, None
        if tab == "rules" and self.selected is None:
            self._first_open()
        self.app.render()

    # ------------------------------------------------------------------- rules
    def _of_state(self, rule: Rule) -> bool:
        return self.state == "all" or rule.state == (PROPOSED if self.state == "open" else self.state)

    def visible(self) -> list[Rule]:
        """The rules the filters let through, in the order of the documents."""
        place = {source.id: number for number, source in enumerate(self.profile.sources)}
        found = [rule for rule in self.profile.active
                 if (self.kind == "all" or rule.group == self.kind)
                 and (self.only == "all" or rule.source == self.only) and self._of_state(rule)]
        return sorted(found, key=lambda rule: (
            place.get(rule.source, 0), rule.by_hand, rule.where.get("page", 0), rule.where.get("paragraph", 0),
            rule.where.get("start", 0), list(KINDS).index(rule.kind)))

    def _first_open(self) -> None:
        self.select(next((rule for rule in self.visible()), None), render=False)

    def select(self, rule: Rule | None, *, render: bool = True) -> None:
        """Open a rule under its line, with its sentence in the document."""
        self.selected = rule.id if rule is not None else None
        if rule is not None:
            rules = self.visible()
            place = next((n for n, other in enumerate(rules) if other is rule), 0)
            self.shown = max(self.shown, place + 1)
            source = self.profile.source(rule.source)
            self.view.show(source if source is None or source.kind != "manual" else None, rule.where)
        if render:
            self.app.render()

    def _toggle(self, rule: Rule) -> None:
        self.select(None if self.selected == rule.id else rule)

    def decide(self, rule: Rule, state: str) -> None:
        """Confirm, reject or put off one rule; the next open one follows, so
        that a guide is gone through without looking for it."""
        rules = self.visible()
        after = [other for other in rules[rules.index(rule) + 1:] if other.state == PROPOSED] if rule in rules else []
        rule.decide(state)
        self.feedback = None                # "found rules: 26" has said its part
        self.commit()
        if state == PROPOSED:
            self.app.render()
            return
        following = after[0] if after else next((r for r in self.visible() if r.state == PROPOSED), None)
        self.select(following, render=False)
        if following is not None:
            self.app.request_focus(f"req-confirm-{following.id}")
        self.app.render()
        if following is not None:
            self.app.reveal(f"req-row-{following.id}")

    def corrected(self, rule: Rule) -> None:
        """After the dialog: the rule as the researcher reads it is confirmed."""
        self.decide(rule, CONFIRMED)

    def _filters(self) -> ft.Control:
        ui, counts = self.app.ui, self.profile.counts()
        sources = [source for source in self.profile.sources if not source.replaced]

        def choose(name):
            def chosen(e):
                setattr(self, name, e.control.value or "all")
                self.shown = self.STEP
                self._first_open()
                self.app.render()
            return chosen

        fields = [
            wc.dropdown(ui, ui.t("req.filter.states"), [
                ("open", ui.t("req.filter.open", count=counts[PROPOSED])),
                *((state, ui.t(f"req.filter.{state}", count=counts[state])) for state in STATES if state != PROPOSED),
                ("all", ui.t("req.filter.all", count=counts["all"]))], self.state, on_select=choose("state"),
                width=210, data="req-filter-state"),
            wc.dropdown(ui, ui.t("req.filter.kinds"), [("all", ui.t("req.filter.all_kinds")),
                                                      *((group, ui.t(f"req.group.{group}")) for group in GROUPS)],
                        self.kind, on_select=choose("kind"), width=210, data="req-filter-kind")]
        if len(sources) > 1:
            fields.append(wc.dropdown(ui, ui.t("req.filter.documents"), [
                ("all", ui.t("req.filter.all_documents")), *((s.id, self.title_of(s)[:60]) for s in sources)],
                self.only, on_select=choose("only"), width=230, data="req-filter-document"))
        for field in fields:
            field.dense = True
        return ft.Row(fields, wrap=True, spacing=tk.SPACE_2, run_spacing=tk.SPACE_2)

    def _rules(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        rules = self.visible()
        items: list[ft.Control] = []
        for rule in rules[:self.shown]:
            items.append(self._row(rule))
            if rule.id == self.selected:
                items.append(self._details(rule))
        if not rules:
            items.append(self._nothing())
        if len(rules) > self.shown:
            items.append(ft.Row([wc.button(ui, ui.t("req.rules.more", count=min(self.STEP, len(rules) - self.shown)),
                                           self._more, kind="quiet", icon=ft.Icons.EXPAND_MORE, data="req-more")]))
        items.append(ft.Row([wc.button(ui, ui.t("req.add_rule"), lambda e: self.dialogs.ask_add(), kind="quiet",
                                       icon=ft.Icons.ADD, dense=True, data="req-add-rule")]))
        listing = ft.Column(items, spacing=tk.SPACE_1, data="req-rules",
                            horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        rule = self.profile.rule(self.selected) if self.selected else None
        if not self.fills:
            width = min(app.content_width, tk.WIDE_MAX_WIDTH) - 2 * tk.SPACE_3 - 2
            return ft.Column([self._filters(), listing, self._pane(self.view.build(width, rule), None, 520)],
                             spacing=tk.SPACE_3, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        width = int(app.content_width * app.panes.get("requirements", self.SHARE))
        self.scroll_area = ft.Column([listing], scroll=ft.ScrollMode.AUTO, expand=True, key="req-area-rules",
                                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        return ft.Row([
            self._pane(self.view.build(width - 2 * tk.SPACE_3 - 2, rule), width, None),
            app.panes.edge("requirements", width, app.content_width),
            ft.Column([self._filters(), self.scroll_area], spacing=tk.SPACE_2, expand=True,
                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH)],
            expand=True, spacing=0, vertical_alignment=ft.CrossAxisAlignment.STRETCH)

    def _pane(self, content: ft.Control, width: int | None, height: int | None) -> ft.Control:
        ui = self.app.ui
        return ft.Container(content, width=width, height=height, bgcolor=ui.p.surface, padding=tk.SPACE_3,
                            border=ft.Border.all(1, ui.p.border), border_radius=ui.radius("card"), data="req-view")

    def _more(self, e=None) -> None:
        self.shown += self.STEP
        self.app.render()

    def _nothing(self) -> ft.Control:
        ui, counts = self.app.ui, self.profile.counts()
        if not counts["all"]:
            return wc.notice(ui, ui.t("req.rules.empty"), "info", data="req-rules-empty")
        if self.state == "open" and not counts[PROPOSED]:
            return wc.notice(ui, ui.t("req.rules.done_body"), "success", title=ui.t("req.rules.done"), actions=[
                wc.button(ui, ui.t("req.tab.report"), lambda e: self.go("report"), dense=True,
                          icon=ft.Icons.ARROW_FORWARD, data="req-to-report")], data="req-rules-done")
        return wc.caption(ui, ui.t("req.rules.none"), data="req-rules-none")

    def support(self, rule: Rule) -> ra.Support:
        return ra.support(rule, self.app.session.report, self.report_language())

    def _row(self, rule: Rule) -> ft.Control:
        """One line: its state, what it says, how strong it is, what the
        program does with it, where it stands."""
        ui, t, selected = self.app.ui, self.app.t, rule.id == self.selected
        conflict = self._held.get(rule.id)
        waits = conflict is not None and conflict.open
        doubtful = rule.state == PROPOSED and bool(rule.doubts)
        key = "conflict" if waits else "doubtful" if doubtful else rule.state
        icon = ft.Icons.COMPARE_ARROWS if waits else ft.Icons.HELP_OUTLINE if doubtful else STATE_ICONS[rule.state]
        colour = ui.p.warning if waits or doubtful else {
            CONFIRMED: ui.p.success, PROPOSED: ui.p.accent}.get(rule.state, ui.p.text_muted)
        found = self.support(rule)
        page = rule.where.get("page")
        facts = [*([wc.caption(ui, t(f"req.strength.{rule.strength}"))] if rule.strength != REQUIRED else []),
                 wc.chip(ui, t(f"req.support.{found.status}"), SUPPORT_LOOK[found.status][0],
                         icon=SUPPORT_LOOK[found.status][1]),
                 *([ft.Container(wc.caption(ui, t("handbook.page_ref", page=page)), width=52,
                                 alignment=ft.Alignment.CENTER_RIGHT)] if page else [])]
        said = wc.text(ui, words.describe(rule, t, ui.language), tk.TYPE_BODY, max_lines=2,
                       weight=ft.FontWeight.W_600 if selected else None)
        body = [ft.Icon(icon, color=colour, size=18, tooltip=t(f"req.state.{key}")),
                *([ft.Container(said, expand=True), *facts] if self._list_width() >= 520 else [ft.Column(
                    [said, ft.Row(facts, spacing=tk.SPACE_2, wrap=True)], spacing=2, expand=True)])]
        return ft.Container(
            ft.Row(body, spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ui.p.accent_subtle if selected else ui.p.surface,
            border=ft.Border.all(1, ui.p.accent if selected else ui.p.border), border_radius=ui.radius("card"),
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_2 + 2, vertical=tk.SPACE_1 + 2), ink=True,
            on_click=lambda e: self._toggle(rule), key=ft.ScrollKey(f"req-row-{rule.id}"), data=f"req-rule-{rule.id}")

    def _list_width(self) -> float:
        """The room the rules have: beside the document, or the whole page."""
        width = self.app.content_width
        return width * (1 - self.app.panes.get("requirements", self.SHARE)) if self.fills else width

    def _details(self, rule: Rule) -> ft.Control:
        """Everything behind the line: the sentence itself, what limits it,
        why to look closely, what the program can do, and the decision."""
        ui, t = self.app.ui, self.app.t
        source = self.profile.source(rule.source)
        lines: list[ft.Control] = []
        if rule.words:
            title = "req.words_own" if rule.by_hand else "req.words_summary" if source is not None \
                and source.kind == "programme" else "req.words"
            place = words.where_text(rule.where, t)
            lines.append(ft.Container(ft.Column([
                wc.section_label(ui, t(title) + (f", {place}" if place else "")),
                self._quoted(rule)], spacing=2),
                border=ft.Border(left=ft.BorderSide(3, ui.p.accent)), padding=ft.Padding.only(left=tk.SPACE_3),
                data="req-words"))
        for name, key in (("qualifiers", "req.qualifier"), ("conditions", "req.condition"),
                          ("exceptions", "req.exception")):
            if said := getattr(rule, name):
                lines.append(wc.text(ui, t(key, text="; ".join(said)), selectable=True, data=f"req-{name}"))
        if rule.corrected:
            read = Rule(kind=rule.kind)
            for name, value in rule.read.items():
                setattr(read, name, value)
            lines.append(wc.caption(ui, t("req.was_read", text=words.describe(read, t, ui.language)), data="req-was-read"))
        lines += self._before(rule)
        if rule.also:
            where = "; ".join(filter(None, (words.where_text(place, t) for place in rule.also[:6])))
            if where:
                lines.append(wc.caption(ui, t("req.also", where=where), data="req-also"))
        lines += [ft.Row([ft.Icon(ft.Icons.VISIBILITY_OUTLINED, size=16, color=ui.p.warning),
                          ft.Container(wc.text(ui, t(f"req.doubt.{doubt}"), data=f"req-doubt-{doubt}"), expand=True)],
                         spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.START)
                  for doubt in (rule.doubts if rule.state in (PROPOSED, DEFERRED) else ())]
        conflict = self._held.get(rule.id)
        if conflict is not None and rule.state != REJECTED and conflict.chosen is not rule:
            lines.append(wc.notice(ui, t("req.held" if conflict.open else "req.lost"), "warning", actions=[
                wc.button(ui, t("req.tab.conflicts", count=sum(c.open for c in self.conflicts)),
                          lambda e: self.go("conflicts"), dense=True, data="req-to-conflicts")], data="req-held"))
        lines.append(wc.caption(ui, words.why(self.support(rule), rule, self.app.session.report,
                                              self.report_language(), t, ui.language), data="req-why"))
        note = wc.text_field(ui, t("req.note"), rule.note, data=f"req-note-{rule.id}",
                             on_change=lambda e: setattr(rule, "note", (e.control.value or "")[:4_000]))
        note.dense = True
        note.on_blur = note.on_submit = lambda e: self.commit()
        lines += [wc.wide(note), ft.Row(self._decisions(rule), wrap=True, spacing=tk.SPACE_2, run_spacing=tk.SPACE_1)]
        return ft.Container(ft.Column(lines, spacing=tk.SPACE_2, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                            bgcolor=ui.p.surface, border=ft.Border.all(1, ui.p.accent),
                            border_radius=ui.radius("card"), padding=tk.SPACE_3, data="req-details")

    def _quoted(self, rule: Rule) -> ft.Control:
        """The document's sentence, the value in it in bold."""
        ui, at = self.app.ui, rule.words.find(rule.said) if rule.said else -1
        parts = [(rule.words, False)] if at < 0 else [
            (rule.words[:at], False), (rule.said, True), (rule.words[at + len(rule.said):], False)]
        return ft.Text(spans=[ft.TextSpan(text, ft.TextStyle(weight=ft.FontWeight.W_700) if bold else None)
                              for text, bold in parts if text],
                       size=ui.size(tk.TYPE_BODY[0]), color=ui.p.text, selectable=True, semantics_label=rule.words)

    def _before(self, rule: Rule) -> list[ft.Control]:
        """What the document that this one replaced had there."""
        t, before = self.app.t, rule.before
        how = before.get("how")
        if how == "new":
            said = t("req.before.new")
        elif how in ("same", "changed", "sent") and before.get("state") in STATES:
            state = t(f"req.state.{before['state']}").lower()
            text = ""
            if how == "changed":
                try:
                    former = Rule.from_dict({"id": rule.id, **before.get("content", {})})
                    text = words.describe(former, t, self.app.ui.language)
                except RequirementError:
                    return []
            said = t(f"req.before.{how}", state=state, **({"text": text} if text else {}))
        else:
            return []
        return [wc.caption(self.app.ui, said, data="req-before")]

    def _decisions(self, rule: Rule) -> list[ft.Control]:
        ui, t = self.app.ui, self.app.t

        def button(key, state, icon, kind="secondary"):
            return wc.button(ui, t(f"req.{key}"), lambda e: self.decide(rule, state), kind=kind, icon=icon, dense=True,
                             data=f"req-{key}-{rule.id}")

        correct = wc.button(ui, t("req.correct"), lambda e: self.dialogs.ask_correct(rule), dense=True,
                            icon=ft.Icons.EDIT_OUTLINED, data=f"req-correct-{rule.id}")
        confirm = button("confirm", CONFIRMED, ft.Icons.CHECK, "primary")
        reject = button("reject", REJECTED, ft.Icons.CLOSE)
        defer = button("defer", DEFERRED, ft.Icons.SCHEDULE)
        undo = button("undo", PROPOSED, ft.Icons.UNDO, "quiet")
        buttons = {PROPOSED: [confirm, correct, reject, defer], CONFIRMED: [correct, reject, undo],
                   REJECTED: [confirm, undo], DEFERRED: [confirm, correct, reject]}[rule.state]
        if rule.by_hand:
            buttons.append(wc.button(ui, t("req.remove_rule"), lambda e: self.remove_rule(rule), kind="quiet", dense=True,
                                     icon=ft.Icons.DELETE_OUTLINE, data=f"req-remove-{rule.id}"))
        return buttons

    def remove_rule(self, rule: Rule) -> None:
        """Only what the researcher wrote can be deleted; what the document
        says is rejected and stays."""
        if rule.by_hand:
            self.profile.rules = [other for other in self.profile.rules if other is not rule]
            self.selected = None
            self.commit()
            self.app.render()

    def footer(self) -> ft.Control | None:
        """The counts and the way to the next open rule, always in sight."""
        if self.profile is None or self.tab != "rules" or not self.profile.rules:
            return None
        ui, counts = self.app.ui, self.profile.counts()
        said = ui.t("req.footer", open=counts[PROPOSED], **{state: counts[state] for state in STATES[1:]})
        actions = [wc.button(ui, ui.t("req.next"), self._next, icon=ft.Icons.SKIP_NEXT, dense=True, data="req-next")] \
            if counts[PROPOSED] else [
                wc.button(ui, ui.t("req.tab.report"), lambda e: self.go("report"), kind="primary", dense=True,
                          icon=ft.Icons.ARROW_FORWARD, data="req-footer-report")]
        return ft.Container(ft.Row([
            ft.Semantics(live_region=True, content=wc.text(ui, said, tk.TYPE_LABEL, data="req-counts"), expand=True),
            *actions], spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ui.p.surface, border=ft.Border(top=ft.BorderSide(1, ui.p.border)), data="req-footer",
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_4, vertical=tk.SPACE_1 + 2))

    def _next(self, e=None) -> None:
        """The next rule nobody has decided about, after the open one."""
        self.state = "open" if self.state not in ("open", "all") else self.state
        rules = [rule for rule in self.visible() if rule.state == PROPOSED]
        if not rules:
            self.kind = self.only = "all"
            rules = [rule for rule in self.visible() if rule.state == PROPOSED]
        now = next((n for n, rule in enumerate(rules) if rule.id == self.selected), -1)
        following = rules[(now + 1) % len(rules)] if rules else None
        self.select(following)
        if following is not None:
            self.app.reveal(f"req-row-{following.id}")

    # --------------------------------------------------------------- documents
    def _documents(self) -> ft.Control:
        ui, sources = self.app.ui, self.profile.sources
        body: list[ft.Control] = [self._document(source) for source in sources if not source.replaced]
        if not body:
            body.append(wc.empty_state(ui, ft.Icons.RULE, ui.t("req.docs.none"), ui.t("req.empty.body"), actions=[
                wc.button(ui, ui.t("req.add_document"), action=self.add_action, kind="primary",
                          icon=ft.Icons.UPLOAD_FILE, disabled=self.busy, data="req-add-first")], data="req-docs-empty"))
        else:
            body.insert(0, wc.readable(wc.caption(ui, ui.t("req.docs.know"))))
        body.append(ft.Row([wc.button(ui, ui.t("req.add_rule"), lambda e: self.dialogs.ask_add(), kind="quiet",
                                      icon=ft.Icons.ADD, data="req-add-rule")]))
        body += [wc.caption(ui, f"{self.title_of(source)}: {ui.t('req.source.replaced').lower()}",
                            data=f"req-replaced-{source.id}") for source in sources if source.replaced]
        body.append(wc.readable(wc.caption(ui, ui.t("req.page.limits"))))
        return ft.Column(body, spacing=tk.SPACE_3, horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                         data="req-documents")

    def _document(self, source: Source) -> ft.Control:
        ui, t = self.app.ui, self.app.t
        rules = [rule for rule in self.profile.rules if rule.source == source.id]
        open_ = sum(rule.state == PROPOSED for rule in rules)

        def field(name: str, **more) -> ft.Control:
            box = wc.text_field(ui, t(f"req.source.{name}"), getattr(source, name), data=f"req-{name}-{source.id}", **more)
            box.on_blur = box.on_submit = lambda e: self.correct_source(source, name, e.control.value or "")
            return cell(box)

        def cell(control) -> ft.Control:
            """A place in the row that the control fills."""
            control.dense = control.expand = True
            return ft.Row([control], col={"xs": 12, "md": 6, "xl": 4})

        level = wc.dropdown(ui, t("req.source.level"), [("", t("req.level.none")), *(
            (key, t(f"req.level.{key}")) for key in self.LEVELS)], source.level, width=None,
            on_select=lambda e: self.correct_source(source, "level", e.control.value or "", render=True),
            data=f"req-level-{source.id}")
        fields: list[ft.Control] = [field("title"), cell(level)]
        if source.kind != "manual":
            language = wc.dropdown(ui, t("req.source.language"), [
                (key, t(f"library.lang.{key}")) for key in ("en", "lv", "ru", "other")], source.language or "other",
                width=None, on_select=lambda e: self.correct_source(source, "language", e.control.value or ""),
                data=f"req-language-{source.id}")
            fields += [field("institution"), field("faculty"), field("programme"), field("used_for"), field("dated"),
                       cell(language), field("url", hint="https://")]
        said = [ft.Row([ft.Container(wc.text(ui, t(
                            "req.source.says_page" if found.get("page") else "req.source.says",
                            text=found["words"], page=found.get("page")), selectable=True), expand=True),
                        wc.button(ui, t("req.source.use"), lambda e, n=name, f=found: self.correct_source(
                            source, n, f["text"], render=True), dense=True, kind="quiet", icon=ft.Icons.CHECK,
                            data=f"req-found-{name}-{source.id}")], spacing=tk.SPACE_2)
                for name, found in source.found.items() if found.get("text") and not getattr(source, name)]
        actions = []
        if source.kind != "manual":
            actions.append(wc.button(ui, t("req.docs.show"), lambda e: self.look_at(source), dense=True,
                                     icon=ft.Icons.VISIBILITY_OUTLINED, data=f"req-look-{source.id}"))
            actions.append(wc.button(ui, t("req.docs.replace"), action=self._replacer(source), dense=True,
                                     icon=ft.Icons.UPLOAD_FILE, disabled=self.busy, data=f"req-replace-{source.id}"))
        actions.append(wc.button(ui, t("req.docs.remove"), lambda e: self.dialogs.ask_remove(source), kind="quiet",
                                 dense=True, icon=ft.Icons.DELETE_OUTLINE, data=f"req-take-out-{source.id}"))
        return wc.card(ui, [
            ft.ResponsiveRow(fields, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3), *said,
            *(wc.caption(ui, line, selectable=True) for line in self.how_read(source)),
            wc.text(ui, t("req.docs.rules", count=len(rules), open=open_), tk.TYPE_LABEL)],
            actions=actions, padding=tk.SPACE_4, data=f"req-document-{source.id}")

    LEVELS = ("institution", "faculty", "programme", "supervisor", "journal", "organisation", "own")

    def how_read(self, source: Source) -> list[str]:
        """Where the text came from, and what of the document it misses."""
        t, read = self.app.t, source.reading
        if source.kind == "programme":
            return [t("req.source.read_programme", date=read.get("read_on", "—"))]
        if source.kind == "manual":
            return [t("req.source.manual")]
        if source.kind == "file" or source.id in self.view.absent or not source.sha256:
            return [t("req.source.read_file")]
        lines = [t("req.source.file", name=source.file_name, size=_size(source.size), date=source.added_at[:10])]
        ocr, left = read.get("ocr_pages") or [], read.get("left_out") or []
        if len(ocr) < (source.pages or 1):
            lines.append(t("req.source.read_text"))
        if ocr:
            lines.append(t("req.source.read_ocr", pages=words.page_ranges(ocr)))
        if left:
            lines.append(t("req.source.read_left", pages=words.page_ranges(left)))
        lines.append(t("req.source.fingerprint", sha=source.sha256))
        return lines

    def correct_source(self, source: Source, name: str, value: str, *, render: bool = False) -> None:
        if name == "url" and value.strip() and not value.strip().startswith(("http://", "https://")):
            self.feedback, render = (self.app.t("req.source.url_wrong"), "warning"), True
        elif source.correct(name, value):
            self.commit()
        if render:
            self.app.render()

    def look_at(self, source: Source) -> None:
        self.tab, self.only, self.state, self.kind = "rules", source.id if len(self.profile.sources) > 1 else "all", "all", "all"
        self.select(None, render=False)
        self.view.show(source)
        self.app.render()

    def remove_source(self, source: Source) -> None:
        """Out of the profile with its rules, and with the documents it had
        replaced. The stored file goes when no profile has it."""
        gone = {source.id}
        while (former := next((s for s in self.profile.sources if s.id in gone and s.replaces
                               and s.replaces not in gone), None)) is not None:
            gone.add(former.replaces)
        documents = [s for s in self.profile.sources if s.id in gone]
        self.profile.sources = [s for s in self.profile.sources if s.id not in gone]
        self.profile.rules = [rule for rule in self.profile.rules if rule.source not in gone]
        self.selected, self.only = None, "all"
        self.view.reset()
        if self.commit():
            self.store.tidy(documents)
        self.app.render()

    # ----------------------------------------------------- reading a document
    async def _on_added(self, e) -> None:
        await self.add_files(getattr(e, "files", None))

    def _replacer(self, source: Source) -> ft.PickFiles:
        """Its own window for choosing a file: the answer says by itself which
        document the new one replaces."""
        if source.id not in self._replacers:
            async def chosen(e) -> None:
                await self.add_files(getattr(e, "files", None), replacing=source.id)

            self._replacers[source.id] = self._picker(chosen, DOCUMENTS)
        return self._replacers[source.id]

    async def add_files(self, files, *, replacing: str | None = None) -> None:
        """Read the chosen document in a thread. Without an open profile one
        is made for it: most guides are a profile of their own."""
        if not files or self.busy:
            return
        picked = files[0]
        path = getattr(picked, "path", None) or None
        data = getattr(picked, "bytes", None) or getattr(picked, "data", None)
        name = str(getattr(picked, "name", "") or Path(path or "document").name)
        if not data and path:
            try:
                data = await asyncio.to_thread(Path(path).read_bytes)
            except OSError as error:
                self.feedback = (self.app.t("req.read.failed", name=name, reason=str(error)), "danger")
                self.app.render()
                return
        await self.read_in(name, data or b"", replacing=replacing)

    async def read_in(self, name: str, data: bytes, *, replacing: str | None = None, ocr: bool = False,
                   ocr_language: str = "eng", without_ocr: bool = False) -> None:
        from research_library import LibraryError

        app, loop = self.app, asyncio.get_running_loop()
        self.busy, self.feedback, self.pending = True, None, None
        self.progress = app.t("req.read.reading", name=name)
        self._cancel = cancel = threading.Event()
        app.render()

        def progress(stage, done, total):
            if stage == "ocr":
                loop.call_soon_threadsafe(self._progressed, name, done, total)

        try:
            read = await asyncio.to_thread(rs.read_document, name, data, ocr=ocr, ocr_language=ocr_language,
                                           progress=progress, cancel=cancel)
        except LibraryError as error:
            pictures = [] if ocr or without_ocr or error.reason != "no_text" else \
                await asyncio.to_thread(_pictures_of, name, data)
            if pictures:
                self.pending = {"name": name, "data": data, "pages": pictures, "replacing": replacing}
            elif error.reason == "cancelled":
                self.feedback = (app.t("library.cancelled", name=name), "info")
            else:
                self.feedback = (app.t("req.read.failed", name=name,
                                       reason=app.pages["library"].error_text(error)), "danger")
            read = None
        except Exception as error:          # a file that one of the readers cannot take
            self.feedback = (app.t("req.read.failed", name=name, reason=str(error) or type(error).__name__), "danger")
            read = None
        finally:
            self.busy, self.progress, self._cancel = False, "", None
        if read is not None:
            left = read.source.reading["left_out"]
            if left and not ocr and not without_ocr:
                self.pending = {"name": name, "data": data, "pages": left, "replacing": replacing}
            else:
                self.take(read, data, replacing)
        app.render()

    def _progressed(self, name: str, done: int, total: int) -> None:
        if self.busy:
            self.progress = self.app.t("req.read.ocr", name=name, done=done, total=total)
            self.app.render()

    def cancel(self, e=None) -> None:
        if self._cancel is not None:
            self._cancel.set()

    def take(self, read: rs.Reading, data: bytes, replacing: str | None = None) -> None:
        """Keep the document and its proposals; the first of them opens."""
        app, t = self.app, self.app.t
        if self.profile is None:
            self.profile = Profile(name=read.source.title or t("req.untitled"))
        old = self.profile.source(replacing) if replacing else None
        name = read.source.file_name
        try:
            self.store.keep(read.source, data)
            counts = rs.replace_document(self.profile, old, read) if old is not None else None
            if old is None:
                rs.add_document(self.profile, read)
        except (RequirementError, OSError) as error:
            reason = t("req.read.twice") if str(error) in ("twice", "same_document") else str(error)
            self.feedback = (t("req.read.failed", name=name, reason=reason), "danger")
            return
        self.commit()
        self.tab, self.state, self.kind, self.only = "rules" if read.rules else "documents", "open", "all", "all"
        self.selected = None
        if read.rules:
            self.select(next((rule for rule in self.visible() if rule.source == read.source.id), None), render=False)
        if self.feedback is None:
            self.feedback = (t("req.read.replaced", **counts), "info") if counts is not None else (
                (t("req.read.done", name=name, count=len(read.rules)), "success") if read.rules else
                (t("req.read.none", name=name), "warning"))
        app.status(self.feedback[0], self.feedback[1])

    def _ocr_question(self) -> ft.Control:
        """Pages that are pictures: the researcher says in which language they
        are, or leaves them out."""
        from workspace_library import OCR_CHOICES
        from workspace_questionnaires import ocr_language_name

        ui, t, wait = self.app.ui, self.app.t, self.pending
        pages = words.page_ranges(wait["pages"])
        available, languages = self.app.pages["library"].ocr_engine()
        if not available:
            return wc.notice(ui, t("req.docs.ocr_unavailable", name=wait["name"], pages=pages), "warning", actions=[
                wc.button(ui, t("req.docs.ocr_leave"), self.without_pictures, dense=True, data="req-ocr-leave")],
                data="req-ocr")
        offered = [code for code in ("lav+eng", "rus+eng", *OCR_CHOICES)
                   if all(part in languages for part in code.split("+"))] or ["eng"]
        wait.setdefault("language", {"lv": "lav+eng", "ru": "rus+eng"}.get(ui.language, "eng"))
        if wait["language"] not in offered:
            wait["language"] = offered[0]
        return wc.notice(ui, t("req.docs.ocr_body", name=wait["name"], pages=pages), "info", actions=[
            wc.dropdown(ui, t("req.docs.ocr_language"), [(code, ocr_language_name(ui.language, code) or code)
                                                         for code in offered], wait["language"], width=240,
                        on_select=lambda e: wait.update(language=e.control.value), data="req-ocr-language"),
            wc.button(ui, t("req.docs.ocr"), self.with_ocr, kind="primary", icon=ft.Icons.DOCUMENT_SCANNER_OUTLINED,
                      data="req-ocr-run"),
            wc.button(ui, t("req.docs.ocr_leave"), self.without_pictures, kind="quiet", data="req-ocr-leave")],
            data="req-ocr")

    async def with_ocr(self, e=None) -> None:
        wait = self.pending
        if wait is not None:
            await self.read_in(wait["name"], wait["data"], replacing=wait["replacing"], ocr=True,
                            ocr_language=wait.get("language", "eng"))

    async def without_pictures(self, e=None) -> None:
        wait = self.pending
        if wait is not None:
            await self.read_in(wait["name"], wait["data"], replacing=wait["replacing"], without_ocr=True)

    # ----------------------------------------------------------- contradictions
    def _contradictions(self) -> ft.Control:
        ui, t = self.app.ui, self.app.t
        if not self.conflicts:
            return ft.Column([wc.notice(ui, t("req.conflict.none_body"), "success", title=t("req.conflict.none"),
                                        data="req-conflict-none")],
                             horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        return ft.Column([wc.readable(wc.text(ui, t("req.conflict.intro"))),
                          *(self._conflict(conflict) for conflict in self.conflicts),
                          wc.readable(wc.caption(ui, t("req.conflict.both")))], spacing=tk.SPACE_3,
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH, data="req-conflicts")

    def _conflict(self, conflict: ra.Conflict) -> ft.Control:
        """The rules side by side: whose they are, from when, in which words."""
        ui, t, language = self.app.ui, self.app.t, self.app.ui.language
        reason, picked = self.report.reasons.get(conflict.key, ""), self.report.picked.get(conflict.key)
        cells = []
        for rule in conflict.rules:
            source = self.profile.source(rule.source)
            chosen = conflict.chosen is rule or conflict.open and picked == rule.id
            level = t(f"req.level.{source.level or 'none'}") if source else ""
            place = words.where_text(rule.where, t)
            cells.append(ft.Container(ft.Column([
                wc.text(ui, words.value_text(rule, t, language), tk.TYPE_TITLE_S, weight=ft.FontWeight.W_600),
                ft.Row([wc.chip(ui, t(f"req.strength.{rule.strength}")),
                        wc.chip(ui, t(f"req.state.{rule.state}"), "success" if rule.state == CONFIRMED else "neutral")],
                       wrap=True, spacing=tk.SPACE_1),
                self._quoted(rule),
                *(wc.caption(ui, t("req.condition" if name == "conditions" else "req.exception", text="; ".join(said)))
                  for name in ("conditions", "exceptions") if (said := getattr(rule, name))),
                wc.caption(ui, ", ".join(filter(None, (self.title_of(source), place))), selectable=True),
                wc.caption(ui, f"{t('req.source.level')}: {level}"),
                wc.caption(ui, t("req.conflict.date", date=source.dated) if source and source.dated else
                           t("req.conflict.no_date")),
                *([wc.button(ui, t("req.conflict.choose"), lambda e, r=rule: self.pick(conflict, r), dense=True,
                             icon=ft.Icons.RADIO_BUTTON_CHECKED if chosen else ft.Icons.RADIO_BUTTON_UNCHECKED,
                             data=f"req-choose-{rule.id}")] if conflict.open else [])],
                spacing=tk.SPACE_1 + 2), padding=tk.SPACE_3, border_radius=ui.radius("card"),
                bgcolor=ui.p.success_subtle if chosen else ui.p.surface_alt, col={"xs": 12, "md": 6},
                border=ft.Border.all(1, ui.p.success if chosen else ui.p.border), data=f"req-side-{rule.id}"))
        name = words.name(conflict.rules[0], t)
        body: list[ft.Control] = [ft.ResponsiveRow(cells, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3)]
        if conflict.open:
            decision = conflict.decision
            former = self.profile.rule(decision.chosen) if decision is not None and decision.chosen else None
            if former is not None:
                body.append(wc.caption(ui, t(
                    "req.conflict.sent" if decision.sent else "req.conflict.reopened", reason=decision.reason,
                    rule=words.describe(former, t, language)), data="req-reopened"))
            field = wc.text_field(ui, t("req.conflict.reason"), reason, data=f"req-reason-{conflict.key}",
                                  on_change=lambda e: self.report.reasons.update({conflict.key: e.control.value or ""}))
            field.expand, field.on_submit = True, lambda e: self.settle(conflict)
            body.append(ft.Row([field, wc.button(ui, t("req.conflict.decide"), lambda e: self.settle(conflict),
                                                 kind="primary", icon=ft.Icons.CHECK, data=f"req-decide-{conflict.key}")],
                               spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER))
        else:
            body.append(wc.text(ui, t("req.conflict.chosen", rule=words.describe(conflict.chosen, t, language),
                                      reason=conflict.decision.reason), selectable=True, data="req-chosen"))
            body.append(ft.Row([wc.button(ui, t("req.conflict.again"), lambda e: self.reopen(conflict), kind="quiet",
                                          dense=True, icon=ft.Icons.UNDO, data=f"req-again-{conflict.key}")]))
        return wc.card(ui, body, title=name, padding=tk.SPACE_4, data=f"req-conflict-{conflict.key}",
                       border=ui.p.warning if conflict.open else None)

    def pick(self, conflict: ra.Conflict, rule: Rule) -> None:
        """One of the rules is marked; the decision still needs its reason."""
        self.report.picked[conflict.key] = rule.id
        self.feedback = None
        self.app.request_focus(f"req-reason-{conflict.key}")
        self.app.render()

    def settle(self, conflict: ra.Conflict) -> None:
        picked, reason = self.report.picked.get(conflict.key), self.report.reasons.get(conflict.key, "")
        needed = "" if picked and reason.strip() else "reason_needed" if picked else "pick_needed"
        if needed:
            self.feedback = (self.app.t(f"req.conflict.{needed}"), "warning")
            if picked:
                self.app.request_focus(f"req-reason-{conflict.key}")
            self.app.render()
            return
        ra.settle(self.profile, conflict, picked, reason)
        self.report.reasons.pop(conflict.key, None)
        self.report.picked.pop(conflict.key, None)
        self.feedback = None
        self.commit()
        self.app.render()

    def reopen(self, conflict: ra.Conflict) -> None:
        if conflict.decision is not None:
            self.report.reasons[conflict.key] = conflict.decision.reason
            self.report.picked[conflict.key] = conflict.decision.chosen
        ra.reopen(self.profile, conflict)
        self.commit()
        self.app.render()

    # ----------------------------------------------------------- a profile file
    async def _on_file(self, e) -> None:
        files = getattr(e, "files", None)
        if files:
            data = getattr(files[0], "bytes", None)
            self.open_file(data if data else str(getattr(files[0], "path", "") or ""))

    def open_file(self, source) -> None:
        import requirement_file as rf

        t = self.app.t
        try:
            profile, intact = rf.read(source)
        except rf.ProfileFileError as error:
            self.feedback = (t("req.file.error", reason=t(f"req.file.error.{error.key}")), "danger")
        except OSError as error:
            self.feedback = (t("req.file.error", reason=str(error)), "danger")
        else:
            self.profile = profile
            self.commit()
            self.open_profile(profile.id)
            said = t("req.file.opened", name=profile.name, count=len(profile.rules))
            self.feedback = (said, "success") if intact else (f"{said} {t('req.file.changed')}", "warning")
        self.app.render()


def _size(count: int) -> str:
    return f"{count / 1024 ** 2:.1f} MB" if count >= 100_000 else f"{max(1, round(count / 1024))} KB"


def _pictures_of(name: str, data: bytes) -> list[int]:
    """The pages of a PDF without any text that show a picture."""
    from research_library import extract

    if not name.lower().endswith(".pdf"):
        return []
    try:
        return sorted({page for key, values in extract(data, "pdf").notes if key == "ocr_off"
                       for page in values.get("pages", ())})
    except Exception:
        return []


__all__ = ["RequirementsPage"]
