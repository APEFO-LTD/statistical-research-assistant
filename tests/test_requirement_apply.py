"""From confirmed rules to a report (docs D54): contradictions, what the
program can do with a rule, the preview, the copy a project keeps."""

from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import requirement_apply as ra  # noqa: E402
import requirement_profiles as rp  # noqa: E402
import requirement_store as store  # noqa: E402
from report_layout import APA7, ReportLayout  # noqa: E402
from requirement_rules import (  # noqa: E402
    AT_LEAST, AT_MOST, BETWEEN, CONDITIONAL, CONFIRMED, DEFERRED, EXAMPLE, KINDS, NOT, ONE_OF, OPTIONAL,
    PLACES, PROPOSED, RECOMMENDED, REJECTED, REQUIRED, UNCERTAIN, Profile, RequirementError, Rule, Source,
)
from workspace_state import ReportSettings  # noqa: E402


def rule(kind, value=None, relation="is", place="", strength=REQUIRED, state=CONFIRMED, works=(), **more):
    return Rule(kind=kind, value=value, relation=relation, place=place or KINDS[kind].places[0],
                strength=strength, state=state, works=list(works), words=f"{kind} {value}", **more)


def profile(*rules, sources=1) -> Profile:
    made = Profile(name="Mine", sources=[Source(title=f"Guide {n}") for n in range(sources)])
    for number, one in enumerate(rules):
        one.source = one.source or made.sources[number % sources].id
        made.rules.append(one)
    return made


def chosen(made, report=ReportSettings(), language="en") -> dict:
    return {c.setting: c.then for c in ra.changes(made, report, language) if not c.same}


class AgreementTests(unittest.TestCase):
    def test_numbers(self):
        for one, other, same in (
                ((12, "is"), (12, "is"), True), ((12, "is"), (11, "is"), False),
                ((10, AT_LEAST), (12, "is"), True), ((10, AT_LEAST), (9, "is"), False),
                ((20, AT_MOST), (25, AT_LEAST), False), (([10, 12], BETWEEN), (11, "is"), True),
                (([10, 12], BETWEEN), (12, AT_LEAST), True), (([10, 12], BETWEEN), (13, AT_LEAST), False),
                (([11, 12], ONE_OF), (12, "is"), True), (([11, 12], ONE_OF), (13, AT_LEAST), False),
                ((12, NOT), (12, "is"), False), ((12, NOT), (11, "is"), True)):
            with self.subTest(one=one, other=other):
                a, b = (rule("font_size", value, relation) for value, relation in (one, other))
                self.assertEqual((ra.agree(a, b), ra.agree(b, a)), (same, same))

    def test_names_and_choices(self):
        times, arial = rule("font", ["Times New Roman"]), rule("font", ["Arial"])
        either = rule("font", ["Arial", "Calibri"], ONE_OF)
        self.assertFalse(ra.agree(times, arial))
        self.assertTrue(ra.agree(arial, either))
        self.assertFalse(ra.agree(arial, rule("font", ["Arial"], NOT)))
        self.assertFalse(ra.agree(rule("figure_title", "above"), rule("figure_title", "below")))
        self.assertTrue(ra.agree(rule("effect_size"), rule("effect_size")), "words are for a person")


