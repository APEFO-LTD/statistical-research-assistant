"""How the numbers of a report are written: a decimal point or a decimal comma.

The analysis engine writes its numbers in one way in every language, APA's
for English: ``p = .013``, ``95% CI [0.87, 7.39]``. In Latvian and Russian a
number has a decimal comma and a zero before it: ``p = 0,013``. The guides of
Latvian universities ask for this (``docs/ACADEMIC_REQUIREMENTS.md``).

A report is made of the engine's finished texts and tables, so this module
rewrites the *notation* in them and nothing else:

* the decimal point becomes a comma, with a zero before it: ``.013`` →
  ``0,013``, ``-.16`` → ``-0,16``;
* in an interval or a pair of degrees of freedom the comma between the
  numbers becomes a semicolon as soon as one of them has decimals, and so it
  does between decimal numbers in a sentence: ``[0.87, 7.39]`` →
  ``[0,87; 7,39]``, ``F(2, 101.68)`` → ``F(2; 101,68)``; whole numbers stay
  as the guides write them: ``F(2, 152)``;
* the English thousands comma goes, because it would read as a decimal one:
  ``1,999`` → ``1999``, ``10,000`` → ``10 000`` (a no-break space).

No number is rounded, and none gains or loses a digit but the zero before the
comma. What only looks like a number is left alone: version numbers, dates,
web addresses, DOIs, and the researcher's own names (``dose 1.5 mg``), which
the caller passes as ``names``. The researcher's texts are never given to
this module.

A text is rewritten once: a second pass would take ``1,234`` for a thousand.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
import re
from typing import Iterable

POINT, COMMA = "point", "comma"
STYLES = (POINT, COMMA)
COMMA_LANGUAGES = ("lv", "ru")
NO_BREAK_SPACE = "\u00a0"

_NUMBER = (r"[-−+]?(?:(?:[1-9]\d{0,2}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(?:[eE][-−+]?\d+)?")
# Not inside a name (Q1.5), a version (1.14.1), a date (22.12.2026) or a file
# name (2.5.csv); the full stop of a sentence may follow.
_LEFT = r"(?<![\w.,])"
_RIGHT = r"(?!\w|[.,]\d|\.\w)"
_ITEM = rf"(?:{_NUMBER}%?|[-−+]?∞)"
_KEPT = (r"https?://\S+|www\.\S+|\bdoi:\s?\S+|\b10\.\d{4,9}/\S+"
         r"|\bStage \d+(?:\.\d+)*")          # a milestone the engine names in a heading
_DECIMAL = r"[-−+]?(?:[1-9]\d{0,2}(?:,\d{3})+|\d+)?\.\d+(?:[eE][-−+]?\d+)?%?"
_LIST = (rf"(?<=[\[(]){_ITEM}(?:, {_ITEM})+(?=[\])])"
         rf"|{_LEFT}{_DECIMAL}(?:, {_DECIMAL})+{_RIGHT}")
_TOKEN = re.compile(rf"(?P<kept>{_KEPT})|(?P<list>{_LIST})|(?P<number>{_LEFT}{_NUMBER}{_RIGHT})")
_WHOLE_LIST = re.compile(rf"{_ITEM}(?:, {_ITEM})+")
_ONE_NUMBER = re.compile(rf"{_NUMBER}%?")


def usual(language: str) -> str:
    """The notation a text in this language normally has."""
    return COMMA if language in COMMA_LANGUAGES else POINT


def _number(token: str) -> str:
    """One number of the engine with a decimal comma."""
    match = re.fullmatch(r"([-−+]?)([\d,]*)(?:\.(\d+))?((?:[eE][-−+]?\d+)?%?)", token)
    sign, whole, decimals, rest = match.groups()
    if "," in whole:
        whole = whole.replace(",", "")
        if len(whole) > 4:
            whole = f"{int(whole):,}".replace(",", NO_BREAK_SPACE)
    return sign + (whole or "0") + ("" if decimals is None else "," + decimals) + rest


def _list(token: str) -> str:
    items = token.split(", ")
    between = "; " if any("." in item for item in items) else ", "
    return between.join(item if "∞" in item else _number(item) for item in items)


def _rewritten(match: re.Match) -> str:
    if match.group("kept") is not None:
        return match.group()
    return _list(match.group()) if match.group("list") is not None else _number(match.group())


def _comma(text: str) -> str:
    """The notation of one text in which no name needs care."""
    if _WHOLE_LIST.fullmatch(text):            # a cell that holds only "1.80, 278.73"
        return _list(text)
    return _TOKEN.sub(_rewritten, text)


@dataclass(frozen=True)
class NumberStyle:
    """A notation, with the names it leaves alone. Call it with a text."""

    key: str = POINT
    names: tuple[str, ...] = ()

    @property
    def changes(self) -> bool:
        return self.key == COMMA

    def naming(self, *names) -> "NumberStyle":
        """The same notation; these names (or lists of names) are kept too."""
        return NumberStyle(self.key, tuple(dict.fromkeys((*self.names, *_flat(names)))))

    @cached_property
    def _kept_names(self) -> re.Pattern | None:
        # Only a name the rewriting would change needs care. A name that is
        # itself a number (a group labelled 1.5) is written like any other.
        names = [n for n in self.names if n and not _ONE_NUMBER.fullmatch(n) and _comma(n) != n]
        if not names:
            return None
        found = sorted(names, key=len, reverse=True)
        return re.compile("|".join(
            (r"(?<!\w)" if re.match(r"\w", name) else "")
            + r"\s+".join(map(re.escape, name.split()))          # a name wrapped over two lines
            + (r"(?!\w)" if re.search(r"\w$", name) else "") for name in found))

    def __call__(self, text):
        """``text`` in this notation (anything that is not a text comes back as it is)."""
        if not self.changes or not isinstance(text, str) or not text:
            return text
        names = self._kept_names
        if names is None:
            return _comma(text)
        parts, last = [], 0
        for match in names.finditer(text):
            parts += [_comma(text[last:match.start()]), match.group()]
            last = match.end()
        return "".join(parts) + _comma(text[last:])

    def all(self, texts: Iterable) -> tuple:
        return tuple(self(text) for text in texts)


PROGRAM = NumberStyle()                # as the engine writes: nothing is changed


def _flat(values) -> list[str]:
    out: list[str] = []
    for value in values:
        if isinstance(value, str):
            out.append(value)
        elif isinstance(value, dict):
            out += _flat(value.values())
        elif isinstance(value, (list, tuple, set, frozenset)):
            out += _flat(value)
    return out
