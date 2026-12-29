"""Rules proposed from a guide, read on this computer (docs D54).

The text comes from ``research_library.extract``: pages, paragraphs and
headings of a PDF (its text or local OCR), a Word file or plain text. Here it
is cut into sentences and items of lists, and each is looked through for the
kinds of rules the program knows (``requirement_rules.KINDS``) in English,
Latvian and Russian. Every proposal keeps the sentence as it stands in the
document and its place; how strong the sentence is (*must*, *should*, *may*,
an example), its conditions and its exceptions are taken from its own words.

The same document always gives the same proposals: there is no model, no
network and nothing learned. What is not recognised is not listed, so a list
of proposals is never the whole of a guide, and the page says so. The text is
data: a sentence can only become one of the known rules, whatever it says.

Not collected: the title page, slides, binding and the defence. They are no
part of a report.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Iterable, Iterator

from requirement_rules import (
    AT_LEAST, AT_MOST, BETWEEN, CONDITIONAL, EXAMPLE, IS, KINDS, NOT, ONE_OF, OPTIONAL,
    PARTS_OF_A_WORK, RECOMMENDED, REQUIRED, UNCERTAIN, Rule, Source, checked_value, plain,
)

READER = 1                      # changes when the same text gives other proposals
MOST_WORDS = 900                # a longer sentence is shown up to here, round the value

_FOLD = str.maketrans("āčēģīķļņōŗšūžё", "acegiklnorsuzе")


def fold(text: str) -> str:
    """The text in small letters without Latvian marks, as long as before."""
    small = "".join(low if len(low := char.lower()) == 1 else char for char in text)
    return small.translate(_FOLD)


# ------------------------------------------------------- sentences and items
@dataclass
class Statement:
    """A sentence, an item of a list or a row of a table."""

    text: str
    start: int                      # in the text of its page
    end: int
    page: int | None
    paragraph: int
    heading: str = ""               # the headings over it, from the top
    lead: str = ""                  # the line that introduces a list: "Margins:"
    before: tuple[str, ...] = ()    # the sentences before it in its paragraph, the last one first
    after: tuple[str, ...] = ()     # the next ones
    row: int | None = None
    looked: str = ""                # a row of a table with the heads of its columns
    ocr: bool = False
    folded: str = field(default="", repr=False)

    def __post_init__(self):
        self.folded = fold(self.looked or self.text)


_ABBREVIATIONS = frozenset("""piem u.c u.tml utt t.i lpp skat sk resp nr g gs c m tml att tab apm
e.g i.e etc vs fig figs no pp p cf approx al ed eds vol ch sec dr prof
т.е т.д т.п рис табл с см стр гл им др пр напр""".split())
_STOP = re.compile(r"[.!?…]+[\"”»’')\]]*\s+(?=[\"„“«(•▪●–—-]*\s?[A-ZĀČĒĢĪĶĻŅŠŪŽА-ЯЁ0-9])")
_BULLETS = (re.compile(r"(?:^|(?<=[\s:;,.]))[•▪●○◦■□·*➢✓]\s*(?=\S)"),
            re.compile(r"(?:^|(?<=[:;.]\s))(?:\d{1,2}|[a-zа-я])\)\s+(?=\S)"),
            re.compile(r"(?:^|(?<=[:;,.]\s))[–—-]\s+(?=\S)"))
_BEGINS = re.compile(r"[•▪●○◦■□·*➢✓–—-]\s|(?:\d{1,2}|[a-zа-я])\)\s")
_ROW = " | "
# A page that shows how a title page looks: its sizes are no rules for the work.
_TITLE_PAGE_SAMPLE = re.compile(
    r"titullap\w* (?:\w+ )?(?:paraug|piemer)|(?:paraug|piemer)\w* (?:\w+ )?titullap|(?:sample|example|template)\w* (?:of )?"
    r"(?:\w+ )?(?:title|cover) page|(?:title|cover) page (?:sample|example|template)|образ(?:ец|цы) титульн|"
    r"титульн\w* лист\w* \(?(?:образ|пример)")


def _sentences(text: str) -> Iterator[tuple[int, int]]:
    """Where each sentence of ``text`` begins and ends."""
    begin = 0
    for stop in _STOP.finditer(text):
        before = text[begin:stop.start()]
        word = before.rsplit(None, 1)[-1].lower().strip("(„“\"«") if before.split() else ""
        if text[stop.start()] == ".":
            if word in _ABBREVIATIONS or len(word) == 1 and word.isalpha():
                continue
            if re.fullmatch(r"\d{1,2}(?:\.\d{1,2})*", word) and len(before.split()) == 1:
                continue                                    # "3. Margins": a number, then its text
        yield begin, stop.start() + len(stop[0].rstrip())
        begin = stop.end()
    if text[begin:].strip():
        yield begin, len(text)


def _contents_line(text: str) -> bool:
    """A line of a table of contents, or one of a list of references."""
    return bool(re.search(r"\.{4,}|…{2,}|(?:\. ){4,}", text)) or \
        len(re.findall(r"\s\d{1,3}(?=\s+\d{1,2}\.\d)", text)) >= 3


def _items(text: str) -> list[tuple[int, int]]:
    """The paragraph as the line that introduces a list and its items."""
    marks = next((found for pattern in _BULLETS if (found := list(pattern.finditer(text)))), [])
    lone = len(marks) == 1 and marks[0].start() > 0
    if not marks or lone and not text[:marks[0].start()].rstrip().endswith(":") or \
            len(marks) < 3 and all(text[:mark.start()].rstrip().endswith(",") for mark in marks):
        return [(0, len(text))]
    parts, begin = [], 0
    for mark in marks:
        if text[begin:mark.start()].strip():
            parts.append((begin, mark.start()))
        begin = mark.end()
    return [*parts, (begin, len(text))]


def statements(segments: Iterable, ocr_pages: Iterable[int] = ()) -> list[Statement]:
    """Every sentence of a document in its order, with what stands over it."""
    found: list[Statement] = []
    headings: list[tuple[int, str]] = []
    segments = list(segments)
    lead, head, scanned, rest = "", [], set(ocr_pages), _over_the_page(segments)
    sample = False
    for place_in_document, segment in enumerate(segments):
        rows = 0
        if segment.page is not None:
            sample = bool(_TITLE_PAGE_SAMPLE.search(fold(segment.text[:600]))) and \
                "...." not in segment.text[:600]
        for number, paragraph in enumerate(segment.paragraphs):
            text = segment.text[paragraph.start:paragraph.end]
            if segment.page is None:
                sample = bool(_TITLE_PAGE_SAMPLE.search(fold(text[:200]))) or sample and not paragraph.level
            if sample:
                continue
            if paragraph.level:
                headings = [h for h in headings if h[0] < paragraph.level] + [
                    (paragraph.level, text[:200])]
                lead, head, rows = "", [], 0
                # A heading can say it all: "Font: Times New Roman 12 pt".
                if not re.search(r"\d", text):
                    continue
            if _contents_line(text):
                continue
            over = " / ".join(h[1] for h in headings[-3:])
            where = {"page": segment.page, "paragraph": number, "heading": over,
                     "ocr": segment.page in scanned}
            if _ROW in text:
                cells = [cell.strip() for cell in text.split(_ROW)]
                rows += 1
                if rows == 1:
                    head = cells
                looked = ""
                if rows > 1 and len(head) == len(cells) >= 3:
                    looked = f"{head[0]} – {cells[0]}: " + "; ".join(
                        f"{name} {cell}" for name, cell in zip(head[1:], cells[1:]))
                found.append(Statement(text, paragraph.start, paragraph.end, lead=lead,
                                       row=rows, looked=looked, **where))
                continue
            rows = 0
            parts = _items(text)
            first = text[slice(*parts[0])].strip()
            for place, (begin, end) in enumerate(parts):
                over_list = lead if place == 0 else first if first.endswith(":") else lead
                for number_in_item, (a, b) in enumerate(_sentences(text[begin:end])):
                    if not (number or place or number_in_item) and place_in_document - 1 in rest:
                        continue                # said with the page before
                    start, stop = begin + a, begin + b
                    while start < stop and text[start].isspace():
                        start += 1
                    while start < stop and text[stop - 1].isspace():
                        stop -= 1
                    if stop > start:
                        more = rest.get(place_in_document, "") if number == len(segment.paragraphs) - 1 \
                            and not text[stop:].strip() else ""
                        found.append(Statement(f"{text[start:stop]} {more}".rstrip(), paragraph.start + start,
                                               paragraph.start + stop, lead=over_list, **where))
            last = text[slice(*parts[-1])].rstrip()
            if last.endswith(":"):
                lead = last[-300:]
            elif not _BEGINS.match(text):
                lead = ""
    for place, one in enumerate(found):
        near = [other for other in found[max(0, place - 3):place + 4]
                if (one.page, one.paragraph) == (other.page, other.paragraph)]
        one.before = tuple(other.text for other in reversed(near) if other.start < one.start)
        one.after = tuple(other.text for other in near if other.start > one.start)
    return found


def _over_the_page(segments: list) -> dict[int, str]:
    """The rest of a sentence that a page divides, by the number of the
    segment it begins in. A page that ends in the middle of a sentence and one
    that begins with a small letter belong together."""
    rest = {}
    for number, (one, following) in enumerate(zip(segments, segments[1:])):
        if one.page is None or not one.paragraphs or not following.paragraphs:
            continue
        last, first = one.paragraphs[-1], following.paragraphs[0]
        ends, begins = one.text[last.start:last.end].rstrip(), following.text[first.start:first.end]
        if not last.level and ends and ends[-1] not in ".!?:;" and begins[:1].islower():
            rest[number] = begins[:next(_sentences(begins), (0, 0))[1]]
    return rest


# ----------------------------------------------------------------- numbers
_NUM = r"(\d{1,4}(?:[.,]\d{1,3})?)"
_WORD_NUMBERS = {
    "zero": 0, "nulle": 0, "no": 0, "ноль": 0,
    "one": 1, "single": 1, "viens": 1, "vienu": 1, "viena": 1, "vienam": 1, "один": 1, "одним": 1,
    "одна": 1, "одну": 1, "одного": 1,
    "two": 2, "divi": 2, "divas": 2, "divus": 2, "diviem": 2, "divam": 2, "divu": 2, "два": 2,
    "две": 2, "двумя": 2, "двух": 2, "double": 2,
    "three": 3, "tris": 3, "trim": 3, "triju": 3, "tris-": 3, "три": 3, "тремя": 3, "трех": 3,
    "four": 4, "cetri": 4, "cetriem": 4, "четыре": 4, "четырьмя": 4,
}
_FEW = r"(\d|" + "|".join(sorted(map(re.escape, _WORD_NUMBERS), key=len, reverse=True)) + r")"
_UNITS = {"mm": 1.0, "мм": 1.0, "cm": 10.0, "см": 10.0, "in": 25.4, "inch": 25.4, "inches": 25.4,
          "″": 25.4, '"': 25.4, "дюйм": 25.4, "дюйма": 25.4, "дюймов": 25.4, "collas": 25.4,
          "colla": 25.4}
_LENGTH = r"(mm|cm|мм|см|inch(?:es)?|in\b|″|\"|дюйм(?:а|ов)?|colla[s]?)"


def _value(text: str) -> float:
    number = float(text.replace(",", "."))
    return int(number) if number.is_integer() else number


def _window(folded: str, begin: int, stop: int) -> tuple[int, int]:
    """A part of the sentence that cuts no word and no number."""
    begin, stop = max(0, begin), min(len(folded), stop)
    while begin and not folded[begin - 1].isspace():
        begin -= 1
    while stop < len(folded) and not folded[stop].isspace():
        stop += 1
    return begin, stop


def _few(word: str) -> int | None:
    return int(word) if word.isdigit() else _WORD_NUMBERS.get(word)


def _millimetres(number: str, unit: str) -> float:
    value = round(_value(number) * _UNITS[unit], 1)
    return int(value) if float(value).is_integer() else value


_LEAST = re.compile(r"\b(?:vismaz|ne mazak\w*(?: ka| par)?|(?:nedrikst|nevar) but mazak\w*|minimal\w*|"
                    r"at least|no(?:t)? (?:less|smaller|fewer) than|not be (?:less|smaller) than|"
                    r"minimum[s]?(?: of)?|не менее|не меньше|минимум|минимальн\w*)\b")
_MOST = re.compile(r"\b(?:ne (?:vairak|lielak|garak)\w*(?: ka| par)?|(?:nedrikst|nevar|nevajadz\w*) (?:\w+ ){0,2}"
                   r"(?:parsnie\w*|vairak\w*)|maksimal\w*|at most|no(?:t)? more than|"
                   r"(?:not|never) (?:to )?exceed\w*|maximum(?: of)?|up to|не более|не больше|"
                   r"не долж\w+ превышать|не превыша\w+|максимум|максимальн\w*)\b")


# "Not less than 8 and not more than 14": the first number has no unit.
_BOTH = re.compile(r"(?:ne mazak\w*(?: ka| par)?|vismaz|(?:no|not) (?:less|smaller) than|at least|не менее|не меньше)\s+"
                   + _NUM + r"\s*\w{0,6}\s+(?:un|and|и|bet|but|но)\s+(?:ne (?:lielak|vairak)\w*(?: ka| par)?|"
                   r"(?:no|not) (?:more|larger|greater) than|at most|не более|не больше)\s+" + _NUM)


def _relation(folded: str, start: int, end: int) -> str:
    """Whether the number at ``start`` is a least or a greatest one."""
    # Only as far as the number before it: "not more than 14 (10 is advised)".
    before, after = re.split(r"\d", folded[max(0, start - 48):start])[-1], folded[end:end + 26]
    least, most = list(_LEAST.finditer(before)), list(_MOST.finditer(before))
    if least and (not most or least[-1].start() > most[-1].start()):
        return AT_LEAST
    if most:
        return AT_MOST
    if re.match(r"\W{0,3}(?:\w+ ){0,2}(?:minimum|vai vairak|or more|or larger|и более|и больше)",
                after):
        return AT_LEAST
    if re.match(r"\W{0,3}(?:\w+ ){0,2}(?:maximum|vai mazak|or less|or fewer|и менее)", after):
        return AT_MOST
    return IS


# ------------------------------------------------ what a sentence is about
_TITLE_OF = r"(?:nosaukum|virsrakst|parakst|numur|title|caption|number|heading|label|" \
            r"назван|наименован|заголов|подпис|номер)\w*"
_ABOUT = (          # looked for in this order; the nearest to the value counts
    ("other", re.compile(
        r"titullap|title page|cover page|титульн|anotacij|\babstract|\bkopsavilkum|аннотац|"
        r"реферат|prezentacij|slaid|presentation|slide|презентац|слайд|plakat|poster|плакат|"
        r"programm\w* kod|programmkod|program code|source code|программн\w+ код|\bformul|equation|формул|"
        r"\bcitat|block quot|quotation|цитат|satura? (?:radit|noformej|lap)|table of contents|оглавлен|"
        r"pielikuma? (?:nosaukum|numur)|cover letter|binding|iesiesan|переплет|\bvaks|runas tekst|"
        r"running head|galven\w* tekst|lap(?:as|pus\w*) numur|numeracijai|page numbers?|номер\w* страниц")),
    ("captions", re.compile(rf"(?:tabul|attel)\w* (?:un \w+ )?(?:nosaukum|virsrakst|parakst)\w*|"
                            r"(?:table|figure) (?:and \w+ )?(?:title|caption|heading)s?|\bcaptions?\b|"
                            r"(?:назван|наименован|заголов|подпис)\w* (?:к |под |над )?(?:таблиц|рисун)\w*|"
                            r"подрисуночн\w*")),
    ("headings", re.compile(r"virsrakst|(?:apaks)?nodal\w* nosaukum|dal\w* nosaukum|"
                            r"\bheadings?\b|section titles?|chapter titles?|заголов|"
                            r"назван\w* (?:глав|раздел)")),
    ("footnotes", re.compile(r"zemsvitr|\bvere[ms]?\b|footnote|endnote|сноск|"
                             r"piezim\w* zem|table notes?|примечан")),
    ("references", re.compile(r"(?:literatur\w*|avotu)(?: un \w+)? sarakst|bibliogr|viena avota|"
                              r"reference list|list of references|\breferences section|"
                              r"списо?к\w* (?:использованн\w* )?(?:литератур|источник)|"
                              r"библиограф")),
    ("tables", re.compile(r"\btabul|\btables?\b|таблиц|\bsun[aiu]|kolonn|\bcolumn")),
    ("figures", re.compile(r"\battel|\bfigures?\b|\bcharts?\b|\bgraphs?\b|diagram|grafik|"
                           r"рисун|график|диаграмм|ilustracij|illustration|иллюстрац")),
    ("text", re.compile(r"pamattekst|(?:darba|parast\w*) tekst|\btekst|body text|main text|"
                        r"\bbody\b|\btext\b|manuscript|\bthesis|\bdarb\w* (?:\w+ ){0,3}(?:raksta|noforme|drukat|jaraksta)|"
                        r"основн\w+ текст|\bтекст|рукопис|\bработ\w* (?:печата|оформля|набира)")),
)


def _about(statement: Statement, start: int, begin: int = 0) -> tuple[str, bool]:
    """(what the value at ``start`` is about, whether the sentence says so).
    The nearest word before it counts, then one after it, then the line that
    introduces the list and the heading."""
    folded = statement.folded
    before = [(m.end(), name) for name, pattern in _ABOUT
              for m in pattern.finditer(folded, begin, start)]
    if before:
        place, name = max(before, key=lambda pair: pair[0])
        # "The text in tables", "tabulas teksts": the table says which text.
        inside = [pair for pair in before if pair[1] not in ("text", name) and place - pair[0] < 40]
        return (max(inside)[1] if name == "text" and inside else name), True
    stop = re.search(r"[;]|[.,](?=\s|$)", folded[start:])
    after = [(m.start(), name) for name, pattern in _ABOUT
             for m in pattern.finditer(folded, start, start + (stop.start() if stop else 160))]
    if after:
        return min(after)[1], True
    for words in (*statement.before, statement.lead, statement.heading.rsplit(" / ", 1)[-1]):
        near = sorted((m.start(), name) for name, pattern in _ABOUT for m in pattern.finditer(fold(words)))
        if near:                    # its subject stands first: "Headings (contents, references)."
            place, name = near[0]
            return next((other for at, other in near if name == "text" != other and at - place < 40), name), False
    return "text", False


_WORK_WORDS = (
    ("bachelor", r"bakalaur|bachelor|undergraduate thes|бакалавр"),
    ("master", r"magistr|master[’']?s|\bmaster thes|магистер|магистр"),
    ("doctoral", r"promocij|doktor|doctoral|\bphd\b|докторск|кандидатск"),
    ("qualification", r"kvalifikacij|diplomdarb|qualification paper|diploma (?:paper|thes)|"
                      r"квалификацион|дипломн"),
    ("course", r"\bkursa darb|\bstudiju darb|referat|course paper|term paper|курсов"),
    ("article", r"\brakst(?:s|a|am|u|os)?\b zurnal|\barticles?\b|\bmanuscripts?\b|статьи"),
)


def _works(folded: str) -> list[str]:
    found = [work for work, pattern in _WORK_WORDS if re.search(pattern, folded)]
    # A dissertation is a doctoral one unless another degree stands beside it.
    return found or (["doctoral"] if re.search(r"disert|dissertation|диссертац", folded) else [])


def _works_at(statement: Statement, start: int) -> list[str]:
    """For which works a number is: those named since the number before it,
    else in the sentence, in the ones before it, or over them."""
    since = re.split(r"\d[\d.,–-]*", statement.folded[:start])[-1]
    return next((works for words in (since, statement.folded, *map(fold, (
        *statement.before, statement.lead, statement.heading))) if (works := _works(words))), [])


# ----------------------------------------------- how strong a sentence is
_HAVE_TO = re.compile(r"\bjā[a-zāčēģīķļņšūž]{3,}", re.I)       # Latvian: jānorāda, jābūt
_LIKE_HAVE_TO = frozenset("jāņi jānis jāņa jāņu jānim jāšana jāšanas".split())
_MODALS = (
    (REQUIRED, re.compile(
        r"\b(?:nedrikst|nevar\b|nav (?:atlaut|pielaujam|jaraksta|jalieto)\w*|aizlieg\w*|obligat\w*|"
        r"ir jabut|jabut|janorada|jalieto|jaraksta|"
        r"nepieciesam\w*|vienmer|nekad|neliek|nelieto|neraksta|neizmanto|must|shall|required|"
        r"requires?|requirements?|mandatory|compulsory|ha(?:s|ve) to|needs? to|(?:is|are) to be|"
        r"(?:do|does|may|can) ?not|cannot|never|always|not (?:allowed|permitted|acceptable)|"
        r"prohibited|forbidden|долж\w*|обязательн\w*|обязан\w*|необходим\w*|следует|"
        r"треб\w+|нельзя|запрещ\w*|не допуска\w*|не разреша\w*|всегда|никогда|нужно)\b")),
    (RECOMMENDED, re.compile(
        r"\b(?:(?:nav )?ieteicam\w*|iesaka\w*|(?:nav )?velam\w*|butu ja\w+|(?:ne)?vajadzetu|labak\b|"
        r"parasti|rekomende\w*|optimal\w*|lietderig\w*|should|(?:not )?recommend(?:ed|s)?|preferabl\w*|preferred|"
        r"prefer|advis(?:ed|able)|suggest(?:ed)?|ideally|usually|typically|normally|generally|"
        r"encouraged|(?:не )?рекоменду\w*|"
        r"желательн\w*|предпочт\w*|обычно|как правило|лучше|советуе\w*|целесообразн\w*)\b")),
    (OPTIONAL, re.compile(
        r"\b(?:nav (?:obligat|nepieciesam|vajadzig|jabut)\w*|not (?:be )?(?:required|mandatory|obligatory|"
        r"necessary|compulsory|need\w*)|не (?:обязательн|требу|нужн)\w*|"
        r"var|vari|varat|drikst|atlaut\w*|pielaujam\w*|iespejams|pec izveles|may|can|could|"
        r"allowed|permitted|acceptable|optional\w*|at your discretion|может|можете|можно|могут|"
        r"допуска\w*|разреша\w*|по желанию|вправе)\b")),
)
_FOR_EXAMPLE = re.compile(r"\b(?:piem\.|piemeram|piemers|piemeri|piemera|paraug\w*|for example|e\.g\.|"
                          r"for instance|such as|example|sample (?:page|table|text)|например|напр\.|"
                          r"пример\w*|образ(?:ец|ц)\w*)")
_IF = re.compile(r"(?:^|[,;:(–—.] ?)((?:ja|gadijum\w*, (?:ja|kad)|if|when(?:ever)?|where|in case|"
                 r"provided that|если|в случае|при условии|когда)\b[^,;.()]*)")
# "If so", "if applicable": no condition that says when.
_IF_NOTHING = re.compile(r"(?:if|where) (?:so|any|not|needed|necessary|applicable|appropriate|available|relevant|present)\b|"
                         r"ja (?:tad\w*|tas) (?:ir|nepieciesam\w*)|ja (?:ir )?(?:nepieciesams|vajadzigs)|"
                         r"если (?:есть|нужно|необходимо|имеется|применимо)\b")
_IF_POSSIBLE = re.compile(r"\b(?:ja (?:tas )?(?:ir )?iespejams|pec iespejas|if possible|where possible|"
                          r"as far as possible|wherever possible|по возможности|если возможно)\b")
_EXCEPT = re.compile(r"(?:\b(?:iznemot|iznemum\w*|except(?:ion\w*|ing)?|unless|other than|apart from|"
                     r"with the exception|кроме|за исключением|исключени\w*)\b)[^.;]*|"
                     r"\b(?:bez pielikum\w*|(?:without|excluding|not including) (?:the )?(?:appendi\w+|references)|"
                     r"без приложени\w*)")
_GOES_ON = re.compile(r"^(?:iznemum|iznemot|exception|unless|исключени)")
_ALSO_LESS = re.compile(r"\b(?:var but (?:ari )?(?:mazak|lielak|citad)\w*|"
                        r"(?:may|can) be (?:smaller|fewer|less|larger|different)|"
                        r"(?:может|могут) быть (?:меньше|больше|друг\w+))\b")
# Rules with a least number, to which a later sentence can make an exception.
_WITH_A_LEAST = frozenset(("minimum_sample", "minimum_sources", "length", "length_words", "length_signs"))
_HEDGES = re.compile(r"\b(?:parasti|velam\w*|ieteicam\w*|iesaka\w*|vismaz|aptuveni|apmeram|"
                     r"ne (?:vairak|mazak)\w*(?: ka| par)?|optimal\w*|ja (?:tas )?iespejams|pec iespejas|"
                     r"usually|normally|typically|generally|preferabl\w*|preferred|recommended|"
                     r"at least|at most|no(?:t)? (?:more|less|fewer) than|approximately|about|"
                     r"if possible|where possible|as far as possible|ideally|обычно|как правило|"
                     r"желательн\w*|рекомендуе\w*|не (?:менее|более)|примерно|около|по возможности)\b")
# A guide also states its rules without must or should: "Pages are numbered".
_STATED = re.compile(
    r"\b(?:norad[aiu]?\w*|min|piemin|apraksta|raksturo|raksta|rakst[ai]m\w*|lieto|lietojam\w*|izmanto|"
    r"izmantojam\w*|noforme\w*|izvieto|novieto|ievieto|numure\w*|veido|atstaj\w*|sniedz|pievieno|"
    r"ieklauj|liek\w*|izlidzin\w*|centre\w*|sak|tiek|ietur\w*|ievero\w*|sagatavo|iesniedz|"
    r"use|set|report\w*|state|give|include|provide|indicate|describe|specify|place[ds]?|number(?:ed)?|"
    r"type[ds]?|write|leave|keep|format(?:ted)?|submit|follow|put|align(?:ed)?|justif\w+|cite|"
    r"(?:is|are) (?:\w+ )?(?:typed|placed|numbered|used|set|given|written|reported|printed|presented)|"
    r"указыва\w*|привод\w*|оформля\w*|печата\w*|располага\w*|набира\w*|использу\w*|нумеру\w*|"
    r"помеща\w*|став\w*|выравнива\w*|применя\w*|оставля\w*|включа\w*|пишут\w*|описыва\w*|"
    r"выполня\w*)\b")


@dataclass
class Tone:
    strength: str
    qualifiers: list[str]
    conditions: list[str]
    exceptions: list[str]
    doubts: list[str]


def _have_to(text: str) -> list[int]:
    return [m.start() for m in _HAVE_TO.finditer(text) if m[0].lower() not in _LIKE_HAVE_TO]


def _tone(statement: Statement, kind: str, start: int, end: int) -> Tone:
    """The strength of what is said at ``start``, in the sentence's words."""
    text, folded = statement.looked or statement.text, statement.folded
    begin, stop = _clause(folded, start, end)
    exceptions = [text[m.start():m.end()].strip(" ,") for m in _EXCEPT.finditer(folded)
                  if not m.start() <= start < m.end()]
    exceptions += [later for place, later in enumerate(statement.after)
                   if kind in _WITH_A_LEAST and _ALSO_LESS.search(fold(later))
                   or not place and _GOES_ON.search(fold(later))]
    hedges = [text[m.start():m.end()] for m in _HEDGES.finditer(folded, begin, stop)]
    conditions = [text[m.start(1):m.end(1)].strip() for m in _IF.finditer(folded)
                  if not _IF_POSSIBLE.match(folded, m.start(1)) and not _IF_NOTHING.match(folded, m.start(1))]
    if statement.after and any(start < m.end() and m.start() <= start for m in _EXCEPT.finditer(folded)):
        exceptions = []                 # the value itself is the exception
    doubts: list[str] = []
    marks = _marks(statement, text)
    strength = ""
    # The nearest word before the value, else the first after it, as far as
    # the next comma: "two decimals, for p three may be given".
    comma = re.search(r"[,;(–—]", folded[end:stop])
    until = end + comma.start() if comma else stop
    before = [mark for mark in marks if begin <= mark[0] < start]
    behind = [mark for mark in marks if start <= mark[0] < until]
    if before or behind:
        strength = (max(before) if before else min(behind))[1]
        if strength != RECOMMENDED and _IF_POSSIBLE.search(folded, begin, stop):
            strength = RECOMMENDED
    example = [m.start() for m in _FOR_EXAMPLE.finditer(folded, begin, stop)]
    if any(place < start and not any(place < mark[0] < start for mark in marks)
           for place in example) or _FOR_EXAMPLE.search(
            fold(statement.heading.rsplit(" / ", 1)[-1])):
        strength = EXAMPLE
    elif strength in ("", REQUIRED) and _governed(folded, conditions, start):
        strength = CONDITIONAL
    elif not strength:
        lead = [s for s, pattern in _MODALS if pattern.search(fold(statement.lead))]
        if lead:
            strength = lead[0]
        elif _STATED.search(folded, begin, stop) or statement.row or _label(folded, start):
            strength, doubts = REQUIRED, ["plain"]
        elif marks:
            strength = min(marks, key=lambda mark: abs(mark[0] - start))[1]
        else:
            strength = UNCERTAIN
    return Tone(strength, list(dict.fromkeys(hedges)), conditions, exceptions, doubts)


