"""The package for an independent statistical review as one archive (``review/``,
docs D55D): the documents as PDF and Word, the example reports, every table, and
a manifest with the commit and the checksums.

    python tools/review_archive.py FOLDER                # the archive
    python tools/review_archive.py FOLDER --reports      # the example reports only

It needs pandoc, and node with Playwright, as the Handbook's manuals do. The
numbers come from ``tools/review_package.py``.
"""

from __future__ import annotations

import argparse
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
os.environ.setdefault("MPLBACKEND", "Agg")

import pandas as pd  # noqa: E402

import review_package as rp  # noqa: E402
from review_package import REVIEW, cases, data_file  # noqa: E402


# --------------------------------------------------------- documents to read
PAGE = """
@page { @bottom-left { content: "%(running)s"; } }
.sheet { padding: 0; } .sheet > h1 { margin-top: 2mm; }
.sheet h2 { margin: 7mm 0 1.5mm; } .sheet h3 { font-size: 11.6pt; }
math { font-family: "Math"; font-size: 1.04em; } math[display=block] { margin: 2.5mm 0 3.5mm; font-size: 1.1em; }
table { margin: 1mm 0 4mm; } td math, th math { font-size: 1em; }
.sheet > ul:last-child { list-style: none; padding: 0; }
.sheet > ul:last-child li { font: 400 9pt/1.42 "Handbook Sans"; padding-left: 10mm;
  text-indent: -10mm; overflow-wrap: anywhere; margin-bottom: 0.8mm; }
pre { background: #F3F4F6; padding: 2.4mm 3.6mm; border-radius: 0.6mm; break-inside: avoid; }
pre code { background: none; padding: 0; font-size: 9.2pt; white-space: pre-wrap; }
"""


def print_document(source: str, target: Path, title: str, references: bool = False) -> None:
    """A text of the package as a PDF in the style of the Handbook. Formulas are
    MathML, which Chromium draws; pandoc reads the text."""
    import base64
    import subprocess

    import build_handbook_pdf as manual

    done = subprocess.run(["pandoc", "--mathml", "--wrap=none", "-f", "markdown-implicit_figures", "-t", "html5"],
                          input=source, capture_output=True, text=True, check=False, encoding="utf-8")
    if done.returncode:
        raise RuntimeError(done.stderr[-800:])
    faces = "".join(
        f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-style: {style}; src: '
        f'url(data:font/woff2;base64,{base64.b64encode(path.read_bytes()).decode()}) }}'
        for family, stem, cuts in manual.FACES for cut, weight, style in cuts
        for path in [manual.FONTS / f"{stem}-{cut}.woff2"])
    signs = base64.b64encode((manual.FONTS / "stix-two-math.woff2").read_bytes()).decode()
    faces += f'@font-face {{ font-family: "Math"; src: url(data:font/woff2;base64,{signs}) }}'
    style = manual.CSS % {"running": title} + PAGE % {"running": title}
    if not references:
        style = style.replace(".sheet > ul:last-child", ".sheet > ul.none")
    html = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>'
            f'<style>{faces}{style} @page :first {{ margin: 23mm 24mm 22mm; '
            f'@bottom-right {{ content: counter(page) }} }}</style></head><body><div class="sheet">'
            f'{done.stdout}</div></body></html>')
    target.write_bytes(manual.settle(manual.print_html(html, target), date_of_version()))


def _tables(text: str):
    """The checklist's Markdown as ("h", level, text), ("p", text) and
    ("t", head, rows)."""
    lines, at = text.splitlines(), 0
    while at < len(lines):
        line = lines[at]
        if line.startswith("#"):
            yield "h", len(line) - len(line.lstrip("#")), line.lstrip("# ")
        elif line.startswith("|"):
            block = []
            while at < len(lines) and lines[at].startswith("|"):
                block.append([cell.strip() for cell in lines[at].strip().strip("|").split("|")])
                at += 1
            yield "t", block[0], block[2:]
            continue
        elif line.strip():
            yield "p", line.strip()
        at += 1


# The widths of the columns in centimetres, and what is added for the answer.
JUDGE = ("Definition right", "Numbers right", "Assumptions and limits right", "Wording right")
LAYOUTS = {
    "A": ((1.2, 10.0, 14.6), ()), "G": ((1.2, 10.0, 14.6), ()),
    "B": ((1.2, 10.4, 5.2, 9.0), ("Answer",)), "E": ((1.2, 10.4, 5.2, 9.0), ("Answer",)),
    "F": ((1.2, 10.4, 5.2, 9.0), ("Answer",)),
    "C": ((1.2, 6.6, 4.4, 1.9, 1.9, 2.3, 1.9, 5.6), (*JUDGE, "Remark")),
    "D": ((1.2, 8.2, 5.4, 4.6, 6.4), ("Your judgement", "Remark"))}


