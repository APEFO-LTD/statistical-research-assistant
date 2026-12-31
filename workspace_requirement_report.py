"""What a profile of requirements would change in the report (docs D54): the
settings now and by the profile, each with the sentence behind it; what is
held back; what stays for the researcher to check. Applying is one button,
and it touches nothing but how the report looks."""

from __future__ import annotations

from dataclasses import fields
from types import SimpleNamespace

import flet as ft

import requirement_apply as ra
import requirement_profiles as rp
import requirement_words as words
from requirement_rules import (
    AT_LEAST, CONFIRMED, EXAMPLE, IS, KINDS, OPTIONAL, PROPOSED, Rule,
)
import workspace_components as wc
import workspace_tokens as tk
from workspace_text import count_text, label

# Kinds beside which the researcher's own numbers stand (requirement_profiles).
OWN_NUMBERS = {"minimum_sample": "sample", "reliability": "reliability", "assumptions": "distributions",
               "descriptives": "statistics", "ai_use": "ai"}
_SAMPLES = {"group": "per_group", "correlation": "correlation", "whole": "per_sample"}


def own_numbers(app, rule: Rule, rules, entries) -> list[tuple[str, bool]]:
    """(text, worth a look) for what the report has where a rule asks for
    something; nothing here is a verdict (docs D38)."""
    asks = "letters" if (rule.kind, rule.place) == ("font_size", "figures") else OWN_NUMBERS.get(rule.kind)
    if asks is None or not entries and asks != "ai":
        return []
    least = {_SAMPLES[one.place]: one.value for one in rules if one.kind == "minimum_sample"
             and one.relation in (AT_LEAST, IS) and isinstance(one.value, (int, float)) and one.place in _SAMPLES}
    if asks == "sample" and rule.place in _SAMPLES:
        # The rule's own number, whatever another one says.
        least = {_SAMPLES[rule.place]: least.get(_SAMPLES[rule.place], 0)}
    projects = app.projects
    ai = projects.project.ai_requests() if asks == "ai" and projects.active else None
    found = rp.own_numbers(SimpleNamespace(own=asks), SimpleNamespace(value=lambda key: least), entries,
                           title=app.session.result_title, ai=ai, width=app.session.report.layout.text_width)
    if asks == "sample":
        wanted = {"group": ("group",), "correlation": ("pairs",), "whole": ("sample",)}[rule.place]
        found = tuple(own for own in found if own.key in wanted) or tuple(
            own for own in found if own.key == "no_sample")
    said = []
    for own in found:
        values = dict(own.values)
        if "method" in values:
            values["method"] = label(app.ui.language, values["method"])
        said.append((app.t(f"reports.own.{own.key}", **values), own.look))
    return said


def rule_line(app, rule: Rule, source: str, says=(), *, icon=None, colour=None, data=None,
              why: str = "") -> ft.Control:
    """A rule with where it is written, and under it what the report has."""
    ui, t = app.ui, app.t
    place = words.where_text(rule.where, t)
    look = any(flag for _, flag in says)
    lines: list[ft.Control] = [
        wc.text(ui, words.describe(rule, t, ui.language) if rule.value is not None or not rule.words
                else f"{words.name(rule, t)}: {rule.words}", selectable=True)]
    if rule.strength in (OPTIONAL, EXAMPLE) or rule.conditions:
        lines.append(wc.caption(ui, "; ".join([t(f"req.strength.{rule.strength}"), *rule.conditions])))
    lines += [wc.text(ui, text, color=ui.p.text if flag else ui.p.text_secondary, selectable=True,
                      weight=ft.FontWeight.W_600 if flag else None, data="req-own") for text, flag in says]
    if why:
        lines.append(wc.caption(ui, why))
    lines.append(wc.caption(ui, ", ".join(filter(None, (source, place))), selectable=True))
    return ft.Row([
        ft.Container(ft.Icon(ft.Icons.VISIBILITY_OUTLINED if look else icon or ft.Icons.CIRCLE,
                             size=16 if look or icon else 6,
                             color=ui.p.warning if look else colour or ui.p.text_muted),
                     width=20, padding=ft.Padding.only(top=2 if look or icon else 7), alignment=ft.Alignment.TOP_CENTER),
        ft.Column(lines, spacing=2, expand=True)], spacing=tk.SPACE_2,
        vertical_alignment=ft.CrossAxisAlignment.START, data=data)


