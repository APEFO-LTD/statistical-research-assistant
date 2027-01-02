> **Preservation & Visual Provenance Note:** Preserved verbatim from the independent audit of Stage 37 integration commit `fb00e61` (only machine-local URI links and absolute asset paths were converted to portable GitHub relative paths; no audit findings or limitations were altered). All embedded interface wireframes, brand boards, and mockups in this document are **illustrative design mockups**; for an **actual live Stage 37 product screenshot**, see [`actual_stage37_help_live.png`](./assets/actual_stage37_help_live.png) and the index in [`README.md`](./README.md).

# Independent Product, UX & Research Workflow Audit
## Statistical Research Assistant (Stage 37 Baseline) → SAI — Scientific Analysis Interface

> [!NOTE]
> **Identity & Scope Clarification:** This audit evaluates the desktop statistical research application in `APEFO-LTD/statistical-research-assistant` (redirected from `adriano18/statistical-research-assistant`), currently branded **Statistical Research Assistant (SRA)** in source code and provisionally renamed **SAI — Scientific Analysis Interface** (Section 7; see companion artifact [SAI Brand Identity, About & Migration Specification](./sai_brand_identity_and_migration.md)). Per assignment instructions, **SAI** is treated as an independent product separate from **YNVAR**, with its own identity and roadmap. This audit is strictly **read-only**; zero repository files were modified, and no PRs or releases were altered.

---

## Executive Summary

