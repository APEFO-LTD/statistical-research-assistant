#!/usr/bin/env python3
"""Reproducible, read-only Stage 37 architecture & performance benchmark suite.

Measures four empirical suites against the Stage 37 integration baseline
(commit fb00e61, hash-locked Python 3.12 runtime) without modifying repository
files or user data:

  1. ast     -- AST coupling audit across top-level Python modules
  2. imports -- Fresh-subprocess cold import wall-clock time and peak RSS
  3. scaling -- Synthetic CSV ingestion, SHA-256 hashing, dictionary build,
                descriptives, correlations, linear model, and mediation timing
                across 180x98, 10,000x80, 100,000x30, and 500,000x15 shapes
  4. flet    -- Headless Flet 1.1.2 ObjectPatch + MessagePack render latency
                on DataPage at 13, 98, and 300 columns

Usage (from repository root with the Stage 37 locked venv active):
    python docs/product/sai/benchmarks/run_stage37_benchmarks.py --suite all
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[4]
CLASSIC_UI_MODULES = {"research_app", "survey_ui", "interface_layout", "preparation_ui"}


def _read_rss_mib() -> float:
    """Return current or peak RSS in MiB (Linux /proc/self/status or ru_maxrss)."""
    status_path = Path("/proc/self/status")
    if status_path.exists():
        for line in status_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) / 1024.0
    try:
        import resource

        ru = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return (ru / (1024.0 * 1024.0)) if sys.platform == "darwin" else (ru / 1024.0)
    except Exception:
        return 0.0


def suite_ast(repo_root: Path) -> dict[str, Any]:
    """Suite A: AST inspection of UI vs. pure-Python core coupling."""
    py_files = sorted(repo_root.glob("*.py"))
    mod_imports: dict[str, set[str]] = {}
    mod_loc: dict[str, int] = {}

    for path in py_files:
        name = path.stem
        src = path.read_text(encoding="utf-8", errors="replace")
        mod_loc[name] = len(src.splitlines())
        tree = ast.parse(src, filename=str(path))
        imports: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0])
        mod_imports[name] = imports

    flet_mods = {m for m, imps in mod_imports.items() if "flet" in imps}
    classic_mods = flet_mods & CLASSIC_UI_MODULES
    workspace_mods = flet_mods - CLASSIC_UI_MODULES
    core_mods = set(mod_imports) - flet_mods

    # Check reverse leaks: does any non-Flet core module import a Flet UI module?
    leaks = {
        m: sorted(mod_imports[m] & flet_mods)
        for m in sorted(core_mods)
        if mod_imports[m] & flet_mods
    }
    workspace_pandas = sorted(m for m in workspace_mods if "pandas" in mod_imports[m])

    return {
        "total_modules": len(mod_imports),
        "total_loc": sum(mod_loc.values()),
        "core_modules": len(core_mods),
        "core_loc": sum(mod_loc[m] for m in core_mods),
        "workspace_ui_modules": len(workspace_mods),
        "workspace_ui_loc": sum(mod_loc[m] for m in workspace_mods),
        "classic_ui_modules": len(classic_mods),
        "classic_ui_loc": sum(mod_loc[m] for m in classic_mods),
        "core_to_ui_leaks": leaks,
        "workspace_modules_importing_pandas": workspace_pandas,
    }


def suite_imports(repo_root: Path) -> list[dict[str, Any]]:
    """Suite B: Fresh-subprocess cold import wall-clock time and peak RSS."""
    targets = [
        "flet",
        "numpy",
        "pyreadstat",
        "pandas",
        "workspace_shell",
        "matplotlib.pyplot",
        "scipy.stats",
        "statsmodels.api",
        "research_app",
    ]
    probe = (
        "import importlib, json, sys, time, pathlib\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "t0 = time.perf_counter()\n"
        "importlib.import_module(sys.argv[2])\n"
        "dt = (time.perf_counter() - t0) * 1000.0\n"
        "rss = 0.0\n"
        "p = pathlib.Path('/proc/self/status')\n"
        "if p.exists():\n"
        "    for line in p.read_text().splitlines():\n"
        "        if line.startswith('VmHWM:'):\n"
        "            rss = int(line.split()[1]) / 1024.0\n"
        "print(json.dumps({'module': sys.argv[2], 'wall_ms': round(dt, 1), 'peak_rss_mib': round(rss, 1)}))\n"
    )
    results: list[dict[str, Any]] = []
    for mod in targets:
        proc = subprocess.run(
            [sys.executable, "-c", probe, str(repo_root), mod],
            capture_output=True,
            text=True,
            check=True,
        )
        line = proc.stdout.strip().splitlines()[-1]
        results.append(json.loads(line))
    return results


def _generate_synthetic_csv(path: Path, n_rows: int, n_cols: int, seed: int = 37066) -> None:
    """Create a realistic synthetic mixed numeric + categorical CSV dataset."""
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(seed)
    data: dict[str, Any] = {
        "group_cat": rng.choice(["A", "B", "C"], size=n_rows),
    }
    x = rng.normal(0.0, 1.0, size=n_rows)
    m = 0.45 * x + rng.normal(0.0, 0.85, size=n_rows)
    y = 0.25 * x + 0.40 * m + rng.normal(0.0, 0.85, size=n_rows)
    data["x_pred"] = np.round(x, 4)
    data["m_med"] = np.round(m, 4)
    data["y_out"] = np.round(y, 4)
    for i in range(4, n_cols):
        data[f"v_{i:03d}"] = np.round(rng.normal(50.0, 10.0, size=n_rows), 3)
    pd.DataFrame(data).to_csv(path, index=False)


def _run_single_scaling_profile(repo_root: Path, n_rows: int, n_cols: int, med_b: int) -> dict[str, Any]:
    """Run one scaling shape in an isolated subprocess for clean RSS measurement."""
    worker = r"""
