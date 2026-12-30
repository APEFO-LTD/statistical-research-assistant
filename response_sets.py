"""Questions that allow several answers: what they are and how they are counted
(docs D42). No Flet here; ``workspace_answers`` is the card of the Data page.

*Which of these do you use?* A person may tick none, one or several answers. A
table holds such a question in one of two ways:

* ``dichotomy``: a column for each answer, with one code for "selected" and
  usually one for "not selected" (a multiple dichotomy set of SPSS);
* ``category``: a column for each mention, "first reason", "second reason",
  with the code of an answer in it (a multiple category set of SPSS).

All answers in one cell, ``Radio;Internet``, are first split into a column per
answer (:func:`split_answers`), as a step of data preparation.

A :class:`ResponseSet` says which columns belong to the question, what each
column or code stands for and what everything else in them means. Nothing is
guessed: :func:`propose` only suggests groups of columns, the researcher
confirms them, and a code that the definition does not know stops the analysis
(:func:`problems`), for it may be an answer, a "don't know" or a mistake.

**An answer that was not selected is not a missing answer.** Everyone in the
table is in exactly one of these groups (:func:`tally`):

* *not asked*: the question was for some people only (``asked``);
* *no answer*: there is nothing in any of the columns (``empty``);
* *incomplete*: some answers have a code and others have none (``partial``);
* *nothing selected*: every column says "not selected" (``nothing``), or the
  person chose "None of these" (``none_answer``);
* *at least one answer*.

What an empty row or a row of zeros means depends on how the answers were
collected, and the table cannot tell. So the definition says it, and the result
gives the number of people it concerns.

The result (:func:`analyze`) has for each answer the number of people who chose
it, its share of all selected answers (*% of responses*, together 100%) and its
share of the people in the base (*% of respondents*, together more than 100%
when people choose several). The base is chosen and always named.

With a variable that divides the people into groups (:func:`group_counts`) the
same is described for each group, side by side: its own respondents are the
base of its percentages. Nothing is tested.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
import json
import math
from numbers import Real
import re

import numpy as np
import pandas as pd

from proportions import wilson
from same_look import look, told_apart

FORMAT = 1
DICHOTOMY, CATEGORY = "dichotomy", "category"
KINDS = (DICHOTOMY, CATEGORY)
ANYTHING = "*"                  # "selected" is whatever stands in the cell
BASES = ("answered", "selecting", "asked")
ORDERS = ("listed", "frequency")
SOURCES = ("user", "questionnaire", "spss", "codebook")
MAX_COLUMNS = 60
MAX_ANSWERS = 60
NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,62}")
MAX_GROUPS = 12                 # more groups are not read beside one another
IN_COLUMNS = 6                  # so many stand side by side in a table and the figure
FEW = 10                        # below it one person is more than 10 percentage points
GROUPS_DESCRIBED = ("The groups are described side by side; differences between them were not "
                    "tested.")

# The groups of :func:`tally`: everyone is in one of them.
NOT_ASKED, NO_ANSWER, INCOMPLETE, NOTHING, SELECTING = range(5)


def code_text(value) -> str:
    """A cell as a code: 1, 1.0 and "1" are one code, an empty cell is ""."""
    if value is None or value is pd.NA or value is pd.NaT:
        return ""
    if isinstance(value, (bool, np.bool_)):
        return "1" if value else "0"
    if isinstance(value, Real):
        number = float(value)
        if math.isnan(number):
            return ""
        return str(int(number)) if number.is_integer() else repr(number)
    return str(value).strip()


def codes_of(column: pd.Series) -> pd.Series:
    """The codes of a column, row by row."""
    known = {value: code_text(value) for value in pd.unique(column.dropna())}
    return column.map(known).where(column.notna(), "").fillna("").astype(object)


def counted(column: pd.Series) -> dict[str, int]:
    """{code: how often}, in the order of the codes; "" for empty cells."""
    found = codes_of(column).value_counts()
    return {code: int(found[code]) for code in sorted(found.index, key=_code_order)}


def _code_order(code: str) -> tuple:
    try:
        return 0, float(code), code
    except ValueError:
        return 1, 0.0, code.casefold()


# --------------------------------------------------------------- the definition
@dataclass(frozen=True)
class Answer:
    """One answer of the question. ``code``: for a dichotomy its number in the
    question (1, 2, …), which it keeps; for categories its code in the table."""

    code: str
    label: str
    column: str = ""                # dichotomy: the column that holds it


@dataclass(frozen=True)
class ResponseSet:
    name: str = ""                  # an identifier; SPSS writes it as $name
    label: str = ""                 # the question
    kind: str = DICHOTOMY
    columns: tuple[str, ...] = ()
    answers: tuple[Answer, ...] = ()
    selected: str = "1"             # dichotomy: the code for "selected", or ANYTHING
    unselected: str = "0"           # dichotomy: "" when an empty cell says it
    missing: tuple[str, ...] = ()   # codes for "no answer", such as 9 or "DK"
    none_answer: str = ""           # the code of the answer "None of these"
    nothing: str = "none"           # a row of "not selected": "none" | "missing"
    empty: str = "missing"          # a row without any code: "missing" | "none"
    partial: str = "exclude"        # some cells without a code: "exclude" | "unselected"
    # Who was asked: {"column", "operator", "value"}; None: everyone.
    asked: dict | None = None
    source: str = "user"
    confirmed: dict = field(default_factory=dict)       # what was confirmed (scope)

    # ----------------------------------------------------------- its answers
    def counted_answers(self) -> tuple[Answer, ...]:
        """The answers that are counted: all but "None of these"."""
        return tuple(answer for answer in self.answers if answer.code != self.none_answer)

    def none_label(self) -> str:
        return next((a.label for a in self.answers if a.code == self.none_answer), "")

    def used_columns(self) -> list[str]:
        """The columns the analysis reads: the question's, and who was asked."""
        extra = [self.asked["column"]] if self.asked else []
        return [*self.columns, *(name for name in extra if name not in self.columns)]

    # ---------------------------------------------------------- confirmation
    def scope(self) -> dict:
        """What the researcher confirms: the grouping, what each column or code
        stands for and what the rest means. A confirmation holds as long as
        nothing of it has changed (as those of the scales do)."""
        return {"kind": self.kind, "columns": list(self.columns),
                "answers": [[a.code, a.label, a.column] for a in self.answers],
                "codes": [self.selected, self.unselected, list(self.missing), self.none_answer]
                if self.kind == DICHOTOMY else [list(self.missing), self.none_answer],
                "rules": [self.nothing, self.empty, self.partial], "asked": self.asked}

    @property
    def holds(self) -> bool:
        return bool(self.confirmed) and self.confirmed == self.scope()

    def confirm(self, value: bool = True) -> "ResponseSet":
        return replace(self, confirmed=self.scope() if value else {})

    # ------------------------------------------------------------- as a text
    def to_dict(self) -> dict:
        data = asdict(self)
        data["columns"], data["missing"] = list(self.columns), list(self.missing)
        data["answers"] = [asdict(answer) for answer in self.answers]
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "ResponseSet":
        """A stored definition. A value that this version does not know is
        refused: a changed rule would change the percentages."""
        known = {name: value for name, value in data.items() if name in cls.__dataclass_fields__}
        known["columns"] = tuple(map(str, known.get("columns") or ()))
        known["missing"] = tuple(map(str, known.get("missing") or ()))
        known["answers"] = tuple(Answer(str(a["code"]), str(a["label"]), str(a.get("column") or ""))
                                 for a in known.get("answers") or ())
        known["confirmed"] = dict(known.get("confirmed") or {})
        made = cls(**known)
        if made.kind not in KINDS or made.nothing not in ("none", "missing") or \
                made.empty not in ("none", "missing") or \
                made.partial not in ("exclude", "unselected"):
            raise ValueError("This question was defined by a rule that this version of the "
                             "program does not know.")
        return made

    def to_json(self) -> str:
        """The definition a result is calculated with, without the state of the
        card: its source and its confirmation."""
        data = self.to_dict()
        for name in ("source", "confirmed"):
            data.pop(name)
        return json.dumps(data, ensure_ascii=False, sort_keys=True)

    @classmethod
    def from_json(cls, text: str) -> "ResponseSet":
        return cls.from_dict(json.loads(text))


