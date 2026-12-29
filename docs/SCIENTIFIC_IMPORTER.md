# Stage 30 — Scientific Questionnaire Importer

## Researcher workflow

1. Open **Questionnaires → 1. Build → Scientific importer · Word / PDF questionnaires**. Select DOCX, text-based PDF, or legacy DOC (the latter requires a locally installed antiword program; otherwise convert the document to DOCX in Word).
2. **Choose ONE instrument and version** from the list. Original source-line excerpts and approximate source page are displayed alongside proposed editable questions. DOC/DOCX physical page numbers are not recoverable reliably; refer to the original document.
3. Check the entire question list, version, rights, scoring, wording and language, plus warnings about image-only pages and conditional logic.
4. Check **I verified the instrument version, wording, permissions and extracted question list against the source**. The default draft is unscored. Optionally approve a proposed numeric response scale; independently approve reversed items. Approval is required for these proposals.
5. Select **Use extracted questions as editable draft**. Unsaved draft replacement requires separate consent. Published survey versions and collected responses are untouched.
6. Review every item in the ordinary editor before publishing: codebook, response semantics, missingness, consent, pages, score direction and skip logic.

**A source document is not evidence that an instrument is psychometrically validated.** No automatic diagnoses, thresholds, norm claims, reverse-scoring of participant responses or third-party uploads are performed. A checked reverse-item flag remains metadata until the researcher explicitly processes the data.

## Recognized versus uncertain structures

| Input | Stage 30 behavior |
| --- | --- |
| Numbered PDF/DOCX items (including 1., 1), and ISMA-style 1  Item) | Parse contiguous item sequences and conservative wraps |
| Word table with [ ] or A) / B) choices | Propose single/multiple choice types for review |
| Questionnaire in parts, each numbered from 1; a table of statements among the questions | One candidate form for each numbered list (D51); on the import page the researcher can take them together as one questionnaire with a page for each (D52) |
| Table of statements without printed item numbers, in Word or a digital PDF | One item for each row, with its page and its place in the table; the numbers are places and are shown as such, never as numbers of the source (D53). Heads that come again on the next page, headings between groups, a row for the total and notes are no items. A scan of such a table is proposed too, with many answer labels to correct |
| Numbers of two levels (1.1, 1.2, 2.1), or numbers that begin again in another section | The item keeps the number that the source prints beside the number that the program counts by (D53). Dates, versions, decimals and headings with such a number are no items. Where that is not certain, nothing is taken, and the lines are named |
| Ordinary questions without a number (“Your age: ____”, “Your gender: □ female □ male”) | Named with their page, never taken by themselves; one button takes them to their places in the list (D53) |
| Word lists that count by themselves, bullets, symbol boxes, content controls | Read as Word prints them (D53) |
| Numbered answers under a question | Propose them as the choices of that question (D51) |
| Steps of an instruction, notes under a form | Kept out of the items, and named (D51), also under the name of a part (D52) |
| UCLA booklet containing several named versions | Isolate each candidate version instead of merging |
| Numeric anchors such as 0–4, 1–4 | Propose labeled numeric codes, disabled until confirmation |
| Explicit reverse-item list or star markers | Propose key directions, disabled until separate confirmation. Whole sentences such as “Reverse-scored items: 2, 4” are understood in English, Latvian and Russian (D53) |
| Any other sentence about scoring | Shown with its page over the answer scale, and not applied (D53) |
| Yes / No table columns | Propose textual answers, never invent 1/0 codes |
| Conditional phrase “If Yes to Question 8” | Warn, do not invent routing |
| PDF with scanned/image-only scale table and selectable bibliography | Reject bibliography as items; request independently approved local OCR |
| Legacy DOC without local antiword binary | Explain DOCX conversion |
| Purchase-only/licensed questionnaires | Warn about reproduction rights; never reconstruct unavailable licensed item banks |

Complex nested rating matrices, layouts with multiple columns, and scans without text are not yet reliably convertible. This importer must be considered a **human-reviewed drafting tool**, not a validated psychometric test generator.

## What became of every item (D53)

The last step shows an account that has to come out even: items read by the program, minus those the researcher left out because they are none, plus those the researcher added, are the items that go into the questionnaire. Beside it stand how many were compared with the source one by one, how many were not, how many still have a note, and which numbers are missing. The first and the last item are shown, because an item that is missing there leaves no gap in the numbers.

- *Compared* counts only what the researcher marked. That the program has no note on an item is never shown as a check.
- The same numbers go into the draft, the published version and the questionnaire file (`source.items`, [`QUESTIONNAIRE_EXCHANGE.md`](./QUESTIONNAIRE_EXCHANGE.md)), and stand on the page *Title and information* of the questionnaire.
- An item can be added at any place, also before the first and after the last one; what was left out can be put back; both are kept for the next start.

## Privacy-preserving audit of the supplied examples

Synthetic CI fixtures model the input characteristics of UCLA short, UCLA multi-scale compilation, ISMA Stress, PSS-10, PSQ and legacy Word demographic/conditional questionnaires. Full copyrighted questionnaires are not stored in the repository. The six private uploaded files are not available to GitHub Actions.

After copying those original documents to your research computer, run this command from the repository root and provide your own file paths:

~~~powershell
python tools/audit_local_survey_docs.py "C:\Research\UCLA-Questionnaire.pdf" "C:\Research\Stress-Questionnaire-F2.pdf" "C:\Research\percieved stress scale.pdf" "C:\Research\Perceived Stress Questionnaire (PSQ).pdf" "C:\Research\Self_Measures_for_Love_and_Compassion_Research_LONELINESS_AND_INTERPERSONAL_PROBLEMS.pdf" "C:\Research\QUESTIONNAIREEdited1.doc"
~~~

The audit prints document structure only — pages, item numbers found and missing, question types, shared scales (codes, evidence, linked items), the repeated answer block of coping-inventory layouts, letter-spacing repairs, documented scoring groups, item flags and what still blocks the draft. Titles, labels and names appear only as a hash prefix and a length, never as wording; `--show-titles` adds titles and warnings (which may quote the source), `--items` adds one line per item and `--ocr eng` (or `lav+eng`, `rus+eng`) also reports a local Tesseract reading of the first 20 PDF pages for comparison with the text layer. An explicit refusal for the image-backed PSQ text layer is currently a safe outcome. Always compare all extracted pages with the original source/manual and verify license rights.

## Engineering follow-ups

- Visual side-by-side page rendering with explicit location confidence rather than text excerpts.
- Optional, fully local OCR with researcher approval and controls for uncertain text.
- Rich Word matrix/grid capture and conditional rules.
- Version-specific scale scoring recipes with missing-value policy and reproducible source references.
- Native Windows/macOS GUI smoke tests and restricted licensed-source regression corpus.
