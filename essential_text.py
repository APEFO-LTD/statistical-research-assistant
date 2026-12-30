"""What the pages say of the essential methods (docs D55), in English, Latvian
and Russian: ``TEXTS`` by key and ``LABELS`` for the names of the registry
(``workspace_methods``), which are English there. ``workspace_text`` takes both
into its tables. The sentences of the results are in ``essential_phrases``.

LV/RU drafts: they need a native review before a release.
"""

from __future__ import annotations

TEXTS: dict[str, tuple[str, str, str]] = {
    "sample.workshop": ("Before and after a workshop", "Pirms un pēc semināra",
                        "До и после семинара"),
    # ------------------------------------------------------------ the question
    "goal.known": ("Compare with a known value", "Salīdzināt ar zināmu vērtību",
                   "Сравнить с известным значением"),
    "goal.known.body": (
        "Does one sample differ from a norm, a percentage or a distribution that you expect?",
        "Vai izlase atšķiras no normas, procenta vai sadalījuma, ko sagaidāt?",
        "Отличается ли выборка от нормы, процента или распределения, которое вы ожидаете?"),
    "fam.one_sample": ("One sample and a known value", "Viena izlase un zināma vērtība",
                       "Одна выборка и известное значение"),
    "hyp.draft.h1.known": (
        "For example: ‹the mean, percentage or distribution› differs from ‹the known value›.",
        "Piemēram: ‹vidējais, procents vai sadalījums› atšķiras no ‹zināmās vērtības›.",
        "Например: ‹среднее, процент или распределение› отличается от ‹известного значения›."),
    "hyp.draft.h0.known": (
        "The population has the known value.", "Populācijā ir zināmā vērtība.",
        "В популяции — известное значение."),
    "role.controls": ("Control variables, held constant", "Kontroles mainīgie, turēti nemainīgi",
                      "Контрольные переменные, удерживаются постоянными"),
    "role.hold_constant": (
        "Hold constant (optional): control variables",
        "Turēt nemainīgus (pēc izvēles): kontroles mainīgie",
        "Удерживать постоянными (необязательно): контрольные переменные"),
    "vars.role.controls": ("a control variable", "kontroles mainīgais", "контрольная переменная"),
    # ------------------------------------------------------------ why this method
    "why.one_sample_t": (
        "{name} is quantitative: the t test compares its mean with your value and gives the interval "
        "of the difference.",
        "{name} ir kvantitatīvs: t tests salīdzina tā vidējo ar jūsu vērtību un dod starpības "
        "intervālu.",
        "{name} — количественная: t-критерий сравнивает её среднее с вашим значением и даёт интервал "
        "разности."),
    "why.sign": (
        "{name} is ordinal: the sign test needs no more than the order and asks about the median.",
        "{name} ir ordināls: zīmju testam pietiek ar secību, un tas jautā par mediānu.",
        "{name} — порядковая: критерию знаков достаточно порядка, и он спрашивает о медиане."),
    "why.one_proportion": (
        "{name} has two categories: the percentage of one of them gets its interval and, if you name "
        "a percentage, a test against it.",
        "{name} ir divas kategorijas: vienas kategorijas procents iegūst intervālu un, ja norādāt "
        "procentu, testu pret to.",
        "У {name} две категории: процент одной из них получает интервал и, если вы укажете процент, "
        "проверку относительно него."),
    "why.goodness_of_fit": (
        "{name} has {count} categories: their counts are compared with the distribution that you "
        "expect.",
        "{name} kategoriju skaits ir {count}: to biežumi tiek salīdzināti ar sadalījumu, ko "
        "sagaidāt.",
        "У {name} категорий: {count}; их частоты сравниваются с распределением, которое вы ожидаете."),
    "why.mcnemar": (
        "The same people gave one of two answers twice. Only those whose answer changed tell about "
        "a change, so an ordinary χ² test would be wrong.",
        "Tie paši cilvēki divreiz deva vienu no divām atbildēm. Par izmaiņām saka tikai tie, kuru "
        "atbilde mainījās, tāpēc parastais χ² tests būtu nepareizs.",
        "Одни и те же люди дважды дали один из двух ответов. Об изменении говорят только те, у кого "
        "ответ изменился, поэтому обычный критерий χ² был бы ошибкой."),
    "why.partial": (
        "The relation is estimated for people who are alike in: {controls}.",
        "Sakarība tiek novērtēta cilvēkiem, kuriem ir vienādi: {controls}.",
        "Связь оценивается для людей с одинаковыми значениями: {controls}."),
    "alt.one_sample_wilcoxon": (
        "Ranks the distances from the value: less sensitive to outliers. It assumes a symmetric "
        "distribution and equal steps of the scale.",
        "Ranžē attālumus līdz vērtībai: mazāk jutīgs pret izlēcējiem. Tas pieņem simetrisku "
        "sadalījumu un vienādus skalas soļus.",
        "Ранжирует расстояния до значения: менее чувствителен к выбросам. Предполагает симметричное "
        "распределение и равные шаги шкалы."),
    "alt.sign": (
        "Asks about the median and needs only the order; it finds a difference less easily.",
        "Jautā par mediānu, un tam pietiek ar secību; atšķirību tas atrod grūtāk.",
        "Спрашивает о медиане, и ему достаточно порядка; различие он находит труднее."),
    "alt.goodness_of_fit": (
        "Compares all categories with a distribution that you expect.",
        "Salīdzina visas kategorijas ar sadalījumu, ko sagaidāt.",
        "Сравнивает все категории с распределением, которое вы ожидаете."),
    "alt.one_proportion": (
        "Only one category: its percentage with an interval.",
        "Tikai viena kategorija: tās procents ar intervālu.",
        "Только одна категория: её процент с интервалом."),
    "alt.two_proportions": (
        "One category in two groups: the difference in percentage points with its interval.",
        "Viena kategorija divās grupās: starpība procentpunktos ar intervālu.",
        "Одна категория в двух группах: разность в процентных пунктах с интервалом."),
    "alt.partial_spearman": (
        "The same with ranks: for relations that only rise or only fall, and with outliers.",
        "Tas pats ar rangiem: sakarībām, kas tikai pieaug vai tikai samazinās, un ja ir izlēcēji.",
        "То же с рангами: для связей, которые только растут или только убывают, и при выбросах."),
    # ------------------------------------------------------ what is still to give
    "block.control_nominal": (
        "{name} is nominal with more than two categories. A control variable is quantitative, "
        "ordinal or coded 0/1: make one 0/1 column per category first, or use a linear model.",
        "{name} ir nomināls ar vairāk nekā divām kategorijām. Kontroles mainīgais ir kvantitatīvs, "
        "ordināls vai kodēts 0/1: vispirms izveidojiet pa vienai 0/1 kolonnai katrai kategorijai vai "
        "izmantojiet lineāro modeli.",
        "{name} — номинальная переменная с более чем двумя категориями. Контрольная переменная "
        "количественная, порядковая или закодирована 0/1: сначала создайте по столбцу 0/1 на "
        "категорию или используйте линейную модель."),
    "block.option_type": ("Enter {option}.", "Ievadiet {option}.", "Введите {option}."),
    "block.option_number": (
        "“{value}” is not a number. Enter {option}.", "“{value}” nav skaitlis. Ievadiet {option}.",
        "«{value}» — не число. Введите {option}."),
    "block.option_between": (
        "Enter {option} above {low} and below {high}.",
        "Ievadiet {option}: vairāk par {low} un mazāk par {high}.",
        "Введите {option}: больше {low} и меньше {high}."),
    "block.expected.kind": (
        "Say what you expect: equal shares, your own shares or your own counts.",
        "Norādiet, ko sagaidāt: vienādas daļas, savas daļas vai savus skaitļus.",
        "Укажите, что вы ожидаете: равные доли, свои доли или свои числа."),
    "block.expected.number": (
        "The expected value of “{code}” is not a number.",
        "“{code}”: sagaidāmā vērtība nav skaitlis.", "«{code}»: ожидаемое значение — не число."),
    "block.expected.negative": (
        "The expected value of “{code}” must be 0 or more.",
        "“{code}”: sagaidāmajai vērtībai jābūt 0 vai lielākai.",
        "«{code}»: ожидаемое значение должно быть не меньше 0."),
    "block.expected.missing": (
        "“{code}” is in the data, so it needs an expected value above 0.",
        "“{code}” ir datos, tāpēc tai vajag sagaidāmo vērtību, kas lielāka par 0.",
        "«{code}» есть в данных, поэтому нужно ожидаемое значение больше 0."),
    "block.expected.two": (
        "At least two categories need an expected value.",
        "Sagaidāmā vērtība vajadzīga vismaz divām kategorijām.",
        "Ожидаемое значение нужно хотя бы двум категориям."),
    "block.expected.many": (
        "At most {most} categories can be compared.", "Var salīdzināt ne vairāk kā {most} kategorijas.",
        "Можно сравнить не больше {most} категорий."),
    "block.expected.sum": (
        "The expected shares add up to {total}; they must add up to 100.",
        "Sagaidāmo daļu summa ir {total}; tai jābūt 100.",
        "Сумма ожидаемых долей — {total}; должно быть 100."),
    "block.expected.count": (
        "The expected counts add up to {total}, and there are {n} values. Enter counts for this "
        "sample, or enter shares.",
        "Sagaidāmo skaitļu summa ir {total}, bet vērtību ir {n}. Ievadiet skaitļus šai izlasei vai "
        "daļas.",
        "Сумма ожидаемых чисел — {total}, а значений — {n}. Введите числа для этой выборки или доли."),
    "option.one_sample_test": (
        "the test: for the mean (t), for symmetry around the value (Wilcoxon) or for the median (sign "
        "test)",
        "testu: vidējam (t), simetrijai ap vērtību (Vilkoksons) vai mediānai (zīmju tests)",
        "критерий: для среднего (t), для симметрии вокруг значения (Уилкоксон) или для медианы "
        "(критерий знаков)"),
    "option.partial_method": (
        "the method: Pearson for straight lines, Spearman for ranks",
        "metodi: Pīrsona taisnām sakarībām, Spīrmena rangiem",
        "метод: Пирсон для прямых линий, Спирмен для рангов"),
    "option.reference": ("the reference value", "atsauces vērtību", "опорное значение"),
    "option.reference.hint": (
        "A value known from elsewhere: a norm, the middle of a scale, the result of an earlier study.",
        "No citurienes zināma vērtība: norma, skalas viduspunkts, agrāka pētījuma rezultāts.",
        "Значение из другого источника: норма, середина шкалы, результат прежнего исследования."),
    "option.reference_share": ("a reference percentage", "atsauces procentu", "опорный процент"),
    "option.reference_share.hint": (
        "Leave it empty to get only the percentage with its interval.",
        "Atstājiet tukšu, lai iegūtu tikai procentu ar tā intervālu.",
        "Оставьте пустым, чтобы получить только процент с его интервалом."),
    "option.category": ("the category that is counted", "kategoriju, ko skaita",
                        "категорию, которая считается"),
    "option.expected": ("the expected distribution", "sagaidāmo sadalījumu",
                        "ожидаемое распределение"),
    # The side of a test against the plan (research_workflow, H-DIR-SIDE).
    "check.dir_choose": (
        "H{h} predicts a direction (“{direction}”), but this test is two-sided. The method can test one "
        "side: choose it only if the direction was set before the data were seen.",
        "H{h} paredz virzienu (“{direction}”), bet šis tests ir divpusējs. Metode var pārbaudīt vienu "
        "pusi: izvēlieties to tikai tad, ja virziens noteikts, pirms redzēti dati.",
        "H{h} предсказывает направление («{direction}»), но этот критерий двусторонний. Метод умеет "
        "проверять одну сторону: выбирайте её, только если направление задано до просмотра данных."),
    "check.dir_side": (
        "The plan has “{direction}” for H{h}, and the analysis tests “{side}”.",
        "Plānā H{h} ir “{direction}”, bet analīze pārbauda “{side}”.",
        "В плане у H{h} — «{direction}», а анализ проверяет «{side}»."),
    "check.dir_groups": (
        "The test is one-sided (“{side}”, the first group against the second). Check that this is what "
        "H{h} predicts.",
        "Tests ir vienpusējs (“{side}”, pirmā grupa pret otro). Pārbaudiet, vai to paredz H{h}.",
        "Критерий односторонний («{side}», первая группа относительно второй). Проверьте, что именно "
        "это предсказывает H{h}."),
    "check.dir_same": (
        "The test is one-sided in the direction of H{h} (“{direction}”).",
        "Tests ir vienpusējs H{h} virzienā (“{direction}”).",
        "Критерий односторонний в направлении H{h} («{direction}»)."),
    "option.side.value": (
        "“Greater” means higher than the reference value. Choose one side only if it was set before "
        "you saw the data.",
        "“Lielāks” nozīmē: lielāks par atsauces vērtību. Vienu pusi izvēlieties tikai tad, ja tā "
        "noteikta, pirms redzējāt datus.",
        "«Больше» значит: выше опорного значения. Одну сторону выбирайте, только если она задана до "
        "просмотра данных."),
    "option.side.share": (
        "“Greater” means higher than the reference percentage. Choose one side only if it was set "
        "before you saw the data.",
        "“Lielāks” nozīmē: lielāks par atsauces procentu. Vienu pusi izvēlieties tikai tad, ja tā "
        "noteikta, pirms redzējāt datus.",
        "«Больше» значит: выше опорного процента. Одну сторону выбирайте, только если она задана до "
        "просмотра данных."),
    "option.side.groups": (
        "“Greater” means a higher percentage in “{first}” than in “{second}”. Choose one side only if "
        "it was set before you saw the data.",
        "“Lielāks” nozīmē: grupā “{first}” procents ir lielāks nekā grupā “{second}”. Vienu pusi "
        "izvēlieties tikai tad, ja tā noteikta, pirms redzējāt datus.",
        "«Больше» значит: в группе «{first}» процент выше, чем в группе «{second}». Одну сторону "
        "выбирайте, только если она задана до просмотра данных."),
    "option.side.pairs": (
        "“Greater” means a higher percentage in {second} than in {first}. Choose one side only if it "
        "was set before you saw the data.",
        "“Lielāks” nozīmē: mērījumā {second} procents ir lielāks nekā mērījumā {first}. Vienu pusi "
        "izvēlieties tikai tad, ja tā noteikta, pirms redzējāt datus.",
        "«Больше» значит: в измерении {second} процент выше, чем в измерении {first}. Одну сторону "
        "выбирайте, только если она задана до просмотра данных."),
    "options.not_usable": ("Not a usable number", "Nederīgs skaitlis", "Число не подходит"),
    "form.compared": ("What is compared", "Ko salīdzina", "Что сравнивается"),
    # ------------------------------------------------- the expected distribution
    "expected.equal": ("Equal shares", "Vienādas daļas", "Равные доли"),
    "expected.share": ("My own shares, %", "Savas daļas, %", "Свои доли, %"),
    "expected.count": ("My own counts", "Savi skaitļi", "Свои числа"),
    "expected.row": ("{name} (in the data: {n})", "{name} (datos: {n})", "{name} (в данных: {n})"),
    "expected.sum": ("Sum: {total}", "Summa: {total}", "Сумма: {total}"),
    "expected.equal_hint": (
        "A category without a tick is not expected at all. One that is in the data has to stay.",
        "Kategorija bez ķeksīša vispār nav sagaidāma. Tai, kas ir datos, jāpaliek.",
        "Категория без отметки вообще не ожидается. Та, что есть в данных, должна остаться."),
}

