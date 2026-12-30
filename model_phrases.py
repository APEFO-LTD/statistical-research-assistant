"""The words of the models with categories (docs D55C) in Latvian and Russian:
logistic regression with categorical predictors and two-way ANOVA.

Data only, in the notation and by the rules of :mod:`result_phrases`, which
reads it. A text of :data:`SITUATED` holds ``{where}``: nothing, or in brackets
the category or the value at which the categories are compared.
"""

from __future__ import annotations

SENTENCES: dict[str, tuple[str, str]] = {
    # ------------------------------------------------------- logistic regression
    "Logistic regression: “{event:own}” in {outcome}": (
        "Loģistiskā regresija: “{event}”, {outcome}", "Логистическая регрессия: «{event}», {outcome}"),
    "Odds ratios of “{event:own}” in {outcome}": (
        "Izredžu attiecības: “{event}”, {outcome}", "Отношения шансов: «{event}», {outcome}"),
    "Odds ratio of “{event:own}”": (
        "Izredžu attiecība: “{event}”", "Отношение шансов: «{event}»"),
    "Odds ratio of {x:terms}": ("Izredžu attiecība: {x}", "Отношение шансов: {x}"),
    "95% CI of the odds ratio": ("Izredžu attiecības 95% TI", "95% ДИ отношения шансов"),
    "Predictor": ("Prediktors", "Предиктор"),
    "Reference categories": ("Atsauces kategorijas", "Опорные категории"),
    "The model as a whole": ("Modelis kopumā", "Модель в целом"),
    "“{event:own}”, n": ("“{event}”, n", "«{event}», n"),
    "People with “{event:own}”": ("Cilvēki ar “{event}”", "Людей с «{event}»"),
    "AUC in this sample": ("AUC šajā izlasē", "AUC в этой выборке"),
    "Steps to convergence": ("Soļi līdz konverģencei", "Шагов до сходимости"),
    "Constant (b)": ("Konstante (b)", "Константа (b)"),
    "GVIF of {x:terms}": ("GVIF: {x}", "GVIF: {x}"),
    "All predictors together: χ²": ("Visi prediktori kopā: χ²", "Все предикторы вместе: χ²"),
    "{x:own} and its product: χ²": ("{x} un tā reizinājums: χ²", "{x} и её произведение: χ²"),
    "{x:own} and its product: df": ("{x} un tā reizinājums: df", "{x} и её произведение: df"),
    "{x:own}: χ²": ("{x}: χ²", "{x}: χ²"),
    "{x:own}: df": ("{x}: df", "{x}: df"),
    "Each predictor as a whole (likelihood ratio tests)": (
        "Katrs prediktors kopumā (ticamības attiecības testi)",
        "Каждый предиктор в целом (критерии отношения правдоподобия)"),
    "Likelihood ratio test with {df:n} df": (
        "Ticamības attiecības tests, df = {df}", "Критерий отношения правдоподобия, df = {df}"),
    "Wald z test": ("Valda z tests", "z-критерий Вальда"),
    "Wald interval of b": ("Valda intervāls koeficientam b", "Интервал Вальда для b"),
    "Wald interval of b, exponentiated": (
        "Valda intervāls koeficientam b, pārvērsts izredžu attiecībā",
        "Интервал Вальда для b, переведённый в отношение шансов"),
    "Wald interval of the log odds, as percentages": (
        "Valda intervāls izredžu logaritmam, pārvērsts procentos",
        "Интервал Вальда для логарифма шансов, переведённый в проценты"),
    "Adjusted percentages of “{event:own}” by {focus}": (
        "Koriģētie procenti: “{event}” pa {focus}", "Скорректированные проценты: «{event}» по {focus}"),
    "Adjusted %": ("Koriģētais %", "Скорректированный %"),
    "“{event:own}”, adjusted %": ("“{event}”, koriģētais %", "«{event}», скорректированный %"),
    "Comparison of the categories of {focus}: odds ratios of “{event:own}”": (
        "{focus} kategoriju salīdzinājums: “{event}” izredžu attiecības",
        "Сравнение категорий {focus}: отношения шансов «{event}»"),
    "The event is “{event:own}”: an odds ratio above 1 goes with more frequent events, below 1 with "
    "rarer ones.": (
        "Notikums ir “{event}”: izredžu attiecība virs 1 nozīmē biežākus notikumus, zem 1 – retākus.",
        "Событие — «{event}»: отношение шансов больше 1 соответствует более частым событиям, меньше 1 — "
        "более редким."),
    "An odds ratio is not a ratio of percentages.": (
        "Izredžu attiecība nav procentu attiecība.", "Отношение шансов — не отношение процентов."),
    "Each odds ratio holds the other predictors of the model constant.": (
        "Katra izredžu attiecība ir pie nemainīgiem pārējiem modeļa prediktoriem.",
        "Каждое отношение шансов относится к неизменным значениям остальных предикторов модели."),
    "It is an association and does not show a cause.": (
        "Tā ir saistība un neparāda cēloni.", "Это связь, и причины она не показывает."),
    "Rows left out because a value of the model is missing: {k:n} of {n:n}.": (
        "Rindas, kas izlaistas, jo trūkst kādas modeļa vērtības: {k} no {n}.",
        "Строки, исключённые из-за пропуска какого-либо значения модели: {k} из {n}."),
    "People in the smaller category of the outcome for each column of the model: {x:n}.": (
        "Cilvēku skaits rezultāta mainīgā mazākajā kategorijā uz katru modeļa kolonnu: {x}.",
        "Людей в меньшей категории зависимой переменной на каждый столбец модели: {x}."),
    "Below 10 the odds ratios can come out too far from 1 and their intervals can be unreliable.": (
        "Ja tas ir zem 10, izredžu attiecības var iznākt pārāk tālu no 1, un to intervāli var būt "
        "neuzticami.",
        "Если меньше 10, отношения шансов могут оказаться слишком далеко от 1, а их интервалы — "
        "ненадёжными."),
    "Hardly determined by these data: {x:terms}.": (
        "Šie dati izredžu attiecības gandrīz nenosaka: {x}.",
        "Эти данные почти не определяют отношения шансов: {x}."),
    "The predictors almost separate the outcomes there: the upper limit of the 95% interval of the "
    "odds ratio is more than 2500 times the lower one (for a quantitative predictor: per standard "
    "deviation, the others at their means).": (
        "Prediktori tur gandrīz pilnībā nošķir iznākumus: izredžu attiecības 95% intervāla augšējā "
        "robeža ir vairāk nekā 2500 reižu lielāka par apakšējo (kvantitatīvam prediktoram: uz vienu "
        "standartnovirzi, ja pārējie ir vidējā līmenī).",
        "Предикторы там почти полностью разделяют исходы: верхняя граница 95% интервала отношения "
        "шансов больше нижней более чем в 2500 раз (для количественного предиктора: на одно "
        "стандартное отклонение, при средних значениях остальных)."),
    "Do not read these odds ratios as sizes; join categories, or leave a predictor or the product "
    "out.": (
        "Nevērtējiet šīs izredžu attiecības kā lielumus; apvienojiet kategorijas vai izlaidiet kādu "
        "prediktoru vai reizinājumu.",
        "Не судите по этим отношениям шансов о величине связи; объедините категории или уберите "
        "предиктор либо произведение."),
    "Too large or too small to be written as a number: the odds ratio of {x:terms}.": (
        "Izredžu attiecība ir pārāk liela vai pārāk maza, lai to uzrakstītu kā skaitli: {x}.",
        "Отношение шансов слишком велико или слишком мало, чтобы записать его числом: {x}."),
    "b = {b:n} is too far from 0 to be turned into an odds ratio": (
        "b = {b} ir pārāk tālu no 0, lai to pārvērstu izredžu attiecībā",
        "b = {b} слишком далеко от 0, чтобы перевести его в отношение шансов"),
    "Give the predictors a unit and a zero that occur in the data.": (
        "Izvēlieties prediktoriem tādu mērvienību un tādu nulles punktu, kas datos ir sastopami.",
        "Выберите для предикторов такую единицу и такую точку нуля, которые встречаются в данных."),
    "Nobody has {x} = 0: its values run from {a:n} to {b:n}.": (
        "Nevienam {x} nav 0: vērtības ir no {a} līdz {b}.",
        "Ни у кого {x} не равно 0: значения от {a} до {b}."),
    "The odds ratios of {g} hold there and describe nobody in these data: mean-centre {x}, or read "
    "the adjusted percentages.": (
        "Mainīgā {g} izredžu attiecības attiecas uz šo punktu un šajos datos neapraksta nevienu: "
        "centrējiet {x} ap vidējo vai skatiet koriģētos procentus.",
        "Отношения шансов переменной {g} относятся к этой точке и никого в этих данных не "
        "описывают: центрируйте {x} по среднему или смотрите скорректированные проценты."),
    "The odds ratios of {g} hold there and describe nobody in these data: mean-centre {x}.": (
        "Mainīgā {g} izredžu attiecības attiecas uz šo punktu un šajos datos neapraksta nevienu: "
        "centrējiet {x} ap vidējo.",
        "Отношения шансов переменной {g} относятся к этой точке и никого в этих данных не "
        "описывают: центрируйте {x} по среднему."),
    "Categories with fewer than {m:n} people: {list:own}.": (
        "Kategorijas, kurās ir mazāk par {m} cilvēkiem: {list}.",
        "Категории, в которых меньше {m} человек: {list}."),
    "Their odds ratios are very uncertain.": (
        "To izredžu attiecības ir ļoti nenoteiktas.", "Их отношения шансов очень неточны."),
    "Hard to tell apart from the other predictors: {names:terms} (GVIF^(1/(2·df)) above {x:n}).": (
        "Grūti nošķirt no pārējiem prediktoriem: {names} (GVIF^(1/(2·df)) virs {x}).",
        "Трудно отделить от остальных предикторов: {names} (GVIF^(1/(2·df)) больше {x})."),
    "Their odds ratios are uncertain, whatever their p-values say.": (
        "To izredžu attiecības ir nenoteiktas neatkarīgi no p vērtībām.",
        "Их отношения шансов неточны, какими бы ни были p-значения."),
    "With a product, the odds ratio of each of its two predictors holds only where the other one is 0 "
    "or in its reference category.": (
        "Ja modelī ir reizinājums, katra tā prediktora izredžu attiecība der tikai tur, kur otrs ir 0 vai "
        "atsauces kategorijā.",
        "Если в модели есть произведение, отношение шансов каждого из двух его предикторов верно только "
        "там, где другой равен 0 или находится в опорной категории."),
    "Adjusted percentages come from the model.": (
        "Koriģētos procentus dod modelis.", "Скорректированные проценты даёт модель."),
    "Adjusted percentages come from the model, with the quantitative predictors at their means.": (
        "Koriģētos procentus dod modelis, kvantitatīvajiem prediktoriem esot vidējās vērtībās.",
        "Скорректированные проценты даёт модель при средних значениях количественных предикторов."),
    "The other category variables are averaged with every combination counting the same.": (
        "Pa pārējiem kategoriju mainīgajiem aprēķināts vidējais, katrai kombinācijai dodot vienādu "
        "svaru.",
        "По остальным категориальным переменным взято среднее с одинаковым весом каждого сочетания."),
    "The other category variables are averaged as often as their combinations occur in the data.": (
        "Pa pārējiem kategoriju mainīgajiem aprēķināts vidējais atbilstoši tam, cik bieži to kombinācijas "
        "ir datos.",
        "По остальным категориальным переменным взято среднее с учётом того, как часто их сочетания "
        "встречаются в данных."),
    "Intervals of the percentages and of their comparisons: individual, not adjusted for the number of "
    "tests.": (
        "Procentu un to salīdzinājumu intervāli: individuāli, nav koriģēti pēc testu skaita.",
        "Интервалы процентов и их сравнений: индивидуальные, без поправки на число проверок."),
    "McFadden R² and the AUC describe this sample; they do not say how well the model predicts new "
    "people.": (
        "McFadden R² un AUC apraksta šo izlasi; tie nepasaka, cik labi modelis prognozē jauniem "
        "cilvēkiem.",
        "R² Макфаддена и AUC описывают эту выборку; они не говорят, насколько хорошо модель предсказывает "
        "для новых людей."),
    "Logistic regression of “{event:own}” in {outcome}: N = {n:n}, people with “{event:own}”: {k:n}.": (
        "Loģistiskā regresija: “{event}”, {outcome}; N = {n}, cilvēki ar “{event}”: {k}.",
        "Логистическая регрессия: «{event}», {outcome}; N = {n}, людей с «{event}»: {k}."),
    "All predictors together: χ²({df:n}) = {x:n}, {p:p}, McFadden R² = {r:n}.": (
        "Visi prediktori kopā: χ²({df}) = {x}, {p}, McFadden R² = {r}.",
        "Все предикторы вместе: χ²({df}) = {x}, {p}, R² Макфаддена = {r}."),
    "{x:own} and its product: χ²({df:n}) = {c:n}, {p:p}.": (
        "{x} un tā reizinājums: χ²({df}) = {c}, {p}.", "{x} и её произведение: χ²({df}) = {c}, {p}."),
    "{x:own}: χ²({df:n}) = {c:n}, {p:p}.": (
        "{x}: χ²({df}) = {c}, {p}.", "{x}: χ²({df}) = {c}, {p}."),
    "{x}, one unit more: odds ratio of “{event:own}” = {r:n}, 95% CI [{low:n}, {high:n}], {p:p}.": (
        "{x}, par vienu vienību vairāk: “{event}” izredžu attiecība = {r}, 95% TI [{low}, {high}], {p}.",
        "{x}, на одну единицу больше: отношение шансов «{event}» = {r}, 95% ДИ [{low}, {high}], {p}."),
    "{x}, “{a:own}” against “{b:own}”: odds ratio of “{event:own}” = {r:n}, 95% CI [{low:n}, {high:n}], "
    "{p:p}.": (
        "{x}, “{a}” pret “{b}”: “{event}” izredžu attiecība = {r}, 95% TI [{low}, {high}], {p}.",
        "{x}, «{a}» относительно «{b}»: отношение шансов «{event}» = {r}, 95% ДИ [{low}, {high}], {p}."),
    "The odds ratios of {a} and {b} depend on one another, so no single number describes them.": (
        "{a} un {b} izredžu attiecības ir atkarīgas viena no otras, tāpēc tās neapraksta viens skaitlis.",
        "Отношения шансов {a} и {b} зависят друг от друга, поэтому одним числом их не описать."),
    "No two categories of {x} differ significantly at the .05 level.": (
        "Pie nozīmības līmeņa .05 neviena {x} kategoriju pāra atšķirība nav nozīmīga.",
        "На уровне значимости .05 никакие две категории {x} не различаются значимо."),
    "This does not show that they are the same.": (
        "Tas nepierāda, ka tās ir vienādas.", "Это не доказывает, что они одинаковы."),
    # -------------------------------------------------------------- two-way ANOVA
    "Two-way ANOVA: {y} by {a} and {b}": (
        "Divfaktoru ANOVA: {y} pa {a} un {b}", "Двухфакторный ANOVA: {y} по {a} и {b}"),
    "Two-way ANOVA of {y}, Type II sums of squares": (
        "Divfaktoru ANOVA: {y}, II tipa kvadrātu summas",
        "Двухфакторный ANOVA: {y}, суммы квадратов типа II"),
    "Two-way ANOVA of {y}, Type III sums of squares": (
        "Divfaktoru ANOVA: {y}, III tipa kvadrātu summas",
        "Двухфакторный ANOVA: {y}, суммы квадратов типа III"),
    "{y} by {a} and {b}": ("{y} pa {a} un {b}", "{y} по {a} и {b}"),
    "Sum of squares": ("Kvadrātu summa", "Сумма квадратов"),
    "Mean square": ("Vidējais kvadrāts", "Средний квадрат"),
    "95% CI of partial η²": ("Daļējā η² 95% TI", "95% ДИ частичной η²"),
    "Partial η² of {x:terms}": ("Daļējais η²: {x}", "Частичная η²: {x}"),
    "{x:own}: F({a:n}, {b:n})": ("{x}: F({a}, {b})", "{x}: F({a}, {b})"),
    "F test, Type II sums of squares": (
        "F tests, II tipa kvadrātu summas", "F-критерий, суммы квадратов типа II"),
    "F test, Type III sums of squares": (
        "F tests, III tipa kvadrātu summas", "F-критерий, суммы квадратов типа III"),
    "Non-central F distribution": ("Necentrālais F sadalījums", "Нецентральное F-распределение"),
    "Levene’s test (medians)": ("Levēna tests (mediānas)", "Критерий Левена (медианы)"),
    "Estimated means of {y} by {a}": (
        "Novērtētie vidējie: {y} pa {a}", "Оценённые средние: {y} по {a}"),
    "Estimated mean": ("Novērtētais vidējais", "Оценённое среднее"),
    "Differences of {y} between the categories of {a}": (
        "Starpības starp {a} kategorijām: {y}", "Разности между категориями {a}: {y}"),
    "t test with the spread within the combinations": (
        "t tests ar izkliedi kombināciju iekšienē", "t-критерий с разбросом внутри сочетаний"),
    "Mean of {y}": ("Vidējais: {y}", "Среднее: {y}"),
    "Every combination has the same number of people, so Type II and Type III sums of squares give the "
    "same result.": (
        "Katrā kombinācijā ir vienāds cilvēku skaits, tāpēc II un III tipa kvadrātu summas dod vienu un "
        "to pašu rezultātu.",
        "В каждом сочетании одинаковое число людей, поэтому суммы квадратов типа II и типа III дают один и "
        "тот же результат."),
    "Type II sums of squares test each variable after the other one, as if there were no interaction.": (
        "II tipa kvadrātu summas pārbauda katru mainīgo pēc otra, pieņemot, ka mijiedarbības nav.",
        "Суммы квадратов типа II проверяют каждую переменную после другой, как если бы взаимодействия не "
        "было."),
    "Type III sums of squares test each variable after the other one and the interaction; every "
    "combination counts the same, however many people are in it.": (
        "III tipa kvadrātu summas pārbauda katru mainīgo pēc otra un mijiedarbības; katrai kombinācijai ir "
        "vienāds svars neatkarīgi no cilvēku skaita tajā.",
        "Суммы квадратов типа III проверяют каждую переменную после другой и взаимодействия; у каждого "
        "сочетания одинаковый вес, сколько бы людей в нём ни было."),
    "With an interaction the difference between the categories of one variable depends on the other: look "
    "at the means of the combinations before writing about one variable alone.": (
        "Ja ir mijiedarbība, viena mainīgā kategoriju atšķirība ir atkarīga no otra: pirms rakstāt tikai "
        "par vienu mainīgo, apskatiet kombināciju vidējos.",
        "При взаимодействии различие категорий одной переменной зависит от другой: прежде чем писать "
        "только об одной переменной, посмотрите на средние сочетаний."),
    "The smallest combination has n = {k:n}: its mean is very uncertain.": (
        "Mazākajā kombinācijā n = {k}: tās vidējais ir ļoti nenoteikts.",
        "В наименьшем сочетании n = {k}: его среднее очень неточно."),
    "Smallest combination: n = {a:n}; largest: n = {b:n}.": (
        "Mazākā kombinācija: n = {a}; lielākā: n = {b}.",
        "Наименьшее сочетание: n = {a}; наибольшее: n = {b}."),
    "With such unequal combinations, unequal spreads can distort the F tests.": (
        "Ja kombinācijas ir tik nevienādas, nevienāda izkliede var izkropļot F testus.",
        "При столь неравных сочетаниях неодинаковый разброс может исказить F-критерии."),
    "Levene’s test: the spreads of the combinations differ, and the F tests assume equal ones.": (
        "Levēna tests: kombināciju izkliede atšķiras, bet F testi pieņem vienādu.",
        "Критерий Левена: разброс в сочетаниях различается, а F-критерии предполагают одинаковый."),
    "The estimated means average the categories of {x} with the same weight.": (
        "Novērtētie vidējie ir aprēķināti pa {x} kategorijām ar vienādu svaru.",
        "Оценённые средние усредняют категории {x} с одинаковым весом."),
    "The estimated means average the categories of {x} as often as they occur in the data.": (
        "Novērtētie vidējie ir aprēķināti pa {x} kategorijām atbilstoši to biežumam datos.",
        "Оценённые средние усредняют категории {x} так часто, как те встречаются в данных."),
    "The standard errors use the spread within all combinations together.": (
        "Standartkļūdās izmantota visu kombināciju kopīgā izkliede.",
        "Стандартные ошибки используют общий разброс внутри всех сочетаний."),
    "Intervals: individual, not adjusted for the number of tests.": (
        "Intervāli: individuāli, nav koriģēti pēc testu skaita.",
        "Интервалы: индивидуальные, без поправки на число проверок."),
    "A partial η² without an interval: F is smaller than chance alone would make it in 39 of 40 studies "
    "without any difference.": (
        "Daļējais η² bez intervāla: F ir mazāks, nekā nejaušība vien to radītu 39 no 40 pētījumiem bez "
        "atšķirības.",
        "Частичная η² без интервала: F меньше, чем дала бы одна случайность в 39 из 40 исследований без "
        "каких-либо различий."),
    "Two-way ANOVA of {y} by {a} and {b}, Type II sums of squares: N = {n:n}.": (
        "Divfaktoru ANOVA: {y} pa {a} un {b}, II tipa kvadrātu summas, N = {n}.",
        "Двухфакторный ANOVA: {y} по {a} и {b}, суммы квадратов типа II, N = {n}."),
    "Two-way ANOVA of {y} by {a} and {b}, Type III sums of squares: N = {n:n}.": (
        "Divfaktoru ANOVA: {y} pa {a} un {b}, III tipa kvadrātu summas, N = {n}.",
        "Двухфакторный ANOVA: {y} по {a} и {b}, суммы квадратов типа III, N = {n}."),
    "{x:own}: F({a:n}, {b:n}) = {f:n}, {p:p}, partial η² = {e:n}.": (
        "{x}: F({a}, {b}) = {f}, {p}, daļējais η² = {e}.",
        "{x}: F({a}, {b}) = {f}, {p}, частичная η² = {e}."),
    "{x:own}: F({a:n}, {b:n}) = {f:n}, {p:p}, partial η² = {e:n}, 95% CI [{low:n}, {high:n}].": (
        "{x}: F({a}, {b}) = {f}, {p}, daļējais η² = {e}, 95% TI [{low}, {high}].",
        "{x}: F({a}, {b}) = {f}, {p}, частичная η² = {e}, 95% ДИ [{low}, {high}]."),
    "The interaction is significant at .05: how {y} differs by {a} depends on {b}.": (
        "Mijiedarbība pie nozīmības līmeņa .05 ir nozīmīga: tas, kā {y} atšķiras pa {a}, ir atkarīgs no "
        "{b}.",
        "Взаимодействие значимо на уровне .05: то, как {y} различается по {a}, зависит от {b}."),
    "The interaction is not significant at .05.": (
        "Mijiedarbība pie nozīmības līmeņa .05 nav nozīmīga.",
        "Взаимодействие не значимо на уровне .05."),
    "This does not show that there is none.": (
        "Tas nepierāda, ka tās nav.", "Это не доказывает, что его нет."),
    # -------------------------------------------------------------------- figures
    "Note. Points are odds ratios with 95% intervals (Wald) on a logarithmic axis. The dashed line at 1 "
    "marks no association.": (
        "Piezīme. Punkti ir izredžu attiecības ar 95% intervāliem (Valda) uz logaritmiskas ass. Pārtrauktā "
        "līnija pie 1 nozīmē, ka saistības nav.",
        "Примечание. Точки — отношения шансов с 95% интервалами (Вальда) на логарифмической оси. Пунктирная "
        "линия у 1 означает отсутствие связи."),
    "An arrowhead marks an odds ratio beyond the axis.": (
        "Bultiņa apzīmē izredžu attiecību ārpus ass.",
        "Стрелка отмечает отношение шансов за пределами оси."),
    "Below: adjusted percentages from the model with individual 95% intervals.": (
        "Zemāk: modeļa koriģētie procenti ar individuāliem 95% intervāliem.",
        "Ниже: скорректированные проценты из модели с индивидуальными 95% интервалами."),
    "Note. Points are the means of the combinations with individual 95% intervals, from the spread within "
    "all combinations together.": (
        "Piezīme. Punkti ir kombināciju vidējie ar individuāliem 95% intervāliem, kas aprēķināti no visu "
        "kombināciju kopīgās izkliedes.",
        "Примечание. Точки — средние сочетаний с индивидуальными 95% интервалами по общему разбросу внутри "
        "всех сочетаний."),
    "Lines that are not parallel point to an interaction; its test is in the table.": (
        "Līnijas, kas nav paralēlas, norāda uz mijiedarbību; tās tests ir tabulā.",
        "Непараллельные линии указывают на взаимодействие; его критерий — в таблице."),
}

