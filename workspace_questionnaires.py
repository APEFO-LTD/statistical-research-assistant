"""The scientific import workspace (source beside what was read from it), and
a question as a respondent sees it.

The import workspace drives ``import_session.ImportSession`` — the classic
importer pipeline — and keeps each document's review on this computer
(``import_review``). What it creates is a draft in the questionnaire
workspace (``workspace_builder``, docs D45).
"""

from __future__ import annotations

import asyncio
import contextlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import shutil
import struct

import flet as ft

import workspace_components as wc
import workspace_handbook
import workspace_tokens as tk
from import_review import (
    DEFAULT_OCR, OCR_CHOICES, FormReview, ReviewRecord, ReviewStore, form_fingerprint,
    ocr_language_used, read_the_same, scanned_pages, sessions_folder, source_sha256,
)
from import_session import CONFIRMATIONS, ImportSession, flags_of, fresh_checks, open_points
from import_wording import ImportWording, evidence_text, import_wording, message
from item_counts import ItemCounts, counts_of
from item_levels import (
    in_words, missing_name, numbers_from, numbers_text, place_for, shown_number, titled,
)
from workspace_text import count_text

IMPORT_SUFFIXES = (".pdf", ".docx", ".doc")


def pages_text(language: str, pages) -> str:
    """"page 2" / "pages 2, 3 and 5" in the interface language."""
    numbers = [str(p) for p in sorted(set(pages))]
    if not numbers:
        return ""
    if language == "lv":
        if len(numbers) == 1:
            return f"{numbers[0]}. lappuse"
        return ", ".join(n + "." for n in numbers[:-1]) + f" un {numbers[-1]}. lappuse"
    if language == "ru":
        if len(numbers) == 1:
            return f"страница {numbers[0]}"
        return f"страницы {', '.join(numbers[:-1])} и {numbers[-1]}"
    if len(numbers) == 1:
        return f"page {numbers[0]}"
    return f"pages {', '.join(numbers[:-1])} and {numbers[-1]}"


KINDS = ("single_choice", "multiple_choice", "likert5", "likert7", "rating_scale",
         "yes_no", "number", "short_text", "long_text", "date", "consent")
CHOICE_KINDS = {"single_choice", "multiple_choice"}
SCALE_KINDS = {"likert5", "likert7", "rating_scale"}
TEMPLATES = ("psychology", "demographics", "students", "hr", "marketing")  # labels: q.template.*


def scale_name(scheme) -> str:
    """"Never / Rarely / Often"; the codes where the import read no words."""
    codes = scheme.codes or [""] * scheme.size
    return " / ".join(label or code or "…" for label, code in zip(scheme.labels, codes))


def scale_library(language: str, draft: list[dict]) -> list[tuple[str, str, dict]]:
    """(id, label, {"kind", "value_labels"}) — presets plus scales in the draft."""
    from survey_ui import preset_value_labels, semantic_differential_labels
    from workspace_text import t

    library = []
    for name in ("agreement", "frequency", "quality"):
        for kind in ("likert5", "likert7"):
            try:
                labels = preset_value_labels(name, kind, language)
            except (KeyError, ValueError):
                continue
            library.append((f"{name}-{kind}", t(language, "q.scale.points",
                                                scale=t(language, f"q.scale.{name}"),
                                                count=kind[-1]),
                            {"kind": kind, "value_labels": labels}))
    library.append(("semantic", t(language, "q.scale.semantic"),
                    {"kind": "rating_scale", "value_labels": semantic_differential_labels(language)}))
    seen = set()
    for q in draft:
        labels = q.get("value_labels") or {}
        if q.get("kind") in SCALE_KINDS and labels:
            signature = tuple(labels.items())
            if signature not in seen and len(library) < 40:
                seen.add(signature)
                shown = " / ".join(list(labels.values())[:3]) + ("…" if len(labels) > 3 else "")
                # Named by its codes and labels: the same scale after the draft has
                # changed, not the next one at its place (docs D53).
                name = hashlib.sha256(repr(signature).encode()).hexdigest()[:12]
                library.append((f"draft-{name}", t(language, "q.scale.from_draft", labels=shown),
                                {"kind": q["kind"], "value_labels": dict(labels)}))
    return library


def respondent_question(ui: wc.Ui, question: dict, value, on_change, *, number: int | None = None,
                        width: int | None = None, stays: bool = False) -> ft.Control:
    """One question rendered with the control a respondent will use.

    ``stays``: this control is kept on screen after an answer (the form in
    which a response is given), so it shows itself which other answers a
    tick takes back; the preview is drawn again by its page."""
    from survey_storage import choose_answer, likert_choices

    kind = question.get("kind")
    prompt = question.get("prompt", "")
    title = (f"{number}. " if number else "") + prompt + (" *" if question.get("required") else "")
    controls: list[ft.Control] = [wc.text(ui, title, tk.TYPE_BODY_L, weight=ft.FontWeight.W_500)]
    key = question.get("key", "")

    def long(text: str) -> bool:
        """Flet keeps the label of a box or a circle on one line, cut at the
        edge: one that is wider than the form stands beside it as a text."""
        return width is not None and len(text) * 0.55 * ui.size(14) > width - 56

    def words(text: str) -> ft.Text:
        return ft.Text(text, size=ui.size(14), color=ui.p.text)

    def box(text: str, *args, **more) -> ft.Checkbox:
        made = wc.checkbox(ui, text, *args, **more)
        if long(text):
            made.label, made.semantics_label = ft.Container(words(text), width=width - 56), text
        return made

    def circle(value: str, text: str) -> ft.Control:
        if long(text):
            return ft.ListTile(leading=ft.Radio(value=value), title=words(text), toggle_inputs=True,
                               content_padding=0, horizontal_spacing=0, dense=True)
        return ft.Radio(value=value, label=text,
                        label_style=ft.TextStyle(size=ui.size(14), color=ui.p.text))

    def radio(options: list[tuple[str, str]]):
        return ft.RadioGroup(
            value=None if value is None else str(value),
            on_change=wc.given(ui, lambda e: on_change(key, e.control.value)),
            content=ft.Column([circle(v, text) for v, text in options], spacing=0),
            data=f"answer-{key}")

    if kind in CHOICE_KINDS and kind == "single_choice":
        controls.append(radio([(o, o) for o in question.get("options", [])]))
    elif kind == "multiple_choice":
        chosen = list(value or [])
        boxes: dict[str, ft.Checkbox] = {}

        def ticked(option: str, tick: bool) -> None:
            answer = choose_answer(question, [o for o, made in boxes.items() if made.value],
                                   option, tick)
            if stays:
                for other, made in boxes.items():
                    if bool(made.value) != (other in answer):
                        made.value = other in answer
            on_change(key, answer)

        for option in question.get("options", []):
            boxes[option] = box(
                option, option in chosen,
                on_change=lambda e, o=option: ticked(o, bool(e.control.value)),
                data=f"answer-{key}-{option}")
        controls.append(ft.Column(list(boxes.values()), spacing=0))
    elif kind in SCALE_KINDS:
        try:
            options = [(str(code), label) for code, label in likert_choices(question)]
        except (ValueError, KeyError):
            options = []
        options += [(code, label) for code, label in (question.get("missing_options") or {}).items()]
        controls.append(radio(options))
    elif kind == "yes_no":
        controls.append(radio([("Yes", ui.t("common.yes")), ("No", ui.t("common.no"))]))
    elif kind == "consent":
        controls.append(box(question.get("prompt", ""), value is True,
                            on_change=lambda e: on_change(key, bool(e.control.value)),
                            data=f"answer-{key}"))
    else:
        field = wc.text_field(ui, ui.t("q.your_answer"), "" if value is None else str(value),
                              multiline=kind == "long_text", width=width,
                              on_change=lambda e: on_change(key, e.control.value),
                              hint="YYYY-MM-DD" if kind == "date" else None,
                              data=f"answer-{key}")
        if kind == "number":
            field.keyboard_type = ft.KeyboardType.NUMBER
        controls.append(field)
    return ft.Container(ft.Column(controls, spacing=tk.SPACE_2),
                        padding=ft.Padding.symmetric(vertical=tk.SPACE_2),
                        data=f"preview-{key}")


def ocr_language_options(language: str, installed=None) -> list[tuple[str, str]]:
    """(code, label) of the OCR languages offered, e.g. ("lav", "Latvian");
    only those whose language data is installed, when that is known."""
    from workspace_text import t

    options = []
    for code in OCR_CHOICES:
        parts = code.split("+")
        if installed and not all(part in installed for part in parts):
            continue
        options.append((code, " + ".join(t(language, f"imp.ocr_lang.{part}") for part in parts)))
    return options


def ocr_language_name(language: str, code: str | None) -> str:
    """"Latvian + English" for "lav+eng", inside a sentence of the interface
    language (Latvian and Russian write language names in lower case)."""
    from workspace_text import T, t

    names = [t(language, f"imp.ocr_lang.{part}") if f"imp.ocr_lang.{part}" in T else part
             for part in str(code or "").split("+") if part]
    if language in ("lv", "ru"):
        names = [name[:1].lower() + name[1:] for name in names]
    return " + ".join(names)


@dataclass
class FormProgress:
    """The researcher's review of one form while the document is open:
    items compared with the source, the three confirmations, and the
    wording and scale reviews in the order they were applied. What is typed
    and not applied yet is kept while another form is on the page."""

    reviewed: set = field(default_factory=set)
    checks: dict = field(default_factory=dict)
    actions: list = field(default_factory=list)
    typed: dict = field(default_factory=dict)
    scale_edits: dict = field(default_factory=dict)
    scale_errors: dict = field(default_factory=dict)


# The share of the page that the source has beside the items: usually, and
# when it is made larger. The edge between them can be moved (workspace_panes).
SOURCE_SHARE, SOURCE_LARGE = 0.42, 0.62