class ConflictTests(unittest.TestCase):
    def test_a_contradiction_holds_both_back_until_it_is_settled_with_a_reason(self):
        university, journal = rule("line_spacing", 1.5), rule("line_spacing", 2)
        made = profile(university, journal, rule("margin_left", 30), sources=2)
        conflict, = ra.conflicts(made)
        self.assertEqual((conflict.key, conflict.open, [r.id for r in conflict.rules]),
                         ("line_spacing/text", True, [university.id, journal.id]))
        self.assertEqual(chosen(made, replace(ReportSettings(), layout=replace(APA7, spacing=1.15))),
                         {"margin_left": 30})
        with self.assertRaises(RequirementError):
            ra.settle(made, conflict, journal.id, "   ")
        with self.assertRaises(RequirementError):
            ra.settle(made, conflict, made.rules[2].id, "why not")
        ra.settle(made, conflict, university.id, "The faculty asked for the university's rule.")
        conflict, = ra.conflicts(made)
        self.assertIs(conflict.chosen, university)
        self.assertEqual(chosen(made)["spacing"], 1.5)
        self.assertEqual(journal.state, CONFIRMED, "the other rule is kept as it was")

    def test_a_proposal_nobody_looked_at_holds_a_confirmed_rule_back_too(self):
        made = profile(rule("font_size", 12), rule("font_size", 11, state=PROPOSED))
        self.assertEqual(len(ra.conflicts(made)), 1)
        self.assertEqual(ra.changes(made, ReportSettings(), "en"), [])
        made.rules[1].decide(REJECTED)
        self.assertEqual(ra.conflicts(made), [])
        self.assertEqual([c.then for c in ra.changes(made, ReportSettings(), "en")], [12])

    def test_choosing_a_rule_confirms_it(self):
        made = profile(rule("font_size", 12, state=PROPOSED), rule("font_size", 11, state=DEFERRED))
        ra.settle(made, ra.conflicts(made)[0], made.rules[1].id, "The journal's own template.")
        self.assertEqual([r.state for r in made.rules], [PROPOSED, CONFIRMED])

    def test_the_question_is_open_again_when_the_rules_change(self):
        made = profile(rule("margin_left", 30), rule("margin_left", 25))
        ra.settle(made, ra.conflicts(made)[0], made.rules[0].id, "Binding needs it.")
        made.rules[1].correct(value=20)
        self.assertTrue(ra.conflicts(made)[0].open)
        self.assertEqual(chosen(made), {})
        self.assertEqual(made.decisions[0].reason, "Binding needs it.", "the answer stays in the history")

    def test_a_new_document_opens_it_too_and_newer_does_not_win(self):
        made = profile(rule("margin_left", 30), rule("margin_left", 25))
        ra.settle(made, ra.conflicts(made)[0], made.rules[0].id, "Binding needs it.")
        newest = Source(title="Newest", dated="2030", level="programme")
        made.sources.append(newest)
        made.rules.append(rule("margin_left", 35, source=newest.id))
        conflict, = ra.conflicts(made)
        self.assertTrue(conflict.open)
        self.assertEqual(len(conflict.rules), 3)
        self.assertEqual(chosen(made), {})

    def test_it_can_be_opened_again_by_hand(self):
        made = profile(rule("margin_left", 30), rule("margin_left", 25))
        ra.settle(made, ra.conflicts(made)[0], made.rules[0].id, "Binding needs it.")
        ra.reopen(made, ra.conflicts(made)[0])
        self.assertTrue(ra.conflicts(made)[0].open)
        self.assertEqual(len(made.decisions), 2)

    def test_two_thousand_rules_about_one_thing(self):
        """A document made to be slow: the same twice, or another number each time."""
        import time

        begun = time.perf_counter()
        made = profile(*(rule("margin_left", 10 + n % 3, state=PROPOSED) for n in range(2_000)))
        self.assertEqual([len(c.rules) for c in ra.conflicts(made)], [2_000])
        made = profile(*(rule("margin_left", 10 + n / 50, state=PROPOSED) for n in range(2_000)))
        self.assertEqual(len(ra.conflicts(made)[0].rules), 2_000)
        made = profile(*(rule("font_size", 12, state=PROPOSED) for n in range(2_000)))
        self.assertEqual(ra.conflicts(made), [])
        self.assertLess(time.perf_counter() - begun, 5)

    def test_what_contradicts_nothing(self):
        for one, other, why in (
                (rule("length", [40, 60], BETWEEN, works=["bachelor"]),
                 rule("length", [70, 90], BETWEEN, works=["master"]), "different works"),
                (rule("font_size", 12), rule("font_size", 10, strength=OPTIONAL), "a permission"),
                (rule("font_size", 12), rule("font_size", 10, strength=EXAMPLE), "an example"),
                (rule("margin_left", 20), rule("margin_left", 30, strength=CONDITIONAL,
                                               conditions=["if it is bound"]), "a condition"),
                (rule("font_size", 12), rule("font_size", 10, place="tables"), "another place"),
                (rule("minimum_sample", 30, AT_LEAST, "group"),
                 rule("minimum_sample", 50, AT_LEAST, "whole"), "of a group and of all")):
            with self.subTest(why):
                self.assertEqual(ra.conflicts(profile(one, other)), [])

    def test_rules_of_a_replaced_document_say_nothing(self):
        made = profile(rule("margin_left", 30), rule("margin_left", 25), sources=2)
        made.sources[0].replaced = True
        self.assertEqual(ra.conflicts(made), [])
        self.assertEqual(chosen(made), {"margin_left": 25})


