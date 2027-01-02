"""The engine's finished texts in the language of a report (docs D35).

The analysis engine writes its results in English, and a project keeps them
so: the saved text of a result is compared word for word when a project is
opened again, and nothing here changes it. A report in Latvian or Russian
says the same in its own language. Each sentence, table head and label of the
engine is recognised by its template in :mod:`result_phrases`::

    "Complete pairs: {n:n}/{total:n}."  →  "Pilnie pāri: {n}/{total}."

What stands in the template's fields goes over as it is: the numbers, digit
by digit, and the researcher's names of variables and groups. So a result
says the same thing in every language, and a sentence that is not recognised
stays in English as a whole; it is never translated in part or guessed at.

A few analyses write their report in the language the program had when they
ran (:mod:`process_text`, :mod:`batch_correlation`, :mod:`batch_groups`).
Those texts are recognised in all three languages, so a report in English of
results calculated in a Latvian interface is in English too.

:class:`Wording` also applies the report's notation of numbers
(:mod:`number_style`, D34): it is used wherever a ``NumberStyle`` is.
"""

from __future__ import annotations

from functools import lru_cache
import re
from typing import Iterable, NamedTuple

from number_style import PROGRAM, NumberStyle

LANGUAGES = ("en", "lv", "ru")

_NUMBER = r"[-−+]?(?:\d[\d,]*(?:\.\d+)?|\.\d+)(?:[eE][-−+]?\d+)?%?"
# What a field can hold. A field without a kind holds a name (or a list of
# names); a field whose kind is a list of words in ``result_phrases.WORDS``
# holds one of them. ``t`` holds a text with a translation of its own, ``s``
# several of them with semicolons, ``own`` the researcher's own words, ``terms``
# and ``plus`` the terms of a model, and ``k`` a name that must be one the
# report knows.
KINDS = {
    "n": rf"(?:{_NUMBER}|[-−+]?(?:nan|inf|∞)|N/A|—)",
    "l": rf"{_NUMBER}(?:, {_NUMBER})*",
    "v": rf"(?:[<>≤≥] )?(?:{_NUMBER}|N/A|—)",
    "p": rf"p [<=>≤≥] {_NUMBER}",
    "pv": rf"[<=>≤≥] {_NUMBER}",              # a p value after its name: "p (Holm)" "= .082"
    "t": r"[^\n]+?", "s": r"[^\n]+?", "own": r"[^\n]+?",
}
# Lists of names the report knows ({0}), as a chart describes them.
_NAMED = r"{0}(?: and (?:{0}|\d+ more))?"
LISTS = {
    "names": _NAMED,
    "sizes": rf"{{0}} \(n = \d+\)(?:, {{0}} \(n = \d+\))*|{_NAMED} \(n = \d+ each\)",
    "parts": r"{0} \d+ of \d+(?:, {0} \d+ of \d+)*",
    "pairs": r"{0} and {0}(?:; {0} and {0})*(?:; and \d+ more pairs)?",
}
_NEVER = r"(?!)"
# A name the report does not know: it does not run into the next sentence.
_ANY = r"(?![.!?]\s)[^\n|]"
_NAME = rf"(?:{_ANY})+?"
_TERMS = {"terms": ", ", "plus": " + "}         # what stands between them
_FIELD = re.compile(r"\{(\w+)(?::(\w+))?\}")
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_BULLET = re.compile(r"\s*(?:[•–-]\s+)?")
_LETTER = r"[A-Za-zÀ-žА-яЁё]"              # not the Greek ones: a symbol is no word
_LETTERS = re.compile(_LETTER)
_WORD = re.compile(_LETTER + "{2,}")
_ALONE = re.compile(KINDS["v"])
_TWO_SIGNS = re.compile(r" = ([<>≤≥]) ")
_ENGLISH = re.compile(r"\b(?:the|an?|is|are|was|were|be|not|of|to|for|and|or|with|by|from|in|on|at|as"
                      r"|between|each|this|that|these|which|than|its?|per|can|may|must"
                      r"|across|against|within)\b", re.I)


