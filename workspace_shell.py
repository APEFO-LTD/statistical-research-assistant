"""Stage 33 research workspace: shell, navigation and the Home/Data pages.

``WorkspaceApp`` owns the window chrome (collapsible sidebar, context bar,
status line), keyboard shortcuts, theme and language, the file pickers and
the session. Pages are small classes with a ``build()`` method; Analyze,
Results and Reports live in ``workspace_analyze``; Questionnaires and the
scientific import workspace in ``workspace_questionnaires``.

The workspace runs standalone (``python workspace_app.py``) or inside the
classic application through a :class:`ClassicBridge`, which shares the
dataset, survey storage and language with the classic screens. Since Stage
37 (issue #68) it is the normal start of the program; the classic interface
stays one click away (sidebar, Help, Settings) and can be chosen as the
start interface. The researcher's settings (language, theme, accent, text
size, density, typeface, window, sidebar, last page) are kept in one file
(``user_settings``); the Settings page is ``workspace_settings``.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Awaitable, Callable
import weakref

import flet as ft
import pandas as pd

import app_identity
import research_handbook as rh
import workspace_about
import workspace_handbook
import user_settings as us
import workspace_tokens as tk
import workspace_components as wc
from workspace_panes import Panes
from workspace_state import LEVELS, ResearchSession
from workspace_text import PREPARED_SUFFIX, count_text, source_name

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"
# Sample datasets: (file in examples/, text key of its label).
SAMPLES = (
    ("sample_scale.csv", "sample.scale"),
    ("sample_survey.csv", "sample.survey"),
    ("sample_three_groups.csv", "sample.three_groups"),
    ("sample_paired.csv", "sample.paired"),
    ("sample_repeated.csv", "sample.repeated"),
    ("sample_categorical.csv", "sample.categorical"),
    ("sample_regression.csv", "sample.regression"),
    ("sample_logistic.csv", "sample.logistic"),
    ("sample_ancova.csv", "sample.ancova"),
    ("sample_ancova_interaction.csv", "sample.ancova_interaction"),
    ("sample_omega_bootstrap.csv", "sample.omega_bootstrap"),
    ("sample_factor.csv", "sample.factor"),
    # The study of the Research Handbook's tutorials (D29).
    ("handbook_study.csv", "sample.handbook"),
    # Questions with several answers (D42): each kind of table that has them.
    ("sample_students.csv", "sample.students"),
    ("sample_volunteering.sav", "sample.volunteering"),
    ("sample_customers.csv", "sample.customers"),
    # The essential methods (D55): every count in it can be checked by hand.
    ("sample_workshop.csv", "sample.workshop"),
)
AREAS = ("home", "data", "questionnaires", "analyze", "results", "reports")
# SAI Phase 4 (D17): the keys of Guided, Standard and Expert (us.PRESENTATIONS).
PRESENTATION_KEYS = ("Alt+1", "Alt+2", "Alt+3")
# How long a scroll waits at most for the window to lay out a change (docs D51).
LAYOUT_LIMIT = 5.0
# Pages with a sidebar name (the last page offered on Home is named by it).
_NAV_KEYS = {f"nav.{key}" for key in AREAS + ("project", "settings", "help")}
_ACTIVE: "weakref.ReferenceType[WorkspaceApp] | None" = None


def active_app() -> "WorkspaceApp | None":
    """The workspace most recently mounted in this process (tests, diagnostics)."""
    return _ACTIVE() if _ACTIVE is not None else None
DATA_EXTENSIONS = ["csv", "tsv", "xlsx", "xlsm", "sav", "zsav"]
DOCUMENT_EXTENSIONS = ["pdf", "docx", "doc"]


@dataclass
class ClassicBridge:
    """Connections to the classic application (all optional)."""

    current_dataset: Callable[[], tuple[pd.DataFrame | None, str]] | None = None
    adopt_dataset: Callable[[pd.DataFrame, str], Awaitable[None]] | None = None
    return_to_classic: Callable[[], None] | None = None
    open_classic: Callable[[str], None] | None = None
    survey_root: Path | None = None
    project_root: Path | None = None
    store_language: Callable[[str], None] | None = None
    preparation: Callable[[], tuple[ft.Control, Callable]] | None = None
    # SAI Phase 6: the normal start shows the workspace without the classic
    # interface (workspace_boot); this builds it the first time it is opened
    # and fills in the connections above. True once it is built.
    load_classic: Callable[[], Awaitable[bool]] | None = None


def workspace_settings_path() -> Path:
    """Where versions before Stage 37 kept the workspace's accent colour
    (beside the classic preferences file). Only read, once, when the settings
    file (``user_settings``) is made; never written again."""
    from app_preferences import preferences_path

    return preferences_path().parent / "workspace.json"


def load_workspace_settings() -> dict:
    """The old workspace.json (only read; see ``workspace_settings_path``)."""
    import json

    try:
        data = json.loads(workspace_settings_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _cell(value) -> str:
    """Display form of a data cell: blank for missing, 4 instead of 4.0."""
    if pd.isna(value):
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _level_options(ui: wc.Ui) -> list[tuple[str, str]]:
    return [(level, ui.t(f"level.{level}")) for level in LEVELS]


class WorkspaceApp:
    """The Stage 33 shell. ``mount()`` shows it on ``page``."""

    def __init__(self, page: ft.Page, *, bridge: ClassicBridge | None = None,
                 session: ResearchSession | None = None, language: str | None = None,
                 corners: str | None = None, survey_root: Path | None = None,
                 project_root: Path | None = None,
                 settings: "us.UserSettings | None" = None):
        """``language`` and ``corners`` apply only when the settings file holds
        none (a fresh installation): the researcher's saved choice wins."""
        from project_session import ProjectBinding

        self.page = page
        self.bridge = bridge or ClassicBridge()
        self.session = session or ResearchSession(language=language or "en",
                                                  corners=corners or "windows")
        self.survey_root = Path(survey_root or self.bridge.survey_root or (ROOT / "data" / "surveys"))
        self.project_root = Path(project_root or self.bridge.project_root
                                 or (self.survey_root.parent / "projects"))
        # Saves every change of the session into the open project; subscribed
        # before the chrome so the context bar shows the saved state.
        # D54: own requirement profiles, beside the projects and questionnaires.
        self.requirement_root = self.project_root.parent / "requirements"
        self.projects = ProjectBinding(self.session, self.project_root)
        self.projects.survey_root = self.survey_root
        self.page_preview = None        # page_preview.Preview, once a preview was opened
        # Before an in-app update closes the program, close the open project.
        import update_ui

        update_ui.register_before_exit(self.close_project_for_update)
        self._shown_project_message = None
        # Optional local researcher profile (beside the projects folder).
        from researcher_profile import load_profile, profile_path

        self.profile_path = profile_path(self.project_root.parent)
        self.profile = load_profile(self.profile_path)
        # Stage 37 (#68): one settings file beside the projects folder; the
        # first start of this version copies the older files' values into it
        # (D1: the language no longer depends on a researcher profile).
        if settings is None:
            from app_preferences import preferences_path

            settings = us.UserSettings.load(
                us.path_for(self.project_root.parent),
                legacy=us.LegacySources(preferences_path(), workspace_settings_path(),
                                        self.profile_path))
        self.settings = settings
        self.panes = Panes(self)                # the edges that can be moved (docs D53)
        if settings.is_set("language"):
            # A language this version does not know is shown as English and
            # kept in the file; Russian is kept and shown.
            self.session.language = settings.get("language")
        if settings.is_set("corners"):
            self.session.corners = settings.get("corners")
        self.session.accent = settings.get("accent")
        self.theme_choice = settings.get("theme")          # light | dark | system
        self.session.theme = self._resolved_theme()
        self.text_scale = settings.get("text_scale")       # per cent
        self.density = settings.get("density")
        self.typeface = settings.get("typeface")
        # SAI Phase 4 (D17): Guided, Standard or Expert (set_presentation).
        self.presentation = settings.get("presentation")
        tk.apply_density(self.density)
        self.area = "home"
        self.route = "home"          # sub-route (e.g. "import" under questionnaires)
        # Narrow windows start with the icon rail; the user's toggle wins, also
        # at the next start (D2).
        stored = settings.get("sidebar_expanded")
        self.sidebar_expanded = (stored if stored is not None else
                                 int(getattr(page, "width", None) or 1280) >= tk.BREAKPOINT_NARROW)
        # Where the researcher was when the program last closed (Home offers it).
        self.last_place = (settings.get("last_project"), settings.get("last_route"))
        # Stage 37: and the research task and result on screen then.
        self.last_work = (settings.get("last_task"), settings.get("last_result"))
        self._place_written = None
        self._focus_target: str | None = None
        self._hosted_ids: set[int] = set()      # hosted controls on screen (Issue #80)
        self._scrolls = 0              # how often a control was scrolled to; the last one counts
        # What tells that the window has laid out a change (docs D51): a strip
        # without a colour, one pixel wide, above the page. Every time it gets
        # another height, and the window reports it once it is laid out.
        self._strip = ft.Container(width=1, height=1, size_change_interval=0,
                                   on_size_change=self._strip_laid_out, data="workspace-strip")
        self._awaited: dict[int, asyncio.Event] = {}      # by the height of the strip
        self._page_epoch = 0
        self.pages: dict[str, object] = {}
        self.root: ft.Control | None = None
        self.status_text: ft.Text | None = None
        self.status_bar: ft.Container | None = None
        self.status_icon: ft.Icon | None = None
        # The page sits in a list so that Flet's keyed list reconciliation
        # applies (a single `content` field is always replaced wholesale).
        self._page_stack = ft.Column(expand=True, spacing=0)
        self.content_host = ft.Container(self._page_stack, expand=True)
        self._page_frame = ft.Container(self.content_host, expand=True)
        self.sidebar_host = ft.Container()
        self.context_host = ft.Container()
        # SAI (D29): the Research Handbook beside the page, when it is open.
        self.pane_host = ft.Container(visible=False)
        self._classic_seen = None      # id() of the classic dataframe last exchanged
        self._handed_over = None       # id() of the workspace dataframe last handed over
        self._rendered_width, self._rendered_low = None, False
        self._pane_state = None        # what the Handbook beside the page was built from
        self.last_folder: str | None = None   # the next save dialog opens here
        self.question_draft = ""      # research question without a project
        self._install_services()
        from workspace_analyze import AnalyzePage, ReportsPage, ResultsPage
        from workspace_charts import ChartStudioPage
        from workspace_library import LibraryPage
        from workspace_planner import PlannerPage
        from workspace_projects import ProjectHub, ProjectPage
        from workspace_builder import QuestionnairesPage
        from workspace_questionnaires import ImportPage
        from workspace_requirements_page import RequirementsPage
        from workspace_review import ReviewPage
        from workspace_settings import SettingsPage

        self.hub = ProjectHub(self)
        from workspace_palette import CommandPalette

        self.palette = CommandPalette(self)      # Ctrl+K (SAI Phase 4, D17)

        self.pages = {
            "home": HomePage(self), "project": ProjectPage(self), "data": DataPage(self),
            "questionnaires": QuestionnairesPage(self), "import": ImportPage(self),
            "analyze": AnalyzePage(self), "results": ResultsPage(self),
            "reports": ReportsPage(self), "settings": SettingsPage(self),
            "help": HelpPage(self), "charts": ChartStudioPage(self),
            # Stage 37.3: the project's research library (from the Project page).
            "library": LibraryPage(self),
            # SAI Phase 5 (D19): a supervisor's review of a project package.
            "review": ReviewPage(self),
            # SAI (D29): the Research Handbook (from Help and every page).
            "handbook": workspace_handbook.HandbookPage(self),
            # SAI (D54): requirements from the researcher's own documents (from Reports).
            "requirements": RequirementsPage(self),
            # docs D55B: how many people a study needs (from Home and Project).
            "planner": PlannerPage(self),
        }
        self.session.subscribe(self._on_session_change)
        from survey_storage import get_survey

        self.session.questionnaire_loader = lambda survey_id: get_survey(self.survey_root,
                                                                         survey_id)

    # ------------------------------------------------------------ context
    @property
    def ui(self) -> wc.Ui:
        return wc.Ui(tk.palette(self.session.theme, self.session.accent), self.session.language,
                     self.session.corners, text_scale=self.text_scale / 100,
                     typeface=self.typeface, redraw=self.render)

    def t(self, key: str, **values) -> str:
        return self.ui.t(key, **values)

    @property
    def pane_width(self) -> int:
        """The width the Handbook takes beside the page (0: not shown)."""
        handbook = self.pages.get("handbook")
        return handbook.PANE_WIDTH if handbook is not None and handbook.pane_shown() else 0

    @property
    def free_width(self) -> int:
        """The window's width without the Handbook beside the page: what a
        page lays itself out for."""
        return int(getattr(self.page, "width", None) or 1280) - self.pane_width

    @property
    def content_width(self) -> int:
        sidebar = tk.SIDEBAR_EXPANDED if self.sidebar_expanded else tk.SIDEBAR_COLLAPSED
        return max(360, self.free_width - sidebar - 2 * tk.SPACE_6)

    @property
    def low(self) -> bool:
        """Too low a window for a page to scroll in parts (docs D45)."""
        return int(getattr(self.page, "height", None) or 900) < tk.LOW_WINDOW

    @property
    def compact(self) -> bool:
        return self.free_width < tk.BREAKPOINT_COMPACT

    def constrained(self, content: ft.Control, max_width: int | None = None, *,
                    wide: bool = False) -> ft.Control:
        """A page at the width its kind of work needs (docs D45): text and
        forms at a width that reads well, ``wide`` for tables, results and
        lists, which use the window. Every page starts at the same left edge,
        so that its title does not jump from page to page."""
        limit = tk.WIDE_MAX_WIDTH if wide else max_width or tk.CONTENT_MAX_WIDTH
        return ft.Row([ft.Container(content, width=min(limit, self.content_width))],
                      alignment=ft.MainAxisAlignment.START)

    # ------------------------------------------------------------- pickers
    def close_project_for_update(self) -> None:
        """Release the open project (its lock) before an in-app update."""
        self.projects.close(clear=False)

    def _install_services(self):
        self.data_picker = ft.FilePicker(on_result=self._on_data_picked)
        self.document_picker = ft.FilePicker(on_result=self._on_document_picked)
        self.save_picker = ft.FilePicker()
        self.questionnaire_picker = ft.FilePicker(on_result=self._on_questionnaire_picked)
        self.responses_picker = ft.FilePicker(on_result=self._on_responses_picked)
        self.key_picker = ft.FilePicker(on_result=self._on_key_picked)
        self.theme_picker = ft.FilePicker(on_result=self._on_theme_picked)
        self.logo_picker = ft.FilePicker(on_result=self._on_logo_picked)
        self.background_picker = ft.FilePicker(on_result=self._on_background_picked)
        for picker in (self.data_picker, self.document_picker, self.questionnaire_picker,
                       self.responses_picker, self.key_picker, self.theme_picker, self.logo_picker,
                       self.background_picker, self.save_picker):
            self.page.services.append(picker)
        web = bool(getattr(self.page, "web", False))
        self.open_data_action = ft.PickFiles(
            self.data_picker, allow_multiple=False, file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=DATA_EXTENSIONS, with_data=web)
        self.open_document_action = ft.PickFiles(
            self.document_picker, allow_multiple=False, file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=DOCUMENT_EXTENSIONS, with_data=web)
        self.open_questionnaire_action = ft.PickFiles(
            self.questionnaire_picker, allow_multiple=False,
            file_type=ft.FilePickerFileType.CUSTOM, allowed_extensions=["json"], with_data=web)
        # Files of answers are known by what is in them: on the way a mail or a
        # phone may have given them another name.
        self.open_responses_action = ft.PickFiles(
            self.responses_picker, allow_multiple=True, file_type=ft.FilePickerFileType.ANY,
            with_data=web)
        self.open_key_action = ft.PickFiles(
            self.key_picker, allow_multiple=False, file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json"], with_data=web)
        self.open_theme_action = ft.PickFiles(
            self.theme_picker, allow_multiple=False, file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json"], with_data=web)
        self.open_picture_actions = {
            place: ft.PickFiles(picker, allow_multiple=False, file_type=ft.FilePickerFileType.CUSTOM,
                                allowed_extensions=["png", "jpg", "jpeg", "webp"], with_data=web)
            for place, picker in (("logo", self.logo_picker), ("background", self.background_picker))}

    async def _on_responses_picked(self, e):
        if files := getattr(e, "files", None):
            await self.pages["questionnaires"].given_out.files_picked(files)

    async def _on_key_picked(self, e):
        if files := getattr(e, "files", None):
            self.pages["questionnaires"].given_out.key_picked(files[0])

    def _look_view(self):
        """The view Appearance that is on the page: of a version or of the draft."""
        page = self.pages["questionnaires"]
        return page.given_out.look if page.given_out.survey_id else page.look

    async def _on_theme_picked(self, e):
        if files := getattr(e, "files", None):
            self._look_view().theme_picked(files[0])

    async def _on_logo_picked(self, e):
        await self._on_picture_picked(e, "logo")

    async def _on_background_picked(self, e):
        await self._on_picture_picked(e, "background")

    async def _on_picture_picked(self, e, place: str):
        if files := getattr(e, "files", None):
            await self._look_view().picture_picked(files[0], place)

    async def _on_questionnaire_picked(self, e):
        files = getattr(e, "files", None)
        if files:
            self.navigate("questionnaires")
            self.pages["questionnaires"].files.open_picked(files[0])

    async def _on_data_picked(self, e):
        await self.import_files(getattr(e, "files", None))

    async def _on_document_picked(self, e):
        files = getattr(e, "files", None)
        if files:
            self.navigate("import")
            await self.pages["import"].open_files(files)

    async def open_data_dialog(self, e=None):
        """Keyboard path (Ctrl+O): Python-side picker call."""
        try:
            files = await self.data_picker.pick_files(
                allow_multiple=False, file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=DATA_EXTENSIONS,
                with_data=bool(getattr(self.page, "web", False)))
        except Exception as error:  # pragma: no cover - client dependent
            self.status(self.t("data.load_failed", error=error), "danger")
            return
        await self.import_files(files)

    async def save_dialog(self, title: str, file_name: str, extension: str) -> str | None:
        return await self.save_picker.save_file(
            dialog_title=title, file_name=file_name, initial_directory=self.last_folder,
            file_type=ft.FilePickerFileType.CUSTOM, allowed_extensions=[extension])

    async def save_file(self, title: str, file_name: str, extension: str, writer, *,
                        announce=None):
        """Ask where to save, write there and say what happened.

        ``writer(path)`` writes the file (in a worker thread) and may return
        the path it wrote. The outcome (cancelled, saved with the full path
        of the verified file, or an actionable explanation) is shown in the
        status bar and returned for the page to show next to the action;
        ``announce(path)`` may word the success message.
        """
        import workspace_files as wf

        since = wf.now()
        try:
            chosen = await self.save_dialog(title, file_name, extension)
        except Exception as error:  # pragma: no cover - client dependent
            outcome = wf.SaveOutcome(None, self.t("save.dialog_failed", reason=str(error)
                                                  or type(error).__name__), "danger")
            self.status(outcome.message, outcome.tone)
            return outcome
        if not chosen:
            outcome = wf.SaveOutcome(None, self.t("save.cancelled"), "info")
            self.status(outcome.message, outcome.tone)
            return outcome
        typed = Path(str(chosen)).expanduser()
        path = wf.with_extension(typed, extension)
        try:
            written = await asyncio.to_thread(wf.write_verified, path, writer)
        except Exception as error:
            outcome = wf.SaveOutcome(None, wf.explain(error, path, self.t), "danger")
        else:
            wf.remove_placeholder(typed, written, since)
            self.last_folder = str(written.parent)
            outcome = wf.SaveOutcome(
                written, announce(written) if announce else self.t("save.saved", path=written),
                "success")
        self.status(outcome.message, outcome.tone)
        return outcome

    # ------------------------------------------------------------ datasets
    async def import_files(self, files) -> bool:
        from import_workflow import import_picked_files

        async def from_bytes(data: bytes, name: str) -> bool:
            with TemporaryDirectory(prefix="workspace-import-") as temporary:
                path = Path(temporary) / Path(name).name
                path.write_bytes(data)
                return await self.load_path(str(path), display_name=name, remember=False,
                                            origin="upload")

        result = await import_picked_files(files, import_path=self.load_path,
                                           import_bytes=from_bytes)
        if not result.successful and not result.cancelled:
            self.status(result.message, "danger")
        return result.successful

    async def load_path(self, path: str, *, display_name: str | None = None,
                        options=None, remember: bool = True, origin: str | None = None) -> bool:
        from data_loader import ImportOptions, load_dataset_with_report

        try:
            df, report = await asyncio.to_thread(
                load_dataset_with_report, path, options or ImportOptions())
            self.session.set_dataset(df, display_name or Path(path).name, report=report,
                                     path=path if remember else None,
                                     origin=origin or ("file" if remember else "copy"))
        except Exception as error:
            self.status(self.t("data.load_failed", error=error), "danger")
            return False
        if remember:
            self._remember_file(path)
        self.status(self.t("data.loaded", name=self.session.source_name), "success")
        self.navigate("data")
        return True

    async def load_sample(self, name: str) -> bool:
        return await self.load_path(str(EXAMPLES / name), remember=False, origin="sample")

    def _remember_file(self, path: str):
        try:
            from app_preferences import AppPreferences, remember_file

            known = AppPreferences(recent_files=tuple(self.settings.get("recent_files")))
            self.settings.update(recent_files=list(remember_file(known, path).recent_files))
        except Exception:
            pass  # recent files are a convenience; never block an import

    def recent_files(self) -> list[str]:
        try:
            return [p for p in self.settings.get("recent_files") if Path(p).is_file()]
        except Exception:
            return []

    def adopt_classic_dataset(self):
        """On entry, take the classic dataset if it changed since last time."""
        if self.bridge.current_dataset is None:
            return
        df, name = self.bridge.current_dataset()
        if df is None or df.columns.empty or id(df) == self._classic_seen:
            return
        self._classic_seen = id(df)
        self.session.set_dataset(df.copy(deep=True), name or "Classic dataset", origin="classic")
        self._handed_over = id(self.session.df)

    async def hand_dataset_to_classic(self):
        """On exit, give the classic interface a dataset loaded here."""
        if self.bridge.adopt_dataset is None or not self.session.has_data:
            return
        if id(self.session.df) == self._handed_over:
            return
        await self.bridge.adopt_dataset(self.session.df.copy(deep=True),
                                        self.session.source_name)
        self._handed_over = id(self.session.df)
        if self.bridge.current_dataset is not None:
            self._classic_seen = id(self.bridge.current_dataset()[0])

    # --------------------------------------------------------- navigation
    def navigate(self, route: str, *, refresh: bool = True, section: str | None = None):
        """Open ``route``; ``section`` names a part of it (a research step such
        as "variables" or "method"), which the page scrolls to and the journey
        marks as current (Stage 36, D1)."""
        if route in ("project", "library") and not self.projects.active:
            route = "home"            # the project page and its library need a project
        if route == "help" and self.route not in ("help", "handbook"):
            self.came_from = self.route      # Help offers the article about that page
        self.route = route
        self.section = section
        self.area = self.SUB_ROUTES.get(route, route)
        opener = getattr(self.pages.get(route), "open_section", None)
        if opener is not None and section:
            opener(section)           # a page in views shows the section's view (D14)
        self._remember_place()
        if refresh:
            self.render()
            key = self.SECTION_KEYS.get((self.route, section or ""))
            if key is None and route == "settings" and section:
                from workspace_settings import section_key

                key = section_key(section)       # a section of the Settings hub
            if key and self.page is not None:
                try:
                    self.page.run_task(self._scroll_to_section, key)
                except Exception:    # no event loop (tests): the section is still marked
                    pass

    def scroll_to_key(self, key: str, duration: int = 250) -> None:
        """Ask the client to scroll the page on screen to the control keyed
        ``key`` (an ``ft.ScrollKey``) without a navigation, such as the
        dictionary's next page back to its first row (D21)."""
        if self.page is None:
            return
        try:
            self.page.run_task(self._scroll_to_key, key, duration=duration)
        except Exception:    # no event loop
            pass

    async def _scroll_to_key(self, key: str, duration: int = 250):
        await self._scroll_to_section(key, duration)

    async def _scroll_to_section(self, key: str, duration: int = 250):
        """Scroll to a control once the window has laid out what was changed
        just before. A scroll that came sooner went by the old layout: to where
        a row had stood before the open item above it was closed, every time
        when moving down a list in the desktop window (docs D51)."""
        self._scrolls += 1
        this, route = self._scrolls, self.route
        await self.laid_out()
        if (this, route) != (self._scrolls, self.route):
            return           # something else was asked for since, or another page opened
        try:
            await self.scroll_control.scroll_to(scroll_key=key, duration=duration)
        except Exception:
            pass

    async def laid_out(self) -> None:
        """Until the window has laid out what was changed so far.

        It takes a change in at once and lays it out with a later frame: here
        after 70 milliseconds, on a busy computer after a second, so no pause
        is long enough for all. The strip is changed last; when the window
        reports its new height, the page is laid out too."""
        height = self._strip.height % 60 + 1
        self._awaited[height] = laid_out = asyncio.Event()
        self._strip.height = height
        try:
            self._strip.update()
            await asyncio.wait_for(laid_out.wait(), LAYOUT_LIMIT)
        except Exception:    # no window, or one that draws nothing just now
            pass
        finally:
            self._awaited.pop(height, None)

    async def _strip_laid_out(self, e) -> None:
        waiting = self._awaited.get(round(e.height or 0))
        if waiting is not None:
            waiting.set()

    @property
    def page_control(self) -> ft.Control | None:
        """The page currently on screen (its scroll container)."""
        return self._page_stack.controls[0] if self._page_stack.controls else None

    @property
    def scroll_control(self) -> ft.Control | None:
        """What scrolls on screen: the page, or the part of it that a page
        which fills the window has for it (docs D45)."""
        page = self.pages.get(self.route)
        return getattr(page, "scroll_area", None) or self.page_control

    # Pages of a project that the next start offers to continue on (a page
    # that needs a choice made on screen continues on the page it belongs to).
    CONTINUE_ROUTES = {"project": "project", "data": "data", "analyze": "analyze",
                       "results": "results", "reports": "reports",
                       "questionnaires": "questionnaires", "import": "questionnaires",
                       "charts": "results", "requirements": "reports", "planner": "project"}

    def _remember_place(self) -> None:
        """Keep the open project and its page for the next start (D2). Pages
        seen without a project (Home, Settings, Help) leave the last place."""
        route = self.CONTINUE_ROUTES.get(self.route)
        if route is None or not self.projects.active:
            return
        try:
            task, result = self._work_on_screen()
            place = (route, self.projects.info().id, task, result)
            if place == self._place_written:
                return
            self.settings.update(last_route=route, last_project=place[1], last_task=task,
                                 last_result=result)
            self._place_written = place
        except Exception:
            pass        # a convenience: never disturb the navigation

    def _work_on_screen(self) -> tuple[str | None, str | None]:
        """(the research task open in Analyze, the stored id of the result
        selected in Results), each None when there is none."""
        analyze = self.pages.get("analyze")
        task_id = getattr(analyze, "task_id", None)
        task = task_id if task_id and self.session.task(task_id) is not None else None
        entry = self.session.result(self.session.selected_result) \
            if self.session.selected_result is not None else None
        return task, getattr(entry, "record_id", None) or None

    def continue_place(self):
        """(project info, route) to continue from Home, or None: the project
        of the last session must still exist, not be open and not be archived."""
        project_id, route = self.last_place
        if not project_id or route not in self.CONTINUE_ROUTES or self.projects.active:
            return None
        try:
            info = next((i for i in self.projects.projects() if i.id == project_id), None)
        except Exception:
            return None
        if info is None or info.archived:
            return None
        return info, self.CONTINUE_ROUTES[route]

    async def continue_where_left(self, e=None):
        """Open the last project on the page the researcher was on (one click)."""
        place = self.continue_place()
        if place is None:
            return
        info, route = place
        task_id, result_id = self.last_work
        self.last_place, self.last_work = (None, None), (None, None)
        await self.hub.open(info.id, route=route)
        if not (self.projects.active and self.projects.info().id == info.id):
            return
        # Stage 37: the research task or the result that was on screen,
        # when it is still in the project (one click: the click on Continue).
        if result_id:
            entry = next((e for e in self.session.results if e.record_id == result_id), None)
            if entry is not None:
                self.session.selected_result = entry.id
        if route == "analyze" and task_id and self.session.task(task_id) is not None:
            self.pages["analyze"].open_task_for(task_id)
        else:
            self.render()

    # Keyboard focus (U11): a main action that opens new content moves the
    # focus to what comes next, where Flet can move it.
    #
    # Issue #80 (a focus transaction that is safe on Flet 1.1): the page is
    # rebuilt on every render and reconciled with the one on screen by its
    # key ("workspace-page-<route>"). Flet 1.1's differ diffs such a pair
    # (a new object taking the place of one with the same key) as *frozen*
    # and marks the new control and every control below it ``_frozen``
    # (``object_patch._effective_frozen`` → ``_dataclass_added``); after
    # ``page.update()`` any property set on them raises "Frozen controls
    # cannot be updated". So the target is chosen in the tree built by this
    # render and ``autofocus`` is set on it *before* ``page.update()`` (a
    # control that is new on screen takes the focus itself); a control that
    # replaces one already on screen is told with ``focus()``, Flet's method
    # for a mounted control, which changes no property. Nothing is set on a
    # control after ``page.update()``.
    def request_focus(self, data: str, *, first_inside: bool = False) -> None:
        """Move the keyboard focus, at the next render, to the control
        ``data`` (or to the first focusable control inside it). Call it
        before the ``render()`` (or ``navigate()``) that shows the target:
        a request outlives no render, so one made after it would move the
        focus at an unrelated later render (a checkbox click) instead."""
        self._focus_target = (data, first_inside)

    @staticmethod
    def _descendants(root):
        stack = [root]
        while stack:
            item = stack.pop()
            yield item
            for name in ("controls", "content", "actions"):
                child = getattr(item, name, None)
                if isinstance(child, list):
                    stack.extend(reversed(child))
                elif isinstance(child, ft.Control):
                    stack.append(child)

    def _take_focus_target(self):
        """The control of the pending focus request in the tree this render
        built (not mounted yet), or None. The request is used up either way:
        a stale one never reaches a later render."""
        request, self._focus_target = self._focus_target, None
        if not request:
            return None
        target, first_inside = request
        holder = next((c for c in self._descendants(self._page_stack)
                       if getattr(c, "data", None) == target), None)
        if holder is None:
            return None
        if first_inside:
            control = next((c for c in self._descendants(holder) if c is not holder
                            and self.can_take_focus(c)), None)
        else:
            control = holder if self.can_take_focus(holder) else None
        if control is None:
            return None
        self.focused = getattr(control, "data", None) or target
        return control

    def _request_client_focus(self, control) -> None:
        """After ``page.update()``: ``focus()`` for a control already on
        screen (a reconciled, frozen one included); no property is set."""
        try:
            self.page.run_task(control.focus)
        except Exception:                     # no client (tests without one)
            pass

    @staticmethod
    def can_take_focus(control) -> bool:
        """A control the keyboard focus can be moved to. A dropdown that is
        not editable cannot: Flet gives its field a focus node that refuses
        focus (``canRequestFocus = editable``), and a request for it anyway
        (``autofocus`` + ``focus()``) leaves the opened menu deaf to the first
        arrow key — the first Down after "Create the analysis for H1" was lost
        and Sex was chosen instead of UCLA (Windows journey stage37-hypothesis,
        PR #79). Such a request goes to the next control that can take it."""
        if getattr(control, "disabled", False):
            return False
        if isinstance(control, ft.Dropdown):
            return bool(getattr(control, "editable", False))
        return isinstance(control, (ft.Button, ft.TextButton, ft.IconButton, ft.TextField))

    focused: str | None = None                # what the last focus request reached

    # Saved as they are typed; nothing in the chrome shows them (Stage 36.8).
    QUIET_EVENTS = ("notes", "report_settings")

    def _on_session_change(self, what: str):
        # Context bar and sidebar badges follow the session.
        if self.root is not None and what not in self.QUIET_EVENTS:
            self._render_chrome()
        message = self.projects.message
        if message is not None and message is not self._shown_project_message:
            self._shown_project_message = message
            self.status(self.t(message[0]), message[1])

    # The research journey (Issue #32): where the researcher is, what is done.
    # Each research step opens its own place: Variables is the dictionary on
    # the Data page, Design and Method are steps 3 and 4 of the analysis.
    JOURNEY = (("question", "project"), ("data", "data"), ("variables", "data"),
               ("design", "analyze"), ("method", "analyze"), ("result", "results"),
               ("report", "reports"))
    JOURNEY_ROUTES = {"project": "question", "data": "data", "analyze": "design",
                      "results": "result", "reports": "report", "charts": "result"}
    # Pages that belong to an area of the sidebar (Chart Studio is part of Results,
    # the research library of the open project is part of its Project page).
    SUB_ROUTES = {"import": "questionnaires", "charts": "results", "library": "project",
                  "review": "home", "handbook": "help", "requirements": "reports",
                  "planner": "project"}
    SECTION_KEYS = {("data", "data"): "data-top", ("data", "variables"): "data-variables",
                    ("analyze", "design"): "step-design", ("analyze", "method"): "step-method",
                    ("analyze", "variables"): "step-variables",
                    ("analyze", "task-result"): "task-result",
                    ("project", "hypotheses"): "project-hypotheses",
                    ("results", "detail"): "result-detail",
                    ("settings", "ai"): "settings-ai"}
    section: str | None = None
    came_from: str | None = None             # the page before Help

    def journey_status(self) -> dict[str, bool]:
        """What the journey strip ticks. Stage 37.0b (design §7.6, AC-5,
        review U10): Design, Method, Result and Report come from the steps of
        one research task: the task open in Analyze, else the task of the
        first hypothesis in designation order. A result of another task (or
        any result) no longer ticks them. Without such a task, Design and
        Method are not ticked; Result says whether any result exists."""
        s = self.session
        status = {
            "question": bool(self.research_question()),
            "data": s.has_data,
            "variables": s.has_data and not s.pending_levels(),
            "design": False, "method": False, "result": bool(s.results),
            "report": bool(s.report_order),
        }
        steps = self.focus_steps()
        if steps:
            state = {step.key: step.state for step in steps}

            def done(key: str) -> bool:
                return state.get(key) in ("done", "skipped")

            status.update(variables=status["variables"] and done("variables"),
                          design=done("design"), method=done("method"), result=done("result"),
                          report=done("report"))
        return status

    def focus_steps(self):
        """The steps of the task the journey strip follows (or None): the one
        on screen in Analyze, as it is set up there, else the task of the
        first hypothesis of the plan (primary, secondary, exploratory)."""
        import research_workflow as rw

        analyze = self.pages.get("analyze") if hasattr(self, "pages") else None
        if analyze is not None and analyze.goal:
            return analyze.current_steps()
        session = self.session
        project = self.projects.project if self.projects.active else None
        current = project.plan() if project is not None else None
        hypotheses = ((current or {}).get("plan") or {}).get("hypotheses", [])
        if not hypotheses or not session.tasks:
            return None
        rank = {"primary": 0, "secondary": 1, "exploratory": 2}
        plan_ids = frozenset(h["id"] for h in hypotheses)
        for number, hypothesis in sorted(enumerate(hypotheses), key=lambda pair: (
                rank.get(pair[1].get("priority"), 3), pair[0])):
            task = next((t for t in session.tasks if t.hypothesis_id == hypothesis["id"]), None)
            if task is not None:
                return rw.task_steps(rw.task_facts(task, session, plan_ids=plan_ids))
        return None

    def research_question(self) -> str:
        if self.projects.active:
            try:
                return self.projects.research_question()
            except Exception:
                return ""
        return self.question_draft

    def _journey(self) -> ft.Control:
        ui = self.ui
        status = self.journey_status()
        current = self.JOURNEY_ROUTES.get(self.route)
        steps = {key for key, route in self.JOURNEY if route == self.route}
        if self.section in steps:
            current = self.section             # the step the researcher opened
        elif current == "data" and self.session.has_data and self.session.pending_levels():
            current = "variables"
        chips = []
        for number, (key, route) in enumerate(self.JOURNEY, start=1):
            done = status[key]
            tone = "info" if key == current else "success" if done else "neutral"
            target = route if route != "project" or self.projects.active else "home"
            chips.append(wc.chip(
                ui, f"{number}. {ui.t('journey.' + key)}", tone,
                icon=ft.Icons.CHECK_CIRCLE if done else (
                    ft.Icons.ARROW_CIRCLE_RIGHT if key == current else ft.Icons.CIRCLE_OUTLINED),
                tooltip=ui.t("journey." + key + ".tip"),
                on_click=lambda e, r=target, k=key: self.navigate(r, section=k),
                data=f"journey-{key}"))
        return ft.Row(chips, wrap=True, spacing=tk.SPACE_1, data="journey")

    def render(self):
        if self.root is None:
            return
        self._render_chrome()
        page = self.pages[self.route]
        try:
            body = page.build()
        except Exception as error:  # a page bug must not blank the window
            body = wc.notice(self.ui, f"{type(error).__name__}: {error}", "danger",
                             title=self.t("page.failed"))
        if self.route in self.JOURNEY_ROUTES:
            body = ft.Column([self.constrained(self._journey()), body], spacing=tk.SPACE_3,
                             horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        # A stable key per route makes Flet reconcile the rebuilt page with the
        # one on screen (same control identities) instead of replacing it, so
        # the scroll position, keyboard focus, caret and expanded sections
        # survive a re-render; another route gets a fresh page.
        #
        # Flet 1.1 diffs such a rebuilt page as *frozen* (Issue #80): every
        # control built for it is marked ``_frozen`` once sent and cannot be
        # changed afterwards. A control a page keeps between renders and
        # changes in place (a "hosted" control: Data → Prepare) must not be
        # added in such a render: it would be frozen too and its next change
        # would raise. When one enters the page, the page gets a new key
        # once, so it is added as new (not frozen); later renders keep it
        # (an identical object is retained, never re-marked, and not diffed:
        # what the build changed in it is sent with its own update), and its own
        # changes are sent with ``update_hosted``.
        hosted = [c for c in getattr(page, "hosted_now", ()) if c is not None]
        retained = [c for c in hosted if id(c) in self._hosted_ids]
        if len(retained) < len(hosted):
            self._page_epoch += 1
            retained = []
        self._hosted_ids = {id(c) for c in hosted}
        key = f"workspace-page-{self.route}"
        # A page that fills the window scrolls its own parts (docs D45): its
        # title and its main actions stay in sight. The others scroll whole.
        fills = bool(getattr(page, "fills", False))
        self._page_frame.padding = ft.Padding.symmetric(
            horizontal=tk.SPACE_6, vertical=tk.SPACE_3 if fills else tk.SPACE_5)
        controls: list[ft.Control] = [ft.Column(
            [body], scroll=None if fills else ft.ScrollMode.AUTO, expand=True, data=key,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH if fills
            else ft.CrossAxisAlignment.START,
            key=(f"{key}-fills" if fills else key) + (f"#{self._page_epoch}" if self._page_epoch
                                                      else ""),
        )]
        # A page may keep its main actions on screen below the scrolling
        # content (the import review's sticky footer).
        footer = page.footer() if hasattr(page, "footer") else None
        if footer is not None:
            controls.append(ft.Container(footer, key=f"workspace-footer-{self.route}",
                                         data="workspace-footer"))
        self._page_stack.controls = controls
        self._fit_beside_the_pane()
        # The focus transaction (Issue #80): declared on the new tree before
        # it is sent, requested with focus() after; nothing set afterwards.
        focus = self._take_focus_target()
        if focus is not None:
            focus.autofocus = True            # built by this render, not yet mounted
        self._remember_place()          # the task or result on screen may have changed
        self.content_host.bgcolor = self.ui.p.canvas
        self.root.bgcolor = self.ui.p.canvas
        self._rendered_width = int(getattr(self.page, "width", None) or 1280)
        self._rendered_low = self.low
        if retained:
            # What the page's build changed in hosted controls that stay on
            # screen (see above): sent first, to the controls the client
            # holds; the page's own diff does not look into them.
            self.page.update(*retained)
        self.page.update()
        if focus is not None:
            self._request_client_focus(focus)

    def _fit_beside_the_pane(self) -> None:
        """Flet chooses a ResponsiveRow's columns by the *window's* width: with
        the Handbook beside the page, the page's rows change columns at
        window widths larger by the pane (D29). Set on the tree this render
        built, before it is sent."""
        pane = self.pane_width
        if not pane:
            return
        for control in self._descendants(self._page_stack):
            if isinstance(control, ft.ResponsiveRow):
                control.breakpoints = {name: limit + pane if limit else limit
                                       for name, limit in control.breakpoints.items()}

    def update_hosted(self, control) -> None:
        """Send the changes of a hosted control (or of a control inside one)
        to the client: ``page.update(control)``, Flet's update of that
        subtree alone. A page-wide ``page.update()`` does not reach it: the
        differ does not look inside the frozen page around it (Issue #80).
        While no hosted control is on screen nothing is sent: the next
        render shows it as it is."""
        if not self._hosted_ids or self.page is None:
            return
        self.page.update(control)

    def scroll_page(self, delta: float) -> None:
        """Scroll the page on screen by ``delta`` pixels (negative: up)."""
        column = self.scroll_control
        if column is None or not delta:
            return
        try:
            self.page.run_task(column.scroll_to, delta=delta, duration=0)
        except Exception:  # pragma: no cover - no page on screen
            pass

    def scroll_to_top(self) -> None:
        """Show the page on screen from its top: a view that replaces another
        on the same route (an analysis form opened from the catalog) must
        not open at the scroll position of the view before it (SAI Phase 1,
        audit N11). The page keeps its key, so its scroll position is kept."""
        column = self.scroll_control
        if column is None or self.page is None:
            return
        try:
            self.page.run_task(column.scroll_to, offset=0, duration=0)
        except Exception:  # pragma: no cover - no page on screen
            pass

    def reveal(self, key: str) -> None:
        """Scroll to a row of a list (see ``scroll_to_key``): an item reached
        with the keyboard, put back, or restored after a restart."""
        self.scroll_to_key(key, duration=150)

    def _render_chrome(self):
        self.sidebar_host.content = self._sidebar()
        self.context_host.content = self._context_bar()
        # The Handbook beside the page is rebuilt only when what it shows
        # changes, so it keeps its scroll position while the work goes on.
        state = self.pages["handbook"].pane_state()
        if state != self._pane_state:
            self._pane_state = state
            self.pane_host.content = self.pages["handbook"].pane() if state else None
            self.pane_host.visible = state is not None
        # SAI Phase 1 (audit N4): the status bar is built once with the
        # window; it takes the current theme and text size at every render
        # (in dark mode it stayed white).
        if self.status_bar is not None:
            ui = self.ui
            self.status_bar.bgcolor = ui.p.surface
            self.status_bar.border = ft.Border(top=ft.BorderSide(1, ui.p.border))
            self.status_text.color = ui.p.text
            self.status_text.size = ui.size(13)

    def status(self, message: str, tone: str = "info"):
        if self.status_text is None:
            return
        _, fg, icon = wc.TONES[tone]
        wc.set_text(self.status_text, message)
        self.status_text.color = self.ui.p.text
        self.status_icon.name = icon
        self.status_icon.color = getattr(self.ui.p, fg)
        self.status_icon.visible = bool(message)
        try:
            self.page.update()
        except Exception:
            pass

    # ------------------------------------------------------------- chrome
    def _apply_theme(self) -> None:
        """Themes, typeface, text size and density on the page (Stage 37)."""
        tk.apply_density(self.density)
        self.session.theme = self._resolved_theme()
        options = dict(typeface=self.typeface, text_scale=self.text_scale / 100,
                       density=self.density)
        self.page.theme = tk.build_theme("light", self.session.accent, **options)
        self.page.dark_theme = tk.build_theme("dark", self.session.accent, **options)
        self.page.theme_mode = {"dark": ft.ThemeMode.DARK, "system": ft.ThemeMode.SYSTEM}.get(
            self.theme_choice, ft.ThemeMode.LIGHT)
        self.page.bgcolor = self.ui.p.canvas

    def _resolved_theme(self) -> str:
        """light or dark; "system" follows Windows' app mode."""
        if self.theme_choice in ("light", "dark"):
            return self.theme_choice
        brightness = getattr(self.page, "platform_brightness", None)
        return "dark" if getattr(brightness, "value", brightness) == "dark" else "light"

    def _on_brightness(self, e=None):
        if self.theme_choice == "system":
            self.session.theme = self._resolved_theme()
            self.page.bgcolor = self.ui.p.canvas
            self.render()

    def build(self) -> ft.Control:
        self._apply_theme()
        ui = self.ui
        self.status_icon = ft.Icon(ft.Icons.INFO_OUTLINE, size=16, visible=False)
        self.status_text = ft.Text("", size=ui.size(13), color=ui.p.text, selectable=True,
                                   data="workspace-status")
        status_bar = self.status_bar = ft.Container(
            content=ft.Semantics(
                live_region=True,
                content=ft.Row([self.status_icon, self.status_text], spacing=tk.SPACE_2),
            ),
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_5, vertical=tk.SPACE_1 + 2),
            bgcolor=ui.p.surface, border=ft.Border(top=ft.BorderSide(1, ui.p.border)),
            data="workspace-status-bar",
        )
        main = ft.Column(
            [self.context_host,
             self._page_frame,
             status_bar],
            spacing=0, expand=True,
        )
        self.root = ft.Container(
            content=ft.Row([self.sidebar_host, main, self.pane_host], spacing=0, expand=True,
                           vertical_alignment=ft.CrossAxisAlignment.STRETCH),
            expand=True, bgcolor=ui.p.canvas, data="workspace-root",
        )
        self._render_chrome()
        return self.root

    def mount(self):
        """Replace the page content with the workspace (one update)."""
        global _ACTIVE
        _ACTIVE = weakref.ref(self)
        root = self.build()
        self.page.controls.clear()
        above = getattr(self.page, "overlay", None)
        if above is not None and not any(control is self._strip for control in above):
            above.append(self._strip)
        self.page.add(root)
        self.page.on_keyboard_event = self.on_keyboard
        if hasattr(self.page, "on_resize"):
            self.page.on_resize = self._on_resize
        if hasattr(self.page, "on_platform_brightness_change"):
            self.page.on_platform_brightness_change = self._on_brightness
        self.adopt_classic_dataset()
        self._finish_withdrawals()
        self.render()

    def _finish_withdrawals(self) -> None:
        """What a stopped program left to do with answers that were taken back
        (docs D56C), before anything is shown."""
        import survey_withdrawal

        try:
            left = survey_withdrawal.finish(self.survey_root, self.project_root)
        except Exception as error:              # the start of the program does not depend on it
            left = [("—", str(error))]
        if left:
            self.status(self.t("qcare.waits", names=", ".join(dict.fromkeys(name for name, _ in left)), error=left[0][1]), "warning")

    def _on_resize(self, e=None):
        """Re-layout only when the size changes enough to matter."""
        width = int(getattr(self.page, "width", None) or 1280)
        lower = self.low != self._rendered_low
        last = self._rendered_width or 0
        crossed = any((last < b) != (width < b) for b in
                      (tk.BREAKPOINT_NARROW, tk.BREAKPOINT_COMPACT, 1600))
        pane = self.pages["handbook"].pane_shown() != (self._pane_state is not None)
        if crossed or pane or lower or abs(width - last) >= 96:
            self.render()

    def _nav_item(self, key: str, icon, label: str, *, selected: bool, on_click,
                  badge: str | None = None) -> ft.Control:
        ui = self.ui
        expanded = self.sidebar_expanded
        fg = ui.p.on_accent_subtle if selected else ui.p.text_secondary
        row = [ft.Icon(icon, size=20, color=ui.p.accent if selected else ui.p.text_secondary)]
        if expanded:
            # SAI Phase 1 (audit N8): a long label (RU "Классический интерфейс")
            # takes a second line instead of being cut in the 232 px sidebar.
            row.append(ft.Text(label, size=ui.size(14), color=fg, expand=True,
                               weight=ft.FontWeight.W_600 if selected else ft.FontWeight.W_500,
                               max_lines=2, overflow=ft.TextOverflow.ELLIPSIS,
                               style=ft.TextStyle(height=1.15)))
            if badge:
                row.append(ft.Container(
                    ft.Text(badge, size=ui.size(12), color=ui.p.on_accent_subtle),
                    bgcolor=ui.p.accent_subtle if not selected else ui.p.surface,
                    border_radius=10, padding=ft.Padding.symmetric(horizontal=6, vertical=1)))
        indicator = ft.Container(width=3, height=20, border_radius=2,
                                 bgcolor=ui.p.accent if selected else ui.p.surface_alt)
        return ft.TextButton(
            content=ft.Row([indicator, *row], spacing=tk.SPACE_3,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
            on_click=on_click, data=f"nav-{key}",
            # No tooltip while the label is shown: Windows UI Automation adds a
            # tooltip to the button's name, which the journeys match exactly.
            tooltip=None if expanded else label,
            height=tk.CONTROL_HEIGHT,
            style=ft.ButtonStyle(
                bgcolor={ft.ControlState.DEFAULT: ui.p.accent_subtle if selected
                         else ui.p.surface_alt,
                         ft.ControlState.HOVERED: ui.p.accent_subtle if selected
                         else ui.p.surface_hover},
                shape=ft.RoundedRectangleBorder(radius=ui.radius("control")),
                padding=ft.Padding.only(left=0, right=tk.SPACE_3),
            ),
        )

    def _sidebar(self) -> ft.Control:
        ui = self.ui
        icons = {
            "home": ft.Icons.HOME_OUTLINED, "data": ft.Icons.TABLE_CHART_OUTLINED,
            "questionnaires": ft.Icons.ASSIGNMENT_OUTLINED, "analyze": ft.Icons.QUERY_STATS,
            "results": ft.Icons.INSIGHTS_OUTLINED, "reports": ft.Icons.DESCRIPTION_OUTLINED,
        }
        badges = {
            "results": str(len(self.session.results)) if self.session.results else None,
            "reports": str(len(self.session.report_order)) if self.session.report_order else None,
        }
        items = [
            self._nav_item(key, icons[key], ui.t(f"nav.{key}"), selected=self.area == key,
                           on_click=lambda e, k=key: self.navigate(k), badge=badges.get(key))
            for key in AREAS
        ]
        if self.projects.active:
            # The open project's own page, right under Home.
            items.insert(1, self._nav_item(
                "project", ft.Icons.FOLDER_OUTLINED, ui.t("nav.project"),
                selected=self.area == "project", on_click=lambda e: self.navigate("project")))
        bottom = [
            self._nav_item("settings", ft.Icons.SETTINGS_OUTLINED, ui.t("nav.settings"),
                           selected=self.area == "settings",
                           on_click=lambda e: self.navigate("settings")),
            self._nav_item("help", ft.Icons.HELP_OUTLINE, ui.t("nav.help"),
                           selected=self.area == "help",
                           on_click=lambda e: self.navigate("help")),
        ]
        if self.bridge.return_to_classic is not None:
            bottom.append(self._nav_item(
                "classic", ft.Icons.SWAP_HORIZ, ui.t("nav.classic"), selected=False,
                on_click=self.return_to_classic))
        toggle = wc.icon_button(
            ui, ft.Icons.MENU_OPEN if self.sidebar_expanded else ft.Icons.MENU,
            ui.t("nav.collapse") if self.sidebar_expanded else ui.t("nav.expand"),
            on_click=lambda e: self.toggle_sidebar(), data="nav-toggle")
        # SAI Phase 2: the mark (brand/, drawn by tools/make_brand_assets.py);
        # the former icon tile only if the mark cannot be read.
        mark = app_identity.mark_png(64)
        brand_children: list[ft.Control] = [
            ft.Image(src=mark, width=32, height=32, data="brand-mark",
                     semantics_label=app_identity.display_name(ui.language),
                     tooltip=None if self.sidebar_expanded
                     else app_identity.display_name(ui.language))
            if mark else
            ft.Container(ft.Icon(ft.Icons.INSIGHTS, color=ui.p.on_accent, size=18),
                         bgcolor=ui.p.accent, width=32, height=32, border_radius=8,
                         alignment=ft.Alignment.CENTER),
        ]
        if self.sidebar_expanded:
            brand_children.append(ft.Column(
                [ft.Text(ui.t("app.name"), size=ui.size(15), weight=ft.FontWeight.W_700,
                         color=ui.p.text, max_lines=1, data="brand-name"),
                 ft.Text(ui.t("app.long_name"), size=ui.size(12), color=ui.p.text_muted,
                         max_lines=3, data="brand-long-name")],
                spacing=0, expand=True))
        brand = ft.Row(brand_children, spacing=tk.SPACE_3,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER)
        width = tk.SIDEBAR_EXPANDED if self.sidebar_expanded else tk.SIDEBAR_COLLAPSED
        return ft.Container(
            content=ft.Column(
                [ft.Row([toggle], alignment=ft.MainAxisAlignment.START), brand,
                 ft.Container(height=tk.SPACE_2),
                 ft.Column(items, spacing=2),
                 ft.Container(expand=True),
                 wc.divider(ui),
                 ft.Column(bottom, spacing=2)],
                spacing=tk.SPACE_2, expand=True,
            ),
            width=width, bgcolor=ui.p.surface_alt,
            border=ft.Border(right=ft.BorderSide(1, ui.p.border)),
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_2 + 2, vertical=tk.SPACE_3),
            data="workspace-sidebar",
        )

    def _context_bar(self) -> ft.Control:
        ui = self.ui
        s = self.session
        pending = s.pending_levels() if s.has_data else 0
        # The names are shortened, and the counts moved to the tooltip, until
        # the chips have one row (audit N8; a narrow bar: D29; the project's
        # name counts too: D53). The whole names are in the tooltips.
        name = counts = ""
        if s.has_data:
            # "(prepared)" in the interface language
            name = source_name(ui.language, s.source_name)
            counts = (f"{count_text(ui.language, len(s.df), 'rows')} · "
                      f"{count_text(ui.language, len(s.df.columns), 'variables')}")
        for limit, counted in ((80, True), (44, True), (28, True), (28, False), (22, False),
                               (16, False)):
            dataset = " · ".join(filter(None, (shorten(name, min(limit, 28)),
                                               counts if counted else "")))
            if self.compact and counted:
                continue
            if self._chips_fit([self._project_name(limit), dataset or ui.t("context.no_data"),
                                *([ui.t("context.levels_pending", count=pending)] if pending else [])]):
                break
        left: list[ft.Control] = [self._project_chip(limit)]
        if s.has_data:
            left.append(wc.chip(
                ui, dataset, "neutral", icon=ft.Icons.TABLE_CHART_OUTLINED,
                tooltip=f"{name if counted else f'{name} · {counts}'}\n"
                        f"{ui.t('context.open_data_tip')}",
                on_click=lambda e: self.navigate("data"), data="context-dataset"))
            if pending:
                left.append(wc.chip(ui, ui.t("context.levels_pending", count=pending), "warning",
                                    icon=ft.Icons.RULE,
                                    on_click=lambda e: self.navigate("data", section="variables"),
                                    data="context-pending"))
        else:
            left.append(wc.chip(ui, ui.t("context.no_data"), "neutral",
                                icon=ft.Icons.TABLE_CHART_OUTLINED,
                                on_click=lambda e: self.navigate("data"),
                                data="context-dataset"))
        # Stage 37 (#68): EN and LV as quick choices; every language, Russian
        # included, in the globe menu beside them and in Settings.
        language = ft.Semantics(
            label=ui.t("context.language"), container=True,
            content=wc.segmented(
                ui, [(code, code.upper()) for code in us.QUICK_LANGUAGES], ui.language,
                self.set_language,
                tooltips={code: us.LANGUAGE_NAMES[code] for code in us.QUICK_LANGUAGES},
                compact=True, data="context-language"))
        languages = self._language_menu()
        theme = wc.icon_button(
            ui, ft.Icons.DARK_MODE_OUTLINED if s.theme == "light" else ft.Icons.LIGHT_MODE_OUTLINED,
            ui.t("context.theme_dark") if s.theme == "light" else ui.t("context.theme_light"),
            on_click=lambda e: self.toggle_theme(), data="context-theme")
        right = [
            self._presentation_switch(),
            wc.chip(ui, ui.t("context.local"), "success", icon=ft.Icons.LOCK_OUTLINE,
                    tooltip=ui.t("context.local_tip"), data="context-local"),
            # Beside the Handbook (D29) and in a small window (D53) the globe's
            # menu alone offers the languages: the chips keep their row.
            theme, *([] if self._few_languages() else [language]), languages,
        ]
        return ft.Container(
            content=ft.Row(
                [ft.Row(left, spacing=tk.SPACE_2, expand=True, wrap=True),
                 ft.Row(right, spacing=tk.SPACE_2)],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            # The bar grows with chips that still break onto a second row.
            min_height=tk.CONTEXT_BAR_HEIGHT + 8, bgcolor=ui.p.surface,
            padding=ft.Padding.symmetric(horizontal=tk.SPACE_5, vertical=tk.SPACE_2),
            border=ft.Border(bottom=ft.BorderSide(1, ui.p.border)),
            data="workspace-context",
        )

    def _language_menu(self) -> ft.Control:
        """The globe: every interface language (a tick on the current one) and
        the language settings. Its name says the current language."""
        ui = self.ui
        items = [ft.PopupMenuItem(content=us.LANGUAGE_NAMES[code], checked=code == ui.language,
                                  on_click=lambda e, c=code: self.set_language(c),
                                  data=f"context-language-menu-{code}")
                 for code in us.LANGUAGES]
        items.append(ft.PopupMenuItem())       # a divider
        items.append(ft.PopupMenuItem(content=ui.t("context.language_settings"),
                                      icon=ft.Icons.SETTINGS_OUTLINED,
                                      on_click=lambda e: self.navigate("settings",
                                                                       section="language"),
                                      data="context-language-menu-settings"))
        name = us.LANGUAGE_NAMES.get(ui.language, us.LANGUAGE_NAMES["en"])
        return ft.PopupMenuButton(
            icon=ft.Icons.LANGUAGE, items=items, data="context-language-menu",
            tooltip=ui.t("context.language_menu", name=name),
            icon_color=ui.p.text_secondary, icon_size=20,
            menu_position=ft.PopupMenuPosition.UNDER)

    def _few_languages(self) -> bool:
        return bool(self.pane_width) or self.compact

    def _chips_fit(self, labels: list[str]) -> bool:
        """Whether these chips have one row beside what the bar holds at its
        right end (estimated: a page cannot measure text)."""
        right = 400 if self._few_languages() else 540
        room = self.content_width + 2 * (tk.SPACE_6 - tk.SPACE_5) - right * self.text_scale / 100
        letter = 7.4 * self.text_scale / 100
        return sum(48 + letter * len(label) for label in labels) <= room

    def _project_name(self, limit: int) -> str:
        info = self.projects.info() if self.projects.active else None
        if info is None:
            return self.ui.t("context.no_project")
        title = shorten(info.title, limit)     # the shortest one: the folder says what it is
        return title if limit < 20 else self.ui.t("context.project", title=title)

    def _project_chip(self, limit: int = 28) -> ft.Control:
        ui = self.ui
        info = self.projects.info() if self.projects.active else None
        if info is None:
            return wc.chip(ui, ui.t("context.no_project"), "neutral", icon=ft.Icons.FOLDER_OFF_OUTLINED,
                           tooltip=ui.t("context.no_project_tip"),
                           on_click=lambda e: self.navigate("home"), data="context-project")
        stale = self.projects.stale_count()
        name, tip = self._project_name(limit), ui.t("context.project_tip")
        return wc.chip(ui, name, "warning" if stale else "info", icon=ft.Icons.FOLDER_OUTLINED,
                       tooltip=tip if info.title in name else f"{info.title}\n{tip}",
                       on_click=lambda e: self.navigate("project"), data="context-project")

    # ------------------------------------------------------------ actions
    def _save(self, **changes) -> None:
        """Keep a choice for the next start; say so if the file cannot be written."""
        if not self.settings.update(**changes):
            self.status(self.t("settings.not_saved", error=self.settings.error or ""), "warning")

    def toggle_sidebar(self):
        self.sidebar_expanded = not self.sidebar_expanded
        self._save(sidebar_expanded=self.sidebar_expanded)
        self.render()

    def toggle_theme(self):
        """Ctrl+Shift+L and the moon/sun button: the other of light and dark."""
        self.set_theme("dark" if self.session.theme == "light" else "light")

    def set_theme(self, choice: str):
        """light, dark or system (Windows' app mode); kept for the next start."""
        if choice not in us.THEMES:
            return
        self.theme_choice = choice
        self._save(theme=choice)
        self._apply_theme()
        self.render()

    def set_language(self, language: str, *, render: bool = True):
        """The interface language, kept for the next start without a profile
        (D1); Russian is offered in the globe menu and in Settings."""
        if language not in us.LANGUAGES:
            return
        self.session.language = language
        self._save(language=language)
        if self.bridge.store_language is not None:
            self.bridge.store_language(language)
        if self.profile.language and self.profile.language != language:
            # The profile's language is the interface language; keep them equal.
            from dataclasses import replace

            from researcher_profile import save_profile

            try:
                self.profile = save_profile(self.profile_path,
                                            replace(self.profile, language=language))
            except (OSError, ValueError):
                pass
        if render:
            self.render()

    def set_corners(self, corners: str):
        if corners in us.CORNERS:
            self.session.corners = corners
            self._save(corners=corners)
            self.render()

    def set_accent(self, accent: str):
        """Change the accent colour preset; kept for the next start."""
        if accent not in tk.ACCENTS:
            return
        self.session.accent = accent
        self._save(accent=accent)
        self._apply_theme()
        self.render()

    def set_text_scale(self, value) -> None:
        """Text size 90/100/110/125 %: every token-sized text (wc.text and the
        components) and the theme's text; the chrome is rebuilt."""
        value = int(value)
        if value not in us.TEXT_SCALES:
            return
        self.text_scale = value
        self._save(text_scale=value)
        self._rebuild()

    def set_density(self, value: str) -> None:
        """Comfortable or compact spacing and control heights."""
        if value not in us.DENSITIES:
            return
        self.density = value
        self._save(density=value)
        self._rebuild()

    def set_typeface(self, value: str) -> None:
        if value not in us.TYPEFACES:
            return
        self.typeface = value
        self._save(typeface=value)
        self._rebuild()

    def set_start_interface(self, value: str) -> None:
        """Which interface opens at the next start (the workspace by default)."""
        if value not in us.START_INTERFACES:
            return
        self._save(start_interface=value)
        self.render()

    def set_presentation(self, level: str, *, announce: bool = True) -> None:
        """SAI Phase 4 (D17): Guided, Standard or Expert (Alt+1, Alt+2, Alt+3).
        Only what the pages show at once changes. The project, its data, the
        analysis being set up, the confirmations given and every result stay
        as they are, and nothing is computed again. The level is the
        researcher's own setting (settings.json); it is never written into a
        project file, so a supervisor who opens the project sees it in their
        own level."""
        if level not in us.PRESENTATIONS or level == self.presentation:
            return
        self.presentation = level
        self._save(presentation=level)
        self.render()
        if announce:
            self.status(self.t("presentation.changed", level=self.t(f"presentation.{level}")),
                        "info")

    @property
    def expert(self) -> bool:
        return self.presentation == "expert"

    @property
    def guided(self) -> bool:
        return self.presentation == "guided"

    def _presentation_switch(self) -> ft.Control:
        """The level, top right on every page: a button that names it and
        opens the three levels, each with what it shows first and its key.
        (Three buttons side by side did not fit: the context bar's chips
        broke onto a second row below 1,500 px.)"""
        ui = self.ui
        current = ui.t(f"presentation.{self.presentation}")
        items = []
        for level, keys in zip(us.PRESENTATIONS, PRESENTATION_KEYS):
            items.append(ft.PopupMenuItem(
                content=ft.Column([
                    ft.Row([wc.text(ui, ui.t(f"presentation.{level}"), tk.TYPE_LABEL,
                                    weight=ft.FontWeight.W_600),
                            wc.caption(ui, keys, color=ui.p.text_secondary)],
                           spacing=tk.SPACE_3),
                    wc.caption(ui, ui.t(f"presentation.{level}.body"),
                               color=ui.p.text_secondary)],
                    spacing=2, tight=True, width=360),
                checked=level == self.presentation,
                on_click=lambda e, v=level: self.set_presentation(v),
                data=f"context-presentation-{level}"))
        return ft.PopupMenuButton(
            content=ft.Row([ft.Icon(ft.Icons.TUNE, size=18, color=ui.p.text_secondary),
                            wc.text(ui, current, tk.TYPE_LABEL, weight=ft.FontWeight.W_600),
                            ft.Icon(ft.Icons.ARROW_DROP_DOWN, size=18,
                                    color=ui.p.text_secondary)],
                           spacing=tk.SPACE_1, tight=True),
            items=items, data="context-presentation",
            tooltip=f"{ui.t('presentation.name', level=current)} ({' / '.join(PRESENTATION_KEYS)})",
            menu_position=ft.PopupMenuPosition.UNDER)

    def reset_settings(self) -> None:
        """Every setting back to its default; research data is not touched."""
        if not self.settings.reset():
            self.status(self.t("settings.not_saved", error=self.settings.error or ""), "warning")
            return
        s = self.settings
        self.session.language = s.get("language")
        self.session.corners = s.get("corners")
        self.session.accent = s.get("accent")
        self.theme_choice = s.get("theme")
        self.text_scale, self.density, self.typeface = (
            s.get("text_scale"), s.get("density"), s.get("typeface"))
        self.presentation = s.get("presentation")
        self.last_place, self.last_work = (None, None), (None, None)
        from workspace_export import forget_choices

        forget_choices(self)            # the export defaults are settings too
        self._rebuild()
        self.status(self.t("settings.reset_done"), "success")

    def _rebuild(self) -> None:
        """Build the chrome again (sizes changed) and show the same page."""
        if self.root is None:
            return
        self.mount()

    async def return_to_classic(self, e=None):
        if self.bridge.return_to_classic is None:
            return
        if self.bridge.load_classic is not None and not await self.bridge.load_classic():
            return
        await self.hand_dataset_to_classic()
        self.bridge.return_to_classic()

    async def on_keyboard(self, e: ft.KeyboardEvent):
        key = (e.key or "").upper()
        if self.palette.shortcut(e, key):
            pass        # the command palette is open: its keys (arrows, Enter, Esc)
        elif e.ctrl and not e.alt and not e.shift and key == "K":
            self.palette.open()
        elif e.alt and not e.ctrl and not e.shift and key in {k[-1] for k in PRESENTATION_KEYS}:
            # SAI Phase 4 (D17); AltGr (Ctrl+Alt) is left to the keyboard layout.
            self.set_presentation(us.PRESENTATIONS[int(key) - 1])
        elif e.ctrl and not e.alt and key in {str(i) for i in range(1, 7)}:
            self.navigate(AREAS[int(key) - 1])
        elif e.ctrl and not e.alt and key == "7" and self.projects.active:
            self.navigate("project")      # SAI Phase 1 (audit N10): the seventh sidebar item
        elif e.ctrl and key == "B":
            self.toggle_sidebar()
        elif e.ctrl and key == "O":
            await self.open_data_dialog()
        elif e.ctrl and e.shift and key == "L":
            self.toggle_theme()
        elif e.ctrl and key == "ENTER" and self.route == "analyze":
            await self.pages["analyze"].run_current()
        elif self.route in ("import", "questionnaires") and self.pages[self.route].shortcut(e):
            pass        # items step: F8 / Shift+F8, F9, Alt+↓ / Alt+↑ (never text keys)
        elif key == "F1":
            self.navigate("help")


# =================================================================== pages
class HomePage:
    def __init__(self, app: WorkspaceApp):
        self.app = app
        # Experienced researchers (optional profile) start without the introduction.
        self.hide_onboarding = app.profile.experience == "experienced"
        self.opened: set[str] = set()

    def build(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        s = app.session
        cols = {"xs": 12, "md": 6, "xl": 3}
        tiles = ft.ResponsiveRow(controls=[
            wc.action_tile(ui, ft.Icons.TABLE_CHART_OUTLINED, ui.t("home.analyze.title"),
                           ui.t("home.analyze.body"), ui.t("home.analyze.button"),
                           action=app.open_data_action, primary=True, col=cols,
                           data="home-open-data"),
            wc.action_tile(ui, ft.Icons.EDIT_NOTE, ui.t("home.build.title"),
                           ui.t("home.build.body"), ui.t("home.build.button"),
                           on_click=lambda e: app.navigate("questionnaires"), col=cols,
                           data="home-build"),
            wc.action_tile(ui, ft.Icons.DOCUMENT_SCANNER_OUTLINED, ui.t("home.import.title"),
                           ui.t("home.import.body"), ui.t("home.import.button"),
                           action=app.open_document_action, col=cols, data="home-import"),
            wc.action_tile(ui, ft.Icons.SCIENCE_OUTLINED, ui.t("home.sample.title"),
                           ui.t("home.sample.body"), ui.t("home.sample.button"),
                           on_click=self._sample, col=cols, data="home-sample"),
        ], spacing=tk.SPACE_4, run_spacing=tk.SPACE_4)
        self._equalize(tiles)
        # What can be continued: only what there is (docs D45). A new user had
        # two cards that said "none yet".
        continue_cards: list[ft.Control] = []
        if s.has_data:
            pending = s.pending_levels()
            continue_cards.append(wc.card(ui, [
                wc.text(ui, source_name(ui.language, s.source_name), tk.TYPE_BODY,
                        weight=ft.FontWeight.W_600),
                wc.caption(ui, f"{count_text(ui.language, len(s.df), 'rows')} · "
                               f"{count_text(ui.language, len(s.df.columns), 'variables')}"),
                *([wc.chip(ui, ui.t("context.levels_pending", count=pending), "warning")]
                  if pending else []),
            ], title=ui.t("home.current"), actions=[
                wc.button(ui, ui.t("home.current_open"), lambda e: app.navigate("data")),
                wc.button(ui, ui.t("home.current_analyze"), lambda e: app.navigate("analyze"),
                          kind="primary"),
            ], col={"xs": 12, "lg": 4}, data="home-current"))
        recent = app.recent_files()[:5]
        def opener(path):
            async def open_recent(e):
                await app.load_path(path)
            return open_recent

        if recent:
            continue_cards.append(wc.card(
                ui, [*(wc.button(ui, Path(path).name, opener(path), kind="quiet",
                                 icon=ft.Icons.HISTORY, tooltip=path) for path in recent),
                     wc.caption(ui, ui.t("home.recent_note"))],
                title=ui.t("home.recent"), col={"xs": 12, "md": 6, "lg": 4}, data="home-recent"))
        drafts, surveys = self._drafts(), self._saved_surveys()
        if drafts or surveys:
            rows = [ft.Row([
                ft.Icon(ft.Icons.EDIT_NOTE, size=18, color=ui.p.text_secondary),
                ft.Container(wc.text(ui, draft.title or ui.t("q.untitled"), max_lines=1),
                             expand=True),
                wc.button(ui, ui.t("next.continue_draft"),
                          lambda e, i=draft.id: self._continue_draft(i), kind="quiet",
                          data=f"home-draft-{number}")], spacing=tk.SPACE_2)
                for number, draft in enumerate(drafts[:3])]
            rows += [ft.Row([
                ft.Icon(ft.Icons.ASSIGNMENT_OUTLINED, size=18, color=ui.p.text_secondary),
                ft.Container(wc.text(ui, title, max_lines=1), expand=True),
                wc.caption(ui, count_text(ui.language, count, "responses"))],
                spacing=tk.SPACE_2) for title, count in surveys[:5]]
            continue_cards.append(wc.card(
                ui, rows, title=ui.t("home.saved"), col={"xs": 12, "md": 6, "lg": 4},
                actions=[wc.button(ui, ui.t("nav.questionnaires"),
                                   lambda e: app.navigate("questionnaires"), kind="quiet")],
                data="home-saved"))
        going = [wc.heading(ui, ui.t("home.continue"), tk.TYPE_TITLE_M),
                 ft.ResponsiveRow(continue_cards, spacing=tk.SPACE_4, run_spacing=tk.SPACE_4)] \
            if continue_cards else []
        if not recent:
            going.append(wc.caption(ui, ui.t("home.recent_none"), data="home-recent"))
        how = []
        if not self.hide_onboarding:
            steps = ft.ResponsiveRow([
                ft.Container(ft.Column([
                    ft.Row([ft.Container(wc.text(ui, str(i), tk.TYPE_LABEL, color=ui.p.accent,
                                                 weight=ft.FontWeight.W_700),
                                         width=24, height=24, border_radius=12,
                                         bgcolor=ui.p.accent_subtle,
                                         alignment=ft.Alignment.CENTER),
                            wc.text(ui, ui.t(f"home.how{i}.title"), tk.TYPE_LABEL,
                                    weight=ft.FontWeight.W_600)], spacing=tk.SPACE_2),
                    wc.text(ui, ui.t(f"home.how{i}.body"), tk.TYPE_BODY,
                            color=ui.p.text_secondary),
                ], spacing=tk.SPACE_2), col={"xs": 12, "sm": 6, "lg": 3})
                for i in range(1, 5)
            ], spacing=tk.SPACE_5, run_spacing=tk.SPACE_4)
            how = [wc.card(ui, [steps], title=ui.t("home.how"), actions=[
                wc.button(ui, ui.t("common.close"), self._hide, kind="quiet")],
                data="home-how")]
        body = ft.Column([
            wc.page_header(ui, ui.t("home.title"), ui.t("home.subtitle"),
                           badge=workspace_handbook.link(app)),
            *self._continue(), *self._due(),
            # SAI Phase 3 (audit: Home buried the research projects below the
            # fold): the projects lead, and the other ways to start follow.
            ft.Column(app.hub.section(), spacing=tk.SPACE_3, data="home-projects",
                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            wc.heading(ui, ui.t("home.start"), tk.TYPE_TITLE_M, data="home-start"),
            tiles,
            # docs D55B: the first step of a study that has no data yet.
            ft.Row([wc.text(ui, ui.t("home.planner"), color=ui.p.text_secondary),
                    wc.button(ui, ui.t("planner.open"), lambda e: app.navigate("planner"), kind="quiet",
                              icon=ft.Icons.CALCULATE_OUTLINED, data="home-planner")],
                   wrap=True, spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            *how, *going,
            wc.notice(ui, ui.t("home.privacy"), "neutral", data="home-privacy"),
        ], spacing=tk.SPACE_4, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        return app.constrained(body, wide=True)

    def _drafts(self) -> list:
        """The questionnaires that are being written, of the open project or,
        without one, all of them."""
        from questionnaire_drafts import list_drafts

        if self.app.projects.active:
            return self.app.pages["questionnaires"].project_drafts()
        return list_drafts(self.app.survey_root)[0]

    def _continue_draft(self, draft_id: str) -> None:
        self.app.pages["questionnaires"].open_draft(draft_id)
        self.app.navigate("questionnaires")

    def _continue(self) -> list[ft.Control]:
        """Stage 37 (#68): back to the project and page of the last session,
        in one click (the project is never reopened without asking)."""
        app, ui = self.app, self.app.ui
        place = app.continue_place()
        if place is None:
            return []
        info, route = place
        page = ui.t(f"nav.{route}") if f"nav.{route}" in _NAV_KEYS else ui.t("nav.project")
        return [wc.notice(ui, ui.t("home.continue_body", title=info.title, page=page), "info",
                          title=ui.t("home.continue_title"), actions=[
                              wc.button(ui, ui.t("home.continue_button", page=page),
                                        app.continue_where_left, kind="primary",
                                        icon=ft.Icons.PLAY_ARROW_OUTLINED,
                                        data="home-continue")],
                          data="home-continue-card")]

    def _due(self) -> list[ft.Control]:
        """Answers whose time of keeping is over or nearly over (docs D56C).
        The program reminds; it deletes nothing by itself."""
        import survey_keeping

        app, ui = self.app, self.app.ui
        try:
            due = survey_keeping.due(app.survey_root)
        except Exception:                       # a file that cannot be read says so on its own page
            return []

        def opener(survey):
            def open_(e=None):
                app.pages["questionnaires"].show_care(survey)
            return open_

        shown, rest = wc.first_of(ui, due, 5, key="home-due-rest", opened=self.opened, render=app.render)
        return [wc.notice(ui, ui.t(f"qcare.home.{now.state}", title=survey.title, day=now.until, days=now.days), "danger" if now.state == "over" else "warning",
                          actions=[wc.button(ui, ui.t("qcare.home.open"), opener(survey), kind="quiet", data=f"home-due-{number}-open")], data=f"home-due-{number}")
                for number, (survey, now) in enumerate(shown)] + rest

    def _equalize(self, tiles: ft.ResponsiveRow) -> None:
        """Same height for every start tile, estimated from the longest text.

        Flet's ResponsiveRow cannot stretch children to a common height, so
        the tallest tile's text decides; LV/RU text gets the room it needs.
        """
        import math

        page_width = self.app.free_width
        columns = 4 if page_width >= 1200 else 2 if page_width >= 768 else 1
        if columns == 1:
            return
        width = (min(tk.WIDE_MAX_WIDTH, self.app.content_width)
                 - tk.SPACE_4 * (columns - 1)) / columns
        scale = self.app.text_scale / 100
        per_line = max(18, (width - 2 * tk.SPACE_4) / (7.2 * scale))
        title_line = max(12, (width - 2 * tk.SPACE_4 - wc.TILE_ICON - tk.SPACE_2) / (9.2 * scale))
        longest = 0
        for tile in tiles.controls:
            head, body = tile.content.controls[:2]
            title = head.controls[1].content.value
            lines = math.ceil(len(body.value) / per_line)
            higher = max(0, 24 * scale * math.ceil(len(title) / title_line) - wc.TILE_ICON)
            longest = max(longest, 20 * scale * lines + higher)
        height = 2 * tk.SPACE_4 + wc.TILE_ICON + tk.CONTROL_HEIGHT + 2 * tk.SPACE_2 + longest + 4
        for tile in tiles.controls:
            tile.height = int(height)

    def _saved_surveys(self) -> list[tuple[str, int]]:
        try:
            from survey_storage import list_surveys, response_count

            return [(s.title, response_count(self.app.survey_root, s.survey_id))
                    for s in list_surveys(self.app.survey_root)]
        except Exception:
            return []

    async def _sample(self, e=None):
        await self.app.load_sample("sample_scale.csv")

    def _hide(self, e=None):
        self.hide_onboarding = True
        self.app.render()


def shorten(text: str, limit: int) -> str:
    """``text`` cut to ``limit`` characters with an ellipsis."""
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


class DataPage:
    PREVIEW_ROWS = 12

    def __init__(self, app: WorkspaceApp):
        self.app = app
        self.show_preparation = False
        self.accept_checked = False
        self.opened: set[str] = set()
        self.sample = SAMPLES[0][0]
        self._preparation = None
        self.hosted_now: list[ft.Control] = []   # in this build, kept between renders
        self.items_picker = None       # the scale items' variable panel (Stage 37)
        from workspace_groups import GroupsCard

        self.groups = GroupsCard(app)      # Stage 36.3: groups from a scale
        from workspace_scales import ScalesCard

        self.scales = ScalesCard(app)      # Stage 37: the scales register
        from workspace_answers import AnswersCard

        self.answers = AnswersCard(app)    # D42: questions with several answers
        from workspace_export import ExportPanel

        self.export = ExportPanel(app, "data")     # Stage 37 (#67): one Export action
        self.options = {"sheet": None, "header_row": "1", "data_start": "", "separator": "auto",
                        "decimal": "auto", "encoding": "auto", "missing": "NA;N/A;NULL",
                        "user_missing": "missing"}
        self.view = "variables"          # SAI Phase 3: the part of the page shown (VIEWS)
        self._view_dataset = None        # the dataset that view was chosen for
        # SAI Phase 6 (D21): the dictionary's page and search, and the
        # preview's page of columns, kept while the same dataset is open.
        self.dictionary_page = 0
        self.dictionary_query = ""
        self.preview_page = 0
        # SAI Phase 6 (D22): the dictionary's filter, and the variables the
        # "To confirm" filter holds (those still to confirm when chosen).
        self.dictionary_filter = "all"
        self.dictionary_pending: list[str] = []

    # SAI Phase 3 (D14): the page is read in views, one at a time, instead of
    # one long column (Export was ~7,000 px down for 98 variables). Nothing
    # is removed; the parts not shown are kept on the page, hidden.
    VIEWS = {"variables": "data.view.variables", "scales": "data.view.scales",
             "answers": "data.view.answers",
             "preview": "data.view.preview", "prepare": "data.view.prepare",
             "export": "data.view.export"}

    def _set_view(self, key: str) -> None:
        self.view = key.removeprefix("data-view-")
        self.app.render()

    def open_section(self, section: str | None) -> None:
        """A navigation to a part of the page (the journey strip's
        *Variables*, the context bar's levels to confirm) shows its view,
        with the levels still to confirm (D22: the "To confirm" filter)."""
        if section == "variables":
            self.view = "variables"
            self._show_pending()
        elif section in ("answers", "scales"):
            self._settle_dataset()
            self.view = section

    # SAI Phase 6 (D21): more variables than this are shown a page at a time
    # (adaptive UX specification §3.5, "50 rows/page" with a search).
    DICTIONARY_PAGE = 50
    ONE_ROW = 1000                   # from here a search and its filters share a row (D45)
    # SAI Phase 6 (D22): the dictionary's filters (§3.5, "filter chips"):
    # facts of the file and what is still to confirm. None of them is a
    # measurement level, which the researcher confirms (the specification's
    # "Numeric | Categorical" would be the program's guess shown as a fact).
    FILTERS = ("all", "pending", "number", "text", "missing")
    MISSING_SHARE = 0.05             # "Missing over 5%": more than 5% of the rows

    def _show_pending(self) -> None:
        """In a dictionary of pages with levels still to confirm: the "To
        confirm" filter, from its first page, with the search cleared (D22).
        Up to 50 variables the one table shows them all, without filters."""
        if len(self.app.session.variables) > self.DICTIONARY_PAGE and \
                self.app.session.pending_levels():
            self.dictionary_query = ""
            self._choose_filter("pending", render=False)

    def _in_filter(self, key: str, info, rows: int) -> bool:
        if key == "pending":
            return info.confirmed == "unknown"
        if key in ("number", "text"):
            return info.storage == key
        if key == "missing":
            return rows > 0 and info.missing / rows > self.MISSING_SHARE
        return True

    def _filtered(self, names: list[str]) -> list[str]:
        """The names the dictionary's filter lists, in the data's order.
        "To confirm" lists every variable still to confirm, a new score's
        too, and keeps those confirmed since it was chosen."""
        s = self.app.session
        if self.dictionary_filter == "pending":
            held = set(self.dictionary_pending)
            return [name for name in names
                    if name in held or s.variables[name].confirmed == "unknown"]
        rows = len(s.df) if s.df is not None else 0
        return [name for name in names
                if self._in_filter(self.dictionary_filter, s.variables[name], rows)]

    def _choose_filter(self, key: str, *, render: bool = True) -> None:
        """Another filter, from its first page. "To confirm" holds the
        variables still to confirm when it is chosen: a row confirmed then
        stays, and the pages do not move under the reader (a list that
        dropped each confirmed row would skip one row per confirmation at
        the next page)."""
        self.dictionary_filter, self.dictionary_page = key, 0
        self.dictionary_pending = [name for name, info in self.app.session.variables.items()
                                   if info.confirmed == "unknown"] if key == "pending" else []
        if render:
            self.app.render()

    def _dictionary_filters(self) -> ft.Control:
        """Above the rows, below the search: the filters, each with how many
        variables it lists ("To confirm": how many are still to confirm)."""
        ui, s = self.app.ui, self.app.session
        rows = len(s.df) if s.df is not None else 0
        options = [(key, ui.t(f"data.dict.filter.{key}", count=sum(
            1 for info in s.variables.values() if self._in_filter(key, info, rows))))
            for key in self.FILTERS]
        chips = wc.choice_chips(ui, ui.t("data.dict.filter"), options, self.dictionary_filter,
                                self._choose_filter, data="data-dictionary-filter")
        note = [wc.caption(ui, ui.t("data.dict.filter.pending_note"),
                           data="data-dictionary-filter-note")] \
            if self.dictionary_filter == "pending" else []
        return ft.Column([chips, *note], spacing=tk.SPACE_1, tight=True)

    def _pending_out_of_sight(self) -> bool:
        """Whether the dictionary is in pages and the first variable whose
        level is still to be confirmed is not among the rows shown."""
        variables = self.app.session.variables
        if len(variables) <= self.DICTIONARY_PAGE:
            return False
        first = next((name for name, info in variables.items() if info.confirmed == "unknown"),
                     None)
        return first is not None and first not in self._dictionary_names()[0]

    def _dictionary_names(self) -> tuple[list[str], int, int]:
        """The variables on the dictionary's page, the page shown and the
        number of variables the filter and the search list (D22: the search
        looks within the filter's list; ranges keep the data's order)."""
        from workspace_variables import filter_names

        names = list(self.app.session.variables)
        found = filter_names(self._filtered(names), self.dictionary_query, names) \
            if len(names) > self.DICTIONARY_PAGE else names
        pages = max(1, -(-len(found) // self.DICTIONARY_PAGE))
        page = min(max(self.dictionary_page, 0), pages - 1)
        first = page * self.DICTIONARY_PAGE
        return found[first:first + self.DICTIONARY_PAGE], page, len(found)

    def _to_dictionary_page(self, page: int) -> None:
        """Another page of the dictionary, from its first row: the buttons
        are below the rows, so the page goes back up to the dictionary."""
        self.dictionary_page = page
        self.app.render()
        self.app.scroll_to_key("data-variables")

    def _to_preview_page(self, page: int) -> None:
        self.preview_page = page
        self.app.render()

    def _search_dictionary(self, query: str) -> None:
        self.dictionary_query, self.dictionary_page = query, 0
        self.app.render()

    def _dictionary_search(self, page: int, found: int) -> ft.Control:
        """Above the rows, when the variables are more than one page: the
        search (names, patterns and ranges, as in the variable panels) and
        which variables are shown."""
        from workspace_variables import search_hint

        ui, names = self.app.ui, list(self.app.session.variables)
        size, query = self.DICTIONARY_PAGE, self.dictionary_query.strip()
        field = wc.text_field(ui, ui.t("vars.search"), self.dictionary_query, width=320,
                              on_change=lambda e: self._search_dictionary(e.control.value or ""),
                              data="data-dictionary-search")
        field.key = "data-dictionary-search"
        first, last = page * size + 1, min((page + 1) * size, found)
        narrowed = bool(query) or self.dictionary_filter != "all"
        shown = (ui.t("data.dict.none", query=query) if not found and query else
                 ui.t("data.dict.none_filter") if not found else
                 ui.t("data.dict.range_found", first=first, last=last, found=found,
                      total=len(names)) if narrowed else
                 ui.t("data.dict.range", first=first, last=last, total=len(names)))
        hint = wc.caption(ui, search_hint(ui, names, "data.dict.search_hint"))
        said = wc.text(ui, shown, tk.TYPE_LABEL, color=ui.p.text_secondary,
                       data="data-dictionary-range")
        if self.app.content_width >= self.ONE_ROW:
            return ft.Column([
                ft.Row([field, ft.Container(self._dictionary_filters(), expand=True)],
                       spacing=tk.SPACE_4, vertical_alignment=ft.CrossAxisAlignment.END),
                ft.Row([said, ft.Container(hint, expand=True)], spacing=tk.SPACE_4,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER)], spacing=tk.SPACE_2)
        return ft.Column([
            ft.Row([field, ft.Container(hint, expand=True)], spacing=tk.SPACE_3,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            self._dictionary_filters(), said], spacing=tk.SPACE_2)

    def _dictionary_pages(self, page: int, found: int) -> ft.Control:
        """Below the rows, where a page read to its end leaves the eye: the
        previous and the next page."""
        ui = self.app.ui
        pages = max(1, -(-found // self.DICTIONARY_PAGE))
        return ft.Row([
            wc.button(ui, ui.t("data.dict.previous"), lambda e: self._to_dictionary_page(page - 1),
                      kind="quiet", icon=ft.Icons.CHEVRON_LEFT, disabled=page <= 0,
                      data="data-dictionary-previous", key="data-dictionary-previous"),
            wc.text(ui, ui.t("data.dict.page", page=page + 1, pages=pages), tk.TYPE_LABEL,
                    color=ui.p.text_secondary, data="data-dictionary-page"),
            wc.button(ui, ui.t("data.dict.next"), lambda e: self._to_dictionary_page(page + 1),
                      kind="quiet", icon=ft.Icons.CHEVRON_RIGHT, disabled=page >= pages - 1,
                      data="data-dictionary-next", key="data-dictionary-next"),
        ], wrap=True, spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _dataset_key(self) -> tuple:
        """Which dataset is open: another one opens at *Variables*, while a
        new version of the same one (scores, prepared columns) keeps the
        view. In a project every version has its own dataset id, so the
        file's name tells the datasets apart."""
        s = self.app.session
        name = (s.source_name or "").removesuffix(PREPARED_SUFFIX)
        return (name, getattr(s, "dataset_survey_id", None))

    def _settle_dataset(self) -> None:
        """Another dataset is open: the page starts at its variables."""
        dataset = self._dataset_key()
        if dataset == self._view_dataset:
            return
        self._view_dataset, self.view = dataset, "variables"
        self.dictionary_page, self.dictionary_query, self.preview_page = 0, "", 0
        self.dictionary_filter, self.dictionary_pending = "all", []
        self.answers.editing, self.answers.group = None, ""
        self.forget_messages()

    def forget_messages(self) -> None:
        """What the cards of the page said was about another dataset."""
        self.scales.messages, self.answers.messages = [], []
        self.groups.feedback = self.groups.created = self.export.feedback = None

    def build(self) -> ft.Control:
        self.hosted_now = []
        app, ui, s = self.app, self.app.ui, self.app.session
        open_data = wc.button(ui, ui.t("data.open"), action=app.open_data_action, kind="primary",
                              icon=ft.Icons.FOLDER_OPEN, data="data-open")
        if not s.has_data:
            # SAI Phase 3: one Open CSV / Excel… entry on an empty page, where
            # the empty state asks for it (the header had a second one).
            return app.constrained(ft.Column([
                wc.page_header(ui, ui.t("data.title"), ui.t("data.subtitle"),
                               badge=workspace_handbook.link(app)),
                wc.empty_state(ui, ft.Icons.TABLE_CHART_OUTLINED, ui.t("data.empty.title"),
                               ui.t("data.empty.body"), actions=[open_data], data="data-empty"),
                self._sample_picker(),
                self._path_fallback(),
            ], spacing=tk.SPACE_5))
        df = s.df
        actions = [open_data]
        if app.projects.active:
            # Every dataset of the project stays available; this one is in use.
            datasets = app.projects.project.datasets()
            if len(datasets) > 1:
                actions.insert(0, wc.dropdown(
                    ui, ui.t("source.in_use"), [(d.id, d.name) for d in datasets],
                    app.projects.dataset_id,
                    on_select=self._on_source, width=300,
                    data="data-source"))
        stats = wc.facts(ui, [
            (ui.t("data.source"), source_name(ui.language, s.source_name), "data-source-name"),
            (ui.t("data.rows"), str(len(df)), None),
            (ui.t("data.variables"), str(len(df.columns)), None),
            (ui.t("data.missing"), str(s.missing_cells()), None)], data="data-facts")
        # SAI Phase 1 (audit N5): what the researcher must do first, the
        # variable dictionary, comes right after the summary. SAI Phase 3
        # (D14): each part of the work is a view of the page; the dataset's
        # summary and the next step stay above every view.
        self._settle_dataset()
        shown = self.view if self.view in self.VIEWS else "variables"
        # After the view is settled: the Handbook link follows it (D29).
        header = wc.page_header(ui, ui.t("data.title"), ui.t("data.subtitle"), actions=actions,
                                badge=workspace_handbook.link(app))
        # SAI Phase 6 (D21): the two views that grow with the number of
        # variables, the dictionary and the 12-row preview, are built only
        # while they are shown (with 300 variables they were 14,500 of the
        # page's 14,740 controls, and every page update diffs them all).
        # The other views are small and are always built: Prepare hosts the
        # preparation tools, which stay on the page (Issue #80).
        views = {
            "variables": [ft.Container(self._dictionary(), key=ft.ScrollKey("data-variables"))]
            if shown == "variables" else [],
            "scales": [ft.Container(self.scales.build(), key=ft.ScrollKey("data-scales")),
                       ft.Container(self.groups.build(), key=ft.ScrollKey("data-groups"))],
            # It reads the columns to suggest questions: only while it is shown.
            "answers": [ft.Container(self.answers.build(), key=ft.ScrollKey("data-answers"))]
            if shown == "answers" else [],
            "preview": [self._preview(), self._import_options()] if shown == "preview" else [],
            "prepare": [self._preparation_card()],
            "export": [ft.Container(self.export.build(), key=ft.ScrollKey("data-export"))],
        }
        switch = wc.segmented(ui, [(f"data-view-{name}", ui.t(label))
                                   for name, label in self.VIEWS.items()],
                              f"data-view-{shown}", self._set_view, data="data-view", wrap=True)
        return app.constrained(ft.Column([
            ft.Container(header, key=ft.ScrollKey("data-top")),
            # One control, with or without the note: what stands below it keeps
            # its place in the page, or the preparation tools would be frozen
            # with it (Issue #80, docs D38).
            ft.Column([stats, *self._weight_note()], spacing=tk.SPACE_5,
                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            self._next_step(),
            ft.Row([switch], wrap=True),      # the switch keeps its own width
            *(ft.Column(controls, spacing=tk.SPACE_5, visible=name == shown,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                        data=f"data-view-{name}-panel")
              for name, controls in views.items()),
            self._sample_picker(),
        ], spacing=tk.SPACE_4, horizontal_alignment=ft.CrossAxisAlignment.STRETCH), wide=True)

    def handbook_article(self) -> str | None:
        """The article about the view on screen (D29)."""
        return rh.article_for(place=f"data/{self.view}" if self.app.session.has_data
                              else "data/empty")

    def footer(self) -> ft.Control | None:
        """Stage 37.0b: the next action, below the page (design §7.9). SAI
        Phase 6 (D23): above it, while it applies, the bulk confirmation of
        a dictionary in pages (``_accept_pinned``)."""
        bars = [self._accept_bar() if self._accept_pinned() else None,
                self.app.pages["project"].hypotheses.footer_for("data")]
        bars = [bar for bar in bars if bar is not None]
        if len(bars) < 2:
            return bars[0] if bars else None
        return ft.Column(bars, spacing=0, tight=True)

    def _review_levels(self, e=None) -> None:
        """The next step's *Review the variables*: the Variables view, with
        the levels still to confirm (D14; D22: the "To confirm" filter)."""
        self._show_pending()
        self._set_view("data-view-variables")

    async def _on_source(self, e):
        await self._use_source(e.control.value)

    async def _use_source(self, dataset_id: str | None):
        if dataset_id and dataset_id != self.app.projects.dataset_id:
            await self.app.pages["project"].use(dataset_id)

    def _weight_note(self) -> list[ft.Control]:
        """A file weighted in SPSS says that its weight is not used here,
        before the first analysis and not only in the folded diagnostics (D30)."""
        name = getattr(self.app.session.import_report, "weight", None)
        if name is None:
            return []
        ui = self.app.ui
        return [wc.notice(ui, ui.t("data.weighted.body", name=name or "?"), "warning",
                          title=ui.t("data.weighted"), data="data-weighted")]

    def _next_step(self) -> ft.Control:
        """What to do with this dataset now: confirm levels, then analyze."""
        app, ui, s = self.app, self.app.ui, self.app.session
        pending, total = s.pending_levels(), len(s.variables)
        if pending:
            # D14: the levels are confirmed in the Variables view. From any
            # other view (a score made in Prepare, for one) the next step
            # leads there in one click; D21: so it does from another page of
            # the dictionary, or a search that hides the first of them.
            elsewhere = self.view in self.VIEWS and self.view != "variables"
            actions = [] if not (elsewhere or self._pending_out_of_sight()) else [
                wc.button(ui, ui.t("next.review_levels"), self._review_levels, kind="primary",
                          icon=ft.Icons.RULE, data="data-next-levels")]
            return wc.notice(ui, ui.t("data.next_levels_body", count=pending, total=total), "info",
                             title=ui.t("next.levels"), actions=actions, data="data-next")
        return wc.notice(ui, ui.t("data.next_analyze_body", total=total), "success",
                         title=ui.t("next.analyze"), actions=[
                             wc.button(ui, ui.t("next.choose_analysis"),
                                       lambda e: app.navigate("analyze"), kind="primary",
                                       icon=ft.Icons.QUERY_STATS, data="data-next-analyze")],
                         data="data-next")

    # ------------------------------------------------------------ dictionary
    def _dictionary(self) -> ft.Control:
        ui, s = self.app.ui, self.app.session
        columns = [ui.t("data.col.variable"), ui.t("data.col.storage"),
                   ui.t("data.col.values"), ui.t("data.col.suggested"),
                   ui.t("data.col.level"), ui.t("data.col.missing"),
                   ui.t("data.col.distinct")]
        rows = []
        names, page, found = self._dictionary_names()
        self.dictionary_page = page
        for info in (s.variables[name] for name in names):
            level = wc.dropdown(ui, "", _level_options(ui), info.confirmed,
                                on_select=lambda e, n=info.name: self._confirm(n, e.control.value),
                                width=200, data=f"level-{info.name}")
            level.label = None
            level.tooltip = ui.t("design.level_of", name=info.name)
            level.dense = True
            suggestion = ui.t(f"level.{info.suggested}")
            if info.binary:
                suggestion += f" · {ui.t('level.binary')}"
            name = wc.text(ui, info.name, weight=ft.FontWeight.W_600, selectable=True)
            if info.label:
                # Stage 37 (#67): the label the data file documents.
                name = ft.Column([name, wc.caption(ui, info.label, max_lines=1,
                                                   data=f"label-{info.name}")],
                                 spacing=0, tight=True)
            rows.append(ft.DataRow(cells=[
                ft.DataCell(name),
                ft.DataCell(wc.text(ui, ui.t(f"storage.{info.storage}"),
                                    color=ui.p.text_secondary)),
                ft.DataCell(ft.Container(wc.text(ui, s.value_summary(info.name, ui.language),
                                                 color=ui.p.text_secondary, max_lines=2,
                                                 data=f"values-{info.name}"), width=230)),
                ft.DataCell(ft.Container(wc.text(ui, suggestion, color=ui.p.text_secondary,
                                                 max_lines=2), width=170)),
                ft.DataCell(level),
                ft.DataCell(wc.text(ui, str(info.missing))),
                ft.DataCell(wc.text(ui, str(info.distinct))),
            ]))
        table = ft.DataTable(
            columns=[ft.DataColumn(wc.text(ui, c, tk.TYPE_LABEL, weight=ft.FontWeight.W_600))
                     for c in columns],
            rows=rows, heading_row_height=40, data_row_min_height=48, data_row_max_height=56,
            column_spacing=tk.SPACE_4, horizontal_lines=ft.BorderSide(0.5, ui.p.border),
            heading_row_color=ui.p.surface_alt, data="data-dictionary",
        )
        # SAI Phase 6 (D23): pinned below the page, the bulk confirmation
        # leaves the card its explanation and a line that says where it is.
        accept = ft.Column([
            wc.caption(ui, ui.t("data.accept_explain")),
            wc.caption(ui, ui.t("data.accept_pinned"), data="data-accept-pinned"),
        ], spacing=tk.SPACE_2) if self._accept_pinned() else self._accept_block()
        # SAI Phase 1 (audit N5/N6): the explicit bulk confirmation above the
        # rows (not below 98 of them); a horizontal scrollbar that is always
        # shown, so no column is clipped out of reach. SAI Phase 6 (D21):
        # more than one page of variables adds the search above the rows and
        # the pages below them; the bulk confirmation still covers every
        # variable, on every page (and says so).
        paged = len(s.variables) > self.DICTIONARY_PAGE
        return wc.card(ui, [accept, *([self._dictionary_search(page, found)] if paged else []),
                            ft.Row([table], scroll=ft.ScrollMode.ALWAYS,
                                   data="data-dictionary-scroll"),
                            *([self._dictionary_pages(page, found)] if paged else [])],
                       title=ui.t("data.dictionary"), description=ui.t("data.dictionary.help"))

    def _accept_block(self, *, pinned: bool = False) -> ft.Control:
        """The bulk confirmation: the tick that records the check against the
        questionnaire or codebook, the button, why the button is disabled,
        and, in pages, that it covers every page. In the card it follows its
        explanation; pinned below the page (D23) the card keeps that."""
        ui, s = self.app.ui, self.app.session
        pending = s.pending_levels()
        # A disabled button says why, and what to do instead.
        reason = (ui.t("data.accept_none_left") if not pending else
                  None if self.accept_checked else ui.t("data.accept_tick_first"))
        row = pinned and self.app.content_width >= self.ONE_ROW
        controls = [
            (wc.checkbox if row else wc.check_line)(
                ui, ui.t("data.accept_confirm"), self.accept_checked,
                on_change=self._accept_checked, data="data-accept-confirm"),
            wc.button(ui, ui.t("data.accept_suggestions"), self._accept,
                      disabled=not (self.accept_checked and pending), tooltip=reason,
                      data="data-accept")]
        notes = [
            *([wc.caption(ui, reason, data="data-accept-reason")] if reason else []),
            *([wc.caption(ui, ui.t("data.dict.accept_all_pages"), data="data-accept-all-pages")]
              if len(s.variables) > self.DICTIONARY_PAGE else [])]
        if row:         # the bar takes its height from the rows above it (docs D45)
            return ft.Row([*controls, ft.Column(notes, spacing=0, expand=True)],
                          spacing=tk.SPACE_4, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        return ft.Column([
            *([] if pinned else [wc.caption(ui, ui.t("data.accept_explain"))]),
            # The statement has a line of its own, and breaks there (docs D53).
            controls[0], ft.Row(controls[1:]),
            *notes], spacing=tk.SPACE_1 if pinned else tk.SPACE_2)

    def _accept_pinned(self) -> bool:
        """SAI Phase 6 (D23): whether the bulk confirmation is in the bar
        below the page, which stays in view while the rows are read: in the
        *Variables* view of a dictionary in pages, while a level is still to
        confirm. Up to 50 variables it stays above the rows (audit N5)."""
        s = self.app.session
        shown = self.view if self.view in self.VIEWS else "variables"
        return bool(s.has_data and shown == "variables"
                    and len(s.variables) > self.DICTIONARY_PAGE and s.pending_levels())

    def _accept_bar(self) -> ft.Control:
        ui = self.app.ui
        return ft.Container(self._accept_block(pinned=True),
                            padding=ft.Padding.symmetric(horizontal=tk.SPACE_4,
                                                         vertical=tk.SPACE_2),
                            bgcolor=ui.p.surface, border=ft.Border.only(
                                top=ft.BorderSide(1, ui.p.border)),
                            data="data-accept-bar")

    def _confirm(self, name: str, level: str):
        pinned = self._accept_pinned()
        self.app.session.confirm_level(name, level or "unknown", "data")
        self.app.status(self.app.t("design.saved_level"), "success")
        if self._accept_pinned() != pinned:
            # D23: the last level confirmed takes the bar away (a level set
            # back to "Not confirmed" brings it); other choices render nothing.
            self.app.render()

    def _accept_checked(self, e):
        self.accept_checked = bool(e.control.value)
        self.app.render()

    def _accept(self, e=None):
        pinned = self._accept_pinned()
        changed = self.app.session.accept_suggestions()
        self.accept_checked = False
        self.app.status(self.app.t("data.accept_done", count=changed), "success")
        done = pinned and not self._accept_pinned()
        if done:
            # D23: the bar that held the button is gone with the last level.
            # The page goes back to its top, where the next step says what
            # is done and what follows, and the keyboard focus to its button.
            self.app.request_focus("data-next-analyze")
        self.app.render()
        if done:
            self.app.scroll_to_key("data-top")

    # ------------------------------------------------------------- preview
    def _preview(self) -> ft.Control:
        ui, df = self.app.ui, self.app.session.df
        head = df.head(self.PREVIEW_ROWS)
        # SAI Phase 6 (D21): a file with more than 50 columns is previewed
        # 50 columns at a time (300 columns were 3,600 cells in one table).
        size, total = self.DICTIONARY_PAGE, len(head.columns)
        pages = max(1, -(-total // size))
        page = self.preview_page = min(max(self.preview_page, 0), pages - 1)
        head = head.iloc[:, page * size:(page + 1) * size]
        pager = [] if total <= size else [ft.Row([
            wc.button(ui, ui.t("data.dict.previous"), lambda e: self._to_preview_page(page - 1),
                      kind="quiet", icon=ft.Icons.CHEVRON_LEFT, disabled=page <= 0,
                      data="data-preview-previous", key="data-preview-previous"),
            wc.text(ui, ui.t("data.preview.columns", first=page * size + 1,
                             last=min((page + 1) * size, total), total=total),
                    tk.TYPE_LABEL, color=ui.p.text_secondary, data="data-preview-range"),
            wc.button(ui, ui.t("data.dict.next"), lambda e: self._to_preview_page(page + 1),
                      kind="quiet", icon=ft.Icons.CHEVRON_RIGHT, disabled=page >= pages - 1,
                      data="data-preview-next", key="data-preview-next"),
        ], wrap=True, spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)]
        table = ft.DataTable(
            columns=[ft.DataColumn(wc.text(ui, str(c), tk.TYPE_LABEL, weight=ft.FontWeight.W_600))
                     for c in head.columns],
            rows=[ft.DataRow(cells=[ft.DataCell(wc.text(
                ui, _cell(v), color=ui.p.text)) for v in row])
                for row in head.itertuples(index=False)],
            heading_row_height=36, data_row_min_height=32, data_row_max_height=40,
            column_spacing=tk.SPACE_5, horizontal_lines=ft.BorderSide(0.5, ui.p.border),
            heading_row_color=ui.p.surface_alt,
        )
        return wc.card(ui, [*pager, ft.Row([table], scroll=ft.ScrollMode.ALWAYS,
                                           data="data-preview-scroll")],
                       title=ui.t("data.preview", count=min(self.PREVIEW_ROWS, len(df))),
                       data="data-preview")

    # ------------------------------------------------------ import options
    def _import_options(self) -> ft.Control:
        ui, s = self.app.ui, self.app.session
        o = self.options

        def setter(name):
            return lambda e: o.__setitem__(name, e.control.value)

        sheets = []
        if s.source_path and Path(s.source_path).suffix.lower() in {".xlsx", ".xlsm"}:
            try:
                from data_loader import workbook_sheets

                sheets = workbook_sheets(s.source_path)
            except Exception:
                sheets = []

        def choices(group, values):
            return [(v, ui.t(f"data.opt.{group}.{v}")) for v in values]

        encodings = choices("encoding", ("auto",))
        encodings += [("utf-8-sig", "UTF-8"), ("utf-16", "UTF-16")]
        encodings += choices("encoding", ("cp1257", "cp1251", "cp1252"))
        fields = [
            wc.dropdown(ui, ui.t("data.opt.sheet"), [(n, n) for n in sheets], o["sheet"],
                        on_select=setter("sheet"), width=220, disabled=not sheets),
            wc.text_field(ui, ui.t("data.opt.header_row"), o["header_row"], width=170,
                          on_change=setter("header_row")),
            wc.text_field(ui, ui.t("data.opt.data_start"), o["data_start"], width=230,
                          on_change=setter("data_start")),
            wc.dropdown(ui, ui.t("data.opt.separator"),
                        choices("separator", ("auto", "comma", "semicolon", "tab", "pipe")),
                        o["separator"], on_select=setter("separator"), width=190),
            wc.dropdown(ui, ui.t("data.opt.decimal"),
                        choices("decimal", ("auto", "dot", "comma")),
                        o["decimal"], on_select=setter("decimal"), width=230),
            wc.dropdown(ui, ui.t("data.opt.encoding"), encodings,
                        o["encoding"], on_select=setter("encoding"), width=250),
            wc.text_field(ui, ui.t("data.opt.missing"), o["missing"],
                          width=360, on_change=setter("missing")),
        ]
        if s.source_path and Path(s.source_path).suffix.lower() in {".sav", ".zsav"}:
            fields.append(wc.dropdown(
                ui, ui.t("data.opt.user_missing"),
                choices("user_missing", ("missing", "codes")), o["user_missing"],
                on_select=setter("user_missing"), width=320, data="data-opt-user-missing"))
        report = s.import_report
        diagnostics = []
        if report is not None:
            text = report.as_text() if hasattr(report, "as_text") else str(report)
            if text.strip():
                diagnostics = [wc.section_label(ui, ui.t("data.diagnostics")),
                               wc.text(ui, text, tk.TYPE_BODY, color=ui.p.text_secondary,
                                       selectable=True)]
        tile = ft.ExpansionTile(
            title=wc.heading(ui, ui.t("data.import_options"), tk.TYPE_TITLE_S),
            subtitle=wc.caption(ui, ui.t("data.import_options.body")),
            expanded="data-import-options" in self.opened, key="data-import-options",
            on_change=wc.expansion_handler(self.opened, "data-import-options"),
            controls=[ft.Container(ft.Column([
                ft.Row(fields, wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3),
                wc.button(ui, ui.t("data.reimport"), self._reimport,
                          disabled=not s.source_path,
                          tooltip=None if s.source_path else ui.t("disabled.no_source_file"),
                          data="data-reimport"),
                *diagnostics,
            ], spacing=tk.SPACE_3), padding=tk.SPACE_4)],
            collapsed_bgcolor=ui.p.surface, bgcolor=ui.p.surface,
            shape=ft.RoundedRectangleBorder(radius=ui.radius("card")),
            collapsed_shape=ft.RoundedRectangleBorder(radius=ui.radius("card")),
            data="data-import-options",
        )
        return ft.Container(tile, border=ft.Border.all(1, ui.p.border),
                            border_radius=ui.radius("card"))

    async def _reimport(self, e=None):
        from data_loader import ImportOptions

        s, o = self.app.session, self.options
        if not s.source_path:
            return
        try:
            options = ImportOptions(
                sheet=o["sheet"] or 0, header_row=int((o["header_row"] or "1").strip()),
                data_start_row=int(o["data_start"]) if (o["data_start"] or "").strip() else None,
                separator=o["separator"] or "auto", encoding=o["encoding"] or "auto",
                decimal=o["decimal"] or "auto",
                missing_tokens=("", *[x.strip() for x in (o["missing"] or "").split(";")
                                      if x.strip()]),
                user_missing=o.get("user_missing") or "missing",
            )
        except ValueError as error:
            self.app.status(self.app.t("data.load_failed", error=error), "danger")
            return
        await self.app.load_path(s.source_path, display_name=s.source_name, options=options)

    # --------------------------------------------------------- preparation
    def _preparation_card(self) -> ft.Control:
        ui = self.app.ui
        content: list[ft.Control] = []
        if self.show_preparation:
            panel = self._preparation_panel()
            if panel is not None:
                content.append(panel)
                self.hosted_now.append(panel)     # kept and changed in place
        card = wc.card(ui, content, title=ui.t("data.prepare"),
                       description=ui.t("data.prepare.body"), actions=[] if self.show_preparation
                       else [wc.button(ui, ui.t("data.prepare.open"), self._open_preparation,
                                       icon=ft.Icons.TUNE, data="data-prepare")],
                       data="data-preparation")
        card.key = ft.ScrollKey("data-preparation")
        return card

    def _preparation_panel(self):
        """The validated classic preparation tools, hosted unchanged."""
        if self._preparation is None:
            from data_preparation import history_record
            from preparation_ui import build_preparation_workspace

            async def adopt(prepared: pd.DataFrame, steps: list[dict]):
                # Stage 36.8 (K3): the columns that are still there keep their
                # confirmed levels, and every step goes into the project history.
                self.app.session.add_prepared_columns(
                    prepared, [history_record(step) for step in steps])
                self.app.status(self.app.t("data.loaded", name=self.app.session.source_name),
                                "success")
                self.app.render()

            # Stage 37 (Issue #68): a scale's items are chosen in the variable
            # panel (search, name groups, ranges), not one box at a time; the
            # theme's text colour keeps the caption readable in the light and
            # the dark theme (D6).
            from workspace_variables import PreparationItems

            self.items_picker = PreparationItems(self.app)
            # Its changes are sent as a hosted control's (Issue #80).
            self._preparation = build_preparation_workspace(
                self.app.page, load_dataframe=adopt, with_steps=True, caption_color=None,
                item_picker=self.items_picker,
                refresh=lambda: self.app.update_hosted(self._preparation[0]))
            self._preparation_df = None
        panel, reset = self._preparation
        if self._preparation_df is not self.app.session.df:
            reset(self.app.session.df, self.app.session.source_path)
            self._preparation_df = self.app.session.df
        elif self.items_picker is not None:
            self.items_picker.refresh()          # the language and theme on screen
        return panel

    def _open_preparation(self, e=None):
        self.show_preparation = True
        self.app.render()
        # The hosted panel entered the page, which was therefore sent anew
        # (Issue #80): the page is scrolled to the panel that was opened.
        self.app.reveal("data-preparation")

    # ------------------------------------------------------------- helpers
    def _sample_picker(self) -> ft.Control:
        ui = self.app.ui

        def pick(e):
            self.sample = e.control.value

        async def load(e):
            await self.app.load_sample(self.sample)

        return wc.card(ui, [ft.Row([
            wc.dropdown(ui, ui.t("data.sample_pick"), [(n, f"{ui.t(key)} · {n}") for n, key in SAMPLES],
                        self.sample, on_select=pick, width=380, data="data-sample-pick"),
            wc.button(ui, ui.t("data.sample"), load, icon=ft.Icons.SCIENCE_OUTLINED,
                      data="data-sample"),
        ], wrap=True, spacing=tk.SPACE_3)], title=ui.t("home.sample.title"),
            description=ui.t("home.sample.body"))

    def _path_fallback(self) -> ft.Control:
        ui = self.app.ui
        field = wc.text_field(ui, ui.t("data.path_field"), width=520)

        async def open_path(e):
            raw = (field.value or "").strip().strip('"')
            if raw:
                await self.app.import_files([SimpleNamespace(name=Path(raw).name, path=raw)])

        return ft.Row([wc.caption(ui, ui.t("data.path_fallback")), field,
                       wc.button(ui, ui.t("data.path_open"), open_path)],
                      wrap=True, spacing=tk.SPACE_3,
                      vertical_alignment=ft.CrossAxisAlignment.CENTER)


class HelpPage:
    SHORTCUTS = (("Ctrl+K", "sc.palette"), ("Ctrl+1 … Ctrl+6", "sc.areas"),
                 ("Ctrl+7", "sc.project"), ("Alt+1 / Alt+2 / Alt+3", "sc.presentation"),
                 ("Ctrl+B", "sc.sidebar"), ("Ctrl+O", "sc.open"), ("Ctrl+Enter", "sc.run"),
                 ("Ctrl+Shift+L", "sc.theme"), ("F1", "sc.help"))

    def __init__(self, app: WorkspaceApp):
        self.app = app

    def build(self) -> ft.Control:
        app, ui = self.app, self.app.ui
        # Each area is named with its key (SAI Phase 1, audit N10), from the
        # same list the keys navigate by, so the text cannot drift from them.
        areas = ", ".join(f"{number} {ui.t(f'nav.{area}')}"
                          for number, area in enumerate(AREAS, start=1))
        shortcuts = [wc.labeled(ui, keys, ui.t(key, areas=areas) if key == "sc.areas"
                                else ui.t(key)) for keys, key in self.SHORTCUTS]
        cards = [
            # About SAI opens from the top of Help (brand specification §4).
            wc.page_header(ui, ui.t("help.title"), actions=[
                wc.button(ui, ui.t("help.about"), lambda e: workspace_about.open_about(app),
                          icon=ft.Icons.INFO_OUTLINE, data="help-about")]),
            self._handbook(),
            wc.card(ui, shortcuts, title=ui.t("help.shortcuts"), data="help-shortcuts"),
            wc.card(ui, [wc.text(ui, ui.t("help.privacy.body"), tk.TYPE_BODY_L)],
                    title=ui.t("help.privacy")),
            wc.card(ui, [wc.text(ui, ui.t("help.ai.body"), tk.TYPE_BODY_L)],
                    title=ui.t("help.ai")),
        ]
        actions = [wc.button(ui, ui.t("help.settings_open"),
                             lambda e: app.navigate("settings"), icon=ft.Icons.SETTINGS_OUTLINED,
                             data="help-settings")]
        if app.bridge.return_to_classic is not None:
            actions.insert(0, wc.button(ui, ui.t("settings.classic"), app.return_to_classic,
                                        icon=ft.Icons.SWAP_HORIZ, data="help-classic"))
        cards.append(wc.card(ui, [wc.text(ui, ui.t("help.interfaces.body"), tk.TYPE_BODY_L)],
                             title=ui.t("help.interfaces"), actions=actions,
                             data="help-interfaces"))
        return app.constrained(ft.Column(cards, spacing=tk.SPACE_5,
                                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                               tk.READING_MAX_WIDTH + 200)

    def _handbook(self) -> ft.Control:
        """The Research Handbook first (D29), with the article about the page
        Help was opened from."""
        app, ui = self.app, self.app.ui
        handbook = app.pages["handbook"]
        actions = [wc.button(ui, ui.t("help.handbook.open"), lambda e: handbook.read(),
                             kind="primary", icon=workspace_handbook.ICON, data="help-handbook")]
        about = workspace_handbook.link(app, app.came_from, data="help-handbook-article") \
            if app.came_from else None
        if about is not None:
            actions.append(about)
        return wc.card(ui, [wc.text(ui, ui.t("help.handbook.body"), tk.TYPE_BODY_L)],
                       title=ui.t("nav.handbook"), actions=actions, data="help-handbook-card")
