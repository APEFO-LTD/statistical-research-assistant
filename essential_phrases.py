"""The words of the essential methods (docs D55) in Latvian and Russian: one
sample against a value, shares, goodness of fit, McNemar, partial correlation,
groups on a question with several answers, intervals of effect sizes.

Data only, in the notation and by the rules of :mod:`result_phrases`, which
reads it. In a text of :data:`WITH_INTERVALS` an interval can follow an
estimate where ``{i1}`` or ``{i2}`` stands: ``, 95% CI [0.1, 0.3]`` or nothing.
:data:`ADDED_INTERVALS` are the texts of the other methods that have one now.
"""

from __future__ import annotations

from itertools import product
import re

SENTENCES: dict[str, tuple[str, str]] = {
    # ------------------------------------------------- means beside correlations
    "Descriptive statistics of the variables": (
        "Mainīgo aprakstošā statistika", "Описательная статистика переменных"),
    "M, SD and n of a variable are of the same people as the correlations: n = {n:n}.": (
        "Mainīgā M, SD un n ir par tiem pašiem cilvēkiem kā korelācijas: n = {n}.",
        "M, SD и n переменной относятся к тем же людям, что и корреляции: n = {n}."),
    "M, SD and n of a variable are of all its values; a correlation is of the people who have both "
    "variables.": (
        "Mainīgā M, SD un n ir par visām tā vērtībām; korelācija ir par cilvēkiem, kuriem ir abi "
        "mainīgie.",
        "M, SD и n переменной относятся ко всем её значениям; корреляция — к людям, у которых есть "
        "обе переменные."),
    "The two groups of people differ, because values are missing: n is between {a:n} and {b:n}.": (
        "Šīs divas cilvēku kopas atšķiras, jo daļa vērtību trūkst: n ir no {a} līdz {b}.",
        "Эти две группы людей различаются, потому что часть значений пропущена: n от {a} до {b}."),
    "Only people with every variable were used (listwise): n = {n:n} of {all:n}.": (
        "Izmantoti tikai cilvēki, kuriem ir visi mainīgie: n = {n} no {all}.",
        "Использованы только люди, у которых есть все переменные: n = {n} из {all}."),
    # --------------------------------------------------- intervals of effect sizes
    "The interval of Hedges’ g is about the difference of the means in units of the SD that both "
    "populations share; it assumes normal distributions with equal variances.": (
        "Hedžesa g intervāls attiecas uz vidējo starpību vienībās, ko dod abām populācijām kopīgā "
        "SD; tas pieņem normālsadalījumus ar vienādām dispersijām.",
        "Интервал g Хеджеса относится к разности средних в единицах SD, общего для обеих "
        "популяций; он предполагает нормальные распределения с равными дисперсиями."),
    "The interval of Cohen’s dz is about the mean change in units of the SD of the changes; it "
    "assumes normally distributed changes.": (
        "Koena dz intervāls attiecas uz vidējo izmaiņu izmaiņu SD vienībās; tas pieņem, ka izmaiņas "
        "ir normāli sadalītas.",
        "Интервал dz Коэна относится к среднему изменению в единицах SD изменений; он предполагает "
        "нормальное распределение изменений."),
    "The interval of η² assumes normal distributions with equal variances.": (
        "η² intervāls pieņem normālsadalījumus ar vienādām dispersijām.",
        "Интервал η² предполагает нормальные распределения с равными дисперсиями."),
    "It is the 95% one, and the F test at .05 matches the 90% interval, so its lower end can be 0 "
    "although p is below .05.": (
        "Tas ir 95% intervāls, bet F testam pie nozīmības līmeņa .05 atbilst 90% intervāls, tāpēc tā "
        "apakšējā robeža var būt 0, kaut p ir zem .05.",
        "Это 95% интервал, а F-критерию на уровне значимости .05 соответствует 90% интервал, "
        "поэтому его нижняя граница может быть 0, хотя p ниже .05."),
    "η² has no interval here: the usual one assumes equal variances, which Welch’s test does not.": (
        "η² šeit nav intervāla: parastais pieņem vienādas dispersijas, bet Velča tests to nedara.",
        "У η² здесь нет интервала: обычный предполагает равные дисперсии, а критерий Уэлча — нет."),
    "The rank-based effect size has no interval here: no method for it was validated.": (
        "Rangu efekta lielumam šeit nav intervāla: neviena metode tam nav pārbaudīta.",
        "У рангового размера эффекта здесь нет интервала: ни один метод для него не проверен."),
    "The interval of the rank-biserial r assumes nothing of the distributions; it is approximate in "
    "groups of fewer than ten.": (
        "Rangu biseriālā r intervāls neko nepieņem par sadalījumiem; grupās, kurās ir mazāk par "
        "desmit cilvēkiem, tas ir aptuvens.",
        "Интервал рангово-бисериального r ничего не предполагает о распределениях; в группах меньше "
        "десяти человек он приблизительный."),
    "The rank-biserial r has no interval, because the values of the two groups do not overlap.": (
        "Rangu biseriālajam r nav intervāla, jo abu grupu vērtības nepārklājas.",
        "У рангово-бисериального r нет интервала: значения двух групп не пересекаются."),
    "The interval of the rank-biserial r comes from leaving out one pair at a time; it is "
    "approximate for fewer than ten changes.": (
        "Rangu biseriālā r intervāls iegūts, katru reizi izlaižot vienu pāri; ja izmaiņu ir mazāk par "
        "desmit, tas ir aptuvens.",
        "Интервал рангово-бисериального r получен исключением по одной паре; если изменений меньше "
        "десяти, он приблизительный."),
    "The rank-biserial r has no interval, because every change goes the same way.": (
        "Rangu biseriālajam r nav intervāla, jo visas izmaiņas ir vienā virzienā.",
        "У рангово-бисериального r нет интервала: все изменения в одну сторону."),
    "SciPy selects the p-value method automatically.": (
        "p vērtības metodi SciPy izvēlas automātiski.",
        "Метод для p-значения SciPy выбирает автоматически."),
    "Ties/zero differences affect exact inference.": (
        "Vienādi rangi un nulles starpības ietekmē eksakto secinājumu.",
        "Одинаковые ранги и нулевые разности влияют на точный вывод."),
    "The interval of Cramér’s V rests on the same approximation as the χ² test and is about the "
    "population; the V of a sample is a little too large on average.": (
        "Kramēra V intervāls balstās uz to pašu aproksimāciju kā χ² tests un attiecas uz populāciju; "
        "izlases V vidēji ir nedaudz par lielu.",
        "Интервал V Крамера опирается на то же приближение, что и критерий χ², и относится к "
        "популяции; V выборки в среднем немного завышен."),
    "Cramér’s V has no interval: χ² is smaller than chance alone would make it in 39 of 40 tables "
    "without any association.": (
        "Kramēra V nav intervāla: χ² ir mazāks, nekā nejaušība vien dotu 39 no 40 tabulām bez "
        "jebkādas saistības.",
        "У V Крамера нет интервала: χ² меньше, чем дала бы одна случайность в 39 из 40 таблиц без "
        "всякой связи."),
    "The interval of the effect size could not be calculated.": (
        "Efekta lieluma intervālu neizdevās aprēķināt.",
        "Интервал размера эффекта рассчитать не удалось."),
    # ------------------------------------------------------------------ heads
    "Reference value": ("Atsauces vērtība", "Опорное значение"),
    "Pseudomedian": ("Pseidomediāna", "Псевдомедиана"),
    "Cohen’s d": ("Koena d", "d Коэна"),
    "95% CI of d": ("d 95% TI", "95% ДИ для d"),
    "95% CI of r": ("r 95% TI", "95% ДИ для r"),
    "95% CI of w": ("w 95% TI", "95% ДИ для w"),
    "Ranked": ("Ranžētas", "Ранжировано"),
    "Equal, left out": ("Vienādas, izlaistas", "Равны, исключены"),
    "Above": ("Virs", "Выше"), "Below": ("Zem", "Ниже"), "Above, %": ("Virs, %", "Выше, %"),
    "Category": ("Kategorija", "Категория"), "Total": ("Kopā", "Всего"),
    "Measure": ("Rādītājs", "Показатель"), "Measurement": ("Mērījums", "Измерение"),
    "95% CI (Wilson)": ("95% TI (Vilsona)", "95% ДИ (Уилсона)"),
    "95% CI (exact)": ("95% TI (eksaktais)", "95% ДИ (точный)"),
    "Reference, %": ("Atsauce, %", "Опорное, %"),
    "Difference, percentage points": ("Starpība, procentpunkti", "Разность, процентные пункты"),
    "p (Fisher)": ("p (Fišera)", "p (Фишера)"),
    "Odds ratio": ("Izredžu attiecība", "Отношение шансов"),
    "Smallest expected count": ("Mazākais sagaidāmais biežums", "Наименьшая ожидаемая частота"),
    "Changed, n": ("Mainījās, n", "Изменились, n"),
    "Odds ratio of the changes": ("Izmaiņu izredžu attiecība", "Отношение шансов изменений"),
    "Observed, n": ("Novērots, n", "Наблюдалось, n"),
    "Expected, n": ("Sagaidāms, n", "Ожидалось, n"),
    "Observed, %": ("Novērots, %", "Наблюдалось, %"),
    "Expected, %": ("Sagaidāms, %", "Ожидалось, %"),
    "Adjusted residual": ("Koriģētais atlikums", "Скорректированный остаток"),
    "Cohen’s w": ("Koena w", "w Коэна"),
    "Sum of χ²": ("χ² summa", "Сумма χ²"),
    "Corrected statistic": ("Koriģētā statistika", "Исправленная статистика"),
    "Answers": ("Atbildes", "Ответы"),
    "“{name:own}”": ("“{name}”", "«{name}»"),
    "“{name:own}”, n": ("“{name}”, n", "«{name}», n"),
    "“{name:own}”, %": ("“{name}”, %", "«{name}», %"),
    "{symbol:symbol} without control variables": (
        "{symbol} bez kontroles mainīgajiem", "{symbol} без контрольных переменных"),
    "Partial {symbol:symbol}": ("Parciālais {symbol}", "Частный {symbol}"),
    "Difference {a:own} − {b:own}, percentage points": (
        "Starpība {a} − {b}, procentpunkti", "Разность {a} − {b}, процентные пункты"),
    # ----------------------------------------- one sample against a value (titles)
    "One-sample t test": ("Vienas izlases t tests", "Одновыборочный t-критерий"),
    "One-sample Wilcoxon signed-rank test": (
        "Vienas izlases Vilkoksona zīmju rangu tests",
        "Одновыборочный критерий знаковых рангов Уилкоксона"),
    "Wilcoxon signed-rank test": (
        "Vilkoksona zīmju rangu tests", "Критерий знаковых рангов Уилкоксона"),
    "Sign test": ("Zīmju tests", "Критерий знаков"),
    "{test:one_sample}: {name} against {value:n}": (
        "{test}: {name} pret {value}", "{test}: {name} относительно {value}"),
    "{name} against the reference value": (
        "{name} un atsauces vērtība", "{name} и опорное значение"),
    "Difference from the reference value": (
        "Starpība ar atsauces vērtību", "Отличие от опорного значения"),
    "Degrees of freedom": ("Brīvības pakāpes", "Степени свободы"),
    "Cohen’s d (one sample)": ("Koena d (viena izlase)", "d Коэна (одна выборка)"),
    "Hodges–Lehmann pseudomedian": (
        "Hodžesa–Lēmana pseidomediāna", "Псевдомедиана Ходжеса–Лемана"),
    "W⁺, sum of the ranks above the reference value": (
        "W⁺, virs atsauces vērtības esošo rangu summa", "W⁺, сумма рангов выше опорного значения"),
    "Values that were ranked": ("Ranžēto vērtību skaits", "Ранжировано значений"),
    "Values equal to the reference value, left out": (
        "Vienādas ar atsauces vērtību, izlaistas", "Равны опорному значению, исключены"),
    "Equal to the reference value, left out": (
        "Vienādas ar atsauces vērtību, izlaistas", "Равны опорному значению, исключены"),
    "Above the reference value, n": ("Virs atsauces vērtības, n", "Выше опорного значения, n"),
    "Below the reference value, n": ("Zem atsauces vērtības, n", "Ниже опорного значения, n"),
    "Above the reference value, % of those that differ": (
        "Virs atsauces vērtības, % no tām, kas atšķiras",
        "Выше опорного значения, % от отличающихся"),
    # ------------------------------------------------- one sample against a value
    "The test is about the mean.": ("Tests attiecas uz vidējo.", "Критерий относится к среднему."),
    "It assumes independent observations; with few values it also needs a distribution without "
    "strong skew or outliers.": (
        "Tas pieņem, ka novērojumi ir neatkarīgi; ja vērtību ir maz, vajadzīgs arī sadalījums bez "
        "izteiktas asimetrijas un izlecošām vērtībām.",
        "Он предполагает независимость наблюдений; если значений мало, нужно ещё и распределение без "
        "сильной асимметрии и выбросов."),
    "Cohen’s d is the difference divided by the SD of the sample; its interval assumes a normal "
    "distribution.": (
        "Koena d ir starpība, dalīta ar izlases SD; tā intervāls pieņem normālsadalījumu.",
        "d Коэна — разность, делённая на SD выборки; его интервал предполагает нормальное "
        "распределение."),
    "Small sample (n = {n:n}): look at the distribution before trusting the interval and the "
    "p-value.": (
        "Maza izlase (n = {n}): pirms paļaujaties uz intervālu un p vērtību, apskatiet sadalījumu.",
        "Малая выборка (n = {n}): прежде чем доверять интервалу и p-значению, посмотрите на "
        "распределение."),
    "Left out because {name} is missing: n = {n:n}.": (
        "Izlaisti, jo nav {name} vērtības: n = {n}.",
        "Исключены, потому что нет значения {name}: n = {n}."),
    "The test is one-sided, as chosen before the result; the interval is still the two-sided one of "
    "95%.": (
        "Tests ir vienpusējs, kā izvēlēts pirms rezultāta; intervāls joprojām ir divpusējais 95% "
        "intervāls.",
        "Критерий односторонний, как выбрано до результата; интервал остаётся двусторонним 95%."),
    "The test asks whether the values are distributed symmetrically around the reference value.": (
        "Tests jautā, vai vērtības ap atsauces vērtību ir izvietotas simetriski.",
        "Критерий спрашивает, симметрично ли значения расположены вокруг опорного."),
    "It is a test of the median only when the distribution is symmetric.": (
        "Mediānas tests tas ir tikai tad, ja sadalījums ir simetrisks.",
        "Проверкой медианы он является, только если распределение симметрично."),
    "The distances from the reference value are ranked, so equal steps of the scale must mean the "
    "same.": (
        "Tiek ranžēti attālumi līdz atsauces vērtībai, tāpēc vienādiem skalas soļiem jānozīmē viens "
        "un tas pats.",
        "Ранжируются расстояния до опорного значения, поэтому равные шаги шкалы должны означать одно "
        "и то же."),
    "When only the order counts, the sign test fits.": (
        "Ja nozīme ir tikai secībai, der zīmju tests.",
        "Если важен только порядок, подходит критерий знаков."),
    "Values equal to the reference value: n = {n:n}.": (
        "Vērtības, kas vienādas ar atsauces vērtību: n = {n}.",
        "Значения, равные опорному: n = {n}."),
    "They say nothing about a direction and were left out of the ranks.": (
        "Tās neko nesaka par virzienu, tāpēc rangos nav iekļautas.",
        "Они ничего не говорят о направлении и в ранги не вошли."),
    "They were left out of the test and are counted in the median.": (
        "Testā tās nav iekļautas, bet mediānā ir.", "В критерий они не вошли, а в медиане учтены."),
    "An interval of 95% for the pseudomedian needs at least six values.": (
        "Pseidomediānas 95% intervālam vajag vismaz sešas vērtības.",
        "Для 95% интервала псевдомедианы нужно не меньше шести значений."),
    "An interval of 95% for the median needs at least six values.": (
        "Mediānas 95% intervālam vajag vismaz sešas vērtības.",
        "Для 95% интервала медианы нужно не меньше шести значений."),
    "The test counts how many values are above and how many below the reference value.": (
        "Tests skaita, cik vērtību ir virs atsauces vērtības un cik zem tās.",
        "Критерий считает, сколько значений выше опорного и сколько ниже."),
    "It asks whether both are equally likely, as they are around a median, and needs no more than an "
    "order.": (
        "Tas jautā, vai abi ir vienlīdz iespējami, kā tas ir ap mediānu, un tam pietiek ar secību.",
        "Он спрашивает, одинаково ли вероятно то и другое, как вокруг медианы, и ему достаточно "
        "порядка."),
    "It uses less of the data than the other two tests, so it finds a difference less easily.": (
        "Tas izmanto mazāk no datiem nekā abi pārējie testi, tāpēc atšķirību atrod grūtāk.",
        "Он использует меньше данных, чем два других критерия, поэтому различие находит труднее."),
    "{side:side} one-sample t test compared the mean of {name} (n = {n:n}, M = {m:n}, SD = {sd:n}) "
    "with the reference value {ref:n}: t({df:n}) = {t:n}, {p:p}.": (
        "{side} vienas izlases t tests salīdzināja mainīgā {name} vidējo (n = {n}, M = {m}, SD = {sd}) "
        "ar atsauces vērtību {ref}: t({df}) = {t}, {p}.",
        "{side} одновыборочный t-критерий сравнил среднее переменной {name} (n = {n}, M = {m}, SD = "
        "{sd}) с опорным значением {ref}: t({df}) = {t}, {p}."),
    "{side:side} Wilcoxon signed-rank test compared {name} (n = {n:n}, Mdn = {mdn:n}) with the "
    "reference value {ref:n}: W⁺ = {w:n}, {p:p}, ranked values: {k:n}.": (
        "{side} Vilkoksona zīmju rangu tests salīdzināja mainīgo {name} (n = {n}, Mdn = {mdn}) ar "
        "atsauces vērtību {ref}: W⁺ = {w}, {p}, ranžētas vērtības: {k}.",
        "{side} критерий знаковых рангов Уилкоксона сравнил переменную {name} (n = {n}, Mdn = {mdn}) "
        "с опорным значением {ref}: W⁺ = {w}, {p}, ранжировано значений: {k}."),
    "At the .05 level the mean of {name} is higher than {ref:n}.": (
        "Pie nozīmības līmeņa .05 mainīgā {name} vidējais ir lielāks par {ref}.",
        "На уровне значимости .05 среднее переменной {name} выше {ref}."),
    "At the .05 level the mean of {name} is lower than {ref:n}.": (
        "Pie nozīmības līmeņa .05 mainīgā {name} vidējais ir mazāks par {ref}.",
        "На уровне значимости .05 среднее переменной {name} ниже {ref}."),
    "At the .05 level the values of {name} tend to be higher than {ref:n}.": (
        "Pie nozīmības līmeņa .05 mainīgā {name} vērtības mēdz būt lielākas par {ref}.",
        "На уровне значимости .05 значения переменной {name} чаще выше {ref}."),
    "At the .05 level the values of {name} tend to be lower than {ref:n}.": (
        "Pie nozīmības līmeņa .05 mainīgā {name} vērtības mēdz būt mazākas par {ref}.",
        "На уровне значимости .05 значения переменной {name} чаще ниже {ref}."),
    "At the .05 level more values of {name} are above {ref:n} than below it.": (
        "Pie nozīmības līmeņa .05 mainīgā {name} vērtību virs {ref} ir vairāk nekā zem tās.",
        "На уровне значимости .05 значений переменной {name} выше {ref} больше, чем ниже."),
    "At the .05 level more values of {name} are below {ref:n} than above it.": (
        "Pie nozīmības līmeņa .05 mainīgā {name} vērtību zem {ref} ir vairāk nekā virs tās.",
        "На уровне значимости .05 значений переменной {name} ниже {ref} больше, чем выше."),
    "The test is not significant at .05.": (
        "Pie nozīmības līmeņa .05 tests nav nozīmīgs.",
        "На уровне значимости .05 критерий не значим."),
    "This does not show that the reference value is the true one: the interval says which values the "
    "data allow.": (
        "Tas nepierāda, ka atsauces vērtība ir patiesā: intervāls rāda, kādas vērtības dati pieļauj.",
        "Это не доказывает, что опорное значение истинно: интервал показывает, какие значения "
        "допускают данные."),
    # ------------------------------------------------------------- one proportion
    "One proportion: “{name:own}” in {variable}": (
        "Viena daļa: “{name}”, {variable}", "Одна доля: «{name}», {variable}"),
    "One proportion: “{name:own}” in {variable} against {ref:n}": (
        "Viena daļa: “{name}”, {variable}, pret {ref}",
        "Одна доля: «{name}», {variable}, относительно {ref}"),
    "“{name:own}” among the values of {variable}": (
        "“{name}” starp mainīgā {variable} vērtībām", "«{name}» среди значений {variable}"),
    "“{name:own}”, %, exact interval": (
        "“{name}”, %, eksaktais intervāls", "«{name}», %, точный интервал"),
    "Reference percentage": ("Atsauces procents", "Опорный процент"),
    "Difference from the reference, percentage points": (
        "Starpība ar atsauci, procentpunkti", "Отличие от опорного, процентные пункты"),
    "Exact binomial test": ("Eksaktais binomiālais tests", "Точный биномиальный критерий"),
    "Wilson’s interval is the one to report; the exact one is never too narrow and often wider than "
    "it has to be.": (
        "Ziņojumā norādiet Vilsona intervālu; eksaktais nekad nav par šauru, bet bieži ir platāks, "
        "nekā vajag.",
        "В отчёте указывайте интервал Уилсона; точный никогда не бывает слишком узким, но часто шире, "
        "чем нужно."),
    "The p-value is exact: the probability of the results that are no more likely than this one if "
    "the reference percentage is true.": (
        "p vērtība ir eksakta: tā ir varbūtība rezultātiem, kas nav ticamāki par šo, ja atsauces "
        "procents ir patiess.",
        "p-значение точное: это вероятность результатов, не более вероятных, чем этот, если опорный "
        "процент верен."),
    "The p-value is exact: it comes from the binomial distribution.": (
        "p vērtība ir eksakta: tā iegūta no binomiālā sadalījuma.",
        "p-значение точное: оно получено из биномиального распределения."),
    "The test is one-sided, as chosen before the result; the intervals are still the two-sided ones "
    "of 95%.": (
        "Tests ir vienpusējs, kā izvēlēts pirms rezultāta; intervāli joprojām ir divpusējie 95% "
        "intervāli.",
        "Критерий односторонний, как выбрано до результата; интервалы остаются двусторонними 95%."),
    "Small sample: one person is {n:n} percentage points.": (
        "Maza izlase: uz vienu cilvēku procentpunktu – {n}.",
        "Малая выборка: на одного человека приходится процентных пунктов — {n}."),
    "{k:n} of {n:n} people ({share:n}, 95% CI [{low:n}, {high:n}]) have “{name:own}”.": (
        "“{name}” ir {k} no {n} cilvēkiem ({share}, 95% TI [{low}, {high}]).",
        "«{name}» — у {k} из {n} человек ({share}, 95% ДИ [{low}, {high}])."),
    "Exact binomial test, {side:sided}, against {ref:n}: {p:p}.": (
        "Eksaktais binomiālais tests, {side}, pret {ref}: {p}.",
        "Точный биномиальный критерий, {side}, относительно {ref}: {p}."),
    "Difference = {d:n} percentage points, 95% CI [{low:n}, {high:n}].": (
        "Starpība procentpunktos = {d}, 95% TI [{low}, {high}].",
        "Разность в процентных пунктах = {d}, 95% ДИ [{low}, {high}]."),
    "At the .05 level the share of “{name:own}” is higher than {ref:n}.": (
        "Pie nozīmības līmeņa .05 “{name}” daļa ir lielāka par {ref}.", "На уровне значимости .05 доля «{name}» выше {ref}."),
    "At the .05 level the share of “{name:own}” is lower than {ref:n}.": (
        "Pie nozīmības līmeņa .05 “{name}” daļa ir mazāka par {ref}.", "На уровне значимости .05 доля «{name}» ниже {ref}."),
    "This does not show that there is no difference: the interval says which differences the data "
    "allow.": (
        "Tas nepierāda, ka atšķirības nav: intervāls rāda, kādas atšķirības dati pieļauj.",
        "Это не доказывает, что различия нет: интервал показывает, какие различия допускают данные."),
    # ------------------------------------------------- two independent proportions
    "Two independent proportions: “{name:own}” by {group}": (
        "Divas neatkarīgas daļas: “{name}” pa grupām {group}",
        "Две независимые доли: «{name}» по группам {group}"),
    "“{name:own}” by “{group:own}”": (
        "“{name}” pa grupām “{group}”", "«{name}» по группам «{group}»"),
    "“{name:own}” in {group:own}, %": ("“{name}”, {group}, %", "«{name}», {group}, %"),
    "{a:own} compared with {b:own}": ("{a} salīdzinājumā ar {b}", "{a} в сравнении с {b}"),
    "Test of the difference": ("Starpības tests", "Проверка разности"),
    "Ratio “{a:own}” / “{b:own}”": ("Attiecība “{a}” / “{b}”", "Отношение «{a}» / «{b}»"),
    "Fisher’s exact test beside the z test": (
        "Fišera eksaktais tests blakus z testam", "Точный критерий Фишера рядом с z-критерием"),
    "The difference is {a:own} minus {b:own}; the groups must be different people.": (
        "Starpība ir {a} mīnus {b}; grupās jābūt dažādiem cilvēkiem.",
        "Разность — это {a} минус {b}; в группах должны быть разные люди."),
    "An odds ratio is not a ratio of shares: the two are close only when the category is rare.": (
        "Izredžu attiecība nav daļu attiecība: tās ir tuvas tikai tad, ja kategorija ir reta.",
        "Отношение шансов — не отношение долей: они близки, только если категория редкая."),
    "The smallest expected count is {n:n}.": (
        "Mazākais sagaidāmais biežums ir {n}.", "Наименьшая ожидаемая частота: {n}."),
    "Below 5 the z test is a poor approximation: use Fisher’s exact test, whose p-value stands beside "
    "it.": (
        "Zem 5 z tests ir slikta aproksimācija: lietojiet Fišera eksakto testu, kura p vērtība dota "
        "blakus.",
        "Ниже 5 z-критерий — плохое приближение: используйте точный критерий Фишера, его p-значение "
        "стоит рядом."),
    "Fisher’s test is exact for any group sizes and rather cautious: its p-value is a little larger "
    "than that of the z test.": (
        "Fišera tests ir eksakts jebkura lieluma grupām un diezgan piesardzīgs: tā p vērtība ir "
        "nedaudz lielāka nekā z testam.",
        "Критерий Фишера точен при любых размерах групп и довольно осторожен: его p-значение немного "
        "больше, чем у z-критерия."),
    "The interval of the difference is made in another way, so near .05 the two can disagree.": (
        "Starpības intervāls iegūts citādi, tāpēc tuvu .05 abi var nesaskanēt.",
        "Интервал разности получен иначе, поэтому около .05 они могут расходиться."),
    "Excluded {n:n} records missing the group or the answer.": (
        "Izslēgti ieraksti bez grupas vai atbildes: {n}.",
        "Исключены записи без группы или ответа: {n}."),
    "{outcome} has {n:n} categories; all but “{name:own}” are counted together.": (
        "Mainīgajam {outcome} kategoriju skaits ir {n}; visas, izņemot “{name}”, skaitītas kopā.",
        "У переменной {outcome} категорий: {n}; все, кроме «{name}», посчитаны вместе."),
    "“{name:own}”: {x:n} in {a:own} and {y:n} in {b:own}.": (
        "“{name}”: {x} grupā {a} un {y} grupā {b}.", "«{name}»: {x} в группе {a} и {y} в группе {b}."),
    "z test, {side:sided}: z = {z:n}, {p:p}.": (
        "z tests, {side}: z = {z}, {p}.", "z-критерий, {side}: z = {z}, {p}."),
    "Fisher’s exact test, {side:sided}: {p:p}.": (
        "Fišera eksaktais tests, {side}: {p}.", "Точный критерий Фишера, {side}: {p}."),
    "At the .05 level “{name:own}” is more frequent in {a:own} than in {b:own}.": (
        "Pie nozīmības līmeņa .05 “{name}” grupā {a} ir biežāk nekā grupā {b}.",
        "На уровне значимости .05 «{name}» чаще встречается в группе {a}, чем в группе {b}."),
    "At the .05 level “{name:own}” is less frequent in {a:own} than in {b:own}.": (
        "Pie nozīmības līmeņa .05 “{name}” grupā {a} ir retāk nekā grupā {b}.",
        "На уровне значимости .05 «{name}» реже встречается в группе {a}, чем в группе {b}."),
    "This does not show why.": ("Tas neparāda, kāpēc.", "Это не показывает почему."),
    # ------------------------------------------------------ the same people twice
    "McNemar’s test": ("Maknemara tests", "Критерий Мак-Немара"),
    "McNemar’s test: “{name:own}” in {before} and {after}": (
        "Maknemara tests: “{name}”, {before} un {after}",
        "Критерий Мак-Немара: «{name}», {before} и {after}"),
    "The same people: {before} in the rows, {after} in the columns": (
        "Tie paši cilvēki: {before} rindās, {after} kolonnās",
        "Те же люди: {before} в строках, {after} в столбцах"),
    "Share of “{name:own}”": ("“{name}” daļa", "Доля «{name}»"),
    "“{name:own}” in {before}, %": ("“{name}”, {before}, %", "«{name}», {before}, %"),
    "Changed to “{name:own}”, n": ("Mainīja uz “{name}”, n", "Сменили на «{name}», n"),
    "Changed from “{name:own}”, n": ("Mainīja no “{name}”, n", "Сменили с «{name}», n"),
    "Complete pairs": ("Pilnie pāri", "Полные пары"),
    "Unchanged, n": ("Nemainījās, n", "Не изменились, n"),
    "Change {after} − {before}, percentage points": (
        "Izmaiņa {after} − {before}, procentpunkti", "Изменение {after} − {before}, процентные пункты"),
    "Changed to “{name:own}” for one changed from it": (
        "Cik cilvēku mainīja uz “{name}” uz vienu, kas mainīja pretējā virzienā",
        "Сменивших на «{name}» на одного сменившего в обратную сторону"),
    "Only the people who changed say anything about a change; those who gave the same answer twice "
    "count for the percentages.": (
        "Par izmaiņām kaut ko saka tikai tie, kuru atbilde mainījās; tie, kas abas reizes atbildēja "
        "vienādi, ir ieskaitīti procentos.",
        "Об изменении что-то говорят только те, у кого ответ изменился; те, кто дважды ответил "
        "одинаково, учтены в процентах."),
    "The rows must be the same people at both times.": (
        "Rindās abās reizēs jābūt vieniem un tiem pašiem cilvēkiem.",
        "В строках оба раза должны быть одни и те же люди."),
    "For two groups of different people compare two independent proportions.": (
        "Divām dažādu cilvēku grupām salīdziniet divas neatkarīgas daļas.",
        "Для двух групп разных людей сравнивайте две независимые доли."),
    "Nobody changed, so there is nothing to test: no p-value exists.": (
        "Neviena atbilde nemainījās, tāpēc nav ko pārbaudīt: p vērtības nav.",
        "Ни один ответ не изменился, проверять нечего: p-значения нет."),
    "Nobody changed, so there is nothing to test.": (
        "Neviena atbilde nemainījās, tāpēc nav ko pārbaudīt.",
        "Ни один ответ не изменился, проверять нечего."),
    "Only {n:n} people changed.": (
        "Cilvēku skaits, kuru atbilde mainījās, ir tikai {n}.", "Ответ изменился лишь у стольких: {n}."),
    "Below {n:n} the χ² is a poor approximation: the exact or the mid-p test fits better.": (
        "Zem {n} χ² ir slikta aproksimācija: labāk der eksaktais vai mid-p tests.",
        "Ниже {n} χ² — плохое приближение: лучше подходит точный критерий или mid-p."),
    "The continuity correction makes the p-value larger; it comes close to that of the exact test.": (
        "Nepārtrauktības korekcija palielina p vērtību; tā tuvojas eksaktā testa p vērtībai.",
        "Поправка на непрерывность увеличивает p-значение; оно приближается к p-значению точного "
        "критерия."),
    "The mid-p test counts half of the probability of the observed result, so it is less cautious "
    "than the exact test.": (
        "Mid-p tests ieskaita pusi no novērotā rezultāta varbūtības, tāpēc tas ir mazāk piesardzīgs "
        "nekā eksaktais tests.",
        "Критерий mid-p учитывает половину вероятности наблюдаемого результата, поэтому он менее "
        "осторожен, чем точный."),
    "Excluded {n:n} records without both answers.": (
        "Izslēgti ieraksti bez abām atbildēm: {n}.", "Исключены записи без обоих ответов: {n}."),
    "“{name:own}”: {x:n} in {before} and {y:n} in {after} for the same {n:n} people.": (
        "“{name}”: {x} ({before}) un {y} ({after}) tiem pašiem cilvēkiem, n = {n}.",
        "«{name}»: {x} ({before}) и {y} ({after}) у одних и тех же людей, n = {n}."),
    "Change = {d:n} percentage points, 95% CI [{low:n}, {high:n}].": (
        "Izmaiņa procentpunktos = {d}, 95% TI [{low}, {high}].",
        "Изменение в процентных пунктах = {d}, 95% ДИ [{low}, {high}]."),
    "Changed to “{name:own}”: n = {a:n}; changed from it: n = {b:n}.": (
        "Atbildi mainīja uz “{name}”: n = {a}; pretējā virzienā: n = {b}.",
        "Сменили ответ на «{name}»: n = {a}; в обратную сторону: n = {b}."),
    "McNemar’s test ({kind:mcnemar}), {side:sided}: {p:p}.": (
        "Maknemara tests ({kind}), {side}: {p}.", "Критерий Мак-Немара ({kind}), {side}: {p}."),
    "McNemar’s test ({kind:mcnemar}), {side:sided}: χ²(1) = {x:n}, {p:p}.": (
        "Maknemara tests ({kind}), {side}: χ²(1) = {x}, {p}.",
        "Критерий Мак-Немара ({kind}), {side}: χ²(1) = {x}, {p}."),
    "At the .05 level the share of “{name:own}” rose.": (
        "Pie nozīmības līmeņa .05 “{name}” daļa pieauga.", "На уровне значимости .05 доля «{name}» выросла."),
    "At the .05 level the share of “{name:own}” fell.": (
        "Pie nozīmības līmeņa .05 “{name}” daļa samazinājās.", "На уровне значимости .05 доля «{name}» снизилась."),
    "A change alone does not show what caused it.": (
        "Izmaiņas pašas par sevi nerāda savu cēloni.", "Само изменение не показывает своей причины."),
    # ----------------------------------------------------------- goodness of fit
    "Goodness of fit: {variable}": (
        "Atbilstība sagaidāmajam sadalījumam: {variable}",
        "Согласие с ожидаемым распределением: {variable}"),
    "{variable}: observed and expected": (
        "{variable}: novērotais un sagaidāmais", "{variable}: наблюдаемое и ожидаемое"),
    "Chi-square test of goodness of fit": (
        "Hī kvadrāta atbilstības tests", "Критерий согласия хи-квадрат"),
    "Expected: the same share for each of the {k:n} categories, as the researcher chose.": (
        "Sagaidāms: katrai kategorijai ({k}) vienāda daļa, kā izvēlējies pētnieks.",
        "Ожидалось: одинаковая доля каждой категории ({k}), как выбрал исследователь."),
    "Expected: the shares that the researcher entered.": (
        "Sagaidāms: pētnieka ievadītās daļas.", "Ожидалось: доли, введённые исследователем."),
    "Expected: the counts that the researcher entered.": (
        "Sagaidāms: pētnieka ievadītie skaitļi.", "Ожидалось: числа, введённые исследователем."),
    "The expected shares add up to {total:n} and were scaled to {whole:n}.": (
        "Sagaidāmo daļu summa ir {total}; tā pielāgota līdz {whole}.",
        "Сумма ожидаемых долей — {total}; она приведена к {whole}."),
    "The test asks whether the whole distribution differs from the expected one.": (
        "Tests jautā, vai viss sadalījums atšķiras no sagaidāmā.",
        "Критерий спрашивает, отличается ли всё распределение от ожидаемого."),
    "An adjusted residual beyond ±2 shows a category that stands out; it is no test of its own.": (
        "Koriģētais atlikums ārpus ±2 rāda kategoriju, kas izceļas; atsevišķs tests tas nav.",
        "Скорректированный остаток за пределами ±2 показывает выделяющуюся категорию; отдельным "
        "критерием он не является."),
    "{n:n} of {k:n} expected counts are below 5 and at least one is below 1.": (
        "Sagaidāmie biežumi zem 5: {n} no {k}, un vismaz viens ir zem 1.",
        "Ожидаемых частот ниже 5: {n} из {k}, и хотя бы одна ниже 1."),
    "The χ² distribution is then a poor approximation: choose the simulated p-value.": (
        "Tad χ² sadalījums ir slikta aproksimācija: izvēlieties simulēto p vērtību.",
        "Тогда распределение χ² — плохое приближение: выберите p-значение по симуляции."),
    "Cohen’s w has no interval: χ² is smaller than chance alone would make it in 39 of 40 samples of "
    "the expected distribution.": (
        "Koena w nav intervāla: χ² ir mazāks, nekā nejaušība vien dotu 39 no 40 izlasēm ar sagaidāmo "
        "sadalījumu.",
        "У w Коэна нет интервала: χ² меньше, чем дала бы одна случайность в 39 из 40 выборок из "
        "ожидаемого распределения."),
    "At the .05 level the distribution differs from the expected one.": (
        "Pie nozīmības līmeņa .05 sadalījums atšķiras no sagaidāmā.",
        "На уровне значимости .05 распределение отличается от ожидаемого."),
    "The adjusted residuals show where.": (
        "Koriģētie atlikumi rāda, kur.", "Скорректированные остатки показывают где."),
    "This does not show that the distribution is the expected one.": (
        "Tas nepierāda, ka sadalījums ir tieši tāds, kā sagaidāms.",
        "Это не доказывает, что распределение именно ожидаемое."),
    # ------------------------------------------------------- partial correlation
    "{kind:partial}: {x}, holding {c:terms} constant": (
        "{kind}: {x}, nemainīgi turot {c}", "{kind}: {x} при постоянных {c}"),
    "{kind:partial}: {x} with {y}, holding {c:terms} constant": (
        "{kind}: {x} un {y}, nemainīgi turot {c}", "{kind}: {x} и {y} при постоянных {c}"),
    "{kind:partial}: {x} with {k:n} variables, holding {c:terms} constant": (
        "{kind}: {x} un vēl mainīgie ({k}), nemainīgi turot {c}",
        "{kind}: {x} и ещё переменные ({k}) при постоянных {c}"),
    "Partial {symbol:symbol}({x}, {y})": (
        "Parciālais {symbol}({x}, {y})", "Частный {symbol}({x}, {y})"),
    "{symbol:symbol}({x}, {y}) without control variables": (
        "{symbol}({x}, {y}) bez kontroles mainīgajiem", "{symbol}({x}, {y}) без контрольных переменных"),
    "Complete rows for {y}": ("Pilnās rindas: {y}", "Полных строк: {y}"),
    "Degrees of freedom for {y}": ("Brīvības pakāpes: {y}", "Степени свободы: {y}"),
    "Share of {y} that the control variables explain, %": (
        "Kontroles mainīgo izskaidrotā daļa: {y}, %",
        "Доля, объяснённая контрольными переменными: {y}, %"),
    "Control variables: {c:terms}.": ("Kontroles mainīgie: {c}.", "Контрольные переменные: {c}."),
    "N is the number of rows with both variables and every control variable; both correlations of a "
    "row are of the same people.": (
        "N ir skaits rindām, kurās ir abi mainīgie un visi kontroles mainīgie; abas rindas korelācijas "
        "ir par tiem pašiem cilvēkiem.",
        "N — число строк, где есть обе переменные и все контрольные; обе корреляции строки относятся "
        "к одним и тем же людям."),
    "Every p of the table is one family: {how:adjustment}; {n:n} tests.": (
        "Visas tabulas p vērtības ir viena saime: {how}; testu skaits – {n}.",
        "Все p-значения таблицы — одно семейство: {how}; проверок — {n}."),
    "Partial Spearman’s ρ is the partial correlation of the ranks.": (
        "Parciālais Spīrmena ρ ir rangu parciālā korelācija.",
        "Частный ρ Спирмена — частная корреляция рангов."),
    "Partial Pearson’s r and the rank correlation of residuals are other quantities.": (
        "Parciālais Pīrsona r un atlikumu rangu korelācija ir citi lielumi.",
        "Частный r Пирсона и ранговая корреляция остатков — другие величины."),
    "The control variables explain more than 90% of {y:terms}: little is left to correlate, and the "
    "result depends on small differences.": (
        "Kontroles mainīgie izskaidro vairāk par 90% no {y}: korelācijai paliek maz, un rezultāts "
        "atkarīgs no nelielām atšķirībām.",
        "Контрольные переменные объясняют больше 90% от {y}: для корреляции остаётся мало, и "
        "результат зависит от небольших различий."),
    "Not calculated: {what:s}": ("Nav aprēķināts: {what}", "Не рассчитано: {what}"),
    "{y}: at least {k:n} complete rows are needed with {c:n} control variables (found {n:n})": (
        "{y}: ja kontroles mainīgo skaits ir {c}, vajag vismaz tik pilnu rindu: {k} (ir {n})",
        "{y}: при числе контрольных переменных {c} нужно не меньше полных строк: {k} (есть {n})"),
    "{y}: {name} has the same value in every complete row": (
        "{y}: mainīgajam {name} visās pilnajās rindās ir viena un tā pati vērtība",
        "{y}: у {name} во всех полных строках одно и то же значение"),
    "{y}: {name} is determined by {c:terms} in these rows": (
        "{y}: šajās rindās {name} pilnībā nosaka {c}", "{y}: в этих строках {name} определяется через {c}"),
    "{y}: the control variables determine {name}; nothing is left of it": (
        "{y}: kontroles mainīgie pilnībā nosaka {name}; no tā nekas nepaliek",
        "{y}: контрольные переменные полностью определяют {name}; от неё ничего не остаётся"),
    "The rows of the table rest on different numbers of people, because values are missing in "
    "different variables.": (
        "Tabulas rindas balstās uz atšķirīgu cilvēku skaitu, jo vērtību trūkst dažādos mainīgajos.",
        "Строки таблицы опираются на разное число людей, потому что значения пропущены в разных "
        "переменных."),
    "Holding a variable constant is not an experiment: other causes can remain, and a control "
    "variable that both variables influence creates a relation of its own.": (
        "Nemainīgi turēts mainīgais nav eksperiments: var palikt citi cēloņi, un kontroles mainīgais, "
        "ko ietekmē abi mainīgie, pats rada sakarību.",
        "Удерживать переменную постоянной — не эксперимент: другие причины могут остаться, а "
        "контрольная переменная, на которую влияют обе, сама создаёт связь."),
    "{x} and {y}: not calculated.": ("{x} un {y}: nav aprēķināts.", "{x} и {y}: не рассчитано."),
    "A partial correlation is an association among people who are alike in the control variables as "
    "far as straight lines describe it; it does not show a cause.": (
        "Parciālā korelācija ir saistība starp cilvēkiem, kuriem kontroles mainīgie ir vienādi, ciktāl "
        "to apraksta taisnas līnijas; cēloni tā nerāda.",
        "Частная корреляция — связь среди людей с одинаковыми контрольными переменными, насколько её "
        "описывают прямые линии; причины она не показывает."),
    # ------------------------------- groups and a question with several answers
    "Comparison of the groups of “{group:own}”": (
        "Grupu “{group}” salīdzinājums", "Сравнение групп «{group}»"),
    "The whole question": ("Viss jautājums", "Весь вопрос"),
    "{answer:own}: difference {a:own} − {b:own}, percentage points": (
        "{answer}: starpība {a} − {b}, procentpunkti", "{answer}: разность {a} − {b}, процентные пункты"),
    "{answer:own}: Cramér’s V": ("{answer}: Kramēra V", "{answer}: V Крамера"),
    "Whole question: sum of the χ² of the answers": (
        "Viss jautājums: atbilžu χ² summa", "Весь вопрос: сумма χ² ответов"),
    "Whole question: corrected statistic": (
        "Viss jautājums: koriģētā statistika", "Весь вопрос: исправленная статистика"),
    "Whole question: corrected degrees of freedom": (
        "Viss jautājums: koriģētās brīvības pakāpes", "Весь вопрос: исправленные степени свободы"),
    "Each answer is compared between the groups as selected or not selected, one person counted "
    "once: n = {n:n}.": (
        "Katra atbilde salīdzināta starp grupām kā izvēlēta vai neizvēlēta, katrs cilvēks skaitīts "
        "vienreiz: n = {n}.",
        "Каждый ответ сравнивается между группами как выбранный или невыбранный, каждый человек учтён "
        "один раз: n = {n}."),
    "p of an answer: {how:t}.": ("Atbildes p: {how}.", "p ответа: {how}."),
    "All answers are one family: {how:adjustment}; {k:n} tests.": (
        "Visas atbildes ir viena saime: {how}; testu skaits – {k}.",
        "Все ответы — одно семейство: {how}; проверок — {k}."),
    "Whole question: whether every answer has the same share in all groups (multiple marginal "
    "independence).": (
        "Viss jautājums: vai katrai atbildei visās grupās ir vienāda daļa (visu atbilžu marginālā "
        "neatkarība).",
        "Весь вопрос: одинакова ли доля каждого ответа во всех группах (маргинальная независимость "
        "всех ответов)."),
    "Not tested, because everyone or nobody selected it: {answers:own}.": (
        "Nav pārbaudīts, jo to izvēlējās visi vai neviens: {answers}.",
        "Не проверено, потому что это выбрали все или никто: {answers}."),
    "Below 5 the χ² distribution is a poor approximation: choose the permutation test.": (
        "Zem 5 χ² sadalījums ir slikta aproksimācija: izvēlieties permutāciju testu.",
        "Ниже 5 распределение χ² — плохое приближение: выберите перестановочный критерий."),
    "The groups must be different people.": (
        "Grupās jābūt dažādiem cilvēkiem.", "В группах должны быть разные люди."),
    "A difference between groups does not show why it is there.": (
        "Atšķirība starp grupām nerāda, kāpēc tā ir.",
        "Различие между группами не показывает, почему оно есть."),
    "Whole question: corrected χ² = {x:n}, df = {df:n}, {p:p}.": (
        "Viss jautājums: koriģētais χ² = {x}, df = {df}, {p}.",
        "Весь вопрос: исправленный χ² = {x}, df = {df}, {p}."),
    "Whole question: χ² = {x:n}, {p:p}.": (
        "Viss jautājums: χ² = {x}, {p}.", "Весь вопрос: χ² = {x}, {p}."),
    "After the adjustment for the number of answers the groups differ at the .05 level in: "
    "{answers:own}.": (
        "Pēc korekcijas par atbilžu skaitu pie nozīmības līmeņa .05 grupas atšķiras šajās "
        "atbildēs: {answers}.",
        "После поправки на число ответов на уровне значимости .05 группы различаются в "
        "ответах: {answers}."),
    "After the adjustment for the number of answers no single answer differs between the groups at "
    "the .05 level.": (
        "Pēc korekcijas par atbilžu skaitu pie nozīmības līmeņa .05 neviena atsevišķa atbilde "
        "starp grupām neatšķiras.",
        "После поправки на число ответов на уровне значимости .05 ни один отдельный ответ не "
        "различается между группами."),
    "This does not show that the groups answer alike.": (
        "Tas nepierāda, ka grupas atbild vienādi.", "Это не доказывает, что группы отвечают одинаково."),
    # ------------------------------------------- how a p or an interval was found
    "sample SD (n - 1)": ("izlases SD (n - 1)", "выборочное SD (n - 1)"),
    "one-sample Student t test, {side:sided}, df = {df:n}": (
        "vienas izlases Stjūdenta t tests, {side}, df = {df}",
        "одновыборочный t-критерий Стьюдента, {side}, df = {df}"),
    "t distribution, df = n - 1": ("t sadalījums, df = n - 1", "t-распределение, df = n - 1"),
    "non-central t distribution": ("necentrālais t sadalījums", "нецентральное t-распределение"),
    "non-central χ² distribution": ("necentrālais χ² sadalījums", "нецентральное распределение χ²"),
    "Wilcoxon signed-rank test, {side:sided}, exact distribution of the observed ranks": (
        "Vilkoksona zīmju rangu tests, {side}, novēroto rangu eksaktais sadalījums",
        "критерий знаковых рангов Уилкоксона, {side}, точное распределение наблюдаемых рангов"),
    "Wilcoxon signed-rank test, {side:sided}, normal approximation corrected for ties": (
        "Vilkoksona zīmju rangu tests, {side}, normālā aproksimācija ar vienādo rangu korekciju",
        "критерий знаковых рангов Уилкоксона, {side}, нормальное приближение с поправкой на "
        "одинаковые ранги"),
    "signed-rank test turned round, conservative with ties": (
        "apvērsts zīmju rangu tests, piesardzīgs, ja ir vienādi rangi",
        "обращённый критерий знаковых рангов, осторожен при одинаковых рангах"),
    "jackknife variance, logit scale": (
        "dispersija, izlaižot pa vienam pārim, logit skala",
        "дисперсия с исключением по одной паре, шкала логит"),
    "exact binomial test, {side:sided}": (
        "eksaktais binomiālais tests, {side}", "точный биномиальный критерий, {side}"),
    "exact, from the ordered values": (
        "eksakts, no sakārtotajām vērtībām", "точный, по упорядоченным значениям"),
    "Clopper–Pearson, exact": ("Klopera–Pīrsona, eksakts", "Клоппера–Пирсона, точный"),
    "Clopper–Pearson limits as odds, exact": (
        "Klopera–Pīrsona robežas kā izredzes, eksakts", "границы Клоппера–Пирсона как шансы, точный"),
    "z test with the pooled share (Pearson’s χ² without correction), {side:sided}": (
        "z tests ar kopējo daļu (Pīrsona χ² bez korekcijas), {side}",
        "z-критерий с объединённой долей (χ² Пирсона без поправки), {side}"),
    "Fisher’s exact test, {side:sided}": (
        "Fišera eksaktais tests, {side}", "точный критерий Фишера, {side}"),
    "Newcombe hybrid score interval": (
        "Ņūkomba hibrīdais intervāls", "гибридный интервал Ньюкомба"),
    "Newcombe square-and-add interval for pairs": (
        "Ņūkomba intervāls pāriem", "интервал Ньюкомба для пар"),
    "Koopman asymptotic score interval": (
        "Kūpmana asimptotiskais intervāls", "асимптотический интервал Купмана"),
    "Miettinen–Nurminen asymptotic score interval": (
        "Mietinena–Nurminena asimptotiskais intervāls",
        "асимптотический интервал Миеттинена–Нурминена"),
    "a zero in the table; 95% CI [{low:n}, {high:n}]": (
        "tabulā ir nulle; 95% TI [{low}, {high}]", "в таблице есть ноль; 95% ДИ [{low}, {high}]"),
    "the interval has no upper limit": (
        "intervālam nav augšējās robežas", "у интервала нет верхней границы"),
    "{kind:mcnemar}, {side:sided}": ("{kind}, {side}", "{kind}, {side}"),
    "Pearson’s χ² distribution": ("Pīrsona χ² sadalījums", "распределение χ² Пирсона"),
    "simulation of {n:n} samples of the expected distribution, seed {seed:n}": (
        "simulācija ar {n} izlasēm no sagaidāmā sadalījuma, sākumvērtība {seed}",
        "симуляция: {n} выборок из ожидаемого распределения, зерно {seed}"),
    "χ² is too small for an interval": (
        "χ² ir par mazu, lai dotu intervālu", "χ² слишком мал, чтобы дать интервал"),
    "complete rows for each pair": ("pilnās rindas katram pārim", "полные строки для каждой пары"),
    "Fisher z transformation with n − k − 3": (
        "Fišera z transformācija ar n − k − 3", "z-преобразование Фишера с n − k − 3"),
    "percentile bootstrap, {n:n} resamples of rows, seed {seed:n}": (
        "procentiļu butstraps, {n} atkārtotas rindu izlases, sākumvērtība {seed}",
        "процентильный бутстреп, {n} повторных выборок строк, зерно {seed}"),
    "two-sided t test with n − 2 − k degrees of freedom": (
        "divpusējs t tests ar n − 2 − k brīvības pakāpēm",
        "двусторонний t-критерий с n − 2 − k степенями свободы"),
    "two-sided t test with n − 2 − k degrees of freedom, an approximation for ranks": (
        "divpusējs t tests ar n − 2 − k brīvības pakāpēm, rangiem aptuvens",
        "двусторонний t-критерий с n − 2 − k степенями свободы, для рангов приближённый"),
    "Rao–Scott second-order correction": (
        "Rao–Skota otrās kārtas korekcija", "поправка Рао–Скотта второго порядка"),
    "{n:n} permutations of the groups, seed {seed:n}": (
        "grupu permutācijas: {n}, sākumvērtība {seed}", "перестановок групп: {n}, зерно {seed}"),
    # ------------------------------------------------------------------ figures
    "Bars show how many people have each value.": (
        "Stabiņi rāda, cik cilvēkiem ir katra vērtība.",
        "Столбцы показывают, у скольких людей каждое значение."),
    "The dashed line is the reference value; the point is the estimate with its 95% interval.": (
        "Pārtrauktā līnija ir atsauces vērtība; punkts ir novērtējums ar tā 95% intervālu.",
        "Пунктир — опорное значение; точка — оценка с её 95% интервалом."),
    "Bars are percentages; lines are individual 95% intervals (Wilson).": (
        "Stabiņi rāda procentus, līnijas – individuālus 95% intervālus (Vilsona).",
        "Столбцы — проценты, линии — индивидуальные 95% интервалы (Уилсона)."),
    "The dashed line is the reference percentage.": (
        "Pārtrauktā līnija ir atsauces procents.", "Пунктир — опорный процент."),
    "The same people stand in both bars, so the intervals do not show whether the change is "
    "significant: the test does.": (
        "Abos stabiņos ir tie paši cilvēki, tāpēc intervāli nerāda, vai izmaiņa ir nozīmīga: to rāda "
        "tests.",
        "В обоих столбцах одни и те же люди, поэтому интервалы не показывают, значимо ли изменение: "
        "это показывает критерий."),
    "Bars are observed percentages with individual 95% intervals (Wilson); diamonds are the expected "
    "percentages.": (
        "Stabiņi rāda novērotos procentus ar individuāliem 95% intervāliem (Vilsona), rombi – "
        "sagaidāmos procentus.",
        "Столбцы — наблюдаемые проценты с индивидуальными 95% интервалами (Уилсона), ромбы — "
        "ожидаемые проценты."),
    "Points are partial correlations with individual 95% intervals; squares are the correlations of "
    "the same people without control variables.": (
        "Punkti ir parciālās korelācijas ar individuāliem 95% intervāliem; kvadrāti ir to pašu "
        "cilvēku korelācijas bez kontroles mainīgajiem.",
        "Точки — частные корреляции с индивидуальными 95% интервалами; квадраты — корреляции тех же "
        "людей без контрольных переменных."),
    "The dashed line marks no association.": (
        "Pārtrauktā līnija nozīmē, ka saistības nav.", "Пунктир означает отсутствие связи."),
    "A partial correlation does not show a cause.": (
        "Parciālā korelācija nerāda cēloni.", "Частная корреляция не показывает причины."),
    "Correlations with control variables held constant.": (
        "Korelācijas, nemainīgi turot kontroles mainīgos.",
        "Корреляции при постоянных контрольных переменных."),
    "Each point is a person.": ("Katrs punkts ir viens cilvēks.", "Каждая точка — один человек."),
    "Both axes show what is left of a variable after a linear regression on the control variables; "
    "the dashed line is the linear trend.": (
        "Abas asis rāda, kas no mainīgā paliek pēc lineārās regresijas uz kontroles mainīgajiem; "
        "pārtrauktā līnija ir lineārā tendence.",
        "Обе оси показывают, что остаётся от переменной после линейной регрессии на контрольные "
        "переменные; пунктир — линейный тренд."),
    "Both axes show what is left of the ranks of a variable after a linear regression on the ranks of "
    "the control variables; the dashed line is the linear trend.": (
        "Abas asis rāda, kas no mainīgā rangiem paliek pēc lineārās regresijas uz kontroles mainīgo "
        "rangiem; pārtrauktā līnija ir lineārā tendence.",
        "Обе оси показывают, что остаётся от рангов переменной после линейной регрессии на ранги "
        "контрольных переменных; пунктир — линейный тренд."),
    "The tests of the differences are in the tables.": (
        "Atšķirību testi ir tabulās.", "Проверки различий — в таблицах."),
    "Reference: {value:n}": ("Atsauce: {value}", "Опорное: {value}"),
    "Reference value: {value:n}": ("Atsauces vērtība: {value}", "Опорное значение: {value}"),
    "Mean: {value:n}": ("Vidējais: {value}", "Среднее: {value}"),
    "Median: {value:n}": ("Mediāna: {value}", "Медиана: {value}"),
    "Pseudomedian: {value:n}": ("Pseidomediāna: {value}", "Псевдомедиана: {value}"),
    "% of the values": ("% no vērtībām", "% от значений"),
    "Number of people": ("Cilvēku skaits", "Число людей"),
    "Without control variables": ("Bez kontroles mainīgajiem", "Без контрольных переменных"),
    "Holding the control variables constant": (
        "Nemainīgi turot kontroles mainīgos", "При постоянных контрольных переменных"),
    "{symbol:symbol} with {x}": ("{symbol} ar {x}", "{symbol} с {x}"),
    "{name}, residuals": ("{name}, atlikumi", "{name}, остатки"),
    "{name}, ranks, residuals": ("{name}, rangu atlikumi", "{name}, остатки рангов"),
}

