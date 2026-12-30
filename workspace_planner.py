"""*Plan the sample*: how many people a study needs, before there are data
(docs D55B). A page of the project, which also works without a project.

On the left the researcher says what is asked, for which design and under
which assumptions; no effect is proposed. On the right stands the answer of
``sample_planning`` with its limits, how it changes when the effect is smaller,
and a minimum that confirmed requirements ask for, beside it and never in its
place. A plan is kept only with the source of the assumption and the reason
for the number: ``planning_record``.

Typed text is kept with every key and calculated when *Calculate* is pressed;
the page is not built again while somebody types.
"""

from __future__ import annotations

import asyncio

import flet as ft

import planning_record as pr
import planning_text as pt
from proportions import LEVEL
import sample_planning as sp
from scale_register import parse_number
import workspace_components as wc
import workspace_handbook
import workspace_tokens as tk

ARTICLE = "sample-size"
FIELD = 330                     # the width of a field in its column
SETTINGS = {"alpha": "0.05", "power": "80", "ratio": "1", "groups": "3", "dropout": ""}
PAIRED = ("one_mean", "paired_means", "correlation", "one_proportion", "paired_proportions")


def minimums(app, design: str) -> list[dict]:
    """What the confirmed requirements of the report ask of the number of
    people, as far as it concerns this design: [{"per", "n", "name"}]."""
    import requirement_apply as ra
    import requirement_profiles as rp
    from requirement_rules import AT_LEAST, IS, Profile, RequirementError

    report, found = app.session.report, []
    if report.profile is not None and app.session.profile_copy:
        try:
            profile = Profile.from_dict(app.session.profile_copy)
        except RequirementError:
            return []
        places = {"group": "group", "correlation": "pairs", "whole": "whole"}
        found = [{"per": places[rule.place], "n": int(rule.value), "name": profile.name}
                 for rule in ra.usable(profile) if rule.kind == "minimum_sample" and
                 rule.relation in (AT_LEAST, IS) and rule.place in places and
                 isinstance(rule.value, (int, float))]
    elif report.programme and (programme := rp.find(report.programme[0])) is not None:
        least = programme.value("minimum_sample") or {}
        found = [{"per": per, "n": int(least[key]), "name": programme.name(app.ui.language)}
                 for key, per in (("per_group", "group"), ("correlation", "pairs"),
                                  ("per_sample", "whole")) if key in least]
    concerns = {"whole"} | ({"group"} if design in ("two_means", "anova", "two_proportions") else
                            {"pairs"} if design == "correlation" else set())
    return [rule for rule in found if rule["per"] in concerns]


