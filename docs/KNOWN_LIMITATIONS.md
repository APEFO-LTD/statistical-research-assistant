# Known limitations

What SAYVIQ cannot do, does only in part, or has not been tried with. The lists below are written from the register of the program ([`product/capabilities.json`](product/capabilities.json)), so they change together with it. What comes next is in the [roadmap](../ROADMAP.md).

**The short version:** a development preview for one person at one Windows computer. No public release, no signature, no online survey, no weights, no approval by anybody outside the project. What concerns participants is for trying out with invented answers only. Projects and backups are not encrypted.

<!-- limits: python tools/product_facts.py --readme -->
## What nobody has done yet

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

## Experimental: works in tests; how it does in real use is not known

- **A questionnaire as a file for participants, with encrypted answers that come back as files.** For trying out with invented answers only: no independent security specialist has approved it and no legal review has taken place, and every page for participants says that it is a trial. The researcher passes the file on; nothing is online, and a saved file is not yet given back. It is made for a browser on a computer: automatic tests have filled it in with Edge on Windows and with the engines of Chrome, Firefox and Safari, and no person has tried Safari itself or a phone; a phone often shows only a preview in which nothing can be answered. It cannot tell who answered or how often, and the size of a file can show that somebody wrote much.
- **Information for participants, choices they may refuse, and a receipt.** The program asks for the fields and writes no sentence of them. No lawyer has read its hints, and what a study has to say is a question for the institution. A receipt holds a code and no answers.
- **Taking an answer back from every table, the time of keeping, the end of a study and a history.** Results that used an answer stay and are marked. Files that were exported or sent, backups and copies of the system are named and cannot be reached. The program reminds and deletes nothing by itself. The history helps to remember and proves nothing. It makes no study lawful and no data anonymous.
- **Questions that ask for what names a person, and small groups, are pointed out.** Only known words in English, Latvian and Russian are found. Small groups are counted for the questions that the researcher chooses. Neither makes data anonymous.
- **Four ways to show a questionnaire to participants: by section, as a compact scale, one question at a time, or as it was written.** Chosen by the researcher, also for each section; it changes no word, order, code or rule. Going on by itself after a tap is off unless it is switched on. Tried in the engines of Chromium, Firefox and Safari that were told to be phones and computers; no person and no real phone took part. That a questionnaire measures the same in two ways is not known, and the program does not say it.
- **Theme Studio: the look of a questionnaire for participants, with five themes and one's own.** Colours, letters, spaces, a logo and a background picture; no style sheets, no scripts and no fonts from elsewhere. Contrast is measured, which is not the same as being accessible to everybody. The preview is the page itself in a window of the browser, not inside the program. A theme cannot hide what participants have to be told.
- **Optional AI assistant with the researcher's own key.** Off until a key is connected. Tested against simulated providers only. It never calculates.

## There only in part

- **Responses entered on this computer.** No public link and no online survey.
- **Questionnaires read from PDF and Word, scans by local OCR.** Layouts differ. The researcher compares every item with the source and confirms version, codes and rights. A scan of a table without item numbers needs many corrections.
- **Effect sizes with intervals.** Eta squared of Welch's ANOVA, the rank-based effect of Kruskal–Wallis, partial eta squared of ANCOVA and of repeated measurements and Kendall's W have no interval; the result says so.
- **Report in English, Latvian or Russian.** The Latvian and Russian texts were not reviewed by native speakers. A sentence without a translation stays in English and is counted.
- **Settings from the published requirements of a programme.** Psychology at two Latvian universities, from public documents. No university has endorsed it.
- **Rules read from the researcher's own documents, each beside its sentence.** PDF, Word, plain text, and scans by local OCR, in English, Latvian and Russian. On guides it had not seen it found about three rules of four, and in public guides about one proposal of seven was wrong. The researcher checks each of them and writes the missing ones by hand.
- **R code for a result.** For Pearson's correlation, Welch's t test, one-way and Welch's ANOVA, linear regression, the one-sample tests, proportions, goodness of fit, McNemar's test, partial correlation, logistic regression with categories and two-way ANOVA.
- **A laboratory that tries the methods and the questionnaires on invented studies at every run.** 976 scenarios: 668 calculations and 308 refusals that were expected. 16,171 numbers are compared with R or with formulas written apart from the program. An automated comparison by the developer, and no scientific approval: the review by an independent statistician is open. What it does not cover is listed in its report.
- **Interface in three languages, results included.** Native speakers have not reviewed the Latvian and Russian texts. The tools under Data → Prepare and the results of the classic interface are in English only.
- **Keyboard, visible focus and names for screen readers.** No complete walk with the keyboard alone or with a screen reader was made.
- **Windows program with an installer.** 64-bit Windows 10 or newer. Installers are unsigned previews for testing within the project; there is no public stable version.

