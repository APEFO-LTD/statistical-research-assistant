# SAI — implementation decisions (Phase 0 reconciliation)

This file records the corrections made to the SAI product package (PR #81, `f84a677`) before any implementation starts. Where it differs from the earlier documents, this file wins. The audits themselves are kept unchanged as historical evidence: `independent_product_ux_audit.md`, `sai_brand_identity_and_migration.md` and `architecture_and_multidisciplinary_strategy.md`.

Working identity: **SAI — Scientific Analysis Interface**. Tagline: "Research with clarity." Publisher: a product by APEFO LTD (https://apefo.ltd), © 2026 APEFO LTD. "SAI" is a provisional working name; trademark clearance is still the owner's open decision.

## D1. One canonical example; every mode shows the same numbers

The mockups `wf02`–`wf04` show the same mediation with numbers that do not match each other, and the spec's §2 quotes yet another set (`a = 0.42`, `ab = −0.147`). None of these came from the engine; they are **illustrative only** and are superseded.

The canonical example is now computed by the program's own engine:
- the script is `canonical_example.py` and its output is `canonical_example.json`;
- the test `tests/test_sai_canonical_example.py` fails if the document drifts from the engine.

The analysis:

| | |
|---|---|
| Data | `tests/fixtures/stage37/generate_master_fixture.py` v1 — 180 synthetic cases, complete cases on X, M, W, Y: **n = 175** |
| Model | Model 4 (simple mediation), no covariates |
| X | `SYN_LON_TOTAL` |
| M | `SYN_COPE_DIM1_MEAN` |
| Y | `SYN_WELL_0_100` |
| Bootstrap | percentile, B = 5000, seed 37066, 95 % |
| a | 0.0195, p < .001, 95 % CI [0.0101, 0.0288] |
| b | 3.6799, p = .033, 95 % CI [0.294, 7.066] |
| c′ (direct) | −0.4800, p < .001 |
| c (total) | −0.4084, p < .001 |
| ab (indirect) | 0.0716, 95 % percentile bootstrap CI [0.0045, 0.1539] (excludes 0) |

The indirect effect has the opposite sign to c′, and its interval excludes zero. So the program reports *inconsistent mediation (suppression)* and must never say "partial mediation". The design is cross-sectional: the program states associations, not causes.

Guided, Standard and Expert are three presentations of this one stored result. No mode recomputes, re-rounds differently or hides the suppression wording.

## D2. Capability status vocabulary

Every SAI document and screen uses one of these four labels:

| Label | Meaning |
|---|---|
| **Implemented** | In the code on the current branch, covered by tests and a Windows journey. |
| **Partial** | Present but incomplete. The gap is named. |
| **Planned** | Specified, not built. Mockups of it are design references, not screenshots. |
| **Experimental** | Built behind an explicit experimental boundary. Not for real research data and not production-ready. |

The feature statuses at the baseline `fb00e61`, before this continuation:

| Capability shown in the mockups | Status |
|---|---|
| Research workspace, projects (schema 6), research plan and hypotheses, append-only protocol | Implemented |
| Scales register: several scales, Score all, Check reliability of all | Implemented. Defects N2 and N3 are open. |
| Variable dictionary, bulk confirmation, wide-data layout | Partial. Defects N5 and N6 are open; there is no virtualised grid. |
| Guided / Standard / Expert switcher | Planned (Phase 4) |
| `Help → About SAI` | Planned (Phase 2) |
| Supervisor review mode and the integrity matrix | Planned (Phase 5, see D5) |
| Visual model builder (mediation/moderation canvas) | Planned. Today the program uses role forms. |
| `Ctrl+K` command bar, resizable split panes | Planned |
| Parquet/DuckDB large-data pack | Planned (owner decision Q8) |
| GA4 / Search Console / PostHog connectors, A/B tests, ITS, time series, weighted surveys | Planned, recorded only. Not part of the stabilisation milestones. |
| SAI Web | Planned. Later an Experimental proof of concept on synthetic data only (see D4). |
| Local research library (FTS5) and Ask with sources | Implemented |
| Signed installer | Not configured. The keys are owner-controlled. |

## D3. Logos, version labels, references and inherited decisions

- **Logo.** The mockups show several different marks. None of them is the product mark. Phase 2 produces one original mark (SVG master, PNG sizes and a Windows ICO) in `docs/product/sai/brand/`, and that mark replaces all mockup variants.
- **Version labels.** Labels such as `v1.0`, `v2.4` and "Stable" in the mockups are illustrative. The real version, build, commit and channel come only from `build_info.json`, written by `tools/write_build_info.py` in the build pipeline. The About screen must not invent a version, a signature state or an update.
- **Cross-references** in `adaptive_ux_specification.md` §6, corrected there:
  - "Audit §9" (the roadmap) → the open questions are in **Audit §10**;
  - "brand §7.6" (no such section) → **brand §6**;
  - "architecture §9.5" (the roadmap) → the owner decisions are in **architecture §9.6**.
- **Inherited decisions Q1–Q11:**

| Q | Decision | Status |
|---|---|---|
| Q1 | PR #79 sequencing | Continue on `claude/sai-continuation`, from `fb00e61`. Merging to `main` needs owner approval. |
| Q2 | Classic interface | Kept until feature parity is verified (owner instruction). |
| Q3 | Licence | **Resolved by the owner:** MIT, © 2026 APEFO LTD (`LICENSE` on `main`, 2026-11-29). No GPL code may run in the program's own process; pingouin is used only in the test lock. The OCR runtime's GPL/LGPL parts still need their notices and a source offer per release. |
| Q4 | Publisher and copyright line | Owner-provided: "© 2026 APEFO LTD", https://apefo.ltd. Verifying the legal entity stays the owner's task. |
| Q5 | Trademark clearance for "SAI" | Open (owner). Since D25, *SAI* is an internal codename until the owner approves a public name |
| Q6 | `.sra` vs. `.saiproj` | **Keep `.sra`.** No breaking migration for a rename. |
| Q7 | Russian | Kept: EN/LV quick switch, RU in Settings. Existing RU preferences are never reset. |
| Q8–Q11 | Large-data pack, OCR packaging, Narrator gate, discipline-pack order | Open (owner). Nothing in the stabilisation milestones depends on them. |

## D4. Where computation happens, stated precisely

Three execution places, never blurred:
1. **Desktop-local**: the installed program on the researcher's computer. This is the only one that exists today.
2. **Browser-local**: computation inside the browser tab (for example Pyodide/WebAssembly). Data stays on the device. Not built.
3. **Institutionally self-hosted server**: data is **sent to that server**. This must never be described as "on your device" or "local only". Its indicator names the host, for example "Computed on research.example.edu — your data is sent to this server".

No public multi-user web service is deployed until authentication, isolation, resource limits, retention, privacy, numerical parity and deployment security are validated.

## D5. Supervisor review is a detached sidecar

The spec's "review_notes.jsonl inside the archive" and "cryptographically locked / guarantees zero mutations" are replaced:
- **Storage.** Comments are stored in a separate `<project>.sra-review.json` next to the project. The student's `.sra` is opened read-only and stays **byte-for-byte unchanged**.
- **Anchoring.** The sidecar names the project file's SHA-256, its project id and the run ids the comments point to. A changed hash means "this review was written for another version of the project".
- **No tamper-proof claim.** A SHA-256 shows that the content differs. It does not prove who made a file or that nobody changed it. The program says "verified unchanged since the review was written", never "tamper-proof". Signatures are out of scope.
- **What the review cannot change.** It never overwrites results, hypotheses, standings or protocol records.

## D6. Responsive requirements cover Windows scaling

The layout targets in the spec are extended to these window sizes and scales:
- window sizes 1200×720, 1366×768, 1440×900 and 1920×1080;
- Windows scaling 100 %, 125 %, 150 % and 175 %;
- larger text from the program's text-size setting.

Layout works on **logical** size. For example, 1920×1080 at 175 % is about 1097×617 logical.

| Logical width | Layout |
|---|---|
| below about 1100 | **one pane**; secondary panels become drawers |
| 1100–1360 | two panes |
| above 1360 | three panes only when each pane keeps its minimum readable width |

Small laptop windows and narrow one-pane layouts are first-class. Nothing may need horizontal page scrolling, and no column may be clipped without its own scrollbar.

## D7. Targets are not results

- **Mockups and spec targets** are targets, not achievements. This covers "≤ 4 actions to confirm 98 levels", SUS/SEQ scores and the figures in §5.
- **Interaction counts** are reported only when measured with `tools/ux_metrics.py` or `docs/stage37/measure_baseline.py`. These are harness measurements, not user studies.
- **Usability claims** need a study with real participants, and none has been run.

## D8. Benchmarks: reproducibility and scope

`benchmarks/README.md` is corrected:
- **Environment.** Install the hash-locked development lock: `pip install --require-hashes -r requirements-dev.txt` in a Python 3.12 venv. That is the environment of the repository's tests and of `tests/workspace_harness.py`, which the `flet` suite imports.
- **Data.** The scaling suite generates its own data (`_generate_synthetic_csv`, seed 37066, columns `v_###`, `x/m/y`, `group_cat`). It is **not** the Stage 37 master fixture, so its "180×98" is a different table from `synthetic_master_research_n180.csv`.
- **Three kinds of number, never mixed:**
  1. **Import timings**: Linux, fresh subprocess, `VmHWM`.
  2. **Headless UI timings**: the harness diffs and encodes the control tree with Flet's own code, but nothing is drawn, so this is not Flutter rendering time.
  3. **Installed-application performance**: Windows startup, memory and installer size. This comes only from the Windows CI tools (startup A/B, OCR profile, package audit) and is never inferred from Linux numbers.
- **Comparisons.** A before/after comparison runs on the same machine, with identical fixtures and configuration.

## D9. Phase 1 closure: what was changed, and what was left for later

- **AC-10 (20 interactions).** Q1's kind is now chosen with one-click kind buttons (`wc.choice_chips`, data `plan-q{i}-type`) instead of a dropdown. No kind is preselected, so the researcher still makes the choice; the stored value, the data key and the plan format are unchanged. No confirmation was removed to reach 20.
- **Eleven scales (47 interactions).** Measured with the counting rule of `docs/stage37/measure_baseline.py` (`tests/test_sai_phase1.py::ElevenScalesTests`): 47 interactions, 30 typed fields, no page change. Typed fields are counted apart, as in every Stage 37 measurement. The audit's "≈ 52" counted typed ranges as interactions; counted that way the flow is 55. Both numbers are stated, so the claim does not depend on the counting choice.
- **Dark theme field text.** Typed and hint text in fields followed the light theme's colours in dark mode (since #68). The theme now gives every text style the palette's text colour. This is a fix found while checking N8–N11, not an audit item.
- **`stage36-tasks` (intermittent).** The old logs show the failure: after a restart, the project's *Open* button was not found within 10 s, and the fallback (*Project* in the sidebar) cannot work when no project is open. `open_project` now looks at Home again for up to 40 s and fails with a message that names what was missing. This is a test-harness change; the application is unchanged. Whether it removes the flake can only be seen over several Windows CI runs.
- **`import-pointer-affordances` (intermittent, web).** The check enabled Flutter's semantics tree before the heavy 120-item scenario had booted, so every control read as missing. The web checker now waits for the accessibility placeholder and then for the tree. The assertions are unchanged.
- **SQLite migration integrity.** A format-5 project opened by this build keeps every row of every table, passes `PRAGMA integrity_check` and `PRAGMA foreign_key_check`, and its backup is the untouched format-5 data (`MigrationIntegrityTests`). This is content equality, not byte identity, because the migration adds a table.
- **Left for Phase 3 (redesign, not defects).** These audit layout findings stay open: duplicate creation banners on Home, *Key estimates* beside the APA table, three *Open CSV / Excel…* buttons on an empty Data page, and the long item-diagnostics dump.

## D10. Phase 2: SAI is a visible name; the identifiers stay

- **Renamed on screen**:
  - the window title (`SAI — Scientific Analysis Interface`);
  - the startup screen and Flet's boot screen;
  - the sidebar (the mark, "SAI" and "Scientific Analysis Interface");
  - the new *About SAI* dialog (see D11);
  - the executable's icon (`assets/icon_windows.png`, the finished Windows icon that `flet build` uses);
  - the executable's copyright notice: `Copyright (c) 2026 APEFO LTD`, the notice of `LICENSE`.
- **Kept**, because an installed program, an update, a shortcut, a data folder or a project depends on them (`tests/test_sai_brand.py::FrozenIdentifierTests`):
  - `app_identity.NAME`, `APP_ID`, `INSTALLER_APP_ID` and `MUTEX`;
  - the update endpoints and their `sra-update-*.json` manifests;
  - the installer's `AppName`, and the install folder and Start-menu shortcut named after it;
  - `DataFolder`;
  - the `.sra` backups and project format 6;
  - `[tool.flet] company`, which names Flutter's own per-user folder.
- **No SRA → SAI migration is needed**: nothing that holds data was renamed. About SAI says so in one sentence, so existing researchers know where their work is.
- **Not decided here (owner)**: the installer's publisher (`AppPublisher`, `--publisher`, today "Statistical Research Assistant") is the identity that signing certificates and update signatures are checked against. It stays until the owner chooses the legal publisher and the certificate subject. The same goes for trademark clearance of "SAI" (Q5).
- **About SAI shows only what the build records** (`build_info.json` through `update_ui.version_lines`): the version, the channel, the build and commit when present, and the signature state of a distributed build. A source checkout claims neither signed nor unsigned. About SAI does not announce updates; its *Check for updates* button opens the existing update dialog.
- **The mark**: superseded by D11 (the first draft, a normal curve, did not follow the brand specification's recommended concept). Product names (SAI, Scientific Analysis Interface, APEFO LTD) stay the same in every language. The LV/RU texts of About SAI are drafts for native review (`DRAFT_TEXTS.md`).
- **Found while building About SAI**: Flet 1.1 has no `Page.launch_url`. The *privacy policy* button of an AI provider and *Release notes* in the update dialog raised and opened nothing. Both now open their page, through `ft.OpenUrl` (in the click) and the `UrlLauncher` service.

## D11. Phase 2 aligned with the brand specification

The first Phase 2 commit (b9444f6) was checked against `sai_brand_identity_and_migration.md` and four things were changed to follow it.

- **The mark is the recommended "Precision Instrument" concept**: a Prussian Navy tile carrying a white axis cross and two confidence-interval bars (a stem with a cap at each end) in opposite quadrants, mirrored through the crossing. `tools/make_brand_assets.py` draws it from our own coordinates; the mockups in the specification stay illustrative (D3).
  - The 256-unit master puts every edge on a multiple of four units, so the 64, 256 and 1024 px drawings fall on whole pixels.
  - 48, 32, 24 and 16 px are placed by hand on whole pixels ("optical simplification by size"): two-pixel axes, and at 16 px a bold cross with two minimal interval ticks. Inside the tile every pixel is navy or white.
  - High-contrast variants: `brand/sai-mark-contrast-dark.svg` (white on black) and `-light.svg` (black on white).
  - The boot screen's and startup screen's spinner is navy, and the boot message reads "Starting SAI — Scientific Analysis Interface…".
- **About SAI is a dialog** (specification §4), opened by an *About SAI* button at the top of Help and by *About SAI* in Settings → Updates.
  - It is at most 560 px wide and scrolls inside a small window while its buttons stay in view.
  - The focus starts on *Close*, Esc closes it, and every value can be selected.
  - It shows the mark, the name, the tagline, the description, the build lines, the project format, the developer, the notice, a two-sentence privacy and responsibility statement, and the former name.
  - *Copy diagnostics info* copies the product, build, project format, interface language, operating system, Python and Flet versions, in English. It copies no path, project, name or research data.
  - *Check for updates* opens the existing update dialog.
  - *Help → About SAI* is the Help area's *About SAI* button (*Help & privacy* in the sidebar, or F1). No desktop menu bar was added in Phase 3 (D12): the shell has none, and a bar holding a single Help menu would be a second way to navigate. The specification's keyboard route to commands is the command palette (`Ctrl+K`), planned with the Expert view (Phase 4).
- **Links are live, not planned**: the website (`https://apefo.ltd`, HTTP 200 on 2026-12-21), and the public repository's releases (changelog), issues and `LICENSE` on `main`. The specification asks for no dead `apefo.ltd/*` sub-pages, so there are none.
  - A bundled third-party notices viewer does not exist yet. `licenses.md` is produced as CI evidence, not shipped. Bundling it, and the OCR runtime's source offer, are release blockers (specification §6, risk 4), not Phase 2 work.
- **Exported files name SAI** (specification §3):
  - Word reports: "Generated by SAI {version} (apefo.ltd) on {date} …", in EN, LV and RU;
  - R syntax: "# R syntax written by SAI {version} (Scientific Analysis Interface)";
  - the Excel provenance sheet: "Program: SAI {version} (Scientific Analysis Interface)";
  - the APA figure PNG's `Software` tag: "SAI — Scientific Analysis Interface (APA 7-style export)", still without a version.
  - A `.sav` file's first note is now "SAI export". Files exported under the former name ("Statistical Research Assistant export") are still recognised on import and their original variable names restored (`data_loader.SAV_EXPORT_MARKS`).
  - An older SRA build reading a new SAI `.sav` keeps the data and SPSS names but does not restore renamed long names. Updating restores them.
- **Tagline and description** use the specification's LV/RU drafts in those languages, listed for native review in `DRAFT_TEXTS.md`.
- **The installer's own images** (specification §3, d8517b1): the setup program's icon is `brand/sai.ico`. The wizard's left panel is navy, 164 × 314 px at 100 % (and its 150 % and 200 % sizes), with the white mark and "SAI". The small image at the top right is the tiled mark on white. They are drawn by `tools/make_brand_assets.py` into `packaging/windows/brand/`, which the app does not bundle.
  - They carry no publisher name, so they do not wait for the publisher decision. `AppName`, `AppId` and `AppPublisher` are unchanged.
  - The installer speaks English and Russian, as before. Inno Setup ships no Latvian messages file; a Latvian installer needs a third-party translation and native review (open).
- **Found on the way**: `workspace_components.button` dropped `on_click` whenever a client action was given, so the Results page's "Report copied" confirmation never appeared. An `on_click` given with an action now runs after it.

## D12. Phase 3: a result is read in views

The audit and the adaptive UX specification ask for results in tabs instead of one long column (an item analysis of 20 items was about 13,000 px long). The Results page now shows one view of a result at a time.

- **The views**, in reading order:
  - *Summary*: the answer, the figure and the key estimates;
  - *Tables*: the APA-style tables, the verified estimates first;
  - *Checks*: the assumption checks to confirm, the limitation and the cautions;
  - *Report text*: the whole report, selectable (it was a folded section);
  - *Provenance*: the method and provenance card.
- **A switch, not Flet tabs.** A `TabBarView` needs a bounded height and cannot sit inside the scrolling page. The switch is the existing segmented control (keyboard-focusable buttons, named by their text).
- **Nothing is removed.** Every section is still built; the views only show one at a time. The numbers, the confirmations and their wording are unchanged, and so are the exports.
- **What the researcher acts on stays below the views, on every view**: the interpretation (with the note), the AI drafts, the exports and the other results.
- **No view hides a problem.** Unconfirmed checks and cautions are named next to the switch on every other view, as warning chips; a click on a chip shows the checks. The Checks view names them in its own card.
- **Which view opens.** A result shown for the first time opens at its summary. Going back to a result shown before keeps the view chosen, so results can be compared view by view. Another project starts at the summary.
- **Interactions.**
  - Confirming an assumption takes one more click: the *Checks* view. Each confirmation is still one tick.
  - The tables, the report text and the provenance are one click away instead of a long scroll. The report text was already one click away (its folded section).
  - The pinned counts are unchanged and pass: AC-10 (20 interactions, `tests/test_stage37_ux.py`) and the eleven scales (`tests/test_sai_phase1.py`). They read a result's summary only. In the Stage 37 recording (`tools/ux_metrics.py`), T7, "review every result", now reads the summary view of each result. Reading every view of a result costs four clicks.
- **Labels.** The switch uses short labels: *Summary* (reviewed), and *Tables*, *Checks*, *Report text*, *Provenance*, plus "Cautions: {count}". The new LV/RU labels are drafts for native review (`DRAFT_TEXTS.md`). The cards inside keep their reviewed titles.
- **Checks that drive the real program.**
  - Web: `results-scroll-then-check`, `results-pointer-affordances` and `results-section-stays-open` run on a new `results-checks` scenario, where the Checks view is shown: they tick an assumption check, and the Summary view has none.
    - The scroll check now always scrolls a little (at most 200 px) before it ticks, even when the checkbox starts in view, so a page that jumps back to the top is still caught. This is stricter than before.
    - The section check stops with a clear message, not a script error, when a page has no checkbox to tick.
  - Windows: the psychometrics journey opens *Tables* before it reads the verified estimates. The report-composition journey opens *Checks* before it ticks or reads assumption checks, in three places.

## D13. Phase 3: Home leads with the projects; one Open entry on an empty Data page

- **Home** (audit: "Home buries *Research projects* at the bottom fold; 4 hero cards compete with project-first habit"). The order is now:
  1. the page title;
  2. *Continue where you left off*, when there is a place to continue;
  3. the research projects (the current one, the list, and *Create project*);
  4. *Other ways to start*: the four start tiles (open data, build a questionnaire, import a document, sample data);
  5. *How it works*;
  6. *Continue* (current dataset, recent files, saved questionnaires);
  7. the privacy note.

  Nothing was removed, and no action changed. Only the order changed, and the new heading *Other ways to start* (LV/RU drafts in `DRAFT_TEXTS.md`) was added.
- **An empty Data page has one *Open CSV / Excel…***. Before, it had two: one in the page header and one in the empty state. The one in the empty state stays, with the folder icon and the `data-open` name it had in the header. Once a dataset is open, the header carries it again, to open another file. *Load sample data* and the typed-path fallback are other actions and stay.


## D14. Phase 3: the Data page is read in views

The audit (N5, recommendation 2) and the adaptive UX specification (§3.5) ask for the Data page in sub-views. With the 98-variable master fixture the page was one column of about 8,000 px: *Export data* started about 7,400 px down and *Add a scale* about 6,300 px down (estimates of `tools/ux_metrics.Layout` at 1440 px). The Windows journey that looks for Export ran out of time while still scrolling to it (`ac361d8`).

- **The views**, in the order of the work:
  - *Variables*: the variable dictionary, with the bulk confirmation above its rows;
  - *Scales*: the scales register, and the groups made from a scale;
  - *Preview*: the first 12 rows, and the import options (how the file is read);
  - *Prepare*: the validated preparation tools;
  - *Export*: the copy of the data with its codebook.
- **Above every view**: the header with *Open CSV / Excel…* (and, in a project, the dataset in use), the summary tiles and the next step. *Load sample data* stays below the views.
- **The switch** is the segmented control of the result views (D12): keyboard-focusable buttons named by their text.
- **Nothing is removed.** Every part is still built; one is shown. No confirmation changed: the bulk use of the suggestions still needs the researcher's tick, each level is confirmed per variable, and each scale keeps its one-construct confirmation.
- **Which view opens.**
  - A dataset opens at *Variables*.
  - A new version of the same dataset keeps the view: scores, prepared columns, a derived column. In a project each version has its own dataset id, so the file's name tells datasets apart.
  - Another dataset opens at *Variables*: another file, or a questionnaire's responses.
  - The context bar's "N to confirm", the journey strip's *Variables* step and the plan's *review the levels* action open *Variables*.
  - Leaving the page and coming back keeps the view.
  - While levels are still to be confirmed, the next step offers *Review the variables* from any other view, and it opens *Variables*. A score made in *Prepare*, for one, has its level confirmed there. The label is the reviewed one of the plan's action.
- **Issue #80.** The preparation tools are a hosted control, changed in place. Switching views keeps the same object, adds it to the page once, and its own changes are still sent (`tests/test_sai_phase3.py`).
- **Interactions.**
  - *Export* and *Add a scale* are one click away, on the first screen at 1440 × 800, instead of a scroll of about 7,400 px and 6,300 px.
  - The eleven scales: 48 interactions (47 + the *Scales* view), still at most 50.
  - AC-10 is unchanged (20): it confirms the levels in *Variables*, the view a dataset opens at.
  - In the Stage 37 recording (`tools/ux_metrics.py`), T3 shows *Prepare* first, and then the next step's *Review the variables* to confirm the score's level. T9 shows *Scales* first.
- **A measured flow only operates what is on screen.** `CountingWorkspace.strict_views` is set for every measured flow: AC-10 (`Measured`), the Stage 37 recording (`Meter`), the eleven scales and the Stage 36 baselines. A control in a view that is not shown then fails the measurement instead of being operated for free.
  - This found one count that D12 left out. The Stage 36 beginner flow, re-measured on today's program (`docs/stage37/measure_baseline.py`), ticks its review checks in the result's *Checks* view: 23 interactions, not 22.
  - D12's statement that the pinned counts were unchanged holds for AC-10 and the eleven scales, not for that re-measured flow.
  - The Stage 37 recording follows the views too. A control counts as on screen only in the view that is shown: `present()` and the choice of the nearest control leave out the other views. Whether the program has a scales register is asked of every view (`exists()`).
  - T10 now opens each reliability result from the Results list. It used the links of the scales register, which are in the *Scales* view.
- **Found on the way: a crash in *Prepare*.** Scoring a second scale there crashed, before this change too (on `ac361d8`, for one).
  - *Apply transformation* made the item list again, with new boxes under the same keys. Flet 1.1 froze them, as in Issue #80.
  - The next name group or *Select shown* then raised "Frozen controls cannot be updated", so a second scale could not be chosen.
  - A column now keeps its box from one working copy to the next; a new working copy still starts with nothing ticked.
  - `tests/test_stage37_variable_panel.py` (`test_a_second_scale_by_its_name_group_after_apply`) failed before the fix.
- **Labels.** *Variables*, *Scales*, *Preview*, *Prepare* and *Export*. *Prepare* is the name the messages already use ("Recode it in Data → Prepare first"). The LV/RU labels are drafts for native review (`DRAFT_TEXTS.md`).
- **Checks that drive the real program.**
  - Windows: *stage36-groups* and the scales-register steps show *Scales* first. *export-data* shows *Export*, so it no longer needs the longer search of `ac361d8`.
  - Web: `data-status-announced` runs on *Variables*, as before. A new screenshot scenario, `data-export`, shows the Export view of the master fixture.

## D15. Phase 3: the project page asks for the research question once

The project page asked for the same sentence in three boxes: the *Question* card ("Research question or hypothesis"), the plan's *Objectives and research questions*, and *Research question Q1*, which showed the Question card's text by itself (Stage 37.0b). The audit counts them as "*three* overlapping question boxes" that a student faces before writing H1 (`independent_product_ux_audit.md`, cognitive overload on Home and Project).

- **Q1 is the project's research question** when both say the same, or the project has none yet. This covers every new project, and every plan whose Q1 was taken from the project's question.
  - The page then shows no separate *Question* card. Q1 is where the question is written, with the card's example as its hint.
  - Q1 is kept in the project when its field is left, as the card's field was. The journey's *Question* step, the AI overview and the report read it there. The page is drawn again only when the *Question* step changes.
  - Q1 says so under its field: "Q1 is the project's research question, kept in the project when you leave the field." Before its kind is chosen, it adds how it enters the plan (the Stage 37.0b caption, reworded).
  - Saving the plan still writes Q1 through to the project's question (Stage 37.0b), for a Q1 written without leaving its field.
- **Nothing is merged or overwritten.** A project whose question differs from Q1 keeps its *Question* card, as before, and Q1 stays a question of the plan only. Removing Q1 brings the card back with the project's question; a new first question starts from it and is that question again.
- **The study's description is one folded section**, *Study details*, before the research questions: objectives, design, population, ethics and preregistration. Its subtitle counts what is written ("2 of 5 written"). It is closed on a new project and open on a project where some of it is written; the researcher's choice is kept while the project is open.
- ***Objectives*** replaces *Objectives and research questions*: the research questions are the typed questions below it. The stored field is the same (`objectives`), so nothing saved changes.
- **Interactions.** The question is still one text field, now Q1's:
  - AC-10 is unchanged (20): it already wrote the question as Q1.
  - The Stage 36 beginner flow (`docs/stage37/measure_baseline.py`) writes the question in Q1 instead of the card's field: 23 interactions, as before.
  - The page is shorter: on the sample project at 1440 px (the `project` screenshot scenario), *Data sources* starts about 550 px higher. The Question card is gone, and the five study fields are one folded line.
- **Texts.** `plan.objectives`, `plan.details`, `plan.details_written`, `plan.q.linked` and the reworded `plan.q.from_project` are drafts for native review (`DRAFT_TEXTS.md`). The SAI texts are now applied last in `workspace_text.py`, so that a reworded text of a later table (`plan.q.from_project`, Stage 37.0b) is the one shown.
- **Pinned by** `tests/test_sai_phase3.py` (`ProjectQuestionTests`). Three tests that read or typed the Question card read Q1 now, keeping what they check: the question is kept in the project and shown again on reopening (`test_workspace_journey_strip`); it is written through on saving the plan (`test_stage37_plan_editor`); it takes the card's width (`test_stage37_settings`, U10).

## D16. Phase 3: a long list of verified estimates is folded in *Tables*

The audit (recommendation 6) and `docs/STAGE37_UX_METRICS.md` §3: the 20-item item-diagnostics result showed its "verified estimates" table, 282 rows (14 values per item), before the 20-row item table. Reading it to its end was about 13,100 px of the estimate. D12 gave the tables their own view, but in that view the long list still came first.

- **What is folded:** the verified-estimates table (Table 1) when it has more than 30 rows and the method has tables of its own. The fold's line keeps the table's number and title, with its row count ("145 rows" for a 10-item scale). The method's own tables, the item table for one, follow it, open.
- **What is not:** a short list (a *t* test, a correlation), and a long list that is the result's only table. They stay open, as before.
- **Nothing is removed.** Every row is in the fold, and the tables keep their numbers. The summary's key estimates, the report text, the Word report and the provenance are unchanged. Once opened, the fold stays open when the result is shown again.
- **Measured** with the layout estimate of `tools/ux_metrics.py`, on the 10-item synthetic scale (`tests/stage36_fixtures.py`, 145 verified estimates), the Tables card 1,100 px wide:
  - the card is about 650 px high; it was about 5,900 px;
  - the item table starts about 140 px down; it started about 5,400 px down.
- **Pinned by** `tests/test_sai_phase3.py` (`LongEstimatesTests`). No new text: the row count is the reviewed `count_text` of "rows".
- **On Windows, UI Automation reports the rows of an open fold where they were when it opened.** In the first CI run with the fold (`3a7aade`), the tree saved at the failure reported *α if deleted: ZEP10* at y = 6,677, while the screenshot shows it at about y = 630; the fold's header and the item table below it were reported where they are shown. The *psychometrics* journey took the cells reported at a row's height, and the item table's ZEP04 row was reported at the old height of *α if deleted: ZEP04*: the driver read '2.94' (that row's mean) instead of the row's own 0.72. The program showed the right value. The driver now reads a row in the tree's order, where its cells follow its label, places the row for the screenshot from the fold's header, and closes the fold before it reads the item table. The check is unchanged: the value shown must equal the driver's numpy value (`FoldDriverTests` rebuilds the positions of the saved tree). A screen reader's focus rectangle uses the same positions, so after a scroll it can be drawn where the row was; this is not checked with Narrator yet.

## D17. Phase 4: Guided, Standard and Expert are three presentations of one state

The adaptive UX specification (§1) asks for one application with three presentation levels over the same project state, switched without loss (§1.2): nothing reset, nothing computed again, the level kept per user and not in the project file. The product owner added two limits: an estimator is never switched automatically because an assumption test crossed a threshold, and no mandatory scientific confirmation is removed to save a step.

- **The level is the researcher's own setting.** `presentation` in `settings.json` (`guided`, `standard` or `expert`; *Standard* by default). It is never written into a project, so a supervisor who opens a student's project sees it in their own level. A level a later version adds is kept in the file and shown as *Standard*; *Reset settings* returns to *Standard*.
- **Where it is switched:** top right in the context bar on every page, a button that names the level and opens the three, each with what it shows first and its key (three buttons side by side broke the bar's chips onto a second row in windows up to about 1,500 px wide); `Alt+1`, `Alt+2`, `Alt+3` (`AltGr`, which Windows reports as `Ctrl+Alt`, is left to the keyboard layout), and the command palette. The status line says that the project, data, analyses and results are unchanged and that nothing was calculated again.
- **What a level changes** (only what a page shows first):

  | | Guided | Standard | Expert |
  |---|---|---|---|
  | A result shown for the first time opens at | *Summary*, with its interpretation open | *Summary* | *Tables* |
  | The interpretation's depth, until one is chosen | plain | by the researcher profile, as before | technical |
  | A long list of verified estimates (D16) | folded | folded | an open table |
  | A method's options (*All methods*) | folded under the values in use, which the fold names; open while an option has to be chosen | shown | shown |

- **What no level changes:** the analysis being set up and its options, the confirmations a method asks for (the same boxes in every level, never inside the options fold), when *Run* is possible, the unconfirmed checks and cautions named next to a result's views, every number, the report text and the project file. A level never chooses or changes an option. The specification's automatic robust switch (Levene → Welch, Breusch–Pagan → HC3, Ljung–Box → HAC) is not implemented: a method or an option is changed only by the researcher, with the alternatives and their reasons shown as before.
- **The Analyze page's** "Guided" choice (a method recommended from the research question) is renamed *By question*, so that *Guided* names the level only, also for screen readers and the Windows journeys, which find controls by name.
- **The command palette** (`Ctrl+K`, every page and level): the pages with their shortcuts, the Data views, the project's 20 newest results by title, the three levels, the theme, the interface languages and *Open data file*. Every word typed must appear in a command; `↑`/`↓` move the highlight, `Enter` opens and `Esc` closes. A command only opens or shows something: none runs an analysis, gives a confirmation, changes, exports or deletes data, or sends anything. While the palette is open the page shortcuts wait (`Ctrl+Enter` does not run the analysis behind it). *Help → Keyboard shortcuts* lists `Ctrl+K` and `Alt+1 / Alt+2 / Alt+3`.
- **Not in this slice** (the specification's later items): density stays its own setting (*Settings → Text and density*), so that switching the level never overwrites the researcher's density; the *Why this choice?* drawer; the variable dock, split panes, `F6` pane cycle and syntax export; the first-launch offer of *Guided*.
- **Texts.** 22 drafts for native review (`DRAFT_TEXTS.md`, Phase 4).
- **Pinned by** `tests/test_sai_phase4.py`.

## D18. Phase 5: each hypothesis shows its trace to the report

The traceability chain of the specification is research question → hypothesis → variables → analysis → result → report. The plan already links each hypothesis to its question, and a hypothesis's detail lists its analyses with their steps (Stage 37.0a). The rest of the chain was read on four pages: which variables an analysis used, whether it had been run, which result is the latest, and whether that result is in the report.

- **Where:** on the Project page, under each hypothesis's chips, always shown, in every presentation level. One line per research task that tests the hypothesis; a hypothesis that no task tests yet has no line.
- **The steps of a line:**
  - *Variables:* the variables its latest result used; before a run, those chosen for the task; *Variables not chosen* (a warning) when there are none. Three are named and the rest counted ("a, b, c and 2 more"); the chip's tooltip names all of them.
  - *Analysis:* the task's title, or the method's title.
  - *Result:* the latest result's number; *needs attention* when its data changed or were removed after it was calculated (the reviewed stale reasons); *Not run yet* before a run.
  - *Report:* *In the report* or *Not in the report yet*, from the latest result.
- **Each step opens what it names:** the Data page's *Variables* view; the Analyze page with that task; the result on the Results page; the Reports page when the result is in the report, otherwise the result, where it is added to the report.
- **The trace only reads.** It is built from the facts that the hypothesis checks read (`research_workflow`). It runs nothing, records nothing and stores nothing new in the project; no check, confirmation or decision moved.
- **For screen readers** each line is one group named "From H1 to the report".
- **Not in this slice:** the way back from a report section to its hypothesis, and a trace of the variables' preparation steps.
- **Texts.** 10 drafts for native review (`DRAFT_TEXTS.md`, Phase 5).
- **Pinned by** `tests/test_sai_phase5.py` (`TraceTests`).

## D19. Phase 5: a supervisor reviews a package; the comments are a sidecar

D5 set the rules; this is the first review built on them.

- **Where:** Home → *Review a package…*, beside *Restore from backup…*, or *Supervisor review* in the command palette. A browser gives the program a file's content but not its place, so a review is written in the desktop program; the page says so when a package comes without its path.
- **Reading the package.** It is validated as an import validates it: each file against the SHA-256 in its manifest, unsafe paths and oversized archives refused. Its project is read from a temporary copy, deleted afterwards. The package stays byte-for-byte unchanged, with its modification time, and nothing is added to the supervisor's projects. One change in `project_store`: the package reader can take the bytes already read, so the SHA-256 shown is that of the bytes validated.
- **What the page shows:** the project's title; the package's file, export time and SHA-256; the review file's name; the research question; the hypotheses; and each result with its number, when it was calculated, the hypothesis it tests, whether its data changed after it was calculated, and its report text (folded).
- **Comments** are written on the project, a hypothesis or a result, under the supervisor's name. The name is asked once per session; when a review is opened again it is taken from the review's last comment. Each comment field names what it is about ("Comment on result 1").
- **The review file** is `<package>.sra-review.json`, next to the package. It holds the format (`sai-review`, version 1) and the package's name, SHA-256, size, project id, title and export time. Each comment holds its id, UTC time, author, target (kind, id, and its label when written), text, and the SHA-256 of the package it was written for.
- **Append-only.** The program reads the review file again before adding a comment, adds it, and never edits or removes one. A review file it cannot read, one of another project, or one written by a newer version is left unchanged, and no comment is added until the file is moved or renamed. A package that changed on disk after it was opened takes no comment; the page asks to open it again.
- **What is said about the package:**
  - when every comment names the package's SHA-256: "Verified unchanged since the review was written: the package's SHA-256 is the one every comment names";
  - otherwise, how many comments were written for another version; each of them is marked *Another version*;
  - a comment on a hypothesis or result that the opened version does not have is listed apart;
  - always: "A SHA-256 shows whether the content differs. It does not prove who made a file, and neither file is signed." No text calls the package or the review tamper-proof; a test checks the review texts.
- **What a review cannot change:** results, hypotheses, standings and protocol records. The package is never written.
- **Not in this slice:** the review inside the student's own project (the student opens their package on the same page, with the review file next to it, and reads the comments); replies and resolved comments; the review as a document; a review in the browser.
- **Screenshot scenarios** `project-trace` (D18) and `review` (`tools/workspace_scenarios.py`).
- **Texts.** 44 drafts for native review (`DRAFT_TEXTS.md`, Phase 5).
- **Pinned by** `tests/test_sai_review.py`.

## D20. Phase 6: the research workspace starts without the classic interface

Phase 6 starts with a measurement, and so does this slice. It is item 1 of Phase A in `architecture_and_multidisciplinary_strategy.md`: the classic interface is loaded when it is first opened, and the statistical libraries when an analysis first needs them. Nothing is rewritten in another language.

- **How it is measured.** `tools/startup_profile.py` (new) starts the launcher (`app.start`) in a fresh Python process on a page without a Flet client, in a new, empty data folder. It records:
  - each startup phase, in seconds from the launcher's first line;
  - the peak resident memory;
  - which heavy modules are imported by the time the start interface is ready.
  
  Five runs, one after the other, in this Linux container (4 CPUs, Python 3.12, Flet 1.1.2). The table gives the median, with the fastest and slowest run in brackets. The "before" runs used the same tool on a copy of `d0e1395`. These are not Windows numbers: a Windows start also pays for the Flet client and antivirus scanning, and its phases are in each computer's `startup.log`.
- **What the start waited for.** The launcher imported `research_app`, the classic interface, together with pandas, SciPy, statsmodels, pingouin, matplotlib and the classic screens. It built the classic interface, then the workspace. `python -X importtime` of the workspace build shows what it still imported without the classic interface:
  - `analysis_runs`, 1.1 s, with SciPy, statsmodels and pingouin, imported through `workspace_analyze` → `workspace_methods`;
  - `chart_studio`, 0.7 s, with matplotlib and SciPy, imported through `workspace_charts` and `chart_views`.

| Start | Workspace (or classic) shown | Peak memory | Imported by then |
|---|---:|---:|---|
| Research workspace, before (`d0e1395`) | 1.834 s [1.745–1.954] | 232.7 MiB [232.4–233.0] | pandas, SciPy, statsmodels, matplotlib, the classic interface |
| Research workspace, now | 0.500 s [0.479–0.557] | 88.2 MiB [88.0–88.5] | pandas |
| Classic interface as the start interface, before | 1.482 s [1.461–1.660] | 215.5 MiB | as before |
| Classic interface as the start interface, now | 1.589 s [1.474–1.636] | 215.3 MiB | unchanged (the ranges overlap) |

- **The start module.** `app.start_module` chooses it. `workspace_boot` (new) is the normal start. `research_app` starts when the classic interface is the start interface, either in Settings or for one run with `SRA_UI=classic`.
- **The classic interface is built the first time it is opened**, beside the workspace. Any way of opening it does this: *Classic interface*, the Settings and Help entries, or the import page's classic survey import. It is connected to the workspace as before (Stage 37): one dataset and one language. A dataset opened in the workspace goes to it, and its *Open the research workspace* returns to the same workspace. It is built once.
  - While it is built, the status line says *Opening the classic interface…*. In this container that takes 1.194 s [1.167–1.373]: the time the start used to spend on every launch.
  - If the build fails, the workspace stays on screen, the status line says so, and `startup.log` keeps the reason in a `classic_interface` line, as it does the time of a build that worked. The next click tries again. Two quick clicks build it once.
- **The workspace keeps its look while the classic interface is built.** The classic build updates the page five times: four from the survey screens and one from the navigation. A test found that each of these updates would have drawn the classic theme, background and padding around the workspace for a moment. The classic look is now kept aside and put on by `return_to_classic`.
- **Analysis and chart modules are imported on first use.** `lazy_module.OnFirstUse` imports `analysis_runs` when a method first runs, and `chart_studio` when a chart is first drawn. Every name is looked up on the module at each use, so the same functions run, and a test that patches the module patches what runs. No formula, seed, sample size, confirmation or output changed.
- **What moved, and where it is paid.**
  - The first analysis of a session imports `analysis_runs`: 1.1 s here. This happens in the analysis's worker thread (`asyncio.to_thread`), while the workspace shows the analysis as running.
  - A chart shown before any analysis in the session, for example from a reopened project, imports `chart_studio` on the interface thread: 0.7 s here. After an analysis it takes 0.07 s.
  - Nothing is imported in the background after the start. Concurrent imports of the same libraries from two threads were not worth their risk for this saving. If the Windows numbers show these waits matter, a background warm-up after the start is the next step.
- **Packaging.** `flet build` packages every module of the folder. `tools/check_packaged_ocr.py` now also requires `workspace_boot`, `lazy_module`, `chart_studio` and `chart_views` in the package, because they are imported by name.
- **Tests start as the launcher does.** The journeys' `Program` (`tests/test_stage37_shell_journeys.py`) and `tools/ux_metrics.py` use `app.start_module`. Both now write `startup.log` in their temporary folder (`SRA_LOG_DIR`).
- **Pinned by** `tests/test_sai_phase6.py`, 12 tests:
  - the start module for each choice;
  - a fresh-process start that imports neither the classic interface nor SciPy, statsmodels or matplotlib;
  - modules imported on first use;
  - the first open, its look, its language and its failure.
- **Windows evidence.** The Windows journeys read the program's `startup.log` and report it in `gui-e2e-result.json` (`startup_timings`) and in the job's log. They report each start's phases and each first open of the classic interface. The *startup-workspace* journey also records how long its first click on *Classic interface* took (`classic_first_open_seconds`). It now waits up to 120 s for the classic interface instead of 30 s, because that click does the work a start used to do, and a start is given 300 s. What the journey checks is unchanged.
- **Windows numbers.** Read from that evidence: the `startup.log` of the packaged program in the *gui-journeys* job, on a GitHub-hosted Windows runner. Each job starts the program 13 times. "Before" is the job of `95e7151`; "after" is the job of `c49f7c3`, which has the same code as `fee3c6b` and `49db6b6`. The time is when the workspace (or the classic interface) is shown, in seconds from the launcher's first line.

| Start on Windows (CI) | Before (`95e7151`) | After (`c49f7c3`) |
|---|---:|---:|
| Research workspace, the job's first start | 6.293 s | 1.607 s |
| Research workspace, the 11 later starts: median [range] | 2.646 s [2.436–3.011] | 1.430 s [1.369–1.527] |
| Classic interface as the start interface (one start) | 2.479 s | 3.756 s |
| First open of the classic interface from the workspace | built at every start | 2.568 s (2.335 s in the job of `bf1e6b0`) |

  - The workspace start is faster on Windows too, most of all the job's first start. Before, that start also imported the classic interface and the statistical libraries, for the first time in the job.
  - The classic interface as the start interface was slower in this job: 3.756 s instead of 2.479 s. Its import took 3.188 s instead of 2.084 s. A possible reason, not proven: the job's earlier starts no longer read the classic interface's modules, so this start was the first to read them, like the first start before. Each job has one such start. In this container the two are the same (1.482 s and 1.589 s, the ranges overlap). A second classic start in the same job would tell.
- **Not in this slice:** that second classic start; the background warm-up above; the other Phase A items (the CSV reader, hashing, partial page updates, `sai_core`).

## D21. Phase 6: the Data page builds only the view shown; a long dictionary comes in pages

The next Phase 6 item was the number of controls on long pages. Flet 1.1 compares the whole page on every `page.update()` (`ObjectPatch.from_diff`), and the status line calls it after each choice. So one click costs time in proportion to everything on the page. With the 98-variable master fixture the Data page had 5,044 controls; with 300 variables it had 14,740. Choosing one level then took 225 ms, and ticking the bulk confirmation 739 ms (harness, this container). cProfile puts that time in the page comparison, not in any statistics. The dictionary (6,628 controls at 300 variables) and the preview (7,847) were 14,475 of the 14,740 controls, and both were built even while hidden in another view (D14).

- **Only the view shown is built, for the two views that grow with the data.** *Variables* (the dictionary) and *Preview* (12 rows of every column, with the import options) are built while they are shown. *Scales*, *Prepare* and *Export* are small and stay on the page, hidden, as in D14. *Prepare* holds the preparation tools, which must stay on the page (Issue #80).
- **More than 50 variables: the dictionary shows 50 at a time.** This follows the adaptive UX specification (§3.5, "50 rows/page" with a search). Up to 50 variables, the dictionary is unchanged.
  - Above the rows: a search and which variables are shown (*Variables 51–98 of 98*; *Found 10 of 98; showing 1–10*). The search takes names, parts of names, `*` patterns and `first..last` ranges, as in the variable panels (`workspace_variables.filter_names`).
  - Below the rows: *Previous page · Page 1 of 2 · Next page*. A page read to its end leaves the eye there. A page change scrolls back to the top of the dictionary (`WorkspaceApp.scroll_to_key`).
- **The preview of a file with more than 50 columns shows 50 columns at a time** (*Columns 1–50 of 300*), with the same two buttons above its 12 rows.
- **The way to the levels still to confirm leads to their page.** The next step's *Review the variables*, the journey strip's *Variables* and the context bar's levels to confirm open the page with the first variable still to confirm, and clear the search. In the *Variables* view, the next step offers *Review the variables* when that variable is not among the rows shown: it is on another page, or the search hides it.
- **The confirmations are unchanged.** The bulk confirmation stays above the rows and still needs its tick. It still covers every variable, on every page, and a new line under it says so: *Confirming at once covers the variables on every page, not only those shown.* A page or a search sets no level. No statistic, formula or output changed.
- **Measured.** The harness (`tests/workspace_harness.py`) times each action from its handler to the end of its page update; nothing is drawn. One run of five samples each (median), in this container. Before is `31cb15c`; after is this change, run alternately with before on the same machine. The 13-column differences in choosing a level and switching views are within the spread of a few milliseconds between runs.

| Data page | 13 columns | 98 columns | 300 columns |
|---|---:|---:|---:|
| Controls on the page, *Variables* shown | 964 → 580 | 5,044 → 1,405 | 14,740 → 1,405 |
| Controls on the page, *Preview* shown | 965 → 653 | 5,045 → 1,619 | 14,741 → 1,619 |
| Open the Data page | 73 → 72 ms | 389 → 154 ms | 906 → 217 ms |
| Render the page again | 40 → 27 ms | 192 → 59 ms | 553 → 69 ms |
| Tick the bulk confirmation | 57 → 43 ms | 219 → 80 ms | 739 → 87 ms |
| Choose one variable's level | 22 → 27 ms | 75 → 27 ms | 225 → 27 ms |
| Switch *Preview* ↔ *Variables* | 57 → 61 ms | 263 → 114 ms | 991 → 121 ms |
| *Next page*; a search | — | 109 ms; 96 ms | 87 ms; 87 ms |

  The benchmark suite (`docs/product/sai/benchmarks/run_stage37_benchmarks.py --suite flet`) gives the same picture. At 13, 98 and 300 columns the page had 964, 5,044 and 14,740 controls and rendered again in a median 35.2, 171.9 and 476.1 ms before. It now has 580, 1,405 and 1,405 controls and renders in 25.9, 54.1 and 81.2 ms.
- **Interactions** (`tools/ux_metrics.py`, the Stage 37 recording; the scroll is an estimate):
  - T2, confirm the levels of the 98 variables, reads both pages: 5 interactions instead of 4, and about 7,664 px of scrolling instead of about 10,448 px. The added interaction is *Next page*. The page size is the specification's 50; with it, T2 pays one click.
  - T3 scrolls about 4,507 px instead of about 7,145 px: the score's level is confirmed on page 2, reached from the next step.
  - The other eight tasks are unchanged. The mandatory confirmations are still counted: `data-accept-confirm` in T2 and `design-confirm-one_construct` in T3.
- **Seen in a browser.** The `data-master` scenario (98 variables) was served as a Flet web page and driven in Chromium. Above the rows were the search and *Variables 1–50 of 98*. Below them were the two buttons. After *Next page* the page was back at the top of the dictionary, with *Variables 51–98 of 98*. The screenshots were for this check and are not in the repository.
- **Tests changed with the design.**
  - `tests/test_sai_phase3.DataViewTests.test_one_view_at_a_time_and_nothing_is_removed` asserted that every view's parts stay on the page while another view is shown (D14). It now asserts three things. Each view has all its parts whenever it is shown. The three small views stay on the page, hidden. The dictionary and the preview are empty while hidden.
  - `tests/test_stage37_variable_panel.VariablePickerJourneyTests.test_the_walk` now opens the *Scales* view before the scales register, as the Windows driver does (`data_view(gui, "scales")`). Before, the harness clicked into the hidden view. Its assertion is unchanged: the journey's search field is the only field with that label.
  - `tests/test_locale_audit.TranslatedScreensTests.test_import_options_in_russian_and_unchanged_in_english` and `tests/test_stage37_export_ui.DataExportTests.test_an_spss_file_opens_with_its_labels_and_its_missing_option` now open the *Preview* view before the import options, which are in it. Before, they read and changed the options in the hidden view, where a person cannot reach them. Their assertions are unchanged. The full suite on `993a622` found these two (1 failure, 1 error); the run of affected modules before that commit had not included them.
  - In `tools/ux_metrics.py`, T2 reads every page. The meter now follows a scroll the program asks for without a navigation (`WorkspaceApp.scroll_to_key`), as it already followed a navigation's.
- **Pinned by** `tests/test_sai_phase6.DataPageInPagesTests`, 11 tests:
  - no pages up to 50 variables, and pages of 50 above that, with the scroll back to the first row;
  - the search above the rows and the pages below them;
  - names, patterns, ranges and no match;
  - a level chosen on page 2 belongs to that variable;
  - the bulk confirmation needs its tick and covers every page;
  - the way to the first level still to confirm;
  - the two views built only while shown, with the same number of controls at 120 and 300 variables;
  - the preview's pages of columns;
  - another dataset opens at page 1 without a search;
  - the Latvian and Russian texts.
  
  `tests/test_stage37_ux_metrics` checks that T2 read 2 pages.
- **Not in this slice:**
  - Windows timings for this change: the Windows journeys do not time the Data page;
  - the specification's filter chips (*All | Numeric | Categorical | Missing >5%*);
  - a bulk confirmation that stays in view (T2 still scrolls about 2,264 px back up to tick it);
  - other long pages, partial page updates, `sai_core`.

## D22. Phase 6: the dictionary's filters; *To confirm* lists the levels still to confirm

Since D21 a dictionary of more than 50 variables is shown 50 at a time. The way to the levels still to confirm led to the page with the first of them, and the others could be on any page. The adaptive UX specification (§3.5) asks for filter chips above the rows: *All | Numeric | Categorical | Missing >5%*.

- **Filters between the search and the rows**, in a dictionary of pages: *All (120) · To confirm (120) · Numbers (108) · Text (12) · Missing over 5% (18)*. Each says how many variables it lists. Up to 50 variables the one table is unchanged, without filters.
- **No filter is a measurement level.** *Numeric | Categorical* would show the program's suggested level as a fact of the variable, while the level is the researcher's to confirm. The filters list facts of the file instead: how a column is stored (*Numbers*, *Text*), its share of missing values, and what is still to confirm. *Missing over 5%* lists the variables with more than 5% of the rows missing; exactly 5% is not listed.
- ***To confirm* keeps the rows it listed.** A variable confirmed while the list is shown stays in it until another filter is chosen, and a line under the filters says so. If confirmed rows left the list, the rows after them would move up, and the next page would skip one row per confirmation. The count on the chip is what is still to confirm (*To confirm (117)*). A variable that waits for its level later, such as a new score from *Prepare*, joins the list at its place in the data.
- **The way to the levels still to confirm opens *To confirm*.** The next step's *Review the variables*, the journey strip's *Variables* and the context bar's levels to confirm show it from its first page, with the search cleared. D21 showed the page with the first of them. The next step still offers *Review the variables* when the first variable still to confirm is not among the rows shown.
- **The search looks within the filter's list.** Ranges keep the data's order. The line above the rows says what is shown (*Found 12 of 120; showing 1–12*). A filter with no variable says *No variable is in this list.*
- **The confirmations are unchanged.** No filter or search sets a level. The bulk confirmation still needs its tick and still covers every variable, on every page, whatever the filter; its line has said so since D21. No statistic, formula or output changed.
- **Texts:** 8 new keys in English, Latvian and Russian (`DRAFT_TEXTS.md`, *Phase 6 — the dictionary's filters (D22)*). The Latvian and Russian texts are drafts; no native speaker has reviewed them.
- **Measured** in the harness, in this container. Before is `89c920f`, run alternately with this change: two runs, each the median of five samples.
  - Controls with *Variables* shown: 1,405 → 1,414 at 98 and at 300 columns; 1,415 with *To confirm* and its line.
  - Choosing a level: 26–27 ms before and after, also within *To confirm*.
  - Choosing a filter: 86–102 ms, about as long as *Next page* (D21). Both build the 50 rows again.
  - Opening the page and rendering it again: within the spread between runs.
- **Interactions** (`tools/ux_metrics.py`, the Stage 37 recording; the scroll is an estimate):
  - T3, score a 20-item scale and confirm its level: 15 interactions, as before, and about 1,941 px of scrolling instead of about 4,507 px. *Review the variables* lists the new score alone, at the top, instead of opening the page it is on.
  - T2, the 98 levels: 5 interactions, as before, and about 7,850 px instead of about 7,664 px. The filters' row is above the rows of both pages it reads. T2 chooses no filter: every level is still to confirm, and it reads them all.
  - The other eight tasks are unchanged. Novice scrolling in all: about 13,691 px instead of about 16,071 px.
- **Seen in a browser.** The `data-master` scenario (98 variables) was served as a Flet web page and driven in Chromium. Under the search were *Show* and *All (98) · To confirm (98) · Numbers (97) · Text (1) · Missing over 5% (0)*, then *Variables 1–50 of 98*. *Numbers* and *Text* are the words of the dictionary's *Stored as* column. After a click on *To confirm (98)*, the chip was marked as chosen, and the line under the filters and *Found 98 of 98; showing 1–50* were shown. The screenshots were for this check and are not in the repository.
- **Tests changed with the design.** `tests/test_sai_phase6.DataPageInPagesTests.test_the_review_step_shows_the_page_of_the_first_level_to_confirm` (D21) is now `test_the_review_step_lists_the_levels_still_to_confirm`. The same three ways in now show *To confirm*. With the first 60 of 120 levels confirmed, the rows are `var_060` to `var_109` and the line says *Found 60 of 120; showing 1–50*; D21 showed page 2, from `var_050`. `test_up_to_fifty_variables_are_one_table_without_pages` also asserts that there are no filters.
- **Pinned by** `tests/test_sai_phase6.DictionaryFilterTests`, 8 tests on synthetic data:
  - the five filters with their counts, and the rows each lists (5% missing is not over 5%);
  - *To confirm* keeps its rows while they are confirmed, its next page starts where the first ended, and chosen again it lists what is left;
  - a variable added while *To confirm* is shown is in the list, and the next step lists it alone;
  - the search within a filter, with a pattern and a range;
  - a filter with no variable says so;
  - no filter sets a level, and the bulk confirmation covers every variable;
  - another dataset opens with *All*;
  - the Latvian and Russian labels.
- **Not in this slice:**
  - a bulk confirmation that stays in view (T2 still scrolls back up to tick it);
  - filters for the preview's columns;
  - the filters on Windows: the Windows journeys choose no filter. They confirm the levels with the bulk confirmation, above the rows, and the journey strip's *Variables* still finds the dictionary;
  - a native speaker's review of the Latvian and Russian texts.

## D23. Phase 6: the bulk confirmation of a dictionary in pages stays in view

Since D21 the bulk confirmation of a dictionary in pages was above its rows. A researcher who checks the suggestions of 98 variables reads two pages and then goes back up to the tick and the button: in the Stage 37 recording, T2 scrolled about 2,264 px back up. The adaptive UX specification asks for a bulk confirmation bar that stays in view (§3.5, and its table of confirmations: "Top sticky Bulk Confirmation Bar on Data page").

- **In a dictionary in pages (more than 50 variables), while a level is still to confirm, the bulk confirmation is in a bar below the page.** The bar stays in view while the rows are read, on every page and with any filter or search. It holds the same tick (*I checked these levels against the questionnaire or codebook*), the same button and the same lines: why the button is disabled, and that it covers every page. The project's next step stays under it.
- **Below the page, not above it.** The workspace already keeps a page's main actions on screen below the scrolling content: the import review and the project's next step. A page of the dictionary read to its end leaves the eye at the bottom, where its pages are (D21). A bar above the page would sit above the page's title and views, away from the rows it acts on.
- **The card above the rows keeps the explanation** (*Choose each variable's level … Or, after checking the suggestions …, confirm all remaining ones at once.*) and says where the tick and the button are: *The tick and the button for this are in the bar at the bottom of the window, which stays in view while you read the rows.*
- **When no level is left to confirm, the bar goes.** The card shows the block again, with the disabled button and *Every variable already has a confirmed level.* A level set back to *Not confirmed* brings the bar back. These are the only level choices that render the page again; other choices still render nothing (D21).
- **After the bulk confirmation from the bar, the page goes back to its top.** There the next step says what is done (*All 98 variables have a confirmed measurement level.*) and what follows, and the keyboard focus goes to its button, *Choose an analysis*: the button that had the focus is gone with the bar.
- **Up to 50 variables nothing changed:** the bulk confirmation stays above the rows (audit N5).
- **The confirmation is unchanged.** The button still needs the tick, which records the check against the questionnaire or codebook, and still covers every variable on every page. No statistic, formula or output changed.
- **Measured** in the harness, in this container. Before is `3bc28e9`, run alternately with this change: three runs, each the median of five samples.
  - With 98 and with 300 variables the page has 1,418 controls instead of 1,414, 7 of them in the bar.
  - Opening the page, rendering it again, choosing a level and ticking the bulk confirmation take as long as before, within the spread between runs. For example, ticking at 300 variables: 85 ms, before 90 ms.
- **Interactions** (`tools/ux_metrics.py`, the Stage 37 recording; the scroll is an estimate):
  - **The estimate changed.** It now takes the bars pinned below a page (the project's next step, and now the bulk confirmation) out of the window's height; before, it left them out. With the new estimate, `3bc28e9` gives T2 about 8,018 px instead of 7,850, and the novice tasks about 14,491 px instead of 13,691. The numbers below all use the new estimate.
  - T2, the 98 levels: 5 interactions, as before, and about 5,684 px instead of about 8,018 px. The tick and the button are in view at the end of page 2.
  - T3: 15 interactions, as before, and about 1,994 px instead of about 2,069 px. It starts at the top of the page, where T2's bulk confirmation left it.
  - The other eight tasks are unchanged. Novice scrolling in all: about 12,082 px instead of about 14,491 px.
- **Seen in a browser.** The `data-master` scenario (98 variables) was served as a Flet web page and driven in Chromium.
  - With the page scrolled about 3,000 px down, the bar was at the bottom of the window: the tick, the button, *Tick the box first…* and *Confirming at once covers the variables on every page…*.
  - After the tick and the button, the page was at its top with *Next: choose an analysis* and *All 98 variables have a confirmed measurement level.* The keyboard focus was on *Choose an analysis*, and the status line said *98 levels confirmed from suggestions.*
  - The tick and the button take two lines in the bar, as they did above the rows. With its two lines of text the bar is about 150 px high in a 1440 × 900 window.
  - The screenshots were for this check and are not in the repository.
- **Tests changed with the design.** `tests/test_sai_phase6.DataPageInPagesTests.test_the_pages_are_below_the_rows_and_the_search_above_them` (D21) asserted the order of the tick, the search, the rows and the pages in the view. While a level is left, the tick is now in the bar. The test asserts the order of the line that says where it is, the search, the rows and the pages, and that the tick is in the bar.
- **Pinned by** `tests/test_sai_phase6.BulkConfirmationInViewTests`, 6 tests:
  - up to 50 variables, the block stays above the rows, without a bar;
  - in pages, the bar holds the tick, the button and the reason below the page, also on another page and with a filter and a search; another view has no bar;
  - the bar's button needs the tick and covers every page. Then the page goes to its top and the focus to the next step's button, the bar goes, and the card says no level is left;
  - the last level confirmed by hand takes the bar away, and a level set back to *Not confirmed* brings it back;
  - the bar is above the project's next step;
  - the Latvian and Russian texts.
- **Windows.** The journey that confirms the 98 levels (*variable-picker*) looks for the tick by its name and scrolls until it finds it; it now finds it in the bar. The other journeys confirm the levels of smaller files, where nothing changed. Only a comment changed in the driver.
- **Not in this slice:**
  - the specification's keyboard shortcut for the bulk confirmation (`Ctrl+Shift+C`);
  - the tick and the button on one line;
  - the bar on Windows, with Narrator.

## D24. Phase 6: a result's *Tables* view is built only while it is shown

In the Stage 37 recording, the largest page of each kind is now the Results page: 3,651–3,687 controls, against 1,494 for the Data page (after D21–D23), 545 for Settings and 524 for Analyze. In T3 (*define and score one 20-item scale, check its reliability*), 3,258 of the Results page's 3,651 controls are in the result's *Tables* view: the 282 verified estimates, folded (D16), and the item tables. The view is hidden while the summary is shown, which is how a result opens (D12). Flet 1.1 compares the whole page on every update (D21), and every click that renders the Results page builds all of it again.

- **The *Tables* view is built only while it is shown**, as the Data page's dictionary and preview are (D21). It holds the verified estimates and the method's own tables.
- **Built in every view, as before:** the other views (*Summary*, *Checks*, *Report text*, *Provenance*), and the interpretation, the AI panel and the exports below them. The *Tables* view is always offered, also for a result without a table, where it says so.
- **Unchanged:**
  - the tables themselves: the same rows, numbers, notes and order, and the long list of verified estimates still folded (D16);
  - the Word and text reports;
  - the Expert presentation, which opens a new result at its tables (D17);
  - the chips that name the unconfirmed checks and the cautions on every other view.
- **Nothing is computed again** when a view is opened, and no statistic, formula or output changed.
- **Measured** in the harness, in this container. Before is `7112ae0`, run alternately with this change: three runs, each the median of five renders.

  | Results page in the summary view | Controls | One render |
  |---|---|---|
  | T3 (one 20-item scale) | 394 instead of 3,651 | 39–45 ms instead of 113–180 ms |
  | T7 (every result after a restart) | 415 instead of 3,672 | about 27 ms instead of 102–120 ms |
  | T10 (four reliability results) | 430 instead of 3,687 | about 28 ms instead of 103–116 ms |

  The *Tables* view has the same controls as before, and a render there takes as long, within the spread between runs (100–180 ms).
- **Interactions:** the Stage 37 recording gives the same numbers as `7112ae0` (novice 52 interactions and about 12,082 px of scrolling; supervisor 20 and about 6,047 px).
- **Seen in a browser.** The `results` scenario (a Mann–Whitney test) was served as a Flet web page and driven in Chromium.
  - In the summary view, no table was in the page's accessibility tree.
  - After a click on *Tables*, the page showed *Table 1* with the column header *Parameter* and its verified estimates: N = 32, the test statistic 139.500 with p = .668, and the rank-biserial r .090.
  - The screenshots were for this check and are not in the repository.
- **Windows.** UI Automation sees only what is shown, so the journeys that read the tables already open the *Tables* view first (`result_view(gui, "tables")`). Nothing changed in the driver.
- **Tests changed with the design.** The harness reads hidden controls; a person cannot. 15 tests in 6 modules read the tables while another view was shown: 18 failures, counting subtests. Each now opens the *Tables* view first, as a person and the Windows journey do, and keeps its assertions:
  - `tests/test_sai_phase3.ResultViewTests.test_one_view_at_a_time_and_nothing_is_removed` asserts every view's sections whenever that view is shown, and an empty *Tables* view while another is shown, as D21 changed the Data page's test;
  - `tests/test_stage368_acceptance.PsychometricsJourneyTests.test_scale_check_shows_what_the_driver_computes_and_totals_get_no_coefficient` reads the verified estimates and the item table in the *Tables* view;
  - `tests/test_stage368_ai_gate` reads the result's table in its view:
    - in `assert_recovered`, the result intact after a failed AI request (6 tests, 9 failures with subtests);
    - after a hostile reply, every validated value on screen (Gate 10);
    - the analysis and reports without AI;
  - `tests/test_workspace_assistant`: two tests read the result's table after an AI request;
  - `tests/test_workspace_disclosure.PrimaryResultTests.test_the_figure_follows_the_summary_before_estimates_and_tables` asserts the summary view's three parts in order, then all four with the *Tables* view;
  - `tests/test_workspace_journeys`: two journeys read the tables in their view. The view switch is not counted as a research decision; the decision count is asserted before it.
- **Pinned by** `tests/test_sai_phase6.ResultTablesWhileShownTests`, 3 tests. Two of them fail on `7112ae0`.
  - No table while another view is shown, and every verified estimate, one row each, while the *Tables* view is. Opening a view computes nothing again.
  - The Expert presentation opens a new result at its tables.
  - From the *Tables* view, the chip that names the unconfirmed checks opens *Checks*.
- **Not in this slice:**
  - The long list of verified estimates, folded in the *Tables* view, is still built while folded: 2,555 of the view's 3,258 controls in T3. Building it when the fold opens would need the page to render as it opens.
  - Other pages: Settings (545 controls) and Analyze (524).

## D25. *SAI* is a temporary internal codename; the product's name is written in one place

On 2026-12-21 the owner reported that a competing statistics program is named *SAI Statistics* (SAI Bilişim, Gaziantep, Türkiye: saistatistics.com, github.com/saibilisim/sai-statistics), and asked that *SAI* be treated as a temporary internal codename until the owner approves a distinct public name.

- **The evidence**, read on 2026-12-21 from the program's website, its repository's README and its TRADEMARK.md:
  - its optional AI assistant is itself called "SAI";
  - its trademark policy names "SAI Statistics", "SAI Bilişim" and its logo and icon as trademarks of SAI Bilişim, and asks that they, "or a confusingly similar name", not be used as a product, company or domain name without written permission.
  - Whether these marks are registered, and where, was not checked. No legal conclusion is drawn here: the public name and trademark clearance (Q5) are the owner's decisions.
- **Deferred:** no irreversible public step under the SAI name until the owner approves a public name: no public release, tag or GitHub Release, store listing, update-channel entry, domain or trademark filing. Previews stay unsigned CI artifacts behind GitHub sign-in, as before. The installer already names the program *Statistical Research Assistant* (`AppName`, `AppPublisher`, shortcuts and the Windows apps list), and keeps doing so.
- **The name is written once**, in `app_identity.py`: `PRODUCT`, `PRODUCT_LONG` and `DISPLAY_NAME` (built from the two). Every visible name reads them:
  - the texts: `workspace_text` writes `{product}` where the name goes and fills it in once, when the module loads (`_name_the_product`). *About SAI*, the former-name note and the newer-review message are such texts. `app.name` and `app.long_name` are the two names themselves;
  - the start screen: its title is `app_identity.PRODUCT`, and `app.SPLASH_TEXT` keeps only the three translated texts;
  - the exports: the codebook's *Program* row, the R syntax header, the report note (Word) and the APA figure's *Software* field;
  - three messages that name the program (`data_loader`, `supervisor_review`, `project_store`);
  - the tools: the brand images' generator (the SVG title and the name on the installer's side panel), the Windows driver's window titles, and the locale audit's names that stay the same in every language.
- **Nothing visible changed today.** All 1,995 texts were compared in English, Latvian and Russian before and after the change, and none differs. The committed brand images are still what the generator draws (`tests/test_sai_brand.py`).
- **Kept, whatever the name:**
  - the identifiers: `NAME`, `APP_ID`, the installer's `AppId` (`INSTALLER_APP_ID`), `MUTEX`, `REPOSITORY` and the update endpoints;
  - the data folders and the project formats;
  - the `.sav` export mark `SAI export`, a format marker in files already written. A rename would add a new mark beside it in `data_loader.SAV_EXPORT_MARKS`, as the former name's mark was kept;
  - the brand files' names (`sai-mark-*.png`, `sai.ico`), the mark, the design tokens and the visual references.
- **A rename changes:**
  1. `PRODUCT` and `PRODUCT_LONG` in `app_identity.py`;
  2. the two startup messages in `pyproject.toml` (`[tool.flet.boot_screen.flet]`), which a test requires to match;
  3. the brand images, redrawn with `tools/make_brand_assets.py`;
  4. the tests and documents that state today's name (`tests/test_sai_brand.py`, `docs/product/sai/`).
  - In Latvian and Russian the name is inserted as it is written ("Par {product}", "О программе {product}"). That suits an acronym; a name that declines would need its texts reviewed by a native speaker.
- **The competitor** is in the competitive analysis: an addendum to §6 of `independent_product_ux_audit.md`, with the facts above and the product's own differentiation, the complete research lifecycle. Nothing of its code, images or branding was copied.
- **Notes** at the top of `docs/product/sai/README.md` and of the brand specification say that *SAI* is an internal codename; their text is preserved as written.
- **Pinned by** `tests/test_product_identity.py`, 5 tests. Three of them fail on `99d89b7`.
  - Application modules write the name only in `app_identity.py` (string constants, docstrings aside). The `.sav` export mark is the only exception, and it is still recognised.
  - The build's startup messages are made of the names; `DISPLAY_NAME` is made of the two.
  - A rename, simulated in a fresh interpreter, reaches the texts in all three languages, *About*, the R syntax header, the report note and the brand image's title, and no text still says *SAI*.
- **Tests changed with the design:** `tests/test_sai_brand.ExportProvenanceTests.test_reports_syntax_tables_and_figures_name_sai` read the raw templates, which now hold `{product}`. It now fills them in as the program does and asserts the same literal names (`SAI 1.0.0 (apefo.ltd)`, `# R syntax written by SAI 1.0.0 (Scientific Analysis Interface)`).
- **Not in this slice (owner):** the public name; trademark clearance; renaming the brand files or redrawing the mark.

## D26. Phase 6: the folded list of verified estimates is built when it opens

After D24, the largest Results page is a result's *Tables* view: in T3 (one 20-item scale) it has 3,258 controls, of which 2,555 are the verified estimates folded above the item table (D16). The fold was closed, and its rows were built all the same.

- **The rows are built when the fold opens.** Opening it renders the page again with them. A page sent to the client is frozen (Issue #80), so the rows cannot be added to the shown fold in place. Closing it renders nothing; the rows go at the next render.
- **While it is closed** the fold shows what it did: *Table 1*, the title *… : verified estimates* and the row count.
- **Unchanged:**
  - the rows themselves: every verified estimate, one row each, in the same order, with the same notes;
  - the Expert presentation, which shows the list as an open table (D17), and a short list (30 rows or fewer), which is never folded;
  - an opened fold stays open across renders and views, as before;
  - the other folds of the workspace: they are given their children, as before (`wc.expansion` builds lazily only with `build`);
  - the Word and text reports. Nothing is computed again when the fold opens, and no statistic changed.
- **Measured** in the harness, in this container. Before is `20aa465`, run alternately with this change: three runs, each the median of five renders.

  | Results page, *Tables* view, the fold closed | Controls | One render |
  |---|---|---|
  | T3 (one 20-item scale) | 1,101 instead of 3,651 | 48–51 ms instead of 103–106 ms |
  | T7 (every result after a restart) | 1,122 instead of 3,672 | 40–44 ms instead of 93–99 ms |
  | T10 (four reliability results) | 1,137 instead of 3,687 | 41–43 ms instead of 98–101 ms |

  With the fold open, the page has the same controls as before, and a render takes as long, within the spread between runs (95–121 ms). Opening the fold is that render.
- **Interactions:** the Stage 37 recording gives the same numbers as `20aa465`: all 440 values, interactions and scrolling included.
- **Seen in a browser.** An item analysis of the synthetic 10-item scale was served as a Flet web page (a setup for this check, not committed) and driven in Chromium.
  - Closed, the fold showed *Table 1*, its title and *145 rows*. The page had no *Parameter* column header, and *Table 2*, the item table, followed.
  - After a click on the fold, its table was shown in place, with the column header *Parameter* and its rows in order: Cronbach's α 0.57 [0.47, 0.65], McDonald's ω total 0.71, *Mean: ZEP01* 3.03.
  - The screenshots were for this check and are not in the repository.
- **Windows.** The journeys open the fold before they read it (`open_verified_estimates`), and wait up to 6 s for its rows, in three attempts. Nothing changed in the driver.
- **Tests changed with the design.** The harness reads controls a person cannot see. Two tests read the rows of a closed fold; each now opens it first, as a person and the Windows journey do, and its assertions are unchanged:
  - `tests/test_sai_phase3.LongEstimatesTests.test_a_scales_verified_estimates_are_folded_above_its_item_table`;
  - `tests/test_stage368_acceptance` (the psychometrics journey reads the row α if item deleted).
  - The harness has `Workspace.expand(data, value)`, which opens or closes a section as the client does (Flet 1.1 sends a boolean).
- **Pinned by** `tests/test_sai_phase6.FoldedEstimatesWhenOpenTests`, 3 tests. Two of them fail on `20aa465`.
  - The rows are not built while the fold is closed, its count and title are shown, and opening it renders every verified estimate, one row each, in order. Closing it and a render drop them; nothing is computed again.
  - An opened fold stays open, with its rows, across renders and views.
  - `wc.expansion`: with `build`, opening calls `on_open` and closing does not; with its children given, a section is built as before.
- **Not in this slice:** the Settings page (545 controls) and the Analyze page (524).

## D27. Phase 6: a second classic start in the same Windows job

D20 left a question open: in the *gui-journeys* job after D20, the one start with the classic interface as the start interface took 3.756 s instead of 2.479 s. A possible reason, not proven, is that it was the first start of the job to read the classic interface's modules, since the workspace starts no longer import them.

- **The *startup-workspace* journey starts the classic interface twice** (`tools/windows_gui_e2e.py`): "the next start opens the classic interface", then "and again: a second classic start in the same job". If the second start is as fast as the classic starts before D20, the first one paid for reading the modules once.
- **Both starts are timed** by the driver, from the start to the classic Home's *Open the research workspace*. The journey report has them as `classic_start_seconds`; `startup.log` in the job's artifacts has the launcher's own phase times, as D20 read them.
- **Nothing else changed:** the journey's checks, the program and its start. The program is started once more in the job.
- **Run here:** the 15 test modules that import the driver, 254 tests, all passed. The journey itself runs only on Windows, in the CI of PR #82; its numbers are recorded when that CI is read.
- **The result** (the CI of `3f5b8da`, and later of `b06154e`, each read once; the launcher's own times). The second start is as slow as the first, so the supposed reason was wrong: the classic start is slower since D20 for another reason, which is open.

  | Job | First classic start | Second classic start | The workspace's starts |
  |---|---|---|---|
  | gui-journeys | 3.363 s | 3.352 s | 1.225–1.688 s |
  | installer, the installed program | 3.770 s | 3.657 s | 1.327–1.499 s |
  | gui-journeys, `b06154e` (a slower runner) | 4.492 s | 4.153 s | 1.479–2.001 s |
  | installer, `b06154e` | 3.807 s | 3.687 s | 1.308–1.518 s |

## D28. Phase 6: a large file's numbers are read faster

Opening a file turns each text column that holds numbers into numbers (`data_loader._convert_numeric`). In a synthetic questionnaire of 20,000 rows and 56 columns (3.7 MB) that was most of the reading. Each value was tried against up to six patterns, each pattern was looked up again at every call, and a column that converted was parsed twice.

- **The patterns are compiled once, and each distinct text is parsed once per column** (a Likert item has five). A converted column is not parsed a second time.
- **Unchanged:** what is read as a number and how, in every decimal style; what stays text (codes with leading zeros, percentages, ambiguous groups, mixed columns); the warnings, and their order; missing values, in their own rows. No statistic changed.
- **Measured** in this container, the reader alone. Before is `20aa465`, run alternately with this change: two rounds, each the median of five reads of a synthetic CSV with 56 columns.

  | Rows | Before | Now |
  |---|---|---|
  | 500 | 0.13 s | 0.04 s |
  | 5,000 | 1.19–1.20 s | 0.25–0.26 s |
  | 20,000 | 4.76–4.87 s | 0.92–1.06 s |

  The whole import in the workspace, with its first Data page, takes 1.92–2.11 s instead of 5.85–6.17 s for the 20,000 rows (harness; two alternating rounds, each the median of three; the import tests were running at the same time). For an ordinary questionnaire of a few hundred rows the difference is about a tenth of a second.
- **Compared with the reader before it** (`20aa465`), by a script that is not committed. Nothing differed:
  - 902,736 pairs of a text and a decimal style: signs, groups, exponents, no-break spaces, percentages, digits of other scripts, and random strings;
  - 9,000 random tables, each in one of three styles: blanks, codes with leading zeros, booleans, dates and mixed columns;
  - the files timed above, and four small ones with European, US and ambiguous formats: the same values, types, warnings and converted columns.
- **Pinned by** `tests/test_sai_phase6.NumberConversionOnceTests`, 3 tests. One fails on `20aa465` (3,000 parses instead of 5). The other two pass there too: they pin what the reader accepted before the change.
- **Not in this slice:** the Data page works out what an .xlsx export would change at every import and every change of the data, although its *Export* view is not shown. Under the profiler that is about a quarter of what is left of the 20,000-row import. Reading an .xlsx file uses the same conversion; it was not timed.

## D29. The Research Handbook: one source, read beside the work

**What was asked:** an integrated, searchable, offline handbook in three languages, a PDF manual from the same versioned source, no duplicate manuals.

**What was there.** `statistical_guide.py` explains about 40 terms under a result, and Help lists shortcuts, privacy and the interfaces. Nothing said which method answers a question, how a scale is scored, how a result is written, or how SPSS menus map to the program. The terms are reused as the glossary, not copied; five words the articles use (degrees of freedom, residual, rank, bootstrap, construct) are added to them in the manifest.

**Decisions**

- **The source is text files in the repository** (`handbook/`), one per article and language, in a strict part of Markdown with its own small parser. No new runtime dependency, readable on GitHub, and a mistake is an error in the tests.
- **No statistic is typed.** The examples use one synthetic study; `tools/handbook_values.py` computes every number with the program's engine, the text names it, and the tests compute it again.
- **Search is the research library's**, without its database: the same stems for English, Latvian and Russian, BM25 over the sections, titles and keywords counting more. An article that explains comes before a tutorial that uses it.
- **It is part of Help, not a seventh item of the sidebar.** F1 leads to it. Each page has one link beside its title to the article about what is on screen: the recommended method, the open form's method, the method of the result, the view of the Data page. Where the Handbook has no article there is no link.
- **The article opens beside the page** when the window has room for both (the page keeps at least 640 px), because the steps of a tutorial are useless on a page of their own. The pane keeps its scroll position while the work goes on: it is rebuilt only when what it shows changes. Flet chooses the columns of a `ResponsiveRow` by the window's width, so the rows of a page beside the pane get their limits moved by the pane's width. In a narrow window the article opens as a page and *Back* returns to the work as it was left.
- **Links in a sentence are repeated as buttons** at the end of the article: Flutter gives a link inside selectable text no keyboard focus.
- **The PDF is printed by Chromium** through Playwright, which the browser checks already use. ReportLab was the other candidate: a new development dependency, and no tags for screen readers. The PDF has an outline, tags, a language, page numbers beside every link, and the digest of its source; two builds give the same bytes. The fonts are cut from Source Serif 4, Source Sans 3 and Source Code Pro and renamed, as their licence asks.
- **The latest text wins over the PDF by test**, not by discipline: a test compares the digest on the manual's second page with the source.
- **LV and RU are drafts**, and say so on every page of the Handbook and in the manuals.

**Found while doing the tutorials with the program's own controls** (`TutorialTests`), and corrected before the first version: the text called the reversed item `stress_4_r`, the program names it `stress_4_reverse`; the hypothesis tutorial left out *Save plan version*, without which no hypothesis exists; the pairwise comparisons were not said to be under *Tables*.

**Not in this slice:** diagrams and screenshots in the articles; a native review; Narrator.

## D30. A file weighted in SPSS says so; other SPSS files are refused with the reason

- **The defect.** SPSS stores *Weight Cases* in the header of a `.sav` file. pyreadstat does not report it, so the program opened such a file without a word. Its unweighted results then differ from SPSS output, and nothing on screen explains why.
- **The change.** `data_loader._sav_weight` reads the place of the weight variable from the header and finds its name in the dictionary (texts take several places). The Data page shows a warning above the next step, in three languages; the import diagnostics say it too. The program still has no weighted analysis: it says so instead of being silent.
- **`.por`, `.sps`, `.spv`** are refused as before, now with the reason and the way out. pyreadstat could read `.por`, but it turns user-missing codes into empty cells and returns no declaration of them, so a study would lose the difference between *refused* and *not asked* (measured on a file written by PSPP 2.0.0). Syntax is never run, not even in part.
- **Pinned by** `tests/test_spss_interoperability.py`, 11 tests; 10 of their cases fail before the change. Checked on files written by PSPP with `WEIGHT BY`, not on a file from IBM SPSS.
- The whole picture: `docs/SPSS_INTEROPERABILITY.md`.

## D31. Academic requirements are an inventory now, profiles later

- **Evidence only.** 14 public documents of LU, RSU, RTU and DU, read on 2026-12-22 from the universities' own sites; 54 rules, each with its clause or page, the date of the document and whom it is for. Three documents could not be read and are listed as such.
- **Level matters.** General regulations hardly speak of statistics (RSU's clause 24 is the exception); among the documents read, the detailed rules are in the guides of the psychology programmes of RSU and DU. So a profile is of a *programme*, layered on its faculty and university. A specific document adds to a general one and never silently replaces its value.
- **The strength of a rule is kept with it** (`terms`): *usually*, *preferably*, an exception, or a value seen only in an example. A checklist may therefore never say *not met*.
- **A profile will never touch the statistics**: no method, option, confirmation or result. It changes the look of a report and reminds. It is off until chosen, and each value shows its source.
- **No endorsement is claimed or suggested**, and no acceptance is promised.
- Design, gaps and order of work: `docs/ACADEMIC_REQUIREMENTS.md`. No profile is built; of the settings, the number style exists without one (D34).

## D32. Architecture: Python stays; Rust only where a measurement asks for it (owner)

- The application is not rewritten in Rust at this stage. The validated Python engine is kept.
- A Rust extension is considered only for a measured bottleneck in which a hybrid gives a demonstrable benefit (gate 2 of the strategy document). It would replace one function behind the present tests, not a layer.
- The desktop and browser strategy, work on the researcher's own computer and the compatibility of existing projects do not change.

## D33. The product is a statistical research workspace, not a psychology program (owner)

- Core positioning: *From hypothesis to evidence.* Markets: Latvia, then the Baltic countries, then Europe. Audiences: students, supervisors, researchers, universities, marketing professionals and business analysts. `ROADMAP.md` opens with it.
- The name question stays open (D25). `ROADMAP.md` no longer names a candidate: the candidates change, none has been cleared, and the repository is public.
- The product website is a separate project with its own repository and pipeline. This repository holds only its plan.

## D34. The report writes numbers as its language does

**The need.** Latvian and Russian write `p = 0,013`; the program wrote `p = .013` in every language, as APA does in English. The psychology guides of RSU and DU ask for the comma and the zero before it. A student had to change every number of the Word report by hand and could not change those inside the figures.

**Decisions**

- **It is a setting of the report** (*Reports* → *Numbers in the report*), kept with the project, and until the researcher chooses, it is what the report's language usually has: a comma in Latvian and Russian, a point in English. This is the spelling of a language, not the rule of one university, so it needs no profile (D31). An existing project with a Latvian or Russian report gets the comma at its next export; the setting stands beside the language, and one choice brings the point back.
- **Only the notation changes.** `number_style` rewrites finished texts and tables. Nothing is calculated, rounded or read back into a result, and the project keeps the engine's text: a saved result is recognised by that text, word for word, when its project opens.
- **The rule comes from the guides' own examples.** `r = 0,47`, `t(50) = 2,05`, `F(2, 152) = 8,96` with whole degrees of freedom as they print it. Where a decimal comma would meet a separating one, the separator becomes a semicolon: `[0,87; 7,39]`, `F(2; 101,68)`. The English thousands comma goes (`1,999` → `1999`), because it would read as a decimal one.
- **What only looks like a number stays:** version numbers, dates, addresses, DOIs, the names of variables and groups (`dose 1.5 mg`), and everything the researcher wrote: question, hypotheses, reasons, notes, chart titles.
- **Text, tables and figures change together.** Each run keeps the way to draw its figure again (`AnalysisRun.draw`), and every figure is saved through one function (`figure_numbers.savefig`). Drawn again in the program's notation, the figure of every method is the same picture, byte for byte; with a comma only its texts differ. A result read from a project is calculated once more on its saved table, and that run is used only if its report is the saved one. A figure that cannot be drawn again is kept, and the report says so under it.
- **The appendix names the notation**, so a supervisor who compares the report with the project knows why the numbers look different.
- **Unchanged:** the screen, copied text, the English Word report and text of a single result (*Results*), the machine-readable files of the bundle, the English report.

**Pinned by** `tests/test_number_style.py`: every text, table cell and estimate of every method says the same numbers in both notations, read by a reader that shares nothing with the rule; no point is left in a text or a figure; the Word report compared cell by cell in both notations.

**Not in this slice:** the number of decimals by quantity, spacing, margins and the place of a figure's title; the comma on the screen, in copied text and in Chart Studio's own files; the engine's sentences (D35).

## D35. A report in Latvian or Russian is in that language to the last sentence (owner)

**The need.** The headings of a Latvian report were Latvian; the results in it, their tables and the words in the figures were English, and a caption read *Tabula 1*, which is not how Latvian numbers a table. A thesis at the University of Latvia is normally written in Latvian (`docs/ACADEMIC_REQUIREMENTS.md`), so a student translated every result by hand, with the risk of saying something the test does not say. The owner chose this as the milestone after D34, with the captions *1. tabula* and *1. attēls*.

**Decisions**

- **The engine keeps writing English, and the project keeps that text.** A saved result is recognised by it, word for word, when its project opens (D34), so nothing in the engine and nothing in a project changes. The report is translated when it is written.
- **By finished sentences, never word by word.** `result_phrases` holds each sentence, table head and label the engine can write, with fields for numbers and names, in English, Latvian and Russian. `result_language` recognises a sentence as a whole and writes the same sentence of the other language with the same fields. No model, no dictionary, no internet: the same result gives the same text every time.
- **What is not recognised stays English as a whole**, is never translated in part, and is counted in the appendix (*Sentences without a translation, kept in English: 2*). A sentence that could be read in two ways, because a group is called *Food and drink*, is left alone unless the report knows that name.
- **Numbers and names go over digit by digit and letter by letter.** The names of variables and groups are never declined or translated, and neither is an answer that looks like a word of the engine (*No*, *Mean*, *Not applicable*). The researcher's own texts are not read at all.
- **No sentence says more than the English one.** The cautions stay: "tas nepierāda, ka grupas ir vienādas", "tā ir saistība, nevis cēlonisks efekts".
- **A result calculated in a Latvian or Russian interface** (path models and batches write their text in the interface's language) is recognised in all three languages, so an English report of it is in English.
- **What the report concludes from the engine's text** (small groups, unequal groups) is still read from the English original, so a translation cannot hide a limitation.
- **Beside a hypothesis**, the method that ran has its name in the report's language, and so has an analysis the program named itself (*UCLA with 8 variables* → *UCLA ar 8 mainīgajiem*), whatever language the interface had at the time.
- **One sign less:** the text of a family says `p (Holm) = < .001`. In Latvian and Russian it is `p (Holma korekcija) < 0,001`; the English sentence stays as the engine writes it, because projects are recognised by it. In the report's own table of effects the column *p* says `.041`, not `= .041`, in every language.
- **Captions follow the language:** *1. tabula*, *1. attēls*, *1. lpp.* in Latvian, *Table 1*, *Figure 1* in English, *Таблица 1*, *Рисунок 1* in Russian. A figure no longer brings a second, English title of its own into the report.
- **Tables fit the page** (`table_layout`): each column is as wide as its longest word needs, a wide table is set in smaller type, and one that still does not fit, such as the item diagnostics with 16 columns, gets a page on its side. This holds in every language.
- **The appendix says that the program translated the results** and that the project holds the English text.

**Pinned by** `tests/test_result_language.py`: every method in Latvian and Russian without an English word left, with the same numbers and names; every figure and every kind of chart, where no translated text may touch another one or leave the picture; the source of the engine read text by text, so that a new sentence without a translation fails; every entry of the table recognised, with the same fields and numbers in three languages; the Word report, its captions and its columns.

**Unchanged:** the screen (*Results*), copied text, and the Word and text files of a single result, which stay English in every interface language; the machine-readable files; every statistic.

**Not in this slice:** the screen in the interface's language; names of methods and options in the appendix table, which are the program's own keys; a native review of about 1,000 Latvian and Russian sentences (`DRAFT_TEXTS.md`).

## D36. The program shows a result in the language it is used in (owner)

**The need.** After D35 a Latvian report was Latvian, and the page the student worked on was not: *Results* showed the same result in English, a copy of it was English, and so were its Word and text files. A student read one text and handed in another, and could not see before printing what the report would say. The owner chose this as the milestone after D35.

**Decisions**

- **One wording for the page and the report.** A result on screen is written by the same table of finished sentences (`result_phrases`, `result_language`) as in a report, with the interface's language and its notation of numbers. When the report is in that language, the notation chosen for it holds on the screen too, so the two never differ.
- **Everywhere a result appears:** its title, method, summary, estimates, tables, checks, warnings, report text, interpretation and origin on *Results*; the lists of results, the recommendations, the catalogue of methods and a task's result on *Analyze*; *Reports*, the project page, the hypotheses, the command palette, Chart Studio and a supervisor's review. A method is found by its Latvian or Russian name and still by its English one.
- **What leaves the page is what the page shows:** *Copy report*, the text file, the Word draft, the APA figure, the copied picture, and Chart Studio's PNG, SVG and PDF. Word is told the language of the text, so it no longer underlines every Latvian word.
- **What other programs and the program itself read stays as the engine wrote it:** the project and its figure, the results workbook, a request to an AI provider, the checks marked as reviewed. With an English interface the pages say what they said and the files are the same, but for the figures repaired below and the column *p*, which says `.041` and not `= .041` in the table of estimates and in the Word draft, as in a report since D35.
- **The figure is drawn again** with the page's words, in the background, from the numbers of the saved result; until it is ready the saved one stands in. If it cannot be drawn again, the saved one stays and its note says why it is in English.
- **A name is known, or the sentence stays English.** A place for a name does not take words of the engine: "Mean change: 1.09" had become "Среднее: change: 1,09", and in the reports of D35 "ΔR² of x (y equation)" was translated by half. A result therefore keeps the labels of its groups in the project (`groups` in the run's provenance, an addition older versions ignore): in a project opened again nothing said that *on site* is a group and not two English words. For a result saved before, the labels are looked up in the data.
- **The words of a method are the Handbook's**, in the notes, the checks and the figures as well: *izlēcējs*, *apgalvojums*, *rezultāta mainīgais*; *пункт*, *зависимая переменная*. The Latvian and Russian articles name the methods as the program now shows them.
- **One figure is drawn at a time** (`figure_numbers.alone`). The page draws in one thread while a project that was just opened checks its results in another, and matplotlib's settings belong to the whole program: 8 of 84 figures drawn two at once were not the ones drawn alone, with another font or size. Now 0 of 84. No case from a user is known; the possibility existed before.

**Found on the way, in every language**

- The saved APA figure cut the chart's own note through a line in seven kinds of charts, and left a piece of the title's underscore (`exam_2`) above the plot in others. The cuts now lie in empty rows.
- The saved figure of *Explore distributions* carried a second "Figure 8", that of the item diagnostics lost its own note and got one about something else, and a copied picture kept the chart's fixed number.
- The note of a saved figure ran out of its right edge in Russian: lines are now as long as the page has room for.
- "(prepared)" stood in English beside the name of prepared data in a Latvian or Russian report.
- The CI of D35 failed on a test, not on the program: it counted the label *4,5* of an axis that ends at 4.3, which matplotlib keeps and does not draw. The test now reads what is drawn, with the font a researcher's computer has.

**Pinned by** `tests/test_result_screen.py`: every method in every view, in Latvian and Russian, without an English word left (in Russian not one in Latin letters but names and symbols), with the numbers of the engine; a project opened again; what is kept, sent and exported; the figures; the files of one result. `tests/test_result_language.py` now also reads Chart Studio, the interpretation and the notes under the plots.

**Not in this slice:** the reasons Chart Studio gives when a change cannot be drawn; the classic interface, whose results stay English; the names in the results workbook; a native review of the sentences, now about 1,250 (`DRAFT_TEXTS.md`).

## D37. The researcher chooses the layout of the Word files (owner)

**The need.** The Word report had one layout, APA 7's: 25.4 mm on every side, double spacing, the title above a figure. All ten Latvian guides that name a line spacing ask for 1.5. The left margin is 20, 30 or 31.8 mm by faculty. Six of the guides read put the title of a figure below it, and one, psychology at RSU, above it. A student set all of this by hand, in the report and again after every new export. The owner chose it as the milestone after D36.

**Decisions**

- **A list with three entries on *Reports*, *Layout of the Word file*:** APA 7, which stays the default; *Thesis*, with the values the guides name most often (left margin 30 mm, the others 20 mm, spacing 1.5, the title below the figure); and *My own values*. The fields for one's own values are shown only then, and start from what was chosen before.
- **Nothing is guessed.** Neither the language nor the country chooses a layout, and the page says that faculties differ. A link beside the list opens the Handbook's *Requirements of your university*, with the page of every rule.
- **Every Word file follows it:** the report, the report in the bundle, and the file of a single result, which says so in the line of its export settings.
- **Only the look changes.** In every layout the words, the numbers, the tables and the pictures are the same. Tables stay single-spaced with their title above, as every guide asks.
- **Below the figure the number and the title are one line**, *1. attēls. Divu neatkarīgu grupu salīdzinājums*, as at LU ESZF, RTU and DU IT; it is bold and centred, as RTU DITEF and DU IT ask. Above it they stay APA's two lines. The title is never on another page than its figure.
- **The project keeps the choice** (`layout` in the report's settings, only when it is not APA's; older versions ignore it). A value that this version does not know is read as APA's.
- **The rules are in the inventory with their pages:** seven documents got the place of the titles or the margins they had been read for but did not say (`handbook/academic_requirements.json`). It still has 54 rules.

**Found on the way**

- **A limitation that was not true.** Every report with a Spearman correlation said *Small groups: … Results involving them are exploratory*, whatever its sample, because the report looked for the words "permutation p" and "fewer than five" in the engine's warnings, and those of a Spearman correlation and of a correlation matrix have them too. It now looks for groups. The results themselves were right; only this sentence of the report was wrong, since Stage 36.6. Seen in the sample report of this milestone.
- A figure taller than a page: the chart of a scale of 40 items is 1.6 times as tall as wide, and in the report it ran out of the page. A figure is now no taller than its page has room for, together with its title.
- The reason under *Figure number* (*Results*) was never seen: the program set it in a property that this version of Flet does not know. It is shown now, and a test looks at every page for such properties.
- The title of a figure in the report said the same twice, *1. attēls. Rezultāta “…” attēls*. It is now the title of the result, as on the screen. The item chart no longer carries a second title inside the picture.

**Pinned by** `tests/test_report_layout.py`, and by the Windows journey *report-composition* with its twin test, which now choose the thesis layout, restart, and read the margins, the spacing and the figure titles of the Word file.

**Not in this slice:** the font (all of them accept Times New Roman 12, which the files have), first-line indents and justified text, page numbers, numbering by chapter (*2.1. attēls*), the forms of table titles, black-and-white figures, and profiles of single programmes, which need the owner's choice of the first ones (`docs/ACADEMIC_REQUIREMENTS.md`, section 4).

## D38. The requirements of a programme: psychology at RSU and Daugavpils University (owner)

**The need.** The inventory of requirements (D31) was something to read. A student still had to find the guide's margins, spacing, figure titles and colours, set each one, and compare the rest by hand. The owner chose the profiles as the milestone after D37, and psychology at RSU and DU as the first programmes, whose guides say most about statistics.

**Decisions**

- **The guides were read again, page by page**, and each rule of the three psychology guides now says one thing with its page: 16 + 16 + 14 rules instead of 15 mixed ones (85 in the inventory). This changed what was known: black-and-white figures are asked for by both RSU guides as well, not only by DU, and the RSU master's guide shows the triangular correlation table and the title above a figure in its examples, which the inventory now says (`basis: example`).
- **One list on *Reports*, *Requirements of my programme*.** No programme is chosen by default, and none is guessed. The choice fills in margins, spacing, the place of a figure's title, black-and-white figures and the usual notation of the report's language. Each of them keeps its own list and can be changed; the section then says so and offers the guide's values again.
- **The other rules stand beside the researcher's own numbers:** the smallest compared group and the smallest sample, the reliability results, the checks of distributions, the kinds of statistics, the recorded AI requests. They come from the engine's saved output. A number below the guide's is *worth a look*. The page never says that something is wrong, approved or not met, because the guides say *usually* and *preferably*, and it never blocks an export.
- **What every report has already is listed too**, so that the student does not look for it. For that to be true, the tables were changed (below).
- **The project keeps the programme, the day its guide was read, and the values themselves.** A report made later looks the same after a guide has been read again; the page then says that the list is newer. After a year it says that the guide should be compared with the current document. A programme that this version does not know is kept and shown as none.
- **Two documents that differ give no value** (the university's regulation binds its programmes): the program then keeps its own and the researcher chooses. The documents of these three agree on every value, and a test holds them to it.
- **Black and white is a setting of its own**, *Figures in the files*, for the report, the bundle's report, and the Word file and the picture of one result. A figure is drawn again from its result; every colour becomes the grey of its lightness, and series that a legend told apart by colour alone (the outcomes of a logistic regression, the groups of an ANCOVA with their lines, the lines of a moderation) get a marker, a dash or a hatching. Nothing in the figure moves. A figure that cannot be drawn again loses its colours as a picture. The figures on the screen and in the project keep their colours.

**The tables of the Word report**

- **Each table is a table, and each one once.** Every method writes its tables as lines of text (`Intercept | 60.174 | 4.019 | …`), and most have them as tables too. The Word report had both, and a regression or a table of frequencies only the lines. The lines now become the table; when the text says more (a standard error, an unadjusted *p*), its version is the one that stays. No number of the text is lost, which a test counts for every method. The TXT export and the preview keep the lines.
- **A correlation matrix is a triangle**, as APA and the guides show it: every coefficient once, a dash on the diagonal, the variables numbered. Its stars come from the exact *p* adjusted for the whole table, and its note names only the levels that occur. The pairs with *N*, interval and exact *p* follow in their own table. The exploratory matrix has no *p* and therefore no stars.
- **Heads stand in the middle and are not bold**; the first column and long texts begin at the left, other cells stand in the middle. A table that fits on a page is not divided between two. APA has it so ([Table setup](https://apastyle.apa.org/style-grammar-guidelines/tables-figures/tables)), and so do all three guides; DU forbids bold heads.

**Found on the way**

- **The Reports page broke when a result left the report.** The preview is kept between renders (Issue #80). When a result was removed, or one became outdated, the preview changed its place in the page, was frozen with it, and the next letter of the title, or another notation, raised *Frozen controls cannot be updated*: the title was not kept, or the page could not be shown. The Data page had the same fault when a weighted SPSS file was opened after another one while the preparation tools had been used. Both now keep those controls in their place.
- The eigenvalues of a factor analysis had no heads in the report; they have now.

**Pinned by** `tests/test_requirement_profiles.py`, `tests/test_report_tables.py` and `tests/test_figure_grey.py`. The conditions of the design hold: the same project exported with and without a profile has the same words, numbers and tables, and no result, option or confirmation of the project changes.

**Not in this slice:** the two decimals of the guides (the engine's texts are already rounded, and rounding them again could be wrong by one: this needs the exact values), *M* and *SD* in the correlation table, first-line indents and justified text, the place of the page number, titles of tables that name their variables, the size of the letters inside the automatic figures (about 5 to 7 points at the width of a page, where the guides want 10; the list says so and points to *Edit chart*), and other programmes. The Latvian and Russian wording is a draft; a methodologist of each programme has not read the lists.

## D39. Figures drawn for the page, with letters of 10 points (owner)

**The need.** Every figure was drawn for the screen, 7.4 to 16.3 inches wide, and then set into the 6 inches of a page. There its letters were 3 to 9 points high, and those of a regression's three plots 4 to 5. The psychology guides of RSU and DU ask for letters and numbers of one size, not less than 10 points (8 to 14 in RSU's master's guide, which recommends 10), for the legend at the right of a plot or under it, for names on both axes, and for a note that lets a reader understand the figure without the text. The chart's own note was cut off in the report. D38 could only say that the letters were small; the owner chose to make them large.

**Decisions**

- **The figure of a file is laid out again, not enlarged** (`figure_page.py`). It is as wide as the text of the page, up to 6 inches, and every letter and number in it is 10 points high. Plots stand two in a row, or one under another where two have no room (three in a row for many small ones). A legend stands under its plot instead of over the data. Names that would touch go on several lines or are turned; numbers at an axis become fewer.
- **It happens in the one place where every figure is saved** (`figure_numbers.savefig`), after the words are translated and the colours are taken away. So it holds for every method, for Chart Studio and for a chart added later, and nothing had to be drawn twice in the code.
- **No value changes.** Points, bars, lines, cells and scales are the ones of the figure on the screen, which a test compares for every method. Two things may differ, and only beside a list of names: an axis is a little longer when the values written beside its bars need room, and the first and the last row have half a row of air.
- **The note stands under the figure as text**, in the language of the report, single-spaced like the note of a table. A remark that lay over the data (*Individual lines omitted above N = 60*) is a sentence of the note now. When the cells of a correlation map have no room for *N*, the note says on how many pairs the coefficients rest; when those of a contingency table have no room for *O =* and *E =*, it says which number is which.
- **The picture knows its size.** It says how wide it is, how small its smallest letters are and what its note is, so a document sets it in its own size and nothing makes it smaller. The PNG file of one result is as large as the figure with its caption: put into a document as it is, it has 10-point letters too.
- **A figure with more rows of plots than a page has room for goes on over the page** (*Figure 5 (continued)*), cut between two rows, instead of being made smaller. One that fills a page leaves room for the lines of its note when it can.
- **A chart from Chart Studio belongs to the researcher.** When its width and height are automatic, it is drawn for the page with the size of letters chosen there. When the researcher has given it a size, it keeps it, and its letters may be small. The rule about letters in the list of a programme (D38) is now one the program keeps by itself, and says so beside such a chart.
- **After an export *Reports* names the figures whose letters are small**: below 10 points when a programme is chosen, below 8 (the least of APA) without one. They are charts with a size of their own, very wide maps, and figures of an earlier version that could not be drawn again.
- **On the screen and in the project a figure keeps its wide form.** Only files changed.

**In the charts themselves, on the screen too**

- Both axes have a name wherever there are two: the groups of an ANCOVA and of a comparison of many outcomes, the occasions of repeated measurements, the items of a scale.
- Two notes spoke of the *left*, *middle* and *right panel*. They speak of the first, second, third and last plot now, which is true in both forms.
- A number on a coloured cell is black or white after the lightness of the cell. In a 2 × 2 table it could be white on light blue.

**Pinned by** `tests/test_figure_page.py`: every method in three languages, in colour and in black and white, and eleven hard cases (whole questions for names, 40 items, a table of 10 by 10, four mediators) on a page of 6 inches and one of 4.3: the same values, one size of letters, no text on another and none over the edge. The Windows journey *report-composition* reads the size of the letters in both of its Word files.

**Not in this slice:** a map of about 12 variables or more with a decimal comma (18 with a point) has smaller numbers in its cells, and the page says so; a page on its side for such a map; the classic interface, whose PNG files are as they were; the two decimals of the guides (D38).

## D40. Two decimals in every result of the report, three for *p* (owner)

**The need.** The psychology guides of RSU and DU ask for two decimals, and RSU's allow three for *p*; APA 7 does the same. The engine writes most numbers with two, but those of a regression, a factor analysis, a correlation matrix, a linear or a path model and some effect sizes with three. D38 could only say so, because the texts of the engine are already rounded. The owner chose two in every result of the report.

**Decisions**

- **Each number is rounded once, from its exact value.** Rounding the finished text could be wrong by one: 0.3449 is written 0.345, and that would become 0.35. So every analysis can write its texts and tables again from the same result (`AnalysisRun.write`). Nothing is calculated for it.
- **How many decimals a number has is decided in one place** (`decimals.py`). The modules that write the texts ask it. Outside a report it answers what they always wrote, so the screen, the saved results and the comparison of a saved result with its recalculation are as before.
- **What is not zero is not written 0.00.** A coefficient, a bound of its interval or an effect that two decimals would make 0.00 keeps its first digit: *b* = 0.003, 95% CI [0.001, 0.06]. Otherwise nobody could see on which side of zero a bound lies. RSU's guides want the same decimals for numbers of one kind; this exception is rare, and they allow three where it is worth it. Numbers that stand among others of their kind, such as loadings or the coefficients of a matrix, have two decimals throughout.
- ***p* keeps three** (*p* = .013, *p* < .001), and a percentage one.
- **What the report decides, it decides by the value and not by its text.** It warns about a reliability below .70. An α of .697 is .70 with two decimals, and the warning would have gone; it is decided with three, as before, and names .697. The item diagnostics, whose estimates always had two decimals here, have the same rule now.
- **Only the files of the report change:** the Word and the text file, the figures in them, and the Word file and the picture of one result. *Results*, the project, the text file of one result, the results workbook and the exact results of the bundle stay as calculated. The appendix of the report says how its numbers were rounded.
- **It is the rule for every report, and a choice.** *Reports* → *Decimal places* has *Two, and three for p* and *As calculated, up to three*. The guide of a programme fills it in; until now the rule stood among those to check by hand.
- **A result read from a project is calculated once more for this**, while *Reports* is open and again before a file is written. As for its figure (D34), it is taken only if its report is the saved one, word for word. One that cannot be calculated again keeps the numbers it was saved with, and the page and the appendix name it. It is not called outdated: only how it looks is at stake.

**Found and repaired on the way**

- **The interval of Cronbach's α was rounded twice.** The engine gives its bounds with three decimals, and the text rounded those once more. In 400 simulated scales 39 of 800 bounds had a wrong second decimal, such as .83 where the bound is .83506. The text is written from the exact bounds now, on the screen too; the engine's own values are unchanged. A result saved with the old text is recognised as the same one.
- **A Spearman correlation saved before Stage 37 was called different from its recalculation.** The check that should have accepted it had the two reports the wrong way round, so it never worked in the program, only in its test.
- **After a restart a report could say less about missing values.** For a result without one common *N*, such as a comparison of several outcomes, the number of complete rows was not kept in the project, and the sentence *uses 156 of 160 rows* was gone. It is kept now, for results calculated from this version on.

**Pinned by** `tests/test_decimals.py`: every method in its texts, tables, evidence and figures; the same number in the same place, never further from the engine's than rounding allows; *p* unchanged; values that a second rounding would get wrong; the warning about a low reliability; a project opened again; and a result that cannot be calculated again. The Windows journey *project-a* saves one result with three decimals and its report with two.

**Not in this slice:** the classic regression writes a coefficient below 0.0005 as 0.000 on the screen (in the report it has its first digit); three decimals for errors of measurement alone, which RSU's guides allow *sometimes*; *M* and *SD* in the correlation table; the files for other programs, which keep every digit.

## D41. The Handbook corrected and cited; a *p* says which one it is (owner)

**The need.** The owner received 16 methodological findings about the English manual, and saw a correlation with *p* = .041, .082 after Holm's correction, of which a summary table showed a bare .041. Findings, corrections, sources and tests: `docs/HANDBOOK_CORRECTIONS.md`.

**Decisions on the Handbook (version 1.1)**

- **The text cites its sources** by author and year in APA 7 style, `[@nosek2018]` in the source files, and *References* lists what is cited, nothing else. Before, an article had a list of sources at its end, and a reader could not see which statement came from which.
- **One name for one thing.** `handbook/terminology.json` has the name of 49 terms in each language and the words that must not come back; a test reads every text of the program, the reports and the Handbook. The glossary shows the table.
- **What must not return is written down as a test,** in English; the structure, the links, the citations and the numbers of the other languages are compared with it.
- **What nobody has reviewed is not called reviewed:** the contents page, *About this Handbook* and the manual say that a methodologist and native speakers have not read it.
- The program's own texts followed: no rank test *because* a group is small, .70 as a common convention, and path models *with the structure of PROCESS Model 4* instead of *PROCESS-equivalent*. The old titles of saved results are still recognised.

**Decisions on the *p* values**

- **A test of a family keeps both of its *p* values** and the name of the procedure (`Quantity.adjustment`, `p_unadjusted`, `p_adjusted`; `EvidenceRow.p_adjusted`). `Quantity.p` stays what each engine has always stored, the unadjusted one of a batch and the adjusted one of the matrix, so that a saved result means the same; readers ask `p_values`, which says which is which.
- **Wherever a *p* of a family stands, its name says whether it is adjusted:** *Verified estimates*, the engine's tables, the Word file of one result, the table of effects in the report, the results workbook (`r:exam_2.p_unadjusted`, `r:exam_2.p_holm` instead of `r:exam_2.p`), the text for an AI service. One name: *p (unadjusted)*; *p (raw)* and a bare *p* are gone from the tables. A family without an adjustment has one column, not the same numbers twice.
- **An interval beside them is an *individual* 95% CI,** and the text says that it is not adjusted for the number of tests: it can leave out zero while the adjusted *p* is above .05, which would otherwise look like a mistake. The intervals of Tukey and Games–Howell are called simultaneous.
- **Three decimals must not hide the side of the level.** The program compared the exact value everywhere, but .0497 and .0503 were both written .050. A *p* that three decimals would put on .05 or .01 keeps the decimals that show its side (`decimals.p_value`), up to seven. APA 7 asks for two or three; this is a rare exception, and the appendix of a report names it. Other levels, such as a planned α of .10, have three.
- **No *p* is written as zero.** The checks of residuals and distributions wrote `p = 0.000`.
- **Old projects open as before.** A run says how the version before wrote its text (`AnalysisRun.earlier`), and the comparison rounds a longer *p* back to three decimals. The nine kinds of text that changed are pinned by their SHA-256 at `5595523`.

**Pinned by** `tests/test_family_p_values.py`, `tests/test_research_handbook.py` (`CitationTests`, `ExampleTests`, `ScientificWordingTests`), `tests/test_terminology.py`.

**Not in this slice:** adjusted (simultaneous) intervals for a family of correlations; the *p* of several single analyses on one report page, which the program does not join into a family by itself; a review by a methodologist and by native speakers.

## D42. Questions with several answers, from the questionnaire to the report (owner)

**The need.** The owner asked for one complete vertical slice of survey work: questions that allow several answers, with their codes, denominators, missing data, exports and three languages. The builder had the question; nothing could count it. What was there, the definitions and the formats: `docs/MULTIPLE_RESPONSE.md`.

**Decisions**

- **A question is a definition over existing columns** (`response_sets.ResponseSet`), not a new kind of data. It says which column or code is which answer and what *everything else* in the columns means. One module without interface code defines and counts; the card on the Data page, the form of the analysis, the importer, the exports and the questionnaire use it. No second questionnaire engine, no new project format.
- **The program suggests, the researcher confirms.** Columns that look alike, SPSS sets, codebooks and cells with several answers are offered. Nothing is counted before the researcher has compared the answers and their codes with the questionnaire; a later change of any of them ends the confirmation, as for the scales. The confirmation also says that the columns hold codes, so it confirms them as nominal.
- **The program's own questionnaire is a definition already.** Its responses get a column for each answer with the wording as label, and the question needs no second confirmation. The column with the list of answers stays, so that a result made with it can be made again.
- **Not selected, no answer and not asked are three things.** A table cannot tell what an empty row means. The card shows how many rows it concerns, only when there are such rows, and asks. The defaults are the cautious ones: an empty row is no answer, an incomplete one is left out, a row of zeros is an answer.
- **"None of these" is an answer with a role.** In the builder it excludes the others, and without it a question left empty counts as no answer. The builder says why.
- **An unknown code stops the count.** The code, the column and the number of people are named.
- **Every percentage has a named base.** The default is everyone who answered, those who selected nothing included. The base of SPSS, people with at least one selected answer, is an option with its name on it. The table gives *% of responses* and *% of respondents* side by side, and a second table shows the way from the rows of the data to the base.
- **Description only.** An individual Wilson interval for each percentage of respondents; no comparison of answers and no *p*, because the answers of one person are not independent. The text says so.
- **The definition goes with the result:** into its options, its provenance, the appendix of the report and the workbook. A result counted with an older definition keeps it, and a test counts everything again from an exported workbook alone.
- **The definitions belong to a dataset,** as labels do (review finding F3 of Stage 37): in another file, `media_2` can be another answer. Another table with the same columns gets the definitions, unconfirmed. They are kept in the project's activity log, as the scales are; format 6 is unchanged, and an older program ignores them.
- **SPSS sets are read and written.** pyreadstat reads them, but not a counted value that is a text, and cannot write them. The program reads the value and writes the record itself (`data_loader._sav_counted_values`, `data_export.with_response_sets`), then reads the finished file again: if anything but the sets has changed, it saves the file without them and says so. What the format has no place for is listed before saving. PSPP confirms both directions; IBM SPSS Statistics has not been tried.
- **The three examples are three ways in:** a questionnaire of this program, an SPSS file written by PSPP, and the export of an online form.

**Changed on the way**

- The responses of a questionnaire bring its wording, value labels and levels into the dataset; before, only their export did.
- The CSV of the responses writes codes as `1`, not `1.0`, which a spreadsheet with a decimal comma takes for a text.
- *Descriptive statistics of many variables* stands among the descriptive results of a report, not among the tests of hypotheses.
- What the cards of the Data page say (counted, scored, groups made, saved) is about the dataset they said it for. With another file or project open it is gone. The recording of the Windows journey showed that it stayed on this card, and two older ones, for scales and for the export, did the same.

**Pinned by** `tests/test_response_sets.py` (definitions, 300 random tables against a count by hand, bases, Wilson's interval against statsmodels, SPSS files, codebooks, projects) and `tests/test_answers_journey.py` (the questionnaire, both ways to the Word report in the program, the form, the workbook). On the packaged Windows program: the journey *several-answers*, which counts four questions itself from their files.

**Second slice, 2026-12-24 (owner: *"Start with groups - ok"*).** The same question for each group, side by side: the percentage of each group's own respondents with its interval, and what has to be known of small groups and of people without a group. It is chosen on the card (*Also for each group of*) or in the method's form. It describes and does not test: the owner's brief of the same day asks for no new statistical methods in this session and puts *appropriate group comparisons for multiple-response questions* on the roadmap (`docs/MULTIPLE_RESPONSE.md`, section 3).

**Not in these slices:** tests of a whole question between groups; weights; rules for *who was asked* on several columns; the order of mentions; more than 12 options in the builder; a file exchanged with IBM SPSS Statistics; a native review of the Latvian and Russian texts.

## D43. An answer that was given is kept

**How it was found.** The CI of `7b086cf` (run 51383745323) failed in one of the 26 journeys of the installed program, the import of a scanned questionnaire: of three confirmations ticked one after another, the third was gone. The recording showed that the program had taken it back. Looking for the cause led to the form in which responses are given (Questionnaires → *Collect a response*), which lost more.

| What a person did | What the program kept |
|---|---|
| Ticked a box or chose from a list while the program was still busy with the one before | Nothing: it drew the page as it knew it before, which put the field back, and then read the field |
| Typed an answer in the form of a response: a number, a text, a date | **Its first character.** The form made all its fields again after every letter, and the window lost the field with the caret |
| Answered quickly in that form | The first of the answers |
| Answered a scale on which another question depends | That question was never asked, because the text `4` was compared with the number 3. If it was required, the response could not be saved |

All four are as old as the research workspace (Stage 33). The first needs a slow moment and was seen once in the CI runs read. The second happened every time. The Windows journey types the ages 30, 31 and 32, and the file that CI keeps has 3, 3 and 3: the journey counted the responses and did not compare them. The classic interface is not affected, because its form keeps its fields.

**Decisions**

- **The handler of a tick or a choice gets what was given.** The event carries it; the field may have been put back meanwhile. One function does this for every tick and list of the workspace (`workspace_components.given`), and draws the page again in that case only, so that the screen and the record agree.
- **Typed text is left alone there.** Its field can be ahead of the event, with the next letters in it already; writing the event's text back would take letters away. On a page that is drawn again, text typed within the same busy moment as a tick can still go back to what it was. It is seen on the screen, and nothing else is recorded than what the screen shows.
- **The form makes each field once and keeps it.** It shows and hides questions, and it takes ticks back itself where *None of these* excludes them.
- **Which questions are asked is one rule** (`survey_storage.questions_asked`), with the values as they are stored. The classic form and the workspace's form share the conversion.
- **What only a window can show is tested in a window.** Two browser checks run in CI: a typed answer, and three ticks faster than the program. The Windows journey now compares the stored answers with those it gave.

**Responses that were collected before.** An answer typed in the workspace's form with an earlier build is its first character only, unless the person saw it and typed again. The program cannot recognise or restore such answers: 3 may be a true answer. They have to be compared with their source or collected again. Ticked and chosen answers are stored as the screen showed them. The owner said on 2026-12-23 that no real responses had been collected with it.

**Pinned by** `tests/test_given_while_busy.py` (on Flet's own session, in the order in which its server takes the messages), `collect-types-an-answer` and `ticks-while-busy` in `tools/workspace_state_checks.py`, and the journey *responses*.

## D44. The program shows SAYVIQ (owner)

On 2026-12-23 the owner wrote that *SAYVIQ* is the current working public-facing brand, and answered the question whether the program itself should show it: *"Sayviq - correct"*. D25 had prepared the place for a name; this decision fills it in.

- **What a person sees** is SAYVIQ now: the window's title, the sidebar, *About*, the start screen in every language, the note of a Word report, the R syntax, the *Program* row of a codebook, the description inside a figure's file, the first note of an exported `.sav` file, the installer's side panel and the covers of the three Handbook manuals.
- **What it is, in words.** *Scientific Analysis Interface* explained the letters of the codename, so it went with them. Under the name stands the line of the product's website: *Statistical analysis and research workspace*. It is a description, not a name, so the program's own pages have it in their language; the window's title and the files have the English one. The Latvian line is the website's, the Russian one is new, and neither has been read by a native speaker (`DRAFT_TEXTS.md`).
- **What did not change:** the identifiers, the installer's `AppId`, `AppName` and shortcuts (*Statistical Research Assistant*, so an installed program updates in place), the folders, the update endpoints, the project formats, and the names of the brand's files. The owner asked for no migration of identifiers or of the project format yet. *SAI* stays in documents, comments, tests and style names as the codename of this work.
- **An exported `.sav` file begins with `SAYVIQ export`.** Files that begin with either former name are read as before, with their original variable names. A preview from before today does not know the new mark and shows the short names of such a file.
- **Open, for the owner:** the name as a trademark, a company name and a domain (Q5). The website's own note still calls it a working candidate, and nothing is published under it.

**Pinned by** `tests/test_product_identity.py` (one place; a simulated rename reaches everything; neither name is written elsewhere; the marks) and `tests/test_sai_brand.py` (the names as shown).

## D45. A questionnaire workspace with room to work, and drafts that stay (owner)

On 2026-12-24 the owner looked at preview.155 and asked for a more practical questionnaire workspace: content was held in a narrow column on wide screens, three panes were always there, the respondent's preview was much taller than the editor, controls were spread over long pages, and the import review showed little of what it is about. The restrained design, the palette and the navigation stay.

**What was measured before** (synthetic questionnaires, 1366x768 with the open sidebar): the field for the wording was about 300 pixels wide; 3 of 11 questions were in view; the page was 1,882 pixels long with 11 questions and 13,718 with 52; the respondent's preview was cut at its right edge; the import showed one of 120 items, and the source stood below the list. On 1920x1080 Home and Data left 224 pixels empty on each side, and the field for the wording was still 300 wide. A draft lived only in memory: closing the program lost it.

**Decisions**

- **One questionnaire is open at a time, in one of four views.** *Build*: a compact list of the questions beside a wide editor. *Logic*: every rule in words, with the questions named, and what cannot hold. *Preview*: the respondent's view at desktop or phone width, on its own; it is a trial and saves nothing. *Responses*: the versions published on this computer, with collecting, export and analysis; the page says that nothing is online. The respondent's view beside the editor is a choice, offered where there is room.
- **A page may fill the window.** The questionnaire workspace and an import under review scroll in parts; the title, the state, the views or steps and the main action stay in sight. All other pages scroll as a whole, and so does a window lower than 610 pixels.
- **The width follows the work.** Text and forms keep 1,240 pixels; Home, Data, Results, Charts, questionnaires and imports use the window up to 1,760. Every page starts at the same left edge. Long sentences among wide content keep a line that reads well.
- **What is written is a draft on disk at once.** Each draft is a file of its own beside the published questionnaires (`questionnaire_drafts.py`). The program opens the last one again, at its question and in its view. An import or a template opens beside it instead of replacing it; the question that was asked before replacing is asked only when a draft could not be saved. A draft belongs to the project it was written in. (Repaired on 2026-12-31: without an open project the last draft may belong to one. The page then opened an older draft of no project as if it were the last, kept it on the page when the project was opened, and would have made it part of that project at the next change. Now the list is shown, with the last one on top, as Home always did. Found by *questionnaire-look* on the installed program.)
- **A published version never changes, and has a number.** A change after publishing starts the next version of the same questionnaire. The storage keeps the family, the number, the date and a fingerprint of the content in a table that older programs ignore (`survey_storage`); a questionnaire without it reads as version 1.
- **What cannot be published is said where it is.** The checks are those of the validator, one message for each, at its question (`questionnaire_logic.problems`); a test holds the two together on 1,500 spoilt questionnaires. A rule that breaks when a question moves is named, not dropped. A question that no answer can lead to is named too; it may still be published.
- **The rules stay what they were:** one earlier question, *equals*, *not equal*, *greater*, *less*. The values are chosen from the answers of that question.
- **The import marks the open item on its page.** The reader already kept the region of every item; the page of the source is scrolled to it. OCR controls, the respondent's view and the classic importer open on request. None of the four confirmations of an import changed.
- **A draft made from an import knows its source:** the instrument, the document's name and fingerprint, the pages, how it was read, and what the researcher confirmed. Its published version keeps that.
- **No key adds a question.** *Ctrl+Enter* was tried and taken out: letters typed before the program answers would be lost or land in the wrong question. Alt with the arrows moves between questions, and with Shift moves the question.

**What it took and what it gives** (`CountingWorkspace` on both versions; clicks and choices, plus fields typed):

| Work | Before | Now |
|---|---|---|
| A questionnaire of ten questions, five of them on one scale in a section | 25 + 19 | 23 + 15 |
| Reword question 26 of 52 | 1 + 1, after about 1,500 pixels of scrolling | 1 + 2 with *Find*, no scrolling |
| One answer scale for all 52 questions | 3 | 3 |
| A rule, and a look at all rules | 3 + 1; there was no overview | 4 |
| Preview at two widths | 2, cut at the edge | 3 |
| Publish and collect a response (without the answers) | 4, the list at the end of the page | 4 |
| Export and analyze the responses | 2 | 2 |
| Restart and go on | the draft was lost | 1; opens at question 26 |

| In view at 1366x768 / 1920x1080 | Before | Now |
|---|---|---|
| Width of the wording field, pixels | 300 / 300 | 724 / 1,278 |
| Questions of eleven in the list | 3 / 7 | 9 / 11 |
| Items of an import of 120 | 1 / 7 | 6 / 16 |

These numbers were read from pictures of both versions, with the sidebar open. The number of clicks did not fall much, and it was not made to fall by leaving decisions out. What changed is that less is hidden and nothing is lost. A page of 52 questions is drawn in 44 ms (50 before), and a letter takes 18 ms with its saving to disk (25 before, without).

**Looked at** in pictures at 1366x768, 1440x900 and 1920x1080, at 125, 150 and 175% of a 1366x768 screen, in English, Latvian and Russian, light and dark, with the sidebar open and closed. This was done on Linux in a browser, not on a Windows desktop, and not with a screen reader.

**Not in this decision:** the Analyze and Reports pages keep their layout; the project page keeps its width; drafts are not part of a project's backup (a questionnaire file carries one, D46); a draft that two windows edit at once is not merged, the last one saved stays.

**Pinned by** `tests/test_questionnaire_workspace.py`, `tests/test_questionnaire_drafts.py`, `tests/test_import_workspace.py`, the checks `questionnaire-rapid-typing` and `questionnaire-120-item-60` in `tools/workspace_state_checks.py`, and the Windows journeys of the imports and of the responses, which now read the saved draft.

## D46. A questionnaire travels as a file of its own (owner)

The owner asked on 2026-12-24 for questionnaires that can be given to another installation: the definition alone, safe to open, and never over what is there.

**What was there.** A project's backup carries its questionnaires as databases with the responses in them. The codebook describes a dataset. A draft is the program's working file and names the project and the source document. None of them is a questionnaire that may be given away.

**Decisions**

- **One JSON file, `.questionnaire.json`, with a format version** (`docs/QUESTIONNAIRE_EXCHANGE.md`). The questions have the field names of the storage and the codebook, so there is one model and no second builder. It is text that a person can read and a later form or web survey can use.
- **The definition and nothing else.** The writer copies named fields. Responses, data, projects, the name and path of the source document, people's names and keys are not among them; a test puts such values beside a questionnaire and looks for them in its file.
- **Passing on is a statement of the researcher.** Saving asks whether the questions are the researcher's own, may be passed on by permission or licence (which one), or are only for another computer of the same person. Nothing is chosen in advance, and the program says that permission to use an instrument is not permission to share it.
- **What is opened is somebody else's data.** It is measured, parsed strictly (a name twice, a wrong type or a newer format stops it with a reason) and shown in a summary first: what it holds, whether it was changed after saving, what the sender states, what this version cannot keep, what has to be corrected, and which versions of the same questionnaire are here.
- **It becomes a draft.** Published versions and responses are not touched; publishing the draft makes the next version of the same questionnaire.
- **The sender's confirmations are information.** The researcher who will use the questionnaire confirms the wording and codes, the scoring and the right to use it before publishing. A version keeps who sent what and when it was confirmed here.
- **A fingerprint, not a signature.** It shows damage and changes. It does not prove an author, and the program does not say so.

**Proposed and not done:** a form for respondents as one offline HTML file, and the response file that it and a web survey would share. It is feasible for desktop browsers. The document says what speaks against doing it now: a response file is readable text, phones have to be tried first, and the rules would exist twice. Recommendation: together with the web survey.

**Pinned by** `tests/test_questionnaire_file.py` (academic, social and marketing questionnaires in English, Latvian and Russian there and back, 300 random ones, questionnaires from before versions, spoilt and hostile files, the page from one program to another; the document's tables against the code) and the Windows journey *portable-questionnaire*, which reads the file and the storage itself. The journey passed on the packaged and on the installed program (CI of `2112118`). Before that it had passed on the stand-in window and stopped on Windows, because the stand-in listed icons and the page's first row in another way; it follows Windows now.

## D47. The program describes itself, and the website is compared with it (owner)

The owner asked on 2026-12-24 for product information that the website can read, for a way to notice that the two have drifted apart, and for an update that is safe and reviewed.

**Decisions**

- **One file of facts at a commit** (`tools/product_facts.py`, `docs/product/PRODUCT_FACTS.md`). What the code has in a registry is read from it: methods with their roles and options, languages, question types, formats, Handbook articles, names on screen, scenes, journeys. The file refuses to describe changes that are not committed.
- **A registry for what code cannot say** (`docs/product/capabilities.json`): 44 capabilities and all 25 methods, each with one of six statuses (*verified, implemented, partial, experimental, planned, absent*), its limits and its evidence. A test checks that the evidence is there. *Verified* means that something independent agrees or that the packaged Windows program was walked through; a document alone is not enough.
- **What no person has checked stands in the same file**: Windows by hand, a screen reader, native speakers, a methodologist, files of IBM SPSS Statistics, desktop Word.
- **The comparison and the update belong to the website's repository** (`docs/SYNC.md` there): a snapshot, a report of differences, claims held to the statuses, pictures compared scene by scene, an update from a commit that a person names and whose checks passed. It prepares files for a person and publishes nothing.
- **No automation across the repositories.** Nothing runs on GitHub for this, and no token was made. The website's document says exactly what a workflow would need.

**What the registry found when it was written.** The tests of the chi-square test and of the comparison of two groups held numbers, but nothing independent stood behind them. Both are calculated again from their definitions now (`tests/test_groups_and_tables_truth.py`: Welch's *t* with its interval and Hedges' *g*, the Mann–Whitney test by ranks and by all splits of small groups, χ² from the margins, Fisher's exact *p* from all tables). The engine agrees everywhere; no formula was changed.

**Pinned by** `tests/test_product_facts.py` here and `tests/test_drift.py` in the website's repository.

## D48. The PDF library is current, and lines are told apart by where they stand (owner)

GitHub reported CVE-2026-150312 in `pypdf` before 7.2.0 on 2026-12-22: a small PDF made for it takes very much memory. The program reads PDFs that the researcher opens (questionnaires, the research library). It was reproduced here: a file of 57 KB took 2.8 GiB and 11 seconds with 6.21.4, and takes 0.2 GiB and 1.3 seconds now. The owner chose the update as a step of its own, with a new check of the import.

**Decisions**

- **7.4.2, the newest release, and nothing else.** 7.2.0 repaired this weakness; four later releases repair others of the same kind (font tables, ASCII85, images kept in memory). The lock moves this one package (`docs/STAGE368_BUILD_LOCK.md`). A test refuses a lock below 7.2.0.
- **A line change is where the text goes back to the left on another baseline.** pypdf 7 writes a space where 6.21 glued two lines together, and the import had taken the missing space for the sign of a merge. Without a change it read 10 of 28 items of a form with labelled answer cells. The page's geometry says the same with any version.
- **A line is looked for among the whole lines of the page first.** A form repeats its wording; the missing space had hidden wrong matches by accident.
- **The library names a page it could not read.** pypdf refuses a page that asks for more than its limits; such a page was stored empty without a word. Documents read by the former version are offered for reading again (chunker `passages-3`); nothing is read again by itself.

**The check of the import.** 187 PDFs: 70 synthetic questionnaires (matplotlib, LibreOffice, Chromium; English, Latvian, Russian), the three Handbooks, and 114 public samples of the pypdf project, read by both versions through the program's own functions, and the changes of every file looked at. Of 789 questions whose text is known, 530 were read word for word before, 410 with the new library and the former program, and 746 now. Of the other 43, 28 belong to one form whose letters stand as far apart as its words, 12 have a word divided at the end of a line, and 3 have a number with a full stop at the beginning of a line. pypdf 7 alone repairs words and lines ("troublem akers", "01/31/2009", the lines of Google Docs) and takes about a quarter less time. In the text of the research library about 6,500 places changed, nearly all only in their spaces ("zumR2" is "zum R2"); one synthetic form with widened gaps between letters got divided words there, which the import of questionnaires repairs.

**Older defects the check found, repaired as well** (`docs/VISUAL_OCR_IMPORT.md`):

- the label of a narrow column that runs up or down the page was read letter by letter, and a page whose text is turned gave no question at all;
- type slanted by the writing program lost its spaces ("предложениянамбылодостаточно"); a line was cut at a raised sign (`m²`) and at the hyphen of a divided word; joined letters ("satisﬁed") stayed in the question, where a search does not find the word;
- in a table, a label of two lines was read by its last line ("disagree" for *Strongly disagree*), with its code inside it, and the codes of the row stayed at the end of a statement of two lines;
- a statement lost its last word when that stood alone on its line. That was the most frequent of all.

A scale read from a document stays a proposal: the researcher confirms its labels and codes before anything is imported, as before.

**Pinned by** `SpacingRepairTests` in `tests/test_brief_cope_import.py`, `GeometryMatrixTests` in `tests/test_matrix_reconstruction.py`, `ScientificQuestionnaireTests` in `tests/test_scientific_survey_import.py`, `HostileFileTests` in `tests/test_library_hardening.py` and `LockFileTests` in `tests/test_build_lock.py`.

## D49. The import page speaks the language of the interface (owner)

The page itself was translated, but what the importer writes was not: its notes at a question ("Shared scale s1 (…) from header+matrix evidence on page 2 — proposed, not verified."), the warnings of a form, the problems of a scale, the reasons why a review or a file is refused. The owner asked for them after D48.

**Decisions**

- **The review keeps the English texts, and the page translates them when it shows them,** as the results do (D35). The classic interface shows them as they are, and the program looks for some of them by their words ("Edited manually", "not a shared scale"). A saved review stays readable in any language.
- **One table, `import_wording.SENTENCES`:** 162 sentences, each beside its English original, recognised as a whole by `result_language.Wording`. Numbers and the words of the document go over as they are. A sentence that is not in the table stays in English as a whole.
- **English has plain words too** where the importer's sentence names what only the program knows ("matrix pdf_text_layer-p1 row r1") or sends the reader to the classic interface ("Response scale review"). The three languages say the same thing.
- **Nothing can be forgotten silently.** A test reads the source of the importer and fails when it finds a text without a translation; what never reaches this page is listed in the test with the reason. In the other direction, a sentence of the table that no module writes any more fails too.
- **Why a file cannot be read** is said for a person: damaged, not a PDF, protected by a password, open in another program. The words of a library stand behind it in brackets.
- **The titles and labels of the document are never translated,** only what the importer adds to a title ("— version unverified", "— part 2"). The section of a draft whose document names none is *Imported questions* in the language of the interface.

**Defects found on the way, repaired as well**

- **A gap in the item numbers was a dead end.** With item 14 missing between 1 and 28 the page asked for its three confirmations, said that everything was ready, and then refused the draft in English; only the classic interface could confirm the gap. The numbers are named now beside *Item count and order match the source*, and that confirmation stands for them. Without it the draft is refused as before.
- A note went on saying that a scale is not verified after the researcher had confirmed it. It says who confirmed it now.
- Only the first three warnings of a form were shown, without a word about the others. They are in a folded list below.
- For a form with its answers after every item the page said *item_block*.
- The confirmation of the right to use an instrument was cut off at the edge of its card, because a checkbox does not wrap its label. The label is shorter, and what counts as a right stands below it.

**Not done:** an item that the source has and the importer missed cannot be added on this page, only later in the draft. No native speaker has read the texts (`DRAFT_TEXTS.md`).

**Pinned by** `tests/test_import_wording.py`.

## D50. An item that the import missed can be added, and fewer are missed (owner)

D49 left one case open: the source has an item, the program did not read it, and the researcher could only confirm that the item count matches, which was not true. The owner asked for a way to add it.

**What was found first.** Why items are missed was tried on forms with spoiled numbers, and the reader itself turned out to be the larger problem. It went on after one unreadable number and gave up after two in a row: 13 of 28 items were left, or the item before held all the others in its wording, and nothing was said. One missing number was reported, but its statement was often joined to the item before it.

**Decisions, the reader** (`item_numbers.py`)

- **A number that can be told is taken.** `l4.`, `1 4.`, or `14` without its full stop is item 14 when 13 stands before it and 15 after it. The item says so in a note and waits for a look at the source. "14 days before today" inside item 13 is no item, because the real 14 follows; `B) now and then` is none either.
- **A form goes on when its numbers do.** Up to ten numbers in a row may be unreadable; the numbers after them have to follow in small steps. Each missing number is reported.
- **What stands there is kept, not guessed at.** The lines between the two items are kept for the missing numbers, without the answers. They are not joined to the item before any more, and they do not become items by themselves.

**Decisions, the page** (`added_items.py`)

- **The gap is shown where it is:** in the list, between its neighbours, with the text that the source has there. *Add item 14…* opens the form with that text in it and marks its line in the source. The last step and the note about the document's own item count lead to the same form, and one at the end of the list takes any number.
- **An added item is answered like the items beside it:** on their shared scale, with its codes if they are confirmed, or with their own options when both have the same. Where they differ nothing is guessed: it is a text question until the draft.
- **It stays a proposal,** with the note that the researcher added it, among the items that need attention. It can be taken out again; an item that was read from the document cannot.
- **It is part of the saved review** and comes back with it. A program from before this decision does not know the entry, finds another number of items and opens the document as it reads it, which it says.

**How well it works.** 79 synthetic forms of three producers are read as before, except three, which are read better. With 6 to 30% of the numbers spoiled at random (705 of 6,470), the old reader lost 804 items without a word, and the new one 12: the last ones of their forms, where nothing follows. 182 are reported as missing, all of them with their text: 164 word for word as in the undamaged form, 16 but for spaces, 2 more complete than there. 894 texts that are no questionnaires, mostly licences and manuals, give what they gave before, except 19: 12 now also report that item 1 is missing, 6 have more items (34 together), because a numbered list goes on after a gap, and one has another wording. Reading takes as long as before.

**Not done**

- A line that the program took for an item although it is none can be removed only in the draft. *(Done in D51.)*
- An unnumbered Word table is numbered by its rows; a row without answers that is an item after all cannot be put between them.
- A list whose first item has one or two words is still not recognised as a form.

**Pinned by** `tests/test_unread_items.py`, `tests/test_added_items.py` and the Windows journey *import-gap*.

## D51. A line that is no item can be left out, and every numbered list is read in its place (owner)

After D50 a line that the program had wrongly taken for an item could be removed only in the draft. The owner asked for it on the import page.

**What was found first.** Where wrong items come from was tried on questionnaires as students write them. The reader followed one sequence of numbers through the whole document. "Your age, your year of study, do you work" are 1 to 3; the statements after them begin at 1 again, and statements 1 to 3 were lost without a word. The steps of an instruction were read as items, the first items were lost, and the page said "found 20 of 20". A table among the questions, numbered answers, the line "2. pielikums. Anketa" and the aims of a study did the same. So the reader came first again.

**Decisions, the reader** (`form_parts.py`)

- **The numbered lists are found before the items are read.** A number continues the list that waits for it. Where two wait for the same number, the lines decide by what they look like: answer cells at their end, a question mark, a place to write. The words of an item decide nothing, so it works alike in all languages.
- **A list of its own is a form of its own.** The researcher chooses one, as before with forms under headings. A table that stands among the questions is moved after them, and the questions go on.
- **Numbered answers go to their question**, also under short titles with sentences to choose from.
- **A line that names a part is a heading:** "1. daļa. Par Jums", "II часть", "Part 2". It is the title of a form, or the section of the questions under it. "2. pielikums" and "1. tabula" are titles, not sections.
- **A short list beside a form, with nothing to answer in it, is no form.** It is kept out. Where nothing tells the two apart, both are offered.
- **Nothing is left out in silence.** Every line that looks like an item and is in no form is named on the first step, with a button that opens the form for adding it. That includes the rows of a PDF table without item numbers, which cannot be read yet.
- **Rows of a Word table that name the rows under them are no items:** one cell across the table, the header printed again, a row of sums. They moved all numbers after them by one.
- **What stands under a statement is told from its wrapped end** by the room on the line above: a word that had room there was not wrapped. A last single word in a narrow column is joined now, and a heading is not. Where it cannot be told, the item says so.

**Decisions, the page** (`dropped_items.py`)

- **One click: "Not an item",** at the top of the open item, in sight. The next item opens under the line that was left out. For several lines one after another the button stays where it is from the second one on.
- **The line stays in the list where it stood,** marked, and can be put back as it was: wording, scale, reverse key, place in the source. The last step says how many lines were left out.
- **Its number is not called missing.** The researcher has looked at it. Where the source prints numbers, the others keep theirs, and an item with that number can be added. Where the program counted the rows itself, those after it move up by one, and so do the numbers in its notes.
- **Reverse items stay right.** What the researcher confirmed goes with its items; what only the source says counts the items as they are now.
- **It is part of the saved review.** A program from before this decision does not know the entry and opens the document as it reads it, which it says.
- **The open item is in sight.** Pressing the buttons in a window showed an older fault, there since stage 36.5: the page scrolled to a row before the window had laid out the change, and so to where the row had stood before the item above it was closed. In the desktop window all of 48 moves down a list with Alt+Down ended too far, most by a whole editor (477 px), with the text of the item out of sight; in a browser 23 of 60. A first repair waited for the window's answer and then 50 ms. That was not enough: on a busy computer 13 of 48 still missed, and one in the installed program on Windows. No pause is long enough for every computer, so the window says itself when it has laid the change out (`WorkspaceApp.laid_out`: a strip without a colour, one pixel wide, gets another height, and the window reports it). That took between 70 ms and 1 s; 0 of 96 missed in the desktop window and 0 of 60 in the browser. This holds for every page that scrolls to a row or a section.

**How well it works.** 3,000 questionnaires were put together at random from invented blocks (questions about the respondent, statements, questions with answers, tables among them, steps, headings of five kinds, three languages), other ones than those used while the reader was written. Of their 50,013 items the former reader lost 17,759 without a word, in 2,229 questionnaires; the new one loses 41, in 25, and names 169 more as lines in no form. 18 invented questionnaires were made in Word and turned into PDF: of the 36 files the former reader read none whole, the new one 33; the other three have a PDF table without item numbers. The 79 forms of D50 are read as before, and five of them better.

**Not done**

- Several parts cannot be taken into one draft; each form becomes a draft of its own, as before (they can since D52).
- The rows of a PDF table without item numbers are named, not read. In Word they are read.
- Items that are numbered in two levels ("2.1.") are named, not read.
- A short list of statements without answers or an explanation beside a longer form can be taken for steps. It is named then.

**Pinned by** `tests/test_form_parts.py`, `tests/test_dropped_items.py`, `tests/test_scroll_to_row.py` and the Windows journey *import-parts*.

## D52. The parts of a document as one questionnaire (owner)

Since D51 a questionnaire in parts is read whole, and each part became a draft of its own. The owner asked to put the parts together.

**What was found first.** Each part becomes a page, and the page needs the heading that the part has in the document. The reader knew English headings by their capitals. "Vispārīga informācija" and "Общие сведения" have one capital, as every sentence has, and those parts were called "anketa — part 2". Of 9,794 forms with a heading above them, in 6,000 invented questionnaires, 3,565 had it. So the headings came first.

**Decisions, the headings** (`form_titles.py`, `form_parts.py`)

- **A heading is told by where it stands,** right above the questions, and by what it does not have: a full stop, a number, a blank to fill in, a verb that says what to do. The head of a table, a row with answer cells and "Latvijas Universitāte" are none. "Jūsu atpūta:" is a heading too, unless it waits for an answer ("Jūsu dzimums:") or is about the answers ("Vērtējuma skala:"). "Cik bieži pēdējā mēneša laikā:" names the page when the part has no other heading: without it the respondent would not know what is asked.
- **The document has a title too.** It names the questionnaire that the parts make. A document that begins with "About you" has none: a line that is also the heading of the first part is the title only when it alone names a questionnaire ("Aptauja par …"), or when an introduction stands under it.
- **The steps of an instruction under the name of a part are no form,** and the name is that of the form after them. A plain list is taken for steps when most of its entries speak of the statements, the rows or the answers, and nothing stands under them. "Your sex (one answer)" stays a question.
- **A heading only names.** No question depends on it. A review that was saved under the former title is restored.

**Decisions, the questions** (`form_parts.py`, `repeated_choices.py`). Joined parts make it matter in which one a question lands, so that was measured too, and two old faults came out.

- **A question stays in its part.** Part 1, with numbered answers under some of its questions, waited for the next number and took it from part 2. Only numbered answers count as such now, and the line right before says where a list goes on. When a number cannot be read, and its row stands there without one, the list goes on after it, also when another list waits for the next number.
- **A question keeps its own answers.** Where most questions have the same numbered answers, those with others got the answers of the rest, or lost their last one ("3) I do not know"). Such a question is read with its own answers now; the rest share their scale as before. "(1) yes" and "1 - yes" are read as answers, unless they explain the numbers of a table under them. On scanned pages, where the reading loses answers, a difference is reported and not taken over, as before.

**Decisions, the parts** (`joined_parts.py`)

- **Nothing is joined by itself.** With several forms the page offers one button for all of them. A form can also be reviewed alone, added to another one, or left out. Two forms with mostly the same statements are pointed out: they look like two versions of one instrument, and a study usually takes one of them.
- **Each part is a page with its heading,** in the order of the document. Every part counts from 1, so its variables and its scale get the number of the page: `import_p2_q001`, `import_p2_s1`. A form that is taken alone keeps the names it had.
- **Each part keeps its own review:** items compared, corrections, items added and lines left out, its scale, and what is typed and not applied yet. The three confirmations are about the document, so they are given once. A part that is added later opens them again.
- **The parts stand under each other** in steps 2 and 3, the one under review open. Alt+arrows, F8 and F9 go on into the next part. The status line, which a screen reader reads out, names the part that is entered.
- **What is still open names its part,** and the last step has a button to it. A questionnaire has at most 200 questions and 20 pages; the page says so before the draft.
- **A stated number of items** can be that of one part or of all together. A line that is in no form is added to the part that it stands in.
- **The choice is saved with the review.** A program from before does not know the entry and opens the part that was on screen. A part that reads differently now stays taken, and everything in it is open again.
- **The source of the draft names the parts.** The questionnaire file (D46) is unchanged.

Two small faults on the way: the search field of the questionnaire builder had 45 pixels beside the button "Pievienot jautājumu", and its label was broken into letters; it has a row of its own now. A scale whose printed words were not read was named "/ / /"; it is named by its codes.

**How well it works.** The 6,000 questionnaires were put together at random from invented blocks in three languages; half of them have the steps of an instruction also under the names of their parts. 8,689 of 9,364 forms have the heading above them, most of the others the title of the document. Of 1,500 more, most of them with a colon after their headings, 2,546 of 2,768 forms have it (401 of 2,882 before). Of 8,920 steps 328 are read as items (2,280 before), of 100,577 items 77 are lost without a word (143), and 4 forms mix two parts (147). In 1,400 questionnaires with numbered answers, where some questions have others than the rest, 1,137 had a wrong answer somewhere, and 9 have now. The parts of 6,271 other questionnaires were joined, 15,100 parts with 106,431 questions and 6,140 reverse items: every question is there once, in its order, on its page, under the heading of its part, with a name of its own, its scale and its direction, and a questionnaire file gives the same back. The 36 whole files of D51 and the 79 forms of D50 are read as before. In the desktop window 66 of 66 moves with Alt+Down through three parts ended with the open item in sight. 2,493 random presses, keys and corrections on the page, with the document opened again 112 times between them, left it in order after every one.

**Not done**

- The parts keep the order of the document. Questions can be moved in the builder.
- The parts of two documents cannot be put together.
- Two parts with the same answers keep two scales. Nothing says that they measure the same, so the researcher joins them in the builder.
- A list of steps in a document where nothing shows how the statements are answered is still offered as a form.
- Where numbers cannot be read, the questions around a table inside a part can still get into the form of the table.
- The rows of a PDF table without item numbers are named, not read, as before.

**Pinned by** `tests/test_form_titles.py`, `tests/test_form_parts.py`, `tests/test_joined_parts.py` and the Windows journey *import-whole*.

## D53. The import closed for now, every item accounted for, and pages that can be worked with (owner)

The owner asked to finish the import of questionnaires, without turning it into a development of its own: tables without item numbers, numbers of two levels, and an account of what became of every item. Beside that: the pages of the questionnaire workspace, the comparison of the website with the program as a button, and a roadmap that agrees with the program.

**What there was at the start** (the registry, `docs/product/capabilities.json`, read against the code and the tests)

| | |
|---|---|
| Compared with something independent, or walked through on the packaged Windows program | plan and traceability, offline library, questionnaire builder, drafts and versions, questionnaire file, questions with several answers, opening data, SPSS files, measurement levels, preparation, scales, method advice, batch analyses, checks, charts, Word report, provenance, reproducibility package; 25 analyses |
| There, with tests of their own only | checks of the plan, interpretation, numbers of the report's language, layout of the Word files, supervisor review, Handbook, three levels of presentation, updates |
| Partly there | responses (on this computer only); import (layouts differ); intervals of effect sizes; the report's and the interface's Latvian and Russian (no native review); three programme profiles; R code; accessibility (no Narrator); Windows (no manual acceptance) |
| Experimental | the AI assistant: no real provider was tried |
| Planned, nothing to use | sample size, offline form, online survey, selecting and weighting cases, further models, web version, macOS |

Of what this milestone is about: rows of a PDF table without numbers and items numbered 1.1, 2.1 were named on the page and not read (D51), and unnumbered Word tables were read only when their answer cells had digits. Items could be added, left out and put back (D50, D51), but no place said how many had become what. The four steps of the import took two or three rows. Flet keeps the label of a check box on one line and cuts it. One question could be changed at a time, or the scale of a whole section, without a way back.

**Decisions, the import** (`page_tables.py`, `pdf_tables.py`, `table_forms.py`, `item_levels.py`, `word_text.py`, `plain_questions.py`)

- **A row of a table is an item for what stands in it,** not for a number: words on the left, answers or empty cells under answer labels on the right. The words get their places from the page, the cells from its rules or, without rules, from the answers that stand under each other. The head of the table, the same head on the next page, headings, sums and notes are no items; each of them is named with its reason.
- **No number is said to be printed that is not.** The items of such a table have places, and the page, the messages and the draft say so.
- **Numbers of two levels are kept as the source prints them,** beside the number that the program counts by. They are numbers only when they follow each other as such and something is asked after them; dates, versions, decimals and numbered headings are none.
- **An ordinary question without a number is offered, never taken.** It is named with its page, stands at its place in the list, and is taken with one click, or all of them with one button. Its answers go to it; they had gone to the statement above.
- **Word files are read as Word prints them:** automatic numbers and bullets, boxes of symbol fonts, content controls, blanks made of underlined tabs. None of these is in the plain text that was read before.
- **What a document says about scoring is shown over the scale.** The program had noticed such lines and shown them to nobody. A line that is nothing but a sentence about reverse-keyed items puts their numbers into the field, in three languages; the researcher confirms them, as before.
- **Bounded.** Scans of such tables are proposed with what OCR gives. Pairs of opposite words, and in Word files the lines of text boxes and of tables inside a cell, are named and not read; two sets of answers for one row get no scale.

**Decisions, the account of the items** (`item_counts.py`)

- **It has to come out even:** read, minus left out, plus added, is what goes into the questionnaire. Beside it: compared with the source by the researcher, not compared, with a note, missing, confirmed as absent, lines like questions that were not taken.
- ***Compared* counts only what the researcher marked.** That the program has no note on an item is not shown as a check anywhere.
- **The first and the last item are shown,** because an item that is missing there leaves no gap in the numbers. An item can be added at any place, also at both ends.
- **The same numbers are kept** in the draft, the published version and the questionnaire file (`source.items`), and stand on the first page of the questionnaire, with the number of questions there now when that differs.

**Decisions, the pages**

- **The four steps have one row,** each with a mark (done, something to look at, nothing to do, open) and how far it is; the sentence is the tooltip. What is next and the counts stand at the foot of the page, always in sight.
- **A text to confirm is read to its end** (`wc.check_line`): it breaks, a click on it ticks the box, and it is one stop for the keyboard and one check box for a screen reader. No text was shortened. Used for every confirmation, consent and privacy statement. In Russian the statement that the research data identify nobody had ended in the middle of a word.
- **The edge between two panels can be dragged** (`workspace_panes.py`); a double click or a button gives the usual width back, and the width is kept. Tried in a browser and in the desktop window of the same toolkit on a virtual screen; kept because it follows the pointer to within 12 pixels while it moves and exactly when it is let go.
- **A question that begins like the one above it shows what differs** in the list. A battery of statements with one beginning had looked like one question sixty times.
- **The top bar keeps one row:** a long project name lay over the page.

**Decisions, several questions at once** (`question_groups.py`)

- The list gets a box at every question. The chosen ones get one answer scale, the name of their scale, the mark for reverse-keyed items or another page, are copied with the rules between them, or are deleted. The panel shows every scale with its reverse-keyed items.
- **Every such step can be undone,** and so can *Use in the whole section*, which had replaced typed labels for good.
- Left for later, because each is more than a small change: codes edited in one place for all questions that share them, a library of one's own scales, more than one step back.

**Decisions, the website** (its repository, `docs/SYNC.md`): *Compare with the program* is a workflow that a person starts with a commit or a tag. It may read and nothing else, looks up the checks of that commit before anything of it is run, and ends with a report, a patch, pictures and the built pages for a person to look at. It deploys nothing and approves nothing. It was tried on copies with a version that looks the same and one that does not, and ran twice on GitHub: `6d63e18`, whose checks were still running, was refused before anything of it was run, and `a734227` went through to a report that is word for word the one made on a computer. The website's repository has that update; nothing is published.

**How well the import works now.** The questionnaires are invented and put together at random in three languages, printed by LibreOffice and by Chromium; the numbers are items. *Before* is `a100a35`. The first table is a set of 80 questionnaires at its first reading, with a version that had not seen it; the one fault that it shows was repaired after that.

| | Word | PDF of LibreOffice | PDF of Chromium |
|---|---|---|---|
| files, items | 80, 1,637 | 80, 1,637 | 80, 1,637 |
| **read right** | **1,084** → **1,637** | **769** → **1,636** | **750** → **1,637** |
| missing without a word | 553 → 0 | 542 → 0 | 568 → 0 |
| missing, named on the page | 0 → 0 | 319 → 0 | 312 → 0 |
| wrong text | 0 → 0 | 7 → 1 | 7 → 0 |
| taken for an item and none | 2 → 0 | 18 → 0 | 17 → 0 |
| in the wrong order | 0 → 0 | 1 → 0 | 1 → 0 |
| without its answers | 0 → 0 | 265 → 1 | 300 → 0 |
| with wrong answers | 24 → 0 | 127 → 0 | 59 → 0 |
| tables in several forms | 0 → 0 | 3 → 0 | 3 → 0 |
| no place in the source | 0 → 0 | 0 → 0 | 1 → 0 |
| a wrong place in the source | 0 → 0 | 1 → 0 | 1 → 0 |
| files without a fault | 37 → 80 | 2 → 79 | 1 → 80 |
| seconds a file | 0.09 → 0.15 | 0.07 → 0.22 | 0.09 → 0.25 |

*The second table* are the sets that were used while the reader was written, or whose faults were repaired after they had been read once.

| | Word, eight sets | PDF, six sets, both printers | scans, one set |
|---|---|---|---|
| files, items | 640, 14,115 | 840, 18,468 | 24, 454 |
| **read right** | **8,020** → **14,115** | **6,623** → **18,468** | **102** → **427** |
| missing without a word | 6,084 → 0 | 6,515 → 0 | 311 → 10 |
| missing, named on the page | 0 → 0 | 5,259 → 0 | 17 → 3 |
| wrong text | 11 → 0 | 71 → 0 | 24 → 14 |
| taken for an item and none | 11 → 0 | 65 → 0 | 4 → 6 |
| in the wrong order | 0 → 0 | 5 → 0 | 0 → 0 |
| without its answers | 98 → 0 | 1,523 → 21 | 6 → 4 |
| with wrong answers | 349 → 0 | 952 → 0 | 13 → 160 |
| tables in several forms | 0 → 0 | 4 → 1 | 0 → 0 |
| no place in the source | 0 → 0 | 12 → 0 | 0 → 0 |
| a wrong place in the source | 0 → 0 | 113 → 0 | 0 → 0 |
| files without a fault | 224 → 640 | 21 → 838 | 0 → 1 |
| seconds a file | 0.10 → 0.16 | 0.08 → 0.21 | 1.88 → 1.93 |

- **Where a page ends.** Tables drawn by another program, with the end of the page, the rules, the room and the place of the answers at random: 600 files read for the first time by the final version, 15,189 statements. Right with their answers: 2,571 before, 14,979 now; wording wrong 157 → 6, missing 7,816 → 10, answers missing or wrong 4,645 → 194. 3,600 files of this kind, read while the reader was repaired: 87,098 of 88,027.
- **Numbers of two levels:** 7,595 items of 900 questionnaires, none right before, all right now with the number of the source, and so are the 7,773 of 900 others.
- **Lists that Word numbers by itself,** its symbols and controls: 0 of 691 entries before, 691 now; in another set 705 of 705.
- **Ordinary questions beside a table:** of 241, 163 were lost before and 74 read with their answers; now 163 are offered and 78 read, and all 426 statements beside them are right (315 before). In another set none of 242 is lost.
- **The 117 documents of the earlier milestones** were read after every repair. The last ones changed one of them, for the better: an item that had ended after two words is whole. Of 175 reviews that the former version saved 161 open; for the others the program says that the document reads differently now, and that these forms have to be reviewed again.

**Defects found on the way and repaired,** each with a test that failed before:
- A second table that counts from 1 again was glued to a longer first one, with its numbers and its head in the wording of the items.
- The explanation of the codes between two tables ("1 = never 2 = seldom") became an item, with a number that the document does not print.
- At the end of a page the first or the last row of a table could be lost, or the first or the last line of a statement; two tables with one head were taken for one. What the lines of a page have and the rows of its table have not is named now.
- A row of sums became the end of the last statement.
- Lines about scoring were found and shown nowhere; Latvian and Russian sentences about reverse-keyed items were not understood.
- The text boxes of a Word file were left out without a word.
- In the builder a scale was named by its place in the list and meant another one after a change.
- A long project name in the top bar lay over the page.

**What the checks on GitHub found,** in the tools and not in the program. Their first run on the finished code (`6d63e18`) passed 11 of 14 checks.
- One picture of 44 was the loading screen, twelve seconds after the page was opened. Most likely the browser without a graphics card had stopped drawing; that was not seen, it is concluded: the page is drawn within 4.3 s in each of 130 starts here, and once the same browser needed two minutes for a picture and nothing said so. The tool waits up to a minute for a page now, tries a second browser and says so; a program that had not finished its page fails as before (`bc414d5`).
- The new journey counted one compared item instead of two, in both Windows runs. Its driver had clicked item 1 while the head of the list covered it, where Windows lists it as if it were on screen, and had then ticked the item that was open before. It asks now whether the list shows the item (`6147b17`). The failure was reproduced on the stand-in window of the tests before the repair.
- One journey can be started by hand now (`a734227`): ten minutes instead of fifty.

**Not done, and known**

- A scan of a table without numbers: the statements are read, the answer labels often need correction.
- A table with neither rules nor anything in its answer cells is not found. Where the rows have no rules and stand as close as the lines of one statement, two statements can be read as one.
- A sentence about scoring inside a longer text is shown and not understood.
- A statement that a page divides is one item, and only its first part is marked in the source. Where a page ends, rare layouts can still cost the end of a statement; every item is compared with the source by the researcher, as before.
- Two sets of answers for one row get no scale. Pairs of opposite words, text boxes and tables inside a cell are only named.
- The builder takes back one step.
- Nobody has used any of this on a Windows desktop, and no real questionnaire was tried. The checklist is `docs/OWNER_ACCEPTANCE.md`.

**Pinned by** `tests/test_table_questionnaires.py`, `test_tables_that_meet.py`, `test_item_levels.py`, `test_word_text.py`, `test_item_reconciliation.py`, `test_scoring_said.py`, `test_question_groups.py`, `test_workspace_panes.py`, `test_acceptance_files.py`, `test_portable_journey.py`, `test_screenshot_suite.py` and the Windows journey *import-unnumbered*.

## D54. Requirements from one's own documents, checked by a person (owner)

The owner asked for a research requirements assistant: a researcher imports the requirements of an institution, a programme or a journal and makes a reusable profile of rules that a person has confirmed. No further list of universities written into the program, no claim of compliance, and the built-in programmes (D38) unchanged. The full description is `docs/REQUIREMENT_PROFILES.md`.

**What was there and is used again.** The reading of PDF, Word and text with local OCR and its limits (the library), page pictures and word boxes, the settings and the layout of a report (D37 to D40), the section on *Reports* for a programme (D38), panes, footer and filling pages (D45, D53), a file format of one's own (D46). The importer of questionnaires was not copied.

**Decisions, the data** (`requirement_rules.py`, `requirement_store.py`)

- **A profile belongs to the researcher, not to a project.** It stands beside the projects and the questionnaires, with its documents byte for byte. A project that uses one keeps a full copy of the version, so it depends on nothing outside. The project format stays 6: the copy is an entry of its log, which an older program leaves alone.
- **The document's words and what the program made of them are two things.** A rule has the sentence, its page and place, and beside them the kind, the value in one unit, what it holds for, how strong it is, and the words that limit it. A correction keeps what had been read.
- **Doubts are words, never a percentage.** There is no measure that would make a number honest.
- **Nothing about a document is guessed.** Title, date and institution are shown as the document says them, with the page, and become facts when the researcher takes them.

**Decisions, the reading** (`requirement_reading.py`)

- **Fixed patterns, on the computer,** for English, Latvian and Russian: 57 kinds of rules in five groups. No external service; the place where the assistant of D57 (since 2026-12-30: D61) may help later is described and empty.
- **Text is data.** An order inside a document is a sentence. The reader has no way to confirm, send or change anything.
- **What it cannot name is left for the person,** who can write a rule by hand with its document and page.
- **Old PDFs:** letters with marks that stood apart from their words ("Ma ģistra darba") are put back by the repair the importer has had since stage 36, now also in the shared reading. Files without that fault are read as before.

**Decisions, the review and contradictions** (`workspace_requirements_page.py`, `requirement_apply.py`)

- **One rule at a time, beside its sentence on the page.** Confirm, correct, reject, put off. There is no button for several rules at once and no sign that everything is in order: a rule that no check complains about is still a proposal.
- **The program names no winner.** Neither the newer nor the more detailed document counts by itself. Rules that no report can follow at once stand side by side with document, date and words; the researcher chooses one and says why, and until then the report uses none of them. When a rule changes, the question is open again.
- **A newer document confirms nothing.** Its rules are proposals; each says whether the former document had it.

**Decisions, the report**

- **A preview, then a click.** Now, by the profile, where it is written; beside it what is for the researcher, what waits for a decision, what the program cannot do, and how many rules nobody has looked at.
- **Every kind has one of four answers:** a setting of the report, something every report has, something to check, or not supported. A value the program does not have is never replaced by a similar one.
- **A few settings were added** to the layout of the Word file, in a part of its own (`report_layout.py`): typeface, type size, alignment, first line, place of the page number. The usual file is the one of before, part for part.
- **A report stays as it was made.** Applying freezes a version; an exported file remembers its settings and results and can be made again.
- **A profile never touches a result.** Tests compare text, tables and pictures of the results before and after.

**Decisions, passing it on** (`requirement_file.py`): a profile can be saved as a file of its own, from a list of fields. Not in it: documents, file names, notes, projects, data, responses, keys. What the sender confirmed is a proposal for the receiver.

**How well it reads** (`docs/measurements/d54/README.md`). Four rounds; in each the reader was frozen, a person's list of the rules was committed, and only then the reader was run once on documents it had not seen. After a round its documents became exercises.

| Round, reader | Invented guides: found, right of the proposals | Public guides: found, right of the proposals |
|---|---|---|
| 1 | 141 of 180 (78 %), 90 % | 71 of 99 (72 %), 61 % |
| 2 | 115 of 148 (78 %), 94 % | 60 of 78 (77 %), 83 % |
| 3 | 52 of 67 (78 %), 96 % | 47 of 73 (64 %), 72 % |
| **4, the one that ships** | **58 of 85 (68 %), 98 %** | **59 of 77 (77 %), 86 %** |

What it proposes became more reliable; the share it finds did not grow, because every author has words of his own. So about one rule in four has to be written by hand on a new guide, and the page, the Handbook and the registry say so. Of 19 contradictions expected between two documents 14 were shown; none was settled by the program, and no undecided rule reached a report.

**Not done, and why.** No crawling of websites and no download of a guide: the researcher adds the file. No numbers by chapter, no heading sizes by level, no page size other than A4: a report has none of them, and the page says so. No bulk confirmation, on purpose.

## D55. More statistics, a plan for the sample, and references that are not the program itself (owner)

The owner asked for practical statistical methods in three slices: essential methods (D55A), research planning (D55B), and categorical predictors with bounded improvements of the models (D55C). Not the largest number of tests, no second engine, and nothing shipped whose correctness is uncertain. Definitions, references and limits of every method are in `docs/STATISTICAL_EXPANSION.md`; this entry has the decisions and their reasons.

**What was there and is used again.** The registry of methods with roles, options and confirmations; the structured result with its tables; the figures, the report, the translations, the project and the export bundle; the adjusted means of the ANCOVA as the pattern for estimated means; the programmes and profiles of requirements (D38, D54) for a minimum beside the plan. The project format stays 6.

**Decisions, all methods**

- **A new analysis is a new entry of the registry, never a changed old one.** Logistic regression, the linear model and the ANCOVA of before are untouched, and so is every result saved with them. The two models with categories have keys of their own (`logistic_model`, `factorial`).
- **What decides the answer is asked for and has no default:** the reference value, the counted category, the expected distribution, the event, each reference category, the type of the sums of squares, how categories are averaged. Until it is given the analysis does not run, and the page names what is missing. An answer about a category goes when its variable goes.
- **No test chooses a test.** Assumption checks are shown; the researcher chooses, and the alternatives say which question they answer.
- **An effect size gets an interval that was checked by counting,** not the usual one because it is usual. For the rank-biserial correlation the usual interval held the true value in 88 to 89 of 100 samples on average and in 62 at worst, so the program has another one (`docs/measurements/d55/README.md`). Where an interval is weak, the result or the Handbook says so.
- **A refusal is an answer too, and is said in the language of the interface.** The reasons of the engine were English in all three languages, for every method; those of the new methods are translated, and tests bring out each of them with data. The reasons of the older methods stay in English for now.
- **One comparison is no family:** a single comparison has no adjusted *p*, in the engine, the figure and the report.
- **What was chosen is named wherever a result says where it comes from.** The report named the event, the reference categories and the typed values; the page (*Provenance*) left them empty, because it had code of its own that knew lists of choices only. Both use one function now (`research_report.option_value`). A category of the data with a name such as *Yes* is no longer translated as if it were a word of the program.
- **What the page has is seen.** The names of the models are long, and three things came of it: a label broke into two lines over the text above it, an answer in a field was cut, and in Russian the *p* of a table stood outside the card of a window of 1440 pixels without a sign. A field is now as wide as its label and its longest answer need (at most 560 pixels), the heads and names of a wide table take two lines, and a table that is still wider shows its scroll bar all the time (`tests/test_room_for_text.py`). This holds for every method.

**Decisions, essential methods (D55A)**

- *Compare with a known value* and *Compare repeated measurements* are the ways to the new tests; no flat list of tests was added.
- A question with several answers is compared between groups answer by answer, with the answers as one family of tests, and as a whole with the correction of Bilder and Loughin (2004) and by permutations with a fixed seed, which stands in the result. The uncorrected sum gets no *p*.
- Expected counts are accepted only when they add up to the sample. Others are refused with the sum, because they would be read as proportions without a word.

**Decisions, research planning (D55B)**

- **A page of its own that needs no data and no project.** Four things are kept apart in words and in the record: the sample for a power, the smallest effect a sample can find, the sample for a width of an interval, and what an interval of a finished study says.
- **No power from the observed effect.** The page says why, and there is no field for a result.
- **The decision is the researcher's:** the number to recruit, the source of the assumed effect and a reason; without a reason nothing is kept. A plan is an entry of the project's log and never changed; it can be withdrawn. Made after the first test of the project, it says so.
- **A minimum of a programme or profile stands beside the estimate** and never replaces it.
- **Exact tests are planned with their exact power** (binomial, McNemar, and Fisher up to 1,000 people per group). It goes up and down with every person, so the number given is the one from which on it stays at the goal in the sizes looked at.

**Decisions, models (D55C)**

- **Separation is looked for before the fit,** by a linear programme (Konis, 2007), and the analysis stops with the names of the predictors. A Wald interval around an odds ratio of 10⁸ would look like a result.
- **Almost separated data do have an estimate, and it is given with a warning that stands first.** The sign is a standard error of the log odds above 2, per standard deviation and at the means, so that neither a unit nor a zero decides about it. It is a convention, and it changes nothing by itself.
- **The numbers shown first are those that one number can describe.** With a product term the page starts with the tests and the odds ratios outside the product, not with the odds ratios of its two predictors. A predictor that the product names stays in its own list; before, it was called "already chosen" there and could not be ticked again (since Stage 37, in the linear model as well).
- **An odds ratio beside a product holds where the other predictor is 0.** When nobody has that value, the result says so, and the quantitative predictors can be mean-centred, as in the linear model. The default is no: the researcher asks for it.
- **Limits are written into the analysis:** at least five of the rarer outcome for each column, up to 24 columns and 12 categories; a warning below ten.
- **Type II and Type III are both offered with what they test, and neither is preselected.** Type I is not offered: it depends on the order in which the variables were chosen.
- **Two ways, not three.** Three-way designs, covariates in the factorial model, and robust standard errors for these models are named as not done.

**How it was checked.** Every method was compared with calculations by other software or from the definition (R 4.3.3 with its own functions and ten packages, published tables, hand calculations, simulated studies): 96, 160 and 87 stored cases, with versions, parameters and tolerances (`tests/reference`). A call of the same library function twice is not counted. R code of the bundle, in base R, is a third way for the new analyses, to 1e-9. Random data are compared as well, by three tools that anybody can run (`tools/compare_essentials_with_r.py`, `compare_plans_with_r.py`, `compare_models_with_r.py`): 170 tables with 9,408 numbers, 200 questions with several answers, 1,731 effect sizes with their intervals, 390 planned samples, and 720 data sets with 50,044 numbers for the two models. All are the same, to 1e-8 or better (GVIF 1e-6). That is a comparison of calculations; **no statistician outside the project has reviewed anything.**

**Defects found on the way and repaired**

- SciPy's non-central *t* gives no number far out in its tails; an early planner took that for enough power and said five people. The planner averages over the χ distribution itself, a guard refuses what is not a number, and a test holds both.
- *Repeat with changes* lost options that differed from the defaults.
- Descriptive statistics of several variables counted as tests of the project (`6689c5c`, a commit of its own).
- The layout of a figure for the page (D39) measured the numbers under an axis as if every axis were linear, and stopped at the logarithmic one of the odds ratios. The report then had the figure of the screen in its place, in English and without the page's layout. It measures them as they are drawn now (`949e3d7`; the message of that commit says that the report could not be written, which is not so).
- The odds ratios of the new model chose their decimals themselves, past the rule of D40. They follow it now.
- The comparison with R on random data found what the stored cases had not: an odds ratio of 2 · 10¹⁸ from almost separated data without a word about it, and an analysis that ended with *math range error* when the zero of a predictor was far from the data. Both are answered in words now (above).
- `test_the_r_unprotect_is_the_program_s_restore` had been wrong since D25 and was always skipped, because the CI had no R. It is repaired, and the Linux job installs R, so the R code of the bundle is executed there.

**Not done, and why.** Ordinal, Poisson, multinomial and mixed models, CFA and SEM, survey weights, survival and time series: later and one at a time, each with its own reference. No automatic choice of predictors. No plan for models with several predictors: the answer would rest on assumptions that nobody can name before the study.

## D55D. A package for an independent statistical review, and what its data found (owner)

**The need.** There is no statistician outside the project at the moment, and the owner did not want to wait for one: *"prepare the independent statistical review package"*. Whoever comes later should be able to begin on the first day, without the program and without us. **The review itself is open.** The package says so on its first page, the registry says so (`human.statistician`), and a test looks for any sentence that claims otherwise.

**What was there and is used again.** The 343 stored reference cases with their R scripts, the invented example data of the Handbook, the comparison tools on random data, the program's own report page for the example reports, the Handbook's typesetting for the documents.

**Decisions**

- **Two sides that do not touch.** `review/reference` is R alone and works from the data files; `review/program` is what the program calculated; `review/compare.R` lays one beside the other. No script reads a number of the program, and a test looks for it. The definitions are written so that a third implementation can be made from them.
- **A case says beforehand how far two numbers may differ, and why.** The allowed difference stands beside each reference value. Numbers with chance in them are held to four standard errors. Statistics that consist of rounding errors only are named and not counted as agreement.
- **Data that are meant to fail.** 72 ordinary cases, 18 at the edge, 8 with missing values, 18 against the assumptions, 24 that lose digits; ten of all have to be refused, and what R does with them is written down.
- **Published test problems with certified values** (NIST StRD) are downloaded by the script and not passed on by us.
- **The checklist asks for judgement, not for repetition:** 30 methods, 20 choices with their alternatives, reports, limits, and a conclusion with a signature. That two programs calculate the same is something a machine can show; whether it is the right thing to calculate is not.
- **The sources live in the repository, the archive is made from a commit** (`tools/review_archive.py`), with a list of checksums and the commit in it. The archive is not kept in the repository, and nothing of it is in the installer.

**What the data of the package found in the program, and what was done** (`bdfda30`)

- **A predictor that is a copy of others got numbers.** Ordinary regression, path models and moderation solved the equations whatever the columns were: *y* on *x* and a copy of *x* gave *b* = −1,869,514 with *p* = .020, and a mediator that nearly copied the predictor a "significant" indirect effect of 1.87 million. Every model now asks first whether the columns can be told apart, by the rule of R's `lm` (less than 10⁻⁷ of a column is left when the ones before it are taken out), and stops with the name of the column that repeats the others. The same rule tells a copy from a predictor whose numbers are merely very large, and gives other advice for it.
- **A calendar year could not be a predictor.** The older logistic regression refused `passed ~ year`, because it judged the limits at the year 0. They are judged at the means and for one standard deviation now. The constant, which has no number that a computer can write, is "—" with a sentence.
- **Values moved by a thousand million** ended the logistic model with *math domain error*. They do not matter any more, and a test moves them.
- No formula changed, and no result that is saved. **Repeating** an old analysis whose predictors are copies of each other is refused now, with the reason.

**Found while closing it:** `flet build` packs every folder of the repository that nobody excluded, and `review/` was new. It is excluded, and a test names the four folders that the program reads.

**How it was checked.** 3,782 numbers of 130 calculated cases: 3,763 agree, none differs, 19 mean nothing by construction. In an empty folder, from the unpacked archive and with R alone, the same files came out in about a minute. NIST: 13 to 15 digits for means and standard deviations, 10 to 15 for analyses of variance (2 to 4 on the three problems made for that), 6 to 12 for regressions; one problem is refused as collinear. The program's own numbers were calculated again with four kinds of processor instructions.

**Not done:** the review. A comparison with SPSS, SAS or Stata. Real data. A sentence in the Handbook's article on diagnostics about predictors that are copies: the refusal says what to do, and the sentence comes with the next version of the Handbook.

## D56. Answers from people who do not have the program: the decision before the service (owner)

**D56A, 2026-12-30: assessment only.** The owner asked for architecture, phases, a threat model, criteria and a way to test *before* anything can be reached from outside. The decision with its alternatives is `docs/REMOTE_COLLECTION.md`; threats, European law, deletion and tests are `docs/REMOTE_COLLECTION_SECURITY.md`; what was tried is `docs/measurements/d56/README.md`. **Nothing of it is in the program.**

**Decisions**

- **One engine.** The questionnaire file of D46 stays the only definition. A page for respondents reads it, and a response comes back as a file; the rules of `survey_storage.py` check it again and have the last word. The page needs the same rules in JavaScript. They are few (62 lines), and random questionnaires in both languages hold them equal: 72,000 sets of answers, no difference.
- **First without a server, then with one that cannot read.** The page can be a file. Later it stands beside a box that stores sealed responses and has no key. A survey engine on a server was weighed and rejected: it gives nothing more and puts every answer on somebody's machine in readable form.
- **Sealed on the respondent's device,** with a published standard (HPKE, RFC 9180) that browsers and the library in the program both have. No cryptography of our own, no new library.
- **An institution runs the first box, not the owner.** Who only stores encrypted answers for others is still a processor under European law and needs a contract. Hosting by the owner is a decision of its own, with an operator, a place, a contract and money.
- **The program never says *anonymous*.** It says what is not asked and what cannot be promised. Whether data are anonymous depends on the questions and the group.
- **What encryption in a page cannot do is written down:** whoever controls the server can change the page. The form as a file avoids that server.
- **A gate before the first real participant:** an independent security review, a legal review, an institution that answers for the data, and the owner's approval. Synthetic answers until then, at every level.

**Weighed and rejected:** the program's own interface in the browser (5 MB before the first question, a lasting connection); Python in the browser (6.5 MB); the researcher's computer as a server in a classroom (browsers give no encryption without a certificate, measured); an own platform with accounts.

**Next, with the owner's word: D56B,** the page, the response file and the import, on the researcher's computer. No service, no cost, no person's data.

**D56B, 2026-12-30: the questionnaire as a file, an experiment for invented answers (owner).** The owner approved D56A as the foundation and asked for the whole local way: publish, preview in a browser, export one HTML file, pass it on by hand, take encrypted files back, check them, analyse. No service, no cost, local checks only. What it is and its formats: `docs/QUESTIONNAIRE_AS_A_FILE.md`; what was measured: `docs/measurements/d56b/README.md`.

**Decisions**

- **The rules moved, they were not rewritten.** What decides which question is asked and what an answer may be is in `survey_rules.py` now, word for word as it was in `survey_storage.py`, which uses it. For files there is one more mode, `exact`: nothing is put right. A form in the program may turn "4" into 4, because the person sees it; a file may not.
- **The page may be stricter than the program, never more generous.** It takes numbers written with digits, a sign and one mark. A number that can be read in two ways is asked again, by the convention of the page's language.
- **One key pair for each collection,** not one for the researcher: a lost or shared key concerns one study. The copy under a password is a JWE with a JWK in it, because other programs can open that. The key format of the library was rejected: its password protection has 2,048 rounds.
- **No file for participants before the copy of the key was opened.** This costs the researcher a second typing of the password, and it is the only protection from losing a whole study.
- **What binds a response** is the collection and the fingerprint of the content, inside the encryption. An answer to other words does not open, instead of being recognised afterwards.
- **A contradiction is not settled by the program.** The same identifier with other answers is refused, both of them.
- **Names of files are shown, never stored,** and responses are stored in the order of their random identifiers: a name or an order can point to a person.
- **Collections stand in the database of their questionnaire,** in tables of their own. They travel with a project's file, a program from before reads the rest as ever, and the private key is in neither.
- **The trial is written into the page,** not only into the documents: `survey_form.TRIAL` puts it at the top of every page until the gate is passed, and a test holds it.
- **The right to give a questionnaire out is asked each time.** The program cannot check it, and it says that permission to use is not permission to pass on.
- **Where the page does not work is said where the file is made,** not only in a document: an iPhone or iPad shows a preview that runs nothing.

**Found on the way**

- **Browsers write a form to the disk.** Chromium and Firefox keep the texts and choices of an ordinary form in their profile, to bring the page back after a crash. Every field of the page forbids it, and a test looks at every field.
- **Line endings.** The security policy names the script by its SHA-256, and a browser reads every line ending as one sign first. The parts are stored with one kind of ending, and a test makes the page from the other kind.
- **The comparison of the two rules is itself checked:** of 91 single changes to the JavaScript 89 were noticed; the other two are in a line that no valid questionnaire reaches. One gap, the largest number that is allowed, was closed.

**Weighed and rejected:** storing half-finished answers in the browser (they would stay on a device that may be shared); a button that sends the file by e-mail (the page has no way out, and that is its protection); taking a response that needs a small repair; reading a zip of files (the message says to unpack it); a signature of the page (a participant has nothing to check it with).

**Not done:** real phones, Edge and Safari as people have them, a person with a screen reader, native speakers for the texts, an independent security review, a legal review, the hosted checks and the Windows journeys. One response cannot be deleted by itself yet (D56C).

**D56B.1, 2026-12-30: the copy of a key, its way back, and the version of an answer (owner).** An independent local review of `d26cd61` repeated tests of its own choice and found three faults. All three were reproduced with the files that it named, each got a failing test first (`tests/test_key_recovery.py`), and what came out before and after is in `docs/measurements/d56b/README.md`.

**Why they were possible**

1. **The readable part of the copy was believed.** The encryption protected the key and the identifier in its header; nobody compared this identifier with the one that stands beside it, and questionnaire, version, fingerprint, day and title were protected by nothing. One test had asked for a refusal, but only for the case in which the public key differs too.
2. **A collection was recognised by its identifier alone.** `attach()` gave back the one that is here without looking at its public key, and the page then wrote the key of the copy into the store of the operating system, over the one that worked.
3. **The same words were taken for the same version.** `attach()` compared the fingerprint of the content only. And a version file that was published on another computer became the next version *of that computer*, so even the honest case arrived with another number.

**Decisions**

- **Everything that the copy says is locked together with the key** (`sayviq-key` 2), and stands beside it only to be read before the password is typed. After opening the two are compared, and any difference is a refusal, not a repair. That is the way of RFC 7519, section 5.3, for readable replicas in an encrypted token; nothing of our own was added. Putting the readable part into the *additional data* of the encryption was weighed: the compact form of the standard has no place for it, and the other form would tie the check to how JSON is written byte by byte.
- **What this computer knows is the measure, not the file.** A copy has to fit the public key, the version, the content and the day of the collection that is here. It never replaces a key that fits.
- **First find out, then ask, then do.** `recovery()` changes nothing and says what a copy can do; what needs a yes is asked with both sides named; `recover()` works it out again and does it in one step. When anything fails, the store of keys, the databases and the responses are as before.
- **A collection stands only under the version that it names:** identity, number and content, not the number of the file in one computer's folder. The same version on two computers is the same version.
- **The supported way out is to put the original version back,** beside what is here, with its identity, its number and its own table, and never to rename or join. It says that it was put back, because the day of its publication is not known. Refusing without a way out was weighed: a researcher who has only the words and the copy would lose the answers.
- **Copies of format 1 still open, and are never called verified.** Where the collection is known here, nothing is needed. Where it is not, the researcher is told which parts could have been changed and agrees; the collection keeps the mark, and the page asks for another copy until one of the present format was opened. Refusing them was weighed: the only copy of a key is the only way to the answers.
- **Collections that the trial build put under a wrong version take no more answers.** Their responses stay where they are and are counted on the page. The program does not move them: it cannot know what was already done with that table.
- **An unchanged file of a published version keeps its number** on another computer, if the number is free. A changed one gets a number after its own.
- **The limits stand before the button** that saves the file, not in a fold and not after it. A participant reads on the last page that nothing was sent and that the file has still to be given back.
- **The language of the questions is a choice of its own,** apart from that of the buttons, and is noted with every saved page. Nothing is translated.
- **Words about security say what is so.** The filling of a response makes its length coarser and does not take it away; a test holds both halves of the sentence. Browser engines on Linux are named as such. The review of D56B is no approval, and no text says that it is.

**Found on the way:** a key in the store that does not fit now counts as none, so that participants are not told to have sent changed files; another copy of a key, with a new password, can be saved as long as the key is here; the comparison of typed answers and files covers all 33 methods and every single value.

**Weighed and rejected:** an own signature or checksum beside the file (a second protection where the first can carry it); moving responses between versions; guessing which version was meant; writing the number of the database file into the copy (it means nothing on another computer).

**A roadmap item, not done here:** a compact scale for a phone, with many items of one kind and their answers in reach. It changes how an instrument looks, belongs to a choice of the researcher that is kept with the version, and is part of D57.

**D56B.2, 2026-12-30: two answers that look the same, and two windows at once (owner).** A second independent review, of `d481fcb`, confirmed the three repairs of D56B.1 one after another and found two more faults. Both were reproduced first, each with its own tests (`tests/test_answer_identity.py`: 27 of 34 tests fail on `d481fcb`; `tests/test_recovery_at_once.py`: 14 of 19).

**Why they were possible**

1. **An answer was found again by its text, with its spaces put in order.** The columns of a question with several answers were made by the same function that takes apart cells like `Radio; Internet` in a file from elsewhere, where extra spaces are noise. `A B` and `A  B` became one key, so two people who chose different answers were counted as one choice; with two such answers alone the table could not be made at all. The stored responses were right all the time. Two readers of documents had the same habit: a printed answer that became equal to another one after its spaces were put in order was left out without a word.
2. **A plan was carried out that was made before another window wrote.** `recover()` worked everything out again, but outside of any lock. Two recoveries of a collection that nobody knew yet both came to *take it in*; the second kept the definition of the first and put its own key over the working one. A failed recovery could take the key of a successful one away, because it gave the store back what it had seen before.

**Decisions**

- **An answer is its place in the published version.** Columns come from the stored list and the exact text of the version (`response_sets.answer_columns`). A published version never changes, so the place is a number that stays. No format changes for it: a response still holds the words, and within a version they are unique.
- **Labels that a reader cannot tell apart are not published** (`same_look`): they differ in spaces, in signs that are not shown, in how an accented letter is stored, in the form of a dash, a quotation mark or dots, or in letters of another alphabet with the same shape. The comparison never corrects anything. What looks different stays allowed: `us` and `US`, `10²` and `102`, `Yes` and `Yes.`.
- **What was published before opens as before.** The stricter rule stands where a questionnaire is published (`validate_new`), not where it is read: else a version with answers would disappear from the list. It is named at its place, its answers are counted apart with their number beside the label, and it is not given out to anybody new.
- **A table in which an earlier version had joined two answers is named,** with the way to a right one: the responses are opened again. The program does not change a table or a result that is there.
- **Whether two spellings in a file from elsewhere are one answer is the researcher's decision,** and the history of the data keeps it. Joining them in silence was the fault; never joining them would be the opposite one.
- **One window at a time** takes in, puts back, takes back and publishes (`one_window.alone`). The lock is one for a person on a computer, because the store of keys is; it is SQLite's own lock on an empty file, so it works the same on every system, for threads and processes, and is given back when a program is killed. A lock in the data folder was weighed: two data folders share one store.
- **What stands in the database is compared once more in the transaction that writes.** An earlier version of the program knows nothing of the lock.
- **The key in the store is replaced only where the collection stands here and that key does not fit it.** Where nothing here knows the collection and another key is stored under its name, nothing is done: it can be the working key of another data folder. A store that cannot be read is not taken for an empty one.

**What cannot be promised:** the database and the store of the operating system are two places, and no step changes both at once. The key is written while the database can still go back; a program that is killed exactly between them leaves a key without its collection, which opens nothing, and opening the copy again completes the step. In the tests the store was a stand-in then. Since 2026-12-30 the same tests run on Windows with two programs and the real Credential Manager, and pass.

**Found on the way:** taking a collection back used what the window had read before, so a file for participants that was made in the meantime was not seen; two windows that each made such a file remembered one of them; two windows could give two published versions one number; a printed question with more than twelve answers lost the rest in silence.

**Weighed and rejected:** names of keys that hold their public part, so that no key can ever meet another (sound, but every key of the trial builds would have to be found under two names, and the lock is needed for the versions anyway); giving every option a code of its own in the response file (it changes the format for something that the place already gives; it can come with the next format, D57).

**D56C, 2026-12-30: the study around the questionnaire (owner).** The owner approved the plan and asked for C1 to C5 together with D57. Built and described in `docs/DATA_LIFECYCLE.md`; the plan and what differs from it: `docs/REMOTE_COLLECTION_D56C.md`, section 0.

**Decisions**

- **One change of the formats, once.** `sayviq-collection` 2 and `sayviq-response` 2 carry what D56C and D57 need: the form, the information and the choices. A collection stays in the version in which it was made: one of version 1 takes both kinds of responses, because old pages can be out there; one of version 2 refuses a response that says less, because no page of its own does.
- **The day that counts is the earliest one that somebody was told.** Each response names the text that its person saw. A later text with a later day changes nothing for those who answered before it.
- **The answers leave the questionnaire first, together with a list of what is still to do.** Many files cannot change at one moment, and SQLite has no transaction over several databases in the mode that projects use. So there is one moment, in the database of the questionnaire, from which it only goes on; everything that could stop the work is tried before it. Going backwards after a fault was weighed: it would bring answers back that somebody was told are gone.
- **Which row it is, is never guessed.** The number of a response alone is not enough, because one questionnaire can have been answered on two computers that number differently: the answers in the row have to be those of the response. A row that does not agree is left and named. Looking for a row by its answers alone was weighed and rejected: two people can have said the same, and the wrong row could go.
- **A result stays and is marked, and nothing is calculated in silence.** Its picture and the values of its charts go, because a point can be a person. A result that quotes words that only this person wrote is deleted; it is named before.
- **A number in place of the identifier in every table.** A receipt shows the first signs of the identifier, and whoever saw one could have found the row in a published file. Tables of the trial build are changed when their project opens, in one transaction, without marking a result: nothing is ever calculated with this column.
- **A backup keeps the codes.** It is the project. Without them an answer could not be taken back after a move to another computer. The documents say that it is not made to be given away.
- **The history is a list and no proof,** and says so. The two triggers keep this program from changing it, nobody else.
- **The program names what it cannot reach** in the same dialog, with the days it knows, instead of a sentence that sounds complete.

**Found by the tests on the way:** a project of which there were two copies lost the row and got no table in its place in the second one; a table that stood in a project under two origins was judged by the first one only; exports of a project were not noted anywhere, so nobody could have said which files hold a row.

**Not done:** a lawyer or data protection officer has not read it; codes for invited people (C6) wait for a link; a table that was exported, imported again and then came back from a backup is not cleaned by itself, because its origin is not known.

## D57. An adaptive questionnaire and a Theme Studio: the plan (owner)

**2026-12-30: planning only.** The owner made it a milestone of the roadmap and asked for architecture, concepts, slices, pictures and criteria, after D56B.1. The plan is `docs/QUESTIONNAIRE_EXPERIENCE_D57.md`; what was drawn and counted is `docs/measurements/d57/README.md`. **Nothing of it is in the program.**

**Decisions of the plan**

- **The page for participants of D56B becomes the one renderer** for the file, the preview, a link and a web workspace. A framework for it was not weighed again: the page has 504 lines, needs no network and is held by its tests; a framework would add weight to every file that a participant opens.
- **A way of showing is a layer of its own,** with its own file format, version and fingerprint, beside the content and never in it. The alternative, settings at each question, would have changed the fingerprint of a questionnaire whenever its colour changed, and with it what a response is bound to.
- **A form is what was given out:** presentation, theme, texts of the page and its version. A published version can have several, none is ever written over, and every response names its own.
- **The compact scale before the themes.** Counted with a drawing: 60 items on a phone need a third of today's scrolling. Colours help nobody to finish a questionnaire.
- **Auto-advance after a finger or a mouse only, and off by default.** The arrow keys walk over the answers of a scale; going on after them would choose for the person.
- **The preview is the page or nothing.** The program will not draw an imitation. An embedded view needs a newer version of the toolkit on Windows, and that is a decision of its own.
- **No statement that two ways of showing measure the same.** The studies that were read are about their own questionnaires; they are cited for what their abstracts say.
- **One change of the formats for D57 and D56C,** not two: the response gains its form, the information that was shown and the choices at once.

**2026-12-30, later: built (owner).** S1 to S6 are in the program as an experiment; `docs/QUESTIONNAIRE_EXPERIENCE_D57.md`, section 0, has the slices, how they were tried and what is different. Decisions while building:

- **The widths of the compact scale are worked out when the file is made,** a rule for each number of answers, as container queries: the page needs no measuring and no script to choose between the scale and the list, and a browser that does not know them shows the list. Measuring by script was tried in the drawing of the plan and lost a press.
- **A second press within a third of a second after a screen came is not taken.** The walks showed that two taps for one answered the next question. It holds for presses of a person only, not for what the browser does after its own back button.
- **The preview is a small server on this computer** (`page_preview.py`): on the loopback address, with a random word in its address, a check of the name that it was called by, and nothing that could be sent to it. A file that is written again and again was weighed: it cannot follow the settings and loses what was typed.
- **A theme is a list of checked values,** and the style is made from them by the program. A theme file has no field for a style sheet, so nothing has to be searched for harmful parts.
- **The researcher's draft is shown as far as it is complete.** A question without words or answers is left out of the preview until it has them, with the rules about it.
- **101 combinations instead of 15,000.** Every value of questionnaire, way, theme, light, size, direction and language meets every other at least once; the choice is made by a rule and is the same at every run.

**Found by the walks and repaired:** *Enter* did not go on from a choice when one question is shown at a time; a number that was left while its screen went away raised an error; the star of a question could not be read in dark themes; Safari refuses more than a hundred entries in its history in half a minute, and the page stood still with it.

**Numbers of the roadmap.** D57 was the AI Research Assistant 2.0 since 2026-12-28, proposed and not begun. The owner gave the number to this milestone; the assistant is D61.

## D62. A laboratory for the methods and the questionnaires (owner)

**2026-12-30.** The owner asked for a permanent, reproducible framework with some hundred substantively different scenarios, that keeps transport, preparation of data and statistics apart, and names what it does not cover. It is `tools/validation_lab/`, run by `tools/lab.py`; what it holds and how to read it: `validation/README.md`; the numbers of the last run: `validation/COVERAGE.md` and `validation/manifest.json`. *(The first drafts of these files called it D59; that number belongs to Internationalization.)*

**Decisions**

- **A reference is never the engine itself.** Three kinds, and the report counts them apart: R (scripts and values are stored with their versions), a formula or a count that is written apart from the program, and a relation that has to hold (a rescaled variable, another order of rows). What cannot be compared in one of these ways is not counted as verified.
- **A refusal is an outcome with an expectation of its own.** 976 scenarios are not 976 results: 668 end in a calculation, 308 in a refusal that was expected with its reason. An unexpected refusal fails.
- **A scenario is a structure, a design, a method or an option, not a seed.** Another draw of the same data is not counted.
- **The laboratory was itself tried** by faults that were put in on purpose (`tests/test_validation_lab.py`).
- **It is an automated comparison and no scientific approval.** The review by a statistician stays open (D55D).

**What it brought to light, each repaired with a test**

| Fault | Repaired in | Test |
|---|---|---|
| Ranks of sums that differ in the last binary digit only (0.1 + 0.2 and 0.3) were different ranks | `rounding.py` | `tests/test_rounding_noise.py` |
| A paired *t* of a change that is the same for everybody gave t = 9.1 · 10¹⁵ | `rounding.py` | `tests/test_rounding_noise.py` |
| **One person who decides a coefficient alone** (leverage 1): Cook's distance was 0.19, 1,122, infinite or missing, and the robust *t* −13.5, 11.4 or 16.3, by rounding alone. There is no distance now, the robust errors are refused with the reason, and a warning says it | `rounding.py`, `linear_model.py`, `ancova_analysis.py`, `process_models.py` | `tests/test_one_person_decides.py` |
| A word among numbers was left out without a word in Kendall's correlation, the table of correlations and several outcomes by groups | `stat_results.py` | `tests/test_words_among_numbers.py` |
| A reason named the wrong variable: "no variation" where two columns had no row in common, the outcome or the groups where nobody had a complete row | the same modules | the same tests |
| A regression of an outcome that was calculated from its predictors was reported like any other | `regression_analysis.py` | `tests/test_rounding_noise.py` |
| A separation by several predictors together was told as one by a single predictor | `logistic_analysis.py` | `tests/test_logistic.py` |

**Weighed and rejected:** thousands of random tables, because they test the same thing; a comparison with another Python library as the main reference, because it shares code with the engine; a single number for "coverage".


## D63. Into `main`, and to a first public preview (owner)

**2026-12-31.** The owner asked for the way from this branch into `main`, with its conflicts, dependencies and criteria, for checks of the desktop program on Windows and on a Mac that nobody can take for checks of a browser, and for a first public pre-release that is prepared and not published. An independent reviewer looks after the public pages, the integration and the question whether it is ready. The plan is [`docs/INTEGRATION_PLAN.md`](../../INTEGRATION_PLAN.md), the map of the checks [`docs/CI_COVERAGE.md`](../../CI_COVERAGE.md).

**Decisions**

- **One merge, not 29.** Every open branch but one is inside this one. `main` was taken into the branch, so what the checks say about the branch they say about `main` after the merge. A merge commit, because the records name their evidence by commit.
- **One README.** The introduction that the reviewer wrote stays; what is below it is the program of today. 72 KB of notes from the stages moved to `docs/HISTORY.md` as they were: some of them called missing what has long been there.
- **The project's own check is not an independent validation.** The register had one word, *verified*, for "compared with something independent", which could be read as "validated by somebody independent". It says now whose check it was. What somebody outside has validated has a place of its own, and it is empty.
- **The Mac is started and not promised.** The checks start the program there in a window of its own, from source and as a package that is thrown away. No package for a Mac is offered: it would need journeys, OCR, the Keychain, a signature and notarisation, which are D60.
- **Updates are looked for where releases are published.** The program asked the address from before the repository moved. It worked because GitHub forwards it, and would have stopped, or led elsewhere, had somebody made a repository of the old name. No public release had it.
- **A draft of a release comes from `main` only, and only after its own checks.** `main` ran nothing but the tests of Python: after a merge nobody would have walked through the packaged program there, and a rule that asks for *passed checks* would not have noticed. `main` gets every check with every merge now, and the draft asks for each by its name (`tools/release_checks.py`). The steps of a release are rehearsed in every pull request with a key that is thrown away and without the right to write.
- **The sources of the OCR engine's libraries go with the program.** The notices offered them on request. MSYS2 does not promise to keep them, so they are locked and attached. The rule makes no exception: every package that is used and names the GPL.
- **The page of a release is written from the register**, so that it cannot promise more than the program keeps.
- **The preview inside the program (D57, S7) waits for the first preview.** The blocker of 2026-12-30, no Windows to try it on, is gone. The new one is the toolkit: Flet 1.2.0 is a week old, had three repairs in six days and changes the lists on every page. What was accepted and checked would have to be accepted and checked again, just before people get it for the first time.

**Weighed and rejected:** merging the stack one pull request after the other (29 states that nobody uses); squashing (the evidence would name commits that are gone); a first preview from the branch without a merge (the workflow has to be on `main`, and the README would describe something else); calling the package for a Mac an experiment and offering it (nobody has pressed a button in it).

## D64. What comes from elsewhere (follows from D63)

**2026-12-31.** The program opens files that other people made: PDFs, pictures of a theme, project packages. While the first public release was prepared, every part that reads them was asked about, for the first time. The answer was not good enough to publish.

| Found | What was done |
|---|---|
| **A project package could make the program do something.** SQLite does what the definitions in a file say, and a trigger in a `.sra` was taken over. In a test it changed a research question at the moment of restoring | `foreign_database.py`: what acts in a database and is not of the program, word for word, is named and never run. A project with it is not opened, by a supervisor neither; a library or a questionnaire with it is left out, with a warning. The search index of a restored library is always built anew (`tests/test_foreign_database.py`) |
| Pillow 12.3.0 had more than forty known weaknesses, five of them critical; an upper limit in `requirements.in` had kept the repaired release away | 13.0.0. A picture of a theme is only ever opened as PNG, JPEG or WEBP |
| PDFium was of early November | pypdfium2 5.16.1, of December 26. 382 PDFs are read and drawn exactly as before |
| The Python that Flet puts into the program for Windows comes with OpenSSL 3.0.16 and SQLite 3.49.1 of February 2025, and its archive was downloaded without a check. The next release of Flet has the same two | `tools/build_toolchain.py python`: the archive is checked, and the official builds of 3.5.10 and 3.55.0 stand in place of the two. A build with others is refused; the packaged program says what it runs with, speaks TLS with itself in memory and refuses a false certificate |
| Python and Flet came without the text of their licences | `licenses/`, and a check of every installation |
| Nobody would have been told of the next weakness | `tools/known_weaknesses.py` asks OSV, OpenSSL and SQLite before a draft of a release is built, and in every rehearsal. What a release may have in spite of it stands in `packaging/known_weaknesses.json` with the reason |

**Decisions**

- **Names in a package are told, not repaired.** The program does not take a trigger out and go on: whoever put it there may have done more. The person gets the project from its owner again.
- **Another ordinary table is no reason to refuse.** Nobody asks for it, and a newer version may have added it.
- **Current versions at every release, not at every weakness.** The question is asked on the day of the draft. Between releases a new entry makes the rehearsal of a pull request fail, and nothing else.
- **What OpenSSL itself calls low does not stop a release.** Its repair waits there for the next release: six of them are open in 3.5.10, the newest, in functions the program does not use.
- **The OCR engine is not asked about.** No open list knows the packages of MSYS2. It gets only PNG pictures that the program itself has drawn, and no network.

**Found on the way:** the import let the order of a set decide between equally frequent answers, so the same document could be read in two ways from one start to the next. The first one counts now, in seven places (`tests/test_import_integrity.py`).

**Weighed and rejected:** to wait for the toolkit (it brings the same libraries); to build Python ourselves (a second toolchain to look after); a sandbox for PDFium (a project of its own; the limits of pages, sizes and times stay).

## D65. What a person keeps can always be reached (follows from D63)

**2026-12-31.** The last journey of the round, *questionnaire-look* on the installed program, wrote a questionnaire in a project and started the program again. The page then showed another questionnaire, an old one of no project, as if it were the last (repaired; see D45). On the way to it a second thing came to light: with more than twelve drafts the last one would not even have been in the list.

| List | Shown, without a word about the rest |
|---|---|
| Drafts of questionnaires | the first 12. The others could be neither opened nor deleted |
| Published questionnaires | the first 20 of each kind. The others could not be reached, with their answers |
| Unfinished reviews of an import | the first 8 |
| Lines of a document that are in no form | the first 60, beside the request to check that no item is among them |
| Columns with several answers in one cell; columns that look like one question | the first 6; the first 12 |
| Studies whose time of keeping is over, on Home | the first 5 |
| Deleted projects; reports that were exported | the first 10 (of the exports, only the last 20 were read at all) |

**Decision.** A list may show its first entries only. Then a button under it says how many more there are, brings them, and takes them away again: `first_of` in `workspace_components.py`, used for each of them. Lists that only sum up another page, such as the three drafts on Home, stay short; the page itself is one click away.

**Words about something earlier go.** *Questions counted: 2* stayed on the page from the count before, while the same questions were counted for each programme. The words go now as soon as other groups are chosen or a new count begins.

`tests/test_long_lists.py`, `tests/test_requirement_page.py`, `tests/test_questionnaire_workspace.py`, `tests/test_answers_journey.py`. The journeys run here with an older draft in the way now, as on Windows (`tests/test_given_out_journey.py`).

**Weighed and rejected:** to open the last questionnaire without its project (a project is never opened without asking, and what belongs to a closed one is put away); pages with numbers (the lists are short for nearly everybody).

## D66. The merge into `main`, and public pages that are written from the register (owner)

**2027-01-02.** The owner decided to merge pull request #82 into `main` and asked for public pages that somebody can use who has never heard of the program. Manual acceptance, the statistical review, the security review and the legal review stay open and are named as open. Nothing was released.

**Decisions**

- **The merge is a decision about the source code**, with a merge commit, because the records name their evidence by commit. Every branch stays. It accepts nothing and validates nothing: no issue was closed by it.
- **One round of checks, on the merge itself.** The candidate had passed all 20 (`8cb5454`). Since then eight faults of the program were repaired (next two points); the round on the merge looks at them with everything else. A second round on the branch would have said the same again; the one on `main` is the one that a release rests on. The notes of `1.0.0-preview.300` are in the same merge for this reason: as soon as the owner's key is there, a draft can be made from this commit without another round.
- **CodeQL read the whole program for the first time,** because the pull request went into `main`, and named 19 places. One was a real slip in the reader of requirements (D54): `[a-z…ža-я]` with a Latin *a*, so that the range had every Russian capital in it, and *ФАКУЛЬТЕТ ИСКУССТВ (Times New Roman, 14 pt)*, a line of a sample, was proposed as a rule. Repaired with a test that failed before; another test looks for a range from one alphabet into another in every file. Two places were in the test server for updates: on Windows a name such as `C:\file` would have led out of its folder. The other 16 are no fault ([`docs/INTEGRATION_PLAN.md`](../../INTEGRATION_PLAN.md), section 2).
- **Seven faults that the repository's automatic reviewer named,** an AI model that reads every new pull request by itself. It was asked for nothing, and its words were taken as a report: each fault was reproduced with a test first and then repaired as narrowly as possible. No formula and no usual number changed.
  - *Tables.* A project names a table by the SHA-256 of its text. Two tables with the same text and other types (an empty cell or a missing one, a code as a word or as a number) shared the types that were written first. The second has files of its own now (`<SHA-256>.<types>.csv`), and loading such a table again is a new version (`Project.holds`). The identity of a table stays the SHA-256 of its text, so a result made with the other types is not marked; that is the one part left open.
  - *Withdrawal.* One file says that something still waits. It goes when nothing waits in any questionnaire, not when one of them is ready.
  - *Planner.* With 0 % against 100 % no chance is left: the test rejects always or never, and now the program looks which. Six people a group at α = .001, not three.
  - *Groups on a question with several answers.* When all people of a group say the same, the Rao–Scott correction has nothing to correct with. It is refused in words, and permutations are named.
  - *Register of scales.* A check belongs to the people it was made with: the same table, or one with new columns in which the same coefficient comes out.
  - *Resampling.* In parts of four million values, with the same random numbers in the same order; a test compares the intervals.
  - *Assistant.* The tokens of an empty reply count.
- **What the round on `main` brought.** 17 of the 18 checks that a release rests on passed on the merge (`60f024e`). The last, `windows-participants`, stopped in Firefox, and looking for the reason brought out two things.
  - *A fault of the page for participants.* For a third of a second after a new screen a second press is not taken (D57). The mark for that was taken off by a timer that first asked the clock how long ago the last screen had come. After *Next* and, at once, the browser's own way back the answer was *not long enough*, and a screen that no press has brought sets no timer: the mark stayed for good, and *Next* and *Back* did nothing any more. Now each screen has its own timer, the one before is stopped, and no clock is asked.
  - *A fault of the test.* It started four browsers on four processors, and on Windows Firefox kept a page or the answer about it waiting for up to fifty seconds. Measured with the same module again and again on GitHub's Windows, not guessed: two explanations that sounded right were wrong. [`docs/CI_COVERAGE.md`](../../CI_COVERAGE.md), *When a check stops*.
  - A limit in the register was wrong as well: the analysis of the quality of a scale takes 3 to 40 items, not *any number*. A test compares such numbers with the program now.
- **A second round, because the page is a file of the program.** A release rests on the checks of the commit that has the repair. It went in as one pull request with everything that had come up since the merge.
- **What the public pages say of the program is written by a tool.** The README lists every analysis and every part with its status; `docs/KNOWN_LIMITATIONS.md` has every limit; the changes are the notes of the next version. All three come from the registers (`tools/product_facts.py --readme`), and a test compares them. What is planned has to stand in the roadmap by the same name.
- **The roadmap begins with what comes next,** in the order that the owner set in issue #83, with three new numbers: D67 (working with data), D68 (more statistics, second round), D69 (speed that is measured). The interface for AI services belongs to D61, packages for macOS and Linux to D60. The stages of November and December moved to a page of their own, unchanged.
- **The review of November ends with a record and not with a merge.** Pull request #72 holds 3,476 lines about a program that is gone. Each of its 48 findings was looked up; [`docs/STAGE374_REVIEW_RECORD.md`](../../STAGE374_REVIEW_RECORD.md) says what became of it and where the open ones are tracked. Six limits that nobody had written into the register are there now: proposals of levels, α and direction of the plan, 3 to 12 items for ω and factors, the tools under *Data → Prepare*, who changed a record.
- **Protection that one person can work with.** Changes by pull request, no rewritten history, five checks that every pull request has, no approval by a second person who does not exist. The rule is a file that the owner imports, because the automation here may not create one.
- **Pictures of the program itself.** Those in the README are steps of the journeys on `8cb5454`: the packaged program on Windows with invented data, cut at the edge of the window and not changed otherwise.

**Weighed and rejected:** documents in several small commits after the merge (each would start every check again); the Handbook in a wiki or on a site of its own (a second copy that ages); the tools under *Data → Prepare* in three languages now (a change of the program, which would need the journeys again); badges for tests that are not public or for a coverage that nobody measures.
