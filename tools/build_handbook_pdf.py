"""Print the Research Handbook as PDF manuals, from the program's own source.

    python tools/build_handbook_pdf.py                  # EN, LV and RU into handbook/pdf/
    python tools/build_handbook_pdf.py --language lv
    python tools/build_handbook_pdf.py --check          # are the committed manuals current?

The text comes from ``research_handbook.load()``, the same call the program
draws its Handbook from, so there is one text and never a second manual. Run
this after any change under ``handbook/`` (or to a term or a source in
``statistical_guide.py``): ``tests/test_research_handbook.py`` compares the
digest printed on a manual's second page with the source and fails when a
manual was made from an older text.

Chromium prints the pages through Playwright, as the browser checks and the
screenshots of this project do (Node with Playwright; no Python package of
its own). The manual is A4 with an outline, tags and a language for screen
readers, links between the articles, and page numbers in the contents and
beside every link. Chromium cannot print a page number for a link, so the
manual is printed, its outline is read, and it is printed again with the
numbers until they no longer change.
"""

from __future__ import annotations

import argparse
import base64
from html import escape
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import app_identity  # noqa: E402
import research_handbook as rh  # noqa: E402
from workspace_text import t  # noqa: E402

FONTS = ROOT / "tools" / "handbook_fonts"
FACES = (("Handbook Serif", "handbook-serif", (("regular", 400, "normal"), ("italic", 400, "italic"),
                                               ("semibold", 600, "normal"),
                                               ("semibold-italic", 600, "italic"))),
         ("Handbook Sans", "handbook-sans", (("regular", 400, "normal"), ("italic", 400, "italic"),
                                             ("semibold", 600, "normal"),
                                             ("semibold-italic", 600, "italic"))),
         ("Handbook Code", "handbook-code", (("regular", 400, "normal"),)))
MAX_PASSES = 5
DIGEST_SHOWN = 16              # characters of the source digest printed in the manual

PRINT_JS = """
const { chromium } = require('playwright');
(async () => {
  const [source, target] = process.argv.slice(2);
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto('file://' + source, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.pdf({ path: target, preferCSSPageSize: true, printBackground: true,
                     tagged: true, outline: true });
  } finally {
    await browser.close();
  }
})().catch((error) => { console.error(error); process.exit(1); });
"""

