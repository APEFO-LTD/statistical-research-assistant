"""The text of a Word document as Word prints it (docs D53).

python-docx gives what was typed. What Word adds when it prints is not in it:
the numbers of a numbered list ("1.", "2.1", "a)") and its bullets. Nor are
the boxes that were inserted as symbols or as form controls, and what stands
in a content control or was inserted while changes are tracked. Most
questionnaires are written with these, and an importer that reads by numbers
and boxes found no question in them.

Nothing is made up: a number is the one that the numbering of the document
gives, counted as Word counts it. An empty form field and an underlined space
become a line to write on ("____"), which is what they are on paper.
"""

from __future__ import annotations

import re

_WORD = re.compile(r"[^\W\d_]{2,}")
BLANK = "______"
BOX = "☐"

# What the signs of the symbol fonts look like, by the lower byte of the code.
_WINGDINGS = {0x6C: "●", 0x6D: "○", 0x6E: "■", 0x6F: "□", 0x70: "□", 0x71: "□", 0x72: "□",
              0x76: "❖", 0x78: "☒", 0x9F: "•", 0xA1: "○", 0xA4: "◉", 0xA7: "▪", 0xA8: "□",
              0xD8: "➢", 0xFB: "✗", 0xFC: "✓", 0xFD: "☒", 0xFE: "☑"}
_SIGNS = {"wingdings": _WINGDINGS,
          "wingdings 2": {0x50: "✓", 0x52: "☑", 0x53: "☒", 0x97: "●", 0x99: "○", 0xA2: "■", 0xA3: "□"},
          "webdings": {0x63: "□", 0x67: "■", 0x61: "✓"},
          "symbol": {0xB7: "•", 0xA3: "≤", 0xB3: "≥", 0xB1: "±", 0xB4: "×", 0xAE: "→", 0x2D: "−"}}
_CYRILLIC = "абвгдежзиклмнопрстуфхцчшщэюя"


def _names():
    from docx.oxml.ns import qn

    return qn


