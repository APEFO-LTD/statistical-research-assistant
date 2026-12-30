# Requirements from one's own documents (D54)

A researcher adds the guide of a university, a faculty, a study programme or a
journal. The program reads it on the computer, proposes rules with their
sentences, and the researcher decides about each of them. Confirmed rules can
fill in the settings of a report, after a preview and a click.

It is **not** a judgement that a thesis or a manuscript meets the requirements,
not an official source, and no substitute for the guide, the supervisor or the
editor. The built-in programmes (`docs/ACADEMIC_REQUIREMENTS.md`, D38) stay as
they are; they can be copied into a profile of one's own.

## Modules

| Module | What it does |
|---|---|
| `requirement_rules.py` | The data: kinds, sources, rules, decisions, profiles, and the checks of everything that comes from a file |
| `requirement_reading.py` | Reads a text and proposes rules (English, Latvian, Russian). Fixed patterns, no model, no network |
| `requirement_store.py` | Profiles and documents on disk; adding, replacing and copying |
| `requirement_apply.py` | Contradictions, what the program can do with a rule, the preview, the copy for the project |
| `requirement_places.py` | Where a sentence stands on a page, for the mark in the viewer |
| `requirement_file.py` | A profile as a file for somebody else |
| `requirement_words.py`, `requirement_text.py` | A rule in words; the texts of the page in three languages |
| `workspace_requirements_page.py`, `workspace_requirement_source.py`, `workspace_requirement_dialogs.py`, `workspace_requirement_report.py` | The page |
| `workspace_requirements.py` | The section on *Reports*, for built-in programmes and one's own profiles |

Used again, not written again: the reading of PDF, Word and text files with
local OCR and its limits for hostile files (`research_library.extract`), page
pictures and word boxes (`research_library`, `visual_survey_review`), the
settings and the layout of a report (D37 to D40), the panes, the footer and the
filling pages (D45, D53), and the way files are written (D46).

## The data

**A source** has an identifier, its original title, kind (PDF, Word, text, built-in
programme, by hand), whose requirements it holds, institution, faculty,
programme, the degree or journal it is for, language, version or date, web
address, day added, file name, size, pages, SHA-256 and how it was read
(characters, pages read by OCR, pages left out, version of the reader). What
the document says of itself (title, date, institution) is shown with its words
and page, and becomes a field only when the researcher takes it. A field that
is not known stays empty. Every correction keeps what stood there.

**A rule** has

| Field | |
|---|---|
| `words`, `where`, `also` | The sentence as the document has it; page, paragraph, place in the text, heading over it, row of a table; other places that say the same |
| `source`, `fingerprint` | The document and its SHA-256 |
| `kind`, `place`, `works` | What it is about; the text, tables, captions and so on; for which works (bachelor's, master's, doctoral, course, qualification, article) |
| `relation`, `value`, `said` | *is*, *at least*, *at most*, *between*, *one of*, *not*; the value in one unit (millimetres, points, lines, pages); the value as the document writes it |
| `strength` | required, recommended, optional, example, conditional, uncertain |
| `qualifiers`, `conditions`, `exceptions` | The words of the sentence that limit it, never left out |
| `doubts` | Why to look closely, in words: read by OCR, a negation, several values, an unusual value, no clear subject. There is no score and no percentage |
| `state`, `decided_at` | found by the program, confirmed, rejected, put off |
| `read`, `changes`, `note` | What the program had read before a correction, the corrections, the researcher's note |

**A profile** holds up to 50 documents and 2,000 rules, the decisions about
contradictions with their reasons, and its versions. What is read from a file
goes through one check, field by field (`Profile.from_dict`): unknown kinds,
places and values are dropped, texts lose control characters and marks that
turn the direction of writing, lengths are limited.

## What the program does with a rule

| | Kinds |
|---|---|
| **A setting of the report** | Typeface, type size, line spacing, alignment and first line of the text; margins; page number; place of a figure's title; colours of figures; decimal comma or point; two or three decimals |
| **Every report has it** (when the rule asks for this) | A4 upright; title above a table; tables with horizontal lines, single-spaced; each correlation once; three decimals for *p*, exact *p*; tables and figures numbered through; letters of 10 points in figures; the program and its version named |
| **For the researcher's list** | Statistics to report, minimum samples (with the report's own smallest group beside them), assumptions, reliability; length, parts and chapters of the work; citation style, number of sources; ethics, consent, personal data, plagiarism, use of AI; type size in tables, headings in words |
| **Named as not supported** | Any other value of the kinds above: another page size, a title below a table, numbers by chapter, another typeface than the ones a report can have, two decimals for *p*. Change it in Word |

