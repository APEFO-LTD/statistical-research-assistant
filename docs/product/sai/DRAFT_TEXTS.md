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
| `q.responses.body` | Publishing fixes a questionnaire as a version on this computer. Responses are typed in here, or participants give them back as files. Nothing is online: this program has no online survey. | Publicēšana nostiprina anketu kā versiju šajā datorā. Atbildes ievada šeit, vai arī dalībnieki tās atdod kā failus. Nekas nav tiešsaistē: šai programmai nav tiešsaistes aptaujas. | Публикация закрепляет анкету как версию на этом компьютере. Ответы вносят здесь, или участники возвращают их файлами. В интернете ничего нет: онлайн-опроса в программе нет. |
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

## Requirements from the researcher’s own documents (D54)

| Key | English | Latviešu (draft) | Русский (draft) |
|---|---|---|---|
| `reports.layout.indent` | First line of a paragraph, mm | Pirmās rindas atkāpe, mm | Абзацный отступ, мм |
| `reports.layout.invalid_indent` | From 0 to 20 | No 0 līdz 20 | От 0 до 20 |
| `req.group.formatting` | Formatting | Noformējums | Оформление |
| `req.group.statistics` | Numbers and statistics | Skaitļi un statistika | Числа и статистика |
| `req.group.tables` | Tables and figures | Tabulas un attēli | Таблицы и рисунки |
| `req.group.structure` | Parts of the work | Darba daļas | Части работы |
| `req.group.integrity` | Ethics, sources and AI | Ētika, avoti un MI | Этика, источники и ИИ |
| `req.kind.font` | Typeface | Fonts | Шрифт |
| `req.kind.font_size` | Type size | Burtu lielums | Размер шрифта |
| `req.kind.line_spacing` | Line spacing | Rindstarpa | Межстрочный интервал |
| `req.kind.paragraph_spacing` | Space before or after a paragraph | Atstarpe pirms vai pēc rindkopas | Промежуток до или после абзаца |
| `req.kind.first_line` | First line of a paragraph | Rindkopas pirmās rindas atkāpe | Абзацный отступ |
| `req.kind.alignment` | Alignment | Izlīdzinājums | Выравнивание |
| `req.kind.page_size` | Paper size | Papīra formāts | Формат бумаги |
| `req.kind.orientation` | Position of the page | Lapas novietojums | Положение страницы |
| `req.kind.margin_left` | Left margin | Kreisā mala | Левое поле |
| `req.kind.margin_right` | Right margin | Labā mala | Правое поле |
| `req.kind.margin_top` | Top margin | Augšējā mala | Верхнее поле |
| `req.kind.margin_bottom` | Bottom margin | Apakšējā mala | Нижнее поле |
| `req.kind.page_number` | Page number | Lappuses numurs | Номер страницы |
| `req.kind.headings` | Headings | Virsraksti | Заголовки |
| `req.kind.decimals` | Decimals | Cipari aiz komata | Знаки после запятой |
| `req.kind.p_decimals` | Decimals of p | Cipari aiz komata p vērtībā | Знаки после запятой у p |
| `req.kind.decimal_mark` | Decimal mark | Decimālzīme | Десятичный знак |
| `req.kind.leading_zero` | Zero before the decimal mark | Nulle pirms decimālzīmes | Ноль перед десятичным знаком |
| `req.kind.p_notation` | How p is written | Kā raksta p vērtību | Как записывают p |
| `req.kind.descriptives` | Descriptive statistics | Aprakstošā statistika | Описательная статистика |
| `req.kind.effect_size` | Effect size | Efekta lielums | Размер эффекта |
| `req.kind.confidence_interval` | Confidence intervals | Ticamības intervāli | Доверительные интервалы |
| `req.kind.sample_size` | Description of the sample | Izlases apraksts | Описание выборки |
| `req.kind.minimum_sample` | Smallest sample | Mazākā pieļaujamā izlase | Наименьшая выборка |
| `req.kind.assumptions` | Checks of assumptions | Pieņēmumu pārbaudes | Проверка допущений |
| `req.kind.reliability` | Reliability of the instruments | Instrumentu ticamība | Надёжность инструментов |
| `req.kind.software` | Program used for the calculations | Aprēķiniem izmantotā programma | Программа для расчётов |
| `req.kind.table_title` | Title of a table | Tabulas virsraksts | Название таблицы |
| `req.kind.figure_title` | Title of a figure | Attēla nosaukums | Название рисунка |
| `req.kind.numbering` | Numbering | Numerācija | Нумерация |
| `req.kind.table_borders` | Lines in a table | Līnijas tabulā | Линии в таблице |
| `req.kind.figure_colours` | Colours of figures | Attēlu krāsas | Цвета рисунков |
| `req.kind.correlation_table` | Table of correlations | Korelāciju tabula | Таблица корреляций |
| `req.kind.table_split` | A table longer than a page | Tabula, kas garāka par lappusi | Таблица длиннее страницы |
| `req.kind.references_in_text` | Mention in the text | Norāde tekstā | Упоминание в тексте |
| `req.kind.parts` | What the work consists of | No kā darbs sastāv | Из чего состоит работа |
| `req.kind.length` | Length | Apjoms | Объём |
| `req.kind.abstract` | Abstract | Anotācija | Аннотация |
| `req.kind.questions` | Research questions and hypotheses | Pētījuma jautājumi un hipotēzes | Вопросы исследования и гипотезы |
| `req.kind.literature` | Literature review | Literatūras apskats | Обзор литературы |
| `req.kind.methodology` | Methods | Metodes | Методы |
| `req.kind.participants` | Participants | Pētījuma dalībnieki | Участники |
| `req.kind.instruments` | Instruments | Instrumenti | Инструменты |
| `req.kind.results` | Results | Rezultāti | Результаты |
| `req.kind.discussion` | Discussion | Iztirzājums | Обсуждение |
| `req.kind.limitations` | Limitations | Ierobežojumi | Ограничения |
| `req.kind.conclusions` | Conclusions | Secinājumi | Выводы |
| `req.kind.appendices` | Appendices | Pielikumi | Приложения |
| `req.kind.citation_style` | Style of references | Atsauču stils | Стиль ссылок |
| `req.kind.minimum_sources` | Number of sources | Avotu skaits | Число источников |
| `req.kind.ai_use` | Use of AI | MI izmantošana | Использование ИИ |
| `req.kind.ethics_approval` | Ethics approval | Ētikas komisijas atļauja | Разрешение этической комиссии |
| `req.kind.informed_consent` | Informed consent | Informēta piekrišana | Информированное согласие |
| `req.kind.personal_data` | Personal data | Personas dati | Персональные данные |
| `req.kind.plagiarism` | Plagiarism | Plaģiāts | Плагиат |
| `req.kind.other_formatting` | Something else: formatting | Kas cits: noformējums | Другое: оформление |
| `req.kind.other_statistics` | Something else: numbers | Kas cits: skaitļi | Другое: числа |
| `req.kind.other_tables` | Something else: tables and figures | Kas cits: tabulas un attēli | Другое: таблицы и рисунки |
| `req.kind.other_structure` | Something else: parts of the work | Kas cits: darba daļas | Другое: части работы |
| `req.kind.other_integrity` | Something else: ethics and sources | Kas cits: ētika un avoti | Другое: этика и источники |
| `req.place.text` | text | teksts | текст |
| `req.place.headings` | headings | virsraksti | заголовки |
| `req.place.tables` | tables | tabulas | таблицы |
| `req.place.figures` | figures | attēli | рисунки |
| `req.place.captions` | captions | attēlu un tabulu nosaukumi | подписи |
| `req.place.footnotes` | notes | piezīmes | примечания |
| `req.place.references` | reference list | literatūras saraksts | список литературы |
| `req.place.whole` | whole work | viss darbs | вся работа |
| `req.place.group` | each group | katra grupa | каждая группа |
| `req.place.correlation` | for correlations | korelācijām | для корреляций |
| `req.work.bachelor` | bachelor’s thesis | bakalaura darbs | бакалаврская работа |
| `req.work.master` | master’s thesis | maģistra darbs | магистерская работа |
| `req.work.doctoral` | doctoral thesis | promocijas darbs | докторская диссертация |
| `req.work.qualification` | qualification paper | kvalifikācijas darbs | квалификационная работа |
| `req.work.course` | course paper | studiju darbs | курсовая работа |
| `req.work.article` | journal article | raksts žurnālam | статья для журнала |
| `req.value.justify` | both edges | abas malas | по ширине |
| `req.value.left` | left edge | kreisā mala | по левому краю |
| `req.value.a4` | A4 | A4 | A4 |
| `req.value.a5` | A5 | A5 | A5 |
| `req.value.letter` | US Letter | ASV Letter | Letter (США) |
| `req.value.portrait` | upright | stateniski | вертикально |
| `req.value.landscape` | on its side | guleniski | горизонтально |
| `req.value.bottom_center` | bottom, in the middle | apakšā pa vidu | внизу посередине |
| `req.value.bottom_right` | bottom right | apakšā pa labi | внизу справа |
| `req.value.bottom_left` | bottom left | apakšā pa kreisi | внизу слева |
| `req.value.top_center` | top, in the middle | augšā pa vidu | вверху посередине |
| `req.value.top_right` | top right | augšā pa labi | вверху справа |
| `req.value.top_left` | top left | augšā pa kreisi | вверху слева |
| `req.value.comma` | comma | komats | запятая |
| `req.value.point` | point | punkts | точка |
| `req.value.yes` | written | raksta | пишут |
| `req.value.no` | left out | neraksta | не пишут |
| `req.value.exact` | the exact value | precīza vērtība | точное значение |
| `req.value.threshold` | only the level, p < .05 | tikai līmenis, p < 0,05 | только уровень, p < 0,05 |
| `req.value.above` | above | virs | сверху |
| `req.value.below` | below | zem | снизу |
| `req.value.continuous` | one count for the whole work | vienota visā darbā | сквозная |
| `req.value.by_chapter` | in each chapter from 1 | katrā nodaļā no 1 | в каждой главе с 1 |
| `req.value.horizontal` | horizontal only | tikai horizontālas | только горизонтальные |
| `req.value.all` | all | visas | все |
| `req.value.black_and_white` | black and white | melnbalti | чёрно-белые |
| `req.value.colour` | in colour | krāsaini | цветные |
| `req.value.each_once` | each coefficient once | katrs koeficients vienreiz | каждый коэффициент один раз |
| `req.value.full` | the whole matrix | pilna matrica | полная матрица |
| `req.value.whole` | stays on one page | paliek vienā lappusē | остаётся на одной странице |
| `req.value.may_continue` | goes on over the page | turpinās nākamajā lappusē | продолжается на следующей странице |
| `req.value.disclose` | say where it was used | jānorāda, kur tas izmantots | указать, где он применён |
| `req.value.forbidden` | not allowed | nav atļauta | запрещено |
| `req.value.allowed` | allowed | atļauta | разрешено |
| `req.part.title_page` | title page | titullapa | титульный лист |
| `req.part.abstract` | abstract | anotācija | аннотация |
| `req.part.contents` | contents | saturs | содержание |
| `req.part.introduction` | introduction | ievads | введение |
| `req.part.questions` | questions and hypotheses | jautājumi un hipotēzes | вопросы и гипотезы |
| `req.part.literature` | literature review | literatūras apskats | обзор литературы |
| `req.part.methodology` | methods | metodes | методы |
| `req.part.participants` | participants | dalībnieki | участники |
| `req.part.instruments` | instruments | instrumenti | инструменты |
| `req.part.results` | results | rezultāti | результаты |
| `req.part.discussion` | discussion | iztirzājums | обсуждение |
| `req.part.limitations` | limitations | ierobežojumi | ограничения |
| `req.part.conclusions` | conclusions | secinājumi | выводы |
| `req.part.references` | reference list | literatūras saraksts | список литературы |
| `req.part.appendices` | appendices | pielikumi | приложения |
| `req.unit.pt` | {n} pt | {n} pt | {n} пт |
| `req.unit.mm` | {n} mm | {n} mm | {n} мм |
| `req.unit.lines` | {n} | {n} | {n} |
| `req.unit.decimals` | {n} | {n} | {n} |
| `req.unit.people` | {n} people | {n} cilvēki | {n} чел. |
| `req.unit.pages` | {n} pages | {n} lpp. | {n} с. |
| `req.unit.sources` | {n} | {n} | {n} |
| `req.relation.is` | {value} | {value} | {value} |
| `req.relation.at_least` | at least {value} | vismaz {value} | не менее {value} |
| `req.relation.at_most` | at most {value} | ne vairāk kā {value} | не более {value} |
| `req.relation.not` | not {value} | ne {value} | не {value} |
| `req.or` | {first} or {second} | {first} vai {second} | {first} или {second} |
| `req.relation.name.is` | is | ir | равно |
| `req.relation.name.at_least` | at least | vismaz | не менее |
| `req.relation.name.at_most` | at most | ne vairāk kā | не более |
| `req.relation.name.between` | from … to … | no … līdz … | от … до … |
| `req.relation.name.one_of` | one of | viens no | одно из |
| `req.relation.name.not` | is not | nav | не |
| `req.strength.required` | Required | Obligāti | Обязательно |
| `req.strength.recommended` | Recommended | Ieteicams | Рекомендуется |
| `req.strength.optional` | Allowed | Atļauts | Допускается |
| `req.strength.example` | An example | Piemērs | Пример |
| `req.strength.conditional` | Under a condition | Ar nosacījumu | При условии |
| `req.strength.uncertain` | Not clear | Nav skaidrs | Неясно |
| `req.state.proposed` | Found by the program | Atrada programma | Найдено программой |
| `req.state.doubtful` | Look at it closely | Jāaplūko rūpīgi | Смотреть внимательно |
| `req.state.confirmed` | Confirmed by you | Jūs apstiprinājāt | Подтверждено вами |
| `req.state.rejected` | Rejected | Noraidīts | Отклонено |
| `req.state.deferred` | Put off | Atlikts | Отложено |
| `req.state.conflict` | Contradiction | Pretruna | Противоречие |
| `req.support.setting` | Report setting | Atskaites iestatījums | Настройка отчёта |
| `req.support.always` | Every report has it | Ir katrā atskaitē | Есть в каждом отчёте |
| `req.support.check` | Check it yourself | Pārbaudiet paši | Проверьте сами |
| `req.support.unsupported` | SAYVIQ cannot do it | SAYVIQ to nevar | SAYVIQ этого не умеет |
| `req.why.setting` | The report has a setting for this. Now it is: {now}. | Atskaitē tam ir iestatījums. Tagad tas ir: {now}. | Для этого в отчёте есть настройка. Сейчас: {now}. |
| `req.why.check` | It is no setting of a SAYVIQ report. It goes on your list of what to check. | Tas nav SAYVIQ atskaites iestatījums. Tas būs jūsu pārbaudāmo lietu sarakstā. | Это не настройка отчёта SAYVIQ. Правило попадёт в ваш список для проверки. |
| `req.why.table_size` | Tables have the type size of the text and a smaller one only where they would not fit. Check it in the Word file. | Tabulās ir teksta burtu lielums, mazāks tikai tad, ja tabula citādi neietilpst. Pārbaudiet to Word failā. | В таблицах размер шрифта такой же, как в тексте, и меньше, только если таблица не помещается. Проверьте это в файле Word. |
| `req.why.always` | Every report of SAYVIQ is like this already. Nothing needs to be set. | Katra SAYVIQ atskaite jau ir tāda. Nekas nav jāiestata. | Каждый отчёт SAYVIQ уже такой. Настраивать ничего не нужно. |
| `req.why.as_text` | Headings, captions and notes have the type of the text, and now it is this one. | Virsrakstiem, nosaukumiem un piezīmēm ir teksta noformējums, un tagad tas ir tieši tāds. | Заголовки, подписи и примечания оформлены как текст, и сейчас это так. |
| `req.why.as_text_only` | In a report headings, captions and notes have the type of the text: now {value}. Another one you can give them in Word. | Atskaitē virsrakstiem, nosaukumiem un piezīmēm ir teksta noformējums: tagad {value}. Citu varat iestatīt programmā Word. | В отчёте заголовки, подписи и примечания оформлены как текст: сейчас {value}. Другое оформление можно задать в Word. |
| `req.why.values` | A report can have {values} here. Anything else you can change in Word. | Atskaitē šeit var būt {values}. Citu vērtību varat iestatīt programmā Word. | В отчёте здесь может быть {values}. Другое значение можно задать в Word. |
| `req.why.range` | from {low} to {high} | no {low} līdz {high} | от {low} до {high} |
| `req.why.fixed` | In a report of SAYVIQ it is always: {value}. Something else you can change in Word. | SAYVIQ atskaitē vienmēr ir: {value}. Citu varat iestatīt programmā Word. | В отчёте SAYVIQ всегда: {value}. Другое можно задать в Word. |
| `req.why.zero_no` | With a decimal point the program follows APA: p and r have no zero before it. Choose the decimal comma to have the zero. | Ar decimālpunktu programma ievēro APA: p un r pirms tā nav nulles. Lai nulle būtu, izvēlieties decimālkomatu. | С десятичной точкой программа следует APA: перед ней у p и r нет нуля. Чтобы ноль был, выберите запятую. |
| `req.why.zero_yes` | With a decimal comma there is always a zero before it. | Ar decimālkomatu pirms tā vienmēr ir nulle. | С десятичной запятой перед ней всегда стоит ноль. |
| `req.doubt.plain` | The sentence says it without “must” or “should”: it may only describe something. | Teikumā nav ne “jābūt”, ne “ieteicams”: varbūt tas tikai kaut ko apraksta. | В предложении нет ни «должен», ни «рекомендуется»: возможно, это просто описание. |
| `req.doubt.ocr` | The words were read from a picture. Compare them with the page. | Vārdi nolasīti no attēla. Salīdziniet tos ar lappusi. | Слова прочитаны с изображения. Сравните их со страницей. |
| `req.doubt.negation` | There is a “not” in the sentence. Check that it was read the right way round. | Teikumā ir noliegums. Pārbaudiet, vai tas saprasts pareizi. | В предложении есть отрицание. Проверьте, правильно ли оно понято. |
| `req.doubt.several` | The sentence gives more than one value for this. | Teikumā šim ir vairāk nekā viena vērtība. | В предложении для этого названо больше одного значения. |
| `req.doubt.unit` | The number has no unit of its own; the one of the next number was taken. | Skaitlim nav savas mērvienības; ņemta nākamā skaitļa mērvienība. | У числа нет своей единицы; взята единица следующего числа. |
| `req.doubt.unusual` | The value is an unusual one for this. | Šādam noteikumam vērtība ir neparasta. | Для такого правила значение необычно. |
| `req.doubt.scope` | The sentence does not say what it is about. That was taken from the text around it. | Teikumā nav pateikts, uz ko tas attiecas. Tas secināts no apkārtējā teksta. | В предложении не сказано, к чему оно относится. Это взято из текста вокруг. |
| `req.level.institution` | University or institution | Universitāte vai iestāde | Университет или учреждение |
| `req.level.faculty` | Faculty | Fakultāte | Факультет |
| `req.level.programme` | Study programme | Studiju programma | Программа обучения |
| `req.level.supervisor` | Supervisor | Darba vadītājs | Научный руководитель |
| `req.level.journal` | Journal | Žurnāls | Журнал |
| `req.level.organisation` | Organisation | Organizācija | Организация |
| `req.level.own` | My own wishes | Manas vēlmes | Мои пожелания |
| `req.level.none` | Not said yet | Vēl nav norādīts | Пока не указано |
| `req.source.title` | Title | Nosaukums | Название |
| `req.source.level` | Whose requirements | Kā prasības | Чьи требования |
| `req.source.institution` | Institution or organisation | Iestāde vai organizācija | Учреждение или организация |
| `req.source.faculty` | Faculty | Fakultāte | Факультет |
| `req.source.programme` | Study programme | Studiju programma | Программа обучения |
| `req.source.used_for` | Degree, journal or other use | Grāds, žurnāls vai cits mērķis | Степень, журнал или другое назначение |
| `req.source.dated` | Version or date | Versija vai datums | Версия или дата |
| `req.source.language` | Language of the document | Dokumenta valoda | Язык документа |
| `req.source.url` | Web address | Tīmekļa adrese | Адрес в интернете |
| `req.source.url_wrong` | An address begins with https:// or http:// | Adrese sākas ar https:// vai http:// | Адрес начинается с https:// или http:// |
| `req.source.file` | File: {name}, {size}, added {date} | Fails: {name}, {size}, pievienots {date} | Файл: {name}, {size}, добавлен {date} |
| `req.source.fingerprint` | Fingerprint SHA-256: {sha} | SHA-256 nospiedums: {sha} | Отпечаток SHA-256: {sha} |
| `req.source.read_text` | Read from the text of the file. | Nolasīts no faila teksta. | Прочитано из текста файла. |
| `req.source.read_ocr` | Pages read from pictures by OCR on this computer: {pages}. Such words can have mistakes. | Lappuses, kas šajā datorā nolasītas no attēliem ar OCR: {pages}. Tajās var būt kļūdas. | Страницы, прочитанные с изображений (OCR) на этом компьютере: {pages}. В них могут быть ошибки. |
| `req.source.read_left` | Pages without text, not read: {pages}. | Lappuses bez teksta, nav nolasītas: {pages}. | Страницы без текста, не прочитаны: {pages}. |
| `req.source.read_programme` | From the list built into SAYVIQ, read on {date}. The words are our summary, not the document’s. | No SAYVIQ iebūvētā saraksta, lasīts {date}. Vārdi ir mūsu kopsavilkums, nevis dokumenta teksts. | Из встроенного списка SAYVIQ, прочитано {date}. Слова — наш пересказ, а не текст документа. |
| `req.source.read_file` | From a profile file. The document itself is not on this computer. | No profila faila. Paša dokumenta šajā datorā nav. | Из файла профиля. Самого документа на этом компьютере нет. |
| `req.source.manual` | Written by hand | Rakstīts ar roku | Записано вручную |
| `req.source.says` | The document says: “{text}” | Dokumentā rakstīts: “{text}” | В документе написано: «{text}» |
| `req.source.says_page` | The document says on page {page}: “{text}” | Dokumenta {page}. lappusē rakstīts: “{text}” | В документе на странице {page} написано: «{text}» |
| `req.source.use` | Take it | Izmantot | Взять |
| `req.source.replaced` | Replaced by a newer document | Aizstāts ar jaunāku dokumentu | Заменён более новым документом |
| `req.source.untitled` | Document without a title | Dokuments bez nosaukuma | Документ без названия |
| `req.source.own_list` | My own rules | Mani noteikumi | Мои правила |
| `req.page.title` | Requirements from your documents | Prasības no jūsu dokumentiem | Требования из ваших документов |
| `req.page.subtitle` | Add the guide of your university, programme or journal. SAYVIQ finds rules in it, you check them, and the ones you confirm can set up the report. | Pievienojiet savas universitātes, programmas vai žurnāla norādījumus. SAYVIQ atrod tajos noteikumus, jūs tos pārbaudāt, un apstiprinātie var iestatīt atskaiti. | Добавьте указания своего университета, программы или журнала. SAYVIQ находит в них правила, вы их проверяете, и подтверждённые могут настроить отчёт. |
| `req.page.limits` | Documents are read on this computer and are sent nowhere. The program does not find every rule: read the guide yourself too. A profile is no proof that a work meets the requirements. | Dokumentus nolasa šajā datorā, un tie nekur netiek sūtīti. Programma neatrod visus noteikumus: izlasiet norādījumus arī paši. Profils nav pierādījums, ka darbs atbilst prasībām. | Документы читаются на этом компьютере и никуда не отправляются. Программа находит не все правила: прочитайте указания и сами. Профиль не доказывает, что работа соответствует требованиям. |
| `req.new` | New profile | Jauns profils | Новый профиль |
| `req.open_file` | Open a profile file | Atvērt profila failu | Открыть файл профиля |
| `req.add_document` | Add a document | Pievienot dokumentu | Добавить документ |
| `req.empty.title` | No profile yet | Profila vēl nav | Профиля пока нет |
| `req.empty.body` | Choose the document with the requirements: PDF, Word or plain text. A profile is made from it. | Izvēlieties dokumentu ar prasībām: PDF, Word vai vienkāršu tekstu. No tā izveidos profilu. | Выберите документ с требованиями: PDF, Word или обычный текст. Из него будет создан профиль. |
| `req.list.counts` | {documents} · to check: {open} · confirmed: {confirmed} | {documents} · jāpārbauda: {open} · apstiprināti: {confirmed} | {documents} · проверить: {open} · подтверждено: {confirmed} |
| `req.list.conflicts` | contradictions: {count} | pretrunas: {count} | противоречий: {count} |
| `req.list.applied` | This report follows it | Šī atskaite to ievēro | Этот отчёт его использует |
| `req.list.open` | Open | Atvērt | Открыть |
| `req.list.copy` | Make a copy | Izveidot kopiju | Создать копию |
| `req.list.save` | Save as a file | Saglabāt kā failu | Сохранить как файл |
| `req.list.delete` | Delete the profile | Dzēst profilu | Удалить профиль |
| `req.list.unread` | These profile files could not be read and were left as they are: {names} | Šos profila failus neizdevās nolasīt, un tie atstāti, kā bija: {names} | Эти файлы профилей не удалось прочитать, они оставлены как есть: {names} |
| `req.delete.title` | Delete “{name}”? | Dzēst “{name}”? | Удалить «{name}»? |
| `req.delete.body` | The profile and the documents that only it has are deleted from this computer. Reports keep their settings, and projects keep their copy of the rules. | Profilu un dokumentus, kas ir tikai tajā, izdzēsīs no šī datora. Atskaitēm paliek to iestatījumi, un projektos paliek noteikumu kopija. | Профиль и документы, которые есть только в нём, будут удалены с этого компьютера. У отчётов останутся их настройки, а в проектах — копия правил. |
| `req.name` | Name of the profile | Profila nosaukums | Название профиля |
| `req.rename` | Another name | Cits nosaukums | Другое название |
| `req.begin` | Begin with | Sākt ar | Начать с |
| `req.begin.empty` | an empty profile | tukšu profilu | пустого профиля |
| `req.begin.programme` | a built-in programme: {name} | iebūvētu programmu: {name} | встроенной программы: {name} |
| `req.begin.own` | a copy of “{name}” | profila “{name}” kopiju | копии профиля «{name}» |
| `req.begin.hint` | The rules of a built-in programme come in as proposals: you check each of them. | Iebūvētās programmas noteikumi tiek pievienoti kā priekšlikumi: jūs pārbaudāt katru. | Правила встроенной программы добавляются как предложения: вы проверяете каждое. |
| `req.create` | Create | Izveidot | Создать |
| `req.save_name` | Save | Saglabāt | Сохранить |
| `req.copy_name` | {name} (copy) | {name} (kopija) | {name} (копия) |
| `req.untitled` | My requirements | Manas prasības | Мои требования |
| `req.all_profiles` | All profiles | Visi profili | Все профили |
| `req.tab.documents` | Documents: {count} | Dokumenti: {count} | Документы: {count} |
| `req.tab.rules` | Rules to check: {count} | Jāpārbauda: {count} | Проверить: {count} |
| `req.tab.rules_done` | Rules | Noteikumi | Правила |
| `req.tab.conflicts` | Contradictions: {count} | Pretrunas: {count} | Противоречия: {count} |
| `req.tab.report` | Report | Atskaite | Отчёт |
| `req.filter.kinds` | Kind | Veids | Вид |
| `req.filter.all_kinds` | All kinds | Visi veidi | Все виды |
| `req.filter.states` | Show | Rādīt | Показать |
| `req.filter.open` | To check: {count} | Jāpārbauda: {count} | Проверить: {count} |
| `req.filter.confirmed` | Confirmed: {count} | Apstiprinātie: {count} | Подтверждённые: {count} |
| `req.filter.rejected` | Rejected: {count} | Noraidītie: {count} | Отклонённые: {count} |
| `req.filter.deferred` | Put off: {count} | Atliktie: {count} | Отложенные: {count} |
| `req.filter.all` | All: {count} | Visi: {count} | Все: {count} |
| `req.filter.documents` | Document | Dokuments | Документ |
| `req.filter.all_documents` | All documents | Visi dokumenti | Все документы |
| `req.rules.none` | Nothing here with these filters. | Ar šādu atlasi nekā nav. | С таким отбором ничего нет. |
| `req.rules.more` | Show {count} more | Rādīt vēl {count} | Показать ещё {count} |
| `req.rules.done` | Every rule has been looked at | Visi noteikumi ir aplūkoti | Все правила просмотрены |
| `req.rules.done_body` | “Report” shows what the confirmed rules would change there. | “Atskaite” parāda, ko apstiprinātie noteikumi tajā mainītu. | «Отчёт» показывает, что в нём изменят подтверждённые правила. |
| `req.rules.empty` | No rule yet. The program knows only some kinds of rules: write down yourself what else the document asks for. | Noteikumu vēl nav. Programma pazīst tikai dažus noteikumu veidus: pierakstiet paši, ko dokumentā vēl prasa. | Правил пока нет. Программа знает только некоторые виды правил: запишите сами, чего ещё требует документ. |
| `req.confirm` | Confirm | Apstiprināt | Подтвердить |
| `req.correct` | Correct… | Labot… | Исправить… |
| `req.reject` | Reject | Noraidīt | Отклонить |
| `req.defer` | Put off | Atlikt | Отложить |
| `req.undo` | Check again | Pārbaudīt vēlreiz | Проверить снова |
| `req.remove_rule` | Delete this rule | Dzēst šo noteikumu | Удалить это правило |
| `req.next` | Next to check | Nākamais jāpārbauda | Следующее для проверки |
| `req.words` | In the document | Dokumentā | В документе |
| `req.show_words` | Show the sentence | Parādīt teikumu | Показать предложение |
| `req.words_summary` | Our summary, not the document’s words | Mūsu kopsavilkums, nevis dokumenta teksts | Наш пересказ, а не текст документа |
| `req.words_own` | In your words | Jūsu vārdiem | Вашими словами |
| `req.also` | Said again: {where} | Pateikts vēlreiz: {where} | Сказано ещё раз: {where} |
| `req.condition` | Condition: {text} | Nosacījums: {text} | Условие: {text} |
| `req.exception` | Exception: {text} | Izņēmums: {text} | Исключение: {text} |
| `req.qualifier` | Words that limit it: {text} | Vārdi, kas to ierobežo: {text} | Слова, которые это ограничивают: {text} |
| `req.was_read` | The program had read it as: {text} | Programma bija sapratusi: {text} | Программа поняла это так: {text} |
| `req.before.same` | The former document has the same rule. There it was: {state}. Here it waits for you. | Iepriekšējā dokumentā ir tāds pats noteikums. Tur tas bija: {state}. Šeit tas gaida jūs. | В прежнем документе есть такое же правило. Там: {state}. Здесь оно ждёт вас. |
| `req.before.changed` | The former document says something else: {text}. There it was: {state}. | Iepriekšējā dokumentā ir citādi: {text}. Tur tas bija: {state}. | В прежнем документе иначе: {text}. Там: {state}. |
| `req.before.new` | The former document does not have this rule. | Iepriekšējā dokumentā šāda noteikuma nav. | В прежнем документе этого правила нет. |
| `req.before.sent` | In the file it was: {state}. Here it waits for you. | Failā tas bija: {state}. Šeit tas gaida jūs. | В файле: {state}. Здесь оно ждёт вас. |
| `req.note` | Your note | Jūsu piezīme | Ваша заметка |
| `req.held` | Another rule contradicts it. Until you decide in “Contradictions”, the report uses neither. | Tam ir pretrunā cits noteikums. Kamēr neizlemsiet sadaļā “Pretrunas”, atskaite neizmanto nevienu. | Ему противоречит другое правило. Пока вы не решите в «Противоречиях», отчёт не использует ни одно. |
| `req.lost` | It contradicts the rule you chose in “Contradictions”, so the report does not use it. | Tas ir pretrunā ar noteikumu, ko izvēlējāties sadaļā “Pretrunas”, tāpēc atskaite to neizmanto. | Оно противоречит правилу, которое вы выбрали в «Противоречиях», поэтому отчёт его не использует. |
| `req.add_rule` | Write a rule by hand | Pierakstīt noteikumu ar roku | Записать правило вручную |
| `req.footer` | To check: {open} · confirmed: {confirmed} · rejected: {rejected} · put off: {deferred} | Jāpārbauda: {open} · apstiprināti: {confirmed} · noraidīti: {rejected} · atlikti: {deferred} | Проверить: {open} · подтверждено: {confirmed} · отклонено: {rejected} · отложено: {deferred} |
| `req.view.no_mark` | The sentence is on this page, but its place was not found. | Teikums ir šajā lappusē, bet tā vieta nav atrasta. | Предложение есть на этой странице, но его место не найдено. |
| `req.view.looking` | Looking for the sentence on the scanned page… | Meklē teikumu skenētajā lappusē… | Ищу предложение на отсканированной странице… |
| `req.view.absent` | The document itself is not on this computer. | Paša dokumenta šajā datorā nav. | Самого документа на этом компьютере нет. |
| `req.view.changed` | The stored copy of the document is missing or has changed. The rules and their sentences are kept. | Dokumenta saglabātās kopijas nav vai tā ir mainīta. Noteikumi un to teikumi ir saglabāti. | Сохранённой копии документа нет или она изменена. Правила и их предложения сохранены. |
| `req.view.open_url` | Open its web address | Atvērt tā tīmekļa adresi | Открыть его адрес в интернете |
| `req.view.text` | The text of the document, without its look | Dokumenta teksts bez tā noformējuma | Текст документа без его оформления |
| `req.view.earlier` | Earlier text | Iepriekšējais teksts | Текст раньше |
| `req.view.later` | Later text | Turpmākais teksts | Текст дальше |
| `req.view.none` | Choose a rule to see its place in the document. | Izvēlieties noteikumu, lai redzētu tā vietu dokumentā. | Выберите правило, чтобы увидеть его место в документе. |
| `req.docs.none` | No document yet. Add the guide, or write the rules by hand. | Dokumenta vēl nav. Pievienojiet norādījumus vai pierakstiet noteikumus ar roku. | Документа пока нет. Добавьте указания или запишите правила вручную. |
| `req.docs.rules` | Rules: {count}, to check: {open} | Noteikumi: {count}, jāpārbauda: {open} | Правил: {count}, проверить: {open} |
| `req.docs.know` | Fill in what you know. The program guesses nothing: it only shows what the document says of itself. | Aizpildiet to, ko zināt. Programma neko nemin: tā tikai parāda, ko dokuments saka pats par sevi. | Заполните то, что знаете. Программа ничего не угадывает: она только показывает, что документ говорит о себе. |
| `req.docs.show` | Look at the document | Skatīt dokumentu | Посмотреть документ |
| `req.docs.replace` | Replace with a newer one | Aizstāt ar jaunāku | Заменить более новым |
| `req.docs.remove` | Take out of the profile | Izņemt no profila | Убрать из профиля |
| `req.docs.remove_title` | Take “{name}” out of the profile? | Izņemt “{name}” no profila? | Убрать «{name}» из профиля? |
| `req.docs.remove_body` | Its rules go with it ({count}), also those you confirmed. Reports and projects keep what they have. | Kopā ar to tiks izņemti noteikumi ({count}), arī apstiprinātie. Atskaitēs un projektos viss paliek. | Вместе с ним уйдут правила ({count}), в том числе подтверждённые. В отчётах и проектах всё останется. |
| `req.docs.ocr` | Read them with OCR | Nolasīt ar OCR | Прочитать с помощью OCR |
| `req.docs.ocr_body` | These pages of “{name}” are pictures without text: {pages}. SAYVIQ can read them on this computer; a page takes some seconds. | Šīs “{name}” lappuses ir attēli bez teksta: {pages}. SAYVIQ var tās nolasīt šajā datorā; viena lappuse aizņem dažas sekundes. | Эти страницы «{name}» — изображения без текста: {pages}. SAYVIQ может прочитать их на этом компьютере; страница занимает несколько секунд. |
| `req.docs.ocr_language` | Language of the pages | Lappušu valoda | Язык страниц |
| `req.docs.ocr_leave` | Leave them out | Izlaist tās | Пропустить их |
| `req.docs.ocr_unavailable` | These pages of “{name}” are pictures without text: {pages}. OCR is not available here. | Šīs “{name}” lappuses ir attēli bez teksta: {pages}. OCR šeit nav pieejams. | Эти страницы «{name}» — изображения без текста: {pages}. OCR здесь недоступен. |
| `req.read.reading` | Reading {name}… | Lasa {name}… | Читаю {name}… |
| `req.read.ocr` | {name}: page {done} of {total} with OCR… | {name}: {done}. lappuse no {total} ar OCR… | {name}: страница {done} из {total}, OCR… |
| `req.read.done` | {name}: found rules: {count}. Check each beside its sentence. | {name}: atrasti noteikumi: {count}. Pārbaudiet katru blakus tā teikumam. | {name}: найдено правил: {count}. Проверьте каждое рядом с его предложением. |
| `req.read.none` | {name}: the program found no rule it knows. Write down what matters by hand. | {name}: programma neatrada nevienu tai zināmu noteikumu. Svarīgo pierakstiet ar roku. | {name}: программа не нашла правил, которые она знает. Важное запишите вручную. |
| `req.read.failed` | {name} was not added: {reason} | {name} nav pievienots: {reason} | {name} не добавлен: {reason} |
| `req.read.twice` | this document is in the profile already. | šis dokuments profilā jau ir. | этот документ уже есть в профиле. |
| `req.read.replaced` | The newer document: {same} rules the same, {changed} changed, {new} new, {gone} no longer there. None is confirmed yet: check each. | Jaunākajā dokumentā: {same} noteikumi tādi paši, {changed} mainīti, {new} jauni, {gone} vairs nav. Neviens vēl nav apstiprināts: pārbaudiet katru. | В новом документе: {same} таких же правил, {changed} изменено, {new} новых, {gone} больше нет. Ни одно ещё не подтверждено: проверьте каждое. |
| `req.edit.title` | Correct the rule | Labot noteikumu | Исправить правило |
| `req.edit.add_title` | A rule by hand | Noteikums ar roku | Правило вручную |
| `req.edit.kind` | What it is about | Par ko tas ir | О чём оно |
| `req.edit.place` | Where in the work | Kurā darba vietā | Где в работе |
| `req.edit.relation` | How it holds | Kā tas jāsaprot | Как его понимать |
| `req.edit.value` | Value | Vērtība | Значение |
| `req.edit.low` | From | No | От |
| `req.edit.high` | To | Līdz | До |
| `req.edit.names` | Names, with commas between them | Nosaukumi, atdalīti ar komatiem | Названия через запятую |
| `req.edit.parts` | Parts of the work | Darba daļas | Части работы |
| `req.edit.strength` | How strong it is | Cik tas ir stingrs | Насколько оно строгое |
| `req.edit.works` | Only for these works (none: for all) | Tikai šiem darbiem (neviens: visiem) | Только для этих работ (ничего: для всех) |
| `req.edit.words` | The rule in words | Noteikums vārdiem | Правило словами |
| `req.edit.words_hint` | Copy the sentence of the document, or write the rule as you know it. | Nokopējiet dokumenta teikumu vai uzrakstiet noteikumu, kā to zināt. | Скопируйте предложение из документа или запишите правило, как вы его знаете. |
| `req.edit.page` | Page | Lappuse | Страница |
| `req.edit.source` | From which document | No kura dokumenta | Из какого документа |
| `req.edit.save` | Save and confirm | Saglabāt un apstiprināt | Сохранить и подтвердить |
| `req.edit.number` | Write a number. | Ierakstiet skaitli. | Напишите число. |
| `req.edit.order` | The second number must be larger. | Otrajam skaitlim jābūt lielākam. | Второе число должно быть больше. |
| `req.edit.needed` | Write the rule in words. | Uzrakstiet noteikumu vārdiem. | Запишите правило словами. |
| `req.conflict.intro` | A report cannot follow all of these rules. Until you choose, it uses none of them. The newest or the most detailed document is not always the one that counts: ask when you are not sure. | Atskaite nevar ievērot visus šos noteikumus. Kamēr neizvēlaties, tā neizmanto nevienu. Ne vienmēr noteicošais ir jaunākais vai sīkākais dokuments: ja neesat pārliecināti, pajautājiet. | Отчёт не может следовать всем этим правилам. Пока вы не выбрали, он не использует ни одно. Не всегда главный самый новый или самый подробный документ: если не уверены, спросите. |
| `req.conflict.both` | If both hold, each in its own case, correct in one of them the place or the kind of work. | Ja der abi, katrs savā gadījumā, vienā no tiem izlabojiet vietu vai darba veidu. | Если верны оба, каждое в своём случае, исправьте в одном из них место или вид работы. |
| `req.conflict.none` | No contradictions | Pretrunu nav | Противоречий нет |
| `req.conflict.none_body` | Rejected rules are not compared, nor what a document only allows, gives as an example or ties to a condition. | Netiek salīdzināti noraidītie noteikumi un tas, ko dokuments tikai atļauj, min kā piemēru vai saista ar nosacījumu. | Не сравниваются отклонённые правила и то, что документ только допускает, приводит как пример или связывает с условием. |
| `req.conflict.choose` | Use this one | Izmantot šo | Взять это |
| `req.conflict.reason` | Why this one | Kāpēc tieši šis | Почему именно это |
| `req.conflict.decide` | Keep the decision | Saglabāt lēmumu | Сохранить решение |
| `req.conflict.pick_needed` | First choose one of the rules. | Vispirms izvēlieties vienu no noteikumiem. | Сначала выберите одно из правил. |
| `req.conflict.reason_needed` | Write down why this one: later you will want to know. | Ierakstiet, kāpēc tieši šis: vēlāk to gribēsiet zināt. | Запишите, почему именно это: позже вы захотите это знать. |
| `req.conflict.chosen` | Chosen: {rule}. Why: {reason} | Izvēlēts: {rule}. Kāpēc: {reason} | Выбрано: {rule}. Почему: {reason} |
| `req.conflict.again` | Decide again | Izlemt vēlreiz | Решить заново |
| `req.conflict.reopened` | Earlier you chose: {rule} ({reason}). The rules have changed since, so the question is open again. | Iepriekš izvēlējāties: {rule} ({reason}). Kopš tā laika noteikumi ir mainījušies, tāpēc jautājums atkal ir atvērts. | Раньше вы выбрали: {rule} ({reason}). С тех пор правила изменились, поэтому вопрос снова открыт. |
| `req.conflict.sent` | The sender of the file chose: {rule}. Why: {reason} | Faila sūtītājs izvēlējās: {rule}. Kāpēc: {reason} | Отправитель файла выбрал: {rule}. Почему: {reason} |
| `req.conflict.date` | Version or date: {date} | Versija vai datums: {date} | Версия или дата: {date} |
| `req.conflict.no_date` | Version or date: not said | Versija vai datums: nav norādīts | Версия или дата: не указана |
| `req.report.intro` | Only rules you confirmed are here, and nothing changes until you press the button. The results, the tests and their p values stay as they are: only the look of the report and the notation of its numbers can change. | Šeit ir tikai jūsu apstiprinātie noteikumi, un nekas nemainās, kamēr nenospiežat pogu. Rezultāti, testi un p vērtības paliek, kā ir: var mainīties tikai atskaites izskats un skaitļu pieraksts. | Здесь только правила, которые вы подтвердили, и ничего не меняется, пока вы не нажмёте кнопку. Результаты, критерии и значения p остаются прежними: измениться могут только вид отчёта и запись чисел. |
| `req.report.setting` | Setting | Iestatījums | Настройка |
| `req.report.now` | Now | Tagad | Сейчас |
| `req.report.then` | By the profile | Pēc profila | По профилю |
| `req.report.from` | Where it is written | Kur tas rakstīts | Где это написано |
| `req.report.same` | Already so in the report: {names} | Atskaitē jau tā ir: {names} | В отчёте уже так: {names} |
| `req.report.apply` | Apply to the report: {count} | Lietot atskaitei: {count} | Применить к отчёту: {count} |
| `req.report.apply_none` | Keep these rules with the report | Pievienot šos noteikumus atskaitei | Связать эти правила с отчётом |
| `req.report.nothing` | No confirmed rule changes a setting of this report. | Neviens apstiprināts noteikums nemaina šīs atskaites iestatījumus. | Ни одно подтверждённое правило не меняет настройки этого отчёта. |
| `req.report.no_rules` | No rule is confirmed yet. Go through “Rules” first. | Vēl nav apstiprināts neviens noteikums. Vispirms izskatiet “Noteikumus”. | Пока не подтверждено ни одного правила. Сначала просмотрите «Правила». |
| `req.report.allowed` | only allowed, not asked for | tikai atļauts, nav prasīts | только допускается, не требуется |
| `req.report.held` | Held back by a contradiction: {count} | Aiztur pretruna: {count} | Задержано противоречием: {count} |
| `req.report.check` | Check yourself: {count} | Pārbaudiet paši: {count} | Проверьте сами: {count} |
| `req.report.always` | Every report has it already: {count} | Jau ir katrā atskaitē: {count} | Уже есть в каждом отчёте: {count} |
| `req.report.cannot` | SAYVIQ cannot do: {count} | SAYVIQ nevar: {count} | SAYVIQ не умеет: {count} |
| `req.report.open` | Rules nobody has looked at yet: {count}. The report does not use them. | Vēl neaplūkoti noteikumi: {count}. Atskaite tos neizmanto. | Ещё не просмотрено правил: {count}. Отчёт их не использует. |
| `req.report.applied` | The report follows this profile: version {version}, applied {date}. | Atskaite ievēro šo profilu: {version}. versija, lietota {date}. | Отчёт следует этому профилю: версия {version}, применена {date}. |
| `req.report.newer` | The profile has changed since version {version} was applied. The report has stayed as it was: look below at what would change. | Kopš {version}. versijas lietošanas profils ir mainījies. Atskaite palikusi, kā bija: tālāk redzams, kas mainītos. | С тех пор как применена версия {version}, профиль изменился. Отчёт остался прежним: ниже видно, что изменилось бы. |
| `req.report.done` | Applied: version {version}. Changed settings: {count}. The project keeps a copy of the rules. | Lietots: {version}. versija. Mainīti iestatījumi: {count}. Projektā paliek noteikumu kopija. | Применено: версия {version}. Изменено настроек: {count}. В проекте остаётся копия правил. |
| `req.report.go` | Open the report | Atvērt atskaiti | Открыть отчёт |
| `req.report.off` | No longer follow this profile | Vairs neievērot šo profilu | Больше не следовать этому профилю |
| `req.exports.title` | Exported reports | Eksportētās atskaites | Экспортированные отчёты |
| `req.exports.body` | To make an exported report again: it gets the settings it had then and the same results in the same order. | Lai izveidotu eksportētu atskaiti vēlreiz: tai būs toreizējie iestatījumi un tie paši rezultāti tādā pašā secībā. | Чтобы сделать экспортированный отчёт снова: у него будут прежние настройки и те же результаты в том же порядке. |
| `req.exports.line` | {date} · {format} · {results} | {date} · {format} · {results} | {date} · {format} · {results} |
| `req.exports.profile` | profile “{name}”, version {version} | profils “{name}”, {version}. versija | профиль «{name}», версия {version} |
| `req.exports.again` | As it was then | Kā toreiz | Как тогда |
| `req.exports.done` | The report is as it was on {date}. | Atskaite ir tāda kā {date}. | Отчёт такой, каким был {date}. |
| `req.exports.missing` | Results that are no longer in the project: {count}. The rest is as it was on {date}. | Rezultāti, kuru projektā vairs nav: {count}. Pārējais ir tāds kā {date}. | Результатов, которых больше нет в проекте: {count}. Остальное такое, как было {date}. |
| `req.from_documents` | Requirements from my documents | Prasības no maniem dokumentiem | Требования из моих документов |
| `req.own_profile` | My profile: {name} | Mans profils: {name} | Мой профиль: {name} |
| `req.own_hint` | Your profile “{name}”, version {version}, applied {date}. You confirmed its rules; no institution has reviewed them. | Jūsu profils “{name}”, {version}. versija, lietota {date}. Noteikumus apstiprinājāt jūs; neviena iestāde tos nav pārbaudījusi. | Ваш профиль «{name}», версия {version}, применена {date}. Правила подтвердили вы; ни одно учреждение их не проверяло. |
| `req.own_asks` | What your profile asks for | Ko prasa jūsu profils | Что требует ваш профиль |
| `req.own_edit` | Open the profile | Atvērt profilu | Открыть профиль |
| `req.own_absent` | The profile is no longer on this computer. The project has its rules as they were applied. | Profila šajā datorā vairs nav. Projektā ir noteikumi, kādi tie bija lietošanas brīdī. | Профиля на этом компьютере больше нет. В проекте есть правила, какими они были при применении. |
| `req.own_restore` | Make a profile from the project’s copy | Izveidot profilu no projekta kopijas | Создать профиль из копии в проекте |
| `req.file.save_title` | Save the profile as a file | Saglabāt profilu kā failu | Сохранить профиль как файл |
| `req.file.has` | In the file: the name and description, the titles, dates and web addresses of the documents, the rules with the sentences they come from, your corrections, and how you settled contradictions, with your reasons. | Failā būs: nosaukums un apraksts, dokumentu nosaukumi, datumi un tīmekļa adreses, noteikumi ar teikumiem, no kuriem tie ņemti, jūsu labojumi un jūsu lēmumi par pretrunām ar pamatojumu. | В файле будут: название и описание, названия, даты и адреса документов, правила с предложениями, из которых они взяты, ваши исправления и ваши решения о противоречиях с причинами. |
| `req.file.not` | Not in the file: the documents themselves, the names of their files, your notes, your projects, data, answers and keys. | Failā nebūs: pašu dokumentu, to failu nosaukumu, jūsu piezīmju, projektu, datu, atbilžu un atslēgu. | В файле не будет: самих документов, имён их файлов, ваших заметок, проектов, данных, ответов и ключей. |
| `req.file.quotes` | The sentences are quoted from the documents. Pass the file on only if that is allowed. | Teikumi ir citāti no dokumentiem. Nododiet failu tālāk tikai tad, ja tas ir atļauts. | Предложения — цитаты из документов. Передавайте файл дальше, только если это разрешено. |
| `req.file.saved` | Profile saved: {path} | Profils saglabāts: {path} | Профиль сохранён: {path} |
| `req.file.opened` | “{name}” opened as a profile of yours. Rules: {count}. What the sender confirmed waits for you. | “{name}” atvērts kā jūsu profils. Noteikumi: {count}. Tas, ko apstiprināja sūtītājs, gaida jūs. | «{name}» открыт как ваш профиль. Правил: {count}. То, что подтвердил отправитель, ждёт вас. |
| `req.file.error` | The file was not opened: {reason} | Fails nav atvērts: {reason} | Файл не открыт: {reason} |
| `req.file.error.not_json` | it is no profile file. | tas nav profila fails. | это не файл профиля. |
| `req.file.error.other` | it is another kind of file. | tas ir cita veida fails. | это файл другого вида. |
| `req.file.error.newer` | a newer version of the program wrote it. | to rakstījusi jaunāka programmas versija. | его записала более новая версия программы. |
| `req.file.error.size` | it is too large. | tas ir pārāk liels. | он слишком большой. |
| `req.file.error.damaged` | its content is damaged. | tā saturs ir bojāts. | его содержимое повреждено. |
| `req.file.changed` | The file was changed after it was saved. Look at its rules with more care. | Fails pēc saglabāšanas ir mainīts. Aplūkojiet tā noteikumus rūpīgāk. | Файл изменён после сохранения. Смотрите его правила внимательнее. |
| `req.kind.length_words` | Length in words | Apjoms vārdos | Объём в словах |
| `req.kind.length_signs` | Length in characters | Apjoms zīmēs | Объём в знаках |
| `req.place.abstract` | abstract | anotācija | аннотация |
| `req.unit.words` | {n} words | {n} vārdi | {n} слов |
| `req.unit.signs` | {n} characters | {n} zīmes | {n} знаков |

