# SAI — Stage 37 Empirical Architecture & Performance Benchmarks

This directory preserves the standalone, read-only benchmark script and raw measurement outputs supporting **Section 8** of [`architecture_and_multidisciplinary_strategy.md`](../architecture_and_multidisciplinary_strategy.md).

## Contents

- [`run_stage37_benchmarks.py`](./run_stage37_benchmarks.py) — Standalone, read-only Python script reproducing all four empirical measurement suites against the Stage 37 integration baseline (`claude/stage37-integration` @ `fb00e61`) without modifying repository files or user data.
- [`raw_results_fb00e61.json`](./raw_results_fb00e61.json) — Raw structured JSON output from running `run_stage37_benchmarks.py --suite all` in the hash-locked Python 3.12.16 environment on commit `fb00e61`.

## Benchmark Suites

| Suite | CLI Flag | What It Measures | Corresponding Audit Section |
|---|---|---|---|
| **AST Coupling Audit** | `--suite ast` | Parses all top-level `.py` files via Python's `ast` module; separates pure-Python scientific core vs. Workspace Flet UI vs. Legacy Classic UI and checks for any reverse imports from core modules into Flet UI modules. | §8.1.A |
| **Cold Import & Peak RSS** | `--suite imports` | Spawns isolated fresh Python subprocesses importing `flet`, `numpy`, `pyreadstat`, `pandas`, `workspace_shell`, `matplotlib.pyplot`, `scipy.stats`, `statsmodels.api`, and `research_app`, recording wall-clock import time (ms) and Linux `VmHWM` peak RSS (MiB). | §8.1.B |
| **Synthetic Dataset Scaling** | `--suite scaling` | Generates deterministic synthetic mixed numeric + categorical CSV fixtures (`seed=37066`) at `180×98`, `10,000×80`, `100,000×30`, and `500,000×15` and times `data_loader.load_dataset_with_report`, `project_store.frame_sha256`, `workspace_state.build_dictionary`, `variable_tables.describe_many` (12 cols), `variable_tables.correlation_table` (8×8 Pearson), `linear_model.fit_linear_model` (OLS + 3-level factor + diagnostics), and `process_models.fit_process` (Model 4 mediation). On `100,000×30`, `B=500` is directly measured (multiply by 10× for the `B=5,000` estimate); on `500,000×15`, the `5M`-cell cap `ValueError` in `data_loader.py` is captured directly. | §8.1.C |
| **Flet Render & Diff Latency** | `--suite flet` | Uses the repository's real `tests/workspace_harness.py` (`FletTree` running Flet 1.1.2's `ObjectPatch.from_diff` + MessagePack encoder) to measure `DataPage` initial navigation and 5-run median `app.render()` latency at `13`, `98`, and `300` columns. | §8.1.D |

## Reproduction Instructions

1. Check out the verified Stage 37 integration commit (`fb00e61`) or this documentation branch.
2. Create a Python 3.12 virtual environment and install the hash-locked **development** lock `requirements-dev.txt` (the environment of the repository's tests; the `flet` suite imports `tests/workspace_harness.py`):

   ```bash
   python3.12 -m venv .venv-bench
   .venv-bench/bin/pip install --require-hashes -r requirements-dev.txt
   ```

3. Run all suites (expected runtime: ~90–140 seconds on a 4-vCPU Linux x64 machine due to pure-Python CSV parsing on `100,000×30` and `B=500` bootstrap):

   ```bash
   .venv-bench/bin/python docs/product/sai/benchmarks/run_stage37_benchmarks.py --suite all
   ```

   Or run any single suite individually:

   ```bash
   .venv-bench/bin/python docs/product/sai/benchmarks/run_stage37_benchmarks.py --suite ast
   .venv-bench/bin/python docs/product/sai/benchmarks/run_stage37_benchmarks.py --suite imports
   .venv-bench/bin/python docs/product/sai/benchmarks/run_stage37_benchmarks.py --suite scaling
   .venv-bench/bin/python docs/product/sai/benchmarks/run_stage37_benchmarks.py --suite flet
   ```

## Measurement Disclosures & Variance Notes

- **Original audit measurements vs. verification rerun:** The tables in [`architecture_and_multidisciplinary_strategy.md`](../architecture_and_multidisciplinary_strategy.md) §8.1 record the exact measurements collected during the original audit pass on `fb00e61` (Linux x64, 4 vCPU, Python 3.12.16, 42 hash-locked runtime pins). [`raw_results_fb00e61.json`](./raw_results_fb00e61.json) captures a fresh end-to-end verification run of `run_stage37_benchmarks.py` on the same `fb00e61` codebase; deterministic structural counts (`ast_coupling`: 161 modules, 81,646 LOC, 131 core modules, 0 leaks) match identically, while wall-clock timings naturally exhibit modest run-to-run CPU variance (~5–15%) while confirming the exact same architectural bottlenecks and orders of magnitude.
- **OS scope:** Timings and `VmHWM` peak RSS measurements were captured on Linux x64. Windows desktop cold-start and installer footprint figures cited in §8.1.E come from the repository's existing CI audit documentation (`docs/DISTRIBUTION_OPTIMIZATION.md` and `docs/STAGE368_BUILD_LOCK.md`) and were not directly measured on a Windows machine in this environment.

## Phase 0 corrections (2026-12-21)

See [`../IMPLEMENTATION_DECISIONS.md`](../IMPLEMENTATION_DECISIONS.md) D8:
- **Generated data.** The scaling suite generates its own tables: `_generate_synthetic_csv`, seed 37066, columns `x`, `m`, `y`, `group_cat` and `v_###`. Its "180×98" is therefore not the Stage 37 master fixture (`tests/fixtures/stage37/generate_master_fixture.py`). Compare only runs that used the same generator.
- **Separate numbers:**
  - Linux import timings and `VmHWM`;
  - headless UI timings: the harness diffs and encodes the control tree with Flet's code, but nothing is rendered;
  - installed Windows performance, which comes only from the Windows CI tools.
- **Before/after comparisons** are valid only on the same machine with the same fixtures and configuration.
