"""The document of a rule, beside it (docs D54).

A PDF is shown page by page with the rule's sentence marked, a Word or text
file as its text, since it has no pages of its own. Both come from the copy
that was stored when the document was added; without it, the rules and their
sentences are still there. Nothing is changed here.
"""

from __future__ import annotations

import asyncio
from collections import OrderedDict
import contextlib
import struct

import flet as ft

from requirement_places import lines_of, words_on
from requirement_rules import Rule, Source
import workspace_components as wc
import workspace_tokens as tk

KEPT = 12                   # pictures of pages and words of pages that are kept
AROUND = (3, 12)            # paragraphs of a text shown before and from the one of the rule
MARK = "#1D4ED8"            # as in the import of a questionnaire: the page is white in every theme


class SourceView:
    def __init__(self, page):
        self.page = page
        self.app = page.app
        self.reset()

    def reset(self) -> None:
        self.source: Source | None = None
        self.number = 1                 # the page, or the first paragraph, on screen
        self.absent: set[str] = set()   # documents whose stored copy is not there
        self._data: dict[str, bytes] = {}
        self._texts: dict[str, object] = {}
        self._pictures: OrderedDict = OrderedDict()
        self._words: OrderedDict = OrderedDict()
        self._looking: set = set()
        self._area = None
        self._scroll: float | None = None

    # ------------------------------------------------------------- what is shown
    def show(self, source: Source | None, where: dict | None = None) -> None:
        """Turn to a document, at the place of a rule or at its beginning."""
        self.source = source
        where = where or {}
        self._scroll = 0
        if source is None:
            return
        if source.pages:
            self.number = min(max(1, where.get("page", 1)), source.pages)
        else:
            self.number = max(0, where.get("paragraph", 0) - AROUND[0])

    def turn(self, step: int) -> None:
        self.number += step
        self._scroll = 0
        self.app.render()

    def _bytes(self) -> bytes | None:
        source = self.source
        if source.id not in self._data and source.id not in self.absent:
            data = self.page.store.original(source)
            if data is None:
                self.absent.add(source.id)
            else:
                self._data = {source.id: data}          # one document at a time
        return self._data.get(source.id)

    def _keep(self, kept: OrderedDict, key, value):
        kept[key] = value
        while len(kept) > KEPT:
            kept.popitem(last=False)
        return value

    def _picture(self) -> bytes | None:
        from research_library import render_pdf_page

        key = (self.source.id, self.number)
        if key not in self._pictures:
            try:
                png = render_pdf_page(self._bytes(), self.number, scale=2.0, max_width=1400)[0]
            except Exception:           # the words of the rule are still there
                png = None
            self._keep(self._pictures, key, png)
        return self._pictures[key]

    def _page_words(self) -> tuple | None:
        """The words of the page with their boxes; None while they are looked
        for on a scanned page (the local OCR reads it once more)."""
        source, key = self.source, (self.source.id, self.number)
        if key in self._words:
            return self._words[key]
        if self.number not in source.reading.get("ocr_pages", ()):
            return self._keep(self._words, key, words_on(self._bytes(), self.number))
        if key not in self._looking:
            self._looking.add(key)
            with contextlib.suppress(Exception):            # no event loop (tests)
                self.app.page.run_task(self.look, source, self.number)
        return None

    async def look(self, source: Source, number: int) -> None:
        key, data = (source.id, number), self._bytes()
        words = await asyncio.to_thread(words_on, data, number, source.reading.get("ocr_language") or "eng")
        self._looking.discard(key)
        self._keep(self._words, key, words)
        if self.app.route == "requirements" and self.source is source and self.number == number:
            self._scroll = 0
            self.app.render()

    # --------------------------------------------------------------- the pane
    def build(self, width: int, rule: Rule | None) -> ft.Control:
        ui, source = self.app.ui, self.source
        if source is None:
            return wc.caption(ui, ui.t("req.view.none"), data="req-view-none")
        here = rule if rule is not None and rule.source == source.id else None
        if not source.sha256 or self._bytes() is None:
            return self._without(source, here)
        body, note = self._page(width, here) if source.pages else self._text(here)
        self._area = ft.Column([body], scroll=ft.ScrollMode.AUTO, expand=True, key="req-view-area",
                               horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        if self._scroll is not None:
            self._scroll_to(self._scroll)
            self._scroll = None
        return ft.Column([self._tools(), *([wc.caption(ui, note, data="req-view-note")] if note else []),
                          self._area], spacing=tk.SPACE_1, expand=True)

    def _without(self, source: Source, rule: Rule | None) -> ft.Control:
        ui = self.app.ui
        said = "req.view.changed" if source.sha256 and source.kind in ("pdf", "docx", "txt", "md") else \
            "req.view.absent"
        lines: list[ft.Control] = [
            wc.text(ui, self.page.title_of(source), tk.TYPE_LABEL, weight=ft.FontWeight.W_600),
            *([] if source.kind == "manual" else [wc.caption(ui, ui.t(said), data="req-view-absent")])]
        if source.url:
            lines.append(wc.button(ui, ui.t("req.view.open_url"), action=ft.OpenUrl(source.url), dense=True,
                                   icon=ft.Icons.OPEN_IN_NEW, tooltip=source.url, data="req-view-url"))
        if rule is not None and rule.words:
            lines.append(wc.text(ui, rule.words, tk.TYPE_BODY, selectable=True))
        return ft.Column(lines, spacing=tk.SPACE_2, expand=True, scroll=ft.ScrollMode.AUTO)

    def _tools(self) -> ft.Control:
        ui, source, app = self.app.ui, self.source, self.app
        if source.pages:
            first, last, said = self.number <= 1, self.number >= source.pages, ui.t(
                "imp.page", page=self.number, count=source.pages)
            step, back, forward = 1, "imp.prev_page", "imp.next_page"
        else:
            whole = len(self._paragraphs())
            step, back, forward = sum(AROUND), "req.view.earlier", "req.view.later"
            first, last, said = self.number <= 0, self.number + sum(AROUND) >= whole, ui.t("req.view.text")
        large = app.panes.get("requirements", self.page.SHARE) > (self.page.SHARE + self.page.LARGE) / 2
        tools: list[ft.Control] = [
            wc.icon_button(ui, ft.Icons.CHEVRON_LEFT, ui.t(back), lambda e: self.turn(-step), disabled=first,
                           data="req-view-back"),
            wc.text(ui, said, tk.TYPE_LABEL, data="req-view-page"),
            wc.icon_button(ui, ft.Icons.CHEVRON_RIGHT, ui.t(forward), lambda e: self.turn(step), disabled=last,
                           data="req-view-forward")]
        if self.page.fills:
            tools.append(wc.icon_button(
                ui, ft.Icons.WIDTH_NORMAL if large else ft.Icons.WIDTH_WIDE,
                ui.t("imp.source_smaller" if large else "imp.source_larger"),
                lambda e: self._resize(large), data="req-view-size"))
        title = ft.Container(wc.caption(ui, self.page.title_of(source), max_lines=1), expand=True,
                             tooltip=self.page.title_of(source))
        return ft.Row([*tools, title], spacing=tk.SPACE_1, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _resize(self, large: bool) -> None:
        self.app.panes.set("requirements", None if large else self.page.LARGE)
        self.app.render()

    # ------------------------------------------------------------------ a page
    def _page(self, width: int, rule: Rule | None) -> tuple[ft.Control, str]:
        ui, png = self.app.ui, self._picture()
        if png is None:
            return wc.caption(ui, ui.t("common.not_available")), ""
        across, down = struct.unpack(">II", png[16:24])          # the size in the PNG's header
        height, boxes, note = round(width * down / max(across, 1)), [], ""
        sentence = self._sentence(rule)
        if sentence:
            words = self._page_words()
            boxes = lines_of(words, sentence) if words else []
            note = ui.t("req.view.looking") if words is None else "" if boxes else ui.t("req.view.no_mark")
            if boxes and self._scroll is not None:
                self._scroll = max(0, min(box[1] for box in boxes) * height - 90)
        return ft.Container(ft.Stack([
            ft.Image(src=png, width=width, height=height, fit=ft.BoxFit.FILL,
                     semantics_label=self.page.title_of(self.source)),
            *(ft.Container(left=left * width - 3, top=top * height - 3, width=(right - left) * width + 6,
                           height=(bottom - top) * height + 6, border=ft.Border.all(1.5, MARK), border_radius=3,
                           bgcolor=ft.Colors.with_opacity(0.12, MARK), data="req-view-mark")
              for left, top, right, bottom in boxes)], width=width, height=height),
            bgcolor="#FFFFFF", data="req-view-image"), note

    def _sentence(self, rule: Rule | None) -> str:
        """The rule's words on the page that is shown: the first place, or one
        where the document says it again."""
        if rule is None:
            return ""
        if rule.where.get("page") == self.number:
            return rule.words
        return next((place.get("words", "") for place in rule.also if place.get("page") == self.number), "")

    def _scroll_to(self, offset: float) -> None:
        """Asked for while the page is built: it runs once that is on screen."""
        async def go(self=self):
            with contextlib.suppress(Exception):
                await self._area.scroll_to(offset=offset, duration=0)

        with contextlib.suppress(Exception):
            self.app.page.run_task(go)

    # ------------------------------------------------------------------ a text
    def _paragraphs(self) -> list[tuple[str, int, int, int]]:
        """(text, level, start, end) of every paragraph of a document that has
        no pages."""
        from research_library import extract

        source = self.source
        if source.id not in self._texts:
            try:
                segment = extract(self._bytes(), source.kind).segments[0]
                found = [(segment.text[p.start:p.end], p.level, p.start, p.end) for p in segment.paragraphs]
            except Exception:
                found = []
            self._texts = {source.id: found}
        return self._texts[source.id]

    def _text(self, rule: Rule | None) -> tuple[ft.Control, str]:
        ui, paragraphs = self.app.ui, self._paragraphs()
        self.number = min(max(0, self.number), max(0, len(paragraphs) - 1))
        marked = [(place.get("start", 0), place.get("end", 0)) for place in (
            [rule.where, *rule.also] if rule is not None else []) if place.get("end")]
        rows = []
        for text, level, start, end in paragraphs[self.number:self.number + sum(AROUND)]:
            spans, at = [], 0
            for a, b in sorted((max(a, start) - start, min(b, end) - start) for a, b in marked if a < end and b > start):
                spans += [ft.TextSpan(text[at:a]), ft.TextSpan(text[a:b], ft.TextStyle(
                    bgcolor=ui.p.accent_subtle, weight=ft.FontWeight.W_600))]
                at = b
            spans.append(ft.TextSpan(text[at:]))
            rows.append(ft.Text(spans=spans, size=ui.size(15 if level else 14), color=ui.p.text, selectable=True,
                                weight=ft.FontWeight.W_600 if level else None, semantics_label=text,
                                data="req-view-mark" if len(spans) > 1 else None))
        return ft.Column(rows, spacing=tk.SPACE_2, data="req-view-text"), ""
