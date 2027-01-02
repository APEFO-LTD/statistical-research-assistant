"""Own profiles of requirements and the documents behind them (docs D54).

They belong to the researcher, not to one project, so they stand beside the
projects and the questionnaires::

    <data folder>/requirements/
        sources/<sha256>.<ext>      the documents, byte for byte as added
        profiles/<id>.json          a profile, written at every change

A document is read here by the same reader as the research library
(``research_library.extract``: PDF text and local OCR, Word, plain text) with
its limits for hostile files, and its sentences are looked through by
``requirement_reading``. Nothing opens a network connection. An added document
never changes: a newer one stands beside it and takes its place in the
profile. A profile that cannot be read is named and left where it is.

A project does not depend on this folder: with a profile applied to its
report it keeps a full copy of that version (``requirement_apply.snapshot``).
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
import json
import os
from pathlib import Path
import re
import time

import requirement_reading as reading
from requirement_rules import (
    AT_LEAST, BETWEEN, CONDITIONAL, IS, KINDS, NAMES, NUMBER, ONE_OF, REQUIRED, WORDS, Profile,
    RequirementError, Rule, Source, canonical, new_id, now, plain,
)

FORMAT = 1
PROFILES, SOURCES = "profiles", "sources"
_ID = re.compile(r"[0-9a-f]{32}")
_TYPES = ("pdf", "docx", "txt", "md")


@dataclass
class Reading:
    """A document as it was read: its rules are proposals, ``notes`` are the
    reader's (pages without text, pages read by OCR) with their values."""

    source: Source
    rules: list[Rule]
    extracted: object
    notes: list = field(default_factory=list)


def read_document(name: str, data: bytes, *, ocr: bool = False, ocr_language: str = "eng",
                  progress=None, cancel=None) -> Reading:
    """Read a document and look for rules in it. Raises ``LibraryError`` with
    the reasons the research library has. Nothing is stored yet."""
    import research_library as rl

    file_name = re.split(r"[\\/]", plain(name, 300))[-1]
    kind = rl.SUFFIX_TYPES.get(Path(file_name).suffix.lower())
    if kind is None:
        raise rl.LibraryError("unsupported", name=file_name)
    if not data:
        raise rl.LibraryError("empty", name=file_name)
    if len(data) > rl.MAX_BYTES:
        raise rl.LibraryError("too_large", size=len(data), limit=rl.MAX_BYTES)
    extracted = rl.extract(data, kind, ocr=ocr, ocr_language=ocr_language, progress=progress,
                           cancel=cancel)
    characters = sum(len(segment.text.strip()) for segment in extracted.segments)
    if not characters:
        raise rl.LibraryError("no_text", name=file_name)
    found = reading.about_itself(extracted)
    source = Source(
        kind=kind, title=found.get("title", {}).get("text") or Path(file_name).stem,
        language=_language(extracted), file_name=file_name, sha256=rl.sha256_bytes(data),
        size=len(data), pages=extracted.page_count, found=found,
        reading={"characters": characters, "reader": reading.READER,
                 "ocr_pages": list(extracted.ocr_pages), "ocr_language": ocr_language if
                 extracted.ocr_pages else "",
                 "left_out": sorted({page for key, values in extracted.notes if key in (
                     "ocr_off", "ocr_unavailable", "ocr_limit", "ocr_failed", "too_complex")
                     for page in values.get("pages", ())})})
    return Reading(source, reading.propose(extracted, source, cancel), extracted,
                   list(extracted.notes))


_LETTERS = {"lv": "āčēģīķļņšūž", "ru": "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"}


