"""The Research Handbook: one versioned source for the program and the PDF.

No Flet here. ``workspace_handbook`` draws the pages and
``tools/build_handbook_pdf.py`` prints the manuals; both read this module, so
there is one text of the Handbook and never a second manual to keep.

**The source** is the folder ``handbook/``, shipped with the program::

    manifest.json             version, date, parts, the articles in order, their
                              sources, and what each method and page opens
    en/<article>.md           the text, one file per article and language
    lv/<article>.md           (LV and RU are drafts for native review)
    ru/<article>.md
    values.json               every statistic an article shows, computed by the
                              engine (tools/handbook_values.py)
    academic_requirements.json   what the Latvian universities' own documents
                              ask for, with links, dates and scope
    references.json           sources (those of statistical_guide are reused)
    terminology.json          one word for one thing in the three languages, for
                              the program, its reports and the Handbook
    pdf/                      the manuals made from all of this

The glossary is not a file: it is made from ``statistical_guide.TERMS``, the
terms the program already explains under each result.

**The text** is a small, strict part of Markdown that GitHub also shows:
front matter (``title``, ``summary``, ``keywords``), ``##`` and ``###``
headings, paragraphs, ``-`` and ``1.`` lists, tables, ``> [!NOTE]`` boxes and
plain ``>`` quotes (wording to copy). Inline: ``**bold**``, ``*italic*``,
`` `code` ``, links, to another article (``effect-sizes.md``) or to
``https://``, and citations. Anything else is an error, so a mistake in a file
is found by the tests, not by a reader.

**Citations** are in APA 7 style (D41). The text names a source by its key,
``[@nosek2018]``, ``[@holm; @shaffer1995]`` or ``[@gdpr, Art. 6]``, and the
reader sees "(Nosek et al., 2018)". After an author named in the sentence,
``Stevens [-@stevens1946]`` leaves the year: "Stevens (1946)". The authors and
the year come from the entry in the list of references, so the two cannot
disagree. What an article cites is its list of sources; there is no second
list to keep.

**Numbers** are never typed: ``{{welch.t}}`` is filled in as the program
writes it (2.50, .013), ``{{welch.t|local}}`` as Latvian and Russian theses
write it (2,50; 0,013).

**Search** is offline: the words of the query are stemmed for English,
Latvian and Russian as in the research library (``research_library``) and the
sections ranked by BM25, with titles and keywords counting more.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
FOLDER = ROOT / "handbook"
LANGS = ("en", "lv", "ru")
DATA_FILES = ("manifest.json", "values.json", "academic_requirements.json", "references.json",
              "terminology.json")
GLOSSARY, REFERENCES = "glossary", "references"
TUTORIALS = "tutorials"                 # the part whose articles are done step by step
DRAFT_LANGUAGES = ("lv", "ru")          # not reviewed by a native speaker yet
NOTE_TONES = {"NOTE": "info", "TIP": "success", "IMPORTANT": "info", "WARNING": "warning",
              "CAUTION": "warning"}


class HandbookError(ValueError):
    """A mistake in the Handbook's source (the message names the file)."""


# ================================================================== model
@dataclass(frozen=True)
class Span:
    """A run of text with one look. ``link``: an article id, or a web address."""

    text: str
    bold: bool = False
    italic: bool = False
    code: bool = False
    link: str = ""
    cite: str = ""                  # the key of the source these words cite


@dataclass(frozen=True)
class Block:
    """One piece of an article. ``kind``: heading (level 2 or 3), paragraph,
    bullets, steps, table, note (``tone``) or quote."""

    kind: str
    spans: tuple[Span, ...] = ()
    items: tuple[tuple[Span, ...], ...] = ()
    rows: tuple[tuple[tuple[Span, ...], ...], ...] = ()     # the header row first
    level: int = 0
    tone: str = ""
    anchor: str = ""

    @property
    def text(self) -> str:
        """The block as plain text (search, accessible names, copying)."""
        if self.kind == "table":
            return "\n".join(" · ".join(plain(cell) for cell in row) for row in self.rows)
        if self.items:
            return "\n".join(plain(item) for item in self.items)
        return plain(self.spans)

    def every_span(self):
        yield from self.spans
        for item in self.items:
            yield from item
        for row in self.rows:
            for cell in row:
                yield from cell


