"""The text of a release on GitHub, from the register of capabilities.

    python tools/release_page.py --version 1.0.0-preview.N --channel preview \
        --meta dist/installer.json --commit <sha> --run <id> --out release-page.md

What the page calls experimental, planned or not checked by anybody comes from
docs/product/capabilities.json, so it cannot promise more than the program and
the README do. The owner reads the draft and publishes it, or does not.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import app_identity  # noqa: E402
import product_facts  # noqa: E402


def page(*, version: str, channel: str, meta: dict, commit: str, run: str) -> str:
    data, product = product_facts.registry(), app_identity.PRODUCT
    at = f"{app_identity.SOURCE_URL}/blob/{commit}"
    titles = lambda status: "\n".join(f"- {one['title']}" for one in data["capabilities"] if one["status"] == status)  # noqa: E731
    outside = data["independent_validation"]["entries"]
    signed = f"The installer is signed by {meta.get('publisher', '')}." if meta.get("signed") else (
        "**The installer is not signed.** Windows SmartScreen warns before it starts (*More info → Run anyway*). "
        "Compare its SHA-256 below before you run it.")
    lines = [
        f"{product} {version}" + (", a preview for people who want to try it." if channel == "preview" else "."),
        "",
        *(["**Not a stable release.** Use invented data, keep copies of your files, and tell us what is wrong."] if channel == "preview" else []),
        "",
        f"{product} is a statistical research workspace for 64-bit Windows 10 or newer. The installer, the folders and the shortcuts "
        f"still carry the former name, *{app_identity.NAME}*.",
        "",
        "## Install",
        "",
        f"1. Download `{meta['file']}` ({meta['size'] / 1024 / 1024:.1f} MiB).",
        f"2. {signed}",
        "3. It installs for you alone and needs no administrator rights. Later previews arrive inside the program (*Settings → About and updates*); "
        "that check can be switched off.",
        "",
        f"Your research data stay in `%LOCALAPPDATA%\\{app_identity.APP_ID}`. An update and an uninstall leave them there.",
        "",
        "## What is experimental",
        "",
        "It works in tests; how it does in real use is not known. What concerns participants is for trying out with invented answers only.",
        "",
        titles("experimental"),
        "",
        "## What is planned and not there",
        "",
        titles("planned"),
        "",
        "## Whose check stands behind it",
        "",
        "The project compared its calculations with R and with formulas written apart from the program, and its checks walk through the "
        "installed program on Windows." + (" Somebody outside the project has looked at a part of it: see `review/`." if outside
                                                    else " **Nothing in it is independently validated.**"),
        "",
        *(f"- {one['text']}" for one in data["not_verified"]),
        "",
        f"The status of every part: [README]({at}/README.md) and [`capabilities.json`]({at}/docs/product/capabilities.json). "
        f"What the checks show and what they do not: [`CI_COVERAGE.md`]({at}/docs/CI_COVERAGE.md).",
        "",
        "## Files",
        "",
        f"- `{meta['file']}`, SHA-256 `{meta['sha256']}`",
        "- `sbom.cdx.json`: every part of the program with its version and licence",
        "- `ocr-engine-sources-….zip`: the sources of the OCR engine's libraries under the GPL and the LGPL",
        "- `build_info.json`, `installer.json` and `sra-update-….json`: read by the program itself",
        "",
        f"{product} is under the [MIT License]({at}/LICENSE), {app_identity.COPYRIGHT}. Built from `{commit}` by run {run}.",
    ]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("version", "channel", "commit", "run"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--meta", type=Path, required=True)
    parser.add_argument("--publisher", default="")
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args(argv)
    app_identity.parse_version(options.version)
    meta = {**json.loads(options.meta.read_text(encoding="utf-8")), "publisher": options.publisher}
    options.out.write_text(page(version=options.version, channel=options.channel, meta=meta, commit=options.commit, run=options.run),
                           encoding="utf-8", newline="\n")
    print(options.out, len(options.out.read_text(encoding="utf-8")), "characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
