"""Analyze (guided + all methods), Results and Reports pages.

Both analysis modes execute through ``workspace_methods.run_method`` and
therefore through ``analysis_runs`` — the classic engine compositions.
Results show only values the engine computed (``AnalysisEvidence`` rows,
engine tables, report text); no number is formatted or derived here. The
engine's texts are shown in the interface's language (docs D36): every page
asks ``ResearchSession.words`` for them, so a result reads the same everywhere.
"""

from __future__ import annotations

import asyncio
from collections.abc import Mapping, MutableMapping
from dataclasses import replace
from datetime import datetime
import uuid

import flet as ft

from decimals import CALCULATED
from figure_grey import grey_png
from number_style import STYLES, NumberStyle, usual
import report_layout as rl
from result_language import Wording
import research_handbook as rh
import workspace_components as wc
import workspace_handbook
import workspace_tokens as tk
from workspace_methods import (
    ANSWERS_SET, FAMILIES, GOAL_ROLES, GOALS, ITEMS_NOT_TOTALS, METHODS, RoleProblems, advise,
    asked_answers, confirmation_scope, default_options, kept_answers, method_confirmations,
    option_problems,
    relevant_options, required_confirmations, run_method, settle_confirmations, settled_options,
    shaped, total_score_problem, unchosen_options,
)
from workspace_options import OptionFields
from workspace_state import LEVELS, ResearchTask
from workspace_text import count_text, label as engine_label, source_name
import workspace_variables as wv

# Room on the right of a result card for its "Repeat with changes" button
# (an icon button over the card's corner).
REPEAT_ICON_ROOM = tk.CONTROL_HEIGHT

GOAL_ICONS = {
    "compare": ft.Icons.COMPARE_ARROWS, "change": ft.Icons.TIMELINE,
    "known": ft.Icons.STRAIGHTEN,
    "relate": ft.Icons.SCATTER_PLOT_OUTLINED, "associate": ft.Icons.GRID_ON,
    "predict": ft.Icons.TRENDING_UP, "process": ft.Icons.HUB_OUTLINED,
    "scale": ft.Icons.FACT_CHECK_OUTLINED,
    "structure": ft.Icons.ACCOUNT_TREE_OUTLINED, "describe": ft.Icons.BAR_CHART,
}


def problem_text(ui, key: str, params: dict) -> str:
    """A blocker in the researcher's language; parameters that are text keys
    (roles, measurement levels, "level.a / level.b" lists) are translated too."""
    from workspace_text import T

    def value(item):
        if isinstance(item, str):
            parts = [part.strip() for part in item.split(" / ")]
            if parts and all(part in T for part in parts):
                return " / ".join(ui.t(part) for part in parts)
        return item

    return ui.t(key, **{name: value(item) for name, item in params.items()})


def problems_text(ui, problems) -> str:
    return "\n".join("• " + problem_text(ui, key, params) for key, params in problems)


def session_note(app) -> str:
    """Where results live: the open project, or this session only."""
    info = app.projects.info() if app.projects.active else None
    if info is None:
        return app.t("results.session_note")
    return app.t("results.project_note", title=info.title)


def method_label(key: str, options: dict) -> str:
    spec = METHODS[key]
    for option in spec.options:
        if option.key == "method":
            value = options.get("method", option.default)
            return next((label for k, label in option.choices if k == value), spec.title)
    return spec.title


def _variable_options(ui: wc.Ui, session, *, allow_id: bool = False):
    options = []
    for info in session.variables.values():
        if (info.suggested == "id" or info.confirmed == "id") and not allow_id:
            continue
        level = ui.t(f"level.{info.confirmed}")
        options.append((info.name, f"{info.name} · {level}"))
    return options


def _names(value) -> list[str]:
    return list(value) if isinstance(value, (list, tuple)) else ([value] if value else [])


def selection_from_run(goal: str, method: str, roles: dict | None) -> dict | None:
    """The guided choices (``GOAL_ROLES[goal]``) of a run's method roles: how
    *Repeat with changes* gives back the variables a result was calculated
    with, also when the task's own choices have changed since. None when
    the method is not one ``goal`` leads to."""
    r = dict(roles or {})
    if goal == "relate":
        pairs = {"batch_correlation": ("x", "ys"), "correlation": ("x", "y"), "chi": ("a", "b")}
        if method in pairs:
            first, second = pairs[method]
            return {"x": r.get(first), "y": _names(r.get(second))}
        if method == "two_proportions":
            return {"x": r.get("group"), "y": _names(r.get("outcome"))}
        if method == "partial_correlation":
            return {"x": r.get("x"), "y": _names(r.get("ys")), "controls": _names(r.get("controls"))}
    if goal == "compare":
        if method == "batch_groups":
            return {"outcome": _names(r.get("outcomes")), "group": r.get("group")}
        if method in ("groups", "omnibus", "two_proportions"):
            return {"outcome": _names(r.get("outcome")), "group": r.get("group")}
        if method == "factorial":
            return {"outcome": _names(r.get("outcome")), "group": r.get("a"), "second": r.get("b")}
        if method == "chi":
            return {"outcome": _names(r.get("b")), "group": r.get("a")}
        if method == "ancova":
            return {"outcome": _names(r.get("outcome")), "group": r.get("group"),
                    "covariates": _names(r.get("covariates"))}
    if goal == "change":
        if method in ("paired", "mcnemar"):
            return {"measures": [n for n in (r.get("before"), r.get("after")) if n]}
        if method == "repeated":
            return {"measures": _names(r.get("measures"))}
    if goal == "known" and method in ("one_sample", "one_proportion", "goodness_of_fit"):
        return {"variable": r.get("variable")}
    if goal == "associate" and method == "chi":
        return {"a": r.get("a"), "b": r.get("b")}
    if goal == "associate" and method == "two_proportions":
        return {"a": r.get("group"), "b": r.get("outcome")}
    if goal == "predict":
        if method in ("regression", "logistic"):
            return {"outcome": r.get("outcome"), "predictors": _names(r.get("predictors"))}
        if method == "ancova":
            return {"outcome": r.get("outcome"),
                    "predictors": [*_names(r.get("group")), *_names(r.get("covariates"))]}
        if method in ("linear_model", "logistic_model"):
            return {"outcome": r.get("outcome"),
                    "predictors": [*_names(r.get("predictors")), *_names(r.get("factors"))]}
        if method == "factorial":
            return {"outcome": r.get("outcome"), "predictors": [*_names(r.get("a")), *_names(r.get("b"))]}
    if goal in ("scale", "structure") and r.get("items"):
        return {"items": _names(r.get("items"))}
    if goal == "describe" and method in ("descriptive", "explore"):
        found = {"variable": r.get("variable")}
        if r.get("group"):
            found["group"] = r["group"]
        return found
    return None


def scored_item_sets(app) -> list[tuple[str, list[str]]]:
    """``(score, its items)`` of the scale scores made in Data → Prepare
    that are in the data on screen, newest first (at most three): the
    session's steps not stored yet, then the project's history of this
    dataset version and of the versions it was prepared from."""
    session = app.session
    if not session.has_data:
        return []
    steps = list(reversed(session.pending_transformations))
    projects = app.projects
    if projects.active and projects.dataset_id:
        dataset_id, seen = projects.dataset_id, set()
        while dataset_id and dataset_id not in seen:
            seen.add(dataset_id)
            try:
                steps += list(reversed(projects.project.transformations(dataset_id)))
                dataset_id = projects.project.dataset(dataset_id).parent_id
            except Exception:
                break
    columns = set(map(str, session.df.columns))
    found: list[tuple[str, list[str]]] = []
    for step in steps:
        params = step.get("params") or {}
        if step.get("kind") != "score_scale":
            continue
        target = str(params.get("target") or "")
        sources = [str(name) for name in params.get("sources") or []]
        if (target in columns and len(sources) > 1 and all(n in columns for n in sources)
                and target not in {t for t, _ in found}):
            found.append((target, sources))
    return found[:3]


