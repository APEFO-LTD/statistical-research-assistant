# The Research Handbook: how it is made and kept

One text in three languages, used twice: in the program (*Help → Research Handbook*, the link beside every page's title, `Ctrl+K`) and as three PDF manuals. Decision D29 (`docs/product/sai/IMPLEMENTATION_DECISIONS.md`) says why it is built this way.

## What is where

| Path | What it holds |
|---|---|
| `handbook/manifest.json` | Version and date; the parts and the order of the articles; the sample of each article with a worked example; which article a method or a page opens |
| `handbook/en`, `lv`, `ru` | The text: 68 articles per language, one file each |
| `handbook/values.json` | Every statistic in the text, computed by the engine |
| `handbook/academic_requirements.json` | What the universities' own documents ask for (`docs/ACADEMIC_REQUIREMENTS.md`) |
| `handbook/references.json` | The sources that `statistical_guide.py` does not have already, in APA 7 style: `["entry with *italics*", "https address"]`, and a third part when the text calls a work by another name than its author |
| `handbook/terminology.json` | One name in each language for a thing that had several, and the words that must not come back. For the program and the reports too |
| `handbook/pdf/` | The printed manuals, EN, LV and RU |
| `examples/handbook_study.csv` | The synthetic study of the examples and tutorials: 160 invented students |
| `research_handbook.py` | Reads, checks and searches the source. No interface code |
| `workspace_handbook.py` | Draws it: contents, search, article, the article beside the work |
| `tools/make_handbook_sample.py`, `tools/handbook_values.py`, `tools/build_handbook_pdf.py` | Make the study, the statistics and the PDF manuals |
| `tools/handbook_fonts/` | The manual's fonts, and one for formulas (SIL Open Font License) |

The glossary is made from `statistical_guide.TERMS`, the terms the program explains under each result, from a few words of the articles that no result shows as a symbol (`generated.glossary.words` in the manifest), and from `terminology.json`, the table *Names in three languages*. The list of references is made from the works that the articles and the glossary cite.

The package contains `handbook/` and the study. It does not contain `tools/`.

## Changing the text

1. Change the English file, then the same place in `lv` and `ru`. The three keep the same pieces in the same order, the same links, the same names in code, the same numbers.
2. Never type a statistic. Write `{{welch.t}}`: the program's notation (2.50, .013). In wording that a Latvian or Russian reader will copy, write `{{welch.t|local}}` (2,50; 0,013). A new number gets a line in `tools/handbook_values.py`.
3. Raise `version` in the manifest for a change of meaning or a new article, and set `date`. A corrected letter needs neither.
4. Run:

```bash
python tools/handbook_values.py            # only if a number was added
python tools/requirements_table.py         # only if a university's rule changed
python tools/build_handbook_pdf.py         # always: Chromium through Playwright, about 5 seconds
python -m unittest discover -s tests -p "test_*handbook.py"
```

The PDF carries a digest of the source on its second page. A test compares it, so a manual made from an older text cannot be shipped by mistake.

## The format

A strict part of Markdown that GitHub shows too. Anything else is an error with the file's name.

| Write | For |
|---|---|
| `---`, `title`, `summary`, `keywords`, `---` | The first lines. The keywords are found by the search and by `Ctrl+K`; put other names of the thing and the SPSS term there |
| `##`, `###` | Headings |
| `- ` and `1. ` | Lists, one line per item |
| `\| a \| b \|` | Tables with a header. In a narrow place each row becomes a small list |
| `> [!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]` | A box |
| `> ` without a mark | Wording to copy, with a copy button |
| `**bold**`, `*italic*`, `` `code` `` | Italics for statistical symbols and for the names of buttons; code for variables and files |
| `[text](two-groups.md)`, `[text](https://…)` | A link to an article or a website |
| `[@nosek2018]` | A citation: (Nosek et al., 2018), with a link to the entry. Several: `[@holm; @shaffer1995]`, in the order of the list. A place: `[@gdpr, Art. 6]`. With the author in the sentence: `Rubin [-@rubin1976]`. Authors and year come from the entry; a key that does not exist is an error |

## Rules for the content

- Say what the program does, checked in the code. When a method is not in the program, name a tool that has it.
- A statement about a method cites a work about that method, original or a standard one, that was opened or compared with its publisher's record. A limit such as .70 is named as a convention, with whose it is. `docs/HANDBOOK_CORRECTIONS.md` has the 16 corrections of version 1.1, and `ScientificWordingTests` holds them.
- A worked example names its synthetic sample and its variables, and the article has a `sample` in the manifest.
- No university, publisher or test owner endorses anything here, and the text never suggests it. No wording of a protected questionnaire: every item in the examples is invented.
- Name buttons exactly as they are on screen, in each language. `TutorialTests.test_the_tutorials_name_the_labels_on_screen` checks the ones the tutorials use, and the tutorials are walked step by step with the program's own controls.
- The product's name never appears in an article (D25). Write *this program*.
- LV and RU are drafts until a native speaker has read them. The program says so on every Handbook page, and the manual on its second page. After a review, remove the language from `research_handbook.DRAFT_LANGUAGES`.
- No methodologist has reviewed the text. The contents page says so (`handbook.review`), and *About this Handbook* and the manual too. After a review, change the three places together and name the reviewer only with their consent.

## What it does not have yet

- Pictures: no diagrams or screenshots in the articles.
- A native LV and RU review, and a review by a methodologist.
- A check with Narrator. Text, headings and links are prepared for it (`workspace_handbook.py`), and the PDF is tagged, but nobody has listened to them.
