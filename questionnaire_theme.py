"""The look of the page for participants (docs D57, S3): the format
``sayviq-theme``, version 1, five themes to begin with, and the contrast of
every pair of colours that has to be read.

A theme is **values and nothing else**: colours as ``#rrggbb``, numbers within
limits, names from short lists, and at most two pictures that this program has
read and written anew. No style sheet, no script and no address can stand in
it, so a theme from a stranger can make a page ugly and nothing worse.

What a theme cannot do, whatever its values are:

* hide the line that says that this is a trial, an error, or what is missing:
  they bring their own colours (``respondent/page.css``);
* make what a participant has to be told unreadable: :func:`told` replaces a
  colour that cannot be read, and a page that cannot be read is not made
  (:func:`unreadable`);
* give one answer another colour, size or picture than the others.

It holds no word of the questionnaire. Changing it makes no new version of the
questionnaire, only another form of the same one (``survey_forms``).
"""

from __future__ import annotations

import base64
import binascii
import copy
import io
import json
from pathlib import Path
import re
import uuid

import app_identity
from workspace_tokens import contrast_ratio

FORMAT, VERSION = "sayviq-theme", 1
SUFFIX = ".theme.json"
MOST_BYTES = 900_000                     # of a file: two pictures fit in
PICTURE_MOST = 200_000                   # bytes of a picture as it stands in the page
PICTURE_KINDS = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}
SIZES = {"logo": (800, 400), "background": (1920, 1920)}     # pixels at most
TEXT_MOST = 200                          # characters: what a logo says, who allowed it
NAME_MOST = 60

# page: behind everything. card: behind a field. ink: questions and what is
# chosen. text: everything else. muted: hints. line: between questions. edge:
# around a field. accent: headings and buttons, on: words on it. chosen: behind
# the chosen answer. focus: around what has the keyboard.
COLOURS = ("page", "card", "ink", "text", "muted", "line", "edge", "accent", "on", "chosen", "focus")
MAIN = ("accent", "page", "ink")         # from these the others follow (:func:`derived`)
# (what stands on what, the least ratio): WCAG 2.2, 1.4.3 and 1.4.11.
READ = (("text", "page", 4.5), ("text", "card", 4.5), ("ink", "page", 4.5), ("ink", "chosen", 4.5), ("muted", "page", 4.5),
        ("accent", "page", 4.5), ("on", "accent", 4.5), ("edge", "page", 3.0), ("accent", "chosen", 3.0),
        ("focus", "page", 3.0), ("focus", "card", 3.0))
LEAST = 3.0                              # below this nobody can read it, and no page is made
READABLE = 4.5

# Families that a device has. None is loaded and none stands in the file.
FAMILIES = {
    "system": '"Segoe UI",system-ui,-apple-system,Roboto,sans-serif',
    "sans": 'Arial,"Liberation Sans",Helvetica,sans-serif',
    "serif": 'Georgia,"Times New Roman",serif',
    "book": 'Cambria,"Palatino Linotype",Georgia,serif',
}
SCHEMES = ("light", "dark", "device")
DENSITIES = {"close": (.9, .3), "normal": (1.4, .4), "airy": (2.0, .6)}      # rem: around a question, between answers
BUTTONS, ANSWERS, PROGRESS = ("filled", "outlined"), ("plain", "framed"), ("steps", "bar", "words")
# {part: {name: (least, most, usual)}}
NUMBERS = {"letters": {"size": (16, 22, 17), "lines": (140, 190, 155), "spacing": (0, 6, 0)},
           "shape": {"corners": (0, 24, 6), "width": (32, 60, 42)}}


class ThemeError(ValueError):
    """``qlook.error.<reason>``."""

    def __init__(self, reason: str, **values):
        super().__init__(reason)
        self.reason, self.values = reason, values


# ------------------------------------------------------------------ colours
def _rgb(colour: str) -> tuple[int, int, int]:
    return tuple(int(colour[at:at + 2], 16) for at in (1, 3, 5))


