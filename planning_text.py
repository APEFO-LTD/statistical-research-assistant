"""The words of the research planner in English, Latvian and Russian (docs D55B).

:data:`TEXTS` has the labels of the page and the sentences of an answer; the
page and the report use the same ones. ``workspace_text`` takes them over. The
Latvian and Russian texts are drafts for a native reviewer.

:func:`headline`, :func:`explanation`, :func:`remarks` and :func:`table` write
an answer (``sample_planning.Planning``) in one language. Numbers are written
in the program's notation; the caller gives them the notation of the language
(``number_style``).
"""

from __future__ import annotations

import math

import sample_planning as sp

LANGS = ("en", "lv", "ru")

TEXTS: dict[str, tuple[str, str, str]] = {
    # ---------------------------------------------------------------- the page
    "planner.title": ("Plan the sample", "Izlases plānošana", "Планирование выборки"),
    "planner.subtitle": (
        "How many people does the study need? No data are used here: you state what you assume, and "
        "the program calculates what follows from it.",
        "Cik cilvēku pētījumam vajag? Dati šeit netiek izmantoti: jūs nosakāt pieņēmumus, un programma "
        "aprēķina, kas no tiem izriet.",
        "Сколько людей нужно исследованию? Данные здесь не используются: вы называете предположения, а "
        "программа рассчитывает, что из них следует."),
    "planner.open": ("Plan the sample", "Plānot izlasi", "Планировать выборку"),
    "home.planner": (
        "No data yet? Calculate first how many people the study needs.",
        "Datu vēl nav? Vispirms aprēķiniet, cik cilvēku pētījumam vajag.",
        "Данных ещё нет? Сначала рассчитайте, сколько людей нужно исследованию."),
    "planner.question": ("What do you want to know?", "Ko vēlaties uzzināt?", "Что вы хотите узнать?"),
    "planner.question.size": ("How many people do I need?", "Cik cilvēku man vajag?",
                              "Сколько людей мне нужно?"),
    "planner.question.size.body": (
        "You name the effect that would matter. A power analysis before the study.",
        "Jūs nosaucat efektu, kas būtu svarīgs. Jaudas analīze pirms pētījuma.",
        "Вы называете эффект, который был бы важен. Анализ мощности до исследования."),
    "planner.question.detect": ("What can I find with the people I can reach?",
                                "Ko varu atklāt ar cilvēkiem, kurus varu sasniegt?",
                                "Что можно найти с людьми, которых я могу набрать?"),
    "planner.question.detect.body": (
        "You name the number of people. A sensitivity analysis.",
        "Jūs nosaucat cilvēku skaitu. Jutīguma analīze.",
        "Вы называете число людей. Анализ чувствительности."),
    "planner.question.width": ("How many people for a precise estimate?",
                               "Cik cilvēku vajag precīzam novērtējumam?",
                               "Сколько людей нужно для точной оценки?"),
    "planner.question.width.body": (
        "You name how narrow the confidence interval has to be. No hypothesis test is needed.",
        "Jūs nosaucat, cik šauram jābūt ticamības intervālam. Hipotēzes tests nav vajadzīgs.",
        "Вы называете, насколько узким должен быть доверительный интервал. Проверка гипотезы не нужна."),
    "planner.design": ("What will you compare or estimate?", "Ko salīdzināsiet vai novērtēsiet?",
                       "Что вы будете сравнивать или оценивать?"),
    "planner.design.one_mean": ("The mean of one group with a known value",
                                "Vienas grupas vidējo ar zināmu vērtību",
                                "Среднее одной группы с известным значением"),
    "planner.design.two_means": ("The means of two separate groups", "Divu atsevišķu grupu vidējos",
                                 "Средние двух отдельных групп"),
    "planner.design.paired_means": ("Two measurements of the same people", "Divus mērījumus tiem pašiem cilvēkiem",
                                    "Два измерения у одних и тех же людей"),
    "planner.design.anova": ("The means of three or more groups", "Trīs vai vairāku grupu vidējos",
                             "Средние трёх и более групп"),
    "planner.design.correlation": ("The correlation of two variables", "Divu mainīgo korelāciju",
                                   "Корреляцию двух переменных"),
    "planner.design.one_proportion": ("One percentage with a known one", "Vienu procentu vērtību ar zināmu",
                                      "Один процент с известным"),
    "planner.design.two_proportions": ("The percentages of two separate groups",
                                       "Divu atsevišķu grupu procentus", "Проценты двух отдельных групп"),
    "planner.design.paired_proportions": ("A yes or no of the same people, before and after",
                                          "“Jā” vai “nē” tiem pašiem cilvēkiem pirms un pēc",
                                          "«Да» или «нет» у одних и тех же людей до и после"),
    "planner.not_offered": (
        "Not calculated here: designs with repeated measurements of several groups, clustered samples, "
        "regression and other models, tests of ranks, equivalence. Ask a statistician or use a tool "
        "made for them, and write down which.",
        "Šeit neaprēķina: atkārtotus mērījumus vairākām grupām, klasteru izlases, regresiju un citus "
        "modeļus, rangu testus, ekvivalenci. Jautājiet statistiķim vai izmantojiet tam paredzētu rīku un "
        "pierakstiet, kuru.",
        "Здесь не рассчитываются: повторные измерения нескольких групп, кластерные выборки, регрессия и "
        "другие модели, ранговые критерии, эквивалентность. Спросите статистика или возьмите "
        "специальный инструмент и запишите какой."),
    # ------------------------------------------------------------- the effect
    "planner.effect": ("The effect you assume", "Efekts, ko pieņemat", "Эффект, который вы предполагаете"),
    "planner.effect.width": ("What the interval depends on", "No kā atkarīgs intervāls",
                             "От чего зависит интервал"),
    "planner.effect.body": (
        "No value is proposed. The right one is the smallest effect that would matter for your question, "
        "not the one that needs few people.",
        "Neviena vērtība netiek piedāvāta. Pareizā ir mazākais efekts, kas jūsu jautājumam būtu svarīgs, "
        "nevis tas, kuram vajag maz cilvēku.",
        "Никакое значение не предлагается. Верное — наименьший эффект, важный для вашего вопроса, а не "
        "тот, которому нужно мало людей."),
    "planner.effect.detect": (
        "Optional: with an expected effect the program also says how likely you are to find it.",
        "Pēc izvēles: ja norādāt sagaidāmo efektu, programma pasaka arī, cik iespējams to atklāt.",
        "По желанию: если указать ожидаемый эффект, программа скажет, насколько вероятно его найти."),
    "planner.effect.detect.shares": (
        "The first percentage is needed. If you give the second one too, the program also says how likely "
        "you are to find the difference.",
        "Pirmais procents ir vajadzīgs. Ja norādāt arī otro, programma pasaka arī, cik iespējams atklāt "
        "starpību.",
        "Первый процент нужен. Если указать и второй, программа скажет, насколько вероятно найти "
        "разность."),
    "planner.way": ("I state it as", "Es to norādu kā", "Я указываю его как"),
    "planner.way.raw": ("a difference in the units of the measure", "starpību mērvienībās",
                        "разность в единицах измерения"),
    "planner.way.sds": ("a change, with both spreads and their correlation",
                        "izmaiņu ar abām izkliedēm un to korelāciju",
                        "изменение с обоими разбросами и их корреляцией"),
    "planner.way.d": ("a standardized difference (d)", "standartizētu starpību (d)",
                      "стандартизированную разность (d)"),
    "planner.way.r": ("a correlation", "korelāciju", "корреляцию"),
    "planner.way.means": ("the means of the groups", "grupu vidējos", "средние групп"),
    "planner.way.f": ("Cohen’s f", "Koena f", "f Коэна"),
    "planner.way.eta2": ("η², the share of variance between the groups",
                         "η², dispersijas daļu starp grupām", "η², долю дисперсии между группами"),
    "planner.way.shares": ("percentages", "procentus", "проценты"),
    "planner.way.changes": ("how many people change", "cik cilvēkiem atbilde mainās",
                            "у скольких людей ответ сменится"),
    "planner.field.difference": ("Difference", "Starpība", "Разность"),
    "planner.field.sd": ("Standard deviation (SD)", "Standartnovirze (SD)", "Стандартное отклонение (SD)"),
    "planner.field.sd2": ("SD of the second group, if different", "Otrās grupas SD, ja cita",
                          "SD второй группы, если другое"),
    "planner.field.d": ("d", "d", "d"),
    "planner.field.r": ("r", "r", "r"),
    "planner.field.means": ("Means of the groups, separated by semicolons",
                            "Grupu vidējie, atdalīti ar semikolu", "Средние групп через точку с запятой"),
    "planner.field.f": ("f", "f", "f"),
    "planner.field.eta2": ("η²", "η²", "η²"),
    "planner.field.reference": ("Known percentage", "Zināmais procents", "Известный процент"),
    "planner.field.share": ("Expected percentage", "Sagaidāmais procents", "Ожидаемый процент"),
    "planner.field.share2": ("Percentage in the second group", "Procents otrajā grupā",
                             "Процент во второй группе"),
    "planner.field.share.first": ("Percentage in the first group", "Procents pirmajā grupā",
                                  "Процент в первой группе"),
    "planner.field.gained": ("% who change to “yes”", "% cilvēku, kas maina uz “jā”",
                             "% тех, кто сменит ответ на «да»"),
    "planner.field.lost": ("% who change to “no”", "% cilvēku, kas maina uz “nē”",
                           "% тех, кто сменит ответ на «нет»"),
    "planner.field.sd.paired": ("SD of the changes", "Izmaiņu SD", "SD изменений"),
    "planner.field.sd.before": ("SD before", "SD pirms", "SD до"),
    "planner.field.sd2.after": ("SD after", "SD pēc", "SD после"),
    "planner.field.r.paired": ("Correlation of the two measurements", "Abu mērījumu korelācija",
                               "Корреляция двух измерений"),
    "planner.field.sd.common": ("SD within each group", "SD katrā grupā", "SD внутри каждой группы"),
    "planner.hint.difference": (
        "In the units of the measure, for example points. The sign does not matter.",
        "Mērvienībās, piemēram, punktos. Zīmei nav nozīmes.",
        "В единицах измерения, например в баллах. Знак не важен."),
    "planner.hint.sd": ("From an earlier study with the same measure and similar people.",
                        "No agrāka pētījuma ar to pašu mērījumu un līdzīgiem cilvēkiem.",
                        "Из прежнего исследования с тем же измерением и похожими людьми."),
    "planner.hint.sd.paired": (
        "The spread of the changes, not of the scores. Earlier studies often do not give it.",
        "Izmaiņu izkliede, nevis rādītāju. Agrāki pētījumi to bieži nenorāda.",
        "Разброс изменений, а не самих баллов. Прежние исследования часто его не приводят."),
    "planner.hint.d": ("The difference divided by the standard deviation. 0 means no difference.",
                       "Starpība, dalīta ar standartnovirzi. 0 nozīmē, ka starpības nav.",
                       "Разность, делённая на стандартное отклонение. 0 — разности нет."),
    "planner.hint.dz": ("The mean change divided by the SD of the changes.",
                        "Vidējā izmaiņa, dalīta ar izmaiņu SD.",
                        "Среднее изменение, делённое на SD изменений."),
    "planner.hint.r": ("Between −1 and 1; 0 means no straight relation.",
                       "No −1 līdz 1; 0 nozīmē, ka taisnas sakarības nav.",
                       "От −1 до 1; 0 — прямолинейной связи нет."),
    "planner.hint.r.paired": (
        "How strongly the first measurement goes with the second. The higher, the fewer people.",
        "Cik cieši pirmais mērījums saistīts ar otro. Jo ciešāk, jo mazāk cilvēku vajag.",
        "Насколько тесно первое измерение связано со вторым. Чем теснее, тем меньше людей нужно."),
    "planner.hint.f": ("The SD of the group means divided by the SD within the groups.",
                       "Grupu vidējo SD, dalīta ar SD grupās.",
                       "SD средних групп, делённое на SD внутри групп."),
    "planner.hint.percent": ("In per cent, from 0 to 100.", "Procentos, no 0 līdz 100.",
                             "В процентах, от 0 до 100."),
    "planner.hint.gained": (
        "Of all people. Those who answer the same twice do not count for the test.",
        "No visiem cilvēkiem. Tie, kas abas reizes atbild vienādi, testā nav svarīgi.",
        "От всех людей. Те, кто дважды отвечает одинаково, для критерия не важны."),
    # ----------------------------------------------------------- the settings
    "planner.settings": ("The test and the study", "Tests un pētījums", "Критерий и исследование"),
    "planner.settings.width": ("The interval and the study", "Intervāls un pētījums",
                               "Интервал и исследование"),
    "planner.field.alpha": ("Level of significance (α)", "Nozīmības līmenis (α)", "Уровень значимости (α)"),
    "planner.hint.alpha": (
        "The risk of finding an effect that is not there. With several primary tests divide it by their "
        "number.",
        "Risks atklāt efektu, kura nav. Ja primāro testu ir vairāki, daliet to ar testu skaitu.",
        "Риск найти эффект, которого нет. При нескольких основных проверках разделите его на их число."),
    "planner.field.power": ("Power, %", "Jauda, %", "Мощность, %"),
    "planner.hint.power": (
        "The chance of finding the effect if it is as large as assumed. 80 is common, not a law: with "
        "it one study in five misses the effect.",
        "Iespēja atklāt efektu, ja tas ir tik liels, kā pieņemts. 80 ir ierasts, nevis likums: tad viens "
        "pētījums no pieciem efektu palaiž garām.",
        "Шанс найти эффект, если он таков, как предположено. 80 — обычай, а не закон: при ней одно "
        "исследование из пяти эффект пропустит."),
    "planner.field.side": ("Hypothesis", "Hipotēze", "Гипотеза"),
    "planner.side.two-sided": ("two-sided", "divpusēja", "двусторонняя"),
    "planner.side.one-sided": ("one-sided, in the expected direction", "vienpusēja, sagaidāmajā virzienā",
                               "односторонняя, в ожидаемую сторону"),
    "planner.field.ratio": ("People in the second group for each one in the first",
                            "Cilvēki otrajā grupā uz katru pirmajā", "Людей во второй группе на одного в первой"),
    "planner.hint.ratio": ("1 means equal groups, which need the fewest people.",
                           "1 nozīmē vienādas grupas, un tām vajag vismazāk cilvēku.",
                           "1 — равные группы, им нужно меньше всего людей."),
    "planner.field.groups": ("Number of groups", "Grupu skaits", "Число групп"),
    "planner.field.test": ("Test", "Tests", "Критерий"),
    "planner.test.fisher": ("Fisher’s exact test", "Fišera eksaktais tests", "точный критерий Фишера"),
    "planner.test.z": ("z test (χ² without correction)", "z tests (χ² bez korekcijas)",
                       "z-критерий (χ² без поправки)"),
    "planner.field.dropout": ("People without usable data, %", "Cilvēki bez derīgiem datiem, %",
                              "Люди без пригодных данных, %"),
    "planner.hint.dropout": (
        "Those who will not answer, drop out or have to be left out. It raises the number to recruit, not "
        "the number to analyse.",
        "Tie, kas neatbildēs, atkritīs vai būs jāizslēdz. Tas palielina piesaistāmo, nevis analizējamo "
        "cilvēku skaitu.",
        "Те, кто не ответит, выбудет или будет исключён. Это повышает число набираемых, а не "
        "анализируемых людей."),
    "planner.field.level": ("Confidence level", "Ticamības līmenis", "Уровень доверия"),
    "planner.field.width": ("Widest acceptable distance to each side",
                            "Lielākais pieļaujamais attālums uz katru pusi",
                            "Наибольшее допустимое расстояние в каждую сторону"),
    "planner.hint.width": (
        "Half of the interval. With 2 an estimate of 10 gets an interval from about 8 to 12.",
        "Puse intervāla. Ja tas ir 2, novērtējumam 10 intervāls ir apmēram no 8 līdz 12.",
        "Половина интервала. При 2 оценка 10 получит интервал примерно от 8 до 12."),
    "planner.hint.width.percent": (
        "Half of the interval, in percentage points.", "Puse intervāla procentpunktos.",
        "Половина интервала в процентных пунктах."),
    "planner.hint.width.d": (
        "Half of the interval, in standard deviations.", "Puse intervāla standartnovirzēs.",
        "Половина интервала в стандартных отклонениях."),
    "planner.field.n": ("People you can analyse", "Cik cilvēku varēsiet analizēt",
                        "Сколько людей войдёт в анализ"),
    "planner.field.n.group": ("People to analyse in the first group", "Analizējamie cilvēki pirmajā grupā",
                              "Людей для анализа в первой группе"),
    "planner.field.n.groups": ("People to analyse in each group", "Analizējamie cilvēki katrā grupā",
                               "Людей для анализа в каждой группе"),
    "planner.calculate": ("Calculate", "Aprēķināt", "Рассчитать"),
    "planner.calculating": ("Calculating …", "Aprēķina …", "Расчёт…"),
    "planner.outdated": (
        "You changed something. The answer below belongs to the earlier values: calculate again.",
        "Jūs kaut ko mainījāt. Atbilde zemāk ir par agrākajām vērtībām: aprēķiniet vēlreiz.",
        "Вы что-то изменили. Ответ ниже относится к прежним значениям: рассчитайте снова."),
    "planner.waiting": (
        "The answer appears here. Fill in what you assume and press Calculate.",
        "Atbilde parādīsies šeit. Ierakstiet savus pieņēmumus un spiediet “Aprēķināt”.",
        "Ответ появится здесь. Введите свои предположения и нажмите «Рассчитать»."),
    # ------------------------------------------------------------ the problems
    "planner.problem.missing": ("Fill in this value.", "Ierakstiet šo vērtību.", "Введите это значение."),
    "planner.problem.number": ("This is not a number.", "Tas nav skaitlis.", "Это не число."),
    "planner.problem.range": ("Enter a value from {low} to {high}.", "Ierakstiet vērtību no {low} līdz {high}.",
                              "Введите значение от {low} до {high}."),
    "planner.problem.zero": ("With 0 there is no effect to look for.", "Ja tas ir 0, nav efekta, ko meklēt.",
                             "При 0 нет эффекта, который можно искать."),
    "planner.problem.same": ("Both values are the same: there is no effect to look for.",
                             "Abas vērtības ir vienādas: nav efekta, ko meklēt.",
                             "Значения одинаковы: нет эффекта, который можно искать."),
    "planner.problem.sum": ("Together the two shares are more than 100%.", "Kopā abas daļas pārsniedz 100%.",
                            "Вместе две доли больше 100%."),
    "planner.problem.means": ("{groups} groups need {groups} means; there are {given}.",
                              "Grupu skaits ir {groups}, bet vidējo – {given}.",
                              "Групп {groups}, а средних {given}."),
    "planner.problem.too_many": (
        "So small an effect needs more than {most} people in a group. The program does not plan that far.",
        "Tik mazam efektam vajag vairāk nekā {most} cilvēku grupā. Tik tālu programma neplāno.",
        "Такому малому эффекту нужно больше {most} человек в группе. Так далеко программа не планирует."),
    "planner.problem.too_many.fisher": (
        "Counting every table takes too long beyond {most} people in a group. Choose the z test: with so "
        "many people both give nearly the same.",
        "Vairāk nekā {most} cilvēkiem grupā visu tabulu skaitīšana aizņem pārāk ilgu laiku. Izvēlieties z "
        "testu: pie tik daudziem cilvēkiem abi dod gandrīz to pašu.",
        "Больше {most} человек в группе перебирать все таблицы слишком долго. Выберите z-критерий: при "
        "стольких людях оба дают почти одно и то же."),
    "planner.problem.calculation": (
        "For these values the calculation gives no reliable number.",
        "Šīm vērtībām aprēķins nedod uzticamu skaitli.",
        "Для этих значений расчёт не даёт надёжного числа."),
    "planner.problem.question": (
        "The program has no plan for precision for this design.",
        "Šādam plānojumam programma precizitāti neplāno.",
        "Для такого плана программа точность не планирует."),
    "planner.problem.other": ("Check this value.", "Pārbaudiet šo vērtību.", "Проверьте это значение."),
    # -------------------------------------------------------------- the answer
    "planner.answer": ("The answer", "Atbilde", "Ответ"),
    "planner.needed": ("People to analyse", "Analizējamo cilvēku skaits", "Людей для анализа"),
    "planner.recruit": ("People to recruit", "Piesaistāmo cilvēku skaits", "Набрать людей"),
    "planner.smallest": ("Smallest effect found with a power of {goal}%",
                         "Mazākais efekts, ko atklāj ar jaudu {goal}%",
                         "Наименьший эффект, который находится с мощностью {goal}%"),
    "planner.smallest.none": (
        "With so few people no effect of this kind reaches a power of {goal}%.",
        "Ar tik maz cilvēkiem neviens šāds efekts nesasniedz jaudu {goal}%.",
        "С таким малым числом людей никакой такой эффект не достигает мощности {goal}%."),
    "planner.people.one": ("{n}", "{n}", "{n}"),
    "planner.people.equal": ("{n} in each of {k} groups, {total} in all",
                             "{n} katrā no {k} grupām, kopā {total}",
                             "{n} в каждой из {k} групп, всего {total}"),
    "planner.people.two": ("{n} in the first group and {n2} in the second, {total} in all",
                           "{n} pirmajā grupā un {n2} otrajā, kopā {total}",
                           "{n} в первой группе и {n2} во второй, всего {total}"),
    "planner.found": (
        "Assumed: {effect}. If that is right, {test} at α = {alpha} finds it in {power}% of such studies.",
        "Pieņēmums: {effect}. Ja tas ir pareizs, {test} pie α = {alpha} šādu efektu atklāj {power}% "
        "pētījumu.",
        "Предположение: {effect}. Если оно верно, {test} при α = {alpha} находит такой эффект в {power}% "
        "исследований."),
    "planner.detects": (
        "With these people {test} at α = {alpha} finds an effect of this size in {goal}% of studies; "
        "smaller ones less often.",
        "Ar šiem cilvēkiem {test} pie α = {alpha} šāda lieluma efektu atklāj {goal}% pētījumu; mazākus "
        "retāk.",
        "С этими людьми {test} при α = {alpha} находит эффект такой величины в {goal}% исследований, "
        "меньшие — реже."),
    "planner.expected": (
        "Expected: {effect}. Such an effect would be found in {power}% of these studies.",
        "Sagaidāmais efekts: {effect}. To atklātu {power}% šādu pētījumu.",
        "Ожидаемый эффект: {effect}. Он нашёлся бы в {power}% таких исследований."),
    "planner.width.found": (
        "The {level}% confidence interval of {estimate} is then expected to reach {width} to each side.",
        "Tad sagaidāms, ka {level}% ticamības intervāls {estimate} sniegsies {width} uz katru pusi.",
        "Тогда ожидается, что {level}% доверительный интервал для {estimate} протянется на {width} в "
        "каждую сторону."),
    "planner.width.likely": (
        "The spread of a sample varies: in about {likely}% of studies the interval is no wider than you "
        "asked for.",
        "Izlases izkliede mainās: apmēram {likely}% pētījumu intervāls nav platāks, nekā prasījāt.",
        "Разброс выборки меняется: примерно в {likely}% исследований интервал не шире, чем вы просили."),
    "planner.recruit.why": (
        "More people are recruited than analysed, because {dropout}% are expected to give no usable data.",
        "Piesaista vairāk cilvēku, nekā analizē, jo sagaidāms, ka {dropout}% cilvēku nebūs derīgu datu.",
        "Набирают больше людей, чем анализируют: ожидается, что у {dropout}% не будет пригодных данных."),
    # ------------------------------------------------- effects, in a sentence
    "planner.effect.one_mean.raw": (
        "a difference of {difference} from the known value (SD {sd}, d = {size})",
        "starpība {difference} no zināmās vērtības (SD {sd}, d = {size})",
        "отличие на {difference} от известного значения (SD {sd}, d = {size})"),
    "planner.effect.one_mean.d": (
        "a difference of d = {size} from the known value", "starpība d = {size} no zināmās vērtības",
        "отличие d = {size} от известного значения"),
    "planner.effect.two_means.raw": (
        "a difference of {difference} between the means (SD {sd}, d = {size})",
        "vidējo starpība {difference} (SD {sd}, d = {size})",
        "разность средних {difference} (SD {sd}, d = {size})"),
    "planner.effect.two_means.sds": (
        "a difference of {difference} between the means (SD {sd} and {sd2}, d = {size})",
        "vidējo starpība {difference} (SD {sd} un {sd2}, d = {size})",
        "разность средних {difference} (SD {sd} и {sd2}, d = {size})"),
    "planner.effect.two_means.d": ("a difference of d = {size} between the means",
                                   "vidējo starpība d = {size}", "разность средних d = {size}"),
    "planner.effect.paired_means.raw": (
        "a mean change of {difference} (SD of the changes {unit}, dz = {size})",
        "vidējā izmaiņa {difference} (izmaiņu SD {unit}, dz = {size})",
        "среднее изменение на {difference} (SD изменений {unit}, dz = {size})"),
    "planner.effect.paired_means.d": ("a mean change of dz = {size}", "vidējā izmaiņa dz = {size}",
                                      "среднее изменение dz = {size}"),
    "planner.effect.correlation": ("a correlation of r = {size}", "korelācija r = {size}",
                                   "корреляция r = {size}"),
    "planner.effect.anova.means": (
        "differences between {k} groups with the means {means} (SD {sd}, f = {size})",
        "atšķirības starp {k} grupām ar vidējiem {means} (SD {sd}, f = {size})",
        "различия между {k} группами со средними {means} (SD {sd}, f = {size})"),
    "planner.effect.anova.f": (
        "differences between {k} groups of f = {size} (η² = {eta2})",
        "atšķirības starp {k} grupām f = {size} (η² = {eta2})",
        "различия между {k} группами f = {size} (η² = {eta2})"),
    "planner.effect.one_proportion": (
        "a share of {share}% against the known {reference}%", "daļa {share}% pret zināmajiem {reference}%",
        "доля {share}% против известной {reference}%"),
    "planner.effect.two_proportions": (
        "a difference between {share}% and {share2}%", "starpība starp {share}% un {share2}%",
        "разность между {share}% и {share2}%"),
    "planner.effect.paired_proportions": (
        "a change of the share when {gained}% change to “yes” and {lost}% to “no”",
        "daļas izmaiņa, ja {gained}% maina uz “jā” un {lost}% uz “nē”",
        "изменение доли, если {gained}% сменят ответ на «да», а {lost}% — на «нет»"),
    "planner.estimate.one_mean": ("the mean", "vidējam", "среднего"),
    "planner.estimate.two_means": ("the difference of the means", "vidējo starpībai", "разности средних"),
    "planner.estimate.paired_means": ("the mean change", "vidējai izmaiņai", "среднего изменения"),
    "planner.estimate.correlation": ("a correlation of r = {r}", "korelācijai r = {r}", "корреляции r = {r}"),
    "planner.estimate.one_proportion": ("a share of {share}%", "daļai {share}%", "доли {share}%"),
    "planner.estimate.two_proportions": (
        "the difference between {share}% and {share2}%", "starpībai starp {share}% un {share2}%",
        "разности между {share}% и {share2}%"),
    "planner.points": ("{width} percentage points", "{width} procentpunktus", "{width} п. п."),
    "planner.sds": ("{width} SD", "{width} SD", "{width} SD"),
    "planner.or_less": ("{value}% or less", "{value}% vai mazāk", "{value}% или меньше"),
    "planner.or_more": ("{value}% or more", "{value}% vai vairāk", "{value}% или больше"),
    "planner.against": ("{effect} (against {given}%)", "{effect} (pret {given}%)",
                        "{effect} (против {given}%)"),
    "planner.in_units": ("{effect} ({value} in the units of the measure)", "{effect} (mērvienībās {value})",
                         "{effect} (в единицах измерения {value})"),
    # ----------------------------------------------------- tests, in a sentence
    "planner.testname.one_mean": ("a {side} one-sample t test", "{side} vienas izlases t tests",
                                  "{side} одновыборочный t-критерий"),
    "planner.testname.two_means": ("a {side} Welch’s t test", "{side} Velča t tests",
                                   "{side} t-критерий Уэлча"),
    "planner.testname.paired_means": ("a {side} paired t test", "{side} pāru t tests",
                                      "{side} парный t-критерий"),
    "planner.testname.correlation": ("a {side} test of Pearson’s r", "{side} Pīrsona r tests",
                                     "{side} проверка r Пирсона"),
    "planner.testname.anova": ("one-way ANOVA", "vienfaktora ANOVA", "однофакторный ANOVA"),
    "planner.testname.one_proportion": ("a {side} exact binomial test", "{side} eksaktais binomiālais tests",
                                        "{side} точный биномиальный критерий"),
    "planner.testname.two_proportions.fisher": ("a {side} Fisher’s exact test",
                                                "{side} Fišera eksaktais tests",
                                                "{side} точный критерий Фишера"),
    "planner.testname.two_proportions.z": ("a {side} z test of two proportions", "{side} divu daļu z tests",
                                           "{side} z-критерий для двух долей"),
    "planner.testname.paired_proportions": ("a {side} exact McNemar test",
                                            "{side} eksaktais Maknemara tests",
                                            "{side} точный критерий Мак-Немара"),
    "planner.sided.two-sided": ("two-sided", "divpusējs", "двусторонний"),
    "planner.sided.one-sided": ("one-sided", "vienpusējs", "односторонний"),
    "planner.sided.two-sided.f": ("two-sided", "divpusējs", "двусторонняя"),
    "planner.sided.one-sided.f": ("one-sided", "vienpusējs", "односторонняя"),
    # --------------------------------------------------------- notes to an answer
    "planner.note.method.one_mean": (
        "Method: non-central t distribution; normally distributed values are assumed.",
        "Metode: necentrālais t sadalījums; pieņem normāli sadalītas vērtības.",
        "Метод: нецентральное распределение t; предполагаются нормально распределённые значения."),
    "planner.note.method.two_means": (
        "Method: non-central t distribution with the degrees of freedom of Welch’s test at the assumed "
        "spreads; normally distributed values are assumed.",
        "Metode: necentrālais t sadalījums ar Velča testa brīvības pakāpēm pie pieņemtajām izkliedēm; "
        "pieņem normāli sadalītas vērtības.",
        "Метод: нецентральное распределение t со степенями свободы критерия Уэлча при предположенных "
        "разбросах; предполагаются нормально распределённые значения."),
    "planner.note.method.paired_means": (
        "Method: non-central t distribution of the changes; normally distributed changes are assumed.",
        "Metode: izmaiņu necentrālais t sadalījums; pieņem normāli sadalītas izmaiņas.",
        "Метод: нецентральное распределение t для изменений; предполагаются нормально распределённые "
        "изменения."),
    "planner.note.method.correlation": (
        "Method: exact distribution of Pearson’s r in a bivariate normal population. For Spearman’s ρ "
        "the program calculates no sample size.",
        "Metode: precīzs Pīrsona r sadalījums divdimensiju normālā populācijā. Spīrmena ρ izlases "
        "lielumu programma nerēķina.",
        "Метод: точное распределение r Пирсона в двумерной нормальной популяции. Для ρ Спирмена объём "
        "выборки программа не рассчитывает."),
    "planner.note.method.anova": (
        "Method: non-central F distribution of the one-way ANOVA.",
        "Metode: vienfaktora ANOVA necentrālais F sadalījums.",
        "Метод: нецентральное распределение F однофакторного ANOVA."),
    "planner.note.method.one_proportion": (
        "Method: the exact binomial test on every possible sample.",
        "Metode: eksaktais binomiālais tests katrai iespējamai izlasei.",
        "Метод: точный биномиальный критерий на каждой возможной выборке."),
    "planner.note.method.two_proportions.fisher": (
        "Method: Fisher’s exact test on every possible table.",
        "Metode: Fišera eksaktais tests katrai iespējamai tabulai.",
        "Метод: точный критерий Фишера на каждой возможной таблице."),
    "planner.note.method.two_proportions.z": (
        "Method: normal approximation of the z test with the pooled share.",
        "Metode: z testa normālais tuvinājums ar apvienoto daļu.",
        "Метод: нормальное приближение z-критерия с объединённой долей."),
    "planner.note.method.paired_proportions": (
        "Method: McNemar’s exact test over every possible number of changes.",
        "Metode: Maknemara eksaktais tests katram iespējamam izmaiņu skaitam.",
        "Метод: точный критерий Мак-Немара для каждого возможного числа смен."),
    "planner.note.method.one_mean.width": (
        "Method: the t interval of the mean with the assumed SD.",
        "Metode: vidējā t intervāls ar pieņemto SD.",
        "Метод: t-интервал среднего с предположенным SD."),
    "planner.note.method.two_means.width": (
        "Method: Welch’s interval of the difference with the assumed SD.",
        "Metode: Velča starpības intervāls ar pieņemto SD.",
        "Метод: интервал разности по Уэлчу с предположенным SD."),
    "planner.note.method.paired_means.width": (
        "Method: the t interval of the mean change with the assumed SD of the changes.",
        "Metode: vidējās izmaiņas t intervāls ar pieņemto izmaiņu SD.",
        "Метод: t-интервал среднего изменения с предположенным SD изменений."),
    "planner.note.method.correlation.width": (
        "Method: Fisher’s z interval. It is not symmetrical; half of its whole length is meant.",
        "Metode: Fišera z intervāls. Tas nav simetrisks; domāta puse no visa tā garuma.",
        "Метод: интервал по z Фишера. Он не симметричен; имеется в виду половина всей его длины."),
    "planner.note.method.one_proportion.width": (
        "Method: Wilson’s interval at the expected percentage. 50% needs the most people.",
        "Metode: Vilsona intervāls pie sagaidāmā procenta. Visvairāk cilvēku vajag pie 50%.",
        "Метод: интервал Уилсона при ожидаемом проценте. Больше всего людей нужно при 50%."),
    "planner.note.method.two_proportions.width": (
        "Method: Newcombe’s interval at the expected percentages.",
        "Metode: Ņūkomba intervāls pie sagaidāmajiem procentiem.",
        "Метод: интервал Ньюкомба при ожидаемых процентах."),
    "planner.note.steps": (
        "With an exact test the power goes up and down a little as people are added. This is the size "
        "from which on it stays at the goal.",
        "Eksaktam testam, pievienojot cilvēkus, jauda nedaudz svārstās. Šis ir lielums, no kura tā paliek "
        "pie mērķa.",
        "У точного критерия мощность при добавлении людей немного колеблется. Это объём, начиная с "
        "которого она держится на цели."),
    "planner.note.one_sided": (
        "A one-sided test finds nothing in the other direction, however large it is. It has to be chosen "
        "with the hypothesis, before the data.",
        "Vienpusējs tests otrā virzienā neatklāj neko, lai cik liels tas būtu. Tas jāizvēlas kopā ar "
        "hipotēzi, pirms datiem.",
        "Односторонний критерий в другую сторону не находит ничего, как бы велико оно ни было. Его "
        "выбирают вместе с гипотезой, до данных."),
    "planner.note.spreads": (
        "The two spreads differ. d uses the root of their mean variance.",
        "Abas izkliedes atšķiras. d izmanto kvadrātsakni no vidējās dispersijas.",
        "Разбросы различаются. d использует корень из средней дисперсии."),
    "planner.note.anova_equal": (
        "Equal groups and equal spreads are assumed. This is the power of the overall test; comparisons "
        "between single groups need more people.",
        "Pieņem vienādas grupas un vienādu izkliedi. Tā ir kopējā testa jauda; atsevišķu grupu "
        "salīdzinājumiem vajag vairāk cilvēku.",
        "Предполагаются равные группы и одинаковый разброс. Это мощность общего критерия; сравнениям "
        "отдельных групп нужно больше людей."),
    "planner.note.z_small": (
        "Fewer than 5 people are expected in one of the cells: the z test is a poor approximation here. "
        "Choose Fisher’s exact test.",
        "Vienā šūnā sagaidāmi mazāk nekā 5 cilvēki: z tests šeit ir slikts tuvinājums. Izvēlieties Fišera "
        "eksakto testu.",
        "В одной из ячеек ожидается меньше 5 человек: z-критерий здесь плохое приближение. Выберите "
        "точный критерий Фишера."),
    "planner.note.width_spread": (
        "The width of the interval depends on the spread of your sample, which is not known yet.",
        "Intervāla platums ir atkarīgs no jūsu izlases izkliedes, kas vēl nav zināma.",
        "Ширина интервала зависит от разброса вашей выборки, который ещё не известен."),
    "planner.note.tiny": (
        "With so few people assumptions cannot be checked, and one unusual person can decide the result.",
        "Ar tik maz cilvēkiem pieņēmumus nevar pārbaudīt, un rezultātu var izšķirt viens neparasts cilvēks.",
        "При столь малом числе людей допущения нельзя проверить, и результат может решить один необычный "
        "человек."),
    "planner.note.no_dropout": (
        "No loss of people is planned for. In most studies some answers are missing.",
        "Cilvēku atbirums nav ieplānots. Lielākajā daļā pētījumu dažu atbilžu trūkst.",
        "Потери людей не запланированы. В большинстве исследований часть ответов отсутствует."),
    "planner.promise": (
        "This is no promise. The number is as good as the assumptions, and it makes neither a result "
        "significant nor a study good.",
        "Tas nav solījums. Skaitlis ir tik labs, cik labi ir pieņēmumi, un tas nepadara ne rezultātu "
        "nozīmīgu, ne pētījumu labu.",
        "Это не обещание. Число настолько хорошо, насколько хороши предположения, и не делает ни "
        "результат значимым, ни исследование хорошим."),
    "planner.after": (
        "After the study do not calculate the power from the effect you found: it only repeats p. Report "
        "the confidence interval.",
        "Pēc pētījuma nerēķiniet jaudu no atrastā efekta: tā tikai atkārto p. Norādiet ticamības "
        "intervālu.",
        "После исследования не рассчитывайте мощность по найденному эффекту: она лишь повторяет p. "
        "Приводите доверительный интервал."),
    # --------------------------------------------------------- if it is smaller
    "planner.whatif": ("If the true effect is smaller", "Ja patiesais efekts ir mazāks",
                       "Если истинный эффект меньше"),
    "planner.whatif.effect": ("True effect", "Patiesais efekts", "Истинный эффект"),
    "planner.whatif.power": ("Power with the people planned, %", "Jauda ar plānotajiem cilvēkiem, %",
                             "Мощность с запланированными людьми, %"),
    "planner.whatif.people": ("People needed in all", "Vajadzīgais cilvēku skaits kopā",
                              "Нужно людей всего"),
    "planner.chart.x": ("People to analyse, in all", "Analizējamo cilvēku skaits kopā",
                        "Людей для анализа, всего"),
    "planner.chart.y": ("Power, %", "Jauda, %", "Мощность, %"),
    "planner.chart.goal": ("Goal", "Mērķis", "Цель"),
    "planner.chart.here": ("Planned", "Plānots", "План"),
    "planner.chart.title": ("Power by the number of people", "Jauda atkarībā no cilvēku skaita",
                            "Мощность в зависимости от числа людей"),
    "planner.chart.note": (
        "The point is the plan. The other lines are for effects that are 20% and 40% smaller than assumed.",
        "Punkts ir plāns. Pārējās līnijas ir par efektiem, kas par 20% un 40% mazāki, nekā pieņemts.",
        "Точка — план. Остальные линии — для эффектов на 20% и 40% меньше предположенного."),
    "planner.chart.alt": (
        "Power by the number of people for {count} effects. For the assumed effect, {effect}, {total} "
        "people give {power}%.",
        "Jauda atkarībā no cilvēku skaita {count} efektiem. Pieņemtajam efektam – {effect} – {total} "
        "cilvēki dod {power}%.",
        "Мощность в зависимости от числа людей для {count} эффектов. Для предположенного эффекта — "
        "{effect} — {total} человек дают {power}%."),
    # ------------------------------------------------- a minimum of a programme
    "planner.minimum": ("A minimum of your requirements", "Jūsu prasību minimums", "Минимум ваших требований"),
    "planner.minimum.group": ("{name} asks for at least {n} people in each group.",
                              "{name} prasa vismaz {n} cilvēkus katrā grupā.",
                              "{name} требует не меньше {n} человек в каждой группе."),
    "planner.minimum.pairs": ("{name} asks for at least {n} people for a correlation.",
                              "{name} korelācijai prasa vismaz {n} cilvēkus.",
                              "{name} требует для корреляции не меньше {n} человек."),
    "planner.minimum.whole": ("{name} asks for at least {n} people in the whole sample.",
                              "{name} prasa vismaz {n} cilvēkus visā izlasē.",
                              "{name} требует не меньше {n} человек во всей выборке."),
    "planner.minimum.body": (
        "This is a rule, not a calculation: it knows nothing of the effect you look for. The calculation "
        "knows nothing of the rule. Neither replaces the other; you decide and say why.",
        "Tas ir noteikums, nevis aprēķins: par efektu, ko meklējat, tas neko nezina. Aprēķins neko nezina "
        "par noteikumu. Viens otru neaizstāj; lēmums un tā pamatojums ir jūsu.",
        "Это правило, а не расчёт: об искомом эффекте оно ничего не знает. Расчёт ничего не знает о "
        "правиле. Одно не заменяет другого; решаете и объясняете вы."),
    # ---------------------------------------------------------------- the record
    "planner.record": ("Your decision", "Jūsu lēmums", "Ваше решение"),
    "planner.record.body": (
        "A plan is only worth something with its reasons. They are saved with the numbers and can go "
        "into the report.",
        "Plāns ir kaut ko vērts tikai kopā ar pamatojumu. To saglabā kopā ar skaitļiem, un to var iekļaut "
        "atskaitē.",
        "План чего-то стоит только вместе с обоснованием. Оно сохраняется вместе с числами и может войти "
        "в отчёт."),
    "planner.source": ("The assumption comes from", "Pieņēmuma avots ir", "Предположение взято из"),
    "planner.source.study": ("earlier studies or a review", "agrāki pētījumi vai pārskats",
                             "прежних исследований или обзора"),
    "planner.source.smallest": ("the smallest effect that would matter", "mazākais efekts, kas būtu svarīgs",
                                "наименьшего эффекта, который был бы важен"),
    "planner.source.pilot": ("a pilot study", "izmēģinājuma pētījums", "пробного исследования"),
    "planner.source.convention": ("a convention, such as Cohen’s words",
                                  "vispārpieņemta vērtība, piemēram, Koena vārdi",
                                  "общепринятой величины, например слов Коэна"),
    "planner.source.other": ("something else", "cits avots", "другого источника"),
    "planner.source.text": ("Which one, and why it fits your study", "Kurš tieši un kāpēc tas der jūsu pētījumam",
                            "Какого именно и почему он подходит вашему исследованию"),
    "planner.source.note.study": (
        "Published effects tend to be too large, because small ones are published less often. Many "
        "researchers plan with a smaller effect than the one they read.",
        "Publicētie efekti mēdz būt par lielu, jo mazus publicē retāk. Daudzi pētnieki plāno ar mazāku "
        "efektu, nekā izlasījuši.",
        "Опубликованные эффекты обычно завышены: малые публикуют реже. Многие исследователи планируют с "
        "меньшим эффектом, чем прочитали."),
    "planner.source.note.pilot": (
        "The effect of a small pilot study is very uncertain. It serves to test the procedure and to "
        "estimate the spread, hardly to estimate the effect.",
        "Neliela izmēģinājuma pētījuma efekts ir ļoti nedrošs. Tas noder norises pārbaudei un izkliedes "
        "novērtēšanai, bet maz efekta novērtēšanai.",
        "Эффект малого пробного исследования очень ненадёжен. Оно годится, чтобы проверить процедуру и "
        "оценить разброс, но вряд ли — чтобы оценить эффект."),
    "planner.source.note.convention": (
        "A conventional value knows nothing of your question. Say why it would matter here.",
        "Vispārpieņemta vērtība par jūsu jautājumu neko nezina. Pasakiet, kāpēc tā šeit būtu svarīga.",
        "Общепринятая величина ничего не знает о вашем вопросе. Скажите, почему она важна здесь."),
    "planner.decided": ("People you plan to recruit, in all", "Cik cilvēku kopā plānojat piesaistīt",
                        "Сколько людей всего вы планируете набрать"),
    "planner.reason": ("Why this number", "Kāpēc šis skaitlis", "Почему это число"),
    "planner.reason.hint": (
        "For example: the calculated number, or fewer because only so many can be reached.",
        "Piemēram: aprēķinātais skaits vai mazāk, jo vairāk nevar sasniegt.",
        "Например: рассчитанное число или меньше, потому что больше не набрать."),
    "planner.hypothesis": ("Belongs to", "Attiecas uz", "Относится к"),
    "planner.hypothesis.none": ("the study as a whole", "pētījumu kopumā", "исследованию в целом"),
    "planner.save": ("Save to the project", "Saglabāt projektā", "Сохранить в проекте"),
    "planner.word": ("Word file", "Word fails", "Файл Word"),
    "planner.word.title": ("Save the sample plan as a Word file", "Saglabāt izlases plānu kā Word failu",
                           "Сохранить план выборки как файл Word"),
    "planner.word.saved": ("Saved: {path}", "Saglabāts: {path}", "Сохранено: {path}"),
    "planner.no_project": (
        "Without a project the plan can be saved as a Word file. Open or create a project to keep it "
        "with the study.",
        "Bez projekta plānu var saglabāt kā Word failu. Lai to glabātu kopā ar pētījumu, atveriet vai "
        "izveidojiet projektu.",
        "Без проекта план можно сохранить как файл Word. Чтобы хранить его вместе с исследованием, "
        "откройте или создайте проект."),
    "planner.saved": ("The plan was saved to the project.", "Plāns saglabāts projektā.",
                      "План сохранён в проекте."),
    "planner.need_reason": (
        "Say where the assumption comes from and why you chose this number of people.",
        "Norādiet, no kurienes ir pieņēmums un kāpēc izvēlējāties šādu cilvēku skaitu.",
        "Укажите, откуда предположение и почему вы выбрали такое число людей."),
    "planner.records": ("Sample size", "Izlases lielums", "Объём выборки"),
    "planner.records.none": (
        "No sample size is planned yet. It is decided before the data are collected.",
        "Izlases lielums vēl nav plānots. Par to izlemj, pirms vāc datus.",
        "Объём выборки ещё не запланирован. Его определяют до сбора данных."),
    "planner.records.line": ("Planned: {people} people. {design}", "Plānots cilvēku skaits: {people}. {design}",
                             "Запланировано людей: {people}. {design}"),
    "planner.records.open": ("Open", "Atvērt", "Открыть"),
    "planner.records.withdraw": ("Withdraw", "Atsaukt", "Отозвать"),
    "planner.records.withdraw.hint": (
        "The plan leaves the report. The history of the project keeps it.",
        "Plāns vairs nebūs atskaitē. Projekta vēsturē tas paliks.",
        "План уйдёт из отчёта. В истории проекта он останется."),
    "planner.record.late": (
        "Saved when the project already had results of tests ({count}). It is no plan from before the "
        "study, and the report says so.",
        "Saglabāts, kad projektā jau bija testu rezultāti ({count}). Tas nav plāns no laika pirms "
        "pētījuma, un atskaite to pasaka.",
        "Сохранено, когда в проекте уже были результаты проверок ({count}). Это не план до "
        "исследования, и отчёт об этом говорит."),
    # ------------------------------------------- the check of the plan (H-N-PLANNED)
    "check.fewer_people": (
        "{n} people were analysed, {goal} were planned. An effect as large as the assumed one was "
        "less likely to be found than intended; the interval shows what stays possible.",
        "Analizēts mazāk cilvēku, nekā plānots: {n}, nevis {goal}. Tik lielu efektu, kāds pieņemts, "
        "atklāt bija mazāk iespējams, nekā iecerēts; intervāls parāda, kas paliek iespējams.",
        "Проанализировано меньше людей, чем планировалось: {n} вместо {goal}. Эффект предположенной "
        "величины было найти менее вероятно, чем задумано; что остаётся возможным, показывает "
        "интервал."),
    "check.people_reached": (
        "At least as many people were analysed as planned ({n}, planned {goal}).",
        "Analizēts ne mazāk cilvēku, kā plānots ({n}, plānots {goal}).",
        "Проанализировано не меньше людей, чем планировалось ({n}, план {goal})."),
    # ---------------------------------------------------------------- the report
    "planner.report": ("Sample size", "Izlases lielums", "Объём выборки"),
    "planner.report.when": ("Planned on {date}, before any test in the project.",
                            "Plānots {date}, pirms projektā bija kāds tests.",
                            "Запланировано {date}, до каких-либо проверок в проекте."),
    "planner.report.date": ("Calculated on {date}.", "Aprēķināts {date}.", "Рассчитано {date}."),
    "planner.report.assumptions": ("Assumptions of the calculation", "Aprēķina pieņēmumi",
                                   "Предположения расчёта"),
    "planner.report.late": (
        "Calculated on {date}, when the project already had {count} results of tests. It is not a plan "
        "made before the study.",
        "Aprēķināts {date}, kad projektā jau bija testu rezultāti ({count}). Tas nav plāns, kas izstrādāts "
        "pirms pētījuma.",
        "Рассчитано {date}, когда в проекте уже были результаты проверок ({count}). Это не план, "
        "составленный до исследования."),
    "planner.report.hypothesis": ("For H{number}.", "Hipotēzei H{number}.", "Для H{number}."),
    "planner.report.source": ("The assumption comes from {source}: {text}", "Pieņēmuma avots: {source}. {text}",
                              "Предположение взято из {source}. {text}"),
    "planner.report.decided": ("Planned to recruit: {people} people. Reason: {reason}",
                               "Plānots piesaistīt cilvēkus: {people}. Pamatojums: {reason}",
                               "Планировалось набрать людей: {people}. Обоснование: {reason}"),
    "planner.report.assumption": ("Assumption", "Pieņēmums", "Предположение"),
    "planner.report.value": ("Value", "Vērtība", "Значение"),
    "planner.report.software": ("Calculated with {program} {version}; SciPy {scipy}.",
                                "Aprēķināts ar {program} {version}; SciPy {scipy}.",
                                "Рассчитано в {program} {version}; SciPy {scipy}."),
}