## Essential statistics (D55A)

The pages of one sample, shares, goodness of fit, McNemar's test and partial correlation, and the checks of a plan that name a side. The names of options and the sentences of the results are in `essential_text.LABELS` and `essential_phrases.py`.

| Key | English | Latvian | Russian |
|---|---|---|---|
| `sample.workshop` | Before and after a workshop | Pirms un pēc semināra | До и после семинара |
| `goal.known` | Compare with a known value | Salīdzināt ar zināmu vērtību | Сравнить с известным значением |
| `goal.known.body` | Does one sample differ from a norm, a percentage or a distribution that you expect? | Vai izlase atšķiras no normas, procenta vai sadalījuma, ko sagaidāt? | Отличается ли выборка от нормы, процента или распределения, которое вы ожидаете? |
| `fam.one_sample` | One sample and a known value | Viena izlase un zināma vērtība | Одна выборка и известное значение |
| `hyp.draft.h1.known` | For example: ‹the mean, percentage or distribution› differs from ‹the known value›. | Piemēram: ‹vidējais, procents vai sadalījums› atšķiras no ‹zināmās vērtības›. | Например: ‹среднее, процент или распределение› отличается от ‹известного значения›. |
| `hyp.draft.h0.known` | The population has the known value. | Populācijā ir zināmā vērtība. | В популяции — известное значение. |
| `role.controls` | Control variables, held constant | Kontroles mainīgie, turēti nemainīgi | Контрольные переменные, удерживаются постоянными |
| `role.hold_constant` | Hold constant (optional): control variables | Turēt nemainīgus (pēc izvēles): kontroles mainīgie | Удерживать постоянными (необязательно): контрольные переменные |
| `vars.role.controls` | a control variable | kontroles mainīgais | контрольная переменная |
| `why.one_sample_t` | {name} is quantitative: the t test compares its mean with your value and gives the interval of the difference. | {name} ir kvantitatīvs: t tests salīdzina tā vidējo ar jūsu vērtību un dod starpības intervālu. | {name} — количественная: t-критерий сравнивает её среднее с вашим значением и даёт интервал разности. |
| `why.sign` | {name} is ordinal: the sign test needs no more than the order and asks about the median. | {name} ir ordināls: zīmju testam pietiek ar secību, un tas jautā par mediānu. | {name} — порядковая: критерию знаков достаточно порядка, и он спрашивает о медиане. |
| `why.one_proportion` | {name} has two categories: the percentage of one of them gets its interval and, if you name a percentage, a test against it. | {name} ir divas kategorijas: vienas kategorijas procents iegūst intervālu un, ja norādāt procentu, testu pret to. | У {name} две категории: процент одной из них получает интервал и, если вы укажете процент, проверку относительно него. |
| `why.goodness_of_fit` | {name} has {count} categories: their counts are compared with the distribution that you expect. | {name} kategoriju skaits ir {count}: to biežumi tiek salīdzināti ar sadalījumu, ko sagaidāt. | У {name} категорий: {count}; их частоты сравниваются с распределением, которое вы ожидаете. |
| `why.mcnemar` | The same people gave one of two answers twice. Only those whose answer changed tell about a change, so an ordinary χ² test would be wrong. | Tie paši cilvēki divreiz deva vienu no divām atbildēm. Par izmaiņām saka tikai tie, kuru atbilde mainījās, tāpēc parastais χ² tests būtu nepareizs. | Одни и те же люди дважды дали один из двух ответов. Об изменении говорят только те, у кого ответ изменился, поэтому обычный критерий χ² был бы ошибкой. |
| `why.partial` | The relation is estimated for people who are alike in: {controls}. | Sakarība tiek novērtēta cilvēkiem, kuriem ir vienādi: {controls}. | Связь оценивается для людей с одинаковыми значениями: {controls}. |
| `alt.one_sample_wilcoxon` | Ranks the distances from the value: less sensitive to outliers. It assumes a symmetric distribution and equal steps of the scale. | Ranžē attālumus līdz vērtībai: mazāk jutīgs pret izlēcējiem. Tas pieņem simetrisku sadalījumu un vienādus skalas soļus. | Ранжирует расстояния до значения: менее чувствителен к выбросам. Предполагает симметричное распределение и равные шаги шкалы. |
| `alt.sign` | Asks about the median and needs only the order; it finds a difference less easily. | Jautā par mediānu, un tam pietiek ar secību; atšķirību tas atrod grūtāk. | Спрашивает о медиане, и ему достаточно порядка; различие он находит труднее. |
| `alt.goodness_of_fit` | Compares all categories with a distribution that you expect. | Salīdzina visas kategorijas ar sadalījumu, ko sagaidāt. | Сравнивает все категории с распределением, которое вы ожидаете. |
| `alt.one_proportion` | Only one category: its percentage with an interval. | Tikai viena kategorija: tās procents ar intervālu. | Только одна категория: её процент с интервалом. |
| `alt.two_proportions` | One category in two groups: the difference in percentage points with its interval. | Viena kategorija divās grupās: starpība procentpunktos ar intervālu. | Одна категория в двух группах: разность в процентных пунктах с интервалом. |
| `alt.partial_spearman` | The same with ranks: for relations that only rise or only fall, and with outliers. | Tas pats ar rangiem: sakarībām, kas tikai pieaug vai tikai samazinās, un ja ir izlēcēji. | То же с рангами: для связей, которые только растут или только убывают, и при выбросах. |
| `block.control_nominal` | {name} is nominal with more than two categories. A control variable is quantitative, ordinal or coded 0/1: make one 0/1 column per category first, or use a linear model. | {name} ir nomināls ar vairāk nekā divām kategorijām. Kontroles mainīgais ir kvantitatīvs, ordināls vai kodēts 0/1: vispirms izveidojiet pa vienai 0/1 kolonnai katrai kategorijai vai izmantojiet lineāro modeli. | {name} — номинальная переменная с более чем двумя категориями. Контрольная переменная количественная, порядковая или закодирована 0/1: сначала создайте по столбцу 0/1 на категорию или используйте линейную модель. |
| `block.option_type` | Enter {option}. | Ievadiet {option}. | Введите {option}. |
| `block.option_number` | “{value}” is not a number. Enter {option}. | “{value}” nav skaitlis. Ievadiet {option}. | «{value}» — не число. Введите {option}. |
| `block.option_between` | Enter {option} above {low} and below {high}. | Ievadiet {option}: vairāk par {low} un mazāk par {high}. | Введите {option}: больше {low} и меньше {high}. |
| `block.expected.kind` | Say what you expect: equal shares, your own shares or your own counts. | Norādiet, ko sagaidāt: vienādas daļas, savas daļas vai savus skaitļus. | Укажите, что вы ожидаете: равные доли, свои доли или свои числа. |
| `block.expected.number` | The expected value of “{code}” is not a number. | “{code}”: sagaidāmā vērtība nav skaitlis. | «{code}»: ожидаемое значение — не число. |
| `block.expected.negative` | The expected value of “{code}” must be 0 or more. | “{code}”: sagaidāmajai vērtībai jābūt 0 vai lielākai. | «{code}»: ожидаемое значение должно быть не меньше 0. |
| `block.expected.missing` | “{code}” is in the data, so it needs an expected value above 0. | “{code}” ir datos, tāpēc tai vajag sagaidāmo vērtību, kas lielāka par 0. | «{code}» есть в данных, поэтому нужно ожидаемое значение больше 0. |
| `block.expected.two` | At least two categories need an expected value. | Sagaidāmā vērtība vajadzīga vismaz divām kategorijām. | Ожидаемое значение нужно хотя бы двум категориям. |
| `block.expected.many` | At most {most} categories can be compared. | Var salīdzināt ne vairāk kā {most} kategorijas. | Можно сравнить не больше {most} категорий. |
| `block.expected.sum` | The expected shares add up to {total}; they must add up to 100. | Sagaidāmo daļu summa ir {total}; tai jābūt 100. | Сумма ожидаемых долей — {total}; должно быть 100. |
| `block.expected.count` | The expected counts add up to {total}, and there are {n} values. Enter counts for this sample, or enter shares. | Sagaidāmo skaitļu summa ir {total}, bet vērtību ir {n}. Ievadiet skaitļus šai izlasei vai daļas. | Сумма ожидаемых чисел — {total}, а значений — {n}. Введите числа для этой выборки или доли. |
| `option.one_sample_test` | the test: for the mean (t), for symmetry around the value (Wilcoxon) or for the median (sign test) | testu: vidējam (t), simetrijai ap vērtību (Vilkoksons) vai mediānai (zīmju tests) | критерий: для среднего (t), для симметрии вокруг значения (Уилкоксон) или для медианы (критерий знаков) |
| `option.partial_method` | the method: Pearson for straight lines, Spearman for ranks | metodi: Pīrsona taisnām sakarībām, Spīrmena rangiem | метод: Пирсон для прямых линий, Спирмен для рангов |
| `option.reference` | the reference value | atsauces vērtību | опорное значение |
| `option.reference.hint` | A value known from elsewhere: a norm, the middle of a scale, the result of an earlier study. | No citurienes zināma vērtība: norma, skalas viduspunkts, agrāka pētījuma rezultāts. | Значение из другого источника: норма, середина шкалы, результат прежнего исследования. |
| `option.reference_share` | a reference percentage | atsauces procentu | опорный процент |
| `option.reference_share.hint` | Leave it empty to get only the percentage with its interval. | Atstājiet tukšu, lai iegūtu tikai procentu ar tā intervālu. | Оставьте пустым, чтобы получить только процент с его интервалом. |
| `option.category` | the category that is counted | kategoriju, ko skaita | категорию, которая считается |
| `option.expected` | the expected distribution | sagaidāmo sadalījumu | ожидаемое распределение |
| `check.dir_choose` | H{h} predicts a direction (“{direction}”), but this test is two-sided. The method can test one side: choose it only if the direction was set before the data were seen. | H{h} paredz virzienu (“{direction}”), bet šis tests ir divpusējs. Metode var pārbaudīt vienu pusi: izvēlieties to tikai tad, ja virziens noteikts, pirms redzēti dati. | H{h} предсказывает направление («{direction}»), но этот критерий двусторонний. Метод умеет проверять одну сторону: выбирайте её, только если направление задано до просмотра данных. |
| `check.dir_side` | The plan has “{direction}” for H{h}, and the analysis tests “{side}”. | Plānā H{h} ir “{direction}”, bet analīze pārbauda “{side}”. | В плане у H{h} — «{direction}», а анализ проверяет «{side}». |
| `check.dir_groups` | The test is one-sided (“{side}”, the first group against the second). Check that this is what H{h} predicts. | Tests ir vienpusējs (“{side}”, pirmā grupa pret otro). Pārbaudiet, vai to paredz H{h}. | Критерий односторонний («{side}», первая группа относительно второй). Проверьте, что именно это предсказывает H{h}. |
| `check.dir_same` | The test is one-sided in the direction of H{h} (“{direction}”). | Tests ir vienpusējs H{h} virzienā (“{direction}”). | Критерий односторонний в направлении H{h} («{direction}»). |
| `option.side.value` | “Greater” means higher than the reference value. Choose one side only if it was set before you saw the data. | “Lielāks” nozīmē: lielāks par atsauces vērtību. Vienu pusi izvēlieties tikai tad, ja tā noteikta, pirms redzējāt datus. | «Больше» значит: выше опорного значения. Одну сторону выбирайте, только если она задана до просмотра данных. |
| `option.side.share` | “Greater” means higher than the reference percentage. Choose one side only if it was set before you saw the data. | “Lielāks” nozīmē: lielāks par atsauces procentu. Vienu pusi izvēlieties tikai tad, ja tā noteikta, pirms redzējāt datus. | «Больше» значит: выше опорного процента. Одну сторону выбирайте, только если она задана до просмотра данных. |
| `option.side.groups` | “Greater” means a higher percentage in “{first}” than in “{second}”. Choose one side only if it was set before you saw the data. | “Lielāks” nozīmē: grupā “{first}” procents ir lielāks nekā grupā “{second}”. Vienu pusi izvēlieties tikai tad, ja tā noteikta, pirms redzējāt datus. | «Больше» значит: в группе «{first}» процент выше, чем в группе «{second}». Одну сторону выбирайте, только если она задана до просмотра данных. |
| `option.side.pairs` | “Greater” means a higher percentage in {second} than in {first}. Choose one side only if it was set before you saw the data. | “Lielāks” nozīmē: mērījumā {second} procents ir lielāks nekā mērījumā {first}. Vienu pusi izvēlieties tikai tad, ja tā noteikta, pirms redzējāt datus. | «Больше» значит: в измерении {second} процент выше, чем в измерении {first}. Одну сторону выбирайте, только если она задана до просмотра данных. |
| `options.not_usable` | Not a usable number | Nederīgs skaitlis | Число не подходит |
| `form.compared` | What is compared | Ko salīdzina | Что сравнивается |
| `expected.equal` | Equal shares | Vienādas daļas | Равные доли |
| `expected.share` | My own shares, % | Savas daļas, % | Свои доли, % |
| `expected.count` | My own counts | Savi skaitļi | Свои числа |
| `expected.row` | {name} (in the data: {n}) | {name} (datos: {n}) | {name} (в данных: {n}) |
| `expected.sum` | Sum: {total} | Summa: {total} | Сумма: {total} |
| `expected.equal_hint` | A category without a tick is not expected at all. One that is in the data has to stay. | Kategorija bez ķeksīša vispār nav sagaidāma. Tai, kas ir datos, jāpaliek. | Категория без отметки вообще не ожидается. Та, что есть в данных, должна остаться. |

