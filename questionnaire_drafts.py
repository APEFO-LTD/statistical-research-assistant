"""Drafts of questionnaires, saved while they are written (docs D45).

A published questionnaire never changes (``survey_storage``). What a
researcher writes before publishing is a draft: a JSON file of its own in the
folder ``drafts`` beside the published ones. It is written at every change, so
closing the program, another questionnaire or a power cut loses nothing, and
no draft ever replaces another one.

A file that cannot be read is left where it is and named; it is never deleted
or overwritten by the program.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time
import uuid

FORMAT = 1
FOLDER = "drafts"
_ID = re.compile(r"[0-9a-f]{32}")


@dataclass
class Draft:
    """A questionnaire as it is now, also while it is not complete yet."""

    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    title: str = ""
    description: str = ""                  # what the participants read first
    questions: list[dict] = field(default_factory=list)
    # Where it comes from: ``origin`` (words for the page), ``based_on`` and
    # ``family`` (a published version), ``project``, ``source`` (an instrument).
    about: dict = field(default_factory=dict)
    place: dict = field(default_factory=dict)      # the question and the view left last
    saved_at: str = ""

    @property
    def empty(self) -> bool:
        return not (self.title.strip() or self.description.strip() or self.questions)


def folder(root: str | Path) -> Path:
    return Path(root).expanduser().resolve() / FOLDER


def _file(root: str | Path, draft_id: str) -> Path:
    if not _ID.fullmatch(draft_id):
        raise ValueError("Unknown draft.")
    return folder(root) / f"{draft_id}.json"


def save(root: str | Path, draft: Draft) -> Path:
    """Write the draft in one step: a reader finds the former or the new
    version, never a part of one."""
    path = _file(root, draft.id)
    path.parent.mkdir(parents=True, exist_ok=True)
    draft.saved_at = datetime.now(timezone.utc).isoformat(timespec="microseconds")
    text = json.dumps({"format": FORMAT, **asdict(draft)}, ensure_ascii=False)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(text, encoding="utf-8")
    for pause in (0.02, 0.05, 0.1, None):
        try:
            os.replace(temporary, path)
            break
        except PermissionError:     # Windows: a virus scanner is reading the last one
            if pause is None:
                raise
            time.sleep(pause)
    return path


def _read(path: Path) -> Draft:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("format") != FORMAT or data.get("id") != path.stem:
        raise ValueError("Not a draft of this version.")
    if not isinstance(data.get("questions"), list) or \
            not all(isinstance(q, dict) for q in data["questions"]):
        raise ValueError("The questions of the draft cannot be read.")
    return Draft(**{f.name: data[f.name] for f in fields(Draft) if f.name in data})


def load(root: str | Path, draft_id: str) -> Draft:
    return _read(_file(root, draft_id))


def list_drafts(root: str | Path) -> tuple[list[Draft], list[str]]:
    """(the drafts, the one saved last first; the files that cannot be read)."""
    found, unread = [], []
    directory = folder(root)
    for path in sorted(directory.glob("*.json")) if directory.is_dir() else ():
        try:
            found.append(_read(path))
        except (OSError, ValueError, TypeError):
            unread.append(path.name)
    return sorted(found, key=lambda draft: draft.saved_at, reverse=True), unread


def delete(root: str | Path, draft_id: str) -> None:
    _file(root, draft_id).unlink(missing_ok=True)
