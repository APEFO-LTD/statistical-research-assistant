"""Guides written for the tests of own requirement profiles (docs D54): no
text of a university is in them. The same call gives the same bytes."""

from __future__ import annotations

from io import BytesIO
import textwrap
import time

STYLE = {"pdf.fonttype": 42, "font.family": "DejaVu Sans", "text.parse_math": False}


def _figure(lines, title_first: bool, width: int):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.figure import Figure

    figure, y = Figure(figsize=(8.27, 11.69)), 0.93
    for number, line in enumerate(lines):
        head = title_first and not number or line.startswith("# ")
        for part in textwrap.wrap(line.removeprefix("# "), width) or [""]:
            figure.text(0.1, y, part, fontsize=15 if head else 11)
            y -= 0.022
        y -= 0.012
    return figure


def pdf(pages, *, width: int = 82) -> bytes:
    """A PDF with a text layer: ``pages`` are lists of paragraphs, one that
    begins with ``# `` is a heading, the first of all is the title."""
    import matplotlib
    from matplotlib.backends.backend_pdf import PdfPages

    stream = BytesIO()
    with matplotlib.rc_context(STYLE), PdfPages(stream, metadata={"CreationDate": None}) as out:
        for number, lines in enumerate(pages):
            out.savefig(_figure(lines, not number, width))
    return stream.getvalue()


def scan(pages, *, width: int = 82, dpi: int = 200) -> bytes:
    """The same pages as pictures: nothing in the file is text."""
    import matplotlib
    from PIL import Image

    pictures = []
    with matplotlib.rc_context(STYLE):
        for number, lines in enumerate(pages):
            stream = BytesIO()
            _figure(lines, not number, width).savefig(stream, format="png", dpi=dpi)
            pictures.append(Image.open(stream).convert("RGB"))
    stream = BytesIO()
    pictures[0].save(stream, "PDF", resolution=dpi, save_all=True, append_images=pictures[1:],
                     creationDate=time.gmtime(0), modDate=time.gmtime(0))
    return stream.getvalue()


def docx(paragraphs, table=()) -> bytes:
    """A Word file: (text, style or None) of every paragraph, then a table."""
    from docx import Document

    document = Document()
    for text, style in paragraphs:
        document.add_paragraph(text, style=style)
    if table:
        cells = document.add_table(rows=len(table), cols=len(table[0]))
        for row, values in enumerate(table):
            for column, value in enumerate(values):
                cells.cell(row, column).text = value
    stream = BytesIO()
    document.save(stream)
    return stream.getvalue()


