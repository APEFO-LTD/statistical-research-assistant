"""SPSS files the program meets: what it opens, and what it says of the rest
(docs/SPSS_INTEROPERABILITY.md).

A weight set in SPSS (Data → Weight Cases) travels inside a .sav file. The
program has no weights, so the results of such a file differ from SPSS
output; before D30 nothing said so. Portable files, syntax and output are
refused with the way out, and syntax is never run.
"""

from __future__ import annotations

from pathlib import Path
import struct
import sys
import tempfile
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT, ROOT / "tests"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import data_loader  # noqa: E402
from data_loader import ImportOptions, load_dataset_with_report  # noqa: E402

WEIGHT_AT = 76          # the header's int32: the weight variable's place among the 8-byte slots


class _Files(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def weighted(self, name: str = "weighted.sav", *, slot: int = 42) -> Path:
        """As GNU PSPP writes WEIGHT BY w: a 12-byte text takes two slots and a
        300-byte one is split in segments of 32 and 6, so w is slot 42."""
        import pyreadstat

        frame = pd.DataFrame({"id": [1.0, 2.0], "city": ["Rīga", "Liepāja    "],
                              "long": ["a" * 300, "b"], "w": [0.5, 2.0], "score": [3.5, 4.5]})
        path = self.folder / name
        pyreadstat.write_sav(frame, str(path), compress=name.endswith(".zsav"),
                             variable_measure={"w": "scale", "score": "scale"})
        data = bytearray(path.read_bytes())
        struct.pack_into("<i", data, WEIGHT_AT, slot)
        path.write_bytes(bytes(data))
        return path


class WeightTests(_Files):
    def test_the_weight_of_a_file_is_named_and_said_not_to_be_used(self):
        for name in ("weighted.sav", "weighted.zsav"):
            with self.subTest(name=name):
                frame, report = load_dataset_with_report(self.weighted(name))
                self.assertEqual(report.weight, "w")
                self.assertEqual(frame["w"].tolist(), [0.5, 2.0], "the column itself is kept")
                said = [w for w in report.warnings if "weight" in w]
                self.assertEqual(len(said), 1)
                self.assertIn("'w'", said[0])
                self.assertIn("unweighted", said[0])

    def test_an_unweighted_file_says_nothing(self):
        frame, report = load_dataset_with_report(self.weighted(slot=0))
        self.assertIsNone(report.weight)
        self.assertFalse([w for w in report.warnings if "weight" in w])
        self.assertEqual(len(frame), 2)

    def test_a_weight_that_cannot_be_named_is_still_said(self):
        """A place that is not a variable (a damaged header) stops nothing."""
        for slot in (3, 400, -5):
            frame, report = load_dataset_with_report(self.weighted(slot=slot))
            self.assertEqual(report.weight, "")
            self.assertTrue([w for w in report.warnings if "unweighted" in w])
            self.assertEqual(len(frame), 2)

    def test_a_renamed_weight_has_the_name_shown_in_the_table(self):
        import data_export as de

        original = "Svars (apsekojums)"
        frame = pd.DataFrame({"x": [1.0, 2.0], original: [0.5, 1.5]})
        path = self.folder / "renamed.sav"
        de.write_sav(path, frame, de.build_codebook(frame, "demo.csv"))
        data = bytearray(path.read_bytes())
        struct.pack_into("<i", data, WEIGHT_AT, 2)
        path.write_bytes(bytes(data))
        _, report = load_dataset_with_report(path)
        self.assertEqual(report.weight, original)

    def test_the_data_page_says_it_before_the_first_analysis(self):
        from workspace_harness import Workspace
        from workspace_text import t

        path = self.weighted()
        for language in ("en", "lv", "ru"):
            ws = Workspace(language=language)
            self.addCleanup(ws.close)
            ws.run(ws.app.load_path(str(path)))
            self.assertEqual(ws.app.route, "data")
            ws.find("data-weighted")
            self.assertTrue(ws.has_text(t(language, "data.weighted.body", name="w")))
            ws.run(ws.app.load_sample("sample_scale.csv"))
            self.assertFalse(ws.find_all("data-weighted"), "another file has no weight")


class OtherSpssFilesTests(_Files):
    """Refused, each with the way out; nothing in them is run."""

    def refusal(self, name: str, content: bytes) -> str:
        path = self.folder / name
        path.write_bytes(content)
        with self.assertRaises(ValueError) as caught:
            load_dataset_with_report(path)
        self.assertEqual(path.read_bytes(), content)
        return str(caught.exception)

    def test_a_portable_file_leads_to_sav(self):
        message = self.refusal("old.por", b"\xc1\xe2\xc3\xc9\xc9 SPSS PORT FILE")
        self.assertIn(".por", message)
        self.assertIn(".sav", message)
        self.assertIn("missing", message, "why it is not simply opened")

    def test_syntax_is_never_run(self):
        marker = self.folder / "made-by-syntax.txt"
        message = self.refusal("job.sps", f'HOST COMMAND=["touch {marker}"].\nGET FILE="x.sav".'
                               .encode())
        self.assertIn("never run", message)
        self.assertFalse(marker.exists())

    def test_output_is_not_data(self):
        self.assertIn("output", self.refusal("results.spv", b"PK\x03\x04"))

    def test_every_supported_format_is_named(self):
        message = self.refusal("notes.docx", b"PK\x03\x04")
        for suffix in data_loader.SUPPORTED_EXTENSIONS:
            self.assertIn(suffix, message)

    def test_the_file_dialog_offers_only_what_opens(self):
        from workspace_shell import DATA_EXTENSIONS

        self.assertEqual({f".{e}" for e in DATA_EXTENSIONS}, data_loader.SUPPORTED_EXTENSIONS)


class PageTests(_Files):
    def test_a_weighted_file_after_a_plain_one_leaves_the_page_alive(self):
        """The note about the weight stands above the preparation tools, which
        are kept between renders (Issue #80). When it appeared, they changed
        places, were frozen with the page, and the page could not be shown
        any more (docs D38)."""
        from workspace_harness import Workspace

        plain = self.folder / "plain.csv"
        plain.write_text("a,b\n1,2\n3,4\n5,7\n", encoding="utf-8")
        ws = Workspace(language="lv")
        self.addCleanup(ws.close)
        self.assertTrue(ws.run(ws.app.load_path(str(plain))))
        ws.app.navigate("data")
        ws.segment("data-view", "data-view-prepare")
        ws.click("data-prepare")
        panel = ws.app.pages["data"]._preparation[0]
        for path in (self.weighted(), plain):
            self.assertTrue(ws.run(ws.app.load_path(str(path))))
            ws.app.navigate("data")
            self.assertEqual(bool(ws.find_all("data-weighted")), path != plain)
            self.assertFalse(ws.has_text("Frozen controls"))
            self.assertIs(ws.app.pages["data"]._preparation[0], panel)
            self.assertFalse(getattr(panel, "_frozen", False))


class ValuesTests(_Files):
    def test_codes_stay_values_when_asked(self):
        """The option of the import, unchanged by this work."""
        import pyreadstat

        path = self.folder / "codes.sav"
        pyreadstat.write_sav(pd.DataFrame({"q": [1.0, -9.0]}), str(path),
                             missing_ranges={"q": [-9]})
        frame, report = load_dataset_with_report(path)
        self.assertTrue(pd.isna(frame["q"][1]))
        self.assertEqual(report.metadata["q"]["missing_codes"], ["-9"])
        frame, _ = load_dataset_with_report(path, ImportOptions(user_missing="codes"))
        self.assertEqual(frame["q"].tolist(), [1.0, -9.0])


if __name__ == "__main__":
    unittest.main()