class SupportTests(unittest.TestCase):
    def status(self, one, report=ReportSettings(), language="lv"):
        found = ra.support(one, report, language)
        return found.status, found.setting or found.why

    def test_what_fills_in_a_setting(self):
        for one, setting in (
                (rule("font", ["Arial"]), "font"), (rule("font_size", 11), "size"),
                (rule("line_spacing", 1.5), "spacing"), (rule("alignment", "justify"), "align"),
                (rule("first_line", 12.5), "indent"), (rule("margin_left", 30), "margin_left"),
                (rule("page_number", "top_right"), "page_number"), (rule("figure_title", "below"), "figure_title"),
                (rule("figure_colours", "black_and_white"), "grey"), (rule("decimal_mark", "comma"), "numbers"),
                (rule("decimals", 2), "decimals"), (rule("decimals", 3, place="tables"), "decimals")):
            with self.subTest(one.kind):
                self.assertEqual(self.status(one), ("setting", setting))

    def test_what_the_program_cannot_do_says_so(self):
        for one, why in (
                (rule("font", ["Garamond"]), "font"), (rule("font_size", 16), "size"),
                (rule("line_spacing", 1.25), "spacing"), (rule("margin_left", 55), "margin_left"),
                (rule("decimals", 4), "decimals"), (rule("page_size", "letter"), "fixed"),
                (rule("table_title", "below"), "fixed"), (rule("numbering", "by_chapter", place="figures"), "fixed"),
                (rule("table_borders", "all"), "fixed"), (rule("p_decimals", 2), "fixed"),
                (rule("font_size", 14, place="headings"), "as_text_only"), (rule("leading_zero", "no"), "zero_yes")):
            with self.subTest(one.kind):
                self.assertEqual(self.status(one), ("unsupported", why))

    def test_what_every_report_has(self):
        for one in (rule("page_size", "a4"), rule("table_title", "above"), rule("numbering", "continuous"),
                    rule("p_decimals", 3), rule("p_notation", "exact"), rule("software"), rule("leading_zero", "yes"),
                    rule("line_spacing", 1, place="tables"), rule("font_size", 10, AT_LEAST, "figures"),
                    rule("font_size", 12, place="headings")):
            with self.subTest(one.kind):
                self.assertEqual(self.status(one)[0], "always")

    def test_the_rest_is_for_the_researcher(self):
        for kind in ("length", "parts", "abstract", "ai_use", "ethics_approval", "informed_consent", "plagiarism",
                     "minimum_sources", "minimum_sample", "effect_size", "assumptions", "other_formatting"):
            with self.subTest(kind):
                value = {"length": 40, "ai_use": "disclose", "minimum_sources": 40, "minimum_sample": 30,
                         "parts": ["abstract"]}.get(kind)
                self.assertEqual(self.status(rule(kind, value))[0], "check")

    def test_the_zero_follows_the_notation(self):
        self.assertEqual(self.status(rule("leading_zero", "no"), language="en")[0], "always")
        self.assertEqual(self.status(rule("leading_zero", "yes"), language="en")[0], "unsupported")

    def test_every_kind_has_an_answer_in_every_place(self):
        for kind in KINDS.values():
            for place in PLACES:
                for value in (None, 3, 12, *(kind.choices or ("x",)), ["Arial"]):
                    one = Rule(kind=kind.key, place=place, value=value if kind.value != "number" or
                               isinstance(value, int) else None)
                    self.assertIn(ra.support(one, ReportSettings(), "en").status, ra.SUPPORTS)


