"""Which numbered lines of a document belong together (docs D51).

A questionnaire is read by its numbers, and a document often has more than
one numbered list: questions about the respondent and then statements that
begin at 1 again, a table of statements between questions 5 and 6, the
answers of a question, the steps of an instruction. Read as one sequence, the
first list takes the numbers of the others, and their items are lost.

:func:`arrange` finds the lists before the items are read:

* a list that is a form of its own begins a new part (:class:`PartStart`);
  one that stands inside another list is moved after it;
* numbered answers under a question become its answers;
* a line that names a part ("1. daļa. Par Jums") is a heading
  (:class:`PartHeading`);
* a short list beside a form, with nothing to answer in it, is no form
  (:class:`AsideLine`): it is kept out and reported. So is a list that says
  how to fill the questionnaire in, also under the name of a part, which is
  then the name of the form after it (docs D52).

A number continues the list that waits for it. Where two lists wait for the
same number, the lines decide by what they look like: answer cells at their
end, a question mark, a place to write. The words of an item decide nothing.
"""

from __future__ import annotations

from bisect import bisect_left
from dataclasses import dataclass, field
import re
from typing import Callable, Iterable

from item_numbers import MAX_UNREAD, starts_anew

MAX_STEPS = 10              # the steps of an instruction, the aims of a study
MAX_ANSWERS = 9             # numbered answers under one question
MAX_ANSWER_LENGTH = 120     # of one answer in a questionnaire
MAX_HEADINGS = 12
MAX_FORMS = 40              # in one document; the shortest lists are left out
_RECENT = 12                # entries by which a list is known, lists that are asked

_LABEL = r"(?:\d{1,2}|[IVX]{1,5})"
_SECTION_WORD = r"daļa|sadaļa|nodaļa|bloks|часть|раздел|блок|part|section|block"
_CAPTION_WORD = r"pielikums|tabula|attēls|приложение|таблица|appendix|annex|table"
_ENDS_OR_NAMES = r"(?=\s*$|\s*[.:;)–—-]|\s+[\"«„“(]?[A-ZĀ-ŽА-ЯЁ])"
# "1. daļa. Par Jums", "II часть", "3. BLOKS": the word has a small letter,
# or all are capitals. "4. Daļa Jūsu draugu …" is a statement.
_NUMBER_FIRST = re.compile(
    rf"^\W*{_LABEL}\s*[.):]?\s*(?:{_SECTION_WORD}|{_CAPTION_WORD}|"
    rf"{_SECTION_WORD.upper()}|{_CAPTION_WORD.upper()}){_ENDS_OR_NAMES}")
# "Daļa Nr. 2. Par darbu", "Часть 2", "Part II: Work"; not "Part I like most …".
_WORD_FIRST = re.compile(
    rf"^\W*(?i:{_SECTION_WORD}|{_CAPTION_WORD})(?:\s+|\s*(?i:nr|no)\.?\s*|\s*№\s*)"
    rf"(?:(?i:nr|no)\.?\s*|№\s*)?(?:{_LABEL}|[A-ZА-Я]){_ENDS_OR_NAMES}")