_ODDS = "odds ratio = {r:n}, 95% CI [{low:n}, {high:n}], {p:p}"
_GAP = "difference = {d:n}, 95% CI [{low:n}, {high:n}], {p:p}"
SITUATED: dict[str, tuple[str, str]] = {
    "“{event:own}” in “{a:own}”, adjusted %{where}": (
        "“{event}”, “{a}”, koriģētais %{where}", "«{event}», «{a}», скорректированный %{where}"),
    "Odds ratio “{a:own}” / “{b:own}”{where}": (
        "Izredžu attiecība “{a}” / “{b}”{where}", "Отношение шансов «{a}» / «{b}»{where}"),
    "Estimated mean of {y} in “{a:own}”{where}": (
        "Novērtētais vidējais: {y}, “{a}”{where}", "Оценённое среднее: {y}, «{a}»{where}"),
    "Difference “{a:own}” − “{b:own}”{where}": (
        "Starpība “{a}” − “{b}”{where}", "Разность «{a}» − «{b}»{where}"),
    **{f"At the .05 level “{{event:own}}” is {word} frequent in “{{a:own}}” than in “{{b:own}}”{{where}}: "
       f"{_ODDS}{adjusted}.": (
        f"Pie nozīmības līmeņa .05 “{{event}}” grupā “{{a}}” ir {lv} nekā grupā “{{b}}”{{where}}: izredžu "
        f"attiecība = {{r}}, 95% TI [{{low}}, {{high}}], {{p}}{lv_adjusted}.",
        f"На уровне значимости .05 «{{event}}» {ru} встречается в группе «{{a}}», чем в группе "
        f"«{{b}}»{{where}}: отношение шансов = {{r}}, 95% ДИ [{{low}}, {{high}}], {{p}}{ru_adjusted}.")
       for word, lv, ru in (("more", "biežāk", "чаще"), ("less", "retāk", "реже"))
       for adjusted, lv_adjusted, ru_adjusted in (
           ("", "", ""), (" (adjusted)", " (koriģētā)", " (скорр.)"))},
    **{f"At the .05 level the mean of {{y}} is {word} in “{{a:own}}” than in “{{b:own}}”{{where}}: "
       f"{_GAP}{adjusted}.": (
        f"Pie nozīmības līmeņa .05 {{y}} vidējais grupā “{{a}}” ir {lv} nekā grupā “{{b}}”{{where}}: "
        f"starpība = {{d}}, 95% TI [{{low}}, {{high}}], {{p}}{lv_adjusted}.",
        f"На уровне значимости .05 среднее {{y}} в группе «{{a}}» {ru}, чем в группе «{{b}}»{{where}}: "
        f"разность = {{d}}, 95% ДИ [{{low}}, {{high}}], {{p}}{ru_adjusted}.")
       for word, lv, ru in (("higher", "lielāks", "выше"), ("lower", "mazāks", "ниже"))
       for adjusted, lv_adjusted, ru_adjusted in (
           ("", "", ""), (" (adjusted)", " (koriģētā)", " (скорр.)"))},
}

