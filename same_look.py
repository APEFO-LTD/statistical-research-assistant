"""Labels that a reader cannot tell apart (docs D56B.2).

``A B`` and ``A  B`` are two answers to a program and one to a person. The
program keeps such answers apart: what somebody chose is found by the exact
text of the questionnaire and counted in a column of its own. But nobody could
choose between them, so a questionnaire is not published with such a pair
(``questionnaire_logic.problems``), and one that was published before is named
where it is used.

:func:`look` gives what is seen. Labels with different words, letters, case or
punctuation look different and are left alone: ``us`` and ``US``, ``10²`` and
``102``. Nothing is ever joined or corrected with this; it only compares.
"""

from __future__ import annotations

import re
from typing import NamedTuple
import unicodedata

# Signs that take no place and are not shown.
_HIDDEN = re.compile("[\u00ad\u034f\u061c\u180e\u200b\u200e\u200f\u202a-\u202e\u2060-\u206f\ufeff]")
# Joiners shape emoji and the letters of some scripts; elsewhere nothing is seen of them.
_JOINERS = re.compile("(?<![^\x00-\u05ff])[\u200c\u200d]+(?![^\x00-\u05ff])")
_SIGNS = str.maketrans({
    **dict.fromkeys("\u2010\u2011\u2012\u2013\u2014\u2015\u2212\ufe58\ufe63\uff0d", "-"),
    **dict.fromkeys("\u201c\u201d\u201e\u201f\u2033", '"'),
    **dict.fromkeys("\u2018\u2019\u201b\u02bc\u2032\u00b4`", "'"), "\u2026": "..."})
# Letters of Cyrillic and Greek with the shape of a Latin one.
_LETTERS = str.maketrans(dict(zip(
    "\u0410\u0412\u0415\u0405\u0406\u0408\u041a\u041c\u041d\u041e\u0420\u0421\u0422\u0423\u0425\u04ae"
    "\u0430\u0435\u043e\u0440\u0441\u0443\u0445\u0455\u0456\u0458\u04bb\u0501\u051b\u051d\u0475"
    "\u0391\u0392\u0395\u0396\u0397\u0399\u039a\u039c\u039d\u039f\u03a1\u03a4\u03a5\u03a7\u03bf\u03bd\u03f2\u03f3",
    "ABESIJKMHOPCTYXYaeopcyxsijhdqwv" "ABEZHIKMNOPTYXovcj", strict=True)))


def _spaces(text: str) -> str:
    return " ".join(text.split())


def _composed(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _hidden(text: str) -> str:
    return _JOINERS.sub("", _HIDDEN.sub("", text))


def _signs(text: str) -> str:
    return text.translate(_SIGNS)


def _letters(text: str) -> str:
    # An accented letter is looked at as its letter and the accent.
    return unicodedata.normalize("NFC", unicodedata.normalize("NFD", text).translate(_LETTERS))


# Why two labels look the same, in the order in which it is asked.
_WAYS = {"spaces": _spaces, "composed": _composed, "invisible": _hidden, "signs": _signs,
         "letters": _letters}
REASONS = (*_WAYS, "several", "same")


def look(text: str) -> str:
    """What a reader sees of ``text``, for comparison only."""
    return _spaces(_letters(_signs(_hidden(str(text)))))


def difference(one: str, other: str) -> str:
    """In what two labels differ that look the same: ``spaces``, ``composed``
    (how an accented letter is stored), ``invisible`` signs, ``signs`` (the
    form of a dash, a quotation mark, dots), ``letters`` (of another alphabet),
    ``several`` of them, or nothing: ``same``."""
    if one == other:
        return "same"
    return next((name for name, way in _WAYS.items() if way(one).strip() == way(other).strip()), "several")


def alike(labels, *, same: bool = False) -> list[tuple[int, int]]:
    """The places of labels that look like an earlier one, with the place of
    that one. ``same``: the same text twice counts as well."""
    first: dict[str, int] = {}
    found = []
    labels = [str(label) for label in labels]
    for place, label in enumerate(labels):
        seen = first.setdefault(look(label), place)
        if seen != place and (same or label != labels[seen]):
            found.append((seen, place))
    return found


class Printed(str):
    """A printed answer with its spaces in order; ``written``: as the source has it."""

    written: str

    def __new__(cls, text: str, written: str | None = None):
        made = super().__new__(cls, text)
        made.written = text if written is None else written
        return made


def from_print(answers) -> tuple[list[str], list[str]]:
    """(the answers of a printed question, those that are printed twice).
    Their spaces are in order, as :class:`Printed` has them, but not where two
    answers would become one by it: those stay as they are printed, and the
    check before publishing names them."""
    forms: dict[str, list[str]] = {}
    for answer in answers:
        forms.setdefault(str(answer), []).append(getattr(answer, "written", str(answer)))
    found = [getattr(answer, "written", str(answer)) if len(set(forms[str(answer)])) > 1 else str(answer)
             for answer in answers]
    return list(dict.fromkeys(found)), [x for x in dict.fromkeys(found) if found.count(x) > 1]


def told_apart(labels) -> list[str]:
    """The labels for a table or a figure. Those that look the same, or differ
    in capitals only, get the number of the answer: ``A B [1]``, ``A  B [2]``."""
    labels = [str(label) for label in labels]
    keys = [look(label).casefold() for label in labels]
    return [f"{label} [{number}]" if keys.count(key) > 1 else label
            for number, (label, key) in enumerate(zip(labels, keys), 1)]


class Pair(NamedTuple):
    """Two labels of one question that look the same."""

    index: int                  # the question
    part: str                   # "options", or "labels" of the codes and reasons of a scale
    first: int | str            # the number of the answer, or the code
    second: int | str
    texts: tuple[str, str]
    reason: str


def in_questions(questions) -> list[Pair]:
    """Every such pair of a questionnaire. The reasons for no answer (*do not
    know*) stand under the labels of the scale, so they are compared too."""
    found = []
    for index, q in enumerate(questions):
        options = [str(x).strip() for x in q.get("options") or ()]
        found += [Pair(index, "options", a + 1, b + 1, (options[a], options[b]),
                       difference(options[a], options[b])) for a, b in alike(options)]
        marks = {**(q.get("value_labels") or {}), **(q.get("missing_options") or {})}
        # Two equal labels of one kind are another problem, with words of its own.
        shown = [(code, str(label).strip()) for code, label in marks.items() if str(label).strip()]
        for a, b in alike([label for _, label in shown], same=True):
            (one, first), (other, second) = shown[a], shown[b]
            own = [set(q.get(name) or {}) for name in ("value_labels", "missing_options")]
            if first == second and any({one, other} <= group for group in own):
                continue
            found.append(Pair(index, "labels", one, other, (first, second), difference(first, second)))
    return found


__all__ = ["Pair", "Printed", "REASONS", "alike", "difference", "from_print", "in_questions", "look",
           "told_apart"]