WITH_INTERVALS: dict[str, tuple[str, str]] = {
    "Difference (M − {ref:n}) = {d:n}{i1}; Cohen’s d = {es:n}{i2}.": (
        "Starpība (M − {ref}) = {d}{i1}; Koena d = {es}{i2}.",
        "Разность (M − {ref}) = {d}{i1}; d Коэна = {es}{i2}."),
    "Pseudomedian = {m:n}{i1}.": ("Pseidomediāna = {m}{i1}.", "Псевдомедиана = {m}{i1}."),
    "Rank-biserial r = {r:n}{i1}; positive when the larger distances are above the reference value.": (
        "Rangu biseriālais r = {r}{i1}; pozitīvs, ja lielākie attālumi ir virs atsauces vērtības.",
        "Рангово-бисериальный r = {r}{i1}; положителен, если более далёкие значения выше опорного."),
    "{side:side} sign test compared the median of {name} (n = {n:n}, Mdn = {mdn:n}{i1}) with the "
    "reference value {ref:n}: {a:n} values above and {b:n} below it, {p:p}.": (
        "{side} zīmju tests salīdzināja mainīgā {name} mediānu (n = {n}, Mdn = {mdn}{i1}) ar atsauces "
        "vērtību {ref}: vērtības virs tās – {a}, zem tās – {b}, {p}.",
        "{side} критерий знаков сравнил медиану переменной {name} (n = {n}, Mdn = {mdn}{i1}) с опорным "
        "значением {ref}: значений выше него — {a}, ниже — {b}, {p}."),
    "Chi-square test of goodness of fit for {name}: χ²({df:n}, N = {n:n}) = {x:n}, {p:p}, Cohen’s w = "
    "{w:n}{i1}.": (
        "Hī kvadrāta atbilstības tests mainīgajam {name}: χ²({df}, N = {n}) = {x}, {p}, Koena w = "
        "{w}{i1}.",
        "Критерий согласия хи-квадрат для {name}: χ²({df}, N = {n}) = {x}, {p}, w Коэна = {w}{i1}."),
    "{x} and {y}, holding {c:terms} constant: {symbol:symbol}({df:n}) = {r:n}{i1}, {p:p}; without "
    "control variables {again:symbol} = {r0:n}.": (
        "{x} un {y}, nemainīgi turot {c}: {symbol}({df}) = {r}{i1}, {p}; bez kontroles mainīgajiem "
        "{again} = {r0}.",
        "{x} и {y} при постоянных {c}: {symbol}({df}) = {r}{i1}, {p}; без контрольных переменных "
        "{again} = {r0}."),
    "{x} and {y}, holding {c:terms} constant: {symbol:symbol}({df:n}) = {r:n}{i1}, {p:p} (adjusted); "
    "without control variables {again:symbol} = {r0:n}.": (
        "{x} un {y}, nemainīgi turot {c}: {symbol}({df}) = {r}{i1}, {p} (koriģētā); bez kontroles "
        "mainīgajiem {again} = {r0}.",
        "{x} и {y} при постоянных {c}: {symbol}({df}) = {r}{i1}, {p} (скорр.); без контрольных "
        "переменных {again} = {r0}."),
}

