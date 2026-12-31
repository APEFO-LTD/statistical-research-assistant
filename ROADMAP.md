# Roadmap — Statistical Research Assistant

## Project goal

A **local-first, reproducible statistical research workspace**: from hypothesis to evidence, for students, supervisors, researchers, universities, marketing professionals and business analysts. It covers the whole of a study: question, hypotheses, questionnaire, data, analysis, interpretation, report. It began with psychology and marketing questionnaires and keeps their depth, but it is not a psychology program. It is **not a promise to reproduce all IBM SPSS procedures**.

### Product direction (owner, 2026-12-22)

- **Core positioning:** *From hypothesis to evidence.*
- **Markets:** Latvia first, then the Baltic countries, then the wider European market. English, Latvian and Russian; the Latvian and Russian texts need a native review before a public release.
- **What sets the product apart:** the complete research lifecycle, with particular emphasis on research integrity, hypothesis traceability, reproducibility, questionnaire workflows and supervisor review.
- **Name.** *SAYVIQ* is the working public-facing brand (owner, 2026-12-23), and the application shows it (D44). Identifiers, folders, the installer's own name and the project format stay as they are, and their migration is a separate piece of work. *SAI* is the former codename and stays in documents and code. No check of the name as a trademark, company name or domain is recorded.
- **Separate from Ynvar.** The product shares no name, brand, account or data with it.

### Architecture (owner, 2026-12-22; D32)

- **No rewrite in Rust at this stage.** The validated Python statistical engine stays.
- **Rust only for a measured bottleneck**, as a small extension beside the Python code, when all of this holds: a user waits for it on a realistic dataset, a vectorised NumPy or SciPy version is not enough, and the results equal those of the present engine in its tests on Linux and Windows. The thresholds are gate 2 of `docs/product/sai/architecture_and_multidisciplinary_strategy.md`. Nothing measured so far meets them: the slow places of Phase 6 were solved in Python.
- **Unchanged:** one code base for the desktop and the browser, work on the researcher's own computer, project format 6 and the projects made so far. The browser version is an experiment, not a validated product.

### Milestones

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
- [ ] **Into `main`, and to a first public preview** (D63, `docs/INTEGRATION_PLAN.md`): planned, prepared and rehearsed, not done. It needs the independent reviewer's review, the owner's word on issue #80 and the scenarios, a key for updates, a version and the word to publish
- [ ] People with phones, a screen reader, Windows and a Mac in front of the page for participants (`docs/USABILITY_TRIAL_D57.md`)
- [ ] A preview inside the program (D57, S7), after the first public preview: it needs a newer toolkit, and with it every check again
- [ ] A multiple response set exchanged with IBM SPSS Statistics itself

Kept from the earlier plan, for later: independently validate advanced psychometric estimates → polish stage-23 light desktop onboarding and respondent-scale UX → add optional ordinal/polychoric modeling and more psychometric diagnostics → build researcher method guidance / optional AI → complete EN/LV/RU UX, packaging and secure respondent-facing distribution. English/Latvian/Russian localization and reporting remain cross-cutting priorities. Do not delay blockers in data collection or export.

**Reconciled on 2026-12-23, and again on 2026-12-28 (D53), 2026-12-29 (D54) and 2026-12-30 (D55, D56A, D56B, D56B.1, D56B.2, D56C, D57, D62).** The stages below are the history of the work. An item is ticked when the program has it, with the stage that brought it; nothing that is done is started again. What is still open there and still wanted is in *Milestones* above and in the next section. How sure each function is, with its evidence and its limits, is in `docs/product/capabilities.json`; a tick here says only that it is there and tested.

### Future directions (owner, 2026-12-23 and 2026-12-24)

Recorded, **not started**, except the first three and the last: D54 is done, and so are the slices of D55; of D56 the assessment (D56A), the questionnaire as a file (D56B) and the study around it (D56C) are done as experiments; D57 is done but for its trial with people and the preview inside the program. Each of the others needs the owner's word before work begins. The order inside a direction is a proposal. *Needs first* names what has to be there before the work; *done when* says how its end is recognised.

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
| Later, evaluated one at a time | CFA and SEM, mixed and multilevel models, time series, survival, methods for business and marketing | Open. A dedicated library or R as the reference. Ordinal and nested data come before time series for the readers of today |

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

### Product website (separate project)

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

## Stage 33 — student-first research workspace (Issue #19)