_CAPTION = re.compile(rf"^\W*(?:{_LABEL}\s*[.):]?\s*)?(?:{_CAPTION_WORD})\b", re.I)
# "7. I feel rested", not "7.1. I feel rested".
_ENTRY = re.compile(r"^[\s_]*\*?\s*(\d{1,3})(?:\s*[.):](?!\d)|(?=\s{2,}))\s*(\S.*)$")
_LETTER = re.compile(r"[^\W\d_]{2}")
# "a) yes", "☐ yes", "– yes": an answer under a question.
_ANSWER = re.compile(r"^\s*(?:[^\W\d_][.)]|[□☐◯○●◻▢•–-]|\[\s*\])\s*[^\W_]")
_SECOND_LABEL = re.compile(r"\s\d{1,2}\s*[.)]\s*\S")
# "(1) yes", "1 - yes": an answer, or what the numbers of a scale mean.
_MARKED = re.compile(r"^\s*(?:(\()(\d{1,2})\)|(\d{1,2})\s*[-–—](?=\s))\s*(\S.*)$")
# What a line has that waits to be answered in writing or by a tick.
_ASKS = re.compile(r"[?:]\s*$|_{3,}|\.{5,}|…\s*$|[□☐]|\[\s*\]")
_COMPLETE = re.compile(r"[.?!:;…)»”\"_]\s*$")
# The steps of an instruction speak of the statements, the rows, the answers.
_ABOUT_FILLING_IN = re.compile(
    r"atbild|apgalvojum|jautājum|\brind|skaitl|\bcipar|variant|\banket|"
    r"ответ|отвеч|утвержд|вопрос|строк|числ|цифр|вариант|анкет|"
    r"answer|respon[ds]|statement|question|\brows?\b|\bnumber|option|\bitems?\b", re.I)
_IN_BRACKETS = re.compile(r"\([^)]*\)")
# Notes on the scoring belong to the items before them.
_SCORING = re.compile(r"revers|scor|\bsum\b|summ|apgriez|обратн|сумм|балл", re.I)


class PartHeading(str):
    """A line that names a part of the document."""

    @property
    def is_section(self) -> bool:
        """It names the questions under it; the caption of a table or of an
        appendix does not."""
        return _CAPTION.match(self) is None


class PartStart(str):
    """Stands before the lines of a part; its text is the title of the part
    when its own lines have none."""


class AsideLine(str):
    """A numbered line that is no item."""


class SureItem(str):
    """The first line of a list that is certainly one, however short it is."""


class TableLine(str):
    """A line of a row of a Word table."""

    table: int
    answered: bool

    def __new__(cls, text: str, *, table: int, answered: bool = False):
        line = super().__new__(cls, text)
        line.table, line.answered = table, answered
        return line


def is_part_heading(line: str) -> bool:
    """Whether a line names a part of a questionnaire, an appendix or a table."""
    text = " ".join(str(line).split())
    return (0 < len(text) <= 120 and not text.endswith(("?", "!"))
            and bool(_NUMBER_FIRST.match(text) or _WORD_FIRST.match(text)))


@dataclass(frozen=True)
class Reading:
    """How the reader of the items understands one line."""

    is_reference: Callable[[str], bool]     # an entry of a bibliography
    has_cells: Callable[[str], bool]        # answer cells stand at its end
    is_title: Callable[[str], bool]         # it can be the title of a form
    is_scale: Callable[[str], bool]         # it explains the answers
    closes: Callable[[str], bool]           # references or scoring notes follow it


@dataclass
class _Entry:
    position: int
    value: int
    text: str                       # after the number, with its wrapped lines
    group: str | None               # the table that numbered it by its rows
    table: int | None
    answered: bool
    asks: bool
    wrapped: int = 0                # lines that it goes on in

    @property
    def look(self) -> tuple[bool, bool, int | None]:
        return self.answered, self.asks, self.table


@dataclass(eq=False)
class _List:
    entries: list[int]
    group: str | None = None
    answers: bool = False           # of the question before it
    aside: bool = False             # no form: kept out
    heading: bool = False           # its lines name the parts of the document
    foreign: bool = False           # stands under "References" or the like
    title: str = ""
    children: list["_List"] = field(default_factory=list)


def _most_looks(entries: list[_Entry]) -> list:
    """What most of the entries look like (the first one where none does)."""
    return [max(values, key=values.count) for values in zip(*(x.look for x in entries))]


