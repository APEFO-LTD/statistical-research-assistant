"""The third, small set of invented guides (docs D54): written after reader 3
had been frozen (commit 5f22d28) and before it was run on them.
``requirement_corpus`` explains the lists.

No journal, school or institute here exists.
"""

from __future__ import annotations

from requirement_corpus import COND, OPT, REC, REQ, Guide, margins, rule

EN_MEDICAL = Guide(
    "en_medical", "en", "word", "a journal of medicine, polite and in long sentences",
    content=((
        "# Instructions to contributors", "Invented Journal of Rural Care", "# Preparing the paper",
        "Please submit your paper in Word format, typed in 12-point Georgia with double spacing and margins of 2.5 cm "
        "all around.",
        "Research papers should not be longer than 3500 words, not counting the abstract, tables and references.",
        "The structured abstract has a limit of 300 words.",
        "Number the tables with Arabic numerals in the order in which they are mentioned; give each a short title "
        "above it.",
        "Figure legends are printed below the figures.",
        "# Results",
        "P values are given to two decimal places unless they are smaller than .01, in which case three are used.",
        "Results should be presented with the 95% confidence interval.",
        "The name and version of the statistical software must be stated.",
        "# Ethics",
        "Trials need the approval of an ethics committee, and every patient must have given informed consent.",
        "Anonymise all patient data.",
        "Cite references in Vancouver style.",
        "AI tools may not be listed as authors, and their use must be declared."), ()),
    rules=(
        rule(None, "font", ["Georgia"], place="text"), rule(None, "font_size", 12, place="text"),
        rule(None, "line_spacing", 2, place="text"), *margins(None, 25, 25, 25, 25),
        rule(None, "length_words", 3500, relation="at_most", works="any", strength=(REC, REQ), limits="abstract"),
        rule(None, "length_words", 300, relation="at_most", place="abstract"),
        rule(None, "numbering", "continuous", place="tables"), rule(None, "table_title", "above"),
        rule(None, "figure_title", "below"), rule(None, "p_decimals", 2, limits="smaller than"),
        rule(None, "confidence_interval", strength=REC), rule(None, "software"), rule(None, "ethics_approval"),
        rule(None, "informed_consent"), rule(None, "personal_data"), rule(None, "citation_style", ["Vancouver"]),
        rule(None, "ai_use", "disclose")))

EN_BRIDGES = Guide(
    "en_bridges", "en", "pages", "an institute of engineering, short sentences with words of printers",
    content=(
        ["Style manual for project reports", "Invented Institute of Bridges"],
        ["Reports are printed double-sided on A4; the inside margin is 30 mm and the outside margin 20 mm.",
         "Use a sans-serif face, preferably Arial or Calibri, at 10.5 pt.",
         "Leading is 1.2.",
         "The page number sits in the footer on the right.",
         "Every table gets a caption at the top, every figure one at the bottom.",
         "Number both by section (Table 4-2, Figure 4-3).",
         "Measured values are quoted to three significant figures.",
         "Reports longer than 40 pages need an executive summary.",
         "A report runs to at most 60 pages, annexes excluded.",
         "Sources are cited by number in square brackets following IEEE.",
         "Reports are checked for text matches before they are marked."]),
    rules=(
        rule(2, "page_size", "a4"), rule(2, "margin_left", 30), rule(2, "margin_right", 20),
        rule(2, "font", ["Arial", "Calibri"], place="text", strength=(REC, REQ)),
        rule(2, "font_size", 10.5, place="text", strength=(REQ, REC)),
        rule(2, "line_spacing", 1.2, place="text", maybe=True), rule(2, "page_number", "bottom_right"),
        rule(2, "table_title", "above"), rule(2, "figure_title", "below"),
        rule(2, "numbering", "by_chapter", place="tables"), rule(2, "numbering", "by_chapter", place="figures"),
        rule(2, "length", 60, relation="at_most", works="any", limits="annexes"),
        rule(2, "citation_style", ["IEEE"]), rule(2, "plagiarism", maybe=True)))

