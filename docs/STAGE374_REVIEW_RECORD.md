# The review of November 2026, and what became of it

On 2026-11-13 the program of that day (commit `2f9af71`) was read by an AI model with read-only access. It had the code, pictures of two runs on Windows and invented data; no private document, and no conclusions of the developer. **It was not a person, and it is no independent validation.** Its report, a brief about licences and the notes of a pause made up pull request [#72](https://github.com/APEFO-LTD/statistical-research-assistant/pull/72), which was never merged.

This page keeps what is still of use: every finding with its present state (2027-01-02), and where the records of the pause were worked off. The documents themselves stay on the branch `claude/stage37-review`: the brief in `078058d`, the report in `f05dbd4`, the notes and the lists of findings in `6447638`.

## In short

- **48 findings:** 12 defects, 17 scientific risks, 12 of usability, 7 things that were missing.
- **Open today**, and where each is tracked: see [the end of this page](#what-is-still-open). None of them is a wrong number.
- The licence was chosen by the owner: MIT.

## Defects

| | Finding | State | Where |
|---|---|---|---|
| D1 | The language was lost at the next start | repaired | [`STAGE37_UX_SHELL.md`](STAGE37_UX_SHELL.md) |
| D2 | Theme and window size were lost | repaired | same |
| D3 | No note when a single correlation ran against the stated direction | repaired | [`STAGE37_0B_STATUS.md`](STAGE37_0B_STATUS.md), section 2 |
| D4 | Only the first analysis of a hypothesis counted for the next step | repaired | same |
| D5 | An analysis kept the title of its first run | repaired | same |
| D6 | The tools of *Data → Prepare*: pale captions, English only | the captions are repaired; **the tools are still in English only** | open |
| D7 | Variables that cannot be used were offered | repaired: they are left out, and the list says why | [`STAGE37_UX_VARIABLES.md`](STAGE37_UX_VARIABLES.md) |
| D8 | Text that begins with `=` became a formula in Excel | repaired | [`STAGE37_EXPORT.md`](STAGE37_EXPORT.md), section 5 |
| D9 | Word files on US Letter, one heading without a style | repaired: A4 with APA 7, and since D37 also the layout of a thesis and one's own | [`STAGE37_0B_STATUS.md`](STAGE37_0B_STATUS.md); D37 |
| D10 | Numbers written in different ways within one result | repaired | D34, D40, D41 |
| D11 | The page Reports mixed languages; a wrong plural | repaired | D35, D36 |
| D12 | A record did not name the result that it was about | repaired | [`STAGE37_0B_STATUS.md`](STAGE37_0B_STATUS.md) |

*D34* and the like are decisions: [`product/sai/IMPLEMENTATION_DECISIONS.md`](product/sai/IMPLEMENTATION_DECISIONS.md).

## Scientific risks

| | Finding | State | Where |
|---|---|---|---|
| S1 | No mediation, moderation, simple slopes, Johnson–Neyman | there, compared with statsmodels and R | [`STAGE37_METHODS.md`](STAGE37_METHODS.md), section 5 |
| S2 | A moderator had to be cut into groups | repaired: a continuous product | same |
| S3 | No categories beside a quantitative predictor | repaired | same |
| S4 | A mediator must not be chosen by its *p* | the program never proposes one | same |
| S5 | Suppression must not be called partial mediation | repaired, with a test of the words in three languages | same |
| S6 | The invented study was too simple | a second one was made; since D62 a laboratory with 976 scenarios | [`../validation/README.md`](../validation/README.md) |
| S7 | A code such as 0, 1, 2 for sex is proposed as ordered | **as it was, on purpose:** the program cannot know what a code means. Every proposal waits for the researcher, and the limit is written down | [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md) |
| S8 | A hypothesis that was changed after the results stayed "confirmatory" | repaired: a reason is asked for and kept | [`STAGE37_0B_STATUS.md`](STAGE37_0B_STATUS.md) |
| S9 | The α and the direction of the plan do not reach the calculation | one-sided tests are there for four analyses (D55A); elsewhere the tests are two-sided at .05, and a check says when the plan has something else | open as a limit |
| S10 | The smallest *p* of a permutation test | stated where it is reached, with the other way of calculating | [`STAGE37_METHODS.md`](STAGE37_METHODS.md), section 5 |
| S11 | "Three answers are enough" as a default for every scale | the register of scales has no default; **the older tool under *Data → Prepare* still begins with 3** | open |
| S12 | No summary of what is missing | there for the newer models; **no multiple imputation** | open as a limit; Handbook, *Missing data* |
| S13 | ω and factor analysis for at most 12 items | **as it was**, and the program says so | open |
| S14 | Checks and deviations were not in the report | repaired | [`STAGE37_0B_STATUS.md`](STAGE37_0B_STATUS.md) |
| S15 | The record is protected against the program's own pages, not against somebody who edits the file; notes are overwritten | **as it was.** No document calls a project tamper-proof | open as a limit |
| S16 | A description counted as a result seen before the hypothesis | repaired | [`STAGE37_0B_STATUS.md`](STAGE37_0B_STATUS.md) |
| S17 | The proposed null hypothesis did not fit the question | repaired | same |

## Usability, and what was missing

| | Finding | State |
|---|---|---|
| U1, U12 | The old interface came first; no size of letters | repaired ([`STAGE37_UX_SHELL.md`](STAGE37_UX_SHELL.md)) |
| U2 | Items were picked one tick at a time: 134 ticks in the model study | repaired: by search, name and range ([`STAGE37_UX_VARIABLES.md`](STAGE37_UX_VARIABLES.md)). Counted before and after: [`STAGE37_UX_METRICS.md`](STAGE37_UX_METRICS.md) |
| U3 | One variable for each description, no *p* in the table of correlations | repaired |
| U4 | Every run led away from the hypothesis | repaired: the next step stands on every page |
| U5, U10 | A long project page with narrow fields | the fields are wide, and the details are folded; **the page is still long** |
| U6 | The list of results is flat | each names its hypothesis; **no search** |
| U7 | A small figure beside the result | *Enlarge figure*, Chart Studio, and figures of their own size in the Word file (D39) |
| U8, U9 | The report by kind of statistic, in two languages at once | repaired: a block for each hypothesis, one language (D35) |
| U11 | The cursor stayed behind when something new opened | repaired for dialogs and editors; **nobody has gone through the program with the keyboard alone** |
| M1, M2 | Export to Excel and SPSS, labels, missing codes | there |
| M3 | Keys of an imported questionnaire did not reach the data | they go into the codebook and the register of scales, where the researcher confirms them |
| M4 | No roles of variables in the plan | there |
| M5 | No library of sources, no model on one's own computer | the library is there; **the local model is not** |
| M6 | No copy for the older version, no journey for hypotheses; no native reader, no screen reader | the first two are there; **the last two are open** |
| M7 | No licence | MIT |

## What is still open

| | Tracked in |
|---|---|
| The tools of *Data → Prepare*: in English only, and their default of three answers (D6, S11) | [`../ROADMAP.md`](../ROADMAP.md), *A first public preview*; [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md) |
| A proposal for a level can be wrong (S7); α and direction (S9); no imputation (S12); 3 to 12 items (S13); who changed a record (S15) | [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md); ordinal and larger structures in the roadmap (*More statistics*) |
| The long project page, a search in the results (U5, U6) | the owner's walk through the program, [issue #80](https://github.com/APEFO-LTD/statistical-research-assistant/issues/80) and [#19](https://github.com/APEFO-LTD/statistical-research-assistant/issues/19) |
| The keyboard alone, a screen reader, native readers (U11, M6) | [issue #46](https://github.com/APEFO-LTD/statistical-research-assistant/issues/46), the roadmap |
| A model on one's own computer (M5) | the roadmap (D61) |

## The lists of the pause

When work stopped on 2026-11-13, four branches had been checked and not yet repaired. Each list was worked off afterwards, with a test for every serious finding:

| Branch | Findings | Worked off in |
|---|---|---|
| Hypotheses | 30, nine of them serious | [`STAGE37_0B_STATUS.md`](STAGE37_0B_STATUS.md), section 9, with the small ones that were put off and why |
| Methods | the sign of an indirect effect, robust tests, older results | [`STAGE37_METHODS.md`](STAGE37_METHODS.md), *Fixes after the methods verification* |
| Export | formulas in cells, SPSS names and missing codes | [`STAGE37_EXPORT.md`](STAGE37_EXPORT.md), section 12 |
| Library | 3 blockers and 18 serious ones about files of somebody else | [`STAGE37_RAG.md`](STAGE37_RAG.md), section 11 |

## The brief about licences

- It named the two obstacles to a permissive licence. Both are gone: the one library under the GPL that ran inside the program was replaced by an own calculation of α, which is compared with it in the tests; the OCR engine runs as a program of its own, its texts are installed with it, and its sources are attached to every release.
- **Questionnaires that belong to somebody** are in no file here. What the brief noted: the WHO-5 in its edition of 2024 is under CC BY-NC-SA 3.0 IGO, with citation, without the logo and without a hint that the WHO endorses anything; commercial use needs the WHO. The terms of the MSPSS, the UCLA Loneliness Scale and the SACS have to be asked for before anybody passes them on.