def with_columns(definition: ResponseSet, columns, df: pd.DataFrame | None = None,
                 labels: dict | None = None, value_labels: dict | None = None) -> ResponseSet:
    """The definition for these columns. An answer keeps its label and number as
    long as its column (or code) stays; new ones are labelled from the variable
    labels or value labels, or with the name of the column or the code."""
    columns = tuple(dict.fromkeys(map(str, columns)))
    labels, value_labels = labels or {}, value_labels or {}
    if definition.kind == DICHOTOMY:
        old = {answer.column: answer for answer in definition.answers}
        kept = {column: old[column] for column in columns if column in old}
        numbers = iter(number for number in range(1, 10_000)
                       if str(number) not in {answer.code for answer in kept.values()})
        own = _own_labels(columns, labels)
        answers = tuple(kept.get(column) or Answer(str(next(numbers)), own[column], column)
                        for column in columns)
    else:
        names, found = {}, {}
        for column in columns:
            names.update({code_text(code): " ".join(str(label).split()) for code, label in
                          (value_labels.get(column) or {}).items()})
            if df is not None and column in df.columns:
                found.update(counted(df[column]))
        old = {answer.code: answer for answer in definition.answers}
        used = {code for code in (*found, *names)
                if code and code not in definition.missing}
        answers = tuple(old.get(code) or Answer(code, names.get(code, code))
                        for code in sorted(used, key=_code_order))
    none = definition.none_answer
    return replace(definition, columns=columns, answers=answers,
                   none_answer=none if none in {a.code for a in answers} else "")


def _own_labels(columns, labels) -> dict[str, str]:
    """{column: what is its own}: *Radio* of ``Which media? [Radio]``, the part
    that the labels (or the names) of the other columns do not share."""
    several = {column: " ".join(str(labels.get(column) or column).split()) for column in columns}
    if len(several) < 2:
        return several
    start = _common_start(list(several.values()))
    own = {column: label[len(start):].strip(" :–—-_./|") for column, label in several.items()}
    while all(own.values()) and len({text[-1] for text in own.values()}) == 1:
        sign = next(iter(own.values()))[-1]
        opening = {"]": "[", ")": "("}.get(sign)
        if sign.isalnum() or opening and any(
                text.count(sign) <= text.count(opening) for text in own.values()):
            break                       # "Social networks (X)" keeps its bracket
        own = {column: text[:-1].strip() for column, text in own.items()}
    return {column: own[column] or several[column] for column in several}


def _common_start(texts: list[str]) -> str:
    """The words, brackets and separators that all texts begin with. A word is
    not cut: "Radio" and "Radar" share nothing."""
    first, last = min(texts), max(texts)
    size = next((i for i, (a, b) in enumerate(zip(first, last)) if a != b), len(first))
    while size and first[size - 1].isalnum():
        size -= 1
    return first[:size]


# ------------------------------------------------------------------- its codes
def _asked(df: pd.DataFrame, rule: dict | None) -> np.ndarray:
    """Whether each person was asked. An empty cell in the deciding column
    counts as not asked, as in a questionnaire that did not show the question."""
    if not rule:
        return np.ones(len(df), dtype=bool)
    column, operator, value = df[rule["column"]], rule["operator"], rule["value"]
    if operator in ("greater", "less"):
        numbers = pd.to_numeric(column, errors="coerce").to_numpy(dtype=float)
        with np.errstate(invalid="ignore"):
            return numbers > float(value) if operator == "greater" else numbers < float(value)
    codes = codes_of(column)
    wanted = {code_text(v) for v in (value if isinstance(value, (list, tuple)) else [value])}
    if operator == "not_equals":
        return ((codes != "") & ~codes.isin(wanted)).to_numpy()
    if operator in ("equals", "in"):
        return codes.isin(wanted).to_numpy()
    raise ValueError(f"Unknown rule for who was asked: {operator}")


