"""Words of the interface for the look of a questionnaire (docs D57) and for
what participants are told (docs D56C), in English, Latvian and Russian. Drafts
that wait for a native reader (docs/product/sai/DRAFT_TEXTS.md)."""

from __future__ import annotations

TEXTS: dict[str, tuple[str, str, str]] = {
    "q.mode.appearance": ("Appearance", "Izskats", "Вид"),
    # -------------------------------------------------------------- the view
    "qlook.title": ("Appearance", "Izskats", "Внешний вид"),
    "qlook.open": ("Appearance…", "Izskats…", "Внешний вид…"),
    "qlook.back": ("Back", "Atpakaļ", "Назад"),
    "qlook.body": (
        "How the questionnaire looks to participants. The questions, their order, the codes, the scoring and the "
        "rules stay as they are.",
        "Kā anketa izskatās dalībniekiem. Jautājumi, to secība, kodi, skalu aprēķins un nosacījumi nemainās.",
        "Как анкету видят участники. Вопросы, их порядок, коды, подсчёт шкал и условия не меняются."),
    "qlook.of_version": (
        "This is the look of the next file for participants. Files that were given out keep theirs.",
        "Šis ir nākamā dalībnieku faila izskats. Jau izdotie faili savu izskatu saglabā.",
        "Это вид следующего файла для участников. Уже выданные файлы остаются какими были."),
    "qlook.saved": ("Saved", "Saglabāts", "Сохранено"),
    # ------------------------------------------------------------ the ways
    "qlook.way": ("How the questions are shown", "Kā tiek rādīti jautājumi", "Как показываются вопросы"),
    "qlook.way.section": ("By section", "Pa sadaļām", "По разделам"),
    "qlook.way.compact": ("Compact scale", "Kompaktā skala", "Компактная шкала"),
    "qlook.way.single": ("One question", "Pa vienam jautājumam", "По одному вопросу"),
    "qlook.way.classic": ("As written", "Kā uzrakstīts", "Как написано"),
    "qlook.way.section.body": (
        "One section on a screen, answers as a list. Suits most questionnaires.",
        "Vienā ekrānā viena sadaļa, atbildes sarakstā. Der lielākajai daļai anketu.",
        "На экране один раздел, ответы списком. Подходит большинству анкет."),
    "qlook.way.compact.body": (
        "Statements with the same answers stand under each other, their answers side by side. For long scales. Where a "
        "finger would not hit an answer, the list comes back by itself.",
        "Apgalvojumi ar vienādām atbildēm ir cits zem cita, bet atbildes blakus. Garām skalām. Ja atbildei ar pirkstu "
        "nevarētu trāpīt, saraksts atgriežas pats.",
        "Утверждения с одинаковыми ответами стоят друг под другом, ответы рядом. Для длинных шкал. Там, где пальцем в "
        "ответ не попасть, сам возвращается список."),
    "qlook.way.single.body": (
        "One question on a screen, nothing to scroll. For short questionnaires; for a long scale it means many screens.",
        "Vienā ekrānā viens jautājums, nav jāritina. Īsām anketām; garai skalai tas nozīmē daudz ekrānu.",
        "На экране один вопрос, прокручивать не нужно. Для коротких анкет; для длинной шкалы это много экранов."),
    "qlook.way.classic.body": (
        "The pages as they were written, all sections of a page under each other.",
        "Lapas, kā tās uzrakstītas: visas lapas sadaļas cita zem citas.",
        "Страницы, как они написаны: все разделы страницы друг под другом."),
    "qlook.way.evidence": (
        "Nobody has shown that a scale measures the same in two ways of showing. The program notes the way with every "
        "response. For one study, choose one way.",
        "Neviens nav pierādījis, ka skala divos rādīšanas veidos mēra vienu un to pašu. Programma veidu atzīmē pie katras "
        "atbildes. Vienam pētījumam izvēlieties vienu veidu.",
        "Никто не показал, что в двух видах показа шкала измеряет одно и то же. Программа отмечает вид у каждого ответа. "
        "Для одного исследования выберите один вид."),
    "qlook.sections": ("Sections in their own way", "Sadaļas ar savu veidu", "Разделы со своим видом"),
    "qlook.sections.as_all": ("Like the rest", "Kā pārējās", "Как остальные"),
    "qlook.sections.unnamed": ("Questions from “{question}”", "Jautājumi, sākot ar „{question}”", "Вопросы, начиная с «{question}»"),
    "qlook.propose": (
        "{section}: {count} statements in a row have the same answers. The compact scale saves most of the scrolling on a phone.",
        "{section}: {count} apgalvojumiem pēc kārtas ir vienādas atbildes. Kompaktā skala tālrunī ietaupa lielāko daļu ritināšanas.",
        "{section}: у {count} утверждений подряд одинаковые ответы. Компактная шкала избавляет на телефоне от большей части прокрутки."),
    "qlook.propose.use": ("Show it compact", "Rādīt kompakti", "Показать компактно"),
    "qlook.advance": (
        "After an answer the next question comes by itself", "Pēc atbildes nākamais jautājums parādās pats",
        "После ответа следующий вопрос появляется сам"),
    "qlook.advance.body": (
        "Only where one question stands on a screen, after a tap on one answer. Never while somebody types or chooses several. "
        "Participants are told, and can switch it off.",
        "Tikai tad, ja ekrānā ir viens jautājums, pēc pieskāriena vienai atbildei. Nekad, kamēr kāds raksta vai izvēlas "
        "vairākas. Dalībniekiem par to tiek pateikts, un viņi to var izslēgt.",
        "Только когда на экране один вопрос, после касания одного ответа. Никогда, пока человек пишет или выбирает несколько. "
        "Участникам об этом говорится, и они могут это выключить."),
    "qlook.progress.show": ("Show participants where they are", "Rādīt dalībniekiem, kur viņi ir", "Показывать участникам, где они находятся"),
    "qlook.count": (
        "Screens for somebody who is asked everything: {count}.", "Ekrāni cilvēkam, kuram uzdod visus jautājumus: {count}.",
        "Экранов у человека, которому задают все вопросы: {count}."),
    # ----------------------------------------------------------- the theme
    "qlook.theme": ("Theme", "Motīvs", "Тема"),
    "qlook.theme.own": ("Your themes", "Jūsu motīvi", "Ваши темы"),
    "qlook.theme.changed": ("{name}, changed", "{name}, mainīts", "{name}, изменена"),
    "qlook.scheme.light": ("Light", "Gaišs", "Светлая"),
    "qlook.scheme.dark": ("Dark", "Tumšs", "Тёмная"),
    "qlook.scheme.device": ("As the device says", "Kā iestatīts ierīcē", "Как настроено на устройстве"),
    "qlook.theme.keep": ("Keep as my theme…", "Saglabāt kā savu motīvu…", "Сохранить как свою тему…"),
    "qlook.theme.name": ("Name of the theme", "Motīva nosaukums", "Название темы"),
    "qlook.theme.kept": ("Kept: {name}. You can use it for other questionnaires.", "Saglabāts: {name}. To var izmantot citām anketām.",
                         "Сохранено: {name}. Тему можно использовать для других анкет."),
    "qlook.theme.drop": ("Take it off the list", "Izņemt no saraksta", "Убрать из списка"),
    "qlook.theme.write": ("Save as a file…", "Saglabāt failā…", "Сохранить в файл…"),
    "qlook.theme.written": ("Theme saved: {path}", "Motīvs saglabāts: {path}", "Тема сохранена: {path}"),
    "qlook.theme.read": ("Open a theme file…", "Atvērt motīva failu…", "Открыть файл темы…"),
    "qlook.theme.opened": ("Theme opened: {name}", "Motīvs atvērts: {name}", "Тема открыта: {name}"),
    "qlook.theme.what": (
        "A theme holds colours, letters, spaces and pictures: no questions, no answers, and nothing that runs.",
        "Motīvā ir krāsas, burti, atstarpes un attēli: ne jautājumu, ne atbilžu un nekā, kas darbojas pats.",
        "В теме цвета, буквы, отступы и картинки: ни вопросов, ни ответов и ничего, что запускается."),
    # ---------------------------------------------------------- the colours
    "qlook.colours": ("Colours", "Krāsas", "Цвета"),
    "qlook.colours.light": ("Colours of the light look", "Gaišā izskata krāsas", "Цвета светлого вида"),
    "qlook.colours.dark": ("Colours of the dark look", "Tumšā izskata krāsas", "Цвета тёмного вида"),
    "qlook.colours.body": (
        "Three colours decide; the others follow from them. A colour is written with # and six digits.",
        "Izšķir trīs krāsas, pārējās izriet no tām. Krāsu raksta ar # un sešiem cipariem vai burtiem.",
        "Решают три цвета, остальные следуют из них. Цвет записывается знаком # и шестью цифрами или буквами."),
    "qlook.colours.more": ("Every colour on its own", "Katra krāsa atsevišķi", "Каждый цвет отдельно"),
    "qlook.colour.accent": ("Headings and buttons", "Virsraksti un pogas", "Заголовки и кнопки"),
    "qlook.colour.page": ("Background", "Fons", "Фон"),
    "qlook.colour.ink": ("Questions", "Jautājumi", "Вопросы"),
    "qlook.colour.card": ("Behind fields", "Zem laukiem", "Под полями"),
    "qlook.colour.text": ("Other text", "Pārējais teksts", "Остальной текст"),
    "qlook.colour.muted": ("Hints", "Norādes", "Подсказки"),
    "qlook.colour.line": ("Lines", "Līnijas", "Линии"),
    "qlook.colour.edge": ("Edges of fields", "Lauku malas", "Края полей"),
    "qlook.colour.on": ("Words on buttons", "Teksts uz pogām", "Текст на кнопках"),
    "qlook.colour.chosen": ("Behind a chosen answer", "Zem izvēlētās atbildes", "Под выбранным ответом"),
    "qlook.colour.focus": ("Frame of what has the keyboard", "Tastatūras fokusa rāmis", "Рамка того, что под клавиатурой"),
    "qlook.colour.wrong": ("For example #163a5f", "Piemēram, #163a5f", "Например, #163a5f"),
    "qlook.contrast.good": (
        "Everything that has to be read has the contrast that WCAG 2.2 asks for (level AA).",
        "Visam, kas jāizlasa, ir kontrasts, ko prasa WCAG 2.2 (AA līmenis).",
        "У всего, что нужно прочитать, контраст, которого требует WCAG 2.2 (уровень AA)."),
    "qlook.contrast.title": ("Hard to read", "Grūti izlasāms", "Трудно прочитать"),
    "qlook.contrast.low": (
        "{front} on “{behind}”: {ratio}\u00a0:\u00a01, and {least}\u00a0:\u00a01 is needed.",
        "{front} uz „{behind}”: {ratio}\u00a0:\u00a01, bet vajag {least}\u00a0:\u00a01.",
        "{front} на «{behind}»: {ratio}\u00a0:\u00a01, а нужно {least}\u00a0:\u00a01."),
    "qlook.contrast.mend": ("Take the nearest colours that can be read", "Izmantot tuvākās izlasāmās krāsas", "Взять ближайшие читаемые цвета"),
    "qlook.contrast.stops": (
        "Below 3\u00a0:\u00a01 nobody can read it: with these colours no file for participants is made.",
        "Zem 3\u00a0:\u00a01 to neviens nevar izlasīt: ar šīm krāsām dalībnieku fails netiek veidots.",
        "Ниже 3\u00a0:\u00a01 прочитать не может никто: с такими цветами файл для участников не создаётся."),
    # ------------------------------------------------------ letters and shape
    "qlook.shape": ("Letters and shape", "Burti un forma", "Буквы и форма"),
    "qlook.letters.text": ("Letters", "Burti", "Буквы"),
    "qlook.letters.headings": ("Letters of headings", "Virsrakstu burti", "Буквы заголовков"),
    "qlook.family.system": ("Of the device", "Ierīces burti", "Как на устройстве"),
    "qlook.family.sans": ("Arial", "Arial", "Arial"),
    "qlook.family.serif": ("Georgia", "Georgia", "Georgia"),
    "qlook.family.book": ("Cambria", "Cambria", "Cambria"),
    "qlook.letters.size": ("Size", "Lielums", "Размер"),
    "qlook.letters.lines": ("Space between lines", "Atstarpe starp rindām", "Расстояние между строками"),
    "qlook.letters.spacing": ("Space between letters", "Atstarpe starp burtiem", "Расстояние между буквами"),
    "qlook.shape.corners": ("Corners", "Stūri", "Углы"),
    "qlook.shape.width": ("Width of the text", "Teksta platums", "Ширина текста"),
    "qlook.shape.density": ("Space around questions", "Atstarpes ap jautājumiem", "Отступы вокруг вопросов"),
    "qlook.density.close": ("Close", "Ciešas", "Плотно"),
    "qlook.density.normal": ("Normal", "Parastas", "Обычно"),
    "qlook.density.airy": ("Airy", "Plašas", "Просторно"),
    "qlook.shape.buttons": ("Buttons", "Pogas", "Кнопки"),
    "qlook.buttons.filled": ("Filled", "Aizpildītas", "Залитые"),
    "qlook.buttons.outlined": ("Outlined", "Ar kontūru", "Контурные"),
    "qlook.shape.answers": ("Answers", "Atbildes", "Ответы"),
    "qlook.answers.plain": ("On an axis", "Uz ass", "На оси"),
    "qlook.answers.framed": ("In frames", "Rāmīšos", "В рамках"),
    "qlook.progress": ("Progress", "Norise", "Ход"),
    "qlook.progress.steps": ("Steps", "Soļi", "Шаги"),
    "qlook.progress.bar": ("Bar", "Josla", "Полоса"),
    "qlook.progress.words": ("Numbers only", "Tikai skaitļi", "Только числа"),
    "qlook.pixels": ("{value} px", "{value} px", "{value} px"),
    # ------------------------------------------------------ welcome and end
    "qlook.welcome": ("Welcome and end", "Sākums un beigas", "Приветствие и конец"),
    "qlook.welcome.body": (
        "Your own words, in the language of the questionnaire. What a participant has to be told is written with the file and "
        "always shown: no look hides it.",
        "Jūsu vārdi anketas valodā. Tas, kas dalībniekam jāzina, tiek uzrakstīts pie faila un vienmēr rādīts: neviens izskats "
        "to neslēpj.",
        "Ваши слова на языке анкеты. То, что участник должен знать, пишется при файле и показывается всегда: никакой вид "
        "этого не скрывает."),
    "qlook.welcome.heading": ("Heading of the welcome", "Sākuma virsraksts", "Заголовок приветствия"),
    "qlook.welcome.text": ("Words of welcome", "Ievada vārdi", "Слова приветствия"),
    "qlook.welcome.begin": ("Button that begins", "Sākuma poga", "Кнопка начала"),
    "qlook.end.heading": ("Heading of the end", "Beigu virsraksts", "Заголовок конца"),
    "qlook.end.text": ("Words of thanks", "Pateicības vārdi", "Слова благодарности"),
    "qlook.end.body": (
        "They stand below the steps for giving the file back.", "Tie ir zem norādēm, kā atdot failu.",
        "Они стоят под шагами, как передать файл."),
    "qlook.logo": ("Logo", "Logotips", "Логотип"),
    "qlook.logo.choose": ("Choose a picture…", "Izvēlēties attēlu…", "Выбрать картинку…"),
    "qlook.logo.says": ("What it shows, for people who do not see it", "Kas tajā redzams, cilvēkiem, kuri to neredz",
                        "Что на нём, для людей, которые его не видят"),
    "qlook.logo.allowed": ("Who allowed you to use it", "Kas atļāva to izmantot", "Кто разрешил его использовать"),
    "qlook.logo.rights": (
        "A name or a sign of an institution needs its permission.", "Iestādes nosaukumam vai zīmei vajag tās atļauju.",
        "Для названия или знака учреждения нужно его разрешение."),
    "qlook.background": ("Background picture", "Fona attēls", "Фоновая картинка"),
    "qlook.background.body": (
        "It is seen around the text, never behind it. Pictures are written anew: a place or a name that a camera noted does "
        "not travel along.",
        "To redz ap tekstu, nekad zem tā. Attēli tiek ierakstīti no jauna: vieta vai vārds, ko atzīmējusi kamera, līdzi netiek.",
        "Она видна вокруг текста, но никогда не под ним. Картинки записываются заново: место или имя, отмеченные камерой, не "
        "передаются."),
    "qlook.picture.remove": ("Remove", "Noņemt", "Убрать"),
    "qlook.picture.there": ("A picture is chosen ({size} KB).", "Attēls ir izvēlēts ({size} KB).", "Картинка выбрана ({size} КБ)."),
    # ------------------------------------------------- a standardised instrument
    "qlook.limits": ("Rules of a standardised instrument", "Standartizēta instrumenta noteikumi", "Правила стандартизированной методики"),
    "qlook.limits.body": (
        "Some instruments say in their manual or licence how they may be shown. What you state here is noted with every form "
        "and named in the report.",
        "Daži instrumenti rokasgrāmatā vai licencē nosaka, kā tos drīkst rādīt. Šeit norādītais tiek atzīmēts pie katras formas "
        "un minēts pārskatā.",
        "У некоторых методик в руководстве или лицензии сказано, как их можно показывать. То, что вы укажете здесь, отмечается "
        "у каждой формы и называется в отчёте."),
    "qlook.limits.has": ("This questionnaire has such rules", "Šai anketai ir šādi noteikumi", "У этой анкеты есть такие правила"),
    "qlook.limits.ways": ("It may be shown", "To drīkst rādīt", "Её можно показывать"),
    "qlook.limits.no_advance": ("The next question must not come by itself", "Nākamais jautājums nedrīkst parādīties pats",
                                "Следующий вопрос не должен появляться сам"),
    "qlook.limits.no_pictures": ("No pictures", "Bez attēliem", "Без картинок"),
    "qlook.limits.source": ("Where that is written", "Kur tas rakstīts", "Где это написано"),
    "qlook.limits.beyond": (
        "This look goes beyond the rules of the instrument: {what}.", "Šis izskats pārsniedz instrumenta noteikumus: {what}.",
        "Этот вид выходит за правила методики: {what}."),
    "qlook.limits.beyond.ways": ("the way of showing", "rādīšanas veids", "вид показа"),
    "qlook.limits.beyond.no_advance": ("going on by itself", "pāreja pati no sevis", "переход сам по себе"),
    "qlook.limits.beyond.no_pictures": ("pictures", "attēli", "картинки"),
    "qlook.limits.open": (
        "I go beyond them on purpose. The form and the report say so.",
        "Es apzināti tos pārsniedzu. Forma un pārskats to pasaka.",
        "Я намеренно выхожу за них. Форма и отчёт это скажут."),
    "qlook.limits.stops": (
        "Until you confirm it, no file for participants is made.", "Kamēr to neapstiprināsiet, dalībnieku fails netiks veidots.",
        "Пока вы это не подтвердите, файл для участников не создаётся."),
    # ------------------------------------------------------------ the preview
    "qlook.preview": ("What participants see", "Ko redz dalībnieki", "Что видят участники"),
    "qlook.preview.open": ("Open the live preview", "Atvērt tiešo priekšskatījumu", "Открыть живой предпросмотр"),
    "qlook.preview.body": (
        "The page that participants get opens in your browser, as on a phone, a tablet and a computer. It follows every change "
        "that you make here. Nothing leaves this computer, and nothing is saved.",
        "Pārlūkprogrammā atveras lapa, ko saņem dalībnieki: kā tālrunī, planšetdatorā un datorā. Tā seko katrai jūsu izmaiņai. "
        "Nekas nepamet šo datoru, un nekas netiek saglabāts.",
        "В браузере откроется страница, которую получают участники: как на телефоне, планшете и компьютере. Она повторяет каждое ваше "
        "изменение. Ничего не покидает этот компьютер, и ничего не сохраняется."),
    "qlook.preview.opened": ("The preview is open in your browser and follows your changes.", "Priekšskatījums ir atvērts pārlūkprogrammā un seko izmaiņām.",
                             "Предпросмотр открыт в браузере и повторяет изменения."),
    "qlook.preview.failed": ("The preview could not be opened: {error}", "Priekšskatījumu neizdevās atvērt: {error}",
                             "Не удалось открыть предпросмотр: {error}"),
    "qlook.preview.incomplete": (
        "The questionnaire is not complete yet. The preview shows it as soon as nothing has to be corrected.",
        "Anketa vēl nav pabeigta. Priekšskatījums to rādīs, tiklīdz nekas nebūs jālabo.",
        "Анкета ещё не закончена. Предпросмотр покажет её, как только исправлять будет нечего."),
    # The window in the browser.
    "qlook.window.title": ("Preview: {title}", "Priekšskatījums: {title}", "Предпросмотр: {title}"),
    "qlook.window.phone": ("Phone", "Tālrunis", "Телефон"),
    "qlook.window.small": ("Small phone", "Mazs tālrunis", "Маленький телефон"),
    "qlook.window.tablet": ("Tablet", "Planšete", "Планшет"),
    "qlook.window.computer": ("Computer", "Dators", "Компьютер"),
    "qlook.window.turn": ("Turn on its side", "Pagriezt sāniski", "Повернуть набок"),
    "qlook.window.restart": ("From the beginning", "No sākuma", "С начала"),
    "qlook.window.waits": ("The program is not answering. The preview shows the last state.", "Programma neatbild. Priekšskatījumā redzams pēdējais stāvoklis.",
                           "Программа не отвечает. Показано последнее состояние."),
    "qlook.window.imitates": (
        "These are sizes of screens in your browser, not the devices themselves.", "Tie ir ekrānu izmēri jūsu pārlūkprogrammā, nevis pašas ierīces.",
        "Это размеры экранов в вашем браузере, а не сами устройства."),
    # -------------------------------------------------------------- what is wrong
    "qlook.error.format": ("This is no way of showing that the program knows.", "Šādu rādīšanas veidu programma nepazīst.", "Такого вида показа программа не знает."),
    "qlook.error.theme": ("This is not a theme file.", "Šis nav motīva fails.", "Это не файл темы."),
    "qlook.error.newer": ("A newer version of the program made it.", "To veidojusi jaunāka programmas versija.", "Его создала более новая версия программы."),
    "qlook.error.unknown": ("It holds something that this program does not know: {name}", "Tajā ir kas tāds, ko šī programma nepazīst: {name}",
                            "В нём есть то, чего эта программа не знает: {name}"),
    "qlook.error.theme_name": ("A theme needs a name of up to {most} characters.", "Motīvam vajag nosaukumu līdz {most} rakstzīmēm.",
                               "Теме нужно название до {most} знаков."),
    "qlook.error.colours": ("Colours are missing in it ({name}).", "Tajā trūkst krāsu ({name}).", "В нём не хватает цветов ({name})."),
    "qlook.error.colour": ("One colour is not written with # and six digits: {name}", "Kāda krāsa nav uzrakstīta ar # un sešām zīmēm: {name}",
                           "Один цвет записан не знаком # и шестью цифрами: {name}"),
    "qlook.error.number": ("{name} has to lie between {least} and {most}.", "{name} jābūt no {least} līdz {most}.", "{name} должно быть от {least} до {most}."),
    "qlook.error.choice": ("It names a choice that does not exist: {name}", "Tajā minēta izvēle, kādas nav: {name}", "В нём названо то, чего нет: {name}"),
    "qlook.error.picture": ("This is not a picture that the program can use. PNG, JPEG and WebP fit.",
                            "Šādu attēlu programma nevar izmantot. Der PNG, JPEG un WebP.",
                            "Такую картинку программа использовать не может. Подходят PNG, JPEG и WebP."),
    "qlook.error.picture_large": ("This picture does not get small enough for the page ({most} KB).", "Šo attēlu nevar pietiekami samazināt lapai ({most} KB).",
                                  "Эту картинку не удаётся достаточно уменьшить для страницы ({most} КБ)."),
    "qlook.error.logo_says": ("Say what the logo shows.", "Uzrakstiet, kas redzams logotipā.", "Напишите, что на логотипе."),
    "qlook.error.words_long": ("This text is too long: at most {most} characters.", "Šis teksts ir pārāk garš: ne vairāk kā {most} rakstzīmju.",
                               "Этот текст слишком длинный: не больше {most} знаков."),

    # ============================================= what participants are told
    "qinfo.title": ("Information for participants", "Informācija dalībniekiem", "Информация для участников"),
    "qinfo.locked": ("First the key.", "Vispirms atslēga.", "Сначала ключ."),
    "qinfo.body": (
        "Participants read it before the first question. The program brings the headings, and you write the text, in the language "
        "of the questionnaire. What a study has to say is a question for your institution, not for a program.",
        "Dalībnieki to izlasa pirms pirmā jautājuma. Programma dod virsrakstus, bet tekstu anketas valodā rakstāt jūs. Kas pētījumam "
        "jāpasaka, ir jautājums jūsu iestādei, nevis programmai.",
        "Участники читают её до первого вопроса. Программа даёт заголовки, а текст на языке анкеты пишете вы. Что исследование "
        "обязано сообщить, решает ваше учреждение, а не программа."),
    "qinfo.done": ("Complete. Text no. {number} was given out.", "Pilnīga. Izdots {number}. teksts.", "Заполнена. Выдан текст № {number}."),
    "qinfo.done_new": ("Complete.", "Pilnīga.", "Заполнена."),
    "qinfo.changed": (
        "You changed it after text no. {number} was given out. The next file gets a new number; files that are out keep the old text.",
        "Tā mainīta pēc {number}. teksta izdošanas. Nākamais fails saņems jaunu numuru; izdotajos failos paliek vecais teksts.",
        "Она изменена после выдачи текста № {number}. Следующий файл получит новый номер; в выданных файлах остаётся прежний текст."),
    "qinfo.edit": ("Change the text", "Mainīt tekstu", "Изменить текст"),
    "qinfo.close": ("Done", "Gatavs", "Готово"),
    "qinfo.missing": ("Still missing: {what}.", "Vēl trūkst: {what}.", "Ещё не хватает: {what}."),
    "qinfo.more": ("When answers can be traced to a person", "Ja atbildes var saistīt ar cilvēku", "Если ответы можно связать с человеком"),
    "qinfo.more.body": (
        "When an answer can be traced to a person, the GDPR (Art. 13) asks for these too. The program cannot know whether yours can.",
        "Ja atbildi var saistīt ar cilvēku, VDAR (13. pants) prasa arī to. Programma nevar zināt, vai jūsējās var.",
        "Если ответ можно связать с человеком, GDPR (ст. 13) требует и этого. Программа не может знать, можно ли связать ваши."),
    "qinfo.more.empty": ("Left empty: {what}.", "Atstāts tukšs: {what}.", "Оставлено пустым: {what}."),
    "qinfo.field.responsible": ("Who is responsible", "Kas ir atbildīgs", "Кто отвечает"),
    "qinfo.field.contact": ("How to reach them", "Kā sazināties", "Как связаться"),
    "qinfo.field.office": ("Whom else one can ask", "Kam vēl var jautāt", "К кому ещё можно обратиться"),
    "qinfo.field.purpose": ("What the study is for", "Kāpēc notiek pētījums", "Зачем проводится исследование"),
    "qinfo.field.asked": ("What is asked, and how long it takes", "Ko jautā un cik ilgi tas aizņem", "О чём спрашивают и сколько это занимает"),
    "qinfo.field.basis": ("Legal basis", "Juridiskais pamats", "Правовое основание"),
    "qinfo.field.recipients": ("Who receives the answers", "Kas saņem atbildes", "Кто получает ответы"),
    "qinfo.field.kept": ("How long the answers are kept", "Cik ilgi atbildes glabā", "Как долго хранятся ответы"),
    "qinfo.field.rights": ("Rights of participants", "Dalībnieku tiesības", "Права участников"),
    "qinfo.field.withdraw": ("How answers can be taken back", "Kā atsaukt atbildes", "Как отозвать ответы"),
    "qinfo.field.complaint": ("Where one can complain", "Kur var sūdzēties", "Куда можно пожаловаться"),
    "qinfo.hint.responsible": ("Name and institution", "Vārds, uzvārds un iestāde", "Имя и учреждение"),
    "qinfo.hint.contact": ("An address that is read", "Adrese, ko kāds lasa", "Адрес, который читают"),
    "qinfo.hint.office": ("Data protection officer, ethics committee", "Datu aizsardzības speciālists, ētikas komiteja", "Ответственный за защиту данных, этический комитет"),
    "qinfo.hint.purpose": ("In words that everybody understands", "Visiem saprotamiem vārdiem", "Словами, понятными каждому"),
    "qinfo.hint.asked": ("Topics, number of questions, minutes", "Tēmas, jautājumu skaits, minūtes", "Темы, число вопросов, минуты"),
    "qinfo.hint.basis": ("As your institution states it", "Kā to nosaka jūsu iestāde", "Как его определяет ваше учреждение"),
    "qinfo.hint.recipients": ("People, institutions, other countries", "Cilvēki, iestādes, citas valstis", "Люди, учреждения, другие страны"),
    "qinfo.hint.kept": ("Where and in which form", "Kur un kādā veidā", "Где и в каком виде"),
    "qinfo.hint.rights": ("To see, correct and delete, and what limits it", "Redzēt, labot, dzēst un kas to ierobežo", "Увидеть, исправить, удалить и что это ограничивает"),
    "qinfo.hint.withdraw": (
        "To whom the code of the answers is sent, or why it is not possible", "Kam sūta atbilžu kodu vai kāpēc tas nav iespējams",
        "Кому отправить код ответов или почему это невозможно"),
    "qinfo.hint.complaint": ("The data protection authority of the country", "Valsts datu aizsardzības iestāde", "Орган страны по защите данных"),
    "qinfo.kept_until": ("Last day on which they are kept", "Pēdējā glabāšanas diena", "Последний день хранения"),
    "qinfo.withdraw_until": ("Last day for taking answers back", "Pēdējā diena atbilžu atsaukšanai", "Последний день для отзыва"),
    "qinfo.withdraw.can": ("Answers can be taken back", "Atbildes var atsaukt", "Ответы можно отозвать"),
    "qinfo.day": ("Year-month-day, for example {day}", "Gads-mēnesis-diena, piemēram, {day}", "Год-месяц-день, например {day}"),
    "qinfo.choices": ("Things that a participant may refuse", "Ko dalībnieks var atteikt", "От чего участник может отказаться"),
    "qinfo.choices.body": (
        "Each is asked on its own, nothing is chosen in advance, and who says no takes part all the same. The answers stand in the "
        "table as columns.",
        "Par katru jautā atsevišķi, nekas nav izvēlēts iepriekš, un, kas atsakās, tik un tā piedalās. Atbildes tabulā ir atsevišķās kolonnās.",
        "О каждом спрашивают отдельно, заранее ничего не выбрано, и отказавшийся всё равно участвует. Ответы стоят в таблице отдельными "
        "столбцами."),
    "qinfo.choice.quote": ("Quote their words", "Citēt viņu vārdus", "Цитировать их слова"),
    "qinfo.choice.reuse": ("Keep the answers for later research", "Glabāt atbildes vēlākiem pētījumiem", "Хранить ответы для будущих исследований"),
    "qinfo.choice.own": ("Something else", "Kaut kas cits", "Что-то другое"),
    "qinfo.choice.words": ("What the participant says yes or no to", "Kam dalībnieks saka „jā” vai „nē”", "На что участник отвечает «да» или «нет»"),
    "qinfo.choice.add": ("Add:", "Pievienot:", "Добавить:"),
    "qinfo.need.kept_until": ("the last day on which the answers are kept", "pēdējā glabāšanas diena", "последний день хранения"),
    "qinfo.need.kept_over": ("a day of keeping that is not over", "glabāšanas diena, kas nav pagājusi", "день хранения, который ещё не прошёл"),
    "qinfo.need.withdraw_late": ("a day for taking back that is not after the last day of keeping", "atsaukšanas diena, kas nav pēc glabāšanas beigām",
                                 "день отзыва не позже конца хранения"),
    "qinfo.need.withdraw_over": ("a day for taking back that is not over", "atsaukšanas diena, kas nav pagājusi", "день отзыва, который ещё не прошёл"),
    "qinfo.need.choice": ("words for each thing that can be refused", "vārdi par katru lietu, ko var atteikt", "слова о каждом пункте, от которого можно отказаться"),
    "qinfo.error.long": ("{name}: {count} characters, and {most} fit.", "{name}: {count} rakstzīmes, bet vietas ir {most}.", "{name}: {count} знаков, а помещается {most}."),
    "qinfo.first": ("First the information for participants.", "Vispirms informācija dalībniekiem.", "Сначала информация для участников."),
}