class PreviewTests(unittest.TestCase):
    def test_only_confirmed_rules_are_offered(self):
        for state in (PROPOSED, REJECTED, DEFERRED):
            with self.subTest(state):
                self.assertEqual(ra.changes(profile(rule("margin_left", 30, state=state)), ReportSettings(), "en"), [])

    def test_the_present_and_the_proposed_value_with_the_rules_behind_it(self):
        made = profile(rule("margin_left", 30), rule("font", ["Times New Roman"]))
        font, left = ra.changes(made, ReportSettings(), "en")
        self.assertEqual((font.setting, font.same), ("font", True))
        self.assertEqual((left.now, left.then, left.rules), (25.4, 30, (made.rules[0],)))

    def test_what_is_only_allowed_waits(self):
        ticked = {strength: ra.changes(profile(rule("font_size", 11, strength=strength)), ReportSettings(), "en")[0].ticked
                  for strength in (REQUIRED, RECOMMENDED, OPTIONAL, CONDITIONAL, UNCERTAIN)}
        self.assertEqual(ticked, {REQUIRED: True, RECOMMENDED: True, OPTIONAL: False, CONDITIONAL: False, UNCERTAIN: False})
        self.assertEqual(ra.changes(profile(rule("font_size", 11, strength=EXAMPLE)), ReportSettings(), "en"), [])

    def test_a_value_that_follows_already_is_kept(self):
        wide = replace(ReportSettings(), layout=replace(APA7, left=35.0))
        self.assertEqual(chosen(profile(rule("margin_left", 30, AT_LEAST)), wide), {})
        self.assertEqual(chosen(profile(rule("margin_left", 30, AT_LEAST))), {"margin_left": 30})
        self.assertEqual(chosen(profile(rule("font", ["Calibri", "Times New Roman"], ONE_OF))), {})

    def test_two_rules_that_agree_give_one_value(self):
        made = profile(rule("font_size", 11, AT_LEAST), rule("font_size", [10, 11], ONE_OF))
        self.assertEqual(chosen(made), {"size": 11})

    def test_only_what_was_chosen_reaches_the_report(self):
        made = profile(rule("margin_left", 30), rule("line_spacing", 1.5), rule("figure_colours", "black_and_white"),
                       rule("decimals", 3), rule("decimal_mark", "comma"), rule("font", ["Arial"]),
                       rule("alignment", "justify"), rule("first_line", 12.5), rule("page_number", "top_right"))
        report = ReportSettings(title="T", language="en")
        every = ra.changes(made, report, "en")
        self.assertEqual(ra.with_changes(report, [], "en"), {})
        self.assertEqual(ra.with_changes(report, [c for c in every if c.setting == "spacing"], "en"),
                         {"layout": replace(APA7, spacing=1.5)})
        full = ra.with_changes(report, every, "en")
        self.assertEqual(full, {"grey": True, "decimals": "calculated", "numbers": "comma", "layout": ReportLayout(
            left=30.0, spacing=1.5, font="Arial", align="justify", indent=12.5, page_number="top_right")})
        after = replace(report, **full)
        self.assertEqual((after.title, after.sections_off), ("T", frozenset()))
        self.assertTrue(all(c.same for c in ra.changes(made, after, "en")))
        self.assertTrue(all(ra.follows(r, after, "en") for r in made.rules))
        self.assertEqual(ReportSettings.from_dict(json.loads(json.dumps(after.to_dict()))), after)

    def test_a_copied_programme_gives_what_the_built_in_one_gives(self):
        for programme in rp.offered():
            with self.subTest(programme.id):
                copy = store.copy_of_programme(programme, "lv")
                self.assertEqual(ra.changes(copy, ReportSettings(), "lv"), [], "nothing is confirmed yet")
                for one in copy.rules:
                    one.decide(CONFIRMED)
                self.assertEqual(ra.conflicts(copy), [])
                mine = ra.with_changes(ReportSettings(), ra.changes(copy, ReportSettings(), "lv"), "lv")
                theirs = {k: v for k, v in programme.settings().items() if k != "programme"}
                self.assertEqual(mine, theirs)


