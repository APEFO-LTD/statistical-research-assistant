# SAI — implementation status (continuation record)

This is the single continuation document for the SAI work. Decisions are recorded in [`IMPLEMENTATION_DECISIONS.md`](./IMPLEMENTATION_DECISIONS.md).

| | |
|---|---|
| Branch | `claude/sai-continuation` |
| Baseline | `fb00e61` (PR #79, 14/14 CI green) + `f84a677` (Neon package, PR #81) + `95900da` (`main`: MIT `LICENSE`) |
| Current milestone | Phase 1 and Phase 2 done; Phase 3 (hybrid desktop UX) in progress: result views, Home and the empty Data page done |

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

- **Phase 3, hybrid desktop UX** (D12, D13), in progress:
  - a result is read in views — *Summary*, *Tables*, *Checks*, *Report text*, *Provenance* — with the interpretation, AI drafts and exports below them on every view;
  - unconfirmed checks and cautions are named next to the views, and a click shows them; nothing is removed, and no number or confirmation changed;
  - a new result opens at its summary, and going back to a result keeps the chosen view;
  - pinned by `tests/test_sai_phase3.py`; the three web checks that tick a result's check run on a `results-checks` scenario, and the scroll check is now stricter;
  - the Windows journeys open the *Tables* or *Checks* view where they read them;
  - Home leads with the research projects; the four start tiles follow under *Other ways to start*;
  - an empty Data page has one *Open CSV / Excel…* (it had two).

## Remaining (in order)

1. **Phase 1, open items:**
   - the owner's manual acceptance of issue #80 (the issue stays open);
   - Narrator and native LV/RU review (not performed: no Windows desktop or native speaker here);
   - the Windows preview, built by PR #82's CI.
2. **Phase 2, open items:**
   - the owner's choice of the legal publisher and certificate subject (`AppPublisher`);
   - trademark clearance for "SAI" (Q5);
   - native review of the About texts, including the LV/RU tagline and description (`DRAFT_TEXTS.md`);
   - a look at the icon on a real Windows desktop (taskbar, Start menu and file properties at 100–200 % scaling);
   - before any public release: a bundled third-party notices viewer (`licenses.md`) and the OCR runtime's source offer (specification §6);
   - a Latvian installer: Inno Setup ships no Latvian messages file (a third-party translation and native review are needed).
3. **Phase 3, the rest:** the Data page in views (*Variables* | *Scales* | *Preview* | *Prepare* | *Export*; adaptive UX specification §3.5 and audit recommendation 2: Export is today ~7,000 px down for 98 variables); the project page's three question boxes (audit: *Question*, *Objectives and research questions* and *Research question Q1*; they feed the AC-10 flow, so a change must be measured against its pinned counts); scales; the long item diagnostics folded inside *Tables*.
4. **Phase 4:** Guided, Standard and Expert as one vertical slice, with the command palette (`Ctrl+K`).
5. **Phase 5:** traceability chain; supervisor review as a read-only sidecar.
6. **Phase 6:** profiled performance work (lazy imports, control count, wide tables).

## Tests and CI (this branch)

Recorded per milestone, with the commit SHA. "Running" means the job had not finished when it was read (2026-12-21); CI is read once per milestone, not polled.

| Commit | Local full suite | CI on PR #82 |
|---|---|---|
| `9c8d546` Phase 1 checkpoint | not completed locally (the run was stopped) | unittest, update, windows-ocr-bundle, native-dpi, research-journey, sqlite, workspace-screenshots passed. pruned-runtime failed: `MigrationIntegrityTests` compared `last_opened_at`, which moved by a second (fixed in `8d60a22`). gui-journeys failed: in *import-resume*, the restarted program's window stayed hidden for 301 s, although its log says the window guard showed it after 3.5 s; every journey after it then had no window. installer: the installed program passed 25 of 26 journeys; *export-data* failed in the test driver (below). |
| `b9444f6` Phase 2 | 1,912 tests, 1 failure: a chart test took the sidebar's new mark for the chart image (fixed in `d8517b1`) | unittest failed (the same test); pruned-runtime failed (as above); update and windows-ocr-bundle passed. installer: 24 of 26 journeys passed; *export-data* and, once, *review-120* failed in the test driver (below). |
| `d8517b1` Phase 2 aligned | 1,923 tests, all passed (14 skipped) | build (a, b), compare, native-dpi, research-journey, sqlite, workspace-screenshots, unittest, pruned-runtime, update and windows-ocr-bundle passed. installer: the unsigned installer was built and installed; 25 of 26 journeys passed on the installed program; *export-data* failed in the test driver (below). gui-journeys was running. |
| `8d60a22` migration test fix | test-only change; the test was also run with a 1.2 s pause before the migrating open: passed | running |

The two installer-job failures are in the test driver, not in the program; the evidence saved by the runs shows it:
- *export-data*: audit N5 (Phase 1) put the Export card after the preparation work, below the 98-row dictionary, the scales, the groups and the preview. The driver looks for *Export .xlsx…* for 15 s while scrolling down; the saved screen recording shows the page still moving down when the time ran out, at the preview. The step now looks for 60 s.
- *review-120* (once, `b9444f6`): the tree was read 1.5 s after the click on item 60 and did not list the row, although the screenshot and tree saved at the failure show item 60 in place (y = 832). The driver now reads the tree again for up to 4 s; a row that left the screen still fails the step, and the 40 px limit is unchanged.

Both driver changes are in the commit after `21a584e`.

The hidden window after a restart (`9c8d546`, *import-resume*) is not explained yet. It is the same kind of failure as the intermittent `stage36-tasks` restart (D9). It is watched on the next Windows runs, and is not counted as passed.

## Previews

A preview from this branch is **unsigned**: no signing keys are configured, and no installer is described as signed.

| Milestone | Installer | Where | Checks on the installed program |
|---|---|---|---|
| Phase 2 (`d8517b1`) | `StatisticalResearchAssistant-1.0.0-preview.111-Setup.exe` (channel preview, build 111, `"signed": false` in its build identity; built from PR #82's merge commit `1149175`) | GitHub Actions run 50813933257, artifact *StatisticalResearchAssistant-Setup-unsigned-preview* (sign-in to GitHub needed; artifacts expire) | installed and started; 25 of 26 journeys passed; *export-data* failed in the test driver (see Tests and CI). Not a release: for testing only. |

## Known limitations and owner decisions

- Issue #80 stays open until the owner's manual check.
- Signing is not configured (owner-controlled keys).
- Q5 (trademark), and Q8–Q11, are open (D3).

## Next action

Phase 3 continues with the Data page in views, like the result views (D12): *Variables* | *Scales* | *Preview* | *Prepare* | *Export* on the same page and the same state, one view at a time, nothing removed, and every confirmation unchanged (the bulk use of suggestions still needs the researcher's tick). The Windows journeys that use the scales, the groups, the preparation or the export then click their view first (`tools/windows_gui_e2e.py`), and the web state checks are run again.

Then: the project page's three question boxes (measured against the AC-10 pins), and Phase 4 (Guided, Standard and Expert on one state; an estimator is never switched automatically because an assumption test crossed a threshold).

Before each push: the affected test modules, the web state checks (`tools/workspace_state_checks.py`), and a full suite in the worktree. CI is read once per milestone.
