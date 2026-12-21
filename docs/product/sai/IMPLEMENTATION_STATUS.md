# SAI — implementation status (continuation record)

This is the single continuation document for the SAI work. Decisions are recorded in [`IMPLEMENTATION_DECISIONS.md`](./IMPLEMENTATION_DECISIONS.md).

| | |
|---|---|
| Branch | `claude/sai-continuation` |
| Baseline | `fb00e61` (PR #79, 14/14 CI green) + `f84a677` (Neon package, PR #81) + `95900da` (`main`: MIT `LICENSE`) |
| Current milestone | Phase 1 done (checkpoint pushed; Windows preview from PR #82 CI) → Phase 2 (SAI branding) |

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

## Remaining (in order)

1. **Phase 1, open items:**
   - the owner's manual acceptance of issue #80 (the issue stays open);
   - Narrator and native LV/RU review (not performed: no Windows desktop or native speaker here);
   - the Windows preview, built by PR #82's CI.
2. **Phase 2:** SAI mark (SVG/PNG/ICO), `Help → About SAI` from `build_info.json`, visible branding with frozen identifiers.
3. **Phase 3:** shell, navigation and Home; data workspace; scales; result tabs.
4. **Phase 4:** Guided, Standard and Expert as one vertical slice.
5. **Phase 5:** traceability chain; supervisor review as a read-only sidecar.
6. **Phase 6:** profiled performance work (lazy imports, control count, wide tables).

## Tests and CI (this branch)

Recorded per milestone, with the commit SHA.

## Previews

The installer link is recorded here for each milestone.

## Known limitations and owner decisions

- Issue #80 stays open until the owner's manual check.
- Signing is not configured (owner-controlled keys).
- Q5 (trademark), and Q8–Q11, are open (D3).

## Next action

Phase 2. Start by designing one original SAI mark: an SVG source, then PNG at 16/24/32/48/64/256 and a multi-size ICO, in the palette Navy #163A5F, Teal #1D6F5C, Light #F6F7F9 and Dark #14181F. Then build an accessible `Help → About SAI` that reads `build_info.json`, and do not invent a version or a signature status. Keep these frozen: the app identifiers, the update channel, the data folders, `.sra` and the schema.