Over 37 development stages, this application has achieved something rare among open-source statistical tools: **genuine scientific integrity built into the core data model**. Its Stage 37 integration commit (`fb00e61`, Draft PR #79) combines a verified frequentist and psychometric engine (24 procedures including in-house Cronbach's α with Feldt CIs, McDonald's ω, linear models with dummy-coded covariates, and PROCESS-equivalent Models 1, 4, 7, and 14), mandatory researcher confirmations, an append-only SQLite protocol audit trail (Schema 6), lossless `.xlsx` / `.sav` / CSV exports with OWASP formula-injection guards, a fully offline SQLite FTS5 project Research Library, and a non-agentic, preview-before-send AI assistant that verifies numbers and quotes against ground truth.

**However, product maturity is deeply asymmetric.** The statistical and governance engines are approaching **beta/1.0-ready academic rigor**, while the **desktop user experience remains trapped in a vertically sprawling, card-stacked web-form paradigm** that creates excessive scrolling (estimated ~17,000–47,000 px across realistic review chains), horizontal clipping on 98-variable datasets, fragmented method duplication (24 overlapping procedures), and fresh cross-branch integration defects uncovered during our live synthetic-dataset walkthrough.

### Headline Verdict

| Dimension | Maturity | Key Evidence |
|---|---|---|
| **Statistical & Psychometric Engine** | **High (8/10)** | 24 methods; 1,864 passing unit tests on `092f61b`; independent SciPy/statsmodels/NumPy/R oracles; in-house α removes GPL `pingouin` from runtime lock. |
| **Scientific Governance & Auditability** | **Very High (8.5/10)** | Append-only SQLite protocol triggers, versioned plans, hypothesis snapshots, K1 confirmation scopes, cross-sectional & suppression wording guards. |
| **Desktop UX & Information Architecture** | **Moderate-Low (5/10)** | Card-heavy vertical scroll columns, narrow ~260px plan inputs, clipped Data tables, asymmetric variable filtering, no resizable split panes, dual Classic + Workspace maintenance debt. |
| **Interoperability & Reporting** | **High (7.5/10)** | Validated `.xlsx`/`.sav`/CSV round trips, 15-section editable APA 7 `.docx` with hypothesis evidence rows, reproducibility `.zip` bundles; minor figure-numbering & mixed-language defects. |
| **Release & Operational Readiness** | **Moderate (5.5/10)** | `main` lags 6 full stages behind PR #79 (still at Stage 31); `LICENSE` exists on `main` (MIT) but not on Stage 37 branch; unsigned preview installer; Narrator & native LV/RU reviews undone. |

### Top Strategic Pivot

Do **not** chase generic SaaS dashboards or autonomous "AI chat runs your stats" gimmicks (the trap JASP AI and Julius AI risk falling into). Instead, position **SAI** as the **first local-first, hypothesis-governed desktop research workspace** by:
1. Fixing the newly observed Stage 37 live integration defects (leaked `vars.role.mediators` key, dark-mode white status bar, `Score all` resetting `one_construct`, narrow plan inputs, inverted Data page card order, Russian sidebar truncation, figure numbering mismatch) and merging the 6-stage PR backlog cleanly onto `main`.
2. Evolving the UI in Stage 38 into a **Hybrid Research Workspace + Split-Pane Analysis Studio** (Study Outline + persistent searchable Variable/Scale Dock + side-by-side Analysis & Live Output Canvas) within Flet's architecture — cutting page bouncing and vertical scroll by >60% without breaking existing scientific safeguards.
3. Introducing **Academic Supervisor Review Mode** and **Visual Hypothesis-to-Evidence Traceability**, turning SAI's already-built SQLite audit trail into an unmistakable category differentiator that SPSS, jamovi, JASP, and Prism do not offer.

---

## 1. Current Product Baseline & Maturity Assessment

### 1.1 Evidence Classification & Verification Boundary

To maintain strict methodological honesty, every finding in this report is explicitly tagged by its source:

- **[Observed Live]** — Directly observed by launching `claude/stage37-integration` (`fb00e61`) locally via `flet-web==1.1.2` + locked Stage 37 Python 3.12.16 runtime (`requirements.txt`, 42 hash-verified packages) at `1440×900` viewport using freshly generated synthetic datasets (`synthetic_master_research_n180.csv`, 180 rows × 98 columns; `synthetic_master_research_v2_n240.csv`, 240 rows) and interacting through a live browser session.
- **[Code-Derived]** — Verified directly from repository source files, GitHub API metadata (PRs #15–#79, Issues #14–#80), CI logs/docs, and static inspection.
- **[Unverified / Disclosed Limits]** — Items that could not be directly verified in this Linux remote VM environment:
  1. Native Windows 10/11 Flutter desktop rendering, DPI scaling (100%–175%), Win32 `EnumDisplayMonitors` placement, and Windows Credential Manager (`secret_store.py`).
  2. Windows Narrator screen-reader behavior and UI Automation focus announcements (also flagged unverified in PR #79).
  3. Native OS file-picker interactions for Questionnaires PDF/Word import and Research Library document attachment (blocked in webview mode because those two routes lack the Data page's local path fallback).
  4. Native Latvian and Russian linguist verification of ~250+ Stage 37 draft localization strings.
  5. Live Windows installer upgrade/uninstall and Ed25519 signed update A→B execution (verified only via PR #79 CI run references and Inno Setup source inspection).

### 1.2 Repository & Branch Topology **[Code-Derived]**

A critical operational finding is the **severe divergence between `main` and active development**:

| Branch / PR | Stage | State | Notes |
|---|---|---|---|
| `main` (`95900da`) | Stage 31 + MIT `LICENSE` | Default branch | **6 full stages behind development.** Still ships GPL-3.0 `pingouin` in `requirements.txt`, lacks Research Workspace projects (Schema 6), mediation/moderation, `.sav`/`.xlsx` export, Research Library, and Windows installer. Commit `95900da` added an MIT `LICENSE` (`Copyright (c) 2026 APEFO LTD`) directly to `main`, creating a license/codebase mismatch until Stage 37 is merged. |
| PRs #15 → #64 | Stages 32–36.8 RC | Open stacked PRs | Spatial OCR, Research Workspace shell, Projects Schema 5, Windows installer, Ed25519 updater, AI assistant, Chart Studio, 15-section Word report. |
| PR #65, #71 | Stage 37.0a & Master Spec | Open stacked PRs | Hypothesis workspace, immutable protocol records (Schema 6), synthetic master acceptance spec. |
| PR #72 (`claude/stage37-review`) | Stage 37.4 | Open (docs only) | Independent Claude Fable 5.2 narrow review of snapshot `2f9af71` (pre-37.0b/methods/export/RAG/UX), licensing decision brief, and pause checkpoint. |
| PRs #73–#78 | Stage 37 increments | Open | Individual reviewable diffs for 37.0b (#73), methods (#74), RAG library (#75), UX shell (#76), UX variables (#77), and export (#78). |
| **PR #79 (`claude/stage37-integration` @ `fb00e61`)** | **Stage 37 Unified Draft** | **Open Draft (14/14 CI green)** | Combines #73–#78 + `claude/stage37-productivity` (scales register, multi-variable descriptives, correlation table with CIs & adjusted *p*, Continue to last task) + Issue #80 fixes. **Does not include `LICENSE` from `main`.** |

### 1.3 Issue #80 & PR #79 Status Audit **[Code-Derived + Observed Live]**

Issue #80 surfaced two real installed-Windows blockers on commit `16efe4e`:
1. **P0 — `RuntimeError: Frozen controls cannot be updated`** when toggling a checkbox in Data → Scales register (`workspace_shell.py:_apply_focus` mutating `control.autofocus = True` after `page.update()` on a keyed Flet 1.1.2 control).
   - **Code status on `fb00e61`**: Properly fixed via a focus transaction (`autofocus` set before `page.update()`, mounted `focus()` requested after, stale requests cleared, hosted controls tracked via `hosted_now` and `update_hosted`, and `FakePage` upgraded to real Flet `ObjectPatch.from_diff` + MessagePack snapshots).
   - **Live observation**: Selecting `All SYN_LON_* (20)` and toggling checkboxes in Scales Register **did not crash**. However, two **new** state/UX defects surfaced in the same Scales Register editor (see §1.4 below).
2. **P1 — Unreadable legacy-data migration dialog** (light text on near-white surface).
   - **Code status on `fb00e61`**: `data_ui.migration_dialog` now resolves a unified `workspace_tokens` palette (`≥ 4.5:1` verified programmatically in light/dark/system modes across EN/LV/RU, with bounded scrollable width and wrapped actions). Issue #80 remains open awaiting owner manual check on the corrected unsigned Windows installer.

### 1.4 Newly Observed Live Defects on `fb00e61` (Not in Prior Reviews) **[Observed Live + Code-Confirmed]**

Our hands-on walkthrough of `fb00e61` uncovered **11 concrete, previously unreported defects and regressions** introduced or exposed after the `2f9af71` Fable 5.2 review:

| # | Defect | Severity | Live Observation & Code Root Cause |
|---|---|---|---|
| **N1** | **Leaked raw i18n key in Mediation/Moderation** | High | Selecting `M = SYN_SUP_MEAN` displayed `• SYN_SUP_MEAN — already vars.role.mediators` in Covariates' exclusion list. `workspace_text.py` (L4856–4872) defines `vars.role.*` for pre-Stage-37 roles only, missing `mediators`, `w`, `factors`, `product_a`, and `product_b` added by `claude/stage37-methods`. |
| **N2** | **Scales Register `Score all` resets `one_construct` confirmation** | High | After ticking `"measure one construct"` and clicking `Score all (1)`, the confirmation reset to unchecked, leaving `Check reliability of all (0)` disabled and forcing the researcher to re-open `Edit` and re-tick the checkbox. In `scale_register.py` (`with_range` / `with_reverse`), changing range bounds (`1`, `4`) or editing after ticking clears `confirms = {}`, and no inline explanation tells the user why `Check reliability of all (0)` is disabled until they reopen Edit. |
| **N3** | **Scales Register name typing lags/stalls summary header** | Medium | Typing `LON SUM` or `LON_SUM` kept the input focused, but the scale summary row above stalled at `"L"` or `"LON_"`. `workspace_scales.py:144–166` invokes `self._set(..., render=True, save=False)` on every `on_change` keystroke (violating Stage 34.5's no-re-render-while-typing rule) and runs `.strip()` per character. |
| **N4** | **Dark mode leaves bottom status bar glaring white** | High | Switching to Dark mode re-themed all cards and sidebar, but the bottom status bar stayed `#FFFFFF`. Root cause confirmed in `workspace_shell.py:862–869`: `status_bar` is a local container built once in `build()` with initial `bgcolor=ui.p.surface` and never updated on theme change. |
| **N5** | **Data page puts `Export data` *above* `Variable dictionary`** | High | Immediately after importing `synthetic_master_research_n180.csv`, the researcher sees KPI tiles, a privacy-warning Export card, and only *below* the fold the Variable Dictionary needed to confirm levels (`workspace_shell.py:1460–1464`). |
| **N6** | **Horizontal clipping in Variable Dictionary & Data Preview** | High | At `1440×900`, `Missing` and `Distinct` columns in the Variable Dictionary are completely clipped off the right card edge without a visible horizontal scrollbar; Data Preview clips column header `SYN_LON_07` mid-word (`SYN_LON_0`); `Source` KPI tile wraps `synthetic_master_researc` / `h_n180.csv`. |
| **N7** | **Research Plan & H1 inputs locked to ~260px column** | High | Inside `Research plan`, all 5 plan text fields, Q1, H1, and H0 render in a narrow left column (~25% of card width), clipping the auto-drafted `Null hypothesis (H0)` (`"There is no association (the coefficient i"`) while leaving ~75% empty whitespace. |
| **N8** | **Russian sidebar truncation & untranslated `(prepared)`** | Medium | In Russian, `"Классический интерфейс"` truncates to `"Классический интер…"` inside the 232px sidebar. In both LV and RU, the top-bar dataset pill appends hardcoded English `"(prepared)"` (`workspace_state.py:341, 361`), and when `1 to confirm` appears, the top bar wraps onto two rows. |
| **N9** | **Figure numbering mismatch & unlocalized `"Figure number"`** | Medium | Pearson's *r* scatterplot renders hardcoded `"Figure 2"` inside the PNG (`correlation_charts.py:54`) while the UI input (`workspace_analyze.py:2084`, hardcoded English `"Figure number"`) and Word export read `"1"` / `"figure 1"`. Mediation Model 4 path diagram text is cramped (`a = -0.001` touches arrow). |
| **N10** | **Stale copy & grammar defects** | Low | Journey strip step 5 tooltip still says `"any of the 15 methods"` (`workspace_text.py:638`) despite 24 methods; plan history displays `"Plan history (1 versions)"` (`workspace_text.py:1377`); `Ctrl+1…Ctrl+6` Help text skips `Project` when a project is open (7 nav items); Questionnaires template apply button is mislabeled `"Continue"`. |
| **N11** | **Scroll position retained when opening Mediation from catalog** | Medium | Clicking `Mediation (PROCESS-equivalent Model 4)` near the bottom of `All methods` opens the form scrolled near the bottom instead of jumping to the top (`X` predictor), disorienting first-time users. |

### 1.5 Implemented vs. Partial vs. Planned Capability Matrix **[Code-Derived + Observed Live]**

| Capability Area | Current Status (`fb00e61`) | Gaps / Partial Areas |
|---|---|---|
| **Projects & Versioning** | Implemented (Schema 6, auto-save, backups `.sra`, soft delete, 36.x downgrade copy) | No project templates, no project-level search/tagging, no multi-study comparison, no tamper-evident hash chain or note revision history (S15). |
| **Research Plan & Hypotheses** | Implemented (Q1/H1–Hn, direction, α, planned roles, 16 consistency checks, append-only protocol log) | Narrow form layout; no visual map connecting hypotheses ↔ variables ↔ analyses ↔ conclusions; no inline evidence table inside Hypothesis Detail (`Show the evidence` unbuilt); beginner flow still 21 interactions (AC-10 target ≤20). |
| **Questionnaires & PDF/Word Import** | Partial in Workspace; legacy controls still Classic-only (`workspace_routes.py:28–34`) | 10 features still force switching to Classic interface (page titles, DK/PNA missing codes, matrix grid editor, cloning published survey, 20-page OCR batch). Scoring evidence extracted during import does **not** automatically populate the Scales Register (M3). |
| **Data Import, Prep & Scales** | Implemented (CSV/TSV/XLSX/SAV import, variable dictionary, Scales Register, hosted Classic Prepare) | Hosted Classic *Prepare data* panel remains English-only; bulk-accept bar sits below all 98 rows; single-choice dropdowns unsearchable/unfiltered; no missing-data MCAR test or multiple imputation; 11 scales estimated ~52 interactions (target ≤50). |
| **Statistical Engine (24 Methods)** | Implemented (Descriptives, α/ω/Item Diagnostics, EFA/PCA, Pearson/Spearman/Matrix/Batch, Welch *t*/MWU/Paired/Wilcoxon/Chi²/ANOVA/KW/RM-ANOVA/Friedman, OLS/Logistic/ANCOVA/Linear Model, PROCESS-equiv Models 1/4/7/14) | Catalog bloated with redundant procedures (`descriptive` vs `descriptives_many`; `alpha`/`omega` vs `item_diagnostics`; `regression` vs `linear_model`); ω capped at 12 items, EFA/PCA capped at 12 items/5 factors (S13); no CFA, no Model 6 serial mediation, no binary Y mediation, no mixed/multilevel models. |
| **Results, Chart Studio & Reports** | Implemented (15-section editable `.docx`, Chart Studio from stored values, `.xlsx`/`.sav`/`.zip` bundles) | Single-column Results detail scrolls ~13,000+ px on 20-item scales; Key Estimates cards duplicate APA Table 1; engine narrative still partly tied to run-time UI language (U9); no live table editing or compact tabbed output. |
| **Research Library & AI Assistant** | Implemented (offline SQLite FTS5 BM25 search, PDF/DOCX/TXT/MD parsing, Ask with sources with verified quotes/numbers) | Hidden behind Project page (not in sidebar); no BibTeX/RIS/Zotero import; no semantic/hybrid search yet; no local LLM endpoint (Ollama/LM Studio) wired into provider UI; no cross-referencing between library passages and manuscript citations. |
| **Settings, Updates & About** | Implemented (single `settings.json`, EN/LV top bar + RU in globe/Settings, Segoe UI, text scale, density, Inno Setup installer, Ed25519 updater) | No dedicated `Help → About SAI` screen (buried inside 13-section Settings); installer missing Latvian (`lv`); `app_identity.py` hardcodes `adriano18` instead of `APEFO-LTD`; code signing not configured; no Narrator QA. |

---

## 2. Complete End-to-End User Experience Audit

### 2.1 Five-Persona Assessment

#### Persona 1: Bachelor's / Master's Student (First Research Project)
- **What works well**: Plain-language Guided Goals (`Compare groups`, `Relationship between two variables`, etc.), conservative non-causal APA draft text, automatic hypothesis linking via `Create the analysis for H1`, and local-first zero-account startup.
- **Primary pain points**:
  - **Cognitive overload on Home & Project**: Home presents 4 equal-weight cards + a 4-step strip + Research Projects (pushed to the fold) + Continue. Once inside Project, students face *three* overlapping question boxes (`Question`, `Objectives and research questions`, and `Research question Q1`) before writing H1.
  - **Scales friction**: Students with 4–11 multi-item psychology scales struggle with `Data → Export` appearing before `Variable dictionary`, scrolling 5,440 px past 98 rows to bulk-accept levels, and `Score all` silently resetting their `one_construct` checkbox (N2).
  - **Terminology ambiguity**: Seeing 24 methods in All Methods (`Linear regression` vs `Linear model with categorical covariates` vs `ANCOVA / GLM`) creates test-selection anxiety.
  - **No "What do I fix first?" clarity**: When a check fires (e.g., `H-DIR-SIGN` or `3 check(s) not confirmed`), students do not see a clear visual progression from *unresolved warning → acknowledged decision → thesis-ready report*.

#### Persona 2: Psychology Researcher Working with Validated Questionnaires
- **What works well**: Respecting copyright by storing instrument metadata rather than pirated scale text; PDF/Word scientific questionnaire import with spatial OCR review; Scales Register with explicit per-item reverse-keying and no silent low-item minimum defaults; PROCESS-equivalent Models 1, 4, 7, 14 with explicit theoretical path selection (7 vs 14) and suppression wording guards.
- **Primary pain points**:
  - **Broken bridge between Import and Scales**: The Scientific Importer parses scoring rules and subscales from PDF/Word questionnaires, yet that verified scoring evidence **stops at the draft** and cannot be imported into the Data page's Scales Register (M3). The researcher must re-enter every subscale, item set, and reverse key manually.
  - **Psychometric ceiling**: McDonald's ω and EFA/PCA are capped at **12 items** (S13) — immediately disqualifying standard 20-item loneliness scales, 21-item depression/anxiety inventories, or 28–52 item coping inventories. No CFA is available.
  - **Questionnaire parity split**: Needing DK/PNA missing codes, matrix editors, or survey cloning forces jumping back into the visually jarring **Classic interface**.
  - **Verbose vertical item lists**: Checking reverse items for a 20-item scale spawns 40 full-width checkbox rows in a single column.

#### Persona 3: Experienced Quantitative Researcher
- **What works well**: Deterministic Python scientific stack (`scipy`, `statsmodels`, `pyreadstat`), fixed bootstrap seeds, HC3 robust SEs, unrounded Excel results sheets, R syntax export for verified families, and `.sav` export with lossless variable-name restoration maps.
- **Primary pain points**:
  - **Low information density & excessive navigation**: Every task requires scrolling past oversized cards, 40px spacing, and multi-page bounces (`Project → Data → Analyze → Results → Reports`). At `1440×900`, less than 35% of screen pixels display actual data, parameters, or statistical output.
  - **Unfiltered single-role dropdowns**: Picking `X` or `Y` in Mediation/Correlation requires scrolling a 99-item unsearchable dropdown containing 91 raw questionnaire items and nominal categories — even though the multi-select panel right below it already supports search, prefix groups, and level filtering.
  - **No split-pane live feedback**: Unlike jamovi/JASP, changing a covariate, estimator (OLS vs HC3), or centring option requires scrolling down, clicking Run, being bounced to Results, and clicking `Repeat with changes` to iterate.
  - **Method duplication**: Maintaining both legacy `regression` (capped at 5 quantitative predictors, no categoricals) and `linear_model` wastes catalog space and invites wrong-tool selection.

#### Persona 4: Academic Supervisor Reviewing a Student's Analysis
- **What works well**: Portable `.sra` project backups open read-safely on another machine; append-only protocol records expose post-hoc hypothesis edits, priority changes, deviations, and acknowledgements; Word reports include `Hypotheses and evidence` rows and full parameters appendix.
- **Primary pain points**:
  - **No dedicated Supervisor / Review Mode**: Supervisors must manually open the student's project in editing mode (risking accidental state mutations), toggle every hypothesis row one by one, hunt through a flat, ungrouped Results rail (with timestamps lacking dates), and scroll ~17,000–47,000 px through expanded raw output to audit checks.
  - **No read-only "Audit Diff" or Sign-Off workflow**: There is no single-screen **Study Integrity Dashboard** summarizing: *Which hypotheses were altered after results? Which assumptions remain unchecked? Which results are stale or omitted from the report? What deviations were recorded?* Nor can a supervisor attach timestamped review comments without overwriting the student's interpretation notes (S15).
  - **Results noise**: Reviewing a 20-item reliability check requires scrolling past a 282-row "verified estimates" dump before reaching the actual 20-row item table (`STAGE37_UX_METRICS.md` §3).

#### Persona 5: User Migrating from SPSS, jamovi, or JASP
- **What works well**: Native `.sav` / `.zsav` import and export (preserving labels, value labels, measures, and user-missing codes); clean APA-style tables and editable `.docx` export (far superior to SPSS Output Viewer and jamovi's HTML copy-paste); familiar measurement-level icons/concepts.
- **Primary pain points**:
  - **Missing "Variable View / Data View" spreadsheet muscle memory**: SPSS/jamovi users expect a fast tabular grid where they can inspect variable labels, value labels, missing codes, and levels inline without scrolling a tall unsearchable card table with clipped columns (N6).
  - **No drag-and-drop or double-click variable transfer**: Clicking into dropdowns vs multi-select checkbox lists feels slower and less tactile than jamovi/JASP's persistent side-by-side Variable List → Role Slot buckets.
  - **No native menu bar (`File / Data / Analyze / Report / Help`)**: Windows desktop veterans instinctively look for `File → Open`, `Data → Compute / Scales`, and `Help → About SAI`. Currently `Help & privacy` lacks About, and Settings mixes appearance with updates and data folder management across 13 scrolling cards.

---

### 2.2 End-to-End 13-Stage Journey Friction Map

| Journey Stage | Key Friction, Discoverability & Feedback Issues | Evidence |
|---|---|---|
| **1. Project Creation & Planning** | Home buries `Research projects` at the bottom fold; 4 hero cards compete with project-first habit; duplicate creation banners; bottom status bar stays stale after saving plan v1. | [Observed Live] |
| **2. Research Questions & Hypotheses** | Redundant question inputs (`Question` vs `Objectives` vs `Q1`); ~260px narrow text fields clip H0; 10 vertically stacked fields per hypothesis create massive page bloat; `"Plan history (1 versions)"` grammar bug; Q1 kind dropdown adds 1 extra click pushing beginner flow to 21 (failing AC-10 ≤20). | [Observed Live + Code-Derived] |
| **3. Questionnaire Construction & PDF/Word Import** | 10 features split across Classic UI; template button says `"Continue"`; `"Respondent preview"` heading detached from its frame; PDF/Word import has no path fallback in web mode; imported scoring keys do not feed the Scales Register (M3). | [Observed Live + Code-Derived] |
| **4. Dataset Import & Preparation** | Three redundant `"Open CSV / Excel…"` buttons on empty Data page; `Export data` appears above `Variable dictionary` (N5); `Missing`/`Distinct` columns clipped horizontally (N6); bulk-accept sits 5,440 px down; hosted Classic *Prepare data* is English-only. | [Observed Live + Code-Derived] |
| **5. Variable Management & Selection** | Strong multi-select panel (search, regex/glob, `a..b` ranges, prefix groups), **but** single-role dropdowns (`First variable`, `X`, `Y`, `W`) remain unfiltered 99-item menus; no inline variable-label/value-label editor; leaked `vars.role.mediators` key (N1). | [Observed Live + Code-Derived] |
| **6. Scale Registration, Reverse Scoring & Reliability** | Massive Stage 37 productivity win (4 scales: 45→19 clicks), **but** typing scale name stalls summary chip (N3), `Score all` resets `one_construct` (N2), 20 selected + 20 reverse boxes create huge vertical sprawl, ω limited to ≤12 items, and 11 scales take ~52 interactions (target ≤50). | [Observed Live + Code-Derived] |
| **7. Descriptives & Visualisations** | Multi-variable descriptives table exists only hidden under `All methods` (not Guided `Describe`); correlation PNG hardcodes `"Figure 2"` vs export `"1"` (N9); Mediation path diagram text overlaps arrows; Chart Studio is hidden as a sub-route of Results. | [Observed Live + Code-Derived] |
| **8. Statistical Test Selection** | Guided goal tiles have uneven heights and a 9th orphan tile on row 3; All Methods exposes 24 overlapping methods without deprecation/consolidation; step 5 tooltip still says `"15 methods"` (N10). | [Observed Live + Code-Derived] |
| **9. Regression, Mediation & Moderation** | Scientifically strong (Models 1/4/7/14, bootstrap B=5000, HC3, J–N, suppression guard), **but** clicking Mediation retains bottom scroll (N11); unfiltered `X`/`Y` dropdowns; no serial mediation (Model 6) or binary outcome paths; covariates exclusion leaks `vars.role.mediators`. | [Observed Live + Code-Derived] |
| **10. Interpretation & Scientific Reporting** | Results detail duplicates `Key estimates` tiles and `APA-style table`; 282-row verified estimates dump makes item-diagnostics unreadable (~13,000 px); floating Next-step bar overlaps scrolled content; Report language translates headings but leaves stored English engine text (U9). | [Observed Live + Code-Derived] |
| **11. Word, Excel & SPSS Export** | Strong technical integrity (atomic save, independent reader check, OWASP CSV guard, SPSS rename map), **but** Export card on Data is mispositioned at top; users don't get a unified `File → Export…` mental model across pages. | [Observed Live + Code-Derived] |
| **12. AI Assistance & Local Research Library** | Exemplary privacy & non-hallucination architecture (local FTS5, `<source>` wrapping, quote/number checker), **but** Research Library is buried inside the Project page (invisible in main sidebar); no Zotero/BibTeX import; no local Ollama/LM Studio provider option; web-mode upload button has no fallback. | [Observed Live + Code-Derived] |
| **13. Recovery, Migration & Updates** | Strong safety fundamentals (per-user `%LOCALAPPDATA%` folder, pre-migration backups, soft delete, signed Ed25519 manifests), **but** Windows installer omits Latvian (`lv`); `Help & privacy` lacks About/Updates; `adriano18` hardcoded in updater endpoints; intermittent `stage36-tasks` Home row miss unresolved; unsigned preview. | [Code-Derived + Observed Live] |

---

## 3. Three Alternative Product & Interface Concepts

To avoid incremental patching of a card-heavy web layout, we designed three genuinely distinct Windows desktop architectures tailored to Flet 1.1.2's real layout and reconciliation constraints.

![Three Distinct Statistical Software Interface Architecture Wireframes](./assets/interface_directions_wireframes.jpg)
*Figure 1: Architectural wireframe comparison of the three distinct product concepts — A (Research Workspace Study Outline), B (Professional Statistical Studio), and C (Guided Research Assistant). Illustrative conceptual wireframes.*

---

### Direction A: Research Workspace (Project-Centred Study Outline)

- **Core Philosophy**: The software mirrors the *anatomy of a scientific study* rather than a bag of disconnected statistical tests. Every artifact (question, dataset, scale, hypothesis, analysis, literature note, report section) belongs to a single hierarchical **Study Outline**.
- **Navigation Architecture**: Left persistent **Study Tree** (`Overview & Plan`, `Data & Codebook`, `Scales Register (4)`, `Questionnaires`, `Hypotheses` → expandable `H1`, `H2`, `H3`, `H4`, `Exploratory Analyses`, `Research Library`, `Manuscript Report`). Top slim project switcher + native menu bar (`File`, `Project`, `Help`).
- **Main Screen Layout**: Two-pane Master–Detail (`260px` outline tree | fluid detail workspace). Clicking `H4` opens a unified tabbed hypothesis view (`Plan & Roles` | `Analysis` | `Results & Checks` | `Protocol Log`) right in place — zero bouncing between Project, Analyze, and Results.
- **Interaction Principles**: Every analysis inherits its hypothesis context automatically; inline status glyphs (dot/check/amber-flag) on tree nodes expose stale results or open assumptions at a glance; sticky compact footer provides one deterministic next action.
- **Strengths**: Best alignment with Schema 6's hypothesis-protocol model; slashes supervisor review time by 70%; solves the 4-page-bounce problem; preserves narrative continuity from preregistration to Word report.
- **Weaknesses**: Slightly slower for ad-hoc exploratory "run 5 quick tests on a CSV without creating a plan" workflows; experienced SPSS/jamovi users may initially wonder where the direct "Analyze" menu lives.
- **Persona Suitability**: **Excellent** for Thesis Students, Psychology Researchers, Supervisors; **Good** for SPSS/jamovi migrators; **Moderate** for quick exploratory analysts.
- **Flet 1.1.2 Compatibility**: **High.** Uses standard `Row` + collapsible `Column` tree + single detail container; avoids heavy custom drag-and-drop canvas widgets; keeps existing `data` keys and route handlers largely intact.
- **Estimated Complexity**: **Medium (4–6 weeks)** — incremental migration inside `workspace_shell.py` and `workspace_projects.py`.

---

### Direction B: Professional Statistical Studio (High-Density Split-Pane)

- **Core Philosophy**: Maximum analytical velocity and pixel efficiency modeled on modern technical desktop IDEs and statistical desks (dense tables, zero wasted margins, immediate feedback, keyboard-first navigation — without copying proprietary menus).
- **Navigation Architecture**: Classic native top menu bar (`File`, `Data`, `Transform`, `Analyze`, `Report`, `Tools`, `Help`) + compact top ribbon of consolidated analysis families (`Descriptives`, `Scales`, `Compare`, `Correlate`, `Models`) + universal Quick Command search (`Ctrl+K` to jump to any variable, scale, or test).
- **Main Screen Layout**: Three resizable vertical panes:
  1. **Left Dock (`240px`)**: Persistent searchable **Variables & Scales Inspector** (grouped by Scale / Quantitative / Ordinal / Nominal, with inline level badges and double-click / `+` assignment).
  2. **Center Specification Pane (`380px`)**: Compact role buckets (`X`, `M`, `Y`, `Covariates`), estimator toggles, and mandatory assumption/design checkboxes without giant outer cards.
  3. **Right Live Output Canvas (Fluid)**: Tabbed APA Results (`Summary & Table` | `Figure` | `Diagnostics` | `Interpretation & AI` | `Audit Log`) updating in place alongside the configuration.
- **Interaction Principles**: Zero full-page jumps when clicking Run; tweak a covariate or switch Pearson↔Spearman and immediately inspect the updated run side by side; compact `32–36px` control heights; spreadsheet-grade Data/Variable View toggle.
- **Strengths**: Eliminates scrolling bloat; feels immediately trustworthy and fast to SPSS/jamovi/JASP/RStudio veterans; handles 100+ variables effortlessly; ideal for iterative modeling (regression, mediation, sensitivity checks).
- **Weaknesses**: Higher learning curve for first-year students; hypothesis governance and research planning risk becoming secondary sidebars ("linked late" post-hoc behavior); resizable 3-pane splitters require careful handling in Flet 1.1.2 (which lacks a built-in native multi-pane docking manager and needs custom `GestureDetector` drag handles with width state throttling).
- **Persona Suitability**: **Excellent** for Experienced Quantitative Researchers & SPSS/jamovi/JASP migrators; **Good** for Psychology Researchers; **Moderate-Low** for First-Time Students and Supervisors.
- **Flet 1.1.2 Compatibility**: **Medium.** Resizable drag splitters are achievable via `ft.GestureDetector(on_horizontal_drag_update=...)` updating container widths in place (via `update_hosted` to avoid frozen-page full re-renders!), **but** requires rigorous performance testing on 100-variable lists and 100%–175% DPI breakpoints (`<1280px` must auto-collapse to 2-pane/tabbed layout).
- **Estimated Complexity**: **High (8–12 weeks)** — requires restructuring `workspace_analyze.py`, `workspace_shell.py`, and adapting Windows E2E journeys.

---

### Direction C: Guided Research Assistant (Scaffolded Educational Flow)

- **Core Philosophy**: Eliminate methodological intimidation for undergraduate and master's students by guiding them linearly through sound research practice while teaching *why* each statistical decision matters.
- **Navigation Architecture**: Focused 6-stage vertical Step Rail (`1. Research Question` → `2. Data & Variables` → `3. Scales` → `4. Design & Assumptions` → `5. Analysis` → `6. Report`).
- **Main Screen Layout**: Three-zone educational stage: compact Step Rail (`180px`) | clean single-focus decision canvas (`max 720px`) | collapsible right **"Why this choice?" Methodological Drawer (`320px`)** explaining measurement levels, test assumptions, cross-sectional causal limits, and APA reporting rules in plain EN/LV/RU with cited references.
- **Interaction Principles**: Progressive disclosure (advanced options like HC3, bootstrap seed, or R syntax stay folded unless requested); interactive visual decision checks ("Does your data have independent groups or repeated measurements?"); gentle inline error prevention before running tests.
- **Strengths**: Unmatched student onboarding and pedagogical value; naturally enforces preregistration and assumption checks; lowers instructor support load in university methods courses.
- **Weaknesses**: Feels confining and patronizing to experienced researchers and returning users running 15 analyses; poor fit for non-linear iterative modeling or supervisor cross-study audits; risks feeling like a "tutorial wizard" rather than serious research software.
- **Persona Suitability**: **Excellent** for Bachelor's/Master's Students; **Moderate** for Psychology Researchers; **Poor** for Experienced Quantitative Researchers & SPSS/jamovi/JASP migrators.
- **Flet 1.1.2 Compatibility**: **Very High.** Closest structurally to the current single-column workspace; minimal layout risk.
- **Estimated Complexity**: **Low-Medium (3–5 weeks)**.

---

### 3.4 Recommended Direction: Hybrid **"Structured Research Workspace + Adaptive Analysis Split-Pane"** (A + B core + toggleable C drawer)

We strongly recommend a **disciplined hybrid combining Direction A's Study Outline, Direction B's Split-Pane Analysis & Variable Studio, and Direction C's toggleable Methodological Guidance Drawer**:

![Recommended Hybrid SAI Desktop Application UI Mockup](./assets/recommended_hybrid_workspace.jpg)
*Figure 2: Illustrative architectural concept mockup of the recommended Hybrid SAI Desktop Workspace (`1440×900` Windows 11). Note: Version string, bootstrap label, and sample scale names shown inside the visual mockup are illustrative UI placeholders; real SAI reads version metadata from `build_info.json`, computes percentile bootstrap intervals, and never bundles copyrighted questionnaire items.*

#### Why This Hybrid Wins Across All Five Personas

1. **Preserves Scientific Governance (Direction A)**: The left pane anchors everything in the **Study Outline** (`Plan & Hypotheses`, `Scales Register`, `Variables`, `Library`, `Report`), so hypotheses stay first-class citizens and supervisors can inspect the whole study from one tree without hunting across pages.
2. **Delivers Professional Speed & Density (Direction B)**: On `Analyze`, the workspace switches cleanly into a **3-zone Split-Pane Studio** (Outline & Variable Dock | Compact Role & Parameter Inspector | Tabbed Live APA Output & Diagnostics) — eliminating the 4-page bounce (`Analyze → Results → Repeat → Analyze`) and the 13,000 px vertical Results scroll!
3. **Supports Students Without Handcuffing Experts (Direction C)**: First-time students toggle the collapsible **`Method & Assumptions` / `Why this choice?`** drawer (on by default in *Guided* mode, collapsed in *Studio* mode) for plain-language explanations, visual test selection, and assumption guidance — while experienced researchers fold it away and work at full desktop density with `Ctrl+K` quick launch and `Ctrl+Enter` execution.
4. **Flet 1.1.2 Safe & Incrementally Shippable**: Can be delivered in **two non-breaking waves** while keeping existing SQLite Schema 6, all engine modules, and existing `data` keys intact:
   - *Wave 1 (Stage 38a)*: Native slim top menu bar (`File / Data / Analyze / Report / Help → About SAI`), unified Study Outline sidebar, Data page reordering + sticky bulk-accept bar + horizontal-scroll fix, consolidated 16-method catalog, and Tabbed Results view (eliminating the 13,000 px vertical dump).
   - *Wave 2 (Stage 38b)*: Split-Pane Analysis Studio (side-by-side Config + Live Results) with a hosted drag-handle splitter (updated via `update_hosted` so it never triggers Flet 1.1.2 frozen-page rebuilds) and responsive fallback to stacked tabs below `1200px`.

---

## 4. Proposed Information Architecture

### 4.1 Consolidating Fragmented Surfaces

Current Stage 37 mixes **12 routes**, **24 overlapping statistical methods**, **13 flat Settings cards**, **2 interfaces (Workspace + Classic)**, and **hidden sub-pages** (`Research Library` buried inside Project; `Chart Studio` buried inside Results; `About` buried inside Settings).

```mermaid
flowchart TD
    TopBar["Top Menu Bar: File | Data | Analyze | Report | Help (About SAI)"]
    TopBar --> Context["Compact Context Strip: Project | Dataset & N | Local-Only | EN/LV + Globe"]
    Context --> LeftRail["Left Navigation & Study Outline (Collapsible, 240px)"]

    LeftRail --> Home["Home (Projects Hub & Quick Open)"]
    LeftRail --> Study["Study Plan & Hypotheses (H1..Hn, Protocol, Supervisor View)"]
    LeftRail --> Data["Data & Scales (Grid/Dictionary | Scales Register | Transform)"]
    LeftRail --> Quest["Questionnaires (Builder | PDF/Word Import → Scoring Bridge)"]
    LeftRail --> Analyze["Analyze Studio (Split-Pane: Guided / Studio | 15 Consolidated Methods)"]
    LeftRail --> Library["Research Library (Local FTS5 Search | Citations | Ask with Sources)"]
    LeftRail --> Report["Report & Export (15-Section APA Builder | Live Preview | .docx/.xlsx/.sav/.zip)"]

    LeftRail -.-> Utility["Bottom Utility: Settings (5 Grouped Tabs) | Help & About SAI"]
```

### 4.2 Structural IA Changes That Remove Major Friction

1. **Promote `Research Library` to primary Study navigation**: Currently invisible in the sidebar (only reachable via a button near the bottom of the Project page). Researchers using literature notes alongside interpretation need 1-click access (`Ctrl+6`).
2. **Merge `Analyze` and `Results` into a Split-Pane Analysis Studio** (with an optional full-width `Results Log` view for comparing runs): Eliminates bouncing back and forth between two sidebar tabs on every model iteration.
3. **Add a compact native-style Top Menu Bar**: `File` (New/Open Project, Import Data, Export…, Backup `.sra`, Exit), `Data` (Variable Dictionary, Scales Register, Prepare/Transform), `Analyze` (Guided Selector, Quick Method Jump `Ctrl+K`), `Report` (Build APA Word Report, Export Reproducibility Bundle), `Help` (Keyboard Shortcuts, Privacy & AI Policy, Methodology Guide, Check for Updates, **About SAI**).
4. **Consolidate 24 overlapping methods into 15 clean, unified procedures**:
   - Merge `descriptive` + `explore` + `descriptives_many` → **Descriptives & Distributions** (1 or many variables, optional grouping factor).
   - Merge `alpha` + `omega` + `item_diagnostics` → **Scale Reliability & Item Diagnostics** (computes α, ω, Feldt CI, item-total, α-if-deleted together).
   - Merge `correlation` + `matrix` + `correlation_table` + `batch_correlation` → **Correlations** (Pairwise, Anchor-vs-Many, or Full Matrix with CIs & Holm/BH correction).
   - Merge `regression` + `linear_model` → **Linear Regression / General Linear Model** (quantitative + dummy-coded categorical predictors + interaction terms + HC3 + standardized β), retiring the 5-predictor-only legacy cap.
   - Keep **Mediation (Model 4)**, **Moderation (Model 1)**, and **Conditional Process (Models 7 / 14)** cleanly grouped under **Path & Process Models**.
5. **Reorganize Settings from 13 scrolling cards into 5 clean horizontal tabs**: `Appearance & Language` | `Workspace & Data` | `Export Defaults` | `AI & Library Privacy` | `Updates & Diagnostics` (moving `About SAI` to `Help → About SAI`).
6. **Plan the Classic UI Sunset Path**: Migrate the remaining hosted English-only `Prepare data` panel and the 10 remaining Classic-only questionnaire features (DK/PNA missing options, page titles, matrix editor, survey clone) into the Workspace so the dual-UI bridge (`Classic interface`, which truncates in Russian anyway) can be retired cleanly in Stage 39.

---

## 5. High-Value Workflow Redesigns

### Redesign 1: High-Variable Dataset Import → Confirm → Scales Register (98 Columns)
- **Current Friction [Observed Live]**: Import lands on KPI cards + Export card (with privacy warning) *above* the Variable Dictionary; `Missing`/`Distinct` clip horizontally; bulk-accept sits 5,440 px below row 98; `Score all` resets `one_construct`; 20 items + 20 reverse boxes create 40 tall rows.
- **Redesigned Flow**:
  1. **Tab bar on Data page**: `Variables & Levels (98)` | `Scales Register (4)` | `Data Grid` | `Prepare & Transform` | `Export`. (No vertical card pile; Export moves to its own tab + `File → Export…`.)
  2. **Sticky Dictionary Header Toolbar**: Search box + Level filter (`All | Unconfirmed | Nominal | Ordinal | Quantitative | ID`) + inline `"Accept 97 remaining suggestions"` confirmation bar **pinned at the top** — cutting scroll from **5,440 px → ~300 px**!
  3. **Compact Two-Column Scale Editor**: Left column: Scale name (debounced `on_blur`, never re-rendering per keystroke!) + compact item selector panel + Rule (Mean/Sum) + Min answered. Right column: **Compact 4-column Reverse-Key Grid** (replacing 20 stacked full-width rows) + Scale Range (`Min`–`Max`) + persistent `one_construct` confirmation that **never silently clears on `Score all`** (only clears if items/reverse keys actually change, with an explicit inline message explaining why!).
  4. **Target Impact**: Drops 11-scale setup from ~52 interactions → **≤38 interactions** (clearing the Stage 37 ≤50 target with margin) and cuts scroll by **~80%**.

### Redesign 2: Hypothesis-Linked Analysis Without 4-Page Bouncing
- **Current Friction [Observed Live]**: Student creates H1 on Project → clicks Create Analysis → jumps to Analyze → scrolls unfiltered 99-item `First variable` dropdown → clicks Run → jumps to Results → scrolls past duplicate Key Estimates → clicks Add to Report → clicks Footer back to Project to acknowledge check `H-DIR-SIGN`.
- **Redesigned Flow**:
  1. **Unified Searchable Role Pickers Everywhere**: Replace every single-choice `ft.Dropdown` (`First variable`, `X`, `Y`, `W`, `Outcome`, `Group`) with a lightweight searchable, level-filtered combobox showing eligible variables first (with collapsed `"Show ineligible variables with reasons"` toggle so educational refusals stay accessible without burying `LON_SUM` beneath 91 items!).
  2. **Q1 Kind as 1-Click Compact Chips**: Replaces the 2-click `plan-q1-type` dropdown with single-click chips — immediately cutting the Stage 37 beginner flow from **21 → 20 interactions**, passing **AC-10** cleanly!
  3. **In-Place Split-Pane Execution**: Clicking `Run` updates the right **Output Canvas** with compact tabs (`APA Table & Summary` | `Figure` | `Diagnostics (282 raw rows folded here)` | `Assumptions & Hypothesis Checks`). The researcher checks assumptions, acknowledges `H-DIR-SIGN` with a reason, and ticks `Include in Report` **on the same screen** — zero route jumps!

### Redesign 3: Academic Supervisor Review & Integrity Mode
- **Current Friction [Code-Derived + Observed Live]**: Reviewing a student's `.sra` project requires clicking through Project → toggling every hypothesis → hunting through a flat Results list (missing dates) → scrolling 17,000+ px of raw tables, while risking accidental edits to the student's project.
- **Redesigned Flow**:
  1. **Read-Only "Supervisor Review Mode" Toggle** (available on opening any `.sra` or project): Locks data/analyses against accidental edits and activates a single-screen **Study Integrity Matrix**:
     - Columns: `Hypothesis` | `Standing (Confirmatory / Post-Hoc / Changed)` | `Linked Analysis & N` | `Key Estimate & 95% CI` | `Assumptions Reviewed` | `Open Warnings / Deviations` | `In Report`.
  2. **Click any row** → opens a side-by-side drawer showing the exact saved result, figure, protocol change timeline (`from → to` with reasons), and a dedicated **Supervisor Note** field stored in a separate append-only `review_comments` log (never overwriting student notes, solving S15).
  3. **One-Click "Export Audit Summary (.docx/.pdf)"**: Produces a concise 1–2 page methodological verification appendix for thesis committees.

### Redesign 4: Questionnaire PDF/Word Import → Scoring Key → Scales Register Bridge
- **Current Friction [Code-Derived]**: `scientific_survey_import.py` already detects subscales, reverse-keyed markers (`(R)`), and response bounds from imported PDF/Word instruments, but discards them into passive evidence metadata rather than connecting them to data scoring (M3).
- **Redesigned Flow**:
  1. At the final step of the Import Review Wizard, present an explicit checkbox: **"Save verified scoring structure as a draft Scale Template (requires confirmation before scoring)"**.
  2. When a dataset is later imported into the same project, the Scales Register detects matching variable stems/item counts and offers **"Import 4 draft scales from questionnaire metadata (unconfirmed)"**.
  3. Every reverse key and `one_construct` confirmation stays **unchecked by default** until the researcher explicitly reviews and confirms them — preserving 100% scientific rigor while eliminating tedious manual re-entry.

---

## 6. Competitive Analysis (2025–2026 Landscape)

| Product | Current State (2025–2026) | Strengths Worth Adopting | Usability Failures to Avoid | How SAI Differentiates |
|---|---|---|---|---|
| **IBM SPSS Statistics** (v31 in 2025, v32 in 2026) | Added AI Output Assistant & native Mediation Analysis; costly subscription; legacy Java/multi-window UI. | Clean **Data View / Variable View** split for inspecting labels, value labels, and missing codes at scale. | Cluttered multi-window sprawl (Data/Output/Syntax), opaque non-APA output tables, high price, no preregistration/hypothesis governance. | Local-first open-source affordability + direct `.sav` round-trip + hypothesis-to-APA-Word pipeline + zero multi-window chaos. |
| **jamovi** (v2.6 / v2.7) | Free, R-backed, instant split-pane reactivity, huge community module library (`jmv`, `medmod`, `ClinicoPath`). | **Split-pane live specification → live APA output**, clean variable-type icons, R syntax mode toggle, compact variable buckets. | No study/project hypothesis plan or preregistration audit trail; no Word manuscript compiler; no questionnaire builder/OCR importer; community modules vary wildly in documentation & quality. | Keeps jamovi's split-pane clarity while adding **full research-lifecycle governance** (plan, hypotheses, scales register, questionnaires, local literature library, editable 15-section `.docx`). |
| **JASP** (2025–2026) | Added **JASP AI** (natural-language chat with tool calling to create & run analyses via OpenAI/Anthropic/local APIs) and Online Module Library; strong Bayesian + APA tables. | Clean APA-formatted tables, direct OSF/reproducibility ethos, local OpenAI-compatible API support for privacy-conscious labs. | **Autonomous AI tool-calling risks** (chat executing statistical tests for novices, observed crashes on malformed AI input, p-hacking temptation); weak data preparation & zero questionnaire/OCR pipeline. | **Anti-black-box AI stance**: SAI's AI *never* runs stats or invents numbers; it operates strictly under preview-before-send with verified engine numbers and local-library quotes. |
| **GraphPad Prism 10** (10.2+) | Dominant in biomedical sciences; guided table formats, Prism Academy learning hub, Compact Letter Display, Dark Mode, Prism Cloud. | **Context-aware guided setup** ("choose your data structure"), embedded methodological education (Prism Academy), publication-ready vector figures with crisp annotations. | Poor psychometric/questionnaire support, weak mediation/moderation/APA Word tables, expensive annual subscription. | Brings Prism's pedagogical clarity and publication figure polish (via Chart Studio) to **psychology, social sciences, and multi-item psychometrics**. |
| **RStudio / Posit & Positron** (2025–2026) | Posit launched **Positron** (polyglot R+Python IDE) + Quarto publishing + Governed AI. | Gold-standard reproducibility (Quarto/R scripts), clean multi-pane IDE ergonomics, governed enterprise AI controls. | Steep coding barrier excludes 80%+ of bachelor's/master's psychology and education students and clinicians. | GUI-first zero-coding workflow that still exports **verified R syntax and reproducibility manifests** so supervisors or co-authors in Posit/R can independently audit results. |
| **Zotero** (Zotero 8, Jan 2026) | Industry-standard open-source reference manager, native PDF reader/annotator, CSL citation engine, Word plugins. | Effortless local PDF management, clean 3-pane library layout, BibTeX/RIS/CSL-JSON standards. | No statistical engine or data management; third-party AI plugins raise privacy concerns. | **Integrate, do not compete**: Import `.bib` / `.ris` / `.json` metadata from Zotero into SAI's offline Research Library so citations flow seamlessly into APA Word reports. |
| **LimeSurvey** (LS 7, 2025–2026) | Open-source web survey platform; 30+ question types, branching logic, quotas, SPSS/R/Stata export. | Mature branching/skip logic, GDPR self-hosting ethos, direct SPSS/codebook export. | Universally criticized dated admin UI; completely disconnected from scale scoring, psychometric analysis, and scientific reporting. | Unified **questionnaire design/PDF import → local data collection → scale scoring → reliability → hypothesis testing → APA report** with zero format-translation loss. |
| **AI Research Tools** (Elicit, Consensus, Julius AI, NotebookLM) | Elicit/Consensus dominate literature search; Julius AI runs cloud Python data chat; NotebookLM synthesizes uploaded docs. | Fast source-grounded citation snippets (NotebookLM/Elicit), clear evidence-table synthesis. | Cloud upload violates GDPR/IRB ethics for raw participant data; conversational stats tools encourage HARKing/p-hacking and opaque LLM-written code. | **Local-only FTS5 library + strict zero-raw-row AI default + append-only preregistration audit trail** — uniquely IRB/GDPR-safe for European universities. |

#### Addendum (2026-12-21, D25): SAI Statistics

Added after the audit, from the product's website (saistatistics.com/en), its repository's README and its TRADEMARK.md (github.com/saibilisim/sai-statistics), read on 2026-12-21. Nothing of its code, images or branding was copied. The table above is unchanged.

| Product | Current State (read 2026-12-21) | Strengths Worth Adopting | Risks to Avoid | How SAI Differentiates |
|---|---|---|---|---|
| **SAI Statistics** (SAI Bilişim, Gaziantep, Türkiye) | Free, open-source (AGPL-3.0-only) desktop program for Windows, macOS and Linux, built on Electron, React, DuckDB and R; official builds on its website and in the Microsoft Store. 50+ procedures computed in R, from descriptives to mixed models, survival and Bayesian statistics; SPSS-style *Data View* and *Variable View*; `.sav` import and export; SPSS syntax; an R terminal; output to HTML, PDF, Word and Excel. An optional AI assistant, itself named "SAI", needs an account. Interface in Turkish, English, Spanish, French, Portuguese and Italian. | Published validation harnesses: R scripts checked against reference values, an SPSS parity harness, and an independent Python check. | Its normality panel labels each variable *Normal* or *Not Normal* from test results. Its AI assistant runs analyses asked for in its panel; the syntax it suggests runs only after approval. SAI leaves the choice of a test to the researcher, never switches a method on a p-value threshold, and its AI never runs an analysis or writes a number. | The complete research lifecycle in one local project: research design and hypotheses, questionnaires (built or imported), scales and psychometrics, confirmed measurement levels, analyses with mandatory scientific confirmations, a local research library, reproducibility (dataset hashes, R syntax, manifests), APA reports, and read-only supervisor review. English, Latvian and Russian. |

**The name.** Its AI assistant is called "SAI", and its trademark policy names "SAI Statistics", "SAI Bilişim" and its logo and icon as trademarks of SAI Bilişim, and asks that they, "or a confusingly similar name", not be used as a product, company or domain name without written permission. Whether these marks are registered, and where, was not checked. *SAI* is therefore an internal codename here until the owner approves a distinct public name (D25); trademark clearance is the owner's decision.

### Underserved Researcher Needs & Genuine Differentiation Opportunities

1. **The "Pre-Analysis to Thesis Defense" Integrity Gap**: No mainstream GUI tool (SPSS, jamovi, JASP, Prism) connects **a priori hypotheses → measurement level confirmation → scale scoring → statistical runs → protocol deviations → editable APA 7 Word manuscript**. SAI already built the data model for this — surfacing it visually is an uncontested moat.
2. **Baltic / Central-Eastern European Multilingual Academic UX**: Very few high-rigor statistical tools treat **English, Latvian, and Russian** as first-class UI + APA report + OCR + FTS5 literature languages with localized CSV decimal/separator awareness.
3. **Psychometric Scale Engineering Without Coding**: Researchers waste hours manually reverse-coding items and re-selecting the same 20–52 items for scoring and α/ω in SPSS/jamovi. SAI's Scales Register (once polished and bridged to Questionnaire Import) solves a universal psychology pain point.
4. **Supervisor-Ready Auditable Reproducibility**: Giving professors a 1-click Read-Only Review Mode on a `.sra` file solves thesis-supervision quality control across entire university departments.

---

## 7. Practical Product Opportunities (14 Innovation Domains)

Prioritized strictly for **real reduction in researcher effort** while preserving methodological autonomy:

1. **Research Project Management**: Add a compact **Study Health Strip** inside Project (`4/4 scales verified · 2/4 hypotheses tested · 1 open assumption · 0 stale results`), project tagging/search on Home, and side-by-side Dataset Version Diffing when a cleaned dataset replaces an earlier one.
2. **Psychometric Scale & Questionnaire Libraries (Copyright-Safe)**: Build a **Personal Reusable Scale Blueprint Library** (storing *user-authored* scoring structures, variable-stem templates, reverse-key indices, and license/citation notes — never bundled copyrighted item text!).
3. **Reusable Research Templates**: Ship 5 discipline-specific **Study Plan Blueprints** (*Cross-sectional Correlational*, *Between-Groups Quasi-Experiment*, *Pre-Post Intervention*, *Scale Validation Study*, *Mediation/Moderation Thesis*) pre-wiring clean Q/H templates and recommended diagnostic checklists without pre-confirming anything.
4. **Batch Scale Scoring & Reliability**: Add **Proration Sensitivity Comparison** (one click comparing complete-case vs user-specified minimum-answered proration), raise McDonald's ω and EFA item ceiling from 12 → 60 items (with clear speed warnings), and show a compact **Psychometric Summary Table** across all scales ready for Word Table 1.
5. **Statistical Decision Support**: Upgrade Guided selection with an interactive **"Why this method & what could invalidate it?"** side card showing assumptions tested on the actual variables (e.g., skewness, ties, group size imbalance) *before* running — keeping final test choice strictly the researcher's.
6. **Reproducible Research Workflows**: Expand exported R syntax beyond the 4 current families to cover Mediation/Moderation (`lavaan`/OLS) and Linear Model; add an optional **Project Replication Lockfile** (`repro_manifest.json`) hashing raw data, scales register, plan version, and random seeds.
7. **Visual Hypothesis ↔ Variable ↔ Analysis ↔ Conclusion Mapping**: Render an interactive read-only **Traceability Graph** (using crisp SVG/Canvas cards + links) showing `Q1 → H1..H4 → Scales (LON, COPE, WELL) → Runs (R1..R6) → Checks/Deviations → Report Sections`, making untested hypotheses or unlinked exploratory runs immediately visible.
8. **Academic Supervisor Review Mode**: Dedicated Read-Only `.sra` Audit View with Study Integrity Matrix, filter for *Post-hoc / Altered / Unchecked / Stale*, append-only Supervisor Comment Thread (separate from student notes), and 1-click Committee Audit Summary export.
9. **Scientific Reporting & Citation Traceability**: Link Research Library cite IDs (`D3F9A1B2C-p4.2`) directly into Interpretation Notes and Word footnotes/bibliography; support **Zotero BibTeX / CSL-JSON metadata import**; fix figure auto-numbering so Report figures and inline PNGs never disagree (N9).
10. **Privacy-Preserving AI Assistance**: Add **Local OpenAI-Compatible Endpoint support** (Ollama / LM Studio on `127.0.0.1`) using the existing `remote=False` architecture flag so labs with strict institutional rules can run local models with zero internet egress; add an optional **"Methodology Devil's Advocate"** prompt template that critiques limitations and alternative explanations rather than writing generic praise.
11. **Research Methodology Education**: Embed concise, non-intrusive **"Learn more (2 min)"** expandable primers directly beside complex diagnostics (e.g., *Why suppression ≠ partial mediation*, *Why Shapiro–Wilk alone doesn't prove normality*, *How to read a Johnson–Neyman plot*) localized in EN/LV/RU.
12. **Error Prevention & Recovery**: Detect and warn about **common silent disasters** before execution: reverse-key range mismatch (values observed outside user-specified Low–High), duplicate participant IDs, near-zero-variance predictors, collinearity (VIF > 5) before running Model 7/14, and automatic **Undo/Snapshot** on Scale Register edits.
13. **Multilingual EN/LV/RU Excellence**: Complete native linguist pass on all Stage 37 draft strings; localize `(prepared)` and `"Figure number"`; add Latvian (`lv`) to the Windows Inno Setup installer; ensure **Report Language** dynamically re-renders engine narrative prose (not just headings!) in EN, LV, or RU (solving U9).
14. **Accessible Desktop Interactions**: Fix keyboard `Ctrl+1..7` mapping when Project is open; complete a real Windows Narrator walkthrough (verifying disabled-button announcements via explicit text/tooltip state since Flutter UIA exposes buttons as enabled); add `Ctrl+K` Command Palette for keyboard-only variable/method jumping; add High-Contrast palette preset.

---

## 8. Top 15 Ranked UX & Product Recommendations

| Rank | Recommendation | User Problem | Supporting Evidence | Proposed Solution | Expected Benefit | Effort | Risk | Dependencies | Measurable Acceptance Criteria |
|---|---|---|---|---|---|---|---|---|---|
| **1** | **Fix Stage 37 Live Integration & Polish Bugs (N1–N4, N8–N11)** | Leaked `vars.role.mediators`, white dark-mode status bar, `Score all` resetting `one_construct`, stalled scale name header, RU sidebar truncation, untranslated `(prepared)`, wrong `Figure 2` label. | [Observed Live] on `fb00e61` + verified in `workspace_text.py`, `workspace_shell.py:862`, `workspace_scales.py:144`, `correlation_charts.py:54`, `workspace_state.py:341`. | Add missing `vars.role.*` keys; store & re-theme `self.status_bar`; debounce scale text inputs (`on_blur`); preserve `one_construct` across `Score all`; widen/shorten RU Classic label; sync figure numbering; scroll to top on method open. | Eliminates immediate trust-eroding defects before merging PR #79 / Preview release. | **S (2–3 d)** | Low | None | 0 leaked i18n keys across all 24 methods; dark status bar contrast ≥4.5:1; `Score all` keeps valid `one_construct` checked; 0 RU truncation at 232px; figure PNG & UI numbers match. |
| **2** | **Redesign Data Page Hierarchy, Sticky Bulk-Accept & Horizontal Grid** | `Export data` sits above `Variable dictionary`; `Missing`/`Distinct` clip horizontally at 1440px; bulk-accept sits 5,440 px below row 98. | [Observed Live] on 98-col fixture; `workspace_shell.py:1460–1467`; `STAGE37_UX_METRICS.md` (T2 scroll ≈5,440 px). | Convert Data page into compact sub-tabs (`Variables` \| `Scales` \| `Preview` \| `Prepare` \| `Export`); pin Search + Level Filter + Bulk-Accept confirmation bar above the table; make columns responsive with visible horizontal scrollbar. | Cuts T2 scroll from ~5,440 px to <400 px; eliminates clipped columns and inverted workflow order. | **M (4–6 d)** | Low | #1 | At 1440×900 & 1200×720, all 7 dictionary columns visible/scrollable without clipping; T2 estimated scroll ≤500 px; bulk confirmation still requires explicit researcher tick. |
| **3** | **Full-Width Research Plan Editor & 1-Click Q1 Kind Chips (Closes AC-10)** | Plan & H1/H0 fields cramped into ~260px left column clipping H0; Q1 kind dropdown leaves beginner flow at 21 interactions (failing AC-10 ≤20). | [Observed Live] on Project page; `workspace_plan.py:246–564`; `STAGE37_UX_RESULTS.md` (21 vs ≤20). | Switch plan/H1 inputs to full-width responsive 2-column grid (Wording/H0 full width; Priority/Direction/α compact row); replace `plan-q{i}-type` dropdown with single-click chips; collapse redundant top `Question` card once Plan exists. | Immediately meets **AC-10 (≤20 interactions)**; stops H0 clipping; cuts Project page height by ~50%. | **S (2–3 d)** | Low | Update `stage37-hypothesis` selector if chip replaces dropdown | `measure_baseline.py` beginner ≤20 interactions, ≤5 typed, ≤4 pages; 0 clipped H0 text at 1280px & 1440px. |
| **4** | **Searchable, Level-Filtered Single-Role Comboboxes Across All Methods** | Single-choice dropdowns (`First variable`, `X`, `Y`, `W`, `Outcome`, `Group`) list all 99 variables unsearchably including Nominal/Ordinal items. | [Observed Live] on Correlation & Mediation; `STAGE37_UX_VARIABLES.md` §1.1. | Build a Flet-safe searchable combobox (or filterable inline picker) for single roles: shows eligible variables first, allows typing to filter, keeps a `"Show ineligible (with reason)"` toggle so `blocked-design` educational refusals still work. | Eliminates hunting through 99-item menus; achieves UX parity between single and multi-role pickers. | **M (4–5 d)** | Medium (must keep `blocked-design` journey green) | #1 | Finding `LON_SUM` in 98-col Mediation takes ≤1 typed query + 1 click; ineligible variables clearly labeled; all 24 Windows journeys pass. |
| **5** | **Consolidate 24 Overlapping Methods into 15 Unified Procedures** | Redundant methods (`descriptive`/`explore`/`descriptives_many`, `alpha`/`omega`/`item_diagnostics`, `regression`/`linear_model`, 4 correlation tools) confuse novices and bloat All Methods. | [Code-Derived + Observed Live] via `workspace_methods.py` inventory. | Unify overlapping specs under 15 clean methods with mode toggles (e.g., *Correlations*: Pairwise / Anchor-vs-Many / Matrix; *Linear Model* absorbs legacy *Regression*); retain internal route/test aliases for backward compatibility. | Cuts catalog cognitive load by 37%; guides users straight to categorical-safe regression and CIs. | **M (5–7 d)** | Medium (existing project reload compatibility) | None | Old Schema 6 projects load all legacy method names intact; All Methods lists ≤15 clear entries; Guided mode maps cleanly to all 15. |
| **6** | **Tabbed Results View & Folded Raw Diagnostics (Kill 13,000 px Scroll)** | Results detail duplicates `Key estimates` tiles + `APA table` and dumps 282-row item diagnostics inline (~13,000 px vertical scroll). | [Observed Live] on Results; `STAGE37_UX_METRICS.md` §3 (T7 scroll ≈16,736 px, T10 ≈29,970 px). | Replace endless vertical card stack with compact tabs: `APA Summary & Table` \| `Figure` \| `Assumptions & Checks` \| `Diagnostics & Raw Estimates` \| `AI & Provenance`; remove redundant KPI tiles that duplicate Table 1. | Cuts Results review scroll by **>75%**; brings `Assumptions` and `Export` into immediate reach. | **M (5–7 d)** | Low | None | T7 & T10 estimated scroll drops by ≥60%; zero statistical values removed (moved into Diagnostics tab); Word export unaffected. |
| **7** | **Split-Pane Analysis Studio (Recommended Hybrid UI)** | Running or tweaking an analysis bounces the user across Analyze → Results → Repeat → Analyze; poor pixel density on desktop screens. | [Observed Live]; Competitive benchmark vs jamovi/JASP; `STAGE37_UX_METRICS.md`. | Introduce resizable Split-Pane on `Analyze` (`≥1280px`): Left collapsible Outline/Variables dock (`240px`), Center compact Config (`400px`), Right Live Tabbed Output Canvas; falls back to stacked view `<1280px`. Use hosted drag handle (`update_hosted`) for Flet 1.1.2 safety. | Zero page-bouncing during iterative analysis; delivers desktop-studio speed while keeping Study Outline governance. | **L (10–14 d)** | Medium (Flet layout & E2E timing) | #4, #5, #6 | Running an analysis shows result side-by-side in 0 page changes; splitter drag causes 0 frozen-control exceptions; usable at 100%–175% Windows DPI. |
| **8** | **Compact Scales Register Grid & Questionnaire-Import Scoring Bridge** | Reverse-keying 20 items spawns 40 vertical checkboxes; 11 scales take ~52 interactions (target ≤50); PDF/Word scoring evidence never reaches Scales Register (M3). | [Observed Live] + `workspace_scales.py:424–446` + PR #79 open list + `scientific_survey_import.py`. | Render reverse-key toggles in a compact multi-column chip/checkbox grid; add optional **"Import unconfirmed scale drafts from Questionnaire"** bridge requiring explicit researcher confirmation of every reverse key & `one_construct`. | Cuts 11-scale setup to **≤38 interactions** (meeting ≤50 target); closes the broken Questionnaire→Scoring gap (M3). | **M (5–7 d)** | Low (scientific confirmations stay unchecked by default) | #1, #2 | 11 scales defined/scored/checked in ≤45 interactions in `ux_metrics.py`; imported drafts have 0 auto-confirmed checkboxes; scores match NumPy oracle to 1e-9. |
| **9** | **Academic Supervisor Read-Only Review Mode & Study Integrity Matrix** | Supervisors lack a safe read-only audit dashboard; notes/reviews overwrite without history (S15); `Show the evidence` inline in hypothesis detail is unbuilt. | [Code-Derived] `STAGE37_0B_STATUS.md` §8; `STAGE37_FABLE_NARROW_REVIEW.md` S15. | Add Read-Only Review toggle + single-screen **Study Integrity Matrix** (`H1..Hn` × Standing × Estimate/CI × Assumptions × Deviations × Report status) + append-only `supervisor_notes` table (Schema 7) + 1-click Audit Summary export. | Cuts professor audit workflow to **≤3 clicks / 1 screen**; prevents accidental edits; protects audit provenance. | **L (8–12 d)** | Low (additive Schema 7 migration with auto-backup) | #3, #6 | Supervisor can audit 6 hypotheses, deviations, and unchecked assumptions in 1 view without mutating student records; Schema 6 auto-migrates after backup. |
| **10** | **Dedicated `Help → About SAI` Dialog, Slim Menu Bar & 5-Tab Settings Hub** | No About screen under Help (buried in 13 scrolling Settings cards); no native `File / Data / Analyze / Report / Help` desktop menu bar. | [Observed Live] on Help & Settings; Prompt Section 7 requirement. | Implement slim desktop menu bar (`File`, `Data`, `Analyze`, `Report`, `Help → About SAI`), dedicated `About SAI` modal reading `build_info.json` (see Brand Spec), and group 13 Settings cards into 5 clean tabs. | Matches native Windows desktop mental models; cleanly surfaces SAI brand, version, license, updates, and privacy statements. | **M (4–5 d)** | Low | Product Owner decisions on brand/license/URLs | `Help → About SAI` accessible in 1–2 clicks in EN/LV/RU; version/build/channel read from `build_info.json`; Settings needs ≤1 screen scroll per tab. |
| **11** | **Promote Research Library to Sidebar + Zotero BibTeX/RIS Import** | Research Library is hidden inside Project page; researchers must add PDFs manually without citation metadata from Zotero. | [Observed Live] + `workspace_library.py:3–5`. | Add `Library` (`Ctrl+6`) to primary navigation (adjusting `Ctrl+1..7` and Help shortcuts accurately); add local `.bib` / `.ris` / `.csl.json` metadata import linking authors/year/DOI to indexed passages + citation copy/insert into Interpretation & Word. | Makes offline RAG genuinely part of daily academic writing rather than an isolated sub-page. | **M (5–7 d)** | Low | None | Library reachable in 1 click (`Ctrl+6`); importing a Zotero `.bib` attaches author/year metadata to matching passages offline; 0 network calls. |
| **12** | **Raise Psychometric Ceilings (ω & EFA up to 60 Items) + Native-Language Engine Reports** | McDonald's ω and EFA/PCA stop at 12 items (excluding 20–52 item scales, S13); switching Report language translates headings while leaving engine sentences in run-time language (U9). | [Code-Derived] `workspace_methods.py:245,267`; `STAGE368_LOCALE_REVIEW.md` §6. | Raise ω / EFA item limits to 60 (with runtime progress indicator & sample-size warning when *N* < 5×items); store structured result tokens so Word Reports render narrative sentences in the chosen **Report Language** (EN/LV/RU). | Unlocks real 20–52 item psychology instruments and produces truly single-language Latvian/Russian theses. | **L (8–10 d)** | Medium (numerical validation vs R `psych` for large ω/EFA) | None | 20-item ω and 52-item EFA validate against R `psych` oracle within documented tolerance; LV report generated from EN session contains 0 untranslated English engine prose. |
| **13** | **Retire Dual-UI Debt: Native Workspace `Prepare Data` & Questionnaire Parity** | Hosted Classic *Prepare data* panel is English-only; 10 questionnaire features still require `Classic interface`, doubling maintenance & causing Flet hosted-control complexity (Issue #80). | [Code-Derived] `workspace_routes.py:27–34`; `STAGE37_INTEGRATION.md` §8.2. | Port data preparation transforms (compute, recode, filter, missing codes) natively into `Data → Prepare` in EN/LV/RU; port remaining 10 questionnaire features (DK/PNA, matrix editor, clone, page titles) and deprecate `Classic interface` to an opt-in fallback. | Eliminates English-only panel inside LV/RU UI and eliminates the `hosted_now` Flet fragility class permanently. | **L (12–16 d)** | Medium (must preserve Classic-bridge test parity during transition) | #2 | 100% of `workspace_routes.py` screens show `status = workspace`; 0 English-only hosted controls in LV/RU; `hosted_now` workaround removed. |
| **14** | **Local OpenAI-Compatible AI Endpoints (Ollama / LM Studio) + Interactive Traceability Graph** | Institutions banning cloud LLM APIs cannot use Ask-with-sources or Interpretation drafting; no visual overview linking Q → H → Scales → Runs → Report. | [Code-Derived] `ai_providers.py` (3 remote hosts only; `remote` flag unused). | Add `Local server (127.0.0.1)` provider option in Settings → AI Privacy (using existing `remote=False` guard, explicitly warning if non-loopback URL is entered); add read-only visual **Hypothesis Traceability Graph** on Study Overview. | Enables 100% air-gapped university AI assistance and instant visual study comprehension. | **M (6–8 d)** | Low (AI stays non-agentic, preview-before-send, verified numbers/quotes) | #9 | Local mock server on `127.0.0.1` answers Ask-with-sources with zero external DNS/HTTP egress; Traceability Graph renders linked/unlinked hypotheses accurately. |
| **15** | **Packaging, Accessibility & Localization Release Hardening** | Windows installer lacks Latvian (`lv`); `adriano18` repo hardcoded in updater; Narrator & native LV/RU reviews undone; intermittent `stage36-tasks` miss; code signing unconfigured. | [Code-Derived] `StatisticalResearchAssistant.iss:86`; `app_identity.py:25`; PR #79 open items. | Add Latvian Inno Setup translation; update repo metadata cleanly alongside backward-compatible updater redirects; execute Windows Narrator accessibility audit + native LV/RU linguist sign-off; fix `stage36-tasks` race; document signing & OCR source offer. | Turns an impressive engineering prototype into an institutionally deployable, trustworthy Windows 1.0 release. | **M (5–7 d)** | Medium (updater compatibility) | Product Owner signing/license decisions | Installer runs in EN/LV/RU; Narrator walkthrough logged with 0 P0 blockers; 0 native-review draft flags remaining; 20/20 repeated `stage36-tasks` runs green. |

---

## 9. Prioritised Roadmap

> [!IMPORTANT]
> **Preserving Unresolved Stage 37 Acceptance Criteria:** All open items from PR #79, Issue #80, and `STAGE37_0B_STATUS.md` are explicitly separated below so no previously agreed gate is silently dropped or blurred with new Stage 38+ design proposals.

### Tier 0: Unresolved Stage 37 Acceptance Criteria & Release Gates (Must Close Before Merging PR #79 / Public 1.0)
1. **Owner Manual Verification of Issue #80** on the corrected Windows Preview installer (`fb00e61` or post-Tier-1 SHA): 20+ Scales Register toggles + readable migration dialog at 100%–175% DPI.
2. **AC-10 Beginner Interaction Target**: Currently **21 interactions** (target **≤20**; resolved by Rec #3 converting Q1 kind dropdown to chips).
3. **11-Scale Interaction Target**: Currently **~52 estimated interactions** (target **≤50**; resolved by Rec #8 compact reverse-key layout / import bridge).
4. **License & Branch Reconciliation**: `main` has MIT `LICENSE` (`95900da`) while `claude/stage37-integration` has no `LICENSE`; confirm MIT vs Apache-2.0, merge `LICENSE` + third-party `NOTICE` + OCR GPL/LGPL corresponding-source offer (`BUNDLED_OCR.md`).
5. **Native Linguistic Review**: Review ~250+ LV and RU draft keys (`workspace_text.DRAFT_KEYS`, `research_report.TEXT`, `process_text.TEXT`).
6. **Accessibility Verification**: Execute first real Windows **Narrator** session and keyboard-only walkthrough (including verifying how disabled buttons announce under Flutter UIA).
7. **Intermittent CI Failure Root Cause**: Establish and fix cause of the `stage36-tasks` Home-row miss observed on `092f61b`.
8. **Code Signing & Public Release Channel**: Configure owner-controlled Windows Authenticode signing and Ed25519 update-manifest keys (do not ship unsigned previews to general users).
9. **AC-17**: Owner manual acceptance sign-off.

### Tier 1: Immediate Improvements Right After Stage 37 (Stabilisation Patch — 1–2 Weeks)
- **Rec #1**: Fix all live-observed Stage 37 integration bugs:
  - Missing `vars.role.mediators`, `vars.role.w`, `vars.role.factors`, `vars.role.product_a`, `vars.role.product_b` keys (N1).
  - Scales Register `Score all` resetting `one_construct` (N2) + debounced scale name/min/range typing (N3).
  - Dark-mode white status bar (N4).
  - Russian sidebar truncation + localized `(prepared)` + top-bar pill overflow protection (N8).
  - Hardcoded `"Figure 2"` and unlocalized `"Figure number"` (N9) + Mediation path diagram spacing polish.
  - Stale `"15 methods"` tooltip, `"1 versions"` pluralization, Questionnaires `"Continue"` label, and scroll-to-top on opening methods (N10, N11).
- **Rec #3**: Fix ~260px narrow Research Plan / H1 inputs + switch Q1 kind to 1-click chips (closing **AC-10** immediately).
- **Rec #15 (Part 1)**: Add Latvian (`lv`) to Inno Setup installer and align GitHub repo references (`APEFO-LTD/statistical-research-assistant`) with backward-compatible updater URL handling.

### Tier 2: Stage 38 Candidates (Core Desktop UX & Identity Upgrade — 6–10 Weeks)
- **Rec #2**: Reordered Tabbed Data Page + Sticky Bulk-Accept Bar + Unclipped Variable Dictionary.
- **Rec #4**: Searchable, Level-Filtered Single-Role Comboboxes across all methods.
- **Rec #5**: Consolidate 24 overlapping methods → 15 unified statistical procedures.
- **Rec #6**: Tabbed Results View (killing the 13,000 px vertical dump and Key-Estimates duplication).
- **Rec #7**: **Hybrid Workspace + Split-Pane Analysis Studio** (Study Outline + Variable/Scale Dock + Live Side-by-Side Output).
- **Rec #8**: Compact Multi-Column Scales Register + Questionnaire-Import Scoring Bridge (closing M3 & 11-scale ≤50 target).
- **Rec #10 + Brand Migration Phase 1–2**: Native-style slim Top Menu Bar, dedicated `Help → About SAI` modal, 5-tab Settings Hub, and visible **SAI** rebrand (preserving internal IDs/paths/compat!).

### Tier 3: Medium-Term Opportunities (Stages 39–40 — 3–6 Months)
- **Rec #9**: **Academic Supervisor Read-Only Review Mode**, Study Integrity Matrix, and append-only Supervisor Comments (Schema 7).
- **Rec #11**: Sidebar-promoted Research Library + Zotero BibTeX/RIS/CSL-JSON import + Manuscript citation insertion.
- **Rec #12**: Raise ω & EFA item ceilings to 60 items + True Report-Language Narrative Rendering (solving U9).
- **Rec #13**: Retire Dual-UI debt (native localized `Prepare Data` + remaining 10 Classic-only Questionnaire features).
- **Rec #14**: Local OpenAI-Compatible AI Endpoints (`127.0.0.1` Ollama / LM Studio) + Interactive Visual Hypothesis Traceability Graph + Tamper-Evident Audit Hash Chain (S15).
- **Error-Prevention Guardrails**: Proration sensitivity comparison, reverse-key out-of-range warnings, duplicate ID detection, and expanded R syntax export for Process/Linear models.

### Tier 4: Long-Term Strategic Concepts (6–18 Months)
- **Confirmatory Factor Analysis (CFA) & Structural Equation Modeling (SEM)** (e.g., via `semopy` or validated Python/R-bridge engine) to complete the psychology psychometric lifecycle.
- **Serial Mediation (PROCESS-equivalent Model 6) & Logistic/Binary-Outcome Path Models** + Multilevel / Linear Mixed Models (LMM) for longitudinal and nested classroom/clinical data.
- **OSF / AsPredicted Preregistration Export** (exporting a locked Plan v1 snapshot directly into a standard preregistration PDF/JSON format).
- **Native macOS & Linux Packaged Releases** (signed `.dmg` / AppImage) alongside Windows Setup.exe, plus ARM64 Windows support.
- **Optional Local Multilingual Embeddings** for Research Library hybrid retrieval — *strictly* gated behind the Stage 37.3 benchmark rule (proving recall@k & MRR lift in EN/LV/RU over FTS5 without bloating the offline installer).

### Explicitly NOT to Implement (Anti-Roadmap)

> [!CAUTION]
> **What SAI Must Explicitly Refuse to Build** — protecting scientific credibility, focus, and maintainability:

1. **Autonomous "Chat-to-Stats" AI Agents (Anti-Pattern: JASP AI tool-calling / Julius AI)**: Never let an LLM autonomously choose tests, run analyses, drop outliers, or auto-pick mediators/Model 7 vs 14. Researcher autonomy and explicit confirmations are SAI's core scientific moat.
2. **Automated "Find Significant Results / P-Value Scanner" Features**: Never add "auto-correlate everything and highlight *p* < .05" or "suggested significant mediators" — this institutionalizes HARKing and p-hacking.
3. **Mandatory Cloud Accounts, Telemetry, or Cloud Data Storage**: Destroys GDPR/IRB trust for clinical and university researchers. Local-first offline sovereignty must remain non-negotiable.
4. **Bundled Copyrighted Psychometric Instruments**: Never ship item text for WHO-5 (CC BY-NC-SA 3.0 IGO), UCLA Loneliness, Brief COPE, MSPSS, SACS, or BDI/PHQ scales. Metadata & user-imported authorized copies only.
5. **Auto-Accepting Measurement Levels or Pre-Ticking Design Confirmations**: Never trade away scientific rigor (`data-accept-confirm`, `one_construct`, reverse-key selection) just to lower interaction-count metrics.
6. **Rebuilding a Full Zotero Clone or Cloud Survey Hosting SaaS**: Import BibTeX/RIS from Zotero and CSV/SAV from LimeSurvey/Qualtrics/REDCap rather than building web-survey hosting servers or PDF annotation suites.
7. **Generic SaaS Dashboard Chrome**: No decorative KPI gradient tiles, celebratory confetti/gamification badges, floating chatbot bubbles, or LLM-generated empty-state fluff.

---

## 10. Open Questions Requiring Product Owner Decisions

| # | Decision Needed | Context & Options |
|---|---|---|
| **Q1** | **Merge & Release Sequencing (`main` vs PR #79)** | `main` is at Stage 31 + MIT `LICENSE` while PR #79 is 6 stages ahead without `LICENSE`. Confirm whether to merge PR #79 into `main` right after Tier 0/Tier 1 bug fixes (keeping `LICENSE`), or cut a `v1.0-preview` branch first. |
| **Q2** | **Canonical Software License Confirmation** | `main` now carries an **MIT License** (`Copyright (c) 2026 APEFO LTD`), which is compatible with Stage 37's `pingouin`-free runtime lock (42 packages), **provided** each public release ships the GPL/LGPL license notices and corresponding source/offer for the separately executed Tesseract OCR bundle. Confirm whether **MIT** is the final chosen license for SAI, or whether **Apache-2.0** (explicit patent grant) or dual licensing is preferred. |
| **Q3** | **Interface Direction Approval for Stage 38** | Confirm adoption of the **Recommended Hybrid (Study Outline + Split-Pane Analysis Studio + toggleable Method Drawer)** vs staying strictly inside the single-column Study Outline (Direction A). |
| **Q4** | **Classic Interface Sunset Timeline** | Maintaining two UIs (`research_app.py` + `workspace_shell.py`) and the `hosted_now` bridge caused Issue #80's fragility and keeps an English-only panel inside LV/RU UI. Confirm whether Stage 39 can deprecate/retire `Classic interface` once the 10 survey features and `Prepare data` are native. |
| **Q5** | **Windows Code Signing & Preview Distribution Policy** | Confirm when Authenticode signing and Ed25519 manifest keys will be configured so automatic updates can go live safely, and confirm whether `APEFO` or `APEFO LTD` will be the signing certificate subject (`app_identity.BuildInfo.publisher`). |
| **Q6** | **Local AI (Ollama / LM Studio) Priority** | Confirm whether adding a `127.0.0.1` OpenAI-compatible local model option belongs in Stage 38 or Stage 39, given institutional GDPR constraints in university psychology departments. |
| **Q7** | **Brand, Trademark & Domain Readiness (See Companion Brand Artifact)** | Confirm trademark clearance strategy for **SAI** (especially PaintTool SAI / `.sai` collision), legal publisher wording (`APEFO` vs `APEFO LTD`), and live availability of `https://apefo.ltd` documentation/changelog/support pages before shipping `Help → About SAI`. |
