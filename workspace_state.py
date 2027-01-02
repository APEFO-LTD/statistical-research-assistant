"""Session state for the Stage 33 workspace (no Flet imports).

* :class:`VariableInfo` — one row of the variable dictionary. The suggested
  measurement level is a heuristic; only ``confirmed`` is ever used by an
  analysis, and every confirmation records where it was made. Stage 37
  (#67): what the data documents about a variable — its label, the labels of
  its codes and its user-missing codes — read from a .sav file or an
  exported codebook, never inferred; exports and the codebook use it.
* :class:`ResearchSession` — the open dataset, its dictionary, the results
  log and the report selection. Everything lives in memory for the current
  session; nothing here pretends to be project persistence.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime
import itertools
from typing import TYPE_CHECKING, Callable

import pandas as pd

from decimals import CALCULATED, TWO
from number_style import PROGRAM, STYLES, NumberStyle, usual
from report_layout import APA7, ReportLayout
from variable_rules import looks_like_identifier
from workspace_text import source_name

if TYPE_CHECKING:
    from result_language import Wording

LEVELS = ("unknown", "id", "nominal", "ordinal", "scale")
ANALYSIS_LEVELS = ("nominal", "ordinal", "scale")


@dataclass(frozen=True)
class VariableInfo:
    name: str
    storage: str              # "number" | "text" | "empty"
    suggested: str            # one of LEVELS (heuristic only)
    missing: int
    distinct: int
    binary: bool              # numeric values ⊆ {0, 1}
    confirmed: str = "unknown"
    confirmed_in: str = ""    # "data", "analyze", "data-bulk"
    # Stage 37 (#67): documented metadata (empty unless the data carried it).
    label: str = ""
    value_labels: tuple = ()        # ((code as text, label), ...) in code order
    missing_codes: tuple = ()       # user-missing codes: text, or ("range", lo, hi)
    metadata_source: str = ""       # "sav", "codebook" or "project"

    @property
    def level(self) -> str:
        return self.confirmed

    @property
    def value_label_map(self) -> dict[str, str]:
        return dict(self.value_labels)

    def metadata(self) -> dict:
        """The documented metadata as plain data (for the project and exports)."""
        return {"label": self.label, "value_labels": dict(self.value_labels),
                "missing_codes": [list(c) if isinstance(c, tuple) else c
                                  for c in self.missing_codes],
                "source": self.metadata_source}


def metadata_fields(item: dict | None) -> dict:
    """``VariableInfo`` fields from a metadata dict ({"label", "value_labels",
    "missing_codes", "source"}); unknown or malformed parts are left out."""
    item = item if isinstance(item, dict) else {}
    labels = item.get("value_labels") or {}
    pairs = tuple((str(code), str(text)) for code, text in labels.items()) \
        if isinstance(labels, dict) else ()
    codes = []
    for code in item.get("missing_codes") or ():
        if isinstance(code, (list, tuple)) and len(code) == 3 and code[0] == "range":
            codes.append(("range", code[1], code[2]))
        elif isinstance(code, dict) and {"lo", "hi"} <= set(code):
            codes.append(("range", code["lo"], code["hi"]))
        elif isinstance(code, (str, int, float)) and not isinstance(code, bool):
            codes.append(str(code) if not isinstance(code, str) else code)
    return {"label": str(item.get("label") or ""), "value_labels": pairs,
            "missing_codes": tuple(codes), "metadata_source": str(item.get("source") or "")}


def suggest_level(name: str, values: pd.Series) -> tuple[str, str, int, bool]:
    """(storage, suggested level, distinct, binary) — never authoritative."""
    clean = values.dropna()
    distinct = int(clean.nunique())
    if clean.empty:
        return "empty", "unknown", 0, False
    numeric = pd.to_numeric(clean, errors="coerce")
    is_number = bool(numeric.notna().all())
    if looks_like_identifier(name):
        return ("number" if is_number else "text"), "id", distinct, False
    if is_number:
        binary = set(numeric.unique()) <= {0, 1}
        integers = bool((numeric == numeric.round()).all())
        if distinct <= 2:
            return "number", "nominal", distinct, binary
        if integers and distinct <= 7:
            return "number", "ordinal", distinct, binary
        return "number", "scale", distinct, binary
    if distinct <= 20 or distinct <= max(2, len(clean) // 3):
        return "text", "nominal", distinct, False
    if distinct == len(clean) == len(values) and len(clean) >= 10:
        # A different text code in every row (P001, q17, fictional_003): a
        # participant code, suggested as identifier (Stage 36 audit). Still
        # only a suggestion; the researcher confirms it.
        return "text", "id", distinct, False
    return "text", "unknown", distinct, False


def build_dictionary(df: pd.DataFrame,
                     previous: dict[str, VariableInfo] | None = None, *,
                     keep_metadata: bool = True) -> dict[str, VariableInfo]:
    """Variable dictionary; confirmations survive a re-import of the same
    column. The documented metadata (labels, value labels, user-missing
    codes) comes along only with ``keep_metadata``: when the table is the
    same dataset (a prepared version of it, or the same content)."""
    previous = previous or {}
    result = {}
    for name in df.columns:
        storage, suggested, distinct, binary = suggest_level(str(name), df[name])
        info = VariableInfo(
            name=str(name), storage=storage, suggested=suggested,
            missing=int(df[name].isna().sum()), distinct=distinct, binary=binary,
        )
        old = previous.get(str(name))
        if old is not None and old.storage == storage and old.confirmed != "unknown":
            info = replace(info, confirmed=old.confirmed, confirmed_in=old.confirmed_in)
        if keep_metadata and old is not None and old.storage == storage:
            # What the data documents about the column stays with it.
            info = replace(info, label=old.label, value_labels=old.value_labels,
                           missing_codes=old.missing_codes, metadata_source=old.metadata_source)
        result[str(name)] = info
    return result


@dataclass
class ResultEntry:
    id: int
    run: object                     # analysis_runs.AnalysisRun
    dataset: str
    rows: int
    created: datetime
    confirmations: tuple[str, ...] = ()
    in_report: bool = False
    # How the result was produced (method key, variable roles, effective
    # options, confirmations) — what a project stores to reproduce it.
    method: str | None = None
    roles: dict | None = None
    options: dict | None = None
    confirms: dict | None = None
    record_id: str | None = None    # saved analysis run in the open project
    restored: bool = False          # loaded from the project, not calculated now
    stale_reasons: tuple[str, ...] = ()
    # What the result was calculated on (Issue #32): the dataset version
    # (SHA-256 of its table), the confirmed level of every variable used,
    # group labels, and how many rows were complete for those variables.
    provenance: dict = field(default_factory=dict)
    task_id: str | None = None      # Stage 36: the research task this run belongs to
    # Stage 36.4: the values the result's charts are drawn from and the
    # researcher's chart views (chart_views.ChartState); None until opened.
    charts: object | None = None
    # Stage 36.8 (K2): the researcher's own entries on this result — the
    # interpretation note and the assumption checks marked as reviewed. A
    # project keeps them with the saved run.
    note: str = ""
    reviewed: frozenset = frozenset()
    # D36: how the program shows the result; never saved. ``wording`` is
    # (run, language, notation, Wording), see ResearchSession.words; ``drawn``
    # is (that Wording, the figure drawn with it or None when it cannot be);
    # ``labels`` are the groups found in the data, see ResearchSession.names.
    wording: tuple | None = field(default=None, repr=False, compare=False)
    drawn: tuple | None = field(default=None, repr=False, compare=False)
    # D40: (run, decimals, the run written with them), see as_reported.
    rewritten: tuple | None = field(default=None, repr=False, compare=False)
    labels: tuple = field(default=(), repr=False, compare=False)

    @property
    def title(self) -> str:
        """The title as the engine wrote it, in English; a page shows
        ``ResearchSession.result_title``."""
        return self.run.title


@dataclass
class ResearchTask:
    """Stage 36 (spec §4): one research question's analysis set-up, kept so
    it can be run again or continued, also after a restart."""

    id: str
    title: str
    goal: str
    selection: dict
    method: str = ""
    options: dict = field(default_factory=dict)
    confirms: dict = field(default_factory=dict)
    hypothesis_id: str | None = None
    state: dict = field(default_factory=dict)


@dataclass(frozen=True)
class AppliedProfile:
    """D54: the own profile whose rules a report follows, in the version it
    had then. Its rules and their places are in the project as a copy
    (``ProjectStore.requirement_profile``)."""

    id: str
    version: int
    fingerprint: str
    name: str = ""
    applied_at: str = ""

    @classmethod
    def from_dict(cls, data) -> "AppliedProfile | None":
        data = data if isinstance(data, dict) else {}
        if not (data.get("id") and data.get("fingerprint")):
            return None
        version = data.get("version")
        return cls(str(data["id"]), version if isinstance(version, int) else 0,
                   str(data["fingerprint"]), str(data.get("name") or ""),
                   str(data.get("applied_at") or ""))


@dataclass(frozen=True)
class ReportSettings:
    """Stage 36.8 (K2): the researcher's choices for the research report,
    kept in the project rather than on the page."""

    title: str = ""
    sections_off: frozenset = frozenset()   # sections left out (new ones are in)
    language: str | None = None             # None: the interface language
    # D34: "point" or "comma"; None: as usual in the report's language.
    numbers: str | None = None
    # D37: margins, spacing and the place of a figure's title in Word files.
    layout: ReportLayout = APA7
    # D40: "calculated" keeps the decimals the engine gives, up to three; None:
    # two, and three for p.
    decimals: str | None = None
    # D38: the figures of the files are black and white.
    grey: bool = False
    # D38: the programme whose guide the settings were taken from, and the day
    # that guide was read: (id, "2026-12-22").
    programme: tuple[str, str] | None = None
    # D54: the researcher's own profile whose rules were applied, instead.
    profile: AppliedProfile | None = None

    def to_dict(self) -> dict:
        chosen = {"numbers": self.numbers} if self.numbers else {}
        if self.decimals:
            chosen["decimals"] = self.decimals
        if self.layout != APA7:
            chosen["layout"] = self.layout.to_dict()
        if self.grey:
            chosen["grey"] = True
        if self.programme:
            chosen["programme"] = dict(zip(("id", "read_on"), self.programme))
        if self.profile:
            chosen["profile"] = asdict(self.profile)
        return {"title": self.title, "sections_off": sorted(self.sections_off),
                "language": self.language, **chosen}

    @property
    def most_decimals(self) -> int | None:
        """The decimals a number of the report has at most, but for p; None:
        as many as the engine gives it."""
        return None if self.decimals == CALCULATED else TWO

    @classmethod
    def from_dict(cls, data: dict | None) -> "ReportSettings":
        data = data if isinstance(data, dict) else {}
        language, numbers = data.get("language"), data.get("numbers")
        programme = data.get("programme")
        programme = programme if isinstance(programme, dict) else {}
        return cls(title=str(data.get("title") or ""),
                   sections_off=frozenset(str(s) for s in data.get("sections_off") or ()),
                   language=language if language in ("en", "lv", "ru") else None,
                   numbers=numbers if numbers in STYLES else None,
                   decimals=CALCULATED if data.get("decimals") == CALCULATED else None,
                   layout=ReportLayout.from_dict(data.get("layout")),
                   grey=data.get("grey") is True,
                   programme=(str(programme["id"]), str(programme.get("read_on") or ""))
                   if programme.get("id") else None,
                   profile=AppliedProfile.from_dict(data.get("profile")))


@dataclass
class ResearchSession:
    df: pd.DataFrame | None = None
    source_name: str = ""
    import_report: object | None = None
    source_path: str | None = None
    # Where the table came from: "file", "sample", "upload", "survey",
    # "prepared" or "classic" — what a project records as its provenance.
    dataset_origin: str = ""
    dataset_survey_id: str | None = None
    variables: dict[str, VariableInfo] = field(default_factory=dict)
    results: list[ResultEntry] = field(default_factory=list)
    report_order: list[int] = field(default_factory=list)
    selected_result: int | None = None
    guided: dict = field(default_factory=dict)       # guided-analysis selections
    tasks: list[ResearchTask] = field(default_factory=list)   # Stage 36 research tasks
    # Stage 36.3: a saved questionnaire by id (set by the application), so
    # item diagnostics can use reverse keys the researcher confirmed.
    questionnaire_loader: Callable[[str], object] | None = field(default=None, repr=False)
    # Stage 36.3: history records of derived variables not yet stored with
    # the dataset version they created (the project stores and clears them).
    pending_transformations: list[dict] = field(default_factory=list, repr=False)
    # Questions with several answers of the dataset in use
    # (``response_sets.ResponseSet``, D42).
    response_sets: list = field(default_factory=list)
    # Stage 36.8 (K2): the report's title, sections and language.
    report: ReportSettings = field(default_factory=ReportSettings)
    # D54: the copy of the own profile that ``report.profile`` names, as the
    # project keeps it (``requirement_apply.snapshot``).
    profile_copy: dict = field(default_factory=dict)
    language: str = "en"
    theme: str = "light"
    corners: str = "windows"
    accent: str = "blue"           # accent colour preset (workspace_tokens.ACCENTS)
    _ids: itertools.count = field(default_factory=lambda: itertools.count(1), repr=False)
    _listeners: list[Callable[[str], None]] = field(default_factory=list, repr=False)
    _digest: tuple | None = field(default=None, repr=False)   # (id(df), shape, SHA-256)

    # ----------------------------------------------------------- events
    def subscribe(self, listener: Callable[[str], None]) -> None:
        self._listeners.append(listener)

    def notify(self, what: str) -> None:
        for listener in list(self._listeners):
            listener(what)

    def clear(self) -> None:
        """Forget the dataset, results and report (switching projects);
        language, theme and listeners stay."""
        self.df = None
        self.source_name = ""
        self.import_report = None
        self.source_path = None
        self.dataset_origin = ""
        self.dataset_survey_id = None
        self.variables = {}
        self.results = []
        self.report_order = []
        self.selected_result = None
        self.guided = {}
        self.tasks = []
        self.pending_transformations = []
        self.response_sets = []
        self.report = ReportSettings()
        self.profile_copy = {}
        self._digest = None
        self.notify("dataset")
        self.notify("results")

    # ---------------------------------------------------------- dataset
    @property
    def has_data(self) -> bool:
        return self.df is not None and not self.df.columns.empty

    def set_dataset(self, df: pd.DataFrame, name: str, *, report=None,
                    path: str | None = None, origin: str | None = None,
                    survey_id: str | None = None) -> None:
        if df is None or df.columns.empty:
            raise ValueError("No variables found in this file.")
        same_columns = self.df is not None and list(self.df.columns) == list(df.columns)
        prepared = origin == "prepared" and self.df is not None
        # A prepared table is made from the table on screen (Stage 36.8, K3):
        # the columns that are still there keep their confirmed levels.
        keep = same_columns or prepared
        # Labels, value labels and missing codes belong to the dataset they
        # came with (review integrity F3): they stay for a prepared version
        # or the same content, never for another file by column name alone.
        same_content = same_columns and not prepared and self._same_table(df)
        same_source = same_columns and (path is not None and path == self.source_path or
                                        survey_id is not None and
                                        survey_id == self.dataset_survey_id)
        if not (prepared or same_content or same_source):
            self.response_sets = self._carried_sets(df, report)
        self.variables = build_dictionary(df, self.variables if keep else None,
                                          keep_metadata=prepared or same_content)
        metadata = getattr(report, "metadata", None)
        if metadata:
            self.set_metadata(metadata, notify=False, replace_all=not prepared)
        self.df = df
        self._digest = None
        self.source_name = name
        self.import_report = report
        self.source_path = path
        self.dataset_origin = origin or ("file" if path else "copy")
        self.dataset_survey_id = survey_id
        self.guided = {}
        self.notify("dataset")
        self.offer_sets(getattr(report, "response_sets", None) or ())

    def _carried_sets(self, df: pd.DataFrame, report) -> list:
        """The questions with several answers of the table before, for another
        table that has their columns: the definitions, to be compared and
        confirmed again (a column of the same name can be another answer).
        What the new data says about its own columns goes first."""
        names = {str(name) for name in df.columns}
        own = {d.columns for d in getattr(report, "response_sets", None) or ()}
        return [replace(d, confirmed={}) for d in self.response_sets
                if set(d.used_columns()) <= names and d.columns not in own]

    def offer_sets(self, definitions) -> None:
        """Questions with several answers that came with the data (from an
        SPSS file, a codebook or a questionnaire). One whose columns are a
        question already is not added again; a questionnaire's own definition,
        which holds, takes the place of one that nobody has confirmed (of
        another questionnaire whose questions have the same keys)."""
        from response_sets import identifier

        sets = list(self.response_sets)
        for d in definitions:
            at = next((i for i, o in enumerate(sets) if o.columns == d.columns), None)
            if at is None and d.source == "questionnaire":
                # The same question as an earlier table had it, where a column
                # stood for another answer (docs D56B.2).
                sets = [o for o in sets if o.holds or o.source != d.source or not set(o.columns) & set(d.columns)]
            if at is None or d.holds and not sets[at].holds:
                others = [other.name for i, other in enumerate(sets) if i != at]
                d = replace(d, name=identifier(d.name, others))
                if at is None:
                    sets.append(d)
                else:
                    sets[at] = d
        if sets != self.response_sets:
            self.set_response_sets(sets)

    def set_response_sets(self, definitions) -> None:
        self.response_sets = list(definitions)
        self.notify("answers")

    def _same_table(self, df: pd.DataFrame) -> bool:
        """Whether ``df`` holds exactly the table on screen (its SHA-256)."""
        import hashlib

        if self.df is None:
            return False
        if df is self.df:
            return True
        table = df.to_csv(index=False, lineterminator="\n").encode("utf-8")
        return hashlib.sha256(table).hexdigest() == self.dataset_sha256()

    def dataset_sha256(self) -> str:
        """SHA-256 of the table on screen, as results record it (its CSV
        text); computed once per table ("" without data)."""
        import hashlib

        if self.df is None:
            return ""
        key = (id(self.df), self.df.shape)
        if self._digest is None or self._digest[:2] != key:
            table = self.df.to_csv(index=False, lineterminator="\n").encode("utf-8")
            self._digest = (*key, hashlib.sha256(table).hexdigest())
        return self._digest[2]

    def add_prepared_columns(self, frame: pd.DataFrame, records: list[dict]) -> None:
        """Use ``frame`` — the table on screen plus the new columns that
        Data → Prepare made — as the new version of the data (Stage 36.8,
        K3). As with :meth:`add_derived_column`, every column that is still
        there keeps its confirmed level; a new column waits for the
        researcher's confirmation, and each step is kept as a history record
        (``kind``, ``params``, ``output_columns``) for the project."""
        if frame is None or frame.columns.empty:
            raise ValueError("No variables found in this file.")
        name = self.source_name or "Dataset"
        # Before the "dataset" event: the project stores them with this version.
        self.pending_transformations.extend(dict(record) for record in records)
        # No source file to read it again from, as for any prepared table; the
        # questionnaire that its answers come from stays known (docs D56C).
        self.set_dataset(frame, name if name.endswith("(prepared)") else f"{name} (prepared)",
                         origin="prepared", survey_id=self.dataset_survey_id)

    def rows_gone(self, survey, numbers, kind: str = "withdrawn") -> None:
        """Responses that were taken back leave the table on screen, in a
        session without a project; the results that used it are marked (docs
        D56C). With a project everything is read from it again."""
        from survey_storage import number_column

        column, before = number_column(survey), self.df
        if before is None or self.dataset_survey_id != survey.survey_id or column not in before.columns:
            return
        kept = before[~before[column].isin(list(numbers))].reset_index(drop=True)
        gone = len(before) - len(kept)
        if not gone:
            return
        reason = f"{'withdrawn' if kind == 'withdrawn' else 'deleted'} {gone} of {len(before)} responses"
        for entry in self.results:
            if entry.dataset == self.source_name and entry.rows == len(before):
                entry.stale_reasons = (*entry.stale_reasons, reason)
                entry.charts, entry.run = None, replace(entry.run, png=None, draw=None)      # they can show one person
        self.df, self._digest = (kept if len(kept) else None), None
        if not len(kept):
            self.source_name, self.dataset_origin, self.dataset_survey_id, self.variables, self.response_sets = "", "", None, {}, []
        self.notify("dataset")
        self.notify("results")

    def add_derived_column(self, frame: pd.DataFrame, column: str, level: str,
                           record: dict) -> None:
        """Use ``frame`` (the dataset with one new derived column) as the new
        version of the data: every other variable keeps its confirmed level,
        the new one gets ``level`` (it is defined by its rule), and the rule
        is kept as a history record. The source columns are not changed."""
        if column not in frame.columns or (self.df is not None and column in self.df.columns):
            raise ValueError(f"{column} must be a new column.")
        if level not in LEVELS:
            raise ValueError(f"Unknown measurement level: {level}")
        name = self.source_name or "Dataset"
        variables = build_dictionary(frame, self.variables)
        variables[column] = replace(variables[column], confirmed=level, confirmed_in="derived")
        self.variables = variables
        self.df = frame
        self._digest = None
        if not name.endswith("(prepared)"):
            name = f"{name} (prepared)"
        self.source_name = name
        self.dataset_origin = "prepared"
        self.pending_transformations.append(dict(record))
        self.notify("dataset")

    def set_metadata(self, metadata: dict, *, notify: bool = True,
                     source: str | None = None, replace_all: bool = False) -> int:
        """Apply documented metadata ({variable: {"label", "value_labels",
        "missing_codes", "source", "measure"}}) to the dictionary. A level the
        file documents ("measure") becomes the *suggested* level only: the
        researcher still confirms it. ``replace_all`` clears the metadata of
        every variable not in ``metadata`` (another dataset's). Returns how
        many variables changed."""
        changed = 0
        metadata = metadata or {}
        if replace_all:
            empty = metadata_fields({})
            for name, info in list(self.variables.items()):
                if name not in metadata and replace(info, **empty) != info:
                    self.variables[name] = replace(info, **empty)
                    changed += 1
        for name, item in metadata.items():
            info = self.variables.get(str(name))
            if info is None or not isinstance(item, dict):
                continue
            fields = metadata_fields(item)
            if source is not None:
                fields["metadata_source"] = source
            measure = item.get("measure")
            if measure in ("nominal", "ordinal", "scale") and info.confirmed == "unknown" \
                    and info.suggested != "id":
                fields["suggested"] = measure
            updated = replace(info, **fields)
            if updated != info:
                self.variables[str(name)] = updated
                changed += 1
        if changed and notify:
            self.notify("metadata")
        return changed

    def metadata(self) -> dict[str, dict]:
        """{variable: documented metadata} of every variable that has some."""
        return {name: info.metadata() for name, info in self.variables.items()
                if info.label or info.value_labels or info.missing_codes}

    def confirm_level(self, name: str, level: str, where: str = "data") -> None:
        if level not in LEVELS:
            raise ValueError(f"Unknown measurement level: {level}")
        info = self.variables[name]
        self.variables[name] = replace(
            info, confirmed=level, confirmed_in=where if level != "unknown" else "",
        )
        self.notify("dictionary")

    def accept_suggestions(self) -> int:
        """Confirm every still-unconfirmed variable from its suggestion."""
        changed = 0
        for name, info in list(self.variables.items()):
            if info.confirmed == "unknown" and info.suggested != "unknown":
                self.variables[name] = replace(
                    info, confirmed=info.suggested, confirmed_in="data-bulk",
                )
                changed += 1
        if changed:
            self.notify("dictionary")
        return changed

    def pending_levels(self) -> int:
        return sum(1 for v in self.variables.values() if v.confirmed == "unknown")

    def level(self, name: str) -> str:
        info = self.variables.get(name)
        return info.confirmed if info else "unknown"

    def missing_cells(self) -> int:
        return int(self.df.isna().sum().sum()) if self.has_data else 0

    def value_summary(self, name: str, language: str = "en") -> str:
        """What a column holds, to confirm its level by its content (Issue #32):
        categories with counts, the codes of a short numeric scale, or the
        range of a quantitative score — never the storage type alone."""
        if not self.has_data or name not in self.df.columns:
            return ""
        series = self.df[name].dropna()
        if series.empty:
            return "—"
        distinct = series.nunique()
        numeric = pd.api.types.is_numeric_dtype(series)
        if distinct == len(series) and distinct > 20:
            from workspace_text import t

            return t(language, "data.values_unique", count=distinct)
        if numeric and distinct > 12:
            low, high = series.min(), series.max()
            fmt = (lambda v: f"{v:g}")
            return f"{fmt(low)} – {fmt(high)}"
        counts = series.value_counts() if numeric else series.astype(str).value_counts()
        order = sorted(counts.index)

        def show(value) -> str:     # 4 rather than 4.0 for the codes of a scale
            return f"{value:g}" if numeric else str(value)

        shown = [f"{show(value)} ({counts[value]})" for value in order[:8]]
        return ", ".join(shown) + (" …" if distinct > 8 else "")

    def group_labels(self, name: str) -> list[str]:
        if not self.has_data or name not in self.df.columns:
            return []
        values = self.df[name].dropna().astype(str)
        return sorted(values.unique().tolist())

    # ---------------------------------------------------------- results
    def add_result(self, run, confirmations=(), *, method: str | None = None,
                   roles: dict | None = None, options: dict | None = None,
                   confirms: dict | None = None, dataset: str | None = None,
                   rows: int | None = None, created: datetime | None = None,
                   record_id: str | None = None, restored: bool = False,
                   provenance: dict | None = None, task_id: str | None = None,
                   hypothesis: dict | None = None) -> ResultEntry:
        """Add a result. ``hypothesis`` (Stage 37.0a) is the snapshot of the
        hypothesis it is calculated as a test of (research_workflow
        .hypothesis_snapshot); it stays with the result's provenance."""
        if provenance is None:
            provenance = {} if restored else self.provenance_for(roles)
        if hypothesis is not None:
            provenance = {**provenance, "hypothesis": dict(hypothesis)}
        entry = ResultEntry(
            id=next(self._ids), run=run, dataset=self.source_name if dataset is None else dataset,
            rows=(0 if self.df is None else len(self.df)) if rows is None else rows,
            created=created or datetime.now(), confirmations=tuple(confirmations),
            method=method, roles=roles, options=options, confirms=confirms,
            record_id=record_id, restored=restored, provenance=provenance, task_id=task_id,
        )
        self.results.append(entry)
        self.selected_result = entry.id
        self.notify("results")
        return entry

    def provenance_for(self, roles: dict | None) -> dict:
        """The facts a result rests on, taken from the table on screen."""
        if self.df is None:
            return {}
        used = []
        for value in (roles or {}).values():
            for name in (value if isinstance(value, (list, tuple)) else [value]):
                if isinstance(name, str) and name in self.df.columns and name not in used:
                    used.append(name)
        levels = {name: self.level(name) for name in used}
        groups = {name: self.group_labels(name)[:12] for name in used
                  if levels[name] in ("nominal", "ordinal")}
        complete = int(self.df[used].notna().all(axis=1).sum()) if used else len(self.df)
        how = {name: self.variables[name].confirmed_in for name in used if name in self.variables}
        return {"dataset_sha256": self.dataset_sha256(), "variables": used,
                "levels": levels, "groups": groups, "complete": complete,
                "rows": len(self.df), "confirmed_in": how}

    # -------------------------------------------- a result as it is shown (D36)
    @property
    def notation(self) -> str:
        """How the program writes the numbers of a result: as the report does
        when that is in the interface's language, else as usual in that
        language."""
        same = self.report.language in (None, self.language)
        return (self.report.numbers if same else None) or usual(self.language)

    def number(self, text: str) -> str:
        """A number the program itself writes beside its results (α of a
        hypothesis, a scale's coefficient), in the notation they have."""
        return NumberStyle(self.notation)(text)

    def names(self, entries) -> tuple:
        """What the researcher named in these results. A result saved before
        D36 did not keep the labels of its groups: they are looked up in the
        data as it is now. A label found nowhere leaves its sentence in English."""
        from research_report import names_in

        for entry in entries:
            facts = entry.provenance or {}
            if not entry.labels and facts.get("groups") is None:
                entry.labels = tuple(
                    label for name, level in (facts.get("levels") or {}).items()
                    if level in ("nominal", "ordinal") for label in self.group_labels(name)[:12])
        return (*names_in(entries), *(entry.labels for entry in entries))

    def words(self, entry: ResultEntry) -> "Wording":
        """The words the program shows a result in: the interface's language,
        whatever language the engine wrote it in. The entry and the project
        keep the engine's own text. A result has one wording as long as its
        run, the language and the notation stay the same: it remembers what
        it has translated, so a page is shown again as fast as in English."""
        from result_language import Wording

        language, notation, kept = self.language, self.notation, entry.wording
        if kept is None or kept[0] is not entry.run or kept[1:3] != (language, notation):
            words = Wording(language, NumberStyle(notation).naming(*self.names([entry])))
            kept = entry.wording = (entry.run, language, notation, words)
        return kept[3]

    def refusal(self, error: Exception) -> str:
        """Why the engine calculated nothing: in the interface's language where
        the sentence has a translation, else as the engine wrote it (docs D55)."""
        from result_language import Wording

        return Wording(self.language, NumberStyle(self.notation).naming(*self.variables))(str(error))

    def result_title(self, entry: ResultEntry) -> str:
        """The name a result has on every page."""
        return self.words(entry)(entry.run.title)

    def task_name(self, task: ResearchTask) -> str:
        """The name of an analysis on every page. The program names it when it
        runs, in the language it has then; that name follows the interface."""
        from research_report import task_names

        latest = self.task_results(task.id)[-1:]
        names = task_names(task, latest[0]) if latest else {}
        return names.get(self.language, task.title)

    # ------------------------------------------- the researcher's entries
    def set_note(self, entry_id: int, note: str) -> None:
        """The researcher's interpretation note on a result (listeners save it)."""
        entry = self.result(entry_id)
        if entry is not None and entry.note != (note or ""):
            entry.note = note or ""
            self.notify("notes")

    def set_reviewed(self, entry_id: int, assumption: str, reviewed: bool) -> None:
        """Mark one assumption check of a result as reviewed, or not."""
        entry = self.result(entry_id)
        if entry is None:
            return
        checks = set(entry.reviewed)
        (checks.add if reviewed else checks.discard)(assumption)
        if frozenset(checks) != entry.reviewed:
            entry.reviewed = frozenset(checks)
            self.notify("notes")

    def update_report(self, *, save: bool = True, **changes) -> ReportSettings:
        """Change the report settings. ``save=False`` keeps a change in the
        session only (the title while it is typed); listeners save it on
        the next saved change or :meth:`notify` of ``report_settings``."""
        settings = replace(self.report, **changes)
        if settings != self.report:
            self.report = settings
            if save:
                self.notify("report_settings")
        return settings

    # ------------------------------------------------------ research tasks
    def task(self, task_id: str | None) -> ResearchTask | None:
        return next((t for t in self.tasks if t.id == task_id), None)

    def save_task(self, task: ResearchTask) -> ResearchTask:
        """Add the task or replace the one with its id; listeners save it."""
        for index, existing in enumerate(self.tasks):
            if existing.id == task.id:
                self.tasks[index] = task
                break
        else:
            self.tasks.append(task)
        self.notify("tasks")
        return task

    def save_charts(self, entry_id: int) -> None:
        """The chart views of a result changed; listeners store them."""
        if self.result(entry_id) is not None:
            self.notify("charts")

    def task_results(self, task_id: str) -> list[ResultEntry]:
        return [entry for entry in self.results if entry.task_id == task_id]

    def result(self, entry_id: int | None) -> ResultEntry | None:
        return next((r for r in self.results if r.id == entry_id), None)

    def replace_run(self, entry_id: int, run) -> None:
        entry = self.result(entry_id)
        if entry is not None:
            entry.run = run
            self.notify("results")

    def toggle_report(self, entry_id: int) -> bool:
        entry = self.result(entry_id)
        if entry is None:
            return False
        entry.in_report = not entry.in_report
        if entry.in_report:
            self.report_order.append(entry_id)
        else:
            self.report_order = [i for i in self.report_order if i != entry_id]
        self.notify("report")
        return entry.in_report

    def move_in_report(self, entry_id: int, step: int) -> None:
        order = self.report_order
        if entry_id not in order:
            return
        index = order.index(entry_id)
        target = max(0, min(len(order) - 1, index + step))
        order.insert(target, order.pop(index))
        self.notify("report")

    def report_entries(self) -> list[ResultEntry]:
        return [e for e in (self.result(i) for i in self.report_order) if e is not None]

    def as_reported(self, entry: ResultEntry) -> ResultEntry:
        """The result as the files of the report write it (D40): the same
        result, its texts and tables written again with the report's decimals.
        The entry itself where nothing changes, and for a result read from the
        project that has not been calculated again (ProjectBinding.writable)."""
        run, most, kept = entry.run, self.report.most_decimals, entry.rewritten
        if kept is None or kept[0] is not run or kept[1] != most:
            again = getattr(run, "with_decimals", None)
            kept = entry.rewritten = (run, most, again(most) if again else run)
        return entry if kept[2] is run else replace(entry, run=kept[2])

    def combined_report(self, study_title: str = "",
                        numbers: "NumberStyle | Wording" = PROGRAM) -> str:
        """Plain-text report made ONLY of the engine's own report texts, in the
        language and notation of ``numbers`` (D34, D35)."""
        from research_report import _reasons, text

        language = getattr(numbers, "language", "en")
        parts = []
        if study_title.strip():
            parts += [study_title.strip(), "=" * len(study_title.strip()), ""]
        for number, entry in enumerate(map(self.as_reported, self.report_entries()), start=1):
            title = numbers(entry.run.title) if language != "en" else entry.run.title
            heading = f"{number}. {title}"
            parts += [
                heading, "-" * len(heading),
                text(language, "plain_line", name=source_name(language, entry.dataset),
                     rows=entry.rows,
                     when=f"{entry.created:%Y-%m-%d %H:%M}"),
            ]
            if entry.stale_reasons:
                parts.append(text(language, "stale",
                                  reasons=_reasons(language, entry.stale_reasons)))
            parts += ["", numbers(entry.run.report.strip()), ""]
        return "\n".join(parts).rstrip() + "\n"