## The research planner (D55B)

| Key | English | Latvian | Russian |
|---|---|---|---|
| `planner.title` | Plan the sample | Izlases plānošana | Планирование выборки |
| `planner.subtitle` | How many people does the study need? No data are used here: you state what you assume, and the program calculates what follows from it. | Cik cilvēku pētījumam vajag? Dati šeit netiek izmantoti: jūs nosakāt pieņēmumus, un programma aprēķina, kas no tiem izriet. | Сколько людей нужно исследованию? Данные здесь не используются: вы называете предположения, а программа рассчитывает, что из них следует. |
| `planner.open` | Plan the sample | Plānot izlasi | Планировать выборку |
| `home.planner` | No data yet? Calculate first how many people the study needs. | Datu vēl nav? Vispirms aprēķiniet, cik cilvēku pētījumam vajag. | Данных ещё нет? Сначала рассчитайте, сколько людей нужно исследованию. |
| `planner.question` | What do you want to know? | Ko vēlaties uzzināt? | Что вы хотите узнать? |
| `planner.question.size` | How many people do I need? | Cik cilvēku man vajag? | Сколько людей мне нужно? |
| `planner.question.size.body` | You name the effect that would matter. A power analysis before the study. | Jūs nosaucat efektu, kas būtu svarīgs. Jaudas analīze pirms pētījuma. | Вы называете эффект, который был бы важен. Анализ мощности до исследования. |
| `planner.question.detect` | What can I find with the people I can reach? | Ko varu atklāt ar cilvēkiem, kurus varu sasniegt? | Что можно найти с людьми, которых я могу набрать? |
| `planner.question.detect.body` | You name the number of people. A sensitivity analysis. | Jūs nosaucat cilvēku skaitu. Jutīguma analīze. | Вы называете число людей. Анализ чувствительности. |
| `planner.question.width` | How many people for a precise estimate? | Cik cilvēku vajag precīzam novērtējumam? | Сколько людей нужно для точной оценки? |
| `planner.question.width.body` | You name how narrow the confidence interval has to be. No hypothesis test is needed. | Jūs nosaucat, cik šauram jābūt ticamības intervālam. Hipotēzes tests nav vajadzīgs. | Вы называете, насколько узким должен быть доверительный интервал. Проверка гипотезы не нужна. |
| `planner.design` | What will you compare or estimate? | Ko salīdzināsiet vai novērtēsiet? | Что вы будете сравнивать или оценивать? |
| `planner.design.one_mean` | The mean of one group with a known value | Vienas grupas vidējo ar zināmu vērtību | Среднее одной группы с известным значением |
| `planner.design.two_means` | The means of two separate groups | Divu atsevišķu grupu vidējos | Средние двух отдельных групп |
| `planner.design.paired_means` | Two measurements of the same people | Divus mērījumus tiem pašiem cilvēkiem | Два измерения у одних и тех же людей |
| `planner.design.anova` | The means of three or more groups | Trīs vai vairāku grupu vidējos | Средние трёх и более групп |
| `planner.design.correlation` | The correlation of two variables | Divu mainīgo korelāciju | Корреляцию двух переменных |
| `planner.design.one_proportion` | One percentage with a known one | Vienu procentu vērtību ar zināmu | Один процент с известным |
| `planner.design.two_proportions` | The percentages of two separate groups | Divu atsevišķu grupu procentus | Проценты двух отдельных групп |
| `planner.design.paired_proportions` | A yes or no of the same people, before and after | “Jā” vai “nē” tiem pašiem cilvēkiem pirms un pēc | «Да» или «нет» у одних и тех же людей до и после |
| `planner.not_offered` | Not calculated here: designs with repeated measurements of several groups, clustered samples, regression and other models, tests of ranks, equivalence. Ask a statistician or use a tool made for them, and write down which. | Šeit neaprēķina: atkārtotus mērījumus vairākām grupām, klasteru izlases, regresiju un citus modeļus, rangu testus, ekvivalenci. Jautājiet statistiķim vai izmantojiet tam paredzētu rīku un pierakstiet, kuru. | Здесь не рассчитываются: повторные измерения нескольких групп, кластерные выборки, регрессия и другие модели, ранговые критерии, эквивалентность. Спросите статистика или возьмите специальный инструмент и запишите какой. |
| `planner.effect` | The effect you assume | Efekts, ko pieņemat | Эффект, который вы предполагаете |
| `planner.effect.width` | What the interval depends on | No kā atkarīgs intervāls | От чего зависит интервал |
| `planner.effect.body` | No value is proposed. The right one is the smallest effect that would matter for your question, not the one that needs few people. | Neviena vērtība netiek piedāvāta. Pareizā ir mazākais efekts, kas jūsu jautājumam būtu svarīgs, nevis tas, kuram vajag maz cilvēku. | Никакое значение не предлагается. Верное — наименьший эффект, важный для вашего вопроса, а не тот, которому нужно мало людей. |
| `planner.effect.detect` | Optional: with an expected effect the program also says how likely you are to find it. | Pēc izvēles: ja norādāt sagaidāmo efektu, programma pasaka arī, cik iespējams to atklāt. | По желанию: если указать ожидаемый эффект, программа скажет, насколько вероятно его найти. |
| `planner.effect.detect.shares` | The first percentage is needed. If you give the second one too, the program also says how likely you are to find the difference. | Pirmais procents ir vajadzīgs. Ja norādāt arī otro, programma pasaka arī, cik iespējams atklāt starpību. | Первый процент нужен. Если указать и второй, программа скажет, насколько вероятно найти разность. |
| `planner.way` | I state it as | Es to norādu kā | Я указываю его как |
| `planner.way.raw` | a difference in the units of the measure | starpību mērvienībās | разность в единицах измерения |
| `planner.way.sds` | a change, with both spreads and their correlation | izmaiņu ar abām izkliedēm un to korelāciju | изменение с обоими разбросами и их корреляцией |
| `planner.way.d` | a standardized difference (d) | standartizētu starpību (d) | стандартизированную разность (d) |
| `planner.way.r` | a correlation | korelāciju | корреляцию |
| `planner.way.means` | the means of the groups | grupu vidējos | средние групп |
| `planner.way.f` | Cohen’s f | Koena f | f Коэна |
| `planner.way.eta2` | η², the share of variance between the groups | η², dispersijas daļu starp grupām | η², долю дисперсии между группами |
| `planner.way.shares` | percentages | procentus | проценты |
| `planner.way.changes` | how many people change | cik cilvēkiem atbilde mainās | у скольких людей ответ сменится |
| `planner.field.difference` | Difference | Starpība | Разность |
| `planner.field.sd` | Standard deviation (SD) | Standartnovirze (SD) | Стандартное отклонение (SD) |
| `planner.field.sd2` | SD of the second group, if different | Otrās grupas SD, ja cita | SD второй группы, если другое |
| `planner.field.d` | d | d | d |
| `planner.field.r` | r | r | r |
| `planner.field.means` | Means of the groups, separated by semicolons | Grupu vidējie, atdalīti ar semikolu | Средние групп через точку с запятой |
| `planner.field.f` | f | f | f |
| `planner.field.eta2` | η² | η² | η² |
| `planner.field.reference` | Known percentage | Zināmais procents | Известный процент |
| `planner.field.share` | Expected percentage | Sagaidāmais procents | Ожидаемый процент |
| `planner.field.share2` | Percentage in the second group | Procents otrajā grupā | Процент во второй группе |
| `planner.field.share.first` | Percentage in the first group | Procents pirmajā grupā | Процент в первой группе |
| `planner.field.gained` | % who change to “yes” | % cilvēku, kas maina uz “jā” | % тех, кто сменит ответ на «да» |
| `planner.field.lost` | % who change to “no” | % cilvēku, kas maina uz “nē” | % тех, кто сменит ответ на «нет» |
| `planner.field.sd.paired` | SD of the changes | Izmaiņu SD | SD изменений |
| `planner.field.sd.before` | SD before | SD pirms | SD до |
| `planner.field.sd2.after` | SD after | SD pēc | SD после |
| `planner.field.r.paired` | Correlation of the two measurements | Abu mērījumu korelācija | Корреляция двух измерений |
| `planner.field.sd.common` | SD within each group | SD katrā grupā | SD внутри каждой группы |
| `planner.hint.difference` | In the units of the measure, for example points. The sign does not matter. | Mērvienībās, piemēram, punktos. Zīmei nav nozīmes. | В единицах измерения, например в баллах. Знак не важен. |
| `planner.hint.sd` | From an earlier study with the same measure and similar people. | No agrāka pētījuma ar to pašu mērījumu un līdzīgiem cilvēkiem. | Из прежнего исследования с тем же измерением и похожими людьми. |
| `planner.hint.sd.paired` | The spread of the changes, not of the scores. Earlier studies often do not give it. | Izmaiņu izkliede, nevis rādītāju. Agrāki pētījumi to bieži nenorāda. | Разброс изменений, а не самих баллов. Прежние исследования часто его не приводят. |
| `planner.hint.d` | The difference divided by the standard deviation. 0 means no difference. | Starpība, dalīta ar standartnovirzi. 0 nozīmē, ka starpības nav. | Разность, делённая на стандартное отклонение. 0 — разности нет. |
| `planner.hint.dz` | The mean change divided by the SD of the changes. | Vidējā izmaiņa, dalīta ar izmaiņu SD. | Среднее изменение, делённое на SD изменений. |
| `planner.hint.r` | Between −1 and 1; 0 means no straight relation. | No −1 līdz 1; 0 nozīmē, ka taisnas sakarības nav. | От −1 до 1; 0 — прямолинейной связи нет. |
| `planner.hint.r.paired` | How strongly the first measurement goes with the second. The higher, the fewer people. | Cik cieši pirmais mērījums saistīts ar otro. Jo ciešāk, jo mazāk cilvēku vajag. | Насколько тесно первое измерение связано со вторым. Чем теснее, тем меньше людей нужно. |
| `planner.hint.f` | The SD of the group means divided by the SD within the groups. | Grupu vidējo SD, dalīta ar SD grupās. | SD средних групп, делённое на SD внутри групп. |
| `planner.hint.percent` | In per cent, from 0 to 100. | Procentos, no 0 līdz 100. | В процентах, от 0 до 100. |
| `planner.hint.gained` | Of all people. Those who answer the same twice do not count for the test. | No visiem cilvēkiem. Tie, kas abas reizes atbild vienādi, testā nav svarīgi. | От всех людей. Те, кто дважды отвечает одинаково, для критерия не важны. |
| `planner.settings` | The test and the study | Tests un pētījums | Критерий и исследование |
| `planner.settings.width` | The interval and the study | Intervāls un pētījums | Интервал и исследование |
| `planner.field.alpha` | Level of significance (α) | Nozīmības līmenis (α) | Уровень значимости (α) |
| `planner.hint.alpha` | The risk of finding an effect that is not there. With several primary tests divide it by their number. | Risks atklāt efektu, kura nav. Ja primāro testu ir vairāki, daliet to ar testu skaitu. | Риск найти эффект, которого нет. При нескольких основных проверках разделите его на их число. |
| `planner.field.power` | Power, % | Jauda, % | Мощность, % |
| `planner.hint.power` | The chance of finding the effect if it is as large as assumed. 80 is common, not a law: with it one study in five misses the effect. | Iespēja atklāt efektu, ja tas ir tik liels, kā pieņemts. 80 ir ierasts, nevis likums: tad viens pētījums no pieciem efektu palaiž garām. | Шанс найти эффект, если он таков, как предположено. 80 — обычай, а не закон: при ней одно исследование из пяти эффект пропустит. |
| `planner.field.side` | Hypothesis | Hipotēze | Гипотеза |
| `planner.side.two-sided` | two-sided | divpusēja | двусторонняя |
| `planner.side.one-sided` | one-sided, in the expected direction | vienpusēja, sagaidāmajā virzienā | односторонняя, в ожидаемую сторону |
| `planner.field.ratio` | People in the second group for each one in the first | Cilvēki otrajā grupā uz katru pirmajā | Людей во второй группе на одного в первой |
| `planner.hint.ratio` | 1 means equal groups, which need the fewest people. | 1 nozīmē vienādas grupas, un tām vajag vismazāk cilvēku. | 1 — равные группы, им нужно меньше всего людей. |
| `planner.field.groups` | Number of groups | Grupu skaits | Число групп |
| `planner.field.test` | Test | Tests | Критерий |
| `planner.test.fisher` | Fisher’s exact test | Fišera eksaktais tests | точный критерий Фишера |
| `planner.test.z` | z test (χ² without correction) | z tests (χ² bez korekcijas) | z-критерий (χ² без поправки) |
| `planner.field.dropout` | People without usable data, % | Cilvēki bez derīgiem datiem, % | Люди без пригодных данных, % |
| `planner.hint.dropout` | Those who will not answer, drop out or have to be left out. It raises the number to recruit, not the number to analyse. | Tie, kas neatbildēs, atkritīs vai būs jāizslēdz. Tas palielina piesaistāmo, nevis analizējamo cilvēku skaitu. | Те, кто не ответит, выбудет или будет исключён. Это повышает число набираемых, а не анализируемых людей. |
| `planner.field.level` | Confidence level | Ticamības līmenis | Уровень доверия |
| `planner.field.width` | Widest acceptable distance to each side | Lielākais pieļaujamais attālums uz katru pusi | Наибольшее допустимое расстояние в каждую сторону |
| `planner.hint.width` | Half of the interval. With 2 an estimate of 10 gets an interval from about 8 to 12. | Puse intervāla. Ja tas ir 2, novērtējumam 10 intervāls ir apmēram no 8 līdz 12. | Половина интервала. При 2 оценка 10 получит интервал примерно от 8 до 12. |
| `planner.hint.width.percent` | Half of the interval, in percentage points. | Puse intervāla procentpunktos. | Половина интервала в процентных пунктах. |
| `planner.hint.width.d` | Half of the interval, in standard deviations. | Puse intervāla standartnovirzēs. | Половина интервала в стандартных отклонениях. |
| `planner.field.n` | People you can analyse | Cik cilvēku varēsiet analizēt | Сколько людей войдёт в анализ |
| `planner.field.n.group` | People to analyse in the first group | Analizējamie cilvēki pirmajā grupā | Людей для анализа в первой группе |
| `planner.field.n.groups` | People to analyse in each group | Analizējamie cilvēki katrā grupā | Людей для анализа в каждой группе |
| `planner.calculate` | Calculate | Aprēķināt | Рассчитать |
| `planner.calculating` | Calculating … | Aprēķina … | Расчёт… |
| `planner.outdated` | You changed something. The answer below belongs to the earlier values: calculate again. | Jūs kaut ko mainījāt. Atbilde zemāk ir par agrākajām vērtībām: aprēķiniet vēlreiz. | Вы что-то изменили. Ответ ниже относится к прежним значениям: рассчитайте снова. |
| `planner.waiting` | The answer appears here. Fill in what you assume and press Calculate. | Atbilde parādīsies šeit. Ierakstiet savus pieņēmumus un spiediet “Aprēķināt”. | Ответ появится здесь. Введите свои предположения и нажмите «Рассчитать». |
| `planner.problem.missing` | Fill in this value. | Ierakstiet šo vērtību. | Введите это значение. |
| `planner.problem.number` | This is not a number. | Tas nav skaitlis. | Это не число. |
| `planner.problem.range` | Enter a value from {low} to {high}. | Ierakstiet vērtību no {low} līdz {high}. | Введите значение от {low} до {high}. |
| `planner.problem.zero` | With 0 there is no effect to look for. | Ja tas ir 0, nav efekta, ko meklēt. | При 0 нет эффекта, который можно искать. |
| `planner.problem.same` | Both values are the same: there is no effect to look for. | Abas vērtības ir vienādas: nav efekta, ko meklēt. | Значения одинаковы: нет эффекта, который можно искать. |
| `planner.problem.sum` | Together the two shares are more than 100%. | Kopā abas daļas pārsniedz 100%. | Вместе две доли больше 100%. |
| `planner.problem.means` | {groups} groups need {groups} means; there are {given}. | Grupu skaits ir {groups}, bet vidējo – {given}. | Групп {groups}, а средних {given}. |
| `planner.problem.too_many` | So small an effect needs more than {most} people in a group. The program does not plan that far. | Tik mazam efektam vajag vairāk nekā {most} cilvēku grupā. Tik tālu programma neplāno. | Такому малому эффекту нужно больше {most} человек в группе. Так далеко программа не планирует. |
| `planner.problem.too_many.fisher` | Counting every table takes too long beyond {most} people in a group. Choose the z test: with so many people both give nearly the same. | Vairāk nekā {most} cilvēkiem grupā visu tabulu skaitīšana aizņem pārāk ilgu laiku. Izvēlieties z testu: pie tik daudziem cilvēkiem abi dod gandrīz to pašu. | Больше {most} человек в группе перебирать все таблицы слишком долго. Выберите z-критерий: при стольких людях оба дают почти одно и то же. |
| `planner.problem.calculation` | For these values the calculation gives no reliable number. | Šīm vērtībām aprēķins nedod uzticamu skaitli. | Для этих значений расчёт не даёт надёжного числа. |
| `planner.problem.question` | The program has no plan for precision for this design. | Šādam plānojumam programma precizitāti neplāno. | Для такого плана программа точность не планирует. |
| `planner.problem.other` | Check this value. | Pārbaudiet šo vērtību. | Проверьте это значение. |
| `planner.answer` | The answer | Atbilde | Ответ |
| `planner.needed` | People to analyse | Analizējamo cilvēku skaits | Людей для анализа |
| `planner.recruit` | People to recruit | Piesaistāmo cilvēku skaits | Набрать людей |
| `planner.smallest` | Smallest effect found with a power of {goal}% | Mazākais efekts, ko atklāj ar jaudu {goal}% | Наименьший эффект, который находится с мощностью {goal}% |
| `planner.smallest.none` | With so few people no effect of this kind reaches a power of {goal}%. | Ar tik maz cilvēkiem neviens šāds efekts nesasniedz jaudu {goal}%. | С таким малым числом людей никакой такой эффект не достигает мощности {goal}%. |
| `planner.people.one` | {n} | {n} | {n} |
| `planner.people.equal` | {n} in each of {k} groups, {total} in all | {n} katrā no {k} grupām, kopā {total} | {n} в каждой из {k} групп, всего {total} |
| `planner.people.two` | {n} in the first group and {n2} in the second, {total} in all | {n} pirmajā grupā un {n2} otrajā, kopā {total} | {n} в первой группе и {n2} во второй, всего {total} |
| `planner.found` | Assumed: {effect}. If that is right, {test} at α = {alpha} finds it in {power}% of such studies. | Pieņēmums: {effect}. Ja tas ir pareizs, {test} pie α = {alpha} šādu efektu atklāj {power}% pētījumu. | Предположение: {effect}. Если оно верно, {test} при α = {alpha} находит такой эффект в {power}% исследований. |
| `planner.detects` | With these people {test} at α = {alpha} finds an effect of this size in {goal}% of studies; smaller ones less often. | Ar šiem cilvēkiem {test} pie α = {alpha} šāda lieluma efektu atklāj {goal}% pētījumu; mazākus retāk. | С этими людьми {test} при α = {alpha} находит эффект такой величины в {goal}% исследований, меньшие — реже. |
| `planner.expected` | Expected: {effect}. Such an effect would be found in {power}% of these studies. | Sagaidāmais efekts: {effect}. To atklātu {power}% šādu pētījumu. | Ожидаемый эффект: {effect}. Он нашёлся бы в {power}% таких исследований. |
| `planner.width.found` | The {level}% confidence interval of {estimate} is then expected to reach {width} to each side. | Tad sagaidāms, ka {level}% ticamības intervāls {estimate} sniegsies {width} uz katru pusi. | Тогда ожидается, что {level}% доверительный интервал для {estimate} протянется на {width} в каждую сторону. |
| `planner.width.likely` | The spread of a sample varies: in about {likely}% of studies the interval is no wider than you asked for. | Izlases izkliede mainās: apmēram {likely}% pētījumu intervāls nav platāks, nekā prasījāt. | Разброс выборки меняется: примерно в {likely}% исследований интервал не шире, чем вы просили. |
| `planner.recruit.why` | More people are recruited than analysed, because {dropout}% are expected to give no usable data. | Piesaista vairāk cilvēku, nekā analizē, jo sagaidāms, ka {dropout}% cilvēku nebūs derīgu datu. | Набирают больше людей, чем анализируют: ожидается, что у {dropout}% не будет пригодных данных. |
| `planner.effect.one_mean.raw` | a difference of {difference} from the known value (SD {sd}, d = {size}) | starpība {difference} no zināmās vērtības (SD {sd}, d = {size}) | отличие на {difference} от известного значения (SD {sd}, d = {size}) |
| `planner.effect.one_mean.d` | a difference of d = {size} from the known value | starpība d = {size} no zināmās vērtības | отличие d = {size} от известного значения |
| `planner.effect.two_means.raw` | a difference of {difference} between the means (SD {sd}, d = {size}) | vidējo starpība {difference} (SD {sd}, d = {size}) | разность средних {difference} (SD {sd}, d = {size}) |
| `planner.effect.two_means.sds` | a difference of {difference} between the means (SD {sd} and {sd2}, d = {size}) | vidējo starpība {difference} (SD {sd} un {sd2}, d = {size}) | разность средних {difference} (SD {sd} и {sd2}, d = {size}) |
| `planner.effect.two_means.d` | a difference of d = {size} between the means | vidējo starpība d = {size} | разность средних d = {size} |
| `planner.effect.paired_means.raw` | a mean change of {difference} (SD of the changes {unit}, dz = {size}) | vidējā izmaiņa {difference} (izmaiņu SD {unit}, dz = {size}) | среднее изменение на {difference} (SD изменений {unit}, dz = {size}) |
| `planner.effect.paired_means.d` | a mean change of dz = {size} | vidējā izmaiņa dz = {size} | среднее изменение dz = {size} |
| `planner.effect.correlation` | a correlation of r = {size} | korelācija r = {size} | корреляция r = {size} |
| `planner.effect.anova.means` | differences between {k} groups with the means {means} (SD {sd}, f = {size}) | atšķirības starp {k} grupām ar vidējiem {means} (SD {sd}, f = {size}) | различия между {k} группами со средними {means} (SD {sd}, f = {size}) |
| `planner.effect.anova.f` | differences between {k} groups of f = {size} (η² = {eta2}) | atšķirības starp {k} grupām f = {size} (η² = {eta2}) | различия между {k} группами f = {size} (η² = {eta2}) |
| `planner.effect.one_proportion` | a share of {share}% against the known {reference}% | daļa {share}% pret zināmajiem {reference}% | доля {share}% против известной {reference}% |
| `planner.effect.two_proportions` | a difference between {share}% and {share2}% | starpība starp {share}% un {share2}% | разность между {share}% и {share2}% |
| `planner.effect.paired_proportions` | a change of the share when {gained}% change to “yes” and {lost}% to “no” | daļas izmaiņa, ja {gained}% maina uz “jā” un {lost}% uz “nē” | изменение доли, если {gained}% сменят ответ на «да», а {lost}% — на «нет» |
| `planner.estimate.one_mean` | the mean | vidējam | среднего |
| `planner.estimate.two_means` | the difference of the means | vidējo starpībai | разности средних |
| `planner.estimate.paired_means` | the mean change | vidējai izmaiņai | среднего изменения |
| `planner.estimate.correlation` | a correlation of r = {r} | korelācijai r = {r} | корреляции r = {r} |
| `planner.estimate.one_proportion` | a share of {share}% | daļai {share}% | доли {share}% |
| `planner.estimate.two_proportions` | the difference between {share}% and {share2}% | starpībai starp {share}% un {share2}% | разности между {share}% и {share2}% |
| `planner.points` | {width} percentage points | {width} procentpunktus | {width} п. п. |
| `planner.sds` | {width} SD | {width} SD | {width} SD |
| `planner.or_less` | {value}% or less | {value}% vai mazāk | {value}% или меньше |
| `planner.or_more` | {value}% or more | {value}% vai vairāk | {value}% или больше |
| `planner.against` | {effect} (against {given}%) | {effect} (pret {given}%) | {effect} (против {given}%) |
| `planner.in_units` | {effect} ({value} in the units of the measure) | {effect} (mērvienībās {value}) | {effect} (в единицах измерения {value}) |
| `planner.testname.one_mean` | a {side} one-sample t test | {side} vienas izlases t tests | {side} одновыборочный t-критерий |
| `planner.testname.two_means` | a {side} Welch’s t test | {side} Velča t tests | {side} t-критерий Уэлча |
| `planner.testname.paired_means` | a {side} paired t test | {side} pāru t tests | {side} парный t-критерий |
| `planner.testname.correlation` | a {side} test of Pearson’s r | {side} Pīrsona r tests | {side} проверка r Пирсона |
| `planner.testname.anova` | one-way ANOVA | vienfaktora ANOVA | однофакторный ANOVA |
| `planner.testname.one_proportion` | a {side} exact binomial test | {side} eksaktais binomiālais tests | {side} точный биномиальный критерий |
| `planner.testname.two_proportions.fisher` | a {side} Fisher’s exact test | {side} Fišera eksaktais tests | {side} точный критерий Фишера |
| `planner.testname.two_proportions.z` | a {side} z test of two proportions | {side} divu daļu z tests | {side} z-критерий для двух долей |
| `planner.testname.paired_proportions` | a {side} exact McNemar test | {side} eksaktais Maknemara tests | {side} точный критерий Мак-Немара |
| `planner.sided.two-sided` | two-sided | divpusējs | двусторонний |
| `planner.sided.one-sided` | one-sided | vienpusējs | односторонний |
| `planner.sided.two-sided.f` | two-sided | divpusējs | двусторонняя |
| `planner.sided.one-sided.f` | one-sided | vienpusējs | односторонняя |
| `planner.note.method.one_mean` | Method: non-central t distribution; normally distributed values are assumed. | Metode: necentrālais t sadalījums; pieņem normāli sadalītas vērtības. | Метод: нецентральное распределение t; предполагаются нормально распределённые значения. |
| `planner.note.method.two_means` | Method: non-central t distribution with the degrees of freedom of Welch’s test at the assumed spreads; normally distributed values are assumed. | Metode: necentrālais t sadalījums ar Velča testa brīvības pakāpēm pie pieņemtajām izkliedēm; pieņem normāli sadalītas vērtības. | Метод: нецентральное распределение t со степенями свободы критерия Уэлча при предположенных разбросах; предполагаются нормально распределённые значения. |
| `planner.note.method.paired_means` | Method: non-central t distribution of the changes; normally distributed changes are assumed. | Metode: izmaiņu necentrālais t sadalījums; pieņem normāli sadalītas izmaiņas. | Метод: нецентральное распределение t для изменений; предполагаются нормально распределённые изменения. |
| `planner.note.method.correlation` | Method: exact distribution of Pearson’s r in a bivariate normal population. For Spearman’s ρ the program calculates no sample size. | Metode: precīzs Pīrsona r sadalījums divdimensiju normālā populācijā. Spīrmena ρ izlases lielumu programma nerēķina. | Метод: точное распределение r Пирсона в двумерной нормальной популяции. Для ρ Спирмена объём выборки программа не рассчитывает. |
| `planner.note.method.anova` | Method: non-central F distribution of the one-way ANOVA. | Metode: vienfaktora ANOVA necentrālais F sadalījums. | Метод: нецентральное распределение F однофакторного ANOVA. |
| `planner.note.method.one_proportion` | Method: the exact binomial test on every possible sample. | Metode: eksaktais binomiālais tests katrai iespējamai izlasei. | Метод: точный биномиальный критерий на каждой возможной выборке. |
| `planner.note.method.two_proportions.fisher` | Method: Fisher’s exact test on every possible table. | Metode: Fišera eksaktais tests katrai iespējamai tabulai. | Метод: точный критерий Фишера на каждой возможной таблице. |
| `planner.note.method.two_proportions.z` | Method: normal approximation of the z test with the pooled share. | Metode: z testa normālais tuvinājums ar apvienoto daļu. | Метод: нормальное приближение z-критерия с объединённой долей. |
| `planner.note.method.paired_proportions` | Method: McNemar’s exact test over every possible number of changes. | Metode: Maknemara eksaktais tests katram iespējamam izmaiņu skaitam. | Метод: точный критерий Мак-Немара для каждого возможного числа смен. |
| `planner.note.method.one_mean.width` | Method: the t interval of the mean with the assumed SD. | Metode: vidējā t intervāls ar pieņemto SD. | Метод: t-интервал среднего с предположенным SD. |
| `planner.note.method.two_means.width` | Method: Welch’s interval of the difference with the assumed SD. | Metode: Velča starpības intervāls ar pieņemto SD. | Метод: интервал разности по Уэлчу с предположенным SD. |
| `planner.note.method.paired_means.width` | Method: the t interval of the mean change with the assumed SD of the changes. | Metode: vidējās izmaiņas t intervāls ar pieņemto izmaiņu SD. | Метод: t-интервал среднего изменения с предположенным SD изменений. |
| `planner.note.method.correlation.width` | Method: Fisher’s z interval. It is not symmetrical; half of its whole length is meant. | Metode: Fišera z intervāls. Tas nav simetrisks; domāta puse no visa tā garuma. | Метод: интервал по z Фишера. Он не симметричен; имеется в виду половина всей его длины. |
| `planner.note.method.one_proportion.width` | Method: Wilson’s interval at the expected percentage. 50% needs the most people. | Metode: Vilsona intervāls pie sagaidāmā procenta. Visvairāk cilvēku vajag pie 50%. | Метод: интервал Уилсона при ожидаемом проценте. Больше всего людей нужно при 50%. |
| `planner.note.method.two_proportions.width` | Method: Newcombe’s interval at the expected percentages. | Metode: Ņūkomba intervāls pie sagaidāmajiem procentiem. | Метод: интервал Ньюкомба при ожидаемых процентах. |
| `planner.note.steps` | With an exact test the power goes up and down a little as people are added. This is the size from which on it stays at the goal. | Eksaktam testam, pievienojot cilvēkus, jauda nedaudz svārstās. Šis ir lielums, no kura tā paliek pie mērķa. | У точного критерия мощность при добавлении людей немного колеблется. Это объём, начиная с которого она держится на цели. |
| `planner.note.one_sided` | A one-sided test finds nothing in the other direction, however large it is. It has to be chosen with the hypothesis, before the data. | Vienpusējs tests otrā virzienā neatklāj neko, lai cik liels tas būtu. Tas jāizvēlas kopā ar hipotēzi, pirms datiem. | Односторонний критерий в другую сторону не находит ничего, как бы велико оно ни было. Его выбирают вместе с гипотезой, до данных. |
| `planner.note.spreads` | The two spreads differ. d uses the root of their mean variance. | Abas izkliedes atšķiras. d izmanto kvadrātsakni no vidējās dispersijas. | Разбросы различаются. d использует корень из средней дисперсии. |
| `planner.note.anova_equal` | Equal groups and equal spreads are assumed. This is the power of the overall test; comparisons between single groups need more people. | Pieņem vienādas grupas un vienādu izkliedi. Tā ir kopējā testa jauda; atsevišķu grupu salīdzinājumiem vajag vairāk cilvēku. | Предполагаются равные группы и одинаковый разброс. Это мощность общего критерия; сравнениям отдельных групп нужно больше людей. |
| `planner.note.z_small` | Fewer than 5 people are expected in one of the cells: the z test is a poor approximation here. Choose Fisher’s exact test. | Vienā šūnā sagaidāmi mazāk nekā 5 cilvēki: z tests šeit ir slikts tuvinājums. Izvēlieties Fišera eksakto testu. | В одной из ячеек ожидается меньше 5 человек: z-критерий здесь плохое приближение. Выберите точный критерий Фишера. |
| `planner.note.width_spread` | The width of the interval depends on the spread of your sample, which is not known yet. | Intervāla platums ir atkarīgs no jūsu izlases izkliedes, kas vēl nav zināma. | Ширина интервала зависит от разброса вашей выборки, который ещё не известен. |
| `planner.note.tiny` | With so few people assumptions cannot be checked, and one unusual person can decide the result. | Ar tik maz cilvēkiem pieņēmumus nevar pārbaudīt, un rezultātu var izšķirt viens neparasts cilvēks. | При столь малом числе людей допущения нельзя проверить, и результат может решить один необычный человек. |
| `planner.note.no_dropout` | No loss of people is planned for. In most studies some answers are missing. | Cilvēku atbirums nav ieplānots. Lielākajā daļā pētījumu dažu atbilžu trūkst. | Потери людей не запланированы. В большинстве исследований часть ответов отсутствует. |
| `planner.promise` | This is no promise. The number is as good as the assumptions, and it makes neither a result significant nor a study good. | Tas nav solījums. Skaitlis ir tik labs, cik labi ir pieņēmumi, un tas nepadara ne rezultātu nozīmīgu, ne pētījumu labu. | Это не обещание. Число настолько хорошо, насколько хороши предположения, и не делает ни результат значимым, ни исследование хорошим. |
| `planner.after` | After the study do not calculate the power from the effect you found: it only repeats p. Report the confidence interval. | Pēc pētījuma nerēķiniet jaudu no atrastā efekta: tā tikai atkārto p. Norādiet ticamības intervālu. | После исследования не рассчитывайте мощность по найденному эффекту: она лишь повторяет p. Приводите доверительный интервал. |
| `planner.whatif` | If the true effect is smaller | Ja patiesais efekts ir mazāks | Если истинный эффект меньше |
| `planner.whatif.effect` | True effect | Patiesais efekts | Истинный эффект |
| `planner.whatif.power` | Power with the people planned, % | Jauda ar plānotajiem cilvēkiem, % | Мощность с запланированными людьми, % |
| `planner.whatif.people` | People needed in all | Vajadzīgais cilvēku skaits kopā | Нужно людей всего |
| `planner.chart.x` | People to analyse, in all | Analizējamo cilvēku skaits kopā | Людей для анализа, всего |
| `planner.chart.y` | Power, % | Jauda, % | Мощность, % |
| `planner.chart.goal` | Goal | Mērķis | Цель |
| `planner.chart.here` | Planned | Plānots | План |
| `planner.chart.title` | Power by the number of people | Jauda atkarībā no cilvēku skaita | Мощность в зависимости от числа людей |
| `planner.chart.note` | The point is the plan. The other lines are for effects that are 20% and 40% smaller than assumed. | Punkts ir plāns. Pārējās līnijas ir par efektiem, kas par 20% un 40% mazāki, nekā pieņemts. | Точка — план. Остальные линии — для эффектов на 20% и 40% меньше предположенного. |
| `planner.chart.alt` | Power by the number of people for {count} effects. For the assumed effect, {effect}, {total} people give {power}%. | Jauda atkarībā no cilvēku skaita {count} efektiem. Pieņemtajam efektam – {effect} – {total} cilvēki dod {power}%. | Мощность в зависимости от числа людей для {count} эффектов. Для предположенного эффекта — {effect} — {total} человек дают {power}%. |
| `planner.minimum` | A minimum of your requirements | Jūsu prasību minimums | Минимум ваших требований |
| `planner.minimum.group` | {name} asks for at least {n} people in each group. | {name} prasa vismaz {n} cilvēkus katrā grupā. | {name} требует не меньше {n} человек в каждой группе. |
| `planner.minimum.pairs` | {name} asks for at least {n} people for a correlation. | {name} korelācijai prasa vismaz {n} cilvēkus. | {name} требует для корреляции не меньше {n} человек. |
| `planner.minimum.whole` | {name} asks for at least {n} people in the whole sample. | {name} prasa vismaz {n} cilvēkus visā izlasē. | {name} требует не меньше {n} человек во всей выборке. |
| `planner.minimum.body` | This is a rule, not a calculation: it knows nothing of the effect you look for. The calculation knows nothing of the rule. Neither replaces the other; you decide and say why. | Tas ir noteikums, nevis aprēķins: par efektu, ko meklējat, tas neko nezina. Aprēķins neko nezina par noteikumu. Viens otru neaizstāj; lēmums un tā pamatojums ir jūsu. | Это правило, а не расчёт: об искомом эффекте оно ничего не знает. Расчёт ничего не знает о правиле. Одно не заменяет другого; решаете и объясняете вы. |
| `planner.record` | Your decision | Jūsu lēmums | Ваше решение |
| `planner.record.body` | A plan is only worth something with its reasons. They are saved with the numbers and can go into the report. | Plāns ir kaut ko vērts tikai kopā ar pamatojumu. To saglabā kopā ar skaitļiem, un to var iekļaut atskaitē. | План чего-то стоит только вместе с обоснованием. Оно сохраняется вместе с числами и может войти в отчёт. |
| `planner.source` | The assumption comes from | Pieņēmuma avots ir | Предположение взято из |
| `planner.source.study` | earlier studies or a review | agrāki pētījumi vai pārskats | прежних исследований или обзора |
| `planner.source.smallest` | the smallest effect that would matter | mazākais efekts, kas būtu svarīgs | наименьшего эффекта, который был бы важен |
| `planner.source.pilot` | a pilot study | izmēģinājuma pētījums | пробного исследования |
| `planner.source.convention` | a convention, such as Cohen’s words | vispārpieņemta vērtība, piemēram, Koena vārdi | общепринятой величины, например слов Коэна |
| `planner.source.other` | something else | cits avots | другого источника |
| `planner.source.text` | Which one, and why it fits your study | Kurš tieši un kāpēc tas der jūsu pētījumam | Какого именно и почему он подходит вашему исследованию |
| `planner.source.note.study` | Published effects tend to be too large, because small ones are published less often. Many researchers plan with a smaller effect than the one they read. | Publicētie efekti mēdz būt par lielu, jo mazus publicē retāk. Daudzi pētnieki plāno ar mazāku efektu, nekā izlasījuši. | Опубликованные эффекты обычно завышены: малые публикуют реже. Многие исследователи планируют с меньшим эффектом, чем прочитали. |
| `planner.source.note.pilot` | The effect of a small pilot study is very uncertain. It serves to test the procedure and to estimate the spread, hardly to estimate the effect. | Neliela izmēģinājuma pētījuma efekts ir ļoti nedrošs. Tas noder norises pārbaudei un izkliedes novērtēšanai, bet maz efekta novērtēšanai. | Эффект малого пробного исследования очень ненадёжен. Оно годится, чтобы проверить процедуру и оценить разброс, но вряд ли — чтобы оценить эффект. |
| `planner.source.note.convention` | A conventional value knows nothing of your question. Say why it would matter here. | Vispārpieņemta vērtība par jūsu jautājumu neko nezina. Pasakiet, kāpēc tā šeit būtu svarīga. | Общепринятая величина ничего не знает о вашем вопросе. Скажите, почему она важна здесь. |
| `planner.decided` | People you plan to recruit, in all | Cik cilvēku kopā plānojat piesaistīt | Сколько людей всего вы планируете набрать |
| `planner.reason` | Why this number | Kāpēc šis skaitlis | Почему это число |
| `planner.reason.hint` | For example: the calculated number, or fewer because only so many can be reached. | Piemēram: aprēķinātais skaits vai mazāk, jo vairāk nevar sasniegt. | Например: рассчитанное число или меньше, потому что больше не набрать. |
| `planner.hypothesis` | Belongs to | Attiecas uz | Относится к |
| `planner.hypothesis.none` | the study as a whole | pētījumu kopumā | исследованию в целом |
| `planner.save` | Save to the project | Saglabāt projektā | Сохранить в проекте |
| `planner.word` | Word file | Word fails | Файл Word |
| `planner.word.title` | Save the sample plan as a Word file | Saglabāt izlases plānu kā Word failu | Сохранить план выборки как файл Word |
| `planner.word.saved` | Saved: {path} | Saglabāts: {path} | Сохранено: {path} |
| `planner.no_project` | Without a project the plan can be saved as a Word file. Open or create a project to keep it with the study. | Bez projekta plānu var saglabāt kā Word failu. Lai to glabātu kopā ar pētījumu, atveriet vai izveidojiet projektu. | Без проекта план можно сохранить как файл Word. Чтобы хранить его вместе с исследованием, откройте или создайте проект. |
| `planner.saved` | The plan was saved to the project. | Plāns saglabāts projektā. | План сохранён в проекте. |
| `planner.need_reason` | Say where the assumption comes from and why you chose this number of people. | Norādiet, no kurienes ir pieņēmums un kāpēc izvēlējāties šādu cilvēku skaitu. | Укажите, откуда предположение и почему вы выбрали такое число людей. |
| `planner.records` | Sample size | Izlases lielums | Объём выборки |
| `planner.records.none` | No sample size is planned yet. It is decided before the data are collected. | Izlases lielums vēl nav plānots. Par to izlemj, pirms vāc datus. | Объём выборки ещё не запланирован. Его определяют до сбора данных. |
| `planner.records.line` | Planned: {people} people. {design} | Plānots cilvēku skaits: {people}. {design} | Запланировано людей: {people}. {design} |
| `planner.records.open` | Open | Atvērt | Открыть |
| `planner.records.withdraw` | Withdraw | Atsaukt | Отозвать |
| `planner.records.withdraw.hint` | The plan leaves the report. The history of the project keeps it. | Plāns vairs nebūs atskaitē. Projekta vēsturē tas paliks. | План уйдёт из отчёта. В истории проекта он останется. |
| `planner.record.late` | Saved when the project already had results of tests ({count}). It is no plan from before the study, and the report says so. | Saglabāts, kad projektā jau bija testu rezultāti ({count}). Tas nav plāns no laika pirms pētījuma, un atskaite to pasaka. | Сохранено, когда в проекте уже были результаты проверок ({count}). Это не план до исследования, и отчёт об этом говорит. |
| `check.fewer_people` | {n} people were analysed, {goal} were planned. An effect as large as the assumed one was less likely to be found than intended; the interval shows what stays possible. | Analizēts mazāk cilvēku, nekā plānots: {n}, nevis {goal}. Tik lielu efektu, kāds pieņemts, atklāt bija mazāk iespējams, nekā iecerēts; intervāls parāda, kas paliek iespējams. | Проанализировано меньше людей, чем планировалось: {n} вместо {goal}. Эффект предположенной величины было найти менее вероятно, чем задумано; что остаётся возможным, показывает интервал. |
| `check.people_reached` | At least as many people were analysed as planned ({n}, planned {goal}). | Analizēts ne mazāk cilvēku, kā plānots ({n}, plānots {goal}). | Проанализировано не меньше людей, чем планировалось ({n}, план {goal}). |
| `planner.report` | Sample size | Izlases lielums | Объём выборки |
| `planner.report.when` | Planned on {date}, before any test in the project. | Plānots {date}, pirms projektā bija kāds tests. | Запланировано {date}, до каких-либо проверок в проекте. |
| `planner.report.date` | Calculated on {date}. | Aprēķināts {date}. | Рассчитано {date}. |
| `planner.report.assumptions` | Assumptions of the calculation | Aprēķina pieņēmumi | Предположения расчёта |
| `planner.report.late` | Calculated on {date}, when the project already had {count} results of tests. It is not a plan made before the study. | Aprēķināts {date}, kad projektā jau bija testu rezultāti ({count}). Tas nav plāns, kas izstrādāts pirms pētījuma. | Рассчитано {date}, когда в проекте уже были результаты проверок ({count}). Это не план, составленный до исследования. |
| `planner.report.hypothesis` | For H{number}. | Hipotēzei H{number}. | Для H{number}. |
| `planner.report.source` | The assumption comes from {source}: {text} | Pieņēmuma avots: {source}. {text} | Предположение взято из {source}. {text} |
| `planner.report.decided` | Planned to recruit: {people} people. Reason: {reason} | Plānots piesaistīt cilvēkus: {people}. Pamatojums: {reason} | Планировалось набрать людей: {people}. Обоснование: {reason} |
| `planner.report.assumption` | Assumption | Pieņēmums | Предположение |
| `planner.report.value` | Value | Vērtība | Значение |
| `planner.report.software` | Calculated with {program} {version}; SciPy {scipy}. | Aprēķināts ar {program} {version}; SciPy {scipy}. | Рассчитано в {program} {version}; SciPy {scipy}. |

