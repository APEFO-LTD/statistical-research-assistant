"""The page of own requirement profiles (docs D54), worked as a person does:
a guide is added, its rules are looked through beside their sentences, two
guides contradict each other, a profile is applied to a report."""

from __future__ import annotations

import asyncio
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402

from requirement_fixtures import docx, journal_guide, pdf, scan, thesis_guide  # noqa: E402
from requirement_rules import CONFIRMED, DEFERRED, PROPOSED, REJECTED  # noqa: E402
from report_layout import APA7  # noqa: E402
from workspace_harness import Workspace  # noqa: E402


class PageCase(unittest.TestCase):
    language = "en"

    def workspace(self, *, root=None, width=1440, language="") -> Workspace:
        ws = Workspace(width, language=language or self.language, root=root)
        self.addCleanup(ws.close)
        ws.app.navigate("requirements")
        return ws

    @staticmethod
    def page(ws):
        return ws.app.pages["requirements"]

    def add(self, ws, name="guide.pdf", data=None, **options) -> None:
        file = SimpleNamespace(name=name, path=None, bytes=data if data is not None else thesis_guide())
        asyncio.run(self.page(ws).add_files([file], **options))

    def rule(self, ws, kind, place=""):
        return next(r for r in self.page(ws).profile.active if r.kind == kind and place in ("", r.place))

    def decide_all(self, ws, state=CONFIRMED) -> None:
        for rule in self.page(ws).profile.active:
            rule.decide(state)
        self.page(ws).commit()