def _language(extracted) -> str:
    """The language of the text by its letters: Cyrillic, Latvian ones, or
    English words; "other" when none fits."""
    text = " ".join(segment.text[:20_000] for segment in extracted.segments[:12]).lower()
    letters = sum(char.isalpha() for char in text) or 1
    share = {language: sum(char in known for char in text) / letters
             for language, known in _LETTERS.items()}
    if share["ru"] > 0.4:
        return "ru"
    if share["lv"] > 0.03:
        return "lv"
    english = len(re.findall(r"\b(?:the|of|and|must|should|is|are|to|be)\b", text))
    return "en" if english * 12 > len(text.split()) else "other"


class Store:
    """The folder ``requirements``."""

    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser()
        self._names: dict[str, tuple] = {}

    # ---------------------------------------------------------- documents
    def _original(self, source: Source) -> Path | None:
        return self.root / SOURCES / f"{source.sha256}.{source.kind}" \
            if source.sha256 and source.kind in _TYPES else None

    def keep(self, source: Source, data: bytes) -> None:
        """Store the document as it is. One added twice is stored once."""
        import research_library as rl

        if rl.sha256_bytes(data) != source.sha256:
            raise RequirementError("fingerprint")
        path = self._original(source)
        if not (path.is_file() and path.stat().st_size == len(data)
                and rl.sha256_bytes(path.read_bytes()) == source.sha256):
            rl._atomic_write(path, data)

    def original(self, source: Source) -> bytes | None:
        """The document, or None when it is not here (a profile from
        somebody else, a copy of a built-in one) or is no longer the same."""
        import research_library as rl

        path = self._original(source)
        try:
            data = path.read_bytes() if path is not None else None
        except OSError:
            return None
        return data if data is not None and rl.sha256_bytes(data) == source.sha256 else None

    # ----------------------------------------------------------- profiles
    def _file(self, profile_id: str) -> Path:
        if not _ID.fullmatch(profile_id or ""):
            raise RequirementError("profile")
        return self.root / PROFILES / f"{profile_id}.json"

    def save(self, profile: Profile) -> None:
        """In one step: a reader finds the former or the new version."""
        path = self._file(profile.id)
        path.parent.mkdir(parents=True, exist_ok=True)
        profile.saved_at = now()
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps({"format": FORMAT, **profile.to_dict()},
                                        ensure_ascii=False), encoding="utf-8")
        for pause in (0.02, 0.05, 0.1, None):
            try:
                os.replace(temporary, path)
                break
            except PermissionError:         # Windows: a virus scanner is reading the last one
                if pause is None:
                    raise
                time.sleep(pause)

    def load(self, profile_id: str) -> Profile:
        """Raises ``RequirementError`` for a file that is no profile of this
        version, ``OSError`` for one that is not there."""
        path = self._file(profile_id)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            raise RequirementError("damaged") from error
        if not isinstance(data, dict) or data.get("id") != path.stem:
            raise RequirementError("damaged")
        if data.get("format") != FORMAT:
            raise RequirementError("newer")
        return Profile.from_dict(data)

    def profiles(self) -> tuple[list[Profile], list[str]]:
        """Every profile by name, and the files that cannot be read."""
        found, unread = [], []
        for path in sorted((self.root / PROFILES).glob("*.json")):
            try:
                found.append(self.load(path.stem))
            except (RequirementError, OSError):
                unread.append(path.name)
        return sorted(found, key=lambda p: (p.name.casefold(), p.created_at)), unread

    def names(self) -> list[tuple[str, str]]:
        """(id, name) of every profile by name; a file is read again only when
        it has changed."""
        seen = {}
        for path in (self.root / PROFILES).glob("*.json"):
            try:
                state = path.stat()
                stamp = (state.st_mtime_ns, state.st_size)
                known = self._names.get(path.stem)
                seen[path.stem] = known if known and known[0] == stamp else (stamp, self.load(path.stem).name)
            except (RequirementError, OSError):
                continue
        self._names = seen
        return sorted(((key, name) for key, (_, name) in seen.items()), key=lambda pair: pair[1].casefold())

    def remove(self, profile: Profile) -> None:
        """A profile, and the documents that no other profile has. While a
        file cannot be read the documents stay: it may need them."""
        self._file(profile.id).unlink(missing_ok=True)
        self.tidy(profile.sources)

    def tidy(self, sources) -> None:
        """Remove the stored copies of these documents that no profile has."""
        profiles, unread = self.profiles()
        if unread:
            return
        needed = {source.sha256 for profile in profiles for source in profile.sources}
        for source in sources:
            if source.sha256 and source.sha256 not in needed and (path := self._original(source)):
                path.unlink(missing_ok=True)