def unknown_codes(df: pd.DataFrame, definition: ResponseSet) -> dict[str, dict[str, int]]:
    """{column: {code: how often}} of the codes the definition does not know,
    among the people who were asked."""
    present = [column for column in definition.columns if column in df.columns]
    asked = _asked(df, definition.asked) if not definition.asked or \
        definition.asked["column"] in df.columns else np.ones(len(df), dtype=bool)
    if definition.kind == DICHOTOMY:
        if definition.selected == ANYTHING:
            return {}
        known = {"", definition.selected, definition.unselected, *definition.missing}
    else:
        known = {"", *definition.missing, *(answer.code for answer in definition.answers)}
    found = {}
    for column in present:
        other = {code: n for code, n in counted(df.loc[asked, column]).items() if code not in known}
        if other:
            found[column] = other
    return found


def problems(definition: ResponseSet, df: pd.DataFrame | None) -> list[tuple[str, dict]]:
    """What keeps the question from being counted: (text key, values), in the
    order in which to settle it. The texts are in ``workspace_text``."""
    d, found = definition, []
    if not NAME.fullmatch(d.name or ""):
        found.append(("answers.need.name", {}))
    if not d.label.strip():
        found.append(("answers.need.label", {}))
    if len(d.columns) < 2:
        found.append(("answers.need.columns", {}))
        return found
    if len(d.columns) > MAX_COLUMNS or len(d.answers) > MAX_ANSWERS:
        found.append(("answers.need.fewer", {"count": MAX_COLUMNS}))
    if df is not None:
        gone = [name for name in d.used_columns() if name not in df.columns]
        if gone:
            found.append(("answers.need.present", {"names": ", ".join(gone)}))
            return found
    if d.asked and d.asked.get("operator") == "in" and not d.asked.get("value"):
        found.append(("answers.need.asked", {"name": d.asked["column"]}))
    if d.kind == DICHOTOMY:
        if not d.selected:
            found.append(("answers.need.selected", {}))
        elif d.selected in (d.unselected, *d.missing):
            found.append(("answers.need.two_codes", {"code": d.selected}))
        elif d.unselected and d.unselected in d.missing:
            found.append(("answers.need.two_codes", {"code": d.unselected}))
    elif not d.answers:
        found.append(("answers.need.answers", {}))
    labels = [answer.label.strip() for answer in d.answers]
    if any(not label for label in labels):
        found.append(("answers.need.labels", {}))
    elif len(seen := [look(label).casefold() for label in labels]) > len(set(seen)):
        twice = next(label for label, key in zip(labels, seen) if seen.count(key) > 1)
        found.append(("answers.need.distinct", {"label": twice}))
    if not d.counted_answers():
        found.append(("answers.need.answers", {}))
    if df is not None and d.selected:
        other = unknown_codes(df, d)
        if other:
            found.append(("answers.need.codes", {"codes": "; ".join(
                f"{column}: " + ", ".join(f"{code} (n = {n})" for code, n in codes.items())
                for column, codes in other.items())}))
    return found


# ------------------------------------------------------------------- the count
@dataclass(frozen=True)
class Tally:
    """Everyone in the table, in one group each, and what they selected."""

    rows: int
    not_asked: int
    no_answer: int
    incomplete: int                 # left out, or counted (``partial``): see counted_partial
    nothing: int                    # answered, and nothing was selected
    selecting: int                  # selected at least one answer
    counts: tuple[int, ...]         # people per answer, in the order of the answers
    counted_partial: int = 0        # incomplete, with the empty cells as "not selected"
    repeated: int = 0               # categories: people who gave one answer twice
    contradictory: int = 0          # "None of these" together with an answer
    unasked: int = 0                # not asked, and there is an answer all the same

    @property
    def asked(self) -> int:
        return self.rows - self.not_asked

    @property
    def answered(self) -> int:
        return self.nothing + self.selecting

    @property
    def responses(self) -> int:
        return sum(self.counts)

    def base(self, which: str) -> int:
        if which not in BASES:
            raise ValueError(f"Unknown base: {which}")
        return getattr(self, which)