@dataclass(frozen=True)
class Source:
    """An entry of the list of references: as plain text, with its italics
    (``spans``), and as the text cites it ("Nosek et al., 2018")."""

    label: str
    url: str
    spans: tuple[Span, ...] = ()
    cited: str = ""

    @property
    def place(self) -> str:
        """The key it is sorted by: by author, and by one author the undated
        works first (APA 7, 9.44–9.48)."""
        return self.label.casefold().replace("(n.d.", "(0")


@dataclass(frozen=True)
class Article:
    id: str
    part: str
    language: str
    title: str
    summary: str
    keywords: tuple[str, ...]
    blocks: tuple[Block, ...]
    sources: tuple[str, ...] = ()
    sample: str = ""                 # a file in examples/ the tutorial opens

    def links(self) -> tuple[str, ...]:
        """The articles this one refers to, each once, in reading order."""
        found: list[str] = []
        for block in self.blocks:
            for span in block.every_span():
                if span.link and not span.link.startswith("http") and span.link not in found:
                    found.append(span.link)
        return tuple(found)

    def headings(self, level: int = 2) -> tuple[Block, ...]:
        return tuple(b for b in self.blocks if b.kind == "heading" and b.level == level)

    def cites(self) -> tuple[str, ...]:
        """The sources its text cites, each once, in reading order."""
        return tuple(dict.fromkeys(span.cite for block in self.blocks
                                   for span in block.every_span() if span.cite))


@dataclass(frozen=True)
class Part:
    id: str
    title: str
    summary: str
    articles: tuple[str, ...]


@dataclass(frozen=True)
class Hit:
    article: Article
    heading: Block | None            # None: the article's beginning
    score: float
    snippet: str                     # matched words marked as in the research library


@dataclass
class Handbook:
    language: str
    version: str
    date: str
    digest: str
    parts: tuple[Part, ...]
    articles: dict[str, Article]
    sources: dict[str, Source]
    methods: dict[str, str]          # method key → article
    places: dict[str, str]           # page (or page/section) → article
    _index: list = field(default_factory=list, repr=False)

    def article(self, article_id: str) -> Article:
        return self.articles[article_id]

    def part_of(self, article_id: str) -> Part:
        return next(p for p in self.parts if article_id in p.articles)

    def order(self) -> list[str]:
        return [a for part in self.parts for a in part.articles]

    def neighbours(self, article_id: str) -> tuple[str | None, str | None]:
        order = self.order()
        at = order.index(article_id)
        return (order[at - 1] if at else None,
                order[at + 1] if at + 1 < len(order) else None)

    def cited_works(self) -> tuple[str, ...]:
        """The keys of the list of references, in its order."""
        return cited_works(self.articles.values(), self.sources)

    def for_method(self, method: str) -> str | None:
        return self.methods.get(method)

    def for_place(self, place: str) -> str | None:
        return self.places.get(place) or self.places.get(place.split("/", 1)[0])

    def search(self, query: str, limit: int = 12) -> tuple[Hit, ...]:
        return _search(self, query, limit)


def plain(spans) -> str:
    return "".join(span.text for span in spans)


# =============================================================== citations
def author_year(label: str) -> tuple[str, str]:
    """Whom and which year an APA entry names, as a text cites it: ("Welch",
    "1947"), ("Shapiro & Wilk", "1965"), ("Delacre et al.", "2017"); a group
    or an undated work by its name."""
    found = re.match(r"^(.{3,200}?)\.? \((\d{4}[a-z]?|n\.d\.)[^)]*\)", label)
    if not found:
        return label.split(". ", 1)[0].rstrip("."), "n.d."
    people = re.split(r",? & |(?<=\.), ", re.sub(r", (?:[JS]r\.|I{2,3}|IV)(?=,| &|$)", "", found.group(1)))
    names = [person.split(",", 1)[0].strip() for person in people]
    return (f"{names[0]} et al." if len(names) > 2 else " & ".join(names)), found.group(2)


_CITATION = re.compile(r"\[(-?@[^\]]*)\]")


