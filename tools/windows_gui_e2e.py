"""Windows: end-to-end journeys on the packaged application (Stage 34.5).

    python tools/windows_gui_e2e.py path\\to\\StatisticalResearchAssistant.exe OUT_DIR

Drives the distributed executable the way a researcher does: real mouse
clicks and key presses on the controls that Windows UI Automation exposes
(Flutter's accessibility tree), the native Open and Save dialogs, and a
real restart of the application. Nothing is mocked: files are chosen in
the system dialogs, written by the application and then opened and checked
here. Numbers in the exported reports are compared with the validated
engine run in this process on the same data.

Journeys (synthetic data only; see JOURNEYS):

* project-a      create project A, open a CSV in the Open dialog, confirm
                 levels, run ANCOVA, save Word/PNG/TXT and the combined
                 report, back up the project (.sra), restart, reopen A and
                 save Word again from the restored result
* project-b      create project B, open other data, switch A ↔ B, check
                 that each shows only its own data and results
* import-30      import a 30-item questionnaire whose items are an image
                 and whose text layer holds a bibliography and a shared
                 response matrix (local OCR), review, create the draft
* review-120     import a 120-item form and review several items: the
                 list must not jump and typing must keep the focus
* responses      publish a questionnaire, collect responses in its form,
                 analyze them as an explicitly named dataset, export CSV +
                 codebook, and return to the original dataset
* import-cope-docx
                 a Word document with two unnumbered 60-item table forms:
                 both shown, the situational one chosen, its own answer
                 options reviewed, 60 items, a draft of exactly 60
* import-scan-lv a scanned Latvian 52-item table: the scan is detected,
                 read with local OCR in Latvian, its legend offered as one
                 documented scale, a draft of exactly 52
* stage36-tasks  eight correlations in one batch, back to the task and run
                 again, each research step opens itself, restart
* stage36-charts eight scales by UCLA_Level in one Kruskal–Wallis batch,
                 Chart Studio (type, layout, title), image clipboard, PNG/SVG,
                 the view for the report, restart
* stage36-groups three quantile groups of UCLA previewed and created, the
                 existing UCLA_Level offered, the batch by the new groups
* stage36-report the batch and a description into one Word report; no
                 reliability coefficient from totals (D5)
* import-damaged a damaged PDF while a document is under review: refused
                 with its reason, the review kept
* import-gap     (D50) a form in which two items have no number: each gap is
                 named with what the source has there, the items are added,
                 and the draft holds all 28 in the order of the source
* import-parts   (D51) questions about the respondent, then a form numbered
                 from 1 again and a line of thanks numbered 21: two forms, the
                 next item in sight with Alt+Down nine times, the line left out,
                 put back and left out, the draft without it
* import-whole   (D52) questions about the respondent, a scale and questions
                 about the day, each numbered from 1: taken together, every
                 question in sight with Alt+Down from the first part to the
                 last, one draft of three pages with the headings of the parts
* blocked-design a quantitative group variable refused in words
* psychometrics  (Stage 36.8, spec F) the scale check of an item-level
                 scale: α, ω and the α-if-item-deleted table on screen,
                 checked against numpy α computed here; the TXT report; no
                 coefficient from totals
* import-resume  (Stage 36.8, spec E) local OCR cancelled while it reads,
                 read again, one item checked, restart, the same PDF brings
                 the saved review back
* negative-paths (Stage 36.8) saving into a read-only folder and over a
                 read-only file refused in words; the AI assistant without a
                 provider; an AI permission allowed and revoked
* confirmations  (review K1, spec B) other outcomes after a run keep the
                 design confirmation and clear the data one; nothing runs
                 until it is given again; another group clears both
* report-composition
                 (review K2, spec G) report order, a note, a reviewed check,
                 title, a section left out and Latvian, kept over a restart
                 and in the Word report; none of it in a second project
* stage37-hypothesis
                 (Stage 37.0b, AC-16) a typed question, H1 and a saved plan;
                 the analysis created for H1 and run; its check acknowledged
                 with a reason; "Tests H1"; the hypothesis rows in the Word
                 report; restart: plan, records, snapshot and report rows
                 back; a priority change without a reason refused; the
                 protocol records read from the database, never fewer
* export-data    (Stage 37, #67) the synthetic 180-case master fixture
                 exported from the Data page's Export card as .xlsx, .sav
                 and .csv through the Save dialog; each file read here with
                 openpyxl, pyreadstat or pandas and compared cell by cell;
                 the last format remembered in the settings file
* research-library
                 (Stage 37.3, #69) a project's research library: a synthetic
                 PDF added in the Open dialog, searched offline, the cited
                 page opened in the page viewer, the document removed with
                 one action, the search then finds nothing; checked on disk
* startup-workspace
                 (Stage 37, #68) the program starts in the research workspace
                 without SRA_UI; the classic interface is one click away and
                 back; chosen as the start interface it opens at the next
                 start, and the choice is kept in the settings file
* settings-language
                 (Stage 37, #68) an earlier version's Russian preference
                 survives the upgrade (the program starts in Russian, the top
                 bar offers EN and LV only, Settings show Russian); LV in the
                 top bar, restart, Latvian; text size 125 % on screen
* variable-picker
                 (Stage 37, Issue #68, review UX-3) the 98-column master
                 fixture: variables not offered as items are named with the
                 reason; 20 items chosen by their name group in one action;
                 α as numpy computes it; Repeat with changes: a new task,
                 nothing confirmed; one item found by typing and left out
                 with Tab and Space; α of 19 items; the first task unchanged
* given-out      (D56B) a published version as a file for participants: the key
                 and its copy, what participants are told, files that come
                 back, a lost key; Windows keeps the key
* care-of-answers
                 (D56C) after given-out: a response is taken back with the
                 code of its receipt, out of the questionnaire and the project;
                 the end of the study takes the rest and the key
* questionnaire-look
                 (D57) the view Appearance: way, theme, the live preview in the
                 browser of the computer, a theme as a file, after a restart

The program starts as a researcher starts it: no ``SRA_UI`` (Stage 37: the
research workspace is the normal start). ``Gui.start_ui`` forces one for a
journey that needs it.

Every step is recorded in OUT_DIR: a screenshot, the UI Automation tree
when something is missing, an animated recording per journey
(``<journey>.gif``) and ``gui-e2e-result.json`` with the verdict. Exit
code 0 only if every journey passed.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import zipfile

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
os.environ.setdefault("MPLBACKEND", "Agg")

# The window is found by its process; its title is the fallback. It is
# app_identity.DISPLAY_NAME (D44); an earlier build (the in-app update journey
# starts from one) can still be app_identity.NAME.
import app_identity  # noqa: E402

WINDOW_TITLES = (app_identity.DISPLAY_NAME, app_identity.NAME)
CONTROL_TYPES_CLICKABLE = ("Button", "MenuItem", "ListItem", "TabItem", "Hyperlink",
                           "CheckBox", "RadioButton", "Text", "Group", "Custom", "Pane")


# Control types whose text is their value (Flutter's selectable text, fields).
TEXT_FIELDS = ("Edit", "Document")


def T(key: str, **values) -> str:
    """The English interface text for ``key`` (the app runs in English)."""
    from workspace_text import T as TABLE

    text = TABLE[key][0]
    return text.format(**values) if values else text


def text_in(language: str, key: str, **values) -> str:
    """The interface text for ``key`` in ``language`` (en, lv or ru)."""
    from workspace_text import LANGS, T as TABLE

    text = TABLE[key][LANGS.index(language)]
    return text.format(**values) if values else text


def slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", str(text))[:60].strip("-").lower() or "x"


def escape_keys(text: str) -> str:
    """Text for pywinauto.keyboard.send_keys, typed literally."""
    return "".join("{" + c + "}" if c in "{}[]()+^%~" else c for c in text)


class StepFailure(AssertionError):
    pass


# ================================================================== windows
FLUTTER_WINDOW_CLASS = "FLUTTER_RUNNER_WIN32_WINDOW"


def ctypes_user32():
    """user32 with the prototypes used here (a private instance: the shared
    ctypes.windll prototypes stay as other code expects them)."""
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.c_void_p]
    user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsIconic.argtypes = [wintypes.HWND]
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.WindowFromPoint.argtypes = [wintypes.POINT]
    user32.WindowFromPoint.restype = wintypes.HWND
    user32.GetAncestor.argtypes = [wintypes.HWND, ctypes.c_uint]
    user32.GetAncestor.restype = wintypes.HWND
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
    user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                    ctypes.c_int, ctypes.c_int, wintypes.UINT]
    user32.BringWindowToTop.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.GetSystemMetrics.argtypes = [ctypes.c_int]
    user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
    return user32


def top_windows(pid: int | None = None) -> list[dict]:
    """Top-level windows from Win32 (of process ``pid``, or all), with the
    state UI Automation does not show: visible, minimized, class."""
    import ctypes
    from ctypes import wintypes

    try:
        user32 = ctypes_user32()
        visit_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows.argtypes = [visit_type, wintypes.LPARAM]
    except Exception:
        return []
    found: list[dict] = []

    def visit(hwnd, _):
        try:
            owner = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
            if pid is None or owner.value == pid:
                name = ctypes.create_unicode_buffer(128)
                user32.GetClassNameW(hwnd, name, 128)
                title = ctypes.create_unicode_buffer(256)
                user32.GetWindowTextW(hwnd, title, 256)
                rect = wintypes.RECT()
                user32.GetWindowRect(hwnd, ctypes.byref(rect))
                found.append({"hwnd": hwnd, "pid": owner.value, "class": name.value,
                              "title": title.value, "visible": bool(user32.IsWindowVisible(hwnd)),
                              "minimized": bool(user32.IsIconic(hwnd)),
                              "rect": (rect.left, rect.top, rect.right, rect.bottom)})
        except Exception:
            pass
        return True

    with contextlib.suppress(Exception):
        user32.EnumWindows(visit_type(visit), 0)
    return found


def window_info(hwnd) -> dict | None:
    """The process, class and title of a top-level window (Win32); None
    when there is no window or it cannot be told (e.g. not on Windows)."""
    import ctypes
    from ctypes import wintypes

    if not hwnd:
        return None
    try:
        user32 = ctypes_user32()
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        name = ctypes.create_unicode_buffer(128)
        user32.GetClassNameW(hwnd, name, 128)
        title = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(hwnd, title, 256)
        return {"hwnd": int(hwnd), "pid": owner.value, "class": name.value, "title": title.value}
    except Exception:
        return None


def describe_window(window: dict | None) -> str:
    if window is None:
        return "unknown"
    return f"{window['title'][:60]!r} ({window['class'][:40]}, process {window['pid']})"


def say(text: str) -> None:
    """Print one line of the driver's log. A console that cannot show a
    character gets an escape instead of an error: a Windows runner's
    console without UTF-8 mode (cp1252) cannot show a Russian label such as
    "Язык" (the windows-research-journey job of 93a6d3c)."""
    try:
        print(text, flush=True)
    except UnicodeEncodeError:
        encoding = getattr(sys.stdout, "encoding", None) or "ascii"
        print(text.encode(encoding, "backslashreplace").decode(encoding), flush=True)


def startup_log_records(log: Path) -> list[dict]:
    """Every JSON line of the program's startup log, in order: a record per
    start (``outcome`` and ``phases``) and later events (``event``)."""
    records = []
    with contextlib.suppress(OSError):
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            with contextlib.suppress(ValueError):
                record = json.loads(line)
                if isinstance(record, dict):
                    records.append(record)
    return records


def window_guard_events(log: Path) -> list[dict]:
    """The ``window_guard`` lines of the program's startup log."""
    return [r for r in startup_log_records(log) if r.get("event") == "window_guard"]


def startup_timings(log: Path) -> dict:
    """SAI Phase 6 (D20) on Windows: each start's phases, in seconds from the
    launcher's first line, and each first open of the classic interface
    (imported and built beside the workspace), from the startup log."""
    records = startup_log_records(log)
    starts = [{"outcome": r.get("outcome"),
               **{p.get("phase"): p.get("seconds") for p in r.get("phases") or ()
                  if isinstance(p, dict)}}
              for r in records if "phases" in r]
    classic = [{key: r.get(key) for key in ("outcome", "seconds", "error") if key in r}
               for r in records if r.get("event") == "classic_interface"]
    return {"starts": starts, "classic_interface": classic}


# ====================================================================== app
class Gui:
    """One running instance of the packaged application."""

    def __init__(self, exe: Path, data_dir: Path, out: Path, *, real_data: bool = False):
        self.exe, self.data_dir, self.out = exe, data_dir, out
        # Installed-application journeys use the real per-user data folder
        # (%LOCALAPPDATA%\StatisticalResearchAssistant) instead of a temporary one.
        self.real_data = real_data
        self.process: subprocess.Popen | None = None
        self.win = None
        self.handle, self.window_pid = None, None
        self.frames: list = []
        self._recording = None
        self.step_index = 0
        # SRA_UI for the program's starts: None is the normal start (Stage 37:
        # the research workspace, or the researcher's choice in Settings).
        self.start_ui: str | None = None
        # Each time a window of another program was in front of the program
        # where the driver was about to click or type (keep_in_front()).
        self.front_events: list[dict] = []

    # ----------------------------------------------------------- lifecycle
    def environment(self) -> dict:
        system = os.environ.get("SystemRoot", r"C:\Windows")
        keep = ("SystemRoot", "SYSTEMROOT", "windir", "TEMP", "TMP", "USERPROFILE",
                "LOCALAPPDATA", "APPDATA", "HOMEDRIVE", "HOMEPATH", "USERNAME",
                "COMPUTERNAME", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE")
        env = {key: os.environ[key] for key in keep if key in os.environ}
        env.update({
            # A clean machine: neither the runner's Python nor Tesseract.
            "PATH": f"{system}\\System32;{system};{system}\\System32\\Wbem",
            "SRA_LOG_DIR": str(self.out / "app-logs"),
            # Every document reading writes its stage timings here (ocr_profile).
            "SRA_OCR_PROFILE": str(self.out / "ocr-profiles"),
        })
        if not self.real_data:
            env["SRA_DATA_DIR"] = str(self.data_dir)
        if self.start_ui:
            env["SRA_UI"] = self.start_ui
        return env

    # Where the pointer rests while the program starts: the top of the
    # screen, half way across, which is the title bar of the maximized
    # window (y 0 to 22) and no control of the program.
    POINTER_REST_Y = 4

    def rest_pointer(self) -> None:
        """Before the program starts: the pointer rests at the top of the
        screen, on no control of the program. A person starts the program
        from the Start menu, the taskbar or an icon, so the pointer is not
        still on the control clicked last. In CI run 50886145765 (93a6d3c,
        installer job) it was: after "LV in the top bar" and a restart, the
        new window came up with LV under the pointer, its tooltip
        ("Latviešu") opened, and while it was open UI Automation listed
        nothing in the window but its title bar ("content reaches y=22"),
        twice. Never raises: on a computer that is not Windows it does
        nothing."""
        with contextlib.suppress(Exception):
            user32 = ctypes_user32()
            width = user32.GetSystemMetrics(0)                   # SM_CXSCREEN
            user32.SetCursorPos(int(width) // 2, self.POINTER_REST_Y)

    def start(self, timeout: float = 300, *, ready: str | None = None) -> None:
        from pywinauto import Desktop
        from pywinauto.application import Application

        self.rest_pointer()
        self.process = subprocess.Popen([str(self.exe)], cwd=str(self.exe.parent),
                                        env=self.environment())
        deadline = time.monotonic() + timeout
        restored = False
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                raise StepFailure(f"the application exited during startup ({self.process.returncode})")
            # Win32 first (by process id, without UI Automation): run
            # 42319964691 saw the program start (its startup log says ready
            # after 4 s) while UI Automation listed no window for 300 s.
            own = [w for w in top_windows(self.process.pid)
                   if w["class"] == FLUTTER_WINDOW_CLASS and w["visible"]]
            if own and own[0]["minimized"] and not restored:
                print(f"  [window] the program's window is minimized: {own[0]}; restoring it",
                      flush=True)
                with contextlib.suppress(Exception):
                    ctypes_user32().ShowWindow(own[0]["hwnd"], 9)        # SW_RESTORE
                restored = True
            elif own and not own[0]["minimized"]:
                left, top, right, bottom = own[0]["rect"]
                if right - left > 300 and bottom - top > 200:
                    self.handle, self.window_pid = own[0]["hwnd"], own[0]["pid"]
                    break
            with contextlib.suppress(Exception):
                for window in Desktop(backend="uia").windows():
                    try:
                        if (window.process_id() == self.process.pid
                                or any(t in window.window_text() for t in WINDOW_TITLES)):
                            rect = window.rectangle()
                            if rect.width() > 300 and rect.height() > 200:
                                self.handle = window.handle
                                self.window_pid = window.process_id()
                                break
                    except Exception:
                        continue
            if self.handle:
                break
            time.sleep(1)
        if not self.handle:
            self.log_desktop("the application window never appeared")
            raise StepFailure("the application window never appeared")
        app = Application(backend="uia").connect(handle=self.handle)
        self.win = app.window(handle=self.handle)
        self.wait_ready(ready, deadline)
        # Maximize only now: the application sets its window size (1200 x 720)
        # while it starts, which undid an earlier maximize (runs 5-9 worked in
        # 1200 x 720 inside a maximized frame). No set_focus(): pywinauto
        # presses Alt for it, which can leave the system menu waiting.
        self.maximize()
        # Windows lets a new window take the front only from the process in
        # front; this driver is not (run 50874100761: after a restart the
        # runner's console window stayed in front of the new window).
        self.keep_in_front(why="after the start", keyboard=True)

    def wait_ready(self, ready: str | None, deadline: float) -> None:
        # The workspace is ready when its Home page offers to create a project
        # (or, when given, when ``ready`` is shown, e.g. a dialog over Home).
        if ready:
            self.find(regex=re.escape(ready), timeout=max(30, deadline - time.monotonic()),
                      scroll=False, visible=False)
        else:
            self.find(T("project.create"), timeout=max(30, deadline - time.monotonic()),
                      scroll=False, visible=False)

    def running(self) -> bool:
        if self.process is not None:
            return self.process.poll() is None
        return bool(self.window_pid)

    def attach(self, timeout: float = 300, *, ready: str | None = None) -> bool:
        """Connect to the program that the installer started after an
        in-app update (not a process this driver started), once it shows
        ``ready``. Returns whether its window came to the front by itself
        (checked before this driver touches the window)."""
        from pywinauto import Desktop
        from pywinauto.application import Application

        # Off the button that started the update (it moves no window and
        # leaves the front as it is).
        self.rest_pointer()
        self.process, self.win, self.handle, self.window_pid = None, None, None, None
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and not self.handle:
            # Flutter's window class: not the installer's own window, whose
            # title also names the application.
            for window in top_windows():
                left, top, right, bottom = window["rect"]
                if (window["class"] == FLUTTER_WINDOW_CLASS and window["visible"]
                        and not window["minimized"] and right - left > 300 and bottom - top > 200):
                    self.handle, self.window_pid = window["hwnd"], window["pid"]
                    break
            with contextlib.suppress(Exception):
                for window in ([] if self.handle else Desktop(backend="uia").windows()):
                    try:
                        if window.class_name() != FLUTTER_WINDOW_CLASS:
                            continue
                        rect = window.rectangle()
                        if rect.width() > 300 and rect.height() > 200:
                            self.handle, self.window_pid = window.handle, window.process_id()
                            break
                    except Exception:
                        continue
            if not self.handle:
                time.sleep(2)
        if not self.handle:
            self.log_desktop("the updated program did not start again")
            raise StepFailure("the updated program did not start again")
        self.win = Application(backend="uia").connect(handle=self.handle).window(handle=self.handle)
        # Wait until it has started before maximizing: it sets its own window
        # size meanwhile, which undid the maximize (run 42319959848: 1200 x 720).
        self.wait_ready(ready, deadline)
        in_front = False
        until = time.monotonic() + 20
        while time.monotonic() < until and not in_front:
            in_front = self.in_front()
            if not in_front:
                time.sleep(0.5)
        print(f"  [window] the updated program {'came' if in_front else 'did NOT come'} "
              f"to the front by itself", flush=True)
        if not in_front:
            self.shot("behind another window")
            self.bring_to_front()       # finish the journey; the caller reports it
        self.maximize()
        return in_front

    def in_front(self) -> bool:
        """Whether a click at the centre of the window reaches this window
        (and not a window above it)."""
        from ctypes import wintypes

        try:
            user32 = ctypes_user32()
            left, top, right, bottom = self.window_box()
            hit = user32.WindowFromPoint(wintypes.POINT((left + right) // 2, (top + bottom) // 2))
            return bool(hit) and user32.GetAncestor(hit, 2) == self.handle      # GA_ROOT
        except Exception:
            return False

    def bring_to_front(self) -> None:
        """Make the window the foreground window without a key press
        (pywinauto's set_focus() presses Alt, which can leave the system
        menu waiting): share the input state of the current foreground
        window's thread for a moment, which Windows requires."""
        import ctypes
        from ctypes import wintypes

        with contextlib.suppress(Exception):
            user32 = ctypes_user32()
            mine = ctypes.windll.kernel32.GetCurrentThreadId()
            foreground = user32.GetForegroundWindow()
            theirs = user32.GetWindowThreadProcessId(foreground, None) if foreground else 0
            attached = bool(theirs and theirs != mine and user32.AttachThreadInput(mine, theirs, True))
            try:
                keep = 0x0001 | 0x0002                       # SWP_NOSIZE | SWP_NOMOVE
                user32.SetWindowPos(self.handle, wintypes.HWND(-1), 0, 0, 0, 0, keep)  # TOPMOST
                user32.SetWindowPos(self.handle, wintypes.HWND(-2), 0, 0, 0, 0, keep)  # NOTOPMOST
                user32.BringWindowToTop(self.handle)
                user32.SetForegroundWindow(self.handle)
            finally:
                if attached:
                    user32.AttachThreadInput(mine, theirs, False)
            time.sleep(0.5)
            print(f"  [window] brought to the front by the driver: in front={self.in_front()}",
                  flush=True)

    @staticmethod
    def window_at(x: int, y: int) -> dict | None:
        """The top-level window that a click at this screen point reaches."""
        from ctypes import wintypes

        try:
            user32 = ctypes_user32()
            hit = user32.WindowFromPoint(wintypes.POINT(int(x), int(y)))
            return window_info(user32.GetAncestor(hit, 2) if hit else None)    # GA_ROOT
        except Exception:
            return None

    @staticmethod
    def foreground() -> dict | None:
        """The window that receives the keyboard."""
        try:
            return window_info(ctypes_user32().GetForegroundWindow())
        except Exception:
            return None

    def own_window(self, window: dict | None) -> bool:
        """Whether a top-level window is the program's (its window, or a
        dialog it shows such as the Windows Open dialog). A window that
        cannot be told counts as the program's."""
        if window is None:
            return True
        ours = {self.window_pid, self.process.pid if self.process is not None else None}
        return window["hwnd"] == self.handle or window["pid"] in ours - {None}

    def keep_in_front(self, point: tuple[int, int] | None = None, *, why: str,
                      keyboard: bool = False) -> bool:
        """Before a click: the program, not a window of another program,
        must be at the click point (the window's centre when none is given);
        with ``keyboard`` it must also receive the keyboard. In CI run
        50874100761 the runner's console window ("C:\\ProgramData\\GitHub\\
        Host") stayed in front of the program's new window after a restart:
        the clicks of three journeys, and the typing after them, went to
        that console. A person sees the other window and brings the program
        to the front first; so does the driver, and the report lists each
        time (front_events). Returns whether the program is in front; it
        never raises. Before the program's window is known (no handle) there
        is nothing to compare with, and nothing is checked: so for the
        unit tests' stand-in windows, which on a Windows runner would
        otherwise be compared with the runner's real screen."""
        if self.handle is None:
            return True
        if point is None:
            try:
                left, top, right, bottom = self.window_box()
            except Exception:
                return True
            point = ((left + right) // 2, (top + bottom) // 2)

        def in_front() -> tuple[bool, dict | None, dict | None]:
            at_point = self.window_at(*point)
            focus = self.foreground() if keyboard else None
            return self.own_window(at_point) and self.own_window(focus), at_point, focus

        ok, at_point, focus = in_front()
        if ok:
            return True
        say(f"  [window] {why}: a window of another program is in front of the program "
            f"(at {point}: {describe_window(at_point)}"
            + (f"; keyboard: {describe_window(focus)}" if keyboard else "")
            + "); bringing the program to the front")
        if len(self.front_events) < 10:
            self.shot("another program in front")
        self.bring_to_front()
        after = in_front()[0]
        self.front_events.append({"why": why, "point": list(point), "at_point": at_point,
                                  "keyboard": focus, "in_front_after": after})
        if not after:
            say("  [window] the program is still not in front; the next click or typing "
                "may not reach it")
        return after

    @staticmethod
    def click_point(element, *, box: bool = False) -> tuple[int, int]:
        """Where click_input() clicks: the centre, or for a checkbox or radio
        button the box itself at the left end of its row (see check())."""
        rect = element.element_info.rectangle
        if box:
            return rect.left + min(20, rect.width() // 2), rect.top + rect.height() // 2
        return (rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2

    def maximize(self) -> None:
        import ctypes

        with contextlib.suppress(Exception):
            ctypes.windll.user32.ShowWindow(self.handle, 3)      # SW_MAXIMIZE
        time.sleep(1.5)
        self.close_menus()
        bottom = 0
        with contextlib.suppress(Exception):
            bottom = max(e.element_info.rectangle.bottom for e in self.elements()
                         if (e.element_info.name or "").strip())
        with contextlib.suppress(Exception):
            print(f"  [window] {self.win.window_text()!r} at {self.window_box()}; "
                  f"content reaches y={bottom}", flush=True)
        with contextlib.suppress(Exception):
            if bottom <= max(self.window_box()[1], 0) + 40:
                # Run 50886145765: a tooltip under the pointer (see rest_pointer()).
                say("  [window] UI Automation lists nothing in the window but its title bar")

    def stop(self, *, graceful: bool = True) -> None:
        if self.process is None and self.window_pid:
            # Attached after an update: close that process by its id.
            if graceful and self.win is not None:
                with contextlib.suppress(Exception):
                    self.win.close()
                time.sleep(8)
            subprocess.run(["taskkill", "/PID", str(self.window_pid), "/T", "/F"],
                           capture_output=True, check=False)
            self.win, self.handle, self.window_pid = None, None, None
            return
        if self.process is None:
            return
        if graceful and self.win is not None:
            with contextlib.suppress(Exception):
                self.win.close()
            try:
                self.process.wait(timeout=40)
            except subprocess.TimeoutExpired:
                pass
        if self.process.poll() is None:
            subprocess.run(["taskkill", "/PID", str(self.process.pid), "/T", "/F"],
                           capture_output=True, check=False)
            with contextlib.suppress(Exception):
                self.process.wait(timeout=20)
        self.process, self.win, self.handle, self.window_pid = None, None, None, None

    # ------------------------------------------------------------ evidence
    def window_box(self):
        rect = self.win.rectangle()
        return rect.left, rect.top, rect.right, rect.bottom

    def grab(self):
        from PIL import ImageGrab

        return ImageGrab.grab(bbox=self.window_box(), all_screens=True)

    def shot(self, name: str) -> Path | None:
        self.step_index += 1
        target = self.out / "steps" / f"{self.step_index:03d}-{slug(name)}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.grab().save(target)
            return target
        except Exception:
            return None

    def record(self, name: str):
        """Context manager: an animated recording of the window."""
        gui = self

        class Recorder:
            def __enter__(self):
                self.stop = threading.Event()
                self.frames = []

                def loop():
                    while not self.stop.is_set() and len(self.frames) < 400:
                        try:
                            image = gui.grab()
                            if image.width > 1 and image.height > 1:
                                image.thumbnail((960, 960))
                                self.frames.append(image.convert("P", palette=1, colors=128))
                        except Exception:
                            pass
                        self.stop.wait(0.8)

                self.thread = threading.Thread(target=loop, daemon=True)
                self.thread.start()
                return self

            def __exit__(self, *exc):
                self.stop.set()
                self.thread.join(timeout=5)
                if self.frames:
                    target = gui.out / f"{name}.gif"
                    try:
                        self.frames[0].save(target, save_all=True,
                                            append_images=self.frames[1:],
                                            duration=400, loop=0, optimize=True)
                    except Exception as error:   # a recording never fails a journey
                        print(f"  [record] {name}: {error!r}", flush=True)
                return False

        return Recorder()

    def dump(self, name: str) -> Path:
        """The UI Automation tree (what a screen reader sees) for diagnosis."""
        rows = []
        try:
            for element in self.win.descendants():
                info = element.element_info
                try:
                    rect = info.rectangle
                    box = [rect.left, rect.top, rect.right, rect.bottom]
                except Exception:
                    box = None
                rows.append({"type": info.control_type, "name": info.name,
                             "id": info.automation_id, "class": info.class_name, "rect": box,
                             "enabled": info.enabled})
        except Exception as error:
            rows.append({"error": repr(error)})
        target = self.out / "trees" / f"{self.step_index:03d}-{slug(name)}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
        return target

    @staticmethod
    def describe(elements, limit: int = 120) -> str:
        """Compact lines "type | name | automation id" for the CI log."""
        lines = []
        for element in list(elements)[:limit]:
            info = element.element_info
            try:
                rect = info.rectangle
                where = f"{rect.left},{rect.top},{rect.width()}x{rect.height()}"
            except Exception:
                where = "?"
            value = ""
            if info.control_type in TEXT_FIELDS:
                value = Gui.value(element)
            lines.append(f"    {info.control_type:<12} | {(info.name or '')[:70]!r} | "
                         f"{info.automation_id or ''} | {info.class_name or ''} | {where}"
                         + (f" | value {value[:70]!r}" if value else ""))
        return "\n".join(lines)

    def log_screen(self, title: str) -> None:
        """What is on screen now, printed into the CI log (artifacts may not be
        reachable when diagnosing a failure)."""
        try:
            visible = [e for e in self.elements()
                       if ((e.element_info.name or "").strip()
                           or e.element_info.control_type in TEXT_FIELDS)
                       and self.on_screen(e)]
            print(f"  [screen: {title}] {len(visible)} named elements on screen", flush=True)
            print(self.describe(visible, 90), flush=True)
        except Exception as error:
            print(f"  [screen: {title}] could not list elements: {error!r}", flush=True)

    def log_desktop(self, reason: str) -> None:
        """The whole desktop and every visible top-level window (with its
        process, class and state) when the program's window is not found."""
        print(f"  [desktop: {reason}]", flush=True)
        pid = self.process.pid if self.process is not None else None
        for window in top_windows():
            if window["visible"] or window["pid"] == pid:
                mark = "  <- this program" if window["pid"] == pid else ""
                print(f"    {window['pid']:>6} {window['class'][:32]:<32} {window['title'][:40]!r} "
                      f"{window['rect']} visible={window['visible']} "
                      f"minimized={window['minimized']}{mark}", flush=True)
        with contextlib.suppress(Exception):
            from PIL import ImageGrab

            target = self.out / "steps" / f"000-desktop-{slug(reason)}.png"
            target.parent.mkdir(parents=True, exist_ok=True)
            ImageGrab.grab(all_screens=True).save(target)

    # ------------------------------------------------------------- queries
    def elements(self):
        return self.win.descendants()

    def _matches(self, element, name, regex, control_type) -> bool:
        info = element.element_info
        if control_type and info.control_type not in (
                (control_type,) if isinstance(control_type, str) else control_type):
            return False
        text = info.name or ""
        if name is not None and text != name:
            return False
        if regex is not None and not re.search(regex, text):
            return False
        return True

    region = None     # (left, top, right, bottom): only elements inside it, see within()

    def query(self, name=None, *, regex=None, control_type=None):
        found = [e for e in self.elements() if self._matches(e, name, regex, control_type)]
        if self.region is not None:
            left, top, right, bottom = self.region

            def inside(element):
                with contextlib.suppress(Exception):
                    r = element.element_info.rectangle
                    x, y = (r.left + r.right) // 2, (r.top + r.bottom) // 2
                    return left <= x <= right and top <= y <= bottom
                return False

            found = [e for e in found if inside(e)]
        return found

    @contextlib.contextmanager
    def within(self, region):
        """Look for controls only inside ``region`` (an open dialog): the page
        behind a non-modal dialog may hold controls with the same names, and a
        click on them dismisses the dialog."""
        previous, self.region = self.region, region
        try:
            yield
        finally:
            self.region = previous

    def texts(self) -> list[str]:
        """Every name on screen, and the text of read-only text fields: Flutter
        exposes selectable text (notices, messages) as an Edit whose text is
        its value, not its name."""
        found = []
        for element in self.elements():
            info = element.element_info
            found.append(info.name or "")
            if info.control_type in TEXT_FIELDS:
                value = self.value(element)
                if value:
                    found.append(value)
        return found

    def has_text(self, fragment: str) -> bool:
        return any(fragment in text for text in self.texts())

    def content_box(self):
        left, top, right, bottom = self.window_box()
        # Leave out the title bar, the context bar and the status line.
        return left + 250, top + 110, right - 10, bottom - 50

    def on_screen(self, element) -> bool:
        try:
            rect = element.element_info.rectangle
        except Exception:
            return False
        left, top, right, bottom = self.window_box()
        # The sidebar reaches the bottom of the window's client area: its last
        # entry (the classic interface) ends about 20 px above the window's
        # outer edge, whatever the window's size. Only the window frame
        # (WINDOW_FRAME, also the overhang of a maximized window) hides it.
        limit = bottom - (self.WINDOW_FRAME if rect.right <= left + 260 else 30)
        # The context bar's own controls sit right under the title bar.
        upper = top + (self.TITLE_BAR if self.top_bar_control(element) else 60)
        return (rect.width() > 0 and rect.height() > 0 and rect.top >= upper
                and rect.bottom <= limit and rect.left >= left and rect.right <= right)

    def in_top_bar(self, element) -> bool:
        """In the context bar above the page (project, dataset, theme,
        languages): it never scrolls."""
        try:
            rect = element.element_info.rectangle
        except Exception:
            return False
        left, top, _, _ = self.window_box()
        return rect.left >= left + 240 and rect.bottom <= top + self.CONTEXT_BAR

    def top_bar_control(self, element) -> bool:
        """One of the context bar's controls a journey clicks (EN, LV)."""
        return self.in_top_bar(element) and any(
            re.search(pattern, element.element_info.name or "")
            for pattern in TOP_BAR_CONTROLS)

    def wheel(self, clicks: int, at=None) -> None:
        from pywinauto import mouse

        left, top, right, bottom = self.content_box()
        x, y = at or ((left + right) // 2, (top + bottom) // 2)
        mouse.scroll(coords=(x, y), wheel_dist=clicks)
        # Not left on the page: over an icon its tooltip opens, and while it is
        # open UI Automation lists nothing of the page (run 51595448410).
        time.sleep(0.06)
        self.rest_pointer()
        time.sleep(0.3)

    # The bottom of the content can be covered by the status line and, in the
    # import review, by its sticky footer: a click there lands on them.
    STATUS_LINE = 45
    # The context bar ends 95 px below the window's upper edge, which is 8 px
    # above the screen when it is maximized. A page that fills the window has
    # its first row 107 px below it (D45).
    CONTEXT_BAR = 100
    # A group without a name that is lower than this only holds controls together.
    LEAST_LIST = 200
    # A field that is lower than this and ends at the edge of its page is cut.
    LEAST_FIELD = 40
    WINDOW_FRAME = 8
    TITLE_BAR = 30
    _footer_cache = (0.0, None)

    def footer_top(self):
        """Where a sticky footer starts (None: no footer): the import review's,
        or (Stage 37.0b) the next-action bar below Data, Analyze, Results and
        Reports, found by its fixed label "Next step" on its first line."""
        stamp, top = self._footer_cache
        if time.monotonic() - stamp < 2.0:
            return top
        top = None
        with contextlib.suppress(Exception):
            _, _, _, bottom = self.window_box()
            tops = [e.element_info.rectangle.top
                    for name in (T("imp.back"), T("imp.next"), T("imp.create_draft"))
                    for e in self.query(name, control_type="Button")
                    if e.element_info.rectangle.top > bottom - 260]
            # The bar's own padding and border lie above its label.
            tops += [e.element_info.rectangle.top - 6 for e in self.query(T("footer.next_step"))
                     if e.element_info.rectangle.top > bottom - 480]
            top = min(tops) - 12 if tops else None
        self._footer_cache = (time.monotonic(), top)
        return top

    def clickable(self, element) -> bool:
        if not self.on_screen(element):
            return False
        info = element.element_info
        rect = info.rectangle
        if self.region is not None:
            # In a dialog: only what its scroll area shows, above its buttons
            # (a control listed below them is hidden; a click there lands
            # outside the dialog and dismisses it).
            left, top, right, bottom = self.region
            return (rect.top >= top and rect.bottom <= bottom
                    and rect.left >= left and rect.right <= right)
        left, _, _, bottom = self.window_box()
        if rect.right <= left + 260:
            return True                       # the sidebar never scrolls
        if (info.name or "") in (T("imp.back"), T("imp.next"), T("imp.create_draft")):
            return True                       # the sticky footer itself
        if (info.name or "") in self.banner_actions():
            return True                       # the update banner sits above the context bar
        if self.top_bar_control(element):
            return True                       # the context bar's own controls (EN, LV)
        limit = bottom - self.STATUS_LINE
        footer = self.footer_top()
        if footer is not None:
            limit = min(limit, footer)
        # Content scrolled under the title bar and the context bar is reported
        # on screen, but a click there lands on the bar.
        _, top, _, _ = self.window_box()
        if rect.bottom > limit or rect.top < top + self.CONTEXT_BAR:
            return False
        first, last = self.area(element)
        if rect.height() > last - first:        # higher than its list: the middle is clicked
            return first <= (rect.top + rect.bottom) // 2 <= last
        return first - 2 <= rect.top and rect.bottom <= last + 2     # places are rounded

    def area(self, element) -> tuple[int, int]:
        """The top and the bottom of what shows ``element``: of the page, and
        of a list that scrolls by itself under a head of its own (D45). Each
        is a group without a name around its rows. UI Automation lists a row
        behind that head as if it were on screen, and a click there opens
        nothing (run 52424769322)."""
        first, last = -10 ** 6, 10 ** 6
        with contextlib.suppress(Exception):
            above = element.element_info.parent
            while above is not None:
                rect = above.rectangle
                if above.control_type == "Group" and not above.name \
                        and rect.height() >= self.LEAST_LIST:
                    first, last = max(first, rect.top), min(last, rect.bottom)
                above = above.parent
        return first, last

    @staticmethod
    def banner_actions() -> set[str]:
        import update_ui

        return {update_ui.t("en", key) for key in ("whats_new", "update_now", "later")}

    @staticmethod
    def placed(element) -> bool:
        """Whether the element still has a place. One that was listed before
        the page was laid out anew has an empty rectangle, and a click on it
        goes to the corner of the screen, where it opens the window's system
        menu (runs 51370210888 and 51595448410)."""
        with contextlib.suppress(Exception):
            rect = element.element_info.rectangle
            return rect.width() > 0 and rect.height() > 0
        return False

    @staticmethod
    def place(element) -> str:
        """Where an element is, for the log: it explains a click that missed."""
        with contextlib.suppress(Exception):
            rect = element.element_info.rectangle
            return f"{rect.left},{rect.top} {rect.width()}x{rect.height()}"
        return "no place"

    def scroll_into_view(self, element, attempts: int = 30):
        at = None
        for _ in range(attempts):
            if self.clickable(element) or not self.placed(element):
                return element
            rect = element.element_info.rectangle
            left, top, right, bottom = self.content_box()
            self.wheel(2 if rect.top < max(top, self.area(element)[0]) else -2, at=at)
            if at is None and element.element_info.rectangle.top == rect.top:
                # The wheel in the middle does not move it: it stands in
                # another part of the page, which scrolls by itself (D45).
                at = min(max(rect.left + 20, left + 20), right - 20), (top + bottom) // 2
        return element

    def in_full(self, element):
        """Scroll on until a field stands in sight with its whole height, as a
        person does before opening a list. Windows gives the part of a control
        that shows as if it were all of it, so the last 15 points of a list
        below the context bar passed for the list; and what opens below such a
        strip it gives lower than it is drawn, by the part that is hidden, so
        the click took the next entry (runs 52584380159 and 52594003783)."""
        for _ in range(3):
            rect = element.element_info.rectangle
            first, last = self.area(element)
            up, down = rect.top <= first + 2, rect.bottom >= last - 2
            if rect.height() >= self.LEAST_FIELD or up == down:
                break
            self.wheel(1 if up else -1)
            if element.element_info.rectangle.height() <= rect.height():
                break                             # it is no higher than this
        return self.scroll_into_view(element)

    def find(self, name=None, *, regex=None, control_type=None, timeout: float = 15,
             scroll: bool = True, index: int = 0, visible: bool = True,
             page_only: bool = False):
        """The ``index``-th element with this name (or regex), on screen.

        Waits for it; then scrolls the page down, then up, the way a person
        looks for a control below or above the visible part. ``page_only``
        leaves out the context bar above the page (its language group is
        named "Language" too: "Язык. English").
        """
        deadline = time.monotonic() + timeout
        settle_until = time.monotonic() + min(4.0, timeout)
        moves, direction = 0, -1
        while True:
            found = self.query(name, regex=regex, control_type=control_type)
            if page_only:
                found = [e for e in found if not self.in_top_bar(e)]
            if len(found) > index:
                element = found[index]
                if not visible or self.clickable(element):
                    return element
                if scroll:
                    self.scroll_into_view(element)
                    if self.clickable(element):
                        return element
            now = time.monotonic()
            if now > deadline:
                break
            if scroll and now > settle_until and moves < 40:
                self.wheel(3 * direction)
                moves += 1
                if moves == 20:
                    direction = 1
            else:
                time.sleep(0.4)
        self.dump(f"missing-{name or regex}")
        self.shot(f"missing-{name or regex}")
        self.log_screen(f"missing {name or regex!r}")
        raise StepFailure(f"not found on screen: {name or regex!r} ({control_type or 'any'})")

    # ------------------------------------------------------------- actions
    def grey(self, element) -> bool:
        """Whether a button is drawn as one that cannot be pressed. Windows
        lists it like any other (docs/STAGE368_A11Y_AND_LOCALE.md, section 1),
        but a person sees it."""
        if self.handle is None:                 # a stand-in of the unit tests
            return False
        from PIL import ImageGrab

        with contextlib.suppress(Exception):
            r = element.element_info.rectangle
            return is_grey(ImageGrab.grab(bbox=(r.left + 6, r.top + 6, r.right - 6, r.bottom - 6),
                                          all_screens=True))
        return False

    def until_ready(self, look, what: str):
        """What ``look`` finds, once it is no grey button. The window shows a
        tick, a choice or a word at once; the program hears of it a moment
        later, and until then the button that waits for it is grey. On a busy
        computer the click came first and was lost (*category-models*, run
        52934456143). One that stays grey is pressed all the same, as a journey
        may want to, and the log says so."""
        element, deadline = look(), time.monotonic() + 10
        while element.element_info.control_type == "Button" and self.grey(element):
            if time.monotonic() > deadline:
                print(f"  [click] {what[:50]!r} is still grey", flush=True)
                break
            time.sleep(0.3)
            element = look()
        return element

    def click(self, name=None, *, regex=None, control_type=None, index: int = 0,
              timeout: float = 15, settle: float = 0.8, page_only: bool = False):
        def look():
            return self.find(name, regex=regex, control_type=control_type, index=index,
                             timeout=timeout, page_only=page_only)

        element = self.until_ready(look, str(name or regex))
        info = element.element_info
        box = info.control_type in ("RadioButton", "CheckBox")
        self.keep_in_front(self.click_point(element, box=box),
                           why=f"click {str(name or regex)[:50]!r}")
        if box:
            # On the button itself: its row spans the page (see check()).
            rect = info.rectangle
            element.click_input(coords=(min(20, rect.width() // 2), rect.height() // 2))
        else:
            element.click_input()
            if info.control_type == "Group":    # an icon: not left under its tooltip
                time.sleep(0.06)
                self.rest_pointer()
        time.sleep(settle)
        return element

    def type_into(self, label: str | None, text: str, *, clear: bool = True, index: int = 0,
                  regex: str | None = None):
        from pywinauto import keyboard

        field = self.find(label if regex is None else None, regex=regex, control_type="Edit",
                          index=index)
        self.keep_in_front(self.click_point(field), why=f"type into {str(label or regex)[:50]!r}")
        field.click_input()
        time.sleep(0.3)
        if clear:
            keyboard.send_keys("^a{BACKSPACE}")
        keyboard.send_keys(escape_keys(text), with_spaces=True, pause=0.02)
        time.sleep(0.8)
        return field

    @staticmethod
    def value(element) -> str:
        with contextlib.suppress(Exception):
            return element.get_value() or ""
        with contextlib.suppress(Exception):
            return element.iface_value.CurrentValue or ""
        return ""

    def focused(self):
        from pywinauto.uia_defines import IUIA
        from pywinauto.uia_element_info import UIAElementInfo

        return UIAElementInfo(IUIA().get_focused_element())

    def check(self, label: str, value: bool = True, *, index: int = 0):
        """Tick (or clear) a checkbox like a person: on the box itself. Its row
        spans the page, and a click on the empty part to the right of the label
        does nothing (run 10: the levels and the scale were never confirmed)."""
        box = self.find(label, control_type="CheckBox", index=index)

        def state():
            with contextlib.suppress(Exception):
                return bool(box.get_toggle_state())
            return None

        if state() == value:
            return box
        self.keep_in_front(self.click_point(box, box=True), why=f"check {label[:50]!r}")
        rect = box.element_info.rectangle
        box.click_input(coords=(min(20, rect.width() // 2), rect.height() // 2))
        time.sleep(0.8)
        if state() not in (value, None):
            print(f"  [check] clicking {label[:50]!r} did not change it; using UI Automation",
                  flush=True)
            with contextlib.suppress(Exception):
                box.toggle()
            time.sleep(0.8)
        expect(state() in (value, None), f"{label[:60]!r} could not be set to {value}")
        return box

    # The window's system menu (Restore, Move, Size, Minimize, Maximize, Close).
    SYSTEM_MENU_IDS = {"61728", "61456", "61440", "61472", "61488", "61536"}

    def system_menu_open(self) -> bool:
        with contextlib.suppress(Exception):
            return any(e.element_info.automation_id in self.SYSTEM_MENU_IDS
                       and self.on_screen(e)
                       for e in self.query(control_type="MenuItem"))
        return False

    def close_menus(self) -> None:
        """Close the window's system menu if something opened it: typing into
        it could minimize or close the application."""
        from pywinauto import keyboard

        for _ in range(3):
            if not self.system_menu_open():
                return
            print("  [menu] the window's system menu is open; closing it", flush=True)
            keyboard.send_keys("{ESC}")
            time.sleep(0.5)

    @staticmethod
    def element_id(element):
        info = element.element_info
        with contextlib.suppress(Exception):
            return tuple(info.runtime_id)
        rect = info.rectangle
        return (info.control_type, info.name, rect.left, rect.top)

    @staticmethod
    def activate(element) -> str:
        """Press a control through UI Automation's Invoke pattern (what a
        screen reader or a switch device does); a mouse click otherwise."""
        try:
            element.invoke()
            return "invoke"
        except Exception:
            element.click_input()
            return "click"

    def choose(self, label: str, option: str, *, index: int = 0, options=None,
               current: str | None = None):
        """Pick ``option`` in the dropdown named ``label``: open it through UI
        Automation and press the entry that appeared with the menu (the page
        may hold a checkbox of the same name: the ANCOVA form lists the
        covariates). Where the open menu exposes no entries (the method form,
        runs 13-14), choose like a keyboard user: Down to the entry, Enter.

        ``current``: the entry the field shows, when the journey knows it.
        UI Automation exposes no value of a Flet dropdown (it reads ''), and
        the menu of a freshly built dropdown opens with that entry highlighted
        (see :func:`keyboard_keys`): from '' the keys would be counted from
        the wrong place (PR #79, startup-workspace: two Downs from "Research
        workspace" wrapped round to it again and nothing changed)."""
        from pywinauto import keyboard

        kinds_menu = ("MenuItem", "ListItem", "Button", "Text", "Custom", "Group")
        self.close_menus()
        for _ in range(3):
            field = None
            for kinds in (("ComboBox",), ("Edit",),
                          ("Button", "Group", "Custom", "Pane", "Text")):
                found = self.query(label, control_type=kinds)
                if len(found) > index:
                    field = found[index]
                    break
            if field is None:
                field = self.find(label, index=index)
            if self.placed(self.in_full(self.scroll_into_view(field))):
                break
        expect(self.placed(field), f"the dropdown {label!r} has no place on screen")
        before = {self.element_id(e) for e in self.query(option)}
        everything_before = {self.element_id(e) for e in self.elements()}

        def entries(wait: float = 3.0):
            deadline = time.monotonic() + wait
            while True:
                self.close_menus()
                found = [e for e in self.query(option, control_type=kinds_menu)
                         if self.element_id(e) not in before
                         and e.element_info.automation_id not in self.SYSTEM_MENU_IDS]
                if found or time.monotonic() > deadline:
                    return found
                time.sleep(0.5)

        at = self.place(field)              # an open list hides the page from the tree
        how = self.activate(field)
        appeared = entries()
        if not appeared and how == "invoke":
            field.click_input()                      # open it with the mouse instead
            how = "click"
            appeared = entries()
        if appeared:
            entry = self.place(appeared[-1])
            pressed = self.activate(appeared[-1])
            print(f"  [choose] {label!r} ({at}): opened by {how}; "
                  f"picked {option!r} ({entry}) by {pressed}", flush=True)
            time.sleep(1.0)
            return
        new = [e for e in self.elements() if self.element_id(e) not in everything_before
               and (e.element_info.name or "").strip()][:20]
        print(f"  [choose] {label!r} opened by {how}; no entry {option!r}; "
              f"{len(new)} new named elements:\n" + self.describe(new, 20), flush=True)
        if options is None or option not in options:
            raise StepFailure(f"{option!r} is not listed in the dropdown {label!r}")
        # The keys go to the dropdown that Flutter has focused (Windows reports
        # Flutter's focus as its view, an unnamed pane), never to the system menu.
        focused = self.focused()
        expect(focused.process_id == self.window_pid and not self.system_menu_open(),
               f"the dropdown {label!r} does not have the keyboard focus")
        current = self.value(field) or current or ""
        print(f"  [choose] choosing entry {options.index(option) + 1} of {len(options)} by "
              f"keyboard (from {current!r})", flush=True)
        keyboard.send_keys(keyboard_keys(options, option, current))
        time.sleep(0.4)
        keyboard.send_keys("{ENTER}")
        time.sleep(0.9)

    def keys(self, keys: str):
        from pywinauto import keyboard

        # with_spaces: pywinauto drops spaces otherwise (" (checked)" arrived
        # as "(checked)" in run 10).
        keyboard.send_keys(keys, with_spaces=True)
        time.sleep(0.5)

    def status(self) -> str:
        """The status line (a live region) as Windows exposes it."""
        texts = self.texts()
        return " | ".join(t for t in texts if t)[-4000:]

    def wait_text(self, fragment: str, timeout: float = 30, *, scroll: bool = True) -> None:
        """Wait for ``fragment`` on screen. After a few seconds also look below
        and above the visible part, as a person scrolls to a message: Flutter
        exposes to UI Automation only what is near the visible part."""
        deadline = time.monotonic() + timeout
        settle_until = time.monotonic() + min(4.0, timeout / 2)
        moves, direction = 0, -1
        while time.monotonic() < deadline:
            if self.has_text(fragment):
                return
            if scroll and time.monotonic() > settle_until and moves < 40:
                self.wheel(3 * direction)
                moves += 1
                if moves == 20:
                    direction = 1
            else:
                time.sleep(0.5)
        self.dump(f"no-text-{fragment}")
        self.shot(f"no-text-{fragment}")
        self.log_screen(f"text never appeared: {fragment[:50]!r}")
        raise StepFailure(f"text never appeared: {fragment!r}")

    # --------------------------------------------------------- file dialogs
    def dialogs(self) -> list:
        """Visible standard Windows dialogs (class #32770) of THIS application.

        UI Automation lists a dialog owned by the application window (the
        Open and Save dialogs) as a child of that window, not on the desktop,
        so both places are searched. Dialogs of other processes (a hosted
        runner shows its own paging-file warning) are never taken."""
        from pywinauto import Desktop

        pid = self.window_pid or (
            self.process.pid if self.process is not None else None)
        candidates = []
        with contextlib.suppress(Exception):
            candidates.extend(self.win.wrapper_object().children())
        with contextlib.suppress(Exception):
            candidates.extend(Desktop(backend="uia").windows())
        found, seen = [], set()
        for window in candidates:
            with contextlib.suppress(Exception):
                info = window.element_info
                if (info.class_name == "#32770" and info.process_id == pid
                        and window.is_visible() and info.handle not in seen):
                    seen.add(info.handle)
                    found.append(window)
        return found

    def browser_window(self, title: str, *, timeout: float = 60) -> dict:
        """The window of the computer's own browser that shows ``title``."""
        found: list[dict] = []

        def there() -> bool:
            found[:] = [w for w in top_windows() if w["visible"] and title in w["title"] and w["hwnd"] != self.handle]
            return bool(found)

        if not wait_for(there, timeout=timeout, interval=1):
            seen = sorted({w["title"] for w in top_windows() if w["visible"] and w["title"]})
            raise StepFailure(f"no window shows {title!r}; windows: {seen[:12]}")
        with contextlib.suppress(Exception):
            from PIL import ImageGrab

            time.sleep(3)                                   # the page draws itself
            self.step_index += 1
            ImageGrab.grab(all_screens=True).save(self.out / "steps" / f"{self.step_index:03d}-browser.png")
        return found[0]

    def close_browser(self, window: dict) -> None:
        """Ask the window to close, as a person does with its cross."""
        ctypes_user32().PostMessageW(window["hwnd"], 0x0010, 0, 0)          # WM_CLOSE
        wait_for(lambda: not any(w["hwnd"] == window["hwnd"] and w["visible"] for w in top_windows()), timeout=10)

    def file_dialog(self, path: Path, *, save: bool, timeout: float = 30) -> None:
        """Fill in the native Windows Open/Save dialog like a person: the
        dialog opens with the keyboard in its File name box."""
        from pywinauto import keyboard

        deadline = time.monotonic() + timeout
        dialog = None
        while time.monotonic() < deadline and dialog is None:
            found = self.dialogs()
            dialog = found[0] if found else None
            time.sleep(0.5)
        if dialog is None:
            self.shot("no-file-dialog")
            self.log_screen("no file dialog")
            raise StepFailure("the Windows file dialog did not open")
        time.sleep(1.0)            # let the dialog finish building its controls
        self.shot("file-dialog")
        edits = []
        with contextlib.suppress(Exception):
            edits = dialog.descendants(control_type="Edit")
        wanted = ("1001", "1148") if save else ("1148", "1001")
        edit = next((e for key in wanted for e in edits
                     if e.element_info.automation_id == key), None)
        if edit is None and edits:
            # Else the lowest edit field (the search box is on top).
            edit = max(edits, key=lambda e: e.element_info.rectangle.top)
        print(f"  [file dialog] {dialog.window_text()!r}: {len(edits)} edit field(s); using "
              f"{(edit.element_info.automation_id if edit else 'keyboard focus')!r}", flush=True)
        if edit is None:
            print(self.describe(dialog.descendants(), 80), flush=True)
        # No set_focus(): pywinauto presses Alt to take the foreground, which
        # can leave the window's system menu waiting for the next key.
        if edit is not None:
            with contextlib.suppress(Exception):
                edit.click_input()
        else:
            keyboard.send_keys("%n")          # Alt+N: the File name box
        time.sleep(0.3)
        keyboard.send_keys("^a{BACKSPACE}")
        keyboard.send_keys(escape_keys(str(path)), with_spaces=True, pause=0.01)
        time.sleep(0.4)
        keyboard.send_keys("{ENTER}")
        # An existing file asks to be replaced; otherwise the dialog closes.
        end_at = time.monotonic() + 15
        while time.monotonic() < end_at:
            open_dialogs = self.dialogs()
            if not open_dialogs:
                break
            for window in open_dialogs:
                with contextlib.suppress(Exception):
                    for button in window.descendants(control_type="Button"):
                        if button.window_text() in ("Yes", "&Yes"):
                            button.click_input()
            time.sleep(0.5)
        if self.dialogs():
            self.shot("file-dialog-still-open")
            print(self.describe(self.dialogs()[0].descendants(), 60), flush=True)
            raise StepFailure("the Windows file dialog stayed open after Enter")
        time.sleep(1.0)

    def print_app_log(self, lines: int = 40) -> None:
        """The application's own log (exceptions in handlers land there)."""
        logs = sorted((self.out / "app-logs").glob("**/*"), key=lambda p: p.stat().st_mtime)
        for log in [p for p in logs if p.is_file()][-2:]:
            text = log.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]
            print(f"  [app log] {log.name} (last {len(text)} lines)", flush=True)
            for line in text:
                print("    " + line[:220], flush=True)

    def recover(self) -> None:
        """After a failed journey: close menus and dialogs, show the window
        maximized again and return to Home."""
        from pywinauto import keyboard

        self.close_menus()
        with contextlib.suppress(Exception):
            import ctypes

            ctypes.windll.user32.ShowWindow(self.handle, 3)      # SW_MAXIMIZE
            time.sleep(1.0)
        for _ in range(3):
            for window in self.dialogs():
                with contextlib.suppress(Exception):
                    window.close()
            with contextlib.suppress(Exception):
                keyboard.send_keys("{ESC}")
            time.sleep(0.5)
        # A modal dialog of the program ignores Esc: the legacy-data offer
        # (Issue #80: a failed step left it open and blocked the next
        # journey). Its "Not now" / "Close" change no research data.
        import data_ui

        for name in (data_ui.t("en", "later"), data_ui.t("en", "close")):
            with contextlib.suppress(Exception):
                if self.query(name, control_type="Button"):
                    self.click(name, control_type="Button", timeout=3)
        with contextlib.suppress(Exception):
            self.click(T("nav.home"), control_type=("Button", "Text"), timeout=8)


# ================================================================ journeys
class Journey:
    def __init__(self, name: str, gui: Gui):
        self.name, self.gui = name, gui
        self.steps: list[dict] = []
        self.facts: dict = {}

    @contextlib.contextmanager
    def step(self, title: str):
        started = time.monotonic()
        entry = {"step": title}
        try:
            yield entry
        except Exception as error:
            entry.update(ok=False, error=f"{type(error).__name__}: {error}",
                         trace=traceback.format_exc()[-2000:])
            with contextlib.suppress(Exception):
                self.gui.dump(f"failed-{title}")
            with contextlib.suppress(Exception):
                entry["screenshot"] = str(self.gui.shot(f"failed-{title}"))
            entry["seconds"] = round(time.monotonic() - started, 1)
            self.steps.append(entry)
            raise
        entry.update(ok=True, seconds=round(time.monotonic() - started, 1))
        with contextlib.suppress(Exception):
            entry["screenshot"] = str(self.gui.shot(title))
        self.steps.append(entry)


def expect(condition, message: str):
    if not condition:
        raise StepFailure(message)


def verify_saved(path: Path, *, kind: str, contains: tuple[str, ...] = ()) -> dict:
    """The file the application wrote, opened and checked here."""
    expect(path.is_file(), f"{path.name} was not written")
    size = path.stat().st_size
    expect(size > 0, f"{path.name} is empty")
    facts = {"file": path.name, "bytes": size}
    if kind == "docx":
        from docx import Document

        text = "\n".join(p.text for p in Document(str(path)).paragraphs)
        for table in Document(str(path)).tables:
            for row in table.rows:
                text += "\n" + " ".join(cell.text for cell in row.cells)
        for fragment in contains:
            expect(fragment in text, f"{path.name} lacks {fragment!r}")
        facts["paragraphs"] = len(text.splitlines())
    elif kind == "png":
        from PIL import Image

        expect(path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", f"{path.name} is not a PNG")
        with Image.open(path) as image:
            facts["pixels"] = list(image.size)
            expect(min(image.size) > 200, f"{path.name} is too small: {image.size}")
    elif kind in ("txt", "csv", "json"):
        text = path.read_text(encoding="utf-8-sig")
        for fragment in contains:
            expect(fragment in text, f"{path.name} lacks {fragment!r}")
        facts["characters"] = len(text)
        if kind == "json":
            json.loads(text)
    elif kind == "sra":
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            manifest = json.loads(archive.read("manifest.json"))
        expect("manifest.json" in names, "backup without manifest")
        for fragment in contains:
            expect(fragment in json.dumps(manifest, ensure_ascii=False), f"backup lacks {fragment!r}")
        facts["entries"] = len(names)
        facts["project"] = manifest.get("project", {}).get("title")
    elif kind == "svg":
        text = path.read_text(encoding="utf-8")
        expect("<svg" in text[:600], f"{path.name} is not an SVG")
        expect("<desc>" in text, f"{path.name} has no text alternative")
        for fragment in contains:
            expect(fragment in text, f"{path.name} lacks {fragment!r}")
        facts["characters"] = len(text)
    return facts


def engine_ancova(csv: Path):
    """The validated engine on the same data and choices as the GUI run."""
    from data_loader import load_dataset
    from workspace_methods import run_method
    from workspace_state import ResearchSession

    session = ResearchSession()
    session.set_dataset(load_dataset(csv), csv.name)
    session.accept_suggestions()
    return run_method("ancova", session, {"outcome": "wellbeing", "group": "group",
                                          "covariates": ["baseline_score"]},
                      {"mode": "ancova"}, {"model": True})


def arrived(gui: Gui, key: str) -> bool:
    """The page of this area is on screen: its title stands at its top, an open
    questionnaire has its way back there, a project its one sentence."""
    if key == "nav.project":
        return gui.has_text(T("project.dashboard_subtitle"))
    if key == "nav.questionnaires" and any(gui.query(T(back), control_type=ICON) for back in ("q.all", "qcol.back")):
        return True
    title = T("q.title" if key == "nav.questionnaires" else key.removeprefix("nav.") + ".title")
    return any(one.element_info.rectangle.top < 260 for one in gui.query(title, control_type="Text"))


def nav(gui: Gui, key: str) -> None:
    """Go to a sidebar area; its button may carry a count ("Reports\\n1").
    The page before may list the same words and hold the same fields, so the
    new one is waited for."""
    gui.click(regex="^" + re.escape(T(key)) + r"(\n\d+)?$", control_type=("Button", "Text"))
    if not wait_for(lambda: arrived(gui, key), timeout=10):
        print(f"  [nav] {T(key)!r}: the title of the page is not there", flush=True)


def words_on(image) -> tuple[tuple[int, int, int], float]:
    """The colour of the words on a button, and its contrast against what the
    button is filled with (1 to 21, as WCAG counts it): of its colours the one
    that differs most from the one that covers most, and is no speck."""
    from collections import Counter

    def light(colour) -> float:
        parts = [c / 255 / 12.92 if c <= 10 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in colour]
        return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]

    image = image.convert("RGB")
    counts = Counter(zip(*[iter(image.tobytes())] * 3))
    filled = counts.most_common(1)[0][0]
    fill, covered = light(filled), 0
    for ratio, colour, count in sorted(
            ((max(light(c), fill) + 0.05) / (min(light(c), fill) + 0.05), c, n) for c, n in counts.items())[::-1]:
        covered += count
        if covered >= max(12, image.width * image.height * 0.004):
            return colour, ratio
    return filled, 1.0


def is_grey(image) -> bool:
    """Whether a button in this picture is drawn as one that cannot be pressed:
    its words have the muted colour of the light or the dark theme, or hardly
    differ from what it is filled with. In the pictures of three runs on
    Windows no other button of 630 had either."""
    import workspace_tokens as tk

    colour, contrast = words_on(image)
    muted = [tuple(bytes.fromhex(theme.text_muted[1:])) for theme in (tk.LIGHT, tk.DARK)]
    return contrast < 3 or any(max(abs(a - b) for a, b in zip(colour, one)) <= 8 for one in muted)


def wait_for(condition, timeout: float = 10, interval: float = 0.5):
    """``condition()``'s first true value within ``timeout`` seconds (else
    its last value)."""
    deadline = time.monotonic() + timeout
    while True:
        value = condition()
        if value or time.monotonic() > deadline:
            return value
        time.sleep(interval)


def open_method_form(gui: Gui, title: str, first_field: str, *, wait: float = 10) -> None:
    """Open a method's form from its card in "All methods" and wait for the
    form's ``first_field``. In run 43894133123 (project-a, 90d0b40) the click
    on the ANCOVA card was lost: the catalogue stayed, the window's system
    menu stood open at the end of the step, and the next step reported no
    "Outcome". The step now ends with the form on screen; a lost click is
    logged, the menu closed and the card clicked once more."""
    # A method card is named by its title and its summary.
    card = "^" + re.escape(title) + r"(\n|$)"
    kinds = ("Button", "Text", "Group", "Custom")
    gui.click(regex=card, control_type=kinds)
    if not wait_for(lambda: gui.query(first_field), timeout=wait):
        print(f"  [click] the form of {title!r} did not open (system menu open: "
              f"{gui.system_menu_open()}); clicking the card again", flush=True)
        gui.close_menus()
        gui.click(regex=card, control_type=kinds)
    gui.find(first_field, timeout=15)


def keyboard_keys(options: list[str], option: str, current: str = "") -> str:
    """The keys that move the open menu of a Flet dropdown to ``option``
    (Enter follows). Flutter's DropdownMenu (material_ui 1.6.0,
    ``_DropdownMenuState``) opens a freshly built dropdown with the entry its
    field shows highlighted (its search finds that label), and with nothing
    highlighted when the field is empty; Down from nothing goes to the first
    entry, and Down/Up wrap round. ``current``: the entry the field shows."""
    start = options.index(current) if current in options else -1
    moves = options.index(option) - start
    return ("{DOWN}" if moves > 0 else "{UP}") * abs(moves)


def option_label(name: str, level: str) -> str:
    return f"{name} · {T('level.' + level)}"


# The variable dropdowns of sample_ancova.csv after its levels are confirmed:
# every variable but the identifier, in column order.
ANCOVA_OPTIONS = [option_label("group", "nominal"), option_label("age", "scale"),
                  option_label("baseline_score", "scale"), option_label("wellbeing", "scale")]


def place_of(element) -> tuple[int, int, int, int] | None:
    """Where a control is now; None when it is gone (an empty rectangle, or
    UI Automation no longer knows it)."""
    with contextlib.suppress(Exception):
        r = element.element_info.rectangle
        if r.right > r.left and r.bottom > r.top:
            return r.left, r.top, r.right, r.bottom
    return None


def open_button(gui: Gui, title: str, *, timeout: float = 10):
    """The Open button of the project ``title`` on Home, once two looks find
    it in the same place and it is still there.

    After a start the window is maximized and the page is laid out again;
    the controls listed before that are gone. In CI run 51370210888 (a4a8e2a,
    stage37-hypothesis) this came some 4 s after the maximize, between the
    look and the click: the click on a control that was gone went to the
    corner of the screen, opened the window's system menu, and the second
    press, of the same control, did nothing either."""
    deadline = time.monotonic() + timeout
    before = None
    while True:
        # Windows exposes the tooltip as an element over the button itself.
        holder = gui.find(regex=re.escape(T("project.open_named", title=title)),
                          control_type=("Button", "Group", "Custom", "Text"), timeout=timeout)
        place = place_of(holder)
        button = next((b for b in gui.query(T("project.open"), control_type="Button")
                       if place and place_of(b) == place), holder)
        if place and place == before == place_of(button) or time.monotonic() > deadline:
            return button
        before = place
        time.sleep(0.5)


def open_project(gui: Gui, title: str, *, timeout: float = 40) -> None:
    """Open the project ``title`` from Home with its own Open button (its
    accessible name carries the tooltip "Open “title”"), then check that it
    is the open project: the project page, with this title as its heading.

    Right after a restart Home can list the projects later than one search
    lasts (the intermittent stage36-tasks failure: no Open button within
    10 s, and no project open to go to instead), so Home is looked at again
    until ``timeout``; the failure then says what was missing."""
    nav(gui, "nav.home")
    subtitle = T("project.dashboard_subtitle")
    button = None
    deadline = time.monotonic() + timeout
    while button is None:
        try:
            button = open_button(gui, title)
        except StepFailure:
            # Already the open project: its row says "Open now" instead.
            if gui.query(T("nav.project"), control_type=("Button", "Text")):
                break
            if time.monotonic() > deadline:
                raise StepFailure(f"Home shows no Open button for {title!r} and no project "
                                  f"is open (looked for {timeout:.0f} s)") from None
            print(f"  [open] Home shows no Open button for {title!r} yet; looking again",
                  flush=True)
            nav(gui, "nav.home")
    if button is None:
        gui.click(T("nav.project"), control_type=("Button", "Text"), timeout=8)
    else:
        button.click_input()
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline and not gui.has_text(subtitle):
            time.sleep(0.5)
        if not gui.has_text(subtitle):
            print(f"  [open] the click on Open did not open {title!r} (system menu open: "
                  f"{gui.system_menu_open()}); looking for the button again and pressing it "
                  f"through UI Automation", flush=True)
            gui.close_menus()
            # Up to 4 s: find() scrolls the page after that, and the project
            # may have opened meanwhile. The check below decides.
            with contextlib.suppress(StepFailure):
                Gui.activate(open_button(gui, title, timeout=4))
    gui.wait_text(subtitle, timeout=20, scroll=False)
    heading = [e for e in gui.query(title, control_type="Text")
               if e.element_info.rectangle.top < gui.window_box()[1] + 200]
    expect(heading, f"{title} is not the open project")


def create_project(gui: Gui, journey: Journey, title: str, *, wait: float = 12) -> None:
    """Create a project from Home and see its page.

    In the update job of 27966be the click (103 such steps passed in the
    seven other runs read) was on the button, the field lost its focus, and nothing followed for
    30 s: no project, no message, and not the screen that an unexpected
    error brings up. Whether the click was lost on its way or the program
    did not answer could not be told. Now the button is pressed once more
    after ``wait`` seconds, through UI Automation, and both the log and the
    facts say so: if the project comes then, the click was lost."""
    with journey.step(f"create project {title}"):
        nav(gui, "nav.home")
        gui.type_into(T("project.new_title"), title)
        gui.click(T("project.create"), control_type="Button")
        if not wait_for(lambda: gui.has_text(T("project.dashboard_subtitle")), timeout=wait):
            print(f"  [click] 'Create project' was pressed and nothing followed in {wait:.0f} s "
                  f"(system menu open: {gui.system_menu_open()}); pressing it once more through "
                  f"UI Automation", flush=True)
            journey.facts["create_project_pressed_again"] = title
            gui.close_menus()
            with contextlib.suppress(StepFailure):       # it may have come meanwhile
                Gui.activate(gui.find(T("project.create"), control_type="Button", timeout=4))
        gui.wait_text(title)
        gui.wait_text(T("next.add_data"))


def open_data(gui: Gui, journey: Journey, csv: Path) -> None:
    with journey.step(f"open {csv.name} in the Windows Open dialog"):
        gui.click(T("data.open"), control_type=("Button", "Text"))
        gui.file_dialog(csv, save=False)
        gui.wait_text(T("data.loaded", name=csv.name), timeout=40)


def accept_suggestions(gui: Gui) -> None:
    """Tick that the levels were checked, then use the suggestions."""
    gui.check(T("data.accept_confirm"))
    gui.click(T("data.accept_suggestions"), control_type="Button")


def accept_levels(gui: Gui, journey: Journey) -> None:
    with journey.step("confirm the measurement levels"):
        nav(gui, "nav.data")
        accept_suggestions(gui)
        gui.wait_text(T("next.analyze"))


def save_via_dialog(gui: Gui, journey: Journey, button: str, target: Path, *, kind: str,
                    contains=()) -> dict:
    with journey.step(f"save {target.name} with '{button}'"):
        gui.click(button, control_type=("Button", "Text"))
        gui.file_dialog(target, save=True)
        # The announcement ("Saved: <path>", "Backup saved: <path>") names the
        # file; the name, so that a short or long form of the folder
        # (RUNNER~1 / runneradmin) both count. The file itself is checked next.
        gui.wait_text(target.name if target.suffix else target.name + ".", timeout=40)
        # A name typed without its extension is saved with it (``with_extension``).
        written = target if target.suffix else target.with_name(target.name + "." + kind)
        facts = verify_saved(written, kind=kind, contains=contains)
        journey.facts[written.name] = facts
        return facts


def journey_project_a(gui: Gui, work: Path, journey: Journey) -> None:
    csv = work / "sample_ancova.csv"
    shutil.copy(ROOT / "examples" / "sample_ancova.csv", csv)
    expected = engine_ancova(csv)
    journey.facts["engine_report_first_line"] = expected.report.strip().splitlines()[0]
    create_project(gui, journey, "Fictional study A")
    open_data(gui, journey, csv)
    accept_levels(gui, journey)
    with journey.step("open ANCOVA among all methods"):
        nav(gui, "nav.analyze")
        gui.click(T("analyze.mode.all"), control_type=("Button", "Text"))
        from workspace_methods import METHODS

        open_method_form(gui, METHODS["ancova"].title, T("role.outcome"))
    with journey.step("choose outcome, group and covariate"):
        gui.choose(T("role.outcome"), option_label("wellbeing", "scale"), options=ANCOVA_OPTIONS)
        gui.choose(T("role.group"), option_label("group", "nominal"), options=ANCOVA_OPTIONS)
        gui.check(option_label("baseline_score", "scale"))
        from workspace_methods import METHODS, default_options, required_confirmations
        from workspace_text import label as engine_label

        spec = METHODS["ancova"]
        for confirmation in required_confirmations(spec, default_options(spec)):
            gui.check(engine_label("en", confirmation.label))
    with journey.step("run ANCOVA"):
        gui.click(T("form.run"), control_type="Button")
        gui.wait_text(T("results.save_docx"), timeout=90)
    with journey.step("provenance names the dataset and its rows"):
        gui.wait_text("sample_ancova.csv · 180 rows")
    save_via_dialog(gui, journey, T("results.save_txt"), work / "ancova_report.txt", kind="txt",
                    contains=(expected.report.strip(),))
    save_via_dialog(gui, journey, T("results.save_png"), work / "ancova_figure.png", kind="png")
    # The Windows dialog may return the name as typed: no extension here.
    save_via_dialog(gui, journey, T("results.save_docx"), work / "ancova_word", kind="docx")
    journey.facts["docx_written_as"] = "ancova_word.docx"
    with journey.step("the Word file without a typed extension is a real document"):
        verify_saved(work / "ancova_word.docx", kind="docx", contains=("ANCOVA",))
    with journey.step("add the result to the report and export it"):
        gui.click(T("results.add_report"), control_type=("Button", "Text"))
        nav(gui, "nav.reports")
        gui.type_into(T("reports.study_title"), "Fictional ANCOVA study")
        field = gui.find(T("reports.study_title"), control_type="Edit")
        expect(gui.value(field) == "Fictional ANCOVA study",
               f"typed title kept: {gui.value(field)!r}")
    # The report has two decimals, written from the same result (D40): η² and R²
    # have three in the text of the result, which was saved above.
    two = expected.with_decimals(2).report.strip()
    effects = next(line for line in two.splitlines() if line.startswith("Partial η²"))
    expect(effects not in expected.report, f"the report rounds this line: {effects}")
    save_via_dialog(gui, journey, T("reports.export_txt"), work / "combined_report.txt",
                    kind="txt", contains=("Fictional ANCOVA study", two))
    # The research report (#42, Stage 36.6): one editable document in numbered
    # sections, each result in the section it belongs to, real tables.
    from research_report import TEXT as REPORT_TEXT

    save_via_dialog(gui, journey, T("reports.export_docx"), work / "combined_report.docx",
                    kind="docx", contains=("Fictional ANCOVA study", expected.title, effects,
                                           REPORT_TEXT["en"]["tests"], "Table 1",
                                           REPORT_TEXT["en"]["appendix"], "sample_ancova.csv"))
    with journey.step("back up the project"):
        nav(gui, "nav.project")
    save_via_dialog(gui, journey, T("project.backup"), work / "study_a_backup.sra", kind="sra",
                    contains=("Fictional study A",))
    with journey.step("restart the application"):
        gui.stop()
        gui.start()
    with journey.step("reopen project A after the restart"):
        open_project(gui, "Fictional study A")
        gui.wait_text("sample_ancova.csv")
        gui.wait_text(expected.title)
    with journey.step("open the restored result"):
        try:
            gui.click(T("reports.open_result"), control_type=("Button", "Text"), timeout=6)
        except StepFailure:   # the icon's name may be its tooltip or nothing
            nav(gui, "nav.results")
            # A result in the list is named by its title and its details.
            gui.click(regex="^" + re.escape(expected.title),
                      control_type=("Button", "Text", "ListItem", "Group", "Custom"))
        gui.wait_text(T("results.save_docx"), timeout=60)
    time.sleep(4)   # restored results are recalculated in the background
    save_via_dialog(gui, journey, T("results.save_docx"), work / "ancova_after_restart.docx",
                    kind="docx", contains=("ANCOVA",))


def journey_project_b(gui: Gui, work: Path, journey: Journey) -> None:
    csv = work / "sample_three_groups.csv"
    shutil.copy(ROOT / "examples" / "sample_three_groups.csv", csv)
    create_project(gui, journey, "Fictional study B")
    with journey.step("project B starts empty"):
        gui.wait_text(T("source.none"))
        gui.wait_text(T("project.no_results"))
    open_data(gui, journey, csv)
    with journey.step("switch to project A: only its own data and results"):
        open_project(gui, "Fictional study A")
        gui.wait_text("sample_ancova.csv")
        expect(not gui.has_text("sample_three_groups.csv"), "project A shows B's data")
    with journey.step("switch back to project B: only its own data"):
        open_project(gui, "Fictional study B")
        gui.wait_text("sample_three_groups.csv")
        expect(not gui.has_text("sample_ancova.csv"), "project B shows A's data")
        expect(gui.has_text(T("project.no_results")), "project B shows A's results")


# A button that is an icon with a tooltip. Windows lists a group with the
# tooltip's text and, in it, a button without a name (run 51595448410).
ICON = ("Button", "Group")


def questionnaires(gui: Gui) -> None:
    """The start of the Questionnaires page, also when a draft is open there
    (the last one opens again with the program, D45) or a questionnaire as a
    file."""
    nav(gui, "nav.questionnaires")
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline and not gui.has_text(T("q.start.title")):
        out = next((T(name) for name in ("q.all", "qcol.back") if gui.query(T(name), control_type=ICON)), None)
        if out:
            gui.click(out, control_type=ICON)
            if out == T("q.all"):
                break
        time.sleep(0.5)                 # the page is not drawn yet
    gui.wait_text(T("q.start.title"))


def import_document(gui: Gui, journey: Journey, pdf: Path, *, expected_items: int = 0,
                    instruments: int = 1, shows: str | None = None) -> None:
    """Questionnaires → Import PDF / Word… → the document in the Windows Open
    dialog, until the reading is announced ("Read 1 instrument(s) and 30
    candidate items from …") or, for a scan waiting for its OCR language,
    until ``shows`` is on screen."""
    with journey.step(f"import {pdf.name} in the Windows Open dialog"):
        questionnaires(gui)
        gui.click(T("q.import"), control_type=("Button", "Text"))
        gui.file_dialog(pdf, save=False)
        # Reading (and local OCR of image pages) runs with a progress line.
        gui.wait_text(shows or T("imp.read_ok", instruments=instruments, items=expected_items,
                                 name=pdf.name), timeout=180)


def wizard_step(gui: Gui, number: int) -> None:
    """Open step ``number`` of the review wizard by its step button, named
    "N. Title · detail" (an item's text may also start with "N. ")."""
    gui.click(regex=rf"^{number}\. [^\n]* · ", control_type="Button")


def read_json(path: Path):
    """What the program has written. On Windows a file cannot be read in the
    moment in which it is replaced (*questionnaire-look*, run 52947857798), so
    it is read again, for two seconds. A file that is not there is not waited
    for."""
    for attempt in range(21):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise
        except (OSError, ValueError):
            if attempt == 20:
                raise
            time.sleep(0.1)


def saved_drafts(gui: Gui) -> list[dict]:
    """The drafts of questionnaires on disk, the one saved last first (D45)."""
    found = []
    for path in (data_folder(gui) / "surveys" / "drafts").glob("*.json"):
        with contextlib.suppress(OSError, ValueError):
            found.append(read_json(path))
    return sorted(found, key=lambda draft: draft["saved_at"], reverse=True)


def builder_holds(gui: Gui, journey: Journey, count: int, last: str = "") -> None:
    """The builder shows ``count`` questions, and so many are in the saved
    draft; the wording of the last one begins with ``last``."""
    with journey.step(f"the builder holds exactly the {count} items, saved as a draft"):
        gui.wait_text(T("q.position", number=1, count=count), timeout=30)
        gui.wait_text(T("q.state.saved"))
        drafts = saved_drafts(gui)
        expect(drafts, "no draft was saved")
        questions = drafts[0]["questions"]
        journey.facts["saved_draft"] = {"questions": len(questions),
                                        "last": questions[-1]["prompt"][:60],
                                        "source": drafts[0]["about"].get("source", {}).get("file")}
        expect(len(questions) == count, f"{len(questions)} questions are in the saved draft")
        expect(questions[-1]["prompt"].startswith(last),
               f"the last question is {questions[-1]['prompt']!r}, not {last!r}")


def finish_import(gui: Gui, journey: Journey) -> None:
    with journey.step("step 2: confirm the shared scale"):
        wizard_step(gui, 2)
        gui.check(T("imp.confirm_structure"))
        gui.check(T("imp.confirm_codes"))
        gui.click(T("imp.apply_scale"), control_type=("Button", "Text"))
    with journey.step("step 4: the independent confirmations"):
        wizard_step(gui, 4)
        gui.check(T("imp.check_version"))
        gui.check(T("imp.check_rights"))
        gui.check(T("imp.check_items"))
        gui.wait_text(T("imp.ready"))
    with journey.step("create the editable draft from the footer"):
        gui.click(T("imp.create_draft"), control_type="Button")
        gui.wait_text(T("q.survey_title"))
        gui.wait_text(T("q.state.saved"))


def journey_import_30(gui: Gui, work: Path, journey: Journey) -> None:
    from synthetic_documents import psq_like_pdf

    pdf = work / "synthetic_strain_questionnaire.pdf"
    pdf.write_bytes(psq_like_pdf())
    import_document(gui, journey, pdf, expected_items=30)
    with journey.step("the bibliography is kept out and the count matches"):
        gui.wait_text(T("impnote.count_match", found=30, expected=30))
        gui.wait_text("look like references")
        gui.wait_text("local OCR")
    finish_import(gui, journey)
    builder_holds(gui, journey, 30)


def journey_review_120(gui: Gui, work: Path, journey: Journey) -> None:
    from synthetic_documents import numbered_items_pdf, strain_statements

    pdf = work / "synthetic_120_items.pdf"
    pdf.write_bytes(numbered_items_pdf(120))
    statements = strain_statements(120)
    import_document(gui, journey, pdf, expected_items=120)
    with journey.step("the count matches and step 3 lists the items"):
        gui.wait_text(T("impnote.count_match", found=120, expected=120))
        wizard_step(gui, 3)
    for number in (60, 61, 95):
        with journey.step(f"select item {number} of 120: the list stays in place"):
            prefix = f"{number}. {statements[number - 1][:30]}"
            row = gui.find(regex=re.escape(prefix))
            before = row.element_info.rectangle.top
            row.click_input()
            time.sleep(1.5)
            # A read of the tree while Flutter rebuilds it (the editor opens
            # below the row) can miss the row although it stayed in place:
            # the screenshot and tree saved at the failure showed item 60
            # where it was (CI, b9444f6). Read again for a few seconds; a
            # row that left the screen stays missing.
            after_rows = gui.query(regex=re.escape(prefix))
            for _ in range(8):
                if after_rows:
                    break
                time.sleep(0.5)
                after_rows = gui.query(regex=re.escape(prefix))
            expect(after_rows, f"item {number} left the screen after the click")
            moved = after_rows[0].element_info.rectangle.top - before
            journey.facts[f"item_{number}_moved_px"] = moved
            expect(abs(moved) <= 40, f"item {number} moved {moved} px after the click")
    with journey.step("edit item 95: focus and every typed character stay"):
        field = gui.find(T("imp.edit_wording"), control_type="Edit")
        field.click_input()
        gui.keys("^{END}")                 # the end of the text, not of a visual line
        gui.keys(escape_keys(" (checked)"))
        focused = gui.focused()
        journey.facts["focused_type"] = focused.control_type
        expect(focused.control_type == "Edit", f"focus moved to {focused.control_type}")
        value = gui.value(field)
        journey.facts["edited_value_end"] = value[-30:]
        expect(value.endswith(" (checked)"), f"typed text lost: {value[-40:]!r}")
    finish_import(gui, journey)
    builder_holds(gui, journey, 120, statements[-1][:30])


# ------------------------------------------- Stage 36.5 scientific import review
COPE_GENERAL = "INVENTORY FORM: GENERAL"
COPE_SITUATIONAL = "INVENTORY FORM: SITUATIONAL"
SITUATIONAL_OPTIONS = "Not at all / Slightly / Moderately / Strongly"
GENERAL_OPTIONS = "Hardly ever / Now and then / Fairly often / Very often"


def review_form(gui: Gui, title: str, *, index: int, then: str) -> None:
    """Press "Review this form" on the card of the form ``title`` (the
    ``index``-th card), until ``then`` is on screen. Every card has a button
    of that name; its tooltip names the form, and Windows exposes a tooltip
    as an element over the button itself (as for Home's Open buttons)."""
    tip = T("imp.form.use_tip", title=title)
    try:
        holder = gui.find(regex=re.escape(tip),
                          control_type=("Button", "Group", "Custom", "Text"), timeout=15)
    except StepFailure:
        # No tooltip element: the cards stand in document order.
        print(f"  [form] no tooltip names {title!r}; using card {index + 1}", flush=True)
        holder = gui.find(T("imp.form.use"), control_type="Button", index=index)
    rect = holder.element_info.rectangle
    button = next((b for b in gui.query(T("imp.form.use"), control_type="Button")
                   if b.element_info.rectangle == rect), holder)
    button.click_input()
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline and not gui.has_text(then):
        time.sleep(0.5)
    if not gui.has_text(then):
        print(f"  [form] the click did not open {title!r}; pressing it through UI Automation",
              flush=True)
        Gui.activate(button)
    gui.wait_text(then, timeout=20)


def journey_import_cope_docx(gui: Gui, work: Path, journey: Journey) -> None:
    """Spec §14 journey 5 on the packaged EXE: a Word document with two
    60-item table forms without item numbers; both are shown, the researcher
    chooses the situational one, its own answer options are reviewed, the
    items step counts 60 and the draft holds exactly those 60 items."""
    from stage36_fixtures import generator

    docx = generator().create_docx_unnumbered(work)
    import_document(gui, journey, docx, expected_items=120, instruments=2)
    with journey.step("both forms are shown; none is chosen for the researcher"):
        gui.wait_text(T("imp.state.found"))
        gui.wait_text(T("imp.state.found_detail", items=120, forms=2, sizes="60, 60"))
        gui.wait_text(T("imp.state.choose"))
        gui.wait_text(COPE_GENERAL)
        gui.wait_text(COPE_SITUATIONAL)
        gui.wait_text(T("imp.form.options", labels=GENERAL_OPTIONS))
        gui.wait_text(T("imp.form.options", labels=SITUATIONAL_OPTIONS))
        # Stage 36.8: a step that cannot open is text, not a button (UI
        # Automation on Windows reports every button as enabled). Before the
        # choice no step-2 button exists to announce or invoke; the reason is
        # shown as text.
        journey.facts["step_2_button_before_choice"] = bool(
            gui.query(regex=r"^2\. [^\n]* · ", control_type="Button"))
        expect(not journey.facts["step_2_button_before_choice"],
               "step 2 is offered as a button before a form is chosen")
        gui.wait_text(T("imp.choose_form_first"))
    with journey.step("review the second (situational) form: its own options"):
        # Only the choice shows "form 2 of 2" (step 1's label); the options
        # are on the form's card before it, so they cannot tell a click.
        review_form(gui, COPE_SITUATIONAL, index=1,
                    then=T("imp.status.form_of", number=2, total=2))
        gui.wait_text(T("imp.scale_items", count=60))           # its scale step
        gui.wait_text(SITUATIONAL_OPTIONS)
        expect(not gui.has_text(GENERAL_OPTIONS), "the general form's options are shown")
    with journey.step("the items step counts 60 situational items"):
        wizard_step(gui, 3)
        gui.wait_text(T("imp.counts", total=60, attention=0, checked=0))
        gui.wait_text("In this invented situational case 1 I would")
        expect(not gui.has_text("In this invented general case"), "items of the other form")
    finish_import(gui, journey)
    builder_holds(gui, journey, 60, "In this invented situational case")
    with journey.step("the draft names the chosen form"):
        gui.wait_text(COPE_SITUATIONAL)


def direct_ocr(pdf: Path, language: str, out: Path | None = None, pages=(1, 2)) -> dict:
    """Read ``pages`` with the program's OCR code and runtime, as the program
    renders them, outside the program: seconds and words per page, and (into
    ``out``) the page image and Tesseract's word boxes (TSV), so that the
    reading of this engine can be replayed elsewhere. Synthetic documents only;
    a diagnostic that never fails the journey."""
    from visual_survey_review import _render_pdf_page, _run_ocr, parse_tesseract_tsv

    facts = {}
    for page in pages:
        try:
            png, dpi = _render_pdf_page(pdf.read_bytes(), page, scale=2.0, max_width=1800,
                                        rotation=0)
            started = time.monotonic()
            tsv = _run_ocr(png, language,
                           ["-c", "tessedit_create_tsv=1", "-c", "tessedit_create_txt=0"],
                           timeout=240, cancel=None, dpi=dpi)
            seconds = round(time.monotonic() - started, 1)
            words = parse_tesseract_tsv(tsv, page, language=language, rotation=0,
                                        engine="tesseract").words
            facts[f"page_{page}"] = {"seconds": seconds, "words": len(words), "dpi": round(dpi, 2)}
            if out is not None:
                out.mkdir(parents=True, exist_ok=True)
                (out / f"{pdf.stem}-p{page}.png").write_bytes(png)
                (out / f"{pdf.stem}-p{page}-{language}.tsv").write_text(tsv, encoding="utf-8")
        except Exception as error:      # a diagnostic: never fails the journey
            facts[f"page_{page}"] = f"{type(error).__name__}: {error}"
    return facts


def direct_rows(pdf: Path, language: str) -> dict:
    """The program's whole OCR reading (``ocr_scientific_pdf``) of ``pdf``,
    outside the program, with the same engine: the item numbers it finds.
    A diagnostic that never fails the journey; synthetic documents only."""
    from visual_survey_review import ocr_scientific_pdf

    started = time.monotonic()
    try:
        review = ocr_scientific_pdf(pdf.read_bytes(), pdf.name, [1, 2], language)
        numbers = [q.number for x in review.instruments for q in x.questions]
        return {"items": len(numbers), "numbers_1_to_52": numbers == list(range(1, 53)),
                "seconds": round(time.monotonic() - started, 1)}
    except Exception as error:      # a diagnostic: never fails the journey
        return {"error": f"{type(error).__name__}: {error}"}


def process_cpu_seconds(pid: int | None) -> float | None:
    """User plus kernel processor seconds a process has used so far (Windows)."""
    if not pid or os.name != "nt":
        return None
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.windll.kernel32
    handle = kernel32.OpenProcess(0x1000, False, pid)   # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return None
    try:
        times = [wintypes.FILETIME() for _ in range(4)]
        if not kernel32.GetProcessTimes(handle, *(ctypes.byref(t) for t in times)):
            return None
        return sum(((t.dwHighDateTime << 32) | t.dwLowDateTime) / 1e7 for t in times[2:])
    finally:
        kernel32.CloseHandle(handle)


def program_cpu_cores(gui: Gui, seconds: float = 6.0) -> float | None:
    """Processor cores the program uses while this driver only waits: no UI
    Automation queries, no input. The baseline for a reading's profile."""
    pid = gui.window_pid or (gui.process.pid if gui.process is not None else None)
    before, started = process_cpu_seconds(pid), time.monotonic()
    time.sleep(seconds)
    after = process_cpu_seconds(pid)
    if before is None or after is None:
        return None
    return round((after - before) / (time.monotonic() - started), 2)


def latest_profile(gui: Gui, after: set | None = None) -> dict | None:
    """The newest reading profile the program wrote (ocr_profile), as a
    compact fact: total, per-stage seconds, engine runs, the event-loop
    stall; ``after`` = file names already seen."""
    folder = gui.out / "ocr-profiles"
    files = sorted(p for p in folder.glob("ocr-profile-*.json") if p.name not in (after or set()))
    if not files:
        return None
    data = json.loads(files[-1].read_text(encoding="utf-8"))
    return {
        "file": files[-1].name, "total_seconds": data["total_seconds"],
        "stages": {k: v["seconds"] for k, v in data["stages"].items()},
        "unaccounted_seconds": data["unaccounted_seconds"],
        "engine_runs": [{k: r.get(k) for k in ("seconds", "cpu_seconds", "peak_memory_bytes")}
                        for r in data["engine_runs"]],
        "event_loop_max_stall_seconds": data["event_loop_max_stall_seconds"],
        "renders": data["renders"], "peak_memory_bytes": data["peak_memory_bytes"],
        "process_cpu_seconds": data["process_cpu_seconds"], "max_threads": data["max_threads"],
        "program_cpu_cores": round(data["process_cpu_seconds"] / data["total_seconds"], 2)
        if data["total_seconds"] else None,
        "items": data["facts"].get("items"),
    }


UNPRINTED = (9, 21)          # items of the form that stand there without a number


def journey_import_gap(gui: Gui, work: Path, journey: Journey) -> None:
    """D50 on the packaged program: a form of 28 items, two of them without
    their number. Both gaps are named with what the source has there; the
    items are added from it, and the draft holds the 28 statements in the
    order of the source."""
    from synthetic_documents import numbered_items_pdf, strain_statements

    statements = strain_statements(28)
    pdf = work / "synthetic_unnumbered_items.pdf"
    pdf.write_bytes(numbered_items_pdf(28, unprinted=UNPRINTED))
    import_document(gui, journey, pdf, expected_items=26)
    with journey.step("the document says 28 items, and two are missing"):
        gui.wait_text(T("impnote.count_mismatch", found=26, expected=28))
        wizard_step(gui, 3)
    for number in UNPRINTED:
        with journey.step(f"item {number} is named with its text in the source, and added"):
            gui.wait_text(T("imp.gap.found", text=statements[number - 1]))
            gui.click(T("imp.gap.add_number", number=number), control_type="Button")
            gui.wait_text(T("imp.add.title", number=number))
            gui.click(T("imp.add.do"), control_type="Button")
            gui.wait_text(T("imp.add.done", number=number), scroll=False)
    with journey.step("the document's own count is met"):
        wizard_step(gui, 1)
        gui.wait_text(T("impnote.count_match", found=28, expected=28))
    finish_import(gui, journey)
    builder_holds(gui, journey, 28, statements[-1])
    with journey.step("the draft has the statements of the source, in their order"):
        prompts = [q["prompt"] for q in saved_drafts(gui)[0]["questions"]]
        journey.facts["added"] = {n: prompts[n - 1] for n in UNPRINTED}
        expect(prompts == statements, f"the draft differs from the source: {prompts}")


def in_sight(gui: Gui, text: str, timeout: float = 5) -> bool:
    """The line ``text`` comes to stand in the visible part, without being
    looked for."""
    deadline = time.monotonic() + timeout
    while True:
        if any(text in shown.split("\n") and gui.clickable(element)
               for element, shown in screen_texts(gui)):
            return True
        if time.monotonic() > deadline:
            return False
        time.sleep(0.3)


def journey_import_parts(gui: Gui, work: Path, journey: Journey) -> None:
    """D51 on the packaged program: three questions about the respondent,
    then a form that is numbered from 1 again, and a numbered line of thanks
    under it. Both lists are read as forms; an item reached with the keyboard
    opens in sight; the line is no item, it is left out, put back and left out
    again, and the draft holds the 20 statements."""
    from synthetic_documents import (
        ABOUT_THE_RESPONDENT, THANKS, numbered_items_pdf, strain_statements,
    )

    statements, title = strain_statements(20), "Synthetic Daily Strain Form"
    pdf = work / "synthetic_questionnaire_in_parts.pdf"
    pdf.write_bytes(numbered_items_pdf(20, above=ABOUT_THE_RESPONDENT, note=THANKS))
    import_document(gui, journey, pdf, expected_items=24, instruments=2)
    with journey.step("the questions about the respondent are a form of their own"):
        gui.wait_text(T("imp.state.found_detail", items=24, forms=2, sizes="3, 21"))
        review_form(gui, title, index=1, then=T("imp.status.form_of", number=2, total=2))
    with journey.step("Alt+Down opens the next item in sight, nine times"):
        # The page scrolled to where the row had stood before the item above it
        # was closed: every time, and after a first repair now and then (run
        # 51698329113).
        wizard_step(gui, 3)
        row, _ = find_text(gui, f"1. {statements[0]}")
        row.click_input()
        expect(in_sight(gui, f"1. {T('q.editor')}"), "item 1 did not open in sight")
        for number in range(2, 11):
            gui.keys("%{DOWN}")
            expect(in_sight(gui, f"{number}. {T('q.editor')}"),
                   f"item {number} did not open in sight after Alt+Down")
    with journey.step("the line of thanks is no item: left out, and named in the list"):
        row, _ = find_text(gui, regex=r"(?:^|\n)21\. ")
        row.click_input()
        find_text(gui, f"21. {T('q.editor')}", exact=True)      # not the item that was open before
        gui.click(T("imp.drop"), control_type="Button")
        gui.wait_text(T("imp.drop.done", number=21), scroll=False)
        gui.wait_text(T("imp.drop.row", text=THANKS))
    with journey.step("put back, and left out again"):
        gui.click(T("imp.drop.undo"), control_type="Button")
        gui.wait_text(T("imp.drop.undone", number=21), scroll=False)
        expect(in_sight(gui, f"21. {T('q.editor')}"), "the item that was put back is out of sight")
        gui.click(T("imp.drop"), control_type="Button")
        gui.wait_text(T("imp.drop.done", number=21), scroll=False)
    with journey.step("the document's own count is met"):
        wizard_step(gui, 1)
        gui.wait_text(T("impnote.count_match", found=20, expected=20))
    finish_import(gui, journey)
    builder_holds(gui, journey, 20, statements[-1])
    with journey.step("the draft has the statements of the form, in their order"):
        prompts = [q["prompt"] for q in saved_drafts(gui)[0]["questions"]]
        journey.facts["draft"] = {"questions": len(prompts), "last": prompts[-1]}
        expect(prompts == statements, f"the draft differs from the source: {prompts}")


def journey_import_whole(gui: Gui, work: Path, journey: Journey) -> None:
    """D52 on the packaged program: a questionnaire of three parts, each
    numbered from 1, is taken as one: the keyboard goes on from the last
    question of a part to the first one of the next, the confirmations are
    given once, and the draft has a page for each part with its heading."""
    from synthetic_documents import (
        ABOUT_THE_DAY, ABOUT_THE_RESPONDENT, numbered_items_pdf, strain_statements,
    )

    without_number = lambda line: line.partition(". ")[2]  # noqa: E731
    parts = [(ABOUT_THE_RESPONDENT[0], list(map(without_number, ABOUT_THE_RESPONDENT[1:]))),
             ("Synthetic Daily Strain Form", strain_statements(12)),
             (ABOUT_THE_DAY[0], list(map(without_number, ABOUT_THE_DAY[1:])))]
    pdf = work / "synthetic_questionnaire_of_three_parts.pdf"
    pdf.write_bytes(numbered_items_pdf(12, above=ABOUT_THE_RESPONDENT, below=ABOUT_THE_DAY))
    import_document(gui, journey, pdf, expected_items=17, instruments=3)
    with journey.step("nothing is joined by itself; all parts are taken with one button"):
        gui.wait_text(T("imp.state.found_detail", items=17, forms=3, sizes="3, 12, 2"))
        gui.wait_text(T("imp.state.choose"))
        gui.click(T("imp.parts.all"), control_type="Button")
        gui.wait_text(T("imp.parts.taken", count=3, total=17), scroll=False)
    with journey.step("Alt+Down goes through the questions of all parts, each in sight"):
        wizard_step(gui, 3)
        gui.wait_text(T("imp.filter.all", count=17))
        for title, prompts in parts:
            for number, prompt in enumerate(prompts, 1):
                gui.keys("%{DOWN}")
                expect(in_sight(gui, f"{number}. {T('q.editor')}")
                       and in_sight(gui, f"{number}. {prompt}"),
                       f"question {number} of {title!r} did not open in sight")
    with journey.step("a part is opened by its heading"):
        gui.click(regex=rf"^{re.escape(parts[0][0])}(?:\n|$)",
                  control_type=("Button", "Group", "Custom", "Text"))
        gui.wait_text(f"1. {parts[0][1][0]}")
    finish_import(gui, journey)
    builder_holds(gui, journey, 17, parts[-1][1][-1])
    with journey.step("one draft: a page for each part, with its heading"):
        questions = saved_drafts(gui)[0]["questions"]
        pages = [(title, [q["prompt"] for q in questions if q["page"] == page])
                 for page, title in dict.fromkeys((q["page"], q["page_title"]) for q in questions)]
        journey.facts["draft"] = {"questions": len(questions),
                                  "pages": [[title, len(prompts)] for title, prompts in pages],
                                  "names": [questions[0]["key"], questions[-1]["key"]]}
        expect(pages == parts, f"the draft differs from the source: {pages}")
        expect(len({q["key"] for q in questions}) == 17, "two questions have the same name")


def journey_import_unnumbered(gui: Gui, work: Path, journey: Journey) -> None:
    """D53 on the packaged program: three ordinary questions and a table of
    eight statements, none of them with a number, and a last row of the table
    that is no statement. The program reads nine rows and offers the three
    questions; the researcher takes them, leaves the last row out and compares
    two items with the source. The confirmation, the draft on disk, the page
    and the questionnaire file have the same counts, and the draft has exactly
    the eleven questions. Then two questions are changed at once, and back."""
    import table_questionnaires as tq

    word, pdf = work / "synthetic_without_numbers.docx", work / "synthetic_without_numbers.pdf"
    word.write_bytes(tq.as_docx(tq.eleven()))
    pdf.write_bytes(tq.as_pdf(tq.eleven()))
    intended = tq.intended()
    counts = {"read": 9, "left_out": 1, "added": 3, "taken": 11, "compared": 2}
    import_document(gui, journey, word, expected_items=9)
    with journey.step("Word: the questions beside the table are offered, not lost"):
        gui.wait_text(T("imp.plain.found", count=3))
    import_document(gui, journey, pdf, expected_items=9)
    with journey.step("PDF: the questions beside the table are offered, and taken"):
        gui.wait_text(T("imp.plain.found", count=3))
        gui.click(T("imp.plain.take_all", count=3), control_type="Button")
        gui.wait_text(T("imp.plain.taken", count=3), scroll=False)
    with journey.step("the last row of the table is no statement: left out"):
        row, _ = find_text(gui, regex=r"(?:^|\n)12\. ")
        row.click_input()
        find_text(gui, f"12. {T('q.editor')}", exact=True)
        gui.click(T("imp.drop"), control_type="Button")
        gui.wait_text(T("imp.drop.done", number=12), scroll=False)
        gui.wait_text(T("imp.drop.row", text=tq.THANKS["en"]))
    with journey.step("the first and the last item are compared with the source"):
        for number in (1, 11):
            row, _ = find_text(gui, f"{number}. {intended[number - 1][0]}", first="up")
            row.click_input()
            # Exactly: "1. Question editor" is in "11. Question editor" too.
            find_text(gui, f"{number}. {T('q.editor')}", exact=True)
            gui.check(T("imp.item_reviewed"))
        seen = read_counts(gui, checked=2)
        journey.facts["counts"] = seen
        expect((seen["total"], seen["checked"]) == (11, 2), f"the counts at the foot: {seen}")
    with journey.step("the confirmation says what became of every item"):
        wizard_step(gui, 4)
        for name in (*counts, "not_compared"):
            gui.wait_text(T(f"imp.sum.{name}"))
        gui.wait_text(T("imp.sum.hint"))
    finish_import(gui, journey)
    builder_holds(gui, journey, 11, intended[-1][0])
    with journey.step("the draft has the eleven questions, and the same counts"):
        draft = saved_drafts(gui)[0]
        found = [(q["prompt"], tq.answers(q)) for q in draft["questions"]]
        journey.facts["draft"] = {"questions": len(found), "items": draft["about"]["source"]["items"]}
        expect(found == intended, f"the draft differs from the source: {found}")
        kept = {name: draft["about"]["source"]["items"].get(name) for name in counts}
        expect(kept == counts, f"the counts of the draft: {kept}")
        gui.click(T("q.start_item"), control_type=("Button", "Text"))
        gui.wait_text(T("q.origin.items", **counts))
    with journey.step("so has the questionnaire file"):
        path = work / "without_numbers.questionnaire.json"
        path.unlink(missing_ok=True)
        gui.click(T("qfile.save"), control_type=ICON)
        gui.wait_text(T("qfile.rights_warning"))
        gui.click(T("qfile.rights.own"), control_type="RadioButton")
        gui.click(T("qfile.save"), control_type="Button")
        gui.file_dialog(path, save=True)
        gui.wait_text(path.name, timeout=40)
        data = json.loads(path.read_text(encoding="utf-8"))
        kept = {name: data["source"]["items"].get(name) for name in counts}
        expect((len(data["questions"]), kept) == (11, counts),
               f"the file: {len(data['questions'])} questions, {kept}")
    with journey.step("two questions at once are marked as reverse-keyed, and that is undone"):
        gui.click(T("q.several"), control_type=ICON)
        gui.wait_text(T("q.several.all"))           # before that a click opens a question
        for number in (4, 7):
            row, _ = find_text(gui, intended[number - 1][0])
            row.click_input()
            gui.wait_text(T("q.several.title", count=1 if number == 4 else 2, total=11))
        gui.click(T("q.several.reverse_on"), control_type="Button")
        gui.wait_text(T("q.did.reverse", questions="2 questions"))
        marked = [i for i, q in enumerate(saved_drafts(gui)[0]["questions"], 1)
                  if q.get("reverse_scored")]
        expect(marked == [4, 7], f"reverse-keyed on disk: {marked}")
        gui.click(T("q.undo"), control_type="Button")
        gui.click(T("q.several.done"), control_type="Button")
        gui.wait_text(T("q.state.saved"))
        expect(wait_for(lambda: saved_drafts(gui)[0]["questions"] == draft["questions"], timeout=15),
               "the questions are not as they were")


def journey_import_scan_lv(gui: Gui, work: Path, journey: Journey) -> None:
    """Spec §14 journey 6 on the packaged EXE: a scanned Latvian 52-item
    table without a text layer is detected, read with the bundled local OCR
    in Latvian, offers its legend as one documented (unconfirmed) scale and
    becomes a draft of exactly 52 items after the researcher's review."""
    from stage36_fixtures import generator
    from workspace_questionnaires import ocr_language_options

    pdf = generator().create_lv_table_scan_pdf(work)
    # The bundled engine's own reading of both pages, with no interface around
    # it: its speed, and its word boxes kept with the evidence (gui.out/ocr),
    # so that a reading that differs from Linux can be replayed there.
    journey.facts["direct_ocr_lav"] = direct_ocr(pdf, "lav", gui.out / "ocr")
    print(f"  [ocr] Latvian outside the program: {journey.facts['direct_ocr_lav']}", flush=True)
    # The same table set in a Times-like font (STIX), read by this engine with
    # the program's code: before 36.7 that typeface lost rows on Windows.
    stix = generator().create_lv_table_scan_pdf(work, "stix")
    journey.facts["stix_table_outside_program"] = direct_rows(stix, "lav")
    print(f"  [ocr] Times-like table outside the program: "
          f"{journey.facts['stix_table_outside_program']}", flush=True)
    import_document(gui, journey, pdf, shows=T("imp.state.scan"))
    with journey.step("the scan is detected: local OCR is offered with its language"):
        gui.wait_text(T("imp.scan.detail", pages="Pages 1 and 2"))
        gui.find(T("imp.ocr_run"), control_type="Button")
    with journey.step("read it with local OCR in Latvian (lav)"):
        options = [label for _, label in ocr_language_options("en")]
        gui.choose(T("imp.ocr_language"), T("imp.ocr_lang.lav"), options=options)
        # The program's processor use while it only shows the page, as the
        # baseline for the reading's own (program_cpu_cores of the profile).
        journey.facts["program_cpu_cores_idle"] = program_cpu_cores(gui)
        journey.facts["logical_processors"] = os.cpu_count()
        seen = {p.name for p in (gui.out / "ocr-profiles").glob("*.json")}
        gui.click(T("imp.ocr_run"), control_type="Button")
        started = time.monotonic()
        # Whatever the reading gives is recorded before it is checked.
        gui.wait_text(T("imp.state.ocr_used", pages="pages 1 and 2",
                        ocr=T("imp.ocr_lang.lav")), timeout=600)
        # Until UI Automation shows the result (this driver's polling and
        # scrolling included); the program's own timings are the profile.
        journey.facts["ocr_in_program_seconds"] = round(time.monotonic() - started, 1)
        journey.facts["ocr_profile_first"] = latest_profile(gui, seen)
        print(f"  [ocr] in the program (first reading): {journey.facts['ocr_profile_first']}",
              flush=True)
        journey.facts["candidates_in_program"] = [
            text for text in gui.texts() if "candidate items" in text][:3]
        gui.wait_text(T("imp.read_ok", instruments=1, items=52, name=pdf.name), timeout=30)
    with journey.step("52 candidates; the OCR stays a visible fact"):
        gui.wait_text("52 candidate items")
        gui.wait_text(T("imp.state.ocr_used", pages="pages 1 and 2",
                        ocr=T("imp.ocr_lang.lav")))
    with journey.step("read it again in the same program (warm): the same 52 candidates"):
        seen = {p.name for p in (gui.out / "ocr-profiles").glob("*.json")}
        gui.click(T("imp.ocr_again"), control_type="Button")
        deadline = time.monotonic() + 300
        while time.monotonic() < deadline and latest_profile(gui, seen) is None:
            time.sleep(0.5)
        journey.facts["ocr_profile_again"] = latest_profile(gui, seen)
        print(f"  [ocr] in the program (read again): {journey.facts['ocr_profile_again']}",
              flush=True)
        expect(journey.facts["ocr_profile_again"] is not None, "the second reading wrote no profile")
        expect(journey.facts["ocr_profile_again"]["items"] == 52,
               f"{journey.facts['ocr_profile_again']['items']} candidates on the second reading")
        gui.wait_text("52 candidate items", timeout=60)
    with journey.step("the legend is offered as one documented scale for all 52 items"):
        wizard_step(gui, 2)
        gui.wait_text(T("imp.scale_items", count=52))
        gui.wait_text(T("imp.evidence.legend"))
        scales = gui.query(T("imp.apply_scale"), control_type="Button")
        journey.facts["documented_scales"] = len(scales)
        expect(len(scales) == 1, f"{len(scales)} scales offered instead of one")
    finish_import(gui, journey)
    builder_holds(gui, journey, 52)


def answer_form(gui: Gui, group: str, stress: str, age: int) -> None:
    """Fill in the questionnaire form in its dialog, like a respondent."""
    from survey_storage import likert_choices
    from survey_ui import _template_questions

    questions = {q["key"]: q for q in _template_questions("psychology")}
    labels = dict(likert_choices(questions["stress_q1"]))
    gui.check(questions["consent"]["prompt"])
    gui.type_into(T("q.your_answer"), str(age), index=0)
    gui.click(group, control_type=("RadioButton", "Text"), index=0)
    gui.click(T("common.no"), control_type=("RadioButton", "Text"), index=0)
    # Each rating under its own question ("6. Fictional stress statement 1 *"):
    # the form scrolls, so the n-th "4 — Often" on screen is not item n.
    numbers = [i + 1 for i, q in enumerate(_template_questions("psychology"))
               if str(q.get("key", "")).startswith("stress_q")]
    for number in numbers:
        rate(gui, number, labels[int(stress)])


def rate(gui: Gui, number: int, option: str) -> None:
    """Click ``option`` of question ``number`` in the open form."""
    heading = gui.find(regex=rf"^{number}\. ", control_type="Text")
    for _ in range(12):
        top = heading.element_info.rectangle.bottom
        below = sorted((e for e in gui.query(option, control_type="RadioButton")
                        if e.element_info.rectangle.top >= top),
                       key=lambda e: e.element_info.rectangle.top)
        if below and gui.clickable(below[0]):
            rect = below[0].element_info.rectangle
            below[0].click_input(coords=(min(20, rect.width() // 2), rect.height() // 2))
            time.sleep(0.6)
            return
        gui.wheel(-2)                     # bring the options of this question up
    raise StepFailure(f"{option!r} of question {number} is not on screen")


def open_project_a(gui: Gui, journey: Journey) -> None:
    with journey.step("open project A (its dataset is in use)"):
        open_project(gui, "Fictional study A")
        gui.wait_text("sample_ancova.csv")


def journey_responses(gui: Gui, work: Path, journey: Journey) -> None:
    open_project_a(gui, journey)
    with journey.step("start a small questionnaire from a template"):
        questionnaires(gui)
        # The template button (named "Continue" before SAI Phase 1, audit N10).
        gui.click(T("q.template.use"), control_type=("Button", "Text"))
        gui.type_into(T("q.survey_title"), "Fictional wellbeing pilot")
        gui.wait_text(T("q.state.saved"))
    with journey.step("publish it in the project"):
        gui.click(T("q.publish"), control_type="Button")
        gui.click(T("q.publish").rstrip("…"), control_type="Button", index=0, timeout=8)
        gui.wait_text(T("q.publish_ok", title="Fictional wellbeing pilot"))
    for respondent, (group, stress) in enumerate((("A", "2"), ("B", "4"), ("A", "3"))):
        with journey.step(f"collect response {respondent + 1} in the form"):
            opener = gui.click(T("q.collect"), control_type=("Button", "Text"), index=0)

            def form(wait):
                # Flutter names an open dialog "Alert"; the page behind it is hidden.
                deadline = time.monotonic() + wait
                while time.monotonic() < deadline:
                    found = gui.query("Alert", control_type=("Group", "Pane", "Window", "Custom"))
                    if found:
                        return found[-1]
                    time.sleep(0.5)
                return None

            alert = form(8)
            if alert is None:
                print("  [form] the click did not open the response form; pressing the "
                      "button through UI Automation", flush=True)
                Gui.activate(opener)
                alert = form(10)
            if alert is None:
                gui.log_screen("the response form did not open")
            expect(alert is not None, "the response form did not open")
            r = alert.element_info.rectangle
            buttons = [b.element_info.rectangle.top
                       for b in gui.query(T("common.cancel"), control_type="Button")
                       if r.left <= b.element_info.rectangle.left <= r.right]
            # The questions scroll above the dialog's buttons.
            dialog = (r.left, r.top, r.right, (min(buttons) - 6) if buttons else r.bottom)
            print(f"  [form] the response form is open at {dialog}", flush=True)
            with gui.within(dialog):
                answer_form(gui, group, stress, 30 + respondent)
            with gui.within((r.left, r.top, r.right, r.bottom)):
                gui.click(T("q.collect"), control_type="Button")
            gui.wait_text(T("run.done"))
    save_via_dialog(gui, journey, T("q.export_responses"), work / "pilot_responses.csv",
                    kind="csv", contains=("stress_q1",))
    with journey.step("the codebook is written next to the CSV"):
        journey.facts["codebook"] = verify_saved(work / "pilot_responses_codebook.json",
                                                 kind="json")
        rows = (work / "pilot_responses.csv").read_text(encoding="utf-8-sig").strip().splitlines()
        expect(len(rows) == 4, f"3 responses expected in the CSV, found {len(rows) - 1}")
        # What was typed is what is stored: up to run 51383745323 the form kept
        # one digit of a typed number, and this journey did not look.
        from csv import DictReader

        stored = [(r["age"], r["group"], r["stress_q1"]) for r in DictReader(rows)]
        journey.facts["stored_answers"] = stored
        expect(stored == [("30", "A", "2"), ("31", "B", "4"), ("32", "A", "3")],
               f"the stored age, group and rating are not those given: {stored}")
    with journey.step("analyze the responses: asked first, explicitly named"):
        gui.click(T("q.analyze_responses"), control_type="Button", index=0)
        gui.click(T("responses.use"), control_type="Button")
        gui.wait_text(T("responses.name", title="Fictional wellbeing pilot"))
    with journey.step("both datasets stay in the project"):
        nav(gui, "nav.project")
        gui.wait_text("sample_ancova.csv")
        gui.wait_text(T("responses.name", title="Fictional wellbeing pilot"))
    with journey.step("return to the original dataset with its levels"):
        gui.click(T("source.use"), control_type=("Button", "Text"), index=0)
        gui.wait_text(T("source.now_using", name="sample_ancova.csv"))


# Interface identifiers that must never reach the screen untranslated.
RAW_KEY = re.compile(r"\b(?:block|why|alt|design|role|rec|goal|disabled|level)\.[a-z_]+\b")


def journey_blocked_design(gui: Gui, work: Path, journey: Journey) -> None:
    """A design the methods cannot accept is refused in words (never a raw
    identifier such as ``block.level_mismatch``) and nothing can be run;
    choosing a suitable variable lifts the refusal."""
    open_project_a(gui, journey)
    with journey.step("guided analysis: compare groups"):
        nav(gui, "nav.analyze")
        gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
        with contextlib.suppress(StepFailure):     # a question is already chosen
            gui.click(T("analyze.change_goal"), control_type=("Button", "Text"), timeout=4)
        # A question tile is named by its title, its explanation and its tooltip.
        gui.click(regex="^" + re.escape(T("goal.compare")) + r"\b",
                  control_type=("Button", "Text", "Group", "Custom"))
    with journey.step("a quantitative group variable is refused in words"):
        # Stage 36: outcomes are a multiple choice (one or more).
        gui.check(option_label("wellbeing", "scale"))
        gui.choose(T("role.group"), option_label("age", "scale"), options=ANCOVA_OPTIONS)
        gui.wait_text(T("design.blocked"))
        gui.wait_text("age is quantitative")
        raw = [text for text in gui.texts() if RAW_KEY.search(text)]
        expect(not raw, f"untranslated identifiers on screen: {raw[:3]}")
        expect(not gui.query(regex=r"^" + re.escape(T("rec.run", method="")),
                             control_type="Button"),
               "a run button is offered for a refused design")
        gui.shot("blocked-design")
    with journey.step("a categorical group lifts the refusal"):
        gui.choose(T("role.group"), option_label("group", "nominal"), options=ANCOVA_OPTIONS)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline and gui.has_text(T("design.blocked")):
            time.sleep(0.5)
        expect(not gui.has_text(T("design.blocked")), "the refusal stayed after the correction")


# ------------------------------------------- installed application (#44)
PREVIEW_PROJECT = "Preview-era study (fictional)"
PREVIEW_SURVEY = "Preview-era questionnaire (fictional)"
INSTALLED_PROJECT = "Installed study (fictional)"


def _snapshot(folder: Path) -> dict[str, str]:
    import hashlib

    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()
            and not p.name.endswith("-shm") and not (p.name.endswith("-wal") and p.stat().st_size == 0)}


def seed_preview_data() -> tuple[Path, str]:
    """What a preview build left in Flet's per-user folder ("Your Company"):
    a project with a dataset and a questionnaire with a response. Synthetic."""
    import legacy_data
    import project_store as ps
    from survey_storage import create_survey, submit_response

    folder = Path(os.environ["APPDATA"]).joinpath(*legacy_data.PREVIEW_FOLDER)
    store = ps.ProjectStore(folder / "projects")
    info = store.create(PREVIEW_PROJECT)
    with store.open(info.id) as project:
        project.add_question("Does a fictional routine relate to stress?")
        project.import_dataset(ROOT / "examples" / "sample_scale.csv", mode="copy")
    ps._OPEN.clear()
    questions = [{"key": "group", "kind": "single_choice", "prompt": "Synthetic group",
                  "required": True, "options": ["A", "B"]}]
    survey = create_survey(folder / "surveys", PREVIEW_SURVEY, "Fictional", questions)
    submit_response(folder / "surveys", survey.survey_id, {"group": "A"})
    return folder, info.id


def _luminance(rgb) -> float:
    def channel(value: int) -> float:
        c = value / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = rgb[:3]
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def measured_contrast(image) -> dict:
    """WCAG contrast of the text in a screenshot ``image`` (a PIL image of
    one text element): the background is the most frequent colour, the text
    the colour of the core of its strokes, i.e. of the 1 % of the pixels
    farthest from the background in luminance (anti-aliased edges lie
    between the two; a stray pixel does not decide). Issue #80 (P1):
    measured on the installed program's own pixels, not on the colours the
    code asks for."""
    pixels = list(image.convert("RGB").getdata())
    if not pixels:
        return {"ratio": 1.0, "background": None, "text": None}
    counts: dict = {}
    for pixel in pixels:
        counts[pixel] = counts.get(pixel, 0) + 1
    background = max(counts, key=counts.get)
    base = _luminance(background)

    def ratio(pixel) -> float:
        a = _luminance(pixel)
        return (max(a, base) + 0.05) / (min(a, base) + 0.05)

    seen, text = 0, background
    for colour in sorted(counts, key=ratio, reverse=True):
        seen += counts[colour]
        text = colour
        if seen >= 0.01 * len(pixels):
            break
    return {"ratio": round(ratio(text), 2), "background": "#%02X%02X%02X" % background,
            "text": "#%02X%02X%02X" % text}


def element_contrast(gui: Gui, element) -> dict:
    """:func:`measured_contrast` of ``element``'s rectangle on the screen."""
    box = element.element_info.rectangle
    left, top, right, bottom = gui.window_box()
    crop = (max(box.left, left) - left, max(box.top, top) - top,
            min(box.right, right) - left, min(box.bottom, bottom) - top)
    return measured_contrast(gui.grab().crop(crop))


def journey_legacy_migration(gui: Gui, work: Path, journey: Journey) -> None:
    """A researcher who used a preview build installs the application: the
    first start offers to copy the earlier data, copies and checks it, and
    leaves the originals as they were."""
    import data_ui

    expect(gui.real_data, "run installed journeys with --real-data")
    with journey.step("leave data where a preview build kept it"):
        gui.stop()
        folder, project_id = seed_preview_data()
        before = _snapshot(folder)
        journey.facts["preview_folder"] = str(folder)
    with journey.step("the first start offers to copy it"):
        gui.start(ready=data_ui.t("en", "title"))
        gui.wait_text(PREVIEW_PROJECT, scroll=False)
        gui.wait_text(PREVIEW_SURVEY, scroll=False)
        gui.shot("earlier data offered")
    with journey.step("the dialog's texts measured on screen (contrast)"):
        # Issue #80 (P1): light text stood on a near-white surface. The
        # title, the body and the path are measured on the screenshot of
        # their own rectangles (WCAG AA, 4.5:1). The dialog's title sits
        # where the page's context bar is, which Gui.find does not count as
        # clickable: visible=False, only its rectangle is read. The verdict
        # comes after the dialog is closed, so that a failure here never
        # leaves the modal dialog over the next journey.
        measured = {}
        # The path as the dialog writes it (the folder the program found,
        # which may be spelled otherwise than the driver's): by its place.
        path = "^" + re.escape(str(folder)) + "$|" + re.escape(r"\Your Company" + "\\")
        for role, name, regex in (("title", data_ui.t("en", "title"), None),
                                  ("body", data_ui.t("en", "found"), None),
                                  ("path", None, path)):
            try:
                element = gui.find(name, regex=regex, scroll=False, visible=False,
                                   timeout=10)
                measured[role] = element_contrast(gui, element)
            except Exception as error:          # judged below, after Close
                measured[role] = {"ratio": 0.0, "error": f"{type(error).__name__}: {error}"}
        journey.facts["migration_contrast"] = measured
    with journey.step("copy it and see every copy checked"):
        gui.click(data_ui.t("en", "copy"), control_type="Button")
        gui.wait_text("Each copy was checked against its original", timeout=90, scroll=False)
        gui.shot("earlier data copied")
        gui.click(data_ui.t("en", "close"), control_type="Button")
    with journey.step("the dialog's texts were readable (WCAG AA, 4.5:1)"):
        low = {role: m for role, m in measured.items() if m["ratio"] < 4.5}
        expect(not low, f"text below 4.5:1 in the migration dialog: {low}")
    with journey.step("the copied project opens"):
        open_project(gui, PREVIEW_PROJECT)
    with journey.step("the copies are in the data folder, the originals unchanged"):
        data = Path(os.environ["LOCALAPPDATA"]) / "StatisticalResearchAssistant"
        expect((data / "projects" / project_id / "project.sqlite3").is_file(),
               f"no copy of the project in {data}")
        expect(len(list((data / "surveys").glob("survey_*.sqlite3"))) == 1,
               "the questionnaire was not copied")
        expect(_snapshot(folder) == before, "the preview folder changed")
        journey.facts.update(data_folder=str(data), copied_project=project_id)
    with journey.step("the next start does not ask again"):
        gui.stop()
        gui.start()
        expect(not gui.has_text(data_ui.t("en", "title")), "the copy was offered again")


def journey_installed_data(gui: Gui, work: Path, journey: Journey) -> None:
    """A project created in the installed application lives in the per-user
    data folder; the program folder gains nothing (updates and uninstalling
    can therefore never touch research data)."""
    expect(gui.real_data, "run installed journeys with --real-data")
    program = gui.exe.parent
    data = Path(os.environ["LOCALAPPDATA"]) / "StatisticalResearchAssistant"
    before = {p.relative_to(program).as_posix() for p in program.rglob("*")
              if p.is_file() and "__pycache__" not in p.parts}
    create_project(gui, journey, INSTALLED_PROJECT)
    with journey.step("the project is in the per-user data folder"):
        gui.stop()
        import sqlite3

        titles = []
        for db in (data / "projects").glob("*/project.sqlite3"):
            with contextlib.closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
                titles.append(con.execute("SELECT title FROM project").fetchone()[0])
        expect(INSTALLED_PROJECT in titles, f"{INSTALLED_PROJECT} is not in {data}: {titles}")
        after = {p.relative_to(program).as_posix() for p in program.rglob("*")
                 if p.is_file() and "__pycache__" not in p.parts}
        expect(after == before, f"the program folder gained files: {sorted(after - before)[:10]}")
        journey.facts.update(data_folder=str(data), projects=titles)
    with journey.step("it reopens after a restart"):
        gui.start()
        open_project(gui, INSTALLED_PROJECT)


# ------------------------------------------------ in-app updates (#45)
_UPDATE_SERVER = None


def update_server():
    """The local update server of test builds (tools/update_test_server.py)."""
    global _UPDATE_SERVER
    if _UPDATE_SERVER is None:
        from update_test_server import UpdateTestServer

        _UPDATE_SERVER = UpdateTestServer(Path(os.environ["SRA_E2E_UPDATE_ROOT"]), 8765).start()
    return _UPDATE_SERVER


def check_for_updates(gui: Gui, expected: str, *, scenario: str, fault=None) -> None:
    import update_ui

    server = update_server()
    server.scenario, server.fault = scenario, fault
    nav(gui, "nav.settings")
    gui.click(update_ui.t("en", "check"), control_type="Button")
    gui.wait_text(expected, timeout=90, scroll=False)


def close_dialog(gui: Gui) -> None:
    import update_ui

    gui.click(update_ui.t("en", "close"), control_type="Button")
    time.sleep(1)


def journey_update_refusals(gui: Gui, work: Path, journey: Journey) -> None:
    """Updates that must never be installed are refused in words, and the
    program keeps working: another signer, an older version, a damaged file."""
    import update_ui

    expect(gui.real_data, "run update journeys with --real-data")
    data = Path(os.environ["LOCALAPPDATA"]) / "StatisticalResearchAssistant"
    with journey.step("update information signed with another key is rejected"):
        check_for_updates(gui, "is not signed by the publisher of this application",
                          scenario="tampered")
        gui.shot("another signer rejected")
        close_dialog(gui)
    with journey.step("an older version is never offered (no downgrade)"):
        check_for_updates(gui, update_ui.t("en", "latest", version=os.environ["SRA_E2E_UPDATE_FROM"]),
                          scenario="older")
        gui.shot("older version not offered")
        close_dialog(gui)
    with journey.step("a damaged download is deleted and nothing is started"):
        target = os.environ["SRA_E2E_UPDATE_TO"]
        check_for_updates(gui, update_ui.t("en", "available", version=target), scenario="good")
        update_server().fault = "corrupt"
        gui.click(update_ui.t("en", "update_now"), control_type="Button")
        gui.wait_text("does not match the published checksum", timeout=240, scroll=False)
        gui.shot("damaged download refused")
        expect(gui.process is not None and gui.process.poll() is None, "the program stopped")
        expect(not list((data / "updates").glob("*.exe")), "a damaged installer was kept")
        update_server().fault = None
        gui.click(update_ui.t("en", "later"), control_type="Button")
    journey.facts["requests"] = update_server().requests[-10:]


def journey_update_a_to_b(gui: Gui, work: Path, journey: Journey) -> None:
    """The acceptance test of Stage 35: the installed program is told about
    a new version, shows what is new, downloads and checks it (after an
    interruption), installs it with one click, starts again as the new
    version and opens the same project."""
    import update_ui

    expect(gui.real_data, "run update journeys with --real-data")
    target = os.environ["SRA_E2E_UPDATE_TO"]
    data = Path(os.environ["LOCALAPPDATA"]) / "StatisticalResearchAssistant"
    server = update_server()
    server.scenario, server.fault = "good", None
    with journey.step("the new version is announced when the program starts"):
        state = data / "updates" / "state.json"
        with contextlib.suppress(OSError, ValueError):
            value = json.loads(state.read_text(encoding="utf-8"))
            value.pop("last_check", None)
            value.pop("snoozed", None)
            state.write_text(json.dumps(value), encoding="utf-8")
        gui.stop()
        gui.start()
        gui.wait_text(update_ui.t("en", "available", version=target), timeout=120, scroll=False)
        gui.shot("update announced")
    with journey.step("what's new"):
        gui.click(update_ui.t("en", "whats_new"), control_type="Button")
        gui.wait_text("Fictional change list for the update test", timeout=30, scroll=False)
        gui.shot("what's new")
    with journey.step("an interrupted download can simply be retried"):
        server.fault = "interrupt"
        gui.click(update_ui.t("en", "update_now"), control_type="Button")
        gui.wait_text("The download was interrupted", timeout=240, scroll=False)
        gui.shot("download interrupted")
    with journey.step("update now: download, check, install, restart"):
        gui.click(update_ui.t("en", "update_now"), control_type="Button")
        with contextlib.suppress(StepFailure):     # shown for a few seconds only
            gui.wait_text("Installing version", timeout=300, scroll=False)
            gui.shot("installing")
        old = gui.process
        expect(old is not None, "no running program")
        try:
            old.wait(timeout=90)
        except subprocess.TimeoutExpired as error:
            raise StepFailure("the program did not close itself for the update") from error
        came_forward = gui.attach(timeout=360,
                                  ready=update_ui.t("en", "updated_title", version=target))
        journey.facts["came_to_front_by_itself"] = came_forward
    with journey.step("the new version reports the update"):
        gui.wait_text(update_ui.t("en", "updated_title", version=target), timeout=120, scroll=False)
        gui.wait_text(update_ui.t("en", "updated"), timeout=10, scroll=False)
        gui.wait_text("projects are in place", timeout=10, scroll=False)
        gui.shot("updated")
        gui.click(update_ui.t("en", "close"), control_type="Button")
    with journey.step("the project opens in the new version"):
        open_project(gui, INSTALLED_PROJECT)
    with journey.step("Settings name the new version"):
        nav(gui, "nav.settings")
        gui.wait_text(update_ui.t("en", "version", version=target), timeout=20)
        gui.shot("new version in settings")
    # Spec §14 (packaging regression): A → B → open the project → use the
    # new functionality, here a Stage 36 batch analysis in that project.
    from stage36_fixtures import generator

    nav(gui, "nav.project")
    open_data(gui, journey, generator().create_csv(work))
    accept_levels(gui, journey)
    with journey.step("the new version runs eight correlations in one batch"):
        run_eight_correlations(gui)
        gui.wait_text("p (Holm)", timeout=30)
        gui.shot("stage 36 batch after the update")
    history = data / "updates" / "history.json"
    with contextlib.suppress(OSError, ValueError):
        journey.facts["history"] = json.loads(history.read_text(encoding="utf-8"))["updates"][-1]
    journey.facts["ranges"] = [r for _, r in server.requests if r]
    # Checked when the new version appeared, before this driver touched its
    # window; reported last so that a failure here still shows the rest.
    with journey.step("the new version came to the front by itself"):
        expect(came_forward, "after the update the program's window stayed behind another "
                             "window (its outcome was hidden)")


# ------------------------------------------------ Stage 36 research tasks
STAGE36_PROJECT = "Fictional Stage 36 study"
# UI Automation names a chip by its label, then ". " and its tooltip (or a
# new line and its explanation), e.g. "5. Method. The recommended method…".
CHIP_END = r"(\.|\n|$)"
# The context bar's own controls a journey clicks: the EN and LV quick
# choices (Stage 37), with or without their tooltip.
TOP_BAR_CONTROLS = (r"^(EN|LV)(\.|\n|$)",)


def stage36_options() -> list[str]:
    """The variable dropdown of the synthetic UCLA/SACS table after its
    levels are accepted: every variable but the identifier, in column order."""
    from stage36_fixtures import SCALES

    return [option_label("Age", "scale"), option_label("Sex", "nominal"),
            option_label("UCLA", "scale"), *[option_label(s, "scale") for s in SCALES],
            option_label("UCLA_Level", "ordinal")]


def journey_stage36_tasks(gui: Gui, work: Path, journey: Journey) -> None:
    """Spec §14 journeys 1, 2 and 9 on the packaged EXE: eight correlations
    in one batch, back to the task and run again, a restart that brings the
    task and its result back; and each research step opens itself (D1)."""
    import pandas as pd

    from batch_correlation import correlate_many
    from stage36_fixtures import SCALES, generator

    csv = generator().create_csv(work)
    expected = correlate_many(pd.read_csv(csv), "UCLA", list(SCALES), method="spearman")
    journey.facts["engine_rho"] = {row.y: round(row.estimate, 2) for row in expected.rows}
    create_project(gui, journey, STAGE36_PROJECT)
    open_data(gui, journey, csv)
    with journey.step("the participant code is suggested as identifier"):
        nav(gui, "nav.data")
        gui.wait_text(T("level.id"))
    accept_levels(gui, journey)
    title = T("task.title_relate", x="UCLA", count=8)
    with journey.step("UCLA with eight scales: goal, UCLA, all scales, Spearman, Run"):
        run_eight_correlations(gui)
        gui.shot("eight correlations in one batch")
    with journey.step("one table: eight pairs, N, interval, raw and Holm p"):
        for scale in SCALES:
            gui.wait_text(scale, timeout=10)
        gui.wait_text("p (Holm)", timeout=10)
        gui.wait_text(T("task.rerun"), timeout=10)     # still in the task, not in Results
    with journey.step("back to the task and run it again in two actions"):
        nav(gui, "nav.results")
        nav(gui, "nav.analyze")
        gui.click(T("task.rerun"), control_type="Button")
        gui.wait_text(T("task.versions", count=2), timeout=120)
        gui.shot("task run again")
    with journey.step("each research step opens its own step (D1)"):
        gui.click(regex=r"^5\. " + re.escape(T("journey.method")) + CHIP_END,
                  control_type=("Button", "Text", "Group", "Custom"))
        # The application scrolls to the step itself: found without the
        # driver scrolling (scroll=False), as a researcher would see it.
        gui.find(T("step.method"), timeout=15, scroll=False)
        gui.click(regex=r"^3\. " + re.escape(T("journey.variables")) + CHIP_END,
                  control_type=("Button", "Text", "Group", "Custom"))
        gui.find(T("data.dictionary"), timeout=15, scroll=False)      # the dictionary
    with journey.step("restart: the task and its result come back"):
        gui.stop()
        gui.start()
        open_project(gui, STAGE36_PROJECT)
        nav(gui, "nav.analyze")
        gui.click(regex="^" + re.escape(title) + CHIP_END,
                  control_type=("Button", "Text", "Group", "Custom"))
        gui.wait_text("p (Holm)", timeout=30)
        gui.shot("task after restart")


def run_eight_correlations(gui: Gui) -> str:
    """Guided analysis: UCLA with the eight scales (Spearman) in one batch,
    until the task's table is shown; returns the task's title."""
    title = T("task.title_relate", x="UCLA", count=8)
    nav(gui, "nav.analyze")
    gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
    gui.click(regex="^" + re.escape(T("goal.relate")) + r"\b",
              control_type=("Button", "Text", "Group", "Custom"))
    gui.choose(T("role.x"), option_label("UCLA", "scale"), options=stage36_options())
    pick_all_quantitative(gui, 9)
    gui.check(option_label("Age", "scale"), False)
    gui.click(T("rec.use_instead"), control_type="Button", index=0)   # Spearman
    gui.click(regex="^" + re.escape(T("rec.run", method="")) + "Spearman",
              control_type="Button")
    gui.wait_text(title, timeout=120)
    return title


STAGE36_CHARTS_PROJECT = "Fictional Stage 36 charts"


def click_chip(gui: Gui, label: str) -> None:
    """A chip or tile: named by its label, sometimes followed by a tooltip."""
    gui.click(regex="^" + re.escape(label) + CHIP_END,
              control_type=("Button", "Text", "Group", "Custom"), page_only=True)


def pick_all_quantitative(gui: Gui, count: int) -> None:
    """Press "All quantitative (N)" and wait until the panel says N are
    selected, as a person sees the boxes ticked before clearing one. CI run
    50874100761 read the Age box 0.8 s after the press, while it was still
    clear, so it was left alone; the program then ticked all ten, and the
    analysis ran with 10 outcomes instead of 8."""
    gui.click(T("pick.all_scale", count=count), control_type="Button")
    gui.wait_text(T("vars.count", selected=count, total="").rstrip(), timeout=20)


def journey_stage36_charts(gui: Gui, work: Path, journey: Journey) -> None:
    """Spec §14 journeys 3 and 4 on the packaged EXE: the eight scales by the
    existing UCLA_Level in one Kruskal–Wallis batch; then Chart Studio: change
    the chart type without running the analysis, a multi-boxplot, an image on
    the clipboard (a bitmap of the announced size, not a path), PNG and SVG
    files, the view for the Word report, and the view after a restart."""
    from image_clipboard import clipboard_image_size
    from stage36_fixtures import SCALES, generator

    csv = generator().create_csv(work)
    create_project(gui, journey, STAGE36_CHARTS_PROJECT)
    open_data(gui, journey, csv)
    accept_levels(gui, journey)
    title = T("task.title_compare", group="UCLA_Level", count=8)
    with journey.step("eight scales by UCLA_Level: one Kruskal–Wallis batch"):
        nav(gui, "nav.analyze")
        gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
        click_chip(gui, T("goal.compare"))
        gui.choose(T("role.group"), option_label("UCLA_Level", "ordinal"),
                   options=stage36_options())
        pick_all_quantitative(gui, 10)
        gui.check(option_label("Age", "scale"), False)
        gui.check(option_label("UCLA", "scale"), False)
        # The recommendation (which needs the outcomes too) explains the small
        # groups before Run (D9).
        gui.wait_text("only when every group has at least five values", timeout=20)
        # The method's own confirmations (engine wording, never pre-ticked).
        gui.check("I confirm the groups contain independent participants")
        gui.check("I reviewed the outcome distributions, outliers and group sizes")
        gui.click(regex="^" + re.escape(T("rec.run", method="")), control_type="Button")
        gui.wait_text(title, timeout=180)
        for scale in SCALES:
            gui.wait_text(scale, timeout=10)
        gui.shot("kruskal-wallis batch")
    with journey.step("Chart Studio opens from the task"):
        gui.click(T("chart.open"), control_type="Button")
        gui.wait_text(T("chart.unchanged"), timeout=60)
        gui.wait_text("Small groups of UCLA_Level", timeout=20)
        gui.shot("chart studio")
    with journey.step("change the chart type: violin, then multi-boxplot panels"):
        click_chip(gui, T("chart.kind.violin"))
        gui.wait_text(T("chart.alt", text="Violin Plots of 8 Variables by UCLA_Level"), timeout=60)
        click_chip(gui, T("chart.kind.multi_boxplot"))
        gui.click(T("chart.layout.panels"), control_type="Button")
        gui.wait_text(T("chart.alt", text="Boxplots of 8 Variables by UCLA_Level"), timeout=60)
        expect(not gui.has_text(T("run.failed", error="")[:12]), "an analysis ran")
        gui.shot("multi-boxplot")
    custom = "Fictional coping by loneliness level"
    with journey.step("title typed in Appearance"):
        click_chip(gui, T("chart.appearance"))
        gui.type_into(T("chart.title_field"), custom)
        gui.click(T("chart.apply"), control_type="Button")
        gui.wait_text(T("chart.alt", text=custom), timeout=60)
    with journey.step("copy: the clipboard holds a bitmap of the announced size"):
        gui.click(T("chart.copy"), control_type="Button")
        prefix = T("chart.copied", width=0, height=0).split("(")[0]
        gui.wait_text(prefix, timeout=60)
        announced = next(text for text in gui.texts() if text.startswith(prefix))
        match = re.search(r"\((\d+) × (\d+)", announced)
        expect(match is not None, f"no size in {announced!r}")
        size = clipboard_image_size()
        expect(size is not None, "the clipboard holds no image (CF_DIB)")
        expect(size == (int(match.group(1)), int(match.group(2))),
               f"clipboard {size} differs from the announced {match.groups()}")
        journey.facts["clipboard_bitmap"] = list(size)
    save_via_dialog(gui, journey, T("chart.save_png"), work / "stage36_chart.png", kind="png")
    save_via_dialog(gui, journey, T("chart.save_svg"), work / "stage36_chart.svg", kind="svg",
                    contains=(custom,))
    with journey.step("the view is chosen for the Word report"):
        gui.click(T("chart.report_add"), control_type="Button")
        gui.wait_text(T("chart.report_added")[:40], timeout=30)
    with journey.step("restart: the chart view comes back"):
        gui.stop()
        gui.start()
        open_project(gui, STAGE36_CHARTS_PROJECT)
        nav(gui, "nav.results")
        gui.click(T("chart.open"), control_type="Button")
        gui.wait_text(T("chart.alt", text=custom), timeout=60)
        gui.wait_text(T("chart.report_on"), timeout=20)
        gui.shot("chart after restart")


STAGE36_GROUPS_PROJECT = "Fictional Stage 36 groups"


def journey_stage36_groups(gui: Gui, work: Path, journey: Journey) -> None:
    """Spec §14 journey 3 on the packaged EXE: groups from the UCLA score
    (the existing UCLA_Level is offered first; three quantile groups are
    previewed and created as a new variable, UCLA itself unchanged), then
    the eight scales by the new groups in one Kruskal–Wallis batch."""
    import pandas as pd

    from stage36_fixtures import SCALES, generator

    csv = generator().create_csv(work)
    expected = pd.qcut(pd.read_csv(csv)["UCLA"], 3).value_counts(sort=False).tolist()
    journey.facts["engine_group_sizes"] = expected
    create_project(gui, journey, STAGE36_GROUPS_PROJECT)
    open_data(gui, journey, csv)
    accept_levels(gui, journey)
    with journey.step("the existing UCLA_Level is offered for UCLA"):
        nav(gui, "nav.data")
        data_view(gui, "scales")           # groups from a scale: the Scales view (D14)
        gui.choose(T("groups.source"), "UCLA", options=["Age", "UCLA", *SCALES])
        gui.wait_text("UCLA_Level already groups UCLA", timeout=20)
    with journey.step("three quantile groups previewed, then created"):
        gui.wait_text(T("groups.counts", valid=55, missing=0, outside=0), timeout=20)
        gui.shot("groups previewed")
        gui.click(T("groups.create"), control_type="Button")
        gui.wait_text("UCLA itself is unchanged", timeout=30)
        # Windows exposes a preview row as one element, not a cell per number:
        # the group sizes are read from the announcement ("Q1 [37, 46]: n = 18").
        for size in expected:
            gui.wait_text(f": n = {size}", timeout=10)
        gui.shot("groups created")
    title = T("task.title_compare", group="UCLA_groups", count=8)
    with journey.step("the eight scales by the new groups: one Kruskal–Wallis batch"):
        gui.click(T("groups.use_existing", name="UCLA_groups"), control_type="Button")
        pick_all_quantitative(gui, 10)
        gui.check(option_label("Age", "scale"), False)
        gui.check(option_label("UCLA", "scale"), False)
        gui.check("I confirm the groups contain independent participants")
        gui.check("I reviewed the outcome distributions, outliers and group sizes")
        gui.click(regex="^" + re.escape(T("rec.run", method="")), control_type="Button")
        gui.wait_text(title, timeout=180)
        for scale in SCALES:
            gui.wait_text(scale, timeout=10)
        gui.shot("kruskal-wallis by the new groups")


def stage36_options_with_groups() -> list[str]:
    """The variable dropdown once journey stage36-groups created UCLA_groups."""
    return [*stage36_options(), option_label("UCLA_groups", "ordinal")]


def stage36_report_fragments() -> tuple[str, ...]:
    """What the Word report of journey stage36-report must hold: both results,
    the sections they belong in, numbered tables, the appendix, the data."""
    from research_report import TEXT as REPORT_TEXT
    from stage36_fixtures import CSV

    text = REPORT_TEXT["en"]
    return ("Kruskal–Wallis", "UCLA_groups", "Descriptive: UCLA", text["descriptives"],
            text["tests"], "Table 1", "Table 2", text["appendix"], CSV)


def journey_stage36_report(gui: Gui, work: Path, journey: Journey) -> None:
    """Spec §14 journey 8 on the packaged EXE, in the project of
    stage36-groups: the Kruskal–Wallis batch and a description of UCLA go into
    one Word report (numbered sections, each result in its own section). On
    the way, a scale check on totals offers no coefficient (D5, a refusal of
    journey 10). tests/test_stage36_acceptance.py walks the same flow."""
    from stage36_fixtures import SCALES

    title = T("task.title_compare", group="UCLA_groups", count=8)
    with journey.step("the Kruskal–Wallis task goes into the report"):
        open_project(gui, STAGE36_GROUPS_PROJECT)
        nav(gui, "nav.analyze")
        click_chip(gui, title)
        gui.wait_text(T("task.rerun"), timeout=30)
        gui.click(T("results.add_report"), control_type="Button")
        gui.find(T("results.in_report"), control_type="Button", timeout=20)
    with journey.step("a second result: describe UCLA, then into the report"):
        gui.click(T("task.new"), control_type="Button")
        click_chip(gui, T("goal.describe"))
        gui.choose(T("role.variable"), option_label("UCLA", "scale"),
                   options=stage36_options_with_groups())
        gui.click(regex="^" + re.escape(T("rec.run", method="")), control_type="Button")
        gui.wait_text("Descriptive: UCLA", timeout=120)
        gui.click(T("results.add_report"), control_type="Button")
        gui.find(T("results.in_report"), control_type="Button", timeout=20)
        gui.shot("two results in the report")
    with journey.step("totals get no reliability coefficient (D5)"):
        nav(gui, "nav.analyze")
        gui.click(T("task.new"), control_type="Button")
        click_chip(gui, T("goal.scale"))
        for scale in SCALES[:3]:
            gui.check(option_label(scale, "scale"))
        gui.wait_text("Only a total score is available now", timeout=20)
        runs = gui.query(regex="^" + re.escape(T("rec.run", method="")), control_type="Button")
        expect(not runs, f"a Run button is offered for totals: {len(runs)}")
        gui.shot("no coefficient from totals")
    with journey.step("one Word report from both results"):
        nav(gui, "nav.reports")
    save_via_dialog(gui, journey, T("reports.export_docx"), work / "stage36_report.docx",
                    kind="docx", contains=stage36_report_fragments())


DAMAGED_PDF = b"%PDF-1.4\n% fictional damaged scan: the file ends here"


def damaged_document_fragments(broken: str, kept: str, items: int = 120) -> tuple[str, ...]:
    """What the status line says when ``broken`` cannot be read while
    ``kept`` is under review (each fragment is one text on screen)."""
    return (T("imp.state.error"), f"{broken} could not be read",
            f"The document under review, {kept} ({items} items), is unchanged.")


def journey_import_damaged(gui: Gui, work: Path, journey: Journey) -> None:
    """Spec §14 journey 10 on the packaged EXE (damaged documents): while a
    Word document is under review, a damaged PDF is refused with its reason
    and the next step; the review under way is kept and goes on.
    tests/test_stage36_acceptance.py walks the same flow."""
    from stage36_fixtures import generator

    docx = generator().create_docx_unnumbered(work)
    broken = work / "fictional_broken_scan.pdf"
    broken.write_bytes(DAMAGED_PDF)
    import_document(gui, journey, docx, expected_items=120, instruments=2)
    import_document(gui, journey, broken, shows=T("imp.state.error"))
    with journey.step("the damaged file is explained; the review under way is kept"):
        for fragment in damaged_document_fragments(broken.name, docx.name):
            gui.wait_text(fragment, timeout=20)
        gui.shot("damaged document refused")
    with journey.step("the researcher goes on with the document under review"):
        review_form(gui, COPE_SITUATIONAL, index=1,
                    then=T("imp.status.form_of", number=2, total=2))


def journey_installed_reopen(gui: Gui, work: Path, journey: Journey) -> None:
    """After an update (or a reinstall) the same projects open again."""
    expect(gui.real_data, "run installed journeys with --real-data")
    gui.stop()
    gui.start()
    for title in (INSTALLED_PROJECT, PREVIEW_PROJECT):
        with journey.step(f"open {title}"):
            open_project(gui, title)


# ============================== Stage 36.8 (#62, Part 8): user acceptance
# Spec journeys F (psychometrics) and E (import: cancel, resume after a
# restart) and the negative paths a researcher can meet, as far as the
# packaged program shows them. tests/test_stage368_acceptance.py walks the
# same flows in the workspace harness, with the texts defined here.
PSYCHOMETRICS_PROJECT = "Fictional psychometrics study"
NEGATIVE_PROJECT = "Fictional negative paths"
ALPHA_ITEM = "ZEP04"      # α if this item were deleted: computed by the driver itself
ALPHA_IF_DELETED = "α if deleted"        # the column of the item diagnostics table
TOTALS_ONLY = "Only a total score is available now"     # D5, as journey stage36-report
RESUME_ITEM = 13          # the item compared with the source before the restart
# The scale check's summary (run.summary), e.g.
# "Cronbach’s α = 0.57; McDonald’s ω = 0.71; k = 10, n = 192."
SUMMARY = re.compile(r"Cronbach’s α = (?P<alpha>[−-]?\d*\.\d+); McDonald’s ω = "
                     r"(?P<omega>[−-]?\d*\.\d+); k = (?P<k>\d+), n = (?P<n>\d+)")


def data_folder(gui: Gui) -> Path:
    """Where the program keeps this run's projects, questionnaires and reviews."""
    if gui.real_data:
        return Path(os.environ["LOCALAPPDATA"]) / "StatisticalResearchAssistant"
    return Path(gui.data_dir)


def template_pattern(key: str) -> re.Pattern:
    """The English text of ``key`` as a pattern: each {placeholder} matches
    any text (a folder may be shown in its long or its 8.3 form)."""
    from workspace_text import T as TABLE

    parts = re.split(r"\{[a-z_]+\}", TABLE[key][0])
    return re.compile(".+?".join(re.escape(part) for part in parts))


def number_shown(text: str) -> float:
    """A number as the program shows it: "0.57", ".72" (APA, no leading
    zero), "−.12", "+.154"."""
    return float(text.strip().replace("−", "-").replace("+", ""))


def same_as_shown(value: float, text: str) -> bool:
    """``value`` is what ``text`` shows, at the precision shown."""
    shown = text.strip().replace("−", "-").replace("+", "")
    digits = len(shown.split(".", 1)[1]) if "." in shown else 0
    return f"{float(value):.{digits}f}" == f"{number_shown(shown):.{digits}f}"


# ------------------------------------------------- what is on the screen
def element_text(gui: Gui, element) -> str:
    """What an element shows: its name, or a text field's value."""
    info = element.element_info
    name = info.name or ""
    if not name and info.control_type in TEXT_FIELDS:
        return gui.value(element)
    return name


def screen_texts(gui: Gui) -> list[tuple[object, str]]:
    """(element, text) of everything that shows a text: its name and, for
    a text field, its value (Flutter's selectable text; see Gui.texts)."""
    found = []
    for element in gui.elements():
        with contextlib.suppress(Exception):
            info = element.element_info
            if info.name:
                found.append((element, info.name))
            if info.control_type in TEXT_FIELDS:
                value = gui.value(element)
                if value:
                    found.append((element, value))
    return found


def find_text(gui: Gui, fragment: str | None = None, *, regex: str | None = None,
              exact: bool = False, timeout: float = 30, moves: int = 60,
              first: str = "down", control_type=None) -> tuple[object, str]:
    """(element, text) of what shows ``fragment`` (or matches ``regex``),
    scrolled into view; only elements of ``control_type`` when it is given.
    Waits; then scrolls ``first`` down (or up) and back, in steps larger than
    Gui.find's, as a person looks for one line of a long page (a result's
    tables run thousands of pixels below its summary)."""
    pattern = re.compile(regex) if regex is not None else None
    kinds = (control_type,) if isinstance(control_type, str) else control_type

    def matches(element, text: str) -> bool:
        if kinds and element.element_info.control_type not in kinds:
            return False
        if pattern is not None:
            return bool(pattern.search(text))
        return text == fragment if exact else fragment in text

    deadline = time.monotonic() + timeout
    settle = time.monotonic() + min(4.0, timeout / 2)
    done, direction = 0, (-1 if first == "down" else 1)
    while True:
        for element, text in screen_texts(gui):
            if matches(element, text):
                with contextlib.suppress(Exception):
                    gui.scroll_into_view(element)
                return element, text
        if time.monotonic() > deadline:
            break
        if time.monotonic() > settle and done < 2 * moves:
            gui.wheel(5 * direction)
            done += 1
            if done == moves:
                direction = -direction
        else:
            time.sleep(0.4)
    what = regex if pattern is not None else fragment
    gui.dump(f"no-text-{what}")
    gui.shot(f"no-text-{what}")
    gui.log_screen(f"text never appeared: {str(what)[:50]!r}")
    raise StepFailure(f"text never appeared: {what!r}")


def wait_any(gui: Gui, wanted: dict, timeout: float = 30, *, scroll: bool = True,
             step: int = 3) -> tuple[str, str]:
    """(name, text) of the first of several outcomes on screen: ``wanted``
    maps a name to a text fragment or a compiled pattern, in priority order.
    It scrolls down, then up, by ``step`` wheel notches at a time."""
    deadline = time.monotonic() + timeout
    settle = time.monotonic() + min(4.0, timeout / 2)
    moves, direction = 0, -1
    while True:
        texts = [text for _, text in screen_texts(gui)]
        for key, what in wanted.items():
            for text in texts:
                if (what.search(text) if hasattr(what, "search") else what in text):
                    return key, text
        if time.monotonic() > deadline:
            break
        if scroll and time.monotonic() > settle and moves < 40:
            gui.wheel(step * direction)
            moves += 1
            if moves == 20:
                direction = 1
        else:
            time.sleep(0.5)
    gui.dump("no-outcome")
    gui.shot("no-outcome")
    gui.log_screen(f"none of {list(wanted)} appeared")
    raise StepFailure(f"none of these appeared: {list(wanted)}")


def shot_at(gui: Gui, element, title: str, *, box=None) -> Path | None:
    """A screenshot with ``element`` on screen (what is being verified, not
    another part of the page), and a close-up of it next to it. ``box``
    (left, top, right, bottom) is where the element is shown when UI
    Automation reports it elsewhere (a row of an opened fold, see
    fold_row_into_view); the page is then not scrolled again."""
    if box is None:
        with contextlib.suppress(Exception):
            gui.scroll_into_view(element)
    path = gui.shot(title)
    with contextlib.suppress(Exception):
        if box is None:
            rect = element.element_info.rectangle
            box = (rect.left, rect.top, rect.right, rect.bottom)
        left, top, right, bottom = gui.window_box()
        crop = (max(box[0] - 160, left) - left, max(box[1] - 90, top) - top,
                min(box[2] + 160, right) - left, min(box[3] + 90, bottom) - top)
        gui.grab().crop(crop).save(path.with_name(path.stem + "-closeup.png"))
    return path


def row_cells(gui: Gui, anchor) -> list[tuple[int | None, str]]:
    """(left, text) of the cells in ``anchor``'s table row, left to right.
    Windows may expose a table row as ONE element whose name holds its cells
    as lines (journey stage36-groups), or each cell on its own; a merged row
    gives its lines with left None."""
    own = element_text(gui, anchor)
    if "\n" in own:
        return [(None, line) for line in own.split("\n") if line.strip()]
    box = anchor.element_info.rectangle
    height = max(1, box.height())
    found, seen = [], set()
    for element, text in screen_texts(gui):
        if "\n" in text:            # a merged row over the same cells
            continue
        with contextlib.suppress(Exception):
            rect = element.element_info.rectangle
            middle = (rect.top + rect.bottom) // 2
            if (box.top - 4 <= middle <= box.bottom + 4 and rect.height() <= 3 * height + 12
                    and rect.right > box.left - 2 and (rect.left, text) not in seen):
                seen.add((rect.left, text))
                found.append((rect.left, text))
    found.sort(key=lambda cell: cell[0])
    return found


def column_cell(gui: Gui, header_anchor, header: str, row_anchor) -> str | None:
    """The text of ``row_anchor``'s row in the column headed ``header``: by
    position when the cells are separate elements, else by column order."""
    heads, cells = row_cells(gui, header_anchor), row_cells(gui, row_anchor)
    left = next((x for x, text in heads if text == header), None)
    if left is not None and cells and all(x is not None for x, _ in cells):
        return min(cells, key=lambda cell: abs(cell[0] - left))[1]
    names, values = [text for _, text in heads], [text for _, text in cells]
    if header in names and len(names) == len(values):
        return values[names.index(header)]
    return None


def cell_after(gui: Gui, label: str, timeout: float = 20) -> tuple[str | None, list[str]]:
    """The text of the cell after the cell ``label`` in its table row, and
    the row from the label on, as UI Automation lists the page: a row's
    cells left to right, or a merged row's lines (see row_cells). Screen
    positions are not used, so a row of an opened fold is read with its own
    cells (see fold_row_into_view). Waits for the label without scrolling."""
    deadline = time.monotonic() + timeout
    while True:
        lines = [line for _, text in screen_texts(gui)
                 for line in text.split("\n") if line.strip()]
        if label in lines[:-1]:
            at = lines.index(label)
            return lines[at + 1], lines[at:at + 4]
        if time.monotonic() > deadline:
            return None, []
        time.sleep(0.5)


def toggle_state(element):
    """1 (ticked), 0 or None (not readable through UI Automation)."""
    with contextlib.suppress(Exception):
        return int(element.get_toggle_state())
    return None


# --------------------------------------------------- the project on disk
def project_database(gui: Gui, title: str) -> Path:
    """The database of the project ``title`` (the newest one of that title)."""
    import sqlite3

    found = []
    for db in (data_folder(gui) / "projects").glob("*/project.sqlite3"):
        with contextlib.suppress(sqlite3.Error):
            with contextlib.closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro",
                                                    uri=True)) as con:
                row = con.execute("SELECT title, created_at FROM project").fetchone()
            if row and row[0] == title:
                found.append((row[1], str(db)))
    expect(found, f"no project {title!r} in {data_folder(gui)}")
    return Path(max(found)[1])


def project_query(gui: Gui, title: str, sql: str, args=()) -> list[tuple]:
    """Rows of a read-only query of the project's database (the program
    keeps it open; a read-only connection does not disturb it)."""
    import sqlite3

    database = project_database(gui, title)
    with contextlib.closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro",
                                            uri=True)) as con:
        return con.execute(sql, args).fetchall()


# ------------------------------------------- journey F: psychometrics
def independent_alpha(csv_path: Path, items, *, without: str | None = None) -> tuple[float, int]:
    """(Cronbach's α, complete respondents) computed here with numpy from the
    CSV itself, not by the program's engine: α = k/(k−1)·(1 − Σ var_i /
    var_total) with sample variances (ddof = 1), on the respondents who
    answered every item (the program's complete cases). ``without`` leaves
    one item out of the same respondents: α if that item were deleted."""
    import csv

    import numpy as np

    items = list(items)
    with open(csv_path, encoding="utf-8-sig", newline="") as file:
        rows = [[(row.get(item) or "").strip() for item in items] for row in csv.DictReader(file)]
    answers = np.array([[float(value) for value in row] for row in rows if all(row)])
    if without is not None:
        answers = np.delete(answers, items.index(without), axis=1)
    k = answers.shape[1]
    alpha = k / (k - 1) * (1 - answers.var(axis=0, ddof=1).sum()
                           / answers.sum(axis=1).var(ddof=1))
    return float(alpha), int(answers.shape[0])


def reference_omega(csv_path: Path, items) -> float:
    """McDonald's ω of the same items from the program's validated engine
    (item_diagnostics, which uses omega_analysis), run in this process."""
    import warnings

    from data_loader import load_dataset
    from item_diagnostics import diagnose_items

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(diagnose_items(load_dataset(csv_path), list(items), ci=False).omega.value)


def psychometrics_expected(csv_path: Path) -> dict:
    """What the scale check of the item-level fixture must show."""
    from stage36_fixtures import ITEMS

    alpha, n = independent_alpha(csv_path, ITEMS)
    deleted, _ = independent_alpha(csv_path, ITEMS, without=ALPHA_ITEM)
    return {"k": len(ITEMS), "n": n, "alpha": alpha, "alpha_if_deleted": deleted,
            "omega": reference_omega(csv_path, ITEMS)}


def item_table_title(expected: dict) -> str:
    """The title of the item diagnostics table (ItemDiagnostics.table)."""
    return f"Item diagnostics: {expected['k']} items, N = {expected['n']} complete respondents"


def scale_check_confirmations() -> list[str]:
    """The confirmations the scale check asks for (engine wording, never pre-ticked)."""
    from workspace_methods import METHODS, default_options, required_confirmations
    from workspace_text import label as engine_label

    spec = METHODS["item_diagnostics"]
    return [engine_label("en", c.label) for c in required_confirmations(spec, default_options(spec))]


def psychometrics_report_fragments(expected: dict) -> tuple[str, ...]:
    """What the saved TXT report must hold: the driver's own α and n, the
    engine's ω, at the report's precision."""
    return (f"Items: k = {expected['k']} (", f"complete cases n = {expected['n']} of ",
            f"Cronbach’s α = {expected['alpha']:.2f}",
            f"McDonald’s ω (one factor) = {expected['omega']:.2f}")


def journey_psychometrics(gui: Gui, work: Path, journey: Journey) -> None:
    """Spec journey F on the packaged program: the item-level scale (ten
    invented items, two of them reverse-keyed and not recoded) is checked
    through the guided scale question; Cronbach's α, McDonald's ω and the
    α-if-item-deleted table are on screen and agree with the driver's own
    numpy α (and α without ZEP04) and with ω from the engine run here; the
    TXT report holds them. A totals-only dataset in the same project gets
    no coefficient and no Run button (D5). tests/test_stage368_acceptance.py
    walks the same flow."""
    from stage36_fixtures import ITEMS, SCALES, generator

    csv_path = generator().create_items_csv(work)
    expected = psychometrics_expected(csv_path)
    journey.facts["driver"] = {
        "alpha_numpy": round(expected["alpha"], 6), "n_complete": expected["n"],
        f"alpha_if_deleted_{ALPHA_ITEM}_numpy": round(expected["alpha_if_deleted"], 6),
        "omega_engine_in_driver": round(expected["omega"], 6)}
    create_project(gui, journey, PSYCHOMETRICS_PROJECT)
    open_data(gui, journey, csv_path)
    accept_levels(gui, journey)
    with journey.step("scale check: the ten items of one scale, one construct confirmed"):
        nav(gui, "nav.analyze")
        gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
        click_chip(gui, T("goal.scale"))
        gui.click(T("pick.all_ordinal", count=len(ITEMS)), control_type="Button")
        gui.wait_text(T("design.levels_summary", count=len(ITEMS), levels=T("level.ordinal")))
        journey.facts["items_ticked"] = {
            item: toggle_state(box) for item in ITEMS
            for box in gui.query(option_label(item, "ordinal"), control_type="CheckBox")[:1]}
        for confirmation in scale_check_confirmations():
            gui.check(confirmation)
        gui.click(regex="^" + re.escape(T("rec.run", method="")), control_type="Button")
        # The result opens at its summary view (SAI Phase 3); its two tables
        # (145 and 10 rows) are the Tables view, opened below, where the 145
        # verified estimates are folded above the item table (D16).
        find_text(gui, regex=SUMMARY.pattern, timeout=300, first="up")
    with journey.step("Cronbach's α and McDonald's ω as the driver computes them"):
        element, text = find_text(gui, regex=SUMMARY.pattern, timeout=60, first="up")
        shown = SUMMARY.search(text).groupdict()
        journey.facts["shown_summary"] = text
        expect(same_as_shown(expected["alpha"], shown["alpha"]),
               f"α shown {shown['alpha']}, the driver's numpy α {expected['alpha']:.4f}")
        omega = number_shown(shown["omega"])
        expect(0 <= omega <= 1, f"ω shown {shown['omega']} is not in [0, 1]")
        expect(same_as_shown(expected["omega"], shown["omega"]),
               f"ω shown {shown['omega']}, the engine in the driver {expected['omega']:.4f}")
        expect((int(shown["k"]), int(shown["n"])) == (expected["k"], expected["n"]),
               f"k = {shown['k']}, n = {shown['n']} shown; {expected['k']} items and "
               f"{expected['n']} complete respondents in the CSV")
        shot_at(gui, element, "alpha and omega")
    label = f"{ALPHA_IF_DELETED}: {ALPHA_ITEM}"
    with journey.step(f"verified estimates: {label} as the driver computes it"):
        result_view(gui, "tables")
        header, first_row = open_verified_estimates(gui)
        # Its row in the tree's order, not by screen position: see
        # fold_row_into_view (the CI run of 3a7aade read this row with the
        # cells of the item table's ZEP04 row).
        value, shown = cell_after(gui, label)
        journey.facts["verified_estimate_row"] = shown
        expect(value is not None and same_as_shown(expected["alpha_if_deleted"], value),
               f"{label} shown as {value!r}; the driver's numpy value "
               f"{expected['alpha_if_deleted']:.4f}")
        row = gui.query(label)[0]
        shot_at(gui, row, "alpha if deleted, verified estimates",
                box=fold_row_into_view(gui, header, first_row, row))
        # Closed again, as a person leaves it once the line is read: the item
        # table below is then where UI Automation reports it.
        journey.facts["verified_estimates_closed"] = close_verified_estimates(gui, header)
    with journey.step(f"the α-if-item-deleted table: {ALPHA_ITEM} as the driver computes it"):
        find_text(gui, item_table_title(expected), timeout=180, moves=120)
        header, _ = find_text(gui, regex=rf"(?:^|\n){re.escape(ALPHA_IF_DELETED)}(?:\n|$)",
                              timeout=30)
        row, _ = find_text(gui, regex=rf"(?:^|\n){ALPHA_ITEM}(?:\n|$)", timeout=30)
        value = column_cell(gui, header, ALPHA_IF_DELETED, row)
        journey.facts["item_table_header"] = [text for _, text in row_cells(gui, header)]
        journey.facts[f"item_table_row_{ALPHA_ITEM}"] = [text for _, text in row_cells(gui, row)]
        journey.facts[f"item_table_alpha_if_deleted_{ALPHA_ITEM}"] = value
        expect(value is not None and same_as_shown(expected["alpha_if_deleted"], value),
               f"{ALPHA_IF_DELETED} of {ALPHA_ITEM} in the table: {value!r}; the driver's "
               f"numpy value {expected['alpha_if_deleted']:.4f}")
        shot_at(gui, row, "alpha-if-item-deleted table")
    with journey.step("the export buttons below the tables"):
        find_text(gui, T("results.save_txt"), exact=True, timeout=120)
    save_via_dialog(gui, journey, T("results.save_txt"), work / "psychometrics_report.txt",
                    kind="txt", contains=psychometrics_report_fragments(expected))
    journey.facts["report_lines"] = [
        line for line in (work / "psychometrics_report.txt").read_text(
            encoding="utf-8-sig").splitlines() if line.startswith(("Cronbach", "McDonald"))]
    totals = generator().create_csv(work)
    with journey.step("a totals-only dataset in the same project"):
        nav(gui, "nav.data")
    open_data(gui, journey, totals)
    accept_levels(gui, journey)
    with journey.step("totals get no reliability coefficient and no Run button (D5)"):
        nav(gui, "nav.analyze")
        gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
        gui.click(T("task.new"), control_type="Button")
        click_chip(gui, T("goal.scale"))
        for scale in SCALES[:3]:
            gui.check(option_label(scale, "scale"))
        element, text = find_text(gui, TOTALS_ONLY, timeout=20)
        journey.facts["totals_refusal"] = text
        runs = gui.query(regex="^" + re.escape(T("rec.run", method="")), control_type="Button")
        expect(not runs, f"a Run button is offered for totals: {len(runs)}")
        shot_at(gui, element, "no coefficient from totals")
    with journey.step("nothing was calculated from the totals"):
        runs = project_query(gui, PSYCHOMETRICS_PROJECT, "SELECT method FROM runs")
        journey.facts["runs_in_project"] = [method for (method,) in runs]
        expect(journey.facts["runs_in_project"] == ["item_diagnostics"],
               f"results in the project: {journey.facts['runs_in_project']}")


# --------------------------------- journey E: cancel, change, restart, resume
def counts_pattern() -> re.Pattern:
    """The items step's counts, "52 items · 17 need attention · 0 compared
    with the source" (imp.counts)."""
    from workspace_text import T as TABLE

    pattern = re.escape(TABLE["imp.counts"][0])
    for name in ("total", "attention", "checked"):
        pattern = pattern.replace(re.escape("{" + name + "}"), rf"(?P<{name}>\d+)")
    return re.compile(pattern)


def read_counts(gui: Gui, *, checked: int | None = None, timeout: float = 30) -> dict:
    """The counts on screen (until ``checked`` items are checked, if given)."""
    deadline = time.monotonic() + timeout
    while True:
        _, text = find_text(gui, regex=counts_pattern().pattern, timeout=max(5, timeout / 2))
        counts = {k: int(v) for k, v in counts_pattern().search(text).groupdict().items()}
        if checked is None or counts["checked"] == checked or time.monotonic() > deadline:
            return counts
        time.sleep(0.5)


def import_resume_texts(name: str, *, checked: int = 1, total: int = 52) -> dict[str, str]:
    """What journey import-resume waits for, for the document ``name``."""
    return {
        "cancelled": T("imp.scan.cancelled", pages="Pages 1 and 2"),
        "read": T("imp.read_ok", instruments=1, items=total, name=name),
        "ocr_used": T("imp.state.ocr_used", pages="pages 1 and 2", ocr=T("imp.ocr_lang.lav")),
        "offer": T("imp.resume", file=name, checked=checked, total=total),
        "restored": T("imp.state.restored", checked=checked, total=total),
        "discarded": T("imp.discarded", file=name),
    }


def saved_review(gui: Gui, sha: str) -> dict | None:
    """The review the program keeps on disk for the document ``sha``."""
    path = data_folder(gui) / "import_sessions" / f"{sha}.json"
    with contextlib.suppress(OSError, ValueError):
        return read_json(path)
    return None


def journey_import_resume(gui: Gui, work: Path, journey: Journey) -> None:
    """Spec journey E on the packaged program, the parts the earlier
    journeys do not cover: local OCR of the scanned Latvian 52-item table is
    cancelled while it reads (explained, nothing applied, offered again),
    read to completion, one item is compared with the source, the program is
    closed and started again, and the same PDF opened again brings the saved
    review back: the change, the 52 items and the items still needing
    attention. tests/test_stage368_acceptance.py walks the same flow."""
    import hashlib

    from stage36_fixtures import generator
    from workspace_questionnaires import ocr_language_options

    pdf = generator().create_lv_table_scan_pdf(work)
    sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    texts = import_resume_texts(pdf.name)
    options = [label for _, label in ocr_language_options("en")]
    latvian = T("imp.ocr_lang.lav")
    stale = data_folder(gui) / "import_sessions" / f"{sha}.json"
    if stale.exists():
        # Left by an earlier run on a real data folder that stopped midway
        # (journey import-scan-lv ends its own review with the draft). A saved
        # review would be read again at once, without the scan offer.
        stale.unlink()
        journey.facts["stale_review_removed"] = str(stale)
    import_document(gui, journey, pdf, shows=T("imp.state.scan"))
    with journey.step("local OCR in Latvian, cancelled with Cancel while it reads"):
        gui.choose(T("imp.ocr_language"), latvian, options=options)
        gui.click(T("imp.ocr_run"), control_type="Button")
        gui.wait_text(T("imp.state.recognizing"), timeout=60, scroll=False)
        started = time.monotonic()
        gui.click(T("imp.cancel_ocr"), control_type="Button", timeout=20)
        key, _ = wait_any(gui, {"cancelled": texts["cancelled"], "read": texts["read"]},
                          timeout=300, scroll=False)
        journey.facts["cancel"] = {"outcome": key,
                                   "seconds_click_to_outcome": round(time.monotonic() - started, 1)}
        expect(key == "cancelled", "the reading finished although Cancel was pressed")
    with journey.step("cancelled: explained, nothing applied, local OCR offered again"):
        element, line = find_text(gui, texts["cancelled"], first="up")
        journey.facts["cancel"]["explanation"] = line
        gui.wait_text(T("imp.state.scan"), scroll=False)
        gui.find(T("imp.ocr_run"), control_type="Button")
        expect(not gui.has_text("candidate items"), "items were applied after the cancel")
        expect(not gui.query(regex=r"^\d\. [^\n]* · ", control_type="Button"),
               "the review wizard opened after the cancel")
        journey.facts["cancel"]["review_saved"] = saved_review(gui, sha) is not None
        expect(not journey.facts["cancel"]["review_saved"], "a review was saved after the cancel")
        shot_at(gui, element, "OCR cancelled")
    with journey.step("read it again to completion: 52 candidates"):
        gui.choose(T("imp.ocr_language"), latvian, options=options)
        gui.click(T("imp.ocr_run"), control_type="Button")
        gui.wait_text(texts["read"], timeout=600, scroll=False)
        gui.wait_text(texts["ocr_used"], timeout=30)
        gui.wait_text("52 candidate items", timeout=30)
    with journey.step(f"one review change: item {RESUME_ITEM} compared with the source"):
        wizard_step(gui, 3)
        before = read_counts(gui)
        row, _ = find_text(gui, regex=rf"(?:^|\n){RESUME_ITEM}\. ")
        row.click_input()
        time.sleep(1.5)
        box = gui.check(T("imp.item_reviewed"))
        after = read_counts(gui, checked=before["checked"] + 1)
        journey.facts.update(counts_before_change=before, counts_after_change=after)
        expect(after["total"] == 52 and after["checked"] == before["checked"] + 1,
               f"counts after the change: {after} (before: {before})")
        expect(before["attention"] - after["attention"] in (0, 1),
               f"items needing attention: {before['attention']} → {after['attention']}")
        record = saved_review(gui, sha)
        expect(record is not None, "the change was not saved on this computer")
        form = (record.get("forms") or {}).get(str(record.get("chosen")), {})
        journey.facts["saved_review"] = {key: record.get(key) for key in
                                         ("file", "ocr_language", "chosen", "step", "selected")}
        journey.facts["saved_review"]["reviewed"] = form.get("reviewed")
        expect(len(form.get("reviewed") or ()) == 1, f"saved review: {record}")
        shot_at(gui, box, "item compared with the source")
    with journey.step("restart the program"):
        gui.stop()
        gui.start()
    with journey.step("after the restart the unfinished review is offered"):
        questionnaires(gui)
        element, _ = find_text(gui, texts["offer"])
        shot_at(gui, element, "unfinished review offered")
    with journey.step("the same PDF opened again: the saved review comes back"):
        gui.click(T("q.import"), control_type=("Button", "Text"))
        gui.file_dialog(pdf, save=False)
        gui.wait_text(texts["read"], timeout=600, scroll=False)
        element, line = find_text(gui, texts["restored"], first="up")
        journey.facts["restored"] = line
        gui.wait_text(texts["ocr_used"])
        shot_at(gui, element, "review restored")
    with journey.step("the change, the 52 items and the items needing attention are shown"):
        counts = read_counts(gui)
        journey.facts["counts_after_restore"] = counts
        expect(counts == after, f"after the restart: {counts}; before it: {after}")
        # What is next stands at the foot of the page, always in sight (D53).
        find_text(gui, T("imp.state.next", step="").strip())
        if counts["attention"]:
            find_text(gui, T("imp.filter.attention", count=counts["attention"]))
        # The restored review opens at the item last selected, its editor open.
        box, _ = find_text(gui, T("imp.item_reviewed"), exact=True)
        journey.facts["item_checked_after_restore"] = toggle_state(box)
        expect(journey.facts["item_checked_after_restore"] in (1, None),
               f"item {RESUME_ITEM} is no longer marked as compared with the source")
        shot_at(gui, box, "change restored")
    with journey.step("discard the review (the journey can run again on this computer)"):
        # The review is long: the page stands thousands of pixels down at the
        # item, and the mouse wheel over the item list scrolls the list, not
        # the page (round 7, run 43434129037: the status line with "Discard
        # this review" stayed 3,700 px above the window). After a restart the
        # unfinished review is offered at the top of Questionnaires; the offer
        # opens the review from its file on a page not yet scrolled, where the
        # status line and its Discard are found as the restored text was.
        gui.stop()
        gui.start()
        questionnaires(gui)
        find_text(gui, texts["offer"])
        gui.click(texts["offer"], control_type=("Button", "Text"))
        gui.wait_text(texts["read"], timeout=600, scroll=False)
        find_text(gui, texts["restored"], first="up")
        gui.click(T("imp.discard"), control_type=ICON)      # in the row at the top (D53)
        gui.click(T("imp.discard_confirm"), control_type="Button")
        gui.wait_text(texts["discarded"], timeout=20)
        expect(saved_review(gui, sha) is None, "the saved review was kept after Discard")
        expect(not gui.has_text(texts["offer"]), "the discarded review is still offered")


# ------------------------------------------------- negative paths
# Message boxes of the Windows Save dialog: the buttons by name and by id
# (MessageBox and TaskDialog ids), so that any Windows language is answered.
DIALOG_BUTTONS = {"yes": (("Yes",), ("6", "CommandButton_6")),
                  "no": (("No",), ("7", "CommandButton_7")),
                  "ok": (("OK",), ("1", "CommandButton_1")),
                  "cancel": (("Cancel",), ("2", "CommandButton_2"))}
# Every outcome of a save (workspace_files): a refusal names why.
SAVE_REFUSALS = ("save.folder_read_only", "save.file_locked", "save.blocked", "save.not_written",
                 "save.failed_reason", "save.dialog_failed")


def save_outcomes(target: Path) -> dict:
    """What the program can say after a save to ``target``, in priority
    order: "saved" (naming the file), each refusal, "cancelled"."""
    stem = target.name.split(".")[0]
    found = {"saved": re.compile(re.escape(T("save.saved", path="")) + r".*" + re.escape(stem))}
    found.update({key.split(".", 1)[1]: template_pattern(key) for key in SAVE_REFUSALS})
    found["cancelled"] = re.compile(re.escape(T("save.cancelled")))
    return found


def current_user() -> str:
    """This user for icacls: ``*<SID>`` (any Windows language), else the name."""
    import csv

    with contextlib.suppress(Exception):
        out = subprocess.run(["whoami", "/user", "/fo", "csv", "/nh"], capture_output=True,
                             text=True, timeout=30).stdout.strip()
        sid = next(csv.reader([out]))[1]
        if sid.startswith("S-1-"):
            return "*" + sid
    return os.environ.get("USERNAME", "")


@contextlib.contextmanager
def read_only_folder(folder: Path):
    """``folder`` made read-only for this user: the read-only attribute and
    an access-control entry that denies writing (inherited by its files);
    undone afterwards. Yields facts, including whether the driver itself is
    refused (else the folder is not read-only on this computer)."""
    folder.mkdir(parents=True, exist_ok=True)
    who = current_user()
    attrib = subprocess.run(["attrib", "+R", str(folder)], capture_output=True, text=True)
    # Creating files and writing data, attributes and extended attributes are
    # denied; reading and listing stay allowed (the plain W right would also
    # deny SYNCHRONIZE and READ_CONTROL, and the folder could not be opened).
    deny = subprocess.run(["icacls", str(folder), "/deny", f"{who}:(OI)(CI)(WD,AD,WEA,WA)"],
                          capture_output=True, text=True)
    facts = {"folder": str(folder), "user": who, "attrib_rc": attrib.returncode,
             "icacls_rc": deny.returncode,
             "icacls": " ".join((deny.stdout + deny.stderr).split())[-200:]}
    probe = folder / "driver-probe.txt"
    try:
        probe.write_bytes(b"x")
        facts["driver_refused"] = False
        with contextlib.suppress(OSError):
            probe.unlink()
    except PermissionError:
        facts["driver_refused"] = True
    try:
        yield facts
    finally:
        subprocess.run(["icacls", str(folder), "/remove:d", who], capture_output=True)
        subprocess.run(["attrib", "-R", str(folder)], capture_output=True)


@contextlib.contextmanager
def read_only_file(path: Path, text: str):
    """``path`` with ``text``, read-only (its attribute); writable again afterwards."""
    import stat

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    os.chmod(path, stat.S_IREAD)
    facts = {"file": str(path)}
    try:
        with open(path, "ab"):
            pass
        facts["driver_refused"] = False
    except PermissionError:
        facts["driver_refused"] = True
    try:
        yield facts
    finally:
        os.chmod(path, stat.S_IREAD | stat.S_IWRITE)


def _has_name_box(window) -> bool:
    """The Save dialog itself (it has a File name box), not a message box over it."""
    with contextlib.suppress(Exception):
        return bool(window.descendants(control_type="Edit"))
    return False


def _is_message_box(window) -> bool:
    """A message box: no File name box, and Yes, No or OK to answer it."""
    if _has_name_box(window):
        return False
    with contextlib.suppress(Exception):
        for button in window.descendants(control_type="Button"):
            info = button.element_info
            for answer in ("yes", "no", "ok"):
                names, ids = DIALOG_BUTTONS[answer]
                if (info.name or "").replace("&", "") in names or (info.automation_id or "") in ids:
                    return True
    return False


def save_dialog_windows(gui: Gui) -> tuple[list, list]:
    """(Save dialogs, message boxes) of the program now. UI Automation lists
    a window owned by another under its owner (Gui.dialogs), so a message
    box of the Save dialog may be one of that dialog's children."""
    dialogs, boxes = [], []
    for window in gui.dialogs():
        if not _has_name_box(window):
            if _is_message_box(window):
                boxes.append(window)
            continue
        dialogs.append(window)
        with contextlib.suppress(Exception):
            boxes += [child for child in window.children()
                      if child.element_info.class_name == "#32770" and _is_message_box(child)]
    return dialogs, boxes


def _dialog_text(window) -> str:
    parts = []
    with contextlib.suppress(Exception):
        parts.append(window.window_text())
    with contextlib.suppress(Exception):
        parts += [e.element_info.name for e in window.descendants(control_type="Text")
                  if (e.element_info.name or "").strip()]
    return " | ".join(part for part in parts if part)


def _press(window, *answers: str) -> str:
    """Press the first of ``answers`` (DIALOG_BUTTONS keys) the window offers."""
    from pywinauto import keyboard

    buttons = []
    with contextlib.suppress(Exception):
        buttons = window.descendants(control_type="Button")
    for answer in answers:
        names, ids = DIALOG_BUTTONS[answer]
        for button in buttons:
            info = button.element_info
            if (info.name or "").replace("&", "") in names or (info.automation_id or "") in ids:
                button.click_input()
                time.sleep(0.8)
                return answer
    keyboard.send_keys("{ESC}")
    time.sleep(0.8)
    return "escape"


def refused_save(gui: Gui, button: str, target: Path) -> dict:
    """Press ``button`` and save to ``target`` in the Windows Save dialog
    where the save cannot succeed. Unlike Gui.file_dialog, the dialog's own
    questions are answered so that the program gets the path wherever
    Windows lets it: Yes to replacing an existing file, otherwise No (never
    "save somewhere else instead"). When Windows itself refuses the location
    and the dialog stays open, it is cancelled. Returns what happened."""
    from pywinauto import keyboard

    gui.click(button, control_type=("Button", "Text"))
    deadline, dialog = time.monotonic() + 30, None
    while time.monotonic() < deadline and dialog is None:
        dialog = next((w for w in gui.dialogs() if _has_name_box(w)), None)
        time.sleep(0.5)
    expect(dialog is not None, "the Windows Save dialog did not open")
    time.sleep(1.0)
    edits = []
    with contextlib.suppress(Exception):
        edits = dialog.descendants(control_type="Edit")
    edit = next((e for key in ("1001", "1148") for e in edits
                 if e.element_info.automation_id == key), None)
    if edit is None and edits:
        edit = max(edits, key=lambda e: e.element_info.rectangle.top)
    if edit is not None:
        with contextlib.suppress(Exception):
            edit.click_input()
    else:
        keyboard.send_keys("%n")
    time.sleep(0.3)
    keyboard.send_keys("^a{BACKSPACE}")
    keyboard.send_keys(escape_keys(str(target)), with_spaces=True, pause=0.01)
    time.sleep(0.4)
    keyboard.send_keys("{ENTER}")
    facts = {"typed": str(target), "dialog_messages": [], "answers": [],
             "cancelled_by_driver": False}
    answered, quiet = set(), time.monotonic()
    end = time.monotonic() + 40
    while time.monotonic() < end:
        windows, boxes = save_dialog_windows(gui)
        if not windows and not boxes:
            break
        for box in boxes:
            handle = getattr(box.element_info, "handle", None) or id(box)
            if handle in answered:
                continue
            answered.add(handle)
            text = _dialog_text(box)
            gui.shot("save dialog message")
            replace = re.search(r"replace|already exists", text, re.IGNORECASE)
            facts["dialog_messages"].append(text)
            facts["answers"].append(_press(box, *(("yes",) if replace else ()), "no", "ok",
                                           "cancel"))
            quiet = time.monotonic()
        if not boxes and windows and time.monotonic() - quiet > 5:
            # Only the Save dialog is open: Windows refused the location (or
            # went into a folder). Cancel it; nothing may be saved elsewhere.
            gui.shot("save dialog still open")
            for window in windows:
                facts["answers"].append(_press(window, "cancel"))
            facts["cancelled_by_driver"] = True
            quiet = time.monotonic()
        time.sleep(0.5)
    if any(save_dialog_windows(gui)):
        gui.shot("save dialog stayed open")
        raise StepFailure("the Windows Save dialog stayed open")
    return facts


def program_outcome(gui: Gui, target: Path) -> tuple[str, str]:
    """(outcome, message) the program shows after a save to ``target``."""
    time.sleep(3)        # the outcome replaces any earlier one on screen
    return wait_any(gui, save_outcomes(target), timeout=40)


def check_refused(journey: Journey, name: str, attempt: dict, outcome: str, message: str,
                  *, unchanged: bool) -> None:
    """A save that could not succeed was not claimed as saved, nothing was
    written, and whoever refused it said why: the program (when it got the
    path) or Windows' Save dialog (the program then says nothing was saved)."""
    attempt.update(outcome=outcome, message=message)
    journey.facts[name] = attempt
    expect(outcome != "saved", f"the program claims a save that cannot have succeeded: {message}")
    expect(unchanged, "a file was written or changed where the save had to fail")
    if attempt["cancelled_by_driver"]:
        attempt["refused_by"] = "the Windows Save dialog"
        expect(outcome == "cancelled", f"after Windows refused the location: {message}")
        expect(attempt["dialog_messages"], "the Save dialog stayed open without a message")
    else:
        attempt["refused_by"] = "the program"
        expect(outcome in ("folder_read_only", "file_locked", "blocked"),
               f"the program did not say why it could not save: {message}")


def assistant_states() -> dict:
    """What the assistant section can show, in priority order: a Send
    button (a provider is connected on this computer) or why it is off."""
    return {"ready": template_pattern("assistant.send"),
            "no_key": T("assistant.off.no_key"),
            "no_model": template_pattern("assistant.off.no_model"),
            "no_store": T("assistant.off.no_store")}


def ai_traffic(gui: Gui, title: str) -> dict:
    """What the program recorded of AI requests: the project's audit log (a
    request that may have reached a provider is always logged), today's
    token count and the local log of requests without a project."""
    import ai_assist
    import ai_providers

    usage = {}
    with contextlib.suppress(OSError, ValueError):
        usage = read_json(ai_providers.usage_path(data_folder(gui)))
    return {"logged_requests": len(project_query(
                gui, title, "SELECT id FROM events WHERE kind = 'ai_request'")),
            "tokens_today": int(usage.get("tokens", 0) or 0),
            "local_log": ai_assist.local_log_path(data_folder(gui)).exists()}


def permission(gui: Gui, title: str, source: str, allowed: int, timeout: float = 15) -> list:
    """The stored decision for ``source``, once it is ``allowed`` (or the timeout)."""
    deadline = time.monotonic() + timeout
    while True:
        rows = project_query(gui, title, "SELECT allowed FROM ai_permissions WHERE source = ?",
                             (source,))
        if [row[0] for row in rows] == [allowed] or time.monotonic() > deadline:
            return [row[0] for row in rows]
        time.sleep(0.5)


def journey_negative_paths(gui: Gui, work: Path, journey: Journey) -> None:
    """Negative paths a researcher can meet, as far as the packaged program
    shows them: (a) saving a result into a folder made read-only (attribute
    and ACL) and over a read-only file, each refused in words and never
    claimed as saved; (b) the AI assistant on a result without a provider:
    it says why and offers nothing to send, and nothing is sent; (c) an AI
    permission allowed and revoked for the project. A request refused after
    the revocation needs a connected provider (a real key and a model): it
    is recorded as not reachable, never attempted. No key is used anywhere.
    tests/test_stage368_acceptance.py walks the same flow."""
    import workspace_ai
    from stage36_fixtures import generator

    create_project(gui, journey, NEGATIVE_PROJECT)
    open_data(gui, journey, generator().create_csv(work))
    accept_levels(gui, journey)
    with journey.step("a result to save: describe UCLA"):
        nav(gui, "nav.analyze")
        gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
        click_chip(gui, T("goal.describe"))
        gui.choose(T("role.variable"), option_label("UCLA", "scale"), options=stage36_options())
        gui.click(regex="^" + re.escape(T("rec.run", method="")), control_type="Button")
        gui.wait_text("Descriptive: UCLA", timeout=120)
        find_text(gui, T("results.save_txt"), exact=True, timeout=120)
    locked = work / "read-only-folder"
    with journey.step("(a) save TXT into a folder made read-only: refused, not claimed"):
        target = locked / "negative_result.txt"
        with read_only_folder(locked) as lock:
            expect(lock["driver_refused"], f"the folder could not be made read-only: {lock}")
            attempt = refused_save(gui, T("results.save_txt"), target)
            outcome, message = program_outcome(gui, target)
            attempt.update(lock)
            check_refused(journey, "read_only_folder", attempt, outcome, message,
                          unchanged=not target.exists())
        element, _ = find_text(gui, message)
        shot_at(gui, element, "read-only folder refused")
    with journey.step("(a) save TXT over a read-only file: refused, the file unchanged"):
        existing = work / "read-only-file" / "negative_report.txt"
        original = "Fictional placeholder: this file must stay as it is.\n"
        # Typed without its extension: the dialog accepts the new name and the
        # program adds ".txt" (workspace_files.with_extension), which is the
        # read-only file; the program itself must then refuse.
        typed = existing.with_name("negative_report")
        with read_only_file(existing, original) as lock:
            expect(lock["driver_refused"], f"the file could not be made read-only: {lock}")
            find_text(gui, T("results.save_txt"), exact=True, timeout=60)
            attempt = refused_save(gui, T("results.save_txt"), typed)
            outcome, message = program_outcome(gui, existing)
            attempt.update(lock, placeholder_left=typed.exists())
            check_refused(journey, "read_only_file", attempt, outcome, message,
                          unchanged=existing.read_text(encoding="utf-8") == original)
        element, _ = find_text(gui, message)
        shot_at(gui, element, "read-only file refused")
    before = ai_traffic(gui, NEGATIVE_PROJECT)
    journey.facts["ai_traffic_before"] = before
    with journey.step("(b) the AI assistant without a provider: why, and nothing to send"):
        header, _ = find_text(gui, regex="^" + re.escape(T("assistant.title")), first="up")
        header.click_input()
        try:
            state, text = wait_any(gui, assistant_states(), timeout=10)
        except StepFailure:
            print("  [assistant] the click did not open the section; opening it through "
                  "UI Automation", flush=True)
            try:
                header.expand()
            except Exception:
                Gui.activate(header)
            state, text = wait_any(gui, assistant_states(), timeout=20)
        journey.facts["assistant"] = {"state": state, "text": text}
        if state == "ready":
            journey.facts["assistant"]["note"] = (
                "a provider is connected on this computer, so (b) and (c) do not apply; "
                "nothing was sent")
        else:
            element, _ = find_text(gui, T("assistant.off_title"))
            sends = gui.query(regex="^" + re.escape(T("assistant.send", provider="\0",
                                                      model="").split("\0")[0]),
                              control_type="Button")
            expect(not sends, f"a Send button is offered without a provider: {len(sends)}")
            shot_at(gui, element, "assistant not connected")
            gui.click(T("assistant.open_settings"), control_type=("Button", "Text"))
            # Settings → AI providers, below the appearance, profile and AI
            # assistance cards (several thousand pixels down).
            key_state, key_text = wait_any(gui, {
                "no_key": workspace_ai.t("en", "no_key", provider="OpenAI"),
                "no_store": workspace_ai.t("en", "no_store"),
                "stored": workspace_ai.t("en", "stored", provider="OpenAI")},
                timeout=120, step=5)
            journey.facts["assistant"]["settings"] = {"key": key_state, "text": key_text}
            element, _ = find_text(gui, key_text)
            shot_at(gui, element, "no key stored")
            element, _ = find_text(gui, T("ai.unavailable"), first="up", timeout=120)
            shot_at(gui, element, "AI assistance not connected")
    with journey.step("(c) an AI permission allowed, then revoked for the project"):
        if journey.facts["assistant"]["state"] == "ready":
            journey.facts["permission"] = "not attempted: a provider is connected on this computer"
        else:
            nav(gui, "nav.settings")
            find_text(gui, T("ai.sources", title=NEGATIVE_PROJECT), timeout=120)
            allowed = gui.check(T("ai.allow"), True, index=0)       # the first: Project overview
            stored = permission(gui, NEGATIVE_PROJECT, "overview", 1)
            shot_at(gui, allowed, "permission allowed")
            gui.check(T("ai.allow"), False, index=0)
            revoked = permission(gui, NEGATIVE_PROJECT, "overview", 0)
            changes = [json.loads(detail) for (detail,) in project_query(
                gui, NEGATIVE_PROJECT, "SELECT detail FROM events WHERE kind = 'ai_permission' "
                                       "ORDER BY id")]
            journey.facts["permission"] = {"overview_allowed": stored, "overview_revoked": revoked,
                                           "logged": changes[-2:]}
            expect(stored == [1] and revoked == [0], f"overview stored {stored}, then {revoked}")
            expect(changes[-2:] == [{"source": "overview", "allowed": True},
                                    {"source": "overview", "allowed": False}],
                   f"the permission changes logged in the project: {changes[-2:]}")
        journey.facts["request_after_revocation"] = (
            "not reachable without a connected provider: the assistant prepares and sends a "
            "request only with a provider, a key in the credential store and a model, and any "
            "Send then contacts that provider; no key is used here. The refusal of a revoked "
            "source is covered by tests/test_workspace_assistant.py (RefusalTests, a fake "
            "credential store and a local mock provider)")
    with journey.step("nothing was sent to an AI provider"):
        after = ai_traffic(gui, NEGATIVE_PROJECT)
        journey.facts["ai_traffic_after"] = after
        expect(after == before, f"AI traffic recorded: before {before}, after {after}")


# ============================ Stage 36.8 review findings K1 and K2 (#62)
# tests/test_stage368_review_journeys.py walks both flows in the workspace harness.
CONFIRMATIONS_PROJECT = "Fictional confirmations study"
REPORT_PROJECT = "Fictional report composition"
SECOND_REPORT_PROJECT = "Fictional second study"
DESCRIPTIVE_UCLA = "Descriptive: UCLA"                     # the describe result's title
# D35: the same two results as a Latvian report names them, in that order.
TITLES_LV = ["Aprakstošā statistika: UCLA", "Spīrmena ρ: UCLA ar citiem mainīgajiem (skaits: 8)"]
REPORT_TITLE = "Fictional loneliness study"
REPORT_NOTE = "Fictional reading: loneliness goes with more cautious action."
LEFT_OUT = "limitations"                                  # the section left out (research_report)
REPORT_LANGUAGES = ["English", "Latviešu", "Русский"]       # the report language dropdown
REPORT_LAYOUTS = ("apa7", "thesis", "own")                  # the layout dropdown (D37)
PROGRAMME = "du-psychology-2023"                              # its requirements (D38)


def run_button() -> str:
    """The guided Run button ("Run <method>"), not "Run again" beside a task's result."""
    run, again = T("rec.run", method=""), T("task.rerun")
    return "^" + re.escape(run) + "(?!" + re.escape(again[len(run):]) + "$)"


def group_confirmations(options: dict | None = None) -> dict[str, str]:
    """``{"design": label, "data": label}``: what the group comparison of
    several outcomes asks the researcher to confirm (engine wording), for
    these options (a two-group test: ``{"two_group_method": ...}``)."""
    from workspace_methods import METHODS, default_options, required_confirmations
    from workspace_text import label as engine_label

    spec = METHODS["batch_groups"]
    found = {}
    for confirmation in required_confirmations(spec, {**default_options(spec), **(options or {})}):
        found.setdefault(confirmation.kind, engine_label("en", confirmation.label))
    return found


def group_runs(gui: Gui, title: str) -> list[list[str]]:
    """The outcomes of every group-comparison result of the project, in the
    order they were calculated (its database, read-only)."""
    rows = project_query(gui, title, "SELECT roles FROM runs WHERE method = 'batch_groups' "
                                     "ORDER BY rowid")
    return [list(json.loads(roles).get("outcomes") or ()) for (roles,) in rows]


def project_runs(gui: Gui, title: str) -> int:
    """How many results (runs of any method) the project holds."""
    return project_query(gui, title, "SELECT COUNT(*) FROM runs")[0][0]


def runs_after(gui: Gui, title: str, before: int, wait: float = 10) -> int:
    """How many results the project holds once ``wait`` seconds have passed
    (earlier if one more than ``before`` appears)."""
    deadline = time.monotonic() + wait
    while True:
        count = project_runs(gui, title)
        if count > before or time.monotonic() > deadline:
            return count
        time.sleep(1)


def confirmation_states(gui: Gui, labels) -> dict[str, int | None]:
    """The toggle state of each confirmation box, read through UI Automation."""
    return {label: toggle_state(gui.find(label, control_type="CheckBox")) for label in labels}


def journey_confirmations(gui: Gui, work: Path, journey: Journey) -> None:
    """Review finding K1 on the packaged program (spec B: change the
    variables, then run again). A design confirmation (independent groups)
    holds while its variables are the same; a data confirmation (outcome
    distributions, outliers, group sizes) holds for one table, one set of
    variables and one method. After a batch run the program keeps the
    researcher in the task with its variables step above the result
    ("Change variables"), so the outcomes are changed after the run.
    UI Automation reports every button as enabled (docs/STAGE368_A11Y_AND_
    LOCALE.md §1): instead of Run's state, the project's database shows
    that Run, Ctrl+Enter and Run again add no result before the data
    confirmation is given again. tests/test_stage368_review_journeys.py
    walks the same flow."""
    from stage36_fixtures import SCALES, generator

    labels = group_confirmations()
    design, data = labels["design"], labels["data"]
    dropped, title = SCALES[0], CONFIRMATIONS_PROJECT
    create_project(gui, journey, title)
    open_data(gui, journey, generator().create_csv(work))
    accept_levels(gui, journey)
    with journey.step("eight scales by UCLA_Level, both confirmations, Run"):
        nav(gui, "nav.analyze")
        gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
        click_chip(gui, T("goal.compare"))
        gui.choose(T("role.group"), option_label("UCLA_Level", "ordinal"),
                   options=stage36_options())
        pick_all_quantitative(gui, 10)
        gui.check(option_label("Age", "scale"), False)
        gui.check(option_label("UCLA", "scale"), False)
        gui.wait_text("only when every group has at least five values", timeout=20)
        gui.check(design)
        gui.check(data)
        gui.click(regex=run_button(), control_type="Button")
        gui.wait_text(T("task.title_compare", group="UCLA_Level", count=8), timeout=180)
        runs = group_runs(gui, title)
        journey.facts["first_run_outcomes"] = runs[-1] if runs else None
        expect(len(runs) == 1 and sorted(runs[0]) == sorted(SCALES),
               f"group comparisons in the project: {runs}")
    with journey.step(f"after the run, {dropped} left out of the outcomes"):
        gui.click(T("task.change_variables"), control_type=("Button", "Text"))
        gui.check(option_label(dropped, "scale"), False)
    with journey.step("the design confirmation holds, the data confirmation is cleared"):
        states = confirmation_states(gui, (design, data))
        journey.facts["after_outcome_change"] = states
        expect(states[design] == 1, f"{design!r} after other outcomes: {states[design]}")
        expect(states[data] == 0, f"{data!r} after other outcomes: {states[data]}")
        element, _ = find_text(gui, T("design.reconfirm"))
        shot_at(gui, element, "data confirmation to give again")
    with journey.step("Run, Ctrl+Enter and Run again add no result before re-confirming"):
        before = project_runs(gui, title)
        attempts = {"runs_before": before}
        gui.click(regex=run_button(), control_type="Button")
        attempts["after_run"] = runs_after(gui, title, before)
        gui.keys("^{ENTER}")
        attempts["after_ctrl_enter"] = runs_after(gui, title, before)
        # Said in the status line after Ctrl+Enter; also Run's tooltip, so
        # only a fact, the database count above is the evidence.
        attempts["confirm_first_text_shown"] = gui.has_text(T("disabled.confirm_first"))
        gui.click(T("task.rerun"), control_type="Button")
        attempts["after_run_again"] = runs_after(gui, title, before)
        journey.facts["attempts_before_reconfirming"] = attempts
        expect(all(attempts[key] == before for key in ("after_run", "after_ctrl_enter",
                                                       "after_run_again")),
               f"a result was added before the data confirmation was given again: {attempts}")
    with journey.step(f"the data confirmation given again: a result for {len(SCALES) - 1} "
                      f"outcomes"):
        gui.check(data)
        gui.click(regex=run_button(), control_type="Button")
        expect(runs_after(gui, title, before, wait=180) == before + 1, "no second result")
        runs = group_runs(gui, title)
        journey.facts["second_run_outcomes"] = runs[-1]
        expect(sorted(runs[-1]) == sorted(SCALES[1:]),
               f"outcomes of the second result: {runs[-1]}")
        element, _ = find_text(gui, T("task.versions", count=2), timeout=60)
        shot_at(gui, element, "second result of the task")
    with journey.step("another grouping variable, Sex (two groups): both cleared"):
        gui.choose(T("role.group"), option_label("Sex", "nominal"), options=stage36_options())
        find_text(gui, design, exact=True)
        asked = [name for name in dict.fromkeys(
            e.element_info.name or "" for e in gui.query(control_type="CheckBox"))
            if name and " · " not in name]              # not a variable's box ("Age · …")
        states = confirmation_states(gui, asked)
        expected = list(group_confirmations({"two_group_method": "welch"}).values())
        journey.facts["two_group_test"] = {"asked": asked, "states": states,
                                           "engine_labels": expected}
        expect(sorted(asked) == sorted(expected), f"the two-group test asks for {asked}")
        expect(all(state == 0 for state in states.values()),
               f"confirmations given for UCLA_Level are still ticked: {states}")
        element, _ = find_text(gui, T("design.reconfirm"))
        shot_at(gui, element, "both confirmations to give again")


def press_in_row(gui: Gui, row_text: str, name: str):
    """Press the control named ``name`` (an icon button, named by its
    tooltip) in the same row as the text ``row_text`` (a report entry)."""
    anchor, _ = find_text(gui, row_text, exact=True)
    box = anchor.element_info.rectangle
    middle = (box.top + box.bottom) // 2
    found = []
    for element in gui.query(name):
        with contextlib.suppress(Exception):
            rect = element.element_info.rectangle
            if rect.left >= box.left and abs((rect.top + rect.bottom) // 2 - middle) <= 45:
                found.append((abs((rect.top + rect.bottom) // 2 - middle), element))
    expect(found, f"no {name!r} in the row of {row_text!r}")
    element = min(found, key=lambda pair: pair[0])[1]
    element.click_input()
    time.sleep(1.0)
    return element


def set_box(gui: Gui, box, value: bool):
    """Tick or clear a checkbox found by pattern (Gui.check needs its exact name)."""
    if toggle_state(box) != int(value):
        rect = box.element_info.rectangle
        box.click_input(coords=(min(20, rect.width() // 2), rect.height() // 2))
        time.sleep(0.8)
    if toggle_state(box) not in (int(value), None):
        with contextlib.suppress(Exception):
            box.toggle()
        time.sleep(0.8)
    expect(toggle_state(box) in (int(value), None), f"the box could not be set to {value}")
    return box


def section_pattern(language: str, key: str = LEFT_OUT) -> str:
    """The Reports page's box of one section, "14. Limitations · …": its
    title is written in the report's language."""
    import research_report as rr

    number = rr.SECTIONS.index(key) + 1
    return rf"^{number}\. {re.escape(rr.text(language, key))} · "


def section_box(gui: Gui, language: str, key: str = LEFT_OUT):
    box, _ = find_text(gui, regex=section_pattern(language, key), timeout=60,
                       control_type="CheckBox")
    return box


def result_view(gui: Gui, name: str) -> None:
    """Show one view of the open result (SAI Phase 3): ``summary``,
    ``tables``, ``checks``, ``report`` or ``provenance``. A result shown for
    the first time opens at its summary; going back to one keeps the view."""
    from workspace_analyze import ResultsPage

    gui.click(regex=segment(T(ResultsPage.VIEWS[name])), control_type="Button")
    time.sleep(0.8)


def data_view(gui: Gui, name: str) -> None:
    """Show one view of the Data page (SAI Phase 3, D14): ``variables``,
    ``scales`` (with the groups from a scale), ``preview`` (with the import
    options), ``prepare`` or ``export``. A dataset opens at its variables;
    the page keeps the view chosen."""
    from workspace_shell import DataPage

    gui.click(regex=segment(T(DataPage.VIEWS[name])), control_type="Button")
    time.sleep(0.8)


def open_interpretation(gui: Gui) -> None:
    """Open a result's Interpretation section (it holds the researcher's
    note), unless it is open already: a click on an open section closes it.

    The search for the note scrolls the page down, so the section's header
    is looked up again, and scrolled back into view, right before each
    press. Pressing the header found before that search clicked where it had
    been: once the page is long enough to scroll it out of view (the Export
    card of Stage 37 made the Results page longer by its height), the click
    landed above the content and the section never opened (PR #78 run
    43498631988)."""
    pattern = "^" + re.escape(T("results.interpretation")) + r"(\n|$)"
    find_text(gui, regex=pattern)
    for attempt in range(3):
        with contextlib.suppress(StepFailure):
            find_text(gui, T("results.notes"), exact=True, timeout=6, moves=3)
            return
        header, _ = find_text(gui, regex=pattern, first="up")
        if not gui.clickable(header):
            raise StepFailure("the Interpretation header cannot be scrolled into view")
        if attempt == 0:
            header.click_input()
        else:
            try:
                header.expand()
            except Exception:
                Gui.activate(header)
        time.sleep(1.0)
    raise StepFailure("the Interpretation section did not open")


VERIFIED_ESTIMATES = re.escape(": verified estimates") + r"(\n|$)"


def fold_rows(gui: Gui, wait: float):
    """The column header *Parameter* of the open fold of verified estimates
    (None: it is closed), looked up in the tree, not on screen: see
    fold_row_into_view. The method's own tables name their columns
    otherwise, and a closed fold builds none of its rows."""
    deadline = time.monotonic() + wait
    while True:
        found = gui.query("Parameter")
        if found or time.monotonic() > deadline:
            return found[0] if found else None
        time.sleep(0.5)


def open_verified_estimates(gui: Gui) -> tuple[object, object]:
    """Open the folded list of verified estimates in the result's Tables view
    (SAI Phase 3, D16: a list of more than 30 rows, above the method's own
    tables, is folded under its number and title), unless it is open
    already: a click on an open section closes it. Returns its header and
    its table's first row, the column header *Parameter*."""
    header, _ = find_text(gui, regex=VERIFIED_ESTIMATES, first="up")
    for attempt in range(3):
        first_row = fold_rows(gui, wait=1 if attempt == 0 else 6)
        if first_row is not None:
            return header, first_row
        header, _ = find_text(gui, regex=VERIFIED_ESTIMATES, first="up")
        if not gui.clickable(header):
            raise StepFailure("the verified estimates' header cannot be scrolled into view")
        if attempt == 0:
            header.click_input()
        else:
            try:
                header.expand()
            except Exception:
                Gui.activate(header)
        time.sleep(1.0)
    first_row = fold_rows(gui, wait=6)
    if first_row is None:
        raise StepFailure("the verified estimates did not open")
    return header, first_row


def fold_row_into_view(gui: Gui, header, first_row, row) -> tuple[int, int, int, int] | None:
    """Scroll ``row``, a row of the open fold under ``header`` whose first
    row is ``first_row``, onto the screen; returns where it is shown (left,
    top, right, bottom), or None.

    UI Automation keeps reporting the rows of an open fold (an
    ExpansionTile) where they were when it opened, however the page
    scrolls, while its header and everything outside it move with the page.
    In the CI run of 3a7aade the row "α if deleted: ZEP04" was reported
    about 6,000 px below where it was shown, level with the item table's
    ZEP04 row, and was read with that row's cells. The rows keep their
    distances from one another and the first row starts where the header
    ends, so the header places a row (also once the positions are right)."""
    with contextlib.suppress(Exception):
        own, first = row.element_info.rectangle, first_row.element_info.rectangle
        below, height = own.top - first.top, own.height()
        _, top, _, bottom = gui.content_box()
        lowest = (gui.footer_top() or bottom) - 20 - height
        for _ in range(60):
            shown = header.element_info.rectangle.bottom + below
            if top + 40 <= shown <= lowest:
                return own.left, shown, own.right, shown + height
            gui.wheel(-2 if shown > lowest else 2)
    return None


def close_verified_estimates(gui: Gui, header) -> bool:
    """Close the fold opened by open_verified_estimates with a click on its
    header (it moves with the page); True once its rows have left the tree."""
    if fold_rows(gui, wait=0) is not None:
        gui.scroll_into_view(header)
        if gui.clickable(header):
            header.click_input()
    deadline = time.monotonic() + 10
    while fold_rows(gui, wait=0) is not None:
        if time.monotonic() > deadline:
            return False
        time.sleep(0.5)
    return True


def saved_entries(gui: Gui, title: str, method: str, wait: float = 15) -> dict:
    """The note and reviewed checks the project holds for its ``method``
    result (typed text reaches the program a little after the keys)."""
    deadline = time.monotonic() + wait
    while True:
        rows = project_query(gui, title, "SELECT note, provenance FROM runs WHERE method = ?",
                             (method,))
        found = {"note": rows[0][0], "reviewed": json.loads(rows[0][1]).get("reviewed")} \
            if rows else {}
        if (found.get("note") == REPORT_NOTE and found.get("reviewed")) or \
                time.monotonic() > deadline:
            return found
        time.sleep(1)


def batch_title(csv_path: Path) -> str:
    """The title of the eight-correlation batch result, from the engine."""
    import pandas as pd

    from batch_correlation import correlate_many
    from stage36_fixtures import SCALES

    return correlate_many(pd.read_csv(csv_path), "UCLA", list(SCALES),
                          method="spearman").table().title


def docx_tables(path: Path) -> list[list[list[str]]]:
    """Every table of a Word document as rows of cell texts."""
    from docx import Document

    return [[[cell.text.strip() for cell in row.cells] for row in table.rows]
            for table in Document(str(path)).tables]


def report_order(path: Path, language: str) -> dict[str, list[str]]:
    """The results in the order the research report lists them: its data and
    sample table and its reproducibility appendix (research_report)."""
    from research_report import TEXT as REPORT

    order = {}
    for table in docx_tables(path):
        if table and tuple(table[0]) == tuple(REPORT[language]["data_columns"]):
            order["data_and_sample"] = [row[0] for row in table[1:]]
        if table and tuple(table[0]) == tuple(REPORT[language]["appendix_columns"]):
            order["appendix"] = [row[1] for row in table[1:]]
    return order


def word_layout(document) -> dict:
    """The margins in millimetres, the line spacing and what stands under
    each figure of a Word file (D37)."""
    from docx.oxml.ns import qn
    from report_layout import SIDES

    lines = document.paragraphs
    return {"margins": [round(getattr(document.sections[0], f"{side}_margin").mm, 1)
                        for side in SIDES],
            "spacing": document.styles["Normal"].paragraph_format.line_spacing,
            "below": [after.text for line, after in zip(lines, lines[1:])
                      if line._p.findall(".//" + qn("w:drawing"))]}


def programme_choices() -> list[str]:
    """The list *Requirements of my programme* as an English interface has it."""
    import requirement_profiles as rp

    return [T("reports.programme.none"), *(p.name("en") for p in rp.offered())]


def word_pictures(document) -> list[bytes]:
    return [part.blob for part in document.part.package.iter_parts()
            if str(part.partname).startswith("/word/media/")]


def pictures_in_colour(document) -> list[bool]:
    """Of each picture of a Word file, whether it has a colour (D38)."""
    from io import BytesIO

    from PIL import Image

    found = []
    for blob in word_pictures(document):
        with Image.open(BytesIO(blob)) as picture:
            red, green, blue = picture.convert("RGB").split()
            found.append(not red.tobytes() == green.tobytes() == blue.tobytes())
    return found


def letters_of_pictures(document) -> list[float]:
    """Of each picture of a Word file, the size of its smallest letters in
    points (D39): what the file says and the width the document gives it."""
    from figure_page import size_of, smallest_letters

    pictures, shapes = word_pictures(document), document.inline_shapes
    widths = {shape._inline.graphic.graphicData.pic.blipFill.blip.embed: shape.width.inches
              for shape in shapes}
    blobs = {document.part.related_parts[embed].blob: width for embed, width in widths.items()}
    return [round((smallest_letters(blob) or 0) * blobs[blob] / (size_of(blob) or (1, 1))[0], 1)
            for blob in pictures]


def report_checks(batch: str) -> dict[str, str]:
    """The batch result's first assumption check (reviewed) and its second
    (left open), as the Latvian report writes them."""
    from interpretation_i18n import translate_assumption
    from interpretation_wizard import METHOD_PROFILES
    from research_report import TEXT as REPORT

    first, second = METHOD_PROFILES["batch_correlation"].assumptions[:2]
    return {"reviewed": first, "open": second,
            "reviewed_lv": f"{translate_assumption(first, 'lv')} — "
                           f"{REPORT['lv']['assumption_reviewed']}",
            "open_lv": f"{translate_assumption(second, 'lv')} — {REPORT['lv']['assumption_open']}"}


def journey_report_composition(gui: Gui, work: Path, journey: Journey) -> None:
    """Review finding K2 on the packaged program (spec G: compose the report,
    restart, the composition is kept). Two results go into the report and
    their order is changed with the Reports page's own Move up; the batch
    result gets a researcher's note and one assumption check reviewed; the
    report gets a title, one section left out, Latvian and the layout of a
    thesis (D37). After a restart all of it is back, and the Word report has
    the results in that order, the title, no left-out section, the reviewed
    check marked in Latvian, the margins of the layout and the titles of the
    figures below them. Then a programme is chosen, and the next Word report
    has the pages of its guide and no colour in its figures (D38). A second
    project created in the hub shows none of it.
    tests/test_stage368_review_journeys.py walks the same flow."""
    import research_report as rr
    from stage36_fixtures import generator

    csv_path = generator().create_csv(work)
    batch = batch_title(csv_path)
    checks = report_checks(batch)
    journey.facts["engine_titles"] = [batch, DESCRIPTIVE_UCLA]
    create_project(gui, journey, REPORT_PROJECT)
    open_data(gui, journey, csv_path)
    accept_levels(gui, journey)
    with journey.step("eight correlations: a result in the report"):
        run_eight_correlations(gui)
        gui.click(T("results.add_report"), control_type="Button")
        gui.find(T("results.in_report"), control_type="Button", timeout=20)
    with journey.step("a description of UCLA: a second result in the report"):
        gui.click(T("task.new"), control_type="Button")
        click_chip(gui, T("goal.describe"))
        gui.choose(T("role.variable"), option_label("UCLA", "scale"), options=stage36_options())
        gui.click(regex=run_button(), control_type="Button")
        gui.wait_text(DESCRIPTIVE_UCLA, timeout=120)
        gui.click(T("results.add_report"), control_type="Button")
        gui.find(T("results.in_report"), control_type="Button", timeout=20)
    with journey.step("Move up on the Reports page: the description first"):
        nav(gui, "nav.reports")
        find_text(gui, f"1. {batch}", exact=True)
        press_in_row(gui, f"2. {DESCRIPTIVE_UCLA}", T("reports.move_up"))
        element, _ = find_text(gui, f"1. {DESCRIPTIVE_UCLA}", exact=True, timeout=20)
        find_text(gui, f"2. {batch}", exact=True)
        shot_at(gui, element, "report order changed")
    with journey.step("the batch result: one check reviewed and a researcher's note"):
        press_in_row(gui, f"2. {batch}", T("reports.open_result"))
        gui.wait_text(batch, timeout=30)
        result_view(gui, "checks")
        box = gui.check(checks["reviewed"])
        open_interpretation(gui)
        gui.type_into(T("results.notes"), REPORT_NOTE)
        saved = saved_entries(gui, REPORT_PROJECT, "batch_correlation")
        journey.facts["saved_note_and_review"] = saved
        expect(saved == {"note": REPORT_NOTE, "reviewed": [checks["reviewed"]]},
               f"saved in the project: {saved}")
        shot_at(gui, box, "check reviewed")
    with journey.step("a study title, the limitations left out, the report in Latvian"):
        nav(gui, "nav.reports")
        gui.type_into(T("reports.study_title"), REPORT_TITLE)
        gui.keys("{TAB}")                  # the title is saved when its field is left
        set_box(gui, section_box(gui, "en"), False)
        gui.choose(T("reports.language"), "Latviešu", options=REPORT_LANGUAGES)
        box = section_box(gui, "lv")       # the sections are named in the report's language
        expect(toggle_state(box) == 0 and T("reports.section_off") in element_text(gui, box),
               f"the section is not left out: {element_text(gui, box)!r}, "
               f"toggle state {toggle_state(box)}")
        settings = [json.loads(detail) for (detail,) in project_query(
            gui, REPORT_PROJECT, "SELECT detail FROM events WHERE kind = 'report_settings' "
                                 "ORDER BY id")]
        journey.facts["saved_report_settings"] = settings[-1] if settings else None
        expect(settings and settings[-1] == {"title": REPORT_TITLE, "sections_off": [LEFT_OUT],
                                             "language": "lv"},
               f"report settings saved in the project: {settings[-1:] or None}")
        shot_at(gui, box, "section left out")
    with journey.step("the layout of a thesis for the Word file"):
        from report_layout import SIDES, THESIS

        gui.choose(T("reports.layout"), T("reports.layout.thesis.choice"),
                   options=[T(f"reports.layout.{name}.choice") for name in REPORT_LAYOUTS],
                   current=T("reports.layout.apa7.choice"))
        element, _ = find_text(gui, T("reports.layout.thesis.hint"), exact=True, first="up")
        (saved,) = project_query(gui, REPORT_PROJECT, "SELECT detail FROM events WHERE kind = "
                                                      "'report_settings' ORDER BY id DESC LIMIT 1")
        journey.facts["saved_layout"] = json.loads(saved[0]).get("layout")
        expect(journey.facts["saved_layout"] == THESIS.to_dict(),
               f"the layout saved in the project: {saved[0]}")
        shot_at(gui, element, "thesis layout")
    with journey.step("restart the program and open the project"):
        gui.stop()
        gui.start()
        open_project(gui, REPORT_PROJECT)
    with journey.step("after the restart: the order, title, section and language are kept"):
        nav(gui, "nav.reports")
        element, _ = find_text(gui, f"1. {DESCRIPTIVE_UCLA}", exact=True)
        find_text(gui, f"2. {batch}", exact=True)
        field = gui.find(T("reports.study_title"), control_type="Edit")
        journey.facts["title_after_restart"] = gui.value(field)
        expect(gui.value(field) == REPORT_TITLE, f"the study title: {gui.value(field)!r}")
        find_text(gui, T("reports.layout.thesis.hint"), exact=True)       # its layout too
        box = section_box(gui, "lv")
        journey.facts["section_after_restart"] = {"text": element_text(gui, box),
                                                  "ticked": toggle_state(box)}
        expect(toggle_state(box) == 0 and T("reports.section_off") in element_text(gui, box),
               f"the section after the restart: {journey.facts['section_after_restart']}")
        language, _ = wait_any(gui, {code: re.compile(section_pattern(code, "descriptives"))
                                     for code in ("lv", "en")}, timeout=30)
        journey.facts["report_language_after_restart"] = language
        expect(language == "lv", "the report language came back as English")
        shot_at(gui, element, "report composition after the restart")
    with journey.step("after the restart: the note and the reviewed check are back"):
        press_in_row(gui, f"2. {batch}", T("reports.open_result"))
        gui.wait_text(batch, timeout=30)
        result_view(gui, "checks")
        reviewed = toggle_state(gui.find(checks["reviewed"], control_type="CheckBox"))
        still_open = toggle_state(gui.find(checks["open"], control_type="CheckBox"))
        open_interpretation(gui)
        note = gui.value(gui.find(T("results.notes"), control_type="Edit"))
        journey.facts["after_restart"] = {"reviewed": reviewed, "open": still_open, "note": note}
        expect((reviewed, still_open) == (1, 0),
               f"assumption checks after the restart (toggle states): {reviewed}, {still_open}")
        expect(note == REPORT_NOTE, f"the note after the restart: {note!r}")
    with journey.step("the Word report"):
        nav(gui, "nav.reports")
    path = work / "report_composition.docx"
    save_via_dialog(gui, journey, T("reports.export_docx"), path, kind="docx",
                    contains=(REPORT_TITLE, checks["reviewed_lv"], checks["open_lv"],
                              REPORT_NOTE))
    with journey.step("the Word report: the chosen order, nothing left out shown"):
        order = report_order(path, "lv")
        journey.facts["word_report_order"] = order
        expect(order.get("data_and_sample") == TITLES_LV and order.get("appendix") == TITLES_LV,
               f"results in the Word report: {order}")
        from docx import Document

        document = Document(str(path))
        text = "\n".join(p.text for p in document.paragraphs)
        expect(DESCRIPTIVE_UCLA not in text and batch not in text and "1. tabula" in text,
               "the Latvian report names a result in English, or a table not as Latvian does")
        headings = [p.text for p in document.paragraphs if p.style.name.startswith("Heading")]
        journey.facts["word_report_headings"] = headings
        left_out = rr.text("lv", LEFT_OUT)
        expect(not any(left_out in heading for heading in headings) and left_out not in text,
               f"the left-out section {left_out!r} is in the report")
        pages = word_layout(document)
        journey.facts["word_report_layout"] = pages
        expect(pages["margins"] == [getattr(THESIS, side) for side in SIDES]
               and pages["spacing"] == THESIS.spacing
               and pages["below"] == [f"{n}. attēls. {title}" for n, title in
                                      enumerate(TITLES_LV, start=1)],
               f"the layout of the Word report: {pages}")
        expect(all(pictures_in_colour(document)), "a figure of the first report has no colour")
        letters = letters_of_pictures(document)
        journey.facts["letters"] = letters
        expect(letters == [10.0] * len(TITLES_LV), f"the letters of the figures: {letters}")
    with journey.step("the requirements of a programme fill in the settings"):
        import requirement_profiles as rp

        programme = rp.find(PROGRAMME)
        gui.choose(T("reports.programme"), programme.name("en"), options=programme_choices(),
                   current=T("reports.programme.none"))
        element, _ = find_text(gui, T("reports.programme.hint", date=programme.read_on),
                               exact=True, first="up")
        (saved,) = project_query(gui, REPORT_PROJECT, "SELECT detail FROM events WHERE kind = "
                                                      "'report_settings' ORDER BY id DESC LIMIT 1")
        saved = json.loads(saved[0])
        journey.facts["saved_programme"] = saved
        guide = programme.settings()["layout"]
        expect(saved.get("programme") == {"id": PROGRAMME, "read_on": programme.read_on}
               and saved.get("grey") is True and saved.get("layout") == guide.to_dict(),
               f"the programme's settings saved in the project: {saved}")
        shot_at(gui, element, "requirements of a programme")
    path = work / "report_programme.docx"
    save_via_dialog(gui, journey, T("reports.export_docx"), path, kind="docx",
                    contains=(REPORT_TITLE, REPORT_NOTE))
    with journey.step("the Word report as the guide has it"):
        document = Document(str(path))
        pages, colours = word_layout(document), pictures_in_colour(document)
        journey.facts["word_report_programme"] = {**pages, "colours": colours}
        expect(pages["margins"] == [getattr(guide, side) for side in SIDES]
               and pages["spacing"] == guide.spacing and len(pages["below"]) == len(TITLES_LV)
               and all(line.startswith(f"{n}. attēls. ")
                       for n, line in enumerate(pages["below"], start=1)),
               f"the pages of the programme's Word report: {pages}")
        expect(colours and not any(colours), f"figures in colour: {colours}")
        letters = letters_of_pictures(document)
        expect(letters == [10.0] * len(TITLES_LV), f"the letters of the figures: {letters}")
    # A second project, created in the hub (Home), with a result of its own.
    create_project(gui, journey, SECOND_REPORT_PROJECT)
    open_data(gui, journey, csv_path)
    accept_levels(gui, journey)
    with journey.step("the second project shows none of these entries"):
        nav(gui, "nav.analyze")
        gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
        click_chip(gui, T("goal.describe"))
        gui.choose(T("role.variable"), option_label("UCLA", "scale"), options=stage36_options())
        gui.click(regex=run_button(), control_type="Button")
        gui.wait_text(DESCRIPTIVE_UCLA, timeout=120)
        from interpretation_wizard import METHOD_PROFILES

        result_view(gui, "checks")
        described = confirmation_states(gui, METHOD_PROFILES["descriptive"].assumptions)
        open_interpretation(gui)
        note = gui.value(gui.find(T("results.notes"), control_type="Edit"))
        gui.click(T("results.add_report"), control_type="Button")
        gui.find(T("results.in_report"), control_type="Button", timeout=20)
        nav(gui, "nav.reports")
        find_text(gui, f"1. {DESCRIPTIVE_UCLA}", exact=True)
        others = [text for _, text in screen_texts(gui)
                  if text == f"2. {DESCRIPTIVE_UCLA}" or text.startswith(f"2. {batch}")]
        title = gui.value(gui.find(T("reports.study_title"), control_type="Edit"))
        box = section_box(gui, "en")
        second = {"checks_reviewed": described, "note": note, "title": title,
                  "limitations": {"text": element_text(gui, box), "ticked": toggle_state(box)},
                  "other_entries": others}
        journey.facts["second_project"] = second
        expect(all(state == 0 for state in described.values()) and note == "" and title == ""
               and not others, f"the second project shows entries of the first: {second}")
        expect(toggle_state(box) == 1 and T("reports.section_off") not in
               element_text(gui, box), "a section is left out in the second project")
        shot_at(gui, box, "second project report settings")


# ------------------------------------- Stage 37.0b: the hypothesis workflow
STAGE37_PROJECT = "Fictional Stage 37 hypothesis study"
STAGE37_QUESTION = "Is loneliness related to how students cope with stress?"
STAGE37_H1 = "Loneliness is negatively associated with the coping scales"
STAGE37_REASON = "Fictional: the p-values are two-sided; each sign is compared with H1."


def stage37_kinds() -> list[str]:
    """The kinds of research question, as the plan's kind buttons show them."""
    from research_workflow import QUESTION_TYPES

    return [T(f"goal.{kind}") for kind in QUESTION_TYPES]


def stage37_directions() -> list[str]:
    return [T(f"plan.direction.{d}") for d in ("two-sided", "greater", "less")]


def stage37_priorities() -> list[str]:
    return [T(f"plan.priority.{p}") for p in ("primary", "secondary", "exploratory")]


def stage37_check_text() -> str:
    """The check a one-sided H1 gets with a Spearman batch (two-sided p)."""
    from workspace_text import T as TABLE

    return TABLE["check.dir_twosided"][0].format(h=1, direction=T("plan.direction.less"),
                                                 method="Spearman’s ρ")


def stage37_report_fragments() -> tuple[str, ...]:
    """The hypothesis rows the Word report must hold (research_report)."""
    import research_report as rr

    text = rr.TEXT["en"]
    tested = text["tested_by"].split("{calculation}")[0].format(
        number=1, task=T("task.title_relate", x="UCLA", count=8))
    return (f"H1 (primary): {STAGE37_H1}",
            text["hyp_direction"].format(number=1, direction=T("plan.direction.less"),
                                         alpha="0.05", version=1),
            tested + "Spearman’s ρ; 8 tests; correction: Holm (familywise error)",
            "Acknowledged (" + text["about.H-DIR-TWOSIDED"] + ")",
            "Reason: " + STAGE37_REASON, text["evidence"], *text["evidence_columns"])


def protocol_rows(gui: Gui, title: str) -> list[tuple]:
    """(id, kind, reason) of every protocol record, in the order written
    (the project's database, read-only)."""
    return [tuple(row) for row in project_query(
        gui, title, "SELECT id, kind, reason FROM protocol_records ORDER BY rowid")]


def to_top(gui: Gui, key: str) -> None:
    """Back to the top of a page: the mouse wheel over an inner list scrolls
    that list, not the page, so the page is left and opened again."""
    nav(gui, "nav.data" if key != "nav.data" else "nav.results")
    nav(gui, key)


def journey_stage37_hypothesis(gui: Gui, work: Path, journey: Journey) -> None:
    """Stage 37.0b (design AC-16) on the packaged program: a typed research
    question, H1 (primary, a direction) and a saved plan version; the
    analysis created for H1 and run on the synthetic UCLA/SACS table; the
    check that appears acknowledged with a reason; Results says "Tests H1";
    the Word report, saved through the Save dialog, holds the hypothesis
    rows; after a restart the plan, the records, the result's snapshot and
    the report rows come back; a priority changed after results without a
    reason is explained and nothing is saved. The project's database is
    read read-only at each step: the protocol records stay and their count
    never decreases. UI Automation reports every button as enabled
    (docs/STAGE368_A11Y_AND_LOCALE.md §1): the database, not a button state,
    is the evidence. tests/test_stage37_journey.py walks the same flow."""
    from stage36_fixtures import SCALES, generator

    title = STAGE37_PROJECT
    task_title = T("task.title_relate", x="UCLA", count=8)
    csv = generator().create_csv(work)
    counts: list[int] = []

    def record_count() -> int:
        count = len(protocol_rows(gui, title))
        counts.append(count)
        expect(counts == sorted(counts), f"the protocol records decreased: {counts}")
        return count

    create_project(gui, journey, title)
    with journey.step("Q1: the research question and its kind"):
        gui.wait_text(T("plan.q.from_project"), timeout=20)    # Q1 is there by itself
        gui.type_into(T("plan.q.text", n=1), STAGE37_QUESTION)
        # The kinds are buttons since SAI Phase 1 (AC-10): one click picks one.
        gui.wait_text(T("plan.q.type"), timeout=10)
        gui.click(T("goal.relate"), control_type=("Button", "Text"))
        gui.wait_text(T("next.add_hypothesis", q=1), timeout=20)
    with journey.step("H1: primary, less (one-sided)"):
        gui.click(T("next.add_hypothesis_button", q=1), control_type="Button")
        gui.type_into(T("plan.h.text"), STAGE37_H1)
        gui.choose(T("plan.h.direction"), T("plan.direction.less"),
                   options=stage37_directions())
    with journey.step("Save plan version"):
        gui.click(T("plan.save"), control_type="Button")
        gui.wait_text(T("plan.saved", version=1), timeout=20)
        (plan,) = project_query(gui, title, "SELECT plan FROM plan_versions")[0]
        saved = json.loads(plan)
        journey.facts["plan_version_1"] = saved
        hypothesis = saved["hypotheses"][0]
        expect(saved.get("plan_format") == 2 and saved["questions"][0]["type"] == "relate"
               and saved["questions"][0]["text"] == STAGE37_QUESTION,
               f"the typed question was not saved: {saved.get('questions')}")
        expect((hypothesis["text"], hypothesis["direction"], hypothesis["priority"])
               == (STAGE37_H1, "less", "primary"), f"H1 as saved: {hypothesis}")
        record_count()
    open_data(gui, journey, csv)
    accept_levels(gui, journey)
    with journey.step("Create the analysis for H1"):
        to_top(gui, "nav.project")
        gui.wait_text(T("next.create_analysis", h=1), timeout=20, scroll=False)
        gui.click(T("next.create_analysis_button", h=1), control_type="Button")
        gui.find(T("role.x"), timeout=20)          # Analyze opens at the variables
        expect(record_count() == 1, "the link of the task to H1 was not recorded")
    with journey.step("UCLA with the eight scales, Spearman, Run"):
        gui.choose(T("role.x"), option_label("UCLA", "scale"), options=stage36_options())
        pick_all_quantitative(gui, 9)
        gui.check(option_label("Age", "scale"), False)
        gui.click(T("rec.use_instead"), control_type="Button", index=0)   # Spearman
        gui.click(regex="^" + re.escape(T("rec.run", method="")) + "Spearman",
                  control_type="Button")
        gui.wait_text(task_title, timeout=180)
        runs = project_query(gui, title, "SELECT provenance FROM runs")
        expect(len(runs) == 1, f"results in the project: {len(runs)}")
        snapshot = json.loads(runs[0][0]).get("hypothesis") or {}
        journey.facts["snapshot"] = snapshot
        expect(snapshot.get("id") == hypothesis["id"] and snapshot.get("plan_version") == 1
               and snapshot.get("direction") == "less",
               f"the result does not keep H1 as planned: {snapshot}")
    with journey.step("a check appears: H1 is one-sided, the p-values two-sided"):
        to_top(gui, "nav.project")
        gui.wait_text(T("next.decide", h=1), timeout=20, scroll=False)
        gui.click(T("next.show_checks", h=1), control_type="Button")
        element, _ = find_text(gui, stage37_check_text(), timeout=30)
        shot_at(gui, element, "the check of H1")
    with journey.step("acknowledge it, with a reason"):
        before = record_count()
        gui.click(T("hyp.acknowledge"), control_type="Button")
        gui.type_into(T("hyp.reason"), STAGE37_REASON)
        gui.click(T("hyp.save_record"), control_type="Button")
        gui.wait_text(T("hyp.recorded"), timeout=20)
        rows = protocol_rows(gui, title)
        journey.facts["records"] = [(kind, reason) for _, kind, reason in rows]
        expect(record_count() == before + 1 and rows[-1][1:] == ("acknowledgement",
                                                                 STAGE37_REASON),
               f"the acknowledgement was not recorded with its reason: {rows}")
    with journey.step("Results shows Tests H1"):
        nav(gui, "nav.results")
        element, _ = find_text(gui, T("results.tests", h=1, text=STAGE37_H1), timeout=30)
        shot_at(gui, element, "Tests H1")
        gui.click(T("results.add_report"), control_type="Button")
        gui.find(T("results.in_report"), control_type="Button", timeout=20)
    with journey.step("the Word report"):
        nav(gui, "nav.reports")
    first = work / "stage37_hypothesis.docx"
    save_via_dialog(gui, journey, T("reports.export_docx"), first, kind="docx",
                    contains=stage37_report_fragments())
    with journey.step("the Word report: one row of H1 in its table"):
        import research_report as rr

        table = next((t for t in docx_tables(first)
                      if t and tuple(t[0]) == tuple(rr.TEXT["en"]["evidence_columns"])), None)
        journey.facts["evidence_table"] = table
        expect(table is not None and len(table) == 2 and table[1][0] == "H1 (primary)"
               and table[1][1].startswith("Spearman ρ: UCLA with 8 variables (current)"),
               f"the table Hypotheses and evidence: {table}")
    with journey.step("restart the program and open the project"):
        before_restart = [row[0] for row in protocol_rows(gui, title)]
        gui.stop()
        gui.start()
        open_project(gui, title)
    with journey.step("after the restart: the plan and the records are back"):
        from workspace_hypotheses import alpha_text

        line = " · ".join(("H1", T("plan.priority.primary"), T("plan.direction.less"),
                           f"α = {alpha_text(0.05)}"))
        find_text(gui, line, timeout=30)
        gui.click(T("hyp.show"), control_type="Button")
        element, _ = find_text(gui, T("hyp.check.acknowledged", reason=STAGE37_REASON),
                               timeout=30)
        shot_at(gui, element, "the acknowledgement after the restart")
        after = [row[0] for row in protocol_rows(gui, title)]
        expect(after[:len(before_restart)] == before_restart and record_count() >= len(
            before_restart), f"records before the restart {before_restart}, after {after}")
    with journey.step("after the restart: the result still tests H1"):
        nav(gui, "nav.results")
        find_text(gui, T("results.tests", h=1, text=STAGE37_H1), timeout=30)
    with journey.step("after the restart: the report rows"):
        nav(gui, "nav.reports")
    second = work / "stage37_hypothesis_after_restart.docx"
    save_via_dialog(gui, journey, T("reports.export_docx"), second, kind="docx",
                    contains=stage37_report_fragments())
    with journey.step("a priority changed after results without a reason: nothing saved"):
        to_top(gui, "nav.project")
        gui.choose(T("plan.h.priority"), T("plan.priority.secondary"),
                   options=stage37_priorities())
        gui.click(T("plan.save"), control_type="Button")
        element, _ = find_text(gui, T("plan.reason_needed", h=1), timeout=30)
        shot_at(gui, element, "the reason is asked for")
        versions = project_query(gui, title, "SELECT COUNT(*) FROM plan_versions")[0][0]
        journey.facts["plan_versions_after_refusal"] = versions
        expect(versions == 1, f"a plan version was saved without the reason: {versions}")
    with journey.step("the project database, read-only: the records are kept"):
        rows = protocol_rows(gui, title)
        journey.facts["record_counts"] = counts + [len(rows)]
        expect([kind for _, kind, _ in rows] == ["link", "acknowledgement"],
               f"protocol records at the end: {rows}")
        expect(counts == sorted(counts) and len(rows) >= max(counts),
               f"the record count decreased: {counts + [len(rows)]}")
        roles = [json.loads(r[0]) for r in project_query(gui, title, "SELECT roles FROM runs")]
        expect(len(roles) == 1 and sorted(roles[0].get("ys") or ()) == sorted(SCALES),
               f"the result's variables: {roles}")


# ======================================================== Stage 37 (#67): export
EXPORT_PROJECT = "Fictional export study"
EXPORT_FILES = (("xlsx", "export_master.xlsx"), ("sav", "export_master.sav"),
                ("csv", "export_master.csv"))
MASTER_GENERATOR = ROOT / "tests" / "fixtures" / "stage37" / "generate_master_fixture.py"


def master_fixture(folder: Path) -> Path:
    """The synthetic 180-case master fixture (stdlib generator) in ``folder``."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("stage37_master_fixture", MASTER_GENERATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    csv_path, _ = module.generate(Path(folder))
    return Path(csv_path)


def master_source(csv_path: Path) -> dict:
    """The fixture as the driver reads it itself (the csv module, no pandas
    and nothing of the program): its header and the text of every cell."""
    import csv

    with open(csv_path, encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))
    return {"header": rows[0], "rows": rows[1:]}


def export_options() -> list[str]:
    """The entries of the Data page's format dropdown, in order."""
    from workspace_export import FORMATS

    return [T(f"export.format.{key}") for key in FORMATS["data"]]


def _same_cell(text: str, value) -> bool:
    """A cell of the source CSV against the value an independent reader gave."""
    import math

    if text == "":
        return value is None or value == "" or (isinstance(value, float) and math.isnan(value))
    try:
        number = float(text)
    except ValueError:
        return str(value) == text
    if isinstance(value, str) or value is None:
        return False
    return float(value) == number


def check_export(path: Path, kind: str, source: dict) -> dict:
    """The exported file opened with a reader the program does not use for
    writing it, every cell compared with the source CSV: openpyxl (.xlsx),
    pyreadstat (.sav), pandas.read_csv (.csv, with the codebook beside it)."""
    expect(path.is_file() and path.stat().st_size > 0, f"{path.name} was not written")
    header, rows = source["header"], source["rows"]
    facts = {"file": path.name, "bytes": path.stat().st_size, "rows": len(rows)}
    if kind == "xlsx":
        from openpyxl import load_workbook

        expect(path.read_bytes()[:4] == b"PK\x03\x04", f"{path.name} is not a workbook")
        with zipfile.ZipFile(path) as archive:
            xml = "".join(archive.read(n).decode("utf-8") for n in archive.namelist()
                          if n.startswith("xl/worksheets/"))
        expect("<f>" not in xml and "<f " not in xml, f"{path.name} holds a formula")
        book = load_workbook(path, read_only=True)
        try:
            facts["sheets"] = book.sheetnames
            expect(book.sheetnames[:2] == ["Data", "Codebook"], f"sheets: {book.sheetnames}")
            data = list(book["Data"].iter_rows(values_only=True))
            codebook = list(book["Codebook"].iter_rows(values_only=True))
        finally:
            book.close()
        expect(list(data[0]) == header, "the Data header is not the fixture's")
        expect(len(data) - 1 == len(rows), f"{len(data) - 1} data rows instead of {len(rows)}")
        for number, (row, back) in enumerate(zip(rows, data[1:]), start=2):
            back = list(back) + [None] * (len(header) - len(back))
            for name, text, value in zip(header, row, back):
                expect(_same_cell(text, value), f"row {number}, {name}: {text!r} -> {value!r}")
        names = [r[0] for r in codebook[1:len(header) + 1]]
        expect(names == header, "the Codebook does not list every variable")
        facts["cells"] = len(rows) * len(header)
    elif kind == "sav":
        import pyreadstat

        expect(path.read_bytes()[:4] == b"$FL2", f"{path.name} is not an SPSS file")
        frame, meta = pyreadstat.read_sav(str(path), user_missing=True)
        expect(list(frame.columns) == header, "the .sav variables are not the fixture's")
        expect(len(frame) == len(rows), f"{len(frame)} rows instead of {len(rows)}")
        for number, row in enumerate(rows):
            for name, text in zip(header, row):
                expect(_same_cell(text, frame[name].iloc[number]),
                       f"row {number + 2}, {name}: {text!r} -> {frame[name].iloc[number]!r}")
        facts.update(encoding=meta.file_encoding, cells=len(rows) * len(header),
                     measures=sorted(set(meta.variable_measure.values())))
    elif kind == "csv":
        import json

        import pandas as pd

        import csv_safety

        expect(path.read_bytes()[:3] == b"\xef\xbb\xbf", f"{path.name} has no UTF-8 mark")
        frame = pd.read_csv(path, encoding="utf-8-sig", dtype={"participant_code": str},
                            keep_default_na=False, na_values=[""])
        expect(list(frame.columns) == header, "the CSV header is not the fixture's")
        expect(len(frame) == len(rows), f"{len(frame)} rows instead of {len(rows)}")
        for number, row in enumerate(rows):
            for name, text in zip(header, row):
                expect(_same_cell(text, frame[name].iloc[number]),
                       f"row {number + 2}, {name}: {text!r} -> {frame[name].iloc[number]!r}")
        book = json.loads(csv_safety.codebook_path(path).read_text(encoding="utf-8"))
        expect(book["data_file"]["sha256"] == csv_safety.sha256_file(path),
               "the codebook does not vouch for the CSV")
        facts.update(codebook=csv_safety.codebook_path(path).name,
                     cells=len(rows) * len(header))
    return facts


def remembered_export(preferences: Path) -> str | None:
    """The Data page's export format the program remembered: key ``export``
    of the settings file (Stage 37 integration; ``preferences.json`` before)."""
    try:
        data = read_json(preferences)
        return data["export"]["formats"]["data"]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def journey_export_data(gui: Gui, work: Path, journey: Journey) -> None:
    """Stage 37 (#67): the synthetic 180-case master fixture opened in a
    project, then exported from the Data page's one Export card as .xlsx,
    .sav and .csv, each through the native Save dialog. Every file is opened
    here with an independent reader and compared cell by cell with the
    fixture as the driver reads it itself. The last format chosen is
    remembered in the settings file (settings.json of the data folder).
    tests/test_stage37_export_journey.py
    walks the same flow in the harness."""
    csv_path = master_fixture(work / "stage37-master")
    source = master_source(csv_path)
    create_project(gui, journey, EXPORT_PROJECT)
    open_data(gui, journey, csv_path)
    with journey.step("the Export card offers a copy of the data first"):
        nav(gui, "nav.data")
        # SAI Phase 3 (D14): Export is a view of the Data page, one click
        # away (it was below the 98-row dictionary, the scales, the groups,
        # the preview and the preparation).
        data_view(gui, "export")
        gui.wait_text(T("export.title.data"))
        gui.find(T("export.save.xlsx"), control_type=("Button", "Text"))
    options = export_options()
    for kind, name in EXPORT_FILES:
        target = work / name
        with journey.step(f"export .{kind} in the Windows Save dialog"):
            if kind != "xlsx":
                gui.choose(T("export.format"), T(f"export.format.{kind}"), options=options)
            if kind == "sav":
                gui.wait_text(T("export.sav.limits")[:60])
            gui.click(T(f"export.save.{kind}"), control_type=("Button", "Text"))
            gui.file_dialog(target, save=True)
            gui.wait_text(target.name, timeout=90)
            gui.wait_text(T("export.saved", path="", rows="", columns="",
                            signature="").split(":")[0], timeout=30)
        with journey.step(f"the .{kind} file read with an independent reader"):
            journey.facts[name] = check_export(target, kind, source)
    with journey.step("the last format is remembered"):
        remembered = remembered_export(settings_file(gui))
        journey.facts["remembered_format"] = remembered
        expect(remembered == "csv", f"the remembered format is {remembered!r}, not csv")


# ====================================== Stage 37.3: the research library (#69)
# tests/test_stage37_library_journey.py walks the same flow in the harness.
LIBRARY_PROJECT = "Fictional library study"
LIBRARY_QUERY = "avoidant coping mediator"
LIBRARY_PAGE = 2                     # the page of the synthetic review that holds it
# "page 2 · Coping as a mediator · D3F9A1B2C-p2.1": where the passage is, its cite ID.
LIBRARY_WHERE = re.compile(r"^page 2 · Coping as a mediator · (D[0-9A-F]{8,}-p2\.1)$")


def library_document(work: Path) -> Path:
    """The synthetic three-page PDF review the journey adds (text layer;
    the passage it searches for is on page 2)."""
    import library_fixtures as fx

    return fx.write(fx.EN_REVIEW, work / "library", "pdf")


def library_texts() -> dict[str, str]:
    """The English texts the journey waits for, in the order it meets them."""
    import library_fixtures as fx
    from workspace_text import count_text

    title, passages = fx.EN_REVIEW.title, count_text("en", 5, "passages")
    return {
        "open": T("library.open_library"), "title": T("library.title"),
        "local": T("library.local"), "add": T("library.add"),
        "added": T("library.added_message", title=title, passages=passages),
        "query": T("library.query"), "search": T("library.search"),
        "count": T("library.count", shown=1, total=1),
        "open_page": T("library.open_page", page=LIBRARY_PAGE),
        "viewer": T("library.viewer_title", title=title, page=LIBRARY_PAGE, pages=3),
        "close": T("common.close"), "remove": T("library.remove"),
        "removed": T("library.removed", title=title, passages=passages),
        "nothing": T("library.no_results", query=LIBRARY_QUERY),
    }


def library_counts(gui: Gui, title: str) -> dict:
    """The project's library on disk, read here: documents, passages, rows of
    the search index (FTS5's docsize table) and stored files."""
    import sqlite3

    folder = project_database(gui, title).parent / "library"
    database = folder / "library.sqlite3"
    if not database.is_file():
        return {"exists": False}
    with contextlib.closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro",
                                            uri=True)) as con:
        counts = {"exists": True,
                  "documents": con.execute("SELECT COUNT(*) FROM documents").fetchone()[0],
                  "passages": con.execute("SELECT COUNT(*) FROM chunks").fetchone()[0],
                  "backend": dict(con.execute("SELECT key, value FROM meta")).get("backend")}
        try:
            counts["index_rows"] = con.execute(
                "SELECT COUNT(*) FROM chunk_index_docsize").fetchone()[0]
        except sqlite3.Error:
            counts["index_rows"] = con.execute(
                "SELECT COUNT(DISTINCT chunk_id) FROM postings").fetchone()[0]
    sources = folder / "sources"
    counts["stored_files"] = len([p for p in sources.iterdir() if p.is_file()]
                                 if sources.is_dir() else [])
    return counts


def journey_research_library(gui: Gui, work: Path, journey: Journey) -> None:
    """Stage 37.3 (#69): the project's research library, offline. Create a
    project; open its library from the Project page; add a synthetic PDF in
    the Windows Open dialog (indexed on this computer); search it; open the
    cited passage in the program's page viewer at its page; remove the
    document with one action; the same search finds nothing, and the index
    holds no row of it. Nothing goes to an AI provider (no key is used).
    Disabled states are never asserted (UI Automation reports every button
    as enabled)."""
    texts = library_texts()
    pdf = library_document(work)
    create_project(gui, journey, LIBRARY_PROJECT)
    before = ai_traffic(gui, LIBRARY_PROJECT)
    with journey.step("open the research library from the project page"):
        gui.click(texts["open"], control_type=("Button", "Text"), timeout=30)
        gui.wait_text(texts["local"], timeout=20)
        element, _ = find_text(gui, texts["title"], exact=True, first="up")
        shot_at(gui, element, "the research library, local only")
    with journey.step(f"add {pdf.name} in the Windows Open dialog"):
        gui.click(texts["add"], control_type=("Button", "Text"))
        gui.file_dialog(pdf, save=False)
        element, _ = find_text(gui, texts["added"], timeout=120, first="up")
        shot_at(gui, element, "the document is indexed")
        added = library_counts(gui, LIBRARY_PROJECT)
        journey.facts["after_adding"] = added
        expect(added.get("documents") == 1 and added.get("passages") == 5
               and added.get("index_rows") == 5 and added.get("stored_files") == 1,
               f"the library on disk after adding: {added}")
    with journey.step(f"search “{LIBRARY_QUERY}” offline"):
        gui.type_into(texts["query"], LIBRARY_QUERY)
        gui.click(texts["search"], control_type="Button")
        find_text(gui, texts["count"], timeout=30)
        element, where = find_text(gui, regex=LIBRARY_WHERE.pattern, timeout=30)
        journey.facts["citation"] = LIBRARY_WHERE.match(where).group(1)
        shot_at(gui, element, "the passage with its page, section and cite ID")
    with journey.step("open the citation at its page in the program's page viewer"):
        gui.click(texts["open_page"], control_type=("Button", "Text"))
        element, _ = find_text(gui, texts["viewer"], exact=True, timeout=30)
        shot_at(gui, element, "the cited page")
        gui.click(texts["close"], control_type="Button")
        time.sleep(1.0)
        expect(not gui.has_text(texts["viewer"]), "the page viewer did not close")
    with journey.step("remove the document with one action"):
        gui.click(texts["remove"], control_type=("Button", "Text"))
        element, _ = find_text(gui, texts["removed"], timeout=30, first="up")
        shot_at(gui, element, "the document is removed")
        removed = library_counts(gui, LIBRARY_PROJECT)
        journey.facts["after_removing"] = removed
        expect(removed.get("documents") == 0 and removed.get("passages") == 0
               and removed.get("index_rows") == 0 and removed.get("stored_files") == 0,
               f"the library on disk after removing: {removed}")
    with journey.step("the same search no longer finds it"):
        gui.click(texts["search"], control_type="Button")
        element, _ = find_text(gui, texts["nothing"], timeout=30)
        shot_at(gui, element, "nothing found after removing")
    with journey.step("nothing was sent to an AI provider"):
        after = ai_traffic(gui, LIBRARY_PROJECT)
        journey.facts["ai_traffic"] = {"before": before, "after": after}
        expect(after == before, f"AI traffic recorded: before {before}, after {after}")


# ------------------------------------------- Stage 37 (#68): start and settings
# What the classic interface shows (its own texts, interface_layout).
CLASSIC_BANNER = "YOUR RESEARCH WORKSPACE"
CLASSIC_OPEN_WORKSPACE = "Open the research workspace"
# An earlier version's preferences file with Russian chosen (the upgrade).
UPGRADE_PREFERENCES = {"language": "ru", "recent_files": [], "appearance": "windows"}
START_OPTIONS = ["Research workspace", "Classic interface"]
LANGUAGE_OPTIONS = ["English", "Latviešu", "Русский"]


def settings_file(gui: Gui) -> Path:
    """The settings file of this run's data folder (``user_settings``)."""
    return data_folder(gui) / "settings.json"


def stored_settings(gui: Gui) -> dict:
    """The settings file as the program wrote it (empty if there is none)."""
    with contextlib.suppress(OSError, ValueError):
        value = read_json(settings_file(gui))
        if isinstance(value, dict):
            return value
    return {}


def wait_setting(gui: Gui, key: str, expected, timeout: float = 15):
    """Wait until the program has saved ``key`` (a write follows the click)."""
    deadline = time.monotonic() + timeout
    while True:
        value = stored_settings(gui).get(key)
        if value == expected or time.monotonic() > deadline:
            return value
        time.sleep(0.5)


def legacy_preferences() -> Path:
    """Where versions before Stage 37 kept the language (only read since)."""
    import app_preferences

    return app_preferences.preferences_path()


def restore_settings(gui: Gui, **values) -> None:
    """Put the given settings back in the file while the program is stopped
    (a journey that failed half-way leaves the next ones a known start)."""
    from user_settings import UserSettings

    UserSettings.load(settings_file(gui), migrate=False).update(**values)


def nav_in(gui: Gui, language: str, key: str) -> None:
    """``nav`` in another interface language."""
    gui.click(regex="^" + re.escape(text_in(language, key)) + r"(\n\d+)?$",
              control_type=("Button", "Text"))


def segment(label: str) -> str:
    """A segmented button by its label: UI Automation may add its tooltip
    ("LV. Latviešu" or "LV\nLatviešu"), as for a chip."""
    return "^" + re.escape(label) + CHIP_END


def quick_languages(gui: Gui) -> dict[str, bool]:
    """Which language buttons the top bar shows (named by their code)."""
    return {code: bool(gui.query(regex=segment(code.upper()), control_type="Button"))
            for code in ("en", "lv", "ru")}


def text_height(gui: Gui, name: str) -> int:
    """The height on screen of the text ``name`` (the page heading)."""
    element = gui.find(name, control_type=("Text", "Group", "Custom"), scroll=False,
                       visible=False)
    return element.element_info.rectangle.height()


def journey_startup_workspace(gui: Gui, work: Path, journey: Journey) -> None:
    """Stage 37 (#68) on the packaged program: started as a researcher starts
    it (no SRA_UI), the program opens the research workspace, not the
    classic interface and not "Open the preview". The classic interface is
    one click away (the sidebar) and the classic Home leads back. Chosen in
    Settings as the start interface, the classic interface opens at the next
    start, and at the one after (SAI Phase 6, D27: both are timed); the
    choice is in the settings file. The workspace is chosen again
    at the end. tests/test_stage37_shell_journeys.py walks the same flow."""
    previous = gui.start_ui
    gui.start_ui = None
    try:
        with journey.step("a normal start opens the research workspace"):
            gui.stop()
            gui.start()                          # ready: Home's "Create project"
            expect(not gui.has_text(CLASSIC_BANNER), "the classic interface opened first")
            stored = stored_settings(gui)
            journey.facts["start_interface_stored"] = stored.get("start_interface")
            journey.facts["settings_file"] = str(settings_file(gui))
            expect(stored.get("start_interface") in (None, "workspace"),
                   f"start interface stored: {stored.get('start_interface')!r}")
            gui.find(T("nav.classic"), control_type=("Button", "Text"), scroll=False)
            gui.shot("the research workspace at start")
        with journey.step("the classic interface is one click away"):
            # The first open imports and builds the classic interface beside
            # the workspace (SAI Phase 6, D20): the work a start used to do,
            # for which a start is given 300 s.
            clicked = time.monotonic()
            gui.click(T("nav.classic"), control_type=("Button", "Text"))
            gui.wait_text(CLASSIC_BANNER, timeout=120, scroll=False)
            journey.facts["classic_first_open_seconds"] = round(time.monotonic() - clicked, 1)
            gui.find(CLASSIC_OPEN_WORKSPACE, control_type="Button", scroll=False)
            gui.shot("classic interface")
        with journey.step("and the classic Home leads back to the workspace"):
            gui.click(CLASSIC_OPEN_WORKSPACE, control_type="Button")
            gui.find(T("project.create"), timeout=30, scroll=False, visible=False)
        with journey.step("Settings: the classic interface as the start interface"):
            nav(gui, "nav.settings")
            click_chip(gui, T("settings.section.start"))      # the hub's index
            # The field shows the stored choice (checked above): the menu
            # opens on it, one Down reaches the classic interface.
            gui.choose(T("settings.start_interface"), T("settings.start.classic"),
                       options=START_OPTIONS, current=T("settings.start.workspace"))
            saved = wait_setting(gui, "start_interface", "classic")
            journey.facts["start_interface_chosen"] = saved
            expect(saved == "classic", f"start interface saved: {saved!r}")
        with journey.step("the next start opens the classic interface"):
            gui.stop()
            started = time.monotonic()
            gui.start(ready=CLASSIC_OPEN_WORKSPACE)
            journey.facts["classic_start_seconds"] = [round(time.monotonic() - started, 1)]
            expect(gui.has_text(CLASSIC_BANNER), "the classic Home is not shown")
            gui.shot("classic interface at start")
        with journey.step("and again: a second classic start in the same job"):
            # SAI Phase 6 (D20, D27): the job's one classic start was slower
            # after D20 (3.756 s instead of 2.479 s in startup.log). A second
            # start shows whether the first was slow because it was the first
            # of the job to read the classic interface's modules.
            gui.stop()
            started = time.monotonic()
            gui.start(ready=CLASSIC_OPEN_WORKSPACE)
            journey.facts["classic_start_seconds"].append(
                round(time.monotonic() - started, 1))
            expect(gui.has_text(CLASSIC_BANNER), "the classic Home is not shown")
        with journey.step("the research workspace as the start interface again"):
            gui.click(CLASSIC_OPEN_WORKSPACE, control_type="Button")
            gui.find(T("project.create"), timeout=30, scroll=False, visible=False)
            nav(gui, "nav.settings")
            click_chip(gui, T("settings.section.start"))
            gui.choose(T("settings.start_interface"), T("settings.start.workspace"),
                       options=START_OPTIONS, current=T("settings.start.classic"))
            saved = wait_setting(gui, "start_interface", "workspace")
            expect(saved == "workspace", f"start interface saved: {saved!r}")
            gui.stop()
            gui.start()
            expect(not gui.has_text(CLASSIC_BANNER), "the classic interface opened")
    finally:
        gui.start_ui = previous
        if stored_settings(gui).get("start_interface") not in (None, "workspace"):
            gui.stop()
            with contextlib.suppress(Exception):
                restore_settings(gui, start_interface="workspace")
            gui.start()


def journey_settings_language(gui: Gui, work: Path, journey: Journey) -> None:
    """Stage 37 (#68) on the packaged program: a researcher who chose
    Russian in a version before Stage 37 installs this one. That version
    kept the language in ~/.statistical_research_assistant/preferences.json;
    the settings file does not exist yet. The program starts in Russian, the
    top bar offers EN and LV only, Settings show Russian, and the old file
    is unchanged. LV in the top bar, a restart: Latvian. Text size 125 %
    makes the text on screen larger. English and 100 % at the end.
    tests/test_stage37_shell_journeys.py walks the same flow."""
    legacy = legacy_preferences()
    original = legacy.read_bytes() if legacy.is_file() else None
    previous = gui.start_ui
    gui.start_ui = None
    try:
        with journey.step("an earlier version's Russian preference (the upgrade)"):
            gui.stop()
            legacy.parent.mkdir(parents=True, exist_ok=True)
            legacy.write_text(json.dumps(UPGRADE_PREFERENCES), encoding="utf-8")
            before = legacy.read_bytes()
            settings_file(gui).unlink(missing_ok=True)       # this version never ran
        with journey.step("the program starts in Russian"):
            gui.start(ready=text_in("ru", "project.create"))
            stored = stored_settings(gui)
            journey.facts["settings_after_upgrade"] = {
                key: stored.get(key) for key in ("language", "migrated")}
            expect(stored.get("language") == "ru", f"language saved: {stored.get('language')!r}")
            expect(legacy.read_bytes() == before, "the earlier version's file was changed")
            gui.find(text_in("ru", "nav.analyze"), control_type=("Button", "Text"), scroll=False)
            gui.shot("Russian after the upgrade")
        with journey.step("the top bar offers EN and LV only"):
            quick = quick_languages(gui)
            journey.facts["top_bar_languages"] = quick
            expect(quick == {"en": True, "lv": True, "ru": False}, f"top bar: {quick}")
        with journey.step("Settings show Russian"):
            nav_in(gui, "ru", "nav.settings")
            click_chip(gui, text_in("ru", "settings.section.language"))
            gui.wait_text(text_in("ru", "settings.language_note"), timeout=30)
            field = None
            for kinds in (("ComboBox",), ("Edit",)):
                found = gui.query(text_in("ru", "settings.language"), control_type=kinds)
                if found:
                    field = found[0]
                    break
            shown = gui.value(field) if field is not None else ""
            journey.facts["settings_language_shown"] = shown
            expect(shown == "Русский" or gui.has_text("Русский"),
                   f"Settings do not show Russian: {shown!r}")
            gui.shot("Settings in Russian")
        with journey.step("LV in the top bar"):
            gui.click(regex=segment("LV"), control_type="Button")
            gui.wait_text(text_in("lv", "settings.language_note"), timeout=30)
            saved = wait_setting(gui, "language", "lv")
            expect(saved == "lv", f"language saved: {saved!r}")
        with journey.step("after a restart: Latvian"):
            gui.stop()
            gui.start(ready=text_in("lv", "project.create"))
            gui.find(text_in("lv", "nav.analyze"), control_type=("Button", "Text"), scroll=False)
            journey.facts["language_after_restart"] = stored_settings(gui).get("language")
            gui.shot("Latvian after the restart")
        with journey.step("text size 125 %: the text on screen is larger"):
            nav_in(gui, "lv", "nav.settings")
            click_chip(gui, text_in("lv", "settings.section.typography"))
            label = text_in("lv", "settings.text_size")      # the label above the sizes
            normal = text_height(gui, label)
            gui.click(regex=segment("125 %"), control_type="Button")
            saved = wait_setting(gui, "text_scale", 125)
            time.sleep(1.5)
            larger = text_height(gui, label)
            journey.facts["label_height_px"] = {"100": normal, "125": larger}
            expect(saved == 125, f"text size saved: {saved!r}")
            expect(normal > 0 and larger / normal >= 1.15,
                   f"the label is {normal} px at 100 % and {larger} px at 125 %")
            gui.shot("text size 125 %")
        with journey.step("back to 100 % and English"):
            click_chip(gui, text_in("lv", "settings.section.typography"))
            gui.click(regex=segment("100 %"), control_type="Button")
            gui.click(regex=segment("EN"), control_type="Button")
            gui.wait_text(T("settings.language_note"), timeout=30)
            expect(wait_setting(gui, "language", "en") == "en", "English was not saved")
            expect(wait_setting(gui, "text_scale", 100) == 100, "100 % was not saved")
    finally:
        gui.start_ui = previous
        if original is None:
            legacy.unlink(missing_ok=True)
        else:
            legacy.write_bytes(original)
        stored = stored_settings(gui)
        if stored.get("language") != "en" or stored.get("text_scale", 100) != 100:
            gui.stop()
            with contextlib.suppress(Exception):
                restore_settings(gui, language="en", text_scale=100)
            gui.start()


# ---------------------- Stage 37 (Issue #68, review UX-3): the variable panel
VARIABLE_PANEL_PROJECT = "Fictional variable picker study"
PANEL_STEM = "SYN_LON_"
PANEL_ITEMS = tuple(f"{PANEL_STEM}{n:02d}" for n in range(1, 21))
PANEL_DROPPED = "SYN_LON_20"           # the one item the repeated analysis leaves out
# Item diagnostics of more than 12 items report α without ω:
# "Cronbach’s α = 0.91; McDonald’s ω = Not calculated; k = 20, n = 180."
ALPHA_SUMMARY = re.compile(r"Cronbach’s α = (?P<alpha>[−-]?\d*\.\d+);[^;]*; "
                           r"k = (?P<k>\d+), n = (?P<n>\d+)")
# What each part of the journey costs a researcher, counted by the rule of
# tools/ux_metrics.py (a click or a box 1; typed fields apart).
PANEL_ACTIONS = {
    "items_by_name_group": {"clicks": 1, "boxes": 0, "typed": 0},
    "repeat_with_one_item_fewer": {"clicks": 2, "boxes": 2, "typed": 1},
}


# Issue #80 (P0): the scales register crashed on the installed Flet 1.1.2
# program at the first item box clicked after "Add a scale" (RuntimeError:
# Frozen controls cannot be updated). The journey clicks its item boxes with
# the mouse, as a person does: 22 clicks, ticking and unticking, then reads
# the register the program saved in the project.
SCALES_NAME = "SUP_AVG"
SCALES_SEARCH = "SYN_SUP_??"           # the twelve items (not the fixture's own score)
SCALES_ITEMS = tuple(f"SYN_SUP_{n:02d}" for n in range(1, 13))
SCALES_LEVEL = "ordinal"               # the level the fixture's items are confirmed with
# A field with a hint is named "<label>\n<hint>" in UI Automation (run
# 43932075077: "Name of the new score\ne.g. LON_SUM"), so it is found by its
# label at the start of its name.
def field_named(label: str) -> str:
    return "^" + re.escape(label) + r"(\n[\s\S]*)?$"


SCALES_REGISTER_SQL = ("SELECT detail FROM events WHERE kind = 'scale_register' "
                       "ORDER BY id DESC LIMIT 1")


def scales_clicks() -> list[tuple[str, bool, int]]:
    """(item, ticked after the click, items selected after it): all twelve
    ticked, every second one unticked, two ticked again, one unticked and
    ticked again (22 clicks)."""
    chosen: list[str] = []
    plan = [(item, True) for item in SCALES_ITEMS]
    plan += [(item, False) for item in SCALES_ITEMS[1::2]]
    plan += [("SYN_SUP_04", True), ("SYN_SUP_08", True)]
    plan += [("SYN_SUP_01", False), ("SYN_SUP_01", True)]
    out = []
    for item, value in plan:
        if value:
            chosen.append(item)
        else:
            chosen.remove(item)
        out.append((item, value, len(chosen)))
    return out


def scales_expected() -> list[str]:
    """The items of the scale after :func:`scales_clicks`, in data order."""
    chosen: set[str] = set()
    for item, value, _ in scales_clicks():
        (chosen.add if value else chosen.discard)(item)
    return [item for item in SCALES_ITEMS if item in chosen]


def scales_count(selected: int, offered: int) -> str:
    return T("vars.count_shown", selected=selected, total=offered,
             shown=len(SCALES_ITEMS))


def scales_register_steps(gui: Gui, journey: Journey, offered: int) -> None:
    """The scales register on the Data page, clicked with the mouse."""
    with journey.step("scales register: a scale added, named and its items searched"):
        nav(gui, "nav.data")
        data_view(gui, "scales")           # the register: the Scales view (D14)
        find_text(gui, T("scales.add"), exact=True, control_type="Button", timeout=60,
                  moves=80)
        gui.click(T("scales.add"), control_type="Button")
        gui.type_into(None, SCALES_NAME, regex=field_named(T("scales.name")))
        gui.type_into(T("vars.search"), SCALES_SEARCH)
        gui.wait_text(scales_count(0, offered))
    clicks = []
    with journey.step("22 mouse clicks on the item boxes of the scale"):
        for item, value, selected in scales_clicks():
            box = gui.find(option_label(item, SCALES_LEVEL), control_type="CheckBox")
            expect(toggle_state(box) in (int(not value), None),
                   f"{item} is already {'ticked' if value else 'clear'}")
            rect = box.element_info.rectangle
            box.click_input(coords=(min(20, rect.width() // 2), rect.height() // 2))
            # The program's own count follows each click (a click whose
            # handler raised leaves it as it was).
            gui.wait_text(scales_count(selected, offered), timeout=20, scroll=False)
            clicks.append(item)
        focused = gui.focused()
        journey.facts["scales_clicks"] = len(clicks)
        journey.facts["scales_focus_after_clicks"] = f"{focused.control_type}: {focused.name}"
        expect((focused.name or "") != T("scales.name"),
               "a click on an item box moved the keyboard focus to the scale's name")
        gui.shot("scales register after 22 clicks")
    with journey.step("the register saved in the project is the one on screen"):
        rows = project_query(gui, VARIABLE_PANEL_PROJECT, SCALES_REGISTER_SQL)
        expect(rows, "no scales register in the project")
        register = json.loads(rows[0][0])
        scales = register.get("scales") or []
        journey.facts["scales_register"] = scales
        expect(len(scales) == 1 and scales[0].get("name") == SCALES_NAME,
               f"the register holds {[d.get('name') for d in scales]}")
        expect(scales[0].get("items") == scales_expected(),
               f"saved items {scales[0].get('items')}, expected {scales_expected()}")


# master_fixture(): the export journey's (above), the same generator; the
# integration keeps one definition (docs/STAGE37_INTEGRATION.md).


def panel_offered(csv_path: Path) -> int:
    """How many variables the item panel offers once the suggested levels
    are accepted: every column but the identifier and the two-valued code
    (suggested as nominal), as the program suggests them."""
    import pandas as pd

    from workspace_state import build_dictionary

    variables = build_dictionary(pd.read_csv(csv_path))
    return sum(1 for info in variables.values() if info.suggested in ("ordinal", "scale"))


def panel_texts(offered: int) -> dict[str, str]:
    """The names and texts the journey presses and waits for."""
    pattern, k = f"{PANEL_STEM}*", len(PANEL_ITEMS)
    return {
        "group": T("vars.group", pattern=pattern, count=k),
        "search": T("vars.search"),
        "selected": T("vars.count", selected=k, total=offered),
        "found": T("vars.count_shown", selected=k, total=offered, shown=1),
        "left_out": T("vars.count_shown", selected=k - 1, total=offered, shown=1),
        "identifier": T("vars.why.identifier", names="participant_code"),
        "repeat": T("results.repeat"),
        "dropped": option_label(PANEL_DROPPED, "ordinal"),
    }


def focus_on(gui: Gui, name: str, tabs: int = 25) -> list[str]:
    """Press Tab until the keyboard focus is on the control named ``name``;
    the names the focus passed, for the record."""
    passed = []
    for _ in range(tabs):
        gui.keys("{TAB}")
        focused = gui.focused()
        passed.append(f"{focused.control_type}: {focused.name or ''}"[:80])
        if (focused.name or "") == name:
            return passed
    raise StepFailure(f"Tab never reached {name!r}; the focus passed {passed}")


def journey_variable_picker(gui: Gui, work: Path, journey: Journey) -> None:
    """Issue #68 (review UX-3, U2 and D7) on the packaged program, on the
    98-column master fixture: the item list offers only what a scale's items
    can be and says why not the rest; the 20 SYN_LON items are chosen by
    their name group in one action; their reliability agrees with the
    driver's own numpy α. Then *Repeat with changes* opens the analysis as
    a new task with the same 20 items and NOTHING confirmed (K1); one item
    is found by typing and left out with the keyboard (Tab, Space); the
    construct is confirmed again; α of the 19 items agrees with numpy; the
    project holds two tasks, the first unchanged. The researcher's actions
    are counted (PANEL_ACTIONS). Issue #80: then 22 mouse clicks on the item
    boxes of the scales register, and the register saved in the project.
    tests/test_stage37_variable_panel.py walks the same flow."""
    csv_path = master_fixture(work / "stage37-master")
    offered = panel_offered(csv_path)
    texts = panel_texts(offered)
    alpha, n = independent_alpha(csv_path, PANEL_ITEMS)
    fewer, same_n = independent_alpha(csv_path, PANEL_ITEMS[:-1])
    journey.facts["driver"] = {"alpha_20_numpy": round(alpha, 6), "alpha_19_numpy":
                               round(fewer, 6), "n_complete": n, "offered": offered}
    create_project(gui, journey, VARIABLE_PANEL_PROJECT)
    open_data(gui, journey, csv_path)
    with journey.step("confirm the measurement levels of the 98 variables"):
        nav(gui, "nav.data")
        # The bulk acceptance was once below the 98-row dictionary (≈ 5,500 px),
        # further than Gui.find scrolls. Since D23 a dictionary in pages has it
        # in the bar below the page, in view; the long search finds it at once.
        find_text(gui, T("data.accept_confirm"), exact=True, control_type="CheckBox",
                  timeout=180, moves=80)
        accept_suggestions(gui)
        gui.wait_text(T("next.analyze"))
    actions = {}
    with journey.step("the item list says which variables it does not offer, and why"):
        nav(gui, "nav.analyze")
        gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
        click_chip(gui, T("goal.scale"))
        element, text = find_text(gui, texts["identifier"])
        journey.facts["not_offered"] = text
        expect("employed_code" in text, f"the nominal code is not explained: {text!r}")
        expect(not gui.query(regex=r"^participant_code · ", control_type="CheckBox"),
               "the identifier is offered as an item")
        shot_at(gui, element, "variables not offered, with the reason")
    with journey.step(f"the 20 {PANEL_STEM} items in one action: their name group"):
        # A button with a tooltip may carry it in its name ("…\n<tooltip>").
        gui.click(regex="^" + re.escape(texts["group"]) + CHIP_END, control_type="Button")
        actions["items_by_name_group"] = {"clicks": 1, "boxes": 0, "typed": 0}
        element, _ = find_text(gui, texts["selected"], exact=True)
        shot_at(gui, element, "twenty items selected by their name group")
    with journey.step("one construct confirmed, Run: α as the driver computes it"):
        for confirmation in scale_check_confirmations():
            gui.check(confirmation)
        gui.click(regex=run_button(), control_type="Button")
        element, text = find_text(gui, regex=ALPHA_SUMMARY.pattern, timeout=300, first="up")
        shown = ALPHA_SUMMARY.search(text).groupdict()
        journey.facts["first_summary"] = text
        expect((int(shown["k"]), int(shown["n"])) == (len(PANEL_ITEMS), n),
               f"k = {shown['k']}, n = {shown['n']}; expected 20 items and {n} respondents")
        expect(same_as_shown(alpha, shown["alpha"]),
               f"α shown {shown['alpha']}, the driver's numpy α {alpha:.4f}")
        shot_at(gui, element, "alpha of the twenty items")
    repeat = {"clicks": 0, "boxes": 0, "typed": 0}
    with journey.step("Repeat with changes: a new task, the same 20 items, nothing confirmed"):
        gui.click(regex="^" + re.escape(texts["repeat"]) + CHIP_END, control_type="Button")
        repeat["clicks"] += 1
        find_text(gui, regex=template_pattern("task.copy_notice").pattern, first="up")
        find_text(gui, texts["selected"], exact=True)
        states = confirmation_states(gui, scale_check_confirmations())
        journey.facts["confirmations_in_the_copy"] = states
        expect(all(state == 0 for state in states.values()),
               f"a confirmation was copied into the new task: {states}")
    with journey.step(f"keyboard: {PANEL_DROPPED} found by typing, left out with Tab and Space"):
        gui.type_into(texts["search"], PANEL_DROPPED)
        repeat["typed"] += 1
        find_text(gui, texts["found"], exact=True)
        journey.facts["tab_order"] = focus_on(gui, texts["dropped"])
        gui.keys("{SPACE}")
        repeat["boxes"] += 1
        element, _ = find_text(gui, texts["left_out"], exact=True)
        shot_at(gui, element, "one item left out with the keyboard")
    with journey.step("the construct confirmed again, Run: α of 19 items as numpy computes it"):
        for confirmation in scale_check_confirmations():
            gui.check(confirmation)
            repeat["boxes"] += 1
        gui.click(regex=run_button(), control_type="Button")
        repeat["clicks"] += 1
        element, text = find_text(gui, regex=r"k = 19, n = \d+", timeout=300, first="up")
        shown = ALPHA_SUMMARY.search(text).groupdict()
        journey.facts["second_summary"] = text
        expect(int(shown["n"]) == same_n and same_as_shown(fewer, shown["alpha"]),
               f"α shown {shown['alpha']} (n = {shown['n']}), the driver's numpy α of the "
               f"19 items {fewer:.4f} (n = {same_n})")
        shot_at(gui, element, "alpha of nineteen items")
    actions["repeat_with_one_item_fewer"] = repeat
    journey.facts["actions"] = actions
    expect(actions == PANEL_ACTIONS, f"the journey took {actions}, not {PANEL_ACTIONS}")
    with journey.step("two tasks in the project: the first unchanged, the copy re-confirmed"):
        rows = project_query(gui, VARIABLE_PANEL_PROJECT,
                             "SELECT id, selection, confirms, state FROM research_tasks "
                             "ORDER BY position")
        tasks = [{"id": task_id, "items": json.loads(selection).get("items") or [],
                  "confirms": json.loads(confirms), "state": json.loads(state)}
                 for task_id, selection, confirms, state in rows]
        journey.facts["tasks"] = [{"items": len(t["items"]), "confirms": t["confirms"],
                                   "copied_from_first": t["state"].get("copied_from")
                                   == tasks[0]["id"]} for t in tasks]
        expect(len(tasks) == 2, f"{len(tasks)} tasks in the project")
        expect(tasks[0]["items"] == list(PANEL_ITEMS), "the first task was changed")
        expect(tasks[1]["items"] == list(PANEL_ITEMS[:-1]), "the copy holds other items")
        expect(tasks[1]["state"].get("copied_from") == tasks[0]["id"],
               "the copy does not name the task it was copied from")
        expect(tasks[1]["confirms"] == {"one_construct": True},
               f"the copy's confirmations: {tasks[1]['confirms']}")
    scales_register_steps(gui, journey, offered)


# ================================= D42: questions with several answers
# tests/test_several_answers_journey.py runs this journey on the harness.
ANSWERS_PROJECT = "Fictional several answers study"
IMPROVE = "What should we improve?"
SERVICES = "Which of our services have you used?"
ANSWERS_CONFIRM = ("I compared the columns, the answers and their codes with the question: "
                   "they are the answers to one question")
ANSWER_COLUMNS = ["Answer", "n", "% of responses", "% of respondents", "Individual 95% CI"]


def answers_files(work: Path) -> tuple[Path, Path]:
    """The synthetic students (with the codebook beside them, which holds
    their two questions) and customers of examples/, in a folder of their own."""
    folder = work / "several-answers"
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("sample_students.csv", "sample_students_codebook.json", "sample_customers.csv"):
        shutil.copy(ROOT / "examples" / name, folder / name)
    return folder / "sample_students.csv", folder / "sample_customers.csv"


def answer_rows(path: Path) -> list[dict]:
    from csv import DictReader

    return list(DictReader(path.read_text(encoding="utf-8-sig").splitlines()))


def cell_answers(cell: str) -> list[str]:
    """The answers of one cell: "Shop, Delivery (courier, parcel locker)" are
    two, because a comma in brackets belongs to the answer."""
    return [part.strip() for part in re.split(r",(?![^(]*\))", cell) if part.strip()]


def count_answers_here(ticks: list[dict | None], answers: list[str], *, rows: int) -> dict:
    """A question counted by this driver, not by the program. ``ticks`` has
    for each person who was asked whether each answer was selected (None: no
    answer to the question)."""
    given = [person for person in ticks if person is not None]
    n = {answer: sum(person[answer] for person in given) for answer in answers}
    return {"n": n, "responses": sum(n.values()),
            "people": {"rows": rows, "asked": len(ticks), "incomplete": 0,
                       "no_answer": len(ticks) - len(given), "answered": len(given),
                       "nothing": sum(not any(person.values()) for person in given)}}


def student_questions(path: Path, programme: str | None = None) -> dict[str, dict]:
    """The students' two questions, counted here from the CSV (of one
    programme only); which column is which answer is read from the codebook
    beside it. Whoever selected only "None of these" selected nothing."""
    book = json.loads(path.with_name(path.stem + "_codebook.json").read_text(encoding="utf-8"))
    rows = [r for r in answer_rows(path) if programme in (None, r["programme"])]
    found = {}
    for question in book["response_sets"]:
        columns = {a["column"]: a["label"] for a in question["answers"]
                   if a["code"] != question["none_answer"]}
        asked, ticks = question["asked"], []
        for row in rows:
            if asked and row[asked["column"]] != asked["value"]:
                continue
            codes = [row[c] for c in question["columns"]]
            expect(all(codes) or not any(codes), f"an incomplete row in {path.name}: {codes}")
            ticks.append({label: row[c] == "1" for c, label in columns.items()}
                         if any(codes) else None)
        found[question["label"]] = count_answers_here(ticks, list(columns.values()),
                                                      rows=len(rows))
    return found


def customer_questions(path: Path) -> dict[str, dict]:
    """The customers' two questions: a column for each thing to improve,
    empty where it was not ticked (every customer saw the question, so an
    empty row is a customer who ticks nothing), and all services in one cell."""
    rows = answer_rows(path)
    ticked = {c: c[len(IMPROVE) + 2:-1] for c in rows[0] if c.startswith(IMPROVE + " [")}
    services = sorted({a for row in rows for a in cell_answers(row[SERVICES])})
    return {
        IMPROVE: {**count_answers_here(
            [{label: bool(row[c]) for c, label in ticked.items()} for row in rows],
            list(ticked.values()), rows=len(rows)),
            "columns": list(ticked), "blank": sum(not any(row[c] for c in ticked) for row in rows)},
        SERVICES: count_answers_here(
            [dict.fromkeys(services, False) | dict.fromkeys(cell_answers(row[SERVICES]), True)
             if row[SERVICES] else None for row in rows], services, rows=len(rows))}


def wilson_here(k: int, n: int) -> str:
    """Wilson's 95% interval (1927) for ``k`` of ``n``, in percent."""
    z = 1.959963984540054
    p, d = k / n, 1 + z * z / n
    middle = (p + z * z / (2 * n)) / d
    half = z / d * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5
    return f"[{100 * (middle - half):.1f}, {100 * (middle + half):.1f}]"


def expected_answers(count: dict) -> list[list[str]]:
    """The rows of the table of the answers, made from this driver's count."""
    people, responses = count["people"]["answered"], count["responses"]
    rows = [[answer, str(k), f"{100 * k / responses:.1f}", f"{100 * k / people:.1f}",
             wilson_here(k, people)] for answer, k in count["n"].items()]
    rows.append(["Total", str(responses), "100.0", f"{100 * responses / people:.1f}", "—"])
    nothing = count["people"]["nothing"]
    if nothing:
        rows.append(["Nothing selected", str(nothing), "—", f"{100 * nothing / people:.1f}",
                     wilson_here(nothing, people)])
    return rows


def expected_by_programme(path: Path, question: str) -> list[list[str]]:
    """The table with every number of every programme: each programme counted
    here as if the others were not in the file."""
    everyone = student_questions(path)[question]
    names = sorted({row["programme"] for row in answer_rows(path)})
    counts = {name: student_questions(path, name)[question] for name in names}
    lines = [*everyone["n"], *(["Nothing selected"] if everyone["people"]["nothing"] else [])]
    table = []
    for line in lines:
        for name, count in counts.items():
            k, n = count["n"].get(line, count["people"]["nothing"]), count["people"]["answered"]
            table.append([line, name, str(k), f"{100 * k / n:.1f}", wilson_here(k, n)])
    return table


def check_stored_programmes(gui: Gui, path: Path, questions) -> dict:
    """The project's results for each programme are what this driver counted."""
    stored = {title: json.loads(tables)[-1] for title, tables in project_query(
        gui, ANSWERS_PROJECT, "SELECT title, tables FROM runs WHERE method = 'multiple_response'")}
    for question in questions:
        table, wanted = stored.get(f"{answers_title(question)}, by “programme”"), \
            expected_by_programme(path, question)
        expect(table is not None, f"no result by programme of {question!r}: {sorted(stored)}")
        expect(table["rows"] == wanted, f"stored by programme for {question!r}: {table['rows']}; "
                                        f"counted here: {wanted}")
    return {question: len(expected_by_programme(path, question)) for question in questions}


def answers_title(question: str) -> str:
    return f"Answers to “{question}”"


def answers_state(count: dict) -> str:
    return T("answers.state.counted", answered=count["people"]["answered"],
             responses=count["responses"])


def check_stored_answers(gui: Gui, questions: dict[str, dict]) -> dict:
    """What the project's database holds is what this driver counted."""
    stored = {title: json.loads(tables)[0] for title, tables in project_query(
        gui, ANSWERS_PROJECT, "SELECT title, tables FROM runs WHERE method = 'multiple_response'")}
    for question, count in questions.items():
        table = stored.get(answers_title(question))
        expect(table is not None, f"no stored result of {question!r}: {sorted(stored)}")
        expect(table["columns"] == ANSWER_COLUMNS and table["rows"] == expected_answers(count),
               f"stored for {question!r}: {table['rows']}; counted here: {expected_answers(count)}")
    return {q: c["n"] for q, c in questions.items()}


def check_answers_report(path: Path, questions: dict[str, dict]) -> None:
    """The Word file has the table of each question, with the driver's numbers."""
    tables = [t[1:] for t in docx_tables(path) if t and t[0] == ANSWER_COLUMNS]
    wanted = [expected_answers(count) for count in questions.values()]
    expect(tables == wanted, f"{path.name} has {tables}; counted here: {wanted}")


def confirm_answers(gui: Gui, count: dict) -> None:
    """In the open editor: the way from the rows to the base as counted here,
    then the researcher's confirmation, at the editor's end. The question's
    state and *Close* are above the whole form, at the top of the page. With
    the editor closed the questions stand one below the other, so the
    ``index``-th button of a name belongs to the ``index``-th question."""
    gui.wait_text(T("answers.preview", **count["people"]))
    gui.check(ANSWERS_CONFIRM)
    to_top(gui, "nav.data")
    gui.wait_text(T("answers.state.ready", answered=count["people"]["answered"],
                    asked=count["people"]["asked"]))
    # *Close* of the page, not of the window: only inside the page.
    with gui.within(gui.content_box()):
        gui.click(T("scales.close"), control_type="Button")


def count_all_answers(gui: Gui, journey: Journey, questions: dict[str, dict]) -> None:
    with journey.step(f"count the answers of {len(questions)} questions"):
        gui.click(T("answers.count_all", count=len(questions)), control_type="Button")
        gui.wait_text(T("answers.counted", count=len(questions)), timeout=60)
        for count in questions.values():
            gui.wait_text(answers_state(count))
        journey.facts.setdefault("counted_here", {}).update(check_stored_answers(gui, questions))


def journey_several_answers(gui: Gui, work: Path, journey: Journey) -> None:
    """D42 on the packaged program: questions that allow several answers.
    The students' two questions come with their codebook, are compared and
    confirmed, counted, opened on Results, exported to Word and counted again
    for each programme. The
    customers' columns are taken as one question, with what an empty row
    means chosen by the researcher, and a cell with several answers becomes
    columns. Each number on the page, in the project's database and in the
    Word file is compared with a count that this driver makes from the CSV
    itself; after a restart the questions and their results are back."""
    students, customers = answers_files(work)
    create_project(gui, journey, ANSWERS_PROJECT)
    open_data(gui, journey, students)
    questions = student_questions(students)
    with journey.step("the codebook's two questions wait for the researcher"):
        nav(gui, "nav.data")
        data_view(gui, "answers")
        for question in questions:
            gui.wait_text(question)
        gui.wait_text(T("answers.source.codebook"))
        gui.wait_text(T("answers.state.confirm"))
    for index, (question, count) in enumerate(questions.items()):
        with journey.step(f"compare and confirm “{question}”"):
            gui.click(T("scales.edit"), control_type="Button", index=index)
            confirm_answers(gui, count)
    count_all_answers(gui, journey, questions)
    for index, (question, count) in enumerate(questions.items()):
        with journey.step(f"Results: “{question}”, into the report"):
            nav(gui, "nav.data")
            gui.click(T("scales.open_result"), control_type="Button", index=index)
            gui.wait_text(answers_title(question), timeout=30)
            most = max(count["n"], key=count["n"].get)
            share = f"{most} ({100 * count['n'][most] / count['people']['answered']:.1f}%)"
            element, _ = find_text(gui, share, timeout=30)
            shot_at(gui, element, f"the answers to {question}")
            find_text(gui, T("results.add_report"), exact=True, first="up")
            gui.click(T("results.add_report"), control_type="Button")
            gui.find(T("results.in_report"), control_type="Button", timeout=20)
    nav(gui, "nav.reports")
    report = work / "several_answers.docx"
    save_via_dialog(gui, journey, T("reports.export_docx"), report, kind="docx",
                    contains=tuple(answers_title(q) for q in questions))
    with journey.step("the Word report has the numbers counted here"):
        check_answers_report(report, questions)
    nav(gui, "nav.data")
    data_view(gui, "variables")              # the page keeps the view chosen last
    accept_levels(gui, journey)
    with journey.step("the same questions for each programme, side by side"):
        data_view(gui, "answers")
        none = T("answers.by_groups.none")
        gui.choose(T("answers.by_groups"), "programme", options=[none, "programme", "works"],
                   current=none)
        gui.click(T("answers.count_all", count=len(questions)), control_type="Button")
        gui.wait_text(T("answers.counted", count=len(questions)), timeout=60)
        journey.facts["numbers_by_programme"] = check_stored_programmes(gui, students, questions)
    open_data(gui, journey, customers)
    asked = customer_questions(customers)
    with journey.step("columns that look like one question: the researcher says what they are"):
        improve = asked[IMPROVE]
        data_view(gui, "answers")
        expect(not gui.has_text(T("answers.counted", count=len(questions))),
               f"with {customers.name} open, the page says what was counted in {students.name}")
        gui.click(T("answers.suggest_row", first=improve["columns"][0],
                    last=improve["columns"][-1], count=len(improve["columns"])),
                  control_type="Button")
        meanings = [T("answers.means.none"), T("answers.means.missing")]
        gui.choose(T("answers.empty", count=improve["blank"]), meanings[0], options=meanings,
                   current=meanings[1])
        confirm_answers(gui, improve)
    with journey.step("several answers in one cell become columns"):
        services = asked[SERVICES]
        gui.click(T("answers.split_use"), control_type="Button")
        gui.wait_text(T("answers.split_done", count=len(services["n"]), name=SERVICES), timeout=30)
        confirm_answers(gui, services)
    count_all_answers(gui, journey, asked)
    with journey.step("restart the program and open the project"):
        gui.stop()
        gui.start()
        open_project(gui, ANSWERS_PROJECT)
    with journey.step("after the restart: the questions, confirmed and counted, are back"):
        nav(gui, "nav.data")
        data_view(gui, "answers")
        for count in asked.values():
            gui.wait_text(answers_state(count), timeout=60)
        check_stored_answers(gui, {**questions, **asked})


# Journeys that prepare the machine and start the program themselves.
STARTS_ITSELF = {"legacy-migration", "installed-reopen", "update-a-to-b"}

INSTALLED_JOURNEYS = {
    "legacy-migration": journey_legacy_migration,
    "installed-data": journey_installed_data,
    "installed-reopen": journey_installed_reopen,
    "update-refusals": journey_update_refusals,
    "update-a-to-b": journey_update_a_to_b,
}


PORTABLE = "Fictional stress study"
PORTABLE_ITEM = "How tense were you yesterday (fictional)?"


def journey_portable_questionnaire(gui: Gui, work: Path, journey: Journey) -> None:
    """D45 and D46 on the packaged program: a questionnaire with a rule, three
    pages and a scale with a reverse-scored item is built, looked at in its
    four views, published and saved as a file. After a restart the file is
    opened as a draft, the program waits for the researcher's own
    confirmations, and publishing makes the second version. The driver reads
    the file and the storage itself: the first version did not change."""
    import questionnaire_file as qf
    from survey_storage import list_surveys

    root = data_folder(gui) / "surveys"
    before = {s.survey_id for s in list_surveys(root)}
    path = work / "stress.questionnaire.json"
    path.unlink(missing_ok=True)
    with journey.step("Build: a template, its title, the wording of question 6"):
        questionnaires(gui)
        gui.click(T("q.template.use"), control_type=("Button", "Text"))
        gui.type_into(T("q.survey_title"), PORTABLE)
        gui.wait_text(T("q.position", number=1, count=8))
        for _ in range(5):
            gui.click(T("q.next"), control_type=ICON)
        gui.wait_text(T("q.position", number=6, count=8))
        gui.type_into(T("q.prompt"), PORTABLE_ITEM)
        gui.wait_text(T("q.state.saved"))
    with journey.step("Logic: the rule in words, with the names of its questions"):
        gui.click(T("q.mode.logic"), control_type="Button")
        gui.wait_text(T("q.logic.title"))
        gui.wait_text("5. Years in current employment")
        gui.wait_text("4. Are you currently employed?")
    with journey.step("Preview at the width of a phone: a trial that saves nothing"):
        gui.click(T("q.mode.preview"), control_type="Button")
        gui.click(T("q.preview_phone"), control_type="Button")
        gui.wait_text(T("q.preview.note"))
        gui.wait_text(PORTABLE_ITEM)
    with journey.step("publish it"):
        gui.click(T("q.publish"), control_type="Button")
        gui.click(T("q.publish").rstrip("…"), control_type="Button", index=0, timeout=8)
        gui.wait_text(T("q.publish_ok", title=PORTABLE))
        first, = [s for s in list_surveys(root) if s.survey_id not in before]
        expect((first.version, len(first.questions)) == (1, 8), f"published: {first.about}")
        expect(first.questions[5]["prompt"] == PORTABLE_ITEM,
               f"question 6 was published as {first.questions[5]['prompt']!r}")
    with journey.step("save it as a file: whether it may be passed on is asked"):
        gui.click(T("qfile.save"), control_type=ICON)
        gui.wait_text(T("qfile.rights_warning"))
        gui.click(T("qfile.rights.own"), control_type="RadioButton")
        gui.click(T("qfile.save"), control_type="Button")
        gui.file_dialog(path, save=True)
        gui.wait_text(path.name, timeout=40)
        text = path.read_text(encoding="utf-8")
        data, reading = json.loads(text), qf.read(path)
        journey.facts["file"] = {"bytes": path.stat().st_size, **data["questionnaire"],
                                 "rights": data["rights"], "questions": len(data["questions"])}
        expect(reading.intact is True and not reading.left_out and not reading.problems(),
               f"the file: intact {reading.intact}, {reading.left_out}, {reading.problems()}")
        expect(data["questions"][6].get("reverse_scored") is True
               and data["questions"][4].get("condition", {}).get("question") == "employed",
               "the reverse-scored item or the rule is not in the file")
        expect("\\" not in text and str(path.parent) not in text, "a path is in the file")
    with journey.step("restart the program"):
        gui.stop()
        gui.start()
    with journey.step("open the file: what it holds and what is here already"):
        questionnaires(gui)
        gui.click(T("qfile.open"), control_type=("Button", "Text"))
        gui.file_dialog(path, save=False)
        gui.wait_text(T("qfile.read_title"))
        gui.wait_text(T("qfile.intact.yes"))
        gui.wait_text(T("qfile.standing.same", version=1))
        gui.click(T("qfile.read_open"), control_type="Button")
        gui.wait_text(T("qfile.confirm_title"))
    with journey.step("publishing waits for the researcher's own confirmations"):
        gui.type_into(T("q.survey_title"), PORTABLE + ", second wave")
        gui.click(T("q.publish"), control_type="Button")
        gui.wait_text(T("qcheck.confirm"))
        expect(not gui.has_text(T("q.publish_confirm")), "it could be published at once")
        for key in ("version", "scoring", "rights"):
            gui.check(T(f"qfile.confirm.{key}"))
        gui.click(T("q.publish"), control_type="Button")
        gui.click(T("q.publish").rstrip("…"), control_type="Button", index=0, timeout=8)
        gui.wait_text(T("q.publish_ok", title=PORTABLE + ", second wave"))
    with journey.step("the second version stands beside the first, which did not change"):
        found = {s.version: s for s in list_surveys(root) if s.family == first.family}
        journey.facts["versions"] = {n: s.title for n, s in found.items()}
        expect(sorted(found) == [1, 2], f"versions of the questionnaire: {sorted(found)}")
        expect(found[1] == first, "the first version changed")
        expect(found[2].questions == first.questions, "the questions differ after the exchange")
        confirmed = sorted(found[2].about.get("imported", {}).get("confirmed", []))
        journey.facts["confirmed"] = confirmed
        expect(confirmed == ["rights", "scoring", "version"], f"confirmed: {confirmed}")


GIVEN_OUT_PASSWORD = "invented words only"


def open_given_out(gui: Gui, title: str) -> None:
    """The page *Questionnaire as a file* of the version with this title,
    among those that earlier journeys published."""
    for index in range(10):
        gui.click(T("qcol.open"), control_type="Button", index=index)
        gui.wait_text(T("qcol.notice_title"))
        if gui.has_text(title[:25]):            # a long title is shown without its middle
            return
        gui.click(T("qcol.back"), control_type=ICON)
        gui.wait_text(T("qcol.open"))
    raise StepFailure(f"no published version called {title!r} was found")


def journey_given_out(gui: Gui, work: Path, journey: Journey) -> None:
    """D56B on the packaged program: a published version is given out as a
    file. The copy of its key is refused with a wrong password and opened with
    the right one before a file can be saved, and what participants are told
    has to be written first (D56C); the page for participants is the
    one that the source makes, and the private key is not in it. The driver
    answers in the place of two invented participants, with the public key
    alone. The program takes a file once and refuses a damaged one. After a
    restart it opens the second with the key that Windows kept. Then that key
    is taken away: a changed copy is refused, and the right one brings it back.
    First run on 2026-12-30, on ``c400d1f``: passed, packaged and installed."""
    import hashlib
    import random

    import demonstration_study as demo
    import respondent_cases as cases
    import secret_store
    import survey_collection as sc
    import survey_form
    import survey_forms
    import survey_keys as keys
    from survey_storage import list_surveys, response_count

    root = data_folder(gui) / "surveys"
    before = {s.survey_id for s in list_surveys(root)}
    questionnaire, copy = work / "calm.questionnaire.json", work / "calm.key.json"
    page = work / "calm.html"
    questionnaire.write_bytes(demo.files()["12_demo_questionnaire.questionnaire.json"])
    for path in (copy, page):
        path.unlink(missing_ok=True)
    with journey.step("a questionnaire with every kind of question, opened and published"):
        questionnaires(gui)
        gui.click(T("qfile.open"), control_type=("Button", "Text"))
        gui.file_dialog(questionnaire, save=False)
        gui.wait_text(T("qfile.read_title"))
        gui.click(T("qfile.read_open"), control_type="Button")
        gui.wait_text(T("qfile.confirm_title"))
        for name in ("version", "scoring", "rights"):
            gui.check(T(f"qfile.confirm.{name}"))
        gui.click(T("q.publish"), control_type="Button")
        gui.click(T("q.publish").rstrip("…"), control_type="Button", index=0, timeout=8)
        gui.wait_text(T("q.publish_ok", title=demo.TITLE))
        survey, = [s for s in list_surveys(root) if s.survey_id not in before]
    with journey.step("the key: nothing can be given out before its copy was opened"):
        open_given_out(gui, demo.TITLE)
        gui.click(T("qcol.key.create"), control_type="Button")
        gui.wait_text(T("qcol.key.dialog"))
        gui.type_into(T("qcol.key.password", least=keys.PASSWORD_LEAST), GIVEN_OUT_PASSWORD)
        gui.type_into(T("qcol.key.again"), GIVEN_OUT_PASSWORD)
        gui.click(T("qcol.key.save"), control_type="Button")
        gui.file_dialog(copy, save=True)
        gui.wait_text(T("qcol.key.saved", path=copy), timeout=40)
        expect(not gui.has_text(T("qcol.page.rights")), "a file could be saved at once")
        gui.type_into(T("qcol.key.open_password"), "another password")
        gui.click(T("qcol.key.check"), control_type="Button")
        gui.wait_text(T("qcol.key.error.password"))
        gui.type_into(T("qcol.key.open_password"), GIVEN_OUT_PASSWORD)
        gui.click(T("qcol.key.check"), control_type="Button")
        gui.wait_text(T("qcol.key.checked"))
        collection, = sc.of_survey(root, survey.survey_id)
        key = sc.read_copy(copy).open(GIVEN_OUT_PASSWORD)
        expect(collection.ready and keys.fits(key, collection.public_key), "the copy does not fit the collection")
    with journey.step("what participants are told, before a file can be saved"):
        gui.wait_text(T("qinfo.first"))
        for name in ("responsible", "contact", "purpose", "asked", "kept", "withdraw"):
            gui.type_into(T(f"qinfo.field.{name}") + " *", cases.INFORMATION["fields"][name])
        gui.type_into(T("qinfo.kept_until") + " *", "2036-12-31")
        gui.wait_text(T("qcol.page.limits_title"))
        told = survey_forms.settings(root, survey.survey_id)["information"]
        expect(told["fields"] == cases.INFORMATION["fields"], f"the text is not what was typed: {told['fields']}")
    with journey.step("the file for participants is the page of the source, without the private key"):
        gui.check(T("qcol.page.rights"))
        gui.click(T("qcol.page.save"), control_type="Button")
        gui.file_dialog(page, save=True)
        gui.wait_text(T("qcol.page.saved", path=page), timeout=40)
        generator = re.compile(r'<meta name="generator"[^>]*>')
        saved = page.read_text(encoding="utf-8")
        look = {name: value for name, value in survey_forms.settings(root, survey.survey_id).items() if name != "information"}
        made = survey_form.page(survey.title, survey.description, survey.questions, collection=collection,
                                language="en", asks_in=survey.about.get("language", ""), information=told, **look)
        journey.facts["page"] = {"bytes": page.stat().st_size, "sha256": hashlib.sha256(page.read_bytes()).hexdigest()}
        expect(generator.sub("", saved) == generator.sub("", made), "the page differs from that of the source")
        expect(keys._scalar(key) not in saved, "the private key is in the page")
        expect(sc.of_survey(root, survey.survey_id)[0].pages[-1]["sha256"] == journey.facts["page"]["sha256"],
               "the program does not know the page that it saved")
        form, = survey_forms.kept(root, survey.survey_id, "form")
        shown = {"form": form.fingerprint, "information": survey_forms.fingerprint(told), "choices": {}}
    r, files = random.Random(3), []
    for number in range(2):
        files.append(work / f"calm-answers-{number + 1}.txt")
        files[-1].write_text(cases.response_text(
            collection, cases.person(r, list(survey.questions)), cases.identifier(r), **shown), encoding="utf-8")
    damaged = work / "calm-answers-damaged.txt"
    damaged.write_text(files[0].read_text(encoding="utf-8")[:-9] + "AAAAAAAAA", encoding="utf-8")
    with journey.step("a file that came back is taken once, and a damaged one is refused"):
        gui.click(T("qcol.import.choose"), control_type="Button")
        gui.file_dialog(files[0], save=False)
        gui.wait_text(T("qcol.n.new", count=1))
        expect(response_count(root, survey.survey_id) == 0, "it was stored before the researcher said so")
        gui.click(T("qcol.import.take", count=1), control_type="Button")
        gui.wait_text(T("qcol.import.taken", count=1))
        gui.click(T("qcol.import.choose"), control_type="Button")
        gui.file_dialog(files[0], save=False)
        gui.wait_text(T("qcol.n.known", count=1))
        gui.click(T("qcol.import.again"), control_type="Button")
        gui.file_dialog(damaged, save=False)
        gui.wait_text(T("qcol.n.refused", count=1))
        expect(response_count(root, survey.survey_id) == 1, "not exactly one response is stored")
    with journey.step("after a restart Windows gives the key back"):
        gui.stop()
        gui.start()
        questionnaires(gui)
        open_given_out(gui, demo.TITLE)
        gui.click(T("qcol.import.choose"), control_type="Button")
        gui.file_dialog(files[1], save=False)
        gui.wait_text(T("qcol.n.new", count=1))
        gui.click(T("qcol.import.take", count=1), control_type="Button")
        gui.wait_text(T("qcol.import.taken", count=1))
        expect(response_count(root, survey.survey_id) == 2, "the second response is not stored")
        expect(secret_store.get_collection_key(collection.id) is not None, "Windows does not hold the key")
    with journey.step("a changed copy of the key is refused, and the right one brings a lost key back"):
        gui.stop()
        secret_store.remove_collection_key(collection.id)
        data = json.loads(copy.read_text(encoding="utf-8"))
        data["collection"]["id"] = "f" * 32
        changed = work / "calm-changed.key.json"
        changed.write_text(json.dumps(data), encoding="utf-8")
        gui.start()
        questionnaires(gui)
        open_given_out(gui, demo.TITLE)
        gui.wait_text(T("qcol.key.missing"))
        for path, said in ((changed, "qcol.key.error.changed"), (copy, "qcol.key.checked")):
            gui.click(T("qcol.key.have"), control_type="Button")
            gui.file_dialog(path, save=False)
            gui.type_into(T("qcol.key.open_password"), GIVEN_OUT_PASSWORD)
            gui.click(T("qcol.key.open"), control_type="Button")
            gui.wait_text(T(said), timeout=40)
        kept = keys.kept(collection.id)
        expect(kept is not None and keys.fits(kept, collection.public_key), "Windows does not hold the key again")
    with journey.step("the analysis goes on with both"):
        gui.click(T("q.analyze_responses"), control_type="Button")
        with contextlib.suppress(StepFailure):     # asked only when another dataset is open
            gui.click(T("responses.use"), control_type="Button", timeout=6)
        gui.wait_text(T("responses.name", title=demo.TITLE)[:40])
    secret_store.remove_collection_key(collection.id)


LOOK = "Look of a questionnaire (fictional)"


def journey_questionnaire_look(gui: Gui, work: Path, journey: Journey) -> None:
    """D57 on the packaged program: the view *Appearance* of a draft. One
    question at a time, another theme and its dark look are chosen, and they
    are in the draft on disk while its questions stay as they are. The live
    preview opens in the browser of this computer. A theme goes into a file and
    comes back from it through the dialogs of Windows. After a restart the look
    is the one that was left."""
    import questionnaire_theme as qt

    names = {key: one["name"] for key, one in qt.BUILT_IN.items()}
    first, second = list(names)[1:3]
    path = work / "look.theme.json"
    path.unlink(missing_ok=True)

    def draft() -> dict:
        return next(one for one in saved_drafts(gui) if one["title"] == LOOK)

    def look() -> tuple:
        """Way, theme and scheme as the draft on disk has them."""
        kept = draft()["about"].get("appearance") or {"presentation": {"way": None}, "theme": {"name": None, "scheme": None}}
        return kept["presentation"]["way"], kept["theme"]["name"], kept["theme"]["scheme"]

    with journey.step("a questionnaire from a template, and its view Appearance"):
        questionnaires(gui)
        gui.click(T("q.template.use"), control_type=("Button", "Text"))
        gui.type_into(T("q.survey_title"), LOOK)
        gui.wait_text(T("q.state.saved"))           # it stood there before, too
        expect(wait_for(lambda: any(one["title"] == LOOK for one in saved_drafts(gui)), timeout=15), "the new title is in no draft")
        questions = draft()["questions"]
        gui.click(T("q.mode.appearance"), control_type="Button")
        gui.wait_text(T("qlook.body")[:60])
        gui.wait_text(T("qlook.way.section.body")[:60])
    with journey.step("one question at a time, another theme, its dark look: saved with the draft"):
        gui.click(T("qlook.way.single"), control_type="Button")
        gui.wait_text(T("qlook.way.single.body")[:60])
        gui.click(names[first], control_type="Button")
        gui.click(T("qlook.scheme.dark"), control_type="Button")
        gui.wait_text(T("qlook.saved"))
        expect(wait_for(lambda: look() == ("single", names[first], "dark"), timeout=10), f"saved: {look()}")
        journey.facts["look"] = look()
        expect(draft()["questions"] == questions, "the look has changed a question")
    with journey.step("the live preview opens in the browser of this computer"):
        gui.click(T("qlook.preview.open"), control_type="Button")
        gui.wait_text(T("qlook.preview.opened"), timeout=30)
        window = gui.browser_window(T("qlook.window.title", title=LOOK))
        journey.facts["preview"] = window["title"]
        gui.close_browser(window)
    with journey.step("the theme goes into a file and comes back through the dialogs of Windows"):
        gui.click(T("qlook.theme.write"), control_type="Button")
        gui.file_dialog(path, save=True)
        gui.wait_text(T("qlook.theme.written", path=path), timeout=40)
        expect(qt.read(path)["name"] == names[first], "the file holds another theme")
        gui.click(names[second], control_type="Button")
        gui.wait_text(T("qlook.theme.what")[:40])
        expect(wait_for(lambda: look()[1] == names[second], timeout=10), "the second theme was not saved")
        gui.click(T("qlook.theme.read"), control_type="Button")
        gui.file_dialog(path, save=False)
        gui.wait_text(T("qlook.theme.opened", name=names[first]), timeout=40)
        expect(wait_for(lambda: look()[1:] == (names[first], "dark"), timeout=10), f"after the file was opened: {look()}")
    with journey.step("after a restart the look is the one that was left"):
        gui.stop()
        gui.start()
        nav(gui, "nav.questionnaires")
        gui.wait_text(LOOK, timeout=30)
        if not gui.query(T("q.mode.appearance"), control_type="Button"):      # the list, where it stands first
            gui.click(T("q.drafts.continue"), control_type="Button")
        gui.click(T("q.mode.appearance"), control_type="Button")
        gui.wait_text(T("qlook.way.single.body")[:60])
        expect(look() == ("single", names[first], "dark") and draft()["questions"] == questions, f"the draft is not as it was left: {look()}")


CARE_PROJECT = "Fictional care of answers"


def journey_care_of_answers(gui: Gui, work: Path, journey: Journey) -> None:
    """D56C on the packaged program, with what *given-out* has left: two
    responses that came as files. A project of its own analyses them. The code
    of a receipt finds one of them, the program says what goes, what stays and
    what it cannot reach, and takes it out of the questionnaire and out of the
    project; its words are in no file of the program any more, the result that
    used it is marked, and the same file is refused with the reason. At the end
    of the study the other one goes too, and the key with it, out of the
    Credential Manager."""
    from datetime import date
    import random

    import demonstration_study as demo
    import respondent_cases as cases
    import secret_store
    import survey_collection as sc
    import survey_keys as keys
    import survey_withdrawal as sw
    from survey_storage import list_surveys, numbers, response_count, responses_dataframe

    root, copy = data_folder(gui) / "surveys", work / "calm.key.json"
    survey = max((s for s in list_surveys(root) if s.title == demo.TITLE and response_count(root, s.survey_id) == 2),
                 key=lambda s: s.version)
    collection, = sc.of_survey(root, survey.survey_id)
    r = random.Random(3)                                    # the two people of journey_given_out
    people = []
    for _ in range(2):
        person = cases.person(r, list(survey.questions))
        people.append((person, cases.identifier(r)))
    (person, identifier), number = people[0], numbers(root, survey.survey_id)[people[0][1]]
    given = cases.response_text.__kwdefaults__["day"]       # the day in their files
    said = [value for value in person.values() if isinstance(value, str) and len(value) > 12 and "-" not in value]
    expect(secret_store.get_collection_key(collection.id) is None, "given-out has left its key")
    secret_store.set_collection_key(collection.id, keys._scalar(sc.read_copy(copy).open(GIVEN_OUT_PASSWORD)))

    def still_said() -> list[str]:
        """Files of the program that hold words or the name of this response."""
        found = []
        for path in data_folder(gui).rglob("*"):
            with contextlib.suppress(OSError):
                if path.is_file() and any(text.encode() in path.read_bytes() for text in (*said, identifier)):
                    found.append(path.name)
        return sorted(set(found))

    try:
        with journey.step("a new start, without the project of an earlier journey"):
            gui.stop()
            gui.start()
        create_project(gui, journey, CARE_PROJECT)
        with journey.step("both answers in the project, and a result that uses them"):
            questionnaires(gui)
            open_given_out(gui, demo.TITLE)
            gui.click(T("q.analyze_responses"), control_type="Button")
            gui.wait_text(T("responses.name", title=demo.TITLE)[:40])
            nav(gui, "nav.data")
            accept_suggestions(gui)
            gui.wait_text(T("context.levels_pending", count=2))          # the two free texts

            def levels() -> dict:
                return dict(project_query(gui, CARE_PROJECT, "SELECT name, level FROM variables"))

            expect(wait_for(lambda: levels().get("sure") == "ordinal", timeout=15), f"levels in the project: {levels()}")
            columns = list(responses_dataframe(root, survey.survey_id).columns)          # and one for each answer of several
            columns = [name for name in [*columns, *(one for one in sorted(levels()) if one not in columns)] if levels()[name] != "id"]
            ask(gui, "describe")
            gui.choose(T("role.variable"), option_label("sure", "ordinal"),
                       options=[option_label(name, levels().get(name) or "unknown") for name in columns])
            confirm_and_run(gui, "descriptive", {}, "Descriptive: sure")
            expect(len(stored_results(gui, CARE_PROJECT)) == 1, "not exactly one result was stored")
            nav(gui, "nav.questionnaires")                               # the page stands as it was left
            if not wait_for(lambda: gui.has_text(T("qcol.notice_title")), timeout=8):
                questionnaires(gui)
                open_given_out(gui, demo.TITLE)
        with journey.step("the page knows how long the answers may be kept"):
            left = (date(2036, 12, 31) - date.today()).days
            gui.wait_text(T("qcare.time.running", day="2036-12-31", days=left))
            journey.facts["before"] = still_said()
            expect(journey.facts["before"], "the answers of this person are in no file, so this would show nothing")
        with journey.step("the code of a receipt finds the response; what goes, what stays, what cannot be reached"):
            gui.click(T("qcare.back"), control_type="Button")
            gui.type_into(T("qcare.back.code"), f"Please delete my answers, {sw.shown(identifier)}. Thank you")
            gui.click(T("qcare.back.look"), control_type="Button")
            gui.wait_text(T("qcare.back.found", number=number, day=given), timeout=30)
            for name in ("qcare.goes", "qcare.stays", "qcare.yours"):
                gui.wait_text(T(name))
            gui.wait_text(T("qcare.stays.results", count=1)[:50])
            gui.wait_text(T("qcare.yours.file")[:40])
            expect(not any(gui.has_text(text[:40]) for text in said), "the program shows the answers of this person")
            expect(response_count(root, survey.survey_id) == 2, "it was deleted before the researcher said so")
        with journey.step("it goes out of the questionnaire and out of the project, and its words with it"):
            gui.click(T("qcare.back.do"), control_type="Button")
            gui.wait_text(T("qcare.back.done", number=number, rows=1, results=1), timeout=90)
            journey.facts["after"] = still_said()
            expect(response_count(root, survey.survey_id) == 1, "not exactly one response is left")
            expect(journey.facts["after"] == [], f"words of this person are still in {journey.facts['after']}")
        with journey.step("the same file is not taken in again, and the page says why"):
            gui.click(T("qcol.import.choose"), control_type="Button")
            gui.file_dialog(work / "calm-answers-1.txt", save=False)
            gui.wait_text(T("qcol.n.refused", count=1))
            gui.wait_text(T("qcol.refused.withdrawn", day=date.today().isoformat())[:30])
            expect(response_count(root, survey.survey_id) == 1, "a response that was taken back is there again")
        with journey.step("the end of the study: the other response and the key go too"):
            gui.click(T("qcare.end"), control_type="Button")
            gui.wait_text(T("qcare.end.title"))
            gui.check(T("qcare.end.yes"))
            gui.click(T("qcare.end.do"), control_type="Button")
            gui.wait_text(T("qcare.end.done", responses=1, rows=1, results=1), timeout=90)
            expect(response_count(root, survey.survey_id) == 0, "a response is still stored")
            expect(secret_store.get_collection_key(collection.id) is None, "Windows still holds the key")
            gui.wait_text(T("qcare.ended", day=date.today().isoformat()))
    finally:
        secret_store.remove_collection_key(collection.id)


OWN_PROJECT = "Fictional thesis with its guide"
OWN_PROFILE = "Guide for theses"
OWN_REASON = "The thesis goes to the faculty first (fictional)."


def own_profile(gui: Gui) -> dict:
    """The profile of the fictional guide, as the program keeps it on disk."""
    folder = data_folder(gui) / "requirements" / "profiles"
    found = [data for path in folder.glob("*.json")
             if (data := read_json(path))["name"] == OWN_PROFILE]
    expect(len(found) == 1, f"profiles called {OWN_PROFILE!r} on disk: {len(found)}")
    return found[0]


def own_rule(profile: dict, kind: str, value) -> dict:
    found = [r for r in profile["rules"] if (r["kind"], r["value"]) == (kind, value)]
    expect(len(found) == 1, f"rules {kind} {value}: {len(found)}")
    return found[0]


def stored_results(gui: Gui, title: str) -> list[tuple]:
    """Everything the project holds of its results: text, tables, checks."""
    return project_query(gui, title, "SELECT id, method, options, report_sha256, report, summary, tables, "
                                     "descriptives, figure FROM runs ORDER BY id")


def journey_requirements_own(gui: Gui, work: Path, journey: Journey) -> None:
    """D54 on the packaged program: the guide of a (fictional) faculty is added
    and its rules wait as proposals beside their sentences; one is confirmed,
    one corrected; a journal's instructions contradict two of them, and the
    researcher chooses with a reason; the preview says what would change, only
    then the report changes, and only where a rule is confirmed and settled.
    The driver reads the profile, the project and the Word file itself: the
    results are untouched, and after a restart everything is there again."""
    import hashlib

    import requirement_fixtures as guides
    from stage36_fixtures import generator

    thesis, paper = work / "thesis_guide.pdf", work / "journal_instructions.pdf"
    thesis.write_bytes(guides.thesis_guide())
    paper.write_bytes(guides.journal_guide())
    create_project(gui, journey, OWN_PROJECT)
    open_data(gui, journey, generator().create_csv(work))
    accept_levels(gui, journey)
    with journey.step("eight correlations: a result in the report"):
        run_eight_correlations(gui)
        gui.click(T("results.add_report"), control_type="Button")
        gui.find(T("results.in_report"), control_type="Button", timeout=20)
        results = stored_results(gui, OWN_PROJECT)
        expect(results, "the project holds no result")
    with journey.step("the guide is added: every rule is a proposal beside its sentence"):
        nav(gui, "nav.reports")
        gui.click(T("req.from_documents"), control_type="Button")
        gui.wait_text(T("req.empty.title"))
        gui.click(T("req.add_document"), control_type="Button")
        gui.file_dialog(thesis, save=False)
        gui.wait_text(T("req.read.done", name=thesis.name, count=26), timeout=90)
        profile = own_profile(gui)
        states = sorted({rule["state"] for rule in profile["rules"]})
        journey.facts["read"] = {"rules": len(profile["rules"]), "states": states}
        expect((len(profile["rules"]), states) == (26, ["proposed"]), f"as read: {journey.facts['read']}")
        source, = profile["sources"]
        sha = hashlib.sha256(thesis.read_bytes()).hexdigest()
        stored = data_folder(gui) / "requirements" / "sources" / f"{sha}.pdf"
        expect(source["sha256"] == sha and stored.read_bytes() == thesis.read_bytes(),
               "the stored document is not the one that was added")
    with journey.step("one rule: its page, its sentence, then confirmed"):
        row, _ = find_text(gui, "Left margin: 30 mm")
        row.click_input()
        gui.wait_text(T("imp.page", page=2, count=4))
        gui.wait_text(T("req.words") + ", p. 2")
        gui.wait_text(T("req.why.setting", now="25.4 mm"))
        gui.click(T("req.confirm"), control_type="Button")
        gui.wait_text(T("req.footer", open=25, confirmed=1, rejected=0, deferred=0))
        expect(own_rule(own_profile(gui), "margin_left", 30)["state"] == "confirmed", "it is not confirmed on disk")
    with journey.step("the next rule is corrected: what the document says stays beside it"):
        gui.click(T("req.correct"), control_type="Button")
        gui.wait_text(T("req.edit.title"))
        gui.type_into(T("req.edit.value"), "20")
        gui.click(T("req.edit.save"), control_type="Button")
        gui.wait_text(T("req.footer", open=24, confirmed=2, rejected=0, deferred=0))
        rule = own_rule(own_profile(gui), "margin_right", 20)
        journey.facts["corrected"] = {"state": rule["state"], "read": rule["read"].get("value"), "words": rule["words"]}
        expect((rule["state"], rule["read"].get("value")) == ("confirmed", 15) and "right margin 15 mm" in rule["words"],
               f"the corrected rule: {journey.facts['corrected']}")
    with journey.step("a second document: its contradictions stand side by side"):
        gui.click(T("req.add_document"), control_type="Button")
        gui.file_dialog(paper, save=False)
        gui.wait_text(T("req.read.done", name=paper.name, count=12), timeout=90)
        gui.click(T("req.tab.conflicts", count=5), control_type="Button")
        gui.wait_text(T("req.conflict.intro"))
        gui.wait_text("Line spacing (text)")
        gui.wait_text(T("req.conflict.no_date"))
    with journey.step("two of them are settled, each with a reason"):
        for value in ("1.5", "30 mm"):
            gui.click(T("req.conflict.choose"), control_type="Button", index=0)
            gui.type_into(T("req.conflict.reason"), OWN_REASON)
            gui.click(T("req.conflict.decide"), control_type="Button", index=0)
            find_text(gui, regex=re.escape(value) + r".{0,30}" + re.escape(OWN_REASON), first="up")
        decisions = own_profile(gui)["decisions"]
        journey.facts["decisions"] = [(d["about"], d["reason"]) for d in decisions]
        expect(journey.facts["decisions"] == [("line_spacing/text", OWN_REASON), ("margin_left/whole", OWN_REASON)],
               f"the decisions on disk: {journey.facts['decisions']}")
    with journey.step("the preview: now, by the profile, and what waits; nothing has changed yet"):
        gui.click(T("req.tab.report"), control_type="Button")
        gui.wait_text(T("req.report.intro"))
        gui.wait_text("now 2, by the profile 1.5")
        gui.wait_text("now 25.4 mm, by the profile 30 mm")
        gui.wait_text(T("req.report.held", count=1))        # the corrected margin: 20 against 25
        gui.wait_text(T("req.report.open", count=35))
        saved = project_query(gui, OWN_PROJECT, "SELECT detail FROM events WHERE kind = 'report_settings'")
        expect(not saved, f"the report changed before the button: {saved}")
    with journey.step("the confirmed and settled rules are applied"):
        gui.click(T("req.report.apply", count=2), control_type="Button")
        gui.wait_text(T("req.report.done", version=1, count=2))
        (saved,), = project_query(gui, OWN_PROJECT, "SELECT detail FROM events WHERE kind = 'report_settings' "
                                                    "ORDER BY id DESC LIMIT 1")
        layout = json.loads(saved)["layout"]
        journey.facts["layout"] = {name: layout.get(name) for name in ("left", "right", "top", "bottom", "spacing")}
        expect(journey.facts["layout"] == {"left": 30, "right": 25.4, "top": 25.4, "bottom": 25.4, "spacing": 1.5},
               f"the settings in the project: {journey.facts['layout']}")
        copies = project_query(gui, OWN_PROJECT, "SELECT detail FROM events WHERE kind = 'requirement_profile'")
        expect(len(copies) == 1 and json.loads(copies[0][0])["name"] == OWN_PROFILE,
               f"copies of the profile in the project: {len(copies)}")
        expect(stored_results(gui, OWN_PROJECT) == results, "a result changed with the profile")
    with journey.step("the Reports page names the profile"):
        gui.click(T("req.report.go"), control_type="Button")
        gui.wait_text(f"“{OWN_PROFILE}”, version 1")
    first = work / "own_requirements.docx"
    save_via_dialog(gui, journey, T("reports.export_docx"), first, kind="docx")
    with journey.step("the Word file has the applied values, and the others as they were"):
        from docx import Document

        document = Document(str(first))
        pages = word_layout(document)
        journey.facts["word_report"] = {name: pages[name] for name in ("margins", "spacing")}
        expect(journey.facts["word_report"] == {"margins": [30, 25.4, 25.4, 25.4], "spacing": 1.5},
               f"the Word file: {journey.facts['word_report']}")
    before = own_profile(gui)
    with journey.step("restart the program and open the project"):
        gui.stop()
        gui.start()
        open_project(gui, OWN_PROJECT)
    with journey.step("after the restart: the profile, its decisions and the report are there"):
        nav(gui, "nav.reports")
        gui.wait_text(f"“{OWN_PROFILE}”, version 1")
        gui.click(T("req.from_documents"), control_type="Button")
        gui.wait_text(OWN_PROFILE)
        gui.wait_text(T("req.list.applied"))
        expect(own_profile(gui) == before, "the profile on disk is not the one of before the restart")
        expect(stored_results(gui, OWN_PROJECT) == results, "the results are not those of before the restart")
        nav(gui, "nav.reports")
    second = work / "own_requirements_again.docx"
    save_via_dialog(gui, journey, T("reports.export_docx"), second, kind="docx")
    with journey.step("the same report can be made again"):
        expect(word_layout(Document(str(second))) == pages and docx_tables(second) == docx_tables(first),
               "the report after the restart is another one")


# ---------------------------------------- D55: statistics, planning, models
WORKSHOP_PROJECT = "Fictional workshop study"
PLAN_PROJECT = "Fictional planned study"
MODELS_PROJECT = "Fictional models study"
PLAN_REASON = "Eight more than calculated, because one course has two parallel groups (fictional)."


def engine_text(text: str) -> str:
    from workspace_text import label

    return label("en", text)


def ask(gui: Gui, goal: str) -> None:
    """A new guided analysis with the question ``goal``."""
    nav(gui, "nav.analyze")
    gui.click(T("analyze.mode.guided"), control_type=("Button", "Text"))
    with contextlib.suppress(StepFailure):           # a question is chosen already
        gui.click(T("analyze.change_goal"), control_type=("Button", "Text"), timeout=4)
    # A question tile is named by its title, its explanation and its tooltip.
    gui.click(regex="^" + re.escape(T(f"goal.{goal}")) + r"\b",
              control_type=("Button", "Text", "Group", "Custom"))
    # Its form, not the one of the question before, which lists the same variables.
    gui.find(T("analyze.change_goal"), control_type=("Button", "Text"))


def variable_entries(path: Path) -> list[str]:
    """The entries of a list of variables: all but the identifier, in the
    order of the columns, with the level the program suggests."""
    from data_loader import load_dataset
    from workspace_state import ResearchSession

    session = ResearchSession()
    session.set_dataset(load_dataset(path), path.name)
    session.accept_suggestions()
    return [option_label(v.name, v.confirmed) for v in session.variables.values() if v.confirmed != "id"]


def confirm_and_run(gui: Gui, method: str, options: dict, title: str) -> None:
    """Give every confirmation the analysis asks for, run it, see its result
    and add it to the report."""
    from workspace_methods import METHODS, default_options, required_confirmations

    spec = METHODS[method]
    for confirmation in required_confirmations(spec, {**default_options(spec), **options}):
        gui.check(engine_text(confirmation.label))
    gui.click(regex="^" + re.escape(T("rec.run", method="")), control_type="Button")
    gui.wait_text(title, timeout=90)
    gui.shot(title)
    find_text(gui, T("results.add_report"), exact=True, first="up")
    gui.click(T("results.add_report"), control_type="Button")
    gui.find(T("results.in_report"), control_type="Button", timeout=20)


def last_tables(gui: Gui, project: str, method: str) -> dict[str, list]:
    """{title: rows} of the newest result of ``method`` in the project."""
    found = project_query(gui, project, "SELECT tables FROM runs WHERE method = ? "
                                        "ORDER BY created_at DESC LIMIT 1", (method,))
    expect(found, f"the project has no result of {method}")
    return {table["title"]: table["rows"] for table in json.loads(found[0][0])}


def workshop_here(path: Path) -> dict:
    """What this driver calculates from the file itself, without the program."""
    import csv
    from math import comb, sqrt
    import statistics

    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    hours = [float(row["sleep_hours"]) for row in rows if row["sleep_hours"]]
    mean, sd = statistics.fmean(hours), statistics.stdev(hours)
    pairs = [(row["ready_before"], row["ready_after"]) for row in rows
             if row["ready_before"] and row["ready_after"]]
    gained, lost = pairs.count(("no", "yes")), pairs.count(("yes", "no"))
    changed, least = gained + lost, min(gained, lost)
    return {"n": len(hours), "mean": mean, "sd": sd, "t": (mean - 7.5) / (sd / sqrt(len(hours))),
            "people": len(pairs), "gained": gained, "lost": lost,
            "before": 100 * sum(a == "yes" for a, _ in pairs) / len(pairs),
            "after": 100 * sum(b == "yes" for _, b in pairs) / len(pairs),
            "p": min(1.0, 2 * sum(comb(changed, k) for k in range(least + 1)) / 2 ** changed)}


def check_bundle(path: Path, expected: dict[str, dict[str, float]]) -> dict:
    """The reproducibility bundle has R code for each of these methods, with
    the numbers this driver knows. {method: {check: number}}"""
    expect(path.is_file(), f"{path.name} was not written")
    with zipfile.ZipFile(path) as archive:
        analyses = json.loads(archive.read("manifest.json"))["analyses"]
        found = {}
        for analysis in analyses:
            syntax = analysis.get("syntax") or {}
            if analysis["method"] in expected and syntax.get("r"):
                code = archive.read(syntax["r"]).decode("utf-8")
                found[analysis["method"]] = syntax["check_values"]
                expect("check(" in code, f"{syntax['r']} checks nothing")
    for method, numbers in expected.items():
        expect(method in found, f"no R code for {method}: {sorted(found)}")
        for name, value in numbers.items():
            expect(abs(found[method][name] - value) < 1e-6 * max(1, abs(value)),
                   f"{method}, {name}: {found[method].get(name)} in the bundle, {value} here")
    return {method: len(values) for method, values in found.items()}


def journey_essential_methods(gui: Gui, work: Path, journey: Journey) -> None:
    """D55A on the packaged program: the mean of one sample against a value
    that the researcher types, and the change of a share in the same people.
    The program waits for the value and for the category. The numbers of the
    project, the Word file and the R code are those this driver calculates from
    the file itself; after a restart the same results are there."""
    path = work / "sample_workshop.csv"
    shutil.copy(ROOT / "examples" / path.name, path)
    here = workshop_here(path)
    journey.facts["calculated_here"] = here
    create_project(gui, journey, WORKSHOP_PROJECT)
    open_data(gui, journey, path)
    accept_levels(gui, journey)
    with journey.step("hours of sleep against 7.5: the program waits for the value"):
        ask(gui, "known")
        gui.choose(T("role.variable"), option_label("sleep_hours", "scale"),
                   options=variable_entries(path))
        gui.wait_text(T("block.option_type", option=T("option.reference")))
        gui.type_into(engine_text("Reference value"), "7.5")
        confirm_and_run(gui, "one_sample", {"method": "t", "reference": "7.5"},
                        "One-sample t test: sleep_hours against 7.5")
        described, test = last_tables(gui, WORKSHOP_PROJECT, "one_sample").values()
        wanted = [str(here["n"]), f"{here['mean']:.2f}", f"{here['sd']:.2f}", "7.5",
                  f"{here['mean'] - 7.5:.2f}"], [f"{here['t']:.2f}", str(here["n"] - 1)]
        expect((described[0][:5], test[0][:2]) == wanted,
               f"stored: {described[0]}, {test[0]}; calculated here: {wanted}")
    with journey.step("ready before and after, the same people: the category is asked for"):
        ask(gui, "change")
        for name in ("ready_before", "ready_after"):
            gui.check(option_label(name, "nominal"))
        gui.wait_text(T("block.choose_option", option=T("option.category")))
        gui.choose(engine_text("Category that is counted"), "yes", options=["no", "yes"])
        confirm_and_run(gui, "mcnemar", {"category": "yes"},
                        "McNemar’s test: “yes” in ready_before and ready_after")
        counts, shares, test = last_tables(gui, WORKSHOP_PROJECT, "mcnemar").values()
        expect((counts[0][2], counts[1][1], counts[2][3]) ==
               (str(here["lost"]), str(here["gained"]), str(here["people"])), f"the table: {counts}")
        expect([row[1] for row in shares[:2]] == [f"{here['before']:.1f}", f"{here['after']:.1f}"],
               f"the shares: {shares}")
        expect(test[0][:2] == [str(here["gained"] + here["lost"]), "< .001"] and here["p"] < 0.001,
               f"the test: {test}")
    results = stored_results(gui, WORKSHOP_PROJECT)
    nav(gui, "nav.reports")
    report = work / "essential_methods.docx"
    save_via_dialog(gui, journey, T("reports.export_docx"), report, kind="docx",
                    contains=("sleep_hours against 7.5", f"{here['mean']:.2f}", f"{here['before']:.1f}",
                              f"{here['after']:.1f}"))
    with journey.step("the reproducibility bundle has R code with the same numbers"):
        bundle = work / "workshop_bundle.zip"
        gui.click(T("export.save.bundle"), control_type=("Button", "Text"))
        gui.file_dialog(bundle, save=True)
        gui.wait_text(bundle.name, timeout=90)
        journey.facts["r_code"] = check_bundle(bundle, {
            "one_sample": {"t": here["t"], "n": here["n"], "difference": here["mean"] - 7.5},
            "mcnemar": {"gained": here["gained"], "lost": here["lost"], "p": here["p"]}})
    with journey.step("restart the program and open the project"):
        gui.stop()
        gui.start()
        open_project(gui, WORKSHOP_PROJECT)
    with journey.step("after the restart the same results are there, and none is marked as changed"):
        nav(gui, "nav.results")
        gui.wait_text("McNemar’s test: “yes” in ready_before and ready_after", timeout=60)
        time.sleep(6)                       # they are calculated again in the background
        expect(not gui.has_text(T("results.stale")), "a result is marked as out of date")
        expect(stored_results(gui, WORKSHOP_PROJECT) == results, "a stored result changed")


def journey_sample_plan(gui: Gui, work: Path, journey: Journey) -> None:
    """D55B on the packaged program: the sample of a study is planned before
    there are any data, the number to recruit is decided with a reason, saved to
    the project and as a Word file. SciPy's non-central t distribution, called
    by this driver, says the same number of people; after a restart the plan is
    there as it was saved."""
    from math import ceil, sqrt

    from sample_planning import DESIGNS
    from scipy import stats

    def power(n: int) -> float:
        """Two groups of ``n``, a difference of half a standard deviation."""
        edge, away = stats.t.ppf(0.975, 2 * n - 2), 0.5 * sqrt(n / 2)
        return float(stats.nct.sf(edge, 2 * n - 2, away) + stats.nct.cdf(-edge, 2 * n - 2, away))

    each = next(n for n in range(5, 500) if power(n) >= 0.8)
    recruit = ceil(each / 0.85)
    journey.facts["calculated_here"] = {"each": each, "recruit": recruit, "power": power(each)}
    create_project(gui, journey, PLAN_PROJECT)
    with journey.step("Plan the sample: two groups, a difference of 5, an SD of 10"):
        gui.click(T("planner.open"), control_type="Button")
        gui.wait_text(T("planner.waiting"))
        gui.choose(T("planner.design"), T("planner.design.two_means"),
                   options=[T(f"planner.design.{key}") for key in DESIGNS])
        gui.type_into(T("planner.field.difference"), "5")
        gui.type_into(T("planner.field.sd"), "10")
        gui.type_into(T("planner.field.dropout"), "15")
        gui.click(T("planner.calculate"), control_type="Button")
        gui.wait_text(T("planner.people.equal", n=each, k=2, total=2 * each), timeout=60)
        gui.wait_text(T("planner.people.equal", n=recruit, k=2, total=2 * recruit))
        gui.shot("the answer of the planner")
    with journey.step("a plan without a reason is not kept"):
        gui.click(T("planner.save"), control_type="Button")
        gui.wait_text(T("planner.need_reason"))
        expect(not project_query(gui, PLAN_PROJECT, "SELECT id FROM events WHERE kind = 'sample_plan'"),
               "a plan without a reason was saved")
    with journey.step("the decision with its reason, saved to the project"):
        from sample_planning import SOURCES

        gui.choose(T("planner.source"), T("planner.source.study"),
                   options=[T(f"planner.source.{key}") for key in SOURCES])
        gui.type_into(T("planner.source.text"), "Two earlier courses (fictional).")
        gui.type_into(T("planner.decided"), str(2 * recruit + 8))
        gui.type_into(T("planner.reason"), PLAN_REASON)
        gui.click(T("planner.save"), control_type="Button")
        gui.wait_text(T("planner.saved"))
        (saved,), = project_query(gui, PLAN_PROJECT, "SELECT detail FROM events WHERE kind = 'sample_plan'")
        record = json.loads(saved)
        journey.facts["record"] = {"answer": record["answer"], "decision": record["decision"]}
        expect((record["answer"]["groups"], record["answer"]["recruit"]) == ([each] * 2, [recruit] * 2),
               f"the record: {record['answer']}")
        expect((record["decision"]["people"], record["decision"]["reason"]) ==
               (2 * recruit + 8, PLAN_REASON), f"the decision: {record['decision']}")
    save_via_dialog(gui, journey, T("planner.word"), work / "sample_plan.docx", kind="docx",
                    contains=(PLAN_REASON, str(2 * each), str(2 * recruit)))
    with journey.step("restart the program and open the project"):
        gui.stop()
        gui.start()
        open_project(gui, PLAN_PROJECT)
    with journey.step("after the restart the plan stands in the project, as it was saved"):
        gui.wait_text(PLAN_REASON, timeout=60)
        gui.click(T("planner.records.open"), control_type="Button")
        gui.wait_text(T("planner.people.equal", n=each, k=2, total=2 * each), timeout=60)
        (again,), = project_query(gui, PLAN_PROJECT, "SELECT detail FROM events WHERE kind = 'sample_plan'")
        expect(again == saved, "the record changed")


def r_reference(name: str, test: str) -> dict:
    """One case that R calculated (tests/reference/d55c_reference.R)."""
    results = json.loads((ROOT / "tests" / "reference" / "d55c_reference.json").read_text(
        encoding="utf-8"))["results"]
    return next(case for case in results if (case.get("name"), case["test"]) == (name, test))


def journey_category_models(gui: Gui, work: Path, journey: Journey) -> None:
    """D55C on the packaged program: a logistic regression with categorical
    predictors and a two-way ANOVA. The program waits for the event, for each
    reference category, for how to average and for the kind of the sums of
    squares. The numbers of the project and of the Word file are those that R
    calculated (glm, car, emmeans), and the figures of the file are drawn for
    its page; after a restart the results are the same."""
    from math import exp

    path = work / "handbook_study.csv"
    shutil.copy(ROOT / "examples" / path.name, path)
    variables = variable_entries(path)
    create_project(gui, journey, MODELS_PROJECT)
    open_data(gui, journey, path)
    accept_levels(gui, journey)
    model = r_reference("main", "logistic")
    with journey.step("who passed at the first attempt: event and reference categories are asked for"):
        ask(gui, "predict")
        gui.choose(T("role.outcome"), option_label("passed_first_try", "nominal"), options=variables)
        for name, level in (("faculty", "nominal"), ("course_format", "nominal"), ("study_hours", "scale")):
            gui.check(option_label(name, level))
        gui.wait_text(T("block.reference", name="faculty"))
        gui.wait_text(T("block.reference", name="course_format"))
        gui.choose(engine_text("Event: the category that is explained"), "1", options=["0", "1"])
        counts = path.read_text(encoding="utf-8")
        for name, wanted, others in (("faculty", "Business", ("Business", "Engineering", "Social sciences")),
                                     ("course_format", "on site", ("on site", "online"))):
            entries = [T("expected.row", name=one, n=counts.count(f",{one},")) for one in others]
            gui.choose(T("option.reference_of", name=name),
                       T("expected.row", name=wanted, n=counts.count(f",{wanted},")), options=entries)
        gui.choose(engine_text("Adjusted percentages of (optional)"), "faculty",
                   options=[T("role.none"), "faculty", "course_format"], current=T("role.none"))
        gui.wait_text(T("block.choose_option", option=T("option.weights")))
        averages = [engine_text("Every combination counts the same"),
                    engine_text("As often as they occur in the data")]
        gui.choose(engine_text("How the other categories are averaged"), averages[0], options=averages)
        confirm_and_run(gui, "logistic_model", {}, "Logistic regression: “1” in passed_first_try")
        tables = last_tables(gui, MODELS_PROJECT, "logistic_model")
        ratios = [row[5] for row in tables["Odds ratios of “1” in passed_first_try"][1:]]
        shares = [row[1] for row in tables["Adjusted percentages of “1” by faculty"]]
        wanted = [f"{exp(b):.2f}" for b in model["b"][1:]], [f"{100 * x:.1f}" for x in model["means"][0]["share"]]
        journey.facts["odds_ratios"], journey.facts["adjusted"] = ratios, shares
        expect((ratios, shares) == wanted, f"stored: {ratios}, {shares}; R: {wanted}")
    study = r_reference("study", "factorial")
    with journey.step("exam marks by faculty and course format: the kind of the sums of squares is asked for"):
        ask(gui, "compare")
        gui.check(option_label("exam_2", "scale"))
        gui.choose(T("role.group"), option_label("faculty", "nominal"), options=variables)
        gui.choose(T("role.group_second_optional"), option_label("course_format", "nominal"),
                   options=[T("role.none"), *variables])
        gui.wait_text(T("block.choose_option", option=T("option.squares")))
        kinds = [engine_text("Type II: each variable after the other, without the interaction"),
                 engine_text("Type III: with the interaction, every combination alike")]
        gui.choose(engine_text("Sums of squares"), kinds[1], options=kinds)
        confirm_and_run(gui, "factorial", {}, "Two-way ANOVA: exam_2 by faculty and course_format")
        rows = last_tables(gui, MODELS_PROJECT, "factorial")[
            "Two-way ANOVA of exam_2, Type III sums of squares"]
        wanted = [f"{one['f']:.2f}" for one in study["tests"] if one["type"] == "III"]
        journey.facts["f"] = [row[4] for row in rows[:3]]
        expect(journey.facts["f"] == wanted, f"stored: {rows}; R: {wanted}")
    results = stored_results(gui, MODELS_PROJECT)
    nav(gui, "nav.reports")
    report = work / "category_models.docx"
    save_via_dialog(gui, journey, T("reports.export_docx"), report, kind="docx",
                    contains=("Reference categories", "Business", "Type III", ratios[1], wanted[1]))
    with journey.step("the figures of the Word file are drawn for its page, that of the odds ratios too"):
        from docx import Document

        journey.facts["letters"] = letters_of_pictures(Document(str(report)))
        expect(journey.facts["letters"] == [10.0, 10.0],
               f"the figures have letters of {journey.facts['letters']} points")
    with journey.step("restart the program and open the project"):
        gui.stop()
        gui.start()
        open_project(gui, MODELS_PROJECT)
    with journey.step("after the restart the same results are there, and none is marked as changed"):
        nav(gui, "nav.results")
        gui.wait_text("Two-way ANOVA: exam_2 by faculty and course_format", timeout=60)
        time.sleep(6)                       # they are calculated again in the background
        expect(not gui.has_text(T("results.stale")), "a result is marked as out of date")
        expect(stored_results(gui, MODELS_PROJECT) == results, "a stored result changed")


JOURNEYS = {
    "stage36-tasks": journey_stage36_tasks,
    "stage36-charts": journey_stage36_charts,
    "stage36-groups": journey_stage36_groups,
    "project-a": journey_project_a,
    "project-b": journey_project_b,
    "import-30": journey_import_30,
    "review-120": journey_review_120,
    "responses": journey_responses,
    "blocked-design": journey_blocked_design,
    # Stage 36.5 (spec §14 journeys 5 and 6), after the journeys above so
    # that their order and the state they meet stay as they were.
    "import-cope-docx": journey_import_cope_docx,
    "import-scan-lv": journey_import_scan_lv,
    # Stage 36.7: spec §14 journeys 8 and 10 (after stage36-groups, whose
    # project stage36-report continues).
    "stage36-report": journey_stage36_report,
    "import-damaged": journey_import_damaged,
    # Stage 36.8 (#62, Part 8: installed-Windows user acceptance): spec
    # journeys F and E and the negative paths, after the 13 journeys above,
    # which run unchanged and in their order.
    "psychometrics": journey_psychometrics,
    "import-resume": journey_import_resume,
    "negative-paths": journey_negative_paths,
    # Stage 36.8 review findings K1 and K2 (#62), after the journeys above.
    "confirmations": journey_confirmations,
    "report-composition": journey_report_composition,
    # Stage 37.0b (design AC-16): the hypothesis workflow, after the 18
    # journeys above, which run unchanged and in their order.
    "stage37-hypothesis": journey_stage37_hypothesis,
    # Stage 37 (#67), after the 18 journeys above, which run unchanged.
    "export-data": journey_export_data,
    # Stage 37.3 (#69): the research library, after the 18 journeys above.
    "research-library": journey_research_library,
    # Stage 37 (#68): the normal start and the settings, after the journeys
    # above (each restores English, 100 % and the workspace as the start).
    "startup-workspace": journey_startup_workspace,
    "settings-language": journey_settings_language,
    # Stage 37 (Issue #68, review UX-3): the variable panel and repeating an
    # analysis as a new task, after the journeys above.
    "variable-picker": journey_variable_picker,
    # D42: questions with several answers, after the journeys above, which
    # run unchanged.
    "several-answers": journey_several_answers,
    # D45, D46: the questionnaire workspace and its file, after the journeys
    # above, which keep their order.
    "portable-questionnaire": journey_portable_questionnaire,
    # D50: items that the import missed, after the journeys above.
    "import-gap": journey_import_gap,
    # D51: a questionnaire in parts, and a line that is no item.
    "import-parts": journey_import_parts,
    "import-whole": journey_import_whole,
    # D53: a table without item numbers, and what became of every item.
    "import-unnumbered": journey_import_unnumbered,
    # D54: a guide becomes a profile of one's own, and the profile a report.
    "requirements-own": journey_requirements_own,
    # D55: one sample and a changed share, a planned sample, and the models with
    # categories, each with numbers from outside the program.
    "essential-methods": journey_essential_methods,
    "sample-plan": journey_sample_plan,
    "category-models": journey_category_models,
    # D56B: a questionnaire as a file for participants, and answers that come back.
    "given-out": journey_given_out,
    "care-of-answers": journey_care_of_answers,
    "questionnaire-look": journey_questionnaire_look,
}


def probe(gui: Gui) -> None:
    """Dump what UI Automation exposes on the main screens (diagnosis)."""
    gui.dump("home")
    for key in ("nav.data", "nav.questionnaires", "nav.analyze", "nav.home"):
        with contextlib.suppress(Exception):
            gui.click(T(key), control_type=("Button", "Text"), timeout=8)
            gui.dump(key)
            gui.shot(key)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("exe", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--only", nargs="*", choices=sorted(JOURNEYS) + sorted(INSTALLED_JOURNEYS))
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--real-data", action="store_true",
                        help="use the real per-user data folder (installed application)")
    args = parser.parse_args(argv)
    journeys = {**JOURNEYS, **INSTALLED_JOURNEYS}
    if os.name != "nt":
        print("The packaged GUI journeys run on Windows only.")
        return 2
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    # resolve(): the long form of the folder. TEMP on the runner is an 8.3
    # short path (RUNNER~1) while the Save dialog returns the long one.
    work = Path(tempfile.mkdtemp(prefix="sra-e2e-files-")).resolve()
    data = Path(tempfile.mkdtemp(prefix="sra-e2e-data-"))
    preferences = Path.home() / ".statistical_research_assistant" / "preferences.json"
    with contextlib.suppress(OSError):
        preferences.unlink()        # default (English) preferences
    if args.real_data:
        # The installed program's own settings file (Stage 37): English, 100 %
        # and the workspace at start; its other settings are kept.
        with contextlib.suppress(Exception):
            from user_settings import UserSettings

            real = Path(os.environ["LOCALAPPDATA"]) / "StatisticalResearchAssistant" / "settings.json"
            if real.is_file():
                UserSettings.load(real, migrate=False).update(
                    language="en", text_scale=100, start_interface="workspace")
    gui = Gui(args.exe.resolve(), data, out, real_data=args.real_data)
    report = {"exe": str(args.exe), "journeys": []}
    started = time.monotonic()
    try:
        selected = args.only or list(JOURNEYS)
        if selected[0] not in STARTS_ITSELF:
            gui.start()
        if args.probe:
            probe(gui)
        for name in selected:
            journey = Journey(name, gui)
            outcome = {"journey": name, "ok": False}
            with gui.record(name):
                try:
                    if name not in STARTS_ITSELF and not gui.running():
                        gui.start()
                    journeys[name](gui, work, journey)
                    outcome["ok"] = True
                except Exception as error:
                    outcome["error"] = f"{type(error).__name__}: {error}"
                    with contextlib.suppress(Exception):
                        gui.print_app_log()
                    with contextlib.suppress(Exception):
                        gui.recover()
            outcome.update(steps=journey.steps, facts=journey.facts)
            report["journeys"].append(outcome)
            print(("ok   " if outcome["ok"] else "FAIL ") + name,
                  outcome.get("error", ""), flush=True)
            for entry in journey.steps:
                print(f"     {'ok ' if entry['ok'] else 'FAIL'} {entry['step']} "
                      f"({entry['seconds']} s){'  ' + entry['error'] if not entry['ok'] else ''}",
                      flush=True)
    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
        print("FAIL startup:", report["error"], flush=True)
        with contextlib.suppress(Exception):
            gui.dump("startup-failure")
    finally:
        gui.stop()
    report["seconds"] = round(time.monotonic() - started, 1)
    report["ok"] = bool(report["journeys"]) and all(j["ok"] for j in report["journeys"]) \
        and "error" not in report
    # Evidence for the window guard (window_guard.py): each time the program
    # had to show its own still-hidden window, its startup log says so.
    report["window_guard"] = window_guard_events(out / "app-logs" / "startup.log")
    print(f"window guard: {len(report['window_guard'])} intervention(s)"
          + "".join(f"\n  {event}" for event in report["window_guard"]), flush=True)
    # The driver's side (Gui.keep_in_front): each time a window of another
    # program was in front of the program where a click or typing was due.
    report["front_events"] = gui.front_events
    print(f"another program in front: {len(gui.front_events)} time(s)"
          + "".join(f"\n  {event}" for event in gui.front_events), flush=True)
    # SAI Phase 6 (D20): the Windows startup phases, read from the same log.
    report["startup_timings"] = startup_timings(out / "app-logs" / "startup.log")
    timings = report["startup_timings"]
    print(f"startup: {len(timings['starts'])} start(s); workspace or classic shown at "
          + ", ".join(str(start.get("interface_ready")) for start in timings["starts"])
          + " s; first open of the classic interface: "
          + (", ".join(f"{event.get('seconds')} s ({event.get('outcome')})"
                       for event in timings["classic_interface"]) or "none"), flush=True)
    (out / "gui-e2e-result.json").write_text(json.dumps(report, indent=1, ensure_ascii=False),
                                             encoding="utf-8")
    for name in ("ancova_report.txt", "combined_report.txt", "pilot_responses.csv",
                 "psychometrics_report.txt"):
        with contextlib.suppress(OSError):
            shutil.copy(work / name, out / name)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