CSS = """
@page { size: A4; margin: 23mm 24mm 22mm;
  @bottom-left { content: "%(running)s"; font: 400 8pt "Handbook Sans"; color: #5B6675; }
  @bottom-right { content: counter(page); font: 400 8pt "Handbook Sans"; color: #5B6675; } }
@page :first { margin: 0; @bottom-left { content: none } @bottom-right { content: none } }
* { box-sizing: border-box; }
html { font: 400 10.4pt/1.5 "Handbook Serif"; color: #1A2430; }
body { margin: 0; }
p, ul, ol, table, aside, blockquote { margin: 0 0 3mm; }
p, li { orphans: 2; widows: 2; hyphens: manual; }
/* pre-wrap keeps the space where a long heading continues on a second line: Chromium
   drops it otherwise, and the outline joins the two words. */
h1, h2, h3, h4 { font-family: "Handbook Sans"; font-weight: 600; color: #163A5F;
  line-height: 1.25; break-after: avoid; text-wrap: balance; white-space: pre-wrap; }
h1 { font-size: 23pt; margin: 0 0 3mm; }
h2 { font-size: 16pt; margin: 0 0 1.5mm; }
h3 { font-size: 11.6pt; margin: 4.7mm 0 1.6mm; padding-top: 0.3mm; }
h4 { font-size: 10.4pt; margin: 3.7mm 0 1.2mm; padding-top: 0.3mm; color: #1A2430; }
a { color: #1F4E8C; text-decoration: none; }
code { font: 400 9pt "Handbook Code"; background: #EEF1F5; padding: 0 1mm; border-radius: 0.6mm; }
.cover { height: 297mm; padding: 62mm 26mm 24mm; display: flex; flex-direction: column;
  background: #F6F7F9; border-left: 7mm solid #163A5F; break-after: page; }
.cover img { width: 19mm; height: 19mm; margin-bottom: 9mm; }
.cover h1 { font-size: 35pt; margin: 0 0 5mm; }
.cover .subtitle { font: 400 14pt/1.4 "Handbook Sans"; color: #415570; max-width: 128mm; }
.cover .foot { margin-top: auto; font: 400 10pt/1.5 "Handbook Sans"; color: #415570; }
.imprint { font: 400 9.4pt/1.5 "Handbook Sans"; color: #33404F; break-after: page;
  padding-top: 120mm; }
.contents { break-after: page; }
.contents ol { list-style: none; margin: 0; padding: 0; }
.contents li { break-inside: avoid; }
.contents a { display: flex; align-items: baseline; color: inherit;
  font: 400 9.8pt/1.62 "Handbook Sans"; }
.contents .part { margin-top: 3.4mm; break-inside: auto; }
.contents .part > a { font-weight: 600; color: #163A5F; font-size: 10.4pt; break-after: avoid; }
.contents .part > ol { padding-left: 5mm; }
.contents .dots { flex: 1; border-bottom: 0.25mm dotted #9AA6B4; margin: 0 2mm; min-width: 8mm; }
.contents .page { min-width: 7mm; text-align: right; font-feature-settings: "tnum"; }
.part-head { break-before: page; border-bottom: 0.5mm solid #163A5F; padding-bottom: 3mm;
  margin-bottom: 7mm; }
.part-head p { font: 400 11pt/1.45 "Handbook Sans"; color: #415570; margin: 0; }
/* The hair of padding matters, here and on h3 and h4: without it Chromium 159 writes a
   heading that begins a page twice into the outline ("CorrelationCorrelation"). */
.article { margin-bottom: 11mm; padding-top: 0.3mm; }
.article > .summary { font: 400 10.6pt/1.45 "Handbook Sans"; color: #415570; break-after: avoid;
  margin-bottom: 3.4mm; }
ul, ol { padding-left: 6mm; }
li { margin-bottom: 1.1mm; }
li::marker { color: #5B6675; }
table { width: 100%%; border-collapse: collapse; font: 400 9pt/1.42 "Handbook Sans";
  border-top: 0.45mm solid #1A2430; border-bottom: 0.45mm solid #1A2430; }
th { text-align: left; font-weight: 600; border-bottom: 0.25mm solid #5B6675; vertical-align: bottom; }
td, th { padding: 1.3mm 3mm 1.3mm 0; vertical-align: top; }
td { border-bottom: 0.12mm solid #D3D9E0; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
aside { font: 400 9.6pt/1.46 "Handbook Sans"; background: #EAF0F8; padding: 2.6mm 3.6mm;
  border-left: 0.9mm solid #1F4E8C; break-inside: avoid; }
aside.success { background: #EAF4EE; border-color: #2B6E4B; }
aside.warning { background: #FBF3E3; border-color: #8A5A00; }
aside b.tone { margin-right: 1.4mm; }
blockquote { background: #F3F4F6; border-left: 0.9mm solid #9AA6B4; padding: 2.4mm 3.6mm;
  break-inside: avoid; }
.sources { font: 400 8.4pt/1.4 "Handbook Sans"; color: #5B6675; break-before: avoid; }
.reference li { font: 400 9.2pt/1.45 "Handbook Sans"; break-inside: avoid; overflow-wrap: anywhere; }
.ref { white-space: nowrap; color: #5B6675; font-style: normal; font-weight: 400; }
"""


class ManualError(RuntimeError):
    """The manual cannot be made as it must be."""