def say(language: str, key: str, **values) -> str:
    row = TEXTS[key]
    text = row[LANGS.index(language) if language in LANGS else 0]
    return text.format(**values) if values else text


# ============================================================== numbers in a sentence
def plain(value: float, digits: int = 6) -> str:
    """A number as it was typed: 5, 0.5, 12.25."""
    return f"{float(value):.{digits}g}" if abs(value) < 1e15 else f"{value:g}"


def apa(value: float, digits: int = 2) -> str:
    """A number that cannot exceed 1 (r, η², α): .30"""
    text = f"{value:.{digits}f}"
    return text.replace("0.", ".", 1) if abs(value) < 1 else text


def _alpha(value: float) -> str:
    return apa(value, max(2, len(f"{value:.6f}".rstrip("0").split(".")[1])))


def percent(value: float) -> str:
    """A share as per cent, never 100 when it is not."""
    shown = 100 * value
    return f"{math.floor(shown * 10) / 10:.1f}" if shown < 100 else "100"


def size_text(name: str, value: float) -> str:
    return apa(value) if name == "r" else f"{value:.2f}" if value >= 0.095 else f"{value:.3f}"


# ============================================================== an answer in words
def side_word(language: str, a: sp.Assumptions) -> str:
    # In Russian a check (проверка) is feminine, a criterion masculine.
    return say(language, f"planner.sided.{a.side}" + (".f" if a.design == "correlation" else ""))


