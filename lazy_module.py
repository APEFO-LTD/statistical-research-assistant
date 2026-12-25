"""A module imported when one of its names is first used (SAI Phase 6).

``runs = OnFirstUse("analysis_runs")`` stands for the module: ``runs.run_alpha``
imports it the first time and is then the module's own function. The
workspace uses it for the modules that import SciPy, statsmodels and
matplotlib, which the start screen does not need. Nothing is copied: every
name is looked up on the module when it is used, so the same functions run
(and a test that patches the module patches what is called).
"""

from __future__ import annotations

import importlib


class OnFirstUse:
    def __init__(self, name: str):
        self._name = name

    def __getattr__(self, attr: str):
        if attr.startswith("__"):           # introspection and copying, not the module's names
            raise AttributeError(attr)
        return getattr(importlib.import_module(self._name), attr)

    def __repr__(self) -> str:
        return f"<module {self._name!r}, imported on first use>"