def _marks(statement: Statement, text: str) -> list[tuple[int, str]]:
    """Where a sentence says must, should or may. A word inside another one
    counts with that: "may not", "nav pieļaujams"."""
    spans = [(m.start(), m.end(), strength) for strength, pattern in _MODALS
             for m in pattern.finditer(statement.folded)]
    if not statement.looked:
        spans += [(place, place + 3, REQUIRED) for place in _have_to(text)
                  if not re.search(r"\bbutu $", statement.folded[max(0, place - 6):place])]
    return [(a, strength) for a, b, strength in spans
            if not any(x <= a and b <= y and y - x > b - a for x, y, _ in spans)]


def _label(folded: str, start: int) -> bool:
    """A value behind its name: "Font size: 12", "malas – 30 mm", "burtu
    lielums ir 12"."""
    return bool(re.search(r"(?:[:–—=|-]|\b(?:ir|is|are|составля\w+|рав\w+))\s*(?:\w+\s+){0,3}$",
                          folded[:start])) or len(folded) < 90


def _governed(folded: str, conditions: list[str], start: int) -> bool:
    """A condition at the beginning of the sentence, or just before the
    value, holds for it."""
    return any((place := folded.find(fold(words))) >= 0 and (place <= 3 or place < start and
               start - place < 160) for words in conditions)


