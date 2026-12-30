"""The Research Handbook on screen (SAI, D29): contents, search and articles.

The text is the versioned source in ``handbook/``, read by
``research_handbook``; this module only draws it, so the program and the PDF
manual never have two texts to keep.

**Where it opens.** Help (F1) leads with the Handbook, the command palette
finds its articles by title and keyword, and every research page has one link
beside its title to the article about what is on screen (:func:`link`). Such a
link opens the article *beside* the page when the window has room for both
(:meth:`HandbookPage.has_room`), so the variables, the checks or the steps of a
tutorial stay in view with the explanation; in a narrow window it opens as a
page, and *Back* returns to the work as it was left.

**Reading with the keyboard and a screen reader.** Text that can be selected
is announced by its plain text, and a link inside a sentence cannot take the
keyboard focus in Flutter. Every article therefore ends with its links as
buttons (*See also*, *Links*, *Sources*), and headings are marked as headings.

The Handbook explains; nothing here changes data, runs an analysis or gives a
confirmation.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
import tempfile

import flet as ft

import research_handbook as rh
import workspace_components as wc
import workspace_tokens as tk
from workspace_text import source_name

ICON = ft.Icons.MENU_BOOK_OUTLINED
ARTICLE_WIDTH = tk.READING_MAX_WIDTH
STACK_BELOW = 520            # a table's cells go one under the other below this width
MIN_PAGE_WIDTH = 640         # what the page keeps when the Handbook is beside it
CODE_FONT = ("Consolas", ["Cascadia Mono", "DejaVu Sans Mono", "monospace"])


def article_on_screen(app, route: str | None = None) -> str | None:
    """The article about what a page shows now: a page with several views or
    methods says which (``handbook_article``), the others have one article.
    None when the Handbook has none (never a guess)."""
    route = route or app.route
    choose = getattr(app.pages.get(route), "handbook_article", None)
    return choose() if choose is not None else rh.article_for(place=route)


def link(app, route: str | None = None, *, data: str = "handbook-link") -> ft.Control | None:
    """The link beside a page's title to the article about it."""
    article = article_on_screen(app, route)
    if article is None:
        return None
    ui = app.ui
    return wc.button(ui, ui.t("handbook.link", title=rh.article_title(article, ui.language)),
                     lambda e: app.pages["handbook"].consult(article), kind="quiet", icon=ICON,
                     data=data)


def rich(ui: wc.Ui, spans, kind=tk.TYPE_BODY_L, *, on_link=None, color: str | None = None,
         data=None) -> ft.Text:
    """One paragraph with its bold, italic, code and link runs. It can be
    selected; its accessible name is the plain text."""
    size, height, weight = kind
    runs = []
    for span in spans:
        look: dict = {}
        action: dict = {}
        if span.bold:
            look["weight"] = ft.FontWeight.W_600
        if span.italic:
            look["italic"] = True
        if span.code:
            look.update(font_family=CODE_FONT[0], font_family_fallback=CODE_FONT[1],
                        bgcolor=ui.p.surface_alt)
        if span.link:
            look.update(color=ui.p.accent, decoration=ft.TextDecoration.UNDERLINE,
                        decoration_color=ui.p.accent)
            if span.link.startswith("https://"):
                action["action"] = ft.OpenUrl(span.link)
            elif on_link is not None:
                action["on_click"] = wc.handler(on_link, span.link)
        runs.append(ft.TextSpan(span.text, style=ft.TextStyle(**look) if look else None, **action))
    return ft.Text(spans=runs, size=ui.size(size), weight=weight, color=color or ui.p.text,
                   style=ft.TextStyle(height=height / size), selectable=True,
                   semantics_label=rh.plain(spans) or None, data=data)