# The effect sizes of the methods that were there before, with the interval they
# have since; without one they stand in result_phrases.
ADDED_INTERVALS: dict[str, tuple[str, str]] = {
    "Hedges’ g (pooled SD) = {g:n}{i1} (descriptive standardized difference).": (
        "Hedžesa g (apvienotā SD) = {g}{i1} (aprakstoša standartizētā starpība).",
        "g Хеджеса (объединённое SD) = {g}{i1} (описательная стандартизованная разность)."),
    "Rank-biserial r = {r:n}{i1}; positive values indicate higher ranks in the first group.": (
        "Rangu biseriālais r = {r}{i1}; pozitīvas vērtības nozīmē augstākus rangus pirmajā grupā.",
        "Рангово-бисериальный r = {r}{i1}; положительные значения означают более высокие ранги в "
        "первой группе."),
    "A Pearson chi-square test of independence between {a} and {b} yielded χ²({df:n}, N = {n:n}) = "
    "{chi:n}, {p:p}, Cramér’s V = {v:n}{i1}.": (
        "Pīrsona hī kvadrāta neatkarības tests mainīgajiem {a} un {b}: χ²({df}, N = {n}) = {chi}, "
        "{p}, Kramēra V = {v}{i1}.",
        "Критерий независимости хи-квадрат Пирсона для {a} и {b}: χ²({df}, N = {n}) = {chi}, {p}, "
        "V Крамера = {v}{i1}."),
    "Cohen’s dz = {d:n}{i1}.": ("Koena dz = {d}{i1}.", "dz Коэна = {d}{i1}."),
    "Matched-pairs rank-biserial r = {r:n}{i1}.": (
        "Pāru rangu biseriālais r = {r}{i1}.", "Рангово-бисериальный r для пар = {r}{i1}."),
    "Descriptive η² = {e:n}{i1}  |  N = {n:n}  |  Groups = {k:n}": (
        "Aprakstošais η² = {e}{i1}  |  N = {n}  |  Grupas = {k}",
        "Описательная η² = {e}{i1}  |  N = {n}  |  Групп = {k}"),
    "{p:p}  |  Cramér’s V = {v:v}{i1}  |  N = {n:n}": (
        "{p}  |  Kramēra V = {v}{i1}  |  N = {n}", "{p}  |  V Крамера = {v}{i1}  |  N = {n}"),
    "{p:p}  |  Cohen’s dz = {d:n}{i1}  |  N = {n:n}": (
        "{p}  |  Koena dz = {d}{i1}  |  N = {n}", "{p}  |  dz Коэна = {d}{i1}  |  N = {n}"),
    "{p:p}  |  Matched-pairs rank-biserial r = {r:v}{i1}  |  N = {n:n}": (
        "{p}  |  Saistīto pāru rangu biseriālais r = {r}{i1}  |  N = {n}",
        "{p}  |  Рангово-бисериальный r для пар = {r}{i1}  |  N = {n}"),
}
_INTERVAL = ((", 95% CI [{{low{k}:n}}, {{high{k}:n}}]", ", 95% TI [{{low{k}}}, {{high{k}}}]",
              ", 95% ДИ [{{low{k}}}, {{high{k}}}]"), ("", "", ""))