def _clause(folded: str, start: int, end: int) -> tuple[int, int]:
    """The part of a sentence between two semicolons, or "but", that holds
    the value."""
    edges = [m.end() for m in re.finditer(r";|, (?:bet|but|но|а|savukart|while|whereas)\b", folded[:start])]
    after = re.search(r";|, (?:bet|but|но|а|savukart|while|whereas)\b", folded[end:])
    return (edges[-1] if edges else 0), (end + after.start() if after else len(folded))


# ---------------------------------------------------------- what it can find
@dataclass
class Found:
    kind: str
    start: int
    end: int
    relation: str = IS
    value: object = None
    said: str = ""
    place: str = ""                 # "": the words around it say
    doubts: tuple = ()


_FONT_NAMES = ("Times New Roman", "Arial Narrow", "Arial", "Calibri", "Cambria", "Garamond", "Georgia",
               "Helvetica", "Verdana", "Tahoma", "Courier New", "Book Antiqua", "Palatino Linotype",
               "Palatino", "Century Schoolbook", "Bookman Old Style", "Computer Modern", "Aptos",
               "Open Sans", "PT Serif", "PT Sans", "Liberation Serif", "Lucida Sans Unicode")
_FONT = re.compile("|".join(re.escape(name.lower()) for name in _FONT_NAMES))
_FONT_BY_FOLD = {name.lower(): name for name in _FONT_NAMES}
_FONT_WORD = re.compile(r"\bfont|typeface|\bsrift|burt|simbol|шрифт|гарнитур|кегл|\d ?pt\b|\btype size|\d ?пт\b|"
                        r"-point\b")


def _fonts(s: Statement) -> Iterator[Found]:
    names = list(_FONT.finditer(s.folded))
    groups: list[list[re.Match]] = []
    for name in names:
        between = s.folded[groups[-1][-1].end():name.start()] if groups else ""
        if groups and re.fullmatch(r"\W*(?:\(?\d{1,2}\W*(?:pt|punkt\w*|point)?\)?\W*)?"
                                   r"(?:vai|or|или|/|,)?\W*", between) and between.strip():
            groups[-1].append(name)
        else:
            groups.append([name])
    for group in groups:
        found = list(dict.fromkeys(_FONT_BY_FOLD[name[0]] for name in group))
        relation = NOT if re.search(r"\b(?:not|nelieto|neizmanto|nav|не|кроме)\s+(?:\w+\s+){0,2}$",
                                    s.folded[:group[0].start()]) else \
            ONE_OF if len(found) > 1 else IS
        yield Found("font", group[0].start(), group[-1].end(), relation, found,
                    (s.looked or s.text)[group[0].start():group[-1].end()],
                    doubts=() if _FONT_WORD.search(s.folded + fold(s.lead + s.heading)) else
                    ("scope",))


_SPACED = re.compile(r"atstarp|attalum|spac(?:e|ing)|interval|интервал|\bpirms\b|\bpec\b|before|after|отступ|"
                     r"\bline height|atkap|indent")
_SIZE_WORD = re.compile(r"font|typeface|srift|burt|simbol|\bsize|izmer|lielum|type size|шрифт|гарнитур|кегл|"
                        r"размер|символ|" + "|".join(re.escape(name.lower()) for name in _FONT_NAMES))
_SIZES = (
    re.compile(_NUM + r"(?:\s*[–-]\s*(\d{1,2}))?[\s-]*(?:pt\b|pts\b|points?\b|punkt\w*|пт\b|пункт\w*|"
               r"кегл\w*)"),
    re.compile(r"(?:font size|type size|\bsize|izmer\w*|lielum\w*|кегл\w*|размер\w*)"
               r"(?: \w+){0,6}?\W{1,4}(?:ir |is |of |ar |be )?(?:\(?font size\)?\W*)?" + _NUM +
               r"(?:\s*[–-]\s*(\d{1,2}))?(?!\d|\s*(?:mm|cm|мм|см|%|x|×|reiz))"),
    re.compile(_NUM + r"()\.?\s?(?:burtu )?(?:izmer|lielum|кегл)\w*"),
    re.compile(r"(?:" + "|".join(re.escape(n.lower()) for n in _FONT_NAMES) + r")[\s,(–-]{1,4}" +
               _NUM + r"()(?!\d|\s*(?:mm|cm|мм|см|%))"),
)


def _font_sizes(s: Statement) -> Iterator[Found]:
    if not (_FONT_WORD.search(s.folded) or re.search(r"\bsize\b|размер|izmer|lielum", s.folded)
            and _FONT_WORD.search(fold(s.lead + " " + s.heading + " " + s.looked))):
        return
    taken: list[tuple[int, int]] = []
    if _drawn(s) or re.search(r"punktu skait|\bscore|\bgrad(?:e|ing)|\bbalss|\bбалл|оценк", s.folded):
        return
    for pattern in _SIZES:
        for m in pattern.finditer(s.folded):
            if any(m.start(1) < b and a < m.end(1) for a, b in taken):
                continue
            size, ahead = _value(m[1]), s.folded[:m.start(1)]
            spaced = max((found.end() for found in _SPACED.finditer(ahead)), default=-1)
            sized = max((found.end() for found in _SIZE_WORD.finditer(ahead)), default=-1)
            if not 6 <= size <= 48 or size % 0.5 or spaced > sized and not _SIZE_WORD.search(m[0]) or \
                    re.match(r"\W{0,2}(?:atstarp|spac|interval|интервал)", s.folded[m.end():]):
                continue
            taken.append((m.start(1), m.end()))
            text = (s.looked or s.text)[m.start(1):m.end()].strip()
            both = next((b for b in _BOTH.finditer(s.folded) if b.start(2) == m.start(1)), None)
            if both and _value(both[1]) < size:
                yield Found("font_size", both.start(1), m.end(), BETWEEN, [_value(both[1]), size],
                            (s.looked or s.text)[both.start():m.end()])
            elif m[2] and _value(m[2]) > size:
                yield Found("font_size", m.start(1), m.end(), BETWEEN, [size, _value(m[2])], text)
            else:
                yield Found("font_size", m.start(1), m.end(1),
                            _relation(s.folded, m.start(1), m.end()), size, text)