class _Template:
    """One sentence of the engine with its fields, and what it becomes."""

    def __init__(self, source: str, target: str, words: dict[str, dict[str, str]]):
        self.source, self.target, self.words = source, target, words
        self.parts: list[str | tuple[str, str]] = []
        last = 0
        for field in _FIELD.finditer(source):
            if field.start() > last:
                self.parts.append(source[last:field.start()])
            self.parts.append((field.group(1), field.group(2) or ""))
            last = field.end()
        if last < len(source):
            self.parts.append(source[last:])
        literals = [part for part in self.parts if isinstance(part, str)]
        self.start = self.parts[0] if isinstance(self.parts[0], str) else ""
        self.literal = max(literals, key=len, default="")
        self.weight = sum(map(len, literals))
        self.kinds = {part[0]: part[1] for part in self.parts if not isinstance(part, str)}
        self.named = any(kind in ("", "k", *LISTS) for kind in self.kinds.values())
        # A name in quotes, such as the title of a questionnaire, may be any text.
        self.free = [field for field, kind in self.kinds.items()
                     if not kind and f"“{{{field}}}”" not in source]
        self._compiled: dict[str, re.Pattern] = {}

    def _pattern(self, name: str) -> re.Pattern:
        """The template as an expression in which a name looks like ``name``."""
        found = self._compiled.get(name)
        if found is None:
            if len(self._compiled) > 8:         # the names of reports written before
                self._compiled.clear()
            seen, text = set(), []
            for part in self.parts:
                if isinstance(part, str):
                    text.append(re.escape(part))
                    continue
                field, kind = part
                if field in seen:
                    text.append(f"(?P={field})")
                    continue
                seen.add(field)
                if kind == "k" or kind in LISTS:
                    inner = _NEVER if name.startswith(_NAME[:-1]) else \
                        name if kind == "k" else LISTS[kind].replace("{0}", f"(?:{name})")
                elif kind in _TERMS:
                    known = "" if name.startswith(_NAME[:-1]) else name + "|"
                    inner = rf"(?>{known}{_ANY})+?"
                elif kind in KINDS:
                    inner = KINDS[kind]
                elif kind:
                    inner = "|".join(sorted(map(re.escape, self.words[kind]), key=len, reverse=True))
                else:
                    inner = name
                text.append(f"(?P<{field}>{inner})")
            found = self._compiled[name] = re.compile("".join(text))
        return found

    def fields(self, text: str, known: str) -> dict[str, str] | None:
        """What ``text`` holds in the fields, or None if it is not this
        sentence. Names the report knows come first. Without them the text
        must read in one way only: with a name like ``Food and drink`` in
        ``{x} and {y}`` the sentence is left alone, and so it is when a "name"
        holds words of the engine: "Mean change: 1.09" is not the mean of a
        variable called "change: 1.09"."""
        if self.named and known:
            match = self._pattern(known).fullmatch(text)
            if match:
                return match.groupdict()
        match = self._pattern(_NAME).fullmatch(text)
        if match is None:
            return None
        found = match.groupdict()
        if self.named:
            other = self._pattern(_NAME[:-1]).fullmatch(text)      # the longest names
            if other is None or other.groupdict() != found:
                return None
            if any(_of_the_engine(_without(known, found[field])) for field in self.free):
                return None
        return found


@lru_cache(maxsize=None)
def _vocabulary() -> frozenset[str]:
    """The words of the engine: those of the table, names of methods aside."""
    import result_phrases as phrases

    texts = [*phrases.sentences(), *phrases.CELLS, *phrases.STATUS]
    return frozenset(word.lower() for text in texts
                     for word in _WORD.findall(_FIELD.sub(" ", text))) - \
        frozenset(map(str.lower, phrases.SYMBOLS))


def _of_the_engine(name: str) -> bool:
    """Whether what stands where a name should be is more of the engine's text."""
    return bool(_ENGLISH.search(name)) or \
        not _vocabulary().isdisjoint(map(str.lower, _WORD.findall(name)))


def _without(known: str, text: str) -> str:
    """``text`` without the names the report knows."""
    return re.sub(rf"(?<!\w)(?:{known})(?!\w)", " ", text) if known else text


class _Catalogue(NamedTuple):
    exact: dict[str, str]                      # texts without fields
    starts: dict[str, tuple[_Template, ...]]   # by their first letters
    others: tuple[_Template, ...]              # that begin with a field


_START = 4