def indicators(df: pd.DataFrame, definition: ResponseSet) -> tuple[np.ndarray, np.ndarray, dict]:
    """(who selected what, each person's group, notes): a matrix of people by
    counted answers, True where the answer was selected; the group constants of
    this module; and the numbers of ``Tally`` that only the cells show."""
    d = definition
    asked = _asked(df, d.asked)
    codes = [codes_of(df[column]).to_numpy(dtype=object) for column in d.columns]
    answers = d.counted_answers()
    rows, notes = len(df), {}
    if d.kind == DICHOTOMY:
        by_column = dict(zip(d.columns, codes))
        cells = np.column_stack([by_column[a.column] for a in d.answers]) if rows else \
            np.empty((0, len(d.answers)), dtype=object)
        blank = cells == ""
        void = np.isin(cells, d.missing) if d.missing else np.zeros(cells.shape, dtype=bool)
        chosen = ~blank & ~void & (cells != d.unselected) if d.selected == ANYTHING else \
            cells == d.selected
        gap = blank | void if d.unselected else void      # cells without an answer to them
        wholly = (blank | void).all(axis=1)               # no code at all
        partly = gap.any(axis=1) & ~wholly
        none_column = np.array([a.code == d.none_answer for a in d.answers], dtype=bool)
        said_none = chosen[:, none_column].any(axis=1)
        picked = chosen[:, ~none_column]
    else:
        cells = np.column_stack(codes) if rows else np.empty((0, len(codes)), dtype=object)
        void = np.isin(cells, d.missing) if d.missing else np.zeros(cells.shape, dtype=bool)
        each = [cells == a.code for a in answers]
        picked = np.column_stack([hit.any(axis=1) for hit in each]) if rows else \
            np.empty((0, len(answers)), dtype=bool)
        twice = np.column_stack([hit.sum(axis=1) > 1 for hit in each]).any(axis=1) if rows else \
            np.zeros(0, dtype=bool)
        notes["repeated"] = int((twice & asked).sum())
        said_none = (cells == d.none_answer).any(axis=1) if d.none_answer else \
            np.zeros(rows, dtype=bool)
        wholly = ((cells == "") | void).all(axis=1)
        partly = np.zeros(rows, dtype=bool)               # fewer mentions than columns is no gap
    some = picked.any(axis=1)
    partly &= some | ~said_none                           # "None of these" says it all
    explicit = void.any(axis=1)                           # "don't know" is not "nothing"
    group = np.where(some, SELECTING, NOTHING)
    silent = ~some & ~said_none
    if d.nothing == "missing":
        group = np.where(silent & ~wholly, NO_ANSWER, group)
    if d.empty == "missing":
        group = np.where(wholly, NO_ANSWER, group)
    else:
        group = np.where(wholly & explicit, NO_ANSWER, group)
    if d.partial == "exclude":
        group = np.where(partly, INCOMPLETE, group)
    else:
        notes["counted_partial"] = int((partly & asked).sum())
    group = np.where(asked, group, NOT_ASKED)
    notes["contradictory"] = int((some & said_none & (group == SELECTING)).sum())
    notes["unasked"] = int((some & ~asked).sum())
    picked = picked & (group == SELECTING)[:, None]
    return picked, group, notes


def tally(df: pd.DataFrame, definition: ResponseSet) -> Tally:
    picked, group, notes = indicators(df, definition)
    number = {key: int((group == key).sum())
              for key in (NOT_ASKED, NO_ANSWER, INCOMPLETE, NOTHING, SELECTING)}
    return Tally(len(df), number[NOT_ASKED], number[NO_ANSWER], number[INCOMPLETE],
                 number[NOTHING], number[SELECTING],
                 tuple(int(n) for n in picked.sum(axis=0)), **notes)


# The people of each base (:meth:`Tally.base`).
IN_BASE = {"answered": (NOTHING, SELECTING), "selecting": (SELECTING,),
           "asked": (NO_ANSWER, INCOMPLETE, NOTHING, SELECTING)}


@dataclass(frozen=True)
class GroupCount:
    """The people of one group that are in the base, and what they selected."""

    label: str
    people: int
    nothing: int                    # answered, and nothing was selected
    counts: tuple[int, ...]         # people per answer, in the order of the answers


def group_labels(column: pd.Series, labels: dict | None = None) -> dict[str, str]:
    """The name of each code of a grouping variable, in the order of the
    codes: its label, with the code (or its number) where two look the same."""
    labels = labels or {}
    codes = sorted((code for code in counted(column) if code), key=_code_order)
    names = {code: str(labels.get(code) or code).strip() for code in codes}
    seen = [look(name) for name in names.values()]
    return {code: name if seen.count(look(name)) == 1 else
            f"{name} ({code})" if look(code) != look(name) else f"{name} [{number}]"
            for number, (code, name) in enumerate(names.items(), 1)}


def group_counts(df: pd.DataFrame, definition: ResponseSet, group: str, base: str,
                 labels: dict | None = None) -> tuple[list[GroupCount], int]:
    """(every group of the column ``group``, how many people of the base have
    no group). A group without anyone in the base is there with 0 people."""
    names = group_labels(df[group], labels)
    if len(names) > MAX_GROUPS:
        raise ValueError(f"“{group}” has {len(names)} different values; at most {MAX_GROUPS} "
                         "groups can stand side by side.")
    picked, state, _ = indicators(df, definition)
    inside = np.isin(state, IN_BASE[base])
    codes = codes_of(df[group]).to_numpy(dtype=object)
    found = [GroupCount(name, int((here := inside & (codes == code)).sum()),
                        int((here & (state == NOTHING)).sum()),
                        tuple(int(n) for n in picked[here].sum(axis=0)))
             for code, name in names.items()]
    return found, int((inside & (codes == "")).sum())


# --------------------------------------------------------------- a suggestion
# Pairs of codes that questionnaires write for "selected" and "not selected".
PAIRS = (("1", "0"), ("Yes", "No"), ("yes", "no"), ("TRUE", "FALSE"), ("True", "False"),
         ("Checked", "Unchecked"), ("Selected", "Not selected"), ("Y", "N"),
         ("Jā", "Nē"), ("jā", "nē"), ("Да", "Нет"), ("да", "нет"), ("1", "2"))


def dichotomy_codes(columns) -> tuple[str, str] | None:
    """(selected, not selected) that fits every column, or None. One lone code
    beside empty cells is "selected", and an empty cell "not selected"."""
    seen = [set(counted(column)) - {""} for column in columns]
    every = set().union(*seen) if seen else set()
    if not every:
        return None
    for selected, unselected in PAIRS:
        if every <= {selected, unselected} and selected in every and unselected in every:
            return selected, unselected
    if every <= {"1"} or len(every) == 1 and next(iter(every)) in {pair[0] for pair in PAIRS}:
        return next(iter(every)), ""
    # One text per column, its own label: "Radio" in the column of the radio.
    if all(len(codes) == 1 for codes in seen) and len(every) == len(seen) and \
            all(not _number(code) for code in every):
        return ANYTHING, ""
    return None


def _number(code: str) -> bool:
    try:
        float(code)
        return True
    except ValueError:
        return False


def _stem(name: str) -> str:
    """What the names of one question share: ``q5`` of ``q5_3``, the question
    of ``Which media? [Radio]``."""
    for pattern in (r"(.+?)\s*[\[(].+[\])]", r"(.+?)(?: [-–—|/] |: ).+", r"(.+)[ _.\-][^ _.\-]+",
                    r"(.*[^\W\d_])\d+", r"(.*\d)[^\W\d_]"):
        match = re.fullmatch(pattern, name)
        if match:
            return match[1]
    return ""


