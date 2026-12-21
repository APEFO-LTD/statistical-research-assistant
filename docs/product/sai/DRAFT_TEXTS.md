# SAI — texts drafted for native review

These Latvian and Russian texts were drafted for SAI and have **not** been reviewed by a native speaker. `workspace_text.SAI_DRAFT_KEYS` lists the keys, and `tests/test_sai_brand.py` checks that each one appears here. Product names stay the same in every language: SAI, Scientific Analysis Interface and APEFO LTD (D10). The tagline and the description use the Latvian and Russian drafts of the brand specification (`sai_brand_identity_and_migration.md`, "Multilingual Copy Specification"), which also asks for native review before any public release.

In `workspace_text.py` these texts write the product's name as `{product}`, filled in from `app_identity.PRODUCT` when the module loads (D25: *SAI* is a temporary internal codename until the owner approves a public name). The tables below show the texts as they read today, with *SAI*.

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

## Phase 5 — supervisor review of a project package (D19)

The *Supervisor review* page (Home → *Review a package…*, or the command palette). *Verified unchanged since the review was written* is said only when the package's SHA-256 is the one every comment names; no text calls the package or the review tamper-proof (D5).

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `nav.review` | Supervisor review | Vadītāja recenzija | Рецензия руководителя |
| `review.start` | Review a package… | Recenzēt pakotni… | Рецензировать пакет… |
| `review.body` | Open a student's project package (.sra) to read its plan and results and comment on them. The package is only read: it stays byte-for-byte unchanged and is not added to your projects. The comments are saved in a separate file next to it, which you send back. | Atveriet studenta projekta pakotni (.sra), lai izlasītu tās plānu un rezultātus un tos komentētu. Pakotne tiek tikai lasīta: tā paliek nemainīta līdz pēdējam baitam un netiek pievienota jūsu projektiem. Komentāri tiek saglabāti atsevišķā failā blakus tai, un šo failu jūs nosūtāt atpakaļ. | Откройте пакет проекта студента (.sra), чтобы прочитать его план и результаты и прокомментировать их. Пакет только читается: он остаётся неизменным до последнего байта и не добавляется в ваши проекты. Комментарии сохраняются в отдельном файле рядом с ним, и этот файл вы отправляете обратно. |
| `review.open` | Open package… | Atvērt pakotni… | Открыть пакет… |
| `review.desktop_only` | A review is written in the desktop program: the comments are saved in a file next to the package. | Recenziju raksta darbvirsmas programmā: komentāri tiek saglabāti failā blakus pakotnei. | Рецензия пишется в настольной программе: комментарии сохраняются в файле рядом с пакетом. |
| `review.open_failed` | The package could not be opened for review: {error} | Pakotni neizdevās atvērt recenzēšanai: {error} | Не удалось открыть пакет для рецензии: {error} |
| `review.file` | File | Fails | Файл |
| `review.exported` | Exported | Eksportēts | Экспортирован |
| `review.saved_in` | Comments saved in | Komentāri tiek saglabāti | Комментарии сохраняются в |
| `review.none` | No comments yet. They will be saved in {name}; the package is not changed. | Komentāru vēl nav. Tie tiks saglabāti failā {name}; pakotne netiek mainīta. | Комментариев пока нет. Они будут сохранены в {name}; пакет не изменяется. |
| `review.verified` | Verified unchanged since the review was written: the package's SHA-256 is the one every comment names. | Pārbaudīts, ka nav mainīts kopš recenzijas rakstīšanas: pakotnes SHA-256 ir tas, ko norāda katrs komentārs. | Проверено: не изменён с момента написания рецензии — SHA-256 пакета тот же, что указан в каждом комментарии. |
| `review.other_version` | Comments written for another version of this package: {count}. Its SHA-256 differs from the one they name, so what they say may no longer apply. | Komentāri, kas rakstīti citai šīs pakotnes versijai: {count}. Tās SHA-256 atšķiras no tajos norādītā, tāpēc teiktais var vairs neattiekties. | Комментарии, написанные к другой версии этого пакета: {count}. Его SHA-256 отличается от указанного в них, поэтому сказанное может уже не относиться к нему. |
| `review.sha_note` | A SHA-256 shows whether the content differs. It does not prove who made a file, and neither file is signed. | SHA-256 parāda, vai saturs atšķiras. Tas nepierāda, kas failu izveidoja, un neviens no failiem nav parakstīts. | SHA-256 показывает, отличается ли содержимое. Он не доказывает, кто создал файл, и ни один из файлов не подписан. |
| `review.state.unreadable` | The review file {name} could not be read ({detail}). It was left unchanged; no comment can be added until it is moved or renamed. | Recenzijas failu {name} neizdevās nolasīt ({detail}). Tas atstāts nemainīts; komentārus nevar pievienot, kamēr tas nav pārvietots vai pārdēvēts. | Не удалось прочитать файл рецензии {name} ({detail}). Он оставлен без изменений; комментарии нельзя добавить, пока он не перемещён или не переименован. |
| `review.state.newer` | The review file {name} was written by a newer version of SAI. It was left unchanged; add comments with that version. | Recenzijas failu {name} ir rakstījusi jaunāka SAI versija. Tas atstāts nemainīts; pievienojiet komentārus ar šo versiju. | Файл рецензии {name} записан более новой версией SAI. Он оставлен без изменений; добавляйте комментарии в той версии. |
| `review.state.other_project` | The review file {name} belongs to another project. It was left unchanged; no comment can be added until it is moved or renamed. | Recenzijas fails {name} pieder citam projektam. Tas atstāts nemainīts; komentārus nevar pievienot, kamēr tas nav pārvietots vai pārdēvēts. | Файл рецензии {name} относится к другому проекту. Он оставлен без изменений; комментарии нельзя добавить, пока он не перемещён или не переименован. |
| `review.author` | Your name | Jūsu vārds | Ваше имя |
| `review.author_hint` | Saved with each comment | Tiek saglabāts ar katru komentāru | Сохраняется с каждым комментарием |
| `review.author_needed` | Write your name first: it is saved with each comment. | Vispirms ierakstiet savu vārdu: tas tiek saglabāts ar katru komentāru. | Сначала напишите своё имя: оно сохраняется с каждым комментарием. |
| `review.about_project` | The project | Projekts | Проект |
| `review.question` | Research question: {text} | Pētījuma jautājums: {text} | Исследовательский вопрос: {text} |
| `review.no_question` | No research question is written. | Pētījuma jautājums nav uzrakstīts. | Исследовательский вопрос не записан. |
| `review.hypotheses` | Hypotheses | Hipotēzes | Гипотезы |
| `review.no_hypotheses` | The plan has no hypotheses. | Plānā nav hipotēžu. | В плане нет гипотез. |
| `review.results` | Results | Rezultāti | Результаты |
| `review.no_results` | The package has no results. | Pakotnē nav rezultātu. | В пакете нет результатов. |
| `review.result` | Result {number}: {title} | Rezultāts {number}: {title} | Результат {number}: {title} |
| `review.calculated` | Calculated {date} | Aprēķināts {date} | Рассчитан {date} |
| `review.tests` | Tests H{h} | Pārbauda H{h} | Проверяет H{h} |
| `review.stale` | Its data changed after it was calculated | Tā dati mainījās pēc aprēķina | Его данные изменились после расчёта |
| `review.report_text` | Report text | Atskaites teksts | Текст отчёта |
| `review.comment_project` | Comment on the project | Komentārs par projektu | Комментарий к проекту |
| `review.comment_h` | Comment on H{h} | Komentārs par H{h} | Комментарий к H{h} |
| `review.comment_result` | Comment on result {number} | Komentārs par rezultātu {number} | Комментарий к результату {number} |
| `review.add` | Add comment | Pievienot komentāru | Добавить комментарий |
| `review.added` | Comment saved in {name}. The package was not changed. | Komentārs saglabāts failā {name}. Pakotne netika mainīta. | Комментарий сохранён в {name}. Пакет не изменён. |
| `review.comment_empty` | Write the comment first. | Vispirms uzrakstiet komentāru. | Сначала напишите комментарий. |
| `review.failed` | The comment was not saved: {error} | Komentārs netika saglabāts: {error} | Комментарий не сохранён: {error} |
| `review.changed` | The package changed after it was opened, and the comment was not saved. Open it again to review the version that is there now. | Pakotne mainījās pēc atvēršanas, un komentārs netika saglabāts. Atveriet to vēlreiz, lai recenzētu pašreizējo versiju. | Пакет изменился после открытия, и комментарий не сохранён. Откройте его снова, чтобы рецензировать текущую версию. |
| `review.this_version` | This version | Šai versijai | К этой версии |
| `review.another_version` | Another version | Citai versijai | К другой версии |
| `review.another_version_body` | Written for a package with another SHA-256 | Rakstīts pakotnei ar citu SHA-256 | Написан к пакету с другим SHA-256 |
| `review.elsewhere` | Comments on what this version does not have | Komentāri par to, kā šajā versijā nav | Комментарии к тому, чего нет в этой версии |
| `review.elsewhere_body` | These comments name a hypothesis or result that is not in this version of the package. | Šie komentāri attiecas uz hipotēzi vai rezultātu, kas nav šajā pakotnes versijā. | Эти комментарии относятся к гипотезе или результату, которых нет в этой версии пакета. |

