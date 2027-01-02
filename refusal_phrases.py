"""Why an analysis was not calculated, in Latvian and Russian: the sentences
with which the methods of docs D55 refuse data that they cannot answer about.

Data only, in the notation and by the rules of :mod:`result_phrases`, which
reads it. What the page itself asks for first (a role, a level, a choice, a
confirmation) is not here: those are texts of the interface. Of the methods from
before D55 only the reasons that D55D wrote anew are here: predictors that
cannot be told apart, and separated outcomes. Their other reasons stay in English.
"""

from __future__ import annotations

SENTENCES: dict[str, tuple[str, str]] = {
    # -------------------------------------- every regression model (docs D55D)
    "Predictors are perfectly collinear, or so nearly that only rounding tells them apart: "
    "{x:terms}.": (
        "Prediktori ir pilnīgi kolineāri vai gandrīz pilnīgi: tos atšķir tikai noapaļošana ({x}).",
        "Предикторы полностью коллинеарны или почти полностью: их различает только округление ({x})."),
    "Remove redundant columns.": (
        "Izlaidiet lieko mainīgo.", "Уберите лишнюю переменную."),
    "If the values of one are large and differ little, subtract a typical value from it first.": (
        "Ja kādam no tiem vērtības ir lielas un maz atšķiras, vispirms atņemiet no tām tipisku vērtību.",
        "Если у одного из них значения велики и мало различаются, сначала вычтите из них типичное "
        "значение."),
    "(A category that occurs only together with another is such a column too.)": (
        "(Tā ir arī tad, ja kāda kategorija ir sastopama tikai kopā ar citu.)",
        "(Так бывает и тогда, когда одна категория встречается только вместе с другой.)"),
    "The values of {x:terms} are too large next to those of the other predictors to be calculated "
    "together with them.": (
        "Mainīgā {x} vērtības ir pārāk lielas salīdzinājumā ar pārējiem prediktoriem, lai tos varētu "
        "aprēķināt kopā.",
        "Значения {x} слишком велики рядом с остальными предикторами, чтобы вычислить их вместе."),
    "Use a larger unit, for example millions.": (
        "Izmantojiet lielāku mērvienību, piemēram, miljonus.",
        "Возьмите более крупную единицу, например миллионы."),
    "The equation of {y:terms} ({x:terms}) cannot be calculated.": (
        "Mainīgā {y} vienādojumu ({x}) nevar aprēķināt.",
        "Уравнение для {y} ({x}) вычислить нельзя."),
    "Perfect separation: a predictor completely distinguishes the outcome classes ({x:terms}).": (
        "Pilnīga separācija: prediktors pilnībā nošķir iznākuma klases ({x}).",
        "Полное разделение: предиктор полностью разделяет классы исхода ({x})."),
    "Perfect separation: predictors together completely distinguish the outcome classes ({x:terms}).": (
        "Pilnīga separācija: prediktori kopā pilnībā nošķir iznākuma klases ({x}).",
        "Полное разделение: предикторы вместе полностью разделяют классы исхода ({x})."),
    "Robust standard errors (HC3) cannot be calculated: {n:n} person(s) alone decide a coefficient, as "
    "the only one of a category or the only one with another value, and nothing is left over for them.": (
        "Robustās standartkļūdas (HC3) nevar aprēķināt: cilvēki, kas vieni paši nosaka kādu koeficientu, jo "
        "ir vienīgie savā kategorijā vai vienīgie ar citu vērtību: {n}, un viņiem nekas nepaliek pāri.",
        "Устойчивые стандартные ошибки (HC3) вычислить нельзя: людей, которые одни определяют коэффициент, "
        "потому что они единственные в категории или только у них другое значение: {n}, и остатка у них нет."),
    "Join the category with another one, or leave the variable out.": (
        "Apvienojiet kategoriju ar citu vai izlaidiet mainīgo.",
        "Объедините категорию с другой или уберите переменную."),
    "Quasi-complete separation: predictors split people with the event from those without it "
    "({x:terms}).": (
        "Gandrīz pilnīga separācija: prediktori nošķir cilvēkus ar notikumu no cilvēkiem bez tā ({x}).",
        "Почти полное разделение: предикторы отделяют людей с событием от людей без него ({x})."),
    "Standard logistic MLE is not reliable.": (
        "Parastais loģistiskās regresijas novērtējums tad nav ticams.",
        "Обычная оценка логистической регрессии тогда ненадёжна."),
    # ------------------------------------------------------------- the values
    "{x} holds text, not numbers.": (
        "Mainīgajā {x} ir teksts, nevis skaitļi.", "В переменной {x} текст, а не числа."),
    "At least three values are required; {x} has {n:n}.": (
        "Vajag vismaz trīs vērtības; mainīgajā {x} to skaits ir {n}.",
        "Нужно не меньше трёх значений; в переменной {x} их {n}."),
    "At least five values are required; {x} has {n:n}.": (
        "Vajag vismaz piecas vērtības; mainīgajā {x} to skaits ir {n}.",
        "Нужно не меньше пяти значений; в переменной {x} их {n}."),
    "All values of {x} are the same, so its mean cannot be tested.": (
        "Visas mainīgā {x} vērtības ir vienādas, tāpēc tā vidējo nevar pārbaudīt.",
        "Все значения {x} одинаковы, поэтому среднее проверить нельзя."),
    "The Wilcoxon signed-rank test needs at least five values that differ from the reference value; "
    "{x} has {n:n}.": (
        "Vilkoksona zīmju rangu testam vajag vismaz piecas vērtības, kas atšķiras no atsauces "
        "vērtības; mainīgajā {x} to skaits ir {n}.",
        "Критерию знаковых рангов Уилкоксона нужно не меньше пяти значений, отличных от опорного; "
        "в переменной {x} их {n}."),
    "The sign test needs at least five values that differ from the reference value; {x} has {n:n}.": (
        "Zīmju testam vajag vismaz piecas vērtības, kas atšķiras no atsauces vērtības; mainīgajā {x} "
        "to skaits ir {n}.",
        "Критерию знаков нужно не меньше пяти значений, отличных от опорного; в переменной {x} их "
        "{n}."),
    # ------------------------------------------------------- shares and McNemar
    "“{c:own}” is not a category of {x}.": (
        "“{c}” nav mainīgā {x} kategorija.", "«{c}» — не категория переменной {x}."),
    "Exactly two groups with an answer are required; {x} has {n:n}.": (
        "Vajag tieši divas grupas ar atbildēm; mainīgajā {x} to skaits ir {n}.",
        "Нужны ровно две группы с ответами; в переменной {x} их {n}."),
    "At least three people per group are required.": (
        "Katrā grupā vajag vismaz trīs cilvēkus.", "В каждой группе нужно не меньше трёх человек."),
    "Everyone or no one in both groups has “{c:own}”, so there is nothing to compare.": (
        "Abās grupās “{c}” ir visiem vai nevienam, tāpēc nav ko salīdzināt.",
        "В обеих группах «{c}» у всех или ни у кого, поэтому сравнивать нечего."),
    "McNemar’s test compares two categories; {x} and {y} have {n:n}.": (
        "Maknemara tests salīdzina divas kategorijas; mainīgajos {x} un {y} to skaits ir {n}.",
        "Критерий Мак-Немара сравнивает две категории; в {x} и {y} их {n}."),
    "Combine categories only for a reason from the study, or use another method.": (
        "Apvienojiet kategorijas tikai tad, ja tam ir pamats pētījumā, vai izmantojiet citu metodi.",
        "Объединяйте категории, только если для этого есть основание в исследовании, или выберите "
        "другой метод."),
    "At least five complete pairs are required; there are {n:n}.": (
        "Vajag vismaz piecus pilnus pārus; to skaits ir {n}.",
        "Нужно не меньше пяти полных пар; их {n}."),
    "The χ² versions of McNemar’s test are two-sided.": (
        "Maknemara testa χ² varianti ir divpusēji.", "Варианты χ² критерия Мак-Немара двусторонние."),
    "For a one-sided hypothesis choose the exact or the mid-p test.": (
        "Vienpusējai hipotēzei izvēlieties eksakto vai mid-p testu.",
        "Для односторонней гипотезы выберите точный критерий или mid-p."),
    # ------------------------------------------------------- partial correlation
    "{x} has the same value in every complete row, so it cannot be held constant.": (
        "Mainīgajam {x} visās pilnajās rindās ir viena un tā pati vērtība, tāpēc to nevar turēt "
        "nemainīgu.",
        "У переменной {x} во всех полных строках одно и то же значение, поэтому удерживать её "
        "постоянной нельзя."),
    "The control variable {x} is determined by {c:terms}: leave one of them out.": (
        "Kontroles mainīgo {x} pilnībā nosaka {c}: vienu no tiem izlaidiet.",
        "Контрольная переменная {x} полностью определяется через {c}: уберите одну из них."),
    "at least {k:n} complete rows are needed with {c:n} control variables (found {n:n})": (
        "ja kontroles mainīgo skaits ir {c}, vajag vismaz tik pilnu rindu: {k} (ir {n})",
        "при числе контрольных переменных {c} нужно не меньше полных строк: {k} (есть {n})"),
    "{x} has the same value in every complete row": (
        "mainīgajam {x} visās pilnajās rindās ir viena un tā pati vērtība",
        "у {x} во всех полных строках одно и то же значение"),
    "{x} is determined by {c:terms} in these rows": (
        "šajās rindās {x} pilnībā nosaka {c}", "в этих строках {x} определяется через {c}"),
    "the control variables determine {x}; nothing is left of it": (
        "kontroles mainīgie pilnībā nosaka {x}; no tā nekas nepaliek",
        "контрольные переменные полностью определяют {x}; от неё ничего не остаётся"),
    # ------------------------------------------------------------ both models
    "No row has a value of every variable of the model.": (
        "Nevienā rindā nav visu modeļa mainīgo vērtību.",
        "Ни в одной строке нет значений всех переменных модели."),
    "{x} has no variation among the complete cases.": (
        "Pilnajās rindās mainīgā {x} vērtības nemainās.", "В полных строках значения {x} не меняются."),
    "{x} has only one category among the complete cases.": (
        "Pilnajās rindās mainīgajam {x} ir tikai viena kategorija.",
        "В полных строках у {x} только одна категория."),
    "{x} has {k:n} categories; at most {m:n} are supported.": (
        "Mainīgā {x} kategoriju skaits ir {k}; atļauts ne vairāk kā {m}.",
        "У {x} категорий {k}; допускается не больше {m}."),
    "{x} has {k:n} categories; at most {m:n} are supported here.": (
        "Mainīgā {x} kategoriju skaits ir {k}; šeit atļauts ne vairāk kā {m}.",
        "У {x} категорий {k}; здесь допускается не больше {m}."),
    "Is it really a category variable?": (
        "Vai tas tiešām ir kategoriāls mainīgais?", "Это действительно категориальная переменная?"),
    "Nobody with a value of every variable of the model is in the reference category “{c:own}” of "
    "{x}.": (
        "Mainīgā {x} atsauces kategorijā “{c}” nav neviena cilvēka ar visu modeļa mainīgo vērtībām.",
        "В опорной категории «{c}» переменной {x} нет ни одного человека со значениями всех "
        "переменных модели."),
    "Choose another one.": ("Izvēlieties citu.", "Выберите другую."),
    "The predictors determine one another (for example a category that occurs only together with "
    "another).": (
        "Prediktori pilnībā nosaka cits citu (piemēram, kategorija, kas sastopama tikai kopā ar citu).",
        "Предикторы полностью определяют друг друга (например, категория встречается только вместе с "
        "другой)."),
    "Remove one of them.": ("Vienu no tiem izņemiet.", "Уберите один из них."),
    # ------------------------------------------------------- logistic regression
    "The outcome needs exactly two categories; {x} has {n:n}.": (
        "Rezultāta mainīgajam vajag tieši divas kategorijas; mainīgajā {x} to skaits ir {n}.",
        "Зависимой переменной нужны ровно две категории; в {x} их {n}."),
    "Recode it first.": ("Vispirms to pārkodējiet.", "Сначала перекодируйте её."),
    "Choose which category of {x} is the event.": (
        "Izvēlieties, kura mainīgā {x} kategorija ir notikums.",
        "Выберите, какая категория переменной {x} — событие."),
    "The model has {k:n} columns; at most {m:n} are supported.": (
        "Modeļa kolonnu skaits ir {k}; atļauts ne vairāk kā {m}.",
        "В модели столбцов {k}; допускается не больше {m}."),
    "Too few people for this model: {n:n} in the smaller category of the outcome, and {k:n} columns "
    "need at least {m:n}.": (
        "Šim modelim cilvēku ir par maz: rezultāta mazākajā kategorijā to skaits ir {n}, bet, ja "
        "kolonnu skaits ir {k}, vajag vismaz {m}.",
        "Для этой модели слишком мало людей: в меньшей категории исхода их {n}, а при числе столбцов "
        "{k} нужно не меньше {m}."),
    "Leave out predictors or join categories.": (
        "Izlaidiet daļu prediktoru vai apvienojiet kategorijas.",
        "Уберите часть предикторов или объедините категории."),
    "Complete separation: predictors split the people with the event from those without it, and these "
    "odds ratios have no finite estimate: {x:terms}.": (
        "Pilnīga separācija: prediktori pilnībā nošķir cilvēkus ar notikumu no cilvēkiem bez tā, un "
        "šīm izredžu attiecībām nav galīga novērtējuma: {x}.",
        "Полное разделение: предикторы полностью отделяют людей с событием от людей без него, и у "
        "этих отношений шансов нет конечной оценки: {x}."),
    "Quasi-complete separation: predictors split the people with the event from those without it, and "
    "these odds ratios have no finite estimate: {x:terms}.": (
        "Gandrīz pilnīga separācija: prediktori nošķir cilvēkus ar notikumu no cilvēkiem bez tā, un "
        "šīm izredžu attiecībām nav galīga novērtējuma: {x}.",
        "Почти полное разделение: предикторы отделяют людей с событием от людей без него, и у этих "
        "отношений шансов нет конечной оценки: {x}."),
    "Join categories or leave a predictor out; a penalized model needs another program.": (
        "Apvienojiet kategorijas vai izlaidiet kādu prediktoru; modelim ar soda funkciju vajag citu "
        "programmu.",
        "Объедините категории или уберите предиктор; для модели со штрафом нужна другая программа."),
    "The check for separation did not finish; inspect the predictors.": (
        "Separācijas pārbaude netika pabeigta; pārbaudiet prediktorus.",
        "Проверка на разделение не завершилась; проверьте предикторы."),
    "The model could not be estimated: its predictors determine one another.": (
        "Modeli nevarēja novērtēt: tā prediktori pilnībā nosaka cits citu.",
        "Модель не удалось оценить: её предикторы полностью определяют друг друга."),
    "Maximum likelihood did not converge in {n:n} steps.": (
        "Maksimālās ticamības metode nekonverģēja; soļu skaits: {n}.",
        "Метод максимального правдоподобия не сошёлся; число шагов: {n}."),
    # ----------------------------------------------------------- two-way ANOVA
    "{x} needs at least three different values.": (
        "Mainīgajam {x} vajag vismaz trīs dažādas vērtības.",
        "У переменной {x} должно быть не меньше трёх разных значений."),
    "Every combination of the two variables needs at least two people.": (
        "Katrā abu mainīgo kombinācijā vajag vismaz divus cilvēkus.",
        "В каждом сочетании двух переменных нужно не меньше двух человек."),
    "The values do not vary within the combinations.": (
        "Kombinācijās vērtības neatšķiras.", "Внутри сочетаний значения не различаются."),
    "Some combination of {a} and {b} has nobody in it, so the interaction and the means cannot be "
    "estimated.": (
        "Kādā {a} un {b} kombinācijā nav neviena cilvēka, tāpēc mijiedarbību un vidējos nevar "
        "novērtēt.",
        "В каком-то сочетании {a} и {b} нет ни одного человека, поэтому взаимодействие и средние "
        "оценить нельзя."),
    "Join categories, or compare one variable at a time.": (
        "Apvienojiet kategorijas vai salīdziniet pa vienam mainīgajam.",
        "Объедините категории или сравнивайте по одной переменной."),
    # -------------------------------------------- a question with several answers
    "At least two groups of “{x:own}” with answers are needed.": (
        "Vajag vismaz divas “{x}” grupas ar atbildēm.",
        "Нужны не меньше двух групп «{x}» с ответами."),
    "Within every group all people gave the same answers.": (
        "Katrā grupā visi atbildēja vienādi.", "Внутри каждой группы все ответили одинаково."),
    "The Rao–Scott correction needs differences within a group: compare the groups by permutations.": (
        "Rao–Skota korekcijai vajag atšķirības grupas iekšienē: salīdziniet grupas ar permutācijām.",
        "Поправке Рао–Скотта нужны различия внутри группы: сравните группы перестановками."),
    "Everyone gave the same answers, so there is nothing to compare.": (
        "Visi atbildēja vienādi, tāpēc nav ko salīdzināt.",
        "Все ответили одинаково, поэтому сравнивать нечего."),
    "Groups are compared among people who answered.": (
        "Grupas salīdzina starp cilvēkiem, kas atbildēja.", "Группы сравнивают среди тех, кто ответил."),
    "Someone without an answer has not refused every answer: choose another base for the "
    "percentages.": (
        "Cilvēks bez atbildes nav noraidījis visas atbildes: izvēlieties citu procentu bāzi.",
        "Человек без ответа не отверг все варианты: выберите другую базу процентов."),
}