## Models with categories (D55C)

The pages of logistic regression with categorical predictors and of two-way ANOVA. The names of options and the sentences of the results are in `model_text.LABELS` and `model_phrases.py`. Six older Latvian texts said *prognozētājs* for a predictor; they say *prediktors* now, the word of the Handbook.

| Key | English | Latvian | Russian |
|---|---|---|---|
| `role.categorical_predictors` | Categorical predictors | Kategoriāli prediktori | Категориальные предикторы |
| `role.group_first` | First group variable | Pirmais grupu mainīgais | Первая группирующая переменная |
| `role.group_second` | Second group variable | Otrais grupu mainīgais | Вторая группирующая переменная |
| `role.group_second_optional` | Second group variable (optional): both together | Otrs grupu mainīgais (pēc izvēles): abi kopā | Вторая группирующая переменная (необязательно): обе вместе |
| `vars.role.second` | the second grouping variable | otrais grupu mainīgais | вторая группирующая переменная |
| `vars.role.categorical_predictors` | a categorical predictor | kategoriāls prediktors | категориальный предиктор |
| `why.logistic_model` | {outcome} has two categories, so the model explains how the odds of one of them change. Categories enter against a reference category that you choose. | {outcome} ir divas kategorijas, tāpēc modelis skaidro, kā mainās vienas kategorijas izredzes. Kategorijas tiek salīdzinātas ar atsauces kategoriju, ko izvēlaties jūs. | У {outcome} две категории, поэтому модель объясняет, как меняются шансы одной из них. Категории сравниваются с опорной категорией, которую выбираете вы. |
| `why.factorial` | Two grouping variables, {a} and {b}, are compared in one analysis. It also shows whether the difference by {a} depends on {b}. | Vienā analīzē tiek salīdzināti divi grupu mainīgie: {a} un {b}. Tā arī parāda, vai {a} atšķirība ir atkarīga no {b}. | Две группирующие переменные, {a} и {b}, сравниваются в одном анализе. Он показывает и то, зависит ли различие по {a} от {b}. |
| `alt.logistic_model` | The same model with a test of each predictor as a whole, room for more than five predictors and for an interaction. | Tas pats modelis ar katra prediktora kopējo testu; tajā var būt vairāk nekā pieci prediktori un mijiedarbība. | Та же модель с проверкой каждого предиктора в целом; в ней может быть больше пяти предикторов и взаимодействие. |
| `alt.factorial` | Two-way ANOVA: the means of every combination and the interaction of the two variables. | Divfaktoru ANOVA: katras kombinācijas vidējie un abu mainīgo mijiedarbība. | Двухфакторный ANOVA: средние каждого сочетания и взаимодействие двух переменных. |
| `block.reference` | Choose the reference category of {name}: the program does not choose it for you. | Izvēlieties mainīgā {name} atsauces kategoriju: programma to neizvēlas jūsu vietā. | Выберите опорную категорию переменной {name}: программа не выбирает её за вас. |
| `block.two_categories` | {name}: categories in the data: {count}. The outcome of this model needs exactly two: join or leave out categories first (Data → Prepare). | {name}: kategoriju skaits datos ir {count}. Šī modeļa rezultāta mainīgajam vajag tieši divas: vispirms apvienojiet vai izlaidiet kategorijas (Dati → Sagatavot). | {name}: категорий в данных — {count}. Зависимой переменной этой модели нужно ровно две: сначала объедините или исключите категории (Данные → Подготовить). |
| `block.group_count_factorial` | {name}: groups in the data: {count}. This comparison needs 2–6 for each variable. | {name}: grupu skaits datos ir {count}. Šim salīdzinājumam katram mainīgajam vajag 2–6. | {name}: групп в данных — {count}. Для этого сравнения каждой переменной нужно 2–6. |
| `block.factorial_one_outcome` | Two grouping variables work with one outcome at a time. Choose one outcome, or leave the second group variable empty. | Divi grupu mainīgie darbojas ar vienu rezultāta mainīgo. Izvēlieties vienu vai atstājiet otro grupu mainīgo tukšu. | Две группирующие переменные работают с одной зависимой переменной. Выберите одну или оставьте вторую группирующую переменную пустой. |
| `block.factorial_covariates` | Covariates together with two grouping variables are not supported here. Leave one of them empty, or use the linear model with categorical covariates. | Kovariāti kopā ar diviem grupu mainīgajiem šeit nav atbalstīti. Atstājiet vienu no tiem tukšu vai izmantojiet lineāro modeli ar kategoriāliem kovariātiem. | Ковариаты вместе с двумя группирующими переменными здесь не поддерживаются. Оставьте что-то одно или используйте линейную модель с категориальными ковариатами. |
| `block.factorial_outcome` | Two grouping variables need a quantitative outcome, and {name} is recorded as {level}. Compare one grouping variable at a time. | Diviem grupu mainīgajiem vajag kvantitatīvu rezultāta mainīgo, bet {name} ir {level}. Salīdziniet pa vienam grupu mainīgajam. | Двум группирующим переменным нужна количественная зависимая переменная, а {name} — {level}. Сравнивайте по одной группирующей переменной. |
| `option.event` | the event, that is, the category that the model explains | notikums, tas ir, kategorija, ko modelis skaidro | событие, то есть категория, которую объясняет модель |
| `option.event.hint` | An odds ratio above 1 means: this category is more frequent. | Izredžu attiecība virs 1 nozīmē: šī kategorija ir biežāka. | Отношение шансов больше 1 значит: эта категория встречается чаще. |
| `option.references` | the reference categories | atsauces kategorijas | опорные категории |
| `option.references.hint` | Every other category is compared with it. A frequent category with a clear meaning suits best, such as “no treatment”. | Ar to tiek salīdzināta katra cita kategorija. Vislabāk der bieža kategorija ar skaidru nozīmi, piemēram, “bez ārstēšanas”. | С ней сравнивается каждая другая категория. Лучше всего подходит частая категория с ясным смыслом, например «без лечения». |
| `option.reference_of` | {name}: reference category | {name}: atsauces kategorija | {name}: опорная категория |
| `option.adjusted_of` | the variable for the adjusted percentages | mainīgais koriģētajiem procentiem | переменная для скорректированных процентов |
| `option.adjusted_of.hint` | How frequent the event is in each category when the other predictors are alike, and which categories differ. | Cik bieži notikums sastopams katrā kategorijā, ja pārējie prediktori ir vienādi, un kuras kategorijas atšķiras. | Насколько часто событие встречается в каждой категории при одинаковых остальных предикторах и какие категории различаются. |
| `option.weights` | how the other categories are averaged | kā aprēķināt vidējo pa pārējām kategorijām | как усреднять остальные категории |
| `option.weights.hint` | The same weight answers a question about the categories themselves; the frequency in the data, a question about people like those in the sample. | Vienāds svars atbild uz jautājumu par pašām kategorijām; biežums datos – uz jautājumu par cilvēkiem, kādi ir izlasē. | Одинаковый вес отвечает на вопрос о самих категориях; частота в данных — на вопрос о людях, таких же, как в выборке. |
| `option.squares` | the sums of squares | kvadrātu summas | суммы квадратов |
| `option.squares.hint` | With the same number of people in every combination both give the same. Otherwise Type II suits a question without an expected interaction; Type III is what SPSS uses by default. | Ja katrā kombinācijā ir vienāds cilvēku skaits, abi dod vienu un to pašu. Citādi II tips der jautājumam, kurā mijiedarbība nav gaidāma; III tipu pēc noklusējuma lieto SPSS. | При одинаковом числе людей в каждом сочетании оба дают одно и то же. Иначе тип II подходит для вопроса, где взаимодействие не ожидается; тип III по умолчанию использует SPSS. |
| `option.focus` | the variable whose categories are compared | mainīgais, kura kategorijas salīdzina | переменная, категории которой сравниваются |

## A questionnaire as a file for participants (D56B)

### What a participant reads on the page

Please read these as somebody who knows neither the program nor statistics. The questionnaire's own words are never here. *{page}*, *{count}* and the like are numbers.

