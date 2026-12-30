"""What a report says about how the answers of a questionnaire came (docs D57
S6, D56C): in which forms the questions were shown, whether the rules of an
instrument were left, and how many responses were taken back.

These are sentences for a reader, in the language of the report, made from
what the database of the questionnaire holds. They say what happened and draw
no conclusion: whether two ways of showing the same questions measure the same
is a question for a study of its own.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from care_text import TEXTS
import questionnaire_presentation as qp
import survey_collection as sc
import survey_forms
import survey_withdrawal
from survey_storage import get_survey, response_count

@dataclass(frozen=True)
class Came:
    """``told``: sentences for the section on instruments; ``limits``: for the
    limitations."""

    told: tuple[str, ...] = field(default=())
    limits: tuple[str, ...] = field(default=())


def came(root: str | Path, survey_id: str, language: str) -> Came:
    place = {"en": 0, "lv": 1, "ru": 2}.get(language, 0)

    def t(key: str, **values) -> str:
        return TEXTS[f"qcame.{key}"][place].format(**values)

    survey, origins = get_survey(root, survey_id), sc.origins(root, survey_id)
    kept, count = survey_forms.kept(root, survey_id, "form"), response_count(root, survey_id)
    gone = survey_withdrawal.gone(root, survey_id)
    told, limits = [t("version", title=survey.title, version=survey.version, count=count) + ("" if origins else ".")], []
    if origins:
        told[0] += "; " + t("came", files=len(origins), here=count - len(origins)) + "."
        named = Counter(origin.get("form", "") for origin in origins.values())
        lines = [t("form", number=one.number, way=", ".join(t(f"way.{way}") for way in _ways(one.content["presentation"])), theme=one.content["theme"]["name"], day=one.made_on,
                   count=named[one.fingerprint]) for one in kept if named[one.fingerprint]]
        known = {one.fingerprint for one in kept}
        for key, amount in (("before", named[""]), ("unknown", sum(number for name, number in named.items() if name and name not in known))):
            if amount:
                lines.append(t(key, count=amount))
        several = len(lines) > 1 or bool(count - len(origins))
        told.append(t("forms_several" if len(lines) > 1 else "forms", forms="; ".join(lines)))
        if several:
            limits.append(t("not_same", title=survey.title))
        for one in kept:
            presentation = one.content["presentation"]
            pictures = bool(one.content["theme"].get("background"))
            if named[one.fingerprint] and (left := qp.beyond(presentation, pictures)):
                limits.append(t("beyond", title=survey.title, number=one.number, source=presentation["limits"].get("source") or t("no_source"),
                                what=", ".join(t(f"beyond.{name}") for name in left)))
    for kind in survey_withdrawal.KINDS:
        if gone.get(kind):
            limits.append(t(kind, title=survey.title, count=gone[kind]))
    return Came(tuple(told), tuple(limits))


def _ways(presentation: dict) -> list[str]:
    return list(dict.fromkeys([presentation["way"], *presentation["sections"].values()]))


__all__ = ["Came", "came"]