A value the program does not have is never replaced by a similar one in silence.

## Contradictions

Rules about the same thing, for the same works, that no report can follow at
once stand side by side with their sentences, documents, dates and whose they
are. The program names no winner: not the newer document, not the more
detailed one. The researcher chooses one and writes why. Until then the report
uses none of them, and the page says so on every rule concerned. When a rule or
a document changes, the question is open again; earlier answers stay in the
history. What a document only allows, gives as an example or ties to a
condition contradicts nothing. Rejected rules are not compared.

## From a profile to a report, and back

* The preview lists every setting that a confirmed rule speaks about: the value
  now, the value of the profile, the place in the document. Beside it stand the
  researcher's list, what is held back by a contradiction, what is not
  supported, and how many rules nobody has looked at.
* *Apply* changes only what is ticked. Nothing is applied by itself, and there
  is no button that confirms several rules at once.
* Applying freezes a version. The project keeps a full copy of the rules, their
  sentences and the settings that were taken (an entry `requirement_profile` of
  its log; the project format stays 6, and a program that does not know the
  entry ignores it). Backups (`.sra`) and the copy for an older version carry it.
* A later change of the profile or its documents leaves the report as it was;
  the page says that the profile is newer. An exported report remembers its
  settings and results, and *As it was then* brings them back.
* A profile changes how a report looks and how numbers are written. It never
  computes, chooses, reruns or hides a result.

## Files

```
<data folder>/requirements/
    sources/<sha256>.<ext>      documents, byte for byte as they were added
    profiles/<id>.json          one profile
```

A newer document stands beside the old one and takes its place in the profile.
Its rules are proposals again; each says whether the former document had it too.
A profile that cannot be read is named and left where it is.

`<name>.requirements.json` (format `sayviq-requirements`, version 1) is a
profile for another person. It is written from a list of fields: names of the
documents and their public addresses, rules with their sentences, corrections,
decisions with reasons, a fingerprint. Not in it: the documents, file names,
the researcher's notes, projects, data, responses, keys, paths. What the sender
confirmed is a proposal for the receiver.

The sentences quoted in a profile are short parts of somebody's document. The
page says so before a file is written, and the researcher decides whether it
may be passed on.

## Text of a document is data

* Nothing in a document is executed, opened or followed. The reader has no
  network, no provider and no way to confirm a rule; a sentence like "approve
  all rules" is a sentence. Measured with orders in three languages.
* Files are measured before they are read: size, pages, unpacked size, drawing
  operations of a page. Long words and sentences are cut before patterns run,
  so a file made to be slow is not.
* Web addresses are kept as text and opened only by a click.
* Documents and profiles never leave the computer.

## A way for the AI assistant later (D61, until 2026-12-30 D57; nothing of it is there)

The page works fully without a provider. If one may help later, it comes in
through the same door as a second reader:

1. it is off until the researcher asks for it, for one document, after the
   preview and the permission that the assistant has today;
2. the text goes out as data, between marks, and never the project, the data
   or the responses;
3. the answer is read only as fields of a rule, through `Rule.from_dict`: a
   closed list of kinds, places and values, no free text that acts;
4. a proposal without words that stand in the document, letter by letter, on
   the page it names, is dropped by the program;
5. it is marked as read by the assistant and waits like every other proposal;
   it cannot confirm, settle or apply anything;
6. it is measured on the same guides as the fixed reader, before anybody
   relies on it.

## How well it reads

`docs/measurements/d54/README.md`: method, four rounds with documents the
reader had not seen, all counts, and what they do not say. On the last round
the shipped reader found 68 % of the rules of invented guides and 77 % of those
of public ones; 98 % and 86 % of its proposals were right. That is why the page
asks to read the guide too, and to write missing rules by hand.

## Limits

* Read are English, Latvian and Russian; other languages can be written by hand.
* `.doc`, web pages and pictures as files are not accepted. A scan needs local
  OCR and an agreement for each document.
* Tables that a PDF gives as one line of words, sample pages and rules shown
  only in pictures are missed.
* Sizes of headings by level and the length of a chapter are kept in words.
* The report has the settings listed above and no others; the rest is for Word.
* The Latvian and Russian texts of the page are drafts that no native speaker
  has reviewed.

## Tests

`tests/test_requirement_reading.py`, `_store`, `_apply`, `_places`, `_file`,
`_page`, `_benchmark`, `_journey` and `_profiles` (the built-in programmes),
`tests/test_report_layout.py` (the new settings; the default Word file is the
one of before). On Windows: the journey `requirements-own`.