| Key | English | Latvian | Russian |
|---|---|---|---|
| `rp.ribbon.trial` | Trial version: please give invented answers only. | Izmēģinājuma versija: lūdzu, sniedziet tikai izdomātas atbildes. | Пробная версия: пожалуйста, указывайте только вымышленные ответы. |
| `rp.ribbon.preview` | Preview for the researcher. Nothing is saved. | Priekšskatījums pētniekam. Nekas netiek saglabāts. | Предпросмотр для исследователя. Ничего не сохраняется. |
| `rp.start.how` | How it works | Kā tas notiek | Как это устроено |
| `rp.start.offline` | You answer here, on this device. The page needs no internet and sends nothing. | Jūs atbildat šeit, šajā ierīcē. Lapai nevajag internetu, un tā neko nenosūta. | Вы отвечаете здесь, на этом устройстве. Странице не нужен интернет, и она ничего не отправляет. |
| `rp.start.sealed` | At the end your answers are encrypted and saved as a file. It opens only with the researcher's key. | Beigās jūsu atbildes tiek šifrētas un saglabātas failā. To var atvērt tikai ar pētnieka atslēgu. | В конце ваши ответы шифруются и сохраняются в файл. Открыть его можно только ключом исследователя. |
| `rp.start.back` | Nothing is sent by itself: you give this file back. The last page says how. | Nekas netiek nosūtīts pats: šo failu atdodat jūs. Kā to izdarīt, būs rakstīts pēdējā lapā. | Само ничего не отправляется: этот файл передаёте вы. Как это сделать, написано на последней странице. |
| `rp.start.keep` | If you close the page before the end, your answers are lost: the browser keeps nothing. | Ja aizvērsiet lapu pirms beigām, atbildes pazudīs: pārlūkprogramma neko neglabā. | Если закрыть страницу до конца, ответы пропадут: браузер ничего не хранит. |
| `rp.start.required` | Questions marked with * need an answer. | Uz jautājumiem ar * jāatbild obligāti. | На вопросы со звёздочкой * нужно ответить обязательно. |
| `rp.start.begin` | Begin | Sākt | Начать |
| `rp.page` | Page {page} of {pages} | {page}. lapa no {pages} | Страница {page} из {pages} |
| `rp.page_name` | Page {page} | {page}. lapa | Страница {page} |
| `rp.back` | Back | Atpakaļ | Назад |
| `rp.next` | Next | Tālāk | Далее |
| `rp.required` | needs an answer | obligāts jautājums | обязательный вопрос |
| `rp.yes` | Yes | Jā | Да |
| `rp.no` | No | Nē | Нет |
| `rp.clear` | Clear the answer | Noņemt atbildi | Убрать ответ |
| `rp.number` | A number, for example 12 or 12.5 | Skaitlis, piemēram, 12 vai 12,5 | Число, например 12 или 12,5 |
| `rp.minus` | Change the sign: plus or minus | Mainīt zīmi: plus vai mīnus | Сменить знак: плюс или минус |
| `rp.count` | {count} of {most} characters | {count} no {most} rakstzīmēm | {count} из {most} знаков |
| `rp.error.title` | Please look at these questions: | Lūdzu, pārskatiet šos jautājumus: | Пожалуйста, посмотрите на эти вопросы: |
| `rp.error.required` | Please answer this question. | Lūdzu, atbildiet uz šo jautājumu. | Пожалуйста, ответьте на этот вопрос. |
| `rp.error.option` | Please choose one of the answers. | Lūdzu, izvēlieties kādu no atbildēm. | Пожалуйста, выберите один из ответов. |
| `rp.error.number` | Please write a number with digits, for example 12 or 12.5. | Lūdzu, ierakstiet skaitli ar cipariem, piemēram, 12 vai 12,5. | Пожалуйста, напишите число цифрами, например 12 или 12,5. |
| `rp.error.thousands` | This number can be read in two ways. Please write 1250 if it is more than a thousand, or 1.25 if it is a little more than one. | Šo skaitli var saprast divējādi. Lūdzu, rakstiet 1250, ja tas ir lielāks par tūkstoti, vai 1,25, ja tas ir nedaudz lielāks par vienu. | Это число можно понять двояко. Пожалуйста, напишите 1250, если оно больше тысячи, или 1,25, если оно чуть больше единицы. |
| `rp.error.large` | This number is too large. | Šis skaitlis ir pārāk liels. | Это число слишком большое. |
| `rp.error.text` | This text is too long: {count} characters, and {most} fit. | Šis teksts ir pārāk garš: {count} rakstzīmes, bet vietas ir {most}. | Этот текст слишком длинный: {count} знаков, а помещается {most}. |
| `rp.error.date` | Please choose a complete date. | Lūdzu, izvēlieties pilnu datumu. | Пожалуйста, выберите полную дату. |
| `rp.error.consent` | The questionnaire goes on only if you agree. If you do not want to take part, close this page: nothing is saved. | Anketa turpinās tikai tad, ja piekrītat. Ja nevēlaties piedalīties, aizveriet šo lapu: nekas netiks saglabāts. | Анкета продолжается только с вашего согласия. Если вы не хотите участвовать, закройте эту страницу: ничего не сохранится. |
| `rp.review.title` | Check your answers | Pārbaudiet savas atbildes | Проверьте свои ответы |
| `rp.review.body` | You can still change everything. Once the file is saved, the answers in it cannot be changed. | Vēl visu var mainīt. Kad fails būs saglabāts, atbildes tajā vairs nevarēs mainīt. | Сейчас ещё всё можно изменить. Когда файл будет сохранён, ответы в нём изменить нельзя. |
| `rp.review.change` | Change | Mainīt | Изменить |
| `rp.review.none` | No answer | Nav atbildes | Нет ответа |
| `rp.review.return` | Back to the check | Atpakaļ pie pārbaudes | Вернуться к проверке |
| `rp.review.save` | Save my answers as a file | Saglabāt atbildes failā | Сохранить ответы в файл |
| `rp.saving` | Your answers are being encrypted… | Jūsu atbildes tiek šifrētas… | Ваши ответы шифруются… |
| `rp.failed` | The answers could not be encrypted, and no file was saved ({reason}). They are still on this page: please try again, or tell the researcher. | Atbildes neizdevās šifrēt, un fails nav saglabāts ({reason}). Tās joprojām ir šajā lapā: mēģiniet vēlreiz vai pastāstiet pētniekam. | Ответы не удалось зашифровать, файл не сохранён ({reason}). Они всё ещё на этой странице: попробуйте ещё раз или сообщите исследователю. |
| `rp.done.title` | One more step: give this file back | Vēl viens solis: atdodiet šo failu | Ещё один шаг: передайте этот файл |
| `rp.done.not_sent` | Your answers are in it, encrypted. This page has sent nothing: the researcher has your answers only when you have given back the file. | Tajā ir jūsu atbildes, šifrētas. Šī lapa neko nav nosūtījusi: pētnieks saņems jūsu atbildes tikai tad, kad būsiet atdevuši failu. | В нём ваши ответы, зашифрованные. Эта страница ничего не отправила: ответы попадут к исследователю, только когда вы передадите файл. |
| `rp.done.find` | Find the file on this device. It is usually among the downloads. If it is not there, use one of the ways below. | Atrodiet failu šajā ierīcē. Parasti tas ir lejupielāžu mapē. Ja tā tur nav, izmantojiet kādu no veidiem zemāk. | Найдите файл на этом устройстве. Обычно он лежит в загрузках. Если его там нет, воспользуйтесь одним из способов ниже. |
| `rp.done.back` | Give it back: | Atdodiet to: | Передайте его обратно: |
| `rp.done.back_none` | Send it to the person who gave you this questionnaire. | Nosūtiet to cilvēkam, kurš jums iedeva šo anketu. | Отправьте его человеку, который дал вам эту анкету. |
| `rp.done.close` | Then close this page. | Pēc tam aizveriet šo lapu. | После этого закройте эту страницу. |
| `rp.done.again` | Save the file again | Saglabāt failu vēlreiz | Сохранить файл ещё раз |
| `rp.done.saved` | Saved again. It is the same file. | Saglabāts vēlreiz. Tas ir tas pats fails. | Сохранено ещё раз. Это тот же файл. |
| `rp.done.share` | Send or share… | Nosūtīt vai kopīgot… | Отправить или поделиться… |
| `rp.done.share_failed` | Sending did not work here. Please send the saved file. | Šeit nosūtīt neizdevās. Lūdzu, nosūtiet saglabāto failu. | Отсюда отправить не получилось. Пожалуйста, отправьте сохранённый файл. |
| `rp.done.text` | No file was saved? Show the encrypted answers as text | Fails netika saglabāts? Parādīt šifrētās atbildes kā tekstu | Файл не сохранился? Показать зашифрованные ответы текстом |
| `rp.done.text_body` | Copy the whole text and send it in a message. Only the researcher's key opens it. | Nokopējiet visu tekstu un nosūtiet to ziņā. To atver tikai pētnieka atslēga. | Скопируйте весь текст и отправьте его сообщением. Открывает его только ключ исследователя. |
| `rp.done.copy` | Copy the text | Kopēt tekstu | Скопировать текст |
| `rp.done.copied` | The text is copied. | Teksts ir nokopēts. | Текст скопирован. |
| `rp.done.copy_failed` | Copying did not work. Please mark the text and copy it yourself. | Kopēt neizdevās. Lūdzu, iezīmējiet tekstu un nokopējiet to. | Скопировать не получилось. Пожалуйста, выделите текст и скопируйте его. |
| `rp.done.number` | Code of your answers: | Jūsu atbilžu kods: | Код ваших ответов: |
| `rp.done.number_body` | It is random and says nothing about you. Keep it if you may want to ask the researcher about your answers later. | Tas ir nejaušs un neko nestāsta par jums. Saglabājiet to, ja vēlāk gribēsiet pētniekam jautāt par savām atbildēm. | Он случайный и ничего о вас не говорит. Сохраните его, если позже захотите спросить исследователя о своих ответах. |
| `rp.preview.end` | Here the file with the answers would be saved | Šeit tiktu saglabāts fails ar atbildēm | Здесь сохранился бы файл с ответами |
| `rp.preview.end_body` | The preview makes no file. The participant would read here what to do with it: | Priekšskatījums failu neveido. Dalībnieks šeit izlasītu, ko ar to darīt: | Предпросмотр файла не создаёт. Участник прочитал бы здесь, что с ним делать: |
| `rp.nocrypto.title` | This browser cannot encrypt your answers | Šī pārlūkprogramma nevar šifrēt jūsu atbildes | Этот браузер не может зашифровать ваши ответы |
| `rp.nocrypto.body` | That is why the questionnaire does not begin here. Please save the file on a computer and open it in an up-to-date Chrome, Edge, Firefox or Safari. | Tāpēc anketa šeit nesākas. Lūdzu, saglabājiet failu datorā un atveriet to jaunākajā Chrome, Edge, Firefox vai Safari versijā. | Поэтому анкета здесь не начинается. Пожалуйста, сохраните файл на компьютере и откройте его в свежей версии Chrome, Edge, Firefox или Safari. |
| `rp.still.title` | The questionnaire has not started | Anketa nav sākusies | Анкета не запустилась |
| `rp.still.body` | You probably see a preview, for example in a mail program or among the files of a phone. A preview cannot run a questionnaire. Save the file, best on a computer, and open it in a browser: Chrome, Edge, Firefox or Safari. An iPhone or iPad usually shows only this preview: please use a computer. | Iespējams, redzat priekšskatījumu, piemēram, e-pasta programmā vai tālruņa failu sarakstā. Priekšskatījumā anketa nedarbojas. Saglabājiet failu, vislabāk datorā, un atveriet to pārlūkprogrammā: Chrome, Edge, Firefox vai Safari. iPhone un iPad parasti rāda tikai šo priekšskatījumu: lūdzu, izmantojiet datoru. | Скорее всего, вы видите предпросмотр, например в почтовой программе или в файлах телефона. В предпросмотре анкета не работает. Сохраните файл, лучше на компьютере, и откройте его в браузере: Chrome, Edge, Firefox или Safari. iPhone и iPad обычно показывают только этот предпросмотр: воспользуйтесь компьютером. |
| `rp.footer` | Made with SAYVIQ. Its makers do not receive your answers. | Izveidots ar SAYVIQ. Programmas veidotāji jūsu atbildes nesaņem. | Сделано в SAYVIQ. Создатели программы не получают ваши ответы. |

### What the researcher reads in the program

| Key | English | Latvian | Russian |
|---|---|---|---|
| `q.restored_on` | put back from the copy of its key on {date} | atjaunota no atslēgas kopijas {date} | возвращена по копии ключа {date} |
| `qcol.open` | Give out as a file… | Izsniegt kā failu… | Раздать файлом… |
| `qcol.open_tip` | Participants answer in a browser, without this program, and give an encrypted file back. Experimental. | Dalībnieki atbild pārlūkprogrammā, bez šīs programmas, un atdod šifrētu failu. Eksperimentāla iespēja. | Участники отвечают в браузере, без этой программы, и возвращают зашифрованный файл. Экспериментальная возможность. |
| `qcol.title` | Questionnaire as a file | Anketa kā fails | Анкета файлом |
| `qcol.back` | Back to the questionnaires | Atpakaļ pie anketām | Назад к анкетам |
| `qcol.experimental` | Experimental | Eksperimentāli | Экспериментально |
| `qcol.notice_title` | For trying out, with invented answers only | Izmēģināšanai, tikai ar izdomātām atbildēm | Для пробы, только с вымышленными ответами |
| `qcol.notice` | No independent security specialist has approved it yet, and no lawyer has looked at it. The page for participants says that it is a trial. This is no online survey: you pass the file on yourself, and every participant gives an encrypted file back. | Neatkarīgs drošības speciālists to vēl nav apstiprinājis, un jurists to nav skatījis. Dalībnieku lapā ir teikts, ka tas ir izmēģinājums. Tā nav tiešsaistes aptauja: failu dalībniekiem nododat jūs, un katrs dalībnieks atdod šifrētu failu. | Независимый специалист по безопасности это ещё не одобрил, и юрист этого не видел. На странице для участников сказано, что это проба. Это не онлайн-опрос: файл вы передаёте сами, а каждый участник возвращает зашифрованный файл. |
| `qcol.how` | {here} typed here, {files} from files | šeit ievadītas: {here}, no failiem: {files} | внесено здесь: {here}, из файлов: {files} |
| `qcol.fact.questionnaire` | Questionnaire | Anketa | Анкета |
| `qcol.fact.version` | Version | Versija | Версия |
| `qcol.fact.responses` | Responses | Atbildes | Ответы |
| `qcol.key` | Your key | Jūsu atslēga | Ваш ключ |
| `qcol.key.body` | Answers are encrypted on the participant's device, and only your key opens them. So the key comes first. It stays on this computer. A copy in a file with a password brings it back if the computer is lost. | Atbildes tiek šifrētas dalībnieka ierīcē, un tās atver tikai jūsu atslēga. Tāpēc vispirms vajag atslēgu. Tā paliek šajā datorā. Kopija failā ar paroli to atjauno, ja dators pazūd. | Ответы шифруются на устройстве участника, и открывает их только ваш ключ. Поэтому сначала нужен ключ. Он остаётся на этом компьютере. Копия в файле с паролем вернёт его, если компьютер пропадёт. |
| `qcol.key.create` | Create the key… | Izveidot atslēgu… | Создать ключ… |
| `qcol.key.have` | Open the copy of a key… | Atvērt atslēgas kopiju… | Открыть копию ключа… |
| `qcol.key.dialog` | A password for the copy of the key | Parole atslēgas kopijai | Пароль для копии ключа |
| `qcol.key.dialog_body` | You need this password only if the key on this computer is lost. Then it is the only way to the answers: without it nobody opens them, not even the makers of SAYVIQ. Write it down and keep it apart from the file. | Šī parole vajadzīga tikai tad, ja atslēga šajā datorā pazūd. Tad tā ir vienīgais ceļš pie atbildēm: bez tās tās neatvērs neviens, arī ne SAYVIQ veidotāji. Pierakstiet to un glabājiet atsevišķi no faila. | Этот пароль понадобится, только если ключ на этом компьютере пропадёт. Тогда это единственный путь к ответам: без него их не откроет никто, даже создатели SAYVIQ. Запишите его и храните отдельно от файла. |
| `qcol.key.password` | Password, at least {least} characters | Parole, vismaz {least} rakstzīmes | Пароль, не меньше {least} знаков |
| `qcol.key.again` | The same password again | Tā pati parole vēlreiz | Тот же пароль ещё раз |
| `qcol.key.hint` | Four or five unrelated words are easy to write down. | Četrus vai piecus nesaistītus vārdus ir viegli pierakstīt. | Четыре-пять не связанных между собой слов легко записать. |
| `qcol.key.problem.short` | {count} of {least} characters | {count} no {least} rakstzīmēm | {count} из {least} знаков |
| `qcol.key.problem.long` | Too long: at most {most} characters. | Pārāk gara: ne vairāk kā {most} rakstzīmes. | Слишком длинный: не больше {most} знаков. |
| `qcol.key.problem.same` | Too simple: use more different characters. | Pārāk vienkārša: izmantojiet vairāk dažādu rakstzīmju. | Слишком простой: используйте больше разных знаков. |
| `qcol.key.problem.differ` | The two are not the same yet. | Abas paroles vēl nav vienādas. | Пароли пока не совпадают. |
| `qcol.key.save` | Save the copy… | Saglabāt kopiju… | Сохранить копию… |
| `qcol.key.saved` | The copy is saved: {path} | Kopija ir saglabāta: {path} | Копия сохранена: {path} |
| `qcol.key.check_body` | Now check the copy: type its password once more. The program reads the file again and tries the key, as you would after a loss. Only then can a file for participants be made. | Tagad pārbaudiet kopiju: ierakstiet tās paroli vēlreiz. Programma failu nolasa no jauna un izmēģina atslēgu, kā tas būtu pēc nozaudēšanas. Tikai pēc tam var veidot failu dalībniekiem. | Теперь проверьте копию: введите её пароль ещё раз. Программа заново прочитает файл и испытает ключ, как это было бы после потери. Только потом можно сделать файл для участников. |
| `qcol.key.check` | Check the copy | Pārbaudīt kopiju | Проверить копию |
| `qcol.key.other_file` | The copy is in another place… | Kopija ir citur… | Копия лежит в другом месте… |
| `qcol.key.start_again` | Drop this key and start again | Atteikties no šīs atslēgas un sākt no jauna | Отказаться от этого ключа и начать заново |
| `qcol.key.checked` | The copy opens, and its key fits. Nothing else was changed. | Kopija atveras, un tās atslēga der. Nekas cits netika mainīts. | Копия открывается, и её ключ подходит. Больше ничего не изменилось. |
| `qcol.key.done` | The key is on this computer. A copy of it was opened and tried on {day}. | Atslēga ir šajā datorā. Tās kopija atvērta un izmēģināta {day}. | Ключ на этом компьютере. Его копию открыли и испытали {day}. |
| `qcol.key.copy_again` | Save another copy… | Saglabāt vēl vienu kopiju… | Сохранить ещё одну копию… |
| `qcol.key.copy_again_tip` | A new file with a password of its own, for when the first copy or its password is lost and the key is still here. | Jauns fails ar savu paroli, ja pirmā kopija vai tās parole ir pazudusi, bet atslēga vēl ir šeit. | Новый файл со своим паролем на случай, если первая копия или её пароль потеряны, а ключ ещё здесь. |
| `qcol.key.waits` | The copy that was saved on {day} has not been opened yet. Check it now: until then only the older copy is known to work. | Kopija, kas saglabāta {day}, vēl nav atvērta. Pārbaudiet to tagad: līdz tam zināms tikai tas, ka darbojas vecākā kopija. | Копию, сохранённую {day}, ещё не открывали. Проверьте её сейчас: до этого известно только, что работает прежняя копия. |
| `qcol.key.unprotected` | The copy that was opened here comes from an early trial version. Its password protects the key, but not what the file says of the questionnaire. Save another copy: in it everything is protected. | Šeit atvērtā kopija nāk no agras izmēģinājuma versijas. Tās parole aizsargā atslēgu, bet ne to, ko fails saka par anketu. Saglabājiet vēl vienu kopiju: tajā ir aizsargāts viss. | Открытая здесь копия сделана ранней пробной версией. Её пароль защищает ключ, но не то, что файл говорит об анкете. Сохраните ещё одну копию: в ней защищено всё. |
| `qcol.key.misplaced` | A trial version put a key under the wrong version of this questionnaire: its participants answered version {version}. No more answers are taken for it here. Open the copy of that key to put version {version} back. | Izmēģinājuma versija novietoja atslēgu pie nepareizas šīs anketas versijas: tās dalībnieki atbildēja uz {version}. versiju. Atbildes tai šeit vairs netiek pieņemtas. Atveriet šīs atslēgas kopiju, lai atjaunotu {version}. versiju. | Пробная версия поместила ключ не к той версии этой анкеты: её участники отвечали на версию {version}. Ответы для него здесь больше не принимаются. Откройте копию этого ключа, чтобы вернуть версию {version}. |
| `qcol.key.not_kept` | This computer has no protected place for keys: open the copy each time before you import. It was checked on {day}. | Šajā datorā nav aizsargātas vietas atslēgām: pirms katra importa atveriet kopiju. Tā pārbaudīta {day}. | На этом компьютере нет защищённого места для ключей: открывайте копию перед каждым импортом. Она проверена {day}. |
| `qcol.key.missing` | The key is not on this computer. Open its copy to read the answers. | Atslēgas šajā datorā nav. Lai izlasītu atbildes, atveriet tās kopiju. | Ключа на этом компьютере нет. Чтобы прочитать ответы, откройте его копию. |
| `qcol.key.open` | Open the copy | Atvērt kopiju | Открыть копию |
| `qcol.key.open_password` | Password of the copy | Kopijas parole | Пароль копии |
| `qcol.key.error.copy` | This is no copy of a key, or it is damaged. | Tā nav atslēgas kopija, vai arī tā ir bojāta. | Это не копия ключа, или она повреждена. |
| `qcol.key.error.newer` | A newer version of the program made this copy. | Šo kopiju izveidojusi jaunāka programmas versija. | Эту копию создала более новая версия программы. |
| `qcol.key.error.password` | This password does not open the copy. | Ar šo paroli kopija neatveras. | Этот пароль не открывает копию. |
| `qcol.key.error.changed` | This file was changed after it was saved: what it says of the key is not what was protected with it. Nothing was taken from it. Use an unchanged copy. | Šis fails pēc saglabāšanas ir mainīts: tas, ko tas saka par atslēgu, nesakrīt ar to, kas aizsargāts kopā ar to. Nekas no tā netika ņemts. Izmantojiet nemainītu kopiju. | Этот файл изменили после сохранения: то, что в нём сказано о ключе, не совпадает с тем, что было защищено вместе с ним. Из него ничего не взято. Используйте неизменённую копию. |
| `qcol.key.error.other_key` | This copy holds another key than the one that the participants’ file was made with. It does not open their answers. Nothing was changed: the key that is here stays. | Šajā kopijā ir cita atslēga, nevis tā, ar kuru veidots dalībnieku fails. Tā neatver viņu atbildes. Nekas netika mainīts: atslēga, kas ir šeit, paliek. | В этой копии не тот ключ, с которым сделан файл для участников. Их ответы он не открывает. Ничего не изменилось: ключ, который есть здесь, остаётся. |
| `qcol.key.error.conflict` | This copy names another questionnaire, version or day for this key than this computer knows. Nothing was changed. | Šī kopija šai atslēgai nosauc citu anketu, versiju vai dienu, nekā zina šis dators. Nekas netika mainīts. | Эта копия называет для этого ключа другую анкету, версию или день, чем известно этому компьютеру. Ничего не изменилось. |
| `qcol.key.misplaced_back` | A trial version put a key under the wrong version of this questionnaire: its participants answered version {version}, which is here too. Their answers are imported there. | Izmēģinājuma versija novietoja atslēgu pie nepareizas šīs anketas versijas: tās dalībnieki atbildēja uz {version}. versiju, kas arī ir šeit. Viņu atbildes importē tur. | Пробная версия поместила ключ не к той версии этой анкеты: её участники отвечали на версию {version}, которая тоже есть здесь. Их ответы импортируют там. |
| `qcol.key.misplaced_count` | Responses to version {version} in this table: {count}. The program neither moves nor deletes them. Import their files in version {version}, and use that table for the analysis. | Atbildes uz {version}. versiju šajā tabulā: {count}. Programma tās nepārvieto un nedzēš. Importējiet to failus {version}. versijā un analīzei izmantojiet to tabulu. | Ответов на версию {version} в этой таблице: {count}. Программа их не переносит и не удаляет. Импортируйте их файлы в версии {version} и для анализа берите ту таблицу. |
| `qcol.recover.title` | Before this copy is used | Pirms šo kopiju lieto | Прежде чем использовать эту копию |
| `qcol.recover.copy` | The copy belongs to | Kopija pieder | Копия относится к |
| `qcol.recover.here` | Open here | Šeit ir atvērta | Здесь открыта |
| `qcol.recover.version` | “{title}”, version {version} | “{title}”, {version}. versija | «{title}», версия {version} |
| `qcol.recover.protected` | The password opened the copy. Nothing in it was changed after it was saved with this password. | Parole atvēra kopiju. Kopš tā saglabāta ar šo paroli, nekas tajā nav mainīts. | Пароль открыл копию. С тех пор как её сохранили с этим паролем, в ней ничего не изменилось. |
| `qcol.recover.other_version` | Both have the same words, but they are two versions, and their answers are kept apart. The program can put version {version} back beside this one. Nothing that is here changes. | Abām ir vieni un tie paši vārdi, bet tās ir divas versijas, un to atbildes glabājas atsevišķi. Programma var atjaunot {version}. versiju blakus šai. Nekas no tā, kas ir šeit, nemainās. | Слова у них одинаковые, но это две версии, и их ответы хранятся отдельно. Программа может вернуть версию {version} рядом с этой. То, что есть здесь, не изменится. |
| `qcol.recover.other_study` | Both have the same words, but they were published independently of each other: they can be two studies. The program can put the other one back beside this one, with its own answers. Nothing that is here changes. | Abām ir vieni un tie paši vārdi, bet tās publicētas neatkarīgi viena no otras: tie var būt divi pētījumi. Programma var atjaunot otru blakus šai ar tās pašas atbildēm. Nekas no tā, kas ir šeit, nemainās. | Слова у них одинаковые, но опубликованы они независимо друг от друга: это могут быть два исследования. Программа может вернуть вторую рядом с этой, с её собственными ответами. То, что есть здесь, не изменится. |
| `qcol.recover.unprotected` | This copy comes from an early trial version. Its password opened the key and confirmed which participants’ file it is for. It does not protect the title, the questionnaire, the version and the day that the file names: somebody could have changed them. Go on only if the file is your own, and save another copy afterwards. | Šī kopija nāk no agras izmēģinājuma versijas. Tās parole atvēra atslēgu un apstiprināja, kuram dalībnieku failam tā der. Tā neaizsargā nosaukumu, anketu, versiju un dienu, ko nosauc fails: kāds tos varēja mainīt. Turpiniet tikai tad, ja fails ir jūsu pašu, un pēc tam saglabājiet vēl vienu kopiju. | Эта копия сделана ранней пробной версией. Её пароль открыл ключ и подтвердил, к какому файлу участников он подходит. Он не защищает название, анкету, версию и день, которые названы в файле: их могли изменить. Продолжайте, только если файл ваш собственный, и потом сохраните ещё одну копию. |
| `qcol.recover.put_back` | Put version {version} back | Atjaunot {version}. versiju | Вернуть версию {version} |
| `qcol.recover.use` | Use this copy | Lietot šo kopiju | Использовать эту копию |
| `qcol.recover.attached` | The key fits. Files that participants of this version gave back can be chosen now. | Atslēga der. Tagad var izvēlēties failus, ko atdeva šīs versijas dalībnieki. | Ключ подходит. Теперь можно выбрать файлы, которые вернули участники этой версии. |
| `qcol.recover.restored` | Version {version} is here again, with its key. Its answers are kept apart from the others. | {version}. versija atkal ir šeit ar savu atslēgu. Tās atbildes glabājas atsevišķi no citām. | Версия {version} снова здесь, со своим ключом. Её ответы хранятся отдельно от остальных. |
| `qcol.error.other_content` | This copy belongs to a questionnaire with other content. Open the questionnaire that the participants answered, publish it here, and then open the copy there. | Šī kopija pieder anketai ar citu saturu. Atveriet anketu, uz kuru atbildēja dalībnieki, publicējiet to šeit un tad tur atveriet kopiju. | Эта копия относится к анкете с другим содержанием. Откройте анкету, на которую отвечали участники, опубликуйте её здесь и уже там откройте копию. |
| `qcol.error.elsewhere` | This key is already here, with the questionnaire “{title}”, version {version}. Open that version: its answers belong there. | Šī atslēga jau ir šeit, pie anketas “{title}”, {version}. versija. Atveriet to versiju: atbildes pieder tur. | Этот ключ уже есть здесь, у анкеты «{title}», версия {version}. Откройте ту версию: ответы относятся к ней. |
| `qcol.error.its_version` | This copy belongs to version {version} of “{title}”, which is on this computer too. Open that version and open the copy there. Nothing was changed. | Šī kopija pieder anketas “{title}” {version}. versijai, kas arī ir šajā datorā. Atveriet to versiju un tur atveriet kopiju. Nekas netika mainīts. | Эта копия относится к версии {version} анкеты «{title}», которая тоже есть на этом компьютере. Откройте ту версию и уже там откройте копию. Ничего не изменилось. |
| `qcol.error.number_taken` | This copy belongs to version {version}, but here version {version} of this questionnaire has other words. The answers are not put under it. Open the project file of that study, or use another computer. Nothing was changed. | Šī kopija pieder {version}. versijai, bet šeit šīs anketas {version}. versijai ir citi vārdi. Atbildes pie tās netiek liktas. Atveriet tā pētījuma projekta failu vai izmantojiet citu datoru. Nekas netika mainīts. | Эта копия относится к версии {version}, но здесь у версии {version} этой анкеты другие слова. Ответы к ней не помещаются. Откройте файл проекта того исследования или используйте другой компьютер. Ничего не изменилось. |
| `qcol.error.not_agreed` | Nothing was changed: this step needs your yes. | Nekas netika mainīts: šim solim vajadzīga jūsu piekrišana. | Ничего не изменилось: для этого шага нужно ваше согласие. |
| `qcol.error.definition` | The file does not say which questionnaire it belongs to. | Failā nav teikts, kurai anketai tas pieder. | В файле не сказано, к какой анкете он относится. |
| `qcol.error.newer` | A newer version of the program made this file. | Šo failu izveidojusi jaunāka programmas versija. | Этот файл создала более новая версия программы. |
| `qcol.error.gone` | The questionnaire was changed in another window. Open this page again. | Anketa mainīta citā logā. Atveriet šo lapu vēlreiz. | Анкету изменили в другом окне. Откройте эту страницу ещё раз. |
| `qcol.error.in_use` | Participants may already have a file for this key, so it stays. | Dalībniekiem jau var būt fails šai atslēgai, tāpēc tā paliek. | У участников уже может быть файл для этого ключа, поэтому он остаётся. |
| `qcol.page` | The file for participants | Fails dalībniekiem | Файл для участников |
| `qcol.page.locked` | First the key and its checked copy. | Vispirms atslēga un tās pārbaudīta kopija. | Сначала ключ и его проверенная копия. |
| `qcol.page.body` | One file with the whole questionnaire. It opens in a browser, without internet and without this program. The scoring and the names of your scales are not in it. | Viens fails ar visu anketu. Tas atveras pārlūkprogrammā, bez interneta un bez šīs programmas. Punktu skaitīšanas un jūsu skalu nosaukumu tajā nav. | Один файл со всей анкетой. Он открывается в браузере, без интернета и без этой программы. Подсчёта баллов и названий ваших шкал в нём нет. |
| `qcol.page.asks_in` | Language of the questions | Jautājumu valoda | Язык вопросов |
| `qcol.page.asks_in.unknown` | Not stated | Nav norādīta | Не указан |
| `qcol.page.language` | Language of the buttons | Pogu valoda | Язык кнопок |
| `qcol.page.language_note` | The questions stay as you wrote them; nothing is translated. Their language tells a screen reader how to read them. The buttons and hints of the page can be in another one. | Jautājumi paliek tādi, kādus tos uzrakstījāt; nekas netiek tulkots. To valoda pasaka ekrāna lasītājam, kā tos lasīt. Lapas pogas un norādes var būt citā valodā. | Вопросы остаются такими, как вы их написали; ничего не переводится. Их язык подсказывает программе чтения с экрана, как их читать. Кнопки и подсказки страницы могут быть на другом. |
| `qcol.page.limits_title` | Before you give it out: it is for people with a computer | Pirms izsniedzat: tas ir cilvēkiem ar datoru | Прежде чем раздавать: это для людей с компьютером |
| `qcol.page.limits` | An iPhone or iPad usually shows only a preview in which nobody can answer; on Android it depends on the app. No real phone, Windows computer or Mac has been tried yet.
It is no online survey. There is no link, nothing reaches you by itself, and you cannot see who has begun or finished. You have only the files that people give back. | iPhone vai iPad parasti rāda tikai priekšskatījumu, kurā atbildēt nevar; Android ierīcē tas atkarīgs no lietotnes. Īstā tālrunī, Windows vai Mac datorā tas vēl nav izmēģināts.
Tā nav tiešsaistes aptauja. Saites nav, nekas nenonāk pie jums pats, un jūs neredzat, kurš ir sācis vai pabeidzis. Jums ir tikai faili, ko cilvēki atdod. | iPhone и iPad обычно показывают только предпросмотр, в котором ответить нельзя; на Android это зависит от приложения. На настоящем телефоне, на Windows и на Mac это ещё не пробовали.
Это не онлайн-опрос. Ссылки нет, само к вам ничего не приходит, и вы не видите, кто начал или закончил. У вас есть только файлы, которые люди вернули. |
It is no online survey. There is no link, nothing reaches you by itself, and you cannot see who has begun or finished. You have only the files that people give back. | iPhone vai iPad parasti rāda tikai priekšskatījumu, kurā atbildēt nevar; Android ierīcē tas atkarīgs no lietotnes. Īstā tālrunī, Windows vai Mac datorā tas vēl nav izmēģināts.
Tā nav tiešsaistes aptauja. Saites nav, nekas nenonāk pie jums pats, un jūs neredzat, kurš ir sācis vai pabeidzis. Jums ir tikai faili, ko cilvēki atdod. | iPhone и iPad обычно показывают только предпросмотр, в котором ответить нельзя; на Android это зависит от приложения. На настоящем телефоне, на Windows и на Mac это ещё не пробовали.
Это не онлайн-опрос. Ссылки нет, само к вам ничего не приходит, и вы не видите, кто начал или закончил. У вас есть только файлы, которые люди вернули. |
It is no online survey. There is no link, nothing reaches you by itself, and you cannot see who has begun or finished. You have only the files that people give back. | iPhone vai iPad parasti rāda tikai priekšskatījumu, kurā atbildēt nevar; Android ierīcē tas atkarīgs no lietotnes. Īstā tālrunī, Windows vai Mac datorā tas vēl nav izmēģināts.
Tā nav tiešsaistes aptauja. Saites nav, nekas nenonāk pie jums pats, un jūs neredzat, kurš ir sācis vai pabeidzis. Jums ir tikai faili, ko cilvēki atdod. | iPhone и iPad обычно показывают только предпросмотр, в котором ответить нельзя; на Android это зависит от приложения. На настоящем телефоне, на Windows и на Mac это ещё не пробовали.
Это не онлайн-опрос. Ссылки нет, само к вам ничего не приходит, и вы не видите, кто начал или закончил. У вас есть только файлы, которые люди вернули. |
It is no online survey. There is no link, nothing reaches you by itself, and you cannot see who has begun or finished. You have only the files that people give back. | iPhone vai iPad parasti rāda tikai priekšskatījumu, kurā atbildēt nevar; Android ierīcē tas atkarīgs no lietotnes. Īstā tālrunī, Windows vai Mac datorā tas vēl nav izmēģināts.
Tā nav tiešsaistes aptauja. Saites nav, nekas nenonāk pie jums pats, un jūs neredzat, kurš ir sācis vai pabeidzis. Jums ir tikai faili, ko cilvēki atdod. | iPhone и iPad обычно показывают только предпросмотр, в котором ответить нельзя; на Android это зависит от приложения. На настоящем телефоне, на Windows и на Mac это ещё не пробовали.
Это не онлайн-опрос. Ссылки нет, само к вам ничего не приходит, и вы не видите, кто начал или закончил. У вас есть только файлы, которые люди вернули. |
It is no online survey. There is no link, nothing reaches you by itself, and you cannot see who has begun or finished. You have only the files that people give back. | iPhone vai iPad parasti rāda tikai priekšskatījumu, kurā atbildēt nevar; Android ierīcē tas atkarīgs no lietotnes. Īstā tālrunī, Windows vai Mac datorā tas vēl nav izmēģināts.
Tā nav tiešsaistes aptauja. Saites nav, nekas nenonāk pie jums pats, un jūs neredzat, kurš ir sācis vai pabeidzis. Jums ir tikai faili, ko cilvēki atdod. | iPhone и iPad обычно показывают только предпросмотр, в котором ответить нельзя; на Android это зависит от приложения. На настоящем телефоне, на Windows и на Mac это ещё не пробовали.
Это не онлайн-опрос. Ссылки нет, само к вам ничего не приходит, и вы не видите, кто начал или закончил. У вас есть только файлы, которые люди вернули. |
It is no online survey. There is no link, nothing reaches you by itself, and you cannot see who has begun or finished. You have only the files that people give back. | iPhone vai iPad parasti rāda tikai priekšskatījumu, kurā atbildēt nevar; Android ierīcē tas atkarīgs no lietotnes. Īstā tālrunī, Windows vai Mac datorā tas vēl nav izmēģināts.
Tā nav tiešsaistes aptauja. Saites nav, nekas nenonāk pie jums pats, un jūs neredzat, kurš ir sācis vai pabeidzis. Jums ir tikai faili, ko cilvēki atdod. | iPhone и iPad обычно показывают только предпросмотр, в котором ответить нельзя; на Android это зависит от приложения. На настоящем телефоне, на Windows и на Mac это ещё не пробовали.
Это не онлайн-опрос. Ссылки нет, само к вам ничего не приходит, и вы не видите, кто начал или закончил. У вас есть только файлы, которые люди вернули. |
| `qcol.page.returns` | How participants give their file back | Kā dalībnieki atdod savu failu | Как участники возвращают свой файл |
| `qcol.page.returns_hint` | The last page shows this. For example: send it to … by 15 January. If it is empty, the page says: send it to the person who gave you this questionnaire. | To rāda pēdējā lapa. Piemēram: nosūtiet to uz … līdz 15. janvārim. Ja lauks ir tukšs, lapā būs: nosūtiet to cilvēkam, kurš jums iedeva šo anketu. | Это покажет последняя страница. Например: отправьте его на … до 15 января. Если поле пустое, там будет: отправьте его человеку, который дал вам эту анкету. |
| `qcol.page.returns_long` | {count} characters; {most} fit. | {count} rakstzīmes; vietas ir {most}. | {count} знаков; помещается {most}. |
| `qcol.page.rights` | I may give this questionnaire to participants: it is my own, or its licence allows it. | Es drīkstu šo anketu izsniegt dalībniekiem: tā ir mana, vai arī to atļauj tās licence. | Мне можно раздавать эту анкету участникам: она моя, или это разрешает её лицензия. |
| `qcol.page.preview` | See it in the browser | Apskatīt pārlūkprogrammā | Посмотреть в браузере |
| `qcol.page.preview_tip` | The page that participants get, as a trial. Nothing is saved. | Lapa, ko saņems dalībnieki, izmēģināšanai. Nekas netiek saglabāts. | Страница, которую получат участники, для пробы. Ничего не сохраняется. |
| `qcol.page.preview_failed` | The browser could not be opened: {error} | Pārlūkprogrammu neizdevās atvērt: {error} | Не удалось открыть браузер: {error} |
| `qcol.page.preview_opened` | The page is open in your browser. | Lapa ir atvērta jūsu pārlūkprogrammā. | Страница открыта в вашем браузере. |
| `qcol.page.save` | Save the file for participants… | Saglabāt failu dalībniekiem… | Сохранить файл для участников… |
| `qcol.page.saved` | Saved: {path}. Pass it on yourself; the program sends nothing. | Saglabāts: {path}. Nododiet to tālāk; programma neko nesūta. | Сохранено: {path}. Передайте его сами; программа ничего не отправляет. |
| `qcol.page.once_more` | Save it again, or in another language… | Saglabāt vēlreiz vai citā valodā… | Сохранить ещё раз или на другом языке… |
| `qcol.page.made` | The file was last saved on {day}. | Fails pēdējoreiz saglabāts {day}. | Файл последний раз сохранён {day}. |
| `qcol.page.attached` | The file was made on another computer. | Fails veidots citā datorā. | Файл сделан на другом компьютере. |
| `qcol.page.where` | Where the file works, and where not | Kur fails darbojas un kur ne | Где файл работает, а где нет |
| `qcol.page.where.1` | It is made for a computer: save it first, then open it in an up-to-date Chrome, Edge, Firefox or Safari. We have tried the engines of these browsers on Linux. On Windows and on a Mac nobody has tried it yet. | Tas ir domāts datoram: vispirms saglabājiet, tad atveriet jaunākajā Chrome, Edge, Firefox vai Safari versijā. Šo pārlūkprogrammu dzinējus esam izmēģinājuši ar Linux. Windows un Mac datorā tas vēl nav izmēģināts. | Он сделан для компьютера: сначала сохранить, затем открыть в свежей версии Chrome, Edge, Firefox или Safari. Движки этих браузеров мы испытали на Linux. На Windows и на Mac это ещё не пробовали. |
| `qcol.page.where.2` | An iPhone or iPad usually shows only a preview in which nothing can be answered. On Android it depends on the app: others report that Chrome opens the file and that a simple viewer does not. We have read this and not tried it: no real phone has been used yet. The page says so when it cannot begin. | iPhone vai iPad parasti rāda tikai priekšskatījumu, kurā atbildēt nevar. Android ierīcē tas atkarīgs no lietotnes: kā ziņo citi, Chrome failu atver, bet vienkāršs skatītājs ne. To mēs esam izlasījuši, nevis izmēģinājuši. Īstā tālrunī tas vēl nav pārbaudīts. Ja lapa nevar sākties, tā to pasaka. | iPhone и iPad обычно показывают только предпросмотр, в котором ответить нельзя. На Android зависит от приложения: по сообщениям других, Chrome открывает файл, а простой просмотрщик нет. Это мы прочитали, а не испытали. На настоящем телефоне это ещё не проверяли. Если страница не может начаться, она об этом говорит. |
| `qcol.page.where.3` | Mail services are wary of attached web pages. A shared folder, a course page or a USB stick is safer than an attachment. | E-pasta pakalpojumi pret pievienotām tīmekļa lapām izturas piesardzīgi. Koplietota mape, kursa lapa vai USB zibatmiņa ir drošāka nekā pielikums. | Почтовые службы настороженно относятся к веб-страницам во вложении. Общая папка, страница курса или флешка надёжнее вложения. |
| `qcol.page.where.4` | Nobody can tell who answered or how often: whoever has the file can answer again. | Nevar zināt, kas ir atbildējis un cik reižu: ikviens, kam ir fails, var atbildēt vēlreiz. | Нельзя узнать, кто ответил и сколько раз: любой, у кого есть файл, может ответить ещё раз. |
| `qcol.import` | Files that came back | Atgrieztie faili | Вернувшиеся файлы |
| `qcol.import.body` | Choose the files that participants gave back, one or many at once. Each is checked before anything is stored. The files themselves are not changed. Who saved a file and did not give it back is not known here. | Izvēlieties failus, ko dalībnieki atdeva, vienu vai daudzus reizē. Pirms saglabāšanas katrs tiek pārbaudīts. Paši faili netiek mainīti. Kurš failu saglabāja, bet neatdeva, šeit nav zināms. | Выберите файлы, которые вернули участники, один или сразу много. Каждый проверяется до сохранения. Сами файлы не меняются. Кто сохранил файл, но не вернул его, здесь неизвестно. |
| `qcol.import.choose` | Choose the files… | Izvēlēties failus… | Выбрать файлы… |
| `qcol.import.again` | Choose other files… | Izvēlēties citus failus… | Выбрать другие файлы… |
| `qcol.import.reading` | Reading files: {count}… | Lasa failus: {count}… | Чтение файлов: {count}… |
| `qcol.import.looked` | Nothing is stored yet. | Vēl nekas nav saglabāts. | Пока ничего не сохранено. |
| `qcol.import.take` | Add {count} to the responses | Pievienot atbildēm: {count} | Добавить к ответам: {count} |
| `qcol.import.nothing` | There is nothing new to add. | Nav nekā jauna, ko pievienot. | Нового для добавления нет. |
| `qcol.import.taken` | Added to the responses: {count}. | Pievienotas atbildes: {count}. | Добавлено ответов: {count}. |
| `qcol.import.failed` | Nothing was stored: {error} | Nekas netika saglabāts: {error} | Ничего не сохранено: {error} |
| `qcol.import.drop` | Do not add them | Nepievienot | Не добавлять |
| `qcol.n.received` | Files: {count} | Faili: {count} | Файлов: {count} |
| `qcol.n.new` | New: {count} | Jaunas: {count} | Новых: {count} |
| `qcol.n.known` | Stored before: {count} | Jau saglabātas: {count} | Уже сохранены: {count} |
| `qcol.n.twice` | Twice among these: {count} | Starp šiem divreiz: {count} | Повторы среди этих: {count} |
| `qcol.n.refused` | Refused: {count} | Noraidīti: {count} | Отклонено: {count} |
| `qcol.import.refused_title` | Refused, and why | Noraidītie un kāpēc | Отклонённые и почему |
| `qcol.import.warnings_title` | Accepted, but please look | Pieņemtas, bet apskatiet | Приняты, но взгляните |
| `qcol.import.more` | … and {count} more | … un vēl {count} | … и ещё {count} |
| `qcol.import.all` | Show all | Rādīt visus | Показать все |
| `qcol.refused.too_large` | Larger than {most} MB: no file of answers is that large. | Lielāks par {most} MB: atbilžu fails tik liels nav. | Больше {most} МБ: файлов с ответами такого размера не бывает. |
| `qcol.refused.unreadable` | It could not be read: {error}. | To neizdevās nolasīt: {error}. | Не удалось прочитать: {error}. |
| `qcol.refused.empty` | The file is empty. | Fails ir tukšs. | Файл пустой. |
| `qcol.refused.archive` | This is an archive. Unpack it and choose the files in it. | Tas ir arhīvs. Atarhivējiet to un izvēlieties failus no tā. | Это архив. Распакуйте его и выберите файлы внутри. |
| `qcol.refused.other` | This is no file of answers. | Tas nav atbilžu fails. | Это не файл с ответами. |
| `qcol.refused.page` | This is the questionnaire itself, not the answers. The answers are in the file that is saved on the last page. | Tā ir pati anketa, nevis atbildes. Atbildes ir failā, ko saglabā pēdējā lapā. | Это сама анкета, а не ответы. Ответы лежат в файле, который сохраняется на последней странице. |
| `qcol.refused.damaged` | The file is damaged or incomplete. | Fails ir bojāts vai nepilnīgs. | Файл повреждён или неполный. |
| `qcol.refused.newer` | A newer version of the program made the questionnaire for it. | Anketu tam izveidojusi jaunāka programmas versija. | Анкету для него создала более новая версия программы. |
| `qcol.refused.no_key` | Its key is not on this computer. Open the copy of the key and choose the file again. | Tā atslēgas šajā datorā nav. Atveriet atslēgas kopiju un izvēlieties failu vēlreiz. | Его ключа на этом компьютере нет. Откройте копию ключа и выберите файл ещё раз. |
| `qcol.refused.sealed` | It does not open: it was changed on the way, or encrypted for another key. | Tas neatveras: tas pa ceļam mainīts vai šifrēts citai atslēgai. | Он не открывается: изменён в пути или зашифрован для другого ключа. |
| `qcol.refused.unknown_collection` | It belongs to a questionnaire that was not given out from this computer. | Tas pieder anketai, kas nav izsniegta no šī datora. | Он относится к анкете, которую раздавали не с этого компьютера. |
| `qcol.refused.other_version` | Answers to version {version} of this questionnaire. Import them there; versions are not mixed. | Atbildes uz šīs anketas {version}. versiju. Importējiet tās tur; versijas netiek jauktas. | Ответы на версию {version} этой анкеты. Импортируйте их там; версии не смешиваются. |
| `qcol.refused.other_questionnaire` | Answers to another questionnaire: “{title}”, version {version}. | Atbildes uz citu anketu: “{title}”, {version}. versija. | Ответы на другую анкету: «{title}», версия {version}. |
| `qcol.refused.misplaced` | Its key stands under the wrong version here: the participants answered version {version}. Open the copy of the key on this page to put version {version} back, and import the file there. | Tā atslēga šeit ir pie nepareizas versijas: dalībnieki atbildēja uz {version}. versiju. Atveriet atslēgas kopiju šajā lapā, lai atjaunotu {version}. versiju, un importējiet failu tur. | Его ключ стоит здесь не у той версии: участники отвечали на версию {version}. Откройте копию ключа на этой странице, чтобы вернуть версию {version}, и импортируйте файл там. |
| `qcol.refused.version` | Inside it names another content of the questionnaire (version {version}). | Iekšpusē tas nosauc citu anketas saturu ({version}. versija). | Внутри названо другое содержание анкеты (версия {version}). |
| `qcol.refused.inside` | It opens, but it is not written as the page writes it ({part}). | Tas atveras, bet nav uzrakstīts tā, kā to raksta lapa ({part}). | Он открывается, но записан не так, как пишет страница ({part}). |
| `qcol.refused.conflict` | The same code with other answers. The program does not choose between them. | Tas pats kods ar citām atbildēm. Programma starp tām neizvēlas. | Тот же код с другими ответами. Программа не выбирает между ними. |
| `qcol.refused.answer.required` | “{question}” needs an answer and has none. | “{question}” obligāti jāatbild, bet atbildes nav. | На «{question}» ответ обязателен, но его нет. |
| `qcol.refused.answer.code` | The answer to “{question}” is not on its scale. | Atbildes uz “{question}” nav tā skalā. | Ответа на «{question}» нет на его шкале. |
| `qcol.refused.answer.option` | The answer to “{question}” is not among its options. | Atbildes uz “{question}” nav starp variantiem. | Ответа на «{question}» нет среди вариантов. |
| `qcol.refused.answer.distinct` | The answers to “{question}” are not a list of different options. | Atbildes uz “{question}” nav dažādu variantu saraksts. | Ответы на «{question}» не являются списком разных вариантов. |
| `qcol.refused.answer.none` | “{question}” has an answer beside the one that excludes the others. | “{question}” ir atbilde blakus tai, kas pārējās izslēdz. | У «{question}» есть ответ рядом с тем, который исключает остальные. |
| `qcol.refused.answer.number` | The answer to “{question}” is no usable number. | Atbilde uz “{question}” nav derīgs skaitlis. | Ответ на «{question}» не является пригодным числом. |
| `qcol.refused.answer.text` | The answer to “{question}” is too long or no text. | Atbilde uz “{question}” ir pārāk gara vai nav teksts. | Ответ на «{question}» слишком длинный или не текст. |
| `qcol.refused.answer.date` | The answer to “{question}” is no date. | Atbilde uz “{question}” nav datums. | Ответ на «{question}» не дата. |
| `qcol.refused.answer.consent` | There is no consent (“{question}”). | Nav piekrišanas (“{question}”). | Нет согласия («{question}»). |
| `qcol.refused.answer.kind` | “{question}” is of a kind that this version does not know. | “{question}” ir veida, ko šī versija nepazīst. | «{question}» относится к виду, которого эта версия не знает. |
| `qcol.refused.answer.form` | The answer to “{question}” is written differently from how the page writes it. | Atbilde uz “{question}” ir uzrakstīta citādi, nekā to raksta lapa. | Ответ на «{question}» записан не так, как его пишет страница. |
| `qcol.refused.answer.unknown` | It answers “{question}”, which is not in the questionnaire. | Tajā ir atbilde uz “{question}”, kā anketā nav. | В нём есть ответ на «{question}», которого нет в анкете. |
| `qcol.refused.answer.not_asked` | It answers “{question}”, which was not asked after the other answers. | Tajā ir atbilde uz “{question}”, ko pēc pārējām atbildēm nejautā. | В нём есть ответ на «{question}», который при остальных ответах не задаётся. |
| `qcol.warning.day_after` | {name}: the day of the answers is in the future ({day}). | {name}: atbilžu diena ir nākotnē ({day}). | {name}: день ответов в будущем ({day}). |
| `qcol.warning.day_before` | {name}: the day of the answers is before the key was made ({day}). The clock of the device may be wrong. | {name}: atbilžu diena ir pirms atslēgas izveides ({day}). Iespējams, ierīces pulkstenis ir nepareizs. | {name}: день ответов раньше создания ключа ({day}). Возможно, часы устройства неверны. |
| `qcol.analysis` | Analysis | Analīze | Анализ |
| `qcol.analysis.locked` | There are no responses yet. | Atbilžu vēl nav. | Ответов пока нет. |
| `qcol.analysis.body` | All responses to this version make one table, whichever way they came: {how}. | Visas atbildes uz šo versiju veido vienu tabulu neatkarīgi no tā, kā tās saņemtas: {how}. | Все ответы на эту версию составляют одну таблицу, каким бы путём они ни пришли: {how}. |