# ==================================================================== HTML
class Printed:
    """The Handbook of one language as an HTML page for printing. ``pages``
    maps an article (or ``part:<id>``) to its page number, once known;
    ``headings`` lists every heading written, (level, text)."""

    def __init__(self, book: rh.Handbook, pages: dict[str, int]):
        self.book, self.pages = book, pages
        self.headings: list[tuple[int, str]] = []
        self.here = ""

    def heading(self, level: int, text: str, inner: str | None = None, name: str = "") -> str:
        self.headings.append((level, text))
        name = f' id="{name}"' if name else ""
        return f"<h{level}{name}>{escape(text) if inner is None else inner}</h{level}>"

    def word(self, key: str, **values) -> str:
        return escape(t(self.book.language, key, **values))

    def page_of(self, target: str) -> str:
        return str(self.pages.get(target, 0) or "000")

    # ------------------------------------------------------------- inline
    def spans(self, spans) -> str:
        out = []
        for span in spans:
            text = escape(span.text)
            if span.code:
                text = f"<code>{text}</code>"
            if span.italic:
                text = f"<em>{text}</em>"
            if span.bold:
                text = f"<b>{text}</b>"
            if span.link.startswith("https://"):
                text = f'<a href="{escape(span.link)}">{text}</a>'
            elif span.link:
                text = f'<a href="#{escape(span.link)}">{text}</a>'
                if span.link != self.here:
                    text += f' <span class="ref">({self.page(span.link)})</span>'
            out.append(text)
        return "".join(out)

    def page(self, target: str) -> str:
        return self.word("handbook.page_ref", page=self.page_of(target))

    # ------------------------------------------------------------- blocks
    def block(self, block: rh.Block) -> str:
        if block.kind == "heading":
            # ## is h3: h1 is the part and h2 the article.
            return self.heading(block.level + 1, block.text, self.spans(block.spans))
        if block.kind == "paragraph":
            return f"<p>{self.spans(block.spans)}</p>"
        if block.kind in ("bullets", "steps"):
            tag = "ul" if block.kind == "bullets" else "ol"
            return f"<{tag}>" + "".join(f"<li>{self.spans(i)}</li>" for i in block.items) + f"</{tag}>"
        if block.kind == "table":
            header, *body = block.rows
            weights = [min(34, max(8, *(len(rh.plain(row[c])) for row in block.rows)))
                       for c in range(len(header))]
            columns = "".join(f'<col style="width:{100 * w / sum(weights):.1f}%">' for w in weights)
            head = "".join(f'<th scope="col">{self.spans(cell)}</th>' for cell in header)
            rows = "".join("<tr>" + "".join(f"<td>{self.spans(cell)}</td>" for cell in row) + "</tr>"
                           for row in body)
            return (f"<table><colgroup>{columns}</colgroup><thead><tr>{head}</tr></thead>"
                    f"<tbody>{rows}</tbody></table>")
        if block.kind == "note":
            return (f'<aside class="{block.tone}"><b class="tone">'
                    f'{self.word(f"handbook.tone.{block.tone}")}.</b> {self.spans(block.spans)}</aside>')
        if block.kind == "quote":
            return f"<blockquote>{self.spans(block.spans)}</blockquote>"
        raise ManualError(f"No printed form of a {block.kind} block")

    def article(self, article: rh.Article) -> str:
        self.here = article.id
        reference = " reference" if article.id == rh.REFERENCES else ""
        sources = ""
        if article.sources:
            short = "; ".join(escape(cited(self.book.sources[key].label)) for key in article.sources)
            sources = (f'<p class="sources">{self.word("handbook.sources")} '
                       f'({self.page(rh.REFERENCES)}): {short}.</p>')
        return (f'<section class="article{reference}">{self.heading(2, article.title, name=article.id)}'
                f'<p class="summary">{escape(article.summary)}</p>'
                + "".join(self.block(b) for b in article.blocks) + sources + "</section>")

    # ----------------------------------------------------------- document
    def document(self) -> str:
        book, word = self.book, self.word
        title = t(book.language, "nav.handbook")
        faces = "".join(
            f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-style: {style}; '
            f'src: url("{(FONTS / f"{stem}-{name}.woff2").as_uri()}") format("woff2"); }}\n'
            for family, stem, files in FACES for name, weight, style in files)
        mark = base64.b64encode(app_identity.mark_png(256)).decode("ascii")
        contents = []
        for part in book.parts:
            rows = "".join(
                f'<li><a href="#{a}"><span>{escape(book.article(a).title)}</span>'
                f'<span class="dots"></span><span class="page">{self.page_of(a)}</span></a></li>'
                for a in part.articles)
            contents.append(
                f'<li class="part"><a href="#part-{part.id}"><span>{escape(part.title)}</span>'
                f'<span class="dots"></span><span class="page">{self.page_of(f"part:{part.id}")}'
                f"</span></a><ol>{rows}</ol></li>")
        imprint = [
            f"{escape(app_identity.DISPLAY_NAME)}. {word('handbook.pdf_imprint', version=book.version, date=book.date)}",
            word("handbook.pdf_computed"), word("handbook.pdf_universities"),
            word("handbook.pdf_trademarks"),
            f"{escape(app_identity.COPYRIGHT)} · {escape(app_identity.LICENSE_NAME)} · "
            f"{escape(app_identity.WEBSITE.split('//', 1)[-1])}",
            f"SHA-256 {book.digest[:DIGEST_SHOWN]}"]
        if book.language in rh.DRAFT_LANGUAGES:
            imprint.insert(1, word("handbook.draft"))
        body = [
            f'<div class="cover"><img src="data:image/png;base64,{mark}" alt="">'
            f"{self.heading(1, title)}<p class=\"subtitle\">{word('handbook.pdf_subtitle')}</p>"
            f'<p class="foot">{escape(app_identity.DISPLAY_NAME)}<br>'
            f"{escape(app_identity.DEVELOPER)} · {book.version} · {book.date}</p></div>",
            '<div class="imprint">' + "".join(f"<p>{line}</p>" for line in imprint) + "</div>",
            f'<nav class="contents">{self.heading(1, t(book.language, "handbook.contents"))}<ol>'
            + "".join(contents) + "</ol></nav>"]
        for part in book.parts:
            body.append(f'<header class="part-head">{self.heading(1, part.title, name=f"part-{part.id}")}'
                        f"<p>{escape(part.summary)}</p></header>")
            body += [self.article(book.article(a)) for a in part.articles]
        style = CSS % {"running": f"{t(book.language, 'nav.handbook')} {book.version}"}
        return (f'<!doctype html><html lang="{book.language}"><head><meta charset="utf-8">'
                f"<title>{escape(title)} · {escape(app_identity.PRODUCT)}</title>"
                f"<style>{faces}{style}</style></head><body>" + "".join(body) + "</body></html>")


