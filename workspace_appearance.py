"""The view *Appearance* (docs D57, S4): how a questionnaire looks to its
participants, with the page itself beside the settings.

What is chosen here is a presentation (``questionnaire_presentation``), a
theme (``questionnaire_theme``) and the words of the welcome and of the end. It
is kept with the draft, or with the published version for its next file. The
questions, their order, their codes and their rules are not touched, and no
setting here can reach them.

The preview is the page for participants in a window of the browser
(``page_preview``). There is no second drawing of it in this program that could
differ from what participants see.
"""

from __future__ import annotations

import asyncio
import copy
from pathlib import Path
import re
from typing import Callable, NamedTuple

import flet as ft

import questionnaire_flow as flow
import questionnaire_presentation as qp
import questionnaire_theme as qt
import survey_forms
import workspace_components as wc
import workspace_tokens as tk

BESIDE = 1000                    # from this width the preview stands beside the settings
ACCENTS = ("#163a5f", "#1b4b8a", "#0b5f73", "#1f4a3d", "#4b5320", "#6b4423", "#7a1f3d", "#5b2a86", "#2b2f36", "#000000")
SIZES, LINES, SPACES = tuple(range(16, 23)), (140, 150, 155, 165, 175, 190), (0, 2, 4, 6)
CORNERS, WIDTHS = (0, 2, 4, 6, 8, 12, 16, 24), (32, 36, 38, 40, 42, 48, 54, 60)
_HEX = re.compile(r"#[0-9a-fA-F]{6}")


def usual(before: bool = False) -> dict:
    """The look of a questionnaire that has none yet. ``before``: one that was
    published before looks could be chosen keeps the one it had."""
    return {"presentation": qp.checked({"way": qp.BEFORE} if before else {}), "theme": qt.built_in(), "welcome": {}, "end": {}}


def readable(look: dict, questions=None, *, before: bool = False) -> dict:
    """A look as it was kept, with what cannot be read replaced by the usual."""
    made, given = usual(before), look if isinstance(look, dict) else {}
    checks = {"presentation": lambda one: qp.checked(one, questions), "theme": qt.checked,
              "welcome": lambda one: survey_forms.words(one, survey_forms.WELCOME), "end": lambda one: survey_forms.words(one, survey_forms.END)}
    for name, check in checks.items():
        if name in given:
            try:
                made[name] = check(given[name])
            except ValueError:
                pass
    return made


class About(NamedTuple):
    """What the look is for: the questionnaire as the preview shows it."""

    title: str
    description: str
    questions: list
    asks_in: str = ""
    returns: str = ""
    language: str = ""
    information: dict | None = None