class DocumentTests(PageCase):
    def test_a_guide_becomes_a_profile_of_proposals_with_its_sentences(self):
        ws = self.workspace()
        self.assertTrue(ws.find("req-empty"))
        self.assertTrue(ws.has_text("sent nowhere"))
        self.add(ws)
        page = self.page(ws)
        self.assertEqual((page.profile.name, page.tab), ("Guide for theses", "rules"))
        self.assertEqual({r.state for r in page.profile.rules}, {PROPOSED})
        self.assertEqual(len(ws.find_all("req-rule-")), len(page.profile.rules))
        first = page.visible()[0]
        self.assertEqual(page.selected, first.id)
        self.assertEqual(page.view.number, first.where["page"])
        self.assertTrue(ws.find_all("req-view-mark"), "its sentence is marked on the page")
        self.assertEqual(len(page.store.profiles()[0]), 1, "saved at once")

    def test_what_the_document_says_of_itself_waits_to_be_taken(self):
        ws = self.workspace()
        self.add(ws)
        ws.segment("req-tabs", "documents")
        source = self.page(ws).profile.sources[0]
        self.assertEqual((source.dated, source.institution), ("", ""))
        ws.click(f"req-found-dated-{source.id}")
        self.assertEqual(source.dated, "12.03.2025")
        self.assertNotIn(f"req-found-dated-{source.id}", [getattr(c, "data", None) for c in ws.controls()])
        field = ws.find(f"req-programme-{source.id}", ft.TextField)
        ws.client_sets(field, value="Psychology")
        ws.dispatch(field.on_blur, SimpleNamespace(control=field))
        ws.choose(f"req-level-{source.id}", "programme")
        again = self.page(ws).store.load(self.page(ws).profile.id).sources[0]
        self.assertEqual((again.programme, again.level, again.dated), ("Psychology", "programme", "12.03.2025"))
        self.assertEqual([c["field"] for c in again.changes], ["dated", "programme", "level"])
        self.assertTrue(ws.has_text(source.sha256))

    def test_a_wrong_web_address_is_not_taken(self):
        ws = self.workspace()
        self.add(ws)
        ws.segment("req-tabs", "documents")
        source = self.page(ws).profile.sources[0]
        for text, kept in (("javascript:alert(1)", ""), ("https://example.org/guide.pdf", "https://example.org/guide.pdf")):
            field = ws.find(f"req-url-{source.id}", ft.TextField)
            ws.client_sets(field, value=text)
            ws.dispatch(field.on_blur, SimpleNamespace(control=field))
            self.assertEqual(source.url, kept)

    def test_word_and_text_files_show_their_text_with_the_sentence(self):
        for name, data in (
                ("guide.docx", docx([("Formatting", "Heading 1"), ("The type size of the text must be 12 pt.", None)])),
                ("guide.txt", b"Formatting\n\nThe type size of the text must be 12 pt.\n")):
            with self.subTest(name):
                ws = self.workspace()
                self.add(ws, name, data)
                self.assertTrue(ws.find("req-view-text"))
                marked = [c for c in ws.find_all("req-view-mark") if isinstance(c, ft.Text)]
                self.assertEqual([span.text for text in marked for span in text.spans if span.style],
                                 ["The type size of the text must be 12 pt."])

    def test_a_file_that_cannot_be_read_says_why_and_changes_nothing(self):
        ws = self.workspace()
        for name, data, said in (("notes.xlsx", b"1", "not a PDF, DOCX, TXT or MD"), ("empty.txt", b"", "empty"),
                                 ("broken.pdf", b"%PDF-1.7 nothing", "could not be read")):
            with self.subTest(name):
                self.add(ws, name, data)
                self.assertIn(said, self.page(ws).feedback[0])
                self.assertEqual(self.page(ws).feedback[1], "danger")
        self.assertIsNone(self.page(ws).profile)
        self.assertEqual(self.page(ws).store.profiles(), ([], []))

    def test_the_same_document_twice(self):
        ws = self.workspace()
        self.add(ws)
        self.add(ws, "copy.pdf")
        self.assertIn("already", self.page(ws).feedback[0])
        self.assertEqual(len(self.page(ws).profile.sources), 1)

    def test_a_newer_document_takes_the_place_of_the_old_one(self):
        ws = self.workspace()
        self.add(ws, "a.txt", b"The left margin must be 30 mm.\n\nThe type size of the text must be 12 pt.")
        self.decide_all(ws)
        old = self.page(ws).profile.sources[0]
        ws.segment("req-tabs", "documents")
        self.assertIsInstance(ws.find(f"req-replace-{old.id}").action, ft.PickFiles)
        self.add(ws, "b.txt", b"The left margin must be 25 mm.\n\nThe type size of the text must be 12 pt.", replacing=old.id)
        page = self.page(ws)
        self.assertIn("1 rules the same, 1 changed, 0 new, 0 no longer there", page.feedback[0])
        self.assertEqual({r.kind: (r.value, r.state) for r in page.profile.active},
                         {"margin_left": (25, PROPOSED), "font_size": (12, PROPOSED)})
        page.select(self.rule(ws, "margin_left"))
        self.assertTrue(ws.has_text("The former document says something else: Left margin: 30 mm"))
        page.select(self.rule(ws, "font_size"))
        self.assertTrue(ws.has_text("The former document has the same rule. There it was: confirmed by you"))

    def test_taking_a_document_out_asks_first(self):
        ws = self.workspace()
        self.add(ws)
        source = self.page(ws).profile.sources[0]
        ws.segment("req-tabs", "documents")
        ws.click(f"req-take-out-{source.id}")
        self.assertTrue(ws.has_text(f"({len(self.page(ws).profile.rules)})"))
        ws.click("req-dialog-cancel")
        self.assertEqual(len(self.page(ws).profile.sources), 1)
        ws.click(f"req-take-out-{source.id}")
        ws.click("req-take-out-yes")
        self.assertEqual((self.page(ws).profile.sources, self.page(ws).profile.rules), ([], []))
        self.assertEqual(list((self.page(ws).store.root / "sources").iterdir()), [])

    def test_the_document_was_removed_from_the_disk(self):
        ws = self.workspace()
        self.add(ws)
        for path in (self.page(ws).store.root / "sources").iterdir():
            path.unlink()
        self.page(ws).open_profile(self.page(ws).profile.id)
        self.assertTrue(ws.find("req-view-absent"))
        self.assertTrue(ws.find("req-details"), "the rules and their sentences are still there")


