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
| Q5 | Trademark clearance for "SAI" | Open (owner) |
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
  - the new *Help → About SAI* card;
  - the executable's icon (`assets/icon_windows.png`, the finished Windows icon that `flet build` uses);
  - the executable's copyright notice: `Copyright (c) 2026 APEFO LTD`, the notice of `LICENSE`.
- **Kept**, because an installed program, an update, a shortcut, a data folder or a project depends on them (`tests/test_sai_brand.py::FrozenIdentifierTests`):
  - `app_identity.NAME`, `APP_ID`, `INSTALLER_APP_ID` and `MUTEX`;
  - the update endpoints and their `sra-update-*.json` manifests;
  - the installer's `AppName`, and the install folder and Start-menu shortcut named after it;
  - `DataFolder`;
  - the `.sra` backups and project format 6;
  - the SAV export mark;
  - `[tool.flet] company`, which names Flutter's own per-user folder.
- **No SRA → SAI migration is needed**: nothing that holds data was renamed. About SAI says so in one sentence, so existing researchers know where their work is.
- **Not decided here (owner)**: the installer's publisher (`AppPublisher`, `--publisher`, today "Statistical Research Assistant") is the identity that signing certificates and update signatures are checked against. It stays until the owner chooses the legal publisher and the certificate subject. The same goes for trademark clearance of "SAI" (Q5).
- **About SAI shows only what the build records** (`build_info.json` through `update_ui.version_lines`): the version, the channel, the build and commit when present, and the signature state of a distributed build. A source checkout claims neither signed nor unsigned. About SAI does not check for or announce updates; that stays in Settings → Updates.
- **The mark** is one geometry in `tools/make_brand_assets.py`: a navy tile, a light normal curve on its baseline, and the band within one standard deviation in teal. The script writes the SVG and draws every PNG and the six-size ICO from those coordinates, and the tests check that the committed files match it. Product names (SAI, Scientific Analysis Interface, APEFO LTD) and the tagline stay in English in every language. The LV/RU texts of About SAI are drafts for native review (`DRAFT_TEXTS.md`).
- **Found while building About SAI**: Flet 1.1 has no `Page.launch_url`. The *privacy policy* button of an AI provider and *Release notes* in the update dialog raised and opened nothing. Both now open their page, through `ft.OpenUrl` (in the click) and the `UrlLauncher` service.