# ------------------------------------------------------- what happens to a profile
def add_document(profile: Profile, read: Reading) -> Source:
    """The document and its proposals, at the end of the profile. The same
    file twice is refused: its rules are there."""
    if any(source.sha256 == read.source.sha256 and not source.replaced
           for source in profile.sources):
        raise RequirementError("twice")
    profile.sources.append(read.source)
    profile.rules.extend(read.rules)
    return read.source


SAME, CHANGED, NEW = "same", "changed", "new"


def replace_document(profile: Profile, old: Source, read: Reading) -> dict[str, int]:
    """A newer document in the place of ``old``. Its rules are proposals like
    any others; each remembers the rule it stands for (``before``), so the
    page can say *you confirmed this sentence in the former document*. Nothing
    is confirmed by it. What the researcher wrote by hand for the former
    document moves on. Returns how many are the same, changed, new and gone."""
    if read.source.sha256 == old.sha256:
        raise RequirementError("same_document")
    former = [rule for rule in profile.rules if rule.source == old.id]
    left = [rule for rule in former if not rule.by_hand]
    counts = {SAME: 0, CHANGED: 0, NEW: 0, "gone": 0}
    source = read.source
    for name in ("level", "institution", "faculty", "programme", "used_for"):
        setattr(source, name, getattr(old, name))       # whose rules they are has not changed
    source.replaces, old.replaced = old.id, True
    for rule in read.rules:
        like = [other for other in left if (other.kind, other.place) == (rule.kind, rule.place)]
        twin = next((other for other in like if _made_of(other) == _made_of(rule)
                     and other.words == rule.words), None) or \
            next((other for other in like if _made_of(other) == _made_of(rule)), None) or \
            next(iter(like), None)
        if twin is None:
            rule.before = {"how": NEW}
            counts[NEW] += 1
            continue
        left.remove(twin)
        same = _made_of(twin) == _made_of(rule)
        counts[SAME if same else CHANGED] += 1
        rule.before = {"how": SAME if same else CHANGED, "id": twin.id, "state": twin.state,
                       "words": twin.words, "content": twin.content(), "note": twin.note,
                       "corrected": twin.corrected}
    counts["gone"] = len(left)
    for rule in former:
        if rule.by_hand:
            rule.source = source.id
    profile.sources.append(source)
    profile.rules.extend(read.rules)
    return counts


def _made_of(rule: Rule) -> str:
    """What the program made of the sentence, before any correction."""
    return canonical({**rule.content(), **rule.read})


def copy_of(profile: Profile, name: str) -> Profile:
    """A profile of its own with everything the other one has."""
    copy = Profile.from_dict(profile.to_dict())
    return replace(copy, id=new_id(), name=plain(name, 300), based_on=profile.name,
                   created_at=now(), saved_at="", versions=[])


# The settings of the built-in entries (docs D38) as kinds of rules, with the
# rule of the entry that says them in words.
_SETTINGS = {
    "font": ("font", "text", "page"), "font_size_pt": ("font_size", "text", "page"),
    "line_spacing": ("line_spacing", "text", "page"), "decimals": ("decimals", "whole", "decimals"),
    "p_decimals": ("p_decimals", "whole", "decimals"),
    "decimal_mark": ("decimal_mark", "whole", "numbers"),
    "leading_zero": ("leading_zero", "whole", "numbers"),
    "table_title": ("table_title", "tables", ""), "figure_title": ("figure_title", "figures", "figure_title"),
    "figure_colours": ("figure_colours", "figures", "grey"),
    "correlation_table": ("correlation_table", "tables", ""),
    "citation": ("citation_style", "references", ""),
    "software_and_version": ("software", "whole", ""),
    "reliability_of_scales": ("reliability", "whole", "reliability"),
    "ai_disclosure": ("ai_use", "whole", "ai"),
}
_WORKS = {"bachelor": "bachelor", "bachelor_professional": "bachelor", "master": "master",
          "qualification": "qualification"}
