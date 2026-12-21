# SAI — texts drafted for native review

These Latvian and Russian texts were drafted for SAI and have **not** been reviewed by a native speaker. `workspace_text.SAI_DRAFT_KEYS` lists the keys, and `tests/test_sai_brand.py` checks that each one appears here. Product names stay the same in every language: SAI, Scientific Analysis Interface and APEFO LTD (D10). The tagline and the description use the Latvian and Russian drafts of the brand specification (`sai_brand_identity_and_migration.md`, "Multilingual Copy Specification"), which also asks for native review before any public release.

## Phase 2 — About SAI (Help → About SAI, Settings → Updates → About SAI)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `help.about` | About SAI | Par SAI | О программе SAI |
| `help.about.tagline` | Research with clarity. | Pētniecība ar skaidrību. | Исследования с ясностью. |
| `help.about.description` | Integrated workspace for academic research, statistical analysis, psychometrics, and reproducible scientific reporting. | Integrēta darba vide akadēmiskiem pētījumiem, statistiskajai analīzei, psihometrijai un reproducējamai zinātniskai ziņošanai. | Интегрированная среда для академических исследований, статистического анализа, психометрии и воспроизводимой научной отчётности. |
| `help.about.developer` | Developed by {developer} | Izstrādātājs: {developer} | Разработчик: {developer} |
| `help.about.format` | Project format: {format} | Projekta formāts: {format} | Формат проекта: {format} |
| `help.about.responsibility` | Projects and data are processed on this computer and leave it only when you export them or confirm an AI request. Statistical choices and their interpretation remain the researcher's responsibility. | Projekti un dati tiek apstrādāti šajā datorā un to atstāj tikai tad, ja tos eksportējat vai apstiprināt MI pieprasījumu. Par statistiskajām izvēlēm un to interpretāciju atbild pētnieks. | Проекты и данные обрабатываются на этом компьютере и покидают его, только когда вы их экспортируете или подтверждаете запрос к ИИ. За выбор статистических методов и интерпретацию результатов отвечает исследователь. |
| `help.about.former` | SAI was previously called {former}. Your projects, settings, research data and updates are unchanged. | Agrāk SAI sauca par {former}. Jūsu projekti, iestatījumi, pētījuma dati un atjauninājumi nav mainījušies. | Раньше программа SAI называлась {former}. Ваши проекты, настройки, исследовательские данные и обновления не изменились. |
| `help.about.changelog` | Changelog | Izmaiņu žurnāls | Журнал изменений |
| `help.about.issue` | Report an issue | Ziņot par kļūdu | Сообщить о проблеме |
| `help.about.license` | License | Licence | Лицензия |
| `help.about.site_tip` | Opens {url} in your browser | Atver {url} pārlūkprogrammā | Открывает {url} в браузере |
| `help.about.copy` | Copy diagnostics info | Kopēt diagnostikas datus | Копировать диагностику |
| `help.about.copied` | Diagnostics info copied: version, build and system only, no project data. | Diagnostikas informācija nokopēta: tikai versija, būvējums un sistēma, bez projekta datiem. | Сведения для диагностики скопированы: только версия, сборка и система, без данных проекта. |

## Phase 3 — the views of a result (Results) and Home

The Summary view keeps its reviewed label (`results.answer`); the card titles inside the views keep theirs (`results.table`, `results.checks`, `results.report`, `results.provenance`).

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `results.view.tables` | Tables | Tabulas | Таблицы |
| `results.view.checks` | Checks | Pārbaudes | Проверки |
| `results.view.report` | Report text | Ziņojuma teksts | Текст отчёта |
| `results.view.provenance` | Provenance | Izcelsme | Происхождение |
| `results.view.cautions` | Cautions: {count} | Brīdinājumi: {count} | Предупреждения: {count} |
| `home.start` | Other ways to start | Citi veidi, kā sākt | Другие способы начать |

## Phase 3 — the views of the Data page

The LV and RU words are those of reviewed labels elsewhere (`data.variables`, `scales.title`, `groups.preview`), except *Sagatavošana* / *Подготовка* and *Eksports* / *Экспорт*, which are new. The card titles inside the views keep their reviewed texts.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `data.view.variables` | Variables | Mainīgie | Переменные |
| `data.view.scales` | Scales | Skalas | Шкалы |
| `data.view.preview` | Preview | Priekšskatījums | Предпросмотр |
| `data.view.prepare` | Prepare | Sagatavošana | Подготовка |
| `data.view.export` | Export | Eksports | Экспорт |

## Phase 3 — the project page's research question (D15)

The page asks for the research question once: Q1 of the plan is the project's question. *Objectives* replaces *Objectives and research questions*, and the study's description is one folded section. The phrase "kept in the project when you leave the field" (*saglabājas projektā, kad pametat lauku* / *сохраняется в проекте, когда вы покидаете поле*) is that of the reviewed `project.question_body`. `plan.objectives` and `plan.q.from_project` replace their earlier texts.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `plan.objectives` | Objectives | Mērķi | Цели исследования |
| `plan.details` | Study details | Pētījuma apraksts | Описание исследования |
| `plan.details_written` | {count} of {total} written | Aizpildīti lauki: {count} no {total} | Заполнено полей: {count} из {total} |
| `plan.q.from_project` | Q1 is the project's research question, kept in the project when you leave the field. Choose its kind to use it in the plan; it is saved with the next plan version. | Q1 ir projekta pētījuma jautājums; tas saglabājas projektā, kad pametat lauku. Izvēlieties tā veidu, lai to izmantotu plānā; tas tiks saglabāts ar nākamo plāna versiju. | Q1 — исследовательский вопрос проекта; он сохраняется в проекте, когда вы покидаете поле. Выберите его тип, чтобы использовать его в плане; он сохранится со следующей версией плана. |
| `plan.q.linked` | Q1 is the project's research question, kept in the project when you leave the field. | Q1 ir projekta pētījuma jautājums; tas saglabājas projektā, kad pametat lauku. | Q1 — исследовательский вопрос проекта; он сохраняется в проекте, когда вы покидаете поле. |