LV_SCHOOL = Guide(
    "lv_school", "lv", "text", "a school's page for research papers",
    content=(
        "Zinātniski pētnieciskā darba noformēšana. Izdomātā Upes ģimnāzija",
        "Darbu raksta datorā, izmantojot Arial vai Times New Roman burtus, lielums – 12.",
        "Atstarpe starp rindiņām ir pusotra.",
        "Lapai kreisajā pusē atstāj 3 cm, labajā – 2 cm, augšā un apakšā – pa 2 cm platas malas.",
        "Lappušu numurus raksta lapas augšējā labajā stūrī.",
        "Darba apjoms ir 15–20 lappuses (bez titullapas un pielikumiem).",
        "Attēlus un tabulas numurē visā darbā pēc kārtas.",
        "Nosaukumu attēlam raksta apakšā, tabulai – augšā.",
        "Darbā jāizmanto vismaz desmit informācijas avoti.",
        "Ja aptaujā piedalās nepilngadīgie, nepieciešama vecāku rakstiska piekrišana.",
        "Norakstīti darbi netiek vērtēti."),
    rules=(
        rule(None, "font", ["Arial", "Times New Roman"], place="text"), rule(None, "font_size", 12, place="text"),
        rule(None, "line_spacing", 1.5, place="text"), *margins(None, 30, 20, 20, 20),
        rule(None, "page_number", "top_right"),
        rule(None, "length", [15, 20], relation="between", works="any", limits="titullapas"),
        rule(None, "numbering", "continuous", place="tables"), rule(None, "numbering", "continuous", place="figures"),
        rule(None, "figure_title", "below"), rule(None, "table_title", "above"),
        rule(None, "minimum_sources", 10, relation="at_least"),
        rule(None, "informed_consent", strength=(COND, REQ), limits="nepilngadīgie"),
        rule(None, "plagiarism", maybe=True)))

RU_MASTER = Guide(
    "ru_master", "ru", "pages", "a sheet for a master's student",
    content=(
        ["Памятка магистранта", "Вымышленная академия северных дорог"],
        ["Диссертацию печатают на принтере на бумаге А4, ориентация книжная.",
         "Шрифт основного текста – Arial 12 пт, заголовков – Arial 14 пт.",
         "Интервал между строками – 1,15, между абзацами – 6 пт.",
         "Ширина полей: слева 3 см, с остальных сторон 2 см.",
         "Номера страниц располагают в верхнем колонтитуле справа.",
         "Рисунки и таблицы нумеруют подряд по всей работе.",
         "Подрисуночная подпись располагается под рисунком; заголовок таблицы – над таблицей.",
         "Результаты расчётов приводят с двумя десятичными знаками, проценты – с одним.",
         "Рекомендуется использовать от 60 до 80 источников, из них не менее 20 зарубежных.",
         "Магистрант несёт ответственность за отсутствие плагиата.",
         "Тексты, созданные нейросетью, в работу не включают."]),
    rules=(
        rule(2, "page_size", "a4"), rule(2, "orientation", "portrait"), rule(2, "font", ["Arial"], place="text"),
        rule(2, "font_size", 12, place="text"), rule(2, "font_size", 14, place="headings"),
        rule(2, "font", ["Arial"], place="headings", maybe=True), rule(2, "line_spacing", 1.15, place="text"),
        rule(2, "paragraph_spacing", 6, place="text"), *margins(2, 30, 20, 20, 20),
        rule(2, "page_number", "top_right"), rule(2, "numbering", "continuous", place="tables"),
        rule(2, "numbering", "continuous", place="figures"), rule(2, "figure_title", "below"),
        rule(2, "table_title", "above"), rule(2, "decimals", 2), rule(2, "decimals", 1, maybe=True),
        rule(2, "minimum_sources", [60, 80], relation="between", strength=REC, limits="зарубежных"),
        rule(2, "plagiarism"), rule(2, "ai_use", "forbidden")))

GUIDES = (EN_MEDICAL, EN_BRIDGES, LV_SCHOOL, RU_MASTER)
TOGETHER = {"a journal and an institute": (
    (EN_MEDICAL, EN_BRIDGES), ("font/text", "font_size/text", "margin_left/whole", "margin_right/whole"))}
JUDGED: dict[str, tuple] = {}