class AppearanceView:
    """``about``: gives an :class:`About`; ``get`` and ``put``: the look that
    is kept with the draft or the version."""

    def __init__(self, app, about: Callable[[], About], get: Callable[[], dict], put: Callable[[dict], None], *, published: bool = False):
        self.app, self.about, self._get, self._put, self.published = app, about, get, put, published
        self.said: tuple[str, str] | None = None
        self.opened: set[str] = set()
        self.typed: dict[str, str] = {}          # a colour that is no colour yet, by its place
        self.own_key = ""                        # the saved theme that was chosen last
        self.naming = ""
        self.picking = "logo"

    # ------------------------------------------------------------- what is chosen
    @property
    def look(self) -> dict:
        return self._get()

    def change(self, *, render: bool = True, **parts) -> None:
        """Keep a change, show it in the preview, and draw what follows from it."""
        self._put({**self.look, **parts})
        self.push()
        if render:
            self.app.render()

    def _presentation(self, render: bool = True, **values) -> None:
        self.change(presentation=qp.checked({**self.look["presentation"], **values}), render=render)

    def _theme(self, part: str = "", **values) -> None:
        theme = copy.deepcopy(self.look["theme"])
        theme = {**theme, part: {**theme[part], **values}} if part else {**theme, **values}
        self.said = None
        self.change(theme=qt.checked(theme))

    @property
    def shown_scheme(self) -> str:
        """The scheme whose colours are set."""
        return qt.schemes_of(self.look["theme"])[0]

    # ------------------------------------------------------------------ the page
    def build(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        settings = [self._ways(), self._themes(), self._colours(), self._shape(), self._words(), self._limits()]
        beside = [self._preview(), self._contrast()]
        if app.content_width >= BESIDE:
            body = ft.Row([ft.Container(ft.Column(settings, spacing=tk.SPACE_4, horizontal_alignment=ft.CrossAxisAlignment.STRETCH), expand=5),
                           ft.Container(ft.Column(beside, spacing=tk.SPACE_4, horizontal_alignment=ft.CrossAxisAlignment.STRETCH), expand=3)],
                          spacing=tk.SPACE_4, vertical_alignment=ft.CrossAxisAlignment.START)
        else:
            body = ft.Column([*beside, *settings], spacing=tk.SPACE_4, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        said = [wc.notice(ui, *self.said, data="qlook-said")] if self.said else []
        return ft.Column([wc.caption(ui, ui.t("qlook.body") + (" " + ui.t("qlook.of_version") if self.published else ""), data="qlook-body"),
                          *said, body], spacing=tk.SPACE_3, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, data="qlook")

    # ------------------------------------------------------- how questions are shown
    def _ways(self) -> ft.Control:
        ui, look = self.app.ui, self.look["presentation"]
        questions, limits = self.about().questions, look["limits"]
        allowed = qp.WAYS if not limits or limits["opened"] else limits["ways"]
        content = [wc.choice_chips(ui, ui.t("qlook.way"), [(way, ui.t(f"qlook.way.{way}")) for way in qp.WAYS if way in allowed or way == look["way"]], look["way"],
                                   lambda way: self._presentation(way=way), data="qlook-way", shown=False),
                   wc.text(ui, ui.t(f"qlook.way.{look['way']}.body"), tk.TYPE_BODY, data="qlook-way-body")]
        blocks = flow.blocks(questions)
        for key, way in flow.proposed(questions).items():
            if look["sections"].get(key, look["way"]) not in ("compact", "single") and way in allowed:
                block = next(one for one in blocks if one.keys[0] == key)
                content.append(wc.notice(ui, ui.t("qlook.propose", section=self._named(block), count=len(block.keys)), "info", actions=[
                    wc.button(ui, ui.t("qlook.propose.use"), lambda e, key=key: self._section(key, "compact"), kind="quiet", data=f"qlook-propose-{key}")],
                    data="qlook-proposed"))
        if len(blocks) > 1:
            rows = [ft.Row([ft.Container(wc.text(ui, self._named(block), tk.TYPE_BODY), expand=True),
                            wc.dropdown(ui, "", [("", ui.t("qlook.sections.as_all")), *((way, ui.t(f"qlook.way.{way}")) for way in qp.WAYS if way in allowed)],
                                        look["sections"].get(block.keys[0], ""), width=230, data=f"qlook-section-{block.keys[0]}",
                                        on_select=lambda e, key=block.keys[0]: self._section(key, e.control.value or ""))],
                           vertical_alignment=ft.CrossAxisAlignment.CENTER) for block in blocks]
            content.append(wc.expansion(ui, wc.text(ui, ui.t("qlook.sections"), tk.TYPE_BODY), [ft.Container(ft.Column(rows, spacing=tk.SPACE_2), padding=tk.SPACE_4)],
                                        key="sections", opened=self.opened, data="qlook-sections"))
        screens = flow.screens(questions, look)
        if any(map(flow.goes_on, screens)):
            content += [wc.check_line(ui, ui.t("qlook.advance"), look["auto_advance"], data="qlook-advance", disabled=bool(limits) and limits["no_advance"] and not limits["opened"],
                                      on_change=lambda e: self._presentation(auto_advance=bool(e.control.value if e.data is None else e.data))),
                        wc.caption(ui, ui.t("qlook.advance.body"))]
        content += [wc.check_line(ui, ui.t("qlook.progress.show"), look["progress"], data="qlook-progress-show",
                                  on_change=lambda e: self._presentation(progress=bool(e.control.value if e.data is None else e.data))),
                    wc.caption(ui, ui.t("qlook.count", count=len(screens)), data="qlook-count"),
                    wc.caption(ui, ui.t("qlook.way.evidence"))]
        return wc.card(ui, content, title=ui.t("qlook.way"), data="qlook-ways")

    def _named(self, block) -> str:
        first = " ".join(block.items[0]["prompt"].split())
        return block.section or self.app.ui.t("qlook.sections.unnamed", question=first if len(first) <= 60 else first[:58] + "…")

    def _section(self, key: str, way: str) -> None:
        sections = {name: one for name, one in self.look["presentation"]["sections"].items() if name != key}
        self._presentation(sections={**sections, **({key: way} if way else {})})

    # ------------------------------------------------------------------- the theme
    def _folder(self) -> Path:
        return Path(self.app.survey_root).parent / "themes"

    def _themes(self) -> ft.Control:
        ui, theme, own = self.app.ui, self.look["theme"], qt.shelf(self._folder())
        same = lambda one: {**one, "scheme": theme["scheme"]} == theme  # noqa: E731
        chosen = next((f"built:{key}" for key, one in qt.BUILT_IN.items() if same(one)), next((f"own:{key}" for key, one in own.items() if same(one)), None))
        content = [wc.choice_chips(ui, ui.t("qlook.theme"), [(f"built:{key}", one["name"]) for key, one in qt.BUILT_IN.items()], chosen, self._take_theme, data="qlook-theme", shown=False)]
        if own:
            content.append(wc.choice_chips(ui, ui.t("qlook.theme.own"), [(f"own:{key}", one["name"]) for key, one in own.items()], chosen, self._take_theme, data="qlook-theme-own"))
        if chosen is None:
            content.append(wc.caption(ui, ui.t("qlook.theme.changed", name=theme["name"]), data="qlook-theme-changed"))
        content.append(wc.segmented(ui, [(scheme, ui.t(f"qlook.scheme.{scheme}")) for scheme in qt.SCHEMES], theme["scheme"],
                                    lambda scheme: self._theme(scheme=scheme), data="qlook-scheme", wrap=True))
        buttons = [wc.button(ui, ui.t("qlook.theme.keep"), self.ask_name, icon=ft.Icons.BOOKMARK_ADD_OUTLINED, data="qlook-theme-keep"),
                   wc.button(ui, ui.t("qlook.theme.write"), wc.handler(self.write_theme), kind="quiet", icon=ft.Icons.SAVE_ALT, data="qlook-theme-write"),
                   wc.button(ui, ui.t("qlook.theme.read"), action=self.app.open_theme_action, kind="quiet", icon=ft.Icons.FILE_OPEN_OUTLINED, data="qlook-theme-read")]
        if chosen and chosen.startswith("own:"):
            buttons.append(wc.button(ui, ui.t("qlook.theme.drop"), lambda e: self._drop_theme(chosen[4:]), kind="quiet", data="qlook-theme-drop"))
        content += [ft.Row(buttons, wrap=True, spacing=tk.SPACE_2), wc.caption(ui, ui.t("qlook.theme.what"))]
        return wc.card(ui, content, title=ui.t("qlook.theme"), data="qlook-themes")

    def _take_theme(self, name: str) -> None:
        kind, key = name.split(":", 1)
        theme = copy.deepcopy(qt.BUILT_IN[key] if kind == "built" else qt.shelf(self._folder())[key])
        kept = self.look["theme"]
        # The pictures of a questionnaire stay when it gets another built-in look.
        pictures = {name: kept[name] for name in ("logo", "background")} if kind == "built" else {}
        self.typed.clear()
        self.said = None
        self.change(theme=qt.checked({**theme, "scheme": kept["scheme"], **pictures}))

    def ask_name(self, e=None) -> None:
        app, ui, typed = self.app, self.app.ui, {"name": self.look["theme"]["name"] if self.look["theme"]["name"] not in
                                                 {one["name"] for one in qt.BUILT_IN.values()} else ""}

        def keep(e=None):
            if not typed["name"].strip():
                return
            app.page.pop_dialog()
            self.keep_theme(typed["name"])

        field = wc.text_field(ui, ui.t("qlook.theme.name"), typed["name"], width=420, on_change=lambda e: typed.update(name=e.control.value or ""), data="qlook-name")
        field.autofocus, field.on_submit = True, keep
        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("qlook.theme.keep").rstrip("…"), tk.TYPE_TITLE_S), content=ft.Container(field, width=440),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(), kind="quiet", data="qlook-name-cancel"),
                     wc.button(ui, ui.t("qlook.theme.keep").rstrip("…"), keep, kind="primary", data="qlook-name-keep")]))

    def keep_theme(self, name: str) -> None:
        try:
            theme = qt.checked({**self.look["theme"], "name": name})
            qt.keep(self._folder(), theme)
        except (qt.ThemeError, OSError) as error:
            self._wrong(error)
            return
        self.said = (self.app.t("qlook.theme.kept", name=theme["name"]), "success")
        self.change(theme=theme)

    def _drop_theme(self, key: str) -> None:
        qt.drop(self._folder(), key)
        self.app.render()

    async def write_theme(self) -> None:
        theme = self.look["theme"]
        outcome = await self.app.save_file(self.app.t("qlook.theme.write").rstrip("…"), qt.file_name(theme), "json", lambda path: qt.write(path, theme),
                                           announce=lambda path: self.app.t("qlook.theme.written", path=path))
        self.said = (outcome.message, outcome.tone)
        self.app.render()

    def theme_picked(self, file) -> None:
        source = getattr(file, "bytes", None) or str(getattr(file, "path", "") or "")
        if not source:
            return
        try:
            theme = qt.read(source)
        except (qt.ThemeError, OSError) as error:
            self._wrong(error)
            return
        self.typed.clear()
        self.said = (self.app.t("qlook.theme.opened", name=theme["name"]), "success")
        self.change(theme=theme)

    def _wrong(self, error) -> None:
        self.said = (self.app.t(f"qlook.error.{error.reason}", **error.values) if hasattr(error, "reason") else str(error), "danger")
        self.app.render()

    # ----------------------------------------------------------------- the colours
    def _colours(self) -> ft.Control:
        ui, theme, scheme = self.app.ui, self.look["theme"], self.shown_scheme
        content: list[ft.Control] = [wc.caption(ui, ui.t("qlook.colours.body"))]
        for name in (*qt.schemes_of(theme),):
            if len(qt.schemes_of(theme)) > 1:
                content.append(wc.section_label(ui, ui.t(f"qlook.colours.{name}")))
            content.append(ft.Row([self._colour(name, one) for one in qt.MAIN], wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3))
        content.append(ft.Row([ft.IconButton(icon=ft.Icons.CIRCLE, icon_color=accent, icon_size=26, tooltip=accent, data=f"qlook-accent-{accent[1:]}",
                                             on_click=lambda e, accent=accent: self.set_main(scheme, "accent", accent)) for accent in ACCENTS],
                              wrap=True, spacing=0, data="qlook-accents"))
        more = [ft.Row([self._colour(name, one) for one in qt.COLOURS if one not in qt.MAIN], wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3)
                for name in qt.schemes_of(theme)]
        content.append(wc.expansion(ui, wc.text(ui, ui.t("qlook.colours.more"), tk.TYPE_BODY), [ft.Container(ft.Column(more, spacing=tk.SPACE_4), padding=tk.SPACE_4)],
                                    key="colours", opened=self.opened, data="qlook-colours-more"))
        return wc.card(ui, content, title=ui.t("qlook.colours"), data="qlook-colours")

    def _colour(self, scheme: str, name: str) -> ft.Control:
        ui, place = self.app.ui, f"{scheme}-{name}"
        value = self.look["theme"][scheme][name]
        field = wc.text_field(ui, ui.t(f"qlook.colour.{name}"), self.typed.get(place, value), width=210, data=f"qlook-colour-{place}",
                              on_change=lambda e: self._typed_colour(scheme, name, e.control.value or ""))
        field.max_length, field.counter = 7, ""
        if place in self.typed:
            field.error = ui.t("qlook.colour.wrong")
        return ft.Row([ft.Container(width=28, height=28, bgcolor=value, border_radius=6, border=ft.Border.all(1, ui.p.border_strong), data=f"qlook-swatch-{place}"), field],
                      spacing=tk.SPACE_2, tight=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _typed_colour(self, scheme: str, name: str, text: str) -> None:
        """While a colour is typed nothing is drawn anew; a whole one is used."""
        place, text = f"{scheme}-{name}", text.strip()
        if not _HEX.fullmatch(text):
            self.typed[place] = text
            return
        self.typed.pop(place, None)
        if name in qt.MAIN:
            self.set_main(scheme, name, text.lower())
        else:
            self._theme(scheme, **{name: text.lower()})

    def set_main(self, scheme: str, name: str, value: str) -> None:
        """One of the three colours that decide; the others follow."""
        theme = self.look["theme"]
        three = {one: theme[scheme][one] for one in qt.MAIN} | {name: value}
        changed = {scheme: qt.derived(three["accent"], three["page"], three["ink"])}
        if name == "accent" and scheme == "light":           # the dark look goes with it
            changed["dark"] = qt.dark_of(value)
        self.said = None
        self.change(theme=qt.checked({**theme, **changed}))

    def _contrast(self) -> ft.Control:
        ui, theme = self.app.ui, self.look["theme"]
        found = qt.contrast(theme)
        if not found:
            return wc.notice(ui, ui.t("qlook.contrast.good"), "success", data="qlook-contrast")
        sign = "," if ui.language in ("lv", "ru") else "."
        lines = [ui.t("qlook.contrast.low", front=ui.t(f"qlook.colour.{one['front']}"), behind=ui.t(f"qlook.colour.{one['behind']}"),
                      ratio=f"{one['ratio']:.1f}".replace(".", sign), least=f"{one['least']:g}".replace(".", sign)) for one in found]
        stops = qt.unreadable(theme)
        return wc.notice(ui, "\n".join([*(f"• {line}" for line in lines), *([ui.t("qlook.contrast.stops")] if stops else [])]), "danger" if stops else "warning",
                         title=ui.t("qlook.contrast.title"), actions=[wc.button(ui, ui.t("qlook.contrast.mend"), self.mend, kind="quiet", data="qlook-mend")], data="qlook-contrast")

    def mend(self, e=None) -> None:
        """The nearest colours that can be read, until all pairs can be."""
        theme = copy.deepcopy(self.look["theme"])
        for _ in range(6):
            found = qt.contrast(theme)
            if not found:
                break
            for one in found:
                theme[one["scheme"]][one["front"]] = qt.nearest(theme[one["scheme"]][one["front"]], theme[one["scheme"]][one["behind"]], one["least"] + .05)
        self.typed.clear()
        self.change(theme=qt.checked(theme))

    # ----------------------------------------------------------- letters and shape
    def _shape(self) -> ft.Control:
        ui, theme = self.app.ui, self.look["theme"]
        letters, shape = theme["letters"], theme["shape"]

        def pick(part: str, name: str, label: str, options, numbers: bool = False):
            value = (theme[part] if part else theme)[name]
            options = list(options)
            if str(value) not in {key for key, _ in options}:
                options.append((str(value), str(value)))
            return wc.dropdown(ui, ui.t(label), options, str(value), width=210, data=f"qlook-{part or 'theme'}-{name}",
                               on_select=lambda e: self._theme(part, **{name: int(e.control.value) if numbers else e.control.value}))

        families = [(name, ui.t(f"qlook.family.{name}")) for name in qt.FAMILIES]
        return wc.card(ui, [ft.Row([
            pick("letters", "text", "qlook.letters.text", families), pick("letters", "headings", "qlook.letters.headings", families),
            pick("letters", "size", "qlook.letters.size", [(str(n), ui.t("qlook.pixels", value=n)) for n in SIZES], True),
            pick("letters", "lines", "qlook.letters.lines", [(str(n), f"{n} %") for n in LINES], True),
            pick("letters", "spacing", "qlook.letters.spacing", [(str(n), f"{n} %") for n in SPACES], True),
            pick("shape", "corners", "qlook.shape.corners", [(str(n), ui.t("qlook.pixels", value=n)) for n in CORNERS], True),
            pick("shape", "width", "qlook.shape.width", [(str(n), ui.t("qlook.pixels", value=round(n * letters["size"]))) for n in WIDTHS], True),
            pick("shape", "density", "qlook.shape.density", [(one, ui.t(f"qlook.density.{one}")) for one in qt.DENSITIES]),
            pick("shape", "buttons", "qlook.shape.buttons", [(one, ui.t(f"qlook.buttons.{one}")) for one in qt.BUTTONS]),
            pick("shape", "answers", "qlook.shape.answers", [(one, ui.t(f"qlook.answers.{one}")) for one in qt.ANSWERS]),
            pick("", "progress", "qlook.progress", [(one, ui.t(f"qlook.progress.{one}")) for one in qt.PROGRESS])],
            wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3)], title=ui.t("qlook.shape"), data="qlook-shape" if shape else None)

    # ------------------------------------------------------------- welcome and end
    def _words(self) -> ft.Control:
        ui, look = self.app.ui, self.look

        def field(part: str, name: str, multiline: bool = False):
            most = (survey_forms.WELCOME if part == "welcome" else survey_forms.END)[name]
            made = wc.text_field(ui, ui.t(f"qlook.{part}.{name}"), look[part].get(name, ""), multiline=multiline, data=f"qlook-{part}-{name}",
                                 on_change=lambda e: self._word(part, name, e.control.value or ""))
            made.max_length = most
            return wc.wide(made)

        return wc.card(ui, [
            wc.caption(ui, ui.t("qlook.welcome.body")), field("welcome", "heading"), field("welcome", "text", True), field("welcome", "begin"),
            field("end", "heading"), field("end", "text", True), wc.caption(ui, ui.t("qlook.end.body")), wc.divider(ui), *self._picture("logo"), wc.divider(ui),
            *self._picture("background")], title=ui.t("qlook.welcome"), data="qlook-words")

    def _word(self, part: str, name: str, text: str) -> None:
        limits = survey_forms.WELCOME if part == "welcome" else survey_forms.END
        with_it = {**self.look[part], name: text[:limits[name]]}
        self.change(render=False, **{part: survey_forms.words(with_it, limits)})

    def _picture(self, place: str) -> list[ft.Control]:
        ui, there = self.app.ui, self.look["theme"][place]
        choose = wc.button(ui, ui.t("qlook.logo.choose"), lambda e: setattr(self, "picking", place), action=self.app.open_picture_actions[place],
                           icon=ft.Icons.IMAGE_OUTLINED, data=f"qlook-{place}-choose")
        made: list[ft.Control] = [wc.section_label(ui, ui.t(f"qlook.{place}")), wc.caption(ui, ui.t("qlook.logo.rights" if place == "logo" else "qlook.background.body"))]
        if there is None:
            return [*made, ft.Row([choose])]
        made.append(ft.Row([wc.text(ui, ui.t("qlook.picture.there", size=round(len(there["image"]) * 3 / 4 / 1000)), tk.TYPE_BODY), choose,
                            wc.button(ui, ui.t("qlook.picture.remove"), lambda e: self._theme(**{place: None}), kind="quiet", data=f"qlook-{place}-remove")],
                           wrap=True, spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER))
        if place == "logo":
            made += [wc.wide(wc.text_field(ui, ui.t(f"qlook.logo.{label}"), there[name], data=f"qlook-logo-{name}",
                                           on_change=lambda e, name=name: self._logo(name, e.control.value or ""))) for name, label in (("says", "says"), ("allowed_by", "allowed"))]
        return made

    def _logo(self, name: str, text: str) -> None:
        theme = self.look["theme"]
        logo = {**theme["logo"], name: text[:qt.TEXT_MOST]}
        if name == "says" and not text.strip():
            return                               # a logo without words is not kept; the last ones stay
        self.change(theme=qt.checked({**theme, "logo": logo}), render=False)

    async def picture_picked(self, file, place: str) -> None:
        source = getattr(file, "bytes", None) or (Path(str(file.path)).read_bytes() if getattr(file, "path", None) else b"")
        try:
            image = await asyncio.to_thread(qt.picture, source, place)
        except (qt.ThemeError, OSError) as error:
            self._wrong(error)
            return
        kept = self.look["theme"][place] or {}
        name = Path(str(getattr(file, "name", ""))).stem or self.app.t("qlook.logo")
        self._theme(**{place: {"image": image, **({"says": kept.get("says") or name[:qt.TEXT_MOST], "allowed_by": kept.get("allowed_by", "")} if place == "logo" else {})}})

    # ------------------------------------------------- a standardised instrument
    def _limits(self) -> ft.Control:
        ui, look = self.app.ui, self.look["presentation"]
        limits = look["limits"]
        content: list[ft.Control] = [wc.caption(ui, ui.t("qlook.limits.body")),
                                     wc.check_line(ui, ui.t("qlook.limits.has"), bool(limits), data="qlook-limits-has",
                                                   on_change=lambda e: self._presentation(limits={"ways": list(qp.WAYS)} if (e.control.value if e.data is None else e.data) else {}))]
        if limits:
            def ticked(name: str, way: str = ""):
                def handle(e):
                    on = bool(e.control.value if e.data is None else e.data)
                    if not way:
                        self._presentation(limits={**limits, name: on})
                        return
                    ways = [one for one in qp.WAYS if (one in limits["ways"] and one != way) or (one == way and on)]
                    if ways:
                        self._presentation(limits={**limits, "ways": ways})
                    else:
                        self.app.render()        # one way has to be left
                return handle

            source = wc.text_field(ui, ui.t("qlook.limits.source"), limits["source"], data="qlook-limits-source",
                                   on_change=lambda e: self._presentation(render=False, limits={**self.look["presentation"]["limits"], "source": (e.control.value or "")[:qp.NOTE_MOST]}))
            content += [wc.section_label(ui, ui.t("qlook.limits.ways")),
                        *(wc.check_line(ui, ui.t(f"qlook.way.{way}"), way in limits["ways"], ticked("ways", way), data=f"qlook-limits-{way}") for way in qp.WAYS),
                        wc.check_line(ui, ui.t("qlook.limits.no_advance"), limits["no_advance"], ticked("no_advance"), data="qlook-limits-no_advance"),
                        wc.check_line(ui, ui.t("qlook.limits.no_pictures"), limits["no_pictures"], ticked("no_pictures"), data="qlook-limits-no_pictures"), wc.wide(source)]
            if beyond := beyond_said(ui, self.look):
                content += [wc.notice(ui, beyond + ("" if limits["opened"] else " " + ui.t("qlook.limits.stops")), "warning", data="qlook-beyond"),
                            wc.check_line(ui, ui.t("qlook.limits.open"), limits["opened"], ticked("opened"), data="qlook-limits-opened")]
        return wc.card(ui, content, title=ui.t("qlook.limits"), data="qlook-limits")

    # ----------------------------------------------------------------- the preview
    def _preview(self) -> ft.Control:
        ui = self.app.ui
        content = [wc.text(ui, ui.t("qlook.preview.body"), tk.TYPE_BODY),
                   ft.Row([wc.button(ui, ui.t("qlook.preview.open"), wc.handler(self.open_preview), kind="primary", icon=ft.Icons.OPEN_IN_BROWSER,
                                     disabled=not self.about().questions, data="qlook-preview")])]
        return wc.card(ui, content, title=ui.t("qlook.preview"), data="qlook-preview-card")

    def made(self) -> tuple[str, dict]:
        """(the page as it looks now, its title)."""
        import survey_form

        about, look = self.about(), self.look
        language = about.language or (about.asks_in if about.asks_in in survey_form.LANGUAGES else self.app.ui.language)
        return survey_form.page(about.title or self.app.t("q.untitled"), about.description, about.questions, collection=None, language=language,
                                asks_in=about.asks_in, returns=about.returns, information=about.information, **look), look["theme"]

    def push(self) -> None:
        """Show what is chosen now in the window, if there is one."""
        import page_preview

        window = self.app.page_preview
        if window is None or not window.address:
            return
        try:
            page, theme = self.made()
        except ValueError:
            return                               # not complete: the window keeps what it shows
        window.show(page, page_preview.values(theme), self.app.t("qlook.window.title", title=self.about().title or self.app.t("q.untitled")))

    async def open_preview(self) -> None:
        self.said = await self.show()
        self.app.render()

    async def show(self) -> tuple[str, str]:
        """Open the window; what is said about it."""
        import page_preview

        app = self.app
        try:
            self.made()
        except ValueError:
            return app.t("qlook.preview.incomplete"), "warning"
        try:
            if app.page_preview is None:
                app.page_preview = page_preview.Preview(app.t)
            address = app.page_preview.start()
            self.push()
            await asyncio.to_thread(page_preview.open_address, address)
        except OSError as error:
            return app.t("qlook.preview.failed", error=error), "danger"
        return app.t("qlook.preview.opened"), "success"


def beyond_said(ui, look: dict) -> str:
    """Which rules of the instrument this look goes beyond, in words; "" for none."""
    pictures = bool(look["theme"]["logo"] or look["theme"]["background"])
    found = qp.beyond(look["presentation"], pictures)
    return ui.t("qlook.limits.beyond", what=", ".join(ui.t(f"qlook.limits.beyond.{name}") for name in found)) if found else ""


__all__ = ["About", "AppearanceView", "beyond_said", "readable", "usual"]