def write_checklist(target: Path, about: str) -> None:
    """``documents/checklist.md`` as a Word form with boxes to click."""
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
    from docx.shared import Cm, Pt, RGBColor

    from report_docx import _page_field

    document = Document()
    page = document.sections[0]
    page.orientation, page.page_width, page.page_height = WD_ORIENT.LANDSCAPE, Cm(29.7), Cm(21)
    page.left_margin = page.right_margin = Cm(1.9)
    page.top_margin = page.bottom_margin = Cm(1.6)
    normal = document.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(10)
    normal.paragraph_format.space_after = Pt(4)
    for level, size in ((1, 18), (2, 13)):
        style = document.styles[f"Heading {level}"]
        style.font.name, style.font.size = "Calibri", Pt(size)
        style.font.color.rgb = RGBColor(0x16, 0x3A, 0x5F)
        fonts = style.element.rPr.rFonts
        for name in list(fonts.attrib):             # the theme would win over the name
            if name.endswith("Theme"):
                del fonts.attrib[name]

    def write(paragraph, text: str, bold: bool = False) -> None:
        for number, part in enumerate(text.split("`")):
            run = paragraph.add_run(part)
            run.bold = bold
            if number % 2:
                run.font.name, run.font.size = "Consolas", Pt(9)

    def box(paragraph, label: str = "") -> None:
        """A box that Word ticks when it is clicked."""
        paragraph._p.append(parse_xml(
            f'<w:sdt {nsdecls("w")} xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml">'
            '<w:sdtPr><w14:checkbox><w14:checked w14:val="0"/>'
            '<w14:checkedState w14:val="2612" w14:font="MS Gothic"/>'
            '<w14:uncheckedState w14:val="2610" w14:font="MS Gothic"/></w14:checkbox></w:sdtPr>'
            '<w:sdtContent><w:r><w:rPr><w:rFonts w:ascii="MS Gothic" w:eastAsia="MS Gothic" '
            'w:hAnsi="MS Gothic" w:hint="eastAsia"/></w:rPr><w:t>\u2610</w:t></w:r></w:sdtContent>'
            '</w:sdt>'))
        if label:
            paragraph.add_run(f" {label}")

    letter = ""
    for piece in _tables((REVIEW / "documents" / "checklist.md").read_text(encoding="utf-8")):
        if piece[0] == "h":
            document.add_heading(piece[2], piece[1])
            letter = piece[2][0]
            if piece[1] == 1:
                write(document.add_paragraph(), about)
        elif piece[0] == "p":
            write(document.add_paragraph(), piece[1])
        else:
            widths, more = LAYOUTS[letter]
            if letter == "C":
                write(document.add_paragraph(), "Tick what you have checked and found right. Leave "
                      "empty what you have not judged, and write what is wrong under “Remark”.")
            table = document.add_table(rows=1, cols=len(widths))
            table.style, table.autofit = "Table Grid", False
            for cell, text in zip(table.rows[0].cells, (*piece[1], *more)):
                write(cell.paragraphs[0], text, bold=True)
                shade = OxmlElement("w:shd")
                for name, value in (("val", "clear"), ("color", "auto"), ("fill", "E8EEF5")):
                    shade.set(qn(f"w:{name}"), value)
                cell._tc.get_or_add_tcPr().append(shade)
            repeat = OxmlElement("w:tblHeader")
            repeat.set(qn("w:val"), "true")
            table.rows[0]._tr.get_or_add_trPr().append(repeat)
            for row in piece[2]:
                cells = table.add_row().cells
                table.rows[-1]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
                for cell, text in zip(cells, row):
                    write(cell.paragraphs[0], text)
                if letter == "C":
                    for cell in cells[3:7]:
                        box(cell.paragraphs[0])
                elif letter == "D":
                    for number, label in enumerate(("acceptable", "acceptable, with a remark",
                                                    "should be changed", "not judged")):
                        box(cells[3].paragraphs[0] if not number else cells[3].add_paragraph(), label)
                elif letter in "AG":
                    table.rows[-1].height = Cm(1.1 if letter == "A" else 1.7)
            for column, width in zip(table.columns, widths):
                column.width = Cm(width)
            for row in table.rows:
                for cell, width in zip(row.cells, widths):
                    cell.width = Cm(width)
                    for paragraph in cell.paragraphs:
                        paragraph.paragraph_format.space_after = Pt(1)
            document.add_paragraph().paragraph_format.space_after = Pt(2)
    document.add_heading("Room for more remarks", 2)
    for _ in range(6):
        document.add_paragraph()
    foot = page.footer.paragraphs[0]
    foot.add_run("Checklist for an independent statistical review of SAYVIQ. Page ")
    _page_field(foot)
    document.core_properties.title = "Checklist for an independent statistical review of SAYVIQ"
    document.core_properties.author = "APEFO LTD"
    document.save(target)