class AnalyzePage:
    def __init__(self, app):
        self.app = app
        self.mode = "guided"
        self.goal: str | None = None
        self.selection: dict = {}
        # Stage 36.8 (K1): {key: True} of the given confirmations and, for
        # each, what it was given for (workspace_methods.confirmation_scope).
        self.confirms: dict = {}
        self.confirm_scopes: dict = {}
        self.reconfirm: set[str] = set()       # cleared since ticked: to give again
        self.override: tuple[str, dict] | None = None
        self.search = ""
        self.method: str | None = None         # all-methods form
        self.form_roles: dict = {}
        self.form_options: dict = {}
        self.form_confirms: dict = {}
        self.form_scopes: dict = {}
        self.form_reconfirm: set[str] = set()
        self.running = False
        self.message: tuple[str, str] | None = None
        self.choosing_goal = False          # step 1 re-opened with "Change"
        self.task_id: str | None = None     # Stage 36: the research task on screen
        # Stage 37.0a: the hypothesis a new analysis (not yet a task) will test.
        self.pending_hypothesis: str | None = None
        # Stage 37 (Issue #68): what the variable panels show (their search,
        # and "{key}:all" for a long list shown in full), and the task or
        # result the analysis on screen is a copy of (it becomes a new task
        # at its first run; nothing confirmed is copied).
        self.filters: dict[str, str] = {}
        self.copy_of: dict | None = None
        self.opened: set[str] = set()      # D17: the Guided options fold, once opened
        self.shown_method: str | None = None    # D29: the method on screen now
        # docs D55: what the guided question asks beside the variables (the
        # reference value, the category that is counted), and the fields for it.
        self.typed: dict[str, str] = {}
        self.typed_for: dict = {}          # the roles of the method they were asked for
        self.asked = OptionFields(app, "guided", self._guided_now, self.typed_answer)
        self.fields = OptionFields(app, "form", self._form_now, self._form_answer)

    def handbook_article(self) -> str | None:
        """The article about the method on screen: the recommended (or chosen)
        one, the open form's, else how to choose one (D29)."""
        return rh.article_for(method=self.shown_method) or rh.article_for(place="analyze")

    # ------------------------------------------- answers beside variables (D55)
    def _guided_now(self):
        found = self._chosen(advise(self.goal, self.selection, self.app.session)) if self.goal else None
        return found and (found[0], found[2], found[1])

    def typed_answer(self, key: str, value: str) -> None:
        self.typed[key] = value

    def _form_now(self):
        return (self.method, self.form_roles, self.form_options) if self.method else None

    def _form_answer(self, key: str, value: str) -> None:
        self.form_options[key] = value

    def rerun(self, entry) -> None:
        """Open a saved result's analysis for the current data. The researcher
        gives the confirmations again: they were made for the earlier data."""
        key = "omnibus" if entry.method == "posthoc" else entry.method
        self.mode, self.method = "all", key
        self.form_roles = dict(entry.roles or {})
        self.form_options = {**default_options(METHODS[key]), **(entry.options or {})}
        self.form_confirms, self.form_scopes, self.form_reconfirm = {}, {}, set()
        self.filters, self.copy_of = {}, None
        self.message = (self.app.t("analyze.rerun",
                                   title=self.app.session.result_title(entry)), "info")
        self.app.navigate("analyze")

    def reset(self) -> None:
        """Forget choices made for another project's data."""
        self.goal, self.selection, self.override, self.typed = None, {}, None, {}
        self.confirms, self.confirm_scopes, self.reconfirm = {}, {}, set()
        self.choosing_goal = False
        self.task_id = None              # a task belongs to the project it was made in
        self.pending_hypothesis = None
        self.method, self.form_roles, self.form_options = None, {}, {}
        self.form_confirms, self.form_scopes, self.form_reconfirm = {}, {}, set()
        self.filters, self.copy_of = {}, None
        self.message = None

    # ------------------------------------------------- confirmations (K1)
    def _holding(self, chosen) -> dict:
        """``{key: scope}`` of the guided confirmations that hold for the
        analysis on screen. Those given for other variables, another table
        or another method are cleared here (Stage 36.8, K1); the ones this
        analysis asks for are remembered to say why their box is empty."""
        if not chosen:
            return {}          # nothing to judge them by until a method is chosen
        key, options, roles = chosen
        holding, kept = settle_confirmations(key, roles, options, self.confirms,
                                             self.confirm_scopes, self.app.session)
        asked = {c.key for c in method_confirmations(METHODS[key])}
        self.reconfirm |= (set(self.confirms) & asked) - set(holding)
        self.confirms, self.confirm_scopes = {k: True for k in kept}, kept
        return holding

    @staticmethod
    def _reconfirm_notice(ui, needed, holding: dict, cleared: set, data: str) -> list:
        """Why a box ticked earlier is empty now (only while it is)."""
        if any(c.key in cleared and c.key not in holding for c in needed):
            return [wc.notice(ui, ui.t("design.reconfirm"), "info", data=data)]
        return []

    @staticmethod
    def _missing(key: str, options: dict, holding: dict) -> list:
        return [c for c in required_confirmations(METHODS[key], options) if c.key not in holding]

    def _open_text(self, key: str, options: dict, roles: dict) -> str | None:
        """What the researcher still has to choose (Stage 37: an option with no
        default, such as the moderated path) or to type (docs D55: a reference
        value, what is expected of a category), or None."""
        ui, spec = self.app.ui, METHODS[key]
        effective = {**default_options(spec), **options}
        lines = [ui.t("block.choose_option", option=ui.t(o.prompt) if o.prompt
                      else engine_label(ui.language, o.label))
                 for o in unchosen_options(spec, effective, roles)]
        lines += [problem_text(ui, name, {k: engine_label(ui.language, v) if k == "option" else v
                                          for k, v in params.items()})
                  for name, params in option_problems(spec, roles, effective, self.app.session)]
        return "\n".join(lines) or None

    # ----------------------------------------------------------- layout
    def build(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        switch = wc.segmented(ui, [("guided", ui.t("analyze.mode.guided")),
                                   ("all", ui.t("analyze.mode.all"))], self.mode,
                              self._set_mode, data="analyze-mode")
        self.shown_method = None
        if not app.session.has_data:
            body = [wc.empty_state(ui, ft.Icons.QUERY_STATS, ui.t("data.empty.title"),
                                   ui.t("analyze.needs_data"), actions=[
                                       wc.button(ui, ui.t("data.open"),
                                                 action=app.open_data_action, kind="primary"),
                                       wc.button(ui, ui.t("data.sample"),
                                                 self._load_sample)])]
        elif self.mode == "guided":
            body = self._guided()
        elif self.method:
            body = self._method_form()
        else:
            body = self._catalog()
        if self.message:
            body.append(wc.notice(ui, self.message[0], self.message[1], data="analyze-message"))
        # After the body: the Handbook link follows the method it shows (D29).
        header = wc.page_header(ui, ui.t("analyze.title"), ui.t("analyze.subtitle"),
                                actions=[switch], badge=workspace_handbook.link(app))
        return app.constrained(ft.Column([header, *body], spacing=tk.SPACE_5,
                                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    def footer(self) -> ft.Control | None:
        """Stage 37.0b: the next action, below the page (design §7.9)."""
        return self.app.pages["project"].hypotheses.footer_for("analyze")

    def _set_mode(self, mode: str):
        self.mode = mode
        self.message = None
        self.app.render()

    async def _load_sample(self, e=None):
        await self.app.load_sample("sample_scale.csv")
        self.app.navigate("analyze")

    # ----------------------------------------------------------- guided
    def _guided(self) -> list[ft.Control]:
        ui, s = self.app.ui, self.app.session
        goal_tiles = []
        for goal in GOALS:
            selected = goal == self.goal
            goal_tiles.append(ft.Container(
                content=ft.Row([
                    ft.Icon(GOAL_ICONS[goal], color=ui.p.accent, size=22),
                    ft.Column([wc.text(ui, ui.t(f"goal.{goal}"), tk.TYPE_LABEL,
                                       weight=ft.FontWeight.W_600),
                               wc.caption(ui, ui.t(f"goal.{goal}.body"),
                                          color=ui.p.text_secondary)],
                              spacing=2, expand=True),
                ], spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.START),
                bgcolor=ui.p.accent_subtle if selected else ui.p.surface,
                border=ft.Border.all(1.5 if selected else 1,
                                     ui.p.accent if selected else ui.p.border),
                border_radius=ui.radius("card"), padding=tk.SPACE_4, ink=True,
                on_click=lambda e, g=goal: self._set_goal(g), data=f"goal-{goal}",
                col={"xs": 12, "md": 6, "xl": 3}, tooltip=ui.t(f"goal.{goal}.body"),
            ))
        if self.goal and not self.choosing_goal:
            # Progressive disclosure: the chosen question stays in view as one
            # line, so the variables, checks and the run button move up.
            chosen_goal = ft.Row([
                ft.Icon(GOAL_ICONS[self.goal], color=ui.p.accent, size=22),
                ft.Column([wc.text(ui, ui.t(f"goal.{self.goal}"), tk.TYPE_LABEL,
                                   weight=ft.FontWeight.W_600, data="goal-summary"),
                           wc.caption(ui, ui.t(f"goal.{self.goal}.body"))],
                          spacing=2, expand=True),
                wc.button(ui, ui.t("analyze.change_goal"), self._change_goal, kind="quiet",
                          icon=ft.Icons.EDIT_OUTLINED, data="goal-change"),
            ], spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)
            goal_content = [chosen_goal]
        else:
            goal_content = [ft.ResponsiveRow(goal_tiles, spacing=tk.SPACE_3,
                                             run_spacing=tk.SPACE_3)]
        goal_content += self._hypothesis_picker()
        steps = self._task_bar() + self._steps_row() + [wc.step_card(
            ui, 1, ui.t("step.goal"), goal_content,
            state="done" if self.goal else "active", data="step-goal", scroll_key="step-goal")]
        if not self.goal:
            steps += [wc.step_card(ui, 2, ui.t("step.variables"), [], state="locked",
                                   scroll_key="step-variables"),
                      wc.step_card(ui, 3, ui.t("step.design"), [], state="locked",
                                   scroll_key="step-design"),
                      wc.step_card(ui, 4, ui.t("step.method"), [], state="locked",
                                   scroll_key="step-method")]
            return steps
        steps.append(wc.step_card(ui, 2, ui.t("step.variables"),
                                  self._copy_notice() + self._role_pickers(),
                                  state="active", data="step-variables",
                                  scroll_key="step-variables"))
        advice = advise(self.goal, self.selection, s)
        chosen = self._chosen(advice)
        holding = self._holding(chosen)
        self.shown_method = chosen[0] if chosen else None
        steps.append(wc.step_card(ui, 3, ui.t("step.design"),
                                  self._design(advice, chosen, holding),
                                  state="active" if self._roles_filled() else "locked",
                                  data="step-design", scroll_key="step-design"))
        steps.append(wc.step_card(ui, 4, ui.t("step.method"),
                                  self._recommendation(advice, chosen, holding),
                                  state="active" if advice.ready else "locked",
                                  data="step-method", scroll_key="step-method"))
        steps += self._task_result(chosen, holding)
        return steps

    def _set_goal(self, goal: str):
        if goal != self.goal:
            session = self.app.session
            task = session.task(self.task_id)
            self.goal, self.selection, self.override, self.typed = goal, {}, None, {}
            self.confirms, self.confirm_scopes, self.reconfirm = {}, {}, set()
            self.filters, self.copy_of = {}, None     # another question: not a copy
            self.message = None
            if (task is not None and (task.state or {}).get("auto_title")
                    and not session.task_results(task.id)):
                # Stage 37.0a: a task made for a hypothesis and never run keeps
                # its link; only its question changes.
                task.goal, task.selection = goal, {}
                session.save_task(task)
            else:
                self.task_id = None      # another question: another research task
                # The new analysis is offered the hypothesis of the one it replaces.
                self.pending_hypothesis = task.hypothesis_id if task is not None \
                    else self.pending_hypothesis
        self.choosing_goal = False
        self.app.render()

    def _change_goal(self, e=None):
        """Show every question again (the current one stays selected)."""
        self.choosing_goal = True
        self.app.render()

    def _roles_filled(self) -> bool:
        for role in GOAL_ROLES.get(self.goal, ()):
            value = self.selection.get(role.key)
            if not role.optional and not value:
                return False
        return True

    def _role_pickers(self) -> list[ft.Control]:
        ui, s = self.app.ui, self.app.session
        controls: list[ft.Control] = []
        roles = GOAL_ROLES[self.goal]
        for role in roles:
            if role.multiple:
                # Stage 37 (Issue #68, UX-3): search, name groups, ranges and
                # only the variables this role can take (D7), with the reason
                # for every other one.
                def panel(role=role):
                    return self._panel(
                        f"role-{role.key}", role, roles, self.selection,
                        quick=self._quick_select(role, _variable_options(ui, s)),
                        on_toggle=lambda n, v, r=role.key: self._toggle(r, n, v),
                        on_add=lambda names, r=role.key: self._add(r, names),
                        on_remove=lambda names, r=role.key: self._remove(r, names))

                if role.key != "controls":
                    controls.append(panel())
                    continue
                # A second list of every variable (docs D55): folded until it is
                # wanted, and open while something in it is chosen.
                chosen = self.selection.get(role.key) or []
                if chosen:
                    self.opened.add("role-controls")
                controls.append(wc.expansion(
                    ui, wc.text(ui, ui.t(role.label), tk.TYPE_LABEL, weight=ft.FontWeight.W_600),
                    key="role-controls", opened=self.opened, data="role-controls-fold",
                    subtitle=wc.caption(ui, ", ".join(chosen) or ui.t("role.none")),
                    build=lambda panel=panel: [ft.Container(panel(), padding=tk.SPACE_4)],
                    on_open=self.app.render))
            else:
                options = _variable_options(ui, s)
                if role.optional:
                    options = [("", ui.t("role.none"))] + options
                controls.append(wc.dropdown(
                    ui, ui.t(role.label), options, self.selection.get(role.key),
                    on_select=lambda e, r=role.key: self._pick(r, e.control.value),
                    width=360, data=f"role-{role.key}"))
        return [ft.Row(controls[:2], wrap=True, spacing=tk.SPACE_4)] + controls[2:] \
            if not any(r.multiple for r in roles) else controls

    def _panel(self, key: str, role, roles, chosen_roles: dict, *, quick, on_toggle, on_add,
               on_remove) -> ft.Control:
        """The variable panel of one multiple role (guided step 2 or the form)."""
        ui, s = self.app.ui, self.app.session
        taken = wv.taken_by_others(roles, chosen_roles, role.key)
        offered, left_out = wv.offered_variables(s, role, taken)
        levels = {info.name: ui.t(f"level.{info.confirmed}") for info in s.variables.values()}

        def query(text: str):
            self.filters[key] = text
            self.app.render()

        def expand(value: bool):
            # A long list is shown in full only when asked: kept as "the
            # search" of this panel (the empty search shows it all).
            self.filters[f"{key}:all"] = "1" if value else ""
            self.app.render()

        return wv.role_panel(
            ui, key=key, title=ui.t(role.label), offered=offered, left_out=left_out,
            chosen=list(chosen_roles.get(role.key) or []), query=self.filters.get(key, ""),
            allowed=role.levels, label=lambda name: f"{name} · {levels.get(name, '—')}",
            on_toggle=on_toggle, on_add=on_add, on_remove=on_remove, on_query=query,
            quick=quick, order=list(s.variables),
            expanded=bool(self.filters.get(f"{key}:all")), on_expand=expand)

    def _pick(self, role: str, value):
        self.selection[role] = value or None
        self._chosen_anew()

    def _chosen_anew(self) -> None:
        """Other variables: another method may fit, and a reference value or a
        category typed for the former ones says nothing about these (D55). What
        names a category of a variable that is still there stays, so that one
        more predictor does not undo the choices for the others (D55C)."""
        typed, self.override, self.typed = self.typed, None, {}
        chosen = self._chosen(advise(self.goal, self.selection, self.app.session)) if typed else None
        if chosen:
            spec = METHODS[chosen[0]]
            still = kept_answers(spec, typed, self.typed_for, chosen[2])
            self.typed = {o.key: still[o.key] for o in spec.options if o.of and still.get(o.key)}
        self.app.render()

    def _toggle(self, role: str, name: str, value: bool):
        chosen = list(self.selection.get(role) or [])
        if value and name not in chosen:
            chosen.append(name)
        if not value and name in chosen:
            chosen.remove(name)
        self.selection[role] = chosen
        self._chosen_anew()

    def _add(self, role: str, names: list[str]):
        """A name group, the shown variables or Enter in the search: added to
        what is chosen (in column order), nothing removed."""
        self._select(role, wv.merged(list(self.selection.get(role) or []), names))

    def _remove(self, role: str, names: list[str]):
        gone = set(names)
        self._select(role, [n for n in self.selection.get(role) or [] if n not in gone])

    def _others_chosen(self, role_key: str) -> set[str]:
        chosen = set()
        for key, value in self.selection.items():
            if key != role_key:
                chosen.update(value if isinstance(value, list) else ([value] if value else []))
        return chosen

    def _quick_select(self, role, options) -> list[ft.Control]:
        """Batch first (spec §2D): every variable of one level in one action."""
        ui, s = self.app.ui, self.app.session
        taken = self._others_chosen(role.key)
        buttons = []
        for level in ("scale", "ordinal"):
            names = [n for n, _ in options if s.level(n) == level and n not in taken
                     and level in role.levels]
            if len(names) > 1:
                buttons.append(wc.button(
                    ui, ui.t(f"pick.all_{level}", count=len(names)),
                    lambda e, r=role.key, n=tuple(names): self._select(r, list(n)), kind="quiet",
                    icon=ft.Icons.DONE_ALL, data=f"role-{role.key}-all-{level}"))
        # The variable set of another task, e.g. the same eight scales for a
        # group comparison after a correlation batch.
        names_here = {n for n, _ in options}
        for task in reversed(s.tasks):
            if task.id == self.task_id:
                continue
            for value in task.selection.values():
                if isinstance(value, list) and len(value) > 1:
                    reuse = [n for n in value if n in names_here and n not in taken
                             and s.level(n) in role.levels]
                    if len(reuse) > 1 and reuse != list(self.selection.get(role.key) or []):
                        buttons.append(wc.button(
                            ui, ui.t("pick.same_as_task", title=s.task_name(task),
                                     count=len(reuse)),
                            lambda e, r=role.key, n=tuple(reuse): self._select(r, list(n)),
                            kind="quiet", icon=ft.Icons.CONTENT_COPY,
                            data=f"role-{role.key}-from-{task.id}"))
            if len(buttons) >= 4:
                break
        buttons += self._score_buttons(role, f"role-{role.key}", self.selection, taken,
                                       lambda names, r=role.key: self._select(r, names))
        if self.selection.get(role.key):
            buttons.append(wc.button(ui, ui.t("pick.clear"),
                                     lambda e, r=role.key: self._select(r, []), kind="quiet",
                                     icon=ft.Icons.CLEAR, data=f"role-{role.key}-clear"))
        return buttons

    def _score_buttons(self, role, key: str, chosen_roles: dict, taken, select) -> list:
        """Stage 37 (Issue #68): the items a scale score was made from (Data →
        Prepare), offered for the items of its reliability: an item set is
        chosen once, not again box by box."""
        ui, s = self.app.ui, self.app.session
        if role.key != "items":
            return []
        current = list(chosen_roles.get(role.key) or [])
        buttons = []
        for target, sources in scored_item_sets(self.app):
            usable = [n for n in sources if n in s.variables and n not in taken
                      and s.level(n) in role.levels + ("unknown",)]
            if len(usable) == len(sources) > 1 and usable != current:
                buttons.append(wc.button(
                    ui, ui.t("pick.score_items", score=target, count=len(usable)),
                    lambda e, n=tuple(usable): select(list(n)), kind="quiet",
                    icon=ft.Icons.FUNCTIONS, tooltip=ui.t("pick.score_items_tip", score=target),
                    data=f"{key}:score:{target}"))
        return buttons

    def _select(self, role: str, names: list[str]):
        self.selection[role] = list(names)
        self._chosen_anew()

    # ------------------------------------------- hypotheses (Stage 37.0a)
    def _project(self):
        return self.app.projects.project if self.app.projects.active else None

    def _plan_hypotheses(self) -> list[dict]:
        """The hypotheses of the project's saved plan (none without a project)."""
        project = self._project()
        current = project.plan() if project is not None else None
        return list(((current or {}).get("plan") or {}).get("hypotheses", []))

    def _hypothesis_picker(self) -> list[ft.Control]:
        """Step 1: which hypothesis of the plan this analysis tests. Changing
        it is recorded in the project's protocol."""
        ui = self.app.ui
        hypotheses = self._plan_hypotheses()
        if not hypotheses:
            return []
        task = self.app.session.task(self.task_id)
        value = (task.hypothesis_id if task is not None else self.pending_hypothesis) or ""
        numbers = {h["id"]: number for number, h in enumerate(hypotheses, start=1)}
        options = [("", ui.t("task.no_hypothesis"))] + [
            (h["id"], f"H{number}. {h.get('text', '')[:80]}")
            for number, h in enumerate(hypotheses, start=1)]
        if value and value not in numbers:
            options.append((value, ui.t("task.hypothesis_gone")))
        controls: list[ft.Control] = [wc.dropdown(
            ui, ui.t("task.tests_hypothesis"), options, value,
            on_select=lambda e: self._link(e.control.value), width=480, data="task-hypothesis")]
        if value in numbers:
            controls.append(wc.caption(ui, ui.t("task.linked", h=numbers[value]),
                                       data="task-hypothesis-note"))
        return controls

    def _record_link(self, task: ResearchTask, old: str | None, new: str | None) -> None:
        """The link of a task to a hypothesis, as an append-only record."""
        from project_store import ProjectError

        project = self._project()
        if project is None or old == new:
            return
        entries = self.app.session.task_results(task.id)
        try:
            project.add_protocol_record("link", hypothesis_id=new or old, task_id=task.id,
                                        run_id=entries[-1].record_id if entries else None,
                                        detail={"from": old, "to": new})
        except (ProjectError, OSError) as error:
            self.app.status(self.app.t("hyp.not_recorded", reason=str(error)), "danger")

    def _link(self, value) -> None:
        new = value or None
        task = self.app.session.task(self.task_id)
        if task is None:
            self.pending_hypothesis = new        # linked when the task is created
        elif task.hypothesis_id != new:
            old, task.hypothesis_id = task.hypothesis_id, new
            self.app.session.save_task(task)
            self._record_link(task, old, new)
        self.app.render()

    def _snapshot(self, task: ResearchTask | None) -> dict | None:
        """What the result records about the hypothesis it is a test of."""
        from research_workflow import hypothesis_snapshot

        project = self._project()
        if task is None or not task.hypothesis_id or project is None:
            return None
        return hypothesis_snapshot(project.plan(), project.hypothesis_status(),
                                   task.hypothesis_id)

    def create_for_hypothesis(self, hypothesis_id: str) -> None:
        """A research task for a hypothesis of the plan: linked, with the goal
        of its question (the planned variables that exist in the data are
        chosen); Analyze opens at the variables (step 2)."""
        app = self.app
        project = self._project()
        current = project.plan() if project is not None else None
        plan = (current or {}).get("plan") or {}
        hypotheses = plan.get("hypotheses", [])
        found = next(((number, h) for number, h in enumerate(hypotheses, start=1)
                      if h["id"] == hypothesis_id), None)
        if found is None:
            app.render()
            return
        number, hypothesis = found
        if (self.mode == "guided" and self.task_id is None and self.goal
                and self.pending_hypothesis == hypothesis_id):
            # Review W1: the analysis of this hypothesis is being set up on
            # screen (step 1). It becomes the task, with what is chosen on
            # screen; nothing on screen is reset.
            task = ResearchTask(str(uuid.uuid4()), app.t("task.title_for", h=number), self.goal,
                                {k: (list(v) if isinstance(v, list) else v)
                                 for k, v in self.selection.items()},
                                hypothesis_id=hypothesis_id,
                                state={"created": datetime.now().isoformat(timespec="seconds"),
                                       "auto_title": True})
            app.session.save_task(task)
            self._record_link(task, None, hypothesis_id)
            self.task_id, self.pending_hypothesis = task.id, None
            app.navigate("analyze", section="variables")
            return
        questions = {q["id"]: q for q in plan.get("questions", [])}
        goal = (questions.get(hypothesis.get("question_id") or "") or {}).get("type", "")
        goal = goal if goal in GOALS else ""
        selection = {}
        if goal:
            names = set(app.session.variables)
            plans = shaped(goal, hypothesis.get("roles"))
            for role in GOAL_ROLES[goal]:
                planned = plans.get(role.key)
                if isinstance(planned, list):
                    chosen = [n for n in planned if n in names]
                    if chosen:
                        selection[role.key] = chosen
                elif planned in names:
                    selection[role.key] = planned
        task = ResearchTask(str(uuid.uuid4()), app.t("task.title_for", h=number), goal, selection,
                            hypothesis_id=hypothesis_id,
                            state={"created": datetime.now().isoformat(timespec="seconds"),
                                   "auto_title": True})
        app.session.save_task(task)
        self._record_link(task, None, hypothesis_id)
        self._open_task(task.id, render=False)
        # The keyboard focus goes to the first variable choice (U11).
        app.request_focus("step-variables" if goal else "step-goal", first_inside=True)
        app.navigate("analyze", section="variables" if goal else None)

    def open_task_for(self, task_id: str) -> None:
        """Open a task from the Project page: at its result if it has one,
        otherwise at its variables."""
        if self.app.session.task(task_id) is None:
            self.app.render()
            return
        if not (self.mode == "guided" and self.task_id == task_id):
            # Review W1: the task already open keeps what is chosen on screen
            # (variables, method, confirmations not yet saved by a run).
            self._open_task(task_id, render=False)
        has_result = bool(self.app.session.task_results(task_id))
        self.app.navigate("analyze", section="task-result" if has_result else "variables")

    def current_steps(self):
        """The eight steps of the analysis on screen (§7.6), as it is set up
        here (the confirmations given before a run count); None without a
        goal. The journey strip shows the same steps (Stage 37.0b, AC-5)."""
        from dataclasses import replace

        import research_workflow as rw

        if not self.goal:
            return None
        session = self.app.session
        task = session.task(self.task_id) or ResearchTask(
            "", "", self.goal, {}, hypothesis_id=self.pending_hypothesis)
        shown = replace(task, goal=self.goal, selection=dict(self.selection),
                        confirms=dict(self.confirms),
                        state={**(task.state or {}), "confirm_scopes": dict(self.confirm_scopes)})
        plan_ids = frozenset(h["id"] for h in self._plan_hypotheses())
        method, options, _ = self._chosen(advise(self.goal, self.selection, session)) or \
            (*(self.override or (None, None)), None)
        return rw.task_steps(rw.task_facts(shown, session, plan_ids=plan_ids, method=method,
                                           options=options))

    def _steps_row(self) -> list[ft.Control]:
        """The eight steps of the analysis on screen (§7.6)."""
        from workspace_hypotheses import step_row

        steps = self.current_steps()
        if not steps:
            return []
        ui = self.app.ui
        return [ft.Column([wc.section_label(ui, ui.t("task.steps")),
                           step_row(ui, steps, data="task-steps")], spacing=tk.SPACE_2)]

    # ------------------------------------------------------ research tasks
    def _task_bar(self) -> list[ft.Control]:
        """The project's research tasks: one action returns to a task's choices."""
        ui, tasks, name = self.app.ui, self.app.session.tasks, self.app.session.task_name
        if not tasks:
            return []
        numbers = {h["id"]: n for n, h in enumerate(self._plan_hypotheses(), start=1)}

        def title(task) -> str:
            # Stage 37.0a: a task that tests a hypothesis of the plan says which.
            if task.hypothesis_id in numbers:
                return f"H{numbers[task.hypothesis_id]} · {name(task)}"
            return name(task)

        # Stage 37 (Issue #68): each task can be duplicated into a new one with
        # the same question, variables and method (nothing confirmed is copied).
        chips = [ft.Row([
            wc.chip(ui, title(task), "info" if task.id == self.task_id else "neutral",
                    icon=ft.Icons.ASSIGNMENT_OUTLINED, tooltip=ui.t("task.open_tip"),
                    on_click=lambda e, t=task.id: self._open_task(t), data=f"task-{task.id}"),
            wc.icon_button(ui, ft.Icons.CONTENT_COPY_OUTLINED,
                           ui.t("task.duplicate_tip", title=title(task)),
                           lambda e, t=task.id: self.duplicate_task(t),
                           data=f"task-duplicate-{task.id}"),
        ], spacing=0, tight=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)
            for task in tasks]
        chips.append(wc.button(ui, ui.t("task.new"), self._new_task, kind="quiet",
                               icon=ft.Icons.ADD, data="task-new"))
        return [ft.Column([wc.section_label(ui, ui.t("task.tasks")),
                           ft.Row(chips, wrap=True, spacing=tk.SPACE_2, run_spacing=tk.SPACE_2)],
                          spacing=tk.SPACE_2, data="task-bar")]

    def _open_task(self, task_id: str, *, render: bool = True):
        task = self.app.session.task(task_id)
        if task is None:
            return
        self.pending_hypothesis = None
        self.filters, self.copy_of = {}, None
        self.mode, self.task_id, self.goal = "guided", task.id, task.goal or None
        self.selection = shaped(task.goal, task.selection)
        # Each confirmation comes back with what it was given for; on screen
        # it holds only for the same variables (design) or the same table,
        # variables and method (data) — see _holding.
        self.confirms = dict(task.confirms)
        self.confirm_scopes = dict((task.state or {}).get("confirm_scopes") or {})
        self.reconfirm = set()
        self.override = (task.method, dict(task.options)) if task.method else None
        self.typed = asked_answers(task.method, task.options)
        self.choosing_goal, self.message = False, None
        if render:
            self.app.render()

    def _new_task(self, e=None):
        self.task_id, self.goal, self.selection, self.override = None, None, {}, None
        self.typed = {}
        self.confirms, self.confirm_scopes, self.reconfirm = {}, {}, set()
        self.choosing_goal, self.message = False, None
        self.pending_hypothesis = None
        self.filters, self.copy_of = {}, None
        self.app.render()

    # ---------------------------------------------- reuse (Stage 37, #68)
    def duplicate_task(self, task_id: str) -> None:
        """A new analysis with the question, variables and method of a task.
        It becomes a new task at its first run: the original keeps its runs,
        title and choices (review D5). Confirmations are not copied: each
        holds for what it was given for (K1), so the researcher gives them
        again; the link to a hypothesis is chosen again too."""
        task = self.app.session.task(task_id)
        if task is None or task.goal not in GOALS:
            self.app.render()
            return
        self._start_copy(self.app.session.task_name(task), task.id, task.goal, task.selection,
                         task.method, task.options)

    def repeat_result(self, entry) -> None:
        """Results → *Repeat with changes*: the analysis of this result (its
        variables, method and options) as a new task, nothing confirmed; a
        result of All methods opens its form the same way."""
        key = "omnibus" if entry.method == "posthoc" else entry.method
        task = self.app.session.task(entry.task_id)
        if task is not None and task.goal in GOALS:
            selection = selection_from_run(task.goal, key, entry.roles) or task.selection
            self._start_copy(self.app.session.result_title(entry), task.id, task.goal,
                             selection, key, entry.options or {})
        elif key in METHODS:
            self.rerun(entry)

    def _start_copy(self, title: str, source: str | None, goal: str, selection: dict,
                    method: str, options: dict) -> None:
        app = self.app
        self.mode, self.task_id, self.goal = "guided", None, goal
        self.selection = shaped(goal, selection)
        self.confirms, self.confirm_scopes, self.reconfirm = {}, {}, set()
        self.pending_hypothesis = None
        self.choosing_goal, self.message, self.filters = False, None, {}
        self.override, self.typed = None, asked_answers(method, options)
        if method in METHODS:
            # The method of the original with its options, unless it is what is
            # recommended anyway.
            advice, old = advise(goal, self.selection, app.session), dict(options or {})
            fresh = {**default_options(METHODS[method]), **advice.options, **self.typed}
            if not (advice.ready and advice.method == method
                    and all(old.get(k, v) == v for k, v in fresh.items())):
                self.override = (method, old)
        self.copy_of = {"title": title, "task": source}
        app.navigate("analyze", section="variables")

    def _copy_notice(self) -> list[ft.Control]:
        if not self.copy_of or self.task_id:
            return []
        ui = self.app.ui
        return [wc.notice(ui, ui.t("task.copy_notice", title=self.copy_of["title"]), "info",
                          data="task-copy-notice")]

    def _task_title(self, key: str, roles: dict, options: dict | None = None) -> str:
        """The task's name for what it runs (Stage 37.0b: with the options of
        the run, so a Pearson correlation is not named after Spearman)."""
        from research_workflow import task_title

        return task_title(self.app.ui.language, key, roles, options)

    def _remember_task(self, key: str, roles: dict, options: dict, confirms: dict,
                       scopes: dict) -> ResearchTask | None:
        """The guided run belongs to the task on screen (a new one if none).
        The task keeps the confirmations the run was given and what each was
        given for (``state["confirm_scopes"]``, Stage 36.8)."""
        if self.mode != "guided" or not self.goal:
            return None
        task = self.app.session.task(self.task_id)
        linked = None
        if task is None:
            # Stage 37.0a: a new analysis tests the hypothesis chosen in step 1.
            linked, self.pending_hypothesis = self.pending_hypothesis, None
            state = {"created": datetime.now().isoformat(timespec="seconds")}
            if self.copy_of and self.copy_of.get("task"):
                state["copied_from"] = self.copy_of["task"]     # Stage 37 (Issue #68)
            task = ResearchTask(str(uuid.uuid4()), self._task_title(key, roles, options),
                                self.goal, {}, hypothesis_id=linked, state=state)
            self.copy_of = None
        task.selection = {k: (list(v) if isinstance(v, list) else v)
                          for k, v in self.selection.items()}
        task.method, task.options = key, dict(options)
        task.confirms = {k: True for k in confirms if confirms[k] and k in scopes}
        task.state = {**(task.state or {}),
                      "confirm_scopes": {k: scopes[k] for k in task.confirms}}
        task.state.pop("auto_title", None)
        # Stage 37.0b (review D5): the task is named after what it runs now
        # (a task made for a hypothesis, at its first run; a task whose
        # variables changed, at the run with the new ones). Each result keeps
        # its own specification and the report names it by that.
        task.title = self._task_title(key, roles, options)
        self.task_id = task.id
        saved = self.app.session.save_task(task)
        if linked:
            self._record_link(saved, None, linked)
        return saved

    def _task_result(self, chosen=None, holding=None) -> list[ft.Control]:
        """The latest batch result of the task, with what can be done next.
        Running it again needs what a first run needs: an analysis that is
        ready and every confirmation it asks for (Stage 36.8, K1)."""
        ui, s = self.app.ui, self.app.session
        if not self.task_id:
            return []
        entries = [e for e in s.task_results(self.task_id)
                   if e.method in ("batch_correlation", "batch_groups")]
        if not entries:
            return []
        entry = entries[-1]
        run, words = entry.run, s.words(entry)      # D36: in the interface's language
        rows = []
        if run.tables:
            table = run.tables[0]
            _, columns, cells = words.table(table.title, table.columns, table.rows)
            rows.append(ft.Container(ft.DataTable(
                columns=[ft.DataColumn(wc.text(ui, c, tk.TYPE_LABEL)) for c in columns],
                rows=[ft.DataRow(cells=[ft.DataCell(wc.text(ui, cell, tk.TYPE_BODY, selectable=True))
                                        for cell in row]) for row in cells],
                heading_row_color=ui.p.surface_alt, data="task-table"),
                data="task-table-scroll"))
        for line in words(run.interpretation or "").splitlines():
            rows.append(wc.text(ui, "• " + line, tk.TYPE_BODY, selectable=True))
        if len(entries) > 1:
            rows.append(wc.caption(ui, ui.t("task.versions", count=len(entries))))
        task = s.task(self.task_id)
        if task is not None and self._tested_hypothesis() is not None:
            rows += self._task_review(entry, task)
        missing = bool(chosen) and bool(self._missing(chosen[0], chosen[1], holding or {}))
        why = (ui.t("disabled.confirm_first") if missing else
               ui.t("disabled.resolve_first") if not chosen else None)
        actions = [
            wc.button(ui, ui.t("task.rerun"), self._run_guided, kind="secondary",
                      icon=ft.Icons.REPLAY, disabled=bool(why) or self.running, tooltip=why,
                      data="task-rerun"),
            wc.button(ui, ui.t("results.in_report") if entry.in_report else ui.t("results.add_report"),
                      lambda e, i=entry.id: self._toggle_report(i), kind="secondary",
                      icon=ft.Icons.CHECK if entry.in_report else ft.Icons.PLAYLIST_ADD,
                      data="task-add-report"),
            wc.button(ui, ui.t("chart.open"), lambda e, i=entry.id: self.app.pages["charts"].open_charts(i),
                      kind="secondary", icon=ft.Icons.BAR_CHART, data="task-edit-chart"),
            wc.button(ui, ui.t("task.change_variables"),
                      lambda e: self.app.navigate("analyze", section="variables"), kind="quiet",
                      icon=ft.Icons.EDIT_OUTLINED, data="task-change-variables"),
            wc.button(ui, ui.t("task.open_result"), lambda e, i=entry.id: self._open_result(i),
                      kind="quiet", icon=ft.Icons.OPEN_IN_NEW, data="task-open-result"),
        ]
        rows.append(ft.Row(actions, wrap=True, spacing=tk.SPACE_2))
        return [wc.step_card(ui, 5, words(run.title), rows, state="active", data="task-result",
                             scroll_key="task-result")]

    def _toggle_report(self, entry_id: int):
        self.app.session.toggle_report(entry_id)
        self.app.render()

    def _open_result(self, entry_id: int):
        self.app.session.selected_result = entry_id
        self.app.navigate("results")

    def _chosen(self, advice):
        if not advice.ready:
            return None
        key, options = self.override if self.override and self.override[0] in METHODS \
            else (advice.method, {})
        key, options, roles = advice.plan(key, options)
        asked = {option.key for option in METHODS[key].options if option.asked}
        return key, {**options, **{k: v for k, v in self.typed.items() if k in asked}}, roles

    def _design(self, advice, chosen, holding=None) -> list[ft.Control]:
        ui, s = self.app.ui, self.app.session
        holding = holding or {}
        controls: list[ft.Control] = []
        names = []
        for role in GOAL_ROLES[self.goal]:
            value = self.selection.get(role.key)
            names += list(value) if isinstance(value, list) else ([value] if value else [])
        level_rows = []
        many = len(names) > 4
        if many:
            confirmed = [n for n in names if n in s.variables and s.level(n) != "unknown"]
            if confirmed:
                summary = ", ".join(sorted({ui.t(f"level.{s.level(n)}") for n in confirmed}))
                controls.append(wc.caption(ui, ui.t("design.levels_summary",
                                                    count=len(confirmed), levels=summary)))
        for name in names:
            info = s.variables.get(name)
            if info is None or info.suggested == "id":
                continue
            if many and info.confirmed != "unknown":
                continue
            options = [(lvl, ui.t(f"level.{lvl}")) for lvl in LEVELS if lvl != "id"]
            level_rows.append(wc.dropdown(
                ui, ui.t("design.level_of", name=name), options, info.confirmed,
                on_select=lambda e, n=name: self._confirm_level(n, e.control.value),
                width=300, data=f"design-level-{name}"))
        if level_rows:
            controls.append(ft.Row(level_rows, wrap=True, spacing=tk.SPACE_3,
                                   run_spacing=tk.SPACE_3))
        if advice.blockers:
            controls.append(wc.notice(
                ui, problems_text(ui, advice.blockers), "warning", title=ui.t("design.blocked"),
                data="design-blockers"))
            return controls
        for key, params in advice.reasons[:1]:
            if key == "design.groups_found":
                controls.append(wc.chip(ui, ui.t(key, **params), "info", icon=ft.Icons.GROUPS))
        if chosen:
            self.typed_for = chosen[2]
            asked = [o for o in relevant_options(METHODS[chosen[0]], chosen[2], chosen[1]) if o.asked]
            if asked:
                controls += [wc.section_label(ui, ui.t("form.compared")),
                             ft.Row(self.asked.controls(asked), wrap=True, spacing=tk.SPACE_4,
                                    run_spacing=tk.SPACE_3, data="design-asked",
                                    vertical_alignment=ft.CrossAxisAlignment.START)]
            needed = required_confirmations(METHODS[chosen[0]], chosen[1])
            for confirmation in needed:
                controls.append(wc.check_line(
                    ui, engine_label(ui.language, confirmation.label),
                    confirmation.key in holding,
                    on_change=lambda e, k=confirmation.key: self._confirm(k, e.control.value),
                    data=f"design-confirm-{confirmation.key}"))
            controls += self._reconfirm_notice(ui, needed, holding, self.reconfirm,
                                               "design-reconfirm")
        return controls

    def _confirm_level(self, name: str, level: str):
        self.app.session.confirm_level(name, level or "unknown", "analyze")
        self.override = None
        self.app.status(self.app.t("design.saved_level"), "success")
        self.app.render()

    def _confirm(self, key: str, value: bool):
        """Tick or untick a confirmation; a tick records what it is given for:
        these variables (design) or this table, these variables and this
        method (data)."""
        chosen = self._chosen(advise(self.goal, self.selection, self.app.session))
        confirmation = None if not chosen else next(
            (c for c in method_confirmations(METHODS[chosen[0]]) if c.key == key), None)
        if value and confirmation is not None:
            self.confirms[key] = True
            self.confirm_scopes[key] = confirmation_scope(confirmation, chosen[0], chosen[2],
                                                          chosen[1], self.app.session)
            self.reconfirm.discard(key)
        else:
            self.confirms.pop(key, None)
            self.confirm_scopes.pop(key, None)
        self.app.render()

    def _recommendation(self, advice, chosen, holding=None) -> list[ft.Control]:
        ui = self.app.ui
        if not chosen:
            return []
        holding = holding or {}
        key, options, roles = chosen
        label = engine_label(ui.language, method_label(key, options))
        reasons = [wc.text(ui, "• " + ui.t(k, **p), tk.TYPE_BODY)
                   for k, p in advice.reasons if k != "design.groups_found"]
        alternatives = []
        candidates = list(advice.alternatives)
        if self.override:
            candidates = [a for a in candidates if (a.method, a.options) != self.override]
            from workspace_methods import Alternative
            candidates.insert(0, Alternative(advice.method, advice.options, ""))
        for alternative in candidates:
            alt_label = engine_label(ui.language, method_label(
                alternative.method, {**advice.options, **alternative.options}))
            alternatives.append(ft.Row([
                ft.Column([wc.text(ui, alt_label, tk.TYPE_LABEL, weight=ft.FontWeight.W_600),
                           *([wc.caption(ui, ui.t(alternative.note), color=ui.p.text_secondary)]
                             if alternative.note else [])], spacing=2, expand=True),
                wc.button(ui, ui.t("rec.use_instead"),
                          lambda e, a=alternative: self._use(a.method, a.options), kind="quiet",
                          data=f"alt-{alternative.method}-{alternative.options.get('method', '')}"),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER))
        missing = self._missing(key, options, holding)
        unchosen = self._open_text(key, options, roles)
        run = wc.button(ui, ui.t("rec.run", method=label), self._run_guided, kind="primary",
                        icon=ft.Icons.PLAY_ARROW,
                        disabled=bool(missing or unchosen) or self.running,
                        tooltip=(unchosen if unchosen else
                                 ui.t("disabled.confirm_first") if missing else None),
                        data="guided-run")
        controls: list[ft.Control] = [
            ft.Row([wc.heading(ui, label, tk.TYPE_TITLE_M, data="guided-method"),
                    wc.chip(ui, ui.t("rec.chosen") if self.override else ui.t("rec.recommended"),
                            "warning" if self.override else "success",
                            icon=ft.Icons.TUNE if self.override else ft.Icons.VERIFIED_OUTLINED)],
                   spacing=tk.SPACE_3, wrap=True,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            wc.section_label(ui, ui.t("rec.why")), *reasons,
        ]
        if unchosen:
            controls.append(wc.notice(ui, unchosen, "warning", data="guided-choose-option"))
        if alternatives:
            controls += [wc.section_label(ui, ui.t("rec.alternatives")), *alternatives]
        controls += self._plan_checks(key, options)
        controls += [
            wc.notice(ui, ui.t("rec.not_automatic"), "neutral"),
            ft.Row([run, wc.button(ui, ui.t("rec.open_advanced"),
                                   lambda e: self._open_in_form(key, options, roles),
                                   kind="quiet")], wrap=True, spacing=tk.SPACE_3),
        ]
        if self.running:
            controls.append(ft.Row([ft.ProgressRing(width=18, height=18, stroke_width=2),
                                    wc.text(ui, ui.t("run.running"))], spacing=tk.SPACE_2))
        return controls

    def _tested_hypothesis(self) -> str | None:
        """The hypothesis of the plan the analysis on screen tests, if any."""
        task = self.app.session.task(self.task_id)
        hypothesis_id = task.hypothesis_id if task is not None else self.pending_hypothesis
        ids = {h["id"] for h in self._plan_hypotheses()}
        return hypothesis_id if hypothesis_id in ids else None

    def _plan_checks(self, method: str, options: dict) -> list[ft.Control]:
        """Step 4 (design §7.10): the checks against the plan that apply
        before Run (direction, method, variables, family, α). They inform and
        never stop a run; the decision is taken in the hypothesis."""
        import research_workflow as rw

        hypothesis_id = self._tested_hypothesis()
        if hypothesis_id is None:
            return []
        ui = self.app.ui
        number, checks = rw.checks_before_run(
            self.app.session, self._project(), hypothesis_id, task_id=self.task_id,
            goal=self.goal, method=method, options=options, selection=dict(self.selection))
        if not number:
            return []
        rows: list[ft.Control] = [wc.caption(ui, ui.t("task.checks_body"))]
        reasons = {r["id"]: r.get("reason", "") for r in self._project().protocol_records(
            hypothesis_id=hypothesis_id)} if checks else {}
        for index, check in enumerate(checks):
            state = {"open": "hyp.check.open", "info": "hyp.check.info"}.get(check.state)
            rows.append(ft.Row([
                ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED if check.state == "open"
                        else ft.Icons.CHECK_CIRCLE_OUTLINE, size=18,
                        color=ui.p.warning if check.state == "open" else ui.p.success),
                ft.Column([wc.text(ui, rw.check_message(check, ui.language,
                                                        self.app.session.number), tk.TYPE_BODY,
                                   selectable=True, data=f"task-check-{index}"),
                           wc.caption(ui, ui.t(state) if state else ui.t(
                               f"hyp.check.{check.state}",
                               reason=reasons.get(check.record_id, "")))],
                          spacing=2, expand=True),
            ], spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.START))
        if not checks:
            rows.append(wc.caption(ui, ui.t("task.checks_none", h=number),
                                   data="task-checks-none"))
        return [wc.section_label(ui, ui.t("task.checks", h=number)),
                ft.Column(rows, spacing=tk.SPACE_2, data="task-checks")]

    def _task_review(self, entry, task) -> list[ft.Control]:
        """The review of a batch result inside its task, for a task that
        tests a hypothesis (design §7.10): *Tests H…*, the assumption ticks and
        the note, bound to the same saved state as Results (K2), so the
        beginner does not leave the task to review."""
        ui, session = self.app.ui, self.app.session
        controls: list[ft.Control] = []
        tested = self.app.pages["results"]._hypothesis_line(entry, data="task-result-hypothesis")
        if tested is not None:
            controls.append(tested)
        try:
            assumptions = tuple(entry.run.evidence().assumptions)
        except Exception:          # an unreadable result: nothing to tick
            assumptions = ()
        controls.append(wc.section_label(ui, ui.t("task.review")))
        words = session.words(entry)
        controls += [wc.check_line(ui, words(assumption), assumption in entry.reviewed,
                                   on_change=lambda e, a=assumption, i=entry.id: self._review(
                                       i, a, e.control.value), data=f"task-review-{index}")
                     for index, assumption in enumerate(assumptions)]
        controls.append(wc.text_field(
            ui, ui.t("results.notes"), entry.note, multiline=True,
            on_change=lambda e, i=entry.id: session.set_note(i, e.control.value or ""),
            data="task-notes"))
        skipped = "interpretation" in ((task.state or {}).get("skipped") or ())
        if skipped and not (entry.note or "").strip():
            controls.append(wc.caption(ui, ui.t("task.notes_skipped"), data="task-notes-skipped"))
        elif not (entry.note or "").strip():
            controls.append(wc.button(
                ui, ui.t("next.skip_note"),
                lambda e, t=task.id: self.app.pages["project"].hypotheses.skip_interpretation(t),
                kind="quiet", icon=ft.Icons.SKIP_NEXT, data="task-skip-notes"))
        return controls

    def _review(self, entry_id: int, assumption: str, value: bool):
        """A tick in the task's review: the same state as on Results (K2)."""
        self.app.session.set_reviewed(entry_id, assumption, bool(value))
        self.app.render()

    def _use(self, method: str, options: dict):
        self.override = (method, dict(options))
        self.app.render()

    def _open_in_form(self, key: str, options: dict, roles: dict):
        self.mode, self.method = "all", key
        self.form_roles = dict(roles)
        self.form_options = {**default_options(METHODS[key]), **options}
        # The same analysis: what holds here holds in the form (same scopes).
        self.form_confirms, self.form_scopes = dict(self.confirms), dict(self.confirm_scopes)
        self.form_reconfirm = set()
        self.app.render()
        self.app.scroll_to_top()          # the form starts at its top (audit N11)

    async def _run_guided(self, e=None):
        """Run the analysis on screen (Run, Run again, Ctrl+Enter) — only with
        every confirmation it asks for given for exactly this analysis."""
        advice = advise(self.goal, self.selection, self.app.session)
        chosen = self._chosen(advice)
        if not chosen:
            return
        holding = self._holding(chosen)
        unchosen = self._open_text(*chosen)
        if unchosen or self._missing(chosen[0], chosen[1], holding):
            self.app.status(unchosen or self.app.t("disabled.confirm_first"), "warning")
            self.app.render()
            return
        await self._execute(chosen[0], chosen[2], chosen[1], {k: True for k in holding},
                            scopes=holding)

    async def run_current(self):
        """Ctrl+Enter: run whatever analysis is ready on screen."""
        if self.mode == "guided" and self.goal:
            await self._run_guided()
        elif self.mode == "all" and self.method:
            await self._run_form()

    async def _execute(self, key: str, roles: dict, options: dict, confirms: dict, *,
                       scopes: dict | None = None):
        app, options = self.app, settled_options(METHODS[key], options, roles)
        self.running, self.message = True, None
        app.render()
        # A result belongs to the data and project it was calculated on.
        started = (app.projects.generation, id(app.session.df))
        try:
            run = await asyncio.to_thread(run_method, key, app.session, roles, options, confirms)
        except RoleProblems as error:
            # Explained in the researcher's language, never as internal codes.
            self.running = False
            self.message = (app.t("run.blocked") + "\n" + problems_text(app.ui, error.problems),
                            "warning")
            app.status(app.t("run.blocked"), "warning")
            app.render()
            return None
        except Exception as error:
            self.running = False
            self.message = (app.t("run.failed", error=app.session.refusal(error)), "danger")
            app.render()
            return None
        self.running = False
        if (app.projects.generation, id(app.session.df)) != started:
            self.message = (app.t("run.discarded"), "warning")
            app.status(self.message[0], "warning")
            app.render()
            return None
        confirmed = [c.label for c in METHODS[key].confirmations if confirms.get(c.key)]
        if confirms.get(ITEMS_NOT_TOTALS.key):
            confirmed.append(ITEMS_NOT_TOTALS.label)
        effective = {**default_options(METHODS[key]), **options}
        task = self._remember_task(key, roles, effective, confirms, scopes or {})
        entry = app.session.add_result(
            run, confirmed, method=key, roles=dict(roles), options=effective,
            confirms=dict(confirms), task_id=task.id if task else None,
            hypothesis=self._snapshot(task))
        # D36: its figure too has the words of the page it is first shown on.
        await app.pages["results"].draw_figure(entry)
        app.status(app.t("run.done"), "success")
        if task is not None and key in ("batch_correlation", "batch_groups"):
            # Stage 36 (spec §4): after a batch run the researcher stays in the task.
            app.navigate("analyze", section="task-result")
        else:
            app.navigate("results")
        return entry

    # ------------------------------------------------------ all methods
    def _catalog(self) -> list[ft.Control]:
        ui = self.app.ui
        query = self.search.strip().lower()
        sections: list[ft.Control] = [
            ft.Row([wc.text_field(ui, ui.t("catalog.search"), self.search, width=360,
                                  on_change=self._search, data="catalog-search"),
                    wc.caption(ui, ui.t("catalog.hint"))], wrap=True, spacing=tk.SPACE_4,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
        ]
        shown = 0
        recent = [] if query else self._recent()
        if recent:
            # Stage 37 (Issue #68): the methods last used in this project, with
            # the variables and options of their last run (nothing confirmed).
            sections += [wc.heading(ui, ui.t("catalog.recent"), tk.TYPE_TITLE_S),
                         ft.ResponsiveRow([ft.Container(
                             content=ft.Column([
                                 wc.text(ui, engine_label(ui.language, METHODS[key].title),
                                         tk.TYPE_LABEL, weight=ft.FontWeight.W_600),
                                 wc.caption(ui, ui.t(
                                     "catalog.recent_last",
                                     title=self.app.session.result_title(entry),
                                     time=f"{entry.created:%H:%M}"),
                                            color=ui.p.text_secondary, max_lines=2),
                             ], spacing=tk.SPACE_1),
                             bgcolor=ui.p.surface, border=ft.Border.all(1, ui.p.border),
                             border_radius=ui.radius("card"), padding=tk.SPACE_4, ink=True,
                             on_click=lambda e, ent=entry: self._open_recent(ent),
                             col={"xs": 12, "md": 6, "xl": 3}, data=f"recent-{key}",
                             tooltip=ui.t("catalog.recent_tip"))
                             for key, entry in recent], spacing=tk.SPACE_3,
                             run_spacing=tk.SPACE_3)]
        for family in FAMILIES:
            cards = []
            for spec in METHODS.values():
                title, summary = (engine_label(ui.language, text)
                                  for text in (spec.title, spec.summary))
                # Found by its English name too: textbooks and SPSS use it.
                haystack = " ".join((title, summary, spec.title, spec.summary,
                                     spec.section)).lower()
                if spec.family != family or (query and query not in haystack):
                    continue
                shown += 1
                cards.append(ft.Container(
                    content=ft.Column([
                        wc.text(ui, title, tk.TYPE_LABEL, weight=ft.FontWeight.W_600),
                        wc.caption(ui, summary, color=ui.p.text_secondary),
                    ], spacing=tk.SPACE_1),
                    bgcolor=ui.p.surface, border=ft.Border.all(1, ui.p.border),
                    border_radius=ui.radius("card"), padding=tk.SPACE_4, ink=True,
                    on_click=lambda e, k=spec.key: self._open_method(k),
                    col={"xs": 12, "md": 6, "xl": 4}, data=f"method-{spec.key}",
                    tooltip=summary,
                ))
            if cards:
                sections += [wc.heading(ui, ui.t(f"fam.{family}"), tk.TYPE_TITLE_S),
                             ft.ResponsiveRow(cards, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3)]
        if not shown:
            sections.append(wc.caption(ui, ui.t("catalog.none")))
        return sections

    def _search(self, e):
        self.search = e.control.value or ""
        self.app.render()

    def _recent(self) -> list[tuple[str, object]]:
        """``(method, its newest result)`` of the last four methods run in this
        project whose variables are all in the data on screen."""
        session, found, seen = self.app.session, [], set()
        for entry in reversed(session.results):
            key = "omnibus" if entry.method == "posthoc" else entry.method
            if key not in METHODS or key in seen:
                continue
            names = [n for value in (entry.roles or {}).values() for n in _names(value)]
            if names and all(n in session.variables for n in names):
                seen.add(key)
                found.append((key, entry))
            if len(found) == 4:
                break
        return found

    def _open_recent(self, entry):
        """A recent method's form with the variables and options of its last
        run; every confirmation is given again (K1)."""
        key = "omnibus" if entry.method == "posthoc" else entry.method
        self.method = key
        self.form_roles = {k: (list(v) if isinstance(v, list) else v)
                           for k, v in (entry.roles or {}).items()}
        self.form_options = {**default_options(METHODS[key]), **(entry.options or {})}
        self.form_confirms, self.form_scopes, self.form_reconfirm = {}, {}, set()
        self.filters = {}
        self.message = (self.app.t(
            "analyze.recent_notice", method=engine_label(self.app.ui.language, METHODS[key].title),
            time=f"{entry.created:%H:%M}"), "info")
        self.app.render()
        self.app.scroll_to_top()          # the form starts at its top (audit N11)

    def _open_method(self, key: str):
        self.method = key
        self.form_roles, self.form_confirms, self.form_scopes = {}, {}, {}
        self.form_reconfirm = set()
        self.form_options = default_options(METHODS[key])
        self.message = None
        self.app.render()
        self.app.scroll_to_top()          # the form starts at its top (audit N11)

    def _form_holding(self) -> dict:
        """The form's confirmations that hold for its analysis (Stage 36.8,
        K1: the same rule as the guided steps); the others are cleared."""
        holding, kept = settle_confirmations(self.method, self.form_roles, self.form_options,
                                             self.form_confirms, self.form_scopes,
                                             self.app.session)
        asked = {c.key for c in method_confirmations(METHODS[self.method])}
        self.form_reconfirm |= (set(self.form_confirms) & asked) - set(holding)
        self.form_confirms, self.form_scopes = {k: True for k in kept}, kept
        return holding

    def _method_form(self) -> list[ft.Control]:
        ui, s = self.app.ui, self.app.session
        spec = METHODS[self.method]
        self.shown_method = self.method
        question = spec.key == "multiple_response"
        roles: list[ft.Control] = [self._question_picker()] if question else []
        # A question brings its columns and who was asked (D42); the groups
        # are chosen for it like any variable.
        for role in spec.roles[2:] if question else spec.roles:
            options = _variable_options(ui, s)
            if role.multiple:
                # Stage 37 (Issue #68, D7): the same panel as the guided step:
                # ANCOVA's covariates never offer its outcome or its group.
                taken = wv.taken_by_others(spec.roles, self.form_roles, role.key)
                quick = self._score_buttons(role, f"form-{role.key}", self.form_roles, taken,
                                            lambda names, r=role.key: self._form_set(r, names))
                if self.form_roles.get(role.key):
                    quick.append(wc.button(ui, ui.t("pick.clear"),
                                           lambda e, r=role.key: self._form_set(r, []),
                                           kind="quiet", icon=ft.Icons.CLEAR,
                                           data=f"form-{role.key}-clear"))
                roles.append(self._panel(
                    f"form-{role.key}", role, spec.roles, self.form_roles, quick=quick,
                    on_toggle=lambda n, v, r=role.key: self._form_toggle(r, n, v),
                    on_add=lambda names, r=role.key: self._form_set(
                        r, wv.merged(list(self.form_roles.get(r) or []), names)),
                    on_remove=lambda names, r=role.key: self._form_set(
                        r, [n for n in self.form_roles.get(r) or [] if n not in set(names)])))
            else:
                if role.optional:
                    options = [("", ui.t("role.none"))] + options
                roles.append(wc.dropdown(
                    ui, ui.t(role.label), options, self.form_roles.get(role.key),
                    on_select=lambda e, r=role.key: self._form_pick(r, e.control.value),
                    width=340, data=f"form-{role.key}"))
        shown = relevant_options(spec, self.form_roles, self.form_options)
        # What belongs to the question stands before the options of the method,
        # and with it a test that the researcher has to name (docs D55).
        asks = any(o.asked for o in spec.options)
        first = [o for o in shown if o.asked or (asks and o.required)]
        rest = [o for o in shown if o not in first]
        option_controls = self.fields.controls(rest)
        # D5: chosen "items" that look like totals are explained before Run and
        # need an explicit confirmation here (the guided advice refuses them).
        totals = total_score_problem(spec, self.form_roles, s)
        needed = list(required_confirmations(spec, self.form_options))
        if totals:
            needed.append(ITEMS_NOT_TOTALS)
        holding = self._form_holding()
        confirmations = [wc.check_line(
            ui, engine_label(ui.language, c.label), c.key in holding,
            on_change=lambda e, k=c.key: self._form_confirm(k, e.control.value),
            data=f"form-confirm-{c.key}")
            for c in needed]
        from workspace_methods import role_problems
        problems = role_problems(spec, self.form_roles, s)
        unknown = [p["name"] for k, p in problems if k == "design.confirm_level"]
        level_fixes = [wc.dropdown(
            ui, ui.t("design.level_of", name=name),
            [(lvl, ui.t(f"level.{lvl}")) for lvl in LEVELS if lvl != "id"], "unknown",
            on_select=lambda e, n=name: self._confirm_level(n, e.control.value), width=300,
            data=f"form-level-{name}") for name in unknown]
        missing = [c for c in needed if c.key not in holding]
        unchosen = self._open_text(self.method, self.form_options, self.form_roles)
        content: list[ft.Control] = [
            ft.Row(roles, wrap=True, spacing=tk.SPACE_4) if not any(r.multiple for r in spec.roles)
            else ft.Column(roles, spacing=tk.SPACE_2)]
        if level_fixes:
            content.append(ft.Row(level_fixes, wrap=True, spacing=tk.SPACE_3))
        if first:
            content += [wc.section_label(ui, ui.t("form.compared")),
                        ft.Row(self.fields.controls(first), wrap=True, spacing=tk.SPACE_4,
                               run_spacing=tk.SPACE_3, data="form-asked",
                               vertical_alignment=ft.CrossAxisAlignment.START)]
        if option_controls and self.app.guided:
            # SAI Phase 4 (D17): Guided folds a method's options under the
            # values in use, named on the fold, so a changed option is never
            # out of sight; an option still to be chosen opens the fold.
            key = f"form-options-{spec.key}"
            if unchosen and not first:
                self.opened.add(key)
            content.append(wc.expansion(
                ui, wc.text(ui, ui.t("form.options_fold"), tk.TYPE_LABEL,
                            weight=ft.FontWeight.W_600),
                [ft.Container(ft.Row(option_controls, wrap=True, spacing=tk.SPACE_3),
                              padding=tk.SPACE_4)],
                key=key, opened=self.opened,
                subtitle=wc.caption(ui, self._options_in_use(ui, rest),
                                    data="form-options-values"),
                data="form-options-fold"))
        elif option_controls:
            content += [wc.section_label(ui, ui.t("form.options")),
                        ft.Row(option_controls, wrap=True, spacing=tk.SPACE_3)]
        if totals:
            content.append(wc.notice(ui, problems_text(ui, [totals]), "warning",
                                     data="form-totals"))
        if confirmations:
            content += [wc.section_label(ui, ui.t("form.confirmations")), *confirmations,
                        *self._reconfirm_notice(ui, needed, holding, self.form_reconfirm,
                                                "form-reconfirm")]
        other = [p for p in problems if p[0] != "design.confirm_level"]
        if other:
            content.append(wc.notice(ui, problems_text(ui, other), "warning",
                                     data="form-problems"))
        if unchosen:
            content.append(wc.notice(ui, unchosen, "warning", data="form-choose-option"))
        content.append(ft.Row([
            wc.button(ui, ui.t("form.run"), self._run_form, kind="primary",
                      icon=ft.Icons.PLAY_ARROW,
                      disabled=bool(problems or missing or unchosen) or self.running,
                      tooltip=(ui.t("disabled.resolve_first") if problems else
                               unchosen if unchosen else
                               ui.t("disabled.confirm_first") if missing else None),
                      data="form-run"),
            wc.button(ui, ui.t("form.back"), self._back, kind="quiet", icon=ft.Icons.ARROW_BACK),
        ], spacing=tk.SPACE_3))
        return [wc.card(ui, content, title=engine_label(ui.language, spec.title),
                        description=engine_label(ui.language, spec.summary),
                        data=f"form-{spec.key}")]

    # ------------------------------------- a question with several answers (D42)
    def _questions(self) -> list[tuple[str, str]]:
        """(definition, label) of the questions the form offers: those that are
        confirmed on the Data page, and the one of a result opened again."""
        from response_sets import ResponseSet

        offered = [(d.to_json(), d.label) for d in self.app.pages["data"].answers.ready()]
        now = self.form_options.get(ANSWERS_SET)
        if now and now not in dict(offered):
            offered.insert(0, (now, self.app.ui.t("answers.as_in_result",
                                                  label=ResponseSet.from_json(now).label)))
        return offered

    def _question_picker(self) -> ft.Control:
        """The analysis takes a question as it was confirmed, not single columns."""
        ui, offered = self.app.ui, self._questions()
        define = wc.button(ui, ui.t("answers.add"), lambda e: self.app.navigate(
            "data", section="answers"), icon=ft.Icons.ADD, data="form-define-question")
        if not offered:
            return wc.notice(ui, ui.t("answers.none_ready"), "info", actions=[define],
                             data="form-no-question")
        now = [text for text, _ in offered].index(self.form_options[ANSWERS_SET]) \
            if self.form_options.get(ANSWERS_SET) else None
        return ft.Row([wc.dropdown(
            ui, ui.t("answers.label"), [(str(i), label) for i, (_, label) in enumerate(offered)],
            None if now is None else str(now),
            on_select=lambda e: self._pick_question(offered[int(e.control.value)][0]),
            width=520, data="form-question"), define], wrap=True, spacing=tk.SPACE_3)

    def _pick_question(self, definition: str) -> None:
        """The question's columns are the roles, its definition goes with the
        options. It was compared and confirmed on the Data page."""
        from response_sets import ResponseSet
        from workspace_answers import roles_of

        chosen = ResponseSet.from_json(definition)
        self.form_roles = roles_of(chosen, self.form_roles.get("group"))
        self.form_options = {**self.form_options, ANSWERS_SET: definition}
        if any(d.to_json() == definition for d in self.app.pages["data"].answers.ready()):
            for confirmation in METHODS[self.method].confirmations:
                if confirmation.about != ("items",):
                    continue            # that the groups are different people (D55)
                self.form_confirms[confirmation.key] = True
                self.form_scopes[confirmation.key] = confirmation_scope(
                    confirmation, self.method, self.form_roles, self.form_options, self.app.session)
        self.app.render()

    def _options_in_use(self, ui, options) -> str:
        """The values a method runs with, as the Guided fold names them
        ("Bootstrap samples: 5000 · Confidence level: 95%"); an option still
        to be chosen is left out (its notice says so)."""
        shown = []
        for option in options:
            value = self.form_options.get(option.key, option.default)
            choices = dict(option.choices)
            if value is None or value not in choices:
                continue
            shown.append(f"{engine_label(ui.language, option.label)}: "
                         f"{engine_label(ui.language, choices[value])}")
        return " · ".join(shown)

    def _form_pick(self, role, value):
        self._form_change(role, value or None)

    def _form_set(self, role, names):
        self._form_change(role, list(names))

    def _form_change(self, role, value):
        before, self.form_roles = self.form_roles, {**self.form_roles, role: value}
        self.form_options = kept_answers(METHODS[self.method], self.form_options, before,
                                         self.form_roles)
        self.form_confirms.pop(ITEMS_NOT_TOTALS.key, None)   # given for other columns
        self.app.render()

    def _form_toggle(self, role, name, value):
        chosen = list(self.form_roles.get(role) or [])
        if value and name not in chosen:
            chosen.append(name)
        if not value and name in chosen:
            chosen.remove(name)
        self._form_change(role, chosen)

    def _form_confirm(self, key, value):
        confirmation = next((c for c in method_confirmations(METHODS[self.method])
                             if c.key == key), None)
        if value and confirmation is not None:
            self.form_confirms[key] = True
            self.form_scopes[key] = confirmation_scope(confirmation, self.method, self.form_roles,
                                                       self.form_options, self.app.session)
            self.form_reconfirm.discard(key)
        else:
            self.form_confirms.pop(key, None)
            self.form_scopes.pop(key, None)
        self.app.render()

    def _back(self, e=None):
        self.method = None
        self.message = None
        self.app.render()

    async def _run_form(self, e=None):
        if not self.method:
            return
        spec, session = METHODS[self.method], self.app.session
        holding = self._form_holding()
        totals = total_score_problem(spec, self.form_roles, session)
        needed = list(required_confirmations(spec, self.form_options))
        if totals:
            needed.append(ITEMS_NOT_TOTALS)
        unchosen = self._open_text(self.method, self.form_options, self.form_roles)
        if unchosen or [c for c in needed if c.key not in holding]:
            self.app.status(unchosen or self.app.t("disabled.confirm_first"), "warning")
            self.app.render()
            return
        confirms = {k: True for k in holding}
        if not totals:
            confirms.pop(ITEMS_NOT_TOTALS.key, None)
        await self._execute(self.method, self.form_roles, self.form_options, confirms)


# ================================================================= results
class _EntryNotes(MutableMapping):
    """``{entry id: note}`` read from and written to the session's results:
    the note belongs to the result (and the project), not to the page."""

    def __init__(self, session):
        self.session = session

    def __getitem__(self, entry_id):
        entry = self.session.result(entry_id)
        if entry is None or not entry.note:
            raise KeyError(entry_id)
        return entry.note

    def __setitem__(self, entry_id, note):
        if self.session.result(entry_id) is None:
            raise KeyError(entry_id)
        self.session.set_note(entry_id, note)

    def __delitem__(self, entry_id):
        self[entry_id] = ""

    def __iter__(self):
        return iter([entry.id for entry in self.session.results if entry.note])

    def __len__(self):
        return sum(1 for entry in self.session.results if entry.note)


class _EntryReviews(Mapping):
    """``{entry id: frozenset of reviewed checks}`` read from the results;
    a check is marked with ``ResearchSession.set_reviewed``."""

    def __init__(self, session):
        self.session = session

    def __getitem__(self, entry_id):
        entry = self.session.result(entry_id)
        if entry is None:
            raise KeyError(entry_id)
        return entry.reviewed

    def __iter__(self):
        return iter([entry.id for entry in self.session.results])

    def __len__(self):
        return len(self.session.results)


class ResultsPage:
    def __init__(self, app):
        self.app = app
        self.opened: set[str] = set()      # expanded sections (kept across renders)
        self._seen: set[int] = set()
        self.depth: str | None = None   # interpretation: "student" or "professor"
        self.view = "summary"            # SAI Phase 3: the result view shown (VIEWS)
        self._viewed: set[int] = set()   # results shown before: their view is kept
        self.feedback: dict[int, tuple[str, str]] = {}
        self.figure_number = "1"
        self._drawing: Wording | None = None    # D36: the words a figure is drawn with now
        from workspace_assistant import AssistantPanel
        from workspace_export import ExportPanel

        self.assistant = AssistantPanel(self)    # Stage 36 §12: AI drafts, per result
        self.export = ExportPanel(app, "results")    # Stage 37 (#67): one Export action

    # Stage 36.8 (K2): the researcher's note and reviewed checks are kept on
    # each result (ResultEntry.note / .reviewed) and saved with the project.
    @property
    def notes(self) -> _EntryNotes:
        return _EntryNotes(self.app.session)

    @property
    def reviewed(self) -> _EntryReviews:
        return _EntryReviews(self.app.session)

    def reset(self) -> None:
        """Another project: nothing said about its results' exports."""
        self.feedback = {}
        self.export.feedback = None
        self.view = "summary"
        self._viewed = set()

    def build(self) -> ft.Control:
        app, ui, s = self.app, self.app.ui, self.app.session
        header = wc.page_header(ui, ui.t("results.title"), ui.t("results.subtitle"),
                                badge=workspace_handbook.link(app))
        if not s.results:
            return app.constrained(ft.Column([header, wc.empty_state(
                ui, ft.Icons.INSIGHTS_OUTLINED, ui.t("results.empty.title"),
                ui.t("results.empty.body"), actions=[
                    wc.button(ui, ui.t("nav.analyze"), lambda e: app.navigate("analyze"),
                              kind="primary")], data="results-empty")], spacing=tk.SPACE_5))
        entry = s.result(s.selected_result) or s.results[-1]
        detail = self._detail(entry)
        if app.compact:
            picker = wc.dropdown(ui, ui.t("results.title"),
                                 [(str(r.id), f"{r.id}. {s.result_title(r)}")
                                  for r in reversed(s.results)],
                                 str(entry.id), on_select=lambda e: self._select(int(e.control.value)),
                                 width=420, data="results-picker")
            body = ft.Column([header, picker, detail], spacing=tk.SPACE_4)
        else:
            body = ft.Column([header, ft.Row([
                ft.Container(self._log(entry), width=tk.PANE_LIST_WIDTH),
                ft.Container(detail, expand=True),
            ], vertical_alignment=ft.CrossAxisAlignment.START, spacing=tk.SPACE_5)],
                spacing=tk.SPACE_4)
        return app.constrained(ft.Column(
            [body, self.export.build(),
             wc.caption(self.app.ui, session_note(app), data="results-note")],
            spacing=tk.SPACE_3), wide=True)

    def footer(self) -> ft.Control | None:
        """Stage 37.0b: the next action, below the page (design §7.9)."""
        return self.app.pages["project"].hypotheses.footer_for("results")

    def _select(self, entry_id: int):
        self.app.session.selected_result = entry_id
        self.app.render()

    def handbook_article(self) -> str | None:
        """The article about the method of the result on screen (D29)."""
        session = self.app.session
        entry = session.result(session.selected_result) or \
            (session.results[-1] if session.results else None)
        return (rh.article_for(method=entry.method) if entry is not None else None) or \
            rh.article_for(place="results")

    def _log(self, current) -> ft.Control:
        ui = self.app.ui
        items = []
        for entry in reversed(self.app.session.results):
            selected, title = entry.id == current.id, self.app.session.result_title(entry)
            card = ft.Container(
                content=ft.Row([ft.Column([
                    wc.text(ui, title, tk.TYPE_LABEL, weight=ft.FontWeight.W_600,
                            max_lines=2),
                    wc.caption(ui, f"{source_name(ui.language, entry.dataset)} · "
                                   f"{entry.created:%H:%M}"),
                    *([wc.chip(ui, ui.t("results.in_report"), "success",
                               icon=ft.Icons.DESCRIPTION_OUTLINED)] if entry.in_report else []),
                    *([wc.chip(ui, ui.t("results.stale"), "warning", icon=ft.Icons.UPDATE,
                               data=f"result-stale-{entry.id}")] if entry.stale_reasons else []),
                ], spacing=2, expand=True)], spacing=tk.SPACE_1,
                    vertical_alignment=ft.CrossAxisAlignment.START),
                bgcolor=ui.p.accent_subtle if selected else ui.p.surface,
                border=ft.Border.all(1, ui.p.accent if selected else ui.p.border),
                border_radius=ui.radius("card"), ink=True,
                padding=ft.Padding.only(left=tk.SPACE_3, top=tk.SPACE_3, bottom=tk.SPACE_3,
                                        right=tk.SPACE_1 + (REPEAT_ICON_ROOM if entry.method else tk.SPACE_2)),
                on_click=lambda e, i=entry.id: self._select(i), data=f"result-{entry.id}",
            )
            if not entry.method:
                items.append(card)
                continue
            # Stage 37 (Issue #68): a result can be repeated with changes from
            # the list itself, as a new task (nothing confirmed is copied). The
            # button lies over the card's corner, not inside the card: a
            # button inside the clickable card merges into it, and neither the
            # card nor the button is a button any more (screen readers, the
            # pointer; tools/workspace_state_checks.py).
            repeat = wc.icon_button(ui, ft.Icons.CONTENT_COPY_OUTLINED,
                                    ui.t("results.repeat_named", title=title),
                                    lambda e, i=entry.id: self._repeat(i),
                                    data=f"result-repeat-{entry.id}")
            items.append(ft.Stack([card, ft.Container(repeat, top=tk.SPACE_1, right=tk.SPACE_1)],
                                  data=f"result-row-{entry.id}"))
        return ft.Column(items, spacing=tk.SPACE_2, data="results-log",
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    # ------------------------------------------------------------- detail
    def _detail(self, entry) -> ft.Control:
        ui = self.app.ui
        run = entry.run
        evidence = run.evidence()
        reviewed = entry.reviewed
        rows = list(evidence.rows)
        # D36: what the engine wrote is shown in the interface's language and
        # with its numbers, as the report will have it. What is saved or
        # compared (the checks marked as reviewed) stays as the engine wrote it.
        words = self.app.session.words(entry)
        first = rows[:6]
        if run.section == "logistic_model" and run.result is not None:
            from logistic_model import first_estimates

            first = [rows[place] for place in first_estimates(run.result)]
        # A test of a family has two p values here, each with its name (D41).
        estimates = [wc.stat(ui, words(row.parameter), words.cell(row.estimate),
                             " · ".join((
                                 *([f"{ui.t('est.ci_one' if row.adjustment else 'est.ci')} "
                                    f"{words.cell(row.ci)}"] if row.ci != "Not calculated" else []),
                                 *(f"{words(name)} {words.cell(p)}" for name, p in row.p_values))),
                             col={"xs": 12, "sm": 6, "lg": 4})
                     for row in first]
        answer = words(run.interpretation or run.summary)
        sections: list[ft.Control] = [
            ft.Row([
                ft.Column([wc.heading(ui, words(run.title), tk.TYPE_TITLE_M, data="result-title"),
                           wc.caption(ui, f"{words(evidence.method)} · "
                                          f"{source_name(ui.language, entry.dataset)}")],
                          spacing=2, expand=True),
                *self._repeat_button(entry),
                self._report_toggle(entry),
            ], vertical_alignment=ft.CrossAxisAlignment.START),
        ]
        tested = self._hypothesis_line(entry)
        if tested is not None:
            sections.append(tested)
        if entry.stale_reasons:
            from workspace_projects import stale_text

            reasons = "; ".join(stale_text(ui, reason) for reason in entry.stale_reasons)
            rerun = [] if entry.method is None else [wc.button(
                ui, ui.t("results.recalculate"), lambda e, i=entry.id: self._rerun(i),
                kind="primary", icon=ft.Icons.REFRESH, disabled=not self.app.session.has_data,
                data="result-recalculate")]
            sections.append(wc.notice(ui, ui.t("results.stale_body", reasons=reasons), "warning",
                                      title=ui.t("results.stale_title"), actions=rerun,
                                      data="result-stale"))
        summary_card = figure_card = None
        wide = self._wide_detail()
        if answer:
            summary_card = wc.card(ui, [wc.text(ui, answer, tk.TYPE_BODY_L, selectable=True,
                                                data="result-answer")],
                                   title=ui.t("results.answer"), data="result-summary")
        if run.png:
            # SAI Phase 1 (audit N9): the chart's own fixed "Figure N" header
            # is not shown; the caption carries the number set under
            # Exports, the one the PNG and Word exports print.
            kept = [wc.caption(ui, self._kept_words(), data="result-figure-kept")] \
                if self._figure(entry)[1] else []
            figure_card = wc.card(ui, [wc.figure(
                ui, self._screen_figure(entry), caption_text=self._figure_caption(entry),
                on_enlarge=lambda e: self._enlarge(entry), enlarge_label=ui.t("results.enlarge"),
                max_height=360 if wide and answer else 460), *kept, self._edit_chart(entry)],
                title=ui.t("results.figure"), data="result-figure")
        # SAI Phase 3: the result is read in views (summary, tables, checks,
        # report text, provenance) instead of one long column; what the
        # researcher acts on (interpretation, AI drafts, exports) stays below
        # them on every view.
        views: dict[str, list[ft.Control]] = {name: [] for name in self.VIEWS}
        # The primary result first: the summary and its figure, side by side
        # when the detail column is wide enough, before estimates and tables.
        if summary_card is not None and figure_card is not None and wide:
            views["summary"].append(ft.Row([ft.Container(summary_card, expand=1),
                                            ft.Container(figure_card, expand=1)],
                                           spacing=tk.SPACE_4, data="result-primary",
                                           vertical_alignment=ft.CrossAxisAlignment.START))
        else:
            views["summary"] += [card for card in (summary_card, figure_card) if card is not None]
        if estimates:
            views["summary"].append(wc.card(ui, [ft.ResponsiveRow(estimates, spacing=tk.SPACE_3,
                                                                  run_spacing=tk.SPACE_3)],
                                            title=ui.t("results.estimates"),
                                            data="result-estimates"))
        checks = [wc.check_line(ui, words(assumption), assumption in reviewed,
                                on_change=lambda e, a=assumption, i=entry.id: self._review(
                                    i, a, e.control.value), data=f"review-{index}")
                  for index, assumption in enumerate(evidence.assumptions)]
        unreviewed = len([a for a in evidence.assumptions if a not in reviewed])
        cautions = [wc.text(ui, "• " + words(w), tk.TYPE_BODY, color=ui.p.text_secondary,
                            selectable=True) for w in evidence.warnings]
        views["checks"].append(wc.card(ui, [
            *checks,
            *([wc.chip(ui, ui.t("results.unreviewed", count=unreviewed), "warning")]
              if unreviewed else []),
            wc.text(ui, words(evidence.limitation), tk.TYPE_BODY, color=ui.p.text_secondary),
            *cautions,
        ], title=ui.t("results.checks"), data="result-checks"))
        views["report"].append(wc.card(ui, [wc.text(ui, words(run.report), tk.TYPE_BODY,
                                                    selectable=True, data="result-report")],
                                       title=ui.t("results.report"),
                                       data="result-report-section"))
        views["provenance"].append(wc.card(ui, self._provenance(entry, evidence),
                                           title=ui.t("results.provenance"),
                                           data="result-provenance"))
        if entry.id not in self._viewed:
            # A result shown for the first time opens at its summary (in the
            # Expert presentation at its tables, D17); going back to one shown
            # before keeps the view chosen. Guided opens its interpretation.
            self._viewed.add(entry.id)
            self.view = "tables" if self.app.expert else "summary"
            if self.app.guided:
                self.opened.add(f"interpretation-{entry.id}")
        # The Tables view is always offered: its card says when there is no table.
        offered = [name for name in self.VIEWS if views[name] or name == "tables"]
        shown = self.view if self.view in offered else offered[0]
        # SAI Phase 6 (D24): the Tables view grows with the result (an item
        # analysis of 20 items: 282 verified estimates and the item tables,
        # 3,258 of the page's 3,651 controls), and every page update compares
        # the whole page: it is built only while it is shown, as the Data
        # page's dictionary and preview are (D21).
        if shown == "tables":
            views["tables"].append(self._table_card(entry, rows))
        # Unconfirmed checks and cautions are named on the other views (a
        # click shows them), so no view hides them.
        alerts = []
        if shown != "checks" and unreviewed:
            alerts.append(wc.chip(ui, ui.t("results.unreviewed", count=unreviewed), "warning",
                                  on_click=lambda e: self._set_view("checks"),
                                  data="result-view-unreviewed"))
        if shown != "checks" and evidence.warnings:
            alerts.append(wc.chip(ui, ui.t("results.view.cautions",
                                           count=len(evidence.warnings)), "warning",
                                  on_click=lambda e: self._set_view("checks"),
                                  data="result-view-cautions"))
        switch = [wc.segmented(ui, [(f"result-view-{name}", ui.t(self.VIEWS[name]))
                                    for name in offered],
                               f"result-view-{shown}", self._set_view, data="result-view",
                               wrap=True)]
        if alerts:          # the chips move to the next line together
            switch.append(ft.Row(alerts, spacing=tk.SPACE_2, wrap=True, tight=True,
                                 data="result-view-alerts"))
        sections.append(ft.Row(switch, wrap=True, spacing=tk.SPACE_2, run_spacing=tk.SPACE_2,
                               vertical_alignment=ft.CrossAxisAlignment.CENTER))
        for name, controls in views.items():
            sections.append(ft.Column(controls, spacing=tk.SPACE_4, visible=name == shown,
                                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                                      data=f"result-view-{name}-panel"))
        from interpretation_wizard import interpretation_summary

        # Saved with the result as it is typed (one row of the project).
        notes = wc.text_field(ui, ui.t("results.notes"), entry.note, multiline=True,
                              on_change=lambda e, i=entry.id: self.app.session.set_note(
                                  i, e.control.value or ""), data="result-notes")
        if entry.id not in self._seen:
            # "Detailed" explanations (optional profile) open the interpretation
            # once; afterwards the researcher's own choice is kept.
            self._seen.add(entry.id)
            if self.app.profile.explanations == "detailed":
                self.opened.add(f"interpretation-{entry.id}")
        unverified = [a for a in evidence.assumptions if a not in reviewed]
        depth = self.depth or self._default_depth()
        if depth == "professor":
            explained = [wc.text(ui, interpretation_summary(evidence, reviewed, entry.note, words),
                                 tk.TYPE_BODY, selectable=True, data="result-interpretation")]
            from statistical_guide import method_guide_text

            guide = method_guide_text(run.section, ui.language)
            if guide:
                explained.append(wc.expansion(
                    ui, wc.text(ui, ui.t("depth.method_notes"), tk.TYPE_LABEL,
                                weight=ft.FontWeight.W_600),
                    [ft.Container(wc.text(ui, guide, tk.TYPE_BODY, selectable=True),
                                  padding=tk.SPACE_3)],
                    key=f"guide-{entry.id}", opened=self.opened, data="result-method-notes"))
        else:
            explained = [
                wc.section_label(ui, ui.t("depth.plain")),
                wc.text(ui, answer, tk.TYPE_BODY, selectable=True, data="result-interpretation"),
                wc.section_label(ui, ui.t("depth.main_result")),
                wc.text(ui, words(run.summary), tk.TYPE_BODY, selectable=True,
                        data="result-main"),
                wc.section_label(ui, ui.t("depth.not_shown")),
                wc.text(ui, words(evidence.limitation), tk.TYPE_BODY, selectable=True),
            ]
        # Unverified decisions are always labelled, at both depths.
        labels = ([wc.notice(ui, ui.t("depth.unverified", count=len(unverified))
                             + "\n" + "\n".join("• " + words(a) for a in unverified), "warning",
                             data="result-unverified")] if unverified else
                  [wc.notice(ui, ui.t("depth.all_reviewed"), "success", data="result-unverified")])
        sections.append(wc.expansion(
            ui, wc.heading(ui, ui.t("results.interpretation"), tk.TYPE_TITLE_S),
            [ft.Container(ft.Column([
                wc.segmented(ui, [("student", ui.t("depth.student")),
                                  ("professor", ui.t("depth.professor"))], depth,
                             self._set_depth, data="result-depth"),
                *labels,
                *explained,
                notes,
            ], spacing=tk.SPACE_3), padding=tk.SPACE_4)],
            key=f"interpretation-{entry.id}", opened=self.opened,
            subtitle=wc.caption(ui, ui.t("results.interpretation_hint")),
            data="result-interpretation-section"))
        sections.append(self.assistant.section(entry))
        sections.append(self._exports(entry, evidence, reviewed))
        others = self._others(entry)
        if others is not None:
            sections.append(others)
        return ft.Column(sections, spacing=tk.SPACE_4, data=f"result-detail-{entry.id}",
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                         key=ft.ScrollKey("result-detail"))

    def _table_card(self, entry, rows) -> ft.Control:
        """The result's Tables view: its verified estimates and the method's
        own tables (SAI Phase 6, D24: built only while that view is shown)."""
        ui = self.app.ui
        run, words = entry.run, self.app.session.words(entry)
        room = self._detail_width() - 2 * tk.SPACE_5 - 2        # inside the card's frame
        tables: list[ft.Control] = []
        if rows:
            def dash(value):
                return "—" if value == "Not calculated" else words.cell(value)

            from interpretation_wizard import evidence_table

            heads, cells = evidence_table(rows)
            columns = tuple(map(words, heads))
            values = tuple((words(r[0]), words.cell(r[1]), dash(r[2]),
                            *(dash(p.removeprefix("= ")) for p in r[3:]))
                           for r in cells)
            note = " ".join((ui.t("results.sig_note"), ui.t("results.dash_note"),
                             *([ui.t("results.family_note")] if len(heads) > 4 else [])))
            title = ui.t("results.verified", title=words(run.title))
            if (len(rows) > self.LONG_ESTIMATES or run.section in self.IN_TABLES) and \
                    run.tables and not self.app.expert:
                # SAI Phase 3 (D16): a long list of verified estimates (282
                # rows for a 20-item scale) is folded under its number and
                # title, so that the method's own tables below it are read
                # first. Nothing is removed; the Word report is unchanged.
                # SAI Phase 6 (D26): its rows are built when the fold opens.
                tables.append(wc.expansion(
                    ui, ft.Column([wc.text(ui, ui.t("results.table_number", number=1),
                                           tk.TYPE_LABEL, weight=ft.FontWeight.W_700),
                                   wc.text(ui, title, tk.TYPE_BODY, italic=True)], spacing=2),
                    build=lambda: [wc.apa_table(ui, columns, values, note=note, room=room)],
                    on_open=self.app.render,
                    key=f"estimates-{entry.id}", opened=self.opened,
                    subtitle=wc.caption(ui, count_text(ui.language, len(rows), "rows"),
                                        data="result-estimates-count"),
                    data="result-estimates-folded"))
            else:
                tables.append(wc.apa_table(ui, columns, values, number=1, title=title, note=note,
                                           room=room))
        for number, table in enumerate(run.tables, start=2 if rows else 1):
            title, columns, cells = words.table(table.title, table.columns, table.rows)
            tables.append(wc.apa_table(
                ui, columns, cells, number=number, title=title, note=ui.t("results.sig_note"), room=room,
                hide=tuple(shown for name, shown in zip(table.columns, columns) if name == "Sig.")))
        if run.section == "omnibus" and not run.tables:
            tables.append(wc.button(ui, ui.t("results.posthoc"),
                                    wc.handler(self._posthoc, entry.id),
                                    icon=ft.Icons.COMPARE_ARROWS, data="result-posthoc"))
        return wc.card(ui, tables or [wc.caption(ui, ui.t("results.no_table"))],
                       title=ui.t("results.table"), data="result-table")

    OTHERS = 5     # other results listed at the end of a result
    LONG_ESTIMATES = 30          # D16: more verified estimates than this are folded
    # … and those of a method whose own tables have every one of them (D42).
    IN_TABLES = ("multiple_response",)
    # SAI Phase 3: the views of a result (name: label key), in reading order.
    VIEWS = {"summary": "results.answer", "tables": "results.view.tables",
             "checks": "results.view.checks", "report": "results.view.report",
             "provenance": "results.view.provenance"}

    def _set_view(self, key: str) -> None:
        self.view = key.removeprefix("result-view-")
        self.app.render()

    def _others(self, current) -> ft.Control | None:
        """Stage 37 (Issue #68): the newest other results at the end of this
        one, to open or to repeat with changes from where the reading ends
        (the results list is above the whole result: an item analysis of 20
        items is about 13,000 px long)."""
        ui = self.app.ui
        others = [e for e in reversed(self.app.session.results) if e.id != current.id]
        if not others:
            return None
        rows = []
        for entry in others[:self.OTHERS]:
            title = self.app.session.result_title(entry)
            row = [wc.button(ui, f"{title} · {entry.created:%H:%M}",
                             lambda e, i=entry.id: self._open_other(i), kind="quiet",
                             icon=ft.Icons.ARROW_UPWARD, tooltip=ui.t("results.other_open_tip"),
                             data=f"result-other-{entry.id}")]
            if entry.method:
                row.append(wc.icon_button(ui, ft.Icons.CONTENT_COPY_OUTLINED,
                                          ui.t("results.repeat_named", title=title),
                                          lambda e, i=entry.id: self._repeat(i),
                                          data=f"result-other-repeat-{entry.id}"))
            rows.append(ft.Row(row, spacing=tk.SPACE_1, wrap=True,
                               vertical_alignment=ft.CrossAxisAlignment.CENTER))
        return wc.card(ui, rows, title=ui.t("results.others"), data="result-others")

    def _open_other(self, entry_id: int):
        """Another result, shown from its top (the page scrolls to it)."""
        self.app.session.selected_result = entry_id
        self.app.navigate("results", section="detail")

    def _hypothesis_line(self, entry, data: str = "result-hypothesis") -> ft.Control | None:
        """Stage 37.0a: the hypothesis this result was calculated as a test of,
        as the plan stated it then (the snapshot kept with the result)."""
        from workspace_hypotheses import alpha_text

        app, ui = self.app, self.app.ui
        project = app.projects.project if app.projects.active else None
        current = project.plan() if project is not None else None
        hypotheses = ((current or {}).get("plan") or {}).get("hypotheses", [])
        numbers = {h["id"]: (number, h) for number, h in enumerate(hypotheses, start=1)}
        snapshot = (entry.provenance or {}).get("hypothesis")
        if snapshot:
            found = numbers.get(snapshot.get("id"))
            if found is None:
                return wc.notice(ui, ui.t("results.tests_gone",
                                          version=snapshot.get("plan_version") or "—"),
                                 "neutral", data=data)
            number, hypothesis = found
            detail = ui.t("results.tests_detail", version=snapshot.get("plan_version") or "—",
                          priority=ui.t(f"plan.priority.{snapshot.get('priority', 'primary')}"),
                          direction=ui.t(f"plan.direction.{snapshot.get('direction', 'two-sided')}"),
                          alpha=app.session.number(alpha_text(snapshot.get("alpha", 0.05))))
            detail += self._hypothesis_decisions(project, hypothesis["id"], number)
            panel = app.pages["project"].hypotheses
            return wc.notice(ui, detail, "info", title=ui.t(
                "results.tests", h=number, text=hypothesis.get("text", "")),
                actions=[wc.button(ui, ui.t("results.open_hypothesis", h=number),
                                   wc.handler(panel.show_hypothesis, hypothesis["id"]),
                                   kind="quiet", icon=ft.Icons.OPEN_IN_NEW,
                                   data=f"{data}-open")],
                data=data)
        task = app.session.task(entry.task_id)
        if task is not None and task.hypothesis_id in numbers:
            return wc.notice(ui, ui.t("results.linked_late", h=numbers[task.hypothesis_id][0]),
                             "neutral", data=data)
        return None

    def _hypothesis_decisions(self, project, hypothesis_id: str, number: int) -> str:
        """Stage 37.0b (design §7.10, AC-8): on the result's *Tests H…* card,
        the decisions recorded for the hypothesis (deviations,
        acknowledgements, justifications, priority changes) and how many of
        its checks wait for a decision."""
        import research_workflow as rw

        ui = self.app.ui
        panel = self.app.pages["project"].hypotheses
        records = [r for r in rw.active_records(project.protocol_records(
            hypothesis_id=hypothesis_id)) if r.get("kind") in (
                "deviation", "acknowledgement", "justification", "designation")]
        text = ""
        if records:
            text += "\n" + ui.t("results.decisions", h=number) + "\n" + "\n".join(
                "• " + panel._record_text(record) for record in records)
        view = next((v for v in rw.hypothesis_views(self.app.session, project)
                     if v.facts.id == hypothesis_id), None)
        waiting = len(rw.open_checks(view.checks)) if view is not None else 0
        if waiting:
            text += "\n" + ui.t("results.open_checks", count=waiting)
        return text

    def _provenance(self, entry, evidence) -> list[ft.Control]:
        """What the numbers rest on (Issue #32): the dataset version, complete
        cases, how each variable was coded, the method's options and who
        confirmed what. Nothing here is estimated or invented."""
        from research_report import option_value
        from workspace_methods import METHODS

        ui, run, facts = self.app.ui, entry.run, entry.provenance or {}
        dataset = (f"{source_name(ui.language, entry.dataset)} · "
                   f"{count_text(ui.language, entry.rows, 'rows')}")
        if facts.get("dataset_sha256"):
            dataset += " · " + ui.t("prov.version", sha=facts["dataset_sha256"][:12])
        rows = [wc.labeled(ui, ui.t("results.dataset"), dataset)]
        complete, total = evidence.n_complete, evidence.n_total
        if complete is None and facts.get("complete") is not None:
            complete, total = facts["complete"], facts.get("rows")
        if complete is not None and total:
            rows.append(wc.labeled(ui, ui.t("prov.complete"), ui.t(
                "prov.complete_value", complete=complete, total=total,
                missing=max(0, int(total) - int(complete)))))
        levels = facts.get("levels") or {}
        if levels:
            coded = []
            for name, level in levels.items():
                text = f"{name}: {ui.t('level.' + level) if level else '—'}"
                labels = (facts.get("groups") or {}).get(name)
                if labels:
                    text += f" ({', '.join(str(x) for x in labels)})"
                if (facts.get("confirmed_in") or {}).get(name) == "data-bulk":
                    text += " · " + ui.t("prov.bulk")
                coded.append(text)
            rows.append(wc.labeled(ui, ui.t("prov.coding"), "; ".join(coded)))
        else:
            rows.append(wc.labeled(ui, ui.t("results.variables"), "; ".join(
                f"{k} = {v}" for k, v in run.inputs.items() if v not in (None, "", []))))
        spec = METHODS.get(entry.method) if entry.method else None
        if spec is not None:
            # As the report writes them; "—": it was not given. The definition
            # of a question with several answers has lines of its own below.
            chosen, numbers = entry.options or {}, NumberStyle(self.app.session.notation)
            options = "; ".join(
                f"{engine_label(ui.language, o.label)}{': ' if o.kind in ('expected', 'references') else ' = '}"
                f"{option_value(ui.language, o, chosen.get(o.key, o.default), numbers) or '—'}"
                for o in (relevant_options(spec, entry.roles, chosen) if entry.roles else spec.options)
                if o.key != ANSWERS_SET)
            rows.append(wc.labeled(ui, ui.t("prov.method"), engine_label(ui.language, spec.title)
                                   + (f" · {options}" if options else "")))
            if (entry.options or {}).get(ANSWERS_SET):
                from workspace_answers import definition_rows

                rows += [wc.labeled(ui, label, value) for label, value in
                         definition_rows(ui, entry.options[ANSWERS_SET])]
        rows += [
            wc.labeled(ui, ui.t("results.confirmed"), "; ".join(
                engine_label(ui.language, given) for given in entry.confirmations) or "—"),
            wc.labeled(ui, ui.t("results.time"), f"{entry.created:%Y-%m-%d %H:%M:%S}"
                       + (" · " + ui.t("prov.restored") if entry.restored else "")),
            wc.labeled(ui, ui.t("results.engine"), f"analysis_runs · {run.section}"),
        ]
        return rows

    def _default_depth(self) -> str:
        """The Expert presentation starts with the technical depth and Guided
        with the plain one (D17); otherwise doctoral and faculty profiles
        start with the technical depth. A depth chosen is kept (self.depth)."""
        if self.app.expert:
            return "professor"
        if self.app.guided:
            return "student"
        return "professor" if self.app.profile.study_level in ("doctoral", "faculty") \
            else "student"

    def _set_depth(self, value: str):
        self.depth = value if value in ("student", "professor") else "student"
        self.app.render()

    def _wide_detail(self) -> bool:
        """Room for the summary and the figure next to each other (≥ 1000 px)."""
        return self._detail_width() >= 1000

    def _detail_width(self) -> int:
        """The width of a result beside the list of the others."""
        app = self.app
        width = min(tk.WIDE_MAX_WIDTH, app.content_width)
        return width if app.compact else width - tk.PANE_LIST_WIDTH - tk.SPACE_5

    def _repeat_button(self, entry) -> list[ft.Control]:
        """*Repeat with changes*: this analysis as a new task (Stage 37, #68)."""
        if not entry.method:
            return []
        ui = self.app.ui
        return [wc.button(ui, ui.t("results.repeat"), lambda e, i=entry.id: self._repeat(i),
                          icon=ft.Icons.CONTENT_COPY_OUTLINED, tooltip=ui.t("results.repeat_tip"),
                          data="result-repeat")]

    def _repeat(self, entry_id: int):
        entry = self.app.session.result(entry_id)
        if entry is not None and entry.method:
            self.app.pages["analyze"].repeat_result(entry)

    def _report_toggle(self, entry) -> ft.Control:
        ui = self.app.ui
        return wc.button(
            ui, ui.t("results.in_report") if entry.in_report else ui.t("results.add_report"),
            lambda e, i=entry.id: self._toggle_report(i),
            kind="secondary" if entry.in_report else "primary",
            icon=ft.Icons.CHECK if entry.in_report else ft.Icons.PLAYLIST_ADD,
            data="result-add-report")

    def _toggle_report(self, entry_id: int):
        self.app.session.toggle_report(entry_id)
        self.app.render()

    def _review(self, entry_id: int, assumption: str, value: bool):
        self.app.session.set_reviewed(entry_id, assumption, bool(value))
        self.app.render()

    def _edit_chart(self, entry) -> ft.Control:
        """Chart Studio for this result (other chart types without re-running)
        and copying the figure as an image."""
        import chart_views

        ui = self.app.ui
        buttons = []
        if entry.charts is not None or chart_views.may_have_charts(
                entry.roles, (entry.provenance or {}).get("levels") or {}):
            buttons.append(wc.button(ui, ui.t("chart.open"),
                                     lambda e, i=entry.id: self.app.pages["charts"].open_charts(i),
                                     icon=ft.Icons.BAR_CHART, data="result-edit-chart"))
        if entry.run.png:
            buttons.append(wc.button(ui, ui.t("chart.copy"), wc.handler(self._copy_image, entry),
                                     icon=ft.Icons.CONTENT_COPY, data="result-copy-image"))
        return ft.Row(buttons, wrap=True, spacing=tk.SPACE_2)

    async def _copy_image(self, entry):
        """The result's own figure as an image on the clipboard (not a path)."""
        from workspace_charts import copy_to_clipboard

        await self.draw_figure(entry)
        self.feedback[entry.id] = await copy_to_clipboard(self.app, self._screen_figure(entry))
        self.app.render()

    # ------------------------------------------- the words of the figure (D36)
    def _figure(self, entry) -> tuple[bytes, bool]:
        """The result's own figure with the words of the page, and whether it
        has to keep those it was saved with. It is drawn in the background;
        until then the saved one stands in."""
        run, words = entry.run, self.app.session.words(entry)
        if not words.changes:
            return run.png, False
        made_for, png = entry.drawn or (None, None)
        if made_for is words:
            return png or run.png, png is None
        self._draw_soon(entry, words)
        return run.png, False

    def _screen_figure(self, entry) -> bytes:
        """The figure as the page shows and copies it: without the number the
        chart itself prints (SAI Phase 1, audit N9)."""
        from apa_figures import screen_figure_png

        return screen_figure_png(self._figure(entry)[0], entry.method or entry.run.section)

    def _kept_words(self) -> str:
        """Why a figure is in English beside texts that are not."""
        from research_report import text

        return text(self.app.session.language, "figure_point")

    async def draw_figure(self, entry) -> None:
        """Draw the result's own figure with the words and numbers of the
        page, in a thread. Its points, lines and scales are the same; the
        project keeps the figure the analysis made."""
        session = self.app.session
        words = session.words(entry)
        if not words.changes or not entry.run.png or (entry.drawn and entry.drawn[0] is words):
            return
        png = await self.app.projects.redrawn(entry, words)
        now = session.words(entry)          # the run may have been calculated again for this,
        if now.key == words.key:            # or another language chosen meanwhile
            entry.drawn = (now, png)

    def _draw_soon(self, entry, words) -> None:
        if self._drawing is words:
            return
        self._drawing = words
        try:
            self.app.page.run_task(self._draw_and_show, entry.id)
        except Exception:       # no event loop (tests)
            pass

    async def _draw_and_show(self, entry_id: int) -> None:
        entry = self.app.session.result(entry_id)
        if entry is None:
            return
        await self.draw_figure(entry)
        self._drawing = None
        if self.app.route == "results":
            self.app.render()

    def _figure_no(self) -> int | None:
        """The figure number typed under Exports, when it is a whole number
        from 1 to 999 (the range the exports accept); otherwise None."""
        text = (self.figure_number or "").strip()
        if not text.isdigit():
            return None
        number = int(text)
        return number if 1 <= number <= 999 else None

    def _figure_caption(self, entry) -> str:
        number, title = self._figure_no(), self.app.session.result_title(entry)
        if number is None:
            return title
        return self.app.ui.t("results.figure_caption", number=number, title=title)

    def _figure_typed(self, e) -> None:
        # Kept as typed; the page is not rebuilt per keystroke (Stage 34.5).
        self.figure_number = e.control.value or ""

    def _figure_left(self, e=None) -> None:
        # Leaving the field shows the number in the caption (or the error).
        self.app.render()

    def _enlarge(self, entry):
        ui = self.app.ui
        dialog = ft.AlertDialog(
            title=wc.heading(ui, self._figure_caption(entry), tk.TYPE_TITLE_S),
            content=ft.Container(ft.Image(src=self._screen_figure(entry), fit=ft.BoxFit.CONTAIN),
                                 width=min(1100, self.app.content_width),
                                 bgcolor="#FFFFFF"),
            actions=[wc.button(ui, ui.t("common.close"),
                               lambda e: self.app.page.pop_dialog(), autofocus=True)],
        )
        self.app.page.show_dialog(dialog)

    async def _posthoc(self, entry_id: int):
        from analysis_runs import run_posthoc

        entry = self.app.session.result(entry_id)
        if not await self.app.projects.ensure_result(entry):
            self.feedback[entry_id] = (self.app.t("results.not_reproducible"), "warning")
            self.app.render()
            return
        try:
            run = await asyncio.to_thread(run_posthoc, entry.run)
        except Exception as error:
            self.feedback[entry_id] = (
                self.app.t("run.failed", error=self.app.session.refusal(error)), "danger")
            self.app.render()
            return
        if entry.method == "omnibus":
            entry.method = "posthoc"   # how the project reproduces it
        self.app.session.replace_run(entry_id, run)
        self.app.render()

    def _rerun(self, entry_id: int):
        entry = self.app.session.result(entry_id)
        if entry is not None and entry.method:
            self.app.pages["analyze"].rerun(entry)

    # ------------------------------------------------------------- exports
    def complete_report(self, entry) -> str:
        """The classic 'complete_output' as the page shows it: the report
        text and the cited method notes."""
        from statistical_guide import method_guide_text

        session, run = self.app.session, entry.run
        notes = method_guide_text(run.section, session.language)
        return session.words(entry)(run.report) + ("\n\n---\n" + notes if notes else "")

    def _exports(self, entry, evidence, reviewed) -> ft.Control:
        ui = self.app.ui
        run = entry.run
        figure_number = wc.text_field(ui, ui.t("chart.figure_number"), self.figure_number,
                                      width=170, on_change=self._figure_typed,
                                      data="export-figure-number")
        figure_number.on_blur = self._figure_left
        figure_number.on_submit = self._figure_left
        if self._figure_no() is None:
            figure_number.error = ui.t("results.figure_number_invalid")
            figure_number.error_max_lines = 3
        # The outcome of the last save or copy sits right under the buttons.
        feedback = ([wc.notice(ui, *self.feedback[entry.id], data="result-feedback")]
                    if entry.id in self.feedback else [])
        settings = wc.caption(ui, ui.t(
            "prov.export_settings", reviewed=len([a for a in evidence.assumptions if a in reviewed]),
            total=len(evidence.assumptions), figure=self._figure_no() or "—",
            title=self.app.session.report.title or "—",
            notes=ui.t("common.yes") if entry.note.strip() else ui.t("common.no"))
            + " · " + ui.t("prov.export_layout", name=ui.t(
                "reports.layout." + self.app.pages["reports"].requirements.layout_name()))
            + (" · " + ui.t("prov.export_grey") if self.app.session.report.grey else ""),
            data="result-export-settings")
        return wc.card(ui, [ft.Row([
            wc.button(ui, ui.t("results.copy"), lambda e, i=entry.id: self._copied(i),
                      action=ft.CopyToClipboard(self.complete_report(entry)),
                      icon=ft.Icons.CONTENT_COPY, data="export-copy"),
            wc.button(ui, ui.t("results.save_txt"), wc.handler(self._save, entry, "text"),
                      icon=ft.Icons.TEXT_SNIPPET_OUTLINED, data="export-txt"),
            wc.button(ui, ui.t("results.save_png"), wc.handler(self._save, entry, "image"),
                      icon=ft.Icons.IMAGE_OUTLINED, disabled=not run.png,
                      tooltip=None if run.png else ui.t("disabled.no_figure"), data="export-png"),
            wc.button(ui, ui.t("results.save_docx"), wc.handler(self._save, entry, "docx"),
                      icon=ft.Icons.DESCRIPTION_OUTLINED, kind="primary", data="export-docx"),
            *([] if run.png else [self._edit_chart(entry)]),
            figure_number,
        ], wrap=True, spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            settings, *feedback], title=None, data="result-exports")

    def _copied(self, entry_id: int):
        self.feedback[entry_id] = (self.app.t("results.copied"), "success")
        self.app.render()

    async def file_figure(self, entry) -> bytes | None:
        """The result's figure for a file: drawn for the page of the report
        (D39), in black and white if the report has such figures (D38), with
        the words of this page. One that cannot be drawn again is the figure
        of this page, at least without its colours; None when it is that."""
        from interpretation_docx import figure_room

        if not entry.run.png:
            return None
        report = self.app.session.report
        drawn = await self.app.projects.redrawn(entry, self.app.session.words(entry),
                                                grey=report.grey, page=figure_room(report.layout),
                                                decimals=report.most_decimals)
        return drawn or (grey_png(self._figure(entry)[0]) if report.grey else None)

    def export_payload(self, entry, kind: str, drawn: bytes | None = None):
        """(suggested name, writer(path)) — writers use the classic export
        code. ``drawn`` is the figure drawn for the file (``file_figure``)."""
        from apa_figures import default_section_figure_note, make_apa7_export_png, plot_only
        from figure_page import note_of, size_of
        from interpretation_docx import save_apa_docx
        from output_workspace import AnalysisOutput, save_selected_output

        # D36: a file of one result has the words and numbers of the page.
        run, words = entry.run, self.app.session.words(entry)
        section, title = run.section, words(run.title)
        number = self._figure_no() or 1
        if kind == "text":
            output = AnalysisOutput(title=title, report=self.complete_report(entry), png=run.png)
            return f"{section}_report.txt", lambda path: save_selected_output(path, output, "text")
        chart = entry.method or section
        figure, kept = self._figure(entry) if run.png else (None, False)
        figure = drawn or figure
        # The chart's own note says what its boxes, bars and points are.
        note = figure and note_of(figure) or words(default_section_figure_note(chart))
        if kept and not size_of(figure):
            note += " " + self._kept_words()
        if kind == "image":
            def write_png(path):
                png = make_apa7_export_png(plot_only(figure, chart), title, figure_number=number,
                                           note=note, words=words)
                output = AnalysisOutput(title=title, report=self.complete_report(entry), png=png)
                return save_selected_output(path, output, "image")
            return f"{section}_figure.png", write_png
        # D40: with the decimals of the report; the text file has every one.
        evidence = replace(self.app.session.as_reported(entry).run.evidence(), figure_png=figure)
        reviewed, notes = set(entry.reviewed), entry.note
        return f"{section}_apa7_draft.docx", lambda path: save_apa_docx(
            path, evidence, reviewed=reviewed, researcher_notes=notes,
            study_title=self.app.session.report.title, figure_title=title,
            figure_note=note, figure_number=number, figure_section=chart, words=words,
            page_layout=self.app.session.report.layout)

    async def _save(self, entry, kind: str):
        app = self.app
        if (kind == "image" or (kind == "docx" and entry.run.png)) and self._figure_no() is None:
            # Never export a number other than the one in the field.
            self.feedback[entry.id] = (app.t("results.figure_number_invalid"), "warning")
            app.render()
            return
        if kind == "docx" and not await app.projects.ensure_result(entry):
            self.feedback[entry.id] = (app.t("results.not_reproducible"), "warning")
            app.render()
            return
        drawn = None
        if kind == "docx":
            await app.projects.writable(entry)
        if kind != "text":
            await self.draw_figure(entry)
            drawn = await self.file_figure(entry)
        name, writer = self.export_payload(entry, kind, drawn)
        extension = name.rsplit(".", 1)[-1]
        outcome = await app.save_file(app.t("results.save_" + (
            "txt" if kind == "text" else "png" if kind == "image" else "docx")), name,
            extension, writer)
        self.feedback[entry.id] = (outcome.message, outcome.tone)
        app.render()


# ================================================================= reports
class ReportsPage:
    def __init__(self, app):
        self.app = app
        self.include_stale = False
        self.opened: set[str] = set()
        self.feedback: tuple[str, str] | None = None
        # D37: the fields of one's own layout are open; what is typed in them
        # is kept until it is a margin.
        self.own_layout = False
        self._margins: dict[str, str] = {}
        # The preview is kept between renders and changed in place while the
        # title is typed (a "hosted" control, Issue #80): see _preview_text.
        self._preview: ft.Text | None = None
        self._preview_look = None
        self._wording: Wording | None = None
        self.hosted_now: list[ft.Control] = []
        # D40: the runs that were tried and cannot be written again, by id.
        self._as_saved: dict[int, object] = {}
        self._writing = False
        from workspace_export import ExportPanel
        from workspace_requirements import Requirements

        self.requirements = Requirements(self)       # D38
        self.export = ExportPanel(app, "reports")    # Stage 37 (#67): one Export action

    # Stage 36.8 (K2): the study title, the chosen sections (36.6) and the
    # report language (default: the interface's) belong to the project: they
    # are kept in the session's ReportSettings and saved with the project.
    @property
    def study_title(self) -> str:
        return self.app.session.report.title

    @property
    def sections(self) -> set[str]:
        from research_report import SECTIONS

        return set(SECTIONS) - set(self.app.session.report.sections_off)

    @property
    def language(self) -> str | None:
        return self.app.session.report.language

    def number_style(self) -> NumberStyle:
        """How the report writes numbers (D34): as the researcher chose, else
        as usual in the report's language. Names of variables and groups are
        the researcher's and stay as they are."""
        session = self.app.session
        key = session.report.numbers or usual(self.report_language())
        return NumberStyle(key).naming(*session.names(session.report_entries()))

    def wording(self) -> Wording:
        """The language and notation the report gives the engine's texts (D35).
        One is kept while they and the names stay the same: it remembers what
        it has translated, and the preview is written again at every letter
        of the title."""
        language, numbers = self.report_language(), self.number_style()
        kept = self._wording
        if kept is None or (kept.language, kept.numbers) != (language, numbers):
            kept = self._wording = Wording(language, numbers)
        return kept

    def report_text(self) -> str:
        """The report as plain text: what the preview shows and the TXT holds."""
        return self.app.session.combined_report(self.study_title, self.wording())

    def reset(self) -> None:
        """Another project: its report starts from its own settings; an
        override for this project's outdated results is not carried over."""
        self.include_stale = False
        self.feedback = None
        self._as_saved.clear()
        self.leave_own_layout()
        self._preview = None
        self.export.feedback = None

    # ------------------------------------------------- its decimals (D40)
    def _waiting(self) -> list:
        """Results whose texts cannot be written again yet: read from the
        project, and not calculated since."""
        return [e for e in self.app.session.report_entries()
                if getattr(e.run, "write", None) is None and id(e.run) not in self._as_saved]

    async def written_again(self) -> None:
        """Before the report is written: a result read from the project is
        calculated once more, so that its numbers come from the exact values.
        One that cannot be keeps those it was saved with; the page names it."""
        if self.app.session.report.most_decimals is None:
            return
        for entry in self._waiting():
            if not await self.app.projects.writable(entry):
                self._as_saved[id(entry.run)] = entry.run

    def _write_soon(self) -> None:
        """The same while the page is shown."""
        if self._writing or self.app.session.report.most_decimals is None or not self._waiting():
            return
        self._writing = True
        try:
            self.app.page.run_task(self._write_and_show)
        except Exception:       # no event loop (tests)
            self._writing = False

    async def _write_and_show(self) -> None:
        """The preview follows in place, for the title may be being typed; the
        page is made again only when it has results to name."""
        named = len(self._as_saved)
        try:
            await self.written_again()
        finally:
            self._writing = False
        if self.app.route != "reports":
            return
        if len(self._as_saved) > named:
            self.app.render()
        else:
            self._show_preview()

    def _blocked(self) -> bool:
        stale = [e for e in self.app.session.report_entries() if e.stale_reasons]
        return bool(stale) and not self.include_stale

    def build(self) -> ft.Control:
        app, ui, s = self.app, self.app.ui, self.app.session
        self.hosted_now = []
        self._write_soon()
        disabled = not s.report_order or self._blocked()
        why = (ui.t("disabled.report_empty") if not s.report_order else
               ui.t("disabled.report_stale") if self._blocked() else None)
        header = wc.page_header(ui, ui.t("reports.title"), ui.t("reports.subtitle"),
                                badge=workspace_handbook.link(app), stacked=app.compact, actions=[
            wc.button(ui, ui.t("reports.export_docx"), self._export_docx, kind="primary",
                      icon=ft.Icons.DESCRIPTION_OUTLINED, disabled=disabled, tooltip=why,
                      data="reports-export-docx"),
            wc.button(ui, ui.t("reports.export_txt"), self._export,
                      icon=ft.Icons.FILE_DOWNLOAD_OUTLINED, disabled=disabled, tooltip=why,
                      data="reports-export"),
        ])
        entries = s.report_entries()
        if not entries:
            body = [wc.empty_state(ui, ft.Icons.DESCRIPTION_OUTLINED, ui.t("reports.empty.title"),
                                   ui.t("reports.empty.body"), actions=[
                                       wc.button(ui, ui.t("nav.results"),
                                                 lambda e: app.navigate("results")),
                                       wc.button(ui, ui.t("req.from_documents"),
                                                 self.requirements.open_documents, kind="quiet",
                                                 icon=ft.Icons.RULE, data="reports-own-requirements")],
                                   data="reports-empty")]
        else:
            items = []
            for number, entry in enumerate(entries, start=1):
                items.append(wc.card(ui, [ft.Row([
                    ft.Column([wc.text(ui, f"{number}. {s.result_title(entry)}", tk.TYPE_LABEL,
                                       weight=ft.FontWeight.W_600),
                               wc.caption(ui, f"{source_name(ui.language, entry.dataset)} · "
                                              f"{entry.created:%H:%M}"),
                               *([wc.chip(ui, ui.t("results.stale"), "warning",
                                          icon=ft.Icons.UPDATE,
                                          on_click=lambda e, i=entry.id: self._show(i),
                                          data=f"report-stale-{entry.id}")]
                                 if entry.stale_reasons else [])],
                              spacing=2, expand=True),
                    wc.icon_button(ui, ft.Icons.OPEN_IN_NEW, ui.t("reports.open_result"),
                                   lambda e, i=entry.id: self._show(i),
                                   data=f"report-open-{entry.id}"),
                    wc.icon_button(ui, ft.Icons.ARROW_UPWARD, ui.t("reports.move_up"),
                                   lambda e, i=entry.id: self._move(i, -1),
                                   disabled=number == 1),
                    wc.icon_button(ui, ft.Icons.ARROW_DOWNWARD, ui.t("reports.move_down"),
                                   lambda e, i=entry.id: self._move(i, 1),
                                   disabled=number == len(entries)),
                    wc.icon_button(ui, ft.Icons.REMOVE_CIRCLE_OUTLINE, ui.t("reports.remove"),
                                   lambda e, i=entry.id: self._remove(i)),
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER)], padding=tk.SPACE_4,
                    data=f"report-item-{entry.id}"))
            stale = [e for e in entries if e.stale_reasons]
            gate = [] if not stale else [wc.notice(
                ui, ui.t("reports.stale_block", count=len(stale)), "warning", actions=[
                    wc.check_line(ui, ui.t("reports.include_stale"), self.include_stale,
                                  on_change=lambda e: self._include(bool(e.control.value)),
                                  data="reports-include-stale")], data="reports-stale")]
            self._preview_text(self.report_text())
            self.hosted_now.append(self._preview)
            preview = wc.expansion(
                ui, wc.heading(ui, ui.t("reports.preview"), tk.TYPE_TITLE_S),
                [ft.Container(self._preview, padding=tk.SPACE_4)],
                key="reports-preview", opened=self.opened,
                subtitle=wc.caption(ui, ui.t("reports.preview_hint")), data="reports-preview")
            title = wc.text_field(ui, ui.t("reports.study_title"), self.study_title, width=480,
                                  on_change=self._set_title, data="reports-study-title")
            title.on_blur = title.on_submit = self._save_title
            body = [
                ft.Row([
                    title,
                    wc.dropdown(ui, ui.t("reports.language"),
                                [("en", "English"), ("lv", "Latviešu"), ("ru", "Русский")],
                                self.report_language(),
                                on_select=lambda e: self._set_language(e.control.value),
                                width=200, data="reports-language"),
                ], wrap=True, spacing=tk.SPACE_3),
                self.requirements.build(entries, self.report_language()),
                self._layout(),
                # One control, however many results there are. The preview below
                # is kept between renders (Issue #80); when a result left the
                # report it changed places, was frozen with the page, and the
                # next letter of the title raised (D38).
                ft.Column([*gate, *items], spacing=tk.SPACE_4,
                          horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                self._structure(),
                preview,
                wc.notice(ui, ui.t("reports.export_docx_note"), "neutral"),
            ]
        if self.feedback:
            body.append(wc.notice(ui, self.feedback[0], self.feedback[1], data="reports-feedback"))
        body.append(self.export.build())
        return app.constrained(ft.Column([header, *body, wc.caption(
            ui, session_note(app), data="reports-note")], spacing=tk.SPACE_4,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH), tk.READING_MAX_WIDTH + 240)

    # ------------------------------------------------- research report (36.6)
    def footer(self) -> ft.Control | None:
        """Stage 37.0b: the next action, below the page (design §7.9)."""
        return self.app.pages["project"].hypotheses.footer_for("reports")

    def report_language(self) -> str:
        return self.language or self.app.session.language

    def _set_language(self, value: str):
        self.app.session.update_report(language=value if value in ("en", "lv", "ru") else None)
        self.app.render()

    def _set_numbers(self, value: str):
        """The usual notation of the report's language is not kept as a
        choice, so the report follows its language when that changes."""
        chosen = value if value in STYLES and value != usual(self.report_language()) else None
        self.app.session.update_report(numbers=chosen)
        self.app.render()

    def _set_decimals(self, value: str):
        self.app.session.update_report(decimals=value if value == CALCULATED else None)
        self.app.render()

    def _set_figures(self, value: str):
        self.app.session.update_report(grey=value == "grey")
        self.app.render()

    # ------------------------------------------------- the Word pages (D37)
    def _layout(self) -> ft.Control:
        """How the report looks: numbers and their decimals (D34, D40), figures
        in colour or black and white (D38), and the pages of its Word file
        (margins, spacing and the place of a figure's title): a ready layout
        from a list, or the researcher's own values, whose fields are shown
        only then."""
        ui, layout, grey = self.app.ui, self.app.session.report.layout, self.app.session.report.grey
        guide = self.requirements.layout()
        name = rl.OWN if self.own_layout else self.requirements.layout_name()
        choices = [(key, ui.t(f"reports.layout.{key}.choice")) for key in (*rl.PRESETS, rl.OWN)]
        if guide is not None:
            choices.insert(0, ("guide", ui.t("reports.layout.guide.choice", **{
                part: rl.written(getattr(guide, part), ui.language)
                for part in ("left", "right", "spacing")})))
        rows = [ft.Row([
            wc.dropdown(ui, ui.t("reports.layout"), choices, name,
                        on_select=lambda e: self._set_layout(e.control.value), width=500,
                        data="reports-layout"),
            wc.dropdown(ui, ui.t("reports.figures"),
                        [(key, ui.t(f"reports.figures.{key}")) for key in ("colour", "grey")],
                        "grey" if grey else "colour",
                        on_select=lambda e: self._set_figures(e.control.value),
                        width=200, data="reports-figures"),
        ], wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3)]
        if name == rl.OWN:
            rows.append(ft.Row([
                *[self._margin_field(side, layout) for side in rl.SIDES],
                wc.dropdown(ui, ui.t("reports.layout.spacing"),
                            [(f"{value:g}", rl.written(value, ui.language)) for value in rl.SPACINGS],
                            f"{layout.spacing:g}", width=200, data="reports-spacing",
                            on_select=lambda e: self._change_layout(
                                spacing=float(e.control.value))),
                wc.dropdown(ui, ui.t("reports.layout.figure_title"),
                            [(place, ui.t(f"reports.layout.{place}")) for place in rl.PLACES],
                            layout.figure_title, width=240, data="reports-figure-title",
                            on_select=lambda e: self._change_layout(
                                figure_title=e.control.value)),
            ], wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3,
                vertical_alignment=ft.CrossAxisAlignment.START, data="reports-layout-own"))
            rows.append(self._type_fields(layout))
        rows.append(ft.Column([
            wc.caption(ui, ui.t(f"reports.layout.{name}.hint", **({
                "top": rl.written(layout.top, ui.language),
                "bottom": rl.written(layout.bottom, ui.language),
                "place": ui.t(f"reports.layout.{layout.figure_title}").lower(),
            } if name == "guide" else {})), data="reports-layout-hint"),
            *([wc.caption(ui, ui.t("reports.figures.hint"), data="reports-figures-hint")]
              if grey else [])], spacing=2, tight=True))
        return ft.Column([*rows, *self._numbers()], spacing=tk.SPACE_3)

    def _type_fields(self, layout) -> ft.Control:
        """The type, the alignment, the first line and the place of the page
        number, for the researcher's own layout (docs D54)."""
        ui, t = self.app.ui, self.app.ui.t

        def choice(name: str, kind: str, options, value, width: int, read=str):
            return wc.dropdown(ui, t(f"req.kind.{kind}"), options, value, width=width, data=f"reports-{name}",
                               on_select=lambda e: self._change_layout(**{name.replace("-", "_"): read(e.control.value)}))

        return ft.Row([
            choice("font", "font", [(font, font) for font in rl.FONTS], layout.font, 220),
            choice("size", "font_size", [(str(size), t("req.unit.pt", n=size)) for size in rl.SIZES],
                   str(layout.size), 150, int),
            choice("align", "alignment", [(key, t(f"req.value.{key}")) for key in rl.ALIGNMENTS], layout.align, 200),
            self._margin_field("indent", layout),
            choice("page-number", "page_number", [(key, t(f"req.value.{key}")) for key in rl.PAGE_NUMBERS],
                   layout.page_number, 240),
        ], wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3,
            vertical_alignment=ft.CrossAxisAlignment.START, data="reports-layout-type")

    def _numbers(self) -> list[ft.Control]:
        """How the report writes numbers: point or comma, and how many
        decimals; under them what that means, and the results that keep the
        numbers they were saved with."""
        ui, s = self.app.ui, self.app.session
        two = s.report.most_decimals is not None
        kept = [s.result_title(e) for e in s.report_entries()
                if two and id(e.run) in self._as_saved]
        return [ft.Row([
            wc.dropdown(ui, ui.t("reports.numbers"),
                        [(key, ui.t(f"reports.numbers.{key}")) for key in STYLES],
                        self.number_style().key,
                        on_select=lambda e: self._set_numbers(e.control.value),
                        width=260, data="reports-numbers"),
            wc.dropdown(ui, ui.t("reports.decimals"),
                        [(key, ui.t(f"reports.decimals.{key}")) for key in ("two", CALCULATED)],
                        s.report.decimals or "two",
                        on_select=lambda e: self._set_decimals(e.control.value),
                        width=260, data="reports-decimals"),
        ], wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3),
            wc.caption(ui, ui.t("reports.decimals.hint" if two else "reports.numbers_hint"),
                       data="reports-numbers-hint"),
            *([wc.notice(ui, ui.t("reports.decimals.kept", titles="; ".join(kept)), "warning",
                         data="reports-decimals-kept")] if kept else [])]

    def _margin_field(self, side: str, layout) -> ft.Control:
        ui, typed = self.app.ui, self._margins.get(side)
        field = wc.text_field(
            ui, ui.t(f"reports.layout.{side}"),
            rl.written(getattr(layout, side), ui.language) if typed is None else typed, width=170,
            on_change=lambda e: self._margins.update({side: e.control.value or ""}),
            data=f"reports-margin-{side}")
        field.on_blur = field.on_submit = self._margins_left
        if typed is not None and self._typed(side, typed) is None:
            field.error = ui.t("reports.layout.invalid_indent" if side == "indent" else "reports.layout.invalid")
        return field

    @staticmethod
    def _typed(side: str, text: str) -> float | None:
        return rl.indent(text) if side == "indent" else rl.margin(text)

    def leave_own_layout(self) -> None:
        """A ready layout takes the place of the values typed here."""
        self.own_layout, self._margins = False, {}

    def _set_layout(self, name: str):
        self.own_layout, self._margins = name == rl.OWN, {}
        layout = {**rl.PRESETS, "guide": self.requirements.layout()}.get(name)
        if layout is not None:
            self.app.session.update_report(layout=layout)
        self.app.render()

    def _change_layout(self, **values):
        self.app.session.update_report(
            layout=replace(self.app.session.report.layout, **values))
        self.app.render()

    def _keep_margins(self) -> bool:
        """What is typed and is a margin is kept (also before an export);
        whether anything was typed. The rest stays in its field, with the
        reason, and the last margin holds."""
        typed = dict(self._margins)
        margins = {side: value for side, text in typed.items()
                   if (value := self._typed(side, text)) is not None}
        for side in margins:
            del self._margins[side]
        self.app.session.update_report(
            layout=replace(self.app.session.report.layout, **margins))
        return bool(typed)

    def _margins_left(self, e=None) -> None:
        if self._keep_margins():
            self.app.render()

    def report_inputs(self):
        """What the fifteen-section report is written from: saved engine
        output and the researcher's own entries, nothing computed here."""
        import research_report as rr
        from project_store import library_versions

        app, s = self.app, self.app.session
        # Stage 37.0b (review D5): each result under the name of its own
        # specification (method, variables and options as it was run).
        from research_workflow import task_title

        entries = [s.as_reported(entry) for entry in s.report_entries()]        # D40
        language, wording = self.report_language(), self.wording().afresh()
        charts = Wording(language, wording.numbers)      # Chart Studio draws with it
        infos = [rr.result_info(entry, reviewed=entry.reviewed, note=entry.note, numbers=charts,
                                grey=s.report.grey,
                                task_title=task_title(language, entry.method or "",
                                                      entry.roles, entry.options)
                                if entry.task_id and entry.method else "")
                 for entry in entries]
        wording.unknown.update(charts.unknown)           # what a chart left in English counts too
        inputs = rr.ReportInputs(title=self.study_title, language=language,
                                 question=app.research_question(), results=infos,
                                 sections=frozenset(self.sections), numbers=wording.numbers,
                                 wording=wording, libraries=library_versions(),
                                 decimals=s.report.most_decimals)
        if app.projects.active:
            project = app.projects.project
            inputs.project = app.projects.info().title
            plan = project.plan()
            status = project.hypothesis_status() if plan else {}
            inputs.hypotheses = [{**h, "standing": status.get(h.get("id"), {}).get("standing"),
                                  "standing_known": status.get(h.get("id"), {}).get(
                                      "inferential_known", True)}
                                 for h in (plan or {}).get("plan", {}).get("hypotheses", [])]
            # Stage 37.0b: per hypothesis, the analyses and results that test
            # it, the recorded decisions and the open checks (saved data only).
            inputs.evidence = rr.hypothesis_evidence(s, project, entries)
            inputs.removed = rr.removed_hypotheses(
                project, [h.get("id") for h in inputs.hypotheses])
            # docs D55B: how many people were planned, and why.
            numbers = {h.get("id"): n for n, h in enumerate(inputs.hypotheses, start=1)}
            inputs.sample_plans = [(record, numbers.get(record.get("hypothesis")))
                                   for record in project.sample_plans()]
            inputs.grey = s.report.grey
            inputs.questionnaires = [q["title"] for q in project.questionnaires()]
            names = {d.id: d.name for d in project.datasets()}
            for dataset_id, name in names.items():
                for step in project.transformations(dataset_id):
                    inputs.transformations.append({"dataset": name, "kind": step["kind"],
                                                   "outputs": step["output_columns"]})
        inputs.came = self._came(entries, language)
        return inputs

    def _came(self, entries, language: str) -> list:
        """How the answers behind these results came (docs D57 S6, D56C)."""
        import sqlite3

        from survey_provenance import came

        app, project = self.app, self.app.projects.project
        datasets = [run.dataset_id for run in project.runs() if run.dataset_id and run.id in {e.record_id for e in entries}] if project is not None else []
        if project is not None and not datasets:
            return []
        found = []
        for survey_id in sorted(app.projects.surveys_of(dict.fromkeys(datasets))):
            try:
                found.append(came(app.survey_root, survey_id, language))
            except (OSError, ValueError, sqlite3.Error):
                continue                # the questionnaire is not on this computer
        return found

    async def write_figures(self, inputs) -> None:
        """Before a report is written, its figures are drawn once more for its
        pages (D39), from the results they belong to: as wide as the text,
        with letters of 10 points, with the report's words and numbers (D34,
        D35, D40) and in black and white if it has them so (D38). Their notes stand
        under them as text. A figure that cannot be drawn again is kept,
        without its colours in black and white; the report says so under it
        when its words are not the report's, and :meth:`small_letters` tells
        the researcher."""
        from figure_page import note_of
        from interpretation_docx import figure_room
        from report_docx import _studio_figure

        # Its own object: a word of a figure is not a sentence of the report.
        app, words = self.app, Wording(inputs.language, inputs.words().numbers)
        report = app.session.report
        grey, room = report.grey, figure_room(report.layout)
        waiting = [info for info in inputs.results if info.figure]
        if not waiting or "figures" not in inputs.sections:
            return

        app.status(app.t("reports.drawing"))
        for info in waiting:
            entry = app.session.result(info.id)
            if info.figure_from_studio:
                studio = entry and await asyncio.to_thread(_studio_figure, entry, words, grey, room)
                info.figure = studio[0] if studio else info.figure
                continue
            figure = None if entry is None else await app.projects.redrawn(
                entry, words, grey=grey, page=room, decimals=report.most_decimals)
            info.figure_kept = figure is None and words.changes
            info.figure_note = note_of(figure) if figure else ""
            info.figure = figure or (grey_png(info.figure) if grey else info.figure)
        app.status("")

    def small_letters(self, inputs) -> str:
        """After a report is written: which of its figures have letters smaller
        than the guide of the chosen programme asks for, or than APA's 8
        points without one. "" when none has."""
        from figure_page import LETTERS
        from interpretation_docx import letters_in

        if "figures" not in inputs.sections:
            return ""
        report = self.app.session.report
        least = LETTERS if report.programme else 8.0
        small = [self.app.session.result_title(self.app.session.result(info.id))
                 for info in inputs.results
                 if info.figure and letters_in(info.figure, report.layout) < least]
        return self.app.t("reports.small_letters", size=f"{least:g}",
                          titles="; ".join(small)) if small else ""

    def _structure(self) -> ft.Control:
        """The fifteen sections: what each will contain, each can be left out."""
        import research_report as rr

        ui = self.app.ui
        plan = rr.plan_report(self.report_inputs())
        present = {section.key: len(section.items) for section in plan.sections}
        language = self.report_language()
        rows = []
        if language != ui.language:
            # Stage 37 (D11): each section is named as the report will name it;
            # say so, so that two languages on one line are not a surprise.
            from user_settings import LANGUAGE_NAMES

            rows.append(wc.caption(ui, ui.t("reports.section_names",
                                            name=LANGUAGE_NAMES.get(language, language)),
                                   data="reports-section-language"))
        for number, key in enumerate(rr.SECTIONS, start=1):
            label = f"{number}. {rr.text(language, key)}"
            if key == "title":
                rows.append(wc.caption(ui, label + " · " + ui.t("reports.section_title")))
                continue
            # "1 part", "2 parts" (D11: never "1 parts"), in the interface language.
            state = (count_text(ui.language, present[key], "parts") if key in present
                     else ui.t("reports.section_empty") if key in self.sections
                     else ui.t("reports.section_off"))
            rows.append(wc.check_line(ui, f"{label} · {state}", key in self.sections,
                                      on_change=lambda e, k=key: self._toggle_section(
                                          k, bool(e.control.value)),
                                      data=f"reports-section-{key}"))
        notes = []
        if len(plan.versions) > 1:
            notes.append(wc.notice(ui, ui.t("reports.versions", count=len(plan.versions)),
                                   "warning", data="reports-versions"))
        return wc.card(ui, [wc.caption(ui, ui.t("reports.structure_hint")), *rows, *notes],
                       title=ui.t("reports.structure"), data="reports-structure")

    def _toggle_section(self, key: str, value: bool):
        left_out = set(self.app.session.report.sections_off)
        (left_out.discard if value else left_out.add)(key)
        self.app.session.update_report(sections_off=frozenset(left_out))
        self.app.render()

    def _preview_text(self, value: str) -> ft.Text:
        """The preview text: one control kept between renders (made again
        only for another language, theme or text size), so that typing the
        title changes it in place without rebuilding the page."""
        ui = self.app.ui
        look = (ui.language, ui.p, ui.size(13))
        if self._preview is None or self._preview_look != look:
            self._preview = wc.text(ui, value, tk.TYPE_BODY, selectable=True,
                                    data="reports-preview-text")
            self._preview_look = look
        else:
            wc.set_text(self._preview, value)
        return self._preview

    def _set_title(self, e):
        """The preview shows the title as it will be exported. It is updated
        in place: re-rendering the page on every keystroke is not needed.
        The title is kept in the session at once and saved in the project
        when the field is left (and before an export or the project closes),
        so typing does not log every keystroke. Issue #80: the preview is a
        hosted control, never frozen; a page-wide ``page.update()`` does not
        reach it inside the frozen page, ``update_hosted`` does."""
        self.app.session.update_report(title=e.control.value or "", save=False)
        self._show_preview()

    def _show_preview(self) -> None:
        if self._preview is not None and any(c is self._preview for c in self.hosted_now):
            wc.set_text(self._preview, self.report_text())
            self.app.update_hosted(self._preview)

    def _save_title(self, e=None):
        self.app.session.notify("report_settings")

    def _include(self, value: bool):
        self.include_stale = value
        self.app.render()

    def _show(self, entry_id: int):
        self.app.session.selected_result = entry_id
        self.app.navigate("results")

    def _move(self, entry_id: int, step: int):
        self.app.session.move_in_report(entry_id, step)
        self.app.render()

    def _remove(self, entry_id: int):
        self.app.session.toggle_report(entry_id)
        self.app.render()

    async def _export_docx(self, e=None):
        """One editable Word document with every result in report order (#42)."""
        import app_identity
        import report_docx

        app = self.app
        if self._blocked():
            return
        import research_report as rr

        self._save_title()          # the report is written with the settings saved
        self._keep_margins()
        await self.written_again()
        inputs = self.report_inputs()
        await self.write_figures(inputs)
        plan = rr.plan_report(inputs)
        version, page_layout = app_identity.build_info().version, app.session.report.layout

        def write(path):
            document = report_docx.build_research_docx(plan, version=version,
                                                       page_layout=page_layout)
            return report_docx.save_report_docx(path, document)

        outcome = await app.save_file(app.t("reports.export_docx"),
                                      report_docx.default_file_name(inputs.title or inputs.project),
                                      "docx", write)
        if outcome.saved:
            self._exported("docx")
        small = self.small_letters(inputs) if outcome.saved else ""
        self.feedback = (" ".join(filter(None, (outcome.message, small))), outcome.tone)
        app.render()

    def _exported(self, kind: str) -> None:
        """Stage 37.0a: the project remembers that the report, with the
        results it holds now, was exported (the next action uses it)."""
        from project_store import ProjectError

        app = self.app
        if not app.projects.active:
            return
        runs = [e.record_id for e in app.session.report_entries() if e.record_id]
        try:
            app.projects.project.record_report_export(runs, kind, app.session.report.to_dict())
        except (ProjectError, OSError):
            pass        # the file is written; only the next-action hint is not updated

    async def _export(self, e=None):
        app = self.app
        if self._blocked():
            return
        self._save_title()
        await self.written_again()
        text = self.report_text()

        def write(path):
            path.write_text(text, encoding="utf-8")
            return path

        outcome = await app.save_file(app.t("reports.export_txt"), "research_report.txt",
                                      "txt", write)
        if outcome.saved:
            self._exported("txt")
        self.feedback = (outcome.message, outcome.tone)
        app.render()