class VersionTests(unittest.TestCase):
    def test_a_version_is_given_once_and_changes_with_what_is_confirmed(self):
        made = profile(rule("margin_left", 30), rule("line_spacing", 1.5, state=PROPOSED))
        self.assertEqual((made.version, made.freeze(), made.freeze(), made.version), (0, 1, 1, 1))
        made.rules[1].note = "ask"
        self.assertEqual(made.version, 1, "a note changes no report")
        made.rules[1].decide(CONFIRMED)
        self.assertEqual((made.version, made.freeze()), (0, 2))
        made.rules[1].decide(REJECTED)
        self.assertEqual(made.version, 1, "the same rules are the same version again")

    def test_the_copy_holds_the_confirmed_rules_with_their_evidence(self):
        made = profile(rule("margin_left", 30, where={"page": 4}), rule("font_size", 12, state=PROPOSED),
                       rule("ai_use", "disclose"), sources=1)
        copy = ra.snapshot(made, ra.changes(made, ReportSettings(), "en"))
        self.assertEqual([r["kind"] for r in copy["rules"]], ["margin_left", "ai_use"])
        self.assertEqual((copy["rules"][0]["words"], copy["rules"][0]["where"]), ("margin_left 30", {"page": 4}))
        self.assertEqual((copy["version"], copy["fingerprint"], copy["counts"]["proposed"]), (1, made.fingerprint(), 1))
        self.assertEqual(copy["changes"], [{"setting": "margin_left", "from": 25.4, "to": 30,
                                            "rules": [made.rules[0].id]}])
        again = Profile.from_dict(json.loads(json.dumps(copy)))
        self.assertEqual(again.fingerprint(), made.fingerprint())
        made.rules[0].correct(value=20)
        self.assertEqual(copy["rules"][0]["value"], 30, "a copy does not change with the profile")