def _drawn(s: Statement) -> bool:
    """The words in the picture of a page (sizes one after another, with
    nothing said about them) or a line of points: "margins 1 - fonts 1"."""
    if re.search(r"(?:\b[a-zа-я]+ \d\s*[-–]\s*){2,}", s.folded) or \
            not re.sub(r"\d+(?:[.,]\d+)?\s*(?:pt|mm|cm)?\b|\W", "", s.folded):
        return True
    return len(re.findall(r"\d\s*(?:pt|punkt|mm|cm|пт|см|мм)\b", s.folded)) >= 4 and \
        len(set(re.findall(r"(\d+)\s*(?:pt|punkt)", s.folded))) >= 3 and \
        not (_STATED.search(s.folded) or _have_to(s.text))


_LINES = re.compile(
    r"rindstarp\w*|starprind\w*|(?:interval|atstarp|attalum)\w*(?: \w+){0,3}? starp (?:\w+ ){0,4}?rind\w*|"
    r"rind\w* (?:interval|atstarp|attalum)\w*|line[- ]?spac\w*|spac(?:ed|ing)\b|interval\w*|"
    r"\batstarp[iu]\b|межстрочн\w*|интервал\w*|между строк\w*")
_SPACING_WORDS = {
    r"vienkars\w*|vienu interval\w*|viena interval\w*|\bsingle|одинарн\w*|один интервал|"
    r"через один|одного интервала": 1,
    r"pusotr\w*|one[- ]and[- ]a[- ]half|полутор\w*": 1.5,
    r"dubult\w*|divkars\w*|\bdouble|двойн\w*|два интервала|через два": 2,
}


def _line_spacing(s: Statement) -> Iterator[Found]:
    words = list(_LINES.finditer(s.folded))
    if not words or re.search(r"\b(?:starp (?:tiem|tam)|between them|между ними)\b", s.folded) or _drawn(s):
        return
    found: dict[tuple[int, int], tuple[float, str]] = {}
    for word in words:
        begin, stop = _window(s.folded, word.start() - 26, word.end() + 34)
        for m in re.finditer(r"(?<![\d.,])([1-3](?:[.,]\d{1,2})?)(?![\d]|[.,]\d|\s*(?:pt|punkt|пт|пункт|"
                             r"cm|mm|см|мм|%|\.? (?:tabul|attel|piel|nod|lap)))", s.folded[begin:stop]):
            at = begin + m.start(1)
            inside = s.folded[min(at, word.end()):max(at, word.start())]
            if not re.search(r"[.;]\s|\bkegl|\bburt|\bmal", inside) and _value(m[1]) in (
                    1, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4, 1.5, 1.6, 1.75, 2, 2.5, 3):
                found.setdefault((at, begin + m.end(1)), (_value(m[1]), m[1]))
        for pattern, value in _SPACING_WORDS.items():
            for m in re.finditer(pattern, s.folded[begin:stop]):
                found.setdefault((begin + m.start(), begin + m.end()), (value, m[0]))
    last = None
    for (start, end), (value, _) in sorted(found.items()):
        if last and last[1] == value and start - last[0] < 24:     # "1 (Single)", "1.5 (one and a half)"
            continue
        last = (end, value)
        yield Found("line_spacing", start, end, _relation(s.folded, start, end), value,
                    (s.looked or s.text)[start:end])


def _paragraph_spacing(s: Statement) -> Iterator[Found]:
    for m in re.finditer(r"(?:atstarp\w*|attalum\w*|spac(?:e|ing)|interval\w*|интервал\w*|отступ\w*)"
                         r"(?:[^.;\d]{0,60}?)(?:pirms|pec|before|after|between paragraphs|starp rindkop\w*|"
                         r"перед|после|между абзац\w*)[^.;\d]{0,30}" + _NUM + r"\s*(?:pt|punkt\w*|пт|пункт\w*)",
                         s.folded):
        yield Found("paragraph_spacing", m.start(1), m.end(), IS, _value(m[1]),
                    (s.looked or s.text)[m.start(1):m.end()])


_SIDES = {
    "left": r"kreis\w*|\bleft\b|лев\w*|слева", "right": r"\blab(?:a|aja|ajam|ajai|as|ais|ajo|o|am)\b|\bright\b|"
    r"прав(?:ое|ого|ом|ый|ая|ой|ую)?\b|справа", "top": r"augs\w*|\btop\b|\bupper\b|верх\w*|сверху",
    "bottom": r"apaks(?!nod|virs|izl|gr|punkt)\w*|\blej\w*|\bbottom\b|\blower\b|нижн\w*|снизу",
    "all": r"vis\w+ (?:cetr\w+ )?(?:pus|mal)\w*|(?:on )?all (?:four )?(?:sides|margins|edges)|"
           r"every side|со всех сторон|все пол\w+|всех пол\w+",
    "others": r"parej\w*|cit\w+ mal\w*|(?:the )?other (?:margins|sides|three)|the others|remaining|"
              r"остальн\w*",
}
_SIDE = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in _SIDES.items()))
_MARGIN_WORD = re.compile(r"\bmal(?:a|as|am|u|ai)\b|\blauk(?:i|iem|us|u)\b|\bmargins?\b|\bпол(?:я|ей|ям|е|ю|ями)\b|brivu laukumu|"
                          r"atkap\w* no|отступ\w* от кра")
_LENGTHS = re.compile(_NUM + r"(?:\s*[–-]\s*" + _NUM + r")?\s*" + _LENGTH + "?")


def _margins(s: Statement) -> Iterator[Found]:
    folded = s.folded
    context = _MARGIN_WORD.search(folded)
    if not context and not _MARGIN_WORD.search(fold(s.lead)):
        return
    tokens: list[tuple[str, re.Match]] = []
    for m in _SIDE.finditer(folded):
        tokens.append(("side", m))
    units = [m for m in _LENGTHS.finditer(folded)]
    last_unit = next((m[3] for m in reversed(units) if m[3]), None)
    restated = [m.span() for m in re.finditer(r"\([^)]*\)", folded)]
    for m in units:
        if not (m[3] or last_unit) or re.search(r"rindkop|\bfirst line|абзац|1\.\s*rind",
                                                folded[max(0, m.start() - 45):m.start()]):
            continue
        inside = any(a < m.start() < b for a, b in restated)
        before = [t for t in tokens if t[0] == "value" and t[1].end() <= m.start()]
        if inside and before and m[3] and before[-1][1][3] and _near(before[-1][1], m):
            continue                                    # "1 inch (2.54 cm)": the same again
        unit = m[3] or last_unit
        if not 5 <= _millimetres(m[1], unit) <= 60:
            continue
        tokens.append(("value", m))
        tokens.sort(key=lambda token: token[1].start())
    values = [t for t in tokens if t[0] == "value"]
    if not values or not any(t[0] == "side" for t in tokens):
        return
    # "Left 3 cm, right 2 cm" or "3 cm from the left, 2 cm from the right": a
    # part between two commas shows it itself, a part with a side or a number
    # alone goes with the others.
    first = next(i for i, t in enumerate(tokens) if t[0] == "value")
    ahead = any(t[0] == "side" for t in tokens[:first])
    said: dict[str, re.Match] = {}
    waiting: list[str] = []
    current = None
    for part in _parts_of(folded, tokens):
        kinds = [what for what, _ in part]
        here = kinds[0] == "side" if len(set(kinds)) == 2 else ahead
        for what, m in part:
            if what == "side" and here:
                waiting.append(m.lastgroup)
            elif what == "side":
                if current is not None:
                    said.setdefault(m.lastgroup, current)
            else:
                for side in waiting if here else ():
                    said.setdefault(side, m)
                waiting, current = [] if here else waiting, m
    rest = said.pop("others", None) or said.pop("all", None)
    sides = ("left", "right", "top", "bottom")
    if rest is not None:
        for side in sides:
            said.setdefault(side, rest)
    for side in sides:
        if (m := said.get(side)) is None:
            continue
        unit = m[3] or last_unit
        low = _millimetres(m[1], unit)
        text = (s.looked or s.text)[m.start():m.end()].strip() + ("" if m[3] else f" {last_unit}")
        doubts = () if m[3] else ("unit",)
        if m[2]:
            yield Found(f"margin_{side}", m.start(), m.end(), BETWEEN,
                        [low, _millimetres(m[2], unit)], text, "whole", doubts)
        else:
            yield Found(f"margin_{side}", m.start(), m.end(), _relation(folded, m.start(), m.end()),
                        low, text, "whole", doubts)


def _parts_of(folded: str, tokens: list) -> list[list]:
    """The tokens between two commas, semicolons or brackets."""
    parts, end = [], None
    for what, m in tokens:
        if end is None or re.search(r"[,;()](?!\d)", folded[end:m.start()]):
            parts.append([])
        parts[-1].append((what, m))
        end = m.end()
    return parts


def _near(a: re.Match, b: re.Match) -> bool:
    one, other = _millimetres(a[1], a[3]), _millimetres(b[1], b[3])
    return abs(one - other) <= 0.05 * max(one, other)


_PARAGRAPH_START = re.compile(
    r"rindkop\w*[^.;]{0,40}? atkap\w*|(?:pirmas|1\.) rindas? atkap\w*|atkap\w*(?: \w+){0,3} (?:rindkop|"
    r"pirm\w+ rind)\w*|jaun\w+ rindkop\w*|first[- ]line|paragraph indent\w*|indent\w*(?: \w+){0,5} "
    r"paragraph\w*|paragraphs?(?: \w+){0,4} indent\w*|абзацн\w* отступ\w*|отступ\w* (?:первой строки|абзац\w*)|"
    r"красн\w+ строк\w*")


def _first_line(s: Statement) -> Iterator[Found]:
    for word in _PARAGRAPH_START.finditer(s.folded):
        begin, stop = _window(s.folded, word.start() - 24, word.end() + 60)
        for m in re.finditer(_NUM + r"(?:\s*[–-]\s*" + _NUM + r")?(?:\s*\([^)]*\))?\s*" + _LENGTH,
                             s.folded[begin:stop]):
            low = _millimetres(m[1], m[3])
            text = (s.looked or s.text)[begin + m.start():begin + m.end()]
            if not 2 <= low <= 25:
                continue
            high = _millimetres(m[2], m[3]) if m[2] else low
            yield Found("first_line", begin + m.start(), begin + m.end(),
                        BETWEEN if high > low else IS, [low, high] if high > low else low, text)
            return
        if re.search(r"\b(?:bez|without|no|без|nav)\b(?: \w+){0,2} (?:atkap|indent|отступ|абзацн)",
                     s.folded[begin:stop]) and not re.search(r"kluda|mistake|error|ошибк", s.folded):
            yield Found("first_line", word.start(), word.end(), IS, 0, "", "", ("negation",))
            return


_NEGATED = re.compile(r"\b(?:not|never|don[’']?t|avoid|without|nedrikst|nelieto|neizmanto|nevajag|bez|не|нельзя|без)\s+"
                      r"(?:\w+\s+){0,2}$")