import json, pathlib, sys, tempfile, time
import numpy as np
import pandas as pd

repo_root = pathlib.Path(sys.argv[1])
n_rows = int(sys.argv[2])
n_cols = int(sys.argv[3])
med_b = int(sys.argv[4])
sys.path.insert(0, str(repo_root))

import data_loader, linear_model, process_models, project_store, variable_tables, workspace_state

def rss_mib():
    p = pathlib.Path('/proc/self/status')
    if p.exists():
        for line in p.read_text().splitlines():
            if line.startswith('VmHWM:'):
                return round(int(line.split()[1]) / 1024.0, 1)
    return 0.0

rng = np.random.default_rng(37066)
data = {'group_cat': rng.choice(['A', 'B', 'C'], size=n_rows)}
x = rng.normal(0.0, 1.0, size=n_rows)
m = 0.45 * x + rng.normal(0.0, 0.85, size=n_rows)
y = 0.25 * x + 0.40 * m + rng.normal(0.0, 0.85, size=n_rows)
data['x_pred'] = np.round(x, 4)
data['m_med'] = np.round(m, 4)
data['y_out'] = np.round(y, 4)
for i in range(4, n_cols):
    data[f'v_{i:03d}'] = np.round(rng.normal(50.0, 10.0, size=n_rows), 3)
df_gen = pd.DataFrame(data)

out = {
    'shape': f'{n_rows}x{n_cols}',
    'rows': n_rows,
    'cols': n_cols,
    'df_ram_mb': round(df_gen.memory_usage(deep=True).sum() / (1024 * 1024), 2),
}

with tempfile.TemporaryDirectory() as td:
    csv_path = pathlib.Path(td) / 'synthetic.csv'
    df_gen.to_csv(csv_path, index=False)
    out['csv_mb'] = round(csv_path.stat().st_size / (1024 * 1024), 2)

    t0 = time.perf_counter()
    try:
        df, _report = data_loader.load_dataset_with_report(csv_path)
        out['load_ms'] = round((time.perf_counter() - t0) * 1000.0, 1)
    except Exception as exc:
        out['load_error'] = f'{type(exc).__name__}: {exc}'
        df = df_gen

    t0 = time.perf_counter()
    _h = project_store.frame_sha256(df)
    out['hash_ms'] = round((time.perf_counter() - t0) * 1000.0, 1)

    if 'load_error' not in out:
        t0 = time.perf_counter()
        _d = workspace_state.build_dictionary(df)
        out['build_dict_ms'] = round((time.perf_counter() - t0) * 1000.0, 1)

        num_cols = [c for c in df.columns if c != 'group_cat']
        t0 = time.perf_counter()
        variable_tables.describe_many(df, num_cols[:12])
        out['describe12_ms'] = round((time.perf_counter() - t0) * 1000.0, 1)

        t0 = time.perf_counter()
        variable_tables.correlation_table(df, num_cols[:8], method='pearson', pearson_confirmed=True)
        out['corr8_ms'] = round((time.perf_counter() - t0) * 1000.0, 1)

        t0 = time.perf_counter()
        linear_model.fit_linear_model(
            df,
            linear_model.LinearSpec(
                outcome='y_out',
                predictors=('x_pred', 'm_med', 'v_004'),
                factors=('group_cat',),
            ),
        )
        out['linear_model_ms'] = round((time.perf_counter() - t0) * 1000.0, 1)

        t0 = time.perf_counter()
        process_models.fit_process(
            df,
            process_models.ProcessSpec(
                model='4',
                x='x_pred',
                y='y_out',
                mediators=('m_med',),
                resamples=med_b,
                seed=37066,
            ),
        )
        out[f'mediation_m4_b{med_b}_ms'] = round((time.perf_counter() - t0) * 1000.0, 1)

    out['peak_rss_mib'] = rss_mib()

