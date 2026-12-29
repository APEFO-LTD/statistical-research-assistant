"""What the page of own requirement profiles asks in dialogs (docs D54): a new
profile and its name, a rule as the researcher reads it, a rule written by
hand, and what goes when something is deleted."""

from __future__ import annotations

import re

import flet as ft

from requirement_rules import (
    AT_LEAST, AT_MOST, BETWEEN, CHOICE, CONFIRMED, IS, KINDS, NAMES, NOT, NUMBER, ONE_OF, PARTS, REQUIRED,
    STRENGTHS, WORKS, Rule, Source, checked_value, now, plain,
)
import workspace_components as wc
import workspace_tokens as tk

RELATIONS = {NUMBER: (IS, AT_LEAST, AT_MOST, BETWEEN), CHOICE: (IS, NOT), NAMES: (ONE_OF, NOT)}
_MILLIMETRES = {"mm": 1, "мм": 1, "cm": 10, "см": 10, "in": 25.4, "inch": 25.4}


def typed_number(text: str, unit: str) -> float | None:
    """A number as a person types it: ``1,5``, ``30 mm``, ``3 cm``."""
    match = re.fullmatch(r"\s*(\d{1,6}(?:[.,]\d{1,3})?)\s*([a-zа-я]*)\.?\s*", (text or "").lower())
    if match is None:
        return None
    value = float(match[1].replace(",", "."))
    if match[2]:
        if unit != "mm" and match[2] not in ("pt", "пт", "lpp", "с", "pages"):
            return None
        value *= _MILLIMETRES.get(match[2], 1) if unit == "mm" else 1
    return int(value) if value.is_integer() else round(value, 2)


