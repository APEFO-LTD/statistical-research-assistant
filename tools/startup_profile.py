"""Startup profile (SAI Phase 6): how long the launcher takes to show the
start interface, how much memory the process has used by then, and which
heavy libraries it has imported.

    python tools/startup_profile.py [--runs 5] [--interface workspace|classic]
                                    [--open-classic] [--json OUT]

Each run is a fresh Python process that runs ``app.start`` on a page without
a Flet client, the way ``tests/test_app_startup.py`` does: the launcher's
own code path (splash, background import, the start interface), without the
window. Every run is a first start: a new, empty data folder. Times are the
seconds from the launcher module's first line (``app._PROCESS_T0``) to each
phase of ``app.TIMELINE``; the table shows the median of the runs, and the
fastest and slowest in brackets. ``--open-classic`` then opens the classic
interface once, as the first click on *Classic interface* does after a
start, and times it.

These are measurements, not limits: compare runs made on the same computer,
one after the other, with nothing else heavy running. A Windows start also
pays for the Flet client and antivirus scanning; its phases are in each
computer's ``startup.log``.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
HEAVY = ("pandas", "matplotlib", "scipy", "statsmodels", "pingouin", "research_app",
         "interface_layout", "survey_ui", "preparation_ui")

CHILD = r"""
import asyncio, json, sys
from types import SimpleNamespace
sys.path.insert(0, {root!r})


class _Window(SimpleNamespace):
    async def center(self):
        return None


class FakePage:
    def __init__(self):
        self.controls, self.services, self.overlay = [], [], []
        self.window, self.web, self.width, self.height = _Window(), False, 1280, 800
        self._services = SimpleNamespace(register_service=lambda service: None,
                                         unregister_services=lambda: None)

    def add(self, *controls):
        self.controls.extend(controls)

    def update(self):
        pass


import app
from flet.controls.context import _context_page

page = FakePage()
token = _context_page.set(page)
asyncio.run(app.start(page))


def peak_mib():
    # The peak resident memory: Linux reports KiB, macOS bytes; Windows has
    # no resource module (None).
    try:
        import resource
    except ImportError:
        return None
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(peak / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)


peak = peak_mib()
heavy = [name for name in {heavy!r} if name in sys.modules]
classic = None
if {open_classic!r} and app.TIMELINE.outcome == "ok":
    import time
    from workspace_shell import active_app

    workspace = active_app()
    started = time.perf_counter()
    opened = asyncio.run(workspace.bridge.load_classic()) if workspace.bridge.load_classic else None
    classic = {{"opened": opened, "seconds": round(time.perf_counter() - started, 3),
                "peak_rss_mib": peak_mib()}}
_context_page.reset(token)
print("STARTUP-PROFILE " + json.dumps({{
    "outcome": app.TIMELINE.outcome, "error": app.TIMELINE.error,
    "phases": app.TIMELINE.phases,
    "peak_rss_mib": peak,
    "heavy": heavy,
    "interface": app._smoke_summary(page)["interface"],
    "classic_first_open": classic,
}}))
"""


def run_once(interface: str, open_classic: bool = False) -> dict:
    with tempfile.TemporaryDirectory(prefix="sai-startup-") as folder:
        env = {**os.environ, "SRA_DATA_DIR": str(Path(folder) / "data"),
               "SRA_LOG_DIR": folder, "SRA_UI": interface, "SRA_STARTUP_SMOKE": "",
               "SRA_OCR_SELFTEST": "", "SRA_ANALYSIS_SELFTEST": "", "MPLBACKEND": "Agg",
               "PYTHONUTF8": "1"}
        result = subprocess.run(
            [sys.executable, "-c", CHILD.format(root=str(ROOT), heavy=HEAVY,
                                                open_classic=open_classic)],
            cwd=folder, env=env, capture_output=True, text=True, timeout=600)
    for line in result.stdout.splitlines():
        if line.startswith("STARTUP-PROFILE "):
            return json.loads(line.split(" ", 1)[1])
    raise RuntimeError(f"no profile (exit {result.returncode}): {result.stderr[-2000:]}")


def summarize(runs: list[dict]) -> dict:
    names: list[str] = []
    for run in runs:
        for name, _ in run["phases"]:
            if name not in names:
                names.append(name)
    phases = {}
    for name in names:
        values = [dict(run["phases"])[name] for run in runs if name in dict(run["phases"])]
        phases[name] = {"median": round(statistics.median(values), 3),
                        "min": min(values), "max": max(values), "runs": len(values)}
    rss = [run["peak_rss_mib"] for run in runs if run["peak_rss_mib"] is not None]
    opened = [run["classic_first_open"] for run in runs if run.get("classic_first_open")]
    first_open = None
    if opened:
        seconds = [item["seconds"] for item in opened]
        first_open = {"opened": sorted({item["opened"] for item in opened}, key=str),
                      "median": round(statistics.median(seconds), 3),
                      "min": min(seconds), "max": max(seconds)}
    return {"runs": len(runs), "phases": phases, "classic_first_open": first_open,
            "peak_rss_mib": ({"median": statistics.median(rss), "min": min(rss), "max": max(rss)}
                             if rss else None),
            "heavy": sorted({name for run in runs for name in run["heavy"]}),
            "interfaces": sorted({run["interface"] for run in runs}),
            "outcomes": sorted({run["outcome"] for run in runs})}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--interface", choices=("workspace", "classic"), default="workspace")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--open-classic", action="store_true",
                        help="then open the classic interface once (its first open: "
                             "imported and built beside the workspace)")
    args = parser.parse_args(argv)
    runs = [run_once("" if args.interface == "workspace" else "classic", args.open_classic)
            for _ in range(args.runs)]
    summary = summarize(runs)
    print(f"start interface: {', '.join(summary['interfaces'])}; outcome: "
          f"{', '.join(summary['outcomes'])}; {summary['runs']} runs (median [min–max])")
    print("| phase | seconds |")
    print("|---|---:|")
    for name, value in summary["phases"].items():
        print(f"| {name} | {value['median']:.3f} [{value['min']:.3f}–{value['max']:.3f}] |")
    rss = summary["peak_rss_mib"]
    if rss is not None:
        print(f"peak resident memory: {rss['median']} MiB [{rss['min']}–{rss['max']}]")
    print(f"heavy modules imported by then: {', '.join(summary['heavy']) or 'none'}")
    first = summary["classic_first_open"]
    if first is not None:
        print(f"first open of the classic interface: {first['median']:.3f} s "
              f"[{first['min']:.3f}–{first['max']:.3f}]; opened: {first['opened']}")
    if args.json:
        args.json.write_text(json.dumps({"summary": summary, "runs": runs}, indent=1),
                             encoding="utf-8")
    first = summary["classic_first_open"]
    opened_ok = first is None or first["opened"] in ([True], [None])
    return 0 if summary["outcomes"] == ["ok"] and opened_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
