"""How long the answers of a questionnaire are kept (docs D56C, section 5).

The day stands in the information that a participant saw, and a response names
that information by its fingerprint. So the day that counts is the earliest
one that somebody whose answer is here was told, not the one that a later text
names. The researcher can keep answers longer; that needs a reason, and both
stand in the history.

**The program reminds and never deletes by itself.**
"""

from __future__ import annotations

from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path

import survey_collection as sc
import survey_forms
import survey_history as history
from survey_storage import SurveyDefinition, list_surveys, response_count

SOON = 30                       # days before the end from which the program reminds
REASON = 2000                   # characters


@dataclass(frozen=True)
class Keeping:
    """``until``: the last day that counts now, "" when no response here names
    one. ``told``: what participants were told. ``longer``: the later day that
    the researcher noted, with the reason. ``undated``: responses without a
    day: given on this computer, or on a page that did not have one yet."""

    until: str = ""
    told: str = ""
    longer: dict | None = None
    days: int = 0
    undated: int = 0
    responses: int = 0

    @property
    def state(self) -> str:
        """``none``, ``running``, ``soon`` or ``over``."""
        return "none" if not self.until else "over" if self.days < 0 else "soon" if self.days <= SOON else "running"


def keeping(root: str | Path, survey_id: str, today: date | None = None) -> Keeping:
    count = response_count(root, survey_id)
    if not count:
        return Keeping()
    days = {one.fingerprint: one.content.get("kept_until", "") for one in survey_forms.kept(root, survey_id, "information")}
    named = Counter(days.get(origin.get("information"), "") for origin in sc.origins(root, survey_id).values())
    named.pop("", None)
    told, longer = min(named, default=""), survey_forms.settings(root, survey_id).get("longer")
    if longer is not None and longer["until"] <= told:
        longer = None                                   # the texts themselves name a later day now
    until = longer["until"] if longer else told
    left = (date.fromisoformat(until) - (today or date.today())).days if until else 0
    return Keeping(until, told, longer, left, count - sum(named.values()), count)


def problem(root: str | Path, survey_id: str, until: str, reason: str) -> str:
    """Why the time cannot be changed like this: ``day``, ``earlier``,
    ``reason``, ``reason_long``, or ""."""
    now = keeping(root, survey_id)
    if not sc.is_day(until):
        return "day"
    if until <= max(now.told, now.until):
        return "earlier"
    return "reason" if not reason.strip() else "reason_long" if len(reason.strip()) > REASON else ""


def keep_longer(root: str | Path, survey_id: str, until: str, reason: str) -> None:
    if why := problem(root, survey_id, until, reason):
        raise ValueError(why)
    value = {"until": until, "reason": reason.strip(), "on": date.today().isoformat()}
    with closing(sc._open(root, survey_id)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        survey_forms.tables(db)
        db.execute("INSERT INTO settings VALUES ('longer', ?) ON CONFLICT (name) DO UPDATE SET value = excluded.value", (json.dumps(value, ensure_ascii=False),))
        history.add(db, "longer", until=until, reason=value["reason"])


def checked_longer(value) -> dict:
    """What stands in the settings, or ValueError."""
    if not isinstance(value, dict) or not sc.is_day(value.get("until")) or not sc.is_day(value.get("on")) or not str(value.get("reason") or "").strip():
        raise ValueError("longer")
    return {"until": value["until"], "reason": str(value["reason"])[:REASON], "on": value["on"]}


def due(root: str | Path, today: date | None = None) -> list[tuple[SurveyDefinition, Keeping]]:
    """The questionnaires whose time is over or nearly over, the most urgent
    first."""
    found = []
    for survey in list_surveys(root):
        now = keeping(root, survey.survey_id, today)
        if now.state in ("soon", "over"):
            found.append((survey, now))
    return sorted(found, key=lambda one: one[1].until)


__all__ = ["Keeping", "SOON", "checked_longer", "due", "keep_longer", "keeping", "problem"]
