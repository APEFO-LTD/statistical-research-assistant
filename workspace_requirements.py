"""*Requirements of my programme* on the Reports page (docs D38, D54).

One list chooses a programme (none by default). The choice fills in the
settings of the report that stand below it, and an expandable section says
what the programme's guide asks for: what was filled in, what every report
has already, what to check, and where it is written. Beside a rule stand the
researcher's own numbers, where the program knows them. Nothing here judges a
thesis or blocks an export (``requirement_profiles``).

The list also has the researcher's own profiles (``workspace_requirements_page``).
Choosing one of them opens it, with what it would change; only there it is
applied. What the section says of an applied one comes from the copy in the
project, so it stays true when the profile changes later.
"""

from __future__ import annotations

import flet as ft

import requirement_apply as ra
import requirement_profiles as rp
from requirement_rules import CONFIRMED, Profile, RequirementError
import research_handbook as rh
from report_layout import ReportLayout
import workspace_components as wc
import workspace_handbook
import workspace_tokens as tk

ARTICLE = "university-requirements"
SECTION = "reports-requirements"
OWN = "own:"                    # before the id of an own profile in the list


class Requirements:
    """The choice and its section, a part of the Reports page (``page``)."""

    def __init__(self, page):
        self.page, self.app, self.opened = page, page.app, page.opened

    @property
    def programme(self) -> rp.Programme | None:
        chosen = self.app.session.report.programme
        return rp.find(chosen[0]) if chosen else None

    @property
    def own(self) -> Profile | None:
        """The own profile the report follows, as it was applied."""
        session = self.app.session
        if session.report.profile is None or not session.profile_copy:
            return None
        try:
            return Profile.from_dict(session.profile_copy)
        except RequirementError:
            return None

    def layout(self):
        """The guide's layout for the report's pages, or None."""
        if self.app.session.report.profile is not None:
            kept = self.app.session.profile_copy.get("layout")
            return ReportLayout.from_dict(kept) if kept else None
        programme = self.programme
        return programme.settings()["layout"] if programme else None

    def layout_name(self) -> str:
        """"guide" while the report has the guide's pages, else the name of
        its own layout."""
        mine = self.app.session.report.layout
        return "guide" if mine == self.layout() else mine.name

    def choose(self, programme_id: str) -> None:
        """Take the guide's values into the report's settings. Without a
        programme they stay as they are: each has its own list. An own profile
        is opened, with what it would change: it is applied there."""
        if programme_id.startswith(OWN):
            self.app.pages["requirements"].open_profile(programme_id.removeprefix(OWN), "report")
            return
        programme = rp.find(programme_id)
        self.app.session.profile_copy = {}
        if programme is None:
            self.app.session.update_report(programme=None, profile=None)
        else:
            self.page.leave_own_layout()
            self.app.session.update_report(profile=None, **programme.settings())
            self.opened.add(SECTION)
        self.app.render()

    def open_documents(self, e=None) -> None:
        self.app.navigate("requirements")

    # ------------------------------------------------------------- the page
    def build(self, entries, report_language: str) -> ft.Control:
        """One control, whatever is chosen: the preview further down keeps its
        place in the page and with it its life between renders (Issue #80)."""
        return ft.Column(self._controls(entries, report_language), spacing=tk.SPACE_4,
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def _controls(self, entries, report_language: str) -> list[ft.Control]:
        app, ui, programme = self.app, self.app.ui, self.programme
        applied = app.session.report.profile
        own = {key: name for key, name in app.pages["requirements"].store.names()}
        if applied is not None:
            own.setdefault(applied.id, applied.name)
        controls: list[ft.Control] = [ft.Row([
            wc.dropdown(ui, ui.t("reports.programme"),
                        [("", ui.t("reports.programme.none")),
                         *((p.id, p.name(ui.language)) for p in rp.offered()),
                         *((OWN + key, ui.t("req.own_profile", name=name)) for key, name in own.items())],
                        OWN + applied.id if applied else programme.id if programme else "",
                        on_select=lambda e: self.choose(e.control.value or ""), width=500,
                        data="reports-programme"),
            wc.button(ui, ui.t("req.from_documents"), self.open_documents, icon=ft.Icons.RULE,
                      data="reports-own-requirements"),
            wc.button(ui, ui.t("handbook.link", title=rh.article_title(ARTICLE, ui.language)),
                      lambda e: app.pages["handbook"].consult(ARTICLE), kind="quiet",
                      icon=workspace_handbook.ICON, data="reports-layout-requirements"),
        ], wrap=True, spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)]
        if applied is not None:
            return [*controls, *self._own_profile(applied, entries, report_language)]
        if programme is None:
            return [*controls, wc.caption(ui, ui.t("reports.programme.none_hint"),
                                          data="reports-programme-hint")]
        controls.append(wc.caption(ui, ui.t("reports.programme.hint", date=programme.read_on),
                                   data="reports-programme-hint"))
        earlier = app.session.report.programme[1]
        if programme.old():
            controls.append(wc.notice(ui, ui.t("reports.programme.old"), "warning",
                                      data="reports-programme-old"))
        elif earlier and earlier != programme.read_on:
            controls.append(wc.notice(ui, ui.t("reports.programme.newer", date=programme.read_on,
                                               old=earlier), data="reports-programme-newer"))
        controls.append(self._asks(programme, entries, report_language))
        return controls

    # --------------------------------------------------------- an own profile
    def _own_profile(self, applied, entries, language: str) -> list[ft.Control]:
        app, ui = self.app, self.app.ui
        controls: list[ft.Control] = [
            wc.caption(ui, ui.t("req.own_hint", name=applied.name, version=applied.version,
                                date=applied.applied_at[:10]), data="reports-programme-hint")]
        here = applied.id in dict(app.pages["requirements"].store.names())
        if not here:
            controls.append(wc.caption(ui, ui.t("req.own_absent"), data="reports-own-absent"))
        if (profile := self.own) is not None:
            controls.append(self._own_asks(profile, entries, language, here))
        return controls

    def _own_asks(self, profile: Profile, entries, language: str, here: bool) -> ft.Control:
        """As the section of a built-in programme: what was filled in and
        whether it still is, what to check, what every report has, what the
        program cannot do; every line with its document and page."""
        from workspace_requirement_report import own_numbers, rule_line, sorted_out
        import requirement_words as words

        app, ui, t = self.app, self.app.ui, self.app.t
        report, usable = app.session.report, ra.usable(profile)
        kinds = sorted_out(usable, report, language)
        page = app.pages["requirements"]
        sets = [(rule, ra.follows(rule, report, language)) for rule, _ in kinds[ra.SETTING]]
        checks = [(rule, own_numbers(app, rule, usable, entries)) for rule, _ in kinds[ra.CHECK]]
        looks = sum(not follows for _, follows in sets) + sum(any(look for _, look in says) for _, says in checks)

        def line(rule, says=(), **more):
            return rule_line(app, rule, page.title_of(profile.source(rule.source)), says, **more)

        def build() -> list[ft.Control]:
            rows: list[ft.Control] = []
            for title, lines in (
                    ("reports.req.sets", [line(rule, () if follows else [(t("reports.req.differs"), True)],
                                               icon=ft.Icons.CHECK, colour=ui.p.success) for rule, follows in sets]),
                    ("reports.req.check", [line(rule, says) for rule, says in checks]),
                    ("reports.req.always", [line(rule) for rule, _ in kinds[ra.ALWAYS]]),
                    ("req.support.unsupported", [line(rule, why=words.why(found, rule, report, language, t, ui.language))
                                                 for rule, found in kinds[ra.UNSUPPORTED]])):
                if lines:
                    rows += [self._title(title), *lines]
            rows.append(ft.Row([
                wc.button(ui, t("req.own_edit"), lambda e: page.open_profile(profile.id, "report"),
                          icon=ft.Icons.RULE, data="reports-own-open") if here else
                wc.button(ui, t("req.own_restore"), lambda e: self._restore(profile), icon=ft.Icons.RESTORE,
                          data="reports-own-restore")], wrap=True))
            return [ft.Container(ft.Column(rows, spacing=tk.SPACE_3, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                                 padding=ft.Padding.only(left=tk.SPACE_4, right=tk.SPACE_4, bottom=tk.SPACE_4))]

        return wc.expansion(
            ui, wc.heading(ui, t("req.own_asks"), tk.TYPE_TITLE_S), key=SECTION, opened=self.opened, build=build,
            on_open=app.render, data=SECTION, subtitle=wc.caption(
                ui, t("reports.req.look", count=looks) if looks else t("reports.req.fine"), data="reports-req-look"))

    def _restore(self, profile: Profile) -> None:
        """The project's copy as a profile again, under its own id: the report
        that follows it finds it."""
        page = self.app.pages["requirements"]
        for rule in profile.rules:
            rule.state = CONFIRMED
        page.profile = profile
        page.commit()
        page.open_profile(profile.id, "report")

    def _asks(self, programme: rp.Programme, entries, language: str) -> ft.Control:
        ui, report = self.app.ui, self.app.session.report
        sets = [(rule, programme.follows(rule.own, report, language))
                for rule in programme.rules(rp.SETS)]
        checks, always = ([(rule, self._own(rule, programme, entries))
                           for rule in programme.rules(program)]
                          for program in (rp.CHECK, rp.ALWAYS))
        looks = sum(not follows for _, follows in sets) + \
            sum(any(own.look for own in owns) for _, owns in (*checks, *always))

        def build() -> list[ft.Control]:
            return [ft.Container(ft.Column([
                *self._filled_in(programme, sets, language),
                self._title("reports.req.check"),
                *[self._rule(rule, [(self._text(own), own.look) for own in owns])
                  for rule, owns in checks],
                self._title("reports.req.always"),
                *[self._rule(rule, [(self._text(own), own.look) for own in owns])
                  for rule, owns in always],
                self._title("reports.req.sources"),
                *[self._source(document) for document in reversed(programme.documents)
                  if any(rule.get("program") for rule in document["rules"])],
            ], spacing=tk.SPACE_3, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                padding=ft.Padding.only(left=tk.SPACE_4, right=tk.SPACE_4, bottom=tk.SPACE_4))]

        return wc.expansion(
            ui, wc.heading(ui, ui.t("reports.req.title"), tk.TYPE_TITLE_S),
            key=SECTION, opened=self.opened, build=build, on_open=self.app.render, data=SECTION,
            subtitle=wc.caption(ui, ui.t("reports.req.look", count=looks) if looks else
                                ui.t("reports.req.fine"), data="reports-req-look"))

    def _filled_in(self, programme, sets, language: str) -> list[ft.Control]:
        ui = self.app.ui
        rows = [self._title("reports.req.sets")]
        for rule, follows in sets:
            says = [(ui.t("reports.req.differs"), True)] if not follows else \
                [(ui.t("reports.req.english"), False)] \
                if rule.own == "numbers" and language == "en" else []
            rows.append(self._rule(rule, says, done=follows))
        if not all(follows for _, follows in sets):
            rows.append(ft.Row([wc.button(ui, ui.t("reports.req.again"),
                                          lambda e: self.choose(programme.id),
                                          icon=ft.Icons.RESTORE, data="reports-req-again")]))
        return rows

    # ------------------------------------------------------------- one line
    def _title(self, key: str) -> ft.Control:
        ui = self.app.ui
        return wc.text(ui, ui.t(key), tk.TYPE_LABEL, weight=ft.FontWeight.W_600)

    def _rule(self, rule: rp.Rule, says=(), *, done: bool | None = None) -> ft.Control:
        """The rule and its page; under it, what the report has. The icon only
        repeats what is said in words."""
        ui = self.app.ui
        look = any(flag for _, flag in says)
        icon, colour = ((ft.Icons.VISIBILITY_OUTLINED, ui.p.warning) if look else
                        (ft.Icons.CHECK, ui.p.success) if done else
                        (ft.Icons.CIRCLE, ui.p.text_muted))
        return ft.Row([
            ft.Container(ft.Icon(icon, size=16 if look or done else 6, color=colour), width=20,
                         padding=ft.Padding.only(top=2 if look or done else 7),
                         alignment=ft.Alignment.TOP_CENTER),
            ft.Column([
                wc.text(ui, f"{rule.text[ui.language]} ({self._where(rule)})", selectable=True),
                *[wc.text(ui, text, color=ui.p.text if flag else ui.p.text_secondary,
                          weight=ft.FontWeight.W_600 if flag else None, selectable=True,
                          data="reports-req-own") for text, flag in says],
            ], spacing=2, expand=True),
        ], spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.START)

    def _where(self, rule: rp.Rule) -> str:
        """The page; a rule of the whole university says whose it is."""
        where = rule.where[self.app.ui.language]
        document = rule.document
        return where if document["scope"] == "programme" else \
            f"{document['title'][self.app.ui.language]}, {where}"

    def _source(self, document: dict) -> ft.Control:
        ui = self.app.ui
        about = document["document"]
        return ft.Column([
            wc.text(ui, f"{about['title']} ({about['approved'][ui.language]})", selectable=True),
            wc.button(ui, ui.t("reports.req.open", site=about["url"].split("/")[2]),
                      action=ft.OpenUrl(about["url"]), kind="quiet", icon=ft.Icons.OPEN_IN_NEW,
                      tooltip=about["url"], data=f"reports-req-source-{document['id']}"),
        ], spacing=0, tight=True)

    # ------------------------------------------------------ own numbers
    def _own(self, rule, programme, entries) -> tuple[rp.Own, ...]:
        projects = self.app.projects
        ai = projects.project.ai_requests() if rule.own == "ai" and projects.active else None
        return rp.own_numbers(rule, programme, entries, title=self.app.session.result_title,
                              ai=ai, width=self.app.session.report.layout.text_width)

    def _text(self, own: rp.Own) -> str:
        from workspace_text import label

        ui = self.app.ui
        values = dict(own.values)
        if "method" in values:
            values["method"] = label(ui.language, values["method"])
        return ui.t(f"reports.own.{own.key}", **values)