def cited(label: str) -> str:
    """An APA entry as the text cites it: "Welch (1947)", "Shapiro & Wilk
    (1965)", "Delacre et al. (2017)"; a group or an undated work by name."""
    found = re.match(r"^(.{3,200}?)\.? \((\d{4}|n\.d\.)[^)]*\)", label)
    if not found:
        return label.split(". ", 1)[0].rstrip(".")
    people = re.split(r",? & |(?<=\.), ", found.group(1))
    names = [person.split(",", 1)[0].strip() for person in people]
    shown = f"{names[0]} et al." if len(names) > 2 else " & ".join(names)
    return f"{shown} ({found.group(2)})"


# ================================================================ printing
def print_html(html: str, target: Path) -> bytes:
    with TemporaryDirectory(prefix="handbook-") as folder:
        source, script = Path(folder) / "handbook.html", Path(folder) / "print.js"
        source.write_text(html, encoding="utf-8", newline="\n")
        script.write_text(PRINT_JS, encoding="utf-8", newline="\n")
        env = dict(os.environ)
        npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, check=False,
                             shell=os.name == "nt")
        env["NODE_PATH"] = npm.stdout.strip()
        done = subprocess.run(["node", str(script), str(source), str(target)], cwd=folder, env=env,
                              capture_output=True, text=True, timeout=300, check=False)
        if done.returncode:
            raise ManualError(f"Chromium did not print the manual:\n{done.stderr[-1500:]}")
    return target.read_bytes()


def headings(data: bytes) -> list[tuple[int, str, int]]:
    """The PDF's outline: (level, title, page number)."""
    import pypdfium2 as pdfium

    document = pdfium.PdfDocument(data)
    try:
        found = []
        for item in document.get_toc(max_depth=4):
            title = getattr(item, "title", None) or item.get_title()
            index = getattr(item, "page_index", None)
            if index is None:
                index = item.get_dest().get_index()
            found.append((item.level, title, index + 1))
        return found
    finally:
        document.close()


