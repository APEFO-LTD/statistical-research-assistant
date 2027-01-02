# SAI — Scientific Analysis Interface: Product, UX, Branding & Architecture Strategy

> **Status (2026-12-23, D44):** the program shows *SAYVIQ*, the owner's working name. *SAI* in these documents is the codename they were written under.
>
> **Before that (2026-12-21, D25):** *SAI* is a temporary internal codename until the owner approves a distinct public product name: a competing statistics program is named *SAI Statistics* (see the competitive analysis addendum in [`independent_product_ux_audit.md`](./independent_product_ux_audit.md), §6). Irreversible public branding and distribution under the SAI name are deferred. The name shown in the application is written once, in `app_identity.py` (`docs/product/sai/IMPLEMENTATION_DECISIONS.md`, D25). The text below is preserved as written.

This directory preserves the complete, independent product, UX, branding, technical architecture, multidisciplinary platform, and adaptive UX design package for **SAI — Scientific Analysis Interface** (`apefo.ltd`, APEFO · *"Research with clarity."*), anchored on the verified Stage 37 integration baseline (`claude/stage37-integration` @ `fb00e61`).

> **Scope & Provenance:** Strictly **documentation-only** — zero application source files, tests, CI workflows, or release configurations were modified. All three original audit reports are preserved faithfully without altering original conclusions or limitations; only machine-local paths were converted to portable relative links for GitHub rendering.

---

## Core Strategy & Audit Reports

| Document | Scope | Key Decisions & Deliverables |
|---|---|---|
| [`independent_product_ux_audit.md`](./independent_product_ux_audit.md) | **Sections 1–6:** Baseline Audit, UX Evaluation, 3 Interface Directions, Competitive Analysis, Innovations & Roadmap | Live Stage 37 walkthrough vs. code findings; 5 personas; 13 research journey stages; 3 interface directions + recommended Hybrid; Top 15 recommendations; Stage 37 ACs preserved alongside Stage 38+ roadmap; anti-roadmap; Open Questions `Q1–Q7`. |
| [`sai_brand_identity_and_migration.md`](./sai_brand_identity_and_migration.md) | **Section 7:** Product Identity, Branding, About SAI & Migration Plan | Independent SAI positioning (separate from YNVAR); 3 visual brand concepts + recommended **Precision Instrument** identity (WCAG 2.1 AA verified); `About SAI` mockup + EN/LV/RU localization drafts; backward-compatible SRA → SAI migration matrix preserving `.sra` data and update paths; trademark/licensing risk register. |
| [`architecture_and_multidisciplinary_strategy.md`](./architecture_and_multidisciplinary_strategy.md) | **Sections 8–9:** Architecture Evolution (Python/Flet vs. Tauri vs. Rust) & Multidisciplinary Platform | Empirical AST coupling proof (131 core modules, 0 leaks); cold-import, scaling (`180×98` to `500k×15`), and Flet render latency benchmarks; 5-way comparison; Go/No-Go gated roadmap (Optimised Python+Flet → conditional Tauri 2 + TS → surgical PyO3); 9-discipline matrix, Domain Research Profiles, Modular Packs, and privacy-preserving GA4/GSC/PostHog snapshot connectors; Open Questions `Q8–Q11`. |
| [`adaptive_ux_specification.md`](./adaptive_ux_specification.md) | **Phase 3 Refinement:** Adaptive Guided / Standard / Expert UX, 10 Workflows, Desktop/Web Design System & Validation | One application shell + one `sai_core` engine with lossless **Guided / Standard / Expert** presentation switching; 10 annotated cross-discipline workflows (`wf01`–`wf10`); shared Precision Instrument token pipeline across Flet, Tauri/TS, and SAI Web; responsive layouts (`1366×768`, `1440×900`, `1920×1080` + adaptive 2-pane fallback); pre-test usability acceptance criteria; Open Questions `Q12–Q15`. |

---

## Visual Asset Provenance Catalog (`./assets/`)

Every visual asset is explicitly categorized as either an **Actual Stage 37 Product Screenshot** (captured directly from the live Stage 37 build at commit `fb00e61`) or an **Illustrative Design Mockup** (target UX / visual identity proposal — **not** current shipping software).

### Actual Live Stage 37 Product Screenshot

| Asset | Type | Source & Notes |
|---|---|---|
| [`assets/actual_stage37_help_live.png`](./assets/actual_stage37_help_live.png) | **Actual Product Screenshot** | Live Stage 37 integration build (`fb00e61`, Flet 1.1.2 web preview) showing current *Statistical Research Assistant* branding, `Local only` badge, `EN / LV` switcher, and Help & Privacy screen. |

### Original Audit Wireframes & Brand Boards *(Illustrative Mockups)*

