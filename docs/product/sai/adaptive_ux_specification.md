# SAI — Adaptive Hybrid UX Specification & Design System

> **Phase 0 corrections (2026-12-21).** Read [`IMPLEMENTATION_DECISIONS.md`](./IMPLEMENTATION_DECISIONS.md) first; where it differs from this specification, it wins. In short: one canonical, engine-computed example (D1); status labels Implemented / Partial / Planned / Experimental (D2); mockup logos, versions and numbers are illustrative (D3); desktop-local, browser-local and self-hosted server computation are never blurred (D4); supervisor comments live in a detached `.sra-review.json` sidecar, with no tamper-proof claim (D5); layouts cover 100–175 % Windows scaling and one-pane windows (D6); targets are not results (D7); benchmark scope and reproduction (D8).

**Product:** SAI — Scientific Analysis Interface (`apefo.ltd`, APEFO · *"Research with clarity."*)  
**Design Direction:** Approved Hybrid **Research Workspace + Statistical Studio** with **Precision Instrument** Visual Identity  
**Baseline Commit:** Stage 37 integration (`claude/stage37-integration` @ `fb00e61`)  
**Status:** Design Specification (Documentation-Only — Pre-Validation; No Application Code Modified)

> **Relationship to Preserved Audits & Visual Provenance:**  
> This specification refines the hybrid UX recommendation from [`independent_product_ux_audit.md`](./independent_product_ux_audit.md), applies the approved **Precision Instrument** visual system from [`sai_brand_identity_and_migration.md`](./sai_brand_identity_and_migration.md), and aligns with the headless `sai_core` separation and multidisciplinary platform roadmap in [`architecture_and_multidisciplinary_strategy.md`](./architecture_and_multidisciplinary_strategy.md).  
> **Visual Provenance Rule:** All workflow mockups (`wf01`–`wf10`) in this document are **illustrative design mockups** produced to specify the target SAI experience — they are **not** screenshots of the currently shipping application. For an **actual live Stage 37 product screenshot** captured during the baseline walkthrough, see [Section 3.11 (Actual Stage 37 Baseline Comparison)](#311-visual-ground-truth-actual-stage-37-product-vs-illustrative-sai-mockups) and [`actual_stage37_help_live.png`](./assets/actual_stage37_help_live.png).

---

## 1. Adaptive Presentation Architecture: Guided, Standard & Expert

### 1.1 Core Design Principle: One Application, One Engine, Three Presentation Levels

The product owner has approved the hybrid **Research Workspace + Statistical Studio** architecture in principle, with a clear strategic requirement: **SAI must be equally approachable for first-time students and non-statisticians, yet fast and information-dense for experienced researchers and analysts.**

To prevent the historical fragmentation that plagues scientific desktop tools (such as maintaining separate "Classic" vs. "Workspace" apps, which currently accounts for 7,658 LOC of legacy duplication and Stage 37's 3.42 s startup overhead), SAI implements **one consistent application shell** backed by **one shared scientific core (`sai_core`)** and **one project/run schema (Schema 6 `.sra`)**, with **three switchable presentation levels**:

| Dimension | **Guided** *(Approachable Scaffold)* | **Standard** *(Default Balanced Workspace)* | **Expert** *(High-Density Split-Pane Studio)* |
|---|---|---|---|
| **Primary Users** | First-time students, thesis writers, domain specialists (marketing/SEO/HR) who are not statisticians | Regular academic researchers, applied analysts, psychologists, sociologists, business analysts | Quantitative methodologists, statisticians, power users migrating from SPSS/RStudio/jamovi |
| **Default Entry Behavior** | Offered cleanly on first launch; step rail highlights current research stage and next concrete action | Default for returning users; balanced Study Outline + Analysis Config + Live Tabbed Output | 1-click toggle (`Alt+3`); opens keyboard-driven Command Palette (`Ctrl+K`), Variable Dock, and split Model/Output/Syntax panes |
| **Visual Layout Density** | Comfortable (`16px` card padding, `40px` control height, single-column focus + collapsible *"Why This Choice?"* drawer) | Balanced (`12px` padding, `34px` control height, 2-to-3 pane workspace with collapsible rail) | Compact (`8px` padding, `28–30px` controls, 3-pane resizable studio + inline equation/diagnostic inspector + reproducible syntax tab) |
| **Control & Option Disclosure** | Plain-language methodological prompts; primary specification slots visible; advanced estimators (HC3, centering, seed, covariates) tucked cleanly inside *"Methodological Options"* accordion | Standard statistical controls exposed inline; diagnostics, assumptions, and APA tables arranged in tabbed output | Full parameter inspector exposed inline (HC0–HC3/HAC, centering, exact bootstrap seed, contrast coding, residual diagnostics, R/`sai_core` syntax export) |
| **Explanatory Layer** | Concise, citation-backed *"Why This Choice?"* side drawer + explicit plain-language warnings | Contextual micro-hints & diagnostic badges; expandable formula/reference popovers on demand | Minimal chrome; diagnostic badges, raw test statistics, exact assumption p-values, and reproducible code/provenance hashes |
| **Navigation & Input** | Slim labeled rail + numbered task step rail; mouse-first with full keyboard support | Slim rail + top workspace switcher + study outline; full keyboard shortcuts (`Ctrl+1..7`, `Ctrl+Enter`) | Keyboard-first (`Ctrl+K` command bar, `F6` pane cycle, `Alt+1/2/3` mode switch, drag-and-keyboard resizable splitters) |
| **Engine & File Format** | Shared `sai_core` + Schema 6 `.sra` | Shared `sai_core` + Schema 6 `.sra` | Shared `sai_core` + Schema 6 `.sra` |

> **Architectural Rule (Anti-Fragmentation Constraint):**  
> Presentation level (`guided | standard | expert`) is strictly a **view-projection preference** over the shared application state — **never** a separate codebase, separate statistical implementation, separate project file format, or separate route tree. Every control in Guided, Standard, and Expert mutates the exact same typed `StudyState` / `AnalysisSpec` objects in `sai_core`.

---

### 1.2 Lossless Mode-Switching Contract

Switching between **Guided (`Alt+1`)**, **Standard (`Alt+2`)**, and **Expert (`Alt+3`)** via the persistent top-right segmented toggle or keyboard shortcut MUST satisfy five strict invariants:

1. **Zero State Loss:** Active `.sra` project, loaded dataset & SHA-256 checksum, confirmed variable measurement levels, registered scales, active research hypothesis link (`H1`–`Hn`), unsaved or executed `AnalysisSpec` (selected roles `X`, `M`, `W`, `Y`, covariates, estimators, bootstrap `B`, seed), rendered `Run` results, report bindings, and append-only protocol history remain **100% intact** across any sequence of mode transitions (`Guided → Standard → Expert → Guided`).
2. **Non-Destructive Downshifting (`Expert → Guided`):** If a user configures an advanced option in Expert mode (for example, `HC3` robust standard errors, mean-centering of `X` and `W`, custom bootstrap seed `20260412`, or 2 covariates) and switches to Guided mode, SAI **never silently resets or discards** those parameters. Instead, Guided displays a compact, non-intrusive badge inside the step header (e.g., `Advanced options preserved: HC3 SE · Mean-centered · 2 covariates [Inspect]`) so the user stays aware of the exact model being estimated.
3. **Zero Forced Re-Execution:** Switching presentation modes re-renders the view projection of the existing `Run` object immediately without re-running costly bootstrap or regression computations.
4. **Session Persistence vs. Per-User Default:** Default mode is stored in user preferences (never overwriting a collaborator's preference inside the `.sra` file). A supervisor opening a student's `.sra` file sees it in their own preferred presentation level without altering the student's workspace settings.
5. **Instant Discoverability Without Lock-In:** The mode switcher `[ Guided | Standard | Expert ]` remains anchored in the top-right application header across all workspaces (except modal dialogs), with clear keyboard tooltips (`Alt+1`, `Alt+2`, `Alt+3`) and zero patronizing language (never "Beginner / Pro" or "Dumb / Smart").

```mermaid
flowchart LR
    State["Single Source of Truth (sai_core)\n• Schema 6 .sra Project & SHA-256 Dataset\n• Confirmed Variable Dictionary & Scales\n• Active AnalysisSpec (X, M, W, Y, Seed, SE)\n• Executed Runs, Protocol Standing & Report Links"]
    G["Guided View (Alt+1)\nStep Rail · Plain-Language Prompts\n'Why This Choice?' Drawer"]
    S["Standard View (Alt+2)\nStudy Outline · Direct Role Slots\nTabbed APA Output & Diagnostics"]
    E["Expert View (Alt+3)\nCtrl+K Command Bar · Variable Dock\nEquations · R/Python Syntax · Provenance"]

    State <-->|"Lossless View Projection\nZero Recompute · Zero Reset"| G
    State <-->|"Lossless View Projection\nZero Recompute · Zero Reset"| S
    State <-->|"Lossless View Projection\nZero Recompute · Zero Reset"| E
```

---

### 1.3 Progressive Disclosure Hierarchy (Never Permanently Hiding Complexity)

Progressive disclosure in SAI follows a three-tier visibility model so students are never overwhelmed on initial load, while curious learners and senior methodologists are always one click away from full statistical transparency:

| Tier | Always Visible In | Disclosure Mechanism in Lower Modes | Concrete Example (Mediation Model 4) |
|---|---|---|---|
| **Tier 1: Essential Specification & Safeguards** | Guided, Standard, Expert | Always visible at all levels; never hidden | Outcome (`Y`), Predictor (`X`), Mediator (`M`), Mandatory Variable Level & Design Confirmations, Indirect Effect + 95% Boot CI, Non-Causal Wording Guardrail |
| **Tier 2: Standard Methodological Controls** | Standard, Expert | Collapsible *"Methodological Options"* drawer in Guided (with sensible audited defaults visible as summary chips) | Covariates, Bootstrap resamples (`B = 5,000`), Confidence level (`95%`), Assumption checks (Linearity, Normality, VIF, Homoscedasticity), APA table export |
| **Tier 3: Diagnostic, Parametric & Reproducibility Internals** | Expert | Expandable *"Diagnostics & Reproducible Code"* tab in Standard; *"Inspect Technical Details"* link in Guided | Exact OLS equations (`M ~ X`, `Y ~ X + M`), HC0–HC3 estimator selector, fixed RNG seed, percentile vs. BCa CI, complete `sai_core` JSON spec / equivalent R `lavaan` syntax, SHA-256 run provenance |

---

### 1.4 Invariant Scientific Safeguards Across All Presentation Levels

**Scientific rigor does not scale down in Guided mode, and safeguards are not silently bypassed in Expert mode.** Every safeguard below operates inside `sai_core` and is enforced identically across Guided, Standard, and Expert (and SAI Web):

| Safeguard | Enforcement Mechanism in `sai_core` | Guided Presentation | Standard Presentation | Expert Presentation |
|---|---|---|---|---|
| **Measurement Level Confirmation** | Unconfirmed auto-inferred levels block silent confirmatory modeling until reviewed (bulk-review allowed) | Guided step prompt with plain-language Nominal/Ordinal/Scale examples | Top sticky Bulk Confirmation Bar on Data page | Inline status badge + `Ctrl+Shift+C` bulk-confirm action in Variable Dock |
| **Reverse-Keyed Scale Bounds & Min-Answered Rules** | Scale scoring requires explicit bounds, reverse-item selection, and minimum answered threshold (`≥k` items) | Visual chip checklist + clear explanation of reverse scoring | 2-column Scales Register with explicit Mean/Sum & Min-Answered controls | Compact table + programmatic scale definition inspector |
| **Confirmatory vs. Exploratory Standing** | Hypotheses added after data inspection are permanently flagged `Post-Hoc / Exploratory` in the append-only protocol log | Clear amber notice explaining why post-hoc findings are labeled Exploratory | Inline badge on Hypothesis card + Deviation Log entry | Standing column in Study Matrix + immutable SHA-256 lock record |
| **Assumption & Diagnostic Guardrails** | `sai_core` computes assumption checks automatically (e.g., Levene → Welch, Breusch–Pagan → HC3, Ljung–Box → HAC) and flags unaddressed violations | Plain-language callout with 1-click recommended robust switch + logged deviation | Tabbed Diagnostics badge (amber/crimson) + 1-click robust re-run | Inline diagnostic metrics table with exact p-values and 1-click estimator toggle |
| **Non-Causal & Suppression Wording Guardrails** | Cross-sectional mediation/ITS runs automatically attach non-causal / suppression notices to screen summaries and DOCX exports | Highlighted guidance box inside *"Interpret & Report"* step | Persistent guardrail banner beneath Results & Path Diagram | Compact audit banner + included verbatim in exported APA/DOCX notes |
| **Deterministic Reproducibility** | Fixed RNG seed + dataset SHA-256 + engine version stored on every `Run` record | Automatic; summary stamp shown in Report appendix | Visible in Run header & Provenance drawer | Full JSON provenance + copyable reproducible script in Syntax tab |
| **Privacy-First & Verified AI Assistance** | AI is **off by default**; zero data leaves device without explicit per-request preview + Send; numeric mismatch detector flags hallucinated statistics | Same opt-in preview + numeric badge check | Same opt-in preview + numeric badge check | Same opt-in preview + numeric badge check |

---

## 2. Same Analysis Across Guided, Standard & Expert Modes

To demonstrate lossless continuity across all three presentation levels, **Workflows 2, 3, and 4** open the **exact same analysis run** from the synthetic psychology thesis dataset (`synthetic_master_research_n180.csv`, `N = 180`):

- **Research Hypothesis (`H2` — Confirmatory):** Avoidant coping (`COPE_AVOID`) mediates the association between loneliness (`LON_SUM`) and psychological wellbeing (`WELL_SUM`).
- **Specification (`ProcessSpec`):** PROCESS Model 4 (Simple Mediation) · `X = LON_SUM`, `M = COPE_AVOID`, `Y = WELL_SUM` · Bootstrap `B = 5,000` · 95% Percentile CI · Cross-sectional design declared.
- **Shared engine result (canonical, computed — see `IMPLEMENTATION_DECISIONS.md` D1 and `canonical_example.json`):** on the v1 synthetic fixture (n = 175), Model 4 with X = `SYN_LON_TOTAL`, M = `SYN_COPE_DIM1_MEAN`, Y = `SYN_WELL_0_100`: `a = 0.0195 (p < .001)`, `b = 3.680 (p = .033)`, indirect `ab = 0.0716, 95% percentile bootstrap CI [0.0045, 0.1539]` (B = 5,000, seed 37066), direct `c′ = −0.480 (p < .001)`, total `c = −0.408`. The indirect effect is opposite in sign to c′ with an interval excluding zero: *inconsistent mediation (suppression)*. The numbers drawn in `wf02`–`wf04` are illustrative and superseded.

| Transition Property | Workflow 2: **Guided** (`Alt+1`) | Workflow 3: **Standard** (`Alt+2`) | Workflow 4: **Expert** (`Alt+3`) |
|---|---|---|---|
| **Primary Visual Anchor** | 5-step vertical Step Rail + guided confirmation checklist + *"Why This Choice?"* drawer | Study Outline (left) + clean Path & Variable Slots (center) + Tabbed APA Output (right) | `Ctrl+K` Command Bar + Filtered Variable Dock + Model Equations/Diagnostics + Split Path/Table + R Syntax/Provenance |
| **State Preserved on Switch** | Exact same `X/M/Y`, `B = 5,000`, `H2` link, confirmation state, and computed result | Exact same `X/M/Y`, `B = 5,000`, `H2` link, confirmation state, and computed result | Exact same `X/M/Y`, `B = 5,000`, `H2` link, confirmation state, and computed result |
| **Recomputation Triggered?** | **None** (0 ms engine work) | **None** (0 ms engine work) | **None** (0 ms engine work) |
| **Guardrails Preserved** | Variable level confirmation + cross-sectional non-causal reminder + suppression check | Same confirmations + assumption status tabs + non-causal guardrail | Same confirmations + exact VIF/BP/normality diagnostics + non-causal audit flag |

---

## 3. Annotated Catalog of 10 Representative Workflows

Every mockup below uses synthetic data across five disciplines (**Psychology, Sociology, Marketing, SEO & Digital Analytics, and General Applied Statistics / Academic Supervision**) and applies the approved **Precision Instrument** visual identity (`#163A5F` Prussian Navy, `#F6F7F9` light canvas, `#FFFFFF` surfaces, `#1D6F5C` muted teal, `#8C5200` amber, `#B42318` crimson, crisp `1px #D0D7E2` borders, `4–6px` corner radii, zero gradients or AI sparkles).

---

### 3.1 Workflow 1 — First Launch & Onboarding *(General / Multidisciplinary)*

![Illustrative Mockup — Workflow 1: First Launch and Onboarding](./assets/wf01_first_launch_onboarding.jpg)

> *Illustrative Design Mockup (`wf01_first_launch_onboarding.jpg`). Placeholder title-bar/sample strings shown in the mockup (e.g., `Build v1.4.2-stable`, `Clinical Study 2024`) are purely illustrative; in implementation, version metadata is sourced dynamically from `build_info.json` and only user-created or bundled synthetic sample studies appear.*

- **Target Users:** First-time installers across all disciplines + returning researchers resuming work.
- **Design Rationale:** Eliminates the disorienting empty workspace of Stage 37 while respecting returning power users. In one calm, uncluttered screen:
  1. **Explicit Mode Selector on Entry:** Lets new users start in **Guided**, **Standard**, or **Expert** immediately with a plain-language one-line explanation and an explicit reassurance that modes can be switched anytime with zero data loss.
  2. **Multidisciplinary Research Profiles:** Offers lightweight profile presets (*Academic / Psychology*, *Social Sciences*, *Marketing / Consumer*, *SEO & Web Analytics*, *General Applied Statistics*) that tune vocabulary, starter templates, and report defaults without locking out any statistical method.
  3. **Fast Action Triggers:** One-click *New Study Project*, *Open `.sra` Project*, *Import Dataset (CSV/Excel/SAV/Parquet)*, or *Explore Synthetic Sample Study*.
  4. **Explicit Privacy & Offline Assurance:** Restrained status stamp confirming local-only offline execution with zero telemetry and optional AI off by default.

---

### 3.2 Workflow 2 — Guided Statistical Analysis *(Psychology — Mediation Model 4)*

![Illustrative Mockup — Workflow 2: Guided Statistical Analysis (Mediation Model 4)](./assets/wf02_guided_analysis.jpg)

> *Illustrative Design Mockup (`wf02_guided_analysis.jpg`). Synthetic psychology dataset (`N = 180`), Mediation Model 4 (`LON_SUM → COPE_AVOID → WELL_SUM`).*

- **Target Users:** Bachelor's/master's thesis students, first-time researchers, non-statisticians.
- **Key Interaction Improvements Over Stage 37:**
  1. **5-Step Guided Vertical Rail:** Breaks mediation setup into digestible checkpoints (*1. Choose Method → 2. Assign Roles → 3. Confirm Assumptions → 4. Run & Inspect → 5. Interpret & Report*) without creating modal wizard dead-ends.
  2. **Explicit Mandatory Confirmations:** Surfaces dataset measurement-level confirmation and cross-sectional design disclosure right inline before estimation rather than burying them in tiny warning banners.
  3. **Collapsible *"Why This Choice?"* Drawer:** Explains *why* nonparametric percentile bootstrapping (`B = 5,000`) is used instead of the outdated Sobel test, with academic citations (Hayes, 2022) and zero patronizing chatbot fluff.
  4. **One-Click Escalation:** Clicking `Standard` or `Expert` in the top-right toggle immediately reveals the full workspace or equation/syntax studio for this exact `LON_SUM → COPE_AVOID → WELL_SUM` model.

---

### 3.3 Workflow 3 — Standard Analysis Workspace *(Psychology — Same Mediation Model 4)*

![Illustrative Mockup — Workflow 3: Standard Analysis Workspace (Mediation Model 4)](./assets/wf03_standard_workspace.jpg)

> *Illustrative Design Mockup (`wf03_standard_workspace.jpg`). Exact same Mediation Model 4 (`LON_SUM → COPE_AVOID → WELL_SUM`) opened after switching from Guided to Standard mode with zero state loss.*

- **Target Users:** Regular academic researchers, applied analysts, psychologists, business/marketing analysts.
- **Key Interaction Improvements Over Stage 37:**
  1. **Persistent Study Outline (Left):** Keeps the researcher oriented across `H1–H3`, registered scales, and past runs without leaving the analysis screen.
  2. **Direct Role Specification (Center):** Cleanly maps `X`, `M`, `Y`, and covariates with live model configuration summary (`B = 5,000`, `95% Boot CI`, `HC3` toggle) and zero scroll-wall clutter.
  3. **Live Tabbed APA Output (Right):** Separates *Summary & Path Diagram*, *APA Tables*, *Assumptions & Diagnostics*, and *Report Draft* into crisp tabs — solving Stage 37's long vertically stacked result cards and giving instant 1-click *Insert into Report* / *Copy APA Table* actions.
  4. **Lossless Continuity:** All confirmation states, hypothesis link (`H2`), and computed bootstrap estimates carried over instantaneously from Guided mode.

---

### 3.4 Workflow 4 — Expert Split-Pane Studio *(Psychology — Same Mediation Model 4)*

![Illustrative Mockup — Workflow 4: Expert Split-Pane Studio (Mediation Model 4)](./assets/wf04_expert_studio.jpg)

> *Illustrative Design Mockup (`wf04_expert_studio.jpg`). Exact same Mediation Model 4 (`LON_SUM → COPE_AVOID → WELL_SUM`) opened in Expert mode. Note: illustrative titlebar labels in the artwork (`v4.2.1`, `.sai` extension) are visual placeholders only; per [`sai_brand_identity_and_migration.md`](./sai_brand_identity_and_migration.md), SAI preserves `.sra` backward compatibility and populates build versions exclusively from `build_info.json`.*

- **Target Users:** Quantitative researchers, statisticians, power users migrating from SPSS, jamovi, JASP, or RStudio.
- **Key Interaction Improvements Over Stage 37:**
  1. **Keyboard-First Command Palette (`Ctrl+K`):** Enables instantaneous method launching, variable assignment, and mode toggling without mouse hunting.
  2. **High-Density Resizable 3-Pane Studio:** Pairs a searchable **Variable & Role Dock** (left) with a **Model Equation & Estimator Inspector** (center) and a **Split Visual Path + Tabular Results + Syntax/Provenance Output Pane** (right).
  3. **Full Transparency & Reproducibility:** Exposes structural equations (`M ~ X`, `Y ~ X + M`), exact diagnostics (VIF, Breusch–Pagan, Shapiro–Wilk, Cook's *D*), RNG seed, and copyable equivalent R (`lavaan`) / `sai_core` specification syntax.
  4. **Same Safeguards Preserved:** Non-causal cross-sectional wording notice and SHA-256 dataset/run provenance remain explicitly visible even in dense studio mode.

---

### 3.5 Workflow 5 — Data & Variable Management *(SEO & Digital Analytics — 120,000 × 24 Parquet)*

![Illustrative Mockup — Workflow 5: Data and Variable Management (SEO & Digital Analytics)](./assets/wf05_data_variable_management.jpg)

> *Illustrative Design Mockup (`wf05_data_variable_management.jpg`). Synthetic SEO migration dataset (`seo_migration_120k.parquet`, `120,000 × 24`) demonstrating tabbed sub-navigation, bulk confirmation, and unclipped variable dictionary.*

- **Target Users:** SEO analysts, digital/product analysts, survey researchers with wide or large datasets (`50–300+` columns, `100k+` rows).
- **Directly Solves Verified Stage 37 Pain Points:**
  1. **Tabbed Sub-Navigation (Eliminates Scroll Wall):** Splits Stage 37's monolithic Data page into crisp sub-tabs: `Variables & Levels | Scales | Data Grid | Transform | Export`.
  2. **Sticky Top Bulk Confirmation Bar:** Replaces clicking 98–300 individual dropdowns with a single top amber confirmation bar (`"18 of 24 measurement levels auto-inferred"` → `[ Accept Reviewed (18) ]` + `[ Filter Unconfirmed (6) ]`), cutting wide-dataset prep time by >85% while still requiring explicit researcher review.
  3. **Unclipped 7-Column Paginated Variable Dictionary:** Solves both the `DataTable` column-header clipping observed on Stage 37 and Flet's `595–1,586 ms` re-render stall by paginating/virtualizing rows with instant search (`"Search 24 variables..."`) and filter chips (`All | Numeric | Categorical | Missing >5%`).
  4. **Inline Value Labels & Missing-Code Inspector:** Selecting any variable (e.g., `intent_segment`) opens its measurement level toggle, value labels (`1=Informational`, `2=Commercial`, `3=Transactional`, `4=Navigational`), and missing codes (`-99, N/A`) immediately beside the table — eliminating SPSS's modal popup fatigue.

---

### 3.6 Workflow 6 — Questionnaire & Scale Register *(Marketing & Consumer Research — N = 412)*

![Illustrative Mockup — Workflow 6: Questionnaire and Scale Register (Marketing Research)](./assets/wf06_questionnaire_scales_register.jpg)

> *Illustrative Design Mockup (`wf06_questionnaire_scales_register.jpg`). Synthetic Marketing & Consumer Research study (`N = 412`) demonstrating questionnaire-import bridge, compact reverse-key grid, and batch reliability summary.*

- **Target Users:** Marketing researchers, psychologists, HR/organisational researchers, thesis students working with Likert instruments.
- **Directly Solves Verified Stage 37 Pain Points (including Issue #80 Scales Register UX):**
  1. **Unconfirmed Questionnaire-Import Bridge:** When a questionnaire is imported from Word/PDF (`brand_survey_v3.docx`), detected scale groupings appear as *provisional* entries requiring explicit researcher confirmation of reverse-keyed items and bounds before scoring — uniting Stage 37's disconnected Questionnaire and Data/Scales tabs.
  2. **Multi-Column Reverse-Key Chip Grid:** Replaces Stage 37's tall single-column checkbox stack with a compact 3-column interactive chip grid where reverse-keyed items (`BT_03 (R)`, `BT_06 (R)`) stand out visually via both text `(R) [Reverse]` and amber border encoding (never color alone).
  3. **Explicit Scoring & Missing-Threshold Controls:** Keeps `Mean vs. Sum`, `Min Answered Items (5 of 7 · 71%)`, and `Scale Bounds (1 to 7)` visible side-by-side right above `[ Register & Score Scale ]`.
  4. **Batch Reliability Register (`α` & `ω`) + Item-Total Alert:** Computes Cronbach's `α`, McDonald's `ω`, and minimum corrected item-total correlation (`r_it`) across all study scales simultaneously, flagging weak items (`SC_04: r_it = 0.24, α if dropped = 0.78`) while explicitly requiring manual researcher confirmation before dropping any item.

---

### 3.7 Workflow 7 — Hypothesis-Linked Research Workflows *(Sociology & Social Sciences — N = 1,240)*

![Illustrative Mockup — Workflow 7: Hypothesis-Linked Research Workflows (Sociology)](./assets/wf07_hypothesis_research_workflow.png)

> *Illustrative Design Mockup (`wf07_hypothesis_research_workflow.png`). Synthetic Sociology study (`N = 1,240`) illustrating end-to-end visual traceability, 1-click question-kind chips, and immutable protocol standing.*

- **Target Users:** Sociologists, academic researchers, preregistered study authors, thesis students.
- **Key Workflow Innovations:**
  1. **Live Visual Hypothesis-to-Report Traceability Strip:** Displays the complete chain for the active hypothesis at a glance: `H1 (Preregistered) → Confirmed Variables (GINI_REG, CIVIC_TR, EDU_YRS) → Run #04 (OLS + HC3, β = −0.28, p < .001) → Report §3.2 Linked & Synced ✓`. Clicking any node jumps directly to that artifact.
  2. **1-Click Question-Kind Chips (No Modal Churn):** Replaces Stage 37's awkward modal dropdown editing with instant inline chips (`Association | Group Difference | Prediction | Mediation | Moderation | Survey Weighted`) to filter or add hypotheses cleanly.
  3. **Confirmatory vs. Post-Hoc Visual Standing:** Confirmatory hypotheses (`H1`, `H2`) display preregistered badges and unbiased result pills (*Supported* / *Not Supported*), while hypotheses added after viewing data (`H3`) carry a permanent amber `Exploratory · Post-Hoc Flagged` badge propagated into tables and DOCX exports.
  4. **Append-Only Standing & Deviation Log:** Timestamps every plan lock (`SHA-256`), assumption-triggered adjustment (e.g., switching to `HC3` after Breusch–Pagan `p = .008`), and post-hoc addition as an immutable scientific record.

---

### 3.8 Workflow 8 — Visual Mediation & Moderation Model Specification *(Org Psychology / HR — N = 318)*

![Illustrative Mockup — Workflow 8: Visual Mediation and Moderation Specification (PROCESS Model 7 vs 14)](./assets/wf08_visual_mediation_moderation.png)

> *Illustrative Design Mockup (`wf08_visual_mediation_moderation.png`). Synthetic Organisational Psychology / HR study (`N = 318`) illustrating visual PROCESS Model 7 (a-path moderation) vs. Model 14 (b-path moderation), simple slopes, Johnson–Neyman probing, and wording guardrails.*

- **Target Users:** Psychologists, HR/organisational researchers, marketing/consumer researchers running Hayes PROCESS models (`1`, `4`, `7`, `14`).
- **Directly Solves High-Risk Statistical Specification Errors:**
  1. **Explicit Model 7 vs. Model 14 Disambiguation:** Users frequently confuse first-stage moderated mediation (**Model 7**: `W` moderates the `a-path X → M`) with second-stage moderated mediation (**Model 14**: `W` moderates the `b-path M → Y`). SAI visually locks the moderator arrow directly onto the active path and displays a side-by-side schematic badge right inside the canvas.
  2. **Role-Filtered Variable Slots:** Automatically hides non-eligible nominal text IDs from continuous path slots while letting users assign `X`, `M`, `W`, `Y`, and covariates via click or keyboard shortcuts.
  3. **Live Visual Path Builder & Bootstrap IMM:** Shows estimated path coefficients (`a₁`, `a₃`, `b`, `c'`) directly on the conceptual diagram alongside the **Index of Moderated Mediation (`IMM = −0.082, 95% Boot CI [−0.147, −0.029]`)**, resampling seed, centering, and HC3 settings.
  4. **Simple Slopes, Johnson–Neyman Region & Mandatory Wording Guardrail:** Plots conditional slopes at `−1 SD / Mean / +1 SD` with the shaded Johnson–Neyman significance region (`W < 5.42`, `74.2%` of sample) right above the mandatory cross-sectional non-causal & suppression check guardrail.

---

### 3.9 Workflow 9 — Researcher & Supervisor Review Mode *(Academic / General Applied Statistics — `.sra` Audit)*

![Illustrative Mockup — Workflow 9: Academic Supervisor Read-Only Review Mode](./assets/wf09_researcher_supervisor_review.png)

> *Illustrative Design Mockup (`wf09_researcher_supervisor_review.png`). Synthetic Master's thesis audit (`student_thesis_v4.sra`, `N = 180`) showing Read-Only Supervisor Review Mode, single-screen Study Integrity Matrix, and append-only review comments.*

- **Target Users:** Academic thesis supervisors, peer reviewers, principal investigators, QA leads in applied research teams.
- **High-Differentiation Workflow (Unmatched in SPSS, jamovi, or JASP):**
  1. **Cryptographically Locked Read-Only Banner:** Opening a student's `.sra` archive in **Supervisor Review Mode** opens the project read-only, so nothing in it can be changed by the review (a `SHA-256` shows whether the project still matches the reviewed version; it is not a tamper-proof guarantee — D5), with an explicit confirmation prompt required to enter edit mode.
  2. **Single-Screen Study Integrity Matrix (`H1–H4`):** Compresses a 30-minute audit of scattered outputs into one scannable matrix showing Hypothesis, Standing (`Confirmatory` vs. `Post-Hoc`), Linked Run, Assumption Flags (immediately spotlighting `H3 / Run #08: Levene p = .012 — Welch not run!`), Deviations, Report Sync Status, and Audit Status — plus an inline assumption inspection strip for the selected row.
  3. **4-Tile Scientific Integrity Summary:** Instantly verifies *Dataset Provenance*, *Scale Reverse-Scoring*, *Unresolved Audit Flags*, and *AI Text Provenance* (explicitly marking any AI-assisted draft paragraph and its numeric verification status).
  4. **Separate Append-Only Supervisor Comment Layer:** Writes timestamped review comments anchored directly to `@H3 / Run #08` or `@H2 / §3.2` into a separate non-destructive layer (corrected by D5: a detached `<project>.sra-review.json` sidecar next to the project; the student's `.sra` stays byte-for-byte unchanged), with 1-click *Export Review Memo (`.docx`)*.

---

### 3.10 Workflow 10 — Browser-Based SAI Web *(SEO / General Applied Statistics — 1366×768 Adaptive 2-Pane)*

![Illustrative Mockup — Workflow 10: Browser-Based SAI Web (Interrupted Time Series, 1366×768)](./assets/wf10_sai_web_workspace.png)

> *Illustrative Design Mockup (`wf10_sai_web_workspace.png`). Synthetic SEO Core Web Vitals release dataset (`gsc_daily_180d.parquet`) running in browser-based SAI Web at `1366×768` with Adaptive Two-Pane layout.*

- **Target Users:** University computer-lab students (no local admin install rights), Chromebook/macOS users, SEO & digital analytics teams evaluating quasi-experimental releases.
- **Desktop–Web Consistency & Honest Execution Boundaries:**
  1. **Explicit Execution & Privacy Boundary Pill:** Never blurs the line between local and cloud processing. Displays an unambiguous pill identifying exactly where computation happens: `Computed in this browser · data stays on this device` (client-side Pyodide/WebAssembly) **or** `Computed on <host> · your data is sent to this server` (institutional self-hosted `sai_core` backend). A server is never described as local or "no uploads" (D4).
  2. **100% Design Token & Mode Parity:** Uses the exact same Precision Instrument colors, typography, `[ Guided | Standard | Expert ]` switcher, and keyboard shortcuts as Desktop SAI — zero retraining needed when switching between lab browsers and personal desktops.
  3. **Adaptive Two-Pane Fallback (`1366×768`):** Automatically collapses the left navigation rail to a crisp `50px` icon-only strip (`Ctrl+B` expandable) and pairs a clean `386px` Specification Pane with a wide Results & Counterfactual Diagnostics Pane (`Interrupted Time Series` with Newey–West HAC lag 7, Ljung–Box check, and quasi-experimental guardrail).
  4. **Seamless `.sra` Desktop Interoperability:** Exports and opens the exact same Schema 6 `.sra` project bundle generated by Desktop SAI, preserving all runs, provenance hashes, and protocol history.

---

### 3.11 Visual Ground Truth: Actual Stage 37 Product vs. Illustrative SAI Mockups

To maintain strict transparency between current implementation reality and proposed design direction, the image below is an **actual live screenshot** captured from the Stage 37 integration build (`fb00e61`) running in Flet 1.1.2 web preview during our baseline audit:

![Actual Stage 37 Live Product Screenshot — Help & Privacy View (commit fb00e61)](./assets/actual_stage37_help_live.png)

> **Actual Product Screenshot (`actual_stage37_help_live.png`, commit `fb00e61`):** Shows the existing Stage 37 Flet 1.1.2 shell (`Statistical Research Assistant` branding, blue `#2563EB`-family accents, `Local only` badge, `EN/LV` toggle, and `"Searched on this computer: 0 passages."` footer). Compare this baseline against the illustrative **Precision Instrument** SAI mockups (`wf01`–`wf10`) above, which adopt `#163A5F` Prussian Navy, sharper `4px` geometry, the `[ Guided | Standard | Expert ]` presentation switcher, tabbed sub-views, visual traceability, and adaptive multi-pane density.

---

## 4. Desktop & Web Design System Consistency

### 4.1 Single-Source Token Architecture (`sai_tokens.json`)

To keep the **existing Flet 1.1.2 desktop interface**, a **conditional future Tauri 2 + TypeScript desktop interface**, and **browser-based SAI Web** visually indistinguishable and cheap to maintain, all visual primitives live in one canonical JSON token source (`design/sai_tokens.json`) compiled into two targets:
- **Python / Flet target:** `workspace_tokens.py` (typed dataclasses + theme palette dicts).
- **CSS / Web / Tauri target:** `sai-tokens.css` (CSS custom properties `--sai-*` consumed identically by Tauri WebView2 and SAI Web).

| Token Key | Light Mode Value | Dark Mode Value | WCAG Contrast vs. Surface | Semantic Role |
|---|---|---|---|---|
| `color.bg.canvas` | `#F6F7F9` | `#14181F` | — | Application shell backdrop |
| `color.bg.surface` | `#FFFFFF` | `#1B2029` | — | Cards, panels, tables, inspectors |
| `color.bg.surface_alt` | `#EEF1F5` | `#222934` | — | Titlebar, subtle headers, metadata pills |
| `color.border.subtle` | `#D0D7E2` | `#2F3847` | — | 1px panel/table hairlines |
| `color.border.strong` | `#737E8F` | `#8A96A8` | `4.11:1` (Light) | Input borders, active splitters (WCAG 1.4.11 ≥ 3:1) |
| `color.text.primary` | `#14181F` | `#EAEEF4` | `17.79:1` / `14.03:1` | Headings, table data, body copy |
| `color.text.secondary` | `#3D4756` | `#B8C2D1` | `9.40:1` / `9.12:1` | Labels, column headers, secondary metadata |
| `color.text.muted` | `#596577` | `#919EB0` | `5.91:1` / `5.84:1` | Timestamps, helper captions (still AA ≥ 4.5:1) |
| `color.brand.primary` | `#163A5F` | `#84B2E6` | `11.64:1` / `7.39:1` | Active nav, primary CTA, focus ring, selected mode |
| `color.status.success` | `#1D6F5C` | `#63C7AE` | `6.03:1` / `8.02:1` | Confirmed levels, registered scales, read-only supervisor lock |
| `color.status.warning` | `#8C5200` | `#E8B654` | `6.32:1` / `8.75:1` | Unconfirmed items, post-hoc flags, wording guardrails |
| `color.status.danger` | `#B42318` | `#F29489` | `6.57:1` / `7.29:1` | Violated assumptions (e.g., Levene `p < .05`), missing-data blockers |
| `radius.control` / `radius.panel` | `4px` / `6px` | `4px` / `6px` | — | Precision Instrument restrained geometry (no pill-heavy consumer bloat) |
| `font.sans` | `Segoe UI, Inter, Liberation Sans, sans-serif` | Same | — | Native Windows clarity + cross-platform fallback |
| `font.mono` | `Cascadia Mono, JetBrains Mono, Liberation Mono, monospace` | Same | — | Variable names, SHA-256 hashes, syntax, `tnum` statistics |

---

### 4.2 Cross-Runtime Parity & Intentional Adaptation Matrix

| Capability | Existing Flet 1.1.2 Desktop | Future Tauri 2 + TypeScript Desktop *(Gate 1 Conditional)* | Browser-Based SAI Web |
|---|---|---|---|
| **Visual Tokens & Themes** | 100% shared (`sai_tokens.json` → `workspace_tokens.py`) | 100% shared (`sai-tokens.css`) | 100% shared (`sai-tokens.css`) |
| **Guided / Standard / Expert Switcher** | Identical header control & `Alt+1/2/3` shortcuts | Identical header control & `Alt+1/2/3` shortcuts | Identical header control & `Alt+1/2/3` shortcuts |
| **Statistical Engine & `.sra` Schema** | Local `sai_core` Python process | Local bundled `sai_core` Python sidecar | Pyodide (small datasets) or institutional self-hosted `sai_core` API |
| **Wide Data Grid (`98–300+` cols)** | Paginated `DataTable` (`50 rows/page`) + search/filter (mitigates Flet diff lag) | True virtualized DOM grid (`TanStack Table`, 60 fps) | True virtualized DOM grid (`TanStack Table`, 60 fps) |
| **Resizable Split Panes** | Constrained drag handle + explicit keyboard/preset widths (`35/65`, `50/50`) | Native smooth CSS/JS drag splitter + keyboard arrow resize | Native smooth CSS/JS drag splitter + keyboard arrow resize |
| **Execution / Privacy Indicator** | `Local Only · Offline` (muted teal) | `Local Only · Offline` (muted teal) | Explicit boundary pill: `Local Browser (Pyodide)` OR `Self-Hosted (<host>)` |
| **File I/O & Large Datasets** | Native OS file dialogs; Parquet/DuckDB pack up to millions of rows | Native OS file dialogs; Parquet/DuckDB pack up to millions of rows | Browser file picker + `.sra` download; explicit row/RAM ceiling disclosure in Pyodide mode |

---

### 4.3 Responsive Layout Specifications (`1366×768`, `1440×900`, `1920×1080` & Windows DPI)

Academic laptops in Latvia and across Europe overwhelmingly run either `1366×768` at 100% scaling or `1920×1080` at **125% (`1536×864` logical)** or **150% (`1280×720` logical)** Windows DPI scaling. SAI's layout system is engineered strictly around **logical CSS/DIP breakpoints**, ensuring zero horizontal clipping and an automatic **Adaptive Two-Pane Fallback** whenever logical width drops below `1360px` (or in tight `1366×768` windows):

| Breakpoint & Representative Viewport | Effective Logical Canvas | Left Navigation Rail | Guided Layout | Standard Layout | Expert Layout | Table & Panel Behavior |
|---|---|---|---|---|---|---|
| **Compact / Laptop (`1280×720` to `1366×768`)** *(Covers `1366×768 @ 100%` and `1920×1080 @ 150% DPI`)* | `1280–1366 × 720–768` | Auto-collapsed `50–56px` icon-only rail (`Ctrl+B` overlays full `196px` rail) | **2-Pane Adaptive:** `220px` Step Rail + main workspace; *"Why This Choice?"* becomes slide-over drawer (`Alt+H`) | **Adaptive Two-Pane Fallback:** `360–400px` Config/Inspector + fluid Results (`~850px`); Study Outline collapses to top dropdown/drawer (`Alt+O`) | **Adaptive Two-Pane Fallback:** `380px` Specification/Equations + fluid Tabbed Output (`Path | Tables | Diagnostics | Syntax`); Variable Dock toggles via `Alt+V` | Compact density (`30px` rows); horizontal scroll isolated strictly inside table container (never whole window) |
| **Standard Desktop (`1440×900` to `1600×900`)** *(Covers `1440×900 @ 100%` and `1920×1080 @ 125% DPI`)* | `1440–1536 × 864–900` | Slim `64–68px` icon+label rail (`Ctrl+B` toggles `196px` full rail) | **2-Pane + Collapsible Help:** `230px` Step Rail + `760px` active step + `340px` collapsible *"Why This Choice?"* drawer | **Balanced 3-Column or 2-Pane Split:** `230px` Study Outline + `460px` Config + `650px` Tabbed Output (or 2-pane `45/55` on Data/Scales) | **Full 3-Pane Resizable Studio:** `240px` Variable Dock + `420px` Model/Equations + `680px` Tabbed Output/Syntax | Balanced density (`34px` rows); 7-column Variable Dictionary renders completely unclipped |
| **Widescreen Workstation (`1920×1080+`)** *(Covers `1920×1080 @ 100%` and `2560×1440 @ 125–150%`)* | `1920+ × 1080+` | Full `188px` labeled sidebar (collapsible to `56px` via `Ctrl+B`) | Centered comfortable content container (`max-width: 1120px`) + persistent `360px` *"Why This Choice?"* drawer (prevents unreadable ultra-wide lines!) | **3-Pane Workspace:** `260px` Study Outline + `520px` Config + `920px` Live Output (side-by-side plot + APA table) | **Full 3-Pane Studio + Split Right Output:** `260px` Variable Dock + `460px` Equations/Estimator + `980px` split **Path/Plot + APA Table / Syntax** side-by-side | All columns unclipped; simultaneous visual diagram + full APA parameter table + diagnostics without tab switching |

> **Adaptive Two-Pane Fallback Rule:**  
> Whenever `viewport_width < 1360px` (or when the user manually collapses a dock via `Ctrl+B` / `Alt+V` / `Alt+O`), SAI **never** squeezes three columns below their readable minimums (`<220px` dock, `<340px` config, `<480px` results). Instead, it automatically transitions to the **Adaptive Two-Pane Layout** (`Primary Config | Primary Output`), promoting the third panel into a focus-trapped slide-over drawer with a visible header toggle chip and keyboard shortcut.

---

### 4.4 Desktop Keyboard Navigation, Resizable Panels, Accessibility & Readable Tables

#### A. Unified Keyboard Navigation Map (Windows Desktop & SAI Web)

| Shortcut | Action | Scope / Availability |
|---|---|---|
| `Ctrl+K` | Open Command Palette (search methods, variables, scales, hypotheses, recent runs) | All modes (prominent bar in Expert; accessible everywhere) |
| `Alt+1` / `Alt+2` / `Alt+3` | Switch presentation level: **Guided** / **Standard** / **Expert** (lossless) | Global |
| `Ctrl+1` … `Ctrl+7` | Navigate primary rail: Home, Plan, Data, Scales, Analyses, Report, History | Global |
| `F6` / `Shift+F6` | Cycle keyboard focus cleanly across major workspace panes (Rail → Outline/Dock → Config → Output) | Global (native Windows desktop convention) |
| `Ctrl+B` | Collapse / expand left navigation rail | Global |
| `Alt+O` / `Alt+V` / `Alt+H` | Toggle Study Outline / Variable Dock / *"Why This Choice?"* Drawer | Context-aware |
| `Ctrl+Enter` | Execute or re-run active analysis specification | Analyses & Scales |
| `Ctrl+Shift+C` | Open/trigger Bulk Confirm for reviewed variable measurement levels | Data → Variables |
| `Ctrl+Shift+L` | Toggle Light / Dark Precision Instrument theme | Global |
| `F1` | Open Help, Privacy & About SAI dialog | Global |
| `Esc` | Close active popover, command palette, or slide-over drawer **without discarding form edits** | Global |

#### B. Resizable & Collapsible Panel Contract

- **Minimum & Maximum Constraints:** Every resizable divider enforces legible bounds (`Dock: 200–320px`, `Config: 320–560px`, `Output: ≥460px`) so dragging can never collapse text into illegibility.
- **Keyboard-Accessible Splitters:** Every panel splitter is focusable (`role="separator"`, `tabindex="0"`, `aria-valuenow`), resizable in `24px` increments with `Left`/`Right` arrows, reset to default ratio with `Home`, and collapsible/expandable with `Enter`.
- **Per-Mode Layout Memory:** Custom pane ratios persist per presentation level (`Standard` and `Expert` store independent splitter widths in local UI preferences).

#### C. Accessible Controls & Readable Statistical Tables (WCAG 2.1 AA / EN 301 549)

- **Focus Visibility:** `2px solid #163A5F` (Light) / `#84B2E6` (Dark) outer focus ring with `2px` offset on every interactive button, chip, tab, table row, and splitter.
- **Non-Color Status Encoding:** Every semantic badge combines color + explicit text + distinct symbol/border (e.g., `BT_03 (R) [Reverse]`, `Confirmed ✓`, `Levene p = .012 · Action Req.`, `Post-Hoc · Exploratory`).
- **Accurate Disabled Semantics:** Disabled actions (e.g., *Run Confirmatory Model* while required role slots are empty) MUST expose true disabled state to Windows UI Automation / ARIA (`aria-disabled="true"` + visible inline explanation of what is required) — directly tied to **Architecture Go/No-Go Gate 1** in [`architecture_and_multidisciplinary_strategy.md`](./architecture_and_multidisciplinary_strategy.md).
- **Readable Statistical Tables:**
  - All numeric columns use **tabular lining numerals** (`font-variant-numeric: tabular-nums`) and **right-aligned** decimals so `p`-values, `β` estimates, and `95% CI` brackets align vertically down every column.
  - Column headers stay sticky during vertical scroll and never clip on standard `1440×900` screens; long variable labels truncate cleanly with a hover/focus tooltip showing the full text.
  - Every APA result table supports single-click **Copy as Rich Table (Word/Docs)**, **Copy as TSV**, and **Insert into Study Report**.

---

## 5. Usability Validation Plan & Measurable Acceptance Criteria

> **Important Epistemic Disclosure (Pre-Validation Status):**  
> **None of the UX improvements specified in this document have been empirically validated with real users yet.** All quantitative targets below are **pre-implementation acceptance criteria** designed to govern Stage 38+ prototyping, moderated usability testing, and release gating — they must NOT be cited as achieved outcomes until tested with real participants.

### 5.1 Measurable Usability Acceptance Criteria

| Evaluation Dimension | Target Cohort | Metric & Measurement Method | Unvalidated Target Acceptance Criterion | Baseline Reference (Stage 37 Observed) |
|---|---|---|---|---|
| **1. Task Completion Rate** | Novice (*n* ≥ 8 students/non-statisticians in Guided) & Professional (*n* ≥ 8 researchers/analysts in Standard/Expert) | Unassisted completion rate across 6 core synthetic tasks (import + confirm levels, reverse-score scale, link H1, run mediation/OLS, interpret & export DOCX, supervisor review) | **≥ 90% unassisted completion** for Guided novice tasks; **≥ 95%** for Standard/Expert professional tasks; **0% critical task abandonment** | Stage 37 live audit revealed high abandonment risk on Data scroll-wall & unlinked Questionnaire/Scales flow |
| **2. Action Count & Efficiency** | Both cohorts | Measured clicks/keystrokes & wall-clock time-on-task on identical synthetic benchmarks | **≤ 4 actions** to bulk-confirm 98 variable levels; **≤ 12 actions** to define & score a 7-item scale with 2 reverse items; **≤ 6 actions** to specify & run Model 4 mediation; **≥ 50% time reduction** vs. Stage 37 on 98-column setup | Stage 37 required ~98 individual row interactions for full level confirmation and tall single-column scrolling for scales |
| **3. User Error Rate & Recovery** | Both cohorts | Frequency of methodological specification errors (wrong role slot, missed reverse-key, Model 7 vs. Model 14 swap, accidental edit during review) + recovery time | **< 5% specification error rate** on Model 7 vs. Model 14 path assignment; **0% accidental mutation** of student data in Supervisor Review Mode; **100% graceful error recovery** without losing entered parameters | Model 7 vs. Model 14 text-only selectors and lack of read-only supervisor mode create high error risk |
| **4. Discoverability (Zero Hints)** | Both cohorts | First-click accuracy & unprompted discovery rate on key capabilities | **≥ 85% unprompted discovery** of (a) `[ Guided \| Standard \| Expert ]` switcher, (b) Bulk Confirmation bar, (c) Hypothesis-to-Run link, and (d) APA/DOCX export within 30 seconds | Stage 37 hid Scales below 98 rows on Data and separated Questionnaire import from scale registration |
| **5. Cognitive Load** | Both cohorts | Post-task **Single Ease Question (SEQ, 1–7)**, post-session **NASA-TLX (0–100)**, and **System Usability Scale (SUS, 0–100)** | Mean **SEQ ≥ 5.5 / 7.0** across core tasks; **NASA-TLX ≤ 35 / 100** for Guided novices and **≤ 30 / 100** for Expert users; overall **SUS ≥ 78** | Not yet measured on Stage 37 (proposed baseline testing should benchmark Stage 37 vs. Stage 38 prototype) |
| **6. Lossless Mode Switching** | Automated E2E + Human Test | Programmatic round-trip test (`Guided → Standard → Expert → Guided`) + human observation mid-analysis | **100% state parity** (0 lost variable roles, 0 reset advanced options like HC3/seed/covariates, 0 unintended recomputations, 0 dropped protocol entries); **< 150 ms** visual switch latency | N/A (new Stage 38 architecture; replaces destructive Workspace ↔ Classic switching) |
| **7. Accessibility & Responsive Integrity** | Accessibility QA + Keyboard-only + Windows DPI | Full keyboard-only run (`Tab`, `F6`, `Ctrl+K`, `Alt+1/2/3`, `Ctrl+Enter`), Windows Narrator + NVDA audit, and layout checks at `1366×768`, `1440×900`, `1920×1080` + 150% DPI | **100% keyboard-only completion** of all 10 workflows; **0 WCAG 2.1 AA contrast failures**; **0 clipped headers or unscrollable overflow** at `1366×768`; Narrator accurately announces disabled controls & table headers (**triggers Architecture Gate 1 if Flet fails**) | Stage 37 Flet/Flutter Windows UIA reported disabled controls as enabled and clipped `DataTable` headers |
| **8. Preservation of Scientific Safeguards** | Automated + Adversarial UX Testing | Attempt to bypass measurement confirmation, reverse-score bounds, post-hoc standing, assumption alerts, non-causal wording, and AI numeric check across all 3 modes | **0 silent bypasses** in Guided, Standard, Expert, or SAI Web; **100% parity** of numerical results (`≤ 1e-12` tolerance) and provenance hashes across modes and desktop/web | Stage 37 core engine preserves strong safeguards; regression suite must enforce zero weakening during UX redesign |

### 5.2 Recommended Pre-Implementation Empirical Test Protocol

Before writing production UI code for Stage 38+, conduct a lightweight **two-wave moderated usability study** using interactive HTML/Figma prototypes (or a vertical-slice Flet/Web prototype) strictly with synthetic datasets:
- **Wave 1 (Formative, *n* = 6–8: 4 thesis students/non-statisticians + 4 researchers/analysts):** Test Workflows 1–6 and 8 across Guided ↔ Standard ↔ Expert switching on `1366×768` and `1920×1080` screens. Capture think-aloud friction, SEQ scores, and first-click heatmaps.
- **Wave 2 (Summative Gate, *n* = 16+: 8 novices + 6 researchers + 2 academic supervisors):** Execute all 8 acceptance-criteria checks above, including a dedicated Windows Narrator / NVDA accessibility run to feed directly into **Architecture Go/No-Go Gate 1** (`Stay on Optimised Flet` vs. `Trigger Tauri 2 + TypeScript UI`).

---

## 6. Consolidated Unresolved Design & Product Owner Decisions

The following decisions are intentionally left open for explicit product owner confirmation before Stage 38+ implementation begins. (Items `Q1`–`Q11` carry forward from the preserved audits; `Q12`–`Q15` are newly surfaced by this Adaptive UX & SAI Web refinement.)

| ID | Decision Area | Key Options & Trade-Offs | Recommended Default Pending Approval |
|---|---|---|---|
| **Q1–Q7** | *Inherited from Audit §§1–7* | Stage 37 PR #79 merge vs. hotfix sequencing; Classic UI deprecation timeline; MIT vs. dual licensing (`LICENSE` file reconciliation); `apefo.ltd` legal entity & copyright notice; trademark clearance for *SAI*; `.sra` vs. `.saiproj` extension strategy; Russian locale scope. | See [`independent_product_ux_audit.md`](./independent_product_ux_audit.md) §10 and [`sai_brand_identity_and_migration.md`](./sai_brand_identity_and_migration.md) §6. Current status: [`IMPLEMENTATION_DECISIONS.md`](./IMPLEMENTATION_DECISIONS.md) D3 (Q3 licence resolved: MIT; Q6 keep `.sra`). |
| **Q8–Q11** | *Inherited from Audit §§8–9* | DuckDB (~15 MiB) vs. Polars (~51 MiB) as optional Large-Data Pack; OCR (`50.3 MiB`) bundled vs. optional pack; Gate 1 timeline for Windows Narrator accessibility testing; priority order of multidisciplinary Wave 1 packs (Marketing/SEO/General Stats). | See [`architecture_and_multidisciplinary_strategy.md`](./architecture_and_multidisciplinary_strategy.md) §9.6. |
| **Q12** | **Default Presentation Level on First Launch** | Should SAI launch directly into **Standard** with a prominent Guided option, or ask new users to choose between **Guided / Standard / Expert** on the Workflow 1 welcome screen? | Ask cleanly on first launch (Workflow 1) with **Standard** pre-highlighted and **Guided** clearly offered for first-time researchers; never show the prompt again once chosen. |
| **Q13** | **SAI Web Execution Architecture** | Should initial **SAI Web** target **zero-server browser-local Pyodide (WebAssembly)** (strongest privacy, ~50k-row practical ceiling, slower cold browser load) or **institutional self-hosted Docker (`sai_core` + web frontend)** (handles large datasets, requires university/team hosting)? | Start with **self-hosted institutional/local container** sharing 100% exact `sai_core` Python parity, with a Pyodide sandbox evaluated strictly for zero-install classroom demos (`≤10k` rows) once package parity (`pyreadstat`/`statsmodels` WASM wheels) is verified. |
| **Q14** | **Supervisor Review Comment Storage Format** | Store supervisor review notes inside the `.sra` SQLite archive as an append-only table/JSONL layer (single-file exchange) vs. a detached `.sra-review.json` sidecar file (strictest cryptographic immutability of the student's `.sra` hash)? | **Detached `.sra-review.json` sidecar** (with automatic co-loading when placed beside `.sra` and optional bundled `.zip` export) so the student's original `.sra` SHA-256 hash remains byte-for-byte unaltered! |
| **Q15** | **Design Token Build Pipeline** | Introduce `design/sai_tokens.json` with a tiny codegen script outputting `workspace_tokens.py` (Flet) + `sai-tokens.css` (Web/Tauri) immediately in Stage 38, or wait until Gate 1 decides whether Tauri/Web moves forward? | Introduce `design/sai_tokens.json` **immediately in Stage 38** (minimal effort, zero runtime overhead, guarantees Precision Instrument palette & WCAG contrast parity from day one). |