class ArticleView:
    """Draws an article's blocks, in the page and in the pane beside it.

    ``name`` starts the ``data`` and the scroll keys of what it draws, so the
    page's headings and the pane's never share a key."""

    def __init__(self, app, name: str, width: float, on_link, on_copied):
        self.app, self.ui = app, app.ui
        self.name, self.width = name, width
        self.on_link, self.on_copied = on_link, on_copied
        self._quotes = 0

    def text(self, spans, kind=tk.TYPE_BODY_L, **kwargs) -> ft.Text:
        return rich(self.ui, spans, kind, on_link=self.on_link, **kwargs)

    def heading(self, value: str, kind, *, key: str | None = None, data=None) -> ft.Control:
        """A heading a screen reader can jump to, and the page can scroll to."""
        return ft.Semantics(header=True, content=wc.heading(self.ui, value, kind, data=data),
                            key=ft.ScrollKey(f"{self.name}-{key}") if key else None)

    def block(self, block: rh.Block) -> ft.Control:
        return getattr(self, f"_{block.kind}")(block)

    def blocks(self, blocks) -> list[ft.Control]:
        return [self.block(block) for block in blocks]

    def _heading(self, block):
        return ft.Container(
            self.heading(block.text, tk.TYPE_TITLE_M if block.level == 2 else tk.TYPE_TITLE_S,
                         key=block.anchor),
            padding=ft.Padding.only(top=tk.SPACE_3 if block.level == 2 else tk.SPACE_1))

    def _paragraph(self, block):
        return self.text(block.spans)

    def _bullets(self, block):
        return self._list([("•", item) for item in block.items])

    def _steps(self, block):
        return self._list([(f"{number}.", item)
                           for number, item in enumerate(block.items, start=1)])

    def _list(self, items) -> ft.Control:
        ui = self.ui
        rows = []
        for mark, spans in items:
            row: list[ft.Control] = [
                ft.Container(wc.text(ui, mark, tk.TYPE_BODY_L, color=ui.p.text_secondary),
                             width=ui.size(22), alignment=ft.Alignment.TOP_RIGHT),
                ft.Container(self.text(spans), expand=True)]
            rows.append(ft.Row(row, spacing=tk.SPACE_2,
                               vertical_alignment=ft.CrossAxisAlignment.START))
        return ft.Column(rows, spacing=tk.SPACE_2, tight=True)

    def _table(self, block):
        if self.width / self.app.text_scale * 100 < STACK_BELOW:
            return self._stacked(block)
        ui = self.ui
        header, *body = block.rows
        weights = [min(34, max(8, *(len(rh.plain(row[column])) for row in block.rows)))
                   for column in range(len(header))]

        def line(cells, *, first: bool = False) -> ft.Control:
            made = [ft.Container(self.text(
                [rh.Span(s.text, True, s.italic, s.code, s.link) for s in cell] if first else cell,
                tk.TYPE_BODY), expand=weight) for cell, weight in zip(cells, weights)]
            return ft.Container(
                ft.Row(made, spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.START),
                padding=ft.Padding.symmetric(horizontal=tk.SPACE_1, vertical=tk.SPACE_2),
                border=ft.Border(bottom=ft.BorderSide(1, ui.p.border_strong) if first
                                 else ft.BorderSide(0.5, ui.p.border)))

        # APA 7: horizontal rules only.
        return ft.Container(
            ft.Column([line(header, first=True), *(line(row) for row in body)], spacing=0,
                      tight=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            border=ft.Border(top=ft.BorderSide(1.5, ui.p.text),
                             bottom=ft.BorderSide(1.5, ui.p.text)))

    def _stacked(self, block):
        """A table in a narrow place: each row as a small list, every value
        under its column's name, so nothing is cut or scrolls sideways."""
        ui = self.ui
        header, *body = block.rows
        rows = []
        for row in body:
            cells: list[ft.Control] = [self.text(
                [rh.Span(s.text, True, s.italic, s.code, s.link) for s in row[0]], tk.TYPE_BODY)]
            for name, cell in zip(header[1:], row[1:]):
                if rh.plain(cell).strip():
                    cells.append(self.text(
                        [rh.Span(rh.plain(name) + ": ", italic=True), *cell], tk.TYPE_BODY))
            rows.append(ft.Container(
                ft.Column(cells, spacing=2, tight=True),
                padding=ft.Padding.symmetric(vertical=tk.SPACE_2),
                border=ft.Border(bottom=ft.BorderSide(0.5, ui.p.border))))
        return ft.Container(ft.Column(rows, spacing=0, tight=True,
                                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                            border=ft.Border(top=ft.BorderSide(1.5, ui.p.text)))

    def _note(self, block):
        ui = self.ui
        background, foreground, icon = wc.TONES[block.tone]
        return ft.Container(
            ft.Row([ft.Icon(icon, color=getattr(ui.p, foreground), size=20,
                            semantics_label=ui.t(f"handbook.tone.{block.tone}")),
                    ft.Container(self.text(block.spans, tk.TYPE_BODY), expand=True)],
                   spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.START),
            bgcolor=getattr(ui.p, background), border_radius=ui.radius("card"),
            padding=tk.SPACE_4)

    def _quote(self, block):
        """Wording to adapt, with a button that copies it."""
        ui = self.ui
        self._quotes += 1
        return ft.Container(
            ft.Row([ft.Container(self.text(block.spans), expand=True),
                    ft.IconButton(
                        icon=ft.Icons.CONTENT_COPY, tooltip=ui.t("handbook.copy"),
                        action=ft.CopyToClipboard(block.text), on_click=self.on_copied,
                        icon_color=ui.p.text_secondary, icon_size=18,
                        data=f"{self.name}-copy-{self._quotes}")],
                   spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.START),
            border=ft.Border(left=ft.BorderSide(3, ui.p.accent)), bgcolor=ui.p.surface_alt,
            padding=ft.Padding.only(left=tk.SPACE_4, top=tk.SPACE_2, bottom=tk.SPACE_2,
                                    right=tk.SPACE_1))


def outside_links(article: rh.Article) -> list[tuple[str, str]]:
    """The web addresses an article's text links to: (its words, address)."""
    found: dict[str, str] = {}
    for block in article.blocks:
        for span in block.every_span():
            if span.link.startswith("https://"):
                found.setdefault(span.link, span.text)
    return [(words, address) for address, words in found.items()]


class HandbookPage:
    PANE_WIDTH = 380

    def __init__(self, app):
        self.app = app
        self.article_id: str | None = None        # None: the contents or a search
        self.query = ""                           # the search on screen
        self.typed = ""                           # what is written in the search field
        self.origin = "help"                      # the page the reader came from
        self.trail: list[tuple[str | None, str]] = []     # (article, search) before this one
        # The article beside the pages (None: closed) and those before it.
        self.pane_article: str | None = None
        self.pane_trail: list[str] = []
        self._pane_made: tuple | None = None      # what the pane on screen was built from
        self._pane_focus = False

    # ------------------------------------------------------------- source
    def book(self) -> rh.Handbook:
        return rh.load(self.app.session.language)

    # --------------------------------------------------------- navigation
    def read(self, article_id: str | None = None, *, heading: str | None = None,
             query: str = "") -> None:
        """Show an article as a page (None: the contents, or the results of
        ``query``). ``heading`` is the anchor to scroll to."""
        app = self.app
        if app.route != "handbook":
            self.origin, self.trail = app.route, []
        elif (self.article_id, self.query) != (article_id, query):
            self.trail.append((self.article_id, self.query))
        self._show(article_id, query, heading)

    def back(self, e=None) -> None:
        """The article, the search or the contents before this one; from the
        first of them, the page the reader came from."""
        if not self.trail:
            self.app.navigate(self.origin)
            return
        article_id, query = self.trail.pop()
        self._show(article_id, query, None)

    def _show(self, article_id: str | None, query: str, heading: str | None) -> None:
        app = self.app
        self.article_id, self.query, self.typed = article_id, query, query
        app.request_focus("handbook-search" if article_id is None else "handbook-back")
        app.navigate("handbook")
        if heading:
            app.scroll_to_key(f"handbook-{heading}")
        else:
            app.scroll_to_top()

    def follow(self, article_id: str) -> None:
        """A link inside the page's article."""
        self.read(article_id)

    def consult(self, article_id: str) -> None:
        """From a page's link: beside the page when both fit, else as a page
        with a way back."""
        if self.has_room():
            self.pane_article, self.pane_trail = article_id, []
            self._pane_focus = True
            self.app.render()
        else:
            self.read(article_id)

    # --------------------------------------------------------------- pane
    def has_room(self) -> bool:
        """The window is wide enough for a page and the Handbook beside it."""
        app = self.app
        width = int(getattr(app.page, "width", None) or 1280)
        sidebar = tk.SIDEBAR_EXPANDED if app.sidebar_expanded else tk.SIDEBAR_COLLAPSED
        return width - sidebar - self.PANE_WIDTH - 2 * tk.SPACE_6 >= MIN_PAGE_WIDTH

    def pane_shown(self) -> bool:
        """Open, with room for it, and not while the Handbook is the page."""
        return (self.pane_article is not None and self.app.route != "handbook"
                and self.has_room())

    def pane_state(self) -> tuple | None:
        """What the pane's content depends on: while it stays the same the
        pane on screen is kept, with its scroll position (the chrome is
        rebuilt at every render)."""
        app = self.app
        if not self.pane_shown():
            return None
        session = app.session
        return (self.pane_article, tuple(self.pane_trail), session.language, session.theme,
                session.accent, session.corners, app.text_scale, app.density, app.typeface)

    def pane(self) -> ft.Control:
        """The article beside the page: its own title row and scroll."""
        ui, article = self.app.ui, self.book().article(self.pane_article)
        inner = self.PANE_WIDTH - 2 * tk.SPACE_4
        view = ArticleView(self.app, "handbook-pane", inner, self._pane_follow, self._copied)
        focus, self._pane_focus = self._pane_focus, False
        close = wc.icon_button(ui, ft.Icons.CLOSE, ui.t("handbook.pane_close"), self.close_pane,
                               data="handbook-pane-close")
        if focus:
            close.autofocus = True
        bar: list[ft.Control] = []
        if self.pane_trail:
            bar.append(wc.icon_button(
                ui, ft.Icons.ARROW_BACK,
                ui.t("handbook.back", place=rh.article_title(self.pane_trail[-1], ui.language)),
                self._pane_back, data="handbook-pane-back"))
        label = wc.caption(ui, ui.t("nav.handbook"))
        label.expand = True
        bar += [label,
                wc.icon_button(ui, ft.Icons.OPEN_IN_FULL, ui.t("handbook.pane_page"),
                               self._pane_to_page, data="handbook-pane-page"),
                close]
        body = [view.heading(article.title, tk.TYPE_TITLE_M, data="handbook-pane-title"),
                wc.text(ui, article.summary, tk.TYPE_BODY, color=ui.p.text_secondary,
                        selectable=True),
                *view.blocks(article.blocks), *self._links(article, view)]
        return ft.Container(
            ft.Column([
                ft.Row(bar, spacing=tk.SPACE_1, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column(body, spacing=tk.SPACE_3, scroll=ft.ScrollMode.AUTO, expand=True,
                          horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                          data="handbook-pane-article"),
            ], spacing=tk.SPACE_2, expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            width=self.PANE_WIDTH, bgcolor=ui.p.surface, padding=tk.SPACE_4,
            border=ft.Border(left=ft.BorderSide(1, ui.p.border)), data="handbook-pane")

    def close_pane(self, e=None) -> None:
        self.pane_article, self.pane_trail = None, []
        self.app.request_focus("handbook-link")
        self.app.render()

    def _pane_follow(self, article_id: str) -> None:
        self.pane_trail.append(self.pane_article)
        self.pane_article, self._pane_focus = article_id, True
        self.app.render()

    def _pane_back(self, e=None) -> None:
        self.pane_article, self._pane_focus = self.pane_trail.pop(), True
        self.app.render()

    def _pane_to_page(self, e=None) -> None:
        article_id = self.pane_article
        self.pane_article, self.pane_trail = None, []
        self.read(article_id)

    def _beside(self, e=None) -> None:
        """The page's article moves beside the page the reader came from."""
        self.pane_article, self.pane_trail, self._pane_focus = self.article_id, [], True
        self.app.navigate(self.origin)

    # --------------------------------------------------------------- page
    def build(self) -> ft.Control:
        app = self.app
        content = self._article_page() if self.article_id else self._contents_page()
        return app.constrained(
            ft.Column(content, spacing=tk.SPACE_4, data="handbook-page",
                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            ARTICLE_WIDTH + 2 * tk.SPACE_5 if self.article_id else tk.CONTENT_MAX_WIDTH)

    def _place_name(self) -> str:
        """Where *Back* leads: an article, the search, the contents or a page."""
        ui = self.app.ui
        if self.trail:
            article_id, query = self.trail[-1]
            if article_id:
                return rh.article_title(article_id, ui.language)
            return ui.t("handbook.search_for", query=query) if query else \
                ui.t("handbook.contents")
        return ui.t(PAGE_NAMES.get(self.origin, f"nav.{self.origin}"))

    def _back_button(self) -> ft.Control:
        ui = self.app.ui
        return wc.button(ui, ui.t("handbook.back", place=self._place_name()), self.back,
                         kind="quiet", icon=ft.Icons.ARROW_BACK, data="handbook-back")

    def _draft_note(self) -> list[ft.Control]:
        ui = self.app.ui
        if ui.language not in rh.DRAFT_LANGUAGES:
            return []
        return [wc.caption(ui, ui.t("handbook.draft"), color=ui.p.text_secondary,
                           data="handbook-draft")]

    # ----------------------------------------------------------- contents
    def _contents_page(self) -> list[ft.Control]:
        app, ui, book = self.app, self.app.ui, self.book()
        field = wc.text_field(ui, ui.t("handbook.search"), self.typed, expand=True,
                              hint=ui.t("handbook.search_hint"), on_change=self._typed,
                              data="handbook-search")
        field.on_submit = self.search
        field.prefix_icon = ft.Icons.SEARCH
        search = [ft.Row([field, wc.button(ui, ui.t("handbook.search_button"), self.search,
                                           kind="primary", data="handbook-search-run")],
                         spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)]
        content: list[ft.Control] = [
            ft.Row([self._back_button()]),
            wc.page_header(ui, ui.t("nav.handbook"), ui.t("handbook.subtitle"), actions=[
                wc.button(ui, ui.t("handbook.pdf_open"), self.open_pdf,
                          icon=ft.Icons.PICTURE_AS_PDF_OUTLINED, data="handbook-pdf"),
                wc.button(ui, ui.t("handbook.pdf_save"), self.save_pdf, kind="quiet",
                          icon=ft.Icons.SAVE_ALT, data="handbook-pdf-save")]),
            wc.card(ui, search, padding=tk.SPACE_4, data="handbook-search-card"),
        ]
        content += self._found(book) if self.query else self._parts(book)
        content += [wc.caption(ui, ui.t("handbook.version", version=book.version, date=book.date),
                               color=ui.p.text_secondary, data="handbook-version"),
                    wc.caption(ui, ui.t("handbook.review"), color=ui.p.text_secondary,
                               data="handbook-review"),
                    *self._draft_note()]
        return content

    def _parts(self, book: rh.Handbook) -> list[ft.Control]:
        """Every article under its part, in reading order: two columns when
        there is room, the first read before the second."""
        ui = self.app.ui
        cards = []
        for part in book.parts:
            rows = []
            for article_id in part.articles:
                article = book.article(article_id)
                rows.append(ft.Column([
                    wc.button(ui, article.title, wc.handler(self.read, article_id), kind="quiet",
                              data=f"handbook-open-{article_id}"),
                    ft.Container(wc.caption(ui, article.summary, color=ui.p.text_secondary),
                                 padding=ft.Padding.only(left=tk.SPACE_4))],
                    spacing=0, tight=True))
            cards.append((len(part.articles) + 1, wc.card(
                ui, [ft.Column(rows, spacing=tk.SPACE_2, tight=True)], title=part.title,
                description=part.summary, padding=tk.SPACE_4, data=f"handbook-part-{part.id}")))
        if self.app.content_width / self.app.text_scale * 100 < 900:
            return [card for _, card in cards]
        half, total = [], sum(size for size, _ in cards)
        while cards and sum(size for size, _ in half) + cards[0][0] / 2 <= total / 2:
            half.append(cards.pop(0))
        return [ft.Row([ft.Container(ft.Column([card for _, card in side], spacing=tk.SPACE_4,
                                               horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                                     expand=1) for side in (half, cards)],
                       spacing=tk.SPACE_4, vertical_alignment=ft.CrossAxisAlignment.START)]

    # ------------------------------------------------------------- search
    def _typed(self, e) -> None:
        self.typed = e.control.value or ""        # no page update while typing

    def search(self, e=None) -> None:
        """Enter or the button; an empty field shows the contents."""
        self.read(None, query=" ".join(self.typed.split()))

    def _found(self, book: rh.Handbook) -> list[ft.Control]:
        import research_library as rl

        ui = self.app.ui
        hits = book.search(self.query)
        clear = wc.button(ui, ui.t("handbook.contents"), lambda e: self.read(None), kind="quiet",
                          icon=ft.Icons.LIST, data="handbook-search-clear")
        if not hits:
            return [wc.notice(ui, ui.t("handbook.none", query=self.query), "info",
                              actions=[clear], data="handbook-none")]
        rows: list[ft.Control] = []
        for number, hit in enumerate(hits, start=1):
            article = hit.article
            where = [book.part_of(article.id).title]
            if hit.heading is not None:
                where.append(hit.heading.text)
            marked = [ft.TextSpan(text, style=ft.TextStyle(
                weight=ft.FontWeight.W_700, bgcolor=ui.p.accent_subtle) if found else None)
                for text, found in rl.snippet_parts(hit.snippet)]
            anchor = hit.heading.anchor if hit.heading is not None else None
            rows.append(wc.card(ui, [ft.Column([
                wc.button(ui, article.title,
                          lambda e, a=article.id, h=anchor: self.read(a, heading=h), kind="quiet",
                          data=f"handbook-hit-{number}"),
                ft.Container(ft.Column([
                    wc.caption(ui, " · ".join(where), color=ui.p.text_secondary,
                               data=f"handbook-hit-{number}-where"),
                    ft.Text(spans=marked, size=ui.size(14), color=ui.p.text, selectable=True,
                            semantics_label=rl.plain_snippet(hit.snippet))],
                    spacing=tk.SPACE_1, tight=True), padding=ft.Padding.only(left=tk.SPACE_4)),
            ], spacing=tk.SPACE_1, tight=True)], padding=tk.SPACE_3))
        return [ft.Row([wc.heading(ui, ui.t("handbook.found", query=self.query, count=len(hits)),
                                   tk.TYPE_TITLE_S, data="handbook-found"), clear],
                       wrap=True, spacing=tk.SPACE_3,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column(rows, spacing=tk.SPACE_2, data="handbook-hits",
                          horizontal_alignment=ft.CrossAxisAlignment.STRETCH)]

    # ------------------------------------------------------------ article
    def _article_page(self) -> list[ft.Control]:
        app, ui, book = self.app, self.app.ui, self.book()
        article = book.article(self.article_id)
        width = min(ARTICLE_WIDTH, app.content_width - 2 * tk.SPACE_5)
        view = ArticleView(app, "handbook", width, self.follow, self._copied)
        bar = [self._back_button(),
               wc.button(ui, ui.t("handbook.contents"), lambda e: self.read(None), kind="quiet",
                         icon=ft.Icons.LIST, data="handbook-contents")]
        if self.has_room() and self.origin in BESIDE:
            bar.append(wc.button(ui, ui.t("handbook.beside"), self._beside, kind="quiet",
                                 icon=ft.Icons.VERTICAL_SPLIT_OUTLINED, data="handbook-beside"))
        body: list[ft.Control] = [
            wc.caption(ui, book.part_of(article.id).title, color=ui.p.text_secondary),
            view.heading(article.title, tk.TYPE_TITLE_L, data="handbook-title"),
            wc.text(ui, article.summary, tk.TYPE_BODY_L, color=ui.p.text_secondary,
                    selectable=True),
        ]
        if article.sample:
            body.append(self._sample(article))
        headings = article.headings()
        if len(headings) >= 4:
            body.append(ft.Column([
                wc.section_label(ui, ui.t("handbook.on_this_page")),
                ft.Row([wc.button(ui, heading.text,
                                  lambda e, a=heading.anchor: app.scroll_to_key(f"handbook-{a}"),
                                  kind="quiet", data=f"handbook-jump-{number}")
                        for number, heading in enumerate(headings, start=1)],
                       wrap=True, spacing=0, run_spacing=0)], spacing=0))
        body += [*view.blocks(article.blocks), *self._links(article, view)]
        before, after = book.neighbours(article.id)
        steps = [wc.button(ui, ui.t(key, title=book.article(other).title),
                           wc.handler(self.read, other), kind="quiet", icon=icon, data=data)
                 for key, other, icon, data in (
                     ("handbook.previous", before, ft.Icons.ARROW_BACK, "handbook-previous"),
                     ("handbook.next", after, ft.Icons.ARROW_FORWARD, "handbook-next")) if other]
        return [ft.Row(bar, wrap=True, spacing=tk.SPACE_1),
                wc.card(ui, body, data=f"handbook-article-{article.id}"),
                ft.Row(steps, wrap=True, alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                *self._draft_note()]

    def _links(self, article: rh.Article, view: ArticleView) -> list[ft.Control]:
        """The article's links as buttons: for the keyboard and screen
        readers, and for a reader who has just finished it."""
        ui, book = self.app.ui, self.book()
        controls: list[ft.Control] = []

        def group(title: str, items: list[ft.Control], name: str) -> None:
            if items:
                controls.append(ft.Column([wc.section_label(ui, title), *items], spacing=0,
                                          tight=True, data=f"{view.name}-{name}"))

        follow = view.on_link
        group(ui.t("handbook.see_also"), [
            wc.button(ui, book.article(other).title, wc.handler(follow, other), kind="quiet",
                      icon=ICON, data=f"{view.name}-see-{other}")
            for other in article.links()], "see-also")

        def web(label: str, address: str, name: str) -> ft.Control:
            return wc.button(ui, label, action=ft.OpenUrl(address), kind="quiet",
                             icon=ft.Icons.OPEN_IN_NEW, data=name)

        group(ui.t("handbook.links"), [
            web(words, address, f"{view.name}-link-{number}")
            for number, (words, address) in enumerate(outside_links(article), start=1)], "links")
        sources = [book.sources[key] for key in article.sources]
        # APA 7: the entry with its italics, and the address in full.
        group(ui.t("handbook.sources"), [ft.Column([
            view.text(source.spans, tk.TYPE_CAPTION, color=ui.p.text_secondary),
            web(source.url, source.url, f"{view.name}-source-{number}")],
            spacing=0, tight=True) for number, source in enumerate(sources, start=1)], "sources")
        return [ft.Divider(height=1, color=ui.p.border), *controls] if controls else []

    def _copied(self, e=None) -> None:
        self.app.status(self.app.t("handbook.copied"), "success")

    # ------------------------------------------------------ tutorial data
    def _sample(self, article: rh.Article) -> ft.Control:
        """The dataset of a tutorial or a worked example, one click away, with
        what the click does to the data now open."""
        app, ui = self.app, self.app.ui
        if app.projects.active:
            note = ui.t("handbook.sample_project", title=app.projects.info().title)
        elif app.session.has_data and app.session.source_name != article.sample:
            note = ui.t("handbook.sample_replaces", name=source_name(ui.language,
                                                                      app.session.source_name))
        else:
            note = ui.t("handbook.sample_note")
        return ft.Column([
            ft.Row([wc.button(ui, ui.t("handbook.sample_open"),
                              wc.handler(self.open_sample, article),
                              kind="primary" if article.part == rh.TUTORIALS else "secondary",
                              icon=ft.Icons.SCIENCE_OUTLINED, data="handbook-sample")]),
            wc.caption(ui, note, color=ui.p.text_secondary, data="handbook-sample-note"),
        ], spacing=tk.SPACE_1, tight=True)

    async def open_sample(self, article: rh.Article) -> None:
        """Load the synthetic dataset; the article stays beside the Data page
        when there is room, so its steps or its example can be followed."""
        beside = self.has_room()
        if beside:
            self.pane_article, self.pane_trail = article.id, []
        if not await self.app.load_sample(article.sample):
            self.pane_article = None
        elif not beside:
            self.app.status(self.app.t("handbook.sample_back"), "info")

    # ---------------------------------------------------------------- PDF
    async def open_pdf(self, e=None) -> None:
        """The manual in the system's PDF viewer. A copy is opened, so a
        viewer that keeps the file never blocks an update of the program."""
        from workspace_library import open_with_system

        app = self.app
        language = app.session.language
        name = rh.pdf_name(language)
        try:
            made = await asyncio.to_thread(self._pdf_copy, language)
            await asyncio.to_thread(open_with_system, made)
        except FileNotFoundError:
            app.status(app.t("handbook.pdf_missing"), "danger")
        except Exception as error:
            app.status(app.t("handbook.pdf_failed", error=str(error) or type(error).__name__),
                       "danger")
        else:
            app.status(app.t("handbook.pdf_opened", name=name), "success")

    @staticmethod
    def _pdf_copy(language: str) -> Path:
        source = rh.pdf_path(language)
        data = source.read_bytes()
        folder = Path(tempfile.gettempdir()) / "research-handbook"
        folder.mkdir(parents=True, exist_ok=True)
        version = rh.manifest()["version"]
        target = folder / f"{source.stem}-{version}-{len(data)}.pdf"
        if not target.is_file() or target.read_bytes() != data:
            target.write_bytes(data)
        return target

    async def save_pdf(self, e=None):
        app = self.app
        source = rh.pdf_path(app.session.language)
        if not source.is_file():
            app.status(app.t("handbook.pdf_missing"), "danger")
            return None

        def write(path: Path) -> None:
            Path(path).write_bytes(source.read_bytes())

        return await app.save_file(app.t("handbook.pdf_save"), source.name, "pdf", write)


# Pages without a sidebar name of their own.
PAGE_NAMES = {"handbook": "nav.handbook", "import": "imp.title", "charts": "chart.title",
              "library": "library.title", "requirements": "req.page.title",
              "planner": "planner.title"}
# Pages an article can stay beside (its reader works there).
BESIDE = ("home", "project", "data", "questionnaires", "import", "analyze", "results", "reports",
          "charts", "library", "review", "requirements", "planner")