class _Lists:
    """The numbered lists of a document and what each of them is."""

    def __init__(self, lines, reading: Reading, stated: int | None):
        self.lines, self.reading, self.stated = lines, reading, stated
        self.entries = self._read()
        self.list_of: list[_List | None] = []
        self._titles: dict[int, bool] = {}
        self.lists: list[_List] = []
        # The lists by the number that they wait for, the latest one last.
        self._waiting: dict[int, list[_List]] = {}
        for k in range(len(self.entries)):
            self.list_of.append(self._join(k))

    # ------------------------------------------------------------- entries
    def _text(self, position: int) -> str:
        return " ".join(str(self.lines[position][1]).replace("\x00", " ").split())

    def _read(self) -> list[_Entry]:
        found = []
        for position, (_, raw) in enumerate(self.lines):
            if isinstance(raw, PartHeading):
                continue
            number = getattr(getattr(raw, "item", raw), "number", None)
            if number is not None:                  # a row that arrives with its number
                found.append(_Entry(position, number, str(raw), getattr(raw, "group", None),
                                    None, True, False))
                continue
            match = _ENTRY.match(str(raw))
            if match is None or not _LETTER.search(match[2]) or self.reading.is_reference(raw):
                continue
            value = int(match[1])
            # "1) 2) 3) 4)" and "1) never 2) rarely" are cells or a legend.
            if value > 1 or not _SECOND_LABEL.search(match[2]):
                found.append(_Entry(position, value, match[2].strip(), None,
                                    getattr(raw, "table", None),
                                    getattr(raw, "answered", False), False))
        for entry, after in zip(found, [*found[1:], None]):
            if entry.answered:
                continue
            cells = self.reading.has_cells(self._text(entry.position))
            for position in self._wrapped(entry, after):
                entry.text += " " + self._text(position)
                cells = cells or self.reading.has_cells(entry.text)
            entry.wrapped = len(self._wrapped(entry, after))
            entry.answered, entry.asks = cells, bool(_ASKS.search(entry.text)) and not cells
        return found

    def _wrapped(self, entry: _Entry, after: _Entry | None) -> range:
        """The lines that an entry goes on in."""
        start = end = entry.position + 1
        limit = min(after.position if after else len(self.lines), start + 4)
        while end < limit:
            text = self._text(end)
            if (starts_anew(text) or _ANSWER.match(text) or self.reading.is_scale(text)
                    or isinstance(self.lines[end][1], TableLine)):
                break
            end += 1
        return range(start, end)

    # --------------------------------------------------------------- lists
    def _join(self, k: int) -> _List | None:
        """The list that entry ``k`` continues, after a gap maybe, or that it
        begins; None: neither."""
        entry = self.entries[k]
        if entry.group is not None:
            same = next((x for x in reversed(self.lists) if x.group == entry.group), None)
            if same is None:
                self.lists.append(same := _List([], entry.group))
            same.entries.append(k)
            return same
        gap = min(MAX_UNREAD, entry.value) if self._goes_on(k, 1) else 0
        for value in range(entry.value, entry.value - gap - 1, -1):
            waiting = self._waiting.get(value, [])[-_RECENT:]
            if waiting:
                found = max(waiting, key=lambda x: (self._likeness(x, k), x.entries[-1]))
                found = self._list_with_a_gap(k, gap, found) or found
                self._waiting[self._next_value(found)].remove(found)
                return self._add(found, k)
            if value == entry.value and (value <= 1 or not self.lists
                                         or value == 2 and self._goes_on(k, 2)):
                self.lists.append(_List([]))
                return self._add(self.lists[-1], k)
        return None

    def _list_with_a_gap(self, k: int, gap: int, found: _List) -> _List | None:
        """The list right before entry ``k``, when numbers of it cannot be
        read and ``found`` waits for this one: three questions about the
        respondent wait for 4, and in the form after them "3." is lost. The
        rows without a number stand between."""
        last = self.list_of[k - 1] if k else None
        if last is None or last is found or last.group is not None:
            return None
        missing = self.entries[k].value - self._next_value(last)
        if not 0 < missing <= gap or self._rows_without_number(k) < missing:
            return None
        alike = lambda x: sum(a == b for a, b in zip(self._usual_look(x), self.entries[k].look))
        return last if alike(last) >= alike(found) else None

    def _rows_without_number(self, k: int) -> int:
        """Lines between entry ``k`` and the one before it that can be items:
        with cells where that one has them."""
        before = self.entries[k - 1]
        between = range(before.position + 1 + before.wrapped, self.entries[k].position)
        if before.answered:
            return sum(self.reading.has_cells(self._text(i)) for i in between)
        return sum(starts_anew(text) and not (
            _ANSWER.match(text) or self.reading.is_scale(text) or self._is_title(i))
            for i, text in ((i, self._text(i)) for i in between))

    def _next_value(self, found: _List) -> int:
        return self.entries[found.entries[-1]].value + 1

    def _usual_look(self, found: _List) -> list:
        return _most_looks([self.entries[i] for i in found.entries[-_RECENT:]])

    def _add(self, found: _List, k: int) -> _List:
        found.entries.append(k)
        self._waiting.setdefault(self.entries[k].value + 1, []).append(found)
        return found

    def _goes_on(self, k: int, steps: int) -> bool:
        """The next numbers follow this one."""
        value = self.entries[k].value
        after = [x.value for x in self.entries[k + 1:k + 1 + steps]]
        return len(after) == steps and all(
            0 < b - a <= 3 for a, b in zip([value, *after], after))

    def _likeness(self, found: _List, k: int) -> int:
        """How much entry ``k`` looks like a list. Where it does not, those
        after it can: the cells of one row may be missing."""
        following = [self.entries[k]]
        for entry in self.entries[k + 1:k + 4]:
            if entry.value != following[-1].value + 1:
                break
            following.append(entry)
        # Where nothing stands between, the entry before it says it too: the
        # questions of part 1 can go on as statements in part 2.
        next_to_it = found.entries[-1] == k - 1
        points = 3 if next_to_it else 0
        for usual, own, later, before in zip(
                self._usual_look(found), self.entries[k].look, _most_looks(following),
                self.entries[found.entries[-1]].look):
            points += 4 if own == usual or next_to_it and own == before else \
                2 if later == usual else 0
        return points + 6 * self._has_its_answers(found, k)

    def _has_its_answers(self, found: _List, k: int) -> bool:
        """What stands between the last entry of a list and entry ``k`` can be
        the numbered answers of a question: as many as the questions before
        it have, or under the only question among statements."""
        recent = found.entries[-_RECENT:]
        last = recent[-1]
        asks = sum(self.entries[i].asks for i in recent) >= len(recent) / 2
        if last == k - 1 or self.entries[k].asks and not asks:
            return False
        before = [after - i - 1 for i, after in zip(recent, recent[1:])
                  if after > i + 1 and all(self._is_plain(j) for j in range(i + 1, after))]
        if before:
            return k - 1 - last >= min(before) and all(
                self._is_plain(j) for j in range(last + 1, k))
        return self.entries[last].asks and not asks

    def _is_plain(self, k: int) -> bool:
        return not self.entries[k].answered and not self.entries[k].asks

    # ------------------------------------------------------- what they are
    def _share(self, found: _List, name: str) -> float:
        return sum(getattr(self.entries[i], name) for i in found.entries) / len(found.entries)

    def _answered(self, found: _List) -> bool:
        return found.group is not None or self._share(found, "answered") >= 0.5

    def _asks(self, found: _List) -> bool:
        return self._share(found, "asks") >= 0.5

    def _plain(self, found: _List) -> bool:
        return not self._answered(found) and not self._asks(found)

    def sort_out(self) -> None:
        for found in self.lists:
            found.foreign = found.group is None and self.closed(found)
        self._headings()
        self._under_questions()
        self._beside_forms()

    def _headings(self) -> None:
        """Lists of which every entry has a list of its own under it: the
        parts of the document ("1. About you", "2. Your work")."""
        for found in self.lists:
            if found.group or not 2 <= len(found.entries) <= MAX_HEADINGS or self._answered(found):
                continue
            under = [self.list_of[i + 1] if i + 1 < len(self.entries) else None
                     for i in found.entries]
            if any(x is None or x is found for x in under):
                continue
            forms = [self._answered(x) or self._explained(x) for x in under]
            goes_on = any(x.entries[0] < i < x.entries[-1] for x in under for i in found.entries)
            # Questions have answers under them, unless each has a table.
            found.heading = all(forms) if self._asks(found) else (
                goes_on or any(forms) or any(map(self._asks, under))
                or max(len(x.entries) for x in under) > MAX_ANSWERS)

    def _parent(self, found: _List, lists: list[_List]) -> tuple[_List, int] | None:
        """The one of ``lists`` that goes on after ``found``, and its entry
        before it."""
        first, last = found.entries[0], found.entries[-1]
        around = [(x.entries[bisect_left(x.entries, first) - 1], n) for n, x in enumerate(lists)
                  if x is not found and x.entries[0] < first and x.entries[-1] > last]
        if not around:
            return None
        entry, n = max(around)
        return lists[n], entry

    def _under_questions(self) -> None:
        """Lists inside another list: the answers of a question, or a form of
        their own, such as a table of statements among the questions."""
        inside = {}
        # A list of one entry goes on after no other one.
        around = [x for x in self.lists if len(x.entries) > 1 and not x.heading]
        for found in self.lists:
            if found.heading or found.foreign:
                continue
            parent = self._parent(found, around)
            if parent is None and found.entries[0]:
                before = found.entries[0] - 1       # the answers of the last question
                last = self.list_of[before]
                if (last is not None and not last.heading and last.entries[-1] == before
                        and self._plain(found) and len(found.entries) <= MAX_ANSWERS
                        and self.between(found.entries[0]) == self.entries[before + 1].position
                        and (last.children or self.entries[before].asks
                             and len(found.entries) < len(last.entries))):
                    parent = last, before
            if parent is not None:
                inside[found.entries[0]] = (found, *parent)
                if self._plain(found):
                    parent[0].children.append(found)
        for found, parent, entry in inside.values():
            texts = [self.entries[i].text for i in found.entries]
            if not self._plain(found) or len(texts) > MAX_ANSWERS:
                if found.entries[0] == entry + 1:
                    found.title = self.entries[entry].text
            elif (self.entries[entry].asks or len(parent.children) > 1) and len(texts) > 1 \
                    and max(map(len, texts)) <= MAX_ANSWER_LENGTH:
                found.answers = True
            else:
                found.aside = True

    def _beside_forms(self) -> None:
        """Short lists with nothing to answer beside a form: the steps of an
        instruction, the aims of the study, notes under the form."""
        forms = self.parts()
        longest = max((len(x.entries) for x in forms), default=0)
        form = max((len(x.entries) for x in forms if not self._plain(x) or self._explained(x)
                    or len(x.entries) == self.stated), default=0)
        for found, after in zip(forms, [*forms[1:], None]):
            size = len(found.entries)
            if self._plain(found) and size <= MAX_STEPS and not found.children \
                    and not self._is_introduced(found, after):
                found.aside = size < form or size < 3 and size < longest or \
                    form > 0 and self._instructs(found)
        # What can be answered comes first, then the longer list.
        ranked = sorted(self.parts(), key=lambda x: (self._plain(x) and not self._explained(x),
                                                     -len(x.entries)))
        for found in ranked[MAX_FORMS:]:
            found.aside = True
        if len(ranked) > 1 and all(len(x.entries) < 3 and self._plain(x) for x in ranked):
            for found in ranked[1:]:
                found.aside = True

    def _is_introduced(self, found: _List, after: _List | None) -> bool:
        """It is named as a part, or its answers are explained above it. An
        explanation above the steps of an instruction is that of the form
        after them, which has none of its own, and so is the name of a part."""
        above = self._lines_above(found)
        if any(isinstance(self.lines[i][1], PartHeading) and self.lines[i][1].is_section
               for i in above):
            return not self._instructs(found)
        return self._explained(found) and not (
            after is not None and self._answered(after) and not self._explained(after))

    def _instructs(self, found: _List) -> bool:
        """Its entries say how to fill the questionnaire in: most of them speak
        of the answers, and no answers stand under them. "Your sex (one
        answer)" is a question."""
        rows = [self.entries[i] for i in found.entries]
        speak = sum(bool(_ABOUT_FILLING_IN.search(_IN_BRACKETS.sub("", x.text))) for x in rows)
        return speak > len(rows) / 2 and all(
            after.position == x.position + 1 + x.wrapped for x, after in zip(rows, rows[1:]))

    def _lines_above(self, found: _List) -> range:
        first = found.entries[0]
        return range(self.entries[first - 1].position + 1 if first else 0,
                     self.entries[first].position)

    def _explained(self, found: _List) -> bool:
        return any(self.reading.is_scale(self._text(i)) for i in self._lines_above(found))

    def parts(self) -> list[_List]:
        """The lists that are forms, in the order of the document."""
        return [x for x in self.lists
                if not (x.heading or x.answers or x.aside or x.foreign)]

    # -------------------------------------------------------- their places
    def between(self, k: int) -> int:
        """The first line after the entry before ``k`` that belongs to entry
        ``k``. The steps of an instruction between them are no entries: the
        heading above them is that of the form after them."""
        end = self.entries[k].position
        k -= 1
        while k >= 0 and self.list_of[k] is not None and self.list_of[k].aside:
            k -= 1
        if k < 0:
            return 0
        before = self.entries[k]
        if self.list_of[k] is not None and self.list_of[k].heading:
            return before.position                  # "2. Your work" is its heading
        lines = range(before.position + 1, end)
        titles = [i for i in lines if self._is_title(i)]
        if titles:
            # "Part 2", what to do, the head of the table and "At home": the
            # part begins with the first of its headings.
            named = [i for i in titles if isinstance(self.lines[i][1], PartHeading)]
            start = named[0] if named else titles[-1]
            while start - 1 in lines and (self._is_title(start - 1)
                                          or self._other_table(start - 1, before.table)):
                start -= 1
            return start
        notes = [i for i in lines if _SCORING.search(self._text(i))]
        said = self.lines[before.position][1]
        fresh = None
        for i in range(notes[-1] + 1 if notes else before.position + 1, end):
            text = self._text(i)
            if before.table is not None and getattr(self.lines[i][1], "table", None) == before.table:
                continue                            # the cells of the row before
            if self.reading.is_scale(text):
                return i if fresh is None else fresh
            if starts_anew(text):
                fresh = i if fresh is None else fresh
                if (_COMPLETE.search(str(said)) or _ANSWER.match(str(said))
                        or self.reading.has_cells(str(said))):
                    return i
            said = text or said
        return end if fresh is None else fresh

    def _other_table(self, position: int, table: int | None) -> bool:
        """The line is in a table, and not in ``table``."""
        raw = self.lines[position][1]
        return isinstance(raw, TableLine) and raw.table != table

    def _is_title(self, position: int) -> bool:
        if position not in self._titles:
            raw = self.lines[position][1]
            self._titles[position] = (isinstance(raw, PartHeading)
                                      or self.reading.is_title(self._text(position)))
        return self._titles[position]

    def closed(self, found: _List) -> bool:
        """The list stands under a heading such as "References"."""
        first = self.entries[found.entries[0]].position
        before = self.entries[found.entries[0] - 1].position if found.entries[0] else -1
        for i in range(first - 1, before, -1):
            if self.reading.closes(self._text(i)):
                return True
            if self._is_title(i):
                return False
        return False


