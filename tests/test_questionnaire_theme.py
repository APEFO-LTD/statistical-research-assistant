"""The look of the page for participants as values (docs D57, S3): what the
format takes, that nothing but values gets into a page, and that what has to be
read can be read."""

from __future__ import annotations

import base64
import copy
import io
import json
from pathlib import Path
import random
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import questionnaire_theme as qt  # noqa: E402
from workspace_tokens import contrast_ratio  # noqa: E402


def drawn(size=(60, 40), kind="PNG", **more) -> bytes:
    from PIL import Image

    out = io.BytesIO()
    Image.effect_noise(size, 90).convert("RGB").save(out, kind, **more)
    return out.getvalue()


class BuiltInTests(unittest.TestCase):
    def test_all_five_in_light_and_dark_can_be_read(self):
        self.assertEqual([theme["name"] for theme in qt.BUILT_IN.values()], ["SAYVIQ Default", "Academic", "Minimal", "Modern", "High Contrast"])
        for key in qt.BUILT_IN:
            for scheme in qt.SCHEMES:
                theme = qt.checked(qt.built_in(key, scheme))
                self.assertEqual(qt.contrast(theme), [], (key, scheme))
                self.assertEqual(qt.unreadable(theme), [])

    def test_the_default_is_the_look_that_the_page_had(self):
        colours = qt.BUILT_IN["default"]["light"]
        self.assertEqual((colours["accent"], colours["ink"], colours["text"], colours["muted"], colours["line"], colours["edge"], colours["chosen"]),
                         ("#163a5f", "#14181f", "#2a333f", "#556173", "#ccd4df", "#6b7785", "#e6edf6"))

    def test_a_copy_of_a_theme_is_a_copy(self):
        one = qt.built_in("modern")
        one["light"]["page"] = "#000000"
        self.assertNotEqual(qt.BUILT_IN["modern"]["light"]["page"], "#000000")


class FormatTests(unittest.TestCase):
    def wrong(self, **changes) -> str:
        theme = copy.deepcopy(qt.built_in())
        for path, value in changes.items():
            place, *rest = path.split("__")
            if rest:
                theme[place] = {**theme[place], rest[0]: value}
            else:
                theme[place] = value
        with self.assertRaises(qt.ThemeError, msg=changes) as caught:
            qt.checked(theme)
        return caught.exception.reason

    def test_only_what_the_format_knows(self):
        self.assertEqual(self.wrong(css="body{display:none}"), "unknown")
        self.assertEqual(self.wrong(format="sayviq-presentation"), "theme")
        self.assertEqual(self.wrong(format_version=2), "newer")
        self.assertEqual(self.wrong(name=""), "theme_name")
        self.assertEqual(self.wrong(name="x" * 61), "theme_name")
        self.assertEqual(self.wrong(letters__face="Comic Sans"), "unknown")

    def test_a_colour_is_six_digits_and_nothing_else(self):
        for value in ("red", "#fff", "#12345g", "#123456;}", "rgb(0,0,0)", "var(--x)", "url(https://example.org)", 0, None, "#1234567", "#123456\n"):
            self.assertEqual(self.wrong(light__page=value), "colour", value)
        theme = qt.built_in()
        del theme["light"]["page"]
        with self.assertRaises(qt.ThemeError):
            qt.checked(theme)

    def test_numbers_and_names_have_limits(self):
        for path, value in (("letters__size", 15), ("letters__size", 23), ("letters__size", 17.5), ("letters__size", "17"), ("letters__size", True), ("letters__lines", 100),
                            ("shape__corners", -1), ("shape__corners", 99), ("shape__width", 10), ("letters__spacing", 50)):
            self.assertEqual(self.wrong(**{path: value}), "number", (path, value))
        for path in ("letters__text", "letters__headings", "shape__density", "shape__buttons", "shape__answers", "progress", "scheme"):
            self.assertEqual(self.wrong(**{path: "}body{display:none"}), "choice", path)

    def test_what_is_not_said_has_a_value(self):
        self.assertEqual(qt.checked({"format": "sayviq-theme", "format_version": 1, "name": "SAYVIQ Default"}), qt.checked(qt.built_in()))

    def test_no_text_of_a_theme_gets_into_the_style(self):
        """A theme from a stranger: whatever stands in it, the style holds
        checked values between names of its own."""
        r = random.Random(9)
        shape = re.compile(r':root\{color-scheme:only light;(--[a-z]+:[^;{}<>\\]+;)+\}\n')
        for _ in range(200):
            theme = qt.built_in(r.choice(list(qt.BUILT_IN)))
            theme["name"] = r.choice(["</style><script>", "}*{display:none}", "ok"])
            for colour in qt.COLOURS:
                theme["light"][colour] = f"#{r.getrandbits(24):06x}"
            theme["letters"]["size"], theme["shape"]["corners"] = r.randint(16, 22), r.randint(0, 24)
            text = qt.css(qt.checked(theme))
            self.assertRegex(text, shape)
            self.assertNotIn("script", text)
            self.assertNotIn("display", text)

    def test_the_style_follows_the_device_only_where_that_is_chosen(self):
        self.assertNotIn("@media", qt.css(qt.built_in()))
        text = qt.css(qt.built_in("modern", "device"))
        self.assertIn("@media (prefers-color-scheme:dark){:root{color-scheme:only dark;", text)
        self.assertIn("color-scheme:only dark", qt.css(qt.built_in("modern", "dark")))