## Limits of what works

- **The plan compared with what was done.** The checks never block a result and never decide a hypothesis. Most tests are two-sided at .05; when the plan has another level or a direction, a check says so and the calculation stays as it is.
- **Sample size, power, sensitivity and precision before a study.** One mean, two means, paired means, one-way ANOVA, a correlation, one, two and paired proportions. Not for models, ranks, clusters, repeated measurements of several groups or equivalence. It proposes no effect and calculates no power after a study.
- **Questionnaire workspace: build, logic, preview and responses.** Up to 200 questions. A rule looks at the answer to one earlier question. The last step can be taken back, not the ones before it.
- **Drafts saved while they are written, published versions that never change.** A draft is not part of a project's backup; a questionnaire file carries it.
- **A questionnaire as a file, for another installation.** The definition without responses. The program cannot check a licence. The fingerprint shows changes, not the author.
- **Questions with several answers, counted as one question, also for each group.** Groups are compared answer by answer and as a whole question; each person belongs to one group.
- **SPSS data files (.sav, .zsav) with labels, missing codes and levels.** Checked with pyreadstat and GNU PSPP. No file saved by IBM SPSS Statistics itself was tried. Weights are recognised and not used.
- **Measurement levels that the researcher confirms.** The proposal is made from the values. A code for groups such as 0, 1, 2 can be proposed as ordered, so read every proposal before you confirm it.
- **Missing codes, recoding, reversed items and scale scores as new columns.** The tools under Data → Prepare are in English only, and their score of a scale begins with a minimum of 3 answered items. The register of scales has no such default.
- **Method by question, design and confirmed levels.** No normality test changes the method.
- **One variable with many, or groups on many outcomes, with a named correction.** Up to 40 variables or outcomes.
- **Word report with texts, tables, figures and provenance.** Not compared with the desktop version of Word.
- **Contradictions between requirement documents side by side, settled with a reason.** The program names no winner. It can only compare rules that it has found or that were written by hand.
- **Requirement profiles of one's own that fill in the settings of a report after a preview.** Typeface, size, spacing, alignment, first line, margins, page number, decimals, decimal sign, place of a figure's title and colours of figures. A profile is no proof that a work meets the requirements, and no institution has reviewed it.
- **A requirement profile as a file for a colleague.** Without the documents. What the sender confirmed is a proposal for the receiver.
- **Provenance of every result.** It shows what was done; it does not prove who did it. Somebody who edits the file of a project outside the program can change it. Notes of a review are overwritten without a history.
- **Research Handbook in the program and as a PDF manual.** A methodologist has not reviewed the text. The Latvian and Russian texts are drafts.
- **Guided, Standard and Expert presentation.** A level never changes a number or skips a confirmation.

## Limits of single analyses

