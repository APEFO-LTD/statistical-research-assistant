"""A profile of requirements as a file for somebody else (docs D54).

``<name>.requirements.json`` holds what a colleague needs to use the same
rules: the name of the profile, what the documents are called and where they
are published, the rules with the sentences they come from, the corrections
and the settled contradictions with their reasons. It is written from a list
of fields, so what is not listed cannot slip in. Left out are the documents
themselves and the names of their files, the researcher's notes and the
history of clicks; projects, data, answers and keys were never part of a
profile.

A file is somebody else's text. It is measured before it is read, checked
field by field (``Profile.from_dict``), and it becomes a profile of its own:
nothing on this computer is replaced. What the sender confirmed is a proposal
here, and the page says that the sender had confirmed it.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import tempfile

import app_identity
from requirement_rules import (
    CONFIRMED, PROPOSED, REJECTED, Profile, RequirementError, digest, new_id, now, plain,
)

FORMAT, VERSION = "sayviq-requirements", 1
SUFFIX = ".requirements.json"
MOST_BYTES = 8 * 1024 * 1024
_SOURCE = ("id", "kind", "title", "level", "institution", "faculty", "programme", "used_for", "language",
           "dated", "url", "sha256", "pages")
_RULE = ("id", "source", "fingerprint", "kind", "place", "works", "relation", "value", "said", "strength",
         "qualifiers", "conditions", "exceptions", "words", "where", "also", "doubts", "state", "by_hand", "read")
_DECISION = ("about", "between", "seen", "chosen", "reason", "at")


class ProfileFileError(ValueError):
    """``key`` says what is wrong: not_json, other, newer, size, damaged."""

    def __init__(self, key: str):
        super().__init__(key)
        self.key = key


def contents(profile: Profile) -> dict:
    """What the file holds: documents that count now, with their rules."""
    data = profile.to_dict()
    active = {source.id for source in profile.sources if not source.replaced}
    body = {
        "name": profile.name, "about": profile.about, "based_on": profile.based_on,
        "sources": [{name: source[name] for name in _SOURCE} for source in data["sources"] if source["id"] in active],
        "rules": [{name: rule[name] for name in _RULE} for rule in data["rules"] if rule["source"] in active],
        "decisions": [{name: decision[name] for name in _DECISION} for decision in data["decisions"]]}
    return {"format": FORMAT, "version": VERSION, "made_with": f"{app_identity.PRODUCT} "
            f"{app_identity.build_info().version}", "saved_at": now(), "fingerprint": digest(body), "profile": body}


def file_name(profile: Profile) -> str:
    stem = re.sub(r"[^\w\- ]+", "", profile.name, flags=re.UNICODE).strip().replace(" ", "_")
    return f"{stem[:60] or 'requirements'}{SUFFIX}"


def write(path, profile: Profile) -> Path:
    path = Path(path)
    fd, temporary = tempfile.mkstemp(prefix=".tmp-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(contents(profile), stream, ensure_ascii=False, indent=1)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
    return path


def read(source) -> tuple[Profile, bool]:
    """A new profile from a file (its path or its bytes), and whether the file
    is as it was saved. Raises ``ProfileFileError``."""
    if isinstance(source, (bytes, bytearray)):
        data = bytes(source)
    else:
        if Path(source).stat().st_size > MOST_BYTES:
            raise ProfileFileError("size")
        data = Path(source).read_bytes()
    if len(data) > MOST_BYTES:
        raise ProfileFileError("size")
    try:
        whole = json.loads(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError, RecursionError) as error:
        raise ProfileFileError("not_json") from error
    if not isinstance(whole, dict) or whole.get("format") != FORMAT:
        raise ProfileFileError("other")
    if whole.get("version") != VERSION:
        raise ProfileFileError("newer")
    body = whole.get("profile")
    if not isinstance(body, dict):
        raise ProfileFileError("damaged")
    try:
        profile = Profile.from_dict({**body, "id": new_id(), "versions": []})
    except (RequirementError, TypeError, ValueError, AttributeError, KeyError, RecursionError) as error:
        raise ProfileFileError("size" if str(error) == "size" else "damaged") from error
    profile.name = plain(profile.name, 300).strip() or "—"
    profile.created_at = now()
    for item in profile.sources:
        # The document is with the sender; a built-in entry says so itself.
        item.kind = item.kind if item.kind in ("programme", "manual") else "file"
        item.file_name, item.size, item.found, item.replaces, item.replaced = "", 0, {}, "", False
    for rule in profile.rules:
        rule.before = {"how": "sent", "state": rule.state} if rule.state in (CONFIRMED, REJECTED) else {}
        rule.state, rule.decided_at, rule.note, rule.changes = PROPOSED, "", "", []
    for decision in profile.decisions:      # the reasons stay, the questions are open here
        decision.seen, decision.sent = "", True
    return profile, whole.get("fingerprint") == digest(body)