# Words of the engine in one column (:data:`result_phrases.COLUMNS`).
COLUMNS: dict[str, dict[str, tuple[str, str]]] = {
    "Category": {"Total": ("Kopā", "Всего"),
                 "All other values": ("Visas pārējās vērtības", "Все остальные значения")},
    "Measure": {
        "Difference, percentage points": ("Starpība, procentpunkti", "Разность, процентные пункты"),
        "Ratio of the shares": ("Daļu attiecība", "Отношение долей"),
        "Odds ratio": ("Izredžu attiecība", "Отношение шансов")},
    "Measurement": {
        "Change, percentage points": ("Izmaiņa, procentpunkti", "Изменение, процентные пункты")},
}

# Lists of words a field can hold (:data:`result_phrases.WORDS`).
WORDS: dict[str, tuple[tuple[str, str, str], ...]] = {
    "side": (("A two-sided", "Divpusējs", "Двусторонний"),
             ("A one-sided (greater)", "Vienpusējs (lielāks)", "Односторонний (больше)"),
             ("A one-sided (less)", "Vienpusējs (mazāks)", "Односторонний (меньше)")),
    "sided": (("two-sided", "divpusējs", "двусторонний"),
              ("one-sided (greater)", "vienpusējs (lielāks)", "односторонний (больше)"),
              ("one-sided (less)", "vienpusējs (mazāks)", "односторонний (меньше)")),
    "one_sample": (
        ("One-sample t test", "Vienas izlases t tests", "Одновыборочный t-критерий"),
        ("One-sample Wilcoxon signed-rank test", "Vienas izlases Vilkoksona zīmju rangu tests",
         "Одновыборочный критерий знаковых рангов Уилкоксона"),
        ("Sign test", "Zīmju tests", "Критерий знаков")),
    "mcnemar": (
        ("exact binomial test of those who changed",
         "eksaktais binomiālais tests tiem, kuru atbilde mainījās",
         "точный биномиальный критерий для тех, у кого ответ изменился"),
        ("mid-p binomial test of those who changed",
         "mid-p binomiālais tests tiem, kuru atbilde mainījās",
         "биномиальный критерий mid-p для тех, у кого ответ изменился"),
        ("McNemar’s χ² without continuity correction",
         "Maknemara χ² bez nepārtrauktības korekcijas", "χ² Мак-Немара без поправки на непрерывность"),
        ("McNemar’s χ² with Edwards’ continuity correction",
         "Maknemara χ² ar Edvardsa nepārtrauktības korekciju",
         "χ² Мак-Немара с поправкой Эдвардса на непрерывность")),
    "partial": (("Partial Pearson’s r", "Parciālais Pīrsona r", "Частный r Пирсона"),
                ("Partial Spearman’s ρ", "Parciālais Spīrmena ρ", "Частный ρ Спирмена")),
}


def sentences() -> dict[str, tuple[str, str]]:
    """:data:`SENTENCES`, each text of :data:`WITH_INTERVALS` with and without
    its intervals, and those of :data:`ADDED_INTERVALS` with them."""
    found = dict(SENTENCES)
    for source, translations in (*WITH_INTERVALS.items(), *ADDED_INTERVALS.items()):
        places = re.findall(r"\{i\d\}", source)
        forms_of = _INTERVAL if source in WITH_INTERVALS else _INTERVAL[:1]
        for chosen in product(forms_of, repeat=len(places)):
            texts = []
            for language, text in enumerate((source, *translations)):
                for number, (place, forms) in enumerate(zip(places, chosen), start=1):
                    text = text.replace(place, forms[language].format(k=number))
                texts.append(text)
            found[texts[0]] = (texts[1], texts[2])
    return found
