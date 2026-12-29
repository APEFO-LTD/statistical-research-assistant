"""Own profiles of requirements and the documents behind them (docs D54):
reading, keeping, replacing, copying. The documents are written here."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import requirement_profiles as rp  # noqa: E402
import requirement_store as store  # noqa: E402
from requirement_fixtures import docx, pdf, scan  # noqa: E402
from requirement_rules import (  # noqa: E402
    CONFIRMED, DEFERRED, KINDS, PROPOSED, REJECTED, Profile, RequirementError, Rule, Source,
)
from research_library import LibraryError, ocr_available  # noqa: E402

GUIDE = ("Guide for theses\n\nUniversity of Nowhere, approved 12.03.2025\n\nFormatting\n\n"
         "The text must be set in Times New Roman, 12 pt, with 1.5 line spacing.\n\n"
         "The left margin must be 30 mm.\n")
NEWER = GUIDE.replace("12.03.2025", "01.09.2026").replace("must be 30 mm", "must be 25 mm") + \
    "\nFigures must be black and white.\n"


class ReadingTests(unittest.TestCase):
    def test_plain_text(self):
        read = store.read_document("guide.txt", GUIDE.encode())
        self.assertEqual({(r.kind, str(r.value)) for r in read.rules}, {
            ("font", "['Times New Roman']"), ("font_size", "12"), ("line_spacing", "1.5"),
            ("margin_left", "30")})
        self.assertEqual((read.source.kind, read.source.language, read.source.pages), ("txt", "en", 0))
        self.assertTrue(all(rule.source == read.source.id for rule in read.rules))

    def test_what_a_document_says_of_itself_is_no_fact(self):
        source = store.read_document("guide.txt", GUIDE.encode()).source
        self.assertEqual(source.title, "Guide for theses")
        self.assertEqual((source.dated, source.institution, source.level), ("", "", ""))
        self.assertEqual(source.found["dated"]["text"], "12.03.2025")
        self.assertEqual(source.found["institution"]["text"], "University of Nowhere")

    def test_a_pdf_gives_the_page(self):
        read = store.read_document("guide.pdf", pdf([
            ["Guide for theses"], ["The text must be set in 12 pt type size."],
            ["The left margin must be 30 mm."]]))
        self.assertEqual({r.kind: r.where["page"] for r in read.rules}, {"font_size": 2, "margin_left": 3})
        self.assertEqual(read.source.pages, 3)

    def test_a_word_file_with_a_table(self):
        read = store.read_document("guide.docx", docx(
            [("Formatting", "Heading 1"), ("The type size of the text must be 12 pt.", None)],
            [("Margin", "Left", "Right"), ("Width", "30 mm", "20 mm")]))
        found = {r.kind: r for r in read.rules}
        self.assertEqual({k: r.value for k, r in found.items()}, {
            "font_size": 12, "margin_left": 30, "margin_right": 20})
        self.assertEqual(found["margin_left"].where["row"], 2)
        self.assertEqual(found["font_size"].where["heading"], "Formatting")

    def test_a_scan_is_read_with_local_ocr_and_says_so(self):
        if not ocr_available():
            self.skipTest("no local OCR here")
        data = scan([["Formatting of the thesis", "The left margin must be 30 mm.",
                      "The type size of the text must be 12 pt."]])
        with self.assertRaises(LibraryError):
            store.read_document("scan.pdf", data)
        read = store.read_document("scan.pdf", data, ocr=True)
        self.assertEqual({r.kind: r.value for r in read.rules}, {"margin_left": 30, "font_size": 12})
        self.assertTrue(all("ocr" in r.doubts for r in read.rules))
        self.assertEqual((read.source.reading["ocr_pages"], read.source.reading["ocr_language"]), ([1], "eng"))

    def test_what_cannot_be_read_says_why(self):
        for name, data, reason in (("a.xlsx", b"1", "unsupported"), ("a.txt", b"", "empty"),
                                   ("a.txt", b"  \n ", "no_text"), ("a.pdf", b"%PDF-1.4 nothing", "unreadable")):
            with self.subTest(name=name, reason=reason), self.assertRaises(LibraryError) as caught:
                store.read_document(name, data)
            self.assertEqual(caught.exception.reason, reason)

    def test_the_language_of_a_text(self):
        for text, language in (("Darba tekstam jābūt noformētam ar šādām malām un atstarpēm.", "lv"),
                               ("Текст работы должен быть набран шрифтом.", "ru"),
                               ("The text of the thesis is set in a serif type.", "en"),
                               ("Der Text der Arbeit wird im Blocksatz gesetzt.", "other")):
            with self.subTest(text):
                self.assertEqual(store.read_document("a.txt", text.encode()).source.language, language)


class StoreTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "requirements"
        self.store = store.Store(self.root)

    def profile(self, text: str = GUIDE, name: str = "guide.txt") -> Profile:
        profile, data = Profile(name="Mine"), text.encode()
        read = store.read_document(name, data)
        self.store.keep(read.source, data)
        store.add_document(profile, read)
        self.store.save(profile)
        return profile

    def test_a_profile_comes_back_as_it_was(self):
        profile = self.profile()
        profile.rules[0].decide(CONFIRMED)
        profile.rules[1].correct(value=11)
        profile.rules[2].note = "ask the supervisor"
        self.store.save(profile)
        again = store.Store(self.root).load(profile.id)
        self.assertEqual(again.to_dict(), profile.to_dict())
        self.assertEqual(again.fingerprint(), profile.fingerprint())

    def test_the_original_stays_byte_for_byte_and_is_kept_once(self):
        profile = self.profile()
        self.profile()
        path, = (self.root / "sources").iterdir()
        self.assertEqual(path.read_bytes(), GUIDE.encode())
        self.assertEqual(self.store.original(profile.sources[0]), GUIDE.encode())

    def test_a_changed_original_is_not_shown_as_the_document(self):
        profile = self.profile()
        path, = (self.root / "sources").iterdir()
        path.write_bytes(b"something else")
        self.assertIsNone(self.store.original(profile.sources[0]))
        path.unlink()
        self.assertIsNone(self.store.original(profile.sources[0]))

    def test_a_document_is_added_once(self):
        profile = self.profile()
        with self.assertRaises(RequirementError):
            store.add_document(profile, store.read_document("copy.txt", GUIDE.encode()))
        self.assertEqual(len(profile.sources), 1)

    def test_a_file_that_is_no_profile_is_named_and_left(self):
        good = self.profile()
        bad = self.root / "profiles" / ("0" * 32 + ".json")
        bad.write_text("{not json", encoding="utf-8")
        newer = self.root / "profiles" / ("1" * 32 + ".json")
        newer.write_text(json.dumps({"format": 99, "id": "1" * 32}), encoding="utf-8")
        found, unread = self.store.profiles()
        self.assertEqual(([p.id for p in found], unread), ([good.id], [bad.name, newer.name]))
        self.assertEqual(bad.read_text(encoding="utf-8"), "{not json")

    def test_no_name_leads_out_of_the_folder(self):
        for bad in ("../x", "a/b", "", "Z" * 32, "0" * 31):
            with self.subTest(bad), self.assertRaises(RequirementError):
                self.store.load(bad)
        source = store.read_document("..\\..\\windows\\guide.txt", GUIDE.encode()).source
        self.assertEqual(source.file_name, "guide.txt")
        self.store.keep(source, GUIDE.encode())
        self.assertEqual({p.parent.name for p in self.root.rglob("*") if p.is_file()}, {"sources"})
        with self.assertRaises(RequirementError):
            self.store.keep(source, b"other bytes")

    def test_removing_a_profile_removes_only_its_own_documents(self):
        first, second = self.profile(), self.profile()
        third = self.profile(NEWER)
        self.store.remove(third)
        self.assertEqual(len(list((self.root / "sources").iterdir())), 1)
        self.store.remove(first)
        self.assertIsNotNone(self.store.original(second.sources[0]))
        self.store.remove(second)
        self.assertEqual(list((self.root / "sources").iterdir()), [])

    def test_while_a_profile_cannot_be_read_no_document_goes(self):
        profile = self.profile()
        (self.root / "profiles" / ("0" * 32 + ".json")).write_text("?", encoding="utf-8")
        self.store.remove(profile)
        self.assertEqual(len(list((self.root / "sources").iterdir())), 1)


class ReplacingTests(unittest.TestCase):
    def setUp(self):
        self.profile = Profile(name="Mine")
        store.add_document(self.profile, store.read_document("guide.txt", GUIDE.encode()))
        self.old = self.profile.sources[0]
        self.old.correct("institution", "University of Nowhere")
        for rule in self.profile.rules:
            rule.decide(CONFIRMED if rule.kind != "font" else REJECTED)
        self.profile.rules.append(Rule(source=self.old.id, kind="other_structure", words="Ask first.",
                                       by_hand=True, state=CONFIRMED))

    def test_a_newer_document_confirms_nothing_and_says_what_it_changed(self):
        counts = store.replace_document(self.profile, self.old, store.read_document("new.txt", NEWER.encode()))
        self.assertEqual(counts, {"same": 3, "changed": 1, "new": 1, "gone": 0})
        now = {rule.kind: rule for rule in self.profile.active}
        self.assertTrue(all(rule.state == PROPOSED for rule in now.values() if not rule.by_hand))
        self.assertEqual((now["margin_left"].value, now["margin_left"].before["content"]["value"],
                          now["margin_left"].before["state"]), (25, 30, CONFIRMED))
        self.assertEqual((now["font_size"].before["how"], now["font"].before["state"]), ("same", REJECTED))
        self.assertEqual(now["figure_colours"].before, {"how": "new"})

    def test_what_was_written_by_hand_moves_on_and_the_former_rules_stay(self):
        store.replace_document(self.profile, self.old, store.read_document("new.txt", NEWER.encode()))
        self.assertEqual([r.state for r in self.profile.active if r.by_hand], [CONFIRMED])
        former = [r for r in self.profile.rules if r.source == self.old.id]
        self.assertEqual({r.value for r in former if r.kind == "margin_left"}, {30})
        self.assertTrue(self.old.replaced)
        self.assertEqual(self.profile.sources[1].replaces, self.old.id)
        self.assertEqual(self.profile.sources[1].institution, "University of Nowhere")

    def test_the_same_file_replaces_nothing(self):
        with self.assertRaises(RequirementError):
            store.replace_document(self.profile, self.old, store.read_document("x.txt", GUIDE.encode()))


class CopyTests(unittest.TestCase):
    def test_a_copy_is_a_profile_of_its_own(self):
        profile = Profile(name="Mine")
        store.add_document(profile, store.read_document("guide.txt", GUIDE.encode()))
        profile.rules[0].decide(DEFERRED)
        profile.freeze()
        copy = store.copy_of(profile, "Another")
        self.assertNotEqual(copy.id, profile.id)
        self.assertEqual((copy.name, copy.based_on, copy.versions), ("Another", "Mine", []))
        self.assertEqual([r.to_dict() if hasattr(r, "to_dict") else r.content() for r in copy.rules],
                         [r.content() for r in profile.rules])
        copy.rules[0].decide(CONFIRMED)
        self.assertEqual(profile.rules[0].state, DEFERRED)

    def test_every_built_in_programme_can_be_copied_as_proposals(self):
        for programme in rp.offered():
            for language in ("en", "lv", "ru"):
                with self.subTest(programme.id, language=language):
                    copy = store.copy_of_programme(programme, language)
                    again = Profile.from_dict(json.loads(json.dumps(copy.to_dict())))
                    self.assertEqual(again.to_dict(), copy.to_dict())
                    self.assertEqual({r.state for r in copy.rules}, {PROPOSED})
                    texts = {rule["text"][language] for d in programme.documents for rule in d["rules"]}
                    self.assertLessEqual(texts, {r.words for r in copy.rules})
                    self.assertTrue(all(r.kind in KINDS for r in copy.rules))
                    wanted = programme.settings()["layout"]
                    self.assertEqual({r.kind[7:]: r.value for r in copy.rules if r.kind.startswith("margin")},
                                     {side: getattr(wanted, side) for side in ("left", "right", "top", "bottom")})


class SourceTests(unittest.TestCase):
    def test_a_correction_keeps_what_stood_there(self):
        source = Source(title="A")
        self.assertTrue(source.correct("title", "B"))
        self.assertFalse(source.correct("title", "B"))
        self.assertFalse(source.correct("url", "javascript:alert(1)"))
        self.assertFalse(source.correct("level", "anything"))
        self.assertEqual([(c["field"], c["from"], c["to"]) for c in source.changes], [("title", "A", "B")])
        with self.assertRaises(RequirementError):
            source.correct("sha256", "0" * 64)


if __name__ == "__main__":
    unittest.main()