def _arrives_ready(raw) -> bool:
    """A row that was read from a table or a block with its number."""
    return hasattr(raw, "number") or hasattr(raw, "item")


def marked_answers(lines: Iterable[tuple[int, str]],
                   has_cells: Callable[[str], bool]) -> list[tuple[int, str]]:
    """The lines, with answers that are marked "(1) yes" or "1 - yes" in the
    form of other answers ("☐ yes") when they stand right under a question.
    Before a list of statements they are the words of its scale, and stay."""
    lines = list(lines)

    def number(i: int, mark: str | None = None) -> tuple[int, str, str]:
        match = _MARKED.match(lines[i][1]) if i < len(lines) and type(lines[i][1]) is str else None
        if match is None or mark not in (None, match[1]):
            return 0, "", ""
        return int(match[2] or match[3]), match[4], match[1]

    i = 1
    while i < len(lines):
        value, _, mark = number(i)
        if value != 1 or not _ENTRY.match(str(lines[i - 1][1])) \
                or has_cells(str(lines[i - 1][1])):
            i += 1
            continue
        end = i
        while number(end, mark)[0] == end - i + 1:
            end += 1
        after = _ENTRY.match(str(lines[end][1])) if end < len(lines) else None
        explains = after is not None and int(after[1]) <= 1
        if end - i > 1 and not explains:
            for k in range(i, end):
                lines[k] = (lines[k][0], f"☐ {number(k)[1]}")
        i = max(end, i + 1)
    return lines


