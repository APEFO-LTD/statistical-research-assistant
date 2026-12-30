"""The synthetic example of the essential methods (docs D55).

``examples/sample_workshop.csv``: 120 invented students before and after a
workshop on preparing for exams. Nothing describes a real person or a real
study. The counts of its yes/no answers and of the programmes are set here, not
drawn, so that every result can be checked by hand (``docs/OWNER_ACCEPTANCE.md``);
only who gave which answer, and the measured values, come from a fixed seed.

    python tools/make_workshop_example.py            # writes the file
    python tools/make_workshop_example.py --check    # compares, writes nothing
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "examples" / "sample_workshop.csv"
SEED = 20261230
N = 120
PROGRAMMES = {"Business": 54, "Engineering": 36, "Social sciences": 30}
# "Do you feel ready for the exam?", before and after, of the same people.
READY = {("yes", "yes"): 40, ("yes", "no"): 8, ("no", "yes"): 37, ("no", "no"): 33,
         ("yes", ""): 1, ("", "no"): 1}
# "Would you recommend the workshop?" by its format.
RECOMMEND = {("evening", "yes"): 45, ("evening", "no"): 17, ("evening", ""): 4,
             ("weekend", "yes"): 48, ("weekend", "no"): 4, ("weekend", ""): 2}


def _listed(counts: dict) -> list:
    return [key for key, count in counts.items() for _ in range(count)]


def make() -> pd.DataFrame:
    chance = np.random.RandomState(SEED)

    def dealt(counts):
        """The answers of ``counts`` given out to the people by chance."""
        listed = _listed(counts)
        return [listed[place] for place in chance.permutation(len(listed))]

    ready, recommend = dealt(READY), dealt(RECOMMEND)
    prior = np.clip(np.round(chance.normal(58, 11, N)), 20, 95)
    practice = np.clip(np.round(3 + 0.06 * (prior - 58) + chance.gamma(2.2, 1.6, N), 1), 0, None)
    score = np.clip(np.round(24 + 0.62 * prior + 0.9 * practice + chance.normal(0, 7.5, N)), 0, 100)
    sleep = np.round(chance.normal(7.1, 0.9, N), 1)
    before = np.clip(np.round(chance.normal(3.6, 1.3, N)), 1, 7)
    after = np.clip(np.round(before + chance.normal(0.8, 1.1, N)), 1, 7)
    table = pd.DataFrame({
        "student": [f"W{number:03d}" for number in range(1, N + 1)],
        "programme": dealt(PROGRAMMES), "format": [form for form, _ in recommend],
        "sleep_hours": sleep, "practice_hours": practice, "prior_score": prior,
        "test_score": score, "confidence_before": before, "confidence_after": after,
        "ready_before": [first for first, _ in ready], "ready_after": [then for _, then in ready],
        "would_recommend": [answer for _, answer in recommend]})
    for column, missing in (("sleep_hours", 3), ("test_score", 4), ("confidence_after", 2)):
        table.loc[chance.choice(N, missing, replace=False), column] = np.nan
    for column in ("prior_score", "test_score", "confidence_before", "confidence_after"):
        table[column] = table[column].astype("Int64")
    return table


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare, write nothing")
    text = make().to_csv(index=False, lineterminator="\n")
    if parser.parse_args(argv).check:
        same = TARGET.is_file() and TARGET.read_bytes() == text.encode("utf-8")
        print("ok" if same else f"{TARGET.name} is not what this tool makes")
        return 0 if same else 1
    TARGET.write_bytes(text.encode("utf-8"))
    print(f"{TARGET.relative_to(ROOT)}: {len(text.splitlines()) - 1} people")
    return 0


if __name__ == "__main__":
    sys.exit(main())
