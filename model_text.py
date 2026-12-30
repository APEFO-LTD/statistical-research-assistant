"""What the pages say of the models with categories (docs D55C), in English,
Latvian and Russian: ``TEXTS`` by key and ``LABELS`` for the names of the
registry (``workspace_methods``), as in ``essential_text``. The sentences of
the results are in ``model_phrases``.

LV/RU drafts: they need a native review before a release.
"""

from __future__ import annotations

TEXTS: dict[str, tuple[str, str, str]] = {
    # --------------------------------------------------------------- variables
    "role.categorical_predictors": ("Categorical predictors", "Kategoriāli prediktori",
                                    "Категориальные предикторы"),
    "role.group_first": ("First group variable", "Pirmais grupu mainīgais",
                         "Первая группирующая переменная"),
    "role.group_second": ("Second group variable", "Otrais grupu mainīgais",
                          "Вторая группирующая переменная"),
    "role.group_second_optional": (
        "Second group variable (optional): both together",
        "Otrs grupu mainīgais (pēc izvēles): abi kopā",
        "Вторая группирующая переменная (необязательно): обе вместе"),
    "vars.role.second": ("the second grouping variable", "otrais grupu mainīgais",
                         "вторая группирующая переменная"),
    # ------------------------------------------------------ why this method
    "why.logistic_model": (
        "{outcome} has two categories, so the model explains how the odds of one of them change. "
        "Categories enter against a reference category that you choose.",
        "{outcome} ir divas kategorijas, tāpēc modelis skaidro, kā mainās vienas kategorijas izredzes. "
        "Kategorijas tiek salīdzinātas ar atsauces kategoriju, ko izvēlaties jūs.",
        "У {outcome} две категории, поэтому модель объясняет, как меняются шансы одной из них. "
        "Категории сравниваются с опорной категорией, которую выбираете вы."),
    "why.factorial": (
        "Two grouping variables, {a} and {b}, are compared in one analysis. It also shows whether the "
        "difference by {a} depends on {b}.",
        "Vienā analīzē tiek salīdzināti divi grupu mainīgie: {a} un {b}. Tā arī parāda, vai {a} "
        "atšķirība ir atkarīga no {b}.",
        "Две группирующие переменные, {a} и {b}, сравниваются в одном анализе. Он показывает и то, "
        "зависит ли различие по {a} от {b}."),
    "alt.logistic_model": (
        "The same model with a test of each predictor as a whole, room for more than five predictors and "
        "for an interaction.",
        "Tas pats modelis ar katra prediktora kopējo testu; tajā var būt vairāk nekā pieci prediktori un "
        "mijiedarbība.",
        "Та же модель с проверкой каждого предиктора в целом; в ней может быть больше пяти предикторов и "
        "взаимодействие."),
    "alt.factorial": (
        "Two-way ANOVA: the means of every combination and the interaction of the two variables.",
        "Divfaktoru ANOVA: katras kombinācijas vidējie un abu mainīgo mijiedarbība.",
        "Двухфакторный ANOVA: средние каждого сочетания и взаимодействие двух переменных."),
    # ------------------------------------------------------ what is still to give
    "block.reference": (
        "Choose the reference category of {name}: the program does not choose it for you.",
        "Izvēlieties mainīgā {name} atsauces kategoriju: programma to neizvēlas jūsu vietā.",
        "Выберите опорную категорию переменной {name}: программа не выбирает её за вас."),
    "block.two_categories": (
        "{name}: categories in the data: {count}. The outcome of this model needs exactly two: join or "
        "leave out categories first (Data → Prepare).",
        "{name}: kategoriju skaits datos ir {count}. Šī modeļa rezultāta mainīgajam vajag tieši divas: "
        "vispirms apvienojiet vai izlaidiet kategorijas (Dati → Sagatavot).",
        "{name}: категорий в данных — {count}. Зависимой переменной этой модели нужно ровно две: сначала "
        "объедините или исключите категории (Данные → Подготовить)."),
    "block.group_count_factorial": (
        "{name}: groups in the data: {count}. This comparison needs 2–6 for each variable.",
        "{name}: grupu skaits datos ir {count}. Šim salīdzinājumam katram mainīgajam vajag 2–6.",
        "{name}: групп в данных — {count}. Для этого сравнения каждой переменной нужно 2–6."),
    "block.factorial_one_outcome": (
        "Two grouping variables work with one outcome at a time. Choose one outcome, or leave the second "
        "group variable empty.",
        "Divi grupu mainīgie darbojas ar vienu rezultāta mainīgo. Izvēlieties vienu vai atstājiet otro "
        "grupu mainīgo tukšu.",
        "Две группирующие переменные работают с одной зависимой переменной. Выберите одну или оставьте "
        "вторую группирующую переменную пустой."),
    "block.factorial_covariates": (
        "Covariates together with two grouping variables are not supported here. Leave one of them empty, "
        "or use the linear model with categorical covariates.",
        "Kovariāti kopā ar diviem grupu mainīgajiem šeit nav atbalstīti. Atstājiet vienu no tiem tukšu vai "
        "izmantojiet lineāro modeli ar kategoriāliem kovariātiem.",
        "Ковариаты вместе с двумя группирующими переменными здесь не поддерживаются. Оставьте что-то одно "
        "или используйте линейную модель с категориальными ковариатами."),
    "block.factorial_outcome": (
        "Two grouping variables need a quantitative outcome, and {name} is recorded as {level}. Compare one "
        "grouping variable at a time.",
        "Diviem grupu mainīgajiem vajag kvantitatīvu rezultāta mainīgo, bet {name} ir {level}. "
        "Salīdziniet pa vienam grupu mainīgajam.",
        "Двум группирующим переменным нужна количественная зависимая переменная, а {name} — {level}. "
        "Сравнивайте по одной группирующей переменной."),
    # ------------------------------------------------------------------ options
    "option.event": ("the event, that is, the category that the model explains",
                     "notikums, tas ir, kategorija, ko modelis skaidro",
                     "событие, то есть категория, которую объясняет модель"),
    "option.event.hint": (
        "An odds ratio above 1 means: this category is more frequent.",
        "Izredžu attiecība virs 1 nozīmē: šī kategorija ir biežāka.",
        "Отношение шансов больше 1 значит: эта категория встречается чаще."),
    "option.references": ("the reference categories", "atsauces kategorijas", "опорные категории"),
    "option.references.hint": (
        "Every other category is compared with it. A frequent category with a clear meaning suits best, "
        "such as “no treatment”.",
        "Ar to tiek salīdzināta katra cita kategorija. Vislabāk der bieža kategorija ar skaidru nozīmi, "
        "piemēram, “bez ārstēšanas”.",
        "С ней сравнивается каждая другая категория. Лучше всего подходит частая категория с ясным "
        "смыслом, например «без лечения»."),
    "option.reference_of": ("{name}: reference category", "{name}: atsauces kategorija",
                            "{name}: опорная категория"),
    "option.adjusted_of": ("the variable for the adjusted percentages", "mainīgais koriģētajiem procentiem",
                           "переменная для скорректированных процентов"),
    "option.adjusted_of.hint": (
        "How frequent the event is in each category when the other predictors are alike, and which "
        "categories differ.",
        "Cik bieži notikums sastopams katrā kategorijā, ja pārējie prediktori ir vienādi, un kuras "
        "kategorijas atšķiras.",
        "Насколько часто событие встречается в каждой категории при одинаковых остальных предикторах и "
        "какие категории различаются."),
    "option.weights": ("how the other categories are averaged", "kā aprēķināt vidējo pa pārējām kategorijām",
                       "как усреднять остальные категории"),
    "option.weights.hint": (
        "The same weight answers a question about the categories themselves; the frequency in the data, a "
        "question about people like those in the sample.",
        "Vienāds svars atbild uz jautājumu par pašām kategorijām; biežums datos – uz jautājumu par "
        "cilvēkiem, kādi ir izlasē.",
        "Одинаковый вес отвечает на вопрос о самих категориях; частота в данных — на вопрос о людях, таких "
        "же, как в выборке."),
    "option.squares": ("the sums of squares", "kvadrātu summas", "суммы квадратов"),
    "option.squares.hint": (
        "With the same number of people in every combination both give the same. Otherwise Type II suits a "
        "question without an expected interaction; Type III is what SPSS uses by default.",
        "Ja katrā kombinācijā ir vienāds cilvēku skaits, abi dod vienu un to pašu. Citādi II tips der "
        "jautājumam, kurā mijiedarbība nav gaidāma; III tipu pēc noklusējuma lieto SPSS.",
        "При одинаковом числе людей в каждом сочетании оба дают одно и то же. Иначе тип II подходит для "
        "вопроса, где взаимодействие не ожидается; тип III по умолчанию использует SPSS."),
    "option.focus": ("the variable whose categories are compared", "mainīgais, kura kategorijas salīdzina",
                     "переменная, категории которой сравниваются"),
}