## Phase 6 — the classic interface, built the first time it is opened (D20)

The status line of the research workspace while the classic interface is imported and built (the first click on *Classic interface* after a start), and if that fails. The workspace stays as it was.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `classic.loading` | Opening the classic interface… | Atver klasisko saskarni… | Открывается классический интерфейс… |
| `classic.failed` | The classic interface could not be opened. The research workspace is unchanged; the reason is in startup.log. | Klasisko saskarni neizdevās atvērt. Pētniecības darba vide nav mainīta; iemesls ir failā startup.log. | Не удалось открыть классический интерфейс. Исследовательская среда не изменилась; причина записана в startup.log. |

## Phase 6 — the variable dictionary in pages (D21)

On the Data page's *Variables* view, a dataset with more than 50 variables shows the dictionary 50 rows at a time: the search and the variables shown above the rows, the previous and the next page below them. The bulk confirmation stays above the search and still covers every variable, and says so. The *Preview* view shows such a file 50 columns at a time, with the same two buttons above its 12 rows.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `data.dict.search_hint` | A name, a pattern such as {pattern} or a range such as {range}. | Nosaukums, šablons, piemēram, {pattern}, vai diapazons, piemēram, {range}. | Имя, шаблон, например {pattern}, или диапазон, например {range}. |
| `data.dict.range` | Variables {first}–{last} of {total} | Mainīgie {first}–{last} no {total} | Переменные {first}–{last} из {total} |
| `data.dict.range_found` | Found {found} of {total}; showing {first}–{last} | Atrasti {found} no {total}; redzami {first}–{last} | Найдено {found} из {total}; показаны {first}–{last} |
| `data.dict.none` | No variable matches “{query}”. | Neviens mainīgais neatbilst “{query}”. | Ни одна переменная не подходит под «{query}». |
| `data.preview.columns` | Columns {first}–{last} of {total} | Kolonnas {first}–{last} no {total} | Столбцы {first}–{last} из {total} |
| `data.dict.page` | Page {page} of {pages} | {page}. lapa no {pages} | Страница {page} из {pages} |
| `data.dict.previous` | Previous page | Iepriekšējā lapa | Предыдущая страница |
| `data.dict.next` | Next page | Nākamā lapa | Следующая страница |
| `data.dict.accept_all_pages` | Confirming at once covers the variables on every page, not only those shown. | Apstiprinot uzreiz, tiek aptverti mainīgie visās lapās, ne tikai redzamie. | Подтверждение сразу охватывает переменные на всех страницах, а не только показанные. |