## Answers that look the same, and two windows at once (D56B.2)

| Key | English | Latvian | Russian |
|---|---|---|---|
| `answers.joined` | An earlier version of the program made this table. It counted answers of “{label}” that look the same as one answer. Open the responses again on the page Questionnaires (“{button}”): the answers themselves were kept apart. | Šo tabulu izveidoja agrāka programmas versija. Jautājuma “{label}” atbildes, kas izskatās vienādi, tā skaitīja kā vienu. Atveriet atbildes no jauna lapā Anketas (“{button}”): pašas atbildes ir saglabātas atsevišķi. | Эту таблицу сделала прежняя версия программы. Ответы на «{label}», которые выглядят одинаково, она посчитала за один. Откройте ответы заново на странице «Анкеты» («{button}»): сами ответы сохранены раздельно. |
| `answers.split_apart` | No, keep them apart | Nē, tās ir dažādas atbildes | Нет, это разные ответы |
| `answers.split_together` | Yes, one answer each | Jā, katra ir viena atbilde | Да, это один ответ |
| `answers.split_ways` | {name}: some answers are written in more than one way that looks the same: {answers}. The ways differ in spaces or in signs that are hard to see. Is each of them one answer? | {name}: dažas atbildes ir uzrakstītas vairākos veidos, kas izskatās vienādi: {answers}. Veidi atšķiras ar atstarpēm vai grūti pamanāmām zīmēm. Vai katra no tām ir viena atbilde? | {name}: некоторые ответы записаны несколькими способами, которые выглядят одинаково: {answers}. Разница в пробелах или малозаметных знаках. Каждый из них — один ответ? |
| `q.alike` | In question {number} the answers {first} and {second} look the same to a reader: “{label}”. What people chose is stored and counted separately, but they could not tell these answers apart. Make a new version and give them different words. | {number}. jautājumā atbildes {first} un {second} lasītājam izskatās vienādi: “{label}”. Cilvēku izvēles glabā un skaita atsevišķi, taču viņi šīs atbildes nevarēja atšķirt. Izveidojiet jaunu versiju un dodiet tām dažādus vārdus. | В вопросе {number} ответы {first} и {second} выглядят одинаково: «{label}». Выбор людей хранится и считается раздельно, но различить эти ответы они не могли. Создайте новую версию и дайте им разные слова. |
| `qcheck.alike.composed` | how an accented letter is stored | to, kā glabāts burts ar zīmi | в том, как записана буква со знаком |
| `qcheck.alike.invisible` | signs that are not shown | zīmēm, kuras nav redzamas | в знаках, которых не видно |
| `qcheck.alike.letters` | letters of another alphabet | cita alfabēta burtiem | в буквах другого алфавита |
| `qcheck.alike.same` | their code: the words are the same | kodu: vārdi ir vieni un tie paši | в коде: слова одни и те же |
| `qcheck.alike.several` | spaces, letters or signs that are hard to see | grūti pamanāmām atstarpēm, burtiem vai zīmēm | в малозаметных пробелах, буквах или знаках |
| `qcheck.alike.signs` | the form of a dash, a quotation mark or dots | domuzīmes, pēdiņu vai punktu veidu | в виде тире, кавычек или многоточия |
| `qcheck.alike.spaces` | their spaces | atstarpēm | в пробелах |
| `qcheck.labels_alike` | The answers {first} and {second} look the same to a reader: “{label}”. They differ only in {reason}. | Atbildes {first} un {second} lasītājam izskatās vienādi: “{label}”. Tās atšķiras tikai ar {reason}. | Ответы {first} и {second} читатель не различит: «{label}». Разница только {reason}. |
| `qcheck.options_alike` | Choices {first} and {second} look the same to a reader: “{label}”. They differ only in {reason}. | {first}. un {second}. izvēle lasītājam izskatās vienādi: “{label}”. Tās atšķiras tikai ar {reason}. | Варианты {first} и {second} читатель не различит: «{label}». Разница только {reason}. |
| `qcol.error.alike` | In question {number} the answers {first} and {second} look the same: “{label}”. Nobody can choose between them, so this version is not given out. Make a new version and give them different words. | {number}. jautājumā atbildes {first} un {second} izskatās vienādi: “{label}”. Starp tām nevar izvēlēties, tāpēc šī versija netiek izsniegta. Izveidojiet jaunu versiju un dodiet tām dažādus vārdus. | В вопросе {number} ответы {first} и {second} выглядят одинаково: «{label}». Выбрать между ними нельзя, поэтому эта версия не выдаётся. Создайте новую версию и дайте им разные слова. |
| `qcol.error.busy` | Another window of the program is at work with the questionnaires. Try again in a moment. Nothing was changed. | Ar anketām šobrīd strādā cits programmas logs. Pēc brīža mēģiniet vēlreiz. Nekas netika mainīts. | С анкетами сейчас работает другое окно программы. Попробуйте ещё раз через минуту. Ничего не изменилось. |
| `qcol.key.error.other_key_here` | This computer already keeps another key under the name of this collection. A collection in another data folder of the program may work with it, so it was not replaced. Nothing was changed. | Šajā datorā ar šīs vākšanas nosaukumu jau glabājas cita atslēga. Ar to var strādāt vākšana citā programmas datu mapē, tāpēc tā netika aizstāta. Nekas netika mainīts. | На этом компьютере под именем этого сбора уже хранится другой ключ. С ним может работать сбор в другой папке данных программы, поэтому он не заменён. Ничего не изменилось. |

## The look of a questionnaire and what participants are told (D57, D56C)

