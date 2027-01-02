"""A demonstration of a questionnaire as a file for participants (docs D56B):
the questionnaire, a key with its password, the page in three languages, the
files that 40 invented people gave back, with some that the program has to
refuse, and the mail of one of them who takes the answers back.

    python tools/demonstration_study.py <folder>

The questions, the people, their answers and the key are the same at every
run; only the encryption is fresh each time, as it has to be. **The key is
public**: whoever has this file can make it. It is for this demonstration and
for nothing else. No answer of a person is in it.
"""

from __future__ import annotations

from functools import lru_cache
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import questionnaire_file as qf  # noqa: E402
import questionnaire_presentation as qp  # noqa: E402
import questionnaire_theme as qt  # noqa: E402
import respondent_cases as cases  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_form  # noqa: E402
import survey_forms  # noqa: E402
import survey_information as si  # noqa: E402
import survey_keys as keys  # noqa: E402
import survey_withdrawal as withdrawal  # noqa: E402
from survey_rules import clean_answers, validate_questions  # noqa: E402
from survey_storage import fingerprint  # noqa: E402

TITLE = "Calm before an examination (an invented study)"
ABOUT = "A demonstration with invented questions. It takes about three minutes."
PASSWORD = "invented answers only"
PEOPLE = 40
IDENTITY, COLLECTION = (hashlib.sha256(f"demonstration {part}".encode()).hexdigest()[:32]
                        for part in ("questionnaire", "collection"))
RETURNS = {"en": "This is a demonstration: open the file in the program yourself.",
           "lv": "Šī ir demonstrācija: atveriet failu programmā paši.",
           "ru": "Это демонстрация: откройте файл в программе сами."}
# What the invented people are told. A real study writes its own.
INFORMATION = si.checked({
    "fields": {"responsible": "Nobody: this is a demonstration with invented people.", "contact": "This address does not exist: study@example.org",
               "purpose": "To show how a questionnaire is given out and comes back.", "asked": "Thirteen questions about an invented examination. About three minutes.",
               "kept": "As long as you keep these files.", "withdraw": "Send the code of your answers to the address above."},
    "kept_until": "2036-12-31", "withdraw_until": "2027-06-30",
    "choices": [{"id": "quote", "content": "Words of mine may be quoted without my name."}, {"id": "reuse", "content": "My answers may be kept for another invented study."}]})
# The scale compact, everything else by section.
PRESENTATION = {"way": "section"}
HARD = ("Not enough sleep", "Lectures in the morning after a late shift", "Maz laika mācībām",
        "Мало времени на учёбу", "Exams and work\nin the same week", "=nothing, really")
ANSWERS = "15_answers"
WITHDRAWS = 11                           # the place of the invented person who changes their mind


def questions() -> list[dict]:
    """One question of every kind, two rules, and a scale with a reversed item."""
    made = []
    for question in cases.every_kind():
        question = dict(question)
        if question["key"] == "programme":
            question["options"] = ["Business", "Engineering", "Arts", "Something else"]
        made.append(question)
    return validate_questions(made)


def key():
    seed = int.from_bytes(hashlib.sha256(b"demonstration key, for invented answers only").digest(), "big")
    return keys._from_scalar(keys.to_text((seed % (2 ** 255) + 1).to_bytes(32, "big")))


def collection() -> sc.Collection:
    return sc.Collection(id=COLLECTION, survey_id=IDENTITY, identity=IDENTITY, version=1,
                         fingerprint=fingerprint(TITLE, ABOUT, questions()),
                         public_key=keys.public_text(key()), created_on="2026-12-01",
                         state={"copy_checked_on": "2026-12-01"})


@lru_cache(maxsize=1)
def people() -> list[tuple[str, str, dict]]:
    """[(code of the response, day, answers)] of the invented people. Who is
    calm agrees with the calm statements and disagrees with the anxious one."""
    r, made, asked = random.Random(56), [], questions()
    while len(made) < PEOPLE:
        calm = r.gauss(3.3, .9)

        def code(r=r, calm=calm) -> int:
            return min(5, max(1, round(calm + r.gauss(0, .7))))

        given = {"consent": True, "programme": r.choices(asked[1]["options"], (14, 12, 8, 6))[0],
                 "works": r.choices(("Yes", "No"), (6, 4))[0]}
        if given["programme"] == "Something else":
            given["other"] = r.choice(("Law", "Medicine", "Mūzika", "Философия"))
        if given["works"] == "Yes":
            given["hours"] = r.choice((8, 10, 12.5, 16, 20, 24, 30, 40))
            if given["hours"] > 20 and r.random() < .7:
                given["tired"] = r.choice(HARD)
        *places, none = asked[6]["options"]
        given["sources"] = [place for place in places if r.random() < .55] or [none]
        given.update(calm_1=code(), calm_2=code(), calm_3=6 - code())
        if r.random() < .15:
            given[f"calm_{r.randint(1, 3)}"] = r.choice(("DK", "PNA"))
        if r.random() < .9:
            given["mood"] = code()
        if r.random() < .8:
            given["examined"] = f"2026-{r.randint(9, 11):02}-{r.randint(1, 28):02}"
        given["sure"] = min(7, max(1, round(calm + 1.5 + r.gauss(0, 1))))
        clean_answers(asked, given, exact=True)          # what the page would let through
        made.append((cases.identifier(r), f"2026-12-{r.randint(2, 14):02}", given))
    return made