def sorted_out(rules, report, language: str) -> dict[str, list[tuple[Rule, ra.Support]]]:
    """Confirmed rules by what the program does with them."""
    found = {status: [] for status in ra.SUPPORTS}
    for rule in sorted(rules, key=lambda rule: list(KINDS).index(rule.kind)):
        support = ra.support(rule, report, language)
        found[support.status].append((rule, support))
    return found


class ReportView:
    def __init__(self, page):
        self.page = page
        self.opened: set[str] = {"req-check"}
        self.reset()

    def reset(self) -> None:
        self.ticks: dict[str, bool] = {}        # what the researcher chose otherwise
        self.reasons: dict[str, str] = {}       # typed beside a contradiction, not decided yet
        self.picked: dict[str, str] = {}        # and the rule chosen there
        self.message: tuple[str, str] | None = None

    @property
    def app(self):
        return self.page.app

    def changes(self) -> list[ra.Change]:
        return ra.changes(self.page.profile, self.app.session.report, self.page.report_language())

    def ticked(self, change: ra.Change) -> bool:
        return self.ticks.get(change.setting, change.ticked)

    # ---------------------------------------------------------------- the view
    def build(self) -> ft.Control:
        ui, t, page, profile = self.app.ui, self.app.t, self.page, self.page.profile
        report, language = self.app.session.report, page.report_language()
        every, usable = self.changes(), ra.usable(profile)
        body: list[ft.Control] = [wc.readable(wc.text(ui, t("req.report.intro"))), *self._applied()]
        if self.message:
            body.append(wc.notice(ui, *self.message, actions=[
                wc.button(ui, t("req.report.go"), lambda e: self.app.navigate("reports"), dense=True,
                          icon=ft.Icons.DESCRIPTION_OUTLINED, data="req-report-go")], data="req-report-done"))
        if not any(rule.state == CONFIRMED for rule in profile.active):
            body.append(wc.notice(ui, t("req.report.no_rules"), "info", actions=[
                wc.button(ui, t("req.tab.rules_done"), lambda e: page.go("rules"), dense=True, data="req-to-rules")],
                data="req-report-none"))
        else:
            body.append(self._settings(every))
        kinds = sorted_out(usable, report, language)
        entries = self.app.session.report_entries()
        held = [(rule, "") for conflict in page.conflicts if conflict.open for rule in conflict.rules
                if rule.state == CONFIRMED]
        for key, rows, icon in (
                ("held", held, ft.Icons.COMPARE_ARROWS),
                ("check", [(rule, "") for rule, _ in kinds[ra.CHECK]], None),
                ("cannot", [(rule, words.why(found, rule, report, language, t, ui.language))
                            for rule, found in kinds[ra.UNSUPPORTED]], ft.Icons.BLOCK),
                ("always", [(rule, "") for rule, _ in kinds[ra.ALWAYS]], ft.Icons.CHECK)):
            if rows:
                body.append(self._section(key, rows, icon, usable, entries))
        if waiting := profile.counts()[PROPOSED]:
            body.append(wc.caption(ui, t("req.report.open", count=waiting), data="req-report-open"))
        body += self._exports()
        body.append(wc.readable(wc.caption(ui, t("req.page.limits"))))
        return ft.Column(body, spacing=tk.SPACE_3, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, data="req-report")

    def _applied(self) -> list[ft.Control]:
        """Which version the report follows, and whether the profile is
        another one by now."""
        ui, t, applied = self.app.ui, self.app.t, self.app.session.report.profile
        if applied is None or applied.id != self.page.profile.id:
            return []
        same = applied.fingerprint == self.page.profile.fingerprint()
        off = wc.button(ui, t("req.report.off"), self.take_off, kind="quiet", dense=True, icon=ft.Icons.LINK_OFF,
                        data="req-report-off")
        return [wc.notice(ui, t("req.report.applied" if same else "req.report.newer", version=applied.version,
                                date=applied.applied_at[:10]), "success" if same else "warning", actions=[off],
                          data="req-report-applied")]

    def _source(self, rule: Rule) -> str:
        return self.page.title_of(self.page.profile.source(rule.source))

    def _settings(self, every: list[ra.Change]) -> ft.Control:
        ui, t, language = self.app.ui, self.app.t, self.app.ui.language
        rows: list[ft.Control] = []
        wide = self.app.content_width >= 1000
        for change in every:
            now, then = (words.setting_value(change.setting, value, t, language) for value in (change.now, change.then))
            name = words.setting_name(change.setting, t)
            where = "; ".join(dict.fromkeys(", ".join(filter(None, (self._source(rule), words.where_text(rule.where, t))))
                                            for rule in change.rules))
            source = ft.Container(wc.caption(ui, where, max_lines=1 if wide else None), tooltip=where,
                                  **({"width": 330} if wide else {"expand": True}))
            behind = ft.Row([source, wc.button(
                ui, t("req.show_words"), lambda e, r=change.rules[0]: self.show_rule(r), kind="quiet", dense=True,
                icon=ft.Icons.VISIBILITY_OUTLINED, data=f"req-behind-{change.setting}")], spacing=tk.SPACE_2,
                vertical_alignment=ft.CrossAxisAlignment.CENTER)
            if change.same:
                head = ft.Row([ft.Container(ft.Icon(ft.Icons.CHECK, size=18, color=ui.p.success), width=40,
                                            alignment=ft.Alignment.CENTER),
                               ft.Container(wc.text(ui, t("req.report.same", names=f"{name}, {now}")), expand=True)],
                              spacing=0, vertical_alignment=ft.CrossAxisAlignment.CENTER)
            else:
                allowed = "" if change.ticked else f" ({t('req.report.allowed')})"
                head = wc.check_line(ui, f"{name}: {t('req.report.now').lower()} {now}, "
                                         f"{t('req.report.then').lower()} {then}{allowed}", self.ticked(change),
                                     on_change=lambda e, s=change.setting: self._tick(s, bool(e.control.value)),
                                     data=f"req-tick-{change.setting}")
            line = ft.Row([ft.Container(head, expand=True), behind], spacing=tk.SPACE_2,
                          vertical_alignment=ft.CrossAxisAlignment.CENTER) if wide else \
                ft.Column([head, ft.Container(behind, padding=ft.Padding.only(left=40))], spacing=0)
            rows.append(ft.Container(line, data=f"req-change-{change.setting}"))
        chosen = [change for change in every if not change.same and self.ticked(change)]
        if not rows:
            rows.append(wc.text(ui, t("req.report.nothing"), data="req-report-nothing"))
        applied = self.app.session.report.profile
        current = applied is not None and applied.fingerprint == self.page.profile.fingerprint()
        actions = [wc.button(ui, t("req.report.apply", count=len(chosen)), self.apply, kind="primary",
                             icon=ft.Icons.DONE_ALL, data="req-apply")] if chosen else [] if current else [
            wc.button(ui, t("req.report.apply_none"), self.apply, icon=ft.Icons.LINK, data="req-apply")]
        return wc.card(ui, [ft.Column(rows, spacing=0 if wide else tk.SPACE_2)], actions=actions, padding=tk.SPACE_4,
                       data="req-changes")

    def _tick(self, setting: str, value: bool) -> None:
        self.ticks[setting] = value
        self.app.render()

    def _section(self, key: str, rows, icon, usable, entries) -> ft.Control:
        ui = self.app.ui

        def build() -> list[ft.Control]:
            return [ft.Container(ft.Column([
                rule_line(self.app, rule, self._source(rule), own_numbers(self.app, rule, usable, entries), icon=icon, why=why)
                for rule, why in rows], spacing=tk.SPACE_3, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                padding=ft.Padding.only(left=tk.SPACE_4, right=tk.SPACE_4, bottom=tk.SPACE_4))]

        return wc.expansion(ui, wc.heading(ui, ui.t(f"req.report.{key}", count=len(rows)), tk.TYPE_TITLE_S),
                            key=f"req-{key}", opened=self.opened, build=build, on_open=self.app.render,
                            data=f"req-section-{key}")

    def show_rule(self, rule: Rule) -> None:
        page = self.page
        page.tab, page.state, page.kind, page.only = "rules", "all", "all", "all"
        page.select(rule)
        self.app.reveal(f"req-row-{rule.id}")

    # ------------------------------------------------------------------- applying
    def apply(self, e=None) -> None:
        """The settings the researcher left ticked, and with them a full copy
        of the confirmed rules for the project."""
        from workspace_state import AppliedProfile

        page, session, language = self.page, self.app.session, self.page.report_language()
        chosen = [change for change in self.changes() if not change.same and self.ticked(change)]
        copy = ra.snapshot(page.profile, chosen)
        if not page.commit():                   # the number of the version is part of the profile
            self.app.render()
            return
        values = ra.with_changes(session.report, chosen, language)
        copy["layout"] = values.get("layout", session.report.layout).to_dict()
        self.app.pages["reports"].leave_own_layout()
        session.profile_copy = copy
        session.update_report(programme=None, profile=AppliedProfile.from_dict(copy), **values)
        self.ticks = {}
        self.message = (self.app.t("req.report.done", version=copy["version"], count=len(chosen)), "success")
        self.app.status(*self.message)
        self.app.render()

    def take_off(self, e=None) -> None:
        """The report keeps its settings and follows no profile any more."""
        self.app.session.profile_copy = {}
        self.app.session.update_report(profile=None)
        self.message = None
        self.app.render()

    # ------------------------------------------------------ the exported reports
    def _exports(self) -> list[ft.Control]:
        """The exports, each with the settings it was written with."""
        ui, t, projects = self.app.ui, self.app.t, self.app.projects
        kept = [export for export in projects.project.report_exports() if export["settings"]] if projects.active else []
        if not kept:
            return []

        def build() -> list[ft.Control]:
            rows: list[ft.Control] = [wc.readable(wc.caption(ui, t("req.exports.body")))]
            shown, rest = wc.first_of(ui, kept, 10, key="req-exports-rest", opened=self.opened, render=self.app.render)
            for number, export in enumerate(shown):
                profile = export["settings"].get("profile") or {}
                line = t("req.exports.line", date=export["at"][:16].replace("T", " "), format=export["format"].upper(),
                         results=count_text(ui.language, len(export["runs"]), "results"))
                if profile.get("name"):
                    line += " · " + t("req.exports.profile", name=profile["name"], version=profile.get("version", ""))
                rows.append(ft.Row([ft.Container(wc.text(ui, line), expand=True), wc.button(
                    ui, t("req.exports.again"), lambda e, x=export: self.as_exported(x), dense=True,
                    icon=ft.Icons.HISTORY, data=f"req-export-{number}")], spacing=tk.SPACE_2))
            return [ft.Container(ft.Column(rows + rest, spacing=tk.SPACE_2, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                                 padding=ft.Padding.only(left=tk.SPACE_4, right=tk.SPACE_4, bottom=tk.SPACE_4))]

        return [wc.expansion(ui, wc.heading(ui, t("req.exports.title"), tk.TYPE_TITLE_S), key="req-exports",
                             opened=self.opened, build=build, on_open=self.app.render, data="req-section-exports")]

    def as_exported(self, export: dict) -> None:
        """The report as it was when that file was written: its settings, and
        its results in their order. The results themselves never changed."""
        from workspace_state import ReportSettings

        session, projects, date = self.app.session, self.app.projects, export["at"][:10]
        settings = ReportSettings.from_dict(export["settings"])
        by_record = {entry.record_id: entry for entry in session.results if entry.record_id}
        found = [by_record[run] for run in export["runs"] if run in by_record]
        missing = len(export["runs"]) - len(found)
        if found:
            for entry in session.results:
                entry.in_report = entry in found
            session.report_order = [entry.id for entry in found]
            session.notify("report")
        profile = settings.profile
        session.profile_copy = projects.project.requirement_profile(profile.id, profile.fingerprint) if profile else {}
        self.app.pages["reports"].leave_own_layout()
        session.update_report(**{field.name: getattr(settings, field.name) for field in fields(settings)})
        self.message = (self.app.t("req.exports.missing", count=missing, date=date), "warning") if missing else (
            self.app.t("req.exports.done", date=date), "success")
        self.app.status(*self.message)
        self.app.render()


__all__ = ["ReportView", "own_numbers", "rule_line", "sorted_out"]
