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

import questionnaire_presentation as qp
import survey_collection as sc
import survey_forms
import survey_withdrawal
from survey_storage import get_survey, response_count

_WAYS = {"section": ("by section", "pa sadaļām", "по разделам"), "compact": ("compact scale", "kompakta skala", "компактная шкала"),
         "single": ("one question at a time", "pa vienam jautājumam", "по одному вопросу"), "classic": ("as written", "kā uzrakstīts", "как написано")}
_TEXTS = {
    "version": ("Questionnaire “{title}”, version {version}: {count} responses", "Anketa „{title}“, versija {version}: atbildes {count}", "Анкета «{title}», версия {version}: ответов {count}"),
    "came": ("{files} came as files from the page for participants, {here} were given on the researcher's computer", "no dalībnieku lapas failiem {files}, pētnieka datorā {here}",
             "файлами со страницы для участников {files}, на компьютере исследователя {here}"),
    "form": ("form {number}, {way}, theme {theme}, made on {day}: {count}", "forma {number}, {way}, tēma {theme}, izveidota {day}: {count}", "форма {number}, {way}, тема {theme}, создана {day}: {count}"),
    "before": ("the page of the trial build: {count}", "izmēģinājuma versijas lapa: {count}", "страница пробной версии: {count}"),
    "unknown": ("a form made on another computer: {count}", "citā datorā izveidota forma: {count}", "форма, созданная на другом компьютере: {count}"),
    "forms": ("The questions were shown in this form: {forms}.", "Jautājumi tika rādīti šādā formā: {forms}.", "Вопросы показывались в такой форме: {forms}."),
    "forms_several": ("The questions were shown in several forms: {forms}.", "Jautājumi tika rādīti vairākās formās: {forms}.", "Вопросы показывались в нескольких формах: {forms}."),
    "not_same": ("“{title}”: the questions were shown in more than one form. Whether the forms measure the same was not examined here.",
                 "„{title}“: jautājumi tika rādīti vairāk nekā vienā formā. Vai formas mēra to pašu, šeit nav pētīts.",
                 "«{title}»: вопросы показывались больше чем в одной форме. Измеряют ли эти формы одно и то же, здесь не проверялось."),
    "beyond": ("“{title}”: form {number} goes beyond the rules of the instrument ({source}): {what}. The researcher allowed it.",
               "„{title}“: forma {number} pārsniedz instrumenta noteikumus ({source}): {what}. Pētnieks to atļāva.",
               "«{title}»: форма {number} выходит за правила методики ({source}): {what}. Исследователь это разрешил."),
    "beyond.ways": ("the way of showing", "rādīšanas veids", "способ показа"),
    "beyond.no_advance": ("going on by itself", "automātiska pāreja", "автоматический переход"),
    "beyond.no_pictures": ("a picture behind the questions", "attēls aiz jautājumiem", "изображение за вопросами"),
    "no_source": ("no source given", "avots nav norādīts", "источник не указан"),
    "withdrawn": ("“{title}”: responses that participants took back: {count}. They are deleted; results that were calculated with them are marked.",
                  "„{title}“: dalībnieku atsauktās atbildes: {count}. Tās ir dzēstas; ar tām aprēķinātie rezultāti ir atzīmēti.",
                  "«{title}»: ответов, отозванных участниками: {count}. Они удалены; рассчитанные с ними результаты помечены."),
    "time_over": ("“{title}”: responses that were deleted when their time of keeping was over: {count}. The results that stay cannot be calculated again.",
                  "„{title}“: atbildes, kas dzēstas, beidzoties glabāšanas laikam: {count}. Atlikušos rezultātus vairs nevar pārrēķināt.",
                  "«{title}»: ответов, удалённых по окончании срока хранения: {count}. Оставшиеся результаты больше нельзя пересчитать."),
}


@dataclass(frozen=True)
class Came:
    """``told``: sentences for the section on instruments; ``limits``: for the
    limitations."""

    told: tuple[str, ...] = field(default=())
    limits: tuple[str, ...] = field(default=())


def came(root: str | Path, survey_id: str, language: str) -> Came:
    place = {"en": 0, "lv": 1, "ru": 2}.get(language, 0)

    def t(key: str, **values) -> str:
        return _TEXTS[key][place].format(**values)

    survey, origins = get_survey(root, survey_id), sc.origins(root, survey_id)
    kept, count = survey_forms.kept(root, survey_id, "form"), response_count(root, survey_id)
    gone = survey_withdrawal.gone(root, survey_id)
    told, limits = [t("version", title=survey.title, version=survey.version, count=count) + ("" if origins else ".")], []
    if origins:
        told[0] += "; " + t("came", files=len(origins), here=count - len(origins)) + "."
        named = Counter(origin.get("form", "") for origin in origins.values())
        lines = [t("form", number=one.number, way=", ".join(_WAYS[way][place] for way in _ways(one.content["presentation"])), theme=one.content["theme"]["name"], day=one.made_on,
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