print(json.dumps(out))
"""
    proc = subprocess.run(
        [sys.executable, "-c", worker, str(repo_root), str(n_rows), str(n_cols), str(med_b)],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout.strip().splitlines()[-1])


def suite_scaling(repo_root: Path) -> list[dict[str, Any]]:
    """Suite C: Synthetic dataset scaling across 4 representative profiles."""
    profiles = [
        (180, 98, 5000),
        (10_000, 80, 5000),
        (100_000, 30, 500),  # B=500 directly measured; 10x gives B=5,000 estimate
        (500_000, 15, 0),    # Expected to trigger 5M-cell cap in data_loader.py
    ]
    return [_run_single_scaling_profile(repo_root, r, c, b) for r, c, b in profiles]


def suite_flet(repo_root: Path) -> list[dict[str, Any]]:
    """Suite D: Flet 1.1.2 ObjectPatch + MessagePack render latency on DataPage."""
    worker = r"""
import json, pathlib, statistics, sys, tempfile, time
import numpy as np
import pandas as pd

repo_root = pathlib.Path(sys.argv[1])
n_cols = int(sys.argv[2])
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(repo_root / 'tests'))

import workspace_harness

rng = np.random.default_rng(37066)
df = pd.DataFrame({f'var_{i:03d}': np.round(rng.normal(0, 1, size=120), 3) for i in range(n_cols)})

with tempfile.TemporaryDirectory() as td:
    td_path = pathlib.Path(td)
    csv_path = td_path / f'wide_{n_cols}.csv'
    df.to_csv(csv_path, index=False)

    ws = workspace_harness.Workspace(width=1440, root=td_path / 'projects')
    try:
        ws.app.session.set_dataset(df, f'wide_{n_cols}.csv')
        t0 = time.perf_counter()
        ws.app.navigate('data')
        first_nav_ms = (time.perf_counter() - t0) * 1000.0

        samples = []
        for _ in range(5):
            t0 = time.perf_counter()
            ws.app.render()
            samples.append((time.perf_counter() - t0) * 1000.0)

        out = {
            'columns': n_cols,
            'mounted_controls': len(ws.controls()),
            'first_nav_ms': round(first_nav_ms, 1),
            'median_rerender_ms': round(statistics.median(samples), 1),
            'samples_ms': [round(x, 1) for x in samples],
        }
    finally:
        ws.close()

print(json.dumps(out))
"""
    results: list[dict[str, Any]] = []
    for n_cols in (13, 98, 300):
        proc = subprocess.run(
            [sys.executable, "-c", worker, str(repo_root), str(n_cols)],
            capture_output=True,
            text=True,
            check=True,
        )
        results.append(json.loads(proc.stdout.strip().splitlines()[-1]))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 37 SAI architecture benchmark suite")
    parser.add_argument(
        "--suite",
        choices=("all", "ast", "imports", "scaling", "flet"),
        default="all",
        help="Which benchmark suite to run",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=REPO_ROOT,
        help="Path to repository root (defaults to auto-detected repo root)",
    )
    args = parser.parse_args()

    commit = subprocess.check_output(
        ["git", "-C", str(args.repo_root), "rev-parse", "--short", "HEAD"],
        text=True,
    ).strip()

    report: dict[str, Any] = {
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "cpu_count": os.cpu_count(),
            "git_head": commit,
            "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
    }

    if args.suite in ("all", "ast"):
        report["ast_coupling"] = suite_ast(args.repo_root)
    if args.suite in ("all", "imports"):
        report["cold_imports"] = suite_imports(args.repo_root)
    if args.suite in ("all", "scaling"):
        report["dataset_scaling"] = suite_scaling(args.repo_root)
    if args.suite in ("all", "flet"):
        report["flet_render_latency"] = suite_flet(args.repo_root)

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
