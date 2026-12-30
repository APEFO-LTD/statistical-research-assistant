"""Bring the list of texts that wait for a native reader up to date.

``docs/product/sai/DRAFT_TEXTS.md`` shows every drafted text of the interface
in three languages, and ``tests/test_sai_brand.py`` holds it equal to the
program. After a change of texts::

    python tools/draft_texts.py "Title of the section for new texts (D57)"

Rows that are there get the words of today, rows of texts that are gone are
taken out, and new texts go into the section with that title, at the end. A
row is one line: where a text begins a new line, the list says ``<br>``.
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PAGE = ROOT / "docs" / "product" / "sai" / "DRAFT_TEXTS.md"
HEAD = "| Key | English | Latvian | Russian |\n|---|---|---|---|\n"
ROW = re.compile(r"\| `([^`]+)` \| ")


def updated(text: str, texts: dict[str, tuple[str, str, str]], drafted: set[str], section: str) -> str:
    row = lambda key: "| `{}` | {} | {} | {} |".format(key, *(words.replace("\n", "<br>") for words in texts[key]))  # noqa: E731
    lines, there = [], set()
    for line in text.split("\n"):
        found = ROW.match(line)
        if found:
            key = found[1]
            if key not in texts:
                continue
            there.add(key)
            line = row(key)
        lines.append(line)
    text, new = "\n".join(lines).rstrip("\n"), sorted(drafted - there)
    if new:
        title = f"## {section}"
        if title not in text:
            text += f"\n\n{title}\n\n{HEAD}".rstrip("\n")
        start = text.index(title)
        end = text.find("\n## ", start + 5)
        end = len(text) if end < 0 else end
        text = text[:end].rstrip("\n") + "\n" + "\n".join(map(row, new)) + "\n" + text[end:]
    return text.rstrip("\n") + "\n"


def main(arguments: list[str]) -> int:
    from workspace_text import SAI_DRAFT_KEYS, T

    before = PAGE.read_text(encoding="utf-8")
    after = updated(before, T, set(SAI_DRAFT_KEYS), " ".join(arguments).strip() or "New texts")
    PAGE.write_text(after, encoding="utf-8", newline="\n")
    print("changed" if after != before else "as it was", len(SAI_DRAFT_KEYS), "texts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
