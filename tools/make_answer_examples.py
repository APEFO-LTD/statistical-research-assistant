"""The three synthetic examples of questions with several answers (docs D42).

Each is another way in which such a question reaches the program. All people
and answers are invented; nothing describes a real person or a real study.

* ``examples/sample_students.csv``, academic: a student survey made with the
  questionnaire builder (the template *Students*) and exported with its
  codebook. One question offers "None of these", one is asked only of those who
  work.
* ``examples/sample_volunteering.sav``, social research: an SPSS file with the
  two kinds of multiple response sets SPSS knows. PSPP writes it, not this
  program, so reading it is also a check against another program.
* ``examples/sample_customers.csv``, customer satisfaction: the export of an
  online form, with all answers in one cell, and a column for each answer that
  is empty when the answer was not ticked.

The numbers come from a fixed seed:

    python tools/make_answer_examples.py            # writes the files
    python tools/make_answer_examples.py --check    # compares, writes nothing
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest import mock
import uuid

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
EXAMPLES = ROOT / "examples"
STUDENTS, CODEBOOK = "sample_students.csv", "sample_students_codebook.json"
VOLUNTEERS, CUSTOMERS = "sample_volunteering.sav", "sample_customers.csv"
SEED = 20261223


def make_students(folder: Path) -> list[Path]:
    """140 students answer the questionnaire of the template *Students*."""
    from survey_storage import create_survey, export_survey_responses, submit_response
    from survey_ui import _template_questions

    rng = np.random.RandomState(SEED)
    questions = _template_questions("students")
    options = {q["key"]: q["options"] for q in questions if q.get("options")}
    chances = {"Psychology": (.62, .70, .45, .55, .48), "Sociology": (.66, .58, .50, .50, .40),
               "Education": (.55, .42, .30, .72, .44), "Business": (.34, .46, .28, .60, .66)}
    ids = iter(uuid.UUID(int=int.from_bytes(rng.bytes(16), "big"), version=4) for _ in range(200))
    with tempfile.TemporaryDirectory() as root, mock.patch("uuid.uuid4", lambda: next(ids)):
        survey = create_survey(root, "Fictional student survey: sources and work",
                               "Synthetic answers; no real people.", questions)
        for _ in range(140):
            programme = options["programme"][rng.choice(4, p=(.35, .2, .2, .25))]
            draw = rng.uniform(size=5) < chances[programme]
            sources = [option for option, ticked in zip(options["sources"], draw) if ticked]
            if not sources:                 # most say so, some skip the question
                sources = ["None of these"] if rng.uniform() < .6 else []
            elif rng.uniform() < .03:
                sources = []
            works = rng.uniform() < .52
            reasons = [option for option, chance in zip(options["work_reasons"],
                                                        (.81, .47, .22, .18))
                       if rng.uniform() < chance]
            submit_response(root, survey.survey_id, {
                "consent": True, "programme": programme, "sources": sources,
                "works": "Yes" if works else "No", "work_reasons": reasons if works else []})
        return list(export_survey_responses(root, survey.survey_id, folder / STUDENTS))


def volunteering() -> pd.DataFrame:
    """230 people; up to three reasons of those who volunteer, and where they
    follow the news (1 mentioned, 2 not mentioned, 9 no answer)."""
    rng, rows = np.random.RandomState(SEED + 1), []
    for number in range(1, 231):
        age = rng.choice(4, p=(.22, .27, .31, .20)) + 1
        volunteered = 1 if rng.uniform() < (.44, .33, .29, .38)[age - 1] else 2
        why = [None, None, None]
        if volunteered == 1:
            if rng.uniform() < .05:
                why[0] = 9
            else:
                given = rng.choice(6, size=rng.choice(3, p=(.42, .36, .22)) + 1, replace=False,
                                   p=(.30, .22, .17, .14, .11, .06)) + 1
                why[:len(given)] = map(int, given)
        chances = {1: (.22, .18, .06, .71, .83), 2: (.41, .30, .12, .74, .62),
                   3: (.63, .39, .27, .58, .37), 4: (.84, .47, .44, .29, .14)}[age]
        news = [9] * 5 if rng.uniform() < .03 else \
            [1 if rng.uniform() < chance else 2 for chance in chances]
        rows.append([number, age, volunteered, *why, *news])
    return pd.DataFrame(rows, columns=["id", "age_group", "volunteered", "why_1", "why_2",
                                       "why_3", "news_tv", "news_radio", "news_press",
                                       "news_web", "news_social"], dtype=object)


VOLUNTEERING_SYNTAX = """\
DATA LIST LIST NOTABLE FILE='data.txt' / {names} *.
VARIABLE LABELS id 'Respondent' age_group 'Age group'
  volunteered 'Did unpaid work for an organisation in the last 12 months'
  why_1 'Reason, first' why_2 'Reason, second' why_3 'Reason, third'
  news_tv 'Television' news_radio 'Radio' news_press 'Newspapers'
  news_web 'News websites' news_social 'Social networks'.
