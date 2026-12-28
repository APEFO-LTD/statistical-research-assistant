# SAI — texts drafted for native review

These Latvian and Russian texts were drafted for SAI and have **not** been reviewed by a native speaker. `workspace_text.SAI_DRAFT_KEYS` lists the keys, and `tests/test_sai_brand.py` checks that each one appears here. The product's name, SAYVIQ, stays the same in every language.

In `workspace_text.py` these texts write the product's name as `{product}`, filled in from `app_identity.PRODUCT` when the module loads (D25, D44). The tables below show the texts as they read today, with *SAYVIQ*. *SAI* in the headings is the codename of this work.

## Phase 2 — About (Help → About SAYVIQ, Settings → Updates → About SAYVIQ)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `app.long_name` | Statistical analysis and research workspace | Statistiskās analīzes un pētniecības vide | Среда статистического анализа и исследований |
| `help.about` | About SAYVIQ | Par SAYVIQ | О программе SAYVIQ |
| `help.about.tagline` | Research with clarity. | Pētniecība ar skaidrību. | Исследования с ясностью. |
| `help.about.description` | Integrated workspace for academic research, statistical analysis, psychometrics, and reproducible scientific reporting. | Integrēta darba vide akadēmiskiem pētījumiem, statistiskajai analīzei, psihometrijai un reproducējamai zinātniskai ziņošanai. | Интегрированная среда для академических исследований, статистического анализа, психометрии и воспроизводимой научной отчётности. |
| `help.about.developer` | Developed by {developer} | Izstrādātājs: {developer} | Разработчик: {developer} |
| `help.about.format` | Project format: {format} | Projekta formāts: {format} | Формат проекта: {format} |
| `help.about.responsibility` | Projects and data are processed on this computer and leave it only when you export them or confirm an AI request. Statistical choices and their interpretation remain the researcher's responsibility. | Projekti un dati tiek apstrādāti šajā datorā un to atstāj tikai tad, ja tos eksportējat vai apstiprināt MI pieprasījumu. Par statistiskajām izvēlēm un to interpretāciju atbild pētnieks. | Проекты и данные обрабатываются на этом компьютере и покидают его, только когда вы их экспортируете или подтверждаете запрос к ИИ. За выбор статистических методов и интерпретацию результатов отвечает исследователь. |
| `help.about.former` | SAYVIQ was previously called {former}. Your projects, settings, research data and updates are unchanged. | Agrāk SAYVIQ sauca par {former}. Jūsu projekti, iestatījumi, pētījuma dati un atjauninājumi nav mainījušies. | Раньше программа SAYVIQ называлась {former}. Ваши проекты, настройки, исследовательские данные и обновления не изменились. |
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
| `review.state.newer` | The review file {name} was written by a newer version of SAYVIQ. It was left unchanged; add comments with that version. | Recenzijas failu {name} ir rakstījusi jaunāka SAYVIQ versija. Tas atstāts nemainīts; pievienojiet komentārus ar šo versiju. | Файл рецензии {name} записан более новой версией SAYVIQ. Он оставлен без изменений; добавляйте комментарии в той версии. |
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

## SPSS files (D30)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `data.weighted` | This file is weighted in SPSS | Šis fails programmā SPSS ir svērts | В SPSS этот файл взвешен |
| `data.weighted.body` | SPSS counts its rows with the weight “{name}”. This program does not use weights: every result here is unweighted and can differ from SPSS. For an analysis that needs the weight, stay with SPSS. | SPSS rindas skaita ar svaru “{name}”. Šī programma svarus nelieto: visi rezultāti šeit ir nesvērti un var atšķirties no SPSS. Analīzei, kurai svars ir vajadzīgs, palieciet pie SPSS. | SPSS считает строки с весом «{name}». Эта программа веса не использует: все результаты здесь невзвешенные и могут отличаться от SPSS. Для анализа, которому нужен вес, оставайтесь в SPSS. |

## The Research Handbook (D29)

The interface around the Handbook: its page, its search, the link beside each page's title, the article beside the work, the Help card and the command palette. The articles themselves are in `handbook/lv/` and `handbook/ru/`, drafts too (`docs/HANDBOOK.md`); the program says so on every Handbook page in Latvian and Russian.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `nav.handbook` | Research Handbook | Pētnieka rokasgrāmata | Справочник исследователя |
| `handbook.subtitle` | Methods, interpretation and reporting, with worked examples. It works without the internet. | Metodes, interpretācija un atskaite ar izstrādātiem piemēriem. Darbojas bez interneta. | Методы, интерпретация и отчёт с разобранными примерами. Работает без интернета. |
| `handbook.link` | Handbook: {title} | Rokasgrāmata: {title} | Справочник: {title} |
| `handbook.contents` | Contents | Saturs | Содержание |
| `handbook.back` | Back: {place} | Atpakaļ: {place} | Назад: {place} |
| `handbook.search` | Search the Handbook | Meklēt rokasgrāmatā | Искать в справочнике |
| `handbook.search_hint` | A symbol, a method, an SPSS menu | Simbols, metode vai SPSS izvēlne | Обозначение, метод или меню SPSS |
| `handbook.search_button` | Search | Meklēt | Найти |
| `handbook.search_for` | search for “{query}” | meklēšana “{query}” | поиск «{query}» |
| `handbook.found` | Found for “{query}”: {count} | Atrasts pēc “{query}”: {count} | Найдено по запросу «{query}»: {count} |
| `handbook.none` | Nothing was found for “{query}”. Try one word: a symbol, or the name of a method. | Pēc “{query}” nekas nav atrasts. Pamēģiniet vienu vārdu: simbolu vai metodes nosaukumu. | По запросу «{query}» ничего не найдено. Попробуйте одно слово: обозначение или название метода. |
| `handbook.version` | Version {version}, {date}. The PDF manual is made from the same text. | Versija {version}, {date}. PDF rokasgrāmata ir veidota no tā paša teksta. | Версия {version}, {date}. PDF сделан из того же текста. |
| `handbook.draft` | This translation is a draft that a native speaker has not reviewed yet. Where a sentence is unclear, the English text is the reference. | Šis tulkojums ir melnraksts, ko dzimtās valodas runātājs vēl nav pārbaudījis. Ja teikums nav skaidrs, noteicošais ir angļu teksts. | Этот перевод — черновик, который ещё не проверил носитель языка. Если предложение неясно, ориентируйтесь на английский текст. |
| `handbook.review` | The statistics in the examples were compared with the program and the references with their publishers’ records. No independent methodologist has reviewed the text yet. | Piemēru statistika salīdzināta ar programmu un literatūras ieraksti – ar izdevēju datiem. Neatkarīgs metodologs tekstu vēl nav izskatījis. | Статистика примеров сверена с программой, а список литературы — с записями издателей. Независимый методолог текст ещё не рецензировал. |
| `handbook.on_this_page` | On this page | Šajā rakstā | В этой статье |
| `handbook.see_also` | See also | Skatiet arī | См. также |
| `handbook.links` | Documents and websites | Dokumenti un vietnes | Документы и сайты |
| `handbook.sources` | References | Literatūra un avoti | Литература и источники |
| `handbook.previous` | Previous: {title} | Iepriekšējais: {title} | Предыдущая: {title} |
| `handbook.next` | Next: {title} | Nākamais: {title} | Следующая: {title} |
| `handbook.copy` | Copy this wording | Kopēt šo formulējumu | Копировать эту формулировку |
| `handbook.copied` | The wording is copied. Replace its numbers with yours. | Formulējums nokopēts. Aizstājiet tā skaitļus ar savējiem. | Формулировка скопирована. Замените числа своими. |
| `handbook.beside` | Keep beside my work | Turēt blakus darbam | Держать рядом с работой |
| `handbook.pane_close` | Close the Handbook | Aizvērt rokasgrāmatu | Закрыть справочник |
| `handbook.pane_page` | Open the article as a page | Atvērt rakstu kā lapu | Открыть статью на всю страницу |
| `handbook.sample_open` | Open the sample data | Atvērt parauga datus | Открыть пример данных |
| `handbook.sample_note` | Opens the synthetic dataset this article uses. | Atver sintētisko datu kopu, ko izmanto šis raksts. | Открывает синтетический набор данных этой статьи. |
| `handbook.sample_replaces` | Opens the synthetic dataset this article uses in place of {name}. The file itself is not changed. | Atver šī raksta sintētisko datu kopu {name} vietā. Pats fails netiek mainīts. | Открывает синтетический набор данных этой статьи вместо {name}. Сам файл не меняется. |
| `handbook.sample_project` | Adds the synthetic dataset this article uses to the open project “{title}”. To keep that project for your own data, close it first. | Pievieno šī raksta sintētisko datu kopu atvērtajam projektam “{title}”. Ja projekts ir jūsu pašu datiem, vispirms to aizveriet. | Добавляет синтетический набор данных этой статьи в открытый проект «{title}». Если проект — для ваших данных, сначала закройте его. |
| `handbook.sample_back` | The data are open. The article is under Help (F1), on the Handbook card. | Dati ir atvērti. Raksts ir sadaļā Palīdzība (F1), rokasgrāmatas kartītē. | Данные открыты. Статья — в «Справке» (F1), в карточке справочника. |
| `handbook.pdf_open` | Open the PDF manual | Atvērt PDF rokasgrāmatu | Открыть PDF |
| `handbook.pdf_save` | Save the PDF manual… | Saglabāt PDF rokasgrāmatu… | Сохранить PDF… |
| `handbook.pdf_opened` | {name} was sent to the PDF viewer of this computer. | {name} nosūtīts šī datora PDF skatītājam. | {name} передан программе для просмотра PDF. |
| `handbook.pdf_missing` | This copy of the program does not contain the PDF manual. | Šajā programmas kopijā PDF rokasgrāmatas nav. | В этой копии программы нет PDF. |
| `handbook.pdf_failed` | The PDF manual could not be opened: {error} | PDF rokasgrāmatu neizdevās atvērt: {error} | Не удалось открыть PDF: {error} |
| `handbook.tone.info` | Note | Piezīme | Примечание |
| `handbook.tone.success` | Tip | Padoms | Совет |
| `handbook.tone.warning` | Caution | Uzmanību | Внимание |
| `handbook.page_ref` | p. {page} | {page}. lpp. | с. {page} |
| `handbook.pdf_subtitle` | Choosing a method, reading the result and reporting it, with worked examples | Metodes izvēle, rezultāta lasīšana un ziņošana ar izstrādātiem piemēriem | Выбор метода, чтение результата и отчёт, с разобранными примерами |
| `handbook.pdf_imprint` | Version {version}, {date}. The Handbook inside the program has the same text. | Versija {version}, {date}. Programmas rokasgrāmatā ir tas pats teksts. | Версия {version}, {date}. Справочник внутри программы содержит тот же текст. |
| `handbook.pdf_computed` | The statistics in the examples were computed by the program from synthetic data, which come with it. | Piemēru statistiku aprēķināja pati programma no sintētiskiem datiem, kas nāk tai līdzi. | Статистику в примерах рассчитала сама программа по синтетическим данным, которые к ней приложены. |
| `handbook.pdf_universities` | University documents are cited with links and dates. No university has reviewed or endorsed this manual. | Augstskolu dokumenti ir norādīti ar saitēm un datumiem. Neviena augstskola šo rokasgrāmatu nav izskatījusi vai apstiprinājusi. | Документы университетов указаны со ссылками и датами. Ни один университет не рассматривал и не одобрял это руководство. |
| `handbook.pdf_trademarks` | SPSS is a trademark of International Business Machines Corporation. PROCESS is a macro by Andrew F. Hayes. This program is not affiliated with them. | SPSS ir International Business Machines Corporation preču zīme. PROCESS ir Andrew F. Hayes makross. Šī programma ar tiem nav saistīta. | SPSS — товарный знак International Business Machines Corporation. PROCESS — макрос Эндрю Хейса (Andrew F. Hayes). Эта программа с ними не связана. |
| `help.handbook.body` | Which method answers a question, what the numbers mean, how to report them, and five tutorials with synthetic data. It works offline and is also a PDF manual. | Kura metode atbild uz jautājumu, ko nozīmē skaitļi, kā par tiem ziņot, un piecas pamācības ar sintētiskiem datiem. Darbojas bezsaistē, un ir arī PDF. | Какой метод отвечает на вопрос, что означают числа, как о них сообщать, и пять уроков на синтетических данных. Работает без интернета, есть и в PDF. |
| `help.handbook.open` | Open the Handbook | Atvērt rokasgrāmatu | Открыть справочник |
| `palette.group.handbook` | Handbook | Rokasgrāmata | Справочник |
| `sample.handbook` | Handbook study | Rokasgrāmatas pētījums | Исследование справочника |

## Numbers in the report (D34)

The choice stands beside the report's language on *Reports*. The last two texts are sentences of the report itself: the note in its appendix, and the note under a figure that could not be drawn again.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `reports.numbers` | Numbers in the report | Skaitļi atskaitē | Числа в отчёте |
| `reports.numbers.point` | Decimal point: .013 | Decimālpunkts: .013 | Десятичная точка: .013 |
| `reports.numbers.comma` | Decimal comma: 0,013 | Decimālkomats: 0,013 | Десятичная запятая: 0,013 |
| `reports.numbers_hint` | Only the way numbers are written changes, in the text, tables and figures of this report. Every value stays as calculated. | Mainās tikai tas, kā skaitļi pierakstīti šīs atskaites tekstā, tabulās un attēlos. Katra vērtība paliek tāda, kāda aprēķināta. | Меняется только запись чисел в тексте, таблицах и рисунках этого отчёта. Каждое значение остаётся таким, как рассчитано. |
| `reports.drawing` | Drawing the figures for the report… | Zīmē attēlus atskaitei… | Рисунки перерисовываются для отчёта… |
| `research_report.TEXT` `numbers_comma` | Numbers in this report have a decimal comma and a zero before it. Only the way of writing differs from the program: every value is the one it saved. | Skaitļi šajā atskaitē rakstīti ar decimālkomatu un nulli pirms tā. No programmas atšķiras tikai pieraksts: katra vērtība ir tā, ko programma saglabājusi. | Числа в этом отчёте записаны с десятичной запятой и нулём перед ней. От программы отличается только запись: каждое значение — то, которое она сохранила. |
| `research_report.TEXT` `figure_point` | Decimals in this figure, if it has any, are written with a point: it could not be drawn again. | Šo attēlu nevarēja uzzīmēt no jauna: uzraksti tajā palikuši angliski, un decimālskaitļi rakstīti ar punktu. | Перерисовать этот рисунок не удалось: надписи на нём остались английскими, а десятичные числа записаны с точкой. |

