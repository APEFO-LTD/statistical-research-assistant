# Roadmap

Where SAYVIQ is going, and what is already there. There are no dates: none has been promised. What the program can do today, with its limits and its evidence, is in the [README](README.md), in [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md) and in [`docs/product/capabilities.json`](docs/product/capabilities.json).

- [In short](#in-short)
- [What comes next](#what-comes-next): [a first public preview](#p0-a-first-public-preview), [data](#p1-working-with-data-d67), [statistics](#p1-and-p2-more-statistics-d68), [AI services and other programs](#p1-ai-services-and-other-programs-d61), [speed](#p1-speed-that-is-measured-d69), [macOS and Linux](#p0-and-p2-macos-and-linux-d60), [participants](#the-page-for-participants-d56-and-d57), [tutorials](#tutorials-d58)
- [What is there](#what-is-there)
- [Directions, in detail](#directions-in-detail)
- The earlier roadmap, stage by stage: [`docs/ROADMAP_HISTORY.md`](docs/ROADMAP_HISTORY.md)

## In short

| | |
|---|---|
| **Where it stands** | The whole program is in `main`: a development preview for Windows, without a public release |
| **Now** | The first public preview, and people who look at what automatic checks cannot see |
| **Next** | Working with data (cases, weights, groups, merging), three more statistical methods, an interface for AI services that the program controls |
| **Later** | Survival analysis, robust regression, TURF, packages for macOS and Linux |
| **Always** | One Python engine for every calculation. Work on the researcher's own computer comes first. No number, source or approval is invented |

**The goal** is a local-first, reproducible workspace for a whole study: from hypothesis to evidence, for students, supervisors, researchers, universities, marketing professionals and business analysts. It covers question, hypotheses, questionnaire, data, analysis, interpretation and report. It began with psychology and marketing questionnaires and keeps their depth, but it is not a psychology program, and it does not promise to reproduce every procedure of IBM SPSS Statistics.

## What comes next

The owner set this order on 2026-12-31 ([issue #83](https://github.com/APEFO-LTD/statistical-research-assistant/issues/83)). P0 comes before P1, P1 before P2. **Nothing with an empty box is in the program.** Work on a part begins with the owner's word; a *D* number leads to the record of its decisions in [`IMPLEMENTATION_DECISIONS.md`](docs/product/sai/IMPLEMENTATION_DECISIONS.md) as soon as there are any.

### P0. A first public preview

- [x] The program, the Handbook and the documents in `main` (pull request #82; D63, D66)
- [x] The public pages: README with pictures of the program, limits, changes, how to contribute and how to report a weakness. What they say of the program is written from its registries, and a test compares them
- [ ] The first public pre-release, `1.0.0-preview.300`. Its notes are ready. It needs the owner's key for updates and the owner's word to publish; it will not be signed and says so ([`docs/INTEGRATION_PLAN.md`](docs/INTEGRATION_PLAN.md))
- [ ] The owner's walk through the program on Windows ([issue #80](https://github.com/APEFO-LTD/statistical-research-assistant/issues/80), [`docs/OWNER_ACCEPTANCE.md`](docs/OWNER_ACCEPTANCE.md))
- [ ] An independent statistical review. The package is ready: [`review/`](review/README.md)
- [ ] An independent security review and a legal review of everything that concerns participants
- [ ] Native readers for the Latvian and Russian texts; a screen reader used on the program, and the keyboard alone
- [ ] The tools under *Data → Prepare* in Latvian and Russian, without a default for the answers that a score needs ([left open by the review of November](docs/STAGE374_REVIEW_RECORD.md))

### P1. Working with data (D67)

- [ ] **Selecting cases and weighting.** Cases that are left out are counted and named. Frequency, analytic and survey weights are three different things; a table says which method takes which of them, and a weight that a method cannot use is refused and never ignored
- [ ] **Analyses of subgroups and split files:** the same analyses for each group, with the size of every group, a warning for small ones and a correction for their number
- [ ] **Merging, joining and appending datasets**, with a preview: keys, duplicates, types, codebooks that disagree, and where every row came from. The source files stay as they are
- [ ] **A data grid for large tables, with reversible edits:** keyboard and clipboard, codes and labels, clear rules for missing values

### P1 and P2. More statistics (D68)

- [ ] P1: **Multivariate analysis of variance (MANOVA)**, with its assumptions, unequal groups and what follows it
- [ ] P1: **Multinomial logistic regression**, with a reference that the researcher names, sparse classes, convergence and separation
- [ ] P1: **K-means clustering**, with scaling, seeds, several starts, stability and the limits of what a cluster means
- [ ] P2: **Kaplan–Meier analysis and Cox regression**, with censoring, intervals, ties and a check of proportional hazards
- [ ] P2: **Theil–Sen and Deming regression:** the first for outliers, the second for two measurements that both have error
- [ ] P2: **TURF analysis** for marketing research: reach and frequency with stated denominators, and a limit for the number of combinations
- [ ] Kept from before: ordinal and polychoric methods, confirmatory factor analysis, mixed and multilevel models. **Bayesian models, structural equations, mixed models, time series** are looked at one at a time
- **Done means:** definitions; an independent reference (R or an analytical result); effects with intervals; what happens with missing values, ties, weights and degenerate data; scenarios in the [laboratory](validation/README.md); results in three languages; a Handbook article; an entry in the registry. An automatic comparison is never called scientific approval

### P1. AI services and other programs (D61)

- [ ] **A versioned interface for AI services and other programs, with MCP as an option.** First a typed service inside the program over the one engine: one source for methods, schemas, what is allowed, results and their provenance. Then a narrow local command line with JSON; nothing listens on a network by default
- [ ] Adapters for the function calls of different providers and of local models. The program runs the tools, not the model
- [ ] MCP only as one more adapter, after the interface and its threat model: off by default, read-only at first, no free code, no free access to files, no export of raw data
- [ ] Permissions for each project, a preview of everything that leaves the computer, summaries instead of rows, a local log, and a person who confirms every choice of method and every lasting change. Text in a document or an answer is data and never an instruction

### P1. Speed that is measured (D69)

- [ ] A public, repeatable benchmark for a thousand to a million rows: reading, calculating, showing, memory, start and size. No claim of being faster than something else without the same work on both sides
- [ ] A shorter start and a smaller installer, without giving up a check or the work without a network. Rust only for a measured bottleneck ([the gate](#architecture-owner-2026-12-22-d32))

### P0 and P2. macOS and Linux (D60)

- [ ] P0: **Program for macOS:** whether a signed and notarised package is feasible, and a person who works with it. A check starts the program on a Mac with Apple silicon today; that is no package and no promise ([`docs/CI_COVERAGE.md`](docs/CI_COVERAGE.md))
- [ ] P2: **Program for Linux**, after macOS
- [ ] Later: **Version in the browser**, for one's own machine or an institution

### The page for participants (D56 and D57)

- [ ] **The page for participants tried by people, on phones and with screen readers** ([`docs/USABILITY_TRIAL_D57.md`](docs/USABILITY_TRIAL_D57.md)), and what they find repaired
- [ ] **A preview of the page for participants inside the program**, after the first public preview: it needs a newer toolkit, and with it every check again (D57, S7)
- [ ] **Online survey:** only after a security review, a legal review and an institution that answers for the data (D56D, D56E)

### Tutorials (D58)

- [ ] **Narrated video tutorials** of the real program with invented data: English narration first, with English, Latvian and Russian subtitles. The list of lessons is in [direction 6](#directions-in-detail). None is recorded before the pages it shows are settled

## Product direction

- **Core positioning:** *From hypothesis to evidence.*
- **Markets:** Latvia first, then the Baltic countries, then the wider European market. English, Latvian and Russian; the Latvian and Russian texts need a native review.
- **What sets the product apart:** the complete research lifecycle, with particular emphasis on research integrity, hypothesis traceability, reproducibility, questionnaire workflows and supervisor review.
- **Name.** *SAYVIQ* is the public name (owner, 2026-12-23), and the application shows it (D44). Identifiers, folders, the installer's own name and the project format stay as they are; their migration is a separate piece of work. *SAI* is a former codename and stays in some documents and in code. No check of the name as a trademark, company name or domain is recorded.

## Architecture (owner, 2026-12-22; D32)

- **No rewrite in Rust at this stage.** The Python statistical engine, with its tests and its comparisons, stays.
- **Rust only for a measured bottleneck**, as a small extension beside the Python code, when all of this holds: a user waits for it on a realistic dataset, a vectorised NumPy or SciPy version is not enough, and the results equal those of the present engine in its tests on Linux and Windows. The thresholds are gate 2 of `docs/product/sai/architecture_and_multidisciplinary_strategy.md`. Nothing measured so far meets them: the slow places of Phase 6 were solved in Python.
- **Unchanged:** one code base for the desktop and the browser, work on the researcher's own computer, project format 6 and the projects made so far. The browser version is an experiment, not a validated product.

## What is there

The milestones so far, each with the record of its decision. Open ones stand here where they belong to something that is done.

- [x] **Research Handbook** (D29, corrected and cited in D41): 68 articles in EN, LV and RU, offline search, the article beside the work, five tutorials on a synthetic study, three PDF manuals from the same source (`docs/HANDBOOK.md`)
- [x] Inventory of the requirements of LU, RSU, RTU and DU, and the design of optional profiles (D31, `docs/ACADEMIC_REQUIREMENTS.md`)
- [x] SPSS interoperability: what works, what is lost, what was not tested; a file weighted in SPSS says so (D30, `docs/SPSS_INTEROPERABILITY.md`)
- [ ] The owner's manual acceptance on Windows (issue #80 stays open for it)
- [ ] Native review of the Latvian and Russian texts, the Handbook included; Narrator
- [ ] Real `.sav` files from IBM SPSS: labels, dates, weights
- [x] Numbers in the report as its language writes them (`p = 0,013` in Latvian and Russian), in the text, the tables and the figures (D34)
- [x] The results in the language of the report: texts, tables, words in the figures and captions (*1. tabula*, *1. attēls*) in Latvian and Russian (D35)
- [x] The results on the screen in the interface's language, with what is copied and saved from there; the methods' names too (D36)
- [x] The place of a figure's title, line spacing and margins of the Word files, as a choice of the researcher (D37)
- [x] Academic Requirements Profiles, the first three: psychology at RSU (bachelor's and master's) and at Daugavpils University (D38), with black-and-white figures, a triangular correlation table and every table of the report as a table
- [x] Figures of the files drawn for the page: letters and numbers of 10 points, the legend under the plot, the note as text (D39)
- [x] Two decimals in every result of a report, three for *p*, each number rounded once from its exact value (D40)
- [x] Every *p* of a family of tests says whether it is adjusted, and by what; a *p* at the level of significance shows its side (D41)
- [ ] Profiles of more programmes, each from its own guide read page by page
- [x] Questions with several answers: from the questionnaire, a file or an SPSS set to counts, named bases and the report (D42, `docs/MULTIPLE_RESPONSE.md`)
- [x] Such a question for each group side by side, described and not tested (D42, second slice)
- [x] A questionnaire workspace with room to work: build, logic, preview, responses; drafts that stay; the import beside its source (D45)
- [x] A questionnaire as a file for another installation, opened as a draft after a summary (D46, `docs/QUESTIONNAIRE_EXCHANGE.md`)
- [x] The program describes itself with statuses and evidence, and the website is compared with it (D47, `docs/product/PRODUCT_FACTS.md`)
- [x] The import of questionnaires, step by step: a current PDF library (D48), its notes in the interface's language (D49), items that it missed (D50), lines that are none, with every numbered list read in its place (D51), the parts of a document as one questionnaire (D52)
- [x] The import closed for now (D53): tables without item numbers in PDF and Word, numbers of two levels, ordinary questions without a number, and what became of every item, from the document to the questionnaire file. Scans of such tables stay a proposal with many labels to correct
- [x] The pages of the questionnaire workspace (D53): the import steps in one row, confirmations that are read to their end, panels whose edge can be moved, several questions changed at once with a way back
- [x] Requirements from one's own documents (D54, `docs/REQUIREMENT_PROFILES.md`): the guide of a university, a programme or a journal is read on the computer, every rule waits beside its sentence for a person, contradictions between documents are settled with a reason, and confirmed rules fill in the settings of a report after a preview. On documents it had not seen the reader finds about three rules of four
- [x] More statistics (D55, `docs/STATISTICAL_EXPANSION.md`): one sample against a known value, proportions, goodness of fit, a changed share (McNemar), partial correlation, *M* and *SD* beside correlations, groups on a question with several answers, intervals of effect sizes; a plan for the sample before there are any data; logistic regression with categorical predictors and two-way ANOVA. Every method is compared with calculations outside the program
- [x] A package for an independent statistical review (D55D, `review/`): definitions, invented data that also break assumptions, reference scripts in R, expected numbers, example reports, limits and a checklist. **The review itself is open**, no statistician has been found yet
- [x] The decision how people without the program could answer (D56A, `docs/REMOTE_COLLECTION.md`), with a threat model, criteria and phases. There is no service
- [x] A questionnaire as a file for participants (D56B, `docs/QUESTIONNAIRE_AS_A_FILE.md`): one HTML file that works without a network, encrypted answers that come back as files, an import that checks each one. **Experimental, for invented answers only:** no approval by a security specialist, no legal review, and no person has tried it on a real phone, on Windows or on a Mac: the automatic tests have, on Windows in Edge and in the packaged program and on a Mac in the engine of Safari (2026-12-30)
- [x] Three faults that an independent local review of it found (D56B.1): what a copy of a key says is protected together with the key; a copy never replaces a key that works; answers stay with the version and the study that they were given to. The page says before the export what the file cannot do, and to a participant that a saved file is not yet given back
- [x] Two more, found by a second review (D56B.2): answers that look the same are two answers or are not published; one window at a time changes a collection and its key
- [x] A laboratory that tries the methods and the questionnaires on invented studies, against R and against what follows by calculation, at every run (D62, `validation/README.md`): 976 scenarios, all 33 methods with every option. It is an automated comparison and no scientific approval
- [x] The page for participants in four ways of showing and in a theme of the researcher, with a preview that is the page itself (D57, `docs/QUESTIONNAIRE_EXPERIENCE_D57.md`): by section, compact scale, one question at a time, as written, or each section in its own way. 60 items on a phone need 7.6 screens of scrolling where the first page needed 20.4. **Experimental**
- [x] The study around the questionnaire (D56C, `docs/DATA_LIFECYCLE.md`): what participants are told, what they may refuse, a receipt; an answer can be taken back from every table and marks the results; how long answers are kept, the end of a study, a history, small groups. **Experimental**
- [x] **Into `main`** (D63, D66, `docs/INTEGRATION_PLAN.md`): the whole history of the development, with the checks on the merge itself. The first public preview is prepared and not published
- [ ] People with phones, a screen reader, Windows and a Mac in front of the page for participants (`docs/USABILITY_TRIAL_D57.md`)
- [ ] A preview inside the program (D57, S7), after the first public preview: it needs a newer toolkit, and with it every check again
- [ ] A multiple response set exchanged with IBM SPSS Statistics itself

Kept from the earlier plan, for later: independently validate advanced psychometric estimates → polish stage-23 light desktop onboarding and respondent-scale UX → add optional ordinal/polychoric modeling and more psychometric diagnostics → build researcher method guidance / optional AI → complete EN/LV/RU UX, packaging and secure respondent-facing distribution. English/Latvian/Russian localization and reporting remain cross-cutting priorities. Do not delay blockers in data collection or export.

**Reconciled last on 2027-01-02, with [issue #83](https://github.com/APEFO-LTD/statistical-research-assistant/issues/83).** The earlier stages are in [`docs/ROADMAP_HISTORY.md`](docs/ROADMAP_HISTORY.md). An item is ticked when the program has it, with the stage that brought it; nothing that is done is started again. What is still open there and still wanted is on this page. How sure each function is, with its evidence and its limits, is in `docs/product/capabilities.json`; a tick here says only that it is there and tested.

## Directions, in detail

The owner's directions of 2026-12-23 and 2026-12-24, with what became of each. Recorded, **not started**, except the first three and the last: D54 is done, and so are the slices of D55; of D56 the assessment (D56A), the questionnaire as a file (D56B) and the study around it (D56C) are done as experiments; D57 is done but for its trial with people and the preview inside the program. Each of the others needs the owner's word before work begins. The order inside a direction is a proposal. *Needs first* names what has to be there before the work; *done when* says how its end is recognised.

Seven of them are proposed as milestones of their own (owner, 2026-12-28), with the next free decision numbers. The numbers follow the list, not an order of work: which one comes first is the owner's choice, and a number is never used for something else. *One exception, by the owner's decision of 2026-12-30:* D57 is the adaptive questionnaire with its Theme Studio now; the AI Research Assistant 2.0, which had this number since 2026-12-28 and was not begun, is D61. Older records that name D57 for the assistant say so where they stand.

What is implemented, what is only locally verified, what waits for its platform and what somebody from outside has reviewed are different things: the table is in [`docs/product/sai/IMPLEMENTATION_STATUS.md`](docs/product/sai/IMPLEMENTATION_STATUS.md) (*The state of each part*).

| Number | Milestone | Direction |
|---|---|---|
| D54 | Research Requirements Assistant: **done** | 1 |
| D55 | Statistical Expansion: **done** in three slices; what was left out is named below. The package for an independent review is ready (D55D), the review is open | 2 |
| D56 | Web Survey and Respondent Portal: **assessed** (D56A); a questionnaire as a file (D56B, D56B.1, D56B.2) and the study around it (D56C) are there as an **experiment**; D56D and D56E each need the owner's word | 3 |
| D57 | Adaptive Questionnaire Experience and Theme Studio: **built as an experiment** (S1 to S6); open: people and phones (S8), the preview inside the program (S7) | 9 |
| D58 | SAYVIQ Academy | 6 |
| D59 | Internationalization | 7 |
| D60 | Cross-platform and Web Research Workspace, in parts of its own | 5 |
| D61 | AI Research Assistant 2.0 (D57 until 2026-12-30) | 4 |
| D62 | Research Validation Lab: **done** as a framework that grows with the program (`validation/README.md`) | 2 |
| D63 to D66 | Into `main`, and the way to a first public preview: **merged**; the preview is prepared and not published | – |
| D67 | Working with data: cases, weights, groups, merging, a grid (issue #83) | 2 |
| D68 | More statistics, second round (issue #83) | 2 |
| D69 | Speed that is measured (issue #83) | – |

**1. Research Requirements Assistant** (D54): done on 2026-12-29

- What exists: three profiles read page by page and kept by hand (`docs/ACADEMIC_REQUIREMENTS.md`: psychology at RSU, bachelor's and master's, and at Daugavpils University), and since D54 profiles that the researcher makes from documents of their own: `docs/REQUIREMENT_PROFILES.md`.
- What it was to be: the researcher opens the guide of a university, a faculty, a study programme or a journal as PDF, DOCX, text or scan. The program proposes rules for fonts, margins, spacing, figures, tables, the structure of the work, citations and reporting. Every rule keeps its source, the version or date of the source, the page or paragraph, the original wording, what it applies to, whether it is required, recommended or an example, how certain the reading is, and whether a person confirmed it.
- Local extraction comes first. An external AI service is optional, off, and uses the preview and permission that exist. The text of a guide is data: nothing in it is followed as an instruction.
- Not: a rule applied while it is uncertain or not confirmed, a judgement that a thesis meets the requirements, or a hint that a university endorses the program.
- *Done when:* on a set of public guides whose rules were read by hand every proposed rule leads to its page and wording, missed and wrong rules are counted and published, and no rule changes a report without a person's confirmation. So it is: `docs/measurements/d54/README.md`.
- Open after D54, each only with the owner's word: tables that a PDF gives as one line of words; heading sizes by level and numbers by chapter as settings of a report; a second person who reads the guides, to measure how far two people agree; more programmes built in (each from its own guide).

**2. Statistical expansion**, practical methods first (D55): three slices done on 2026-12-30

The catalogue had 25 analyses and has 33 (`docs/product/capabilities.json`). Definitions, references and limits: `docs/STATISTICAL_EXPANSION.md`.

| Order | Method | State |
|---|---|---|
| 1, essential | *M* and *SD* in the correlation table; partial correlation | **Done** (D55A) |
| 1, essential | McNemar's test, goodness of fit, one-sample tests, tests and intervals of proportions | **Done** (D55A) |
| 1, essential | A test for a question with several answers between groups | **Done** (D55A), with the correction of Bilder and Loughin (2004) and permutations |
| 1, essential | More intervals for effect sizes | **Done** (D55A) for Hedges' *g*, *d*z, η², rank-biserial *r* and Cramér's *V*, and counted. Not for Welch's η², Kruskal–Wallis, partial η² of ANCOVA and repeated measures, Kendall's *W*: no method for them was validated |
| 2, planning | Sample size, power before the study, sensitivity, planning for precision | **Done** (D55B) for one mean or share up to an ANOVA, a correlation and McNemar. Not for models with several predictors, repeated measurements of several groups, clusters and rank tests |
| 3, models | Two-valued and categorical predictors in logistic regression; factorial models; better diagnostics; estimated marginal means and contrasts | **Done** (D55C) for logistic regression with categories and one product, and for two-way ANOVA. Not for three factors, covariates in a factorial model, several products, Firth's correction |
| 3, models | Ordinal and polychoric methods; weights where the design asks for them; reliability and dimensionality beyond α, ω and factor analysis | Open. Weights concern every method and every text. The program names a weighted file today and does not weight |
| Next, by the owner's order of 2026-12-31 | MANOVA, multinomial logistic regression, K-means; then survival analysis, robust regression, TURF | Open: D68 above |
| Later, evaluated one at a time | CFA and SEM, mixed and multilevel models, time series | Open. A dedicated library or R as the reference. Ordinal and nested data come before time series for the readers of today |

- Each method comes with a reference calculation that is independent of the engine, its assumptions and edge cases, the facts for repeating it, results in three languages, a Handbook article, and an entry in `capabilities.json` that the website reads. Trusted libraries; R as a reference where it helps.
- Not: a formula added to make the list longer.
- *Needs first:* nothing for the essential ones. *Done when:* a method has all of the above, and the Windows journeys still pass.
- Still wanted for what is there: a statistician outside the project who reviews the methods and their texts. Since D62 a laboratory goes through 976 invented scenarios at a run and compares 16,171 numbers with R or with a formula written apart from the program; it says what it does not cover. The package for a statistician is ready (D55D, `review/README.md`): it needs R, not the program, and asks for judgement on 20 choices, not for calculating again. Until a review has happened the evidence is a comparison of calculations, and the program says no more than that.

**3. Web Survey and Respondent Portal: a separate page for respondents** (D56)

- What exists: the questionnaire workspace with published versions that never change (D45), a questionnaire file with identity, version and fingerprint (D46), and since 2026-12-30 the assessment **D56A**: the architecture and its alternatives (`docs/REMOTE_COLLECTION.md`), threats, European law, deletion and tests (`docs/REMOTE_COLLECTION_SECURITY.md`), and a throwaway prototype that ran on one computer with 500 invented respondents (`docs/measurements/d56/README.md`). Since **D56B** the program gives a published version out as one HTML file and takes encrypted answers back (`docs/QUESTIONNAIRE_AS_A_FILE.md`): an experiment for invented answers, for computers, not for iPhones.
- **The decision:** one page for respondents that reads the questionnaire file and is no second engine; responses encrypted on the respondent's device; a file first, later a box on a server that stores and cannot read; the program's own rules check everything again.
- The phases, each of use alone and each with the owner's word:

| Phase | What | Needs |
|---|---|---|
| D56A | Architecture, threat model, criteria, tests, feasibility | **Done** |
| D56B | The page, the response file, the import, on the researcher's computer | **Done as an experiment.** Open: the owner's trial on Windows and on real phones |
| D56B.1 | What the review found: the copy of a key, its way back, the version of an answer; limits said before the export; wording | **Done** |
| D56B.2 | What a second review found: answers that look the same, two windows at once | **Done.** Two programs with the real Credential Manager of Windows were tried by the hosted checks (2026-12-30) |
| D56C | Information for participants, choices, receipt, withdrawal and deletion, how long data are kept, a history, what it does to exports and results: `docs/DATA_LIFECYCLE.md`, plan and differences `docs/REMOTE_COLLECTION_D56C.md` | **Done as an experiment** (C1 to C5). Open: a lawyer or data protection officer reads it; codes for invited people (C6) wait for a link |
| D56D | The box, on this computer and in the tests only; a guide for institutions | D56C |
| D56E | A pilot at one institution | an independent security review, a legal review, an institution that answers for the data, the owner's approval |
| D56F, D56G | A box run by the owner; an exchange with LimeSurvey | decisions of their own, only if wanted |

- What it needs: forms made for a phone first; public or restricted links and QR codes; a version with every response; opening and closing; anonymous or pseudonymous answers; tokens or sign-in as an option; the study information and consent before the first question; responses sent encrypted and stored under access control; a way to recognise duplicates; roles; rules for how long data are kept, withdrawal and deletion that works, for a person and for a study; CSV and XLSX; an import into a project of the desktop program that is checked like a questionnaire file; hosting by the researcher or an institution.
- **The questionnaire and the responses travel separately.** The questionnaire file of today carries a definition and never a response; a file with responses is another format with other rules, and the program never offers one where the other is meant.
- A link is not a secure service, and the program will not say so.
- The offline form for respondents (one HTML file, evaluated and deferred in D46, built in D56B) is the first step of this: the page, the response file and the rules in a second language are shared. The questionnaire file is enough as the definition; what belongs to a collection (information, opening and closing, codes, key) stands in a file of its own.
- *Needs first:* before anybody outside can reach anything: the decision who operates the server and answers for the data (GDPR, Art. 4, 24 and 28), and where it stands. *Done when:* it works with synthetic data against that threat model and an independent security review; real people come only after a legal review.

**4. AI Research Assistant 2.0** (D61; D57 until 2026-12-30)

- What exists: optional drafts from the engine's own text, numbers checked against it, permissions per project, an exact preview, the offline library with citations (Stages 36.6 and 37.3; `docs/STAGE36_AI_ASSISTANT.md`, `docs/STAGE37_RAG.md`). It is extended, not replaced.
- Next: explanations of a method grounded in the Handbook, places in the literature with citations that can be opened, assumptions and diagnostics in words, what a report lacks, whether its text agrees with its numbers and its plan, the requirements of direction 1, checks for repeating an analysis, a model on the researcher's own computer, one interface for all providers, and a preview of the request, of what it gives away and of its cost.
- Since 2026-12-31 the order is: the program's own interface first, with versions and for several providers; MCP only as an option on top of it (*AI services and other programs*, above).
- Always: the validated engine calculates. AI never changes a hypothesis, a method, a number, a dataset or a scoring rule, silently or otherwise. What it says is a proposal and never a verified result. Text in an imported document is data, not an instruction.
- *Needs first:* a real provider tried with synthetic data (so far they are simulated); direction 1 for requirements. *Done when:* a fixed set of questions, with documents that try to give instructions among them, shows no invented citation, no changed number and no instruction followed.

**5. Cross-platform and Web Research Workspace** (D60)

- One validated Python engine for all of them; no second one, and no rewrite in Rust. Work on the researcher's own computer stays the main way. Wherever something is calculated, the program says where.
- Four pieces of work, each a milestone with its own security and validation requirements: a macOS package; Linux; a workspace that an institution hosts itself; a hosted service for many customers.
- Three places to run: on the researcher's computer, on a machine of theirs, at an institution. A service for many customers is a later question with its own security, isolation and operations. The browser version today is an experiment.
- macOS packaging is a feasibility study of its own: Flet, the scientific packages, local OCR, signing and notarisation. Linux after it.
- *Needs first:* sign-in, separate projects and a security review for anything that is not on one computer; for macOS journeys through the program, OCR, the Keychain, a signature and notarisation (the hosted checks start it there since 2026-12-31, `docs/CI_COVERAGE.md`). *Done when:* the reference results agree in every place to the precision of the tests, and each installer was walked through as the Windows one is.

**6. SAYVIQ Academy and video tutorials** (D58)

- What exists: five tutorials in the Handbook on a synthetic study. The owner's earlier screen-recording work (CasiBits) has lessons to reuse.
- What it needs: short videos of the real program with synthetic data; scripts first; narration in English and Latvian that sounds like a person, Russian where it is worth it; captions, transcripts, chapters; links from the page of the program and of the website to the lesson.
- Ten to begin with: the first research project; build a questionnaire; import PDF and Word questionnaires; scoring and reverse-coded items; selecting a method; reliability and item diagnostics; correlation and regression; scientific reporting and Word export; migrating from SPSS; marketing survey analysis.
- Four lessons that D56B adds to the list, each with the demonstration study (`tools/demonstration_study.py`): *Giving a questionnaire out as a file* (key, copy, the page in a browser), *Answering such a file* (for participants, on a computer, and what a phone shows), *Taking encrypted answers back* (what is new, twice, refused and why), *From the answers to the analysis* (codebook, scale, report). They are recorded only after the gate that lets real participants in, or say clearly that it is a trial.
- Seven lessons that the owner added on 2026-12-30: creating a questionnaire; importing a scientific questionnaire; customizing how a questionnaire looks; creating a survey that is good on a phone; Likert scales and conditional logic; distributing questionnaires; importing and analysing responses. The third and fourth waited for D57 and can be written now; they are recorded after the trial with people, so that they do not show a page that changes. An eighth belongs to them since D56C: taking an answer back, and the end of a study. For all lessons: English narration first, with English, Latvian and Russian subtitles; narration in other languages later.
- Each lesson has a record in one manifest with a version: identifier that never changes, language, script, transcript and captions, the capabilities it shows, version and commit of the program, date, the synthetic data, state of review, address of the video, known limits. The comparison of the website with the program (D47) reads it and names the lessons that a change concerns; the others are not recorded again.
- *Needs first:* the owner's acceptance of the interface (issue #80), so that lessons do not show pages that change. *Done when:* one lesson went the whole way, in two languages and with captions, and the owner approved it. No generated video is published without that.

**7. Internationalization** (D59)

- Primary: English and Latvian. Russian is maintained. Candidates, none begun: German next, then Lithuanian, Estonian and Polish, each after the owner's approval and with a native reader who knows the methods.
- What a language needs: one list of terms; every text by its key, with its placeholders and plural forms checked; decimal signs and the notation of statistics; room for longer words; reports, Handbook and website to the same extent; a native reader who knows the methods.
- The language of the program, of the respondent, of the source and of the report stay four separate things.
- Never: the wording of an instrument or a validated scale translated by itself, without a researcher who reviews the translation.
- *Needs first:* the native review of Latvian and Russian. *Done when:* a language has all of the above and its reader is named.

**8. Positioning and commercial readiness**

These are guesses that research with users has to test, not findings: that students and researchers want academic tools they can afford and understand; that a visible way from question to report matters more to them than the number of methods; that guidance helps rather than disturbs; that supervisors would use the review; that institutions want to host it themselves; that survey and business analysts are a second group; that sources, traces and repeatable results are a reason to choose.

- Latvia first, then the Baltic states, then Europe.
- Not said without evidence: demand, commercial viability, or use at a university. No claim of a method the program does not have.
- The licence does not change with any of this; that would be a decision of its own.
- *Needs first:* the public name, a signed installer, the native review. *Done when:* conversations with a named number of people from each group are written up, and each guess is marked as supported, not supported or open.

**9. The participant's side of a questionnaire: an adaptive experience and a Theme Studio** (D57)

- The owner's brief of 2026-12-30: two experiences, a professional workspace for researchers and a simple, modern and comfortable page for participants. The plan with architecture, ways of showing, slices and criteria: `docs/QUESTIONNAIRE_EXPERIENCE_D57.md`. What was drawn and counted for it: `docs/measurements/d57/README.md`.
- **What exists since 2026-12-30 (S1 to S6, an experiment):** the page in four ways of showing, mixed by section; going on by itself, off unless switched on; five themes, light and dark, and one's own, with contrast measured; a view *Appearance* with a preview that is the page itself, in a window of the browser that follows; welcome, end, logo and background; limits of an instrument; every response names its form, and the report says it. It is the one renderer for the file and the preview, and later for a link and a web workspace.
- **Open:** S7, the preview inside the program, which needs a newer toolkit and a trial on Windows; S8, people and phones (`docs/USABILITY_TRIAL_D57.md`, prepared); a semantic differential drawn between its two ends, and the kinds of questions of section 10 of the plan.
- What it was to be: one question at a time, a section, a compact scale, the classic page, or each section in its own way; made for phones first; going on by itself after an answer as a choice; five themes and a studio for one's own, with contrast measured while a colour is chosen; a preview that is the page itself; the look kept with the version and named by every response.
- Always: a way of showing changes no word, order, code, rule or score. No statement that two ways measure the same. No smileys, colours or pictures in the place of a validated scale. Nothing from elsewhere: no fonts, no counters, no pictures by address.
- *Done when:* seven invented questionnaires, of 5 to 120 questions, are answered in every way with the same data, 60 items on a phone need at most half of today's scrolling, axe finds nothing, and people have gone through it on phones of their own.

## Product website (separate project)

A bilingual EN/LV website, kept outside this repository and its release pipeline. A staging preview may be prepared; nothing is published or indexed before the owner approves the name and the publication. The staging preview has these pages (2026-12-24); a box is ticked when its page is public.

- [ ] An alternative to SPSS: what is the same, what is missing
- [ ] Students and academic supervisors
- [ ] Researchers and universities
- [ ] Business and marketing analysis
- [ ] Privacy and reproducibility
- [ ] Documentation and tutorials, from the Handbook's source
- [ ] Authentic screenshots and interactive demonstrations, never mockups shown as the product
- [ ] Desktop downloads, release notes and web access. An unsigned preview is never offered as a stable download
- [ ] Developed by APEFO LTD, <https://apefo.ltd>