# -------------------------------------------------- two guides for the pictures and journeys
_THESIS = {
    "en": (
        ["Guide for theses", "Fictional University of the North, Faculty of Social Sciences",
         "Approved on 12.03.2025. This guide is invented for tests of a program: no university has it."],
        ["# 1. Formatting of the text",
         "The text must be set in Times New Roman, 12 pt, with 1.5 line spacing. The text must be justified.",
         "The left margin must be 30 mm wide, the right margin 15 mm, the top and bottom margins 20 mm.",
         "Each paragraph starts with a first-line indent of 12.5 mm.",
         "Page numbers are placed at the bottom centre of the page.",
         "Chapter headings are set in 14 pt."],
        ["# 2. Tables, figures and numbers",
         "The title of a table stands above the table. The caption of a figure is placed below the figure.",
         "Figures should be black and white.",
         "Means and standard deviations are usually reported with two decimals, p values with three decimals.",
         "Report effect sizes with 95% confidence intervals.",
         "Each compared group must have at least 30 participants. In clinical studies the groups may be smaller.",
         "Name the program used for the calculations and its version."],
        ["# 3. The work as a whole",
         "A bachelor's thesis is 40 to 50 pages long, a master's thesis is 60 to 80 pages long, without appendices.",
         "Any use of generative artificial intelligence must be disclosed in the thesis.",
         "If the participants are under 18, the approval of the ethics committee must be attached.",
         "References follow APA 7 style. The list of references must have at least 40 sources."]),
    "lv": (
        ["Norādījumi noslēguma darbiem", "Izdomātā Ziemeļu universitāte, Sociālo zinātņu fakultāte",
         "Apstiprināti 12.03.2025. Šie norādījumi ir izdomāti programmas pārbaudei: nevienai universitātei tādu nav."],
        ["# 1. Teksta noformējums",
         "Darba tekstam jābūt noformētam ar Times New Roman fontu, burtu lielums 12 punkti, rindstarpa 1,5. "
         "Tekstu izlīdzina gar abām malām.",
         "Kreisajai malai jābūt 30 mm platai, labajai malai 15 mm, augšējai un apakšējai malai 20 mm.",
         "Katru rindkopu sāk ar 12,5 mm atkāpi.", "Lappuses numuru raksta lapas apakšā pa vidu.",
         "Nodaļu virsrakstiem izmanto 14 punktu burtus."],
        ["# 2. Tabulas, attēli un skaitļi",
         "Tabulas virsrakstu raksta virs tabulas. Attēla nosaukumu raksta zem attēla.",
         "Attēliem vēlams būt melnbaltiem.",
         "Vidējos un standartnovirzes parasti norāda ar diviem cipariem aiz komata, p vērtības – ar trim cipariem aiz komata.",
         "Jānorāda efekta lielums un tā 95% ticamības intervāls.",
         "Katrā salīdzinātajā grupā jābūt vismaz 30 dalībniekiem. Klīniskos pētījumos grupas var būt mazākas.",
         "Jānorāda aprēķinu programma un tās versija."],
        ["# 3. Darbs kopumā",
         "Bakalaura darba apjoms ir 40–50 lappuses, maģistra darba apjoms ir 60–80 lappuses, neskaitot pielikumus.",
         "Mākslīgā intelekta izmantošana darbā ir jānorāda.",
         "Ja dalībnieki ir jaunāki par 18 gadiem, jāpievieno ētikas komisijas atļauja.",
         "Atsauces noformē APA 7 stilā. Literatūras sarakstā jābūt vismaz 40 avotiem."]),
    "ru": (
        ["Указания для выпускных работ", "Вымышленный Северный университет, факультет социальных наук",
         "Утверждены 12.03.2025. Эти указания придуманы для проверки программы: таких нет ни у одного университета."],
        ["# 1. Оформление текста",
         "Текст работы должен быть набран шрифтом Times New Roman, размер 12 пт, межстрочный интервал 1,5. "
         "Текст выравнивают по ширине.",
         "Левое поле должно быть 30 мм, правое поле 15 мм, верхнее и нижнее поля 20 мм.",
         "Абзацный отступ – 12,5 мм.", "Номер страницы ставят внизу по центру.",
         "Заголовки глав набирают кеглем 14."],
        ["# 2. Таблицы, рисунки и числа",
         "Название таблицы помещают над таблицей. Подпись к рисунку помещают под рисунком.",
         "Рисунки рекомендуется делать чёрно-белыми.",
         "Средние и стандартные отклонения обычно указывают с двумя знаками после запятой, значения p – с тремя знаками "
         "после запятой.",
         "Необходимо указать размер эффекта и его 95% доверительный интервал.",
         "В каждой сравниваемой группе должно быть не менее 30 участников. В клинических исследованиях группы могут быть меньше.",
         "Необходимо указать программу для расчётов и её версию."],
        ["# 3. Работа в целом",
         "Объём бакалаврской работы – 40–50 страниц, объём магистерской работы – 60–80 страниц без приложений.",
         "Использование искусственного интеллекта необходимо указать в работе.",
         "Если участники младше 18 лет, необходимо приложить разрешение этической комиссии.",
         "Ссылки оформляют в стиле APA 7. Список литературы должен содержать не менее 40 источников."]),
}
_JOURNAL = (
    ["Instructions for authors", "Journal of Fictional Studies, version of 2026",
     "These instructions are invented for tests of a program: there is no such journal."],
    ["# Manuscript", "The manuscript must be double-spaced, in Times New Roman or Calibri, 12 pt.",
     "All margins must be 25 mm.", "The caption of a figure is placed below the figure.",
     "Colour may be used in figures.", "Report exact p values and effect sizes.",
     "The use of AI tools must be stated in the methods section."])


def thesis_guide(language: str = "en", **options) -> bytes:
    return pdf(_THESIS[language], **{"width": 74 if language == "ru" else 82, **options})    # Cyrillic is wider


_NEWER = {
    "en": (("12.03.2025", "15.09.2026"), ("left margin must be 30 mm", "left margin must be 35 mm"),
           ("Figures should be black and white.", "A table that fits on one page must not be divided.")),
    "lv": (("12.03.2025", "15.09.2026"), ("Kreisajai malai jābūt 30 mm", "Kreisajai malai jābūt 35 mm"),
           ("Attēliem vēlams būt melnbaltiem.", "Tabulu, kas ietilpst vienā lappusē, nedrīkst dalīt.")),
    "ru": (("12.03.2025", "15.09.2026"), ("Левое поле должно быть 30 мм", "Левое поле должно быть 35 мм"),
           ("Рисунки рекомендуется делать чёрно-белыми.", "Таблицу, которая помещается на одной странице, нельзя переносить."))}


def newer_guide(language: str = "en") -> bytes:
    """The same guide a year later: one value changed, one rule gone, one new."""
    pages = []
    for lines in _THESIS[language]:
        for before, after in _NEWER[language]:
            lines = [line.replace(before, after) for line in lines]
        pages.append(lines)
    return pdf(pages, width=74 if language == "ru" else 82)


def scanned_guide(language: str = "lv") -> bytes:
    """The page about the form of the text, as a picture."""
    return scan([_THESIS[language][0], _THESIS[language][1]], width=74 if language == "ru" else 82)


def journal_guide(**options) -> bytes:
    return pdf(_JOURNAL, **options)