## Two decimals in the report (D40)

The choice stands beside *Numbers in the report* on *Reports*. The last three texts are sentences of the report's appendix. The Latvian words follow the guides of RSU and DU, which write *ar divām zīmēm aiz komata*.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `reports.decimals` | Decimal places | Zīmes aiz komata | Знаки после запятой |
| `reports.decimals.two` | Two, and three for p | Divas, p vērtībai trīs | Два, у p три |
| `reports.decimals.calculated` | As calculated, up to three | Kā aprēķināts, līdz trim | Как рассчитано, до трёх |
| `reports.decimals.hint` | Numbers change in this report only. Each is rounded once, from its exact value; one too small for two decimals keeps its first digit, such as 0.003. | Skaitļi mainās tikai šajā atskaitē. Katru noapaļo vienu reizi, no precīzās vērtības; ja divām zīmēm tas ir par mazu, paliek pirmais cipars, piemēram, 0,003. | Числа меняются только в этом отчёте. Каждое округляется один раз, из точного значения; если для двух знаков оно слишком мало, остаётся первая цифра, например 0,003. |
| `reports.decimals.kept` | These results could not be calculated again, so their numbers stay as saved, with up to three decimals: {titles}. | Šos rezultātus neizdevās aprēķināt no jauna, tāpēc to skaitļi paliek, kā saglabāti, līdz trim zīmēm aiz komata: {titles}. | Эти результаты не удалось рассчитать заново, поэтому их числа остаются как сохранены, до трёх знаков после запятой: {titles}. |
| `research_report.TEXT` `numbers_decimals` | Numbers of the results have two decimals, and p has three. Each was rounded once, from its exact value; one too small for two decimals keeps its first digit. The program keeps every number as calculated. | Rezultātu skaitļiem ir divas zīmes aiz komata, p vērtībai trīs. Katrs skaitlis noapaļots vienu reizi, no precīzās vērtības; ja divām zīmēm tas ir par mazu, paliek pirmais cipars. Programmā katrs skaitlis ir tāds, kā aprēķināts. | У чисел в результатах два знака после запятой, у p — три. Каждое округлено один раз, из точного значения; если для двух знаков число слишком мало, остаётся его первая цифра. В программе каждое число такое, как рассчитано. |
| `research_report.TEXT` `numbers_decimals_comma` | Numbers have a decimal comma and a zero before it. | Skaitļi rakstīti ar decimālkomatu un nulli pirms tā. | Числа записаны с десятичной запятой и нулём перед ней. |
| `research_report.TEXT` `numbers_saved` | Not calculated again, so with the numbers as they were saved, up to three decimals: {titles}. | No jauna nav aprēķināti, tāpēc skaitļi ir tādi, kā saglabāti, līdz trim zīmēm aiz komata: {titles}. | Не рассчитаны заново, поэтому числа такие, как сохранены, до трёх знаков после запятой: {titles}. |

## The results in the report (D35)

A report in Latvian or Russian writes the engine's sentences, table heads and labels in its own language. Since D36 the pages of the program show them too, with the summary, the checks and the notes that only stand there. They stand in `result_phrases.py`, about 1,160 sentences and labels (about 1,250 with the notes and checks of `interpretation_i18n.py`), each beside its English original; `{n}` and the like are the places of numbers and names. **None has been read by a native speaker or by a methodologist.** This is the largest set of drafts in the program, and the one a thesis would quote.

For the reviewer, an Excel workbook with the three languages side by side and a column for corrections:

```
python tools/locale_audit.py --texts texts.xlsx result_phrases
```

What to look at first: the sentences that say what a test does *not* show; the names of the tests (Velča, Kraskela–Volisa, Danna, Holma; Bartlett, McFadden and Games–Howell keep the Latin spelling); the words chosen for *item* (apgalvojums, пункт), *outcome* (rezultāta mainīgais, зависимая переменная), *complete cases* (pilnie gadījumi, полные случаи), *leverage* (svira, рычаг) and *boxplot* (kastes diagramma, ящичковая диаграмма).

The report's own new texts:

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `report_docx.LABELS` `table`, `figure`, `page` | Table {number}; Figure {number}; Page {number} | {number}. tabula; {number}. attēls; {number}. lpp. | Таблица {number}; Рисунок {number}; Страница {number} |
| `research_report.TEXT` `words_translated` | (only in a Latvian or Russian report) | Rezultātu tekstus, tabulas un uzrakstus attēlos no angļu valodas pārtulkojusi programma pēc gataviem teikumiem; skaitļi un mainīgo nosaukumi nav mainīti. Projektā saglabāts programmas angļu teksts. | Тексты результатов, таблицы и надписи на рисунках перевела с английского программа по готовым предложениям; числа и имена переменных не изменены. В проекте сохранён английский текст программы. |
| `research_report.TEXT` `words_left` | (only in a Latvian or Russian report) | Teikumi bez tulkojuma, kas palikuši angliski: {count}. | Предложений без перевода, оставшихся на английском: {count}. |
| `research_report.TEXT` `kind.*` | mark_missing; recode_column; reverse_item; score_scale; scale_groups; preparation | atzīmētas trūkstošās vērtības; pārkodēta kolonna; apgriezts apgalvojums; aprēķināta skala; grupas pēc skalas vērtībām; datu sagatavošana | отмечены пропуски; перекодирован столбец; перевёрнут пункт; рассчитана шкала; группы по значениям шкалы; подготовка данных |
| `research_report.TEXT` `plain_line` | Dataset: {name} ({rows} rows) · calculated {when} | Datu kopa: {name} (rindas: {rows}) · aprēķināts {when} | Набор данных: {name} (строк: {rows}) · рассчитано {when} |

The names of methods that a report writes beside a hypothesis or a task, and the program shows in the plan (`workspace_text.LABELS`; the other methods had theirs):

| English | Latviešu (draft) | Русский (draft) |
|---|---|---|
| Explore distributions (boxplot, Q–Q) | Sadalījuma izpēte (kastes diagramma, Q–Q) | Изучение распределений (ящичковая диаграмма, Q–Q) |
| Cronbach’s α | Kronbaha α | α Кронбаха |
| McDonald’s ω + item analysis | Makdonalda ω un apgalvojumu analīze | ω Макдональда и анализ пунктов |
| Scale quality: α, ω and item diagnostics | Skalas kvalitāte: α, ω un apgalvojumu diagnostika | Качество шкалы: α, ω и диагностика пунктов |
| Descriptive statistics of many variables | Daudzu mainīgo aprakstošā statistika | Описательная статистика многих переменных |
| Chi-square test of independence | Hī kvadrāta neatkarības tests | Критерий независимости хи-квадрат |
| ANCOVA / general linear model | ANCOVA / vispārīgais lineārais modelis | ANCOVA / общая линейная модель |
| Groups compared on several outcomes | Grupu salīdzinājums pēc vairākiem rezultāta mainīgajiem | Сравнение групп по нескольким зависимым переменным |

## The results on the screen (D36)