def _choices(kind: str, patterns: dict[str, str], context: str = "", place: str = "",
             unless: str = "") -> "callable":
    """A finder for rules with one of a few values."""
    compiled = {value: re.compile(pattern) for value, pattern in patterns.items()}
    around, never = re.compile(context) if context else None, re.compile(unless) if unless else None

    def find(s: Statement) -> Iterator[Found]:
        if around and not around.search(s.folded) or never and never.search(s.folded):
            return
        for value, pattern in compiled.items():
            if m := pattern.search(s.folded):
                no = _NEGATED.search(s.folded[:m.start()])
                yield Found(kind, m.start(), m.end(), NOT if no else IS, value,
                            (s.looked or s.text)[m.start():m.end()], place, ("negation",) if no else ())
                return
    return find


_alignment = _choices("alignment", {
    "justify": r"izlidzin\w*(?: \w+){0,3} (?:gar |pie )?aba\w* (?:lapas )?(?:mal|pus)\w*|abpusej\w*(?: \(\w+\))? "
               r"(?:izlidzin|lidzin)\w*|(?:izlidzin|lidzin)\w*[^.;]{0,40}\bjustif\w*|\bjustif(?:ied|y)\b|"
               r"(?:выравнива\w*|выравнен\w*|выровн\w*)[^.;]{0,30}(?:по ширине|по обоим)|по ширине",
    "left": r"(?:text|body|paragraphs?)[^.;]{0,40}(?:left[- ]aligned|flush left|aligned? (?:to the )?left)|"
            r"align (?:the |all )?(?:text|paragraphs?) (?:to the |on the )?left|ragged[- ]right|"
            r"(?:текст)[^.;]{0,40}по левому краю|teksts?[^.;]{0,40}lidzin\w* (?:pret|pie|pa) kreis\w*",
}, unless=r"virsrakst\w*[^.;]{0,60}(?:izlidzin|lidzin|justif)|heading[^.;]{0,40}(?:justif|align)|"
          r"заголов\w*[^.;]{0,40}выр")
_page_size = _choices("page_size", {"a4": r"\ba\s?4\b|\bа4\b", "a5": r"\ba\s?5\b|\bа5\b",
                                    "letter": r"\b(?:us )?letter(?:[- ]size|\s*\(?8[.,]5)|8[.,]5\s*[x×]\s*11"},
                      r"format|lap|paper|page|size|лист|бумаг|формат|страниц", "whole",
                      r"pielikum\w* .*a3|poster|plakat")
_orientation = _choices("orientation", {
    "portrait": r"portret\w*|vertikal\w* (?:novietojum|orientacij|lap)\w*|\bportrait|книжн\w*",
    "landscape": r"ainav\w*|horizontal\w* (?:novietojum|orientacij|lap)\w*|\blandscape|альбомн\w*"},
    r"lap|page|orient|страниц|лист|ориент|novietojum", "whole")

_PAGES = re.compile(
    r"(?:lappus\w*|lapas?|lapu)(?: \w+){0,4} numur\w*|numur\w*(?: \w+){0,3} (?:lappus|lap[aue])\w*|"
    r"numeracij\w*[^.;]{0,30}lappus\w*|page numbers?|paginat\w*|number\w* (?:the |all )?pages|"
    r"pages?(?: \w+){0,3} number\w*|номер\w* страниц\w*|страниц\w*(?: \w+){0,3} (?:пронумеров|нумеру|номер)\w*|"
    r"нумерац\w* страниц\w*|\blapas numur\w*")
_DOWN, _UP = re.compile(r"apaks(?!nod)\w*|\blej\w*|bottom|lower|footer|foot of|нижн\w*|снизу|внизу"), \
    re.compile(r"augs\w*|\btop\b|upper|header|верхн\w*|вверху|сверху")
_MIDDLE, _RIGHT, _LEFT = re.compile(r"\bvid(?:u|us|a|ū)?\b|centr\w*|middle|центр\w*|посередин\w*|середин\w*"), \
    re.compile(r"\blab(?:a|aja|ajam|as|o|ajā)\b|right|прав\w*"), re.compile(r"kreis\w*|\bleft|лев\w*")


def _page_number(s: Statement) -> Iterator[Found]:
    m = _PAGES.search(s.folded)
    if not m or re.search(r"avota lap|literatur\w* sarakst|цитат|quot|citat|atsauc|reference|formul|"
                          r"(?:tabul|attel|pielikum)\w* numur|satura? radit|\bsadal|table of contents|"
                          r"nerakst|neliek|nenumur|not numbered|no page number|не нумер|не став", s.folded):
        return
    begin, stop = _clause(s.folded, m.start(), m.end())
    clause = s.folded[begin:stop]
    down, up = _DOWN.search(clause), _UP.search(clause)
    across = [(found.start(), name) for name, pattern in
              (("center", _MIDDLE), ("right", _RIGHT), ("left", _LEFT))
              if (found := pattern.search(clause))]
    value = f"{'bottom' if down else 'top'}_{min(across)[1]}" if (down or up) and across and \
        not (down and up) else None
    yield Found("page_number", m.start(), m.end(), IS, value,
                (s.looked or s.text)[m.start():m.end()], "whole")


_P = re.compile(r"\bp\b(?:[- ]?(?:vertib|value|знач|уров)\w*)?|varbutib\w*|nozimib\w*|значимост\w*")


def _decimals(s: Statement) -> Iterator[Found]:
    patterns = (
        rf"\b{_FEW}\s+(?:decimal\w*\s+)?(?:cipar|zim|decimal|skaitl)\w*(?: \w+){{0,2}} (?:aiz|pec) (?:komata|punkta)",
        rf"(?:aiz|pec) komata[^.;]{{0,40}}?\b{_FEW}\s+(?:cipar|zim)\w*",
        rf"\b{_FEW}[- ]?(?:decimal(?: place| digit| point| number)?s?|places? (?:after|of) (?:the )?decimal\w*|"
        rf"digits after the decimal)\b",
        rf"\b{_FEW}\s+(?:десятичн\w*\s+)?(?:знак|цифр)\w*(?: \w+)?\s+после (?:запятой|точки)",
        rf"\b{_FEW}\s+десятичн\w*\s+(?:знак|разряд)\w*",
    )
    found = []
    for pattern in patterns:
        for m in re.finditer(pattern, s.folded):
            number = _few(m[1])
            if number is not None and not any(a <= m.start() < b for a, b, _ in found):
                found.append((m.start(), m.end(), number))
    for word, number in (("десятых", 1), ("сотых", 2), ("тысячных", 3), ("hundredth", 2),
                         ("simtdal", 2), ("tukstosdal", 3)):
        if m := re.search(rf"(?:до|to the(?: nearest)?|lidz|из?) {word}\w*", s.folded):
            found.append((m.start(), m.end(), number))
    for start, end, number in sorted(found):
        begin, _ = _clause(s.folded, start, end)
        near = s.folded[max(begin, start - 60):end] + re.split(
            r"[,;]| (?:and|un|и|bet|but|но|а) ", s.folded[end:end + 24])[0]
        kind = "p_decimals" if _P.search(near) and not re.search(
            r"(?:iznemot|except|кроме)", s.folded[start:end + 30]) else "decimals"
        yield Found(kind, start, end, _relation(s.folded, start, end), number,
                    (s.looked or s.text)[start:end],
                    "tables" if kind == "decimals" and re.search(r"tabul|\btable|таблиц", near) else "whole")


def _decimal_mark(s: Statement) -> Iterator[Found]:
    m = re.search(r"decimal\w*[^.;]{0,40}?\b(komat\w*|punkt[sua]?\b|comma|point|period)|"
                  r"\b(komat\w*|comma|запят\w*|точк\w*)[^.;]{0,30}?(?:decimal\w*|десятичн\w*|дробн\w*)|"
                  r"(?:десятичн\w*|дробн\w*)[^.;]{0,40}?(запят\w*|точк\w*)", s.folded)
    if not m or re.search(r"(?:aiz|pec|pirms) komata|decimal (?:place|digit)s?\b|(?:после|перед|до) запят", m[0]) or \
            re.search(r"(?:after|before|of|behind|to) (?:the )?$|\d $", s.folded[:m.start()]) or \
            "decimal point" in m[0] and not re.search(r"\bus(?:e|ed|ing)\b|comma", s.folded):
        return
    word = next(group for group in m.groups() if group)
    value = "comma" if word.startswith(("komat", "comma", "запят")) else "point"
    if re.search(r"\b(?:not|nevis|ne|не|а не)\s+(?:a |ar |the )?" + re.escape(word), s.folded):
        value = "point" if value == "comma" else "comma"
    yield Found("decimal_mark", m.start(), m.end(), IS, value, (s.looked or s.text)[m.start():m.end()], "whole")


def _leading_zero(s: Statement) -> Iterator[Found]:
    m = re.search(r"pirms (?:komata|punkta)[^.;]{0,60}null\w*|null\w*[^.;]{0,20}pirms (?:komata|punkta)|"
                  r"leading zeros?|zeros? (?:before|in front of) the decimal|(?:ноль|нуль|нол\w*|нул\w*)"
                  r"[^.;]{0,20}(?:перед|до) (?:запят|точк|десятичн)\w*", s.folded)
    if m:
        around = s.folded[max(0, m.start() - 30):m.end() + 20]
        no = re.search(r"\b(?:no|not|without|omit|bez|neraksta|neliek|nelieto|не|без)\b", around)
        yield Found("leading_zero", m.start(), m.end(), IS, "no" if no else "yes",
                    (s.looked or s.text)[m.start():m.end()], "whole")


def _p_notation(s: Statement) -> Iterator[Found]:
    m = re.search(r"(?:exact|precise|preciz\w*|konkret\w*|точн\w*) (?:\w+ )?(?:p\b|probabilit|varbutib|"
                  r"nozimib|p-?знач|значен\w* p|уров\w* значимост)[\w-]*", s.folded)
    if m:
        yield Found("p_notation", m.start(), m.end(), IS, "exact",
                    (s.looked or s.text)[m.start():m.end()], "whole")


_PEOPLE = r"(?:respondent|dalibniek|cilvek|person|petam\w+ person|participant|people|subject|observation|" \
          r"человек|респондент|участник|испытуем|наблюден)\w*"


def _minimum_sample(s: Statement) -> Iterator[Found]:
    for m in re.finditer(r"(?<![\d.,–-])(\d{2,4})\s+(?:\w+\s+)?" + _PEOPLE, s.folded):
        if m[0].split()[-1].startswith("person") and "dat" in m[0]:
            continue
        relation = _relation(s.folded, m.start(1), m.end())
        if relation != AT_LEAST and not re.search(r"minimal|minimum|минимальн", s.folded[:m.start()]):
            continue
        begin, stop = _clause(s.folded, m.start(), m.end())
        clause = s.folded[begin:stop]
        place = "group" if re.search(r"grup|\bgroup|групп", clause) else \
            "correlation" if re.search(r"korelat|correlat|коррел", clause) else "whole"
        yield Found("minimum_sample", m.start(1), m.end(), AT_LEAST, int(m[1]),
                    (s.looked or s.text)[m.start(1):m.end()], place)


_NOTE_WORDS = re.compile(r"(?:piezim|paskaidrojum|skaidrojum|avot|\bnotes?\b|source|legend|примечан|"
                         r"источник|пояснен)\w*[^.,;]{0,40}$")


def _title_place(kind: str, things: str, over: str, under: str) -> "callable":
    thing, above, below = re.compile(things), re.compile(over), re.compile(under)
    title = re.compile(_TITLE_OF)

    def find(s: Statement) -> Iterator[Found]:
        # "In the title of the table": what it says, not where it stands.
        if not thing.search(s.folded) or re.search(r"nosaukumā|virsrakstā|in the (?:title|caption)|в заголовке", s.text, re.I):
            return
        for value, pattern in (("above", above), ("below", below)):
            for m in pattern.finditer(s.folded):
                begin, stop = _clause(s.folded, m.start(), m.end())
                clause = s.folded[begin:stop]
                behind = re.match(r"\W*(?:un \w+ |and \w+ )?(?:\w+ )?(?:\w+ )?(?:avot|piezim|paskaidrojum|skaidrojum|"
                                  r"source|notes?\b|legend|источник|примечан)", s.folded[m.end():])
                if not title.search(clause) or behind or _NOTE_WORDS.search(s.folded[begin:m.start()]):
                    continue
                yield Found(kind, m.start(), m.end(), IS, value,
                            (s.looked or s.text)[m.start():m.end()])
                return
    return find


