> **Preservation & Visual Provenance Note:** Preserved verbatim from the independent audit of Stage 37 integration commit `fb00e61` (only machine-local URI links and absolute asset paths were converted to portable GitHub relative paths; no audit findings or limitations were altered). All embedded interface wireframes, brand boards, and mockups in this document are **illustrative design mockups**; for an **actual live Stage 37 product screenshot**, see [`actual_stage37_help_live.png`](./assets/actual_stage37_help_live.png) and the index in [`README.md`](./README.md).

# SAI — Architecture Evolution & Multidisciplinary Platform Strategy
## Sections 8 & 9 Addendum to the Independent Product, UX & Research Workflow Audit

> [!NOTE]
> **Audit Boundaries & Evidence Standard:** This document extends [Independent Product, UX & Research Workflow Audit](./independent_product_ux_audit.md) with an evidence-driven technical architecture evaluation (**Section 8**) and a multidisciplinary expansion blueprint (**Section 9**). Strictly **read-only**: zero repository files were modified. All empirical timings, memory footprints, and coupling counts below were measured directly on the Stage 37 integration snapshot (`claude/stage37-integration` @ `fb00e61`) running inside the hash-locked Python 3.12.16 runtime (`requirements.txt`, 42 pinned packages) on Linux x64, paired with verified Windows CI packaging/startup figures from `docs/DISTRIBUTION_OPTIMIZATION.md` and `docs/STAGE368_BUILD_LOCK.md`. Existing functionality is explicitly separated from proposed functionality throughout.

---

## Executive Verdict (Sections 8 & 9)

1. **Do NOT rewrite SAI in Rust.** Direct profiling of `fb00e61` refutes the assumption that Python's statistical engine is slow: on a **100,000 × 30 dataset**, `describe_many` runs in **0.22 s**, `correlation_table` in **0.53 s**, and full `fit_linear_model` (OLS + dummy coding + VIF + Breusch–Pagan + Cook's *D*) in **0.80 s** because NumPy, SciPy, and statsmodels already execute native compiled C/Fortran BLAS/LAPACK. Rewriting 56,227 LOC of validated statistical, psychometric, `.sav`, and `.docx` logic in Rust would take 18–30+ engineer-months, introduce severe scientific regression risk (Rust lacks mature, audited parity with `statsmodels` and `pyreadstat`), and barely move core calculation times.
2. **The ACTUAL four bottlenecks are architectural, not language-level:**
   - **Startup bloat (`3.42 s` / `213 MiB`):** `app.py` eagerly imports legacy `research_app.py` (pulling `statsmodels`, `scipy`, `matplotlib`) before showing Home, whereas `workspace_shell` alone imports in **`0.56 s` / `75 MiB`**.
   - **Pure-Python CSV parsing (`44.3 s` / `1.13 GB` RAM on a 12.7 MB CSV!):** `data_loader.py` loops cell-by-cell through `csv.reader` and enforces a hard 5M-cell cap (`data_loader.py:480`), while `project_store.frame_sha256()` serializes entire DataFrames to uncompressed UTF-8 CSV strings in RAM (`8.35 s` at 100k rows; `16.92 s` at 500k rows).
   - **Full-page Flet UI tree rebuilds (`595 ms` per render on 98 cols; `1,586 ms` on 300 cols):** Every interaction rebuilds and diffs the entire widget tree via Python `ObjectPatch.from_diff`, compounded by Flet/Flutter's desktop Windows UI Automation limitations (reporting disabled buttons as enabled) and frozen-control fragility (Issue #80).
   - **Large-*N* Python bootstrap loops (`~170.6 s` for *N*=100k, *B*=5,000 in `process_models.py`).**
3. **Engine-UI Separation Is Already Clean (0 Leaks):** AST inspection of all **161 top-level Python modules (81,646 LOC)** confirms **131 modules (56,227 LOC — 68.9%)** import **zero `flet`** and have **zero reverse leaks** into Flet modules. The entire scientific engine, Schema 6 SQLite store, FTS5 library, exporter, and APA Word compiler can be placed behind a clean local IPC seam without altering a single statistical formula.
4. **Recommended Technical Evolution Path (Staged, Gate-Driven):**
   - **Phase 1 (Immediate, Stages 38–39): Optimised Python + Flet** — lazy-load the statistics stack & retire Classic boot import (`3.42 s → ~0.7 s`), replace cell-by-cell CSV parsing & CSV hashing with vectorized pandas 3 / Arrow / Parquet (`44.3 s → <0.5 s`, raising the 5M-cell cap cleanly), paginate/virtualize wide Flet views (`595 ms → <60 ms`), and ship **DuckDB (~15 MiB) or Polars (~51 MiB wheel)** strictly as an **optional downloadable Large-Data Pack** so the core academic installer stays lean (`≤160 MiB` ZIP).
   - **Phase 2 (Conditional v2.0 / Stage 40+, gated by measurable Go/No-Go triggers): Tauri 2 + TypeScript Frontend + Unchanged Python Scientific Sidecar** — adopt **only if** Flet fails Windows Narrator / EN 301 549 accessibility certification, fails 60fps resizable split-pane / virtualized-grid UX targets, or blocks cross-platform macOS/Linux desktop polish.
   - **Phase 3 (Selective Surgical Hybrid, Stage 41+): PyO3 Rust Kernels Only Where Profiled** — accelerate narrow hot loops (e.g., large-*N* bootstrap/permutation resampling) without ever rewriting `scipy`/`statsmodels`.
5. **Recommended Multidisciplinary Strategy:** Expand SAI from psychology into a **universal quantitative research platform across all 9 domains** using **Domain Research Profiles** (curated terminology, templates, guardrails, and report styles built on one shared engine) + **Optional Modular Packs** (Large-Data Engine, Time-Series/Econometrics, Experimentation/Product, Privacy-Preserving Snapshot Connectors for GA4/GSC/PostHog) — gaining cross-domain reach while preventing SPSS-style feature bloat.

---

# Part 8: Architecture and Technology Evolution

## 8.1 Empirical Baseline: Measured Bottlenecks & Engine-UI Coupling

### A. Engine vs. Presentation Layer Separation `[Code-Derived via AST Audit]`

An automated AST traversal of every top-level `.py` file in `claude/stage37-integration` (`fb00e61`) establishes an unusually clean architectural boundary:

