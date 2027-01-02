"""The inventory table of docs/ACADEMIC_REQUIREMENTS.md, from its data.

    python tools/requirements_table.py            # write the table into the document
    python tools/requirements_table.py --check    # is the table current?

``handbook/academic_requirements.json`` is the one place where the
universities' rules are kept: the Handbook's article *Requirements of your
university*, the PDF manuals and this table are made from it.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import research_handbook as rh  # noqa: E402

DOCUMENT = ROOT / "docs" / "ACADEMIC_REQUIREMENTS.md"
START, END = "<!-- inventory: tools/requirements_table.py -->\n", "<!-- /inventory -->\n"
SCOPES = {"institution": "Whole university", "faculty": "Faculty", "programme": "Programme"}


def table() -> str:
    data = rh.requirements()
    names = {u["id"]: u["name"]["en"] for u in data["universities"]}
    lines = []
    for university in names:
        lines += [f"### {names[university]}", "",
                  "| Level | Applies to | Document (link) and its date | What it asks for |",
                  "|---|---|---|---|"]
        for profile in (p for p in data["profiles"] if p["university"] == university):
            document = profile["document"]
            rules = "<br>".join(f"• {r['text']['en']} *({r['where']['en']})*"
                                for r in profile["rules"])
            lines.append(
                f"| {SCOPES[profile['scope']]} | {profile['title']['en']}: "
                f"{profile['applies']['en']} | [{document['title']}]({document['url']}); "
                f"{document['approved']['en']} | {rules} |")
        lines.append("")
    lines += ["### Documents that could not be read", ""]
    lines += [f"- {names[d['university']]}: {d['title']} ({d['reason']})." for d in data["not_read"]]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args(argv)
    text = DOCUMENT.read_text(encoding="utf-8")
    before, _, rest = text.partition(START)
    old, _, after = rest.partition(END)
    if not after:
        raise SystemExit(f"{DOCUMENT.name}: the markers of the table are missing")
    if options.check:
        print("same" if old == table() else "different", DOCUMENT.name)
        return 0 if old == table() else 1
    DOCUMENT.write_text(before + START + table() + END + after, encoding="utf-8", newline="\n")
    print("written", DOCUMENT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