- **McDonald’s ω + item analysis.** 3 to 12 items of one scale.
- **Scale quality: α, ω and item diagnostics.** 3 to 40 items; ω only for scales of 3 to 12. For more than 40 items there is Cronbach’s α alone.
- **Exploratory factor / component analysis.** 3 to 12 items. Exploratory: there is no confirmatory factor analysis.
- **One sample against a known value (t / Wilcoxon / sign test).** A reference value that comes from the same data makes the test meaningless; the program asks where it comes from.
- **Distribution against an expected one (chi-square goodness of fit).** The expected distribution is stated by the researcher; one estimated from the same data is not supported.
- **Change of a share in the same people (McNemar).** Two categories only.
- **Partial correlation.** Straight relations with the control variables; people with every value only.
- **Binary logistic regression.** Quantitative predictors and an outcome coded 0/1; categories have a method of their own.
- **Logistic regression with categorical predictors.** One product of two predictors. It stops when predictors split the outcomes completely and warns when they almost do; there is no penalized model.
- **Two grouping variables (two-way ANOVA).** Two grouping variables with 2 to 6 categories and different people in every combination. No covariate and no repeated measurements.
- **Mediation (structure of PROCESS Model 4).** The structure of PROCESS Model 4; not compared with the macro's own output.
- **Moderation (structure of PROCESS Model 1).** The structure of PROCESS Model 1; not compared with the macro's own output.
- **Conditional process (structure of PROCESS Model 7 or 14).** The structure of PROCESS Models 7 and 14; not compared with the macro's own output.

## Planned, and not there

- Online survey. An architecture and a threat model on paper (D56A). There is no service, and none starts before a security review, a legal review and the owner's approval. A questionnaire as a file is something else (questionnaire.offline_form).
- The page for participants tried by people, on phones and with screen readers. The materials for the trial are ready; nobody has taken part yet.
- A preview of the page for participants inside the program. Today the live preview opens in the browser of the same computer.
- Selecting cases and weighting. No filter for rows and no weighted analysis.
- Analyses of subgroups and split files. A single analysis can compare groups; a whole set of analyses cannot be repeated for each group.
- Merging, joining and appending datasets. Tables have to be put together before they are opened.
- A data grid for large tables, with reversible edits. The program shows a preview of the data and changes them only through new columns.
- Multivariate analysis of variance (MANOVA).
- Multinomial logistic regression. Logistic regression takes an outcome with two values.
- K-means clustering.
- Kaplan–Meier analysis and Cox regression.
- Theil–Sen and Deming regression.
- TURF analysis.
- Bayesian models, structural equations, mixed models, time series. Nothing of it is there. Recorded as later work without a date.
- A versioned interface for AI services and other programs, with MCP as an option. The assistant of today writes drafts inside the program and is asked by a person.
- Version in the browser.
- Program for macOS. It starts from source on a Mac with Apple silicon, which a check shows. There is no package, and nobody has worked with it there.
- Program for Linux. The tests of the program run on Linux, without its window. There is no package.
- Narrated video tutorials. The Handbook has five written tutorials.
<!-- limits: end -->

## Where the limits of a subject are explained

| Subject | Document |
|---|---|
| Methods, their definitions and what was left out | [`STATISTICAL_EXPANSION.md`](STATISTICAL_EXPANSION.md), [`STAGE37_METHODS.md`](STAGE37_METHODS.md) |
| What the comparison of the numbers covers and what it does not | [`../validation/README.md`](../validation/README.md), [`../validation/COVERAGE.md`](../validation/COVERAGE.md) |
| SPSS files | [`SPSS_INTEROPERABILITY.md`](SPSS_INTEROPERABILITY.md) |
| Import of questionnaires | [`SCIENTIFIC_IMPORTER.md`](SCIENTIFIC_IMPORTER.md), [`VISUAL_OCR_IMPORT.md`](VISUAL_OCR_IMPORT.md) |
| A questionnaire as a file for participants | [`QUESTIONNAIRE_AS_A_FILE.md`](QUESTIONNAIRE_AS_A_FILE.md), [`DATA_LIFECYCLE.md`](DATA_LIFECYCLE.md), [`REMOTE_COLLECTION_SECURITY.md`](REMOTE_COLLECTION_SECURITY.md) |
| Requirements read from a guide | [`REQUIREMENT_PROFILES.md`](REQUIREMENT_PROFILES.md) |
| Which system each automatic check uses, and what none of them covers | [`CI_COVERAGE.md`](CI_COVERAGE.md) |
