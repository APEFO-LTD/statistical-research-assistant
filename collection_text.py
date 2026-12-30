"""The words around a questionnaire that participants get as a file, in English,
Latvian and Russian (docs D56B). ``workspace_text`` takes them over.

``rp.…`` is what a participant reads on the page (``respondent/page.mjs``):
short sentences for people who know neither the program nor statistics. The
words of the questionnaire itself are the researcher's and are never here.
``qcol.…`` is what the researcher reads in the program.

The Latvian and Russian texts are drafts for a native reviewer.
"""

from __future__ import annotations

PAGE: dict[str, tuple[str, str, str]] = {
    "rp.ribbon.trial": (
        "Trial version: please give invented answers only.",
        "Izmēģinājuma versija: lūdzu, sniedziet tikai izdomātas atbildes.",
        "Пробная версия: пожалуйста, указывайте только вымышленные ответы."),
    "rp.ribbon.preview": (
        "Preview for the researcher. Nothing is saved.",
        "Priekšskatījums pētniekam. Nekas netiek saglabāts.",
        "Предпросмотр для исследователя. Ничего не сохраняется."),
    # ----------------------------------------------------------- the information
    "rp.start.how": ("How it works", "Kā tas notiek", "Как это устроено"),
    "rp.start.offline": (
        "You answer here, on this device. The page needs no internet and sends nothing.",
        "Jūs atbildat šeit, šajā ierīcē. Lapai nevajag internetu, un tā neko nenosūta.",
        "Вы отвечаете здесь, на этом устройстве. Странице не нужен интернет, и она ничего не отправляет."),
    "rp.start.sealed": (
        "At the end your answers are encrypted and saved as a file. It opens only with the "
        "researcher's key.",
        "Beigās jūsu atbildes tiek šifrētas un saglabātas failā. To var atvērt tikai ar pētnieka "
        "atslēgu.",
        "В конце ваши ответы шифруются и сохраняются в файл. Открыть его можно только ключом "
        "исследователя."),
    "rp.start.back": (
        "You give this file back. The last page says how.",
        "Šo failu jūs atdodat atpakaļ. Kā to izdarīt, būs rakstīts pēdējā lapā.",
        "Этот файл вы передаёте обратно. Как это сделать, написано на последней странице."),
    "rp.start.keep": (
        "If you close the page before the end, your answers are lost: the browser keeps nothing.",
        "Ja aizvērsiet lapu pirms beigām, atbildes pazudīs: pārlūkprogramma neko neglabā.",
        "Если закрыть страницу до конца, ответы пропадут: браузер ничего не хранит."),
    "rp.start.required": ("Questions marked with * need an answer.",
                          "Uz jautājumiem ar * jāatbild obligāti.",
                          "На вопросы со звёздочкой * нужно ответить обязательно."),
    "rp.start.begin": ("Begin", "Sākt", "Начать"),
    # ------------------------------------------------------------- the questions
    "rp.page": ("Page {page} of {pages}", "{page}. lapa no {pages}", "Страница {page} из {pages}"),
    "rp.page_name": ("Page {page}", "{page}. lapa", "Страница {page}"),
    "rp.back": ("Back", "Atpakaļ", "Назад"),
    "rp.next": ("Next", "Tālāk", "Далее"),
    "rp.required": ("needs an answer", "obligāts jautājums", "обязательный вопрос"),
    "rp.yes": ("Yes", "Jā", "Да"),
    "rp.no": ("No", "Nē", "Нет"),
    "rp.clear": ("Clear the answer", "Noņemt atbildi", "Убрать ответ"),
    "rp.number": ("A number, for example 12 or 12.5", "Skaitlis, piemēram, 12 vai 12,5",
                  "Число, например 12 или 12,5"),
    "rp.minus": ("Change the sign: plus or minus", "Mainīt zīmi: plus vai mīnus",
                 "Сменить знак: плюс или минус"),
    "rp.count": ("{count} of {most} characters", "{count} no {most} rakstzīmēm",
                 "{count} из {most} знаков"),
    # -------------------------------------------------- what is missing or not clear
    "rp.error.title": ("Please look at these questions:", "Lūdzu, pārskatiet šos jautājumus:",
                       "Пожалуйста, посмотрите на эти вопросы:"),
    "rp.error.required": ("Please answer this question.", "Lūdzu, atbildiet uz šo jautājumu.",
                          "Пожалуйста, ответьте на этот вопрос."),
    "rp.error.option": ("Please choose one of the answers.", "Lūdzu, izvēlieties kādu no atbildēm.",
                        "Пожалуйста, выберите один из ответов."),
    "rp.error.number": (
        "Please write a number with digits, for example 12 or 12.5.",
        "Lūdzu, ierakstiet skaitli ar cipariem, piemēram, 12 vai 12,5.",
        "Пожалуйста, напишите число цифрами, например 12 или 12,5."),
    "rp.error.thousands": (
        "This number can be read in two ways. Please write 1250 if it is more than a thousand, or "
        "1.25 if it is a little more than one.",
        "Šo skaitli var saprast divējādi. Lūdzu, rakstiet 1250, ja tas ir lielāks par tūkstoti, vai "
        "1,25, ja tas ir nedaudz lielāks par vienu.",
        "Это число можно понять двояко. Пожалуйста, напишите 1250, если оно больше тысячи, или "
        "1,25, если оно чуть больше единицы."),
    "rp.error.large": ("This number is too large.", "Šis skaitlis ir pārāk liels.",
                       "Это число слишком большое."),
    "rp.error.text": (
        "This text is too long: {count} characters, and {most} fit.",
        "Šis teksts ir pārāk garš: {count} rakstzīmes, bet vietas ir {most}.",
        "Этот текст слишком длинный: {count} знаков, а помещается {most}."),
    "rp.error.date": ("Please choose a complete date.", "Lūdzu, izvēlieties pilnu datumu.",
                      "Пожалуйста, выберите полную дату."),
    "rp.error.consent": (
        "The questionnaire goes on only if you agree. If you do not want to take part, close this "
        "page: nothing is saved.",
        "Anketa turpinās tikai tad, ja piekrītat. Ja nevēlaties piedalīties, aizveriet šo lapu: "
        "nekas netiks saglabāts.",
        "Анкета продолжается только с вашего согласия. Если вы не хотите участвовать, закройте эту "
        "страницу: ничего не сохранится."),
    # ------------------------------------------------------- the look at all answers
    "rp.review.title": ("Check your answers", "Pārbaudiet savas atbildes", "Проверьте свои ответы"),
    "rp.review.body": (
        "You can still change everything. Once the file is saved, the answers in it cannot be "
        "changed.",
        "Vēl visu var mainīt. Kad fails būs saglabāts, atbildes tajā vairs nevarēs mainīt.",
        "Сейчас ещё всё можно изменить. Когда файл будет сохранён, ответы в нём изменить нельзя."),
    "rp.review.change": ("Change", "Mainīt", "Изменить"),
    "rp.review.none": ("No answer", "Nav atbildes", "Нет ответа"),
    "rp.review.return": ("Back to the check", "Atpakaļ pie pārbaudes", "Вернуться к проверке"),
    "rp.review.save": ("Save my answers as a file", "Saglabāt atbildes failā",
                       "Сохранить ответы в файл"),
    "rp.saving": ("Your answers are being encrypted…", "Jūsu atbildes tiek šifrētas…",
                  "Ваши ответы шифруются…"),
    "rp.failed": (
        "The answers could not be encrypted, and no file was saved ({reason}). They are still on "
        "this page: please try again, or tell the researcher.",
        "Atbildes neizdevās šifrēt, un fails nav saglabāts ({reason}). Tās joprojām ir šajā lapā: "
        "mēģiniet vēlreiz vai pastāstiet pētniekam.",
        "Ответы не удалось зашифровать, файл не сохранён ({reason}). Они всё ещё на этой странице: "
        "попробуйте ещё раз или сообщите исследователю."),
    # --------------------------------------------------------------------- the file
    "rp.done.title": ("Your answers are in this file", "Jūsu atbildes ir šajā failā",
                      "Ваши ответы в этом файле"),
    "rp.done.find": (
        "Find the file on this device. It is usually among the downloads. If it is not there, use one of "
        "the ways below.",
        "Atrodiet failu šajā ierīcē. Parasti tas ir lejupielāžu mapē. Ja tā tur nav, izmantojiet kādu no "
        "veidiem zemāk.",
        "Найдите файл на этом устройстве. Обычно он лежит в загрузках. Если его там нет, воспользуйтесь "
        "одним из способов ниже."),
    "rp.done.back": ("Give it back:", "Atdodiet to:", "Передайте его обратно:"),
    "rp.done.back_none": (
        "Send it to the person who gave you this questionnaire.",
        "Nosūtiet to cilvēkam, kurš jums iedeva šo anketu.",
        "Отправьте его человеку, который дал вам эту анкету."),
    "rp.done.close": ("Then close this page.", "Pēc tam aizveriet šo lapu.",
                      "После этого закройте эту страницу."),
    "rp.done.again": ("Save the file again", "Saglabāt failu vēlreiz", "Сохранить файл ещё раз"),
    "rp.done.saved": ("Saved again. It is the same file.", "Saglabāts vēlreiz. Tas ir tas pats fails.",
                      "Сохранено ещё раз. Это тот же файл."),
    "rp.done.share": ("Send or share…", "Nosūtīt vai kopīgot…", "Отправить или поделиться…"),
    "rp.done.share_failed": (
        "Sending did not work here. Please send the saved file.",
        "Šeit nosūtīt neizdevās. Lūdzu, nosūtiet saglabāto failu.",
        "Отсюда отправить не получилось. Пожалуйста, отправьте сохранённый файл."),
    "rp.done.text": (
        "No file was saved? Show the encrypted answers as text",
        "Fails netika saglabāts? Parādīt šifrētās atbildes kā tekstu",
        "Файл не сохранился? Показать зашифрованные ответы текстом"),
    "rp.done.text_body": (
        "Copy the whole text and send it in a message. Only the researcher's key opens it.",
        "Nokopējiet visu tekstu un nosūtiet to ziņā. To atver tikai pētnieka atslēga.",
        "Скопируйте весь текст и отправьте его сообщением. Открывает его только ключ исследователя."),
    "rp.done.copy": ("Copy the text", "Kopēt tekstu", "Скопировать текст"),
    "rp.done.copied": ("The text is copied.", "Teksts ir nokopēts.", "Текст скопирован."),
    "rp.done.copy_failed": (
        "Copying did not work. Please mark the text and copy it yourself.",
        "Kopēt neizdevās. Lūdzu, iezīmējiet tekstu un nokopējiet to.",
        "Скопировать не получилось. Пожалуйста, выделите текст и скопируйте его."),
    "rp.done.number": ("Code of your answers:", "Jūsu atbilžu kods:", "Код ваших ответов:"),
    "rp.done.number_body": (
        "It is random and says nothing about you. Keep it if you may want to ask the researcher "
        "about your answers later.",
        "Tas ir nejaušs un neko nestāsta par jums. Saglabājiet to, ja vēlāk gribēsiet pētniekam "
        "jautāt par savām atbildēm.",
        "Он случайный и ничего о вас не говорит. Сохраните его, если позже захотите спросить "
        "исследователя о своих ответах."),
    "rp.preview.end": ("Here the file with the answers would be saved",
                       "Šeit tiktu saglabāts fails ar atbildēm",
                       "Здесь сохранился бы файл с ответами"),
    "rp.preview.end_body": (
        "The preview makes no file. The participant would read here what to do with it:",
        "Priekšskatījums failu neveido. Dalībnieks šeit izlasītu, ko ar to darīt:",
        "Предпросмотр файла не создаёт. Участник прочитал бы здесь, что с ним делать:"),
    # ------------------------------------------------------------ where it cannot run
    "rp.nocrypto.title": ("This browser cannot encrypt your answers",
                          "Šī pārlūkprogramma nevar šifrēt jūsu atbildes",
                          "Этот браузер не может зашифровать ваши ответы"),
    "rp.nocrypto.body": (
        "That is why the questionnaire does not begin here. Please save the file on a computer and "
        "open it in an up-to-date Chrome, Edge, Firefox or Safari.",
        "Tāpēc anketa šeit nesākas. Lūdzu, saglabājiet failu datorā un atveriet to jaunākajā Chrome, "
        "Edge, Firefox vai Safari versijā.",
        "Поэтому анкета здесь не начинается. Пожалуйста, сохраните файл на компьютере и откройте его "
        "в свежей версии Chrome, Edge, Firefox или Safari."),
    "rp.still.title": ("The questionnaire has not started", "Anketa nav sākusies",
                       "Анкета не запустилась"),
    "rp.still.body": (
        "You probably see a preview, for example in a mail program or among the files of a phone. A "
        "preview cannot run a questionnaire. Save the file, best on a computer, and open it in a "
        "browser: Chrome, Edge, Firefox or Safari. An iPhone or iPad usually shows only this preview: "
        "please use a computer.",
        "Iespējams, redzat priekšskatījumu, piemēram, e-pasta programmā vai tālruņa failu sarakstā. "
        "Priekšskatījumā anketa nedarbojas. Saglabājiet failu, vislabāk datorā, un atveriet to "
        "pārlūkprogrammā: Chrome, Edge, Firefox vai Safari. iPhone un iPad parasti rāda tikai šo "
        "priekšskatījumu: lūdzu, izmantojiet datoru.",
        "Скорее всего, вы видите предпросмотр, например в почтовой программе или в файлах телефона. "
        "В предпросмотре анкета не работает. Сохраните файл, лучше на компьютере, и откройте его в "
        "браузере: Chrome, Edge, Firefox или Safari. iPhone и iPad обычно показывают только этот "
        "предпросмотр: воспользуйтесь компьютером."),
    "rp.footer": (
        "Made with {product}. Its makers do not receive your answers.",
        "Izveidots ar {product}. Programmas veidotāji jūsu atbildes nesaņem.",
        "Сделано в {product}. Создатели программы не получают ваши ответы."),
}