def test_name(language: str, a: sp.Assumptions) -> str:
    key = f"planner.testname.{a.design}" + (f".{a.test}" if a.design == "two_proportions" else "")
    return say(language, key, side=side_word(language, a))


def effect_text(language: str, a: sp.Assumptions, e: sp.Effect) -> str:
    """The assumed effect as a part of a sentence."""
    v = a.values
    known = {"size": size_text(e.name, e.size), "k": a.groups,
             "unit": plain(e.unit, 4) if e.unit else "", **{k: plain(abs(float(v[k])) if k == "difference"
             else float(v[k])) for k in ("difference", "sd", "sd2", "reference", "share", "share2",
                                         "gained", "lost") if v.get(k) not in (None, "")}}
    if a.design == "two_means":
        way = "d" if a.way == "d" else "sds" if e.spreads[0] != e.spreads[1] else "raw"
    elif a.design == "anova":
        way = "means" if a.way == "means" else "f"
        known["eta2"] = apa(e.size ** 2 / (1 + e.size ** 2))
        known["means"] = "; ".join(plain(m) for m in v.get("means") or ())
    elif a.design == "paired_means":
        way = "d" if a.way == "d" else "raw"
    else:
        way = a.way if a.design == "one_mean" else ""
    return say(language, f"planner.effect.{a.design}" + (f".{way}" if way else ""), **known)


