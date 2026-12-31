# SAYVIQ

SAYVIQ is an open-source statistical research workspace for Windows. Build a questionnaire or import a spreadsheet, check how variables are coded, run an analysis and export an APA-style report to Word. Your project stays on your computer.

**Development preview** · [Set it up](#set-it-up) · [Recent commits](https://github.com/APEFO-LTD/statistical-research-assistant/commits) · [Roadmap](ROADMAP.md) · [MIT license](LICENSE)

There is no public release yet. The installers that the checks build are unsigned previews for testing within the project. To follow the handbook tutorials, use the preview and fictional data. The installer, the program's folders and this repository still carry the former name, *Statistical Research Assistant*.

## Research Handbook

[English (PDF)](handbook/pdf/Research-Handbook-EN.pdf) · [Latviešu (PDF)](handbook/pdf/Research-Handbook-LV.pdf) · [Русский (PDF)](handbook/pdf/Research-Handbook-RU.pdf)

The handbook covers method selection, interpretation and reporting, with five guided tutorials. In the preview, press **F1** to read it offline. The Latvian and Russian translations are drafts, and no methodologist has reviewed the text. How it is made: [`docs/HANDBOOK.md`](docs/HANDBOOK.md).

## What works, and whose check stands behind it

<!-- The table: python tools/product_facts.py --readme -->
| | What it means | What it is |
|---|---|---|
| **Implemented, and checked by the project** (22) | Works, and the project compared it with a calculation made elsewhere, or walked through it on the packaged Windows program. This is the project's own check and no independent validation. | Research plan with questions, hypotheses and saved versions; Trace from a hypothesis to its variables, analysis, result and report; Library of a project's sources with local search; Sample size, power, sensitivity and precision before a study; Questionnaire workspace: build, logic, preview and responses; Drafts saved while they are written, published versions that never change; A questionnaire as a file, for another installation; Questions with several answers, counted as one question, also for each group; CSV, TSV and Excel files with a report of what is uncertain; SPSS data files (.sav, .zsav) with labels, missing codes and levels; Measurement levels that the researcher confirms; Missing codes, recoding, reversed items and scale scores as new columns; Register of the scales of a study; Method by question, design and confirmed levels; One variable with many, or groups on many outcomes, with a named correction; Checks and cautions beside a result until they are confirmed; Chart Studio; Word report with texts, tables, figures and provenance; Contradictions between requirement documents side by side, settled with a reason; Requirement profiles of one's own that fill in the settings of a report after a preview; Provenance of every result; Data, codebook, results, seeds and versions in one ZIP file |
| **Implemented** (9) | Works and has tests of its own; nothing independent confirms it yet. | The plan compared with what was done; A cautious draft of the interpretation, made by fixed rules; Numbers as the language of the report writes them, two decimals, three for p; Layout of the Word file: APA 7, Latvian guides, or one's own; A requirement profile as a file for a colleague; Supervisor review of a project package, read-only, with comments in a file; Research Handbook in the program and as a PDF manual; Guided, Standard and Expert presentation; A check for updates that can be switched off |
| **Partly there** (11) | Works for a part of what its name promises; the limits say which part is missing. | Responses entered on this computer; Questionnaires read from PDF and Word, scans by local OCR; Effect sizes with intervals; Report in English, Latvian or Russian; Settings from the published requirements of a programme; Rules read from the researcher's own documents, each beside its sentence; R code for a result; A laboratory that tries the methods and the questionnaires on invented studies at every run; Interface in three languages, results included; Keyboard, visible focus and names for screen readers; Windows program with an installer |
| **Experimental** (7) | Works in tests; how it does in real use is not known. | A questionnaire as a file for participants, with encrypted answers that come back as files; Information for participants, choices they may refuse, and a receipt; Taking an answer back from every table, the time of keeping, the end of a study and a history; Questions that ask for what names a person, and small groups, are pointed out; Four ways to show a questionnaire to participants: by section, as a compact scale, one question at a time, or as it was written; Theme Studio: the look of a questionnaire for participants, with five themes and one's own; Optional AI assistant with the researcher's own key |
| **Planned** (5) | On the roadmap. There is nothing to use. | Online survey; Selecting cases and weighting; Bayesian models, structural equations, mixed models, survival, time series; Version in the browser; Program for macOS |
| **Independently validated** | Somebody outside the project has looked at it and says so in writing. | **Nothing yet.** |

What nobody has done yet:

- Nobody has worked through every scenario on a real Windows computer (issue #80).
- No screen reader was used on the program.
- No native speaker has reviewed the Latvian and Russian texts.
- No independent statistician has reviewed the methods and the choices in them; a package for such a review is ready.
- No methodologist has reviewed the Handbook or the wording of the results.
- Nobody has answered a questionnaire as a file on a real iPhone, iPad, Android phone, Mac or Windows computer.
- No independent security specialist has approved the questionnaire as a file. Two local reviews of it found five faults, which are repaired.
- No lawyer and no data protection officer has read the texts for participants or the plan for collecting answers.
- No file saved by IBM SPSS Statistics itself was tried.
- The Word files were not opened in the desktop version of Word.
<!-- The end of the table. -->

Each part with its limits and its evidence, and the status of each of the 33 analyses, is in [`docs/product/capabilities.json`](docs/product/capabilities.json).

## What it does

**One project from the question to the report.** The research question, the hypotheses and the plan are kept with every saved version. Variables get a measurement level that the researcher confirms. Each result knows its data, its options and the software that made it, is marked when its data change, and can be followed back to its hypothesis. A report goes to Word with its tables, figures and references, in English, Latvian or Russian; data and results go to Excel, SPSS and CSV files, and for a part of the methods as R code.

**Statistics, and a plan for the sample.** 33 analyses: description, one group against a known value, proportions, two and more groups, two grouping variables, the same people measured again (McNemar's test for a yes or no), correlation and partial correlation, linear and logistic regression with categories, mediation and moderation, reliability and factor analysis. What decides an answer, such as a known value, a reference category or the type of the sums of squares, is asked for and has no default. Definitions, references and limits: [`docs/STATISTICAL_EXPANSION.md`](docs/STATISTICAL_EXPANSION.md); the status of each analysis with its evidence: [`docs/product/capabilities.json`](docs/product/capabilities.json). No statistician outside the project has reviewed the methods.

*Plan the sample* (from *Home* or a project) needs no data: how many people find an effect that you name, what the people you can reach would show, or how many a precise estimate needs. The decision and its reason are kept with the project and go into the report.

**Questions with several answers.** *Tick all that apply*: *Data → Several answers* turns the columns of such a question into one question, and *Count the answers* gives numbers, percentages of responses and of respondents with a named base, individual intervals and a figure for the report, for everyone and for each group side by side, with a test of the groups if you ask for one. The definition comes from a questionnaire made here, from an SPSS multiple response set, from a codebook, or from the researcher, who confirms it. An answer that was not selected is never counted as a missing answer; what an empty row means is asked. Try it with the samples *Students*, *Volunteering* and *Customers*. Definitions, SPSS exchange and limits: [`docs/MULTIPLE_RESPONSE.md`](docs/MULTIPLE_RESPONSE.md).

**Questionnaires.** One questionnaire in five views: *Build*, *Logic* (who is asked what), *Appearance* (how participants see it), *Preview* (as on a computer or a phone, nothing is saved) and *Responses*. A draft is saved while it is written. A published version never changes; a correction becomes the next version, and its responses are kept apart. Questionnaires in Word and PDF files are read beside their source page and confirmed item by item.

*Save as a questionnaire file* writes the definition alone, without responses, for a colleague or another computer. There it opens as a draft, and its new user confirms the wording and codes, the scoring and the right to use it: [`docs/QUESTIONNAIRE_EXCHANGE.md`](docs/QUESTIONNAIRE_EXCHANGE.md). Responses are entered on this computer; the program has no online survey.

*Give out as a file…* (**experimental, for invented answers only**) writes a published version as one HTML file. Participants answer in a browser on a computer, without this program and without a network, and give an encrypted file back; the program checks every file by its own rules and adds the answers to the same table, codebook and scales. Nothing is sent by the program or by the page. Automatic tests have filled it in with Edge on Windows and with the engines of Chrome, Firefox and Safari; no person has tried it on a phone or on a Mac. An iPhone or iPad usually shows only a preview of such a file. Who answered and how often cannot be known. No independent security specialist has approved it, and no legal review has taken place: [`docs/QUESTIONNAIRE_AS_A_FILE.md`](docs/QUESTIONNAIRE_AS_A_FILE.md).

The page can be shown by section, as a compact scale, one question at a time or as it was written, in one of five themes or in one's own, with a live preview (**experimental**): [`docs/QUESTIONNAIRE_EXPERIENCE_D57.md`](docs/QUESTIONNAIRE_EXPERIENCE_D57.md). It says first who asks, why and for how long. An answer can be taken back with the code of a receipt: it goes from every table of every project on this computer, and the results that used it are marked. What the program cannot reach, exported files and backups among it, is named: [`docs/DATA_LIFECYCLE.md`](docs/DATA_LIFECYCLE.md).

**An assistant, if you want one.** It is off until you connect a provider with a key of your own. It drafts explanations for you to check; it never calculates and never decides ([`docs/STAGE36_AI_ASSISTANT.md`](docs/STAGE36_AI_ASSISTANT.md)). It was tested against simulated providers only.

SAYVIQ covers common workflows of SPSS and does not promise all of SPSS.

## Where it runs

| | The program | What the automatic checks do there |
|---|---|---|
| **Windows 10 or newer, 64-bit** | the program that is built for people: a package and an installer, unsigned | press the buttons of the packaged and of the installed program, one journey after another, and install, update and remove it |
| **macOS, Linux** | from source, for development. No package is offered | [`docs/CI_COVERAGE.md`](docs/CI_COVERAGE.md) |
| **The page for participants** (experimental) | a file for a browser on a computer | open it in Edge, Chromium and Firefox on Windows, in WebKit and Chromium on macOS, and in all three engines on Linux |

A page in a browser engine is not the program, and a browser engine is not Safari or a phone: which check shows what is in [`docs/CI_COVERAGE.md`](docs/CI_COVERAGE.md).

## How it is tested

A laboratory goes through 976 invented scenarios, all 33 methods with every option among them, and compares the numbers with R or with formulas written apart from the program: [`validation/README.md`](validation/README.md), results in [`validation/COVERAGE.md`](validation/COVERAGE.md). It is an automated comparison by the developer and no scientific approval; the review by an independent statistician is open, and the package for it is in [`review/`](review/README.md).

## Set it up

From source, with Python 3.12, in PowerShell:

```powershell
git clone https://github.com/APEFO-LTD/statistical-research-assistant.git
cd statistical-research-assistant
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements.txt
python app.py
```

`git clone` brings `main`. If you read this on another branch, add `--branch` and its name. The first start fetches the native window of the toolkit once and needs the network for it. Scans are read with Tesseract 5 and its data for English, Latvian and Russian, which has to be installed beside the program when it runs from source; the Windows package brings its own.

The tests take the better part of an hour in one process:

```powershell
python -m unittest discover -s tests
```

## Review and contribute

Explore the [statistical checks](validation/COVERAGE.md) or [report an issue](https://github.com/APEFO-LTD/statistical-research-assistant/issues). Include your operating system, the version or commit, steps to reproduce and the expected result. Use synthetic examples and keep participant data out of public issues.

A statistician finds everything for a review without the program in [`review/`](review/README.md).

## Privacy, and what a number means

- The program works on this computer and sends nothing about your study. It asks GitHub for a new version of itself only if you leave that on, and the assistant sends what you have seen and allowed.
- Keep participants' data out of the repository: from source, `data/` is not under version control.
- A questionnaire as a file for participants is a trial with invented answers. What it protects and what it cannot: [`docs/REMOTE_COLLECTION_SECURITY.md`](docs/REMOTE_COLLECTION_SECURITY.md), section 3.
- Codes such as 1 to 5 can be ordered answers or the numbers of groups. The program suggests a level and waits for your word.
- It checks what it can and says what it cannot. It does not prove causes and does not replace professional judgement.

## Licence

[MIT](LICENSE), © 2026 APEFO LTD. The package for Windows contains work of others under their own licences, among them the libraries of the OCR engine under the GPL and the LGPL, which run as a program of their own; each build lists its parts ([`docs/STAGE368_BUILD_LOCK.md`](docs/STAGE368_BUILD_LOCK.md), section 5), and their texts are in the folder of the program ([`licenses/README.txt`](licenses/README.txt)).

## Where things are written down

| | |
|---|---|
| [`ROADMAP.md`](ROADMAP.md) | what comes next, what is planned and what is not |
| [`docs/product/sai/IMPLEMENTATION_STATUS.md`](docs/product/sai/IMPLEMENTATION_STATUS.md) | what was built, with its commits, tests and hosted checks |
| [`docs/OWNER_ACCEPTANCE.md`](docs/OWNER_ACCEPTANCE.md) | what a person still has to try on Windows |
| [`docs/INTEGRATION_PLAN.md`](docs/INTEGRATION_PLAN.md) | how this branch comes into `main`, and what is missing for a first public preview |
| [`docs/HISTORY.md`](docs/HISTORY.md) | the notes of the earlier stages |

Developed with AI assistance for code, documentation and debugging.