def mixed(one: str, other: str, share: float) -> str:
    """``share`` of the first colour, the rest of the second."""
    return "#" + "".join(f"{round(a * share + b * (1 - share)):02x}" for a, b in zip(_rgb(one), _rgb(other)))


def nearest(colour: str, behind: str, least: float) -> str:
    """The colour that is most like this one and can be read on ``behind``:
    the same, darker or lighter in small steps."""
    if contrast_ratio(colour, behind) >= least:
        return colour
    found = []
    for end in ("#000000", "#ffffff"):
        for step in range(1, 101):
            tried = mixed(end, colour, step / 100)
            if contrast_ratio(tried, behind) >= least:
                found.append((step, tried))
                break
    return min(found)[1] if found else max(("#000000", "#ffffff"), key=lambda end: contrast_ratio(end, behind))


def derived(accent: str, page: str, ink: str) -> dict[str, str]:
    """All colours of a scheme from the three that a researcher chooses. What
    follows from them can be read, if they can."""
    dark = contrast_ratio("#ffffff", page) > contrast_ratio("#000000", page)
    chosen = mixed(accent, page, .22 if dark else .12)
    made = {"page": page, "card": page, "ink": ink, "text": mixed(ink, page, .9), "muted": nearest(mixed(ink, page, .66), page, READABLE),
            "line": mixed(ink, page, .2), "edge": nearest(mixed(ink, page, .55), page, 3.2), "accent": accent,
            "on": max(("#ffffff", "#0d1117"), key=lambda one: contrast_ratio(one, accent)), "chosen": chosen,
            "focus": nearest(accent, page, 3.2)}
    return {name: made[name] for name in COLOURS}


def dark_of(accent: str) -> dict[str, str]:
    """A dark scheme that goes with an accent colour."""
    page = mixed(accent, "#0f1318", .05)
    return derived(nearest(mixed(accent, "#ffffff", .55), page, 7.0), page, "#f3f6fa")


def _scheme(text: str) -> dict[str, str]:
    return dict(zip(COLOURS, text.split(), strict=True))


# ------------------------------------------------------------------ the five
def _theme(name: str, light: str, dark: str, letters: dict, shape: dict, progress: str) -> dict:
    return {"format": FORMAT, "format_version": VERSION, "name": name, "scheme": "light", "light": _scheme(light), "dark": _scheme(dark),
            "letters": {"text": "system", "headings": "serif", "size": 17, "lines": 155, "spacing": 0, **letters},
            "shape": {"corners": 6, "width": 42, "density": "normal", "buttons": "filled", "answers": "plain", **shape},
            "progress": progress, "logo": None, "background": None}


BUILT_IN: dict[str, dict] = {
    # The look that the page has had since D56B.
    "default": _theme(f"{app_identity.PRODUCT} Default",
                      "#ffffff #ffffff #14181f #2a333f #556173 #ccd4df #6b7785 #163a5f #ffffff #e6edf6 #1b4b8a",
                      "#10161d #17202a #f4f7fb #dbe2ea #a7b4c3 #2c3947 #8494a6 #9cc2ee #0d1a29 #22344a #d3e6fc", {}, {}, "steps"),
    "academic": _theme("Academic",
                       "#ffffff #ffffff #101211 #23282a #51595a #cfd5d2 #69736f #1f4a3d #ffffff #e4eee9 #1f4a3d",
                       "#121614 #1a201d #f3f6f4 #dde3df #a9b4ae #2d3732 #88958e #a5d6be #0f1f18 #22392f #d2efe1",
                       {"text": "serif"}, {"corners": 2, "width": 38}, "words"),
    "minimal": _theme("Minimal",
                      "#ffffff #ffffff #161616 #2e2e2e #5c5c5c #dedede #757575 #161616 #ffffff #efefef #161616",
                      "#121212 #121212 #f5f5f5 #dcdcdc #ababab #333333 #8f8f8f #f5f5f5 #121212 #2c2c2c #ffffff",
                      {"headings": "system", "size": 18}, {"corners": 4, "width": 36, "density": "airy", "buttons": "outlined"}, "bar"),
    "modern": _theme("Modern",
                     "#f2f6f7 #ffffff #0e2329 #243b42 #4d646b #cddadd #5f757c #0b5f73 #ffffff #d9eef2 #0b5f73",
                     "#0d191d #15262c #eef7f9 #d3e2e6 #9db3b9 #263b42 #7c949b #85d5e5 #06242b #1c3a43 #c7f1f9",
                     {"headings": "system", "size": 18}, {"corners": 16, "width": 40, "answers": "framed"}, "bar"),
    "contrast": _theme("High Contrast",
                       "#ffffff #ffffff #000000 #000000 #262626 #000000 #000000 #0a2a9c #ffffff #fff3a6 #b00020",
                       "#000000 #000000 #ffffff #ffffff #e8e8e8 #ffffff #ffffff #ffe45c #000000 #12357a #5ce1ff",
                       {"headings": "system", "size": 19}, {"corners": 4, "answers": "framed"}, "words"),
}