def fill_citations(text: str, sources: dict[str, Source], where: str = "") -> str:
    """``[@holm; @shaffer1995]`` as "(Holm, 1979; Shaffer, 1995)", every work
    marked with its key for :func:`parse_inline`; several in one bracket stand
    in the order of the list of references. After a comma comes the place in
    the source: ``[@gdpr, Art. 6]``. ``-@``: the year alone."""
    def one(match: re.Match) -> str:
        works = []
        for piece in match.group(1).split(";"):
            key, _, place = (part.strip() for part in piece.partition(","))
            short, key = key.startswith("-"), key.removeprefix("-")
            source = sources.get(key[1:]) if key.startswith("@") else None
            if source is None:
                raise HandbookError(f"{where}: no source {key!r}")
            words = source.cited.rsplit(", ", 1)[-1] if short else source.cited
            words = f"{words}, {place}" if place else words
            works.append((source.place, f"[{words}](@{key[1:]})"))
        return "(" + "; ".join(words for _, words in sorted(works)) + ")"

    return _CITATION.sub(one, text)


# ================================================================= numbers
def format_value(number, kind: str, style: str = "screen", language: str = "en") -> str:
    """A computed value as text.

    ``screen`` is how the program writes it in every language: a decimal
    point, and no zero before it for quantities that cannot exceed 1 (r, α,
    p). ``local`` differs only in Latvian and Russian: a decimal comma, and
    the zero is written. A p-value brings its sign: "= .013", "< .001"."""
    local = style == "local" and language in ("lv", "ru")
    if kind == "n":
        return f"{int(number)}"
    if kind == "p":
        if number < 0.001:
            return "< 0,001" if local else "< .001"
        text = f"{number:.3f}"
        return "= " + (text.replace(".", ",") if local else text.lstrip("0") or "0")
    digits = {"f1": 1, "f2": 2, "f3": 3, "r2": 2, "r3": 3}.get(kind)
    if digits is None:
        raise HandbookError(f"Unknown kind of value: {kind}")
    rounded = round(float(number), digits)
    text = f"{abs(rounded):.{digits}f}"
    if kind.startswith("r") and not local and abs(rounded) < 1:
        text = text[1:]
    sign = "−" if rounded < 0 and float(text.replace(",", ".")) != 0 else ""
    return sign + (text.replace(".", ",") if local else text)


_VALUE = re.compile(r"\{\{([a-z0-9_.]+)(\|local)?\}\}")


def fill_values(text: str, values: dict, language: str, where: str = "") -> str:
    """``{{key}}`` and ``{{key|local}}`` replaced by their computed values."""
    def one(match: re.Match) -> str:
        found = values.get(match.group(1))
        if found is None:
            raise HandbookError(f"{where}: no computed value {match.group(1)!r}")
        return format_value(found[0], found[1], "local" if match.group(2) else "screen", language)

    filled = _VALUE.sub(one, text)
    if "{{" in filled:
        raise HandbookError(f"{where}: not a value: {filled[filled.index('{{'):][:40]!r}")
    return filled


# ================================================================== parser
_INLINE = re.compile(r"\\\*|\*\*|\*|`(?P<code>[^`]+)`|\[(?P<label>[^\]]+)\]\((?P<target>[^)\s]+)\)")
_STEP = re.compile(r"^(\d+)\. +(.+)$")
_ANCHOR = re.compile(r"[^\w]+")


def anchor_of(text: str, used: set[str]) -> str:
    base = _ANCHOR.sub("-", text.casefold()).strip("-") or "section"
    anchor, number = base, 2
    while anchor in used:
        anchor, number = f"{base}-{number}", number + 1
    used.add(anchor)
    return anchor