def _catalogue(pairs: Iterable[tuple[str, str]], words: dict) -> _Catalogue:
    exact, starts, others = {}, {}, []
    for source, target in pairs:
        if not _FIELD.search(source):
            exact.setdefault(source, target)
            continue
        template = _Template(source, target, words)
        if len(template.start) >= _START:
            starts.setdefault(template.start[:_START], []).append(template)
        else:
            others.append(template)
    heavy = lambda items: tuple(sorted(items, key=lambda t: -t.weight))  # noqa: E731
    return _Catalogue(exact, {key: heavy(items) for key, items in starts.items()}, heavy(others))


class _Language(NamedTuple):
    sentences: _Catalogue                      # report lines, warnings, titles, labels
    cells: _Catalogue                          # what a cell of a table can hold
    columns: dict[str, dict[str, str]]         # words of the engine in one column
    status: dict[str, str]                     # why a cell holds no number


@lru_cache(maxsize=None)
def _language(language: str) -> _Language:
    """The catalogue of one language, made when a report first needs it."""
    import result_phrases as phrases

    index = LANGUAGES.index(language)
    words = {kind: {row[source]: row[index] for row in rows for source in range(3)}
             for kind, rows in phrases.words().items()}

    def pairs(english, everywhere):
        """English → this language, and from every language what the engine
        itself writes in all three (``everywhere``: how it writes a text and
        how a report does, each in the three languages)."""
        if index:
            for source, translations in english.items():
                yield source, translations[index - 1]
        for written, wanted in everywhere:
            for source in written:
                yield source, wanted[index]

    return _Language(
        _catalogue(pairs(phrases.sentences(), phrases.engine_sentences()), words),
        _catalogue(pairs(phrases.CELLS, phrases.engine_cells()), words),
        {column: {word: texts[index] for word, texts in rows.items()}
         for column, rows in phrases.columns().items()},
        {word: (word, *translations)[index] for word, translations in phrases.STATUS.items()})


@lru_cache(maxsize=None)
def _joints(language: str) -> tuple[str, tuple[str, ...]]:
    """What can stand between the names of a list, as an expression with the
    groups j0, j1, …, and what each becomes."""
    from result_phrases import JOINTS

    index = LANGUAGES.index(language)
    joints = (re.escape(text).replace(r"\{n\}", r"\d+").replace(r"\{m\}", r"\d+")
              for text in JOINTS)
    return ("|".join(f"(?P<j{place}>{joint})" for place, joint in enumerate(joints)),
            tuple((text, *texts)[index] for text, texts in JOINTS.items()))


