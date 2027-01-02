> **Status (2026-12-23, D44):** the program shows *SAYVIQ*, the owner's working name. *SAI* in these documents is the codename they were written under.
>
> **Before that (2026-12-21, D25):** *SAI* is a temporary internal codename until the owner approves a distinct public product name: a competing statistics program is named *SAI Statistics* (see the competitive analysis addendum in [`independent_product_ux_audit.md`](./independent_product_ux_audit.md), §6). Irreversible public branding and distribution under the SAI name are deferred. The name shown in the application is written once, in `app_identity.py` (`docs/product/sai/IMPLEMENTATION_DECISIONS.md`, D25). The text below is preserved as written.

> **Preservation & Visual Provenance Note:** Preserved verbatim from the independent audit of Stage 37 integration commit `fb00e61` (only machine-local URI links and absolute asset paths were converted to portable GitHub relative paths; no audit findings or limitations were altered). All embedded interface wireframes, brand boards, and mockups in this document are **illustrative design mockups**; for an **actual live Stage 37 product screenshot**, see [`actual_stage37_help_live.png`](./assets/actual_stage37_help_live.png) and the index in [`README.md`](./README.md).

# SAI — Scientific Analysis Interface
## Product Identity, Visual System, About Screen & Backward-Compatible Migration Plan

> [!NOTE]
> **Independence Notice:** **SAI — Scientific Analysis Interface** (pronounced *"Sai"*) is an independent research software product published by **APEFO** (`https://apefo.ltd`). It is **not** YNVAR and must maintain a separate brand identity, positioning, documentation, and roadmap. This specification is a **read-only design and migration blueprint**; no repository files have been modified.

---

## 1. Brand Positioning & Strategic Guardrails

| Element | Specification |
|---|---|
| **Product Name** | **SAI** *(pronounced "Sai")* |
| **Full Name** | **Scientific Analysis Interface** |
| **Proposed Tagline** | *Research with clarity.* |
| **Publisher / Developer Brand** | **APEFO** *(confirm legal display vs `APEFO LTD` — see §6)* |
| **Official Website** | `https://apefo.ltd` |
| **Category** | Local-first desktop workspace for academic research, statistical analysis, psychometrics, and reproducible scientific reporting. |
| **Brand Personality** | **Credible · Restrained · Precise · Accessible · Researcher-Autonomous** |
| **Explicit Visual Anti-Patterns** | **No** AI sparkles/stars, **no** neon cyan/purple gradients, **no** chatbot bubbles, **no** glossy 3D glassmorphism, **no** excessive pill-rounding (`≤6px` controls, `≤8px` dialogs), **no** marketing hype inside the application chrome. |

### Institutional Credibility Principle

University lecturers, thesis supervisors, and ethics committees judge statistical software within five seconds of opening it. If an interface looks like a consumer AI startup toy, academics distrust its numbers. SAI's visual language should feel closer to a **precision laboratory instrument, Swiss scientific monograph, or institutional reference manual** — quiet surfaces, high-contrast tabular numerals, restrained semantic accents, and total visual transparency.

---

## 2. Three Alternative Visual Identity Concepts

![Illustrative Mockup — Three Visual Identity Concepts for SAI — Scientific Analysis Interface](./assets/sai_brand_concepts.jpg)
*Figure 1: Three restrained, academic visual identity concepts for SAI — Scientific Analysis Interface (APEFO), showing primary marks, wordmark lockups, flat light/dark palette chips, and 32px application icon previews.*

### Concept 1: Precision Instrument *(Recommended)*