class WordText:
    """Reads the paragraphs and cells of one python-docx ``document``. The
    numbers of its lists are counted once, over the whole document."""

    def __init__(self, document) -> None:
        self._qn = _names()
        self.document = document
        self._labels = self._count_lists()

    # ------------------------------------------------------------ the text
    def blocks(self):
        """The paragraphs and tables of the document in their order, those in
        content controls too; a table of contents and a cover are none."""
        from docx.table import Table
        from docx.text.paragraph import Paragraph

        def walk(parent):
            for child in parent:
                if child.tag == self._qn("w:p"):
                    yield Paragraph(child, self.document._body)
                elif child.tag == self._qn("w:tbl"):
                    yield Table(child, self.document._body)
                elif child.tag == self._qn("w:sdt"):
                    gallery = child.find(f".//{self._qn('w:docPartGallery')}")
                    content = child.find(self._qn("w:sdtContent"))
                    if gallery is None and content is not None:
                        yield from walk(content)

        yield from walk(self.document.element.body)

    def paragraph(self, paragraph, *, alone: bool = False) -> str:
        """Its number or bullet, and its text. ``alone``: a number without a
        text counts too (the first column of a table)."""
        element = getattr(paragraph, "_p", paragraph)
        text = self._typed(element)
        label = self._labels.get(element, "")
        if not label or not (text.strip() or alone):
            return text
        return f"{label} {text.lstrip()}".rstrip()

    def cell(self, cell) -> str:
        """The text of a table cell, a line for each paragraph."""
        found = []
        for child in cell._tc:
            if child.tag == self._qn("w:p"):
                found.append(self.paragraph(child, alone=True))
            elif child.tag == self._qn("w:sdt"):
                content = child.find(self._qn("w:sdtContent"))
                found += [self.paragraph(p, alone=True) for p in content.iter(self._qn("w:p"))] \
                    if content is not None else []
        return "\n".join(found)

    def set_apart(self) -> tuple[str, ...]:
        """The lines in text boxes, and in tables inside a cell of another
        table. They have no place in the order of the text and are not read
        as questions, so the researcher has to know of them."""
        body, inside, tag = self.document.element.body, [], self._qn
        for box in body.iter(tag("w:txbxContent")):
            # Word keeps a text box twice, the second time for old versions.
            if not any(str(x.tag).endswith("}Fallback") for x in box.iterancestors()):
                inside += [self.paragraph(p) for p in box.iter(tag("w:p"))]
        for table in body.iter(tag("w:tbl")):
            if any(x.tag == tag("w:tc") for x in table.iterancestors()):
                inside += [" ".join(self.paragraph(p, alone=True) for p in row.iter(tag("w:p")))
                           for row in table.iterfind(tag("w:tr"))]
        lines = (" ".join(line.split()) for line in inside)
        return tuple(dict.fromkeys(line for line in lines if len(_WORD.findall(line)) >= 2))

    def _typed(self, paragraph) -> str:
        """The text of a paragraph with its boxes and lines to write on."""
        leader = any(tab.get(self._qn("w:leader")) == "underscore" for tab in paragraph.iterfind(
            f"{self._qn('w:pPr')}/{self._qn('w:tabs')}/{self._qn('w:tab')}"))
        return "".join(self._pieces(paragraph, leader))

    def _pieces(self, parent, leader: bool):
        qn = self._qn
        passed = {qn("w:pPr"), qn("w:del"), qn("w:moveFrom"), qn("w:p"), qn("w:tbl")}
        for child in parent:
            tag = child.tag
            if not isinstance(tag, str) or tag in passed:
                continue
            if tag == qn("w:r"):
                yield self._run(child, leader)
            elif tag == qn("w:sdt"):
                yield from self._control(child, leader)
            elif len(child):
                yield from self._pieces(child, leader)

    def _control(self, control, leader: bool):
        """A content control: a check box, a list to choose from, a field."""
        qn, about = self._qn, control.find(self._qn("w:sdtPr"))
        content = control.find(qn("w:sdtContent"))
        kinds = {str(child.tag).rpartition("}")[2] for child in about} if about is not None else set()
        if "checkbox" in kinds:
            yield BOX
        elif kinds & {"dropDownList", "comboBox"}:
            names = [item.get(qn("w:displayText")) or item.get(qn("w:value")) or ""
                     for item in about.iter(qn("w:listItem"))]
            # The first entry often only says "Choose an item."
            names = [name.strip() for name in names if name.strip() and not name.strip().endswith(".")]
            yield " ".join(f"{BOX} {name}" for name in names) or BLANK
        elif "showingPlcHdr" in kinds:
            yield BLANK                         # "Click or tap here to enter text."
        elif content is not None:
            yield from self._pieces(content, leader)

    def _run(self, run, leader: bool) -> str:
        qn = self._qn
        look = run.find(qn("w:rPr"))
        fonts = look.find(qn("w:rFonts")) if look is not None else None
        font = str((fonts.get(qn("w:ascii")) or fonts.get(qn("w:hAnsi")) or "")
                   if fonts is not None else "").casefold()
        line = look.find(qn("w:u")) if look is not None else None
        underlined = line is not None and line.get(qn("w:val")) not in (None, "none")
        hidden = look is not None and look.find(qn("w:vanish")) is not None
        found = []
        for child in run:
            tag = child.tag
            if tag == qn("w:t"):
                found.append(_signs(child.text or "", font))
            elif tag == qn("w:tab"):
                found.append(BLANK if leader else "\t")
            elif tag in (qn("w:br"), qn("w:cr")):
                found.append("\n" if child.get(qn("w:type")) in (None, "textWrapping") else "")
            elif tag == qn("w:noBreakHyphen"):
                found.append("-")
            elif tag == qn("w:sym"):
                found.append(_sign(int(child.get(qn("w:char")) or "0", 16),
                                   str(child.get(qn("w:font")) or "").casefold()))
            elif tag == qn("w:instrText"):
                asked = (child.text or "").strip()
                found.append(BOX if asked.startswith("FORMCHECKBOX") else
                             BLANK if asked.startswith("FORMTEXT") else "")
        text = "".join(found)
        if hidden:
            return ""
        if underlined and not text.strip() and ("\t" in text or len(text) >= 3):
            return BLANK
        return text

    # --------------------------------------------------- the numbered lists
    def _count_lists(self) -> dict:
        """What Word prints before each paragraph of a list."""
        levels, abstract_of, overrides, by_style = self._numbering()
        if not levels:
            return {}
        qn, styles = self._qn, self._styles()
        found, counted, begun, plain = [], {}, set(), set()
        for paragraph in self.document.element.body.iter(qn("w:p")):
            place = self._place_in_list(paragraph, styles, by_style, abstract_of)
            if place is None:
                continue
            number, level = place
            abstract = abstract_of[number]
            own = {**levels[abstract], **overrides.get(number, {}).get("levels", {})}
            if level not in own:
                continue
            count = counted.setdefault(abstract, {})
            start = overrides.get(number, {}).get("starts", {}).get(level)
            if start is not None and (number, level) not in begun:
                count[level] = start - 1        # this list begins anew
            begun.add((number, level))
            for upper in range(level):          # 1.1 with no 1 before it
                count.setdefault(upper, own.get(upper, own[level])["start"])
            count[level] = count.get(level, own[level]["start"] - 1) + 1
            for deeper in [k for k in count if k > level and own.get(k, {}).get("restarts", True)]:
                del count[deeper]
            heading = self._is_heading(paragraph, styles)
            if not heading:
                plain.add(abstract)
            found.append((paragraph, abstract, heading, _label(own, level, count)))
        # The numbers of the chapters of a text say nothing about its questions.
        return {paragraph: label for paragraph, abstract, heading, label in found
                if label and not (heading and abstract not in plain)}

    def _numbering(self):
        from docx.opc.constants import RELATIONSHIP_TYPE

        qn = self._qn
        try:
            part = self.document.part.part_related_by(RELATIONSHIP_TYPE.NUMBERING)
            root = part.element
        except (KeyError, AttributeError):
            return {}, {}, {}, {}
        value = lambda parent, name, default=None: (  # noqa: E731
            found.get(qn("w:val")) if (found := parent.find(qn(name))) is not None else default)

        def level_of(element) -> dict:
            fonts = element.find(f"{qn('w:rPr')}/{qn('w:rFonts')}")
            return {"start": _whole(value(element, "w:start"), 1),
                    "format": value(element, "w:numFmt", "decimal"),
                    "text": value(element, "w:lvlText", "") or "",
                    "restarts": value(element, "w:lvlRestart") != "0",
                    "legal": element.find(qn("w:isLgl")) is not None,
                    "style": value(element, "w:pStyle"),
                    "font": str((fonts.get(qn("w:ascii")) or "") if fonts is not None else "").casefold()}

        levels, linked, by_style = {}, {}, {}
        for abstract in root.iterfind(qn("w:abstractNum")):
            name = abstract.get(qn("w:abstractNumId"))
            levels[name] = {_whole(x.get(qn("w:ilvl")), 0): level_of(x)
                            for x in abstract.iterfind(qn("w:lvl"))}
            if (style := value(abstract, "w:styleLink")) is not None:
                linked[style] = name
        for abstract in root.iterfind(qn("w:abstractNum")):     # a list that only names another
            named = value(abstract, "w:numStyleLink")
            if named in linked:
                levels[abstract.get(qn("w:abstractNumId"))] = levels[linked[named]]
        abstract_of, overrides = {}, {}
        for num in root.iterfind(qn("w:num")):
            name, abstract = num.get(qn("w:numId")), value(num, "w:abstractNumId")
            if abstract not in levels:
                continue
            abstract_of[name] = abstract
            for change in num.iterfind(qn("w:lvlOverride")):
                level = _whole(change.get(qn("w:ilvl")), 0)
                into = overrides.setdefault(name, {"starts": {}, "levels": {}})
                if (own := change.find(qn("w:lvl"))) is not None:
                    into["levels"][level] = level_of(own)
                if (start := value(change, "w:startOverride")) is not None:
                    into["starts"][level] = _whole(start, 1)
        for abstract, own in levels.items():
            for level, about in own.items():
                if about["style"]:
                    by_style.setdefault((abstract, about["style"]), level)
        return levels, abstract_of, overrides, by_style

    def _styles(self) -> dict:
        """Of every paragraph style: its list, its level, the style it is
        based on, and its name."""
        qn, found = self._qn, {}
        for style in self.document.styles.element.iterfind(qn("w:style")):
            if style.get(qn("w:type")) != "paragraph":
                continue
            about = {"num": None, "level": None, "based": None, "name": "",
                     "default": style.get(qn("w:default")) in ("1", "true", "on")}
            if (based := style.find(qn("w:basedOn"))) is not None:
                about["based"] = based.get(qn("w:val"))
            if (name := style.find(qn("w:name"))) is not None:
                about["name"] = name.get(qn("w:val")) or ""
            properties = style.find(f"{qn('w:pPr')}/{qn('w:numPr')}")
            if properties is not None:
                about["num"], about["level"] = self._num_and_level(properties)
            found[style.get(qn("w:styleId"))] = about
        return found

    def _num_and_level(self, properties):
        qn = self._qn
        num, level = properties.find(qn("w:numId")), properties.find(qn("w:ilvl"))
        return (num.get(qn("w:val")) if num is not None else None,
                _whole(level.get(qn("w:val")), 0) if level is not None else None)

    def _style_of(self, paragraph, styles) -> str | None:
        qn = self._qn
        named = paragraph.find(f"{qn('w:pPr')}/{qn('w:pStyle')}")
        if named is not None:
            return named.get(qn("w:val"))
        return next((name for name, about in styles.items() if about["default"]), None)

    def _place_in_list(self, paragraph, styles, by_style, abstract_of) -> tuple[str, int] | None:
        """The list of a paragraph and its level, by itself or by its style."""
        qn = self._qn
        properties = paragraph.find(f"{qn('w:pPr')}/{qn('w:numPr')}")
        number, level = self._num_and_level(properties) if properties is not None else (None, None)
        if number is None:
            name, seen = self._style_of(paragraph, styles), set()
            while name in styles and name not in seen:
                seen.add(name)
                about = styles[name]
                if about["num"] is not None:
                    number = about["num"]
                    if level is None:
                        level = about["level"]
                    if level is None:
                        level = by_style.get((abstract_of.get(number), name))
                    break
                name = about["based"]
        if number is None or number not in abstract_of:     # "0": taken out of its list
            return None
        return number, level or 0

    def _is_heading(self, paragraph, styles) -> bool:
        name, seen = self._style_of(paragraph, styles), set()
        while name in styles and name not in seen:
            seen.add(name)
            if re.match(r"(?:heading|title|virsraksts|nosaukums|заголовок|название)\b",
                        styles[name]["name"].casefold()):
                return True
            name = styles[name]["based"]
        return False