class ScanTests(PageCase):
    def setUp(self):
        from research_library import ocr_available

        if not ocr_available():
            self.skipTest("no local OCR here")

    def test_a_scanned_guide_is_read_when_the_researcher_says_so(self):
        ws = self.workspace()
        data = scan([["Formatting", "The left margin must be 30 mm."]])
        self.add(ws, "scan.pdf", data)
        page = self.page(ws)
        self.assertIsNone(page.profile, "nothing was read yet")
        self.assertTrue(ws.has_text("are pictures without text: 1."))
        ws.choose("req-ocr-language", "eng")
        ws.click("req-ocr-run")
        rule, = page.profile.rules
        self.assertEqual((rule.kind, rule.value, rule.doubts), ("margin_left", 30, ["ocr"]))
        self.assertTrue(ws.find("req-doubt-ocr"))
        ws.segment("req-tabs", "documents")
        self.assertTrue(ws.has_text("by OCR on this computer: 1."))
        ws.segment("req-tabs", "rules")
        asyncio.run(page.view.look(page.profile.sources[0], 1))
        self.assertTrue(ws.find_all("req-view-mark"), "the sentence is marked on the picture too")

    def test_pictures_can_be_left_out(self):
        from pypdf import PdfReader, PdfWriter
        import io

        writer = PdfWriter()
        for data in (pdf([["Guide", "The left margin must be 30 mm. " * 2]]), scan([["The type size of the text must be 12 pt."]])):
            for sheet in PdfReader(io.BytesIO(data)).pages:
                writer.add_page(sheet)
        out = io.BytesIO()
        writer.write(out)
        ws = self.workspace()
        self.add(ws, "mixed.pdf", out.getvalue())
        self.assertTrue(ws.has_text("are pictures without text: 2."))
        ws.click("req-ocr-leave")
        page = self.page(ws)
        self.assertEqual({r.kind for r in page.profile.rules}, {"margin_left"})
        self.assertEqual(page.profile.sources[0].reading["left_out"], [2])
        ws.segment("req-tabs", "documents")
        self.assertTrue(ws.has_text("Pages without text, not read: 2."))