def date_of_version() -> str:
    return (REVIEW / "VERSION").read_text(encoding="utf-8").split()[1]


# ------------------------------------------- example reports, tables and figures
REPORTS = {
    "students": ("What goes with the results of an examination", (
        "DES-01", "EXP-01", "ALP-01", "ITM-02", "FAC-02", "CTB-03", "PAR-01", "CHI-01", "GRP-01",
        "GRP-02", "OMN-02", "OMN-03", "FCT-01", "PAI-01", "LIN-01", "LGM-01")),
    "workshop": ("What changed after a workshop", (
        "ONE-01", "PRP-01", "GOF-01", "MCN-01", "TWO-01")),
    "paths": ("How x goes with y: paths", ("MED-01", "MOD-01", "CPR-01"))}
NOTE = "Invented data. An example for the statistical review, not a study."


def write_reports(folder: Path, languages=("en", "lv", "ru")) -> list[Path]:
    """Word reports with APA tables and figures, written by the program's own
    report page from the cases, and the figures as pictures. The interface runs
    without a window, as in the tests."""
    import asyncio

    sys.path.insert(0, str(ROOT / "tests"))
    import app_identity
    import report_docx
    import research_report as rr
    from analysis_runs import run_posthoc
    from workspace_harness import Workspace
    from workspace_methods import METHODS, default_options, required_confirmations

    warnings.simplefilter("ignore")
    listed, written = {case["id"]: case for case in cases()}, []
    (folder / "figures").mkdir(parents=True, exist_ok=True)
    for name, (title, chosen) in REPORTS.items():
        for language in languages if name == "students" else ("en",):
            page = Workspace(1440, language="en")
            try:
                session = page.app.session
                for number, key in enumerate(chosen):
                    case = listed[key]
                    if not number:
                        session.set_dataset(pd.read_csv(data_file(case["data"]),
                                                        encoding="utf-8-sig"), case["data"])
                        for variable, level in rp.levels(case["data"]).items():
                            session.confirm_level(variable, level)
                    method = METHODS[case["method"]]
                    options = {**default_options(method), **case["options"]}
                    confirms = {c.key: True for c in required_confirmations(method, options)}
                    given = [c.label for c in required_confirmations(method, options)]
                    made = method.runner(session.df, case["roles"], options, confirms, session)
                    runs = [(case["method"], made)]
                    if case["method"] == "omnibus":
                        runs.append(("posthoc", run_posthoc(made)))
                    for kind, one in runs:
                        entry = session.add_result(one, given, method=kind, roles=case["roles"],
                                                   options=options, confirms=confirms)
                        session.toggle_report(entry.id)
                        if language == "en" and one.png:
                            picture = folder / "figures" / f"{key}{'b' if kind == 'posthoc' else ''}.png"
                            picture.write_bytes(one.png)
                            written.append(picture)
                session.report = replace(session.report, title=title, language=language)
                reports = page.app.pages["reports"]
                inputs = reports.report_inputs()
                inputs.question = NOTE
                asyncio.run(reports.write_figures(inputs))
                document = report_docx.build_research_docx(
                    rr.plan_report(inputs), version=app_identity.build_info().version,
                    page_layout=session.report.layout)
                target = folder / f"report_{name}_{language}.docx"
                report_docx.save_report_docx(target, document)
                written.append(target)
            finally:
                page.close()
    return written


# --------------------------------------------------------------- the archive
STORED = """# 343 cases that the tests of the program use

`tests/reference/*.R` calculate them in R alone, `*.json` are the results that the tests compare the
program with: 96 cases of the methods for one sample, shares, McNemar, goodness of fit, partial
correlation, several answers and effect sizes (`d55`), 160 of the planner (`d55b`) and 87 of the models
with categories (`d55c`). To make them again, start in this folder, for example

    Rscript tests/reference/d55_reference.R > again.json

Packages: jsonlite, coin, contingencytables, exact2x2, nparcomp, ppcor, MRCV, effectsize, pwr, car,
emmeans. Their versions are in the results.
"""


def _table_text(rows: list[dict]) -> str:
    return rp.as_csv(tuple(rows[0]), [tuple(row.values()) for row in rows])


def _case_rows() -> list[dict]:
    def words(value) -> str:
        return ", ".join(map(str, value)) if isinstance(value, list) else str(value)

    return [{"case": c["id"], "method": c["method"], "kind": c["kind"], "data": c["data"],
             "variables": "; ".join(f"{k}: {words(v)}" for k, v in c["roles"].items()),
             "options": "; ".join(f"{k}: {words(v)}" for k, v in c["options"].items()),
             "tests": c["why"]} for c in cases()]