def _whole(text, otherwise: int) -> int:
    return int(text) if text is not None and re.fullmatch(r"-?\d{1,6}", text) else otherwise


def _sign(code: int, font: str) -> str:
    """What a sign of a symbol font looks like; nothing if it is not known."""
    table = _SIGNS.get(font)
    if table is not None:
        return table.get(code & 0xFF, "")
    return "" if 0xF000 <= code <= 0xF0FF or code < 32 else chr(code)


def _signs(text: str, font: str) -> str:
    if font in _SIGNS:
        return "".join(x if x.isspace() else _sign(ord(x), font) for x in text)
    if any(0xF000 <= ord(x) <= 0xF0FF for x in text):       # the font is named elsewhere
        return "".join(_sign(ord(x), "wingdings") if 0xF000 <= ord(x) <= 0xF0FF else x for x in text)
    return text


def _label(levels: dict, level: int, count: dict) -> str:
    """"2.1." of a paragraph, or its bullet."""
    own = levels[level]
    if own["format"] == "bullet":
        text = own["text"].strip()
        if own["font"] in _SIGNS or text and 0xF000 <= ord(text[0]) <= 0xF0FF:
            return _signs(text, own["font"]).strip() or "•"
        return {"o": "○", "·": "•", "": "•"}.get(text, text)

    def number(match) -> str:
        k = int(match[1]) - 1
        about = levels.get(k, own)
        return _written(count.get(k, about["start"]), "decimal" if own["legal"] else about["format"])

    return re.sub(r"%(\d)", number, own["text"]).strip() if own["format"] != "none" else \
        re.sub(r"%\d", "", own["text"]).strip()


def _written(number: int, form: str) -> str:
    if form in ("lowerLetter", "upperLetter") and number > 0:
        letters = chr(ord("a") + (number - 1) % 26) * ((number - 1) // 26 + 1)
        return letters if form == "lowerLetter" else letters.upper()
    if form in ("russianLower", "russianUpper") and number > 0:
        letters = _CYRILLIC[(number - 1) % len(_CYRILLIC)] * ((number - 1) // len(_CYRILLIC) + 1)
        return letters if form == "russianLower" else letters.upper()
    if form in ("lowerRoman", "upperRoman") and 0 < number < 4000:
        text = ""
        for value, sign in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"),
                            (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
            text += sign * (number // value)
            number %= value
        return text if form == "lowerRoman" else text.upper()
    if form in ("none", "bullet"):
        return ""
    return f"{number:02d}" if form == "decimalZero" else str(number)


__all__ = ["BLANK", "BOX", "WordText"]