## Phase 6 — the dictionary's filters (D22)

A dictionary in pages (more than 50 variables) has filters between the search and the rows, each with how many variables it lists. *To confirm* keeps the variables it listed while they are confirmed, until another filter is chosen, and says so; a variable that waits for its level later joins it. *Review the variables* and the journey strip's *Variables* open it.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `data.dict.filter` | Show | Rādīt | Показать |
| `data.dict.filter.all` | All ({count}) | Visi ({count}) | Все ({count}) |
| `data.dict.filter.pending` | To confirm ({count}) | Jāapstiprina ({count}) | Ждут подтверждения ({count}) |
| `data.dict.filter.number` | Numbers ({count}) | Skaitļi ({count}) | Числа ({count}) |
| `data.dict.filter.text` | Text ({count}) | Teksts ({count}) | Текст ({count}) |
| `data.dict.filter.missing` | Missing over 5% ({count}) | Trūkst vairāk nekā 5 % ({count}) | Пропусков больше 5 % ({count}) |
| `data.dict.filter.pending_note` | The variables you confirm stay in this list until you choose another one. | Apstiprinātie mainīgie paliek šajā sarakstā, līdz izvēlaties citu. | Подтверждённые переменные остаются в этом списке, пока вы не выберете другой. |
| `data.dict.none_filter` | No variable is in this list. | Šajā sarakstā nav neviena mainīgā. | В этом списке нет ни одной переменной. |

## Phase 6 — the bulk confirmation in view (D23)

In a dictionary in pages, while a level is still to confirm, the tick and the button that confirm the remaining levels at once are in a bar at the bottom of the window, which stays in view. The card above the rows keeps the explanation and says where they are.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `data.accept_pinned` | The tick and the button for this are in the bar at the bottom of the window, which stays in view while you read the rows. | Atzīme un poga tam ir joslā loga apakšā, kas paliek redzama, kamēr lasāt rindas. | Отметка и кнопка для этого — на панели внизу окна; она остаётся на виду, пока вы читаете строки. |
