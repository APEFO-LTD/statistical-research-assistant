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
