"""End-to-end analysis self-test for packaged builds (CI and support diagnostics).

Run from a packaged Windows app by setting ``SRA_ANALYSIS_SELFTEST=<result.json>``
before launching the executable, or from source::

    python analysis_selftest.py result.json

Every statistical procedure the application offers runs once on the bundled
fictional example datasets through the same functions the interface uses
(``analysis_runs``), together with its chart, the APA figure export, the Word
export, the XLSX reader and the local survey database. The JSON verdict lists
each step with its duration and a SHA-256 of the report text, so a packaged
build can be compared with a source checkout: identical hashes mean the build
computes exactly the same reported numbers. No network access, no user data.

Stage 37.3: the step ``research_library`` and the section ``library`` report
whether the runtime's SQLite has FTS5 (and its trigram tokenizer) and run an
offline search of four synthetic documents; its hash covers the search
backend and the ranking, so ``--compare`` flags a packaged program whose
SQLite lacks FTS5.

D56B: the step ``questionnaire_file`` makes the page for participants in three
languages, seals an invented response and takes it. Its hash covers the pages,
so a packaged program without the parts of the page, or with other line
endings in them, does not compare equal to the source checkout.

D64: the step ``secure_connection`` lets two ends speak TLS in memory, and
``libraries`` names the OpenSSL and the SQLite that this Python has loaded: in
the package for Windows they are replaced by current ones.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
from pathlib import Path
import platform
import sys
from tempfile import TemporaryDirectory
import time
import traceback
import warnings

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"
PNG = b"\x89PNG\r\n\x1a\n"


def _sample(name: str):
    import pandas as pd

    return pd.read_csv(EXAMPLES / name)


def _steps():
    """(id, callable returning an AnalysisRun) for every offered procedure."""
    import analysis_runs as runs

    scale = lambda: _sample("sample_scale.csv")  # noqa: E731
    factor = lambda: _sample("sample_factor.csv")  # noqa: E731
    regression = lambda: _sample("sample_regression.csv")  # noqa: E731
    stress = ["stress_q1", "stress_q2", "stress_q3", "stress_q4"]
    state: dict = {}

    def factor_items(df):
        return [c for c in df.columns if c != "participant_id"]

    def omnibus():
        state["omnibus"] = runs.run_omnibus(_sample("sample_three_groups.csv"), "group",
                                            "score", "kruskal", "ordinal", True, True)
        return state["omnibus"]

    return (
        ("descriptive", lambda: runs.run_descriptive(scale(), "stress_q2", "ordinal")),
        ("explore", lambda: runs.run_explore(scale(), "stress_q1", "group")),
        ("alpha", lambda: runs.run_alpha(scale(), stress, True)),
        ("omega", lambda: runs.run_omega(scale(), stress, True, 0)),
        ("omega_bootstrap", lambda: runs.run_omega(
            _sample("sample_omega_bootstrap.csv"),
            [c for c in _sample("sample_omega_bootstrap.csv").columns if c.startswith("wellbeing_q")],
            True, 200)),
        ("factor", lambda: runs.run_factor(factor(), factor_items(factor()), "efa", 2,
                                           "oblimin", True)),
        ("correlation_matrix", lambda: runs.run_matrix(factor(), factor_items(factor()),
                                                       "spearman", True)),
        ("correlation", lambda: runs.run_correlation(regression(), "study_hours", "stress_score",
                                                     "pearson", "scale", "scale", True)),
        ("regression", lambda: runs.run_regression(regression(), "stress_score",
                                                   ["study_hours", "sleep_hours"], True)),
        ("groups_mannwhitney", lambda: runs.run_groups(scale(), "group", "stress_q1",
                                                       "mannwhitney", "ordinal", True, False)),
        ("groups_welch", lambda: runs.run_groups(scale(), "group", "stress_q1", "welch",
                                                 "scale", True, True)),
        ("paired", lambda: runs.run_paired(_sample("sample_paired.csv"), "before_score",
                                           "after_score", "wilcoxon", "scale", True, True)),
        ("repeated", lambda: runs.run_repeated(
            _sample("sample_repeated.csv"), ["stress_before", "stress_mid", "stress_after"],
            "rm_anova", "scale", True, True)),
        ("chi_square", lambda: runs.run_chi_square(_sample("sample_categorical.csv"), "group",
                                                   "outcome", True)),
        ("omnibus", omnibus),
        ("posthoc", lambda: runs.run_posthoc(state.get("omnibus") or omnibus())),
        ("logistic", lambda: runs.run_logistic(_sample("sample_logistic.csv"),
                                               "wellbeing_improved",
                                               ["sleep_hours", "activity_hours"], True)),
        ("ancova", lambda: runs.run_ancova(_sample("sample_ancova.csv"), "wellbeing", "group",
                                           ["baseline_score"], "ancova", True)),
        ("multiple_response", _several_answers),
        *_essential(runs, regression, lambda: _sample("sample_categorical.csv")),
    )


def _essential(runs, regression, categorical):
    """The essential methods of docs D55; the simulations with their seeds."""
    from data_loader import load_dataset_with_report

    def volunteers():
        return load_dataset_with_report(EXAMPLES / "sample_volunteering.sav")

    def one_sample(method):
        return lambda: runs.run_one_sample(regression(), "stress_score", method=method,
                                           reference=30, scale="scale", confirmed=True)

    def by_age():
        frame, report = volunteers()
        news = next(d for d in report.response_sets if d.name == "news")
        return runs.run_multiple_response(frame, news, group="age_group", confirmed=True,
                                          compare="permutation")

    return (
        *((f"one_sample_{method}", one_sample(method)) for method in ("t", "wilcoxon", "sign")),
        ("one_proportion", lambda: runs.run_one_proportion(
            categorical(), "outcome", "Improved", reference=50, confirmed=True)),
        ("two_proportions", lambda: runs.run_two_proportions(
            categorical(), "group", "outcome", "Improved", confirmed=True)),
        ("logistic_model", lambda: runs.run_logistic_model(
            _sample("handbook_study.csv"), "passed_first_try", "1", predictors=["study_hours"],
            factors=["faculty", "course_format"],
            references={"faculty": "Business", "course_format": "on site"}, compare="faculty",
            weights="equal", confirmed=True)),
        ("factorial", lambda: runs.run_factorial(
            _sample("handbook_study.csv"), "exam_2", "faculty", "course_format", squares="III",
            compare="marginal", focus="faculty", weights="equal", confirmed=True)),
        ("goodness_of_fit", lambda: runs.run_goodness_of_fit(
            categorical(), "group", {"kind": "equal", "codes": sorted(set(categorical().group))},
            p_value="monte_carlo", confirmed=True)),
        ("mcnemar", lambda: runs.run_mcnemar(volunteers()[0], "news_tv", "news_social", "1",
                                             same_people=True)),
        ("partial_correlation", lambda: runs.run_partial_correlation(
            regression(), "stress_score", ["study_hours"], ["sleep_hours"], method="spearman",
            assumptions_confirmed=True, controls_confirmed=True)),
        ("answers_by_group", by_age),
    )


def _several_answers():
    """A question with several answers of an SPSS file (docs D42): the packaged
    program reads the set, its labels and its missing codes."""
    import analysis_runs as runs
    from data_loader import load_dataset_with_report

    frame, report = load_dataset_with_report(EXAMPLES / "sample_volunteering.sav")
    news = next(d for d in report.response_sets if d.name == "news")
    return runs.run_multiple_response(frame, news, confirmed=True)


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def run_selftest(output: Path) -> int:
    started = time.monotonic()
    result: dict = {
        "ok": False, "python": platform.python_version(), "platform": platform.platform(),
        "executable": sys.executable, "frozen": bool(getattr(sys, "frozen", False)),
        "steps": {}, "errors": [],
    }
    os.environ.setdefault("MPLBACKEND", "Agg")  # charts are rendered off-screen
    warnings.simplefilter("ignore")  # library warnings are noise in this verdict
    try:
        t0 = time.monotonic()
        importlib.import_module("analysis_runs")  # import cost is part of the measurement
        result["import_seconds"] = round(time.monotonic() - t0, 3)
        runs_done = {}
        for step, call in _steps():
            t1 = time.monotonic()
            try:
                run = call()
                png = run.png or b""
                ok = bool(run.report.strip()) and (not png or png.startswith(PNG))
                runs_done[step] = run
                result["steps"][step] = {
                    "ok": ok, "seconds": round(time.monotonic() - t1, 3),
                    "report_sha256": _digest(run.report), "figure_bytes": len(png),
                }
                if not ok:
                    result["errors"].append(f"{step}: empty report or invalid figure")
            except Exception as error:  # report every failing procedure
                result["steps"][step] = {"ok": False, "seconds": round(time.monotonic() - t1, 3),
                                         "error": f"{type(error).__name__}: {error}"}
                result["errors"].append(f"{step}: {type(error).__name__}: {error}")
        result["exports"] = _exports(runs_done.get("groups_mannwhitney"), result["errors"])
        # Stage 37.3: FTS5 in this runtime's SQLite and an offline library search.
        result["library"], result["steps"]["research_library"] = _library(result["errors"])
        result["steps"]["questionnaire_file"] = _questionnaire_file(result["errors"])
        result["libraries"], result["steps"]["secure_connection"] = _libraries(result["errors"])
        result["ok"] = not result["errors"]
    except Exception as error:  # report everything; this is a diagnostic
        result["errors"].append(f"{type(error).__name__}: {error}")
        result["traceback"] = traceback.format_exc()[-4000:]
    result["seconds"] = round(time.monotonic() - started, 2)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0 if result["ok"] else 1


def _exports(run, errors: list[str]) -> dict:
    """APA figure, Word, XLSX and local survey storage on a temporary folder."""
    done: dict = {}
    with TemporaryDirectory(prefix="sra-selftest-") as folder:
        temp = Path(folder)
        try:
            from apa_figures import make_apa7_export_png
            from interpretation_docx import save_apa_docx

            png = make_apa7_export_png(run.png, run.title, figure_number=1, note="",
                                       strip_embedded_caption=False)
            done["apa_figure_bytes"] = len(png)
            docx = save_apa_docx(temp / "selftest.docx", run.evidence(), figure_title=run.title)
            done["docx_bytes"] = Path(docx).stat().st_size
        except Exception as error:
            errors.append(f"exports: {type(error).__name__}: {error}")
        try:
            from data_loader import load_dataset

            frame = _sample("sample_scale.csv")
            frame.to_excel(temp / "selftest.xlsx", index=False)
            loaded = load_dataset(temp / "selftest.xlsx")
            done["xlsx_rows"] = int(len(loaded))
            if len(loaded) != len(frame):
                errors.append("xlsx: row count changed")
        except Exception as error:
            errors.append(f"xlsx: {type(error).__name__}: {error}")
        try:
            from survey_storage import create_survey, responses_dataframe, submit_response

            survey = create_survey(temp / "surveys", "Self-test", "Synthetic", [
                {"key": "group", "kind": "single_choice", "prompt": "Synthetic group",
                 "required": True, "options": ["A", "B"]},
                {"key": "q1", "kind": "likert5", "prompt": "Synthetic statement",
                 "required": True, "options": []},
            ])
            submit_response(temp / "surveys", survey.survey_id, {"group": "A", "q1": "2"})
            done["survey_rows"] = int(len(responses_dataframe(temp / "surveys", survey.survey_id)))
        except Exception as error:
            errors.append(f"survey storage: {type(error).__name__}: {error}")
    return done


LIBRARY_QUERIES = {"en": "how can consent be withdrawn",
                   "lv": "vientulības skalas vērtēšana",
                   "ru": "подсчет баллов одиночества"}


def _library_documents(folder: Path) -> list[Path]:
    """Four small synthetic documents (EN Markdown, LV text, RU Word, EN PDF)."""
    from docx import Document

    folder.mkdir(parents=True, exist_ok=True)
    markdown = folder / "selftest_manual.md"
    markdown.write_text(
        "# Self-test manual\n\n## Informed consent\n\nConsent can be withdrawn at any time "
        "without giving a reason.\n\n## Scoring\n\nThe synthetic scale has 20 statements.\n",
        encoding="utf-8")
    text = folder / "selftest_piezimes.txt"
    text.write_text("Pašpārbaudes piezīmes\n\n1. Vērtēšana\n\nSintētiskās vientulības skalu "
                    "vērtē no 1 līdz 4.\n\n2. Telpas\n\nIntervijas notiek klusajā telpā.\n",
                    encoding="utf-8")
    word = Document()
    word.add_heading("Самопроверка", 0)
    word.add_heading("Подсчёт баллов", 1)
    word.add_paragraph("Синтетическая шкала одиночества содержит 20 утверждений.")
    word.add_heading("Хранение данных", 1)
    word.add_paragraph("Исходные ответы хранятся на зашифрованном ноутбуке.")
    docx = folder / "selftest_rukovodstvo.docx"
    word.save(docx)
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.backends.backend_pdf import PdfPages
    import matplotlib.pyplot as plt

    pdf = folder / "selftest_review.pdf"
    with PdfPages(pdf) as out:
        for page, (heading, body) in enumerate((
                ("Introduction", "Loneliness is a gap between wanted and actual relationships."),
                ("Consent", "Participants may withdraw their consent before the interview.")),
                start=1):
            figure = plt.figure(figsize=(8.27, 11.69))
            figure.text(0.08, 0.9, heading, fontsize=13)
            figure.text(0.08, 0.86, body, fontsize=10)
            figure.text(0.5, 0.04, str(page), fontsize=9)
            out.savefig(figure)
            plt.close(figure)
    return [markdown, text, docx, pdf]


def _library(errors: list[str]) -> tuple[dict, dict]:
    """The research library in this runtime (docs/STAGE37_RAG.md §3): whether
    its SQLite has FTS5 and the trigram tokenizer, then four synthetic
    documents read (PDF, DOCX, TXT, Markdown) and searched offline in EN, LV
    and RU. The step's hash covers the search backend and the ranked
    passages (title and locator), so a packaged program without FTS5, or one
    that ranks differently, does not compare equal to the source checkout."""
    started = time.monotonic()
    details: dict = {}
    try:
        import research_library as rl

        caps = rl.capabilities()
        details.update(sqlite=caps.sqlite, fts5=caps.fts5, trigram=caps.trigram,
                       trigram_diacritics=caps.trigram_diacritics,
                       tokenizer=rl.DEFAULT_TOKENIZER)
        with TemporaryDirectory(prefix="sra-selftest-library-") as folder:
            library = rl.Library(Path(folder) / "library")
            details["backend"] = library.backend
            for path in _library_documents(Path(folder) / "documents"):
                library.add_document(path)
            details["documents"], details["passages"] = library.counts()
            ranked = {}
            for language, query in LIBRARY_QUERIES.items():
                hits = library.search(query, limit=3).hits
                ranked[language] = [f"{hit.document.title} {hit.cite_id.split('-', 1)[1]}"
                                    for hit in hits]
                if not hits:
                    errors.append(f"research library: no passage found for the {language} query")
            pdf = next(d for d in library.documents() if d.type == "pdf")
            details["page_png_bytes"] = len(library.render_page(pdf, 1))
            details["integrity"] = library.integrity()
            if details["integrity"]:
                errors.append(f"research library: {details['integrity']}")
        details["ranked"] = ranked
        if not caps.fts5:
            details["note"] = "FTS5 is missing: the pure-Python BM25 fallback was used"
        step = {"ok": not any(e.startswith("research library") for e in errors),
                "seconds": round(time.monotonic() - started, 3),
                "report_sha256": _digest(json.dumps({"backend": details["backend"],
                                                     "ranked": ranked}, sort_keys=True,
                                                    ensure_ascii=False)),
                "backend": details["backend"]}
    except Exception as error:
        errors.append(f"research library: {type(error).__name__}: {error}")
        step = {"ok": False, "seconds": round(time.monotonic() - started, 3),
                "error": f"{type(error).__name__}: {error}"}
    return details, step


def _questionnaire_file(errors: list[str]) -> dict:
    """A questionnaire as a file for participants (docs/QUESTIONNAIRE_AS_A_FILE.md)."""
    import re

    started = time.monotonic()
    try:
        import questionnaire_presentation
        import questionnaire_theme
        import survey_collection as sc
        import survey_form
        import survey_information
        import survey_keys as keys
        import survey_responses as sr
        from survey_storage import create_survey, responses_dataframe

        given = {"group": "B", "q1": 4, "why": "Sintētisks ответ =1+1"}
        with TemporaryDirectory(prefix="sra-selftest-file-") as folder:
            survey = create_survey(folder, "Self-test", "Synthetic", [
                {"key": "group", "kind": "single_choice", "prompt": "Synthetic group", "required": True,
                 "options": ["A", "B"]},
                {"key": "q1", "kind": "likert5", "prompt": "Synthetic statement", "required": True},
                {"key": "why", "kind": "short_text", "prompt": "Why?",
                 "condition": {"question": "q1", "operator": "greater", "value": 3}}])
            # The pages, with a key that is the same at every run.
            fixed = sc.Collection("0" * 32, survey.survey_id, "0" * 32, 1, sc.content_fingerprint(survey),
                                  keys.public_text(keys._from_scalar(keys.to_text(bytes([1] * 32)))), "2026-01-01",
                                  state={"copy_checked_on": "2026-01-01"})
            # What participants are told, and a look and a way of showing that are not the usual ones.
            told = survey_information.checked({"fields": dict.fromkeys(survey_information.NEEDED, "Invented."), "kept_until": "9999-12-31",
                                               "choices": [{"id": "quote", "content": "I may be quoted."}]})
            pages = [re.sub(r'<meta name="generator"[^>]*>', "", survey_form.page(
                survey.title, survey.description, survey.questions, collection=fixed, language=language, information=told,
                presentation=questionnaire_presentation.checked({"way": way}), theme=questionnaire_theme.built_in(look, "device")))
                for language, way, look in zip(survey_form.LANGUAGES, ("section", "compact", "single"), ("default", "modern", "contrast"))]
            # A response on its way back, and the copy of the key: a changed one does not open.
            collection, key = sc.create(folder, survey)
            password = "synthetic password"
            copy = sc.copy_data(collection, key, password, survey.title, "self-test")
            opened = sc.read_copy(json.dumps(copy).encode("utf-8")).open(password)
            copy["collection"]["questionnaire"]["version"] = 2
            try:
                sc.read_copy(json.dumps(copy).encode("utf-8")).open(password)
                errors.append("questionnaire file: a changed copy of the key was opened")
            except keys.KeyProblem:
                pass
            message = json.dumps({
                "format": sr.FORMAT, "format_version": sr.VERSION, "collection": collection.id,
                "questionnaire": collection.questionnaire, "response_id": "1" * 32, "completed_on": "2026-01-02",
                "page": survey_form.PAGE_VERSION, "form": "2" * 64, "information": "3" * 64, "choices": {"quote": True},
                "answers": given}, ensure_ascii=False).encode("utf-8")
            sealed = keys.to_text(keys.seal(collection.public_key, collection.bound(), message))
            report = sr.examine(folder, survey, [
                ("a.txt", f"sayviq-response.2.{collection.id}.{sealed}".encode())], key_of=lambda _: opened)
            sr.take(folder, survey, report)
            row = responses_dataframe(folder, survey.survey_id).iloc[0]
            stored = {name: str(row[name]) for name in given}
        if stored != {name: str(value) for name, value in given.items()}:
            errors.append(f"questionnaire file: the answers changed: {stored}")
        return {"ok": not any(e.startswith("questionnaire file") for e in errors),
                "seconds": round(time.monotonic() - started, 3), "report_sha256": _digest("\n".join(pages))}
    except Exception as error:
        errors.append(f"questionnaire file: {type(error).__name__}: {error}")
        return {"ok": False, "seconds": round(time.monotonic() - started, 3),
                "error": f"{type(error).__name__}: {error}"}


def _certificates(folder: Path, name: str) -> tuple[Path, Path]:
    """An authority made for this moment, and a server's certificate by it."""
    from datetime import datetime, timedelta, timezone

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    now, made = datetime.now(timezone.utc), []
    keys = [ec.generate_private_key(ec.SECP256R1()) for _ in range(2)]
    names = [x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, text)]) for text in ("Self-test authority", name)]
    for key, subject, authority in zip(keys, names, (True, False)):
        certificate = (
            x509.CertificateBuilder().subject_name(subject).issuer_name(names[0]).public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(days=1)).not_valid_after(now + timedelta(days=1))
            .add_extension(x509.BasicConstraints(ca=authority, path_length=None), critical=True)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(keys[0].public_key()), critical=False))
        if not authority:
            certificate = certificate.add_extension(x509.SubjectAlternativeName([x509.DNSName(name)]), critical=False)
        made.append(certificate.sign(keys[0], hashes.SHA256()).public_bytes(serialization.Encoding.PEM))
    (folder / "authority.pem").write_bytes(made[0])
    (folder / "server.pem").write_bytes(made[1] + keys[1].private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    return folder / "authority.pem", folder / "server.pem"


def _speak(server_file: Path, name: str, trusted: Path | None) -> str:
    """A question and an answer over TLS between two ends in memory; the
    version they agreed on. The asking end checks as the program does."""
    import ssl

    asking = ssl.create_default_context(cafile=str(trusted) if trusted else None)
    answering = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    answering.load_cert_chain(server_file)
    there, back = ssl.MemoryBIO(), ssl.MemoryBIO()
    client = asking.wrap_bio(back, there, server_hostname=name)
    server = answering.wrap_bio(there, back, server_side=True)
    waiting = [client, server]
    for _ in range(12):
        for end in list(waiting):
            try:
                end.do_handshake()
                waiting.remove(end)
            except ssl.SSLWantReadError:
                pass
    if waiting:
        raise ssl.SSLError("the two ends did not come to an agreement")
    client.write(b"question")
    if server.read() != b"question":
        raise ssl.SSLError("the question changed on its way")
    server.write(b"answer")
    if client.read() != b"answer":
        raise ssl.SSLError("the answer changed on its way")
    return client.version() or ""


def _libraries(errors: list[str]) -> tuple[dict, dict]:
    """The two libraries of this Python that read what comes from elsewhere,
    and whether a secure connection works with them: with a certificate that is
    right, and not with one of an unknown authority or for another name."""
    import sqlite3
    import ssl

    started = time.monotonic()
    told = {"openssl": ssl.OPENSSL_VERSION, "sqlite": sqlite3.sqlite_version}
    before = len(errors)
    try:
        with TemporaryDirectory(prefix="sra-selftest-tls-") as folder:
            authority, server = _certificates(Path(folder), "right.invalid")
            told["tls"] = _speak(server, "right.invalid", authority)
            for what, name, trusted in (("an unknown authority", "right.invalid", None),
                                        ("a certificate for another name", "other.invalid", authority)):
                try:
                    _speak(server, name, trusted)
                    errors.append(f"secure connection: {what} was accepted")
                except ssl.SSLCertVerificationError:
                    pass
    except Exception as error:
        errors.append(f"secure connection: {type(error).__name__}: {error}")
    return told, {"ok": len(errors) == before, "seconds": round(time.monotonic() - started, 3),
                  "report_sha256": _digest(json.dumps([told.get("tls"), errors[before:]]))}


def maybe_run_from_environment() -> None:
    """Hook for the packaged app: run and exit when SRA_ANALYSIS_SELFTEST is set."""
    target = os.environ.get("SRA_ANALYSIS_SELFTEST", "").strip()
    if not target:
        return
    code = run_selftest(Path(target))
    os._exit(code)


def compare(source: dict, packaged: dict) -> list[str]:
    """Differences between two self-test results (empty list = identical numbers)."""
    problems = [f"packaged: {e}" for e in packaged.get("errors", [])]
    for step, expected in source.get("steps", {}).items():
        got = packaged.get("steps", {}).get(step)
        if got is None:
            problems.append(f"{step}: missing in packaged result")
        elif got.get("report_sha256") != expected.get("report_sha256"):
            problems.append(f"{step}: report differs from the source checkout")
    return problems


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--compare":
        found = compare(*(json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[2:]))
        print("\n".join(found) or "Packaged reports are identical to the source checkout.")
        sys.exit(1 if found else 0)
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(run_selftest(Path(sys.argv[1])))
