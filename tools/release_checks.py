"""May a draft of a release be made from this commit?

    python tools/release_checks.py checks.tsv

`checks.tsv` holds the checks of the commit as GitHub knows them, one in a
line: name, status, conclusion (.github/workflows/release.yml). Every check
that a release rests on has to have run on the commit itself and to have
passed. A pull request may leave some of them out, because it does not touch
their files; `main` gets all of them with every merge.
"""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Iterable

# What each of them shows and what it does not: docs/CI_COVERAGE.md.
NEEDED = (
    "gui-journeys", "installer", "update", "native-dpi", "windows-ocr-bundle", "build (a)", "build (b)", "compare",
    "macos-application", "macos-tests",
    "unittest", "pruned-runtime", "windows-sqlite", "windows-research-journey",
    "windows-participants", "mac-participants", "linux-participants", "workspace-screenshots",
)
NOT_NEEDED = {
    "packaging-ab": "an experiment that compares ways of packaging; no release uses them",
    "rehearsal": "the steps of a release in a pull request; the draft takes them itself",
    "draft": "the job itself, which asks for the others",
    "preview-channel": "runs after a release was published",
}


def problems(rows: Iterable[tuple[str, str, str]]) -> list[str]:
    """What keeps a draft from being made, one sentence for each check."""
    runs: dict[str, list[tuple[str, str]]] = {}
    for name, status, conclusion in rows:
        runs.setdefault(name, []).append((status, conclusion))
    found = []
    for name in NEEDED:
        if name not in runs:
            found.append(f"{name} has not run on this commit")
        for status, conclusion in runs.get(name, []):
            if status != "completed":
                found.append(f"{name} is not finished ({status})")
            elif conclusion != "success":
                found.append(f"{name} did not pass ({conclusion})")
    return found


def main() -> int:
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    found = problems((line.split("\t") + ["", ""])[:3] for line in lines if line.strip())
    for one in found:
        print(f"::error::{one}")
    if not found:
        print(f"All {len(NEEDED)} checks that a release rests on have passed on this commit.")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