_PROFESSIONAL = {"en": "a professional bachelor’s thesis", "lv": "profesionālais bakalaura darbs",
                 "ru": "профессиональная бакалаврская работа"}
_WORDS_ONLY = {"sample": "sample_size", "statistics": "other_statistics", "numbers": "other_statistics",
               "tables": "other_tables", "form": "other_formatting", "structure": "other_structure"}


def copy_of_programme(programme, language: str) -> Profile:
    """An own profile that begins with a built-in programme (docs D38). Its
    rules are proposals: they were read from the document by somebody else,
    and the words beside them are SAYVIQ's summary, not the document's."""
    profile = Profile(name=programme.name(language), based_on=programme.name(language))
    for document in programme.documents:
        about = document["document"]
        source = Source(kind="programme", title=about["title"], url=about["url"],
                        dated=about["approved"][language], language=about.get("language", "lv"),
                        institution=document["university"].upper(),
                        level="institution" if document["scope"] == "institution" else "programme",
                        programme="" if document["scope"] == "institution" else document["short"][language],
                        reading={"read_on": programme.read_on})
        profile.sources.append(source)
        said, used = {rule["own"]: rule for rule in document["rules"] if rule.get("own")}, set()

        def add(kind, place, value, relation=IS, rule=None, work=""):
            if rule is not None:
                used.add(id(rule))
            only = [_PROFESSIONAL[language]] if work == "bachelor_professional" else []
            profile.rules.append(Rule(
                source=source.id, kind=kind, place=place, relation=relation, value=value,
                strength=CONDITIONAL if only else REQUIRED, conditions=only,
                works=[_WORKS[work]] if work in _WORKS else [],
                words=rule["text"][language] if rule else "",
                where={"heading": rule["where"][language]} if rule else {}))

        for name, value in document["settings"].items():
            if name == "margins_mm":
                for side, width in value.items():
                    add(f"margin_{side}", "whole", width, rule=said.get("page"))
            elif name == "minimum_sample":
                for place, least in value.items():
                    add("minimum_sample", {"per_group": "group", "correlation": "correlation"}.get(
                        place, "whole"), least, AT_LEAST, said.get("sample"))
            elif name == "pages":
                for work, pages in value.items():
                    add("length", "whole", pages, BETWEEN if isinstance(pages, list) else AT_LEAST,
                        work=work)
            elif name == "minimum_sources" and isinstance(value, dict):
                for work, least in value.items():
                    add("minimum_sources", "references", least, AT_LEAST, work=work)
            elif name in _SETTINGS:
                kind, place, own = _SETTINGS[name]
                shape = KINDS[kind]
                if shape.value == NAMES:
                    names = [part.strip() for part in re.split(r" or |, ", str(value))]
                    add(kind, place, names, ONE_OF if len(names) > 1 else IS, said.get(own))
                else:
                    if shape.value != NUMBER and value is True:
                        value = "disclose" if kind == "ai_use" else "yes"
                    add(kind, place, None if shape.value == WORDS else value, rule=said.get(own))
        for rule in document["rules"]:
            if id(rule) not in used:
                add(_WORDS_ONLY.get(rule["kind"], "other_integrity"), "whole", None, rule=rule)
    for rule in profile.rules:
        if rule.place not in KINDS[rule.kind].places:
            rule.place = KINDS[rule.kind].places[0]
    return profile