class PlannerPage:
    def __init__(self, app):
        self.app = app
        # The line "you changed something": one control, kept between renders and
        # shown while somebody types ("hosted", see the shell).
        self.hosted_now: list[ft.Control] = []
        self._stale: ft.Container | None = None
        self._stale_look = None
        self.reset()

    def reset(self) -> None:
        self.question, self.design = "size", None
        self.ways: dict[str, str] = {}          # design -> how its effect is stated
        self.typed: dict[str, str] = dict(SETTINGS)
        self.side, self.test, self.level = "two-sided", "fisher", LEVEL
        self.problem: sp.Problem | None = None
        self.answer: sp.Planning | None = None
        self.picture: bytes | None = None
        self.busy = self.outdated = False
        self.source, self.hypothesis = None, ""
        self.message: tuple[str, str] | None = None
        self.owner: str | None = None           # the project these values were typed for
        self._drawn_in: str | None = None       # the language of the picture

    def project_changed(self) -> None:
        """Another project is open. What was typed for one project does not
        belong to the next; what was typed without a project can be saved in
        the one that was opened for it."""
        if self.owner is not None:
            self.reset()
        self.hypothesis = ""

    # ------------------------------------------------------------- the page
    def build(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        header = wc.page_header(
            ui, ui.t("planner.title"), ui.t("planner.subtitle"), badge=workspace_handbook.link(app),
            stacked=app.compact, actions=[wc.button(
                ui, ui.t("nav.project"),
                lambda e: app.navigate("project"), kind="quiet", icon=ft.Icons.ARROW_BACK,
                data="planner-project")] if app.projects.active else [])
        form = ft.Column([self._question(), *self._inputs()], spacing=tk.SPACE_4,
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                         col={"xs": 12, "lg": 5})
        answer = ft.Container(
            ft.Column(self._answer(), spacing=tk.SPACE_4,
                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            key=ft.ScrollKey("planner-answer"), col={"xs": 12, "lg": 7})
        body = [header, ft.ResponsiveRow([form, answer], spacing=tk.SPACE_4,
                                         run_spacing=tk.SPACE_4)]
        if app.projects.active and app.projects.project.sample_plans():
            body.append(records_card(app, open_button=False))
        return app.constrained(ft.Column(body, spacing=tk.SPACE_4, data="planner",
                                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH), wide=True)

    # ------------------------------------------------------- what is asked
    def _question(self) -> ft.Control:
        ui = self.app.ui
        rows: list[ft.Control] = [ft.Container(
            ft.Row([ft.Icon(ft.Icons.RADIO_BUTTON_CHECKED if key == self.question
                            else ft.Icons.RADIO_BUTTON_UNCHECKED, size=20, color=ui.p.accent),
                    ft.Column([wc.text(ui, ui.t(f"planner.question.{key}"), tk.TYPE_LABEL,
                                       weight=ft.FontWeight.W_600),
                               wc.caption(ui, ui.t(f"planner.question.{key}.body"))],
                              spacing=2, expand=True)],
                   spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.START),
            bgcolor=ui.p.accent_subtle if key == self.question else ui.p.surface,
            border=ft.Border.all(1.5 if key == self.question else 1,
                                 ui.p.accent if key == self.question else ui.p.border),
            border_radius=ui.radius("card"), padding=tk.SPACE_3, ink=True,
            on_click=lambda e, k=key: self._ask(k), data=f"planner-question-{key}")
            for key in sp.QUESTIONS]
        offered = [(d, ui.t(f"planner.design.{d}")) for d in sp.DESIGNS
                   if self.question != "width" or d not in sp.NO_WIDTH]
        rows.append(wc.dropdown(ui, ui.t("planner.design"), offered, self.design,
                                on_select=lambda e: self._choose_design(e.control.value), width=None,
                                data="planner-design"))
        rows.append(wc.caption(ui, ui.t("planner.not_offered"), data="planner-not-offered"))
        return wc.card(ui, rows, title=ui.t("planner.question"), data="planner-question")

    def _ask(self, question: str) -> None:
        self.question = question
        if question == "width" and self.design in sp.NO_WIDTH:
            self.design = None
        self._changed(draw=True)

    def _choose_design(self, design: str) -> None:
        self.design = design
        self._changed(draw=True)

    @property
    def way(self) -> str:
        return self.ways.get(self.design) or sp.WAYS[self.design][0]

    # ------------------------------------------------------- the assumptions
    def _inputs(self) -> list[ft.Control]:
        if self.design is None:
            return []
        ui, width = self.app.ui, self.question == "width"
        effect: list[ft.Control] = []
        if not width:
            shares = self.design in ("one_proportion", "two_proportions")
            effect.append(wc.caption(ui, ui.t(
                "planner.effect.body" if self.question == "size" or self.design == "paired_proportions"
                else "planner.effect.detect.shares" if shares else "planner.effect.detect"),
                data="planner-effect-body"))
        ways = sp.WAYS[self.design]
        if len(ways) > 1:
            effect.append(wc.dropdown(ui, ui.t("planner.way"),
                                      [(w, ui.t(f"planner.way.{w}")) for w in ways], self.way,
                                      on_select=lambda e: self._choose_way(e.control.value), width=None,
                                      data="planner-way"))
        if self.design == "anova":
            effect.append(self._field("groups"))
        effect += [self._field(name) for name in self._effect_fields()]
        study: list[ft.Control] = []
        if self.question == "detect":
            study.append(self._field("n"))
        if width:
            study += [self._field("width"), wc.choice_chips(
                ui, ui.t("planner.field.level"), [(str(v), f"{100 * v:.0f}%") for v in sp.LEVELS],
                str(self.level), lambda v: self._set("level", float(v)), data="planner-level")]
        else:
            study += [self._field("alpha"), self._field("power")]
            if self.design != "anova":
                study.append(wc.choice_chips(
                    ui, ui.t("planner.field.side"), [(s, ui.t(f"planner.side.{s}")) for s in sp.SIDES],
                    self.side, lambda v: self._set("side", v), data="planner-side"))
            if self.design == "two_proportions":
                study.append(wc.choice_chips(
                    ui, ui.t("planner.field.test"), [(k, ui.t(f"planner.test.{k}")) for k in
                                                     ("fisher", "z")],
                    self.test, lambda v: self._set("test", v), data="planner-test"))
        if self.design in ("two_means", "two_proportions"):
            study.append(self._field("ratio"))
        study.append(self._field("dropout"))
        study.append(wc.button(ui, ui.t("planner.calculating" if self.busy else "planner.calculate"),
                               self.calculate, kind="primary", icon=ft.Icons.CALCULATE_OUTLINED,
                               disabled=self.busy, data="planner-calculate"))
        cards = [wc.card(ui, study, title=ui.t("planner.settings.width" if width else
                                               "planner.settings"), data="planner-settings")]
        if effect:
            cards.insert(0, wc.card(ui, effect, title=ui.t("planner.effect.width" if width else
                                                           "planner.effect"), data="planner-effect"))
        return cards

    def _effect_fields(self) -> tuple[str, ...]:
        """The fields that this question needs: for a width no difference."""
        fields = sp.FIELDS[self.design, self.way]
        if self.question == "width":
            return tuple(f for f in fields if f not in ("difference", "d", "reference"))
        return fields

    def _label(self, name: str) -> str:
        ui = self.app.ui
        if name == "n":
            key = "n" if self.design in PAIRED else "n.groups" if self.design == "anova" or \
                parse_number(self.typed.get("ratio") or "1") == 1 else "n.group"
            return ui.t(f"planner.field.{key}")
        if name in ("alpha", "power", "ratio", "groups", "dropout", "width"):
            return ui.t(f"planner.field.{name}")
        return ui.t(pt.field_key(sp.Assumptions(self.design, way=self.way), name))

    def _hint(self, name: str) -> str:
        """The key of the line under a field, or nothing."""
        paired = self.design == "paired_means"
        if name in ("alpha", "power", "ratio", "dropout", "difference", "f", "gained"):
            return name
        if name == "width":
            return "width.percent" if self.design in ("one_proportion", "two_proportions") else \
                "width.d" if self.way == "d" else "" if self.design == "correlation" else "width"
        if name == "sd":
            return "sd.paired" if paired and self.way == "raw" else "sd"
        if name == "d":
            return "dz" if paired else "d"
        if name == "r":
            return "r.paired" if paired else "r"
        return "percent" if name in ("reference", "share", "lost") else ""

    def _field(self, name: str) -> ft.Control:
        ui = self.app.ui
        field = wc.text_field(ui, self._label(name), self.app.session.number(self.typed.get(name) or "")
                              if name in SETTINGS else self.typed.get(name) or "",
                              data=f"planner-{name}",
                              on_change=lambda e, n=name: self._type(n, e.control.value))
        field.on_submit = self.calculate
        if self.problem is not None and self.problem.field == name:
            field.error = pt.problem_text(ui.language, self.problem)
        hint = self._hint(name)
        lines = [wc.wide(field)] + ([wc.caption(ui, ui.t(f"planner.hint.{hint}"),
                                                data=f"planner-{name}-hint")] if hint else [])
        # The label stands on the edge of the field: room for it above.
        return ft.Container(ft.Column(lines, spacing=tk.SPACE_1, tight=True,
                                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                            padding=ft.Padding.only(top=tk.SPACE_1))

    # ---------------------------------------------------------- what changes
    def _type(self, name: str, value: str) -> None:
        self.typed[name] = value or ""
        if name not in ("people", "reason", "source"):
            self._changed()

    def _set(self, name: str, value) -> None:
        setattr(self, name, value)
        self._changed(draw=True)

    def _choose_way(self, way: str) -> None:
        self.ways[self.design] = way
        self._changed(draw=True)

    def _changed(self, draw: bool = False) -> None:
        """The answer on screen belongs to the earlier values: it says so, and
        while somebody types only that line of the page is touched."""
        had = self.outdated
        self.outdated = self.answer is not None
        self.owner = self.app.projects.info().id if self.app.projects.active else None
        self.message = None
        if draw:
            self.problem = None
            self.app.render()
        elif self.outdated and not had and self._stale is not None:
            self._stale.visible = True
            self.app.update_hosted(self._stale)

    def _stale_line(self) -> ft.Container:
        ui = self.app.ui
        look = (ui.language, ui.p, ui.size(13))
        if self._stale is None or self._stale_look != look:
            self._stale = ft.Container(wc.notice(ui, ui.t("planner.outdated"), "warning"),
                                       data="planner-outdated")
            self._stale_look = look
        self._stale.visible = self.outdated
        self.hosted_now = [self._stale]
        return self._stale

    # ------------------------------------------------------- the calculation
    def _number(self, name: str) -> float | None:
        """The typed number; None for an empty field."""
        text = (self.typed.get(name) or "").strip().removesuffix("%").strip()
        if not text:
            return None
        value = parse_number(text.replace("−", "-").replace(" ", "").replace("\u00a0", ""))
        if value is None:
            raise sp.Problem("number", name)
        return value

    def assumptions(self) -> sp.Assumptions:
        """What stands in the form; raises ``sample_planning.Problem``."""
        need = lambda name: self._need(name)  # noqa: E731
        values: dict = {}
        for name in self._effect_fields():
            if name == "means":
                parts = [p for p in (self.typed.get("means") or "").replace("\n", ";").split(";")
                         if p.strip()]
                means = [parse_number(p) for p in parts]
                if any(m is None for m in means):
                    raise sp.Problem("number", "means")
                values["means"] = means
            elif (number := self._number(name)) is not None:
                values[name] = number
        given: dict = {"way": self.way, "values": values, "dropout": self._number("dropout") or 0.0}
        if self.design in ("two_means", "two_proportions"):
            given["ratio"] = need("ratio")
        if self.design == "anova":
            given["groups"] = self._whole("groups")
        if self.question == "width":
            given |= {"level": self.level, "width": need("width")}
        else:
            alpha = need("alpha")
            if (self.typed.get("alpha") or "").strip().endswith("%"):
                alpha /= 100
            given |= {"alpha": alpha, "power": need("power") / 100, "side": self.side,
                      "test": self.test}
            if self.design == "anova":
                given["side"] = "two-sided"
            if self.question == "detect":
                given["n"] = self._whole("n")
        return sp.Assumptions(self.design, self.question, **given)

    def _need(self, name: str) -> float:
        value = self._number(name)
        if value is None:
            raise sp.Problem("missing", name)
        return value

    def _whole(self, name: str) -> int:
        value = self._need(name)
        if value != int(value):
            raise sp.Problem("number", name)
        return int(value)

    async def calculate(self, e=None) -> None:
        if self.busy or self.design is None:
            return
        app = self.app
        self.problem, self.message = None, None
        try:
            asked = self.assumptions()
        except sp.Problem as problem:
            self._refused(problem)
            return
        self.busy = True
        app.render()
        try:
            answer = await asyncio.to_thread(sp.plan, asked)
            picture = await asyncio.to_thread(self._draw, answer)
        except sp.Problem as problem:
            self.busy = False
            self._refused(problem, asked)
            return
        self.busy = self.outdated = False
        self.answer, self.picture = answer, picture
        self.typed["people"] = str(answer.recruit_total)
        app.status(app.t("planner.answer") + ": " + self._said(pt.headline(app.ui.language, answer)[0][1]))
        app.render()
        app.scroll_to_key("planner-answer")     # the button is at the end of the form

    def _draw(self, answer: sp.Planning) -> bytes | None:
        from planning_chart import power_chart

        self._drawn_in = self.app.ui.language
        return power_chart(answer, self.app.ui.language, self._numbers())

    def _refused(self, problem: sp.Problem, asked: sp.Assumptions | None = None) -> None:
        app = self.app
        # What the engine calls by its own bounds is said in per cent, as it is typed.
        if problem.field == "power" and "low" in problem.values:
            problem.values.update(low=100 * problem.values["low"], high=100 * problem.values["high"])
        self.problem = problem
        text = self._said(pt.problem_text(app.ui.language, problem, asked))
        if not problem.field or problem.field in ("design", "question", "way", "side", "test", "level"):
            self.message = (text, "warning")
        app.status(text, "warning")
        app.render()

    def _numbers(self):
        from number_style import NumberStyle, usual

        return NumberStyle(usual(self.app.ui.language))

    def _said(self, text: str) -> str:
        return self._numbers()(text)

    # ------------------------------------------------------------ the answer
    def _answer(self) -> list[ft.Control]:
        ui = self.app.ui
        controls: list[ft.Control] = [self._stale_line()]
        if self.message:
            controls.append(wc.notice(ui, self.message[0], self.message[1], data="planner-message"))
        if self.answer is None:
            controls.append(wc.card(ui, [
                wc.text(ui, ui.t("planner.waiting"), color=ui.p.text_secondary, data="planner-waiting"),
                wc.caption(ui, ui.t("planner.after"))], title=ui.t("planner.answer")))
            return controls
        answer, language = self.answer, ui.language
        tiles = ft.ResponsiveRow([
            wc.stat(ui, label, self._said(value), col={"xs": 12, "md": 6}, data=f"planner-answer-{n}")
            for n, (label, value) in enumerate(pt.headline(language, answer))],
            spacing=tk.SPACE_3, run_spacing=tk.SPACE_3)
        body: list[ft.Control] = [tiles]
        body += [wc.text(ui, self._said(text), selectable=True, data="planner-explanation")
                 for text in pt.explanation(language, answer)]
        rules = minimums(self.app, answer.assumptions.design)
        if rules:
            body.append(wc.notice(
                ui, " ".join([*(pr.minimum_text(language, rule) for rule in rules),
                              ui.t("planner.minimum.body")]), "neutral",
                title=ui.t("planner.minimum"), data="planner-minimum"))
        heads, rows = pt.table(language, answer)
        if rows:
            body.append(wc.apa_table(ui, heads, tuple(tuple(map(self._said, row)) for row in rows),
                                     title=ui.t("planner.whatif")))
        if self.picture and self._drawn_in != language:
            self.picture = self._draw(answer)
        if self.picture:
            from planning_chart import described

            body.append(wc.figure(ui, self.picture, caption_text=ui.t("planner.chart.note"),
                                  max_height=340,
                                  semantics=described(answer, language, self._numbers())))
        body.append(ft.Column([wc.caption(ui, self._said(text), selectable=True)
                               for text in pt.remarks(language, answer)] +
                              [wc.caption(ui, ui.t("planner.after"))],
                              spacing=tk.SPACE_1, data="planner-remarks"))
        return [*controls, wc.card(ui, body, title=ui.t("planner.answer"), data="planner-answer"),
                self._decision()]

    # ---------------------------------------------------------- the decision
    def _decision(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        rows: list[ft.Control] = [
            wc.caption(ui, ui.t("planner.record.body")),
            wc.dropdown(ui, ui.t("planner.source"),
                        [(k, ui.t(f"planner.source.{k}")) for k in sp.SOURCES], self.source,
                        on_select=lambda e: self._set_quiet("source", e.control.value), width=None,
                        data="planner-source")]
        if f"planner.source.note.{self.source}" in pt.TEXTS:
            rows.append(wc.notice(ui, ui.t(f"planner.source.note.{self.source}"), "info",
                                  data="planner-source-note"))
        rows += [wc.wide(wc.text_field(ui, ui.t("planner.source.text"), self.typed.get("source") or "",
                                       multiline=True, data="planner-source-text",
                                       on_change=lambda e: self._type("source", e.control.value))),
                 wc.wide(wc.text_field(ui, ui.t("planner.decided"), self.typed.get("people") or "",
                                       data="planner-people",
                                       on_change=lambda e: self._type("people", e.control.value))),
                 wc.wide(wc.text_field(ui, ui.t("planner.reason"), self.typed.get("reason") or "",
                                       multiline=True, hint=ui.t("planner.reason.hint"),
                                       data="planner-reason",
                                       on_change=lambda e: self._type("reason", e.control.value)))]
        hypotheses = self._hypotheses()
        if hypotheses:
            rows.append(wc.dropdown(ui, ui.t("planner.hypothesis"),
                                    [("", ui.t("planner.hypothesis.none")), *hypotheses],
                                    self.hypothesis if self.hypothesis in dict(hypotheses) else "",
                                    on_select=lambda e: self._set_quiet("hypothesis",
                                                                        e.control.value or ""),
                                    width=None, data="planner-hypothesis"))
        if not app.projects.active:
            rows.append(wc.caption(ui, ui.t("planner.no_project"), data="planner-no-project"))
        rows.append(ft.Row([
            *([wc.button(ui, ui.t("planner.save"), self.save, kind="primary",
                         icon=ft.Icons.SAVE_OUTLINED, data="planner-save")] if app.projects.active else []),
            wc.button(ui, ui.t("planner.word"), self.save_document, icon=ft.Icons.DESCRIPTION_OUTLINED,
                      kind="secondary" if app.projects.active else "primary", data="planner-word")],
            wrap=True, spacing=tk.SPACE_2))
        return wc.card(ui, rows, title=ui.t("planner.record"), data="planner-decision")

    def _set_quiet(self, name: str, value) -> None:
        """A choice that belongs to the decision and leaves the answer valid."""
        setattr(self, name, value)
        self.message = None
        self.app.render()

    def _hypotheses(self) -> list[tuple[str, str]]:
        if not self.app.projects.active:
            return []
        plan = self.app.projects.project.plan()
        return [(h["id"], f"H{n}: {h['text']}"[:120]) for n, h in enumerate(
            (plan or {}).get("plan", {}).get("hypotheses", []), start=1)]

    def record(self) -> dict | None:
        """The decision as it will be kept, or None with a message."""
        app = self.app
        if self.outdated:
            self.message = (app.t("planner.outdated"), "warning")
            return None
        try:
            people = parse_number(self.typed.get("people") or "")
            return pr.make(
                self.answer, source=self.source or "", source_text=self.typed.get("source") or "",
                people=int(people) if people is not None and people == int(people) else 0,
                reason=self.typed.get("reason") or "",
                minimum=minimums(app, self.answer.assumptions.design), hypothesis=self.hypothesis,
                tests_before=app.projects.project.tests_so_far() if app.projects.active else None)
        except pr.RecordError:
            self.message = (app.t("planner.need_reason"), "warning")
            return None

    def save(self, e=None) -> None:
        from project_store import ProjectError

        app, record = self.app, self.record()
        if record is not None:
            try:
                app.projects.project.save_sample_plan(record)
                self.owner = app.projects.info().id
                self.message = (app.t("planner.saved"), "success")
            except (ProjectError, OSError) as error:
                self.message = (str(error), "danger")
        app.status(*self.message)
        app.render()

    async def save_document(self, e=None) -> None:
        import report_docx

        app, record = self.app, self.record()
        if record is None:
            app.status(*self.message)
            app.render()
            return
        document = await asyncio.to_thread(
            lambda: report_docx.build_research_docx(pr.document(record, app.ui.language,
                                                                self._numbers())))
        outcome = await app.save_file(
            app.t("planner.word.title"), report_docx.default_file_name(app.t("planner.title")), "docx",
            lambda path: report_docx.save_report_docx(path, document),
            announce=lambda path: app.t("planner.word.saved", path=path))
        self.message = (outcome.message, outcome.tone)
        app.render()

    # ------------------------------------------------------------ a saved plan
    def open_record(self, record: dict) -> None:
        """Show a saved plan with everything that was stated and decided."""
        app = self.app
        try:
            answer = pr.read(record)
        except pr.RecordError:
            app.status(app.t("planner.problem.calculation"), "warning")
            return
        self.reset()
        a, write = answer.assumptions, lambda v: app.session.number(pt.plain(v, 10))  # noqa: E731
        self.question, self.design, self.ways = a.question, a.design, {a.design: a.way}
        self.side, self.test, self.level = a.side, a.test, a.level
        self.typed |= {k: "; ".join(map(write, v)) if k == "means" else write(v)
                       for k, v in a.values.items() if v not in (None, "")}
        self.typed |= {"alpha": write(a.alpha), "power": write(100 * a.power), "ratio": write(a.ratio),
                       "groups": str(a.groups), "dropout": write(a.dropout) if a.dropout else ""}
        if a.width is not None:
            self.typed["width"] = write(a.width)
        if a.n is not None:
            self.typed["n"] = str(a.n)
        self.answer, self.picture = answer, self._draw(answer)
        self.owner = app.projects.info().id if app.projects.active else None
        self.source, self.hypothesis = record["source"]["kind"], record.get("hypothesis") or ""
        self.typed |= {"source": record["source"]["text"], "reason": record["decision"]["reason"],
                       "people": str(record["decision"]["people"])}
        app.navigate("planner")


# ================================================================ the project's card
def records_card(app, *, open_button: bool = True) -> ft.Control:
    """The plans of the open project: on its page and under the planner."""
    ui, project = app.ui, app.projects.project
    rows: list[ft.Control] = []
    for number, record in enumerate(project.sample_plans()):
        late = record.get("tests_before")
        lines: list[ft.Control] = [
            wc.text(ui, pr.line(ui.language, record), weight=ft.FontWeight.W_600),
            wc.caption(ui, f"{pr.day(record)}. {record['decision']['reason']}", max_lines=2)]
        if late:
            lines.append(wc.caption(ui, ui.t("planner.record.late", count=late), color=ui.p.warning))
        rows.append(ft.Row([
            ft.Column(lines, spacing=2, expand=True),
            wc.button(ui, ui.t("planner.records.open"),
                      lambda e, r=record: app.pages["planner"].open_record(r), kind="quiet",
                      data=f"planner-record-{number}-open"),
            wc.button(ui, ui.t("planner.records.withdraw"),
                      lambda e, r=record: _withdraw(app, r["id"]), kind="quiet",
                      tooltip=ui.t("planner.records.withdraw.hint"),
                      data=f"planner-record-{number}-withdraw")],
            vertical_alignment=ft.CrossAxisAlignment.START, spacing=tk.SPACE_2))
    if not rows:
        rows.append(wc.text(ui, ui.t("planner.records.none"), color=ui.p.text_secondary))
    return wc.card(ui, rows, title=ui.t("planner.records"), data="planner-records", actions=[
        wc.button(ui, ui.t("planner.open"), lambda e: app.navigate("planner"), kind="quiet",
                  icon=ft.Icons.CALCULATE_OUTLINED, data="project-planner-open")] if open_button else [])


def _withdraw(app, record_id: str) -> None:
    app.projects.project.withdraw_sample_plan(record_id)
    app.render()


__all__ = ["PlannerPage", "minimums", "records_card"]
