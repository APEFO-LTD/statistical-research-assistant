# Exchanging questionnaires (D46)

What a questionnaire file of SAYVIQ holds, what happens when one is opened, and the contract that a later form or web survey would share. The code is `questionnaire_file.py` (format and checks) and `workspace_exchange.py` (dialogs). `tests/test_questionnaire_file.py` compares the tables below with the code.

Implemented: exchange between two installations of SAYVIQ, on this format. Since D56B, as an experiment: a form for respondents as a file (section 6). Not implemented: a web survey (section 7).

## 1. What was there before

| Place | What it holds | Why it was not enough |
|---|---|---|
| Project backup (`.sra`) | The whole project: datasets, results, linked questionnaires as SQLite files **with their responses** | A questionnaire must travel without participants' answers |
| Published questionnaire (`survey_<id>.sqlite3`) | Definition and responses in one database | The same; and a database from somebody else is not a file to open |
| Codebook of exported responses (`*_codebook.json`) | The definition as variables: names, types, codes, rules | It describes a dataset; the program does not read a questionnaire from it |
| Draft (`drafts/<id>.json`) | The draft, with the project it belongs to and the name of its source file | It is the program's own working file |

The questions are written with the same field names as in the storage and the codebook, so there is one model of a question and no second builder.

## 2. The file

JSON text in UTF-8, named `<title>_v<version>.questionnaire.json` (a draft has no version). At most 5 MB.

| Field | What it is |
|---|---|
| `format` | `sayviq-questionnaire` |
| `format_version` | `1`. A program reads the versions it knows and refuses a newer one with a message that names the program that wrote it |
| `made_with`, `saved_at` | The program and its version; when the file was saved |
| `questionnaire` | `title`, `instructions`, `language`, `identity`, `version`, `status`, `published_at` |
| `rights` | `statement`: `own`, `permission` or `personal`; `note`: whose permission or which licence |
| `source` | `instrument`, `document_sha256`, `pages`, `read`, `ocr_language`, `items`, `confirmed`, `confirmed_at` |
| `questions` | The questions in their order (section 3) |
| `fingerprint` | SHA-256 of everything else in the file, as JSON with sorted names and without spaces |

- `identity` is the same for all versions of a questionnaire (32 hexadecimal digits). A draft gets it when it is first saved as a file.
- `language` is the code of the language the questions are written in. A questionnaire has one language; translations are questionnaires of their own.
- `read` says how the source was read: `pdf_text_layer`, `tesseract_tsv` (a scan), `plain_text`, or `word_structure` (since D53: the paragraphs and tables of a Word document, which has no pages of its own; `pages` then counts parts of the text).
- `items` (since D53) says what became of the items of the document, as whole numbers: `read` by the program as items; `left_out` by the researcher, because they are none; `added` by the researcher; `taken` into the questionnaire (`read` − `left_out` + `added`); `compared` with the source one by one, and `not_compared`; `absent`, numbers that the sequence lacks and that the source leaves out too, as the researcher confirmed; `not_taken`, lines like questions without a number that the researcher saw and did not take. They describe the import. The questions can have been changed since, so `taken` need not be the number of `questions`.
- The fingerprint shows that a file was changed or damaged after it was saved. **It does not prove who wrote it:** anyone who changes a file can seal it again.

## 3. A question

| Field | Type | Meaning |
|---|---|---|
| `key` | text | The variable name; stable across versions |
| `prompt` | text | The wording |
| `kind` | text | `single_choice`, `multiple_choice`, `likert5`, `likert7`, `rating_scale`, `yes_no`, `number`, `short_text`, `long_text`, `date`, `consent` |
| `required` | true/false | An answer is needed (if the question is asked) |
| `options` | list of texts | The answers of a choice question |
| `none_option` | text | The option of `multiple_choice` that excludes the others |
| `section`, `page`, `page_title` | text, whole number, text | Where it stands |
| `value_labels` | object | Code → label of a rating. Codes are whole numbers, written as text |
| `min_label`, `max_label` | text | The ends of `likert5` or `likert7` without other labels |
| `missing_options` | object | `DK` (*do not know*) and `PNA` (*prefer not to answer*) → their labels. They are missing values, not scores |
| `scale_id` | text | The scale the item belongs to |
| `reverse_scored` | true/false | The item is reversed when the scale is scored |
| `condition` | object | `question`, `operator` (`equals`, `not_equals`, `greater`, `less`), `value`: the question is asked only if an **earlier** question was answered so |

A field that says nothing (empty, false) is left out. A reusable answer scale is the set of codes and labels of the questions that use it; after opening the file it is offered for other questions as before.

## 4. What is never in the file

Responses, datasets, projects, results, file names and paths, names of users, keys, AI logs, and the source document itself. The writer copies named fields only, so what the program learns to keep in the future does not appear in a file by itself. A test publishes a questionnaire with such values beside it and looks for them in the file.

