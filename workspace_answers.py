"""The questions with several answers on the Data page (docs D42).

``response_sets`` holds the logic. Here the researcher says which columns are
one question, what their codes mean and what a row without a selection means,
confirms it, and counts the answers:

* columns that look like one question, and cells that hold several answers,
  are offered; nothing becomes a question before the researcher has compared
  and confirmed it, also when it came from an SPSS file;
* a rule for empty rows, for rows of "not selected" and for incomplete rows is
  asked for only where the table has such rows, with their number;
* a change of what was confirmed takes the confirmation back, and says so;
* **Count the answers** calculates every confirmed question as a normal
  stored result (Results, the Word report, the workbook).

The definitions belong to the session (``session.response_sets``) and, with a
project open, to the project.
"""

from __future__ import annotations

import asyncio
from dataclasses import replace

import flet as ft

from questionnaire_logic import SIGNS
import response_sets as rs
from same_look import look
import workspace_components as wc
import workspace_tokens as tk
import workspace_variables as wv

PANEL = "answers-columns"
METHOD = "multiple_response"
LOOKED_AT = 5000                # rows read to suggest a question; the count reads all
SHOWN_CODES = 12
MANY = 0.2                      # this share of rows without an answer: were all asked?


def roles_of(definition: rs.ResponseSet, group: str | None = None) -> dict:
    """The columns of a question as the roles of its analysis; for each group
    of ``group`` too, unless the question itself is about that column."""
    asked = {"asked": definition.asked["column"]} if definition.asked else {}
    by = {"group": group} if group and group not in definition.used_columns() else {}
    return {"items": list(definition.columns), **asked, **by}


def options_of(definition: rs.ResponseSet, options: dict | None = None) -> dict:
    from workspace_methods import ANSWERS_SET, METHODS, default_options

    return {**default_options(METHODS[METHOD]), **(options or {}),
            ANSWERS_SET: definition.to_json()}


def definition_rows(ui, text: str) -> list[tuple[str, str]]:
    """What a result was counted with, in the interface's language: for its
    provenance."""
    d = rs.ResponseSet.from_json(text)
    empty = ui.t("answers.code.empty")
    if d.kind == rs.DICHOTOMY:
        answers = "; ".join(f"{a.label} ({a.column})" for a in d.answers)
        codes = [f"{ui.t('answers.selected')} "
                 f"{ui.t('answers.code.any') if d.selected == rs.ANYTHING else d.selected}",
                 f"{ui.t('answers.unselected')} {d.unselected or empty}"]
    else:
        answers = "; ".join(f"{a.code} = {a.label}" for a in d.answers)
        codes = [", ".join(d.columns)]
    if d.missing:
        codes.append(f"{ui.t('answers.missing')}: {', '.join(d.missing)}")
    rules = [("empty", f"answers.means.{d.empty}")]
    if d.kind == rs.DICHOTOMY and d.unselected:
        rules = [("nothing", f"answers.means.{d.nothing}"), *rules,
                 ("partial", f"answers.partial.{d.partial}")]
    found = [(ui.t("answers.label"), d.label), (ui.t("answers.answers"), answers),
             (ui.t("answers.codes"), "; ".join(codes)),
             (ui.t("answers.rules"), "; ".join(f"{ui.t(f'answers.rule.{name}')}: {ui.t(means)}"
                                               for name, means in rules))]
    if d.none_answer:
        found.append((ui.t("answers.none"), d.none_label()))
    if d.asked:
        value = d.asked["value"]
        value = ", ".join(map(str, value)) if isinstance(value, (list, tuple)) else value
        sign = SIGNS.get(d.asked["operator"], "=")
        found.append((ui.t("answers.asked"), f"{d.asked['column']} {sign} {value}"))
    return found


