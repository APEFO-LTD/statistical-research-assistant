"""The invented documents and data of the owner's manual checklist
(docs/OWNER_ACCEPTANCE.md).

    python tools/acceptance_files.py <folder>

Every file is made here from the fixtures of the tests; no wording is taken
from a published instrument, and there are no data of any person in them.
``tests/test_acceptance_files.py`` opens each one and compares it with what
the checklist says the researcher will see.
"""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import demonstration_study as demo  # noqa: E402
import requirement_fixtures as guides  # noqa: E402
import synthetic_documents as sd  # noqa: E402
import table_questionnaires as tq  # noqa: E402

CELLS = "   1   2   3   4"
REVERSED = "Apgriezti vērtējamie jautājumi: 2, 4"
TWO_LEVELS = (
    "1. О Вас", "1.1. Ваш возраст полных лет: ______", "1.2. Город, в котором Вы живёте: ______",
    "2. Ваши дни", "1 = никогда   2 = редко   3 = часто   4 = всегда")


def _two_levels() -> list[tq.Block]:
    days = [f"2.{k}. {text}{CELLS}" for k, text in enumerate(tq.STATEMENTS["ru"][:6], 1)]
    return [tq.Block("title", tq.TITLES["ru"]), *(tq.Block("text", x) for x in (*TWO_LEVELS, *days))]


def _with_reversed() -> list[tq.Block]:
    return [tq.Block("title", tq.TITLES["lv"]), tq.table("lv", numbers=True),
            tq.Block("text", REVERSED),
            tq.Block("text", "Kopvērtējumu iegūst, saskaitot visus punktus.")]


def _nobody_failed_in_one_course() -> bytes:
    """60 invented people in three courses. Everybody in course C passed, so a
    logistic regression has no finite odds ratio for that course (D55)."""
    rows = ["person,course,hours,passed"]
    for k in range(60):
        course, hours = "ABC"[k % 3], 2 + 7 * k % 11
        passed = course == "C" or (hours + 5 * k % 7) > 8
        rows.append(f"P{k + 1:02d},{course},{hours},{'yes' if passed else 'no'}")
    return ("\n".join(rows) + "\n").encode()


def _a_copy_and_a_year() -> bytes:
    """80 invented people. The minutes are the hours times 60, so the two hold
    the same thing; the year is a predictor whose zero is far from every person
    (D55D)."""
    rows = ["person,year,hours,minutes,score,passed"]
    for k in range(80):
        year, hours = 2015 + 3 * k % 10, 2 + 7 * k % 11
        score = 40 + 3 * hours + 7 * k % 13
        passed = (year - 2014) + 11 * k % 17 > 12
        rows.append(f"P{k + 1:02d},{year},{hours},{60 * hours},{score},{'yes' if passed else 'no'}")
    return ("\n".join(rows) + "\n").encode()


FILES = {
    "1_table_without_numbers_ru.pdf": lambda: tq.as_pdf(tq.eleven("ru")),
    "1_table_without_numbers_ru.docx": lambda: tq.as_docx(tq.eleven("ru")),
    "2_two_items_without_a_number_en.pdf": lambda: sd.numbered_items_pdf(28, unprinted=(9, 21)),
    "3_three_parts_en.pdf": lambda: sd.numbered_items_pdf(
        12, above=sd.ABOUT_THE_RESPONDENT, below=sd.ABOUT_THE_DAY),
    "4_reverse_keyed_items_lv.docx": lambda: tq.as_docx(_with_reversed()),
    "5_numbers_of_two_levels_ru.docx": lambda: tq.as_docx(_two_levels()),
    # Requirements from one's own documents (D54): a faculty, a journal, a scan, the faculty a year later.
    "6_guide_of_a_faculty_ru.pdf": lambda: guides.thesis_guide("ru"),
    "7_instructions_of_a_journal_en.pdf": guides.journal_guide,
    "8_scanned_guide_lv.pdf": lambda: guides.scanned_guide("lv"),
    "9_newer_guide_of_the_faculty_ru.pdf": lambda: guides.newer_guide("ru"),
    # Data for the statistics (D55); the other two datasets are the program's own samples.
    "10_nobody_failed_in_one_course.csv": _nobody_failed_in_one_course,
    "11_a_copy_and_a_year.csv": _a_copy_and_a_year,
}


def write(folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    for name, make in FILES.items():
        (path := folder / name).write_bytes(make())
        made.append(path)
    # A questionnaire as a file for participants (D56B): 12 to 15.
    return made + demo.write(folder)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__.split("\n\n")[1].strip())
    for path in write(Path(sys.argv[1])):
        print(path.name, path.stat().st_size)