VALUE LABELS age_group 1 '18-29' 2 '30-44' 3 '45-64' 4 '65 and older'
  /volunteered 1 'Yes' 2 'No'
  /why_1 why_2 why_3 1 'To help other people' 2 'To meet people' 3 'To learn something new'
    4 'Someone asked me' 5 'I have free time' 6 'My faith or beliefs' 9 'No answer'
  /news_tv TO news_social 1 'Mentioned' 2 'Not mentioned' 9 'No answer'.
MISSING VALUES why_1 why_2 why_3 news_tv TO news_social (9).
VARIABLE LEVEL id age_group volunteered why_1 why_2 why_3 news_tv TO news_social (NOMINAL).
VARIABLE LEVEL age_group (ORDINAL).
FORMATS ALL (F8.0).
MRSETS
  /MCGROUP NAME=$why LABEL='Why did you volunteer?' VARIABLES=why_1 why_2 why_3
  /MDGROUP NAME=$news LABEL='Where do you follow the news?'
    VARIABLES=news_tv news_radio news_press news_web news_social VALUE=1.
SAVE OUTFILE='{target}'.
"""


def make_volunteering(folder: Path) -> list[Path]:
    """PSPP writes the file from its syntax: labels, missing codes and sets."""
    if shutil.which("pspp") is None:
        raise SystemExit("PSPP is not installed: the SPSS example cannot be made here.")
    frame, target = volunteering(), folder / VOLUNTEERS
    with tempfile.TemporaryDirectory() as work:
        rows = "\n".join(" ".join("." if value is None else str(value) for value in row)
                         for row in frame.itertuples(index=False))
        Path(work, "data.txt").write_text(rows + "\n", encoding="utf-8")
        Path(work, "make.sps").write_text(VOLUNTEERING_SYNTAX.format(
            names=" ".join(frame.columns), target=target), encoding="utf-8")
        done = subprocess.run(["pspp", "make.sps"], cwd=work, capture_output=True, text=True)
        if done.returncode or "error" in done.stdout.casefold() or not target.is_file():
            raise SystemExit(done.stdout + done.stderr)
    return [target]


SERVICES = ("Shop", "Online shop", "Delivery (courier, parcel locker)", "Customer service",
            "Loyalty card")
IMPROVE = ("Prices", "Choice of goods", "Waiting time", "Staff", "Returns")


def make_customers(folder: Path) -> list[Path]:
    """150 customers, as the export of an online form."""
    rng, rows = np.random.RandomState(SEED + 2), []
    for number in range(1, 151):
        visits = int(rng.choice((1, 2, 3, 4, 6, 8, 12), p=(.2, .22, .18, .16, .12, .08, .04)))
        satisfied = int(np.clip(np.rint(rng.normal(3.7, .95)), 1, 5))
        used = [name for name, chance in zip(SERVICES, (.78, .52, .38, .17, .44))
                if rng.uniform() < chance]
        chance = {1: .52, 2: .44, 3: .32, 4: .2, 5: .1}[satisfied]
        wish = [rng.uniform() < chance * weight for weight in (1.35, .9, 1.1, .5, .45)]
        rows.append({"customer": f"C{number:03}", "visits_per_month": visits,
                     "satisfaction": satisfied,
                     "Which of our services have you used?": ", ".join(used),
                     **{f"What should we improve? [{name}]": "Yes" if ticked else ""
                        for name, ticked in zip(IMPROVE, wish)}})
    target = folder / CUSTOMERS
    pd.DataFrame(rows).to_csv(target, index=False, encoding="utf-8", lineterminator="\n")
    return [target]


def content(path: Path):
    """What a file says, without the date that an SPSS file carries."""
    if path.suffix != ".sav":
        return path.read_bytes()
    import pyreadstat

    frame, meta = pyreadstat.read_sav(str(path), user_missing=True)
    return (frame.to_csv(index=False), meta.column_names_to_labels, meta.variable_value_labels,
            meta.missing_ranges, meta.mr_sets, meta.variable_measure)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary) if check else EXAMPLES
        makers = [make_students, make_customers]
        if not check or shutil.which("pspp"):
            makers.append(make_volunteering)
        made = [path for make in makers for path in make(folder)]
        changed = [path.name for path in made
                   if not (EXAMPLES / path.name).is_file()
                   or content(path) != content(EXAMPLES / path.name)] if check else []
    print(("Changed: " + ", ".join(changed)) if changed else
          f"{len(made)} files {'are as made' if check else 'written'}: "
          + ", ".join(path.name for path in made))
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