def propose(df: pd.DataFrame, labels: dict | None = None, taken=()) -> list[ResponseSet]:
    """Neighbouring columns that look like one question with several answers:
    their names have one beginning, and their cells the codes of a dichotomy or
    fewer and fewer codes from one list. Only suggestions: twenty right-or-wrong
    items of a test look the same."""
    labels, taken = labels or {}, set(taken)
    names = [str(name) for name in df.columns]
    found, at = [], 0
    while at < len(names):
        stem, end = _stem(names[at]), at + 1
        if stem and names[at] not in taken:
            while end < len(names) and _stem(names[end]) == stem and names[end] not in taken:
                end += 1
        group = names[at:end]
        if len(group) >= 2 and len(group) <= MAX_COLUMNS:
            made = _suggest(df, group, stem, labels)
            if made is not None:
                found.append(made)
        at = end
    return found


def common_name(columns, labels: dict | None = None) -> str:
    """The beginning that the names of these columns share (``q5``), or ""."""
    stems = {_stem(str(name)) for name in columns}
    return next(iter(stems)) if len(stems) == 1 else ""


def _suggest(df, group, stem, labels) -> ResponseSet | None:
    question = question_of(group, labels)       # if not, the researcher writes it
    name = identifier(stem, ())
    pair = dichotomy_codes([df[column] for column in group])
    if pair is not None:
        made = ResponseSet(name, question, DICHOTOMY, selected=pair[0], unselected=pair[1])
        return with_columns(made, group, df, labels)
    codes = [codes_of(df[column]) for column in group]
    filled = [int((column != "").sum()) for column in codes]
    every = set().union(*(set(column.unique()) for column in codes)) - {""}
    # Mentions: from one list, later ones rarer, and hardly ever the same twice.
    if not 3 <= len(every) <= MAX_ANSWERS or filled != sorted(filled, reverse=True) or \
            filled[-1] >= filled[0] or filled[0] == 0:
        return None
    rows = pd.concat(codes, axis=1).to_numpy(dtype=object)
    several = [[code for code in row if code] for row in rows]
    several = [row for row in several if len(row) > 1]
    if not several or sum(len(set(row)) < len(row) for row in several) > 0.05 * len(several):
        return None
    return with_columns(ResponseSet(name, question, CATEGORY), group, df, labels)


def question_of(group, labels: dict | None = None) -> str:
    """The question itself, if the labels of the columns begin with it."""
    group, labels = [str(column) for column in group], labels or {}
    several = [str(labels.get(column) or "") for column in group]
    if not all(several):
        several = list(group)
    start = _common_start(several).strip(" :–—-_./|[(")
    return start if len(start) > 2 and not NAME.fullmatch(start) else ""


def identifier(text: str, taken) -> str:
    """A name for a set or a column: letters, digits and underscores."""
    import unicodedata

    plain = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii")
    plain = re.sub(r"\W+", "_", plain).strip("_")[:40].strip("_") or "answers"
    if not plain[0].isalpha():
        plain = f"q_{plain}"
    name, number, used = plain, 2, {str(t).casefold() for t in taken}
    while name.casefold() in used:
        name, number = f"{plain}_{number}", number + 1
    return name


# --------------------------------------------------- all answers in one cell
SEPARATORS = (";", ",", "|", "\n")
SPLIT = "split_answers"             # the kind of this step in the data's history


def _once(parts) -> list[str]:
    """The answers of a cell without empty ones and repetitions. Spaces around
    an answer belong to the separator; those in it are a part of the answer."""
    return list(dict.fromkeys(filter(None, (part.strip() for part in parts))))


def _parts(cell, separator: str) -> list[str] | None:
    """The answers of one cell; None: the cell is empty. A list as this program
    wrote it before D42 (``["Radio", "TV"]``) is read as a list. A separator
    inside brackets does not separate: ``Social networks (Facebook, X)``."""
    if code_text(cell) == "":
        return None
    text = str(cell).strip()
    if text.startswith("[") and text.endswith("]"):
        try:
            found = json.loads(text)
        except ValueError:
            found = None
        if isinstance(found, list) and all(isinstance(part, str) for part in found):
            return _once(found)
    parts, depth, start = [], 0, 0
    for at, sign in enumerate(text):
        depth += (sign in "([") - (sign in ")]" and depth > 0)
        if sign == separator and not depth:
            parts.append(text[start:at])
            start = at + 1
    parts.append(text[start:])
    return _once(parts)


def answers_in(column: pd.Series, separator: str) -> dict[str, int]:
    """{answer: how many people gave it}, in the order of the alphabet."""
    found: dict[str, int] = {}
    for cell in column:
        for part in _parts(cell, separator) or ():
            found[part] = found.get(part, 0) + 1
    return {part: found[part] for part in sorted(found, key=lambda text: (text.casefold(), text))}


def written_ways(column: pd.Series, separator: str) -> dict[str, list[str]]:
    """{the usual form: every form} of the answers that are written in ways
    which a reader cannot tell apart: with two spaces, with one that does not
    break. The usual form is the most frequent one."""
    found = answers_in(column, separator)
    ways: dict[str, list[str]] = {}
    for answer in found:
        ways.setdefault(look(answer), []).append(answer)
    # Of forms that are as frequent, the one that is written as it looks.
    return {max(forms, key=lambda form: (found[form], form == look(form))): forms
            for forms in ways.values() if len(forms) > 1}


