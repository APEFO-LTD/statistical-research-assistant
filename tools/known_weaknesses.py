"""Does the program bring a part with a weakness that is already known?

    python tools/known_weaknesses.py

It asks, for what the locks say goes into the program for Windows:

- the open database OSV (https://osv.dev) about every package of Python;
- the list of OpenSSL (https://openssl-library.org) and the list of SQLite
  (https://www.sqlite.org/cves.html) about the two libraries that the embedded
  Python brings (packaging/build_toolchain.lock.json).

Names and versions of public packages are all that is sent. What a release may
have in spite of it stands in packaging/known_weaknesses.json with the reason.
A draft of a release is not made while another one is known. What OpenSSL
itself calls low is named and stops nothing: such a repair waits there for the
next release. The libraries of the OCR engine are not asked about: no open list
knows the packages of MSYS2.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
import sys
from typing import Callable
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_toolchain as toolchain  # noqa: E402

ACCEPTED = ROOT / "packaging" / "known_weaknesses.json"
OSV = "https://api.osv.dev/v1/querybatch"
PAGES = {"OpenSSL": "https://openssl-library.org/news/vulnerabilities/", "SQLite": "https://www.sqlite.org/cves.html"}
CVE = r"CVE-20\d\d-\d{4,7}"


def fetch(url: str, body: bytes | None = None) -> bytes:
    request = urllib.request.Request(url, data=body, headers={"User-Agent": "sra-known-weaknesses", "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()


def _number(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version))


def _lines(page: str) -> str:
    return re.sub(r"\s*\n\s*", "\n", html.unescape(re.sub(r"<[^>]+>", "\n", page)))


def of_openssl(page: str, version: str) -> tuple[int, dict[str, str]]:
    """(entries read, {weakness: a word about it}) for one version."""
    series = ".".join(version.split(".")[:2])
    parts = re.split(rf"\n(?=(?:{CVE})\n)", _lines(page))[1:]
    found = {}
    for part in parts:
        for first, repaired in re.findall(rf"from ({re.escape(series)}\.\d+) before ({re.escape(series)}\.\d+)", part):
            if _number(first) <= _number(version) < _number(repaired):
                how = re.search(r"\nSeverity\n(\w+)", part)
                found[re.match(CVE, part)[0]] = f"{how[1] if how else 'Unknown'}, repaired in {repaired}"
    return len(parts), found


def of_sqlite(page: str, version: str) -> tuple[int, dict[str, str]]:
    """The same for SQLite, whose list names the release that repaired it."""
    read, found = 0, {}
    for row in re.findall(r"(?s)<tr[^>]*>(.*?)(?=<tr|</table)", page):
        cells = [" ".join(_lines(cell).split()) for cell in re.split(r"(?i)<t[dh][^>]*>", row)[1:]]
        names = re.findall(CVE, cells[0]) if len(cells) >= 2 else []
        read += bool(names)
        repaired = re.match(r"\d+\.\d+(?:\.\d+)?", cells[1]) if names else None
        if repaired and _number(version) < _number(repaired[0]):
            found[" ".join(names)] = f"repaired in {repaired[0]}"       # one weakness may have several names
    return read, found


def of_packages(packages: dict[str, str], ask: Callable[..., bytes] = fetch) -> list[tuple[str, str, set[str], str]]:
    """(package, version, its names, a word about it) from OSV."""
    names = sorted(packages)
    body = json.dumps({"queries": [{"package": {"name": name, "ecosystem": "PyPI"}, "version": packages[name]} for name in names]})
    results = json.loads(ask(OSV, body.encode("utf-8")))["results"]
    if len(results) != len(names):
        raise SystemExit("OSV did not answer about every package")
    found, seen = [], set()
    for name, result in zip(names, results):
        for one in result.get("vulns") or ():
            told = json.loads(ask(f"https://api.osv.dev/v1/vulns/{one['id']}"))
            known_as = {one["id"], *(told.get("aliases") or ())}
            if not known_as & seen:
                found.append((name, packages[name], known_as, str(told.get("summary") or told.get("details") or "")[:120]))
            seen |= known_as
    return found


def weaknesses(ask: Callable[..., bytes] = fetch) -> list[tuple[str, set[str], str]]:
    """Everything that is known: (part with its version, names, a word)."""
    lock = toolchain.load_lock()
    windows = toolchain.marker_environment(windows=True, python=lock["python"]["embedded"])
    packages = toolchain.applicable(toolchain.parse_lock(toolchain.RUNTIME_LOCK), windows)
    found = [(f"{name} {version}", names, word) for name, version, names, word in of_packages(packages, ask)]
    for one in lock["python"]["embedded_windows"]["replaced"]:
        page = ask(PAGES[one["name"]]).decode("utf-8", "replace")
        read, known = {"OpenSSL": of_openssl, "SQLite": of_sqlite}[one["name"]](page, one["version"])
        if read < 15:
            raise SystemExit(f"The list of {one['name']} looks different now: {read} entries could be read")
        found += [(f"{one['name']} {one['version']}", set(names.split()), word) for names, word in known.items()]
    return found


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):          # a console of Windows may not know every letter
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    accepted = {one["id"]: one for one in json.loads(ACCEPTED.read_text(encoding="utf-8"))["accepted"]}
    found, open_ones, used = weaknesses(), 0, set()
    for part, names, word in found:
        reason = next((accepted[name] for name in names if name in accepted), None)
        if reason:
            used.add(reason["id"])
            print(f"accepted: {part}: {reason['id']}. {reason['reason']}")
        elif part.startswith("OpenSSL ") and word.startswith("Low,"):
            print(f"low: {part}: {', '.join(sorted(names))}. {word}")
        else:
            open_ones += 1
            print(f"::error::{part}: {', '.join(sorted(names))}. {word}")
    for name in sorted(set(accepted) - used):
        print(f"::warning::{name} is accepted and is not known for any part any more: take the entry out")
    print(f"{open_ones} known weaknesses without a reason in packaging/known_weaknesses.json")
    return 1 if open_ones else 0


if __name__ == "__main__":
    raise SystemExit(main())
