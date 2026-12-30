"""As little as needed (docs D56C, section 7): questions that ask for what
names a person, and combinations of answers that few people share.

**Both are helps and no guarantees.** The first looks for known words in
English, Latvian and Russian; a question that asks for a name in other words is
not found. The second counts the questions that the researcher chooses; what
else is known about people is not looked at. Neither makes data anonymous, and
neither forbids anything.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re

FEWEST = 5                              # the usual size of a group; a setting, and no limit of a law
BACKGROUND = {"single_choice", "yes_no", "number", "date", "short_text", "likert5", "likert7", "rating_scale"}

# What a question can ask for -> how it is asked. Found in the words of the
# question; qleast.<what> says why, qleast.<what>.instead what is enough.
_WORDS = {
    "code": r"\b(personal|national|social security|identity|passport|student)\s+(identity\s+|identification\s+|id\s+)?(code|number|id)\b|\bstudent id\b"
            r"|\bpersonas\s+kod|\bpases\s+numur|\bapliecības\s+numur|\bперсональн\w+\s+код|\bномер\w*\s+(паспорта|студенческ)|\bснилс\b|\bиин\b",
    "contact": r"\be-?mail\s+address|\b(your|contact)\s+e-?mail|\b(tele)?phone\s+number|\bmobile\s+number|\b(home|postal|street|your)\s+address"
               r"|\be-?pasta?\s+adres|\bjūsu\s+e-?past|\b(tālruņa|telefona|mobilā)\w*\s+(tālruņa\s+)?numur|\b(dzīvesvietas|mājas|pasta|jūsu)\s+adres"
               r"|\bадрес\w*\s+(электронной|проживания)|\b(электронн\w+|домашн\w+|почтов\w+|ваш\w*)\s+(почтов\w+\s+)?адрес|\b(ваш\w*|укажите)\s+e-?mail|\bномер\w*\s+(\w+\s+)?телефон",
    "name": r"\b(your|full|first|last|family|middle|maiden)\s+names?\b|\bsurname|\buzvārd|\b(jūsu|savu|pilnu|tavu)\s+vārd|\bvārds?,?\s+(un\s+)?uzvārd"
            r"|\bфамили|\b(ваше|своё|свое|полное)\s+имя|\bимя\s*(,|и)\s*(отчество|фамили)|\bф\.?\s?и\.?\s?о\b",
    "birth": r"\bdate\s+of\s+birth|\bbirth\s?da(y|te)|\bwhen\s+were\s+you\s+born|\bdzimšanas\s+(datum|dien)|\bkad\s+(jūs\s+|tu\s+)?(esat|esi)\s+dzim"
             r"|\bdzimšanas\s+(laik|gad)|\bдат\w+\s+рождения|\bдень\s+рождения|\bкогда\s+вы\s+родились",
    "age": r"\bhow\s+old\s+are\s+you|\byour\s+age\b|\bage\s+in\s+years|^\s*age\b|\bcik\s+(jums|tev)\s+(ir\s+)?gadu|\b(jūsu|tavs)\s+vecum|^\s*vecums\b"
           r"|\bсколько\s+вам\s+лет|\bваш\s+возраст|^\s*возраст\b",
    "place": r"\bwhere\s+do\s+you\s+(live|work|study)|\b(town|city|village|street|postcode|zip\s+code)\b|\bplace\s+of\s+(residence|work)|\b(name\s+of\s+)?your\s+(school|employer)\b"
             r"|\bkur\s+(jūs\s+|tu\s+)?(dzīvo|strādā|mācā)|\bdzīvesviet|\bdarbaviet|\bkur[āa]\s+(pilsēt|skol|novad|iel)|\bpasta\s+indeks"
             r"|\bгде\s+вы\s+(живёте|живете|работаете|учитесь)|\bместо\s+(жительства|работы|учёбы|учебы)|\bв\s+как(ом|ой)\s+(город|школ|сел|улиц)|\bпочтов\w+\s+индекс",
}
_FOUND = {what: re.compile(words, re.IGNORECASE) for what, words in _WORDS.items()}
_AGE_KINDS, _EXACT = {"number", "short_text"}, {"date"}


@dataclass(frozen=True)
class Asks:
    """The question at ``index`` asks for ``what`` (qleast.<what>)."""

    index: int
    what: str


def asks_for(questions) -> list[Asks]:
    """The questions that ask for something that names a person, or nearly."""
    found = []
    for index, question in enumerate(questions):
        kind, prompt = question.get("kind"), str(question.get("prompt") or "")
        what = next((name for name, words in _FOUND.items() if words.search(prompt)), "")
        if kind == "consent":
            continue
        if what == "birth" and kind in ("single_choice", "yes_no") or what == "age" and kind not in _AGE_KINDS:
            what = ""                                   # in groups already
        if what == "place" and kind in ("single_choice", "yes_no", "multiple_choice"):
            what = ""                                   # a list that the researcher chose
        if not what and kind in ("long_text", "short_text"):
            what = "open"
        if what:
            found.append(Asks(index, what))
    return found


# ------------------------------------------------------------ small groups
@dataclass(frozen=True)
class Small:
    """``people`` of ``of`` stand in groups of fewer than ``least``,
    ``alone`` are the only ones with their combination. ``without``: {question:
    people in small groups when it is left out}."""

    of: int
    least: int
    people: int
    alone: int
    groups: int
    smallest: tuple[tuple[tuple[str, ...], int], ...] = ()
    without: tuple[tuple[str, int], ...] = ()


def small_groups(rows: list[dict], names: list[str], least: int = FEWEST) -> Small:
    """How many people share each combination of answers to these questions.
    No answer is an answer here: who did not say it can stand out by that."""
    def counted(chosen):
        return Counter(tuple(_said(row.get(name)) for name in chosen) for row in rows)

    def few(groups):
        return sum(count for count in groups.values() if count < least)

    groups = counted(names)
    low = sorted((one for one in groups.items() if one[1] < least), key=lambda one: (one[1], one[0]))
    return Small(len(rows), least, few(groups), sum(count == 1 for count in groups.values()), len(low), tuple(low[:5]),
                 tuple((name, few(counted([one for one in names if one != name]))) for name in names) if len(names) > 1 else ())


def _said(value) -> str:
    if value is None or isinstance(value, float) and value != value:
        return "—"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


__all__ = ["Asks", "BACKGROUND", "FEWEST", "Small", "asks_for", "small_groups"]
