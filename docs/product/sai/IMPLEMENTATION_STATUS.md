# SAI — implementation status (continuation record)

This is the single continuation document for the SAI work. Decisions are recorded in [`IMPLEMENTATION_DECISIONS.md`](./IMPLEMENTATION_DECISIONS.md).

| | |
|---|---|
| Branch | `claude/sai-continuation` |
| Baseline | `fb00e61` (PR #79, 14/14 CI green) + `f84a677` (Neon package, PR #81) + `95900da` (`main`: MIT `LICENSE`) |
| Current milestone | Phases 1–3 done; the first slices of Phase 4 (D17) and Phase 5 (D18, D19); the Phase 6 milestone, in seven slices (D20–D24, D26, D28); D25: *SAI* is a temporary internal codename, and the product's name is written in one place; **the Research Handbook milestone (D29–D33), the numbers (D34) and the results (D35) of a report in its own language, the results on the screen in the interface's (D36), and the layout of the Word files (D37), done** |

## Done

- **Phase 0, specification reconciliation** — `IMPLEMENTATION_DECISIONS.md` D1–D8:
  - canonical engine-computed example (`canonical_example.json`, pinned by `tests/test_sai_canonical_example.py`);
  - status labels;
  - corrected cross-references and Q1–Q11 statuses;
  - computation places;
  - the `.sra-review.json` sidecar;
  - DPI and one-pane layouts;
  - the separation of targets from results;
  - benchmark scope.
- **Phase 1, Stage 37 closure** — commits `3f75d19`, `7423205`, `c1823fe` and the checkpoint after them; decisions in D9:
  - audit defects N1–N11, each with a regression test in `tests/test_sai_phase1.py` that failed on `fb00e61`:
    - N1: every method role has its "already …" name in EN, LV and RU;
    - N2: *Score all* keeps the one-construct confirmation;
    - N3: typing a scale's name, minimum or range keeps what is typed, and the page is no longer rebuilt on every keystroke;
    - N4: the status bar follows the theme;
    - N5/N6: the dictionary comes before Export, and wide tables scroll;
    - N7: the plan fields take the card's width;
    - N8: sidebar names wrap and "(prepared)" is translated;
    - N9: one figure number for the screen, the PNG and Word, and the path diagram labels clear of arrows;
    - N10: copy and plurals;
    - N11: an opened form starts at the top;
  - **AC-10 met: 20 interactions** (was 21). Q1's kind takes one click; no kind is preselected. `tests/test_stage37_ux.py` pins (20, 5, 4, 2).
  - **Eleven scales: 47 interactions** (≤ 50), with 30 typed fields and no page change. Scores and α equal the oracle, and each scale has its own confirmation.
  - Dark theme: field text and hints are readable (a fix since #68).
  - `stage36-tasks` restart: `open_project` looks again for up to 40 s and gives a clear failure. Whether the flake is gone has to be seen over Windows CI runs.
  - `import-pointer-affordances` web check: it now waits for the semantics tree; this was intermittent on `1e0c21b`.
  - Issue #80 regression guard, which stays in place:
    - `FrozenControlsTests` (`tests/test_stage37_scales_register.py`);
    - the Flet 1.1 client model in `tests/workspace_harness.py`;
    - `test_workspace_p0_blockers.py`;
    - the hosted-panel test.
  - SQLite migration: a format-5 project keeps every row and passes `integrity_check` and `foreign_key_check`, and its backup is untouched (`MigrationIntegrityTests`). Earlier tests cover the rest: the format-5 reader refuses format 6 without writing a byte (`test_stage37_store`), and a failed migration leaves the old format untouched (`test_project_store`).

- **Phase 2, SAI branding** (D10, aligned with the brand specification in D11):
  - the mark is the specification's recommended "Precision Instrument": a navy tile, a white axis cross and two confidence-interval bars.
    - Files: `brand/sai-mark.svg`, two high-contrast SVGs, PNG at 16/24/32/48/64/256, a six-size `brand/sai.ico`, and the Windows executable icon `assets/icon_windows.png`. `tools/make_brand_assets.py` draws them all.
    - 16–48 px are placed by hand on whole pixels.
  - the window title, the startup and boot screens (navy spinner) and the sidebar show SAI;
  - *About SAI* is a dialog, opened from the top of Help and from Settings → Updates:
    - it reads `build_info.json`: version, channel, build and commit, signature state, and project format;
    - it shows the developer, © 2026 APEFO LTD · MIT License, the description, the privacy and responsibility statement and the former name;
    - links to apefo.ltd, the changelog, issues and the licence were all checked live on 2026-12-21;
    - *Copy diagnostics info* holds no private data; the focus starts on *Close* and Esc closes it;
  - exported files name SAI: Word, R syntax, the Excel provenance sheet and the APA figure PNG. `.sav` files say "SAI export", and the former mark is still recognised;
  - the installer: the setup icon, and the wizard's navy side panel and small image at 100/150/200 % (no publisher name on them);
  - identifiers, installer name, folders, updates, `.sra` and the schema are unchanged (pinned by `tests/test_sai_brand.py`, 31 tests);
  - fixed in passing:
    - links that never opened under Flet 1.1 (AI privacy policy, release notes);
    - the Results page's "Report copied" confirmation, which was dropped.

- **Phase 3, hybrid desktop UX** (D12–D16):
  - a result is read in views — *Summary*, *Tables*, *Checks*, *Report text*, *Provenance* — with the interpretation, AI drafts and exports below them on every view;
  - unconfirmed checks and cautions are named next to the views, and a click shows them; nothing is removed, and no number or confirmation changed;
  - a new result opens at its summary, and going back to a result keeps the chosen view;
  - pinned by `tests/test_sai_phase3.py`; the three web checks that tick a result's check run on a `results-checks` scenario, and the scroll check is now stricter;
  - the Windows journeys open the *Tables* or *Checks* view where they read them;
  - Home leads with the research projects; the four start tiles follow under *Other ways to start*;
  - an empty Data page has one *Open CSV / Excel…* (it had two);
  - the Data page is read in views (D14): *Variables*, *Scales*, *Preview*, *Prepare* and *Export*, under the dataset's summary and next step:
    - with the 98-variable master fixture, *Export* and *Add a scale* are one click away and on the first screen; they were about 7,400 px and 6,300 px down;
    - nothing is removed, and no confirmation changed; the next step leads to *Variables* while levels are still to be confirmed;
    - a measured flow now fails if it operates a control in a view that is not shown (`strict_views`). This corrected one count: the re-measured Stage 36 beginner flow is 23 interactions, not 22 (D14);
    - AC-10 stays at 20 and the eleven scales take 48 (≤ 50);
    - the Windows journeys show the *Scales* or *Export* view first, and a new screenshot scenario, `data-export`, shows the Export view.
    - the recorded Stage 37 flows (`tools/ux_metrics.py`) follow the views too: a control counts as on screen only in the view that is shown, and T10 opens each reliability result from the Results list;
  - the project page asks for the research question once (D15). Q1 of the plan is the project's question, kept in the project when its field is left, so there is no separate *Question* card; a project whose question differs from Q1 keeps its card. *Objectives* replaces *Objectives and research questions*, and the study's description is one folded section (*Study details*, "2 of 5 written"). AC-10 stays at 20 and the Stage 36 beginner flow at 23;
  - a long list of verified estimates is folded in *Tables* (D16), under its number and title, with its row count; the method's own tables follow it, open. For a 10-item scale the item table now starts about 140 px down instead of about 5,400 px (layout estimate). Nothing is removed;
  - fixed on the way, in *Data → Prepare*: scoring a second scale by its name group crashed after *Apply transformation* ("Frozen controls cannot be updated", the Issue #80 kind). The crash was there before Phase 3 (reproduced on `ac361d8`). A column now keeps its box from one working copy to the next; pinned by `test_a_second_scale_by_its_name_group_after_apply`.

- **Phase 4, presentation levels** (D17), the first slice:
  - *Guided*, *Standard* and *Expert* are three presentations of one state: the researcher's own setting (`settings.json`, *Standard* by default), never written into a project;
  - switched from a button top right on every page that names the level and opens the three, each with what it shows first; `Alt+1`, `Alt+2`, `Alt+3`; or the command palette;
  - a level changes only what a page shows first: where a new result opens (*Summary*, or *Tables* in Expert), the interpretation (open and plain in Guided, technical in Expert, until a depth is chosen), the long verified-estimates list (an open table in Expert), and a method's options (folded under the values in use in Guided);
  - switching keeps the analysis being set up, its options and confirmations and every result, and computes nothing; the same confirmations are asked in every level, and no option or estimator is ever changed by the level or by an assumption test;
  - the Analyze page's "Guided" choice is renamed *By question*;
  - the command palette (`Ctrl+K`, every page): pages, Data views, results by title, the levels, the theme and the languages; it only opens or shows, and the page shortcuts wait while it is open.

- **Phase 5, traceability and supervisor review** (D18, D19), the first slice:
  - each hypothesis on the Project page shows its trace, one line per research task that tests it: *Variables* → *Analysis* → *Result* → *In the report*;
  - the variables are those its latest result used (before a run, those chosen); a result whose data changed says it needs attention; each step opens what it names;
  - the trace only reads: nothing is run, recorded or stored, and no check or confirmation moved;
  - *Supervisor review* (Home → *Review a package…*, or the palette) opens a `.sra` package read-only: it stays byte-for-byte unchanged and is not added to the supervisor's projects;
  - comments on the project, a hypothesis or a result go into `<package>.sra-review.json` next to it, each with the package's SHA-256, the project id and the run or hypothesis id; the program only adds comments, and leaves a review file it cannot use unchanged;
  - the page says "Verified unchanged since the review was written" only when every comment names the package's SHA-256, marks comments written for another version, and says that a SHA-256 does not prove who made a file. Nothing is called tamper-proof.

- **Phase 6, profiled performance** (D20), the first slice. It was measured before and after with `tools/startup_profile.py`: fresh processes through the launcher, the median of 5 runs, in this Linux container, so these are not Windows numbers.
  - The research workspace starts without the classic interface. It is shown at 0.500 s instead of 1.834 s, with a peak of 88.2 MiB instead of 232.7 MiB. By then pandas is the only heavy module imported.
  - The classic interface is imported and built the first time it is opened (1.194 s here), beside the workspace, and connected to it as before. A failed build leaves the workspace as it was, and `startup.log` keeps the reason.
  - The workspace keeps its own look while the classic interface is built. Before this change, the classic build's page updates would have drawn the classic theme around the workspace.
  - The analysis and chart modules are imported on first use. The first analysis of a session pays 1.1 s here, in its worker thread; a chart shown before any analysis pays 0.7 s.
  - The classic interface as the start interface is unchanged. No formula, seed or confirmation changed.
- **Phase 6, the Data page's control count** (D21), the second slice. Measured before and after in the harness, in this container (D21 has the table).
  - The *Variables* and *Preview* views, which grow with the data, are built only while shown. With 300 variables the page has 1,405 controls instead of 14,740. Choosing a level takes 27 ms instead of 225 ms, and ticking the bulk confirmation 87 ms instead of 739 ms.
  - More than 50 variables: the dictionary shows 50 at a time. The search (names, patterns, ranges) is above the rows, and *Previous page · Page 1 of 2 · Next page* below them. A file with more than 50 columns is previewed 50 columns at a time.
  - *Review the variables* opens the page with the first level still to confirm.
  - The bulk confirmation still needs its tick and covers every page, and says so. No level is set by a page or a search, and no statistic changed.
  - In the Stage 37 recording, T2 (the 98 levels) reads both pages: 5 interactions instead of 4 (*Next page*), and about 7,664 px of scrolling instead of 10,448.
- **Phase 6, the dictionary's filters** (D22), the third slice.
  - A dictionary in pages has filters between the search and the rows, each with its count: *All · To confirm · Numbers · Text · Missing over 5%*. None of them is a measurement level: they list how a column is stored, its missing share, and what is still to confirm.
  - *Review the variables*, the journey strip's *Variables* and the context bar's levels to confirm open *To confirm*. It keeps the rows it listed while they are confirmed, so its pages do not move, and a variable that waits for its level later joins it.
  - No filter sets a level; the bulk confirmation still needs its tick and covers every variable. The page has 1,414 controls instead of 1,405; choosing a filter takes 86–102 ms, as *Next page* does.
  - In the Stage 37 recording, T3 confirms the new score's level with about 1,941 px of scrolling instead of 4,507; T2 scrolls about 7,850 px instead of 7,664 (the filters' row). The interaction counts are unchanged.
- **Phase 6, the bulk confirmation in view** (D23), the fourth slice.
  - In a dictionary in pages, while a level is still to confirm, the tick and the button that confirm the remaining levels at once are in a bar below the page, which stays in view while the rows are read. The card above the rows keeps the explanation and says where they are. Up to 50 variables nothing changed.
  - When no level is left the bar goes. After the bulk confirmation from the bar, the page goes back to its top, where the next step is, and the keyboard focus goes to its button.
  - The button still needs the tick and covers every variable. No statistic changed.
  - The Stage 37 recording now takes the bars pinned below a page out of the window's height. With that estimate, T2 scrolls about 5,684 px instead of 8,018, and the novice tasks about 12,082 px instead of 14,491. The interaction counts are unchanged.
- **Phase 6, a result's tables only while shown** (D24), the fifth slice.
  - A result's *Tables* view (its verified estimates and the method's own tables) is built only while it is shown, as the Data page's dictionary is (D21). The other views, and the sections below them, are built in every view. The tables, the reports and every number are unchanged.
  - In the Stage 37 recording, the Results page in the summary view has 394–430 controls instead of 3,651–3,687, and a render takes 27–45 ms instead of 102–180 ms. The *Tables* view takes as long as before. The interaction counts and the scrolling are unchanged.
- **Phase 6, the folded verified estimates built when they open** (D26), the sixth slice.
  - A long list of verified estimates (more than 30 rows, folded above the method's own tables, D16) is built when its fold opens; opening it renders the page with its rows. While it is closed, the fold shows its number, title and row count. The rows, the reports and every number are unchanged.
  - In the Stage 37 recording, the *Tables* view with the fold closed has 1,101–1,137 controls instead of 3,651–3,687, and a render takes 40–51 ms instead of 93–106 ms. Open, it is as before. The interaction counts and the scrolling are unchanged.
- **Phase 6, a large file's numbers read faster** (D28), the seventh slice.
  - When a file is opened, each distinct text of a column is tried as a number once, with patterns that are compiled once. A synthetic CSV of 20,000 rows and 56 columns is read in 0.92–1.06 s instead of 4.76–4.87 s, and one of 500 rows in 0.04 s instead of 0.13 s.
  - What is read as a number, what stays text, the warnings and the missing values are unchanged: 902,736 pairs of a text and a decimal style, and 9,000 random tables, gave the same results as the reader before it.
- **Product identity: *SAI* is a temporary internal codename** (D25), at the owner's request of 2026-12-21: a competing statistics program is named *SAI Statistics*.
  - Every name the researcher sees comes from `app_identity` (`PRODUCT`, `PRODUCT_LONG`, `DISPLAY_NAME`): the texts in three languages, the start screen, the exports and reports, and the brand images' generator. A rename changes those lines, the build's two startup messages and the redrawn brand images (D25 lists them).
  - Nothing visible changed: the 1,995 texts are identical in English, Latvian and Russian. Identifiers, the installer's `AppId`, folders, project formats, update endpoints, the `.sav` export mark, the brand files and the design tokens are kept.
  - No irreversible public step under the SAI name (release, tag, store listing, update-channel entry, domain, trademark filing) until the owner approves a public name. Previews stay unsigned CI artifacts.
  - The competitive analysis has a brief, evidence-based *SAI Statistics* addendum; the product's differentiation is the complete research lifecycle.
- **The Research Handbook** (D29), at the owner's request of 2026-12-22. Nothing about statistics changed in the engine.
  - 55 articles in English, Latvian and Russian: design and hypotheses, choosing a method, assumptions, effect sizes and intervals, psychometrics, academic reporting, moving from SPSS, and five tutorials on a synthetic study. LV and RU are drafts without a native review, and say so.
  - One source (`handbook/`): the page in the program with its offline search, the article beside the work, and the three PDF manuals (64–69 pages) are made from it. Every statistic in the text is computed by the program's engine and filled in.
  - The link beside a page's title opens the article about what is on screen. In a window with room it opens next to the work, which stays where it was.
  - The tutorials are walked by tests with the program's own controls, and the numbers they promise are compared with the results.
  - One independent, read-only review: nothing blocking, 8 major and 17 minor findings, each checked before a change (`docs/HANDBOOK_REVIEW.md`).
- **SPSS interoperability** (D30): `.sav` and `.zsav` work as before. A file weighted in SPSS was opened without a word; now the program says that it is weighted and that its own results are not. `.por`, `.sps` and `.spv` are refused with the reason and the way out; syntax is never run. What works, what is lost and what was not tested: `docs/SPSS_INTEROPERABILITY.md`.
- **Academic requirements** (D31): 14 public documents of LU, RSU, RTU and DU, 54 rules with clause or page, and the design of optional profiles (`docs/ACADEMIC_REQUIREMENTS.md`). No profile is built, and no university has reviewed anything.
- **The owner's decisions** on architecture (D32: Python stays, no rewrite in Rust) and direction (D33) are in `ROADMAP.md`, with the plan of a separate EN/LV product website.
- **Fixed on the way:** a Welch ANOVA was named *Welch independent-samples t test* on the Results page, in the exported workbook, in the Word draft of the interpretation and in an AI request (`10ce6df`). Its numbers were right.
- **Fixed after the milestone:** planned variables when a question changes its kind. A prediction has one outcome, a group comparison one or more. A plan written for the first kind and then changed to the second handed its outcome on as one name where a list was expected, so step 2 of the analysis listed the letters of the name, each ticked, beside the variables. In the other direction a list was handed on where one name was expected. No number was affected: the analysis itself read the whole name. Every role now takes the shape of its kind of question, in the plan, in an analysis started from it and in one saved before. Several outcomes are not squeezed into one: the researcher chooses. It was found in a CI picture (`analyze_guided`), whose scenario had the same mistake.
- **Numbers in the report** (D34), the milestone after the Handbook, at the owner's request of 2026-12-22.
  - A Latvian or Russian report writes `p = 0,013` and `[0,87; 7,39]` in its text, its tables and its figures; an English one keeps `p = .013`. *Reports* → *Numbers in the report* shows it and changes it, and the project keeps the choice. The Word report, the text file, the preview and the report inside the bundle follow it.
  - Only the notation changes. Every text, table cell and estimate of every method says the same numbers in both notations, and the figure of every method drawn again is the same picture, byte for byte, unless the comma is asked for. No statistic and no saved result changes.
  - The researcher's own words, the names of variables and groups, versions and dates stay as they are. The appendix of the report names the notation.
  - The screen, copied text and the English Word report of a single result kept the point until D36.
  - On the same page: in a narrow window the link to the Handbook was cut; the buttons now go below the title there.
- **The results in the language of the report** (D35), the next milestone, at the owner's request of 2026-12-22.
  - A Latvian or Russian report writes the engine's texts, tables, warnings and the words in the figures in its own language, with the captions *1. tabula* and *1. attēls*. The Word report, the text file, the preview and the report inside the bundle follow it. A report in English of results calculated in a Latvian or Russian interface is in English.
  - The translation is a table of about 1,000 finished sentences (`result_phrases.py`), not a machine's guess. Numbers and names go over unchanged; a sentence that is not in the table stays in English as a whole, and the appendix counts it. The project keeps the engine's English text, and no statistic changes.
  - Tables of the Word report have columns as wide as their words need, in every language; the item diagnostics, with 16 columns, get a page on its side. Before, their numbers were broken in the middle.
  - A figure in the report no longer carries a second, English title (exploration, Cronbach's α, pairwise comparisons, batches).
  - Found by the new tests: a tick label `1.0` kept its point in a Latvian figure when a group of the data was called `1.0`; the step *groups from a scale* was written as `scale_groups`; eight methods had no Latvian or Russian name beside a hypothesis. The table of effects writes *p* without a needless equals sign (`.041`, not `= .041`), in every language.
  - The screen, copied text and the files of a single result stayed in English until D36. The Latvian and Russian sentences are drafts: no native speaker and no methodologist has read them.
- **The results on the screen in the language of the interface** (D36), the next milestone, at the owner's request of 2026-12-22.
  - In a Latvian or Russian interface every page shows a result as the report in that language has it: title, method, summary, estimates, tables, checks, warnings, report text, interpretation and figure, with the decimal comma. The catalogue, the recommendations and the lists name the methods in that language, and the search still finds the English names. Chart Studio and a supervisor's review follow as well.
  - What is copied or saved from *Results* is what the page shows, and Word is told its language. The project, the results workbook and a request to an AI provider keep the engine's English.
  - Repaired on the way, in every language: a saved APA figure cut the chart's own note through a line, or carried a second number; in Russian its note ran out of the right edge. A half-translated line in reports (*ΔR² of x (y equation)*) is whole.
  - A project opened again did not know its groups from words of the program (*on site*), and two lines of a result stayed in English. A result now keeps the labels of its groups; for older ones they are looked up in the data.
  - Two figures drawn at the same moment could get each other's font or size (8 of 84 in a test with two threads; none now). No case from a user is known.
  - The Handbook's Latvian and Russian articles name the methods as the program shows them, and the three PDF manuals are printed again. The sentences are drafts, now about 1,250.
- **The layout of the Word files** (D37), the next milestone, at the owner's request of 2026-12-22.
  - *Reports* → *Layout of the Word file*: APA 7 as before, a thesis (left margin 30 mm, the others 20 mm, spacing 1.5, the title of a figure below it), or one's own margins, spacing and place of the title. The report, the report in the bundle and the file of a single result follow it, and the project keeps it.
  - The thesis has the values that the Latvian guides read name most often. Faculties differ, and the page says so, with a link to the rules and their pages. Nothing is guessed from the language, and no number, word, table or picture changes.
  - Seven documents of the inventory now say where the title of a figure stands or what the margins are: below the figure in six, above it in one.
  - Repaired on the way: every report with a Spearman correlation called its groups small, whatever the sample (since Stage 36.6; the results were right, the sentence among the limitations was not); the chart of a scale of 40 items was taller than its page; the reason under a wrong *Figure number* was never shown; the title of a figure in the report said the same twice.

## Remaining (in order)

1. **Phase 1, open items:**
   - the owner's manual acceptance of issue #80 (the issue stays open);
   - Narrator and native LV/RU review (not performed: no Windows desktop or native speaker here);
   - the Windows preview, built by PR #82's CI.
2. **Phase 2, open items:**
   - the owner's choice of the legal publisher and certificate subject (`AppPublisher`);
   - a distinct public product name: *SAI* is a temporary internal codename (D25); trademark clearance stays open (Q5);
   - native review of the About texts, including the LV/RU tagline and description (`DRAFT_TEXTS.md`);
   - a look at the icon on a real Windows desktop (taskbar, Start menu and file properties at 100–200 % scaling);
   - before any public release: a bundled third-party notices viewer (`licenses.md`) and the OCR runtime's source offer (specification §6);
   - a Latvian installer: Inno Setup ships no Latvian messages file (a third-party translation and native review are needed).
3. **Phase 3, the rest:** a look at the folded sections (D15, D16) on a Windows desktop, with the next installer; with Narrator, whether the focus rectangle of a row in an open fold follows the page (UI Automation reported the rows where they were when the fold opened; see D16).
4. **Phase 4, the rest:** the specification's later items (D17, *Not in this slice*): the *Why this choice?* drawer, the variable dock, split panes, `F6` and syntax export, and the first-launch offer of *Guided*; a look at the level menu and the palette on Windows, with Narrator.
5. **Phase 5, the rest:** the way back from a report section to its hypothesis (D18); the review inside the student's own project, replies and resolved comments, and the review as a document (D19, *Not in this slice*).
6. **The Handbook, the rest:** a native review of the Latvian and Russian articles; a statistician's review; pictures; Narrator. **SPSS:** files saved by IBM SPSS Statistics itself. **Requirements:** the owner's choice of the first programmes for a profile. **Label:** the program calls the effect size after a single Kruskal–Wallis test *Rank ε²*, although its formula is that of η²H; the Handbook names the formula. Renaming it is the owner's decision, because saved reports carry the label (`docs/STAGE36_STATISTICAL_VALIDATION.md`, point 6).
7. **Phase 6, the rest:** the classic interface, as the start interface, is slower on Windows since D20: 3.35–4.49 s in the nine starts read, instead of 2.479 s in the one start measured before. The second start in a job takes as long as the first, so the reason is not the first reading of its modules; it is open (D27); a background warm-up of the analysis modules after the start, if the first-use waits matter; filters for the preview's columns (D22); the bulk confirmation's keyboard shortcut, and its bar on Windows with Narrator (D23); other long pages (Settings, Analyze); the .xlsx export plan, which the Data page works out while its *Export* view is not shown (D28); the rest of the CSV reader, and hashing; partial page updates; `sai_core`, drawn out module by module.

8. **Latvian and Russian results, the rest:** a native speaker's and a methodologist's review of the sentences (`DRAFT_TEXTS.md`, with an Excel workbook for the reviewer); the reasons Chart Studio gives for a change it cannot draw, and the classic interface (D36, *Not in this slice*); the number of decimals by quantity (D34, *Not in this slice*); first-line indents, justified text and numbers by chapter in the Word files (D37, *Not in this slice*). The report text of path models, linear models and batches writes their tables twice, as lines of text and as Word tables; it did before.

## Tests and CI (this branch)

Recorded per milestone, with the commit SHA. "Running" means the job had not finished when it was read (2026-12-21); CI is read once per milestone, not polled.

| Commit | Local full suite | CI on PR #82 |
|---|---|---|
| `9c8d546` Phase 1 checkpoint | not completed locally (the run was stopped) | unittest, update, windows-ocr-bundle, native-dpi, research-journey, sqlite, workspace-screenshots passed. pruned-runtime failed: `MigrationIntegrityTests` compared `last_opened_at`, which moved by a second (fixed in `8d60a22`). gui-journeys failed: in *import-resume*, the restarted program's window stayed hidden for 301 s, although its log says the window guard showed it after 3.5 s; every journey after it then had no window. installer: the installed program passed 25 of 26 journeys; *export-data* failed in the test driver (below). |
| `b9444f6` Phase 2 | 1,912 tests, 1 failure: a chart test took the sidebar's new mark for the chart image (fixed in `d8517b1`) | unittest failed (the same test); pruned-runtime failed (as above); update and windows-ocr-bundle passed. installer: 24 of 26 journeys passed; *export-data* and, once, *review-120* failed in the test driver (below). |
| `d8517b1` Phase 2 aligned | 1,923 tests, all passed (14 skipped) | build (a, b), compare, native-dpi, research-journey, sqlite, workspace-screenshots, unittest, pruned-runtime, update and windows-ocr-bundle passed. installer: the unsigned installer was built and installed; 25 of 26 journeys passed on the installed program; *export-data* failed in the test driver (below). gui-journeys was running. |
| `8d60a22` migration test fix | test-only change; the test was also run with a 1.2 s pause before the migrating open: passed | build (a, b), compare, native-dpi, pruned-runtime (the fixed test), unittest, update, windows-ocr-bundle, research-journey, sqlite and workspace-screenshots passed. gui-journeys: 25 of 26 journeys passed, *import-resume* included; *export-data* failed in the test driver (below). installer: 25 of 26 journeys passed on the installed program; *export-data* failed in the test driver. |
| `21a584e` Phase 3: result views, Home, empty Data page | 1,936 tests, all passed (14 skipped) | build (a, b), compare, native-dpi, pruned-runtime, unittest, windows-ocr-bundle, research-journey, sqlite and workspace-screenshots passed. update failed: in *installed-data*, a click on *Create project* had no effect (below), and *update-a-to-b* then had no project to open. gui-journeys and installer were running. |
| `ac361d8` Windows driver: Export and review-120 | the 13 test modules that use the Windows driver: 165 tests, all passed | build (a, b), compare, native-dpi, update (*installed-data* passed), windows-ocr-bundle, research-journey, sqlite and workspace-screenshots passed. unittest, pruned-runtime, gui-journeys and installer were running. |
| `adf69fc` Phase 3: the Data page in views (D14), with the *Prepare* fix (`28837e7`) | 1,946 tests, all passed (14 skipped); web state checks: 11 of 11 passed | all 13 jobs passed (gui-journeys and installer were read once they had finished). |
| `3a7aade` Phase 3: the research question once (D15, `bbdf7e8`); long verified estimates folded (D16) | 1,955 tests, all passed (14 skipped); web state checks: 11 of 11 passed when run alone (run beside the full suite, *import-120-next-item* timed out after 400 s) | 11 of 13 jobs passed. gui-journeys and installer failed at the same step of *psychometrics*, in the test driver: it read the fold's row *α if deleted: ZEP04* with the cells of the item table's ZEP04 row ('2.94'; the program showed 0.72). Fixed in the driver (below; D16). |
| `b62d136` Phase 4: Guided, Standard and Expert; the command palette (D17) | 1,977 tests, all passed (14 skipped); web state checks: 11 of 11 passed (run alone) | 11 of 13 jobs passed. gui-journeys and installer failed at *psychometrics*, with the same driver read as on `3a7aade` ('2.94' for *α if deleted: ZEP04*): this commit ran the driver before its fix (`e51b12c`). |
| `cc4a226` Phase 5: the hypothesis trace (D18) | the 17 affected modules: 264 tests, all passed | committed with D19; one full suite for both (below) |
| `d0e1395` Phase 5: supervisor review in a sidecar file (D19) | 1,998 tests, all passed (14 skipped); web state checks: 11 of 11 passed (run alone) | CI ran on `95e7151` (below) |
| `e51b12c` Windows driver: rows of an open fold (D16) | the 14 test modules that use the Windows driver: 200 tests, all passed (`FoldDriverTests` included) | CI ran on `95e7151` (below) |
| `95e7151` status record | documentation only | all 13 jobs passed, gui-journeys and installer included, so the driver's fold fix (`e51b12c`) is confirmed on Windows; *psychometrics* passed. installer: the unsigned preview `1.0.0-preview.118` was built, installed, and passed all 26 journeys (see *Previews*). The first read, while four jobs were still running, saw 9 passed. |
| `fee3c6b` Phase 6: the workspace starts without the classic interface (D20) | 2,013 tests, all passed (14 skipped); web state checks: 11 of 11 passed (run alone); startup profile before and after in D20 | pushed with `49db6b6`; CI ran on `bf1e6b0` (below) |
| `49db6b6` Windows journeys: startup timings (D20) | the 15 test modules that use the Windows driver (`test_sai_phase6` included): 213 tests, all passed | CI ran on `bf1e6b0` (below) |
| `bf1e6b0` status record | documentation only | all 13 jobs passed, gui-journeys and installer included: the first Windows runs of Phase 6. installer: the unsigned preview `1.0.0-preview.119` was built, installed, and passed all 26 journeys (see *Previews*). The Windows startup numbers are in D20. |
| `c49f7c3` status record | documentation only, the same code as `bf1e6b0` | 12 of 13 jobs passed. gui-journeys failed in the test driver, in three journeys run by one program (below). Fixed in the driver in `93a6d3c`. |
| `93a6d3c` Windows driver: another program in front; *All quantitative* | the 15 test modules that use the Windows driver: 219 tests, all passed (`DriverFrontTests` included) | 11 of 13 jobs passed. gui-journeys passed, and its log says the driver did not have to bring the program to the front (0 times). windows-research-journey failed: a driver unit test on the Windows runner (below); fixed in `c32142b`, where that job passed. installer failed: two journeys on the installed program, *settings-language* and *variable-picker*, after a restart with the pointer left on a button (below); the driver fix is `89c920f`, not yet run on Windows CI. The installer that job built (`1.0.0-preview.121`, unsigned) is not a recorded preview. |
| `31cb15c` status record | documentation only | pushed with `993a622` and `c32142b` |
| `993a622` Phase 6: the Data page builds only the view shown; the dictionary and the preview in pages (D21) | the full suite: 2,031 tests; 1 failure and 1 error, two tests that read the import options in the hidden *Preview* view (fixed in `89c920f`, D21); web state checks: 11 of 11 passed (run alone); the Data page profile and the Stage 37 recording before and after (D21); the dictionary's pages seen in Chromium | pushed |
| `c32142b` Windows driver: no screen check before the program's window is known; log lines on a cp1252 console | `DriverFrontTests` and `DriverGeometryTests`: 11 tests, all passed, also with a cp1252 console | pushed. Read once, with gui-journeys and installer still running: windows-research-journey passed. unittest and pruned-runtime failed on the two tests that read the import options in the hidden *Preview* view, the two the full suite on `993a622` found; fixed in `89c920f`. The other 8 jobs passed. |
| `89c920f` Windows driver: the pointer rests off the program while it starts; two tests open the *Preview* view (D21) | the full suite: 2,035 tests, all passed (14 skipped); `DriverFrontTests` and `DriverGeometryTests`: 13 tests, all passed, `DriverFrontTests` also with a cp1252 console | pushed |
| `31fc4d7` status record | documentation only | all 13 jobs passed, gui-journeys and installer included, so the driver fixes `c32142b` and `89c920f` are confirmed on Windows: *settings-language* and *variable-picker* passed in the installer job. installer: the unsigned preview `1.0.0-preview.123` was built, installed, and passed all 26 journeys (see *Previews*). |
| `3bc28e9` Phase 6: the dictionary's filters (D22) | the full suite: 2,043 tests, all passed (14 skipped); before it, the 45 modules that touch the Data page, its texts or the Stage 37 recording: 793 tests, all passed (3 skipped); web state checks: 11 of 11 passed (run alone); the Data page profile and the Stage 37 recording before and after (D22); the filters seen in Chromium | pushed |
| `80b7a0c` status record | documentation only | read once: 12 of 13 jobs passed, gui-journeys included; installer was still running. When the check suite completed, GitHub reported no check still running or failed. |
| `7112ae0` Phase 6: the bulk confirmation of a dictionary in pages stays in view (D23) | the full suite: 2,049 tests, all passed (14 skipped); before it, the 45 modules that touch the Data page, its texts or the Stage 37 recording: 799 tests, all passed (3 skipped); web state checks: 11 of 11 passed (run alone); the Data page profile and the Stage 37 recording before and after (D23); the bar seen in Chromium | pushed |
| `99d89b7` Phase 6: a result's *Tables* view is built only while it is shown (D24) | the full suite: 2,052 tests, all passed (14 skipped); before it, the 40 modules that touch the Results page: 579 tests, all passed (4 skipped), and the 3 new tests; web state checks: 11 of 11 passed (run alone); the Results page profile and the Stage 37 recording before and after (D24); the *Tables* view seen in Chromium | pushed |
| `25354d1` status record | documentation only | read once: 9 of 13 jobs passed (build a and b, compare, native-dpi, update, windows-ocr-bundle, windows-research-journey, windows-sqlite, workspace-screenshots); gui-journeys, installer, pruned-runtime and unittest were still running. When the check suite completed, GitHub reported no check still running or failed. |
| `20aa465` Product identity: *SAI* as an internal codename (D25) | the full suite: 2,057 tests, all passed (14 skipped); before it, the 28 modules that read the changed outputs: 447 tests, 1 failure (the locale audit reads the start screen's texts as a literal, which the first version no longer was; fixed before the commit), then the locale audit, start-screen, brand, identity and CSV-guard modules: all passed; the 5 new tests, 3 of which fail on `99d89b7`; all 1,995 texts compared before and after, none differs | read once: 11 of 13 jobs passed (unittest, pruned-runtime, build a and b, compare, native-dpi, update, windows-ocr-bundle, windows-research-journey, windows-sqlite, workspace-screenshots); gui-journeys and installer were still running. Read again once after the check suite completed: all 13 jobs passed, gui-journeys and installer included. installer: the unsigned preview `1.0.0-preview.126` was built, installed, and passed all 26 journeys (see *Previews*). |
| `d295520` status record | documentation only | When the check suite completed, GitHub reported no check still running or failed. |
| `a6259db` Phase 6: the folded verified estimates are built when they open (D26) | the full suite: 2,060 tests, all passed (14 skipped); before it, the 33 modules that touch results with long lists: 517 tests, all passed, and the 3 new tests, 2 of which fail on `20aa465`; web state checks: 11 of 11 passed (run alone); the Results page profile and the Stage 37 recording before and after (D26); the fold opened in Chromium (D26) | not read; `3f5b8da`, which includes it, passed all 13 jobs |
| `3f5b8da` Windows journeys: a second classic start in the same job (D27) | the 15 modules that import the driver: 254 tests, all passed. No full suite on this commit: it changes only a Windows journey, which runs in CI; the full suite ran on `a6259db` | read once: all 13 jobs passed, gui-journeys and installer included. installer: the unsigned preview `1.0.0-preview.129` was built, installed, and passed all 26 journeys (see *Previews*). The times of the two classic starts: D27. |
| `742169f`, `7f8f88c` status records | documentation only | `7f8f88c` read once, with gui-journeys, installer and pruned-runtime still running: the other 10 jobs passed |
| `388681e` Phase 6: a large file's numbers are read faster (D28) | the full suite, on `b06154e`: 2,063 tests, all passed (14 skipped); before it, the 40 modules that read data: 672 tests, all passed (3 skipped), and the 3 new tests, 1 of which fails on `20aa465`; web state checks: 11 of 11 passed (run alone); the reader compared with the one before it (D28) | in the CI of `b06154e` |
| `b06154e` the owner's product direction, in `ROADMAP.md` | documentation only | read once, after the check suite completed: all 13 jobs passed, gui-journeys and installer included. installer: the unsigned preview `1.0.0-preview.132` was built, installed, and passed all 26 journeys (see *Previews*). |
| `e40671e`, `2d82ec9` status records | documentation only | `e40671e` read once, after the check suite completed: all 13 jobs passed, gui-journeys and installer included |
| `b2e324b`…`a4d6356` the Research Handbook, SPSS weights, academic requirements (D29–D33); `10ce6df` the name of a Welch ANOVA | the full suite, on `a4d6356`, each of the 158 modules in its own process: 2,139 tests, 1 failure (14 skipped). The failure was the palette's exact list in `test_sai_review`: typing *supervisor* now also offers the Handbook's article. The new list is pinned in the next commit, and that module passed again (16 tests). Before it, the modules of the Handbook, SPSS files, exports, AI requests and brand: all passed. Web state checks: 12 of 12 passed (run alone) | in the CI of `996c858` |
| `996c858` status record, the palette's exact list | the changed module (16 tests) | read once, after the check suite completed: all 13 jobs passed, gui-journeys and installer included. installer: the unsigned preview `1.0.0-preview.135` was built, installed, and passed all 26 journeys (see *Previews*). |
| `d29d25d` planned variables when a question changes its kind | the 95 modules that touch analyses, plans or scenarios: 1,524 tests, all passed (5 skipped); 4 new tests, all of which fail on `996c858`; web state checks: 12 of 12 passed (run alone); six CI pictures taken again. No local full suite on this commit | read once, after the check suite completed: all 13 jobs passed, gui-journeys and installer included; the unittest job is the full suite: 2,143 tests, all passed (14 skipped). installer: the unsigned preview `1.0.0-preview.136` was built, installed, and passed all 26 journeys (see *Previews*). |
| `1decc4b` numbers in the report (D34) | the full suite, each of the 159 modules in its own process: 2,167 tests, all passed (14 skipped), 24 of them new (`test_number_style`); web state checks: 12 of 12 passed (run alone); a Latvian Word report of eight results looked through page by page in LibreOffice | read once, after the check suite completed: all 13 jobs passed, gui-journeys and installer included; the unittest job: 2,167 tests, all passed (14 skipped). installer: the unsigned preview `1.0.0-preview.137` was built, installed, and passed all 26 journeys (see *Previews*). |
| `1fc8ad5` the results in the language of the report (D35) | the full suite, each of the 160 modules in its own process: 2,213 tests, all passed (14 skipped), 46 of them new; web state checks: 12 of 12 passed (run alone). After that, three Russian labels were shortened and a long note of a figure was kept inside the picture, with 2 more tests; the 18 modules that write or draw a report were run again: 351 tests, all passed (4 skipped). Five Word reports of 14 to 25 pages in Latvian and Russian, with thirteen methods, were looked through page by page in LibreOffice. An earlier run of the suite found one failure: the Windows journey *report-composition* and its twin test expected the English titles of the results in a Latvian report; both now expect the Latvian ones | read once, after the check suite completed: 11 of 13 jobs passed, gui-journeys and installer included. unittest and pruned-runtime failed on one test of the new module, not on the program: it counted the label *4,5* of an axis that ends at 4.3, which matplotlib keeps and does not draw, and which only touches a title in the font of that runner (2,215 tests, 1 failure, 14 skipped). Fixed in the next commit. installer: the unsigned preview `1.0.0-preview.138` was built, installed, and passed all 26 journeys (see *Previews*). |
| `1227fd3` the results on the screen in the interface's language (D36) | the full suite, each of the 161 modules in its own process: 2,259 tests, all passed (14 skipped), 44 of them new; web state checks: 12 of 12 passed (run alone). The program was looked at in a browser in Latvian and Russian, in ten states, and every method's figure in both languages. That look found the reopened project, and the measure of the saved figures found the note out of its edge. After the full suite only line breaks changed, and the 11 modules they belong to passed again | in the CI of `ee8db05` |
| `ee8db05` *Complete cases* under *Provenance* has the Handbook's word in Latvian and Russian | the 4 modules that read these texts: all passed | read twice, an hour after the push: 12 of 13 jobs passed, gui-journeys, unittest (2,259 tests, 14 skipped) and pruned-runtime included, so the corrected test of D35 is confirmed; installer was still running |
| the layout of the Word files (D37) (this commit) | the full suite, each of the 162 modules in its own process: 2,281 tests, 1 failure (14 skipped). The failure was a D36 test that expected the item chart to keep its own title in a document; it now expects the title to go, and that module passed again. After it, the false limitation was repaired, with a test that fails without the repair, and the modules that write reports passed again. 23 tests are new; web state checks: 12 of 12 passed (run alone). An APA 7 report of every method, compared with the one before: only the paragraphs of its pictures differ. Reports in four layouts looked through page by page in LibreOffice, not in Word; the page seen in a browser in Latvian and Russian | not read yet |

The two installer-job failures are in the test driver, not in the program; the evidence saved by the runs shows it:
- *export-data*: audit N5 (Phase 1) put the Export card after the preparation work, below the 98-row dictionary, the scales, the groups and the preview. The driver looks for *Export .xlsx…* for 15 s while scrolling down; the saved screen recording shows the page still moving down when the time ran out, at the preview. The step now looks for 60 s.
- *review-120* (once, `b9444f6`): the tree was read 1.5 s after the click on item 60 and did not list the row, although the screenshot and tree saved at the failure show item 60 in place (y = 832). The driver now reads the tree again for up to 4 s; a row that left the screen still fails the step, and the 40 px limit is unchanged.

Both driver changes are in `ac361d8`. With the Data page in views, *export-data* now shows the *Export* view first and needs no longer search.

The *installed-data* failure on `21a584e` (update job) is not explained yet. The screen recording saved by the run shows the click: *Create project* takes its pressed colour and the title field loses focus. Then nothing happens: no project, no message and no error. The same program passed this journey on `ac361d8`, and in every installer job. Flet 1.1 drops an event whose control is no longer on the page, and logs that only at debug level; this is a possible cause, not a proven one. It is watched on the next runs, and is not counted as passed.

The hidden window after a restart (`9c8d546`, *import-resume*) is not explained yet. It is the same kind of failure as the intermittent `stage36-tasks` restart (D9). It is watched on the next Windows runs, and is not counted as passed.

The gui-journeys failure on `c49f7c3` has two causes in the test driver; the screenshots and logs saved by the run show both:
- *import-resume* restarts the program. After the restart, the runner's own console window (`C:\ProgramData\GitHub\Host`) was in front of the program's new window and covered most of it. The driver's click on *Questionnaires* went to that console, so the unfinished review was never offered. Windows lets a new window come to the front only when the process in front allows it, and the driver is not that process. The program's window was found and was not hidden: this is not the `9c8d546` failure.
- *negative-paths*, in the same program: the project title was typed into the console, and *Create project*, right of the console, reached the program, which answered *Enter a title for the project.*
- *confirmations*: the driver cleared the *Age* box 0.8 s after pressing *All quantitative (10)*, while the box was still clear, so it left it. The program then ticked all ten, and the analysis ran with 10 outcomes instead of 8.

The fix (`93a6d3c`) changes no assertion. Before a click, a tick or typing, the driver checks that the window at that point is the program's, and after a start that the program has the keyboard; otherwise it brings the program to the front, as a person would, says so in the log and lists it in the report (`front_events`). After *All quantitative*, it waits until the panel says the boxes are ticked. The update journey's own check, that a new version comes to the front by itself, is unchanged. The installer job of the same code (`bf1e6b0`) passed these three journeys.

The windows-research-journey failure on `93a6d3c` was in the driver's new check, run by a unit test. The test's stand-in window has no handle. On the Windows runner, the click point was looked up on the real screen, where the runner's console is. The driver then printed the Russian label *Язык* to a console without UTF-8, which raised `UnicodeEncodeError`. The program was not involved. In `c32142b` the check compares nothing until the program's window is known, and the driver's log lines escape what a console cannot show. Two tests pin both, one of them with a cp1252 console. No assertion changed.

The installer-job failure on `93a6d3c` (run 50886145765) followed a restart with the pointer left on a button; the screen recording, the screenshots and the saved trees show it:
- *settings-language*: the driver clicked *LV* in the top bar, then restarted the program. The pointer was still on *LV*, and the new window came up maximized with *LV* under it. Its tooltip (*Latviešu*) opened. While it was open, UI Automation listed nothing in the window but its title bar (`content reaches y=22`), so *Analīze* was not found, although the screenshot shows it. The journey's cleanup restarted the program in English with the pointer still there: the tooltip opened again, and the list was empty again.
- *variable-picker* ran on that English program. Its first seven steps passed, once the pointer had moved. In the keyboard step, UI Automation reported the window's own pane as focused after every Tab (25 times), although the tree listed every control.
- The installer jobs of `bf1e6b0` and `c49f7c3`, the same program code, passed both journeys. In the gui-journeys run of `c49f7c3`, the screenshot after the same restart shows no tooltip. The driver change in `93a6d3c` only reads which window is in front and which is at a point; it moves nothing.

In `89c920f` the driver rests the pointer at the top of the screen, on the maximized window's title bar, before each start and before it looks for the program after an update. A person who starts the program from the Start menu, the taskbar or an icon does not have the pointer on one of its buttons. The driver also says when UI Automation lists nothing but the title bar. No assertion changed. In the CI of `31fc4d7`, the first to run this fix, both journeys passed in the installer job, and all 13 jobs passed.

An accessibility observation is left open; the driver change does not fix it. In a just-started window, while a tooltip that opened under the pointer was showing, UI Automation listed no control of the program. In the program started that way, Tab focus was later reported only as the window's pane. A screen reader would have nothing to read during that time. It was not reproduced on demand, and the cause, in the program or in Flutter's accessibility on Windows, is not known. It is to be checked with Narrator, starting the program with the pointer where a top-bar button will be.

## Previews

A preview from this branch is **unsigned**: no signing keys are configured, and no installer is described as signed.

| Milestone | Installer | Where | Checks on the installed program |
|---|---|---|---|
| Phase 2 (`d8517b1`) | `StatisticalResearchAssistant-1.0.0-preview.111-Setup.exe` (channel preview, build 111, `"signed": false` in its build identity; built from PR #82's merge commit `1149175`) | GitHub Actions run 50813933257, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; artifacts expire) | installed and started; 25 of 26 journeys passed; *export-data* failed in the test driver (see Tests and CI). Not a release: for testing only. |
| Phases 3–5 (`95e7151`) | `StatisticalResearchAssistant-1.0.0-preview.118-Setup.exe` (channel preview, build 118, `"signed": false` in its build identity; built from PR #82's merge commit `4ea4813`) | GitHub Actions run 50863038299, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-04) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran. It does not have Phase 6 (`fee3c6b`). Not a release: for testing only. |
| Phase 6, first slice (`bf1e6b0`) | `StatisticalResearchAssistant-1.0.0-preview.119-Setup.exe` (channel preview, build 119, `"signed": false` in its build identity; built from PR #82's merge commit `3565d6a`) | GitHub Actions run 50873630965, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-04) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran. Not a release: for testing only. |
| Phase 6, second slice (`31fc4d7`) | `StatisticalResearchAssistant-1.0.0-preview.123-Setup.exe` (channel preview, build 123, `"signed": false` in its build identity; built from PR #82's merge commit `67eb9f3`) | GitHub Actions run 50903024751, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-04) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran. It has D20 and D21, not D22–D24. Not a release: for testing only. |
| Phase 6 (D22–D24) and the product identity (D25) (`20aa465`) | `StatisticalResearchAssistant-1.0.0-preview.126-Setup.exe` (channel preview, build 126, `"signed": false` in its build identity; built from PR #82's merge commit `6d7345e`) | GitHub Actions run 50924706972, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-05) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran (after the upgrade and after a reinstall). It has D20–D25, not D26–D27. Not a release: for testing only. |
| Phase 6 (D26, D27) (`3f5b8da`) | `StatisticalResearchAssistant-1.0.0-preview.129-Setup.exe` (channel preview, build 129, `"signed": false` in its build identity; built from PR #82's merge commit `6db1a52`) | GitHub Actions run 50930889074, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-05) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran. It has D20–D27, not D28. Not a release: for testing only. |
| The Phase 6 milestone, with the faster import (D28) (`b06154e`) | `StatisticalResearchAssistant-1.0.0-preview.132-Setup.exe` (channel preview, build 132, `"signed": false` in its build identity; built from PR #82's merge commit `3548daf`) | GitHub Actions run 50939625593, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-05) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran (after the upgrade and after a reinstall). It has D20–D28. Not a release: for testing only. |
| The Research Handbook (D29–D33) (`996c858`) | `StatisticalResearchAssistant-1.0.0-preview.135-Setup.exe` (channel preview, build 135, `"signed": false` in its build identity; built from PR #82's merge commit `41083a3`) | GitHub Actions run 50965886000, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-05) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran (after the upgrade and after a reinstall). It has the Handbook, not the fix of planned variables above. Not a release: for testing only. |
| The Handbook with the fix of planned variables (`d29d25d`) | `StatisticalResearchAssistant-1.0.0-preview.136-Setup.exe` (channel preview, build 136, `"signed": false` in its build identity; built from PR #82's merge commit `42bb8a8`) | GitHub Actions run 50975462206, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-05) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran. It has D20–D33, not D34. Not a release: for testing only. |
| Numbers in the report (D34) (`1decc4b`) | `StatisticalResearchAssistant-1.0.0-preview.137-Setup.exe` (channel preview, build 137, `"signed": false` in its build identity; built from PR #82's merge commit `ba8146e`) | GitHub Actions run 50997470022, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-05) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran (after the upgrade and after a reinstall). It has D20–D34, not D35. Not a release: for testing only. |
| The results in the language of the report (D35) (`1fc8ad5`) | `StatisticalResearchAssistant-1.0.0-preview.138-Setup.exe` (channel preview, build 138, `"signed": false` in its build identity; built from PR #82's merge commit `326d676`) | GitHub Actions run 51018781122, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; it expires on 2027-01-05) | installed and started; all 26 journeys passed, and *installed-reopen* passed both times it ran (after the upgrade and after a reinstall). It has D20–D35, not D36. Not a release: for testing only. |

## Strategy (recorded, not started)

- **Multidisciplinary platform:** the domain research profiles, modular packs and snapshot connectors of `architecture_and_multidisciplinary_strategy.md` (sections 8–9) are the later direction. None of it is started.
- **Architecture:** no Rust rewrite. Phase 6 is profiled performance work in Python and Flet; a headless `sai_core` is drawn out gradually, module by module, behind the existing tests.
- **SAI Web:** planned (D2). No public multi-user service is deployed (D4). When it is built, it is browser-local, or institutionally self-hosted with its server named; server-side computation is never described as local.
- **Installers and updates:** each milestone gets an unsigned preview installer from PR #82's CI, recorded under *Previews*. Nothing is signed, or published to the Stable channel, without the owner's signing keys and approval.

## Known limitations and owner decisions

- Issue #80 stays open until the owner's manual check.
- Signing is not configured (owner-controlled keys).
- Q5 (trademark), and Q8–Q11, are open (D3).
- *SAI* is a temporary internal codename (D25): the public name is the owner's decision, and nothing irreversible is published under the SAI name before it.
- Accessibility: in one Windows CI run, UI Automation listed no control of a just-started window while a tooltip under the pointer was open (see *Tests and CI*). Not checked with Narrator yet.

## Next action

The Phase 6 milestone is done, in seven slices.
- D20: the research workspace starts without the classic interface. It is shown at 0.500 s instead of 1.834 s here, and on Windows CI at 1.430 s instead of 2.646 s (the job's first start: 1.607 s instead of 6.293 s).
- D21: the Data page builds only the view shown, and shows a long dictionary and a wide preview in pages of 50. With 300 variables it has 1,405 controls instead of 14,740, and choosing a level takes 27 ms instead of 225 ms.
- D22: a dictionary in pages has filters (*All · To confirm · Numbers · Text · Missing over 5%*), and the way to the levels still to confirm opens *To confirm*. No filter is a measurement level or sets one.
- D23: in a dictionary in pages, the bulk confirmation stays in view, in a bar below the page, while a level is still to confirm. It still needs its tick.
- D24: a result's *Tables* view is built only while it is shown. In the summary view the Results page has about 400 controls instead of about 3,650, and a render takes 27–45 ms instead of 102–180 ms.
- D26: the folded list of verified estimates is built when it opens. In the *Tables* view with the fold closed the Results page has about 1,100 controls instead of about 3,650, and a render takes 40–51 ms instead of 93–106 ms.
- D27: on Windows the classic interface, as the start interface, takes as long the second time in a job as the first (3.363 and 3.352 s), so it is slower since D20 for another reason than the first reading of its modules. The reason is open.
- D28: a CSV of 20,000 rows and 56 columns is read in about 1 s instead of 4.8 s, with the same values, types and warnings.

D25, at the owner's request: *SAI* is a temporary internal codename until the owner approves a public name, and the name is written once, in `app_identity`. Nothing visible changed.

On `93a6d3c` the driver fix for another program in front passed gui-journeys. Two driver failures followed. Their fixes (`c32142b`, `89c920f`) passed in the CI of `31fc4d7`, all 13 jobs, and its unsigned preview `1.0.0-preview.123` is recorded under *Previews*. All 13 jobs passed on `20aa465`, on `3f5b8da`, on `b06154e`, on `996c858`, on `d29d25d` and on `1decc4b`. On `1fc8ad5` 11 of 13 passed: one new test was wrong about a label that is not drawn (see *Tests and CI*). Its unsigned preview `1.0.0-preview.138` (D20–D35) is the latest. The accessibility observation from the `93a6d3c` run is open (see *Tests and CI*). The CI of the pushed head is read once at the next milestone, and its unsigned preview is recorded if the installer job passes.

**The Research Handbook milestone (D29–D33) is done** and stops here. The product website is a separate project with its own repository; nothing of it is in this one.

**Numbers in the report (D34)**, **the results in the language of the report (D35)**, **the results on the screen in the interface's language (D36)** and **the layout of the Word files (D37)** are the milestones the owner chose next. All four are done; the work stops here.

Next: the owner chooses the next milestone. Nothing after D37 is started.

Not started, for a later milestone, with no change to any statistical result:
- the .xlsx export plan worked out only when the Data page's *Export* view is shown (D28);
- the start of the classic interface on Windows (D27);
- the Settings and Analyze pages, each measured before and after.

Before each push: the affected test modules, the web state checks (`tools/workspace_state_checks.py`), and a full suite in the worktree. CI is read once per milestone.