def parse_inline(text: str, where: str = "") -> tuple[Span, ...]:
    """``**bold**``, ``*italic*`` (one inside the other too), `` `code` ``,
    links, citations (as :func:`fill_citations` leaves them) and ``\\*`` for an
    asterisk itself. An asterisk or a backtick without its partner is an
    error."""
    spans: list[Span] = []
    bold = italic = False
    at = 0

    def add(piece: str, **look) -> None:
        if "`" in piece or "](" in piece or re.search(r"\[-?@", piece):
            raise HandbookError(f"{where}: unfinished formatting in {text[:60]!r}")
        if piece:
            spans.append(Span(piece, bold=bold, italic=italic, **look))

    for match in _INLINE.finditer(text):
        add(text[at:match.start()])
        at = match.end()
        if match.group() == "\\*":
            spans.append(Span("*", bold=bold, italic=italic))
        elif match.group() == "**":
            bold = not bold
        elif match.group() == "*":
            italic = not italic
        elif match.group("code"):
            spans.append(Span(match.group("code"), bold=bold, italic=italic, code=True))
        else:
            target = match.group("target")
            if target.startswith("@"):
                add(match.group("label"), cite=target[1:])
                continue
            if target.endswith(".md") and "/" not in target:
                target = target[:-3]
            elif not target.startswith("https://"):
                raise HandbookError(f"{where}: link to {target!r} (an article.md or https://)")
            # The words of a link may hold bold and italics: Welch's *t* test.
            spans += [replace(span, bold=span.bold or bold, italic=span.italic or italic,
                              link=target) for span in parse_inline(match.group("label"), where)]
    add(text[at:])
    if bold or italic:
        raise HandbookError(f"{where}: unfinished formatting in {text[:60]!r}")
    return tuple(spans)


def parse_front_matter(text: str, where: str) -> tuple[dict[str, str], str]:
    lines = text.split("\n")
    if lines[0] != "---" or "---" not in lines[1:]:
        raise HandbookError(f"{where}: the file begins with --- title, summary, keywords ---")
    end = lines.index("---", 1)
    found: dict[str, str] = {}
    for line in lines[1:end]:
        key, colon, value = line.partition(":")
        if not colon or key not in ("title", "summary", "keywords") or not value.strip():
            raise HandbookError(f"{where}: front matter line {line!r}")
        found[key] = value.strip()
    missing = {"title", "summary", "keywords"} - set(found)
    if missing:
        raise HandbookError(f"{where}: no {', '.join(sorted(missing))}")
    return found, "\n".join(lines[end + 1:])


def _cells(line: str, where: str) -> tuple[tuple[Span, ...], ...]:
    if not line.endswith("|"):
        raise HandbookError(f"{where}: a table row ends with |: {line[:60]!r}")
    return tuple(parse_inline(cell.strip(), where) for cell in line[1:-1].split("|"))


def parse_blocks(text: str, where: str = "") -> tuple[Block, ...]:
    """The article's body as blocks; HandbookError for anything unknown."""
    blocks: list[Block] = []
    used: set[str] = set()
    lines = text.split("\n")
    at = 0
    while at < len(lines):
        line = lines[at]
        if not line.strip():
            at += 1
            continue
        if line != line.rstrip() or line.startswith((" ", "\t")):
            raise HandbookError(f"{where}: spaces at the start or end of {line[:60]!r}")
        if line.startswith("#"):
            marks, _, title = line.partition(" ")
            if marks not in ("##", "###") or not title:
                raise HandbookError(f"{where}: heading {line!r} (## or ###)")
            spans = parse_inline(title, where)
            blocks.append(Block("heading", spans=spans, level=len(marks),
                                anchor=anchor_of(plain(spans), used)))
            at += 1
            continue
        group = []
        while at < len(lines) and lines[at].strip() and not (group and lines[at].startswith("#")):
            group.append(lines[at])
            at += 1
        blocks.append(_group(group, where))
    return tuple(blocks)


def _group(group: list[str], where: str) -> Block:
    first = group[0]
    if first.startswith("|"):
        if len(group) < 3 or not re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", group[1]):
            raise HandbookError(f"{where}: table without a header line: {first[:60]!r}")
        rows = tuple(_cells(line, where) for line in [group[0], *group[2:]])
        if len({len(row) for row in rows}) != 1:
            raise HandbookError(f"{where}: table rows of different lengths: {first[:60]!r}")
        return Block("table", rows=rows)
    if first.startswith("- "):
        if not all(line.startswith("- ") for line in group):
            raise HandbookError(f"{where}: one line per list item: {group[-1][:60]!r}")
        return Block("bullets", items=tuple(parse_inline(line[2:], where) for line in group))
    if _STEP.match(first):
        found = [_STEP.match(line) for line in group]
        if not all(found) or [int(m.group(1)) for m in found] != list(range(1, len(found) + 1)):
            raise HandbookError(f"{where}: steps are numbered 1., 2., …, one line each: "
                                f"{first[:60]!r}")
        return Block("steps", items=tuple(parse_inline(m.group(2), where) for m in found))
    if first.startswith(">"):
        if not all(line.startswith("> ") for line in group):
            raise HandbookError(f"{where}: every line of a box begins with '> ': {first[:60]!r}")
        inside = [line[2:] for line in group]
        kind = re.fullmatch(r"\[!([A-Z]+)\]", inside[0])
        if kind:
            if kind.group(1) not in NOTE_TONES or len(inside) < 2:
                raise HandbookError(f"{where}: box {inside[0]!r}")
            return Block("note", spans=parse_inline(" ".join(inside[1:]), where),
                         tone=NOTE_TONES[kind.group(1)])
        return Block("quote", spans=parse_inline(" ".join(inside), where))
    if any(line.startswith(("- ", "|", ">")) or _STEP.match(line) for line in group[1:]):
        raise HandbookError(f"{where}: an empty line goes before a list, a table or a box: "
                            f"{first[:60]!r}")
    return Block("paragraph", spans=parse_inline(" ".join(group), where))