class ReviewTests(PageCase):
    def test_one_rule_at_a_time_and_the_next_one_opens(self):
        ws = self.workspace()
        self.add(ws)
        page = self.page(ws)
        first, second, third, fourth = page.visible()[:4]
        self.assertTrue(ws.find("req-feedback"), "how many rules were found")
        ws.click(f"req-confirm-{first.id}")
        self.assertEqual(ws.find_all("req-feedback"), [], "it makes room for the rules after the first decision")
        self.assertEqual((first.state, page.selected), (CONFIRMED, second.id))
        ws.click(f"req-reject-{second.id}")
        ws.click(f"req-defer-{third.id}")
        self.assertEqual((second.state, third.state, page.selected), (REJECTED, DEFERRED, fourth.id))
        self.assertTrue(ws.has_text("confirmed: 1 · rejected: 1 · put off: 1"))
        again = page.store.load(page.profile.id)
        self.assertEqual([again.rule(r.id).state for r in (first, second, third)], [CONFIRMED, REJECTED, DEFERRED])
        self.assertEqual([c.data for c in ws.page.focus_requests()][-1:], [f"req-confirm-{fourth.id}"])

    def test_nothing_confirms_several_rules_or_calls_the_work_done(self):
        """No button for all, and no sentence that all requirements are met."""
        for language in ("en", "lv", "ru"):
            ws = self.workspace(language=language)
            self.add(ws)
            self.decide_all(ws)
            said = []
            for tab in self.page(ws).TABS:
                ws.segment("req-tabs", tab)
                said += ws.texts() + [c.content for c in ws.controls() if isinstance(getattr(c, "content", None), str)]
            text = " ".join(said).lower()
            for phrase in ("confirm all", "satisfied", "compliant", "meets all", "apstiprināt visu", "atbilst visām",
                           "подтвердить все", "соответствует всем"):
                self.assertNotIn(phrase, text)
            ws.close()

    def test_a_correction_keeps_the_sentence_and_what_was_read(self):
        ws = self.workspace()
        self.add(ws)
        page, rule = self.page(ws), self.rule(ws, "margin_left")
        words = rule.words
        page.select(rule)
        ws.click(f"req-correct-{rule.id}")
        self.assertTrue(ws.has_text(words))
        ws.choose("req-edit-relation", "at_least")
        ws.type("req-edit-low", "2,5 cm")
        ws.click("req-edit-save")
        self.assertEqual((rule.relation, rule.value, rule.state, rule.words), ("at_least", 25, CONFIRMED, words))
        self.assertEqual(rule.read["value"], 30)
        page.state = "all"
        page.select(rule)
        self.assertTrue(ws.has_text("The program had read it as: Left margin: 30 mm"))

    def test_a_wrong_value_is_not_saved(self):
        ws = self.workspace()
        self.add(ws)
        page, rule = self.page(ws), self.rule(ws, "margin_left")
        page.select(rule)
        ws.click(f"req-correct-{rule.id}")
        for relation, low, high, said in (("is", "wide", "", "Write a number."), ("between", "30", "20", "must be larger")):
            ws.choose("req-edit-relation", relation)
            ws.type("req-edit-low", low)
            if high:
                ws.type("req-edit-high", high)
            ws.click("req-edit-save")
            self.assertTrue(ws.has_text(said))
            self.assertEqual((rule.value, rule.state), (30, PROPOSED))

    def test_another_kind_brings_its_own_fields(self):
        ws = self.workspace()
        self.add(ws)
        page, rule = self.page(ws), self.rule(ws, "margin_left")
        page.select(rule)
        ws.click(f"req-correct-{rule.id}")
        ws.choose("req-edit-kind", "page_number")
        ws.choose("req-edit-choice", "top_right")
        ws.click("req-edit-save")
        self.assertEqual((rule.kind, rule.value), ("page_number", "top_right"))

    def test_a_rule_by_hand_for_a_document_and_without_one(self):
        ws = self.workspace()
        self.add(ws)
        page, source = self.page(ws), self.page(ws).profile.sources[0]
        ws.click("req-add-rule")
        ws.click("req-edit-save")
        self.assertTrue(ws.has_text("Write the rule in words."))
        ws.type("req-edit-words", "Tables have a grey head.")
        ws.type("req-edit-page", "3")
        ws.choose("req-edit-kind", "other_tables")
        ws.click("req-edit-save")
        rule = page.profile.rules[-1]
        self.assertEqual((rule.by_hand, rule.state, rule.source, rule.where), (True, CONFIRMED, source.id, {"page": 3}))
        self.assertTrue(ws.has_text("In your words"))
        ws.click(f"req-remove-{rule.id}")
        self.assertIsNone(page.profile.rule(rule.id))
        # From nobody's document: a list of one's own.
        ws.click("req-add-rule")
        ws.choose("req-edit-source", "")
        ws.type("req-edit-words", "My supervisor wants three decimals.")
        ws.choose("req-edit-kind", "decimals")
        ws.type("req-edit-low", "3")
        ws.click("req-edit-save")
        rule = page.profile.rules[-1]
        self.assertEqual((page.profile.source(rule.source).kind, rule.value), ("manual", 3))

    def test_a_document_rule_can_be_rejected_but_not_deleted(self):
        ws = self.workspace()
        self.add(ws)
        self.assertFalse(ws.find_all("req-remove-"))
        page = self.page(ws)
        rule = page.visible()[0]
        page.remove_rule(rule)
        self.assertIsNotNone(page.profile.rule(rule.id))

    def test_filters_and_a_note(self):
        ws = self.workspace()
        self.add(ws)
        page = self.page(ws)
        ws.choose("req-filter-kind", "tables")
        self.assertEqual({r.group for r in page.visible()}, {"tables"})
        rule = page.profile.rule(page.selected)
        ws.type(f"req-note-{rule.id}", "ask the supervisor")
        field = ws.find(f"req-note-{rule.id}", ft.TextField)
        ws.dispatch(field.on_blur, SimpleNamespace(control=field))
        self.assertEqual(page.store.load(page.profile.id).rule(rule.id).note, "ask the supervisor")
        ws.choose("req-filter-state", "rejected")
        self.assertTrue(ws.find("req-rules-none"))

    def test_when_all_are_looked_at_the_page_points_to_the_report(self):
        ws = self.workspace()
        self.add(ws, "a.txt", b"The left margin must be 30 mm.")
        ws.click(f"req-confirm-{self.rule(ws, 'margin_left').id}")
        self.assertTrue(ws.find("req-rules-done"))
        ws.click("req-to-report")
        self.assertEqual(self.page(ws).tab, "report")

    def test_every_language_and_window_shows_every_view(self):
        for language in ("en", "lv", "ru"):
            for width in (1440, 1000, 640):
                with self.subTest(language=language, width=width):
                    ws = self.workspace(width=width, language=language)
                    self.add(ws, data=thesis_guide(language))
                    self.add(ws, "journal.pdf", journal_guide())
                    for tab in self.page(ws).TABS:
                        ws.segment("req-tabs", tab)
                        self.assertFalse(ws.has_text("Error"), ws.texts()[:3])
                        self.assertFalse([t for t in ws.texts() if t.startswith("req.")], "a text is missing")
                    self.page(ws).leave()
                    self.assertTrue(ws.find_all("req-profile-"))
                    ws.close()


