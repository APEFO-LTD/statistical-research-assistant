"""The heading of a form, and the title of a document (docs D52).

An English heading is told by its capitals ("General Information"). A Latvian
or a Russian one has a single capital letter, as every sentence has
("Vispārīga informācija", "Общие сведения"). It is told by where it stands,
right above the items, and by what it does not have: a full stop, a number, a
blank to fill in, a verb that says what to do.

A heading only names a form. Nothing about the items depends on it, and
without one the form has the name of its file.
"""

from __future__ import annotations

from itertools import islice
import re
from typing import Callable, Iterable, Sequence

from form_parts import AsideLine, PartHeading

LONGEST = 75
NEAR = 6                    # lines above the first item that are looked at
_BEGINNING = 12             # lines of the document that can have its title

_LETTER = re.compile(r"[^\W\d_]")
# The first row of a table: "№ Утверждение Никогда", "Nr. Apgalvojums".
_COLUMN = (r"утверждени[ея]|вопросы?|apgalvojum[si]|jautājum[si]|statements?|items?|"
           r"questions?")
_COLUMN_HEAD = re.compile(
    rf"^\W*(?i:№|#|(?:nr|no|n)\s*\.|nr\s|n\.?\s*p\.?\s*k\b|no\s+(?:{_COLUMN})\b)"
    rf"|^\W*(?i:{_COLUMN})\s+[A-ZĀ-ŽА-ЯЁ]")
# "Отметьте …", "Izvēlieties …", "Choose …" say what to do and name nothing.
_TELLS = re.compile(
    r"\b\w{2,}(?:йте|ите|ьте)(?:сь)?\b|\b\w{2,}(?:iet|ieties)\b|\b(?:lūdzu|пожалуйста|please)\b"
    r"|^\W*(?:answer|assess|check|choose|circle|complete|fill|give|indicate|mark|put|rate|read|"
    r"say|select|tick|try|use|write)\b", re.I)
# "Atbilžu varianti", "Response scale", "Инструкция": about the answers.
_ABOUT_ANSWERS = re.compile(
    r"\b(?:atbilžu|atbildes|ответ\w*|answers?|response)\b|instruk|инструкц|instruct|directions",
    re.I)
_INSTITUTION = re.compile(
    r"universit|augstskol|akadēmij|koledž|fakult|institūt|katedr|университет|академи|институт|"
    r"факультет|кафедр|колледж|academy|college|faculty|institute|department|school", re.I)
# One word is a heading when it names a questionnaire or its usual parts; else
# it is mostly a word of a table, such as "Strongly" over "agree".
_ONE_WORD = re.compile(
    r"anket|aptauj|jautāj|demogr|skala|test|инструмент|анкет|опрос|демогр|шкал|тест|"
    r"questionnaire|survey|inventory|scale|demographics", re.I)
# "Aptauja par …", "Опрос о …": the whole document, and not a part of it.
_WHOLE = re.compile(r"\banket|aptauj|pētījum|\bанкет|\bопрос|исследован|questionnaire|survey", re.I)
# "Jūsu atpūta:" names a part. "Jūsu dzimums:" waits for an answer, and
# "Vērtējuma skala:" is about the answers.
_NO_PART = re.compile(
    r"vecum|dzimum|vārd|datum|\bgrup|\bkurs|возраст|\bпол\b|\bимя\b|фамили|\bдата\b|\bгрупп|\bкурс|"
    r"\bage\b|gender|\bsex\b|\bname|\bdate\b|\bgroup|"
    r"skal|vērtēj|piezīm|paskaidr|apzīmēj|шкал|оцен|примечан|пояснен|обозначен|"
    r"scale|rating|\bnotes?\b|\blegend|\bkey\b", re.I)
_ENDS = (".", "?", "!", ":", ",", ";", "…")
_CELLS = re.compile(r"(?:\s\d{1,2}){2,}\s*$")          # of a row that has no number
_GOES_ON = re.compile(r"^\W*[^\W\d_]")                # "2. daļa" begins with a number
_FINISHED = re.compile(r"[.?!:;…)»”\"]\s*$")


def _is_institution(line: str) -> bool:
    """"Latvijas Universitāte", and not "University Stress Scale"."""
    return _INSTITUTION.search(line) is not None and _ONE_WORD.search(line) is None


def is_column_head(line: str) -> bool:
    """The first row of a table: the names of its columns."""
    return _COLUMN_HEAD.match(line) is not None


