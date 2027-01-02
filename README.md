# SAYVIQ

**An open-source workspace for a whole statistical study, on your own computer.** Write the research question, plan the sample, build or import a questionnaire, check the data, run the analysis and write an APA-style report in Word. It is made for students and their supervisors, for researchers, and for people who analyse surveys at work.

[![Tests](https://github.com/APEFO-LTD/statistical-research-assistant/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/APEFO-LTD/statistical-research-assistant/actions/workflows/python-tests.yml)
[![The program on Windows](https://github.com/APEFO-LTD/statistical-research-assistant/actions/workflows/windows-gui-e2e.yml/badge.svg?branch=main)](https://github.com/APEFO-LTD/statistical-research-assistant/actions/workflows/windows-gui-e2e.yml)
[![MIT License](https://img.shields.io/badge/licence-MIT-163A5F)](LICENSE)

![The page Results: a two-way analysis of variance with its summary in words, its figure, and a mark that three checks are not confirmed yet](docs/images/program/result.png)

*The packaged program on Windows, with the invented study of the Handbook.*

> [!IMPORTANT]
> **This is a development preview for Windows.** There is no public release yet, and nobody outside the project has validated the program. Until that changes, try it with invented data or beside the software you trust. What it cannot do: [Known limitations](docs/KNOWN_LIMITATIONS.md).

| Start here | |
|---|---|
| **Try it** | [Installation guide](docs/INSTALLATION.md) |
| **Learn** | The Research Handbook: [English](handbook/pdf/Research-Handbook-EN.pdf) · [Latviešu](handbook/pdf/Research-Handbook-LV.pdf) · [Русский](handbook/pdf/Research-Handbook-RU.pdf) |
| **See where it is going** | [Roadmap](ROADMAP.md) · [What changed](CHANGELOG.md) |
| **Help, or report a problem** | [Contributing](CONTRIBUTING.md) · [Report an issue](https://github.com/APEFO-LTD/statistical-research-assistant/issues/new/choose) · [Report a weakness in private](SECURITY.md) |

## One study, from the question to the report

| Step | What the program does |
|---|---|
| **Question and plan** | Keeps the question, the hypotheses and every saved version of the plan. Whoever changes a hypothesis after the results is asked why, and the reason stays in the record |
| **Sample** | Says how many people find an effect that you name, what the people you can reach would show, or how many a precise estimate needs. It proposes no effect itself |
| **Questionnaire** | Builds a questionnaire, or reads one from Word, PDF or a scan, item by item beside its source |
| **Data** | Opens CSV, TSV, Excel and SPSS files. You confirm the level of every variable. Recoding, reversed items and scale scores become new columns; the source file stays as it is |
| **Analysis** | Finds a method by your question, your design and the confirmed levels, or lets you choose one. No test of normality changes the method |
| **Result** | Estimates, effect sizes, intervals, a figure, and the checks that wait for you. It knows its data, its options and the software that made it, and is marked when its data change |
| **Report** | One Word file with tables, numbered figures and references, in English, Latvian or Russian |
| **Review** | A package for your supervisor or a colleague, who reads it without being able to change it |

## What it calculates

<!-- methods: python tools/product_facts.py --readme -->
**33 analyses, each beside its article in the Handbook:**

- **Describe:** [Descriptive statistics](handbook/en/describe-sample.md) · [Explore distributions (boxplot, Q–Q)](handbook/en/normality.md) · [Descriptive statistics of many variables](handbook/en/describe-sample.md) · [Questions with several answers](handbook/en/several-answers.md)
- **One group against a known value:** [One sample against a known value (t / Wilcoxon / sign test)](handbook/en/one-sample.md) · [One proportion](handbook/en/proportions.md) · [Distribution against an expected one (chi-square goodness of fit)](handbook/en/goodness-of-fit.md)
- **Compare groups, or the same people again:** [Two independent groups (Welch t / Mann–Whitney U)](handbook/en/two-groups.md) · [Two independent proportions](handbook/en/proportions.md) · [Three or more groups (ANOVA / Welch ANOVA / Kruskal–Wallis)](handbook/en/several-groups.md) · [Two paired measurements (paired t / Wilcoxon)](handbook/en/paired-measurements.md) · [Change of a share in the same people (McNemar)](handbook/en/change-of-share.md) · [Three or more repeated measurements (RM ANOVA / Friedman)](handbook/en/repeated-measures.md) · [Two grouping variables (two-way ANOVA)](handbook/en/two-way-anova.md) · [Groups compared on several outcomes](handbook/en/multiple-tests.md)
- **Relationships:** [Correlation (Pearson / Spearman)](handbook/en/correlation.md) · [Correlation matrix](handbook/en/correlation.md) · [Correlation matrix with CIs and adjusted p](handbook/en/correlation.md) · [Partial correlation](handbook/en/partial-correlation.md) · [Chi-square test of independence](handbook/en/chi-square.md) · [Correlations: one variable with several](handbook/en/multiple-tests.md)
- **Models:** [Linear regression](handbook/en/linear-regression.md) · [Binary logistic regression](handbook/en/logistic-regression.md) · [Logistic regression with categorical predictors](handbook/en/logistic-regression.md) · [ANCOVA / general linear model](handbook/en/ancova.md) · [Linear model with categorical covariates](handbook/en/linear-regression.md) · [Mediation (structure of PROCESS Model 4)](handbook/en/mediation.md) · [Moderation (structure of PROCESS Model 1)](handbook/en/moderation.md) · [Conditional process (structure of PROCESS Model 7 or 14)](handbook/en/moderation.md)
- **Scales and their items:** [Cronbach’s α](handbook/en/reliability.md) · [McDonald’s ω + item analysis](handbook/en/reliability.md) · [Scale quality: α, ω and item diagnostics](handbook/en/item-analysis.md) · [Exploratory factor / component analysis](handbook/en/factor-analysis.md)
<!-- methods: end -->

What decides an answer, such as a known value, a reference category or the type of the sums of squares, is asked for and has no default. For several tests at once the correction is named in every table. Definitions, references and limits: [`docs/STATISTICAL_EXPANSION.md`](docs/STATISTICAL_EXPANSION.md) and [`docs/STAGE37_METHODS.md`](docs/STAGE37_METHODS.md). SAYVIQ covers common procedures of SPSS and does not promise all of SPSS: [what the two exchange](docs/SPSS_INTEROPERABILITY.md).

![Planning a sample: 64 people in each of two groups, with a table of what happens when the true effect is smaller](docs/images/program/sample-plan.png)

## Questionnaires

**Import.** Questionnaires in PDF and Word files are read beside their source page. Scans are read on your computer by a local OCR engine, in English, Latvian and Russian. Nothing is taken over silently: items that are missing, lines that are none and scales that need a second look are named, and you confirm the version, the codes and your right to use the instrument. How it works: [`docs/SCIENTIFIC_IMPORTER.md`](docs/SCIENTIFIC_IMPORTER.md), [`docs/VISUAL_OCR_IMPORT.md`](docs/VISUAL_OCR_IMPORT.md).

![Import of a scanned questionnaire: the scan with item 13 marked on the left, its wording to compare and correct on the right](docs/images/program/import.png)

**Build.** One questionnaire in five views: *Build*, *Logic*, *Appearance*, *Preview* and *Responses*. A published version never changes; a correction becomes the next version, and its answers are kept apart. *Tick all that apply* is counted as [one question](docs/MULTIPLE_RESPONSE.md). A questionnaire can be [saved as a file](docs/QUESTIONNAIRE_EXCHANGE.md) for a colleague.

**Give it out (experimental, for invented answers only).** The program writes a questionnaire as one HTML file. Participants answer in a browser, without this program and without a network, and give an encrypted file back. It can be shown by section, as a compact scale, one question at a time or as it was written, in one of five themes or your own. An answer can be taken back later, from every table.

- There is no online survey. Who answered, and how often, cannot be known.
- No security specialist has approved it, no lawyer has read it, and no person has tried it on a phone.
- Read first: [the file for participants](docs/QUESTIONNAIRE_AS_A_FILE.md), [its appearance](docs/QUESTIONNAIRE_EXPERIENCE_D57.md), [the care of the answers](docs/DATA_LIFECYCLE.md), [what it protects and what it cannot](docs/REMOTE_COLLECTION_SECURITY.md).

![The view Appearance: four ways to show the questions, five themes, and a note that the contrast is high enough](docs/images/program/appearance.png)

## Reports that can be repeated

- **Word files** in APA 7 style, in the layout of Latvian theses, or by the rules of your own guide: the program reads the guide of a university or a journal on your computer, puts every rule beside its sentence, and uses the ones that you confirm ([`docs/REQUIREMENT_PROFILES.md`](docs/REQUIREMENT_PROFILES.md)).
- **Provenance** of every result: data, options, seeds, versions.
- **One ZIP file** with data, codebook, results, seeds and versions, and for a part of the methods R code that gives the same numbers. Data and results also go to Excel, SPSS and CSV.

![A rule from a guide for theses beside the sentence that it comes from, waiting to be confirmed](docs/images/program/requirements.png)

## Your data stay with you

- The program works on your computer and has no account. It sends nothing about your study.
- An installed program asks GitHub for a newer version of itself, at most once a day and only as long as you leave that on.
- **An assistant is optional and off.** It works with a provider and a key of your own, shows what it would send before it sends it, writes drafts, and never calculates ([`docs/STAGE36_AI_ASSISTANT.md`](docs/STAGE36_AI_ASSISTANT.md)). It was tested against simulated providers only.
- Projects and backups are not encrypted. Protect the computer as you would for any file with the answers of people.
- An analysis proves no cause and replaces no professional judgement. The program checks what it can and says what it cannot.

## Where it runs

| | The program | What the automatic checks do there |
|---|---|---|
| **Windows 10 or newer, 64-bit** | the system it is built for: a package and an installer, not signed and not published yet | press the buttons of the packaged and of the installed program, one journey after another, and install, update and remove it |
| **macOS** | from source, for development, with Apple silicon. No package is offered | start it in its own window, from source and packaged, and repeat its calculations. Nothing is pressed |
| **Linux** | from source, for development. No package is offered | run its tests, without a window |
| **The page for participants** (experimental) | a file for a browser on a computer | fill it in with Edge, Chromium and Firefox on Windows, with WebKit and Chromium on macOS, and with all three engines on Linux |

A browser engine is not Safari and not a phone, and a green check replaces no person. Which check shows what: [`docs/CI_COVERAGE.md`](docs/CI_COVERAGE.md).

## Run it from source

With Python 3.12, in PowerShell:

```powershell
git clone https://github.com/APEFO-LTD/statistical-research-assistant.git
cd statistical-research-assistant
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements.txt
python app.py
```

macOS, Linux, scans, updates and what to do when something goes wrong: [`docs/INSTALLATION.md`](docs/INSTALLATION.md).

## How far it can be trusted

A [laboratory](validation/README.md) goes through 976 invented scenarios at every run, all methods with every option among them, and compares the numbers with R or with formulas written apart from the program ([results](validation/COVERAGE.md)). It is an automated comparison by the developer and no scientific approval. The package for an independent statistician is ready and waits for one: [`review/`](review/README.md).

<!-- status: python tools/product_facts.py --readme -->
| | What it means | Parts |
|---|---|---|
| **Implemented, and checked by the project** | Works, and the project compared it with a calculation made elsewhere, or walked through it on the packaged Windows program. This is the project's own check and no independent validation. | 22 |
| **Implemented** | Works and has tests of its own; nothing independent confirms it yet. | 9 |
| **Partly there** | Works for a part of what its name promises; the limits say which part is missing. | 11 |
| **Experimental** | Works in tests; how it does in real use is not known. | 7 |
| **Planned** | On the roadmap. There is nothing to use. | 19 |
| **Independently validated** | Somebody outside the project has looked at it and says so in writing. | **Nothing yet** |

<details>
<summary>Every part, by its status</summary>

**Implemented, and checked by the project**

- Research plan with questions, hypotheses and saved versions
- Trace from a hypothesis to its variables, analysis, result and report
- Library of a project's sources with local search
- Sample size, power, sensitivity and precision before a study
- Questionnaire workspace: build, logic, preview and responses
- Drafts saved while they are written, published versions that never change
- A questionnaire as a file, for another installation
- Questions with several answers, counted as one question, also for each group
- CSV, TSV and Excel files with a report of what is uncertain
- SPSS data files (.sav, .zsav) with labels, missing codes and levels
- Measurement levels that the researcher confirms
- Missing codes, recoding, reversed items and scale scores as new columns
- Register of the scales of a study
- Method by question, design and confirmed levels
- One variable with many, or groups on many outcomes, with a named correction
- Checks and cautions beside a result until they are confirmed
- Chart Studio
- Word report with texts, tables, figures and provenance
- Contradictions between requirement documents side by side, settled with a reason
- Requirement profiles of one's own that fill in the settings of a report after a preview
- Provenance of every result
- Data, codebook, results, seeds and versions in one ZIP file

**Implemented**

- The plan compared with what was done
- A cautious draft of the interpretation, made by fixed rules
- Numbers as the language of the report writes them, two decimals, three for p
- Layout of the Word file: APA 7, Latvian guides, or one's own
- A requirement profile as a file for a colleague
- Supervisor review of a project package, read-only, with comments in a file
- Research Handbook in the program and as a PDF manual
- Guided, Standard and Expert presentation
- A check for updates that can be switched off

**Partly there**

- Responses entered on this computer
- Questionnaires read from PDF and Word, scans by local OCR
- Effect sizes with intervals
- Report in English, Latvian or Russian
- Settings from the published requirements of a programme
- Rules read from the researcher's own documents, each beside its sentence
- R code for a result
- A laboratory that tries the methods and the questionnaires on invented studies at every run
- Interface in three languages, results included
- Keyboard, visible focus and names for screen readers
- Windows program with an installer

**Experimental**

- A questionnaire as a file for participants, with encrypted answers that come back as files
- Information for participants, choices they may refuse, and a receipt
- Taking an answer back from every table, the time of keeping, the end of a study and a history
- Questions that ask for what names a person, and small groups, are pointed out
- Four ways to show a questionnaire to participants: by section, as a compact scale, one question at a time, or as it was written
- Theme Studio: the look of a questionnaire for participants, with five themes and one's own
- Optional AI assistant with the researcher's own key

**Planned**

- Online survey
- The page for participants tried by people, on phones and with screen readers
- A preview of the page for participants inside the program
- Selecting cases and weighting
- Analyses of subgroups and split files
- Merging, joining and appending datasets
- A data grid for large tables, with reversible edits
- Multivariate analysis of variance (MANOVA)
- Multinomial logistic regression
- K-means clustering
- Kaplan–Meier analysis and Cox regression
- Theil–Sen and Deming regression
- TURF analysis
- Bayesian models, structural equations, mixed models, time series
- A versioned interface for AI services and other programs, with MCP as an option
- Version in the browser
- Program for macOS
- Program for Linux
- Narrated video tutorials

</details>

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
<!-- status: end -->

The limits and the evidence of each part: [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md) and [`docs/product/capabilities.json`](docs/product/capabilities.json), from which the lists on this page are written.

## Documentation

| | |
|---|---|
| **Research Handbook** | PDF: [English](handbook/pdf/Research-Handbook-EN.pdf) · [Latviešu](handbook/pdf/Research-Handbook-LV.pdf) · [Русский](handbook/pdf/Research-Handbook-RU.pdf). In the program: **F1**. Online, article by article: [the path of a study](handbook/en/study-path.md), [which method answers my question?](handbook/en/choose-method.md), [first tutorial](handbook/en/tutorial-first-look.md). The Latvian and Russian translations are drafts, and no methodologist has reviewed the text |
| **Questionnaires** | [Choose and import one](handbook/en/choose-questionnaire.md) · [Build one](handbook/en/build-questionnaire.md) · [Its look](handbook/en/questionnaire-look.md) · [A file for participants](handbook/en/questionnaire-file.md) · [Care of the answers](handbook/en/care-of-answers.md) |
| **Statistics** | [Methods, definitions and references](docs/STATISTICAL_EXPANSION.md) · [Mediation, moderation, linear models](docs/STAGE37_METHODS.md) · [Validation](validation/README.md) · [Package for a statistician](review/README.md) |
| **Coming from SPSS** | [Files](handbook/en/spss-files.md) · [Menus](handbook/en/spss-menus.md) · [Why a number can differ](handbook/en/spss-differences.md) |
| **The project** | [Roadmap](ROADMAP.md) · [Changes](CHANGELOG.md) · [Known limitations](docs/KNOWN_LIMITATIONS.md) · [What the checks show](docs/CI_COVERAGE.md) · [Status and evidence, commit by commit](docs/product/sai/IMPLEMENTATION_STATUS.md) · [Decisions](docs/product/sai/IMPLEMENTATION_DECISIONS.md) · [The way to a first release](docs/INTEGRATION_PLAN.md) · [History](docs/HISTORY.md) |

The installer, the program's folders and this repository still carry the former name, *Statistical Research Assistant*.

## Contribute

Statisticians, native speakers of Latvian and Russian, people who use a screen reader, and anybody who works through a study with invented data and tells us where they were stuck can help most now. [`CONTRIBUTING.md`](CONTRIBUTING.md) says how to start, how to run the tests and what a change needs. Please keep the data of participants and licensed questionnaires out of issues and pull requests.

## Licence

[MIT](LICENSE), © 2026 APEFO LTD. The program for Windows contains work of others under their own licences, among them libraries of the OCR engine under the GPL and the LGPL, which run as a program of their own: [`licenses/README.txt`](licenses/README.txt) names them and where their texts are.

Developed by [APEFO LTD](https://apefo.ltd/sayviq/), with AI assistance for code, documentation and debugging.