- [x] Generated inventory of every classic screen, command, export and action (`tools/ux_inventory.py`)
- [x] Audit findings, two UX concepts (+1 rejected), beginner/expert comparison and a combined design (`docs/UX_STAGE33_SPEC.md`)
- [x] Design tokens with WCAG AA tests in light and dark themes; reusable components; EN/LV/RU text with plural rules
- [x] `analysis_runs`: UI-independent runs of all 15 classic analysis areas; parity tests against the classic callbacks
- [x] Method catalog with engine limits and confirmations; deterministic guided advisor (design + confirmed levels only)
- [x] Prototype shell and screens: Home, Data, Analyze (guided + all methods), Results, Reports, Questionnaires (list/editor/preview), Scientific import (source/review/preview)
- [x] Old → new route map with tests against the live inventory; classic interface unchanged and reachable
- [x] Journeys: XLSX → Mann–Whitney → APA/Word; PDF → scale review → responses → α/ω; preparation → EFA
- [x] Screenshot suite (light/dark, EN/LV/RU, 960–1600 px, 100/125/150 %) and Windows GUI check of the workspace
- [ ] Owner evaluation on a real Windows PC; native LV/RU review; Narrator/NVDA and keyboard-only QA
- [x] Workspace as default shell; the theme is kept (Stage 37)
- [ ] Share confirmed levels with classic screens (33-B)
- [ ] Builder parity: pages/page titles, DK/PNA, value-label editor, clone published, multi-page respondent flow, response table, matrix grid, regions, OCR batch inside the import workspace (33-C)
- [x] Combined Word report from several results (33-D; the *Reports* page)
- [ ] Remove classic routes after sign-off (33-F)
- [ ] Secure web respondent interface (architecture proposal only in Stage 33) — *Future directions*, 3

## Stage 32 — spatial OCR, confidence, matrices and bundled Windows OCR