class RequirementDialogs:
    def __init__(self, page):
        self.page = page

    @property
    def app(self):
        return self.page.app

    def _show(self, title: str, content: list[ft.Control], actions: list[ft.Control], data: str, width: int = 560) -> None:
        app, ui = self.app, self.app.ui
        app.page.show_dialog(ft.AlertDialog(
            modal=True, scrollable=True, title=wc.heading(ui, title, tk.TYPE_TITLE_S),
            content=ft.Container(ft.Column(content, spacing=tk.SPACE_3, tight=True), width=width, data=data),
            actions=[wc.button(ui, ui.t("common.cancel"), self.close, kind="quiet", data="req-dialog-cancel"), *actions]))

    def close(self, e=None) -> None:
        self.app.page.pop_dialog()

    # ------------------------------------------------------------ the profile
    def ask_new(self, profiles) -> None:
        import requirement_profiles as rp

        ui, t = self.app.ui, self.app.t
        name = wc.text_field(ui, t("req.name"), "", width=520, data="req-new-name")
        name.autofocus = True
        begin = wc.dropdown(ui, t("req.begin"), [
            ("", t("req.begin.empty")),
            *((f"programme:{p.id}", t("req.begin.programme", name=p.name(ui.language))) for p in rp.offered()),
            *((f"own:{p.id}", t("req.begin.own", name=p.name)) for p in profiles)], "", width=520,
            data="req-new-begin")

        def create(e=None):
            self.close()
            self.page.create(name.value or "", begin.value or "")

        name.on_submit = create
        self._show(t("req.new"), [name, begin, wc.caption(ui, t("req.begin.hint"))], [
            wc.button(ui, t("req.create"), create, kind="primary", data="req-create")], "req-new-dialog")

    def ask_rename(self) -> None:
        ui, t, profile = self.app.ui, self.app.t, self.page.profile
        name = wc.text_field(ui, t("req.name"), profile.name, width=520, data="req-rename-name")
        name.autofocus = True

        def save(e=None):
            self.close()
            if text := plain(name.value, 300).strip():
                profile.name = text
                self.page.commit()
            self.app.render()

        name.on_submit = save
        self._show(t("req.rename"), [name], [
            wc.button(ui, t("req.save_name"), save, kind="primary", data="req-rename-save")], "req-rename-dialog")

    def ask_delete(self, profile) -> None:
        ui, t = self.app.ui, self.app.t

        def delete(e=None):
            self.close()
            self.page.delete(profile)

        self._show(t("req.delete.title", name=profile.name or t("req.untitled")),
                   [wc.text(ui, t("req.delete.body"))], [
            wc.button(ui, t("req.list.delete"), delete, kind="primary", data="req-delete-yes")], "req-delete-dialog")

    def ask_remove(self, source: Source) -> None:
        ui, t = self.app.ui, self.app.t
        count = sum(rule.source == source.id for rule in self.page.profile.rules)

        def remove(e=None):
            self.close()
            self.page.remove_source(source)

        self._show(t("req.docs.remove_title", name=self.page.title_of(source)),
                   [wc.text(ui, t("req.docs.remove_body", count=count))], [
            wc.button(ui, t("req.docs.remove"), remove, kind="primary", data="req-take-out-yes")], "req-take-out-dialog")

    # ------------------------------------------------------------------ a rule
    def ask_correct(self, rule: Rule) -> None:
        """The document's sentence on top, and under it what it says, as the
        researcher reads it."""
        self._edit(rule, None)

    def ask_add(self) -> None:
        """A rule the program did not find, or one from no document at all."""
        profile = self.page.profile
        sources = [source for source in profile.sources if not source.replaced]
        shown = self.page.view.source
        source = shown if shown in sources else sources[0] if sources else None
        self._edit(Rule(kind="other_formatting", strength=REQUIRED, by_hand=True,
                        source=source.id if source else "",
                        where={"page": self.page.view.number} if source is shown and source and source.pages else {}),
                   sources)

    def _edit(self, rule: Rule, sources: list[Source] | None) -> None:
        ui, t, new = self.app.ui, self.app.t, sources is not None
        value = rule.value
        said = {"kind": rule.kind, "place": rule.place, "strength": rule.strength, "works": list(rule.works),
                "relation": rule.relation, "words": rule.words, "source": rule.source,
                "page": str(rule.where.get("page", "")), "choice": value if isinstance(value, str) else "",
                "parts": list(value) if KINDS[rule.kind].value == PARTS and value else [],
                "names": ", ".join(value) if KINDS[rule.kind].value == NAMES and value else "",
                "low": _typed(value[0] if rule.relation == BETWEEN and value else value, ui.language),
                "high": _typed(value[1] if rule.relation == BETWEEN and value else None, ui.language)}
        form = ft.Column(spacing=tk.SPACE_3, tight=True, data="req-edit-form")
        wrong = wc.text(ui, "", color=ui.p.danger, data="req-edit-wrong")
        wrong.visible = False

        def put(name):
            def changed(e):
                said[name] = e.control.value or ""
                if name in ("kind", "relation"):
                    draw()
                    self.app.page.update()
            return changed

        def tick(name, key):
            def changed(e):
                kept = [k for k in said[name] if k != key]
                said[name] = kept + [key] if e.control.value else kept
            return changed

        def draw() -> None:
            kind = KINDS[said["kind"]]
            if said["place"] not in kind.places:
                said["place"] = kind.places[0]
            relations = RELATIONS.get(kind.value, (IS,))
            if said["relation"] not in relations:
                said["relation"] = relations[0]
            fields: list[ft.Control] = [wc.dropdown(ui, t("req.edit.kind"), [
                (key, f"{t(f'req.group.{one.group}')}: {t(f'req.kind.{key}')}") for key, one in KINDS.items()],
                said["kind"], on_select=put("kind"), width=520, data="req-edit-kind")]
            if len(kind.places) > 1:
                fields.append(wc.dropdown(ui, t("req.edit.place"), [(p, t(f"req.place.{p}")) for p in kind.places],
                                          said["place"], on_select=put("place"), width=520, data="req-edit-place"))
            row: list[ft.Control] = []
            if len(relations) > 1:
                row.append(wc.dropdown(ui, t("req.edit.relation"), [
                    (key, t(f"req.relation.name.{key}")) for key in relations], said["relation"],
                    on_select=put("relation"), width=170, data="req-edit-relation"))
            unit = t(f"req.unit.{kind.unit}", n="").strip() if kind.unit else ""
            if kind.value == NUMBER:
                both = said["relation"] == BETWEEN
                for name, label in (("low", "low" if both else "value"), *((("high", "high"),) if both else ())):
                    field = wc.text_field(ui, t(f"req.edit.{label}"), said[name], width=150, on_change=put(name),
                                          data=f"req-edit-{name}")
                    field.suffix = unit or None
                    row.append(field)
            elif kind.value == CHOICE:
                row.append(wc.dropdown(ui, t("req.edit.value"), [(c, t(f"req.value.{c}")) for c in kind.choices],
                                       said["choice"] or None, on_select=put("choice"), width=330, data="req-edit-choice"))
            elif kind.value == NAMES:
                row.append(wc.text_field(ui, t("req.edit.names"), said["names"], width=330, on_change=put("names"),
                                         data="req-edit-names"))
            if row:
                fields.append(ft.Row(row, wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_2))
            if kind.value == PARTS:
                fields += [wc.section_label(ui, t("req.edit.parts")), ft.Row([
                    wc.checkbox(ui, t(f"req.part.{part}"), part in said["parts"], tick("parts", part),
                                data=f"req-edit-part-{part}") for part in kind.choices], wrap=True, spacing=tk.SPACE_2)]
            fields.append(wc.dropdown(ui, t("req.edit.strength"), [(s, t(f"req.strength.{s}")) for s in STRENGTHS],
                                      said["strength"], on_select=put("strength"), width=260, data="req-edit-strength"))
            fields += [wc.section_label(ui, t("req.edit.works")), ft.Row([
                wc.checkbox(ui, t(f"req.work.{work}"), work in said["works"], tick("works", work),
                            data=f"req-edit-work-{work}") for work in WORKS], wrap=True, spacing=tk.SPACE_2)]
            form.controls = fields

        top: list[ft.Control] = []
        if new:
            if sources:
                top.append(wc.dropdown(ui, t("req.edit.source"), [
                    *((source.id, self.page.title_of(source)[:70]) for source in sources),
                    *([] if any(s.kind == "manual" for s in sources) else [("", t("req.source.own_list"))])],
                    said["source"], on_select=put("source"), width=520, data="req-edit-source"))
            text = wc.text_field(ui, t("req.edit.words"), said["words"], multiline=True, width=520,
                                 on_change=put("words"), hint=t("req.edit.words_hint"), data="req-edit-words")
            text.min_lines, text.autofocus = 2, True
            top += [text, wc.text_field(ui, t("req.edit.page"), said["page"], width=110, on_change=put("page"),
                                        data="req-edit-page")]
        else:
            top.append(ft.Container(wc.text(ui, rule.words, selectable=True), padding=ft.Padding.only(left=tk.SPACE_3),
                                    border=ft.Border(left=ft.BorderSide(3, ui.p.accent)), data="req-edit-sentence"))

        def save(e=None):
            problem = self._save(rule, said, new)
            if problem:
                wrong.value, wrong.visible = t(problem), True
                self.app.page.update()

        draw()
        self._show(t("req.edit.add_title" if new else "req.edit.title"), [*top, form, wrong], [
            wc.button(ui, t("req.edit.save"), save, kind="primary", icon=ft.Icons.CHECK, data="req-edit-save")],
            "req-edit-dialog")

    def _save(self, rule: Rule, said: dict, new: bool) -> str:
        """The key of what is wrong, or "" when the rule was saved."""
        kind, relation = KINDS[said["kind"]], said["relation"]
        value = None
        if kind.value == NUMBER:
            low, high = (typed_number(said[name], kind.unit) for name in ("low", "high"))
            if low is None or relation == BETWEEN and high is None:
                return "req.edit.number"
            if relation == BETWEEN and high <= low:
                return "req.edit.order"
            value = [low, high] if relation == BETWEEN else low
        elif kind.value == CHOICE:
            value = said["choice"] or None
        elif kind.value == NAMES:
            value = [name.strip() for name in said["names"].split(",") if name.strip()] or None
            if relation == ONE_OF and value and len(value) == 1:
                relation = IS
        elif kind.value == PARTS:
            value = [part for part in kind.choices if part in said["parts"]] or None
        text = plain(said["words"]).strip()
        if new and not text:
            return "req.edit.needed"
        page = self.page
        if new:
            source = page.profile.source(said["source"]) or self._own_list()
            number = typed_number(said["page"], "")
            rule.source, rule.fingerprint = source.id, source.sha256
            rule.words, rule.where = text, {"page": int(number)} if number and source.pages else {}
            rule.kind, rule.place, rule.relation, rule.strength = said["kind"], said["place"], relation, said["strength"]
            rule.value = checked_value(kind, relation, value)
            rule.works = [work for work in WORKS if work in said["works"]]
            rule.state, rule.decided_at = CONFIRMED, now()
            page.profile.rules.append(rule)
        else:
            rule.correct(kind=said["kind"], place=said["place"], relation=relation, value=value,
                         strength=said["strength"], works=said["works"])
        self.close()
        if new:
            page.tab, page.state, page.kind, page.only = "rules", "all", "all", "all"
            page.commit()
            page.select(rule)
            self.app.reveal(f"req-row-{rule.id}")
        else:
            page.corrected(rule)
        return ""

    def _own_list(self) -> Source:
        """The list of rules that come from no document."""
        profile = self.page.profile
        own = next((source for source in profile.sources if source.kind == "manual"), None)
        if own is None:
            own = Source(kind="manual", title=self.app.t("req.source.own_list"), level="own")
            profile.sources.append(own)
        return own

    # --------------------------------------------------------- a profile as a file
    def ask_save(self, profile) -> None:
        ui, t = self.app.ui, self.app.t

        async def save(e=None):
            self.close()
            await self._save_file(profile)

        self._show(t("req.file.save_title"), [
            wc.text(ui, t("req.file.has")), wc.text(ui, t("req.file.not")),
            wc.notice(ui, t("req.file.quotes"), "warning")], [
            wc.button(ui, t("req.list.save"), save, kind="primary", icon=ft.Icons.SAVE_ALT, data="req-file-save")],
            "req-file-dialog")

    async def _save_file(self, profile) -> None:
        import requirement_file as rf

        app = self.app
        outcome = await app.save_file(app.t("req.file.save_title"), rf.file_name(profile), "json",
                                      lambda path: rf.write(path, profile),
                                      announce=lambda path: app.t("req.file.saved", path=path))
        self.page.feedback = (outcome.message, outcome.tone) if outcome.message else None
        app.render()


def _typed(value, language: str) -> str:
    from requirement_words import number

    return number(value, language) if isinstance(value, (int, float)) and not isinstance(value, bool) else ""


__all__ = ["RequirementDialogs", "typed_number"]