def splittable(df: pd.DataFrame) -> dict[str, str]:
    """{column: separator} of the text columns whose cells look like lists of
    answers from one short list."""
    found = {}
    for name in df.columns:
        column = df[name]
        if pd.api.types.is_numeric_dtype(column) or pd.api.types.is_datetime64_any_dtype(column):
            continue
        cells = [str(cell) for cell in column.dropna() if str(cell).strip()]
        if len(cells) < 3:
            continue
        for separator in SEPARATORS:
            several = sum(len(_parts(cell, separator) or ()) > 1 for cell in cells)
            if several < 2 or several < 0.1 * len(cells):
                continue
            answers = answers_in(column, separator)
            if separator == "," and all(map(_number, answers)) and \
                    max(len(_parts(cell, separator) or ()) for cell in cells) < 3:
                continue                        # 1,5 is a number, not two answers
            given, different = sum(answers.values()), len(set(map(look, answers)))
            # Few answers, used again and again: not sentences with commas.
            if 2 <= different and len(answers) <= MAX_ANSWERS and different <= given / 3:
                found[str(name)] = separator
                break
    return found


def answer_columns(df: pd.DataFrame, column: str, chosen, labels, *, name: str = "",
                   label: str = "") -> tuple[pd.DataFrame, ResponseSet]:
    """The table with a 0/1 column for each of ``labels``, and the definition
    of the question. ``chosen``: for each row the places of the answers that
    were given, or None for no answer. An answer is its place in the list and
    nothing else: two that look the same are two. The source column stays as
    it is."""
    chosen, labels = list(chosen), told_apart(labels)
    if len(chosen) != len(df):
        raise ValueError("The answers and the rows of the table do not belong together.")
    if not 2 <= len(labels) <= MAX_ANSWERS:
        raise ValueError(f"The cells of {column} hold {len(labels)} different answers; a question "
                         f"needs 2–{MAX_ANSWERS}.")
    taken = {str(existing) for existing in df.columns}
    stem, made = identifier(name or column, ()), []
    for number in range(1, len(labels) + 1):
        made.append(identifier(f"{stem}_{number}", taken | set(made)))
    frame = df.copy()
    for place, new in enumerate(made):
        frame[new] = pd.Series([np.nan if places is None else float(place in places)
                                for places in chosen], index=df.index, dtype=float)
    return frame, ResponseSet(
        stem, label or column, DICHOTOMY, tuple(made),
        tuple(Answer(str(number), text, new)
              for number, (new, text) in enumerate(zip(made, labels), start=1)))


def split_answers(df: pd.DataFrame, column: str, separator: str, *, name: str = "",
                  label: str = "", answers=None, together: bool | None = None,
                  ) -> tuple[pd.DataFrame, dict, ResponseSet]:
    """:func:`answer_columns` of a text column with several answers in a cell,
    and the record of this step for the data's history. A person with an empty
    cell has empty cells: no answer, not "nothing".

    ``together``: answers that are written in ways which look the same are one
    answer (True, and the record says which forms were joined) or not (False).
    It is a decision about the data, so without one it is refused."""
    if column not in df.columns:
        raise ValueError(f"Unknown variable: {column}")
    joined: dict[str, str] = {}
    if answers is None:
        listed, ways = list(answers_in(df[column], separator)), written_ways(df[column], separator)
        if ways and together is None:
            form, forms = next(iter(ways.items()))
            raise ValueError(f"{len(forms)} answers of {column} look the same: “{form}”. Say whether "
                             "they are one answer.")
        if together:
            joined = {form: usual for usual, forms in ways.items() for form in forms if form != usual}
            listed = [answer for answer in listed if answer not in joined]
    else:
        listed = list(dict.fromkeys(map(str, answers)))
    places = {answer: place for place, answer in enumerate(listed)}
    places.update({form: places[usual] for form, usual in joined.items()})
    cells = [_parts(cell, separator) for cell in df[column]]
    other = sorted({part for parts in cells for part in parts or ()} - set(places))
    if other:
        raise ValueError("Not in the list of answers: " + ", ".join(other[:5]))
    frame, definition = answer_columns(
        df, column, [None if parts is None else {places[part] for part in parts} for parts in cells],
        listed, name=name, label=label)
    record = {"kind": SPLIT, "params": {"column": column, "separator": separator,
                                        "answers": {a.column: a.label for a in definition.answers},
                                        **({"joined": joined} if joined else {})},
              "output_columns": list(definition.columns)}
    return frame, record, definition


# ------------------------------------------------------------ as it is stored
def describe(definition: ResponseSet) -> str:
    """The definition in one line, for the appendix of a report: what a reader
    needs to count the same again."""
    d = definition
    if d.kind == DICHOTOMY:
        parts = [", ".join(f"{a.column} = {a.label}" for a in d.answers),
                 f"selected {'any entry' if d.selected == ANYTHING else d.selected}, "
                 f"not selected {d.unselected or 'empty cell'}"]
    else:
        parts = [f"mentions in {', '.join(d.columns)}",
                 ", ".join(f"{a.code} = {a.label}" for a in d.answers)]
    if d.missing:
        parts.append(f"no answer {', '.join(d.missing)}")
    if d.none_answer:
        parts.append(f"none of the others: {d.none_label()}")
    if d.kind == DICHOTOMY and d.unselected:
        parts += [f"nothing selected: {'no answer' if d.nothing == 'missing' else 'answered'}",
                  f"incomplete: {'left out' if d.partial == 'exclude' else 'empty = not selected'}"]
    parts.append(f"empty row: {'no answer' if d.empty == 'missing' else 'nothing selected'}")
    if d.asked:
        value = d.asked["value"]
        value = ", ".join(map(str, value)) if isinstance(value, (list, tuple)) else value
        parts.append(f"asked if {d.asked['column']} {d.asked['operator'].replace('_', ' ')} {value}")
    return f"{d.name} ({'; '.join(parts)})"


def register_json(definitions) -> dict:
    return {"format": FORMAT, "sets": [definition.to_dict() for definition in definitions]}


def register_from_json(stored: dict | None) -> list[ResponseSet]:
    """The questions of a project; one that this version cannot read is left
    out here and stays in the project's log."""
    found = []
    for data in (stored or {}).get("sets") or ():
        try:
            found.append(ResponseSet.from_dict(data))
        except (KeyError, TypeError, ValueError):
            continue
    return found