def _git(*arguments) -> str:
    import subprocess

    return subprocess.run(["git", *arguments], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def write_archive(target: Path) -> Path:
    """The whole package as one file, from a commit without changes."""
    from hashlib import sha256
    from importlib.metadata import version as installed
    import platform
    import shutil
    from tempfile import TemporaryDirectory
    import zipfile

    import app_identity

    if _git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("Commit the changes first: the package names the commit it was made from.")
    if rp.write_results(check=True):
        raise SystemExit("The stored numbers are not those of the program: run `results` first.")
    bad = [row for row in rp.comparison() if row["agrees"] in ("NO", "no partner")]
    if bad:
        raise SystemExit(f"{len(bad)} numbers differ from the reference, the first: {bad[0]}")
    number, date = (REVIEW / "VERSION").read_text(encoding="utf-8").split()
    commit, name = _git("rev-parse", "HEAD"), f"SAYVIQ_statistical_review_{number}"
    about = (f"Package {number} of {date}, SAYVIQ {app_identity.build_info().version}, commit "
             f"{commit[:10]}. Status of the review: pending.")
    with TemporaryDirectory() as made:
        folder = Path(made) / name
        for part in ("datasets", "reference", "program", "documents"):
            shutil.copytree(REVIEW / part, folder / part)
        for case in cases():
            if case["data"] and not (folder / "datasets" / case["data"]).exists():
                shutil.copy(data_file(case["data"]), folder / "datasets")
        for file in ("cases.json", "compare.R"):
            shutil.copy(REVIEW / file, folder)
        shutil.copy(ROOT / "LICENSE", folder / "LICENSE")
        stored = folder / "stored_cases" / "tests" / "reference"
        stored.mkdir(parents=True)
        for path in sorted((ROOT / "tests" / "reference").glob("d55*_reference.*")):
            shutil.copy(path, stored)
        (folder / "stored_cases" / "examples").mkdir()
        shutil.copy(ROOT / "examples" / "handbook_study.csv", folder / "stored_cases" / "examples")
        texts = {"cases.csv": _table_text(_case_rows()), "summary.csv": _table_text(rp.summary()),
                 "comparison.csv": _table_text(rp.comparison()),
                 "inventory.csv": _table_text(rp.inventory()),
                 "README.md": rp.introduction(), "stored_cases/README.md": STORED}
        for path, text in texts.items():
            (folder / path).write_bytes(text.encode("utf-8"))
        print_document(rp.introduction(), folder / "README.pdf",
                       "SAYVIQ: package for an independent statistical review")
        for source, title in (("definitions", "SAYVIQ: statistical definitions"),
                              ("limits", "SAYVIQ: known limits")):
            text = (REVIEW / "documents" / f"{source}.md").read_text(encoding="utf-8")
            print_document(text, folder / "documents" / f"{source}.pdf", title,
                           references=source == "definitions")
        write_checklist(folder / "documents" / "checklist.docx", about)
        (folder / "documents" / "checklist.md").unlink()
        write_reports(folder / "program" / "reports")
        shutil.move(folder / "program" / "reports" / "figures", folder / "program" / "figures")
        files = sorted(path for path in folder.rglob("*") if path.is_file())
        manifest = {
            "package": name, "version": number, "date": date,
            "independent_statistical_review": "pending",
            "program": {"name": "SAYVIQ", "version": app_identity.build_info().version,
                        "commit": commit, "repository": _git("remote", "get-url", "origin").split(
                            "@")[-1].replace("https://", "").removesuffix(".git")},
            "calculated_with": {"python": platform.python_version(),
                                **{p: installed(p) for p in ("numpy", "scipy", "pandas",
                                                             "statsmodels")}},
            "reference_calculated_with": dict(
                line.split(": ", 1) for line in (REVIEW / "reference" / "versions.txt").read_text(
                    encoding="utf-8").splitlines()),
            "files": {path.relative_to(folder).as_posix(): sha256(path.read_bytes()).hexdigest()
                      for path in files}}
        (folder / "MANIFEST.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
        target.mkdir(parents=True, exist_ok=True)
        archive = target / f"{name}_{commit[:7]}.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as packed:
            for path in [*files, folder / "MANIFEST.json"]:
                packed.write(path, path.relative_to(folder.parent).as_posix())
    return archive


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--reports", action="store_true", help="the example reports only")
    arguments = parser.parse_args(argv)
    if arguments.reports:
        for path in write_reports(arguments.folder):
            print(path)
    else:
        print(write_archive(arguments.folder))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