def short_effect(a: sp.Assumptions, e: sp.Effect) -> str:
    """The effect in a table or beside a line: d = 0.40, 60% / 72%."""
    if e.name == "share":
        return " / ".join(f"{plain(round(100 * p, 1))}%" for p in e.shares)
    symbol = f"{e.name} = {size_text(e.name, e.size)}"
    return f"{plain(e.size * e.unit, 3)} ({symbol})" if e.unit and a.design != "anova" else symbol


def people_text(language: str, a: sp.Assumptions, groups) -> str:
    groups = tuple(groups)
    if len(groups) == 1:
        return say(language, "planner.people.one", n=groups[0])
    if len(set(groups)) == 1:
        return say(language, "planner.people.equal", n=groups[0], k=len(groups), total=sum(groups))
    return say(language, "planner.people.two", n=groups[0], n2=groups[1], total=sum(groups))


def headline(language: str, p: sp.Planning) -> list[tuple[str, str]]:
    """(label, value) of what the question asked for, the most important first."""
    a = p.assumptions
    lines = []
    if a.question == "detect":
        label = say(language, "planner.smallest", goal=plain(100 * a.power))
        lines.append((label, smallest(language, p)))
    lines.append((say(language, "planner.needed"), people_text(language, a, p.groups)))
    if a.dropout:
        lines.append((say(language, "planner.recruit"), people_text(language, a, p.recruit)))
    return lines