- [x] Typed immutable OCR word/line/block/page models with normalized boxes, pixel dimensions, stable IDs and `None` for unavailable confidence
- [x] Parse Tesseract TSV; keep plain-text recognizers working; PDF text-layer geometry via PDFium
- [x] Conservative question ↔ region linking; zoom/page/rotation-safe overlays; click-to-focus; unlinked text never fabricates questions
- [x] Manual region adjust, split, merge, link, unlink and revert (source untouched); edits reset approvals
- [x] Raw OCR confidence categories (≥ 85 / 60–84 / < 60 / unknown) separated from a categorical structural heuristic; psychometric disclaimer
- [x] Review queue for low/unknown confidence, unlinked questions, structural flags and unresolved matrix cells
- [x] `MatrixProposal` from DOCX tables, PDF geometry and OCR boxes: merged headers, code rows, multi-line prompts, missing/ambiguous cells, page breaks, descending codes
- [x] Editable matrix grid (cells, rows, columns, reorder, accept, verify) with explicit numeric-code and reverse-key confirmation
- [x] Pinned Tesseract 5.5.4 + eng/lav/rus/osd runtime with SHA-256 lock, licences and notices; resolver order `TESSERACT_CMD` → bundled → PATH; readiness in Settings/Help
- [x] Linux CI with real Tesseract; Windows CI verifies the bundle with an isolated PATH and runs real OCR tests against it
- [x] Windows CI: `flet build windows`, in-package runtime SHA-256 check and an OCR self-test inside the packaged `StatisticalResearchAssistant.exe` (system-only PATH, `origin: bundled`) pass; ZIP published as an artifact
- [x] Synthetic regression fixtures: PSS-like/UCLA-like layouts, 0–4 and 1–4 scales, EN/LV/RU, skewed and sideways scans, multi-page and merged-header tables, missing cells
- [x] Startup (#16, #17): immediate light startup screen, background import of the analysis libraries, configured light boot screen, visible startup failures, phase-timing log in `%LOCALAPPDATA%`, per-user survey storage for packaged builds
- [x] Windows CI normal-GUI startup check: ordinary launch with a system-only PATH, screenshots every 0.5 s, fails on black window > 3 s, failed startup or missing Home screen
- [x] True/False, T/F and Yes/No answer formats (#17): shared headers, per-row labels, DOCX table columns, OCR variants, EN/RU/LV; labels as printed, no codes/keys/reverse scoring; reviewed bulk conversion for instruction-only evidence; 60-item text PDF, DOCX and scanned-PDF regressions
- [x] Shared response scales (#18): `ResponseScheme` per instrument, stable question ↔ matrix-row ↔ region links, O/S/R/N legends, spelled-out headers, printed codes, OCR-tolerant headers/cells, version separation on numbering restart, blocking banner, one review panel with separate structure / numeric / reverse confirmations, end-to-end tests through preview, publish and export
- [x] Per-item repeated multi-line option labels (coping-inventory layouts, #20) and letter-spaced PDF text layers: consensus detection of the answer block repeated after every item, standalone/inline/circled numbering joined with wrapped prompts, ONE linked scale with labels as printed and printed codes, differing blocks reported per item, missing item numbers block the draft until acknowledged, whitespace-only spacing repair from PDFium glyph geometry with text-only fallback and kept originals, Word tables, OCR row regrouping for labelled answer cells, documented scoring kept as review-only `ReviewEvidence`, wording-free local audit; synthetic 28-item text-PDF/rotated/DOCX/scan/LV/RU/missing-item regressions
- [ ] Stage 33 UI for documented scoring evidence and per-item flags; descending (`4 … 1`) or inline per-item answer blocks; OCR of very small cell labels and circled item numbers (currently entered by hand / inferred and flagged)
- [ ] Clean-machine manual test of the ZIP on Windows 10/11 (no Python/Tesseract), high-DPI and Narrator QA
- [ ] Transposed matrices (items as columns), rotated header text and filled-in answer marks
- [ ] Dedicated respondent-facing matrix/grid control and persisting region corrections with the draft
- [ ] Signed installer and legal review of the redistributed GPL/LGPL components before a public release (an unsigned preview installer is built by CI)

## Stage 31 — local OCR and visual PDF/Word questionnaire editing

- [x] Render actual PDF source pages as PNG using local PDFium, with selectable page number and bounded render dimensions
- [x] Show Word DOCX text/table structures in-app as a labeled visual reconstruction, without claiming true physical Word pagination
- [x] Keep uploaded/private source bytes in memory for preview, including scanned PDFs without selectable text
- [x] Add local Tesseract OCR for selected pages or a bounded first-20-page batch, with ENG/LAV/RUS configurations
- [x] Disable local-only OCR in browser/server mode to avoid accidentally claiming remote processing is private
- [x] Reparse OCR text with original source page provenance, reset scoring/source confirmations and flag OCR uncertainty
- [x] Edit candidate question wording, response type, options, section and requiredness before entering the existing builder
- [x] Validate edits atomically, preserve original excerpts, require separate source/scoring/draft-overwrite confirmations
- [x] Add real image-only PDF and Word page-rendering tests, simulated OCR + in-app Flet integration regressions
- [ ] Manually test actual Tesseract binaries and language packs with all six private example files on Windows
- [x] Add reliable spatial bounding boxes and OCR confidence overlays directly on page images (Stage 32)
- [x] Reconstruct multi-column/scoring matrix tables after deliberate review (Stage 32); complex conditional rules remain manual
- [x] Bundle Tesseract in the offline Windows build (Stage 32, verified in CI); signed installer and high-DPI GUI QA remain open

## Stage 30 — scientific questionnaire import and scoring review

- [x] Isolate multiple UCLA-type instrument versions inside a multi-scale PDF booklet
- [x] Parse DOCX text/tables, text-layer PDF and optional local antiword DOC
- [x] Recognize common numbered rows, Yes/No columns, frequency anchors, simple answer options, headings and source excerpts
- [x] Detect bibliography-only text on image-backed PDF pages; refuse to fabricate questionnaire items
- [x] Ask researchers to select ONE instrument/version and review original/source lines beside proposed questions
- [x] Require explicit consent to use extracted draft, with independent approvals for numeric codes and reverse-key flags
- [x] Protect existing unsaved drafts with replacement confirmation; never overwrite published forms or response records
- [x] Keep source filename/version provenance and unvalidated scientific warnings visible in drafts
- [x] Add synthetic regressions for structures modeled on PSS-10, UCLA short/multiple versions, ISMA Stress, PSQ image table and legacy DOC conditional survey
- [x] Add offline audit CLI for privately held source files, without uploading their question text or checking it into Git
- [ ] Verify all six user-provided original documents in target Windows desktop environment using private local audit and manual page-by-page checklist
- [x] Add offline OCR for scans/image-only PSQ with source-pixel review and error indicators — Stages 31 and 32
- [x] Capture complex Word/PDF rating matrices and row/column semantics robustly — Stage 32
- [ ] Add reviewed, version-specific composite scoring recipes, missingness rules, scholarly source/permissions registry and reproducible score provenance
- [x] Build full GUI preview with actual rendered document page (currently extracted text snippets only) — Stage 31

## Stage 29 — Windows/macOS-inspired desktop shell and Word/PDF questionnaire drafts

- [x] Treat WindowsX and macOS UI kits as **visual reference material**, not copied executable controls or redistributable font assets
- [x] Keep the tested Flet statistical engine; reshape the desktop shell instead of migrating to a different GUI framework mid-release
- [x] Widen the navigation rail, increase hit target height and prevent long LV/RU labels being compressed in the old narrow sidebar
- [x] Default Windows-inspired square panels/buttons/navigation; optional persisted macOS-inspired softer corners, with English default / LV-RU choice intact
- [x] Add a desktop top menu for File, Data, Analysis, Reports, Database, Settings and Help; link to actual workspaces and existing dataset/questionnaire actions
- [x] Make AI assistant state explicit: **planned / not connected**. Existing offline statistical guides and APA wizard are not an LLM assistant; never upload datasets implicitly
- [x] Import DOCX/text-layer PDF questionnaire structure into **editable, unvalidated drafts**; conservative extraction with options, no automatic numeric coding or consent assumptions
- [x] Show extracted draft summary and warnings; explicitly confirm before replacing an existing draft; preserve published survey schemas and responses
- [x] Reject scanned PDFs without text, encrypted PDFs, oversized files and ambiguous unnumbered documents; do not silently invent questions
- [x] Test PDF/DOCX extraction and top menu/appearance preferences offline
- [ ] Manually smoke-test Windows desktop at 100%/125%/150% scaling, full LV/RU labels, screenshot regression and native MacOS renderer
- [x] Implement secure local .sra project save/open, project list, backup/restore — Stages 34–36, project format 6
- [ ] A database maintenance screen (beyond current survey SQLite view)
- [x] Add scanned-document OCR with explicit local processing and review; preserve complex Word tables/rating scale matrices and branching rules where safely parsable — Stages 31 and 32; branching rules stay manual
- [x] Define opt-in AI architecture: deterministic method selection, strict calculation facts, per-project consent and an optional external provider with the researcher's own key (Stage 35–36.6; `docs/STAGE36_AI_ASSISTANT.md`)
- [ ] A configurable **local-only** model
- [x] Citations for literature the assistant mentions — from the project's own library (Stage 37.3)
- [x] Build Windows packaged .exe and installer (unsigned previews)
- [ ] Signed-release QA; assess native macOS distribution separately

## Stage 28 — end-to-end reliability and research journey

- [x] Verify response import success explicitly before reporting completion or changing workspaces
- [x] Navigate to Dataset automatically after accepted saved questionnaire answers
- [x] Keep the originating questionnaire name as metadata, never as a numeric or respondent column
- [x] Test branching marketing responses through SQLite, CSV + codebook and reimport
- [x] Test synthetic multi-item scale through reverse coding, real α/CI, PNG and editable APA Word output
- [x] Add Windows CI coverage of full questionnaire-to-report dependencies and Flet preview cases
- [x] Publish a manual Windows GUI and Word smoke-test checklist
- [ ] Perform manual high-DPI desktop, keyboard/screen-reader and Microsoft Word page-break tests
- [ ] Offer automatic questionnaire scoring recipes only after validated keys/codebooks and scale-structure checks
- [ ] Extend dynamic end-to-end tests to more study designs and statistical methods

## FilePicker and dynamic-dataset reliability fix

- [x] Open Home/Dataset file dialogs using a client-side `PickFiles` gesture instead of only a Python `on_click`
- [x] Route `on_result` to the existing validated CSV/TSV/XLSX/XLSM importer
- [x] Show import failures and cancellations clearly, and automatically navigate to Dataset on success
- [x] Provide manual full-path fallback for local desktop systems with blocked file dialogs
- [x] Accept bytes-only browser selections in a bounded temporary file (no recent-file persistence)
- [x] Add true end-to-end synthetic import tests proving changed external CSV content changes statistical results
- [ ] Manually test native dialog behavior on target Windows desktop versions and DPI configurations

## Stage 26 — guided interpretation and editable APA 7 Word reports

- [x] Add a four-step wizard for method selection, researcher assumption review, estimates and Word export
- [x] Extract effect sizes, confidence intervals, p values and sample sizes from result objects, with no estimate fabrication
- [x] Label mean difference intervals separately from effect-size intervals and display missing values explicitly
- [x] Track unchecked assumptions and warn that review is not a proof of model suitability
- [x] Create an editable APA 7-inspired .docx with native tables, figure captions, bitmap charts and bibliography
- [x] Include full original numeric report and method-specific scientific publications
- [x] Clear cached evidence on new dataset imports; add EN/LV/RU wizard navigation
- [x] Add synthetic tests for confidence-interval integrity and editable Word file round-trips
- [ ] Visually review Word rendering on Windows and test table break behavior and accessibility
- [x] Figures as SVG and PDF (Chart Studio), a formatted bibliography, reproducibility metadata (Stages 36 and 37)
- [ ] Complete model-specific JARS tables

## Stage 25 — methodological guidance, LV/RU UI and APA figures

- [x] Expand English-first LV/RU static labels across all statistical workspaces, most selection controls and questionnaire-builder editing stages
- [x] Persist language changes with no translation of numeric IDs, respondent data or previously published survey definitions
- [x] Expand localization for major analysis assumptions, response-type instructions and ethical cautions
- [x] Add collapsible multilingual methodological glossary to each of 17 workspaces, with source references and interpretive limitations
- [x] Append scientific explanations and bibliographic URLs to copyable and exported TXT analysis outputs, without changing calculated results
- [x] Offer an APA 7-inspired high-resolution PNG export template with user-specified figure number, italic title and figure note
- [x] Translate the contextual statuses and errors, the free-text narratives and the words in the charts (D35, D36; checked by the locale audit)
- [ ] The reasons Chart Studio gives for a change it cannot draw; the classic interface's results; complete LV/RU native-specialist review
- [x] Scalable vector export and automatic sequential numbering of figures and tables in a report
- [ ] Editable APA figure objects in Word
- [x] Source-backed guides with clickable primary literature for the statistics and diagnostics the program shows — the Research Handbook and its glossary (D29, D41)
- [ ] Compare formatted APA outputs with journal-specific JARS/reporting requirements; test screen-reader/keyboard-only accessibility on Windows
- [ ] Package a tested and signed Windows release (the help is in the program: the Handbook)

## Stage 24 — localized onboarding and robust survey-data imports

- [x] Default language **English** with optional **Latvian** and **Russian** navigation/onboarding selection; preserve preference locally
- [x] First batch of translated home/sidebar and workspace headings, with fallback English for technical areas
- [x] One EN/LV/RU terminology for the program, the reports and the Handbook (`handbook/terminology.json`, checked by a test)
- [ ] Its validation by native speakers
- [x] CSV/TSV delimiter selection (comma/semicolon/tab/pipe), UTF-8/UTF-16 and legacy Baltic/Cyrillic encodings
- [x] Excel XLSX/XLSM worksheet selection, header-row override and non-destructive re-import
- [x] Explicit missing token settings, conservative localized decimal conversion, preservation of leading-zero IDs and mixed text
- [x] Import diagnostics and rejection of blank/duplicate headers, malformed data rows and empty sheets; retain previous dataset on failure
- [x] Offline synthetic import tests for external survey exports and manually edited Excel workbooks
- [x] Local history of up to eight recent file paths (no automatic upload)
- [x] Saved .sra research project snapshots with analysis settings, validation, backups and portable relative paths — Stages 34–36
- [x] Explicit respondent data-start row for Qualtrics-style metadata/header records, with skipped-row diagnostics
- [x] Mapping of the columns of a question with several answers, confirmed by the researcher (D42)
- [ ] User confirmation screen for ambiguous encodings, automatic Qualtrics metadata detection
- [ ] Signed, tested Windows installer/executable with versioning, update policy and accessibility review

## 1. Implemented statistical core

- [x] CSV/XLSX import and variable/missingness overview
- [x] Descriptive summaries, categorical frequencies, histogram and bar chart
- [x] **Explore**: overall or group boxplots, individual observations, normal Q–Q plot, Shapiro–Wilk and median-centered Levene/Brown–Forsythe (added)
- [x] Cronbach's α, confidence interval and α-if-item-deleted
- [x] Pearson r, Spearman ρ, scatterplot and exploratory correlation matrix
- [x] Independent Welch t and Mann–Whitney U with effect size and graph
- [x] Paired t and Wilcoxon signed-rank with within-person change plot
- [x] Pearson χ² independence, Cramér's V, observed/expected cells and 2×2 Fisher exact option
- [x] One-way ANOVA, Welch ANOVA and Kruskal–Wallis, with effect estimates
- [x] Tukey / Tukey–Kramer, Games–Howell and Dunn with Holm-adjusted post-hoc p-values
- [x] PNG generation for every statistical chart; configurable local folder saving and copyable text through shared toolbar (added)
- [x] Automatic Python unit tests via GitHub Actions

## 2. Statistics to complete before AI — in priority order

### P0. Essential research methods
- [x] **Simple and multiple linear regression (OLS)**, model summary, B/SE/t/p, 95% CI, R², residual plots, VIF, Cook's distance, HC3 robust coefficient inference
- [x] **Friedman test** for 3–8 related ordinal measurements with Kendall’s W and Holm-adjusted paired Wilcoxon comparisons
- [x] **One-factor repeated-measures ANOVA** with Greenhouse–Geisser-adjusted inference, partial η² and Holm-adjusted paired t comparisons
- [ ] Mauchly sphericity test, multilevel/mixed-effects repeated models and optional planned contrasts
- [x] **One-factor ANCOVA / Gaussian General Linear Model** with 1–3 quantitative covariates, joint common-slope interaction check, conditional GLM, adjusted group means, Holm pair comparisons, group-fit plot and OLS diagnostics
- [ ] ANCOVA/GLM expansion: factorial designs, custom covariate references, estimated marginal mean contrasts with simultaneous intervals, robust group tests and model diagnostics for nonlinear covariate effects
- [x] **Binary logistic regression** for 0/1 outcomes, MLE, OR and Wald 95% CI, likelihood-ratio test, convergence/separation safeguards and in-sample ROC/calibration
- [ ] Logistic regression improvements: categorical factor encoding, penalized/Firth estimates for sparse samples, external validation and classification diagnostics
- [ ] More complete diagnostics: residual vs fitted plots, outliers/influence, variance inflation factors, distribution checks of **paired differences**
- [ ] Confidence intervals for important effect sizes; control of multiplicity
- [ ] Independent reference checks against SciPy, statsmodels and jamovi/JASP

### P1. Data preparation and psychometrics
- [x] Variable labels, value labels, nominal/ordinal/quantitative metadata and manual designation of ID/group/scale — Stages 33 and 37
- [x] Non-destructive explicit missing codes, recoding, reverse-scored items, sum/mean scale variables with minimum-completeness rules
- [x] Safe working-copy preparation; new columns only, protected source file and new CSV + JSON transformation log
- [ ] Reuse or import existing transformation recipes and manually audit all steps before reuse
- [x] Import SPSS `.sav` (optional `pyreadstat`) without remote uploads — Stages 36 and 37; export too
- [ ] McNemar for paired binary classifications; chi-square goodness-of-fit for one categorical variable — *Future directions*, 2
- [ ] Partial correlations — *Future directions*, 2
- [x] **One-factor standardized McDonald's ω**, ML Pearson factor loadings, uniqueness, corrected item-rest r, item mean/SD/missingness, PNG and cautious APA report
- [x] Optional 95% case-resampling percentile bootstrap CI for one-factor omega, deterministic seed and inadequate-fit rejection; Pearson/Spearman item-rest diagnostics
- [ ] Omega extensions: BCa/model-based intervals, polychoric/ordinal reliability, multi-factor ω total/hierarchical and formal fit assessment
- [x] **Exploratory PCA and principal-axis EFA**, loading matrices, PCA explained variance, scree plot, KMO overall/item, Bartlett χ², fixed-seed PCA parallel analysis, optional varimax rotation
- [x] Oblique EFA oblimin rotation with factor correlation (Phi), pattern/structure matrix distinction and cross-loading warnings
- [ ] EFA extensions: polychoric correlations, oblique rotation variants, factor scores, alternative extraction criteria and stronger dimensionality validation
- [ ] Sensitivity/sample-size and power interpretation, confidence intervals and multiple-testing policy

### Immediate priority: questionnaire usability before expanding forms

- [x] **P0 - Split the crowded Questionnaire screen** into focused **Build**, **Preview**, **Fill survey**, **Responses / Export** views
- [x] **P0 - Visual form editor**: editable list and question properties side by side; dedicated live-logic Preview tab
- [x] Optional original source or respondent's view beside the editor, and a review of narrow windows (D45: in pictures up to 175% scaling, not on a Windows desktop)
- [x] **P0 - Reduce visual clutter**: consistent field widths, compact panels, constrained content width and separate workflows
- [ ] Verify final survey spacing, keyboard focus and accessibility manually on Windows
- [x] **P0 - Basic editing**: reorder, duplicate, remove and edit draft questions; preview without storing responses; clone published survey to a new draft
- [x] Several questions at once: one answer scale, reverse-keyed or not, another page, copies, deletion, each with a way back (D53)
- [ ] Open after D53: the codes of one scale edited in one place for all questions that share it; a library of the researcher's own scales for all questionnaires; more than one step back; several questions dragged together
- [x] **P0 - Response usability**: submission confirmation, response count, first-ten-rows table, direct Dataset loading and CSV + JSON codebook export
- [x] Keep the statistical/data-processing engine independent of Flet so a future dedicated browser-based respondent interface remains feasible — `analysis_runs`, Stage 33

**Priority decision:** test the rebuilt editor manually on Windows, fix confirmed UI blockers, then resume **McDonald's ω, item-level reliability checks and EFA/PCA**. Keep public survey hosting, clinical triage and complex logic outside this phase.

### Stage 23: desktop first-run experience and respondent-friendly choices

- [x] Light Material 3 theme, readable Segoe UI font, centered resizable Windows desktop launch (1200 × 720 default)
- [x] New beginner Home screen with direct paths to import research data, design a questionnaire or explore a fictional sample
- [x] Group statistical tools into expandable menu sections; narrow windows get a compact navigation dropdown
- [x] Hide the many sample datasets behind an expandable list; keep current dataset and analysis output visible in their workspaces
- [x] Likert and custom numeric scales rendered as single-choice radio cards, including DK/PNA, with no preselected answer
- [x] Clear numbered builder steps and a respondent page-progress bar; reuse existing required and conditional validation
- [ ] Test visual rendering, screen-reader semantics, keyboard focus, long text wrapping, and desktop window sizing manually on Windows
- [ ] Package a signed Windows executable/installer and establish reproducible release builds
- [x] Fully localize the interface and scale labels in EN/LV/RU with language selection (Stages 33–37; native review open)

### Questionnaire editor: deferred usability improvements

- [x] **Drag and drop for individual questions** using Flet ReorderableListView, with safe dependency checks and Move up/down keyboard fallback
- [x] Drag-and-drop rearrangement of **whole sections within a page** with fallback move controls and dependency checks
- [x] Cross-page section moves with controlled reassignment of page metadata: the questions of a section are chosen by its name and moved to another page together (D53)
- [x] **Value-label mappings for Likert 1–5 and 1–7**: complete editable Unicode labels and preset wording, while storing **stable numeric scores** in the dataset; old endpoint-only surveys remain compatible
- [x] Custom integer-coded ordinal rating / semantic differential scales (2–11 scores) with labeled endpoints, including negative and nonconsecutive codes
- [ ] Localized per-language label dictionaries and in-form language switching
- [x] Support custom numeric-coded ordinal scales, semantic differential labels and explicit `DK` / `PNA` codes retained in SQLite; numeric CSV score is null with a separate missing-reason column
- [ ] Consider richer visual semantic differential response controls and scoring-rule validation for unequal categories
- [x] Keep response labels, raw codes, ordinal metadata and reverse-key flags in the codebook; require the researcher to confirm reverse scoring before creating transformed columns (Stage 37)
- [x] Responsive Build editor columns (stack on narrower windows), label wrapping and compact cards; dedicated previews show full labels
- [ ] Manual Windows/mobile-sized UX audit, focus order, accessible contrast and assistive technology checks
- [ ] Usability test builder on Windows with several participants creating/previewing a real **licensed** questionnaire (no actual sensitive participant data during development)

### Questionnaire import from a photo or document

Done in Stages 30–32 without AI, for PDF, Word and scans in a PDF, with local OCR and a review of every question beside its source. Open: a photo file, and the tests on clean scans and phone photos named below.

- [ ] Accept an **image/photo, scanned PDF or digital PDF**; prefer extracting text directly from digital PDFs and use OCR/vision on scanned pages
- [x] Detect question blocks, item wording, numbering, Likert anchors, choices, required fields and possible reversed-key markers, then generate a **draft survey schema (JSON)** rather than publishing a form automatically
- [x] Open a **side-by-side source image/PDF and editable questionnaire draft** with uncertain items highlighted; researcher must review and approve each question, coding and skip rule
- [ ] Check for omitted/duplicated questions, broken page order, wrong answer scales, ambiguous instructions and inconsistent key names before finalizing. Missing numbers, lines without a number, rows with other answers, two versions of one form, and the first and the last item are pointed out (D50–D53); ambiguous instructions are not
- [x] Local OCR is the only pathway for scans (Stage 32), and a document goes to no cloud service. Any AI service for documents would need explicit consent and a clear disclosure of what is uploaded
- [x] Respect permissions and copyright/licensing of published psychological instruments; a photograph does **not** establish the right to reproduce or deploy a questionnaire (the import asks for the right of use before a draft is made)
- [ ] Test with clean scans, skewed phone photos, multilingual EN/LV/RU forms, tables, multi-page instruments and deliberately ambiguous layouts
- [x] Do not infer scale validity, reliability or scoring/reverse coding from an image alone. Require the official scoring manual or researcher confirmation.

### Local questionnaire collection

- [x] **Local questionnaire builder**: Likert 1–5/1–7, single/multiple choice, Yes/No, numeric, short/long text, date and required consent
- [x] Immutable survey definitions; transactional local SQLite responses in Git-ignored `data/surveys/`
- [x] Load response dataframe directly into the existing analysis tools and optionally export a CSV
- [ ] Research-ready consent information, configurable study information, retention and withdrawal policies, permissions and encryption at rest
- [ ] Separate respondent-facing design optimized for phones, navigation, accessible scales and multilingual survey text
- [ ] **Self-hosted web distribution** (NOT IMPLEMENTED): dedicated HTTPS server, privacy/legal review, per-survey access links, authentication for researchers, anti-abuse controls, backups and secure deployment
- [x] Named sections, one-condition-per-question branching with earlier valid choice/numeric fields, cascading hidden-as-null logic, metadata-only reverse-key marks and scale IDs
- [x] Preview without saving answers, published-form cloning into a draft and machine-readable JSON codebook
- [x] Numbered pages with shared titles, topic headings, respondent navigation and per-page required-answer checks; no responses stored in Preview
- [ ] Full AND/OR logic, randomization/balancing, response timers and advanced validation
- [ ] Real study version history, controlled edit/delete and a complete data dictionary beyond current Likert/custom ordinal labels. Versions of a questionnaire have numbers and belong together since D45; comparing two of them, and deleting one, are open
- [ ] Data entry editing and controlled withdrawal/deletion for participants, plus explicit deletion of a study
- [ ] Optional HR recruitment mode with CV attachments **only after** secure access, consent, retention and deletion controls; exclude file uploads from default research surveys

### P2. Advanced / only if research needs it
- [ ] MANOVA, repeated-measures mixed models and generalized linear models
- [x] Mediation/moderation with appropriately interpreted uncertainty (Stage 37: the structure of PROCESS Models 1, 4, 7 and 14)
- [ ] Clustering, discriminant analysis and advanced dimensionality reduction
- [ ] Time series, survival analysis, classification and other domain-specific methods
- [ ] Structural equation modeling / confirmatory factor analysis (may be better delegated to dedicated packages)

**Scope checkpoint:** P0 + selected P1 establishes a credible master's-level analysis assistant for many designs. P2 is not a requirement for a useful first release.

## 3. Graphs and output

- [x] Histograms, bar charts, scatterplots, correlations heatmap, grouped boxplots, paired change, contingency figures, reliability figure
- [x] Dedicated **Explore** boxplots and Q–Q plots with Shapiro/Levene results
- [x] Copy APA report text; save report TXT and PNG through a native *Save as* dialog (desktop)
- [x] Per-analysis output cache in memory; no upload; explicit output location
- [x] APA-style **editable** tables in Word with headings, numbered tables/figures and sources (Stages 36 and 37, D34–D40)
- [x] Export full analysis workbooks as Excel and CSV including metadata, decisions and reproducible method settings (Stage 37)
- [x] Combined report containing several selected analyses, not only one active panel (Stage 34)
- [x] High-resolution SVG/PDF vector chart option and configurable graphical style (Chart Studio, Stage 36.4)
- [x] Store reproducible analysis history, seeds, library versions and input file hashes (Stages 34–37)
- [ ] Audit/verify export on Windows and ensure report text can be selected/copied accessibly

## 4. Research method advisor, then AI

- [x] Deterministic method advisor: research question, variables, measurement scales, independent/paired design, outcomes (Stage 33). N and missing data are shown and never choose the method (D41)
- [x] Explain assumptions, alternatives, effect sizes and appropriate caution (Stages 25, 33 and the Handbook)
- [x] **Optional AI** after calculation: interpret a strictly structured summary; never fabricate p-values, results or references (Stage 36.6: the engine's text only, numbers not in it flagged as unverified)
- [x] User approval before sharing any research data with external AI (Stage 36.6: an exact preview and one click per request, per-project permissions, data rows only after an anonymity statement); nothing is sent until a provider is connected
- [x] Track the exact analysis, assumptions and code version backing every explanation (Stage 36.6)

## 5. Languages and product interface

- [x] Sidebar split into datasets, descriptives, reliability, associations and group comparisons
- [x] Reusable copy/save buttons accessible above results; main outcome and figures prioritized; lengthy cautions collapsible
- [x] Separate **result table / data preview / variable dictionary** from the analysis setup (Stage 33, D14)
- [ ] Sortable/exportable post-hoc and descriptive tables, improved compactness and keyboard navigation
- [x] EN / LV / RU localization using translation keys for menus, errors, notes, reports and accessibility strings (Stages 33–37)
- [x] English default; Latvian and Russian selectable in Settings
- [x] Fix questionnaire editor layout and navigation (Stage 33)

### GUI platform decision

**Stay with Flet for now.** The statistical functions live in independent Python files and can be reused in a future PySide6 (Qt) desktop client. Rebuilding every current workspace immediately would take time away from statistics, testing and reports. Review migration **after P0**, if scientific data editing, very large tables, menus, drag-and-drop or accessibility still cannot be implemented satisfactorily.

Alternatives to evaluate later:
- **PySide6 / Qt**: richer native desktop tables, dialogs and docking, more frontend code.
- **NiceGUI / Streamlit**: fast web-style applications but local server/browser distribution and privacy/deployment trade-offs.
- Flet: keep the current tested desktop workflow, improve its reusable UI components.

## 6. Testing, privacy and release

- [x] Offline core tests and GitHub Actions check on pushes
- [ ] Validate exported copy/TXT/PNG and Windows save dialogs manually
- [ ] Cross-check named datasets and extreme cases against trusted scientific tools
- [ ] Confirm that repeated, nested and missing-data structures are not silently misclassified
- [x] Package an offline Windows executable (unsigned ZIP from CI with bundled OCR, verified by the packaged self-test; clean-machine and signed-installer work tracked under Stage 32)
- [ ] Clear privacy and limitation documentation; never put participant data in public GitHub

## Limitations

Boxplots and Shapiro/Levene diagnostics are exploratory, not an automatic decision tree. Shapiro p > .05 does not prove normality; for ANOVA, residuals rather than raw scores matter, and for paired t-tests it is the **differences** that matter. APA-style format is a reporting aid, not an APA 7 certification or a proof of valid study design. Figures are numbered as manuscript placeholders. Many advanced SPSS methods remain outside the first-release scope.