- **Visual Metaphor**: A calibrated coordinate axis paired with confidence-interval crossbars — immediately signifying **measurement, statistical estimation, and empirical uncertainty** rather than generic charts or AI hype.
- **Wordmark & Application Icon**: Crisp geometric sans-serif **SAI** (high legibility alongside Windows Segoe UI) locked up with tracked subtitle *Scientific Analysis Interface*. App icon is a sharp `6px`-radius **Prussian Navy (`#163A5F`)** square carrying a clean white geometric calibration axis and balanced confidence-interval bars.
- **Typography**: System-native **Segoe UI** / **Segoe UI Variable** (Windows) with full Latvian diacritic and Cyrillic fallback (`Tahoma`, `Noto Sans`, `DejaVu Sans`) and tabular numerals (`tnum`) for all statistical tables; **Times New Roman** / **Calibri** preserved for APA 7 Word exports.
- **Color Palette (Light & Dark)**: Cool archival slate canvas (`#F6F7F9`), crisp paper surfaces (`#FFFFFF`), deep **Prussian Navy** primary (`#163A5F` light / `#84B2E6` dark), **Verification Teal-Green** (`#1D6F5C` light / `#63C7AE` dark) for verified states, deep obsidian ink (`#14181F` light / `#EAEEF4` dark).
- **Strengths**: Instantly recognizable at `16px` Windows taskbar scale; authoritative across psychology, medicine, social sciences, and STEM; transitions cleanly from existing `workspace_tokens.py` blue tokens without alienating current testers.
- **Weaknesses**: Conservative navy palette requires disciplined typographic hierarchy so it feels distinctive rather than generic corporate blue (achieved by shifting from Stage 37's saturated `#1F5BC4` bright blue to deeper institutional `#163A5F` Prussian Navy).

### Concept 2: Graphite Monograph

- **Visual Metaphor**: Editorial scientific publishing and statistical distributions — a triple-line symmetric distribution curve forming an architectural `A`-monogram crossed by a single restrained vermilion median bar.
- **Wordmark & Application Icon**: High-contrast editorial serif **SAI** paired with crisp sans-serif subtitle on warm archival paper (`#FAF9F6`), obsidian ink (`#1A1E24`), and muted academic terracotta/vermilion (`#9E3B2E`) accent.
- **Typography**: Editorial serif display headings (optional system Georgia / Cambria for brand/splash/About only) with Segoe UI for dense UI controls.
- **Strengths**: Exceptionally refined, distinctive, and memorable; stands apart from every blue statistical tool (SPSS, jamovi, JASP, RStudio).
- **Weaknesses**: Light-surface app icon (`#FAF9F6` with thin border) loses visual punch on light Windows 11 taskbars unless inverted to dark obsidian; fine triple-line curve blurs slightly at `16px` tray/titlebar sizes; muted vermilion (`#9E3B2E`) sits dangerously close to semantic `danger`/`error` red in statistical warnings.

### Concept 3: Nordic Calibration

- **Visual Metaphor**: Technical laboratory calibration reticle — clean intersecting orthogonal axes with a calibrated regression/diagonal line and single data node on deep **Spruce Teal (`#0F5C5C`)**.
- **Wordmark & Application Icon**: Neutral geometric sans-serif **SAI** on cool alabaster (`#F4F7F7`) and deep slate dark mode (`#131A1C`), using `#0F5C5C` Spruce Teal as the sole institutional accent.
- **Strengths**: Ultra-clean Scandinavian laboratory sensibility; zero confusion with SPSS blue or JASP blue; harmonious in both light and dark modes.
- **Weaknesses**: Fine reticle grid lines must be aggressively simplified for `16px` icon sizes or they alias into noise on 100% DPI Windows displays; teal can subtly blend with semantic `success` green badges unless warning/success colors are carefully separated.

---

## 3. Recommended Brand Direction & Visual System

### Recommendation: **Concept 1 — Precision Instrument**

**Precision Instrument** is the strongest foundation for **SAI — Scientific Analysis Interface** because:
1. **Unmistakable `16px`–`256px` Icon Clarity**: The bold orthogonal axis + two clean confidence-interval bars hold crisp geometry at Windows `16px` titlebar/tray size, `32px` taskbar size, and `256px` high-DPI desktop shortcut scale.
2. **Zero Semantic Color Collisions**: Deep Prussian Navy (`#163A5F`) cleanly separates primary interactive chrome from Success (`#1D6F5C`), Caution/Amber (`#8C5200`), and Error/Danger (`#B42318`) — essential in statistical software where assumption warnings and confirmation flags must stand out unmistakably.
3. **Institutional Trust Across Disciplines**: Equally credible in a psychology department thesis defense, a hospital clinical-research workstation, or a university computer lab.
4. **Drop-In Token Compatibility**: Maps 1:1 onto `workspace_tokens.py`'s existing `Palette` dataclass and automated WCAG contrast test suite (`tests/test_workspace_tokens.py`).

### Proposed Application Icon, Taskbar, Installer & Export Surfaces

![Illustrative Mockup — Proposed SAI Application Icon, Scaling Tests, Installer Header, and Export Stamp](./assets/sai_icon_and_surfaces.jpg)
*Figure 2: Recommended Precision Instrument icon specification (`256px` down to `16px` on Light & Dark surfaces), Windows 11 taskbar legibility preview, restrained Inno Setup installer welcome header, and quiet APA 7 export/chart brand stamp. (Illustrative visual spec mockup; exact copyright entity `APEFO` vs `APEFO LTD` and build year `2026` governed by product owner confirmation and `build_info.json`.)*

### Icon Production Specification (Windows Multi-Size `.ico` + Vector Master)

- **Master Source**: Single clean SVG (`assets/sai_icon.svg`) on a `256×256` integer grid (`6px` corner radius on square tile, or `48px` radius at `256px` = ~18.7% optical squircle/square ratio matching Windows 11 Fluent icon guidelines without excessive bubble rounding).
- **Optical Simplification by Size** (bundled inside `assets/sai.ico` for Windows Explorer, taskbar, shortcuts, and Inno Setup):
  - `256×256` & `64×64`: Full axis + two confidence-interval bars with crisp `12px` (at 256) / `3px` (at 64) stroke weight.
  - `32×32` & `24×24`: Slightly heavier optical strokes (`2px`), simplified caps for razor-sharp taskbar rendering at 100%–150% DPI.
  - `16×16`: Simplified bold crosshair + two minimal interval ticks snapped strictly to integer pixel boundaries (`1px`–`2px`) to eliminate sub-pixel blur.
- **Monochrome / High-Contrast Variant**: Pure white mark on `#000000` (and pure black on `#FFFFFF`) for Windows High Contrast themes and monochrome APA print headers.

### WCAG 2.1 Verified Light & Dark Theme Token System

Every pair below was mathematically verified using the codebase's exact `workspace_tokens.contrast_ratio` formula (WCAG AA requires `≥4.5:1` for normal text and `≥3.0:1` for UI outlines; every primary/body pair below exceeds **AAA ≥7.0:1**):

| Token Role | Light Hex | Light Contrast Check | Dark Hex | Dark Contrast Check |
|---|---|---|---|---|
| `canvas` | `#F6F7F9` | Window background | `#14181F` | Window background |
| `surface` | `#FFFFFF` | Panes, modals, tables | `#1B2029` | Panes, modals, tables |
| `surface_alt` | `#EEF1F5` | Sidebar, table headers, status bar | `#222934` | Sidebar, table headers, status bar |
| `text` | `#14181F` | **17.79:1** on surface / **16.60:1** on canvas | `#EAEEF4` | **14.03:1** on surface / **15.28:1** on canvas |
| `text_secondary` | `#3D4756` | **9.40:1** on surface | `#BFC7D4` | **9.60:1** on surface |
| `text_muted` | `#596577` | **5.91:1** on surface / **5.51:1** on canvas | `#9AA5B5` | **6.55:1** on surface / **7.14:1** on canvas |
| `accent` (Primary) | `#163A5F` | **11.64:1** on surface / **10.86:1** on canvas | `#84B2E6` | **7.39:1** on surface / **8.04:1** on canvas |
| `accent_hover` | `#102B47` | Hover/active primary | `#A2C5EE` | Hover/active primary |
| `on_accent` | `#FFFFFF` | **11.64:1** on accent | `#0D1B2A` | **7.86:1** on accent |
| `accent_subtle` / `on_accent_subtle` | `#E6EEF6` / `#102B47` | **12.29:1** pair | `#1E3046` / `#D6E6F7` | **10.55:1** pair |
| `success` | `#1D6F5C` | **6.03:1** on surface | `#63C7AE` | **8.02:1** on surface |
| `warning` | `#8C5200` | **6.32:1** on surface | `#E8B654` | **8.75:1** on surface |
| `danger` | `#B42318` | **6.57:1** on surface | `#F29489` | **7.29:1** on surface |
| `border_strong` | `#737E8F` | **4.11:1** on surface (≥3:1 UI pass) | `#778499` | **4.31:1** on surface (≥3:1 UI pass) |

### Installer, Boot Screen, Update & Exported Document Branding

- **Native Boot & Startup Splash (`pyproject.toml` + `app.py`)**: Light neutral surface (`#F6F7F9`), crisp SAI mark, Prussian Navy spinner (`#163A5F`), quiet message `"Starting SAI — Scientific Analysis Interface…"` (localized in EN/LV/RU; dark boot theme respected when system dark mode is active).
- **Windows Inno Setup Installer**: Clean white wizard surface, `164×314` solid Prussian Navy left sidebar bitmap carrying the white SAI emblem and wordmark, zero stock photos, localized in **English, Latvian, and Russian**.
- **In-App Update Banner & Dialog (`update_ui.py`)**: Restrained top notice bar or modal inside `About SAI` — `"SAI 1.1.0 is available · Your projects and data stay untouched."` with `What's new`, `Update now`, and `Later`.
- **Exported Documents & Charts**:
  - **APA 7 Word Reports (`.docx`)**: Never stamp intrusive logos onto APA manuscripts (violates journal submission standards!). Keep a single quiet provenance line in the appendix/metadata: `"Generated by SAI {version} on {date} · apefo.ltd"`.
  - **APA Figures (`.png` / `.svg`)**: Zero visible watermark on the figure canvas; embed clean PNG `Software` / SVG `<metadata>` tag: `"SAI — Scientific Analysis Interface {version} (apefo.ltd)"`.
  - **Excel / SPSS / R Syntax Exports**: Provenance sheet & comment header: `"SAI {version} (Scientific Analysis Interface)"` — while keeping legacy SRA marker recognition on import (see §5).

---

## 4. Annotated `About SAI` Design Specification

### Placement & Desktop Discoverability

Currently, **Help & privacy** contains zero version or product-identity information; users must scroll to Section 8 of **Settings** to find `"About and updates"`. Under the redesigned desktop architecture:
- **Primary Entry**: Top Menu Bar → **`Help → About SAI`** (following universal Windows/macOS desktop conventions).
- **Secondary Entries**: (1) Dedicated `"About SAI"` button at the top of the `Help & privacy` page; (2) clickable compact version link (`SAI 1.0.0`) at the bottom of the sidebar or inside `Settings → Updates & Diagnostics`.
- **Keyboard Accessibility**: Opens centered modal (`max-width: 560px`, bounded scroll at 175% Windows DPI), initial focus lands on `Close` (safe default), `Esc` closes cleanly, all metadata values selectable for support copy-paste, plus a subtle `"Copy diagnostics info"` action for issue reports.

![Annotated About SAI Desktop Dialog Mockup](./assets/about_sai_mockup.jpg)
*Figure 3: Annotated desktop mockup of the `About SAI` modal dialog (`Help → About SAI`), showing clean build-metadata grid, inline update check, restrained academic copy, link bar, and owner-confirmation callouts.*

### Data Source-of-Truth & Owner Confirmation Matrix

| UI Field | Exact Runtime Source of Truth | Never Hardcode / Owner Confirmation Flag |
|---|---|---|
| **Logo & Product Name** | `assets/sai_icon.svg` + `app_identity.DISPLAY_NAME` (`"SAI"`) / `FULL_NAME` (`"Scientific Analysis Interface"`) | Keep separate from immutable `APP_ID` & `INSTALLER_APP_ID`! |
| **Version, Build & Commit** | `app_identity.build_info()` → `build_info.json` (`version`, `build`, `commit[:7]`, `built_at`) | Never display hardcoded strings; source checkouts honestly display `Channel: Source checkout`. |
| **Release Channel** | `build_info.channel` (`Stable` / `Preview` / `Source checkout`) | Reflects installed build; displays `Code-signed build` vs `Unsigned preview build` honestly from `build_info.signed`. |
| **Project Schema Version** | `project_store.SCHEMA_VERSION` (`Schema 6`) | Aids support troubleshooting for `.sra` backup compatibility. |
| **Developer / Publisher** | `APEFO` *(and certificate subject when signed)* | **[Owner Confirm]** Confirm whether display reads `APEFO` vs `APEFO LTD` (note `main/LICENSE` says `APEFO LTD`). |
| **Copyright Notice** | `© 2026 APEFO` | **[Owner Confirm]** Align copyright holder string across `LICENSE`, `pyproject.toml`, installer, and About dialog. |
| **Official Website & Links** | `https://apefo.ltd`, Documentation, Changelog, Feedback / Report an Issue, License & Third-Party Notices | **[Owner Confirm]** Do **not** ship dead `apefo.ltd/*` sub-URLs! Until dedicated web pages are live, point Changelog & Issue Reporting to verified GitHub URLs (`APEFO-LTD/statistical-research-assistant/releases`, `/issues`) and License & Third-Party Notices to a bundled offline local viewer (`licenses.md` generated by `tools/build_sbom.py`). |
| **Update Status & Action** | `update_client` state (`updates/state.json`) + live `Check for updates` action | Preserves existing offline-safe privacy notice (`"downloads a small public manifest; sends no research data"`). |
| **Privacy & Scientific Responsibility** | Localized concise 2-sentence statement | Explicitly affirms local-first processing and researcher responsibility for statistical choices and interpretations. |

### Multilingual Copy Specification (EN / LV / RU)

> [!NOTE]
> Latvian (LV) and Russian (RU) strings below are **structured drafts requiring native-speaker review** prior to public release.

| Field | English (`en`) | Latviešu (`lv`, draft) | Русский (`ru`, draft) |
|---|---|---|---|
| **Menu / Dialog Title** | About SAI | Par SAI | О программе SAI |
| **Full Name** | Scientific Analysis Interface | Scientific Analysis Interface | Scientific Analysis Interface |
| **Tagline** | Research with clarity. | Pētniecība ar skaidrību. | Исследования с ясностью. |
| **Description** | Integrated workspace for academic research, statistical analysis, psychometrics, and reproducible scientific reporting. | Integrēta darba vide akadēmiskiem pētījumiem, statistiskajai analīzei, psihometrijai un reproducējamai zinātniskai ziņošanai. | Интегрированная среда для академических исследований, статистического анализа, психометрии и воспроизводимой научной отчётности. |
| **Version / Build** | Version {version} (Build {build} · {commit}) | Versija {version} (Būvējums {build} · {commit}) | Версия {version} (Сборка {build} · {commit}) |
| **Channel** | Release channel: Stable / Preview | Laidienu kanāls: Stabilais / Priekšskatījums | Канал выпусков: Стабильный / Предварительный |
| **Publisher** | Publisher: APEFO | Izdevējs: APEFO | Издатель: APEFO |
| **Copyright** | © 2026 APEFO | © 2026 APEFO | © 2026 APEFO |
| **Update Status** | Up to date · Check for updates | Ir jaunākā versija · Meklēt atjauninājumus | Установлена последняя версия · Проверить обновления |
| **Links** | Website · Documentation · Changelog · Report an issue · License & Third-Party Notices | Tīmekļa vietne · Dokumentācija · Izmaiņu žurnāls · Ziņot par kļūdu · Licence un trešo pušu paziņojumi | Сайт · Документация · Журнал изменений · Сообщить о проблеме · Лицензия и сторонние компоненты |
| **Privacy & Responsibility** | Local-first analysis: your datasets, questionnaires, and projects stay on this computer unless you export them or explicitly send a previewed AI request. Methodological choices, assumption checks, and scientific interpretations remain the researcher's responsibility. | Darbs lokāli: jūsu datu kopas, anketas un projekti paliek šajā datorā, ja vien tos neeksportējat vai skaidri neapstiprināt MI pieprasījumu. Par metodoloģiskajām izvēlēm, pieņēmumu pārbaudēm un zinātnisko interpretāciju atbild pētnieks. | Локальная обработка: ваши наборы данных, анкеты и проекты остаются на этом компьютере, пока вы сами не экспортируете их или не подтвердите просмотр запроса к ИИ. Методологические решения, проверка допущений и научная интерпретация остаются ответственностью исследователя. |

---

## 5. Backward-Compatible Branding Migration Plan (SRA → SAI)

A naive find-and-replace from `"Statistical Research Assistant"` / `"SRA"` to `"SAI"` **would break live upgrades, orphan user projects and saved API keys, break `.sav` round-trip imports, and cause the auto-updater to reject new releases**. Every identifier below was traced directly in Stage 37 source code.

### 5.1 What MUST Stay Frozen (Never Break Existing Users)

| System Component | Exact File & Symbol | Current Value | Migration Rule |
|---|---|---|---|
| **Inno Setup Upgrade Identity** | `app_identity.py:22` (`INSTALLER_APP_ID`), `StatisticalResearchAssistant.iss:43` | `{8467540D-B8DC-4046-A878-0EE29F330E63}` | **FREEZE FOREVER.** Keeping the identical GUID guarantees upgrading from SRA → SAI cleanly replaces the installed program instead of creating duplicate entries in Windows Apps & Features. |
| **User Data Directory** | `app_paths.py:28` (`APP_FOLDER`) | `%LOCALAPPDATA%\StatisticalResearchAssistant` | **KEEP DEFAULT PATH.** Never silently move user projects, SQLite databases, or `settings.json`. Optional Phase 3 clean installs may only consider a new folder if existing SRA folders are automatically detected and used in place — simplest and safest is keeping `%LOCALAPPDATA%\StatisticalResearchAssistant` permanently (matching how VS Code keeps `.vscode` / JetBrains keeps legacy IDs). |
| **Windows Credential Manager Namespace** | `secret_store.py:16` (`SERVICE`) | `StatisticalResearchAssistant` | **KEEP (or Dual-Read).** Changing `SERVICE` silently wipes researchers' saved AI provider API keys. Keep reading/writing `StatisticalResearchAssistant` (or read legacy first and migrate transparently on save). |
| **Project Backup File Extension** | `project_store.py:1030`, `workspace_projects.py:56` | `.sra` | **KEEP `.sra` SUPPORT PERMANENTLY.** Crucially, `.sai` collides globally on Windows with **PaintTool SAI** canvas files! Either keep `.sra` permanently as SAI's archive extension (recommended) or adopt a non-colliding extension (e.g., `.saiproj`) while continuing to open `.sra` forever. |
| **Legacy Preview Migration Scanner** | `legacy_data.py:39` (`PREVIEW_FOLDER`) | `("Your Company", "Statistical Research Assistant", "data")` | **FREEZE FOREVER.** Only exists to rescue old pre-Stage-35 portable data. |
| **Environment Variable Hooks** | `app_paths.py`, `user_settings.py`, `update_ui.py`, `ocr_runtime.py` | `SRA_DATA_DIR`, `SRA_UI`, `SRA_LOG_DIR`, `SRA_UPDATE_CHECK`, `SRA_OCR_RUNTIME_DIR` | **DUAL-SUPPORT.** If `SAI_*` env vars are introduced, always fall back to `SRA_*` so CI harnesses, portable scripts, and university IT deployments never break. |
| **SPSS `.sav` Round-Trip Marker** | `data_loader.py:29` (`SAV_EXPORT_MARK`) | `"Statistical Research Assistant export"` | **DUAL-RECOGNIZE.** Recognize **both** `"Statistical Research Assistant export"` and `"SAI export"` when reading `.sav` notes to restore original long variable names. |

### 5.2 Staged Safe Migration for Coupled Identifiers (Updater & Running Mutex)

| System Component | File & Symbol | Compatibility Trap | Safe 2-Release Bridge Strategy |
|---|---|---|---|
| **Update Manifest `app_id` & Endpoints** | `app_identity.py:19,30–34`, `update_manifest.py:44` | Existing installed SRA builds validate `manifest.app_id == "StatisticalResearchAssistant"`, `format == "sra-update/1"`, and poll `sra-update-stable.json` / `sra-update-preview.json`. Switching early triggers `error.wrong_app`. | **Release N (Bridge Release — SAI 1.0):** Keep `APP_ID = "StatisticalResearchAssistant"`, `ENVELOPE_FORMAT = "sra-update/1"`, and publish `sra-update-*.json` pointing to the new SAI installer (while also adding `APEFO-LTD` repo URLs and dual-accepting future `SAI` `app_id`). **Never** delete `sra-update-*.json` while SRA 1.0 installs remain active. |
| **Running Process Mutex** | `app_identity.py:27`, `StatisticalResearchAssistant.iss:37` | During an in-app SRA → SAI upgrade, the closing SRA process holds `StatisticalResearchAssistant.Running`. If the new SAI installer only waits on `SAI.Running`, it could overwrite files while SRA is still open. | Keep `StatisticalResearchAssistant.Running` in Inno Setup `CheckForMutexes` alongside any new `SAI.Running` mutex (`CheckForMutexes('StatisticalResearchAssistant.Running,SAI.Running')`). |
| **Executable & Install Folder Name** | `StatisticalResearchAssistant.iss:36,56`, `tools/build_installer.py:37` | `UsePreviousAppDir=yes` preserves existing users' install dir; changing `AppExe` from `StatisticalResearchAssistant.exe` to `SAI.exe` works smoothly *only* if `[InstallDelete]` cleans the old `.exe` and Start Menu/Desktop shortcuts are updated cleanly. | In Stage 38's `SAI.iss`: keep `AppId` identical, add `[InstallDelete]` entry for `{app}\StatisticalResearchAssistant.exe` and old Start Menu `.lnk` shortcut, create new `SAI — Scientific Analysis Interface` Start Menu & optional Desktop shortcuts pointing to `SAI.exe`, and update `tools/check_installed_app.py`, `tools/check_gui_startup.py`, and `tools/windows_gui_e2e.py`. |

### 5.3 Safe Visible Branding Surface Rollout (Zero-Breakage Checklist)

| Touchpoint | Exact Files to Update | Target SAI Display |
|---|---|---|
| **Window Title & Sidebar Header** | `app.py:74,182`, `research_app.py:134`, `workspace_app.py:29`, `workspace_text.py:18`, `localization_extended.py:588` | Window title: `"SAI — Scientific Analysis Interface"`; Sidebar compact lockup: SAI mark + `"SAI"` + muted `"Scientific Analysis Interface"`. |
| **Native Boot Screen & EXE Properties** | `pyproject.toml:10–11,49–50`, `.github/workflows/windows-*.yml` (`--product`, `--artifact`) | `company = "APEFO"`, `copyright = "Copyright (c) 2026 APEFO"`, `startup_message = "Starting SAI…"`, product `"SAI — Scientific Analysis Interface"`. |
| **Windows Installer & Start Menu** | `packaging/windows/StatisticalResearchAssistant.iss` (or `SAI.iss`), `tools/build_installer.py` | Display name `"SAI — Scientific Analysis Interface"`, Publisher `"APEFO"`, URLs `https://apefo.ltd` + `APEFO-LTD/statistical-research-assistant`, installer filename `SAI-{version}-Setup.exe`, **add Latvian `[Languages]`**. |
| **About Dialog & Updates UI** | New `about_ui.py` (accessible from `Help → About SAI`) + `update_ui.py` | Full `About SAI` modal (§4), localized EN/LV/RU, `User-Agent: SAI/{version}` (`update_client.py:99`, `ai_providers.py:103`). |
| **Exported Metadata** | `report_docx.py:57,77,97`, `apa_figures.py:154`, `data_export.py:936,1549`, `export_bundle.py:350` | `"Generated by SAI {version}…"` / `"SAI {version} (apefo.ltd)"` (with dual-recognition in `data_loader.py` for old `.sav` exports). |
| **SBOM & OCR Attribution** | `tools/build_sbom.py:186`, `tools/prepare_windows_ocr_runtime.py:179,221` | `"SAI — Scientific Analysis Interface"` + accurate third-party & OCR notices. |
| **GitHub Repository & Docs** | `README.md`, `ROADMAP.md`, GitHub repo description/topics, release notes | Update copy to **SAI — Scientific Analysis Interface (by APEFO)**; keep repository slug `APEFO-LTD/statistical-research-assistant` (or verify GitHub redirects before any repo rename, since updater endpoints depend on the URL!). |

---

## 6. Naming, Trademark, Licensing & Legal Verification Register

> [!WARNING]
> **Not Legal Advice:** The items below are practical IP, ecosystem, and compliance risks identified during this audit that require confirmation by the product owner and, prior to commercial or broad institutional distribution, qualified IP/software licensing counsel.

| Risk Area | Severity | Specific Finding Requiring Verification | Practical Mitigation |
|---|---|---|---|
| **1. Desktop Software Name & Extension Collision: `PaintTool SAI`** | **High** | **PaintTool SAI** (SYSTEMAX Software Development) is one of the world's most well-known Windows desktop apps, universally nicknamed `"SAI"` (`sai.exe`, `.sai` / `.sai2` files). Search results for `"SAI download Windows"` or `"SAI software"` are heavily dominated by PaintTool SAI. | Always pair **"SAI — Scientific Analysis Interface"** in installer titles, window titles, SEO/web copy, and academic citations; **never** claim the `.sai` file extension (keep `.sra` or use `.saiproj`); consider executable name `SAI-Analysis.exe` or `SAI.exe` after assessing collision impact. |
| **2. Class 9 / Class 42 Trademark Clearance (`SAI`, `APEFO`)** | **High** | No formal EUIPO, UKIPO, USPTO, or Latvian Patent Office trademark clearance search has been conducted for **SAI** or **Scientific Analysis Interface** in Nice Class 9 (downloadable scientific/statistical software) or Class 42 (SaaS/scientific analysis). Phonetic/visual proximity to **SAS** (statistical software) and academic acronyms ("SAI") should also be screened. | Run a formal EUIPO/UKIPO/USPTO Class 9 & 42 clearance check before investing in public marketing, university procurement, or domain-wide branding. |
| **3. License State Mismatch (`main` vs Stage 37 Branch)** | **High** | Commit `95900da` added an **MIT License** (`Copyright (c) 2026 APEFO LTD`) to `main` (which is still at Stage 31 and still lists GPL-3.0 `pingouin` in `requirements.txt`!), whereas `claude/stage37-integration` removed `pingouin` from runtime lock specifically to permit MIT/Apache-2.0 but has **no `LICENSE` file yet**. | Merge Stage 37 onto `main` promptly (removing `pingouin` from `main`'s runtime lock) so the MIT license matches the actual runtime dependency graph, and confirm MIT vs Apache-2.0 with the owner. |
| **4. Bundled OCR Runtime GPL/LGPL Obligations** | **High** | Even without `pingouin`, the bundled offline Windows OCR runtime (`Tesseract` Apache-2.0 + `jbigkit` GPL-2.0+ + `libiconv`/`libintl`/`libunistring`/`libidn2` LGPL + GCC runtime) executes as a separate process. Shipping it inside `SAI-Setup.exe` requires shipping license notices (`licenses.md`) **and** corresponding source code or a compliant written offer on every public release. | Attach the OCR runtime corresponding-source archive (or verified source-offer text) to every public GitHub release and expose `licenses.md` inside `About SAI → License & Third-Party Notices`. |
| **5. Publisher Entity Consistency (`APEFO` vs `APEFO LTD`)** | **Medium** | Prompt specifies Publisher `APEFO` and Copyright `© 2026 APEFO`, while `main/LICENSE` states `Copyright (c) 2026 APEFO LTD`. Public UK Companies House records list `APEFO LTD` (Company No. 16610465). | Owner must confirm the exact display policy: e.g., brand display `"APEFO"` in UI chrome vs legal copyright `"© 2026 APEFO LTD"` (or `"© 2026 APEFO"`) in `LICENSE`, code-signing certificate subject, and About dialog. Do not invent or mix inconsistent legal names. |
| **6. Website `https://apefo.ltd` Link Availability** | **Medium** | About SAI proposes links to `https://apefo.ltd`, documentation, changelog, feedback, and issue reporting. Unverified whether `apefo.ltd` currently hosts live SAI pages. | Never ship 404 links in a desktop About dialog. Verify `https://apefo.ltd` is live before release; point Documentation, Changelog, and Issue Reporting to verified live GitHub URLs until dedicated `apefo.ltd/sai/*` pages exist. |
| **7. Third-Party Psychometric Instrument Rights** | **Medium** | WHO-5 (2024 WHO edition) is `CC BY-NC-SA 3.0 IGO` (non-commercial restriction; no WHO logo/endorsement); UCLA Loneliness, Brief COPE, MSPSS, and SACS carry separate author/publisher copyrights. | Maintain SAI's strict policy: **never bundle copyrighted scale wording**; store user-entered metadata and license reminders only; use purely invented `SYN_` fixtures in public repos and screenshots. |
| **8. GitHub Repository URL Hardcoding (`adriano18` vs `APEFO-LTD`)** | **Medium** | `app_identity.py:25` and `StatisticalResearchAssistant.iss:39` still hardcode `adriano18/statistical-research-assistant`, which currently relies on GitHub's repository transfer redirect to `APEFO-LTD/statistical-research-assistant`. | Update `REPOSITORY` to `APEFO-LTD/statistical-research-assistant` (verifying `update_client.py` redirect handling and keeping `github.com` allowlist intact) before cutting public releases or renaming the repo. |