class ConflictPageTests(PageCase):
    def two(self) -> Workspace:
        ws = self.workspace()
        self.add(ws)
        self.add(ws, "journal.pdf", journal_guide())
        ws.segment("req-tabs", "conflicts")
        return ws

    def test_both_sides_with_their_documents_and_a_reason_before_a_decision(self):
        ws = self.two()
        page = self.page(ws)
        conflict = next(c for c in page.conflicts if c.kind == "line_spacing")
        thesis, journal = conflict.rules
        self.assertTrue(ws.find(f"req-side-{thesis.id}") and ws.find(f"req-side-{journal.id}"))
        self.assertTrue(ws.has_text("Version or date: not said"))
        ws.click(f"req-decide-{conflict.key}")
        self.assertIn("choose one", page.feedback[0])
        ws.click(f"req-choose-{thesis.id}")
        ws.click(f"req-decide-{conflict.key}")
        self.assertIn("why", page.feedback[0])
        self.assertEqual(page.profile.decisions, [])
        ws.type(f"req-reason-{conflict.key}", "The thesis goes to the faculty first.")
        ws.click(f"req-decide-{conflict.key}")
        self.assertEqual((thesis.state, journal.state), (CONFIRMED, PROPOSED))
        self.assertTrue(ws.has_text("Why: The thesis goes to the faculty first."))
        ws.click(f"req-again-{conflict.key}")
        self.assertTrue(ws.find(f"req-choose-{thesis.id}"))
        self.assertEqual(len(page.store.load(page.profile.id).decisions), 2)

    def test_a_rule_in_an_open_contradiction_says_so(self):
        ws = self.two()
        page = self.page(ws)
        page.go("rules")
        page.select(self.rule(ws, "line_spacing"))
        self.assertTrue(ws.find("req-held"))
        ws.click("req-to-conflicts")
        self.assertEqual(page.tab, "conflicts")


class ProfileListTests(PageCase):
    def test_the_page_is_in_the_list_of_commands(self):
        from workspace_palette import CommandPalette

        for language, word in (("en", "requirements"), ("lv", "prasības"), ("ru", "требования")):
            with self.subTest(language):
                ws = self.workspace(language=language)
                palette = CommandPalette(ws.app)
                palette.query = word
                command = next(c for c in palette.shown() if c.id == "page-requirements")
                command.run()
                self.assertEqual(ws.app.route, "requirements")

    def test_an_empty_profile_a_copy_and_a_built_in_programme(self):
        ws = self.workspace()
        page = self.page(ws)
        ws.click("req-new")
        ws.client_sets(ws.find("req-new-name", ft.TextField), value="Mine")
        ws.click("req-create")
        self.assertEqual((page.profile.name, page.tab), ("Mine", "documents"))
        ws.click("req-leave")
        ws.click("req-new")
        ws.client_sets(ws.find("req-new-begin", ft.Dropdown), value="programme:du-psychology-2023")
        ws.click("req-create")
        copied = page.profile
        self.assertTrue(copied.rules and all(r.state == PROPOSED for r in copied.rules))
        self.assertTrue(ws.has_text("Our summary, not the document’s words"))
        ws.click("req-leave")
        ws.click(f"req-copy-{copied.id}")
        self.assertTrue(page.profile.name.endswith("(copy)"))
        self.assertNotEqual(page.profile.id, copied.id)
        ws.click("req-rename")
        ws.client_sets(ws.find("req-rename-name", ft.TextField), value="Faculty and me")
        ws.click("req-rename-save")
        self.assertEqual([p.name for p in page.store.profiles()[0]].count("Faculty and me"), 1)
        self.assertEqual(len(page.store.profiles()[0]), 3)

    def test_deleting_asks_and_a_damaged_file_is_named(self):
        ws = self.workspace()
        self.add(ws)
        page = self.page(ws)
        profile = page.profile
        broken = page.store.root / "profiles" / ("0" * 32 + ".json")
        broken.write_text("{", encoding="utf-8")
        ws.click("req-leave")
        self.assertTrue(ws.find("req-unread"))
        ws.click(f"req-delete-{profile.id}")
        ws.click("req-delete-yes")
        self.assertEqual(page.store.profiles(), ([], [broken.name]))
        self.assertTrue(broken.exists())