| Key | English | Latvian | Russian |
|---|---|---|---|
| `q.mode.appearance` | Appearance | Izskats | Вид |
| `qcol.refused.older_page` | The file was written by a page that this collection never had. | Failu uzrakstījusi lapa, kādas šai vākšanai nekad nav bijis. | Файл записан страницей, которой у этого сбора никогда не было. |
| `qcol.warning.form_unknown` | New files whose page is not known on this computer: {count}. The page was probably made on another one, so it is not known here how the questions were shown. | Jaunie faili, kuru lapa šajā datorā nav zināma: {count}. Lapa, visticamāk, veidota citā datorā, tāpēc šeit nav zināms, kā jautājumi tika rādīti. | Новых файлов, страница которых на этом компьютере неизвестна: {count}. Скорее всего, она сделана на другом, поэтому здесь неизвестно, как показывались вопросы. |
| `qcol.warning.information_unknown` | New files whose participants read information that is not known on this computer: {count}. | Jaunie faili, kuru dalībnieki lasīja informāciju, kas šajā datorā nav zināma: {count}. | Новых файлов, участники которых читали информацию, неизвестную на этом компьютере: {count}. |
| `qinfo.body` | Participants read it before the first question. The program brings the headings, and you write the text, in the language of the questionnaire. What a study has to say is a question for your institution, not for a program. | Dalībnieki to izlasa pirms pirmā jautājuma. Programma dod virsrakstus, bet tekstu anketas valodā rakstāt jūs. Kas pētījumam jāpasaka, ir jautājums jūsu iestādei, nevis programmai. | Участники читают её до первого вопроса. Программа даёт заголовки, а текст на языке анкеты пишете вы. Что исследование обязано сообщить, решает ваше учреждение, а не программа. |
| `qinfo.changed` | You changed it after text no. {number} was given out. The next file gets a new number; files that are out keep the old text. | Tā mainīta pēc {number}. teksta izdošanas. Nākamais fails saņems jaunu numuru; izdotajos failos paliek vecais teksts. | Она изменена после выдачи текста № {number}. Следующий файл получит новый номер; в выданных файлах остаётся прежний текст. |
| `qinfo.choice.add` | Add: | Pievienot: | Добавить: |
| `qinfo.choice.own` | Something else | Kaut kas cits | Что-то другое |
| `qinfo.choice.quote` | Quote their words | Citēt viņu vārdus | Цитировать их слова |
| `qinfo.choice.reuse` | Keep the answers for later research | Glabāt atbildes vēlākiem pētījumiem | Хранить ответы для будущих исследований |
| `qinfo.choice.words` | What the participant says yes or no to | Kam dalībnieks saka „jā” vai „nē” | На что участник отвечает «да» или «нет» |
| `qinfo.choices` | Things that a participant may refuse | Ko dalībnieks var atteikt | От чего участник может отказаться |
| `qinfo.choices.body` | Each is asked on its own, nothing is chosen in advance, and who says no takes part all the same. The answers stand in the table as columns. | Par katru jautā atsevišķi, nekas nav izvēlēts iepriekš, un, kas atsakās, tik un tā piedalās. Atbildes tabulā ir atsevišķās kolonnās. | О каждом спрашивают отдельно, заранее ничего не выбрано, и отказавшийся всё равно участвует. Ответы стоят в таблице отдельными столбцами. |
| `qinfo.close` | Done | Gatavs | Готово |
| `qinfo.day` | Year-month-day, for example {day} | Gads-mēnesis-diena, piemēram, {day} | Год-месяц-день, например {day} |
| `qinfo.done` | Complete. Text no. {number} was given out. | Pilnīga. Izdots {number}. teksts. | Заполнена. Выдан текст № {number}. |
| `qinfo.done_new` | Complete. | Pilnīga. | Заполнена. |
| `qinfo.edit` | Change the text | Mainīt tekstu | Изменить текст |
| `qinfo.error.long` | {name}: {count} characters, and {most} fit. | {name}: {count} rakstzīmes, bet vietas ir {most}. | {name}: {count} знаков, а помещается {most}. |
| `qinfo.field.asked` | What is asked, and how long it takes | Ko jautā un cik ilgi tas aizņem | О чём спрашивают и сколько это занимает |
| `qinfo.field.basis` | Legal basis | Juridiskais pamats | Правовое основание |
| `qinfo.field.complaint` | Where one can complain | Kur var sūdzēties | Куда можно пожаловаться |
| `qinfo.field.contact` | How to reach them | Kā sazināties | Как связаться |
| `qinfo.field.kept` | How long the answers are kept | Cik ilgi atbildes glabā | Как долго хранятся ответы |
| `qinfo.field.office` | Whom else one can ask | Kam vēl var jautāt | К кому ещё можно обратиться |
| `qinfo.field.purpose` | What the study is for | Kāpēc notiek pētījums | Зачем проводится исследование |
| `qinfo.field.recipients` | Who receives the answers | Kas saņem atbildes | Кто получает ответы |
| `qinfo.field.responsible` | Who is responsible | Kas ir atbildīgs | Кто отвечает |
| `qinfo.field.rights` | Rights of participants | Dalībnieku tiesības | Права участников |
| `qinfo.field.withdraw` | How answers can be taken back | Kā atsaukt atbildes | Как отозвать ответы |
| `qinfo.first` | First the information for participants. | Vispirms informācija dalībniekiem. | Сначала информация для участников. |
| `qinfo.hint.asked` | Topics, number of questions, minutes | Tēmas, jautājumu skaits, minūtes | Темы, число вопросов, минуты |
| `qinfo.hint.basis` | As your institution states it | Kā to nosaka jūsu iestāde | Как его определяет ваше учреждение |
| `qinfo.hint.complaint` | The data protection authority of the country | Valsts datu aizsardzības iestāde | Орган страны по защите данных |
| `qinfo.hint.contact` | An address that is read | Adrese, ko kāds lasa | Адрес, который читают |
| `qinfo.hint.kept` | Where and in which form | Kur un kādā veidā | Где и в каком виде |
| `qinfo.hint.office` | Data protection officer, ethics committee | Datu aizsardzības speciālists, ētikas komiteja | Ответственный за защиту данных, этический комитет |
| `qinfo.hint.purpose` | In words that everybody understands | Visiem saprotamiem vārdiem | Словами, понятными каждому |
| `qinfo.hint.recipients` | People, institutions, other countries | Cilvēki, iestādes, citas valstis | Люди, учреждения, другие страны |
| `qinfo.hint.responsible` | Name and institution | Vārds, uzvārds un iestāde | Имя и учреждение |
| `qinfo.hint.rights` | To see, correct and delete, and what limits it | Redzēt, labot, dzēst un kas to ierobežo | Увидеть, исправить, удалить и что это ограничивает |
| `qinfo.hint.withdraw` | To whom the code of the answers is sent, or why it is not possible | Kam sūta atbilžu kodu vai kāpēc tas nav iespējams | Кому отправить код ответов или почему это невозможно |
| `qinfo.kept_until` | Last day on which they are kept | Pēdējā glabāšanas diena | Последний день хранения |
| `qinfo.locked` | First the key. | Vispirms atslēga. | Сначала ключ. |
| `qinfo.missing` | Still missing: {what}. | Vēl trūkst: {what}. | Ещё не хватает: {what}. |
| `qinfo.more` | When answers can be traced to a person | Ja atbildes var saistīt ar cilvēku | Если ответы можно связать с человеком |
| `qinfo.more.body` | Then the GDPR (Art. 13) asks for these too. The program cannot know whether yours can. | Tad VDAR (13. pants) prasa arī šo. Programma nevar zināt, vai jūsējās var. | Тогда GDPR (ст. 13) требует и этого. Программа не может знать, можно ли связать ваши. |
| `qinfo.more.empty` | Left empty: {what}. | Atstāts tukšs: {what}. | Оставлено пустым: {what}. |
| `qinfo.need.choice` | words for each thing that can be refused | vārdi par katru lietu, ko var atteikt | слова о каждом пункте, от которого можно отказаться |
| `qinfo.need.kept_over` | a day of keeping that is not over | glabāšanas diena, kas nav pagājusi | день хранения, который ещё не прошёл |
| `qinfo.need.kept_until` | the last day on which the answers are kept | pēdējā glabāšanas diena | последний день хранения |
| `qinfo.need.withdraw_late` | a day for taking back that is not after the last day of keeping | atsaukšanas diena, kas nav pēc glabāšanas beigām | день отзыва не позже конца хранения |
| `qinfo.need.withdraw_over` | a day for taking back that is not over | atsaukšanas diena, kas nav pagājusi | день отзыва, который ещё не прошёл |
| `qinfo.title` | Information for participants | Informācija dalībniekiem | Информация для участников |
| `qinfo.withdraw.can` | Answers can be taken back | Atbildes var atsaukt | Ответы можно отозвать |
| `qinfo.withdraw_until` | Last day for taking answers back | Pēdējā diena atbilžu atsaukšanai | Последний день для отзыва |
| `qlook.advance` | After an answer the next question comes by itself | Pēc atbildes nākamais jautājums parādās pats | После ответа следующий вопрос появляется сам |
| `qlook.advance.body` | Only where one question stands on a screen, after a tap on one answer. Never while somebody types or chooses several. Participants are told, and can switch it off. | Tikai tad, ja ekrānā ir viens jautājums, pēc pieskāriena vienai atbildei. Nekad, kamēr kāds raksta vai izvēlas vairākas. Dalībniekiem par to tiek pateikts, un viņi to var izslēgt. | Только когда на экране один вопрос, после касания одного ответа. Никогда, пока человек пишет или выбирает несколько. Участникам об этом говорится, и они могут это выключить. |
| `qlook.answers.framed` | In frames | Rāmīšos | В рамках |
| `qlook.answers.plain` | On an axis | Uz ass | На оси |
| `qlook.back` | Back | Atpakaļ | Назад |
| `qlook.background` | Background picture | Fona attēls | Фоновая картинка |
| `qlook.background.body` | It is seen around the text, never behind it. Pictures are written anew: a place or a name that a camera noted does not travel along. | To redz ap tekstu, nekad zem tā. Attēli tiek ierakstīti no jauna: vieta vai vārds, ko atzīmējusi kamera, līdzi netiek. | Она видна вокруг текста, но никогда не под ним. Картинки записываются заново: место или имя, отмеченные камерой, не передаются. |
| `qlook.body` | How the questionnaire looks to participants. The questions, their order, the codes, the scoring and the rules stay as they are. | Kā anketa izskatās dalībniekiem. Jautājumi, to secība, kodi, skalu aprēķins un nosacījumi nemainās. | Как анкету видят участники. Вопросы, их порядок, коды, подсчёт шкал и условия не меняются. |
| `qlook.buttons.filled` | Filled | Aizpildītas | Залитые |
| `qlook.buttons.outlined` | Outlined | Ar kontūru | Контурные |
| `qlook.colour.accent` | Headings and buttons | Virsraksti un pogas | Заголовки и кнопки |
| `qlook.colour.card` | Behind fields | Zem laukiem | Под полями |
| `qlook.colour.chosen` | Behind a chosen answer | Zem izvēlētās atbildes | Под выбранным ответом |
| `qlook.colour.edge` | Edges of fields | Lauku malas | Края полей |
| `qlook.colour.focus` | Frame of what has the keyboard | Tastatūras fokusa rāmis | Рамка того, что под клавиатурой |
| `qlook.colour.ink` | Questions | Jautājumi | Вопросы |
| `qlook.colour.line` | Lines | Līnijas | Линии |
| `qlook.colour.muted` | Hints | Norādes | Подсказки |
| `qlook.colour.on` | Words on buttons | Teksts uz pogām | Текст на кнопках |
| `qlook.colour.page` | Background | Fons | Фон |
| `qlook.colour.text` | Other text | Pārējais teksts | Остальной текст |
| `qlook.colour.wrong` | For example #163a5f | Piemēram, #163a5f | Например, #163a5f |
| `qlook.colours` | Colours | Krāsas | Цвета |
| `qlook.colours.body` | Three colours decide; the others follow from them. A colour is written with # and six digits. | Izšķir trīs krāsas, pārējās izriet no tām. Krāsu raksta ar # un sešiem cipariem vai burtiem. | Решают три цвета, остальные следуют из них. Цвет записывается знаком # и шестью цифрами или буквами. |
| `qlook.colours.dark` | Colours of the dark look | Tumšā izskata krāsas | Цвета тёмного вида |
| `qlook.colours.light` | Colours of the light look | Gaišā izskata krāsas | Цвета светлого вида |
| `qlook.colours.more` | Every colour on its own | Katra krāsa atsevišķi | Каждый цвет отдельно |
| `qlook.contrast.good` | Everything that has to be read has the contrast that WCAG 2.2 asks for (level AA). | Visam, kas jāizlasa, ir kontrasts, ko prasa WCAG 2.2 (AA līmenis). | У всего, что нужно прочитать, контраст, которого требует WCAG 2.2 (уровень AA). |
| `qlook.contrast.low` | {front} on “{behind}”: {ratio} : 1, and {least} : 1 is needed. | {front} uz „{behind}”: {ratio} : 1, bet vajag {least} : 1. | {front} на «{behind}»: {ratio} : 1, а нужно {least} : 1. |
| `qlook.contrast.mend` | Take the nearest colours that can be read | Izmantot tuvākās izlasāmās krāsas | Взять ближайшие читаемые цвета |
| `qlook.contrast.stops` | Below 3 : 1 nobody can read it: with these colours no file for participants is made. | Zem 3 : 1 to neviens nevar izlasīt: ar šīm krāsām dalībnieku fails netiek veidots. | Ниже 3 : 1 прочитать не может никто: с такими цветами файл для участников не создаётся. |
| `qlook.contrast.title` | Hard to read | Grūti izlasāms | Трудно прочитать |
| `qlook.count` | Screens for somebody who is asked everything: {count}. | Ekrāni cilvēkam, kuram uzdod visus jautājumus: {count}. | Экранов у человека, которому задают все вопросы: {count}. |
| `qlook.density.airy` | Airy | Plašas | Просторно |
| `qlook.density.close` | Close | Ciešas | Плотно |
| `qlook.density.normal` | Normal | Parastas | Обычно |
| `qlook.end.body` | They stand below the steps for giving the file back. | Tie ir zem norādēm, kā atdot failu. | Они стоят под шагами, как передать файл. |
| `qlook.end.heading` | Heading of the end | Beigu virsraksts | Заголовок конца |
| `qlook.end.text` | Words of thanks | Pateicības vārdi | Слова благодарности |
| `qlook.error.choice` | It names a choice that does not exist: {name} | Tajā minēta izvēle, kādas nav: {name} | В нём названо то, чего нет: {name} |
| `qlook.error.colour` | One colour is not written with # and six digits: {name} | Kāda krāsa nav uzrakstīta ar # un sešām zīmēm: {name} | Один цвет записан не знаком # и шестью цифрами: {name} |
| `qlook.error.colours` | Colours are missing in it ({name}). | Tajā trūkst krāsu ({name}). | В нём не хватает цветов ({name}). |
| `qlook.error.format` | This is no way of showing that the program knows. | Šādu rādīšanas veidu programma nepazīst. | Такого вида показа программа не знает. |
| `qlook.error.logo_says` | Say what the logo shows. | Uzrakstiet, kas redzams logotipā. | Напишите, что на логотипе. |
| `qlook.error.newer` | A newer version of the program made it. | To veidojusi jaunāka programmas versija. | Его создала более новая версия программы. |
| `qlook.error.number` | {name} has to lie between {least} and {most}. | {name} jābūt no {least} līdz {most}. | {name} должно быть от {least} до {most}. |
| `qlook.error.picture` | This is not a picture that the program can use. PNG, JPEG and WebP fit. | Šādu attēlu programma nevar izmantot. Der PNG, JPEG un WebP. | Такую картинку программа использовать не может. Подходят PNG, JPEG и WebP. |
| `qlook.error.picture_large` | This picture does not get small enough for the page ({most} KB). | Šo attēlu nevar pietiekami samazināt lapai ({most} KB). | Эту картинку не удаётся достаточно уменьшить для страницы ({most} КБ). |
| `qlook.error.theme` | This is not a theme file. | Šis nav motīva fails. | Это не файл темы. |
| `qlook.error.theme_name` | A theme needs a name of up to {most} characters. | Motīvam vajag nosaukumu līdz {most} rakstzīmēm. | Теме нужно название до {most} знаков. |
| `qlook.error.unknown` | It holds something that this program does not know: {name} | Tajā ir kas tāds, ko šī programma nepazīst: {name} | В нём есть то, чего эта программа не знает: {name} |
| `qlook.error.words_long` | This text is too long: at most {most} characters. | Šis teksts ir pārāk garš: ne vairāk kā {most} rakstzīmju. | Этот текст слишком длинный: не больше {most} знаков. |
| `qlook.family.book` | Cambria | Cambria | Cambria |
| `qlook.family.sans` | Arial | Arial | Arial |
| `qlook.family.serif` | Georgia | Georgia | Georgia |
| `qlook.family.system` | Of the device | Ierīces burti | Как на устройстве |
| `qlook.letters.headings` | Letters of headings | Virsrakstu burti | Буквы заголовков |
| `qlook.letters.lines` | Space between lines | Atstarpe starp rindām | Расстояние между строками |
| `qlook.letters.size` | Size | Lielums | Размер |
| `qlook.letters.spacing` | Space between letters | Atstarpe starp burtiem | Расстояние между буквами |
| `qlook.letters.text` | Letters | Burti | Буквы |
| `qlook.limits` | Rules of a standardised instrument | Standartizēta instrumenta noteikumi | Правила стандартизированной методики |
| `qlook.limits.beyond` | This look goes beyond the rules of the instrument: {what}. | Šis izskats pārsniedz instrumenta noteikumus: {what}. | Этот вид выходит за правила методики: {what}. |
| `qlook.limits.beyond.no_advance` | going on by itself | pāreja pati no sevis | переход сам по себе |
| `qlook.limits.beyond.no_pictures` | pictures | attēli | картинки |
| `qlook.limits.beyond.ways` | the way of showing | rādīšanas veids | вид показа |
| `qlook.limits.body` | Some instruments say in their manual or licence how they may be shown. What you state here is noted with every form and named in the report. | Daži instrumenti rokasgrāmatā vai licencē nosaka, kā tos drīkst rādīt. Šeit norādītais tiek atzīmēts pie katras formas un minēts pārskatā. | У некоторых методик в руководстве или лицензии сказано, как их можно показывать. То, что вы укажете здесь, отмечается у каждой формы и называется в отчёте. |
| `qlook.limits.has` | This questionnaire has such rules | Šai anketai ir šādi noteikumi | У этой анкеты есть такие правила |
| `qlook.limits.no_advance` | The next question must not come by itself | Nākamais jautājums nedrīkst parādīties pats | Следующий вопрос не должен появляться сам |
| `qlook.limits.no_pictures` | No pictures | Bez attēliem | Без картинок |
| `qlook.limits.open` | I go beyond them on purpose. The form and the report say so. | Es apzināti tos pārsniedzu. Forma un pārskats to pasaka. | Я намеренно выхожу за них. Форма и отчёт это скажут. |
| `qlook.limits.source` | Where that is written | Kur tas rakstīts | Где это написано |
| `qlook.limits.stops` | Until you confirm it, no file for participants is made. | Kamēr to neapstiprināsiet, dalībnieku fails netiks veidots. | Пока вы это не подтвердите, файл для участников не создаётся. |
| `qlook.limits.ways` | It may be shown | To drīkst rādīt | Её можно показывать |
| `qlook.logo` | Logo | Logotips | Логотип |
| `qlook.logo.allowed` | Who allowed you to use it | Kas atļāva to izmantot | Кто разрешил его использовать |
| `qlook.logo.choose` | Choose a picture… | Izvēlēties attēlu… | Выбрать картинку… |
| `qlook.logo.rights` | A name or a sign of an institution needs its permission. | Iestādes nosaukumam vai zīmei vajag tās atļauju. | Для названия или знака учреждения нужно его разрешение. |
| `qlook.logo.says` | What it shows, for people who do not see it | Kas tajā redzams, cilvēkiem, kuri to neredz | Что на нём, для людей, которые его не видят |
| `qlook.of_version` | This is the look of the next file for participants. Files that were given out keep theirs. | Šis ir nākamā dalībnieku faila izskats. Jau izdotie faili savu izskatu saglabā. | Это вид следующего файла для участников. Уже выданные файлы остаются какими были. |
| `qlook.open` | Appearance… | Izskats… | Внешний вид… |
| `qlook.picture.remove` | Remove | Noņemt | Убрать |
| `qlook.picture.there` | A picture is chosen ({size} KB). | Attēls ir izvēlēts ({size} KB). | Картинка выбрана ({size} КБ). |
| `qlook.pixels` | {value} px | {value} px | {value} px |
| `qlook.preview` | What participants see | Ko redz dalībnieki | Что видят участники |
| `qlook.preview.body` | It opens in your browser: the page that participants get, as a phone, a tablet and a computer. It follows every change that you make here. Nothing leaves this computer, and nothing is saved. | Tas atveras pārlūkprogrammā: lapa, ko saņem dalībnieki, kā tālrunī, planšetē un datorā. Tas seko katrai jūsu izmaiņai. Nekas nepamet šo datoru, un nekas netiek saglabāts. | Он откроется в браузере: страница, которую получают участники, как на телефоне, планшете и компьютере. Он повторяет каждое ваше изменение. Ничего не покидает этот компьютер и ничего не сохраняется. |
| `qlook.preview.failed` | The preview could not be opened: {error} | Priekšskatījumu neizdevās atvērt: {error} | Не удалось открыть предпросмотр: {error} |
| `qlook.preview.incomplete` | The questionnaire is not complete yet. The preview shows it as soon as nothing has to be corrected. | Anketa vēl nav pabeigta. Priekšskatījums to rādīs, tiklīdz nekas nebūs jālabo. | Анкета ещё не закончена. Предпросмотр покажет её, как только исправлять будет нечего. |
| `qlook.preview.open` | Open the live preview | Atvērt tiešo priekšskatījumu | Открыть живой предпросмотр |
| `qlook.preview.opened` | The preview is open in your browser and follows your changes. | Priekšskatījums ir atvērts pārlūkprogrammā un seko izmaiņām. | Предпросмотр открыт в браузере и повторяет изменения. |
| `qlook.progress` | Progress | Norise | Ход |
| `qlook.progress.bar` | Bar | Josla | Полоса |
| `qlook.progress.show` | Show participants where they are | Rādīt dalībniekiem, kur viņi ir | Показывать участникам, где они находятся |
| `qlook.progress.steps` | Steps | Soļi | Шаги |
| `qlook.progress.words` | Numbers only | Tikai skaitļi | Только числа |
| `qlook.propose` | {section}: {count} statements in a row have the same answers. The compact scale saves most of the scrolling on a phone. | {section}: {count} apgalvojumiem pēc kārtas ir vienādas atbildes. Kompaktā skala tālrunī ietaupa lielāko daļu ritināšanas. | {section}: у {count} утверждений подряд одинаковые ответы. Компактная шкала избавляет на телефоне от большей части прокрутки. |
| `qlook.propose.use` | Show it compact | Rādīt kompakti | Показать компактно |
| `qlook.saved` | Saved | Saglabāts | Сохранено |
| `qlook.scheme.dark` | Dark | Tumšs | Тёмная |
| `qlook.scheme.device` | As the device says | Kā iestatīts ierīcē | Как настроено на устройстве |
| `qlook.scheme.light` | Light | Gaišs | Светлая |
| `qlook.sections` | Sections in their own way | Sadaļas ar savu veidu | Разделы со своим видом |
| `qlook.sections.as_all` | Like the rest | Kā pārējās | Как остальные |
| `qlook.sections.unnamed` | Questions from “{question}” | Jautājumi, sākot ar „{question}” | Вопросы, начиная с «{question}» |
| `qlook.shape` | Letters and shape | Burti un forma | Буквы и форма |
| `qlook.shape.answers` | Answers | Atbildes | Ответы |
| `qlook.shape.buttons` | Buttons | Pogas | Кнопки |
| `qlook.shape.corners` | Corners | Stūri | Углы |
| `qlook.shape.density` | Space around questions | Atstarpes ap jautājumiem | Отступы вокруг вопросов |
| `qlook.shape.width` | Width of the text | Teksta platums | Ширина текста |
| `qlook.theme` | Theme | Motīvs | Тема |
| `qlook.theme.changed` | {name}, changed | {name}, mainīts | {name}, изменена |
| `qlook.theme.drop` | Take it off the list | Izņemt no saraksta | Убрать из списка |
| `qlook.theme.keep` | Keep as my theme… | Saglabāt kā savu motīvu… | Сохранить как свою тему… |
| `qlook.theme.kept` | Kept: {name}. You can use it for other questionnaires. | Saglabāts: {name}. To var izmantot citām anketām. | Сохранено: {name}. Тему можно использовать для других анкет. |
| `qlook.theme.name` | Name of the theme | Motīva nosaukums | Название темы |
| `qlook.theme.opened` | Theme opened: {name} | Motīvs atvērts: {name} | Тема открыта: {name} |
| `qlook.theme.own` | Your themes | Jūsu motīvi | Ваши темы |
| `qlook.theme.read` | Open a theme file… | Atvērt motīva failu… | Открыть файл темы… |
| `qlook.theme.what` | A theme holds colours, letters, spaces and pictures: no questions, no answers, and nothing that runs. | Motīvā ir krāsas, burti, atstarpes un attēli: ne jautājumu, ne atbilžu un nekā, kas darbojas pats. | В теме цвета, буквы, отступы и картинки: ни вопросов, ни ответов и ничего, что запускается. |
| `qlook.theme.write` | Save as a file… | Saglabāt failā… | Сохранить в файл… |
| `qlook.theme.written` | Theme saved: {path} | Motīvs saglabāts: {path} | Тема сохранена: {path} |
| `qlook.title` | Appearance | Izskats | Внешний вид |
| `qlook.way` | How the questions are shown | Kā tiek rādīti jautājumi | Как показываются вопросы |
| `qlook.way.classic` | As written | Kā uzrakstīts | Как написано |
| `qlook.way.classic.body` | The pages as they were written, all sections of a page under each other. | Lapas, kā tās uzrakstītas: visas lapas sadaļas cita zem citas. | Страницы, как они написаны: все разделы страницы друг под другом. |
| `qlook.way.compact` | Compact scale | Kompaktā skala | Компактная шкала |
| `qlook.way.compact.body` | Statements with the same answers stand under each other, their answers side by side. For long scales. Where a finger would not hit an answer, the list comes back by itself. | Apgalvojumi ar vienādām atbildēm ir cits zem cita, bet atbildes blakus. Garām skalām. Ja atbildei ar pirkstu nevarētu trāpīt, saraksts atgriežas pats. | Утверждения с одинаковыми ответами стоят друг под другом, ответы рядом. Для длинных шкал. Там, где пальцем в ответ не попасть, сам возвращается список. |
| `qlook.way.evidence` | Nobody has shown that a scale measures the same in two ways of showing. The program notes the way with every response. For one study, choose one way. | Neviens nav pierādījis, ka skala divos rādīšanas veidos mēra vienu un to pašu. Programma veidu atzīmē pie katras atbildes. Vienam pētījumam izvēlieties vienu veidu. | Никто не показал, что в двух видах показа шкала измеряет одно и то же. Программа отмечает вид у каждого ответа. Для одного исследования выберите один вид. |
| `qlook.way.section` | By section | Pa sadaļām | По разделам |
| `qlook.way.section.body` | One section on a screen, answers as a list. Suits most questionnaires. | Vienā ekrānā viena sadaļa, atbildes sarakstā. Der lielākajai daļai anketu. | На экране один раздел, ответы списком. Подходит большинству анкет. |
| `qlook.way.single` | One question | Pa vienam jautājumam | По одному вопросу |
| `qlook.way.single.body` | One question on a screen, nothing to scroll. For short questionnaires; for a long scale it means many screens. | Vienā ekrānā viens jautājums, nav jāritina. Īsām anketām; garai skalai tas nozīmē daudz ekrānu. | На экране один вопрос, прокручивать не нужно. Для коротких анкет; для длинной шкалы это много экранов. |
| `qlook.welcome` | Welcome and end | Sākums un beigas | Приветствие и конец |
| `qlook.welcome.begin` | Button that begins | Sākuma poga | Кнопка начала |
| `qlook.welcome.body` | Your own words, in the language of the questionnaire. What a participant has to be told is written with the file and always shown: no look hides it. | Jūsu vārdi anketas valodā. Tas, kas dalībniekam jāzina, tiek uzrakstīts pie faila un vienmēr rādīts: neviens izskats to neslēpj. | Ваши слова на языке анкеты. То, что участник должен знать, пишется при файле и показывается всегда: никакой вид этого не скрывает. |
| `qlook.welcome.heading` | Heading of the welcome | Sākuma virsraksts | Заголовок приветствия |
| `qlook.welcome.text` | Words of welcome | Ievada vārdi | Слова приветствия |
| `qlook.window.computer` | Computer | Dators | Компьютер |
| `qlook.window.imitates` | These are sizes of screens in your browser, not the devices themselves. | Tie ir ekrānu izmēri jūsu pārlūkprogrammā, nevis pašas ierīces. | Это размеры экранов в вашем браузере, а не сами устройства. |
| `qlook.window.phone` | Phone | Tālrunis | Телефон |
| `qlook.window.restart` | From the beginning | No sākuma | С начала |
| `qlook.window.small` | Small phone | Mazs tālrunis | Маленький телефон |
| `qlook.window.tablet` | Tablet | Planšete | Планшет |
| `qlook.window.title` | Preview: {title} | Priekšskatījums: {title} | Предпросмотр: {title} |
| `qlook.window.turn` | Turn on its side | Pagriezt sāniski | Повернуть набок |
| `qlook.window.waits` | The program is not answering. The preview shows the last state. | Programma neatbild. Priekšskatījumā redzams pēdējais stāvoklis. | Программа не отвечает. Показано последнее состояние. |
| `rp.choices.body` | You can say no to each of these and still take part. If you choose nothing, it counts as no. | Uz katru no šiem punktiem varat atbildēt ar „nē” un tomēr piedalīties. Ja neko neizvēlēsieties, tas tiks uzskatīts par „nē”. | На каждый из этих пунктов можно ответить «нет» и всё равно участвовать. Если ничего не выбрать, это считается ответом «нет». |
| `rp.choices.title` | Your choices | Jūsu izvēles | Ваш выбор |
| `rp.done.number_never` | It is random and says nothing about you. | Tas ir nejaušs un neko nestāsta par jums. | Он случайный и ничего о вас не говорит. |
| `rp.place` | {page} of {pages} | {page} no {pages} | {page} из {pages} |
| `rp.receipt.done` | The receipt is saved. It holds the code and none of your answers. | Apliecinājums ir saglabāts. Tajā ir kods, bet nav jūsu atbilžu. | Подтверждение сохранено. В нём есть код и нет ваших ответов. |
| `rp.receipt.none` | This receipt holds none of your answers. Give the code to nobody but the researcher. | Šajā apliecinājumā nav jūsu atbilžu. Kodu dodiet tikai pētniekam. | В этом подтверждении нет ваших ответов. Код сообщайте только исследователю. |
| `rp.receipt.save` | Save a receipt | Saglabāt apliecinājumu | Сохранить подтверждение |
| `rp.receipt.saved` | Answers saved as a file: {day}. | Atbildes saglabātas failā: {day}. | Ответы сохранены в файл: {day}. |
| `rp.start.advance` | After a tap on an answer the next question comes by itself. You can always go back. | Pēc pieskāriena atbildei nākamais jautājums parādās pats. Vienmēr var atgriezties. | После касания ответа следующий вопрос появляется сам. Вернуться можно всегда. |
| `rp.told.asked` | What you are asked, and how long it takes | Kas jums tiek jautāts un cik ilgi tas aizņem | О чём вас спрашивают и сколько это занимает |
| `rp.told.basis` | The legal basis for using your data | Juridiskais pamats jūsu datu izmantošanai | Правовое основание использования ваших данных |
| `rp.told.complaint` | Where you can complain | Kur var sūdzēties | Куда можно пожаловаться |
| `rp.told.contact` | How to reach them | Kā sazināties | Как связаться |
| `rp.told.kept` | How long your answers are kept | Cik ilgi jūsu atbildes tiek glabātas | Как долго хранятся ваши ответы |
| `rp.told.kept_until` | They are kept until {day} at the latest. | Pēdējā glabāšanas diena: {day}. | Они хранятся не дольше чем до {day}. |
| `rp.told.office` | Whom else you can ask | Kam vēl var jautāt | К кому ещё можно обратиться |
| `rp.told.purpose` | What the study is for | Kāpēc notiek pētījums | Зачем проводится исследование |
| `rp.told.recipients` | Who receives your answers | Kas saņem jūsu atbildes | Кто получит ваши ответы |
| `rp.told.responsible` | Who is responsible | Kas ir atbildīgs | Кто отвечает за исследование |
| `rp.told.rights` | Your rights | Jūsu tiesības | Ваши права |
| `rp.told.title` | About this study | Par šo pētījumu | Об этом исследовании |
| `rp.told.withdraw` | Taking your answers back | Atbilžu atsaukšana | Как отозвать ответы |
| `rp.told.withdraw_never` | Once you have given the file back, your answers cannot be taken back. | Kad fails ir atdots, atbildes vairs nevar atsaukt. | После того как файл передан, отозвать ответы нельзя. |
| `rp.told.withdraw_until` | You can take your answers back until {day}. The researcher needs the code that you see at the end. | Pēdējā diena, kad atbildes var atsaukt: {day}. Pētniekam vajadzēs kodu, ko redzēsiet beigās. | Отозвать ответы можно до {day}. Исследователю понадобится код, который вы увидите в конце. |

## The care of the answers (D56C)