def arrange(lines: Iterable[tuple[int, str]], reading: Reading,
            stated: int | None = None) -> list[tuple[int, str]]:
    """The lines with every numbered list in its place. ``stated``: how many
    items the document says its form has. One list stays where it is."""
    lines = [(page, PartHeading(raw) if not _arrives_ready(raw) and is_part_heading(raw) else raw)
             for page, raw in lines]
    lists = _Lists(lines, reading, stated)
    if len(lists.lists) < 2:
        return _with_sure_items(lines, lists)
    lists.sort_out()
    parts = lists.parts()
    owner = _owners(lists, parts)
    _rewrite(lines, lists)
    lines = _with_sure_items(lines, lists)
    if len(parts) < 2:
        return [x for x in lines if x is not None]
    own: dict[_List, list[int]] = {part: [] for part in parts}
    for position, part in enumerate(owner):
        own[part].append(position)
    ordered: list[tuple[int, str]] = []
    end = -1
    for part in parts:
        places = own[part]
        in_place = places[0] == end + 1 and places[-1] - places[0] == len(places) - 1
        # The rows of a table that has its own numbers begin a form anyway.
        if ordered and not (part.group is not None and in_place):
            ordered.append((lines[places[0]][0], PartStart(part.title[:75])))
        ordered += [lines[i] for i in places if lines[i] is not None]
        end = places[-1]
    return ordered


