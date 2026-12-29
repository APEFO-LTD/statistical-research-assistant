"""How well does the reader of requirements find rules? (docs D54)

    python tools/requirement_benchmark.py [--round N] [--documents FOLDER] [--json out.json] [--show]

A round has two collections, and the reader it was made for had never been run
on either of them:

* invented guides in English, Latvian and Russian (``ROUNDS``: a module of
  ``tests``);
* public guides of universities of Latvia. The documents are not ours, so the
  repository has only their address, their SHA-256 and what a person found in
  them (``docs/measurements/d54/round_N/*.json``: page, kind and value, no
  words of the document). ``--documents`` names the folder they were saved to.

After its round a collection is an exercise: the next reader is written with
it, and is measured with the documents of the next round.

A person's list is compared with what the reader proposes. Every rule of the
list ends in one class: *found* (kind, place, kind of work and value are
right), *wrong value*, *wrong scope* (the value is right, what it is about is
not), or *missed*. A found rule can still have the *wrong strength*, *lost
limits* (its sentence had a condition, an exception or another limit and none
was kept) or the *wrong place in the document*. A proposal that belongs to no
rule of the list is a *repeat* of a found one, *right but not listed* (judged
by hand, one by one, in the same files) or *false*.

Rules that have words only and are about the structure of a work (what an
introduction must have) are counted, not judged: they are a list to read.
Offline: nothing leaves the computer.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
os.environ.setdefault("MPLBACKEND", "Agg")

import requirement_apply as apply  # noqa: E402
import requirement_reading as reading  # noqa: E402
import requirement_store as store  # noqa: E402
from requirement_rules import (  # noqa: E402
    AT_LEAST, AT_MOST, BETWEEN, CONFIRMED, INTEGRITY, KINDS, NAMES, NOT, NUMBER, PROPOSED,
    STATISTICS, WORDS, Profile,
)

MEASUREMENTS = ROOT / "docs" / "measurements" / "d54"
ROUNDS = {1: "requirement_corpus", 2: "requirement_corpus_second", 3: "requirement_corpus_third",
          4: "requirement_corpus_fourth"}
FOUND, WRONG_VALUE, WRONG_SCOPE, MISSED = OUTCOMES = ("found", "wrong_value", "wrong_scope", "missed")
STRENGTH, LIMITS, PLACE = FAULTS = ("wrong_strength", "lost_limits", "wrong_place")
REPEAT, UNLISTED, FALSE = EXTRAS = ("repeat", "right_not_listed", "false")


def judged_kind(key: str) -> bool:
    """Is this a kind whose rules are compared one by one?"""
    kind = KINDS[key]
    return not key.startswith("other_") and (
        kind.value != WORDS or kind.group in (STATISTICS, INTEGRITY) or key in ("headings", "references_in_text"))


# ----------------------------------------------------------- one rule with one of the list
def _equal(one, other) -> bool:
    return abs(float(one) - float(other)) < 0.06


def _name(text) -> str:
    return re.sub(r"[^a-zа-я]", "", str(text).lower().replace("ё", "е"))


def same_value(listed: dict, rule) -> bool:
    if "value" not in listed:
        return True
    relations = listed.get("relation", "is")
    relations = [relations] if isinstance(relations, str) else relations
    wanted = list(zip(relations, listed["value"])) if listed.get("any") else [
        (relation, listed["value"]) for relation in relations]
    kind = KINDS[listed["kind"]]
    for relation, value in wanted:
        if kind.value == NUMBER:
            if rule.relation == BETWEEN and relation == AT_LEAST:
                right = _equal(rule.value[0], value)
            elif rule.relation == BETWEEN and relation == AT_MOST:
                right = _equal(rule.value[1], value)
            elif rule.relation != relation:
                right = False
            elif relation == BETWEEN:
                right = all(map(_equal, rule.value, value))
            else:
                right = _equal(rule.value, value)
        elif kind.value == NAMES:
            right = (rule.relation == NOT) == (relation == NOT) and {
                _name(name) for name in rule.value} == {_name(name) for name in value}
        elif kind.value == "parts":
            right = True
        else:
            right = rule.value == value
        if right:
            return True
    return False


def same_scope(listed: dict, rule) -> bool:
    """Is it about the same part of the work and the same kinds of work?"""
    kind = KINDS[listed["kind"]]
    place = listed.get("place", kind.places[0])
    works = listed.get("works", [])
    return (rule.place == place or listed["kind"] == "decimals") and (
        works == "any" or listed["kind"] == "parts" or set(works) == set(rule.works))


def on_page(listed: dict, rule) -> bool:
    if listed.get("page") is None:
        return True
    pages = set(listed.get("pages") or [listed["page"]])
    return bool(pages & {place.get("page") for place in (rule.where, *rule.also)})


@dataclass
class Measured:
    """A document compared: ``listed`` pairs every rule of the list with its
    outcome, its rule and the faults; ``extra`` has the other proposals."""

    name: str
    language: str = ""
    collection: str = ""
    listed: list = field(default_factory=list)
    maybe: list = field(default_factory=list)
    extra: list = field(default_factory=list)
    counted: int = 0                # words-only rules about the structure
    seconds: float = 0
    pages: int = 0
    statuses: dict = field(default_factory=dict)
    confirmed: int = 0              # proposals that are not proposals: must be 0

    def outcome(self, name: str) -> int:
        return sum(result == name for _, result, _, _ in self.listed)

    def fault(self, name: str) -> int:
        return sum(name in faults for _, _, _, faults in (*self.listed, *self.maybe))

    def extras(self, name: str) -> int:
        return sum(result == name for _, result in self.extra)

    def numbers(self) -> dict:
        return {"listed": len(self.listed), **{name: self.outcome(name) for name in OUTCOMES},
                **{name: self.fault(name) for name in FAULTS},
                **{name: self.extras(name) for name in EXTRAS},
                "right_optional": len(self.maybe), "words_only": self.counted}


def _lost(listed: dict, rule) -> bool:
    """Is the limit of its sentence among what was kept with the rule? The
    list has a word of it."""
    kept = reading.fold(" ".join([*rule.conditions, *rule.exceptions, *rule.qualifiers]))
    return "limits" in listed and reading.fold(listed["limits"]) not in kept


def faults_of(listed: dict, rule, misplaced) -> list[str]:
    return [name for name, wrong in (
        (STRENGTH, rule.strength not in listed["strength"]),
        (LIMITS, _lost(listed, rule)),
        (PLACE, not on_page(listed, rule) or rule.id in misplaced)) if wrong]


def compare(name: str, listed: list[dict], rules: list, *, judged=(), misplaced=()) -> Measured:
    """The list of a person against the proposals. ``judged``: proposals that
    are not in the list and were looked at by hand (``verdict`` right or wrong)."""
    result = Measured(name, counted=sum(not judged_kind(rule.kind) and rule.kind != "parts" for rule in rules))
    left = [rule for rule in rules if judged_kind(rule.kind) or rule.kind == "parts"]
    used: set[str] = set()

    def best(candidates):
        return min(candidates, key=lambda rule: (rule.id in used, not on_page(entry, rule),
                                                 rule.strength not in entry["strength"]), default=None)

    open_ = []
    for entry in sorted(listed, key=lambda entry: bool(entry.get("maybe"))):
        rule = best([rule for rule in left if rule.kind == entry["kind"]
                     and same_value(entry, rule) and same_scope(entry, rule)
                     and ("value" in entry or not entry.get("maybe") or rule.id not in used and on_page(entry, rule))])
        if rule is None:
            open_ += [] if entry.get("maybe") else [entry]
            continue
        used.add(rule.id)
        found = (entry, FOUND, rule, faults_of(entry, rule, misplaced))
        (result.maybe if entry.get("maybe") else result.listed).append(found)
    for entry in open_:
        free = [rule for rule in left if rule.id not in used and rule.kind == entry["kind"] and on_page(entry, rule)]
        outcome, rule = MISSED, None
        for outcome_, fits in ((WRONG_SCOPE, lambda rule: "value" in entry and same_value(entry, rule)),
                               (WRONG_VALUE, lambda rule: same_scope(entry, rule))):
            rule = best([rule for rule in free if fits(rule)])
            if rule is not None:
                outcome = outcome_
                used.add(rule.id)
                break
        result.listed.append((entry, outcome, rule, []))
    for rule in left:
        if rule.id in used:
            continue
        if any(entry["kind"] == rule.kind and same_value(entry, rule) and same_scope(entry, rule) for entry in listed):
            result.extra.append((rule, REPEAT))
            continue
        verdict = next((entry["verdict"] for entry in judged if entry["kind"] == rule.kind
                        and entry.get("page") == rule.where.get("page")
                        and entry.get("place", KINDS[rule.kind].places[0]) == rule.place
                        and entry.get("value") == rule.value), "wrong")
        result.extra.append((rule, UNLISTED if verdict == "right" else FALSE))
    report = _report()
    for group, rules_ in (("found", [rule for _, result_, rule, _ in result.listed if result_ == FOUND]),
                          ("wrong", [rule for _, result_, rule, _ in result.listed if result_ in (
                              WRONG_VALUE, WRONG_SCOPE)] + [rule for rule, kind in result.extra if kind == FALSE])):
        counts: dict[str, int] = {}
        for rule in rules_:
            status = apply.support(rule, report, "en").status
            counts[status] = counts.get(status, 0) + 1
        result.statuses[group] = counts
    result.confirmed = sum(rule.state != PROPOSED for rule in rules)
    return result


def _report():
    from workspace_state import ReportSettings
    return ReportSettings()


# ----------------------------------------------------------- reading the documents
def _flat(text: str) -> str:
    return re.sub(r"[\W_]+", "", text.lower())


def _misplaced(data: bytes, rules: list) -> set[str]:
    """Rules whose sentence is not on the page they name, by another reader of
    PDF than the program's (``pdftotext``), where it is installed: a check of
    the places that does not trust the text it checks."""
    tool = shutil.which("pdftotext")
    if not tool:
        return set()
    wrong, pages = set(), {}
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "document.pdf"
        path.write_bytes(data)
        for rule in rules:
            page = rule.where.get("page")
            if not page:
                continue
            if page not in pages:
                pages[page] = _flat(subprocess.run(
                    [tool, "-f", str(page), "-l", str(page), str(path), "-"], capture_output=True, check=True,
                ).stdout.decode("utf-8", "replace"))
            words = [word for word in map(_flat, (rule.where.get("words") or rule.words).split()) if len(word) > 2]
            # A word divided at the end of a line is there in two parts.
            if words and sum(word in pages[page] for word in words) < 0.8 * len(words):
                wrong.add(rule.id)
    return wrong


def measure(name: str, file_name: str, data: bytes, listed, *, ocr: str = "", judged=(), language="",
            collection="") -> Measured:
    began = time.perf_counter()
    read = store.read_document(file_name, data, ocr=bool(ocr), ocr_language=ocr or "eng")
    seconds = time.perf_counter() - began
    misplaced = _misplaced(data, read.rules) if file_name.endswith(".pdf") and not ocr else set()
    result = compare(name, list(listed), read.rules, judged=judged, misplaced=misplaced)
    result.seconds, result.pages = seconds, read.source.pages
    result.language, result.collection = language or read.source.language, collection
    return result


def invented(number: int, names=()) -> list[Measured]:
    corpus = importlib.import_module(ROUNDS[number])
    return [measure(guide.name, guide.file_name, guide.data(), guide.rules, ocr=guide.ocr,
                    judged=corpus.JUDGED.get(guide.name, ()), language=guide.language, collection="invented")
            for guide in corpus.GUIDES if not names or guide.name in names]


def sheets(number: int) -> list[dict]:
    """What a person found in the public guides of a round."""
    return [json.loads(path.read_text(encoding="utf-8"))
            for path in sorted((MEASUREMENTS / f"round_{number}").glob("*.json")) if path.stem != "results"]


def real(number: int, folder: Path) -> tuple[list[Measured], list[str]]:
    """The public guides that are in the folder, and the names of the others."""
    saved = {hashlib.sha256(path.read_bytes()).hexdigest(): path for path in sorted(folder.glob("*.pdf"))}
    results, absent = [], []
    for sheet in sheets(number):
        if sheet["sha256"] not in saved:
            absent.append(sheet["document"])
            continue
        results.append(measure(sheet["document"], "document.pdf", saved[sheet["sha256"]].read_bytes(),
                               sheet["rules"], judged=sheet.get("judged", ()), language=sheet["language"],
                               collection="real"))
    return results, absent


def contradictions(number: int) -> list[dict]:
    """Guides used together: what the program says contradicts itself, and
    whether anything about it could reach a report without a decision."""
    corpus = importlib.import_module(ROUNDS[number])
    results = []
    for name, (guides, expected) in corpus.TOGETHER.items():
        profile = Profile(name=name)
        for guide in guides:
            read = store.read_document(guide.file_name, guide.data(), ocr=bool(guide.ocr),
                                       ocr_language=guide.ocr or "eng")
            profile.sources.append(read.source)
            profile.rules += read.rules
        found = {conflict.key for conflict in apply.conflicts(profile)}
        for rule in profile.rules:          # even if every proposal was confirmed at once
            rule.decide(CONFIRMED)
        report = _report()
        open_ = {rule.id for conflict in apply.conflicts(profile) if conflict.open for rule in conflict.rules}
        reached = {rule.id for change in apply.changes(profile, report, "en") for rule in change.rules}
        results.append({"name": name, "expected": sorted(expected), "found": sorted(found & set(expected)),
                        "missed": sorted(set(expected) - found), "false": sorted(found - set(expected)),
                        "reached_a_report_undecided": len(open_ & reached)})
    return results


# ----------------------------------------------------------- the numbers
def total(results: list[Measured]) -> dict:
    numbers: dict[str, int] = {}
    for result in results:
        for name, value in result.numbers().items():
            numbers[name] = numbers.get(name, 0) + value
    proposals = numbers.get(FOUND, 0) + numbers.get(WRONG_VALUE, 0) + numbers.get(WRONG_SCOPE, 0) + \
        numbers.get(FALSE, 0) + numbers.get(UNLISTED, 0) + numbers.get("right_optional", 0)
    right = numbers.get(FOUND, 0) + numbers.get(UNLISTED, 0) + numbers.get("right_optional", 0)
    numbers["share_found"] = round(numbers.get(FOUND, 0) / numbers["listed"], 3) if numbers.get("listed") else None
    numbers["share_right"] = round(right / proposals, 3) if proposals else None
    return numbers


def _line(entry: dict) -> dict:
    return {name: entry[name] for name in ("page", "kind", "place", "works", "relation", "value") if entry.get(
        name) not in (None, [], "")}


def _said(rule) -> dict:
    return _line({"page": rule.where.get("page"), "kind": rule.kind, "place": rule.place, "works": rule.works,
                  "relation": rule.relation, "value": rule.value})


def as_data(results: list[Measured]) -> list[dict]:
    """For the published file: numbers, and kinds and values without words of a document."""
    return [{"document": result.name, "language": result.language, "pages": result.pages,
             "seconds": round(result.seconds, 1), "numbers": result.numbers(), "support": result.statuses,
             "not_found": [{**_line(entry), "outcome": outcome, **({"proposed": _said(rule)} if rule else {})}
                           for entry, outcome, rule, _ in result.listed if outcome != FOUND],
             "faults": [{**_line(entry), "faults": faults, "proposed_strength": rule.strength}
                        for entry, _, rule, faults in (*result.listed, *result.maybe) if faults],
             "false": [_said(rule) for rule, outcome in result.extra if outcome == FALSE],
             "right_not_listed": [_said(rule) for rule, outcome in result.extra if outcome == UNLISTED]}
            for result in results]


def show(results: list[Measured]) -> None:
    """Everything that is not simply right, with the document's words: on the screen only."""
    for result in results:
        print(f"\n== {result.name} ({result.language}, {result.pages} p., {result.seconds:.1f} s): {result.numbers()}")
        for entry, outcome, rule, faults in (*result.listed, *result.maybe):
            if outcome != FOUND or faults:
                print("  ", outcome if outcome != FOUND else "+".join(faults), _line(entry), entry["strength"],
                      f"<- {_said(rule)} {rule.strength} «{rule.words[:160]}»" if rule else "")
        for rule, outcome in result.extra:
            if outcome != REPEAT:
                print("  ", outcome, _said(rule), rule.strength, f"«{rule.words[:200]}»")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--round", type=int, choices=sorted(ROUNDS), default=max(ROUNDS))
    parser.add_argument("--documents", type=Path, help="the folder with the public guides")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--show", action="store_true", help="show every difference with the document's words")
    arguments = parser.parse_args(argv)
    data = {"round": arguments.round, "reader": reading.READER,
            "reader_sha256": hashlib.sha256(Path(reading.__file__).read_bytes()).hexdigest(), "collections": {}}
    collections = {"invented": invented(arguments.round)}
    if arguments.documents:
        collections["real"], absent = real(arguments.round, arguments.documents)
        if absent:
            print("Not in the folder:", ", ".join(absent))
    for name, results in collections.items():
        data["collections"][name] = {"total": total(results), "documents": as_data(results)}
        print(name, json.dumps(data["collections"][name]["total"]))
        if arguments.show:
            show(results)
    data["contradictions"] = contradictions(arguments.round)
    print("contradictions", json.dumps(data["contradictions"], ensure_ascii=False))
    if arguments.json:
        arguments.json.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
