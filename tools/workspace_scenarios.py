"""Reproducible Stage 33 workspace states for screenshots and reviews.

    python tools/workspace_scenarios.py --scenario results --port 8601

serves the workspace in a local browser (Flet web) after preparing a named
state with fictional data only. ``tools/capture_workspace.js`` drives the
page with Playwright and saves PNG screenshots. The same scenario code is
used by ``tests/test_workspace_shell.py`` so screenshots and tests cannot
drift apart.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
import sys
from tempfile import mkdtemp
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tests"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
os.environ.setdefault("MPLBACKEND", "Agg")

# Written when the page of a scenario is finished, once for every browser.
READY = "scenario ready"

SCENARIOS = (
    "home", "data", "guided", "results", "catalog", "form", "reports",
    "questionnaires", "phone-preview", "import", "help", "settings",
    "projects", "results-stale", "settings-profile", "import-zoom", "questionnaire-120",
    "project", "import-psq", "import-120", "classic-home", "classic-groups",
    "data-master", "project-plan", "help-about", "results-checks", "data-export",
    "project-trace", "review", "handbook", "handbook-search", "handbook-article",
    "handbook-beside", "import-busy", "collect-form",
    "questionnaire-start", "questionnaire-logic", "questionnaire-responses", "import-item",
    "questionnaire-file-save", "questionnaire-file-open", "questionnaire-file-confirm",
    "requirements", "requirements-documents", "requirements-conflicts", "requirements-report",
    "requirements-applied", "requirements-list",
    "known-value", "expected-shares", "control-variables", "changed-share",
    "reference-categories", "logistic-model", "two-way",
    "planner", "planner-detect", "planner-width", "planner-project",
    "given-out", "given-out-password", "given-out-check", "given-out-ready", "given-out-report",
    "given-out-done", "given-out-recover", "given-out-older-copy", "given-out-misplaced",
    "appearance", "appearance-colours", "publish-least", "given-out-information",
    "given-out-care", "given-out-withdraw", "given-out-end",
)


def long_questionnaire(count: int = 120) -> list[dict]:
    """A fictional questionnaire with ``count`` five-point items."""
    return [{"key": f"item_{n:03d}", "kind": "likert5", "required": False,
             "prompt": f"Fictional statement {n}. I feel rested among fictional neighbours."}
            for n in range(1, count + 1)]


async def planner(app, name: str) -> None:
    """How many people an invented study needs (docs D55B)."""
    page = app.pages["planner"]
    values, page.source = {"difference": "5", "sd": "10", "dropout": "15"}, "smallest"
    page.design = "two_means"
    if name == "planner-detect":
        page.question, page.design = "detect", "two_proportions"
        values = {"share": "40", "n": "75"}
    elif name == "planner-width":
        page.question, page.design = "width", "one_proportion"
        values = {"share": "50", "width": "5", "dropout": "20"}
    page.typed |= values
    if name == "planner-project":
        app.projects.create("Course format and marks (fictional)")
        app.projects.project.save_plan({"hypotheses": [
            {"text": "Marks differ between the evening and the weekend course", "priority": "primary"}]})
    app.navigate("planner")
    await page.calculate()
    page.typed |= {"source": "Half a grade (5 points) is what the department would act on.",
                   "people": str(page.answer.recruit_total + 8),
                   "reason": "A few more than calculated, in case one class is cancelled."}
    if name == "planner-project":
        page.save()
        page.message = None
        app.navigate("project")
    app.render()


class KeptHere:
    """A credential store for a picture: this process only."""

    def __init__(self):
        self.kept: dict[str, str] = {}

    def set(self, target, secret):
        self.kept[target] = secret

    def get(self, target):
        return self.kept.get(target)

    def remove(self, target):
        return self.kept.pop(target, None) is not None


async def given_out(app, name: str) -> None:
    """A published questionnaire as a file for participants (docs D56B): at
    the start, with the copy of the key to be checked, ready to be saved, and
    with the answers of invented people read and stored."""
    import random

    import respondent_cases as cases
    import secret_store
    import survey_collection as sc
    import survey_keys as keys
    import survey_storage as store

    secret_store._BACKEND = KeptHere()
    r, root = random.Random(7), app.survey_root
    survey = store.create_survey(root, "Fictional calm before an examination",
                                 "An invented study. It takes three minutes.", cases.every_kind(),
                                 about={"language": app.ui.language})
    view = app.pages["questionnaires"].given_out
    app.navigate("questionnaires")
    view.visit(survey)
    if name == "given-out-password":
        view.ask_password(survey)
    if name in ("given-out", "given-out-password"):
        return
    collection, key = sc.create(root, survey)
    if name in ("given-out-recover", "given-out-misplaced"):       # its words are here as version 2
        second = store.create_survey(root / "other", survey.title, survey.description, list(survey.questions),
                                     about={"family": survey.family, "version": 2, "language": app.ui.language})
        app.survey_root = root / "other"
        copy = sc.read_copy(json.dumps(sc.copy_data(collection, key, "an invented password", survey.title)).encode())
        view.visit(second)
        if name == "given-out-recover":
            view.ask_recovery(sc.recovery(app.survey_root, second, copy, "an invented password"))
            return
        sc._insert(app.survey_root, second.survey_id, dict(copy.parts), {"copy_checked_on": "2026-12-30"})
        app.render()
        return
    if name == "given-out-older-copy":                             # of a trial version, and another one waits
        sc.note(root, collection, copy_checked_on="2026-12-30", unprotected=True, copy_waits=True,
                copy_saved_on="2026-12-31", attached_on="2026-12-30")
    keys.keep(collection.id, key)
    view.copy_at[collection.id] = "C:\\Research\\Fictional_calm_before_an_examination_v1.key.json"
    if name != "given-out-check":
        collection = sc.note(root, collection, copy_checked_on="2026-12-30", copy_format=sc.COPY_VERSION)
    if name == "given-out-information":                            # half done, as somebody leaves it
        view.told.now(survey)
        for part in ("responsible", "contact", "purpose"):
            view.told._field(survey, part, cases.INFORMATION["fields"][part])
        view.told._add(survey, "quote")
        app.render()
        return
    import survey_forms

    survey_forms.choose(root, survey.survey_id, information=cases.INFORMATION)
    view.told.reset()
    if name in ("given-out-care", "given-out-withdraw", "given-out-end"):
        await _care(app, name, survey, collection, key, r)
        return
    if name in ("given-out-report", "given-out-done"):
        sc.note_page(root, collection, "a page", language="en")
        store.submit_response(root, survey.survey_id, cases.typed(
            list(survey.questions), cases.person(r, list(survey.questions))))
        files = [cases.response_text(collection, cases.person(r, list(survey.questions)), cases.identifier(r))
                 for _ in range(9)]
        import survey_responses as sr
        first = sr.examine(root, survey, [("first.txt", files[0].encode())], key_of=lambda _: key)
        sr.take(root, survey, first)
        named = [SimpleNamespace(name=f"sayviq-answers-{n:08x}.txt", bytes=text.encode(), path=None)
                 for n, text in enumerate([*files, files[3]], 0x3F2A9C41)]
        named += [SimpleNamespace(name="answers.zip", bytes=b"PK\x03\x04", path=None),
                  SimpleNamespace(name="Calm_before_an_examination_v1.html", path=None,
                                  bytes=b"<!doctype html><html>sayviq-collection"),
                  SimpleNamespace(name="sayviq-answers-changed.txt", path=None,
                                  bytes=(files[5][:-9] + "AAAAAAAAA").encode())]
        await view.files_picked(named)
        if name == "given-out-done":
            await view.take()
    app.render()


async def _care(app, name: str, survey, collection, key, r) -> None:
    """The care of the answers (docs D56C): 24 invented people in a project,
    one of whom takes the answers back."""
    import analysis_runs as runs
    import questionnaire_presentation as qp
    import respondent_cases as cases
    import survey_forms
    import survey_history
    import survey_responses as sr
    import survey_withdrawal as sw

    root, view = app.survey_root, app.pages["questionnaires"].given_out
    told = survey_forms.keep(root, survey.survey_id, "information", {**cases.INFORMATION, "kept_until": "2027-01-20"})
    shown = [survey_forms.keep(root, survey.survey_id, "form", survey_forms.make(page=2, language="en", information=told.fingerprint, presentation=qp.checked({"way": way})))
             for way in ("section", "compact")]
    names = [cases.identifier(r) for _ in range(24)]
    files = [(f"{n}.txt", cases.response_text(collection, cases.person(r, list(survey.questions)), one, form=shown[n % 3 == 0].fingerprint, information=told.fingerprint,
                                              choices={"quote": n % 2 == 0, "reuse": True}).encode()) for n, one in enumerate(names)]
    app.projects.create("Calm and work beside studies (fictional)")
    sr.take(root, survey, sr.examine(root, survey, files, key_of=lambda _: key))
    app.pages["questionnaires"]._analyze(survey)
    s = app.session
    for variable in ("hours", "sure"):
        s.confirm_level(variable, "scale")
        entry = s.add_result(runs.run_descriptive(s.df, variable, "scale"), method="descriptive", roles={"variable": variable})
        s.toggle_report(entry.id)
    survey_history.note(root, survey.survey_id, "exported", what="xlsx", rows=24, sha256="0" * 64)
    app.navigate("questionnaires")
    view.visit(survey)
    view.care.opened |= {"qcare-history", "qcare-small"}
    view.care.groups = ["programme", "works"]
    app.render()
    if name == "given-out-withdraw":
        view.care.show_found(sw.find(root, app.project_root, survey, sw.shown(names[4])))
    elif name == "given-out-end":
        await view.care.ask_end(survey)


async def appearance(app, name: str) -> None:
    """How participants see a questionnaire (docs D57), and the questions that
    ask for much before it is published."""
    import questionnaire_theme as qt

    page = app.pages["questionnaires"]
    app.navigate("questionnaires")
    scale = dict(zip("12345", ("disagree", "rather disagree", "neither", "rather agree", "agree")))
    questions = [{"key": "town", "kind": "single_choice", "prompt": "Where do you live?", "options": ["In a town", "In the country"], "section": "About you"},
                 {"key": "age", "kind": "number", "prompt": "How old are you?", "section": "About you"},
                 *({"key": f"calm_{n}", "kind": "rating_scale", "prompt": text, "value_labels": scale, "section": "Calm"} for n, text in enumerate(
                     (f"Fictional statement {n}: I feel rested among my invented neighbours." for n in range(1, 13)), 1)),
                 {"key": "more", "kind": "long_text", "prompt": "What else would you like to say?", "section": "To end with"}]
    if name == "publish-least":
        questions.insert(0, {"key": "name", "kind": "short_text", "prompt": "Your full name", "section": "About you"})
    page.load_draft(questions, title="Calm among invented neighbours", description="An invented study.")
    app.render()
    if name == "publish-least":
        page._ask_publish()
        return
    page._set_mode("appearance")
    if name == "appearance-colours":
        page.look.opened.add("colours")
        page.look.change(theme={**qt.built_in("modern"), "light": {**qt.built_in("modern")["light"], "text": "#a9b4bf", "muted": "#c2c9d0"}})
    app.render()


async def projects(app) -> None:
    """Three fictional projects (one archived) and an open one with a result
    that needs review after a measurement level changed."""
    s, store = app.session, app.projects.store
    for title in ("Exam anxiety pilot (fictional)", "Peer support evaluation (fictional)"):
        store.create(title)
    archived = store.create("Pilot 2025 (fictional)")
    store.set_archived(archived.id, True)
    app.projects.create("Sleep and stress (fictional)")
    await app.load_sample("sample_scale.csv")
    page = app.pages["analyze"]
    page.mode = "guided"
    page._set_goal("compare")
    page.selection = {"outcome": ["stress_q1"], "group": "group"}
    s.confirm_level("stress_q1", "ordinal", "analyze")
    s.confirm_level("group", "nominal", "analyze")
    # Ticked through the handler, which records what it is given for (36.8).
    page._confirm("independent", True)
    await page._run_guided()
    s.toggle_report(s.results[-1].id)
    s.confirm_level("stress_q1", "scale", "data")      # the result now needs review
    app.status("")


async def project_page(app) -> None:
    """The open project's page: a data file with a result in the report, and a
    published questionnaire whose responses are their own dataset."""
    from survey_storage import create_survey, response_table, submit_response

    s = app.session
    app.projects.create("Sleep and stress (fictional)")
    await app.load_sample("sample_scale.csv")
    page = app.pages["analyze"]
    page.mode = "guided"
    page._set_goal("compare")
    page.selection = {"outcome": ["stress_q1"], "group": "group"}
    s.confirm_level("stress_q1", "ordinal", "analyze")
    s.confirm_level("group", "nominal", "analyze")
    page._confirm("independent", True)
    await page._run_guided()
    s.toggle_report(s.results[-1].id)
    survey = create_survey(app.survey_root, "Fictional wellbeing check", "Fictional items", [
        {"key": "group", "kind": "single_choice", "prompt": "Fictional group", "required": True,
         "options": ["A", "B"]},
        {"key": "rested", "kind": "likert5", "prompt": "I wake up rested (fictional).",
         "required": True, "options": []},
    ])
    for group, value in (("A", "2"), ("A", "3"), ("B", "4"), ("B", "5"), ("B", "4")):
        submit_response(app.survey_root, survey.survey_id, {"group": group, "rested": value})
    app.projects.link_questionnaire(survey.survey_id, survey.title, "published")
    app.pages["questionnaires"]._use_responses(
        survey, response_table(app.survey_root, survey.survey_id),
        app.t("responses.name", title=survey.title))
    app.projects.activate_dataset(app.projects.project.datasets()[0].id)
    app.status("")
    app.navigate("project")


async def traced_project(app) -> None:
    """SAI Phase 5 (D18): a project with Q1 and H1, the research task that
    tests H1, and its result in the report."""
    s = app.session
    app.projects.create("Sleep and stress (fictional)")
    await app.load_sample("sample_scale.csv")
    app.projects.project.save_plan({
        "objectives": "Fictional objectives.",
        "questions": [{"id": "a1b2c3d4e5f6", "type": "compare",
                       "text": "Do the groups differ in stress? (fictional)"}],
        "hypotheses": [{"id": "0a1b2c3d4e5f", "question_id": "a1b2c3d4e5f6",
                        "text": "Group A reports more stress than group B (fictional).",
                        "direction": "two-sided", "priority": "primary", "alpha": 0.05}],
    })
    # As the plan editor saves it: Q1 is the project's research question (D15),
    # and the editor starts again from the saved plan.
    app.projects.set_research_question("Do the groups differ in stress? (fictional)")
    app.pages["project"].plan.draft = None
    page = app.pages["analyze"]
    page.create_for_hypothesis("0a1b2c3d4e5f")
    s.confirm_level("stress_q1", "ordinal")
    s.confirm_level("group", "nominal")
    await page._execute("groups", {"outcome": "stress_q1", "group": "group"}, {},
                        {"independent": True})
    s.toggle_report(s.results[-1].id)


async def review(app) -> None:
    """SAI Phase 5 (D19): a supervisor's review of the traced project's
    package, with a comment on the project and one on the result."""
    from tempfile import mkdtemp
    from types import SimpleNamespace

    import supervisor_review as sr

    await traced_project(app)
    folder = Path(mkdtemp(prefix="sai-review-"))
    package = Path(app.projects.export(app.projects.info().id,
                                       folder / "Sleep_and_stress_fictional.sra", None))
    await app.hub.close()
    opened = sr.read_package(package)
    sr.add_comment(opened, author="Dr. Fictional", label="The project",
                   text="The question is clear. Name the population in it.")
    run = opened.runs[0]
    sr.add_comment(opened, author="Dr. Fictional", kind="run", target=run.id,
                   label=f"Result 1: {run.title}",
                   text="Report the effect size with its confidence interval.")
    await app.pages["review"].open_files([SimpleNamespace(path=str(package), name=package.name)])


async def apply(app, name: str) -> None:
    """Drive ``app`` (a WorkspaceApp) into the named state."""
    s = app.session
    if name in {"home", "help", "settings"}:
        app.navigate(name)
        return
    if name == "help-about":
        # SAI Phase 2: Help → About SAI (the dialog).
        import workspace_about

        app.navigate("help")
        await asyncio.sleep(1.5)
        workspace_about.open_about(app)
        return
    if name.startswith("handbook"):
        # SAI (D29): the Research Handbook: its contents, a search, an
        # article, and a tutorial beside the analysis it describes.
        handbook = app.pages["handbook"]
        app.navigate("help")
        if name == "handbook-search":
            handbook.read(None, query={"lv": "apgriezti panti", "ru": "обратные пункты"}.get(
                app.session.language, "reverse items"))
        elif name == "handbook-article":
            handbook.read("two-groups")
        elif name == "handbook-beside":
            await app.load_sample("handbook_study.csv")
            for info in list(app.session.variables.values()):
                app.session.confirm_level(info.name, info.suggested)
            page = app.pages["analyze"]
            page._set_goal("compare")
            page.selection = {"outcome": ["exam_2"], "group": "course_format"}
            app.navigate("analyze")
            handbook.consult("tutorial-compare-groups")
        else:
            handbook.read()
        return
    if name == "project-trace":
        await traced_project(app)
        app.navigate("project")
        await asyncio.sleep(1.5)            # the page on screen first, then scrolled
        await app._scroll_to_section("project-hypotheses")
        return
    if name == "review":
        await review(app)
        return
    if name in {"project", "project-plan"}:
        await project_page(app)
        if name == "project-plan":
            # Q1 with its kind chosen and a hypothesis (the plan's question row).
            plan = app.pages["project"].plan
            app.navigate("project")
            plan._set_question(0, "text", "Is shorter sleep related to higher stress? (fictional)")
            plan._set_question_type(0, "relate")
            plan.add_hypothesis_for(1)
        return
    if name in {"projects", "results-stale"}:
        await projects(app)
        app.pages["home"].hide_onboarding = True
        app.navigate("home" if name == "projects" else "results")
        return
    if name == "settings-profile":
        from researcher_profile import ResearcherProfile

        await projects(app)
        app.pages["settings"].profile.draft = ResearcherProfile(
            display_name="Fictional researcher", study_level="master",
            research_field="Educational psychology", experience="some",
            explanations="standard")
        app.navigate("settings")
        return
    if name in {"data-master", "data-export"}:
        # SAI Phase 1 (audit N5/N6): the 98-column synthetic master fixture,
        # the wide dictionary and preview the audit found clipped. SAI Phase
        # 3 (D14): data-export shows the page's Export view.
        import tempfile
        from windows_gui_e2e import master_fixture

        folder = Path(tempfile.mkdtemp(prefix="sai-master-"))
        await app.load_path(str(master_fixture(folder)))
        app.navigate("data")
        if name == "data-export":
            app.pages["data"]._set_view("data-view-export")
        return
    if name in {"known-value", "expected-shares", "control-variables", "changed-share",
                "reference-categories", "logistic-model", "two-way"}:
        await essential(app, name)
        return
    if name in {"data", "guided", "results", "catalog", "form", "reports", "results-checks"}:
        await app.load_sample("sample_scale.csv")
    if name == "data":
        s.confirm_level("group", "nominal")
        app.navigate("data")
        return
    page = app.pages["analyze"]
    if name in {"guided", "results", "reports", "results-checks"}:
        page.mode = "guided"
        page._set_goal("compare")
        page.selection = {"outcome": ["stress_q1"], "group": "group"}
        s.confirm_level("stress_q1", "ordinal", "analyze")
        s.confirm_level("group", "nominal", "analyze")
        page._confirm("independent", True)
        app.navigate("analyze")
        if name == "guided":
            return
        await page._run_guided()
        if name == "results-checks":
            # SAI Phase 3: the result's Checks view (its assumption checks).
            app.pages["results"]._set_view("result-view-checks")
        if name == "reports":
            s.toggle_report(s.results[-1].id)
            page._set_goal("scale")
            page.selection = {"items": ["stress_q1", "stress_q2", "stress_q3", "stress_q4"]}
            for item in page.selection["items"]:
                s.confirm_level(item, "ordinal", "analyze")
            # Confirm what the current recommendation asks for (Stage 36.3:
            # item diagnostics ask "one_construct"); a blocked run must not
            # pass silently, or the report would lose its first result.
            from workspace_methods import advise

            for key in advise("scale", page.selection, s).design_checks:
                page._confirm(key, True)
            before = len(s.results)
            await page._run_guided()
            if len(s.results) != before + 1:
                raise RuntimeError("the reports scenario's scale analysis did not run")
            s.toggle_report(s.results[-1].id)
            app.navigate("reports")
        return
    if name == "catalog":
        page.mode = "all"
        app.navigate("analyze")
        return
    if name == "form":
        page.mode = "all"
        page._open_method("omnibus")
        app.navigate("analyze")
        return
    if name in {"questionnaires", "phone-preview"}:
        builder = app.pages["questionnaires"]
        builder.preview_width = "phone" if name == "phone-preview" else "desktop"
        builder.template = "psychology"
        builder._load_template()
        builder._set_title("Fictional wellbeing pilot")
        builder.selected = 1
        builder.mode = "preview" if name == "phone-preview" else "build"
        app.navigate("questionnaires")
        return
    if name in {"questionnaire-start", "questionnaire-logic", "questionnaire-responses"}:
        # A questionnaire with a rule, published once, and the draft after it.
        builder = app.pages["questionnaires"]
        builder.template = "students"
        builder._load_template()
        builder._set_title("Fictional study habits")
        builder._publish()
        builder._set_title("Fictional study habits, second wave")
        builder.mode, builder.feedback = name.removeprefix("questionnaire-"), None
        if name == "questionnaire-start":
            builder.mode = "build"
        app.navigate("questionnaires")
        if name == "questionnaire-start":
            builder.close()
        return
    if name in ("appearance", "appearance-colours", "publish-least"):
        await appearance(app, name)
        return
    if name.startswith("given-out"):
        await given_out(app, name)
        return
    if name.startswith("questionnaire-file-"):
        # Saved as a file with its rights (D46); opened on the computer that
        # has its first version; or open as a draft with what is to confirm.
        import questionnaire_file as qf

        builder = app.pages["questionnaires"]
        builder.template = "psychology"
        builder._load_template()
        builder._set_title("Fictional stress study")
        survey = builder._publish()
        app.navigate("questionnaires")
        data = qf.of_survey(survey, language="en", rights="permission", note="CC BY 4.0",
                            program="SAYVIQ")
        if name == "questionnaire-file-save":
            builder.files.ask_save()
            return
        reading = qf.read(json.dumps(data).encode())
        if name == "questionnaire-file-open":
            builder.files._ask_open(reading, "stress.questionnaire.json")
        else:
            builder.files._open(reading, "stress.questionnaire.json")
        return
    if name == "questionnaire-120":
        builder = app.pages["questionnaires"]
        builder.load_draft(long_questionnaire(120), title="Fictional 120-item inventory")
        builder.selected = None
        app.navigate("questionnaires")
        return
    if name == "import-zoom":
        from synthetic_documents import connectedness_text_pdf

        page = app.pages["import"]
        app.navigate("import")
        await page.open_bytes(connectedness_text_pdf(), "synthetic_two_versions.pdf")
        page.zoom = "150"
        page.enlarge_page()
        return
    if name == "import":
        from synthetic_documents import connectedness_text_pdf

        page = app.pages["import"]
        app.navigate("import")
        await page.open_bytes(connectedness_text_pdf(), "synthetic_two_versions.pdf")
        if len(page.session.instruments) > 1:
            page._instrument(1)
        page._select(0)
        return
    if name == "import-psq":
        from synthetic_documents import psq_like_pdf

        page = app.pages["import"]
        app.navigate("import")
        await page.open_bytes(psq_like_pdf(), "synthetic_strain_questionnaire.pdf")
        page.opened.add("imp-excluded")
        app.render()
        return
    if name == "import-busy":
        # Step 4 of a review, in a program that needs a second to keep each
        # change (a slow computer): the next ticks come before it is done.
        # A document with a text layer: the browser job in CI has no OCR.
        import time

        from synthetic_documents import numbered_items_pdf

        page = app.pages["import"]
        app.navigate("import")
        await page.open_bytes(numbered_items_pdf(12), "synthetic_12_items.pdf")
        page.step = "confirm"
        app.render()
        keep = page._autosave

        def slowly():
            time.sleep(1.0)
            keep()

        page._autosave = slowly
        return
    if name == "collect-form":
        # The form in which a response is given, a typed answer first.
        from survey_storage import create_survey

        survey = create_survey(app.survey_root, "Fictional study habits", "Fictional items", [
            {"key": "helped", "kind": "short_text", "prompt": "What helped you most (fictional)?"},
            {"key": "sources", "kind": "multiple_choice", "prompt": "Where did you look?",
             "options": ["Library", "Search engine", "None of these"],
             "none_option": "None of these"},
            {"key": "rested", "kind": "likert5", "prompt": "I wake up rested (fictional)."},
        ])
        app.navigate("questionnaires")
        app.pages["questionnaires"]._collect(survey)
        return
    if name in {"import-120", "import-item"}:
        from synthetic_documents import numbered_items_pdf

        page = app.pages["import"]
        app.navigate("import")
        await page.open_bytes(numbered_items_pdf(120), "synthetic_120_items.pdf")
        page._go("items")
        if name == "import-item":        # one item open, its place marked in the source
            page._select(46, reveal=True)
        return
    if name.startswith("planner"):
        await planner(app, name)
        return
    if name.startswith("requirements"):
        # Two invented guides, one of a faculty and one of a journal (D54).
        from requirement_fixtures import journal_guide, thesis_guide
        from requirement_rules import CONFIRMED

        if name in {"requirements-applied", "requirements-report"}:
            await apply(app, "reports")
        page, language = app.pages["requirements"], app.ui.language
        app.navigate("requirements")
        await page.read_in("thesis_guide.pdf", thesis_guide(language))
        thesis = page.profile.sources[0]
        thesis.level, thesis.dated = "faculty", "12.03.2025"
        thesis.institution = thesis.found["institution"]["text"].split(",")[0]
        page.commit()
        if name == "requirements":              # a rule open, its sentence marked in the guide
            page.feedback = None
            page.select(next(rule for rule in page.visible() if rule.kind == "margin_left"))
            return
        for rule in page.profile.rules:
            rule.decide(CONFIRMED)
        if name == "requirements-report":
            page.commit()
            page.go("report")
            return
        if name == "requirements-applied":
            page.go("report")
            page.report.apply()
            app.pages["reports"].requirements.opened.add("reports-requirements")
            app.navigate("reports")
            return
        await page.read_in("journal_instructions.pdf", journal_guide())
        journal = page.profile.sources[1]
        journal.level, journal.dated = "journal", "2026"
        page.commit()
        if name == "requirements-list":
            page.create("", "programme:rsu-psychology-bachelor-2022")
            page.leave()
            return
        page.go("documents" if name == "requirements-documents" else "conflicts")
        return
    raise ValueError(f"Unknown scenario: {name}")


async def classic(page, name: str) -> None:
    """The unchanged classic interface, for before/after comparisons."""
    import research_app

    captured = {}
    original = research_app.build_interface

    def spy(page_, controls, actions, **kwargs):
        captured.update(controls=controls, actions=actions)
        return original(page_, controls, actions, **kwargs)

    research_app.build_interface = spy
    try:
        await research_app.main(page, interface="classic")
    finally:
        research_app.build_interface = original
    if name == "classic-groups":
        controls, actions = captured["controls"], captured["actions"]
        await actions["load_scale_example"](None)
        controls["group_variable"].value = "group"
        controls["group_outcome"].value = "stress_q1"
        controls["group_outcome_scale"].value = "ordinal"
        controls["group_method"].value = "mannwhitney"
        controls["group_independent"].value = True
        await actions["calculate_groups"](None)
        # The classic switcher is registered through the import navigation.
        for control in page.controls[0].controls[0].content.controls:
            for button in getattr(control, "controls", []) or []:
                text = getattr(getattr(button, "content", None), "value", "") or ""
                if "Compare groups" in str(text):
                    button.on_click(None)
        page.update()


async def essential(app, name: str) -> None:
    """The essential methods (docs D55) on the Handbook's fictional study."""
    import json

    await app.load_sample("handbook_study.csv")
    for info in list(app.session.variables.values()):
        app.session.confirm_level(info.name, info.suggested)
    page = app.pages["analyze"]
    if name == "expected-shares":
        page.mode = "all"
        page._open_method("goodness_of_fit")
        page.form_roles = {"variable": "faculty"}
        page.form_options["expected"] = json.dumps({"kind": "share", "values": {
            "Business": "40", "Engineering": "30", "Social sciences": "25"}})
        app.navigate("analyze")
        return
    goal, selection, typed = {
        "known-value": ("known", {"variable": "exam_2"}, {"reference": "57.5"}),
        "control-variables": ("relate", {"x": "exam_2", "y": ["exam_1", "sleep_hours"],
                                         "controls": ["study_hours"]}, {}),
        "changed-share": ("change", {"measures": ["works", "passed_first_try"]}, {"category": "1"}),
        # The models with categories (docs D55C): a choice still open, and a result.
        "reference-categories": ("predict", {"outcome": "passed_first_try", "predictors": [
            "study_hours", "faculty", "course_format"]}, {
                "event": "1", "references": json.dumps({"faculty": "Business"}), "compare": "faculty"}),
        "logistic-model": ("predict", {"outcome": "passed_first_try", "predictors": [
            "study_hours", "faculty", "course_format"]}, {
                "event": "1", "references": json.dumps({"faculty": "Business", "course_format": "on site"}),
                "compare": "faculty", "weights": "equal"}),
        "two-way": ("compare", {"outcome": ["exam_2"], "group": "faculty", "second": "course_format"},
                    {"squares": "III", "compare": "simple", "focus": "course_format"}),
    }[name]
    page._set_goal(goal)
    page.selection, page.typed = selection, typed
    app.navigate("analyze")
    given = {"changed-share": ("same_people",), "logistic-model": ("planned", "model"),
             "two-way": ("independent", "assumptions")}.get(name, ())
    for key in given:
        page._confirm(key, True)
    if given:
        await page._run_guided()