LABELS: dict[str, tuple[str, str]] = {
    # -------------------------------------------------------- names and summaries
    "One sample against a known value (t / Wilcoxon / sign test)": (
        "Viena izlase pret zināmu vērtību (t / Vilkoksona / zīmju tests)",
        "Одна выборка относительно известного значения (t / Уилкоксон / критерий знаков)"),
    "The mean, the centre or the median of one variable compared with a value that you name, such as "
    "a norm or the middle of a scale.": (
        "Viena mainīgā vidējais, centrs vai mediāna salīdzinājumā ar jūsu norādītu vērtību, piemēram, "
        "normu vai skalas viduspunktu.",
        "Среднее, центр или медиана одной переменной в сравнении со значением, которое вы укажете: "
        "например, нормой или серединой шкалы."),
    "One proportion": ("Viena daļa", "Одна доля"),
    "The percentage of one category with its confidence interval and, if you name a percentage, an "
    "exact test against it.": (
        "Vienas kategorijas procents ar ticamības intervālu un, ja norādāt procentu, eksakts tests pret "
        "to.",
        "Процент одной категории с доверительным интервалом и, если вы укажете процент, точный "
        "критерий относительно него."),
    "Distribution against an expected one (chi-square goodness of fit)": (
        "Sadalījums pret sagaidāmo (hī kvadrāta atbilstības tests)",
        "Распределение относительно ожидаемого (критерий согласия хи-квадрат)"),
    "The counts of the categories of one variable compared with equal shares or with shares or counts "
    "that you enter.": (
        "Viena mainīgā kategoriju biežumi salīdzinājumā ar vienādām daļām vai ar jūsu ievadītām daļām "
        "vai skaitļiem.",
        "Частоты категорий одной переменной в сравнении с равными долями либо с долями или числами, "
        "которые вы введёте."),
    "Two independent proportions": ("Divas neatkarīgas daļas", "Две независимые доли"),
    "The percentage of one category in two groups of different people: the difference, the ratio and "
    "the odds ratio with intervals, and a test.": (
        "Vienas kategorijas procents divās dažādu cilvēku grupās: starpība, attiecība un izredžu "
        "attiecība ar intervāliem un tests.",
        "Процент одной категории в двух группах разных людей: разность, отношение и отношение шансов с "
        "интервалами и критерий."),
    "Change of a share in the same people (McNemar)": (
        "Daļas izmaiņa tiem pašiem cilvēkiem (Maknemara tests)",
        "Изменение доли у одних и тех же людей (Мак-Немар)"),
    "The percentage of one of two categories before and after in the same people, and how many changed "
    "in each direction.": (
        "Vienas no divām kategorijām procents pirms un pēc tiem pašiem cilvēkiem un tas, cik cilvēku "
        "mainījās katrā virzienā.",
        "Процент одной из двух категорий до и после у одних и тех же людей и сколько человек "
        "изменилось в каждую сторону."),
    "Partial correlation": ("Parciālā korelācija", "Частная корреляция"),
    "Correlation of one variable with one or several others while control variables are held constant, "
    "with its N, interval and p-value.": (
        "Viena mainīgā korelācija ar vienu vai vairākiem citiem, nemainīgi turot kontroles mainīgos, ar "
        "N, intervālu un p vērtību.",
        "Корреляция одной переменной с одной или несколькими другими при постоянных контрольных "
        "переменных, с N, интервалом и p-значением."),
    # ------------------------------------------------------------------- options
    "Test": ("Tests", "Критерий"),
    "One-sample t test": ("Vienas izlases t tests", "Одновыборочный t-критерий"),
    "One-sample Wilcoxon signed-rank test": (
        "Vienas izlases Vilkoksona zīmju rangu tests",
        "Одновыборочный критерий знаковых рангов Уилкоксона"),
    "Sign test": ("Zīmju tests", "Критерий знаков"),
    "Reference value": ("Atsauces vērtība", "Опорное значение"),
    "Reference percentage (optional)": (
        "Atsauces procents (pēc izvēles)", "Опорный процент (необязательно)"),
    "Alternative hypothesis": ("Alternatīvā hipotēze", "Альтернативная гипотеза"),
    "Two-sided: different": ("Divpusēja: atšķiras", "Двусторонняя: отличается"),
    "One-sided: greater": ("Vienpusēja: lielāks", "Односторонняя: больше"),
    "One-sided: less": ("Vienpusēja: mazāks", "Односторонняя: меньше"),
    "Category that is counted": ("Kategorija, ko skaita", "Категория, которая считается"),
    "Expected distribution": ("Sagaidāmais sadalījums", "Ожидаемое распределение"),
    "p-value": ("p vērtība", "p-значение"),
    "χ² distribution": ("χ² sadalījums", "Распределение χ²"),
    "Simulation (small expected counts)": (
        "Simulācija (mazi sagaidāmie biežumi)", "Симуляция (малые ожидаемые частоты)"),
    "Fisher’s exact test": ("Fišera eksaktais tests", "Точный критерий Фишера"),
    "z test (χ² without correction)": ("z tests (χ² bez korekcijas)", "z-критерий (χ² без поправки)"),
    "How p is calculated": ("Kā aprēķina p", "Как рассчитывается p"),
    "Exact binomial test": ("Eksaktais binomiālais tests", "Точный биномиальный критерий"),
    "Mid-p binomial test": ("Mid-p binomiālais tests", "Биномиальный критерий mid-p"),
    "χ² without continuity correction": (
        "χ² bez nepārtrauktības korekcijas", "χ² без поправки на непрерывность"),
    "χ² with continuity correction": (
        "χ² ar nepārtrauktības korekciju", "χ² с поправкой на непрерывность"),
    "Partial Pearson’s r": ("Parciālais Pīrsona r", "Частный r Пирсона"),
    "Partial Spearman’s ρ": ("Parciālais Spīrmena ρ", "Частный ρ Спирмена"),
    "Missing values": ("Trūkstošās vērtības", "Пропуски"),
    "Pairwise: everyone who has both variables": (
        "Pa pāriem: visi, kam ir abi mainīgie", "Попарно: все, у кого есть обе переменные"),
    "Listwise: only people with every variable": (
        "Pilnie gadījumi: tikai tie, kam ir visi mainīgie",
        "Полные случаи: только те, у кого есть все переменные"),
    "Comparison of the groups": ("Grupu salīdzinājums", "Сравнение групп"),
    "Describe only": ("Tikai aprakstīt", "Только описать"),
    "Test: χ² with the Rao–Scott correction": (
        "Tests: χ² ar Rao–Skota korekciju", "Критерий: χ² с поправкой Рао–Скотта"),
    "Test: permutations (small groups too)": (
        "Tests: permutācijas (arī mazām grupām)", "Критерий: перестановки (и для малых групп)"),
    # ------------------------------------------------------------- confirmations
    "The reference value comes from outside these data: from theory, a norm or an earlier study": (
        "Atsauces vērtība nav ņemta no šiem datiem: tā ir no teorijas, normas vai agrāka pētījuma",
        "Опорное значение взято не из этих данных: оно из теории, нормы или прежнего исследования"),
    "I reviewed the distribution, the outliers and the independence of the observations": (
        "Es pārskatīju sadalījumu, izlēcējus un novērojumu neatkarību",
        "Я проверил(а) распределение, выбросы и независимость наблюдений"),
    "I confirmed a categorical scale and independent observations; a reference percentage comes from "
    "outside these data": (
        "Es apstiprinu kategoriālu skalu un neatkarīgus novērojumus; atsauces procents nav ņemts no "
        "šiem datiem",
        "Я подтверждаю категориальную шкалу и независимые наблюдения; опорный процент взят не из этих "
        "данных"),
    "I confirmed a categorical scale and independent observations; the expected distribution comes "
    "from outside these data": (
        "Es apstiprinu kategoriālu skalu un neatkarīgus novērojumus; sagaidāmais sadalījums nav ņemts "
        "no šiem datiem",
        "Я подтверждаю категориальную шкалу и независимые наблюдения; ожидаемое распределение взято не "
        "из этих данных"),
    "I named the control variables from theory or the research plan before seeing results": (
        "Es noteicu kontroles mainīgos pēc teorijas vai pētījuma plāna, pirms redzēju rezultātus",
        "Я задал(а) контрольные переменные по теории или плану исследования до просмотра результатов"),
}
