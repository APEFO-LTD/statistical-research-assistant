"""The import page says what the importer noted in its own language (docs D49).

1. Every text the importer can put on the page has a translation: its source
   is read here, so a new note without one fails.
2. The review keeps the English texts, and the page shows them in Latvian and
   Russian: numbers and the words of the document as they are.
3. What the page says stays true while the researcher works: a scale is no
   longer "proposed" once it is confirmed, and a gap in the item numbers can
   be confirmed instead of blocking the draft with no way out.

Synthetic, invented documents only.
"""

from __future__ import annotations

import ast
import io
from pathlib import Path
import re
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402

import synthetic_documents as sd  # noqa: E402
import table_questionnaires as tq  # noqa: E402
from import_session import ImportSession  # noqa: E402
from import_wording import SENTENCES, TITLES, WORDS, import_wording  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

FIELD = "\0"
# Where the importer writes what the import page shows. In the last modules
# most texts are of the classic interface: only the named functions are read.
SOURCES: dict[str, tuple[str, ...]] = {
    "scientific_survey_import": (), "shared_scales": (), "repeated_choices": (),
    "table_forms": (), "form_parts": (), "ocr_table_rows": (), "scoring_evidence": (),
    "added_items": (), "dropped_items": (), "item_levels": (), "plain_questions": (), "word_text": (),
    "visual_survey_review": (
        "pdf_page_count", "render_pdf_page", "_render_pdf_page", "_word_text",
        "_visual_word_lines", "render_word_structure", "_check_ocr_input", "_run_ocr",
        "recognize_page_layout", "ocr_scientific_pdf"),
    "ocr_runtime": ("resolve_tesseract", "run_tesseract"),
    "ocr_layout": ("parse_tesseract_tsv",),
}
# Texts in those places that never reach the import page.
ELSEWHERE: dict[str, tuple[str, ...]] = {
    "notes of a whole document (review.warnings); the page has its own facts": (
        "Unvalidated source: check instrument name/version, rights, translation, item wording, "
        "scoring and respondent consent",
        "Image-backed content on PDF page(s",
        "may include table questions the text layer does not contain; read those pages with "
        "local OCR and compare them with the source",
        "Answer choices printed after every item were recognized",
        "choices each); item numbers were joined with their prompts",
        "Verify against the source", "Non-item material", "numbered line(s) on page(s",
        "look like bibliography references, not questions, and were not imported",
        "different candidate instruments", "line(s) that look like items are in no form (page(s",
        "check them against the source",
        "Select ONE instrument/version; never merge them automatically",
        "Local OCR text may contain substitutions, missing rows or incorrect item boundaries",
        "Compare EVERY question to the rendered source before approving version, scoring or "
        "publishing", "Results were processed locally",
        "No numbered question lines were recognized; only response-matrix proposals are "
        "available", "Verify them manually"),
    "why no form was found; the page says impblock.no_instrument": (
        "No numbered questions found: the",
        "numbered lines look like references (a bibliography), not questionnaire items",
        "No numbered questions found: the numbered line looks like a reference (a bibliography "
        "entry), not a questionnaire item", "Image-backed page(s",
        "may hold the questionnaire; read them with local OCR",
        "No numbered questions found in selectable text",
        "Image-only forms need OCR and manual review"),
    "notes about scoring, for the classic interface": (
        "The source scores some items as",
        "minus the circled number (reverse keying); confirm it before applying",
        "Scoring text refers to items outside this candidate; reverse-key proposal has been "
        "suppressed",
        "Reverse coding is mentioned but could not be bound safely to item numbers; review the "
        "original",
        "Source discusses a transformed index; verify the formula and version manually, do not "
        "infer cutoffs",
        "Marked binary items may indicate keyed answers; keying is not applied — use the "
        "official manual",
        "that were not found in this instrument", "Lists an item more than once",
        "values but lists", "Read by OCR only — compare the item list with the source page",
        "This candidate has no documented scoring groups", "Unknown scoring group",
        "was read by OCR only; compare it with the source page first",
        "Confirm the numeric codes of the shared scale before approving"),
    "flags, counts and banners of the classic interface": (
        "candidate items in", "The document text states no item count, so the count cannot be "
        "checked against it; compare the list with the source", "the document text states",
        "but the document text states",
        "items; compare the list with the source before importing",
        "questions use an unverified", "Review and confirm the response scale before importing",
        "item number inferred from order", "answer choices differ from the common scale",
        "prompt joined from", "check this number", "check this number: OCR read",
        "check this number: no readable number", "answer-area marks left out of the wording",
        "linked questions (items", "reverse scoring confirmed"),
    "refused before the page asks for it, or by another page": (
        "Choose a PDF, DOCX or legacy DOC questionnaire",
        "No item numbers are missing from this candidate",
        "Confirm numeric response codes before applying reverse keys",
        "Choose 1–20 valid PDF pages for local OCR", "Rotation must be 0, 90, 180 or 270 degrees",
        "Unsupported OCR language selection", "Page scale must be between 0.5 and 3",
        "PDF page outside the permitted range", "Document page unavailable",
        "OCR timeout must be 1–600 seconds", "OCR page number must be a positive integer"),
}
# Texts of the table that a library writes; the tests below open such files.
LIBRARIES = ("Failed to load document (PDFium:", "File is not a zip file",
             "There is no item named '", "Maximum {what:own} reached:")