# ================================================================= loading
def _read(path: Path) -> str:
    """Text with \\n line ends (a Windows checkout may have \\r\\n)."""
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def _json(folder: Path, name: str) -> dict:
    return json.loads(_read(folder / name))


@lru_cache(maxsize=4)
def manifest(folder: Path = FOLDER) -> dict:
    return _json(folder, "manifest.json")


def article_ids(folder: Path = FOLDER) -> list[str]:
    """Every article written as a file, in reading order."""
    return [a for part in manifest(folder)["parts"] for a in part["articles"]
            if a not in (GLOSSARY, REFERENCES)]


def source_digest(folder: Path = FOLDER) -> str:
    """SHA-256 of the whole source and of the product's name on the cover:
    the PDF manuals carry it, and a test compares it, so a manual made from
    another text, or before a rename, is noticed."""
    from app_identity import display_name
    from statistical_guide import SOURCES, TERMS

    digest = hashlib.sha256("\0".join(map(display_name, LANGS)).encode("utf-8") + b"\0")
    names = [*DATA_FILES, *(f"{lang}/{a}.md" for lang in LANGS for a in article_ids(folder))]
    for name in sorted(names):
        digest.update(name.encode("utf-8") + b"\0" + _read(folder / name).encode("utf-8") + b"\0")
    for term in TERMS.values():
        digest.update(repr((term.key, term.symbol, term.en, term.lv, term.ru,
                            term.source)).encode("utf-8"))
    for key in sorted(SOURCES):
        digest.update(f"{key}\0{SOURCES[key].apa}\0{SOURCES[key].url}".encode("utf-8"))
    return digest.hexdigest()


@lru_cache(maxsize=256)
def article_title(article_id: str, language: str, folder: Path = FOLDER) -> str:
    """An article's title without reading the whole Handbook (page links)."""
    language = language if language in LANGS else "en"
    if article_id in (GLOSSARY, REFERENCES):
        return manifest(folder)["generated"][article_id]["title"][language]
    path = folder / language / f"{article_id}.md"
    return parse_front_matter(_read(path), str(path.name))[0]["title"]


def article_for(*, method: str | None = None, place: str | None = None,
                folder: Path = FOLDER) -> str | None:
    """The article about a method (its key in ``workspace_methods``) or a page."""
    data = manifest(folder)
    if method:
        return data["methods"].get(method)
    if place:
        return data["places"].get(place) or data["places"].get(place.split("/", 1)[0])
    return None


def read_article(article_id: str, language: str, *, folder: Path = FOLDER, part: str = "",
                 values: dict | None = None, sources: dict[str, Source] | None = None) -> Article:
    where = f"handbook/{language}/{article_id}.md"
    data = manifest(folder)
    values = _json(folder, "values.json")["values"] if values is None else values
    sources = all_sources(folder) if sources is None else sources
    front, body = parse_front_matter(_read(folder / language / f"{article_id}.md"), where)
    body = fill_values(body.replace("{{requirements}}", "\x00"), values, language, where)
    body = fill_citations(body, sources, where)
    if "\x00" in body:
        before, _, after = body.partition("\x00")
        blocks = (*parse_blocks(before, where), *requirement_blocks(language, folder),
                  *parse_blocks(after, where))
    else:
        blocks = parse_blocks(body, where)
    about = data["articles"].get(article_id, {})
    article = Article(article_id, part, language, front["title"],
                      fill_values(front["summary"], values, language, where),
                      tuple(k.strip() for k in front["keywords"].split(",") if k.strip()),
                      blocks, sample=about.get("sample", ""))
    return replace(article, sources=in_order(article.cites(), sources))