def _owners(lists: _Lists, parts: list[_List]) -> list[_List | None]:
    """The part of every line. A part owns the lines from its beginning to the
    beginning of the next one, or to where the one it stands in goes on."""
    owner: list[_List | None] = []
    now = parts[0] if parts else None
    for k, found in enumerate(lists.list_of):
        if found in parts and found is not now:
            owner += [now] * (lists.between(k) - len(owner))
            now = found
    return owner + [now] * (len(lists.lines) - len(owner))


def _rewrite(lines: list, lists: _Lists) -> None:
    """Headings, answers and lines that are no items take their form in
    ``lines`` (None: the line went into the one before it)."""
    for found in lists.lists:
        for i in found.entries:
            entry = lists.entries[i]
            page, raw = lines[entry.position]
            if found.heading:
                lines[entry.position] = (page, PartHeading(raw))
            elif found.aside:
                lines[entry.position] = (page, AsideLine(raw))
            elif found.answers:
                lines[entry.position] = (page, f"☐ {entry.text}")
                for position in range(entry.position + 1, entry.position + 1 + entry.wrapped):
                    lines[position] = None


def _with_sure_items(lines: list, lists: _Lists) -> list:
    """The first item of a list may be short ("1. Vecums: ____") where the
    line itself or the lists under it show that it is one."""
    for found in lists.parts():
        first = lists.entries[found.entries[0]]
        if (found.group is None and len(found.entries) > 1 and first.value <= 1
                and (first.asks or first.answered or len(found.children) > 2)
                and lines[first.position] is not None
                and not _arrives_ready(lines[first.position][1])):
            page, raw = lines[first.position]
            lines[first.position] = (page, SureItem(raw))
    return lines
