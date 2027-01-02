"""The synthetic study of the Research Handbook (examples/handbook_study.csv).

One fictional dataset for every tutorial and every worked example of the
Handbook: 160 invented students, two invented questionnaires (their items
are no published instrument), two exam marks and a few background columns.
Nothing in it describes a real person or a real study.

The numbers come from a fixed seed, so the file can be made again byte for
byte (tests/test_research_handbook.py does it):

    python tools/make_handbook_sample.py            # writes the file
    python tools/make_handbook_sample.py --check    # compares, writes nothing
"""

from __future__ import annotations

import argparse
import csv
import io
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "examples" / "handbook_study.csv"
SEED = 20261222
N = 160
FACULTIES = ("Business", "Engineering", "Social sciences")


def _items(rng, factor, loadings, *, low=1, high=5, spread=1.05):
    """Whole-number answers low … high that share one factor."""
    middle = (low + high) / 2
    noise = rng.normal(size=(len(factor), len(loadings)))
    raw = factor[:, None] * np.asarray(loadings) + noise * np.sqrt(
        1 - np.asarray(loadings) ** 2)
    return np.clip(np.rint(middle + spread * raw), low, high).astype(int)


def make() -> list[dict]:
    """The rows, in order (``None`` is an unanswered cell)."""
    rng = np.random.RandomState(SEED)
    faculty = rng.permutation(np.repeat(np.arange(3), [54, 52, 54]))
    online = rng.permutation(np.repeat([0, 1], [82, 78]))
    works = (rng.uniform(size=N) < 0.45).astype(int)
    age = np.clip(np.rint(19 + rng.gamma(2.0, 1.6, size=N)), 18, 34).astype(int)
    sleep = np.clip(7.1 - 0.35 * works + rng.normal(scale=0.85, size=N), 4.5, 9.5)
    study = np.clip(14 + np.array([-1.5, 3.0, -0.5])[faculty] - 1.5 * works
                    + rng.normal(size=N) * np.array([3.5, 6.0, 4.5])[faculty], 2, 34)
    z_sleep = (sleep - 6.95) / 0.87
    z_study = (study - 13.6) / 5.2
    stress = -0.45 * z_sleep + 0.25 * works + rng.normal(scale=0.86, size=N)
    stress = (stress - stress.mean()) / stress.std()
    engagement = -0.42 * stress + 0.20 * z_study + rng.normal(scale=0.86, size=N)
    engagement = (engagement - engagement.mean()) / engagement.std()
    stress_items = _items(rng, stress, (0.78, 0.72, 0.75, 0.70, 0.66, 0.74))
    stress_items[:, 3] = 6 - stress_items[:, 3]          # stress_4 is worded the other way
    engagement_items = _items(rng, engagement, (0.72, 0.76, 0.68, 0.74, 0.65))
    ability = rng.normal(size=N)
    exam_1 = np.clip(np.rint(58 + 9.5 * ability + rng.normal(scale=6, size=N)), 20, 100)
    exam_2 = np.clip(np.rint(61 + 8.0 * ability + 2.4 * z_study + 2.6 * engagement
                             - 4.2 * online + rng.normal(scale=6.5, size=N)), 20, 100)
    chance = 1 / (1 + np.exp(-(0.75 + 0.75 * z_study + 0.55 * z_sleep)))
    passed = (rng.uniform(size=N) < chance).astype(int)
    rows = []
    for i in range(N):
        row = {"student_id": i + 1, "faculty": FACULTIES[faculty[i]],
               "course_format": "online" if online[i] else "on site", "works": int(works[i]),
               "age": int(age[i]), "sleep_hours": round(float(sleep[i]), 1),
               "study_hours": round(float(study[i]), 1)}
        row.update({f"stress_{k + 1}": int(v) for k, v in enumerate(stress_items[i])})
        row.update({f"engagement_{k + 1}": int(v) for k, v in enumerate(engagement_items[i])})
        row.update({"exam_1": int(exam_1[i]), "exam_2": int(exam_2[i]),
                    "passed_first_try": int(passed[i])})
        rows.append(row)
    # A few unanswered cells, as in any real survey.
    for column, count in (("sleep_hours", 3), ("stress_2", 2), ("stress_5", 1),
                          ("engagement_3", 2), ("exam_2", 4)):
        for i in rng.choice(N, size=count, replace=False):
            rows[int(i)][column] = None
    return rows


def text() -> str:
    rows = make()
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: "" if v is None else v for k, v in row.items()})
    return out.getvalue()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with the file, write nothing")
    options = parser.parse_args(argv)
    made = text()
    if options.check:
        same = TARGET.is_file() and TARGET.read_text(encoding="utf-8") == made
        print("same" if same else "different", TARGET)
        return 0 if same else 1
    TARGET.write_text(made, encoding="utf-8", newline="\n")
    print("written", TARGET, f"({N} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