class ImportPage:
    """The review wizard: source and version → shared response scale →
    items → confirm and create (spec §10, Stage 36.5 UI)."""

    STEPS = ("source", "scale", "items", "confirm")
    # A long list is shown a page of rows at a time (spec §10: 200+ items).
    PAGE_SIZE = 100
    PAGE_LIMIT = 150

    def __init__(self, app):
        self.app = app
        self.session = ImportSession()
        self.original = None        # the review as read: "discard" returns to it
        self.page_number = 1
        self.selected: int | None = None
        self.busy = False
        self.reading = "text"       # what the reader does while busy: "text" or "ocr"
        self.reading_name = ""
        self.reading_language: str | None = None
        self.error: str | None = None   # why the last document could not be read
        self.scale_edits: dict = {}
        self.scale_errors: dict = {}
        self._page_cache: dict = {}
        self._drawn_in = ""         # the language of the pictures in it
        self.zoom = "fit"           # enlarged page view: fit, 150 or 200 (%)
        # Review wizard (Issue #31): source → shared scale → items → confirm.
        self.step = "source"
        self.scroll_area: ft.Control | None = None     # what was read, beside the source
        self._source_area: ft.Control | None = None
        self.ocr_shown: bool | None = None     # the OCR row; None: if OCR read the document
        self._show_place = False    # scroll the source to the selected item
        self._source_top = False    # another page of the source: from its top
        self.filter = "all"         # items step: "all" or "attention"
        self.progress: str | None = None   # what the reading is doing now
        self.progress_done: tuple[int, int] | None = None  # OCR pages read, of how many
        self._cancel = None         # threading.Event while reading
        self.opened: set[str] = set()
        self._editor_height = 0.0   # the open item editor, as laid out
        # Stage 36.5 UI: the form under review is the researcher's choice. Of
        # several that are taken into one questionnaire (docs D52, ``parts``,
        # in the order of the document) it is the one on the page.
        self.chosen: int | None = None
        self.parts: list[int] = []
        self._alike: bool | None = None     # two forms are versions of one instrument
        self.forms_progress: dict[int, FormProgress] = {}
        self.fingerprints: dict[int, str] = {}
        self.list_page = 0
        self.sha: str | None = None
        self.source_path: str | None = None
        self.ocr_language: str | None = None     # the OCR language of the reading
        self.ocr_manual: tuple[int, ...] = ()     # pages read with "OCR this page"
        self.ocr_choice: str | None = None        # the language chosen for the next OCR
        self.scan: tuple[int, ...] = ()           # scanned pages waiting for OCR
        self.restored: tuple[int, int] | None = None
        self.restore_partial = False
        self._typed: dict[int, str] = {}          # wording typed, not applied yet
        # The form for an item that the import missed (docs D50): its number
        # (None: the researcher enters it), and what is typed into it.
        self.adding: dict | None = None
        self._ocr_runtime: tuple[bool, tuple[str, ...]] | None = None
        self._profile = None                # ocr_profile.Profile while reading
        self.last_profile: dict | None = None
        self.store = ReviewStore(sessions_folder(app.survey_root))

    # ------------------------------------------------------------- words
    @property
    def words(self) -> ImportWording:
        """The importer's own texts in the language of the interface (docs D49)."""
        return import_wording(self.app.ui.language)

    def _title(self, form) -> str:
        """The name of a form as the page shows it, and as its draft gets it."""
        return self.words.title(form.title, self.session.filename)

    def _form_notes(self, form) -> list[str]:
        """The warnings of a form that hold now: that its scales are not
        confirmed is said until they are."""
        from scientific_survey_import import SHARED_SCALE_WARNING, not_recognized

        # Numbers that are missing are named once, all together.
        said = {not_recognized(number) for number in form.evidence.missing_items}
        if all(scheme.structure_confirmed for scheme in form.schemes):
            said.add(SHARED_SCALE_WARNING)
        from dropped_items import said_now

        notes = (said_now(form, note) for note in form.warnings if note not in said)
        return [self._words_of(form, note) for note in notes if note is not None]

    def _words_of(self, form, note: str) -> str:
        """A note about items in the language of the interface, with the
        numbers that the source prints for them."""
        return in_words(form.questions, note, self.words)

    def _item_notes(self, row, scheme) -> list[str]:
        """What the importer noted about an item. That a scale is proposed for
        it is true until the researcher has confirmed the scale."""
        from scientific_survey_import import proposes_scheme

        confirmed = scheme is not None and scheme.structure_confirmed
        notes = [self.app.t("imp.scale_note.confirmed", labels=" / ".join(scheme.labels))
                 if confirmed and proposes_scheme(note, scheme) else
                 self._words_of(self.session.instrument, note) for note in row.notes]
        return list(dict.fromkeys(notes))

    # ----------------------------------------------------------- reading
    async def open_files(self, files):
        picked = files[0]
        name = str(getattr(picked, "name", "") or Path(getattr(picked, "path", "") or "").name)
        path = getattr(picked, "path", None) or None
        try:
            if path:
                binary = await asyncio.to_thread(Path(path).read_bytes)
            else:
                binary = getattr(picked, "bytes", None)
            await self.open_bytes(binary, name, path=path)
        except Exception as error:
            self._fail(self.app.t("imp.read_failed", name=name, error=self.words.unread(error)))

    def unreadable(self, name: str) -> str | None:
        """Why this document cannot be read here, with what to do instead
        (checked before anything is replaced)."""
        suffix = Path(name).suffix.lower()
        if suffix not in IMPORT_SUFFIXES:
            return self.app.t("imp.unsupported", name=name)
        if suffix == ".doc" and shutil.which("antiword") is None:
            return self.app.t("imp.doc_unavailable", name=name)
        return None

    async def open_bytes(self, binary: bytes, name: str, *, path: str | None = None,
                         language: str | None = None):
        """Read a document in a worker thread, with progress and Cancel.

        It is read into a fresh session: a document that cannot be read
        leaves the one under review as it was. The same bytes reviewed
        before (the same SHA-256) come back with that review. A PDF without
        any text layer is not read before the researcher has chosen the
        OCR language; ``language`` reads it (or any PDF's image pages) with
        local OCR in that language."""
        import threading

        import ocr_profile

        problem = self.unreadable(name)
        if problem:
            # Nothing is opened, and a document already under review stays.
            self._fail(problem)
            return
        if not isinstance(binary, bytes) or not binary:
            self._fail(self.app.t("imp.read_failed", name=name,
                                  error=self.app.t("common.not_available")))
            return
        # Where this reading's time goes (Stage 36.8): ocr_profile.
        profile = ocr_profile.Profile(f"{name} · {language or 'text'}")
        with profile.stage("source_open"):
            sha = source_sha256(binary)
            record = self.store.load(sha)
        chosen_language = language
        if language is None and record is not None:
            language = record.ocr_language
        if language is None and record is None and Path(name).suffix.lower() == ".pdf":
            pages = await asyncio.to_thread(scanned_pages, binary)
            if pages:
                await self._offer_scan(binary, name, sha, path, pages)
                return
        loop = asyncio.get_running_loop()
        self._cancel = threading.Event()
        self.busy, self.error, self.progress = True, None, None
        self.progress_done = None
        self.reading = "ocr" if language else "text"
        self.reading_name, self.reading_language = name, language
        self._profile = profile
        with profile.stage("ui_update"):
            self.app.render()
        profile.renders += 1

        def progress(message: str):
            loop.call_soon_threadsafe(self._show_progress, message)

        fresh = ImportSession()
        manual = record.ocr_pages if record is not None and language else ()
        restored = remember = False
        first_page = None
        stop = asyncio.Event()
        watcher = asyncio.create_task(ocr_profile.watch_event_loop(profile, stop))
        try:
            with ocr_profile.activate(profile):
                await asyncio.to_thread(fresh.open, binary, name, progress=progress,
                                        cancel=self._cancel, language=language)
                if manual:
                    await asyncio.to_thread(fresh.ocr_pages, list(manual), language,
                                            cancel=self._cancel)
                # The page shown first is drawn here, in the worker: drawn
                # while rendering, it held the window (the event loop) still.
                number = (fresh.instrument.first_page if fresh.instrument is not None else 1) or 1
                with contextlib.suppress(Exception):
                    with profile.stage("page_rendering"):
                        first_page = (number, await asyncio.to_thread(
                            fresh.render_page, number, words=self.words))
        except Exception as error:
            self.error = self.app.t("imp.read_failed", name=name, error=self.words.unread(error))
        else:
            with profile.stage("review_model"):
                self._adopt(fresh, sha=sha, path=path, language=language, manual=manual)
                if first_page is not None and first_page[0] == self.page_number:
                    self._pictures()[(self.page_number, 0)] = first_page[1]
                if record is not None:
                    restored = self._restore(record)
            # The OCR language the researcher chose is part of the review.
            remember = bool(chosen_language) and not restored
        finally:
            self.busy, self.progress, self._cancel = False, None, None
            stop.set()
            with contextlib.suppress(Exception):
                await watcher
        if remember:
            with profile.stage("review_model"):
                self._autosave()
        self._announce()
        with profile.stage("ui_update"):
            self.app.render()
        profile.renders += 1
        if restored and self.step == "items" and self.selected is not None:
            self._reveal(self.selected)
        profile.facts.update({
            "language": language, "pages": self.session.page_count,
            "ocr_pages": list(self.session.ocr_pages_used),
            "items": sum(len(x.questions) for x in self.session.instruments),
            "forms": len(self.session.instruments), "error": bool(self.error)})
        self.last_profile = profile.result()
        self._profile = None
        profile.write()

    async def _offer_scan(self, binary: bytes, name: str, sha: str, path, pages):
        """A PDF without any text layer: show it and offer local OCR in the
        language the researcher chooses (nothing is read before)."""
        from visual_survey_review import pdf_page_count

        try:
            count = await asyncio.to_thread(pdf_page_count, binary)
        except Exception as error:
            self._fail(self.app.t("imp.read_failed", name=name, error=self.words.unread(error)))
            return
        preview = ImportSession(filename=name, source=binary, page_count=count,
                                image_pages=tuple(pages))
        self._adopt(preview, sha=sha, path=path, language=None)
        self.scan = tuple(pages)
        self.page_number = pages[0]
        self._ocr_runtime = await asyncio.to_thread(self._probe_ocr)
        self.app.status(self.app.t("imp.scan_status", name=name), "info")
        self.app.render()

    @staticmethod
    def _probe_ocr() -> tuple[bool, tuple[str, ...]]:
        """Whether local OCR runs here, and its installed languages."""
        try:
            from visual_survey_review import tesseract_available

            if not tesseract_available():
                return False, ()
            from ocr_runtime import ocr_readiness

            return True, tuple(ocr_readiness().languages)
        except Exception:
            return False, ()

    def _adopt(self, session: ImportSession, *, sha: str | None, path, language,
               manual=()) -> None:
        """Take a fresh reading: its review starts from what was read."""
        self.session = session
        self.original = session.review
        self.sha, self.source_path = sha, path
        self.ocr_language = ((language or ocr_language_used(session.review))
                             if session.ocr_pages_used else None)
        self.ocr_manual = tuple(manual)
        self.fingerprints = {i: form_fingerprint(x) for i, x in enumerate(session.instruments)}
        # One form is the form; between two or more the researcher chooses.
        self.chosen = 0 if len(session.instruments) == 1 else None
        self.parts, self._alike = [] if self.chosen is None else [0], None
        self.forms_progress = {}
        self.step, self.filter, self.selected, self.list_page = "source", "all", None, 0
        self.page_number, self.scale_edits, self.scale_errors = 1, {}, {}
        self._page_cache, self._typed, self.adding = {}, {}, None
        self.ocr_shown, self._source_top = None, True
        self.scan, self.restored, self.restore_partial, self.error = (), None, False, None
        if session.instrument is not None:
            self.page_number = session.instrument.first_page or 1

    def _fail(self, message: str) -> None:
        """A document could not be read: say why; whatever was under review stays."""
        self.error = message
        self.app.status(message, "danger")
        self.app.render()

    def _announce(self) -> None:
        """The outcome of a reading in the application's status line."""
        t, s = self.app.t, self.session
        if self.error:
            self.app.status(self.error, "danger")
        elif s.instruments:
            self.app.status(t("imp.read_ok", instruments=len(s.instruments),
                              items=sum(len(i.questions) for i in s.instruments),
                              name=s.filename), "success")
        elif self._unread_pages()[0]:
            self.app.status(t("imp.scan_status", name=s.filename), "warning")
        else:
            self.app.status(t("imp.none_found", name=s.filename), "warning")

    def _show_progress(self, message: str):
        """A progress message of the reader, in the interface language."""
        import re

        match = re.search(r"page (\d+) with local OCR \((\d+) of (\d+)\)", message)
        if match:
            self.reading = "ocr"
            self.progress_done = (int(match[2]) - 1, int(match[3]))
        self.progress = (self.app.t("imp.ocr_progress", page=match[1], done=match[2],
                                    total=match[3]) if match else message)
        if self.busy:
            profile = getattr(self, "_profile", None)
            if profile is None:
                self.app.render()
                return
            with profile.stage("ui_update", beside=True):     # the worker goes on reading
                self.app.render()
            profile.renders += 1

    def cancel_reading(self, e=None):
        if self._cancel is not None:
            self._cancel.set()
            self.progress = self.app.t("imp.cancelling")
            self.app.render()

    # ------------------------------------------------- autosave and resume
    def _progress(self) -> FormProgress | None:
        if self.chosen is None:
            return None
        return self.forms_progress.setdefault(self.chosen, FormProgress())

    def _stash_form(self) -> None:
        """Keep the form's own review while another form is looked at."""
        progress = self._progress()
        if progress is not None:
            progress.reviewed = set(self.session.reviewed)
            progress.checks = dict(self.session.checks)
            progress.typed, progress.scale_edits, progress.scale_errors = (
                self._typed, self.scale_edits, self.scale_errors)

    def _review_of(self, index: int) -> tuple:
        """(form, items compared with the source, what was confirmed) of one
        of the forms, on the page or not."""
        s = self.session
        if index == self.chosen:
            return s.instrument, s.reviewed, s.checks
        kept = self.forms_progress.get(index) or FormProgress()
        return s.instruments[index], kept.reviewed, kept.checks

    def _confirmed(self, key: str) -> bool:
        """The researcher confirmed it for everything that is taken."""
        return all(self._review_of(i)[2].get(key)
                   for i in self.parts or [self.session.instrument_index])

    def _log(self, action: dict) -> None:
        progress = self._progress()
        if progress is not None:
            progress.actions.append(action)

    def _has_progress(self) -> bool:
        self._stash_form()
        return any(p.reviewed or p.actions or any(p.checks.values())
                   for p in self.forms_progress.values())

    def review_record(self) -> ReviewRecord:
        """The review of the open document, as it is kept on disk."""
        self._stash_form()
        s = self.session
        forms = {}
        for index, progress in sorted(self.forms_progress.items()):
            if index >= len(s.instruments):
                continue
            form = s.instruments[index]
            forms[index] = FormReview(
                self.fingerprints.get(index, ""), form.title, len(form.questions),
                tuple(sorted(progress.reviewed)),
                {key: True for key, value in progress.checks.items() if value is True},
                tuple(progress.actions))
        return ReviewRecord(self.sha or "", s.filename, self.source_path, self.ocr_language,
                            tuple(self.ocr_manual),
                            self.chosen if self.chosen in forms else None, self.step,
                            self.selected, forms,
                            together=tuple(self.parts) if len(self.parts) > 1 else ())

    def _autosave(self) -> None:
        """Keep the review on this computer after every change."""
        if self.sha and self.session.instruments and not self.busy:
            self.store.save(self.review_record())

    def _changed(self, *, render: bool = True) -> None:
        """The researcher changed something: save it, show it."""
        self.error, self.restored = None, None
        self._autosave()
        if render:
            self.app.render()

    def _restore(self, record: ReviewRecord) -> bool:
        """Replay the researcher's own review of the same bytes. A form whose
        reading differs from the one reviewed is left as read."""
        s = self.session
        restored = []
        for index, form in sorted(record.forms.items()):
            if (index >= len(s.instruments)
                    or not read_the_same(self.original.instruments[index], form)
                    or form.read != len(s.instruments[index].questions)
                    or not self._replay(index, form.actions)):
                self.restore_partial = True
                continue
            self.forms_progress[index] = FormProgress(set(form.reviewed), dict(form.checks),
                                                      list(form.actions))
            restored.append(index)
        # A part that reads differently now is still taken: everything in it
        # is open again.
        parts = [i for i in record.together if i < len(s.instruments)]
        chosen = record.chosen if record.chosen in restored else next(
            (i for i in parts if i in restored), None)
        if chosen is None:
            return False
        self.chosen = s.instrument_index = chosen
        self._take(parts or [chosen])
        progress = self.forms_progress[chosen]
        s.reviewed, s.checks = set(progress.reviewed), {**fresh_checks(), **progress.checks}
        count = len(s.instrument.questions)
        if (chosen == record.chosen and record.selected is not None
                and 0 <= record.selected < count):
            self.selected = record.selected
            self.page_number = s.place_of(s.instrument_index, record.selected) or self.page_number
        self.step = record.step
        self.list_page = self._page_of(self.selected) if self.selected is not None else 0
        status = self._status()
        self.restored = (status["checked"], status["total"])
        return True

    def _replay(self, index: int, actions) -> bool:
        """Apply recorded actions to form ``index``; all or nothing."""
        s = self.session
        keep, before = s.instrument_index, s.review
        s.instrument_index = index
        try:
            for action in actions:
                if action["do"] == "wording":
                    s.correct_wording(action["index"], action["prompt"])
                elif action["do"] == "scale":
                    s.review_scale(action["scheme"], labels=action["labels"],
                                   codes=action["codes"], reverse_items=action["reverse_items"],
                                   structure=action["structure"], numeric=action["numeric"],
                                   reverse=action["reverse"])
                elif action["do"] == "not_shared":
                    s.not_shared(action["scheme"])
                elif action["do"] == "add":
                    s.add_item(action["number"], action["prompt"], action.get("source_number", ""))
                elif action["do"] == "plain":
                    s.add_plain(action["place"])
                elif action["do"] == "remove":
                    s.remove_item(action["index"])
                elif action["do"] == "drop":
                    s.drop_item(action["index"])
                elif action["do"] == "put_back":
                    s.put_back(action["place"])
            return True
        except Exception:
            s.review = before
            return False
        finally:
            s.instrument_index = keep

    def resume_offers(self, *, include_open: bool = False) -> list[ReviewRecord]:
        """Unfinished reviews whose document is still at its path, unchanged
        (the most recent first)."""
        try:
            records = self.store.resumable()
        except Exception:
            return []
        return [r for r in records if include_open or r.sha256 != self.sha]

    def resume_label(self, record: ReviewRecord) -> str:
        if record.chosen is None:
            return self.app.t("imp.resume_no_form", file=record.filename)
        return self.app.t("imp.resume", file=record.filename, checked=record.checked,
                          total=record.total)

    async def resume_review(self, sha: str):
        """Open a saved review again: its document from its path, then the
        researcher's review of it, at the item last selected."""
        if sha == self.sha and self.session.source is not None:
            self.app.navigate("import")
            return
        record = self.store.load(sha)
        if record is None or not record.path:
            return
        self.app.navigate("import")
        try:
            binary = await asyncio.to_thread(Path(record.path).read_bytes)
        except OSError:
            self._fail(self.app.t("imp.resume_missing", file=record.filename))
            return
        await self.open_bytes(binary, record.filename, path=record.path)
        if source_sha256(binary) != sha:
            self.app.status(self.app.t("imp.resume_changed", file=record.filename), "warning")

    def _confirm(self, title: str, body: str, label: str, action, *, data: str) -> None:
        """Ask before something is discarded; ``action`` may be a coroutine function."""
        import inspect

        ui = self.app.ui

        def cancel(e=None):
            self.app.page.pop_dialog()

        async def go(e=None):
            self.app.page.pop_dialog()
            result = action()
            if inspect.iscoroutine(result):
                await result

        self.app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, title, tk.TYPE_TITLE_S),
            content=ft.Container(wc.text(ui, body, tk.TYPE_BODY), width=520),
            actions=[wc.button(ui, ui.t("common.cancel"), cancel, kind="quiet",
                               data=f"{data}-cancel"),
                     wc.button(ui, label, go, kind="primary", data=f"{data}-confirm")]))

    def _ask_discard(self, e=None):
        name = self.session.filename
        self._confirm(self.app.t("imp.discard_title", file=name), self.app.t("imp.discard_body"),
                      self.app.t("imp.discard_confirm"), self._discard, data="imp-discard")

    def _discard(self):
        """Discard the review of the open document: back to the reading as
        it came, nothing confirmed, the saved session removed."""
        if self.sha:
            self.store.remove(self.sha)
        s = self.session
        if self.original is not None:
            s.review = self.original
        s.instrument_index, s.checks, s.reviewed = 0, fresh_checks(), set()
        self.chosen = 0 if len(s.instruments) == 1 else None
        self._take([] if self.chosen is None else [0])      # and counts the items again
        self.forms_progress = {}
        self.step, self.filter, self.selected, self.list_page = "source", "all", None, 0
        self.scale_edits, self.scale_errors, self._typed = {}, {}, {}
        self.adding, self.restored, self.restore_partial = None, None, False
        self.app.status(self.app.t("imp.discarded", file=s.filename), "info")
        self.app.render()

    def _ask_discard_saved(self, sha: str, name: str):
        self._confirm(self.app.t("imp.discard_title", file=name), self.app.t("imp.discard_body"),
                      self.app.t("imp.discard_confirm"),
                      lambda: self._discard_saved(sha, name), data="imp-discard")

    def _discard_saved(self, sha: str, name: str):
        if sha == self.sha:
            self._discard()
            return
        self.store.remove(sha)
        self.app.status(self.app.t("imp.discarded", file=name), "info")
        self.app.render()

    def _resume_cards(self) -> list[ft.Control]:
        """Unfinished reviews on the empty import page (after a restart)."""
        ui = self.app.ui
        offers = self.resume_offers()
        if not offers:
            return []
        rows: list[ft.Control] = []
        shown, rest = wc.first_of(ui, offers, 8, key="imp-resume-rest", opened=self.opened, render=self.app.render)
        for number, record in enumerate(shown):
            rows.append(ft.Row([
                wc.button(ui, self.resume_label(record), wc.handler(self.resume_review,
                                                                     record.sha256),
                          kind="primary" if number == 0 else "secondary", icon=ft.Icons.HISTORY,
                          tooltip=record.path, data=f"imp-resume-{number}"),
                wc.button(ui, ui.t("imp.resume_discard"),
                          wc.handler(self._ask_discard_saved, record.sha256, record.filename),
                          kind="quiet", icon=ft.Icons.DELETE_OUTLINE,
                          data=f"imp-resume-discard-{number}"),
            ], wrap=True, spacing=tk.SPACE_2))
        rows += [*rest, wc.caption(ui, ui.t("imp.resume_note"))]
        return [wc.card(ui, rows, title=ui.t("imp.resume_title"), padding=tk.SPACE_4,
                        data="imp-resume")]

    # ------------------------------------------------------------- build
    SIDE_BY_SIDE = 900           # from here the source stands beside the items

    @property
    def fills(self) -> bool:
        """A document under review fills the window: the source and what was
        read from it scroll side by side, and the step, what is still open and
        the main action stay in sight (docs D45). A small window scrolls as a
        whole, with the source below."""
        return (self.session.source is not None and not self.app.low
                and self.app.content_width >= self.SIDE_BY_SIDE)

    def build(self) -> ft.Control:
        self.scroll_area = None
        return self._workspace() if self.fills else self._page_view()

    def _toolbar(self) -> ft.Control:
        """One row over the work: which document this is, and what can be done
        with the whole of it."""
        app, ui, s = self.app, self.app.ui, self.session
        bar = [wc.icon_button(ui, ft.Icons.ARROW_BACK, ui.t("nav.questionnaires"),
                              lambda e: app.navigate("questionnaires"), data="imp-leave"),
               ft.Container(wc.text(ui, f"{ui.t('imp.title')} · {s.filename}", tk.TYPE_TITLE_S,
                                    max_lines=1), expand=True)]
        if app.content_width >= 1000 and (link := workspace_handbook.link(app)):
            bar.append(link)
        if s.instrument is not None and self._has_progress():
            bar.append(wc.icon_button(ui, ft.Icons.DELETE_OUTLINE, ui.t("imp.discard"),
                                      self._ask_discard, data="imp-discard"))
        bar.append(wc.button(ui, ui.t("imp.choose"), action=app.open_document_action,
                             icon=ft.Icons.UPLOAD_FILE, disabled=self.busy, dense=True,
                             data="imp-choose"))
        return ft.Row(bar, spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                      data="imp-toolbar")

    def _workspace(self) -> ft.Control:
        app, ui, s = self.app, self.app.ui, self.session
        if self._locked(self.step):
            self.step = "source"
        body: list[ft.Control] = [self._toolbar()]
        if s.instrument is not None:
            body.append(self._stepper())
        if (status := self._status_line(slim=True)) is not None:
            body.append(status)
        head, content = self._items() if self.step == "items" else (None, {
            "source": self._step_source, "scale": self._step_scale,
            "confirm": self._step_confirm}[self.step]())
        self.scroll_area = ft.Column([content], scroll=ft.ScrollMode.AUTO, expand=True,
                                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                                     key=f"imp-area-{self.step}")
        width = int(app.content_width * app.panes.get("import", SOURCE_SHARE))
        body.append(ft.Row([
            ft.Container(self._source_beside(width - 2 * tk.SPACE_3 - 2), width=width,
                         bgcolor=ui.p.surface, border=ft.Border.all(1, ui.p.border),
                         border_radius=ui.radius("card"), padding=tk.SPACE_3, data="imp-source"),
            app.panes.edge("import", width, app.content_width),
            ft.Column([*([head] if head else []), self.scroll_area], spacing=tk.SPACE_2,
                      expand=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)],
            expand=True, spacing=0, vertical_alignment=ft.CrossAxisAlignment.STRETCH))
        return ft.Column(body, spacing=tk.SPACE_2, expand=True,
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH, data="imp-workspace")

    def _page_view(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        header = wc.page_header(ui, ui.t("imp.title"), ui.t("imp.subtitle"),
                                badge=workspace_handbook.link(app), actions=[
            wc.button(ui, ui.t("imp.choose"), action=app.open_document_action, kind="primary",
                      icon=ft.Icons.UPLOAD_FILE, disabled=self.busy, data="imp-choose"),
            wc.button(ui, ui.t("nav.questionnaires"), lambda e: app.navigate("questionnaires"),
                      kind="quiet", icon=ft.Icons.ARROW_BACK),
        ])
        # A document under review: its work begins at the top (docs D53).
        reviewed = self.session.instrument is not None and not self.busy
        body: list[ft.Control] = [self._toolbar() if reviewed else header]
        if reviewed:
            if self._locked(self.step):
                self.step = "source"
            body.append(self._stepper())
        status = self._status_line(slim=reviewed)
        if status is not None:
            body.append(status)
        if self.session.source is None:
            if not self.busy:
                body += self._resume_cards()
                body.append(wc.empty_state(ui, ft.Icons.DOCUMENT_SCANNER_OUTLINED,
                                           ui.t("imp.empty.title"), ui.t("imp.empty.body"),
                                           actions=[wc.button(ui, ui.t("imp.choose"),
                                                              action=app.open_document_action,
                                                              kind="primary")],
                                           data="imp-empty"))
            return app.constrained(ft.Column(body, spacing=tk.SPACE_4))
        steps = {"source": self._step_source, "scale": self._step_scale,
                 "items": self._step_items, "confirm": self._step_confirm}
        body += [steps[self.step](), self._source_pane()]
        return app.constrained(ft.Column(body, spacing=tk.SPACE_4,
                                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                               wide=True)

    # ------------------------------------------------- processing status
    def _unread_pages(self) -> tuple[list[int], str | None]:
        """Image pages whose questions are not read, and why: None (the
        researcher has not chosen the OCR language yet) or the fact key."""
        if self.scan:
            return list(self.scan), None
        if self.session.instrument is not None:
            return [], None
        for key, values in self.session.facts:
            if key in ("ocr_cancelled", "ocr_unavailable", "ocr_failed", "ocr_nothing"):
                return list(values.get("pages") or ()), key
        return [], None

    def processing_state(self) -> tuple[str, str, list, str, list] | None:
        """The ONE status of the import: (state, title, [(data, line)], tone,
        actions). States: loaded, recognizing, scan, found, review, ready,
        error (spec §10 "Ошибки"); None while no document is open."""
        app, ui, s = self.app, self.app.ui, self.session
        t = ui.t
        if self.busy:
            cancel = [wc.button(ui, t("imp.cancel_ocr"), self.cancel_reading, kind="quiet",
                                icon=ft.Icons.CANCEL_OUTLINED, data="imp-cancel")]
            if self.reading == "ocr":
                line = self.progress or t("imp.ocr_starting", ocr=ocr_language_name(
                    ui.language, self.reading_language) or "…")
                return ("recognizing", t("imp.state.recognizing"), [("imp-progress", line)],
                        "info", cancel)
            line = self.progress or t("imp.reading_name", name=self.reading_name)
            return "loaded", t("imp.state.loaded"), [("imp-progress", line)], "info", cancel
        choose_other = wc.button(ui, t("imp.choose_other"), action=app.open_document_action,
                                 kind="secondary", icon=ft.Icons.UPLOAD_FILE,
                                 data="imp-choose-other")
        if self.error:
            lines = [("imp-status-detail", self.error)]
            if s.instruments:
                total = sum(len(x.questions) for x in s.instruments)
                lines.append(("imp-status-kept", t("imp.state.kept", name=s.filename,
                                                   total=total)))
            return "error", t("imp.state.error"), lines, "danger", [choose_other]
        if s.source is None:
            return None
        if s.instrument is None:
            pages, reason = self._unread_pages()
            if not pages:
                return ("error", t("imp.state.none"),
                        [("imp-status-detail", t("imp.none_found", name=s.filename)),
                         ("imp-status-next", t("imp.next.none"))], "warning", [choose_other])
            where = pages_text(ui.language, pages)
            where = where[:1].upper() + where[1:]
            available = (self._ocr_runtime or (True, ()))[0] and reason != "ocr_unavailable"
            if reason == "ocr_failed":
                detail = next((v.get("detail", "") for k, v in s.facts if k == reason), "")
                line = t("imp.scan.failed", pages=where, detail=detail)
            elif reason in ("ocr_cancelled", "ocr_nothing"):
                line = t(f"imp.scan.{reason[4:]}", pages=where)
            elif not available:
                line = t("imp.scan.unavailable", pages=where)
            else:
                line = t("imp.scan.detail", pages=where)
            if available:
                actions = [self._ocr_dropdown(),
                           wc.button(ui, t("imp.ocr_run"), self._read_with_ocr, kind="primary",
                                     icon=ft.Icons.DOCUMENT_SCANNER_OUTLINED, data="imp-ocr-run")]
            else:
                actions = [wc.button(ui, t("nav.settings"), lambda e: app.navigate("settings"),
                                     kind="secondary", icon=ft.Icons.SETTINGS_OUTLINED,
                                     data="imp-open-settings"), choose_other]
            return ("scan", t("imp.state.scan"), [("imp-status-detail", line)],
                    "info" if available else "warning", actions)
        lines: list[tuple[str, str]] = []
        if self.chosen is None:
            sizes = ", ".join(str(len(x.questions)) for x in s.instruments)
            lines += [("imp-status-detail", t("imp.state.found_detail", items=sum(
                len(x.questions) for x in s.instruments), forms=len(s.instruments), sizes=sizes)),
                      ("imp-status-next", t("imp.state.choose"))]
            state, title, tone = "found", t("imp.state.found"), "info"
        else:
            status, keys = self._status(), self._blockers()
            form = self._name()
            if keys:
                lines += [("imp-status-detail", t("imp.state.review_detail", form=form,
                                                  total=status["total"],
                                                  attention=status["attention"],
                                                  checked=status["checked"])),
                          ("imp-status-next", t("imp.state.next", step=self.blocker_text(*keys[0])))]
                state, title, tone = "review", t("imp.state.review"), "warning"
            else:
                lines.append(("imp-status-detail", t("imp.state.ready_detail", form=form,
                                                     total=status["total"])))
                state, title, tone = "ready", t("imp.state.ready"), "success"
        if s.ocr_pages_used:
            # A successful OCR stays visible as a fact (with its language).
            lines.append(("imp-status-ocr", t(
                "imp.state.ocr_used", pages=pages_text(ui.language, s.ocr_pages_used),
                ocr=ocr_language_name(ui.language, self.ocr_language) or "—")))
        if self.restored:
            lines.append(("imp-status-restored", t("imp.state.restored", checked=self.restored[0],
                                                   total=self.restored[1])))
        if self.restore_partial:
            lines.append(("imp-status-partial", t("imp.state.restore_partial")))
        actions = []
        if self._has_progress():
            actions.append(wc.button(ui, t("imp.discard"), self._ask_discard, kind="quiet",
                                     icon=ft.Icons.DELETE_OUTLINE, data="imp-discard"))
        return state, title, lines, tone, actions

    def _status_line(self, *, slim: bool = False) -> ft.Control | None:
        """One status line for reading, OCR, review and errors; announced to
        screen readers when it changes. ``slim``: a review says it in one or
        two rows, above the work."""
        ui = self.app.ui
        found = self.processing_state()
        if found is None:
            return None
        state, title, lines, tone, actions = found
        if slim and state in ("review", "ready"):
            # The footer says what is next and the counts, always in sight;
            # here stands only what it does not say (docs D53).
            lines = [line for line in lines if line[0] not in ("imp-status-detail", "imp-status-next")]
            if not lines:
                return None
            tone = "warning" if self.restore_partial else "info"
            texts = [wc.text(ui, line, tk.TYPE_BODY, selectable=True, data=data) for data, line in lines]
            bg, fg, icon = wc.TONES[tone]
            return ft.Container(
                ft.Row([ft.Icon(icon, color=getattr(ui.p, fg), size=20),
                        ft.Column(texts, spacing=2, expand=True)], spacing=tk.SPACE_3),
                bgcolor=getattr(ui.p, bg), border_radius=ui.radius("card"),
                padding=ft.Padding.symmetric(horizontal=tk.SPACE_3, vertical=tk.SPACE_1),
                data="imp-status-more", key="imp-status-more")
        bg, fg, icon = wc.TONES[tone]
        leading = (self._reading_indicator() if self.busy
                   else ft.Icon(icon, color=getattr(ui.p, fg), size=20))
        name = wc.text(ui, title, tk.TYPE_LABEL, weight=ft.FontWeight.W_600,
                       data="imp-status-title")
        texts = [wc.text(ui, line, tk.TYPE_BODY, selectable=True, data=data)
                 for data, line in lines]
        slim = slim and state in ("found", "review", "ready")
        if slim:
            rows = [ft.Row(row, wrap=True, spacing=tk.SPACE_4, run_spacing=0)
                    for row in ([name, *texts[:1]], texts[1:]) if row]
        else:
            rows = [name, *texts]
        column: list[ft.Control] = [ft.Row([leading, ft.Column(rows, spacing=2, expand=True),
                                            *(actions if slim else [])],
                                           spacing=tk.SPACE_3,
                                           vertical_alignment=ft.CrossAxisAlignment.CENTER if slim
                                           else ft.CrossAxisAlignment.START)]
        if actions and not slim:
            column.append(ft.Container(ft.Row(actions, wrap=True, spacing=tk.SPACE_2,
                                              vertical_alignment=ft.CrossAxisAlignment.CENTER),
                                       padding=ft.Padding.only(left=20 + tk.SPACE_3)))
        return ft.Semantics(live_region=True, content=ft.Container(
            ft.Column(column, spacing=tk.SPACE_2), bgcolor=getattr(ui.p, bg),
            border_radius=ui.radius("card"), padding=ft.Padding.symmetric(
                horizontal=tk.SPACE_3 if slim else tk.SPACE_4,
                vertical=tk.SPACE_1 if slim else tk.SPACE_3),
            data="imp-status", key="imp-status"))

    def _reading_indicator(self) -> ft.Control:
        """How far a reading is, without an endless animation.

        An indeterminate ring is redrawn on every frame. In the Windows GUI
        journey (run 43421786722, no graphics card) the program used about 3.4
        of the runner's 4 processor cores during a 50 s OCR reading, while
        Tesseract got about 4.5 s of processor time per page. A determinate
        ring changes only when a page is done; the text beside it names the
        page."""
        ui = self.app.ui
        if self.progress_done is None:
            return ft.Icon(ft.Icons.HOURGLASS_TOP, color=ui.p.text_secondary, size=20,
                           data="imp-reading-icon")
        done, total = self.progress_done
        return ft.ProgressRing(value=done / max(total, 1), width=20, height=20, stroke_width=3,
                               bgcolor=ui.p.border_strong, data="imp-reading-progress")

    # ------------------------------------------------------------------ OCR
    def _ocr_code(self) -> str:
        """The OCR language for the next reading: the researcher's choice,
        else the one of the interface language (when installed)."""
        installed = (self._ocr_runtime or (True, ()))[1]
        codes = [code for code, _ in ocr_language_options(self.app.ui.language, installed)]
        if self.ocr_choice in codes:
            return self.ocr_choice
        default = DEFAULT_OCR.get(self.app.ui.language, "eng")
        return default if default in codes else (codes[0] if codes else "eng")

    def _ocr_dropdown(self) -> ft.Dropdown:
        ui = self.app.ui
        installed = (self._ocr_runtime or (True, ()))[1]
        return wc.dropdown(ui, ui.t("imp.ocr_language"),
                           ocr_language_options(ui.language, installed), self._ocr_code(),
                           on_select=lambda e: self._set_ocr_choice(e.control.value),
                           width=280, data="imp-ocr-language")

    def _set_ocr_choice(self, code: str):
        # No re-render: the dropdown shows the choice itself.
        self.ocr_choice = code or None

    async def _read_with_ocr(self, e=None):
        """Read the document (its image pages) with local OCR in the chosen language."""
        s = self.session
        if s.source is None or self.busy:
            return
        await self.open_bytes(s.source, s.filename, path=self.source_path,
                              language=self._ocr_code())

    async def _ask_ocr_again(self, e=None):
        if self._has_progress():
            self._confirm(self.app.t("imp.reread_title"),
                          self.app.t("imp.reread_body", file=self.session.filename),
                          self.app.t("imp.reread_confirm"), self._read_again, data="imp-reread")
            return
        await self._read_again()

    async def _read_again(self):
        if self.sha:
            self.store.remove(self.sha)     # the new reading starts a new review
        await self._read_with_ocr()

    async def _ocr_page(self, e=None):
        """Read the page on screen with local OCR (the researcher's choice)."""
        if self._has_progress():
            self._confirm(self.app.t("imp.reread_title"),
                          self.app.t("imp.reread_body", file=self.session.filename),
                          self.app.t("imp.reread_confirm"), self._ocr_this_page,
                          data="imp-reread")
            return
        await self._ocr_this_page()

    async def _ocr_this_page(self):
        s, page, language = self.session, self.page_number, self._ocr_code()
        self.busy, self.error = True, None
        self.reading, self.reading_language = "ocr", language
        self.progress = self.app.t("imp.ocr_progress", page=page, done=1, total=1)
        self.progress_done = (0, 1)
        self.app.render()
        try:
            await asyncio.to_thread(s.ocr_pages, [page], language)
        except Exception as error:
            self.error = self.app.t("imp.read_failed", name=s.filename,
                                    error=self.words.unread(error))
        else:
            self._adopt(s, sha=self.sha, path=self.source_path, language=language,
                        manual=(page,))
            self.page_number = page
        finally:
            self.busy, self.progress = False, None
        if self.error:
            self.app.status(self.error, "danger")
        else:
            self._autosave()
            self.app.status(self.app.t("imp.ocr_done", pages=pages_text(
                self.app.ui.language, [page])), "success")
        self.app.render()

    # ---------------------------------------------------------- wizard
    def _locked(self, step: str) -> bool:
        """Steps after the first wait for a form chosen by the researcher."""
        return step != "source" and (self.session.instrument is None or self.chosen is None)

    def _name(self) -> str:
        """What the draft will be called: the form, or the document whose
        parts are taken together."""
        if len(self.parts) < 2:
            return self._title(self.session.instrument)
        return self.session.review.title or Path(self.session.filename).stem

    def _blockers(self) -> list[tuple[str, dict]]:
        """What is still open. What concerns one of several parts names it."""
        s = self.session
        if s.instrument is not None and self.chosen is None:
            return [("choose_form", {})]
        if len(self.parts) < 2:
            return s.blocker_keys()
        from joined_parts import too_many

        problem = too_many([len(s.instruments[i].questions) for i in self.parts])
        return [*([problem] if problem else []),
                *((key, {**values, "part": i}) for i in self.parts
                  for key, values in open_points(*self._review_of(i)) if key not in CONFIRMATIONS),
                *((key, {}) for key in CONFIRMATIONS if not self._confirmed(key))]

    def _status_of(self, index: int) -> dict:
        """What is still open in one form."""
        from added_items import missing_numbers

        form, reviewed, checks = self._review_of(index)
        keys = dict(open_points(form, reviewed, checks))
        counts = self._counts_of(index)
        # Neither added, nor confirmed to be missing in the source as well.
        missing = counts.missing
        return {
            "scale": "scale" not in keys, "schemes": len(form.schemes),
            "confirmed": sum(1 for x in form.schemes if x.structure_confirmed),
            "clear": "unreviewed" not in keys and not missing, "missing": missing,
            # No open note is no sign that somebody has looked: that takes the
            # researcher's word, for each item or for all of them (docs D53).
            "items": "unreviewed" not in keys and not missing and (
                counts.compared == counts.taken or bool(checks.get("items"))),
            "attention": counts.to_check, "total": counts.taken, "checked": counts.compared,
        }

    def _counts_of(self, index: int) -> ItemCounts:
        """What became of the items of one form (docs D53)."""
        form, reviewed, checks = self._review_of(index)
        return counts_of(form, reviewed, checks, {i for i, _ in flags_of(form)},
                         len(self.session.plain_left(index)))

    def _counts(self) -> ItemCounts:
        """The same for everything that is taken."""
        return sum(map(self._counts_of, self.parts), ItemCounts())

    def _status(self) -> dict:
        """What is still open in each step (counts for the stepper and footer),
        in everything that is taken."""
        s, chosen = self.session, self.chosen is not None
        places = self.parts or ([s.instrument_index] if s.instrument is not None else [])
        each = [self._status_of(i) for i in places]
        checks = sum(1 for key in CONFIRMATIONS if each and self._confirmed(key))
        return {
            **{name: sum(status[name] for status in each) for name in (
                "schemes", "confirmed", "missing", "attention", "total", "checked")},
            "source": s.instrument is not None and chosen,
            "scale": chosen and all(status["scale"] for status in each),
            "items": chosen and all(status["items"] for status in each),
            "confirm": chosen and checks == len(CONFIRMATIONS), "checks": checks,
            "ready": not self._blockers(),
        }

    def _step_label(self, key: str, status: dict) -> str:
        ui, s = self.app.ui, self.session
        number = self.STEPS.index(key) + 1
        title = ui.t(f"imp.step.{key}")
        if key == "source":
            forms = len(s.instruments)
            if forms > 1 and self.chosen is None:
                detail = ui.t("imp.status.forms", count=forms)
            elif len(self.parts) > 1:
                detail = (ui.t("imp.status.parts", count=len(self.parts)) + " · "
                          + count_text(ui.language, status["total"], "questions"))
            elif forms > 1:
                detail = (ui.t("imp.status.form_of", number=self.chosen + 1, total=forms) + " · "
                          + count_text(ui.language, status["total"], "questions"))
            else:
                detail = count_text(ui.language, status["total"], "questions")
        elif key == "scale":
            detail = (ui.t("imp.status.scales", done=status["confirmed"], total=status["schemes"])
                      if status["schemes"] else ui.t("imp.status.no_scales"))
        elif key == "items":
            detail = " · ".join([
                *([ui.t("imp.status.missing", count=status["missing"])] if status["missing"] else []),
                *([ui.t("imp.status.attention", count=status["attention"])]
                  if status["attention"] else [])]) or ui.t(
                      "imp.status.compared", done=status["checked"], total=status["total"])
        else:
            detail = ui.t("imp.status.confirmations", done=status["checks"], total=3)
        return f"{number}. {title} · {detail}"

    def _step_name(self, key: str, status: dict) -> str:
        """The name of a step in a word, and how far it is: four of them stand
        in one row (docs D53). The whole sentence is its tooltip."""
        ui = self.app.ui
        if key == "source":
            forms = len(self.session.instruments)
            detail = (ui.t("imp.status.forms", count=forms) if self.chosen is None else
                      ui.t("imp.status.parts", count=len(self.parts)) if len(self.parts) > 1 else
                      ui.t("imp.status.form_of", number=self.chosen + 1, total=forms) if forms > 1
                      else count_text(ui.language, status["total"], "questions"))
        elif key == "scale":
            detail = (f"{status['confirmed']}/{status['schemes']}" if status["schemes"]
                      else ui.t("imp.steps.no_scale"))
        elif key == "items":
            detail = (ui.t("imp.status.missing", count=status["missing"]) if status["missing"]
                      else f"{status['checked']}/{status['total']}")
        else:
            detail = f"{status['checks']}/{len(CONFIRMATIONS)}"
        return f"{self.STEPS.index(key) + 1}. {ui.t(f'imp.steps.{key}')} · {detail}"

    def _step_mark(self, key: str, status: dict) -> tuple[str, str]:
        """What stands before a step: done, something to look at, nothing to
        do, or open."""
        p = self.app.ui.p
        if key == "scale" and not status["schemes"]:
            return ft.Icons.REMOVE_CIRCLE_OUTLINE, p.text_muted
        if status[key]:
            return ft.Icons.CHECK_CIRCLE, p.success
        if key == "items" and (status["attention"] or status["missing"]):
            return ft.Icons.ERROR_OUTLINE, p.warning
        return ft.Icons.RADIO_BUTTON_UNCHECKED, p.text_secondary

    def _say_keys(self, e=None) -> None:
        self.app.status(self.app.t("imp.keys"))
        self.app.render()

    def _stepper(self) -> ft.Control:
        ui = self.app.ui
        status = self._status()
        steps, locked_any = [], False
        for key in self.STEPS:
            full, name = self._step_label(key, status), self._step_name(key, status)
            if self._locked(key):
                # Not a disabled button: UI Automation on Windows would report
                # it as enabled (wc.locked_step, Stage 36.8).
                locked_any = True
                steps.append(wc.locked_step(ui, name, dense=True, data=f"imp-step-{key}"))
                continue
            icon, color = self._step_mark(key, status)
            steps.append(wc.button(
                ui, name, lambda e, k=key: self._go(k), tooltip=full if full != name else None,
                kind="primary" if key == self.step else "secondary",
                icon=ft.Icon(icon, size=18, color=ui.p.on_accent if key == self.step else color),
                dense=True, data=f"imp-step-{key}"))
        row = ft.Row(steps, wrap=True, spacing=tk.SPACE_1, run_spacing=tk.SPACE_1,
                     data="imp-steps")
        if not locked_any:
            return row
        return ft.Column([row, wc.caption(ui, ui.t("imp.choose_form_first"),
                                          data="imp-steps-locked")], spacing=tk.SPACE_1)

    def _go(self, step: str):
        if step in self.STEPS and not self._locked(step):
            forward = self.STEPS.index(step) > self.STEPS.index(self.step)
            if len(self.parts) > 1 and (step == "scale" or step == "items" and forward):
                self._switch(self._part_for(step))
            self.step, self._show_place = step, True
            self._changed()

    def footer(self) -> ft.Control | None:
        """Sticky review actions: always on screen below the page, however
        far the list has been scrolled (Issue #31)."""
        ui, s = self.app.ui, self.session
        if s.source is None or s.instrument is None or self.busy:
            return None
        status = self._status()
        index = self.STEPS.index(self.step)
        keys = self._blockers()
        reason = self.blocker_text(*keys[0]) if keys else None
        if self.chosen is None:
            counts = ui.t("imp.counts_forms", forms=len(s.instruments),
                          total=sum(len(x.questions) for x in s.instruments))
        else:
            counts = ui.t("imp.counts", total=status["total"], attention=status["attention"],
                          checked=status["checked"])
        # Back and Next appear only when they lead somewhere: a disabled button
        # is reported as enabled by UI Automation on Windows (wc.locked_step).
        # The footer caption already says what to do first.
        actions = []
        if index > 0:
            actions.append(wc.button(ui, ui.t("imp.back"), lambda e: self._go(self.STEPS[index - 1]),
                                     kind="quiet", icon=ft.Icons.ARROW_BACK, data="imp-back"))
        if index < len(self.STEPS) - 1 and not self._locked(self.STEPS[index + 1]):
            actions.append(wc.button(ui, ui.t("imp.next"),
                                     lambda e: self._go(self.STEPS[index + 1]),
                                     kind="secondary", icon=ft.Icons.ARROW_FORWARD,
                                     data="imp-next"))
        actions.append(wc.button(ui, ui.t("imp.create_draft"), self._create_draft,
                                 kind="primary", icon=ft.Icons.CHECK,
                                 disabled=bool(keys), tooltip=reason, data="imp-create-draft"))
        # The steps say where this is; here stands what is next, and the counts.
        state, title, lines, tone, _ = self.processing_state()
        following = dict(lines).get("imp-status-next", "")
        _, color, icon = wc.TONES[tone]
        first = wc.text(ui, following or title, tk.TYPE_LABEL, weight=ft.FontWeight.W_600, max_lines=1,
                        data="imp-status-next" if following else "imp-status-title")
        said = ft.Semantics(live_region=True, content=ft.Container(ft.Row([
            ft.Icon(icon, color=getattr(ui.p, color), size=22, tooltip=title),
            ft.Column([ft.Container(first, tooltip=following or None),
                       wc.caption(ui, counts, data="imp-counts" if self.fills else None, max_lines=1)],
                      spacing=2, expand=True)],
            spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            data="imp-status", key="imp-status"))
        if self.app.content_width < 860:        # a small window: the words above the buttons
            content = ft.Column([said, ft.Row(actions, spacing=tk.SPACE_2, wrap=True)],
                                spacing=tk.SPACE_1)
        else:
            said.expand = True
            content = ft.Row([said, *actions], spacing=tk.SPACE_2,
                             vertical_alignment=ft.CrossAxisAlignment.CENTER)
        return ft.Container(
            content, bgcolor=ui.p.surface, border=ft.Border(top=ft.BorderSide(1, ui.p.border)),
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_3, vertical=tk.SPACE_1 + 2),
            data="imp-footer")

    def blocker_text(self, key: str, values: dict) -> str:
        text = self.app.t(f"impblock.{key}", **{n: v for n, v in values.items() if n != "part"})
        if "part" not in values:
            return text
        return f"{self._title(self.session.instruments[values['part']])}: {text}"

    def fact_text(self, key: str, values: dict) -> str:
        values = dict(values)
        if "pages" in values:
            values["pages"] = pages_text(self.app.ui.language, values["pages"])
        if "detail" in values:                  # in brackets, before a full stop
            values["detail"] = self.words.reason(values["detail"])[:300].rstrip(". ")
        if "reason" in values:
            values["reason"] = self.words.reason(values["reason"])
        text = self.app.t(f"impnote.{key}", **values)
        return text[:1].upper() + text[1:]

    # ------------------------------------------------------------ source
    def _pictures(self) -> dict:
        """The pages drawn so far. The picture of a Word document says in the
        language of the interface that it is not the page itself."""
        if self._drawn_in != self.app.ui.language:
            if not self.session.filename.lower().endswith(".pdf"):
                self._page_cache.clear()
            self._drawn_in = self.app.ui.language
        return self._page_cache

    def _source_png(self) -> bytes | None:
        """The page of the source on screen."""
        s, pictures = self.session, self._pictures()
        self.page_number = max(1, min(self.page_number, max(1, s.page_count)))
        key = (self.page_number, 0)
        if key not in pictures:
            try:
                pictures[key] = s.render_page(self.page_number, words=self.words)
            except Exception:
                pictures[key] = None
        return pictures[key]

    def _places(self) -> list[tuple[float, float, float, float]]:
        """Where the selected item stands on the page that is shown: the
        regions it was read from, as shares of the page's width and height."""
        spatial = getattr(self.session.review, "spatial", None)
        if self.step == "items" and self.adding is not None:
            page, box = self._source_place()
            return [box] if box and page == self.page_number else []
        if self.step != "items" or self.selected is None or spatial is None:
            return []
        from ocr_layout import question_ref

        return [region.box for region in spatial.regions(
            question_ref(self.session.instrument_index, self.selected))
            if region.page == self.page_number]

    def _source_beside(self, width: int) -> ft.Control:
        """The source beside the review, with its own scrolling. The place of
        the selected item is marked, and the page is scrolled to it."""
        ui, png = self.app.ui, self._source_png()
        tools, ocr = self._source_tools(png), self._ocr_row()
        shown = bool(self.session.ocr_pages_used) if self.ocr_shown is None else self.ocr_shown
        tools.controls[4:4] = [wc.icon_button(
            ui, ft.Icons.WIDTH_NORMAL if self._source_is_large() else ft.Icons.WIDTH_WIDE,
            ui.t("imp.source_smaller" if self._source_is_large() else "imp.source_larger"),
            self._resize_source, data="imp-source-size"),
            *([wc.icon_button(ui, ft.Icons.DOCUMENT_SCANNER_OUTLINED, ui.t("imp.ocr_tools"),
                              lambda e: self._show_ocr(not shown), selected=shown,
                              data="imp-ocr-tools")] if ocr else [])]
        if png:
            across, down = struct.unpack(">II", png[16:24])       # the size in the PNG's header
            height = round(width * down / max(across, 1))
            places = self._places()
            page = ft.Stack([ft.Image(src=png, width=width, height=height, fit=ft.BoxFit.FILL,
                                      semantics_label=self.session.filename)] + [
                ft.Container(left=left * width - 4, top=top * height - 4,
                             width=(right - left) * width + 8, height=(bottom - top) * height + 8,
                             border=ft.Border.all(2, "#1D4ED8"), border_radius=4,
                             bgcolor=ft.Colors.with_opacity(0.10, "#1D4ED8"),
                             data="imp-source-mark")
                for left, top, right, bottom in places], width=width, height=height)
            if self._show_place and places:
                self._scroll_source(max(0, places[0][1] * height - 90))
        else:
            page = wc.caption(ui, ui.t("common.not_available"))
        self._show_place = False
        self._source_area = ft.Column(
            [ft.Container(page, bgcolor="#FFFFFF", data="imp-source-image"),
             *self._classic_importer()], scroll=ft.ScrollMode.AUTO, expand=True,
            spacing=tk.SPACE_3, key="imp-source-area")
        if self._source_top:
            self._source_top = False
            self._scroll_source(0)
        return ft.Column([tools, *(ocr if shown else []), self._source_area], spacing=tk.SPACE_1,
                         expand=True)

    def _show_ocr(self, shown: bool) -> None:
        self.ocr_shown = shown
        self.app.render()

    def _scroll_source(self, offset: float) -> None:
        """Asked for while the page is built: it runs once that is on screen."""
        async def go(self=self):
            with contextlib.suppress(Exception):
                await self._source_area.scroll_to(offset=offset, duration=0)

        with contextlib.suppress(Exception):
            self.app.page.run_task(go)

    def _source_is_large(self) -> bool:
        return self.app.panes.get("import", SOURCE_SHARE) > (SOURCE_SHARE + SOURCE_LARGE) / 2

    def _resize_source(self, e=None) -> None:
        self.app.panes.set("import", None if self._source_is_large() else SOURCE_LARGE)
        self._show_place = True
        self.app.render()

    def _where(self, part: int, index: int) -> str:
        """Where an item stands: its page; in a long Word document, which has
        no pages, the part of its text."""
        s, t = self.session, self.app.ui.t
        if not s.is_word:
            return t("handbook.page_ref", page=s.instruments[part].questions[index].page)
        return t("imp.word_ref", part=s.place_of(part, index)) if s.page_count > 1 else ""

    def _stated(self, answers) -> str:
        """Where the document states the answers of a scale."""
        t, evidence = self.app.ui.t, evidence_text(self.app.ui.language, answers.evidence)
        return t("imp.form.evidence_word", evidence=evidence) if self.session.is_word else \
            t("imp.form.evidence", evidence=evidence, page=answers.page)

    def _source_tools(self, png) -> ft.Row:
        """The page of the source, and how it was read."""
        ui, s = self.app.ui, self.session
        count = max(1, s.page_count)
        evidence = s.evidence_source
        chips = []
        if evidence == "pdf_text_layer":
            chips.append(wc.chip(ui, ui.t("imp.text_layer_short"), "info",
                                 icon=ft.Icons.TEXT_FIELDS, tooltip=ui.t("imp.text_layer")))
        elif evidence == "tesseract_tsv":
            chips.append(wc.chip(ui, "OCR", "warning", icon=ft.Icons.DOCUMENT_SCANNER_OUTLINED))
        elif evidence == "word_structure":
            chips.append(wc.chip(ui, ui.t("imp.word_short"), "info", icon=ft.Icons.TEXT_FIELDS,
                                 tooltip=ui.t("imp.word_tip"), data="imp-word"))
        return ft.Row([
                wc.icon_button(ui, ft.Icons.CHEVRON_LEFT, ui.t("imp.prev_page"),
                               lambda e: self._page(-1), disabled=self.page_number <= 1),
                wc.text(ui, ui.t("imp.word_part" if s.is_word else "imp.page",
                                 page=self.page_number, count=count), tk.TYPE_LABEL, data="imp-page"),
                wc.icon_button(ui, ft.Icons.CHEVRON_RIGHT, ui.t("imp.next_page"),
                               lambda e: self._page(1), disabled=self.page_number >= count),
                wc.icon_button(ui, ft.Icons.OPEN_IN_FULL, ui.t("imp.enlarge"),
                               self.enlarge_page, disabled=png is None, data="imp-enlarge"),
                *chips,
            ], wrap=True, spacing=tk.SPACE_1, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _source_pane(self) -> ft.Control:
        """The source below the review, in a small window."""
        ui, s, png = self.app.ui, self.session, self._source_png()
        return wc.card(ui, [
            self._source_tools(png),
            ft.Container(
                ft.Image(src=png, fit=ft.BoxFit.CONTAIN, semantics_label=s.filename)
                if png else wc.caption(ui, ui.t("common.not_available")),
                bgcolor="#FFFFFF", border=ft.Border.all(1, ui.p.border),
                border_radius=ui.radius("card"), padding=tk.SPACE_1, data="imp-source-image"),
            *self._ocr_row(), *self._classic_importer()],
            title=f"{ui.t('imp.source')} · {s.filename}", padding=tk.SPACE_4, data="imp-source")

    def _ocr_row(self) -> list[ft.Control]:
        """OCR for this document; while it waits for its first OCR the status
        line above offers it instead."""
        ui, s = self.app.ui, self.session
        if Path(s.filename).suffix.lower() != ".pdf" or self._unread_pages()[0]:
            return []
        ocr = [self._ocr_dropdown(),
               wc.button(ui, ui.t("imp.ocr_page"), self._ocr_page,
                         icon=ft.Icons.DOCUMENT_SCANNER_OUTLINED, disabled=self.busy,
                         data="imp-ocr")]
        if s.ocr_pages_used and not self.ocr_manual:
            ocr.append(wc.button(ui, ui.t("imp.ocr_again"), self._ask_ocr_again,
                                 kind="quiet", icon=ft.Icons.REFRESH, disabled=self.busy,
                                 data="imp-ocr-run"))
        return [ft.Row(ocr, wrap=True, spacing=tk.SPACE_2,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER)]

    def _classic_importer(self) -> list[ft.Control]:
        if self.app.bridge.open_classic is None:
            return []
        return [wc.button(self.app.ui, self.app.t("imp.advanced"),
                          lambda e: self.app.bridge.open_classic("survey"),
                          kind="quiet", icon=ft.Icons.OPEN_IN_NEW)]

    def _page(self, step: int):
        self.page_number += step
        self._source_top = True
        self.app.render()

    # --------------------------------------------------- enlarged viewer
    ZOOMS = {"fit": 1.0, "150": 1.5, "200": 2.0}

    def _page_image(self, zoom: str) -> bytes | None:
        key = (self.page_number, 0) if zoom == "fit" else (self.page_number, 0, zoom)
        pictures = self._pictures()
        if key not in pictures:
            try:
                pictures[key] = self.session.render_page(
                    self.page_number, zoom=self.ZOOMS[zoom], words=self.words)
            except Exception:
                pictures[key] = None
        return pictures[key]

    def enlarge_page(self, e=None):
        """The source page in a large view with page turning and zoom, to
        compare small print with the draft (nothing is changed here)."""
        self.app.page.show_dialog(self._viewer_dialog())

    def _viewer_dialog(self) -> ft.AlertDialog:
        ui, s = self.app.ui, self.session
        count = max(1, s.page_count)
        width = int(min(1200, max(480, int(getattr(self.app.page, "width", None) or 1280) - 160)))
        height = int(min(900, max(360, int(getattr(self.app.page, "height", None) or 900) - 240)))
        png = self._page_image(self.zoom)
        factor = self.ZOOMS[self.zoom]
        if png is None:
            view: ft.Control = wc.caption(ui, ui.t("common.not_available"))
        elif self.zoom == "fit":
            view = ft.Image(src=png, fit=ft.BoxFit.CONTAIN, width=width - 32, height=height - 16,
                            semantics_label=s.filename, data="imp-viewer-image")
        else:
            # Wider than the dialog: scroll sideways and down to any part.
            view = ft.Column([ft.Row([ft.Image(
                src=png, fit=ft.BoxFit.FIT_WIDTH, width=int((width - 32) * factor),
                semantics_label=s.filename, data="imp-viewer-image")],
                scroll=ft.ScrollMode.AUTO)], scroll=ft.ScrollMode.AUTO, height=height - 16)
        controls = ft.Row([
            wc.icon_button(ui, ft.Icons.CHEVRON_LEFT, ui.t("imp.prev_page"),
                           lambda e: self._viewer_page(-1), disabled=self.page_number <= 1,
                           data="imp-viewer-prev"),
            wc.text(ui, ui.t("imp.page", page=self.page_number, count=count), tk.TYPE_LABEL,
                    data="imp-viewer-page"),
            wc.icon_button(ui, ft.Icons.CHEVRON_RIGHT, ui.t("imp.next_page"),
                           lambda e: self._viewer_page(1), disabled=self.page_number >= count,
                           data="imp-viewer-next"),
            ft.Container(expand=True),
            wc.segmented(ui, [("fit", ui.t("imp.zoom_fit")), ("150", "150 %"), ("200", "200 %")],
                         self.zoom, self._set_zoom, compact=True, data="imp-zoom"),
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER)
        return ft.AlertDialog(
            title=wc.heading(ui, f"{ui.t('imp.source')} · {s.filename}", tk.TYPE_TITLE_S),
            content=ft.Container(ft.Column([controls, ft.Container(
                view, bgcolor="#FFFFFF", border=ft.Border.all(1, ui.p.border),
                border_radius=ui.radius("card"), padding=tk.SPACE_1)], spacing=tk.SPACE_3),
                width=width, data="imp-viewer"),
            actions=[wc.button(ui, ui.t("common.close"), self._close_viewer,
                               data="imp-viewer-close")],
        )

    def _refresh_viewer(self):
        self.app.page.pop_dialog()
        self.app.page.show_dialog(self._viewer_dialog())
        self.app.render()          # the source pane follows the page shown

    def _viewer_page(self, step: int):
        count = max(1, self.session.page_count)
        self.page_number = max(1, min(count, self.page_number + step))
        self._refresh_viewer()

    def _set_zoom(self, zoom: str):
        if zoom in self.ZOOMS:
            self.zoom = zoom
            self._refresh_viewer()

    def _close_viewer(self, e=None):
        self.app.page.pop_dialog()

    # ------------------------------------------------------------ steps
    def _step_source(self) -> ft.Control:
        """Step 1: what was read from which pages, what was kept out, how
        many items the document says it has, and every form found in it."""
        ui, s = self.app.ui, self.session
        instrument = s.instrument
        rows: list[ft.Control] = []
        tones = {"count_match": "success", "references": "info", "asides": "info",
                 "ocr_read": "info"}
        for key, values in s.facts:
            fewer = key == "count_mismatch" and values["found"] < values["expected"]
            rows.append(wc.notice(ui, self.fact_text(key, values), tones.get(key, "warning"),
                                  data=f"imp-fact-{key}", actions=[wc.button(
                                      ui, ui.t("imp.add"), self._add_missing,
                                      icon=ft.Icons.ADD, data="imp-fact-add")]
                                  if fewer and self.chosen is not None else ()))
        if instrument is None:
            pages, reason = self._unread_pages()
            if pages and reason is None:
                rows.append(wc.notice(ui, ui.t("imp.scan.pending", pages=pages_text(
                    ui.language, pages)), "info", data="imp-scan-pending"))
            elif not pages:
                rows.append(wc.notice(ui, ui.t("impblock.no_instrument"), "warning",
                                      data="imp-no-items"))
            return wc.card(ui, rows, title=ui.t("imp.step.source"), data="imp-step-body")
        if s.expected_count is None:
            rows.append(wc.caption(ui, ui.t("imp.no_count"), data="imp-no-count"))
        for name, lines in (("excluded", s.non_items), ("asides", s.asides)):
            if not lines:
                continue
            shown, rest = wc.first_of(ui, lines, 60, key=f"imp-{name}-rest", opened=self.opened, render=self.app.render)
            listing = [self._line_kept_out(name, k, page, line)
                       for k, (page, line) in enumerate(shown)] + rest
            rows.append(wc.expansion(
                ui, wc.text(ui, ui.t(f"imp.{name}", count=len(lines)), tk.TYPE_LABEL,
                            weight=ft.FontWeight.W_600),
                [ft.Container(ft.Column(listing, spacing=2), padding=tk.SPACE_3)],
                key=f"imp-{name}", opened=self.opened, data=f"imp-{name}"))
        for part in range(len(s.instruments)):
            rows += self._plain_notice(part)
        forms: list[ft.Control] = []
        if len(s.instruments) > 1:
            forms += [wc.heading(ui, ui.t("imp.forms_title"), tk.TYPE_TITLE_S),
                      *self._offer_together()]
        forms += [self._form_card(i, form) for i, form in enumerate(s.instruments)]
        rows.append(ft.Column(forms, spacing=tk.SPACE_3, data="imp-instruments"))
        if self.chosen is not None:
            several = len(self.parts) > 1
            notes = [f"{self._title(s.instruments[i])}: {note}" if several else note
                     for i in self.parts for note in self._form_notes(s.instruments[i])]
            rows += [wc.notice(ui, note, "warning", data=f"imp-note-{k}")
                     for k, note in enumerate(notes[:3])]
            if notes[3:]:
                rows.append(wc.expansion(
                    ui, wc.text(ui, ui.t("imp.more_notes", count=len(notes[3:])), tk.TYPE_LABEL,
                                weight=ft.FontWeight.W_600),
                    [ft.Container(ft.Column([wc.caption(ui, "• " + note) for note in notes[3:]],
                                            spacing=2), padding=tk.SPACE_3)],
                    key="imp-more-notes", opened=self.opened, data="imp-more-notes"))
        return wc.card(ui, rows, title=ui.t("imp.step.source"), data="imp-step-body")

    def _line_kept_out(self, name: str, k: int, page: int, line: str) -> ft.Control:
        """A line of the document that is in no form. One that looks like an
        item can be added to the form that was chosen."""
        ui = self.app.ui
        said = wc.caption(ui, line if self.session.is_word else
                          f"{ui.t('handbook.page_ref', page=page)}: {line}")
        if name != "asides" or self.chosen is None:
            return said

        def add(e=None):
            stands_in = self.session.review.asides_after[k]
            self._switch(max((i for i in self.parts if i <= stands_in), default=self.parts[0]))
            self.open_adding(line=line)

        return ft.Row([ft.Container(said, expand=True), wc.button(
            ui, ui.t("imp.asides.add"), add, kind="quiet",
            dense=True, icon=ft.Icons.ADD, data=f"imp-aside-add-{k}")], spacing=tk.SPACE_2)

    def _add_missing(self, e=None) -> None:
        """Add an item that is missing in what is taken."""
        from added_items import missing_numbers

        for part in self.parts:
            numbers = missing_numbers(self.session.instruments[part])
            if numbers:
                self._switch(part)
                self.open_adding(numbers[0])
                return
        self.open_adding()

    def _offer_together(self) -> list[ft.Control]:
        """The forms of the document can be one questionnaire (docs D52). The
        researcher says so; two versions of one instrument are pointed out."""
        ui, forms = self.app.ui, self.session.instruments
        versions = self._versions()
        offer: list[ft.Control] = [wc.caption(ui, self._said_parts() if len(self.parts) > 1 else
                                              ui.t("imp.forms_hint", count=len(forms)))]
        if versions:
            offer.append(wc.notice(ui, ui.t("imp.parts.versions"), "info",
                                   data="imp-parts-versions"))
        if len(self.parts) < len(forms):
            offer.append(ft.Row([wc.button(
                ui, ui.t("imp.parts.all"), lambda e: self._take_all(),
                kind="primary" if self.chosen is None and not versions else "secondary",
                icon=ft.Icons.LIBRARY_ADD_CHECK_OUTLINED, data="imp-parts-all")]))
        return offer

    def _versions(self) -> bool:
        """Two of the forms are versions of one instrument, as they were read."""
        if self._alike is None:
            from joined_parts import versions_among

            read = self.original or self.session.review
            self._alike = versions_among(read.instruments)
        return self._alike

    def _form_card(self, index: int, form) -> ft.Control:
        """One form of the document: its title, items, documented answer
        options with their evidence, pages, and the researcher's choice."""
        ui = self.app.ui
        t = ui.t
        several = len(self.session.instruments) > 1
        chosen, together = index in self.parts, len(self.parts) > 1
        pages = [] if self.session.is_word else sorted({row.page for row in form.questions if row.page})
        summary = count_text(ui.language, len(form.questions), "items")
        if pages:
            summary += " · " + pages_text(ui.language, pages)
        lines: list[ft.Control] = [
            ft.Row([wc.heading(ui, self._title(form), tk.TYPE_TITLE_S),
                    *([wc.chip(ui, t("imp.part.in" if together else "imp.form.chosen"), "success",
                               icon=ft.Icons.CHECK_CIRCLE, data=f"imp-instrument-chosen-{index}")]
                      if chosen and several else [])],
                   wrap=True, spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            wc.caption(ui, summary, data=f"imp-instrument-summary-{index}"),
        ]
        for scheme in form.schemes:
            state = t("imp.form.confirmed") if scheme.structure_confirmed else t(
                "imp.form.unconfirmed")
            lines += [wc.text(ui, t("imp.form.options", labels=scale_name(scheme)),
                              tk.TYPE_BODY, data=f"imp-instrument-options-{index}-{scheme.id}"),
                      wc.caption(ui, self._stated(scheme) + " · " + state)]
        for answer in form.response_formats:
            lines += [wc.text(ui, t("imp.form.options", labels=" / ".join(answer.labels)),
                              tk.TYPE_BODY),
                      wc.caption(ui, self._stated(answer))]
        if not form.schemes and not form.response_formats:
            lines.append(wc.caption(ui, t("imp.form.no_options")))
        if several:
            first = self.chosen is None and self._versions()
            actions = [wc.button(
                ui, t(("imp.part.continue" if together else "imp.form.continue") if chosen
                      else "imp.form.use"),
                wc.handler(self._use_form, index), kind="primary" if first else "secondary",
                icon=ft.Icons.ARROW_FORWARD if chosen else ft.Icons.FACT_CHECK_OUTLINED,
                tooltip=t("imp.form.use_tip", title=self._title(form)),
                data=f"imp-instrument-use-{index}")]
            if together and chosen:
                actions.append(wc.button(ui, t("imp.part.out"), lambda e: self._leave(index),
                                         kind="quiet", icon=ft.Icons.REMOVE_CIRCLE_OUTLINE,
                                         data=f"imp-part-out-{index}"))
            elif self.chosen is not None and not chosen:
                if together:
                    actions.clear()             # among several, another one is added
                actions.append(wc.button(ui, t("imp.part.add"), lambda e: self._take_also(index),
                                         icon=ft.Icons.ADD, data=f"imp-part-add-{index}"))
            lines.append(ft.Row(actions, wrap=True, spacing=tk.SPACE_2))
        else:
            lines.append(wc.caption(ui, t("imp.form.only")))
        card = wc.card(ui, lines, padding=tk.SPACE_4, data=f"imp-instrument-{index}",
                       border=ui.p.accent if chosen and several else None,
                       bgcolor=ui.p.accent_subtle if chosen and several else None)
        card.key = f"imp-instrument-{index}"
        return card

    def _use_form(self, index: int):
        """Review form ``index``: the later steps show only this form, or this
        part of what is taken together."""
        if self.busy or not 0 <= index < len(self.session.instruments):
            return
        if index not in self.parts:
            self._take([index])
        self._switch(index)
        self.step = "scale" if len(self.parts) < 2 or self.session.instrument.schemes else "items"
        self._changed()

    def _switch(self, index: int) -> None:
        """Put form ``index`` on the page. Each form keeps its own review, and
        what is typed in it and not applied yet."""
        s = self.session
        if self.chosen == index:
            return
        self._stash_form()
        s.select(index)
        kept = self.forms_progress.setdefault(index, FormProgress())
        s.reviewed, s.checks = set(kept.reviewed), {**fresh_checks(), **kept.checks}
        self._typed, self.scale_edits, self.scale_errors = (
            kept.typed, kept.scale_edits, kept.scale_errors)
        self.chosen, self.adding = index, None
        self.selected, self.list_page = None, 0
        if len(self.parts) < 2 or not self._attention():
            self.filter = "all"                 # else as it is set for all parts
        self.page_number = s.instrument.first_page or 1

    # -------------------------------- several forms, one questionnaire (D52)
    def _take(self, parts) -> None:
        """What the draft will have, in the order of the document."""
        self.parts = sorted(set(parts))
        for part in self.parts:                 # also one that was not opened yet
            self.forms_progress.setdefault(part, FormProgress())
        self.session.together = tuple(self.parts)
        self.session.count_again()

    def _take_all(self) -> None:
        if self.busy:
            return
        self._take(range(len(self.session.instruments)))
        self.step = "scale" if any(form.schemes for form in self.session.instruments) else "items"
        self._switch(self._part_for(self.step))
        self.app.status(self._said_parts(), "success")
        self._changed()

    def _take_also(self, index: int) -> None:
        self._take([*self.parts, index])
        self._told_parts()

    def _leave(self, index: int) -> None:
        """This part is not taken; its review is kept, if it is taken again."""
        self._take([i for i in self.parts if i != index])
        if self.chosen == index:
            self._switch(self.parts[0])
        self._told_parts()

    def _told_parts(self) -> None:
        self.app.status(self._said_parts(), "info")
        self._changed()

    def _said_parts(self) -> str:
        return self.app.t("imp.parts.taken", count=len(self.parts), total=self._status()["total"])

    def _part_for(self, step: str) -> int:
        """The part a step begins with: where something is open in it, else
        the first one that it has something for."""
        each = {i: self._status_of(i) for i in self.parts}
        if step == "scale":
            found = ([i for i in self.parts if not each[i]["scale"]]
                     or [i for i in self.parts if each[i]["schemes"]])
        else:
            found = [i for i in self.parts if not each[i]["clear"] or each[i]["attention"]]
        return (found or self.parts)[0]

    def _open_part(self, index: int, step: str | None = None) -> None:
        """The part under its heading in the list; the others are closed."""
        self._switch(index)
        self.step = step or self.step
        self._changed()
        self.app.reveal(f"imp-part-{index}")

    def _with_parts(self, content: ft.Control) -> ft.Control:
        """The step for the part on the page, between the headings of the
        other parts, which open them."""
        if len(self.parts) < 2:
            return content
        rows: list[ft.Control] = []
        for part in self.parts:
            rows += [self._part_heading(part), *([content] if part == self.chosen else [])]
        return ft.Column(rows, spacing=tk.SPACE_1, data="imp-parts",
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def _part_heading(self, index: int) -> ft.Control:
        ui, opened = self.app.ui, index == self.chosen
        said, tone = self._part_state(index)
        name = wc.text(ui, self._title(self.session.instruments[index]), tk.TYPE_BODY,
                       weight=ft.FontWeight.W_600, max_lines=2)
        count = count_text(ui.language, len(self.session.instruments[index].questions), "items")
        return ft.Container(
            ft.Row([ft.Icon(ft.Icons.EXPAND_MORE if opened else ft.Icons.CHEVRON_RIGHT, size=20,
                            color=ui.p.text_secondary),
                    ft.Container(name, expand=True), wc.caption(ui, count),
                    wc.chip(ui, said, tone)], spacing=tk.SPACE_2,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ui.p.surface_alt, border_radius=ui.radius("card"), ink=not opened,
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_2, vertical=tk.SPACE_1),
            on_click=None if opened else lambda e: self._open_part(index),
            key=ft.ScrollKey(f"imp-part-{index}"), data=f"imp-part-{index}")

    def _part_state(self, index: int) -> tuple[str, str]:
        """(what is still open in the part for this step, its tone)."""
        ui, status = self.app.ui, self._status_of(index)
        if self.step == "scale":
            if not status["schemes"]:
                return ui.t("imp.part.no_scale"), "neutral"
            return ((ui.t("imp.part.scale_done"), "success") if status["scale"] else
                    (ui.t("imp.part.scale_open"), "warning"))
        if status["missing"]:
            return ui.t("imp.status.missing", count=status["missing"]), "warning"
        if status["attention"]:
            return ui.t("imp.status.attention", count=status["attention"]), "warning"
        return (ui.t("imp.status.compared", done=status["checked"], total=status["total"]),
                "success" if status["items"] else "neutral")

    def _instrument(self, index: int):
        """The form chooser by index (kept for scenarios and older callers)."""
        self._use_form(index)

    def _step_scale(self) -> ft.Control:
        """Step 2: each shared response scale, confirmed on its own."""
        ui, instrument = self.app.ui, self.session.instrument
        said = self._scoring_said()
        if not instrument.schemes:
            none = wc.card(ui, [wc.text(ui, ui.t("imp.no_scales"), tk.TYPE_BODY)],
                           title=ui.t("imp.step.scale"), data="imp-step-body")
            return self._with_parts(ft.Column([*said, none], spacing=tk.SPACE_3) if said else none)
        return self._with_parts(ft.Column(
            [wc.heading(ui, ui.t("imp.step.scale"), tk.TYPE_TITLE_S), *said,
             *[self._scale_card(scheme) for scheme in instrument.schemes]],
            spacing=tk.SPACE_3, data="imp-step-body"))

    SCORING_LINES = 6            # so many are shown at once

    def _scoring_said(self) -> list[ft.Control]:
        """What the document says about scoring, each line with its page
        (docs D53). The program noticed such lines and applied none of them,
        and nobody saw them."""
        ui, evidence = self.app.ui, self.session.instrument.evidence
        lines = [*((x.page, x.source_line) for x in evidence.scoring_groups),
                 *((x.page, x.text) for x in evidence.scoring_statements)]
        if not lines:
            return []
        rows = [self._source_line(page, text, f"imp-scoring-{k}")
                for k, (page, text) in enumerate(lines)]
        shown, more = rows[:self.SCORING_LINES], rows[self.SCORING_LINES:]
        if more:
            shown.append(wc.expansion(
                ui, wc.text(ui, ui.t("imp.scoring.more", count=len(more)), tk.TYPE_BODY),
                [ft.Container(ft.Column(more, spacing=0), padding=tk.SPACE_2)],
                key=f"imp-scoring-more-{self.session.instrument_index}", opened=self.opened))
        return [wc.card(ui, [wc.caption(ui, ui.t("imp.scoring.hint")),
                             ft.Column(shown, spacing=0)],
                        title=ui.t("imp.scoring.title"), padding=tk.SPACE_4, data="imp-scoring")]

    def _source_line(self, page: int, text: str, data: str) -> ft.Control:
        """A line of the document in its own words; a click shows its page.
        A Word document has no pages."""
        ui = self.app.ui
        words = [wc.text(ui, text, tk.TYPE_BODY)]
        if self.session.is_word:
            return ft.Container(words[0], padding=ft.Padding.symmetric(vertical=tk.SPACE_1), data=data)

        def show(e=None) -> None:
            self.page_number, self._source_top = page, True
            self.app.render()

        return ft.Semantics(button=True, content=ft.Container(
            ft.Row([ft.Container(words[0], expand=True),
                    wc.caption(ui, ui.t("handbook.page_ref", page=page))], spacing=tk.SPACE_2,
                   vertical_alignment=ft.CrossAxisAlignment.START),
            padding=tk.SPACE_1, border_radius=ui.radius("control"), ink=True, on_click=show, data=data))

    # ------------------------------------------------------------- items
    def _attention(self, part: int | None = None) -> list[int]:
        """The items that the researcher has still to look at."""
        form, reviewed, _ = self._review_of(self.session.instrument_index if part is None
                                            else part)
        return sorted({i for i, _ in flags_of(form)} - reviewed)

    def _visible(self, attention=None) -> list[int]:
        """The items the list shows (all, or those needing attention)."""
        count = len(self.session.instrument.questions)
        if self.filter != "attention":
            return list(range(count))
        attention = set(self._attention() if attention is None else attention)
        return [i for i in range(count) if i in attention or i == self.selected]

    def _window(self, visible: list[int]) -> tuple[list[int], int, int]:
        """(rows shown, page, pages): a long list a fixed page at a time,
        so rows never shift while the selection moves inside a page."""
        if len(visible) <= self.PAGE_LIMIT:
            return visible, 0, 1
        pages = -(-len(visible) // self.PAGE_SIZE)
        page = max(0, min(self.list_page, pages - 1))
        return visible[page * self.PAGE_SIZE:(page + 1) * self.PAGE_SIZE], page, pages

    def _page_of(self, index: int | None) -> int:
        visible = self._visible()
        if index is None or index not in visible or len(visible) <= self.PAGE_LIMIT:
            return self.list_page if len(visible) > self.PAGE_LIMIT else 0
        return visible.index(index) // self.PAGE_SIZE

    def _step_items(self) -> ft.Control:
        head, items = self._items()
        return ft.Column([head, items], spacing=tk.SPACE_3, data="imp-step-body")

    def _items(self) -> tuple[ft.Control, ft.Control]:
        """Step 3: what is still open, and every item; the selected one opens
        right under itself, so the list never jumps to an editor far away."""
        ui, s, beside = self.app.ui, self.session, self.fills
        instrument = s.instrument
        flags = {i for i, _ in s.flags()}
        attention = flags - s.reviewed
        status = self._status()                 # in all parts: each heading has its own
        selector = wc.segmented(ui, [
            ("all", ui.t("imp.filter.all", count=status["total"])),
            ("attention", ui.t("imp.filter.attention", count=status["attention"]))],
            self.filter, self._set_filter, data="imp-filter", compact=beside)
        window, page, pages = self._window(self._visible(attention))
        items: list[ft.Control] = []
        between = self._between(window, page, pages)
        for index in window:
            items += between.get(index, ())
            row = instrument.questions[index]
            selected = index == self.selected
            kind = row.question.get("kind")
            facts = [wc.caption(ui, " · ".join(filter(None, (
                         self._where(s.instrument_index, index), ui.t("kind." + kind))))),
                     *([wc.chip(ui, ui.t("imp.reviewed"), "success")] if index in s.reviewed else
                       [wc.chip(ui, ui.t("imp.flags"), "warning")] if index in flags else [])]
            wording = wc.text(ui, titled(row, row.question.get("prompt", "")), tk.TYPE_BODY,
                              max_lines=2)
            items.append(ft.Container(
                content=ft.Row([ft.Container(wording, expand=True), *facts], spacing=tk.SPACE_2,
                               vertical_alignment=ft.CrossAxisAlignment.CENTER) if beside else
                ft.Column([wording, ft.Row(facts, spacing=tk.SPACE_2)], spacing=2),
                bgcolor=ui.p.accent_subtle if selected else ui.p.surface,
                border=ft.Border.all(1, ui.p.accent if selected else ui.p.border),
                border_radius=ui.radius("card"), ink=True,
                padding=ft.Padding.symmetric(horizontal=tk.SPACE_2 + 2,
                                             vertical=tk.SPACE_2 - 2 if beside else tk.SPACE_2 + 2),
                on_click=lambda e, i=index: self._select(i, keep_in_place=True),
                # A scroll key: the page can bring the row into view (keyboard,
                # restore) and Flet reconciles rows by it across re-renders.
                key=ft.ScrollKey(f"imp-row-{index}"), data=f"imp-item-{index}"))
            if selected:
                items.append(self._item_editor(index, low=index in flags))
        items += between.get(None, ())
        if not items:
            items.append(wc.caption(ui, ui.t("imp.no_notes")))
        if page == pages - 1:
            items.append(self._adding_form() if self.adding and self.adding["number"] is None
                         else ft.Row([wc.button(ui, ui.t("imp.add"), lambda e: self.open_adding(),
                                                kind="quiet", icon=ft.Icons.ADD, dense=beside,
                                                data="imp-add")]))
        listing = [ft.Column(items, spacing=tk.SPACE_1, data="imp-items")]
        if pages > 1:
            listing.append(self._pager(window, page, pages, "-end"))
        # Beside the source the footer, always in sight, has the counts.
        counts = [] if beside else [wc.caption(
            ui, ui.t("imp.counts", total=status["total"], attention=status["attention"],
                     checked=status["checked"]), data="imp-counts")]
        first: list[ft.Control] = [selector]
        if self._next_open() is not None:
            first.append(wc.button(ui, ui.t("imp.next_flag"), self._next_flag, dense=beside,
                                   icon=ft.Icons.SKIP_NEXT, data="imp-next-open"))
        if beside:
            first.append(wc.icon_button(ui, ft.Icons.KEYBOARD_OUTLINED, ui.t("imp.keys"),
                                        self._say_keys, data="imp-keys"))
        if pages > 1 and beside:
            first.append(self._pager(window, page, pages, "", slim=True))
        elif not beside:
            first.insert(0, wc.heading(ui, ui.t("imp.step.items"), tk.TYPE_TITLE_S))
        controls: list[ft.Control] = [
            ft.Row(first, wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_1,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            *counts, *([] if beside else [wc.caption(ui, ui.t("imp.keys"), data="imp-keys")])]
        if pages > 1 and not beside:
            controls.append(self._pager(window, page, pages, ""))
        return (ft.Column(controls, spacing=tk.SPACE_1 if beside else tk.SPACE_3),
                self._with_parts(ft.Column(listing, spacing=tk.SPACE_3,
                                           horizontal_alignment=ft.CrossAxisAlignment.STRETCH)))

    # ------------------- an item the import missed, and a line that is none
    def _between(self, window: list[int], page: int,
                 pages: int) -> dict[int | None, list[ft.Control]]:
        """What stands between the items of this page of the list, by the item
        that it stands before (None: after the last one): the numbers that
        are missing, and the lines that were left out."""
        from added_items import missing_numbers, place_of

        form = self.session.instrument
        rows = [(place_of(form, number), number, self._gap, number)
                for number in missing_numbers(form)]
        rows += [(at, 0, self._without_number, which) for which, at in self.session.plain_left()]
        if self.filter != "attention":
            rows += [(item.before, item.row.number, self._left_out, place)
                     for place, item in enumerate(form.evidence.dropped)]
        first = window[0] if page else 0
        last = window[-1] if window and page < pages - 1 else len(form.questions)
        found: dict[int | None, list[ft.Control]] = {}
        for at, _, draw, what in sorted(rows, key=lambda row: row[:2]):
            if first <= at <= last:
                found.setdefault(next((i for i in window if i >= at), None), []).extend(draw(what))
        return found

    def _without_number(self, which: int) -> list[ft.Control]:
        """A line like a question without a number, where it stands, and the
        way to take it."""
        ui, found = self.app.ui, self.session.review.plain[which]
        said = ft.Column([
            wc.text(ui, found.text, tk.TYPE_BODY, max_lines=2),
            wc.caption(ui, ui.t("imp.plain.row"))], spacing=2, expand=True)
        return [ft.Container(
            ft.Row([ft.Icon(ft.Icons.HELP_OUTLINE, color=ui.p.accent, size=18), said,
                    wc.button(ui, ui.t("imp.plain.take"), lambda e: self._take_plain([which]),
                              dense=self.fills, icon=ft.Icons.ADD, data=f"imp-plain-take-{which}")],
                   spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ui.p.accent_subtle, border=ft.Border.all(1, ui.p.border),
            border_radius=ui.radius("card"),
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_2 + 2, vertical=tk.SPACE_2 - 2),
            key=ft.ScrollKey(f"imp-plain-{which}"), data=f"imp-plain-{which}")]

    def _take_plain(self, which: list[int]) -> None:
        """Take questions without a number into the list, at their places. The
        first one opens, to be compared."""
        s, first = self.session, None
        try:
            for k in which:
                rows = s.instrument.questions
                at = s.add_plain(k)
                now = s.instrument.questions
                self._typed = {i + (i >= at): text for i, text in self._typed.items()}
                self._numbers_moved({row.number: now[i + (i >= at)].number for i, row in enumerate(rows)})
                self._log({"do": "plain", "place": k})
                first = at if first is None else first
        except ValueError as error:
            self.app.status(self.words.reason(error), "danger")
            self.app.render()
            return
        self.app.status(self.app.t("imp.plain.taken", count=len(which)), "success")
        self.step = "items"
        self._select(first, reveal=True)

    def _plain_notice(self, part: int) -> list[ft.Control]:
        """The lines like questions without a number that are in no form, all
        together, and the way to take them."""
        ui, form = self.app.ui, self.session.instruments[part]
        left = [which for which, _ in self.session.plain_left(part)]
        if not left:
            return []
        several = len(self.session.instruments) > 1

        def take(e=None) -> None:
            self._switch(part)
            self._take_plain([which for which, _ in self.session.plain_left()])

        def look(e=None) -> None:
            self._switch(part)
            self._go("items")
            self.app.reveal(f"imp-plain-{left[0]}")

        lines = [x.text if self.session.is_word else f"{ui.t('handbook.page_ref', page=x.page)}: {x.text}"
                 for x in map(self.session.review.plain.__getitem__, left[:6])]
        said = "\n".join([ui.t("imp.plain.found", count=len(left)), *("• " + line for line in lines),
                          *(["…"] if left[6:] else [])])
        return [wc.notice(
            ui, said, "warning", title=self._title(form) if several else None,
            data=f"imp-plain-lines-{part}", actions=[
                wc.button(ui, ui.t("imp.plain.take_all", count=len(left)), take, icon=ft.Icons.ADD,
                          data=f"imp-plain-all-{part}"),
                wc.button(ui, ui.t("imp.plain.look"), look, kind="quiet",
                          data=f"imp-plain-look-{part}")] if part in self.parts else [])]

    def _left_out(self, place: int) -> list[ft.Control]:
        """A line that the researcher left out, where it stood, and the way
        to put it back."""
        ui, row = self.app.ui, self.session.instrument.evidence.dropped[place].row
        text = row.question.get("prompt", "")
        if not self.session.instrument.evidence.by_order:
            text = titled(row, text)
        said = wc.caption(ui, ui.t("imp.drop.row", text=text), max_lines=2)
        return [ft.Container(
            ft.Row([ft.Icon(ft.Icons.REMOVE_CIRCLE_OUTLINE, color=ui.p.text_muted, size=18),
                    ft.Container(said, expand=True),
                    wc.button(ui, ui.t("imp.drop.undo"), lambda e: self._put_back(place),
                              kind="quiet", dense=self.fills, icon=ft.Icons.UNDO,
                              data=f"imp-put-back-{place}")],
                   spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ui.p.surface_alt, border=ft.Border.all(1, ui.p.border),
            border_radius=ui.radius("card"),
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_2 + 2),
            key=ft.ScrollKey(f"imp-dropped-{place}"), data=f"imp-dropped-{place}")]

    def _gap(self, number: int) -> list[ft.Control]:
        """The place of a missing item in the list: what the source has there,
        and the way to add it. Its form opens right under it."""
        from added_items import offered

        ui = self.app.ui
        known = offered(self.session.instrument, number)
        named = missing_name(self.session.instrument.questions, number)
        opened = self.adding is not None and self.adding["number"] == number
        said = ft.Column([
            wc.text(ui, ui.t("imp.gap", number=named), tk.TYPE_BODY, weight=ft.FontWeight.W_600),
            wc.caption(ui, ui.t("imp.gap.found", text=known.text) if known else
                       ui.t("imp.gap.unknown"), max_lines=2)], spacing=2, expand=True)
        row = ft.Container(
            ft.Row([ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=ui.p.warning, size=18), said,
                    *([] if opened else [wc.button(
                        ui, ui.t("imp.gap.add_number", number=named),
                        lambda e: self.open_adding(number), dense=self.fills,
                        icon=ft.Icons.ADD, data=f"imp-gap-add-{number}")])],
                   spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ui.p.warning_subtle, border=ft.Border.all(1, ui.p.warning),
            border_radius=ui.radius("card"),
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_2 + 2, vertical=tk.SPACE_2 - 2),
            key=ft.ScrollKey(f"imp-gap-{number}"), data=f"imp-gap-{number}")
        return [row, *([self._adding_form()] if opened else [])]

    def _source_place(self):
        """(page, box) in the source of the item that is being added."""
        from added_items import next_number, source_place

        s, number = self.session, self.adding["number"]
        return source_place(s.review, s.instrument_index,
                            next_number(s.instrument) if number is None else number)

    def open_adding(self, number: int | None = None, line: str = "") -> None:
        """The form for an item that the source has and the import missed: for
        a number that is missing, or for one the researcher enters; ``line``
        is the line of the document that it is."""
        from added_items import next_number, offered

        if self._locked("items") or self.busy:
            return
        form = self.session.instrument
        likely = next_number(form) if number is None else number
        known = offered(form, likely)
        self.adding = {"number": number, "value": missing_name(form.questions, likely),
                       "text": known.text if known else "", "known": known is not None, "error": None}
        if line:
            said = re.match(r"\W*(\d{1,3})\s*[.):]\s*(?=\S)", line)
            self.adding.update(text=line[said.end():] if said else line)
            if said and not form.evidence.by_order:
                self.adding["value"] = said[1]
        self.step, self.selected, self._show_place = "items", None, True
        self.page_number = self._source_place()[0] or self.page_number
        pages = self._window(self._visible())[2]
        if number is None:
            self.list_page = pages - 1
        elif pages > 1:
            from added_items import place_of

            self.list_page = min(place_of(form, number) // self.PAGE_SIZE, pages - 1)
        self.app.render()
        self.app.reveal("imp-adding" if number is None else f"imp-gap-{number}")

    def _close_adding(self, e=None) -> None:
        self.adding = None
        self.app.render()

    def _adding_form(self) -> ft.Control:
        """The number and the wording of a missed item, and its answers."""
        from added_items import answers_like

        ui, form, adding = self.app.ui, self.session.instrument, self.adding
        number = adding["number"]
        fields: list[ft.Control] = []
        if number is None:
            # A source without numbers has places: the items after it move down.
            fields.append(wc.text_field(
                ui, ui.t("imp.add.place" if form.evidence.by_order else "imp.add.number"),
                adding["value"], width=180, data="imp-add-number",
                on_change=lambda e: adding.__setitem__("value", e.control.value or "")))
            if form.evidence.by_order:
                fields.append(wc.caption(ui, ui.t("imp.add.place_hint", count=len(form.questions) + 1),
                                         data="imp-add-place-hint"))
        wording = wc.text_field(ui, ui.t("imp.add.wording"), adding["text"], multiline=True,
                                expand=True, data="imp-add-wording",
                                on_change=lambda e: adding.__setitem__("text",
                                                                       e.control.value or ""))
        wording.min_lines = 2                   # its button stays in sight
        like = answers_like(form, self._place_of(adding["value"])[0])
        answers = list((like.question.get("value_labels") or {}).values()
                       or like.question.get("options") or ()) if like is not None else []
        said = (ui.t("imp.add.no_answers") if like is None else
                ui.t("imp.add.answers", answers=" · ".join(answers)) if answers else "")
        card = wc.card(ui, [
            wc.caption(ui, ui.t("imp.add.from_source" if adding["known"] else "imp.add.by_hand"),
                       data="imp-add-hint"),
            *fields, ft.Row([wording]),
            *([wc.caption(ui, said, data="imp-add-answers")] if said else []),
            *([wc.notice(ui, self.words.reason(adding["error"]), "danger", data="imp-add-error")]
              if adding["error"] else []),
            ft.Row([wc.button(ui, ui.t("imp.add.do"), lambda e: self._add(), kind="primary",
                              icon=ft.Icons.ADD, data="imp-add-do"),
                    wc.button(ui, ui.t("common.cancel"), self._close_adding, kind="quiet",
                              data="imp-add-cancel")], wrap=True, spacing=tk.SPACE_2),
        ], title=ui.t("imp.add.title_any") if number is None else
            ui.t("imp.add.title", number=missing_name(form.questions, number)),
            padding=tk.SPACE_4, border=ui.p.accent, data="imp-adding")
        card.key = ft.ScrollKey("imp-adding")
        return card

    def _place_of(self, value: str) -> tuple[int, str]:
        """What the researcher typed for the number of an item: the number it
        gets, and the one the source prints ("2.5"), if that is another."""
        value, rows = value.strip(), self.session.instrument.questions
        if any(row.source_number for row in rows):
            return place_for(rows, value) or (0, "")
        return (int(value) if value.isdigit() else 0), ""

    def _add(self) -> None:
        """Put the item in, open it, and keep that for the next start."""
        adding, rows = self.adding, self.session.instrument.questions
        try:
            number, named = self._place_of(adding["value"])
            at = self.session.add_item(number, adding["text"], named)
        except ValueError as error:
            adding["error"] = message(error)
            self.app.status(self.words.reason(error), "danger")
            self.app.render()
            return
        self.adding = None
        now = self.session.instrument.questions
        self._typed = {i + (i >= at): text for i, text in self._typed.items()}
        self._numbers_moved({row.number: now[k + (k >= at)].number for k, row in enumerate(rows)})
        self._log({"do": "add", "number": number, "prompt": adding["text"],
                   **({"source_number": named} if named else {})})
        self.app.status(self.app.t("imp.add.done", number=shown_number(now[at])), "success")
        self._select(at, reveal=True)

    def _take_out(self, index: int) -> None:
        """An added item is taken out again; one that was read cannot be."""
        rows = self.session.instrument.questions
        number = shown_number(rows[index])
        try:
            self.session.remove_item(index)
        except ValueError as error:
            self.app.status(self.words.reason(error), "danger")
            self.app.render()
            return
        now = self.session.instrument.questions
        self._typed = {i - (i > index): text for i, text in self._typed.items() if i != index}
        self._numbers_moved({row.number: now[k - (k > index)].number
                             for k, row in enumerate(rows) if k != index})
        self.selected = None
        self._log({"do": "remove", "index": index})
        self.app.status(self.app.t("imp.add.removed", number=number), "info")
        self._changed()

    def _drop(self, index: int) -> None:
        """This line is no item: it is left out, and the next item opens."""
        rows = self.session.instrument.questions
        try:
            place = self.session.drop_item(index)
        except ValueError as error:
            self.app.status(self.words.reason(error), "danger")
            self.app.render()
            return
        now = self.session.instrument
        self._typed = {i - (i > index): text for i, text in self._typed.items() if i != index}
        self._numbers_moved({row.number: now.questions[k - (k > index)].number
                             for k, row in enumerate(rows) if k != index})
        self._log({"do": "drop", "index": index})
        self.app.status(self.app.t("imp.drop.done", number=shown_number(rows[index])), "info")
        self._select(min(index, len(now.questions) - 1))
        self.app.reveal(f"imp-dropped-{place}")

    def _put_back(self, place: int) -> None:
        """A line that was left out is an item again, as it was."""
        rows = self.session.instrument.questions
        try:
            at = self.session.put_back(place)
        except ValueError as error:
            self.app.status(self.words.reason(error), "danger")
            self.app.render()
            return
        now = self.session.instrument.questions
        self._typed = {i + (i >= at): text for i, text in self._typed.items()}
        self._numbers_moved({row.number: now[k + (k >= at)].number for k, row in enumerate(rows)})
        self._log({"do": "put_back", "place": place})
        self.app.status(self.app.t("imp.drop.undone", number=shown_number(now[at])), "success")
        self._select(at, reveal=True)

    def _numbers_moved(self, numbers: dict[int, int]) -> None:
        """The reverse items that are typed on a scale go with their items."""
        rows = self.session.instrument.questions
        for scheme in self.session.instrument.schemes:
            edits = self.scale_edits.get(scheme.id)
            if not edits or not edits["reverse"].strip():
                continue
            if self.session.instrument.evidence.by_order:
                typed = [x.strip() for x in edits["reverse"].replace(";", ",").split(",")]
                if not all(x.isdigit() for x in typed):
                    continue                    # not finished: it stays as it was typed
                kept = {numbers[int(x)] for x in typed if int(x) in numbers}
            else:                               # the source's own numbers do not change
                there = {shown_number(row): row.number for row in rows}
                kept = {there[x] for x in re.split(r"[\s,;]+", edits["reverse"]) if x in there}
            edits["reverse"] = numbers_text(rows, sorted({*kept, *scheme.reverse_items}))

    def _pager(self, window: list[int], page: int, pages: int, suffix: str, *,
               slim: bool = False) -> ft.Control:
        ui = self.app.ui
        questions = self.session.instrument.questions
        if slim:
            return ft.Row([
                wc.icon_button(ui, ft.Icons.CHEVRON_LEFT, ui.t("imp.list_prev"),
                               lambda e: self._list_page(page - 1), disabled=page <= 0,
                               data=f"imp-list-prev{suffix}"),
                wc.text(ui, ui.t("imp.list_page", first=shown_number(questions[window[0]]),
                                 last=shown_number(questions[window[-1]]), page=page + 1, pages=pages),
                        tk.TYPE_LABEL, data=f"imp-list-page{suffix}"),
                wc.icon_button(ui, ft.Icons.CHEVRON_RIGHT, ui.t("imp.list_next"),
                               lambda e: self._list_page(page + 1), disabled=page >= pages - 1,
                               data=f"imp-list-next{suffix}")], spacing=0, tight=True)
        return ft.Row([
            wc.button(ui, ui.t("imp.list_prev"), lambda e: self._list_page(page - 1),
                      kind="quiet", icon=ft.Icons.CHEVRON_LEFT, disabled=page <= 0,
                      data=f"imp-list-prev{suffix}"),
            wc.text(ui, ui.t("imp.list_page", first=shown_number(questions[window[0]]),
                             last=shown_number(questions[window[-1]]), page=page + 1, pages=pages),
                    tk.TYPE_LABEL, data=f"imp-list-page{suffix}"),
            wc.button(ui, ui.t("imp.list_next"), lambda e: self._list_page(page + 1),
                      kind="quiet", icon=ft.Icons.CHEVRON_RIGHT, disabled=page >= pages - 1,
                      data=f"imp-list-next{suffix}"),
        ], wrap=True, spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _list_page(self, page: int):
        """Show another page of a long list, from its first row."""
        pages = self._window(self._visible())[2]
        self.list_page = max(0, min(page, pages - 1))
        self.app.render()
        window = self._window(self._visible())[0]
        if window:
            self._reveal(window[0])

    def _item_editor(self, index: int, *, low: bool) -> ft.Control:
        """The selected item: what the source says, the wording to correct, and
        the respondent's view of it on request."""
        from added_items import is_added
        from scientific_survey_import import proposed_scheme_question

        ui, s = self.app.ui, self.session
        row = s.instrument.questions[index]
        prompt = row.question.get("prompt", "")
        typed = self._typed.get(index)
        wording = wc.text_field(ui, ui.t("imp.edit_wording"), prompt if typed is None else typed,
                                multiline=True, expand=True, data="imp-wording",
                                on_change=lambda e, i=index: self._typing(i, e.control.value))
        question = dict(row.question)
        schemes = {x.id: x for x in s.instrument.schemes}
        if row.scheme_id in schemes:
            question = proposed_scheme_question(question, schemes[row.scheme_id])
        answers = [label if label.startswith(f"{code} ") or code == label else f"{code} – {label}"
                   for code, label in (question.get("value_labels") or {}).items()] \
            or list(question.get("options") or [])
        # At the top, in sight: a line that is no item needs nothing else here.
        out = wc.button(ui, ui.t("imp.add.remove"), lambda e: self._take_out(index),
                        kind="quiet", dense=True, icon=ft.Icons.REMOVE_CIRCLE_OUTLINE,
                        data="imp-take-out") if is_added(row) else \
            wc.button(ui, ui.t("imp.drop"), lambda e: self._drop(index), kind="quiet",
                      dense=True, icon=ft.Icons.REMOVE_CIRCLE_OUTLINE,
                      tooltip=ui.t("imp.drop.tip"), data="imp-drop")
        editor = wc.card(ui, [
            ft.Row([ft.Container(wc.section_label(ui, ui.t("imp.source_excerpt")), expand=True),
                    out], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            wc.text(ui, row.excerpt, tk.TYPE_BODY, color=ui.p.text_secondary, selectable=True),
            *[wc.caption(ui, "• " + note, data=f"imp-item-note-{k}") for k, note in enumerate(
                self._item_notes(row, schemes.get(row.scheme_id)))],
            ft.Row([wording]),
            *([wc.caption(ui, ui.t("imp.not_applied"), data="imp-not-applied")]
              if typed is not None and typed != prompt else []),
            *([wc.caption(ui, ui.t("imp.answers", answers=" · ".join(answers)),
                          data="imp-answers")] if answers else []),
            wc.check_line(ui, ui.t("imp.item_reviewed"), index in s.reviewed,
                          on_change=lambda e, i=index: self._reviewed(i, e.control.value),
                          data="imp-item-reviewed"),
            ft.Row([
                wc.button(ui, ui.t("q.apply"), lambda e: self._wording(wording.value),
                          data="imp-wording-apply"),
                wc.button(ui, ui.t("imp.check_next"), lambda e: self.check_and_next(),
                          kind="quiet", icon=ft.Icons.DONE, data="imp-check-next"),
                wc.button(ui, ui.t("imp.next_flag"), self._next_flag, kind="quiet",
                          icon=ft.Icons.SKIP_NEXT, data="imp-next-flag"),
            ], wrap=True, spacing=tk.SPACE_2),
            wc.expansion(ui, wc.text(ui, ui.t("q.preview"), tk.TYPE_BODY,
                                     weight=ft.FontWeight.W_600),
                         key="imp-preview", opened=self.opened, data="imp-preview",
                         on_open=self.app.render, build=lambda: [ft.Container(
                             respondent_question(ui, question, None, lambda k, v: None,
                                                 number=row.number), padding=tk.SPACE_3)]),
        ], title=titled(row, ui.t("q.editor")), padding=tk.SPACE_4,
            border=ui.p.accent, data="imp-editor")
        # A stable key: the editor moves with the selection, keeping its
        # identity (and the keyboard focus of its field) across re-renders.
        editor.key = "imp-editor"
        editor.on_size_change = self._editor_resized
        return editor

    def _typing(self, index: int, value: str):
        """Wording being typed: kept for the item, applied only by "Apply"
        (never automatically) and never re-rendered while typing."""
        self._typed[index] = value or ""

    def _editor_resized(self, e):
        self._editor_height = float(getattr(e, "height", 0) or 0)

    def _set_filter(self, value: str):
        self.filter = value if value in ("all", "attention") else "all"
        self.list_page = self._page_of(self.selected)
        self.app.render()

    def _next_flag(self, e=None):
        self.next_attention()

    def _next_open(self, *, backwards: bool = False) -> tuple[int, int] | None:
        """(form, item) that needs attention after (before) the open item, in
        everything that is taken; after the last one the first again."""
        found = [(part, i) for part in self.parts for i in self._attention(part)]
        if not found:
            return None
        if backwards:
            end = len(self.session.instrument.questions)
            here = (self.chosen, end if self.selected is None else self.selected)
            return ([spot for spot in found if spot < here] or found)[-1]
        here = (self.chosen, -1 if self.selected is None else self.selected)
        return ([spot for spot in found if spot > here] or found)[0]

    def next_attention(self, *, backwards: bool = False):
        """The next (or previous) item that needs attention, brought into view."""
        spot = self._next_open(backwards=backwards)
        if spot is None:
            self._notes_done()
            return
        self._show_item(*spot)

    def _notes_done(self) -> None:
        """No item has an open note: how many were not compared yet."""
        left = self._counts().taken - self._counts().compared
        self.app.status(self.app.t("imp.notes_done", count=left) if left else
                        self.app.t("imp.all_compared"), "info" if left else "success")

    def _next_uncompared(self) -> tuple[int, int] | None:
        """``(part, item)`` after the one that is open, that the researcher has
        not compared yet; from the beginning when none is left after it."""
        places = [(part, i) for part in self.parts
                  for i in range(len(self.session.instruments[part].questions))
                  if i not in self._review_of(part)[1]]
        here = (self.parts.index(self.chosen) if self.chosen in self.parts else 0,
                -1 if self.selected is None else self.selected)
        later = [x for x in places if (self.parts.index(x[0]), x[1]) > here]
        return next(iter(later or places), None)

    def _show_item(self, part: int, index: int, *, told: bool = False) -> None:
        """An item of any part. The status line, which a screen reader reads
        out, names a part that is entered, unless it says something else."""
        if part != self.chosen:
            self._switch(part)
            if not told:
                self.app.status(self._title(self.session.instrument), "info")
        self._select(index, reveal=True)

    def check_and_next(self):
        """Mark the selected item as compared with the source, then go to
        the next one with a note; after the last of them to the next that was
        not compared."""
        if self.selected is None:
            self.next_attention()
            return
        self.session.mark_reviewed(self.selected, True)
        noted = self._next_open()
        spot = noted or self._next_uncompared()
        if noted is None:
            self._notes_done()
        if spot is not None:
            self._show_item(*spot, told=noted is None)
        else:
            self._changed()

    def step_item(self, delta: int):
        """The next (+1) or previous (-1) item of the list as shown."""
        visible = self._visible()
        if not visible:
            return
        if self.selected in visible:
            position = visible.index(self.selected) + delta
            if not 0 <= position < len(visible):
                self._step_part(delta)
                return
            target = visible[position]
        else:
            target = visible[0] if delta > 0 else visible[-1]
        self._select(target, reveal=True)

    def _step_part(self, delta: int) -> None:
        """Past the last item of a part: the first one of the next part."""
        at = self.parts.index(self.chosen)
        for part in self.parts[at + 1:] if delta > 0 else self.parts[:at][::-1]:
            shown = (self._attention(part) if self.filter == "attention" else
                     range(len(self.session.instruments[part].questions)))
            if shown:
                self._show_item(part, shown[0 if delta > 0 else -1])
                return

    def shortcut(self, e) -> bool:
        """Keys of the items step, routed here by the shell (only while the
        items step is shown): F8 / Shift+F8 the next / previous item that
        needs attention, F9 mark checked and go on, Alt+↓ / Alt+↑ the next /
        previous item. None of them types or edits text."""
        if (self.busy or self.step != "items" or self.session.instrument is None
                or self.chosen is None):
            return False
        key = (getattr(e, "key", "") or "").upper()
        ctrl, alt, shift = bool(e.ctrl), bool(e.alt), bool(e.shift)
        if key == "F8" and not ctrl and not alt:
            self.next_attention(backwards=shift)
        elif key == "F9" and not (ctrl or alt or shift):
            self.check_and_next()
        elif alt and not ctrl and not shift and key in ("ARROW DOWN", "ARROW UP"):
            self.step_item(1 if key == "ARROW DOWN" else -1)
        else:
            return False
        return True

    def _reveal(self, index: int) -> None:
        """Bring item ``index`` into sight, the first one of a part with the
        heading of the part."""
        begins = len(self.parts) > 1 and self._visible()[:1] == [index]
        self.app.reveal(f"imp-part-{self.chosen}" if begins else f"imp-row-{index}")

    def _step_confirm(self) -> ft.Control:
        """Step 4: the researcher's independent confirmations. For parts that
        are taken together each is given once, for all of them."""
        ui, s = self.app.ui, self.session
        status = self._status()
        count_fact = next((f for f in s.facts if f[0] in ("count_match", "count_mismatch")), None)
        controls: list[ft.Control] = [
            *(self._parts_taken() if len(self.parts) > 1 else []),
            self._reconciliation(),
            wc.check_line(ui, ui.t("imp.check_version"), self._confirmed("version"),
                          on_change=lambda e: self._check("version", e.control.value),
                          data="imp-check-version"),
            wc.check_line(ui, ui.t("imp.check_rights"), self._confirmed("rights"),
                          on_change=lambda e: self._check("rights", e.control.value),
                          data="imp-check-rights"),
            wc.caption(ui, ui.t("imp.check_rights_by")),
            *[notice for i in self.parts for notice in
              (*self._missing_notice(i), *self._plain_notice(i))],
            wc.check_line(ui, ui.t("imp.check_items"), self._confirmed("items"),
                          on_change=lambda e: self._check("items", e.control.value),
                          data="imp-check-items"),
            wc.caption(ui, self.fact_text(*count_fact) if count_fact else ui.t("imp.no_count")),
        ]
        for done, label in ((status["scale"], self._step_label("scale", status)),
                            (status["items"], self._step_label("items", status))):
            controls.append(ft.Row([
                ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE if done else ft.Icons.PENDING_OUTLINED,
                        color=ui.p.success if done else ui.p.warning, size=18),
                wc.text(ui, label)], spacing=tk.SPACE_2))
        keys = self._blockers()
        if keys:
            controls.append(wc.notice(ui, "\n".join("• " + self.blocker_text(*k) for k in keys),
                                      "warning", title=ui.t("imp.blocked", reason="").rstrip(": "),
                                      data="imp-blockers"))
        else:
            controls.append(wc.notice(ui, ui.t("imp.ready"), "success", data="imp-ready"))
        return wc.card(ui, controls, title=ui.t("imp.step.confirm"), data="imp-checklist")

    def _reconciliation(self) -> ft.Control:
        """From what was read to what goes into the questionnaire, and how much
        of it the researcher has compared. The first and the last item stand
        here, because one that is missing there leaves no gap."""
        ui, counts = self.app.ui, self._counts()

        def row(name: str, count: int, *, sign: str = "", strong: bool = False,
                tone: str | None = None) -> ft.Control:
            weight = ft.FontWeight.W_600 if strong else None
            color = getattr(ui.p, tone) if tone else None
            return ft.Row([
                ft.Container(wc.text(ui, sign, tk.TYPE_BODY, weight=weight), width=14),
                ft.Container(wc.text(ui, str(count), tk.TYPE_BODY, weight=weight, color=color), width=34),
                ft.Container(wc.text(ui, ui.t(f"imp.sum.{name}"), tk.TYPE_BODY, weight=weight,
                                     color=color), expand=True)],
                spacing=tk.SPACE_1, vertical_alignment=ft.CrossAxisAlignment.START,
                data=f"imp-sum-{name}")

        made = [row("read", counts.read), row("left_out", counts.left_out, sign="−"),
                row("added", counts.added, sign="+"), row("taken", counts.taken, sign="=", strong=True)]
        open_ones = counts.taken - counts.compared
        state = [row("compared", counts.compared),
                 row("not_compared", open_ones, tone="warning" if open_ones else None),
                 *([row("to_check", counts.to_check, tone="warning")] if counts.to_check else []),
                 *([row("missing", counts.missing, tone="warning")] if counts.missing else []),
                 *([row("absent", counts.absent)] if counts.absent else []),
                 *([row("unnumbered", counts.unnumbered, tone="warning")] if counts.unnumbered else [])]
        ends = []
        for part in self.parts:
            form = self.session.instruments[part]
            for name, item in (("first", form.questions[0]), ("last", form.questions[-1])):
                at = 0 if name == "first" else len(form.questions) - 1
                where = self._where(part, at)
                ends.append(wc.caption(ui, f"{ui.t(f'imp.ends.{name}')}{f' ({where})' if where else ''}: "
                                           + titled(item, item.question.get("prompt", "")),
                                       max_lines=1, data=f"imp-ends-{name}-{part}"))
        return ft.Column([
            wc.text(ui, ui.t("imp.sum.title"), tk.TYPE_LABEL, weight=ft.FontWeight.W_600),
            ft.ResponsiveRow([ft.Column(made, spacing=2, col={"xs": 12, "md": 6}),
                              ft.Column(state, spacing=2, col={"xs": 12, "md": 6})],
                             run_spacing=tk.SPACE_2),
            wc.caption(ui, ui.t("imp.sum.hint")),
            wc.caption(ui, ui.t("imp.ends.hint")), *ends,
            ft.Row([wc.button(ui, ui.t("imp.add"), lambda e: self.open_adding(), kind="quiet",
                              dense=True, icon=ft.Icons.ADD, data="imp-ends-add")]),
        ], spacing=tk.SPACE_1, data="imp-reconciliation")

    def _missing_notice(self, part: int) -> list[ft.Control]:
        """The numbers that are missing in a form, and the way to add them."""
        from added_items import missing_numbers
        from scientific_survey_import import missing_items_banner

        ui, form = self.app.ui, self.session.instruments[part]
        missing = missing_items_banner(form)
        if not missing:
            return []
        several = len(self.parts) > 1

        def add(number: int) -> None:
            self._switch(part)
            self.open_adding(number)

        said = self.words(missing)
        return [wc.notice(ui, f"{self._title(form)}: {said}" if several else said, "warning",
                          data=f"imp-missing-items-{part}" if several else "imp-missing-items",
                          actions=[wc.button(
                              ui, ui.t("imp.gap.add_number",
                                       number=missing_name(form.questions, number)),
                              lambda e, n=number: add(n), icon=ft.Icons.ADD,
                              data=f"imp-missing-add-{part}-{number}" if several
                              else f"imp-missing-add-{number}")
                              for number in missing_numbers(form)[:3]])]

    def _parts_taken(self) -> list[ft.Control]:
        """The parts that become one questionnaire, what is open in each, and
        what the draft makes of them."""
        ui, rows = self.app.ui, []
        for page, index in enumerate(self.parts, 1):
            status, form = self._status_of(index), self.session.instruments[index]
            step = "scale" if not status["scale"] else "items"
            done = status["scale"] and status["items"] and not status["attention"]
            said = [count_text(ui.language, status["total"], "items")]
            if not status["scale"]:
                said.append(ui.t("imp.part.scale_open"))
            if status["missing"]:
                said.append(ui.t("imp.status.missing", count=status["missing"]))
            if status["attention"]:
                said.append(ui.t("imp.status.attention", count=status["attention"]))
            rows.append(ft.Row([
                ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE if done else ft.Icons.PENDING_OUTLINED,
                        color=ui.p.success if done else ui.p.warning, size=18),
                ft.Container(wc.text(ui, f"{ui.t('q.page', number=page)} · {self._title(form)}",
                                     max_lines=2), expand=True),
                wc.caption(ui, " · ".join(said)),
                *([] if done else [wc.button(
                    ui, ui.t("imp.part.open"), lambda e, i=index, to=step: self._open_part(i, to),
                    kind="quiet", dense=True, data=f"imp-part-open-{index}")])],
                spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                data=f"imp-part-taken-{index}"))
        return [ft.Column([wc.text(ui, ui.t("imp.parts.title"), tk.TYPE_LABEL,
                                   weight=ft.FontWeight.W_600), *rows,
                           wc.caption(ui, ui.t("imp.parts.pages"))],
                          spacing=tk.SPACE_1, data="imp-parts-taken")]

    def _select(self, index: int, *, keep_in_place: bool = False, reveal: bool = False):
        """Open item ``index``. A row clicked below the open editor stays under
        the pointer: that editor closes above it, so the page scrolls up by the
        editor's height (without this the row jumped up by ~560 px). Keys and
        "next item" bring the item into view instead."""
        previous, was_items = self.selected, self.step == "items"
        self.selected, self.adding = index, None
        self.step = "items"
        row = self.session.instrument.questions[index]
        # The source follows the item.
        self.page_number = self.session.place_of(self.session.instrument_index, index) or self.page_number
        self._show_place = True
        self.list_page = self._page_of(index)
        self._changed()
        if reveal:
            self._reveal(index)
        elif (keep_in_place and was_items and previous is not None and previous < index
                and self._editor_height):
            self.app.scroll_page(-(self._editor_height + tk.SPACE_1))

    def _reviewed(self, index: int, value: bool):
        self.session.mark_reviewed(index, bool(value))
        self._changed()

    def _wording(self, prompt: str):
        index = self.selected
        if index is None:
            return
        try:
            self.session.correct_wording(index, prompt or "")
        except Exception as error:
            self.app.status(self.words.reason(error), "danger")
            self.app.render()
            return
        self._typed.pop(index, None)
        self._log({"do": "wording", "index": index, "prompt": prompt or ""})
        self.app.status(self.app.t("imp.wording_applied",
                                   number=shown_number(self.session.instrument.questions[index])),
                        "success")
        self._changed()

    def _scale_card(self, scheme) -> ft.Control:
        ui, s = self.app.ui, self.session
        edits = self.scale_edits.setdefault(scheme.id, {
            "labels": list(scheme.labels), "codes": [c or "" for c in scheme.codes]
            if scheme.codes else [""] * scheme.size,
            "reverse": numbers_text(s.instrument.questions, scheme.reverse_items),
            "structure": scheme.structure_confirmed, "numeric": scheme.codes_confirmed,
            "reverse_ok": scheme.reverse_confirmed,
        })
        linked = s.linked(scheme.id)
        state = ("success" if scheme.structure_confirmed else "warning")
        fields = []
        for k in range(scheme.size):
            fields.append(ft.Row([
                wc.text_field(ui, f"{ui.t('imp.scale_labels')} {k + 1}", edits["labels"][k],
                              width=240, on_change=lambda e, i=k: edits["labels"].__setitem__(
                                  i, e.control.value or ""), data=f"scale-{scheme.id}-label-{k}"),
                wc.text_field(ui, f"{ui.t('imp.scale_codes')} {k + 1}",
                              str(edits["codes"][k] or ""), width=150,
                              on_change=lambda e, i=k: edits["codes"].__setitem__(
                                  i, e.control.value or ""), data=f"scale-{scheme.id}-code-{k}"),
            ], wrap=True, spacing=tk.SPACE_2))
        from dropped_items import said_now

        known = [said_now(s.instrument, issue) for issue in scheme.issues]
        issues = [wc.caption(ui, "• " + self._words_of(s.instrument, issue),
                             data=f"scale-{scheme.id}-issue-{k}")
                  for k, issue in enumerate((*filter(None, known), *scheme.label_problems()))]
        error = self.scale_errors.get(scheme.id)
        return wc.card(ui, [
            ft.Row([wc.chip(ui, ui.t("imp.scale_items", count=len(linked)), state,
                            icon=ft.Icons.LINK),
                    wc.caption(ui, self._stated(scheme))], wrap=True,
                   spacing=tk.SPACE_2),
            *fields, *issues,
            wc.text_field(ui, ui.t("imp.reverse_items"), edits["reverse"], width=320,
                          on_change=lambda e: edits.__setitem__("reverse", e.control.value or "")),
            wc.check_line(ui, ui.t("imp.confirm_structure"), edits["structure"],
                          on_change=lambda e: edits.__setitem__("structure", bool(e.control.value)),
                          data=f"scale-{scheme.id}-structure"),
            wc.check_line(ui, ui.t("imp.confirm_codes"), edits["numeric"],
                          on_change=lambda e: edits.__setitem__("numeric", bool(e.control.value)),
                          data=f"scale-{scheme.id}-numeric"),
            wc.check_line(ui, ui.t("imp.confirm_reverse"), edits["reverse_ok"],
                          on_change=lambda e: edits.__setitem__("reverse_ok", bool(e.control.value)),
                          data=f"scale-{scheme.id}-reverse"),
            *([wc.notice(ui, self.words.reason(error), "danger",
                         data=f"scale-{scheme.id}-error")] if error else []),
            ft.Row([
                wc.button(ui, ui.t("imp.apply_scale"), lambda e: self._apply_scale(scheme.id),
                          kind="primary", data=f"scale-{scheme.id}-apply"),
                wc.button(ui, ui.t("imp.not_shared"), lambda e: self._not_shared(scheme.id),
                          kind="quiet"),
            ], wrap=True, spacing=tk.SPACE_2),
        ], title=scale_name(scheme), padding=tk.SPACE_4, data=f"scale-{scheme.id}")

    def apply_scale(self, scheme_id: str, *, structure=True, numeric=False, reverse=False):
        """Programmatic equivalent of the scale card (used by tests)."""
        edits = self.scale_edits.get(scheme_id) or {}
        scheme = next(x for x in self.session.instrument.schemes if x.id == scheme_id)
        labels = edits.get("labels", list(scheme.labels))
        codes = edits.get("codes", list(scheme.codes) if scheme.codes else [""] * scheme.size)
        rows = self.session.instrument.questions
        reverse_items = numbers_from(rows, str(edits.get("reverse", numbers_text(
            rows, scheme.reverse_items))))
        self.session.review_scale(scheme_id, labels=labels, codes=codes,
                                  reverse_items=reverse_items, structure=structure,
                                  numeric=numeric, reverse=reverse)
        self.scale_edits.pop(scheme_id, None)
        # Kept exactly as the researcher applied it (replayed on restore).
        reviewed = next(x for x in self.session.instrument.schemes if x.id == scheme_id)
        self._log({"do": "scale", "scheme": scheme_id, "labels": list(reviewed.labels),
                   "codes": [c or "" for c in reviewed.codes],
                   "reverse_items": list(reviewed.reverse_items),
                   "structure": reviewed.structure_confirmed,
                   "numeric": reviewed.codes_confirmed, "reverse": reviewed.reverse_confirmed})
        self._changed(render=False)

    def _apply_scale(self, scheme_id: str):
        edits = self.scale_edits.get(scheme_id, {})
        try:
            self.apply_scale(scheme_id, structure=edits.get("structure", False),
                             numeric=edits.get("numeric", False),
                             reverse=edits.get("reverse_ok", False))
            self.scale_errors.pop(scheme_id, None)
            self.app.status(self.app.t("imp.scale_applied",
                                       count=len(self.session.linked(scheme_id))), "success")
        except (ValueError, KeyError) as error:
            self.scale_errors[scheme_id] = message(error)
            self.app.status(self.words.reason(error), "danger")
        self.app.render()

    def _not_shared(self, scheme_id: str):
        try:
            self.session.not_shared(scheme_id)
            self.scale_edits.pop(scheme_id, None)
            self.scale_errors.pop(scheme_id, None)
            self._log({"do": "not_shared", "scheme": scheme_id})
            self._changed(render=False)
        except (ValueError, KeyError) as error:
            self.scale_errors[scheme_id] = message(error)
            self.app.status(self.words.reason(error), "danger")
        self.app.render()

    # --------------------------------------------------------- confirm
    def _check(self, key: str, value: bool):
        """One confirmation, for everything that is taken."""
        for part in self.parts:
            if part != self.chosen:
                self.forms_progress.setdefault(part, FormProgress()).checks[key] = bool(value)
        self.session.checks[key] = bool(value)
        self._changed()

    def _finished(self) -> None:
        """The draft was created: its review session is no longer kept."""
        if self.sha:
            self.store.remove(self.sha)

    def create_draft(self) -> list[dict]:
        questions = self._draft_questions()
        self._open_draft(questions)
        return questions

    def _draft_questions(self) -> list[dict]:
        """The questions of what is taken; raises while something is open."""
        if len(self.parts) < 2 and self.chosen is not None:
            return self.session.draft()
        if open_ones := self._blockers():
            raise ValueError(self.blocker_text(*open_ones[0]))
        return self.session.joined_draft()

    def _open_draft(self, questions: list[dict]) -> None:
        """The questions as a draft that knows its source: the instrument, the
        document by its fingerprint, how it was read, and what the researcher
        confirmed (docs D45)."""
        from scientific_survey_import import DEFAULT_SECTION

        s, title = self.session, self._name()
        forms = [s.instruments[i] for i in self.parts]
        section = self.words(DEFAULT_SECTION)
        self.app.pages["questionnaires"].load_draft(
            [{**q, "section": section} if q.get("section") == DEFAULT_SECTION else q
             for q in questions], title=title, origin=f"{s.filename} · {title}",
            about={"source": {
                "instrument": title, "file": s.filename, "sha256": self.sha or "",
                **({"parts": [self._title(form) for form in forms]} if len(forms) > 1 else {}),
                "pages": [] if s.is_word else sorted({
                    row.page for form in forms for row in form.questions if row.page}),
                "read": s.evidence_source,
                "ocr_language": (self.ocr_language or "") if s.ocr_pages_used else "",
                "items": self._counts().record(),
                "confirmed": sorted(key for key in CONFIRMATIONS if self._confirmed(key)),
                "confirmed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}})
        self._finished()

    def _create_draft(self, e=None):
        if self.chosen is None:
            self.app.status(self.blocker_text("choose_form", {}), "danger")
            self.app.render()
            return
        try:
            questions = self._draft_questions()
        except ValueError as error:
            self.app.status(self.app.t("imp.blocked", reason=self.words.reason(error)), "danger")
            self.app.render()
            return

        def replace():
            self._open_draft(questions)
            self.app.status(self.app.t("imp.draft_created", count=len(questions)), "success")
            self.app.navigate("questionnaires")

        self.app.pages["questionnaires"].confirm_replace(self._name(), len(questions), replace)