def is_plain_heading(line: str, above: str = "", below: str = "") -> bool:
    """A heading that is written as a sentence: "Vispārīga informācija".
    ``above``: the line before it, which it may be the end of; ``below``: the
    line after it, which it may go on in."""
    text = " ".join(str(line).split())
    first, next_one = _LETTER.search(text), _GOES_ON.match(str(below))
    return (4 < len(text) <= LONGEST and len(text.split()) <= 10
            and (len(text.split()) > 1 or _ONE_WORD.search(text) is not None)
            and first is not None and first.group().isupper()
            and not (next_one is not None and next_one.group()[-1].islower())
            and not text.endswith(_ENDS) and not re.match(r"^\W*\d", text)
            and not re.search(r"[=_|□☐◯○●\[\]]|\.{3}|\s\d\)\s", text) and not _CELLS.search(text)
            and not is_column_head(text) and not _TELLS.search(text)
            and not _ABOUT_ANSWERS.search(text) and not _is_institution(text)
            and not (len(above) > 60 and not _FINISHED.search(above)))


def _is_heading_with_colon(line: str, above: str, below: str) -> bool:
    text = _same(line)
    return (text.endswith(":") and 1 < len(text.split()) <= 8 and not re.search(r"\d", text)
            and not _NO_PART.search(text) and is_plain_heading(text.rstrip(" :"), above, below))


def _same(line: str) -> str:
    return " ".join(str(line).split())


def heading_above(lines: Sequence[str], is_title: Callable[[str], bool], *,
                  nearest: bool = False, table: int | None = None, title: str = "") -> str:
    """The heading among the last lines before the first item, or "". One that
    is certainly a title (``is_title``) comes first; ``nearest``: the one that
    stands closest to the items, because the document has several forms, each
    under its own heading, and its ``title``, when it names a questionnaire,
    is that of the first form only when this has none. ``table``: how many of the lines stand above the head of
    the table; what stands under it names some of the rows only. The steps of
    an instruction may stand between the heading and the items."""
    near = [(line, i, lines[i - 1] if i else "", "".join(lines[i + 1:i + 2]))
            for i, line in enumerate(lines) if not isinstance(line, AsideLine)][-NEAR:][::-1]
    certain = [isinstance(line, PartHeading) or is_title(line) and not _is_institution(line)
               for line, *_ in near]
    plain = [(table is None or i < table) and is_plain_heading(line, above, below)
             for line, i, above, below in near]
    ways, colon = [certain, plain], [False]
    if nearest:
        either = [a or b for a, b in zip(certain, plain)]
        whole = title if _WHOLE.search(title) else ""
        own = [x and _same(line) != whole for x, (line, *_) in zip(either, near)]
        colon = [_is_heading_with_colon(line, above, below) for line, _, above, below in near]
        ways = [own, colon, either]
    for found in ways:
        if any(found):
            heading = str(near[found.index(True)][0])
            return (_same(heading).rstrip(" :") if found is colon else heading)[:LONGEST]
    return ""


def document_title(lines: Iterable[str], is_title: Callable[[str], bool],
                   is_item: Callable[[str], bool]) -> str:
    """The title at the beginning of a document, or "". The name of a
    university stands often above it."""
    lines, above = list(islice(lines, _BEGINNING + 1)), ""
    for line, below in zip(lines, [*lines[1:], ""]):
        if isinstance(line, PartHeading) or is_item(line):
            return ""
        if is_title(line) and not _is_institution(line) or is_plain_heading(line, above, below):
            return _same(line)[:LONGEST]
        above = str(line)
    return ""


def title_of_the_whole(title: str, lines: Iterable[str], is_item: Callable[[str], bool],
                       first: str, others: Sequence[str]) -> str:
    """``title``, or "" when it is only the heading of the ``first`` one of
    several forms. A document can begin with "About you". The line is the
    title when it alone names a questionnaire, and none of the headings of the
    ``others`` does, or when an introduction stands between it and the items."""
    if first != title or _WHOLE.search(title) and not any(map(_WHOLE.search, others)):
        return title
    between = None
    for line in islice(lines, _BEGINNING + 1):
        if between is None:
            between = 0 if _same(line)[:LONGEST] == title else None
        elif is_item(line):
            break
        else:
            between += 1
    return title if between is not None and between > 1 else ""