class ContrastTests(unittest.TestCase):
    def test_a_pair_that_is_too_low_is_named_with_a_better_colour(self):
        theme = qt.built_in()
        theme["light"]["muted"] = "#b9bec6"
        found, = qt.contrast(theme)
        self.assertEqual((found["scheme"], found["front"], found["behind"], found["least"]), ("light", "muted", "page", 4.5))
        self.assertLess(found["ratio"], 2)
        self.assertGreaterEqual(contrast_ratio(found["better"], "#ffffff"), 4.5)

    def test_the_nearest_colour_is_near(self):
        self.assertEqual(qt.nearest("#163a5f", "#ffffff", 4.5), "#163a5f", "a good one stays")
        better = qt.nearest("#808080", "#ffffff", 4.5)
        self.assertLess(contrast_ratio(better, "#ffffff"), 4.8, "no darker than it has to be")
        for behind in ("#777777", "#ffffff", "#000000", "#ff0000", "#00ff00"):
            for colour in ("#777777", "#123456", "#fedcba"):
                self.assertGreaterEqual(contrast_ratio(qt.nearest(colour, behind, 4.5), behind), 4.5, (colour, behind))

    def test_the_scheme_that_nobody_sees_is_not_judged(self):
        theme = qt.built_in("default", "light")
        theme["dark"]["text"] = theme["dark"]["page"]
        self.assertEqual(qt.contrast(theme), [])
        theme["scheme"] = "device"
        self.assertTrue(qt.unreadable(theme))

    def test_what_has_to_be_told_can_be_read_in_every_theme(self):
        r = random.Random(4)
        for _ in range(300):
            colours = {name: f"#{r.getrandbits(24):06x}" for name in qt.COLOURS}
            self.assertGreaterEqual(contrast_ratio(qt.told(colours), colours["page"]), 4.5)

    def test_the_star_of_a_question_can_be_seen_in_every_theme(self):
        for key in qt.BUILT_IN:
            for scheme in ("light", "dark"):
                colours = qt.BUILT_IN[key][scheme]
                self.assertGreaterEqual(contrast_ratio(qt.star(colours), colours["page"]), 4.4, (key, scheme))
        self.assertEqual(qt.star(qt.BUILT_IN["default"]["light"]), "#a11212")

    def test_what_follows_from_three_colours_can_be_read(self):
        """If the three can."""
        for accent, page, ink in (("#163a5f", "#ffffff", "#14181f"), ("#7a1f3d", "#fffaf2", "#1b1210"), ("#0b5f73", "#eef4f5", "#0e2329"), ("#ffd166", "#101418", "#f4f7fb")):
            theme = {**qt.built_in(), "light": qt.derived(accent, page, ink)}
            self.assertEqual(qt.contrast(theme), [], accent)
        for accent in ("#163a5f", "#b3261e", "#1f4a3d", "#5b2a86", "#ffcc00"):
            self.assertEqual(qt.contrast({**qt.built_in("default", "dark"), "dark": qt.dark_of(accent)}), [], accent)