@lru_cache(maxsize=3)
def load(language: str, folder: Path = FOLDER) -> Handbook:
    """The whole Handbook in one language (English for an unknown one)."""
    language = language if language in LANGS else "en"
    data = manifest(folder)
    values = _json(folder, "values.json")["values"]
    sources = all_sources(folder)
    parts, articles = [], {}
    for part in data["parts"]:
        parts.append(Part(part["id"], part["title"][language], part["summary"][language],
                          tuple(part["articles"])))
        for article_id in part["articles"]:
            if article_id == GLOSSARY:
                articles[article_id] = _glossary(language, data, part["id"], sources,
                                                 _json(folder, "terminology.json")["terms"])
            elif article_id == REFERENCES:
                articles[article_id] = None          # after all others (it lists their sources)
            else:
                articles[article_id] = read_article(article_id, language, folder=folder,
                                                    part=part["id"], values=values,
                                                    sources=sources)
    for part in data["parts"]:
        if REFERENCES in part["articles"]:
            articles[REFERENCES] = _references(language, data, part["id"], sources,
                                               [a for a in articles.values() if a])
    return Handbook(language, data["version"], data["date"], source_digest(folder), tuple(parts),
                    articles, sources, dict(data["methods"]), dict(data["places"]))


@lru_cache(maxsize=4)
def all_sources(folder: Path = FOLDER) -> dict[str, Source]:
    """The entries of ``statistical_guide`` and of ``references.json`` by key.
    A third element in the file is how a text cites a work that has no author
    or no year in APA's sense (a law)."""
    from statistical_guide import SOURCES

    found: dict[str, Source] = {}

    def add(key: str, apa: str, url: str, cited: str = "") -> None:
        spans = parse_inline(apa, f"the source {key}")
        label = plain(spans)
        found[key] = Source(label, url, spans, cited or ", ".join(author_year(label)))

    for key, source in SOURCES.items():
        add(key, source.apa, source.url)
    for key, entry in _json(folder, "references.json")["sources"].items():
        if key in found:
            raise HandbookError(f"handbook/references.json: {key} is already in statistical_guide")
        add(key, *entry)
    return _lettered(found)


def _lettered(sources: dict[str, Source]) -> dict[str, Source]:
    """Works of the same people in the same year as 1998a and 1998b, in the
    order of their titles (APA 7, 8.19 and 9.47)."""
    alike: dict[str, list[str]] = {}
    for key, source in sources.items():
        year = re.match(r"^.{3,200}? \(\d{4}\)", source.label)
        if year:
            alike.setdefault(year.group(0), []).append(key)
    found = dict(sources)
    for head, keys in alike.items():
        if len(keys) < 2:
            continue
        for letter, key in zip("abcdefgh", sorted(keys, key=lambda k: sources[k].label.casefold())):
            old, year = sources[key], head[-5:-1]
            first, rest = old.spans[0], old.spans[1:]
            found[key] = replace(
                old, label=old.label.replace(f"({year})", f"({year}{letter})", 1),
                spans=(replace(first, text=first.text.replace(f"({year})", f"({year}{letter})", 1)),
                       *rest),
                cited=re.sub(rf"{year}$", f"{year}{letter}", old.cited))
    return found


def in_order(keys, sources: dict[str, Source]) -> tuple[str, ...]:
    """Sources as a list of references has them (APA 7)."""
    return tuple(sorted(dict.fromkeys(keys), key=lambda key: sources[key].place))


def cited_works(articles, sources: dict[str, Source]) -> tuple[str, ...]:
    """The keys of every work the articles cite, as the list has them."""
    return in_order((key for article in articles if article for key in article.sources), sources)


def _generated(language: str, data: dict, article_id: str) -> tuple[str, str, tuple[str, ...]]:
    about = data["generated"][article_id]
    return (about["title"][language], about["summary"][language],
            tuple(k.strip() for k in about["keywords"][language].split(",")))