def smallest(language: str, p: sp.Planning) -> str:
    a, found = p.assumptions, p.detect
    none = say(language, "planner.smallest.none", goal=plain(100 * a.power))
    if a.design == "paired_proportions":
        if "difference" not in found:
            return none
        gained = (found["changing"] + found["difference"]) / 2
        return effect_text(language, sp.Assumptions(a.design, values={
            "gained": round(100 * gained, 1), "lost": round(100 * (found["changing"] - gained), 1)}),
            sp.Effect("share", found["difference"]))
    if "given" in found:
        ends = [say(language, "planner.or_less", value=_down(100 * found["below"]))] \
            if "below" in found else []
        ends += [say(language, "planner.or_more", value=_up(100 * found["above"]))] \
            if "above" in found else []
        return say(language, "planner.against", effect=", ".join(ends),
                   given=plain(100 * found["given"])) if ends else none
    if not found:
        return none
    (name, value), = found.items()
    unit = _unit(a)
    shown = f"{name} = {_up(value, 2) if name != 'r' else apa(math.ceil(value * 100 - 1e-9) / 100)}"
    if name == "f":
        return f"{shown} (η² = {apa(value ** 2 / (1 + value ** 2))})"
    return say(language, "planner.in_units", effect=shown, value=plain(value * unit, 3)) if unit else shown