# ----------------------------------------------------------------- the analysis
def analyze(df: pd.DataFrame, definition: ResponseSet, *, base: str = "answered",
            order: str = "listed", group: str | None = None, labels: dict | None = None,
            compare: str = "none", adjust: str = "holm"):
    """The frequencies of a question with several answers as a
    :class:`stat_results.StructuredResult`; for each group of the column
    ``group`` too, named by ``labels`` (its codes' labels). ``compare``: test
    the groups as well (``response_tests``, docs D55), else describe them."""
    from stat_results import Quantity, StructuredResult, Table, _provenance

    if base not in BASES or order not in ORDERS:
        raise ValueError(f"Unknown base or order: {base}, {order}")
    _refuse(definition, df)
    found = tally(df, definition)
    people = found.base(base)
    if people == 0:
        raise ValueError("Nobody answered this question in this table.")
    answers = list(zip(definition.counted_answers(), found.counts))
    if order == "frequency":                    # the order of the question among equals
        answers.sort(key=lambda pair: -pair[1])
    quantities = [
        Quantity("respondents", "Respondents in the base", people, integer=True),
        Quantity("responses", "Selected answers in total", found.responses, integer=True),
        Quantity("mean", "Answers per respondent, mean", found.responses / people)]
    more, rows = [], []

    def share(count: int) -> tuple[float, float, float]:
        low, high = wilson(count, people)
        return 100 * count / people, 100 * low, 100 * high

    for answer, count in answers:
        percent, low, high = share(count)
        quantities.append(Quantity(
            f"respondents:{answer.code}", f"{answer.label}, % of respondents", percent,
            ci_low=low, ci_high=high, ci_level=0.95, ci_method="Wilson score interval", digits=1))
        more.append(Quantity(f"n:{answer.code}", f"{answer.label}, n", count, integer=True))
        of_responses = "—"
        if found.responses:                     # else there is nothing to share
            part = 100 * count / found.responses
            of_responses = f"{part:.1f}"
            more.append(Quantity(f"responses:{answer.code}", f"{answer.label}, % of responses",
                                 part, digits=1))
        rows.append((answer.label, str(count), of_responses, f"{percent:.1f}",
                     f"[{low:.1f}, {high:.1f}]"))
    rows.append(("Total", str(found.responses), "100.0" if found.responses else "—",
                 f"{100 * found.responses / people:.1f}", "—"))
    if found.nothing and base != "selecting":
        percent, low, high = share(found.nothing)
        more.append(Quantity("nothing", "Nothing selected, % of respondents", percent, ci_low=low,
                             ci_high=high, ci_level=0.95, ci_method="Wilson score interval",
                             digits=1))
        rows.append(("Nothing selected", str(found.nothing), "—", f"{percent:.1f}",
                     f"[{low:.1f}, {high:.1f}]"))
    counted_rows = _people(found, definition, base)
    more += [Quantity(key, label, n, integer=True) for key, label, n in counted_rows]
    title = f"Answers to “{definition.label}”"
    tables = (Table(title, ("Answer", "n", "% of responses", "% of respondents",
                            "Individual 95% CI"), tuple(rows)),
              Table("Who is counted", ("Respondents", "n"),
                    tuple((label, str(n)) for _, label, n in counted_rows)))
    inputs = {"set": definition.name, "question": definition.label,
              "columns": list(definition.columns), "definition": definition.to_json(),
              "base": base, "order": order}
    notes = _notes(found, definition, base)
    if group:
        by_group = _by_group(df, definition, group, base, labels, answers, found)
        title = f"Answers to “{definition.label}”, by “{group}”"
        tables, more = (*tables, *by_group["tables"]), more + by_group["quantities"]
        inputs |= {"group": group, "groups": by_group["groups"]}
        if compare != "none":
            from response_tests import compare as compare_groups

            tested = compare_groups(df, definition, group, base, group_labels(df[group], labels),
                                    method=compare, adjust=adjust)
            by_group["notes"][0] = by_group["notes"][0].removesuffix(" " + GROUPS_DESCRIBED)
            tables, more = (*tables, *tested["tables"]), more + tested["quantities"]
            by_group["notes"] += tested["notes"]
            inputs |= tested["inputs"]
        notes[-1:] = [*by_group["notes"], notes[-1]]
    elif compare != "none":
        raise ValueError("Choose the variable whose groups are compared.")
    return StructuredResult(
        "multiple_response", title,
        # Of those who were asked: nobody else could have answered.
        {"n_total": found.asked, "n_used": found.answered, "rows": found.rows}, inputs,
        tuple(quantities), diagnostics=tuple(more), warnings=tuple(notes), tables=tables,
        provenance=_provenance())