def _plain(name: str) -> tuple[str, str]:
    """What a list of names is sorted by: without marks and accents first, so
    that Latvian š stands with s."""
    text = _ANCHOR.sub(" ", name).strip().casefold()
    bare = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    return bare, text


def _glossary(language: str, data: dict, part: str, sources: dict[str, Source],
              names: list[dict]) -> Article:
    """The program's own terms (statistical_guide), each with its source, and
    the few words of the articles that the program never shows as a symbol
    (``words`` in the manifest), in alphabetical order of their plain
    letters; then the names of things in the three languages (``names``,
    terminology.json), the reader's own language first."""
    from statistical_guide import TERMS

    title, summary, keywords = _generated(language, data, GLOSSARY)
    entries = [(term.symbol, term.explanation(language), term.source) for term in TERMS.values()]
    entries += [(row["word"][language], row["text"][language], "")
                for row in data["generated"][GLOSSARY].get("words", ())]
    entries.sort(key=lambda entry: _ANCHOR.sub("", entry[0]).casefold())
    blocks = [Block("paragraph", spans=(
        Span(name, bold=True), Span(" — " + (text.removesuffix(".") if source else text)),
        *((Span(" ("), Span(sources[source].cited, cite=source), Span(").")) if source else ())))
        for name, text, source in entries]
    table = data["generated"][GLOSSARY]["names"]
    order = (language, *(other for other in LANGS if other != language))
    rows = sorted((tuple(row[lang] for lang in order) for row in names), key=lambda row: _plain(row[0]))
    blocks += [Block("heading", spans=(Span(table["title"][language]),), level=2, anchor="names"),
               Block("paragraph", spans=(Span(table["text"][language]),)),
               Block("table", rows=tuple(tuple((Span(cell),) for cell in row) for row in (
                   tuple(table["columns"][language][lang] for lang in order), *rows)))]
    return Article(GLOSSARY, part, language, title, summary, keywords, tuple(blocks),
                   in_order((term.source for term in TERMS.values()), sources))


def _references(language: str, data: dict, part: str, sources: dict[str, Source],
                articles: list[Article]) -> Article:
    """The list of references: every work an article cites, and no other."""
    title, summary, keywords = _generated(language, data, REFERENCES)
    blocks = (Block("bullets", items=tuple(
        (*sources[key].spans, Span(" "), Span(sources[key].url, link=sources[key].url))
        for key in cited_works(articles, sources))),)
    return Article(REFERENCES, part, language, title, summary, keywords, blocks)


# ============================================= requirements of universities
def requirements(folder: Path = FOLDER) -> dict:
    return _json(folder, "academic_requirements.json")


def requirement_blocks(language: str, folder: Path = FOLDER) -> tuple[Block, ...]:
    """``academic_requirements.json`` as an article's sections: one heading
    per university, one per document, with what it says and where."""
    data = requirements(folder)
    words = {key: row[language] for key, row in data["words"].items()}
    blocks: list[Block] = []
    used: set[str] = set()
    for university in data["universities"]:
        name = university["name"][language]
        blocks.append(Block("heading", spans=(Span(name),), level=2, anchor=anchor_of(name, used)))
        for profile in (p for p in data["profiles"] if p["university"] == university["id"]):
            title = profile["title"][language]
            blocks.append(Block("heading", spans=(Span(title),), level=3,
                                anchor=anchor_of(title, used)))
            document = profile["document"]
            blocks.append(Block("paragraph", spans=(
                Span(f"{words['applies']}: ", bold=True), Span(profile["applies"][language] + " "),
                Span(f"{words['document']}: ", bold=True),
                Span(document["title"], link=document["url"]),
                Span(f" ({document['approved'][language]}). {words['read']} {data['read_on']}."))))
            blocks.append(Block("bullets", items=tuple(
                (Span(rule["text"][language] + " "), Span(f"({rule['where'][language]})",
                                                         italic=True))
                for rule in profile["rules"])))
    return tuple(blocks)


# ================================================================== search
# What a query word adds when it stands in the title, the keywords or a
# section's heading, beside its BM25 weight in the text. A title counts more,
# the more of it the query covers, so "correlation" opens the article
# "Correlation" before "From correlation to regression".
TITLE_WEIGHT, KEYWORD_WEIGHT, HEADING_WEIGHT = 3.0, 1.5, 1.5


