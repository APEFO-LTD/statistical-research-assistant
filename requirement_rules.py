"""What a guide asks for, as data a person can check (docs D54).

A *source* is a document the researcher added, or a list written by hand. A
*rule* is one thing it asks for: the kind of rule, a value where there is one,
and beside it always the document's own words and their place. The two are kept
apart: what the program made of a sentence can be wrong, the sentence cannot.

A rule is *proposed* until the researcher confirms it, corrects it, rejects it
or puts it off. Nothing here confirms one, and a proposal never reaches a
report. Doubts are said in words; there is no score, because none was measured.

What is read from a file is somebody else's text. It is measured and checked
field by field, and it can only become one of the kinds and values below.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import re
from typing import Any
import uuid

FORMATTING, STATISTICS, TABLES, STRUCTURE, INTEGRITY = GROUPS = (
    "formatting", "statistics", "tables", "structure", "integrity")
REQUIRED, RECOMMENDED, OPTIONAL, EXAMPLE, CONDITIONAL, UNCERTAIN = STRENGTHS = (
    "required", "recommended", "optional", "example", "conditional", "uncertain")
PROPOSED, CONFIRMED, REJECTED, DEFERRED = STATES = (
    "proposed", "confirmed", "rejected", "deferred")
IS, AT_LEAST, AT_MOST, BETWEEN, ONE_OF, NOT = RELATIONS = (
    "is", "at_least", "at_most", "between", "one_of", "not")
# What a rule is about inside the work; a group and correlations are for a
# minimum sample, the abstract for a length.
PLACES = ("text", "headings", "tables", "figures", "captions", "footnotes", "references", "whole",
          "group", "correlation", "abstract")
WORKS = ("bachelor", "master", "doctoral", "qualification", "course", "article")
# Why a proposal needs a second look; ``req.doubt.<key>`` says it in words.
DOUBTS = ("plain", "ocr", "negation", "several", "unit", "unusual", "scope")
SOURCE_KINDS = ("pdf", "docx", "txt", "md", "manual", "programme", "file")
LEVELS = ("institution", "faculty", "programme", "supervisor", "journal", "organisation", "own")
NUMBER, CHOICE, NAMES, PARTS, WORDS = "number", "choice", "names", "parts", "words"

MOST_RULES, MOST_SOURCES = 2_000, 50
MOST_TEXT, MOST_NAME = 4_000, 300


@dataclass(frozen=True)
class Kind:
    """One thing a guide can ask for. ``value``: what a rule of this kind can
    say (a number, one of ``choices``, names, parts of a work) or nothing but
    its words; ``least`` and ``most``: between them a number is usual."""

    key: str
    group: str
    value: str = WORDS
    unit: str = ""
    choices: tuple[str, ...] = ()
    least: float = 0
    most: float = 0
    places: tuple[str, ...] = ("whole",)


PARTS_OF_A_WORK = ("title_page", "abstract", "contents", "introduction", "questions", "literature",
                   "methodology", "participants", "instruments", "results", "discussion",
                   "limitations", "conclusions", "references", "appendices")
PAGE_NUMBERS = tuple(f"{v}_{h}" for v in ("bottom", "top") for h in ("center", "right", "left"))
_TEXT = ("text", "headings", "tables", "figures", "captions", "footnotes", "references")

KINDS: dict[str, Kind] = {kind.key: kind for kind in (
    Kind("font", FORMATTING, NAMES, places=_TEXT),
    Kind("font_size", FORMATTING, NUMBER, "pt", least=6, most=24, places=_TEXT),
    Kind("line_spacing", FORMATTING, NUMBER, "lines", least=1, most=3, places=_TEXT),
    Kind("paragraph_spacing", FORMATTING, NUMBER, "pt", least=0, most=36, places=_TEXT),
    Kind("first_line", FORMATTING, NUMBER, "mm", least=0, most=25, places=("text",)),
    Kind("alignment", FORMATTING, CHOICE, choices=("justify", "left"), places=("text",)),
    Kind("page_size", FORMATTING, CHOICE, choices=("a4", "a5", "letter")),
    Kind("orientation", FORMATTING, CHOICE, choices=("portrait", "landscape")),
    *(Kind(f"margin_{side}", FORMATTING, NUMBER, "mm", least=5, most=60)
      for side in ("left", "right", "top", "bottom")),
    Kind("page_number", FORMATTING, CHOICE, choices=PAGE_NUMBERS),
    Kind("headings", FORMATTING, places=("headings",)),
    Kind("decimals", STATISTICS, NUMBER, "decimals", least=0, most=4, places=("whole", "tables")),
    Kind("p_decimals", STATISTICS, NUMBER, "decimals", least=2, most=4),
    Kind("decimal_mark", STATISTICS, CHOICE, choices=("comma", "point")),
    Kind("leading_zero", STATISTICS, CHOICE, choices=("yes", "no")),
    Kind("p_notation", STATISTICS, CHOICE, choices=("exact", "threshold")),
    Kind("descriptives", STATISTICS),
    Kind("effect_size", STATISTICS),
    Kind("confidence_interval", STATISTICS),
    Kind("sample_size", STATISTICS),
    Kind("minimum_sample", STATISTICS, NUMBER, "people", least=5, most=2000,
         places=("whole", "group", "correlation")),
    Kind("assumptions", STATISTICS),
    Kind("reliability", STATISTICS),
    Kind("software", STATISTICS),
    Kind("table_title", TABLES, CHOICE, choices=("above", "below"), places=("tables",)),
    Kind("figure_title", TABLES, CHOICE, choices=("above", "below"), places=("figures",)),
    Kind("numbering", TABLES, CHOICE, choices=("continuous", "by_chapter"),
         places=("tables", "figures")),
    Kind("table_borders", TABLES, CHOICE, choices=("horizontal", "all"), places=("tables",)),
    Kind("figure_colours", TABLES, CHOICE, choices=("black_and_white", "colour"),
         places=("figures",)),
    Kind("correlation_table", TABLES, CHOICE, choices=("each_once", "full"), places=("tables",)),
    Kind("table_split", TABLES, CHOICE, choices=("whole", "may_continue"), places=("tables",)),
    Kind("references_in_text", TABLES, places=("tables", "figures")),
    Kind("parts", STRUCTURE, PARTS, choices=PARTS_OF_A_WORK),
    Kind("length", STRUCTURE, NUMBER, "pages", least=2, most=400),
    Kind("length_words", STRUCTURE, NUMBER, "words", least=50, most=150_000, places=("whole", "abstract")),
    Kind("length_signs", STRUCTURE, NUMBER, "signs", least=300, most=900_000, places=("whole", "abstract")),
    *(Kind(part, STRUCTURE) for part in PARTS_OF_A_WORK
      if part not in ("title_page", "contents", "introduction", "references")),
    Kind("citation_style", INTEGRITY, NAMES, places=("references",)),
    Kind("minimum_sources", INTEGRITY, NUMBER, "sources", least=3, most=300,
         places=("references",)),
    Kind("ai_use", INTEGRITY, CHOICE, choices=("disclose", "forbidden", "allowed")),
    Kind("ethics_approval", INTEGRITY),
    Kind("informed_consent", INTEGRITY),
    Kind("personal_data", INTEGRITY),
    Kind("plagiarism", INTEGRITY),
    *(Kind(f"other_{group}", group) for group in GROUPS),       # said in the document's words only
)}


class RequirementError(ValueError):
    """Data that is no rule, source or profile of this version."""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_id() -> str:
    return uuid.uuid4().hex


# --------------------------------------------------------------- checking
_ID = re.compile(r"[0-9a-f]{32}")
_SHA = re.compile(r"[0-9a-f]{64}")
_HIDDEN = re.compile("[\x00-\x08\x0b-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")


def plain(value: Any, most: int = MOST_TEXT) -> str:
    """Text that shows all it holds: no control characters, no marks that
    turn the direction of the writing round."""
    return _HIDDEN.sub("", value)[:most] if isinstance(value, str) else ""


def _number(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value \
            or abs(value) > 1e6:
        return None
    return int(value) if float(value).is_integer() else float(value)


def _one_of(value, known, usual: str = "") -> str:
    return value if isinstance(value, str) and value in known else usual


def _texts(values, most: int = 20) -> list[str]:
    return [text for value in (values if isinstance(values, list) else [])[:most]
            if (text := plain(value))]


def checked_value(kind: Kind, relation: str, value) -> Any:
    """The value as this kind can have it, or None. A pair is the two ends of
    *between*, a list the names of *one of*."""
    if kind.value == NUMBER:
        if relation == BETWEEN:
            ends = [_number(v) for v in value] if isinstance(value, (list, tuple)) else []
            return ends if len(ends) == 2 and None not in ends and ends[0] < ends[1] else None
        if relation == ONE_OF:
            found = [n for v in value if (n := _number(v)) is not None] \
                if isinstance(value, (list, tuple)) else []
            return found[:8] or None
        return _number(value)
    if kind.value == CHOICE:
        return value if value in kind.choices else None
    if kind.value == NAMES:
        names = [plain(v, 60) for v in (value if isinstance(value, (list, tuple)) else [value])]
        return [name for name in names if name][:8] or None
    if kind.value == PARTS:
        found = [v for v in value if v in kind.choices] if isinstance(value, (list, tuple)) else []
        return list(dict.fromkeys(found)) or None
    return None


# ---------------------------------------------------------------- the data
@dataclass
class Source:
    """A document with rules, or a list written by hand (``manual``). What is
    not known stays empty: nothing here is guessed from the text without
    saying so (``found``)."""

    id: str = field(default_factory=new_id)
    kind: str = "manual"
    title: str = ""
    level: str = ""                 # whose rules they are, one of LEVELS
    institution: str = ""
    faculty: str = ""
    programme: str = ""
    used_for: str = ""              # degree, journal or what else it is for
    language: str = ""
    dated: str = ""                 # its version or date, as the researcher writes it
    url: str = ""
    file_name: str = ""
    sha256: str = ""
    size: int = 0
    pages: int = 0                  # 0: a document without pages
    added_at: str = field(default_factory=now)
    # How well it could be read: ``characters``, ``ocr_pages``, ``ocr_language``,
    # ``left_out`` (pages without text), ``reader``; ``read_on``: the day a
    # built-in entry was read.
    reading: dict = field(default_factory=dict)
    # What the text itself says of its title, date and institution, each with
    # its words and page: to be looked at, never taken as known.
    found: dict = field(default_factory=dict)
    replaces: str = ""              # the source this one took the place of
    replaced: bool = False          # a newer document took its place
    changes: list = field(default_factory=list)     # corrections of the fields above

    FIELDS = ("title", "level", "institution", "faculty", "programme", "used_for", "language",
              "dated", "url")

    def correct(self, name: str, value: str) -> bool:
        """A field as the researcher writes it; what stood there is kept."""
        if name not in self.FIELDS:
            raise RequirementError(name)
        value = plain(value, 2_000 if name == "url" else MOST_NAME).strip()
        before = getattr(self, name)
        if value == before or name == "level" and value not in ("", *LEVELS) or \
                name == "url" and value and not web_address(value):
            return False
        setattr(self, name, value)
        self.changes.append({"field": name, "from": before, "to": value, "at": now()})
        return True

    @classmethod
    def from_dict(cls, data) -> "Source":
        data = data if isinstance(data, dict) else {}
        if not isinstance(data.get("id"), str) or not _ID.fullmatch(data["id"]):
            raise RequirementError("source")
        source = cls(id=data["id"], kind=_one_of(data.get("kind"), SOURCE_KINDS, "manual"))
        for name in ("title", "institution", "faculty", "programme", "used_for", "dated",
                     "file_name", "added_at"):
            setattr(source, name, plain(data.get(name), MOST_NAME))
        source.level = _one_of(data.get("level"), LEVELS)
        source.language = _one_of(data.get("language"), ("en", "lv", "ru", "other"))
        source.url = data["url"] if web_address(data.get("url")) else ""
        source.sha256 = data["sha256"] if isinstance(data.get("sha256"), str) and \
            _SHA.fullmatch(data["sha256"]) else ""
        for name in ("size", "pages"):
            setattr(source, name, max(0, int(_number(data.get(name)) or 0)))
        source.reading = _reading(data.get("reading"))
        source.found = {name: {"text": plain(said.get("text"), MOST_NAME),
                               "words": plain(said.get("words"), 500),
                               "page": int(_number(said.get("page")) or 0)}
                        for name, said in (data.get("found") or {}).items()
                        if name in cls.FIELDS and isinstance(said, dict)} \
            if isinstance(data.get("found"), dict) else {}
        source.replaces = data["replaces"] if isinstance(data.get("replaces"), str) and \
            _ID.fullmatch(data["replaces"]) else ""
        source.replaced = data.get("replaced") is True
        source.changes = _changes(data.get("changes"), cls.FIELDS)
        return source


def web_address(value) -> bool:
    return isinstance(value, str) and len(value) <= 2_000 and \
        bool(re.fullmatch(r"https?://[^\s<>\"']+", value))


def _reading(data) -> dict:
    data = data if isinstance(data, dict) else {}
    kept: dict = {}
    for name in ("characters", "reader"):
        if (value := _number(data.get(name))) is not None:
            kept[name] = int(value)
    for name in ("ocr_pages", "left_out"):
        if isinstance(data.get(name), list):
            kept[name] = [int(n) for v in data[name][:5_000] if (n := _number(v)) is not None]
    for name in ("ocr_language", "read_on"):
        if isinstance(data.get(name), str):
            kept[name] = plain(data[name], 20)
    return kept


def _changes(data, names) -> list[dict]:
    return [{"field": c["field"], "from": c.get("from"), "to": c.get("to"),
             "at": plain(c.get("at"), 40)}
            for c in (data if isinstance(data, list) else [])[:500]
            if isinstance(c, dict) and c.get("field") in names]


@dataclass
class Rule:
    """One thing a source asks for."""

    id: str = field(default_factory=new_id)
    source: str = ""
    fingerprint: str = ""           # SHA-256 of the document it was read from
    kind: str = "other_structure"
    place: str = "whole"            # what it is about: PLACES
    works: list = field(default_factory=list)       # for which works: WORKS; empty: all
    relation: str = IS
    value: Any = None
    said: str = ""                  # the value as the document writes it: "3 cm"
    strength: str = UNCERTAIN
    # The document's own words that limit the rule, never left out.
    qualifiers: list = field(default_factory=list)
    conditions: list = field(default_factory=list)
    exceptions: list = field(default_factory=list)
    words: str = ""                 # the sentence itself
    # ``page``, ``paragraph``, ``start`` and ``end`` in the text of the page,
    # ``heading`` over it, ``row`` and ``column`` of a table.
    where: dict = field(default_factory=dict)
    also: list = field(default_factory=list)        # other places with their ``words``
    doubts: list = field(default_factory=list)
    state: str = PROPOSED
    by_hand: bool = False           # written by the researcher, not read by the program
    read: dict = field(default_factory=dict)        # what the program made of it, if corrected
    changes: list = field(default_factory=list)
    decided_at: str = ""
    note: str = ""                  # the researcher's
    before: dict = field(default_factory=dict)      # the rule of the document it replaced

    CORRECTED = ("kind", "place", "works", "relation", "value", "strength")

    @property
    def group(self) -> str:
        return KINDS[self.kind].group

    @property
    def corrected(self) -> bool:
        return bool(self.read)

    def content(self) -> dict:
        """What the rule says, without how it got there."""
        return {name: getattr(self, name) for name in (
            "kind", "place", "works", "relation", "value", "strength", "conditions", "exceptions")}

    def decide(self, state: str) -> None:
        if state not in STATES:
            raise RequirementError(state)
        self.state, self.decided_at = state, "" if state == PROPOSED else now()

    def correct(self, **values) -> None:
        """The researcher's reading of the sentence. What the program had made
        of it is kept, and so is every step; the sentence never changes."""
        kind = KINDS.get(values.get("kind", self.kind))
        if kind is None or set(values) - set(self.CORRECTED):
            raise RequirementError("correction")
        relation = _one_of(values.get("relation", self.relation), RELATIONS, IS)
        if "value" in values or "kind" in values or "relation" in values:
            value = checked_value(kind, relation, values.get("value", self.value))
            if value is None and kind.value != WORDS and values.get("value") is not None:
                raise RequirementError("value")
            values = {**values, "relation": relation, "value": value}
        for name, known in (("place", PLACES), ("strength", STRENGTHS)):
            if name in values and values[name] not in known:
                raise RequirementError(name)
        if "works" in values:
            values["works"] = [work for work in WORKS if work in values["works"]]
        changed = {name: value for name, value in values.items() if value != getattr(self, name)}
        if changed and not self.read and not self.by_hand:
            self.read = {name: getattr(self, name) for name in self.CORRECTED}
        for name, value in changed.items():
            self.changes.append({"field": name, "from": getattr(self, name), "to": value,
                                 "at": now()})
            setattr(self, name, value)

    @classmethod
    def from_dict(cls, data) -> "Rule":
        data = data if isinstance(data, dict) else {}
        kind = KINDS.get(data.get("kind")) if isinstance(data.get("kind"), str) else None
        if kind is None or not isinstance(data.get("id"), str) or not _ID.fullmatch(data["id"]):
            raise RequirementError("rule")
        rule = cls(id=data["id"], kind=kind.key)
        rule.source = data["source"] if isinstance(data.get("source"), str) and \
            _ID.fullmatch(data["source"]) else ""
        rule.fingerprint = data["fingerprint"] if isinstance(data.get("fingerprint"), str) and \
            _SHA.fullmatch(data["fingerprint"]) else ""
        rule.place = _one_of(data.get("place"), PLACES, "whole")
        rule.works = [work for work in WORKS if work in (data.get("works") or [])] \
            if isinstance(data.get("works"), list) else []
        rule.relation = _one_of(data.get("relation"), RELATIONS, IS)
        rule.value = checked_value(kind, rule.relation, data.get("value"))
        rule.strength = _one_of(data.get("strength"), STRENGTHS, UNCERTAIN)
        rule.said, rule.words = plain(data.get("said"), MOST_NAME), plain(data.get("words"))
        rule.note = plain(data.get("note"))
        for name in ("qualifiers", "conditions", "exceptions"):
            setattr(rule, name, _texts(data.get(name)))
        rule.where = place_of(data.get("where"))
        rule.also = [found for item in (data.get("also") or [])[:50] if (found := place_of(item))] \
            if isinstance(data.get("also"), list) else []
        rule.doubts = [doubt for doubt in DOUBTS if doubt in (data.get("doubts") or [])] \
            if isinstance(data.get("doubts"), list) else []
        rule.state = _one_of(data.get("state"), STATES, PROPOSED)
        rule.by_hand = data.get("by_hand") is True
        rule.decided_at = plain(data.get("decided_at"), 40)
        rule.read = {name: value for name, value in data["read"].items() if name in cls.CORRECTED} \
            if isinstance(data.get("read"), dict) else {}
        rule.changes = _changes(data.get("changes"), cls.CORRECTED)
        rule.before = data["before"] if isinstance(data.get("before"), dict) else {}
        return rule


def place_of(data) -> dict:
    """A place in a source, as far as it is known."""
    data = data if isinstance(data, dict) else {}
    kept = {name: int(value) for name in ("page", "paragraph", "start", "end", "row", "column")
            if (value := _number(data.get(name))) is not None and value >= 0}
    for name, most in (("heading", MOST_NAME), ("words", MOST_TEXT)):
        if text := plain(data.get(name), most):
            kept[name] = text
    return kept


@dataclass
class Decision:
    """How the researcher settled rules that contradict each other."""

    about: str = ""                 # the contradiction (``requirement_apply.Conflict.key``)
    between: list = field(default_factory=list)     # the ids of the rules it was between
    seen: str = ""                  # a fingerprint of what they said then
    chosen: str = ""                # the id of a rule
    reason: str = ""
    at: str = field(default_factory=now)
    sent: bool = False              # by the person whose profile file was opened

    @classmethod
    def from_dict(cls, data) -> "Decision":
        data = data if isinstance(data, dict) else {}
        return cls(plain(data.get("about"), 200),
                   [i for i in (data.get("between") or [])[:50] if isinstance(i, str)
                    and _ID.fullmatch(i)] if isinstance(data.get("between"), list) else [],
                   plain(data.get("seen"), 64), plain(data.get("chosen"), 32),
                   plain(data.get("reason"), 1_000), plain(data.get("at"), 40),
                   data.get("sent") is True)


@dataclass
class Profile:
    """A named set of rules from one or more sources, for more than one
    project. ``versions``: every state of it that was given to a report."""

    id: str = field(default_factory=new_id)
    name: str = ""
    about: str = ""
    based_on: str = ""              # the profile it is a copy of, in words
    created_at: str = field(default_factory=now)
    saved_at: str = ""
    sources: list = field(default_factory=list)
    rules: list = field(default_factory=list)
    decisions: list = field(default_factory=list)
    versions: list = field(default_factory=list)    # {"number", "fingerprint", "at"}

    def source(self, source_id: str) -> Source | None:
        return next((s for s in self.sources if s.id == source_id), None)

    def rule(self, rule_id: str) -> Rule | None:
        return next((r for r in self.rules if r.id == rule_id), None)

    @property
    def active(self) -> list:
        """The rules of the documents that hold now: those of a document that
        a newer one replaced are kept, and say nothing any more."""
        gone = {source.id for source in self.sources if source.replaced}
        return [rule for rule in self.rules if rule.source not in gone]

    def counts(self) -> dict[str, int]:
        active = self.active
        return {"all": len(active), **{state: sum(rule.state == state for rule in active)
                                       for state in STATES}}

    def fingerprint(self) -> str:
        """Of what a report can take from it: the confirmed rules, the
        documents they come from and the settled contradictions."""
        confirmed = [rule for rule in self.active if rule.state == CONFIRMED]
        used = {rule.source for rule in confirmed}
        return digest({"rules": sorted((rule.content() | {
            "source": rule.source, "words": rule.words, "where": rule.where}
            for rule in confirmed), key=canonical),
            "sources": sorted([s.id, s.sha256, s.title, s.dated] for s in self.sources
                              if s.id in used),
            "decisions": sorted([d.about, d.chosen, d.reason] for d in self.decisions)})

    @property
    def version(self) -> int:
        """The number of this state, if a report was given it; else 0."""
        mine = self.fingerprint()
        return next((v["number"] for v in reversed(self.versions)
                     if v["fingerprint"] == mine), 0)

    def freeze(self) -> int:
        """The number of this state, a new one if it was never given."""
        if not (number := self.version):
            number = max((v["number"] for v in self.versions), default=0) + 1
            self.versions.append({"number": number, "fingerprint": self.fingerprint(),
                                  "at": now()})
        return number

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data) -> "Profile":
        if not isinstance(data, dict) or not isinstance(data.get("id"), str) or \
                not _ID.fullmatch(data["id"]):
            raise RequirementError("profile")
        lists = {name: data.get(name) if isinstance(data.get(name), list) else []
                 for name in ("sources", "rules", "decisions", "versions")}
        if len(lists["rules"]) > MOST_RULES or len(lists["sources"]) > MOST_SOURCES:
            raise RequirementError("size")
        profile = cls(id=data["id"], **{name: plain(data.get(name), most) for name, most in (
            ("name", MOST_NAME), ("about", MOST_TEXT), ("based_on", MOST_NAME),
            ("created_at", 40), ("saved_at", 40))})
        profile.sources = [Source.from_dict(item) for item in lists["sources"]]
        known = {source.id for source in profile.sources}
        profile.rules = [rule for rule in map(Rule.from_dict, lists["rules"])
                         if rule.source in known]
        profile.decisions = [Decision.from_dict(item) for item in lists["decisions"][:MOST_RULES]]
        profile.versions = [{"number": int(v["number"]), "fingerprint": v["fingerprint"],
                             "at": plain(v.get("at"), 40)}
                            for v in lists["versions"][:5_000] if isinstance(v, dict)
                            and _number(v.get("number")) and isinstance(v.get("fingerprint"), str)
                            and _SHA.fullmatch(v["fingerprint"])]
        return profile


def canonical(data) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(data) -> str:
    return hashlib.sha256(canonical(data).encode("utf-8")).hexdigest()