def _by_group(df, definition, group: str, base: str, labels, answers, found: Tally) -> dict:
    """The same description for each group: percentages side by side, every
    number with its interval in a table of its own, and what to know of them.
    ``answers``: (answer, number of people) of all, in the order shown."""
    from stat_results import Quantity, Table

    every, without = group_counts(df, definition, group, base, labels)
    groups, people = [g for g in every if g.people], found.base(base)
    if not groups:
        raise ValueError(f"Nobody in the base has a value of “{group}”.")
    place = {a.code: at for at, a in enumerate(definition.counted_answers())}
    lines = [(a.label, a.code, [g.counts[place[a.code]] for g in groups], total)
             for a, total in answers]
    if found.nothing and base != "selecting":
        lines.append(("Nothing selected", "nothing", [g.nothing for g in groups], found.nothing))
    quantities = [Quantity(f"by:{number}", f"{g.label}, respondents in the base", g.people,
                           integer=True) for number, g in enumerate(groups)]
    side, each = [], []
    for label, code, counts, total in lines:
        cells = []
        for number, (g, count) in enumerate(zip(groups, counts)):
            low, high = (100 * end for end in wilson(count, g.people))
            percent = 100 * count / g.people
            quantities += [
                Quantity(f"by:{number}:{code}", f"{label}, {g.label}, % of respondents", percent,
                         ci_low=low, ci_high=high, ci_level=0.95,
                         ci_method="Wilson score interval", digits=1),
                Quantity(f"by:{number}:{code}:n", f"{label}, {g.label}, n", count, integer=True)]
            cells.append(f"{percent:.1f}")
            each.append((label, g.label, str(count), f"{percent:.1f}", f"[{low:.1f}, {high:.1f}]"))
        side.append((label, *cells, f"{100 * total / people:.1f}"))
    tables = [Table(f"Answers by “{group}”: numbers and intervals",
                    ("Answer", "Group", "n", "% of respondents", "Individual 95% CI"),
                    tuple(each))]
    if len(groups) <= IN_COLUMNS:
        size = ("Respondents, n", *(str(g.people) for g in groups), str(people))
        tables.insert(0, Table(f"Answers by “{group}”, % of respondents",
                               ("Answer", *(g.label for g in groups), "All"), (size, *side)))
    notes = [f"Groups of “{group}”: {len(groups)}. The percentages of a group are of its own "
             f"respondents. {GROUPS_DESCRIBED}"]
    if without:
        notes.append(f"No group in “{group}”: n = {without}. They are counted among all, not in a "
                     "group.")
    few = [f"{g.label} (n = {g.people})" for g in groups if g.people < FEW]
    if few:
        notes.append(f"Fewer than {FEW} respondents in: {', '.join(few)}. One person changes a "
                     f"percentage there by more than {100 // FEW} points.")
    empty = [g.label for g in every if not g.people]
    if empty:
        notes.append(f"Nobody in the base, left out: {', '.join(empty)}.")
    return {"tables": tables, "quantities": quantities, "notes": notes,
            "groups": [g.label for g in groups]}


def interpretation(result) -> list[str]:
    """What the numbers say, in three sentences: which answers were selected
    most often, how many a person selected, and what they do not show."""
    shares = sorted((q for q in result.quantities if q.key.startswith("respondents:") and q.value),
                    key=lambda q: -q.value)[:3]
    found = []
    if shares:
        listed = ", ".join(f"{q.label.removesuffix(', % of respondents')} ({q.value:.1f}%)"
                           for q in shares)
        found.append(f"Selected most often, as a percentage of respondents: {listed}.")
    found.append(f"A respondent selected {result.quantity('mean').value:.2f} answers on average.")
    found.append("The numbers describe the people in this table. They do not say why an answer was "
                 "selected, and differences between answers were not tested.")
    if result.inputs.get("compare", "none") != "none":
        from response_tests import sentences

        found += sentences(result)
    elif result.inputs.get("group"):
        found.append(GROUPS_DESCRIBED)
    return found


def _refuse(definition: ResponseSet, df: pd.DataFrame) -> None:
    """An error in words for a definition that cannot be counted; the page says
    it in the researcher's language before (:func:`problems`)."""
    found = [key for key, _ in problems(definition, df)]
    if "answers.need.codes" in found:
        other = unknown_codes(df, definition)
        raise ValueError("Codes that the question does not know: " + "; ".join(
            f"{column}: {', '.join(codes)}" for column, codes in other.items())
            + ". Say what they mean first.")
    if found:
        raise ValueError("The question is not fully defined: " + ", ".join(
            key.rsplit(".", 1)[1] for key in found))


def _people(found: Tally, definition: ResponseSet, base: str) -> list[tuple[str, str, int]]:
    """(key, label, number): how the people of the table come to the base."""
    rows = [("rows", "Rows in the data", found.rows)]
    if definition.asked:
        rows += [("not_asked", "Not asked", found.not_asked), ("asked", "Asked", found.asked)]
    rows.append(("no_answer", "No answer", found.no_answer))
    if found.incomplete:
        rows.append(("incomplete", "Incomplete answer, left out", found.incomplete))
    rows += [("answered", "Answered the question", found.answered),
             ("nothing_selected", "of these, nothing selected", found.nothing),
             ("selecting", "of these, at least one answer", found.selecting)]
    return rows


def _notes(found: Tally, definition: ResponseSet, base: str) -> list[str]:
    """What the numbers rest on, in the order in which a reader needs it."""
    people = found.base(base)
    notes = [f"Base of the percentages of respondents: n = {people}, " + {
        "answered": "everyone who answered the question, those who selected nothing included.",
        "selecting": "everyone who selected at least one answer.",
        "asked": "everyone who was asked, those without an answer included."}[base]]
    notes.append("One person can select several answers, so the percentages of respondents can add "
                 "up to more than 100%; the percentages of responses add up to 100%.")
    if found.no_answer:
        notes.append(f"No answer: n = {found.no_answer}. An answer that was not selected is not a "
                     "missing answer; these people gave none at all.")
    if found.incomplete:
        notes.append(f"Incomplete, left out: n = {found.incomplete}. There is a code for some "
                     "answers and none for others.")
    if found.counted_partial:
        notes.append(f"Incomplete, counted: n = {found.counted_partial}. The answers without a code "
                     "were counted as not selected.")
    if definition.nothing == "missing" and definition.kind == DICHOTOMY and definition.unselected:
        notes.append("People with “not selected” for every answer were counted as no answer.")
    if definition.empty == "none":
        notes.append("People without any code were counted as having selected nothing.")
    if found.unasked:
        notes.append(f"Not asked, but with an answer in the data: n = {found.unasked}. They were not "
                     "counted; check the rule for who was asked.")
    if found.contradictory:
        notes.append(f"“{definition.none_label()}” together with another answer: "
                     f"n = {found.contradictory}. The other answers were counted.")
    if found.repeated:
        notes.append(f"The same answer given twice by one person: n = {found.repeated}. It was "
                     "counted once.")
    notes.append("The intervals are Wilson score intervals, one for each percentage of "
                 "respondents. They hold for a random sample and do not correct for people who "
                 "did not take part or did not answer.")
    return notes