class Wording:
    """The words and the notation of one report. Call it with a finished text
    of the engine; ``names`` are the researcher's and stay as they are."""

    def __init__(self, language: str = "en", numbers: NumberStyle = PROGRAM,
                 unknown: dict[str, None] | None = None):
        self.language = language if language in LANGUAGES else "en"
        self.numbers = numbers
        # Sentences of the engine that have no translation, in reading order.
        self.unknown: dict[str, None] = {} if unknown is None else unknown
        self.names = frozenset(name for name in numbers.names if name)
        found = sorted(self.names, key=len, reverse=True)
        one = "|".join(map(re.escape, found))
        self._known = rf"(?:{one})(?:(?:, | × )(?:{one}))*" if found else ""
        # What was written before: (text, heads that hold after it, what of it
        # has no translation).
        self._lines: dict[tuple[str, tuple[str, ...]], tuple[str, tuple[str, ...], tuple]] = {}
        self._texts: dict[str, tuple[str, tuple]] = {}
        self._now: list[str] = []

    # A Wording can be given wherever a NumberStyle is (figures, charts).
    @property
    def changes(self) -> bool:
        return self.language != "en" or self.numbers.changes

    @property
    def key(self) -> str:
        return f"{self.language} {self.numbers.key}"

    def naming(self, *names) -> "Wording":
        return Wording(self.language, self.numbers.naming(*names), self.unknown)

    def afresh(self) -> "Wording":
        """The same wording for the next report: it remembers what it has
        written, but counts anew what has no translation."""
        other = Wording(self.language, self.numbers)
        other._lines, other._texts = self._lines, self._texts
        return other

    def __call__(self, text):
        """``text`` in the language and the notation of the report."""
        if not isinstance(text, str) or not text:
            return text
        if text in self.names:
            return self.numbers(text)           # a group labelled 1.5 is a number like any other
        found = self._texts.get(text)
        if found is None:
            lines, heads, unknown = [], (), []
            for line in text.split("\n"):
                line, heads, left = self._line(line, heads)
                lines.append(line)
                unknown += left
            found = self._texts[text] = (self.numbers("\n".join(lines)), tuple(unknown))
        self.unknown.update(dict.fromkeys(found[1]))
        return found[0]

    def sentence(self, text: str) -> str | None:
        """``text``, one sentence or several, when all of it is recognised
        (or there is nothing to translate in it), else None."""
        found = self._text(text)
        if found is None and self._nothing_to_translate(text):
            found = text
        return None if found is None else self.numbers(found)

    def cell(self, text: str) -> str:
        """The value of an estimate: a number, or why there is none."""
        return self.numbers(self._cell(text, status=True))

    def all(self, texts: Iterable) -> tuple:
        return tuple(self(text) for text in texts)

    def table(self, title: str, columns: Iterable, rows: Iterable) -> tuple[str, tuple, tuple]:
        """A table of the engine: its title, heads and cells."""
        columns, self._now = tuple(map(str, columns)), []
        heads = tuple(self.numbers(self._head(column)) for column in columns)
        self.unknown.update(dict.fromkeys(self._now))
        return (self(title), heads,
                tuple(tuple(self.numbers(cell) for cell in self._row(tuple(map(str, row)), columns))
                      for row in rows))

    # ------------------------------------------------------------ one line
    def _line(self, line: str, heads: tuple[str, ...]) -> tuple[str, tuple[str, ...], tuple]:
        key = (line, heads)
        found = self._lines.get(key)
        if found is None:
            self._now = []
            found = self._lines[key] = (*self._written(line, heads), tuple(self._now))
        return found

    def _written(self, line: str, heads: tuple[str, ...]) -> tuple[str, tuple[str, ...]]:
        """The line, and the table heads that hold for the lines after it."""
        if not _LETTERS.search(line):
            return self._quoted(line), heads if line.strip() else ()
        mark = _BULLET.match(line).group()
        body = line[len(mark):].rstrip()
        tail = line[len(mark) + len(body):]
        if body in self.names:
            return line, heads
        whole = self._text(body)
        if whole is not None:
            return mark + whole + tail, heads
        for separator in ("\t", " | "):
            if separator in body:
                parts = tuple(body.split(separator))
                if self._is_head(parts):
                    return mark + separator.join(map(self._head, parts)) + tail, parts
                columns = heads if len(heads) == len(parts) else ()
                return mark + separator.join(self._row(parts, columns)) + tail, heads
        return mark + self._sentences(body) + tail, heads

    def _is_head(self, parts: tuple[str, ...]) -> bool:
        """Whether a row with separators is the head of a table: no number
        stands alone in it, and every word is a head or a name."""
        if any(_ALONE.fullmatch(part) for part in parts):
            return False
        catalogue = self._sentence_catalogue()
        known = [part not in self.names and self._one(part, catalogue) is not None
                 for part in parts]
        return any(known) and all(found or part in self.names or same_everywhere(part)
                                  for found, part in zip(known, parts))

    def _head(self, text: str) -> str:
        if text in self.names:
            return text
        found = self._text(text)
        return self._left(text) if found is None else found

    def _row(self, cells: tuple[str, ...], columns: tuple[str, ...]) -> list[str]:
        """The cells of one row under their heads (``()``: heads not known).
        The first column holds what the row is about, often an answer of the
        researcher's data: "Not applicable" there is not the engine's."""
        heads = (*columns, *[""] * len(cells))
        return [self._cell(cell, head, status=bool(head) and place > 0)
                for place, (cell, head) in enumerate(zip(cells, heads))]

    def _cell(self, text: str, column: str = "", *, status: bool = False) -> str:
        """A cell: the engine's words in it, never the researcher's."""
        if not _LETTERS.search(text):
            return self._quoted(text)
        language = _language(self.language)
        words = language.columns.get(column)
        if status and text in language.status:
            return language.status[text]
        if words and all(part in words for part in _listed(text, words)):
            return ", ".join(words[part] for part in _listed(text, words))
        if text in self.names:
            return text
        found = self._one(text, language.cells)
        if found is None and " = " in text and _of_the_engine(_without(self._known, text)):
            return self._left(text)         # "Items = 6" is no answer of the data
        return text if found is None else found

    def _quoted(self, text: str) -> str:
        """A text without words, such as “1”, %: only its marks can be Russian."""
        return re.sub("“([^“”]*)”", r"«\1»", text) if self.language == "ru" else text

    # ----------------------------------------------------------- sentences
    def _sentence_catalogue(self) -> _Catalogue:
        """The sentences that are recognised (the importer has others: import_wording)."""
        return _language(self.language).sentences

    def _text(self, text: str) -> str | None:
        """``text`` when every sentence of it is recognised, else None."""
        catalogue = self._sentence_catalogue()
        found = self._one(text, catalogue)
        if found is not None:
            return found
        for end in reversed(list(_SENTENCE_END.finditer(text))):
            head = self._one(text[:end.start()], catalogue)
            if head is not None:
                rest = self._text(text[end.end():])
                if rest is not None:
                    return head + end.group() + rest
        return None

    def _sentences(self, text: str) -> str:
        """A paragraph with a sentence that is not recognised: that one stays
        in English, the others are translated."""
        written = ""
        while text:
            ends = list(_SENTENCE_END.finditer(text))
            for end in (None, *reversed(ends)):         # as many sentences as possible
                found = self._text(text[:end.start()] if end else text)
                if found is not None:
                    break
            else:
                end = ends[0] if ends else None
                found = self._left(text[:end.start()] if end else text)
            written += found + (end.group() if end else "")
            text = text[end.end():] if end else ""
        return written

    def _left(self, text: str) -> str:
        """A text without a translation, kept and remembered."""
        if self.language != "en" and not self._nothing_to_translate(text):
            self._now.append(text)
        return text

    def _nothing_to_translate(self, text: str) -> bool:
        return same_everywhere(_without(self._known, text))

    def _one(self, text: str, catalogue: _Catalogue) -> str | None:
        found = catalogue.exact.get(text)
        if found is not None:
            return found
        for template in (*catalogue.starts.get(text[:_START], ()), *catalogue.others):
            if template.literal not in text or not text.startswith(template.start):
                continue
            fields = template.fields(text, self._known)
            if fields is None:
                continue
            for field, kind in template.kinds.items():
                fields[field] = self._field(fields[field], kind, template.words)
            if None not in fields.values():
                written = _FIELD.sub(lambda m: fields[m.group(1)], template.target)
                # The engine's "p (Holm) = < .001" has one sign too many.
                return written if self.language == "en" else _TWO_SIGNS.sub(r" \1 ", written)
        return None

    def _field(self, text: str, kind: str, words: dict[str, dict[str, str]]) -> str | None:
        """What goes into the translation for one field; None when a part that
        needs a translation has none."""
        if kind == "t":
            found = self._text(text)
            # A name or a symbol is right in every language, and in an English
            # report an English part is too.
            right = found is None and (self.language == "en" or self._nothing_to_translate(text))
            return text if right else found
        if kind == "s":
            parts = [self._text(part) for part in text.split("; ")]
            return None if None in parts else "; ".join(parts)
        if kind in _TERMS:
            parts = [self._term(part) for part in text.split(_TERMS[kind])]
            return None if None in parts else _TERMS[kind].join(parts)
        if kind in LISTS:
            return self._joined(text)
        return words[kind][text] if kind and kind not in (*KINDS, "k") else text

    def _term(self, text: str) -> str | None:
        """One term of a model: a name, or what the engine calls the term. None
        when there is more in it, such as "x (y equation)"."""
        found = self._one(text, _language(self.language).cells)
        if found is None and text not in self.names and \
                _of_the_engine(_without(self._known, text)):
            return None
        return text if found is None else found

    def _joined(self, text: str) -> str:
        """A list of names with what stands between them translated."""
        joint, texts = _joints(self.language)

        def written(match):
            if match.lastgroup == "name":
                return match.group()
            numbers = dict(zip("nm", re.findall(r"\d+", match.group())))
            return texts[int(match.lastgroup[1:])].format(**numbers)

        return re.sub(rf"(?P<name>(?<!\w)(?:{self._known})(?!\w))|{joint}", written, text)


def _listed(text: str, words: Iterable[str]) -> list[str]:
    """``text`` as a list of ``words`` with commas (a word can hold one)."""
    for word in words:
        if text.startswith(word + ", "):
            return [word, *_listed(text[len(word) + 2:], words)]
    return [text]


def same_everywhere(text: str) -> bool:
    """Whether ``text`` holds only numbers, symbols and terms that are the
    same in every language (``M = 61.29``, ``HC3``)."""
    from result_phrases import SYMBOLS

    return all(word in SYMBOLS for word in _WORD.findall(text))
