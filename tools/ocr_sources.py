"""The sources of the OCR engine's libraries that stand under the GPL or the
LGPL, to go with every public release of the program.

    python tools/ocr_sources.py update              # packaging/windows_ocr_sources.lock.json
    python tools/ocr_sources.py fetch --out dist    # dist/ocr-engine-sources-<version of the engine>.zip

The package for Windows brings Tesseract as a program of its own, with its
libraries as separate files (packaging/windows_ocr_runtime.lock.json). Some of
them, jbigkit and libiconv among them, may be passed on only with their source.
MSYS2, where they come from, publishes the exact source packages but does not
promise to keep them. So they are locked by their SHA-256 and attached to the
release. The rule is simple on purpose and judges no exception: every package
that is used and names the GPL in its licence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "packaging" / "windows_ocr_runtime.lock.json"
LOCK = ROOT / "packaging" / "windows_ocr_sources.lock.json"
MIRRORS = ("https://repo.msys2.org/mingw/sources/", "https://mirror.msys2.org/mingw/sources/")
README = """Source packages of the OCR engine's libraries under the GNU GPL or LGPL

The package of SAYVIQ (Statistical Research Assistant) for Windows contains the
OCR engine Tesseract {version} as a separate program, with unmodified libraries
from the MSYS2 project. These are the MSYS2 source packages of exactly those
versions: the original source, the changes that MSYS2 made and the recipe.
Unpack them with 7-Zip or with "tar --zstd -xf".

{files}
"""


def wanted() -> list[dict]:
    """The source packages that a release needs, from the lock of the engine."""
    found: dict[str, dict] = {}
    for package in json.loads(RUNTIME.read_text(encoding="utf-8"))["packages"]:
        if package.get("used") and "GPL" in package["license"]:
            name = f"{package['base']}-{package['version']}.src.tar.zst"
            one = found.setdefault(name, {"filename": name, "packages": [], "licence": package["license"].replace("spdx:", "")})
            one["packages"].append(package["name"].replace("mingw-w64-ucrt-x86_64-", ""))
    return [{**one, "packages": sorted(one["packages"])} for _, one in sorted(found.items())]


def read(filename: str) -> bytes:
    last = None
    for mirror in MIRRORS:
        try:
            with urllib.request.urlopen(mirror + filename, timeout=120) as answer:
                return answer.read()
        except OSError as error:
            last = error
    raise SystemExit(f"{filename} could not be fetched: {last}")


def update() -> None:
    files = []
    for one in wanted():
        data = read(one["filename"])
        files.append({**one, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)})
        print(f"{len(data) / 1e6:7.1f} MB  {one['filename']}", flush=True)
    LOCK.write_text(json.dumps({"format": 1, "source": MIRRORS[0], "files": files}, indent=1) + "\n", encoding="utf-8")


def fetch(target: Path, lock: dict | None = None) -> Path:
    """One archive with every source package and a page that explains it."""
    lock = lock or json.loads(LOCK.read_text(encoding="utf-8"))
    version = json.loads(RUNTIME.read_text(encoding="utf-8"))["tesseract_version"]
    parts = []
    for one in lock["files"]:
        data = read(one["filename"])
        if hashlib.sha256(data).hexdigest() != one["sha256"]:
            raise SystemExit(f"{one['filename']} is not the package of the lock")
        parts.append((one, data))
    listed = "\n".join(f"* {one['filename']}\n  for {', '.join(one['packages'])}: {one['licence']}\n  SHA-256 {one['sha256']}" for one, _ in parts)
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_STORED) as archive:
        archive.writestr("README.txt", README.format(version=version, files=listed))
        for one, data in parts:
            archive.writestr(one["filename"], data)
    return target


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("what", choices=("update", "fetch"))
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    options = parser.parse_args(argv)
    if options.what == "update":
        update()
        return 0
    version = json.loads(RUNTIME.read_text(encoding="utf-8"))["tesseract_version"]
    made = fetch(options.out / f"ocr-engine-sources-{version}.zip")
    print(made, f"{made.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
