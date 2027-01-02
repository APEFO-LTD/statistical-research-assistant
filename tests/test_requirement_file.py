"""A profile of requirements as a file (docs D54): what is in it, what is not,
and what a file from somebody else may do here."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import requirement_apply as ra  # noqa: E402
import requirement_file as rf  # noqa: E402
import requirement_store as store  # noqa: E402
from requirement_fixtures import journal_guide, thesis_guide  # noqa: E402
from requirement_rules import CONFIRMED, PROPOSED, REJECTED, Profile, digest  # noqa: E402
from workspace_harness import Workspace  # noqa: E402


def profile() -> Profile:
    made = Profile(name="Faculty and journal", about="For the spring")
    store.add_document(made, store.read_document("C:\\Users\\Jane Doe\\private\\guide.pdf", thesis_guide()))
    store.add_document(made, store.read_document("journal.pdf", journal_guide()))
    made.sources[0].correct("institution", "Fictional University of the North")
    for rule in made.rules:
        rule.decide(CONFIRMED)
    made.rules[0].decide(REJECTED)
    made.rules[1].note = "my private note about Jane"
    made.rules[2].correct(value=2)
    conflict = ra.conflicts(made)[0]
    ra.settle(made, conflict, conflict.rules[0].id, "The faculty comes first.")
    made.freeze()
    return made


class FileTests(unittest.TestCase):
    def test_what_is_left_out(self):
        made = profile()
        text = json.dumps(rf.contents(made), ensure_ascii=False)
        for private in ("Jane", "guide.pdf", "journal.pdf", "private note", "file_name", "added_at", "decided_at",
                        "changes", "versions", made.id):
            self.assertNotIn(private, text)
        for wanted in ("Faculty and journal", "Guide for theses", "The faculty comes first.", made.sources[0].sha256,
                       made.rules[5].words):
            self.assertIn(wanted, text)

    def test_there_and_back(self):
        made = profile()
        with TemporaryDirectory() as folder:
            path = rf.write(Path(folder) / rf.file_name(made), made)
            self.assertEqual(path.name, "Faculty_and_journal.requirements.json")
            read, intact = rf.read(path)
        self.assertTrue(intact)
        self.assertNotEqual(read.id, made.id)
        self.assertEqual((read.name, read.versions, len(read.rules)), (made.name, [], len(made.rules)))
        self.assertEqual([r.content() for r in read.rules], [r.content() for r in made.rules])
        self.assertEqual([r.words for r in read.rules], [r.words for r in made.rules])
        self.assertEqual(read.rules[2].read, made.rules[2].read)
        self.assertEqual({s.kind for s in read.sources}, {"file"})

    def test_what_the_sender_confirmed_is_a_proposal_here(self):
        read, _ = rf.read(json.dumps(rf.contents(profile())).encode())
        self.assertEqual({r.state for r in read.rules}, {PROPOSED})
        self.assertEqual([r.before["state"] for r in read.rules[:2]], [REJECTED, CONFIRMED])
        conflict = next(c for c in ra.conflicts(read) if c.decision)
        self.assertTrue(conflict.open)
        self.assertEqual((conflict.decision.reason, conflict.decision.sent), ("The faculty comes first.", True))

    def test_a_changed_file_says_so(self):
        data = rf.contents(profile())
        data["profile"]["rules"][3]["value"] = 99
        self.assertFalse(rf.read(json.dumps(data).encode())[1])

    def test_what_is_no_profile_is_refused(self):
        good = rf.contents(profile())
        many = {**good, "profile": {**good["profile"], "rules": [good["profile"]["rules"][0]] * 2_001}}
        for data, key in ((b"\xff\xfe\x00", "not_json"), (b"{", "not_json"), (b"[]", "other"), (b'{"format": "x"}', "other"),
                          (json.dumps({**good, "version": 2}).encode(), "newer"),
                          (json.dumps({**good, "profile": []}).encode(), "damaged"),
                          (json.dumps(many).encode(), "size"), (b" " * (rf.MOST_BYTES + 1), "size"),
                          (b'{"a":' * 5_000, "not_json")):
            with self.subTest(key), self.assertRaises(rf.ProfileFileError) as caught:
                rf.read(data)
            self.assertEqual(caught.exception.key, key)

    def test_hostile_values_become_nothing(self):
        data = rf.contents(profile())
        body = data["profile"]
        rule = body["rules"][0]
        rule.update(kind="font_size", value={"__class__": "x"}, strength="absolute", place="../../etc",
                    works=["x", ["y"]], words="a\u202eb\x00c" + "d" * 10_000, where={"page": -4, "start": "x"},
                    also="x", doubts=[1], qualifiers=[{}, "ok"])
        body["sources"][0].update(url="javascript:alert(1)", title="<script>", sha256="../..", pages="many", level="god")
        body["decisions"].append({"about": 5, "between": "x", "chosen": ["a"]})
        body["name"] = "\u202eevil\x07" + "n" * 1_000
        data["fingerprint"] = digest(body)
        read, _ = rf.read(json.dumps(data).encode())
        bad, source = read.rules[0], read.sources[0]
        self.assertEqual((bad.value, bad.strength, bad.place, bad.works, bad.where, bad.also, bad.doubts, bad.qualifiers),
                         (None, "uncertain", "whole", [], {}, [], [], ["ok"]))
        self.assertTrue(bad.words.startswith("abcd") and len(bad.words) <= 4_000)
        self.assertEqual((source.url, source.sha256, source.pages, source.level), ("", "", 0, ""))
        self.assertTrue(read.name.startswith("evil") and len(read.name) <= 300)

    def test_a_kind_this_version_does_not_know_is_damage(self):
        data = rf.contents(profile())
        data["profile"]["rules"][0]["kind"] = "run_program"
        with self.assertRaises(rf.ProfileFileError):
            rf.read(json.dumps(data).encode())


class PageTests(unittest.TestCase):
    def test_saving_and_opening_on_the_page(self):
        ws = Workspace(1440)
        self.addCleanup(ws.close)
        page = ws.app.pages["requirements"]
        made = profile()
        page.store.save(made)
        ws.app.navigate("requirements")
        ws.click(f"req-save-{made.id}")
        self.assertTrue(ws.has_text("Not in the file: the documents themselves"))
        ws.click("req-file-save")
        self.assertTrue(ws.saved[-1].name.endswith(".requirements.json") and ws.saved[-1].exists())
        self.assertIn("Profile saved", page.feedback[0])
        page.open_file(str(ws.saved[-1]))
        self.assertNotEqual(page.profile.id, made.id)
        self.assertIn("What the sender confirmed waits for you", page.feedback[0])
        self.assertTrue(ws.has_text("In the file it was: rejected. Here it waits for you."))
        self.assertTrue(ws.find("req-view-absent"))
        page.go("conflicts")
        self.assertTrue(ws.has_text("The sender of the file chose:"))
        ws.saved[-1].write_text("{}", encoding="utf-8")
        page.open_file(str(ws.saved[-1]))
        self.assertIn("another kind of file", page.feedback[0])
        self.assertEqual(len(page.store.profiles()[0]), 2, "nothing was replaced")


if __name__ == "__main__":
    unittest.main()