def _unit(a: sp.Assumptions) -> float | None:
    """The spread that turns d into the units of the measure, when it is given."""
    if a.design not in ("one_mean", "two_means", "paired_means") or a.way == "d":
        return None
    try:
        return sp._width_effect(a).unit
    except sp.Problem:
        return None


def _up(value: float, digits: int = 1) -> str:
    return f"{math.ceil(value * 10 ** digits - 1e-9) / 10 ** digits:.{digits}f}"


def _down(value: float, digits: int = 1) -> str:
    return f"{math.floor(value * 10 ** digits + 1e-9) / 10 ** digits:.{digits}f}"


def explanation(language: str, p: sp.Planning) -> list[str]:
    """What the numbers mean, one sentence each."""
    a = p.assumptions
    said = []
    if a.question == "width":
        v = a.values
        estimate = say(language, f"planner.estimate.{a.design}", r=apa(abs(float(v.get("r") or 0))),
                       share=plain(float(v.get("share") or 0)), share2=plain(float(v.get("share2") or 0)))
        width = size_text("r", p.width) if a.design == "correlation" else plain(p.width, 3)
        if a.design in ("one_proportion", "two_proportions"):
            width = say(language, "planner.points", width=width)
        elif a.way == "d":
            width = say(language, "planner.sds", width=width)
        said.append(say(language, "planner.width.found", level=plain(100 * a.level), estimate=estimate,
                        width=width))
        if p.likely is not None:
            said.append(say(language, "planner.width.likely", likely=f"{100 * p.likely:.0f}"))
    else:
        common = {"test": test_name(language, a), "alpha": _alpha(a.alpha)}
        if a.question == "size":
            said.append(say(language, "planner.found", effect=effect_text(language, a, p.effect),
                            power=percent(p.power), **common))
        else:
            if p.detect and set(p.detect) - {"given", "changing"}:
                said.append(say(language, "planner.detects", goal=plain(100 * a.power), **common))
            if p.effect is not None and p.power is not None:
                said.append(say(language, "planner.expected", effect=effect_text(language, a, p.effect),
                                power=percent(p.power)))
    if a.dropout:
        said.append(say(language, "planner.recruit.why", dropout=plain(a.dropout)))
    return said