PROGRAM: dict[str, tuple[str, str, str]] = {
    "qcol.open": ("Give out as a file…", "Izsniegt kā failu…", "Раздать файлом…"),
    "qcol.open_tip": (
        "Participants answer in a browser, without this program, and give an encrypted file back. "
        "Experimental.",
        "Dalībnieki atbild pārlūkprogrammā, bez šīs programmas, un atdod šifrētu failu. "
        "Eksperimentāla iespēja.",
        "Участники отвечают в браузере, без этой программы, и возвращают зашифрованный файл. "
        "Экспериментальная возможность."),
    "qcol.title": ("Questionnaire as a file", "Anketa kā fails", "Анкета файлом"),
    "qcol.back": ("Back to the questionnaires", "Atpakaļ pie anketām", "Назад к анкетам"),
    "qcol.experimental": ("Experimental", "Eksperimentāli", "Экспериментально"),
    "qcol.notice_title": ("For trying out, with invented answers only",
                          "Izmēģināšanai, tikai ar izdomātām atbildēm",
                          "Для пробы, только с вымышленными ответами"),
    "qcol.notice": (
        "Nobody independent has checked the security yet, and no lawyer has looked at it. The page "
        "for participants says so too. This is no online survey: you pass the file on yourself, and "
        "every participant gives an encrypted file back.",
        "Drošību vēl nav pārbaudījis neviens neatkarīgs speciālists, un jurists to nav skatījis. To "
        "saka arī dalībnieku lapa. Tā nav tiešsaistes aptauja: failu dalībniekiem nododat jūs, un "
        "katrs dalībnieks atdod šifrētu failu.",
        "Безопасность ещё не проверял никто независимый, и юрист этого не видел. Об этом сказано и на "
        "странице для участников. Это не онлайн-опрос: файл вы передаёте сами, а каждый участник "
        "возвращает зашифрованный файл."),
    "qcol.how": ("{here} typed here, {files} from files", "šeit ievadītas: {here}, no failiem: {files}",
                 "внесено здесь: {here}, из файлов: {files}"),
    "qcol.fact.questionnaire": ("Questionnaire", "Anketa", "Анкета"),
    "qcol.fact.version": ("Version", "Versija", "Версия"),
    "qcol.fact.responses": ("Responses", "Atbildes", "Ответы"),
    # -------------------------------------------------------------------- 1. key
    "qcol.key": ("Your key", "Jūsu atslēga", "Ваш ключ"),
    "qcol.key.body": (
        "Answers are encrypted on the participant's device, and only your key opens them. So the key "
        "comes first. It stays on this computer. A copy in a file with a password brings it back if "
        "the computer is lost.",
        "Atbildes tiek šifrētas dalībnieka ierīcē, un tās atver tikai jūsu atslēga. Tāpēc vispirms "
        "vajag atslēgu. Tā paliek šajā datorā. Kopija failā ar paroli to atjauno, ja dators pazūd.",
        "Ответы шифруются на устройстве участника, и открывает их только ваш ключ. Поэтому сначала "
        "нужен ключ. Он остаётся на этом компьютере. Копия в файле с паролем вернёт его, если "
        "компьютер пропадёт."),
    "qcol.key.create": ("Create the key…", "Izveidot atslēgu…", "Создать ключ…"),
    "qcol.key.have": ("Open the copy of a key…", "Atvērt atslēgas kopiju…", "Открыть копию ключа…"),
    "qcol.key.dialog": ("A password for the copy of the key", "Parole atslēgas kopijai",
                        "Пароль для копии ключа"),
    "qcol.key.dialog_body": (
        "You need this password only if the key on this computer is lost. Then it is the only way to "
        "the answers: without it nobody opens them, not even the makers of {product}. Write it down "
        "and keep it apart from the file.",
        "Šī parole vajadzīga tikai tad, ja atslēga šajā datorā pazūd. Tad tā ir vienīgais ceļš pie "
        "atbildēm: bez tās tās neatvērs neviens, arī ne {product} veidotāji. Pierakstiet to un "
        "glabājiet atsevišķi no faila.",
        "Этот пароль понадобится, только если ключ на этом компьютере пропадёт. Тогда это "
        "единственный путь к ответам: без него их не откроет никто, даже создатели {product}. "
        "Запишите его и храните отдельно от файла."),
    "qcol.key.password": ("Password, at least {least} characters", "Parole, vismaz {least} rakstzīmes",
                          "Пароль, не меньше {least} знаков"),
    "qcol.key.again": ("The same password again", "Tā pati parole vēlreiz", "Тот же пароль ещё раз"),
    "qcol.key.hint": ("Four or five unrelated words are easy to write down.",
                      "Četrus vai piecus nesaistītus vārdus ir viegli pierakstīt.",
                      "Четыре-пять не связанных между собой слов легко записать."),
    "qcol.key.problem.short": ("{count} of {least} characters", "{count} no {least} rakstzīmēm",
                               "{count} из {least} знаков"),
    "qcol.key.problem.long": ("Too long: at most {most} characters.",
                              "Pārāk gara: ne vairāk kā {most} rakstzīmes.",
                              "Слишком длинный: не больше {most} знаков."),
    "qcol.key.problem.same": ("Too simple: use more different characters.",
                              "Pārāk vienkārša: izmantojiet vairāk dažādu rakstzīmju.",
                              "Слишком простой: используйте больше разных знаков."),
    "qcol.key.problem.differ": ("The two are not the same yet.", "Abas paroles vēl nav vienādas.",
                                "Пароли пока не совпадают."),
    "qcol.key.save": ("Save the copy…", "Saglabāt kopiju…", "Сохранить копию…"),
    "qcol.key.saved": ("The copy is saved: {path}", "Kopija ir saglabāta: {path}",
                       "Копия сохранена: {path}"),
    "qcol.key.check_body": (
        "Now check the copy: type its password once more. The program reads the file again and tries "
        "the key, as you would after a loss. Only then can a file for participants be made.",
        "Tagad pārbaudiet kopiju: ierakstiet tās paroli vēlreiz. Programma failu nolasa no jauna un "
        "izmēģina atslēgu, kā tas būtu pēc nozaudēšanas. Tikai pēc tam var veidot failu dalībniekiem.",
        "Теперь проверьте копию: введите её пароль ещё раз. Программа заново прочитает файл и "
        "испытает ключ, как это было бы после потери. Только потом можно сделать файл для "
        "участников."),
    "qcol.key.check": ("Check the copy", "Pārbaudīt kopiju", "Проверить копию"),
    "qcol.key.other_file": ("The copy is in another place…", "Kopija ir citur…",
                            "Копия лежит в другом месте…"),
    "qcol.key.start_again": ("Drop this key and start again", "Atteikties no šīs atslēgas un sākt no jauna",
                             "Отказаться от этого ключа и начать заново"),
    "qcol.key.checked": ("The copy opens, and its key fits.", "Kopija atveras, un tās atslēga der.",
                         "Копия открывается, и её ключ подходит."),
    "qcol.key.done": ("The key is on this computer. Its copy was checked on {day}.",
                      "Atslēga ir šajā datorā. Tās kopija pārbaudīta {day}.",
                      "Ключ на этом компьютере. Его копия проверена {day}."),
    "qcol.key.not_kept": (
        "This computer has no protected place for keys: open the copy each time before you import. "
        "It was checked on {day}.",
        "Šajā datorā nav aizsargātas vietas atslēgām: pirms katra importa atveriet kopiju. Tā "
        "pārbaudīta {day}.",
        "На этом компьютере нет защищённого места для ключей: открывайте копию перед каждым "
        "импортом. Она проверена {day}."),
    "qcol.key.missing": (
        "The key is not on this computer. Open its copy to read the answers.",
        "Atslēgas šajā datorā nav. Lai izlasītu atbildes, atveriet tās kopiju.",
        "Ключа на этом компьютере нет. Чтобы прочитать ответы, откройте его копию."),
    "qcol.key.open": ("Open the copy", "Atvērt kopiju", "Открыть копию"),
    "qcol.key.open_password": ("Password of the copy", "Kopijas parole", "Пароль копии"),
    "qcol.key.opened": ("The key is open.", "Atslēga ir atvērta.", "Ключ открыт."),
    "qcol.key.error.copy": ("This is no copy of a key, or it is damaged.",
                            "Tā nav atslēgas kopija, vai arī tā ir bojāta.",
                            "Это не копия ключа, или она повреждена."),
    "qcol.key.error.newer": ("A newer version of the program made this copy.",
                             "Šo kopiju izveidojusi jaunāka programmas versija.",
                             "Эту копию создала более новая версия программы."),
    "qcol.key.error.password": ("This password does not open the copy.", "Ar šo paroli kopija neatveras.",
                                "Этот пароль не открывает копию."),
    "qcol.key.error.other": (
        "This copy holds another key. It does not open the answers to this questionnaire.",
        "Šajā kopijā ir cita atslēga. Tā neatver šīs anketas atbildes.",
        "В этой копии другой ключ. Ответы на эту анкету он не открывает."),
    "qcol.error.other_content": (
        "This copy belongs to a questionnaire with other content. Open the questionnaire that the "
        "participants answered, publish it here, and then open the copy there.",
        "Šī kopija pieder anketai ar citu saturu. Atveriet anketu, uz kuru atbildēja dalībnieki, "
        "publicējiet to šeit un tad tur atveriet kopiju.",
        "Эта копия относится к анкете с другим содержанием. Откройте анкету, на которую отвечали "
        "участники, опубликуйте её здесь и уже там откройте копию."),
    "qcol.error.elsewhere": (
        "This key is already here, with the questionnaire “{title}”, version {version}. Open that version: "
        "its answers belong there.",
        "Šī atslēga jau ir šeit, pie anketas “{title}”, {version}. versija. Atveriet to versiju: atbildes "
        "pieder tur.",
        "Этот ключ уже есть здесь, у анкеты «{title}», версия {version}. Откройте ту версию: ответы "
        "относятся к ней."),
    "qcol.error.definition": ("The file does not say which questionnaire it belongs to.",
                              "Failā nav teikts, kurai anketai tas pieder.",
                              "В файле не сказано, к какой анкете он относится."),
    "qcol.error.newer": ("A newer version of the program made this file.",
                         "Šo failu izveidojusi jaunāka programmas versija.",
                         "Этот файл создала более новая версия программы."),
    "qcol.error.gone": ("The questionnaire was changed in another window. Open this page again.",
                        "Anketa mainīta citā logā. Atveriet šo lapu vēlreiz.",
                        "Анкету изменили в другом окне. Откройте эту страницу ещё раз."),
    "qcol.error.in_use": ("Participants may already have a file for this key, so it stays.",
                          "Dalībniekiem jau var būt fails šai atslēgai, tāpēc tā paliek.",
                          "У участников уже может быть файл для этого ключа, поэтому он остаётся."),
    # ------------------------------------------------------- 2. the file to give out
    "qcol.page": ("The file for participants", "Fails dalībniekiem", "Файл для участников"),
    "qcol.page.locked": ("First the key and its checked copy.", "Vispirms atslēga un tās pārbaudīta kopija.",
                         "Сначала ключ и его проверенная копия."),
    "qcol.page.body": (
        "One file with the whole questionnaire. It opens in a browser, without internet and without "
        "this program. The scoring and the names of your scales are not in it.",
        "Viens fails ar visu anketu. Tas atveras pārlūkprogrammā, bez interneta un bez šīs programmas. "
        "Punktu skaitīšanas un jūsu skalu nosaukumu tajā nav.",
        "Один файл со всей анкетой. Он открывается в браузере, без интернета и без этой программы. "
        "Подсчёта баллов и названий ваших шкал в нём нет."),
    "qcol.page.language": ("Language of the buttons", "Pogu valoda", "Язык кнопок"),
    "qcol.page.language_note": ("The questions stay as you wrote them.",
                                "Jautājumi paliek tādi, kādus tos uzrakstījāt.",
                                "Вопросы остаются такими, как вы их написали."),
    "qcol.page.returns": ("How participants give their file back", "Kā dalībnieki atdod savu failu",
                          "Как участники возвращают свой файл"),
    "qcol.page.returns_hint": (
        "The last page shows this. For example: send it to … by 15 January. If it is empty, the page "
        "says: send it to the person who gave you this questionnaire.",
        "To rāda pēdējā lapa. Piemēram: nosūtiet to uz … līdz 15. janvārim. Ja lauks ir tukšs, lapā "
        "būs: nosūtiet to cilvēkam, kurš jums iedeva šo anketu.",
        "Это покажет последняя страница. Например: отправьте его на … до 15 января. Если поле пустое, "
        "там будет: отправьте его человеку, который дал вам эту анкету."),
    "qcol.page.returns_long": ("{count} characters; {most} fit.", "{count} rakstzīmes; vietas ir {most}.",
                               "{count} знаков; помещается {most}."),
    "qcol.page.rights": (
        "I may give this questionnaire to participants: it is my own, or its licence allows it.",
        "Es drīkstu šo anketu izsniegt dalībniekiem: tā ir mana, vai arī to atļauj tās licence.",
        "Мне можно раздавать эту анкету участникам: она моя, или это разрешает её лицензия."),
    "qcol.page.preview": ("See it in the browser", "Apskatīt pārlūkprogrammā", "Посмотреть в браузере"),
    "qcol.page.preview_tip": (
        "The page that participants get, as a trial. Nothing is saved.",
        "Lapa, ko saņems dalībnieki, izmēģināšanai. Nekas netiek saglabāts.",
        "Страница, которую получат участники, для пробы. Ничего не сохраняется."),
    "qcol.page.preview_failed": ("The browser could not be opened: {error}",
                                 "Pārlūkprogrammu neizdevās atvērt: {error}",
                                 "Не удалось открыть браузер: {error}"),
    "qcol.page.preview_opened": ("The page is open in your browser.",
                                 "Lapa ir atvērta jūsu pārlūkprogrammā.",
                                 "Страница открыта в вашем браузере."),
    "qcol.page.save": ("Save the file for participants…", "Saglabāt failu dalībniekiem…",
                       "Сохранить файл для участников…"),
    "qcol.page.saved": ("Saved: {path}. Pass it on yourself; the program sends nothing.",
                        "Saglabāts: {path}. Nododiet to tālāk; programma neko nesūta.",
                        "Сохранено: {path}. Передайте его сами; программа ничего не отправляет."),
    "qcol.page.once_more": ("Save it again, or in another language…",
                            "Saglabāt vēlreiz vai citā valodā…",
                            "Сохранить ещё раз или на другом языке…"),
    "qcol.page.made": ("The file was last saved on {day}.", "Fails pēdējoreiz saglabāts {day}.",
                       "Файл последний раз сохранён {day}."),
    "qcol.page.attached": ("The file was made on another computer.", "Fails veidots citā datorā.",
                           "Файл сделан на другом компьютере."),
    "qcol.page.where": ("Where the file works, and where not", "Kur fails darbojas un kur ne",
                        "Где файл работает, а где нет"),
    "qcol.page.where.1": (
        "It works on a computer: saved first, then opened in Chrome, Edge, Firefox or Safari.",
        "Tas darbojas datorā: vispirms saglabāts, tad atvērts Chrome, Edge, Firefox vai Safari.",
        "Работает на компьютере: сначала сохранить, затем открыть в Chrome, Edge, Firefox или Safari."),
    "qcol.page.where.2": (
        "On an iPhone or iPad it does not: a tap shows only a preview in which nothing can be answered. "
        "On Android it depends on the app: Chrome can open it, a simple viewer cannot. We have not tried "
        "it on real phones yet. The page says so when it cannot begin.",
        "iPhone vai iPad ierīcē tas nedarbojas: pieskaroties atveras tikai priekšskatījums, kurā atbildēt "
        "nevar. Android ierīcē tas atkarīgs no lietotnes: Chrome to var atvērt, vienkāršs skatītājs nevar. "
        "Ar īstiem tālruņiem mēs to vēl neesam pārbaudījuši. Ja lapa nevar sākties, tā to pasaka.",
        "На iPhone и iPad не работает: по нажатию открывается только предпросмотр, в котором ответить "
        "нельзя. На Android зависит от приложения: Chrome может открыть файл, простой просмотрщик нет. "
        "На настоящих телефонах мы это ещё не проверяли. Если страница не может начаться, она об этом "
        "говорит."),
    "qcol.page.where.3": (
        "Mail services are wary of attached web pages. A shared folder, a course page or a USB stick "
        "is safer than an attachment.",
        "E-pasta pakalpojumi pret pievienotām tīmekļa lapām izturas piesardzīgi. Koplietota mape, "
        "kursa lapa vai USB zibatmiņa ir drošāka nekā pielikums.",
        "Почтовые службы настороженно относятся к веб-страницам во вложении. Общая папка, страница "
        "курса или флешка надёжнее вложения."),
    "qcol.page.where.4": (
        "Nobody can tell who answered or how often: whoever has the file can answer again.",
        "Nevar zināt, kas ir atbildējis un cik reižu: ikviens, kam ir fails, var atbildēt vēlreiz.",
        "Нельзя узнать, кто ответил и сколько раз: любой, у кого есть файл, может ответить ещё раз."),
    # -------------------------------------------------------- 3. the files that came back
    "qcol.import": ("Files that came back", "Atgrieztie faili", "Вернувшиеся файлы"),
    "qcol.import.body": (
        "Choose the files that participants gave back, one or many at once. Each is checked before "
        "anything is stored. The files themselves are not changed.",
        "Izvēlieties failus, ko dalībnieki atdeva, vienu vai daudzus reizē. Pirms saglabāšanas katrs "
        "tiek pārbaudīts. Paši faili netiek mainīti.",
        "Выберите файлы, которые вернули участники, один или сразу много. Каждый проверяется до "
        "сохранения. Сами файлы не меняются."),
    "qcol.import.choose": ("Choose the files…", "Izvēlēties failus…", "Выбрать файлы…"),
    "qcol.import.again": ("Choose other files…", "Izvēlēties citus failus…", "Выбрать другие файлы…"),
    "qcol.import.reading": ("Reading files: {count}…", "Lasa failus: {count}…", "Чтение файлов: {count}…"),
    "qcol.import.looked": ("Nothing is stored yet.", "Vēl nekas nav saglabāts.",
                           "Пока ничего не сохранено."),
    "qcol.import.take": ("Add {count} to the responses", "Pievienot atbildēm: {count}",
                         "Добавить к ответам: {count}"),
    "qcol.import.nothing": ("There is nothing new to add.", "Nav nekā jauna, ko pievienot.",
                            "Нового для добавления нет."),
    "qcol.import.taken": ("Added to the responses: {count}.", "Pievienotas atbildes: {count}.",
                          "Добавлено ответов: {count}."),
    "qcol.import.failed": ("Nothing was stored: {error}", "Nekas netika saglabāts: {error}",
                           "Ничего не сохранено: {error}"),
    "qcol.import.drop": ("Do not add them", "Nepievienot", "Не добавлять"),
    "qcol.n.received": ("Files: {count}", "Faili: {count}", "Файлов: {count}"),
    "qcol.n.new": ("New: {count}", "Jaunas: {count}", "Новых: {count}"),
    "qcol.n.known": ("Stored before: {count}", "Jau saglabātas: {count}", "Уже сохранены: {count}"),
    "qcol.n.twice": ("Twice among these: {count}", "Starp šiem divreiz: {count}",
                     "Повторы среди этих: {count}"),
    "qcol.n.refused": ("Refused: {count}", "Noraidīti: {count}", "Отклонено: {count}"),
    "qcol.import.refused_title": ("Refused, and why", "Noraidītie un kāpēc", "Отклонённые и почему"),
    "qcol.import.warnings_title": ("Accepted, but please look", "Pieņemtas, bet apskatiet",
                                   "Приняты, но взгляните"),
    "qcol.import.more": ("… and {count} more", "… un vēl {count}", "… и ещё {count}"),
    "qcol.import.all": ("Show all", "Rādīt visus", "Показать все"),
    "qcol.refused.too_large": ("Larger than {most} MB: no file of answers is that large.",
                               "Lielāks par {most} MB: atbilžu fails tik liels nav.",
                               "Больше {most} МБ: файлов с ответами такого размера не бывает."),
    "qcol.refused.unreadable": ("It could not be read: {error}.", "To neizdevās nolasīt: {error}.",
                                "Не удалось прочитать: {error}."),
    "qcol.refused.empty": ("The file is empty.", "Fails ir tukšs.", "Файл пустой."),
    "qcol.refused.archive": ("This is an archive. Unpack it and choose the files in it.",
                             "Tas ir arhīvs. Atarhivējiet to un izvēlieties failus no tā.",
                             "Это архив. Распакуйте его и выберите файлы внутри."),
    "qcol.refused.other": ("This is no file of answers.", "Tas nav atbilžu fails.",
                           "Это не файл с ответами."),
    "qcol.refused.page": (
        "This is the questionnaire itself, not the answers. The answers are in the file that is saved "
        "on the last page.",
        "Tā ir pati anketa, nevis atbildes. Atbildes ir failā, ko saglabā pēdējā lapā.",
        "Это сама анкета, а не ответы. Ответы лежат в файле, который сохраняется на последней "
        "странице."),
    "qcol.refused.damaged": ("The file is damaged or incomplete.", "Fails ir bojāts vai nepilnīgs.",
                             "Файл повреждён или неполный."),
    "qcol.refused.newer": ("A newer version of the program made the questionnaire for it.",
                           "Anketu tam izveidojusi jaunāka programmas versija.",
                           "Анкету для него создала более новая версия программы."),
    "qcol.refused.no_key": ("Its key is not on this computer. Open the copy of the key and choose the "
                            "file again.",
                            "Tā atslēgas šajā datorā nav. Atveriet atslēgas kopiju un izvēlieties failu "
                            "vēlreiz.",
                            "Его ключа на этом компьютере нет. Откройте копию ключа и выберите файл ещё "
                            "раз."),
    "qcol.refused.sealed": (
        "It does not open: it was changed on the way, or encrypted for another key.",
        "Tas neatveras: tas pa ceļam mainīts vai šifrēts citai atslēgai.",
        "Он не открывается: изменён в пути или зашифрован для другого ключа."),
    "qcol.refused.unknown_collection": (
        "It belongs to a questionnaire that was not given out from this computer.",
        "Tas pieder anketai, kas nav izsniegta no šī datora.",
        "Он относится к анкете, которую раздавали не с этого компьютера."),
    "qcol.refused.other_version": (
        "Answers to version {version} of this questionnaire. Import them there; versions are not mixed.",
        "Atbildes uz šīs anketas {version}. versiju. Importējiet tās tur; versijas netiek jauktas.",
        "Ответы на версию {version} этой анкеты. Импортируйте их там; версии не смешиваются."),
    "qcol.refused.other_questionnaire": (
        "Answers to another questionnaire: “{title}”, version {version}.",
        "Atbildes uz citu anketu: “{title}”, {version}. versija.",
        "Ответы на другую анкету: «{title}», версия {version}."),
    "qcol.refused.version": (
        "Inside it names another content of the questionnaire (version {version}).",
        "Iekšpusē tas nosauc citu anketas saturu ({version}. versija).",
        "Внутри названо другое содержание анкеты (версия {version})."),
    "qcol.refused.inside": ("It opens, but it is not written as the page writes it ({part}).",
                            "Tas atveras, bet nav uzrakstīts tā, kā to raksta lapa ({part}).",
                            "Он открывается, но записан не так, как пишет страница ({part})."),
    "qcol.refused.conflict": (
        "The same code with other answers. The program does not choose between them.",
        "Tas pats kods ar citām atbildēm. Programma starp tām neizvēlas.",
        "Тот же код с другими ответами. Программа не выбирает между ними."),
    "qcol.refused.answer.required": ("“{question}” needs an answer and has none.",
                                     "“{question}” obligāti jāatbild, bet atbildes nav.",
                                     "На «{question}» ответ обязателен, но его нет."),
    "qcol.refused.answer.code": ("The answer to “{question}” is not on its scale.",
                                 "Atbildes uz “{question}” nav tā skalā.",
                                 "Ответа на «{question}» нет на его шкале."),
    "qcol.refused.answer.option": ("The answer to “{question}” is not among its options.",
                                   "Atbildes uz “{question}” nav starp variantiem.",
                                   "Ответа на «{question}» нет среди вариантов."),
    "qcol.refused.answer.distinct": ("The answers to “{question}” are not a list of different options.",
                                     "Atbildes uz “{question}” nav dažādu variantu saraksts.",
                                     "Ответы на «{question}» не являются списком разных вариантов."),
    "qcol.refused.answer.none": ("“{question}” has an answer beside the one that excludes the others.",
                                 "“{question}” ir atbilde blakus tai, kas pārējās izslēdz.",
                                 "У «{question}» есть ответ рядом с тем, который исключает остальные."),
    "qcol.refused.answer.number": ("The answer to “{question}” is no usable number.",
                                   "Atbilde uz “{question}” nav derīgs skaitlis.",
                                   "Ответ на «{question}» не является пригодным числом."),
    "qcol.refused.answer.text": ("The answer to “{question}” is too long or no text.",
                                 "Atbilde uz “{question}” ir pārāk gara vai nav teksts.",
                                 "Ответ на «{question}» слишком длинный или не текст."),
    "qcol.refused.answer.date": ("The answer to “{question}” is no date.",
                                 "Atbilde uz “{question}” nav datums.",
                                 "Ответ на «{question}» не дата."),
    "qcol.refused.answer.consent": ("There is no consent (“{question}”).", "Nav piekrišanas (“{question}”).",
                                    "Нет согласия («{question}»)."),
    "qcol.refused.answer.kind": ("“{question}” is of a kind that this version does not know.",
                                 "“{question}” ir veida, ko šī versija nepazīst.",
                                 "«{question}» относится к виду, которого эта версия не знает."),
    "qcol.refused.answer.form": (
        "The answer to “{question}” is written differently from how the page writes it.",
        "Atbilde uz “{question}” ir uzrakstīta citādi, nekā to raksta lapa.",
        "Ответ на «{question}» записан не так, как его пишет страница."),
    "qcol.refused.answer.unknown": ("It answers “{question}”, which is not in the questionnaire.",
                                    "Tajā ir atbilde uz “{question}”, kā anketā nav.",
                                    "В нём есть ответ на «{question}», которого нет в анкете."),
    "qcol.refused.answer.not_asked": (
        "It answers “{question}”, which was not asked after the other answers.",
        "Tajā ir atbilde uz “{question}”, ko pēc pārējām atbildēm nejautā.",
        "В нём есть ответ на «{question}», который при остальных ответах не задаётся."),
    "qcol.warning.day_after": ("{name}: the day of the answers is in the future ({day}).",
                               "{name}: atbilžu diena ir nākotnē ({day}).",
                               "{name}: день ответов в будущем ({day})."),
    "qcol.warning.day_before": (
        "{name}: the day of the answers is before the key was made ({day}). The clock of the device "
        "may be wrong.",
        "{name}: atbilžu diena ir pirms atslēgas izveides ({day}). Iespējams, ierīces pulkstenis ir "
        "nepareizs.",
        "{name}: день ответов раньше создания ключа ({day}). Возможно, часы устройства неверны."),
    # -------------------------------------------------------------------- 4. analysis
    "qcol.analysis": ("Analysis", "Analīze", "Анализ"),
    "qcol.analysis.locked": ("There are no responses yet.", "Atbilžu vēl nav.", "Ответов пока нет."),
    "qcol.analysis.body": (
        "All responses to this version make one table, whichever way they came: {how}.",
        "Visas atbildes uz šo versiju veido vienu tabulu neatkarīgi no tā, kā tās saņemtas: {how}.",
        "Все ответы на эту версию составляют одну таблицу, каким бы путём они ни пришли: {how}."),
}

TEXTS: dict[str, tuple[str, str, str]] = {**PAGE, **PROGRAM}
