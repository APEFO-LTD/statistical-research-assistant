"""macOS CI: does the program open a window of its own on a Mac and draw itself?

    python tools/check_macos_app.py source OUT_DIR                # python app.py
    python tools/check_macos_app.py build/macos/Program.app OUT_DIR

This looks at the program itself in a native window. It is not a page in a
browser engine: that is tests/test_page_ways.py and tools/workspace_state_checks.py.
From source the window belongs to the toolkit's client; packaged it belongs to
the program. The system says which windows are on the screen (Quartz Window
Services), its own tool takes the picture, and the program writes what stands
in the window (``SRA_STARTUP_SMOKE``, the same switch as on Windows).

**Nothing is pressed.** That the program starts on a Mac, shows its workspace
and calculates (``SRA_ANALYSIS_SELFTEST``) is all that is shown here; the
journeys through it run on Windows only (tools/windows_gui_e2e.py). No package
for a Mac is offered.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from check_gui_startup import frame_stats, interface_errors  # noqa: E402

LEAST = (600, 400)          # points: smaller ones are panels, not the program
FRAMEWORKS = "/System/Library/Frameworks/{0}.framework/{0}"


def on_screen() -> list[dict]:
    """Every window that is on the screen now, as the system lists them."""
    graphics, foundation = (ctypes.CDLL(FRAMEWORKS.format(name)) for name in ("CoreGraphics", "CoreFoundation"))
    graphics.CGWindowListCopyWindowInfo.restype = ctypes.c_void_p
    graphics.CGWindowListCopyWindowInfo.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
    foundation.CFPropertyListCreateData.restype = ctypes.c_void_p
    foundation.CFPropertyListCreateData.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_ulong, ctypes.c_void_p]
    foundation.CFDataGetLength.restype, foundation.CFDataGetLength.argtypes = ctypes.c_long, [ctypes.c_void_p]
    foundation.CFDataGetBytePtr.restype, foundation.CFDataGetBytePtr.argtypes = ctypes.c_void_p, [ctypes.c_void_p]
    foundation.CFRelease.argtypes = [ctypes.c_void_p]
    listed = graphics.CGWindowListCopyWindowInfo(1 | 16, 0)              # on the screen, without the desktop
    if not listed:
        return []
    data = foundation.CFPropertyListCreateData(None, listed, 200, 0, None)        # a binary property list
    try:
        found = plistlib.loads(ctypes.string_at(foundation.CFDataGetBytePtr(data), foundation.CFDataGetLength(data)))
    finally:
        foundation.CFRelease(data)
        foundation.CFRelease(listed)
    return [{"id": one["kCGWindowNumber"], "owner": one.get("kCGWindowOwnerName", ""), "pid": one["kCGWindowOwnerPID"],
             "title": one.get("kCGWindowName", ""), "layer": one.get("kCGWindowLayer", 0),
             "width": int(one["kCGWindowBounds"]["Width"]), "height": int(one["kCGWindowBounds"]["Height"])} for one in found]


def of_the_program(before: list[dict], now: list[dict]) -> dict | None:
    """The largest ordinary window that was not there before the start."""
    known = {one["id"] for one in before}
    new = [one for one in now if one["id"] not in known and one["layer"] == 0
           and one["width"] >= LEAST[0] and one["height"] >= LEAST[1]]
    return max(new, key=lambda one: one["width"] * one["height"], default=None)


def picture(window: dict, path: Path):
    """The window as the system draws it, or None: it can refuse."""
    from PIL import Image

    subprocess.run(["/usr/sbin/screencapture", "-x", "-o", f"-l{window['id']}", str(path)], timeout=30, check=False)
    if not path.exists():
        return None
    with Image.open(path) as image:
        return image.convert("RGB").copy()


def errors(smoke: dict, window: dict | None, stats: tuple | None, exit_code: int | None, waited: float) -> list[str]:
    """What is wrong with a start, in words; empty when it is right."""
    found = []
    if not smoke:
        found.append(f"the program said nothing within {waited:.0f} s (exit code {exit_code})")
    else:
        if smoke.get("outcome") != "ok":
            found.append(f"startup outcome: {smoke.get('outcome')}: {(smoke.get('error') or '')[-400:]}")
        found += interface_errors(smoke, "workspace")
        if smoke.get("splash_present") or smoke.get("failure_present"):
            found.append("the startup screen or a failure is still on the screen")
    if window is None:
        found.append("no window of the program came onto the screen")
    if stats is None:
        found.append("the system gave no picture of the window")
    elif stats[0] > .5 or stats[1] < 150:
        found.append(f"the window is not the light interface (dark {stats[0]:.2f}, mean {stats[1]:.0f})")
    return found


def command(what: str) -> list[str]:
    if what == "source":
        return [sys.executable, str(ROOT / "app.py")]
    programs = [path for path in (Path(what) / "Contents" / "MacOS").iterdir() if os.access(path, os.X_OK)]
    if len(programs) != 1:
        raise SystemExit(f"programs in {what}: {[path.name for path in programs]}")
    return [str(programs[0])]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("what", help="'source', or the folder of a packaged program (.app)")
    parser.add_argument("out", type=Path)
    parser.add_argument("--timeout", type=float, default=240)
    options = parser.parse_args(argv)
    if sys.platform != "darwin":
        print("This check needs a Mac.")
        return 2
    options.out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="sra-mac-"))
    told = work / "startup.json"
    environment = {**os.environ, "SRA_STARTUP_SMOKE": str(told), "SRA_STARTUP_SMOKE_HOLD": "20",
                   "SRA_LOG_DIR": str(work / "logs"), "SRA_DATA_DIR": str(work / "data")}
    if options.what != "source":            # neither Python nor anything else of the machine
        environment = {key: value for key, value in environment.items() if key in ("HOME", "TMPDIR", "USER", "LANG") or key.startswith("SRA_")}
        environment["PATH"] = "/usr/bin:/bin:/usr/sbin:/sbin"
    before, started = on_screen(), time.monotonic()
    log = open(options.out / "program.log", "w+", encoding="utf-8")
    program = subprocess.Popen(command(options.what), cwd=ROOT, env=environment, stdout=log, stderr=log)
    window, seen_after, ready_after, stats, titles = None, None, None, None, set()
    try:
        while time.monotonic() - started < options.timeout:
            now = time.monotonic() - started
            window = of_the_program(before, on_screen()) or window
            if window:
                seen_after = now if seen_after is None else seen_after
                titles.add(window["title"])
            if told.exists() and ready_after is None:
                ready_after = now
            if ready_after is not None and now - ready_after > 4 or program.poll() is not None and not told.exists():
                break
            time.sleep(.5)
        if window:
            image = picture(window, options.out / "window.png")
            stats = frame_stats(image) if image is not None else None
    finally:
        program.kill()
        if window:
            subprocess.run(["/bin/kill", str(window["pid"])], check=False, capture_output=True)
        log.close()
    smoke = json.loads(told.read_text(encoding="utf-8")) if told.exists() else {}
    wrong = errors(smoke, window, stats, program.poll(), options.timeout)
    verdict = {"ok": not wrong, "errors": wrong, "what": options.what, "window": window, "titles": sorted(titles),
               "window_after_s": seen_after and round(seen_after, 1), "ready_after_s": ready_after and round(ready_after, 1),
               "dark_and_mean": stats and [round(value, 2) for value in stats], "program": smoke}
    (options.out / "result.json").write_text(json.dumps(verdict, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({key: value for key, value in verdict.items() if key != "program"}, indent=1, ensure_ascii=False))
    if wrong:
        print((options.out / "program.log").read_text(encoding="utf-8")[-3000:])
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