def page_numbers(book: rh.Handbook, wanted: list[tuple[int, str]],
                 outline: list[tuple[int, str, int]]) -> dict[str, int]:
    """The page of every part and article. The outline must hold every
    heading of the manual, in order and under its own name."""
    if len(outline) != len(wanted):
        raise ManualError(f"The outline has {len(outline)} headings, the manual {len(wanted)}")
    starts = []
    for number, ((level, text), (depth, title, page)) in enumerate(zip(wanted, outline), start=1):
        if " ".join(title.split()) != " ".join(text.split()) or depth != level - 1:
            raise ManualError(f"Heading {number} is {text!r}, the outline says {title!r}")
        if level <= 2:
            starts.append(page)
    order = [key for part in book.parts for key in (f"part:{part.id}", *part.articles)]
    if len(starts) != len(order) + 2:           # the cover and the contents come first
        raise ManualError("The outline does not have a page for every article")
    return dict(zip(order, starts[2:]))


def settle(data: bytes, date: str) -> bytes:
    """The same bytes at every build: Chromium's clock is replaced by the
    Handbook's date (of the same length, so no offset in the file moves)."""
    stamp = f"D:{date.replace('-', '')}000000+00'00'".encode("ascii")
    return re.sub(rb"D:\d{14}\+00'00'", stamp, data)


def check_fonts(data: bytes) -> None:
    """Only the Handbook's own fonts: another one means a character they do
    not have, drawn in whatever font this computer offered."""
    names = {name.decode("ascii") for name in re.findall(rb"/BaseFont /(?:[A-Z]{6}\+)?([\w-]+)", data)}
    foreign = sorted(name for name in names if not name.startswith("Handbook"))
    if foreign or not names:
        raise ManualError(f"Fonts not made for the manual: {foreign or 'none found'}")


def build(language: str, target: Path, *, keep_html: Path | None = None) -> dict:
    book = rh.load(language)
    pages: dict[str, int] = {}
    for passes in range(1, MAX_PASSES + 1):
        printed = Printed(book, pages)
        html = printed.document()
        data = print_html(html, target)
        now = page_numbers(book, printed.headings, headings(data))
        if now == pages:
            break
        pages = now
    else:
        raise ManualError("The page numbers did not settle")
    check_fonts(data)
    target.write_bytes(settle(data, book.date))
    if keep_html is not None:
        keep_html.write_text(html, encoding="utf-8", newline="\n")
    if printed_digest(target) != book.digest[:DIGEST_SHOWN]:
        raise ManualError("The manual does not carry the digest of its source")
    return {"language": language, "passes": passes, "last_article_page": max(pages.values()),
            "bytes": target.stat().st_size}


def printed_digest(path: Path) -> str | None:
    """The beginning of the source digest a manual was made from (its second
    page), or None when the file is missing or says nothing."""
    import pypdfium2 as pdfium

    if not Path(path).is_file():
        return None
    document = pdfium.PdfDocument(Path(path).read_bytes())
    try:
        text = document[1].get_textpage().get_text_bounded() if len(document) > 1 else ""
    finally:
        document.close()
    found = re.search(r"SHA-256\s+([0-9a-f]{%d})" % DIGEST_SHOWN, text)
    return found.group(1) if found else None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--language", choices=rh.LANGS, action="append",
                        help="one language (default: all three)")
    parser.add_argument("--check", action="store_true", help="compare the digests, print nothing")
    parser.add_argument("--html", type=Path, help="also keep the last HTML page here")
    options = parser.parse_args(argv)
    languages = options.language or list(rh.LANGS)
    if options.check:
        wanted = rh.source_digest()[:DIGEST_SHOWN]
        states = {lang: printed_digest(rh.pdf_path(lang)) == wanted for lang in languages}
        for lang, current in states.items():
            print(f"{rh.pdf_name(lang)}: {'current' if current else 'made from another text'}")
        return 0 if all(states.values()) else 1
    (rh.FOLDER / "pdf").mkdir(parents=True, exist_ok=True)
    for lang in languages:
        print(json.dumps(build(lang, rh.pdf_path(lang), keep_html=options.html)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