# Where the categories are compared: a value of a quantitative predictor, a
# category of the other variable, or everywhere.
_AT = (("mean − 1 SD", "vidējais − 1 SD", "среднее − 1 SD"), ("mean", "vidējais", "среднее"),
       ("mean + 1 SD", "vidējais + 1 SD", "среднее + 1 SD"))
WHERE = (*(tuple(f" ({{at{kind}}} = {words})" for kind, words in zip((":own", "", ""), row)) for row in _AT),
         (" ({at:own})", " ({at})", " ({at})"), ("", "", ""))

# What stands in the cells of a table: the first column of the predictors, the
# column "Where", and the row of the spread within the combinations.
CELLS: dict[str, tuple[str, str]] = {
    "{x:own} and its product": ("{x} un tā reizinājums", "{x} и её произведение"),
    # A category as a predictor: in the figure, and where a model is refused.
    "{x} = {a:own} (vs {b:own})": ("{x} = {a} (pret {b})", "{x} = {a} (относительно {b})"),
    **{f"{{at:own}} = {en}": (f"{{at}} = {lv}", f"{{at}} = {ru}") for en, lv, ru in _AT},
}
COLUMNS: dict[str, dict[str, tuple[str, str]]] = {
    "Effect": {"Within the combinations": ("Kombināciju iekšienē", "Внутри сочетаний")},
}


def sentences() -> dict[str, tuple[str, str]]:
    """:data:`SENTENCES`, and each text of :data:`SITUATED` in every situation."""
    found = {**SENTENCES, **CELLS}              # a figure says them too
    for source, translations in SITUATED.items():
        for forms in WHERE:
            texts = [text.replace("{where}", form) for text, form in zip((source, *translations), forms)]
            found[texts[0]] = (texts[1], texts[2])
    return found