def serve(scenario: str, port: int, language: str, theme: str) -> None:
    import flet as ft

    from workspace_shell import ClassicBridge, WorkspaceApp

    storage = Path(mkdtemp(prefix="workspace-scenario-"))

    async def main(page: ft.Page):
        if scenario.startswith("classic"):
            await classic(page, scenario)
            print(READY, flush=True)
            return
        import app_identity
        from user_settings import UserSettings, path_for

        page.title = app_identity.DISPLAY_NAME
        page.padding = 0
        # A settings file of its own, never made from this computer's files
        # (the scenario's language and theme are what the screenshot shows).
        app = WorkspaceApp(page, bridge=ClassicBridge(survey_root=storage / "surveys"),
                           language=language,
                           settings=UserSettings.load(path_for(storage), migrate=False))
        app.theme_choice = theme
        app.mount()
        await apply(app, scenario)
        print(READY, flush=True)

    ft.run(main, view=ft.AppView.WEB_BROWSER, port=port)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", default="home", choices=SCENARIOS)
    parser.add_argument("--port", type=int, default=8601)
    parser.add_argument("--language", default="en", choices=("en", "lv", "ru"))
    parser.add_argument("--theme", default="light", choices=("light", "dark"))
    args = parser.parse_args(argv)
    serve(args.scenario, args.port, args.language, args.theme)
    return 0


if __name__ == "__main__":
    sys.exit(main())