class ProjectTests(unittest.TestCase):
    def setUp(self):
        from project_session import ProjectBinding
        from workspace_state import ResearchSession

        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.session = ResearchSession()
        self.projects = ProjectBinding(self.session, self.root)

    def apply(self, made):
        from workspace_state import AppliedProfile

        chosen_ = ra.changes(made, self.session.report, "en")
        copy = ra.snapshot(made, chosen_)
        self.session.profile_copy = copy
        self.session.update_report(programme=None, profile=AppliedProfile.from_dict(copy),
                                   **ra.with_changes(self.session.report, chosen_, "en"))

    def test_the_project_keeps_the_copy_and_the_settings(self):
        made = profile(rule("margin_left", 30), rule("ai_use", "disclose"))
        self.projects.create("Thesis")
        self.apply(made)
        store_ = self.projects.project
        reference = self.session.report.profile
        self.assertEqual((reference.id, reference.version), (made.id, 1))
        self.assertEqual(ReportSettings.from_dict(store_.report_settings()), self.session.report)
        kept = store_.requirement_profile(reference.id, reference.fingerprint)
        self.assertEqual([r["words"] for r in kept["rules"]], ["margin_left 30", "ai_use disclose"])
        self.assertEqual(store_.requirement_profile(reference.id, "0" * 64), {})
        # Another version is another copy; the first stays what it was.
        made.rules[0].correct(value=35)
        self.apply(made)
        self.assertEqual(self.session.report.profile.version, 2)
        self.assertEqual(store_.requirement_profile(reference.id, reference.fingerprint), kept)

    def test_a_profile_applied_before_there_was_a_project(self):
        import pandas as pd

        made = profile(rule("margin_left", 30))
        self.session.set_dataset(pd.DataFrame({"a": [1, 2, 3]}), "a.csv")
        self.apply(made)
        self.projects.create("Later")
        reference = self.session.report.profile
        self.assertTrue(self.projects.project.requirement_profile(reference.id, reference.fingerprint))

    def test_a_backup_and_a_copy_for_an_older_version_keep_the_profile(self):
        """On another computer, without the profile and its document there."""
        from project_session import ProjectBinding
        from workspace_state import ResearchSession

        info = self.projects.create("Thesis")
        made = profile(rule("margin_left", 30), rule("ai_use", "disclose"))
        self.apply(made)
        self.projects.project.record_report_export(["a"], "docx", self.session.report.to_dict())
        report, copy = self.session.report, self.projects.project.requirement_profile(made.id, self.session.report.profile.fingerprint)
        self.projects.close()
        backup = self.projects.store.export_package(info.id, self.root / "thesis.sra")
        older, _ = self.projects.store.export_for_format(info.id, self.root / "older.sra")
        for number, package in enumerate((backup, older)):
            with self.subTest(package.name):
                session = ResearchSession()
                there = ProjectBinding(session, self.root / f"elsewhere-{number}")
                restored, _ = there.store.import_package(package)
                there.open(restored.id)
                self.addCleanup(there.close)
                self.assertEqual(session.report, report)
                self.assertEqual(there.project.requirement_profile(made.id, report.profile.fingerprint), copy)
                self.assertEqual(session.profile_copy, copy)
                self.assertEqual([r["words"] for r in copy["rules"]], ["margin_left 30", "ai_use disclose"])
                self.assertEqual(ReportSettings.from_dict(there.project.last_report_export()["settings"]), report)

    def test_an_older_program_leaves_the_copy_of_the_profile_alone(self):
        """A build that does not know the entry opens the project, saves its
        own settings beside it, and the copy is still there afterwards."""
        import sqlite3
        from contextlib import closing

        info = self.projects.create("Thesis")
        made = profile(rule("margin_left", 30))
        self.apply(made)
        fingerprint = self.session.report.profile.fingerprint
        self.projects.close()
        with closing(sqlite3.connect(info.path / "project.sqlite3")) as db, db:
            before = db.execute("SELECT detail FROM events WHERE kind = 'requirement_profile'").fetchall()
            db.execute("INSERT INTO events (at, kind, detail) VALUES ('2026-01-01T00:00:00', 'report_settings', '{}')")
        self.projects.open(info.id)
        self.assertEqual(len(before), 1)
        self.assertTrue(self.projects.project.requirement_profile(made.id, fingerprint))
        self.assertEqual(self.session.report.profile, None)

    def test_an_export_remembers_its_settings(self):
        self.projects.create("Thesis")
        store_ = self.projects.project
        store_.record_report_export(["a"], "docx")
        self.apply(profile(rule("margin_left", 30)))
        store_.record_report_export(["a", "b"], "docx", self.session.report.to_dict())
        newest, older = store_.report_exports()
        self.assertEqual((newest["runs"], older["runs"], older["settings"]), (["a", "b"], ["a"], {}))
        self.assertEqual(ReportSettings.from_dict(newest["settings"]), self.session.report)
        self.assertEqual(store_.last_report_export()["runs"], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