## 5. Opening a file

A file is somebody else's data. It is measured, parsed and checked field by field; nothing in it is run, and it can write nothing.

- **Refused with a reason:** larger than 5 MB, not JSON, another format, a newer format version, a name that stands twice in one object, a known field of a wrong type, no questions, more than 1,000 questions.
- **Named in the summary:** fields this version does not know, questions of an unknown type (they cannot be asked here and are left out), parts of a rule that are missing, everything that would stop publishing (the same checks as in the builder: names used twice, rules that point to no earlier question, codes, lengths), whether the content is as it was saved, what the sender states about passing it on, and what this computer has of the same questionnaire.
- **It opens as a draft** beside the others. Published questionnaires and responses are never changed.
- **The number of the version** (since D56B.1). An intact file of a published version, published here without a change, is that version and keeps its number, unless the number is in use here. Anything else becomes a new version, with a number after those that are here and after the one of the file. Until then every file became the next version *of this computer*, so version 3 could be called version 1 on another one, and answers and copies of keys that name version 3 did not find it.
- **The sender's confirmations do not count.** Before publishing, the researcher confirms the wording and codes, the scoring (if there are scales or reversed items) and the right to use it. What the sender had confirmed is kept as information.

Saving asks whether the questionnaire may be passed on, and nothing is chosen in advance. The program says that permission to use an instrument is not permission to share it. It cannot check a licence.

## 6. An offline form for respondents: the proposal of D46

*Since D56B (2026-12-30) there is one, as an experiment for invented answers:* [`QUESTIONNAIRE_AS_A_FILE.md`](./QUESTIONNAIRE_AS_A_FILE.md) describes the page, the response file and the import. It differs from what follows in one main thing: the response is encrypted on the respondent's device. What follows is the reasoning of D46, on which it rests, and is kept as it was written.

**The idea.** One HTML file made from a published version. The researcher sends it; a respondent opens it in a browser without the program and without a network, answers, and saves a response file that the researcher opens in SAYVIQ.

**It is feasible** with the format above: the file would hold the questions and a small script. The conditions the owner set can be met as follows.

| Condition | How |
|---|---|
| No scripts from elsewhere, no network | Everything inline; a content security policy in the page that allows only its own script and style and forbids connections, forms and frames |
| No silent upload | There is no connection to upload through; the only way out is the button *Save my answers* |
| Browser storage is not the only copy | None is used. The page warns before it is closed with unsaved answers |
| Explicit export | A response file is saved by the respondent and named by the page |
| Stable version | The page and the response file name the questionnaire's identity, version and fingerprint; another version is refused when it is opened |
| Validation and skipped questions | The rules of `survey_storage.questions_asked` and `submit_response` in a second language (JavaScript), held to the first by one set of test cases |

**The response file it would write** (`sayviq-response`, version 1): `questionnaire` (`identity`, `version`, `fingerprint`), `response_id` (random), `completed_at`, `answers` (question key → answer; codes as whole numbers, several answers as a list, `DK`/`PNA` as such). No device, browser, address or name.

**What speaks against doing it now**

- A response file is readable text. Sent by e-mail it is neither confidential nor anonymous. Sensitive studies would need an encrypted file and a key that the researcher keeps, which is a decision about security, not about a form.
- Nobody can tell who filled it in, how often, or whether the file was changed.
- Opening a local HTML file and saving from it works in desktop browsers. On phones, where most respondents are, it depends on the system and the app that opens the attachment, and has to be tried on real devices first.
- A second implementation of the rules has to be kept equal to the first for as long as both exist.

**Recommendation.** Defer. Decide it together with the web survey, because the page, the response format and the rules in JavaScript would be shared. If a researcher needs it earlier: desktop browsers only, for data that is not sensitive, with these limits stated in the dialog.

## 7. A future web survey (not implemented)

A self-hosted survey would take the same questionnaire file and give back the same response file, one for each response. That keeps the analysis program and the survey independent: a published version is identified by `identity`, `version` and `fingerprint` on both sides, and a response that names another content is refused.

Since D56B the page and the response file exist, as files that people pass on. What a survey adds does not belong in the questionnaire file: links and tokens, opening and closing, the study information and consent process, storage, retention, withdrawal and deletion. They need a privacy and threat model first: since D56A it is [`REMOTE_COLLECTION_SECURITY.md`](./REMOTE_COLLECTION_SECURITY.md). There is no service.

## 8. Changing the format

- A new optional field: the same `format_version`; older programs name it in the summary and leave it out.
- A field that changes what a question means, or a new kind of question that must not be dropped: a new `format_version`. The program goes on reading the versions before it.
- Never: a field that is run, a path, a value of a participant.