| Asset | Type | Referenced In |
|---|---|---|
| [`assets/interface_directions_wireframes.jpg`](./assets/interface_directions_wireframes.jpg) | Illustrative Wireframe Comparison | [`independent_product_ux_audit.md`](./independent_product_ux_audit.md) |
| [`assets/recommended_hybrid_workspace.jpg`](./assets/recommended_hybrid_workspace.jpg) | Illustrative Workspace Mockup | [`independent_product_ux_audit.md`](./independent_product_ux_audit.md) |
| [`assets/sai_brand_concepts.jpg`](./assets/sai_brand_concepts.jpg) | Illustrative Brand Identity Board (3 Concepts) | [`sai_brand_identity_and_migration.md`](./sai_brand_identity_and_migration.md) |
| [`assets/sai_icon_and_surfaces.jpg`](./assets/sai_icon_and_surfaces.jpg) | Illustrative App Icon, Taskbar & Installer Mockup | [`sai_brand_identity_and_migration.md`](./sai_brand_identity_and_migration.md) |
| [`assets/about_sai_mockup.jpg`](./assets/about_sai_mockup.jpg) | Illustrative `About SAI` Dialog Mockup | [`sai_brand_identity_and_migration.md`](./sai_brand_identity_and_migration.md) |

### Refined Adaptive UX Workflow Mockups (`wf01`–`wf10`) *(Illustrative Mockups)*

| Asset | Workflow & Discipline Example | Mode / Focus |
|---|---|---|
| [`assets/wf01_first_launch_onboarding.jpg`](./assets/wf01_first_launch_onboarding.jpg) | 1. First Launch & Onboarding *(General / Multidisciplinary)* | Entry Mode Selection & Domain Profiles |
| [`assets/wf02_guided_analysis.jpg`](./assets/wf02_guided_analysis.jpg) | 2. Guided Statistical Analysis *(Psychology — Mediation Model 4)* | **Guided Mode** (same model as `wf03`/`wf04`) |
| [`assets/wf03_standard_workspace.jpg`](./assets/wf03_standard_workspace.jpg) | 3. Standard Analysis Workspace *(Psychology — Mediation Model 4)* | **Standard Mode** (lossless switch from `wf02`) |
| [`assets/wf04_expert_studio.jpg`](./assets/wf04_expert_studio.jpg) | 4. Expert Split-Pane Studio *(Psychology — Mediation Model 4)* | **Expert Mode** (lossless switch from `wf03`) |
| [`assets/wf05_data_variable_management.jpg`](./assets/wf05_data_variable_management.jpg) | 5. Data & Variable Management *(SEO & Digital Analytics, 120k rows)* | Bulk Confirmation Bar, Tabbed Views & Inline Inspector |
| [`assets/wf06_questionnaire_scales_register.jpg`](./assets/wf06_questionnaire_scales_register.jpg) | 6. Questionnaire & Scale Register *(Marketing Research, N = 412)* | Import Bridge, Reverse-Key Chip Grid & Batch α/ω |
| [`assets/wf07_hypothesis_research_workflow.png`](./assets/wf07_hypothesis_research_workflow.png) | 7. Hypothesis-Linked Workflows *(Sociology, N = 1,240)* | Traceability Strip, 1-Click Q-Kinds & Deviation Log |
| [`assets/wf08_visual_mediation_moderation.png`](./assets/wf08_visual_mediation_moderation.png) | 8. Visual Mediation & Moderation *(Org Psychology / HR, N = 318)* | PROCESS Model 7 vs. 14 Path Builder & J–N Probing |
| [`assets/wf09_researcher_supervisor_review.png`](./assets/wf09_researcher_supervisor_review.png) | 9. Researcher & Supervisor Review *(Academic Thesis `.sra` Audit)* | Read-Only Lock, Study Integrity Matrix & Comment Layer |
| [`assets/wf10_sai_web_workspace.png`](./assets/wf10_sai_web_workspace.png) | 10. Browser-Based SAI Web *(SEO / Applied Stats, ITS)* | Execution Privacy Pill & `1366×768` Adaptive 2-Pane |

---

## Reproducible Benchmarks (`./benchmarks/`)

- [`benchmarks/README.md`](./benchmarks/README.md) — Suite documentation, locked environment setup, and reproduction commands.
- [`benchmarks/run_stage37_benchmarks.py`](./benchmarks/run_stage37_benchmarks.py) — Standalone, read-only Python script covering AST coupling, cold imports/RSS, synthetic dataset scaling, and Flet render diff latency.
- [`benchmarks/raw_results_fb00e61.json`](./benchmarks/raw_results_fb00e61.json) — Raw structured JSON verification run captured on commit `fb00e61`.