def built_in(key: str = "default", scheme: str = "light") -> dict:
    return {**copy.deepcopy(BUILT_IN[key]), "scheme": scheme}


# -------------------------------------------------------------- the format
def checked(data) -> dict:
    """The theme as it is kept: every value said, nothing that the format does
    not know. A :class:`ThemeError` names what is wrong."""
    if not isinstance(data, dict) or data.get("format") != FORMAT or type(data.get("format_version")) is not int or data["format_version"] < 1:
        raise ThemeError("theme")
    if data["format_version"] > VERSION:
        raise ThemeError("newer")
    usual = BUILT_IN["default"]
    if unknown := set(data) - set(usual):
        raise ThemeError("unknown", name=str(min(unknown))[:40])
    name = data.get("name", "")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > NAME_MOST or not name.isprintable():
        raise ThemeError("theme_name", most=NAME_MOST)
    made = {"format": FORMAT, "format_version": VERSION, "name": name.strip(), "scheme": _one_of(data, "scheme", SCHEMES, "light")}
    for scheme in ("light", "dark"):
        given = data.get(scheme, usual[scheme])
        if not isinstance(given, dict) or set(given) != set(COLOURS):
            raise ThemeError("colours", name=scheme)
        for colour, value in given.items():
            if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
                raise ThemeError("colour", name=colour)
        made[scheme] = {colour: given[colour].lower() for colour in COLOURS}
    for part, lists in (("letters", {"text": tuple(FAMILIES), "headings": tuple(FAMILIES)}),
                        ("shape", {"density": tuple(DENSITIES), "buttons": BUTTONS, "answers": ANSWERS})):
        given = data.get(part, {})
        if not isinstance(given, dict) or set(given) - set(usual[part]):
            raise ThemeError("unknown", name=part)
        made[part] = {name: _one_of(given, name, allowed, usual[part][name]) for name, allowed in lists.items()}
        for name, (least, most, normal) in NUMBERS[part].items():
            value = given.get(name, normal)
            if type(value) is not int or not least <= value <= most:
                raise ThemeError("number", name=name, least=least, most=most)
            made[part][name] = value
        made[part] = {name: made[part][name] for name in usual[part]}
    made["progress"] = _one_of(data, "progress", PROGRESS, "steps")
    for place in ("logo", "background"):
        made[place] = _picture_part(place, data.get(place))
    return made


def _one_of(data: dict, name: str, allowed: tuple, usual: str) -> str:
    value = data.get(name, usual)
    if value not in allowed:
        raise ThemeError("choice", name=name)
    return value


def _picture_part(place: str, given) -> dict | None:
    if given is None:
        return None
    texts = {"says", "allowed_by"} if place == "logo" else set()
    if not isinstance(given, dict) or set(given) != {"image", *texts} or \
            any(not isinstance(given[name], str) or len(given[name]) > TEXT_MOST for name in texts):
        raise ThemeError("picture")
    if place == "logo" and not given["says"].strip():
        raise ThemeError("logo_says")
    match = re.fullmatch(r"data:image/(?:png|jpeg|webp);base64,([A-Za-z0-9+/]+={0,2})", str(given["image"]))
    if not match or len(match[1]) > PICTURE_MOST * 4 // 3 + 4:
        raise ThemeError("picture")
    try:
        raw = base64.b64decode(match[1], validate=True)
    except (binascii.Error, ValueError):
        raise ThemeError("picture") from None
    if _kind(raw) is None:
        raise ThemeError("picture")
    return {"image": given["image"], **{name: given[name].strip() for name in sorted(texts)}}