def remarks(language: str, p: sp.Planning) -> list[str]:
    """The method and what limits the answer."""
    return [say(language, f"planner.note.{key}") for key in p.notes] + [say(language, "planner.promise")]


def table(language: str, p: sp.Planning) -> tuple[tuple[str, ...], tuple[tuple[str, ...], ...]]:
    """(heads, rows): the power and the people needed when the effect is smaller."""
    rows = []
    for effect, power, needed in sp.what_if(p):
        total = "—" if needed is None else str(sum(sp._sizes(p.assumptions, needed)))
        rows.append((short_effect(p.assumptions, effect), percent(power), total))
    return tuple(say(language, f"planner.whatif.{key}") for key in ("effect", "power", "people")), \
        tuple(rows)


# ============================================================== the assumptions as a table
def field_key(a: sp.Assumptions, name: str) -> str:
    """The label of a field, which depends on the design."""
    special = {("two_proportions", "share"): "share.first", ("anova", "sd"): "sd.common"}
    if a.design == "paired_means":
        special = {("paired_means", "sd"): "sd.before" if a.way == "sds" else "sd.paired",
                   ("paired_means", "sd2"): "sd2.after", ("paired_means", "r"): "r.paired"}
    return "planner.field." + special.get((a.design, name), name)


def problem_text(language: str, problem: sp.Problem, a: sp.Assumptions | None = None) -> str:
    key = f"planner.problem.{problem.key}"
    if problem.key == "too_many" and a is not None and a.design == "two_proportions" and a.test == "fisher":
        key += ".fisher"
    if key not in TEXTS:
        key = "planner.problem.other"
    return say(language, key, **{k: plain(v) if isinstance(v, (int, float)) else v
                                 for k, v in problem.values.items()})


