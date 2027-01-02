"""English, Latvian and Russian text for the Stage 33 research workspace.

Every key has all three languages (``tests/test_workspace_text.py``).
Statistical method names (Mann–Whitney U, Welch's t …) stay in their
international form. Numbers, variable names, questionnaire wording and
engine reports are never translated here.

LV and RU strings are drafted for review by native-speaking methodologists;
see docs/UX_STAGE33_SPEC.md §9.
"""

from __future__ import annotations

import re

import app_identity as _identity
from appearance_text import TEXTS as _APPEARANCE
from care_text import TEXTS as _CARE
from collection_text import TEXTS as _COLLECTION
from essential_text import LABELS as _ESSENTIAL_LABELS, TEXTS as _ESSENTIAL
from model_text import LABELS as _MODEL_LABELS, TEXTS as _MODELS
from planning_text import TEXTS as _PLANNING
from requirement_text import TEXTS as _REQUIREMENTS

LANGS = ("en", "lv", "ru")

T: dict[str, tuple[str, str, str]] = {
    # ------------------------------------------------------------ shell
    # SAI Phase 2: the product's names (app_identity.PRODUCT, PRODUCT_LONG)
    # stay the same in every language. D25: they are read from there.
    "app.name": (_identity.PRODUCT,) * 3,
    "app.long_name": tuple(_identity.PRODUCT_LONG_IN[code] for code in ("en", "lv", "ru")),
    "app.tagline": ("Research workspace", "Pētījumu darba vide", "Исследовательская среда"),
    "nav.home": ("Home", "Sākums", "Главная"),
    "nav.data": ("Data", "Dati", "Данные"),
    "nav.questionnaires": ("Questionnaires", "Anketas", "Анкеты"),
    "nav.analyze": ("Analyze", "Analīze", "Анализ"),
    "nav.results": ("Results", "Rezultāti", "Результаты"),
    "nav.reports": ("Reports", "Atskaites", "Отчёты"),
    "nav.settings": ("Settings", "Iestatījumi", "Настройки"),
    "nav.help": ("Help & privacy", "Palīdzība", "Справка"),
    "nav.classic": ("Classic interface", "Klasiskā saskarne", "Классический интерфейс"),
    "nav.collapse": ("Collapse sidebar (Ctrl+B)", "Sakļaut sānjoslu (Ctrl+B)",
                     "Свернуть боковую панель (Ctrl+B)"),
    "nav.expand": ("Expand sidebar (Ctrl+B)", "Izvērst sānjoslu (Ctrl+B)",
                   "Развернуть боковую панель (Ctrl+B)"),
    "nav.import": ("Scientific import", "Zinātniskais imports", "Научный импорт"),
    "preview.badge": ("Preview", "Priekšskatījums", "Предпросмотр"),
    "preview.note": (
        "Stage 33 prototype. Calculations use the validated engine; layout and wording are not final.",
        "33. posma prototips. Aprēķini izmanto pārbaudīto dzinēju; izkārtojums un teksti nav galīgi.",
        "Прототип этапа 33. Расчёты выполняет проверенный движок; макет и тексты не окончательные.",
    ),
    "context.no_data": ("No dataset open", "Datu kopa nav atvērta", "Набор данных не открыт"),
    "context.local": ("Local only", "Tikai lokāli", "Только локально"),
    "context.local_tip": (
        "Data, questionnaires and responses stay on this computer. Nothing is uploaded.",
        "Dati, anketas un atbildes paliek šajā datorā. Nekas netiek augšupielādēts.",
        "Данные, анкеты и ответы остаются на этом компьютере. Ничего не загружается в сеть.",
    ),
    "context.theme_dark": ("Use dark theme", "Izmantot tumšo motīvu", "Тёмная тема"),
    "context.theme_light": ("Use light theme", "Izmantot gaišo motīvu", "Светлая тема"),
    "context.language": ("Language", "Valoda", "Язык"),
    "context.levels_pending": ("{count} to confirm", "{count} jāapstiprina",
                               "{count} — подтвердить"),
    "context.open_data_tip": ("Open the Data area (Ctrl+2)", "Atvērt sadaļu “Dati” (Ctrl+2)",
                              "Открыть раздел «Данные» (Ctrl+2)"),
    # ------------------------------------------------------------- home
    "home.title": ("What would you like to do?", "Ko vēlaties darīt?", "Что вы хотите сделать?"),
    "home.subtitle": (
        "Start with your research question. The app does the calculations and explains every decision.",
        "Sāciet ar savu pētījuma jautājumu. Lietotne veic aprēķinus un izskaidro katru lēmumu.",
        "Начните с исследовательского вопроса. Приложение выполнит расчёты и объяснит каждое решение.",
    ),
    "home.analyze.title": ("Analyze a dataset", "Analizēt datu kopu", "Проанализировать данные"),
    "home.analyze.body": (
        "Open a CSV or Excel file, check the variables, then answer a research question.",
        "Atveriet CSV vai Excel failu, pārbaudiet mainīgos un atbildiet uz pētījuma jautājumu.",
        "Откройте файл CSV или Excel, проверьте переменные и ответьте на исследовательский вопрос.",
    ),
    "home.analyze.button": ("Open CSV / Excel…", "Atvērt CSV / Excel…", "Открыть CSV / Excel…"),
    "home.build.title": ("Build a questionnaire", "Izveidot anketu", "Создать анкету"),
    "home.build.body": (
        "Write questions, reuse answer scales and see exactly what respondents will see.",
        "Rakstiet jautājumus, atkārtoti izmantojiet atbilžu skalas un redziet to, ko redzēs respondenti.",
        "Пишите вопросы, используйте готовые шкалы ответов и сразу видьте то, что увидят респонденты.",
    ),
    "home.build.button": ("New questionnaire", "Jauna anketa", "Новая анкета"),
    "home.import.title": ("Import a questionnaire", "Importēt anketu", "Импортировать анкету"),
    "home.import.body": (
        "Turn a PDF or Word questionnaire into an editable draft; every item is checked against the source.",
        "Pārvērtiet PDF vai Word anketu rediģējamā melnrakstā; katrs jautājums tiek salīdzināts ar avotu.",
        "Превратите анкету PDF или Word в редактируемый черновик; каждый вопрос сверяется с источником.",
    ),
    "home.import.button": ("Choose PDF / Word…", "Izvēlēties PDF / Word…", "Выбрать PDF / Word…"),
    "home.sample.title": ("Try a sample study", "Izmēģināt parauga pētījumu", "Попробовать пример"),
    "home.sample.body": (
        "Walk through the workflow with fictional data — no real participants.",
        "Izejiet cauri darba plūsmai ar izdomātiem datiem — bez īstiem dalībniekiem.",
        "Пройдите весь путь на вымышленных данных — без реальных участников.",
    ),
    "home.sample.button": ("Load sample data", "Ielādēt parauga datus", "Загрузить пример"),
    "home.continue": ("Continue", "Turpināt", "Продолжить"),
    "home.current": ("Current dataset", "Pašreizējā datu kopa", "Текущий набор данных"),
    "home.current_open": ("Review variables", "Pārskatīt mainīgos", "Проверить переменные"),
    "home.current_analyze": ("Analyze", "Analizēt", "Анализировать"),
    "home.recent": ("Recent data files", "Nesenie datu faili", "Недавние файлы данных"),
    "home.recent_note": ("Stored only on this computer.", "Glabājas tikai šajā datorā.",
                         "Хранится только на этом компьютере."),
    "home.recent_none": ("No recent files yet.", "Neseno failu vēl nav.", "Недавних файлов пока нет."),
    "home.saved": ("Saved questionnaires", "Saglabātās anketas", "Сохранённые анкеты"),
    "home.saved_none": ("No saved questionnaires yet.", "Saglabātu anketu vēl nav.",
                        "Сохранённых анкет пока нет."),
    "home.how": ("How it works", "Kā tas darbojas", "Как это работает"),
    "home.how1.title": ("Bring data", "Pievienojiet datus", "Добавьте данные"),
    "home.how1.body": (
        "Import a file or collect responses with your own questionnaire.",
        "Importējiet failu vai savāciet atbildes ar savu anketu.",
        "Импортируйте файл или соберите ответы своей анкетой.",
    ),
    "home.how2.title": ("Check variables", "Pārbaudiet mainīgos", "Проверьте переменные"),
    "home.how2.body": (
        "Confirm what each variable measures. Nothing is guessed silently.",
        "Apstipriniet, ko mēra katrs mainīgais. Nekas netiek minēts klusām.",
        "Подтвердите, что измеряет каждая переменная. Ничего не угадывается молча.",
    ),
    "home.how3.title": ("Ask your question", "Uzdodiet jautājumu", "Задайте вопрос"),
    "home.how3.body": (
        "Describe what you want to find out and get a transparent recommendation.",
        "Aprakstiet, ko vēlaties noskaidrot, un saņemiet pamatotu ieteikumu.",
        "Опишите, что хотите выяснить, и получите обоснованную рекомендацию.",
    ),
    "home.how4.title": ("Report", "Ziņojiet", "Оформите отчёт"),
    "home.how4.body": (
        "Copy APA-style text, tables and figures, or save a Word report.",
        "Kopējiet APA stila tekstu, tabulas un attēlus vai saglabājiet Word atskaiti.",
        "Копируйте текст, таблицы и рисунки в стиле APA или сохраните отчёт Word.",
    ),
    "home.privacy": (
        "Private by design: files and responses stay on this computer. Review consent and data-retention rules before collecting real data.",
        "Privātums pēc noklusējuma: faili un atbildes paliek šajā datorā. Pirms īstu datu vākšanas pārbaudiet piekrišanas un datu glabāšanas noteikumus.",
        "Приватность по умолчанию: файлы и ответы остаются на этом компьютере. Перед сбором реальных данных проверьте правила согласия и хранения данных.",
    ),
    "analyze.change_goal": ("Change question", "Mainīt jautājumu", "Изменить вопрос"),
    "run.discarded": (
        "The data or the project changed while the analysis was running, so its result was not kept. Run it again.",
        "Analīzes laikā mainījās dati vai projekts, tāpēc rezultāts netika saglabāts. Palaidiet analīzi vēlreiz.",
        "Во время анализа изменились данные или проект, поэтому результат не сохранён. Запустите анализ снова.",
    ),
    "analyze.rerun": (
        "Recalculating “{title}” with the current data. Confirm the checks again before running.",
        "“{title}” pārrēķins ar pašreizējiem datiem. Pirms palaišanas vēlreiz apstipriniet pārbaudes.",
        "Пересчёт «{title}» на текущих данных. Перед запуском снова подтвердите проверки.",
    ),
    # ------------------------------------------------- profile and AI
    "settings.profile": ("Researcher profile (optional)", "Pētnieka profils (pēc izvēles)",
                         "Профиль исследователя (необязательно)"),
    "profile.intro": (
        "Stored only on this computer: {path}. Every field is optional; there is no account and nothing is uploaded.",
        "Glabājas tikai šajā datorā: {path}. Visi lauki nav obligāti; konts nav vajadzīgs, un nekas netiek augšupielādēts.",
        "Хранится только на этом компьютере: {path}. Все поля необязательны; учётная запись не нужна, ничего не загружается в сеть.",
    ),
    "profile.name": ("Name to show (optional)", "Rādāmais vārds (pēc izvēles)",
                     "Отображаемое имя (необязательно)"),
    "profile.study_level": ("Study or career level", "Studiju vai karjeras līmenis",
                            "Уровень обучения или карьеры"),
    "profile.level.none": ("Not set", "Nav norādīts", "Не указано"),
    "profile.level.bachelor": ("Bachelor’s student", "Bakalaura students", "Студент бакалавриата"),
    "profile.level.master": ("Master’s student", "Maģistra students", "Студент магистратуры"),
    "profile.level.doctoral": ("Doctoral researcher", "Doktorants", "Аспирант / докторант"),
    "profile.level.faculty": ("Academic staff or researcher", "Akadēmiskais personāls vai pētnieks",
                              "Преподаватель или исследователь"),
    "profile.level.other": ("Other", "Cits", "Другое"),
    "profile.level.not_said": ("Prefer not to say", "Nevēlos norādīt", "Предпочитаю не указывать"),
    "profile.field": ("Research field", "Pētījumu joma", "Область исследований"),
    "profile.field_hint": ("e.g. educational psychology", "piem., izglītības psiholoģija",
                           "напр.: педагогическая психология"),
    "profile.experience": ("Experience with statistics", "Pieredze statistikā", "Опыт в статистике"),
    "profile.exp.none": ("Not set", "Nav norādīts", "Не указано"),
    "profile.exp.new": ("New to statistics", "Statistikā iesācējs", "Новичок в статистике"),
    "profile.exp.some": ("Some experience", "Zināma pieredze", "Есть некоторый опыт"),
    "profile.exp.experienced": ("Experienced", "Pieredzējis", "Опытный пользователь"),
    "profile.language": ("Preferred language", "Vēlamā valoda", "Предпочитаемый язык"),
    "profile.lang.none": ("Same as the interface", "Tāda pati kā saskarnei", "Как в интерфейсе"),
    "profile.explanations": ("Explanations", "Skaidrojumi", "Пояснения"),
    "profile.expl.none": ("Not set", "Nav norādīts", "Не указано"),
    "profile.expl.brief": ("Brief", "Īsi", "Кратко"),
    "profile.expl.standard": ("Standard", "Standarta", "Стандартно"),
    "profile.expl.detailed": ("Detailed (interpretation shown open)",
                              "Detalizēti (interpretācija atvērta)",
                              "Подробно (интерпретация раскрыта)"),
    "profile.effects": (
        "What it changes: “Experienced” starts Home without the introduction; “Detailed” opens each result’s interpretation; the language follows the language switch. The study level and field are never used to judge your work or to choose a method.",
        "Ko tas maina: “Pieredzējis” atver sākumu bez ievada; “Detalizēti” atver katra rezultāta interpretāciju; valoda seko valodas pārslēgam. Studiju līmenis un joma nekad netiek izmantoti, lai vērtētu jūsu darbu vai izvēlētos metodi.",
        "Что меняется: при «Опытный» главная открывается без вводной части; «Подробно» раскрывает интерпретацию каждого результата; язык следует переключателю языка. Уровень обучения и область никогда не используются для оценки вашей работы или выбора метода.",
    ),
    "profile.save": ("Save profile", "Saglabāt profilu", "Сохранить профиль"),
    "profile.delete": ("Delete profile", "Dzēst profilu", "Удалить профиль"),
    "profile.saved": ("Profile saved on this computer.", "Profils saglabāts šajā datorā.",
                      "Профиль сохранён на этом компьютере."),
    "profile.empty_saved": ("The profile is empty, so no file is kept.",
                            "Profils ir tukšs, tāpēc fails netiek glabāts.",
                            "Профиль пуст, поэтому файл не хранится."),
    "profile.deleted": ("Profile deleted. No project was changed.",
                        "Profils dzēsts. Neviens projekts netika mainīts.",
                        "Профиль удалён. Ни один проект не изменён."),
    "profile.invalid": ("Not saved: {error}", "Nav saglabāts: {error}", "Не сохранено: {error}"),
    "settings.ai": ("AI assistance", "MI palīdzība", "Помощь ИИ"),
    "ai.unavailable": ("Not connected", "Nav pievienots", "Не подключён"),
    "ai.ready": ("Connected: {provider} · {model}", "Pievienots: {provider} · {model}",
                 "Подключено: {provider} · {model}"),
    "ai.intro": (
        "The AI assistant is optional and stays off until you connect a provider with your own API key (AI providers, below). For each project you decide what it may see. Every request is shown to you first and sent only when you press Send; nothing is sent when a project opens.",
        "MI asistents nav obligāts un ir izslēgts, līdz pievienojat pakalpojumu sniedzēju ar savu API atslēgu (AI pakalpojumu sniedzēji, zemāk). Katram projektam jūs nosakāt, ko tas drīkst redzēt. Katru pieprasījumu vispirms redzat jūs, un tas tiek nosūtīts tikai tad, kad nospiežat “Sūtīt”; atverot projektu, nekas netiek nosūtīts.",
        "ИИ-помощник необязателен и выключен, пока вы не подключите провайдера со своим API-ключом («Провайдеры ИИ», ниже). Для каждого проекта вы решаете, что он может видеть. Каждый запрос сначала показывается вам и отправляется только после нажатия «Отправить»; при открытии проекта ничего не отправляется.",
    ),
    "ai.sources": ("What the assistant may see in “{title}”",
                   "Ko asistents drīkst redzēt projektā “{title}”",
                   "Что помощнику разрешено видеть в проекте «{title}»"),
    "ai.sources_none": ("What the assistant may see is decided for each project",
                        "Ko asistents drīkst redzēt, nosaka katram projektam atsevišķi",
                        "Что помощнику разрешено видеть, решается для каждого проекта отдельно"),
    "ai.off": ("Off", "Izslēgts", "Выключено"),
    "ai.on": ("Allowed", "Atļauts", "Разрешено"),
    "ai.allow": ("Allow for this project", "Atļaut šim projektam", "Разрешить для этого проекта"),
    "ai.rows_locked": ("First state below that this project’s data rows identify nobody.",
                       "Vispirms zemāk aplieciniet, ka šī projekta datu rindas nevienu neidentificē.",
                       "Сначала подтвердите ниже, что строки данных этого проекта никого не идентифицируют."),
    "ai.anonymous": (
        "This project’s data rows identify nobody (no names, contact details, codes that can be traced back or other identifying information)",
        "Šī projekta datu rindas nevienu neidentificē (nav vārdu, kontaktinformācijas, izsekojamu kodu vai citas identificējošas informācijas)",
        "Строки данных этого проекта никого не идентифицируют (нет имён, контактов, отслеживаемых кодов и иных идентифицирующих сведений)",
    ),
    "ai.anonymous_note": (
        "Data rows can be allowed only after this statement. Withdrawing it also withdraws data rows.",
        "Datu rindas var atļaut tikai pēc šī apliecinājuma. To atsaucot, tiek atsauktas arī datu rindas.",
        "Строки данных можно разрешить только после этого подтверждения. Если его отозвать, разрешение на строки данных тоже снимается.",
    ),
    "ai.preview": ("What it would contain now", "Ko tas saturētu tagad", "Что бы это содержало сейчас"),
    "ai.preview_empty": ("Nothing for this project yet.", "Šim projektam vēl nekā nav.",
                         "Для этого проекта пока ничего нет."),
    "ai.no_project": ("Open a project on Home to decide what the assistant may see and to preview each source.",
                      "Atveriet projektu sadaļā “Sākums”, lai noteiktu, ko asistents drīkst redzēt, un apskatītu katru avotu.",
                      "Откройте проект на главной, чтобы решить, что помощнику можно видеть, и просмотреть каждый источник."),
    "ai.rule.consent": (
        "Nothing is sent without a preview you can check and a confirmation for each request.",
        "Nekas netiek nosūtīts bez priekšskatījuma, ko varat pārbaudīt, un apstiprinājuma katram pieprasījumam.",
        "Ничего не отправляется без предпросмотра, который можно проверить, и подтверждения каждого запроса.",
    ),
    "ai.rule.rows": (
        "Data rows never go to an online service unless you state that this project’s data identify nobody.",
        "Datu rindas nekad netiek sūtītas tiešsaistes pakalpojumam, ja vien neapliecināt, ka šī projekta dati nevienu neidentificē.",
        "Строки данных никогда не отправляются онлайн-сервису, если вы не подтвердите, что данные этого проекта никого не идентифицируют.",
    ),
    "ai.rule.log": (
        "Every transfer is recorded in the project’s activity log; another project starts with nothing allowed.",
        "Katra nosūtīšana tiek ierakstīta projekta darbību žurnālā; citā projektā sākotnēji nekas nav atļauts.",
        "Каждая передача записывается в журнал проекта; в другом проекте изначально ничего не разрешено.",
    ),
    "ai.rule.profile": (
        "From your profile only the explanation preferences are used — never your study level or name.",
        "No profila tiek izmantotas tikai skaidrojumu izvēles — nekad jūsu studiju līmenis vai vārds.",
        "Из профиля используются только настройки пояснений — никогда уровень обучения или имя.",
    ),
    "ai.source.overview": ("Project overview", "Projekta pārskats", "Обзор проекта"),
    "ai.source.overview_detail": ("Title, description and research questions you wrote.",
                                  "Jūsu rakstītais nosaukums, apraksts un pētījuma jautājumi.",
                                  "Название, описание и исследовательские вопросы, которые вы написали."),
    "ai.source.plan": ("Research plan", "Pētījuma plāns", "План исследования"),
    "ai.source.plan_detail": (
        "Design, objectives and hypotheses, with whether each was planned before results were seen.",
        "Dizains, mērķi un hipotēzes, norādot, vai katra bija plānota pirms rezultātu apskates.",
        "Дизайн, цели и гипотезы, с отметкой, была ли каждая запланирована до просмотра результатов.",
    ),
    "ai.source.dictionary": ("Variable dictionary", "Mainīgo vārdnīca", "Словарь переменных"),
    "ai.source.dictionary_detail": ("Variable names and confirmed measurement levels — no values.",
                                    "Mainīgo nosaukumi un apstiprinātie mērījumu līmeņi — bez vērtībām.",
                                    "Имена переменных и подтверждённые уровни измерения — без значений."),
    "ai.source.results": ("Results", "Rezultāti", "Результаты"),
    "ai.source.results_detail": ("Saved result reports and tables — numbers already in your reports.",
                                 "Saglabāto rezultātu atskaites un tabulas — skaitļi, kas jau ir jūsu atskaitēs.",
                                 "Отчёты и таблицы сохранённых результатов — числа, которые уже есть в отчётах."),
    "ai.source.questionnaires": ("Questionnaires", "Anketas", "Анкеты"),
    "ai.source.questionnaires_detail": (
        "Titles and wording of linked questionnaires (wording may be copyrighted).",
        "Piesaistīto anketu nosaukumi un formulējumi (formulējumi var būt aizsargāti ar autortiesībām).",
        "Названия и формулировки связанных анкет (формулировки могут быть защищены авторским правом).",
    ),
    "ai.source.raw_data": ("Data rows", "Datu rindas", "Строки данных"),
    "ai.source.raw_data_detail": ("Rows of the active dataset, including any personal responses.",
                                  "Aktīvās datu kopas rindas, arī personiskas atbildes, ja tādas ir.",
                                  "Строки активного набора данных, включая личные ответы, если они есть."),
    "ai.source.profile": ("Explanation preferences", "Skaidrojumu izvēles", "Настройки пояснений"),
    "ai.source.profile_detail": ("Explanations, experience and language from your profile.",
                                 "Skaidrojumi, pieredze un valoda no jūsu profila.",
                                 "Пояснения, опыт и язык из вашего профиля."),
    # ------------------------------------------- AI assistant (Stage 36 §12)
    "assistant.title": ("AI assistant (optional)", "MI asistents (pēc izvēles)",
                        "ИИ-помощник (необязательно)"),
    "assistant.hint_ready": (
        "Drafts from {provider} for you to check. Nothing is sent until you press Send.",
        "{provider} melnraksti, ko pārbaudāt jūs. Nekas netiek nosūtīts, līdz nospiežat “Sūtīt”.",
        "Черновики от {provider} для вашей проверки. Ничего не отправляется, пока вы не нажмёте «Отправить».",
    ),
    "assistant.hint_off": ("Not connected. Everything else works without it.",
                           "Nav pievienots. Viss pārējais darbojas bez tā.",
                           "Не подключён. Всё остальное работает без него."),
    "assistant.intro": (
        "The assistant drafts text for you to check. It cannot calculate, change a result or confirm a hypothesis, and every number in its reply is compared with what was sent.",
        "Asistents sagatavo teksta melnrakstus, ko pārbaudāt jūs. Tas nevar aprēķināt, mainīt rezultātu vai apstiprināt hipotēzi, un katrs skaitlis atbildē tiek salīdzināts ar nosūtīto.",
        "Помощник готовит черновики текста для вашей проверки. Он не может вычислять, менять результат или подтверждать гипотезу, а каждое число в ответе сверяется с отправленным.",
    ),
    "assistant.off_title": ("No AI provider is connected", "Nav pievienots neviens MI pakalpojumu sniedzējs",
                            "ИИ-провайдер не подключён"),
    "assistant.off.no_key": (
        "To use the assistant, open Settings → AI providers, choose a provider, save your own API key, test the connection and choose a model. Until then no request is made, and everything else works without it.",
        "Lai izmantotu asistentu, atveriet Iestatījumi → AI pakalpojumu sniedzēji, izvēlieties pakalpojumu sniedzēju, saglabājiet savu API atslēgu, pārbaudiet savienojumu un izvēlieties modeli. Līdz tam netiek veikts neviens pieprasījums, un viss pārējais darbojas bez tā.",
        "Чтобы пользоваться помощником, откройте «Настройки» → «Провайдеры ИИ», выберите провайдера, сохраните свой API-ключ, проверьте подключение и выберите модель. До этого не выполняется ни одного запроса, а всё остальное работает без помощника.",
    ),
    "assistant.off.no_model": (
        "A key for {provider} is saved, but no model is chosen. In Settings → AI providers, test the connection and choose a model from the list {provider} gives.",
        "{provider} atslēga ir saglabāta, bet modelis nav izvēlēts. Sadaļā Iestatījumi → AI pakalpojumu sniedzēji pārbaudiet savienojumu un izvēlieties modeli no {provider} sniegtā saraksta.",
        "Ключ для {provider} сохранён, но модель не выбрана. В разделе «Настройки» → «Провайдеры ИИ» проверьте подключение и выберите модель из списка, который даёт {provider}.",
    ),
    "assistant.off.no_store": (
        "This computer offers no protected credential store, so no API key can be kept and the assistant cannot be used. Everything else works without it.",
        "Šajā datorā nav aizsargātas akreditācijas datu krātuves, tāpēc API atslēgu nevar saglabāt un asistentu nevar izmantot. Viss pārējais darbojas bez tā.",
        "На этом компьютере нет защищённого хранилища учётных данных, поэтому API-ключ сохранить нельзя и помощником пользоваться невозможно. Всё остальное работает без него.",
    ),
    "assistant.open_settings": ("Open Settings", "Atvērt iestatījumus", "Открыть настройки"),
    "assistant.task": ("What should the assistant do?", "Ko asistentam darīt?", "Что должен сделать помощник?"),
    "assistant.task.explain_table": ("Explain this result’s tables", "Izskaidrot šī rezultāta tabulas",
                                     "Объяснить таблицы этого результата"),
    "assistant.task.explain_table.detail": (
        "How to read each column and row. Sends the result’s title, method and tables.",
        "Kā lasīt katru kolonnu un rindu. Nosūta rezultāta nosaukumu, metodi un tabulas.",
        "Как читать каждый столбец и строку. Отправляются название результата, метод и таблицы.",
    ),
    "assistant.task.explain_method": ("Explain the method", "Izskaidrot metodi", "Объяснить метод"),
    "assistant.task.explain_method.detail": (
        "What the method answers, what it assumes and how to read it. Sends the title, method, variables and assumption checks.",
        "Uz ko metode atbild, ko tā pieņem un kā to lasīt. Nosūta nosaukumu, metodi, mainīgos un pieņēmumu pārbaudes.",
        "На какой вопрос отвечает метод, что он предполагает и как его читать. Отправляются название, метод, переменные и проверки допущений.",
    ),
    "assistant.task.interpretation": ("Suggest interpretation text", "Ieteikt interpretācijas tekstu",
                                      "Предложить текст интерпретации"),
    "assistant.task.interpretation.detail": (
        "A draft paragraph for you to rewrite. Sends the title, method, variables, design confirmations, report, assumption checks and limitation.",
        "Rindkopas melnraksts, ko jūs pārrakstāt. Nosūta nosaukumu, metodi, mainīgos, dizaina apstiprinājumus, atskaiti, pieņēmumu pārbaudes un ierobežojumu.",
        "Черновик абзаца, который вы перепишете. Отправляются название, метод, переменные, подтверждения дизайна, отчёт, проверки допущений и ограничение.",
    ),
    "assistant.task.contradictions": ("Find methodological contradictions", "Atrast metodoloģiskas pretrunas",
                                      "Найти методологические противоречия"),
    "assistant.task.contradictions.detail": (
        "Design against method, unreviewed assumptions, a post hoc hypothesis presented as confirmatory, several tests without adjustment. Allow the research plan so that hypotheses can be checked.",
        "Dizains pret metodi, nepārbaudīti pieņēmumi, post hoc hipotēze, kas pasniegta kā apstiprinoša, vairāki testi bez korekcijas. Atļaujiet pētījuma plānu, lai varētu pārbaudīt hipotēzes.",
        "Дизайн против метода, непроверенные допущения, post hoc гипотеза, представленная как подтверждающая, несколько тестов без поправки. Разрешите план исследования, чтобы можно было проверить гипотезы.",
    ),
    "assistant.task.methods": ("Suggest suitable methods", "Ieteikt piemērotas metodes",
                               "Предложить подходящие методы"),
    "assistant.task.methods.detail": (
        "Advice only: the app’s own advisor and engine choose and run any analysis. Sends the title, method, variables and design confirmations.",
        "Tikai ieteikums: jebkuru analīzi izvēlas un veic lietotnes padomdevējs un dzinējs. Nosūta nosaukumu, metodi, mainīgos un dizaina apstiprinājumus.",
        "Только совет: любой анализ выбирают и выполняют советник и движок программы. Отправляются название, метод, переменные и подтверждения дизайна.",
    ),
    "assistant.task.hypotheses": ("Help formulate hypotheses", "Palīdzēt formulēt hipotēzes",
                                  "Помочь сформулировать гипотезы"),
    "assistant.task.hypotheses.detail": (
        "H1 and H0 wording for your research question, never “proven”. Hypotheses written after seeing a result are exploratory.",
        "H1 un H0 formulējumi jūsu pētījuma jautājumam, nekad “pierādīts”. Hipotēzes, kas uzrakstītas pēc rezultāta apskates, ir izpētes hipotēzes (exploratory).",
        "Формулировки H1 и H0 для вашего исследовательского вопроса, никогда не «доказано». Гипотезы, написанные после просмотра результата, — поисковые.",
    ),
    "assistant.task.report_structure": ("Help structure the report", "Palīdzēt strukturēt atskaiti",
                                        "Помочь структурировать отчёт"),
    "assistant.task.report_structure.detail": (
        "Headings in order and what belongs under each; results are referred to, not rewritten.",
        "Virsraksti secībā un tas, kas iederas zem katra; uz rezultātiem tikai atsaucas, tos nepārraksta.",
        "Заголовки по порядку и то, что относится к каждому; на результаты только ссылаются, не переписывая их.",
    ),
    "assistant.depth": ("Explain for", "Skaidrot", "Объяснять для"),
    "assistant.depth.researcher": ("Researcher", "Pētnieks", "Исследователь"),
    "assistant.question": ("Your question for the assistant (optional)",
                           "Jūsu jautājums asistentam (pēc izvēles)",
                           "Ваш вопрос помощнику (необязательно)"),
    "assistant.question_hint": ("For example your research question. It is sent as you write it.",
                                "Piemēram, jūsu pētījuma jautājums. Tas tiek nosūtīts tā, kā to uzrakstāt.",
                                "Например, ваш исследовательский вопрос. Он отправляется так, как вы его напишете."),
    "assistant.sources": ("Context to include", "Iekļaujamais konteksts", "Включаемый контекст"),
    "assistant.source.result": ("This result (always included)", "Šis rezultāts (vienmēr iekļauts)",
                                "Этот результат (включается всегда)"),
    "assistant.source.result_detail": (
        "Only the parts the task needs, exactly as in the preview below. Never data rows.",
        "Tikai uzdevumam vajadzīgās daļas, tieši kā priekšskatījumā zemāk. Nekad datu rindas.",
        "Только части, нужные для задачи, в точности как в предпросмотре ниже. Никогда не строки данных.",
    ),
    "assistant.not_allowed": ("Not allowed for this project: {sources}.",
                              "Šim projektam nav atļauts: {sources}.",
                              "Не разрешено для этого проекта: {sources}."),
    "assistant.permissions": ("AI permissions for this project", "Šī projekta MI atļaujas",
                              "Разрешения ИИ для этого проекта"),
    "assistant.no_project": (
        "No project is open, so only this result’s own text can be sent. Open or create a project on Home to allow more context.",
        "Neviens projekts nav atvērts, tāpēc var nosūtīt tikai šī rezultāta tekstu. Lai atļautu vairāk konteksta, atveriet vai izveidojiet projektu sadaļā “Sākums”.",
        "Проект не открыт, поэтому можно отправить только текст этого результата. Чтобы разрешить больше контекста, откройте или создайте проект на главной.",
    ),
    "assistant.rows_blocked": (
        "Data rows need this project’s statement that its data identify nobody.",
        "Datu rindām nepieciešams šī projekta apliecinājums, ka tā dati nevienu neidentificē.",
        "Для строк данных нужно подтверждение, что данные этого проекта никого не идентифицируют.",
    ),
    "assistant.suggested": ("Useful for this task: {sources}", "Noderīgi šim uzdevumam: {sources}",
                            "Полезно для этой задачи: {sources}"),
    "assistant.preview": ("What will be sent", "Kas tiks nosūtīts", "Что будет отправлено"),
    "assistant.preview.to": ("To: {provider} ({host}) · model {model}",
                             "Saņēmējs: {provider} ({host}) · modelis {model}",
                             "Получатель: {provider} ({host}) · модель {model}"),
    "assistant.preview.size": (
        "Size: {chars} characters, about {tokens} tokens. Reply limit: {reply} tokens.",
        "Apjoms: rakstzīmju skaits — {chars}, aptuvenais tokenu skaits — {tokens}. Atbildes tokenu limits — {reply}.",
        "Объём: символов — {chars}, токенов — около {tokens}. Лимит токенов ответа — {reply}.",
    ),
    "assistant.preview.rows_none": ("Data rows: 0 — no row of the dataset is sent.",
                                    "Datu rindas: 0 — neviena datu kopas rinda netiek nosūtīta.",
                                    "Строки данных: 0 — ни одна строка набора данных не отправляется."),
    "assistant.preview.rows_some": (
        "Data rows: {rows} — the first rows of the dataset, exactly as in the text below.",
        "Datu rindas: {rows} — datu kopas pirmās rindas, tieši kā tekstā zemāk.",
        "Строки данных: {rows} — первые строки набора данных, в точности как в тексте ниже.",
    ),
    "assistant.preview.sources": ("Included: {sources}", "Iekļauts: {sources}", "Включено: {sources}"),
    "assistant.preview.text": ("Exact text to be sent", "Precīzs nosūtāmais teksts",
                               "Точный отправляемый текст"),
    "assistant.too_long": (
        "This request is too long to send ({chars} characters; the limit is {limit}). Untick a context source.",
        "Šis pieprasījums ir pārāk garš nosūtīšanai (rakstzīmju skaits — {chars}, limits — {limit}). Noņemiet kādu konteksta avotu.",
        "Этот запрос слишком длинный для отправки (символов — {chars}, лимит — {limit}). Снимите отметку с одного из источников контекста.",
    ),
    "assistant.send": ("Send to {provider} ({model})", "Sūtīt uz {provider} ({model})",
                       "Отправить в {provider} ({model})"),
    "assistant.preview_changed": (
        "The text to be sent changed after the preview was shown. Check the updated preview and press Send again.",
        "Nosūtāmais teksts mainījās pēc priekšskatījuma parādīšanas. Pārbaudiet atjaunināto priekšskatījumu un vēlreiz nospiediet “Sūtīt”.",
        "Отправляемый текст изменился после показа предпросмотра. Проверьте обновлённый предпросмотр и снова нажмите «Отправить».",
    ),
    "assistant.consent": (
        "Pressing Send is your consent to this one request. It is recorded in the project’s activity log: provider, model, sources and tokens — never the text.",
        "Nospiežot “Sūtīt”, jūs piekrītat tieši šim vienam pieprasījumam. Tas tiek ierakstīts projekta darbību žurnālā: pakalpojumu sniedzējs, modelis, avoti un tokeni — nekad teksts.",
        "Нажатие «Отправить» — ваше согласие на этот один запрос. Он записывается в журнал проекта: провайдер, модель, источники и токены — никогда не текст.",
    ),
    "assistant.consent_local": (
        "Pressing Send is your consent to this one request. It is recorded in a log on this computer: provider, model, sources and tokens — never the text.",
        "Nospiežot “Sūtīt”, jūs piekrītat tieši šim vienam pieprasījumam. Tas tiek ierakstīts žurnālā šajā datorā: pakalpojumu sniedzējs, modelis, avoti un tokeni — nekad teksts.",
        "Нажатие «Отправить» — ваше согласие на этот один запрос. Он записывается в журнал на этом компьютере: провайдер, модель, источники и токены — никогда не текст.",
    ),
    "assistant.sending": ("Waiting for {provider} ({model})…", "Gaida atbildi no {provider} ({model})…",
                          "Ожидание ответа от {provider} ({model})…"),
    "assistant.cancel": ("Cancel", "Atcelt", "Отменить"),
    "assistant.draft": ("Draft — not verified", "Melnraksts — nav pārbaudīts", "Черновик — не проверен"),
    "assistant.draft_meta": ("{task} · {provider}, model {model} · {time} · tokens: {tokens}",
                             "{task} · {provider}, modelis {model} · {time} · tokeni: {tokens}",
                             "{task} · {provider}, модель {model} · {time} · токены: {tokens}"),
    "assistant.unverified": (
        "Not found in what was sent — check before any use: {numbers}. These numbers may be invented or altered; the verified values are in this result’s tables.",
        "Nav atrasti nosūtītajā tekstā — pārbaudiet pirms jebkādas lietošanas: {numbers}. Šie skaitļi var būt izdomāti vai mainīti; pārbaudītās vērtības ir šī rezultāta tabulās.",
        "Не найдены в отправленном тексте — проверьте перед любым использованием: {numbers}. Эти числа могут быть выдуманы или изменены; проверенные значения — в таблицах этого результата.",
    ),
    "assistant.unverified_title": ("Unverified numbers", "Nepārbaudīti skaitļi", "Непроверенные числа"),
    "assistant.verified": (
        "Every number in this draft appears in what was sent. The wording is still a draft: read it before you use it.",
        "Katrs šī melnraksta skaitlis ir atrodams nosūtītajā tekstā. Formulējums joprojām ir melnraksts: izlasiet to pirms lietošanas.",
        "Каждое число в этом черновике есть в отправленном тексте. Формулировки всё равно черновые: прочитайте их перед использованием.",
    ),
    "assistant.copy": ("Copy", "Kopēt", "Копировать"),
    "assistant.copied": ("Draft copied.", "Melnraksts nokopēts.", "Черновик скопирован."),
    "assistant.use_note": ("Use as my interpretation note", "Izmantot kā manu interpretācijas piezīmi",
                           "Использовать как мою заметку об интерпретации"),
    "assistant.discard": ("Discard", "Atmest", "Отбросить"),
    "assistant.note_added": (
        "Added to your interpretation note, marked as an unverified AI draft. Edit it in the Interpretation section; the result itself is unchanged.",
        "Pievienots jūsu interpretācijas piezīmei un atzīmēts kā nepārbaudīts MI melnraksts. Rediģējiet to sadaļā “Interpretācija”; pats rezultāts nav mainīts.",
        "Добавлено в вашу заметку об интерпретации с пометкой «непроверенный черновик ИИ». Редактируйте её в разделе «Интерпретация»; сам результат не изменён.",
    ),
    "assistant.note_label": (
        "[AI draft — {provider}, {model}, {time}. Unverified: check every statement and number against the result.]",
        "[MI melnraksts — {provider}, {model}, {time}. Nav pārbaudīts: salīdziniet katru apgalvojumu un skaitli ar rezultātu.]",
        "[Черновик ИИ — {provider}, {model}, {time}. Не проверен: сверьте каждое утверждение и число с результатом.]",
    ),
    "assistant.note_unverified": ("[Numbers not found in what was sent: {numbers}]",
                                  "[Skaitļi, kas nav atrasti nosūtītajā tekstā: {numbers}]",
                                  "[Числа, не найденные в отправленном тексте: {numbers}]"),
    "assistant.note_too_long": (
        "The note would be longer than {limit} characters. Shorten your note first.",
        "Piezīme būtu garāka par atļauto rakstzīmju skaitu ({limit}). Vispirms saīsiniet savu piezīmi.",
        "Заметка стала бы длиннее допустимого числа символов ({limit}). Сначала сократите свою заметку.",
    ),
    "assistant.not_logged": ("This request could not be recorded in the activity log.",
                             "Šo pieprasījumu neizdevās ierakstīt darbību žurnālā.",
                             "Этот запрос не удалось записать в журнал действий."),
    "assistant.error.not_ready": (
        "No AI provider is connected. Open Settings → AI providers to connect one with your own key and choose a model.",
        "Nav pievienots neviens MI pakalpojumu sniedzējs. Atveriet Iestatījumi → AI pakalpojumu sniedzēji, lai to pievienotu ar savu atslēgu un izvēlētos modeli.",
        "ИИ-провайдер не подключён. Откройте «Настройки» → «Провайдеры ИИ», чтобы подключить его со своим ключом и выбрать модель.",
    ),
    "assistant.error.no_store": (
        "The key could not be read from this computer’s credential store, so nothing was sent. Check the key in Settings → AI providers.",
        "Atslēgu neizdevās nolasīt no šī datora akreditācijas datu krātuves, tāpēc nekas netika nosūtīts. Pārbaudiet atslēgu sadaļā Iestatījumi → AI pakalpojumu sniedzēji.",
        "Не удалось прочитать ключ из хранилища учётных данных этого компьютера, поэтому ничего не отправлено. Проверьте ключ в «Настройки» → «Провайдеры ИИ».",
    ),
    "assistant.error.bad_key": (
        "{provider} refused the API key: it may be wrong, expired or without access to this model. Check or replace the key in Settings → AI providers.",
        "{provider} noraidīja API atslēgu: tā var būt nepareiza, beigusies vai bez piekļuves šim modelim. Pārbaudiet vai nomainiet atslēgu sadaļā Iestatījumi → AI pakalpojumu sniedzēji.",
        "{provider} отклонил API-ключ: он может быть неверным, просроченным или без доступа к этой модели. Проверьте или замените ключ в «Настройки» → «Провайдеры ИИ».",
    ),
    "assistant.error.offline": (
        "{provider} could not be reached: this computer may be offline, or a firewall or proxy blocks the connection. Check the connection and try again; everything else works offline.",
        "{provider} nav sasniedzams: dators var būt bezsaistē, vai savienojumu bloķē ugunsmūris vai starpniekserveris. Pārbaudiet savienojumu un mēģiniet vēlreiz; viss pārējais darbojas bezsaistē.",
        "{provider} недоступен: компьютер может быть офлайн, или соединение блокирует брандмауэр либо прокси. Проверьте подключение и повторите попытку; всё остальное работает офлайн.",
    ),
    "assistant.error.rate_limited": (
        "{provider} is receiving too many requests and still refused after several tries (rate limit). Wait a minute and try again.",
        "{provider} saņem pārāk daudz pieprasījumu un atteica arī pēc vairākiem mēģinājumiem (pieprasījumu limits). Pagaidiet minūti un mēģiniet vēlreiz.",
        "{provider} получает слишком много запросов и отказал даже после нескольких попыток (лимит запросов). Подождите минуту и повторите попытку.",
    ),
    "assistant.error.unavailable": (
        "{provider} did not answer properly (a server error). Try again later.",
        "{provider} neatbildēja pareizi (servera kļūda). Mēģiniet vēlāk.",
        "{provider} не ответил должным образом (ошибка сервера). Повторите попытку позже.",
    ),
    "assistant.error.budget": (
        "This request would go over today’s token limit: {used} of {limit} are used, and it needs about {needed}. Nothing was sent. Try again tomorrow, or raise the limit in Settings → AI providers.",
        "Šis pieprasījums pārsniegtu šodienas tokenu limitu: izlietoti {used} no {limit}, un tam vajag aptuveni {needed}. Nekas netika nosūtīts. Mēģiniet rīt vai palieliniet limitu sadaļā Iestatījumi → AI pakalpojumu sniedzēji.",
        "Этот запрос превысил бы дневной лимит токенов: использовано {used} из {limit}, а ему нужно около {needed}. Ничего не отправлено. Повторите завтра или увеличьте лимит в «Настройки» → «Провайдеры ИИ».",
    ),
    "assistant.error.not_allowed": (
        "Not sent: this project does not allow {sources}. Untick it, or change the project’s AI permissions in Settings.",
        "Nav nosūtīts: šis projekts neatļauj {sources}. Noņemiet atzīmi vai mainiet projekta MI atļaujas iestatījumos.",
        "Не отправлено: этот проект не разрешает {sources}. Снимите отметку или измените разрешения ИИ проекта в настройках.",
    ),
    "assistant.error.rows_not_anonymous": (
        "Not sent: data rows can go to an online provider only after you state that this project’s data identify nobody. Untick Data rows, or make that statement in Settings → AI assistance.",
        "Nav nosūtīts: datu rindas tiešsaistes pakalpojumu sniedzējam drīkst nosūtīt tikai pēc jūsu apliecinājuma, ka šī projekta dati nevienu neidentificē. Noņemiet atzīmi “Datu rindas” vai sniedziet šo apliecinājumu sadaļā Iestatījumi → MI palīdzība.",
        "Не отправлено: строки данных можно отправить онлайн-провайдеру только после вашего подтверждения, что данные этого проекта никого не идентифицируют. Снимите отметку «Строки данных» или дайте подтверждение в «Настройки» → «Помощь ИИ».",
    ),
    "assistant.error.no_project": (
        "Not sent: project context can be sent only while a project is open.",
        "Nav nosūtīts: projekta kontekstu var nosūtīt tikai tad, kad projekts ir atvērts.",
        "Не отправлено: контекст проекта можно отправить, только когда проект открыт.",
    ),
    "assistant.error.too_long": (
        "Not sent: the request is too long. Untick a context source and try again.",
        "Nav nosūtīts: pieprasījums ir pārāk garš. Noņemiet kādu konteksta avotu un mēģiniet vēlreiz.",
        "Не отправлено: запрос слишком длинный. Снимите отметку с одного из источников контекста и повторите попытку.",
    ),
    "assistant.error.cancelled": (
        "Cancelled. No draft is kept, and a reply that arrives later is discarded. If the request had already reached {provider}, it is recorded in the activity log.",
        "Atcelts. Melnraksts netiek saglabāts, un vēlāk saņemta atbilde tiek atmesta. Ja pieprasījums jau bija sasniedzis {provider}, tas ir ierakstīts darbību žurnālā.",
        "Отменено. Черновик не сохраняется, а ответ, пришедший позже, отбрасывается. Если запрос уже дошёл до {provider}, он записан в журнал действий.",
    ),
    "assistant.error.not_found": (
        "{provider} does not know the model “{model}”. Choose another model in Settings → AI providers.",
        "{provider} nepazīst modeli “{model}”. Izvēlieties citu modeli sadaļā Iestatījumi → AI pakalpojumu sniedzēji.",
        "{provider} не знает модель «{model}». Выберите другую модель в «Настройки» → «Провайдеры ИИ».",
    ),
    "assistant.error.empty": (
        "{provider} returned no text. Some models spend the whole reply limit on internal reasoning. Try again, or choose another model in Settings.",
        "{provider} neatgrieza tekstu. Daži modeļi visu atbildes limitu izlieto iekšējai spriešanai. Mēģiniet vēlreiz vai izvēlieties citu modeli iestatījumos.",
        "{provider} не вернул текст. Некоторые модели тратят весь лимит ответа на внутренние рассуждения. Повторите попытку или выберите другую модель в настройках.",
    ),
    "assistant.error.timeout": (
        "{provider} did not answer in time, so no draft is shown. The request was not sent again, because {provider} may still process it (and bill it). Try again later, or choose a faster model than “{model}” in Settings → AI providers.",
        "{provider} neatbildēja laikā, tāpēc melnraksts netiek rādīts. Pieprasījums netika nosūtīts atkārtoti, jo {provider} to joprojām var apstrādāt (un par to iekasēt maksu). Mēģiniet vēlāk vai izvēlieties ātrāku modeli nekā “{model}” sadaļā Iestatījumi → AI pakalpojumu sniedzēji.",
        "{provider} не ответил вовремя, поэтому черновик не показан. Запрос не отправлен повторно: {provider} может всё ещё обработать его (и выставить за него счёт). Повторите попытку позже или выберите более быструю модель, чем «{model}», в «Настройки» → «Провайдеры ИИ».",
    ),
    "assistant.error.uncertain": (
        "The connection to {provider} closed after the request was sent and before a reply "
        "came, so no draft is shown. {provider} may have received the request (and may bill "
        "it); it was not sent again. Check your usage with {provider} before sending it once "
        "more.",
        "Savienojums ar {provider} pārtrūka pēc pieprasījuma nosūtīšanas, pirms pienāca atbilde, "
        "tāpēc melnraksts netiek rādīts. {provider} pieprasījumu, iespējams, saņēma (un var par "
        "to iekasēt maksu); tas netika nosūtīts atkārtoti. Pirms sūtāt to vēlreiz, pārbaudiet "
        "lietojumu pie {provider}.",
        "Соединение с {provider} прервалось после отправки запроса, до получения ответа, поэтому "
        "черновик не показан. {provider} мог получить запрос (и выставить за него счёт); повторно "
        "он не отправлен. Прежде чем отправить его ещё раз, проверьте расход у {provider}."),
    "assistant.error.unsupported": (
        "{provider} refused this request for the model “{model}”: the model may not answer a plain text request like this one (for example a model for images, audio or tools), or the request is too long for it. Choose another model in Settings → AI providers.",
        "{provider} noraidīja šo pieprasījumu modelim “{model}”: šis modelis, iespējams, neatbild uz šādu vienkāršu teksta pieprasījumu (piemēram, tas ir attēlu, audio vai rīku modelis), vai pieprasījums tam ir pārāk garš. Izvēlieties citu modeli sadaļā Iestatījumi → AI pakalpojumu sniedzēji.",
        "{provider} отклонил этот запрос для модели «{model}»: возможно, модель не отвечает на такие простые текстовые запросы (например, это модель для изображений, аудио или инструментов) или запрос для неё слишком длинный. Выберите другую модель в «Настройки» → «Провайдеры ИИ».",
    ),
    "assistant.error.malformed": (
        "The reply from {provider} could not be read. Try again.",
        "{provider} atbildi neizdevās nolasīt. Mēģiniet vēlreiz.",
        "Не удалось прочитать ответ от {provider}. Повторите попытку.",
    ),
    "assistant.error.unknown": (
        "The request failed. Try again; if it keeps failing, check Settings → AI providers.",
        "Pieprasījums neizdevās. Mēģiniet vēlreiz; ja tas atkārtojas, pārbaudiet sadaļu Iestatījumi → AI pakalpojumu sniedzēji.",
        "Запрос не удался. Повторите попытку; если ошибка повторяется, проверьте «Настройки» → «Провайдеры ИИ».",
    ),
    # --------------------------------------------------------- projects
    "project.section": ("Research projects", "Pētījumu projekti", "Исследовательские проекты"),
    "project.section_body": (
        "A project keeps its datasets, confirmed measurement levels, questionnaires, results and report together on this computer. Every change is saved automatically.",
        "Projekts glabā kopā savas datu kopas, apstiprinātos mērījumu līmeņus, anketas, rezultātus un atskaiti šajā datorā. Katra izmaiņa tiek saglabāta automātiski.",
        "Проект хранит вместе свои наборы данных, подтверждённые уровни измерения, анкеты, результаты и отчёт на этом компьютере. Каждое изменение сохраняется автоматически.",
    ),
    "project.open_page": ("Open its page", "Atvērt tā lapu", "Открыть его страницу"),
    "project.current": ("Current project", "Pašreizējais projekts", "Текущий проект"),
    "project.saved_auto": ("Saved automatically · last change {time}",
                           "Saglabāts automātiski · pēdējās izmaiņas {time}",
                           "Сохраняется автоматически · последнее изменение {time}"),
    "project.needs_attention": ("Results to review: {count}", "Pārskatāmie rezultāti: {count}",
                                "Результаты для проверки: {count}"),
    "project.new_title": ("New project title", "Jaunā projekta nosaukums", "Название нового проекта"),
    "project.new_hint": ("e.g. Stress and sleep, spring survey", "piem., Stress un miegs, pavasara aptauja",
                         "напр.: Стресс и сон, весенний опрос"),
    "project.create": ("Create project", "Izveidot projektu", "Создать проект"),
    "project.create_keeps": (
        "The dataset and results on screen will be saved in the new project.",
        "Ekrānā redzamā datu kopa un rezultāti tiks saglabāti jaunajā projektā.",
        "Набор данных и результаты на экране будут сохранены в новом проекте.",
    ),
    "settings.accent": ("Accent colour", "Akcenta krāsa", "Акцентный цвет"),
    "settings.accent_note": (
        "Every accent keeps WCAG AA contrast in the light and the dark theme.",
        "Katra akcenta krāsa saglabā WCAG AA kontrastu gaišajā un tumšajā tēmā.",
        "Каждый акцент сохраняет контраст WCAG AA в светлой и тёмной темах.",
    ),
    "accent.blue": ("Blue (default)", "Zila (noklusējums)", "Синий (по умолчанию)"),
    "accent.teal": ("Teal", "Zilganzaļa", "Бирюзовый"),
    "accent.violet": ("Violet", "Violeta", "Фиолетовый"),
    "accent.graphite": ("Graphite", "Grafīta", "Графитовый"),
    # The research journey (Stage 34.5, issue #32).
    "journey.question": ("Question", "Jautājums", "Вопрос"),
    "journey.question.tip": ("The research question or hypothesis, kept in the project.",
                             "Pētījuma jautājums vai hipotēze, saglabāta projektā.",
                             "Исследовательский вопрос или гипотеза, хранится в проекте."),
    "journey.data": ("Data", "Dati", "Данные"),
    "journey.data.tip": ("The dataset and its version used for the analyses.",
                         "Datu kopa un tās versija, ko izmanto analīzēm.",
                         "Набор данных и его версия для анализов."),
    "journey.variables": ("Variables", "Mainīgie", "Переменные"),
    "journey.variables.tip": ("Confirmed measurement levels: identifiers, groups, ordinal categories, quantitative scores.",
                              "Apstiprināti mērījumu līmeņi: identifikatori, grupas, kārtas kategorijas, kvantitatīvi rādītāji.",
                              "Подтверждённые уровни измерения: идентификаторы, группы, порядковые категории, количественные баллы."),
    "journey.design": ("Design", "Plānojums", "План"),
    "journey.design.tip": ("What the study compares or relates, and what must hold for the method.",
                           "Ko pētījums salīdzina vai saista, un kam jābūt spēkā metodei.",
                           "Что исследование сравнивает или связывает и что должно выполняться для метода."),
    "journey.method": ("Method", "Metode", "Метод"),
    # SAI Phase 1 (audit N10): no method count that goes stale when methods are added.
    "journey.method.tip": ("The recommended method and its alternatives, or any method under “All methods”.",
                           "Ieteiktā metode un alternatīvas vai jebkura metode sadaļā “Visas metodes”.",
                           "Рекомендуемый метод и альтернативы или любой метод в разделе «Все методы»."),
    "journey.result": ("Result", "Rezultāts", "Результат"),
    "journey.result.tip": ("Estimates, figure, assumptions and where the numbers come from.",
                           "Novērtējumi, attēls, pieņēmumi un skaitļu izcelsme.",
                           "Оценки, рисунок, допущения и происхождение чисел."),
    "journey.report": ("Report", "Atskaite", "Отчёт"),
    "journey.report.tip": ("The results chosen for the report, in order, ready to export.",
                           "Atskaitei izvēlētie rezultāti secībā, gatavi eksportam.",
                           "Выбранные для отчёта результаты по порядку, готовые к экспорту."),
    "project.question": ("Research question or hypothesis", "Pētījuma jautājums vai hipotēze",
                         "Исследовательский вопрос или гипотеза"),
    "project.question_hint": ("For example: Does the fictional training improve wellbeing compared with the control group, adjusted for baseline?",
                              "Piemēram: vai fiktīvā apmācība uzlabo labsajūtu salīdzinājumā ar kontroles grupu, koriģējot pēc sākuma mērījuma?",
                              "Например: улучшает ли вымышленный тренинг самочувствие по сравнению с контрольной группой с поправкой на исходный уровень?"),
    "project.question_body": (
        "Written before the analysis, it keeps the design honest: the methods follow the question, not the other way round. Saved in the project when you leave the field.",
        "Pierakstīts pirms analīzes, tas palīdz godīgam plānojumam: metodes seko jautājumam, nevis otrādi. Saglabājas projektā, kad pametat lauku.",
        "Записанный до анализа, он удерживает план честным: методы следуют за вопросом, а не наоборот. Сохраняется в проекте, когда вы покидаете поле.",
    ),
    # Project page (Stage 34.5): what the project contains, by kind.
    "nav.project": ("Project", "Projekts", "Проект"),
    "project.none_open": ("No project is open. Create or open one on Home.",
                          "Neviens projekts nav atvērts. Izveidojiet vai atveriet to sākumlapā.",
                          "Ни один проект не открыт. Создайте или откройте проект на главной странице."),
    "project.dashboard_subtitle": (
        "Everything in this project, saved automatically: data sources, questionnaires, results and the report.",
        "Viss šajā projektā, saglabāts automātiski: datu avoti, anketas, rezultāti un atskaite.",
        "Всё, что есть в проекте, сохраняется автоматически: источники данных, анкеты, результаты и отчёт.",
    ),
    "project.all_projects": ("All projects", "Visi projekti", "Все проекты"),
    "project.no_questionnaires": (
        "No questionnaire belongs to this project yet. A questionnaire published while the project is open is kept here.",
        "Šim projektam vēl nav anketu. Anketa, kas publicēta, kamēr projekts ir atvērts, tiek saglabāta šeit.",
        "В проекте пока нет анкет. Анкета, опубликованная при открытом проекте, сохраняется здесь.",
    ),
    "project.questionnaires_body": (
        "Drafts are edited in Questionnaires; published forms collect responses. Analyzing responses adds a separate response dataset to the data sources.",
        "Melnrakstus rediģē sadaļā “Anketas”; publicētās formas apkopo atbildes. Atbilžu analīze pievieno datu avotiem atsevišķu atbilžu datu kopu.",
        "Черновики редактируются в разделе «Анкеты»; опубликованные формы собирают ответы. Анализ ответов добавляет к источникам данных отдельный набор ответов.",
    ),
    "project.no_results": ("No results yet.", "Rezultātu vēl nav.", "Результатов пока нет."),
    "project.all_results": ("All {count} results", "Visi rezultāti ({count})", "Все результаты ({count})"),
    "project.report_count": ("{count} result(s) are in the report.", "Atskaitē ir rezultāti: {count}.",
                             "Результатов в отчёте: {count}."),
    "project.report_empty": (
        "The report is empty. Add results to it from Results.",
        "Atskaite ir tukša. Pievienojiet tai rezultātus sadaļā “Rezultāti”.",
        "Отчёт пуст. Добавьте в него результаты в разделе «Результаты».",
    ),
    "source.title": ("Data sources", "Datu avoti", "Источники данных"),
    "source.body": (
        "Each dataset stays in the project. The one marked “In use” is the one analyses use; choose another at any time.",
        "Katra datu kopa paliek projektā. Analīzes izmanto to, kas atzīmēta kā “Lietošanā”; jebkurā brīdī varat izvēlēties citu.",
        "Каждый набор данных остаётся в проекте. Анализы используют набор с отметкой «Используется»; другой можно выбрать в любой момент.",
    ),
    "source.none": ("No data in this project yet.", "Šajā projektā vēl nav datu.",
                    "В проекте пока нет данных."),
    "source.in_use": ("In use", "Lietošanā", "Используется"),
    "source.use": ("Use this dataset", "Izmantot šo datu kopu", "Использовать этот набор"),
    "source.use_tip": (
        "Analyses use this dataset from now on; the one in use now stays in the project.",
        "Turpmāk analīzes izmantos šo datu kopu; pašreizējā paliek projektā.",
        "Анализы будут использовать этот набор; текущий набор останется в проекте.",
    ),
    "source.now_using": ("Now using {name}. The other datasets stay in the project.",
                         "Tagad izmanto: {name}. Pārējās datu kopas paliek projektā.",
                         "Используется {name}. Остальные наборы данных остаются в проекте."),
    "source.added": ("added {date}", "pievienots {date}", "добавлен {date}"),
    "source.responses": ("Questionnaire responses", "Anketas atbildes", "Ответы на анкету"),
    "source.responses_detail": ("collected with a published questionnaire",
                                "apkopotas ar publicētu anketu",
                                "собраны опубликованной анкетой"),
    "source.derived": ("Prepared dataset", "Sagatavota datu kopa", "Подготовленный набор"),
    "source.derived_from": ("prepared from {name}", "sagatavota no {name}", "подготовлен из {name}"),
    "source.derived_detail": ("prepared in Data", "sagatavota sadaļā “Dati”",
                              "подготовлен в разделе «Данные»"),
    "source.linked": ("Linked file", "Saistīts fails", "Связанный файл"),
    "source.file": ("Imported file", "Importēts fails", "Импортированный файл"),
    "source.copy": ("Stored copy", "Saglabāta kopija", "Сохранённая копия"),
    "source.copy_detail": ("sample or table from the classic interface",
                           "paraugs vai tabula no klasiskās saskarnes",
                           "пример или таблица из классического интерфейса"),
    "next.add_data": ("Next: add the data", "Tālāk: pievienojiet datus", "Далее: добавьте данные"),
    "next.add_data_body": (
        "Open a CSV or Excel file, try a sample dataset, or build a questionnaire to collect the data.",
        "Atveriet CSV vai Excel failu, izmēģiniet parauga datus vai izveidojiet anketu datu vākšanai.",
        "Откройте файл CSV или Excel, попробуйте пример данных или создайте анкету для сбора данных.",
    ),
    "next.use_sample": ("Use a sample dataset", "Izmantot parauga datus", "Взять пример данных"),
    "next.questionnaire": ("Build a questionnaire", "Izveidot anketu", "Создать анкету"),
    "next.continue_draft": ("Continue the draft", "Turpināt melnrakstu", "Продолжить черновик"),
    "next.levels": ("Next: confirm the measurement levels", "Tālāk: apstipriniet mērījumu līmeņus",
                    "Далее: подтвердите уровни измерения"),
    "next.levels_body": (
        "{count} variable(s) have no confirmed level. Methods are offered only for confirmed levels.",
        "Mainīgajiem bez apstiprināta līmeņa: {count}. Metodes tiek piedāvātas tikai apstiprinātiem līmeņiem.",
        "Переменных без подтверждённого уровня: {count}. Методы предлагаются только для подтверждённых уровней.",
    ),
    "next.review_levels": ("Review the variables", "Pārskatīt mainīgos", "Проверить переменные"),
    "next.analyze": ("Next: choose an analysis", "Tālāk: izvēlieties analīzi", "Далее: выберите анализ"),
    "next.analyze_body": (
        "Say what you want to find out; Guided Analysis suggests a method and checks its conditions.",
        "Norādiet, ko vēlaties noskaidrot; vadītā analīze iesaka metodi un pārbauda tās nosacījumus.",
        "Укажите, что хотите выяснить: пошаговый анализ предложит метод и проверит его условия.",
    ),
    "next.choose_analysis": ("Choose an analysis", "Izvēlēties analīzi", "Выбрать анализ"),
    "next.stale": ("Next: review results that need attention", "Tālāk: pārskatiet rezultātus",
                   "Далее: проверьте результаты"),
    "next.stale_body": (
        "{count} result(s) were calculated on data or levels that have changed since.",
        "Rezultāti, kas aprēķināti ar datiem vai līmeņiem, kuri kopš tā laika mainījušies: {count}.",
        "Результатов, рассчитанных на данных или уровнях, которые с тех пор изменились: {count}.",
    ),
    "next.review_results": ("Review results", "Pārskatīt rezultātus", "Проверить результаты"),
    "next.report": ("Next: build the report", "Tālāk: sagatavojiet atskaiti", "Далее: соберите отчёт"),
    "next.report_body": (
        "Add the results you want to report; the report keeps them in the order you choose.",
        "Pievienojiet rezultātus, par kuriem ziņosiet; atskaite tos saglabā jūsu izvēlētajā secībā.",
        "Добавьте результаты, которые войдут в отчёт; отчёт сохранит выбранный вами порядок.",
    ),
    "next.export": ("Next: export the report", "Tālāk: eksportējiet atskaiti", "Далее: экспортируйте отчёт"),
    "next.export_body": (
        "{count} result(s) are in the report. Preview it and export it as text, or save each result as Word.",
        "Atskaitē ir rezultāti: {count}. Priekšskatiet un eksportējiet to kā tekstu vai saglabājiet katru rezultātu Word formātā.",
        "Результатов в отчёте: {count}. Просмотрите его и экспортируйте как текст или сохраните каждый результат в Word.",
    ),
    "next.open_report": ("Open the report", "Atvērt atskaiti", "Открыть отчёт"),
    "project.title_needed": ("Enter a title for the project.", "Ievadiet projekta nosaukumu.",
                             "Введите название проекта."),
    "project.created": ("Created “{title}”. Changes are saved automatically.",
                        "Izveidots “{title}”. Izmaiņas tiek saglabātas automātiski.",
                        "Создан проект «{title}». Изменения сохраняются автоматически."),
    "project.open": ("Open", "Atvērt", "Открыть"),
    "project.open_named": ("Open “{title}”", "Atvērt “{title}”", "Открыть «{title}»"),
    "project.opened": ("Opened “{title}”.", "Atvērts “{title}”.", "Открыт проект «{title}»."),
    "project.is_open": ("Open now", "Atvērts", "Открыт"),
    "project.close": ("Close project", "Aizvērt projektu", "Закрыть проект"),
    "project.closed": ("Project closed. Everything in it is saved.",
                       "Projekts aizvērts. Viss tajā ir saglabāts.",
                       "Проект закрыт. Всё в нём сохранено."),
    "project.duplicate": ("Duplicate", "Dublēt", "Дублировать"),
    "project.duplicated": ("Created the copy “{title}”.", "Izveidota kopija “{title}”.",
                           "Создана копия «{title}»."),
    "project.library_left_out_copy": (
        "The research library could not be read, so the copy was made without it; the library "
        "itself was not changed.",
        "Pētījuma bibliotēku neizdevās nolasīt, tāpēc kopija izveidota bez tās; pati bibliotēka "
        "netika mainīta.",
        "Исследовательскую библиотеку не удалось прочитать, поэтому копия создана без неё; сама "
        "библиотека не изменена."),
    "project.backup": ("Back up…", "Rezerves kopija…", "Резервная копия…"),
    "project.backup_title": ("Save a project backup", "Saglabāt projekta rezerves kopiju",
                             "Сохранить резервную копию проекта"),
    "project.backup_note": (
        "A backup contains the project’s data, including any personal responses. Keep it as carefully as the original data.",
        "Rezerves kopijā ir projekta dati, arī personiskas atbildes, ja tādas ir. Glabājiet to tikpat rūpīgi kā oriģinālos datus.",
        "Резервная копия содержит данные проекта, в том числе личные ответы, если они есть. Храните её так же бережно, как исходные данные.",
    ),
    "project.backup_saved": ("Backup saved: {path}", "Rezerves kopija saglabāta: {path}",
                             "Резервная копия сохранена: {path}"),
    "project.library_left_out_backup": (
        "The research library could not be read, so this backup was made without it; "
        "everything else is in it, and the library itself was not changed.",
        "Pētījuma bibliotēku neizdevās nolasīt, tāpēc šī rezerves kopija izveidota bez tās; "
        "viss pārējais tajā ir, un pati bibliotēka netika mainīta.",
        "Исследовательскую библиотеку не удалось прочитать, поэтому эта резервная копия создана "
        "без неё; всё остальное в ней есть, а сама библиотека не изменена."),
    "project.archive": ("Archive", "Arhivēt", "В архив"),
    "project.unarchive": ("Return from the archive", "Atgriezt no arhīva", "Вернуть из архива"),
    "project.archived": ("Archived “{title}”.", "Arhivēts “{title}”.", "Проект «{title}» перемещён в архив."),
    "project.unarchived": ("“{title}” is active again.", "“{title}” atkal ir aktīvs.",
                           "Проект «{title}» снова активен."),
    "project.archived_badge": ("Archived", "Arhivēts", "В архиве"),
    "project.delete": ("Delete…", "Dzēst…", "Удалить…"),
    "project.delete_title": ("Delete “{title}”?", "Dzēst “{title}”?", "Удалить «{title}»?"),
    "project.delete_body": (
        "The project moves to “Recently deleted” on this computer and can be restored from there. Questionnaires and their responses are not deleted.",
        "Projekts tiek pārvietots uz “Nesen dzēstie” šajā datorā, un to var atjaunot. Anketas un to atbildes netiek dzēstas.",
        "Проект перемещается в «Недавно удалённые» на этом компьютере, и его можно восстановить. Анкеты и ответы на них не удаляются.",
    ),
    "project.delete_confirm": ("Move to Recently deleted", "Pārvietot uz “Nesen dzēstie”",
                               "Переместить в «Недавно удалённые»"),
    "project.deleted": ("Moved “{title}” to Recently deleted.", "“{title}” pārvietots uz “Nesen dzēstie”.",
                        "Проект «{title}» перемещён в «Недавно удалённые»."),
    "project.show_archived": ("Show archived projects", "Rādīt arhivētos projektus",
                              "Показать архивные проекты"),
    "project.restore_backup": ("Restore a backup…", "Atjaunot no rezerves kopijas…",
                               "Восстановить из резервной копии…"),
    "project.restored": ("Restored “{title}” from the backup.", "“{title}” atjaunots no rezerves kopijas.",
                         "Проект «{title}» восстановлен из резервной копии."),
    "project.restore_failed": ("The backup could not be restored: {error}",
                               "Rezerves kopiju neizdevās atjaunot: {error}",
                               "Не удалось восстановить резервную копию: {error}"),
    "project.recently_deleted": ("Recently deleted", "Nesen dzēstie", "Недавно удалённые"),
    "project.restore_deleted": ("Restore", "Atjaunot", "Восстановить"),
    "project.deleted_on": ("Deleted {date}", "Dzēsts {date}", "Удалён {date}"),
    "project.empty": ("No projects yet. Create one to keep your work between sessions.",
                      "Projektu vēl nav. Izveidojiet projektu, lai darbs saglabātos starp sesijām.",
                      "Проектов пока нет. Создайте проект, чтобы работа сохранялась между сеансами."),
    "project.last_opened": ("Last opened {date}", "Pēdējoreiz atvērts {date}", "Последнее открытие {date}"),
    "project.failed": ("The project action failed: {error}", "Darbību ar projektu neizdevās veikt: {error}",
                       "Не удалось выполнить действие с проектом: {error}"),
    "project.unavailable": (
        "Projects cannot be saved in this location ({error}). Your work stays in this session only.",
        "Projektus šajā vietā nevar saglabāt ({error}). Jūsu darbs paliek tikai šajā sesijā.",
        "Проекты нельзя сохранить в этом месте ({error}). Работа остаётся только в этом сеансе.",
    ),
    "project.save_failed": (
        "The last change could not be saved in the project. Your work is still on screen; back up the project and check the free disk space.",
        "Pēdējo izmaiņu neizdevās saglabāt projektā. Jūsu darbs joprojām ir ekrānā; izveidojiet rezerves kopiju un pārbaudiet brīvo vietu diskā.",
        "Последнее изменение не удалось сохранить в проекте. Работа по-прежнему на экране; сделайте резервную копию и проверьте свободное место на диске.",
    ),
    "project.recovered": (
        "The project was not closed properly last time (for example after a crash or power cut). Its last saved state was opened; check the latest results.",
        "Projekts iepriekšējo reizi netika pareizi aizvērts (piemēram, pēc avārijas vai strāvas pārrāvuma). Atvērts pēdējais saglabātais stāvoklis; pārbaudiet jaunākos rezultātus.",
        "В прошлый раз проект не был закрыт корректно (например, после сбоя или отключения питания). Открыто последнее сохранённое состояние; проверьте последние результаты.",
    ),
    "project.dataset_missing": (
        "The project’s dataset could not be read. Saved results are shown from their reports.",
        "Projekta datu kopu neizdevās nolasīt. Saglabātie rezultāti rādīti no to atskaitēm.",
        "Не удалось прочитать набор данных проекта. Сохранённые результаты показаны по их отчётам.",
    ),
    "project.new_version": (
        "The data changed since it was added. The project saved it as a new version; results calculated earlier are marked for review.",
        "Dati ir mainījušies kopš pievienošanas. Projekts tos saglabāja kā jaunu versiju; agrāk aprēķinātie rezultāti ir atzīmēti pārskatīšanai.",
        "Данные изменились после добавления. Проект сохранил их как новую версию; ранее рассчитанные результаты отмечены для проверки.",
    ),
    "project.verified": ("Saved results confirmed by recalculation: {count}",
                         "Saglabātie rezultāti, kas apstiprināti ar pārrēķinu: {count}",
                         "Сохранённые результаты, подтверждённые пересчётом: {count}"),
    "project.stale.data": ("the data changed after this result was calculated",
                           "dati mainījās pēc šī rezultāta aprēķina",
                           "данные изменились после расчёта этого результата"),
    "project.stale.dataset_removed": ("its dataset was removed from the project",
                                      "tā datu kopa tika izņemta no projekta",
                                      "его набор данных удалён из проекта"),
    "project.stale.level": ("the measurement level of {name} changed ({old} → {new})",
                            "mainīgā {name} mērījumu līmenis mainījās ({old} → {new})",
                            "уровень измерения {name} изменился ({old} → {new})"),
    "project.stale.differs": ("recalculating it gives a different report",
                              "pārrēķins dod citu atskaiti", "пересчёт даёт другой отчёт"),
    "project.stale.removed": ("it was removed from the project", "tas tika izņemts no projekta",
                              "он удалён из проекта"),
    "context.project": ("Project: {title}", "Projekts: {title}", "Проект: {title}"),
    "context.project_tip": ("Open the project page. Saved automatically on this computer; switch projects on Home (Ctrl+1).",
                            "Atvērt projekta lapu. Saglabājas automātiski šajā datorā; projektu var mainīt sadaļā “Sākums” (Ctrl+1).",
                            "Открыть страницу проекта. Сохраняется автоматически на этом компьютере; сменить проект можно на главной (Ctrl+1)."),
    "context.no_project": ("No project", "Nav projekta", "Без проекта"),
    "context.no_project_tip": ("Work is kept for this session only. Create a project on Home to save it.",
                               "Darbs glabājas tikai šajā sesijā. Lai to saglabātu, izveidojiet projektu sadaļā “Sākums”.",
                               "Работа хранится только в этом сеансе. Чтобы сохранить её, создайте проект на главной."),
    # ------------------------------------------------------------- data
    "data.title": ("Data", "Dati", "Данные"),
    "data.subtitle": (
        "Import a file, confirm what each variable measures and prepare scores without changing the original.",
        "Importējiet failu, apstipriniet, ko mēra katrs mainīgais, un sagatavojiet rādītājus, nemainot oriģinālu.",
        "Импортируйте файл, подтвердите, что измеряет каждая переменная, и подготовьте баллы, не меняя оригинал.",
    ),
    "data.empty.title": ("No dataset yet", "Datu kopas vēl nav", "Данных пока нет"),
    "data.empty.body": (
        "Open a CSV or Excel file, or load fictional sample data to explore.",
        "Atveriet CSV vai Excel failu vai ielādējiet izdomātus parauga datus.",
        "Откройте файл CSV или Excel или загрузите вымышленный пример.",
    ),
    "data.open": ("Open CSV / Excel…", "Atvērt CSV / Excel…", "Открыть CSV / Excel…"),
    "data.sample": ("Load sample data", "Ielādēt parauga datus", "Загрузить пример"),
    "data.sample_pick": ("Sample dataset", "Parauga datu kopa", "Пример данных"),
    "data.rows": ("Rows", "Rindas", "Строки"),
    "data.variables": ("Variables", "Mainīgie", "Переменные"),
    "data.missing": ("Missing cells", "Trūkstošās šūnas", "Пропуски"),
    "data.source": ("Source", "Avots", "Источник"),
    "data.dictionary": ("Variable dictionary", "Mainīgo vārdnīca", "Словарь переменных"),
    "data.dictionary.help": (
        "Suggestions come from storage type and distinct values only. Confirm each level from what the column holds: identifiers (every value unique), group labels, the codes of an ordinal response scale, or a quantitative score. Numeric storage does not prove a quantitative measurement.",
        "Ieteikumi balstās tikai uz glabāšanas tipu un atšķirīgo vērtību skaitu. Apstipriniet katru līmeni pēc kolonnas satura: identifikatori (katra vērtība unikāla), grupu nosaukumi, kārtas atbilžu skalas kodi vai kvantitatīvs rādītājs. Skaitliska glabāšana nepierāda kvantitatīvu mērījumu.",
        "Подсказки основаны только на типе хранения и числе различных значений. Подтверждайте уровень по содержимому столбца: идентификаторы (все значения уникальны), названия групп, коды порядковой шкалы ответов или количественный балл. Числовой тип не доказывает количественную шкалу.",
    ),
    "data.col.variable": ("Variable", "Mainīgais", "Переменная"),
    "data.col.storage": ("Stored as", "Glabāts kā", "Тип"),
    "data.col.suggested": ("Suggested", "Ieteikts", "Подсказка"),
    "data.col.level": ("Measurement level (you confirm)", "Mērījuma līmenis (apstipriniet)",
                       "Уровень измерения (подтвердите)"),
    "data.col.missing": ("Missing", "Trūkst", "Пропуски"),
    "data.col.distinct": ("Distinct", "Atšķirīgas", "Различных"),
    "data.col.values": ("Values (count)", "Vērtības (skaits)", "Значения (число)"),
    "data.accept_suggestions": ("Use suggestions for unconfirmed variables",
                                "Izmantot ieteikumus neapstiprinātajiem mainīgajiem",
                                "Принять подсказки для неподтверждённых переменных"),
    "data.accept_confirm": (
        "I checked these levels against the questionnaire or codebook",
        "Es pārbaudīju šos līmeņus pēc anketas vai kodu grāmatas",
        "Я сверил(а) эти уровни с анкетой или кодовой книгой",
    ),
    "data.accept_explain": (
        "Choose each variable’s level in the “Measurement level (you confirm)” column. Or, after checking the suggestions against the questionnaire or codebook, confirm all remaining ones at once.",
        "Izvēlieties katra mainīgā līmeni kolonnā “Mērījuma līmenis (apstipriniet)”. Vai, pārbaudījuši ieteikumus pēc anketas vai kodu grāmatas, apstipriniet visus atlikušos uzreiz.",
        "Выберите уровень каждой переменной в столбце «Уровень измерения (подтвердите)». Или, сверив подсказки с анкетой или кодовой книгой, подтвердите все оставшиеся сразу.",
    ),
    "data.accept_tick_first": (
        "Tick the box first: it records that you checked the suggested levels.",
        "Vispirms atzīmējiet izvēles rūtiņu: tā apliecina, ka pārbaudījāt ieteiktos līmeņus.",
        "Сначала поставьте отметку: она подтверждает, что вы проверили предложенные уровни.",
    ),
    "data.accept_none_left": (
        "Every variable already has a confirmed level.",
        "Visiem mainīgajiem jau ir apstiprināts līmenis.",
        "У всех переменных уровень уже подтверждён.",
    ),
    "data.next_levels_body": (
        "{count} of {total} variables still need a confirmed measurement level. The suggestions are only a starting point: numeric storage does not prove a quantitative scale.",
        "{count} no {total} mainīgajiem vēl vajag apstiprinātu mērījumu līmeni. Ieteikumi ir tikai sākumpunkts: skaitliska glabāšana nepierāda kvantitatīvu skalu.",
        "Переменных без подтверждённого уровня: {count} из {total}. Подсказки — лишь отправная точка: числовой тип не доказывает количественную шкалу.",
    ),
    "data.next_analyze_body": (
        "All {total} variables have a confirmed measurement level.",
        "Visiem {total} mainīgajiem ir apstiprināts mērījumu līmenis.",
        "У всех переменных ({total}) подтверждён уровень измерения.",
    ),
    "data.accept_done": ("{count} levels confirmed from suggestions.",
                         "No ieteikumiem apstiprināti līmeņi: {count}.",
                         "Подтверждено уровней по подсказкам: {count}."),
    "data.preview": ("Data preview (first {count} rows)", "Datu priekšskatījums (pirmās {count} rindas)",
                     "Просмотр данных (первые {count} строк)"),
    "data.prepare": ("Prepare data", "Sagatavot datus", "Подготовка данных"),
    "data.prepare.body": (
        "Recode, reverse-score, mark missing codes and build scale scores. Steps are recorded; the original file stays unchanged.",
        "Pārkodējiet, apgrieziet skalu, atzīmējiet trūkstošo vērtību kodus un veidojiet skalu rādītājus. Soļi tiek pierakstīti; oriģinālais fails paliek nemainīgs.",
        "Перекодируйте, обращайте пункты, отмечайте коды пропусков и считайте баллы шкал. Шаги записываются; исходный файл не меняется.",
    ),
    "data.prepare.open": ("Show preparation tools", "Rādīt sagatavošanas rīkus",
                          "Показать инструменты подготовки"),
    "data.import_options": ("Import options", "Importa iestatījumi", "Параметры импорта"),
    "data.import_options.body": (
        "Choose the worksheet, header row, separator or encoding if the file was not read as expected. Ambiguous answers stay text until you recode them.",
        "Izvēlieties darblapu, galvenes rindu, atdalītāju vai kodējumu, ja fails nolasīts nepareizi. Neskaidras atbildes paliek teksts, līdz tās pārkodējat.",
        "Укажите лист, строку заголовков, разделитель или кодировку, если файл прочитан неверно. Неоднозначные ответы остаются текстом, пока вы их не перекодируете.",
    ),
    "data.reimport": ("Re-import with these options", "Importēt atkārtoti ar šiem iestatījumiem",
                      "Импортировать заново с этими параметрами"),
    "data.diagnostics": ("Import diagnostics", "Importa diagnostika", "Проверка импорта"),
    "data.loaded": ("Loaded {name}.", "Ielādēts: {name}.", "Загружено: {name}."),
    "data.load_failed": ("Could not open the file: {error}. The previous dataset is unchanged.",
                         "Failu neizdevās atvērt: {error}. Iepriekšējā datu kopa nav mainīta.",
                         "Не удалось открыть файл: {error}. Предыдущие данные не изменены."),
    "data.path_fallback": ("File dialog not opening? Paste the full path:",
                           "Faila dialogs neatveras? Ielīmējiet pilnu ceļu:",
                           "Диалог не открывается? Вставьте полный путь:"),
    "data.path_open": ("Open path", "Atvērt ceļu", "Открыть путь"),
    "storage.number": ("Number", "Skaitlis", "Число"),
    "storage.text": ("Text", "Teksts", "Текст"),
    "storage.empty": ("Empty", "Tukšs", "Пусто"),
    "level.unknown": ("Not confirmed", "Nav apstiprināts", "Не подтверждён"),
    "level.id": ("Identifier", "Identifikators", "Идентификатор"),
    "level.nominal": ("Nominal (categories)", "Nominālais (kategorijas)", "Номинальный (категории)"),
    "level.ordinal": ("Ordinal (ordered)", "Ordinālais (sakārtots)", "Порядковый"),
    "level.scale": ("Quantitative", "Kvantitatīvs", "Количественный"),
    "level.binary": ("Binary 0/1", "Binārs 0/1", "Бинарный 0/1"),
    # ---------------------------------------------------------- analyze
    "analyze.title": ("Analyze", "Analīze", "Анализ"),
    "analyze.subtitle": (
        "Describe your question in plain words, or open any method directly.",
        "Aprakstiet savu jautājumu vienkāršiem vārdiem vai atveriet jebkuru metodi tieši.",
        "Опишите вопрос простыми словами или сразу откройте любой метод.",
    ),
    "analyze.mode.guided": ("Guided", "Ar palīgu", "С подсказками"),
    "analyze.mode.all": ("All methods", "Visas metodes", "Все методы"),
    "analyze.needs_data": (
        "Open a dataset first. The guided steps use your variable dictionary.",
        "Vispirms atveriet datu kopu. Vadītie soļi izmanto jūsu mainīgo vārdnīcu.",
        "Сначала откройте данные. Пошаговый режим использует словарь переменных.",
    ),
    "step.goal": ("What do you want to find out?", "Ko vēlaties noskaidrot?", "Что вы хотите выяснить?"),
    "step.variables": ("Which variables?", "Kuri mainīgie?", "Какие переменные?"),
    "step.design": ("Check the design", "Pārbaudiet pētījuma plānu", "Проверьте дизайн"),
    "step.method": ("Recommended method", "Ieteiktā metode", "Рекомендуемый метод"),
    "goal.compare": ("Compare groups", "Salīdzināt grupas", "Сравнить группы"),
    "goal.compare.body": (
        "Test whether independent groups, formed by one or two variables, differ on an outcome, optionally adjusted for a baseline or other covariate (ANCOVA).",
        "Pārbaudīt, vai neatkarīgas grupas, ko veido viens vai divi mainīgie, atšķiras pēc rezultāta, pēc izvēles koriģējot pēc sākuma mērījuma vai cita kovariāta (ANCOVA).",
        "Проверить, различаются ли по показателю независимые группы, заданные одной или двумя переменными, при необходимости с поправкой на исходный уровень или другую ковариату (ANCOVA).",
    ),
    "goal.change": ("Compare repeated measurements", "Salīdzināt atkārtotus mērījumus",
                    "Сравнить повторные измерения"),
    "goal.change.body": ("Did the same people score differently across occasions or conditions?",
                         "Vai tiem pašiem cilvēkiem rezultāti atšķiras dažādos mērījumos?",
                         "Изменились ли показатели одних и тех же людей между измерениями?"),
    "goal.relate": ("Relationship between two variables", "Divu mainīgo sakarība",
                    "Связь двух переменных"),
    "goal.relate.body": ("Do two measures tend to rise and fall together?",
                         "Vai divi rādītāji mēdz mainīties kopā?",
                         "Изменяются ли два показателя согласованно?"),
    "goal.associate": ("Association between categories", "Kategoriju saistība",
                       "Связь категорий"),
    "goal.associate.body": ("Are two categorical variables related?",
                            "Vai divi kategoriāli mainīgie ir saistīti?",
                            "Связаны ли две категориальные переменные?"),
    "goal.predict": ("Predict an outcome", "Prognozēt rezultātu", "Предсказать показатель"),
    "goal.predict.body": ("How do several predictors relate to one outcome?",
                          "Kā vairāki prediktori saistīti ar vienu rezultātu?",
                          "Как несколько предикторов связаны с одним показателем?"),
    "goal.scale": ("Check a questionnaire scale", "Pārbaudīt anketas skalu", "Проверить шкалу анкеты"),
    "goal.scale.body": ("Do items measure one construct consistently (α, ω)?",
                        "Vai jautājumi saskaņoti mēra vienu konstruktu (α, ω)?",
                        "Согласованно ли пункты измеряют один конструкт (α, ω)?"),
    "goal.structure": ("Explore questionnaire structure", "Izpētīt anketas struktūru",
                       "Исследовать структуру анкеты"),
    "goal.structure.body": ("Which items group together (EFA / PCA)?",
                            "Kuri jautājumi veido grupas (EFA / PCA)?",
                            "Какие пункты группируются вместе (EFA / PCA)?"),
    "goal.describe": ("Describe a variable", "Aprakstīt mainīgo", "Описать переменную"),
    "goal.describe.body": (
        "Explore one variable: its distribution, spread and outliers, overall or by group. No hypothesis is tested.",
        "Izpētīt vienu mainīgo: sadalījumu, izkliedi un izlēcējus kopumā vai pa grupām. Hipotēze netiek pārbaudīta.",
        "Изучить одну переменную: распределение, разброс и выбросы, в целом или по группам. Гипотеза не проверяется.",
    ),
    "role.outcome": ("Outcome", "Rezultāts", "Зависимая переменная"),
    "role.group": ("Group variable", "Grupu mainīgais", "Группирующая переменная"),
    "role.x": ("First variable", "Pirmais mainīgais", "Первая переменная"),
    "role.y": ("Second variable", "Otrais mainīgais", "Вторая переменная"),
    "role.a": ("First categorical variable", "Pirmais kategoriālais mainīgais",
               "Первая категориальная переменная"),
    "role.b": ("Second categorical variable", "Otrais kategoriālais mainīgais",
               "Вторая категориальная переменная"),
    "role.measures": ("Repeated measurements, in time order", "Atkārtotie mērījumi laika secībā",
                      "Повторные измерения по порядку"),
    "role.predictors": ("Predictors", "Prognozētāji", "Предикторы"),
    "role.covariates": ("Covariates (optional)", "Kovariāti (pēc izvēles)", "Ковариаты (необязательно)"),
    "role.adjust_for": ("Adjust for (optional): quantitative covariates such as a baseline score",
                        "Koriģēt pēc (pēc izvēles): kvantitatīvi kovariāti, piemēram, sākuma rezultāts",
                        "С поправкой на (необязательно): количественные ковариаты, например исходный балл"),
    "block.adjust_outcome": (
        "Adjusting for covariates (ANCOVA) needs a quantitative outcome, and {name} is recorded as {level}. Leave “Adjust for” empty to compare the groups without adjustment, or correct the level in Data if it was recorded wrongly.",
        "Korekcijai pēc kovariātiem (ANCOVA) vajag kvantitatīvu rezultātu, bet {name} ir atzīmēts kā {level}. Atstājiet laukus “Koriģēt pēc” tukšus, lai salīdzinātu bez korekcijas, vai izlabojiet līmeni sadaļā “Dati”.",
        "Для поправки на ковариаты (ANCOVA) нужен количественный показатель, а {name} отмечен как {level}. Оставьте «С поправкой на» пустым, чтобы сравнить группы без поправки, или исправьте уровень в разделе «Данные».",
    ),
    "block.group_count_adjusted": (
        "{name} has {count} groups; an adjusted comparison here needs 2–6 groups.",
        "{name} ir {count} grupas; koriģētam salīdzinājumam šeit vajag 2–6 grupas.",
        "В {name} групп: {count}; для сравнения с поправкой здесь нужно 2–6 групп.",
    ),
    "why.ancova_adjusted": (
        "You compare {group} on {outcome} while holding {covariates} constant: ANCOVA tests whether the adjusted group means differ. This is a hypothesis test, not an exploration of the data.",
        "Jūs salīdzināt {group} pēc {outcome}, turot {covariates} nemainīgus: ANCOVA pārbauda, vai koriģētie grupu vidējie atšķiras. Tā ir hipotēzes pārbaude, nevis datu izpēte.",
        "Вы сравниваете {group} по {outcome} при фиксированных {covariates}: ANCOVA проверяет, различаются ли скорректированные средние групп. Это проверка гипотезы, а не исследование данных.",
    ),
    "why.ancova_design": (
        "Why the design matters: the covariate must be measured before the groups could affect it (for example a baseline), relate linearly to the outcome, and have the same slope in every group. If a covariate could itself be changed by the group, adjusting for it can hide or invent a group effect.",
        "Kāpēc plānojums ir svarīgs: kovariātam jābūt izmērītam, pirms grupas varēja to ietekmēt (piemēram, sākuma mērījums), jābūt lineāri saistītam ar rezultātu un ar vienādu slīpumu visās grupās. Ja grupa pati var mainīt kovariātu, korekcija var noslēpt vai radīt grupas efektu.",
        "Почему важен план: ковариата должна быть измерена до того, как группа могла на неё повлиять (например, исходный уровень), линейно связана с показателем и иметь одинаковый наклон во всех группах. Если группа сама может менять ковариату, поправка может скрыть или создать эффект группы.",
    ),
    "alt.unadjusted": (
        "The same comparison without adjustment (Welch), to report next to the adjusted result.",
        "Tas pats salīdzinājums bez korekcijas (Welch), ko norādīt līdzās koriģētajam rezultātam.",
        "То же сравнение без поправки (Уэлч), чтобы привести рядом со скорректированным результатом.",
    ),
    "role.items": ("Questionnaire items", "Anketas jautājumi", "Пункты анкеты"),
    "role.variable": ("Variable", "Mainīgais", "Переменная"),
    "role.group_optional": ("Group (optional)", "Grupa (pēc izvēles)", "Группа (необязательно)"),
    "role.choose": ("Choose…", "Izvēlieties…", "Выберите…"),
    "role.none": ("None", "Nav", "Нет"),
    "design.level_of": ("Measurement level of {name}", "{name}: mērījuma līmenis",
                        "Уровень измерения: {name}"),
    "design.groups_found": ("{name} has {count} groups in the data: {labels}",
                            "{name}: datos ir {count} grupas: {labels}",
                            "{name}: в данных {count} групп(ы): {labels}"),
    "design.independent": ("The groups contain different, independent people",
                           "Grupās ir dažādi, neatkarīgi cilvēki",
                           "В группах разные, независимые люди"),
    "design.same_people": ("Each row holds all measurements of the SAME person",
                           "Katrā rindā ir visi TĀ PAŠA cilvēka mērījumi",
                           "Каждая строка содержит все измерения ОДНОГО человека"),
    "design.construct": (
        "The items are meant to measure one construct and reverse-keyed items are already recoded",
        "Jautājumi paredzēti viena konstrukta mērīšanai, un apgrieztie jautājumi jau ir pārkodēti",
        "Пункты измеряют один конструкт, обратные пункты уже перекодированы",
    ),
    "design.assumptions": (
        "I reviewed distributions, outliers and the assumptions of the chosen method",
        "Es pārskatīju sadalījumus, izlēcējus un izvēlētās metodes pieņēmumus",
        "Я проверил(а) распределения, выбросы и допущения выбранного метода",
    ),
    "design.blocked": ("Before a recommendation:", "Pirms ieteikuma:", "Перед рекомендацией:"),
    "design.confirm_level": ("Confirm the measurement level of {name}.",
                             "Apstipriniet {name} mērījuma līmeni.",
                             "Подтвердите уровень измерения переменной {name}."),
    "design.saved_level": ("Saved to the variable dictionary.", "Saglabāts mainīgo vārdnīcā.",
                           "Сохранено в словаре переменных."),
    # Stage 36.8 (K1): why a box ticked earlier is empty now.
    "design.reconfirm": (
        "Confirm these checks again: a confirmation holds only for the variables, data and method it was given for.",
        "Apstipriniet šīs pārbaudes vēlreiz: apstiprinājums ir spēkā tikai tiem mainīgajiem, datiem un metodei, kam tas tika dots.",
        "Подтвердите эти проверки снова: подтверждение действует только для тех переменных, данных и метода, для которых оно было дано."),
    "rec.title": ("Recommended: {method}", "Ieteikts: {method}", "Рекомендуется: {method}"),
    "rec.why": ("Why this method", "Kāpēc šī metode", "Почему этот метод"),
    "rec.alternatives": ("Alternatives", "Alternatīvas", "Альтернативы"),
    "rec.checks": ("Your checks before trusting the result", "Jūsu pārbaudes pirms rezultāta izmantošanas",
                   "Ваши проверки перед использованием результата"),
    "rec.not_automatic": (
        "Assumptions are not tested automatically and no single normality test decides the method. These checks are your judgement.",
        "Pieņēmumi netiek pārbaudīti automātiski, un neviens normalitātes tests neizvēlas metodi. Šīs pārbaudes ir jūsu spriedums.",
        "Допущения не проверяются автоматически, и ни один тест на нормальность не выбирает метод. Эти проверки — ваше профессиональное решение.",
    ),
    "rec.run": ("Run {method}", "Palaist: {method}", "Выполнить: {method}"),
    "rec.use_instead": ("Use instead", "Izmantot šo", "Выбрать вместо"),
    "rec.chosen": ("Your choice", "Jūsu izvēle", "Ваш выбор"),
    "rec.recommended": ("Recommended", "Ieteikts", "Рекомендуется"),
    "rec.open_advanced": ("Open with all options", "Atvērt ar visiem iestatījumiem",
                          "Открыть со всеми параметрами"),
    "run.running": ("Calculating…", "Notiek aprēķins…", "Идёт расчёт…"),
    "run.failed": ("The analysis did not run: {error}", "Analīze netika izpildīta: {error}",
                   "Анализ не выполнен: {error}"),
    "run.done": ("Result ready.", "Rezultāts gatavs.", "Результат готов."),
    "catalog.search": ("Search methods", "Meklēt metodes", "Поиск методов"),
    "catalog.hint": (
        "Every classic analysis area is here. Methods run on the same engine as the guided mode.",
        "Šeit ir visas klasiskās analīzes sadaļas. Metodes izmanto to pašu dzinēju kā vadītais režīms.",
        "Здесь все разделы классического анализа. Методы используют тот же движок, что и пошаговый режим.",
    ),
    "catalog.none": ("No method matches.", "Neviena metode neatbilst.", "Метод не найден."),
    "fam.describe": ("Describe", "Aprakstīt", "Описание"),
    "fam.measurement": ("Questionnaire scales", "Anketu skalas", "Шкалы анкет"),
    "fam.relationships": ("Relationships", "Sakarības", "Связи"),
    "fam.differences": ("Differences and change", "Atšķirības un izmaiņas", "Различия и изменения"),
    "fam.models": ("Models", "Modeļi", "Модели"),
    "form.options": ("Options", "Iestatījumi", "Параметры"),
    "form.confirmations": ("Your confirmations", "Jūsu apstiprinājumi", "Ваши подтверждения"),
    "form.run": ("Run analysis (Ctrl+Enter)", "Palaist analīzi (Ctrl+Enter)",
                 "Выполнить анализ (Ctrl+Enter)"),
    "form.back": ("All methods", "Visas metodes", "Все методы"),
    # ---------------------------------------------------------- results
    "results.title": ("Results", "Rezultāti", "Результаты"),
    "results.subtitle": (
        "Every analysis of this session, with estimates, figure, interpretation and exports.",
        "Visas šīs sesijas analīzes ar novērtējumiem, attēlu, interpretāciju un eksportu.",
        "Все анализы этой сессии: оценки, рисунок, интерпретация и экспорт.",
    ),
    "results.empty.title": ("No results yet", "Rezultātu vēl nav", "Результатов пока нет"),
    "results.empty.body": ("Run an analysis in Analyze; results appear here.",
                           "Palaidiet analīzi sadaļā “Analīze”; rezultāti parādīsies šeit.",
                           "Выполните анализ в разделе «Анализ» — результаты появятся здесь."),
    "results.session_note": (
        "Results are kept for this session only. Create a project on Home to save them.",
        "Rezultāti glabājas tikai šajā sesijā. Lai tos saglabātu, izveidojiet projektu sadaļā “Sākums”.",
        "Результаты хранятся только в этом сеансе. Чтобы сохранить их, создайте проект на главной.",
    ),
    "results.project_note": (
        "Results are saved automatically in the project “{title}”.",
        "Rezultāti tiek automātiski saglabāti projektā “{title}”.",
        "Результаты автоматически сохраняются в проекте «{title}».",
    ),
    "results.stale": ("Review needed", "Jāpārskata", "Требует проверки"),
    "results.stale_title": ("This result may no longer match the data",
                            "Šis rezultāts, iespējams, vairs neatbilst datiem",
                            "Этот результат может больше не соответствовать данным"),
    "results.stale_body": ("It was calculated before these changes: {reasons}.",
                           "Tas tika aprēķināts pirms šīm izmaiņām: {reasons}.",
                           "Он был рассчитан до этих изменений: {reasons}."),
    "results.recalculate": ("Recalculate with current data", "Pārrēķināt ar pašreizējiem datiem",
                            "Пересчитать на текущих данных"),
    "results.recalculated": ("Recalculated with the current data as a new result.",
                             "Pārrēķināts ar pašreizējiem datiem kā jauns rezultāts.",
                             "Пересчитано на текущих данных как новый результат."),
    "results.saved_copy": ("Saved in the project", "Saglabāts projektā", "Сохранено в проекте"),
    "results.not_reproducible": (
        "This saved result could not be calculated again from its data, so this export is not available. Copy or save its text, or recalculate with the current data.",
        "Šo saglabāto rezultātu neizdevās atkārtoti aprēķināt no tā datiem, tāpēc šis eksports nav pieejams. Kopējiet vai saglabājiet tā tekstu vai pārrēķiniet ar pašreizējiem datiem.",
        "Этот сохранённый результат не удалось заново рассчитать по его данным, поэтому этот экспорт недоступен. Скопируйте или сохраните его текст либо пересчитайте на текущих данных.",
    ),
    "results.answer": ("Summary", "Kopsavilkums", "Итог"),
    "results.dash_note": ("— = not calculated by this method.", "— = šī metode to neaprēķina.",
                          "— = этим методом не рассчитывается."),
    "results.interpretation_hint": (
        "Conservative draft used in the Word report; add your own interpretation below.",
        "Piesardzīgs melnraksts Word atskaitei; zemāk pievienojiet savu interpretāciju.",
        "Осторожный черновик для отчёта Word; ниже добавьте свою интерпретацию.",
    ),
    "results.estimates": ("Key estimates", "Galvenie novērtējumi", "Ключевые оценки"),
    "results.table": ("APA-style table", "APA stila tabula", "Таблица в стиле APA"),
    "results.verified": ("{title}: verified estimates", "{title}: pārbaudītie novērtējumi",
                         "{title}: проверенные оценки"),
    "results.figure": ("Figure", "Attēls", "Рисунок"),
    # SAI Phase 1 (audit N9): the caption under a result's figure carries the
    # number the PNG and Word exports print.
    "results.figure_caption": ("Figure {number}. {title}", "{number}. attēls. {title}",
                               "Рисунок {number}. {title}"),
    "results.figure_number_invalid": ("Enter a whole number from 1 to 999.",
                                      "Ievadiet veselu skaitli no 1 līdz 999.",
                                      "Введите целое число от 1 до 999."),
    "results.enlarge": ("Enlarge figure", "Palielināt attēlu", "Увеличить рисунок"),
    "results.interpretation": ("Interpretation", "Interpretācija", "Интерпретация"),
    "results.notes": ("Researcher interpretation (optional, unverified)",
                      "Pētnieka interpretācija (pēc izvēles, nepārbaudīta)",
                      "Интерпретация исследователя (необязательно, не проверена)"),
    "results.checks": ("Assumptions and cautions", "Pieņēmumi un brīdinājumi", "Допущения и ограничения"),
    "results.report": ("Full report", "Pilns ziņojums", "Полный отчёт"),
    "results.provenance": ("Method and provenance", "Metode un izcelsme", "Метод и происхождение"),
    "results.copy": ("Copy report", "Kopēt ziņojumu", "Копировать отчёт"),
    "results.copied": ("Report copied to the clipboard.", "Ziņojums nokopēts starpliktuvē.",
                       "Отчёт скопирован в буфер обмена."),
    "results.save_txt": ("Save TXT…", "Saglabāt TXT…", "Сохранить TXT…"),
    "results.save_png": ("Save APA figure PNG…", "Saglabāt APA attēlu PNG…", "Сохранить рисунок APA (PNG)…"),
    "results.save_docx": ("Save Word report…", "Saglabāt Word atskaiti…", "Сохранить отчёт Word…"),
    "results.add_report": ("Add to report", "Pievienot atskaitei", "Добавить в отчёт"),
    "results.in_report": ("In report", "Atskaitē", "В отчёте"),
    "results.saved": ("Saved: {path}", "Saglabāts: {path}", "Сохранено: {path}"),
    "results.save_failed": ("Could not save: {error}", "Neizdevās saglabāt: {error}",
                            "Не удалось сохранить: {error}"),
    # Every save ends with one of these (workspace_files.py).
    "save.cancelled": ("Saving was cancelled. No file was written.",
                       "Saglabāšana atcelta. Fails netika ierakstīts.",
                       "Сохранение отменено. Файл не записан."),
    "save.saved": ("Saved: {path}", "Saglabāts: {path}", "Сохранено: {path}"),
    "save.dialog_failed": (
        "The save dialog could not be opened ({reason}). Try again; if it keeps failing, restart the application.",
        "Saglabāšanas logu neizdevās atvērt ({reason}). Mēģiniet vēlreiz; ja kļūda atkārtojas, restartējiet lietotni.",
        "Не удалось открыть окно сохранения ({reason}). Попробуйте ещё раз; если ошибка повторяется, перезапустите приложение.",
    ),
    "save.not_written": (
        "{name} was not written to {folder}. Choose another folder and try again.",
        "{name} netika ierakstīts mapē {folder}. Izvēlieties citu mapi un mēģiniet vēlreiz.",
        "Файл {name} не записан в папку {folder}. Выберите другую папку и попробуйте ещё раз.",
    ),
    "save.is_folder": ("“{name}” is a folder. Type a file name instead.",
                       "“{name}” ir mape. Ierakstiet faila nosaukumu.",
                       "«{name}» — это папка. Введите имя файла."),
    "save.file_locked": (
        "{name} could not be replaced: it is open in another program or read-only. Close it there, or save under another name.",
        "{name} neizdevās aizstāt: tas ir atvērts citā programmā vai ir tikai lasāms. Aizveriet to vai saglabājiet ar citu nosaukumu.",
        "Не удалось заменить {name}: файл открыт в другой программе или доступен только для чтения. Закройте его или сохраните под другим именем.",
    ),
    "save.folder_read_only": (
        "This folder cannot be written to: {folder}. Choose another folder, for example Documents.",
        "Šajā mapē nevar ierakstīt: {folder}. Izvēlieties citu mapi, piemēram, “Dokumenti”.",
        "В эту папку нельзя записывать: {folder}. Выберите другую папку, например «Документы».",
    ),
    "save.blocked": (
        "The system did not allow a new file in the folder {folder} (protected folders or security software can block it). Choose another folder.",
        "Sistēma neļāva izveidot jaunu failu mapē {folder} (to var bloķēt aizsargātas mapes vai drošības programmatūra). Izvēlieties citu mapi.",
        "Система не разрешила создать файл в папке {folder} (это могут блокировать защищённые папки или защитные программы). Выберите другую папку.",
    ),
    "save.folder_missing": (
        "The folder {folder} does not exist (it may have been moved, or a drive was disconnected). Choose an existing folder.",
        "Mape {folder} neeksistē (tā varētu būt pārvietota vai disks atvienots). Izvēlieties esošu mapi.",
        "Папка {folder} не существует (возможно, её переместили или отключили диск). Выберите существующую папку.",
    ),
    "save.disk_full": (
        "There is not enough space for {name} in the folder {folder}. Free some space or choose another drive.",
        "Mapē {folder} nepietiek vietas failam {name}. Atbrīvojiet vietu vai izvēlieties citu disku.",
        "В папке {folder} недостаточно места для {name}. Освободите место или выберите другой диск.",
    ),
    "save.bad_name": (
        "“{name}” cannot be used as a file name. Use letters, digits, spaces, - or _.",
        "“{name}” nevar izmantot kā faila nosaukumu. Izmantojiet burtus, ciparus, atstarpes, - vai _.",
        "«{name}» нельзя использовать как имя файла. Используйте буквы, цифры, пробелы, - или _.",
    ),
    "save.failed_reason": (
        "{name} could not be saved: {reason}. Choose another folder or name and try again.",
        "{name} neizdevās saglabāt: {reason}. Izvēlieties citu mapi vai nosaukumu un mēģiniet vēlreiz.",
        "Не удалось сохранить {name}: {reason}. Выберите другую папку или имя и попробуйте ещё раз.",
    ),
    # Result provenance and interpretation depth (Stage 34.5, issue #32).
    "prov.version": ("version {sha}…", "versija {sha}…", "версия {sha}…"),
    "prov.complete": ("Complete cases", "Pilnie gadījumi", "Полные случаи"),
    "prov.complete_value": (
        "{complete} of {total} rows used ({missing} excluded for missing values)",
        "izmantotas {complete} no {total} rindām ({missing} izslēgtas trūkstošu vērtību dēļ)",
        "использовано {complete} из {total} строк ({missing} исключено из-за пропусков)",
    ),
    "prov.coding": ("Variables as coded", "Mainīgo kodējums", "Кодирование переменных"),
    "prov.bulk": ("level accepted from the suggestions", "līmenis pieņemts no ieteikumiem",
                  "уровень принят по подсказке"),
    "prov.method": ("Method and options", "Metode un iestatījumi", "Метод и параметры"),
    "prov.restored": ("restored from the project", "atjaunots no projekta", "восстановлено из проекта"),
    "prov.export_settings": (
        "Word export settings: {reviewed} of {total} checks marked as reviewed · figure {figure} · study title: {title} · researcher notes: {notes}",
        "Word eksporta iestatījumi: pārskatītas {reviewed} no {total} pārbaudēm · attēls {figure} · pētījuma nosaukums: {title} · pētnieka piezīmes: {notes}",
        "Параметры экспорта в Word: проверено {reviewed} из {total} · рисунок {figure} · название исследования: {title} · заметки исследователя: {notes}",
    ),
    "depth.student": ("Student", "Students", "Студент"),
    "depth.professor": ("Professor", "Profesors", "Преподаватель"),
    "depth.plain": ("In plain words", "Vienkāršiem vārdiem", "Простыми словами"),
    "depth.main_result": ("Main result", "Galvenais rezultāts", "Главный результат"),
    "depth.not_shown": ("What this does not show", "Ko tas neparāda", "Чего это не показывает"),
    "depth.method_notes": ("Method notes and references", "Metodes piezīmes un atsauces",
                           "Заметки о методе и ссылки"),
    "depth.unverified": (
        "Not yet verified by you ({count}): the numbers are calculated, but these decisions are still yours to check.",
        "Vēl nav jūsu pārbaudīts ({count}): skaitļi ir aprēķināti, bet šie lēmumi jums vēl jāpārbauda.",
        "Ещё не проверено вами ({count}): числа рассчитаны, но эти решения вам ещё нужно проверить.",
    ),
    "depth.all_reviewed": (
        "You marked every listed check as reviewed. That records your review; it does not prove the assumptions hold.",
        "Jūs atzīmējāt visas pārbaudes kā pārskatītas. Tas fiksē jūsu pārskatu, bet nepierāda, ka pieņēmumi ir spēkā.",
        "Вы отметили все проверки как просмотренные. Это фиксирует ваш просмотр, но не доказывает, что допущения выполнены.",
    ),
    "results.unreviewed": ("{count} check(s) not confirmed", "Neapstiprinātas pārbaudes: {count}",
                           "Неподтверждённых проверок: {count}"),
    "results.posthoc": ("Run post-hoc comparisons", "Palaist post-hoc salīdzinājumus",
                        "Выполнить попарные сравнения"),
    "results.no_table": ("This method reports its estimates in the text below.",
                         "Šī metode novērtējumus sniedz tekstā zemāk.",
                         "Этот метод приводит оценки в тексте ниже."),
    "results.sig_note": (
        "Exact p values and intervals are shown; no 'significant' column is added.",
        "Rādītas precīzas p vērtības un intervāli; kolonna “nozīmīgs” netiek pievienota.",
        "Показаны точные p и интервалы; столбец «значимо» не добавляется.",
    ),
    "results.dataset": ("Dataset", "Datu kopa", "Данные"),
    "results.variables": ("Variables", "Mainīgie", "Переменные"),
    "results.options": ("Options", "Iestatījumi", "Параметры"),
    "results.time": ("Calculated", "Aprēķināts", "Рассчитано"),
    "results.engine": ("Engine", "Dzinējs", "Движок"),
    "results.confirmed": ("Your confirmations", "Jūsu apstiprinājumi", "Ваши подтверждения"),
    "est.n": ("N used", "Izmantotais N", "Использовано N"),
    "est.ci": ("95% CI", "95% TI", "95% ДИ"),
    "est.p": ("p", "p", "p"),
    # ---------------------------------------------------------- reports
    "reports.title": ("Reports", "Atskaites", "Отчёты"),
    "reports.subtitle": (
        "Collect results in reading order and export them together.",
        "Apkopojiet rezultātus lasīšanas secībā un eksportējiet tos kopā.",
        "Соберите результаты в нужном порядке и экспортируйте вместе.",
    ),
    "reports.empty.title": ("The report is empty", "Atskaite ir tukša", "Отчёт пуст"),
    "reports.empty.body": ("Use “Add to report” on any result.",
                           "Izmantojiet “Pievienot atskaitei” pie jebkura rezultāta.",
                           "Нажмите «Добавить в отчёт» у любого результата."),
    "reports.export_txt": ("Export combined TXT…", "Eksportēt apvienoto TXT…",
                           "Экспортировать общий TXT…"),
    "plan.title": ("Research plan", "Pētījuma plāns", "План исследования"),
    "plan.body": ("Write the plan before you look at results. Every saved version is kept; a hypothesis added after results were calculated is shown as such.",
                  "Uzrakstiet plānu, pirms skatāties rezultātus. Katra saglabātā versija tiek glabāta; hipotēze, kas pievienota pēc rezultātu aprēķina, tiek tā arī parādīta.",
                  "Составьте план до просмотра результатов. Каждая сохранённая версия хранится; гипотеза, добавленная после расчёта результатов, так и отмечается."),
    "plan.objectives": ("Objectives and research questions", "Mērķi un pētījuma jautājumi", "Цели и вопросы исследования"),
    "plan.design": ("Study design", "Pētījuma plānojums", "Дизайн исследования"),
    "plan.population": ("Population and sample", "Populācija un izlase", "Генеральная совокупность и выборка"),
    "plan.ethics": ("Ethics and consent notes", "Ētikas un piekrišanas piezīmes", "Заметки об этике и согласии"),
    "plan.preregistration": ("Preregistration reference (optional)", "Priekšreģistrācijas atsauce (pēc izvēles)", "Ссылка на предрегистрацию (необязательно)"),
    "plan.hypotheses": ("Hypotheses", "Hipotēzes", "Гипотезы"),
    "plan.no_hypotheses": ("No hypothesis yet.", "Vēl nav hipotēžu.", "Гипотез пока нет."),
    "plan.add": ("Add hypothesis", "Pievienot hipotēzi", "Добавить гипотезу"),
    "plan.remove": ("Remove hypothesis", "Noņemt hipotēzi", "Удалить гипотезу"),
    "plan.save": ("Save plan version", "Saglabāt plāna versiju", "Сохранить версию плана"),
    "plan.saved": ("Saved as version {version}. Earlier versions are kept.", "Saglabāts kā {version}. versija. Iepriekšējās versijas tiek glabātas.", "Сохранено как версия {version}. Прежние версии сохраняются."),
    "plan.unchanged": ("No changes since the last version.", "Kopš pēdējās versijas nav izmaiņu.", "Изменений с последней версии нет."),
    "plan.invalid": ("The plan was not saved: {reason}", "Plāns netika saglabāts: {reason}", "План не сохранён: {reason}"),
    # SAI Phase 1 (audit N10): "{versions}" is count_text(…, "versions"): "1 version", not "1 versions".
    "plan.history": ("Plan history ({versions})", "Plāna vēsture ({versions})", "История плана ({versions})"),
    "plan.version_line": ("Version {version} · {when} · {count} hypotheses · {runs} results existed", "{version}. versija · {when} · hipotēzes: {count} · rezultāti jau bija: {runs}", "Версия {version} · {when} · гипотез: {count} · результатов уже было: {runs}"),
    "plan.standing.confirmatory": ("Planned before any result", "Plānota pirms jebkura rezultāta", "Запланирована до любых результатов"),
    "plan.standing.added_after_results": ("Added after {runs} results were calculated: exploratory unless justified", "Pievienota pēc {runs} rezultātu aprēķina: izpētes, ja nav pamatots citādi", "Добавлена после расчёта результатов ({runs}): поисковая, если не обосновано иное"),
    "plan.standing.exploratory": ("Exploratory", "Izpētes", "Поисковая"),
    "plan.standing.new": ("Not saved yet", "Vēl nav saglabāta", "Ещё не сохранена"),
    "plan.h.text": ("Hypothesis (H1)", "Hipotēze (H1)", "Гипотеза (H1)"),
    "plan.h.h0": ("Null hypothesis (H0)", "Nulles hipotēze (H0)", "Нулевая гипотеза (H0)"),
    "plan.h.outcome": ("Outcome", "Iznākuma mainīgais", "Зависимая переменная"),
    "plan.h.predictors": ("Predictors or groups", "Prediktori vai grupas", "Предикторы или группы"),
    "plan.h.covariates": ("Covariates", "Kovariātes", "Ковариаты"),
    "plan.h.method": ("Intended method", "Paredzētā metode", "Планируемый метод"),
    "plan.h.family": ("Multiplicity family", "Daudzkārtējo salīdzinājumu grupa", "Семейство множественных сравнений"),
    "plan.h.exclusions": ("Sample and exclusion policy", "Izlases un izslēgšanas noteikumi", "Правила выборки и исключений"),
    "plan.h.alpha": ("Significance level", "Nozīmības līmenis", "Уровень значимости"),
    "plan.h.direction": ("Direction", "Virziens", "Направленность"),
    "plan.h.priority": ("Priority", "Prioritāte", "Приоритет"),
    "plan.h.untitled": ("New hypothesis", "Jauna hipotēze", "Новая гипотеза"),
    "plan.direction.two-sided": ("Two-sided", "Divpusēja", "Двусторонняя"),
    "plan.direction.greater": ("Greater (one-sided)", "Lielāks (vienpusēja)", "Больше (односторонняя)"),
    "plan.direction.less": ("Less (one-sided)", "Mazāks (vienpusēja)", "Меньше (односторонняя)"),
    "plan.priority.primary": ("Primary", "Primārā", "Основная"),
    "plan.priority.secondary": ("Secondary", "Sekundārā", "Дополнительная"),
    "plan.priority.exploratory": ("Exploratory", "Izpētes", "Поисковая"),
    "reports.export_docx": ("Export Word report…", "Eksportēt Word atskaiti…",
                            "Экспортировать отчёт Word…"),
    "reports.export_docx_note": (
        "The Word report holds every result above in this order: the engine's text, editable Word tables numbered Table 1…n, figures numbered Figure 1…n, page numbers and an appendix with where each result comes from. Each export is a new file, so your edits in an earlier file are never replaced.",
        "Word atskaitē ir visi iepriekš minētie rezultāti šādā secībā: dzinēja teksts, rediģējamas Word tabulas (1. tabula, 2. tabula …), attēli (1. attēls, 2. attēls …), lappušu numuri un pielikums ar katra rezultāta izcelsmi. Katrs eksports ir jauns fails, tāpēc jūsu labojumi iepriekšējā failā netiek aizstāti.",
        "Отчёт Word содержит все результаты выше в этом порядке: текст движка, редактируемые таблицы Word (Таблица 1…n), рисунки (Рисунок 1…n), номера страниц и приложение о происхождении каждого результата. Каждый экспорт — новый файл, поэтому ваши правки в прежнем файле никогда не заменяются.",
    ),
    "reports.stale_block": (
        "Results in this report that need review: {count}. Recalculate or remove them, or include them labelled as needing review.",
        "Pārskatāmie rezultāti šajā atskaitē: {count}. Pārrēķiniet vai izņemiet tos, vai iekļaujiet ar atzīmi par pārskatīšanu.",
        "Результаты в отчёте, требующие проверки: {count}. Пересчитайте или уберите их либо включите с пометкой о проверке.",
    ),
    "reports.include_stale": ("Include them, labelled as needing review",
                              "Iekļaut tos ar atzīmi par pārskatīšanu",
                              "Включить их с пометкой о проверке"),
    "reports.open_result": ("Show this result", "Rādīt šo rezultātu", "Показать этот результат"),
    "reports.preview": ("Preview the exported text", "Eksportējamā teksta priekšskatījums",
                        "Предпросмотр экспортируемого текста"),
    "reports.preview_hint": ("Exactly what “Export combined TXT” will save, in this order.",
                             "Tieši tas, ko saglabās “Eksportēt apvienoto TXT”, šajā secībā.",
                             "Именно то, что сохранит «Экспортировать общий TXT», в этом порядке."),
    "reports.move_up": ("Move up", "Pārvietot augšup", "Выше"),
    "reports.move_down": ("Move down", "Pārvietot lejup", "Ниже"),
    "reports.remove": ("Remove from report", "Noņemt no atskaites", "Убрать из отчёта"),
    "reports.study_title": ("Study title (optional)", "Pētījuma nosaukums (pēc izvēles)",
                            "Название исследования (необязательно)"),
    # --------------------------------------------------- questionnaires
    "q.title": ("Questionnaires", "Anketas", "Анкеты"),
    "q.subtitle": (
        "Build a draft, preview it as a respondent, then publish locally to collect answers.",
        "Izveidojiet melnrakstu, apskatiet to kā respondents un publicējiet lokāli atbilžu vākšanai.",
        "Создайте черновик, посмотрите его глазами респондента и опубликуйте локально для сбора ответов.",
    ),
    "q.questions": ("Questions", "Jautājumi", "Вопросы"),
    "q.editor": ("Question editor", "Jautājuma redaktors", "Редактор вопроса"),
    "q.preview": ("Respondent preview", "Respondenta skats", "Глазами респондента"),
    "q.preview_desktop": ("Desktop width", "Datora platums", "Ширина компьютера"),
    "q.preview_phone": ("Phone width", "Tālruņa platums", "Ширина телефона"),
    "q.add": ("Add question", "Pievienot jautājumu", "Добавить вопрос"),
    "q.template": ("Start from a template", "Sākt no veidnes", "Начать с шаблона"),
    # SAI Phase 1 (audit N10): the button under the template list (it said "Continue").
    "q.template.use": ("Use this template", "Izmantot šo veidni", "Использовать этот шаблон"),
    "q.import": ("Import PDF / Word…", "Importēt PDF / Word…", "Импорт PDF / Word…"),
    "q.empty": ("No questions yet. Add one or start from a template.",
                "Jautājumu vēl nav. Pievienojiet vai sāciet no veidnes.",
                "Вопросов пока нет. Добавьте вопрос или начните с шаблона."),
    "q.survey_title": ("Questionnaire title", "Anketas nosaukums", "Название анкеты"),
    "q.instructions": ("Participant information", "Informācija dalībniekiem", "Информация для участников"),
    "q.prompt": ("Question text", "Jautājuma teksts", "Текст вопроса"),
    "q.key": ("Variable name", "Mainīgā nosaukums", "Имя переменной"),
    "q.kind": ("Answer type", "Atbildes veids", "Тип ответа"),
    "q.options": ("Choices, one per line", "Izvēles, katra savā rindā", "Варианты, по одному в строке"),
    "q.required": ("Required answer", "Obligāta atbilde", "Обязательный ответ"),
    "q.section": ("Section", "Sadaļa", "Раздел"),
    "q.condition": ("Show only when…", "Rādīt tikai, ja…", "Показывать только если…"),
    "q.condition_always": ("Always show", "Rādīt vienmēr", "Показывать всегда"),
    "q.condition_value": ("Answer value", "Atbildes vērtība", "Значение ответа"),
    "q.apply": ("Apply changes", "Lietot izmaiņas", "Применить"),
    "q.duplicate": ("Duplicate", "Dublēt", "Дублировать"),
    "q.delete": ("Delete question", "Dzēst jautājumu", "Удалить вопрос"),
    "q.drag_hint": ("Drag questions to reorder them.", "Velciet jautājumus, lai mainītu secību.",
                    "Перетаскивайте вопросы, чтобы изменить порядок."),
    "q.scales_library": ("Reusable answer scales", "Atkārtoti lietojamas skalas",
                         "Готовые шкалы ответов"),
    "q.publish": ("Publish locally…", "Publicēt lokāli…", "Опубликовать локально…"),
    "q.publish_confirm": (
        "Publishing creates a fixed local questionnaire. Later edits make a new draft; published wording and collected answers never change.",
        "Publicēšana izveido nemainīgu lokālu anketu. Vēlākas izmaiņas veido jaunu melnrakstu; publicētais teksts un savāktās atbildes nemainās.",
        "Публикация создаёт неизменяемую локальную анкету. Последующие правки создают новый черновик; опубликованный текст и собранные ответы не меняются.",
    ),
    "q.publish_ok": ("Published “{title}” on this computer.", "Publicēta “{title}” šajā datorā.",
                     "Анкета «{title}» опубликована на этом компьютере."),
    "q.invalid": ("Fix this before publishing: {error}", "Pirms publicēšanas izlabojiet: {error}",
                  "Исправьте перед публикацией: {error}"),
    "q.saved_list": ("Published on this computer", "Publicētas šajā datorā", "Опубликованы на этом компьютере"),
    "q.collect": ("Collect a response", "Ievadīt atbildi", "Внести ответ"),
    "q.analyze_responses": ("Analyze responses", "Analizēt atbildes", "Анализировать ответы"),
    "q.export_responses": ("Export CSV + codebook…", "Eksportēt CSV + kodu grāmatu…",
                           "Экспорт CSV + кодовая книга…"),
    "q.exported": ("Saved: {path} (with the codebook {codebook}).",
                   "Saglabāts: {path} (kopā ar kodu grāmatu {codebook}).",
                   "Сохранено: {path} (вместе с кодовой книгой {codebook})."),
    "q.draft_badge": ("Draft", "Melnraksts", "Черновик"),
    "q.replace_title": ("Replace the unsaved draft?", "Aizstāt nesaglabāto melnrakstu?",
                        "Заменить несохранённый черновик?"),
    "q.replace_body": (
        "The builder holds the unsaved draft “{current}” ({current_count} questions). It will be replaced by “{incoming}” ({count} questions); the two are never merged. To keep the current draft, cancel and publish it first.",
        "Konstruktorā ir nesaglabāts melnraksts “{current}” (jautājumi: {current_count}). To aizstās “{incoming}” (jautājumi: {count}); abi netiek apvienoti. Lai paturētu pašreizējo melnrakstu, atceliet un vispirms publicējiet to.",
        "В конструкторе есть несохранённый черновик «{current}» (вопросов: {current_count}). Он будет заменён на «{incoming}» (вопросов: {count}); они не объединяются. Чтобы сохранить текущий черновик, отмените и сначала опубликуйте его.",
    ),
    "q.leave_title": ("This questionnaire is not saved", "Anketa nav saglabāta",
                      "Анкета не сохранена"),
    "q.leave_body": (
        "“{title}” could not be saved on this computer ({error}). Leaving it now loses what was "
        "changed since it was last saved.",
        "Anketu “{title}” šajā datorā neizdevās saglabāt ({error}). Ja to tagad aizvērsiet, "
        "izmaiņas kopš pēdējās saglabāšanas zudīs.",
        "Анкету «{title}» не удалось сохранить на этом компьютере ({error}). Если закрыть её "
        "сейчас, изменения после последнего сохранения пропадут."),
    "q.leave_confirm": ("Leave without saving", "Aizvērt nesaglabājot", "Закрыть без сохранения"),
    "q.replace_confirm": ("Replace the draft", "Aizstāt melnrakstu", "Заменить черновик"),
    "q.untitled": ("Untitled questionnaire", "Anketa bez nosaukuma", "Анкета без названия"),
    "q.collected": ("{count} collected response(s)", "apkopotās atbildes: {count}",
                    "собрано ответов: {count}"),
    "q.published_badge": ("Published", "Publicēta", "Опубликована"),
    "q.no_responses_yet": ("No responses yet: collect some first.",
                           "Atbilžu vēl nav: vispirms tās apkopojiet.",
                           "Ответов пока нет: сначала соберите их."),
    "q.in_project": ("In this project", "Šajā projektā", "В этом проекте"),
    "q.other_surveys": ("Other questionnaires on this computer", "Citas anketas šajā datorā",
                        "Другие анкеты на этом компьютере"),
    "responses.name": ("Responses: {title}", "Atbildes: {title}", "Ответы: {title}"),
    "responses.title": ("Analyze the responses to “{title}”?", "Analizēt atbildes uz “{title}”?",
                        "Анализировать ответы на «{title}»?"),
    "responses.body_project": (
        "A separate dataset, “{name}”, is made from {count} response(s) and used for analysis. The dataset in use now, “{current}”, stays in this project; you can return to it from the project page at any time.",
        "No {count} atbildēm tiek izveidota atsevišķa datu kopa “{name}”, un analīze izmantos to. Pašreizējā datu kopa “{current}” paliek šajā projektā; pie tās var atgriezties projekta lapā jebkurā brīdī.",
        "Из ответов ({count}) создаётся отдельный набор данных «{name}», и анализ будет использовать его. Текущий набор «{current}» остаётся в проекте; вернуться к нему можно в любой момент на странице проекта.",
    ),
    "responses.body_alone": (
        "A separate dataset, “{name}”, is made from {count} response(s) and used for analysis. The dataset in use now, “{current}”, is closed: it is not part of a project. Results you already have stay in Results. To keep both datasets side by side, create a project first.",
        "No {count} atbildēm tiek izveidota atsevišķa datu kopa “{name}”, un analīze izmantos to. Pašreizējā datu kopa “{current}” tiks aizvērta, jo tā nav projektā. Esošie rezultāti paliek sadaļā “Rezultāti”. Lai paturētu abas datu kopas, vispirms izveidojiet projektu.",
        "Из ответов ({count}) создаётся отдельный набор данных «{name}», и анализ будет использовать его. Текущий набор «{current}» будет закрыт, так как он не входит в проект. Уже полученные результаты останутся в разделе «Результаты». Чтобы сохранить оба набора, сначала создайте проект.",
    ),
    "responses.use": ("Use the responses", "Izmantot atbildes", "Использовать ответы"),
    "responses.loaded": ("Using {name} ({count} responses).", "Izmanto: {name} (atbildes: {count}).",
                         "Используется {name} (ответов: {count})."),
    "q.your_answer": ("Your answer", "Jūsu atbilde", "Ваш ответ"),
    # ----------------------------------------------------------- import
    "imp.title": ("Scientific import", "Zinātniskais imports", "Научный импорт"),
    "imp.subtitle": (
        "Compare what was read from a document with its source. Nothing is published until you confirm.",
        "Salīdziniet no dokumenta nolasīto ar avotu. Nekas netiek publicēts bez jūsu apstiprinājuma.",
        "Сравните прочитанное с источником. Ничего не публикуется без вашего подтверждения.",
    ),
    "imp.source_larger": ("Larger source beside the items", "Lielāks avots blakus jautājumiem",
                          "Источник крупнее, рядом с пунктами"),
    "imp.source_smaller": ("Smaller source, more room for the items",
                           "Mazāks avots, vairāk vietas jautājumiem",
                           "Источник мельче, больше места для пунктов"),
    "imp.ocr_tools": ("OCR for this document", "OCR šim dokumentam", "OCR для этого документа"),
    "imp.answers": ("Answers: {answers}", "Atbildes: {answers}", "Ответы: {answers}"),
    "imp.choose": ("Choose PDF / Word…", "Izvēlēties PDF / Word…", "Выбрать PDF / Word…"),
    "imp.empty.title": ("Import a questionnaire document", "Importēt anketas dokumentu",
                        "Импортируйте документ анкеты"),
    "imp.empty.body": (
        "PDF and Word files are read on this computer. Scanned pages use the bundled offline OCR.",
        "PDF un Word faili tiek nolasīti šajā datorā. Skenētām lapām tiek izmantota iebūvētā bezsaistes OCR.",
        "Файлы PDF и Word читаются на этом компьютере. Для сканов используется встроенное офлайн-распознавание (OCR).",
    ),
    "imp.source": ("Source", "Avots", "Источник"),
    "imp.page": ("Page {page} of {count}", "Lapa {page} no {count}", "Страница {page} из {count}"),
    "imp.prev_page": ("Previous page", "Iepriekšējā lapa", "Предыдущая страница"),
    "imp.next_page": ("Next page", "Nākamā lapa", "Следующая страница"),
    "imp.enlarge": ("Enlarge page (zoom up to 200 %)", "Palielināt lapu (līdz 200 %)",
                    "Увеличить страницу (до 200 %)"),
    "imp.zoom_fit": ("Fit", "Ietilpināt", "По размеру"),
    "imp.instrument": ("Instrument / version", "Instruments / versija", "Методика / версия"),
    "imp.items": ("Extracted items", "Atpazītie jautājumi", "Распознанные вопросы"),
    "imp.scales": ("Shared response scales", "Kopīgās atbilžu skalas", "Общие шкалы ответов"),
    "imp.scale_labels": ("Labels as printed", "Iespiestās etiķetes", "Подписи как в источнике"),
    "imp.scale_codes": ("Printed code", "Iespiestais kods", "Код в источнике"),
    "imp.scale_items": ("{count} linked items", "Saistītie jautājumi: {count}", "Связанных вопросов: {count}"),
    "imp.confirm_structure": ("Confirm structure and labels", "Apstiprināt struktūru un etiķetes",
                              "Подтвердить структуру и подписи"),
    "imp.confirm_codes": ("Confirm numeric codes as printed", "Apstiprināt iespiestos kodus",
                          "Подтвердить коды как напечатаны"),
    "imp.confirm_reverse": ("Confirm reverse-keyed items (checked in the manual)",
                            "Apstiprināt apgrieztos jautājumus (pārbaudīts rokasgrāmatā)",
                            "Подтвердить обратные пункты (сверено с руководством)"),
    "imp.not_shared": ("Not a shared scale — keep as text", "Nav kopīga skala — atstāt kā tekstu",
                       "Не общая шкала — оставить текстом"),
    "imp.apply_scale": ("Apply scale review", "Lietot skalas pārskatu", "Применить проверку шкалы"),
    "imp.checklist": ("Before creating the draft", "Pirms melnraksta izveides", "Перед созданием черновика"),
    "imp.check_version": ("I verified the instrument version and wording against the source",
                          "Es pārbaudīju instrumenta versiju un formulējumus pēc avota",
                          "Я сверил(а) версию методики и формулировки с источником"),
    "imp.check_rights": ("I may use this instrument in this study",
                         "Es drīkstu izmantot šo instrumentu šajā pētījumā",
                         "Я имею право использовать эту методику в исследовании"),
    # Review wizard (Stage 34.5, issue #31).
    "imp.step.source": ("Source and version", "Avots un versija", "Источник и версия"),
    "imp.step.scale": ("Shared response scale", "Kopīgā atbilžu skala", "Общая шкала ответов"),
    "imp.step.items": ("Items", "Jautājumi", "Пункты"),
    "imp.step.confirm": ("Confirm and create", "Apstiprināt un izveidot", "Подтвердить и создать"),
    "imp.status.scales": ("{done} of {total} confirmed", "apstiprinātas {done} no {total}",
                          "подтверждено {done} из {total}"),
    "imp.status.no_scales": ("none found", "nav atrasta", "не найдена"),
    "imp.status.attention": ("{count} need attention", "jāpārbauda: {count}",
                             "требуют внимания: {count}"),
    "imp.status.confirmations": ("{done} of {total} confirmed", "apstiprināti {done} no {total}",
                                 "подтверждено {done} из {total}"),
    "imp.counts": ("{total} items · {attention} need attention · {checked} compared with the source",
                   "{total} jautājumi · jāpārbauda: {attention} · salīdzināti ar avotu: {checked}",
                   "пунктов: {total} · требуют внимания: {attention} · сверено с источником: {checked}"),
    "imp.next": ("Next", "Tālāk", "Далее"),
    "imp.back": ("Back", "Atpakaļ", "Назад"),
    "imp.filter.all": ("All ({count})", "Visi ({count})", "Все ({count})"),
    "imp.filter.attention": ("Needs attention ({count})", "Jāpārbauda ({count})",
                             "Требуют внимания ({count})"),
    "imp.next_flag": ("Next item that needs attention", "Nākamais pārbaudāmais jautājums",
                      "Следующий пункт, требующий внимания"),
    "imp.cancel_ocr": ("Cancel", "Atcelt", "Отменить"),
    "imp.cancelling": ("Stopping OCR; the text already read is kept…",
                       "OCR tiek apturēta; jau nolasītais teksts tiek saglabāts…",
                       "OCR останавливается; уже прочитанный текст сохраняется…"),
    "imp.ocr_progress": ("Reading page {page} with local OCR ({done} of {total})…",
                         "Lappuse {page} tiek lasīta ar lokālo OCR ({done} no {total})…",
                         "Страница {page} распознаётся локальным OCR ({done} из {total})…"),
    "imp.none_found": ("No questionnaire items were found in {name}. The reasons are listed below.",
                       "Dokumentā {name} netika atrasti anketas jautājumi. Iemesli ir norādīti zemāk.",
                       "В {name} не найдено пунктов анкеты. Причины указаны ниже."),
    "imp.no_count": (
        "The document does not say how many items the form has. Compare the count with the source before confirming.",
        "Dokumentā nav norādīts, cik jautājumu ir formā. Pirms apstiprināšanas salīdziniet skaitu ar avotu.",
        "В документе не указано число пунктов. Сверьте их количество с источником перед подтверждением.",
    ),
    "imp.pages_with_items": ("Items were found on {pages}.", "Jautājumi atrasti: {pages}.",
                             "Пункты найдены: {pages}."),
    "imp.excluded": ("Lines kept out as references ({count})", "Rindas, kas izslēgtas kā atsauces ({count})",
                     "Строки, исключённые как источники ({count})"),
    "imp.no_scales": (
        "No shared response scale was found. Each item keeps the answers printed with it.",
        "Kopīga atbilžu skala netika atrasta. Katram jautājumam paliek tam pievienotās atbildes.",
        "Общая шкала ответов не найдена. У каждого пункта остаются напечатанные при нём варианты.",
    ),
    "imp.ocr_done": ("Local OCR finished for {pages}.", "Lokālā OCR pabeigta: {pages}.",
                     "Локальное распознавание завершено: {pages}."),
    "impnote.ocr_read": (
        "{pages}: the questions printed as an image were read with local OCR. Compare every item with the source page.",
        "{pages}: kā attēls drukātie jautājumi nolasīti ar lokālo OCR. Salīdziniet katru jautājumu ar avota lappusi.",
        "{pages}: вопросы, напечатанные как изображение, распознаны локальным OCR. Сверьте каждый пункт со страницей источника.",
    ),
    "impnote.ocr_unavailable": (
        "{pages}: the questions printed as an image could not be read, because local OCR is not available here.",
        "{pages}: kā attēls drukātos jautājumus nevarēja nolasīt, jo lokālā OCR šeit nav pieejama.",
        "{pages}: вопросы, напечатанные как изображение, не прочитаны, так как локальный OCR здесь недоступен.",
    ),
    "impnote.ocr_cancelled": (
        "{pages}: OCR was cancelled, so the questions printed as an image were not read. Use “Run offline OCR on this page” to try again.",
        "{pages}: OCR tika atcelta, tāpēc kā attēls drukātie jautājumi netika nolasīti. Lai mēģinātu vēlreiz, palaidiet OCR šai lappusei.",
        "{pages}: распознавание отменено, поэтому вопросы, напечатанные как изображение, не прочитаны. Чтобы повторить, запустите OCR для этой страницы.",
    ),
    "impnote.ocr_failed": ("{pages}: local OCR failed ({detail}).", "{pages}: lokālā OCR neizdevās ({detail}).",
                           "{pages}: локальный OCR не сработал ({detail})."),
    "impnote.ocr_nothing": ("{pages}: local OCR found no numbered questions.",
                            "{pages}: lokālā OCR neatrada numurētus jautājumus.",
                            "{pages}: локальный OCR не нашёл пронумерованных пунктов."),
    "impnote.ocr_limit": (
        "{pages}: beyond the automatic OCR limit of {limit} pages; read them with OCR one by one.",
        "{pages}: ārpus automātiskās OCR robežas ({limit} lappuses); nolasiet tās ar OCR pa vienai.",
        "{pages}: за пределами автоматического OCR ({limit} стр.); распознайте их по одной.",
    ),
    "impnote.references": (
        "{count} numbered line(s) on {pages} look like references (a bibliography), not questions; they were not imported.",
        "{count} numurēta(s) rinda(s) ({pages}) izskatās pēc atsaucēm (literatūras saraksta), nevis jautājumiem; tās netika importētas.",
        "Пронумерованных строк, похожих на список литературы, а не на вопросы ({pages}): {count}; они не импортированы.",
    ),
    "impnote.count_match": ("Found {found} of {expected} expected items.",
                            "Atrasti {found} no {expected} gaidītajiem jautājumiem.",
                            "Найдено {found} из {expected} ожидаемых пунктов."),
    "impnote.count_mismatch": (
        "Found {found} items, but the document says {expected}. Compare with the source before confirming.",
        "Atrasti {found} jautājumi, bet dokumentā norādīti {expected}. Pirms apstiprināšanas salīdziniet ar avotu.",
        "Найдено пунктов: {found}, а в документе указано {expected}. Сверьте с источником перед подтверждением.",
    ),
    "impnote.unreadable": ("{reason}", "{reason}", "{reason}"),
    "impblock.no_instrument": (
        "No questionnaire items were found in this document.",
        "Šajā dokumentā netika atrasti anketas jautājumi.",
        "В этом документе не найдено пунктов анкеты.",
    ),
    "impblock.scale": (
        "Confirm the shared response scale (step 2): labels, numeric codes and reverse-keyed items.",
        "Apstipriniet kopīgo atbilžu skalu (2. solis): etiķetes, skaitliskos kodus un apgriezti vērtējamos jautājumus.",
        "Подтвердите общую шкалу ответов (шаг 2): подписи, числовые коды и обратные пункты.",
    ),
    "impblock.unreviewed": (
        "{count} item(s) still need comparing with the source (items {items}; step 3).",
        "{count} jautājums(-i) vēl jāsalīdzina ar avotu (jautājumi {items}; 3. solis).",
        "Ещё нужно сверить с источником пунктов: {count} (пункты {items}; шаг 3).",
    ),
    "impblock.rights": ("Confirm that you may use this instrument (step 4).",
                        "Apstipriniet, ka drīkstat izmantot šo instrumentu (4. solis).",
                        "Подтвердите право использовать эту методику (шаг 4)."),
    "impblock.version": ("Confirm the instrument version and wording (step 4).",
                         "Apstipriniet instrumenta versiju un formulējumus (4. solis).",
                         "Подтвердите версию методики и формулировки (шаг 4)."),
    "impblock.items": ("Confirm that item count and order match the source (step 4).",
                       "Apstipriniet, ka jautājumu skaits un secība atbilst avotam (4. solis).",
                       "Подтвердите, что число и порядок пунктов совпадают с источником (шаг 4)."),
    "imp.check_scales": ("Every shared scale is confirmed or marked as not shared",
                         "Katra kopīgā skala ir apstiprināta vai atzīmēta kā nekopīga",
                         "Каждая общая шкала подтверждена или отмечена как не общая"),
    "imp.check_items": ("Item count and order match the source", "Jautājumu skaits un secība atbilst avotam",
                        "Число и порядок вопросов совпадают с источником"),
    "imp.create_draft": ("Create editable draft", "Izveidot rediģējamu melnrakstu",
                         "Создать редактируемый черновик"),
    "imp.draft_created": ("{count} questions moved to the questionnaire draft.",
                          "Uz anketas melnrakstu pārvietoti jautājumi: {count}.",
                          "В черновик анкеты перенесено вопросов: {count}."),
    "imp.blocked": ("Draft blocked: {reason}", "Melnraksts bloķēts: {reason}",
                    "Черновик заблокирован: {reason}"),
    "imp.flags": ("Needs attention", "Jāpievērš uzmanība", "Требует внимания"),
    "imp.reviewed": ("Checked", "Pārbaudīts", "Проверено"),
    "imp.item_reviewed": ("I compared this item with the source page",
                          "Es salīdzināju šo jautājumu ar avota lapu",
                          "Я сверил(а) этот вопрос со страницей источника"),
    "imp.ocr_page": ("Run offline OCR on this page", "Palaist bezsaistes OCR šai lapai",
                     "Распознать эту страницу (офлайн OCR)"),
    "imp.reading": ("Reading the document on this computer…", "Dokuments tiek lasīts šajā datorā…",
                    "Документ читается на этом компьютере…"),
    "imp.read_ok": ("Read {instruments} instrument(s) and {items} candidate items from {name}.",
                    "No {name} nolasīti instrumenti: {instruments}, jautājumi: {items}.",
                    "Из {name} прочитано методик: {instruments}, вопросов-кандидатов: {items}."),
    "imp.unsupported": (
        "{name} is not a PDF or Word document. Save it as PDF or Word (.docx) and import it again. Nothing was imported.",
        "{name} nav PDF vai Word dokuments. Saglabājiet to kā PDF vai Word (.docx) un importējiet vēlreiz. Nekas netika importēts.",
        "{name} — не документ PDF или Word. Сохраните его как PDF или Word (.docx) и импортируйте снова. Ничего не импортировано.",
    ),
    "imp.doc_unavailable": (
        "{name} is an older Word document (.doc), which cannot be read on this computer. In Word or LibreOffice, choose File → Save As → Word Document (.docx), then import the .docx file. Nothing was imported.",
        "{name} ir vecāka formāta Word dokuments (.doc), ko šajā datorā nevar nolasīt. Programmā Word vai LibreOffice izvēlieties Fails → Saglabāt kā → Word dokuments (.docx) un importējiet .docx failu. Nekas netika importēts.",
        "{name} — документ Word старого формата (.doc), его нельзя прочитать на этом компьютере. В Word или LibreOffice выберите «Файл → Сохранить как → Документ Word (.docx)» и импортируйте файл .docx. Ничего не импортировано.",
    ),
    "imp.choose_other": ("Choose another document…", "Izvēlēties citu dokumentu…",
                         "Выбрать другой документ…"),
    "imp.read_failed": ("{name} could not be read: {error}", "{name} nevarēja nolasīt: {error}",
                        "Не удалось прочитать {name}: {error}"),
    "imp.text_layer_short": ("PDF text", "PDF teksts", "Текст PDF"),
    "imp.text_layer": ("PDF text layer — OCR confidence does not apply",
                       "PDF teksta slānis — OCR ticamība nav attiecināma",
                       "Текстовый слой PDF — уверенность OCR не применяется"),
    "imp.source_excerpt": ("Source excerpt", "Avota fragments", "Фрагмент источника"),
    "imp.edit_wording": ("Correct wording", "Labot formulējumu", "Исправить формулировку"),
    "imp.advanced": ("Open the full classic review (regions, matrix editor, OCR batches)",
                     "Atvērt pilno klasisko pārskatu (reģioni, matricas redaktors, OCR)",
                     "Открыть полную классическую проверку (области, редактор матрицы, OCR)"),
    # Review wizard, Stage 36.5 UI: one processing status (spec §10 "Ошибки").
    "imp.state.loaded": ("Source loaded", "Avots ielādēts", "Источник загружен"),
    "imp.state.scan": ("Scanned pages detected", "Atrastas skenētas lappuses",
                       "Обнаружены отсканированные страницы"),
    "imp.state.recognizing": ("Recognizing the scanned pages", "Skenētās lappuses tiek atpazītas",
                              "Распознаются отсканированные страницы"),
    "imp.state.found": ("Candidates found", "Atrasti kandidāti", "Найдены кандидаты"),
    "imp.state.review": ("Needs review", "Jāpārbauda", "Требуется проверка"),
    "imp.state.ready": ("Ready to create the draft", "Gatavs melnraksta izveidei",
                        "Готово к созданию черновика"),
    "imp.state.error": ("Not imported", "Nav importēts", "Не импортировано"),
    "imp.state.none": ("No questionnaire items found", "Anketas jautājumi nav atrasti",
                       "Пункты анкеты не найдены"),
    "imp.reading_name": ("Reading {name} on this computer…", "{name} tiek lasīts šajā datorā…",
                         "{name} читается на этом компьютере…"),
    "imp.ocr_starting": (
        "Reading the scanned pages with local OCR (language: {ocr})…",
        "Skenētās lappuses tiek lasītas ar lokālo OCR (valoda: {ocr})…",
        "Отсканированные страницы читаются локальным OCR (язык: {ocr})…",
    ),
    "imp.scan.detail": (
        "{pages}: no text layer, the questions are printed as an image. They can be read on this computer with local OCR: choose the language the document is printed in, then read it.",
        "{pages}: nav teksta slāņa, jautājumi ir drukāti kā attēls. Tos var nolasīt šajā datorā ar lokālo OCR: izvēlieties valodu, kādā dokuments ir drukāts, un nolasiet to.",
        "{pages}: нет текстового слоя, вопросы напечатаны как изображение. Их можно прочитать на этом компьютере локальным OCR: выберите язык, на котором напечатан документ, и запустите распознавание.",
    ),
    "imp.scan.cancelled": (
        "{pages}: reading with local OCR was cancelled, so nothing was read from them. Read them again when you are ready.",
        "{pages}: lasīšana ar lokālo OCR tika atcelta, tāpēc no tām nekas netika nolasīts. Nolasiet tās vēlreiz, kad esat gatavs.",
        "{pages}: распознавание локальным OCR отменено, поэтому с них ничего не прочитано. Запустите его снова, когда будете готовы.",
    ),
    "imp.scan.unavailable": (
        "{pages}: no text layer, and local OCR is not available on this computer, so the questions cannot be read here. Check local OCR in Settings, or choose a PDF with a text layer.",
        "{pages}: nav teksta slāņa, un lokālā OCR šajā datorā nav pieejama, tāpēc jautājumus šeit nevar nolasīt. Pārbaudiet lokālo OCR iestatījumos vai izvēlieties PDF ar teksta slāni.",
        "{pages}: нет текстового слоя, а локальный OCR на этом компьютере недоступен, поэтому вопросы здесь не прочитать. Проверьте локальный OCR в настройках или выберите PDF с текстовым слоем.",
    ),
    "imp.scan.failed": (
        "{pages}: local OCR failed ({detail}). Try another language, or open the full classic review.",
        "{pages}: lokālā OCR neizdevās ({detail}). Mēģiniet citu valodu vai atveriet pilno klasisko pārskatu.",
        "{pages}: локальный OCR не сработал ({detail}). Попробуйте другой язык или откройте полную классическую проверку.",
    ),
    "imp.scan.nothing": (
        "{pages}: local OCR found no numbered questions. Check the language, or open the full classic review.",
        "{pages}: lokālā OCR neatrada numurētus jautājumus. Pārbaudiet valodu vai atveriet pilno klasisko pārskatu.",
        "{pages}: локальный OCR не нашёл пронумерованных вопросов. Проверьте язык или откройте полную классическую проверку.",
    ),
    "imp.scan.pending": (
        "The questions on {pages} have not been read yet: read them with local OCR (above).",
        "Jautājumi ({pages}) vēl nav nolasīti: nolasiet tos ar lokālo OCR (augstāk).",
        "Вопросы ({pages}) ещё не прочитаны: распознайте их локальным OCR (выше).",
    ),
    "imp.scan_status": (
        "{name}: scanned pages detected. Choose the document language and read them with local OCR.",
        "{name}: atrastas skenētas lappuses. Izvēlieties dokumenta valodu un nolasiet tās ar lokālo OCR.",
        "{name}: обнаружены отсканированные страницы. Выберите язык документа и распознайте их локальным OCR.",
    ),
    "imp.ocr_language": ("Document language (OCR)", "Dokumenta valoda (OCR)", "Язык документа (OCR)"),
    "imp.ocr_run": ("Read with local OCR", "Nolasīt ar lokālo OCR", "Распознать локальным OCR"),
    "imp.ocr_again": ("Read the scanned pages again", "Nolasīt skenētās lappuses vēlreiz",
                      "Распознать отсканированные страницы заново"),
    "imp.ocr_lang.eng": ("English", "Angļu", "Английский"),
    "imp.ocr_lang.lav": ("Latvian", "Latviešu", "Латышский"),
    "imp.ocr_lang.rus": ("Russian", "Krievu", "Русский"),
    "imp.state.found_detail": ("{items} candidate items in {forms} forms ({sizes}).",
                               "Kandidātjautājumu skaits: {items}; formas: {forms} ({sizes}).",
                               "Пунктов-кандидатов: {items}; форм: {forms} ({sizes})."),
    "imp.state.review_detail": (
        "{form} — {total} candidate items · {attention} need attention · {checked} compared with the source.",
        "{form} — kandidātjautājumi: {total} · jāpārbauda: {attention} · salīdzināti ar avotu: {checked}.",
        "{form} — пунктов-кандидатов: {total} · требуют внимания: {attention} · сверено с источником: {checked}.",
    ),
    "imp.state.next": ("Next: {step}", "Tālāk: {step}", "Далее: {step}"),
    "imp.state.ready_detail": (
        "{form} — {total} items, every required confirmation is given. Create the editable draft below.",
        "{form} — jautājumi: {total}, visi nepieciešamie apstiprinājumi ir doti. Zemāk izveidojiet rediģējamu melnrakstu.",
        "{form} — пунктов: {total}, все нужные подтверждения даны. Создайте редактируемый черновик ниже.",
    ),
    "imp.state.ocr_used": (
        "Local OCR read {pages} (language: {ocr}). Compare every item with the source page.",
        "Lokālā OCR nolasīja: {pages} (valoda: {ocr}). Salīdziniet katru jautājumu ar avota lappusi.",
        "Локальный OCR распознал: {pages} (язык: {ocr}). Сверьте каждый пункт со страницей источника.",
    ),
    "imp.state.kept": ("The document under review, {name} ({total} items), is unchanged.",
                       "Pārbaudāmais dokuments {name} (jautājumi: {total}) nav mainīts.",
                       "Проверяемый документ {name} (пунктов: {total}) не изменён."),
    "imp.next.none": (
        "Next: choose another document, or read a page whose questions are printed as an image with local OCR (source pane).",
        "Tālāk: izvēlieties citu dokumentu vai nolasiet lappusi, kuras jautājumi drukāti kā attēls, ar lokālo OCR (avota panelī).",
        "Далее: выберите другой документ или распознайте локальным OCR страницу, где вопросы напечатаны как изображение (панель источника).",
    ),
    "imp.next.other": (
        "Next: choose another document, or save this one as PDF or Word (.docx) and import it again.",
        "Tālāk: izvēlieties citu dokumentu vai saglabājiet šo kā PDF vai Word (.docx) un importējiet vēlreiz.",
        "Далее: выберите другой документ или сохраните этот как PDF или Word (.docx) и импортируйте снова.",
    ),
    # Autosave and resume (the review of each document is kept on this computer).
    "imp.state.restored": (
        "Your earlier review of this document was restored: {checked} of {total} items checked, with your corrections and confirmations.",
        "Jūsu iepriekšējā šī dokumenta pārbaude ir atjaunota: pārbaudīti {checked} no {total} jautājumiem, ar jūsu labojumiem un apstiprinājumiem.",
        "Ваша прежняя проверка этого документа восстановлена: проверено {checked} из {total} пунктов, с вашими исправлениями и подтверждениями.",
    ),
    "imp.state.restore_partial": (
        "Part of the earlier review was not restored, because the document now reads differently; review those forms again.",
        "Daļa iepriekšējās pārbaudes netika atjaunota, jo dokuments tagad tiek nolasīts citādi; pārbaudiet šīs formas vēlreiz.",
        "Часть прежней проверки не восстановлена: документ теперь читается иначе; проверьте эти формы заново.",
    ),
    "imp.discard": ("Discard this review", "Atmest šo pārbaudi", "Удалить эту проверку"),
    "imp.discard_title": ("Discard the review of {file}?", "Atmest faila {file} pārbaudi?",
                          "Удалить проверку файла {file}?"),
    "imp.discard_body": (
        "The items you checked, your wording corrections and your confirmations for this document are removed from this computer. The document itself is not changed.",
        "No šī datora tiek dzēsti jūsu pārbaudītie jautājumi, formulējumu labojumi un apstiprinājumi šim dokumentam. Pats dokuments netiek mainīts.",
        "Отмеченные вами пункты, исправления формулировок и подтверждения для этого документа будут удалены с этого компьютера. Сам документ не изменится.",
    ),
    "imp.discard_confirm": ("Discard review", "Atmest pārbaudi", "Удалить проверку"),
    "imp.discarded": ("The review of {file} was discarded.", "Faila {file} pārbaude atmesta.",
                      "Проверка файла {file} удалена."),
    "imp.resume_title": ("Unfinished reviews", "Nepabeigtas pārbaudes", "Незавершённые проверки"),
    "imp.resume_note": (
        "Kept on this computer only, beside your questionnaires. Continuing opens the document again from where it is saved.",
        "Glabājas tikai šajā datorā blakus jūsu anketām. Turpinot dokuments tiek atvērts no vietas, kur tas saglabāts.",
        "Хранится только на этом компьютере, рядом с вашими анкетами. При продолжении документ открывается из того места, где он сохранён.",
    ),
    "imp.resume": ("Continue reviewing {file} — {checked} of {total} checked",
                   "Turpināt pārbaudīt {file} — pārbaudīti {checked} no {total}",
                   "Продолжить проверку {file} — проверено {checked} из {total}"),
    "imp.resume_no_form": ("Continue reviewing {file} — no form chosen yet",
                           "Turpināt pārbaudīt {file} — forma vēl nav izvēlēta",
                           "Продолжить проверку {file} — форма ещё не выбрана"),
    "imp.resume_discard": ("Discard", "Atmest", "Удалить"),
    "imp.resume_missing": (
        "{file} is no longer where it was saved, so its review cannot be continued.",
        "{file} vairs nav vietā, kur tas tika saglabāts, tāpēc tā pārbaudi nevar turpināt.",
        "Файла {file} больше нет там, где он был сохранён, поэтому его проверку нельзя продолжить.",
    ),
    "imp.resume_changed": (
        "{file} has changed since the review was saved, so the earlier review was not restored.",
        "{file} ir mainīts kopš pārbaudes saglabāšanas, tāpēc iepriekšējā pārbaude netika atjaunota.",
        "{file} изменился после сохранения проверки, поэтому прежняя проверка не восстановлена.",
    ),
    "imp.reread_title": ("Read the document again?", "Nolasīt dokumentu vēlreiz?",
                         "Прочитать документ заново?"),
    "imp.reread_body": (
        "A new reading replaces the items of {file}. The items you checked, your corrections and your confirmations for it are discarded.",
        "Jauna nolasīšana aizstāj faila {file} jautājumus. Jūsu pārbaudītie jautājumi, labojumi un apstiprinājumi tiek atmesti.",
        "Новое чтение заменит пункты файла {file}. Отмеченные пункты, исправления и подтверждения для него будут удалены.",
    ),
    "imp.reread_confirm": ("Read again", "Nolasīt vēlreiz", "Прочитать заново"),
    # Source / version: each form of the document as its own card.
    "imp.forms_title": ("Forms in this document", "Formas šajā dokumentā", "Формы в этом документе"),
    "imp.form.only": ("The only form found in this document.", "Vienīgā šajā dokumentā atrastā forma.",
                      "Единственная форма, найденная в документе."),
    "imp.form.chosen": ("Chosen for review", "Izvēlēta pārbaudei", "Выбрана для проверки"),
    "imp.form.use": ("Review this form", "Pārbaudīt šo formu", "Проверить эту форму"),
    "imp.form.continue": ("Continue with this form", "Turpināt ar šo formu", "Продолжить с этой формой"),
    "imp.form.use_tip": ("Review “{title}”", "Pārbaudīt “{title}”", "Проверить «{title}»"),
    "imp.form.options": ("Response options: {labels}", "Atbilžu varianti: {labels}",
                         "Варианты ответов: {labels}"),
    "imp.form.evidence": ("Documented in the {evidence} (page {page})",
                          "Dokumentēts: {evidence} ({page}. lappuse)",
                          "Указано: {evidence} (страница {page})"),
    "imp.form.unconfirmed": ("not confirmed yet", "vēl nav apstiprināts", "ещё не подтверждено"),
    "imp.form.confirmed": ("confirmed by you", "jūs apstiprinājāt", "подтверждено вами"),
    "imp.form.no_options": (
        "No response options are documented for the whole form; each item keeps the answers printed with it.",
        "Visai formai atbilžu varianti nav dokumentēti; katram jautājumam paliek tam drukātās atbildes.",
        "Варианты ответов для всей формы не указаны; у каждого пункта остаются напечатанные при нём ответы.",
    ),
    "imp.evidence.header": ("header row of the table", "tabulas galvenes rinda",
                            "строка заголовка таблицы"),
    "imp.evidence.instruction": ("instruction before the table", "instrukcija pirms tabulas",
                                 "инструкция перед таблицей"),
    "imp.evidence.legend": ("legend above the items", "leģenda virs jautājumiem",
                            "легенда над пунктами"),
    "imp.evidence.row": ("labels printed in every row", "katrā rindā drukātās etiķetes",
                         "подписи в каждой строке"),
    "imp.evidence.matrix": ("answer columns of the table", "tabulas atbilžu kolonnas",
                            "столбцы ответов таблицы"),
    "imp.evidence.codebook": ("codebook", "kodu grāmata", "кодовая книга"),
    "imp.status.form_of": ("form {number} of {total}", "{number}. forma no {total}",
                           "форма {number} из {total}"),
    # Items step: keyboard, long lists, wording not yet applied.
    "imp.keys": (
        "Keys: F8 next item to check · Shift+F8 previous one · F9 mark checked and go on · Alt+↓ / Alt+↑ next / previous item",
        "Taustiņi: F8 nākamais pārbaudāmais · Shift+F8 iepriekšējais · F9 atzīmēt kā pārbaudītu un turpināt · Alt+↓ / Alt+↑ nākamais / iepriekšējais jautājums",
        "Клавиши: F8 — следующий пункт для проверки · Shift+F8 — предыдущий · F9 — отметить как проверенный и перейти дальше · Alt+↓ / Alt+↑ — следующий / предыдущий пункт",
    ),
    "imp.check_next": ("Checked, next item to check (F9)", "Pārbaudīts, nākamais (F9)",
                       "Проверено, следующий (F9)"),
    "imp.list_page": ("Items {first}–{last} (page {page} of {pages})",
                      "Jautājumi {first}–{last} ({page}. lapa no {pages})",
                      "Пункты {first}–{last} (страница {page} из {pages})"),
    "imp.list_prev": ("Previous items", "Iepriekšējie jautājumi", "Предыдущие пункты"),
    "imp.list_next": ("Next items", "Nākamie jautājumi", "Следующие пункты"),
    "imp.not_applied": ("Not applied yet: “Apply changes” keeps this wording.",
                        "Vēl nav lietots: “Lietot izmaiņas” saglabā šo formulējumu.",
                        "Ещё не применено: «Применить» сохранит эту формулировку."),
    "imp.scale_applied": ("Scale review applied to {count} linked items.",
                          "Skalas pārskats lietots saistītajiem jautājumiem: {count}.",
                          "Проверка шкалы применена к связанным пунктам: {count}."),
    "imp.wording_applied": ("Wording of item {number} corrected.",
                            "Jautājuma {number} formulējums labots.",
                            "Формулировка пункта {number} исправлена."),
    # --------------------------------------------------- settings/help
    "settings.title": ("Settings", "Iestatījumi", "Настройки"),
    "settings.language": ("Language", "Valoda", "Язык"),
    "settings.theme": ("Theme", "Motīvs", "Тема"),
    "settings.theme.light": ("Light", "Gaišs", "Светлая"),
    "settings.theme.dark": ("Dark", "Tumšs", "Тёмная"),
    "settings.corners": ("Corner style", "Stūru stils", "Стиль углов"),
    "settings.corners.windows": ("Windows · subtle corners", "Windows · nedaudz noapaļoti",
                                 "Windows · слегка скруглённые"),
    "settings.corners.macos": ("macOS · softer corners", "macOS · mīkstāki stūri",
                               "macOS · более мягкие углы"),
    "settings.ocr": ("Offline OCR engine", "Bezsaistes OCR dzinējs", "Офлайн-движок OCR"),
    "settings.ocr_check": ("Check OCR engine", "Pārbaudīt OCR dzinēju", "Проверить движок OCR"),
    "settings.classic": ("Return to the classic interface", "Atgriezties klasiskajā saskarnē",
                         "Вернуться в классический интерфейс"),
    "help.title": ("Help & privacy", "Palīdzība un privātums", "Справка и приватность"),
    "help.shortcuts": ("Keyboard shortcuts", "Tastatūras īsinājumtaustiņi", "Сочетания клавиш"),
    "help.privacy": ("Privacy", "Privātums", "Приватность"),
    "help.privacy.body": (
        "The desktop app works offline. Datasets, questionnaires, responses and reports stay on this computer unless you export them. There is no remote collection and no cloud processing. A questionnaire that you give out as a file (experimental) sends nothing: you pass it on yourself, and the answers come back encrypted for your key.",
        "Darbvirsmas lietotne darbojas bezsaistē. Datu kopas, anketas, atbildes un atskaites paliek šajā datorā, ja vien tās neeksportējat. Nav attālinātas vākšanas un mākoņapstrādes. Anketa, ko izsniedzat kā failu (eksperimentāli), neko nesūta: to nododat jūs, un atbildes atgriežas šifrētas jūsu atslēgai.",
        "Настольное приложение работает офлайн. Данные, анкеты, ответы и отчёты остаются на этом компьютере, пока вы их не экспортируете. Удалённого сбора и облачной обработки нет. Анкета, которую вы раздаёте файлом (экспериментально), ничего не отправляет: передаёте её вы, а ответы возвращаются зашифрованными для вашего ключа.",
    ),
    "help.ai": ("AI assistant", "MI asistents", "ИИ-ассистент"),
    "help.ai.body": (
        "Optional and off by default. Method guidance comes from documented, deterministic rules and cited sources. After you connect a provider with your own API key in Settings, each result has an AI assistant section: it drafts explanations and text for you to check and never calculates or changes a result. Every request is previewed and sent only when you press Send, and numbers that do not appear in what was sent are flagged. Without a provider or an internet connection everything else works as before.",
        "Nav obligāts un pēc noklusējuma izslēgts. Metožu ieteikumi balstās uz dokumentētiem, deterministiskiem noteikumiem un citētiem avotiem. Kad iestatījumos pievienojat pakalpojumu sniedzēju ar savu API atslēgu, katram rezultātam ir sadaļa “MI asistents”: tas sagatavo skaidrojumu un teksta melnrakstus, ko pārbaudāt jūs, un nekad neaprēķina un nemaina rezultātu. Katru pieprasījumu vispirms redzat, un tas tiek nosūtīts tikai pēc pogas “Sūtīt”; skaitļi, kuru nav nosūtītajā tekstā, tiek atzīmēti. Bez pakalpojumu sniedzēja vai interneta savienojuma viss pārējais darbojas kā līdz šim.",
        "Необязателен и по умолчанию выключен. Рекомендации по методам основаны на документированных детерминированных правилах и источниках. Когда вы подключите провайдера со своим API-ключом в настройках, у каждого результата появится раздел «ИИ-помощник»: он готовит черновики пояснений и текста для вашей проверки и никогда не вычисляет и не меняет результат. Каждый запрос сначала показывается вам и отправляется только после нажатия «Отправить», а числа, которых нет в отправленном тексте, отмечаются. Без провайдера или интернета всё остальное работает как прежде.",
    ),
    # SAI Phase 1 (audit N10): each shortcut is named (the Project page is not
    # one of Ctrl+1 … Ctrl+6; it has Ctrl+7 while a project is open).
    "sc.areas": ("Go to {areas}", "Pāriet uz: {areas}", "Перейти: {areas}"),
    "sc.project": ("Go to the open project's page", "Pāriet uz atvērtā projekta lapu",
                   "Перейти на страницу открытого проекта"),
    "sc.sidebar": ("Collapse or expand the sidebar", "Sakļaut vai izvērst sānjoslu",
                   "Свернуть или развернуть панель"),
    "sc.open": ("Open a data file", "Atvērt datu failu", "Открыть файл данных"),
    "sc.run": ("Run the analysis on screen", "Palaist redzamo analīzi", "Выполнить текущий анализ"),
    "sc.theme": ("Switch light / dark theme", "Pārslēgt gaišo / tumšo motīvu",
                 "Переключить светлую / тёмную тему"),
    "sc.help": ("Open help", "Atvērt palīdzību", "Открыть справку"),
    # ------------------------------------------------------------ common
    "common.cancel": ("Cancel", "Atcelt", "Отмена"),
    "common.close": ("Close", "Aizvērt", "Закрыть"),
    "common.continue": ("Continue", "Turpināt", "Продолжить"),
    "common.yes": ("Yes", "Jā", "Да"),
    "common.no": ("No", "Nē", "Нет"),
    "common.more": ("Show more", "Rādīt vairāk", "Показать больше"),
    "common.less": ("Show less", "Rādīt mazāk", "Свернуть"),
    "common.prototype": ("Prototype", "Prototips", "Прототип"),
    "common.planned": ("Planned", "Plānots", "Запланировано"),
    "common.not_available": ("Not available", "Nav pieejams", "Недоступно"),
}


# Stage 37 (issue #68): start interface, language choices, one Settings hub,
# text size, density and typeface. The LV and RU texts are drafts for the
# native-speaker review (docs/STAGE37_UX_SHELL.md lists every key);
# DRAFT_KEYS keeps the list for the locale audit.
_STAGE37_SHELL = {
    "context.language_menu": ("Language: {name}. All languages",
                              "Valoda: {name}. Visas valodas",
                              "Язык: {name}. Все языки"),
    "context.language_settings": ("Language settings…", "Valodas iestatījumi…",
                                  "Настройки языка…"),
    "home.continue_title": ("Continue where you left off", "Turpiniet, kur pārtraucāt",
                            "Продолжить с того места, где вы остановились"),
    "home.continue_body": (
        "Your last session ended in the project “{title}”, on {page}. The project opens only "
        "when you choose it.",
        "Jūsu pēdējā sesija beidzās projektā “{title}”, lapā “{page}”. Projekts tiek atvērts "
        "tikai tad, kad to izvēlaties.",
        "Последний сеанс закончился в проекте «{title}», на странице «{page}». Проект "
        "открывается, только когда вы его выберете."),
    "home.continue_button": ("Continue: {page}", "Turpināt: {page}", "Продолжить: {page}"),
    "help.interfaces": ("Research workspace and classic interface",
                        "Pētījumu darba vide un klasiskā saskarne",
                        "Исследовательская среда и классический интерфейс"),
    "help.interfaces.body": (
        "The research workspace is the normal start of the program. The classic interface, "
        "with the same engine and the same data, stays available: “Classic interface” in the "
        "sidebar or the button below. Settings choose which of the two opens at start.",
        "Pētījumu darba vide ir programmas parastais sākums. Klasiskā saskarne ar to pašu "
        "dzinēju un tiem pašiem datiem paliek pieejama: “Klasiskā saskarne” sānjoslā vai poga "
        "zemāk. Iestatījumos var izvēlēties, kura no tām atveras startā.",
        "Исследовательская среда — обычный запуск программы. Классический интерфейс с тем же "
        "движком и теми же данными остаётся доступным: «Классический интерфейс» на боковой "
        "панели или кнопка ниже. В настройках можно выбрать, какой из них открывается при "
        "запуске."),
    "help.settings_open": ("Open Settings", "Atvērt iestatījumus", "Открыть настройки"),
    "settings.subtitle": (
        "Everything you choose here is kept on this computer for the next start and applies "
        "at once.",
        "Viss, ko šeit izvēlaties, tiek saglabāts šajā datorā nākamajai palaišanai un "
        "darbojas uzreiz.",
        "Всё, что вы выбираете здесь, сохраняется на этом компьютере для следующего запуска "
        "и действует сразу."),
    "settings.sections": ("On this page", "Šajā lapā", "На этой странице"),
    "settings.section.appearance": ("Appearance", "Izskats", "Внешний вид"),
    "settings.section.typography": ("Text and density", "Teksts un blīvums",
                                    "Текст и плотность"),
    "settings.section.typography_body": (
        "The interface uses the Windows fonts Segoe UI or Segoe UI Variable. Text size and "
        "density apply to every page.",
        "Saskarne izmanto Windows fontus Segoe UI vai Segoe UI Variable. Teksta lielums un "
        "blīvums attiecas uz visām lapām.",
        "Интерфейс использует шрифты Windows Segoe UI или Segoe UI Variable. Размер текста и "
        "плотность применяются ко всем страницам."),
    "settings.section.language": ("Language", "Valoda", "Язык"),
    "settings.section.start": ("Start", "Palaišana", "Запуск"),
    "settings.section.projects": ("Projects and data folder", "Projekti un datu mape",
                                  "Проекты и папка данных"),
    "settings.section.backups": ("Backups", "Rezerves kopijas", "Резервные копии"),
    "settings.section.updates": ("Updates", "Atjauninājumi", "Обновления"),
    "settings.section.ai": ("AI privacy", "MI un privātums", "ИИ и конфиденциальность"),
    "settings.section.reset": ("Reset settings or delete data",
                               "Atiestatīt iestatījumus vai dzēst datus",
                               "Сброс настроек или удаление данных"),
    "settings.theme.system": ("System", "Kā sistēmā", "Как в системе"),
    "settings.theme_note": (
        "System follows the app mode chosen in Windows (light or dark).",
        "“Kā sistēmā” seko Windows izvēlētajam lietotņu režīmam (gaišs vai tumšs).",
        "«Как в системе» следует режиму приложений, выбранному в Windows (светлый или тёмный)."),
    "settings.text_size": ("Text size", "Teksta lielums", "Размер текста"),
    "settings.text_size_note": (
        "Applies to every page at once. Small helper text never becomes smaller than 12 px.",
        "Attiecas uz visām lapām uzreiz. Mazais palīgteksts nekad nekļūst mazāks par 12 px.",
        "Применяется сразу ко всем страницам. Мелкий вспомогательный текст никогда не "
        "становится меньше 12 px."),
    "settings.density": ("Density", "Blīvums", "Плотность"),
    "settings.density.comfortable": ("Comfortable", "Ērts", "Свободная"),
    "settings.density.compact": ("Compact", "Kompakts", "Компактная"),
    "settings.typeface": ("Typeface", "Burtveidols", "Шрифт"),
    "settings.typeface.segoe": ("Segoe UI · Windows", "Segoe UI · Windows",
                                "Segoe UI · Windows"),
    "settings.typeface.segoe_variable": ("Segoe UI Variable · Windows 11",
                                         "Segoe UI Variable · Windows 11",
                                         "Segoe UI Variable · Windows 11"),
    "settings.typeface_note": (
        "Fonts come from Windows; the program installs none. Where a font is missing, the next "
        "one with Latvian and Cyrillic letters is used.",
        "Fonti tiek ņemti no Windows; programma neinstalē nevienu. Ja fonta nav, tiek izmantots "
        "nākamais, kurā ir latviešu un kirilicas burti.",
        "Шрифты берутся из Windows; программа не устанавливает ни одного. Если шрифта нет, "
        "используется следующий, в котором есть латышские и кириллические буквы."),
    "settings.language_note": (
        "English and Latviešu are also in the top bar. Every language, Русский included, is in "
        "the globe menu beside them. Your choice is kept for the next start.",
        "English un Latviešu ir arī augšējā joslā. Visas valodas, arī Русский, ir globusa "
        "izvēlnē blakus tām. Jūsu izvēle tiek saglabāta nākamajai palaišanai.",
        "English и Latviešu есть также на верхней панели. Все языки, включая русский, есть в "
        "меню с глобусом рядом с ними. Ваш выбор сохраняется для следующего запуска."),
    "settings.start_interface": ("Interface at start", "Saskarne palaišanas brīdī",
                                 "Интерфейс при запуске"),
    "settings.start.workspace": ("Research workspace", "Pētījumu darba vide",
                                 "Исследовательская среда"),
    "settings.start.classic": ("Classic interface", "Klasiskā saskarne",
                               "Классический интерфейс"),
    "settings.start_note": (
        "The research workspace is the normal start. The classic interface stays one click "
        "away: “Classic interface” in the sidebar, in Help and here.",
        "Pētījumu darba vide ir parastais sākums. Klasiskā saskarne ir viena klikšķa attālumā: "
        "“Klasiskā saskarne” sānjoslā, palīdzībā un šeit.",
        "Исследовательская среда — обычный запуск. Классический интерфейс доступен в один "
        "щелчок: «Классический интерфейс» на боковой панели, в справке и здесь."),
    "settings.settings_file": ("Settings file: {path}", "Iestatījumu fails: {path}",
                               "Файл настроек: {path}"),
    "settings.recent_projects": ("Recent projects", "Nesenie projekti", "Недавние проекты"),
    "settings.recent_files": ("Recent data files", "Nesenie datu faili", "Недавние файлы данных"),
    "settings.recent_none": ("Nothing yet.", "Vēl nekā nav.", "Пока ничего."),
    "settings.recent_clear": ("Clear the list of recent data files",
                              "Notīrīt neseno datu failu sarakstu",
                              "Очистить список недавних файлов данных"),
    "settings.recent_cleared": (
        "The list of recent data files is empty. The files themselves are unchanged.",
        "Neseno datu failu saraksts ir tukšs. Paši faili nav mainīti.",
        "Список недавних файлов данных пуст. Сами файлы не изменены."),
    "settings.backups_body": (
        "Before the program updates itself or opens a project saved in an older format, it "
        "copies the projects into the folder below. A portable backup of one project (.sra) is "
        "made with “Back up” on Home or on the project's page; it can be restored on any "
        "computer.",
        "Pirms programma atjaunina sevi vai atver projektu, kas saglabāts vecākā formātā, tā "
        "nokopē projektus zemāk norādītajā mapē. Pārnēsājamu viena projekta rezerves kopiju "
        "(.sra) izveido ar pogu “Rezerves kopija” sākumlapā vai projekta lapā; to var atjaunot "
        "jebkurā datorā.",
        "Перед самообновлением или открытием проекта, сохранённого в старом формате, "
        "программа копирует проекты в папку ниже. Переносимая резервная копия проекта (.sra) "
        "создаётся кнопкой «Резервная копия» на главной или на странице проекта; её можно "
        "восстановить на любом компьютере."),
    "settings.backups_privacy": (
        "Backups are not encrypted and contain the participants' answers: keep them where only "
        "you can read them.",
        "Rezerves kopijas nav šifrētas un satur dalībnieku atbildes: glabājiet tās tur, kur tās "
        "varat lasīt tikai jūs.",
        "Резервные копии не зашифрованы и содержат ответы участников: храните их там, где их "
        "можете прочитать только вы."),
    "settings.backups_open": ("Open the backup folder", "Atvērt rezerves kopiju mapi",
                              "Открыть папку резервных копий"),
    "settings.backup_open_project": ("Back up “{title}”…", "Rezerves kopija: “{title}”…",
                                     "Резервная копия «{title}»…"),
    "settings.updates_channel": (
        "The release channel comes with the installed program; switching channels is not "
        "offered.",
        "Laidienu kanāls ir noteikts instalētajā programmā; kanāla maiņa netiek piedāvāta.",
        "Канал выпусков задан установленной программой; смена канала не предусмотрена."),
    "settings.ai_body": (
        "The AI assistant stays off until you connect a provider with your own key, which is "
        "kept in the Windows credential store. What it may see is chosen per project, every "
        "source off by default, and nothing is sent before you have seen the exact text.",
        "MI asistents paliek izslēgts, kamēr nepievienojat pakalpojumu sniedzēju ar savu "
        "atslēgu, kas tiek glabāta Windows akreditācijas datu krātuvē. Ko tas drīkst redzēt, "
        "izvēlas katram projektam, visi avoti pēc noklusējuma izslēgti, un nekas netiek "
        "nosūtīts, pirms neesat redzējis precīzu tekstu.",
        "ИИ-помощник выключен, пока вы не подключите провайдера со своим ключом, который "
        "хранится в диспетчере учётных данных Windows. Что ему можно видеть, выбирается для "
        "каждого проекта, все источники по умолчанию выключены, и ничего не отправляется, "
        "пока вы не увидели точный текст."),
    "settings.reset": ("Reset settings", "Atiestatīt iestatījumus", "Сбросить настройки"),
    "settings.reset_title": ("Reset all settings?", "Atiestatīt visus iestatījumus?",
                             "Сбросить все настройки?"),
    "settings.reset_body": (
        "Language, appearance, text size, density, the interface at start, the window, the "
        "sidebar and the list of recent data files go back to their defaults. Projects, "
        "questionnaires, responses, backups, your researcher profile and AI keys are not "
        "changed.",
        "Valoda, izskats, teksta lielums, blīvums, saskarne palaišanas brīdī, logs, sānjosla un "
        "neseno datu failu saraksts atgriežas pie noklusējuma. Projekti, anketas, atbildes, "
        "rezerves kopijas, jūsu pētnieka profils un MI atslēgas netiek mainīti.",
        "Язык, внешний вид, размер текста, плотность, интерфейс при запуске, окно, боковая "
        "панель и список недавних файлов данных возвращаются к значениям по умолчанию. "
        "Проекты, анкеты, ответы, резервные копии, профиль исследователя и ключи ИИ не "
        "меняются."),
    "settings.reset_confirm": ("Reset settings", "Atiestatīt iestatījumus", "Сбросить настройки"),
    "settings.reset_done": (
        "Settings were reset to their defaults. No research data was changed.",
        "Iestatījumi ir atiestatīti uz noklusējuma vērtībām. Pētījuma dati netika mainīti.",
        "Настройки сброшены к значениям по умолчанию. Данные исследования не изменены."),
    "settings.delete_data": ("Delete research data", "Dzēst pētījuma datus",
                             "Удалить данные исследования"),
    "settings.delete_data_body": (
        "Resetting settings never deletes research data. A project is deleted with Delete on "
        "Home and is kept in “Recently deleted” first. To remove all research data, make a "
        "backup if you need one, close the program and delete the data folder shown under "
        "“Projects and data folder”. Uninstalling the program keeps that folder.",
        "Iestatījumu atiestatīšana nekad nedzēš pētījuma datus. Projektu dzēš ar pogu “Dzēst” "
        "sākumlapā, un vispirms tas tiek saglabāts sadaļā “Nesen dzēstie”. Lai noņemtu visus "
        "pētījuma datus, vajadzības gadījumā izveidojiet rezerves kopiju, aizveriet programmu "
        "un izdzēsiet datu mapi, kas norādīta sadaļā “Projekti un datu mape”. Atinstalējot "
        "programmu, šī mape tiek saglabāta.",
        "Сброс настроек никогда не удаляет данные исследования. Проект удаляется кнопкой "
        "«Удалить» на главной и сначала сохраняется в «Недавно удалённых». Чтобы удалить все "
        "данные исследования, при необходимости сделайте резервную копию, закройте программу "
        "и удалите папку данных, указанную в разделе «Проекты и папка данных». При удалении "
        "программы эта папка сохраняется."),
    "settings.delete_data_projects": ("Projects on Home", "Projekti sākumlapā",
                                      "Проекты на главной"),
    "settings.not_saved": (
        "The setting applies now but could not be kept for the next start: {error}",
        "Iestatījums darbojas tagad, bet to nevarēja saglabāt nākamajai palaišanai: {error}",
        "Настройка действует сейчас, но её не удалось сохранить для следующего запуска: {error}"),
    "reports.section_names": (
        "Section titles are shown in the language of the report ({name}).",
        "Sadaļu nosaukumi ir parādīti atskaites valodā ({name}).",
        "Названия разделов показаны на языке отчёта ({name})."),
}
T.update(_STAGE37_SHELL)
DRAFT_KEYS = frozenset(_STAGE37_SHELL)


# SAI Phase 2: Help → About SAI. The LV and RU texts are drafts for native
# review, listed in docs/product/sai/DRAFT_TEXTS.md (SAI_DRAFT_KEYS).
_SAI_TEXTS = {
    "help.about": ("About {product}", "Par {product}", "О программе {product}"),
    "help.about.developer": ("Developed by {developer}", "Izstrādātājs: {developer}",
                             "Разработчик: {developer}"),
    "help.about.format": ("Project format: {format}", "Projekta formāts: {format}",
                          "Формат проекта: {format}"),
    "help.about.former": (
        "{product} was previously called {former}. Your projects, settings, research "
        "data and updates are unchanged.",
        "Agrāk {product} sauca par {former}. Jūsu projekti, iestatījumi, pētījuma dati un "
        "atjauninājumi nav mainījušies.",
        "Раньше программа {product} называлась {former}. Ваши проекты, настройки, "
        "исследовательские данные и обновления не изменились."),
    "help.about.site_tip": ("Opens {url} in your browser", "Atver {url} pārlūkprogrammā",
                            "Открывает {url} в браузере"),
    "help.about.tagline": ("Research with clarity.", "Pētniecība ar skaidrību.",
                           "Исследования с ясностью."),
    "help.about.description": (
        "Integrated workspace for academic research, statistical analysis, psychometrics, and "
        "reproducible scientific reporting.",
        "Integrēta darba vide akadēmiskiem pētījumiem, statistiskajai analīzei, psihometrijai "
        "un reproducējamai zinātniskai ziņošanai.",
        "Интегрированная среда для академических исследований, статистического анализа, "
        "психометрии и воспроизводимой научной отчётности."),
    "help.about.responsibility": (
        "Projects and data are processed on this computer and leave it only when you export "
        "them or confirm an AI request. Statistical choices and their interpretation remain "
        "the researcher's responsibility.",
        "Projekti un dati tiek apstrādāti šajā datorā un to atstāj tikai tad, ja tos "
        "eksportējat vai apstiprināt MI pieprasījumu. Par statistiskajām izvēlēm un to "
        "interpretāciju atbild pētnieks.",
        "Проекты и данные обрабатываются на этом компьютере и покидают его, только когда вы "
        "их экспортируете или подтверждаете запрос к ИИ. За выбор статистических методов и "
        "интерпретацию результатов отвечает исследователь."),
    "help.about.changelog": ("Changelog", "Izmaiņu žurnāls", "Журнал изменений"),
    "help.about.issue": ("Report an issue", "Ziņot par kļūdu", "Сообщить о проблеме"),
    "help.about.license": ("License", "Licence", "Лицензия"),
    "help.about.copy": ("Copy diagnostics info", "Kopēt diagnostikas datus",
                        "Копировать диагностику"),
    "help.about.copied": (
        "Diagnostics info copied: version, build and system only, no project data.",
        "Diagnostikas informācija nokopēta: tikai versija, būvējums un sistēma, bez projekta "
        "datiem.",
        "Сведения для диагностики скопированы: только версия, сборка и система, без данных "
        "проекта."),
    # SAI Phase 3: the views of a result (Results), and the cautions named
    # next to them so that no view hides them.
    "results.view.tables": ("Tables", "Tabulas", "Таблицы"),
    "results.view.checks": ("Checks", "Pārbaudes", "Проверки"),
    "results.view.report": ("Report text", "Ziņojuma teksts", "Текст отчёта"),
    "results.view.provenance": ("Provenance", "Izcelsme", "Происхождение"),
    "results.view.cautions": ("Cautions: {count}", "Brīdinājumi: {count}",
                              "Предупреждения: {count}"),
    # SAI Phase 3: Home, below the research projects.
    "data.view.answers": ("Several answers", "Vairākas atbildes", "Несколько ответов"),
    "answers.title": (
        "Questions with several answers",
        "Jautājumi ar vairākām atbildēm",
        "Вопросы с несколькими ответами"),
    "answers.body": (
        "In “Which of these do you use?” a person may select several answers, so one question "
        "takes several columns. Say which columns belong together and what their codes mean, and "
        "the program counts the question as a whole.",
        "Jautājumā “Ko no šī jūs lietojat?” var izvēlēties vairākas atbildes, tāpēc vienam "
        "jautājumam ir vairākas kolonnas. Norādiet, kuras kolonnas ir kopā un ko nozīmē to kodi, "
        "un programma saskaitīs jautājumu kopumā.",
        "В вопросе «Чем из этого вы пользуетесь?» можно выбрать несколько ответов, поэтому у "
        "одного вопроса несколько столбцов. Укажите, какие столбцы относятся к вопросу и что "
        "значат их коды, и программа посчитает вопрос целиком."),
    "answers.add": ("Define a question", "Definēt jautājumu", "Задать вопрос"),
    "answers.count_all": (
        "Count the answers ({count})",
        "Saskaitīt atbildes ({count})",
        "Посчитать ответы ({count})"),
    "answers.count_none": (
        "Confirm a question first: its columns, its answers and their codes.",
        "Vispirms apstipriniet jautājumu: tā kolonnas, atbildes un to kodus.",
        "Сначала подтвердите вопрос: его столбцы, ответы и их коды."),
    "answers.unnamed": ("(no question yet)", "(vēl bez jautājuma)", "(вопрос ещё не указан)"),
    "answers.facts.dichotomy": (
        "Answers: {answers}, a column for each",
        "Atbildes: {answers}, katrai sava kolonna",
        "Ответов: {answers}, у каждого свой столбец"),
    "answers.facts.category": (
        "Answers: {answers}; columns: {columns}, one for each mention",
        "Atbildes: {answers}; kolonnas: {columns}, katram minējumam sava",
        "Ответов: {answers}; столбцов: {columns}, по одному на упоминание"),
    "answers.state.confirm": (
        "To confirm: compare it with the questionnaire.",
        "Jāapstiprina: salīdziniet ar anketu.",
        "Нужно подтвердить: сверьте с анкетой."),
    "answers.state.ready": (
        "Confirmed. Answered: {answered} of {asked}.",
        "Apstiprināts. Atbildēja: {answered} no {asked}.",
        "Подтверждён. Ответили: {answered} из {asked}."),
    "answers.state.counted": (
        "Counted: {answered} respondents, {responses} answers.",
        "Saskaitīts: respondenti – {answered}, atbildes – {responses}.",
        "Посчитан: респондентов — {answered}, ответов — {responses}."),
    "answers.source.spss": ("From the SPSS file", "No SPSS faila", "Из файла SPSS"),
    "answers.source.codebook": ("From the codebook", "No kodu grāmatas", "Из кодовой книги"),
    "answers.source.questionnaire": ("From the questionnaire", "No anketas", "Из анкеты"),
    "answers.label": ("The question", "Jautājums", "Вопрос"),
    "answers.label_hint": ("As in the questionnaire", "Kā anketā", "Как в анкете"),
    "answers.name": ("Short name", "Īss nosaukums", "Короткое имя"),
    "answers.name_hint": (
        "Latin letters, digits and _, for SPSS",
        "Latīņu burti, cipari un _, SPSS vajadzībām",
        "Латинские буквы, цифры и _, для SPSS"),
    "answers.kind": (
        "How the table holds the answers",
        "Kā atbildes ir tabulā",
        "Как ответы хранятся в таблице"),
    "answers.kind.dichotomy": (
        "A column for each answer",
        "Kolonna katrai atbildei",
        "Столбец для каждого ответа"),
    "answers.kind.category": (
        "A column for each mention",
        "Kolonna katram minējumam",
        "Столбец для каждого упоминания"),
    "answers.kind_body": (
        "A column for each answer says whether that answer was selected, often 1 or 0. A column "
        "for each mention holds the code of the first, second or third answer given.",
        "Kolonna katrai atbildei rāda, vai šī atbilde izvēlēta, bieži 1 vai 0. Kolonnā katram "
        "minējumam ir pirmās, otrās vai trešās dotās atbildes kods.",
        "Столбец для каждого ответа показывает, выбран ли этот ответ, часто 1 или 0. В столбце "
        "для каждого упоминания стоит код первого, второго или третьего названного ответа."),
    "answers.columns": (
        "Columns of this question",
        "Šī jautājuma kolonnas",
        "Столбцы этого вопроса"),
    "answers.codes": ("What the codes mean", "Ko nozīmē kodi", "Что значат коды"),
    "answers.selected": ("“Selected” is", "“Izvēlēta” ir", "«Выбран» — это"),
    "answers.unselected": ("“Not selected” is", "“Nav izvēlēta” ir", "«Не выбран» — это"),
    "answers.code.any": (
        "any entry in the cell",
        "jebkurš ieraksts šūnā",
        "любая запись в ячейке"),
    "answers.code.empty": ("an empty cell", "tukša šūna", "пустая ячейка"),
    "answers.missing": ("Codes for “no answer”", "Kodi “nav atbildes”", "Коды «нет ответа»"),
    "answers.missing_hint": ("e.g. 9, 99", "piem., 9, 99", "напр. 9, 99"),
    "answers.answers": ("The answers", "Atbildes", "Ответы"),
    "answers.answers_body": (
        "Compare each answer with its column or code. These labels stand in the table and the "
        "figure.",
        "Salīdziniet katru atbildi ar tās kolonnu vai kodu. Šīs etiķetes ir tabulā un attēlā.",
        "Сверьте каждый ответ с его столбцом или кодом. Эти подписи будут в таблице и на рисунке."),
    "answers.answer_code": ("Code {code}", "Kods {code}", "Код {code}"),
    "answers.selected_n": ("selected: {count}", "izvēlēta: {count}", "выбран: {count}"),
    "answers.none": (
        "The answer “none of these”",
        "Atbilde “nekas no minētā”",
        "Ответ «ничего из этого»"),
    "answers.none.no": ("(not among the answers)", "(nav starp atbildēm)", "(нет среди ответов)"),
    "answers.rules": (
        "Not selected, or no answer?",
        "Nav izvēlēta vai nav atbildes?",
        "Не выбран или нет ответа?"),
    "answers.rules_body": (
        "The table cannot tell whether a person selected nothing or did not answer. You know how "
        "the answers were collected.",
        "No tabulas nevar zināt, vai cilvēks neko neizvēlējās vai neatbildēja. Jūs zināt, kā "
        "atbildes vāktas.",
        "По таблице нельзя узнать, ничего не выбрал человек или не ответил. Вы знаете, как "
        "собирали ответы."),
    "answers.nothing": (
        "Rows with “not selected” everywhere: {count}",
        "Rindas, kurās visur ir “nav izvēlēta”: {count}",
        "Строк, где везде «не выбран»: {count}"),
    "answers.empty": (
        "Rows without any code: {count}",
        "Rindas bez neviena koda: {count}",
        "Строк без единого кода: {count}"),
    "answers.partial": (
        "Rows with a code for some answers only: {count}",
        "Rindas, kurās kods ir tikai dažām atbildēm: {count}",
        "Строк, где код есть только у части ответов: {count}"),
    "answers.means.none": (
        "answered, nothing selected",
        "atbildēja, neko neizvēlējās",
        "ответили, ничего не выбрали"),
    "answers.means.missing": ("no answer", "neatbildēja", "не ответили"),
    "answers.partial.exclude": ("left out", "izlaist", "исключить"),
    "answers.partial.unselected": (
        "empty cells mean “not selected”",
        "tukša šūna nozīmē “nav izvēlēta”",
        "пустая ячейка значит «не выбран»"),
    "answers.asked": ("Who was asked", "Kam jautāts", "Кому задавали вопрос"),
    "answers.asked.all": ("everyone", "visiem", "всем"),
    "answers.asked.values": (
        "Only people with this code in “{name}”:",
        "Tikai cilvēkiem ar šādu kodu kolonnā “{name}”:",
        "Только людям с таким кодом в «{name}»:"),
    "answers.preview": (
        "Rows: {rows}. Asked: {asked}. No answer: {no_answer}. Left out as incomplete: "
        "{incomplete}. Answered: {answered}, of these nothing selected: {nothing}.",
        "Rindas: {rows}. Jautāts: {asked}. Nav atbildes: {no_answer}. Izlaisti kā nepilnīgi: "
        "{incomplete}. Atbildēja: {answered}, no tiem neko neizvēlējās: {nothing}.",
        "Строк: {rows}. Вопрос задали: {asked}. Нет ответа: {no_answer}. Исключено как неполные: "
        "{incomplete}. Ответили: {answered}, из них ничего не выбрали: {nothing}."),
    "answers.stale": (
        "It was changed after you confirmed it. Compare it again.",
        "Pēc apstiprināšanas tas mainīts. Salīdziniet vēlreiz.",
        "После подтверждения его изменили. Сверьте ещё раз."),
    "answers.levels": (
        "With this you also confirm that the columns hold codes, not amounts (nominal).",
        "Ar to jūs apstiprināt arī to, ka kolonnās ir kodi, nevis daudzumi (nominālā skala).",
        "Этим вы подтверждаете и то, что в столбцах коды, а не количества (номинальная шкала)."),
    "answers.suggest": (
        "These columns look like one question:",
        "Šīs kolonnas izskatās pēc viena jautājuma:",
        "Эти столбцы похожи на один вопрос:"),
    "answers.suggest_row": (
        "{first} … {last} ({count})",
        "{first} … {last} ({count})",
        "{first} … {last} ({count})"),
    "answers.split": (
        "Several answers in one cell:",
        "Vairākas atbildes vienā šūnā:",
        "Несколько ответов в одной ячейке:"),
    "answers.split_row": ("{name}: {answers}", "{name}: {answers}", "{name}: {answers}"),
    "answers.split_use": (
        "Make a column for each answer",
        "Izveidot kolonnu katrai atbildei",
        "Сделать столбец для каждого ответа"),
    "answers.split_ways": (
        "{name}: some answers are written in more than one way that looks the same: {answers}. The "
        "ways differ in spaces or in signs that are hard to see. Is each of them one answer?",
        "{name}: dažas atbildes ir uzrakstītas vairākos veidos, kas izskatās vienādi: {answers}. Veidi "
        "atšķiras ar atstarpēm vai grūti pamanāmām zīmēm. Vai katra no tām ir viena atbilde?",
        "{name}: некоторые ответы записаны несколькими способами, которые выглядят одинаково: "
        "{answers}. Разница в пробелах или малозаметных знаках. Каждый из них — один ответ?"),
    "answers.split_together": ("Yes, one answer each", "Jā, katra ir viena atbilde",
                               "Да, это один ответ"),
    "answers.split_apart": ("No, keep them apart", "Nē, tās ir dažādas atbildes",
                            "Нет, это разные ответы"),
    # A table of responses from before D56B.2.
    "answers.joined": (
        "An earlier version of the program made this table. It counted answers of “{label}” that "
        "look the same as one answer. Open the responses again on the page Questionnaires (“{button}”): "
        "the answers themselves were kept apart.",
        "Šo tabulu izveidoja agrāka programmas versija. Jautājuma “{label}” atbildes, kas izskatās "
        "vienādi, tā skaitīja kā vienu. Atveriet atbildes no jauna lapā Anketas (“{button}”): pašas "
        "atbildes ir saglabātas atsevišķi.",
        "Эту таблицу сделала прежняя версия программы. Ответы на «{label}», которые выглядят "
        "одинаково, она посчитала за один. Откройте ответы заново на странице «Анкеты» («{button}»): "
        "сами ответы сохранены раздельно."),
    "answers.split_done": (
        "New columns: {count}. The column {name} stays as it is. Now compare the question with "
        "the questionnaire.",
        "Jaunas kolonnas: {count}. Kolonna {name} paliek, kāda ir. Tagad salīdziniet jautājumu "
        "ar anketu.",
        "Новых столбцов: {count}. Столбец {name} остался как был. Теперь сверьте вопрос с "
        "анкетой."),
    "answers.split_failed": (
        "The column {name} was not split: {error}",
        "Kolonna {name} nav sadalīta: {error}",
        "Столбец {name} не разделён: {error}"),
    "answers.counted": (
        "Questions counted: {count}. They are on Results.",
        "Saskaitīti jautājumi: {count}. Tie ir lapā Rezultāti.",
        "Посчитано вопросов: {count}. Они на странице «Результаты»."),
    "answers.count_failed": ("{name}: {error}", "{name}: {error}", "{name}: {error}"),
    "answers.none_ready": (
        "No question with several answers is confirmed for this table yet. Define it on the Data "
        "page.",
        "Šai tabulai vēl nav apstiprināta neviena jautājuma ar vairākām atbildēm. Definējiet to "
        "lapā Dati.",
        "Для этой таблицы ещё не подтверждён ни один вопрос с несколькими ответами. Задайте его "
        "на странице «Данные»."),
    "answers.as_in_result": (
        "As in the result: {label}",
        "Kā rezultātā: {label}",
        "Как в результате: {label}"),
    "answers.value.selected": ("Selected", "Izvēlēta", "Выбран"),
    "answers.value.unselected": ("Not selected", "Nav izvēlēta", "Не выбран"),
    # ------------------------------------------- the questionnaire workspace (docs D45)
    "q.start.title": ("Start a questionnaire", "Sākt anketu", "Начать анкету"),
    "q.start.blank": ("Empty questionnaire", "Tukša anketa", "Пустая анкета"),
    "q.drafts": ("Continue a draft", "Turpināt melnrakstu", "Продолжить черновик"),
    "q.drafts.none": (
        "No drafts yet. What you write is saved here by itself.",
        "Melnrakstu vēl nav. Tas, ko rakstāt, šeit saglabājas pats.",
        "Черновиков пока нет. То, что вы пишете, сохраняется здесь само."),
    "q.drafts.unread": (
        "Draft files that could not be read (they were left as they are): {names}",
        "Melnrakstu faili, ko neizdevās nolasīt (tie atstāti neskarti): {names}",
        "Файлы черновиков, которые не удалось прочитать (они не тронуты): {names}"),
    "q.drafts.continue": ("Continue", "Turpināt", "Продолжить"),
    "q.drafts.saved": ("saved {when}", "saglabāts {when}", "сохранён {when}"),
    "q.drafts.delete": ("Delete the draft", "Dzēst melnrakstu", "Удалить черновик"),
    "q.drafts.delete_body": (
        "The draft “{title}” ({questions}) will be deleted. Published questionnaires and their "
        "responses stay.",
        "Melnraksts “{title}” ({questions}) tiks dzēsts. Publicētās anketas un to atbildes paliek.",
        "Черновик «{title}» ({questions}) будет удалён. Опубликованные анкеты и их ответы "
        "останутся."),
    "q.all": ("All questionnaires", "Visas anketas", "Все анкеты"),
    "q.state.saved": ("Saved on this computer", "Saglabāta šajā datorā",
                      "Сохранена на этом компьютере"),
    "q.state.new": ("New: nothing to save yet", "Jauna: vēl nav ko saglabāt",
                    "Новая: сохранять пока нечего"),
    "q.state.unsaved": ("Not saved: {error}", "Nav saglabāta: {error}", "Не сохранена: {error}"),
    "q.state.published": (
        "Published as version {version}; a change starts version {next}",
        "Publicēta kā {version}. versija; izmaiņas sāk {next}. versiju",
        "Опубликована как версия {version}; изменение начнёт версию {next}"),
    "q.mode.build": ("Build", "Veidot", "Составить"),
    "q.mode.logic": ("Logic", "Nosacījumi", "Условия"),
    "q.mode.preview": ("Preview", "Priekšskatīt", "Просмотр"),
    "q.mode.responses": ("Responses", "Atbildes", "Ответы"),
    "q.to_correct": ("To correct: {count}", "Jāizlabo: {count}", "Исправить: {count}"),
    "q.to_correct_tip": ("Go to the first one", "Iet uz pirmo", "Перейти к первому"),
    "q.start_item": ("Title and information", "Nosaukums un informācija",
                     "Название и информация"),
    "q.start_body": (
        "The participants read this before the first question: who asks, what for, how long it "
        "takes, what happens with the answers.",
        "Dalībnieki to izlasa pirms pirmā jautājuma: kas jautā, kādam nolūkam, cik ilgi tas "
        "aizņem un kas notiek ar atbildēm.",
        "Участники читают это перед первым вопросом: кто спрашивает, зачем, сколько времени это "
        "займёт и что будет с ответами."),
    "q.find": ("Find", "Atrast", "Найти"),
    "q.only_problems": ("Only those to correct", "Tikai labojamie", "Только с ошибками"),
    "q.no_match": ("No question matches.", "Neviens jautājums neatbilst.",
                   "Ни один вопрос не подходит."),
    "q.position": ("Question {number} of {count}", "{number}. jautājums no {count}",
                   "Вопрос {number} из {count}"),
    "q.previous": ("Previous", "Iepriekšējais", "Предыдущий"),
    "q.next": ("Next", "Nākamais", "Следующий"),
    "q.add_kind": ("Add a question of this type", "Pievienot šāda veida jautājumu",
                   "Добавить вопрос такого типа"),
    "q.add_here": ("Add a question after this one", "Pievienot jautājumu aiz šī",
                   "Добавить вопрос после этого"),
    "q.deleted": ("Deleted: “{prompt}”.", "Dzēsts: “{prompt}”.", "Удалён: «{prompt}»."),
    "q.deleted_rules": (
        "Questions that had a rule about it and are shown to everyone now: {numbers}.",
        "Jautājumi, kuru nosacījums bija par to un kurus tagad rāda visiem: {numbers}.",
        "Вопросы, условие которых было о нём и которые теперь видят все: {numbers}."),
    "q.undo": ("Undo", "Atsaukt", "Отменить"),
    "q.codes": ("Codes and labels", "Kodi un etiķetes", "Коды и подписи"),
    "q.codes.body": (
        "The code goes into the data; the respondent reads the label.",
        "Kods nonāk datos; respondents lasa etiķeti.",
        "Код попадает в данные; респондент читает подпись."),
    "q.code": ("Code", "Kods", "Код"),
    "q.code.label": ("Label of {code}", "Etiķete: {code}", "Подпись для {code}"),
    "q.code.add": ("Add a code", "Pievienot kodu", "Добавить код"),
    "q.code.remove": ("Remove the code {code}", "Noņemt kodu {code}", "Убрать код {code}"),
    "q.code.twice": (
        "Two answers have the code {code}. The scale is saved when every code is there once.",
        "Divām atbildēm ir kods {code}. Skala tiks saglabāta, kad katrs kods būs vienreiz.",
        "У двух ответов код {code}. Шкала сохранится, когда каждый код будет один раз."),
    "q.scale.here": ("Use for this question", "Lietot šim jautājumam", "Для этого вопроса"),
    "q.scale.section": ("Use in the whole section", "Lietot visā sadaļā", "Во всём разделе"),
    "q.more": ("More settings", "Citi iestatījumi", "Другие настройки"),
    "q.more.body": ("Variable name, section, page, scoring", "Mainīgā nosaukums, sadaļa, lapa, "
                    "punktu skaitīšana", "Имя переменной, раздел, страница, подсчёт баллов"),
    "q.new_section": ("Start a section here", "Sākt sadaļu šeit", "Начать раздел здесь"),
    "q.new_section_name": ("New section", "Jauna sadaļa", "Новый раздел"),
    "q.new_page": ("Start a page here", "Sākt lapu šeit", "Начать страницу здесь"),
    "q.join_page": ("Join with the page before", "Apvienot ar iepriekšējo lapu",
                    "Объединить с предыдущей страницей"),
    "q.page": ("Page {number}", "{number}. lapa", "Страница {number}"),
    "q.page_title": ("Title of page {number}", "{number}. lapas virsraksts",
                     "Заголовок страницы {number}"),
    "q.scale_id": ("Belongs to the scale", "Pieder skalai", "Относится к шкале"),
    "q.scale_id_hint": ("A short name, e.g. calm", "Īss nosaukums, piem., calm",
                        "Короткое имя, напр. calm"),
    "q.reverse": (
        "Reverse-keyed: a high answer means less of what the scale measures",
        "Apgrieztais: augsta atbilde nozīmē mazāk no tā, ko skala mēra",
        "Обратный пункт: высокий ответ значит меньше того, что измеряет шкала"),
    "q.missing.DK": ("Offer “I do not know”, with this label", "Piedāvāt “Nezinu” ar šo etiķeti",
                     "Предлагать «Не знаю» с этой подписью"),
    "q.missing.PNA": ("Offer “I prefer not to answer”, with this label",
                      "Piedāvāt “Nevēlos atbildēt” ar šo etiķeti",
                      "Предлагать «Не хочу отвечать» с этой подписью"),
    "q.anchor.min": ("Label of the lowest answer", "Zemākās atbildes etiķete",
                     "Подпись самого низкого ответа"),
    "q.anchor.max": ("Label of the highest answer", "Augstākās atbildes etiķete",
                     "Подпись самого высокого ответа"),
    "q.beside": ("Respondent’s view beside", "Respondenta skats līdzās", "Вид респондента рядом"),
    "q.keys": (
        "Keys: Alt+↑ / Alt+↓ previous / next question · Alt+Shift+↑ / ↓ move it",
        "Taustiņi: Alt+↑ / Alt+↓ iepriekšējais / nākamais jautājums · Alt+Shift+↑ / ↓ pārvietot to",
        "Клавиши: Alt+↑ / Alt+↓ предыдущий / следующий вопрос · Alt+Shift+↑ / ↓ переместить его"),
    # D49: the import page in the language of the interface. The importer's own
    # sentences are in import_wording.py.
    "imp.evidence.item_block": ("answers printed after every item",
                                "atbildes, kas iespiestas pēc katra jautājuma",
                                "ответы, напечатанные после каждого пункта"),
    "imp.scale_note.confirmed": ("Shared scale: {labels}. You confirmed it in step 2.",
                                 "Kopīgā skala: {labels}. Jūs to apstiprinājāt 2. solī.",
                                 "Общая шкала: {labels}. Вы подтвердили её на шаге 2."),
    # D50: an item that the source has and the import missed.
    "imp.asides": ("Lines in no form ({count})", "Rindas ārpus formām ({count})",
                   "Строки, не вошедшие в формы ({count})"),
    "impnote.asides": (
        "{count} line(s) that look like items are in no form ({pages}): steps of an instruction, for example, or rows of a table without numbers. Check that no item is among them.",
        "Rindas, kas līdzinās jautājumiem, bet nav nevienā formā ({pages}): {count}. Tie var būt norādījumi vai tabulas rindas bez numuriem. Pārbaudiet, vai starp tām nav kāda jautājuma.",
        "Строки, похожие на пункты, но не вошедшие ни в одну форму ({pages}): {count}. Это могут быть шаги инструкции или строки таблицы без номеров. Проверьте, нет ли среди них пункта.",
    ),
    "imp.gap": ("Item {number} is missing", "Trūkst jautājuma {number}", "Нет пункта {number}"),
    "imp.gap.found": ("The source has there: “{text}”", "Avotā šajā vietā ir: “{text}”",
                      "В источнике на этом месте: «{text}»"),
    "imp.gap.unknown": ("Its number could not be read, or the source leaves it out.",
                        "Tā numuru neizdevās nolasīt, vai arī avotā tā nav.",
                        "Его номер не удалось прочитать, или его нет и в источнике."),
    "imp.status.missing": ("missing: {count}", "trūkst: {count}", "не хватает: {count}"),
    "imp.gap.add_number": ("Add item {number}…", "Pievienot jautājumu {number}…",
                           "Добавить пункт {number}…"),
    "imp.add": ("Add an item…", "Pievienot jautājumu…", "Добавить пункт…"),
    "imp.add.title": ("Add item {number}", "Pievienot jautājumu {number}",
                      "Добавить пункт {number}"),
    "imp.add.title_any": ("Add an item", "Pievienot jautājumu", "Добавить пункт"),
    "imp.add.number": ("Number in the source", "Numurs avotā", "Номер в источнике"),
    "imp.add.place": ("Place in the list", "Vieta sarakstā", "Место в списке"),
    "imp.add.place_hint": (
        "1 to {count}. The source prints no numbers: the items from this place on move down by one.",
        "No 1 līdz {count}. Avotā numuru nav: jautājumi no šīs vietas pārvietojas par vienu uz leju.",
        "От 1 до {count}. В источнике нет номеров: пункты с этого места сдвинутся на один вниз."),
    "imp.add.wording": ("Wording, as the source has it", "Formulējums, kā avotā",
                        "Формулировка, как в источнике"),
    "imp.add.from_source": (
        "This text stands there in the source. Compare it, and correct it if needed.",
        "Šis teksts avotā ir šajā vietā. Salīdziniet to un, ja vajag, izlabojiet.",
        "Этот текст стоит в источнике на этом месте. Сверьте его и, если нужно, исправьте."),
    "imp.add.by_hand": (
        "Find the item in the source, and write it as it stands there.",
        "Atrodiet jautājumu avotā un ierakstiet to, kā tur ir.",
        "Найдите пункт в источнике и впишите его так, как там."),
    "imp.add.answers": ("Answers, as at the items beside it: {answers}",
                        "Atbildes, kā blakus jautājumiem: {answers}",
                        "Ответы, как у соседних пунктов: {answers}"),
    "imp.add.no_answers": (
        "The items beside it are answered in different ways. Set the answers of this one in the "
        "draft.",
        "Blakus jautājumiem ir dažādas atbildes. Šī jautājuma atbildes iestatiet melnrakstā.",
        "У соседних пунктов ответы разные. Ответы этого пункта задайте в черновике."),
    "imp.add.do": ("Add the item", "Pievienot jautājumu", "Добавить пункт"),
    "imp.add.done": ("Item {number} is added. Compare it with the source.",
                     "Jautājums {number} pievienots. Salīdziniet to ar avotu.",
                     "Пункт {number} добавлен. Сверьте его с источником."),
    "imp.add.remove": ("Take this item out", "Izņemt šo jautājumu", "Убрать этот пункт"),
    "imp.add.removed": ("Item {number} is taken out.", "Jautājums {number} izņemts.",
                        "Пункт {number} убран."),
    # D51: a line that was read as an item and is none.
    "imp.drop": ("Not an item", "Tas nav jautājums", "Это не пункт"),
    "imp.drop.tip": (
        "Leave this line out of the questionnaire. It stays in the list, and you can put it back.",
        "Neiekļaut šo rindu anketā. Tā paliek sarakstā, un to var atjaunot.",
        "Не брать эту строку в анкету. Она останется в списке, её можно вернуть."),
    "imp.drop.done": ("Line {number} is left out of the questionnaire. You can put it back in the list.",
                      "Rinda {number} nav iekļauta anketā. Sarakstā to var atjaunot.",
                      "Строка {number} не войдёт в анкету. Её можно вернуть в списке."),
    "imp.drop.row": ("Not an item: {text}", "Nav jautājums: {text}", "Не пункт: {text}"),
    "imp.drop.undo": ("Put back", "Atjaunot", "Вернуть"),
    "imp.drop.undone": ("Item {number} is in the questionnaire again.",
                        "Jautājums {number} atkal ir anketā.", "Пункт {number} снова в анкете."),
    # D53: what the document says about scoring, over the scale.
    "imp.scoring.title": ("What the document says about scoring",
                          "Ko dokuments saka par punktu skaitīšanu",
                          "Что в документе сказано о подсчёте баллов"),
    "imp.scoring.hint": (
        "Nothing of it is applied by itself. Numbers of reverse-keyed items that the program understood stand in the field below, for you to confirm.",
        "Nekas no tā netiek piemērots automātiski. Apgriezti vērtējamo jautājumu numuri, kurus programma saprata, ir laukā zemāk; apstiprināt tos varat tikai jūs.",
        "Само собой ничего из этого не применяется. Номера обратных пунктов, которые программа поняла, стоят в поле ниже; подтвердить их можете только Вы."),
    "imp.scoring.more": ("{count} more lines", "Vēl rindas: {count}", "Ещё строк: {count}"),
    # D53: the edge between two panels.
    "pane.edge": ("Drag to change the width. Double-click for the usual width.",
                  "Velciet, lai mainītu platumu. Dubultklikšķis atjauno parasto platumu.",
                  "Потяните, чтобы изменить ширину. Двойной щелчок вернёт обычную."),
    "q.outline_wider": ("Wider list of questions", "Platāks jautājumu saraksts", "Шире список вопросов"),
    "q.outline_narrower": ("Narrower list of questions", "Šaurāks jautājumu saraksts",
                           "Уже список вопросов"),
    # D53: several questions of a draft at once.
    "q.reversed": ("Reverse-keyed", "Apgrieztais", "Обратный пункт"),
    "q.several": ("Choose several questions", "Atlasīt vairākus jautājumus",
                  "Выбрать несколько вопросов"),
    "q.several.done": ("Done", "Gatavs", "Готово"),
    "q.several.all": ("All shown", "Visi redzamie", "Все показанные"),
    "q.several.actions": ("Chosen: {count}", "Atlasīti: {count}", "Выбрано: {count}"),
    "q.several.title": ("Chosen: {count} of {total}", "Atlasīti: {count} no {total}",
                        "Выбрано: {count} из {total}"),
    "q.several.hint": (
        "Click questions in the list. The search field narrows the list, also by the name of a section; “All shown” then takes what is left.",
        "Klikšķiniet uz jautājumiem sarakstā. Meklēšana sašaurina sarakstu, arī pēc sadaļas nosaukuma; “Visi redzamie” tad atlasa atlikušos.",
        "Щёлкайте вопросы в списке. Поиск сужает список, в том числе по названию раздела; «Все показанные» тогда выберет оставшиеся."),
    "q.several.scale": ("Answer scale", "Atbilžu skala", "Шкала ответов"),
    "q.several.apply": ("Use for the chosen", "Lietot atlasītajiem", "Для выбранных"),
    "q.several.scale_note": (
        "Replaces the codes and labels. Chosen questions with an answer scale: {count}.",
        "Aizstāj kodus un etiķetes. Atlasītie jautājumi ar atbilžu skalu: {count}.",
        "Заменит коды и подписи. Выбранных вопросов со шкалой ответов: {count}."),
    "q.several.others": ("Other kinds stay as they are: {count}.",
                         "Citu veidu jautājumi paliek, kā ir: {count}.",
                         "Вопросы других типов останутся как есть: {count}."),
    "q.several.reverse": ("Scoring", "Punktu skaitīšana", "Подсчёт баллов"),
    "q.several.reverse_on": ("Reverse-keyed", "Apgrieztie", "Обратные"),
    "q.several.reverse_off": ("Not reverse-keyed", "Nav apgrieztie", "Не обратные"),
    "q.several.reverse_now": ("Reverse-keyed among them now: {numbers}.",
                              "Tagad starp tiem apgrieztie: {numbers}.",
                              "Сейчас среди них обратные: {numbers}."),
    "q.several.reverse_none": ("None of them is reverse-keyed now.",
                               "Tagad neviens no tiem nav apgriezts.",
                               "Сейчас среди них нет обратных."),
    "q.several.set": ("Set", "Iestatīt", "Задать"),
    "q.several.page": ("Page", "Lapa", "Страница"),
    "q.several.page_which": ("Move to", "Pārvietot uz", "Перенести на"),
    "q.several.page_new": ("A new page at the end", "Jauna lapa beigās",
                           "Новая страница в конце"),
    "q.several.move": ("Move", "Pārvietot", "Перенести"),
    "q.several.copy": ("Duplicate the chosen", "Dublēt atlasītos", "Дублировать выбранные"),
    "q.several.delete": ("Delete the chosen", "Dzēst atlasītos", "Удалить выбранные"),
    "q.several.scales": ("Scales of this questionnaire", "Šīs anketas skalas",
                         "Шкалы этой анкеты"),
    "q.several.scale_line": ("{name}: questions {items} · reverse-keyed: {reverse}",
                             "{name}: jautājumi {items} · apgrieztie: {reverse}",
                             "{name}: вопросы {items} · обратные: {reverse}"),
    "q.did.scale": ("The answer scale was replaced: {questions}.",
                    "Atbilžu skala aizstāta: {questions}.",
                    "Шкала ответов заменена: {questions}."),
    "q.did.scale_name": ("The scale they belong to was set: {questions}.",
                         "Iestatīta skala, kurai tie pieder: {questions}.",
                         "Принадлежность к шкале задана: {questions}."),
    "q.did.reverse": ("Marked as reverse-keyed: {questions}.",
                      "Atzīmēti kā apgrieztie: {questions}.",
                      "Отмечены как обратные: {questions}."),
    "q.did.straight": ("No longer reverse-keyed: {questions}.",
                       "Vairs nav apgrieztie: {questions}.",
                       "Больше не обратные: {questions}."),
    "q.did.page": ("Moved: {questions}.", "Pārvietoti: {questions}.", "Перенесены: {questions}."),
    "q.did.copy": ("Duplicated: {questions}. The copies are chosen now.",
                   "Dublēti: {questions}. Tagad atlasītas kopijas.",
                   "Скопированы: {questions}. Теперь выбраны копии."),
    "q.did.delete": ("Deleted: {questions}.", "Dzēsti: {questions}.", "Удалены: {questions}."),
    "q.did.nothing": ("Nothing to change: the chosen questions are like that already.",
                      "Nav ko mainīt: atlasītie jautājumi jau ir tādi.",
                      "Менять нечего: выбранные вопросы уже такие."),
    # D53: four steps in one row; the whole sentence of each is its tooltip.
    "imp.steps.source": ("Source", "Avots", "Источник"),
    "imp.steps.scale": ("Scale", "Skala", "Шкала"),
    "imp.steps.no_scale": ("none", "nav", "нет"),
    "imp.steps.items": ("Items", "Jautājumi", "Пункты"),
    "imp.steps.confirm": ("Confirmation", "Apstiprinājums", "Подтверждение"),
    # D53: from what was read to what goes into the questionnaire.
    "imp.status.compared": ("compared: {done} of {total}", "salīdzināti: {done} no {total}",
                            "сверено: {done} из {total}"),
    "imp.notes_done": ("No item has an open note any more. Not compared with the source yet: {count}.",
                       "Nevienam jautājumam vairs nav neizskatītas piezīmes. Vēl nav salīdzināti ar avotu: {count}.",
                       "Пунктов с непросмотренными примечаниями больше нет. Ещё не сверено с источником: {count}."),
    "imp.all_compared": ("Every item is compared with the source.",
                         "Visi jautājumi ir salīdzināti ar avotu.",
                         "Все пункты сверены с источником."),
    "imp.no_notes": ("No item has an open note of the program. Compare the others with the source as well.",
                     "Nevienam jautājumam nav neizskatītas programmas piezīmes. Arī pārējos salīdziniet ar avotu.",
                     "Пунктов с непросмотренными примечаниями программы нет. Остальные тоже сверьте с источником."),
    "imp.ready": ("You have given all the confirmations that are needed. Create the editable draft.",
                  "Visi vajadzīgie apstiprinājumi ir doti. Izveidojiet rediģējamu melnrakstu.",
                  "Все нужные подтверждения даны. Создайте редактируемый черновик."),
    "imp.form.evidence_word": ("Documented in the {evidence}", "Dokumentēts: {evidence}", "Указано: {evidence}"),
    "imp.sum.title": ("What goes into the questionnaire", "Kas nonāks anketā", "Что войдёт в анкету"),
    "imp.sum.read": ("read by the program as items", "programma nolasīja kā jautājumus",
                     "программа прочитала как пункты"),
    "imp.sum.left_out": ("left out by you, because they are no items",
                         "jūs neiekļāvāt, jo tie nav jautājumi",
                         "Вы убрали, потому что это не пункты"),
    "imp.sum.added": ("added by you", "jūs pievienojāt", "Вы добавили"),
    "imp.sum.taken": ("go into the questionnaire", "nonāks anketā", "войдёт в анкету"),
    "imp.sum.compared": ("compared by you with the source, one by one",
                         "jūs salīdzinājāt ar avotu pa vienam", "Вы сверили с источником по одному"),
    "imp.sum.not_compared": ("not compared one by one yet", "vēl nav salīdzināti pa vienam",
                             "ещё не сверены по одному"),
    "imp.sum.to_check": ("of these, with a note of the program", "no tiem ar programmas piezīmi",
                         "из них с примечанием программы"),
    "imp.sum.missing": ("numbers are missing in the sequence", "numuru trūkst secībā",
                        "номеров не хватает по порядку"),
    "imp.sum.absent": ("numbers are not in the source either, as you confirmed",
                       "numuru nav arī avotā, kā apstiprinājāt",
                       "номеров нет и в источнике, как Вы подтвердили"),
    "imp.sum.unnumbered": ("lines like questions without a number, not taken",
                           "rindas, kas līdzīgas jautājumiem bez numura, nav paņemtas",
                           "строк, похожих на вопросы без номера, не взято"),
    "imp.sum.hint": (
        "The notes of the program are hints. An item without a note can be wrong too: only you can compare it with the document.",
        "Programmas piezīmes ir tikai norādes. Kļūda var būt arī jautājumā bez piezīmes: ar dokumentu to varat salīdzināt tikai jūs.",
        "Примечания программы – только подсказки. Ошибка может быть и в пункте без примечания: сверить его с документом можете только Вы."),
    "imp.ends.hint": (
        "An item that is missing at the beginning or at the end leaves no gap in the numbers. Compare the first and the last one with the document:",
        "Ja jautājuma trūkst sākumā vai beigās, numuros nav pārrāvuma. Pirmo un pēdējo jautājumu salīdziniet ar dokumentu:",
        "Если пункт пропущен в начале или в конце, пропуска в номерах не видно. Сверьте с документом первый и последний пункт:"),
    "imp.ends.first": ("First", "Pirmais", "Первый"),
    "imp.ends.last": ("Last", "Pēdējais", "Последний"),
    # A Word document has no pages: its text is shown in parts.
    "imp.word_part": ("Part {page} of {count}", "{page}. daļa no {count}", "Часть {page} из {count}"),
    "imp.word_ref": ("part {part}", "{part}. daļa", "часть {part}"),
    "imp.word_short": ("Word text", "Word teksts", "Текст Word"),
    "imp.word_tip": (
        "The text of the Word document with its list numbers. Its pages look different.",
        "Word dokumenta teksts ar sarakstu numuriem. Dokumenta lappuses izskatās citādi.",
        "Текст документа Word с номерами списков. Страницы документа выглядят иначе."),
    "q.origin.items": (
        "Taken from the document: {taken} (read {read}, left out {left_out}, added {added}). Compared with it one by one: {compared}.",
        "No dokumenta paņemti: {taken} (nolasīti {read}, izslēgti {left_out}, pievienoti {added}). Pa vienam ar to salīdzināti: {compared}.",
        "Из документа взято: {taken} (прочитано {read}, убрано {left_out}, добавлено {added}). По одному с ним сверено: {compared}."),
    "q.origin.now": ("The questionnaire has {count} questions now.", "Tagad anketā jautājumu skaits: {count}.",
                     "Сейчас в анкете вопросов: {count}."),
    # D53: questions that the source prints without a number.
    "imp.plain.found": (
        "Lines that look like questions without a number, and are not in the questionnaire: {count}.",
        "Rindas, kas izskatās pēc jautājumiem bez numura un nav anketā: {count}.",
        "Строк, похожих на вопросы без номера, которых нет в анкете: {count}."),
    "imp.plain.row": ("Not in the questionnaire. Is this a question without a number?",
                      "Nav anketā. Vai tas ir jautājums bez numura?",
                      "Нет в анкете. Это вопрос без номера?"),
    "imp.plain.take": ("Take it", "Ņemt", "Взять"),
    "imp.plain.take_all": ("Take all ({count})", "Ņemt visas ({count})", "Взять все ({count})"),
    "imp.plain.look": ("Show in the list", "Parādīt sarakstā", "Показать в списке"),
    "imp.plain.taken": ("Taken into the list: {count}. Compare each one with the source.",
                        "Paņemti sarakstā: {count}. Salīdziniet katru ar avotu.",
                        "Взято в список: {count}. Сверьте каждый с источником."),
    "imp.asides.add": ("Add as an item…", "Pievienot kā jautājumu…", "Добавить как пункт…"),
    # D52: the parts of a document as one questionnaire.
    "imp.forms_hint": (
        "Separate forms in this document: {count}. Take them together as one questionnaire, or choose one to review.",
        "Atsevišķas formas šajā dokumentā: {count}. Ņemiet tās kopā kā vienu anketu vai izvēlieties vienu pārbaudei.",
        "Отдельных форм в документе: {count}. Возьмите их вместе как одну анкету или выберите одну для проверки."),
    "imp.status.forms": (
        "{count} forms, choose",
        "formas: {count}, izvēlieties",
        "форм: {count}, выберите"),
    "imp.state.choose": (
        "Below, take all parts together or choose one form; nothing is chosen for you.",
        "Zemāk ņemiet visas daļas kopā vai izvēlieties vienu formu; nekas netiek izvēlēts jūsu vietā.",
        "Ниже возьмите все части вместе или выберите одну форму; программа не выбирает за вас."),
    "imp.choose_form_first": (
        "Choose first what to review (step 1).",
        "Vispirms izvēlieties, ko pārbaudīt (1. solis).",
        "Сначала выберите, что проверять (шаг 1)."),
    "impblock.choose_form": (
        "Choose what to review: one form or all parts together (step 1).",
        "Izvēlieties, ko pārbaudīt: vienu formu vai visas daļas kopā (1. solis).",
        "Выберите, что проверять: одну форму или все части вместе (шаг 1)."),
    "imp.counts_forms": (
        "{forms} forms · {total} candidate items · choose what to review",
        "formas: {forms} · kandidātjautājumi: {total} · izvēlieties, ko pārbaudīt",
        "форм: {forms} · пунктов-кандидатов: {total} · выберите, что проверять"),
    "imp.parts.all": ("Take all parts as one questionnaire", "Ņemt visas daļas vienā anketā",
                      "Взять все части в одну анкету"),
    "imp.parts.versions": (
        "Two of the forms have mostly the same statements, as two versions of one instrument do. A study usually takes one of them.",
        "Divās formās apgalvojumi lielākoties sakrīt, kā viena instrumenta divās versijās. Pētījumā parasti ņem vienu no tām.",
        "В двух формах утверждения в основном совпадают, как в двух редакциях одной методики. В исследование обычно берут одну из них."),
    "imp.parts.taken": ("Taken into one questionnaire: {count} parts, {total} questions.",
                        "Vienā anketā: daļas {count}, jautājumi {total}.",
                        "В одной анкете: частей {count}, вопросов {total}."),
    "imp.parts.title": ("Parts of the questionnaire", "Anketas daļas", "Части анкеты"),
    "imp.parts.pages": (
        "Each part becomes a page with its heading. The names of its variables have the number of the page, such as import_p2_q001.",
        "Katra daļa kļūst par lapu ar savu virsrakstu. Tās mainīgo nosaukumos ir lapas numurs, piemēram, import_p2_q001.",
        "Каждая часть станет страницей со своим заголовком. В именах её переменных будет номер страницы, например import_p2_q001."),
    "imp.status.parts": ("{count} parts", "daļas: {count}", "частей: {count}"),
    "imp.part.in": ("In the questionnaire", "Anketā", "В анкете"),
    "imp.part.add": ("Add to the questionnaire", "Pievienot anketai", "Добавить в анкету"),
    "imp.part.out": ("Leave out", "Neņemt", "Не брать"),
    "imp.part.continue": ("Review this part", "Pārbaudīt šo daļu", "Проверить эту часть"),
    "imp.part.open": ("Open", "Atvērt", "Открыть"),
    "imp.part.no_scale": ("no shared scale", "nav kopīgas skalas", "общей шкалы нет"),
    "imp.part.scale_open": ("scale not confirmed", "skala nav apstiprināta",
                            "шкала не подтверждена"),
    "imp.part.scale_done": ("scale confirmed", "skala apstiprināta", "шкала подтверждена"),
    "impblock.too_many": (
        "Together the parts have {count} questions, and a questionnaire can have {most}. Leave a part out (step 1).",
        "Jautājumi visās daļās kopā: {count}, bet anketā var būt ne vairāk kā {most}. Kādu daļu neņemiet (1. solis).",
        "Вопросов во всех частях вместе: {count}, а в анкете может быть не больше {most}. Не берите какую-нибудь часть (шаг 1)."),
    "impblock.too_many_parts": (
        "Parts taken: {count}. A questionnaire can have {most} pages, one for each part. Leave some out (step 1).",
        "Paņemtas daļas: {count}. Anketā var būt ne vairāk kā {most} lapas, katrai daļai viena. Dažas neņemiet (1. solis).",
        "Взято частей: {count}. В анкете может быть не больше {most} страниц, по одной на часть. Уберите лишние (шаг 1)."),
    # Beside its confirmation: a checkbox does not wrap a long label.
    "imp.check_rights_by": (
        "By a licence, with the authors’ permission, or because it is in the public domain.",
        "Ar licenci, ar autoru atļauju vai tāpēc, ka tas ir publiski pieejams.",
        "По лицензии, с разрешения авторов или потому, что она в общественном достоянии."),
    "imp.more_notes": ("More notes about this form ({count})",
                       "Citas piezīmes par šo formu ({count})",
                       "Ещё примечания к этой форме ({count})"),
    "imp.unread.gone": ("the file is no longer there.", "faila tur vairs nav.",
                        "файла там больше нет."),
    "imp.unread.locked": (
        "another program has the file open, or you may not read it.",
        "failu atvērusi cita programma, vai arī jums nav atļauts to lasīt.",
        "файл открыт в другой программе, или у вас нет права его читать."),
    "imp.unread.failed": ("the file could not be opened ({detail}).",
                          "failu neizdevās atvērt ({detail}).",
                          "файл не удалось открыть ({detail})."),
    "imp.unread.damaged": ("the file may be damaged ({detail}).",
                           "fails var būt bojāts ({detail}).",
                           "файл может быть повреждён ({detail})."),
    # D46: a questionnaire as a file, for another SAYVIQ.
    "qfile.open": ("Open a questionnaire file…", "Atvērt anketas failu…", "Открыть файл анкеты…"),
    "qfile.save": ("Save as a questionnaire file…", "Saglabāt kā anketas failu…",
                   "Сохранить как файл анкеты…"),
    "qfile.save_body": (
        "The file holds the questions, their codes and rules, sections, scoring marks and what is "
        "known of the source. It holds no responses, no data, no names of files or people.",
        "Failā ir jautājumi, to kodi un nosacījumi, sadaļas, punktu skaitīšanas atzīmes un "
        "zināmais par avotu. Tajā nav ne atbilžu, ne datu, ne failu vai personu vārdu.",
        "В файле вопросы, их коды и условия, разделы, отметки подсчёта и сведения об источнике. "
        "В нём нет ни ответов, ни данных, ни имён файлов и людей."),
    "qfile.rights_warning": (
        "The wording of many instruments is protected. Being allowed to use one does not mean "
        "being allowed to pass it on. The program cannot check this.",
        "Daudzu instrumentu formulējumi ir aizsargāti. Atļauja instrumentu lietot nav atļauja to "
        "nodot tālāk. Programma to nevar pārbaudīt.",
        "Формулировки многих методик защищены. Право пользоваться методикой не означает права "
        "передавать её. Программа это проверить не может."),
    "qfile.rights": ("May it be passed on?", "Vai to drīkst nodot tālāk?", "Можно ли её передавать?"),
    "qfile.rights.own": ("I wrote these questions myself", "Šos jautājumus rakstīju es",
                         "Эти вопросы написаны мной"),
    "qfile.rights.permission": ("I have permission or a licence to pass them on",
                                "Man ir atļauja vai licence tos nodot tālāk",
                                "Есть разрешение или лицензия на передачу"),
    "qfile.rights.personal": ("Only for my own other computer; not to be passed on",
                              "Tikai manam otram datoram; tālāk nenodot",
                              "Только для моего другого компьютера, без передачи"),
    "qfile.rights_note": ("Whose permission, or which licence", "Kā atļauja vai kāda licence",
                          "Чьё разрешение или какая лицензия"),
    "qfile.language": ("Language of the questions", "Jautājumu valoda", "Язык вопросов"),
    "qfile.language.none": ("Not stated", "Nav norādīta", "Не указан"),
    "qfile.saved": ("Saved the questionnaire to {path}", "Anketa saglabāta: {path}",
                    "Анкета сохранена: {path}"),
    "qfile.read_title": ("Open this questionnaire as a draft?", "Atvērt šo anketu kā melnrakstu?",
                         "Открыть эту анкету как черновик?"),
    "qfile.read_open": ("Open as a draft", "Atvērt kā melnrakstu", "Открыть как черновик"),
    "qfile.read_then": (
        "It opens as a draft beside your others. Published questionnaires and responses on this "
        "computer do not change. Before you publish it, you confirm the wording and codes, the "
        "scoring and the right to use it yourself.",
        "Tā atveras kā melnraksts blakus pārējiem. Šajā datorā publicētās anketas un atbildes "
        "nemainās. Pirms publicēšanas jūs pats apstiprināt formulējumus un kodus, punktu "
        "skaitīšanu un tiesības to lietot.",
        "Она откроется как черновик рядом с другими. Опубликованные анкеты и ответы на этом "
        "компьютере не изменятся. Перед публикацией вы сами подтвердите формулировки и коды, "
        "подсчёт и право на использование."),
    "qfile.what.published": ("Version {version}, published {date}",
                             "{version}. versija, publicēta {date}",
                             "Версия {version}, опубликована {date}"),
    "qfile.what.draft": ("A draft, not published", "Melnraksts, nav publicēts",
                         "Черновик, не опубликован"),
    "qfile.what.parts": ("{questions} · rules: {rules} · pages: {pages} · sections: {sections} · "
                         "scales: {scales} · reverse-scored items: {reverse}",
                         "{questions} · nosacījumi: {rules} · lapas: {pages} · sadaļas: {sections} · "
                         "skalas: {scales} · apgriezti vērtējamie: {reverse}",
                         "{questions} · условия: {rules} · страницы: {pages} · разделы: {sections} · "
                         "шкалы: {scales} · обратные пункты: {reverse}"),
    "qfile.what.source": ("Source, as the sender states it: {name}", "Avots, kā norāda sūtītājs: {name}",
                          "Источник, со слов отправителя: {name}"),
    "qfile.what.made": ("Saved with {program}", "Saglabāts ar {program}", "Сохранено в {program}"),
    "qfile.intact.yes": ("The content is as it was saved.", "Saturs ir tāds, kāds tika saglabāts.",
                         "Содержимое такое же, как при сохранении."),
    "qfile.intact.no": (
        "The file was changed after it was saved, or damaged. Compare every question with its "
        "source.",
        "Fails pēc saglabāšanas ir mainīts vai bojāts. Salīdziniet katru jautājumu ar avotu.",
        "Файл изменён после сохранения или повреждён. Сравните каждый вопрос с источником."),
    "qfile.intact.unknown": (
        "The file does not say whether its content was changed.",
        "Failā nav norādīts, vai saturs ir mainīts.",
        "В файле не указано, менялось ли содержимое."),
    "qfile.rights_said": ("The sender states: {statement}", "Sūtītājs norāda: {statement}",
                          "Отправитель указывает: {statement}"),
    "qfile.rights_unsaid": ("The file does not say whether it may be passed on.",
                            "Failā nav norādīts, vai to drīkst nodot tālāk.",
                            "В файле не указано, можно ли её передавать."),
    "qfile.standing.same": (
        "Version {version} on this computer has the same content.",
        "Šī datora {version}. versijai ir tāds pats saturs.",
        "Версия {version} на этом компьютере имеет то же содержимое."),
    "qfile.standing.other": (
        "On this computer version {version} of this questionnaire has other content. It stays as "
        "it is; if you publish this draft, it becomes version {next}.",
        "Šajā datorā šīs anketas {version}. versijai ir cits saturs. Tā paliek, kāda ir; ja "
        "publicēsiet šo melnrakstu, tas kļūs par {next}. versiju.",
        "На этом компьютере у версии {version} этой анкеты другое содержимое. Она останется как "
        "есть; если опубликовать этот черновик, он станет версией {next}."),
    "qfile.standing.family": (
        "Other versions of this questionnaire are on this computer: {versions}. They stay as they "
        "are; if you publish this draft, it becomes version {next}.",
        "Šajā datorā ir citas šīs anketas versijas: {versions}. Tās paliek, kādas ir; ja "
        "publicēsiet šo melnrakstu, tas kļūs par {next}. versiju.",
        "На этом компьютере есть другие версии этой анкеты: {versions}. Они останутся как есть; "
        "если опубликовать этот черновик, он станет версией {next}."),
    "qfile.left_title": ("This version of the program does not keep:",
                         "Šī programmas versija nesaglabā:", "Эта версия программы не сохранит:"),
    "qfile.left.field": ("the field “{name}”", "lauku “{name}”", "поле «{name}»"),
    "qfile.left.field_of": ("question {number}: the field “{name}”",
                            "{number}. jautājums: lauku “{name}”", "вопрос {number}: поле «{name}»"),
    "qfile.left.question": ("question {number} of the file: its type “{name}” is not known here",
                            "faila {number}. jautājumu: tā veids “{name}” šeit nav zināms",
                            "вопрос {number} из файла: тип «{name}» здесь неизвестен"),
    "qfile.left.rule": ("question {number}: a part of its rule",
                        "{number}. jautājums: daļu no tā nosacījuma",
                        "вопрос {number}: часть его условия"),
    "qfile.left_more": ("and {count} more", "un vēl {count}", "и ещё {count}"),
    "qfile.problems_title": ("To correct before publishing:", "Jāizlabo pirms publicēšanas:",
                             "Исправить перед публикацией:"),
    "qfile.problem": ("question {number}: {text}", "{number}. jautājums: {text}",
                      "вопрос {number}: {text}"),
    "qfile.opened": ("Opened “{title}” as a draft.", "“{title}” atvērta kā melnraksts.",
                     "Анкета «{title}» открыта как черновик."),
    "qfile.confirm_title": ("This questionnaire came from a file. Confirm before publishing:",
                            "Šī anketa ir no faila. Pirms publicēšanas apstipriniet:",
                            "Эта анкета из файла. Перед публикацией подтвердите:"),
    "qfile.confirm.version": (
        "I compared the wording, the answers and their codes with the instrument",
        "Es salīdzināju formulējumus, atbildes un to kodus ar instrumentu",
        "Формулировки, ответы и их коды сверены с методикой"),
    "qfile.confirm.scoring": (
        "I checked which items belong to which scale and which are reverse-scored",
        "Es pārbaudīju, kuri jautājumi pieder kurai skalai un kurus vērtē apgriezti",
        "Проверено, какие пункты относятся к какой шкале и какие обратные"),
    "qfile.confirm.rights": ("I may use this questionnaire in my study",
                             "Es drīkstu lietot šo anketu savā pētījumā",
                             "Мне можно использовать эту анкету в своём исследовании"),
    "qfile.error": ("This file was not opened: {reason}", "Fails netika atvērts: {reason}",
                    "Файл не открыт: {reason}"),
    "qfile.error.size": ("it is larger than {most} MB.", "tas ir lielāks par {most} MB.",
                         "он больше {most} МБ."),
    "qfile.error.json": ("it is not readable as text of this format ({detail}).",
                         "to nevar nolasīt kā šāda formāta tekstu ({detail}).",
                         "его нельзя прочитать как текст этого формата ({detail})."),
    "qfile.error.twice": ("the name “{name}” stands in it twice, so its meaning is not clear.",
                          "nosaukums “{name}” tajā ir divreiz, tāpēc nozīme nav skaidra.",
                          "имя «{name}» стоит в нём дважды, поэтому смысл неясен."),
    "qfile.error.other": ("it is not a questionnaire file of {product}.",
                          "tas nav {product} anketas fails.", "это не файл анкеты {product}."),
    "qfile.error.version_unknown": ("its format version ({version}) is not a version.",
                                    "tā formāta versija ({version}) nav versija.",
                                    "версия его формата ({version}) не является версией."),
    "qfile.error.version_newer": (
        "it was saved in format {version} by a newer program ({program}); this one reads format "
        "{known}. Update the program, or ask for the file in the older format.",
        "to {version}. formātā saglabājusi jaunāka programma ({program}); šī lasa {known}. "
        "formātu. Atjauniniet programmu vai lūdziet failu vecākajā formātā.",
        "он сохранён в формате {version} более новой программой ({program}); эта читает формат "
        "{known}. Обновите программу или попросите файл в старом формате."),
    "qfile.error.shape": ("a part of it has another form than the format says ({part}).",
                          "kādai tā daļai ir cita forma, nekā paredz formāts ({part}).",
                          "часть его имеет не ту форму, что задана форматом ({part})."),
    "qfile.error.empty": ("it has no questions.", "tajā nav jautājumu.", "в нём нет вопросов."),
    "qfile.error.many": ("it has {count} questions; at most {most} are read.",
                         "tajā ir {count} jautājumi; tiek lasīti ne vairāk kā {most}.",
                         "в нём вопросов: {count}; читается не больше {most}."),
    "qfile.error.nothing_known": ("none of its questions has a type that this version knows.",
                                  "nevienam jautājumam nav šai versijai zināma veida.",
                                  "ни у одного вопроса нет типа, известного этой версии."),
    "qcheck.confirm": ("Confirm what is asked about the file it came from.",
                       "Apstipriniet to, kas prasīts par failu, no kura tā nāk.",
                       "Подтвердите то, что спрашивается о файле, из которого она взята."),
    "q.logic.title": ("Who sees which question", "Kas redz kuru jautājumu",
                      "Кто видит какой вопрос"),
    "q.logic.body": (
        "A question without a rule is shown to everyone. A rule looks at the answer to one earlier "
        "question; a question that is not shown has no answer.",
        "Jautājumu bez nosacījuma rāda visiem. Nosacījums skatās uz atbildi vienā agrākā "
        "jautājumā; jautājumam, ko nerāda, nav atbildes.",
        "Вопрос без условия видят все. Условие смотрит на ответ на один более ранний вопрос; у "
        "вопроса, который не показан, нет ответа."),
    "q.logic.none": ("Every question is shown to everyone.", "Visus jautājumus rāda visiem.",
                     "Все вопросы видят все."),
    "q.logic.shown_if": ("is shown only if", "rāda tikai, ja", "показывается, только если"),
    "q.logic.add": ("Add a rule for", "Pievienot nosacījumu jautājumam",
                    "Добавить условие для вопроса"),
    "q.logic.open": ("Open question {number}", "Atvērt {number}. jautājumu",
                     "Открыть вопрос {number}"),
    "q.logic.change": ("Change the rule", "Mainīt nosacījumu", "Изменить условие"),
    "q.logic.done": ("Done", "Gatavs", "Готово"),
    "q.logic.never": (
        "No answer fulfils this rule: nobody would see the question.",
        "Neviena atbilde neizpilda šo nosacījumu: jautājumu neviens neredzētu.",
        "Ни один ответ не выполняет это условие: вопрос никто не увидит."),
    "q.logic.never_after": (
        "Question {number}, on which it depends, is never shown.",
        "{number}. jautājumu, no kura tas atkarīgs, nekad nerāda.",
        "Вопрос {number}, от которого он зависит, никогда не показывается."),
    "q.preview.again": ("Start again", "Sākt no jauna", "Начать заново"),
    "q.preview.note": (
        "A trial: nothing that is answered here is saved.",
        "Izmēģinājums: nekas, kas šeit atbildēts, netiek saglabāts.",
        "Проба: ничего из того, что здесь отвечено, не сохраняется."),
    "q.preview.end": ("The questionnaire ends here.", "Anketa šeit beidzas.",
                      "Здесь анкета заканчивается."),
    "q.responses.body": (
        "Publishing fixes a questionnaire as a version on this computer. Responses are typed in "
        "here, or participants give them back as files. Nothing is online: this program has no "
        "online survey.",
        "Publicēšana nostiprina anketu kā versiju šajā datorā. Atbildes ievada šeit, vai arī "
        "dalībnieki tās atdod kā failus. Nekas nav tiešsaistē: šai programmai nav tiešsaistes "
        "aptaujas.",
        "Публикация закрепляет анкету как версию на этом компьютере. Ответы вносят здесь, или "
        "участники возвращают их файлами. В интернете ничего нет: онлайн-опроса в программе нет."),
    "q.version": ("Version {number}", "{number}. versija", "Версия {number}"),
    "q.version_of": ("Versions of this questionnaire", "Šīs anketas versijas",
                     "Версии этой анкеты"),
    "q.version_none": (
        "This questionnaire is not published yet. Publish it to collect responses.",
        "Šī anketa vēl nav publicēta. Publicējiet to, lai vāktu atbildes.",
        "Эта анкета ещё не опубликована. Опубликуйте её, чтобы собирать ответы."),
    "q.published_on": ("published {date}", "publicēta {date}", "опубликована {date}"),
    "q.new_version": ("Make a new version", "Veidot jaunu versiju", "Создать новую версию"),
    "q.new_version_tip": (
        "Opens a draft with the same questions. The published version and its responses stay as "
        "they are.",
        "Atver melnrakstu ar tiem pašiem jautājumiem. Publicētā versija un tās atbildes paliek, "
        "kādas ir.",
        "Открывает черновик с теми же вопросами. Опубликованная версия и её ответы останутся "
        "как есть."),
    # A version from before D56B.2, when nobody asked how its answers look.
    "q.alike": (
        "In question {number} the answers {first} and {second} look the same to a reader: “{label}”. "
        "What people chose is stored and counted separately, but they could not tell these answers "
        "apart. Make a new version and give them different words.",
        "{number}. jautājumā atbildes {first} un {second} lasītājam izskatās vienādi: “{label}”. Cilvēku "
        "izvēles glabā un skaita atsevišķi, taču viņi šīs atbildes nevarēja atšķirt. Izveidojiet "
        "jaunu versiju un dodiet tām dažādus vārdus.",
        "В вопросе {number} ответы {first} и {second} выглядят одинаково: «{label}». Выбор людей "
        "хранится и считается раздельно, но различить эти ответы они не могли. Создайте новую версию "
        "и дайте им разные слова."),
    # What a questionnaire still needs (questionnaire_logic.problems).
    "qcheck.title_short": ("The title needs at least {least} characters.",
                           "Nosaukumā jābūt vismaz {least} rakstzīmēm.",
                           "В названии должно быть не меньше {least} знаков."),
    "qcheck.title_long": ("The title has {count} characters; at most {most} are possible.",
                          "Nosaukumā rakstzīmju: {count}; iespējams ne vairāk kā {most}.",
                          "В названии знаков: {count}; возможно не больше {most}."),
    "qcheck.description_long": (
        "The information has {count} characters; at most {most} are possible.",
        "Informācijā rakstzīmju: {count}; iespējams ne vairāk kā {most}.",
        "В информации знаков: {count}; возможно не больше {most}."),
    "qcheck.none": ("There is no question yet.", "Jautājumu vēl nav.", "Вопросов пока нет."),
    "qcheck.many": ("There are {count} questions; at most {most} are possible.",
                    "Jautājumu: {count}; iespējams ne vairāk kā {most}.",
                    "Вопросов: {count}; возможно не больше {most}."),
    "qcheck.page_order": ("The pages must follow one another, from page 1.",
                          "Lapām jāseko citai pēc citas, sākot ar 1.",
                          "Страницы должны идти подряд, начиная с первой."),
    "qcheck.key": (
        "The variable name “{key}” cannot be used: begin with a letter A–Z, then letters, digits "
        "and _.",
        "Mainīgā nosaukumu “{key}” nevar lietot: sāciet ar burtu A–Z, tad burti, cipari un _.",
        "Имя переменной «{key}» не подходит: начните с буквы A–Z, дальше буквы, цифры и _."),
    "qcheck.key_taken": ("Another question has the variable name “{key}” already.",
                         "Mainīgā nosaukums “{key}” jau ir citam jautājumam.",
                         "Имя переменной «{key}» уже есть у другого вопроса."),
    "qcheck.prompt_short": ("Write the question.", "Ierakstiet jautājumu.", "Напишите вопрос."),
    "qcheck.prompt_long": ("The question has {count} characters; at most {most} are possible.",
                           "Jautājumā rakstzīmju: {count}; iespējams ne vairāk kā {most}.",
                           "В вопросе знаков: {count}; возможно не больше {most}."),
    "qcheck.kind": ("Choose the answer type (now: {kind}).", "Izvēlieties atbildes veidu (tagad: "
                    "{kind}).", "Выберите тип ответа (сейчас: {kind})."),
    "qcheck.options_count": (
        "A question has {least} to {most} choices; here there are {count}.",
        "Jautājumam ir no {least} līdz {most} izvēlēm; šeit to ir {count}.",
        "У вопроса от {least} до {most} вариантов; здесь их {count}."),
    "qcheck.option_empty": ("One choice is empty.", "Viena izvēle ir tukša.",
                            "Один вариант пустой."),
    "qcheck.option_long": ("The choice “{option}…” is longer than {most} characters.",
                           "Izvēle “{option}…” ir garāka par {most} rakstzīmēm.",
                           "Вариант «{option}…» длиннее {most} знаков."),
    "qcheck.option_twice": ("The choice “{option}” is there twice.", "Izvēle “{option}” ir divreiz.",
                            "Вариант «{option}» повторяется."),
    "qcheck.options_alike": (
        "Choices {first} and {second} look the same to a reader: “{label}”. They differ only in {reason}.",
        "{first}. un {second}. izvēle lasītājam izskatās vienādi: “{label}”. Tās atšķiras tikai ar "
        "{reason}.",
        "Варианты {first} и {second} читатель не различит: «{label}». Разница только {reason}."),
    "qcheck.labels_alike": (
        "The answers {first} and {second} look the same to a reader: “{label}”. They differ only in "
        "{reason}.",
        "Atbildes {first} un {second} lasītājam izskatās vienādi: “{label}”. Tās atšķiras tikai ar "
        "{reason}.",
        "Ответы {first} и {second} читатель не различит: «{label}». Разница только {reason}."),
    # In what they differ, inside the two sentences above.
    "qcheck.alike.spaces": ("their spaces", "atstarpēm", "в пробелах"),
    "qcheck.alike.composed": ("how an accented letter is stored", "to, kā glabāts burts ar zīmi",
                              "в том, как записана буква со знаком"),
    "qcheck.alike.invisible": ("signs that are not shown", "zīmēm, kuras nav redzamas",
                               "в знаках, которых не видно"),
    "qcheck.alike.signs": ("the form of a dash, a quotation mark or dots",
                           "domuzīmes, pēdiņu vai punktu veidu",
                           "в виде тире, кавычек или многоточия"),
    "qcheck.alike.letters": ("letters of another alphabet", "cita alfabēta burtiem",
                             "в буквах другого алфавита"),
    "qcheck.alike.several": ("spaces, letters or signs that are hard to see",
                             "grūti pamanāmām atstarpēm, burtiem vai zīmēm",
                             "в малозаметных пробелах, буквах или знаках"),
    "qcheck.alike.same": ("their code: the words are the same", "kodu: vārdi ir vieni un tie paši",
                          "в коде: слова одни и те же"),
    "qcheck.options_extra": ("This answer type has no choices.", "Šim atbildes veidam nav izvēļu.",
                             "У этого типа ответа нет вариантов."),
    "qcheck.none_option": ("“{option}” must be one of the choices.",
                           "“{option}” jābūt starp izvēlēm.", "«{option}» должно быть среди вариантов."),
    "qcheck.consent_required": ("A consent must be required.", "Piekrišanai jābūt obligātai.",
                                "Согласие должно быть обязательным."),
    "qcheck.consent_rule": ("A consent is asked of everyone; it cannot have a rule.",
                            "Piekrišanu jautā visiem; tai nevar būt nosacījuma.",
                            "Согласие спрашивают у всех; условия у него быть не может."),
    "qcheck.section_long": ("The name of the section is longer than {most} characters.",
                            "Sadaļas nosaukums ir garāks par {most} rakstzīmēm.",
                            "Название раздела длиннее {most} знаков."),
    "qcheck.page_title_long": ("The title of the page is longer than {most} characters.",
                               "Lapas virsraksts ir garāks par {most} rakstzīmēm.",
                               "Заголовок страницы длиннее {most} знаков."),
    "qcheck.page_title_differs": ("Page {page} has the title “{title}” already.",
                                  "{page}. lapai jau ir virsraksts “{title}”.",
                                  "У страницы {page} уже есть заголовок «{title}»."),
    "qcheck.scale_id": (
        "The scale name “{name}” cannot be used: begin with a letter A–Z, then letters, digits and "
        "_.",
        "Skalas nosaukumu “{name}” nevar lietot: sāciet ar burtu A–Z, tad burti, cipari un _.",
        "Имя шкалы «{name}» не подходит: начните с буквы A–Z, дальше буквы, цифры и _."),
    "qcheck.reverse_kind": ("Only a rating can be reverse-keyed.",
                            "Apgriezts var būt tikai vērtējums.",
                            "Обратным может быть только вопрос с оценкой."),
    "qcheck.reverse_scale": ("Say to which scale the reverse-keyed item belongs.",
                             "Norādiet, kurai skalai apgrieztais jautājums pieder.",
                             "Укажите, к какой шкале относится обратный пункт."),
    "qcheck.labels_extra": ("This answer type has no codes with labels.",
                            "Šim atbildes veidam nav kodu ar etiķetēm.",
                            "У этого типа ответа нет кодов с подписями."),
    "qcheck.codes_count": ("A scale of your own has {least} to {most} codes; here there are {count}.",
                           "Savai skalai ir no {least} līdz {most} kodiem; šeit to ir {count}.",
                           "У своей шкалы от {least} до {most} кодов; здесь их {count}."),
    "qcheck.code": ("The code “{code}” must be a whole number from −100 to 100.",
                    "Kodam “{code}” jābūt veselam skaitlim no −100 līdz 100.",
                    "Код «{code}» должен быть целым числом от −100 до 100."),
    "qcheck.labels_missing": ("Give each of the {count} answers a label, or none of them.",
                              "Dodiet etiķeti katrai no {count} atbildēm vai nevienai.",
                              "Дайте подпись каждому из {count} ответов или ни одному."),
    "qcheck.label": ("The answer {code} needs a label of 1 to {most} characters.",
                     "Atbildei {code} vajag etiķeti ar 1–{most} rakstzīmēm.",
                     "Ответу {code} нужна подпись от 1 до {most} знаков."),
    "qcheck.labels_same": ("Two answers have the label “{label}”.",
                           "Divām atbildēm ir etiķete “{label}”.", "У двух ответов подпись «{label}»."),
    "qcheck.missing_options": (
        "“I do not know” and “I prefer not to answer” need labels that differ, up to 100 "
        "characters.",
        "“Nezinu” un “Nevēlos atbildēt” vajag dažādas etiķetes, ne garākas par 100 rakstzīmēm.",
        "Для «Не знаю» и «Не хочу отвечать» нужны разные подписи, не длиннее 100 знаков."),
    "qcheck.missing_key": ("Rename the question “{key}”: the program needs this name itself.",
                           "Pārdēvējiet jautājumu “{key}”: šis nosaukums vajadzīgs programmai.",
                           "Переименуйте вопрос «{key}»: это имя нужно самой программе."),
    "qcheck.anchor_long": ("The label of the lowest or the highest answer is longer than {most} "
                           "characters.",
                           "Zemākās vai augstākās atbildes etiķete ir garāka par {most} rakstzīmēm.",
                           "Подпись самого низкого или самого высокого ответа длиннее {most} "
                           "знаков."),
    "qcheck.rule": ("The rule cannot be read. Set it again.", "Nosacījumu nevar nolasīt. Iestatiet "
                    "to vēlreiz.", "Условие не читается. Задайте его заново."),
    "qcheck.rule_parent": (
        "The rule is about “{question}”, which is not among the questions before this one.",
        "Nosacījums ir par “{question}”, kura nav starp jautājumiem pirms šī.",
        "Условие — о «{question}», которого нет среди вопросов перед этим."),
    "qcheck.rule_kind": (
        "A rule needs a question with a choice or a number; “{question}” has none.",
        "Nosacījumam vajag jautājumu ar izvēli vai skaitli; “{question}” tāds nav.",
        "Условию нужен вопрос с выбором или числом; «{question}» не такой."),
    "qcheck.rule_operator": ("For a choice only = and ≠ are possible.",
                             "Izvēlei iespējams tikai = un ≠.", "Для выбора возможны только = и ≠."),
    "qcheck.rule_value": ("The rule needs an answer that the question has (now: “{value}”).",
                          "Nosacījumam vajag atbildi, kāda jautājumam ir (tagad: “{value}”).",
                          "Условию нужен ответ, который есть у вопроса (сейчас: «{value}»)."),
    "q.none_option": (
        "“None of these”, if the question offers it",
        "“Nekas no minētā”, ja jautājumā tāda atbilde ir",
        "«Ничего из этого», если такой ответ есть"),
    "q.none_hint": ("e.g. None of these", "piem., Nekas no minētā", "напр. Ничего из этого"),
    "q.none_body": (
        "Choosing it clears the other answers. Without it, a person who ticks nothing counts as "
        "“no answer”: nobody can tell whether nothing applies or the question was skipped.",
        "Ja to izvēlas, pārējās atbildes tiek noņemtas. Bez tās cilvēks, kas neko neatzīmē, tiek "
        "skaitīts kā “nav atbildes”: nevar zināt, vai nekas neder vai jautājums izlaists.",
        "Если его выбрать, остальные ответы снимаются. Без него человек, который ничего не "
        "отметил, считается как «нет ответа»: нельзя узнать, ничего не подошло или вопрос "
        "пропущен."),
    "q.template.students": (
        "Students / several answers",
        "Studenti / vairākas atbildes",
        "Студенты / несколько ответов"),
    "sample.students": (
        "Students · several answers, from a questionnaire",
        "Studenti · vairākas atbildes, no anketas",
        "Студенты · несколько ответов, из анкеты"),
    "sample.volunteering": (
        "Volunteering · several answers, SPSS file",
        "Brīvprātīgais darbs · vairākas atbildes, SPSS fails",
        "Волонтёрство · несколько ответов, файл SPSS"),
    "sample.customers": (
        "Customers · several answers in one cell",
        "Klienti · vairākas atbildes vienā šūnā",
        "Клиенты · несколько ответов в одной ячейке"),
    "answers.columns_now": ("Columns: {names}", "Kolonnas: {names}", "Столбцы: {names}"),
    "answers.columns_change": ("Change the columns", "Mainīt kolonnas", "Изменить столбцы"),
    "answers.columns_done": (
        "Hide the list of columns",
        "Paslēpt kolonnu sarakstu",
        "Скрыть список столбцов"),
    "answers.asked.many": (
        "Many rows have no answer. If the question was for some people only, choose the column "
        "that tells who they are.",
        "Daudzās rindās nav atbildes. Ja jautājums bija tikai daļai cilvēku, izvēlieties "
        "kolonnu, kas parāda, kuriem.",
        "Во многих строках нет ответа. Если вопрос задавали не всем, выберите столбец, по "
        "которому видно кому."),
    "vars.role.asked": ("who was asked", "kam jautāts", "кому задавали вопрос"),
    "answers.need.asked": (
        "Choose who was asked: at least one code of “{name}”.",
        "Izvēlieties, kam jautāts: vismaz vienu “{name}” kodu.",
        "Выберите, кому задавали вопрос: хотя бы один код «{name}»."),
    "why.part_of_question": (
        "This column is one answer of the question “{question}”. To count all its answers "
        "together, open “Questions with several answers” under All methods.",
        "Šī kolonna ir viena no atbildēm uz jautājumu “{question}”. Lai saskaitītu visas "
        "atbildes kopā, sadaļā “Visas metodes” atveriet “Jautājumi ar vairākām atbildēm”.",
        "Этот столбец — один из ответов на вопрос «{question}». Чтобы посчитать все ответы "
        "вместе, откройте «Вопросы с несколькими ответами» в разделе «Все методы»."),
    "answers.rule.nothing": (
        "“not selected” everywhere",
        "visur “nav izvēlēta”",
        "везде «не выбран»"),
    "answers.rule.empty": ("no code at all", "neviena koda", "ни одного кода"),
    "answers.rule.partial": (
        "a code for some answers only",
        "kods tikai dažām atbildēm",
        "код только у части ответов"),
    "answers.need.name": (
        "Give it a short name: Latin letters, digits and _, first a letter.",
        "Dodiet īsu nosaukumu: latīņu burti, cipari un _, vispirms burts.",
        "Дайте короткое имя: латинские буквы, цифры и _, первой буква."),
    "answers.need.taken": (
        "Another question has the short name {name} already.",
        "Īsais nosaukums {name} jau ir citam jautājumam.",
        "Короткое имя {name} уже есть у другого вопроса."),
    "answers.need.label": ("Write the question.", "Ierakstiet jautājumu.", "Впишите вопрос."),
    "answers.need.columns": (
        "Choose at least two columns.",
        "Izvēlieties vismaz divas kolonnas.",
        "Выберите хотя бы два столбца."),
    "answers.need.fewer": (
        "A question can have at most {count} columns and answers.",
        "Jautājumam var būt ne vairāk par {count} kolonnām un atbildēm.",
        "У вопроса может быть не больше {count} столбцов и ответов."),
    "answers.need.present": (
        "Not in this table: {names}.",
        "Šajā tabulā nav: {names}.",
        "Нет в этой таблице: {names}."),
    "answers.need.selected": (
        "Say which code means “selected”.",
        "Norādiet, kurš kods nozīmē “izvēlēta”.",
        "Укажите, какой код значит «выбран»."),
    "answers.need.two_codes": (
        "The code {code} cannot mean two things.",
        "Kods {code} nevar nozīmēt divas lietas.",
        "Код {code} не может значить две вещи."),
    "answers.need.answers": (
        "There is no answer to count.",
        "Nav nevienas atbildes, ko skaitīt.",
        "Нет ни одного ответа, который можно посчитать."),
    "answers.need.labels": (
        "Give every answer a label.",
        "Katrai atbildei ierakstiet etiķeti.",
        "Дайте подпись каждому ответу."),
    "answers.need.distinct": (
        "Two answers have the label “{label}”.",
        "Divām atbildēm ir etiķete “{label}”.",
        "У двух ответов подпись «{label}»."),
    "answers.need.codes": (
        "Codes that the question does not know: {codes}. Say what they mean, or correct the data.",
        "Kodi, ko jautājums nepazīst: {codes}. Norādiet, ko tie nozīmē, vai izlabojiet datus.",
        "Коды, которых вопрос не знает: {codes}. Укажите, что они значат, или исправьте данные."),
    "role.answer_columns": ("Columns of the question", "Jautājuma kolonnas", "Столбцы вопроса"),
    "role.asked": ("Who was asked", "Kam jautāts", "Кому задавали вопрос"),
    "role.by_groups": ("Also for each group of (optional)", "Arī katrai grupai pēc (pēc izvēles)",
                       "Также для каждой группы по (по желанию)"),
    "answers.by_groups": ("Also for each group of", "Arī katrai grupai pēc",
                          "Также для каждой группы по"),
    "answers.by_groups.none": ("(no groups)", "(bez grupām)", "(без групп)"),
    "answers.by_groups.hint": (
        "To describe groups side by side, confirm the level of a grouping variable on Variables.",
        "Lai aprakstītu grupas līdzās, skatā Mainīgie apstipriniet grupu mainīgā mērījumu līmeni.",
        "Чтобы описать группы рядом, подтвердите уровень группирующей переменной на вкладке "
        "«Переменные»."),
    "answers.need.groups": (
        "“{name}” has {count} different values. Choose a variable with at most {most} groups.",
        "Mainīgajam “{name}” ir dažādas vērtības: {count}. Izvēlieties mainīgo, kurā grupu nav "
        "vairāk par {most}.",
        "У «{name}» разных значений: {count}. Выберите переменную, в которой групп не больше "
        "{most}."),
    "task.title_answers": ("Answers: {label}", "Atbildes: {label}", "Ответы: {label}"),
    "task.title_answers_by": ("Answers: {label} · by {group}", "Atbildes: {label} · pēc {group}",
                              "Ответы: {label} · по {group}"),
    "export.change.sets_left_out": (
        "Questions with several answers that an SPSS file cannot hold as a set, or that you have "
        "not confirmed: {names}. Their columns are in the file.",
        "Jautājumi ar vairākām atbildēm, ko SPSS fails nevar glabāt kā kopu vai ko neesat "
        "apstiprinājis: {names}. To kolonnas failā ir.",
        "Вопросы с несколькими ответами, которые файл SPSS не может хранить как набор или "
        "которые вы не подтвердили: {names}. Их столбцы в файле есть."),
    "export.change.set_rules": (
        "Of a question with several answers ({names}) an SPSS file holds the columns, the "
        "question and the code for “selected”. What an empty row means and who was asked is only "
        "in the codebook.",
        "No jautājuma ar vairākām atbildēm ({names}) SPSS fails glabā kolonnas, jautājumu un "
        "kodu “izvēlēta”. Ko nozīmē tukša rinda un kam jautāts, ir tikai kodu grāmatā.",
        "О вопросе с несколькими ответами ({names}) файл SPSS хранит столбцы, вопрос и код "
        "«выбран». Что значит пустая строка и кому задавали вопрос, есть только в кодовой книге."),
    "home.start": ("Other ways to start", "Citi veidi, kā sākt", "Другие способы начать"),
    # SAI Phase 3 (D14): the views of the Data page. "Prepare" is the name
    # the messages already use ("Recode it in Data → Prepare first").
    "data.view.variables": ("Variables", "Mainīgie", "Переменные"),
    "data.view.scales": ("Scales", "Skalas", "Шкалы"),
    "data.view.preview": ("Preview", "Priekšskatījums", "Предпросмотр"),
    "data.view.prepare": ("Prepare", "Sagatavošana", "Подготовка"),
    "data.view.export": ("Export", "Eksports", "Экспорт"),
    # SAI Phase 3 (D15): the project page asks for the research question
    # once. Q1 is the project's question, so "Objectives" no longer asks for
    # research questions too, and the study's description is one section.
    # The "kept in the project when you leave the field" wording is that of
    # the reviewed project.question_body.
    "plan.objectives": ("Objectives", "Mērķi", "Цели исследования"),
    "plan.details": ("Study details", "Pētījuma apraksts", "Описание исследования"),
    "plan.details_written": ("{count} of {total} written", "Aizpildīti lauki: {count} no {total}",
                             "Заполнено полей: {count} из {total}"),
    "plan.q.from_project": (
        "Q1 is the project's research question, kept in the project when you leave the field. "
        "Choose its kind to use it in the plan; it is saved with the next plan version.",
        "Q1 ir projekta pētījuma jautājums; tas saglabājas projektā, kad pametat lauku. "
        "Izvēlieties tā veidu, lai to izmantotu plānā; tas tiks saglabāts ar nākamo plāna versiju.",
        "Q1 — исследовательский вопрос проекта; он сохраняется в проекте, когда вы покидаете "
        "поле. Выберите его тип, чтобы использовать его в плане; он сохранится со следующей "
        "версией плана."),
    "plan.q.linked": (
        "Q1 is the project's research question, kept in the project when you leave the field.",
        "Q1 ir projekta pētījuma jautājums; tas saglabājas projektā, kad pametat lauku.",
        "Q1 — исследовательский вопрос проекта; он сохраняется в проекте, когда вы покидаете "
        "поле."),
    # Phase 4 (D17): the presentation level, the command palette, and the
    # Analyze page's way of choosing a method (renamed so that "Guided" means
    # the level only).
    "presentation.guided": ("Guided", "Ar norādēm", "С подсказками"),
    "presentation.standard": ("Standard", "Standarta", "Стандартный"),
    "presentation.expert": ("Expert", "Eksperta", "Экспертный"),
    "presentation.guided.body": (
        "A result opens with its interpretation in plain words; a method's options are folded "
        "under the values in use.",
        "Rezultāts atveras ar interpretāciju vienkāršos vārdos; metodes iestatījumi ir sakļauti "
        "zem izmantotajām vērtībām.",
        "Результат открывается с интерпретацией простыми словами; параметры метода свёрнуты под "
        "используемыми значениями."),
    "presentation.standard.body": (
        "A result opens at its summary; a method's options are shown in full.",
        "Rezultāts atveras pie kopsavilkuma; metodes iestatījumi redzami pilnībā.",
        "Результат открывается на сводке; параметры метода показаны полностью."),
    "presentation.expert.body": (
        "A result opens at its tables, long tables open, with the technical interpretation.",
        "Rezultāts atveras pie tabulām, garās tabulas ir atvērtas, interpretācija ir tehniska.",
        "Результат открывается на таблицах, длинные таблицы раскрыты, интерпретация "
        "техническая."),
    "presentation.name": ("Presentation: {level}", "Režīms: {level}", "Режим: {level}"),
    "presentation.changed": (
        "Presentation: {level}. The project, data, analyses and results are unchanged; nothing "
        "was calculated again.",
        "Režīms: {level}. Projekts, dati, analīzes un rezultāti nav mainīti; nekas netika "
        "aprēķināts no jauna.",
        "Режим: {level}. Проект, данные, анализы и результаты не изменились; ничего не "
        "пересчитано."),
    "palette.title": ("Commands", "Komandas", "Команды"),
    "palette.field": ("Type a page, view, result or setting",
                      "Ierakstiet lapu, skatu, rezultātu vai iestatījumu",
                      "Введите страницу, вид, результат или настройку"),
    "palette.keys": ("↑ ↓ choose · Enter open · Esc close",
                     "↑ ↓ izvēlēties · Enter atvērt · Esc aizvērt",
                     "↑ ↓ выбрать · Enter открыть · Esc закрыть"),
    "palette.none": ("Nothing matches “{query}”.", "Nekas neatbilst “{query}”.",
                     "Ничего не найдено по запросу «{query}»."),
    "palette.group.page": ("Page", "Lapa", "Страница"),
    "palette.group.view": ("View", "Skats", "Вид"),
    "palette.group.result": ("Result", "Rezultāts", "Результат"),
    "palette.group.setting": ("Setting", "Iestatījums", "Настройка"),
    "palette.data_view": ("Data: {view}", "Dati: {view}", "Данные: {view}"),
    "palette.language": ("Interface language: {name}", "Saskarnes valoda: {name}",
                         "Язык интерфейса: {name}"),
    "sc.palette": ("Commands: pages, views, results and settings",
                   "Komandas: lapas, skati, rezultāti un iestatījumi",
                   "Команды: страницы, виды, результаты и настройки"),
    "sc.presentation": ("Guided, Standard or Expert presentation",
                        "Režīms: ar norādēm, standarta vai eksperta",
                        "Режим: с подсказками, стандартный или экспертный"),
    "analyze.mode.guided": ("By question", "Pēc jautājuma", "По вопросу"),
    "form.options_fold": ("Methodological options", "Metodes iestatījumi", "Параметры метода"),
    # Phase 5 (D18): the trace from a hypothesis to the report (Project page).
    "trace.label": ("From H{h} to the report", "No H{h} līdz atskaitei", "От H{h} до отчёта"),
    "trace.variables": ("Variables: {names}", "Mainīgie: {names}", "Переменные: {names}"),
    "trace.more": ("and {count} more", "un vēl {count}", "и ещё {count}"),
    "trace.no_variables": ("Variables not chosen", "Mainīgie nav izvēlēti",
                           "Переменные не выбраны"),
    "trace.analysis": ("Analysis: {title}", "Analīze: {title}", "Анализ: {title}"),
    "trace.no_result": ("Not run yet", "Vēl nav palaista", "Ещё не выполнен"),
    "trace.result": ("Result {number}", "Rezultāts {number}", "Результат {number}"),
    "trace.result_stale": ("Result {number} needs attention",
                           "Rezultātam {number} jāpievērš uzmanība",
                           "Результат {number} требует внимания"),
    "trace.in_report": ("In the report", "Iekļauts atskaitē", "В отчёте"),
    "trace.not_in_report": ("Not in the report yet", "Vēl nav atskaitē", "Ещё не в отчёте"),
    # Phase 5 (D19): a supervisor's review of a project package (Home, the palette).
    "nav.review": ("Supervisor review", "Vadītāja recenzija", "Рецензия руководителя"),
    "review.start": ("Review a package…", "Recenzēt pakotni…", "Рецензировать пакет…"),
    "review.body": (
        "Open a student's project package (.sra) to read its plan and results and comment on "
        "them. The package is only read: it stays byte-for-byte unchanged and is not added to "
        "your projects. The comments are saved in a separate file next to it, which you send "
        "back.",
        "Atveriet studenta projekta pakotni (.sra), lai izlasītu tās plānu un rezultātus un "
        "tos komentētu. Pakotne tiek tikai lasīta: tā paliek nemainīta līdz pēdējam baitam un "
        "netiek pievienota jūsu projektiem. Komentāri tiek saglabāti atsevišķā failā blakus "
        "tai, un šo failu jūs nosūtāt atpakaļ.",
        "Откройте пакет проекта студента (.sra), чтобы прочитать его план и результаты и "
        "прокомментировать их. Пакет только читается: он остаётся неизменным до последнего "
        "байта и не добавляется в ваши проекты. Комментарии сохраняются в отдельном файле "
        "рядом с ним, и этот файл вы отправляете обратно."),
    "review.open": ("Open package…", "Atvērt pakotni…", "Открыть пакет…"),
    "review.desktop_only": (
        "A review is written in the desktop program: the comments are saved in a file next "
        "to the package.",
        "Recenziju raksta darbvirsmas programmā: komentāri tiek saglabāti failā blakus "
        "pakotnei.",
        "Рецензия пишется в настольной программе: комментарии сохраняются в файле рядом с "
        "пакетом."),
    "review.open_failed": ("The package could not be opened for review: {error}",
                           "Pakotni neizdevās atvērt recenzēšanai: {error}",
                           "Не удалось открыть пакет для рецензии: {error}"),
    "review.file": ("File", "Fails", "Файл"),
    "review.exported": ("Exported", "Eksportēts", "Экспортирован"),
    "review.saved_in": ("Comments saved in", "Komentāri tiek saglabāti", "Комментарии сохраняются в"),
    "review.none": ("No comments yet. They will be saved in {name}; the package is not changed.",
                    "Komentāru vēl nav. Tie tiks saglabāti failā {name}; pakotne netiek mainīta.",
                    "Комментариев пока нет. Они будут сохранены в {name}; пакет не изменяется."),
    "review.verified": (
        "Verified unchanged since the review was written: the package's SHA-256 is the one "
        "every comment names.",
        "Pārbaudīts, ka nav mainīts kopš recenzijas rakstīšanas: pakotnes SHA-256 ir tas, ko "
        "norāda katrs komentārs.",
        "Проверено: не изменён с момента написания рецензии — SHA-256 пакета тот же, что "
        "указан в каждом комментарии."),
    "review.other_version": (
        "Comments written for another version of this package: {count}. Its SHA-256 differs "
        "from the one they name, so what they say may no longer apply.",
        "Komentāri, kas rakstīti citai šīs pakotnes versijai: {count}. Tās SHA-256 atšķiras "
        "no tajos norādītā, tāpēc teiktais var vairs neattiekties.",
        "Комментарии, написанные к другой версии этого пакета: {count}. Его SHA-256 "
        "отличается от указанного в них, поэтому сказанное может уже не относиться к нему."),
    "review.sha_note": (
        "A SHA-256 shows whether the content differs. It does not prove who made a file, and "
        "neither file is signed.",
        "SHA-256 parāda, vai saturs atšķiras. Tas nepierāda, kas failu izveidoja, un neviens "
        "no failiem nav parakstīts.",
        "SHA-256 показывает, отличается ли содержимое. Он не доказывает, кто создал файл, и "
        "ни один из файлов не подписан."),
    "review.state.unreadable": (
        "The review file {name} could not be read ({detail}). It was left unchanged; no "
        "comment can be added until it is moved or renamed.",
        "Recenzijas failu {name} neizdevās nolasīt ({detail}). Tas atstāts nemainīts; "
        "komentārus nevar pievienot, kamēr tas nav pārvietots vai pārdēvēts.",
        "Не удалось прочитать файл рецензии {name} ({detail}). Он оставлен без изменений; "
        "комментарии нельзя добавить, пока он не перемещён или не переименован."),
    "review.state.newer": (
        "The review file {name} was written by a newer version of {product}. It was left "
        "unchanged; add comments with that version.",
        "Recenzijas failu {name} ir rakstījusi jaunāka {product} versija. Tas atstāts "
        "nemainīts; pievienojiet komentārus ar šo versiju.",
        "Файл рецензии {name} записан более новой версией {product}. Он оставлен без "
        "изменений; добавляйте комментарии в той версии."),
    "review.state.other_project": (
        "The review file {name} belongs to another project. It was left unchanged; no comment "
        "can be added until it is moved or renamed.",
        "Recenzijas fails {name} pieder citam projektam. Tas atstāts nemainīts; komentārus "
        "nevar pievienot, kamēr tas nav pārvietots vai pārdēvēts.",
        "Файл рецензии {name} относится к другому проекту. Он оставлен без изменений; "
        "комментарии нельзя добавить, пока он не перемещён или не переименован."),
    "review.author": ("Your name", "Jūsu vārds", "Ваше имя"),
    "review.author_hint": ("Saved with each comment", "Tiek saglabāts ar katru komentāru",
                           "Сохраняется с каждым комментарием"),
    "review.author_needed": ("Write your name first: it is saved with each comment.",
                             "Vispirms ierakstiet savu vārdu: tas tiek saglabāts ar katru "
                             "komentāru.",
                             "Сначала напишите своё имя: оно сохраняется с каждым комментарием."),
    "review.about_project": ("The project", "Projekts", "Проект"),
    "review.question": ("Research question: {text}", "Pētījuma jautājums: {text}",
                        "Исследовательский вопрос: {text}"),
    "review.no_question": ("No research question is written.", "Pētījuma jautājums nav uzrakstīts.",
                           "Исследовательский вопрос не записан."),
    "review.hypotheses": ("Hypotheses", "Hipotēzes", "Гипотезы"),
    "review.no_hypotheses": ("The plan has no hypotheses.", "Plānā nav hipotēžu.",
                             "В плане нет гипотез."),
    "review.results": ("Results", "Rezultāti", "Результаты"),
    "review.no_results": ("The package has no results.", "Pakotnē nav rezultātu.",
                          "В пакете нет результатов."),
    "review.result": ("Result {number}: {title}", "Rezultāts {number}: {title}",
                      "Результат {number}: {title}"),
    "review.calculated": ("Calculated {date}", "Aprēķināts {date}", "Рассчитан {date}"),
    "review.tests": ("Tests H{h}", "Pārbauda H{h}", "Проверяет H{h}"),
    "review.stale": ("Its data changed after it was calculated", "Tā dati mainījās pēc aprēķina",
                     "Его данные изменились после расчёта"),
    "review.report_text": ("Report text", "Atskaites teksts", "Текст отчёта"),
    "review.comment_project": ("Comment on the project", "Komentārs par projektu",
                               "Комментарий к проекту"),
    "review.comment_h": ("Comment on H{h}", "Komentārs par H{h}", "Комментарий к H{h}"),
    "review.comment_result": ("Comment on result {number}", "Komentārs par rezultātu {number}",
                              "Комментарий к результату {number}"),
    "review.add": ("Add comment", "Pievienot komentāru", "Добавить комментарий"),
    "review.added": ("Comment saved in {name}. The package was not changed.",
                     "Komentārs saglabāts failā {name}. Pakotne netika mainīta.",
                     "Комментарий сохранён в {name}. Пакет не изменён."),
    "review.comment_empty": ("Write the comment first.", "Vispirms uzrakstiet komentāru.",
                             "Сначала напишите комментарий."),
    "review.failed": ("The comment was not saved: {error}", "Komentārs netika saglabāts: {error}",
                      "Комментарий не сохранён: {error}"),
    "review.changed": (
        "The package changed after it was opened, and the comment was not saved. Open it "
        "again to review the version that is there now.",
        "Pakotne mainījās pēc atvēršanas, un komentārs netika saglabāts. Atveriet to vēlreiz, "
        "lai recenzētu pašreizējo versiju.",
        "Пакет изменился после открытия, и комментарий не сохранён. Откройте его снова, "
        "чтобы рецензировать текущую версию."),
    "review.this_version": ("This version", "Šai versijai", "К этой версии"),
    "review.another_version": ("Another version", "Citai versijai", "К другой версии"),
    "review.another_version_body": ("Written for a package with another SHA-256",
                                    "Rakstīts pakotnei ar citu SHA-256",
                                    "Написан к пакету с другим SHA-256"),
    "review.elsewhere": ("Comments on what this version does not have",
                         "Komentāri par to, kā šajā versijā nav",
                         "Комментарии к тому, чего нет в этой версии"),
    "review.elsewhere_body": (
        "These comments name a hypothesis or result that is not in this version of the "
        "package.",
        "Šie komentāri attiecas uz hipotēzi vai rezultātu, kas nav šajā pakotnes versijā.",
        "Эти комментарии относятся к гипотезе или результату, которых нет в этой версии "
        "пакета."),
    # Phase 6: the classic interface is built the first time it is opened.
    "classic.loading": ("Opening the classic interface…", "Atver klasisko saskarni…",
                        "Открывается классический интерфейс…"),
    "classic.failed": (
        "The classic interface could not be opened. The research workspace is unchanged; "
        "the reason is in startup.log.",
        "Klasisko saskarni neizdevās atvērt. Pētniecības darba vide nav mainīta; iemesls "
        "ir failā startup.log.",
        "Не удалось открыть классический интерфейс. Исследовательская среда не изменилась; "
        "причина записана в startup.log."),
    # Phase 6 (D21): the variable dictionary in pages of 50, with a search.
    "data.dict.search_hint": (
        "A name, a pattern such as {pattern} or a range such as {range}.",
        "Nosaukums, šablons, piemēram, {pattern}, vai diapazons, piemēram, {range}.",
        "Имя, шаблон, например {pattern}, или диапазон, например {range}."),
    "data.dict.range": ("Variables {first}–{last} of {total}",
                        "Mainīgie {first}–{last} no {total}",
                        "Переменные {first}–{last} из {total}"),
    "data.dict.range_found": ("Found {found} of {total}; showing {first}–{last}",
                              "Atrasti {found} no {total}; redzami {first}–{last}",
                              "Найдено {found} из {total}; показаны {first}–{last}"),
    "data.dict.none": ("No variable matches “{query}”.",
                       "Neviens mainīgais neatbilst “{query}”.",
                       "Ни одна переменная не подходит под «{query}»."),
    "data.preview.columns": ("Columns {first}–{last} of {total}",
                             "Kolonnas {first}–{last} no {total}",
                             "Столбцы {first}–{last} из {total}"),
    "data.dict.page": ("Page {page} of {pages}", "{page}. lapa no {pages}",
                       "Страница {page} из {pages}"),
    "data.dict.previous": ("Previous page", "Iepriekšējā lapa", "Предыдущая страница"),
    "data.dict.next": ("Next page", "Nākamā lapa", "Следующая страница"),
    "data.dict.accept_all_pages": (
        "Confirming at once covers the variables on every page, not only those shown.",
        "Apstiprinot uzreiz, tiek aptverti mainīgie visās lapās, ne tikai redzamie.",
        "Подтверждение сразу охватывает переменные на всех страницах, а не только "
        "показанные."),
    # Phase 6 (D22): the dictionary's filters, facts of the file and what is
    # still to confirm (no filter is a measurement level).
    "data.dict.filter": ("Show", "Rādīt", "Показать"),
    "data.dict.filter.all": ("All ({count})", "Visi ({count})", "Все ({count})"),
    "data.dict.filter.pending": ("To confirm ({count})", "Jāapstiprina ({count})",
                                 "Ждут подтверждения ({count})"),
    "data.dict.filter.number": ("Numbers ({count})", "Skaitļi ({count})", "Числа ({count})"),
    "data.dict.filter.text": ("Text ({count})", "Teksts ({count})", "Текст ({count})"),
    "data.dict.filter.missing": ("Missing over 5% ({count})",
                                 "Trūkst vairāk nekā 5 % ({count})",
                                 "Пропусков больше 5 % ({count})"),
    "data.dict.filter.pending_note": (
        "The variables you confirm stay in this list until you choose another one.",
        "Apstiprinātie mainīgie paliek šajā sarakstā, līdz izvēlaties citu.",
        "Подтверждённые переменные остаются в этом списке, пока вы не выберете другой."),
    "data.dict.none_filter": ("No variable is in this list.",
                              "Šajā sarakstā nav neviena mainīgā.",
                              "В этом списке нет ни одной переменной."),
    # Phase 6 (D23): in a dictionary in pages, the bulk confirmation is in a
    # bar below the page that stays in view; the card says where it is.
    "data.accept_pinned": (
        "The tick and the button for this are in the bar at the bottom of the window, "
        "which stays in view while you read the rows.",
        "Atzīme un poga tam ir joslā loga apakšā, kas paliek redzama, kamēr lasāt rindas.",
        "Отметка и кнопка для этого — на панели внизу окна; она остаётся на виду, "
        "пока вы читаете строки."),
    # SAI (D30): a .sav file weighted in SPSS.
    "data.weighted": (
        "This file is weighted in SPSS",
        "Šis fails programmā SPSS ir svērts",
        "В SPSS этот файл взвешен"),
    "data.weighted.body": (
        "SPSS counts its rows with the weight “{name}”. This program does not use weights: every "
        "result here is unweighted and can differ from SPSS. For an analysis that needs the "
        "weight, stay with SPSS.",
        "SPSS rindas skaita ar svaru “{name}”. Šī programma svarus nelieto: visi rezultāti šeit "
        "ir nesvērti un var atšķirties no SPSS. Analīzei, kurai svars ir vajadzīgs, palieciet "
        "pie SPSS.",
        "SPSS считает строки с весом «{name}». Эта программа веса не использует: все результаты "
        "здесь невзвешенные и могут отличаться от SPSS. Для анализа, которому нужен вес, "
        "оставайтесь в SPSS."),
    # SAI (D29): the Research Handbook. Its articles are in handbook/, not here.
    "nav.handbook": ("Research Handbook", "Pētnieka rokasgrāmata", "Справочник исследователя"),
    "handbook.subtitle": (
        "Methods, interpretation and reporting, with worked examples. It works without the "
        "internet.",
        "Metodes, interpretācija un atskaite ar izstrādātiem piemēriem. Darbojas bez interneta.",
        "Методы, интерпретация и отчёт с разобранными примерами. Работает без интернета."),
    "handbook.link": ("Handbook: {title}", "Rokasgrāmata: {title}", "Справочник: {title}"),
    "handbook.contents": ("Contents", "Saturs", "Содержание"),
    "handbook.back": ("Back: {place}", "Atpakaļ: {place}", "Назад: {place}"),
    "handbook.search": ("Search the Handbook", "Meklēt rokasgrāmatā", "Искать в справочнике"),
    "handbook.search_hint": (
        "A symbol, a method, an SPSS menu",
        "Simbols, metode vai SPSS izvēlne",
        "Обозначение, метод или меню SPSS"),
    "handbook.search_button": ("Search", "Meklēt", "Найти"),
    "handbook.search_for": ("search for “{query}”", "meklēšana “{query}”", "поиск «{query}»"),
    "handbook.found": (
        "Found for “{query}”: {count}",
        "Atrasts pēc “{query}”: {count}",
        "Найдено по запросу «{query}»: {count}"),
    "handbook.none": (
        "Nothing was found for “{query}”. Try one word: a symbol, or the name of a method.",
        "Pēc “{query}” nekas nav atrasts. Pamēģiniet vienu vārdu: simbolu vai metodes nosaukumu.",
        "По запросу «{query}» ничего не найдено. Попробуйте одно слово: обозначение или название "
        "метода."),
    "handbook.version": (
        "Version {version}, {date}. The PDF manual is made from the same text.",
        "Versija {version}, {date}. PDF rokasgrāmata ir veidota no tā paša teksta.",
        "Версия {version}, {date}. PDF сделан из того же текста."),
    "handbook.draft": (
        "This translation is a draft that a native speaker has not reviewed yet. Where a "
        "sentence is unclear, the English text is the reference.",
        "Šis tulkojums ir melnraksts, ko dzimtās valodas runātājs vēl nav pārbaudījis. Ja "
        "teikums nav skaidrs, noteicošais ir angļu teksts.",
        "Этот перевод — черновик, который ещё не проверил носитель языка. Если предложение "
        "неясно, ориентируйтесь на английский текст."),
    "handbook.review": (
        "The statistics in the examples were compared with the program and the references with "
        "their publishers’ records. No independent methodologist has reviewed the text yet.",
        "Piemēru statistika salīdzināta ar programmu un literatūras ieraksti – ar izdevēju "
        "datiem. Neatkarīgs metodologs tekstu vēl nav izskatījis.",
        "Статистика примеров сверена с программой, а список литературы — с записями издателей. "
        "Независимый методолог текст ещё не рецензировал."),
    "handbook.on_this_page": ("On this page", "Šajā rakstā", "В этой статье"),
    "handbook.see_also": ("See also", "Skatiet arī", "См. также"),
    "handbook.links": ("Documents and websites", "Dokumenti un vietnes", "Документы и сайты"),
    "handbook.sources": ("References", "Literatūra un avoti", "Литература и источники"),
    "handbook.previous": ("Previous: {title}", "Iepriekšējais: {title}", "Предыдущая: {title}"),
    "handbook.next": ("Next: {title}", "Nākamais: {title}", "Следующая: {title}"),
    "handbook.copy": ("Copy this wording", "Kopēt šo formulējumu", "Копировать эту формулировку"),
    "handbook.copied": (
        "The wording is copied. Replace its numbers with yours.",
        "Formulējums nokopēts. Aizstājiet tā skaitļus ar savējiem.",
        "Формулировка скопирована. Замените числа своими."),
    "handbook.beside": ("Keep beside my work", "Turēt blakus darbam", "Держать рядом с работой"),
    "handbook.pane_close": ("Close the Handbook", "Aizvērt rokasgrāmatu", "Закрыть справочник"),
    "handbook.pane_page": (
        "Open the article as a page",
        "Atvērt rakstu kā lapu",
        "Открыть статью на всю страницу"),
    "handbook.sample_open": (
        "Open the sample data",
        "Atvērt parauga datus",
        "Открыть пример данных"),
    "handbook.sample_note": (
        "Opens the synthetic dataset this article uses.",
        "Atver sintētisko datu kopu, ko izmanto šis raksts.",
        "Открывает синтетический набор данных этой статьи."),
    "handbook.sample_replaces": (
        "Opens the synthetic dataset this article uses in place of {name}. The file itself is "
        "not changed.",
        "Atver šī raksta sintētisko datu kopu {name} vietā. Pats fails netiek mainīts.",
        "Открывает синтетический набор данных этой статьи вместо {name}. Сам файл не меняется."),
    "handbook.sample_project": (
        "Adds the synthetic dataset this article uses to the open project “{title}”. To keep "
        "that project for your own data, close it first.",
        "Pievieno šī raksta sintētisko datu kopu atvērtajam projektam “{title}”. Ja projekts ir "
        "jūsu pašu datiem, vispirms to aizveriet.",
        "Добавляет синтетический набор данных этой статьи в открытый проект «{title}». Если "
        "проект — для ваших данных, сначала закройте его."),
    "handbook.sample_back": (
        "The data are open. The article is under Help (F1), on the Handbook card.",
        "Dati ir atvērti. Raksts ir sadaļā Palīdzība (F1), rokasgrāmatas kartītē.",
        "Данные открыты. Статья — в «Справке» (F1), в карточке справочника."),
    "handbook.pdf_open": ("Open the PDF manual", "Atvērt PDF rokasgrāmatu", "Открыть PDF"),
    "handbook.pdf_save": ("Save the PDF manual…", "Saglabāt PDF rokasgrāmatu…", "Сохранить PDF…"),
    "handbook.pdf_opened": (
        "{name} was sent to the PDF viewer of this computer.",
        "{name} nosūtīts šī datora PDF skatītājam.",
        "{name} передан программе для просмотра PDF."),
    "handbook.pdf_missing": (
        "This copy of the program does not contain the PDF manual.",
        "Šajā programmas kopijā PDF rokasgrāmatas nav.",
        "В этой копии программы нет PDF."),
    "handbook.pdf_failed": (
        "The PDF manual could not be opened: {error}",
        "PDF rokasgrāmatu neizdevās atvērt: {error}",
        "Не удалось открыть PDF: {error}"),
    "handbook.tone.info": ("Note", "Piezīme", "Примечание"),
    "handbook.tone.success": ("Tip", "Padoms", "Совет"),
    "handbook.tone.warning": ("Caution", "Uzmanību", "Внимание"),
    "handbook.page_ref": ("p. {page}", "{page}. lpp.", "с. {page}"),
    "handbook.pdf_subtitle": (
        "Choosing a method, reading the result and reporting it, with worked examples",
        "Metodes izvēle, rezultāta lasīšana un ziņošana ar izstrādātiem piemēriem",
        "Выбор метода, чтение результата и отчёт, с разобранными примерами"),
    "handbook.pdf_imprint": (
        "Version {version}, {date}. The Handbook inside the program has the same text.",
        "Versija {version}, {date}. Programmas rokasgrāmatā ir tas pats teksts.",
        "Версия {version}, {date}. Справочник внутри программы содержит тот же текст."),
    "handbook.pdf_computed": (
        "The statistics in the examples were computed by the program from synthetic data, which "
        "come with it.",
        "Piemēru statistiku aprēķināja pati programma no sintētiskiem datiem, kas nāk tai līdzi.",
        "Статистику в примерах рассчитала сама программа по синтетическим данным, которые к ней "
        "приложены."),
    "handbook.pdf_universities": (
        "University documents are cited with links and dates. No university has reviewed or "
        "endorsed this manual.",
        "Augstskolu dokumenti ir norādīti ar saitēm un datumiem. Neviena augstskola šo "
        "rokasgrāmatu nav izskatījusi vai apstiprinājusi.",
        "Документы университетов указаны со ссылками и датами. Ни один университет не "
        "рассматривал и не одобрял это руководство."),
    "handbook.pdf_trademarks": (
        "SPSS is a trademark of International Business Machines Corporation. PROCESS is a macro "
        "by Andrew F. Hayes. This program is not affiliated with them.",
        "SPSS ir International Business Machines Corporation preču zīme. PROCESS ir Andrew F. "
        "Hayes makross. Šī programma ar tiem nav saistīta.",
        "SPSS — товарный знак International Business Machines Corporation. PROCESS — макрос "
        "Эндрю Хейса (Andrew F. Hayes). Эта программа с ними не связана."),
    "help.handbook.body": (
        "Which method answers a question, what the numbers mean, how to report them, and five "
        "tutorials with synthetic data. It works offline and is also a PDF manual.",
        "Kura metode atbild uz jautājumu, ko nozīmē skaitļi, kā par tiem ziņot, un piecas "
        "pamācības ar sintētiskiem datiem. Darbojas bezsaistē, un ir arī PDF.",
        "Какой метод отвечает на вопрос, что означают числа, как о них сообщать, и пять уроков "
        "на синтетических данных. Работает без интернета, есть и в PDF."),
    "help.handbook.open": ("Open the Handbook", "Atvērt rokasgrāmatu", "Открыть справочник"),
    "palette.group.handbook": ("Handbook", "Rokasgrāmata", "Справочник"),
    "sample.handbook": ("Handbook study", "Rokasgrāmatas pētījums", "Исследование справочника"),
    # D34: how the report writes numbers.
    "reports.numbers": ("Numbers in the report", "Skaitļi atskaitē", "Числа в отчёте"),
    "reports.numbers.point": ("Decimal point: .013", "Decimālpunkts: .013",
                              "Десятичная точка: .013"),
    "reports.numbers.comma": ("Decimal comma: 0,013", "Decimālkomats: 0,013",
                              "Десятичная запятая: 0,013"),
    "reports.numbers_hint": (
        "Only the way numbers are written changes, in the text, tables and figures of this report. Every value stays as calculated.",
        "Mainās tikai tas, kā skaitļi pierakstīti šīs atskaites tekstā, tabulās un attēlos. Katra vērtība paliek tāda, kāda aprēķināta.",
        "Меняется только запись чисел в тексте, таблицах и рисунках этого отчёта. Каждое значение остаётся таким, как рассчитано."),
    # D40: the decimals of the report. LV/RU drafts.
    "reports.decimals": ("Decimal places", "Zīmes aiz komata", "Знаки после запятой"),
    "reports.decimals.two": ("Two, and three for p", "Divas, p vērtībai trīs", "Два, у p три"),
    "reports.decimals.calculated": ("As calculated, up to three", "Kā aprēķināts, līdz trim",
                                    "Как рассчитано, до трёх"),
    "reports.decimals.hint": (
        "Numbers change in this report only. Each is rounded once, from its exact value; one too "
        "small for two decimals keeps its first digit, such as 0.003.",
        "Skaitļi mainās tikai šajā atskaitē. Katru noapaļo vienu reizi, no precīzās vērtības; ja "
        "divām zīmēm tas ir par mazu, paliek pirmais cipars, piemēram, 0,003.",
        "Числа меняются только в этом отчёте. Каждое округляется один раз, из точного значения; "
        "если для двух знаков оно слишком мало, остаётся первая цифра, например 0,003."),
    "reports.decimals.kept": (
        "These results could not be calculated again, so their numbers stay as saved, with up to "
        "three decimals: {titles}.",
        "Šos rezultātus neizdevās aprēķināt no jauna, tāpēc to skaitļi paliek, kā saglabāti, līdz "
        "trim zīmēm aiz komata: {titles}.",
        "Эти результаты не удалось рассчитать заново, поэтому их числа остаются как сохранены, до "
        "трёх знаков после запятой: {titles}."),
    # D37: the pages of the Word file. LV/RU drafts.
    "reports.layout": ("Layout of the Word file", "Word faila noformējums",
                       "Оформление файла Word"),
    "reports.layout.apa7": ("APA 7", "APA 7", "APA 7"),
    "reports.layout.thesis": ("thesis", "noslēguma darbs", "дипломная работа"),
    "reports.layout.own": ("own values", "savas vērtības", "свои значения"),
    "reports.layout.guide": ("as in the guide", "kā norādījumos", "как в указаниях"),
    "reports.layout.guide.choice": (
        "As in the guide: margins {left} and {right} mm, spacing {spacing}",
        "Kā norādījumos: malas {left} un {right} mm, rindstarpa {spacing}",
        "Как в указаниях: поля {left} и {right} мм, интервал {spacing}"),
    "reports.layout.guide.hint": (
        "Top and bottom margins: {top} and {bottom} mm. Figure title: {place}. Only the look of the page changes, never a number.",
        "Augšējā un apakšējā mala: {top} un {bottom} mm. Attēla nosaukums: {place}. Mainās tikai lapas izskats, nevis skaitļi.",
        "Верхнее и нижнее поле: {top} и {bottom} мм. Название рисунка: {place}. Меняется только вид страницы, а не числа."),
    "reports.layout.apa7.choice": (
        "APA 7: margins 25.4 mm, double spacing",
        "APA 7: malas 25,4 mm, dubulta rindstarpa",
        "APA 7: поля 25,4 мм, двойной интервал"),
    "reports.layout.thesis.choice": (
        "Thesis: left margin 30 mm, spacing 1.5",
        "Noslēguma darbs: kreisā mala 30 mm, rindstarpa 1,5",
        "Дипломная работа: левое поле 30 мм, интервал 1,5"),
    "reports.layout.own.choice": ("My own values", "Savas vērtības", "Свои значения"),
    "reports.layout.apa7.hint": (
        "The number and title of a figure stand above it. Only the look of the page changes, never a number.",
        "Attēla numurs un nosaukums ir virs attēla. Mainās tikai lapas izskats, nevis skaitļi.",
        "Номер и название рисунка стоят над ним. Меняется только вид страницы, а не числа."),
    "reports.layout.thesis.hint": (
        "The other margins are 20 mm, and the number and title of a figure stand below it. The guides of four Latvian universities ask for these values most often, but faculties differ: check yours.",
        "Pārējās malas ir 20 mm, attēla numurs un nosaukums ir zem attēla. Četru Latvijas universitāšu norādījumos šīs vērtības prasītas visbiežāk, bet fakultātēs tās atšķiras: pārbaudiet savējās.",
        "Остальные поля 20 мм, номер и название рисунка стоят под ним. В указаниях четырёх латвийских вузов эти значения встречаются чаще всего, но у факультетов они разные: сверьтесь со своими."),
    "reports.layout.own.hint": (
        "A margin has 10 to 50 mm. Take the values from the guide of your programme.",
        "Mala var būt no 10 līdz 50 mm. Vērtības ņemiet no savas programmas norādījumiem.",
        "Поле может быть от 10 до 50 мм. Значения возьмите из указаний своей программы."),
    "reports.layout.left": ("Left margin, mm", "Kreisā mala, mm", "Левое поле, мм"),
    "reports.layout.right": ("Right margin, mm", "Labā mala, mm", "Правое поле, мм"),
    "reports.layout.top": ("Top margin, mm", "Augšējā mala, mm", "Верхнее поле, мм"),
    "reports.layout.bottom": ("Bottom margin, mm", "Apakšējā mala, mm", "Нижнее поле, мм"),
    "reports.layout.spacing": ("Line spacing", "Rindstarpa", "Межстрочный интервал"),
    "reports.layout.figure_title": ("Figure title", "Attēla nosaukums", "Название рисунка"),
    "reports.layout.above": ("Above the figure", "Virs attēla", "Над рисунком"),
    "reports.layout.below": ("Below the figure", "Zem attēla", "Под рисунком"),
    "reports.layout.indent": ("First line of a paragraph, mm", "Pirmās rindas atkāpe, mm",
                              "Абзацный отступ, мм"),
    "reports.layout.invalid_indent": ("From 0 to 20", "No 0 līdz 20", "От 0 до 20"),
    "reports.layout.invalid": ("From 10 to 50", "No 10 līdz 50", "От 10 до 50"),
    "prov.export_layout": ("layout: {name}", "noformējums: {name}", "оформление: {name}"),
    # D38: figures in black and white, and the requirements of a programme.
    "prov.export_grey": ("figures: black and white", "attēli: melnbalti",
                         "рисунки: чёрно-белые"),
    "reports.figures": ("Figures in the files", "Attēli failos", "Рисунки в файлах"),
    "reports.figures.colour": ("In colour", "Krāsaini", "Цветные"),
    "reports.figures.grey": ("Black and white", "Melnbalti", "Чёрно-белые"),
    "reports.figures.hint": (
        "In black and white, what only colour told apart gets a marker, a dash or a hatching.",
        "Melnbaltos attēlos to, ko atšķīra tikai krāsa, atšķir punktu forma, līnijas veids vai "
        "svītrojums.",
        "На чёрно-белых рисунках то, что различал только цвет, различают форма точек, вид линии "
        "или штриховка."),
    "reports.programme": ("Requirements of my programme", "Manas programmas prasības",
                          "Требования моей программы"),
    "reports.programme.none": ("No programme chosen", "Programma nav izvēlēta",
                               "Программа не выбрана"),
    "reports.programme.none_hint": (
        "A profile fills in the settings below from the programme’s published guide and lists "
        "what to check. It never changes an analysis. So far there is psychology at RSU and at "
        "Daugavpils University.",
        "Profils aizpilda turpmākos iestatījumus pēc programmas publicētajiem norādījumiem un "
        "parāda, ko pārbaudīt. Analīzi tas nemaina. Pagaidām ir psiholoģija RSU un Daugavpils "
        "Universitātē.",
        "Профиль заполняет настройки ниже по опубликованным указаниям программы и показывает, "
        "что проверить. Анализ он не меняет. Пока есть психология в RSU и в Даугавпилсском "
        "университете."),
    "reports.programme.hint": (
        "From the published guide, read on {date}. The university has not reviewed this list. "
        "Ask whether a newer guide applies.",
        "No publicētajiem norādījumiem, lasīts {date}. Universitāte šo sarakstu nav "
        "pārbaudījusi. Pajautājiet, vai nav jaunāku norādījumu.",
        "По опубликованным указаниям, прочитано {date}. Университет этот список не проверял. "
        "Спросите, нет ли более новых указаний."),
    "reports.programme.old": (
        "This guide was read more than a year ago. Compare it with the current document.",
        "Šie norādījumi lasīti pirms vairāk nekā gada. Salīdziniet tos ar pašreizējo dokumentu.",
        "Эти указания прочитаны больше года назад. Сравните их с нынешним документом."),
    "reports.programme.newer": (
        "The guides were read again on {date}; this report was set up from the list of {old}. "
        "Its settings have stayed as they were.",
        "Norādījumi lasīti vēlreiz {date}; šī atskaite iestatīta pēc {old} saraksta. Tās "
        "iestatījumi nav mainīti.",
        "Указания прочитаны снова {date}; этот отчёт настроен по списку от {old}. Его настройки "
        "остались прежними."),
    "reports.req.title": ("What the guide asks for", "Ko prasa norādījumi",
                          "Что просят указания"),
    "reports.req.look": ("Worth a look: {count}", "Vērts paskatīties: {count}",
                         "Стоит посмотреть: {count}"),
    "reports.req.fine": ("The settings follow the guide", "Iestatījumi atbilst norādījumiem",
                         "Настройки соответствуют указаниям"),
    "reports.req.sets": ("Filled in from the guide", "Aizpildīts pēc norādījumiem",
                         "Заполнено по указаниям"),
    "reports.req.always": ("Every Word report of this program has it already",
                           "Tas jau ir katrā šīs programmas Word atskaitē",
                           "Это уже есть в каждом Word-отчёте этой программы"),
    "reports.req.check": ("What to check", "Ko pārbaudīt", "Что проверить"),
    "reports.req.sources": ("Where it is written", "Kur tas rakstīts", "Где это написано"),
    "reports.req.open": ("Open the document ({site})", "Atvērt dokumentu ({site})",
                         "Открыть документ ({site})"),
    "reports.req.differs": ("The report has another value now.", "Atskaitē tagad ir cita vērtība.",
                            "Сейчас в отчёте другое значение."),
    "reports.req.english": (
        "This report is in English, so its numbers have a decimal point.",
        "Šī atskaite ir angļu valodā, tāpēc skaitļos ir decimālpunkts.",
        "Этот отчёт на английском, поэтому в числах стоит точка."),
    "reports.req.again": ("Take the guide’s values again", "Atjaunot norādījumu vērtības",
                          "Вернуть значения из указаний"),
    "reports.own.group": (
        "Smallest compared group in this report: n = {n} ({title}).",
        "Mazākā salīdzinātā grupa šajā atskaitē: n = {n} ({title}).",
        "Самая маленькая сравниваемая группа в этом отчёте: n = {n} ({title})."),
    "reports.own.pairs": (
        "Correlation with the smallest sample in this report: N = {n} ({title}).",
        "Korelācija ar mazāko izlasi šajā atskaitē: N = {n} ({title}).",
        "Корреляция с самой маленькой выборкой в этом отчёте: N = {n} ({title})."),
    "reports.own.sample": (
        "Smallest sample of a test in this report: N = {n} ({title}).",
        "Mazākā testa izlase šajā atskaitē: N = {n} ({title}).",
        "Самая маленькая выборка проверки в этом отчёте: N = {n} ({title})."),
    "reports.own.no_sample": (
        "This report has no comparison of groups and no correlation yet.",
        "Šajā atskaitē vēl nav ne grupu salīdzinājuma, ne korelācijas.",
        "В этом отчёте пока нет ни сравнения групп, ни корреляции."),
    "reports.own.reliability": ("Reliability results in this report: {count}.",
                                "Ticamības rezultāti šajā atskaitē: {count}.",
                                "Результатов о надёжности в этом отчёте: {count}."),
    "reports.own.no_reliability": ("This report has no reliability result yet.",
                                   "Šajā atskaitē vēl nav ticamības rezultāta.",
                                   "В этом отчёте пока нет результата о надёжности."),
    "reports.own.distributions": ("Checks of distributions in this report: {count}.",
                                  "Sadalījumu pārbaudes šajā atskaitē: {count}.",
                                  "Проверок распределений в этом отчёте: {count}."),
    "reports.own.no_distributions": (
        "This report has no check of distributions yet. The method for it: {method}.",
        "Šajā atskaitē vēl nav sadalījumu pārbaudes. Metode tai: {method}.",
        "В этом отчёте пока нет проверки распределений. Метод для неё: {method}."),
    "reports.own.statistics": (
        "In this report: descriptive statistics – {describe}, tests of differences – "
        "{differences}, relationships and models – {models}.",
        "Šajā atskaitē: aprakstošā statistika – {describe}, atšķirību testi – {differences}, "
        "sakarības un modeļi – {models}.",
        "В этом отчёте: описательная статистика — {describe}, проверки различий — "
        "{differences}, связи и модели — {models}."),
    "reports.own.ai": (
        "Requests to an AI provider recorded in this project: {count}. Name other AI tools too.",
        "Šajā projektā reģistrētie pieprasījumi MI pakalpojumam: {count}. Norādiet arī citus MI "
        "rīkus.",
        "Запросов к ИИ-сервису, записанных в этом проекте: {count}. Укажите и другие "
        "инструменты ИИ."),
    "reports.own.no_ai": (
        "No request to an AI provider is recorded in this project. Other AI tools count too.",
        "Šajā projektā nav reģistrētu pieprasījumu MI pakalpojumam. Jānorāda arī citi MI rīki.",
        "В этом проекте не записано запросов к ИИ-сервису. Другие инструменты ИИ тоже нужно "
        "указать."),
    "reports.own.letters": (
        "The program draws its figures for the page: letters and numbers of {size} points.",
        "Programma attēlus zīmē lappusei: burti un skaitļi ir {size} punktu lieli.",
        "Программа рисует рисунки под страницу: буквы и цифры {size} пунктов."),
    "reports.own.small_letters": (
        "Letters of {size} points: {title}. You set the size of this figure in “Edit chart”.",
        "Burti {size} punkti: {title}. Šī attēla lielumu noteicāt jūs sadaļā “Rediģēt diagrammu”.",
        "Буквы {size} пт: {title}. Размер этого рисунка вы задали в «Редактировать график»."),
    "reports.small_letters": (
        "Look at these figures, their letters are smaller than {size} points: {titles}.",
        "Apskatiet šos attēlus, burti tajos ir mazāki par {size} punktiem: {titles}.",
        "Посмотрите эти рисунки, буквы в них мельче {size} пунктов: {titles}."),
    "reports.drawing": ("Drawing the figures for the report…", "Zīmē attēlus atskaitei…",
                        "Рисунки перерисовываются для отчёта…"),
}
T.update(_SAI_TEXTS)       # applied again at the end of this module: the SAI texts win
# app.long_name: what the program is, in the words of its website (D44).
SAI_DRAFT_KEYS = (frozenset(_SAI_TEXTS) | {"app.long_name"} | frozenset(_REQUIREMENTS)
                  | frozenset(_ESSENTIAL) | frozenset(_PLANNING) | frozenset(_MODELS)
                  | frozenset(_COLLECTION) | frozenset(_APPEARANCE) | frozenset(_CARE))


# Guided advisor explanations (workspace_methods.advise).
T.update({
    "why.two_groups": (
        "The two groups contain different people, so their scores are independent.",
        "Abās grupās ir dažādi cilvēki, tāpēc to rezultāti ir neatkarīgi.",
        "В двух группах разные люди, поэтому их показатели независимы.",
    ),
    "why.many_groups": (
        "With three or more groups one omnibus test compares them all; pairwise follow-ups come afterwards with Holm adjustment.",
        "Ja grupas ir trīs vai vairāk, viens kopējs tests salīdzina tās visas; pāru salīdzinājumi seko pēc tam ar Holma korekciju.",
        "Для трёх и более групп один общий тест сравнивает их все; попарные сравнения выполняются затем с поправкой Холма.",
    ),
    "why.ordinal_rank": (
        "{outcome} is ordinal, so a rank-based test respects the order of answers without treating the distances between them as equal.",
        "{outcome} ir ordināls, tāpēc rangu tests ievēro atbilžu secību, nepieņemot vienādus attālumus starp tām.",
        "{outcome} — порядковая шкала, поэтому ранговый тест учитывает порядок ответов, не считая расстояния между ними равными.",
    ),
    "why.welch": (
        "{outcome} is quantitative: Welch’s t compares the means without assuming equal variances, a safe default for two groups.",
        "{outcome} ir kvantitatīvs: Velča t salīdzina vidējos, nepieņemot vienādas dispersijas — droša noklusējuma izvēle divām grupām.",
        "{outcome} — количественная переменная: t-критерий Уэлча сравнивает средние без допущения равных дисперсий — надёжный выбор для двух групп.",
    ),
    "why.welch_anova": (
        "{outcome} is quantitative: Welch’s ANOVA compares the means without assuming equal variances.",
        "{outcome} ir kvantitatīvs: Velča ANOVA salīdzina vidējos, nepieņemot vienādas dispersijas.",
        "{outcome} — количественная переменная: ANOVA Уэлча сравнивает средние без допущения равных дисперсий.",
    ),
    "why.nominal_outcome": (
        "{outcome} is nominal, so the question is whether category proportions differ between groups — a chi-square test of independence.",
        "{outcome} ir nomināls, tāpēc jautājums ir par kategoriju proporciju atšķirībām starp grupām — hī kvadrāta neatkarības tests.",
        "{outcome} — номинальная переменная, поэтому вопрос в различии долей категорий между группами — критерий хи-квадрат.",
    ),
    "why.paired": (
        "The same people were measured twice, so the test works with each person’s own change.",
        "Tie paši cilvēki mērīti divreiz, tāpēc tests izmanto katra cilvēka izmaiņas.",
        "Одних и тех же людей измерили дважды, поэтому тест работает с изменением у каждого человека.",
    ),
    "why.wilcoxon": (
        "The measurements are ordinal: the Wilcoxon signed-rank test uses ranks of the "
        "within-person differences. This takes for granted that the differences can be put in "
        "order by size.",
        "Mērījumi ir ordināli: Vilkoksona zīmju rangu tests izmanto personu iekšējo starpību "
        "rangus. Tas pieņem, ka starpības var sakārtot pēc lieluma.",
        "Измерения порядковые: критерий Уилкоксона использует ранги внутрииндивидуальных "
        "разностей. Это предполагает, что разности можно упорядочить по величине."),
    "why.paired_t": (
        "The measurements are quantitative: the paired t-test estimates the mean within-person change with a confidence interval.",
        "Mērījumi ir kvantitatīvi: pāru t tests novērtē vidējo izmaiņu ar ticamības intervālu.",
        "Измерения количественные: парный t-критерий оценивает среднее изменение с доверительным интервалом.",
    ),
    "why.repeated": (
        "The same people were measured on {count} occasions, so one test compares all occasions within people.",
        "Tie paši cilvēki mērīti {count} reizes, tāpēc viens tests salīdzina visus mērījumus cilvēku ietvaros.",
        "Одних и тех же людей измерили {count} раз(а), поэтому один тест сравнивает все измерения внутри людей.",
    ),
    "why.friedman": (
        "The measurements are ordinal, so the Friedman test compares ranks within each person.",
        "Mērījumi ir ordināli, tāpēc Frīdmana tests salīdzina rangus katra cilvēka ietvaros.",
        "Измерения порядковые, поэтому критерий Фридмана сравнивает ранги внутри каждого человека.",
    ),
    "why.rm_anova": (
        "The measurements are quantitative: repeated-measures ANOVA compares occasion means and reports a sphericity correction.",
        "Mērījumi ir kvantitatīvi: atkārtoto mērījumu ANOVA salīdzina vidējos un ziņo sfēriskuma korekciju.",
        "Измерения количественные: ANOVA с повторными измерениями сравнивает средние и сообщает поправку на сферичность.",
    ),
    "why.spearman": (
        "At least one variable is ordinal, so Spearman’s ρ describes a monotonic, rank-based relationship.",
        "Vismaz viens mainīgais ir ordināls, tāpēc Spīrmena ρ apraksta monotonu, rangos balstītu sakarību.",
        "Хотя бы одна переменная порядковая, поэтому ρ Спирмена описывает монотонную ранговую связь.",
    ),
    "why.pearson": (
        "Both variables are quantitative: Pearson’s r describes a linear relationship. Check the scatterplot for curvature and outliers.",
        "Abi mainīgie ir kvantitatīvi: Pīrsona r apraksta lineāru sakarību. Pārbaudiet izkliedes grafiku izliekumam un izlēcējiem.",
        "Обе переменные количественные: r Пирсона описывает линейную связь. Проверьте диаграмму рассеяния на нелинейность и выбросы.",
    ),
    "why.categories": (
        "Both variables are categorical, so the chi-square test compares observed with expected counts; Cramér’s V shows the strength.",
        "Abi mainīgie ir kategoriāli, tāpēc hī kvadrāta tests salīdzina novērotos un sagaidāmos biežumus; Kramēra V parāda stiprumu.",
        "Обе переменные категориальные, поэтому хи-квадрат сравнивает наблюдаемые и ожидаемые частоты; V Крамера показывает силу связи.",
    ),
    "why.regression": (
        "{outcome} is quantitative, so linear regression estimates how each predictor relates to it while holding the others constant.",
        "{outcome} ir kvantitatīvs, tāpēc lineārā regresija novērtē katra prediktora saistību, pārējos turot nemainīgus.",
        "{outcome} — количественная переменная, поэтому линейная регрессия оценивает связь каждого предиктора при прочих равных.",
    ),
    "why.logistic": (
        "{outcome} is coded 0/1, so logistic regression models the odds of the outcome; results are odds ratios with 95% CIs.",
        "{outcome} ir kodēts 0/1, tāpēc loģistiskā regresija modelē iznākuma izredzes; rezultāti ir izredžu attiecības ar 95% TI.",
        "{outcome} закодирован 0/1, поэтому логистическая регрессия моделирует шансы исхода; результаты — отношения шансов с 95% ДИ.",
    ),
    "why.ancova": (
        "One categorical predictor ({group}) with quantitative covariates: ANCOVA compares groups adjusted for the covariates.",
        "Viens kategoriāls prediktors ({group}) ar kvantitatīviem kovariātiem: ANCOVA salīdzina grupas, koriģējot pēc kovariātiem.",
        "Один категориальный предиктор ({group}) и количественные ковариаты: ANCOVA сравнивает группы с поправкой на ковариаты.",
    ),
    "why.omega": (
        "McDonald’s ω uses item loadings and is less restrictive than α; the same run reports item diagnostics. Report α as well if your field expects it.",
        "Makdonalda ω izmanto jautājumu slodzes un ir mazāk ierobežojošs nekā α; tā pati analīze sniedz jautājumu diagnostiku. Ziņojiet arī α, ja to sagaida jūsu nozarē.",
        "ω Макдональда учитывает нагрузки пунктов и менее ограничительна, чем α; тот же расчёт даёт диагностику пунктов. Приведите и α, если это принято в вашей области.",
    ),
    "why.alpha_many": (
        "{count} items: the validated one-factor ω here accepts 3–12 items, so Cronbach’s α summarizes the whole set. For multi-scale instruments, estimate ω for each documented subscale.",
        "{count} jautājumi: šeit pārbaudītais viena faktora ω pieņem 3–12 jautājumus, tāpēc Kronbaha α apkopo visu kopu. Daudzskalu instrumentiem novērtējiet ω katrai dokumentētajai apakšskalai.",
        "Пунктов: {count}. Проверенная однофакторная ω здесь принимает 3–12 пунктов, поэтому α Кронбаха описывает весь набор. Для многошкальных методик оцените ω для каждой документированной подшкалы.",
    ),
    "why.efa": (
        "Exploratory factor analysis (principal axis) models shared variance to explore possible constructs. Start with one factor and use the scree and parallel analysis to revise.",
        "Izpētes faktoru analīze (galvenās asis) modelē kopīgo dispersiju, lai izpētītu iespējamos konstruktus. Sāciet ar vienu faktoru un precizējiet pēc kalnu nogāzes un paralēlās analīzes.",
        "Эксплораторный факторный анализ (главные оси) моделирует общую дисперсию для поиска возможных конструктов. Начните с одного фактора и уточните по графику каменистой осыпи и параллельному анализу.",
    ),
    "why.describe": (
        "A summary and chart that match the confirmed level ({level}).",
        "Kopsavilkums un grafiks atbilstoši apstiprinātajam līmenim ({level}).",
        "Сводка и график, соответствующие подтверждённому уровню ({level}).",
    ),
    "why.explore": (
        "A boxplot and Q–Q plot by group show shape, spread and outliers before any group comparison. Exploring tests no hypothesis; to test whether the groups differ, choose “Compare groups”.",
        "Kastes grafiks un Q–Q grafiks pa grupām parāda formu, izkliedi un izlēcējus pirms grupu salīdzināšanas. Izpēte nepārbauda hipotēzi; lai pārbaudītu, vai grupas atšķiras, izvēlieties “Salīdzināt grupas”.",
        "Ящичковая диаграмма и Q–Q-график по группам показывают форму, разброс и выбросы перед сравнением групп. Исследование не проверяет гипотезу; чтобы проверить, различаются ли группы, выберите «Сравнить группы».",
    ),
    "alt.mannwhitney": (
        "Mann–Whitney U answers another question: whether the values of one group tend to be "
        "higher, not whether the means differ.",
        "Manna–Vitnija U atbild uz citu jautājumu: vai vienas grupas vērtības mēdz būt "
        "augstākas, nevis vai atšķiras vidējie.",
        "U Манна–Уитни отвечает на другой вопрос: склонны ли значения одной группы быть выше, а "
        "не различаются ли средние."),
    "alt.anova": (
        "Classic one-way ANOVA assumes equal variances in all groups.",
        "Klasiskā vienfaktora ANOVA pieņem vienādas dispersijas visās grupās.",
        "Классический однофакторный ANOVA предполагает равные дисперсии во всех группах.",
    ),
    "alt.kruskal": (
        "Kruskal–Wallis H answers another question: whether the values of some groups tend to be "
        "higher, not whether the means differ.",
        "Kraskela–Volisa H atbild uz citu jautājumu: vai dažu grupu vērtības mēdz būt augstākas, "
        "nevis vai atšķiras vidējie.",
        "H Краскела–Уоллиса отвечает на другой вопрос: склонны ли значения одних групп быть "
        "выше, а не различаются ли средние."),
    "alt.wilcoxon": (
        "Wilcoxon signed-rank answers another question: whether the changes spread symmetrically "
        "around zero, not whether their mean is zero.",
        "Vilkoksona zīmju rangu tests atbild uz citu jautājumu: vai izmaiņas izkliedētas "
        "simetriski ap nulli, nevis vai to vidējais ir nulle.",
        "Критерий Уилкоксона отвечает на другой вопрос: разбросаны ли изменения симметрично "
        "вокруг нуля, а не равно ли нулю их среднее."),
    "alt.friedman": (
        "The Friedman test compares ranks within people instead of means.",
        "Frīdmana tests salīdzina rangus cilvēku ietvaros, nevis vidējos.",
        "Критерий Фридмана сравнивает ранги внутри людей вместо средних.",
    ),
    "alt.spearman": (
        "Spearman’s ρ describes any monotonic relationship and is less sensitive to outliers.",
        "Spīrmena ρ apraksta jebkuru monotonu sakarību un ir mazāk jutīgs pret izlēcējiem.",
        "ρ Спирмена описывает любую монотонную связь и менее чувствителен к выбросам.",
    ),
    "alt.alpha": (
        "Cronbach’s α is widely reported; it assumes roughly equal item loadings.",
        "Kronbaha α tiek plaši ziņots; tas pieņem aptuveni vienādas jautājumu slodzes.",
        "α Кронбаха широко используется; предполагает примерно равные нагрузки пунктов.",
    ),
    "alt.pca": (
        "Principal component analysis summarizes total variance for data reduction rather than modelling latent constructs.",
        "Galveno komponentu analīze apkopo kopējo dispersiju datu samazināšanai, nevis latentu konstruktu modelēšanai.",
        "Метод главных компонент сжимает общую дисперсию, а не моделирует латентные конструкты.",
    ),
    "alt.interaction": (
        "A GLM with group × covariate interactions checks whether the covariate slopes differ between groups.",
        "GLM ar grupa × kovariāts mijiedarbībām pārbauda, vai kovariātu slīpumi grupās atšķiras.",
        "GLM с взаимодействием группа × ковариата проверяет, различаются ли наклоны между группами.",
    ),
    "alt.hc3": (
        "HC3 robust standard errors protect the coefficient tests against unequal residual variance.",
        "HC3 robustās standartkļūdas aizsargā koeficientu testus pret nevienādu atlikumu dispersiju.",
        "Робастные стандартные ошибки HC3 защищают проверку коэффициентов от неравной дисперсии остатков.",
    ),
    "alt.descriptive": (
        "A plain summary of the whole sample without grouping.",
        "Vienkāršs visas izlases kopsavilkums bez grupēšanas.",
        "Простая сводка по всей выборке без группировки.",
    ),
    "alt.explore": (
        "Explore adds a boxplot, a Q–Q plot and assumption diagnostics.",
        "Izpēte pievieno kastes grafiku, Q–Q grafiku un pieņēmumu diagnostiku.",
        "Исследование добавляет ящичковую диаграмму, Q–Q-график и диагностику допущений.",
    ),
    "alt.compare_instead": (
        "For a categorical and a numeric variable, use Compare groups instead.",
        "Kategoriālam un skaitliskam mainīgajam izmantojiet grupu salīdzināšanu.",
        "Для категориальной и числовой переменной используйте сравнение групп.",
    ),
    "block.choose": ("Choose: {role}", "Izvēlieties: {role}", "Выберите: {role}"),
    "block.need_items": ("Choose at least {count} variables.", "Izvēlieties vismaz {count} mainīgos.",
                         "Выберите не менее {count} переменных."),
    "block.max_items": ("Choose at most {count} variables for this method.",
                        "Šai metodei izvēlieties ne vairāk kā {count} mainīgos.",
                        "Для этого метода выберите не более {count} переменных."),
    "block.same_variable": ("Choose different variables for each role.",
                            "Katrai lomai izvēlieties citu mainīgo.",
                            "Выберите разные переменные для каждой роли."),
    "block.identifier": ("{name} is an identifier and cannot be analysed.",
                         "{name} ir identifikators, to nevar analizēt.",
                         "{name} — идентификатор, его нельзя анализировать."),
    "block.unknown_variable": ("{name} is not in this dataset.", "{name} nav šajā datu kopā.",
                               "{name} нет в этих данных."),
    "block.level_for_role": (
        "{name} is recorded as {level}, but “{role}” needs {allowed}. Choose another variable, or correct its measurement level in Data if it was recorded wrongly.",
        "{name} ir atzīmēts kā {level}, bet “{role}” vajag {allowed}. Izvēlieties citu mainīgo vai, ja līmenis norādīts kļūdaini, izlabojiet to sadaļā “Dati”.",
        "{name} отмечена как {level}, но для «{role}» нужен уровень {allowed}. Выберите другую переменную или, если уровень указан ошибочно, исправьте его в разделе «Данные».",
    ),
    # Why a button is not available, and what to do instead.
    "disabled.confirm_first": (
        "Tick the confirmations above first: they record what you checked about the design.",
        "Vispirms atzīmējiet apstiprinājumus augstāk: tie fiksē, ko pārbaudījāt par plānojumu.",
        "Сначала отметьте подтверждения выше: они фиксируют, что вы проверили в плане исследования.",
    ),
    "disabled.resolve_first": ("Resolve the points listed above first.",
                               "Vispirms novērsiet augstāk minēto.",
                               "Сначала устраните перечисленное выше."),
    "disabled.no_figure": ("This analysis has no figure to save.",
                           "Šai analīzei nav attēla, ko saglabāt.",
                           "У этого анализа нет рисунка для сохранения."),
    "disabled.report_empty": ("Add results to the report first (Results → Add to report).",
                              "Vispirms pievienojiet atskaitei rezultātus (Rezultāti → Pievienot atskaitei).",
                              "Сначала добавьте результаты в отчёт («Результаты» → «Добавить в отчёт»)."),
    "disabled.report_stale": (
        "Some results need review. Recalculate them, or tick that outdated results may be included.",
        "Dažus rezultātus vajag pārskatīt. Pārrēķiniet tos vai atzīmējiet, ka novecojušus rezultātus drīkst iekļaut.",
        "Некоторые результаты требуют проверки. Пересчитайте их или отметьте, что устаревшие результаты можно включить.",
    ),
    "disabled.no_questions": ("Add at least one question first.", "Vispirms pievienojiet vismaz vienu jautājumu.",
                              "Сначала добавьте хотя бы один вопрос."),
    "disabled.no_source_file": (
        "Only a file opened from this computer can be read again with other options.",
        "Ar citiem iestatījumiem var atkārtoti nolasīt tikai failu, kas atvērts no šī datora.",
        "Перечитать с другими параметрами можно только файл, открытый с этого компьютера.",
    ),
    "disabled.archived": ("Return the project from the archive to open it.",
                          "Lai atvērtu projektu, atgrieziet to no arhīva.",
                          "Чтобы открыть проект, верните его из архива."),
    "run.blocked": ("The analysis did not run:", "Analīze netika palaista:", "Анализ не выполнен:"),
    "block.level_mismatch": ("{name} has a measurement level this method cannot use.",
                             "{name} mērījuma līmenis nav piemērots šai metodei.",
                             "Уровень измерения {name} не подходит для этого метода."),
    "block.binary": ("{name} must be coded 0/1. Recode it in Data → Prepare first.",
                     "{name} jābūt kodētam 0/1. Vispirms pārkodējiet sadaļā Dati → Sagatavot.",
                     "{name} должен быть закодирован 0/1. Сначала перекодируйте в «Данные → Подготовка»."),
    # Stage 36.3 (D5): no α/ω from total or derived scores (item_diagnostics heuristics).
    "block.totals_not_items": (
        "Reliability analysis needs the separate answers to the items of the scale. Only a total score is available now. These variables look like total or derived scores (many different values, decimals or a wide range), not item responses: {names}. Import the item-level data, one column per item, to calculate α or ω.",
        "Uzticamības analīzei vajag atsevišķas atbildes uz skalas jautājumiem. Pašlaik pieejams tikai kopējais rādītājs. Šie mainīgie izskatās pēc kopējiem vai atvasinātiem rādītājiem (daudz dažādu vērtību, daļskaitļi vai plašs diapazons), nevis pēc atbildēm uz jautājumiem: {names}. Importējiet datus ar atbildēm uz katru jautājumu (katram jautājumam sava kolonna), lai aprēķinātu α vai ω.",
        "Для анализа надёжности нужны отдельные ответы на пункты шкалы. Сейчас доступен только суммарный показатель. Эти переменные похожи на суммарные или производные баллы (много разных значений, дробные значения или широкий диапазон), а не на ответы на пункты: {names}. Импортируйте данные с ответами на каждый пункт (по столбцу на пункт), чтобы вычислить α или ω."),
    "block.total_among_items": (
        "Some chosen variables look like total or derived scores (many different values, decimals or a wide range), not item responses: {names}. Reliability is calculated from the answers to the items only; remove them from the items.",
        "Daži izvēlētie mainīgie izskatās pēc kopējiem vai atvasinātiem rādītājiem (daudz dažādu vērtību, daļskaitļi vai plašs diapazons), nevis pēc atbildēm uz jautājumiem: {names}. Uzticamību aprēķina tikai no atbildēm uz jautājumiem; izņemiet tos no izvēles.",
        "Некоторые выбранные переменные похожи на суммарные или производные баллы (много разных значений, дробные значения или широкий диапазон), а не на ответы на пункты: {names}. Надёжность вычисляется только по ответам на пункты; уберите их из выбора."),
    "pick.all_scale": ("All quantitative ({count})", "Visi kvantitatīvie ({count})", "Все количественные ({count})"),
    "pick.all_ordinal": ("All ordinal ({count})", "Visi ranga ({count})", "Все порядковые ({count})"),
    "pick.clear": ("Clear", "Notīrīt", "Очистить"),
    "pick.same_as_task": ("Same variables as “{title}” ({count})", "Tie paši mainīgie kā “{title}” ({count})",
                          "Те же переменные, что в «{title}» ({count})"),
    "design.levels_summary": ("Measurement levels confirmed for {count} variables: {levels}.",
                              "Mērījumu līmeņi apstiprināti {count} mainīgajiem: {levels}.",
                              "Уровни измерения подтверждены для {count} переменных: {levels}."),
    "task.tasks": ("Research tasks", "Pētījuma uzdevumi", "Исследовательские задачи"),
    "task.new": ("New task", "Jauns uzdevums", "Новая задача"),
    "task.open_tip": ("Open this task with its variables, method and options",
                      "Atvērt uzdevumu ar tā mainīgajiem, metodi un iestatījumiem",
                      "Открыть задачу с её переменными, методом и параметрами"),
    "task.title_relate": ("{x} with {count} variables", "{x} ar {count} mainīgajiem",
                          "{x} и {count} переменных"),
    "task.title_compare": ("{count} outcomes by {group}", "{count} rezultāti pēc {group}",
                           "{count} переменных по {group}"),
    "task.versions": ("This task has {count} runs; the newest is shown, earlier ones stay in Results.",
                      "Šim uzdevumam ir {count} aprēķini; parādīts jaunākais, iepriekšējie ir sadaļā Rezultāti.",
                      "У задачи {count} запусков; показан последний, предыдущие остаются в «Результатах»."),
    "task.rerun": ("Run again", "Aprēķināt vēlreiz", "Повторить расчёт"),
    "task.change_variables": ("Change variables", "Mainīt mainīgos", "Изменить переменные"),
    "task.open_result": ("Open in Results", "Atvērt rezultātos", "Открыть в «Результатах»"),
    "role.y_many": ("Variables to relate to it (one or more)", "Ar to saistāmie mainīgie (viens vai vairāki)",
                    "Переменные для связи с ней (одна или несколько)"),
    "role.outcomes": ("Outcomes (one or more)", "Rezultāti (viens vai vairāki)",
                      "Зависимые переменные (одна или несколько)"),
    "why.batch_family": (
        "{count} analyses answer one question: they run together, share one table and one "
        "multiple-comparison adjustment (Holm by default), and keep their unadjusted p-values.",
        "{count} analīzes atbild uz vienu jautājumu: tās veic kopā ar vienu tabulu un vienu "
        "daudzkārtējo salīdzinājumu korekciju (pēc noklusējuma Holma), saglabājot nekoriģētās p "
        "vērtības.",
        "{count} анализов отвечают на один вопрос: они выполняются вместе, с одной таблицей и "
        "одной поправкой на множественные сравнения (по умолчанию Холма), нескорректированные p "
        "сохраняются."),
    "why.batch_kruskal": (
        "Kruskal–Wallis compares the rank distributions of every outcome across the groups; it does not assume normal distributions.",
        "Kraskela–Volisa tests salīdzina katra rezultāta rangu sadalījumus grupās; tas neprasa normālu sadalījumu.",
        "Критерий Краскела–Уоллиса сравнивает распределения рангов каждой переменной по группам и не требует нормальности."),
    "alt.kendall": ("Kendall’s τ-b instead (robust to ties)", "Kendala τ-b (noturīgs pret saistītiem rangiem)",
                    "τ-b Кендалла (устойчив к связям)"),
    "block.batch_with_covariates": (
        "Adjusting for covariates works for one outcome at a time; remove the covariates or choose one outcome.",
        "Korekcija ar kovariātēm darbojas vienam rezultātam; noņemiet kovariātes vai izvēlieties vienu rezultātu.",
        "Поправка на ковариаты работает для одной зависимой переменной; уберите ковариаты или выберите одну переменную."),
    "block.batch_nominal_outcomes": (
        "A nominal outcome cannot be compared this way; compare categories with the chi-square question instead.",
        "Nominālu rezultātu tā salīdzināt nevar; kategorijas salīdziniet ar hī kvadrāta jautājumu.",
        "Номинальную переменную так сравнить нельзя; для категорий используйте вопрос с хи-квадратом."),
    "block.two_groups_for_omnibus": (
        "{name} has two groups ({labels}). A comparison of 3–8 groups does not apply; compare two independent groups instead (Welch t or Mann–Whitney U).",
        "{name} ir divas grupas ({labels}). Salīdzinājums 3–8 grupām neder; salīdziniet divas neatkarīgas grupas (Velča t vai Manna–Vitnija U).",
        "В {name} две группы ({labels}). Сравнение 3–8 групп здесь не подходит; сравните две независимые группы (t-критерий Уэлча или U-критерий Манна–Уитни)."),
    "block.group_too_small": (
        "{name}: these groups have fewer than {minimum} values: {groups}. They cannot be compared.",
        "{name}: šajās grupās ir mazāk nekā {minimum} vērtības: {groups}. Tās nevar salīdzināt.",
        "{name}: в этих группах меньше {minimum} значений: {groups}. Их нельзя сравнить."),
    "block.small_groups_parametric": (
        "In this program ANOVA needs at least five values in every group; {name} has {groups}. "
        "Kruskal–Wallis accepts smaller groups and reports a permutation p-value, but it "
        "compares ranks, not means.",
        "Šajā programmā ANOVA vajag vismaz piecas vērtības katrā grupā; {name}: {groups}. "
        "Kraskela–Volisa tests pieņem arī mazākas grupas un rāda permutāciju p vērtību, bet tas "
        "salīdzina rangus, nevis vidējos.",
        "В этой программе для ANOVA нужно минимум пять значений в каждой группе; в {name}: "
        "{groups}. Критерий Краскела–Уоллиса принимает и меньшие группы и показывает "
        "перестановочное p, но сравнивает ранги, а не средние."),
    "warn.small_groups_permutation": (
        "Small groups in {name}: {groups}. Kruskal–Wallis is used with a permutation p-value; "
        "results involving these groups are exploratory.",
        "Mazas grupas mainīgajā {name}: {groups}. Kraskela–Volisa testam izmanto permutāciju p "
        "vērtību; rezultāti par šīm grupām ir izpētes rakstura.",
        "Малые группы в {name}: {groups}. Для критерия Краскела–Уоллиса используется "
        "перестановочное p; выводы об этих группах носят поисковый характер."),
    "warn.unequal_groups": (
        "Very unequal group sizes in {name} ({sizes}); the comparison is dominated by the largest group.",
        "Ļoti nevienādi grupu lielumi mainīgajā {name} ({sizes}); salīdzinājumu nosaka lielākā grupa.",
        "Сильно неравные размеры групп в {name} ({sizes}); сравнение определяется самой большой группой."),
    "why.small_groups_rank": (
        "This program runs ANOVA only when every group has at least five values; {name} has "
        "{groups}. Kruskal–Wallis with a permutation p-value is offered instead. It compares "
        "ranks, not means, and a small group alone is no reason to prefer it. Results for these "
        "groups are exploratory.",
        "Šī programma ANOVA veic tikai tad, ja katrā grupā ir vismaz piecas vērtības; {name}: "
        "{groups}. Tās vietā tiek piedāvāts Kraskela–Volisa tests ar permutāciju p vērtību. Tas "
        "salīdzina rangus, nevis vidējos, un maza grupa pati par sevi nav iemesls to izvēlēties. "
        "Rezultāti par šīm grupām ir izpētes rakstura.",
        "Эта программа выполняет ANOVA, только если в каждой группе не меньше пяти значений; в "
        "{name}: {groups}. Вместо него предлагается критерий Краскела–Уоллиса с перестановочным "
        "p. Он сравнивает ранги, а не средние, и малая группа сама по себе не причина выбирать "
        "его. Выводы об этих группах носят поисковый характер."),
    "block.group_count": ("{name} has {count} groups; this question needs 2–8 groups.",
                          "{name} ir {count} grupas; šim jautājumam vajag 2–8 grupas.",
                          "У {name} групп: {count}; для этого вопроса нужно 2–8 групп."),
    "block.group_quantitative": ("{name} is quantitative. Choose a categorical group variable, or use “Relationship between two variables”.",
                                 "{name} ir kvantitatīvs. Izvēlieties kategoriālu grupu mainīgo vai izmantojiet “Divu mainīgo sakarība”.",
                                 "{name} — количественная переменная. Выберите категориальную группирующую переменную или вопрос «Связь двух переменных»."),
    "block.mixed_levels": ("Repeated measurements must share one confirmed measurement level.",
                           "Atkārtotajiem mērījumiem jābūt ar vienu apstiprinātu mērījuma līmeni.",
                           "Повторные измерения должны иметь один подтверждённый уровень измерения."),
    "block.nominal_repeated": (
        "Repeated categories are compared for two measurements with the same two categories "
        "(McNemar). For more measurements or categories the program has no test.",
        "Atkārtotas kategorijas salīdzina diviem mērījumiem ar tām pašām divām kategorijām "
        "(Maknemara tests). Vairāk mērījumiem vai kategorijām programmā testa nav.",
        "Повторные категории сравниваются для двух измерений с одними и теми же двумя категориями "
        "(Мак-Немар). Для большего числа измерений или категорий критерия в программе нет."),
    "block.nominal_relation": ("A relationship with a nominal variable is a group comparison or a chi-square question.",
                               "Sakarība ar nominālu mainīgo ir grupu salīdzinājuma vai hī kvadrāta jautājums.",
                               "Связь с номинальной переменной — это вопрос сравнения групп или хи-квадрата."),
    "block.outcome_scale": ("{name} must be quantitative (or coded 0/1 for logistic regression).",
                            "{name} jābūt kvantitatīvam (vai kodētam 0/1 loģistiskajai regresijai).",
                            "{name} должна быть количественной (или 0/1 для логистической регрессии)."),
    "block.goal": ("Choose what you want to find out.", "Izvēlieties, ko vēlaties noskaidrot.",
                   "Выберите, что вы хотите выяснить."),
})


# Answer types (questionnaire builder).
T.update({
    "kind.single_choice": ("Single choice", "Viena izvēle", "Один вариант"),
    "kind.multiple_choice": ("Multiple choices", "Vairākas izvēles", "Несколько вариантов"),
    "kind.likert5": ("Rating 1–5", "Vērtējums 1–5", "Оценка 1–5"),
    "kind.likert7": ("Rating 1–7", "Vērtējums 1–7", "Оценка 1–7"),
    "kind.rating_scale": ("Rating scale (custom codes)", "Vērtējuma skala (savi kodi)",
                          "Шкала оценки (свои коды)"),
    "kind.yes_no": ("Yes / No", "Jā / Nē", "Да / Нет"),
    "kind.number": ("Number", "Skaitlis", "Число"),
    "kind.short_text": ("Short text", "Īss teksts", "Короткий текст"),
    "kind.long_text": ("Long text", "Garš teksts", "Длинный текст"),
    "kind.date": ("Date", "Datums", "Дата"),
    "kind.consent": ("Consent", "Piekrišana", "Согласие"),
})


# Scales and psychometrics (Stage 36.3).
T.update({
    "why.item_diagnostics": (
        "One result gives Cronbach’s α with its interval, one-factor ω with its stated assumptions and every item’s statistics: item–total correlation, α and ω if the item were deleted, distribution, floor and ceiling, and items that look reverse-keyed but not recoded. Nothing is deleted or recoded.",
        "Viens rezultāts sniedz Kronbaha α ar intervālu, viena faktora ω ar norādītajiem pieņēmumiem un katra jautājuma statistiku: korelāciju ar kopsummu, α un ω bez jautājuma, sadalījumu, grīdas un griestu efektu, kā arī jautājumus, kas izskatās apgriezti, bet nav pārkodēti. Nekas netiek dzēsts vai pārkodēts.",
        "Один результат даёт α Кронбаха с интервалом, однофакторную ω с указанными допущениями и статистику каждого пункта: корреляцию с итогом, α и ω без пункта, распределение, эффекты пола и потолка, а также пункты, похожие на обратные, но не перекодированные. Ничего не удаляется и не перекодируется."),
    "why.item_diagnostics_many": (
        "{count} items: α and every item’s statistics are calculated; the validated one-factor ω accepts 3–12 items, so ω is reported as not calculated, with the reason.",
        "{count} jautājumi: aprēķina α un katra jautājuma statistiku; pārbaudītā viena faktora ω pieņem 3–12 jautājumus, tāpēc ω norāda kā neaprēķinātu ar iemeslu.",
        "Пунктов: {count}. Рассчитываются α и статистика каждого пункта; проверенная однофакторная ω принимает 3–12 пунктов, поэтому ω указывается как не рассчитанная, с причиной."),
    "alt.omega_only": (
        "McDonald’s ω with item loadings only (the earlier analysis)",
        "Tikai Makdonalda ω ar jautājumu slodzēm (iepriekšējā analīze)",
        "Только ω Макдональда с нагрузками пунктов (прежний анализ)"),
    "groups.title": ("Create groups from a scale", "Izveidot grupas no skalas",
                     "Создать группы по шкале"),
    "groups.subtitle": (
        "A new categorical variable from a quantitative score, with a preview of every group. The score itself is not changed and the rule is kept in the project’s history.",
        "Jauns kategoriāls mainīgais no kvantitatīva rādītāja ar katras grupas priekšskatījumu. Pats rādītājs netiek mainīts, un likums tiek saglabāts projekta vēsturē.",
        "Новая категориальная переменная по количественному показателю с предпросмотром каждой группы. Сам показатель не меняется, правило сохраняется в истории проекта."),
    "groups.source": ("Scale", "Skala", "Шкала"),
    "groups.choose_source": ("Choose the score whose values should form the groups.",
                             "Izvēlieties rādītāju, kura vērtības veidos grupas.",
                             "Выберите показатель, значения которого образуют группы."),
    "groups.method": ("Rule", "Likums", "Правило"),
    "groups.method.documented": ("Documented cut points", "Dokumentēti sliekšņi",
                                 "Пороги из методики"),
    "groups.method.custom": ("My own ranges", "Savi diapazoni", "Свои диапазоны"),
    "groups.method.quantile": ("Equal-sized groups (quantiles)", "Vienāda lieluma grupas (kvantiles)",
                               "Равные по численности группы (квантили)"),
    "groups.method.equal_width": ("Equal-width intervals", "Vienāda platuma intervāli",
                                  "Интервалы равной ширины"),
    "groups.k": ("Number of groups", "Grupu skaits", "Число групп"),
    "groups.cuts": ("Cut points (comma-separated)", "Sliekšņi (atdalīti ar komatu)",
                    "Пороги (через точку с запятой или запятую)"),
    "groups.cuts_hint": ("e.g. 39; 59", "piem., 39; 59", "напр., 39; 59"),
    "groups.labels": ("Group names (one more than cut points)",
                      "Grupu nosaukumi (par vienu vairāk nekā sliekšņu)",
                      "Названия групп (на одно больше, чем порогов)"),
    "groups.closed": ("A value exactly on a cut point goes to", "Vērtība tieši uz sliekšņa pieder",
                      "Значение ровно на пороге относится к"),
    "groups.closed.right": ("the lower group", "zemākajai grupai", "нижней группе"),
    "groups.closed.left": ("the upper group", "augstākajai grupai", "верхней группе"),
    "groups.citation": ("Source of the cut points (manual, edition, page)",
                        "Sliekšņu avots (rokasgrāmata, izdevums, lappuse)",
                        "Источник порогов (руководство, издание, страница)"),
    "groups.target": ("Name of the new variable", "Jaunā mainīgā nosaukums",
                      "Имя новой переменной"),
    "groups.preview": ("Preview", "Priekšskatījums", "Предпросмотр"),
    "groups.col.group": ("Group", "Grupa", "Группа"),
    "groups.col.range": ("Range", "Diapazons", "Диапазон"),
    "groups.col.n": ("N", "N", "N"),
    "groups.col.percent": ("%", "%", "%"),
    "groups.counts": ("{valid} values grouped · {missing} missing · {outside} outside every group",
                      "{valid} vērtības grupētas · {missing} trūkst · {outside} ārpus grupām",
                      "сгруппировано значений: {valid} · пропусков: {missing} · вне групп: {outside}"),
    "groups.create": ("Create the variable", "Izveidot mainīgo", "Создать переменную"),
    "groups.created": (
        "{target} was created from {source}: {groups}. {source} itself is unchanged; the rule is in the project’s history.",
        "{target} izveidots no {source}: {groups}. Pats {source} nav mainīts; likums ir projekta vēsturē.",
        "Переменная {target} создана по {source}: {groups}. Сама {source} не изменена; правило сохранено в истории проекта."),
    "groups.invalid": ("These groups cannot be created: {reason}", "Šīs grupas nevar izveidot: {reason}",
                       "Эти группы нельзя создать: {reason}"),
    "groups.need_citation": (
        "Name the source of documented cut points (manual, edition, page).",
        "Norādiet dokumentēto sliekšņu avotu (rokasgrāmata, izdevums, lappuse).",
        "Укажите источник порогов из методики (руководство, издание, страница)."),
    "groups.need_cuts": ("Type the cut points, for example 39; 59.",
                         "Ierakstiet sliekšņus, piemēram, 39; 59.",
                         "Введите пороги, например 39; 59."),
    "groups.existing": (
        "{name} already groups {source} ({categories}). You can use it directly instead of creating new groups.",
        "{name} jau grupē {source} ({categories}). To var izmantot uzreiz, neveidojot jaunas grupas.",
        "{name} уже группирует {source} ({categories}). Её можно использовать сразу, не создавая новые группы."),
    "groups.use_existing": ("Compare groups by {name}", "Salīdzināt grupas pēc {name}",
                            "Сравнить группы по {name}"),
    "groups.no_scale": ("Confirm a quantitative variable first (Variables).",
                        "Vispirms apstipriniet kvantitatīvu mainīgo (Mainīgie).",
                        "Сначала подтвердите количественную переменную (Переменные)."),
    "groups.statement.documented": (
        "Cut points as entered by the researcher from: {source}. This program has not checked them; verify them against the instrument’s manual (edition, scoring and population) before reporting the groups as the manual’s categories.",
        "Sliekšņi, kā tos ievadījis pētnieks no: {source}. Programma tos nav pārbaudījusi; pirms grupas ziņojat kā rokasgrāmatas kategorijas, salīdziniet tās ar instrumenta rokasgrāmatu (izdevums, vērtēšana un populācija).",
        "Пороги введены исследователем по источнику: {source}. Программа их не проверяла; сверьте их с руководством к методике (издание, подсчёт, выборка), прежде чем называть группы категориями методики."),
    "groups.statement.custom": (
        "Researcher-defined ranges{note}. They are not clinical norms or validated cut-offs; report how and why they were chosen.",
        "Pētnieka noteikti diapazoni{note}. Tie nav kliniskās normas vai validēti sliekšņi; aprakstiet, kā un kāpēc tie izvēlēti.",
        "Диапазоны, заданные исследователем{note}. Это не клинические нормы и не валидированные пороги; опишите, как и почему они выбраны."),
    "groups.statement.quantile": (
        "Data-derived groups: sample quantiles of the {n} values of {name} in this dataset (cut points {cuts}). They depend on this sample and are not norms; another sample would give other cut points.",
        "No datiem iegūtas grupas: izlases kvantiles {n} vērtībām mainīgajā {name} šajā datu kopā (sliekšņi {cuts}). Tās atkarīgas no šīs izlases un nav normas; citai izlasei sliekšņi būtu citi.",
        "Группы по данным: выборочные квантили {n} значений {name} в этом наборе (пороги {cuts}). Они зависят от этой выборки и не являются нормами; в другой выборке пороги будут иными."),
    "groups.statement.equal_width": (
        "Data-derived groups: {k} intervals of equal width from {low} to {high} ({span}). They are not norms.",
        "No datiem iegūtas grupas: {k} vienāda platuma intervāli no {low} līdz {high} ({span}). Tās nav normas.",
        "Группы по данным: {k} интервала(ов) равной ширины от {low} до {high} ({span}). Это не нормы."),
    "groups.empty": ("Group “{label}” {interval} has no values.",
                     "Grupā “{label}” {interval} nav vērtību.",
                     "В группе «{label}» {interval} нет значений."),
    "groups.small": (
        "Group “{label}” {interval} has only {n} value(s), fewer than {minimum}; comparisons involving it are unstable.",
        "Grupā “{label}” {interval} ir tikai {n} vērtība(s), mazāk nekā {minimum}; salīdzinājumi ar to ir nestabili.",
        "В группе «{label}» {interval} только {n} знач., меньше {minimum}; сравнения с ней неустойчивы."),
    "groups.out_of_range": (
        "{n} value(s) of {name} fall outside every group; they will be missing in the new variable.",
        "{n} {name} vērtība(s) neietilpst nevienā grupā; jaunajā mainīgajā tās būs trūkstošas.",
        "{n} знач. {name} не попадают ни в одну группу; в новой переменной они будут пропусками."),
    "groups.missing": ("{n} value(s) of {name} are missing; they stay missing.",
                       "{n} {name} vērtība(s) trūkst; tās paliek trūkstošas.",
                       "{n} знач. {name} пропущены и остаются пропусками."),
    "groups.non_numeric": (
        "{n} non-numeric value(s) of {name} cannot be grouped; they will be missing in the new variable.",
        "{n} neskaitliskas {name} vērtības nevar grupēt; jaunajā mainīgajā tās būs trūkstošas.",
        "{n} нечисловых знач. {name} нельзя сгруппировать; в новой переменной они будут пропусками."),
    "groups.overlap": (
        "The ranges of “{first}” and “{second}” overlap ({detail}): a value there would belong to both groups. Make one bound exclusive or move it.",
        "Diapazoni “{first}” un “{second}” pārklājas ({detail}): vērtība tur piederētu abām grupām. Padariet vienu robežu neiekļaujošu vai pārvietojiet to.",
        "Диапазоны «{first}» и «{second}» перекрываются ({detail}): значение там попало бы в обе группы. Сделайте одну границу невключающей или сдвиньте её."),
    "groups.overlap_values": ("{n} value(s) of {name} fall into more than one range.",
                              "{n} {name} vērtība(s) iekrīt vairākos diapazonos.",
                              "{n} знач. {name} попадают более чем в один диапазон."),
    "groups.gap": ("No group covers {detail}; such values would be missing in the new variable.",
                   "Neviena grupa neaptver {detail}; šādas vērtības jaunajā mainīgajā būtu trūkstošas.",
                   "Ни одна группа не охватывает {detail}; такие значения станут пропусками."),
    "groups.quantile_ties": (
        "Cut point {cut} falls on {ties} tied values of {name}; all of them go to “{label}”, so the groups are unequal ({sizes}).",
        "Slieksnis {cut} iekrīt {ties} vienādās {name} vērtībās; tās visas nonāk grupā “{label}”, tāpēc grupas ir nevienādas ({sizes}).",
        "Порог {cut} приходится на {ties} одинаковых значений {name}; все они попадают в «{label}», поэтому группы неравны ({sizes})."),
    "groups.non_integer_threshold": (
        "Threshold {value} is not a whole number, but every value of {name} is: no value can equal it, so whether it is inclusive makes no difference. If the source gives thresholds for another scoring (for example a mean instead of a sum), convert them first.",
        "Slieksnis {value} nav vesels skaitlis, bet visas {name} vērtības ir: neviena vērtība nevar būt tam vienāda, tāpēc iekļaušanai nav nozīmes. Ja avots dod sliekšņus citai vērtēšanai (piemēram, vidējam, nevis summai), vispirms tos pārrēķiniet.",
        "Порог {value} — не целое число, а все значения {name} целые: ни одно не может ему равняться, поэтому включение границы не важно. Если источник даёт пороги для другого подсчёта (например, среднего вместо суммы), сначала пересчитайте их."),
    "groups.no_integer_in_range": (
        "Group “{label}” {interval} cannot contain any whole-number value, and every value of {name} is a whole number.",
        "Grupā “{label}” {interval} nevar būt neviena vesela skaitļa vērtība, bet visas {name} vērtības ir veseli skaitļi.",
        "Группа «{label}» {interval} не может содержать целых значений, а все значения {name} целые."),
})


# Research report builder (Stage 36.6).
T.update({
    "reports.language": ("Report language", "Atskaites valoda", "Язык отчёта"),
    "reports.structure": ("Report structure", "Atskaites struktūra", "Структура отчёта"),
    "reports.structure_hint": (
        "The report follows the order of a study write-up. Sections without content are left out; untick a section to leave it out yourself.",
        "Atskaite seko pētījuma apraksta secībai. Sadaļas bez satura tiek izlaistas; noņemiet atzīmi, lai sadaļu izlaistu pats.",
        "Отчёт следует порядку описания исследования. Разделы без содержания не включаются; снимите отметку, чтобы исключить раздел самостоятельно."),
    "reports.section_title": ("the title page", "titullapa", "титульный лист"),
    "reports.section_items": ("{count} parts", "{count} daļas", "частей: {count}"),
    "reports.section_empty": ("nothing to report yet", "vēl nav ko ziņot", "пока нечего включить"),
    "reports.section_off": ("left out", "izlaista", "исключён"),
    "reports.versions": (
        "The chosen results come from {count} versions of the data. The report names the version of every result and does not combine them into one finding.",
        "Izvēlētie rezultāti iegūti no {count} datu versijām. Atskaite norāda katra rezultāta versiju un neapvieno tos vienā secinājumā.",
        "Выбранные результаты получены на {count} версиях данных. В отчёте у каждого результата указана версия, и они не объединяются в один вывод."),
})


# Chart Studio (Stage 36.4).
T.update({
    "nav.charts": ("Chart Studio", "Diagrammu studija", "Редактор графиков"),
    "chart.title": ("Chart Studio", "Diagrammu studija", "Редактор графиков"),
    "chart.subtitle": (
        "Change how a result is shown. Charts are drawn from the values the result was calculated on: the analysis is not run again and no number changes.",
        "Mainiet, kā rezultāts tiek parādīts. Diagrammas zīmē no vērtībām, ar kurām rezultāts aprēķināts: analīzi neveic atkārtoti, un neviens skaitlis nemainās.",
        "Измените вид результата. Графики строятся по значениям, на которых он рассчитан: анализ не выполняется заново, ни одно число не меняется."),
    "chart.empty.title": ("No results to chart yet", "Vēl nav rezultātu diagrammām",
                          "Пока нет результатов для графиков"),
    "chart.empty.body": ("Run an analysis first; its charts open here.",
                         "Vispirms veiciet analīzi; tās diagrammas atvērsies šeit.",
                         "Сначала выполните анализ; его графики откроются здесь."),
    "chart.result": ("Result", "Rezultāts", "Результат"),
    "chart.open": ("Edit chart", "Rediģēt diagrammu", "Редактировать график"),
    "chart.back": ("Back to the result", "Atpakaļ uz rezultātu", "Назад к результату"),
    "chart.recalculate": ("Recalculate the result", "Pārrēķināt rezultātu", "Пересчитать результат"),
    "chart.no_data": (
        "Open the dataset of this result to prepare its charts.",
        "Atveriet šī rezultāta datu kopu, lai sagatavotu tā diagrammas.",
        "Откройте набор данных этого результата, чтобы подготовить его графики."),
    "chart.data_changed": (
        "The data on screen are not the version this result was calculated on, so its charts would show other values than its numbers. Recalculate the result first.",
        "Ekrānā esošie dati nav tā versija, ar kuru rezultāts aprēķināts, tāpēc diagrammas rādītu citas vērtības nekā tā skaitļi. Vispirms pārrēķiniet rezultātu.",
        "Данные на экране — не та версия, на которой рассчитан результат: графики показали бы другие значения, чем его числа. Сначала пересчитайте результат."),
    "chart.no_numeric": (
        "This result has no numeric variable to draw; its own figure is in Results.",
        "Šim rezultātam nav skaitliska mainīgā, ko attēlot; tā attēls ir sadaļā Rezultāti.",
        "У этого результата нет числовой переменной для графика; его рисунок есть в «Результатах»."),
    "chart.not_drawable": ("These values cannot be drawn: {reason}",
                           "Šīs vērtības nevar attēlot: {reason}",
                           "Эти значения нельзя изобразить: {reason}"),
    "chart.invalid": ("This change cannot be drawn: {reason}", "Šīs izmaiņas nevar attēlot: {reason}",
                      "Это изменение нельзя изобразить: {reason}"),
    "chart.not_a_number": ("Type a number (for example 10 or 7.5).",
                           "Ierakstiet skaitli (piemēram, 10 vai 7,5).",
                           "Введите число (например, 10 или 7,5)."),
    "chart.version_unknown": (
        "This result does not record which version of the data it was calculated on, so its charts cannot be checked against its numbers. Recalculate the result to edit its charts.",
        "Šis rezultāts nefiksē, ar kuru datu versiju tas aprēķināts, tāpēc tā diagrammas nevar pārbaudīt pret skaitļiem. Pārrēķiniet rezultātu, lai rediģētu diagrammas.",
        "У этого результата не записана версия данных, на которых он рассчитан, поэтому графики нельзя сверить с его числами. Пересчитайте результат, чтобы редактировать графики."),
    "chart.limits_pair": ("Give both ends of an axis range, or leave both empty.",
                          "Norādiet abus ass diapazona galus vai atstājiet abus tukšus.",
                          "Укажите обе границы оси или оставьте обе пустыми."),
    "chart.views": ("Views", "Skati", "Варианты"),
    "chart.view": ("View {number}", "{number}. skats", "Вариант {number}"),
    "chart.add_view": ("New view", "Jauns skats", "Новый вариант"),
    "chart.remove_view": ("Remove this view", "Noņemt šo skatu", "Удалить этот вариант"),
    "chart.kind": ("Chart type", "Diagrammas veids", "Тип графика"),
    "chart.kind.histogram": ("Histogram", "Histogramma", "Гистограмма"),
    "chart.kind.frequency_polygon": ("Frequency polygon", "Biežumu poligons", "Полигон частот"),
    "chart.kind.boxplot": ("Boxplot", "Kastes diagramma", "Ящичковая диаграмма"),
    "chart.kind.multi_boxplot": ("Multi-boxplot", "Vairākas kastes diagrammas",
                                 "Несколько ящичковых диаграмм"),
    "chart.kind.violin": ("Violin plot", "Vijoles diagramma", "Скрипичная диаграмма"),
    "chart.kind.scatter": ("Scatterplot", "Izkliedes diagramma", "Диаграмма рассеяния"),
    "chart.kind.heatmap": ("Correlation heatmap", "Korelāciju siltumkarte",
                           "Тепловая карта корреляций"),
    "chart.kind.qq": ("Normal Q–Q plot", "Normālā Q–Q diagramma", "Нормальный Q–Q график"),
    "chart.kind.line": ("Line across ordered groups", "Līnija pa sakārtotām grupām",
                        "Линия по упорядоченным группам"),
    "chart.kind.faceted": ("Small multiples", "Mazo paneļu sērija", "Серия малых панелей"),
    "chart.variables": ("What the chart shows", "Ko diagramma rāda", "Что показывает график"),
    "chart.x": ("X axis", "X ass", "Ось X"),
    "chart.y": ("Y axis", "Y ass", "Ось Y"),
    "chart.group": ("Split by {group}", "Sadalīt pēc {group}", "Разделить по {group}"),
    "chart.layout": ("Layout", "Izkārtojums", "Компоновка"),
    "chart.layout.single": ("One chart", "Viena diagramma", "Один график"),
    "chart.layout.panels": ("Panels", "Paneļi", "Панели"),
    "chart.layout.sequential": ("One at a time", "Pa vienai", "По одной"),
    "chart.layout.by_group": ("By group", "Pa grupām", "По группам"),
    "chart.density": ("Curve", "Līkne", "Кривая"),
    "chart.density.none": ("None", "Nav", "Нет"),
    "chart.density.kde": ("Kernel density", "Kodola blīvuma novērtējums", "Ядерная оценка плотности"),
    "chart.density.normal": ("Normal curve", "Normālā līkne", "Нормальная кривая"),
    "chart.trend": ("Trend", "Tendence", "Тренд"),
    "chart.trend.none": ("None", "Nav", "Нет"),
    "chart.trend.ols": ("Linear (OLS)", "Lineāra (MKM)", "Линейный (МНК)"),
    "chart.trend.lowess": ("LOWESS curve", "LOWESS līkne", "Кривая LOWESS"),
    "chart.method": ("Coefficient", "Koeficients", "Коэффициент"),
    "chart.facet": ("Panels show", "Paneļos", "На панелях"),
    "chart.facet.histogram": ("Histograms", "Histogrammas", "Гистограммы"),
    "chart.facet.boxplot": ("Boxplots", "Kastes diagrammas", "Ящичковые диаграммы"),
    "chart.points": ("Show individual observations", "Rādīt atsevišķos novērojumus",
                     "Показывать отдельные наблюдения"),
    "chart.outliers": ("Mark outliers", "Atzīmēt izlēcējus", "Отмечать выбросы"),
    "chart.standardize": (
        "Show z-scores (an explicit transformation, not the raw scale)",
        "Rādīt z vērtības (skaidri norādīta transformācija, nevis sākotnējā skala)",
        "Показывать z-оценки (явное преобразование, а не исходная шкала)"),
    "chart.order": (
        "Order of the levels: the line connects them in this order, so check it.",
        "Līmeņu secība: līnija tos savieno šajā secībā, tāpēc pārbaudiet to.",
        "Порядок уровней: линия соединяет их в этом порядке, проверьте его."),
    "chart.move_up": ("Move up", "Pārvietot uz augšu", "Переместить вверх"),
    "chart.move_down": ("Move down", "Pārvietot uz leju", "Переместить вниз"),
    "chart.preview": ("Preview", "Priekšskatījums", "Предпросмотр"),
    "chart.figure_of": ("Figure {index} of {count}", "{index}. attēls no {count}",
                        "Рисунок {index} из {count}"),
    "chart.previous": ("Previous figure", "Iepriekšējais attēls", "Предыдущий рисунок"),
    "chart.next": ("Next figure", "Nākamais attēls", "Следующий рисунок"),
    "chart.alt": ("Text alternative: {text}", "Teksta alternatīva: {text}",
                  "Текстовое описание: {text}"),
    "chart.warnings": ("Check before using this chart", "Pārbaudiet pirms izmantošanas",
                       "Проверьте перед использованием"),
    "chart.unchanged": (
        "Only the chart changed: the analysis was not run again and the result's numbers are unchanged.",
        "Mainījās tikai diagramma: analīze netika veikta atkārtoti, un rezultāta skaitļi nav mainīti.",
        "Изменился только график: анализ не выполнялся заново, числа результата не изменились."),
    "chart.appearance": ("Appearance", "Izskats", "Оформление"),
    "chart.appearance_hint": (
        "Title, labels, colours, font, size, axes and APA style. Typed changes are shown when you leave a field or press Apply.",
        "Virsraksts, nosaukumi, krāsas, fonts, izmērs, asis un APA stils. Ierakstītās izmaiņas parādās, kad atstājat lauku vai nospiežat Lietot.",
        "Заголовок, подписи, цвета, шрифт, размер, оси и стиль APA. Введённое применяется при выходе из поля или по кнопке «Применить»."),
    "chart.title_field": ("Title", "Virsraksts", "Заголовок"),
    "chart.xlabel": ("X-axis label", "X ass nosaukums", "Подпись оси X"),
    "chart.ylabel": ("Y-axis label", "Y ass nosaukums", "Подпись оси Y"),
    "chart.note": ("Note (empty: automatic APA note)", "Piezīme (tukša: automātiska APA piezīme)",
                   "Примечание (пусто: автоматическое примечание APA)"),
    "chart.legend": ("Legend", "Leģenda", "Легенда"),
    "chart.legend.auto": ("Automatic", "Automātiski", "Автоматически"),
    "chart.legend.outside": ("Outside the plot", "Ārpus diagrammas", "Вне графика"),
    "chart.legend.upper_right": ("Top right", "Augšā pa labi", "Вверху справа"),
    "chart.legend.upper_left": ("Top left", "Augšā pa kreisi", "Вверху слева"),
    "chart.legend.lower_right": ("Bottom right", "Apakšā pa labi", "Внизу справа"),
    "chart.legend.lower_left": ("Bottom left", "Apakšā pa kreisi", "Внизу слева"),
    "chart.legend.hidden": ("Hidden", "Paslēpta", "Скрыта"),
    "chart.palette": ("Colours", "Krāsas", "Цвета"),
    "chart.palette.scientific_blue": ("Scientific blue", "Zinātniskā zilā", "Научная синяя"),
    "chart.palette.okabe_ito": ("Okabe–Ito (colour-blind safe)", "Okabe–Ito (droša daltoniķiem)",
                                "Окабе–Ито (для цветовой слепоты)"),
    "chart.palette.tol_muted": ("Muted (Tol)", "Klusinātā (Tol)", "Приглушённая (Tol)"),
    "chart.palette.grayscale": ("Grayscale for print", "Pelēktoņi drukai", "Оттенки серого для печати"),
    "chart.font": ("Font", "Fonts", "Шрифт"),
    "chart.font_size": ("Font size (pt)", "Fonta lielums (pt)", "Размер шрифта (пт)"),
    "chart.width": ("Width (in)", "Platums (collas)", "Ширина (дюймы)"),
    "chart.height": ("Height (in)", "Augstums (collas)", "Высота (дюймы)"),
    "chart.dpi": ("Resolution (dpi)", "Izšķirtspēja (dpi)", "Разрешение (dpi)"),
    "chart.number_format": ("Decimals", "Decimāldaļas", "Знаки после запятой"),
    "chart.figure_number": ("Figure number", "Attēla numurs", "Номер рисунка"),
    "chart.limits": ("Axis limits (empty: automatic)", "Asu robežas (tukšas: automātiski)",
                     "Границы осей (пусто: автоматически)"),
    "chart.xmin": ("X from", "X no", "X от"),
    "chart.xmax": ("X to", "X līdz", "X до"),
    "chart.ymin": ("Y from", "Y no", "Y от"),
    "chart.ymax": ("Y to", "Y līdz", "Y до"),
    "chart.grid": ("Grid lines", "Režģa līnijas", "Линии сетки"),
    "chart.apa": ("APA style (italic title, note)", "APA stils (slīpraksta virsraksts, piezīme)",
                  "Стиль APA (заголовок курсивом, примечание)"),
    "chart.apply": ("Apply", "Lietot", "Применить"),
    "chart.copy": ("Copy image", "Kopēt attēlu", "Копировать изображение"),
    "chart.save_png": ("Save PNG…", "Saglabāt PNG…", "Сохранить PNG…"),
    "chart.save_svg": ("Save SVG…", "Saglabāt SVG…", "Сохранить SVG…"),
    "chart.save_pdf": ("Save PDF…", "Saglabāt PDF…", "Сохранить PDF…"),
    "chart.report_add": ("Use in Word report", "Izmantot Word atskaitē", "Использовать в отчёте Word"),
    "chart.report_on": ("Used in the Word report", "Izmantots Word atskaitē",
                        "Используется в отчёте Word"),
    "chart.report_added": (
        "This chart will be the result's figure in the Word report; its title and note are editable text there.",
        "Šī diagramma būs rezultāta attēls Word atskaitē; tās virsraksts un piezīme tur ir rediģējams teksts.",
        "Этот график станет рисунком результата в отчёте Word; заголовок и примечание там можно редактировать."),
    "chart.report_removed": ("The Word report uses the result's own figure again.",
                             "Word atskaite atkal izmanto rezultāta paša attēlu.",
                             "В отчёте Word снова используется собственный рисунок результата."),
    "chart.copied": (
        "Copied as an image ({width} × {height} px). Paste it into Word or another program.",
        "Nokopēts kā attēls ({width} × {height} px). Ielīmējiet to Word vai citā programmā.",
        "Скопировано как изображение ({width} × {height} пикс.). Вставьте его в Word или другую программу."),
    "chart.copy_failed": ("The image could not be copied ({reason}). Save it as PNG instead.",
                          "Attēlu neizdevās nokopēt ({reason}). Saglabājiet to kā PNG.",
                          "Не удалось скопировать изображение ({reason}). Сохраните его как PNG."),
    "chart.copy_unavailable": (
        "Copying images is not available on this system ({reason}). Save the chart as PNG instead.",
        "Attēlu kopēšana šajā sistēmā nav pieejama ({reason}). Saglabājiet diagrammu kā PNG.",
        "Копирование изображений в этой системе недоступно ({reason}). Сохраните график как PNG."),
    "chart.saved_in_project": ("Chart settings are saved in the project.",
                               "Diagrammu iestatījumi tiek saglabāti projektā.",
                               "Настройки графиков сохраняются в проекте."),
    "chart.not_saved": (
        "Without an open project, chart settings last until the program closes.",
        "Bez atvērta projekta diagrammu iestatījumi saglabājas līdz programmas aizvēršanai.",
        "Без открытого проекта настройки графиков хранятся до закрытия программы."),
})


# Texts that were written in English in the workspace screens (Stage 36.8
# locale audit, tools/locale_audit.py). Where the classic interface already
# translated the same text, its wording is reused.
T.update({
    "data.opt.sheet": ("Excel worksheet", "Excel lapa", "Лист Excel"),
    "data.opt.header_row": ("Header row (1-based)", "Galvenes rindas numurs (no 1)",
                            "Строка заголовков (с 1)"),
    "data.opt.data_start": ("Data begins at row (optional)", "Datu sākuma rinda (neobligāti)",
                            "Первая строка данных (необязательно)"),
    "data.opt.separator": ("CSV separator", "CSV atdalītājs", "Разделитель CSV"),
    "data.opt.separator.auto": ("Auto detect", "Noteikt automātiski", "Определить автоматически"),
    "data.opt.separator.comma": ("Comma ,", "Komats ,", "Запятая ,"),
    "data.opt.separator.semicolon": ("Semicolon ;", "Semikols ;", "Точка с запятой ;"),
    "data.opt.separator.tab": ("Tab", "Tabulācija", "Табуляция"),
    "data.opt.separator.pipe": ("Pipe |", "Vertikāla svītra |", "Вертикальная черта |"),
    "data.opt.decimal": ("Decimal notation", "Decimālo skaitļu formāts", "Десятичный формат"),
    "data.opt.decimal.auto": ("Auto (conservative)", "Automātiski (piesardzīgi)",
                              "Автоматически (осторожно)"),
    "data.opt.decimal.dot": ("Dot decimal / 1,234.5", "Decimālpunkts / 1,234.5",
                             "Десятичная точка / 1,234.5"),
    "data.opt.decimal.comma": ("Comma decimal / 1.234,5", "Decimālkomats / 1.234,5",
                               "Десятичная запятая / 1.234,5"),
    "data.opt.encoding": ("Text encoding", "Teksta kodējums", "Кодировка текста"),
    "data.opt.encoding.auto": ("Auto detect / UTF-8", "Noteikt automātiski / UTF-8",
                               "Определить автоматически / UTF-8"),
    "data.opt.encoding.cp1257": ("Windows Baltic (CP1257)", "Windows baltiešu (CP1257)",
                                 "Windows, балтийская (CP1257)"),
    "data.opt.encoding.cp1251": ("Windows Cyrillic (CP1251)", "Windows kirilica (CP1251)",
                                 "Windows, кириллица (CP1251)"),
    "data.opt.encoding.cp1252": ("Windows Western (CP1252)", "Windows Rietumeiropas (CP1252)",
                                 "Windows, западноевропейская (CP1252)"),
    "data.opt.missing": ("Missing text markers (semicolon-separated)",
                         "Trūkstošu vērtību marķieri (ar ;)", "Обозначения пропусков (через ;)"),
    "data.path_field": ("Full local file path", "Pilns faila ceļš šajā datorā",
                        "Полный путь к файлу на этом компьютере"),
    "data.values_unique": ("{count} unique", "unikālu vērtību: {count}",
                           "уникальных значений: {count}"),
    "sample.scale": ("Questionnaire scale · two groups", "Anketas skala · divas grupas",
                     "Шкала анкеты · две группы"),
    "sample.survey": ("Small survey", "Neliela aptauja", "Небольшой опрос"),
    "sample.three_groups": ("Three groups", "Trīs grupas", "Три группы"),
    "sample.paired": ("Before / after", "Pirms / pēc", "До / после"),
    "sample.repeated": ("Three occasions", "Trīs mērījumu reizes", "Три измерения"),
    "sample.categorical": ("Two categorical variables", "Divi kategoriāli mainīgie",
                           "Две категориальные переменные"),
    "sample.regression": ("Regression", "Regresija", "Регрессия"),
    "sample.logistic": ("Binary outcome", "Binārs iznākums", "Бинарный исход"),
    "sample.ancova": ("ANCOVA with a covariate", "ANCOVA ar kovariātu", "ANCOVA с ковариатой"),
    "sample.ancova_interaction": ("ANCOVA with interaction", "ANCOVA ar mijiedarbību",
                                  "ANCOVA с взаимодействием"),
    "sample.omega_bootstrap": ("Reliability with bootstrap CI", "Ticamība ar bootstrap TI",
                               "Надёжность с бутстреп-ДИ"),
    "sample.factor": ("Factor analysis", "Faktoru analīze", "Факторный анализ"),
    "page.failed": ("This page could not be shown", "Šo lapu neizdevās parādīt",
                    "Не удалось показать эту страницу"),
    "est.ci_one": ("individual 95% CI", "individuālais 95% TI", "индивидуальный 95% ДИ"),
    "results.family_note": (
        "The adjusted p takes all tests of this result into account; the intervals do not.",
        "Koriģētā p ņem vērā visus šī rezultāta testus; intervāli to neņem vērā.",
        "Скорректированное p учитывает все проверки этого результата; интервалы — нет."),
    "results.table_number": ("Table {number}", "{number}. tabula", "Таблица {number}"),
    "q.template.psychology": ("Psychology / Likert", "Psiholoģija / Likerta skala",
                              "Психология / шкала Лайкерта"),
    "q.template.demographics": ("Demographics", "Demogrāfija", "Демография"),
    "q.template.hr": ("HR / Workplace", "Personāls / darbavieta", "HR / рабочая среда"),
    "q.template.marketing": ("Marketing / Feedback", "Mārketings / atsauksmes",
                             "Маркетинг / отзывы"),
    "q.condition_operator": ("Condition operator", "Nosacījuma operators", "Оператор условия"),
    "q.operator.equals": ("Equals", "Vienāds ar", "Равно"),
    "q.operator.not_equals": ("Not equal", "Nav vienāds ar", "Не равно"),
    "q.operator.greater": ("Greater than", "Lielāks par", "Больше"),
    "q.operator.less": ("Less than", "Mazāks par", "Меньше"),
    "q.scale.agreement": ("Agreement", "Piekrišana", "Согласие"),
    "q.scale.frequency": ("Frequency", "Biežums", "Частота"),
    "q.scale.quality": ("Quality: poor → good", "Kvalitāte: slikti → labi",
                        "Качество: плохо → хорошо"),
    "q.scale.points": ("{scale} · {count} points", "{scale} · {count} punkti",
                       "{scale} · {count} баллов"),
    "q.scale.semantic": ("Semantic differential −3…3", "Semantiskais diferenciālis −3…3",
                         "Семантический дифференциал −3…3"),
    "q.scale.from_draft": ("From this draft: {labels}", "No šī melnraksta: {labels}",
                           "Из этого черновика: {labels}"),
    "imp.reverse_items": ("Reverse-keyed items (as documented)",
                          "Apgriezti vērtējamie jautājumi (kā dokumentēts)",
                          "Обратные пункты (как в методике)"),
})


# Stage 37.0a: the hypothesis workflow (research_workflow.py).
# LV/RU drafts — needs native review (docs/STAGE37_0A_STATUS.md lists the keys).
# H1 drafts are hints: the ‹…› parts show where the researcher's own words go.
T.update({
    "hyp.draft.h1.compare": (
        "For example: ‹outcome› differs between ‹the groups›.",
        "Piemēram: ‹rādītājs› atšķiras starp ‹grupām›.",
        "Например: ‹показатель› различается между ‹группами›."),
    "hyp.draft.h0.compare": (
        "The groups do not differ in the outcome.",
        "Grupas pēc rādītāja neatšķiras.",
        "Группы не различаются по показателю."),
    "hyp.draft.h1.change": (
        "For example: ‹outcome› changes between ‹the measurement occasions›.",
        "Piemēram: ‹rādītājs› mainās starp ‹mērījumu reizēm›.",
        "Например: ‹показатель› меняется между ‹измерениями›."),
    "hyp.draft.h0.change": (
        "The outcome does not change between the measurement occasions.",
        "Rādītājs starp mērījumu reizēm nemainās.",
        "Показатель не меняется между измерениями."),
    "hyp.draft.h1.relate": (
        "For example: ‹first variable› is associated with ‹each of the other variables›.",
        "Piemēram: ‹pirmais mainīgais› ir saistīts ar ‹katru no pārējiem mainīgajiem›.",
        "Например: ‹первая переменная› связана с ‹каждой из остальных переменных›."),
    "hyp.draft.h0.relate": (
        "There is no association (the coefficient is 0 for each pair).",
        "Sakarības nav (katram pārim koeficients ir 0).",
        "Связи нет (коэффициент для каждой пары равен 0)."),
    "hyp.draft.h1.associate": (
        "For example: ‹first category variable› is associated with ‹second category variable›.",
        "Piemēram: ‹pirmais kategoriju mainīgais› ir saistīts ar ‹otro kategoriju mainīgo›.",
        "Например: ‹первая категориальная переменная› связана со ‹второй категориальной переменной›."),
    "hyp.draft.h0.associate": (
        "The two category variables are independent.",
        "Abi kategoriju mainīgie ir neatkarīgi.",
        "Обе категориальные переменные независимы."),
    # Stage 37.0b (review S17): one predictor, the others held constant.
    "hyp.draft.h1.predict": (
        "For example: ‹predictor› predicts ‹outcome› when ‹the other predictors› are held "
        "constant.",
        "Piemēram: ‹prediktors› prognozē ‹rādītāju›, ja ‹pārējie prediktori› ir nemainīgi.",
        "Например: ‹предиктор› предсказывает ‹показатель› при неизменных ‹остальных "
        "предикторах›."),
    "hyp.draft.h0.predict": (
        "The predictor named in H1 is not associated with the outcome when the other predictors "
        "are held constant (its coefficient is 0).",
        "H1 nosauktais prediktors nav saistīts ar rādītāju, ja pārējie prediktori ir nemainīgi "
        "(tā koeficients ir 0).",
        "Предиктор, названный в H1, не связан с показателем при неизменных остальных "
        "предикторах (его коэффициент равен 0)."),
    "hyp.draft.h1.other": (
        "For example: what you expect, in your own words (‹expectation›).",
        "Piemēram: ko jūs sagaidāt, saviem vārdiem (‹sagaidāmais›).",
        "Например: что вы ожидаете, своими словами (‹ожидание›)."),

    # The checks (§7.7). They compare the plan with what was done; none of
    # them says whether a hypothesis holds.
    "check.no_task": (
        "No analysis tests H{h} yet.",
        "Vēl neviena analīze nepārbauda H{h}.",
        "Пока ни один анализ не проверяет H{h}."),
    "check.dir_twosided": (
        "H{h} predicts a direction (“{direction}”), but {method} reports two-sided p-values only. "
        "The result is a two-sided test of H{h}.",
        "H{h} paredz virzienu (“{direction}”), bet {method} sniedz tikai divpusējas p vērtības. "
        "Rezultāts ir H{h} divpusējs tests.",
        "H{h} предсказывает направление («{direction}»), но {method} даёт только двусторонние "
        "p-значения. Результат — двусторонняя проверка H{h}."),
    "check.dir_omnibus": (
        "H{h} predicts a direction (“{direction}”), but {method} tests more than two groups, "
        "occasions or categories at once: its p-value has no direction.",
        "H{h} paredz virzienu (“{direction}”), bet {method} vienlaikus pārbauda vairāk nekā divas "
        "grupas, mērījumu reizes vai kategorijas: tā p vērtībai nav virziena.",
        "H{h} предсказывает направление («{direction}»), но {method} проверяет сразу больше двух "
        "групп, измерений или категорий: у его p-значения нет направления."),
    "check.dir_sign": (
        "{count} of {total} coefficients point against the predicted direction (“{direction}”): "
        "{names}.",
        "{count} no {total} koeficientiem ir pretēji paredzētajam virzienam (“{direction}”): "
        "{names}.",
        "{count} из {total} коэффициентов противоречат предсказанному направлению "
        "(«{direction}»): {names}."),
    "check.family_uncorrected": (
        "{k} tests of one family are run without a multiple-comparison adjustment.",
        "Vienas saimes {k} testi veikti bez daudzkārtējo salīdzinājumu korekcijas.",
        "{k} проверок одного семейства выполнены без поправки на множественные сравнения."),
    "check.family_ok": (
        "{k} tests of one family, adjusted: {adjust}.",
        "Vienas saimes {k} testi ar korekciju: {adjust}.",
        "{k} проверок одного семейства с поправкой: {adjust}."),
    "check.family_split": (
        "The family “{label}” is split over {count} analyses with {total} tests in all: each "
        "analysis adjusts only its own tests.",
        "Saime “{label}” sadalīta starp analīzēm ({count}), kopā testu: {total}. Katra analīze "
        "koriģē tikai savus testus.",
        "Семейство «{label}» разделено между анализами ({count}), всего проверок: {total}. "
        "Каждый анализ корректирует только свои проверки."),
    "check.alpha": (
        "The plan sets α = {plan}; the analysis used α = {analysis}. This version does not pass "
        "the plan's α to the analysis.",
        "Plānā noteikts α = {plan}; analīzē izmantots α = {analysis}. Šī versija plāna α "
        "analīzei nenodod.",
        "В плане задан α = {plan}; в анализе использован α = {analysis}. Эта версия не передаёт "
        "α из плана в анализ."),
    "check.method_differs": (
        "The plan names {planned}; the analysis runs {actual}.",
        "Plānā norādīts {planned}; analīzē izmantots {actual}.",
        "В плане указан метод {planned}; анализ выполняет {actual}."),
    "check.variables_differ": (
        "The analysis uses other variables than the plan. Planned, not used: {missing}. "
        "Used, not planned: {extra}.",
        "Analīzē izmantoti citi mainīgie nekā plānā. Plānoti, bet nav izmantoti: {missing}. "
        "Izmantoti, bet nav plānoti: {extra}.",
        "В анализе другие переменные, чем в плане. Запланированы, но не использованы: "
        "{missing}. Использованы, но не запланированы: {extra}."),
    "check.spec_changed": (
        "The method, its options or the variables changed after the first result for this "
        "hypothesis ({count} results).",
        "Metode, tās iestatījumi vai mainīgie mainīti pēc pirmā rezultāta šai hipotēzei "
        "(rezultāti: {count}).",
        "Метод, его параметры или переменные изменены после первого результата для этой "
        "гипотезы (результатов: {count})."),
    "check.assumptions_open": (
        "{count} assumption check(s) of the latest result are not reviewed.",
        "Pēdējā rezultāta nepārskatītās pieņēmumu pārbaudes: {count}.",
        "Непроверенных допущений последнего результата: {count}."),
    "check.assumptions_ok": (
        "Every assumption check of the latest result is reviewed.",
        "Visas pēdējā rezultāta pieņēmumu pārbaudes ir pārskatītas.",
        "Все допущения последнего результата проверены."),
    "check.result_stale": (
        "The latest result was calculated on data or levels that have changed since.",
        "Pēdējais rezultāts aprēķināts ar datiem vai līmeņiem, kas kopš tā laika mainījušies.",
        "Последний результат рассчитан на данных или уровнях, которые с тех пор изменились."),
    "check.result_ok": (
        "The latest result is up to date.",
        "Pēdējais rezultāts ir aktuāls.",
        "Последний результат актуален."),
    "check.designation_changed": (
        "Priority changed from “{from}” to “{to}” in plan version {version}, after {runs} "
        "result(s). Reason: {reason}",
        "Prioritāte mainīta no “{from}” uz “{to}” plāna {version}. versijā, kad jau bija "
        "rezultāti: {runs}. Iemesls: {reason}",
        "Приоритет изменён с «{from}» на «{to}» в версии плана {version}, когда уже было "
        "результатов: {runs}. Причина: {reason}"),
    "check.designation_unexplained": (
        "Priority changed from “{from}” to “{to}” in plan version {version}, after {runs} "
        "result(s), with no reason recorded.",
        "Prioritāte mainīta no “{from}” uz “{to}” plāna {version}. versijā, kad jau bija "
        "rezultāti: {runs}; iemesls nav ierakstīts.",
        "Приоритет изменён с «{from}» на «{to}» в версии плана {version}, когда уже было "
        "результатов: {runs}; причина не записана."),
    "check.added_after": (
        "Added after {runs} result(s) were calculated. Justify why it is not exploratory, or "
        "make it exploratory.",
        "Pievienota pēc tam, kad bija aprēķināti rezultāti: {runs}. Pamatojiet, kāpēc tā nav "
        "izpētes hipotēze, vai padariet to par izpētes hipotēzi.",
        "Добавлена после расчёта результатов ({runs}). Обоснуйте, почему она не поисковая, или "
        "сделайте её поисковой."),
    "check.added_after_exploratory": (
        "Added after {runs} result(s) were calculated, as an exploratory hypothesis.",
        "Pievienota pēc rezultātu aprēķina ({runs}) kā izpētes hipotēze.",
        "Добавлена после расчёта результатов ({runs}) как поисковая гипотеза."),
    "check.linked_late": (
        "{count} result(s) of this analysis were calculated before it was linked to the "
        "hypothesis.",
        "Šīs analīzes rezultāti, kas aprēķināti pirms sasaistes ar hipotēzi: {count}.",
        "Результатов этого анализа, рассчитанных до связи с гипотезой: {count}."),

    # The eight steps of a research task (§7.6).
    "steps.hypothesis": ("Hypothesis", "Hipotēze", "Гипотеза"),
    "steps.variables": ("Variables", "Mainīgie", "Переменные"),
    "steps.design": ("Design", "Plānojums", "Дизайн"),
    "steps.method": ("Method", "Metode", "Метод"),
    "steps.result": ("Result", "Rezultāts", "Результат"),
    "steps.checks": ("Checks", "Pārbaudes", "Проверки"),
    "steps.interpretation": ("Interpretation", "Interpretācija", "Интерпретация"),
    "steps.report": ("Report", "Atskaite", "Отчёт"),
    "steps.state.done": ("done", "paveikts", "готово"),
    "steps.state.current": ("current step", "pašreizējais solis", "текущий шаг"),
    "steps.state.todo": ("to do", "jādara", "предстоит"),
    "steps.state.attention": ("needs attention", "jāpievērš uzmanība", "требует внимания"),
    "steps.state.skipped": ("skipped", "izlaists", "пропущен"),
    "steps.count": ("{done} of {total} steps", "Soļi: {done} no {total}", "Шагов: {done} из {total}"),

    # The next action (§7.9). Without a plan the Stage 34.5 texts above stay.
    "next.question_first": ("Start with the research question", "Sākt ar pētījuma jautājumu",
                            "Начать с вопроса исследования"),
    "next.question": ("Next: finish research question Q{q}",
                      "Tālāk: pabeidziet pētījuma jautājumu Q{q}",
                      "Далее: закончите вопрос исследования Q{q}"),
    "next.question_body": (
        "Choose the kind of question Q{q} is and write it in the research plan below. The kind "
        "decides which hypotheses and analyses fit.",
        "Izvēlieties, kāda veida jautājums ir Q{q}, un uzrakstiet to pētījuma plānā zemāk. No "
        "veida atkarīgs, kuras hipotēzes un analīzes der.",
        "Выберите тип вопроса Q{q} и напишите его в плане исследования ниже. От типа зависит, "
        "какие гипотезы и анализы подходят."),
    "next.add_hypothesis": ("Next: add a hypothesis to Q{q}",
                            "Tālāk: pievienojiet hipotēzi jautājumam Q{q}",
                            "Далее: добавьте гипотезу к вопросу Q{q}"),
    "next.add_hypothesis_body": (
        "Q{q} can be tested. Write what you expect (H1) and what holds if you are wrong (H0), "
        "before any result is calculated.",
        "Jautājumu Q{q} var pārbaudīt. Uzrakstiet, ko sagaidāt (H1) un kas ir spēkā, ja "
        "kļūdāties (H0), pirms tiek aprēķināts jebkāds rezultāts.",
        "Вопрос Q{q} можно проверить. Запишите, что вы ожидаете (H1) и что верно, если вы "
        "ошибаетесь (H0), до расчёта любых результатов."),
    "next.add_hypothesis_button": ("Add a hypothesis to Q{q}",
                                   "Pievienot hipotēzi jautājumam Q{q}",
                                   "Добавить гипотезу к Q{q}"),
    "next.write_hypothesis": ("Next: write hypothesis H{h}", "Tālāk: uzrakstiet hipotēzi H{h}",
                              "Далее: напишите гипотезу H{h}"),
    "next.write_hypothesis_body": (
        "H{h} has no text yet. Write it in the research plan below, or remove it.",
        "Hipotēzei H{h} vēl nav teksta. Uzrakstiet to pētījuma plānā zemāk vai noņemiet to.",
        "У гипотезы H{h} ещё нет текста. Напишите его в плане исследования ниже или удалите "
        "гипотезу."),
    "next.save_plan": ("Next: save the plan", "Tālāk: saglabājiet plānu", "Далее: сохраните план"),
    "next.save_plan_body": (
        "The plan on screen has unsaved changes. Each saved version is dated and kept, so the "
        "plan can be shown to come before the results.",
        "Plānā ekrānā ir nesaglabātas izmaiņas. Katra saglabātā versija tiek glabāta ar datumu, "
        "tāpēc var parādīt, ka plāns bija pirms rezultātiem.",
        "В плане на экране есть несохранённые изменения. Каждая сохранённая версия хранится с "
        "датой, поэтому можно показать, что план был составлен до результатов."),
    "next.create_analysis": ("Next: create the analysis for H{h}",
                             "Tālāk: izveidojiet analīzi hipotēzei H{h}",
                             "Далее: создайте анализ для H{h}"),
    "next.create_analysis_body": (
        "No analysis tests H{h} yet. It is created with the goal of its question and linked to "
        "H{h}; you choose the variables.",
        "Vēl neviena analīze nepārbauda H{h}. Tā tiks izveidota ar jautājuma mērķi un "
        "sasaistīta ar H{h}; mainīgos izvēlaties jūs.",
        "Пока ни один анализ не проверяет H{h}. Анализ будет создан с целью её вопроса и связан "
        "с H{h}; переменные выбираете вы."),
    "next.create_analysis_button": ("Create the analysis for H{h}",
                                    "Izveidot analīzi hipotēzei H{h}",
                                    "Создать анализ для H{h}"),
    "next.run_analysis": ("Next: run the analysis of H{h}",
                          "Tālāk: veiciet hipotēzes H{h} analīzi",
                          "Далее: выполните анализ H{h}"),
    "next.run_analysis_body": (
        "The analysis of H{h} has no result yet. Choose its variables, check the design and "
        "run it.",
        "Hipotēzes H{h} analīzei vēl nav rezultāta. Izvēlieties mainīgos, pārbaudiet plānojumu "
        "un veiciet analīzi.",
        "У анализа H{h} ещё нет результата. Выберите переменные, проверьте дизайн и выполните "
        "анализ."),
    "next.open_task": ("Open the analysis of H{h}", "Atvērt hipotēzes H{h} analīzi",
                       "Открыть анализ H{h}"),
    "next.recalculate": ("Next: recalculate the analysis of H{h}",
                         "Tālāk: pārrēķiniet hipotēzes H{h} analīzi",
                         "Далее: пересчитайте анализ H{h}"),
    "next.recalculate_body": (
        "The data or the measurement levels changed after the result of H{h} was calculated.",
        "Dati vai mērījumu līmeņi mainījušies pēc tam, kad tika aprēķināts hipotēzes H{h} "
        "rezultāts.",
        "Данные или уровни измерения изменились после расчёта результата H{h}."),
    "next.decide": ("Next: decide on the checks of H{h}",
                    "Tālāk: izlemiet par hipotēzes H{h} pārbaudēm",
                    "Далее: примите решение по проверкам H{h}"),
    "next.decide_body": (
        "{count} check(s) compare H{h} with its analysis and wait for your decision: "
        "acknowledge, record a deviation, or change the analysis. Checks never block a run or "
        "an export.",
        "Pārbaudes, kas salīdzina H{h} ar tās analīzi un gaida jūsu lēmumu: {count}. "
        "Apstipriniet, ierakstiet novirzi vai mainiet analīzi. Pārbaudes nekad neaizliedz "
        "aprēķinu vai eksportu.",
        "Проверок, которые сравнивают H{h} с её анализом и ждут вашего решения: {count}. "
        "Подтвердите, запишите отклонение или измените анализ. Проверки никогда не блокируют "
        "расчёт или экспорт."),
    "next.show_checks": ("Show the checks of H{h}", "Rādīt hipotēzes H{h} pārbaudes",
                         "Показать проверки H{h}"),
    "next.review": ("Next: review the assumptions of H{h}",
                    "Tālāk: pārskatiet hipotēzes H{h} pieņēmumus",
                    "Далее: проверьте допущения H{h}"),
    "next.review_body": (
        "Some assumption checks of the result of H{h} are not reviewed yet.",
        "Dažas hipotēzes H{h} rezultāta pieņēmumu pārbaudes vēl nav pārskatītas.",
        "Некоторые допущения результата H{h} ещё не проверены."),
    "next.review_button": ("Review the assumptions", "Pārskatīt pieņēmumus",
                           "Проверить допущения"),
    "next.note": ("Next: interpret the result of H{h}",
                  "Tālāk: interpretējiet hipotēzes H{h} rezultātu",
                  "Далее: интерпретируйте результат H{h}"),
    "next.note_body": (
        "Write what the result of H{h} means for your question, in your own words. You may "
        "skip this step.",
        "Saviem vārdiem uzrakstiet, ko hipotēzes H{h} rezultāts nozīmē jūsu jautājumam. Šo "
        "soli var izlaist.",
        "Своими словами напишите, что результат H{h} значит для вашего вопроса. Этот шаг можно "
        "пропустить."),
    "next.note_button": ("Write the interpretation", "Rakstīt interpretāciju",
                         "Написать интерпретацию"),
    "next.skip_note": ("Skip this step", "Izlaist šo soli", "Пропустить шаг"),
    "next.add_report": ("Next: add the result of H{h} to the report",
                        "Tālāk: pievienojiet hipotēzes H{h} rezultātu atskaitei",
                        "Далее: добавьте результат H{h} в отчёт"),
    "next.add_report_body": (
        "The latest result of H{h} is not in the report yet.",
        "Hipotēzes H{h} pēdējais rezultāts vēl nav atskaitē.",
        "Последнего результата H{h} ещё нет в отчёте."),
    "next.done": ("The report is exported", "Atskaite ir eksportēta", "Отчёт экспортирован"),
    "next.done_body": (
        "Every step is done. When the data, the plan or a result changes, this card shows what "
        "to do next.",
        "Visi soļi ir paveikti. Ja mainās dati, plāns vai rezultāts, šī kartīte parādīs, ko "
        "darīt tālāk.",
        "Все шаги выполнены. Если изменятся данные, план или результат, эта карточка покажет, "
        "что делать дальше."),
    "next.why.title": ("Why this step?", "Kāpēc šis solis?", "Почему этот шаг?"),
    "next.why.done": ("Done", "Paveikts", "Готово"),
    "next.why.todo": ("Not yet", "Vēl nav", "Ещё нет"),
    "next.why.data": ("Data added", "Dati pievienoti", "Данные добавлены"),
    "next.why.levels": ("Measurement levels confirmed ({count} to confirm)",
                        "Mērījumu līmeņi apstiprināti (jāapstiprina: {count})",
                        "Уровни измерения подтверждены (осталось: {count})"),
    "next.why.levels_done": ("Measurement levels confirmed", "Mērījumu līmeņi apstiprināti",
                             "Уровни измерения подтверждены"),
    "next.why.results": ("A result is calculated", "Ir aprēķināts rezultāts",
                         "Есть рассчитанный результат"),
    "next.why.results_current": ("Results up to date ({count} need attention)",
                                 "Rezultāti ir aktuāli (jāpārskata: {count})",
                                 "Результаты актуальны (требуют внимания: {count})"),
    "next.why.report_started": ("Results in the report", "Rezultāti ir atskaitē",
                                "Результаты в отчёте"),
    "next.why.report_exported": ("The report exported as it is now",
                                 "Atskaite eksportēta pašreizējā sastāvā",
                                 "Отчёт экспортирован в текущем составе"),
    "next.why.question": ("Q{q} has its kind and text", "Jautājumam Q{q} ir veids un teksts",
                          "У вопроса Q{q} есть тип и текст"),
    "next.why.hypothesis": ("Q{q} has a hypothesis", "Jautājumam Q{q} ir hipotēze",
                            "У вопроса Q{q} есть гипотеза"),
    "next.why.hypothesis_text": ("H{h} has its text", "Hipotēzei H{h} ir teksts",
                                 "У гипотезы H{h} есть текст"),
    "next.why.plan_saved": ("The plan is saved as a version", "Plāns saglabāts kā versija",
                            "План сохранён как версия"),
    "next.why.task": ("H{h} has an analysis", "Hipotēzei H{h} ir analīze", "У H{h} есть анализ"),
    "next.why.result": ("H{h}: a result is calculated", "H{h}: rezultāts aprēķināts",
                        "H{h}: результат рассчитан"),
    "next.why.result_current": ("H{h}: the result is up to date", "H{h}: rezultāts ir aktuāls",
                                "H{h}: результат актуален"),
    "next.why.checks": ("H{h}: checks waiting for a decision: {count}",
                        "H{h}: pārbaudes, kas gaida lēmumu: {count}",
                        "H{h}: проверок ждут решения: {count}"),
    "next.why.reviewed": ("H{h}: assumptions reviewed", "H{h}: pieņēmumi pārskatīti",
                          "H{h}: допущения проверены"),
    "next.why.note": ("H{h}: interpretation written or skipped",
                      "H{h}: interpretācija uzrakstīta vai izlaista",
                      "H{h}: интерпретация написана или пропущена"),
    "next.why.in_report": ("H{h}: the result is in the report", "H{h}: rezultāts ir atskaitē",
                           "H{h}: результат в отчёте"),
})


# Stage 37.0a: the hypothesis workspace on the Project, Analyze and Results
# pages. LV/RU drafts — needs native review (docs/STAGE37_0A_STATUS.md).
T.update({
    # The research plan: typed questions, the question of a hypothesis, the
    # planned method, the reason for a changed priority.
    "plan.questions": ("Research questions", "Pētījuma jautājumi", "Вопросы исследования"),
    "plan.questions_body": (
        "The kind of question decides which hypotheses and analyses fit. A hypothesis names the "
        "question it answers.",
        "No jautājuma veida atkarīgs, kuras hipotēzes un analīzes der. Hipotēze norāda, uz kuru "
        "jautājumu tā atbild.",
        "От типа вопроса зависит, какие гипотезы и анализы подходят. Гипотеза указывает, на "
        "какой вопрос она отвечает."),
    "plan.q.none": ("No research question in the plan yet.", "Plānā vēl nav pētījuma jautājumu.",
                    "В плане пока нет вопросов исследования."),
    "plan.q.add": ("Add research question", "Pievienot pētījuma jautājumu",
                   "Добавить вопрос исследования"),
    "plan.q.type": ("Kind of question", "Jautājuma veids", "Тип вопроса"),
    "plan.q.text": ("Research question Q{n}", "Pētījuma jautājums Q{n}",
                    "Вопрос исследования Q{n}"),
    "plan.q.remove": ("Remove question", "Noņemt jautājumu", "Удалить вопрос"),
    "plan.h.question": ("Answers research question", "Atbild uz pētījuma jautājumu",
                        "Отвечает на вопрос исследования"),
    "plan.h.no_question": ("— (no question)", "— (bez jautājuma)", "— (без вопроса)"),
    "plan.h.method_key": ("Planned analysis (compared with what is run)",
                          "Plānotā analīze (salīdzina ar veikto)",
                          "Планируемый анализ (сравнивается с выполненным)"),
    "plan.h.method_none": ("— (not set)", "— (nav norādīta)", "— (не указан)"),
    "plan.h.variant": ("Planned variant", "Plānotais variants", "Планируемый вариант"),
    "plan.h.reason": ("Why the priority changes (needed: results exist)",
                      "Kāpēc mainās prioritāte (obligāti: rezultāti jau ir)",
                      "Почему меняется приоритет (обязательно: результаты уже есть)"),
    "plan.reason_needed": (
        "Write why the priority of H{h} changes: results were calculated before this change. "
        "Nothing was saved.",
        "Uzrakstiet, kāpēc mainās hipotēzes H{h} prioritāte: rezultāti tika aprēķināti pirms šīs "
        "izmaiņas. Nekas netika saglabāts.",
        "Напишите, почему меняется приоритет H{h}: результаты были рассчитаны до этого "
        "изменения. Ничего не сохранено."),

    # The hypotheses of the saved plan on the Project page.
    "hyp.title": ("Hypotheses and their analyses", "Hipotēzes un to analīzes",
                  "Гипотезы и их анализы"),
    "hyp.body": (
        "Each hypothesis of the saved plan, with its analysis, its steps and the checks that "
        "compare the plan with what was done. Checks never block a run or an export, and they "
        "do not say whether a hypothesis holds.",
        "Katra saglabātā plāna hipotēze ar tās analīzi, soļiem un pārbaudēm, kas salīdzina plānu "
        "ar paveikto. Pārbaudes nekad neaizliedz aprēķinu vai eksportu un nesaka, vai hipotēze ir "
        "spēkā.",
        "Каждая гипотеза сохранённого плана с её анализом, шагами и проверками, которые "
        "сравнивают план с выполненным. Проверки никогда не блокируют расчёт или экспорт и не "
        "говорят, верна ли гипотеза."),
    "hyp.no_task":("No analysis yet", "Vēl nav analīzes", "Анализа пока нет"),
    "hyp.open_checks": ("Checks to decide: {count}", "Jāizlemj pārbaudes: {count}",
                        "Проверок ждут решения: {count}"),
    "hyp.no_open_checks": ("No check waits for a decision", "Neviena pārbaude negaida lēmumu",
                           "Ни одна проверка не ждёт решения"),
    "hyp.show": ("Show details", "Rādīt sīkāk", "Показать подробно"),
    "hyp.hide": ("Hide details", "Paslēpt sīkāk", "Скрыть подробности"),
    "hyp.analysis": ("Analysis: {title}", "Analīze: {title}", "Анализ: {title}"),
    "hyp.checks": ("Checks of the plan against the analysis",
                   "Plāna un analīzes salīdzinājuma pārbaudes",
                   "Проверки плана по сравнению с анализом"),
    "hyp.check.open": ("Needs your decision", "Vajadzīgs jūsu lēmums", "Нужно ваше решение"),
    "hyp.check.acknowledged": ("Acknowledged: {reason}", "Apstiprināts: {reason}",
                               "Учтено: {reason}"),
    "hyp.check.recorded": ("Recorded: {reason}", "Ierakstīts: {reason}", "Записано: {reason}"),
    "hyp.check.passed": ("Passed", "Izpildīts", "Выполнено"),
    "hyp.check.info": ("For information", "Informācijai", "Для сведения"),
    "hyp.acknowledge": ("Acknowledge…", "Apstiprināt…", "Учесть…"),
    "hyp.deviation": ("Record a deviation…", "Ierakstīt novirzi…", "Записать отклонение…"),
    "hyp.justify": ("Justify…", "Pamatot…", "Обосновать…"),
    "hyp.withdraw": ("Withdraw…", "Atsaukt…", "Отозвать…"),
    "hyp.form.acknowledgement": (
        "Acknowledge this check. Say how you report it; the acknowledgement holds while the "
        "facts stay the same.",
        "Apstipriniet šo pārbaudi. Norādiet, kā par to ziņosiet; apstiprinājums ir spēkā, kamēr "
        "fakti nemainās.",
        "Подтвердите, что учли эту проверку. Укажите, как вы о ней сообщите; подтверждение "
        "действует, пока факты не меняются."),
    "hyp.form.deviation": (
        "Record a deviation from the plan, with its reason. It stays in the project's history.",
        "Ierakstiet novirzi no plāna ar tās iemeslu. Tā paliek projekta vēsturē.",
        "Запишите отклонение от плана с его причиной. Оно остаётся в истории проекта."),
    "hyp.form.justification": (
        "Justify this for the record: why the hypothesis is not exploratory.",
        "Pamatojiet to ierakstā: kāpēc hipotēze nav izpētes hipotēze.",
        "Обоснуйте это для записи: почему гипотеза не поисковая."),
    "hyp.form.withdrawal": (
        "Withdraw this record. Both the record and its withdrawal stay in the history.",
        "Atsauciet šo ierakstu. Gan ieraksts, gan tā atsaukums paliek vēsturē.",
        "Отзовите эту запись. И запись, и её отзыв остаются в истории."),
    "hyp.reason": ("Reason (kept with the record)", "Iemesls (tiek saglabāts ar ierakstu)",
                   "Причина (сохраняется с записью)"),
    "hyp.what": ("What deviates from the plan", "Kas atšķiras no plāna",
                 "Что отличается от плана"),
    "hyp.what.method": ("The method", "Metode", "Метод"),
    "hyp.what.variables": ("The variables", "Mainīgie", "Переменные"),
    "hyp.what.direction": ("The direction", "Virziens", "Направленность"),
    "hyp.what.alpha": ("The significance level", "Nozīmības līmenis", "Уровень значимости"),
    "hyp.what.designation": ("The priority", "Prioritāte", "Приоритет"),
    "hyp.what.sample": ("The sample", "Izlase", "Выборка"),
    "hyp.what.exclusions": ("The exclusions", "Izslēgšanas noteikumi", "Исключения"),
    "hyp.what.data": ("The data", "Dati", "Данные"),
    "hyp.what.other": ("Something else", "Kas cits", "Другое"),
    # Review A/B (0b fixes). LV/RU drafts — needs native review.
    "hyp.what.wording": ("The wording", "Formulējums", "Формулировка"),
    "hyp.what.question": ("The kind of question", "Jautājuma veids", "Тип вопроса"),
    "hyp.save_record": ("Save the record", "Saglabāt ierakstu", "Сохранить запись"),
    "hyp.reason_first": ("Write the reason first: it is kept with the record.",
                         "Vispirms uzrakstiet iemeslu: tas tiek saglabāts ar ierakstu.",
                         "Сначала напишите причину: она сохраняется с записью."),
    "hyp.not_recorded": ("Not recorded: {reason}", "Nav ierakstīts: {reason}",
                         "Не записано: {reason}"),
    "hyp.recorded": ("Recorded. A record is never changed; a withdrawal is recorded too.",
                     "Ierakstīts. Ieraksts nekad netiek mainīts; arī atsaukums tiek ierakstīts.",
                     "Записано. Запись никогда не меняется; отзыв тоже записывается."),
    "hyp.records": ("Recorded decisions", "Ierakstītie lēmumi", "Записанные решения"),
    "hyp.records_none": ("No decision is recorded for this hypothesis yet.",
                         "Šai hipotēzei vēl nav ierakstītu lēmumu.",
                         "Для этой гипотезы ещё нет записанных решений."),
    "hyp.record.designation": ("{when} · Priority changed from “{from}” to “{to}”: {reason}",
                               "{when} · Prioritāte mainīta no “{from}” uz “{to}”: {reason}",
                               "{when} · Приоритет изменён с «{from}» на «{to}»: {reason}"),
    "hyp.record.link": ("{when} · Analysis linked: {task}", "{when} · Analīze sasaistīta: {task}",
                        "{when} · Анализ связан: {task}"),
    "hyp.record.unlink": ("{when} · Analysis no longer linked: {task}",
                          "{when} · Analīze vairs nav sasaistīta: {task}",
                          "{when} · Анализ больше не связан: {task}"),
    "hyp.record.acknowledgement": ("{when} · Acknowledged: {reason}",
                                   "{when} · Apstiprināts: {reason}",
                                   "{when} · Учтено: {reason}"),
    "hyp.record.deviation": ("{when} · Deviation ({what}): {reason}",
                             "{when} · Novirze ({what}): {reason}",
                             "{when} · Отклонение ({what}): {reason}"),
    "hyp.record.justification": ("{when} · Justified: {reason}", "{when} · Pamatots: {reason}",
                                 "{when} · Обосновано: {reason}"),
    "hyp.record.withdrawal": ("{when} · Withdrawn: {reason}", "{when} · Atsaukts: {reason}",
                              "{when} · Отозвано: {reason}"),
    "hyp.record.withdrawn": ("withdrawn", "atsaukts", "отозвано"),
    "hyp.history": ("Priority through the plan versions", "Prioritāte plāna versijās",
                    "Приоритет по версиям плана"),
    "hyp.history_line": ("Version {version} · {when} · {priority}",
                         "{version}. versija · {when} · {priority}",
                         "Версия {version} · {when} · {priority}"),
    "hyp.history_changed": ("Version {version} · {when} · {priority} (was “{previous}”; results "
                            "existed: {runs})",
                            "{version}. versija · {when} · {priority} (bija “{previous}”; "
                            "rezultāti jau bija: {runs})",
                            "Версия {version} · {when} · {priority} (было «{previous}»; "
                            "результатов уже было: {runs})"),

    # Analyze: the hypothesis a task tests, and its steps.
    "task.tests_hypothesis": ("Tests hypothesis", "Pārbauda hipotēzi", "Проверяет гипотезу"),
    "task.no_hypothesis": ("— (no hypothesis)", "— (bez hipotēzes)", "— (без гипотезы)"),
    "task.hypothesis_gone": ("A hypothesis no longer in the plan",
                             "Hipotēze, kuras plānā vairs nav",
                             "Гипотеза, которой больше нет в плане"),
    "task.title_for": ("Analysis for H{h}", "Analīze hipotēzei H{h}", "Анализ для H{h}"),
    "task.steps": ("Steps of this analysis", "Šīs analīzes soļi", "Шаги этого анализа"),
    "task.linked": ("Linked to H{h}. A result records the plan version it is calculated for.",
                    "Sasaistīta ar H{h}. Rezultāts saglabā plāna versiju, kurai tas aprēķināts.",
                    "Связан с H{h}. Результат сохраняет версию плана, для которой он рассчитан."),

    # Results: what a result was calculated as a test of.
    "results.tests": ("Tests H{h}: {text}", "Pārbauda H{h}: {text}", "Проверяет H{h}: {text}"),
    "results.tests_detail": (
        "Calculated for plan version {version} · {priority} · {direction} · α = {alpha}",
        "Aprēķināts plāna {version}. versijai · {priority} · {direction} · α = {alpha}",
        "Рассчитано для версии плана {version} · {priority} · {direction} · α = {alpha}"),
    "results.tests_gone": (
        "Calculated as a test of a hypothesis that is no longer in the plan (plan version "
        "{version}).",
        "Aprēķināts kā tādas hipotēzes tests, kuras plānā vairs nav (plāna {version}. versija).",
        "Рассчитано как проверка гипотезы, которой больше нет в плане (версия плана "
        "{version})."),
    "results.linked_late": (
        "Linked to H{h} after it was calculated: the result does not record a plan version.",
        "Sasaistīts ar H{h} pēc aprēķina: rezultāts nesaglabā plāna versiju.",
        "Связан с H{h} после расчёта: результат не сохраняет версию плана."),

    # The next-action bar.
    "next.why.hide": ("Hide the reasons", "Paslēpt iemeslus", "Скрыть причины"),
})


# Stage 37.0b: the plan's Q1 and planned variables, the next-action bar in the
# page footers, the review inside the task, the checks before Run, the result
# card's decisions and the copy for an older version.
# LV/RU drafts — needs native review (docs/STAGE37_0B_STATUS.md lists the keys).
T.update({
    "plan.q.from_project": (
        "Q1 shows the project's research question. Choose its kind to use it in the plan; it "
        "is saved with the next plan version.",
        "Q1 rāda projekta pētījuma jautājumu. Izvēlieties tā veidu, lai to izmantotu plānā; tas "
        "tiks saglabāts ar nākamo plāna versiju.",
        "Q1 показывает исследовательский вопрос проекта. Выберите его тип, чтобы использовать "
        "его в плане; он сохранится со следующей версией плана."),
    "plan.h.roles": ("Planned variables", "Plānotie mainīgie", "Запланированные переменные"),
    "plan.h.roles_body": (
        "For each role of this kind of question, the variables the analysis is planned to use. "
        "The checks compare them with the analysis that is run.",
        "Katrai šī jautājuma veida lomai — mainīgie, ko plānots izmantot analīzē. Pārbaudes tos "
        "salīdzina ar veikto analīzi.",
        "Для каждой роли этого типа вопроса — переменные, которые планируется использовать в "
        "анализе. Проверки сравнивают их с выполненным анализом."),
    "plan.h.roles_hint": ("Names, separated by commas (chosen from the data once it is open)",
                          "Nosaukumi, atdalīti ar komatiem (kad dati atvērti, tos izvēlas no "
                          "datiem)",
                          "Имена через запятую (когда данные открыты, их выбирают из данных)"),
    "plan.h.role_none": ("Not planned", "Nav plānots", "Не запланировано"),
    "plan.h.role_missing": ("{name} (not in the data)", "{name} (nav datos)",
                            "{name} (нет в данных)"),
    "plan.h.roles_missing": ("Planned, but not in the data now: {names}.",
                             "Plānoti, bet pašlaik nav datos: {names}.",
                             "Запланированы, но сейчас их нет в данных: {names}."),

    # The next-action bar in the footer of Data, Analyze, Results and Reports.
    "footer.next_step": ("Next step", "Nākamais solis", "Следующий шаг"),
    "next.here": ("It is done on this page.", "To dara šajā lapā.", "Это делается на этой "
                  "странице."),
    "next.plan_link": ("Add the research question these analyses answer",
                       "Pievienot pētījuma jautājumu, uz kuru atbild šīs analīzes",
                       "Добавить исследовательский вопрос, на который отвечают эти анализы"),
    "next.plan_link_note": (
        "Results calculated before the plan count as exploratory.",
        "Rezultāti, kas aprēķināti pirms plāna, tiek uzskatīti par izpētes rezultātiem.",
        "Результаты, рассчитанные до плана, считаются поисковыми."),

    # Analyze: the review inside the batch result card and the checks of step 4.
    "task.review": ("Review this result", "Pārskatiet šo rezultātu", "Проверьте этот результат"),
    "task.notes_skipped": ("Interpretation skipped.", "Interpretācija izlaista.",
                           "Интерпретация пропущена."),
    "task.checks": ("Checks against the plan of H{h}", "Pārbaudes pret hipotēzes H{h} plānu",
                    "Проверки по плану H{h}"),
    "task.checks_body": (
        "They compare the analysis on screen with the plan. They never stop a run; decide on "
        "them in the hypothesis on the Project page.",
        "Tās salīdzina analīzi ekrānā ar plānu. Tās nekad neaptur aprēķinu; lēmumu par tām "
        "pieņem hipotēzē projekta lapā.",
        "Они сравнивают анализ на экране с планом. Они никогда не останавливают расчёт; "
        "решение по ним принимается в гипотезе на странице проекта."),
    "task.checks_none": ("Nothing in this analysis differs from the plan of H{h}.",
                         "Nekas šajā analīzē neatšķiras no hipotēzes H{h} plāna.",
                         "В этом анализе ничто не отличается от плана H{h}."),

    # Results: the decisions and open checks on the Tests H… card.
    "results.open_hypothesis": ("Open H{h}", "Atvērt H{h}", "Открыть H{h}"),
    "results.open_checks": ("Waiting for a decision: {count}", "Gaida lēmumu: {count}",
                            "Ждут решения: {count}"),
    "results.decisions": ("Recorded for H{h}:", "Hipotēzei H{h} ierakstīts:",
                          "Записано для H{h}:"),

    # A hypothesis changed after results (review S8).
    "check.plan_changed": (
        "{count} result(s) were calculated for plan version {version}; the hypothesis has changed "
        "in the plan since: {fields}.",
        "Rezultāti ({count}) aprēķināti plāna {version}. versijai; kopš tā laika hipotēze plānā "
        "mainīta: {fields}.",
        "Результаты ({count}) рассчитаны для версии плана {version}; с тех пор гипотеза в "
        "плане изменилась: {fields}."),
    "check.field.priority": ("priority", "prioritāte", "приоритет"),
    "check.field.direction": ("direction", "virziens", "направленность"),
    "check.field.alpha": ("α", "α", "α"),
    "check.field.wording": ("wording", "formulējums", "формулировка"),
    "plan.change_reason_needed": (
        "Write why H{h} changes: results were calculated before this change. Nothing was saved.",
        "Uzrakstiet, kāpēc mainās H{h}: rezultāti tika aprēķināti pirms šīs izmaiņas. Nekas "
        "netika saglabāts.",
        "Напишите, почему меняется H{h}: результаты были рассчитаны до этого изменения. "
        "Ничего не сохранено."),
    "plan.h.change_reason": ("Why this hypothesis changes (needed: results exist)",
                             "Kāpēc šī hipotēze mainās (obligāti: rezultāti jau ir)",
                             "Почему меняется эта гипотеза (обязательно: результаты уже есть)"),
    # Review A: a saved hypothesis removed after results. LV/RU drafts — needs native review.
    "plan.remove_reason_needed": (
        "Write why H{h} is removed from the plan: results were calculated before. It is recorded "
        "as the withdrawal of H{h}, and H{h} stays in the records and the report. Nothing was "
        "saved.",
        "Uzrakstiet, kāpēc H{h} tiek izņemta no plāna: rezultāti jau tika aprēķināti. To ieraksta "
        "kā H{h} atsaukšanu, un H{h} paliek ierakstos un atskaitē. Nekas netika saglabāts.",
        "Напишите, почему H{h} исключается из плана: результаты уже были рассчитаны. Это "
        "записывается как отзыв H{h}, и H{h} остаётся в записях и отчёте. Ничего не сохранено."),
    "plan.h.remove_reason": ("Why this hypothesis is removed (needed: results exist)",
                             "Kāpēc šī hipotēze tiek izņemta (obligāti: rezultāti jau ir)",
                             "Почему эта гипотеза исключается (обязательно: результаты уже есть)"),
    "plan.h.removing": (
        "H{h} will be removed from the plan when the plan is saved. Results exist, so write the "
        "reason: it is recorded as the withdrawal of H{h}, and H{h} stays in the records and the "
        "Word report.",
        "H{h} tiks izņemta no plāna, kad plāns tiks saglabāts. Rezultāti jau ir, tāpēc uzrakstiet "
        "iemeslu: to ieraksta kā H{h} atsaukšanu, un H{h} paliek ierakstos un Word atskaitē.",
        "H{h} будет исключена из плана при сохранении плана. Результаты уже есть, поэтому "
        "напишите причину: это записывается как отзыв H{h}, и H{h} остаётся в записях и отчёте "
        "Word."),
    "plan.h.keep": ("Keep H{h}", "Paturēt H{h}", "Оставить H{h}"),
    "hyp.removed": ("Withdrawn from the plan after results", "Pēc rezultātiem izņemtas no plāna",
                    "Исключены из плана после результатов"),
    "hyp.removed_line": (
        "H{h} “{text}”: withdrawn in plan version {version}, recorded {when}. Reason: {reason}",
        "H{h} “{text}”: izņemta plāna {version}. versijā, ierakstīts {when}. Iemesls: {reason}",
        "H{h} «{text}»: исключена в версии плана {version}, записано {when}. Причина: {reason}"),

    # A plan version saved before 37.0b (review C-S16/W2). LV/RU drafts — needs native review.
    "hyp.standing_facts_unknown": (
        "When it entered the plan (version {version}), the project held {total} result(s). That "
        "version was saved by an earlier release, which did not record which of them were "
        "inferential tests, so the standing is kept as it was saved and needs review: if H{h} "
        "was planned before any inferential result, record a justification.",
        "Kad tā tika iekļauta plānā ({version}. versija), projektā bija rezultāti: {total}. Šo "
        "versiju saglabāja agrāka programmas versija, kas nepierakstīja, kuri no tiem bija "
        "secinājumu testi, tāpēc statuss paliek, kā saglabāts, un ir jāpārskata: ja H{h} tika "
        "plānota pirms jebkura secinājumu testa, ierakstiet pamatojumu.",
        "Когда она вошла в план (версия {version}), в проекте было результатов: {total}. Эту "
        "версию сохранила более ранняя версия программы, которая не записала, какие из них были "
        "статистическими проверками, поэтому статус остаётся сохранённым и требует проверки: "
        "если H{h} была запланирована до любой статистической проверки, запишите обоснование."),
    # The facts beside a hypothesis's standing (review S16).
    "hyp.standing_facts": (
        "When it entered the plan (version {version}), the project held {total} result(s); "
        "{counted} of them were inferential tests, which decide the standing. Descriptions, "
        "reliability and item checks, factor analyses and correlation matrices do not count.",
        "Kad tā tika iekļauta plānā ({version}. versija), projektā bija rezultāti: {total}; no "
        "tiem secinājumu testi: {counted} — tikai tie nosaka statusu. Apraksti, ticamības un "
        "jautājumu pārbaudes, faktoru analīzes un korelāciju matricas netiek skaitītas.",
        "Когда она вошла в план (версия {version}), в проекте было результатов: {total}; из "
        "них статистических проверок: {counted} — только они определяют статус. Описания, "
        "проверки надёжности и пунктов, факторный анализ и корреляционные матрицы не "
        "учитываются."),

    # The copy of a project for an older version (format 5).
    "project.copy_older": ("Copy for version 36.x…", "Kopija versijai 36.x…",
                           "Копия для версии 36.x…"),
    "project.copy_older_title": ("A copy for version 36.x", "Kopija versijai 36.x",
                                 "Копия для версии 36.x"),
    "project.copy_older_body": (
        "Version 36.x reads projects up to format 5; this project has format 6. The copy is a "
        "backup file (.sra) that version 36.x restores. The {count} protocol record(s) of this "
        "project — the decisions and deviations about the plan — are not carried into the copy: "
        "they stay only in this project, which is not changed. If the copy comes back to this "
        "version, it comes back without them, and what version 36.x saves drops the new fields "
        "(typed questions, planned methods and variables, the hypothesis version of a "
        "recalculated result); this version then names what is missing and restores nothing by "
        "itself.",
        "Versija 36.x lasa projektus līdz 5. formātam; šim projektam ir 6. formāts. Kopija ir "
        "rezerves kopijas fails (.sra), ko versija 36.x atjauno. Šī projekta protokola ieraksti "
        "({count}) — lēmumi un novirzes no plāna — kopijā netiek pārnesti: tie paliek tikai šajā "
        "projektā, kas netiek mainīts. Ja kopija atgriežas šajā versijā, tā atgriežas bez tiem, "
        "un tas, ko saglabā versija 36.x, zaudē jaunos laukus (tipizētos jautājumus, plānotās "
        "metodes un mainīgos, pārrēķināta rezultāta hipotēzes versiju); šī versija tad nosauc, "
        "kā trūkst, un pati neko neatjauno.",
        "Версия 36.x читает проекты до формата 5; у этого проекта формат 6. Копия — это файл "
        "резервной копии (.sra), который версия 36.x восстанавливает. Записи протокола этого "
        "проекта ({count}) — решения и отклонения от плана — в копию не переносятся: они "
        "остаются только в этом проекте, который не изменяется. Если копия вернётся в эту "
        "версию, она вернётся без них, а то, что сохраняет версия 36.x, теряет новые поля "
        "(типизированные вопросы, запланированные методы и переменные, версию гипотезы "
        "пересчитанного результата); эта версия тогда назовёт, чего не хватает, и сама ничего "
        "не восстановит."),
    "project.copy_older_confirm": ("Save the copy…", "Saglabāt kopiju…", "Сохранить копию…"),
    "project.copy_older_dialog": ("Save a copy for version 36.x",
                                  "Saglabāt kopiju versijai 36.x",
                                  "Сохранить копию для версии 36.x"),
    # Review E: a copy for an older version that came back. LV/RU drafts — needs native review.
    "project.older_copy_back": (
        "This project is a copy made on {when} for an older version (format {format}) that has "
        "come back. The {count} protocol record(s) left out of that copy are not in it; the "
        "original project keeps them.",
        "Šis projekts ir kopija, kas {when} izveidota agrākai versijai ({format}. formāts) un "
        "atgriezusies. Tajā nav no kopijas izlaisto protokola ierakstu ({count}); tie ir "
        "oriģinālajā projektā.",
        "Этот проект — копия, созданная {when} для более ранней версии (формат {format}) и "
        "вернувшаяся. В ней нет записей протокола, не вошедших в копию ({count}); они остаются "
        "в исходном проекте."),
    "project.older_copy_fields": (
        "The older version saved the plan without these typed fields, which the plan had "
        "before the copy: {items}.",
        "Agrākā versija saglabāja plānu bez šiem laukiem, kas plānā bija pirms kopijas: {items}.",
        "Более ранняя версия сохранила план без этих полей, которые были в плане до копии: "
        "{items}."),
    "project.older_copy_questions": (
        "It also saved the plan without its typed research questions.",
        "Tā saglabāja plānu arī bez tipizētajiem pētījuma jautājumiem.",
        "Она также сохранила план без типизированных исследовательских вопросов."),
    "project.older_copy_snapshots": (
        "{count} result(s) calculated there for a hypothesis's analysis do not say which "
        "version of the hypothesis they were calculated for.",
        "{count} rezultāti, kas tur aprēķināti hipotēzes analīzei, nenorāda, kurai hipotēzes "
        "versijai tie aprēķināti.",
        "Результаты ({count}), рассчитанные там для анализа гипотезы, не указывают, для какой "
        "версии гипотезы они рассчитаны."),
    "project.older_copy_nothing_restored": (
        "Nothing is restored automatically: the earlier plan versions are in the plan history; "
        "enter what is needed again and save a plan version.",
        "Nekas netiek atjaunots automātiski: agrākās plāna versijas ir plāna vēsturē; ievadiet "
        "vajadzīgo vēlreiz un saglabājiet plāna versiju.",
        "Ничего не восстанавливается автоматически: прежние версии плана есть в истории плана; "
        "введите нужное заново и сохраните версию плана."),
    "project.older_copy_noted": ("I have read this", "Esmu to izlasījis", "Я прочитал(а)"),
    "project.older_copy_field.question_id": ("question link", "saite ar jautājumu",
                                             "связь с вопросом"),
    "project.older_copy_field.method_key": ("planned method", "plānotā metode",
                                            "запланированный метод"),
    "project.older_copy_field.method_options": ("method options", "metodes iestatījumi",
                                                "параметры метода"),
    "project.older_copy_field.roles": ("planned variables", "plānotie mainīgie",
                                       "запланированные переменные"),
    "project.older_copy_field.expected": ("expected group", "sagaidāmā grupa",
                                          "ожидаемая группа"),
    "project.copy_older_saved": (
        "Copy for version 36.x saved: {path}. The protocol records are not in it.",
        "Kopija versijai 36.x saglabāta: {path}. Protokola ierakstu tajā nav.",
        "Копия для версии 36.x сохранена: {path}. Записей протокола в ней нет."),
})


# Stage 37 (Issue #66): the linear model with categorical covariates and the
# path models (mediation, moderation, conditional process).
# LV/RU drafts — needs native review (docs/STAGE37_METHODS.md lists the keys).
T.update({
    "goal.process": ("Test a mediation or moderation model",
                     "Pārbaudīt mediācijas vai moderācijas modeli",
                     "Проверить модель медиации или модерации"),
    "goal.process.body": (
        "A path model you state: an indirect path through mediators (Model 4), a moderator "
        "(Model 1), or both (Model 7 or 14). Nothing is chosen from the data.",
        "Jūsu noteikts ceļu modelis: netiešais ceļš caur mediatoriem (4. modelis), moderators "
        "(1. modelis) vai abi (7. vai 14. modelis). Nekas netiek izvēlēts pēc datiem.",
        "Модель путей, которую задаёте вы: косвенный путь через медиаторы (модель 4), "
        "модератор (модель 1) или оба (модель 7 или 14). Ничего не выбирается по данным."),
    "role.process_x": ("X: predictor (quantitative or coded 0/1)",
                       "X: prediktors (kvantitatīvs vai kodēts 0/1)",
                       "X: предиктор (количественный или с кодами 0/1)"),
    "role.process_y": ("Y: outcome (quantitative)", "Y: rezultāts (kvantitatīvs)",
                       "Y: зависимая переменная (количественная)"),
    "role.mediators": ("M: mediators you named before seeing results",
                       "M: mediatori, ko noteicāt pirms rezultātu apskates",
                       "M: медиаторы, заданные вами до просмотра результатов"),
    "role.moderator": ("W: moderator (quantitative or coded 0/1)",
                       "W: moderators (kvantitatīvs vai kodēts 0/1)",
                       "W: модератор (количественный или с кодами 0/1)"),
    "role.process_covariates": ("Covariates in every equation (optional)",
                                "Kovariāti katrā vienādojumā (pēc izvēles)",
                                "Ковариаты в каждом уравнении (необязательно)"),
    "role.quantitative_predictors": ("Quantitative predictors", "Kvantitatīvi prediktori",
                                     "Количественные предикторы"),
    "role.factors": ("Categorical covariates (entered as dummy codes)",
                     "Kategoriāli kovariāti (iekļauti kā fiktīvie kodi)",
                     "Категориальные ковариаты (входят как фиктивные коды)"),
    "role.product_a": ("Product term (optional): first predictor",
                       "Reizinājuma loceklis (pēc izvēles): pirmais prediktors",
                       "Член-произведение (необязательно): первый предиктор"),
    "role.product_b": ("Product term: second predictor",
                       "Reizinājuma loceklis: otrais prediktors",
                       "Член-произведение: второй предиктор"),
    "block.process_structure": (
        "Name at least one mediator (M) or a moderator (W): the structure of the model is "
        "yours to state; the program does not choose it.",
        "Norādiet vismaz vienu mediatoru (M) vai moderatoru (W): modeļa struktūru nosakāt jūs; "
        "programma to neizvēlas.",
        "Укажите хотя бы один медиатор (M) или модератор (W): структуру модели задаёте вы; "
        "программа её не выбирает."),
    "block.process_nominal": (
        "{name} is nominal with more than two categories; in a path model X, W and the "
        "covariates are quantitative or coded 0/1. Create dummy codes (one 0/1 column per "
        "category) first.",
        "{name} ir nomināls ar vairāk nekā divām kategorijām; ceļu modelī X, W un kovariāti ir "
        "kvantitatīvi vai kodēti 0/1. Vispirms izveidojiet fiktīvos kodus (pa vienai 0/1 "
        "kolonnai katrai kategorijai).",
        "{name} — номинальная переменная с более чем двумя категориями; в модели путей X, W и "
        "ковариаты количественные или закодированы 0/1. Сначала создайте фиктивные коды (по "
        "столбцу 0/1 на категорию)."),
    "block.choose_option": ("Choose {option}: the program does not choose it for you.",
                            "Izvēlieties: {option}. Programma to neizvēlas jūsu vietā.",
                            "Выберите: {option}. Программа не выбирает это за вас."),
    "option.moderated_path": (
        "which path W moderates (Model 7: X → M, or Model 14: M → Y)",
        "kuru ceļu moderē W (7. modelis: X → M vai 14. modelis: M → Y)",
        "какой путь модерирует W (модель 7: X → M или модель 14: M → Y)"),
    "block.linear_no_predictor": (
        "Choose at least one quantitative predictor or categorical covariate.",
        "Izvēlieties vismaz vienu kvantitatīvu prediktoru vai kategoriālu kovariātu.",
        "Выберите хотя бы один количественный предиктор или категориальную ковариату."),
    "block.product_pair": (
        "A product term needs two different predictors.",
        "Reizinājuma loceklim vajag divus dažādus prediktorus.",
        "Для члена-произведения нужны два разных предиктора."),
    "block.product_not_in_model": (
        "{name} is in the product term but not in the model; add it as a predictor or a "
        "categorical covariate.",
        "{name} ir reizinājuma loceklī, bet nav modelī; pievienojiet to kā prediktoru vai "
        "kategoriālu kovariātu.",
        "{name} входит в произведение, но не в модель; добавьте его как предиктор или "
        "категориальную ковариату."),
    "why.mediation": (
        "You named {m} as mediator(s) of {x} → {y} and no moderator: the model you stated has "
        "the structure of PROCESS Model 4. Each indirect effect gets a percentile bootstrap "
        "interval (5000 resamples, fixed seed).",
        "Jūs norādījāt {m} kā mediatoru(s) ceļam {x} → {y} un nevienu moderatoru: jūsu "
        "modelim ir PROCESS 4. modeļa struktūra. Katram netiešajam efektam aprēķina procentiļu "
        "bootstrap intervālu (5000 atkārtotas izlases, fiksēta sākumvērtība).",
        "Вы указали {m} как медиатор(ы) пути {x} → {y} и не указали модератор: ваша модель "
        "имеет структуру модели 4 PROCESS. Для каждого косвенного эффекта вычисляется "
        "процентильный бутстреп-интервал (5000 выборок, фиксированное зерно)."),
    "why.moderation": (
        "You named {w} as the moderator of {x} → {y} and no mediator: the model you stated has "
        "the structure of PROCESS Model 1 (X × W), with simple slopes and Johnson–Neyman "
        "values.",
        "Jūs norādījāt {w} kā ceļa {x} → {y} moderatoru un nevienu mediatoru: jūsu modelim ir "
        "PROCESS 1. modeļa struktūra (X × W) ar vienkāršajiem slīpumiem un Džonsona–Neimana "
        "vērtībām.",
        "Вы указали {w} как модератор пути {x} → {y} и не указали медиатор: ваша модель имеет "
        "структуру модели 1 PROCESS (X × W) с простыми наклонами и значениями Джонсона–Неймана."),
    "why.conditional_process": (
        "You named {m} as mediator(s) and {w} as a moderator: this is a conditional process "
        "model. Which path W moderates is your theoretical choice: Model 7 (X → M) or Model 14 "
        "(M → Y). Choose it under Alternatives; the program never chooses it.",
        "Jūs norādījāt {m} kā mediatoru(s) un {w} kā moderatoru: tas ir nosacīta procesa "
        "modelis. Kuru ceļu moderē W, ir jūsu teorētiska izvēle: 7. modelis (X → M) vai 14. "
        "modelis (M → Y). Izvēlieties to sadaļā “Alternatīvas”; programma to nekad neizvēlas.",
        "Вы указали {m} как медиатор(ы) и {w} как модератор: это модель условного процесса. "
        "Какой путь модерирует W — ваш теоретический выбор: модель 7 (X → M) или модель 14 "
        "(M → Y). Выберите её в разделе «Альтернативы»; программа никогда не выбирает её."),
    "why.process_stated": (
        "Mediators are never chosen by p-values, and a significant total effect is not required "
        "for an indirect effect (Hayes, 2022).",
        "Mediatori nekad netiek izvēlēti pēc p vērtībām, un netiešajam efektam nav vajadzīgs "
        "nozīmīgs kopējais efekts (Hayes, 2022).",
        "Медиаторы никогда не выбираются по p-значениям, и для косвенного эффекта не требуется "
        "значимый общий эффект (Hayes, 2022)."),
    "why.linear_model": (
        "{factors}: category variables enter the linear model only as dummy codes, against a "
        "reference category that the result states.",
        "{factors}: kategoriju mainīgie lineārajā modelī tiek iekļauti tikai kā fiktīvie kodi "
        "attiecībā pret atsauces kategoriju, ko rezultāts norāda.",
        "{factors}: категориальные переменные входят в линейную модель только как фиктивные "
        "коды относительно опорной категории, которую указывает результат."),
    "why.linear_model_many": (
        "{count} quantitative predictors: the linear model takes up to 10 (linear regression "
        "up to 5).",
        "{count} kvantitatīvi prediktori: lineārais modelis pieņem līdz 10 (lineārā regresija "
        "līdz 5).",
        "Количественных предикторов: {count}; линейная модель принимает до 10 (линейная "
        "регрессия — до 5)."),
    "alt.model7": (
        "Model 7: W moderates the a path (X → M); index of moderated mediation a3·b.",
        "7. modelis: W moderē a ceļu (X → M); moderētās mediācijas indekss a3·b.",
        "Модель 7: W модерирует путь a (X → M); индекс модерируемой медиации a3·b."),
    "alt.model14": (
        "Model 14: W moderates the b path (M → Y); index of moderated mediation a·b3.",
        "14. modelis: W moderē b ceļu (M → Y); moderētās mediācijas indekss a·b3.",
        "Модель 14: W модерирует путь b (M → Y); индекс модерируемой медиации a·b3."),
    "hyp.draft.h1.process": (
        "For example: ‹X› is associated with ‹Y› through ‹M› (an indirect path), or the "
        "association of ‹X› with ‹Y› depends on ‹W›.",
        "Piemēram: ‹X› ir saistīts ar ‹Y› caur ‹M› (netiešais ceļš), vai ‹X› saistība ar ‹Y› "
        "ir atkarīga no ‹W›.",
        "Например: ‹X› связан с ‹Y› через ‹M› (косвенный путь), или связь ‹X› с ‹Y› зависит "
        "от ‹W›."),
    "hyp.draft.h0.process": (
        "The indirect path (or the interaction) is zero in the population.",
        "Netiešais ceļš (vai mijiedarbība) populācijā ir nulle.",
        "Косвенный путь (или взаимодействие) в популяции равен нулю."),
})


# Stage 37 (#67): the Export card of the Data, Results and Reports pages and
# the SPSS import option. LV and RU are drafts for native review.
T.update({
    "export.title.data": ("Export data", "Eksportēt datus", "Экспорт данных"),
    "export.title.results": ("Export results", "Eksportēt rezultātus", "Экспорт результатов"),
    "export.title.reports": ("Export for reproduction", "Eksportēt atkārtošanai",
                             "Экспорт для воспроизведения"),
    "export.body.data": (
        "A copy of the data with its codebook: values, labels, measurement levels and missing "
        "codes. No report is needed.",
        "Datu kopija ar kodu grāmatu: vērtības, etiķetes, mērījumu līmeņi un trūkstošo vērtību "
        "kodi. Atskaite nav vajadzīga.",
        "Копия данных с кодовой книгой: значения, метки, уровни измерения и коды пропусков. "
        "Отчёт не нужен."),
    "export.body.results": (
        "An editable workbook: the estimates and tables as shown, the engine's unrounded values "
        "and how each result was calculated.",
        "Rediģējama darbgrāmata: novērtējumi un tabulas kā ekrānā, dzinēja nenoapaļotās "
        "vērtības un tas, kā katrs rezultāts aprēķināts.",
        "Редактируемая книга: оценки и таблицы как на экране, неокруглённые значения движка и "
        "способ расчёта каждого результата."),
    "export.body.reports": (
        "One .zip with the data, the codebook, the results, the Word report, the figures and a "
        "manifest of versions, methods, options and seeds.",
        "Viens .zip ar datiem, kodu grāmatu, rezultātiem, Word atskaiti, attēliem un manifestu "
        "ar versijām, metodēm, iestatījumiem un sēklām.",
        "Один .zip с данными, кодовой книгой, результатами, отчётом Word, рисунками и манифестом "
        "версий, методов, параметров и начальных значений генератора."),
    "export.format": ("Format", "Formāts", "Формат"),
    "export.format.xlsx": ("Excel workbook with codebook (.xlsx)",
                           "Excel darbgrāmata ar kodu grāmatu (.xlsx)",
                           "Книга Excel с кодовой книгой (.xlsx)"),
    "export.format.sav": ("SPSS data (.sav)", "SPSS dati (.sav)", "Данные SPSS (.sav)"),
    "export.format.csv": ("CSV text, UTF-8 (.csv)", "CSV teksts, UTF-8 (.csv)",
                          "Текст CSV, UTF-8 (.csv)"),
    "export.format.bundle": ("Reproducibility bundle (.zip)", "Atkārtojamības pakete (.zip)",
                             "Пакет воспроизводимости (.zip)"),
    "export.format.results": ("Results workbook (.xlsx)", "Rezultātu darbgrāmata (.xlsx)",
                              "Книга результатов (.xlsx)"),
    "export.save.xlsx": ("Export .xlsx…", "Eksportēt .xlsx…", "Экспортировать .xlsx…"),
    "export.save.sav": ("Export .sav…", "Eksportēt .sav…", "Экспортировать .sav…"),
    "export.save.csv": ("Export .csv…", "Eksportēt .csv…", "Экспортировать .csv…"),
    "export.save.bundle": ("Export bundle (.zip)…", "Eksportēt paketi (.zip)…",
                           "Экспортировать пакет (.zip)…"),
    "export.save.results": ("Export results (.xlsx)…", "Eksportēt rezultātus (.xlsx)…",
                            "Экспортировать результаты (.xlsx)…"),
    "export.advanced": ("Advanced options", "Papildu iespējas", "Дополнительные параметры"),
    "export.advanced_hint": ("Sheets, CSV separator, which results",
                             "Lapas, CSV atdalītājs, kuri rezultāti",
                             "Листы, разделитель CSV, какие результаты"),
    "export.advanced_none": ("This format has no further options.",
                             "Šim formātam citu iespēju nav.",
                             "У этого формата нет других параметров."),
    "export.sections": ("Sheets of the workbook", "Darbgrāmatas lapas", "Листы книги"),
    "export.section.data": ("Data: every row and variable, values as stored",
                            "Dati: visas rindas un mainīgie, vērtības kā saglabātas",
                            "Данные: все строки и переменные, значения как сохранены"),
    "export.section.codebook": (
        "Codebook: labels, levels, codes, missing values, derived-variable history",
        "Kodu grāmata: etiķetes, līmeņi, kodi, trūkstošās vērtības, atvasināto mainīgo vēsture",
        "Кодовая книга: метки, уровни, коды, пропуски, история производных переменных"),
    "export.section.scales": ("Scales: items, reverse-keyed items, scoring rules",
                              "Skalas: jautājumi, apvērstie jautājumi, vērtēšanas noteikumi",
                              "Шкалы: пункты, обратные пункты, правила подсчёта"),
    "export.section.results": ("Results: one sheet per analysis",
                               "Rezultāti: viena lapa katrai analīzei",
                               "Результаты: по листу на каждый анализ"),
    "export.section.provenance": ("Provenance: data version, methods, options, seeds",
                                  "Izcelsme: datu versija, metodes, iestatījumi, sēklas",
                                  "Происхождение: версия данных, методы, параметры, сиды"),
    "export.csv.layout": ("Separator", "Atdalītājs", "Разделитель"),
    "export.csv.layout.comma": (
        "Comma (,) with a decimal point: R, Python, SPSS, Excel in English",
        "Komats (,) ar decimālpunktu: R, Python, SPSS, Excel angļu valodā",
        "Запятая (,) с десятичной точкой: R, Python, SPSS, Excel на английском"),
    "export.csv.layout.semicolon": (
        "Semicolon (;) with a decimal comma: Excel set to Latvian or Russian",
        "Semikols (;) ar decimālkomatu: Excel latviešu vai krievu iestatījumos",
        "Точка с запятой (;) с десятичной запятой: Excel с латышскими или русскими настройками"),
    "export.csv.bom": ("Start with a UTF-8 byte-order mark (Excel then shows ā, č and ж)",
                       "Sākt ar UTF-8 baitu secības zīmi (Excel tad pareizi rāda garumzīmes "
                       "un kirilicu)",
                       "Начать с метки порядка байтов UTF-8 (тогда Excel показывает ā, č и ж)"),
    "export.csv.note": (
        "A text cell that begins with = + - or @ gets a leading apostrophe, so no spreadsheet "
        "runs it as a formula; numbers are never changed. This program removes the apostrophe "
        "again when it opens the file with its codebook.",
        "Teksta šūnai, kas sākas ar = + - vai @, priekšā tiek likts apostrofs, lai neviena "
        "izklājlapa to neizpildītu kā formulu; skaitļi netiek mainīti. Šī programma apostrofu "
        "noņem, kad atver failu kopā ar tā kodu grāmatu.",
        "Перед текстовой ячейкой, которая начинается с = + - или @, ставится апостроф, чтобы "
        "ни одна таблица не выполнила её как формулу; числа не изменяются. Эта программа "
        "убирает апостроф, когда открывает файл вместе с его кодовой книгой."),
    "export.scope": ("Which results", "Kuri rezultāti", "Какие результаты"),
    "export.scope.all": ("All results", "Visi rezultāti", "Все результаты"),
    "export.scope.selected": ("The result on screen", "Ekrānā redzamais rezultāts",
                              "Результат на экране"),
    "export.scope.report": ("The results in the report", "Atskaitē iekļautie rezultāti",
                            "Результаты в отчёте"),
    "export.bundle.report": ("Include the Word report as composed on the Reports page",
                             "Iekļaut Word atskaiti, kā tā sastādīta lapā Atskaites",
                             "Включить отчёт Word, как он составлен на странице «Отчёты»"),
    "export.sav.limits": (
        ".sav keeps the values, variable and value labels, measurement levels and user-missing "
        "codes. It cannot hold the project's audit trail, the derived-variable history or how "
        "the results were calculated: export the codebook (.xlsx) or the bundle for those.",
        ".sav saglabā vērtības, mainīgo un vērtību etiķetes, mērījumu līmeņus un lietotāja "
        "trūkstošo vērtību kodus. Tajā nevar ietvert projekta auditu, atvasināto mainīgo vēsturi "
        "un to, kā aprēķināti rezultāti: tiem eksportējiet kodu grāmatu (.xlsx) vai paketi.",
        ".sav хранит значения, метки переменных и значений, уровни измерения и коды "
        "пользовательских пропусков. В нём нельзя сохранить журнал аудита проекта, историю "
        "производных переменных и способ расчёта результатов: для этого экспортируйте кодовую "
        "книгу (.xlsx) или пакет."),
    "export.sav.changes_title": ("{count} changes for SPSS (the codebook keeps the originals)",
                                 "{count} izmaiņas SPSS vajadzībām (kodu grāmatā paliek oriģināli)",
                                 "Изменений для SPSS: {count} (кодовая книга хранит оригиналы)"),
    "export.sav.renamed": ("{name} → {spss} (SPSS name)", "{name} → {spss} (SPSS nosaukums)",
                           "{name} → {spss} (имя в SPSS)"),
    "export.sav.names_hint": (
        "SPSS names have at most 64 bytes, start with a letter, are no reserved words and differ "
        "in more than letter case. The original names stay in the file's notes and in the "
        "codebook; this program restores them when it opens the file.",
        "SPSS nosaukumos ir ne vairāk kā 64 baiti, tie sākas ar burtu, nav rezervēti vārdi un "
        "atšķiras ne tikai ar burtu reģistru. Sākotnējie nosaukumi paliek faila piezīmēs un kodu "
        "grāmatā; šī programma tos atjauno, kad atver failu.",
        "Имена SPSS не длиннее 64 байт, начинаются с буквы, не являются зарезервированными "
        "словами и различаются не только регистром. Исходные имена остаются в примечаниях файла "
        "и в кодовой книге; эта программа восстанавливает их при открытии файла."),
    "export.change.label_cut": ("{name}: the label is cut to {limit} bytes",
                                "{name}: etiķete saīsināta līdz {limit} baitiem",
                                "{name}: метка сокращена до {limit} байт"),
    "export.change.value_label_cut": ("{name}: the label of code {code} is cut to {limit} bytes",
                                      "{name}: koda {code} etiķete saīsināta līdz {limit} baitiem",
                                      "{name}: метка кода {code} сокращена до {limit} байт"),
    "export.change.file_label_cut": ("{name}: the file label is cut to {limit} bytes",
                                     "{name}: faila etiķete saīsināta līdz {limit} baitiem",
                                     "{name}: метка файла сокращена до {limit} байт"),
    "export.change.category_codes": (
        "{name}: {count} categories are written as codes 1–{count} with value labels",
        "{name}: {count} kategorijas ierakstītas kā kodi 1–{count} ar vērtību etiķetēm",
        "{name}: категории ({count}) записаны как коды 1–{count} с метками значений"),
    "export.change.id_text": ("{name}: an identifier, written as a text (string) variable",
                              "{name}: identifikators, ierakstīts kā teksta mainīgais",
                              "{name}: идентификатор, записан как текстовая переменная"),
    "export.change.missing_limit": (
        "{name}: SPSS keeps three missing codes, or one range and one code; not declared: {codes}",
        "{name}: SPSS glabā trīs trūkstošo vērtību kodus vai vienu diapazonu un vienu kodu; "
        "nav deklarēti: {codes}",
        "{name}: SPSS хранит три кода пропусков или один диапазон и один код; не объявлены: "
        "{codes}"),
    "export.change.missing_not_numeric": (
        "{name}: codes that are not numbers cannot be missing codes of a numeric variable: {codes}",
        "{name}: kodi, kas nav skaitļi, nevar būt skaitliska mainīgā trūkstošo vērtību kodi: "
        "{codes}",
        "{name}: нечисловые коды не могут быть кодами пропусков числовой переменной: {codes}"),
    "export.change.missing_kind": (
        "{name}: missing codes cannot be declared for this kind of variable: {codes}",
        "{name}: šāda veida mainīgajam trūkstošo vērtību kodus nevar deklarēt: {codes}",
        "{name}: для переменной такого типа нельзя объявить коды пропусков: {codes}"),
    "export.change.mixed_text": ("{name}: numbers and texts in one column, written as text",
                                 "{name}: skaitļi un teksti vienā kolonnā, ierakstīti kā teksts",
                                 "{name}: числа и тексты в одном столбце, записаны как текст"),
    "export.change.text_missing": (
        "{name}: {missing} missing and {empty} empty texts both become an empty text declared "
        "missing",
        "{name}: {missing} trūkstošās un {empty} tukšās teksta vērtības kļūst par tukšu tekstu, "
        "kas deklarēts kā trūkstošs",
        "{name}: пропуски ({missing}) и пустые тексты ({empty}) становятся пустым текстом, "
        "объявленным пропуском"),
    "export.change.text_scale": ("{name}: a text variable cannot be scale; written as nominal",
                                 "{name}: teksta mainīgais nevar būt skalas; ierakstīts kā "
                                 "nominālais",
                                 "{name}: текстовая переменная не может быть количественной; "
                                 "записана как номинальная"),
    "export.change.timezone": ("{name}: times are converted to UTC (SPSS has no time zones)",
                               "{name}: laiki pārvērsti UTC (SPSS nav laika joslu)",
                               "{name}: время переведено в UTC (в SPSS нет часовых поясов)"),
    "export.change.big_integer": ("{name}: integers above 2^53 lose their last digits in SPSS",
                                  "{name}: veseli skaitļi virs 2^53 SPSS zaudē pēdējos ciparus",
                                  "{name}: целые числа больше 2^53 теряют последние цифры в SPSS"),
    "export.change.missing_width": (
        "{name}: missing code(s) longer than the variable's {width} byte(s) cannot be declared "
        "in SPSS: {codes}",
        "{name}: trūkstošo vērtību kodus, kas garāki par mainīgā {width} baitiem, SPSS nevar "
        "deklarēt: {codes}",
        "{name}: коды пропусков длиннее переменной ({width} байт) нельзя объявить в SPSS: "
        "{codes}"),
    "export.change.value_label_width": (
        "{name}: labels of codes longer than the variable's {width} byte(s) are left out: "
        "{codes}",
        "{name}: etiķetes kodiem, kas garāki par mainīgā {width} baitiem, izlaistas: {codes}",
        "{name}: метки кодов длиннее переменной ({width} байт) пропущены: {codes}"),
    "export.change.value_label_code": (
        "{name}: the label of code {code} is left out (not a number)",
        "{name}: koda {code} etiķete izlaista (nav skaitlis)",
        "{name}: метка кода {code} пропущена (не число)"),
    "export.xlsx.changes_title": (
        "{count} value(s) the .xlsx format cannot hold exactly: not an exact copy",
        "Vērtības, ko .xlsx formāts nevar saglabāt precīzi: {count} — tā nav precīza kopija",
        "Значений, которые формат .xlsx не может сохранить точно: {count} — это не точная копия"),
    "export.xlsx.changes_hint": (
        "To keep every value exactly, export CSV (.csv): it holds them as they are, and its "
        "codebook keeps the types.",
        "Lai saglabātu katru vērtību precīzi, eksportējiet CSV (.csv): tas tās glabā, kādas tās "
        "ir, un tā kodu grāmata saglabā tipus.",
        "Чтобы сохранить каждое значение точно, экспортируйте CSV (.csv): он хранит их как есть, "
        "а его кодовая книга сохраняет типы."),
    "export.xlsx.changes_bundle": (
        "The bundle's CSV keeps these values exactly; its .xlsx copy changes them as listed.",
        "Paketes CSV šīs vērtības saglabā precīzi; tās .xlsx kopijā tās mainās, kā norādīts.",
        "CSV в пакете сохраняет эти значения точно; его копия .xlsx меняет их, как указано."),
    "export.xlsx.change.cleaned": (
        "{name}: {count} text(s) hold characters XML cannot carry; each becomes \ufffd",
        "{name}: {count} teksti satur rakstzīmes, ko XML nevar ietvert; katra kļūst par \ufffd",
        "{name}: текстов с символами, недопустимыми в XML: {count}; каждый становится \ufffd"),
    "export.xlsx.change.cut": (
        "{name}: {count} text(s) longer than 32,767 characters are cut (the spreadsheet limit)",
        "{name}: {count} teksti, garāki par 32 767 rakstzīmēm, tiek apgriezti (izklājlapas "
        "robeža)",
        "{name}: текстов длиннее 32 767 символов: {count}; они обрезаются (предел таблицы)"),
    "export.xlsx.change.big_integer": (
        "{name}: {count} integer(s) above 2^53 are written as text (a spreadsheet number would "
        "round them)",
        "{name}: {count} veseli skaitļi virs 2^53 ierakstīti kā teksts (izklājlapas skaitlis "
        "tos noapaļotu)",
        "{name}: целых чисел больше 2^53: {count}; записаны как текст (число в таблице их "
        "округлило бы)"),
    "export.xlsx.change.infinity": (
        "{name}: {count} infinite value(s) are written as the text inf or -inf",
        "{name}: {count} bezgalīgas vērtības ierakstītas kā teksts inf vai -inf",
        "{name}: бесконечных значений: {count}; записаны как текст inf или -inf"),
    "export.xlsx.change.old_date": (
        "{name}: {count} date(s) before 1 March 1900 are written as ISO text (spreadsheet "
        "programs read those dates differently)",
        "{name}: {count} datumi pirms 1900. gada 1. marta ierakstīti kā ISO teksts "
        "(izklājlapu programmas tos lasa dažādi)",
        "{name}: дат ранее 1 марта 1900 г.: {count}; записаны как текст ISO (программы "
        "электронных таблиц читают их по-разному)"),
    "export.xlsx.change.timezone": (
        "{name}: {count} time(s) with a time zone are written as ISO text",
        "{name}: {count} laiki ar laika joslu ierakstīti kā ISO teksts",
        "{name}: значений времени с часовым поясом: {count}; записаны как текст ISO"),
    "export.xlsx.change.duration": (
        "{name}: {count} duration(s) are written as text",
        "{name}: {count} ilgumi ierakstīti kā teksts",
        "{name}: длительностей: {count}; записаны как текст"),
    "export.xlsx.change.time_precision": (
        "{name}: {count} time(s) lose a fraction of a millisecond (a spreadsheet date holds "
        "less)",
        "{name}: {count} laiki zaudē milisekundes daļu (izklājlapas datums glabā mazāk)",
        "{name}: значений времени, теряющих долю миллисекунды: {count} (дата в таблице "
        "хранит меньше)"),
    "export.xlsx.change.name_cleaned": (
        "{name}: the variable name holds characters XML cannot carry; they become \ufffd",
        "{name}: mainīgā nosaukumā ir rakstzīmes, ko XML nevar ietvert; tās kļūst par \ufffd",
        "{name}: в имени переменной есть символы, недопустимые в XML; они становятся \ufffd"),
    "export.xlsx.change.name_cut": (
        "{name}: the variable name is cut to 32,767 characters",
        "{name}: mainīgā nosaukums apgriezts līdz 32 767 rakstzīmēm",
        "{name}: имя переменной обрезано до 32 767 символов"),
    "export.saved_changed": (
        "Not an exact copy: {count} value(s) were changed for the .xlsx format, as listed "
        "before saving ({columns}). Export .csv to keep them exactly.",
        "Nav precīza kopija: {count} vērtības mainītas .xlsx formāta dēļ, kā norādīts pirms "
        "saglabāšanas ({columns}). Eksportējiet .csv, lai tās saglabātu precīzi.",
        "Не точная копия: значений, изменённых для формата .xlsx: {count}, как указано до "
        "сохранения ({columns}). Экспортируйте .csv, чтобы сохранить их точно."),
    "export.sensitive_title": ("{count} column(s) may identify participants",
                               "Kolonnas, kas var identificēt dalībniekus: {count}",
                               "Столбцы, по которым можно узнать участников: {count}"),
    "export.sensitive_body": ("Check before you share the file: {columns}.",
                              "Pārbaudiet pirms faila kopīgošanas: {columns}.",
                              "Проверьте перед тем, как делиться файлом: {columns}."),
    "export.sensitive.direct": ("name, contact, address, birth date or personal code",
                                "vārds, kontakti, adrese, dzimšanas datums vai personas kods",
                                "имя, контакты, адрес, дата рождения или личный код"),
    "export.sensitive.identifier": ("participant code", "dalībnieka kods", "код участника"),
    "export.sensitive.free_text": ("free-text answers", "brīva teksta atbildes",
                                   "ответы свободным текстом"),
    "export.not_uploaded": ("Nothing is uploaded: the file is written only where you choose.",
                            "Nekas netiek augšupielādēts: fails tiek ierakstīts tikai jūsu "
                            "izvēlētajā vietā.",
                            "Ничего не загружается в сеть: файл записывается только туда, куда "
                            "вы укажете."),
    "export.saved": (
        "Saved and checked: {path}. Re-opened with an independent reader: {rows} rows, "
        "{columns} variables ({signature}).",
        "Saglabāts un pārbaudīts: {path}. Atvērts no jauna ar neatkarīgu lasītāju: {rows} "
        "rindas, {columns} mainīgie ({signature}).",
        "Сохранено и проверено: {path}. Открыто заново независимым средством чтения: строк — "
        "{rows}, переменных — {columns} ({signature})."),
    "export.saved_csv": (
        "Saved and checked: {path}, with the codebook {codebook}. Re-opened: {rows} rows, "
        "{columns} variables ({signature}).",
        "Saglabāts un pārbaudīts: {path} kopā ar kodu grāmatu {codebook}. Atvērts no jauna: "
        "{rows} rindas, {columns} mainīgie ({signature}).",
        "Сохранено и проверено: {path} вместе с кодовой книгой {codebook}. Открыто заново: "
        "строк — {rows}, переменных — {columns} ({signature})."),
    "export.saved_results": ("Saved and checked: {path}. Re-opened: {sheets} sheets.",
                             "Saglabāts un pārbaudīts: {path}. Atvērts no jauna: {sheets} lapas.",
                             "Сохранено и проверено: {path}. Открыто заново: листов — {sheets}."),
    "export.saved_bundle": (
        "Saved and checked: {path}. {files} files with matching checksums; the data re-read: "
        "{rows} rows; R syntax for {syntax} result(s).",
        "Saglabāts un pārbaudīts: {path}. {files} faili ar sakrītošām kontrolsummām; dati "
        "nolasīti no jauna: {rows} rindas; R sintakse {syntax} rezultātiem.",
        "Сохранено и проверено: {path}. Файлов с совпадающими контрольными суммами — {files}; "
        "данные прочитаны заново: строк — {rows}; синтаксис R для результатов: {syntax}."),
    "export.progress": ("Writing row {done} of {total}…", "Raksta {done}. rindu no {total}…",
                        "Запись строки {done} из {total}…"),
    "export.no_data": ("Open a dataset to export it.", "Atveriet datu kopu, lai to eksportētu.",
                       "Откройте набор данных, чтобы экспортировать его."),
    "export.no_results": ("There are no results to export yet: run an analysis first.",
                          "Vēl nav rezultātu, ko eksportēt: vispirms veiciet analīzi.",
                          "Пока нет результатов для экспорта: сначала выполните анализ."),
    "export.nothing_selected": ("Choose at least one sheet of the workbook.",
                                "Izvēlieties vismaz vienu darbgrāmatas lapu.",
                                "Выберите хотя бы один лист книги."),
    "data.opt.user_missing": ("SPSS user-missing values", "SPSS lietotāja trūkstošās vērtības",
                              "Пользовательские пропуски SPSS"),
    "data.opt.user_missing.missing": ("Missing, as SPSS treats them",
                                      "Trūkstošas, kā tās uztver SPSS",
                                      "Пропуски, как их понимает SPSS"),
    "data.opt.user_missing.codes": ("Keep the codes as values",
                                    "Saglabāt kodus kā vērtības",
                                    "Оставить коды как значения"),
})


# Stage 37 (independent review §7, gap 1): what the data rows leave out.
# LV/RU drafts — needs native review.
T.update({
    "ai.excluded.identifier": ("identifier", "identifikators", "идентификатор"),
    "ai.excluded.free_text": ("free text", "brīvs teksts", "свободный текст"),
    "assistant.preview.excluded": (
        "Left out of the data rows: {columns}.",
        "Datu rindās netiek iekļauts: {columns}.",
        "Не включается в строки данных: {columns}."),
    "ai.excluded": (
        "Never sent with the data rows: {columns}. Identifier and free-text columns are always "
        "left out.",
        "Ar datu rindām nekad netiek sūtīts: {columns}. Identifikatoru un brīva teksta kolonnas "
        "vienmēr tiek izlaistas.",
        "Никогда не отправляется вместе со строками данных: {columns}. Столбцы-идентификаторы и "
        "столбцы со свободным текстом всегда исключаются."),
    # Quoted spans of a reply, checked against what was sent (review §7).
    "assistant.unverified_quotes_title": ("Unverified quotes", "Nepārbaudīti citāti",
                                          "Непроверенные цитаты"),
    "assistant.unverified_quotes": (
        "Not found word for word in what was sent: {quotes}. A quote may be invented or "
        "changed; compare it with the source before any use.",
        "Nav atrasts vārds vārdā nosūtītajā tekstā: {quotes}. Citāts var būt izdomāts vai "
        "mainīts; salīdziniet to ar avotu pirms jebkādas lietošanas.",
        "Не найдено дословно в отправленном тексте: {quotes}. Цитата может быть выдумана или "
        "изменена; сверьте её с источником перед любым использованием."),
    "assistant.note_unverified_quotes": (
        "[Quotes not found in what was sent: {quotes}]",
        "[Citāti, kas nav atrasti nosūtītajā tekstā: {quotes}]",
        "[Цитаты, не найденные в отправленном тексте: {quotes}]"),
})


# Stage 37.3 (Issue #69): the research library of a project
# (workspace_library.py). LV/RU drafts — needs native review.
T.update({
    "library.title": ("Research library", "Pētījuma bibliotēka", "Исследовательская библиотека"),
    "library.subtitle": (
        "Papers, plans, manuals and notes of “{project}”, searched on this computer with page "
        "and section citations.",
        "Projekta “{project}” raksti, plāni, rokasgrāmatas un piezīmes, meklējami šajā datorā ar "
        "lappušu un sadaļu atsaucēm.",
        "Статьи, планы, руководства и заметки проекта «{project}»: поиск на этом компьютере со "
        "ссылками на страницы и разделы."),
    "library.no_project": (
        "Open or create a project first: every project has its own library.",
        "Vispirms atveriet vai izveidojiet projektu: katram projektam ir sava bibliotēka.",
        "Сначала откройте или создайте проект: у каждого проекта своя библиотека."),
    "library.local": ("Local only · search never goes online",
                      "Tikai lokāli · meklēšana nekad nenotiek tiešsaistē",
                      "Только локально · поиск никогда не идёт в сеть"),
    "library.local_tip": (
        "Documents, passages and the search index stay in this project's folder on this "
        "computer. Searching sends nothing anywhere; only “Ask with sources”, if you use it, "
        "sends the passages you approve.",
        "Dokumenti, fragmenti un meklēšanas indekss paliek šī projekta mapē šajā datorā. "
        "Meklēšana neko nekur nesūta; tikai “Jautāt ar avotiem”, ja to izmantojat, nosūta jūsu "
        "apstiprinātos fragmentus.",
        "Документы, фрагменты и поисковый индекс остаются в папке этого проекта на этом "
        "компьютере. Поиск ничего никуда не отправляет; только «Спросить по источникам», если "
        "вы им пользуетесь, отправляет одобренные вами фрагменты."),
    "library.back": ("Back to the project", "Atpakaļ uz projektu", "Назад к проекту"),
    "library.documents": ("Documents", "Dokumenti", "Документы"),
    "library.documents_body": (
        "Each document is copied into the project, read on this computer and cut into passages "
        "that keep their page or section.",
        "Katrs dokuments tiek iekopēts projektā, nolasīts šajā datorā un sadalīts fragmentos, "
        "kas saglabā savu lappusi vai sadaļu.",
        "Каждый документ копируется в проект, читается на этом компьютере и делится на "
        "фрагменты, которые сохраняют свою страницу или раздел."),
    "library.add": ("Add document…", "Pievienot dokumentu…", "Добавить документ…"),
    "library.version": ("Version label (optional)", "Versijas apzīmējums (nav obligāts)",
                        "Метка версии (необязательно)"),
    "library.version_hint": ("e.g. v2 or 2026 draft", "piem., v2 vai 2026. gada melnraksts",
                             "напр. v2 или черновик 2026"),
    "library.ocr": ("Read image-only PDF pages with local OCR",
                    "Nolasīt PDF lappuses, kurās ir tikai attēls, ar lokālo OCR",
                    "Распознавать страницы PDF, на которых только изображение, локальным OCR"),
    "library.ocr_language": ("OCR language", "OCR valoda", "Язык OCR"),
    "library.ocr_lang.eng": ("English", "Angļu", "Английский"),
    "library.ocr_lang.lav": ("Latvian", "Latviešu", "Латышский"),
    "library.ocr_lang.rus": ("Russian", "Krievu", "Русский"),
    "library.ocr_unavailable": (
        "Local OCR is not available on this computer: a page that is only an image is named "
        "after adding and cannot be searched.",
        "Lokālais OCR šajā datorā nav pieejams: lappuse, kurā ir tikai attēls, pēc pievienošanas "
        "tiek nosaukta, un tajā nevar meklēt.",
        "Локальный OCR на этом компьютере недоступен: страница, на которой только изображение, "
        "будет названа после добавления, и искать по ней нельзя."),
    "library.permitted": (
        "PDF, Word (DOCX), text (TXT) or Markdown (MD). Add only papers, plans, manuals and "
        "notes you are permitted to use, never participant data.",
        "PDF, Word (DOCX), teksts (TXT) vai Markdown (MD). Pievienojiet tikai rakstus, plānus, "
        "rokasgrāmatas un piezīmes, kurus drīkstat izmantot, nekad dalībnieku datus.",
        "PDF, Word (DOCX), текст (TXT) или Markdown (MD). Добавляйте только статьи, планы, "
        "руководства и заметки, которые вам разрешено использовать, и никогда данные участников."),
    "library.empty": ("No documents yet.", "Vēl nav neviena dokumenta.", "Документов пока нет."),
    "library.counts": ("{documents} · {passages}", "{documents} · {passages}",
                       "{documents} · {passages}"),
    "library.reindex": ("Read every document again", "Nolasīt visus dokumentus vēlreiz",
                        "Перечитать все документы"),
    "library.outdated": (
        "{documents} were read by an earlier version of the program. “Read every document "
        "again” renews their passages. A citation keeps its page, but in rare cases another "
        "passage of that page stands behind it: compare the citations you have used.",
        "{documents} nolasīti ar agrāku programmas versiju. “Nolasīt visus dokumentus vēlreiz” "
        "atjauno to fragmentus. Atsauces lappuse paliek tā pati, bet retos gadījumos aiz tās "
        "ir cits šīs lappuses fragments: salīdziniet atsauces, ko jau izmantojāt.",
        "{documents} прочитаны более ранней версией программы. «Перечитать все документы» "
        "обновит их фрагменты. Страница у ссылки останется прежней, но изредка за ней окажется "
        "другой фрагмент этой страницы: сверьте ссылки, которые уже использовали."),
    "library.backup": ("Include the library in backups and project copies",
                       "Iekļaut bibliotēku rezerves kopijās un projekta kopijās",
                       "Включать библиотеку в резервные копии и копии проекта"),
    "library.backup_off": (
        "Not included: backups (.sra) and copies of this project leave the library out. Notes "
        "and transcripts may hold personal data, and papers may not be yours to pass on.",
        "Nav iekļauta: šī projekta rezerves kopijās (.sra) un kopijās bibliotēkas nav. Piezīmēs "
        "un transkriptos var būt personas dati, un rakstus jūs, iespējams, nedrīkstat nodot "
        "tālāk.",
        "Не включается: резервные копии (.sra) и копии этого проекта не содержат библиотеку. В "
        "заметках и расшифровках могут быть персональные данные, а статьи вам, возможно, нельзя "
        "передавать дальше."),
    "library.backup_on": (
        "Included: backups (.sra) and copies of this project carry the library and its "
        "documents. Pass them on only where you may, and keep backups safe.",
        "Iekļauta: šī projekta rezerves kopijās (.sra) un kopijās ir bibliotēka un tās dokumenti. "
        "Nododiet tās tālāk tikai tur, kur drīkstat, un glabājiet rezerves kopijas droši.",
        "Включается: резервные копии (.sra) и копии этого проекта содержат библиотеку и её "
        "документы. Передавайте их только туда, куда можно, и храните копии надёжно."),
    "library.card_backup_off": (
        "Not included in backups and project copies (change on the library page).",
        "Nav iekļauta rezerves kopijās un projekta kopijās (maināms bibliotēkas lapā).",
        "Не включается в резервные копии и копии проекта (меняется на странице библиотеки)."),
    "library.card_backup_on": (
        "Included in backups and project copies (change on the library page).",
        "Iekļauta rezerves kopijās un projekta kopijās (maināms bibliotēkas lapā).",
        "Включается в резервные копии и копии проекта (меняется на странице библиотеки)."),
    "library.progress.read": ("Reading {name}: page {done} of {total}…",
                              "Nolasa {name}: {done}. lappuse no {total}…",
                              "Чтение {name}: страница {done} из {total}…"),
    "library.progress.ocr": ("Reading {name} with local OCR: page {done} of {total}…",
                             "Nolasa {name} ar lokālo OCR: {done}. lappuse no {total}…",
                             "Распознавание {name} локальным OCR: страница {done} из {total}…"),
    "library.progress.index": ("Indexing {name}: {total} passages…",
                               "Indeksē {name}: fragmenti — {total}…",
                               "Индексирование {name}: фрагментов — {total}…"),
    "library.progress.document": ("Reading the documents again: {done} of {total}…",
                                  "Dokumenti tiek nolasīti vēlreiz: {done} no {total}…",
                                  "Документы перечитываются: {done} из {total}…"),
    "library.cancel": ("Cancel", "Atcelt", "Отменить"),
    "library.lang.en": ("English", "Angļu", "Английский"),
    "library.lang.lv": ("Latvian", "Latviešu", "Латышский"),
    "library.lang.ru": ("Russian", "Krievu", "Русский"),
    "library.lang.other": ("Other language", "Cita valoda", "Другой язык"),
    "library.version_chip": ("version {version}", "versija {version}", "версия {version}"),
    "library.added": ("added {date}", "pievienots {date}", "добавлен {date}"),
    "library.ocr_pages": ("Read with local OCR: page {pages}",
                          "Nolasīts ar lokālo OCR: lappuse {pages}",
                          "Распознано локальным OCR: страница {pages}"),
    "library.open": ("Open", "Atvērt", "Открыть"),
    "library.remove": ("Remove", "Noņemt", "Удалить"),
    "library.remove_tip": (
        "Removes the document, its passages and its search index at once. The file you added "
        "it from stays where it is.",
        "Uzreiz noņem dokumentu, tā fragmentus un tā meklēšanas indeksu. Fails, no kura to "
        "pievienojāt, paliek savā vietā.",
        "Сразу удаляет документ, его фрагменты и его поисковый индекс. Файл, из которого вы его "
        "добавили, остаётся на месте."),
    "library.search_title": ("Search", "Meklēšana", "Поиск"),
    "library.search_body": (
        "Searches this project's passages only, on this computer. Other forms of a word are "
        "found too: students and student, vientulības and vientulība, одиночества and "
        "одиночество.",
        "Meklē tikai šī projekta fragmentos, šajā datorā. Tiek atrastas arī citas vārda formas: "
        "students un student, vientulības un vientulība, одиночества un одиночество.",
        "Ищет только во фрагментах этого проекта, на этом компьютере. Находятся и другие формы "
        "слова: students и student, vientulības и vientulība, одиночества и одиночество."),
    "library.query": ("Search the library", "Meklēt bibliotēkā", "Поиск по библиотеке"),
    "library.query_hint": ("Words to find, e.g. withdrawing consent",
                           "Meklējamie vārdi, piem., piekrišanas atsaukšana",
                           "Слова для поиска, напр. отзыв согласия"),
    "library.search": ("Search", "Meklēt", "Найти"),
    "library.filter.type": ("Type", "Veids", "Тип"),
    "library.filter.any_type": ("Any type", "Jebkurš veids", "Любой тип"),
    "library.filter.language": ("Language", "Valoda", "Язык"),
    "library.filter.any_language": ("Any language", "Jebkura valoda", "Любой язык"),
    "library.filter.date": ("Added", "Pievienots", "Добавлено"),
    "library.filter.date.any": ("Any time", "Jebkurā laikā", "За всё время"),
    "library.filter.date.week": ("In the last 7 days", "Pēdējās 7 dienās",
                                 "За последние 7 дней"),
    "library.filter.date.month": ("In the last 30 days", "Pēdējās 30 dienās",
                                  "За последние 30 дней"),
    "library.filter.date.year": ("In the last year", "Pēdējā gadā", "За последний год"),
    "library.no_terms": (
        "Type a word to search for: words such as “the” or “and” alone find nothing.",
        "Ierakstiet meklējamo vārdu: tādi vārdi kā “un” vai “ir” vieni paši neko neatrod.",
        "Введите слово для поиска: такие слова, как «и» или «в», сами по себе ничего не находят."),
    "library.no_results": ("No passage of this library matches “{query}”.",
                           "Neviens šīs bibliotēkas fragments neatbilst vaicājumam “{query}”.",
                           "Ни один фрагмент этой библиотеки не соответствует запросу «{query}»."),
    "library.count": (
        "{shown} of {total} matching passages · searched on this computer, nothing was sent",
        "{shown} no {total} atbilstošajiem fragmentiem · meklēts šajā datorā, nekas netika "
        "nosūtīts",
        "{shown} из {total} подходящих фрагментов · поиск на этом компьютере, ничего не "
        "отправлено"),
    "library.page": ("page {page}", "{page}. lappuse", "стр. {page}"),
    "library.open_page": ("Open page {page}", "Atvērt {page}. lappusi", "Открыть страницу {page}"),
    "library.open_document": ("Open the document", "Atvērt dokumentu", "Открыть документ"),
    "library.why": ("Why this source?", "Kāpēc šis avots?", "Почему этот источник?"),
    "library.why_hide": ("Hide the reasons", "Paslēpt iemeslus", "Скрыть причины"),
    "library.why.rank": (
        "Rank {rank} of {total} matching passages (BM25 score {score}).",
        "{rank}. vieta no {total} atbilstošajiem fragmentiem (BM25 vērtējums {score}).",
        "Место {rank} из {total} подходящих фрагментов (оценка BM25 {score})."),
    "library.why.matched": ("Words of your search in this passage: {words}.",
                            "Jūsu meklējuma vārdi šajā fragmentā: {words}.",
                            "Слова вашего запроса в этом фрагменте: {words}."),
    "library.why.missing": ("Not in this passage: {words}.", "Šajā fragmentā nav: {words}.",
                            "В этом фрагменте нет: {words}."),
    "library.why.method": (
        "Ranked by BM25 on this computer: rarer words and shorter passages count more; a word "
        "ending in “…” also matches its other forms.",
        "Sakārtots pēc BM25 šajā datorā: retāki vārdi un īsāki fragmenti nozīmē vairāk; vārds, "
        "kas beidzas ar “…”, atbilst arī citām tā formām.",
        "Ранжировано по BM25 на этом компьютере: более редкие слова и более короткие фрагменты "
        "весят больше; слово, оканчивающееся на «…», совпадает и с другими его формами."),
    "library.why.filters": ("Filters: {filters}.", "Filtri: {filters}.", "Фильтры: {filters}."),
    "library.searched": ("Searched on this computer: {passages}.",
                         "Meklēts šajā datorā: {passages}.",
                         "Поиск на этом компьютере: {passages}."),
    "library.open_failed": ("{name} could not be opened: {error}",
                            "{name} neizdevās atvērt: {error}",
                            "Не удалось открыть {name}: {error}"),
    "library.opened_system": ("{name} opened in the system's viewer.",
                              "{name} atvērts sistēmas skatītājā.",
                              "{name} открыт в системной программе просмотра."),
    "library.viewer_status": ("Showing page {page} of “{title}”.",
                              "Rādīta “{title}” {page}. lappuse.",
                              "Показана страница {page} документа «{title}»."),
    "library.viewer_title": ("{title} — page {page} of {pages}",
                             "{title} — {page}. lappuse no {pages}",
                             "{title} — страница {page} из {pages}"),
    "library.viewer_passage": ("Cited passage {cite}: {text}", "Citētais fragments {cite}: {text}",
                               "Цитируемый фрагмент {cite}: {text}"),
    "library.viewer_previous": ("Previous page", "Iepriekšējā lappuse", "Предыдущая страница"),
    "library.viewer_next": ("Next page", "Nākamā lappuse", "Следующая страница"),
    "library.viewer_system": ("Open in the system viewer", "Atvērt sistēmas skatītājā",
                              "Открыть в системной программе"),
    "library.cancelled": ("Adding {name} was cancelled; nothing of it was stored.",
                          "{name} pievienošana atcelta; nekas no tā netika saglabāts.",
                          "Добавление {name} отменено; ничего из него не сохранено."),
    "library.add_failed": ("{name} was not added: {reason}", "{name} netika pievienots: {reason}",
                           "{name} не добавлен: {reason}"),
    "library.duplicate": (
        "“{title}” is already in the library (the same file), so nothing was added twice.",
        "“{title}” jau ir bibliotēkā (tas pats fails), tāpēc nekas netika pievienots divreiz.",
        "«{title}» уже есть в библиотеке (тот же файл), поэтому ничего не добавлено дважды."),
    "library.added_message": ("Added “{title}”: {passages}.", "Pievienots “{title}”: {passages}.",
                              "Добавлен «{title}»: {passages}."),
    "library.note.versioned": (
        "A file with this name is already in the library, so this one is labelled {label}.",
        "Fails ar šādu nosaukumu jau ir bibliotēkā, tāpēc šim ir apzīmējums {label}.",
        "Файл с таким именем уже есть в библиотеке, поэтому этот помечен как {label}."),
    "library.note.ocr_off": (
        "Page {pages} is only an image and was not read: remove the document and add it again "
        "with “Read image-only PDF pages with local OCR” ticked.",
        "Lappusē {pages} ir tikai attēls, un tā netika nolasīta: noņemiet dokumentu un "
        "pievienojiet to vēlreiz ar atzīmētu “Nolasīt PDF lappuses, kurās ir tikai attēls, ar "
        "lokālo OCR”.",
        "На странице {pages} только изображение, и она не прочитана: удалите документ и "
        "добавьте его снова, отметив «Распознавать страницы PDF, на которых только изображение, "
        "локальным OCR»."),
    "library.note.ocr_unavailable": (
        "Page {pages} is only an image and local OCR is not available here, so it cannot be "
        "searched.",
        "Lappusē {pages} ir tikai attēls, un lokālais OCR šeit nav pieejams, tāpēc tajā nevar "
        "meklēt.",
        "На странице {pages} только изображение, а локальный OCR здесь недоступен, поэтому "
        "искать по ней нельзя."),
    "library.note.ocr_failed": ("Local OCR could not read page {pages}.",
                                "Lokālais OCR nespēja nolasīt lappusi {pages}.",
                                "Локальный OCR не смог прочитать страницу {pages}."),
    "library.note.ocr_limit": (
        "Pages {pages} are beyond the OCR limit of {limit} pages and were not read.",
        "Lappuses {pages} pārsniedz OCR ierobežojumu ({limit} lappuses) un netika nolasītas.",
        "Страницы {pages} превышают предел OCR ({limit} страниц) и не прочитаны."),
    "library.note.too_complex": (
        "Pages {pages} draw more than the library reads safely from one page and were left out.",
        "Lappuses {pages} satur vairāk zīmējuma datu, nekā bibliotēka droši nolasa no vienas "
        "lappuses, un tika izlaistas.",
        "Страницы {pages} содержат больше графических данных, чем библиотека безопасно читает с "
        "одной страницы, и пропущены."),
    "library.error.page_too_large": (
        "page {page} draws more than the viewer can safely show.",
        "{page}. lappusē ir vairāk zīmējuma datu, nekā skatītājs var droši parādīt.",
        "на странице {page} больше графических данных, чем просмотрщик может безопасно показать."),
    "library.error.unpacks_too_large": (
        "it unpacks to more than the library reads from one document; it may be damaged or "
        "deliberately inflated.",
        "tas atarhivējas lielāks, nekā bibliotēka nolasa no viena dokumenta; tas var būt bojāts "
        "vai apzināti uzpūsts.",
        "в распакованном виде он больше, чем библиотека читает из одного документа; возможно, он "
        "повреждён или намеренно раздут."),
    "library.note.ocr_read": (
        "Page {pages} was read with local OCR: compare its passages with the page.",
        "Lappuse {pages} nolasīta ar lokālo OCR: salīdziniet tās fragmentus ar lappusi.",
        "Страница {pages} распознана локальным OCR: сверьте её фрагменты со страницей."),
    "library.remove_failed": ("The document could not be removed: {reason}",
                              "Dokumentu neizdevās noņemt: {reason}",
                              "Не удалось удалить документ: {reason}"),
    "library.removed": (
        "Removed “{title}” with {passages}; search no longer finds them.",
        "Noņemts “{title}” kopā ar fragmentiem ({passages}); meklēšana tos vairs neatrod.",
        "Удалён «{title}» вместе с фрагментами ({passages}); поиск их больше не находит."),
    "library.reindex_failed": ("The documents could not be read again: {reason}",
                               "Dokumentus neizdevās nolasīt vēlreiz: {reason}",
                               "Не удалось перечитать документы: {reason}"),
    "library.reindexed": ("Read again: {documents}. The citations are unchanged.",
                          "Nolasīti vēlreiz: {documents}. Atsauces nav mainījušās.",
                          "Перечитано: {documents}. Ссылки не изменились."),
    "library.cite_gone": ("Passage {cite} is no longer in the library.",
                          "Fragmenta {cite} bibliotēkā vairs nav.",
                          "Фрагмента {cite} больше нет в библиотеке."),
    "library.open_library": ("Open the research library", "Atvērt pētījuma bibliotēku",
                             "Открыть исследовательскую библиотеку"),
    "library.card_empty": (
        "No documents yet: add papers, plans, manuals or notes to search them offline.",
        "Vēl nav dokumentu: pievienojiet rakstus, plānus, rokasgrāmatas vai piezīmes, lai tajos "
        "meklētu bezsaistē.",
        "Документов пока нет: добавьте статьи, планы, руководства или заметки, чтобы искать по "
        "ним без сети."),
    "library.card_body": (
        "Search this project's documents on this computer, with page and section citations.",
        "Meklējiet šī projekta dokumentos šajā datorā, ar lappušu un sadaļu atsaucēm.",
        "Ищите по документам этого проекта на этом компьютере, со ссылками на страницы и "
        "разделы."),
    # Why a document cannot be added or shown (research_library.LibraryError).
    "library.error.unsupported": ("{name} is not a PDF, DOCX, TXT or MD file.",
                                  "{name} nav PDF, DOCX, TXT vai MD fails.",
                                  "{name} — не файл PDF, DOCX, TXT или MD."),
    "library.error.empty": ("{name} is empty.", "{name} ir tukšs.", "{name} пуст."),
    "library.error.too_large": ("the file is {size}; the library takes files up to {limit}.",
                                "faila izmērs ir {size}; bibliotēka pieņem failus līdz {limit}.",
                                "размер файла {size}; библиотека принимает файлы до {limit}."),
    "library.error.encrypted": ("the PDF is password-protected.", "PDF ir aizsargāts ar paroli.",
                                "PDF защищён паролем."),
    "library.error.unreadable": ("the file could not be read; it may be damaged.",
                                 "failu neizdevās nolasīt; tas var būt bojāts.",
                                 "файл не удалось прочитать; возможно, он повреждён."),
    "library.error.no_text": (
        "no text could be read from {name}. For a scanned PDF, tick “Read image-only PDF pages "
        "with local OCR” and add it again.",
        "no {name} neizdevās nolasīt tekstu. Skenētam PDF atzīmējiet “Nolasīt PDF lappuses, "
        "kurās ir tikai attēls, ar lokālo OCR” un pievienojiet to vēlreiz.",
        "из {name} не удалось прочитать текст. Для отсканированного PDF отметьте «Распознавать "
        "страницы PDF, на которых только изображение, локальным OCR» и добавьте его снова."),
    "library.error.too_many_pages": ("it has {pages} pages; the library takes up to {limit}.",
                                     "tajā ir {pages} lappuses; bibliotēka pieņem līdz {limit}.",
                                     "в нём {pages} страниц; библиотека принимает до {limit}."),
    "library.error.too_much_text": (
        "it holds more text than the library takes from one document.",
        "tajā ir vairāk teksta, nekā bibliotēka pieņem no viena dokumenta.",
        "в нём больше текста, чем библиотека принимает из одного документа."),
    "library.error.missing": ("the stored copy of {name} is missing.",
                              "{name} saglabātās kopijas nav.",
                              "сохранённой копии {name} нет."),
    "library.error.changed": ("the stored copy of {name} has changed since it was added.",
                              "{name} saglabātā kopija ir mainījusies kopš pievienošanas.",
                              "сохранённая копия {name} изменилась после добавления."),
    "library.error.newer_format": (
        "This library was written by a newer version of the program (format {found}); this "
        "version reads up to format {supported}. Nothing was changed.",
        "Šo bibliotēku ierakstīja jaunāka programmas versija (formāts {found}); šī versija lasa "
        "līdz formātam {supported}. Nekas netika mainīts.",
        "Эта библиотека записана более новой версией программы (формат {found}); эта версия "
        "читает формат до {supported}. Ничего не изменено."),
    "library.error.cancelled": ("cancelled.", "atcelts.", "отменено."),
    "library.error.no_page": ("the document has no page {page}.", "dokumentā nav {page}. lappuses.",
                              "в документе нет страницы {page}."),
    "library.error.ocr_language": ("this OCR language is not installed.",
                                   "šī OCR valoda nav instalēta.",
                                   "этот язык OCR не установлен."),
    "library.error.language": ("the language is not one the library knows.",
                               "bibliotēka šo valodu nepazīst.",
                               "библиотека не знает этот язык."),
    "library.error.no_document": ("the document is no longer in the library.",
                                  "dokumenta bibliotēkā vairs nav.",
                                  "документа больше нет в библиотеке."),
    "library.error.fts5_unavailable": (
        "full-text search is not available in this program's database engine.",
        "pilnteksta meklēšana šīs programmas datubāzes dzinējā nav pieejama.",
        "полнотекстовый поиск недоступен в движке базы данных этой программы."),
    "library.error.tokenizer_unavailable": ("this search setting is not available here.",
                                            "šis meklēšanas iestatījums šeit nav pieejams.",
                                            "эта настройка поиска здесь недоступна."),
    # Ask with sources (library_ask.py).
    # Hardening (independent review verify-stage37-rag).
    "library.error.unsafe_source": (
        "the library refers to a file it did not store itself (for example in a restored "
        "backup), so it is never opened.",
        "bibliotēka norāda uz failu, ko tā pati nav saglabājusi (piemēram, atjaunotā rezerves "
        "kopijā), tāpēc tas netiek atvērts.",
        "библиотека ссылается на файл, который она сама не сохраняла (например, в "
        "восстановленной резервной копии), поэтому он не открывается."),
    "library.error.damaged": (
        "The library file of this project could not be read; it may be damaged ({detail}). "
        "Nothing was changed, and the stored documents are kept in the project's library "
        "folder. Backups and copies of the project leave the library out until it can be read.",
        "Šī projekta bibliotēkas failu neizdevās nolasīt; tas var būt bojāts ({detail}). Nekas "
        "netika mainīts, un saglabātie dokumenti paliek projekta bibliotēkas mapē. Projekta "
        "rezerves kopijās un kopijās bibliotēka netiek iekļauta, līdz to atkal var nolasīt.",
        "Файл библиотеки этого проекта не удалось прочитать; возможно, он повреждён ({detail}). "
        "Ничего не изменено, сохранённые документы остаются в папке библиотеки проекта. "
        "Резервные копии и копии проекта не включают библиотеку, пока её нельзя прочитать."),
    "library.error.locked": (
        "The library is being written by another window of the program. Try again in a moment.",
        "Bibliotēkā pašlaik raksta cits programmas logs. Mēģiniet vēlreiz pēc brīža.",
        "В библиотеку сейчас пишет другое окно программы. Повторите попытку через минуту."),
    "library.error.unwritable": (
        "The library could not be opened: this program may not read or write its folder "
        "({detail}).",
        "Bibliotēku neizdevās atvērt: programma nedrīkst lasīt vai rakstīt tās mapē ({detail}).",
        "Библиотеку не удалось открыть: программе нельзя читать или писать в её папку "
        "({detail})."),
    "library.failed_title": ("The research library of “{project}” could not be opened",
                             "Projekta “{project}” pētījuma bibliotēku neizdevās atvērt",
                             "Исследовательскую библиотеку проекта «{project}» не удалось открыть"),
    "library.retry": ("Try again", "Mēģināt vēlreiz", "Повторить"),
    "library.failed_backup": (
        "While the library cannot be read, backups and copies of this project are made without "
        "it, and say so.",
        "Kamēr bibliotēku nevar nolasīt, šī projekta rezerves kopijas un kopijas tiek veidotas "
        "bez tās, un tas tiek pateikts.",
        "Пока библиотеку нельзя прочитать, резервные копии и копии проекта создаются без неё, и "
        "об этом сообщается."),
    "library.not_opened": ("{name} was not opened: {reason}", "{name} netika atvērts: {reason}",
                           "{name} не открыт: {reason}"),
    "library.card_unreadable": (
        "The library of this project cannot be read by this version; open it for details.",
        "Šī versija nevar nolasīt šī projekta bibliotēku; atveriet to, lai uzzinātu vairāk.",
        "Эта версия не может прочитать библиотеку проекта; откройте её, чтобы узнать подробности."),
    "library.ask.title": ("Ask with sources", "Jautāt ar avotiem", "Спросить по источникам"),
    "library.ask.intro": (
        "Optional. Your question goes to the AI provider chosen in Settings together with only "
        "the passages you tick here, after you have seen exactly what is sent. Search works "
        "without it.",
        "Nav obligāti. Jūsu jautājums tiek nosūtīts iestatījumos izvēlētajam MI pakalpojumu "
        "sniedzējam kopā tikai ar šeit atzīmētajiem fragmentiem, pēc tam kad esat redzējis "
        "tieši to, kas tiks nosūtīts. Meklēšana darbojas arī bez tā.",
        "Необязательно. Ваш вопрос отправляется провайдеру ИИ, выбранному в настройках, вместе "
        "только с отмеченными здесь фрагментами, после того как вы увидите, что именно будет "
        "отправлено. Поиск работает и без этого."),
    "library.ask.question": ("Your question", "Jūsu jautājums", "Ваш вопрос"),
    "library.ask.question_hint": ("e.g. Which statements are reverse-scored?",
                                  "piem., Kuri apgalvojumi tiek vērtēti apgriezti?",
                                  "напр. Какие утверждения оцениваются в обратном порядке?"),
    "library.ask.find": ("Find passages", "Atrast fragmentus", "Найти фрагменты"),
    "library.ask.none": (
        "No passage of this library matches the question, so there is nothing to send. Nothing "
        "was sent.",
        "Neviens šīs bibliotēkas fragments neatbilst jautājumam, tāpēc nav ko sūtīt. Nekas "
        "netika nosūtīts.",
        "Ни один фрагмент этой библиотеки не соответствует вопросу, поэтому отправлять нечего. "
        "Ничего не отправлено."),
    "library.ask.passages": ("Passages that may be sent: tick the ones to send",
                             "Fragmenti, kurus var nosūtīt: atzīmējiet sūtāmos",
                             "Фрагменты, которые можно отправить: отметьте нужные"),
    "library.ask.choose": ("Tick at least one passage to prepare the request.",
                           "Atzīmējiet vismaz vienu fragmentu, lai sagatavotu pieprasījumu.",
                           "Отметьте хотя бы один фрагмент, чтобы подготовить запрос."),
    "library.ask.sent_passages": ("Passages: {passages} ({cites})", "Fragmenti: {passages} ({cites})",
                                  "Фрагменты: {passages} ({cites})"),
    "library.ask.nothing_else": (
        "Nothing else is sent: no data rows, no other passage and no document file.",
        "Nekas cits netiek nosūtīts: ne datu rindas, ne citi fragmenti, ne dokumentu faili.",
        "Больше ничего не отправляется: ни строки данных, ни другие фрагменты, ни файлы "
        "документов."),
    "library.ask.consent": (
        "Send sends exactly this request, once. The project's activity log and the library's "
        "log record the provider, the model, the tokens and the cite IDs, never the text.",
        "“Sūtīt” nosūta tieši šo pieprasījumu vienu reizi. Projekta darbību žurnālā un "
        "bibliotēkas žurnālā tiek ierakstīts pakalpojumu sniedzējs, modelis, marķieri un "
        "atsauču ID, nekad teksts.",
        "«Отправить» отправляет ровно этот запрос, один раз. Журнал проекта и журнал библиотеки "
        "записывают провайдера, модель, токены и идентификаторы ссылок, но никогда не текст."),
    "library.ask.error.no_sources": ("Not sent: no passage is ticked.",
                                     "Nav nosūtīts: neviens fragments nav atzīmēts.",
                                     "Не отправлено: не отмечен ни один фрагмент."),
    "library.ask.error.too_long": (
        "Not sent: the request is too long. Untick a passage and try again.",
        "Nav nosūtīts: pieprasījums ir pārāk garš. Noņemiet atzīmi kādam fragmentam un "
        "mēģiniet vēlreiz.",
        "Не отправлено: запрос слишком длинный. Снимите отметку с одного из фрагментов и "
        "повторите."),
    "library.ask.meta": ("Answer · {provider}, model {model} · {time} · tokens: {tokens}",
                         "Atbilde · {provider}, modelis {model} · {time} · marķieri: {tokens}",
                         "Ответ · {provider}, модель {model} · {time} · токены: {tokens}"),
    "library.ask.not_in_sources": (
        "The answer: the passages sent do not answer this question. Nothing from outside them "
        "was added.",
        "Atbilde: nosūtītie fragmenti uz šo jautājumu neatbild. Nekas ārpus tiem netika "
        "pievienots.",
        "Ответ: отправленные фрагменты не отвечают на этот вопрос. Ничего извне не добавлено."),
    "library.ask.cited": ("Citations checked: {labels}. Each names a passage that was sent.",
                          "Atsauces pārbaudītas: {labels}. Katra norāda uz nosūtītu fragmentu.",
                          "Ссылки проверены: {labels}. Каждая указывает на отправленный "
                          "фрагмент."),
    "library.ask.unknown_title": ("Citations of passages that were not sent",
                                  "Atsauces uz fragmentiem, kas netika nosūtīti",
                                  "Ссылки на фрагменты, которые не отправлялись"),
    "library.ask.unknown": (
        "{labels}: no passage with this label was sent. Treat what cites it as unsupported.",
        "{labels}: fragments ar šādu apzīmējumu netika nosūtīts. Uzskatiet to, kas uz to "
        "atsaucas, par nepamatotu.",
        "{labels}: фрагмент с такой меткой не отправлялся. Считайте то, что на него ссылается, "
        "неподтверждённым."),
    "library.ask.foreign": (
        "References to sources that were not sent: {references}. Check them before any use.",
        "Atsauces uz avotiem, kas netika nosūtīti: {references}. Pārbaudiet tās pirms "
        "lietošanas.",
        "Ссылки на источники, которые не отправлялись: {references}. Проверьте их перед "
        "использованием."),
    "library.ask.uncited": ("{statements} cite no passage: check them against the sources.",
                            "Bez atsauces uz fragmentu: {statements}. Pārbaudiet tos avotos.",
                            "Без ссылки на фрагмент: {statements}. Проверьте их по источникам."),
    "library.ask.numbers": (
        "Not found in the passages sent: {numbers}. These numbers may be invented or changed; "
        "only the sources and the engine's own results count.",
        "Nav atrasti nosūtītajos fragmentos: {numbers}. Šie skaitļi var būt izdomāti vai "
        "mainīti; nozīme ir tikai avotiem un dzinēja rezultātiem.",
        "Не найдены в отправленных фрагментах: {numbers}. Эти числа могут быть выдуманы или "
        "изменены; значение имеют только источники и результаты движка."),
})


# Stage 37 (Issue #68, review UX-3): the variable panel of the role pickers
# and reuse (duplicate a task, repeat a result with changes, recent methods,
# the items of a scale score). LV/RU drafts — needs native review
# (docs/STAGE37_UX_VARIABLES.md lists the keys).
T.update({
    "vars.search": ("Find variables", "Meklēt mainīgos", "Найти переменные"),
    "vars.search_hint": (
        "A name, a pattern such as {pattern} or a range such as {range}. Enter selects what is shown.",
        "Nosaukums, šablons, piemēram, {pattern}, vai diapazons, piemēram, {range}. Enter atlasa redzamos.",
        "Имя, шаблон, например {pattern}, или диапазон, например {range}. Enter выбирает показанные."),
    "vars.group": ("All {pattern} ({count})", "Visi {pattern} ({count})", "Все {pattern} ({count})"),
    "vars.group_tip": (
        "Select the {count} variables whose names are {stem} followed by a number",
        "Atlasīt {count} mainīgos, kuru nosaukums ir {stem} un numurs",
        "Выбрать {count} переменных с именем {stem} и номером"),
    "vars.ungroup": ("Unselect {pattern} ({count})", "Noņemt {pattern} ({count})",
                     "Снять {pattern} ({count})"),
    "vars.ungroup_tip": ("All {count} are selected: unselect them",
                         "Visi {count} ir atlasīti: noņemt atlasi",
                         "Выбраны все {count}: снять выбор"),
    "vars.more_groups": (
        "{count} more name groups: type a pattern to find them.",
        "Vēl {count} nosaukumu grupas: ierakstiet šablonu, lai tās atrastu.",
        "Ещё групп имён: {count}. Введите шаблон, чтобы найти их."),
    "vars.select_shown": ("Select all shown ({count})", "Atlasīt visus redzamos ({count})",
                          "Выбрать все показанные ({count})"),
    "vars.unselect_shown": ("Unselect shown ({count})", "Noņemt redzamos ({count})",
                            "Снять показанные ({count})"),
    "vars.count": ("Selected: {selected} of {total}", "Atlasīti: {selected} no {total}",
                   "Выбрано: {selected} из {total}"),
    "vars.count_shown": ("Selected: {selected} of {total} · shown: {shown}",
                         "Atlasīti: {selected} no {total} · redzami: {shown}",
                         "Выбрано: {selected} из {total} · показано: {shown}"),
    "vars.none_match": ("No offered variable matches “{query}”.",
                        "Neviens piedāvātais mainīgais neatbilst “{query}”.",
                        "Ни одна предложенная переменная не подходит под «{query}»."),
    "vars.show_all": ("Show all {count}", "Rādīt visus {count}", "Показать все ({count})"),
    "vars.show_chosen": ("Show only the selected", "Rādīt tikai atlasītos",
                         "Показать только выбранные"),
    "vars.collapsed": (
        "{count} more variables are listed after a search, a name group or Show all.",
        "Vēl {count} mainīgie tiek parādīti pēc meklēšanas, nosaukumu grupas vai “Rādīt visus”.",
        "Ещё переменных: {count}. Они показываются после поиска, выбора группы имён или «Показать все»."),
    "vars.none_offered": ("No variable of this dataset can take this role.",
                          "Neviens šīs datu kopas mainīgais nevar būt šajā lomā.",
                          "Ни одна переменная этого набора не подходит для этой роли."),
    "vars.not_offered": ("Not offered here:", "Šeit netiek piedāvāti:", "Здесь не предлагаются:"),
    "vars.more": ("{names} and {count} more", "{names} un vēl {count}", "{names} и ещё {count}"),
    "vars.why.identifier": ("{names} — identifier", "{names} — identifikators",
                            "{names} — идентификатор"),
    "vars.why.role": ("{names} — already {role}", "{names} — jau izvēlēts: {role}",
                      "{names} — уже выбрано: {role}"),
    "vars.why.level": ("{names} — {level}; this role takes {allowed}",
                       "{names} — {level}; šai lomai der: {allowed}",
                       "{names} — {level}; для этой роли подходят: {allowed}"),
    "vars.why.binary": ("{names} — not coded 0/1", "{names} — nav kodēts 0/1",
                        "{names} — не закодировано как 0/1"),
    "vars.why.not_numeric": ("{names} — not numeric", "{names} — nav skaitlisks",
                             "{names} — не числовая"),
    # The role a variable already has, in "already …".
    "vars.role.outcome": ("the outcome", "rezultāts", "зависимая переменная"),
    "vars.role.outcomes": ("an outcome", "rezultāts", "зависимая переменная"),
    "vars.role.group": ("the grouping variable", "grupu mainīgais", "группирующая переменная"),
    "vars.role.covariates": ("a covariate", "kovariāts", "ковариата"),
    "vars.role.measures": ("a measurement", "mērījums", "измерение"),
    "vars.role.before": ("the first measurement", "pirmais mērījums", "первое измерение"),
    "vars.role.after": ("the second measurement", "otrais mērījums", "второе измерение"),
    "vars.role.x": ("the first variable", "pirmais mainīgais", "первая переменная"),
    "vars.role.y": ("a related variable", "saistāmais mainīgais", "связываемая переменная"),
    "vars.role.ys": ("a related variable", "saistāmais mainīgais", "связываемая переменная"),
    "vars.role.a": ("the first categorical variable", "pirmais kategoriālais mainīgais",
                    "первая категориальная переменная"),
    "vars.role.b": ("the second categorical variable", "otrais kategoriālais mainīgais",
                    "вторая категориальная переменная"),
    "vars.role.predictors": ("a predictor", "prediktors", "предиктор"),
    "vars.role.categorical_predictors": ("a categorical predictor", "kategoriāls prediktors",
                                         "категориальный предиктор"),
    "vars.role.items": ("an item", "jautājums", "пункт"),
    "vars.role.variable": ("the variable", "mainīgais", "переменная"),
    # SAI Phase 1 (audit N8): the marker of a prepared dataset, shown in the
    # interface language (stored in projects as " (prepared)"). LV/RU drafts.
    "data.prepared_suffix": ("(prepared)", "(sagatavota)", "(подготовленная)"),
    # SAI Phase 1 (audit N1): the Stage 37 roles. LV/RU are drafts for native review.
    "vars.role.mediators": ("a mediator (M)", "mediators (M)", "медиатор (M)"),
    "vars.role.w": ("the moderator (W)", "moderators (W)", "модератор (W)"),
    "vars.role.factors": ("a categorical covariate", "kategoriāls kovariāts",
                          "категориальная ковариата"),
    "vars.role.product_a": ("the first part of the product term",
                            "reizinājuma pirmais loceklis", "первый множитель произведения"),
    "vars.role.product_b": ("the second part of the product term",
                            "reizinājuma otrais loceklis", "второй множитель произведения"),
    "vars.role.variables": ("a described variable", "aprakstāmais mainīgais",
                            "описываемая переменная"),
    # The items of a scale score (Data → Prepare), for its reliability.
    "pick.score_items": ("Items of {score} ({count})", "{score} jautājumi ({count})",
                         "Пункты {score} ({count})"),
    "pick.score_items_tip": (
        "The items {score} was scored from in Data → Prepare",
        "Jautājumi, no kuriem {score} aprēķināts sadaļā “Dati” → “Sagatavot”",
        "Пункты, из которых {score} рассчитан в разделе «Данные» → «Подготовка»"),
    # Reuse: a task duplicated, a result repeated with changes.
    "task.duplicate_tip": (
        "Duplicate “{title}”: a new task with the same question, variables and method",
        "Dublēt “{title}”: jauns uzdevums ar to pašu jautājumu, mainīgajiem un metodi",
        "Дублировать «{title}»: новая задача с тем же вопросом, переменными и методом"),
    "task.copy_notice": (
        "A copy of “{title}”: the same question, variables and method. It becomes a new task when it runs; the original stays as it is. Every confirmation is asked again, and the link to a hypothesis is chosen again in step 1.",
        "“{title}” kopija: tas pats jautājums, mainīgie un metode. Pēc aprēķina tā kļūst par jaunu uzdevumu; oriģināls paliek nemainīgs. Katrs apstiprinājums tiek prasīts vēlreiz, un saiti ar hipotēzi izvēlas vēlreiz 1. solī.",
        "Копия «{title}»: тот же вопрос, переменные и метод. После расчёта она становится новой задачей; оригинал не меняется. Каждое подтверждение запрашивается снова, а связь с гипотезой выбирается заново на шаге 1."),
    "results.repeat": ("Repeat with changes", "Atkārtot ar izmaiņām", "Повторить с изменениями"),
    "results.repeat_tip": (
        "Open this analysis as a new task with the same variables; the confirmations are asked again",
        "Atvērt šo analīzi kā jaunu uzdevumu ar tiem pašiem mainīgajiem; apstiprinājumi tiek prasīti vēlreiz",
        "Открыть этот анализ как новую задачу с теми же переменными; подтверждения запрашиваются снова"),
    "results.repeat_named": ("Repeat “{title}” with changes", "Atkārtot “{title}” ar izmaiņām",
                             "Повторить «{title}» с изменениями"),
    "results.others": ("Other results", "Citi rezultāti", "Другие результаты"),
    "results.other_open_tip": ("Show this result from its beginning",
                               "Rādīt šo rezultātu no sākuma",
                               "Показать этот результат с начала"),
    # Recent methods (All methods).
    "catalog.recent": ("Recently used", "Nesen izmantotās", "Недавно использованные"),
    "catalog.recent_last": ("Last: {title} · {time}", "Pēdējā: {title} · {time}",
                            "Последний: {title} · {time}"),
    "catalog.recent_tip": (
        "Opens with the variables and options of its last run; every confirmation is asked again",
        "Atveras ar pēdējā aprēķina mainīgajiem un iestatījumiem; katrs apstiprinājums tiek prasīts vēlreiz",
        "Открывается с переменными и параметрами последнего расчёта; каждое подтверждение запрашивается снова"),
    "analyze.recent_notice": (
        "Filled in from your last {method} ({time}): the same variables and options. Every confirmation is asked again.",
        "Aizpildīts no jūsu pēdējās metodes {method} ({time}): tie paši mainīgie un iestatījumi. Katrs apstiprinājums tiek prasīts vēlreiz.",
        "Заполнено по вашему последнему расчёту «{method}» ({time}): те же переменные и параметры. Каждое подтверждение запрашивается снова."),
})


# Stage 37 integration (docs/STAGE37_INTEGRATION.md): the Settings sections
# *Export defaults* and *Research library and privacy*, which show and change
# the export branch's and the library branch's real settings.
# LV/RU drafts — needs native review.
T.update({
    "settings.section.export": ("Export defaults", "Eksporta noklusējumi",
                                "Параметры экспорта по умолчанию"),
    "settings.export_body": (
        "The choices each Export card starts with. Choosing a format, the separator or the "
        "byte-order mark on an Export card changes them here too.",
        "Izvēles, ar kurām sākas katra eksporta kartīte. Ja eksporta kartītē izvēlaties formātu, "
        "atdalītāju vai baitu secības zīmi, tās mainās arī šeit.",
        "Варианты, с которых начинается каждая карточка экспорта. Если выбрать формат, "
        "разделитель или метку порядка байтов на карточке экспорта, они изменятся и здесь."),
    "settings.export_format.data": ("Data page", "Datu lapa", "Страница данных"),
    "settings.export_format.results": ("Results page", "Rezultātu lapa", "Страница результатов"),
    "settings.export_format.reports": ("Reports page", "Pārskatu lapa", "Страница отчётов"),
    "settings.export_layout_default": (
        "Not chosen yet: in Latvian and Russian the separator is a semicolon, in English a comma.",
        "Vēl nav izvēlēts: latviešu un krievu valodā atdalītājs ir semikols, angļu valodā komats.",
        "Ещё не выбрано: на латышском и русском разделитель — точка с запятой, на английском — "
        "запятая."),
    "settings.export_privacy": (
        "Exports are written only where you save them; nothing is uploaded. A research library is "
        "never part of an export.",
        "Eksportētie faili tiek ierakstīti tikai tur, kur tos saglabājat; nekas netiek augšupielādēts. "
        "Pētījuma bibliotēka nekad nav eksporta daļa.",
        "Файлы экспорта записываются только туда, куда вы их сохраняете; ничего не загружается в "
        "сеть. Исследовательская библиотека никогда не входит в экспорт."),
    "settings.section.library": ("Research library and privacy", "Pētījuma bibliotēka un privātums",
                                 "Исследовательская библиотека и конфиденциальность"),
    "settings.library_backend_fts5": (
        "Search index: SQLite {sqlite} full-text search (FTS5) on this computer.",
        "Meklēšanas indekss: SQLite {sqlite} pilnteksta meklēšana (FTS5) šajā datorā.",
        "Поисковый индекс: полнотекстовый поиск SQLite {sqlite} (FTS5) на этом компьютере."),
    "settings.library_backend_plain": (
        "Search index: this computer's SQLite {sqlite} has no full-text search; the library "
        "searches with its own slower method, still on this computer.",
        "Meklēšanas indekss: šī datora SQLite {sqlite} nav pilnteksta meklēšanas; bibliotēka meklē "
        "ar savu lēnāko metodi, joprojām šajā datorā.",
        "Поисковый индекс: в SQLite {sqlite} на этом компьютере нет полнотекстового поиска; "
        "библиотека ищет собственным, более медленным способом, тоже на этом компьютере."),
    "settings.library_ask": (
        "Ask with sources sends only the passages you tick, to the AI provider above, after you "
        "have seen the exact request; each request is approved on its own.",
        "Jautāt ar avotiem nosūta tikai jūsu atzīmētos fragmentus augstāk norādītajam MI "
        "pakalpojumu sniedzējam pēc tam, kad esat redzējis precīzu pieprasījumu; katru pieprasījumu "
        "apstiprina atsevišķi.",
        "«Спросить с источниками» отправляет только отмеченные вами фрагменты указанному выше "
        "провайдеру ИИ, после того как вы увидели точный запрос; каждый запрос подтверждается "
        "отдельно."),
    "settings.library_ask_ready": ("Set up: {provider} · {model}.",
                                   "Iestatīts: {provider} · {model}.",
                                   "Настроено: {provider} · {model}."),
    "settings.library_ask_off": (
        "No AI provider is set up, so Ask with sources is off; search works without it.",
        "Nav iestatīts neviens MI pakalpojumu sniedzējs, tāpēc Jautāt ar avotiem ir izslēgts; "
        "meklēšana darbojas bez tā.",
        "Провайдер ИИ не настроен, поэтому «Спросить с источниками» выключено; поиск работает и "
        "без него."),
    "settings.library_no_project": (
        "Open a project to choose whether its library is included in backups and copies (off by "
        "default).",
        "Atveriet projektu, lai izvēlētos, vai tā bibliotēka tiek iekļauta rezerves kopijās un "
        "kopijās (pēc noklusējuma nē).",
        "Откройте проект, чтобы выбрать, включается ли его библиотека в резервные копии и копии "
        "(по умолчанию нет)."),
    "settings.library_open": ("Open the research library", "Atvērt pētījuma bibliotēku",
                              "Открыть исследовательскую библиотеку"),
})

# Engine-facing confirmation and option labels: canonical English (kept in
# provenance) → displayed LV/RU. Method names stay international.
LABELS: dict[str, tuple[str, str]] = {
    "I checked that the items are meant to measure one construct": (
        "Es pārbaudīju, ka jautājumi ir paredzēti viena konstrukta mērīšanai",
        "Я проверил(а), что пункты предназначены для измерения одного конструкта"),
    "300 resamples": ("300 atkārtotas izlases", "300 повторных выборок"),
    "I checked that these columns hold answers to single items, not total or mean scores": (
        "Es pārbaudīju, ka šajās kolonnās ir atbildes uz atsevišķiem jautājumiem, nevis kopējie vai vidējie rādītāji",
        "Я проверил(а), что в этих столбцах ответы на отдельные пункты, а не суммарные или средние баллы"),
    "I checked that the items measure one construct and reversed items are recoded": (
        "Es pārbaudīju, ka jautājumi mēra vienu konstruktu un apgrieztie jautājumi ir pārkodēti",
        "Я проверил(а), что пункты измеряют один конструкт и обратные пункты перекодированы"),
    "I checked the study design, measurement scales, independence and suitability": (
        "Es pārbaudīju pētījuma plānu, mērījumu skalas, neatkarību un piemērotību",
        "Я проверил(а) дизайн исследования, шкалы измерения, независимость и пригодность"),
    "For Pearson only: I reviewed linearity, outliers, independence and suitability of the variables": (
        "Tikai Pīrsonam: es pārskatīju linearitāti, izlēcējus, neatkarību un mainīgo piemērotību",
        "Только для Пирсона: я проверил(а) линейность, выбросы, независимость и пригодность переменных"),
    "I confirmed the measurement scales and study assumptions (Pearson: quantitative and linear; Spearman: ordinal or quantitative)": (
        "Es apstiprināju mērījumu skalas un pētījuma pieņēmumus (Pīrsons: kvantitatīvi un lineāri; Spīrmens: ordināli vai kvantitatīvi)",
        "Я подтвердил(а) шкалы измерения и допущения (Пирсон: количественные и линейные; Спирмен: порядковые или количественные)"),
    "I confirmed two categorical scales and independent observations": (
        "Es apstiprināju divas kategoriālas skalas un neatkarīgus novērojumus",
        "Я подтвердил(а) две категориальные шкалы и независимые наблюдения"),
    "I confirm that the two groups contain independent observations": (
        "Es apstiprinu, ka abās grupās ir neatkarīgi novērojumi",
        "Я подтверждаю, что две группы содержат независимые наблюдения"),
    "For Welch only: I reviewed outcome distributions, outliers and suitability of mean comparisons": (
        "Tikai Velčam: es pārskatīju rezultāta sadalījumus, izlēcējus un vidējo salīdzināšanas piemērotību",
        "Только для Уэлча: я проверил(а) распределения, выбросы и уместность сравнения средних"),
    "I confirm the groups contain independent participants": (
        "Es apstiprinu, ka grupās ir neatkarīgi dalībnieki",
        "Я подтверждаю, что в группах независимые участники"),
    "I reviewed distributions, outliers and assumptions of the chosen test": (
        "Es pārskatīju sadalījumus, izlēcējus un izvēlētā testa pieņēmumus",
        "Я проверил(а) распределения, выбросы и допущения выбранного теста"),
    "Each row contains two measurements from the SAME participant": (
        "Katrā rindā ir divi TĀ PAŠA dalībnieka mērījumi",
        "Каждая строка содержит два измерения ОДНОГО участника"),
    "I reviewed difference scores, their symmetry/normality as appropriate, outliers and independence between participants": (
        "Es pārskatīju starpību rādītājus, to simetriju/normalitāti, izlēcējus un dalībnieku neatkarību",
        "Я проверил(а) разности, их симметрию/нормальность, выбросы и независимость участников"),
    "Selected columns measure the same construct in the SAME participants": (
        "Izvēlētās kolonnas mēra to pašu konstruktu TIEM PAŠIEM dalībniekiem",
        "Выбранные столбцы измеряют один конструкт у ОДНИХ И ТЕХ ЖЕ участников"),
    "I reviewed measurement scales, difference scores, outliers and design assumptions": (
        "Es pārskatīju mērījumu skalas, starpību rādītājus, izlēcējus un plāna pieņēmumus",
        "Я проверил(а) шкалы измерения, разности, выбросы и допущения дизайна"),
    "I reviewed linearity, independence, outliers and predictor scales": (
        "Es pārskatīju linearitāti, neatkarību, izlēcējus un prediktoru skalas",
        "Я проверил(а) линейность, независимость, выбросы и шкалы предикторов"),
    "I confirmed independent observations, outcome coding, quantitative predictors and logit-linearity assumptions": (
        "Es apstiprināju neatkarīgus novērojumus, iznākuma kodējumu, kvantitatīvus prediktorus un logit linearitāti",
        "Я подтвердил(а) независимость наблюдений, кодирование исхода, количественные предикторы и линейность логита"),
    "I reviewed independent observations, quantitative covariates, group design, covariate timing, linearity and outliers": (
        "Es pārskatīju novērojumu neatkarību, kvantitatīvos kovariātus, grupu plānu, kovariātu laiku, linearitāti un izlēcējus",
        "Я проверил(а) независимость наблюдений, количественные ковариаты, групповой дизайн, время измерения ковариат, линейность и выбросы"),
    "Omega 95% bootstrap CI": ("Omega 95% bootstrap TI", "95% бутстреп-ДИ для омеги"),
    "Off (fast)": ("Izslēgts (ātri)", "Выключено (быстро)"),
    "200 resamples (exploratory)": ("200 atkārtojumi (izpētei)", "200 повторов (для поиска)"),
    "500 resamples (more stable)": ("500 atkārtojumi (stabilāk)", "500 повторов (стабильнее)"),
    "Exploratory method": ("Izpētes metode", "Метод"),
    "Principal-axis factors (EFA)": ("Galveno asu faktori (EFA)", "Факторы главных осей (EFA)"),
    "Principal components (PCA)": ("Galvenās komponentes (PCA)", "Главные компоненты (PCA)"),
    "Number of factors/components": ("Faktoru/komponentu skaits", "Число факторов/компонент"),
    "Factor rotation": ("Faktoru rotācija", "Вращение факторов"),
    "None": ("Nav", "Нет"),
    "Varimax (orthogonal EFA)": ("Varimax (ortogonāla EFA)", "Varimax (ортогональная EFA)"),
    "Oblimin (correlated factors)": ("Oblimin (korelēti faktori)", "Oblimin (коррелированные факторы)"),
    "Correlation method": ("Korelācijas metode", "Метод корреляции"),
    "Matrix method": ("Matricas metode", "Метод матрицы"),
    "Statistical method": ("Statistiskā metode", "Статистический метод"),
    "Omnibus method": ("Kopējā testa metode", "Общий тест"),
    "Paired test": ("Pāru tests", "Парный тест"),
    "Repeated-measures method": ("Atkārtoto mērījumu metode", "Метод повторных измерений"),
    "Use HC3 heteroskedasticity-robust coefficient standard errors": (
        "Izmantot HC3 heteroskedasticitātei robustas standartkļūdas",
        "Использовать робастные к гетероскедастичности стандартные ошибки HC3"),
    "No": ("Nē", "Нет"),
    "Yes": ("Jā", "Да"),
    "Model": ("Modelis", "Модель"),
    "ANCOVA (common slopes)": ("ANCOVA (kopīgi slīpumi)", "ANCOVA (общие наклоны)"),
    "GLM (group × covariate interactions)": ("GLM (grupa × kovariāts mijiedarbības)",
                                              "GLM (взаимодействия группа × ковариата)"),
    # Stage 36 batch analyses
    "Multiple-comparison adjustment": ("Daudzkārtējo salīdzinājumu korekcija",
                                       "Поправка на множественные сравнения"),
    "Holm (familywise error)": ("Holms (kopējā kļūda)", "Холм (групповая ошибка)"),
    "Benjamini–Hochberg (false discovery rate)": ("Benjamini–Hohbergs (kļūdaino atklājumu daļa)",
                                                  "Бенджамини–Хохберг (доля ложных открытий)"),
    "Bonferroni (familywise error)": ("Bonferroni (kopējā kļūda)", "Бонферрони (групповая ошибка)"),
    "None (raw p only)": (
        "Nav (tikai nekoriģētās p vērtības)",
        "Нет (только нескорректированные p)"),
    "Kendall’s τ-b": ("Kendala τ-b", "τ-b Кендалла"),
    "Spearman p-value": ("Spīrmena p vērtība", "p-значение Спирмена"),
    "Permutation (as the single analysis)": ("Permutāciju (kā atsevišķā analīzē)",
                                             "Перестановочное (как в одиночном анализе)"),
    "t approximation (as SPSS reports)": ("t aproksimācija (kā SPSS)", "t-приближение (как в SPSS)"),
    "Test for two groups": ("Tests divām grupām", "Критерий для двух групп"),
    # Method choices (Stage 36.8 locale audit): the name stays recognisable,
    # written as the sentences of this table already write it.
    "Spearman’s ρ": ("Spīrmena ρ", "ρ Спирмена"),
    "Pearson’s r": ("Pīrsona r", "r Пирсона"),
    "Mann–Whitney U": ("Manna–Vitnija U", "U-критерий Манна–Уитни"),
    "Welch’s independent t": ("Velča t neatkarīgām izlasēm",
                              "t-критерий Уэлча для независимых выборок"),
    "Kruskal–Wallis H": ("Kraskela–Volisa H", "H-критерий Краскела–Уоллиса"),
    "Welch ANOVA": ("Velča ANOVA", "ANOVA Уэлча"),
    "One-way ANOVA": ("Vienfaktora ANOVA", "Однофакторный ANOVA"),
    "Wilcoxon signed-rank": ("Vilkoksona zīmju rangu tests", "Критерий знаковых рангов Уилкоксона"),
    "Paired-samples t-test": ("Pāru izlašu t tests", "t-критерий для парных выборок"),
    "Friedman test": ("Frīdmana tests", "Критерий Фридмана"),
    "Repeated-measures ANOVA": ("Atkārtoto mērījumu ANOVA", "ANOVA повторных измерений"),
    "I reviewed the outcome distributions, outliers and group sizes": (
        "Es pārskatīju rezultātu sadalījumus, izlēcējus un grupu lielumus",
        "Я проверил(а) распределения, выбросы и размеры групп"),
    # D35: the other names of methods that a report writes beside a hypothesis or
    # a task. LV/RU drafts — needs native review.
    "Explore distributions (boxplot, Q–Q)": (
        "Sadalījuma izpēte (kastes diagramma, Q–Q)",
        "Изучение распределений (ящичковая диаграмма, Q–Q)"),
    "Cronbach’s α": ("Kronbaha α", "α Кронбаха"),
    "McDonald’s ω + item analysis": (
        "Makdonalda ω un apgalvojumu analīze", "ω Макдональда и анализ пунктов"),
    "Scale quality: α, ω and item diagnostics": (
        "Skalas kvalitāte: α, ω un apgalvojumu diagnostika",
        "Качество шкалы: α, ω и диагностика пунктов"),
    "Questions with several answers": ("Jautājumi ar vairākām atbildēm", "Вопросы с несколькими ответами"),
    "How many people selected each answer of a question that allows several: counts, percentages "
    "of respondents and of responses, and who is counted; also for each group.": (
        "Cik cilvēku izvēlējās katru atbildi jautājumā, kurā drīkst izvēlēties vairākas: skaits, "
        "procenti no respondentiem un no atbildēm un tas, kas ir ieskaitīts; arī katrai grupai.",
        "Сколько человек выбрали каждый ответ на вопрос, где можно выбрать несколько: число, "
        "проценты от респондентов и от ответов и кто учтён; также для каждой группы."),
    "Percentages of respondents are of": ("Procentus no respondentiem rēķina no", "Проценты от респондентов считаются от"),
    "Everyone who answered the question": ("Visiem, kas atbildēja uz jautājumu", "Всех, кто ответил на вопрос"),
    "Everyone who selected at least one answer (as SPSS)": (
        "Visiem, kas izvēlējās vismaz vienu atbildi (kā SPSS)",
        "Всех, кто выбрал хотя бы один ответ (как в SPSS)"),
    "Everyone who was asked": ("Visiem, kam jautāts", "Всех, кому задали вопрос"),
    "Order of the answers": ("Atbilžu secība", "Порядок ответов"),
    "As in the question": ("Kā jautājumā", "Как в вопросе"),
    "Most frequent first": ("Vispirms biežākās", "Сначала самые частые"),
    "I compared the columns, the answers and their codes with the question: they are the answers "
    "to one question": (
        "Es salīdzināju kolonnas, atbildes un to kodus ar jautājumu: tās ir atbildes uz vienu "
        "jautājumu",
        "Я сверил(а) столбцы, ответы и их коды с вопросом: это ответы на один вопрос"),
    "Descriptive statistics of many variables": (
        "Daudzu mainīgo aprakstošā statistika", "Описательная статистика многих переменных"),
    "Chi-square test of independence": (
        "Hī kvadrāta neatkarības tests", "Критерий независимости хи-квадрат"),
    "ANCOVA / general linear model": (
        "ANCOVA / vispārīgais lineārais modelis", "ANCOVA / общая линейная модель"),
    "Groups compared on several outcomes": (
        "Grupu salīdzinājums pēc vairākiem rezultāta mainīgajiem",
        "Сравнение групп по нескольким зависимым переменным"),
    # D36: the names of the other methods and what each of them gives, on Analyze
    # and in the provenance of a result. LV/RU drafts — needs native review.
    "Exploratory factor / component analysis": (
        "Izpētošā faktoru / komponentu analīze", "Поисковый факторный / компонентный анализ"),
    "Correlation (Pearson / Spearman)": (
        "Korelācija (Pīrsona / Spīrmena)", "Корреляция (Пирсона / Спирмена)"),
    "Correlation matrix with CIs and adjusted p": (
        "Korelāciju matrica ar TI un koriģēto p", "Матрица корреляций с ДИ и скорректированным p"),
    "Two independent groups (Welch t / Mann–Whitney U)": (
        "Divas neatkarīgas grupas (Velča t / Manna–Vitnija U)",
        "Две независимые группы (t Уэлча / U Манна–Уитни)"),
    "Three or more groups (ANOVA / Welch ANOVA / Kruskal–Wallis)": (
        "Trīs vai vairākas grupas (ANOVA / Velča ANOVA / Kraskela–Volisa tests)",
        "Три или более группы (ANOVA / ANOVA Уэлча / критерий Краскела–Уоллиса)"),
    "Two paired measurements (paired t / Wilcoxon)": (
        "Divi saistīti mērījumi (pāru t tests / Vilkoksona tests)",
        "Два связанных измерения (парный t-критерий / критерий Уилкоксона)"),
    "Three or more repeated measurements (RM ANOVA / Friedman)": (
        "Trīs vai vairāki atkārtoti mērījumi (atkārtoto mērījumu ANOVA / Frīdmana tests)",
        "Три или более повторных измерения (ANOVA повторных измерений / критерий Фридмана)"),
    "Correlations: one variable with several": (
        "Korelācijas: viens mainīgais ar vairākiem", "Корреляции: одна переменная с несколькими"),
    "Frequencies or mean, median and SD with a chart that suits the measurement level.": (
        "Biežumi vai vidējais, mediāna un SD ar mērījumu līmenim piemērotu diagrammu.",
        "Частоты или среднее, медиана и SD с диаграммой, которая подходит уровню измерения."),
    "Boxplot, normal Q–Q plot and assumption diagnostics, optionally by group.": (
        "Kastes diagramma, normālais Q–Q grafiks un pieņēmumu diagnostika; ja vajadzīgs, pa grupām.",
        "Ящичковая диаграмма, нормальный график Q–Q и диагностика допущений; при желании по группам."),
    "Internal consistency of items intended to measure one construct.": (
        "Viena konstrukta mērīšanai paredzētu apgalvojumu iekšējā saskaņotība.",
        "Внутренняя согласованность пунктов, предназначенных для измерения одного конструкта."),
    "One-factor omega with item–rest correlations, loadings and optional bootstrap CI.": (
        "Viena faktora omega ar katra apgalvojuma korelāciju ar pārējiem, slodzēm un, ja vajadzīgs, "
        "butstrapa TI.",
        "Однофакторная омега с корреляцией каждого пункта с остальными, нагрузками и, при желании, "
        "бутстреп-ДИ."),
    "Cronbach’s α with its interval, one-factor ω and every item: item–total correlation, α and ω if deleted, distribution, floor and ceiling, possible reverse keying.": (
        "Kronbaha α ar intervālu, viena faktora ω un katrs apgalvojums: korelācija ar kopējo "
        "vērtību, α un ω bez tā, sadalījums, grīdas un griestu efekts, iespējams apgriezts kodējums.",
        "α Кронбаха с интервалом, однофакторная ω и каждый пункт: корреляция с общим баллом, α и ω "
        "без него, распределение, эффекты пола и потолка, возможное обратное кодирование."),
    "Factorability, retention (scree, parallel analysis) and loadings for EFA or PCA.": (
        "Datu piemērotība, faktoru skaits (īpašvērtību grafiks, paralēlā analīze) un slodzes EFA vai "
        "PCA.",
        "Пригодность данных, число факторов (график осыпи, параллельный анализ) и "
        "нагрузки для EFA или PCA."),
    "Association between two ordinal or quantitative variables, with a scatterplot.": (
        "Divu ordinālu vai kvantitatīvu mainīgo saistība ar izkliedes diagrammu.",
        "Связь двух порядковых или количественных переменных с диаграммой рассеяния."),
    "Exploratory pairwise coefficients with pairwise N, as a heatmap (no p values).": (
        "Izpētes koeficients un N katram pārim siltumkartē (bez p vērtībām).",
        "Поисковый коэффициент и N каждой пары на тепловой карте (без p-значений)."),
    "One table: N, missing, mean, SD, median, quartiles, minimum and maximum of each ordinal or quantitative variable.": (
        "Viena tabula: N, trūkstošās vērtības, vidējais, SD, mediāna, kvartiles, minimums un "
        "maksimums katram ordinālam vai kvantitatīvam mainīgajam.",
        "Одна таблица: N, пропуски, среднее, SD, медиана, квартили, минимум и максимум каждой "
        "порядковой или количественной переменной."),
    "Every pair of 2–16 variables with its N, coefficient, 95% CI and p-value; all p-values of the table adjusted together as one family.": (
        "Katrs pāris no 2–16 mainīgajiem ar tā N, koeficientu, 95% TI un p vērtību; visas tabulas p "
        "vērtības koriģētas kopā kā viena saime.",
        "Каждая пара из 2–16 переменных с её N, коэффициентом, 95% ДИ и p-значением; все p-значения "
        "таблицы скорректированы вместе как одно семейство."),
    "Association between two categorical variables with observed and expected counts.": (
        "Divu kategoriālu mainīgo saistība ar novērotajiem un sagaidāmajiem biežumiem.",
        "Связь двух категориальных переменных с наблюдаемыми и ожидаемыми частотами."),
    "Compare an ordinal or quantitative outcome between two independent groups.": (
        "Ordināla vai kvantitatīva rezultāta mainīgā salīdzinājums divās neatkarīgās grupās.",
        "Сравнение порядковой или количественной зависимой переменной в двух независимых группах."),
    "Omnibus comparison of 3–8 independent groups, with Holm-adjusted post-hoc pairs.": (
        "3–8 neatkarīgu grupu kopējais salīdzinājums ar post-hoc pāriem un Holma korekciju.",
        "Общее сравнение 3–8 независимых групп с post-hoc парами и поправкой Холма."),
    "Within-person change between two measurements of the same people.": (
        "Izmaiņas starp diviem vienu un to pašu cilvēku mērījumiem.",
        "Изменение между двумя измерениями одних и тех же людей."),
    "Change across 3+ occasions of the same people, with Holm-adjusted pairs.": (
        "Izmaiņas trijos vai vairākos vienu un to pašu cilvēku mērījumos, ar pāriem un Holma "
        "korekciju.",
        "Изменение в трёх и более измерениях одних и тех же людей, с парами и поправкой Холма."),
    "Quantitative outcome explained by quantitative predictors, with diagnostics.": (
        "Kvantitatīva rezultāta mainīgā modelis ar kvantitatīviem prediktoriem un diagnostiku.",
        "Модель количественной зависимой переменной с количественными предикторами и диагностикой."),
    "0/1 outcome explained by quantitative predictors: odds ratios, ROC and calibration.": (
        "Rezultāta mainīgā 0/1 modelis ar kvantitatīviem prediktoriem: izredžu attiecības, ROC un "
        "kalibrācija.",
        "Модель зависимой переменной 0/1 с количественными предикторами: отношения шансов, ROC и "
        "калибровка."),
    "Group differences adjusted for quantitative covariates (or group × covariate GLM).": (
        "Grupu atšķirības, koriģētas pēc kvantitatīviem kovariātiem (vai GLM ar grupas × kovariāta "
        "mijiedarbību).",
        "Различия групп с поправкой на количественные ковариаты (или GLM с взаимодействием группа × "
        "ковариата)."),
    "Pearson, Spearman or Kendall between one variable and several others in one run, with N per pair, intervals and a multiple-comparison adjustment.": (
        "Viena mainīgā Pīrsona, Spīrmena vai Kendala korelācijas ar vairākiem citiem vienā aprēķinā, "
        "ar katra pāra N, intervāliem un daudzkārtējo salīdzinājumu korekciju.",
        "Корреляции Пирсона, Спирмена или Кендалла одной переменной с несколькими другими за один "
        "расчёт, с N каждой пары, интервалами и поправкой на множественные сравнения."),
    "Kruskal–Wallis for 3–8 groups or a two-group test, on several outcomes in one run, with a multiple-comparison adjustment.": (
        "Kraskela–Volisa tests 3–8 grupām vai divu grupu tests vairākiem rezultāta mainīgajiem vienā "
        "aprēķinā, ar daudzkārtējo salīdzinājumu korekciju.",
        "Критерий Краскела–Уоллиса для 3–8 групп или критерий для двух групп по нескольким зависимым "
        "переменным за один расчёт, с поправкой на множественные сравнения."),
    "Quantitative outcome with quantitative predictors, category variables as dummy codes against a stated reference category, and an optional product term.": (
        "Kvantitatīvs rezultāta mainīgais ar kvantitatīviem prediktoriem, kategoriāliem mainīgajiem "
        "(kodēti kā fiktīvie pret norādīto atsauces kategoriju) un, ja vajadzīgs, reizinājumu.",
        "Количественная зависимая переменная с количественными предикторами, категориальными "
        "переменными (закодированы как фиктивные относительно указанной опорной категории) и, при "
        "желании, произведением."),
    "X → M → Y with one or several parallel mediators you name, covariates in every equation and a percentile bootstrap interval of each indirect effect.": (
        "X → M → Y ar vienu vai vairākiem paralēliem mediatoriem, kurus norādāt jūs, ar kovariātiem "
        "katrā vienādojumā un butstrapa procentiļu intervālu katram netiešajam efektam.",
        "X → M → Y с одним или несколькими параллельными медиаторами, которые называете вы, с "
        "ковариатами в каждом уравнении и процентильным бутстреп-интервалом каждого косвенного "
        "эффекта."),
    "X × W → Y: the interaction, simple slopes at W = mean ± 1 SD and the 16th/50th/84th percentiles, and Johnson–Neyman values of W.": (
        "X × W → Y: mijiedarbība, vienkāršie slīpumi, kad W ir vidējais ± 1 SD un 16., 50. un 84. "
        "procentile, un Džonsona–Neimana W vērtības.",
        "X × W → Y: взаимодействие, простые наклоны при W = среднее ± 1 SD и при 16-м, 50-м и 84-м "
        "процентилях, а также значения W Джонсона–Неймана."),
    "Moderated mediation: you choose whether W moderates X → M (Model 7) or M → Y (Model 14); conditional indirect effects and the index of moderated mediation with bootstrap intervals.": (
        "Moderēta mediācija: jūs izvēlaties, vai W moderē X → M (7. modelis) vai M → Y (14. "
        "modelis); nosacītie netiešie efekti un moderētās mediācijas indekss ar butstrapa "
        "intervāliem.",
        "Модерируемая медиация: вы выбираете, модерирует ли W путь X → M (модель 7) или M → Y "
        "(модель 14); условные косвенные эффекты и индекс модерируемой медиации с "
        "бутстреп-интервалами."),
    # Stage 37 (Issue #66). LV/RU drafts — needs native review.
    "Linear model with categorical covariates": (
        "Lineārais modelis ar kategoriāliem kovariātiem",
        "Линейная модель с категориальными ковариатами"),
    "Mediation (structure of PROCESS Model 4)": (
        "Mediācija (PROCESS 4. modeļa struktūra)",
        "Медиация (структура модели 4 PROCESS)"),
    "Moderation (structure of PROCESS Model 1)": (
        "Moderācija (PROCESS 1. modeļa struktūra)",
        "Модерация (структура модели 1 PROCESS)"),
    "Conditional process (structure of PROCESS Model 7 or 14)": (
        "Nosacīts process (PROCESS 7. vai 14. modeļa struktūra)",
        "Условный процесс (структура модели 7 или 14 PROCESS)"),
    "Reference category of categorical covariates": (
        "Kategoriālo kovariātu atsauces kategorija",
        "Опорная категория категориальных ковариат"),
    "First category (lowest code)": ("Pirmā kategorija (zemākais kods)",
                                     "Первая категория (наименьший код)"),
    "Last category (highest code)": ("Pēdējā kategorija (augstākais kods)",
                                     "Последняя категория (наибольший код)"),
    "Most frequent category": ("Biežākā kategorija", "Самая частая категория"),
    "Mean-centre the quantitative predictors of the product term": (
        "Centrēt reizinājuma locekļa kvantitatīvos prediktorus ap vidējo",
        "Центрировать количественные предикторы произведения по среднему"),
    "I reviewed linearity, independence, outliers, every predictor’s measurement level and the reference categories": (
        "Es pārskatīju linearitāti, neatkarību, izlēcējus, katra prediktora mērījuma līmeni un "
        "atsauces kategorijas",
        "Я проверил(а) линейность, независимость, выбросы, уровень измерения каждого предиктора "
        "и опорные категории"),
    "I named the mediators from theory or the research plan before seeing results, not by their p-values": (
        "Es noteicu mediatorus pēc teorijas vai pētījuma plāna pirms rezultātu apskates, nevis "
        "pēc to p vērtībām",
        "Я задал(а) медиаторы по теории или плану исследования до просмотра результатов, а не "
        "по их p-значениям"),
    "I understand that cross-sectional data cannot establish causal mediation: an indirect path is a pattern of conditional associations": (
        "Es saprotu, ka šķērsgriezuma dati nevar pierādīt cēlonisku mediāciju: netiešais ceļš "
        "ir nosacītu saistību kopums",
        "Я понимаю, что одномоментные данные не устанавливают причинную медиацию: косвенный "
        "путь — это набор условных связей"),
    "I named the moderator W from theory or the research plan before seeing results": (
        "Es noteicu moderatoru W pēc teorijas vai pētījuma plāna pirms rezultātu apskates",
        "Я задал(а) модератор W по теории или плану исследования до просмотра результатов"),
    "I chose Model 7 (W moderates X → M) from theory, before seeing results": (
        "Es izvēlējos 7. modeli (W moderē X → M) pēc teorijas pirms rezultātu apskates",
        "Я выбрал(а) модель 7 (W модерирует X → M) по теории до просмотра результатов"),
    "I chose Model 14 (W moderates M → Y) from theory, before seeing results": (
        "Es izvēlējos 14. modeli (W moderē M → Y) pēc teorijas pirms rezultātu apskates",
        "Я выбрал(а) модель 14 (W модерирует M → Y) по теории до просмотра результатов"),
    "I reviewed linearity, residuals, influential cases, measurement scales and missing data": (
        "Es pārskatīju linearitāti, atlikumus, ietekmīgos gadījumus, mērījumu skalas un "
        "trūkstošos datus",
        "Я проверил(а) линейность, остатки, влиятельные случаи, шкалы измерения и пропуски"),
    "Bootstrap resamples (percentile interval)": (
        "Bootstrap atkārtotās izlases (procentiļu intervāls)",
        "Бутстреп-выборки (процентильный интервал)"),
    "5000 (default)": ("5000 (noklusējums)", "5000 (по умолчанию)"),
    "1000 (quick check only)": ("1000 (tikai ātrai pārbaudei)", "1000 (только для быстрой проверки)"),
    "Mean-centre the variables that form products": (
        "Centrēt ap vidējo mainīgos, kas veido reizinājumus",
        "Центрировать по среднему переменные, образующие произведения"),
    "Yes, mean-centre": ("Jā, centrēt", "Да, центрировать"),
    "Monte Carlo sensitivity simulation at this N": (
        "Monte Karlo jutīguma simulācija pie šī N",
        "Симуляция чувствительности Монте-Карло при этом N"),
    "Off": ("Izslēgts", "Выключено"),
    "500 replications (assumed effect sizes)": (
        "500 atkārtojumi (pieņemti efektu lielumi)",
        "500 повторений (принятые размеры эффекта)"),
    "Which path W moderates (structure of PROCESS Model 7 or 14)": (
        "Kuru ceļu moderē W (PROCESS 7. vai 14. modeļa struktūra)",
        "Какой путь модерирует W (структура модели 7 или 14 PROCESS)"),
    "Model 7 · W moderates X → M (a path)": ("7. modelis · W moderē X → M (a ceļš)",
                                             "Модель 7 · W модерирует X → M (путь a)"),
    "Model 14 · W moderates M → Y (b path)": ("14. modelis · W moderē M → Y (b ceļš)",
                                              "Модель 14 · W модерирует M → Y (путь b)"),
}


def label(language: str, english: str) -> str:
    """Display text for a canonical engine label (falls back to English)."""
    if language == "en":
        return english
    row = LABELS.get(english)
    if row is None:
        from localization import tr

        return tr(language, english)
    return row[0] if language == "lv" else row[1]


PREPARED_SUFFIX = " (prepared)"     # the stored marker of a prepared dataset's name


def source_name(language: str, name: str) -> str:
    """A dataset's name as shown: the English marker " (prepared)", which
    projects keep, in the language of the page or the report."""
    name = name or ""
    if name.endswith(PREPARED_SUFFIX):
        return f"{name.removesuffix(PREPARED_SUFFIX)} {t(language, 'data.prepared_suffix')}"
    return name


_RESPONSES_GONE = re.compile(r"(?P<how>withdrawn|deleted) (?P<count>\d+) of (?P<of>\d+) responses")     # project_rows.marked
_LEVEL_CHANGE = re.compile(
    r"^measurement level of (?P<name>.+) changed \((?P<old>\S+) → (?P<new>[^)]+)\)$")


def stale_reason(language: str, reason: str) -> str:
    """Why a result is outdated: a project keeps the reason in English, like
    the reports of the engine; here it is in ``language``."""
    for start, key in (("data changed", "data"), ("dataset removed", "dataset_removed"),
                       ("recalculated", "differs"), ("removed from", "removed")):
        if reason.startswith(start):
            return t(language, f"project.stale.{key}")
    if (gone := _RESPONSES_GONE.match(reason)) is not None:
        return t(language, f"project.stale.{gone['how']}", count=gone["count"], of=gone["of"])
    match = _LEVEL_CHANGE.match(reason)
    if match is None:
        return reason

    def level(value: str) -> str:
        return t(language, f"level.{value}" if f"level.{value}" in T else "level.unknown")
    return t(language, "project.stale.level", name=match["name"], old=level(match["old"]),
             new=level(match["new"]))


# Plural forms: en (one, other); lv (one, other, zero); ru (one, few, many).
PLURALS: dict[str, dict[str, tuple[str, ...]]] = {
    "rows": {"en": ("row", "rows"), "lv": ("rinda", "rindas", "rindu"),
             "ru": ("строка", "строки", "строк")},
    "variables": {"en": ("variable", "variables"), "lv": ("mainīgais", "mainīgie", "mainīgo"),
                  "ru": ("переменная", "переменные", "переменных")},
    "questions": {"en": ("question", "questions"), "lv": ("jautājums", "jautājumi", "jautājumu"),
                  "ru": ("вопрос", "вопроса", "вопросов")},
    "results": {"en": ("result", "results"), "lv": ("rezultāts", "rezultāti", "rezultātu"),
                "ru": ("результат", "результата", "результатов")},
    "responses": {"en": ("response", "responses"), "lv": ("atbilde", "atbildes", "atbilžu"),
                  "ru": ("ответ", "ответа", "ответов")},
    "datasets": {"en": ("dataset", "datasets"), "lv": ("datu kopa", "datu kopas", "datu kopu"),
                 "ru": ("набор данных", "набора данных", "наборов данных")},
    "questionnaires": {"en": ("questionnaire", "questionnaires"),
                       "lv": ("anketa", "anketas", "anketu"), "ru": ("анкета", "анкеты", "анкет")},
    "items": {"en": ("item", "items"), "lv": ("jautājums", "jautājumi", "jautājumu"),
              "ru": ("пункт", "пункта", "пунктов")},
    "forms": {"en": ("form", "forms"), "lv": ("forma", "formas", "formu"),
              "ru": ("форма", "формы", "форм")},
    # Stage 37.3: the research library.
    "documents": {"en": ("document", "documents"), "lv": ("dokuments", "dokumenti", "dokumentu"),
                  "ru": ("документ", "документа", "документов")},
    "passages": {"en": ("passage", "passages"), "lv": ("fragments", "fragmenti", "fragmentu"),
                 "ru": ("фрагмент", "фрагмента", "фрагментов")},
    "pages": {"en": ("page", "pages"), "lv": ("lappuse", "lappuses", "lappušu"),
              "ru": ("страница", "страницы", "страниц")},
    "statements": {"en": ("statement", "statements"),
                   "lv": ("apgalvojums", "apgalvojumi", "apgalvojumu"),
                   "ru": ("утверждение", "утверждения", "утверждений")},
    # Stage 37 (D11): a report section's parts ("1 part", not "1 parts").
    "parts": {"en": ("part", "parts"), "lv": ("daļa", "daļas", "daļu"),
              "ru": ("часть", "части", "частей")},
    # SAI Phase 1 (audit N10): the plan's saved versions.
    "versions": {"en": ("version", "versions"), "lv": ("versija", "versijas", "versiju"),
                 "ru": ("версия", "версии", "версий")},
}


def plural_index(language: str, count: int) -> int:
    """gettext plural rules for en, lv and ru."""
    n = abs(int(count))
    if language == "ru":
        if n % 10 == 1 and n % 100 != 11:
            return 0
        if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
            return 1
        return 2
    if language == "lv":
        if n % 10 == 1 and n % 100 != 11:
            return 0
        return 1 if n != 0 else 2
    return 0 if n == 1 else 1


def count_text(language: str, count: int, noun: str) -> str:
    """``5 rows`` / ``5 rindas`` / ``5 строк``."""
    language = language if language in LANGS else "en"
    forms = PLURALS[noun][language]
    return f"{count} {forms[plural_index(language, count)]}"


def t(language: str, key: str, **values) -> str:
    """Translated text; unknown keys fall back to the key itself (visible bug)."""
    row = T.get(key)
    if row is None:
        text = key
    else:
        index = LANGS.index(language) if language in LANGS else 0
        text = row[index] or row[0]
    return text.format(**values) if values else text


# Stage 37 (Fable review §4 item 2): the scales register of the Data page.
# LV and RU are drafts for native review.
T.update({
    "scales.title": ("Scales", "Skalas", "Шкалы"),
    "scales.body": (
        "Define every scale of the study here: its items, the reverse-keyed items you checked, "
        "the scoring rule and how many items must be answered. Then score them all and check "
        "the reliability of all in one action each. Every score is a new column; the items "
        "are never changed.",
        "Definējiet šeit katru pētījuma skalu: tās apgalvojumus, pārbaudītos apgrieztos "
        "apgalvojumus, aprēķina noteikumu un to, cik apgalvojumiem jābūt atbildētiem. Pēc tam "
        "aprēķiniet visas skalas un pārbaudiet visu ticamību, katru ar vienu darbību. Katrs "
        "rādītājs ir jauna kolonna; apgalvojumi netiek mainīti.",
        "Определите здесь каждую шкалу исследования: её пункты, проверенные обратные пункты, "
        "правило подсчёта и сколько пунктов должно быть отвечено. Затем подсчитайте все шкалы и "
        "проверьте надёжность всех, каждое одним действием. Каждый балл — новый столбец; пункты "
        "не изменяются."),
    "scales.add": ("Add a scale", "Pievienot skalu", "Добавить шкалу"),
    "scales.score_all": ("Score all ({count})", "Aprēķināt visas ({count})",
                         "Подсчитать все ({count})"),
    "scales.score_none": (
        "No scale is ready to be scored: each needs a new name, 2–30 items, a scoring rule and "
        "the minimum number of answered items.",
        "Neviena skala nav gatava aprēķinam: katrai vajag jaunu nosaukumu, 2–30 apgalvojumus, "
        "aprēķina noteikumu un minimālo atbildēto apgalvojumu skaitu.",
        "Ни одна шкала не готова к подсчёту: каждой нужны новое имя, 2–30 пунктов, правило "
        "подсчёта и минимальное число отвеченных пунктов."),
    "scales.check_all": ("Check reliability of all ({count})",
                         "Pārbaudīt visu ticamību ({count})",
                         "Проверить надёжность всех ({count})"),
    "scales.check_none": (
        "No scale is ready for its reliability: score it first and confirm that its items are "
        "meant to measure one construct.",
        "Neviena skala nav gatava ticamības pārbaudei: vispirms aprēķiniet to un apstipriniet, "
        "ka tās apgalvojumi ir paredzēti viena konstrukta mērīšanai.",
        "Ни одна шкала не готова к проверке надёжности: сначала подсчитайте её и подтвердите, "
        "что её пункты предназначены для измерения одного конструкта."),
    "scales.confirm_levels": ("Confirm as quantitative (scale): {names}",
                              "Apstiprināt kā kvantitatīvus (intervālu): {names}",
                              "Подтвердить как количественные (интервальные): {names}"),
    "scales.confirm_levels_tip": (
        "Your confirmation of the measurement level of these new scores. You can also set each "
        "one in the variable list.",
        "Jūsu apstiprinājums šo jauno rādītāju mērījumu līmenim. Katru var iestatīt arī "
        "mainīgo sarakstā.",
        "Ваше подтверждение уровня измерения этих новых баллов. Каждый можно задать и в "
        "списке переменных."),
    "scales.report_all": ("Add the reliability results to the report",
                          "Pievienot ticamības rezultātus pārskatam",
                          "Добавить результаты надёжности в отчёт"),
    "scales.nothing_ready": (
        "Open a scale with Edit to see what it still needs.",
        "Atveriet skalu ar “Rediģēt”, lai redzētu, kas tai vēl vajadzīgs.",
        "Откройте шкалу кнопкой «Изменить», чтобы увидеть, чего ей ещё не хватает."),
    "scales.save_failed": ("The scales could not be saved in the project: {error}",
                           "Skalas neizdevās saglabāt projektā: {error}",
                           "Не удалось сохранить шкалы в проекте: {error}"),
    "scales.score_failed": ("Nothing was scored: {error}", "Nekas netika aprēķināts: {error}",
                            "Ничего не подсчитано: {error}"),
    "scales.scored": ("Scored ({count}): {names}. Confirm their measurement level.",
                      "Aprēķinātas ({count}): {names}. Apstipriniet to mērījumu līmeni.",
                      "Подсчитано ({count}): {names}. Подтвердите их уровень измерения."),
    "scales.checked": ("Reliability checked ({count}); each result is in Results.",
                       "Ticamība pārbaudīta ({count}); katrs rezultāts ir sadaļā “Rezultāti”.",
                       "Надёжность проверена ({count}); каждый результат — в «Результатах»."),
    "scales.check_failed": ("{name}: the reliability could not be calculated: {error}",
                            "{name}: ticamību neizdevās aprēķināt: {error}",
                            "{name}: надёжность не удалось вычислить: {error}"),
    "scales.state.checked": ("Cronbach’s α = {alpha}; McDonald’s ω = {omega}; n = {n}",
                             "Kronbaha α = {alpha}; Makdonalda ω = {omega}; n = {n}",
                             "α Кронбаха = {alpha}; ω Макдональда = {omega}; n = {n}"),
    "scales.state.scored": ("Scored; its reliability is not checked yet.",
                            "Aprēķināta; ticamība vēl nav pārbaudīta.",
                            "Подсчитана; надёжность ещё не проверена."),
    "scales.state.ready": ("Ready to be scored.", "Gatava aprēķinam.", "Готова к подсчёту."),
    # SAI Phase 1 (audit N2). LV/RU are drafts for native review.
    "scales.state.scored_waiting": ("Scored. Before its reliability is checked: {reason}",
                                    "Aprēķināta. Pirms ticamības pārbaudes: {reason}",
                                    "Подсчитана. Перед проверкой надёжности: {reason}"),
    "scales.stale": ("Your confirmation was given for {what}, so it no longer holds. "
                     "Confirm again if it is still true for this definition.",
                     "Jūsu apstiprinājums tika dots {what}, tāpēc tas vairs nav spēkā. "
                     "Apstipriniet vēlreiz, ja tas joprojām attiecas uz šo definīciju.",
                     "Ваше подтверждение было дано для {what}, поэтому оно больше не "
                     "действует. Подтвердите снова, если оно верно и для этого определения."),
    "scales.stale.items": ("other items", "citiem apgalvojumiem", "других пунктов"),
    "scales.stale.reverse": ("other reverse-keyed items", "citiem apgrieztajiem apgalvojumiem",
                             "других обратных пунктов"),
    "scales.stale.range": ("another response range", "citam atbilžu diapazonam",
                           "другого диапазона ответов"),
    "scales.unnamed": ("(no name yet)", "(vēl bez nosaukuma)", "(ещё без имени)"),
    "scales.facts": ("{items} items · {reverse} reversed · {rule} · at least {minimum} answered",
                     "{items} apgalvojumi · {reverse} apgriezti · {rule} · vismaz {minimum} "
                     "atbildēti",
                     "пунктов: {items} · обратных: {reverse} · {rule} · отвечено не менее "
                     "{minimum}"),
    "scales.method.mean": ("Mean of the answered items", "Atbildēto apgalvojumu vidējais",
                           "Среднее отвеченных пунктов"),
    "scales.method.sum": ("Sum (every item answered)", "Summa (atbildēti visi apgalvojumi)",
                          "Сумма (отвечены все пункты)"),
    "scales.method.none": ("rule not chosen", "noteikums nav izvēlēts", "правило не выбрано"),
    "scales.edit": ("Edit", "Rediģēt", "Изменить"),
    "scales.close": ("Close", "Aizvērt", "Закрыть"),
    "scales.remove": ("Remove", "Noņemt", "Удалить"),
    "scales.open_result": ("Open the result", "Atvērt rezultātu", "Открыть результат"),
    "scales.name": ("Name of the new score", "Jaunā rādītāja nosaukums",
                    "Имя нового балла"),
    "scales.name_hint": ("e.g. LON_SUM", "piem., LON_SUM", "напр. LON_SUM"),
    "scales.items": ("Items of this scale", "Šīs skalas apgalvojumi", "Пункты этой шкалы"),
    "scales.reverse": ("Reverse-keyed items", "Apgrieztie apgalvojumi", "Обратные пункты"),
    "scales.reverse_body": (
        "Tick an item only after you checked the scoring key: each tick is your confirmation "
        "for that item. The program never marks an item as reversed.",
        "Atzīmējiet apgalvojumu tikai pēc tam, kad pārbaudījāt aprēķina atslēgu: katra atzīme "
        "ir jūsu apstiprinājums šim apgalvojumam. Programma nekad neatzīmē apgalvojumu kā "
        "apgrieztu.",
        "Отмечайте пункт только после проверки ключа: каждая отметка — ваше подтверждение для "
        "этого пункта. Программа никогда не отмечает пункт как обратный сама."),
    "scales.reverse_item": ("{name} is reverse-keyed", "{name} ir apgriezts",
                            "{name} — обратный"),
    "scales.low": ("Lowest answer code", "Zemākais atbildes kods", "Наименьший код ответа"),
    "scales.high": ("Highest answer code", "Augstākais atbildes kods",
                    "Наибольший код ответа"),
    "scales.range_body": (
        "A reversed item is written as a new column: lowest + highest − answer.",
        "Apgriezts apgalvojums tiek ierakstīts jaunā kolonnā: zemākais + augstākais − atbilde.",
        "Обратный пункт записывается в новый столбец: наименьший + наибольший − ответ."),
    "scales.rule": ("Scoring rule", "Aprēķina noteikums", "Правило подсчёта"),
    "scales.min": ("Minimum answered items", "Minimālais atbildēto apgalvojumu skaits",
                   "Минимум отвеченных пунктов"),
    "scales.min_hint": ("1 to {count}", "no 1 līdz {count}", "от 1 до {count}"),
    "scales.rule_body": (
        "There is no default. A case with fewer answered items gets no score. A sum needs every "
        "item answered.",
        "Noklusējuma nav. Gadījums ar mazāk atbildētiem apgalvojumiem rādītāju nesaņem. Summai "
        "jābūt atbildētiem visiem apgalvojumiem.",
        "Значения по умолчанию нет. Случай с меньшим числом отвеченных пунктов не получает "
        "балла. Для суммы должны быть отвечены все пункты."),
    "scales.confirm": ("Before the reliability", "Pirms ticamības", "Перед надёжностью"),
    "scales.one_construct": (
        "I checked that the items of this scale are meant to measure one construct",
        "Es pārbaudīju, ka šīs skalas apgalvojumi ir paredzēti viena konstrukta mērīšanai",
        "Я проверил(а), что пункты этой шкалы предназначены для измерения одного конструкта"),
    "scales.not_totals": (
        "I checked that these columns hold answers to single items, not total or mean scores: "
        "{names}",
        "Es pārbaudīju, ka šajās kolonnās ir atbildes uz atsevišķiem apgalvojumiem, nevis "
        "kopsummas vai vidējie: {names}",
        "Я проверил(а), что в этих столбцах ответы на отдельные пункты, а не суммы или "
        "средние: {names}"),
    "scales.need.name": (
        "Give the score a name: a letter first, then letters, digits or _.",
        "Dodiet rādītājam nosaukumu: vispirms burts, tad burti, cipari vai _.",
        "Дайте баллу имя: сначала буква, затем буквы, цифры или _."),
    "scales.need.new_name": ("{name} is already a column: choose a new name.",
                             "{name} jau ir kolonna: izvēlieties jaunu nosaukumu.",
                             "{name} уже является столбцом: выберите новое имя."),
    "scales.need.items": ("Choose 2–30 items ({count} chosen).",
                          "Izvēlieties 2–30 apgalvojumus (izvēlēti: {count}).",
                          "Выберите 2–30 пунктов (выбрано: {count})."),
    "scales.need.columns": ("Not in the data on screen: {names}.",
                            "Nav datos uz ekrāna: {names}.", "Нет в данных на экране: {names}."),
    "scales.need.range": ("Type the lowest and the highest answer code for the reversed items.",
                          "Ierakstiet zemāko un augstāko atbildes kodu apgrieztajiem "
                          "apgalvojumiem.",
                          "Введите наименьший и наибольший код ответа для обратных пунктов."),
    "scales.need.method": ("Choose the scoring rule: mean or sum.",
                           "Izvēlieties aprēķina noteikumu: vidējais vai summa.",
                           "Выберите правило подсчёта: среднее или сумма."),
    "scales.need.min": ("Type the minimum number of answered items.",
                        "Ierakstiet minimālo atbildēto apgalvojumu skaitu.",
                        "Введите минимальное число отвеченных пунктов."),
    "scales.need.min_range": ("The minimum must be between 1 and {count}.",
                              "Minimumam jābūt no 1 līdz {count}.",
                              "Минимум должен быть от 1 до {count}."),
    "scales.need.sum_all": ("A sum needs all {count} items answered: type {count}.",
                            "Summai jābūt atbildētiem visiem {count} apgalvojumiem: ierakstiet "
                            "{count}.",
                            "Для суммы должны быть отвечены все {count} пунктов: введите "
                            "{count}."),
    "scales.need.items_reliability": (
        "The reliability needs 3–40 items ({count} chosen).",
        "Ticamībai vajag 3–40 apgalvojumus (izvēlēti: {count}).",
        "Для надёжности нужно 3–40 пунктов (выбрано: {count})."),
    "scales.need.score_first": ("Score the scale first (missing: {names}).",
                                "Vispirms aprēķiniet skalu (trūkst: {names}).",
                                "Сначала подсчитайте шкалу (нет: {names})."),
    "scales.need.one_construct": (
        "Confirm that the items are meant to measure one construct.",
        "Apstipriniet, ka apgalvojumi ir paredzēti viena konstrukta mērīšanai.",
        "Подтвердите, что пункты предназначены для измерения одного конструкта."),
    "scales.need.not_totals": (
        "Some columns look like totals: confirm that they are single items.",
        "Dažas kolonnas izskatās pēc kopsummām: apstipriniet, ka tie ir atsevišķi apgalvojumi.",
        "Некоторые столбцы похожи на суммы: подтвердите, что это отдельные пункты."),
    "scales.need.level": ("{name}: confirm it as ordinal or quantitative.",
                          "{name}: apstipriniet to kā kārtas vai kvantitatīvu.",
                          "{name}: подтвердите его как порядковый или количественный."),
})


# Stage 37 (Fable review §4 item 5): the variables of a table (LV/RU drafts).
T.update({
    "role.variables": ("Variables", "Mainīgie", "Переменные"),
})


# SAI: the SAI texts above (_SAI_TEXTS, drafts listed in DRAFT_TEXTS.md)
# replace older ones, including those of tables later in this module
# (plan.q.from_project, Stage 37.0b).
T.update(_SAI_TEXTS)


# Own requirement profiles (docs D54): a table of their own.
T.update(_REQUIREMENTS)


# The essential methods (docs D55): tables of their own.
T.update(_ESSENTIAL)
T.update(_PLANNING)
T.update(_MODELS)


# A questionnaire as a file for participants (docs D56B): a table of its own.
T.update(_COLLECTION)
# Its look, and what participants are told (docs D57, D56C).
T.update(_APPEARANCE)
T.update(_CARE)
LABELS.update(_ESSENTIAL_LABELS)
LABELS.update(_MODEL_LABELS)


def _name_the_product(table: dict) -> None:
    """D25, D44: "{product}" and "{product_long}" in the texts become the
    product's name and what it is, in the language of the text, once, here:
    the name is written in one place, app_identity."""
    for key, row in table.items():
        if any("{product" in text for text in row):
            table[key] = tuple(
                text.replace("{product}", _identity.PRODUCT)
                .replace("{product_long}", _identity.PRODUCT_LONG_IN[code])
                for code, text in zip(("en", "lv", "ru"), row))


_name_the_product(T)