class ReportTests(PageCase):
    """The preview and what reaches a report."""

    def reporting(self, root=None, language="en") -> Workspace:
        from test_requirement_profiles import Page as Built

        return Built.workspace(self, language, root=root)

    def applied(self, root=None):
        ws = self.reporting(root)
        ws.click("reports-own-requirements")
        self.add(ws)
        self.decide_all(ws)
        ws.segment("req-tabs", "report")
        return ws

    def test_nothing_reaches_the_report_before_the_button(self):
        ws = self.applied()
        session = ws.app.session
        self.assertEqual((session.report.layout, session.report.grey, session.report.profile), (APA7, False, None))
        self.assertTrue(ws.has_text("Left margin: now 25.4 mm, by the profile 30 mm") or any(
            getattr(c, "value", None) == "Left margin: now 25.4 mm, by the profile 30 mm" for c in ws.controls()))
        ws.check("req-tick-grey", False)
        ws.click("req-apply")
        layout = session.report.layout
        self.assertEqual((layout.left, layout.right, layout.spacing, layout.align, layout.indent, layout.figure_title),
                         (30, 15, 1.5, "justify", 12.5, "below"))
        self.assertFalse(session.report.grey, "it was not ticked")
        self.assertEqual((session.report.profile.version, session.report.programme), (1, None))

    def test_the_results_are_the_same_with_every_profile(self):
        ws = self.applied()
        session = ws.app.session
        before = [(e.id, e.method, e.run.report, e.run.tables, e.run.png) for e in session.results]
        ws.click("req-apply")
        self.assertEqual([(e.id, e.method, e.run.report, e.run.tables, e.run.png) for e in session.results], before)

    def test_unconfirmed_rules_are_only_counted(self):
        ws = self.applied()
        page = self.page(ws)
        for rule in page.profile.rules:
            rule.decide(PROPOSED)
        page.commit()
        ws.app.render()
        self.assertTrue(ws.find("req-report-none") and ws.find("req-report-open"))
        self.assertFalse(ws.find_all("req-tick-"))

    def test_the_reports_page_shows_the_profile_with_places_and_own_numbers(self):
        ws = self.applied()
        ws.click("req-apply")
        ws.click("req-report-go")
        self.assertEqual(ws.app.route, "reports")
        self.assertEqual(ws.find("reports-programme", ft.Dropdown).value, f"own:{self.page(ws).profile.id}")
        self.assertTrue(ws.has_text("You confirmed its rules; no institution has reviewed them."))
        ws.expand("reports-requirements")
        self.assertTrue(ws.has_text("Guide for theses, p. 2"))
        self.assertTrue(ws.has_text("Smallest compared group in this report: n = "))
        # Another layout by hand: the section says what differs, and the profile's one is a click away.
        ws.choose("reports-layout", "apa7")
        self.assertTrue(ws.has_text("The report has another value now."))
        ws.choose("reports-layout", "guide")
        self.assertEqual(ws.app.session.report.layout.left, 30)
        ws.choose("reports-programme", "")
        self.assertEqual((ws.app.session.report.profile, ws.app.session.report.layout.left), (None, 30))

    def test_an_own_profile_in_the_list_opens_its_preview_and_a_built_in_one_works_as_before(self):
        ws = self.applied()
        profile = self.page(ws).profile
        ws.app.navigate("reports")
        ws.choose("reports-programme", f"own:{profile.id}")
        self.assertEqual((ws.app.route, self.page(ws).tab, ws.app.session.report.profile), ("requirements", "report", None))
        ws.app.navigate("reports")
        ws.choose("reports-programme", "du-psychology-2023")
        self.assertEqual(ws.app.session.report.programme[0], "du-psychology-2023")
        self.assertEqual(ws.app.session.report.layout.right, 15)

    def test_it_is_there_after_the_program_was_closed(self):
        with TemporaryDirectory() as folder:
            ws = self.applied(Path(folder))
            project, profile = ws.app.projects.info().id, self.page(ws).profile
            ws.click("req-apply")
            settings = ws.app.session.report
            ws.close()
            again = Workspace(1440, language="en", root=Path(folder))
            self.addCleanup(again.close)
            again.app.projects.open(project)
            self.assertEqual(again.app.session.report, settings)
            self.assertEqual(len(again.app.session.profile_copy["rules"]), len(profile.rules))
            again.app.navigate("reports")
            again.expand("reports-requirements")
            self.assertTrue(again.has_text("Left margin: 30 mm"))
            # The profile changes later: the report and the project's copy do not.
            page = again.app.pages["requirements"]
            page.open_profile(profile.id, "report")
            self.assertTrue(again.has_text("The report follows this profile: version 1"))
            next(r for r in page.profile.rules if r.kind == "margin_left").correct(value=40)
            page.commit()
            again.app.render()
            self.assertTrue(again.has_text("The profile has changed since version 1 was applied."))
            self.assertEqual(again.app.session.report.layout.left, 30)
            again.click("req-apply")
            self.assertEqual((again.app.session.report.layout.left, again.app.session.report.profile.version), (40, 2))

    def test_the_project_keeps_the_rules_when_the_profile_is_deleted(self):
        with TemporaryDirectory() as folder:
            ws = self.applied(Path(folder))
            ws.click("req-apply")
            page, profile = self.page(ws), self.page(ws).profile
            page.leave()
            ws.click(f"req-delete-{profile.id}")
            ws.click("req-delete-yes")
            ws.app.navigate("reports")
            self.assertTrue(ws.find("reports-own-absent"))
            ws.expand("reports-requirements")
            self.assertTrue(ws.has_text("Left margin: 30 mm"))
            ws.click("reports-own-restore")
            self.assertEqual(page.profile.id, profile.id)
            self.assertTrue(ws.has_text("The report follows this profile: version 1"))

    def test_an_exported_report_can_be_made_again(self):
        with TemporaryDirectory() as folder:
            ws = self.applied(Path(folder))
            ws.click("req-apply")
            session, first = ws.app.session, ws.app.session.report
            order = list(session.report_order)
            asyncio.run(ws.app.pages["reports"]._export_docx())
            path = ws.saved[-1].rename(Path(folder) / "first.docx")
            before = path.read_bytes()
            # Another profile version, another order, one result out of the report.
            session.update_report(layout=APA7, grey=False, title="Later")
            session.toggle_report(order[0])
            self.page(ws).open_profile(self.page(ws).profile.id, "report")
            ws.expand("req-section-exports")
            self.assertTrue(ws.has_text("profile “Guide for theses”, version 1"))
            ws.click("req-export-0")
            self.assertEqual((session.report, session.report_order), (first, order))
            asyncio.run(ws.app.pages["reports"]._export_docx())
            self.assertNotEqual(ws.saved[-1], path)
            self.assertEqual(texts_of(ws.saved[-1]), texts_of(path))
            self.assertEqual(path.read_bytes(), before, "the exported file itself was never touched")

    def test_every_exported_report_can_be_made_again(self):
        """Not only the ten latest: the page says how many more there are."""
        with TemporaryDirectory() as folder:
            ws = self.applied(Path(folder))
            ws.click("req-apply")
            session, project = ws.app.session, ws.app.projects.project
            session.update_report(title="The first one")
            asyncio.run(ws.app.pages["reports"]._export_docx())
            first, = project.report_exports()
            for number in range(24):
                project.record_report_export(first["runs"], "docx", {**first["settings"], "title": f"Later {number}"})
            self.page(ws).open_profile(self.page(ws).profile.id, "report")
            ws.expand("req-section-exports")
            self.assertEqual(len(ws.find_all("req-export-")), 10)
            self.assertIn("(15)", str(ws.find("req-exports-rest").content))
            ws.click("req-exports-rest")
            ws.click("req-export-24")
            self.assertEqual(session.report.title, "The first one")


def texts_of(path) -> list[str]:
    """The words and numbers of a Word file without the time it was made."""
    from docx import Document

    document = Document(path)
    normal = document.styles["Normal"]
    return [p.text for p in document.paragraphs] + [c.text for t in document.tables for c in t._cells] + [
        str(round(s.left_margin / 36000, 1)) for s in document.sections] + [
        normal.font.name, str(normal.font.size.pt), str(normal.paragraph_format.line_spacing)]


if __name__ == "__main__":
    unittest.main()