| Key | English | Latvian | Russian |
|---|---|---|---|
| `project.rows_gone` | Answers that had been taken back were in this project. Their rows are deleted, and the results are marked. | Šajā projektā bija atbildes, kas jau atsauktas. To rindas ir dzēstas, un rezultāti ir atzīmēti. | В этом проекте были уже отозванные ответы. Их строки удалены, результаты помечены. |
| `project.stale.deleted` | {count} of its {of} responses were deleted when their time was over | atbildes, kas dzēstas, beidzoties glabāšanas laikam: {count} no {of} | удалено ответов по окончании срока хранения: {count} из {of} |
| `project.stale.withdrawn` | {count} of its {of} responses were taken back later | atbildes, kas vēlāk atsauktas: {count} no {of} | позже отозвано ответов: {count} из {of} |
| `qcame.before` | the page of the trial build: {count} | izmēģinājuma versijas lapa: {count} | страница пробной версии: {count} |
| `qcame.beyond` | “{title}”: form {number} goes beyond the rules of the instrument ({source}): {what}. The researcher allowed it. | „{title}“: forma {number} pārsniedz instrumenta noteikumus ({source}): {what}. Pētnieks to atļāva. | «{title}»: форма {number} выходит за правила методики ({source}): {what}. Исследователь это разрешил. |
| `qcame.beyond.no_advance` | going on by itself | automātiska pāreja | автоматический переход |
| `qcame.beyond.no_pictures` | a picture behind the questions | attēls aiz jautājumiem | изображение за вопросами |
| `qcame.beyond.ways` | the way of showing | rādīšanas veids | способ показа |
| `qcame.came` | {files} came as files from the page for participants, {here} were given on the researcher's computer | no dalībnieku lapas failiem {files}, pētnieka datorā {here} | файлами со страницы для участников {files}, на компьютере исследователя {here} |
| `qcame.form` | form {number}, {way}, theme {theme}, made on {day}: {count} | forma {number}, {way}, tēma {theme}, izveidota {day}: {count} | форма {number}, {way}, тема {theme}, создана {day}: {count} |
| `qcame.forms` | The questions were shown in this form: {forms}. | Jautājumi tika rādīti šādā formā: {forms}. | Вопросы показывались в такой форме: {forms}. |
| `qcame.forms_several` | The questions were shown in several forms: {forms}. | Jautājumi tika rādīti vairākās formās: {forms}. | Вопросы показывались в нескольких формах: {forms}. |
| `qcame.no_source` | no source given | avots nav norādīts | источник не указан |
| `qcame.not_same` | “{title}”: the questions were shown in more than one form. Whether the forms measure the same was not examined here. | „{title}“: jautājumi tika rādīti vairāk nekā vienā formā. Vai formas mēra to pašu, šeit nav pētīts. | «{title}»: вопросы показывались больше чем в одной форме. Измеряют ли эти формы одно и то же, здесь не проверялось. |
| `qcame.time_over` | “{title}”: responses that were deleted when their time of keeping was over: {count}. The results that stay cannot be calculated again. | „{title}“: atbildes, kas dzēstas, beidzoties glabāšanas laikam: {count}. Atlikušos rezultātus vairs nevar pārrēķināt. | «{title}»: ответов, удалённых по окончании срока хранения: {count}. Оставшиеся результаты больше нельзя пересчитать. |
| `qcame.unknown` | a form made on another computer: {count} | citā datorā izveidota forma: {count} | форма, созданная на другом компьютере: {count} |
| `qcame.version` | Questionnaire “{title}”, version {version}: {count} responses | Anketa „{title}“, versija {version}: atbildes {count} | Анкета «{title}», версия {version}: ответов {count} |
| `qcame.way.classic` | as written | kā uzrakstīts | как написано |
| `qcame.way.compact` | compact scale | kompakta skala | компактная шкала |
| `qcame.way.section` | by section | pa sadaļām | по разделам |
| `qcame.way.single` | one question at a time | pa vienam jautājumam | по одному вопросу |
| `qcame.withdrawn` | “{title}”: responses that participants took back: {count}. They are deleted; results that were calculated with them are marked. | „{title}“: dalībnieku atsauktās atbildes: {count}. Tās ir dzēstas; ar tām aprēķinātie rezultāti ir atzīmēti. | «{title}»: ответов, отозванных участниками: {count}. Они удалены; рассчитанные с ними результаты помечены. |
| `qcare.back` | Take a response back… | Atsaukt atbildi… | Отозвать ответ… |
| `qcare.back.body` | A participant can send you the code from the receipt. The program finds the response, says what will happen, and does not show the answers. Leaving somebody out after a look at the results is something else, and not done here. | Dalībnieks var jums atsūtīt apliecinājuma kodu. Programma atrod atbildi, pasaka, kas notiks, un atbildes nerāda. Izslēgt kādu pēc rezultātu apskatīšanas ir kas cits, un šeit tas netiek darīts. | Участник может прислать вам код из подтверждения. Программа находит ответ, говорит, что произойдёт, и сами ответы не показывает. Исключить кого-то после просмотра результатов — это другое, и здесь этого не делают. |
| `qcare.back.code` | Code from the receipt | Kods no apliecinājuma | Код из подтверждения |
| `qcare.back.do` | Delete this response | Dzēst šo atbildi | Удалить этот ответ |
| `qcare.back.done` | Response no. {number} is deleted. Rows taken out of projects: {rows}. Results marked: {results}. | Atbilde Nr. {number} ir dzēsta. No projektiem izņemtās rindas: {rows}. Atzīmētie rezultāti: {results}. | Ответ № {number} удалён. Строк убрано из проектов: {rows}. Помечено результатов: {results}. |
| `qcare.back.found` | Response no. {number}, given on {day} | Atbilde Nr. {number}, sniegta {day} | Ответ № {number}, дан {day} |
| `qcare.back.found.file` | It came as a file. | Tā saņemta kā fails. | Он пришёл файлом. |
| `qcare.back.found.here` | It was given on this computer. | Tā sniegta šajā datorā. | Его дали на этом компьютере. |
| `qcare.back.hint` | The whole mail can be put in as well. | Var ielikt arī visu vēstuli. | Можно вставить и всё письмо целиком. |
| `qcare.back.look` | Find the response | Atrast atbildi | Найти ответ |
| `qcare.back.title` | Take a response back | Atbildes atsaukšana | Отзыв ответа |
| `qcare.back.until.never` | This person was told that answers cannot be taken back. The decision is yours. | Šim cilvēkam tika teikts, ka atbildes nevar atsaukt. Lēmums ir jūsu. | Этому человеку сказали, что ответы нельзя отозвать. Решение за вами. |
| `qcare.back.until.past` | This person was told that answers can be taken back until {day}. That day is over; the decision is yours. | Šim cilvēkam tika teikts, ka atbildes var atsaukt līdz {day}. Šī diena ir pagājusi; lēmums ir jūsu. | Этому человеку сказали, что ответы можно отозвать до {day}. Этот день прошёл; решение за вами. |
| `qcare.busy` | Working. Please do not close the program. | Notiek darbs. Lūdzu, neaizveriet programmu. | Идёт работа. Пожалуйста, не закрывайте программу. |
| `qcare.end` | Delete all answers… | Dzēst visas atbildes… | Удалить все ответы… |
| `qcare.end.do` | Delete all answers | Dzēst visas atbildes | Удалить все ответы |
| `qcare.end.done` | Deleted: responses {responses}, rows in projects {rows}. Results that stay, marked: {results}. The key is gone. | Dzēsts: atbildes {responses}, rindas projektos {rows}. Palikušie atzīmētie rezultāti: {results}. Atslēga ir dzēsta. | Удалено: ответов {responses}, строк в проектах {rows}. Осталось помеченных результатов: {results}. Ключ удалён. |
| `qcare.end.title` | The end of this study | Šī pētījuma beigas | Конец этого исследования |
| `qcare.end.yes` | I understand that this cannot be undone | Es saprotu, ka to nevar atsaukt | Я понимаю, что это нельзя отменить |
| `qcare.ended` | The answers of this study were deleted on {day}, and its key with them. | Šī pētījuma atbildes un atslēga tika dzēstas {day}. | Ответы этого исследования и его ключ удалены {day}. |
| `qcare.error.already` | This response was already deleted on {day}. Its number was {number}. | Šī atbilde jau tika dzēsta {day}. Tās numurs bija {number}. | Этот ответ уже удалён {day}. Его номер был {number}. |
| `qcare.error.busy` | Another window of the program is at work. Try again in a moment. Nothing was changed. | Strādā cits programmas logs. Pēc brīža mēģiniet vēlreiz. Nekas netika mainīts. | Сейчас работает другое окно программы. Попробуйте ещё раз через минуту. Ничего не изменено. |
| `qcare.error.code_length` | This code has {count} signs; it needs {signs}. | Šajā kodā ir {count} zīmes; vajag {signs}. | В этом коде {count} знаков, а нужно {signs}. |
| `qcare.error.elsewhere` | This code belongs to “{title}”, version {version}. Open that one. | Šis kods pieder anketai „{title}“, versija {version}. Atveriet to. | Этот код относится к анкете «{title}», версия {version}. Откройте её. |
| `qcare.error.no_code` | There is no code in this text. A code has {signs} signs, for example 3F2A-90BC-00D1-E7F4. | Šajā tekstā koda nav. Kodā ir {signs} zīmes, piemēram, 3F2A-90BC-00D1-E7F4. | В этом тексте нет кода. В коде {signs} знаков, например 3F2A-90BC-00D1-E7F4. |
| `qcare.error.no_space` | There is not enough room on the disk; {megabytes} MB are needed. Nothing was changed. | Diskā nepietiek vietas; vajag {megabytes} MB. Nekas netika mainīts. | На диске мало места, нужно {megabytes} МБ. Ничего не изменено. |
| `qcare.error.not_writable` | A file cannot be written: {error}. Nothing was changed. | Failā nevar rakstīt: {error}. Nekas netika mainīts. | В файл нельзя записать: {error}. Ничего не изменено. |
| `qcare.error.project_open` | The project “{title}” is open in another window. Close it there and try again. Nothing was changed. | Projekts „{title}“ ir atvērts citā logā. Aizveriet to tur un mēģiniet vēlreiz. Nekas netika mainīts. | Проект «{title}» открыт в другом окне. Закройте его там и попробуйте ещё раз. Ничего не изменено. |
| `qcare.error.several_codes` | There is more than one code in this text. Take them one after the other. | Šajā tekstā ir vairāki kodi. Ņemiet tos pa vienam. | В этом тексте несколько кодов. Берите их по одному. |
| `qcare.error.several_responses` | More than one response begins with this code. Nothing was changed. | Ar šo kodu sākas vairākas atbildes. Nekas netika mainīts. | С этого кода начинается несколько ответов. Ничего не изменено. |
| `qcare.error.unknown` | There is no response with the code {code} here. Perhaps its file was not taken in yet; then delete that file. | Šeit nav atbildes ar kodu {code}. Varbūt tās fails vēl nav ieņemts; tad dzēsiet šo failu. | Ответа с кодом {code} здесь нет. Возможно, его файл ещё не приняли; тогда удалите этот файл. |
| `qcare.forms` | How the questions were shown | Kā jautājumi tika rādīti | Как показывались вопросы |
| `qcare.forms.before` | page of the trial build: {count} | izmēģinājuma versijas lapa: {count} | страница пробной версии: {count} |
| `qcare.forms.form` | form {number} ({way}; {theme}): {count} | forma {number} ({way}; {theme}): {count} | форма {number} ({way}; {theme}): {count} |
| `qcare.forms.here` | on this computer: {count} | šajā datorā: {count} | на этом компьютере: {count} |
| `qcare.forms.several` | Answers came in more than one form. The table has a column for it, so that you can compare. That the forms measure the same is not known. | Atbildes saņemtas vairākās formās. Tabulā tam ir kolonna, lai varētu salīdzināt. Vai formas mēra to pašu, nav zināms. | Ответы пришли в нескольких формах. В таблице для этого есть столбец, чтобы можно было сравнить. Одинаково ли измеряют эти формы, неизвестно. |
| `qcare.forms.unknown` | a form that is not known here: {count} | šeit nezināma forma: {count} | неизвестная здесь форма: {count} |
| `qcare.goes` | Will be deleted | Tiks dzēsts | Будет удалено |
| `qcare.goes.bin` | project “{title}” in the bin: the rows in {tables} | projekts „{title}“ atkritnē: rindas tabulās {tables} | проект «{title}» в корзине: строки в таблицах {tables} |
| `qcare.goes.key` | the key of this collection on this computer: files that come later cannot be opened any more | šīs vākšanas atslēga šajā datorā: vēlāk saņemtos failus vairs nevarēs atvērt | ключ этого сбора на этом компьютере: файлы, которые придут позже, открыть уже нельзя |
| `qcare.goes.pictures` | the pictures and chart values of the results that stay: they can show a single person | saglabāto rezultātu attēli un diagrammu vērtības: tajos var redzēt atsevišķu cilvēku | рисунки и значения диаграмм у остающихся результатов: на них может быть виден отдельный человек |
| `qcare.goes.quoting` | results that show words which only this person wrote: {titles} | rezultāti, kuros ir tikai šī cilvēka rakstīti vārdi: {titles} | результаты, где есть слова, которые написал только этот человек: {titles} |
| `qcare.goes.quoting.all` | results that show words from these answers: {titles} | rezultāti, kuros ir vārdi no šīm atbildēm: {titles} | результаты, где есть слова из этих ответов: {titles} |
| `qcare.goes.response` | the response in the questionnaire, and how it came | atbilde anketā un ziņas par tās saņemšanu | ответ в анкете и сведения о том, как он пришёл |
| `qcare.goes.responses` | all responses of this version: {count} | visas šīs versijas atbildes: {count} | все ответы этой версии: {count} |
| `qcare.goes.table` | “{name}” | „{name}“ | «{name}» |
| `qcare.goes.table.versions` | “{name}” ({count} versions) | „{name}“ (versijas: {count}) | «{name}» (версий: {count}) |
| `qcare.goes.tables` | project “{title}”: the rows in {tables} | projekts „{title}“: rindas tabulās {tables} | проект «{title}»: строки в таблицах {tables} |
| `qcare.history` | What was done | Kas ir paveikts | Что было сделано |
| `qcare.history.attached` | the collection was brought here with a copy of its key | vākšana pārnesta šeit ar atslēgas kopiju | сбор перенесён сюда с копией ключа |
| `qcare.history.copy_opened` | a copy of the key was opened and tried | atslēgas kopija atvērta un pārbaudīta | копия ключа открыта и проверена |
| `qcare.history.copy_saved` | a copy of the key was saved | saglabāta atslēgas kopija | сохранена копия ключа |
| `qcare.history.deleted` | all answers were deleted: {responses} | visas atbildes dzēstas: {responses} | все ответы удалены: {responses} |
| `qcare.history.discarded` | a key that nobody had used was discarded | izmesta atslēga, ko neviens nebija lietojis | отменён ключ, которым никто не пользовался |
| `qcare.history.exported` | {what}: {rows} rows | {what}: rindas {rows} | {what}: строк {rows} |
| `qcare.history.found_again` | a backup brought deleted answers back; their rows were deleted again: {rows} | rezerves kopija atnesa dzēstas atbildes; rindas dzēstas vēlreiz: {rows} | резервная копия вернула удалённые ответы; строки удалены снова: {rows} |
| `qcare.history.imported` | files read: {received}; responses taken: {taken}; known before: {known}; refused: {refused} | nolasīti faili: {received}; ieņemtas atbildes: {taken}; jau zināmas: {known}; noraidītas: {refused} | прочитано файлов: {received}; принято ответов: {taken}; уже известных: {known}; отклонено: {refused} |
| `qcare.history.key` | a key was made | izveidota atslēga | создан ключ |
| `qcare.history.longer` | the answers are kept until {until}: {reason} | atbildes glabā līdz {until}: {reason} | ответы хранятся до {until}: {reason} |
| `qcare.history.note` | It helps to remember and proves nothing: whoever can change files on this computer can change it. | Tas palīdz atcerēties un neko nepierāda: kas var mainīt failus šajā datorā, var mainīt arī to. | Это помогает вспомнить и ничего не доказывает: кто может менять файлы на этом компьютере, может изменить и это. |
| `qcare.history.page` | a file for participants was made | izveidots fails dalībniekiem | создан файл для участников |
| `qcare.history.page.form` | a file for participants was made: form {form}, information {information} | izveidots fails dalībniekiem: forma {form}, informācija {information} | создан файл для участников: форма {form}, информация {information} |
| `qcare.history.restored` | this version was put back with a copy of a key | šī versija atjaunota ar atslēgas kopiju | эта версия возвращена с копией ключа |
| `qcare.history.withdrawn` | response no. {number} was taken back; results marked: {results} | atbilde Nr. {number} atsaukta; atzīmētie rezultāti: {results} | ответ № {number} отозван; помечено результатов: {results} |
| `qcare.home.open` | Open | Atvērt | Открыть |
| `qcare.home.over` | “{title}”: the time of keeping the answers ended on {day}. | „{title}“: atbilžu glabāšanas laiks beidzās {day}. | «{title}»: срок хранения ответов закончился {day}. |
| `qcare.home.soon` | “{title}”: the answers are kept until {day}, {days} days are left. | „{title}“: atbildes glabā līdz {day}, atlikušas dienas: {days}. | «{title}»: ответы хранятся до {day}, осталось дней: {days}. |
| `qcare.locked` | There are no responses yet. | Atbilžu vēl nav. | Ответов пока нет. |
| `qcare.longer` | Keep longer… | Glabāt ilgāk… | Хранить дольше… |
| `qcare.longer.body` | Participants were told that their answers are kept until {told}. A later day needs a reason that you can stand by, and often a new consent. The day and the reason are noted in the history. | Dalībniekiem tika teikts, ka atbildes glabās līdz {told}. Vēlākai dienai vajadzīgs iemesls, ko varat pamatot, un bieži arī jauna piekrišana. Diena un iemesls tiek ierakstīti vēsturē. | Участникам сказали, что ответы хранятся до {told}. Для более позднего дня нужна причина, которую вы сможете обосновать, а часто и новое согласие. День и причина записываются в историю. |
| `qcare.longer.done` | Noted: the answers are kept until {day}. | Pierakstīts: atbildes glabā līdz {day}. | Записано: ответы хранятся до {day}. |
| `qcare.longer.problem.day` | Write the day as year-month-day. | Rakstiet dienu kā gads-mēnesis-diena. | Напишите день как год-месяц-день. |
| `qcare.longer.problem.earlier` | The day has to be later than the one that counts now. | Dienai jābūt vēlākai par pašreizējo. | День должен быть позже того, который действует сейчас. |
| `qcare.longer.problem.reason` | Write the reason. | Uzrakstiet iemeslu. | Напишите причину. |
| `qcare.longer.problem.reason_long` | The reason is too long. | Iemesls ir pārāk garš. | Причина слишком длинная. |
| `qcare.longer.reason` | Reason | Iemesls | Причина |
| `qcare.longer.save` | Note the new day | Pierakstīt jauno dienu | Записать новый день |
| `qcare.longer.title` | Keep the answers longer | Glabāt atbildes ilgāk | Хранить ответы дольше |
| `qcare.longer.until` | New last day (year-month-day) | Jaunā pēdējā diena (gads-mēnesis-diena) | Новый последний день (год-месяц-день) |
| `qcare.of_responses` | Care of the answers… | Rūpes par atbildēm… | Забота об ответах… |
| `qcare.small` | Small groups | Mazas grupas | Малые группы |
| `qcare.small.body` | A few answers together can show who a person is. Choose the questions that others can know about people here; the program counts how many share each combination. | Dažas atbildes kopā var atklāt, kas ir cilvēks. Izvēlieties jautājumus, par kuriem citi šeit var zināt; programma saskaita, cik cilvēkiem ir katra kombinācija. | Несколько ответов вместе могут выдать человека. Выберите вопросы, о которых здесь могут знать другие; программа считает, у скольких людей каждое сочетание. |
| `qcare.small.found` | {people} of {of} people are in groups of fewer than {least}; {alone} are alone with their combination. | Grupās, kas mazākas par {least}, ir {people} no {of} cilvēkiem; vieni paši ar savu kombināciju: {alone}. | В группах меньше {least} находятся {people} из {of} человек; одни со своим сочетанием: {alone}. |
| `qcare.small.least` | Smallest group | Mazākā grupa | Наименьшая группа |
| `qcare.small.none` | Every combination is shared by at least {least} people. | Katra kombinācija ir vismaz {least} cilvēkiem. | Каждое сочетание есть не меньше чем у {least} человек. |
| `qcare.small.note` | {least} is a setting and no limit of a law. Open answers, and what else is known about people, are not looked at. This count does not make data anonymous. | {least} ir iestatījums, nevis likuma robeža. Brīvās atbildes un tas, kas par cilvēkiem zināms citur, netiek vērtēts. Šī skaitīšana nepadara datus par anonīmiem. | {least} — это настройка, а не предел закона. Свободные ответы и то, что известно о людях из других мест, не проверяется. От этого подсчёта данные не становятся анонимными. |
| `qcare.small.without` | Without “{question}”: {people} | Bez „{question}“: {people} | Без «{question}»: {people} |
| `qcare.stays` | Will stay | Paliks | Останется |
| `qcare.stays.groups` | {names}: the limits of these groups were taken from all answers. Make the groups anew. | {names}: šo grupu robežas tika ņemtas no visām atbildēm. Izveidojiet grupas no jauna. | {names}: границы этих групп взяты по всем ответам. Сделайте группы заново. |
| `qcare.stays.mark` | a mark without answers, so that the same file is not taken in again | atzīme bez atbildēm, lai to pašu failu neieņemtu vēlreiz | отметка без ответов, чтобы тот же файл не приняли снова |
| `qcare.stays.questions` | the questionnaire, its forms and the history | anketa, tās formas un vēsture | анкета, её формы и история |
| `qcare.stays.results` | results that were calculated with it: {count}. They are marked, and enter a new report only when you allow it. “Recalculate with current data” makes a new one | ar to aprēķinātie rezultāti: {count}. Tie tiek atzīmēti un jaunā atskaitē nonāk tikai ar jūsu atļauju. „Pārrēķināt ar pašreizējiem datiem“ izveido jaunu | рассчитанные с ним результаты: {count}. Они помечаются и попадают в новый отчёт только с вашего разрешения. «Пересчитать на текущих данных» делает новый |
| `qcare.stays.values` | A result can still name one value of one person, for example the largest. | Rezultātā joprojām var būt viena cilvēka vērtība, piemēram, lielākā. | В результате всё ещё может стоять одно значение одного человека, например наибольшее. |
| `qcare.time` | How long | Cik ilgi | Как долго |
| `qcare.time.longer` | Participants were told {told}. You noted a later day on {on}. Reason: {reason} | Dalībniekiem tika teikts: {told}. Vēlāku dienu jūs norādījāt {on}. Iemesls: {reason} | Участникам был назван день {told}. Более поздний день вы записали {on}. Причина: {reason} |
| `qcare.time.none` | No response here names a last day of keeping. | Neviena atbilde šeit nenorāda pēdējo glabāšanas dienu. | Ни в одном ответе здесь не назван последний день хранения. |
| `qcare.time.over` | The time ended on {day}. The program reminds and deletes nothing by itself. | Glabāšanas laiks beidzās {day}. Programma atgādina, bet pati neko nedzēš. | Срок хранения закончился {day}. Программа напоминает и сама ничего не удаляет. |
| `qcare.time.running` | The answers are kept until {day}; {days} days are left. | Atbildes glabā līdz {day}; atlikušas dienas: {days}. | Ответы хранятся до {day}; осталось дней: {days}. |
| `qcare.time.soon` | The answers are kept until {day}; {days} days are left. After that they have to be deleted. | Atbildes glabā līdz {day}; atlikušas dienas: {days}. Pēc tam tās jādzēš. | Ответы хранятся до {day}; осталось дней: {days}. После этого их нужно удалить. |
| `qcare.time.undated` | Responses that name no day: {count}. They were given on this computer, or on a page that did not have a day yet. | Atbildes bez norādītas dienas: {count}. Tās sniegtas šajā datorā vai lapā, kurā dienas vēl nebija. | Ответов, в которых день не назван: {count}. Их дали на этом компьютере или на странице, где дня ещё не было. |
| `qcare.title` | Care of the answers | Rūpes par atbildēm | Забота об ответах |
| `qcare.waits` | The answers are deleted from the questionnaire. In {names} it could not be finished: {error}. The program goes on at its next start. | Atbildes anketā ir dzēstas. Šeit darbu nevarēja pabeigt: {names}. Iemesls: {error}. Programma turpinās nākamajā palaišanas reizē. | Ответы из анкеты удалены. Здесь работу не удалось закончить: {names}. Причина: {error}. Программа продолжит при следующем запуске. |
| `qcare.what.bundle` | Bundle | Komplekts | Комплект |
| `qcare.what.csv` | CSV file | CSV fails | Файл CSV |
| `qcare.what.responses` | The table of responses | Atbilžu tabula | Таблица ответов |
| `qcare.what.results` | File with results | Fails ar rezultātiem | Файл с результатами |
| `qcare.what.sav` | SPSS file | SPSS fails | Файл SPSS |
| `qcare.what.xlsx` | Excel file | Excel fails | Файл Excel |
| `qcare.yours` | What the program cannot reach | Ko programma nevar aizsniegt | До чего программа не дотянется |
| `qcare.yours.backup` | the backup “{name}” of {day} | rezerves kopija „{name}“, {day} | резервная копия «{name}» от {day} |
| `qcare.yours.copies` | copies of the system or a cloud, and what was sent or published | sistēmas vai mākoņa kopijas un viss, kas nosūtīts vai publicēts | копии системы или облака и то, что отправлено или опубликовано |
| `qcare.yours.exported` | {what}, written on {day}: {rows} rows | {what}, saglabāts {day}: rindas {rows} | {what}, записан {day}: строк {rows} |
| `qcare.yours.file` | the file that came to you, and the mail or message that brought it | jums atsūtītais fails un vēstule vai ziņa, ar ko tas atnāca | присланный вам файл и письмо или сообщение, с которым он пришёл |
| `qcare.yours.files` | the files that came to you, and the mails or messages that brought them | jums atsūtītie faili un vēstules vai ziņas, ar kurām tie atnāca | присланные вам файлы и письма или сообщения, с которыми они пришли |
| `qcare.yours.keys` | the copies of the key that you saved: {days} | jūsu saglabātās atslēgas kopijas: {days} | копии ключа, которые вы сохранили: {days} |
| `qcare.yours.linked` | the linked file of “{name}” (project “{title}”) | saistītais fails „{name}“ (projekts „{title}“) | связанный файл «{name}» (проект «{title}») |
| `qcare.yours.notes` | your notes that quote words of this person: {count} | jūsu piezīmes, kurās citēti šī cilvēka vārdi: {count} | ваши заметки, где приведены слова этого человека: {count} |
| `qcare.yours.number` | In exported tables it is the row with number {number}. | Eksportētajās tabulās tā ir rinda ar numuru {number}. | В выгруженных таблицах это строка с номером {number}. |
| `qcare.yours.report` | a report with such results, written on {day} (project “{title}”) | atskaite ar šādiem rezultātiem, saglabāta {day} (projekts „{title}“) | отчёт с такими результатами, записан {day} (проект «{title}») |
| `qcare.yours.unsure` | “{name}” (project “{title}”): the program is not certain which row it is. Look yourself. | „{name}“ (projekts „{title}“): programma nav droša, kura rinda tā ir. Pārbaudiet paši. | «{name}» (проект «{title}»): программа не уверена, какая это строка. Посмотрите сами. |
| `qcare.yours.written` | {what}, written on {day} | {what}, saglabāts {day} | {what}, записан {day} |
| `qcol.refused.time_over` | the answers of this study were deleted on {day} | šī pētījuma atbildes tika dzēstas {day} | ответы этого исследования удалены {day} |
| `qcol.refused.withdrawn` | this response was taken back on {day} | šī atbilde tika atsaukta {day} | этот ответ отозван {day} |
| `qleast.age` | the exact age | precīzs vecums | точный возраст |
| `qleast.age.instead` | If you do not calculate with it, groups of ages are enough. | Ja ar to nerēķina, pietiek ar vecuma grupām. | Если с ним не считают, достаточно возрастных групп. |
| `qleast.birth` | the day of birth | dzimšanas diena | день рождения |
| `qleast.birth.instead` | A year, or a group of ages, is often enough. | Bieži pietiek ar gadu vai vecuma grupu. | Часто достаточно года или возрастной группы. |
| `qleast.body` | These questions ask for something that can show who a person is. The program forbids nothing. For yourself and for an ethics committee, write what each is needed for. | Šie jautājumi prasa kaut ko, kas var atklāt cilvēku. Programma neko neaizliedz. Sev un ētikas komisijai uzrakstiet, kam katrs vajadzīgs. | Эти вопросы просят о том, что может выдать человека. Программа ничего не запрещает. Для себя и для этической комиссии напишите, зачем нужен каждый. |
| `qleast.code` | a personal code | personas kods | персональный код |
| `qleast.code.instead` | Leave it out. The program gives each response a number. | Izlaidiet to. Programma katrai atbildei piešķir numuru. | Уберите. Программа даёт каждому ответу номер. |
| `qleast.contact` | an address or a number | adrese vai numurs | адрес или номер |
| `qleast.contact.instead` | Leave it out, or ask for it somewhere else, apart from the answers. | Izlaidiet to vai prasiet citur, atsevišķi no atbildēm. | Уберите или спросите в другом месте, отдельно от ответов. |
| `qleast.name` | a name | vārds vai uzvārds | имя или фамилия |
| `qleast.name.instead` | Leave it out. Who wants to know the results writes to you. | Izlaidiet to. Kas vēlas uzzināt rezultātus, raksta jums. | Уберите. Кто хочет узнать результаты, напишет вам. |
| `qleast.needed` | What it is needed for | Kam tas vajadzīgs | Зачем это нужно |
| `qleast.not_found` | Only known words are looked for. A question that asks for a name in other words is not found. | Tiek meklēti tikai zināmi vārdi. Jautājumu, kas vārdu prasa citādi, programma neatrod. | Ищутся только известные слова. Вопрос, который просит имя другими словами, не найдётся. |
| `qleast.open` | an open answer | brīva atbilde | свободный ответ |
| `qleast.open.instead` | People write names and stories into it. Read the answers before you share the table. | Cilvēki tajā raksta vārdus un stāstus. Izlasiet atbildes, pirms dodat tabulu citiem. | Люди пишут туда имена и истории. Прочитайте ответы, прежде чем делиться таблицей. |
| `qleast.place` | an exact place | precīza vieta | точное место |
| `qleast.place.instead` | A region, or city or countryside, is often enough. | Bieži pietiek ar reģionu vai „pilsēta vai lauki“. | Часто достаточно региона или «город или село». |
| `qleast.title` | Is everything needed? | Vai viss ir vajadzīgs? | Всё ли это нужно? |