## Phase 4 — Guided, Standard and Expert; the command palette (D17)

The presentation level is named *Guided*, *Standard* and *Expert* (never "beginner" or "pro"). The Analyze page's way of choosing a method by the research question was also called *Guided*; it is renamed *By question* (`analyze.mode.guided`) so that the word means the level only. *Režīms* / *Режим* names the level in Latvian and Russian.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `presentation.guided` | Guided | Ar norādēm | С подсказками |
| `presentation.standard` | Standard | Standarta | Стандартный |
| `presentation.expert` | Expert | Eksperta | Экспертный |
| `presentation.guided.body` | A result opens with its interpretation in plain words; a method's options are folded under the values in use. | Rezultāts atveras ar interpretāciju vienkāršos vārdos; metodes iestatījumi ir sakļauti zem izmantotajām vērtībām. | Результат открывается с интерпретацией простыми словами; параметры метода свёрнуты под используемыми значениями. |
| `presentation.standard.body` | A result opens at its summary; a method's options are shown in full. | Rezultāts atveras pie kopsavilkuma; metodes iestatījumi redzami pilnībā. | Результат открывается на сводке; параметры метода показаны полностью. |
| `presentation.expert.body` | A result opens at its tables, long tables open, with the technical interpretation. | Rezultāts atveras pie tabulām, garās tabulas ir atvērtas, interpretācija ir tehniska. | Результат открывается на таблицах, длинные таблицы раскрыты, интерпретация техническая. |
| `presentation.name` | Presentation: {level} | Režīms: {level} | Режим: {level} |
| `presentation.changed` | Presentation: {level}. The project, data, analyses and results are unchanged; nothing was calculated again. | Režīms: {level}. Projekts, dati, analīzes un rezultāti nav mainīti; nekas netika aprēķināts no jauna. | Режим: {level}. Проект, данные, анализы и результаты не изменились; ничего не пересчитано. |
| `palette.title` | Commands | Komandas | Команды |
| `palette.field` | Type a page, view, result or setting | Ierakstiet lapu, skatu, rezultātu vai iestatījumu | Введите страницу, вид, результат или настройку |
| `palette.keys` | ↑ ↓ choose · Enter open · Esc close | ↑ ↓ izvēlēties · Enter atvērt · Esc aizvērt | ↑ ↓ выбрать · Enter открыть · Esc закрыть |
| `palette.none` | Nothing matches “{query}”. | Nekas neatbilst “{query}”. | Ничего не найдено по запросу «{query}». |
| `palette.group.page` | Page | Lapa | Страница |
| `palette.group.view` | View | Skats | Вид |
| `palette.group.result` | Result | Rezultāts | Результат |
| `palette.group.setting` | Setting | Iestatījums | Настройка |
| `palette.data_view` | Data: {view} | Dati: {view} | Данные: {view} |
| `palette.language` | Interface language: {name} | Saskarnes valoda: {name} | Язык интерфейса: {name} |
| `sc.palette` | Commands: pages, views, results and settings | Komandas: lapas, skati, rezultāti un iestatījumi | Команды: страницы, виды, результаты и настройки |
| `sc.presentation` | Guided, Standard or Expert presentation | Režīms: ar norādēm, standarta vai eksperta | Режим: с подсказками, стандартный или экспертный |
| `analyze.mode.guided` | By question | Pēc jautājuma | По вопросу |
| `form.options_fold` | Methodological options | Metodes iestatījumi | Параметры метода |

## Phase 5 — the trace from a hypothesis to the report (D18)

One line per research task that tests a hypothesis, on the Project page. *Result {number} needs attention* is said of a result whose data changed or was removed after it was calculated (the reviewed `project.stale.*` reasons).

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `trace.label` | From H{h} to the report | No H{h} līdz atskaitei | От H{h} до отчёта |
| `trace.variables` | Variables: {names} | Mainīgie: {names} | Переменные: {names} |
| `trace.more` | and {count} more | un vēl {count} | и ещё {count} |
| `trace.no_variables` | Variables not chosen | Mainīgie nav izvēlēti | Переменные не выбраны |
| `trace.analysis` | Analysis: {title} | Analīze: {title} | Анализ: {title} |
| `trace.no_result` | Not run yet | Vēl nav palaista | Ещё не выполнен |
| `trace.result` | Result {number} | Rezultāts {number} | Результат {number} |
| `trace.result_stale` | Result {number} needs attention | Rezultātam {number} jāpievērš uzmanība | Результат {number} требует внимания |
| `trace.in_report` | In the report | Iekļauts atskaitē | В отчёте |
| `trace.not_in_report` | Not in the report yet | Vēl nav atskaitē | Ещё не в отчёте |