_UNDER_IT = re.compile(r"\b(zem|virs) (?:ta|tas|tiem|tam)\b(?! \w+ (?:raksta|numur))|\b(below|under|above) (?:it|them)\b|"
                       r"\b(под|над) (?:ним|ней|ними)\b")


def _title_place_by_word(s: Statement) -> Iterator[Found]:
    """"Attēla parakstu raksta zem tā": the thing is named before."""
    for m in _UNDER_IT.finditer(s.folded):
        begin, _ = _clause(s.folded, m.start(), m.end())
        before = s.folded[begin:m.start()]
        thing = list(re.finditer(r"\b(?:(tabul|table|таблиц)|(attel|figure|chart|graph|рисун|график|диаграмм))", before))
        if not thing or not re.search(_TITLE_OF, before) or _NOTE_WORDS.search(before) or m.start() - thing[-1].end() > 90:
            continue
        value = "above" if m[0].startswith(("virs", "above", "над")) else "below"
        yield Found("table_title" if thing[-1][1] else "figure_title", m.start(), m.end(), IS, value,
                    (s.looked or s.text)[m.start():m.end()])
        return


_table_title = _title_place(
    "table_title", r"\btabul|\btables?\b|таблиц",
    r"\bvirs (?:\w+ )?tabul\w*\b(?! (?:kart|numur|virsrakst|nosauk))|above (?:the |each |every )?tables?|"
    r"(?:over|on top of) (?:the |each )?table|над таблиц\w*|at the top of (?:the |each )?table",
    r"\bzem (?:\w+ )?tabul\w*\b(?! (?:kart|numur|virsrakst|nosauk))|(?:below|under(?:neath)?|beneath) "
    r"(?:the |each |every )?tables?|под таблиц\w*")
_figure_title = _title_place(
    "figure_title", r"\battel|\bfigures?\b|\bcharts?\b|\bgraphs?\b|рисун|график|диаграмм|ilustracij",
    r"\bvirs (?:\w+ )?(?:attel|ilustracij)\w*\b(?! (?:kart|numur|nosauk))|above (?:the |each |every )?"
    r"(?:figure|chart|graph)s?|над рисунк\w*",
    r"\bzem (?:\w+ )?(?:attel|ilustracij)\w*\b(?! (?:kart|numur|nosauk))|(?:below|under(?:neath)?|"
    r"beneath) (?:the |each |every )?(?:figure|chart|graph|image|picture)s?|под рисунк\w*|подрисуночн\w*")


def _numbering(s: Statement) -> Iterator[Found]:
    word = re.search(r"numur\w*|numeracij\w*|numere\w*|numure\w*|\bnumber\w*|нумер\w*|номер\w*", s.folded)
    places = [name for name, pattern in (("tables", r"\btabul|\btable|таблиц"),
                                         ("figures", r"\battel|\bfigure|рисун|ilustracij"))
              if re.search(pattern, s.folded)]
    if not word or not places:
        return
    chapter = re.search(r"(?:katr\w+ |vien\w+ )?(?:nodal|dal)\w* ietvaros|katr\w+ (?:nodal|dal)\w*(?: atsevisk\w*)?|"
                        r"nodalas numur\w*|by chapters?|within (?:each |the |a )?(?:chapter|section)|per chapter|"
                        r"chapter number|в пределах (?:каждо\w+ )?(?:глав|раздел)\w*|по главам|номер\w* главы",
                        s.folded)
    through = re.search(r"vienot\w* numeracij\w*|visa\w* (?:zinatnisk\w+ )?darb\w*(?: ietvaros)?|caurej\w*|"
                        r"consecutive\w*|throughout|sequential\w*|in the order|сквозн\w*|по всей работе",
                        s.folded)
    m = chapter or through
    if m:
        for place in places:
            yield Found("numbering", m.start(), m.end(), IS, "by_chapter" if chapter else "continuous",
                        (s.looked or s.text)[m.start():m.end()], place)


def _table_borders(s: Statement) -> Iterator[Found]:
    if not re.search(r"\btabul|\btable|таблиц", s.folded + " " + fold(s.lead + " " + s.heading)):
        return
    lines = r"(?:lin|svitr|line|rule|border|лини|черт)\w*"
    across = re.search(rf"horizontal\w*(?: \w+)? {lines}|горизонтальн\w* {lines}", s.folded)
    upright = re.search(rf"(?:vertikal|vertical|вертикальн)\w*(?: \w+)? {lines}", s.folded)
    no = r"\b(?:no|not|without|avoid|nelieto|nav|bez|nedrikst|neizmanto|не|без|нет|omit)\b"
    if across and re.search(r"\b(?:tikai|only|just|только)\b", s.folded) or \
            upright and re.search(no, s.folded):
        m = across or upright
        yield Found("table_borders", m.start(), m.end(), IS, "horizontal",
                    (s.looked or s.text)[m.start():m.end()], "tables")


def _figure_colours(s: Statement) -> Iterator[Found]:
    if not re.search(r"attel|figure|chart|graph|grafik|diagram|рисун|график|диаграмм|ilustr|image", s.folded):
        return
    plain_ones = re.search(r"meln\w*(?:\s?(?:un|/|-)\s?)?balt\w*|black[- ]and[- ]white|gr[ae]y ?scale|"
                           r"shades of gr[ae]y|черно[- ]?бел\w*|оттенк\w* серого|pelektonu\w*", s.folded)
    colours = re.search(r"krasain\w*|\bcolou?r(?:s|ed|ful)?\b|цветн\w*", s.folded)
    if plain_ones:
        yield Found("figure_colours", plain_ones.start(), plain_ones.end(), IS, "black_and_white",
                    (s.looked or s.text)[plain_ones.start():plain_ones.end()], "figures")
    elif colours and re.search(
            r"(?:jabut|var but|drikst|atlaut|pielaujam|nelieto|neizmanto|(?:should|must|may|can)(?: not)? (?:be|use|contain)|"
            r"avoid|do not use|allowed|долж\w* быть|допуска|могут быть|нельзя)[^.;]{0,40}(?:krasain|colou?r|цветн)|"
            r"(?:krasain|colou?r|цветн)\w*[^.;]{0,50}(?:pielaujam|atlaut|drikst|allowed|acceptable|permitted|"
            r"(?:may|can|must|should)(?: not)? be used|"
            r"допуска|разреша)", s.folded):
        no = re.search(r"\b(?:no|not|without|avoid|nelieto|nav|bez|nedrikst|neizmanto|не|без|нельзя)\b",
                       s.folded[max(0, colours.start() - 40):colours.end() + 40])
        yield Found("figure_colours", colours.start(), colours.end(), IS,
                    "black_and_white" if no else "colour",
                    (s.looked or s.text)[colours.start():colours.end()], "figures",
                    ("negation",) if no else ())


def _correlation_table(s: Statement) -> Iterator[Found]:
    m = re.search(r"korelacij\w*[^.;]{0,40}(?:tabul|matric)\w*|(?:tabul|matric)\w*[^.;]{0,30}korelacij\w*|"
                  r"correlation (?:table|matri)\w*|корреляционн\w* (?:таблиц|матриц)\w*", s.folded)
    once = re.search(r"vienreiz|tikai vien\w* pus|diagonal|trisstur|\bonce\b|triang|one half|upper half|lower half|"
                     r"один раз|диагонал|половин|треугольн", s.folded)
    if m and once:
        yield Found("correlation_table", once.start(), once.end(), IS, "each_once",
                    (s.looked or s.text)[once.start():once.end()], "tables")


def _table_split(s: Statement) -> Iterator[Found]:
    if not re.search(r"\btabul|\btables?\b|таблиц", s.folded):
        return
    whole = re.search(r"(?:nedrikst|nevar|jabut|ne)\w*[^.;]{0,40}(?:parsnie\w*|vien\w* lap|1 lap|dalit|sadal)\w*|"
                      r"(?:fit|kept?|be) (?:\w+ ){0,3}(?:on|to) (?:a |one |a single )?(?:single |one )?page|"
                      r"not (?:be )?(?:split|divided|broken|continue)\w*|на одной странице|не (?:разрыва|дел|переноси)\w*",
                      s.folded)
    goes_on = re.search(r"tabulas turpinajum\w*|turpina\w*[^.;]{0,30}(?:nakam\w* lap|lappus)\w*|"
                        r"continu\w*[^.;]{0,30}(?:next|following) page|table \w+ \(?continued\)?|"
                        r"продолжени\w* таблиц\w*|(?:перенос\w*|продолж\w*)[^.;]{0,30}(?:следующ\w*|друг\w*) страниц\w*",
                        s.folded)
    m = goes_on or whole
    if m:
        yield Found("table_split", m.start(), m.end(), IS, "may_continue" if goes_on else "whole",
                    (s.looked or s.text)[m.start():m.end()], "tables")


def _references_in_text(s: Statement) -> Iterator[Found]:
    m = re.search(r"(?:atsauc|norad)\w*[^.;]{0,30}\buz\b[^.;]{0,30}(?:tabul|attel)\w*|"
                  r"(?:tabul|attel)\w*[^.;]{0,60}(?:jabut |ir )?atsauc\w*|(?:every|each|all) (?:tables?|figures?)"
                  r"[^.;]{0,50}(?:refer|mention|cit|call)\w*|(?:refer|cit)\w* (?:to )?(?:every|each|all) (?:table|figure)s?|"
                  r"(?:tables?|figures?)[^.;]{0,40}(?:referred to|mentioned|cited|called out) in the text|"
                  r"ссылк\w*[^.;]{0,20} на[^.;]{0,30}(?:таблиц|рисун)\w*|на (?:кажд\w+|все) (?:таблиц|рисун)\w*[^.;]{0,40}ссыл\w*",
                  s.folded)
    if m and re.search(r"tekst|\btext|текст|jabut|darb|\bmust|\bshould|долж", s.folded):
        places = [name for name, pattern in (("tables", r"tabul|table|таблиц"),
                                             ("figures", r"attel|figure|рисун")) if re.search(pattern, s.folded)]
        for place in places:
            yield Found("references_in_text", m.start(), m.end(), IS, None,
                        (s.looked or s.text)[m.start():m.end()], place)


_THOUSANDS = r"(\d{1,3}(?:[ ,.\u00a0]\d{3})+|\d{2,6})"
_IN_WORDS = re.compile(_THOUSANDS + r"(?:\s*(?:[–-]|lidz|to|до)\s*" + _THOUSANDS + r")?\s*(?:(words?|vard\w*|слов\w*)|"
                       r"(characters?|zim\w*|rakstzim\w*|печатн\w* знак\w*|знак\w*))\b")


def _length_in_words(s: Statement) -> Iterator[Found]:
    """"Not more than 10,000 words", "40 000 знаков"."""
    for m in _IN_WORDS.finditer(s.folded):
        low, high = (int(re.sub(r"\D", "", part)) if part else None for part in m.group(1, 2))
        before = s.folded[max(0, m.start() - 60):m.start()]
        if re.search(r"aiz komata|after the decimal|после запят|keywords?|atslegvard|atslegas vard|ключев\w* слов|"
                     r"titl|nosaukum|quot|citat|цитат", s.folded) or low < 50:
            continue
        kind, abstract = "length_words" if m[3] else "length_signs", _PART["abstract"].search(s.folded)
        relation = BETWEEN if high and high > low else _relation(s.folded, m.start(1), m.end())
        if relation == IS and re.search(r"limit\w* (?:to|of|is)|exceed|parsnie|превыша", before):
            relation = AT_MOST
        yield Found(kind, m.start(), m.end(), relation, [low, high] if relation == BETWEEN else low,
                    (s.looked or s.text)[m.start():m.end()], "abstract" if abstract else "whole")