class AnswersCard:
    def __init__(self, app):
        self.app = app
        self.editing: int | None = None
        self.choosing = False            # the list of columns is open
        self.filters: dict[str, str] = {}
        self.messages: list[tuple[str, str]] = []
        self.running = False
        self.group = ""                  # also count for each group of this variable
        self.ways: dict[str, dict] = {}  # {column: answers written in several ways}: to be decided
        self._facts: dict = {}           # what the table says about a definition
        self._offers: tuple | None = None
        self._shown: tuple = ()          # what the last render showed beside the fields
        self._loaded_for = object()
        self.opened: set[str] = set()

    # ------------------------------------------------------------ the session
    @property
    def definitions(self) -> list[rs.ResponseSet]:
        return self.app.session.response_sets

    def _load(self) -> None:
        """Another project or dataset: nothing is being edited any more."""
        projects = self.app.projects
        marker = (projects.generation, projects.info().id if projects.active else None)
        if marker != self._loaded_for:
            self._loaded_for = marker
            self.editing, self.messages, self.filters = None, [], {}
            self._facts, self._offers, self.ways = {}, None, {}
        if self.editing is not None and self.editing >= len(self.definitions):
            self.editing = None

    def _keep(self, definitions) -> None:
        """The new definitions, in the session and its project."""
        self.app.session.set_response_sets(definitions)

    def _set(self, index: int, definition: rs.ResponseSet) -> None:
        self._keep([definition if i == index else d for i, d in enumerate(self.definitions)])
        self.app.render()

    def _add(self, definition: rs.ResponseSet | None = None) -> None:
        self._keep([*self.definitions, definition or rs.ResponseSet()])
        self.editing = len(self.definitions) - 1
        self.filters, self.messages = {}, []
        self.choosing = len(self.definitions[-1].columns) < 2
        self.app.request_focus("answers-label")       # in this render (Issue #80)
        self.app.render()

    def _edit(self, index: int) -> None:
        self.editing = None if self.editing == index else index
        self.filters = {}
        self.choosing = len(self.definitions[index].columns) < 2
        self._trimmed()
        self.app.render()

    def _remove(self, index: int) -> None:
        self.editing = None
        self._keep([d for i, d in enumerate(self.definitions) if i != index])
        self.app.render()

    # ------------------------------------------------------------------ typing
    # As for the scales (SAI Phase 1, N3): a keystroke changes the definition,
    # and the page is built again only when what it shows beside the field
    # changes. The field is trimmed and kept in the project when it is left.
    def _typed(self, index: int, definition: rs.ResponseSet) -> None:
        self.app.session.response_sets = [
            definition if i == index else d for i, d in enumerate(self.definitions)]
        if self._signature() != self._shown:
            self.app.render()

    def _signature(self) -> tuple:
        return tuple((tuple(key for key, _ in self.facts(d)[0]), d.holds)
                     for d in self.definitions)

    def _trimmed(self) -> None:
        def clean(d):
            # The words of a questionnaire are its own: a space in them can be
            # all that tells two answers apart (docs D56B.2).
            tidy = str.strip if d.source == "questionnaire" else lambda text: " ".join(text.split())
            made = replace(d, name=d.name.strip(), label=" ".join(d.label.split()), answers=tuple(
                replace(a, label=tidy(a.label)) for a in d.answers))
            return d if made == d else made
        self._keep([clean(d) for d in self.definitions])

    def _commit(self, e=None) -> None:
        self._trimmed()
        self.app.render()

    def _missing(self, index: int, value: str) -> None:
        d = self.definitions[index]
        codes = tuple(dict.fromkeys(code for part in (value or "").replace(";", ",").split(",")
                                    if (code := part.strip())))
        self._typed(index, replace(d, missing=codes))

    def _missing_left(self, index: int) -> None:
        """For mentions a code for "no answer" is no answer of the list."""
        d = self.definitions[index]
        if d.kind == rs.CATEGORY:
            d = self._with_columns(d, d.columns)
        self._set(index, d)

    def _answer_label(self, index: int, code: str, value: str) -> None:
        d = self.definitions[index]
        self._typed(index, replace(d, answers=tuple(
            replace(a, label=value or "") if a.code == code else a for a in d.answers)))

    # ------------------------------------------------------------- the columns
    def _labels(self) -> tuple[dict, dict]:
        variables = self.app.session.variables
        return ({name: info.label for name, info in variables.items() if info.label},
                {name: info.value_label_map for name, info in variables.items()})

    def _with_columns(self, d: rs.ResponseSet, columns) -> rs.ResponseSet:
        """The definition for these columns. While it is not confirmed, the
        codes are read from the columns, and a name and a question are taken
        from them if there are none."""
        df = self.app.session.df
        labels, value_labels = self._labels()
        order = {str(name): at for at, name in enumerate(df.columns)}
        columns = sorted((str(c) for c in columns), key=lambda name: order.get(name, len(order)))
        if d.kind == rs.DICHOTOMY and not d.confirmed:
            pair = rs.dichotomy_codes([df[c] for c in columns if c in df.columns])
            if pair is not None:
                d = replace(d, selected=pair[0], unselected=pair[1])
        d = rs.with_columns(d, columns, df, labels, value_labels)
        if len(columns) > 1 and not (d.name and d.label):
            stem = rs.common_name(columns, labels)
            taken = [other.name for other in self.definitions]
            d = replace(d, name=d.name or rs.identifier(stem or columns[0], taken),
                        label=d.label or rs.question_of(columns, labels))
        return d

    def _columns(self, index: int, names) -> None:
        self._set(index, self._with_columns(self.definitions[index], names))

    def _toggle(self, index: int, name: str, value: bool) -> None:
        chosen = [c for c in self.definitions[index].columns if c != name]
        self._columns(index, [*chosen, name] if value else chosen)

    def _kind(self, index: int, kind: str) -> None:
        d = replace(self.definitions[index], kind=kind, answers=(), none_answer="")
        self._set(index, self._with_columns(d, d.columns))

    def _value(self, index: int, name: str, value) -> None:
        self._set(index, replace(self.definitions[index], **{name: value or ""}))

    # --------------------------------------------------------------- who was asked
    def _asked_column(self, index: int, name: str) -> None:
        rule = {"column": name, "operator": "in", "value": []} if name else None
        self._set(index, replace(self.definitions[index], asked=rule))

    def _asked_value(self, index: int, code: str, value: bool) -> None:
        d = self.definitions[index]
        codes = [c for c in d.asked["value"] if c != code] + ([code] if value else [])
        self._set(index, replace(d, asked={**d.asked, "value": sorted(codes)}))

    def _confirm(self, index: int, value: bool) -> None:
        """The researcher's confirmation. It says with it that the columns hold
        codes, so those without a confirmed level are nominal."""
        s, d = self.app.session, self.definitions[index]
        if value:
            for name in d.columns:
                if name in s.variables and s.variables[name].confirmed == "unknown":
                    s.confirm_level(name, "nominal", "answers")
        self._set(index, d.confirm(value))

    def _query(self, text: str) -> None:
        self.filters[PANEL] = text
        self.app.render()

    def _choose_columns(self) -> None:
        self.choosing = not self.choosing
        self.app.render()

    def _expand(self, value: bool) -> None:
        self.filters[f"{PANEL}:all"] = "1" if value else ""
        self.app.render()

    # ------------------------------------------------------- what the table says
    def facts(self, d: rs.ResponseSet) -> tuple[list, rs.Tally | None]:
        """(what is still to settle, the count of the people) of a definition."""
        df = self.app.session.df
        table = (id(df), None if df is None else df.shape)
        if self._facts.get("table") != table:
            self._facts = {"table": table}
        key = d.to_json()
        if key not in self._facts:
            found = rs.problems(d, df)
            blocking = {"answers.need.columns", "answers.need.present", "answers.need.selected",
                        "answers.need.answers", "answers.need.asked"}
            count = rs.tally(df, d) if df is not None and \
                not blocking & {key for key, _ in found} else None
            if len(self._facts) > 200:
                self._facts = {"table": table}
            self._facts[key] = found, count
        found, count = self._facts[key]
        same = [o for o in self.definitions if o.name.casefold() == d.name.casefold()]
        if d.name and len(same) > 1:            # SPSS and the exports know it by its name
            found = [*found, ("answers.need.taken", {"name": d.name})]
        return found, count

    def ready(self) -> list[rs.ResponseSet]:
        """The confirmed questions that can be counted on this table."""
        if not self.app.session.has_data:
            return []
        return [d for d in self.definitions if d.holds and not self.facts(d)[0]]

    def offers(self) -> tuple[list[rs.ResponseSet], dict]:
        """(columns that look like one question, columns with several answers
        in one cell) that no definition has yet."""
        s = self.app.session
        taken = {column for d in self.definitions for column in d.columns}
        key = (id(s.df), s.df.shape, frozenset(taken))
        if self._offers is None or self._offers[0] != key:
            labels, _ = self._labels()
            rows = s.df.head(LOOKED_AT)
            known = {name for d in self.app.pages["data"].scales.definitions for name in d.items}
            ids = {name for name, info in s.variables.items() if "id" in (info.suggested,
                                                                          info.confirmed)}
            cells = {name: separator for name, separator in rs.splittable(rows).items()
                     if name not in taken | ids and not self._was_split(name)}
            self._offers = key, rs.propose(rows, labels, taken | known | ids | set(cells)), cells
        return self._offers[1:]

    def _was_split(self, name: str) -> bool:
        """Whether the columns made from this one are in the table already."""
        stem = rs.identifier(name, ())
        return any(d.columns and d.columns[0].startswith(f"{stem}_") and d.name == stem
                   for d in self.definitions)

    # ----------------------------------------------------------------- actions
    def _split(self, name: str, separator: str, together: bool | None = None) -> None:
        """``together``: what the researcher said about answers that are
        written in several ways which look the same; it is asked first."""
        s = self.app.session
        label = s.variables[name].label or name
        ways = rs.written_ways(s.df[name], separator) if together is None else {}
        if ways:
            self.ways[name] = ways
            self.app.render()
            return
        try:
            frame, record, made = rs.split_answers(s.df, name, separator, label=label, together=together)
        except ValueError as error:
            self.messages = [(self.app.t("answers.split_failed", name=name, error=error), "danger")]
            self.app.render()
            return
        self.ways.pop(name, None)
        taken = [d.name for d in self.definitions]
        made = replace(made, name=rs.identifier(made.name, taken))
        s.add_prepared_columns(frame, [record])
        self._keep([*self.definitions, made])
        self.editing, self.choosing = len(self.definitions) - 1, False
        self.messages = [(self.app.t("answers.split_done", count=len(made.columns), name=name),
                          "success")]
        self.app.render()

    async def _count_all(self, e=None) -> None:
        app, s = self.app, self.app.session
        self._trimmed()
        ready = [d for d in self.ready() if self.latest_result(d) is None]
        if not ready or self.running:
            return
        self.running, self.messages = True, []      # not the words about what was counted before
        app.render()
        started = (app.projects.generation, id(s.df))
        from workspace_methods import METHODS, run_method

        spec = METHODS[METHOD]
        confirms = {c.key: True for c in spec.confirmations}

        def calculate():
            out = []
            for d in ready:
                try:
                    out.append((d, run_method(METHOD, s, self.roles(d), options_of(d), confirms),
                                None))
                except Exception as error:      # one question's failure does not stop the others
                    out.append((d, None, error))
            return out

        try:
            done = await asyncio.to_thread(calculate)
        finally:
            self.running = False
        if (app.projects.generation, id(s.df)) != started:
            self.messages = [(app.t("run.discarded"), "warning")]
            app.render()
            return
        messages = []
        for d, run, error in done:
            if run is None:
                messages.append((app.t("answers.count_failed", name=d.label or d.name,
                                       error=error), "danger"))
                continue
            s.add_result(run, [c.label for c in spec.confirmations], method=METHOD,
                         roles=self.roles(d), options=options_of(d), confirms=dict(confirms))
        counted = len(done) - len(messages)
        if counted:
            messages.insert(0, (app.t("answers.counted", count=counted), "success"))
            app.status(messages[0][0], "success")
        self.messages = messages
        app.render()

    def latest_result(self, d: rs.ResponseSet):
        """The newest result of exactly this definition, for the groups chosen,
        on the table on screen."""
        from workspace_methods import ANSWERS_SET

        s, text, group = self.app.session, d.to_json(), self.roles(d).get("group")
        for entry in reversed(s.results):
            if entry.method == METHOD and (entry.options or {}).get(ANSWERS_SET) == text and \
                    ((entry.roles or {}).get("group") or None) == group and \
                    (entry.provenance or {}).get("dataset_sha256") == s.dataset_sha256():
                return entry
        return None

    # ----------------------------------------------------------- for each group
    def groupings(self) -> list[str]:
        """The variables that can divide the people: a confirmed level of
        categories, few enough groups, and no column of a question."""
        from workspace_methods import CATEGORICAL

        s = self.app.session
        taken = {column for d in self.definitions for column in d.columns}
        return [name for name, info in s.variables.items()
                if info.confirmed in CATEGORICAL and 1 < info.distinct <= rs.MAX_GROUPS
                and name not in taken]

    def roles(self, d: rs.ResponseSet) -> dict:
        return roles_of(d, self.group if self.group in self.groupings() else None)

    def _by_group(self, name: str) -> None:
        self.group, self.messages = name, []         # for these groups nothing is counted yet
        self.app.render()

    def _group_choice(self) -> ft.Control:
        ui, names = self.app.ui, self.groupings()
        if not names:
            return wc.caption(ui, ui.t("answers.by_groups.hint"), data="answers-by-groups-hint")
        return wc.dropdown(
            ui, ui.t("answers.by_groups"),
            [("-", ui.t("answers.by_groups.none")), *((name, name) for name in names)],
            self.group if self.group in names else "-",
            on_select=lambda e: self._by_group("" if e.control.value == "-" else e.control.value),
            width=300, data="answers-by-groups")

    def _open_result(self, entry_id: int) -> None:
        self.app.session.selected_result = entry_id
        self.app.navigate("results")

    def _joined(self) -> list[str]:
        """Questions whose answers this table of responses counted together."""
        from survey_storage import get_survey, joined_in

        s = self.app.session
        if not s.dataset_survey_id or not any(d.source == "questionnaire" for d in self.definitions):
            return []
        try:
            return joined_in(get_survey(self.app.survey_root, s.dataset_survey_id), self.definitions)
        except (OSError, ValueError):
            return []                           # the questionnaire is not here any more

    # ----------------------------------------------------------------- render
    def build(self) -> ft.Control:
        self._load()
        self._shown = self._signature()
        ui = self.app.ui
        content: list[ft.Control] = [
            wc.notice(ui, ui.t("answers.joined", label=label, button=ui.t("q.analyze_responses")),
                      "warning", data="answers-joined") for label in self._joined()]
        for index, definition in enumerate(self.definitions):
            content.append(self._row(index, definition))
            if index == self.editing:
                content.append(self._editor(index, definition))
        for message, tone in self.messages:
            content.append(wc.notice(ui, message, tone, data="answers-message"))
        if self.editing is None:
            content += self._offered()
        waiting = [d for d in self.ready() if self.latest_result(d) is None]
        if self.ready():
            content.append(self._group_choice())
        actions = [wc.button(ui, ui.t("answers.add"), wc.handler(self._add), icon=ft.Icons.ADD,
                             data="answers-add")]
        if self.definitions:
            actions.append(wc.button(
                ui, ui.t("answers.count_all", count=len(waiting)), self._count_all,
                kind="primary" if waiting else "secondary", icon=ft.Icons.BAR_CHART,
                disabled=not waiting or self.running,
                tooltip=None if self.ready() else ui.t("answers.count_none"),
                data="answers-count"))
        return wc.card(ui, content, title=ui.t("answers.title"),
                       description=ui.t("answers.body"), actions=actions, data="answers-card")

    def _offered(self) -> list[ft.Control]:
        """What looks like a question with several answers and is none yet."""
        ui = self.app.ui
        groups, cells = self.offers()
        parts: list[ft.Control] = []
        if groups:
            shown, rest = wc.first_of(ui, groups, 12, key="answers-suggest-rest", opened=self.opened, render=self.app.render)
            parts.append(wc.section_label(ui, ui.t("answers.suggest")))
            parts.append(ft.Row([wc.button(
                ui, ui.t("answers.suggest_row", first=d.columns[0], last=d.columns[-1],
                         count=len(d.columns)),
                lambda e, made=d: self._add(self._offered_set(made)), icon=ft.Icons.PLAYLIST_ADD,
                data=f"answers-suggest-{d.columns[0]}") for d in shown],
                wrap=True, spacing=tk.SPACE_2, run_spacing=tk.SPACE_2, data="answers-suggested"))
            parts += rest
        if cells:
            parts.append(wc.section_label(ui, ui.t("answers.split")))
            names, rest = wc.first_of(ui, list(cells.items()), 6, key="answers-split-rest", opened=self.opened, render=self.app.render)
            for name, separator in names:
                found = rs.answers_in(self.app.session.df[name].head(LOOKED_AT), separator)
                shown = ", ".join(list(found)[:6]) + (" …" if len(found) > 6 else "")
                if name in self.ways:
                    parts.append(self._which_ways(name, separator))
                    continue
                parts.append(ft.Row([
                    wc.text(ui, ui.t("answers.split_row", name=name, answers=shown), tk.TYPE_BODY),
                    wc.button(ui, ui.t("answers.split_use"),
                              lambda e, n=name, sign=separator: self._split(n, sign),
                              icon=ft.Icons.VIEW_COLUMN_OUTLINED, data=f"answers-split-{name}")],
                    wrap=True, spacing=tk.SPACE_3))
            parts += rest
        return parts

    def _which_ways(self, name: str, separator: str) -> ft.Control:
        """One answer or several: the program does not decide it."""
        ui = self.app.ui
        shown = "; ".join(f"“{look(usual)}” ({len(forms)})" for usual, forms in self.ways[name].items())
        return ft.Column([
            wc.notice(ui, ui.t("answers.split_ways", name=name, answers=shown), "warning",
                      data=f"answers-ways-{name}"),
            ft.Row([wc.button(ui, ui.t(f"answers.split_{how}"),
                              lambda e, one=together: self._split(name, separator, one),
                              kind="primary" if together else "secondary", data=f"answers-{how}-{name}")
                    for how, together in (("together", True), ("apart", False))],
                   wrap=True, spacing=tk.SPACE_2)], spacing=tk.SPACE_2)

    def _offered_set(self, d: rs.ResponseSet) -> rs.ResponseSet:
        return replace(d, name=rs.identifier(d.name, [other.name for other in self.definitions]))

    def _status(self, d: rs.ResponseSet) -> tuple[str, str]:
        ui = self.app.ui
        problems, count = self.facts(d)
        if problems:
            key, values = problems[0]
            return ui.t(key, **values), "warning"
        if not d.holds:
            return ui.t("answers.stale" if d.confirmed else "answers.state.confirm"), "warning"
        entry = self.latest_result(d)
        if entry is not None:
            result = entry.run.result
            return ui.t("answers.state.counted", answered=result.quantity("respondents").text(),
                        responses=result.quantity("responses").text()), "success"
        return ui.t("answers.state.ready", answered=count.answered, asked=count.asked), "info"

    def _row(self, index: int, d: rs.ResponseSet) -> ft.Control:
        ui = self.app.ui
        facts = ui.t(f"answers.facts.{d.kind}", answers=len(d.answers), columns=len(d.columns))
        if d.source in ("spss", "codebook", "questionnaire"):
            facts += " · " + ui.t(f"answers.source.{d.source}")
        state, tone = self._status(d)
        buttons = [wc.button(ui, ui.t("scales.close") if index == self.editing
                             else ui.t("scales.edit"), lambda e, i=index: self._edit(i),
                             kind="quiet", icon=ft.Icons.EDIT_OUTLINED,
                             data=f"answers-edit-{index}"),
                   wc.button(ui, ui.t("scales.remove"), lambda e, i=index: self._remove(i),
                             kind="quiet", icon=ft.Icons.DELETE_OUTLINE,
                             data=f"answers-remove-{index}")]
        entry = self.latest_result(d) if not self.facts(d)[0] else None
        if entry is not None:
            buttons.insert(0, wc.button(ui, ui.t("scales.open_result"),
                                        lambda e, i=entry.id: self._open_result(i), kind="quiet",
                                        icon=ft.Icons.OPEN_IN_NEW, data=f"answers-result-{index}"))
        color = {"success": ui.p.success, "warning": ui.p.warning}.get(tone, ui.p.text_secondary)
        return ft.Container(ft.Column([
            ft.Row([wc.text(ui, d.label or ui.t("answers.unnamed"), tk.TYPE_LABEL,
                            weight=ft.FontWeight.W_600), wc.caption(ui, facts)],
                   wrap=True, spacing=tk.SPACE_3),
            wc.text(ui, state, tk.TYPE_CAPTION, color=color, data=f"answers-state-{index}"),
            ft.Row(buttons, wrap=True, spacing=tk.SPACE_1),
        ], spacing=tk.SPACE_1), padding=tk.SPACE_3, border=ft.Border.all(1, ui.p.border),
            border_radius=ui.radius("control"), data=f"answers-row-{index}",
            key=f"answers-row-{index}")

    # ------------------------------------------------------------- the editor
    def _editor(self, index: int, d: rs.ResponseSet) -> ft.Control:
        from workspace_methods import METHODS
        from workspace_text import label as engine_label

        ui, s = self.app.ui, self.app.session
        role = METHODS[METHOD].roles[0]
        offered, left_out = wv.offered_variables(s, role, {})
        label = wc.text_field(ui, ui.t("answers.label"), d.label, width=520,
                              on_change=lambda e: self._typed(index, replace(
                                  self.definitions[index], label=e.control.value or "")),
                              data="answers-label", hint=ui.t("answers.label_hint"))
        name = wc.text_field(ui, ui.t("answers.name"), d.name, width=230,
                             on_change=lambda e: self._typed(index, replace(
                                 self.definitions[index], name=e.control.value or "")),
                             data="answers-name", hint=ui.t("answers.name_hint"))
        label.key, name.key = "answers-label", "answers-name"
        label.on_blur = name.on_blur = wc.handler(self._commit)
        parts: list[ft.Control] = [ft.Row([label, name], wrap=True, spacing=tk.SPACE_3)]
        parts.append(wc.section_label(ui, ui.t("answers.kind")))
        parts.append(ft.Row([wc.segmented(
            ui, [(kind, ui.t(f"answers.kind.{kind}")) for kind in rs.KINDS], d.kind,
            lambda value: self._kind(index, value), data="answers-kind", wrap=True)], wrap=True))
        parts.append(wc.caption(ui, ui.t("answers.kind_body")))
        parts += self._column_choice(index, d, role, offered, left_out)
        present = [c for c in d.columns if c in s.df.columns]
        if len(present) > 1:
            counts = {c: rs.counted(s.df[c]) for c in present}
            parts += self._codes(index, d, counts)
            parts += self._answers(index, d, counts)
            parts += self._rules(index, d)
        problems, count = self.facts(d)
        if count is not None:
            parts.append(wc.text(ui, ui.t(
                "answers.preview", rows=count.rows, asked=count.asked, no_answer=count.no_answer,
                incomplete=count.incomplete, answered=count.answered, nothing=count.nothing),
                tk.TYPE_BODY, data="answers-preview"))
        if problems:
            parts.append(wc.text(ui, "\n".join("• " + ui.t(k, **v) for k, v in problems),
                                 tk.TYPE_CAPTION, color=ui.p.text_secondary,
                                 data="answers-problems"))
        if d.confirmed and not d.holds:
            parts.append(wc.text(ui, ui.t("answers.stale"), tk.TYPE_CAPTION, color=ui.p.warning,
                                 data="answers-stale"))
        parts.append(wc.check_line(
            ui, engine_label(ui.language, METHODS[METHOD].confirmations[0].label), d.holds,
            on_change=lambda e: self._confirm(index, bool(e.control.value)),
            data="answers-confirm", disabled=bool(problems)))
        parts.append(wc.caption(ui, ui.t("answers.levels")))
        return ft.Container(ft.Column(parts, spacing=tk.SPACE_3,
                                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                            padding=tk.SPACE_4, bgcolor=ui.p.surface_alt,
                            border_radius=ui.radius("control"), data="answers-editor",
                            key=f"answers-editor-{index}")

    def _column_choice(self, index: int, d: rs.ResponseSet, role, offered, left_out) -> list:
        """The list of the columns; closed once the question has its columns,
        so that the codes and the answers are in sight."""
        ui, s = self.app.ui, self.app.session
        switch = wc.button(ui, ui.t("answers.columns_done" if self.choosing
                                    else "answers.columns_change"),
                           wc.handler(self._choose_columns), kind="quiet",
                           icon=ft.Icons.EXPAND_LESS if self.choosing else ft.Icons.CHECKLIST,
                           data="answers-columns-switch")
        if not self.choosing:
            return [ft.Row([wc.text(ui, ui.t("answers.columns_now", names=", ".join(d.columns)),
                                    tk.TYPE_BODY, data="answers-columns-now"), switch],
                           wrap=True, spacing=tk.SPACE_3)]
        panel = wv.role_panel(
            ui, key=PANEL, title=ui.t("answers.columns"), offered=offered, left_out=left_out,
            chosen=list(d.columns), query=self.filters.get(PANEL, ""), allowed=role.levels,
            label=lambda n: n + (f" · {info.label}" if (info := s.variables.get(n)) and info.label
                                 else ""),
            on_toggle=lambda n, v: self._toggle(index, n, v),
            on_add=lambda names: self._columns(index, wv.merged(
                list(self.definitions[index].columns), names)),
            on_remove=lambda names: self._columns(index, [
                n for n in self.definitions[index].columns if n not in set(names)]),
            on_query=self._query, order=list(s.variables),
            quick=[wc.button(ui, ui.t("pick.clear"), lambda e: self._columns(index, []),
                             kind="quiet", icon=ft.Icons.CLEAR, data=f"{PANEL}:clear")]
            if d.columns else [],
            expanded=bool(self.filters.get(f"{PANEL}:all")), on_expand=self._expand)
        return [panel, ft.Row([switch])] if len(d.columns) > 1 else [panel]

    def _code_choices(self, d, counts) -> list[tuple[str, str]]:
        """The codes of the columns with their labels, the frequent ones first."""
        _, value_labels = self._labels()
        total: dict[str, int] = {}
        names: dict[str, str] = {}
        for column, found in counts.items():
            for code, n in found.items():
                total[code] = total.get(code, 0) + n
                names.setdefault(code, (value_labels.get(column) or {}).get(code, ""))
        codes = sorted((code for code in total if code), key=lambda code: -total[code])
        return [(code, f"{code} ({names[code]})" if names.get(code) else code)
                for code in codes[:SHOWN_CODES]]

    def _codes(self, index: int, d: rs.ResponseSet, counts) -> list[ft.Control]:
        ui = self.app.ui
        controls: list[ft.Control] = []
        if d.kind == rs.DICHOTOMY:
            codes = self._code_choices(d, counts)
            known = {code for code, _ in codes}
            extra = [(code, code) for code in (d.selected, d.unselected)
                     if code and code != rs.ANYTHING and code not in known]
            controls += [
                wc.dropdown(ui, ui.t("answers.selected"),
                            [*codes, *extra, (rs.ANYTHING, ui.t("answers.code.any"))], d.selected,
                            on_select=lambda e: self._value(index, "selected", e.control.value),
                            width=230, data="answers-selected"),
                wc.dropdown(ui, ui.t("answers.unselected"),
                            [*codes, *extra, ("-", ui.t("answers.code.empty"))],
                            d.unselected or "-",
                            on_select=lambda e: self._value(
                                index, "unselected",
                                "" if e.control.value == "-" else e.control.value),
                            width=230, data="answers-unselected")]
        missing = wc.text_field(ui, ui.t("answers.missing"), ", ".join(d.missing), width=230,
                                on_change=lambda e: self._missing(index, e.control.value),
                                data="answers-missing", hint=ui.t("answers.missing_hint"))
        missing.key = "answers-missing"
        missing.on_blur = wc.handler(self._missing_left, index)
        return [wc.section_label(ui, ui.t("answers.codes")),
                ft.Row([*controls, missing], wrap=True, spacing=tk.SPACE_3,
                       run_spacing=tk.SPACE_3)]

    def _answers(self, index: int, d: rs.ResponseSet, counts) -> list[ft.Control]:
        ui = self.app.ui
        found: list[ft.Control] = [wc.section_label(ui, ui.t("answers.answers")),
                                   wc.caption(ui, ui.t("answers.answers_body"))]
        for answer in d.answers:
            if d.kind == rs.DICHOTOMY:
                column = counts.get(answer.column, {})
                n = sum(m for code, m in column.items() if code not in ("", d.unselected, *d.missing)
                        ) if d.selected == rs.ANYTHING else column.get(d.selected, 0)
                where = answer.column
            else:
                n = sum(column.get(answer.code, 0) for column in counts.values())
                where = ui.t("answers.answer_code", code=answer.code)
            field = wc.text_field(ui, where, answer.label, width=420,
                                  on_change=lambda e, code=answer.code: self._answer_label(
                                      index, code, e.control.value),
                                  data=f"answers-answer-{answer.code}")
            field.key = f"answers-answer-{answer.code}"
            field.on_blur = wc.handler(self._commit)
            found.append(ft.Row([field, wc.caption(ui, ui.t("answers.selected_n", count=n))],
                                wrap=True, spacing=tk.SPACE_3,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER))
        if len(d.answers) > 2:
            found.append(wc.dropdown(
                ui, ui.t("answers.none"),
                [("-", ui.t("answers.none.no")), *((a.code, a.label or a.code) for a in d.answers)],
                d.none_answer or "-", on_select=lambda e: self._value(
                    index, "none_answer", "" if e.control.value == "-" else e.control.value),
                width=420, data="answers-none"))
        return found

    def _rules(self, index: int, d: rs.ResponseSet) -> list[ft.Control]:
        """What a row without a selection means, asked only where there is one,
        and who was asked."""
        ui, s = self.app.ui, self.app.session
        controls: list[ft.Control] = []
        plain = replace(d, nothing="none", empty="missing", partial="exclude", none_answer="")
        _, count = self.facts(plain)
        means = [(key, ui.t(f"answers.means.{key}")) for key in ("none", "missing")]

        def ask(name, text, choices):
            controls.append(wc.dropdown(
                ui, text, choices, getattr(d, name),
                on_select=lambda e: self._value(index, name, e.control.value), width=420,
                data=f"answers-rule-{name}"))

        if count is not None:
            if d.kind == rs.DICHOTOMY and d.unselected and (count.nothing or d.nothing != "none"):
                ask("nothing", ui.t("answers.nothing", count=count.nothing), means)
            if count.no_answer or d.empty != "missing":
                ask("empty", ui.t("answers.empty", count=count.no_answer), means)
            if count.incomplete or d.partial != "exclude":
                ask("partial", ui.t("answers.partial", count=count.incomplete), [
                    (key, ui.t(f"answers.partial.{key}")) for key in ("exclude", "unselected")])
        found: list[ft.Control] = []
        if controls:
            found = [wc.section_label(ui, ui.t("answers.rules")),
                     wc.caption(ui, ui.t("answers.rules_body")),
                     ft.Row(controls, wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3)]
        rule = d.asked
        names = [name for name, info in s.variables.items()
                 if name not in d.columns and "id" not in (info.suggested, info.confirmed)
                 and info.distinct <= 2 * SHOWN_CODES or rule and name == rule["column"]]
        found.append(wc.dropdown(
            ui, ui.t("answers.asked"),
            [("-", ui.t("answers.asked.all")), *((name, name) for name in names)],
            rule["column"] if rule else "-", on_select=lambda e: self._asked_column(
                index, "" if e.control.value == "-" else e.control.value),
            width=420, data="answers-asked"))
        if not rule and count is not None and count.no_answer > MANY * count.rows:
            found.append(wc.caption(ui, ui.t("answers.asked.many"), data="answers-asked-many"))
        if rule and rule["operator"] == "in" and rule["column"] in s.df.columns:
            labels = s.variables[rule["column"]].value_label_map
            codes = [code for code in rs.counted(s.df[rule["column"]]) if code]
            found.append(wc.caption(ui, ui.t("answers.asked.values", name=rule["column"])))
            found.append(ft.Row([wc.checkbox(
                ui, f"{code} ({labels[code]})" if labels.get(code) else code, code in rule["value"],
                on_change=lambda e, c=code: self._asked_value(index, c, bool(e.control.value)),
                data=f"answers-asked-{code}") for code in codes], wrap=True, spacing=tk.SPACE_4,
                run_spacing=0))
        elif rule:
            found.append(wc.caption(ui, f"{rule['column']} {SIGNS.get(rule['operator'], '')} "
                                        f"{rule['value']}", data="answers-asked-rule"))
        return found
