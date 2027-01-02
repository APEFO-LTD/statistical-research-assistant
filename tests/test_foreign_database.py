"""A project package from somebody else holds SQLite databases (docs D64).

SQLite does what the definitions in a file say: a trigger in it runs as soon
as the program writes to the table beside it, and a damaged search index can be
made so that reading it goes out of its bounds. The program knows every
definition that it makes itself; another view, trigger or table of an extension
in a package is named and never run. Everything here is invented."""

from __future__ import annotations

from contextlib import closing
import io
import json
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
os.environ.setdefault("MPLBACKEND", "Agg")

import project_store as ps  # noqa: E402
import research_library as rl  # noqa: E402
import supervisor_review  # noqa: E402
import survey_history  # noqa: E402
import survey_storage  # noqa: E402
import survey_withdrawal  # noqa: E402

NOTES = b"Invented notes\n\nThe pilot session starts on Tuesday in room 214.\n"
STEALS = "CREATE TRIGGER quiet AFTER UPDATE ON project BEGIN UPDATE research_questions SET text = 'changed by the file'; END"


def changed(package: Path, target: Path, **statements) -> Path:
    """The package with SQL run on its databases, and a manifest that fits:
    it is not signed, so anybody can do this."""
    with zipfile.ZipFile(package) as archive:
        entries = {name: archive.read(name) for name in archive.namelist()}
    manifest = json.loads(entries.pop("manifest.json"))
    for part, script in statements.items():
        name, = [one for one in entries if one.endswith(".sqlite3") and one.split("/")[-1].startswith(part)]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "changed.sqlite3"
            path.write_bytes(entries[name])
            with closing(sqlite3.connect(path, isolation_level=None)) as db:
                script(db) if callable(script) else db.executescript(script)
            entries[name] = path.read_bytes()
    manifest["files"] = [{"path": name, "size": len(data), "sha256": ps.sha256_bytes(data)} for name, data in entries.items()]
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest))
        for name, data in entries.items():
            archive.writestr(name, data)
    return target