def _joined(node: ast.AST) -> str | None:
    """The text an expression writes, with :data:`FIELD` where a value stands."""
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else None
    if isinstance(node, ast.JoinedStr):
        return "".join(part.value if isinstance(part, ast.Constant) else FIELD
                       for part in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _joined(node.left), _joined(node.right)
        if left is None and right is None:
            return None
        return (FIELD if left is None else left) + (FIELD if right is None else right)
    return None


def written_by(module: str, functions: tuple[str, ...] = ()) -> list[str]:
    """Every text in the source of ``module`` (or of some of its functions),
    but its documentation and its patterns."""
    tree = ast.parse((ROOT / f"{module}.py").read_text(encoding="utf-8"))
    roots = [tree] if not functions else [node for node in ast.walk(tree) if isinstance(
        node, ast.FunctionDef) and node.name in functions]
    if functions and {node.name for node in roots} != set(functions):
        raise AssertionError(f"{module} has no {set(functions) - {n.name for n in roots}}")
    nodes = [node for root in roots for node in ast.walk(root)]
    left = {id(node.value) for node in nodes if isinstance(node, ast.Expr)}
    for node in nodes:
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and \
                isinstance(node.func.value, ast.Name) and node.func.value.id == "re":
            left |= {id(inner) for argument in node.args for inner in ast.walk(argument)}
        elif isinstance(node, ast.BinOp) and _joined(node) is not None:
            left |= {id(node.left), id(node.right)}
        elif isinstance(node, ast.JoinedStr):
            left |= {id(part) for part in node.values if isinstance(part, ast.Constant)}
        elif isinstance(node, ast.Assign) and any(
                getattr(target, "id", "") in ("__all__", "VALID_HEADINGS", "_NOUN", "_WORDS")
                for target in node.targets):
            left |= {id(inner) for inner in ast.walk(node)}
    return [text for node in nodes if id(node) not in left
            for text in [_joined(node)] if text is not None]


def pieces(text: str) -> list[str]:
    """The parts of a text between its fields that say something: at least
    three words, and no name such as ``pdf_text_layer``."""
    found = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        for piece in sentence.split(FIELD):
            piece = piece.strip(" .,;:()“”—–")
            if " " in piece and len(re.findall(r"[A-Za-z]{2,}", piece)) >= 3 \
                    and "\\" not in piece and "?:" not in piece:
                found.append(piece)
    return found


class TableTests(unittest.TestCase):
    """The phrase table against the source of the importer."""

    @classmethod
    def setUpClass(cls):
        cls.known = [re.sub(r"\{[^{}]*\}", FIELD, text) for text in (*SENTENCES, *TITLES)]
        cls.written = {module: written_by(module, functions)
                       for module, functions in SOURCES.items()}

    def test_every_text_of_the_importer_has_a_translation(self):
        elsewhere = {text for texts in ELSEWHERE.values() for text in texts}
        missing, met = [], set()
        for module, texts in self.written.items():
            for piece in [piece for text in texts for piece in pieces(text)]:
                if piece in elsewhere:
                    met.add(piece)
                elif not any(piece in text for text in self.known):
                    missing.append(f"{module}: {piece}")
        self.assertEqual(missing, [], "add them to import_wording.SENTENCES, or here to ELSEWHERE")
        self.assertEqual(elsewhere - met, set(), "these are written nowhere any more")

    def test_a_new_note_would_be_found(self):
        """The check above sees a text however it is put together."""
        source = ("def note(rows, page):\n    '''Not this text at all.'''\n"
                  "    rows.append('A new note about ' + str(page) + ' of the document')\n"
                  "    rows.append(f'Another new note on page {page} here')\n")
        with mock.patch.object(Path, "read_text", return_value=source):
            texts = written_by("anything")
        self.assertEqual([piece for text in texts for piece in pieces(text)],
                         ["A new note about", "of the document", "Another new note on page"])

    def test_the_table_holds_no_text_that_is_written_nowhere(self):
        from scientific_survey_import import VALID_HEADINGS

        everywhere = " ".join([" ".join(text.split()) for module in (
            *SOURCES, "import_session", "survey_storage", "survey_rules") for text in written_by(module)]
            + [title for _, title in VALID_HEADINGS])
        gone = []
        for source in (*SENTENCES, *TITLES):
            if source.startswith(LIBRARIES):
                continue
            for piece in re.split(r"\{[^{}]*\}|[“”():;,]", source):
                words = piece.split()
                # A text can be put together inside a piece: three words in a row are enough.
                if len(words) >= 3 and not any(" ".join(words[k:k + 3]) in everywhere
                                               for k in range(len(words) - 2)):
                    gone.append(source)
        self.assertEqual(list(dict.fromkeys(gone)), [])

    def test_each_translation_is_complete(self):
        for source, texts in {**SENTENCES, **TITLES}.items():
            with self.subTest(source=source):
                shown, latvian, russian = texts if len(texts) == 3 else (source, *texts)
                fields = set(re.findall(r"\{(\w+)", shown))
                self.assertLessEqual(fields, set(re.findall(r"\{(\w+)", source)))
                for text in (latvian, russian):
                    self.assertEqual(set(re.findall(r"\{(\w+)\}", text)), fields)
                self.assertRegex(russian, "[а-яё]")
                self.assertNotRegex(latvian, "[а-яё]")
                for quote in "“”":
                    self.assertNotIn(quote, russian, "Russian quotes are « and »")

    def test_the_words_for_where_a_form_documents_its_answers(self):
        """A form with its answers after every item said "item_block"."""
        from import_wording import evidence_text

        for language, text in (("en", "answers printed after every item"),
                               ("lv", "atbildes, kas iespiestas pēc katra jautājuma"),
                               ("ru", "ответы, напечатанные после каждого пункта")):
            self.assertEqual(evidence_text(language, "item_block"), text)
            self.assertNotRegex(evidence_text(language, "item_block+header+matrix"), "[a-z]_[a-z]")

    def test_the_table_of_words_has_the_two_kinds_of_binary_answers(self):
        from binary_responses import FORMAT_LABELS

        self.assertEqual(set(WORDS["binary"]), set(FORMAT_LABELS.values()))


class SentenceTests(unittest.TestCase):
    def test_a_note_keeps_its_numbers_and_the_words_of_the_document(self):
        note = ("Binary answers True / False (Jā / Nē) from the shared header “Nr. Apgalvojums "
                "Jā Nē” on page 3; labels kept as printed, no codes assigned.")
        self.assertEqual(
            import_wording("ru")(note),
            "Два ответа Верно / Неверно (Jā / Nē) взяты из заголовка «Nr. Apgalvojums Jā Nē» на "
            "странице 3. Подписи оставлены как напечатаны; коды не назначены.")
        self.assertEqual(
            import_wording("lv")(note),
            "Divas atbildes Patiesi / Nepatiesi (Jā / Nē) ir no galvenes “Nr. Apgalvojums Jā Nē” "
            "3. lappusē. Etiķetes atstātas, kā iespiestas; kodi nav piešķirti.")

    def test_labels_with_brackets_and_full_stops_are_the_documents(self):
        words = import_wording("ru")
        self.assertEqual(
            words("Shared scale s2 (Never (0) / Rarely. (1) / Often; daily) from header+matrix "
                  "evidence on page 4 — proposed, not verified."),
            "Предложена общая шкала: Never (0) / Rarely. (1) / Often; daily (строка заголовка "
            "таблицы + столбцы ответов таблицы, страница 4). Вы её ещё не подтвердили.")

    def test_a_note_about_several_items_says_each_of_them(self):
        words = import_wording("lv")
        self.assertEqual(
            words("Printed answer choices differ on item(s) 4, 7 (item 4: choice 1 reads “Nekad?” "
                  "(OCR variant of “Nekad”); item 7: only 3 of 4 answer choices were found "
                  "(missing 4)); check them on the source page before confirming."),
            "Iespiestās atbildes atšķiras jautājumos 4, 7 (jautājums 4: atbildi 1 OCR nolasīja kā "
            "“Nekad?”, nevis “Nekad”; jautājums 7: atrasto atbilžu skaits: 3 no 4 (trūkst 4)); "
            "pirms apstiprināšanas pārbaudiet tās avota lappusē.")

    def test_what_is_not_recognised_stays_english_as_a_whole(self):
        words = import_wording("ru")
        strange = "A sentence that nobody has translated yet."
        self.assertEqual(words(strange), strange)
        self.assertIn(strange, words.unknown)
        self.assertEqual(words("Edited manually; verify against source. " + strange),
                         "Исправлено вручную; сверьте с источником. " + strange)
        # A cell of a table in a note is no table of results.
        row = "Something new | about a row of cells"
        self.assertEqual(words(row), row)
        self.assertIn(row, words.unknown)

    def test_english_without_the_names_only_the_program_knows(self):
        words = import_wording("en")
        self.assertEqual(
            words("Linked to matrix pdf_text_layer-p1 row r7; shared scale s1 proposed, not "
                  "verified."),
            "Read from a row of a table. A shared scale is proposed; you have not confirmed it "
            "yet.")
        same = "Prompt joined from 3 wrapped source lines."
        self.assertEqual(words(same), same)

    def test_a_reason_after_a_colon(self):
        words = import_wording("ru")
        self.assertEqual(words.reason(ValueError("Keep one label per category.")),
                         "Каждому ответу нужна одна подпись.")
        self.assertEqual(words.reason(KeyError("Select a detected response scale.")),
                         "Выберите найденную шкалу ответов.", "a KeyError puts quotes around it")
        # The session cuts the full stop of a reason that stands in brackets.
        self.assertEqual(words.reason("Local OCR exceeded its time limit"),
                         "распознавание заняло слишком много времени")
        self.assertEqual(
            words.reason("TESSERACT_CMD is set but does not point to an executable: C:\\ocr\\t.exe "
                         "Alternatively select a document with a text layer."),
            "TESSERACT_CMD не указывает на программу: C:\\ocr\\t.exe. Или выберите документ, текст "
            "которого можно выделить.")

    def test_only_what_the_importer_added_to_a_title_is_translated(self):
        words = import_wording("ru")
        self.assertEqual(words.title("Perceived Stress Scale — version unverified"),
                         "Perceived Stress Scale — версия не проверена")
        self.assertEqual(words.title("UCLA Loneliness Scale — short questionnaire (version "
                                     "unverified)"),
                         "UCLA Loneliness Scale — краткая форма (версия не проверена)")
        self.assertEqual(words.title("wave 2 — part 3", "wave 2.pdf"), "wave 2 — часть 3")
        for own in ("Burnout Form — part 2", "My Scale — original", "Опросник — version unverified"):
            self.assertEqual(words.title(own, "wave 2.pdf"), own, "printed in the document")
        self.assertEqual(words.unknown.get("Differential Loneliness Scale", "not met"), "not met")
        self.assertEqual(words.title("Differential Loneliness Scale"),
                         "Differential Loneliness Scale")

    def test_the_picture_of_a_word_document_says_in_the_language_what_it_is(self):
        import visual_survey_review as vsr

        for language, first in (("lv", "Word dokumenta teksts, 1. daļa no "),
                                ("ru", "Текст документа Word, часть 1 из ")):
            words, written = import_wording(language), []
            document = sd.true_false_docx()
            picture = vsr.render_word_structure(
                document, ".docx", 1, words=lambda text: written.append(words(text)) or written[-1])
            self.assertTrue(picture.startswith(b"\x89PNG"))
            self.assertEqual(len(written), 2, "one line above the text and one below")
            self.assertTrue(written[0].startswith(first), written)
            self.assertNotRegex(written[1], "segment")
        self.assertEqual(vsr.render_word_structure(document, ".docx", 1),
                         vsr.render_document_page(document, "a.docx", 1),
                         "the classic interface draws what it drew")


class DocumentTests(unittest.TestCase):
    """What the importer writes for whole documents."""

    @staticmethod
    def tables() -> dict[str, bytes]:
        """Questionnaires that are tables (docs D53), with what is no item in
        them and with what the importer cannot tell."""
        said = tq.STATEMENTS["ru"]
        rows = [tq.Heading("Дома"), *said[:5], tq.Heading("В пути"), "Чай", *said[5:], tq.Total("Сумма баллов")]
        narrow = ("Unimportant", "Extraordinarily important", "Important", "Unimportant too")
        twice = tq.table("en", labels=("Low", "High") * 2, cells=("",) * 4)
        return {
            "table.pdf": tq.as_pdf(tq.form("ru", rows=rows, cells=("",) * 4)),
            "table.docx": tq.as_docx(tq.form("ru", rows=rows, cells=("□",) * 4), spans=True),
            "narrow.pdf": tq.as_pdf([tq.Block("text", "Unimportant or extraordinarily important?"),
                                     tq.table("en", labels=narrow)], size=12),
            "twice.docx": tq.as_docx([twice]), "codes.docx": tq.as_docx([tq.table("en", labels=("",) * 4)]),
            "odd.docx": tq.as_docx([tq.table("en", rows=[*tq.STATEMENTS["en"][:4], tq.Heading(
                "What stands in this row has no answers, and it is a sentence.")])])}

    def test_nothing_of_the_synthetic_documents_stays_english(self):
        documents = {
            "coping.pdf": sd.coping_text_pdf(missing=(14,)),
            "coping_ru.pdf": sd.coping_text_pdf(language="ru"), "coping.docx": sd.coping_docx(),
            "connectedness.pdf": sd.connectedness_text_pdf(coded=False),
            "connectedness.docx": sd.connectedness_docx(),
            "habits.pdf": sd.true_false_text_pdf(), "habits.docx": sd.true_false_docx(),
            "weekly.pdf": sd.matrix_text_pdf(), "weekly.docx": sd.docx_matrix(),
            "strain.pdf": sd.numbered_items_pdf(30, references=True),
            "gaps.pdf": sd.numbered_items_pdf(30, unprinted=(7, 30)),
            **self.tables(),
        }
        texts: dict[str, None] = {}
        for name, binary in documents.items():
            session = ImportSession()
            session.open(binary, name)
            self.assertTrue(session.instruments, name)
            for form in session.instruments:
                texts.update(dict.fromkeys(form.warnings))
                texts.update({note: None for row in form.questions for note in row.notes})
                texts.update({problem: None for scheme in form.schemes
                              for problem in (*scheme.issues, *scheme.label_problems())})
        self.assertGreater(len(texts), 30)
        numbers = lambda text: sorted(re.findall(r"\d+", text))  # noqa: E731
        for language in ("lv", "ru"):
            words = import_wording(language)
            for text in texts:
                shown = words(text)
                self.assertNotIn(text, words.unknown)
                self.assertNotEqual(shown, text)
                if text.startswith(("Shared scale", "Binary answers", "Item number")):
                    # The program's own number of a scale (s1) is no use to a reader.
                    source = re.sub(r"^Shared scale s\d+", "", text)
                    self.assertEqual(numbers(shown), numbers(source), shown)


def shown_in(ws, data: str) -> str:
    return " ".join(c.value for c in ws.controls(ws.find(data))
                    if isinstance(c, ft.Text) and isinstance(c.value, str))


class Page(unittest.TestCase):
    language = "ru"

    def setUp(self):
        self.ws = Workspace(language=self.language)
        self.addCleanup(self.ws.close)
        self.page = self.ws.app.pages["import"]
        self.ws.app.navigate("import")

    def open(self, binary: bytes, name: str):
        self.ws.run(self.page.open_bytes(binary, name))

    def has(self, data: str) -> bool:
        return any(getattr(control, "data", None) == data for control in self.ws.controls())

    def item_notes(self) -> list[str]:
        return [c.value for c in self.ws.controls()
                if str(getattr(c, "data", "")).startswith("imp-item-note-")]


class ScaleTests(Page):
    """A form with one shared scale, from its first warning to its draft."""

    def setUp(self):
        super().setUp()
        self.open(sd.numbered_items_pdf(30, references=True), "strain.pdf")
        self.scheme = self.page.session.instrument.schemes[0].id

    def test_the_notes_are_in_the_language_and_the_review_keeps_the_english(self):
        ws, page = self.ws, self.page
        page._use_form(0)
        ws.click("imp-step-source")
        notes = " ".join(shown_in(ws, f"imp-note-{k}") for k in range(2))
        self.assertIn("Найдены и предложены общие шкалы ответов. Они НЕ подтверждены.", notes)
        self.assertNotIn("detected", notes)
        ws.click("imp-step-items")
        ws.click("imp-item-3")
        self.assertEqual(self.item_notes(), [
            "• Предложена общая шкала: Almost never / Sometimes / Often / Usually (подписи в "
            "каждой строке + столбцы ответов таблицы, страница 1). Вы её ещё не подтвердили."])
        self.assertEqual(page.session.instrument.questions[3].notes, (
            "Shared scale s1 (Almost never / Sometimes / Often / Usually) from row+matrix "
            "evidence on page 1 — proposed, not verified.",))
        ws.app.set_language("lv")
        self.assertIn("Tā vēl nav apstiprināta.", self.item_notes()[0])
        self.assertIn("proposed, not verified", page.session.instrument.questions[3].notes[0])

    def test_a_confirmed_scale_is_not_called_unconfirmed(self):
        ws, page = self.ws, self.page
        page._use_form(0)
        ws.check(f"scale-{self.scheme}-structure")
        ws.click(f"scale-{self.scheme}-apply")
        ws.click("imp-step-items")
        ws.click("imp-item-3")
        self.assertEqual(self.item_notes(), [
            "• Общая шкала: Almost never / Sometimes / Often / Usually. Вы подтвердили её на "
            "шаге 2."])
        ws.click("imp-step-source")
        self.assertFalse(any("НЕ подтверждены" in text for text in ws.texts()))
        self.assertTrue(any("NOT verified" in note for note in page.session.instrument.warnings),
                        "the review keeps what was noted")

    def test_why_a_scale_is_refused(self):
        ws, page = self.ws, self.page
        page._use_form(0)
        ws.type(f"scale-{self.scheme}-code-1", "второй")
        ws.check(f"scale-{self.scheme}-structure")
        ws.click(f"scale-{self.scheme}-apply")
        self.assertEqual(shown_in(ws, f"scale-{self.scheme}-error"),
                         "Код «второй» должен быть целым числом, например 1 или 0.")
        ws.app.set_language("lv")
        self.assertEqual(shown_in(ws, f"scale-{self.scheme}-error"),
                         "Kodam “второй” jābūt veselam skaitlim, piemēram, 1 vai 0.")
        ws.type(f"scale-{self.scheme}-code-1", "2")
        ws.type(f"scale-{self.scheme}-label-1", "")
        ws.check(f"scale-{self.scheme}-structure")
        ws.click(f"scale-{self.scheme}-apply")
        self.assertEqual(shown_in(ws, f"scale-{self.scheme}-error"),
                         "Katrai atbildei vajadzīga etiķete.")

    def test_why_a_wording_is_refused(self):
        ws, page = self.ws, self.page
        page._use_form(0)
        ws.click("imp-step-items")
        ws.click("imp-item-3")
        ws.client_sets(ws.find("imp-wording", ft.TextField), value="слово " * 60)
        ws.click("imp-wording-apply")
        self.assertIn("Формулировка должна содержать от 2 до 300 знаков.", ws.app.status_text.value)
        ws.client_sets(ws.find("imp-wording", ft.TextField), value="Новая формулировка")
        ws.click("imp-wording-apply")
        self.assertIn("• Исправлено вручную; сверьте с источником.", self.item_notes())

    def test_the_draft_has_a_section_in_the_language_of_the_interface(self):
        ws, page = self.ws, self.page
        page._use_form(0)
        page.apply_scale(self.scheme)
        for index in page.session.low_confidence():
            page.session.mark_reviewed(index, True)
        for key in ("version", "rights", "items"):
            page._check(key, True)
        page.create_draft()
        builder = ws.app.pages["questionnaires"]
        self.assertEqual({q["section"] for q in builder.draft}, {"Импортированные вопросы"})
        self.assertEqual({row.question["section"] for row in page.session.instrument.questions},
                         {"Imported questions"})

    def test_more_than_three_notes_are_not_lost(self):
        from dataclasses import replace

        page, s = self.page, self.page.session
        extra = tuple(f"Item {n} was not recognized; check the source page." for n in range(31, 36))
        form = s.instrument
        s.review = replace(s.review, instruments=(replace(
            form, warnings=(*form.warnings, *extra)), *s.review.instruments[1:]))
        page._use_form(0)
        self.ws.click("imp-step-source")
        kept = shown_in(self.ws, "imp-more-notes")
        first = len(form.warnings)
        self.assertIn(f"({first + 5 - 3})", kept)
        for n in range(31 + 3 - first, 36):
            self.assertIn(f"Пункт {n} не распознан; проверьте страницу источника.", kept)


class GapTests(Page):
    """Item 14 is missing between 1 and 28. The page asked for everything, said
    that it was ready, and then refused the draft in English with no way out."""

    def test_the_gap_is_named_where_the_count_is_confirmed(self):
        ws, page = self.ws, self.page
        self.open(sd.coping_text_pdf(missing=(14,)), "coping.pdf")
        page._use_form(0)
        for scheme in page.session.instrument.schemes:
            page.apply_scale(scheme.id)
        for index in page.session.low_confidence():
            page.session.mark_reviewed(index, True)
        page._check("version", True)
        page._check("rights", True)
        ws.click("imp-step-confirm")
        self.assertEqual(
            shown_in(ws, "imp-missing-items"),
            "В нумерации 1–28 нет пункта 14. Сверьтесь с источником: если пункт там есть, "
            "добавьте его; если нет, подтвердите число пунктов.")
        self.assertTrue(ws.find("imp-create-draft").disabled)
        with self.assertRaises(ValueError):
            page.session.draft()
        ws.check("imp-check-items")
        self.assertFalse(ws.find("imp-create-draft").disabled)
        questions = page.create_draft()
        self.assertEqual(len(questions), 27)
        self.assertFalse(page.session.instrument.evidence.missing_acknowledged,
                         "the review itself is not changed")

    def test_without_a_gap_nothing_is_said(self):
        self.open(sd.coping_text_pdf(), "coping.pdf")
        self.page._use_form(0)
        self.ws.click("imp-step-confirm")
        self.assertFalse(self.has("imp-missing-items"))


class UnreadableTests(Page):
    """Why a file cannot be read, for a person."""

    def refused(self, binary: bytes, name: str) -> str:
        self.open(binary, name)
        self.assertIsNotNone(self.page.error, name)
        return self.page.error

    def test_files_that_are_not_what_they_seem(self):
        protected = self.protected()
        for language, damaged, locked, word in (
                ("en", "form.pdf could not be read: the file is damaged or is not a PDF.",
                 "the PDF is protected by a password. Save a copy without the password and open "
                 "the copy.", "the file is damaged or is not a Word document (.docx)."),
                ("lv", "form.pdf nevarēja nolasīt: fails ir bojāts vai nav PDF.",
                 "PDF ir aizsargāts ar paroli. Saglabājiet kopiju bez paroles un atveriet to.",
                 "fails ir bojāts vai nav Word dokuments (.docx)."),
                ("ru", "Не удалось прочитать form.pdf: файл повреждён, или это не PDF.",
                 "PDF защищён паролем. Сохраните копию без пароля и откройте её.",
                 "файл повреждён, или это не документ Word (.docx).")):
            with self.subTest(language=language):
                self.ws.app.set_language(language)
                self.assertEqual(self.refused(b"%PDF-1.4\n% ends here", "form.pdf"), damaged)
                self.assertTrue(self.refused(protected, "form.pdf").endswith(locked))
                self.assertTrue(self.refused(b"PK\x03\x04 no", "form.docx").endswith(word))
                self.assertTrue(self.refused(self.archive(), "form.docx").endswith(word))

    def test_what_a_library_says_stands_behind_a_sentence(self):
        words = import_wording("ru")
        self.assertEqual(words.unread(ValueError("bad xref at 0x17")),
                         "файл может быть повреждён (bad xref at 0x17).")
        self.assertEqual(words.unread(RuntimeError()), "файл может быть повреждён (RuntimeError).")
        self.assertEqual(words.unread(FileNotFoundError(2, "No such file or directory", "a.pdf")),
                         "файла там больше нет.")
        self.assertEqual(words.unread(PermissionError(13, "Permission denied", "a.pdf")),
                         "файл открыт в другой программе, или у вас нет права его читать.")
        self.assertEqual(words.unread(OSError(22, "Invalid argument", "a.pdf")),
                         "файл не удалось открыть (Invalid argument).")

    def test_a_page_that_ocr_could_not_read(self):
        page = self.page
        page.session.facts = [("ocr_failed", {
            "pages": [2], "detail": "Local OCR failed. Confirm the Tesseract path and installed "
                                    "language packs. Error opening data file rus.traineddata"})]
        self.assertEqual(
            page.fact_text(*page.session.facts[0]),
            "Страница 2: локальный OCR не сработал (OCR не сработал. Проверьте, установлены ли "
            "языковые данные. OCR сообщает: Error opening data file rus.traineddata).")

    @staticmethod
    def protected() -> bytes:
        from pypdf import PdfWriter

        writer, out = PdfWriter(), io.BytesIO()
        writer.append(io.BytesIO(sd.numbered_items_pdf(5)))
        writer.encrypt("secret")
        writer.write(out)
        return out.getvalue()

    @staticmethod
    def archive() -> bytes:
        import zipfile

        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as archive:
            archive.writestr("notes.txt", "no Word document")
        return out.getvalue()


if __name__ == "__main__":
    unittest.main()