def _kind(raw: bytes) -> str | None:
    """PNG, JPEG or WEBP by what it is, not by what it is called. The file may
    come from somebody else: no other reader of Pillow gets to see it."""
    from PIL import Image

    try:
        with Image.open(io.BytesIO(raw), formats=tuple(PICTURE_KINDS)) as image:
            return image.format if image.format in PICTURE_KINDS and image.width * image.height <= 40_000_000 else None
    except Exception:  # noqa: BLE001 - whatever a broken picture raises
        return None


def picture(raw: bytes, place: str) -> str:
    """A picture for a page, as a ``data:`` address: read, made smaller where
    it is too large, and written anew, so that nothing else that stood in the
    file (a place, a name, a comment) travels along."""
    from PIL import Image, ImageOps

    if len(raw) > 30_000_000 or _kind(raw) is None:
        raise ThemeError("picture")
    try:
        with Image.open(io.BytesIO(raw), formats=tuple(PICTURE_KINDS)) as opened:
            image = ImageOps.exif_transpose(opened)
            clear = "A" in image.getbands() or "transparency" in image.info
            image = image.convert("RGBA" if clear else "RGB")
    except Exception as error:  # noqa: BLE001
        raise ThemeError("picture") from error
    image.thumbnail(SIZES[place])
    for scale in (1, .8, .6, .45, .3):
        part = image if scale == 1 else image.resize((max(1, round(image.width * scale)), max(1, round(image.height * scale))))
        for how in ({"format": "PNG", "optimize": True}, {"format": "WEBP", "quality": 88}, {"format": "WEBP", "quality": 70}):
            written = io.BytesIO()
            part.save(written, **how)
            if written.tell() <= (PICTURE_MOST if how["format"] == "WEBP" else PICTURE_MOST // 2):
                return f"data:{PICTURE_KINDS[how['format']]};base64," + base64.b64encode(written.getvalue()).decode("ascii")
    raise ThemeError("picture_large", most=PICTURE_MOST // 1000)


# ------------------------------------------------------------- the contrast
def schemes_of(theme: dict) -> tuple[str, ...]:
    """The schemes that a participant can see."""
    return ("light", "dark") if theme["scheme"] == "device" else (theme["scheme"],)


def contrast(theme: dict) -> list[dict]:
    """The pairs that are below WCAG 2.2, with the nearest colour that is not."""
    found = []
    for scheme in schemes_of(theme):
        colours = theme[scheme]
        for front, behind, least in READ:
            ratio = contrast_ratio(colours[front], colours[behind])
            if ratio < least:
                found.append({"scheme": scheme, "front": front, "behind": behind, "ratio": round(ratio, 2), "least": least,
                              "better": nearest(colours[front], colours[behind], least + .05)})
    return found


def unreadable(theme: dict) -> list[dict]:
    """The pairs that nobody can read: with them no page is made."""
    return [one for one in contrast(theme) if one["ratio"] < LEAST and one["front"] not in ("edge", "focus")]


def star(colours: dict) -> str:
    """The red of the sign of a question that needs an answer, and of the edge
    of a field with a mistake: as red as can be read on this page."""
    return nearest(nearest("#a11212", colours["page"], READABLE), colours["card"], READABLE)


def told(colours: dict) -> str:
    """The colour of what a participant has to be told: that of the theme if
    it can be read on the page, else the nearest that can."""
    return nearest(colours["text"], colours["page"], READABLE)


# ---------------------------------------------------------- as a style sheet
def css(theme: dict) -> str:
    """The values as custom properties. Everything here was checked field by
    field; no text of the theme goes into it."""
    letters, shape, (gap, near) = theme["letters"], theme["shape"], DENSITIES[theme["shape"]["density"]]
    # In parts of what the browser of the participant is set to: who needs
    # larger letters gets them in every theme.
    values = {"size": f"{letters['size'] / 16 * 100:g}%", "lines": f"{letters['lines'] / 100:g}", "spacing": f"{letters['spacing'] / 100:g}em",
              "body": FAMILIES[letters["text"]], "head": FAMILIES[letters["headings"]], "round": f"{shape['corners']}px",
              "width": f"{shape['width']}rem", "gap": f"{gap:g}rem", "near": f"{near:g}rem"}

    def scheme(name: str) -> str:
        colours = {**theme[name], "told": told(theme[name]), "star": star(theme[name])}
        return f"color-scheme:only {name};" + "".join(f"--{key}:{value};" for key, value in colours.items())

    shown = schemes_of(theme)
    text = f":root{{{scheme(shown[0])}{''.join(f'--{key}:{value};' for key, value in values.items())}}}\n"
    if len(shown) > 1:
        text += f"@media (prefers-color-scheme:dark){{:root{{{scheme('dark')}}}}}\n"
    if theme["background"]:
        text += f"body{{background-image:url(\"{theme['background']['image']}\");}}\n"
    return text


# ----------------------------------------------------------- files and shelf
def read(source: str | Path | bytes) -> dict:
    """A theme file. Its pictures are written anew, as if they were chosen here."""
    raw = source
    if not isinstance(source, bytes):
        path = Path(source)
        raw = path.read_bytes() if path.stat().st_size <= MOST_BYTES else b""
    if not raw or len(raw) > MOST_BYTES:
        raise ThemeError("theme")
    from survey_collection import strict_json

    try:
        data = strict_json(raw)
    except ValueError:
        raise ThemeError("theme") from None
    theme = checked(data)
    for place in ("logo", "background"):
        if theme[place]:
            theme[place]["image"] = picture(base64.b64decode(theme[place]["image"].split(",", 1)[1]), place)
    return theme


def write(path: str | Path, theme: dict) -> Path:
    path = Path(path)
    path.write_text(json.dumps(checked(theme), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return path


def file_name(theme: dict) -> str:
    return (re.sub(r"[^\w\-]+", "_", theme["name"], flags=re.UNICODE).strip("_")[:60] or "theme") + SUFFIX


def shelf(folder: str | Path) -> dict[str, dict]:
    """{name of the file: theme} that the researcher has saved for later, by
    their names. One that cannot be read is left where it is."""
    found = {}
    for path in Path(folder).glob("*.json") if Path(folder).is_dir() else ():
        try:
            found[path.stem] = read(path)
        except (OSError, ThemeError):
            continue
    return dict(sorted(found.items(), key=lambda one: one[1]["name"].casefold()))


def keep(folder: str | Path, theme: dict, key: str = "") -> str:
    """Save a theme for other questionnaires; ``key``: over the one with this
    name of a file. Gives the name of the file."""
    if key and not re.fullmatch(r"[0-9a-f]{32}", key):
        raise ThemeError("theme")
    Path(folder).mkdir(parents=True, exist_ok=True)
    key = key or uuid.uuid4().hex
    write(Path(folder) / f"{key}.json", theme)
    return key


def drop(folder: str | Path, key: str) -> None:
    if re.fullmatch(r"[0-9a-f]{32}", key):
        (Path(folder) / f"{key}.json").unlink(missing_ok=True)


__all__ = ["ANSWERS", "BUILT_IN", "BUTTONS", "COLOURS", "DENSITIES", "FAMILIES", "FORMAT", "LEAST", "MAIN", "NUMBERS", "PICTURE_MOST",
           "PROGRESS", "READ", "SCHEMES", "SUFFIX", "ThemeError", "VERSION", "built_in", "checked", "contrast", "css", "dark_of", "derived",
           "drop", "file_name", "keep", "mixed", "nearest", "picture", "read", "schemes_of", "shelf", "star", "told", "unreadable", "write"]