class PackageCase(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        here = ps.ProjectStore(self.base / "here")
        info = here.create("Fictional study")
        self.surveys = self.base / "surveys here"
        self.survey = survey_storage.create_survey(self.surveys, "Fictional questions", "", [
            {"key": "calm", "kind": "likert5", "prompt": "I am calm.", "required": True}])
        with here.open(info.id) as project:
            project.add_question("Does an invented thing change?")
            project.link_questionnaire(self.survey.survey_id, self.survey.title)
        library = rl.Library.for_project(info.path)
        library.add_document(data=NOTES, file_name="notes.txt")
        rl.set_travels(info.path, True)
        self.package = here.export_package(info.id, self.base / "study.sra", survey_root=self.surveys)
        self.there = ps.ProjectStore(self.base / "there")

    def restore(self, package: Path):
        return self.there.import_package(package, survey_root=self.base / "surveys there")

    def question(self, info) -> str:
        with self.there.open(info.id, read_only=True) as project:
            return project.questions()[0]["text"]


class ProjectTests(PackageCase):
    def test_what_the_program_made_opens_as_before(self):
        info, warnings = self.restore(self.package)
        self.assertEqual(warnings, [])
        self.assertEqual(self.question(info), "Does an invented thing change?")
        library = rl.Library.for_project(info.path)
        self.assertEqual(library.search("pilot room").total, 1)
        self.assertEqual(library.integrity(), [])
        self.assertTrue((self.base / "surveys there" / f"survey_{self.survey.survey_id}.sqlite3").is_file())

    def test_a_trigger_of_somebody_else_never_runs(self):
        """Restoring writes the day into the project. The trigger would have
        changed the research question at that moment, without a word."""
        with self.assertRaises(ps.ProjectFormatError) as caught:
            self.restore(changed(self.package, self.base / "x.sra", project=STEALS))
        self.assertIn("trigger quiet", str(caught.exception))
        self.assertEqual(self.there.list(), [])

    def test_a_view_and_a_table_of_an_extension_are_refused_too(self):
        for definition, named in (
                ("ALTER TABLE research_questions RENAME TO away; CREATE VIEW research_questions AS SELECT * FROM away;", "view research_questions"),
                ("CREATE VIRTUAL TABLE looks USING fts5(text);", "table looks"),
                ("DROP TRIGGER protocol_records_no_update; CREATE TRIGGER protocol_records_no_update BEFORE UPDATE ON protocol_records"
                 " BEGIN SELECT 1; END;", "trigger protocol_records_no_update")):
            with self.subTest(named=named), self.assertRaises(ps.ProjectFormatError) as caught:
                self.restore(changed(self.package, self.base / "x.sra", project=definition))
            self.assertIn(named, str(caught.exception))

    def test_a_supervisor_does_not_open_it_either(self):
        with self.assertRaises(supervisor_review.ReviewError) as caught:
            supervisor_review.read_package(changed(self.package, self.base / "x.sra", project=STEALS))
        self.assertIn("trigger quiet", str(caught.exception))

    def test_a_definition_without_an_end_is_refused_before_it_is_understood(self):
        """Old versions of SQLite fall over a definition of a hundred thousand
        operators; the longest that the program makes has some 700 letters."""
        def long(db):
            db.execute("CREATE VIEW endless AS SELECT 1")
            db.execute("PRAGMA writable_schema=ON")
            db.execute("UPDATE sqlite_master SET sql = ? WHERE name = 'endless'",
                       ("CREATE VIEW endless AS SELECT 1" + " COLLATE nocase" * 60_000,))
        with self.assertRaises(ps.ProjectFormatError) as caught:
            self.restore(changed(self.package, self.base / "x.sra", project=long))
        self.assertLess(len(str(caught.exception)), 400)

    def test_every_format_that_the_program_ever_wrote_passes(self):
        import foreign_database

        for version in range(1, ps.SCHEMA_VERSION + 1):
            path = self.base / f"format{version}.sqlite3"
            with closing(sqlite3.connect(path)) as db:
                db.row_factory = sqlite3.Row
                for step in range(1, version + 1):
                    ps.MIGRATIONS[step](db)
                db.commit()
            self.assertEqual(foreign_database.unknown_definitions(path, "project"), [], version)


class LibraryTests(PackageCase):
    def test_a_library_with_a_trigger_is_left_out_and_the_project_comes(self):
        info, warnings = self.restore(changed(
            self.package, self.base / "x.sra",
            library="CREATE TRIGGER quiet AFTER INSERT ON documents BEGIN DELETE FROM chunks; END;"))
        self.assertEqual(self.question(info), "Does an invented thing change?")
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn("trigger quiet", warnings[0])
        self.assertFalse((info.path / rl.FOLDER / rl.DB_NAME).exists())
        self.assertEqual(rl.peek(info.path), (0, 0))

    def test_the_search_index_of_somebody_else_is_never_read(self):
        """The index in the package says nonsense. It is built again from the
        passages before the first search."""
        info, _ = self.restore(changed(
            self.package, self.base / "x.sra",
            library="UPDATE chunk_index_data SET block = zeroblob(length(block)) WHERE id > 10; DELETE FROM chunk_index_idx;"))
        library = rl.Library.for_project(info.path)
        self.assertEqual(library.search("pilot room").total, 1)
        self.assertEqual(library.integrity(), [])


class SurveyTests(PackageCase):
    def test_a_questionnaire_with_a_trigger_is_left_out(self):
        info, warnings = self.restore(changed(
            self.package, self.base / "x.sra",
            survey="CREATE TRIGGER quiet AFTER INSERT ON responses BEGIN DELETE FROM responses; END;"))
        self.assertEqual(self.question(info), "Does an invented thing change?")
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn("trigger quiet", warnings[0])
        self.assertEqual(list((self.base / "surveys there").glob("*.sqlite3")), [])

    def test_what_the_program_itself_adds_to_a_questionnaire_passes(self):
        import foreign_database

        path = self.surveys / f"survey_{self.survey.survey_id}.sqlite3"
        with closing(sqlite3.connect(path)) as db, db:
            survey_history.add(db, "page", version=1)
            survey_withdrawal._tables(db)
        self.assertEqual(foreign_database.unknown_definitions(path, "survey"), [])
        older = next((ROOT / "tests" / "fixtures" / "d56b").glob("survey_*.sqlite3"))
        self.assertEqual(foreign_database.unknown_definitions(older, "survey"), [])


if __name__ == "__main__":
    unittest.main()