def look() -> dict:
    """How the page of the demonstration shows its questions."""
    first = next(q["key"] for q in questions() if q.get("section"))
    return {"presentation": qp.checked({**PRESENTATION, "sections": {first: "compact"}}, questions()), "theme": qt.built_in("default", "device"),
            "welcome": {"heading": "Welcome"}, "end": {"heading": "Thank you", "text": "You are very kind, for somebody who was invented."}}


def shown(code: str) -> dict:
    """What a response says of the page: the one in English, with the choices
    of this invented person."""
    r = random.Random(code)
    form = survey_form.made(TITLE, ABOUT, questions(), collection=collection(), language="en", asks_in="en", returns=RETURNS["en"],
                            information=INFORMATION, **look())[1]
    return {"form": survey_forms.fingerprint(form), "information": survey_forms.fingerprint(INFORMATION),
            "choices": {"quote": r.choice((True, True, False)), "reuse": r.choice((True, False, None))}}


def answer_files() -> dict[str, bytes]:
    """What came back: 40 responses, two of them twice, and five files that
    are no response to this questionnaire."""
    study, everybody = collection(), people()
    name = "sayviq-answers-{}.txt".format
    found = {name(code[:8]): cases.response_text(study, given, code, day=day, **shown(code)).encode()
             for code, day, given in everybody}
    for code, _, _ in everybody[4:6]:                    # as a browser names a second download
        found[name(f"{code[:8]} (1)")] = found[name(code[:8])]
    whole = found[name(everybody[0][0][:8])].decode()
    place = len(whole) - 40
    found[name("changed-on-the-way")] = (
        whole[:place] + ("A" if whole[place] != "A" else "B") + whole[place + 1:]).encode()
    other = sc.Collection(**{**study.__dict__, "id": hashlib.sha256(b"another study").hexdigest()[:32]})
    found[name("of-another-study")] = cases.response_text(other, everybody[1][2], "a" * 32).encode()
    found[name("made-by-hand")] = cases.response_text(
        study, {**everybody[2][2], "sure": 9}, "b" * 32, **shown("b" * 32)).encode()
    found[survey_form.file_name(TITLE, 1)] = page("en").encode()
    found["photo of the noticeboard.png"] = b"\x89PNG\r\n\x1a\n" + bytes(200)
    return found


def mail() -> str:
    """What an invented person writes who takes the answers back. The code is
    the one of the receipt that the page offers at the end."""
    return ("To: study@example.org\nSubject: My answers\n\nHello,\n\nI took part in your study before the examination and have changed my mind. "
            f"Please delete my answers.\n\nThe receipt has this code: {withdrawal.shown(people()[WITHDRAWS][0])}\n\nKind regards,\nsomebody who was invented\n")


def page(language: str) -> str:
    return survey_form.page(TITLE, ABOUT, questions(), collection=collection(), language=language,
                            asks_in="en", returns=RETURNS[language], information=INFORMATION, **look())


def files() -> dict[str, bytes]:
    """{name: content}, in the order of docs/OWNER_ACCEPTANCE.md."""
    def written(data: dict) -> bytes:
        return (json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode()

    questionnaire = qf.contents(TITLE, ABOUT, questions(), language="en", rights="own", version=1,
                                about={"family": IDENTITY, "published_at": "2026-12-01T09:00:00+00:00"},
                                program="demonstration")
    return {
        f"12_demo_questionnaire{qf.SUFFIX}": written(questionnaire),
        f"13_demo_key{sc.COPY_SUFFIX}": written(sc.copy_data(collection(), key(), PASSWORD, TITLE, "demonstration")),
        **{f"14_page_for_participants_{language}.html": page(language).encode() for language in survey_form.LANGUAGES},
        **{f"{ANSWERS}/{name}": content for name, content in answer_files().items()},
        "16_mail_of_somebody_who_withdraws.txt": mail().encode()}


def write(folder: Path) -> list[Path]:
    made = []
    for name, content in files().items():
        path = Path(folder) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        made.append(path)
    return made


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__.split("\n\n")[1].strip())
    for path in write(Path(sys.argv[1])):
        print(path.name, path.stat().st_size)