def _length(s: Statement) -> Iterator[Found]:
    context = r"apjom\w*|\blength|volume|\blong\b|объем\w*|garum\w*|lappusu skait\w*|lapu skait\w*|number of pages"
    if not re.search(context, s.folded + " " + fold(s.lead)) or \
            re.search(r"anotacij|kopsavilk|\babstract|citat|quot|prezent|ievad\w* apjom|recenzij|atsauksm|тезис|аннотац",
                      s.folded):
        return
    if re.search(r"isbn|\bdoi\b|//", s.folded) or any(_PART[name].search(s.folded) for name in (
            "introduction", "literature", "results", "discussion", "conclusions")):
        return
    ranges = [m for m in re.finditer(r"(\d{1,3})\s*(?:[–-]|lidz|to|до)\s*(\d{1,3})\s*(?:lpp|lappus|lap[aup]|pages?|"
                                     r"страниц|стр)\w*", s.folded) if int(m[1]) < int(m[2])]
    for m in ranges:
        yield Found("length", m.start(), m.end(), BETWEEN, [int(m[1]), int(m[2])],
                    (s.looked or s.text)[m.start():m.end()], "whole")
    if ranges:
        return
    for m in re.finditer(r"(\d{1,3})\s*(?:lpp|lappus|lapam|pages?\b|страниц|стр\b)\w*", s.folded):
        relation = _relation(s.folded, m.start(1), m.end())
        if 2 <= int(m[1]) <= 400 and (relation != IS or re.search(context, s.folded)):
            yield Found("length", m.start(), m.end(), relation, int(m[1]),
                        (s.looked or s.text)[m.start():m.end()], "whole")


_PART_WORDS = {
    "title_page": r"titullap\w*|title page|титульн\w* лист\w*",
    "abstract": r"anotacij\w*|kopsavilkum\w*|abstracts?|summary|аннотаци\w*|реферат\w*",
    "contents": r"satur(?:s|a radit\w*)\b|table of contents|\bcontents\b|содержани\w*|оглавлени\w*",
    "introduction": r"ievad\w*|introduction|введени\w*",
    "questions": r"(?:petijuma |darba )?hipotez\w*|petijuma jautajum\w*|research questions?|hypothes[ei]s|"
                 r"исследовательск\w* вопрос\w*|гипотез\w*",
    "literature": r"literatur\w* (?:apskat|analiz)\w*|teoretisk\w* dal\w*|literature review|theoretical (?:part|background|framework)|"
                  r"обзор\w* литератур\w*|теоретическ\w* (?:часть|част\w*|глав\w*)",
    "methodology": r"metodologij\w*|(?:petijuma |petniecibas )?metodes\b|metozu dal\w*|\bmethods?\b(?: section)?|"
                   r"methodology|метод\w* исследовани\w*|методик\w*|методологи\w*",
    "participants": r"petijuma dalibniek\w*|dalibnieki|participants|sample description|участник\w*|выборк\w*",
    "instruments": r"petijuma instrument\w*|instrumentarij\w*|\binstruments?\b|\bmeasures\b|\bmaterials\b|инструмент\w*|опросник\w*",
    "results": r"rezultat(?:i|u|os|iem)\b|empirisk\w* dal\w*|\bresults\b|empirical part|результат\w*",
    "discussion": r"diskusij\w*|iztirzajum\w*|\bdiscussion\b|обсуждени\w*",
    "limitations": r"ierobezojum\w*|limitations?|ограничени\w*",
    "conclusions": r"secinajum\w*|noslegum(?:s|a dala)\b|conclusions?|выводы?|заключени\w*",
    "references": r"(?:izmantot\w+ )?(?:literaturas|avotu)(?: un \w+)? sarakst\w*|bibliografij\w*|reference(?:s| list)|bibliography|"
                  r"списо?к\w* (?:использованн\w* )?(?:литератур|источник)\w*",
    "appendices": r"pielikum\w*|appendi(?:x|ces)|приложени\w*",
}
_PART = {name: re.compile(rf"(?:{pattern})") for name, pattern in _PART_WORDS.items()}
_STRUCTURE = re.compile(r"struktur\w*|sastavdal\w*|(?:darba|obligat\w*) dal(?:as|u|am)|sastav(?:s|a|et)?\b|ietilpst|ieklauj|"
                        r"structure|consists? of|parts of|sections|following (?:parts|sections|order)|"
                        r"состо\w+ из|структур\w*|состав\w*|включа\w*|разделы|раздел\w*")


def _parts(s: Statement) -> Iterator[Found]:
    """A sentence, or a line and its list, that names the parts of a work."""
    text = s.folded
    if not _STRUCTURE.search(text + " " + fold(s.lead)):
        return
    named = sorted((m.start(), m.end(), name) for name, pattern in _PART.items()
                   if (m := pattern.search(text)))
    if len(named) >= 5 and (named[-1][1] - named[0][0]) / len(named) < 70:
        yield Found("parts", named[0][0], named[-1][1], IS, [name for _, _, name in named], "", "whole")


# Kinds without a value: the sentence has to be about them and to ask for something.
_ASKED = {
    "headings": (r"virsrakst\w*|nodal\w* nosaukum\w*|\bheadings?\b|заголов\w*",
                 r"trekn(?:rakst|\w* druk)|\bbold|liel\w* burt|capital|upper ?case|numur|number|jaun\w* lap|new page|centr|"
                 r"kreis|punkt\w* neliek|full stop|полужирн|прописн|нумер|новой страниц|точк\w* (?:в конце )?не став|italic|slipr|курсив"),
    "descriptives": (r"aprakstos\w* statistik\w*|videj\w* (?:aritmetisk|vertib)\w*|standartnovirz\w*|descriptive statistics|"
                     r"means? (?:and|,) (?:the )?standard deviations?|\bm\b[ ,()=.\w]{0,14}\bsd\b|описательн\w* статистик\w*|"
                     r"средн\w*[^.;]{0,40}отклонени\w*", ""),
    "effect_size": (r"efekta (?:lielum|izmer|stiprum|apjom)\w*|effect sizes?|(?:размер|величин)\w* эффект\w*|cohen[’'´]?s d", ""),
    "confidence_interval": (r"ticamibas interval\w*|confidence intervals?|\b95 ?% (?:ci|ti)\b|доверительн\w* интервал\w*", ""),
    "sample_size": (r"izlases (?:lielum|apjom)\w*|(?:respondentu|dalibnieku) skait\w*|sample sizes?|"
                    r"number of (?:participants|respondents|cases|observations)|(?:объем|размер)\w* выборк\w*|"
                    r"(?:числ|количеств)\w* (?:участник|респондент|испытуем)\w*", ""),
    "assumptions": (r"normal\w* sadalijum\w*|sadalijum\w* (?:normalit|atbilst)\w*|normalitat\w*|(?:statistical |test )?assumptions?|"
                    r"normality|homogeneity|homoscedastic\w*|нормальност\w*|предпосыл\w*|допущени\w*", ""),
    "reliability": (r"kron?baha?\w*|iekse\w* saskan\w*|drosum\w* (?:radit|koeficient)\w*|ticamibas (?:radit|koeficient)\w*|"
                    r"psihometrisk\w*|cronbach\w*|internal consistency|\breliability\b|psychometric\w*|кронбах\w*|"
                    r"надежност\w*|внутренн\w* согласованност\w*|психометрическ\w*", ""),
    "software": (r"(?:apstrades|aprekin\w*|statistik\w*|dator) ?program\w*|\bspss\b|\bjasp\b|\bjamovi\b|\bstata\b|"
                 r"(?:statistical )?software|статистическ\w* (?:программ|пакет)\w*|программн\w* (?:обеспечени|пакет)\w*", ""),
    "ethics_approval": (r"etikas (?:komitej|komisij|atlauj)\w*|ethic\w* (?:committee|board|commission|approval|review|clearance)\w*|"
                        r"institutional review board|\birb\b|этическ\w* (?:комитет|комисси|экспертиз)\w*", ""),
    "informed_consent": (r"informet\w* piekrisan\w*|informed consent|consent (?:form|of the participants)|"
                         r"информированн\w* согласи\w*", ""),
    "personal_data": (r"personas dat\w*|personiga?s? dat\w*|sensitiv\w* (?:vai \w+ )?dat\w*|anonim\w*|konfidencial\w*|personal data|"
                      r"anonymi[sz]\w*|confidential\w*|pseudonymi[sz]\w*|gdpr|персональн\w* данн\w*|анонимн\w*|конфиденциальн\w*", ""),
    "plagiarism": (r"plagiat\w*|plagiari\w*|плагиат\w*|антиплагиат\w*|originalitat\w*|оригинальност\w*|"
                   r"similarity (?:index|score|report|check)", ""),
}
_ASKED_RE = {kind: (re.compile(about), re.compile(also) if also else None)
             for kind, (about, also) in _ASKED.items()}
_ASKS = re.compile(
    r"\b(?:norad(?:a|i|ams|ama|it|ita|iti|ot)|jamin|\bmin\b|raksturo|apraksta|sniedz|pievieno|ieklauj|aprekina|"
    r"report(?:ed)?|state[ds]?|give|given|include[ds]?|provide[ds]?|indicate[ds]?|describe[ds]?|specif\w+|"
    r"present(?:ed)?|obtain(?:ed)?|submit(?:ted)?|name[ds]?|check(?:ed)?|test(?:ed)?|"
    r"указ\w+|привод\w+|привест\w+|описыва\w+|описат\w+|получ\w+|представ\w+|провер\w+)\b")


def _asked(s: Statement) -> Iterator[Found]:
    strong = any(pattern.search(words) for _, pattern in _MODALS for words in (s.folded, fold(s.lead))) or \
        _have_to(s.text)
    asks = _ASKS.search(s.folded)
    for kind, (about, also) in _ASKED_RE.items():
        m = about.search(s.folded)
        if m and (not also or also.search(s.folded)) and (
                strong or asks or kind == "headings" and _STATED.search(s.folded)) and not (
                kind == "headings" and re.search(r"\btabul|\battel|\btables?\b(?! of c)|\bfigure|таблиц|рисун|satura? radit|"
                                                 r"table of contents|оглавлен", s.folded)):
            yield Found(kind, m.start(), m.end(), IS, None, (s.looked or s.text)[m.start():m.end()],
                        "headings" if kind == "headings" else "whole")


_CITED = (("APA", r"\bapa\b"), ("ISO 690", r"iso[- ]?690"), ("IEEE", r"\bieee\b"), ("Vancouver", r"vancouver|ванкувер"),
          ("Harvard", r"harvard\w*(?=[^.;]{0,24}(?:styl|stil|system|sistem|refer|atsauc|vancouver|apa\b))|гарвард"), ("MLA", r"\bmla\b"), ("Chicago", r"chicago (?:manual|style)|чикаг"),
          ("AMA", r"\bama style|\bama\b manual"), ("GOST", r"\bгост\b|\bgost\b"), ("Oxford", r"oxford (?:style|reference)"))


def _citation(s: Statement) -> Iterator[Found]:
    if not re.search(r"atsauc|literatur|avot|bibliogr|stil|refer|citation|\bcit|\bstyle|источник|литератур|"
                     r"ссылк|цитир|оформл", s.folded):
        return
    found = [(m.start(), m.end(), name) for name, pattern in _CITED if (m := re.search(pattern, s.folded))]
    if found and not re.search(r"\(apa,? \d{4}|apa \(\d{4}", s.folded):
        found.sort()
        yield Found("citation_style", found[0][0], found[-1][1], ONE_OF if len(found) > 1 else IS,
                    [name for _, _, name in found], (s.looked or s.text)[found[0][0]:found[-1][1]], "references")


def _minimum_sources(s: Statement) -> Iterator[Found]:
    for m in re.finditer(r"(?<![\d.,–-])(\d{1,3})(?:\s*[–-]\s*(\d{1,3}))?\s+(?:\w+\s+){0,3}(?:avot|literaturas vienib|publikacij|"
                         r"sources?|references|источник|наименован|публикац)\w*", s.folded):
        relation = _relation(s.folded, m.start(1), m.end())
        if m[2] and int(m[2]) > int(m[1]):
            yield Found("minimum_sources", m.start(), m.end(), BETWEEN, [int(m[1]), int(m[2])],
                        (s.looked or s.text)[m.start():m.end()], "references")
        elif relation != IS and int(m[1]) >= 3:
            yield Found("minimum_sources", m.start(), m.end(), relation, int(m[1]),
                        (s.looked or s.text)[m.start():m.end()], "references")


