"""Invented questionnaires that are printed as tables, for the import tests (docs D53).

One description (:class:`Block`) gives a PDF with real words and rules, and a
Word file. The statements are measured in the type they are printed in, so
that a line ends where the next word has no room, as in a real document. No
wording is taken from a published instrument.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from io import BytesIO

from PIL import ImageFont

import synthetic_documents as sd

LABELS = {"en": ("Never", "Rarely", "Often", "Always"),
          "lv": ("Nekad", "Reti", "Bieži", "Vienmēr"),
          "ru": ("Никогда", "Редко", "Часто", "Всегда")}
STATEMENTS = {
    "en": ("I plan my day in the evening", "My neighbours like to talk about the weather in every season",
           "I read a few pages before I go to sleep, even when the day was long and the lamp is weak",
           "I walk to work", "My friends know where I am when I travel for longer than a few days",
           "I drink tea in the morning", "I write down what I have to buy before I go out",
           "The people at home ask me how my day was and tell me about their own",
           "I look out of the window", "I answer letters on the day on which they arrive",
           "I listen to music while I cook", "My colleagues and I eat together at noon"),
    "lv": ("Es plānoju dienu vakarā", "Mani kaimiņi labprāt runā par laikapstākļiem visos gadalaikos",
           "Pirms miega izlasu dažas lappuses, pat ja diena ir bijusi gara un lampa ir vāja",
           "Es eju uz darbu kājām", "Mani draugi zina, kur es esmu, kad ceļoju ilgāk par dažām dienām",
           "No rīta es dzeru tēju", "Pirms iziešanas pierakstu, kas man jānopērk",
           "Cilvēki mājās jautā, kāda bija mana diena, un stāsta par savējo",
           "Es skatos pa logu", "Uz vēstulēm atbildu tajā dienā, kad tās pienāk",
           "Gatavojot ēst, klausos mūziku", "Mēs ar kolēģiem pusdienojam kopā"),
    "ru": ("Я планирую день вечером", "Мои соседи охотно говорят о погоде в любое время года",
           "Перед сном я читаю несколько страниц, даже если день был длинным, а лампа светит слабо",
           "Я хожу на работу пешком", "Мои друзья знают, где я, когда я уезжаю дольше чем на несколько дней",
           "Утром я пью чай", "Перед выходом я записываю, что мне нужно купить",
           "Люди дома спрашивают, как прошёл мой день, и рассказывают о своём",
           "Я смотрю в окно", "Я отвечаю на письма в тот день, когда они приходят",
           "Я слушаю музыку, пока готовлю", "Мы с коллегами обедаем вместе"),
}
PARTS = {"en": ("At home", "On the way"), "lv": ("Mājās", "Ceļā"), "ru": ("Дома", "В пути")}
TITLES = {"en": "A made-up form about ordinary days", "lv": "Izdomāta anketa par ikdienu",
          "ru": "Вымышленная анкета об обычных днях"}
TOTAL = {"en": "Total score", "lv": "Punktu summa", "ru": "Сумма баллов"}
# Ordinary questions before the table, and a last row of it that is no statement.
ASKED = {"en": ("Your age: ______ years", "Your gender: □ female □ male □ other",
                "What do you study? ____________"),
         "lv": ("Jūsu vecums: ______ gadi", "Jūsu dzimums: □ sieviete □ vīrietis □ cits",
                "Kurā fakultātē Jūs studējat? ____________"),
         "ru": ("Ваш возраст: ______ лет", "Ваш пол: □ женский □ мужской □ другой",
                "На каком факультете Вы учитесь? ____________")}
THANKS = {"en": "Thank you all very much", "lv": "Liels paldies par Jūsu laiku",
          "ru": "Большое спасибо за Ваше время"}


@dataclass(frozen=True)
class Heading:
    text: str


@dataclass(frozen=True)
class Total:
    text: str


@dataclass(frozen=True)
class Block:
    """A heading, a line of text, or a table of ``rows`` (a statement is a
    ``str``). ``cells``: what each row has for its answers; ``labels``: what
    stands over them; ``title``: over the statements."""
    kind: str                                   # "title" | "heading" | "text" | "table"
    text: str = ""
    rows: tuple = ()
    labels: tuple[str, ...] = ()
    cells: tuple[str, ...] = ()
    title: str = ""
    numbers: bool = False


def table(language: str = "en", *, rows=None, cells=("1", "2", "3", "4"), labels=None, title="",
          numbers: bool = False) -> Block:
    return Block("table", rows=tuple(STATEMENTS[language] if rows is None else rows),
                 labels=tuple(LABELS[language] if labels is None else labels), cells=tuple(cells),
                 title=title, numbers=numbers)


def form(language: str = "en", **options) -> list[Block]:
    return [Block("title", TITLES[language]), table(language, **options)]


# ------------------------------------------------------------------------- PDF
WIDE, HIGH = 595.0, 842.0           # points of an A4 page
LEFT, RIGHT, TOP, FOOT = 60.0, 535.0, 60.0, 790.0


@lru_cache(maxsize=4)
def eleven(language: str = "en", *, numbers: bool = False) -> list[Block]:
    """Three questions without numbers, and a table of eight statements whose
    last row is none."""
    return [Block("title", TITLES[language]), *(Block("text", x) for x in ASKED[language]),
            table(language, rows=[*STATEMENTS[language][:8], THANKS[language]], numbers=numbers)]


def intended(language: str = "en") -> list[tuple[str, tuple[str, ...]]]:
    """The wording of the eleven questions and their answers."""
    gender, *options = [x.strip() for x in ASKED[language][1].split("□")]
    return [(ASKED[language][0], ()), (gender, tuple(options)), (ASKED[language][2], ()),
            *((text, LABELS[language]) for text in STATEMENTS[language][:8])]


def answers(question: dict) -> tuple[str, ...]:
    return tuple(question.get("options") or (question.get("value_labels") or {}).values())


def _type(bold: bool):
    path = sd._matplotlib_font()
    return ImageFont.truetype(path.replace("DejaVuSans.ttf", "DejaVuSans-Bold.ttf") if bold else path, 200)


def _length(text: str, size: float, bold: bool = False) -> float:
    return _type(bold).getlength(text) * size / 200


def _lines(text: str, wide: float, size: float, bold: bool = False) -> list[str]:
    lines: list[str] = []
    for word in text.split():
        if lines and _length(f"{lines[-1]} {word}", size, bold) <= wide:
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    return lines or [""]


def as_pdf(blocks, *, rules: str = "grid", size: float = 9.0, repeat: bool = True, divide: bool = True,
           start: float = TOP, middle: bool = False, pad: float = 4.0, aside: bool = False) -> bytes:
    """The blocks on A4 pages. ``rules``: "grid", "level" (between the rows
    only), "shaded" (every second row) or "none". ``repeat``: the head of a
    table is printed again on every page; ``divide``: a statement may go on
    on the next page; ``middle``: the numbers and the answers stand in the
    middle of a row; ``pad``: the room around the text of a cell; ``aside``:
    the answers stand at the left of their cells."""
    step = size * 1.3
    pages: list[list[tuple]] = [[]]
    y = start

    def write(x, top, text, bold=False, big=size):
        pages[-1].append(("text", x, top + 0.8 * big, text, bold, big))

    def new_page():
        nonlocal y
        pages.append([])
        y = TOP

    for block in blocks:
        if block.kind != "table":
            big = size * {"title": 1.8, "heading": 1.3}.get(block.kind, 1.0)
            y += 10
            for line in _lines(block.text, RIGHT - LEFT, big, block.kind != "text"):
                write(LEFT, y, line, block.kind != "text", big)
                y += 1.3 * big
            y += 6
            continue
        count = max(len(block.cells), len(block.labels))
        first = LEFT + (26 if block.numbers else 0)
        narrow = 52.0
        limit = RIGHT - count * narrow
        columns = [*([LEFT] if block.numbers else []), first,
                   *(limit + narrow * k for k in range(count)), RIGHT]
        rows = []                       # (kind, number, lines of the statement, answers)
        if block.labels or block.title:
            rows.append(("head", "No." if block.numbers else "", _lines(
                block.title, limit - first - 2 * pad, size, True), block.labels or ("",) * count))
        n = 0
        for row in block.rows:
            n += isinstance(row, str)
            kind = "item" if isinstance(row, str) else type(row).__name__.lower()
            rows.append((kind, f"{n}." if block.numbers and kind == "item" else "", _lines(
                row if isinstance(row, str) else row.text, limit - first - 2 * pad, size, kind != "item"),
                block.cells if kind == "item" else ("",) * count))

        def draw(kind, number, lines, answers, shade):
            nonlocal y
            labels = [_lines(a, narrow - 2 * pad, size, True) if kind == "head" else [a] for a in answers]
            tall = max(len(lines), *map(len, labels))
            bottom = y + tall * step + 2 * pad
            if rules == "shaded" and shade:
                pages[-1].append(("fill", LEFT, y, RIGHT, bottom))
            bold = kind != "item"
            at = y + pad + ((len(lines) - 1) * step / 2 if middle and kind == "item" else 0)
            if number:
                write(LEFT + pad, at, number, bold)
            for k, line in enumerate(lines):
                write(first + pad, y + pad + k * step, line, bold)
            for k, own in enumerate(labels):
                for m, line in enumerate(own):
                    x = limit + narrow * k + pad if aside else (
                        limit + narrow * (k + 0.5) - _length(line, size, bold) / 2)
                    write(x, (y + pad if kind == "head" else at) + m * step, line, bold)
            if rules in ("grid", "level"):
                pages[-1] += [("line", LEFT, y, RIGHT, y), ("line", LEFT, bottom, RIGHT, bottom)]
            if rules == "grid":
                pages[-1] += [("line", x, y, x, bottom) for x in columns]
            y = bottom

        head = rows[0] if rows[0][0] == "head" else None
        for place, (kind, number, lines, answers) in enumerate(rows):
            while lines:
                room = int((FOOT - y - 2 * pad) // step)
                if len(lines) <= room:
                    draw(kind, number, lines, answers, place % 2)
                    break
                if divide and kind == "item" and room >= 1:
                    draw(kind, number, lines[:room], answers, place % 2)
                    number, lines, answers = "", lines[room:], ("",) * count
                new_page()
                if head and repeat and kind != "head":
                    draw(*head, 0)
        y += 14

    def onto(page):
        def drawn(figure):
            from matplotlib.lines import Line2D
            from matplotlib.patches import Rectangle

            for kind, x, top, *more in page:
                if kind == "text":
                    text, bold, big = more
                    figure.text(x / WIDE, 1 - top / HIGH, text, fontsize=big,
                                fontweight="bold" if bold else "normal", va="baseline")
                elif kind == "line":
                    figure.add_artist(Line2D([x / WIDE, more[0] / WIDE], [1 - top / HIGH, 1 - more[1] / HIGH],
                                             color="black", linewidth=0.6))
                else:
                    figure.add_artist(Rectangle(
                        (x / WIDE, 1 - more[1] / HIGH), (more[0] - x) / WIDE, (more[1] - top) / HIGH,
                        facecolor="#e6e6e6", edgecolor="none", zorder=-1))
        return drawn

    return sd._pdf_pages(*map(onto, pages))


def as_scan(pdf: bytes, *, dpi: int = 200) -> bytes:
    """Pictures of the pages, a little turned and grey, and no words."""
    import pypdfium2 as pdfium

    document = pdfium.PdfDocument(pdf)
    try:
        pages = [document[k].render(scale=dpi / 72).to_pil().convert("L").rotate(
            0.3, resample=2, fillcolor=255).point(lambda v: int(v * 0.95)) for k in range(len(document))]
    finally:
        document.close()
    return sd.image_pdf(*pages, resolution=float(dpi))


# ------------------------------------------------------------------------ Word
def as_docx(blocks, *, repeat: bool = False, spans: bool = False) -> bytes:
    """The blocks as a Word file. ``repeat``: the head is marked to be printed
    on every page; ``spans``: a heading is one cell across the table."""
    import docx
    from docx.oxml import OxmlElement

    document = docx.Document()
    for block in blocks:
        if block.kind != "table":
            {"title": lambda t: document.add_heading(t, 0), "heading": lambda t: document.add_heading(t, 1),
             "text": document.add_paragraph}[block.kind](block.text)
            continue
        count = max(len(block.cells), len(block.labels))
        own = document.add_table(rows=0, cols=count + 1 + block.numbers)
        if block.labels or block.title:
            row = own.add_row()
            for cell, text in zip(row.cells, (*(("No.",) if block.numbers else ()), block.title,
                                              *(block.labels or ("",) * count))):
                cell.text = text
            if repeat:
                row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        n = 0
        for said in block.rows:
            cells, item = own.add_row().cells, isinstance(said, str)
            n += item
            texts = (*((f"{n}." if item else "",) if block.numbers else ()), said if item else said.text,
                     *(block.cells if item else ("",) * count))
            if spans and isinstance(said, Heading):
                cells[0].merge(cells[-1]).text = said.text
                continue
            for cell, text in zip(cells, texts):
                cell.text = text
    stream = BytesIO()
    document.save(stream)
    return stream.getvalue()
