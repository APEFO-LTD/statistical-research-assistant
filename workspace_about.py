"""About SAI (Phase 2): one dialog, opened from Help and Settings → Updates.

What the dialog shows comes from ``app_identity`` and ``build_info.json``
and nothing else: a source checkout shows its source version and channel, a
distributed build says whether it is signed (never claimed when it is not),
and no update is announced here (the update dialog checks). It follows the
brand specification (docs/product/sai/sai_brand_identity_and_migration.md
§4): at most 560 px wide and scrolling inside, the keyboard focus starts on
Close, Esc closes it, every value can be selected, and "Copy diagnostics
info" copies the build and system lines for an issue report. The copied
text holds no file path, project, name or research data.

Every link was checked live on 2026-12-21 (the website, and the public
repository's releases, issues and licence pages).
"""

from __future__ import annotations

import platform
import sys
from pathlib import Path

import flet as ft

import app_identity
import workspace_components as wc
import workspace_tokens as tk

WIDTH = 560

# (label key, or None for the site's own name; url; data)
LINKS = (
    (None, app_identity.WEBSITE, "about-link-website"),
    ("help.about.changelog", app_identity.RELEASES_URL, "about-link-changelog"),
    ("help.about.issue", app_identity.ISSUES_URL, "about-link-issue"),
    ("help.about.license", app_identity.LICENSE_URL, "about-link-license"),
)


def _flet_version() -> str:
    try:
        from importlib.metadata import version

        return version("flet")
    except Exception:                       # pragma: no cover - depends on the install
        return "unknown"


def diagnostics(language: str, build: app_identity.BuildInfo | None = None) -> str:
    """The lines "Copy diagnostics info" copies, in English for support."""
    import update_ui
    from project_store import SCHEMA_VERSION

    build = build or app_identity.build_info()
    lines = [app_identity.DISPLAY_NAME, *update_ui.version_lines("en", build),
             f"Project format: {SCHEMA_VERSION}",
             f"Interface language: {language}",
             f"System: {platform.system()} {platform.release()} ({platform.version()}, "
             f"{platform.machine()})",
             f"Python {platform.python_version()} · Flet {_flet_version()}"]
    if getattr(sys, "frozen", False):
        lines.append("Packaged build")
    return "\n".join(lines)


def content(app) -> list[ft.Control]:
    """The dialog's body (also what the tests read)."""
    import update_ui
    from project_store import SCHEMA_VERSION

    ui = app.ui
    build = app_identity.build_info()
    mark = app_identity.mark_png(256)
    names = ft.Column(
        [wc.text(ui, app_identity.display_name(ui.language), tk.TYPE_TITLE_S, selectable=True,
                 data="about-name"),
         wc.text(ui, ui.t("help.about.tagline"), color=ui.p.text_secondary, selectable=True,
                 data="about-tagline")],
        spacing=tk.SPACE_1, expand=True)
    heading = ft.Row(
        ([ft.Image(src=mark, width=56, height=56, data="about-mark",
                   semantics_label=app_identity.display_name(ui.language))] if mark else [])
        + [names],
        spacing=tk.SPACE_4, vertical_alignment=ft.CrossAxisAlignment.CENTER)
    lines = update_ui.version_lines(app.session.language, build)
    lines.append(ui.t("help.about.format", format=SCHEMA_VERSION))
    details = ft.Column([wc.text(ui, line, selectable=True, data="about-build")
                         for line in lines], spacing=2)
    links = []
    for key, url, data in LINKS:
        label = ui.t(key) if key else url.split("//", 1)[-1]
        # The client opens the link inside the click (Flet 1.1 has no
        # Page.launch_url).
        links.append(wc.button(ui, label, action=ft.OpenUrl(url), kind="quiet",
                               icon=ft.Icons.OPEN_IN_NEW,
                               tooltip=ui.t("help.about.site_tip", url=url), data=data))
    return [
        heading,
        wc.text(ui, ui.t("help.about.description"), selectable=True, data="about-description"),
        ft.Divider(height=1, color=ui.p.border),
        details,
        wc.text(ui, ui.t("help.about.developer", developer=app_identity.DEVELOPER),
                selectable=True, data="about-developer"),
        wc.text(ui, f"{app_identity.COPYRIGHT} · {app_identity.LICENSE_NAME}",
                selectable=True, data="about-notice"),
        ft.Divider(height=1, color=ui.p.border),
        wc.text(ui, ui.t("help.about.responsibility"), selectable=True,
                data="about-responsibility"),
        wc.caption(ui, ui.t("help.about.former", former=app_identity.FORMER_NAME),
                   data="about-former"),
        ft.Row(links, wrap=True, spacing=tk.SPACE_1, data="about-links"),
    ]


def open_about(app, e=None) -> ft.AlertDialog:
    """Show About SAI; Close has the focus and Esc closes it (not modal)."""
    import update_ui

    ui = app.ui
    language = app.session.language

    def close(e=None):
        app.page.pop_dialog()

    def copied(e=None):
        app.status(ui.t("help.about.copied"), "success")

    def check(e=None):
        app.page.pop_dialog()
        update_ui.open_dialog(app.page, Path(__file__).resolve().parent, language)

    # scrollable: the title and body scroll inside the window (175 % text,
    # small windows) while the actions stay in view; the body is only as
    # tall as its content.
    dialog = ft.AlertDialog(
        modal=False, scrollable=True,
        title=wc.heading(ui, ui.t("help.about"), tk.TYPE_TITLE_S, data="about-title"),
        content=ft.Container(
            ft.Column(content(app), spacing=tk.SPACE_3, tight=True),
            width=min(WIDTH, app.content_width)),
        actions=[
            wc.button(ui, update_ui.t(language, "check"), check, kind="quiet",
                      icon=ft.Icons.SYSTEM_UPDATE_ALT, data="about-check"),
            wc.button(ui, ui.t("help.about.copy"), copied, kind="quiet",
                      action=ft.CopyToClipboard(diagnostics(language)),
                      icon=ft.Icons.CONTENT_COPY, data="about-copy"),
            wc.button(ui, ui.t("common.close"), close, kind="primary", autofocus=True,
                      data="about-close"),
        ],
        semantics_label=ui.t("help.about"), data="about-dialog")
    app.page.show_dialog(dialog)
    return dialog
