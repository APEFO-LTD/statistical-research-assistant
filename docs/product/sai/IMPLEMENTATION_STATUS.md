# SAI — implementation status (continuation record)

This is the single continuation document for the SAI work. Decisions are recorded in [`IMPLEMENTATION_DECISIONS.md`](./IMPLEMENTATION_DECISIONS.md).

| | |
|---|---|
| Branch | `claude/sai-continuation` |
| Baseline | `fb00e61` (PR #79, 14/14 CI green) + `f84a677` (Neon package, PR #81) + `95900da` (`main`: MIT `LICENSE`) |
| Current milestone | Phase 0 done → Phase 1 (Stage 37 closure: N1–N11, AC-10, 11 scales, `stage36-tasks`) |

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

## Remaining (in order)

1. **Phase 1:**
   - defects N1–N11 (audit §1.4);
   - AC-10 (≤ 20 interactions);
   - the 11-scale count (≤ 50);
   - the intermittent `stage36-tasks` failure;
   - the issue #80 regression guard;
   - SQLite migration integrity.

   Then a Windows preview.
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

Phase 1, N1: add the missing `vars.role.*` translations for mediators, moderator (W), factors and product roles, with a test that no raw key reaches the screen in EN, LV or RU.