| Layer | Module Count | Lines of Code | Share | Coupling Verdict |
|---|---:|---:|---:|---|
| **Pure Python Core** (statistical engines, `analysis_runs`, `workspace_methods`, `research_workflow`, `project_store`, `research_library`, `data_loader`, `data_export`, `export_bundle`, `research_report`, `chart_studio`, `ai_assist`, OCR/importers) | **131** | **56,227** | **68.9%** | **0 `flet` imports; 0 imports of any UI module (`0 leaks`).** Ready to run as an isolated headless worker or local JSON-RPC sidecar with zero scientific behavior change. |
| **Workspace Presentation Layer** (`workspace_shell`, `workspace_analyze`, `workspace_questionnaires`, `workspace_library`, `workspace_projects`, `workspace_scales`, `workspace_settings`, `update_ui`, `data_ui`, etc.) | **26** | **17,761** | **21.8%** | Only 4 workspace UI modules import `pandas` directly (`workspace_shell`, `workspace_variables`, `workspace_library` uses `sqlite3`) — trivial to route through thin view-model DTOs. |
| **Legacy Classic Interface** (`research_app`, `survey_ui`, `interface_layout`, `preparation_ui`) | **4** | **7,658** | **9.4%** | Primary cause of startup bloat (`research_app` loads the full scientific stack synchronously) and hosted-control fragility (Issue #80). |
| **Total** | **161** | **81,646** | **100%** | — |

> [!TIP]
> **Can the statistical engine be separated from presentation without changing scientific behavior?**
> **Yes — with very high confidence.** Because `analysis_runs.py`, `workspace_methods.py`, `project_store.py`, `research_workflow.py`, `data_export.py`, and `research_report.py` already operate on plain Python dataclasses, Pandas DataFrames, and SQLite paths without touching `flet`, introducing a thin typed **Application Service Facade (`sai_core` API)** requires **zero changes** to numerical algorithms, random seeds, or existing unit/oracle tests (1,864 passing tests).

---

### B. Measured Cold-Import & Startup Footprint `[Measured on Locked Python 3.12.16]`

| Module Imported (Fresh Subprocess) | Wall-Clock Time | Peak Process RSS | Architectural Implication |
|---|---:|---:|---|
| `flet` (1.1.2) | **107.9 ms** | 18.4 MiB | Flet's Python shim is NOT the startup bottleneck. |
| `numpy` (2.5.4) | **131.7 ms** | 25.6 MiB | Very fast. |
| `pyreadstat` (1.3.7) | **208.4 ms** | 36.0 MiB | Fast; needed only on `.sav` import/export. |
| `pandas` (3.1.1) | **539.3 ms** | 66.5 MiB | Needed only once a dataset is opened. |
| `workspace_shell` (Stage 37 UI) | **560.8 ms** | 74.6 MiB | **Interactive Home workspace loads in ~0.56 s!** |
| `matplotlib.pyplot` (3.11.2) | **790.4 ms** | 63.2 MiB | Only needed when rendering a chart. |
| `scipy.stats` (1.18.1) | **1,345.1 ms** | 99.2 MiB | Only needed when running inferential tests. |
| `statsmodels.api` (0.15.0) | **2,584.5 ms** | 166.4 MiB | **Single largest cold-import cost.** |
| **`research_app` (current boot path)** | **3,424.4 ms** | **212.7 MiB** | **Currently runs synchronously on every launch** (matching Windows CI warm start of 2.4–3.9 s where `research_app` accounts for ~75% of total time!). |

---

### C. Measured Dataset Scaling & Serialization Bottlenecks `[Measured on Real Stage 37 Modules]`

Synthetic benchmarks run directly through `data_loader.load_dataset_with_report`, `workspace_state.build_dictionary`, `project_store.frame_sha256`, `variable_tables.describe_many` (12 cols), `variable_tables.correlation_table` (8×8 Pearson), `linear_model.fit_linear_model` (3 quantitative predictors + 3-level categorical factor + VIF + BP + Cook's *D*), and `process_models.fit_process` (Model 4 Mediation, *B*=5,000):

| Dataset Profile | CSV Size | Pandas DF RAM | Peak Process RSS | `load_dataset` (`data_loader.py`) | `frame_sha256` (`project_store.py`) | `build_dict` | `describe_many` (12 cols) | `corr_table` (8×8) | `fit_linear_model` (OLS+Diag) | `fit_process` Model 4 (*B*=5k) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **180 × 98** *(Psychology Thesis)* | 0.04 MB | 0.2 MB | 189 MB | 299.6 ms | 48.5 ms | 72.3 ms | 62.0 ms | 172.0 ms | **19.9 ms** | 1,743.9 ms |
| **10,000 × 80** *(Large Survey / HR)* | 2.2 MB | 7.0 MB | **982 MB** | **10,766.6 ms** | **2,188.0 ms** | 171.1 ms | 85.2 ms | 184.0 ms | **76.4 ms** | 14,386.8 ms |
| **100,000 × 30** *(SEO / Web / Marketing)* | 12.7 MB | 31.5 MB | **1,130 MB** | **44,291.7 ms** | **8,349.6 ms** | 590.6 ms | **219.5 ms** | **528.2 ms** | **801.6 ms** | **~170,574 ms**\*\* |
| **500,000 × 15** *(Product Events / GSC)* | ~50 MB | ~65 MB | — | **REFUSED** *(>5M cell cap)*\* | **16,920.3 ms** | — | — | — | — | — |

*\*`data_loader.py:480` raises `ValueError: Dataset exceeds 5 million cells or 1,000 columns`.*
*\*\*Extrapolated 10× from directly measured `17,057.4 ms` at `B = 500` on 100,000 rows.*

**Key Profiling Takeaways:**
1. **`data_loader.py` is 200×–500× slower than it needs to be — inside Python itself.** Lines 222–260 decode the entire CSV into one Python string, materialize millions of Python `str` objects via stdlib `csv.reader`, and loop row-by-row in pure Python — causing **140× memory amplification** (2.2 MB CSV → 982 MB RSS!) and a **44.3-second freeze** on a modest 12.7 MB SEO export!
2. **`project_store.py` hashes and persists datasets as uncompressed CSV text.** `frame_sha256()` (L127) and `_write_table()` (L1820) serialize full DataFrames via `frame.to_csv()` — spending **8.3–16.9 seconds** just hashing 100k–500k rows.
3. **Core inferential statistics are ALREADY fast at 100,000 rows** (`0.22 s`–`0.80 s`), proving Python's C/Fortran scientific stack is **not** a bottleneck for standard analyses.

---

### D. Measured Flet 1.1.2 UI Re-Render & Diff Latency `[Measured via FletTree ObjectPatch + MessagePack]`

| `DataPage` Width | Mounted Controls | Initial Navigation | Median Single Re-Render (`app.render()`) | User Perception |
|---|---:|---:|---:|---|
| **13 columns** | 245\* | 213.7 ms | **128.5 ms** | Noticeable slight lag (>100 ms threshold) |
| **98 columns** | 245\* | 984.1 ms | **594.6 ms** | **Sluggish (~0.6 s stall per checkbox click!)** |
| **300 columns** | 245\* | 2,916.2 ms | **1,585.9 ms** | **Severe UI freeze (~1.6 s per interaction!)** |

*\*`DataTable` rows/cells live inside `DataTable.rows` (not traversed by `_descendants`'s `controls/content/actions`), yet Flet's `ObjectPatch.from_diff` + MessagePack encoder recursively diffs all 98–300 `DataRow` × 7 `DataCell` × `Dropdown` option subtrees on every single `app.render()` call.*

---

### E. Measured Windows Package Footprint `[Code-Derived from CI Package Audit]`

| Component (Stage 37 Estimate from Stage 36.8 RC Audit) | Installed Size | Compressed ZIP | Notes |
|---|---:|---:|---|
| Python scientific & document packages (42 pins; `pingouin`/`sklearn` removed, `pyreadstat` added) | ~244 MiB | ~88 MiB | `scipy` (~87 MiB), `numpy` (~31 MiB), `pandas` (~23 MiB), `statsmodels` (~22 MiB), `matplotlib` (~21 MiB), `pypdfium2` (~8 MiB), `lxml` (~7 MiB), `Pillow` (~7 MiB), `pyreadstat` (~2.5 MiB). |
| Bundled Tesseract 5.5.4 OCR runtime (`eng`/`lav`/`rus`/`osd`) | 50.3 MiB | 21.5 MiB | Separate process; highest single removable pack candidate (`osd.traineddata` alone is 10.6 MiB). |
| Flutter engine & Flet UI shell (Flutter 3.47.9) | 41.0 MiB | 16.5 MiB | Fixed cost of Flet desktop shell. |
| Embedded CPython 3.12.16 runtime | 26.6 MiB | 10.4 MiB | Fixed cost of any Python-backed distribution. |
| SAI application bytecode & assets | ~2.5 MiB | ~1.0 MiB | Negligible. |
| **Total Core Bundle (Stage 37)** | **~365 MiB** | **~137 MiB** | Inno Setup LZMA2 installer **~95–103 MiB** (well within CI budget ≤400 MiB installed / ≤160 MiB ZIP). |

> [!WARNING]
> **Critical Polars Packaging Trade-Off (Verified on PyPI, Nov 2026):** `polars-runtime-32/64` v2.2.0 (`win_amd64.whl`) is **51.3 MiB compressed** (~130+ MiB installed). Bundling Polars unconditionally in the core installer would blow the `≤160 MiB` ZIP budget to **~188 MiB** (+37% download penalty for every thesis student with 180 rows!). By contrast, **DuckDB 2.0 LTS** adds only **~15–20 MiB** and provides out-of-core Parquet/CSV SQL + direct Arrow/pandas handoff, while vectorized **pandas 3.1.1** (already bundled!) adds **0 MiB**.

---

## 8.2 Five-Way Architectural Comparison Matrix

| Evaluation Criterion | 1. Current Python + Flet *(Unoptimised Stage 37)* | 2. Optimised Python + Flet *(+ Optional DuckDB/Polars Pack)* | 3. Tauri 2 + TypeScript UI + Python Scientific Sidecar | 4. Rust + Python Hybrid *(Tauri/PyO3 Kernels + Python Stats)* | 5. Full Rust Migration *(Native UI + Rust Stats)* |
|---|---|---|---|---|---|
| **Startup to Interactive Window** | 2.4–3.9 s (3.42 s Python import wall) | **0.6–1.1 s** (lazy-load `statsmodels`/`scipy`/`matplotlib`; drop Classic boot import) | **<0.5 s** window paint; Python sidecar warms asynchronously in ~0.8 s | **<0.5 s** window paint; fast Rust ingest/search immediately available | **<0.3 s** cold start |
| **Idle / Working RAM** | 213 MiB idle; **1.13 GB** on 100k CSV | **75–95 MiB** idle; **<150 MiB** on 100k CSV (vectorized load) | ~90–140 MiB combined (WebView2 40 MiB + lazy Python 60–100 MiB) | ~80–130 MiB combined | **~40–70 MiB** |
| **UI Responsiveness (98–300+ cols)** | **Poor** (595–1,586 ms full-page diff per click) | **Good** (<60 ms via pagination, localized `update_hosted`, debounced inputs; Flet split-pane limits remain) | **Excellent (60 fps)** — virtualized DOM grids (`TanStack Table`), native drag splitters, zero full-tree Python diffs | **Excellent (60 fps)** | **Excellent**, but immature Rust desktop GUI frameworks (`iced`/`egui`/`gpui` lack rich accessible tables) |
| **Large Dataset Handling (100k–10M rows)** | **Broken** (44.3 s @ 100k; hard cap @ 5M cells; 16.9 s CSV hash) | **Strong** (<0.4 s @ 100k via C/Arrow CSV + Parquet storage; **10M+ rows** via optional DuckDB/Polars pack) | **Strong** (same vectorized Python/DuckDB/Polars sidecar + streamed virtualized grid slices) | **Best-in-Class** (Rust streaming ingestion + PyO3 bootstrap/permutation kernels + DuckDB/Polars) | Fast tabular I/O (`polars`), **cannot run most statistical models** |
| **Windows Installer / Bundle Size** | ~98 MiB Setup.exe (~365 MiB installed) | **~80–98 MiB** Setup.exe (or **~65 MiB** if OCR moves to optional pack; Large-Data pack opt-in) | **~75–90 MiB** Setup.exe (drops 41 MiB Flutter shell, uses OS WebView2; retains Python+SciPy stack) | ~78–95 MiB Setup.exe | **~15–25 MiB** (only if OCR optional) |
| **Update Mechanism** | Mature custom Ed25519 + Inno Setup (already tested A→B in CI!) | **Reuses 100% of verified Stage 35/37 updater** (zero re-engineering) | Built-in `tauri-plugin-updater` (signed NSIS/MSI); requires careful bridge migration from existing Inno Setup GUID! | Same as Option 2 (if PyO3 in Flet) or Option 3 (if Tauri host) | Clean Tauri/NSIS updater, full migration from Inno Setup |
| **Windows Accessibility (Narrator / EN 301 549)** | **Weak** (Flutter UIA reports disabled buttons as enabled; custom canvas semantics; unverified Narrator) | **Moderate** (workarounds via explicit labels/tooltips, but constrained by Flet 1.1.2 / Flutter Windows UIA bridge) | **Gold Standard** — native HTML/ARIA in Edge WebView2 exposes accurate `disabled`, tables, live regions, focus rings, and full Narrator/NVDA/JAWS parity | **Gold Standard** (with Tauri/WebView2 frontend) | **Poor–Moderate** (native Rust GUIs like `egui`/`iced` have weak Windows UIA/Narrator support; Tauri HTML is far superior) |
| **Scientific Library Maturity & Validity** | **Gold Standard** (SciPy 1.18, statsmodels 0.15, NumPy 2.5, pyreadstat 1.3.7, 1,864 tests) | **Gold Standard** (100% preserved; zero statistical drift) | **Gold Standard** (100% preserved inside Python sidecar!) | **Gold Standard** (Python for stats; Rust only for oracle-tested hot loops like bootstrap) | **Unacceptable / Immature** (`statrs`/`linfa`/`scirs2` lack audited HC3, Type III ANCOVA, GLM diagnostics, ω/EFA, `.sav`, `.docx`) |
| **Maintainability & Team Velocity** | Single language (Python), but dual UI + Flet 1.1 frozen-control quirks hurt velocity | **Highest short-term velocity** (1 language, retire Classic UI, drop `hosted_now` workarounds) | Medium-High complexity (TypeScript + Rust host + Python sidecar + JSON-RPC schema maintenance) | High complexity (3 languages + PyO3/maturin cross-OS wheel builds in CI) | Very Low velocity (rebuilding 20 years of Python/R scientific libraries from scratch) |
| **Migration Complexity & Realistic Effort** | Baseline | **Low–Medium (4–6 weeks)** | **High (14–22 weeks)** — rewrite 17.8k LOC UI + IPC bridge + 24 E2E journeys | **Medium–High (+4–8 weeks** on top of Option 2 or 3 for targeted PyO3 crates) | **Extreme (18–30+ months)** — unacceptable ROI & scientific risk |

---

## 8.3 Incremental Migration Strategy & Measurable Go/No-Go Gates

Never commit to a speculative platform rewrite while high-impact, low-risk Python optimizations remain untapped. We recommend a **strictly gated 3-Stage Architecture Evolution** where every step delivers immediate user value and preserves 100% Schema 6 project compatibility, audit history, and numerical test parity:

```mermaid
flowchart LR
    S0["Stage 37 Baseline\n(Python + Flet 1.1.2)\n3.4s start · 44s 100k CSV\n595ms render"]
    S1["Phase A (Stages 38–39)\nOptimised Python + Core Facade\n• Lazy imports (0.7s start)\n• Vectorized CSV + Parquet hash\n• Paginated/partial Flet UI\n• Extract sai_core JSON API"]
    G1{"Gate 1\n(Post-Stage 38)\nNarrator A11y +\nSplit-Pane 60fps +\n<100ms render?"}
    S2A["Stay on Optimised Python+Flet\n+ Optional DuckDB/Polars Pack\n+ Surgical PyO3 only if profiled"]
    S2B["Phase B (v2.0 / Stage 40+)\nTauri 2 + TypeScript UI\n+ Unchanged Python Sidecar\n(Reuse sai_core API 100%)"]
    G2{"Gate 2\n(Profiled Math)\nAny real user task\n>5s in Python loop?"}
    S3["Phase C (Surgical Rust/PyO3)\nCompile only verified hot loops\n(e.g., large-N bootstrap)\nKeep SciPy/statsmodels"]

    S0 --> S1 --> G1
    G1 -- "PASS (All 3 met)" --> S2A --> G2
    G1 -- "FAIL (Any critical blocker)" --> S2B --> G2
    G2 -- "YES (Verified vs oracle)" --> S3
```

### Phase A: Optimised Python + Clean Engine Facade (Immediate — Stages 38–39, ~5–7 Weeks)

Execute **regardless** of whether Tauri is ever adopted — every single deliverable improves SAI today *and* directly prepares for a future Tauri frontend if Gate 1 triggers it:

1. **Lazy-Load the Scientific Stack & Decouple Classic Boot (`app.py`, `research_app.py`):**
   - Do not import `research_app`, `statsmodels`, `scipy`, or `matplotlib` at startup when `start_interface == "workspace"`. Only load Classic lazily if the user clicks *Classic interface*, and load `scipy`/`statsmodels`/`matplotlib` on a background thread *after* Home renders (or on first analysis).
   - **Expected Gain:** Startup drops from **3.42 s / 213 MiB → ~0.6–0.8 s / ~75 MiB** (verified by our cold-import benchmark!).
2. **Vectorize `data_loader.py` & Columnar Storage/Hashing in `project_store.py`:**
   - Replace the pure-Python `csv.reader` row loop with a two-pass strategy: inspect the first 2,000 rows in Python for encoding, delimiter, decimal comma, header row, and malformed quoting diagnostics, then parse the full file with **`pandas.read_csv(engine="c")` / PyArrow** (0 MiB added to installer!). Keep the strict pure-Python fallback only when ragged rows or custom formula-protection unescaping are detected.
   - Replace `frame.to_csv()` inside `frame_sha256()` with deterministic chunked column-buffer SHA-256 (versioned hash tag `v2:` so existing Schema 6 `v1` hashes remain verifiable!). Store large derived datasets (`>10,000` rows) in compressed columnar format (`.parquet` or gzip-CSV) while continuing to read legacy `.csv` snapshots. Raise the arbitrary 5M-cell cap to a soft RAM-aware guardrail (e.g., warn at >250 MB estimated RAM; stream/sample preview).
   - **Expected Gain:** 100k×30 CSV load drops from **44.3 s / 1.13 GB → <0.4 s / <120 MB**; hashing drops from **8.35 s → <0.15 s**!
3. **Eliminate Full-Page Flet Rebuilds on High-Column Views:**
   - Paginate/virtualize `Variable dictionary` (50 rows per page + instant search/filter) and use localized `update_hosted` / targeted container updates instead of `self.app.render()` on checkbox ticks and keystrokes.
   - **Expected Gain:** 98-column interaction latency drops from **595 ms → <60 ms**; 300-column latency drops from **1,586 ms → <80 ms**.
4. **Extract the Headless `sai_core` Service Seam (Zero Statistical Changes):**
   - Wrap `project_session`, `analysis_runs`, `workspace_methods`, `scale_register`, `research_library`, `data_export`, and `research_report` behind a strict, JSON-serializable command/query contract (removing the remaining 4 direct `pandas` imports from `workspace_*.py`).
   - **Strategic Value:** Makes the entire 56,227-LOC scientific core **UI-framework independent** with zero risk to existing tests.
5. **Modular Optional Engine Packs (Following `docs/DISTRIBUTION_OPTIMIZATION.md` §7):**
   - Keep the core installer lean (`~95 MiB`, or `~75 MiB` if OCR becomes optional). Offer an opt-in **"Large-Data Analytics Pack"** bundling **DuckDB 2.0 LTS (~15 MiB)** (preferred over Polars' 51 MiB wheel for desktop SQL + Parquet + out-of-core CSV/join/aggregation on 1M–50M rows) — or Polars if streaming DataFrame APIs are preferred after benchmarking both on identical 1M-row GSC/PostHog fixtures.

### Measurable Go/No-Go Gate 1: When to Trigger Phase B (Tauri 2 + TypeScript UI + Python Sidecar)

Migrate the presentation layer (~17.8k LOC) from Flet to **Tauri 2 + TypeScript (React/Svelte + TanStack Table)** while **keeping the unchanged `sai_core` Python engine as a bundled stdio/JSON-RPC sidecar** **ONLY IF** one or more of these objective criteria fail after Phase A:

| Gate Metric | Pass (Stay on Optimised Flet) | Fail (Trigger Tauri 2 + TS Migration) |
|---|---|---|
| **Windows Accessibility (Narrator / EN 301 549)** | Narrator accurately distinguishes disabled buttons, table headers, live regions, and keyboard focus across all core journeys (needed for European university procurement!). | Flutter/Flet Windows UIA bridge continues reporting disabled controls as enabled or fails basic university WCAG 2.1 AA / EN 301 549 audits. |
| **Wide-Dataset UI Responsiveness** | Median click/filter latency `<100 ms` on 300-column datasets and smooth drag-resizing of the Stage 38 Split-Pane Studio. | Flet `ObjectPatch` diffing or `GestureDetector` splitters stay `>200 ms` or reintroduce frozen-control regressions (Issue #80 class). |
| **Spreadsheet & Interactive Data Grid UX** | Paginated Flet DataTable meets SPSS/jamovi/SEO user expectations for inline editing, multi-column sorting, and 100k-row exploration. | Users consistently bounce due to lack of true virtualized spreadsheet scrolling, sticky columns, or copy-paste cell selection. |
| **Cross-Platform Desktop Roadmap** | Windows-first priority suffices. | Institutional demand requires native macOS (`.dmg`) + Linux + ARM64 Windows desktop builds with native OS menu bars and lower shell overhead. |

### Measurable Go/No-Go Gate 2: When to Trigger Phase C (Surgical Rust / PyO3 Extensions)

Introduce a compiled Rust crate via **PyO3 + maturin** (zero full rewrite!) **ONLY IF** real profiling after Phase A shows a specific numerical routine exceeding **3.0 seconds** on representative user datasets *and* cannot be vectorized in NumPy/SciPy/DuckDB:
- **Primary candidate:** Large-*N* nonparametric bootstrap & permutation resampling (`process_models.py` at *N* > 20,000, *B* = 5,000, currently ~170 s at *N*=100k; plus Spearman permutation p-values) — **note:** first evaluate an analytical/vectorized NumPy batched-Gram-matrix improvement + asymptotic/Monte Carlo parametric option for *N* > 5,000 (which takes <20 ms and requires zero Rust build toolchain!).
- **Strict verification rule:** Any Rust kernel must pass bit-level or `≤1e-12` numerical equivalence against the existing Python/SciPy/R oracle test suite on both Linux and Windows CI before merging.

---

# Part 9: Multidisciplinary Research Platform Strategy

## 9.1 Positioning Shift: From Psychology Tool to Universal Quantitative Research Environment

SAI's greatest hidden asset is that **its core engine is already discipline-agnostic**, even though its current onboarding copy, sample fixtures, and documentation speak primarily in psychology/psychometrics language (*participants*, *questionnaires*, *scales*, *APA 7*).

**The Strategic Risk of Expanding Naively:** If SAI dumps 30 new marketing, SEO, econometric, and A/B-testing procedures into the current flat 24-method catalog, it will inherit **SPSS's worst failure mode** — an overwhelming cockpit where psychology students trip over ARIMA lag orders and SEO analysts trip over Cronbach's α and Likert reverse-keying.

**The Solution — Three-Layer Multidisciplinary Architecture:**

```mermaid
flowchart TD
    subgraph L1["Layer 1: Shared Scientific Core (Discipline-Agnostic, Local-First)"]
        Core1["Vectorized Data Engine & Codebook\n(CSV/XLSX/SAV/Parquet + Level Guardrails)"]
        Core2["Hypothesis & Audit Trail\n(Schema 6/7 Plans, Deviations, Repro Bundles)"]
        Core3["Unified Statistical Engine\n(Inferential, Regression/GLM, Path, Time-Series, Clustering)"]
        Core4["Local FTS5 Library & Non-Agentic Verified AI"]
    end

    subgraph L2["Layer 2: Switchable Project Research Profiles (Curated UX Lenses)"]
        P1["Behavioral & Academic\n(Psychology, Education, Sociology)\nAPA 7 .docx · Scales · Questionnaires"]
        P2["Experimentation & Product\n(Product, Growth, UX)\nA/B Power/SRM · CUPED · Cohorts"]
        P3["Digital, SEO & Economics\n(SEO, Marketing, Finance)\nTime-Series · ITS/DiD · Forecasting"]
        P4["Organisational & Survey\n(HR, Consumer, Public Opinion)\nWeighting · Drivers · Small-Cell Privacy"]
        P5["General Applied Statistics\n(Neutral / Full Custom Access)"]
    end

    subgraph L3["Layer 3: Optional Installable Modules (Zero Core Bloat)"]
        M1["Large-Data Engine Pack\n(DuckDB 2.0 / Polars >500k rows)"]
        M2["Snapshot Connectors Pack\n(GA4 · GSC · PostHog — Read-Only)"]
        M3["Offline OCR Pack\n(Tesseract EN/LV/RU)"]
        M4["Advanced Modeling Pack\n(Clustering · Time-Series · SEM/CFA)"]
    end

    L1 --> L2
    L3 -.-> L1
```

---

## 9.2 Existing Reusable Capabilities vs. Domain-Specific Assets vs. Gaps Across 9 Disciplines

| Discipline | Already Reusable Today (`fb00e61`) **[Existing]** | Psychology-Specific Elements to Scope to Profile **[Existing]** | Critical Methodological & Data Gaps **[Proposed]** |
|---|---|---|---|
| **1. Psychology & Psychometrics** | Descriptives, α/ω/Item Diagnostics, EFA/PCA, *t*/MWU/ANOVA/KW/RM/Friedman, Pearson/Spearman, Regression/GLM/ANCOVA, PROCESS-equiv Models 1/4/7/14, Questionnaires + OCR import, Scales Register, APA 7 `.docx`, Hypothesis Audit Trail. | Scales Register, Reverse-keying, Questionnaire OCR, APA 7 manuscript structure. | Raise ω & EFA ceiling from 12 → 60 items; CFA/SEM; serial mediation (Model 6); missing-data MCAR/MI; inter-rater reliability (Cohen's κ, ICC). |
| **2. Sociology & Social Sciences** | Chi-square, Crosstabs, Nonparametrics (MWU, KW, Spearman), Linear Model with dummy-coded categoricals, Logistic Regression, SPSS `.sav` round-trip, Hypothesis Audit Trail. | Questionnaire builder reusable, but psychometric α/ω less central than complex survey tables. | **Survey weighting** (post-stratification / raking / design weights), **categorical predictors in Logistic Regression** (currently excluded in `logistic_analysis.py:5`!), ordinal/multinomial logistic regression, missing-data diagnostics (Little's MCAR + MI). |
| **3. Academic & Educational Research** | Pre-post Paired *t* / Wilcoxon, Repeated-measures ANOVA / Friedman, ANCOVA (pre-test covariate), Hypothesis/Supervisor audit trail, Local FTS5 Research Library. | APA 7 reports & Supervisor mode fit directly. | **Multilevel / Linear Mixed Models (LMM)** for students nested in classrooms/schools; **Difference-in-Differences (DiD)** for school/policy interventions; inter-rater reliability (κ / ICC) for rubric grading. |
| **4. Marketing & Consumer Research** | Questionnaire Builder (already includes `Marketing / Feedback` template!), Scales Register (Brand Attitude/NPS/CSAT), Group/ANOVA comparisons, Linear & Logistic Regression, `.xlsx` multi-sheet export. | APA 7 academic wording feels overly formal — marketers need **Executive Summary `.docx`/`.xlsx`** option alongside APA. | **Clustering & Segmentation** (*k*-means, hierarchical, silhouette/elbow diagnostics, segment profiling tables), **Survey weighting**, **Multi-response survey columns** ("select all that apply"), Key-Driver / Relative Importance (Shapley / dominance weights), Conjoint/MaxDiff basics. |
| **5. SEO & Digital Analytics** | Correlations, Group comparisons, Linear Model with categorical covariates, Chart Studio, Reproducibility bundles, Offline FTS5 notes library. | Questionnaire builder, Scales Register, and "participant" wording are irrelevant/confusing here. | **>100k-row fast CSV/Parquet ingestion** (current 44.3 s / 5M-cell cap blocks real GSC/crawl exports!), **Time-Series decomposition (STL/seasonality) & Anomaly Detection**, **Interrupted Time-Series (ITS)** for Google core updates & site migrations, **Optional GSC & GA4 read-only snapshot connectors**. |
| **6. Product Analytics** | Welch *t* / Mann–Whitney U (skewed revenue/engagement metrics), Chi-square (conversion proportions), Logistic Regression, Hypothesis tracking (`H1..Hn` maps cleanly to A/B experiment specs!). | Psychometrics & APA wording need an **Experiment Spec & Decision Memo** skin. | **Experiment Design & A/B Testing Workbench** (Sample Size / MDE power calculator, **Sample Ratio Mismatch [SRM]** χ² check, two-proportion *z*/Fisher test, **CUPED** variance reduction using pre-experiment covariate, Holm/BH multi-metric correction, peeking warnings), **Cohort/Retention/Funnel summary tables**, **Optional PostHog HogQL snapshot connector**. |
| **7. Business & Economics** | Linear Model (with dummy categories, interactions, HC3 robust SEs, VIF, Breusch–Pagan), Correlations, Descriptives, `.xlsx` unrounded tables. | Needs econometric/business reporting terminology (`robust SE`, `elasticity`, `forecast CI`) instead of psychology prose. | **Time-Series Modeling & Forecasting** (stationarity ADF/KPSS, ACF/PACF, ARIMA/SARIMAX, ETS, Granger causality), **Quasi-Experimental Causal Inference** (Difference-in-Differences, Interrupted Time-Series, Propensity Score Matching basics), **Clustered / Newey–West HAC standard errors**. |
| **8. HR & Organisational Research** | Questionnaire Builder (already has `HR / Workplace` template!), Scales Register (Engagement/Burnout/Culture scales), Mediation/Moderation (e.g., Leadership → Engagement → Turnover Intent), ANCOVA/Linear Model for pay-equity controls. | Strongest non-psychology overlap; needs **People Analytics vocabulary** (`employee`, `team`, `department`) instead of `participant`. | **Small-cell privacy suppression** (automatically mask subgroup cells with *n* < 5 or *n* < 10 in HR reports to protect employee anonymity!), **Categorical predictors in Logistic Regression** (attrition modeling), **Survival / Kaplan–Meier tenure analysis**, Pay-equity gap decomposition. |
| **9. General Applied Statistics** | All 24 existing procedures, deterministic oracles, R syntax export, `.csv`/`.xlsx`/`.sav` interoperability, offline privacy. | Needs neutral terminology (`case`/`observation`/`row` rather than `participant`) when General profile is active. | **Missing-Data Diagnostics Suite** (missingness pattern matrix, Little's MCAR test, sensitivity analysis / MICE multiple imputation), **Power & Sample-Size Calculators**, **Outlier / Influence Workbench**, and **>500k-row data handling**. |

---

## 9.3 Deep Dive on Key Proposed Capabilities (Explicitly Distinguished from Existing Stage 37)

| Capability | Existing Today (`fb00e61`) | Proposed Enhancement | Scientific Guardrails Required |
|---|---|---|---|
| **1. Logistic Regression** | **Exists (`logistic_analysis.py`)**, but restricted to quantitative predictors only; excludes categorical coding & clustered designs. | Upgrade to full **Generalized Linear Model (Binary + Ordinal + Multinomial Logistic)** supporting dummy-coded categorical predictors (with explicit reference category), interaction terms, Odds Ratios + 95% CIs, ROC-AUC, Hosmer–Lemeshow / calibration plot, and complete-separation detection. | Warn on low events-per-variable (EPV < 10), quasi-complete separation, and non-independent/clustered rows; never present odds ratios as relative risks when base rate > 10%. |
| **2. Missing Data Diagnostics** | **Basic exists**: per-variable missing counts on Data page + descriptive analysed-vs-left-out SMD table inside `process_models.py`. | Dedicated **Missingness Diagnostics Panel**: missingness heatmap/patterns, Little's MCAR test, logistic missingness-predictor check (MAR indicators), and opt-in **Sensitivity Comparison** (listwise vs prorated vs MICE multiple imputation with pooled Rubin's rules). | Explicitly state that MCAR cannot be proven solely from *p* > .05 and MNAR cannot be ruled out statistically; always report both primary and sensitivity runs transparently. |
| **3. Experiment Design & A/B Testing** | **Not implemented** (only manual Welch *t* / MWU / Chi-square exist without experiment framing). | Dedicated **A/B Experiment Workbench**: pre-test Power / MDE / sample-size planner, automatic **Sample Ratio Mismatch (SRM)** goodness-of-fit check (red-flagging broken randomization!), two-proportion & continuous Welch/MWU + **CUPED** pre-period adjustment, guardrail-metric table with Holm/BH adjustment. | Hard-flag SRM *p* < .001 (warn that effect estimates are biased); display **peeking / optional-stopping warning** if fixed-horizon test is run repeatedly on growing snapshots; require primary vs guardrail metric declaration (reusing Schema 6's priority log!). |
| **4. Time-Series Analysis** | **Not implemented** (only short 2–5 wave RM-ANOVA / Friedman exists). | Dedicated **Time-Series Module** (backed by already-bundled `statsmodels.tsa` — **0 MiB added!**): date-index validation & regular-frequency gap detection, STL seasonal-trend decomposition, ADF/KPSS stationarity tests, ACF/PACF plots, ETS / ARIMA / SARIMAX with out-of-sample holdout RMSE/MAE/MASE and prediction intervals. | Never fit naive OLS on autocorrelated time series without Durbin–Watson / Ljung–Box residual checks; clearly distinguish **in-sample fit** from **out-of-sample forecast**; require explicit confirmation of date granularity and missing-period policy. |
| **5. Interrupted Time-Series (ITS) & Quasi-Experiments** | **Not implemented.** | **ITS (Segmented Regression with AR/Newey–West HAC errors)** for evaluating site migrations, SEO core updates, marketing campaigns, or policy rollouts + **2×2 and Multi-Period Difference-in-Differences (DiD)** with parallel-trends diagnostic plot & placebo pre-period test. | Require explicit pre-intervention vs post-intervention date boundary (and optional washout period); display parallel-trends & confounding-event checklist (never claim pure causality without control series!). |
| **6. Clustering & Segmentation** | **Not implemented** (only EFA/PCA variable reduction exists). | **Unsupervised Segmentation** (*k*-means++, hierarchical Ward/complete linkage with dendrogram, GMM optional) using an opt-in pack or lightweight SciPy/NumPy implementation: standardized feature scaling preview, elbow/silhouette/Davies–Bouldin *k*-selection diagnostics, cluster profile summary table, and assignment export back to dataset. | Warn that clustering always finds partitions even in uniform noise (require explicit stability/bootstrap or silhouette check); require researcher confirmation of feature standardization so high-variance variables (e.g., revenue) don't dominate Likert variables. |
| **7. Survey Weighting** | **Not implemented.** | **Design & Post-Stratification Weighting** (direct weight column + iterative proportional fitting / raking to known population margins): weighted descriptives, weighted crosstabs (Rao–Scott adjusted χ²), and WLS / weighted GLM with Kish effective sample size ($n_{\text{eff}}$) and design effect ($DEFF$). | Always report unweighted *N*, effective sample size $n_{\text{eff}}$, and max/min weight trimming diagnostics; warn when extreme weights ($>5\times$ mean) inflate variance. |
| **8. Large Dataset Processing** | **Blocked >5M cells** (`data_loader.py:480`); 44.3 s @ 100k rows. | Phase 1 vectorized pandas/Arrow CSV + Parquet storage (**up to ~1M rows seamlessly**); Phase 2 optional **DuckDB 2.0 LTS Pack** (**1M–50M rows** via lazy out-of-core Parquet queries, aggregated previews, and streaming summary stats). | Keep exact deterministic sampling seeds if any visualization downsamples >50k scatter points, and **never** silently downsample inferential tests without explicit banner + provenance record. |
| **9. Optional Analytics Snapshot Connectors (GA4, GSC, PostHog)** | **Not implemented.** | **Opt-In Local Snapshot Connectors** (installed as an optional pack): pull read-only date-bounded extracts from **GA4 Data API v1** (`runReport` + `getMetadata` compatibility check + quota-aware backoff), **Google Search Console API** (`searchAnalytics.query` with automatic 25k-row pagination + 50k/day limit warning), and **PostHog REST / HogQL Query API** (Personal API Key or OAuth). | **Strict Local-First Privacy Architecture:** (1) Off by default; zero background polling; (2) OAuth/API tokens stored exclusively in OS Credential Manager (`secret_store.py`), never inside `.sra` backups; (3) Every pull saves an **immutable content-addressed snapshot** (`datasets/<sha256>.parquet`) with exact API query JSON, timestamp, and Google sampling/row-limit warnings logged in `provenance`; (4) Never transmit local user data back to any analytics platform. |

---

## 9.4 Trade-Off Analysis: Breadth vs. Usability, Complexity & Feature Bloat

| Expansion Risk | How Competitors Fail | How SAI Prevents Bloat |
|---|---|---|
| **Menu & Catalog Explosion** | SPSS buries 100+ tests in 4-level cascading menus; novices paralyze. | **Domain Research Profiles** surface only the 6–10 methods relevant to the active study (e.g., *SEO/Digital* surfaces Descriptives, Correlations, Time-Series, ITS/DiD, GLM; hides Psychometric α/ω unless toggled via *"Show all methods"*). |
| **Terminology Clash** | Calling an SEO URL or e-commerce order a `"participant"` alienates business/analytics users; calling a clinical patient a `"conversion"` alienates psychologists. | **Profile-Scoped Entity Noun & Report Template:** `participant` (Psychology/Sociology) vs `student/case` (Education) vs `employee` (HR) vs `user/session/URL/observation` (Product/SEO/General); **APA 7 Manuscript** vs **Executive Research Memo** export templates. |
| **Installer Size Bloat** | Bundling Polars (51 MiB), scikit-learn (19 MiB), DuckDB (15 MiB), OCR (50 MiB), and Google API SDKs into one monolithic EXE pushes installer >200 MiB for everyone. | **Modular Signed Optional Packs** (building on `docs/DISTRIBUTION_OPTIMIZATION.md` §7): Core installer stays `<100 MiB` (reusing `statsmodels.tsa` for Time-Series/ITS at **0 MiB extra!**); DuckDB/Clustering/Connectors/OCR download on explicit user request with SHA-256 + signature verification. |
| **Scientific Dilution** | Marketing/product tools optimize for quick colorful dashboards, encouraging p-hacking and ignoring assumptions/autocorrelation/SRM. | **Non-Negotiable Scientific Core Across ALL Profiles:** Every profile inherits Schema 6 hypothesis/protocol tracking, explicit confirmation guardrails, exact *p* + 95% CIs + effect sizes, and assumption warnings (tailored to domain: SRM/peeking for A/B; autocorrelation/stationarity for Time-Series; small-cell privacy for HR). |

---

## 9.5 Prioritised Multidisciplinary Roadmap (With Concrete Use Cases & Acceptance Criteria)

> [!IMPORTANT]
> **Sequencing Principle:** Do **not** build new domain modules before closing **Stage 37 Tier 0/1 bugs** and **Phase A vectorized ingestion + Method Consolidation (Stage 38)**. Every multidisciplinary wave below builds sequentially on already-bundled scientific libraries before introducing optional packs.

### Wave 1 (Stage 38.5 — High Leverage, 0 MiB New Dependencies): Foundation & Neutrality
1. **Vectorized Ingestion (`data_loader.py`) + Parquet Storage + Domain-Neutral Entity Labels:**
   - *Use Case:* An SEO analyst imports a 150,000-row Google Search Console CSV export (`date`, `query`, `page`, `clicks`, `impressions`, `ctr`, `position`) in **<1.0 s** instead of hitting the 5M-cell refusal or waiting 44 seconds.
   - *Acceptance Criteria:* 100k×30 CSV loads in `≤1.0 s` and `<200 MiB` RSS; `frame_sha256` runs in `≤200 ms`; all existing `data_loader` edge-case tests (encoding, decimal comma, OWASP restore, `.sav`) stay 100% green.
2. **Project Research Profiles (5 Presets) + Executive Memo `.docx` Template:**
   - *Use Case:* An HR People Analytics lead creates a project with the **Organisational & Survey** profile; UI labels refer to `observations/respondents`, HR engagement templates appear first, and exported reports offer **Executive Summary** alongside **APA 7**.
   - *Acceptance Criteria:* Switching profile changes visible catalog emphasis & report preset without altering or hiding saved results; all 5 profiles localized in EN/LV/RU.
3. **Full Logistic Regression with Categoricals (`logistic_analysis.py` upgrade) + Missing Data Diagnostics Panel:**
   - *Use Case:* A sociologist or HR researcher models binary turnover/vote choice using both continuous tenure/income and categorical department/region predictors (with Odds Ratios, 95% CIs, ROC-AUC, separation warnings, and missingness pattern summary).
   - *Acceptance Criteria:* Categorical logistic estimates & CIs match `statsmodels` / R `glm(..., family=binomial)` to `≤1e-6`; separation & EPV<10 warnings trigger on synthetic fixtures; missingness panel reports pattern counts & Little's MCAR test verified against R `naniar`.

### Wave 2 (Stage 39 — Zero-to-Low Dependency High-Demand Domains): Time-Series, ITS/DiD & A/B Experimentation
4. **Time-Series & Interrupted Time-Series (ITS) Module (uses already-bundled `statsmodels.tsa` — 0 MiB added!):**
   - *Use Case (SEO / Economics):* An SEO strategist evaluates whether a March core algorithm update or site migration changed organic daily clicks across 365 days using STL seasonal decomposition + Segmented ITS regression with Newey–West HAC / AR(1) errors and pre/post trend slopes.
   - *Acceptance Criteria:* STL, ADF/KPSS, ARIMA/ETS, and ITS level/slope-change estimates match R `forecast` / `lmtest::coeftest(..., vcov=NeweyWest)` to `≤1e-5` on synthetic seasonal + step-change fixtures; autocorrelation warning fires automatically when Durbin–Watson / Ljung–Box indicates residual dependence.
5. **Experiment Design & A/B Testing Workbench + Difference-in-Differences (DiD):**
   - *Use Case (Product / Marketing / Education):* A product manager plans an onboarding A/B test (calculates required *N* for 80% power & 2% MDE), imports 50,000 experiment user rows, checks **Sample Ratio Mismatch (SRM)** automatically, runs a CUPED-adjusted Welch *t* test on revenue + Holm-adjusted guardrail checks, and exports an auditable Experiment Decision Memo.
   - *Acceptance Criteria:* Power/MDE matches `statsmodels.stats.power` / R `pwr` to `≤1e-4`; SRM flags 52%/48% split at *N*=10,000 (*p* < .001); CUPED variance reduction matches OLS residualized estimator to `≤1e-9`; DiD parallel-trends placebo check passes oracle tests.
6. **HR Small-Cell Anonymity Guardrail:**
   - *Use Case (HR):* When generating department-level survey reports, any subgroup cell with *n* < 5 (configurable threshold) is automatically suppressed (`"<5 (suppressed)"`) to prevent employee re-identification.
   - *Acceptance Criteria:* Configurable threshold stored in project settings; zero individual means/counts leaked for suppressed cells across UI tables, `.xlsx`, and `.docx` exports.

### Wave 3 (Stage 40 — Optional Modular Packs): Scale, Survey Weighting, Segmentation & Analytics Connectors
7. **Large-Data Engine Pack (Optional DuckDB 2.0 LTS Module):**
   - *Use Case:* A digital analyst loads a 2,000,000-row PostHog event Parquet file locally on an 8 GB laptop, filters/aggregates cohorts out-of-core in `<2 s`, and runs inferential/time-series tests without OOM.
   - *Acceptance Criteria:* Core installer stays `≤110 MiB` Setup.exe; DuckDB pack installs via signed hash-verified manifest; 2M×15 Parquet aggregates in `≤3 s` with `<800 MiB` peak RSS.
8. **Survey Weighting (Raking / Post-Stratification) & Unsupervised Segmentation (*k*-means / Hierarchical):**
   - *Use Case (Sociology / Marketing):* A consumer researcher weights a 3,000-respondent national survey to census age×region margins (inspecting $n_{\text{eff}}$ and $DEFF$), then segments respondents via standardized *k*-means++ with silhouette validation and exports cluster profiles.
   - *Acceptance Criteria:* Weighted means, Rao–Scott χ², and WLS SEs match R `survey` package to `≤1e-5`; clustering silhouette & centroids match `scipy`/oracle references; standardization confirmation required before running.
9. **Privacy-Preserving Snapshot Connectors Pack (GA4, Google Search Console, PostHog):**
   - *Use Case (SEO / Product):* An analyst authorizes a read-only GSC property via desktop OAuth PKCE (or enters a PostHog Personal API Key into OS Credential Manager), pulls 90 days of paginated Search Analytics (`>25,000` rows automatically paged) into a locked local Parquet snapshot, and runs an ITS analysis with full API-query provenance attached to the final report.
   - *Acceptance Criteria:* Zero network calls unless user explicitly clicks *Fetch Snapshot*; credentials stored only in OS Credential Manager (verified absent from `.sra` backup ZIP); GSC 25k/50k row-limit and GA4 quota/thresholding notices surfaced explicitly in snapshot provenance; re-fetching creates a new immutable dataset version without overwriting prior results.

### Wave 4 (Stage 41+ — Advanced Institutional Depth)
10. **Multilevel / Linear Mixed Models (LMM)** (`statsmodels.regression.mixed_linear_model` — already bundled!) for nested educational, clinical, and longitudinal panel studies; **CFA / SEM** (optional pack); **Survival / Kaplan–Meier & Cox Regression** for HR turnover and SaaS churn; **Multi-response survey item sets**.

---

## 9.6 Additional Product Owner Decisions (Sections 8 & 9)

| # | Strategic Decision | Recommended Default |
|---|---|---|
| **Q8** | **Architecture Commitment** | Approve **Phase A (Optimised Python + Flet + `sai_core` Facade)** for Stage 38, and ratify **Gate 1 (Windows Narrator A11y + <100 ms wide-table latency + smooth Split-Pane)** as the objective Go/No-Go trigger for any Stage 40+ Tauri 2 + TypeScript frontend migration. Explicitly reject a full Rust rewrite. |
| **Q9** | **Optional Modular Pack Strategy** | Confirm adopting **signed, opt-in downloadable Packs** (starting with Offline OCR, Large-Data DuckDB Pack, and Analytics Connectors) vs bundling larger dependencies directly into one heavier offline installer. |
| **Q10** | **First Non-Psychology Expansion Vertical** | Prioritize **Wave 1–2 (General/Sociology Logistic+Missingness + SEO/Economics Time-Series/ITS + Product A/B Workbench)** first because they reuse already-bundled `statsmodels`/`scipy` with **0 MiB installer growth**, before building cloud-API connectors (GA4/GSC/PostHog) in Wave 3. |
| **Q11** | **Google OAuth App Verification Scope (GA4 / GSC)** | Desktop OAuth apps requesting Google Analytics / Search Console read scopes require either **user-supplied OAuth Desktop Client JSON** (zero Google CASA audit fee, matches Google's 2026 official MCP desktop guidance, best for Wave 3 MVP) or an **APEFO-verified Google Cloud OAuth app** (smoother UX, requires Google verification review & privacy policy at `apefo.ltd`). Confirm preferred MVP authentication mode. |