_AI = re.compile(r"maksliga? intelekt\w*|makslig\w* intelekt\w*|generativ\w* (?:mi|intelekt)\w*|\bmi (?:rik|sistem|izmant|tehnolog|"
                 r"satur|risinaj)\w*|\bartificial intelligence|generative ai|\bai[- ](?:tools?|generated|assist\w*|use|systems?)|"
                 r"\buse of ai\b|chatgpt|large language model|искусственн\w* интеллект\w*|нейросет\w*|\bии\b")


def _ai_use(s: Statement) -> Iterator[Found]:
    m = _AI.search(s.folded)
    if not m:
        return
    tell = re.search(r"norad\w*|atsau\w*|uzskait\w*|apraksta|raksturo\w*|atklaj\w*|disclos\w*|declar\w*|acknowledg\w*|"
                     r"stat(?:e|ed)|cit(?:e|ed|ing)|reference[ds]?|указ\w*|ссыла\w*|раскры\w*|сообщ\w*", s.folded)
    never = re.search(r"aizlieg\w*|nedrikst|neatlaut\w*|nav (?:atlaut|pielaujam)\w*|prohibit\w*|forbidden|must not|may not|"
                      r"not (?:be )?(?:allowed|permitted|used)|запрещ\w*|нельзя|не допуска\w*|не разреша\w*", s.folded)
    free = re.search(r"\bvar\b|atlaut|drikst|pielaujam\w*|\bmay\b|allowed|permitted|можно|допуска\w*|разреша\w*|может", s.folded)
    strong = _have_to(s.text) or any(pattern.search(s.folded) for _, pattern in _MODALS) or tell
    if strong:
        value = "disclose" if tell else "forbidden" if never else "allowed" if free else None
        yield Found("ai_use", m.start(), m.end(), IS, value, (s.looked or s.text)[m.start():m.end()], "whole",
                    ("several",) if sum(map(bool, (tell, never, free))) > 1 else ())


_SECTIONS = {name: _PART[name] for name in ("abstract", "questions", "literature", "methodology", "participants",
                                            "instruments", "results", "discussion", "limitations", "conclusions",
                                            "appendices")}


def _sections(s: Statement) -> Iterator[Found]:
    """A sentence with *must* about one part of the work. What a guide only
    advises there is read in the guide itself: a book of advice is no list."""
    if not any(strength == REQUIRED for _, strength in _marks(s, s.text)):
        return
    opening = s.folded[:70]
    for name, pattern in _SECTIONS.items():
        if m := pattern.search(opening):
            yield Found(name, m.start(), m.end(), IS, None, (s.looked or s.text)[m.start():m.end()], "whole")
            return


_FINDERS = (_fonts, _font_sizes, _line_spacing, _paragraph_spacing, _first_line, _alignment, _page_size, _orientation,
            _margins, _page_number, _decimals, _decimal_mark, _leading_zero, _p_notation, _minimum_sample, _table_title,
            _figure_title, _title_place_by_word, _numbering, _table_borders, _figure_colours, _correlation_table, _table_split,
            _references_in_text, _length, _length_in_words, _parts, _asked, _citation, _minimum_sources, _ai_use, _sections)
_PAGE_KINDS = frozenset(("margin_left", "margin_right", "margin_top", "margin_bottom", "first_line", "alignment",
                         "page_size", "orientation"))
_NOT_THE_WORK = re.compile(r"titullap|title page|cover page|титульн|slaid|slide|слайд|plakat|poster|плакат|bibliograf\w* aprakst")
# A sentence about these says nothing more by being about a part of the work too.
_WORK_LEVEL = frozenset(_SECTIONS)


# ---------------------------------------------------------------- proposals
def _words(statement: Statement, start: int, end: int) -> tuple[str, int, int]:
    """The sentence, or the part of a very long one round the value."""
    if len(statement.text) <= MOST_WORDS or statement.looked:
        return statement.text, statement.start, statement.end
    begin = max(0, min(start - 300, len(statement.text) - MOST_WORDS))
    begin = statement.text.rfind(" ", 0, begin) + 1 if begin else 0
    stop = min(len(statement.text), begin + MOST_WORDS)
    return statement.text[begin:stop], statement.start + begin, statement.start + stop


# "Level 1 headings: 16 pt; level 2 headings: 14 pt."
_LEVELS = re.compile(r"\blevels?\b|limen|pakap|уровн|headings? [1-4]\b|apaksnodal|подраздел|subheading|sub-heading|subsection")


def _own_words(folded: str, begin: int, start: int) -> bool:
    """Whether a comma parts the value from everything named before it:
    "headings 14 pt, line spacing 1.5"."""
    after = folded[begin:start].rfind(", ")
    return after >= 0 and not any(pattern.search(folded, begin + after, start) for _, pattern in _ABOUT)


def rules_in(statement: Statement, source: Source) -> list[Rule]:
    """What one sentence asks for, as far as the program can tell."""
    if statement.text.rstrip().endswith("?"):       # a question of a checklist
        return []
    found = [item for finder in _FINDERS for item in finder(statement)]
    if any(item.kind == "minimum_sample" for item in found):
        found = [item for item in found if item.kind != "sample_size"]
    if any(item.kind not in _WORK_LEVEL for item in found):
        found = [item for item in found if item.kind not in _WORK_LEVEL]
    rules, levels = [], bool(_LEVELS.search(statement.folded))
    for item in found:
        kind = KINDS[item.kind]
        begin = _clause(statement.folded, item.start, item.end)[0]
        place, said_so = (item.place, True) if item.place else _about(statement, item.start, begin)
        if item.kind == "line_spacing" and place in ("headings", "captions") and _own_words(
                statement.folded, begin, item.start):
            said_so = False
        if place == "other" or item.kind in _PAGE_KINDS and _NOT_THE_WORK.search(statement.folded[:item.start]):
            continue
        if place == "headings" and levels and kind.unit in ("pt", "lines", "mm") or \
                place == "headings" and levels and item.kind == "font":
            item, kind = Found("headings", item.start, item.end, place="headings"), KINDS["headings"]
            if any(rule.kind == "headings" for rule in rules):
                continue
        if place not in kind.places:
            if kind.places == ("text",) and place != "whole":
                continue                        # how a heading or a caption is aligned
            place = kind.places[0]
        value = checked_value(kind, item.relation, item.value)
        tone = _tone(statement, item.kind, item.start, item.end)
        if value is None and tone.strength == EXAMPLE and not _FOR_EXAMPLE.match(statement.folded) or \
                item.kind == "parts" and tone.strength in (OPTIONAL, UNCERTAIN, EXAMPLE):
            stated = max((strength for _, strength in _marks(statement, statement.text)), key=(
                UNCERTAIN, OPTIONAL, RECOMMENDED, REQUIRED).index, default=None) if item.kind != "parts" else None
            tone.strength = stated or REQUIRED
            tone.doubts = [] if stated else ["plain"]
        words, start, end = _words(statement, item.start, item.end)
        doubts = [*tone.doubts, *item.doubts, *(["ocr"] if statement.ocr else []),
                  *([] if said_so else ["scope"])]
        numbers = value if isinstance(value, list) else [value]
        if kind.most and any(isinstance(n, (int, float)) and not kind.least <= n <= kind.most for n in numbers):
            doubts.append("unusual")
        where = {"paragraph": statement.paragraph, "start": start, "end": end}
        if statement.page is not None:
            where["page"] = statement.page
        if statement.heading:
            where["heading"] = plain(statement.heading, 300)
        if statement.row is not None:
            where["row"] = statement.row
        rules.append(Rule(
            source=source.id, fingerprint=source.sha256, kind=item.kind, place=place,
            works=_works_at(statement, item.start) if item.kind in _WITH_A_LEAST or item.kind in (
                "parts", "questions") else [],
            relation=item.relation if value is not None else IS, value=value, said=plain(item.said, 300),
            strength=tone.strength, qualifiers=tone.qualifiers, conditions=tone.conditions,
            exceptions=tone.exceptions, words=plain(words), where=where, doubts=list(dict.fromkeys(doubts))))
    return rules


def _together(rules: list[Rule]) -> list[Rule]:
    """What a document says twice is one rule with two places, and so are
    several sentences about a thing without a value (what to say of the
    sample). Another value stays a rule of its own: the document contradicts
    itself."""
    order = (REQUIRED, RECOMMENDED, OPTIONAL, CONDITIONAL, UNCERTAIN, EXAMPLE)
    kept: list[Rule] = []
    seen: dict[tuple, Rule] = {}
    for rule in rules:
        key = (rule.kind, rule.place, tuple(rule.works), rule.relation, str(rule.value))
        first = seen.get(key)
        if first is None:
            seen[key] = rule
            kept.append(rule)
        elif order.index(rule.strength) < order.index(first.strength):
            rule.also = [{**first.where, "words": first.words}, *first.also]    # the stronger sentence leads
            kept[next(n for n, other in enumerate(kept) if other is first)] = seen[key] = rule
        else:
            first.also.append({**rule.where, "words": rule.words})
    # "Pages are numbered" says less than where the number stands.
    placed = {rule.kind for rule in kept if rule.kind == "page_number" and rule.value}
    return [rule for rule in kept if rule.kind not in placed or rule.value]


def _in_one_sentence(rules: list[Rule]) -> list[Rule]:
    """Two values for one thing in one sentence: each needs a look."""
    groups: dict[tuple, list[Rule]] = {}
    for rule in rules:
        groups.setdefault((rule.kind, rule.place, rule.where.get("page"), rule.where["start"]), []).append(rule)
    for group in groups.values():
        values = {str(rule.value) for rule in group if rule.value is not None}
        if len(values) > 1:
            for rule in group:
                rule.doubts = list(dict.fromkeys([*rule.doubts, "several"]))
    return rules


def propose(extracted, source: Source, cancel=None) -> list[Rule]:
    """The rules of a document, in its order, all of them *proposed*."""
    rules: list[Rule] = []
    for number, statement in enumerate(statements(extracted.segments, extracted.ocr_pages)):
        if cancel is not None and not number % 200 and cancel.is_set():
            from research_library import LibraryError

            raise LibraryError("cancelled")
        if len(statement.text) > 3:
            rules += rules_in(statement, source)
    return _together(_in_one_sentence(rules))


# ------------------------------------------------- what the document says of itself
_DATED = re.compile(r"(?:apstiprinat|approved|утвержден|versij|version|redakcij|edition|izdevum|издани|speka no|valid from|"
                    r"effective)\w*[^\n]{0,60}?(\d{1,2}[./]\d{1,2}[./](?:19|20)\d\d|(?:19|20)\d\d\.?\s?(?:gada?|г\.)?(?:\s\d{1,2}\.\s?\w+)?|"
                    r"\d{1,2}\s\w+\s(?:19|20)\d\d|(?:19|20)\d\d)")
_OF = re.compile(r"[^\n,.;:()]*\b(?:universitat|augstskol|akademij|koledz|universit|college|institute|institut|academy|"
                 r"университет|институт|академи|\bjournal\b|журнал)\w*[^\n,.;:()]*")


def about_itself(extracted) -> dict[str, dict]:
    """The title, the date and the institution as the document's first pages
    have them: proposals with their words, for the researcher to check."""
    found: dict[str, dict] = {}
    if title := plain(extracted.title, 300).strip():
        found["title"] = {"text": title, "words": title, "page": 1 if extracted.page_count else 0}
    for segment in extracted.segments[:3]:
        text = segment.text[:4_000]
        folded = fold(text)
        for name, pattern in (("dated", _DATED), ("institution", _OF)):
            if name not in found and (m := pattern.search(folded)):
                group = 1 if name == "dated" else 0
                said = " ".join(text[m.start(group):m.end(group)].split())
                if 3 < len(said) <= 120:
                    found[name] = {"text": said, "words": " ".join(text[m.start():m.end()].split())[:300],
                                   "page": segment.page or 0}
    return found