LABELS: dict[str, tuple[str, str]] = {
    # -------------------------------------------------------- names and summaries
    "Logistic regression with categorical predictors": (
        "Loģistiskā regresija ar kategoriāliem prediktoriem",
        "Логистическая регрессия с категориальными предикторами"),
    "An outcome with two categories explained by quantitative and categorical predictors: odds ratios "
    "against reference categories that you choose, an optional product term and adjusted percentages.": (
        "Rezultāta mainīgā ar divām kategorijām modelis ar kvantitatīviem un kategoriāliem prediktoriem: "
        "izredžu attiecības pret jūsu izvēlētajām atsauces kategorijām, reizinājums pēc izvēles un "
        "koriģētie procenti.",
        "Модель зависимой переменной с двумя категориями по количественным и категориальным предикторам: "
        "отношения шансов относительно выбранных вами опорных категорий, произведение по желанию и "
        "скорректированные проценты."),
    "Two grouping variables (two-way ANOVA)": (
        "Divi grupu mainīgie (divfaktoru ANOVA)",
        "Две группирующие переменные (двухфакторный ANOVA)"),
    "A quantitative outcome by two grouping variables and their interaction, with the sums of squares that "
    "you choose, estimated means and their differences.": (
        "Kvantitatīvs rezultāta mainīgais pa diviem grupu mainīgajiem un to mijiedarbība, ar jūsu "
        "izvēlētajām kvadrātu summām, novērtētajiem vidējiem un to starpībām.",
        "Количественная зависимая переменная по двум группирующим переменным и их взаимодействию, с "
        "суммами квадратов, которые вы выберете, оценёнными средними и их разностями."),
    # ------------------------------------------------------------------- options
    "Event: the category that is explained": (
        "Notikums: kategorija, ko skaidro", "Событие: категория, которая объясняется"),
    "Reference categories": ("Atsauces kategorijas", "Опорные категории"),
    "Adjusted percentages of (optional)": (
        "Koriģētie procenti pēc (pēc izvēles)", "Скорректированные проценты по (необязательно)"),
    "How the other categories are averaged": (
        "Kā aprēķina vidējo pa pārējām kategorijām", "Как усредняются остальные категории"),
    "Every combination counts the same": (
        "Katrai kombinācijai vienāds svars", "У каждого сочетания одинаковый вес"),
    "As often as they occur in the data": (
        "Atbilstoši biežumam datos", "Как часто они встречаются в данных"),
    "Sums of squares": ("Kvadrātu summas", "Суммы квадратов"),
    "Type II: each variable after the other, without the interaction": (
        "II tips: katrs mainīgais pēc otra, bez mijiedarbības",
        "Тип II: каждая переменная после другой, без взаимодействия"),
    "Type III: with the interaction, every combination alike": (
        "III tips: ar mijiedarbību, visas kombinācijas vienlīdzīgas",
        "Тип III: со взаимодействием, все сочетания равноправны"),
    "Comparison of means": ("Vidējo salīdzinājums", "Сравнение средних"),
    "No comparison of means": ("Vidējos nesalīdzina", "Не сравнивать средние"),
    "Averaged over the other variable": (
        "Vidēji pa otra mainīgā kategorijām", "В среднем по другой переменной"),
    "Within each category of the other variable": (
        "Katrā otra mainīgā kategorijā", "Внутри каждой категории другой переменной"),
    "Whose categories are compared": ("Kura mainīgā kategorijas salīdzina", "Чьи категории сравниваются"),
    # ------------------------------------------------------------- confirmations
    "I chose the event, the reference categories and the predictors from theory or the research plan, not "
    "by their p-values": (
        "Es izvēlējos notikumu, atsauces kategorijas un prediktorus pēc teorijas vai pētījuma plāna, nevis "
        "pēc to p vērtībām",
        "Я выбрал(а) событие, опорные категории и предикторы по теории или плану исследования, а не по их "
        "p-значениям"),
    "I reviewed the independence of the observations, outliers and whether each quantitative predictor "
    "changes the log odds along a straight line": (
        "Es pārskatīju novērojumu neatkarību, izlēcējus un to, vai katrs kvantitatīvais prediktors izredžu "
        "logaritmu maina pa taisni",
        "Я проверил(а) независимость наблюдений, выбросы и то, меняет ли каждый количественный предиктор "
        "логарифм шансов по прямой"),
    "Every person is in one combination of the two variables, and the observations are independent": (
        "Katrs cilvēks ir vienā abu mainīgo kombinācijā, un novērojumi ir neatkarīgi",
        "Каждый человек входит в одно сочетание двух переменных, и наблюдения независимы"),
    "I reviewed the distributions, the spreads and the outliers in the combinations": (
        "Es pārskatīju sadalījumus, izkliedi un izlēcējus kombinācijās",
        "Я проверил(а) распределения, разброс и выбросы в сочетаниях"),
}
