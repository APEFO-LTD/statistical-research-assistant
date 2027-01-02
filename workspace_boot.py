"""The normal start (SAI Phase 6): the research workspace, without importing
or building the classic interface first.

``app.py`` imports this module, in a background thread behind the splash,
when the research workspace is the start interface; ``research_app`` (the
classic interface, with SciPy, statsmodels and matplotlib imported at its
top) is imported and built the first time the researcher opens the classic
interface, beside the workspace, and connected to it as before (Stage 37:
one dataset and one language for both). A researcher who chose the classic
interface as the start interface starts with ``research_app``, as before.

Nothing else changes: the workspace imports a statistical library when an
analysis needs it, the same functions compute the same numbers.
"""

from __future__ import annotations

import asyncio
import importlib
from pathlib import Path
import time

import flet as ft

import app_identity
from project_store import project_data_root
from startup_diagnostics import survey_data_root, write_event
from workspace_shell import ClassicBridge, WorkspaceApp

ROOT = Path(__file__).resolve().parent


class LazyClassic:
    """Builds the classic interface the first time it is opened."""

    def __init__(self, page: ft.Page, import_classic=None):
        self.page = page
        self.app: WorkspaceApp | None = None
        self.import_classic = import_classic or (lambda: importlib.import_module("research_app"))
        self._lock: asyncio.Lock | None = None

    async def load(self) -> bool:
        """Import and build the classic interface; True once it is built.
        On a failure the workspace stays as it was, the status line says so
        and startup.log keeps the reason."""
        app = self.app
        if self._lock is None:
            self._lock = asyncio.Lock()
        async with self._lock:
            if app.bridge.load_classic is None:
                return True                      # built by an earlier click
            app.status(app.ui.t("classic.loading"))
            started = time.perf_counter()
            try:
                classic = await asyncio.to_thread(self.import_classic)
                await classic.main(self.page, workspace=app)
            except Exception as error:
                write_event({"event": "classic_interface", "outcome": "failed",
                             "error": f"{type(error).__name__}: {error}"[:2000]})
                app.status(app.ui.t("classic.failed"), "danger")
                return False
            write_event({"event": "classic_interface", "outcome": "ok",
                         "seconds": round(time.perf_counter() - started, 3)})
            app.status("")                       # not left on the workspace's status line
            return True

    def return_to_classic(self):
        """Never called: WorkspaceApp.return_to_classic loads the classic
        interface first, which puts its own function here."""

    def open_classic(self, screen: str):
        self.page.run_task(self._open_classic, screen)

    async def _open_classic(self, screen: str):
        if await self.load():
            self.app.bridge.open_classic(screen)


def build(page: ft.Page, *, import_classic=None) -> WorkspaceApp:
    """The workspace on ``page``, connected to a classic interface built on
    first use."""
    page.title = app_identity.DISPLAY_NAME
    # The launcher restores the saved window (window_state); only a page
    # opened without it gets the default size.
    if not getattr(page.window, "width", None):
        page.window.width = 1200
        page.window.height = 720
    page.window.resizable = True
    page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    page.padding = 0
    classic = LazyClassic(page, import_classic)
    app = WorkspaceApp(page, bridge=ClassicBridge(
        return_to_classic=classic.return_to_classic, open_classic=classic.open_classic,
        load_classic=classic.load,
        survey_root=survey_data_root(ROOT), project_root=project_data_root(ROOT),
    ))
    classic.app = app
    return app


async def main(page: ft.Page, startup=None) -> WorkspaceApp:
    """Replace the launcher's splash with the research workspace."""
    app = build(page)
    if startup is not None:
        startup.mark("interface_built")
    app.mount()
    if startup is not None:
        startup.mark("interface_shown")
        startup.mark("workspace_shown")
    return app