class PictureTests(unittest.TestCase):
    def test_a_picture_is_written_anew_without_what_stood_beside_it(self):
        from PIL import Image

        exif = Image.Exif()
        exif[0x010E], exif[0x013B] = "taken at home", "Anna Example"
        for kind, more in (("JPEG", {"exif": exif, "comment": b"secret words"}), ("PNG", {}), ("WEBP", {"exif": exif})):
            raw = drawn(kind=kind, **more)
            made = qt.picture(raw, "logo")
            self.assertRegex(made, r"^data:image/(png|webp);base64,")
            inside = base64.b64decode(made.split(",")[1])
            for word in (b"taken at home", b"Anna", b"secret"):
                self.assertNotIn(word, inside)

    def test_a_large_one_gets_smaller(self):
        from PIL import Image

        made = qt.picture(drawn((3000, 2600), "JPEG"), "background")
        inside = base64.b64decode(made.split(",")[1])
        self.assertLessEqual(len(inside), qt.PICTURE_MOST)
        with Image.open(io.BytesIO(inside)) as image:
            self.assertLessEqual(max(image.size), 1920)

    def test_what_is_no_picture_is_refused(self):
        for raw in (b"", b"<svg onload='alert(1)'/>", b"GIF89a" + b"\0" * 40, drawn()[:50], b"\x89PNG\r\n\x1a\n" + b"\0" * 100):
            with self.assertRaises(qt.ThemeError):
                qt.picture(raw, "logo")

    def test_no_other_reader_of_pictures_sees_the_file(self):
        """Pillow knows some forty formats. A theme from somebody else has only
        three to choose from, so a fault in reading the others is no way in."""
        from PIL import Image

        asked = []

        def reader(stream, name=None):
            asked.append(name)
            raise SyntaxError("not mine")

        before = list(Image.ID)
        Image.register_open("TRAP", reader, lambda prefix: True)
        Image.ID.insert(0, Image.ID.pop(Image.ID.index("TRAP")))
        try:
            for raw in (b"TRAP" * 40, b"II*\0" + b"\0" * 60):
                with self.assertRaises(qt.ThemeError):
                    qt.picture(raw, "logo")
            self.assertRegex(qt.picture(drawn(), "logo"), r"^data:image/(png|webp);base64,")
        finally:
            Image.ID[:] = before
            Image.OPEN.pop("TRAP", None)
        self.assertEqual(asked, [])

    def test_a_logo_says_what_it_shows(self):
        theme, image = qt.built_in(), qt.picture(drawn(), "logo")
        theme["logo"] = {"image": image, "says": "", "allowed_by": ""}
        with self.assertRaises(qt.ThemeError) as caught:
            qt.checked(theme)
        self.assertEqual(caught.exception.reason, "logo_says")
        theme["logo"]["says"] = "An invented institute"
        self.assertEqual(qt.checked(theme)["logo"]["says"], "An invented institute")

    def test_an_address_is_no_picture(self):
        for image in ("https://example.org/logo.png", "data:image/svg+xml;base64,PHN2Zy8+", "data:text/html;base64,PGI+", "data:image/png;base64,AAAA", "javascript:alert(1)",
                      qt.picture(drawn(), "logo") + '");}body{display:none}', "data:image/png;base64," + base64.b64encode(b"<script>").decode()):
            theme = qt.built_in()
            theme["background"] = {"image": image}
            with self.assertRaises(qt.ThemeError, msg=image[:40]):
                qt.checked(theme)


class FileTests(unittest.TestCase):
    def test_there_and_back(self):
        theme = qt.built_in("modern", "device")
        theme |= {"name": "Our own, ļoti jauks", "logo": {"image": qt.picture(drawn(), "logo"), "says": "Invented", "allowed_by": "the head"}}
        with tempfile.TemporaryDirectory() as folder:
            path = qt.write(Path(folder) / qt.file_name(theme), theme)
            self.assertEqual(path.name, "Our_own_ļoti_jauks.theme.json")
            again = qt.read(path)
            for name in set(theme) - {"logo"}:
                self.assertEqual(again[name], theme[name], name)
            self.assertEqual(again["logo"]["says"], "Invented")

    def test_a_file_that_is_none(self):
        for raw in (b"", b"[]", b"{", b'{"format": "sayviq-theme"}', b'{"a": 1, "a": 2}', b"\xff\xfe", b"x" * 1_000_000):
            with self.assertRaises(qt.ThemeError):
                qt.read(raw)

    def test_the_shelf(self):
        with tempfile.TemporaryDirectory() as folder:
            shelf = Path(folder) / "themes"
            self.assertEqual(qt.shelf(shelf), {})
            first = qt.keep(shelf, {**qt.built_in(), "name": "b"})
            qt.keep(shelf, {**qt.built_in("academic"), "name": "A"})
            (shelf / "broken.json").write_text("{", encoding="utf-8")
            self.assertEqual([theme["name"] for theme in qt.shelf(shelf).values()], ["A", "b"])
            self.assertEqual(qt.keep(shelf, {**qt.built_in(), "name": "c"}, first), first)
            self.assertEqual([theme["name"] for theme in qt.shelf(shelf).values()], ["A", "c"])
            qt.drop(shelf, first)
            qt.drop(shelf, "../broken")
            self.assertEqual((len(qt.shelf(shelf)), (shelf / "broken.json").exists()), (1, True))
            with self.assertRaises(qt.ThemeError):
                qt.keep(shelf, qt.built_in(), "../x")
            for key in qt.shelf(shelf):
                self.assertEqual(json.loads((shelf / f"{key}.json").read_text(encoding="utf-8"))["format"], "sayviq-theme")


if __name__ == "__main__":
    unittest.main()