@dataclass(frozen=True)
class _Section:
    article: Article
    heading: Block | None
    text: str                       # what is searched and what a snippet is cut from
    words: dict                     # folded token → times in the text
    length: int
    title: tuple[str, ...] = ()     # only the article's first section: its names
    keywords: tuple[str, ...] = ()  # count once, not in every section
    named: tuple[str, ...] = ()     # the heading's words


def _names(text: str) -> tuple[str, ...]:
    """The folded words of a title without its function words."""
    from research_library import STOPWORDS, fold_yo, tokens

    found = tokens(fold_yo(text))
    return tuple(t for t in found if t not in STOPWORDS) or tuple(found)


def _sections(book: Handbook) -> list[_Section]:
    from research_library import fold_yo, tokens

    found = []
    for article_id in book.order():
        article = book.articles[article_id]
        groups: list[tuple[Block | None, list[Block]]] = [(None, [])]
        for block in article.blocks:
            if block.kind == "heading":
                groups.append((block, []))
            else:
                groups[-1][1].append(block)
        for heading, blocks in groups:
            body = " ".join(b.text.replace("\n", " ") for b in blocks)
            if heading is None:
                body = f"{article.summary} {body}".strip()
            if not body:
                continue
            words = tokens(fold_yo(body))
            count: dict[str, int] = {}
            for word in words:
                count[word] = count.get(word, 0) + 1
            first = heading is None
            found.append(_Section(article, heading, body, count, len(words),
                                  _names(article.title) if first else (),
                                  _names(" ".join(article.keywords)) if first else (),
                                  () if first else _names(heading.text)))
    return found


def _search(book: Handbook, query: str, limit: int, per_article: int = 2) -> tuple[Hit, ...]:
    from research_library import B, K1, fold_token, python_snippet, query_terms

    terms = query_terms(query)
    if not terms:
        return ()
    if not book._index:
        book._index.extend(_sections(book))
    sections = book._index
    average = sum(s.length for s in sections) / len(sections)
    wanted = [(fold_token(term.text), term.prefix) for term in terms]

    def is_in(words, text: str, prefix: bool) -> int:
        return sum(1 for w in words if (w.startswith(text) if prefix else w == text))

    counts = [[sum(n for word, n in section.words.items()
                   if (word.startswith(text) if prefix else word == text))
               for text, prefix in wanted] for section in sections]
    weights = []
    for column in range(len(wanted)):
        having = sum(1 for row in counts if row[column])
        weights.append(max(1e-6, math.log(1 + (len(sections) - having + 0.5) / (having + 0.5))))
    scored = []
    for section, found in zip(sections, counts):
        covered = sum(is_in(section.title, *term) for term in wanted) / max(1, len(section.title))
        score, matched = 0.0, 0
        for idf, frequency, term in zip(weights, found, wanted):
            value = frequency * (K1 + 1) / (
                frequency + K1 * (1 - B + B * section.length / average)) if frequency else 0.0
            if is_in(section.title, *term):
                value += TITLE_WEIGHT * (1 + min(1.0, covered)) / 2
            if is_in(section.keywords, *term):
                value += KEYWORD_WEIGHT
            if is_in(section.named, *term):
                value += HEADING_WEIGHT
            matched += bool(value)
            score += idf * value
        if score:
            # A section with every word of the query comes before one with some,
            # and the article that explains a thing before the tutorial that uses it.
            share = matched / len(wanted) * (0.8 if section.article.part == TUTORIALS else 1)
            scored.append((score * share, section))
    scored.sort(key=lambda pair: -pair[0])
    hits: list[Hit] = []
    shown: dict[str, int] = {}
    for score, section in scored:
        if len(hits) == limit:
            break
        if shown.get(section.article.id, 0) < per_article:
            shown[section.article.id] = shown.get(section.article.id, 0) + 1
            hits.append(Hit(section.article, section.heading, score,
                            python_snippet(section.text, terms)))
    return tuple(hits)


# ==================================================================== PDF
def pdf_name(language: str) -> str:
    return f"Research-Handbook-{(language if language in LANGS else 'en').upper()}.pdf"


def pdf_path(language: str, folder: Path = FOLDER) -> Path:
    return folder / "pdf" / pdf_name(language)