def assumptions_table(language: str, a: sp.Assumptions) -> tuple[tuple[str, str], ...]:
    """Every value that the answer rests on, as (name, value)."""
    rows = [(say(language, "planner.question"), say(language, f"planner.question.{a.question}")),
            (say(language, "planner.design"), say(language, f"planner.design.{a.design}"))]
    for name in sp.FIELDS[a.design, a.way]:
        value = a.values.get(name)
        if value in (None, "") or a.question == "width" and name in ("difference", "d", "reference"):
            continue
        rows.append((say(language, field_key(a, name)), "; ".join(plain(m) for m in value)
                     if name == "means" else plain(value)))
    if a.design == "anova":
        rows.append((say(language, "planner.field.groups"), str(a.groups)))
    if a.design in ("two_means", "two_proportions"):
        rows.append((say(language, "planner.field.ratio"), plain(a.ratio)))
    if a.question == "width":
        rows += [(say(language, "planner.field.level"), f"{plain(100 * a.level)}%"),
                 (say(language, "planner.field.width"), plain(a.width))]
    else:
        if a.design == "two_proportions":
            rows.append((say(language, "planner.field.test"), say(language, f"planner.test.{a.test}")))
        if a.design != "anova":
            rows.append((say(language, "planner.field.side"), say(language, f"planner.side.{a.side}")))
        rows += [(say(language, "planner.field.alpha"), _alpha(a.alpha)),
                 (say(language, "planner.field.power"), plain(100 * a.power))]
        if a.question == "detect":
            key = "n" if a.design not in ("two_means", "two_proportions", "anova") else \
                "n.groups" if a.design == "anova" or a.ratio == 1 else "n.group"
            rows.append((say(language, f"planner.field.{key}"), str(a.n)))
    rows.append((say(language, "planner.field.dropout"), plain(a.dropout)))
    return tuple(rows)