The names and the summaries of the methods, as the catalogue shows them (`workspace_text.LABELS`; the other names are in the table above and in the program's texts):

| English | Latviešu (draft) | Русский (draft) |
|---|---|---|
| Exploratory factor / component analysis | Izpētošā faktoru / komponentu analīze | Поисковый факторный / компонентный анализ |
| Correlation (Pearson / Spearman) | Korelācija (Pīrsona / Spīrmena) | Корреляция (Пирсона / Спирмена) |
| Correlation matrix with CIs and adjusted p | Korelāciju matrica ar TI un koriģēto p | Матрица корреляций с ДИ и скорректированным p |
| Two independent groups (Welch t / Mann–Whitney U) | Divas neatkarīgas grupas (Velča t / Manna–Vitnija U) | Две независимые группы (t Уэлча / U Манна–Уитни) |
| Three or more groups (ANOVA / Welch ANOVA / Kruskal–Wallis) | Trīs vai vairākas grupas (ANOVA / Velča ANOVA / Kraskela–Volisa tests) | Три или более группы (ANOVA / ANOVA Уэлча / критерий Краскела–Уоллиса) |
| Two paired measurements (paired t / Wilcoxon) | Divi saistīti mērījumi (pāru t tests / Vilkoksona tests) | Два связанных измерения (парный t-критерий / критерий Уилкоксона) |
| Three or more repeated measurements (RM ANOVA / Friedman) | Trīs vai vairāki atkārtoti mērījumi (atkārtoto mērījumu ANOVA / Frīdmana tests) | Три или более повторных измерения (ANOVA повторных измерений / критерий Фридмана) |
| Correlations: one variable with several | Korelācijas: viens mainīgais ar vairākiem | Корреляции: одна переменная с несколькими |
| Frequencies or mean, median and SD with a chart that suits the measurement level. | Biežumi vai vidējais, mediāna un SD ar mērījumu līmenim piemērotu diagrammu. | Частоты или среднее, медиана и SD с диаграммой, которая подходит уровню измерения. |
| Boxplot, normal Q–Q plot and assumption diagnostics, optionally by group. | Kastes diagramma, normālais Q–Q grafiks un pieņēmumu diagnostika; ja vajadzīgs, pa grupām. | Ящичковая диаграмма, нормальный график Q–Q и диагностика допущений; при желании по группам. |
| Internal consistency of items intended to measure one construct. | Viena konstrukta mērīšanai paredzētu apgalvojumu iekšējā saskaņotība. | Внутренняя согласованность пунктов, предназначенных для измерения одного конструкта. |
| One-factor omega with item–rest correlations, loadings and optional bootstrap CI. | Viena faktora omega ar katra apgalvojuma korelāciju ar pārējiem, slodzēm un, ja vajadzīgs, butstrapa TI. | Однофакторная омега с корреляцией каждого пункта с остальными, нагрузками и, при желании, бутстреп-ДИ. |
| Cronbach’s α with its interval, one-factor ω and every item: item–total correlation, α and ω if deleted, distribution, floor and ceiling, possible reverse keying. | Kronbaha α ar intervālu, viena faktora ω un katrs apgalvojums: korelācija ar kopējo vērtību, α un ω bez tā, sadalījums, grīdas un griestu efekts, iespējams apgriezts kodējums. | α Кронбаха с интервалом, однофакторная ω и каждый пункт: корреляция с общим баллом, α и ω без него, распределение, эффекты пола и потолка, возможное обратное кодирование. |
| Factorability, retention (scree, parallel analysis) and loadings for EFA or PCA. | Datu piemērotība, faktoru skaits (īpašvērtību grafiks, paralēlā analīze) un slodzes EFA vai PCA. | Пригодность данных, число факторов (график осыпи, параллельный анализ) и нагрузки для EFA или PCA. |
| Association between two ordinal or quantitative variables, with a scatterplot. | Divu ordinālu vai kvantitatīvu mainīgo saistība ar izkliedes diagrammu. | Связь двух порядковых или количественных переменных с диаграммой рассеяния. |
| Exploratory pairwise coefficients with pairwise N, as a heatmap (no p values). | Izpētes koeficients un N katram pārim siltumkartē (bez p vērtībām). | Разведочный коэффициент и N каждой пары на тепловой карте (без p-значений). |
| One table: N, missing, mean, SD, median, quartiles, minimum and maximum of each ordinal or quantitative variable. | Viena tabula: N, trūkstošās vērtības, vidējais, SD, mediāna, kvartiles, minimums un maksimums katram ordinālam vai kvantitatīvam mainīgajam. | Одна таблица: N, пропуски, среднее, SD, медиана, квартили, минимум и максимум каждой порядковой или количественной переменной. |
| Every pair of 2–16 variables with its N, coefficient, 95% CI and p-value; all p-values of the table adjusted together as one family. | Katrs pāris no 2–16 mainīgajiem ar tā N, koeficientu, 95% TI un p vērtību; visas tabulas p vērtības koriģētas kopā kā viena saime. | Каждая пара из 2–16 переменных с её N, коэффициентом, 95% ДИ и p-значением; все p-значения таблицы скорректированы вместе как одно семейство. |
| Association between two categorical variables with observed and expected counts. | Divu kategoriālu mainīgo saistība ar novērotajiem un sagaidāmajiem biežumiem. | Связь двух категориальных переменных с наблюдаемыми и ожидаемыми частотами. |
| Compare an ordinal or quantitative outcome between two independent groups. | Ordināla vai kvantitatīva rezultāta mainīgā salīdzinājums divās neatkarīgās grupās. | Сравнение порядковой или количественной зависимой переменной в двух независимых группах. |
| Omnibus comparison of 3–8 independent groups, with Holm-adjusted post-hoc pairs. | 3–8 neatkarīgu grupu kopējais salīdzinājums ar post-hoc pāriem un Holma korekciju. | Общее сравнение 3–8 независимых групп с post-hoc парами и поправкой Холма. |
| Within-person change between two measurements of the same people. | Izmaiņas starp diviem vienu un to pašu cilvēku mērījumiem. | Изменение между двумя измерениями одних и тех же людей. |
| Change across 3+ occasions of the same people, with Holm-adjusted pairs. | Izmaiņas trijos vai vairākos vienu un to pašu cilvēku mērījumos, ar pāriem un Holma korekciju. | Изменение в трёх и более измерениях одних и тех же людей, с парами и поправкой Холма. |
| Quantitative outcome explained by quantitative predictors, with diagnostics. | Kvantitatīva rezultāta mainīgā modelis ar kvantitatīviem prediktoriem un diagnostiku. | Модель количественной зависимой переменной с количественными предикторами и диагностикой. |
| 0/1 outcome explained by quantitative predictors: odds ratios, ROC and calibration. | Rezultāta mainīgā 0/1 modelis ar kvantitatīviem prediktoriem: izredžu attiecības, ROC un kalibrācija. | Модель зависимой переменной 0/1 с количественными предикторами: отношения шансов, ROC и калибровка. |
| Group differences adjusted for quantitative covariates (or group × covariate GLM). | Grupu atšķirības, koriģētas pēc kvantitatīviem kovariātiem (vai GLM ar grupas × kovariāta mijiedarbību). | Различия групп с поправкой на количественные ковариаты (или GLM с взаимодействием группа × ковариата). |
| Pearson, Spearman or Kendall between one variable and several others in one run, with N per pair, intervals and a multiple-comparison adjustment. | Viena mainīgā Pīrsona, Spīrmena vai Kendala korelācijas ar vairākiem citiem vienā aprēķinā, ar katra pāra N, intervāliem un daudzkārtējo salīdzinājumu korekciju. | Корреляции Пирсона, Спирмена или Кендалла одной переменной с несколькими другими за один расчёт, с N каждой пары, интервалами и поправкой на множественные сравнения. |
| Kruskal–Wallis for 3–8 groups or a two-group test, on several outcomes in one run, with a multiple-comparison adjustment. | Kraskela–Volisa tests 3–8 grupām vai divu grupu tests vairākiem rezultāta mainīgajiem vienā aprēķinā, ar daudzkārtējo salīdzinājumu korekciju. | Критерий Краскела–Уоллиса для 3–8 групп или критерий для двух групп по нескольким зависимым переменным за один расчёт, с поправкой на множественные сравнения. |
| Quantitative outcome with quantitative predictors, category variables as dummy codes against a stated reference category, and an optional product term. | Kvantitatīvs rezultāta mainīgais ar kvantitatīviem prediktoriem, kategoriāliem mainīgajiem (kodēti kā fiktīvie pret norādīto atsauces kategoriju) un, ja vajadzīgs, reizinājumu. | Количественная зависимая переменная с количественными предикторами, категориальными переменными (закодированы как фиктивные относительно указанной опорной категории) и, при желании, произведением. |
| X → M → Y with one or several parallel mediators you name, covariates in every equation and a percentile bootstrap interval of each indirect effect. | X → M → Y ar vienu vai vairākiem paralēliem mediatoriem, kurus norādāt jūs, ar kovariātiem katrā vienādojumā un butstrapa procentiļu intervālu katram netiešajam efektam. | X → M → Y с одним или несколькими параллельными медиаторами, которые называете вы, с ковариатами в каждом уравнении и процентильным бутстреп-интервалом каждого косвенного эффекта. |
| X × W → Y: the interaction, simple slopes at W = mean ± 1 SD and the 16th/50th/84th percentiles, and Johnson–Neyman values of W. | X × W → Y: mijiedarbība, vienkāršie slīpumi, kad W ir vidējais ± 1 SD un 16., 50. un 84. procentile, un Džonsona–Neimana W vērtības. | X × W → Y: взаимодействие, простые наклоны при W = среднее ± 1 SD и при 16-м, 50-м и 84-м процентилях, а также значения W Джонсона–Неймана. |
| Moderated mediation: you choose whether W moderates X → M (Model 7) or M → Y (Model 14); conditional indirect effects and the index of moderated mediation with bootstrap intervals. | Moderēta mediācija: jūs izvēlaties, vai W moderē X → M (7. modelis) vai M → Y (14. modelis); nosacītie netiešie efekti un moderētās mediācijas indekss ar butstrapa intervāliem. | Модерируемая медиация: вы выбираете, модерирует ли W путь X → M (модель 7) или M → Y (модель 14); условные косвенные эффекты и индекс модерируемой медиации с бутстреп-интервалами. |

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `results.verified` | {title}: verified estimates | {title}: pārbaudītie novērtējumi | {title}: проверенные оценки |

Changed to the words of the Handbook, so the program uses one word for one thing: 54 notes about methods and 77 checks (`interpretation_i18n.py`), and the terms of the method notes (`statistical_guide.py`): *izlēcējs* for an outlier, *apgalvojums* for an item, *rezultāta mainīgais* for an outcome, *pilnie gadījumi* for complete cases; *пункт*, *зависимая переменная*, *допущения*, *полные случаи*.

## The layout of the Word file (D37)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `reports.layout` | Layout of the Word file | Word faila noformējums | Оформление файла Word |
| `reports.layout.apa7` | APA 7 | APA 7 | APA 7 |
| `reports.layout.thesis` | thesis | noslēguma darbs | дипломная работа |
| `reports.layout.own` | own values | savas vērtības | свои значения |
| `reports.layout.apa7.choice` | APA 7: margins 25.4 mm, double spacing | APA 7: malas 25,4 mm, dubulta rindstarpa | APA 7: поля 25,4 мм, двойной интервал |
| `reports.layout.thesis.choice` | Thesis: left margin 30 mm, spacing 1.5 | Noslēguma darbs: kreisā mala 30 mm, rindstarpa 1,5 | Дипломная работа: левое поле 30 мм, интервал 1,5 |
| `reports.layout.own.choice` | My own values | Savas vērtības | Свои значения |
| `reports.layout.apa7.hint` | The number and title of a figure stand above it. Only the look of the page changes, never a number. | Attēla numurs un nosaukums ir virs attēla. Mainās tikai lapas izskats, nevis skaitļi. | Номер и название рисунка стоят над ним. Меняется только вид страницы, а не числа. |
| `reports.layout.thesis.hint` | The other margins are 20 mm, and the number and title of a figure stand below it. The guides of four Latvian universities ask for these values most often, but faculties differ: check yours. | Pārējās malas ir 20 mm, attēla numurs un nosaukums ir zem attēla. Četru Latvijas universitāšu norādījumos šīs vērtības prasītas visbiežāk, bet fakultātēs tās atšķiras: pārbaudiet savējās. | Остальные поля 20 мм, номер и название рисунка стоят под ним. В указаниях четырёх латвийских вузов эти значения встречаются чаще всего, но у факультетов они разные: сверьтесь со своими. |
| `reports.layout.own.hint` | A margin has 10 to 50 mm. Take the values from the guide of your programme. | Mala var būt no 10 līdz 50 mm. Vērtības ņemiet no savas programmas norādījumiem. | Поле может быть от 10 до 50 мм. Значения возьмите из указаний своей программы. |
| `reports.layout.left` | Left margin, mm | Kreisā mala, mm | Левое поле, мм |
| `reports.layout.right` | Right margin, mm | Labā mala, mm | Правое поле, мм |
| `reports.layout.top` | Top margin, mm | Augšējā mala, mm | Верхнее поле, мм |
| `reports.layout.bottom` | Bottom margin, mm | Apakšējā mala, mm | Нижнее поле, мм |
| `reports.layout.spacing` | Line spacing | Rindstarpa | Межстрочный интервал |
| `reports.layout.figure_title` | Figure title | Attēla nosaukums | Название рисунка |
| `reports.layout.above` | Above the figure | Virs attēla | Над рисунком |
| `reports.layout.below` | Below the figure | Zem attēla | Под рисунком |
| `reports.layout.invalid` | From 10 to 50 | No 10 līdz 50 | От 10 до 50 |
| `prov.export_layout` | layout: {name} | noformējums: {name} | оформление: {name} |

## The requirements of a programme (D38)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `reports.layout.guide` | as in the guide | kā norādījumos | как в указаниях |
| `reports.layout.guide.choice` | As in the guide: margins {left} and {right} mm, spacing {spacing} | Kā norādījumos: malas {left} un {right} mm, rindstarpa {spacing} | Как в указаниях: поля {left} и {right} мм, интервал {spacing} |
| `reports.layout.guide.hint` | Top and bottom margins: {top} and {bottom} mm. Figure title: {place}. Only the look of the page changes, never a number. | Augšējā un apakšējā mala: {top} un {bottom} mm. Attēla nosaukums: {place}. Mainās tikai lapas izskats, nevis skaitļi. | Верхнее и нижнее поле: {top} и {bottom} мм. Название рисунка: {place}. Меняется только вид страницы, а не числа. |
| `prov.export_grey` | figures: black and white | attēli: melnbalti | рисунки: чёрно-белые |
| `reports.figures` | Figures in the files | Attēli failos | Рисунки в файлах |
| `reports.figures.colour` | In colour | Krāsaini | Цветные |
| `reports.figures.grey` | Black and white | Melnbalti | Чёрно-белые |
| `reports.figures.hint` | In black and white, what only colour told apart gets a marker, a dash or a hatching. | Melnbaltos attēlos to, ko atšķīra tikai krāsa, atšķir punktu forma, līnijas veids vai svītrojums. | На чёрно-белых рисунках то, что различал только цвет, различают форма точек, вид линии или штриховка. |
| `reports.programme` | Requirements of my programme | Manas programmas prasības | Требования моей программы |
| `reports.programme.none` | No programme chosen | Programma nav izvēlēta | Программа не выбрана |
| `reports.programme.none_hint` | A profile fills in the settings below from the programme’s published guide and lists what to check. It never changes an analysis. So far there is psychology at RSU and at Daugavpils University. | Profils aizpilda turpmākos iestatījumus pēc programmas publicētajiem norādījumiem un parāda, ko pārbaudīt. Analīzi tas nemaina. Pagaidām ir psiholoģija RSU un Daugavpils Universitātē. | Профиль заполняет настройки ниже по опубликованным указаниям программы и показывает, что проверить. Анализ он не меняет. Пока есть психология в RSU и в Даугавпилсском университете. |
| `reports.programme.hint` | From the published guide, read on {date}. The university has not reviewed this list. Ask whether a newer guide applies. | No publicētajiem norādījumiem, lasīts {date}. Universitāte šo sarakstu nav pārbaudījusi. Pajautājiet, vai nav jaunāku norādījumu. | По опубликованным указаниям, прочитано {date}. Университет этот список не проверял. Спросите, нет ли более новых указаний. |
| `reports.programme.old` | This guide was read more than a year ago. Compare it with the current document. | Šie norādījumi lasīti pirms vairāk nekā gada. Salīdziniet tos ar pašreizējo dokumentu. | Эти указания прочитаны больше года назад. Сравните их с нынешним документом. |
| `reports.programme.newer` | The guides were read again on {date}; this report was set up from the list of {old}. Its settings have stayed as they were. | Norādījumi lasīti vēlreiz {date}; šī atskaite iestatīta pēc {old} saraksta. Tās iestatījumi nav mainīti. | Указания прочитаны снова {date}; этот отчёт настроен по списку от {old}. Его настройки остались прежними. |
| `reports.req.title` | What the guide asks for | Ko prasa norādījumi | Что просят указания |
| `reports.req.look` | Worth a look: {count} | Vērts paskatīties: {count} | Стоит посмотреть: {count} |
| `reports.req.fine` | The settings follow the guide | Iestatījumi atbilst norādījumiem | Настройки соответствуют указаниям |
| `reports.req.sets` | Filled in from the guide | Aizpildīts pēc norādījumiem | Заполнено по указаниям |
| `reports.req.always` | Every Word report of this program has it already | Tas jau ir katrā šīs programmas Word atskaitē | Это уже есть в каждом Word-отчёте этой программы |
| `reports.req.check` | What to check | Ko pārbaudīt | Что проверить |
| `reports.req.sources` | Where it is written | Kur tas rakstīts | Где это написано |
| `reports.req.open` | Open the document ({site}) | Atvērt dokumentu ({site}) | Открыть документ ({site}) |
| `reports.req.differs` | The report has another value now. | Atskaitē tagad ir cita vērtība. | Сейчас в отчёте другое значение. |
| `reports.req.english` | This report is in English, so its numbers have a decimal point. | Šī atskaite ir angļu valodā, tāpēc skaitļos ir decimālpunkts. | Этот отчёт на английском, поэтому в числах стоит точка. |
| `reports.req.again` | Take the guide’s values again | Atjaunot norādījumu vērtības | Вернуть значения из указаний |
| `reports.own.group` | Smallest compared group in this report: n = {n} ({title}). | Mazākā salīdzinātā grupa šajā atskaitē: n = {n} ({title}). | Самая маленькая сравниваемая группа в этом отчёте: n = {n} ({title}). |
| `reports.own.pairs` | Correlation with the smallest sample in this report: N = {n} ({title}). | Korelācija ar mazāko izlasi šajā atskaitē: N = {n} ({title}). | Корреляция с самой маленькой выборкой в этом отчёте: N = {n} ({title}). |
| `reports.own.sample` | Smallest sample of a test in this report: N = {n} ({title}). | Mazākā testa izlase šajā atskaitē: N = {n} ({title}). | Самая маленькая выборка проверки в этом отчёте: N = {n} ({title}). |
| `reports.own.no_sample` | This report has no comparison of groups and no correlation yet. | Šajā atskaitē vēl nav ne grupu salīdzinājuma, ne korelācijas. | В этом отчёте пока нет ни сравнения групп, ни корреляции. |
| `reports.own.reliability` | Reliability results in this report: {count}. | Ticamības rezultāti šajā atskaitē: {count}. | Результатов о надёжности в этом отчёте: {count}. |
| `reports.own.no_reliability` | This report has no reliability result yet. | Šajā atskaitē vēl nav ticamības rezultāta. | В этом отчёте пока нет результата о надёжности. |
| `reports.own.distributions` | Checks of distributions in this report: {count}. | Sadalījumu pārbaudes šajā atskaitē: {count}. | Проверок распределений в этом отчёте: {count}. |
| `reports.own.no_distributions` | This report has no check of distributions yet. The method for it: {method}. | Šajā atskaitē vēl nav sadalījumu pārbaudes. Metode tai: {method}. | В этом отчёте пока нет проверки распределений. Метод для неё: {method}. |
| `reports.own.statistics` | In this report: descriptive statistics – {describe}, tests of differences – {differences}, relationships and models – {models}. | Šajā atskaitē: aprakstošā statistika – {describe}, atšķirību testi – {differences}, sakarības un modeļi – {models}. | В этом отчёте: описательная статистика — {describe}, проверки различий — {differences}, связи и модели — {models}. |
| `reports.own.ai` | Requests to an AI provider recorded in this project: {count}. Name other AI tools too. | Šajā projektā reģistrētie pieprasījumi MI pakalpojumam: {count}. Norādiet arī citus MI rīkus. | Запросов к ИИ-сервису, записанных в этом проекте: {count}. Укажите и другие инструменты ИИ. |
| `reports.own.no_ai` | No request to an AI provider is recorded in this project. Other AI tools count too. | Šajā projektā nav reģistrētu pieprasījumu MI pakalpojumam. Jānorāda arī citi MI rīki. | В этом проекте не записано запросов к ИИ-сервису. Другие инструменты ИИ тоже нужно указать. |
| `reports.own.letters` | The program draws its figures for the page: letters and numbers of {size} points. | Programma attēlus zīmē lappusei: burti un skaitļi ir {size} punktu lieli. | Программа рисует рисунки под страницу: буквы и цифры {size} пунктов. |
| `reports.own.small_letters` | Letters of {size} points: {title}. You set the size of this figure in “Edit chart”. | Burti {size} punkti: {title}. Šī attēla lielumu noteicāt jūs sadaļā “Rediģēt diagrammu”. | Буквы {size} пт: {title}. Размер этого рисунка вы задали в «Редактировать график». |
| `reports.small_letters` | Look at these figures, their letters are smaller than {size} points: {titles}. | Apskatiet šos attēlus, burti tajos ir mazāki par {size} punktiem: {titles}. | Посмотрите эти рисунки, буквы в них мельче {size} пунктов: {titles}. |

In the Word report (D39): *{number}. attēla turpinājums* and *Рисунок {number} (продолжение)* over the rest of a figure of several pages (`report_docx.LABELS` `continued`). In the figures: *Mērījumu reize* / *Момент измерения*, *Iekļautie apgalvojumi* / *Включённые пункты*, and the sentences of a note about the pairs behind a coefficient and the two counts of a cell (`result_phrases.py`).

In the Word report: the notes of a correlation triangle (`matrix_n`, `matrix_stars`, `matrix_none`, `matrix_exploratory` in `research_report.py`) and the words *Korelācijas (Pīrsona r)*, *Komponente*, *Īpašvērtība*, *Simulētā 95. procentile* and *1. komponente* (`result_phrases.py`). The 46 rules of the three psychology guides in Latvian and Russian are paraphrases in `handbook/academic_requirements.json`; someone who teaches in each programme should compare them with the guide.

## Two p values of one test (D41)

Where a result tests a family: *Verified estimates* in the summary and in the tables. The names of the p values are the engine's (`multiple_comparisons.UNADJUSTED`, `ADJUSTED`), translated in `result_phrases.py`. In the Word report: `effects_columns_family`, `effects_family`, `estimate_ci_one` in `research_report.py`.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `est.ci_one` | individual 95% CI | individuālais 95% TI | индивидуальный 95% ДИ |
| `results.family_note` | The adjusted p takes all tests of this result into account; the intervals do not. | Koriģētā p ņem vērā visus šī rezultāta testus; intervāli to neņem vērā. | Скорректированное p учитывает все проверки этого результата; интервалы — нет. |

## Questions with several answers (D42)

The card *Several answers* on the Data page, the form of the analysis, and what an SPSS file cannot hold. The texts of the result are in `result_phrases.py` (*a question with several answers*), the names of the method and its options in `workspace_text.LABELS`, the checks in `interpretation_i18n.py`.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `data.view.answers` | Several answers | Vairākas atbildes | Несколько ответов |
| `answers.title` | Questions with several answers | Jautājumi ar vairākām atbildēm | Вопросы с несколькими ответами |
| `answers.body` | In “Which of these do you use?” a person may select several answers, so one question takes several columns. Say which columns belong together and what their codes mean, and the program counts the question as a whole. | Jautājumā “Ko no šī jūs lietojat?” var izvēlēties vairākas atbildes, tāpēc vienam jautājumam ir vairākas kolonnas. Norādiet, kuras kolonnas ir kopā un ko nozīmē to kodi, un programma saskaitīs jautājumu kopumā. | В вопросе «Чем из этого вы пользуетесь?» можно выбрать несколько ответов, поэтому у одного вопроса несколько столбцов. Укажите, какие столбцы относятся к вопросу и что значат их коды, и программа посчитает вопрос целиком. |
| `answers.add` | Define a question | Definēt jautājumu | Задать вопрос |
| `answers.count_all` | Count the answers ({count}) | Saskaitīt atbildes ({count}) | Посчитать ответы ({count}) |
| `answers.count_none` | Confirm a question first: its columns, its answers and their codes. | Vispirms apstipriniet jautājumu: tā kolonnas, atbildes un to kodus. | Сначала подтвердите вопрос: его столбцы, ответы и их коды. |
| `answers.unnamed` | (no question yet) | (vēl bez jautājuma) | (вопрос ещё не указан) |
| `answers.facts.dichotomy` | Answers: {answers}, a column for each | Atbildes: {answers}, katrai sava kolonna | Ответов: {answers}, у каждого свой столбец |
| `answers.facts.category` | Answers: {answers}; columns: {columns}, one for each mention | Atbildes: {answers}; kolonnas: {columns}, katram minējumam sava | Ответов: {answers}; столбцов: {columns}, по одному на упоминание |
| `answers.state.confirm` | To confirm: compare it with the questionnaire. | Jāapstiprina: salīdziniet ar anketu. | Нужно подтвердить: сверьте с анкетой. |
| `answers.state.ready` | Confirmed. Answered: {answered} of {asked}. | Apstiprināts. Atbildēja: {answered} no {asked}. | Подтверждён. Ответили: {answered} из {asked}. |
| `answers.state.counted` | Counted: {answered} respondents, {responses} answers. | Saskaitīts: respondenti – {answered}, atbildes – {responses}. | Посчитан: респондентов — {answered}, ответов — {responses}. |
| `answers.source.spss` | From the SPSS file | No SPSS faila | Из файла SPSS |
| `answers.source.codebook` | From the codebook | No kodu grāmatas | Из кодовой книги |
| `answers.source.questionnaire` | From the questionnaire | No anketas | Из анкеты |
| `answers.label` | The question | Jautājums | Вопрос |
| `answers.label_hint` | As in the questionnaire | Kā anketā | Как в анкете |
| `answers.name` | Short name | Īss nosaukums | Короткое имя |
| `answers.name_hint` | Latin letters, digits and _, for SPSS | Latīņu burti, cipari un _, SPSS vajadzībām | Латинские буквы, цифры и _, для SPSS |
| `answers.kind` | How the table holds the answers | Kā atbildes ir tabulā | Как ответы хранятся в таблице |
| `answers.kind.dichotomy` | A column for each answer | Kolonna katrai atbildei | Столбец для каждого ответа |
| `answers.kind.category` | A column for each mention | Kolonna katram minējumam | Столбец для каждого упоминания |
| `answers.kind_body` | A column for each answer says whether that answer was selected, often 1 or 0. A column for each mention holds the code of the first, second or third answer given. | Kolonna katrai atbildei rāda, vai šī atbilde izvēlēta, bieži 1 vai 0. Kolonnā katram minējumam ir pirmās, otrās vai trešās dotās atbildes kods. | Столбец для каждого ответа показывает, выбран ли этот ответ, часто 1 или 0. В столбце для каждого упоминания стоит код первого, второго или третьего названного ответа. |
| `answers.columns` | Columns of this question | Šī jautājuma kolonnas | Столбцы этого вопроса |
| `answers.codes` | What the codes mean | Ko nozīmē kodi | Что значат коды |
| `answers.selected` | “Selected” is | “Izvēlēta” ir | «Выбран» — это |
| `answers.unselected` | “Not selected” is | “Nav izvēlēta” ir | «Не выбран» — это |
| `answers.code.any` | any entry in the cell | jebkurš ieraksts šūnā | любая запись в ячейке |
| `answers.code.empty` | an empty cell | tukša šūna | пустая ячейка |
| `answers.missing` | Codes for “no answer” | Kodi “nav atbildes” | Коды «нет ответа» |
| `answers.missing_hint` | e.g. 9, 99 | piem., 9, 99 | напр. 9, 99 |
| `answers.answers` | The answers | Atbildes | Ответы |
| `answers.answers_body` | Compare each answer with its column or code. These labels stand in the table and the figure. | Salīdziniet katru atbildi ar tās kolonnu vai kodu. Šīs etiķetes ir tabulā un attēlā. | Сверьте каждый ответ с его столбцом или кодом. Эти подписи будут в таблице и на рисунке. |
| `answers.answer_code` | Code {code} | Kods {code} | Код {code} |
| `answers.selected_n` | selected: {count} | izvēlēta: {count} | выбран: {count} |
| `answers.none` | The answer “none of these” | Atbilde “nekas no minētā” | Ответ «ничего из этого» |
| `answers.none.no` | (not among the answers) | (nav starp atbildēm) | (нет среди ответов) |
| `answers.rules` | Not selected, or no answer? | Nav izvēlēta vai nav atbildes? | Не выбран или нет ответа? |
| `answers.rules_body` | The table cannot tell whether a person selected nothing or did not answer. You know how the answers were collected. | No tabulas nevar zināt, vai cilvēks neko neizvēlējās vai neatbildēja. Jūs zināt, kā atbildes vāktas. | По таблице нельзя узнать, ничего не выбрал человек или не ответил. Вы знаете, как собирали ответы. |
| `answers.nothing` | Rows with “not selected” everywhere: {count} | Rindas, kurās visur ir “nav izvēlēta”: {count} | Строк, где везде «не выбран»: {count} |
| `answers.empty` | Rows without any code: {count} | Rindas bez neviena koda: {count} | Строк без единого кода: {count} |
| `answers.partial` | Rows with a code for some answers only: {count} | Rindas, kurās kods ir tikai dažām atbildēm: {count} | Строк, где код есть только у части ответов: {count} |
| `answers.means.none` | answered, nothing selected | atbildēja, neko neizvēlējās | ответили, ничего не выбрали |
| `answers.means.missing` | no answer | neatbildēja | не ответили |
| `answers.partial.exclude` | left out | izlaist | исключить |
| `answers.partial.unselected` | empty cells mean “not selected” | tukša šūna nozīmē “nav izvēlēta” | пустая ячейка значит «не выбран» |
| `answers.asked` | Who was asked | Kam jautāts | Кому задавали вопрос |
| `answers.asked.all` | everyone | visiem | всем |
| `answers.asked.values` | Only people with this code in “{name}”: | Tikai cilvēkiem ar šādu kodu kolonnā “{name}”: | Только людям с таким кодом в «{name}»: |
| `answers.preview` | Rows: {rows}. Asked: {asked}. No answer: {no_answer}. Left out as incomplete: {incomplete}. Answered: {answered}, of these nothing selected: {nothing}. | Rindas: {rows}. Jautāts: {asked}. Nav atbildes: {no_answer}. Izlaisti kā nepilnīgi: {incomplete}. Atbildēja: {answered}, no tiem neko neizvēlējās: {nothing}. | Строк: {rows}. Вопрос задали: {asked}. Нет ответа: {no_answer}. Исключено как неполные: {incomplete}. Ответили: {answered}, из них ничего не выбрали: {nothing}. |
| `answers.stale` | It was changed after you confirmed it. Compare it again. | Pēc apstiprināšanas tas mainīts. Salīdziniet vēlreiz. | После подтверждения его изменили. Сверьте ещё раз. |
| `answers.levels` | With this you also confirm that the columns hold codes, not amounts (nominal). | Ar to jūs apstiprināt arī to, ka kolonnās ir kodi, nevis daudzumi (nominālā skala). | Этим вы подтверждаете и то, что в столбцах коды, а не количества (номинальная шкала). |
| `answers.suggest` | These columns look like one question: | Šīs kolonnas izskatās pēc viena jautājuma: | Эти столбцы похожи на один вопрос: |
| `answers.suggest_row` | {first} … {last} ({count}) | {first} … {last} ({count}) | {first} … {last} ({count}) |
| `answers.split` | Several answers in one cell: | Vairākas atbildes vienā šūnā: | Несколько ответов в одной ячейке: |
| `answers.split_row` | {name}: {answers} | {name}: {answers} | {name}: {answers} |
| `answers.split_use` | Make a column for each answer | Izveidot kolonnu katrai atbildei | Сделать столбец для каждого ответа |
| `answers.split_done` | New columns: {count}. The column {name} stays as it is. Now compare the question with the questionnaire. | Jaunas kolonnas: {count}. Kolonna {name} paliek, kāda ir. Tagad salīdziniet jautājumu ar anketu. | Новых столбцов: {count}. Столбец {name} остался как был. Теперь сверьте вопрос с анкетой. |
| `answers.split_failed` | The column {name} was not split: {error} | Kolonna {name} nav sadalīta: {error} | Столбец {name} не разделён: {error} |
| `answers.counted` | Questions counted: {count}. They are on Results. | Saskaitīti jautājumi: {count}. Tie ir lapā Rezultāti. | Посчитано вопросов: {count}. Они на странице «Результаты». |
| `answers.count_failed` | {name}: {error} | {name}: {error} | {name}: {error} |
| `answers.none_ready` | No question with several answers is confirmed for this table yet. Define it on the Data page. | Šai tabulai vēl nav apstiprināta neviena jautājuma ar vairākām atbildēm. Definējiet to lapā Dati. | Для этой таблицы ещё не подтверждён ни один вопрос с несколькими ответами. Задайте его на странице «Данные». |
| `answers.as_in_result` | As in the result: {label} | Kā rezultātā: {label} | Как в результате: {label} |
| `answers.value.selected` | Selected | Izvēlēta | Выбран |
| `answers.value.unselected` | Not selected | Nav izvēlēta | Не выбран |
| `q.none_option` | “None of these”, if the question offers it | “Nekas no minētā”, ja jautājumā tāda atbilde ir | «Ничего из этого», если такой ответ есть |
| `q.none_hint` | e.g. None of these | piem., Nekas no minētā | напр. Ничего из этого |
| `q.none_body` | Choosing it clears the other answers. Without it, a person who ticks nothing counts as “no answer”: nobody can tell whether nothing applies or the question was skipped. | Ja to izvēlas, pārējās atbildes tiek noņemtas. Bez tās cilvēks, kas neko neatzīmē, tiek skaitīts kā “nav atbildes”: nevar zināt, vai nekas neder vai jautājums izlaists. | Если его выбрать, остальные ответы снимаются. Без него человек, который ничего не отметил, считается как «нет ответа»: нельзя узнать, ничего не подошло или вопрос пропущен. |
| `q.template.students` | Students / several answers | Studenti / vairākas atbildes | Студенты / несколько ответов |
| `sample.students` | Students · several answers, from a questionnaire | Studenti · vairākas atbildes, no anketas | Студенты · несколько ответов, из анкеты |
| `sample.volunteering` | Volunteering · several answers, SPSS file | Brīvprātīgais darbs · vairākas atbildes, SPSS fails | Волонтёрство · несколько ответов, файл SPSS |
| `sample.customers` | Customers · several answers in one cell | Klienti · vairākas atbildes vienā šūnā | Клиенты · несколько ответов в одной ячейке |
| `answers.columns_now` | Columns: {names} | Kolonnas: {names} | Столбцы: {names} |
| `answers.columns_change` | Change the columns | Mainīt kolonnas | Изменить столбцы |
| `answers.columns_done` | Hide the list of columns | Paslēpt kolonnu sarakstu | Скрыть список столбцов |
| `answers.asked.many` | Many rows have no answer. If the question was for some people only, choose the column that tells who they are. | Daudzās rindās nav atbildes. Ja jautājums bija tikai daļai cilvēku, izvēlieties kolonnu, kas parāda, kuriem. | Во многих строках нет ответа. Если вопрос задавали не всем, выберите столбец, по которому видно кому. |
| `vars.role.asked` | who was asked | kam jautāts | кому задавали вопрос |
| `answers.need.asked` | Choose who was asked: at least one code of “{name}”. | Izvēlieties, kam jautāts: vismaz vienu “{name}” kodu. | Выберите, кому задавали вопрос: хотя бы один код «{name}». |
| `why.part_of_question` | This column is one answer of the question “{question}”. To count all its answers together, open “Questions with several answers” under All methods. | Šī kolonna ir viena no atbildēm uz jautājumu “{question}”. Lai saskaitītu visas atbildes kopā, sadaļā “Visas metodes” atveriet “Jautājumi ar vairākām atbildēm”. | Этот столбец — один из ответов на вопрос «{question}». Чтобы посчитать все ответы вместе, откройте «Вопросы с несколькими ответами» в разделе «Все методы». |
| `answers.rule.nothing` | “not selected” everywhere | visur “nav izvēlēta” | везде «не выбран» |
| `answers.rule.empty` | no code at all | neviena koda | ни одного кода |
| `answers.rule.partial` | a code for some answers only | kods tikai dažām atbildēm | код только у части ответов |
| `answers.need.name` | Give it a short name: Latin letters, digits and _, first a letter. | Dodiet īsu nosaukumu: latīņu burti, cipari un _, vispirms burts. | Дайте короткое имя: латинские буквы, цифры и _, первой буква. |
| `answers.need.taken` | Another question has the short name {name} already. | Īsais nosaukums {name} jau ir citam jautājumam. | Короткое имя {name} уже есть у другого вопроса. |
| `answers.need.label` | Write the question. | Ierakstiet jautājumu. | Впишите вопрос. |
| `answers.need.columns` | Choose at least two columns. | Izvēlieties vismaz divas kolonnas. | Выберите хотя бы два столбца. |
| `answers.need.fewer` | A question can have at most {count} columns and answers. | Jautājumam var būt ne vairāk par {count} kolonnām un atbildēm. | У вопроса может быть не больше {count} столбцов и ответов. |
| `answers.need.present` | Not in this table: {names}. | Šajā tabulā nav: {names}. | Нет в этой таблице: {names}. |
| `answers.need.selected` | Say which code means “selected”. | Norādiet, kurš kods nozīmē “izvēlēta”. | Укажите, какой код значит «выбран». |
| `answers.need.two_codes` | The code {code} cannot mean two things. | Kods {code} nevar nozīmēt divas lietas. | Код {code} не может значить две вещи. |
| `answers.need.answers` | There is no answer to count. | Nav nevienas atbildes, ko skaitīt. | Нет ни одного ответа, который можно посчитать. |
| `answers.need.labels` | Give every answer a label. | Katrai atbildei ierakstiet etiķeti. | Дайте подпись каждому ответу. |
| `answers.need.distinct` | Two answers have the label “{label}”. | Divām atbildēm ir etiķete “{label}”. | У двух ответов подпись «{label}». |
| `answers.need.codes` | Codes that the question does not know: {codes}. Say what they mean, or correct the data. | Kodi, ko jautājums nepazīst: {codes}. Norādiet, ko tie nozīmē, vai izlabojiet datus. | Коды, которых вопрос не знает: {codes}. Укажите, что они значат, или исправьте данные. |
| `role.answer_columns` | Columns of the question | Jautājuma kolonnas | Столбцы вопроса |
| `role.asked` | Who was asked | Kam jautāts | Кому задавали вопрос |
| `task.title_answers` | Answers: {label} | Atbildes: {label} | Ответы: {label} |
| `export.change.sets_left_out` | Questions with several answers that an SPSS file cannot hold as a set, or that you have not confirmed: {names}. Their columns are in the file. | Jautājumi ar vairākām atbildēm, ko SPSS fails nevar glabāt kā kopu vai ko neesat apstiprinājis: {names}. To kolonnas failā ir. | Вопросы с несколькими ответами, которые файл SPSS не может хранить как набор или которые вы не подтвердили: {names}. Их столбцы в файле есть. |
| `export.change.set_rules` | Of a question with several answers ({names}) an SPSS file holds the columns, the question and the code for “selected”. What an empty row means and who was asked is only in the codebook. | No jautājuma ar vairākām atbildēm ({names}) SPSS fails glabā kolonnas, jautājumu un kodu “izvēlēta”. Ko nozīmē tukša rinda un kam jautāts, ir tikai kodu grāmatā. | О вопросе с несколькими ответами ({names}) файл SPSS хранит столбцы, вопрос и код «выбран». Что значит пустая строка и кому задавали вопрос, есть только в кодовой книге. |
| `role.by_groups` | Also for each group of (optional) | Arī katrai grupai pēc (pēc izvēles) | Также для каждой группы по (по желанию) |
| `answers.by_groups` | Also for each group of | Arī katrai grupai pēc | Также для каждой группы по |
| `answers.by_groups.none` | (no groups) | (bez grupām) | (без групп) |
| `answers.by_groups.hint` | To describe groups side by side, confirm the level of a grouping variable on Variables. | Lai aprakstītu grupas līdzās, skatā Mainīgie apstipriniet grupu mainīgā mērījumu līmeni. | Чтобы описать группы рядом, подтвердите уровень группирующей переменной на вкладке «Переменные». |
| `answers.need.groups` | “{name}” has {count} different values. Choose a variable with at most {most} groups. | Mainīgajam “{name}” ir dažādas vērtības: {count}. Izvēlieties mainīgo, kurā grupu nav vairāk par {most}. | У «{name}» разных значений: {count}. Выберите переменную, в которой групп не больше {most}. |
| `task.title_answers_by` | Answers: {label} · by {group} | Atbildes: {label} · pēc {group} | Ответы: {label} · по {group} |

## The questionnaire workspace (D45)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `q.start.title` | Start a questionnaire | Sākt anketu | Начать анкету |
| `q.start.blank` | Empty questionnaire | Tukša anketa | Пустая анкета |
| `q.drafts` | Continue a draft | Turpināt melnrakstu | Продолжить черновик |
| `q.drafts.none` | No drafts yet. What you write is saved here by itself. | Melnrakstu vēl nav. Tas, ko rakstāt, šeit saglabājas pats. | Черновиков пока нет. То, что вы пишете, сохраняется здесь само. |
| `q.drafts.unread` | Draft files that could not be read (they were left as they are): {names} | Melnrakstu faili, ko neizdevās nolasīt (tie atstāti neskarti): {names} | Файлы черновиков, которые не удалось прочитать (они не тронуты): {names} |
| `q.drafts.continue` | Continue | Turpināt | Продолжить |
| `q.drafts.saved` | saved {when} | saglabāts {when} | сохранён {when} |
| `q.drafts.delete` | Delete the draft | Dzēst melnrakstu | Удалить черновик |
| `q.drafts.delete_body` | The draft “{title}” ({questions}) will be deleted. Published questionnaires and their responses stay. | Melnraksts “{title}” ({questions}) tiks dzēsts. Publicētās anketas un to atbildes paliek. | Черновик «{title}» ({questions}) будет удалён. Опубликованные анкеты и их ответы останутся. |
| `q.all` | All questionnaires | Visas anketas | Все анкеты |
| `q.state.saved` | Saved on this computer | Saglabāta šajā datorā | Сохранена на этом компьютере |
| `q.state.new` | New: nothing to save yet | Jauna: vēl nav ko saglabāt | Новая: сохранять пока нечего |
| `q.state.unsaved` | Not saved: {error} | Nav saglabāta: {error} | Не сохранена: {error} |
| `q.state.published` | Published as version {version}; a change starts version {next} | Publicēta kā {version}. versija; izmaiņas sāk {next}. versiju | Опубликована как версия {version}; изменение начнёт версию {next} |
| `q.mode.build` | Build | Veidot | Составить |
| `q.mode.logic` | Logic | Nosacījumi | Условия |
| `q.mode.preview` | Preview | Priekšskatīt | Просмотр |
| `q.mode.responses` | Responses | Atbildes | Ответы |
| `q.to_correct` | To correct: {count} | Jāizlabo: {count} | Исправить: {count} |
| `q.to_correct_tip` | Go to the first one | Iet uz pirmo | Перейти к первому |
| `q.start_item` | Title and information | Nosaukums un informācija | Название и информация |
| `q.start_body` | The participants read this before the first question: who asks, what for, how long it takes, what happens with the answers. | Dalībnieki to izlasa pirms pirmā jautājuma: kas jautā, kādam nolūkam, cik ilgi tas aizņem un kas notiek ar atbildēm. | Участники читают это перед первым вопросом: кто спрашивает, зачем, сколько времени это займёт и что будет с ответами. |
| `q.find` | Find | Atrast | Найти |
| `q.only_problems` | Only those to correct | Tikai labojamie | Только с ошибками |
| `q.no_match` | No question matches. | Neviens jautājums neatbilst. | Ни один вопрос не подходит. |
| `q.position` | Question {number} of {count} | {number}. jautājums no {count} | Вопрос {number} из {count} |
| `q.previous` | Previous | Iepriekšējais | Предыдущий |
| `q.next` | Next | Nākamais | Следующий |
| `q.add_kind` | Add a question of this type | Pievienot šāda veida jautājumu | Добавить вопрос такого типа |
| `q.add_here` | Add a question after this one | Pievienot jautājumu aiz šī | Добавить вопрос после этого |
| `q.deleted` | Deleted: “{prompt}”. | Dzēsts: “{prompt}”. | Удалён: «{prompt}». |
| `q.deleted_rules` | Questions that had a rule about it and are shown to everyone now: {numbers}. | Jautājumi, kuru nosacījums bija par to un kurus tagad rāda visiem: {numbers}. | Вопросы, условие которых было о нём и которые теперь видят все: {numbers}. |
| `q.undo` | Undo | Atsaukt | Отменить |
| `q.codes` | Codes and labels | Kodi un etiķetes | Коды и подписи |
| `q.codes.body` | The code goes into the data; the respondent reads the label. | Kods nonāk datos; respondents lasa etiķeti. | Код попадает в данные; респондент читает подпись. |
| `q.code` | Code | Kods | Код |
| `q.code.label` | Label of {code} | Etiķete: {code} | Подпись для {code} |
| `q.code.add` | Add a code | Pievienot kodu | Добавить код |
| `q.code.remove` | Remove the code {code} | Noņemt kodu {code} | Убрать код {code} |
| `q.code.twice` | Two answers have the code {code}. The scale is saved when every code is there once. | Divām atbildēm ir kods {code}. Skala tiks saglabāta, kad katrs kods būs vienreiz. | У двух ответов код {code}. Шкала сохранится, когда каждый код будет один раз. |
| `q.scale.here` | Use for this question | Lietot šim jautājumam | Для этого вопроса |
| `q.scale.section` | Use in the whole section | Lietot visā sadaļā | Во всём разделе |
| `q.more` | More settings | Citi iestatījumi | Другие настройки |
| `q.more.body` | Variable name, section, page, scoring | Mainīgā nosaukums, sadaļa, lapa, punktu skaitīšana | Имя переменной, раздел, страница, подсчёт баллов |
| `q.new_section` | Start a section here | Sākt sadaļu šeit | Начать раздел здесь |
| `q.new_section_name` | New section | Jauna sadaļa | Новый раздел |
| `q.new_page` | Start a page here | Sākt lapu šeit | Начать страницу здесь |
| `q.join_page` | Join with the page before | Apvienot ar iepriekšējo lapu | Объединить с предыдущей страницей |
| `q.page` | Page {number} | {number}. lapa | Страница {number} |
| `q.page_title` | Title of page {number} | {number}. lapas virsraksts | Заголовок страницы {number} |
| `q.scale_id` | Belongs to the scale | Pieder skalai | Относится к шкале |
| `q.scale_id_hint` | A short name, e.g. calm | Īss nosaukums, piem., calm | Короткое имя, напр. calm |
| `q.reverse` | Reverse-keyed: a high answer means less of what the scale measures | Apgrieztais: augsta atbilde nozīmē mazāk no tā, ko skala mēra | Обратный пункт: высокий ответ значит меньше того, что измеряет шкала |
| `q.missing.DK` | Offer “I do not know”, with this label | Piedāvāt “Nezinu” ar šo etiķeti | Предлагать «Не знаю» с этой подписью |
| `q.missing.PNA` | Offer “I prefer not to answer”, with this label | Piedāvāt “Nevēlos atbildēt” ar šo etiķeti | Предлагать «Не хочу отвечать» с этой подписью |
| `q.anchor.min` | Label of the lowest answer | Zemākās atbildes etiķete | Подпись самого низкого ответа |
| `q.anchor.max` | Label of the highest answer | Augstākās atbildes etiķete | Подпись самого высокого ответа |
| `q.beside` | Respondent’s view beside | Respondenta skats līdzās | Вид респондента рядом |
| `q.keys` | Keys: Alt+↑ / Alt+↓ previous / next question · Alt+Shift+↑ / ↓ move it | Taustiņi: Alt+↑ / Alt+↓ iepriekšējais / nākamais jautājums · Alt+Shift+↑ / ↓ pārvietot to | Клавиши: Alt+↑ / Alt+↓ предыдущий / следующий вопрос · Alt+Shift+↑ / ↓ переместить его |
| `q.logic.title` | Who sees which question | Kas redz kuru jautājumu | Кто видит какой вопрос |
| `q.logic.body` | A question without a rule is shown to everyone. A rule looks at the answer to one earlier question; a question that is not shown has no answer. | Jautājumu bez nosacījuma rāda visiem. Nosacījums skatās uz atbildi vienā agrākā jautājumā; jautājumam, ko nerāda, nav atbildes. | Вопрос без условия видят все. Условие смотрит на ответ на один более ранний вопрос; у вопроса, который не показан, нет ответа. |
| `q.logic.none` | Every question is shown to everyone. | Visus jautājumus rāda visiem. | Все вопросы видят все. |
| `q.logic.shown_if` | is shown only if | rāda tikai, ja | показывается, только если |
| `q.logic.add` | Add a rule for | Pievienot nosacījumu jautājumam | Добавить условие для вопроса |
| `q.logic.open` | Open question {number} | Atvērt {number}. jautājumu | Открыть вопрос {number} |
| `q.logic.change` | Change the rule | Mainīt nosacījumu | Изменить условие |
| `q.logic.done` | Done | Gatavs | Готово |
| `q.logic.never` | No answer fulfils this rule: nobody would see the question. | Neviena atbilde neizpilda šo nosacījumu: jautājumu neviens neredzētu. | Ни один ответ не выполняет это условие: вопрос никто не увидит. |
| `q.logic.never_after` | Question {number}, on which it depends, is never shown. | {number}. jautājumu, no kura tas atkarīgs, nekad nerāda. | Вопрос {number}, от которого он зависит, никогда не показывается. |
| `q.preview.again` | Start again | Sākt no jauna | Начать заново |
| `q.preview.note` | A trial: nothing that is answered here is saved. | Izmēģinājums: nekas, kas šeit atbildēts, netiek saglabāts. | Проба: ничего из того, что здесь отвечено, не сохраняется. |
| `q.preview.end` | The questionnaire ends here. | Anketa šeit beidzas. | Здесь анкета заканчивается. |
| `q.responses.body` | Publishing fixes a questionnaire as a version on this computer; responses are collected here. Nothing is online: this program has no online survey. | Publicēšana nostiprina anketu kā versiju šajā datorā; atbildes vāc šeit. Nekas nav tiešsaistē: šai programmai nav tiešsaistes aptaujas. | Публикация закрепляет анкету как версию на этом компьютере; ответы собираются здесь. В интернете ничего нет: онлайн-опроса в программе нет. |
| `q.version` | Version {number} | {number}. versija | Версия {number} |
| `q.version_of` | Versions of this questionnaire | Šīs anketas versijas | Версии этой анкеты |
| `q.version_none` | This questionnaire is not published yet. Publish it to collect responses. | Šī anketa vēl nav publicēta. Publicējiet to, lai vāktu atbildes. | Эта анкета ещё не опубликована. Опубликуйте её, чтобы собирать ответы. |
| `q.published_on` | published {date} | publicēta {date} | опубликована {date} |
| `q.new_version` | Make a new version | Veidot jaunu versiju | Создать новую версию |
| `q.new_version_tip` | Opens a draft with the same questions. The published version and its responses stay as they are. | Atver melnrakstu ar tiem pašiem jautājumiem. Publicētā versija un tās atbildes paliek, kādas ir. | Открывает черновик с теми же вопросами. Опубликованная версия и её ответы останутся как есть. |
| `qcheck.title_short` | The title needs at least {least} characters. | Nosaukumā jābūt vismaz {least} rakstzīmēm. | В названии должно быть не меньше {least} знаков. |
| `qcheck.title_long` | The title has {count} characters; at most {most} are possible. | Nosaukumā rakstzīmju: {count}; iespējams ne vairāk kā {most}. | В названии знаков: {count}; возможно не больше {most}. |
| `qcheck.description_long` | The information has {count} characters; at most {most} are possible. | Informācijā rakstzīmju: {count}; iespējams ne vairāk kā {most}. | В информации знаков: {count}; возможно не больше {most}. |
| `qcheck.none` | There is no question yet. | Jautājumu vēl nav. | Вопросов пока нет. |
| `qcheck.many` | There are {count} questions; at most {most} are possible. | Jautājumu: {count}; iespējams ne vairāk kā {most}. | Вопросов: {count}; возможно не больше {most}. |
| `qcheck.page_order` | The pages must follow one another, from page 1. | Lapām jāseko citai pēc citas, sākot ar 1. | Страницы должны идти подряд, начиная с первой. |
| `qcheck.key` | The variable name “{key}” cannot be used: begin with a letter A–Z, then letters, digits and _. | Mainīgā nosaukumu “{key}” nevar lietot: sāciet ar burtu A–Z, tad burti, cipari un _. | Имя переменной «{key}» не подходит: начните с буквы A–Z, дальше буквы, цифры и _. |
| `qcheck.key_taken` | Another question has the variable name “{key}” already. | Mainīgā nosaukums “{key}” jau ir citam jautājumam. | Имя переменной «{key}» уже есть у другого вопроса. |
| `qcheck.prompt_short` | Write the question. | Ierakstiet jautājumu. | Напишите вопрос. |
| `qcheck.prompt_long` | The question has {count} characters; at most {most} are possible. | Jautājumā rakstzīmju: {count}; iespējams ne vairāk kā {most}. | В вопросе знаков: {count}; возможно не больше {most}. |
| `qcheck.kind` | Choose the answer type (now: {kind}). | Izvēlieties atbildes veidu (tagad: {kind}). | Выберите тип ответа (сейчас: {kind}). |
| `qcheck.options_count` | A question has {least} to {most} choices; here there are {count}. | Jautājumam ir no {least} līdz {most} izvēlēm; šeit to ir {count}. | У вопроса от {least} до {most} вариантов; здесь их {count}. |
| `qcheck.option_empty` | One choice is empty. | Viena izvēle ir tukša. | Один вариант пустой. |
| `qcheck.option_long` | The choice “{option}…” is longer than {most} characters. | Izvēle “{option}…” ir garāka par {most} rakstzīmēm. | Вариант «{option}…» длиннее {most} знаков. |
| `qcheck.option_twice` | The choice “{option}” is there twice. | Izvēle “{option}” ir divreiz. | Вариант «{option}» повторяется. |
| `qcheck.options_extra` | This answer type has no choices. | Šim atbildes veidam nav izvēļu. | У этого типа ответа нет вариантов. |
| `qcheck.none_option` | “{option}” must be one of the choices. | “{option}” jābūt starp izvēlēm. | «{option}» должно быть среди вариантов. |
| `qcheck.consent_required` | A consent must be required. | Piekrišanai jābūt obligātai. | Согласие должно быть обязательным. |
| `qcheck.consent_rule` | A consent is asked of everyone; it cannot have a rule. | Piekrišanu jautā visiem; tai nevar būt nosacījuma. | Согласие спрашивают у всех; условия у него быть не может. |
| `qcheck.section_long` | The name of the section is longer than {most} characters. | Sadaļas nosaukums ir garāks par {most} rakstzīmēm. | Название раздела длиннее {most} знаков. |
| `qcheck.page_title_long` | The title of the page is longer than {most} characters. | Lapas virsraksts ir garāks par {most} rakstzīmēm. | Заголовок страницы длиннее {most} знаков. |
| `qcheck.page_title_differs` | Page {page} has the title “{title}” already. | {page}. lapai jau ir virsraksts “{title}”. | У страницы {page} уже есть заголовок «{title}». |
| `qcheck.scale_id` | The scale name “{name}” cannot be used: begin with a letter A–Z, then letters, digits and _. | Skalas nosaukumu “{name}” nevar lietot: sāciet ar burtu A–Z, tad burti, cipari un _. | Имя шкалы «{name}» не подходит: начните с буквы A–Z, дальше буквы, цифры и _. |
| `qcheck.reverse_kind` | Only a rating can be reverse-keyed. | Apgriezts var būt tikai vērtējums. | Обратным может быть только вопрос с оценкой. |
| `qcheck.reverse_scale` | Say to which scale the reverse-keyed item belongs. | Norādiet, kurai skalai apgrieztais jautājums pieder. | Укажите, к какой шкале относится обратный пункт. |
| `qcheck.labels_extra` | This answer type has no codes with labels. | Šim atbildes veidam nav kodu ar etiķetēm. | У этого типа ответа нет кодов с подписями. |
| `qcheck.codes_count` | A scale of your own has {least} to {most} codes; here there are {count}. | Savai skalai ir no {least} līdz {most} kodiem; šeit to ir {count}. | У своей шкалы от {least} до {most} кодов; здесь их {count}. |
| `qcheck.code` | The code “{code}” must be a whole number from −100 to 100. | Kodam “{code}” jābūt veselam skaitlim no −100 līdz 100. | Код «{code}» должен быть целым числом от −100 до 100. |
| `qcheck.labels_missing` | Give each of the {count} answers a label, or none of them. | Dodiet etiķeti katrai no {count} atbildēm vai nevienai. | Дайте подпись каждому из {count} ответов или ни одному. |
| `qcheck.label` | The answer {code} needs a label of 1 to {most} characters. | Atbildei {code} vajag etiķeti ar 1–{most} rakstzīmēm. | Ответу {code} нужна подпись от 1 до {most} знаков. |
| `qcheck.labels_same` | Two answers have the label “{label}”. | Divām atbildēm ir etiķete “{label}”. | У двух ответов подпись «{label}». |
| `qcheck.missing_options` | “I do not know” and “I prefer not to answer” need labels that differ, up to 100 characters. | “Nezinu” un “Nevēlos atbildēt” vajag dažādas etiķetes, ne garākas par 100 rakstzīmēm. | Для «Не знаю» и «Не хочу отвечать» нужны разные подписи, не длиннее 100 знаков. |
| `qcheck.missing_key` | Rename the question “{key}”: the program needs this name itself. | Pārdēvējiet jautājumu “{key}”: šis nosaukums vajadzīgs programmai. | Переименуйте вопрос «{key}»: это имя нужно самой программе. |
| `qcheck.anchor_long` | The label of the lowest or the highest answer is longer than {most} characters. | Zemākās vai augstākās atbildes etiķete ir garāka par {most} rakstzīmēm. | Подпись самого низкого или самого высокого ответа длиннее {most} знаков. |
| `qcheck.rule` | The rule cannot be read. Set it again. | Nosacījumu nevar nolasīt. Iestatiet to vēlreiz. | Условие не читается. Задайте его заново. |
| `qcheck.rule_parent` | The rule is about “{question}”, which is not among the questions before this one. | Nosacījums ir par “{question}”, kura nav starp jautājumiem pirms šī. | Условие — о «{question}», которого нет среди вопросов перед этим. |
| `qcheck.rule_kind` | A rule needs a question with a choice or a number; “{question}” has none. | Nosacījumam vajag jautājumu ar izvēli vai skaitli; “{question}” tāds nav. | Условию нужен вопрос с выбором или числом; «{question}» не такой. |
| `qcheck.rule_operator` | For a choice only = and ≠ are possible. | Izvēlei iespējams tikai = un ≠. | Для выбора возможны только = и ≠. |
| `qcheck.rule_value` | The rule needs an answer that the question has (now: “{value}”). | Nosacījumam vajag atbildi, kāda jautājumam ir (tagad: “{value}”). | Условию нужен ответ, который есть у вопроса (сейчас: «{value}»). |
| `q.reversed` | Reverse-keyed | Apgrieztais | Обратный пункт |

## A questionnaire as a file (D46)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `qfile.open` | Open a questionnaire file… | Atvērt anketas failu… | Открыть файл анкеты… |
| `qfile.save` | Save as a questionnaire file… | Saglabāt kā anketas failu… | Сохранить как файл анкеты… |
| `qfile.save_body` | The file holds the questions, their codes and rules, sections, scoring marks and what is known of the source. It holds no responses, no data, no names of files or people. | Failā ir jautājumi, to kodi un nosacījumi, sadaļas, punktu skaitīšanas atzīmes un zināmais par avotu. Tajā nav ne atbilžu, ne datu, ne failu vai personu vārdu. | В файле вопросы, их коды и условия, разделы, отметки подсчёта и сведения об источнике. В нём нет ни ответов, ни данных, ни имён файлов и людей. |
| `qfile.rights_warning` | The wording of many instruments is protected. Being allowed to use one does not mean being allowed to pass it on. The program cannot check this. | Daudzu instrumentu formulējumi ir aizsargāti. Atļauja instrumentu lietot nav atļauja to nodot tālāk. Programma to nevar pārbaudīt. | Формулировки многих методик защищены. Право пользоваться методикой не означает права передавать её. Программа это проверить не может. |
| `qfile.rights` | May it be passed on? | Vai to drīkst nodot tālāk? | Можно ли её передавать? |
| `qfile.rights.own` | I wrote these questions myself | Šos jautājumus rakstīju es | Эти вопросы написаны мной |
| `qfile.rights.permission` | I have permission or a licence to pass them on | Man ir atļauja vai licence tos nodot tālāk | Есть разрешение или лицензия на передачу |
| `qfile.rights.personal` | Only for my own other computer; not to be passed on | Tikai manam otram datoram; tālāk nenodot | Только для моего другого компьютера, без передачи |
| `qfile.rights_note` | Whose permission, or which licence | Kā atļauja vai kāda licence | Чьё разрешение или какая лицензия |
| `qfile.language` | Language of the questions | Jautājumu valoda | Язык вопросов |
| `qfile.language.none` | Not stated | Nav norādīta | Не указан |
| `qfile.saved` | Saved the questionnaire to {path} | Anketa saglabāta: {path} | Анкета сохранена: {path} |
| `qfile.read_title` | Open this questionnaire as a draft? | Atvērt šo anketu kā melnrakstu? | Открыть эту анкету как черновик? |
| `qfile.read_open` | Open as a draft | Atvērt kā melnrakstu | Открыть как черновик |
| `qfile.read_then` | It opens as a draft beside your others. Published questionnaires and responses on this computer do not change. Before you publish it, you confirm the wording and codes, the scoring and the right to use it yourself. | Tā atveras kā melnraksts blakus pārējiem. Šajā datorā publicētās anketas un atbildes nemainās. Pirms publicēšanas jūs pats apstiprināt formulējumus un kodus, punktu skaitīšanu un tiesības to lietot. | Она откроется как черновик рядом с другими. Опубликованные анкеты и ответы на этом компьютере не изменятся. Перед публикацией вы сами подтвердите формулировки и коды, подсчёт и право на использование. |
| `qfile.what.published` | Version {version}, published {date} | {version}. versija, publicēta {date} | Версия {version}, опубликована {date} |
| `qfile.what.draft` | A draft, not published | Melnraksts, nav publicēts | Черновик, не опубликован |
| `qfile.what.parts` | {questions} · rules: {rules} · pages: {pages} · sections: {sections} · scales: {scales} · reverse-scored items: {reverse} | {questions} · nosacījumi: {rules} · lapas: {pages} · sadaļas: {sections} · skalas: {scales} · apgriezti vērtējamie: {reverse} | {questions} · условия: {rules} · страницы: {pages} · разделы: {sections} · шкалы: {scales} · обратные пункты: {reverse} |
| `qfile.what.source` | Source, as the sender states it: {name} | Avots, kā norāda sūtītājs: {name} | Источник, со слов отправителя: {name} |
| `qfile.what.made` | Saved with {program} | Saglabāts ar {program} | Сохранено в {program} |
| `qfile.intact.yes` | The content is as it was saved. | Saturs ir tāds, kāds tika saglabāts. | Содержимое такое же, как при сохранении. |
| `qfile.intact.no` | The file was changed after it was saved, or damaged. Compare every question with its source. | Fails pēc saglabāšanas ir mainīts vai bojāts. Salīdziniet katru jautājumu ar avotu. | Файл изменён после сохранения или повреждён. Сравните каждый вопрос с источником. |
| `qfile.intact.unknown` | The file does not say whether its content was changed. | Failā nav norādīts, vai saturs ir mainīts. | В файле не указано, менялось ли содержимое. |
| `qfile.rights_said` | The sender states: {statement} | Sūtītājs norāda: {statement} | Отправитель указывает: {statement} |
| `qfile.rights_unsaid` | The file does not say whether it may be passed on. | Failā nav norādīts, vai to drīkst nodot tālāk. | В файле не указано, можно ли её передавать. |
| `qfile.standing.same` | Version {version} on this computer has the same content. | Šī datora {version}. versijai ir tāds pats saturs. | Версия {version} на этом компьютере имеет то же содержимое. |
| `qfile.standing.other` | On this computer version {version} of this questionnaire has other content. It stays as it is; if you publish this draft, it becomes version {next}. | Šajā datorā šīs anketas {version}. versijai ir cits saturs. Tā paliek, kāda ir; ja publicēsiet šo melnrakstu, tas kļūs par {next}. versiju. | На этом компьютере у версии {version} этой анкеты другое содержимое. Она останется как есть; если опубликовать этот черновик, он станет версией {next}. |
| `qfile.standing.family` | Other versions of this questionnaire are on this computer: {versions}. They stay as they are; if you publish this draft, it becomes version {next}. | Šajā datorā ir citas šīs anketas versijas: {versions}. Tās paliek, kādas ir; ja publicēsiet šo melnrakstu, tas kļūs par {next}. versiju. | На этом компьютере есть другие версии этой анкеты: {versions}. Они останутся как есть; если опубликовать этот черновик, он станет версией {next}. |
| `qfile.left_title` | This version of the program does not keep: | Šī programmas versija nesaglabā: | Эта версия программы не сохранит: |
| `qfile.left.field` | the field “{name}” | lauku “{name}” | поле «{name}» |
| `qfile.left.field_of` | question {number}: the field “{name}” | {number}. jautājums: lauku “{name}” | вопрос {number}: поле «{name}» |
| `qfile.left.question` | question {number} of the file: its type “{name}” is not known here | faila {number}. jautājumu: tā veids “{name}” šeit nav zināms | вопрос {number} из файла: тип «{name}» здесь неизвестен |
| `qfile.left.rule` | question {number}: a part of its rule | {number}. jautājums: daļu no tā nosacījuma | вопрос {number}: часть его условия |
| `qfile.left_more` | and {count} more | un vēl {count} | и ещё {count} |
| `qfile.problems_title` | To correct before publishing: | Jāizlabo pirms publicēšanas: | Исправить перед публикацией: |
| `qfile.problem` | question {number}: {text} | {number}. jautājums: {text} | вопрос {number}: {text} |
| `qfile.opened` | Opened “{title}” as a draft. | “{title}” atvērta kā melnraksts. | Анкета «{title}» открыта как черновик. |
| `qfile.confirm_title` | This questionnaire came from a file. Confirm before publishing: | Šī anketa ir no faila. Pirms publicēšanas apstipriniet: | Эта анкета из файла. Перед публикацией подтвердите: |
| `qfile.confirm.version` | I compared the wording, the answers and their codes with the instrument | Es salīdzināju formulējumus, atbildes un to kodus ar instrumentu | Формулировки, ответы и их коды сверены с методикой |
| `qfile.confirm.scoring` | I checked which items belong to which scale and which are reverse-scored | Es pārbaudīju, kuri jautājumi pieder kurai skalai un kurus vērtē apgriezti | Проверено, какие пункты относятся к какой шкале и какие обратные |
| `qfile.confirm.rights` | I may use this questionnaire in my study | Es drīkstu lietot šo anketu savā pētījumā | Мне можно использовать эту анкету в своём исследовании |
| `qfile.error` | This file was not opened: {reason} | Fails netika atvērts: {reason} | Файл не открыт: {reason} |
| `qfile.error.size` | it is larger than {most} MB. | tas ir lielāks par {most} MB. | он больше {most} МБ. |
| `qfile.error.json` | it is not readable as text of this format ({detail}). | to nevar nolasīt kā šāda formāta tekstu ({detail}). | его нельзя прочитать как текст этого формата ({detail}). |
| `qfile.error.twice` | the name “{name}” stands in it twice, so its meaning is not clear. | nosaukums “{name}” tajā ir divreiz, tāpēc nozīme nav skaidra. | имя «{name}» стоит в нём дважды, поэтому смысл неясен. |
| `qfile.error.other` | it is not a questionnaire file of SAYVIQ. | tas nav SAYVIQ anketas fails. | это не файл анкеты SAYVIQ. |
| `qfile.error.version_unknown` | its format version ({version}) is not a version. | tā formāta versija ({version}) nav versija. | версия его формата ({version}) не является версией. |
| `qfile.error.version_newer` | it was saved in format {version} by a newer program ({program}); this one reads format {known}. Update the program, or ask for the file in the older format. | to {version}. formātā saglabājusi jaunāka programma ({program}); šī lasa {known}. formātu. Atjauniniet programmu vai lūdziet failu vecākajā formātā. | он сохранён в формате {version} более новой программой ({program}); эта читает формат {known}. Обновите программу или попросите файл в старом формате. |
| `qfile.error.shape` | a part of it has another form than the format says ({part}). | kādai tā daļai ir cita forma, nekā paredz formāts ({part}). | часть его имеет не ту форму, что задана форматом ({part}). |
| `qfile.error.empty` | it has no questions. | tajā nav jautājumu. | в нём нет вопросов. |
| `qfile.error.many` | it has {count} questions; at most {most} are read. | tajā ir {count} jautājumi; tiek lasīti ne vairāk kā {most}. | в нём вопросов: {count}; читается не больше {most}. |
| `qfile.error.nothing_known` | none of its questions has a type that this version knows. | nevienam jautājumam nav šai versijai zināma veida. | ни у одного вопроса нет типа, известного этой версии. |
| `qcheck.confirm` | Confirm what is asked about the file it came from. | Apstipriniet to, kas prasīts par failu, no kura tā nāk. | Подтвердите то, что спрашивается о файле, из которого она взята. |

## The import page in the language of the interface (D49)

What the importer writes at the questions, the scales and the forms of a document, and why it refuses something, stands in `import_wording.py`: 162 sentences and what it adds to four kinds of titles, each beside its English original. **No native speaker has read them.** As a workbook with a column for corrections:

```
python tools/locale_audit.py --texts texts.xlsx import_wording
```

What to look at first: the words for *shared scale* (kopīga skala, общая шкала), *label* (etiķete, подпись), *reverse-keyed item* (apgriezti vērtējams jautājums, обратный пункт), *legend* (leģenda, легенда), and the sentences that say what is **not** applied.

The page's own new texts:

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `imp.evidence.item_block` | answers printed after every item | atbildes, kas iespiestas pēc katra jautājuma | ответы, напечатанные после каждого пункта |
| `imp.scale_note.confirmed` | Shared scale: {labels}. You confirmed it in step 2. | Kopīgā skala: {labels}. Jūs to apstiprinājāt 2. solī. | Общая шкала: {labels}. Вы подтвердили её на шаге 2. |
| `imp.check_rights_by` | By a licence, with the authors’ permission, or because it is in the public domain. | Ar licenci, ar autoru atļauju vai tāpēc, ka tas ir publiski pieejams. | По лицензии, с разрешения авторов или потому, что она в общественном достоянии. |
| `imp.more_notes` | More notes about this form ({count}) | Citas piezīmes par šo formu ({count}) | Ещё примечания к этой форме ({count}) |
| `imp.unread.gone` | the file is no longer there. | faila tur vairs nav. | файла там больше нет. |
| `imp.unread.locked` | another program has the file open, or you may not read it. | failu atvērusi cita programma, vai arī jums nav atļauts to lasīt. | файл открыт в другой программе, или у вас нет права его читать. |
| `imp.unread.failed` | the file could not be opened ({detail}). | failu neizdevās atvērt ({detail}). | файл не удалось открыть ({detail}). |
| `imp.unread.damaged` | the file may be damaged ({detail}). | fails var būt bojāts ({detail}). | файл может быть повреждён ({detail}). |

## An item that the import missed (D50)

The new sentences about it that the importer writes are in `import_wording.py`, with those of D49.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `imp.gap` | Item {number} is missing | Trūkst jautājuma {number} | Нет пункта {number} |
| `imp.gap.found` | The source has there: “{text}” | Avotā šajā vietā ir: “{text}” | В источнике на этом месте: «{text}» |
| `imp.gap.unknown` | Its number could not be read, or the source leaves it out. | Tā numuru neizdevās nolasīt, vai arī avotā tā nav. | Его номер не удалось прочитать, или его нет и в источнике. |
| `imp.status.missing` | missing: {count} | trūkst: {count} | не хватает: {count} |
| `imp.gap.add_number` | Add item {number}… | Pievienot jautājumu {number}… | Добавить пункт {number}… |
| `imp.add` | Add an item… | Pievienot jautājumu… | Добавить пункт… |
| `imp.add.title` | Add item {number} | Pievienot jautājumu {number} | Добавить пункт {number} |
| `imp.add.title_any` | Add an item | Pievienot jautājumu | Добавить пункт |
| `imp.add.number` | Number in the source | Numurs avotā | Номер в источнике |
| `imp.add.wording` | Wording, as the source has it | Formulējums, kā avotā | Формулировка, как в источнике |
| `imp.add.from_source` | This text stands there in the source. Compare it, and correct it if needed. | Šis teksts avotā ir šajā vietā. Salīdziniet to un, ja vajag, izlabojiet. | Этот текст стоит в источнике на этом месте. Сверьте его и, если нужно, исправьте. |
| `imp.add.by_hand` | Find the item in the source, and write it as it stands there. | Atrodiet jautājumu avotā un ierakstiet to, kā tur ir. | Найдите пункт в источнике и впишите его так, как там. |
| `imp.add.answers` | Answers, as at the items beside it: {answers} | Atbildes, kā blakus jautājumiem: {answers} | Ответы, как у соседних пунктов: {answers} |
| `imp.add.no_answers` | The items beside it are answered in different ways. Set the answers of this one in the draft. | Blakus jautājumiem ir dažādas atbildes. Šī jautājuma atbildes iestatiet melnrakstā. | У соседних пунктов ответы разные. Ответы этого пункта задайте в черновике. |
| `imp.add.do` | Add the item | Pievienot jautājumu | Добавить пункт |
| `imp.add.done` | Item {number} is added. Compare it with the source. | Jautājums {number} pievienots. Salīdziniet to ar avotu. | Пункт {number} добавлен. Сверьте его с источником. |
| `imp.add.remove` | Take this item out | Izņemt šo jautājumu | Убрать этот пункт |
| `imp.add.removed` | Item {number} is taken out. | Jautājums {number} izņemts. | Пункт {number} убран. |

## Lines in no form, and a line that is no item (D51)

The new sentences about it that the importer writes are in `import_wording.py`, with those of D49.

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `imp.asides` | Lines in no form ({count}) | Rindas ārpus formām ({count}) | Строки, не вошедшие в формы ({count}) |
| `impnote.asides` | {count} line(s) that look like items are in no form ({pages}): steps of an instruction, for example, or rows of a table without numbers. Check that no item is among them. | Rindas, kas līdzinās jautājumiem, bet nav nevienā formā ({pages}): {count}. Tie var būt norādījumi vai tabulas rindas bez numuriem. Pārbaudiet, vai starp tām nav kāda jautājuma. | Строки, похожие на пункты, но не вошедшие ни в одну форму ({pages}): {count}. Это могут быть шаги инструкции или строки таблицы без номеров. Проверьте, нет ли среди них пункта. |
| `imp.drop` | Not an item | Tas nav jautājums | Это не пункт |
| `imp.drop.tip` | Leave this line out of the questionnaire. It stays in the list, and you can put it back. | Neiekļaut šo rindu anketā. Tā paliek sarakstā, un to var atjaunot. | Не брать эту строку в анкету. Она останется в списке, её можно вернуть. |
| `imp.drop.done` | Line {number} is left out of the questionnaire. You can put it back in the list. | Rinda {number} nav iekļauta anketā. Sarakstā to var atjaunot. | Строка {number} не войдёт в анкету. Её можно вернуть в списке. |
| `imp.drop.row` | Not an item: {text} | Nav jautājums: {text} | Не пункт: {text} |
| `imp.drop.undo` | Put back | Atjaunot | Вернуть |
| `imp.drop.undone` | Item {number} is in the questionnaire again. | Jautājums {number} atkal ir anketā. | Пункт {number} снова в анкете. |
| `imp.asides.add` | Add as an item… | Pievienot kā jautājumu… | Добавить как пункт… |

## The parts of a document as one questionnaire (D52)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `imp.forms_hint` | Separate forms in this document: {count}. Take them together as one questionnaire, or choose one to review. | Atsevišķas formas šajā dokumentā: {count}. Ņemiet tās kopā kā vienu anketu vai izvēlieties vienu pārbaudei. | Отдельных форм в документе: {count}. Возьмите их вместе как одну анкету или выберите одну для проверки. |
| `imp.status.forms` | {count} forms, choose | formas: {count}, izvēlieties | форм: {count}, выберите |
| `imp.state.choose` | Below, take all parts together or choose one form; nothing is chosen for you. | Zemāk ņemiet visas daļas kopā vai izvēlieties vienu formu; nekas netiek izvēlēts jūsu vietā. | Ниже возьмите все части вместе или выберите одну форму; программа не выбирает за вас. |
| `imp.choose_form_first` | Choose first what to review (step 1). | Vispirms izvēlieties, ko pārbaudīt (1. solis). | Сначала выберите, что проверять (шаг 1). |
| `impblock.choose_form` | Choose what to review: one form or all parts together (step 1). | Izvēlieties, ko pārbaudīt: vienu formu vai visas daļas kopā (1. solis). | Выберите, что проверять: одну форму или все части вместе (шаг 1). |
| `imp.counts_forms` | {forms} forms · {total} candidate items · choose what to review | formas: {forms} · kandidātjautājumi: {total} · izvēlieties, ko pārbaudīt | форм: {forms} · пунктов-кандидатов: {total} · выберите, что проверять |
| `imp.parts.all` | Take all parts as one questionnaire | Ņemt visas daļas vienā anketā | Взять все части в одну анкету |
| `imp.parts.versions` | Two of the forms have mostly the same statements, as two versions of one instrument do. A study usually takes one of them. | Divās formās apgalvojumi lielākoties sakrīt, kā viena instrumenta divās versijās. Pētījumā parasti ņem vienu no tām. | В двух формах утверждения в основном совпадают, как в двух редакциях одной методики. В исследование обычно берут одну из них. |
| `imp.parts.taken` | Taken into one questionnaire: {count} parts, {total} questions. | Vienā anketā: daļas {count}, jautājumi {total}. | В одной анкете: частей {count}, вопросов {total}. |
| `imp.parts.title` | Parts of the questionnaire | Anketas daļas | Части анкеты |
| `imp.parts.pages` | Each part becomes a page with its heading. The names of its variables have the number of the page, such as import_p2_q001. | Katra daļa kļūst par lapu ar savu virsrakstu. Tās mainīgo nosaukumos ir lapas numurs, piemēram, import_p2_q001. | Каждая часть станет страницей со своим заголовком. В именах её переменных будет номер страницы, например import_p2_q001. |
| `imp.status.parts` | {count} parts | daļas: {count} | частей: {count} |
| `imp.part.in` | In the questionnaire | Anketā | В анкете |
| `imp.part.add` | Add to the questionnaire | Pievienot anketai | Добавить в анкету |
| `imp.part.out` | Leave out | Neņemt | Не брать |
| `imp.part.continue` | Review this part | Pārbaudīt šo daļu | Проверить эту часть |
| `imp.part.open` | Open | Atvērt | Открыть |
| `imp.part.no_scale` | no shared scale | nav kopīgas skalas | общей шкалы нет |
| `imp.part.scale_open` | scale not confirmed | skala nav apstiprināta | шкала не подтверждена |
| `imp.part.scale_done` | scale confirmed | skala apstiprināta | шкала подтверждена |
| `impblock.too_many` | Together the parts have {count} questions, and a questionnaire can have {most}. Leave a part out (step 1). | Jautājumi visās daļās kopā: {count}, bet anketā var būt ne vairāk kā {most}. Kādu daļu neņemiet (1. solis). | Вопросов во всех частях вместе: {count}, а в анкете может быть не больше {most}. Не берите какую-нибудь часть (шаг 1). |
| `impblock.too_many_parts` | Parts taken: {count}. A questionnaire can have {most} pages, one for each part. Leave some out (step 1). | Paņemtas daļas: {count}. Anketā var būt ne vairāk kā {most} lapas, katrai daļai viena. Dažas neņemiet (1. solis). | Взято частей: {count}. В анкете может быть не больше {most} страниц, по одной на часть. Уберите лишние (шаг 1). |

## Every item accounted for (D53)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `imp.add.place` | Place in the list | Vieta sarakstā | Место в списке |
| `imp.add.place_hint` | 1 to {count}. The source prints no numbers: the items from this place on move down by one. | No 1 līdz {count}. Avotā numuru nav: jautājumi no šīs vietas pārvietojas par vienu uz leju. | От 1 до {count}. В источнике нет номеров: пункты с этого места сдвинутся на один вниз. |
| `imp.status.compared` | compared: {done} of {total} | salīdzināti: {done} no {total} | сверено: {done} из {total} |
| `imp.notes_done` | No item has an open note any more. Not compared with the source yet: {count}. | Nevienam jautājumam vairs nav neizskatītas piezīmes. Vēl nav salīdzināti ar avotu: {count}. | Пунктов с непросмотренными примечаниями больше нет. Ещё не сверено с источником: {count}. |
| `imp.all_compared` | Every item is compared with the source. | Visi jautājumi ir salīdzināti ar avotu. | Все пункты сверены с источником. |
| `imp.no_notes` | No item has an open note of the program. Compare the others with the source as well. | Nevienam jautājumam nav neizskatītas programmas piezīmes. Arī pārējos salīdziniet ar avotu. | Пунктов с непросмотренными примечаниями программы нет. Остальные тоже сверьте с источником. |
| `imp.ready` | You have given all the confirmations that are needed. Create the editable draft. | Visi vajadzīgie apstiprinājumi ir doti. Izveidojiet rediģējamu melnrakstu. | Все нужные подтверждения даны. Создайте редактируемый черновик. |
| `imp.form.evidence_word` | Documented in the {evidence} | Dokumentēts: {evidence} | Указано: {evidence} |
| `imp.sum.title` | What goes into the questionnaire | Kas nonāks anketā | Что войдёт в анкету |
| `imp.sum.read` | read by the program as items | programma nolasīja kā jautājumus | программа прочитала как пункты |
| `imp.sum.left_out` | left out by you, because they are no items | jūs neiekļāvāt, jo tie nav jautājumi | Вы убрали, потому что это не пункты |
| `imp.sum.added` | added by you | jūs pievienojāt | Вы добавили |
| `imp.sum.taken` | go into the questionnaire | nonāks anketā | войдёт в анкету |
| `imp.sum.compared` | compared by you with the source, one by one | jūs salīdzinājāt ar avotu pa vienam | Вы сверили с источником по одному |
| `imp.sum.not_compared` | not compared one by one yet | vēl nav salīdzināti pa vienam | ещё не сверены по одному |
| `imp.sum.to_check` | of these, with a note of the program | no tiem ar programmas piezīmi | из них с примечанием программы |
| `imp.sum.missing` | numbers are missing in the sequence | numuru trūkst secībā | номеров не хватает по порядку |
| `imp.sum.absent` | numbers are not in the source either, as you confirmed | numuru nav arī avotā, kā apstiprinājāt | номеров нет и в источнике, как Вы подтвердили |
| `imp.sum.unnumbered` | lines like questions without a number, not taken | rindas, kas līdzīgas jautājumiem bez numura, nav paņemtas | строк, похожих на вопросы без номера, не взято |
| `imp.sum.hint` | The notes of the program are hints. An item without a note can be wrong too: only you can compare it with the document. | Programmas piezīmes ir tikai norādes. Kļūda var būt arī jautājumā bez piezīmes: ar dokumentu to varat salīdzināt tikai jūs. | Примечания программы – только подсказки. Ошибка может быть и в пункте без примечания: сверить его с документом можете только Вы. |
| `imp.ends.hint` | An item that is missing at the beginning or at the end leaves no gap in the numbers. Compare the first and the last one with the document: | Ja jautājuma trūkst sākumā vai beigās, numuros nav pārrāvuma. Pirmo un pēdējo jautājumu salīdziniet ar dokumentu: | Если пункт пропущен в начале или в конце, пропуска в номерах не видно. Сверьте с документом первый и последний пункт: |
| `imp.ends.first` | First | Pirmais | Первый |
| `imp.ends.last` | Last | Pēdējais | Последний |
| `imp.word_part` | Part {page} of {count} | {page}. daļa no {count} | Часть {page} из {count} |
| `imp.word_ref` | part {part} | {part}. daļa | часть {part} |
| `imp.word_short` | Word text | Word teksts | Текст Word |
| `imp.word_tip` | The text of the Word document with its list numbers. Its pages look different. | Word dokumenta teksts ar sarakstu numuriem. Dokumenta lappuses izskatās citādi. | Текст документа Word с номерами списков. Страницы документа выглядят иначе. |
| `q.origin.items` | Taken from the document: {taken} (read {read}, left out {left_out}, added {added}). Compared with it one by one: {compared}. | No dokumenta paņemti: {taken} (nolasīti {read}, izslēgti {left_out}, pievienoti {added}). Pa vienam ar to salīdzināti: {compared}. | Из документа взято: {taken} (прочитано {read}, убрано {left_out}, добавлено {added}). По одному с ним сверено: {compared}. |
| `q.origin.now` | The questionnaire has {count} questions now. | Tagad anketā jautājumu skaits: {count}. | Сейчас в анкете вопросов: {count}. |
| `imp.plain.found` | Lines that look like questions without a number, and are not in the questionnaire: {count}. | Rindas, kas izskatās pēc jautājumiem bez numura un nav anketā: {count}. | Строк, похожих на вопросы без номера, которых нет в анкете: {count}. |
| `imp.plain.row` | Not in the questionnaire. Is this a question without a number? | Nav anketā. Vai tas ir jautājums bez numura? | Нет в анкете. Это вопрос без номера? |
| `imp.plain.take` | Take it | Ņemt | Взять |
| `imp.plain.take_all` | Take all ({count}) | Ņemt visas ({count}) | Взять все ({count}) |
| `imp.plain.look` | Show in the list | Parādīt sarakstā | Показать в списке |
| `imp.plain.taken` | Taken into the list: {count}. Compare each one with the source. | Paņemti sarakstā: {count}. Salīdziniet katru ar avotu. | Взято в список: {count}. Сверьте каждый с источником. |
| `pane.edge` | Drag to change the width. Double-click for the usual width. | Velciet, lai mainītu platumu. Dubultklikšķis atjauno parasto platumu. | Потяните, чтобы изменить ширину. Двойной щелчок вернёт обычную. |
| `q.outline_wider` | Wider list of questions | Platāks jautājumu saraksts | Шире список вопросов |
| `q.outline_narrower` | Narrower list of questions | Šaurāks jautājumu saraksts | Уже список вопросов |
| `imp.steps.source` | Source | Avots | Источник |
| `imp.steps.scale` | Scale | Skala | Шкала |
| `imp.steps.no_scale` | none | nav | нет |
| `imp.steps.items` | Items | Jautājumi | Пункты |
| `imp.steps.confirm` | Confirmation | Apstiprinājums | Подтверждение |
| `q.several` | Choose several questions | Atlasīt vairākus jautājumus | Выбрать несколько вопросов |
| `q.several.done` | Done | Gatavs | Готово |
| `q.several.all` | All shown | Visi redzamie | Все показанные |
| `q.several.actions` | Chosen: {count} | Atlasīti: {count} | Выбрано: {count} |
| `q.several.title` | Chosen: {count} of {total} | Atlasīti: {count} no {total} | Выбрано: {count} из {total} |
| `q.several.hint` | Click questions in the list. The search field narrows the list, also by the name of a section; “All shown” then takes what is left. | Klikšķiniet uz jautājumiem sarakstā. Meklēšana sašaurina sarakstu, arī pēc sadaļas nosaukuma; “Visi redzamie” tad atlasa atlikušos. | Щёлкайте вопросы в списке. Поиск сужает список, в том числе по названию раздела; «Все показанные» тогда выберет оставшиеся. |
| `q.several.scale` | Answer scale | Atbilžu skala | Шкала ответов |
| `q.several.apply` | Use for the chosen | Lietot atlasītajiem | Для выбранных |
| `q.several.scale_note` | Replaces the codes and labels. Chosen questions with an answer scale: {count}. | Aizstāj kodus un etiķetes. Atlasītie jautājumi ar atbilžu skalu: {count}. | Заменит коды и подписи. Выбранных вопросов со шкалой ответов: {count}. |
| `q.several.others` | Other kinds stay as they are: {count}. | Citu veidu jautājumi paliek, kā ir: {count}. | Вопросы других типов останутся как есть: {count}. |
| `q.several.reverse` | Scoring | Punktu skaitīšana | Подсчёт баллов |
| `q.several.reverse_on` | Reverse-keyed | Apgrieztie | Обратные |
| `q.several.reverse_off` | Not reverse-keyed | Nav apgrieztie | Не обратные |
| `q.several.reverse_now` | Reverse-keyed among them now: {numbers}. | Tagad starp tiem apgrieztie: {numbers}. | Сейчас среди них обратные: {numbers}. |
| `q.several.reverse_none` | None of them is reverse-keyed now. | Tagad neviens no tiem nav apgriezts. | Сейчас среди них нет обратных. |
| `q.several.set` | Set | Iestatīt | Задать |
| `q.several.page` | Page | Lapa | Страница |
| `q.several.page_which` | Move to | Pārvietot uz | Перенести на |
| `q.several.page_new` | A new page at the end | Jauna lapa beigās | Новая страница в конце |
| `q.several.move` | Move | Pārvietot | Перенести |
| `q.several.copy` | Duplicate the chosen | Dublēt atlasītos | Дублировать выбранные |
| `q.several.delete` | Delete the chosen | Dzēst atlasītos | Удалить выбранные |
| `q.several.scales` | Scales of this questionnaire | Šīs anketas skalas | Шкалы этой анкеты |
| `q.several.scale_line` | {name}: questions {items} · reverse-keyed: {reverse} | {name}: jautājumi {items} · apgrieztie: {reverse} | {name}: вопросы {items} · обратные: {reverse} |
| `q.did.scale` | The answer scale was replaced: {questions}. | Atbilžu skala aizstāta: {questions}. | Шкала ответов заменена: {questions}. |
| `q.did.scale_name` | The scale they belong to was set: {questions}. | Iestatīta skala, kurai tie pieder: {questions}. | Принадлежность к шкале задана: {questions}. |
| `q.did.reverse` | Marked as reverse-keyed: {questions}. | Atzīmēti kā apgrieztie: {questions}. | Отмечены как обратные: {questions}. |
| `q.did.straight` | No longer reverse-keyed: {questions}. | Vairs nav apgrieztie: {questions}. | Больше не обратные: {questions}. |
| `q.did.page` | Moved: {questions}. | Pārvietoti: {questions}. | Перенесены: {questions}. |
| `q.did.copy` | Duplicated: {questions}. The copies are chosen now. | Dublēti: {questions}. Tagad atlasītas kopijas. | Скопированы: {questions}. Теперь выбраны копии. |
| `q.did.delete` | Deleted: {questions}. | Dzēsti: {questions}. | Удалены: {questions}. |
| `q.did.nothing` | Nothing to change: the chosen questions are like that already. | Nav ko mainīt: atlasītie jautājumi jau ir tādi. | Менять нечего: выбранные вопросы уже такие. |
| `imp.scoring.title` | What the document says about scoring | Ko dokuments saka par punktu skaitīšanu | Что в документе сказано о подсчёте баллов |
| `imp.scoring.hint` | Nothing of it is applied by itself. Numbers of reverse-keyed items that the program understood stand in the field below, for you to confirm. | Nekas no tā netiek piemērots automātiski. Apgriezti vērtējamo jautājumu numuri, kurus programma saprata, ir laukā zemāk; apstiprināt tos varat tikai jūs. | Само собой ничего из этого не применяется. Номера обратных пунктов, которые программа поняла, стоят в поле ниже; подтвердить их можете только Вы. |
| `imp.scoring.more` | {count} more lines | Vēl rindas: {count} | Ещё строк: {count} |
