"""The words of the analysis engine in Latvian and Russian (docs D35).

Data only; :mod:`result_language` reads it. Each key is a text as the engine
writes it, a whole sentence, a table head or a label, and its value the same
text in Latvian and Russian. A field ``{x}`` stands for a name the researcher
gave (or several); a letter after a colon says what else a field holds:

``{n:n}`` a number, ``{v:v}`` a value such as ``< .001``, ``{p:p}`` a whole
statement ``p = .013``, ``{l:l}`` numbers in a list, ``{x:k}`` only a name the
report knows, ``{x:t}`` a text that is itself in this table, ``{x:s}`` several
of them with semicolons, ``{x:terms}`` and ``{x:plus}`` the terms of a model
with commas or plus signs, ``{x:names}``, ``{x:sizes}``, ``{x:parts}`` and
``{x:pairs}`` lists of names ("a, b and c", "a (n = 5), b (n = 6)", "a 3 of 9",
"a and b; a and c"), ``{x:own}`` the researcher's own words, and any other word
a list of :data:`WORDS`.

The translations keep to these rules:

* numbers are written as the engine writes them (``.05``, ``1,999``); the
  report's notation is applied afterwards (``number_style``);
* no sentence says more than the English one: nothing causal, no "proves"
  where the engine says "does not prove";
* a count stands apart from its noun ("izslēgti ieraksti: 4"), so that one
  sentence is right for every number;
* a researcher's name is never declined: it stands after a noun, in brackets
  or after a colon;
* the terms are those of the Handbook (``handbook/lv``, ``handbook/ru``).

LV/RU drafts: they need a native review by a methodologist before a release
(``docs/product/sai/DRAFT_TEXTS.md``). ``tests/test_result_language.py`` runs every method
and fails when a sentence of the engine has no translation here.
"""

from __future__ import annotations

from functools import lru_cache

import essential_phrases
import model_phrases
import refusal_phrases

# Sentences, titles, table heads and names of estimates: English → (LV, RU).
SENTENCES: dict[str, tuple[str, str]] = {
    # -------------------------------------------------- parts of a report text
    "APA 7-style reporting": ("Ziņojums APA 7 stilā", "Отчёт в стиле APA 7"),
    "Assumptions and cautions:": ("Pieņēmumi un brīdinājumi:", "Допущения и предостережения:"),
    "Assumptions and limitations:": ("Pieņēmumi un ierobežojumi:", "Допущения и ограничения:"),
    "Important limitations:": ("Svarīgi ierobežojumi:", "Важные ограничения:"),
    "Methods:": ("Metodes:", "Методы:"),
    "Complete cases: {n:n}/{total:n}": (
        "Pilnie gadījumi: {n}/{total}", "Полные случаи: {n}/{total}"),
    "Complete cases: {n:n}/{total:n}.": (
        "Pilnie gadījumi: {n}/{total}.", "Полные случаи: {n}/{total}."),
    "Complete observations: {n:n}/{total:n}": (
        "Pilnie novērojumi: {n}/{total}", "Полные наблюдения: {n}/{total}"),
    "Outcome: {outcome} | Grouping variable: {group}": (
        "Rezultāta mainīgais: {outcome} | Grupu mainīgais: {group}",
        "Зависимая переменная: {outcome} | Группирующая переменная: {group}"),
    # Lines that are the same in every language: named here so that they are known.
    "{name}: {n:n}": ("{name}: {n}", "{name}: {n}"),
    "{name} = {n:n}": ("{name} = {n}", "{name} = {n}"),
    "{name}: n = {n:n}, M = {m:n}, SD = {sd:n}, Mdn = {mdn:n}": (
        "{name}: n = {n}, M = {m}, SD = {sd}, Mdn = {mdn}",
        "{name}: n = {n}, M = {m}, SD = {sd}, Mdn = {mdn}"),
    "{name}: n = {n:n}, M = {m:n}, SD = {sd:n}, Mdn = {mdn:n}, IQR = {iqr:n}": (
        "{name}: n = {n}, M = {m}, SD = {sd}, Mdn = {mdn}, IQR = {iqr}",
        "{name}: n = {n}, M = {m}, SD = {sd}, Mdn = {mdn}, IQR = {iqr}"),
    "{name}: M = {m:n}, SD = {sd:n}, Mdn = {mdn:n}": (
        "{name}: M = {m}, SD = {sd}, Mdn = {mdn}", "{name}: M = {m}, SD = {sd}, Mdn = {mdn}"),

    # ------------------------------------------------------ one variable
    "Descriptive: {variable}": (
        "Aprakstošā statistika: {variable}", "Описательная статистика: {variable}"),
    "Explore: {variable}": ("Sadalījuma izpēte: {variable}", "Изучение распределения: {variable}"),
    "{variable} | N = {n:n} | Missing = {missing:n}": (
        "{variable} | N = {n} | Trūkst = {missing}", "{variable} | N = {n} | Пропущено = {missing}"),
    "Mean = {mean:n} | Median = {median:n}": (
        "Vidējais = {mean} | Mediāna = {median}", "Среднее = {mean} | Медиана = {median}"),
    "SD = {sd:n} | Min = {low:n} | Max = {high:n}": (
        "SD = {sd} | Min. = {low} | Maks. = {high}", "SD = {sd} | Мин. = {low} | Макс. = {high}"),
    "{variable} | {scale:scale} | Missing = {missing:n}": (
        "{variable} | {scale} | Trūkst = {missing}", "{variable} | {scale} | Пропущено = {missing}"),
    "(missing): {n:n}": ("(trūkst): {n}", "(пропущено): {n}"),
    "Showing only 15 most common categories.": (
        "Parādītas tikai 15 biežākās kategorijas.", "Показаны только 15 самых частых категорий."),
    "Interpretation: these numbers describe the loaded sample only.": (
        "Interpretācija: šie skaitļi apraksta tikai ielādēto izlasi.",
        "Интерпретация: эти числа описывают только загруженную выборку."),
    "The histogram shows the observed distribution; it does not prove normality or "
    "population-level conclusions.": (
        "Histogramma rāda novēroto sadalījumu; tā nepierāda ne normalitāti, ne secinājumus par "
        "populāciju.",
        "Гистограмма показывает наблюдаемое распределение; она не доказывает ни нормальность, ни "
        "выводы о генеральной совокупности."),
    "Interpretation: the bars show response frequencies, not evidence of differences between "
    "groups.": (
        "Interpretācija: stabiņi rāda atbilžu biežumu, nevis pierāda grupu atšķirības.",
        "Интерпретация: столбцы показывают частоты ответов, а не доказывают различия между "
        "группами."),
    "For ordinal data, response order matters; for nominal data, categories have no natural "
    "numeric distance.": (
        "Ordināliem datiem svarīga ir atbilžu secība; nomināliem datiem starp kategorijām nav "
        "dabiska skaitliska attāluma.",
        "Для порядковых данных важен порядок ответов; у номинальных категорий нет естественного "
        "числового расстояния."),
    "Exploratory diagnostics (not automatic test selection)": (
        "Izpētes diagnostika (tests netiek izvēlēts automātiski)",
        "Поисковая диагностика (критерий не выбирается автоматически)"),
    "Variable: {variable}": ("Mainīgais: {variable}", "Переменная: {variable}"),
    "Grouping: none": ("Grupēšana: nav", "Группировка: нет"),
    "Grouping: {group}": ("Grupēšana: {group}", "Группировка: {group}"),
    "Descriptive statistics:": ("Aprakstošā statistika:", "Описательная статистика:"),
    "All observations: n = {n:n}, M = {m:n}, SD = {sd:n}, Mdn = {mdn:n}, IQR = {iqr:n}": (
        "Visi novērojumi: n = {n}, M = {m}, SD = {sd}, Mdn = {mdn}, IQR = {iqr}",
        "Все наблюдения: n = {n}, M = {m}, SD = {sd}, Mdn = {mdn}, IQR = {iqr}"),
    "Shapiro–Wilk W = {w:n}, {p:p}": (
        "Šapiro–Vilka W = {w}, {p}", "W Шапиро–Уилка = {w}, {p}"),
    "Median-centered Levene (Brown–Forsythe) = {w:n}, {p:p}": (
        "Levēna tests ar mediānu (Brauna–Forsaita) = {w}, {p}",
        "Критерий Левена по медиане (Брауна–Форсайта) = {w}, {p}"),
    "Visual checks and study design matter more than a single p-value.": (
        "Grafiku pārbaude un pētījuma plāns ir svarīgāki par vienu p vērtību.",
        "Визуальная проверка и дизайн исследования важнее одного p-значения."),
    "A nonsignificant Shapiro result does not prove normality.": (
        "Nenozīmīgs Šapiro–Vilka testa rezultāts nepierāda normalitāti.",
        "Незначимый результат критерия Шапиро–Уилка не доказывает нормальность."),
    "For paired tests examine WITHIN-PARTICIPANT difference scores separately.": (
        "Pāru testiem atsevišķi aplūkojiet viena dalībnieka vērtību starpības.",
        "Для парных критериев отдельно изучите разности значений одного участника."),
    "Shapiro p-value may be inaccurate for more than 5,000 values.": (
        "Ja vērtību ir vairāk nekā 5,000, Šapiro–Vilka p vērtība var būt neprecīza.",
        "Если значений больше 5,000, p-значение критерия Шапиро–Уилка может быть неточным."),
    "Shapiro–Wilk cannot be evaluated on constant values.": (
        "Ja visas vērtības ir vienādas, Šapiro–Vilka testu nevar aprēķināt.",
        "Если все значения одинаковы, критерий Шапиро–Уилка рассчитать нельзя."),
    "Shapiro–Wilk here uses group-mean-centered residuals as an exploratory check; dependence and "
    "design assumptions remain.": (
        "Šapiro–Vilka tests šeit kā izpētes pārbaude izmanto novirzes no grupu vidējiem; pieņēmumi "
        "par neatkarību un pētījuma plānu paliek spēkā.",
        "Критерий Шапиро–Уилка здесь служит поисковой проверкой отклонений от групповых средних; "
        "допущения о независимости и дизайне остаются в силе."),
    "Brown–Forsythe/Levene could not be calculated.": (
        "Levēna (Brauna–Forsaita) testu nevarēja aprēķināt.",
        "Критерий Левена (Брауна–Форсайта) рассчитать не удалось."),
    "Median-centered Levene (Brown–Forsythe) checks group spread; nonsignificance does not "
    "establish equal variances.": (
        "Levēna tests ar mediānu (Brauna–Forsaita) pārbauda grupu izkliedi; nenozīmīgs rezultāts "
        "nepierāda, ka dispersijas ir vienādas.",
        "Критерий Левена по медиане (Брауна–Форсайта) проверяет разброс в группах; незначимый "
        "результат не доказывает равенства дисперсий."),
    "Excluded {n:n} rows missing the outcome or group.": (
        "Izslēgtas rindas, kurās trūkst rezultāta mainīgā vai grupas vērtības: {n}.",
        "Исключено строк без значения зависимой переменной или группы: {n}."),

    # ------------------------------------------------------- Cronbach's alpha
    "Cronbach alpha": ("Kronbaha alfa", "Альфа Кронбаха"),
    "Internal consistency for the {k:n}-item scale was estimated as Cronbach’s α = {alpha:n}, "
    "95% CI [{low:n}, {high:n}], N = {n:n} complete cases.": (
        "Skalas iekšējā saskaņotība (apgalvojumu skaits: {k}): Kronbaha α = {alpha}, 95% TI "
        "[{low}, {high}], N = {n} (pilnie gadījumi).",
        "Внутренняя согласованность шкалы (число пунктов: {k}): α Кронбаха = {alpha}, 95% ДИ "
        "[{low}, {high}], N = {n} (полные случаи)."),
    "Interpretation (guideline only): {level:alpha}.": (
        "Interpretācija (tikai orientieris): {level}.", "Интерпретация (только ориентир): {level}."),
    "Data: {n:n} records, {excluded:n} excluded for missing item responses.": (
        "Dati: ieraksti – {n}, no tiem izslēgti, jo trūkst atbilžu, – {excluded}.",
        "Данные: записей — {n}, из них исключено из-за пропущенных ответов — {excluded}."),
    "α if item deleted (same complete-case sample)": (
        "α bez apgalvojuma (tie paši pilnie gadījumi)", "α без пункта (те же полные случаи)"),
    "Not available for this selection.": (
        "Šai izvēlei nav pieejams.", "Для этого выбора недоступно."),
    "Alpha describes internal consistency, not validity or unidimensionality.": (
        "Alfa raksturo iekšējo saskaņotību, nevis validitāti vai viendimensionalitāti.",
        "Альфа характеризует внутреннюю согласованность, а не валидность или одномерность."),
    "Confirm that the items measure one construct and that reverse-coded items were recoded before "
    "analysis.": (
        "Pārliecinieties, ka apgalvojumi mēra vienu konstruktu un ka apgrieztie apgalvojumi pirms "
        "analīzes ir pārkodēti.",
        "Убедитесь, что пункты измеряют один конструкт и что обратные пункты перекодированы до "
        "анализа."),
    "Listwise deletion excluded {n:n} respondents with missing item responses.": (
        "Izslēgti respondenti, kuriem trūkst kādas atbildes: {n}.",
        "Исключено респондентов с пропущенными ответами: {n}."),
    "This is a small sample; reliability estimates may be unstable.": (
        "Izlase ir maza; ticamības novērtējumi var būt nestabili.",
        "Выборка мала; оценки надёжности могут быть неустойчивы."),
    "Negative alpha suggests contradictory item covariances or a coding problem.": (
        "Negatīva alfa norāda uz pretrunīgām apgalvojumu kovariācijām vai kodēšanas kļūdu.",
        "Отрицательная альфа указывает на противоречивые ковариации пунктов или ошибку "
        "кодирования."),
    "A very high alpha can indicate redundant items; inspect item content.": (
        "Ļoti augsta alfa var nozīmēt, ka apgalvojumi atkārto cits citu; pārskatiet to saturu.",
        "Очень высокая альфа может означать, что пункты повторяют друг друга; просмотрите их "
        "содержание."),

    # -------------------------------------------------------- McDonald's omega
    "McDonald omega and item diagnostics": (
        "Makdonalda omega un apgalvojumu diagnostika", "Омега Макдональда и диагностика пунктов"),
    "APA 7-style scale reliability / item analysis (researcher review required)": (
        "Skalas ticamība un apgalvojumu analīze APA 7 stilā (pētniekam jāpārskata)",
        "Надёжность шкалы и анализ пунктов в стиле APA 7 (требует проверки исследователем)"),
    "Selected items: {k:n} | N = {n:n}/{total:n} listwise complete cases": (
        "Izvēlētie apgalvojumi: {k} | N = {n}/{total} (pilnie gadījumi)",
        "Выбрано пунктов: {k} | N = {n}/{total} (полные случаи)"),
    "One-factor standardized McDonald’s ω = {omega:n} (maximum-likelihood Pearson factor model).": (
        "Viena faktora standartizētā Makdonalda ω = {omega} (faktoru modelis no Pīrsona "
        "korelācijām, maksimālās ticamības metode).",
        "Однофакторная стандартизованная ω Макдональда = {omega} (факторная модель по корреляциям "
        "Пирсона, метод максимального правдоподобия)."),
    "First/second eigenvalues = {first:n} / {second:n}; largest residual Pearson correlation "
    "magnitude = {r:n}.": (
        "Pirmā un otrā īpašvērtība = {first} / {second}; lielākā atlikumu Pīrsona korelācija pēc "
        "moduļa = {r}.",
        "Первое и второе собственные значения = {first} / {second}; наибольшая по модулю "
        "остаточная корреляция Пирсона = {r}."),
    "This does not test or confirm unidimensionality or validity.": (
        "Tas nepārbauda un nepierāda ne viendimensionalitāti, ne validitāti.",
        "Это не проверяет и не доказывает ни одномерность, ни валидность."),
    "95% bootstrap percentile CI [{low:n}, {high:n}] ({ok:n}/{all:n} valid case-resampling refits; "
    "seed {seed:n}).": (
        "95% butstrapa procentiļu TI [{low}, {high}] (derīgi atkārtotie novērtējumi: {ok}/{all}; "
        "sākumvērtība {seed}).",
        "95% процентильный бутстреп-ДИ [{low}, {high}] (пригодных повторных оценок: {ok}/{all}; "
        "зерно {seed})."),
    "No confidence interval calculated (bootstrap optional).": (
        "Ticamības intervāls nav aprēķināts (butstrapu var ieslēgt).",
        "Доверительный интервал не рассчитан (бутстреп можно включить)."),
    "Item diagnostics (on the same complete-case participants):": (
        "Apgalvojumu diagnostika (tie paši dalībnieki ar pilnām atbildēm):",
        "Диагностика пунктов (те же участники с полными ответами):"),
    "This is standardized one-factor omega, estimated from Pearson correlations with "
    "maximum-likelihood common factor analysis.": (
        "Tā ir standartizēta viena faktora omega, kas novērtēta no Pīrsona korelācijām ar "
        "maksimālās ticamības faktoru analīzi.",
        "Это стандартизованная однофакторная омега, оценённая по корреляциям Пирсона факторным "
        "анализом методом максимального правдоподобия."),
    "This coefficient assumes an approximately one-factor congeneric structure and uncorrelated "
    "item residuals; those assumptions are NOT established by obtaining a numerical omega.": (
        "Koeficients pieņem, ka ir aptuveni viens faktors (kongenēra struktūra) un apgalvojumu "
        "atlikumi nekorelē; tas, ka omega ir aprēķināta, šos pieņēmumus nepierāda.",
        "Коэффициент предполагает приблизительно один фактор (конгенерическую структуру) и "
        "некоррелированные остатки пунктов; то, что омега рассчитана, эти допущения не доказывает."),
    "Raw Likert categories are treated as numeric for Pearson correlations.": (
        "Pīrsona korelācijām Likerta skalas atbildes uztvertas kā skaitļi.",
        "Для корреляций Пирсона ответы по шкале Лайкерта приняты за числа."),
    "Ordinal/polychoric reliability is not calculated.": (
        "Ordinālā (polihoriskā) ticamība nav aprēķināta.",
        "Порядковая (полихорическая) надёжность не рассчитана."),
    "Confirm that items describe ONE construct and have matching scoring direction; use Data "
    "preparation to reverse-code keyed items.": (
        "Pārliecinieties, ka apgalvojumi apraksta vienu konstruktu un ir vērtēti vienā virzienā; "
        "apgrieztos apgalvojumus pārkodējiet datu sagatavošanā.",
        "Убедитесь, что пункты описывают один конструкт и оценены в одном направлении; обратные "
        "пункты перекодируйте при подготовке данных."),
    "Corrected Pearson and rank-based Spearman item-rest correlations use the same "
    "listwise-complete sample.": (
        "Apgalvojuma korelācijas ar pārējo summu (Pīrsona un Spīrmena) aprēķinātas tiem pašiem "
        "pilnajiem gadījumiem.",
        "Корреляции пункта с суммой остальных (Пирсона и Спирмена) рассчитаны по одним и тем же "
        "полным случаям."),
    "A low correlation invites item review, not automatic item removal.": (
        "Zema korelācija ir iemesls apgalvojumu pārskatīt, nevis automātiski izņemt.",
        "Низкая корреляция — повод пересмотреть пункт, а не автоматически убрать его."),
    "The default point estimate has no confidence interval.": (
        "Parastajam punkta novērtējumam ticamības intervāla nav.",
        "У обычной точечной оценки доверительного интервала нет."),
    "An optional nonparametric complete-case percentile bootstrap can estimate a 95% interval but "
    "does not validate the factor model.": (
        "95% intervālu var novērtēt ar neparametrisku procentiļu butstrapu no pilnajiem "
        "gadījumiem, bet faktoru modeli tas neapstiprina.",
        "95% интервал можно оценить непараметрическим процентильным бутстрепом по полным случаям, "
        "но факторную модель это не подтверждает."),
    "Omega measures estimated internal consistency, NOT validity, unidimensionality or clinical "
    "diagnostic accuracy.": (
        "Omega raksturo iekšējo saskaņotību, nevis validitāti, viendimensionalitāti vai klīniskās "
        "diagnostikas precizitāti.",
        "Омега характеризует внутреннюю согласованность, а не валидность, одномерность или "
        "точность клинической диагностики."),
    "{n:n} participants excluded listwise for missing item data.": (
        "Izslēgti dalībnieki, kuriem trūkst kādas atbildes: {n}.",
        "Исключено участников с пропущенными ответами: {n}."),
    "Small complete sample; factor loadings and omega may be unstable.": (
        "Pilno gadījumu ir maz; faktoru slodzes un omega var būt nestabilas.",
        "Полных случаев мало; факторные нагрузки и омега могут быть неустойчивы."),
    "At least one corrected item-rest correlation is NEGATIVE.": (
        "Vismaz viena apgalvojuma korelācija ar pārējo summu ir negatīva.",
        "Хотя бы одна корреляция пункта с суммой остальных отрицательна."),
    "Check reverse coding and construct consistency before interpretation.": (
        "Pirms interpretācijas pārbaudiet apgriezto apgalvojumu pārkodēšanu un konstrukta "
        "vienotību.",
        "До интерпретации проверьте перекодировку обратных пунктов и единство конструкта."),
    "At least one factor loading points opposite the main factor.": (
        "Vismaz viena faktora slodze ir vērsta pretēji galvenajam faktoram.",
        "Хотя бы одна факторная нагрузка направлена против основного фактора."),
    "Inspect the item; do not silently invert its score.": (
        "Pārskatiet apgalvojumu; neapgrieziet tā vērtības, par to nepaziņojot.",
        "Просмотрите пункт; не переворачивайте его баллы молча."),
    "Large off-diagonal reproduced-correlation residual (> .15) suggests this one-factor "
    "approximation may fit poorly.": (
        "Liela starpība starp novēroto un modeļa korelāciju (> .15) norāda, ka viena faktora "
        "modelis datiem var slikti atbilst.",
        "Большое расхождение наблюдаемой и модельной корреляций (> .15) говорит о том, что "
        "однофакторная модель может плохо описывать данные."),
    "Second correlation eigenvalue exceeds 1; explore dimensionality with EFA rather than assuming "
    "a single factor.": (
        "Korelāciju otrā īpašvērtība ir lielāka par 1; nepieņemiet vienu faktoru, bet izpētiet "
        "dimensijas ar EFA.",
        "Второе собственное значение корреляций больше 1; не предполагайте один фактор, а изучите "
        "размерность с помощью EFA."),
    "Bootstrap CI not available: {reason:t}": (
        "Butstrapa TI nav pieejams: {reason}", "Бутстреп-ДИ недоступен: {reason}"),

    # ------------------------------------------------ scale quality (item diagnostics)
    "Scale quality: α, ω and item diagnostics": (
        "Skalas kvalitāte: α, ω un apgalvojumu diagnostika",
        "Качество шкалы: α, ω и диагностика пунктов"),
    "Scale quality: internal consistency and item diagnostics (Stage 36.3)": (
        "Skalas kvalitāte: iekšējā saskaņotība un apgalvojumu diagnostika",
        "Качество шкалы: внутренняя согласованность и диагностика пунктов"),
    "Items: k = {k:n} ({items}); complete cases n = {n:n} of {total:n} (listwise).": (
        "Apgalvojumi: k = {k} ({items}); pilnie gadījumi n = {n} no {total}.",
        "Пункты: k = {k} ({items}); полные случаи n = {n} из {total}."),
    "Cronbach’s α = {alpha:n}, {level:n} CI [{low:n}, {high:n}]": (
        "Kronbaha α = {alpha}, {level} TI [{low}, {high}]",
        "α Кронбаха = {alpha}, {level} ДИ [{low}, {high}]"),
    "Cronbach’s α = {alpha:n}": ("Kronbaha α = {alpha}", "α Кронбаха = {alpha}"),
    "McDonald’s ω (one factor) = {omega:n}, {level:n} CI [{low:n}, {high:n}]": (
        "Makdonalda ω (viens faktors) = {omega}, {level} TI [{low}, {high}]",
        "ω Макдональда (один фактор) = {omega}, {level} ДИ [{low}, {high}]"),
    "McDonald’s ω (one factor) = {omega:n}": (
        "Makdonalda ω (viens faktors) = {omega}", "ω Макдональда (один фактор) = {omega}"),
    "McDonald’s ω (one factor) = {status:status} — {note:t}": (
        "Makdonalda ω (viens faktors): {status} — {note}",
        "ω Макдональда (один фактор): {status} — {note}"),
    "Model assumptions for ω: Unidimensional: one common factor underlies all items; Congeneric: "
    "items may have different loadings (α, by contrast, assumes essentially tau-equivalent items); "
    "Uncorrelated errors: the items share nothing beyond the common factor (no correlated "
    "residuals from wording, method or item pairs); Estimation: maximum-likelihood one-factor "
    "analysis (statsmodels Factor, method 'ml') of the Pearson correlation matrix of the "
    "listwise-complete respondents; ω total = (Σλ)² / ((Σλ)² + Σψ) for the unit-weighted sum of "
    "standardized items; Answer codes are treated as interval numbers; no polychoric (ordinal) ω "
    "is calculated; Obtaining a value of ω does not test these assumptions.": (
        "ω modeļa pieņēmumi: viena dimensija – visu apgalvojumu pamatā ir viens kopīgs faktors; "
        "kongenēri apgalvojumi – slodzes var atšķirties (α turpretī pieņem, ka tās būtībā ir "
        "vienādas); nekorelētas kļūdas – apgalvojumiem nav nekā kopīga, izņemot kopīgo faktoru "
        "(formulējuma, metodes vai pāru dēļ atlikumi nekorelē); novērtēšana – viena faktora "
        "analīze ar maksimālās ticamības metodi (statsmodels Factor, 'ml') no pilno gadījumu "
        "Pīrsona korelāciju matricas; kopējā ω = (Σλ)² / ((Σλ)² + Σψ) standartizētu apgalvojumu "
        "summai ar vienādiem svariem; atbilžu kodi uztverti kā intervālu skalas skaitļi, "
        "polihoriskā (ordinālā) ω nav aprēķināta; tas, ka ω vērtība ir iegūta, šos pieņēmumus "
        "nepārbauda.",
        "Допущения модели ω: одномерность — в основе всех пунктов лежит один общий фактор; "
        "конгенеричность — нагрузки могут различаться (α, напротив, предполагает, что они по сути "
        "одинаковы); некоррелированные ошибки — у пунктов нет ничего общего, кроме общего фактора "
        "(остатки не коррелируют из-за формулировок, метода или пар пунктов); оценивание — "
        "однофакторный анализ методом максимального правдоподобия (statsmodels Factor, 'ml') по "
        "матрице корреляций Пирсона полных случаев; общая ω = (Σλ)² / ((Σλ)² + Σψ) для суммы "
        "стандартизованных пунктов с равными весами; коды ответов приняты за числа интервальной "
        "шкалы, полихорическая (порядковая) ω не рассчитана; само значение ω эти допущения не "
        "проверяет."),
    "Possibly reverse-keyed and not recoded (check the scoring key; nothing was recoded): "
    "{items}.": (
        "Iespējams, apgriezti un nav pārkodēti (pārbaudiet atslēgu; nekas nav pārkodēts): "
        "{items}.",
        "Возможно, обратные и не перекодированы (проверьте ключ; ничего не перекодировано): "
        "{items}."),
    "Reverse-keyed items from {source:t}: {items}.": (
        "Apgrieztie apgalvojumi – {source}: {items}.", "Обратные пункты — {source}: {items}."),
    "a confirmed definition": ("apstiprināta definīcija", "подтверждённое описание"),
    "the researcher": ("norādījis pētnieks", "указаны исследователем"),
    "confirmed reverse scoring of “the imported questionnaire”": (
        "apstiprināta importētās anketas apgrieztā vērtēšana",
        "подтверждённая обратная оценка импортированной анкеты"),
    "confirmed reverse scoring of “{title}”": (
        "apstiprināta “{title}” apgrieztā vērtēšana", "подтверждённая обратная оценка «{title}»"),
    "reverse-scored flags saved with “the saved questionnaire”": (
        "kopā ar saglabāto anketu saglabātās atzīmes",
        "отметки, сохранённые вместе с сохранённой анкетой"),
    "reverse-scored flags saved with “{title}”": (
        "kopā ar “{title}” saglabātās atzīmes", "отметки, сохранённые вместе с «{title}»"),
    "Warning: {warning:t}": ("Brīdinājums: {warning}", "Предупреждение: {warning}"),
    "the validated one-factor ω accepts 3–{most:n} items; estimate ω for each documented "
    "subscale": (
        "pārbaudītā viena faktora ω pieņem 3–{most} apgalvojumus; aprēķiniet ω katrai "
        "dokumentētajai apakšskalai",
        "проверенная однофакторная ω принимает 3–{most} пунктов; рассчитайте ω для каждой "
        "описанной подшкалы"),
    "needs at least {needed:n} complete respondents for {k:n} items; {n:n} available": (
        "{k} apgalvojumiem vajag vismaz {needed} respondentus ar pilnām atbildēm; ir {n}",
        "для {k} пунктов нужно не менее {needed} респондентов с полными ответами; есть {n}"),
    "ω is not reported: {note:t}.": ("ω nav norādīta: {note}.", "ω не приведена: {note}."),
    "ω could not be estimated: {error:t}": (
        "ω nevarēja novērtēt: {error}", "ω оценить не удалось: {error}"),
    "The ω interval is not available: {error:t}": (
        "ω intervāls nav pieejams: {error}", "Интервал для ω недоступен: {error}"),
    "ω of all items: {note:t}.": ("Visu apgalvojumu ω: {note}.", "ω всех пунктов: {note}."),
    "ω if deleted for {items}: {note:t}.": (
        "ω bez apgalvojuma ({items}): {note}.", "ω без пункта ({items}): {note}."),
    "statsmodels did not report convergence of the maximum-likelihood fit; the solution passed the "
    "engine's checks, but treat the value as approximate": (
        "statsmodels nepaziņoja, ka maksimālās ticamības aprēķins ir konverģējis; atrisinājums "
        "izturēja programmas pārbaudes, taču uzskatiet vērtību par aptuvenu",
        "statsmodels не сообщил о сходимости оценки максимального правдоподобия; решение прошло "
        "проверки программы, но считайте значение приближённым"),
    "The researcher confirmed that {items} are item responses although they look like total or "
    "derived scores.": (
        "Pētnieks apstiprināja, ka {items} ir atbildes uz atsevišķiem apgalvojumiem, kaut gan tās "
        "izskatās pēc kopsummas vai atvasināta rādītāja.",
        "Исследователь подтвердил, что {items} — ответы на отдельные пункты, хотя они похожи на "
        "сумму или производный показатель."),
    "{n:n} respondent(s) with a missing answer were left out (listwise); every statistic uses the "
    "same {complete:n} complete respondents.": (
        "Izslēgti respondenti, kuriem trūkst kādas atbildes: {n}; visi rādītāji aprēķināti tiem "
        "pašiem respondentiem ar pilnām atbildēm (n = {complete}).",
        "Исключено респондентов с пропущенным ответом: {n}; все показатели рассчитаны по одним и "
        "тем же респондентам с полными ответами (n = {complete})."),
    "Small sample: α, ω and the item statistics may be unstable.": (
        "Maza izlase: α, ω un apgalvojumu rādītāji var būt nestabili.",
        "Малая выборка: α, ω и показатели пунктов могут быть неустойчивы."),
    "Fewer than 100 complete respondents: loadings and ω may be unstable.": (
        "Respondentu ar pilnām atbildēm ir mazāk par 100: slodzes un ω var būt nestabilas.",
        "Респондентов с полными ответами меньше 100: нагрузки и ω могут быть неустойчивы."),
    "Possibly reverse-keyed and not recoded: {items} (negative corrected item–total correlation or "
    "loading).": (
        "Iespējams, apgriezti un nav pārkodēti: {items} (negatīva koriģētā korelācija ar kopsummu "
        "vai slodze).",
        "Возможно, обратные и не перекодированы: {items} (отрицательная скорректированная "
        "корреляция с суммой или нагрузка)."),
    "Check the scoring key; nothing was recoded, so α and ω use the answers as they are.": (
        "Pārbaudiet atslēgu; nekas nav pārkodēts, tāpēc α un ω aprēķinātas no atbildēm, kādas tās "
        "ir.",
        "Проверьте ключ; ничего не перекодировано, поэтому α и ω рассчитаны по ответам как есть."),
    "Listed as reverse-keyed but apparently not recoded: {items}.": (
        "Norādīti kā apgriezti, bet, šķiet, nav pārkodēti: {items}.",
        "Указаны как обратные, но, похоже, не перекодированы: {items}."),
    "Recode them before reporting α or ω.": (
        "Pirms ziņojat α vai ω, pārkodējiet tos.", "Перекодируйте их, прежде чем приводить α или ω."),
    "Negative α suggests contradictory item covariances or a coding problem.": (
        "Negatīva α norāda uz pretrunīgām apgalvojumu kovariācijām vai kodēšanas kļūdu.",
        "Отрицательная α указывает на противоречивые ковариации пунктов или ошибку кодирования."),
    "A very high α can indicate redundant items; inspect the item content.": (
        "Ļoti augsta α var nozīmēt, ka apgalvojumi atkārto cits citu; pārskatiet to saturu.",
        "Очень высокая α может означать, что пункты повторяют друг друга; просмотрите их "
        "содержание."),
    "The second eigenvalue of the item correlations is {value:n} (> 1): explore the dimensionality "
    "(EFA) before assuming one factor.": (
        "Apgalvojumu korelāciju otrā īpašvērtība ir {value} (> 1): pirms pieņemat vienu faktoru, "
        "izpētiet dimensijas (EFA).",
        "Второе собственное значение корреляций пунктов равно {value} (> 1): прежде чем "
        "предполагать один фактор, изучите размерность (EFA)."),
    "A residual correlation of {value:n} (> .15) suggests that the one-factor model may fit "
    "poorly.": (
        "Atlikumu korelācija {value} (> .15) norāda, ka viena faktora modelis datiem var slikti "
        "atbilst.",
        "Остаточная корреляция {value} (> .15) говорит о том, что однофакторная модель может плохо "
        "описывать данные."),
    "Floor effect (≥ {percent:n}% of answers at {code:n}, a common convention): {items}.": (
        "Grīdas efekts (≥ {percent}% atbilžu ir {code}, ierasta robeža): {items}.",
        "Эффект пола (≥ {percent}% ответов — {code}, обычная условная граница): {items}."),
    "Ceiling effect (≥ {percent:n}% of answers at {code:n}, a common convention): {items}.": (
        "Griestu efekts (≥ {percent}% atbilžu ir {code}, ierasta robeža): {items}.",
        "Эффект потолка (≥ {percent}% ответов — {code}, обычная условная граница): {items}."),
    "Values outside the codes {low:n}–{high:n}: {items}; check for missing-value codes.": (
        "Vērtības ārpus kodiem {low}–{high}: {items}; pārbaudiet, vai tie nav trūkstošo vērtību "
        "kodi.",
        "Значения вне кодов {low}–{high}: {items}; проверьте, не коды ли это пропусков."),
    "Nothing was deleted or recoded.": (
        "Nekas nav izņemts vai pārkodēts.", "Ничего не убрано и не перекодировано."),
    "α and ω if an item were deleted are shown for information only: removing an item changes what "
    "the scale measures (content validity), so a higher coefficient without it is not by itself a "
    "reason to remove it.": (
        "α un ω bez apgalvojuma dotas tikai informācijai: izņemot apgalvojumu, mainās tas, ko "
        "skala mēra (satura validitāte), tāpēc augstāks koeficients bez tā pats par sevi nav "
        "iemesls to izņemt.",
        "α и ω без пункта приведены только для сведения: если убрать пункт, меняется то, что "
        "измеряет шкала (содержательная валидность), поэтому более высокий коэффициент без него "
        "сам по себе не причина его убирать."),
    "α and ω describe internal consistency, not validity, unidimensionality or clinical "
    "accuracy.": (
        "α un ω raksturo iekšējo saskaņotību, nevis validitāti, viendimensionalitāti vai klīnisko "
        "precizitāti.",
        "α и ω характеризуют внутреннюю согласованность, а не валидность, одномерность или "
        "клиническую точность."),
    "Floor and ceiling use the codes {low:n}–{high:n} (given by the researcher).": (
        "Grīdas un griestu efektam izmantoti kodi {low}–{high} (norādījis pētnieks).",
        "Для эффектов пола и потолка взяты коды {low}–{high} (указаны исследователем)."),
    "Floor and ceiling use the codes {low:n}–{high:n} (observed in these items; the possible range "
    "may be wider).": (
        "Grīdas un griestu efektam izmantoti kodi {low}–{high} (novēroti šajos apgalvojumos; "
        "iespējamais diapazons var būt plašāks).",
        "Для эффектов пола и потолка взяты коды {low}–{high} (наблюдались в этих пунктах; "
        "возможный диапазон может быть шире)."),
    "Floor and ceiling use the codes {low:n}–{high:n} (minimum {first:bound}, maximum "
    "{second:bound}).": (
        "Grīdas un griestu efektam izmantoti kodi {low}–{high} (mazākais {first}, lielākais "
        "{second}).",
        "Для эффектов пола и потолка взяты коды {low}–{high} (наименьший {first}, наибольший "
        "{second})."),
    "Reverse-keyed items listed by {source:t}: {items}.": (
        "Apgrieztie apgalvojumi – {source}: {items}.", "Обратные пункты — {source}: {items}."),
    "They were checked, not recoded.": (
        "Tie ir pārbaudīti, bet nav pārkodēti.", "Они проверены, но не перекодированы."),
    "No reverse-keyed items were listed.": (
        "Apgrieztie apgalvojumi nav norādīti.", "Обратные пункты не указаны."),
    "Negative correlations or loadings are flagged so that the scoring key can be checked; nothing "
    "is recoded.": (
        "Negatīvas korelācijas vai slodzes ir atzīmētas, lai varētu pārbaudīt atslēgu; nekas nav "
        "pārkodēts.",
        "Отрицательные корреляции и нагрузки отмечены, чтобы можно было проверить ключ; ничего не "
        "перекодировано."),
    "Item diagnostics: {k:n} items, N = {n:n} complete respondents": (
        "Apgalvojumu diagnostika: k = {k}, N = {n} (pilnas atbildes)",
        "Диагностика пунктов: k = {k}, N = {n} (полные ответы)"),

    # ------------------------------------------------- factor analysis and PCA
    "Exploratory PCA / EFA": ("Izpētes PCA / EFA", "Поисковый PCA / EFA"),
    "APA-style exploratory factor/component report (researcher review required)": (
        "Izpētošās faktoru vai komponentu analīzes ziņojums APA stilā (pētniekam jāpārskata)",
        "Отчёт о поисковом факторном или компонентном анализе в стиле APA (требует проверки "
        "исследователем)"),
    "Exploratory PCA on Pearson correlation matrix": (
        "Izpētes PCA no Pīrsona korelāciju matricas",
        "Поисковый PCA по матрице корреляций Пирсона"),
    "Exploratory principal-axis common factor analysis ({rotation:rotation} rotation)": (
        "Izpētošā faktoru analīze ar galveno asu metodi (rotācija: {rotation})",
        "Поисковый факторный анализ методом главных осей (вращение: {rotation})"),
    "Complete observations N = {n:n}/{total:n}": (
        "Pilnie novērojumi N = {n}/{total}", "Полные наблюдения N = {n}/{total}"),
    "Variables ({k:n}): {items}": ("Mainīgie ({k}): {items}", "Переменные ({k}): {items}"),
    "Principal component analysis (PCA) | Complete N = {n:n}/{total:n}": (
        "Galveno komponentu analīze (PCA) | Pilnie gadījumi N = {n}/{total}",
        "Анализ главных компонент (PCA) | Полные случаи N = {n}/{total}"),
    "Principal-axis exploratory factor analysis (EFA) | Complete N = {n:n}/{total:n}": (
        "Izpētošā faktoru analīze ar galveno asu metodi (EFA) | Pilnie gadījumi N = {n}/{total}",
        "Поисковый факторный анализ методом главных осей (EFA) | Полные случаи N = {n}/{total}"),
    "Items = {k:n} | Retained = {kept:n}": (
        "Apgalvojumi = {k} | Paturēti faktori vai komponentes = {kept}",
        "Пунктов = {k} | Оставлено факторов или компонент = {kept}"),
    "KMO = {kmo:n} | Bartlett χ²({df:n}) = {chi:n}, {p:p}": (
        "KMO = {kmo} | Bartlett χ²({df}) = {chi}, {p}",
        "KMO = {kmo} | χ² Бартлетта({df}) = {chi}, {p}"),
    "PCA parallel-analysis heuristic: {n:n} eigenvalue(s) exceed simulated 95th percentiles.": (
        "PCA paralēlā analīze: īpašvērtības, kas pārsniedz simulēto 95. procentili, – {n}.",
        "Параллельный анализ PCA: собственных значений выше смоделированного 95-го процентиля — "
        "{n}."),
    "Correlation matrix eigenvalues / simulated 95th percentiles:": (
        "Korelāciju matricas īpašvērtības / simulētās 95. procentiles:",
        "Собственные значения матрицы корреляций / смоделированные 95-е процентили:"),
    "Component {i:n} | {value:n} | {limit:n}": (
        "{i}. komponente | {value} | {limit}", "Компонента {i} | {value} | {limit}"),
    "Pattern/loadings matrix (unthresholded):": (
        "Slodžu matrica (rādītas visas slodzes):", "Матрица нагрузок (показаны все нагрузки):"),
    "Oblique factor correlations (Phi):": (
        "Korelācijas starp faktoriem (Phi):", "Корреляции между факторами (Phi):"),
    "Structure matrix (item–factor correlations, not pattern coefficients):": (
        "Struktūras matrica (apgalvojumu korelācijas ar faktoriem, nevis slodzes):",
        "Структурная матрица (корреляции пунктов с факторами, а не нагрузки):"),
    "Interpret oblique pattern loadings and structure correlations separately; correlated factors "
    "can make the numbers differ.": (
        "Slodzes un struktūras korelācijas interpretējiet atsevišķi; ja faktori korelē, skaitļi "
        "var atšķirties.",
        "Нагрузки и структурные корреляции толкуйте отдельно; если факторы коррелируют, числа "
        "могут различаться."),
    "PCA proportion of TOTAL standardized variance explained:": (
        "PCA: izskaidrotā kopējās standartizētās dispersijas daļa:",
        "PCA: объяснённая доля общей стандартизованной дисперсии:"),
    "PC{i:n}: {value:n}": ("PC{i}: {value}", "PC{i}: {value}"),
    "Cumulative: {value:n}": ("Kopā: {value}", "Всего: {value}"),
    "Exploratory only: factor retention, item content and model fit require substantive researcher "
    "review.": (
        "Tikai izpētei: faktoru skaits, apgalvojumu saturs un modeļa atbilstība pētniekam "
        "jāpārskata pēc būtības.",
        "Только для поиска: число факторов, содержание пунктов и согласие модели требуют проверки "
        "исследователем по существу."),
    "Pearson item correlations approximate Likert answers as numeric.": (
        "Apgalvojumu Pīrsona korelācijas uztver Likerta skalas atbildes kā skaitļus.",
        "Корреляции Пирсона между пунктами принимают ответы по шкале Лайкерта за числа."),
    "This is not polychoric/ordinal EFA.": (
        "Tā nav polihoriskā (ordinālā) EFA.", "Это не полихорический (порядковый) EFA."),
    "KMO and Bartlett are factorability diagnostics, not guarantees that the selected factor "
    "structure is valid.": (
        "KMO un Bartlett tests rāda, vai dati der faktoru analīzei; tie negarantē, ka izvēlētā "
        "faktoru struktūra ir pareiza.",
        "KMO и критерий Бартлетта показывают, пригодны ли данные для факторного анализа; они не "
        "гарантируют, что выбранная структура верна."),
    "Parallel analysis compares CORRELATION PCA eigenvalues with the 95th percentile of 150 "
    "independent normal simulations (fixed seed).": (
        "Paralēlā analīze salīdzina korelāciju matricas PCA īpašvērtības ar 150 neatkarīgu "
        "normāli sadalītu simulāciju 95. procentili (fiksēta sākumvērtība).",
        "Параллельный анализ сравнивает собственные значения PCA матрицы корреляций с 95-м "
        "процентилем 150 независимых нормальных симуляций (фиксированное зерно)."),
    "It is guidance, not automatic EFA factor-number determination.": (
        "Tas ir ieteikums, nevis automātiska EFA faktoru skaita noteikšana.",
        "Это подсказка, а не автоматический выбор числа факторов EFA."),
    "Selected number of factors/components was specified by the researcher.": (
        "Faktoru vai komponentu skaitu norādīja pētnieks.",
        "Число факторов или компонент задал исследователь."),
    "PCA components summarize TOTAL variance and do not represent latent common factors or correct "
    "for item error.": (
        "PCA komponentes apkopo kopējo dispersiju; tās neattēlo slēptus kopīgos faktorus un "
        "neņem vērā apgalvojumu mērījumu kļūdu.",
        "Компоненты PCA обобщают общую дисперсию; они не представляют скрытые общие факторы и не "
        "учитывают ошибку измерения пунктов."),
    "EFA principal axes describe SHARED item variance and uniqueness; varimax assumes independent "
    "factors, whereas oblimin allows correlated factors.": (
        "EFA galvenās asis apraksta apgalvojumu kopīgo dispersiju un unikalitāti; Varimax pieņem, "
        "ka faktori ir neatkarīgi, bet Oblimin pieļauj, ka tie korelē.",
        "Главные оси EFA описывают общую дисперсию пунктов и уникальность; варимакс предполагает "
        "независимые факторы, а облимин допускает их корреляцию."),
    "No factor-score predictions, polychoric ordinal correlations, confirmatory fit or "
    "cross-sample validation are provided.": (
        "Faktoru vērtības, polihoriskās korelācijas, apstiprinošās analīzes atbilstība un "
        "pārbaude citā izlasē nav aprēķināta.",
        "Факторные баллы, полихорические корреляции, согласие подтверждающей модели и проверка на "
        "другой выборке не рассчитаны."),
    "Neither scree plot nor loadings alone establish scale validity.": (
        "Ne īpašvērtību grafiks, ne slodzes vienas pašas nepierāda skalas validitāti.",
        "Ни график осыпи, ни нагрузки сами по себе не доказывают валидность шкалы."),
    "{n:n} rows excluded listwise due to missing item responses.": (
        "Izslēgtas rindas, kurās trūkst kādas atbildes: {n}.",
        "Исключено строк с пропущенными ответами: {n}."),
    "KMO below .60: factorability may be weak; inspect individual item KMO.": (
        "KMO ir zem .60: dati faktoru analīzei var būt maz piemēroti; aplūkojiet katra "
        "apgalvojuma KMO.",
        "KMO ниже .60: данные могут плохо подходить для факторного анализа; посмотрите KMO каждого "
        "пункта."),
    "At least one item KMO below .50: review potentially unsuitable items.": (
        "Vismaz viena apgalvojuma KMO ir zem .50: pārskatiet, vai tas ir piemērots.",
        "KMO хотя бы одного пункта ниже .50: проверьте, подходит ли он."),
    "Bartlett p ≥ .05; evidence for non-identity correlations is limited.": (
        "Bartlett testa p ≥ .05; ir maz pierādījumu, ka apgalvojumi vispār korelē.",
        "p критерия Бартлетта ≥ .05; мало оснований считать, что пункты вообще коррелируют."),
    "Chosen factor/component number exceeds this PCA parallel-analysis heuristic; verify the "
    "number substantively.": (
        "Izvēlētais faktoru vai komponentu skaits ir lielāks, nekā iesaka paralēlā analīze; "
        "pamatojiet to pēc būtības.",
        "Выбрано больше факторов или компонент, чем подсказывает параллельный анализ; обоснуйте "
        "число по существу."),
    "Oblimin factor correlations: largest absolute off-diagonal association = {r:n}.": (
        "Oblimin faktoru korelācijas: lielākā pēc moduļa = {r}.",
        "Корреляции факторов при вращении облимин: наибольшая по модулю = {r}."),
    "Inspect the pattern and structure matrices separately.": (
        "Slodžu un struktūras matricu aplūkojiet atsevišķi.",
        "Матрицу нагрузок и структурную матрицу смотрите отдельно."),
    "Some items have absolute pattern loadings >= .30 on multiple factors (descriptive "
    "cross-loadings).": (
        "Dažiem apgalvojumiem slodze pēc moduļa ir >= .30 vairākos faktoros (šķērsslodzes, "
        "aprakstoši).",
        "У некоторых пунктов нагрузка по модулю >= .30 на несколько факторов (перекрёстные "
        "нагрузки, описательно)."),
    "These are not automatic exclusion decisions.": (
        "Tas nav automātisks iemesls tos izslēgt.", "Это не автоматическое решение их исключить."),
    "Multiple unrotated EFA factors can be hard to interpret.": (
        "Vairākus nerotētus EFA faktorus var būt grūti interpretēt.",
        "Несколько факторов EFA без вращения трудно толковать."),
    "Consider an appropriate rotation.": (
        "Apsveriet piemērotu rotāciju.", "Рассмотрите подходящее вращение."),

    # ------------------------------------------------------------ correlation
    "Bivariate correlation": ("Divu mainīgo korelācija", "Корреляция двух переменных"),
    "A two-sided {method:correlation} correlation between {x} and {y} was {direction:direction} "
    "({symbol:symbol} = {r:n}, 95% CI [{low:n}, {high:n}], {p:p}, N = {n:n}).": (
        "Divpusējs tests: {method} korelācija starp {x} un {y} bija {direction} ({symbol} = {r}, "
        "95% TI [{low}, {high}], {p}, N = {n}).",
        "Двусторонний критерий: корреляция {method} между {x} и {y} была {direction} ({symbol} = "
        "{r}, 95% ДИ [{low}, {high}], {p}, N = {n})."),
    "A two-sided {method:correlation} correlation between {x} and {y} was {direction:direction} "
    "({symbol:symbol} = {r:n}, {p:p}, N = {n:n}).": (
        "Divpusējs tests: {method} korelācija starp {x} un {y} bija {direction} ({symbol} = {r}, "
        "{p}, N = {n}).",
        "Двусторонний критерий: корреляция {method} между {x} и {y} была {direction} ({symbol} = "
        "{r}, {p}, N = {n})."),
    "Method for p-value: {method:t}.": (
        "p vērtības metode: {method}.", "Способ расчёта p-значения: {method}."),
    "Paired observations: {n:n}/{total:n}; {left:n} omitted for missing values.": (
        "Pilnie pāri: {n}/{total}; izslēgti trūkstošu vērtību dēļ: {left}.",
        "Полные пары: {n}/{total}; исключено из-за пропусков: {left}."),
    "No confidence interval for Spearman’s ρ is reported in this version.": (
        "Spīrmena ρ ticamības intervāls šajā analīzē nav dots.",
        "Доверительный интервал для ρ Спирмена в этом анализе не приводится."),
    "At the conventional .05 level, the result provides evidence against zero association under "
    "the chosen test assumptions.": (
        "Pie ierastā nozīmības līmeņa .05 rezultāts ir pierādījums pret nulles saistību, ja izpildās "
        "izvēlētā testa pieņēmumi.",
        "На принятом уровне значимости .05 результат свидетельствует против нулевой связи, если выполнены "
        "допущения выбранного критерия."),
    "At the conventional .05 level, the result is not statistically significant.": (
        "Pie ierastā nozīmības līmeņa .05 rezultāts nav statistiski nozīmīgs.",
        "На принятом уровне значимости .05 результат статистически не значим."),
    "This is not proof of no association.": (
        "Tas nepierāda, ka saistības nav.", "Это не доказывает, что связи нет."),
    "Interpretation: the coefficient describes association, not causation.": (
        "Interpretācija: koeficients raksturo saistību, nevis cēloņsakarību.",
        "Интерпретация: коэффициент описывает связь, а не причинность."),
    "Magnitude and practical meaning depend on research context.": (
        "Tā lieluma un praktiskās nozīmes vērtējums ir atkarīgs no pētījuma konteksta.",
        "Оценка его величины и практического смысла зависит от контекста исследования."),
    "Correlation does not demonstrate causation.": (
        "Korelācija nepierāda cēloņsakarību.", "Корреляция не доказывает причинность."),
    "Check the scatterplot, study design, outliers and independence of observations.": (
        "Pārbaudiet izkliedes diagrammu, pētījuma plānu, izlēcējus un novērojumu neatkarību.",
        "Проверьте диаграмму рассеяния, дизайн исследования, выбросы и независимость наблюдений."),
    "The chosen measurement scales must be verified by the researcher.": (
        "Izvēlētās mērījumu skalas jāpārbauda pētniekam.",
        "Выбранные шкалы измерения должен проверить исследователь."),
    "Pairwise-complete analysis excluded {n:n} records with missing values in either selected "
    "variable.": (
        "Izslēgti ieraksti, kuros trūkst viena no abiem mainīgajiem: {n}.",
        "Исключено записей, где пропущена одна из двух переменных: {n}."),
    "Small sample: correlation estimates and significance may be unstable.": (
        "Maza izlase: korelācijas novērtējums un nozīmība var būt nestabili.",
        "Малая выборка: оценка корреляции и значимость могут быть неустойчивы."),
    "Pearson inference assumes an appropriate study design and approximately linear association; "
    "check influential outliers.": (
        "Pīrsona korelācijas secinājumi pieņem piemērotu pētījuma plānu un aptuveni lineāru "
        "saistību; pārbaudiet ietekmīgus izlēcējus.",
        "Выводы по корреляции Пирсона предполагают подходящий дизайн и примерно линейную связь; "
        "проверьте влиятельные выбросы."),
    "Pearson 95% CI could not be estimated.": (
        "Pīrsona korelācijas 95% TI nevarēja novērtēt.",
        "95% ДИ для корреляции Пирсона оценить не удалось."),
    "Spearman’s ρ describes monotonic association; its 95% CI is not implemented in this "
    "version.": (
        "Spīrmena ρ raksturo monotonu saistību; tā 95% TI šajā analīzē nav.",
        "ρ Спирмена описывает монотонную связь; 95% ДИ для него в этом анализе нет."),
    "The permutation p-value is a Monte Carlo estimate with 1,999 resamples; it can vary slightly "
    "with the chosen seed.": (
        "Permutāciju p vērtība ir Monte Karlo novērtējums no 1,999 atkārtotām izlasēm; atkarībā "
        "no sākumvērtības tā var nedaudz mainīties.",
        "Перестановочное p-значение — оценка Монте-Карло по 1,999 повторным выборкам; оно может "
        "немного меняться в зависимости от зерна."),
    "This p (.001) is the smallest a two-sided permutation estimate with 1,999 resamples can give: "
    "the true p may be much smaller.": (
        "Šī p vērtība (.001) ir mazākā, kādu var dot divpusējs permutāciju tests ar 1,999 "
        "atkārtotām izlasēm: patiesā p var būt daudz mazāka.",
        "Это p-значение (.001) — наименьшее, какое может дать двусторонний перестановочный "
        "критерий с 1,999 повторными выборками: истинное p может быть намного меньше."),
    "The t approximation that SPSS reports has no such floor (the Spearman p-value option of "
    "“Correlations: one variable with several”).": (
        "SPSS lietotajai t aproksimācijai šādas robežas nav (to var izvēlēties metodē "
        "“Correlations: one variable with several”).",
        "У t-приближения, которое приводит SPSS, такой границы нет (его можно выбрать в методе "
        "«Correlations: one variable with several»)."),
    "Two-sided Pearson test (SciPy)": (
        "divpusējs Pīrsona tests (SciPy)", "двусторонний критерий Пирсона (SciPy)"),
    "Two-sided permutation estimate (1,999 resamples, fixed seed)": (
        "divpusējs permutāciju tests (1,999 atkārtotas izlases, fiksēta sākumvērtība)",
        "двусторонний перестановочный критерий (1,999 повторных выборок, фиксированное зерно)"),
    "Two-sided asymptotic Spearman test (SciPy)": (
        "divpusējs asimptotisks Spīrmena tests (SciPy)",
        "двусторонний асимптотический критерий Спирмена (SciPy)"),
    "two-sided t approximation with n − 2 df (as reported by SPSS)": (
        "divpusēja t aproksimācija ar n − 2 brīvības pakāpēm (kā SPSS)",
        "двустороннее t-приближение с n − 2 степенями свободы (как в SPSS)"),
    "two-sided exact p (no ties, n < 50)": (
        "divpusēja eksakta p vērtība (nav vienādu rangu, n < 50)",
        "двустороннее точное p-значение (нет одинаковых рангов, n < 50)"),
    "two-sided p, normal approximation with tie correction": (
        "divpusēja p vērtība, normālā aproksimācija ar vienādo rangu korekciju",
        "двустороннее p-значение, нормальное приближение с поправкой на одинаковые ранги"),
    "Fisher z transformation": ("Fišera z transformācija", "z-преобразование Фишера"),
    "percentile bootstrap, {n:n} paired resamples, seed {seed:n}": (
        "procentiļu butstraps, {n} atkārtotas pāru izlases, sākumvērtība {seed}",
        "процентильный бутстреп, {n} повторных выборок пар, зерно {seed}"),
    "percentile bootstrap, {n:n} paired resamples, seed {seed:n}; {failed:n} resample(s) without "
    "variation left out": (
        "procentiļu butstraps, {n} atkārtotas pāru izlases, sākumvērtība {seed}; izlaistas izlases "
        "bez izkliedes: {failed}",
        "процентильный бутстреп, {n} повторных выборок пар, зерно {seed}; пропущено выборок без "
        "разброса: {failed}"),
    "percentile bootstrap, {n:n} paired resamples, seed {seed:n}; {failed:n} resample(s) without "
    "variation left out; too many failed resamples for an interval": (
        "procentiļu butstraps, {n} atkārtotas pāru izlases, sākumvērtība {seed}; izlaistas izlases "
        "bez izkliedes: {failed}; to ir pārāk daudz, lai dotu intervālu",
        "процентильный бутстреп, {n} повторных выборок пар, зерно {seed}; пропущено выборок без "
        "разброса: {failed}; их слишком много, чтобы дать интервал"),

    # ----------------------------------------------- tables of many variables
    "Exploratory correlation matrix": (
        "Izpētes korelāciju matrica", "Поисковая матрица корреляций"),
    "Correlation matrix": ("Korelāciju matrica", "Матрица корреляций"),
    "Exploratory {method:coefficient} matrix with {n:n} variables.": (
        "Izpētes korelāciju matrica: {method}, mainīgo skaits – {n}.",
        "Поисковая матрица корреляций: {method}, переменных — {n}."),
    "Each cell shows a coefficient and its pairwise-complete N.": (
        "Katrā šūnā ir koeficients un pilno pāru skaits N.",
        "В каждой ячейке — коэффициент и число полных пар N."),
    "No significance tests or p-values are calculated for this matrix.": (
        "Nozīmības testi un p vērtības šai matricai nav aprēķinātas.",
        "Проверки значимости и p-значения для этой матрицы не рассчитаны."),
    "Exploratory coefficients only.": ("Tikai izpētes koeficienti.", "Только поисковые коэффициенты."),
    "No p-values or significance stars are shown.": (
        "p vērtības un nozīmības zvaigznītes nav rādītas.",
        "p-значения и звёздочки значимости не показаны."),
    "Correlations do not establish causation.": (
        "Korelācijas nepierāda cēloņsakarību.", "Корреляции не доказывают причинность."),
    "Check outliers, design and assumptions.": (
        "Pārbaudiet izlēcējus, pētījuma plānu un pieņēmumus.",
        "Проверьте выбросы, дизайн и допущения."),
    "Pairwise-complete N may differ between cells when values are missing.": (
        "Ja trūkst vērtību, pilno pāru skaits N šūnās var atšķirties.",
        "При пропусках число полных пар N в ячейках может различаться."),
    "Pearson requires quantitative variables and approximately linear relationships.": (
        "Pīrsona korelācijai vajag kvantitatīvus mainīgos un aptuveni lineāras saistības.",
        "Для корреляции Пирсона нужны количественные переменные и примерно линейные связи."),
    "Spearman is intended for ordinal/quantitative variables with monotonic relationships.": (
        "Spīrmena korelācija paredzēta ordināliem vai kvantitatīviem mainīgajiem ar monotonām "
        "saistībām.",
        "Корреляция Спирмена предназначена для порядковых или количественных переменных с "
        "монотонной связью."),
    "N/A cells have fewer than five paired observations or no variation.": (
        "Šūnās ar N/A ir mazāk par pieciem pāriem vai nav izkliedes.",
        "В ячейках N/A меньше пяти пар или нет разброса."),
    "Many correlations increase the risk of false positives if used for hypothesis testing.": (
        "Ja ar daudzām korelācijām pārbauda hipotēzes, pieaug kļūdaini pozitīvu rezultātu risks.",
        "Если по многим корреляциям проверять гипотезы, растёт риск ложноположительных "
        "результатов."),
    "Descriptive statistics of {n:n} variables": (
        "Aprakstošā statistika, mainīgo skaits: {n}",
        "Описательная статистика, число переменных: {n}"),
    "Descriptive statistics": ("Aprakstošā statistika", "Описательная статистика"),
    "N and missing are counted per variable (each row uses its own complete values).": (
        "N un trūkstošās vērtības skaitītas katram mainīgajam atsevišķi (katrā rindā – šī mainīgā "
        "pilnās vērtības).",
        "N и пропуски посчитаны для каждой переменной отдельно (в каждой строке — её собственные "
        "полные значения)."),
    "SD is the sample SD (n − 1); quartiles use linear interpolation (Hyndman–Fan type 7).": (
        "SD ir izlases standartnovirze (n − 1); kvartiles aprēķinātas ar lineāru interpolāciju "
        "(Hyndman–Fan 7. tips).",
        "SD — выборочное стандартное отклонение (n − 1); квартили рассчитаны линейной "
        "интерполяцией (тип 7 по Hyndman–Fan)."),
    "Correlation matrix of {n:n} variables ({method:coefficient})": (
        "Korelāciju matrica: {method}, mainīgo skaits – {n}",
        "Матрица корреляций: {method}, переменных — {n}"),
    "Correlations ({method:coefficient})": ("Korelācijas ({method})", "Корреляции ({method})"),
    "Correlations ({method:coefficient}) with 95% CI and adjusted p": (
        "Korelācijas ({method}) ar 95% TI un koriģēto p",
        "Корреляции ({method}) с 95% ДИ и скорректированным p"),
    "Every p of the table is one family: {rule:adjustment}; {n:n} tests.": (
        "Visas tabulas p vērtības ir viena saime: {rule}; testu skaits – {n}.",
        "Все p-значения таблицы — одно семейство: {rule}; проверок — {n}."),
    "Raw p-values are reported next to the adjusted ones.": (
        "Blakus koriģētajām dotas arī nekoriģētās p vērtības.",
        "Рядом со скорректированными приведены и нескорректированные p-значения."),
    "N is counted per pair (pairwise-complete cases).": (
        "N skaitīts katram pārim (pilnie pāri).", "N посчитано для каждой пары (полные пары)."),
    "Correlation does not establish causation; p at or above α is not evidence of no "
    "association.": (
        "Korelācija nepierāda cēloņsakarību; p, kas nav mazāka par α, nepierāda, ka saistības "
        "nav.",
        "Корреляция не доказывает причинность; p не меньше α не доказывает отсутствие связи."),
    "p: {method:t}.": ("p: {method}.", "p: {method}."),
    "CI: {method:t}.": ("TI: {method}.", "ДИ: {method}."),
    "CI: {method:t}; individual, not adjusted for the number of tests.": (
        "TI: {method}; individuāli, nav koriģēti pēc testu skaita.",
        "ДИ: {method}; индивидуальные, без поправки на число проверок."),
    "Pairs with fewer than {n:n} complete cases or without variation are not calculated and not "
    "part of the family.": (
        "Pāri, kuros ir mazāk par {n} pilnajiem gadījumiem vai nav izkliedes, nav aprēķināti un "
        "nav daļa no saimes.",
        "Пары, где меньше {n} полных случаев или нет разброса, не рассчитаны и в семейство не "
        "входят."),

    # ------------------------------------------------------------- chi-square
    "Chi-square independence": ("Hī kvadrāta neatkarības tests", "Критерий независимости хи-квадрат"),
    "A Pearson chi-square test of independence between {a} and {b} yielded χ²({df:n}, N = {n:n}) = "
    "{chi:n}, {p:p}, Cramér’s V = {v:n}.": (
        "Pīrsona hī kvadrāta neatkarības tests mainīgajiem {a} un {b}: χ²({df}, N = {n}) = {chi}, "
        "{p}, Kramēra V = {v}.",
        "Критерий независимости хи-квадрат Пирсона для {a} и {b}: χ²({df}, N = {n}) = {chi}, {p}, "
        "V Крамера = {v}."),
    "Observed counts with expected counts in parentheses:": (
        "Novērotie biežumi, iekavās – sagaidāmie:", "Наблюдаемые частоты, в скобках — ожидаемые:"),
    "Fisher's exact test (two-sided, 2×2): {p:p}.": (
        "Fišera eksaktais tests (divpusējs, 2×2): {p}.",
        "Точный критерий Фишера (двусторонний, 2×2): {p}."),
    "Some expected counts are small.": (
        "Daži sagaidāmie biežumi ir mazi.", "Некоторые ожидаемые частоты малы."),
    "The Pearson χ² p-value may not be trustworthy; review Fisher's exact result where "
    "available.": (
        "Pīrsona χ² testa p vērtība var nebūt uzticama; ja pieejams, aplūkojiet Fišera eksaktā "
        "testa rezultātu.",
        "p-значение χ² Пирсона может быть ненадёжным; если есть, смотрите точный критерий "
        "Фишера."),
    "An association between the two categorical variables was detected at the .05 level.": (
        "Pie nozīmības līmeņa .05 starp abiem kategoriālajiem mainīgajiem konstatēta saistība.",
        "На уровне значимости .05 обнаружена связь между двумя категориальными переменными."),
    "This does not establish causality.": (
        "Tas nepierāda cēloņsakarību.", "Это не доказывает причинность."),
    "No statistically significant association was detected at .05.": (
        "Pie nozīmības līmeņa .05 statistiski nozīmīga saistība nav konstatēta.",
        "На уровне значимости .05 статистически значимая связь не обнаружена."),
    "This is not evidence that the variables are independent.": (
        "Tas nepierāda, ka mainīgie ir neatkarīgi.",
        "Это не доказывает, что переменные независимы."),
    "Complete-case analysis; χ² without Yates' correction.": (
        "Pilno gadījumu analīze; χ² bez Jeitsa korekcijas.",
        "Анализ полных случаев; χ² без поправки Йейтса."),
    "Categorical measurements and independence require researcher review.": (
        "Kategorijas un novērojumu neatkarība jāpārskata pētniekam.",
        "Категории и независимость наблюдений должен проверить исследователь."),
    "Pearson's χ² evaluates association, not causation or group mean differences.": (
        "Pīrsona χ² vērtē saistību, nevis cēloņsakarību vai grupu vidējo atšķirības.",
        "χ² Пирсона оценивает связь, а не причинность или различия групповых средних."),
    "Expected counts, independent observations, and study sampling require review.": (
        "Jāpārskata sagaidāmie biežumi, novērojumu neatkarība un izlases veidošana.",
        "Нужно проверить ожидаемые частоты, независимость наблюдений и способ отбора."),
    "Pearson's χ² uses the asymptotic p-value without Yates' continuity correction.": (
        "Pīrsona χ² testam lietota asimptotiskā p vērtība bez Jeitsa nepārtrauktības korekcijas.",
        "Для χ² Пирсона взято асимптотическое p-значение без поправки Йейтса на непрерывность."),
    "Cramér's V describes association strength, not its direction or causality.": (
        "Kramēra V raksturo saistības ciešumu, nevis virzienu vai cēloņsakarību.",
        "V Крамера характеризует силу связи, а не её направление или причинность."),
    "Excluded {n:n} records missing either category.": (
        "Izslēgti ieraksti, kuros trūkst kādas no kategorijām: {n}.",
        "Исключено записей без одной из категорий: {n}."),
    "{small:n} of {all:n} expected counts are below 5.": (
        "Sagaidāmie biežumi, kas ir mazāki par 5: {small} no {all}.",
        "Ожидаемых частот меньше 5: {small} из {all}."),
    "The asymptotic chi-square p-value may be unreliable.": (
        "Hī kvadrāta testa asimptotiskā p vērtība var būt neuzticama.",
        "Асимптотическое p-значение критерия хи-квадрат может быть ненадёжным."),
    "At least one expected count is below 1.": (
        "Vismaz viens sagaidāmais biežums ir mazāks par 1.",
        "Хотя бы одна ожидаемая частота меньше 1."),
    "For this sparse 2×2 table, consider the separate two-sided Fisher exact p-value shown "
    "below.": (
        "Šai 2×2 tabulai ar maziem biežumiem apsveriet atsevišķi doto Fišera eksaktā testa "
        "divpusējo p vērtību.",
        "Для этой таблицы 2×2 с малыми частотами рассмотрите приведённое отдельно двустороннее "
        "p-значение точного критерия Фишера."),
    "Consider collapsing defensibly similar categories or an exact/resampling approach; never "
    "merge groups solely to obtain significance.": (
        "Apsveriet pamatotu līdzīgu kategoriju apvienošanu vai eksaktu testu (vai atkārtotas "
        "izlases); nekad neapvienojiet grupas tikai tādēļ, lai iegūtu nozīmīgu rezultātu.",
        "Подумайте об обоснованном объединении близких категорий или о точном критерии (либо "
        "повторных выборках); никогда не объединяйте группы только ради значимости."),

    # -------------------------------------------------- two independent groups
    "Independent-group comparison": (
        "Divu neatkarīgu grupu salīdzinājums", "Сравнение двух независимых групп"),
    "A two-sided Welch’s independent-samples t test comparing {a} and {b} yielded t({df:n}) = "
    "{t:n}, {p:p}.": (
        "Divpusējs Velča t tests neatkarīgām izlasēm, grupas {a} un {b}: t({df}) = {t}, {p}.",
        "Двусторонний t-критерий Уэлча для независимых выборок, группы {a} и {b}: t({df}) = {t}, "
        "{p}."),
    "Mean difference ({a} − {b}) = {d:n}, 95% CI [{low:n}, {high:n}].": (
        "Vidējo starpība ({a} − {b}) = {d}, 95% TI [{low}, {high}].",
        "Разность средних ({a} − {b}) = {d}, 95% ДИ [{low}, {high}]."),
    "Hedges’ g (pooled SD) = {g:n} (descriptive standardized difference).": (
        "Hedžesa g (apvienotā SD) = {g} (aprakstoša standartizētā starpība).",
        "g Хеджеса (объединённое SD) = {g} (описательная стандартизованная разность)."),
    "A two-sided Mann–Whitney U test comparing {a} and {b} yielded U = {u:n}, {p:p}.": (
        "Divpusējs Manna–Vitnija U tests, grupas {a} un {b}: U = {u}, {p}.",
        "Двусторонний U-критерий Манна–Уитни, группы {a} и {b}: U = {u}, {p}."),
    "Rank-biserial r = {r:n}; positive values indicate higher ranks in the first group.": (
        "Rangu biseriālais r = {r}; pozitīva vērtība nozīmē augstākus rangus pirmajā grupā.",
        "Рангово-бисериальный r = {r}; положительное значение означает более высокие ранги в "
        "первой группе."),
    "This is a rank/distribution comparison, not automatically a test of medians.": (
        "Tas salīdzina rangus un sadalījumus; tas ne vienmēr ir mediānu tests.",
        "Это сравнение рангов и распределений; критерием медиан оно бывает не всегда."),
    "p-value method: {method:t}.": (
        "p vērtības metode: {method}.", "Способ расчёта p-значения: {method}."),
    "Welch unequal-variance t test (two-sided, SciPy)": (
        "Velča t tests nevienādām dispersijām (divpusējs, SciPy)",
        "t-критерий Уэлча для неравных дисперсий (двусторонний, SciPy)"),
    "Two-sided Mann–Whitney U ({how:mwu}, tie-corrected, SciPy)": (
        "divpusējs Manna–Vitnija U tests ({how}, ar vienādo rangu korekciju, SciPy)",
        "двусторонний U-критерий Манна–Уитни ({how}, с поправкой на одинаковые ранги, SciPy)"),
    "Two-sided Mann–Whitney U ({how:mwu}, SciPy)": (
        "divpusējs Manna–Vitnija U tests ({how}, SciPy)",
        "двусторонний U-критерий Манна–Уитни ({how}, SciPy)"),
    "Complete cases: {n:n}/{total:n}; {left:n} excluded.": (
        "Pilnie gadījumi: {n}/{total}; izslēgti: {left}.",
        "Полные случаи: {n}/{total}; исключено: {left}."),
    "At the conventional .05 level, there is evidence against the respective null hypothesis.": (
        "Pie ierastā nozīmības līmeņa .05 ir pierādījumi pret attiecīgo nulles hipotēzi.",
        "На принятом уровне значимости .05 есть основания против соответствующей нулевой гипотезы."),
    "The result is not statistically significant at .05.": (
        "Pie nozīmības līmeņa .05 rezultāts nav statistiski nozīmīgs.",
        "На уровне значимости .05 результат статистически не значим."),
    "This does not prove the groups are equivalent.": (
        "Tas nepierāda, ka grupas ir vienādas.", "Это не доказывает, что группы одинаковы."),
    "Assumptions and practical relevance require researcher review.": (
        "Pieņēmumi un praktiskā nozīme jāpārskata pētniekam.",
        "Допущения и практическую значимость должен проверить исследователь."),
    "The result assumes independent observations and an appropriate sampling design.": (
        "Rezultāts pieņem, ka novērojumi ir neatkarīgi un izlase ir piemēroti veidota.",
        "Результат предполагает независимые наблюдения и подходящий способ отбора."),
    "Statistical significance does not establish causation or practical importance.": (
        "Statistiskā nozīmība nepierāda ne cēloņsakarību, ne praktisku nozīmi.",
        "Статистическая значимость не доказывает ни причинность, ни практическую важность."),
    "Confirm the outcome scale, group coding, and possible influential outliers.": (
        "Pārbaudiet rezultāta mainīgā skalu, grupu kodējumu un iespējamus ietekmīgus izlēcējus.",
        "Проверьте шкалу зависимой переменной, кодирование групп и возможные влиятельные "
        "выбросы."),
    "Excluded {n:n} records missing a group or outcome value.": (
        "Izslēgti ieraksti, kuros trūkst grupas vai rezultāta mainīgā vērtības: {n}.",
        "Исключено записей без группы или значения зависимой переменной: {n}."),
    "A small group can make estimates and p-values unstable.": (
        "Mazas grupas dēļ novērtējumi un p vērtības var būt nestabilas.",
        "Из-за малой группы оценки и p-значения могут быть неустойчивы."),
    "Welch tests group means.": (
        "Velča tests salīdzina grupu vidējos.", "Критерий Уэлча сравнивает групповые средние."),
    "Normality of residuals is especially relevant in small samples; a checkbox does not verify "
    "it.": (
        "Atlikumu normalitāte ir īpaši svarīga mazās izlasēs; atzīme izvēles rūtiņā to nepārbauda.",
        "Нормальность остатков особенно важна в малых выборках; отметка в окне её не проверяет."),
    "Hedges’ g is standardized using a pooled SD and is descriptive; its interpretation may be "
    "awkward if group variances differ strongly.": (
        "Hedžesa g ir standartizēts ar apvienoto SD un ir aprakstošs; ja grupu dispersijas stipri "
        "atšķiras, to var būt grūti interpretēt.",
        "g Хеджеса стандартизован по объединённому SD и носит описательный характер; если "
        "дисперсии групп сильно различаются, толковать его трудно."),
    "Mann–Whitney U tests rank/distribution differences; it is not generally a test of median "
    "differences unless shapes are comparable.": (
        "Manna–Vitnija U tests salīdzina rangus un sadalījumus; mediānu atšķirības tas pārbauda "
        "tikai tad, ja sadalījumu forma ir līdzīga.",
        "U-критерий Манна–Уитни сравнивает ранги и распределения; различие медиан он проверяет, "
        "только если формы распределений сходны."),
    "No confidence interval for the rank-biserial effect is reported in this version.": (
        "Rangu biseriālā efekta ticamības intervāls šajā analīzē nav dots.",
        "Доверительный интервал для рангово-бисериального эффекта в этом анализе не приводится."),

    # ----------------------------------------------- three and more groups
    "ANOVA / Kruskal–Wallis": ("ANOVA / Kraskela–Volisa tests", "ANOVA / критерий Краскела–Уоллиса"),
    "ANOVA / Kruskal–Wallis with post-hoc": (
        "ANOVA / Kraskela–Volisa tests ar pāru salīdzinājumiem",
        "ANOVA / критерий Краскела–Уоллиса с попарными сравнениями"),
    "Group descriptives (mean, SD, median):": (
        "Grupu apraksts (vidējais, SD, mediāna):", "Описание групп (среднее, SD, медиана):"),
    "Classical one-way ANOVA (SciPy, equal variances)": (
        "Klasiskā vienfaktora ANOVA (SciPy, vienādas dispersijas)",
        "Классический однофакторный ANOVA (SciPy, равные дисперсии)"),
    "Welch one-way ANOVA (SciPy, unequal variances)": (
        "Velča vienfaktora ANOVA (SciPy, nevienādas dispersijas)",
        "Однофакторный ANOVA Уэлча (SciPy, неравные дисперсии)"),
    "Tie-corrected Kruskal–Wallis H (SciPy asymptotic p-value)": (
        "Kraskela–Volisa H ar vienādo rangu korekciju (SciPy, asimptotiska p vērtība)",
        "H-критерий Краскела–Уоллиса с поправкой на одинаковые ранги (SciPy, асимптотическое "
        "p-значение)"),
    "Tie-corrected Kruskal–Wallis H; Monte Carlo permutation p ({n:n} permutations, seed "
    "{seed:n}) because a group has fewer than five values (asymptotic {p:p})": (
        "Kraskela–Volisa H ar vienādo rangu korekciju; Monte Karlo permutāciju p vērtība ({n} "
        "permutācijas, sākumvērtība {seed}), jo kādā grupā ir mazāk par piecām vērtībām "
        "(asimptotiskā {p})",
        "H-критерий Краскела–Уоллиса с поправкой на одинаковые ранги; перестановочное p-значение "
        "Монте-Карло ({n} перестановок, зерно {seed}), потому что в одной из групп меньше пяти "
        "значений (асимптотическое {p})"),
    "F({a:n}, {b:n}) = {f:n}  |  {p:p}": ("F({a}, {b}) = {f}  |  {p}", "F({a}, {b}) = {f}  |  {p}"),
    "H({a:n}) = {h:n}  |  {p:p}": ("H({a}) = {h}  |  {p}", "H({a}) = {h}  |  {p}"),
    "Descriptive η² = {e:n}  |  N = {n:n}  |  Groups = {k:n}": (
        "Aprakstošais η² = {e}  |  N = {n}  |  Grupas = {k}",
        "Описательная η² = {e}  |  N = {n}  |  Групп = {k}"),
    "Rank ε² (truncated at 0) = {e:n}  |  N = {n:n}  |  Groups = {k:n}": (
        "Rangu ε² (ne mazāks par 0) = {e}  |  N = {n}  |  Grupas = {k}",
        "Ранговый ε² (не меньше 0) = {e}  |  N = {n}  |  Групп = {k}"),
    "The overall group-difference test is statistically significant at .05.": (
        "Kopējais grupu atšķirību tests pie nozīmības līmeņa .05 ir statistiski nozīmīgs.",
        "Общий критерий различий между группами статистически значим на уровне .05."),
    "This does NOT show which specific groups differ.": (
        "Tas nerāda, tieši kuras grupas atšķiras.",
        "Он не показывает, какие именно группы различаются."),
    "Post-hoc comparisons with multiplicity adjustment are needed.": (
        "Vajadzīgi pāru salīdzinājumi ar korekciju vairākiem testiem.",
        "Нужны попарные сравнения с поправкой на множественность."),
    "No statistically significant overall group difference was detected at .05.": (
        "Pie nozīmības līmeņa .05 statistiski nozīmīga kopēja grupu atšķirība nav konstatēta.",
        "На уровне значимости .05 статистически значимое общее различие между группами не обнаружено."),
    "Note. Reported p-values are omnibus results only.": (
        "Piezīme. Dotās p vērtības attiecas tikai uz kopējo testu.",
        "Примечание. Приведённые p-значения относятся только к общему критерию."),
    "Run the separate post-hoc comparisons for pairwise-adjusted p-values when group assumptions "
    "support that analysis.": (
        "Koriģētās p vērtības grupu pāriem dod atsevišķi pāru salīdzinājumi, ja grupu pieņēmumi "
        "tos pieļauj.",
        "Скорректированные p-значения для пар групп дают отдельные попарные сравнения, если их "
        "допускают предпосылки."),
    "These are omnibus tests; even a significant p-value does not identify which groups differ.": (
        "Tie ir kopējie testi; arī nozīmīga p vērtība nepasaka, kuras grupas atšķiras.",
        "Это общие критерии; даже значимое p не говорит, какие группы различаются."),
    "Independence, outcome scale, sampling design and influential outliers need review.": (
        "Jāpārskata neatkarība, rezultāta mainīgā skala, izlases veidošana un ietekmīgi izlēcēji.",
        "Нужно проверить независимость, шкалу зависимой переменной, способ отбора и влиятельные "
        "выбросы."),
    "Post-hoc comparisons are separate; use the dedicated button to calculate adjusted pairwise "
    "p-values.": (
        "Pāru salīdzinājumi ir atsevišķi; koriģētās p vērtības grupu pāriem aprēķina ar tam "
        "paredzēto pogu.",
        "Попарные сравнения выполняются отдельно; скорректированные p-значения для пар "
        "рассчитывает специальная кнопка."),
    "Association or group differences do not establish causality.": (
        "Saistība vai grupu atšķirības nepierāda cēloņsakarību.",
        "Связь или различия групп не доказывают причинность."),
    "Excluded {n:n} records missing a group or outcome.": (
        "Izslēgti ieraksti, kuros trūkst grupas vai rezultāta mainīgā: {n}.",
        "Исключено записей без группы или зависимой переменной: {n}."),
    "Small groups can make estimates and assumptions fragile.": (
        "Mazas grupas padara novērtējumus un pieņēmumus nedrošus.",
        "Малые группы делают оценки и допущения ненадёжными."),
    "Groups with fewer than five values: {groups}.": (
        "Grupas, kurās ir mazāk par piecām vērtībām: {groups}.",
        "Группы, где меньше пяти значений: {groups}."),
    "The chi-square approximation is unreliable; the p-value is a permutation estimate.": (
        "Hī kvadrāta aproksimācija nav uzticama; p vērtība iegūta ar permutācijām.",
        "Приближение хи-квадрат ненадёжно; p-значение получено перестановками."),
    "Classical ANOVA assumes appropriate residual distributions and approximately equal variances "
    "across groups.": (
        "Klasiskā ANOVA pieņem piemērotu atlikumu sadalījumu un aptuveni vienādas dispersijas "
        "grupās.",
        "Классический ANOVA предполагает подходящее распределение остатков и примерно равные "
        "дисперсии в группах."),
    "Welch adjusts for unequal variances, but does not eliminate concerns about extreme outliers "
    "or markedly nonnormal small samples.": (
        "Velča ANOVA ņem vērā nevienādas dispersijas, bet nenovērš problēmas, ko rada galējas "
        "vērtības vai mazas izlases ar izteikti nenormālu sadalījumu.",
        "ANOVA Уэлча учитывает неравные дисперсии, но не снимает проблем с крайними выбросами и "
        "малыми выборками с явно ненормальным распределением."),
    "η² is descriptive between-group variation, NOT an effect size derived from the Welch-weighted "
    "F statistic.": (
        "η² apraksta izkliedi starp grupām; tas nav efekta lielums, kas iegūts no Velča F "
        "statistikas.",
        "η² описывает разброс между группами; это не размер эффекта, полученный из F-статистики "
        "Уэлча."),
    "Kruskal–Wallis tests rank/distribution differences; interpreting it as a test of medians "
    "requires additional distributional conditions.": (
        "Kraskela–Volisa tests salīdzina rangus un sadalījumus; lai to interpretētu kā mediānu "
        "testu, sadalījumiem jāizpilda papildu nosacījumi.",
        "Критерий Краскела–Уоллиса сравнивает ранги и распределения; чтобы толковать его как "
        "критерий медиан, распределения должны удовлетворять дополнительным условиям."),
    "Its p-value uses a chi-square approximation; group sizes should not be too small.": (
        "Tā p vērtība balstās uz hī kvadrāta aproksimāciju; grupas nedrīkst būt pārāk mazas.",
        "Его p-значение опирается на приближение хи-квадрат; группы не должны быть слишком "
        "малы."),
    "Post-hoc comparisons: {method:posthoc}": (
        "Pāru salīdzinājumi: {method}", "Попарные сравнения: {method}"),
    "Post-hoc pairwise comparisons": ("Pāru salīdzinājumi (post-hoc)", "Попарные сравнения (post-hoc)"),
    "Familywise-adjusted p-values; all pairwise group comparisons for the {method:omnibus} omnibus "
    "analysis.": (
        "p vērtības koriģētas saimei; salīdzināti visi grupu pāri pēc kopējā testa ({method}).",
        "p-значения скорректированы на семейство; сравнены все пары групп после общего критерия "
        "({method})."),
    "{n:n} of {all:n} group pairs have adjusted p < .05.": (
        "Grupu pāri, kuriem koriģētā p < .05: {n} no {all}.",
        "Пар групп со скорректированным p < .05: {n} из {all}."),
    "Interpret differences in their scientific context; p-values are not effect sizes.": (
        "Atšķirības interpretējiet pētījuma kontekstā; p vērtība nav efekta lielums.",
        "Толкуйте различия в контексте исследования; p-значение — не размер эффекта."),
    "Pairwise values are differences in group means (first minus second).": (
        "Pāru vērtības ir grupu vidējo starpības (pirmā mīnus otrā).",
        "Значения для пар — разности групповых средних (первая минус вторая)."),
    "The reported p-values control familywise error across all group pairs.": (
        "Dotās p vērtības ierobežo kļūdas risku visiem grupu pāriem kopā.",
        "Приведённые p-значения ограничивают риск ошибки для всех пар групп вместе."),
    "Intervals are simultaneous 95% confidence intervals, not unadjusted intervals.": (
        "Intervāli ir vienlaicīgi 95% ticamības intervāli, nevis nekoriģēti.",
        "Интервалы — совместные 95% доверительные, а не нескорректированные."),
    "Normality/independence/outliers and variance assumptions require review.": (
        "Jāpārskata pieņēmumi par normalitāti, neatkarību, izlēcējiem un dispersijām.",
        "Нужно проверить допущения о нормальности, независимости, выбросах и дисперсиях."),
    "Dunn compares mean ranks based on ALL groups (first minus second).": (
        "Danna tests salīdzina vidējos rangus, kas aprēķināti no visām grupām (pirmā mīnus otrā).",
        "Критерий Данна сравнивает средние ранги, рассчитанные по всем группам (первая минус "
        "вторая)."),
    "The z statistic uses the global tie correction and a normal approximation.": (
        "z statistikā lietota kopējā vienādo rangu korekcija un normālā aproksimācija.",
        "В статистике z учтены общая поправка на одинаковые ранги и нормальное приближение."),
    "Holm-adjusted p-values control familywise error for these comparisons.": (
        "p vērtības ar Holma korekciju ierobežo kļūdas risku visiem šiem salīdzinājumiem kopā.",
        "p-значения с поправкой Холма ограничивают риск ошибки для всех этих сравнений вместе."),
    "Confidence intervals are not implemented for Dunn comparisons.": (
        "Danna salīdzinājumiem ticamības intervāli nav doti.",
        "Для сравнений Данна доверительные интервалы не приводятся."),
    "Rank differences do not automatically establish median differences.": (
        "Rangu atšķirības vēl nepierāda mediānu atšķirības.",
        "Различия рангов сами по себе не доказывают различия медиан."),
    "The omnibus test was not significant at .05; interpret these pairwise comparisons as "
    "exploratory, not as confirmed differences.": (
        "Kopējais tests pie nozīmības līmeņa .05 nebija nozīmīgs; šos pāru salīdzinājumus uztveriet kā "
        "izpēti, nevis kā apstiprinātas atšķirības.",
        "Общий критерий на уровне значимости .05 не был значим; считайте эти попарные сравнения поисковыми, "
        "а не подтверждёнными различиями."),
    "Group membership, independent observations and scientific relevance must be verified; "
    "comparisons do not prove causality.": (
        "Jāpārbauda piederība grupām, novērojumu neatkarība un zinātniskā nozīme; salīdzinājumi "
        "nepierāda cēloņsakarību.",
        "Нужно проверить принадлежность к группам, независимость наблюдений и научный смысл; "
        "сравнения не доказывают причинность."),

    # ------------------------------------------------ two related measurements
    "Paired comparison": ("Divu saistītu mērījumu salīdzinājums", "Сравнение двух связанных измерений"),
    "Repeated measurements: {before} → {after}": (
        "Atkārtoti mērījumi: {before} → {after}", "Повторные измерения: {before} → {after}"),
    "Before: M = {m:n}, SD = {sd:n}, Mdn = {mdn:n}": (
        "Pirms: M = {m}, SD = {sd}, Mdn = {mdn}", "До: M = {m}, SD = {sd}, Mdn = {mdn}"),
    "After: M = {m:n}, SD = {sd:n}, Mdn = {mdn:n}": (
        "Pēc: M = {m}, SD = {sd}, Mdn = {mdn}", "После: M = {m}, SD = {sd}, Mdn = {mdn}"),
    "Complete pairs: {n:n}/{total:n}.": (
        "Pilnie pāri: {n}/{total}.", "Полные пары: {n}/{total}."),
    "A two-sided paired-samples t-test found t({df:n}) = {t:n}, {p:p}.": (
        "Divpusējs t tests pāru izlasēm: t({df}) = {t}, {p}.",
        "Двусторонний t-критерий для парных выборок: t({df}) = {t}, {p}."),
    "Mean change (after − before) = {d:n}, 95% CI [{low:n}, {high:n}].": (
        "Vidējā izmaiņa (pēc − pirms) = {d}, 95% TI [{low}, {high}].",
        "Среднее изменение (после − до) = {d}, 95% ДИ [{low}, {high}]."),
    "Cohen’s dz = {d:n}.": ("Koena dz = {d}.", "dz Коэна = {d}."),
    "A two-sided Wilcoxon signed-rank test yielded W = {w:n}, {p:p}.": (
        "Divpusējs Vilkoksona zīmju rangu tests: W = {w}, {p}.",
        "Двусторонний критерий знаковых рангов Уилкоксона: W = {w}, {p}."),
    "Median paired change (after − before) = {d:n} (descriptive).": (
        "Pāru izmaiņu mediāna (pēc − pirms) = {d} (aprakstoši).",
        "Медиана парных изменений (после − до) = {d} (описательно)."),
    "Matched-pairs rank-biserial r = {r:n}.": (
        "Pāru rangu biseriālais r = {r}.", "Рангово-бисериальный r для пар = {r}."),
    "Unchanged pairs: {n:n} (removed from ranks).": (
        "Pāri bez izmaiņām: {n} (rangos neiekļauti).",
        "Пары без изменений: {n} (в ранги не вошли)."),
    "Test method: {method:t}.": ("Testa metode: {method}.", "Критерий: {method}."),
    "Two-sided paired Student t-test (SciPy)": (
        "divpusējs Stjūdenta t tests pāriem (SciPy)",
        "двусторонний парный t-критерий Стьюдента (SciPy)"),
    "Two-sided Wilcoxon signed-rank (SciPy auto; zeros removed)": (
        "divpusējs Vilkoksona zīmju rangu tests (SciPy, automātiski; pāri bez izmaiņām izņemti)",
        "двусторонний критерий знаковых рангов Уилкоксона (SciPy, автоматически; пары без "
        "изменений исключены)"),
    "Result is statistically significant at .05 under the test assumptions.": (
        "Pie nozīmības līmeņa .05 rezultāts ir statistiski nozīmīgs, ja izpildās testa pieņēmumi.",
        "На уровне значимости .05 результат статистически значим, если выполнены допущения критерия."),
    "Result is not significant at .05; this does not establish equivalence.": (
        "Pie nozīmības līmeņa .05 rezultāts nav nozīmīgs; tas nepierāda, ka mērījumi ir vienādi.",
        "На уровне значимости .05 результат не значим; это не доказывает, что измерения одинаковы."),
    "Design, assumptions and practical meaning need independent review.": (
        "Pētījuma plāns, pieņēmumi un praktiskā nozīme jāpārskata atsevišķi.",
        "Дизайн, допущения и практический смысл нужно проверить отдельно."),
    "Row alignment must represent genuine repeated measurements of the same participant.": (
        "Katrā rindā jābūt viena un tā paša dalībnieka īstiem atkārtotiem mērījumiem.",
        "В каждой строке должны быть настоящие повторные измерения одного и того же участника."),
    "The study design and independence BETWEEN participants must be assessed.": (
        "Jāizvērtē pētījuma plāns un dalībnieku savstarpējā neatkarība.",
        "Нужно оценить дизайн исследования и независимость участников друг от друга."),
    "Statistical significance does not demonstrate causation or clinical importance.": (
        "Statistiskā nozīmība nepierāda ne cēloņsakarību, ne klīnisku nozīmi.",
        "Статистическая значимость не доказывает ни причинность, ни клиническую важность."),
    "Complete-case analysis excluded {n:n} participants with a missing measurement.": (
        "Izslēgti dalībnieki, kuriem trūkst kāda mērījuma: {n}.",
        "Исключено участников с пропущенным измерением: {n}."),
    "Small paired sample: estimates and inferential conclusions may be unstable.": (
        "Pāru ir maz: novērtējumi un secinājumi var būt nestabili.",
        "Пар мало: оценки и выводы могут быть неустойчивы."),
    "Paired t-test inference concerns the mean difference; review the difference distribution and "
    "influential observations.": (
        "Pāru t tests attiecas uz starpību vidējo; pārskatiet starpību sadalījumu un ietekmīgus "
        "novērojumus.",
        "Парный t-критерий относится к среднему разностей; проверьте распределение разностей и "
        "влиятельные наблюдения."),
    "Wilcoxon signed-rank uses nonzero differences and tests a symmetric signed-difference null, "
    "not automatically a median-change claim.": (
        "Vilkoksona zīmju rangu tests izmanto starpības, kas nav nulle, un pārbauda, vai tās ir "
        "simetriskas ap nulli; tas ne vienmēr ir secinājums par mediānas izmaiņu.",
        "Критерий знаковых рангов Уилкоксона использует ненулевые разности и проверяет их "
        "симметрию относительно нуля; это не всегда вывод об изменении медианы."),
    "{n:n} unchanged pairs were excluded from Wilcoxon ranking.": (
        "Pāri bez izmaiņām, kas Vilkoksona rangos nav iekļauti: {n}.",
        "Пар без изменений, не вошедших в ранги Уилкоксона: {n}."),
    "Ties/zero differences affect exact inference.": (
        "Vienādas un nulles starpības ietekmē eksakto p vērtību.",
        "Одинаковые и нулевые разности влияют на точное p-значение."),
    "SciPy selects the p-value method automatically; no confidence interval is shown.": (
        "p vērtības metodi SciPy izvēlas automātiski; ticamības intervāls nav rādīts.",
        "Способ расчёта p-значения SciPy выбирает автоматически; доверительный интервал не "
        "показан."),
    "No statistically significant paired change detected at .05.": (
        "Pie nozīmības līmeņa .05 statistiski nozīmīga izmaiņa nav konstatēta.",
        "На уровне значимости .05 статистически значимое изменение не обнаружено."),
    "This does not demonstrate equivalence or absence of change.": (
        "Tas nepierāda, ka mērījumi ir vienādi vai ka izmaiņu nav.",
        "Это не доказывает, что измерения одинаковы или что изменения нет."),
    "Statistically significant {direction:change} in mean scores (after versus before), under the "
    "paired t-test assumptions.": (
        "Statistiski nozīmīgs vidējo vērtību {direction} (pēc, salīdzinot ar pirms), ja izpildās "
        "pāru t testa pieņēmumi.",
        "Статистически значимое {direction} средних значений (после по сравнению с до), если "
        "выполнены допущения парного t-критерия."),
    "This does not establish causation.": (
        "Tas nepierāda cēloņsakarību.", "Это не доказывает причинность."),
    "Wilcoxon detected a signed-rank difference, but its direction is unclear.": (
        "Vilkoksona tests konstatēja rangu atšķirību, bet tās virziens nav skaidrs.",
        "Критерий Уилкоксона обнаружил различие рангов, но его направление неясно."),
    "Review individual changes and the distribution.": (
        "Pārskatiet atsevišķās izmaiņas un to sadalījumu.",
        "Просмотрите отдельные изменения и их распределение."),
    "Wilcoxon detected a statistically significant shift toward {direction:rank} after-scores "
    "under the signed-rank assumptions.": (
        "Vilkoksona tests konstatēja statistiski nozīmīgu nobīdi uz {direction} otrā mērījuma "
        "vērtībām, ja izpildās testa pieņēmumi.",
        "Критерий Уилкоксона обнаружил статистически значимый сдвиг к более {direction} значениям "
        "второго измерения, если выполнены допущения критерия."),
    "This is not automatically a test of mean or median change.": (
        "Tas ne vienmēr ir vidējā vai mediānas izmaiņas tests.",
        "Это не всегда проверка изменения среднего или медианы."),

    # -------------------------------------- three and more related measurements
    "Repeated measurements": ("Atkārtoti mērījumi", "Повторные измерения"),
    "APA 7-style repeated-measures summary (researcher review required)": (
        "Atkārtotu mērījumu kopsavilkums APA 7 stilā (pētniekam jāpārskata)",
        "Сводка повторных измерений в стиле APA 7 (требует проверки исследователем)"),
    "Method: Friedman (ordinal/rank-based)": (
        "Metode: Frīdmana tests (ordināliem datiem, rangi)",
        "Метод: критерий Фридмана (порядковые данные, ранги)"),
    "Method: One-factor repeated-measures ANOVA": (
        "Metode: vienfaktora atkārtotu mērījumu ANOVA",
        "Метод: однофакторный ANOVA с повторными измерениями"),
    "Complete participants N = {n:n}/{total:n}": (
        "Dalībnieki ar visiem mērījumiem N = {n}/{total}",
        "Участники со всеми измерениями N = {n}/{total}"),
    "Occasion descriptives:": ("Mērījumu reižu apraksts:", "Описание моментов измерения:"),
    "Friedman χ²({df:n}, N = {n:n}) = {chi:n}, {p:p}": (
        "Frīdmana χ²({df}, N = {n}) = {chi}, {p}", "χ² Фридмана({df}, N = {n}) = {chi}, {p}"),
    "Kendall’s W = {w:n} | Occasions = {k:n}": (
        "Kendala W = {w} | Mērījumu reizes = {k}", "W Кендалла = {w} | Моментов измерения = {k}"),
    "Repeated-measures ANOVA F({a:n}, {b:n}) = {f:n}, {p:p} [Greenhouse–Geisser]": (
        "Atkārtotu mērījumu ANOVA F({a}, {b}) = {f}, {p} [Grīnhausa–Geisera korekcija]",
        "ANOVA с повторными измерениями F({a}, {b}) = {f}, {p} [поправка Гринхауса–Гейссера]"),
    "Uncorrected F({a:n}, {b:n}) {p:p}; εGG = {e:n}, partial η² = {eta:n}": (
        "Bez korekcijas F({a}, {b}) {p}; εGG = {e}, daļējais η² = {eta}",
        "Без поправки F({a}, {b}) {p}; εGG = {e}, частичная η² = {eta}"),
    "An overall change across the repeated occasions was detected at .05 under the selected test "
    "assumptions.": (
        "Pie nozīmības līmeņa .05 starp mērījumu reizēm konstatēta kopēja izmaiņa, ja izpildās izvēlētā "
        "testa pieņēmumi.",
        "На уровне значимости .05 обнаружено общее изменение между моментами измерения, если выполнены "
        "допущения выбранного критерия."),
    "Inspect Holm-adjusted pairwise tests to locate differences.": (
        "Kuras reizes atšķiras, rāda pāru testi ar Holma korekciju.",
        "Какие моменты различаются, показывают попарные критерии с поправкой Холма."),
    "Causation is not established.": (
        "Cēloņsakarība nav pierādīta.", "Причинность не доказана."),
    "No significant overall change was detected at .05.": (
        "Pie nozīmības līmeņa .05 nozīmīga kopēja izmaiņa nav konstatēta.",
        "На уровне значимости .05 значимое общее изменение не обнаружено."),
    "This does not establish that the occasions are equivalent.": (
        "Tas nepierāda, ka mērījumu reizes ir vienādas.",
        "Это не доказывает, что моменты измерения одинаковы."),
    "Pairwise comparisons (after − before; two-sided, Holm-adjusted):": (
        "Pāru salīdzinājumi (pēc − pirms; divpusēji, ar Holma korekciju):",
        "Попарные сравнения (после − до; двусторонние, с поправкой Холма):"),
    "Holm-adjusted pairwise comparisons": (
        "Pāru salīdzinājumi ar Holma korekciju", "Попарные сравнения с поправкой Холма"),
    "Each row must contain aligned measurements from ONE participant; participants must be "
    "independent of each other.": (
        "Katrā rindā jābūt viena dalībnieka saskaņotiem mērījumiem; dalībniekiem jābūt savstarpēji "
        "neatkarīgiem.",
        "В каждой строке должны быть согласованные измерения одного участника; участники должны "
        "быть независимы друг от друга."),
    "Columns must measure the same construct with comparable scoring and known occasion order.": (
        "Kolonnās jābūt vienam un tam pašam konstruktam ar salīdzināmu vērtējumu un zināmu "
        "mērījumu secību.",
        "Столбцы должны измерять один и тот же конструкт с сопоставимыми баллами и известным "
        "порядком измерений."),
    "Missing values are removed listwise; review missingness and potential bias.": (
        "Rindas ar trūkstošām vērtībām ir izslēgtas; pārskatiet, kāpēc vērtību trūkst un vai tas "
        "nerada nobīdi.",
        "Строки с пропусками исключены; проверьте, почему значения пропущены и не вносит ли это "
        "смещение."),
    "Differences alone cannot establish a causal treatment effect.": (
        "Atšķirības vienas pašas nepierāda iejaukšanās cēlonisku ietekmi.",
        "Одни лишь различия не доказывают причинного действия вмешательства."),
    "Post-hoc comparisons use Holm correction across all selected occasion pairs.": (
        "Pāru salīdzinājumiem lietota Holma korekcija visiem izvēlētajiem mērījumu reižu pāriem.",
        "В попарных сравнениях применена поправка Холма по всем выбранным парам моментов."),
    "{n:n} of {total:n} participants were excluded due to incomplete measurements.": (
        "Izslēgti dalībnieki ar nepilniem mērījumiem: {n} no {total}.",
        "Исключено участников с неполными измерениями: {n} из {total}."),
    "Small repeated-measures sample; review distributions and precision.": (
        "Atkārtoto mērījumu izlase ir maza; pārskatiet sadalījumus un precizitāti.",
        "Выборка повторных измерений мала; проверьте распределения и точность."),
    "Friedman compares within-person ranks, not automatically the original score means.": (
        "Frīdmana tests salīdzina rangus katra cilvēka ietvaros, nevis sākotnējo vērtību vidējos.",
        "Критерий Фридмана сравнивает ранги внутри каждого человека, а не средние исходных "
        "баллов."),
    "Its p-value uses the asymptotic chi-square approximation; ties are corrected in SciPy.": (
        "Tā p vērtība balstās uz asimptotisku hī kvadrāta aproksimāciju; vienādos rangus koriģē "
        "SciPy.",
        "Его p-значение опирается на асимптотическое приближение хи-квадрат; поправку на "
        "одинаковые ранги делает SciPy."),
    "The primary RM ANOVA p-value uses Greenhouse–Geisser degrees-of-freedom correction.": (
        "Atkārtotu mērījumu ANOVA galvenajai p vērtībai brīvības pakāpes koriģētas pēc "
        "Grīnhausa–Geisera.",
        "Для основного p-значения ANOVA с повторными измерениями степени свободы скорректированы "
        "по Гринхаусу–Гейссеру."),
    "Uncorrected p is shown for transparency, not as the default inference.": (
        "Nekoriģētā p vērtība dota pārskatāmībai, nevis kā galvenais secinājums.",
        "Нескорректированное p приведено для прозрачности, а не как основной вывод."),
    "Mauchly’s sphericity test is not implemented and is NOT claimed to be passed.": (
        "Mauchly sfēriskuma tests nav veikts, un netiek apgalvots, ka tas ir izturēts.",
        "Критерий сферичности Моучли не выполнялся, и не утверждается, что он пройден."),
    "Review within-person difference distributions, influential observations and design.": (
        "Pārskatiet viena cilvēka vērtību starpību sadalījumu, ietekmīgus novērojumus un pētījuma "
        "plānu.",
        "Проверьте распределения разностей внутри участников, влиятельные наблюдения и дизайн."),
    "Holm-adjusted post-hoc p-values do not supply multiplicity-adjusted confidence intervals; "
    "none are reported.": (
        "Pāru salīdzinājumiem ar Holma korekciju nav atbilstošu koriģētu ticamības intervālu; tie "
        "nav doti.",
        "Для попарных сравнений с поправкой Холма нет соответствующих скорректированных "
        "доверительных интервалов; они не приведены."),
    "The Wilcoxon post-hoc effect is matched-pairs rank-biserial r; zero differences are omitted "
    "from ranking.": (
        "Vilkoksona pāru salīdzinājumu efekts ir pāru rangu biseriālais r; nulles starpības rangos "
        "nav iekļautas.",
        "Эффект попарных сравнений Уилкоксона — рангово-бисериальный r для пар; нулевые разности в "
        "ранги не входят."),
    "Paired t post-hoc effect sizes are Cohen’s dz, with after minus before as direction.": (
        "Pāru t testu efekta lielums ir Koena dz; virziens – pēc mīnus pirms.",
        "Размер эффекта парных t-критериев — dz Коэна; направление — после минус до."),

    # ------------------------------------------------------ linear regression
    "Linear regression": ("Lineārā regresija", "Линейная регрессия"),
    "Simple linear regression: {outcome} ~ {predictors:plus}": (
        "Vienkāršā lineārā regresija: {outcome} ~ {predictors}",
        "Простая линейная регрессия: {outcome} ~ {predictors}"),
    "Multiple linear regression: {outcome} ~ {predictors:plus}": (
        "Daudzfaktoru lineārā regresija: {outcome} ~ {predictors}",
        "Множественная линейная регрессия: {outcome} ~ {predictors}"),
    "Complete cases: N = {n:n}/{total:n}": (
        "Pilnie gadījumi: N = {n}/{total}", "Полные случаи: N = {n}/{total}"),
    "R² = {r:n}, adjusted R² = {a:n}": (
        "R² = {r}, koriģētais R² = {a}", "R² = {r}, скорректированный R² = {a}"),
    "Model F({a:n}, {b:n}) = {f:n}, {p:p}.": (
        "Modeļa F({a}, {b}) = {f}, {p}.", "F модели({a}, {b}) = {f}, {p}."),
    "Coefficient inference uses HC3 robust standard errors (t-based 95% CI).": (
        "Koeficientiem lietotas robustās HC3 standartkļūdas (95% TI no t sadalījuma).",
        "Для коэффициентов взяты робастные стандартные ошибки HC3 (95% ДИ по t-распределению)."),
    "Coefficient inference uses classical OLS standard errors (95% CI).": (
        "Koeficientiem lietotas klasiskās OLS standartkļūdas (95% TI).",
        "Для коэффициентов взяты классические стандартные ошибки OLS (95% ДИ)."),
    "Residual Shapiro–Wilk {s:p}; Breusch–Pagan {b:p}; Cook's D > 4/N in {n:n} cases.": (
        "Atlikumu Šapiro–Vilka tests: {s}; Breuša–Pagana tests: {b}; gadījumi ar Kuka D > 4/N: "
        "{n}.",
        "Критерий Шапиро–Уилка для остатков: {s}; критерий Бройша–Пагана: {b}; случаев с D Кука "
        "> 4/N: {n}."),
    "OLS estimates associations conditional on the included predictors, NOT causal effects.": (
        "OLS novērtē saistības, ņemot vērā iekļautos prediktorus, nevis cēloniskus efektus.",
        "OLS оценивает связи с учётом включённых предикторов, а не причинные эффекты."),
    "Confirm linearity, independent observations, measurement scales, and study design.": (
        "Pārbaudiet linearitāti, novērojumu neatkarību, mērījumu skalas un pētījuma plānu.",
        "Проверьте линейность, независимость наблюдений, шкалы измерения и дизайн исследования."),
    "Residual normality matters for small-sample inference, not for OLS coefficients alone.": (
        "Atlikumu normalitāte ir svarīga secinājumiem mazās izlasēs, nevis pašiem OLS "
        "koeficientiem.",
        "Нормальность остатков важна для выводов в малых выборках, а не для самих коэффициентов "
        "OLS."),
    "A nonsignificant assumption test does not prove its assumption holds.": (
        "Nenozīmīgs pieņēmuma tests nepierāda, ka pieņēmums izpildās.",
        "Незначимая проверка допущения не доказывает, что оно выполнено."),
    "Predictors are treated as quantitative; category codes are NOT automatically dummy-coded.": (
        "Prediktori uztverti kā kvantitatīvi; kategoriju kodi netiek automātiski pārveidoti "
        "fiktīvajos mainīgajos.",
        "Предикторы считаются количественными; коды категорий не превращаются в фиктивные "
        "переменные автоматически."),
    "Excluded {n:n} rows with missing values (listwise).": (
        "Izslēgtas rindas ar trūkstošām vērtībām: {n}.", "Исключено строк с пропусками: {n}."),
    "HC3 heteroskedasticity-robust standard errors and t-based confidence intervals apply to "
    "coefficients; model F remains the conventional OLS F.": (
        "Koeficientiem lietotas pret heteroskedasticitāti robustas HC3 standartkļūdas un "
        "ticamības intervāli no t sadalījuma; modeļa F ir parastais OLS F.",
        "Для коэффициентов взяты устойчивые к гетероскедастичности стандартные ошибки HC3 и "
        "доверительные интервалы по t-распределению; F модели — обычный F OLS."),
    "The model gives the outcome exactly: nothing is left over.": (
        "Modelis dod iznākumu precīzi: nekas nepaliek pāri.",
        "Модель даёт исход точно: ничего не остаётся."),
    "Its standard errors, tests and checks describe rounding errors only.": (
        "Tā standartkļūdas, testi un pārbaudes apraksta tikai noapaļošanas kļūdas.",
        "Её стандартные ошибки, критерии и проверки описывают только ошибки округления."),
    "Is the outcome calculated from these variables, as a total is from its parts?": (
        "Vai iznākums ir aprēķināts no šiem mainīgajiem, kā kopsumma no savām daļām?",
        "Не вычислен ли исход из этих переменных, как сумма из своих частей?"),
    "{n:n} person(s) alone decide a coefficient: the only one of a category, or the only one with "
    "another value.": (
        "Cilvēki, kas vieni paši nosaka kādu koeficientu, jo ir vienīgie savā kategorijā vai vienīgie ar "
        "citu vērtību: {n}.",
        "Людей, которые одни определяют коэффициент, потому что они единственные в категории или только у "
        "них другое значение: {n}."),
    "The model gives their answer exactly, the coefficient rests on them, and Cook's distance is not "
    "defined for them.": (
        "Viņu atbildi modelis dod precīzi, koeficients balstās uz viņiem, un Kuka attālums viņiem nav "
        "definēts.",
        "Их ответ модель даёт точно, коэффициент держится на них, а расстояние Кука для них не определено."),
    "Residual Shapiro–Wilk p < .05; examine the Q–Q plot.": (
        "Atlikumu Šapiro–Vilka p < .05; aplūkojiet Q–Q grafiku.",
        "p Шапиро–Уилка для остатков < .05; посмотрите график Q–Q."),
    "Breusch–Pagan p < .05 suggests nonconstant residual variance.": (
        "Breuša–Pagana p < .05 norāda uz nevienādu atlikumu dispersiju.",
        "p Бройша–Пагана < .05 говорит о непостоянной дисперсии остатков."),
    "{n:n} observations have Cook's D > 4/N; review influence, do not automatically delete "
    "them.": (
        "Novērojumi ar Kuka D > 4/N: {n}; pārskatiet to ietekmi, bet neizdzēsiet tos automātiski.",
        "Наблюдений с D Кука > 4/N: {n}; проверьте их влияние, но не удаляйте их автоматически."),
    "One or more predictors have VIF > 5; inspect multicollinearity.": (
        "Vienam vai vairākiem prediktoriem VIF > 5; pārbaudiet multikolinearitāti.",
        "У одного или нескольких предикторов VIF > 5; проверьте мультиколлинеарность."),
    "Small sample; estimates and assumption tests may be unstable.": (
        "Maza izlase; novērtējumi un pieņēmumu testi var būt nestabili.",
        "Малая выборка; оценки и проверки допущений могут быть неустойчивы."),
    "The fitted model explains {r:n} of variation in this sample.": (
        "Modelis izskaidro {r} dispersijas šajā izlasē.",
        "Модель объясняет {r} дисперсии в этой выборке."),
    "The overall classical OLS F test is significant at .05, but does not establish causality or "
    "validate assumptions.": (
        "Modeļa kopējais OLS F tests pie nozīmības līmeņa .05 ir nozīmīgs, bet tas nepierāda ne "
        "cēloņsakarību, ne to, ka pieņēmumi izpildās.",
        "Общий F-критерий OLS для модели значим на уровне .05, но он не доказывает ни причинности, "
        "ни выполнения допущений."),
    "The overall classical OLS F test is not significant at .05; this does not prove that the "
    "predictors have no association.": (
        "Modeļa kopējais OLS F tests pie nozīmības līmeņa .05 nav nozīmīgs; tas nepierāda, ka prediktoriem "
        "nav saistības ar rezultātu.",
        "Общий F-критерий OLS для модели не значим на уровне .05; это не доказывает, что "
        "предикторы не связаны с зависимой переменной."),

    # ---------------------------------------------------- logistic regression
    "Binary logistic regression": ("Binārā loģistiskā regresija", "Бинарная логистическая регрессия"),
    "APA 7-style binary logistic regression (researcher review required)": (
        "Binārā loģistiskā regresija APA 7 stilā (pētniekam jāpārskata)",
        "Бинарная логистическая регрессия в стиле APA 7 (требует проверки исследователем)"),
    "Outcome: {outcome} (0 = no event, 1 = event)": (
        "Iznākums: {outcome} (0 = notikuma nav, 1 = notikums ir)",
        "Исход: {outcome} (0 = события нет, 1 = событие есть)"),
    "Quantitative predictors: {names}": (
        "Kvantitatīvie prediktori: {names}", "Количественные предикторы: {names}"),
    "Events: {a:n}; non-events: {b:n}": (
        "Notikumi: {a}; bez notikuma: {b}", "События: {a}; без события: {b}"),
    "Binary logistic regression | N = {n:n}": (
        "Binārā loģistiskā regresija | N = {n}", "Бинарная логистическая регрессия | N = {n}"),
    "Events (1) = {a:n} | Non-events (0) = {b:n}": (
        "Notikumi (1) = {a} | Bez notikuma (0) = {b}", "События (1) = {a} | Без события (0) = {b}"),
    "Likelihood-ratio χ²({df:n}) = {chi:n}, {p:p}": (
        "Ticamības attiecības χ²({df}) = {chi}, {p}", "χ² отношения правдоподобия({df}) = {chi}, {p}"),
    "McFadden pseudo-R² = {r:n} | Training-data ROC AUC = {auc:n}": (
        "McFadden pseido-R² = {r} | ROC AUC modeļa datos = {auc}",
        "Псевдо-R² Макфаддена = {r} | ROC AUC на данных модели = {auc}"),
    "The overall logistic model improves the likelihood fit relative to the intercept-only model "
    "at the .05 level.": (
        "Loģistiskais modelis pie nozīmības līmeņa .05 datiem atbilst labāk nekā modelis bez prediktoriem.",
        "Логистическая модель на уровне значимости .05 описывает данные лучше, чем модель без предикторов."),
    "The overall likelihood-ratio test is not significant at .05; this does not demonstrate that "
    "predictors are unrelated to the event.": (
        "Kopējais ticamības attiecības tests pie nozīmības līmeņa .05 nav nozīmīgs; tas nepierāda, ka "
        "prediktori ar notikumu nav saistīti.",
        "Общий критерий отношения правдоподобия на уровне значимости .05 не значим; это не доказывает, что "
        "предикторы не связаны с событием."),
    "ORs are changes in odds per unit, not risk ratios.": (
        "OR ir izredžu izmaiņa uz vienu vienību, nevis risku attiecība.",
        "OR — изменение шансов на единицу, а не отношение рисков."),
    "ROC AUC is in-sample only; it must not be treated as validated accuracy.": (
        "ROC AUC attiecas tikai uz šo izlasi; to nedrīkst uzskatīt par pārbaudītu precizitāti.",
        "ROC AUC относится только к этой выборке; его нельзя считать проверенной точностью."),
    "Coefficients (Wald inference; 95% CI for odds ratio):": (
        "Koeficienti (Valda tests; 95% TI izredžu attiecībai):",
        "Коэффициенты (критерий Вальда; 95% ДИ для отношения шансов):"),
    "Odds ratios and 95% confidence intervals": (
        "Izredžu attiecības un 95% ticamības intervāli",
        "Отношения шансов и 95% доверительные интервалы"),
    "Note. OR is odds ratio, not risk ratio.": (
        "Piezīme. OR ir izredžu attiecība, nevis risku attiecība.",
        "Примечание. OR — отношение шансов, а не отношение рисков."),
    "McFadden pseudo-R² is not the same as linear regression R².": (
        "McFadden pseido-R² nav tas pats, kas lineārās regresijas R².",
        "Псевдо-R² Макфаддена — не то же, что R² линейной регрессии."),
    "ROC AUC comes from the model's training observations and is not an external validation or a "
    "clinical decision rule.": (
        "ROC AUC aprēķināts tiem pašiem novērojumiem, no kuriem veidots modelis; tā nav ārēja "
        "validācija vai klīnisku lēmumu noteikums.",
        "ROC AUC рассчитан по тем же наблюдениям, на которых построена модель; это не внешняя "
        "проверка и не правило клинических решений."),
    "Outcome is coded 0 = no event, 1 = event.": (
        "Iznākums kodēts 0 = notikuma nav, 1 = notikums ir.",
        "Исход закодирован: 0 = события нет, 1 = событие есть."),
    "Check that 1 means the intended event.": (
        "Pārbaudiet, vai 1 tiešām apzīmē pētāmo notikumu.",
        "Проверьте, что 1 действительно означает изучаемое событие."),
    "Odds ratios describe multiplicative changes in ODDS per one-unit predictor increase; they are "
    "not risk ratios.": (
        "Izredžu attiecība rāda, cik reižu mainās izredzes, ja prediktors pieaug par vienu "
        "vienību; tā nav risku attiecība.",
        "Отношение шансов показывает, во сколько раз меняются шансы при росте предиктора на "
        "единицу; это не отношение рисков."),
    "Only numerical quantitative predictors are supported; nominal categories need explicit "
    "coding.": (
        "Prediktori var būt tikai kvantitatīvi skaitļi; nominālas kategorijas vispirms jākodē.",
        "Предикторы могут быть только количественными; номинальные категории нужно сначала "
        "закодировать."),
    "Independence of rows, the logit-linearity assumption, confounders and influential cases "
    "require researcher review.": (
        "Pētniekam jāpārskata rindu neatkarība, logita linearitāte, jaucējfaktori un ietekmīgi "
        "gadījumi.",
        "Исследователь должен проверить независимость строк, линейность логита, смешивающие "
        "факторы и влиятельные случаи."),
    "Maximum-likelihood Wald p-values and 95% confidence intervals are approximate, especially in "
    "small samples.": (
        "Valda testa p vērtības un 95% ticamības intervāli (maksimālās ticamības metode) ir "
        "aptuveni, īpaši mazās izlasēs.",
        "p-значения критерия Вальда и 95% доверительные интервалы (метод максимального "
        "правдоподобия) приближённые, особенно в малых выборках."),
    "McFadden's pseudo-R² is NOT the proportion of explained outcome variance.": (
        "McFadden pseido-R² nav izskaidrotās iznākuma dispersijas daļa.",
        "Псевдо-R² Макфаддена — не доля объяснённой дисперсии исхода."),
    "ROC AUC is calculated on the SAME data used to fit the model; it is optimistic and NOT "
    "validated predictive performance.": (
        "ROC AUC aprēķināts tiem pašiem datiem, no kuriem veidots modelis; tas ir optimistisks un "
        "nerāda pārbaudītu prognozēšanas spēju.",
        "ROC AUC рассчитан по тем же данным, на которых построена модель; он завышен и не "
        "показывает проверенной предсказательной способности."),
    "No causal conclusions or clinical decision thresholds can be drawn from this analysis.": (
        "No šīs analīzes nevar izdarīt cēloniskus secinājumus vai noteikt klīnisku lēmumu "
        "robežvērtības.",
        "Из этого анализа нельзя делать причинных выводов или выводить пороги клинических "
        "решений."),
    "Excluded {n:n} observations with missing values (listwise).": (
        "Izslēgti novērojumi ar trūkstošām vērtībām: {n}.",
        "Исключено наблюдений с пропусками: {n}."),
    "Limited events/non-events relative to predictors; estimates may be unstable.": (
        "Notikumu vai gadījumu bez notikuma ir maz, salīdzinot ar prediktoru skaitu; novērtējumi "
        "var būt nestabili.",
        "Событий или случаев без события мало по сравнению с числом предикторов; оценки могут быть "
        "неустойчивы."),
    "Events-per-predictor is only a rough heuristic.": (
        "Notikumu skaits uz prediktoru ir tikai aptuvens orientieris.",
        "Число событий на предиктор — лишь грубый ориентир."),
    "Very large predictor magnitudes can affect numerical stability.": (
        "Ļoti lielas prediktoru vērtības var ietekmēt aprēķina stabilitāti.",
        "Очень большие значения предикторов могут влиять на устойчивость вычислений."),
    "Some fitted probabilities are near 0 or 1; inspect possible quasi-separation and "
    "overfitting.": (
        "Dažas prognozētās varbūtības ir tuvu 0 vai 1; pārbaudiet, vai prediktori gandrīz pilnīgi "
        "neatdala iznākumus un vai modelis nav pārmērīgi pielāgots datiem.",
        "Некоторые предсказанные вероятности близки к 0 или 1; проверьте возможное почти полное "
        "разделение исходов и переобучение."),

    # ----------------------------------------------------------------- ANCOVA
    "ANCOVA / General Linear Model": (
        "ANCOVA / vispārīgais lineārais modelis", "ANCOVA / общая линейная модель"),
    "APA 7-style Gaussian general linear model (researcher review required)": (
        "Vispārīgais lineārais modelis APA 7 stilā (pētniekam jāpārskata)",
        "Общая линейная модель в стиле APA 7 (требует проверки исследователем)"),
    "Method: ANCOVA with common covariate slopes": (
        "Metode: ANCOVA ar kopīgiem kovariātu slīpumiem",
        "Метод: ANCOVA с общими наклонами ковариат"),
    "Method: Group-by-covariate interaction GLM": (
        "Metode: lineārais modelis ar grupas un kovariāta mijiedarbību",
        "Метод: линейная модель с взаимодействием группы и ковариаты"),
    "Outcome: {outcome} | Group factor: {group}": (
        "Rezultāta mainīgais: {outcome} | Grupas faktors: {group}",
        "Зависимая переменная: {outcome} | Групповой фактор: {group}"),
    "Quantitative covariates: {names}": (
        "Kvantitatīvie kovariāti: {names}", "Количественные ковариаты: {names}"),
    "Covariate reference values (complete-case grand means):": (
        "Kovariātu atsauces vērtības (pilno gadījumu kopējie vidējie):",
        "Опорные значения ковариат (общие средние полных случаев):"),
    "ANCOVA (common slopes) | Complete N = {n:n}/{total:n}": (
        "ANCOVA (kopīgi slīpumi) | Pilnie gadījumi N = {n}/{total}",
        "ANCOVA (общие наклоны) | Полные случаи N = {n}/{total}"),
    "Interaction GLM (conditional group effect) | Complete N = {n:n}/{total:n}": (
        "Modelis ar mijiedarbību (nosacīts grupas efekts) | Pilnie gadījumi N = {n}/{total}",
        "Модель с взаимодействием (условный эффект группы) | Полные случаи N = {n}/{total}"),
    "Group F({a:n}, {b:n}) = {f:n}, {p:p}": (
        "Grupas F({a}, {b}) = {f}, {p}", "F группы({a}, {b}) = {f}, {p}"),
    "Partial η² = {e:n} | R² = {r:n}": (
        "Daļējais η² = {e} | R² = {r}", "Частичная η² = {e} | R² = {r}"),
    "Joint slope-interaction F({a:n}, {b:n}) = {f:n}, {p:p}": (
        "Slīpumu atšķirības (mijiedarbības) F({a}, {b}) = {f}, {p}",
        "F различия наклонов (взаимодействия)({a}, {b}) = {f}, {p}"),
    "There is evidence of a group difference at the covariate reference values at .05.": (
        "Pie nozīmības līmeņa .05 ir pierādījumi, ka grupas atšķiras pie kovariātu atsauces vērtībām.",
        "На уровне значимости .05 есть основания считать, что группы различаются при опорных значениях "
        "ковариат."),
    "No statistically significant group difference was detected at the reference covariate values "
    "at .05.": (
        "Pie nozīmības līmeņa .05 statistiski nozīmīga grupu atšķirība pie kovariātu atsauces vērtībām nav "
        "konstatēta.",
        "На уровне значимости .05 статистически значимое различие групп при опорных значениях ковариат не "
        "обнаружено."),
    "The group comparison is CONDITIONAL on the reported covariate reference values; it is not a "
    "constant group effect across all scores.": (
        "Grupu salīdzinājums attiecas uz norādītajām kovariātu atsauces vērtībām; tas nav visām "
        "vērtībām vienāds grupas efekts.",
        "Сравнение групп относится к указанным опорным значениям ковариат; это не одинаковый для "
        "всех значений эффект группы."),
    "This adjusted comparison assumes common regression slopes; a nonsignificant interaction check "
    "does not prove them parallel.": (
        "Koriģētais salīdzinājums pieņem kopīgus regresijas slīpumus; nenozīmīga mijiedarbības "
        "pārbaude nepierāda, ka tie ir paralēli.",
        "Скорректированное сравнение предполагает общие наклоны регрессии; незначимая проверка "
        "взаимодействия не доказывает, что они параллельны."),
    "Inspect Holm-adjusted pairs and the scientific design.": (
        "Pārskatiet grupu pārus ar Holma korekciju un pētījuma plānu.",
        "Проверьте пары групп с поправкой Холма и дизайн исследования."),
    "This does not establish group equivalence.": (
        "Tas nepierāda, ka grupas ir vienādas.", "Это не доказывает, что группы одинаковы."),
    "Adjusted group means (at the covariate reference):": (
        "Koriģētie grupu vidējie (pie kovariātu atsauces vērtībām):",
        "Скорректированные средние групп (при опорных значениях ковариат):"),
    "Adjusted group means at covariate reference": (
        "Koriģētie grupu vidējie pie kovariātu atsauces vērtībām",
        "Скорректированные средние групп при опорных значениях ковариат"),
    "Holm-adjusted group comparisons": (
        "Grupu salīdzinājumi ar Holma korekciju", "Сравнения групп с поправкой Холма"),
    "Adjusted mean comparisons (second − first):": (
        "Koriģēto vidējo salīdzinājumi (otrā − pirmā):",
        "Сравнения скорректированных средних (вторая − первая):"),
    "Residual Shapiro–Wilk {s:p}; median-centered Levene {l:p}; {n:n} observations have Cook's D > "
    "4/N.": (
        "Atlikumu Šapiro–Vilka tests: {s}; Levēna tests ar mediānu: {l}; novērojumi ar Kuka D > "
        "4/N: {n}.",
        "Критерий Шапиро–Уилка для остатков: {s}; критерий Левена по медиане: {l}; наблюдений с D "
        "Кука > 4/N: {n}."),
    "General Linear Model means an identity-link Gaussian linear model, NOT generalized linear "
    "models.": (
        "Vispārīgais lineārais modelis šeit ir parastais lineārais modelis ar normāliem "
        "atlikumiem, nevis vispārinātie lineārie modeļi.",
        "Общая линейная модель здесь — обычная линейная модель с нормальными остатками, а не "
        "обобщённые линейные модели."),
    "Grouping is a categorical factor; covariates are treated as quantitative.": (
        "Grupa ir kategoriāls faktors; kovariāti uztverti kā kvantitatīvi.",
        "Группа — категориальный фактор; ковариаты считаются количественными."),
    "All group contrasts and adjusted means are estimated at the COMPLETE-CASE grand mean of each "
    "covariate.": (
        "Visi grupu salīdzinājumi un koriģētie vidējie aprēķināti pie katra kovariāta kopējā "
        "vidējā (pilnie gadījumi).",
        "Все сравнения групп и скорректированные средние рассчитаны при общем среднем каждой "
        "ковариаты (полные случаи)."),
    "Interpretation depends on independent observations, linearity, appropriate residual errors, "
    "covariate timing and study design.": (
        "Interpretācija ir atkarīga no novērojumu neatkarības, linearitātes, atlikumu sadalījuma, "
        "kovariātu mērīšanas laika un pētījuma plāna.",
        "Толкование зависит от независимости наблюдений, линейности, распределения остатков, "
        "времени измерения ковариат и дизайна исследования."),
    "Holm-adjusted pairwise p-values control familywise error; individual 95% CIs are NOT "
    "multiplicity-adjusted.": (
        "Pāru p vērtības ar Holma korekciju ierobežo kļūdas risku visai saimei; individuālie 95% "
        "TI pēc testu skaita nav koriģēti.",
        "Попарные p-значения с поправкой Холма ограничивают риск ошибки для всего семейства; "
        "индивидуальные 95% ДИ на множественность не скорректированы."),
    "A nonsignificant diagnostic does NOT prove any assumption holds.": (
        "Nenozīmīgs diagnostikas tests nepierāda, ka pieņēmums izpildās.",
        "Незначимая диагностика не доказывает, что допущение выполнено."),
    "Neither statistical significance nor adjusted group differences demonstrate causality.": (
        "Ne statistiskā nozīmība, ne koriģētas grupu atšķirības nepierāda cēloņsakarību.",
        "Ни статистическая значимость, ни скорректированные различия групп не доказывают "
        "причинность."),
    "Group effects are CONDITIONAL on reference covariates; nonparallel slopes prevent "
    "interpreting them as a constant group difference.": (
        "Grupas efekti attiecas uz kovariātu atsauces vērtībām; ja slīpumi nav paralēli, tos "
        "nevar interpretēt kā nemainīgu grupu atšķirību.",
        "Эффекты группы относятся к опорным значениям ковариат; при непараллельных наклонах их "
        "нельзя толковать как постоянное различие групп."),
    "Common-slope ANCOVA was retained because the joint interaction check was not significant.": (
        "ANCOVA ar kopīgiem slīpumiem paturēta, jo mijiedarbības pārbaude nebija nozīmīga.",
        "ANCOVA с общими наклонами оставлена, потому что проверка взаимодействия не была "
        "значимой."),
    "This does not prove parallel slopes.": (
        "Tas nepierāda, ka slīpumi ir paralēli.", "Это не доказывает, что наклоны параллельны."),
    "{n:n} rows excluded listwise due to missing values.": (
        "Izslēgtas rindas ar trūkstošām vērtībām: {n}.", "Исключено строк с пропусками: {n}."),
    "Residual Shapiro–Wilk p < .05; inspect residual Q–Q plot.": (
        "Atlikumu Šapiro–Vilka p < .05; aplūkojiet atlikumu Q–Q grafiku.",
        "p Шапиро–Уилка для остатков < .05; посмотрите график Q–Q остатков."),
    "Median-centered Levene p < .05 suggests unequal residual spreads.": (
        "Levēna testa (ar mediānu) p < .05 norāda uz nevienādu atlikumu izkliedi grupās.",
        "p критерия Левена по медиане < .05 говорит о неодинаковом разбросе остатков в группах."),
    "{n:n} observations have Cook’s D > 4/N; review influence before reporting.": (
        "Novērojumi ar Kuka D > 4/N: {n}; pirms ziņošanas pārskatiet to ietekmi.",
        "Наблюдений с D Кука > 4/N: {n}; прежде чем сообщать результат, проверьте их влияние."),
    "Covariate {name} has no common observed range across groups.": (
        "Kovariātam {name} grupās nav kopīga novēroto vērtību diapazona.",
        "У ковариаты {name} нет общего для групп диапазона наблюдаемых значений."),
    "Adjusted comparisons can require EXTRAPOLATION.": (
        "Koriģētie salīdzinājumi var balstīties uz ekstrapolāciju.",
        "Скорректированные сравнения могут опираться на экстраполяцию."),
    "Reference for {name} lies outside the common group range.": (
        "Kovariāta {name} atsauces vērtība ir ārpus grupām kopīgā diapazona.",
        "Опорное значение ковариаты {name} лежит вне общего для групп диапазона."),
    "Adjusted means extrapolate for at least one group.": (
        "Vismaz vienai grupai koriģētais vidējais ir ekstrapolēts.",
        "Хотя бы для одной группы скорректированное среднее получено экстраполяцией."),
    "Modest sample size; inference and interaction tests may be fragile.": (
        "Izlase ir neliela; secinājumi un mijiedarbības testi var būt nedroši.",
        "Выборка невелика; выводы и проверки взаимодействия могут быть ненадёжны."),

    # -------------------------------------------- linear model with categories
    "Linear model with categorical covariates": (
        "Lineārais modelis ar kategoriāliem kovariātiem",
        "Линейная модель с категориальными ковариатами"),
    "Linear model: {outcome} ~ {terms:plus}": (
        "Lineārais modelis: {outcome} ~ {terms}", "Линейная модель: {outcome} ~ {terms}"),
    "Linear model: {outcome}": ("Lineārais modelis: {outcome}", "Линейная модель: {outcome}"),
    "Complete cases: N = {n:n}/{total:n} (listwise).": (
        "Pilnie gadījumi: N = {n}/{total}.", "Полные случаи: N = {n}/{total}."),
    "R² = {r:n}, adjusted R² = {a:n}; F({x:n}, {y:n}) = {f:n}, {p:p}.": (
        "R² = {r}, koriģētais R² = {a}; F({x}, {y}) = {f}, {p}.",
        "R² = {r}, скорректированный R² = {a}; F({x}, {y}) = {f}, {p}."),
    "Categorical covariates enter only as dummy codes (0/1 per category against the stated "
    "reference category); β is defined for quantitative predictors only.": (
        "Kategoriālie kovariāti modelī ir tikai kā fiktīvie mainīgie (0/1 katrai kategorijai pret "
        "norādīto atsauces kategoriju); β ir definēts tikai kvantitatīviem prediktoriem.",
        "Категориальные ковариаты входят только как фиктивные переменные (0/1 для каждой категории "
        "относительно указанной опорной); β определён только для количественных предикторов."),
    "Mean-centred before forming products: {means:terms}.": (
        "Pirms reizinājumu veidošanas centrēti ap vidējo: {means}.",
        "Центрированы по среднему до построения произведений: {means}."),
    "Blocks of terms (ΔR² when the block is removed)": (
        "Locekļu bloki (ΔR², ja bloku izņem)", "Блоки членов (ΔR² при исключении блока)"),
    "Dummy coding of categorical covariates": (
        "Kategoriālo kovariātu kodēšana (fiktīvie mainīgie)",
        "Кодирование категориальных ковариат (фиктивные переменные)"),
    "Residual diagnostics": ("Atlikumu diagnostika", "Диагностика остатков"),
    "Coefficients are conditional associations given the other terms, not causal effects.": (
        "Koeficienti ir saistības, ņemot vērā pārējos locekļus, nevis cēloniski efekti.",
        "Коэффициенты — связи с учётом остальных членов, а не причинные эффекты."),
    "{n:n} of {total:n} rows were left out because a model variable was missing (listwise "
    "deletion).": (
        "Izslēgtas rindas, kurās trūkst kāda modeļa mainīgā: {n} no {total}.",
        "Исключено строк, где пропущена переменная модели: {n} из {total}."),
    "{factor} is dummy-coded; reference category {category} (rule: {rule:reference}).": (
        "{factor} kodēts ar fiktīvajiem mainīgajiem; atsauces kategorija – {category} ({rule}).",
        "{factor} закодирован фиктивными переменными; опорная категория — {category} ({rule})."),
    "HC3 standard errors apply to the coefficients.": (
        "HC3 standartkļūdas attiecas uz koeficientiem.",
        "Стандартные ошибки HC3 относятся к коэффициентам."),
    "The model F and the block ΔR² F tests are classical OLS tests; the HC3 Wald F and p of each "
    "block are shown beside them in the blocks table (HC3 Wald F, HC3 p).": (
        "Modeļa F un bloku ΔR² F testi ir klasiskie OLS testi; katra bloka HC3 Valda F un p doti "
        "blakus bloku tabulā (HC3 Valda F, HC3 p).",
        "F модели и F-критерии ΔR² блоков — классические критерии OLS; F Вальда с HC3 и p каждого "
        "блока приведены рядом в таблице блоков (F Вальда HC3, HC3 p)."),
    "Breusch–Pagan p < .05 suggests non-constant residual variance; HC3 standard errors are an "
    "option.": (
        "Breuša–Pagana p < .05 norāda uz nevienādu atlikumu dispersiju; var izvēlēties HC3 "
        "standartkļūdas.",
        "p Бройша–Пагана < .05 говорит о непостоянной дисперсии остатков; можно выбрать "
        "стандартные ошибки HC3."),
    "{n:n} case(s) have Cook's distance above 4/N; review them, do not delete them "
    "automatically.": (
        "Gadījumi ar Kuka attālumu virs 4/N: {n}; pārskatiet tos, bet neizdzēsiet automātiski.",
        "Случаев с расстоянием Кука выше 4/N: {n}; проверьте их, но не удаляйте автоматически."),
    "VIF above 5: {terms:terms}.": ("VIF virs 5: {terms}.", "VIF выше 5: {terms}."),
    "Products of uncentred variables are collinear with their components by construction.": (
        "Necentrētu mainīgo reizinājumi jau pēc uzbūves ir kolineāri ar saviem komponentiem.",
        "Произведения нецентрированных переменных коллинеарны своим составляющим по построению."),
    "{factor}: categories with fewer than {n:n} cases: {categories}; their coefficients are "
    "imprecise.": (
        "{factor}: kategorijas ar mazāk nekā {n} gadījumiem: {categories}; to koeficienti ir "
        "neprecīzi.",
        "{factor}: категории, где меньше {n} случаев: {categories}; их коэффициенты неточны."),
    "The model is associated with {r:n} of the variation of {outcome} in this sample.": (
        "Modelis izskaidro {r} mainīgā {outcome} dispersijas šajā izlasē.",
        "Модель связана с {r} дисперсии переменной {outcome} в этой выборке."),
    "Each coefficient is the difference in {outcome} for one unit of its predictor (or for a "
    "category against its reference category) with the other terms held constant; it is an "
    "association, not a causal effect.": (
        "Katrs koeficients ir {outcome} atšķirība uz vienu prediktora vienību (vai kategorijai "
        "pret atsauces kategoriju), ja pārējie locekļi nemainās; tā ir saistība, nevis cēlonisks "
        "efekts.",
        "Каждый коэффициент — различие {outcome} на единицу предиктора (или для категории "
        "относительно опорной) при неизменных остальных членах; это связь, а не причинный эффект."),
    "Dummy coding: {factor}: reference {category}.": (
        "Fiktīvo mainīgo kodēšana: {factor}: atsauces kategorija {category}.",
        "Фиктивное кодирование: {factor}: опорная категория {category}."),

    # ------------------------------------ one variable with many, many outcomes
    "{method:coefficient}: {focal} with {n:n} variables": (
        "{method}: {focal} ar citiem mainīgajiem (skaits: {n})",
        "{method}: {focal} с другими переменными (число: {n})"),
    "Coefficient: {method:coefficient}; complete pairs per pair (N per row).": (
        "Koeficients: {method}; katram pārim izmantoti tā pilnie gadījumi (N katrā rindā).",
        "Коэффициент: {method}; для каждой пары взяты её полные случаи (N в каждой строке)."),
    "p-values: {method:t}.": ("p vērtības: {method}.", "p-значения: {method}."),
    "Intervals: {method:t}.": ("Intervāli: {method}.", "Интервалы: {method}."),
    "Intervals: {method:t}; individual, not adjusted for the number of tests.": (
        "Intervāli: {method}; individuāli, nav koriģēti pēc testu skaita.",
        "Интервалы: {method}; индивидуальные, без поправки на число проверок."),
    "Adjustment: {rule:adjustment}; {n:n} tests.": (
        "Korekcija: {rule}; testu skaits – {n}.", "Поправка: {rule}; проверок — {n}."),
    "Magnitude labels: Cohen (1988) benchmarks for r and ρ: |coefficient| < .10 negligible, "
    ".10–.29 small, .30–.49 moderate, ≥ .50 large; context-dependent conventions, not scientific "
    "thresholds.": (
        "Ciešuma apzīmējumi: Koena (1988) robežas r un ρ: |koeficients| < .10 niecīga, .10–.29 "
        "vāja, .30–.49 mērena, ≥ .50 cieša; tā ir no konteksta atkarīga vienošanās, nevis "
        "zinātniskas robežvērtības.",
        "Обозначения силы: границы Коэна (1988) для r и ρ: |коэффициент| < .10 пренебрежимо "
        "малая, .10–.29 слабая, .30–.49 умеренная, ≥ .50 сильная; это условные, зависящие от "
        "контекста границы, а не научные пороги."),
    "Each coefficient is the effect size for its pair; the family shares one multiple-comparison "
    "adjustment ({rule:adjustment}; {n:n} tests).": (
        "Katrs koeficients ir sava pāra efekta lielums; visai saimei ir viena korekcija vairākiem "
        "testiem ({rule}; testu skaits – {n}).",
        "Каждый коэффициент — размер эффекта своей пары; у всего семейства одна поправка на "
        "множественность ({rule}; проверок — {n})."),
    "Raw p-values are reported unchanged next to the adjusted ones.": (
        "Blakus koriģētajām bez izmaiņām dotas arī nekoriģētās p vērtības.",
        "Рядом со скорректированными без изменений приведены нескорректированные p-значения."),
    "Correlation does not establish causation.": (
        "Korelācija nepierāda cēloņsakarību.", "Корреляция не доказывает причинность."),
    "A p-value at or above α is not evidence that there is no association.": (
        "p vērtība, kas nav mazāka par α, nepierāda, ka saistības nav.",
        "p-значение не меньше α не доказывает, что связи нет."),
    "Pairs whose calculation failed are not part of the adjusted family.": (
        "Pāri, kurus neizdevās aprēķināt, koriģētajā saimē nav iekļauti.",
        "Пары, которые не удалось рассчитать, в скорректированное семейство не входят."),
    "{n:n} pair(s) ({names}) have p = .001, the smallest p a two-sided permutation estimate with "
    "1,999 resamples can give: the true p may be much smaller.": (
        "Pāri, kuriem p = .001: {n} ({names}). Tā ir mazākā p vērtība, kādu var dot divpusējs "
        "permutāciju tests ar 1,999 atkārtotām izlasēm: patiesā p var būt daudz mazāka.",
        "Пар с p = .001: {n} ({names}). Это наименьшее p, какое может дать двусторонний "
        "перестановочный критерий с 1,999 повторными выборками: истинное p может быть намного "
        "меньше."),
    "With {n:n} tests their adjusted p cannot fall below {p:n}.": (
        "Ja testu skaits ir {n}, to koriģētā p nevar būt mazāka par {p}.",
        "При числе проверок {n} их скорректированное p не может быть меньше {p}."),
    "The option “Spearman p-value: t approximation (as SPSS reports)” has no such floor.": (
        "Izvēlei “Spīrmena p vērtība: t aproksimācija (kā SPSS)” šādas robežas nav.",
        "У варианта «p-значение Спирмена: t-приближение (как в SPSS)» такой границы нет."),
    "No multiple-comparison adjustment: {n:n} tests were run, so the chance of at least one false "
    "positive is higher than α.": (
        "Korekcijas vairākiem testiem nav: testu skaits ir {n}, tāpēc iespēja iegūt vismaz vienu "
        "kļūdaini pozitīvu rezultātu ir lielāka par α.",
        "Поправки на множественность нет: проверок — {n}, поэтому вероятность хотя бы одного "
        "ложноположительного результата выше α."),
    "Report the p-values as unadjusted.": (
        "Norādiet, ka p vērtības nav koriģētas.", "Укажите, что p-значения не скорректированы."),
    "{n:n} record(s) without both values were left out of this pair.": (
        "Šajā pārī izlaisti ieraksti, kuros trūkst kādas no vērtībām: {n}.",
        "В этой паре пропущено записей без одного из значений: {n}."),
    "Small sample: the estimate and its interval are imprecise.": (
        "Maza izlase: novērtējums un tā intervāls ir neprecīzi.",
        "Малая выборка: оценка и её интервал неточны."),
    "At least {n:n} complete pairs are needed (found {found:n}).": (
        "Vajag vismaz {n} pilnus pārus (ir {found}).", "Нужно не менее {n} полных пар (есть {found})."),
    "At least five complete pairs are required for this prototype.": (
        "Vajag vismaz piecus pilnus pārus.", "Нужно не менее пяти полных пар."),
    "Both variables need variation in the complete pairs.": (
        "Pilnajos pāros abiem mainīgajiem vērtībām jāatšķiras.",
        "В полных парах значения обеих переменных должны различаться."),
    "Both variables must have variation.": (
        "Abiem mainīgajiem vērtībām jāatšķiras.", "Значения обеих переменных должны различаться."),
    "Could not calculate a finite correlation and p-value.": (
        "Korelāciju un p vērtību nevarēja aprēķināt.",
        "Корреляцию и p-значение рассчитать не удалось."),
    "Welch t: {n:n} outcomes by {group}": (
        "Velča t tests: grupas – {group}, rezultāta mainīgo skaits – {n}",
        "t-критерий Уэлча: группы — {group}, зависимых переменных — {n}"),
    "Mann–Whitney U: {n:n} outcomes by {group}": (
        "Manna–Vitnija U tests: grupas – {group}, rezultāta mainīgo skaits – {n}",
        "U-критерий Манна–Уитни: группы — {group}, зависимых переменных — {n}"),
    "Kruskal–Wallis: {n:n} outcomes by {group}": (
        "Kraskela–Volisa tests: grupas – {group}, rezultāta mainīgo skaits – {n}",
        "Критерий Краскела–Уоллиса: группы — {group}, зависимых переменных — {n}"),
    "Groups of {group}: n, median and mean rank": (
        "Grupas ({group}): n, mediāna un vidējais rangs",
        "Группы ({group}): n, медиана и средний ранг"),
    "Dunn's pairwise tests (outcomes with a significant Kruskal–Wallis test)": (
        "Danna testi grupu pāriem (rezultāta mainīgie, kuriem Kraskela–Volisa tests ir nozīmīgs)",
        "Критерии Данна для пар групп (зависимые переменные, где критерий Краскела–Уоллиса "
        "значим)"),
    "Test: {method:t}.": ("Tests: {method}.", "Критерий: {method}."),
    "Test: Kruskal–Wallis H, tie-corrected.": (
        "Tests: Kraskela–Volisa H ar vienādo rangu korekciju.",
        "Критерий: H Краскела–Уоллиса с поправкой на одинаковые ранги."),
    "Effect size: {effect:effect}.": ("Efekta lielums: {effect}.", "Размер эффекта: {effect}."),
    "Effect sizes: η²_H = (H − k + 1)/(N − k), truncated at 0; ε²_R = H/(N − 1).": (
        "Efekta lielumi: η²_H = (H − k + 1)/(N − k), ne mazāks par 0; ε²_R = H/(N − 1).",
        "Размеры эффекта: η²_H = (H − k + 1)/(N − k), не меньше 0; ε²_R = H/(N − 1)."),
    "Pairwise: Dunn z tests with Holm adjustment within each outcome, shown for the outcomes whose "
    "Kruskal–Wallis test is significant after the adjustment across outcomes.": (
        "Grupu pāri: Danna z testi ar Holma korekciju katram rezultāta mainīgajam; doti tiem "
        "mainīgajiem, kuriem Kraskela–Volisa tests pēc korekcijas ir nozīmīgs.",
        "Пары групп: z-критерии Данна с поправкой Холма внутри каждой зависимой переменной; "
        "показаны для тех, где критерий Краскела–Уоллиса после поправки значим."),
    "Adjustment across outcomes: {rule:adjustment}; {n:n} tests.": (
        "Korekcija visiem rezultāta mainīgajiem: {rule}; testu skaits – {n}.",
        "Поправка по всем зависимым переменным: {rule}; проверок — {n}."),
    "asymptotic χ² p (df = {df:n}), tie-corrected H; permutation p = {p:v}": (
        "asimptotiska χ² p (df = {df}), H ar vienādo rangu korekciju; permutāciju p = {p}",
        "асимптотическое p по χ² (df = {df}), H с поправкой на одинаковые ранги; перестановочное "
        "p = {p}"),
    "Monte Carlo permutation p ({n:n} permutations, seed {seed:n}); asymptotic χ² p = {p:v} is "
    "unreliable with groups of {groups}": (
        "Monte Karlo permutāciju p ({n} permutācijas, sākumvērtība {seed}); asimptotiskā χ² p = "
        "{p} nav uzticama, jo ir mazas grupas: {groups}",
        "перестановочное p Монте-Карло ({n} перестановок, зерно {seed}); асимптотическое p по χ² "
        "= {p} ненадёжно из-за малых групп: {groups}"),
    "Groups with fewer than {n:n} values: {groups}.": (
        "Grupas, kurās ir mazāk par {n} vērtībām: {groups}.",
        "Группы, где меньше {n} значений: {groups}."),
    "The χ² approximation of H is unreliable; the permutation p is used.": (
        "H testa χ² aproksimācija nav uzticama; lietota permutāciju p vērtība.",
        "Приближение H через χ² ненадёжно; взято перестановочное p."),
    "Very unequal group sizes: the test is dominated by the largest group.": (
        "Grupu lielumi ļoti atšķiras: rezultātu galvenokārt nosaka lielākā grupa.",
        "Размеры групп сильно различаются: результат в основном определяет самая большая группа."),
    "Kruskal–Wallis compares rank distributions; reading it as a comparison of medians needs "
    "similarly shaped distributions.": (
        "Kraskela–Volisa tests salīdzina rangu sadalījumus; par mediānu salīdzinājumu to var "
        "uzskatīt tikai tad, ja sadalījumu forma ir līdzīga.",
        "Критерий Краскела–Уоллиса сравнивает распределения рангов; сравнением медиан его можно "
        "считать, только если формы распределений сходны."),
    "The outcomes form one family ({rule:adjustment}; {n:n} tests); raw p-values are kept.": (
        "Rezultāta mainīgie veido vienu saimi ({rule}; testu skaits – {n}); nekoriģētās p vērtības "
        "ir saglabātas.",
        "Зависимые переменные образуют одно семейство ({rule}; проверок — {n}); "
        "нескорректированные p-значения сохранены."),
    "Group differences do not establish causation; a non-significant result does not show that the "
    "groups are equal.": (
        "Grupu atšķirības nepierāda cēloņsakarību; nenozīmīgs rezultāts nepierāda, ka grupas ir "
        "vienādas.",
        "Различия групп не доказывают причинность; незначимый результат не доказывает, что группы "
        "одинаковы."),
    "Small groups: the permutation p-value is primary and pairwise results involving them are "
    "exploratory.": (
        "Mazas grupas: galvenā ir permutāciju p vērtība, un salīdzinājumi ar šīm grupām ir tikai "
        "izpētei.",
        "Малые группы: основное — перестановочное p-значение, а сравнения с этими группами только "
        "поисковые."),
    "{n:n} record(s) without a group or value were left out.": (
        "Izlaisti ieraksti, kuros trūkst grupas vai vērtības: {n}.",
        "Пропущено записей без группы или значения: {n}."),
    "{n:n} groups with values; Kruskal–Wallis here compares 3–8.": (
        "grupas ar vērtībām: {n}; Kraskela–Volisa tests šeit salīdzina 3–8 grupas.",
        "групп со значениями: {n}; критерий Краскела–Уоллиса здесь сравнивает 3–8."),
    "Every group needs at least two values.": (
        "Katrā grupā jābūt vismaz divām vērtībām.", "В каждой группе нужно не менее двух значений."),
    "The outcome has no variation.": (
        "Rezultāta mainīgā vērtības neatšķiras.", "Значения зависимой переменной не различаются."),
    "Exactly two non-empty groups with complete outcome data are required.": (
        "Vajag tieši divas grupas ar rezultāta mainīgā vērtībām.",
        "Нужны ровно две непустые группы со значениями зависимой переменной."),
    "At least three observations per group are required.": (
        "Katrā grupā vajag vismaz trīs novērojumus.", "В каждой группе нужно не менее трёх наблюдений."),
    "The test could not produce finite estimates; check whether both groups have enough "
    "variation.": (
        "Testu nevarēja aprēķināt; pārbaudiet, vai abās grupās vērtības pietiekami atšķiras.",
        "Критерий рассчитать не удалось; проверьте, достаточно ли различаются значения в обеих "
        "группах."),

    # -------------------------------------------------------------- table heads
    "Component": ("Komponente", "Компонента"),
    "Eigenvalue": ("Īpašvērtība", "Собственное значение"),
    "Simulated 95th percentile": ("Simulētā 95. procentile", "Симулированный 95-й процентиль"),
    "Variable": ("Mainīgais", "Переменная"),
    "Variable 1": ("1. mainīgais", "Переменная 1"),
    "Variable 2": ("2. mainīgais", "Переменная 2"),
    "Item": ("Apgalvojums", "Пункт"),
    "Item diagnostics": ("Apgalvojumu diagnostika", "Диагностика пунктов"),
    "Missing": ("Trūkst", "Пропущено"),
    "Missing (all rows)": ("Trūkst (visās rindās)", "Пропущено (во всех строках)"),
    "Unique": ("Dažādas atbildes", "Разных ответов"),
    "Corrected item-rest r": ("Korelācija ar pārējo summu, r", "Корреляция с суммой остальных, r"),
    "Spearman item-rest ρ": (
        "Korelācija ar pārējo summu, Spīrmena ρ", "Корреляция с суммой остальных, ρ Спирмена"),
    "Rest Pearson r": ("Korelācija ar pārējo summu, r", "Корреляция с суммой остальных, r"),
    "Rest Spearman ρ": (
        "Korelācija ar pārējo summu, Spīrmena ρ", "Корреляция с суммой остальных, ρ Спирмена"),
    "Standardized loading": ("Standartizētā slodze", "Стандартизованная нагрузка"),
    "Loading": ("Slodze", "Нагрузка"),
    "Uniqueness": ("Unikalitāte", "Уникальность"),
    "r (item–total, corrected)": ("Koriģētā korelācija ar kopsummu, r", "Скорр. корреляция с суммой, r"),
    "α if deleted": ("α bez apgalvojuma", "α без пункта"),
    "ω if deleted": ("ω bez apgalvojuma", "ω без пункта"),
    "Skewness": ("Asimetrija", "Асимметрия"),
    "Kurtosis": ("Ekscess", "Эксцесс"),
    "Floor %": ("Grīda, %", "Пол, %"),
    "Ceiling %": ("Griesti, %", "Потолок, %"),
    "Codes used": ("Izmantotie kodi", "Коды в ответах"),
    "Flags": ("Atzīmes", "Отметки"),
    "Factor": ("Faktors", "Фактор"),
    "Factor {i:n}": ("{i}. faktors", "Фактор {i}"),
    "MSA (item KMO)": ("MSA (apgalvojuma KMO)", "MSA (KMO пункта)"),
    "Item KMO": ("Apgalvojuma KMO", "KMO пункта"),
    "Component / factor loading matrix": (
        "Komponentu / faktoru slodžu matrica", "Матрица нагрузок компонент / факторов"),
    "Answer": ("Atbilde", "Ответ"),
    "% of responses": ("% no atbildēm", "% от ответов"),
    "% of respondents": ("% no respondentiem", "% от респондентов"),
    "Respondents": ("Respondenti", "Респонденты"),
    "Min": ("Min.", "Мин."),
    "Max": ("Maks.", "Макс."),
    "Coefficient": ("Koeficients", "Коэффициент"),
    "95% CI": ("95% TI", "95% ДИ"),
    "p (adjusted)": ("p (koriģētā)", "p (скорр.)"),
    "p (raw)": ("p (bez korekcijas)", "p (без поправки)"),
    "p (unadjusted)": ("p (bez korekcijas)", "p (без поправки)"),
    "p (Holm)": ("p (Holma korekcija)", "p (поправка Холма)"),
    "p (BH)": (
        "p (Benjamini–Hohberga korekcija)", "p (поправка Бенджамини–Хохберга)"),
    "p (Bonferroni)": ("p (Bonferroni korekcija)", "p (поправка Бонферрони)"),
    "p (Holm, within the outcome)": (
        "p (Holma korekcija mainīgā ietvaros)", "p (поправка Холма внутри переменной)"),
    "Magnitude": ("Ciešums", "Сила"),
    "Groups": ("Grupas", "Группы"),
    "Group": ("Grupa", "Группа"),
    "Pair": ("Pāris", "Пара"),
    "Mean difference (first − second)": (
        "Vidējo starpība (pirmā − otrā)", "Разность средних (первая − вторая)"),
    "Mean-rank difference (first − second)": (
        "Vidējo rangu starpība (pirmā − otrā)", "Разность средних рангов (первая − вторая)"),
    "Mean-rank difference": ("Vidējo rangu starpība", "Разность средних рангов"),
    "95% simultaneous CI": ("Vienlaicīgais 95% TI", "Совместный 95% ДИ"),
    "Adjusted p": ("Koriģētā p", "Скорректированное p"),
    "Unadjusted p": ("Nekoriģētā p", "Нескорректированное p"),
    "Raw p": ("Nekoriģētā p", "Нескорректированное p"),
    "Holm-adjusted p": ("p ar Holma korekciju", "p с поправкой Холма"),
    "Holm p": ("p (Holma korekcija)", "p (поправка Холма)"),
    "p adj.": ("Koriģētā p", "Скорр. p"),
    "Sig.": ("Nozīmīgs", "Значимо"),
    "Mean diff.": ("Vidējo starpība", "Разность средних"),
    "Rank diff.": ("Rangu starpība", "Разность рангов"),
    "Change": ("Izmaiņa", "Изменение"),
    "Statistic": ("Statistika", "Статистика"),
    "Median paired change": ("Pāru izmaiņu mediāna", "Медиана парных изменений"),
    "Mean paired change": ("Pāru vidējā izmaiņa", "Среднее парное изменение"),
    "OR 95% CI": ("OR 95% TI", "95% ДИ для OR"),
    "Raw mean": ("Nekoriģētais vidējais", "Исходное среднее"),
    "Adjusted mean": ("Koriģētais vidējais", "Скорректированное среднее"),
    "Individual 95% CI": ("Individuālais 95% TI", "Индивидуальный 95% ДИ"),
    "Difference": ("Starpība", "Разность"),
    "Adjusted diff.": ("Koriģētā starpība", "Скорректированная разность"),
    "Unadjusted 95% CI": ("Nekoriģētais 95% TI", "Нескорректированный 95% ДИ"),
    "Outcome": ("Rezultāta mainīgais", "Зависимая переменная"),
    "n per group": ("n grupās", "n в группах"),
    "Effect": ("Efekts", "Эффект"),
    "Size": ("Lielums", "Величина"),
    "Median": ("Mediāna", "Медиана"),
    "Mean rank": ("Vidējais rangs", "Средний ранг"),
    "Note": ("Piezīme", "Примечание"),
    "Block": ("Bloks", "Блок"),
    "Kind": ("Veids", "Вид"),
    "Columns": ("Kolonnas", "Столбцы"),
    "Reference category": ("Atsauces kategorija", "Опорная категория"),
    "Categories (n)": ("Kategorijas (n)", "Категории (n)"),
    "Adjusted R²": ("Koriģētais R²", "Скорр. R²"),

    # ----------------------------------------------- names of verified estimates
    "Mean": ("Vidējais", "Среднее"),
    "SE of the mean": ("Vidējā standartkļūda", "Стандартная ошибка среднего"),
    "Q1 (25th percentile)": ("Q1 (25. procentile)", "Q1 (25-й процентиль)"),
    "Q3 (75th percentile)": ("Q3 (75. procentile)", "Q3 (75-й процентиль)"),
    "{i:n}th percentile": ("{i}. procentile", "{i}-й процентиль"),
    "Minimum": ("Mazākā vērtība", "Наименьшее значение"),
    "Maximum": ("Lielākā vērtība", "Наибольшее значение"),
    "Skewness (G1)": ("Asimetrija (G1)", "Асимметрия (G1)"),
    "Excess kurtosis (G2)": ("Ekscess (G2)", "Эксцесс (G2)"),
    "Categories": ("Kategorijas", "Категории"),
    "Most frequent: {category}": ("Biežākā: {category}", "Самая частая: {category}"),
    "Complete observations (N)": ("Pilnie novērojumi (N)", "Полные наблюдения (N)"),
    "Original records": ("Visi ieraksti", "Все записи"),
    "Levene W": ("Levēna W", "W Левена"),
    "Shapiro–Wilk W": ("Šapiro–Vilka W", "W Шапиро–Уилка"),
    "Cronbach’s α": ("Kronbaha α", "α Кронбаха"),
    "McDonald’s ω": ("Makdonalda ω", "ω Макдональда"),
    "McDonald’s ω total (one factor)": (
        "Makdonalda kopējā ω (viens faktors)", "Общая ω Макдональда (один фактор)"),
    "{name}: Mean": ("{name}: vidējais", "{name}: среднее"),
    "{name}: Missing": ("{name}: trūkst", "{name}: пропущено"),
    "{name}: SE of the mean": (
        "{name}: vidējā standartkļūda", "{name}: стандартная ошибка среднего"),
    "{name}: Median": ("{name}: mediāna", "{name}: медиана"),
    "{name}: Q1 (25th percentile)": ("{name}: Q1 (25. procentile)", "{name}: Q1 (25-й процентиль)"),
    "{name}: Q3 (75th percentile)": ("{name}: Q3 (75. procentile)", "{name}: Q3 (75-й процентиль)"),
    "{name}: Minimum": ("{name}: mazākā vērtība", "{name}: наименьшее значение"),
    "{name}: Maximum": ("{name}: lielākā vērtība", "{name}: наибольшее значение"),
    "Mean: {name}": ("Vidējais: {name}", "Среднее: {name}"),
    "Missing: {name}": ("Trūkst: {name}", "Пропущено: {name}"),
    "Corrected item–total r: {name}": (
        "Koriģētā korelācija ar kopsummu, r: {name}", "Скорректированная корреляция с суммой, r: {name}"),
    "α if deleted: {name}": ("α bez apgalvojuma: {name}", "α без пункта: {name}"),
    "Δα if deleted: {name}": ("Δα bez apgalvojuma: {name}", "Δα без пункта: {name}"),
    "ω if deleted: {name}": ("ω bez apgalvojuma: {name}", "ω без пункта: {name}"),
    "Δω if deleted: {name}": ("Δω bez apgalvojuma: {name}", "Δω без пункта: {name}"),
    "Loading: {name}": ("Slodze: {name}", "Нагрузка: {name}"),
    "Floor %: {name}": ("Grīda, %: {name}", "Пол, %: {name}"),
    "Ceiling %: {name}": ("Griesti, %: {name}", "Потолок, %: {name}"),
    "Codes used: {name}": ("Izmantotie kodi: {name}", "Использованные коды: {name}"),
    "Skewness (G1): {name}": ("Asimetrija (G1): {name}", "Асимметрия (G1): {name}"),
    "Excess kurtosis (G2): {name}": ("Ekscess (G2): {name}", "Эксцесс (G2): {name}"),
    "Largest residual correlation": (
        "Lielākā atlikumu korelācija", "Наибольшая остаточная корреляция"),
    "First eigenvalue of the item correlations": (
        "Apgalvojumu korelāciju pirmā īpašvērtība", "Первое собственное значение корреляций пунктов"),
    "Second eigenvalue of the item correlations": (
        "Apgalvojumu korelāciju otrā īpašvērtība", "Второе собственное значение корреляций пунктов"),
    "Overall KMO": ("Kopējais KMO", "Общий KMO"),
    "Bartlett χ²": ("Bartlett χ²", "χ² Бартлетта"),
    "Extracted factors/components": (
        "Iegūtie faktori vai komponentes", "Извлечённые факторы или компоненты"),
    "Pearson r": ("Pīrsona r", "r Пирсона"),
    "Spearman ρ": ("Spīrmena ρ", "ρ Спирмена"),
    "Kendall τ-b": ("Kendala τ-b", "τ-b Кендалла"),
    "Structured numeric results": ("Skaitliskie rezultāti", "Числовые результаты"),
    "Cramér’s V": ("Kramēra V", "V Крамера"),
    "Test statistic": ("Testa statistika", "Статистика критерия"),
    "Effect size": ("Efekta lielums", "Размер эффекта"),
    "Hedges’ g (pooled-SD)": ("Hedžesa g (apvienotā SD)", "g Хеджеса (объединённое SD)"),
    "Rank-biserial r": ("Rangu biseriālais r", "Рангово-бисериальный r"),
    "Matched-pairs rank-biserial r": (
        "Pāru rangu biseriālais r", "Рангово-бисериальный r для пар"),
    "Mean difference": ("Vidējo starpība", "Разность средних"),
    "Mean change": ("Vidējā izmaiņa", "Среднее изменение"),
    "Overall statistic": ("Kopējā testa statistika", "Статистика общего критерия"),
    "Descriptive η²": ("Aprakstošais η²", "Описательная η²"),
    "Rank ε² (truncated at 0)": ("Rangu ε² (ne mazāks par 0)", "Ранговый ε² (не меньше 0)"),
    "Cohen’s dz": ("Koena dz", "dz Коэна"),
    "Kendall’s W": ("Kendala W", "W Кендалла"),
    "Partial η²": ("Daļējais η²", "Частичная η²"),
    "Model R²": ("Modeļa R²", "R² модели"),
    "Model F": ("Modeļa F", "F модели"),
    "B: {name:terms}": ("B: {name}", "B: {name}"),
    "OR: {name:terms}": ("OR: {name}", "OR: {name}"),
    "McFadden R²": ("McFadden R²", "R² Макфаддена"),
    "In-sample ROC AUC": ("ROC AUC modeļa datos", "ROC AUC на данных модели"),
    "Likelihood-ratio χ²": ("Ticamības attiecības χ²", "χ² отношения правдоподобия"),
    "Adjusted group F": ("Grupas F (koriģēts)", "F группы (скорректированный)"),
    "Adjusted mean: {name}": ("Koriģētais vidējais: {name}", "Скорректированное среднее: {name}"),
    "{method:coefficient}: {x} – {y}": ("{method}: {x} – {y}", "{method}: {x} – {y}"),
    "Kruskal–Wallis H: {outcome} by {group}": (
        "Kraskela–Volisa H: {outcome} grupās {group}", "H Краскела–Уоллиса: {outcome} по {group}"),
    "{effect:effect}: {outcome} by {group}": (
        "{effect}: {outcome} grupās {group}", "{effect}: {outcome} по {group}"),
    "{term:terms} (b)": ("{term} (b)", "{term} (b)"),
    "ΔR² of {block:terms}": ("ΔR²: {block}", "ΔR²: {block}"),
    "HC3 Wald F of {block:terms}": ("HC3 Valda F: {block}", "F Вальда HC3: {block}"),
    "a path: X → {m} (a1)": ("a ceļš: X → {m} (a1)", "Путь a: X → {m} (a1)"),
    "b path: {m} → Y (b1)": ("b ceļš: {m} → Y (b1)", "Путь b: {m} → Y (b1)"),
    "R² of the {outcome} equation (total effect)": (
        "{outcome} vienādojuma R² (kopējais efekts)", "R² уравнения {outcome} (общий эффект)"),
    "No confidence interval is available in this analysis summary.": (
        "Šīs analīzes kopsavilkumā ticamības intervāla nav.",
        "В сводке этого анализа доверительного интервала нет."),
    "Do not infer one from the point estimate.": (
        "Neizseciniet to no punkta novērtējuma.", "Не выводите его из точечной оценки."),
    "A separate effect-size estimate is not available in the structured summary; consult the "
    "calculation output.": (
        "Atsevišķa efekta lieluma kopsavilkumā nav; skatiet aprēķina tekstu.",
        "Отдельной оценки размера эффекта в сводке нет; смотрите текст расчёта."),
    "{name:k}: {note:t}": ("{name}: {note}", "{name}: {note}"),
    "{name:k}: {n:n} value(s) are text, not numbers.": (
        "{name}: vērtības, kas ir teksts, nevis skaitļi: {n}.",
        "{name}: значений, которые являются текстом, а не числами: {n}."),
    "Its correlations are not calculated until the data are corrected.": (
        "Šī mainīgā korelācijas nav aprēķinātas, kamēr dati nav izlaboti.",
        "Корреляции этой переменной не рассчитаны, пока данные не исправлены."),
    "{n:n} non-numeric value(s) were left out.": (
        "Izlaistas vērtības, kas nav skaitļi: {n}.", "Пропущено нечисловых значений: {n}."),
    "Very few values: percentiles and shape statistics are unstable.": (
        "Vērtību ir ļoti maz: procentiles, asimetrija un ekscess ir nestabili.",
        "Значений очень мало: процентили, асимметрия и эксцесс неустойчивы."),

    # ------------------------------------------------------ words in the figures
    "Frequency": ("Biežums", "Частота"),
    "Observed frequency": ("Novērotais biežums", "Наблюдаемая частота"),
    "Distribution of {name}": ("Sadalījums: {name}", "Распределение: {name}"),
    "Frequencies of {name}": ("Biežumi: {name}", "Частоты: {name}"),
    "Top 15 categories of {name}": (
        "15 biežākās kategorijas: {name}", "15 самых частых категорий: {name}"),
    "All observations": ("Visi novērojumi", "Все наблюдения"),
    "Oblique factor correlations (Phi)": (
        "Korelācijas starp faktoriem (Phi)", "Корреляции между факторами (Phi)"),
    "Boxplot and individual observations": (
        "Kastes diagramma un atsevišķi novērojumi", "Ящичковая диаграмма и отдельные наблюдения"),
    "Normal Q–Q plot": ("Normālais Q–Q grafiks", "Нормальный график Q–Q"),
    "Observed values / residuals": (
        "Novērotās vērtības / atlikumi", "Наблюдаемые значения / остатки"),
    "Theoretical quantiles": ("Teorētiskās kvantiles", "Теоретические квантили"),
    "Theoretical normal quantiles": (
        "Teorētiskās normālās kvantiles", "Теоретические квантили"),
    "Ordered Values": ("Sakārtotās vērtības", "Упорядоченные значения"),
    "Full scale (95% CI)": ("Visa skala (95% TI)", "Вся шкала (95% ДИ)"),
    "Without {name}": ("Bez {name}", "Без {name}"),
    "Corrected item–rest Pearson r": (
        "Korelācija ar pārējo summu, r", "Корреляция с суммой остальных, r"),
    "One-factor standardized loading": (
        "Standartizētā slodze (viens faktors)", "Стандартизованная нагрузка (один фактор)"),
    "Corrected item–total correlation": (
        "Koriģētā korelācija ar kopsummu", "Скорректированная корреляция с суммой"),
    "Corrected item–total correlation (item vs. sum of the other items)": (
        "Koriģētā korelācija ar kopsummu (apgalvojums un pārējo summa)",
        "Скорректированная корреляция с суммой (пункт и сумма остальных)"),
    "(item vs. sum of the other items)": (
        "(apgalvojums un pārējo summa)", "(пункт и сумма остальных)"),
    "negative: possibly reverse-keyed, not recoded": (
        "negatīva: iespējams, apgriezts, nav pārkodēts",
        "отрицательная: возможно, обратный пункт"),
    "{name} (check key)": ("{name} (pārbaudiet atslēgu)", "{name} (проверьте ключ)"),
    "α if the item were deleted (nothing is deleted)": (
        "α bez apgalvojuma (nekas nav izņemts)", "α без пункта (ничего не убрано)"),
    "α if the item were deleted": ("α bez apgalvojuma", "α без пункта"),
    "(nothing is deleted)": ("(nekas nav izņemts)", "(ничего не убрано)"),
    "α would rise": ("α pieaugtu", "α выросла бы"),
    "α would fall or stay": ("α nepieaugtu", "α не выросла бы"),
    "α, all items = {value:n}": ("α kopā = {value}", "α всех = {value}"),
    "Observed PCA eigenvalues": ("Novērotās PCA īpašvērtības", "Наблюдаемые собственные значения PCA"),
    "Simulated null 95th percentile": (
        "Simulētā 95. procentile (nejauši dati)", "Смоделированный 95-й процентиль (случайные данные)"),
    "Correlation scree and PCA parallel analysis": (
        "Īpašvērtības un PCA paralēlā analīze", "Собственные значения и параллельный анализ PCA"),
    "Component number": ("Komponentes numurs", "Номер компоненты"),
    "Correlation eigenvalue": ("Korelāciju īpašvērtība", "Собственное значение корреляций"),
    "PCA loadings": ("PCA slodzes", "Нагрузки PCA"),
    "Principal-axis EFA loadings ({rotation:rotation})": (
        "EFA slodzes, galveno asu metode ({rotation})", "Нагрузки EFA, метод главных осей ({rotation})"),
    "Linear trend (descriptive)": ("Lineārā tendence (aprakstoši)", "Линейный тренд (описательно)"),
    "Correlation coefficient": ("Korelācijas koeficients", "Коэффициент корреляции"),
    "Pearson’s r": ("Pīrsona r", "r Пирсона"),
    "Spearman’s ρ": ("Spīrmena ρ", "ρ Спирмена"),
    "Kendall’s τ-b": ("Kendala τ-b", "τ-b Кендалла"),
    "{symbol:symbol} with {level:n} interval": (
        "{symbol} ar {level} intervālu", "{symbol} с {level} интервалом"),
    "Before": ("Pirms", "До"),
    "After": ("Pēc", "После"),
    "Score": ("Vērtība", "Значение"),
    "Individual lines omitted for readability (N > {n:n})": (
        "Atsevišķās līnijas izlaistas pārskatāmībai (N > {n})",
        "Отдельные линии опущены для наглядности (N > {n})"),
    "Individual lines omitted above N = {n:n}": (
        "Atsevišķās līnijas izlaistas, ja N > {n}", "Отдельные линии опущены при N > {n}"),
    "Measurement occasion": ("Mērījumu reize", "Момент измерения"),
    "Items included": ("Iekļautie apgalvojumi", "Включённые пункты"),
    "Occasion mean": ("Mērījumu reizes vidējais", "Среднее момента измерения"),
    "Observed score": ("Novērotā vērtība", "Наблюдаемое значение"),
    "Individual trajectories and occasion means": (
        "Atsevišķu cilvēku līnijas un mērījumu reižu vidējie",
        "Линии отдельных людей и средние моментов измерения"),
    "Last − first occasion score": (
        "Pēdējā un pirmā mērījuma starpība", "Разность последнего и первого измерения"),
    "Number of participants": ("Dalībnieku skaits", "Число участников"),
    "Descriptive first–last changes": (
        "Izmaiņas no pirmā līdz pēdējam mērījumam", "Изменения от первого к последнему измерению"),
    "Fitted outcome": ("Prognozētā vērtība", "Предсказанное значение"),
    "Observed outcome": ("Novērotā vērtība", "Наблюдаемое значение"),
    "Observed vs fitted": ("Novērotās un prognozētās vērtības", "Наблюдаемые и предсказанные значения"),
    "Residual": ("Atlikums", "Остаток"),
    "Residuals vs fitted": ("Atlikumi un prognozētās vērtības", "Остатки и предсказанные значения"),
    "Residual normal Q–Q": ("Atlikumu normālais Q–Q grafiks", "Нормальный график Q–Q остатков"),
    "Fitted": ("Prognozētā vērtība", "Предсказанное значение"),
    "Observed": ("Novērotā vērtība", "Наблюдаемое значение"),
    "False-positive rate": ("Kļūdaini pozitīvo daļa", "Доля ложноположительных"),
    "True-positive rate": ("Patiesi pozitīvo daļa", "Доля истинно положительных"),
    "Training-data ROC | AUC = {auc:n}": ("ROC modeļa datos, AUC = {auc}", "ROC на данных модели, AUC = {auc}"),
    "Outcome 0": ("Iznākums 0", "Исход 0"),
    "Outcome 1": ("Iznākums 1", "Исход 1"),
    "Fitted event probability": ("Prognozētā notikuma varbūtība", "Предсказанная вероятность события"),
    "Observations": ("Novērojumi", "Наблюдения"),
    "In-sample predicted probabilities": (
        "Prognozētās varbūtības šajā izlasē", "Предсказанные вероятности в этой выборке"),
    "Mean predicted probability": ("Vidējā prognozētā varbūtība", "Средняя предсказанная вероятность"),
    "Observed event rate": ("Novērotā notikumu daļa", "Наблюдаемая доля событий"),
    "Descriptive training-data calibration": (
        "Kalibrācija modeļa datos (aprakstoši)", "Калибровка на данных модели (описательно)"),
    "Fitted group lines (common slopes)": (
        "Grupu taisnes (kopīgi slīpumi)", "Прямые групп (общие наклоны)"),
    "Fitted group lines (interactions)": (
        "Grupu taisnes (ar mijiedarbību)", "Прямые групп (с взаимодействием)"),
    "Other covariates held at complete-case means": (
        "Pārējie kovariāti – pie pilno gadījumu vidējiem",
        "Остальные ковариаты — на средних полных случаев"),
    "Adjusted mean ± 95% CI": ("Koriģētais vidējais ± 95% TI", "Скорректированное среднее ± 95% ДИ"),
    "Adjusted and unadjusted group means": (
        "Koriģētie un nekoriģētie grupu vidējie", "Скорректированные и исходные средние групп"),
    # path models
    "Residual normal Q–Q: {outcome}": (
        "Atlikumu normālais Q–Q grafiks: {outcome}", "Нормальный график Q–Q остатков: {outcome}"),
    "Leverage": ("Svira", "Рычаг"),
    "Residuals vs leverage (size: Cook’s D)": (
        "Atlikumi un svira (lielums: Kuka D)", "Остатки и рычаг (размер: D Кука)"),
    "W = {w:n} ({where:t})": ("W = {w} ({where})", "W = {w} ({where})"),
    "Predicted {outcome}": ("Prognozētais {outcome}", "Предсказанное {outcome}"),
    "Index via {m}": ("Indekss caur {m}", "Индекс через {m}"),
    "{m} at W = {w:n} ({where:t})": ("{m} pie W = {w} ({where})", "{m} при W = {w} ({where})"),
    "Indirect via {m}": ("Netiešais caur {m}", "Косвенный через {m}"),
    "Estimate with 95% percentile bootstrap interval": (
        "Novērtējums ar 95% butstrapa procentiļu intervālu",
        "Оценка с 95% процентильным бутстреп-интервалом"),
    "Model {model:n} (structure of PROCESS)": (
        "{model}. modelis (PROCESS struktūra)", "Модель {model} (структура PROCESS)"),
    "Simple slopes of X at W = mean ± 1 SD": (
        "X vienkāršie slīpumi pie W = vidējais ± 1 SD", "Простые наклоны X при W = среднее ± 1 SD"),
    "Johnson–Neyman W = {w:n}": ("Džonsona–Neimana W = {w}", "W Джонсона–Неймана = {w}"),
    "Conditional effect of {x}": ("Nosacītais efekts: {x}", "Условный эффект: {x}"),
    "Conditional effect of X across W (Johnson–Neyman)": (
        "X nosacītais efekts atkarībā no W (Džonsona–Neimana)",
        "Условный эффект X в зависимости от W (Джонсон–Нейман)"),
    "Indirect effects (percentile bootstrap)": (
        "Netiešie efekti (procentiļu butstraps)", "Косвенные эффекты (процентильный бутстреп)"),
    "Simple slopes of X → {m} (a path) at W": (
        "Vienkāršie slīpumi X → {m} (a ceļš) pie W", "Простые наклоны X → {m} (путь a) при W"),
    "Simple slopes of {m} → Y (b path) at W": (
        "Vienkāršie slīpumi {m} → Y (b ceļš) pie W", "Простые наклоны {m} → Y (путь b) при W"),
    "Index and conditional indirect effects": (
        "Indekss un nosacītie netiešie efekti", "Индекс и условные косвенные эффекты"),

    # -------------------------------- charts made in Chart Studio: title and note
    "Distribution of {name} by {group}": (
        "Sadalījums: {name}, grupas – {group}", "Распределение: {name}, группы — {group}"),
    "Distributions of {n:n} Variables": (
        "Sadalījumi, mainīgo skaits: {n}", "Распределения, число переменных: {n}"),
    "Distributions of {n:n} Variables by {group}": (
        "Sadalījumi, mainīgo skaits: {n}, grupas – {group}",
        "Распределения, число переменных: {n}, группы — {group}"),
    "Frequency Polygon of {name}": ("Biežumu poligons: {name}", "Полигон частот: {name}"),
    "Frequency Polygons of {n:n} Variables": (
        "Biežumu poligoni, mainīgo skaits: {n}", "Полигоны частот, число переменных: {n}"),
    "Frequency Polygons of {name} by {group}": (
        "Biežumu poligoni: {name}, grupas – {group}", "Полигоны частот: {name}, группы — {group}"),
    "Boxplot of {name}": ("Kastes diagramma: {name}", "Ящичковая диаграмма: {name}"),
    "Boxplots of {n:n} Variables": (
        "Kastes diagrammas, mainīgo skaits: {n}", "Ящичковые диаграммы, число переменных: {n}"),
    "Boxplots of {name} by {group}": (
        "Kastes diagrammas: {name}, grupas – {group}", "Ящичковые диаграммы: {name}, группы — {group}"),
    "Boxplots of {n:n} Variables by {group}": (
        "Kastes diagrammas, mainīgo skaits: {n}, grupas – {group}",
        "Ящичковые диаграммы, число переменных: {n}, группы — {group}"),
    "Boxplots of {n:n} Variables, One Figure Each": (
        "Kastes diagrammas, mainīgo skaits: {n}, katram savs attēls",
        "Ящичковые диаграммы, число переменных: {n}, у каждой свой рисунок"),
    "Boxplots of {n:n} Variables by {group}, One Figure Each": (
        "Kastes diagrammas, mainīgo skaits: {n}, grupas – {group}, katram savs attēls",
        "Ящичковые диаграммы, число переменных: {n}, группы — {group}, у каждой свой рисунок"),
    "Boxplot of {name} ({i:n} of {n:n})": (
        "Kastes diagramma: {name} ({i} no {n})", "Ящичковая диаграмма: {name} ({i} из {n})"),
    "Boxplot of {name} by {group} ({i:n} of {n:n})": (
        "Kastes diagramma: {name}, grupas – {group} ({i} no {n})",
        "Ящичковая диаграмма: {name}, группы — {group} ({i} из {n})"),
    "Violin Plot of {name}": ("Vijoles diagramma: {name}", "Скрипичная диаграмма: {name}"),
    "Violin Plots of {n:n} Variables": (
        "Vijoles diagrammas, mainīgo skaits: {n}", "Скрипичные диаграммы, число переменных: {n}"),
    "Violin Plots of {name} by {group}": (
        "Vijoles diagrammas: {name}, grupas – {group}", "Скрипичные диаграммы: {name}, группы — {group}"),
    "Violin Plots of {n:n} Variables by {group}": (
        "Vijoles diagrammas, mainīgo skaits: {n}, grupas – {group}",
        "Скрипичные диаграммы, число переменных: {n}, группы — {group}"),
    "Scatterplot of {y} Against {x}": (
        "Izkliedes diagramma: {y} un {x}", "Диаграмма рассеяния: {y} и {x}"),
    "Scatterplot of {y} Against {x} by {group}": (
        "Izkliedes diagramma: {y} un {x}, grupas – {group}",
        "Диаграмма рассеяния: {y} и {x}, группы — {group}"),
    "{method:correlation} Correlations Among {n:n} Variables": (
        "{method} korelācijas, mainīgo skaits: {n}", "Корреляции {method}, число переменных: {n}"),
    "Normal Q–Q Plot of {name}": ("Normālais Q–Q grafiks: {name}", "Нормальный график Q–Q: {name}"),
    "Normal Q–Q Plots of {n:n} Variables": (
        "Normālie Q–Q grafiki, mainīgo skaits: {n}", "Нормальные графики Q–Q, число переменных: {n}"),
    "Normal Q–Q Plots of {name} by {group}": (
        "Normālie Q–Q grafiki: {name}, grupas – {group}",
        "Нормальные графики Q–Q: {name}, группы — {group}"),
    "Mean {y} Across {x}": (
        "Vidējais {y} atkarībā no {x}", "Среднее {y} в зависимости от {x}"),
    "Mean {y} Across {x} by {group}": (
        "Vidējais {y} atkarībā no {x}, grupas – {group}",
        "Среднее {y} в зависимости от {x}, группы — {group}"),
    "Means of {n:n} Variables Across {x}": (
        "Vidējie atkarībā no {x}, mainīgo skaits: {n}",
        "Средние в зависимости от {x}, число переменных: {n}"),
    "Note.": ("Piezīme.", "Примечание."),
    "N = {n:n}.": ("N = {n}.", "N = {n}."),
    "N = {n:n} of {rows:n} rows.": ("N = {n} no {rows} rindām.", "N = {n} из {rows} строк."),
    "N = {n:n} complete pairs.": ("N = {n} (pilnie pāri).", "N = {n} (полные пары)."),
    "N = {n:n} complete pairs of {rows:n} rows.": (
        "N = {n} (pilnie pāri) no {rows} rindām.", "N = {n} (полные пары) из {rows} строк."),
    "N = {n:n} complete rows.": ("N = {n} (pilnas rindas).", "N = {n} (полные строки)."),
    "N = {n:n} complete rows of {rows:n} rows.": (
        "N = {n} (pilnas rindas) no {rows} rindām.", "N = {n} (полные строки) из {rows} строк."),
    "N = {a:n}–{b:n} complete rows per line.": (
        "N = {a}–{b} (pilnas rindas katrai līnijai).", "N = {a}–{b} (полные строки для каждой линии)."),
    "N = {a:n}–{b:n} complete rows per line of {rows:n} rows.": (
        "N = {a}–{b} (pilnas rindas katrai līnijai) no {rows} rindām.",
        "N = {a}–{b} (полные строки для каждой линии) из {rows} строк."),
    "N = {a:n}–{b:n} per variable.": (
        "N = {a}–{b} atkarībā no mainīgā.", "N = {a}–{b} в зависимости от переменной."),
    "N = {a:n}–{b:n} per variable of {rows:n} rows.": (
        "N = {a}–{b} atkarībā no mainīgā, no {rows} rindām.",
        "N = {a}–{b} в зависимости от переменной, из {rows} строк."),
    "Available cases: each variable uses all of its non-missing values; in a display split by "
    "group, rows without a group value are left out.": (
        "Pieejamie gadījumi: katram mainīgajam izmantotas visas tā vērtības; ja attēls sadalīts "
        "pa grupām, rindas bez grupas ir izlaistas.",
        "Доступные случаи: для каждой переменной взяты все её значения; если рисунок разделён по "
        "группам, строки без группы пропущены."),
    "Complete pairs: only rows where both variables (and the group, if one is used) are "
    "present.": (
        "Pilnie pāri: tikai rindas, kurās ir abi mainīgie (un grupa, ja tā lietota).",
        "Полные пары: только строки, где есть обе переменные (и группа, если она задана)."),
    "Complete pairs: each line uses the rows where x and that y variable (and the group, if one is "
    "used) are present.": (
        "Pilnie pāri: katrai līnijai izmantotas rindas, kurās ir x un attiecīgais y mainīgais (un "
        "grupa, ja tā lietota).",
        "Полные пары: для каждой линии взяты строки, где есть x и соответствующая переменная y (и "
        "группа, если она задана)."),
    "Pairwise complete: each coefficient uses the rows where both variables are present; N is "
    "reported for every pair.": (
        "Pilnie pāri: katram koeficientam izmantotas rindas, kurās ir abi mainīgie; N dots katram "
        "pārim.",
        "Полные пары: для каждого коэффициента взяты строки, где есть обе переменные; N указано "
        "для каждой пары."),
    "Bins of width {w:n} from {a:n} to {b:n}.": (
        "Intervālu platums {w}, no {a} līdz {b}.", "Ширина интервалов {w}, от {a} до {b}."),
    "Points mark the count of each bin at its midpoint; the polygon is closed at zero one bin "
    "beyond each end.": (
        "Punkti rāda katra intervāla biežumu tā viduspunktā; poligons abos galos noslēgts pie "
        "nulles vienu intervālu tālāk.",
        "Точки показывают частоту каждого интервала в его середине; полигон замкнут на нуле на "
        "один интервал дальше с каждого конца."),
    "Curves are Gaussian kernel density estimates ({rule:bandwidth}’s rule bandwidth) scaled to "
    "counts.": (
        "Līknes ir Gausa kodola blīvuma novērtējumi (joslas platums pēc {rule} likuma), pielāgoti "
        "biežumiem.",
        "Кривые — ядерные оценки плотности с гауссовым ядром (ширина окна по правилу {rule}), "
        "приведённые к частотам."),
    "Curves are normal distributions with the sample mean and SD, scaled to counts.": (
        "Līknes ir normālie sadalījumi ar izlases vidējo un SD, pielāgoti biežumiem.",
        "Кривые — нормальные распределения со средним и SD выборки, приведённые к частотам."),
    "Violins are Gaussian kernel density estimates ({rule:bandwidth}’s rule) cut at the observed "
    "range; the bar marks the interquartile range and the dot the median.": (
        "Vijoles ir Gausa kodola blīvuma novērtējumi (pēc {rule} likuma) novērotajā diapazonā; "
        "stabiņš rāda starpkvartiļu amplitūdu, punkts – mediānu.",
        "«Скрипки» — ядерные оценки плотности с гауссовым ядром (по правилу {rule}) в наблюдаемом "
        "диапазоне; столбик показывает межквартильный размах, точка — медиану."),
    "Boxes show the median and interquartile range; whiskers reach the most extreme values within "
    "1.5 × IQR; circles mark values beyond them.": (
        "Kastes rāda mediānu un starpkvartiļu amplitūdu; ūsas sniedzas līdz galējām vērtībām 1.5 × "
        "IQR robežās; aplīši ir vērtības ārpus tām.",
        "Ящики показывают медиану и межквартильный размах; усы доходят до крайних значений в "
        "пределах 1.5 × IQR; кружки — значения за ними."),
    "Boxes show the median and interquartile range; whiskers reach the most extreme values within "
    "1.5 × IQR.": (
        "Kastes rāda mediānu un starpkvartiļu amplitūdu; ūsas sniedzas līdz galējām vērtībām 1.5 × "
        "IQR robežās.",
        "Ящики показывают медиану и межквартильный размах; усы доходят до крайних значений в "
        "пределах 1.5 × IQR."),
    "Dots are individual observations; their horizontal jitter is for display only.": (
        "Punkti ir atsevišķi novērojumi; to horizontālā nobīde ir tikai pārskatāmībai.",
        "Точки — отдельные наблюдения; их горизонтальный сдвиг сделан только для наглядности."),
    "Each point is one complete pair of values.": (
        "Katrs punkts ir viens pilns vērtību pāris.", "Каждая точка — одна полная пара значений."),
    "The line is an ordinary least-squares fit to all points with a 95% confidence band for the "
    "fitted mean; it describes association, not causation.": (
        "Taisne ir mazāko kvadrātu taisne visiem punktiem ar prognozētā vidējā 95% ticamības "
        "joslu; tā raksturo saistību, nevis cēloņsakarību.",
        "Прямая построена методом наименьших квадратов по всем точкам, с 95% доверительной полосой "
        "для предсказанного среднего; она описывает связь, а не причинность."),
    "The curve is a LOWESS smoother of all points (fraction {f:n}, {i:n} robustness iterations); "
    "it is descriptive only.": (
        "Līkne ir visu punktu LOWESS nogludinājums (daļa {f}, robustuma iterācijas: {i}); tā ir "
        "tikai aprakstoša.",
        "Кривая — сглаживание LOWESS по всем точкам (доля {f}, итераций устойчивости: {i}); она "
        "только описательная."),
    "The curve is a LOWESS smoother of all points (fraction {f:n}, {i:n} robustness iterations; "
    "fits within 1% of the x range are interpolated above {n:n} points); it is descriptive "
    "only.": (
        "Līkne ir visu punktu LOWESS nogludinājums (daļa {f}, robustuma iterācijas: {i}; ja punktu "
        "ir vairāk par {n}, vērtības 1% robežās no x diapazona ir interpolētas); tā ir tikai "
        "aprakstoša.",
        "Кривая — сглаживание LOWESS по всем точкам (доля {f}, итераций устойчивости: {i}; если "
        "точек больше {n}, значения в пределах 1% диапазона x интерполированы); она только "
        "описательная."),
    "Cells show {method:coefficient} with pairwise-complete N = {n:n} for every pair.": (
        "Šūnās ir {method}; pilno pāru skaits N = {n} visiem pāriem.",
        "В ячейках — {method}; число полных пар N = {n} для всех пар."),
    "Cells show {method:coefficient} with pairwise-complete N from {a:n} to {b:n}, stated per "
    "cell.": (
        "Šūnās ir {method}; pilno pāru skaits N ir no {a} līdz {b}, tas dots katrā šūnā.",
        "В ячейках — {method}; число полных пар N от {a} до {b}, оно указано в каждой ячейке."),
    "Cells show {method:coefficient} with pairwise N not supplied.": (
        "Šūnās ir {method}; pāru skaits N nav dots.", "В ячейках — {method}; число пар N не указано."),
    "No significance tests are shown; correlations do not establish causation.": (
        "Nozīmības testi nav rādīti; korelācijas nepierāda cēloņsakarību.",
        "Проверки значимости не показаны; корреляции не доказывают причинность."),
    "Coefficients are taken from the analysis result.": (
        "Koeficienti ņemti no analīzes rezultāta.", "Коэффициенты взяты из результата анализа."),
    "Points compare the ordered observations with standard normal quantiles; the dashed line is a "
    "least-squares fit.": (
        "Punkti salīdzina sakārtotos novērojumus ar standarta normālā sadalījuma kvantilēm; "
        "pārtrauktā līnija ir mazāko kvadrātu taisne.",
        "Точки сопоставляют упорядоченные наблюдения с квантилями стандартного нормального "
        "распределения; пунктир — прямая наименьших квадратов."),
    "Points close to the line are consistent with a normal distribution.": (
        "Punkti tuvu līnijai atbilst normālam sadalījumam.",
        "Точки вблизи линии согласуются с нормальным распределением."),
    "Points are means of the y variable at each x value; lines connect consecutive x values.": (
        "Punkti ir y mainīgā vidējie katrai x vērtībai; līnijas savieno secīgas x vērtības.",
        "Точки — средние переменной y при каждом значении x; линии соединяют соседние значения "
        "x."),
    "Small dots are individual observations.": (
        "Mazie punkti ir atsevišķi novērojumi.", "Мелкие точки — отдельные наблюдения."),
    "All panels share bins of width {w:n}.": (
        "Visos paneļos intervālu platums ir {w}.", "Во всех панелях ширина интервалов {w}."),
    "Values shown as z-scores (each variable centred and scaled); not the raw scale.": (
        "Vērtības rādītas kā z vērtības (katrs mainīgais centrēts un standartizēts), nevis "
        "sākotnējā skalā.",
        "Значения показаны как z-оценки (каждая переменная центрирована и нормирована), а не в "
        "исходной шкале."),
    "Frequency polygon": ("Biežumu poligons", "Полигон частот"),
    "Value": ("Vērtība", "Значение"),
    "Value ({unit})": ("Vērtība ({unit})", "Значение ({unit})"),
    "z-score": ("z vērtība", "z-оценка"),
    "{name} (z-score)": ("{name} (z vērtība)", "{name} (z-оценка)"),
    "Mean {name}": ("Vidējais: {name}", "Среднее: {name}"),
    "Mean z-score": ("Vidējā z vērtība", "Средняя z-оценка"),
    "Mean value": ("Vidējā vērtība", "Среднее значение"),
    "Mean value ({unit})": ("Vidējā vērtība ({unit})", "Среднее значение ({unit})"),
    "95% CI of the fitted mean": ("Prognozētā vidējā 95% TI", "95% ДИ предсказанного среднего"),
    "OLS fit (all points)": ("OLS taisne (visi punkti)", "Прямая OLS (все точки)"),
    "LOWESS (f = {f:n})": ("LOWESS (f = {f})", "LOWESS (f = {f})"),
    "Too few observations": ("Pārāk maz novērojumu", "Слишком мало наблюдений"),
    "Ordered observations": ("Sakārtotie novērojumi", "Упорядоченные наблюдения"),
    "Least-squares line": ("Mazāko kvadrātu taisne", "Прямая наименьших квадратов"),
    "Observed value": ("Novērotā vērtība", "Наблюдаемое значение"),
    "Observed z-score": ("Novērotā z vērtība", "Наблюдаемая z-оценка"),
    "Gaussian KDE ({rule:bandwidth}’s rule, h = {h:n})": (
        "Gausa KDE (pēc {rule} likuma, h = {h})", "Гауссова KDE (по правилу {rule}, h = {h})"),
    "Normal curve (M = {m:n}, SD = {sd:n})": (
        "Normālā līkne (M = {m}, SD = {sd})", "Нормальная кривая (M = {m}, SD = {sd})"),
    # what a chart writes under itself (only where the report keeps that band)
    "Figure": ("Attēls", "Рисунок"),
    "{method:coefficient} Between {focal} and {n:n} Variables": (
        "{method}: {focal} un citi mainīgie (skaits: {n})",
        "{method}: {focal} и другие переменные (число: {n})"),
    "Dots are coefficients; lines are individual {level:n} intervals ({method:t}).": (
        "Punkti ir koeficienti, līnijas – individuāli {level} intervāli ({method}).",
        "Точки — коэффициенты, линии — индивидуальные {level} интервалы ({method})."),
    "The dashed line marks no association.": (
        "Pārtrauktā līnija atbilst tam, ka saistības nav.",
        "Пунктир соответствует отсутствию связи."),
    "Outcomes by {group}": (
        "Rezultāta mainīgie grupās ({group})", "Зависимые переменные по группам ({group})"),
    "Boxes show quartiles and medians; panels have their own scales.": (
        "Kastes rāda kvartiles un mediānas; katram panelim ir sava skala.",
        "Ящики — квартили и медианы; у каждой панели своя шкала."),
    "Group differences do not establish causation.": (
        "Grupu atšķirības nepierāda cēloņsakarību.", "Различия групп не доказывают причинность."),
    "Estimates are conditional associations in the data as analysed; “effect” is the conventional "
    "name of these model quantities and does not establish causation.": (
        "Novērtējumi ir nosacītas saistības analizētajos datos; “efekts” ir šo modeļa lielumu "
        "ierastais nosaukums un nepierāda cēloņsakarību.",
        "Оценки — условные связи в анализируемых данных; «эффект» — принятое название этих величин "
        "модели, оно не доказывает причинность."),
    "Categorical covariates enter as dummy codes against the stated reference category.": (
        "Kategoriālie kovariāti modelī ir kā fiktīvie mainīgie pret norādīto atsauces kategoriju.",
        "Категориальные ковариаты входят как фиктивные переменные относительно указанной опорной "
        "категории."),
    "Diagnostics are in-sample and do not establish causality.": (
        "Diagnostika attiecas uz šo izlasi un nepierāda cēloņsakarību.",
        "Диагностика относится к этой выборке и не доказывает причинность."),
    "N = {n:n} complete respondents.": ("N = {n} (pilnas atbildes).", "N = {n} (полные ответы)."),
    "Hatched bars: negative correlation (check the scoring key).": (
        "Svītroti stabiņi: negatīva korelācija (pārbaudiet atslēgu).",
        "Заштрихованные столбцы: отрицательная корреляция (проверьте ключ)."),
    "Triangles: α would be higher without the item; removing an item changes what the scale "
    "measures.": (
        "Trijstūri: bez šī apgalvojuma α būtu augstāka; izņemot apgalvojumu, mainās tas, ko skala "
        "mēra.",
        "Треугольники: без этого пункта α была бы выше; если убрать пункт, меняется то, что "
        "измеряет шкала."),
    "positive": ("pozitīva", "положительная"),
    "unavailable": ("nav pieejams", "недоступно"),
    "leverage 2p/N": ("svira 2p/N", "рычаг 2p/N"),
    # As results saved before D41 are called.
    "Mediation (PROCESS-equivalent Model 4)": (
        "Mediācija (PROCESS 4. modeļa struktūra)", "Медиация (структура модели 4 PROCESS)"),
    "Moderation (PROCESS-equivalent Model 1)": (
        "Moderācija (PROCESS 1. modeļa struktūra)", "Модерация (структура модели 1 PROCESS)"),
    "Conditional process (PROCESS-equivalent Model 7)": (
        "Nosacīts process (PROCESS 7. modeļa struktūra)",
        "Условный процесс (структура модели 7 PROCESS)"),
    "Conditional process (PROCESS-equivalent Model 14)": (
        "Nosacīts process (PROCESS 14. modeļa struktūra)",
        "Условный процесс (структура модели 14 PROCESS)"),
    "Mediation (structure of PROCESS Model 4)": (
        "Mediācija (PROCESS 4. modeļa struktūra)", "Медиация (структура модели 4 PROCESS)"),
    "Moderation (structure of PROCESS Model 1)": (
        "Moderācija (PROCESS 1. modeļa struktūra)", "Модерация (структура модели 1 PROCESS)"),
    "Conditional process (structure of PROCESS Model 7)": (
        "Nosacīts process (PROCESS 7. modeļa struktūra)",
        "Условный процесс (структура модели 7 PROCESS)"),
    "Conditional process (structure of PROCESS Model 14)": (
        "Nosacīts process (PROCESS 14. modeļa struktūra)",
        "Условный процесс (структура модели 14 PROCESS)"),

    # ------------------------------------- why an interval or ω is not there
    "At least {n:n} listwise complete participants are required for this introductory one-factor "
    "estimation.": (
        "Vajag vismaz {n} dalībniekus ar pilnām atbildēm.", "Нужно не менее {n} участников с "
        "полными ответами."),
    "One or more questionnaire items have no variation.": (
        "Vienam vai vairākiem apgalvojumiem atbildes neatšķiras.",
        "У одного или нескольких пунктов ответы не различаются."),
    "Item correlation matrix is singular or nearly singular; inspect duplicated or linearly "
    "dependent items.": (
        "Apgalvojumu korelāciju matrica ir (gandrīz) singulāra; pārbaudiet, vai apgalvojumi "
        "neatkārtojas un nav lineāri atkarīgi.",
        "Матрица корреляций пунктов (почти) вырождена; проверьте, не повторяются ли пункты и нет "
        "ли линейной зависимости."),
    "One-factor model could not be fitted reliably.": (
        "Viena faktora modeli nevarēja droši novērtēt.",
        "Однофакторную модель не удалось надёжно оценить."),
    "Check scale dimensionality, coding and data quality.": (
        "Pārbaudiet skalas dimensijas, kodējumu un datu kvalitāti.",
        "Проверьте размерность шкалы, кодирование и качество данных."),
    "Invalid uniqueness / Heywood-like model solution; do not report omega from this fit.": (
        "Nederīga unikalitāte (Heivuda gadījums); šī aprēķina omegu neziņojiet.",
        "Недопустимая уникальность (случай Хейвуда); омегу из этого расчёта не приводите."),
    "Computed omega is outside [0, 1].": (
        "Aprēķinātā omega ir ārpus [0, 1].", "Рассчитанная омега вне [0, 1]."),
    "Rest-score for {name} has no variation; item diagnostics unavailable.": (
        "Pārējo apgalvojumu summa ({name}) neatšķiras; diagnostika nav pieejama.",
        "Сумма остальных пунктов ({name}) не различается; диагностика недоступна."),
    "Spearman item-rest measure unavailable for {name}.": (
        "Spīrmena korelācija ar pārējo summu nav pieejama: {name}.",
        "Корреляция Спирмена с суммой остальных недоступна: {name}."),
    "Bootstrap CI not reliable: too many model refits failed ({ok:n}/{all:n} successful).": (
        "Butstrapa TI nav drošs: pārāk daudz aprēķinu neizdevās (izdevās {ok}/{all}).",
        "Бутстреп-ДИ ненадёжен: слишком много расчётов не удалось (удалось {ok}/{all})."),
    "Review factorability, sample size and coding.": (
        "Pārbaudiet, vai dati der faktoru analīzei, izlases apjomu un kodējumu.",
        "Проверьте пригодность данных для факторного анализа, объём выборки и кодирование."),
    "Invalid bootstrap quantiles.": (
        "Butstrapa kvantiles nav derīgas.", "Квантили бутстрепа недопустимы."),
    "Selected items contain non-numeric responses.": (
        "Izvēlētajos apgalvojumos ir neskaitliskas atbildes.",
        "В выбранных пунктах есть нечисловые ответы."),
    "Selected items contain infinite values.": (
        "Izvēlētajos apgalvojumos ir bezgalīgas vērtības.",
        "В выбранных пунктах есть бесконечные значения."),
    # ------------------------------------- why one pair or outcome of a batch is not there
    "One or both variables contain non-numeric responses.": (
        "Vienā vai abos mainīgajos ir neskaitliskas atbildes.",
        "В одной или обеих переменных есть нечисловые ответы."),
    "Infinite values are not supported.": (
        "Mainīgajos ir bezgalīgas vērtības.", "В переменных есть бесконечные значения."),
    "The outcome contains non-numeric responses.": (
        "Rezultāta mainīgajā ir neskaitliskas atbildes.",
        "В зависимой переменной есть нечисловые ответы."),
    "Infinite outcome values are not supported.": (
        "Rezultāta mainīgajā ir bezgalīgas vērtības.",
        "В зависимой переменной есть бесконечные значения."),
    "No rank variation.": ("Rangi neatšķiras.", "Ранги не различаются."),
    # ===================================================== the screen and one result (D36)
    # What the Results page, and the text, Word draft and figure of a single
    # result, say besides the texts of a report.
    # -------------------------------------------- the method under a result's title
    "Welch independent-samples t test": (
        "Velča t tests neatkarīgām izlasēm", "t-критерий Уэлча для независимых выборок"),
    "Mann–Whitney U test": ("Manna–Vitnija U tests", "U-критерий Манна–Уитни"),
    "Paired-samples t test": ("Pāru izlašu t tests", "t-критерий для парных выборок"),
    "Wilcoxon signed-rank test": (
        "Vilkoksona zīmju rangu tests", "Критерий знаковых рангов Уилкоксона"),
    "Pearson product–moment correlation": ("Pīrsona korelācija", "Корреляция Пирсона"),
    "Spearman rank correlation": ("Spīrmena rangu korelācija", "Ранговая корреляция Спирмена"),
    "One-way analysis of variance": (
        "Vienfaktora dispersijas analīze (ANOVA)", "Однофакторный дисперсионный анализ (ANOVA)"),
    "Welch analysis of variance": (
        "Velča dispersijas analīze (ANOVA)", "Дисперсионный анализ Уэлча (ANOVA)"),
    "Kruskal–Wallis test": ("Kraskela–Volisa tests", "Критерий Краскела–Уоллиса"),
    "Friedman repeated-ranks test": ("Frīdmana tests", "Критерий Фридмана"),
    "Repeated-measures analysis of variance": (
        "Atkārtotu mērījumu dispersijas analīze (ANOVA)",
        "Дисперсионный анализ повторных измерений (ANOVA)"),
    "Principal component analysis": (
        "Galveno komponentu analīze (PCA)", "Анализ главных компонент (PCA)"),
    "Exploratory factor analysis": (
        "Izpētošā faktoru analīze (EFA)", "Поисковый факторный анализ (EFA)"),
    "Cronbach’s alpha": ("Kronbaha alfa", "Альфа Кронбаха"),
    "McDonald’s omega": ("Makdonalda omega", "Омега Макдональда"),
    # ------------------------------------------------------------- the main result
    "Cronbach’s α = {alpha:v}; McDonald’s ω = {omega:v}; k = {k:n}, n = {n:n}.": (
        "Kronbaha α = {alpha}; Makdonalda ω = {omega}; k = {k}, n = {n}.",
        "α Кронбаха = {alpha}; ω Макдональда = {omega}; k = {k}, n = {n}."),
    "Cronbach’s α = {alpha:v}; McDonald’s ω = {omega:status}; k = {k:n}, n = {n:n}.": (
        "Kronbaha α = {alpha}; Makdonalda ω: {omega}; k = {k}, n = {n}.",
        "α Кронбаха = {alpha}; ω Макдональда: {omega}; k = {k}, n = {n}."),
    "Cronbach’s α = {alpha:status}; McDonald’s ω = {omega:status}; k = {k:n}, n = {n:n}.": (
        "Kronbaha α: {alpha}; Makdonalda ω: {omega}; k = {k}, n = {n}.",
        "α Кронбаха: {alpha}; ω Макдональда: {omega}; k = {k}, n = {n}."),
    "McDonald’s ω = {omega:v} | Complete N = {n:n}/{total:n} | Items = {k:n}": (
        "Makdonalda ω = {omega} | Pilnie gadījumi N = {n}/{total} | Apgalvojumi = {k}",
        "ω Макдональда = {omega} | Полные случаи N = {n}/{total} | Пункты = {k}"),
    "N = {n:n} | R² = {r:n} | Adjusted R² = {adjusted:n}": (
        "N = {n} | R² = {r} | Koriģētais R² = {adjusted}",
        "N = {n} | R² = {r} | Скорр. R² = {adjusted}"),
    "Pearson χ²({df:n}) = {chi:n}": ("Pīrsona χ²({df}) = {chi}", "χ² Пирсона({df}) = {chi}"),
    "{p:p}  |  Cramér’s V = {v:v}  |  N = {n:n}": (
        "{p}  |  Kramēra V = {v}  |  N = {n}", "{p}  |  V Крамера = {v}  |  N = {n}"),
    "Paired t-test | t({df:n}) = {t:n}": (
        "Pāru t tests | t({df}) = {t}", "Парный t-критерий | t({df}) = {t}"),
    "{p:p}  |  Cohen’s dz = {d:n}  |  N = {n:n}": (
        "{p}  |  Koena dz = {d}  |  N = {n}", "{p}  |  dz Коэна = {d}  |  N = {n}"),
    "Wilcoxon signed-rank | W = {w:n}": (
        "Vilkoksona zīmju rangu tests | W = {w}", "Критерий знаковых рангов Уилкоксона | W = {w}"),
    "{p:p}  |  Matched-pairs rank-biserial r = {r:v}  |  N = {n:n}": (
        "{p}  |  Saistīto pāru rangu biseriālais r = {r}  |  N = {n}",
        "{p}  |  Рангово-бисериальный r для пар = {r}  |  N = {n}"),
    "Bootstrap CI not requested.": ("Butstrapa TI nav pieprasīts.", "Бутстреп-ДИ не запрошен."),
    "95% bootstrap CI [{low:n}, {high:n}], {ok:n}/{all:n} successful refits.": (
        "95% butstrapa TI [{low}, {high}], derīgi atkārtotie novērtējumi: {ok}/{all}.",
        "95% бутстреп-ДИ [{low}, {high}], пригодных повторных оценок: {ok}/{all}."),
    "Standardized one-factor internal-consistency estimate, NOT evidence of validity or confirmed "
    "unidimensionality.": (
        "Standartizēts iekšējās saskaņotības novērtējums viena faktora modelī; tas NEPIERĀDA ne "
        "validitāti, ne viendimensionalitāti.",
        "Стандартизованная оценка внутренней согласованности в однофакторной модели; она НЕ "
        "доказывает ни валидность, ни одномерность."),
    "{method:posthoc}: {n:n} of {all:n} pairs have adjusted p < .05.": (
        "{method}: koriģētā p < .05 ir {n} no {all} grupu pāriem.",
        "{method}: скорректированное p < .05 у {n} из {all} пар групп."),
    "95% CI for mean change [{low:n}, {high:n}]": (
        "Vidējās izmaiņas 95% TI [{low}, {high}]", "95% ДИ среднего изменения [{low}, {high}]"),
    # ------------------------------------------- a question with several answers
    "Answers to “{question:own}”": (
        "Atbildes uz jautājumu “{question}”", "Ответы на вопрос «{question}»"),
    "Who is counted": ("Kas ir ieskaitīts", "Кто учтён"),
    "Answers to “{question:own}”, by “{group:own}”": (
        "Atbildes uz jautājumu “{question}” pa grupām “{group}”",
        "Ответы на вопрос «{question}» по группам «{group}»"),
    "Answers by “{group:own}”, % of respondents": (
        "Atbildes pa grupām “{group}”, % no respondentiem",
        "Ответы по группам «{group}», % от респондентов"),
    "Answers by “{group:own}”: numbers and intervals": (
        "Atbildes pa grupām “{group}”: skaits un intervāli",
        "Ответы по группам «{group}»: числа и интервалы"),
    "All": ("Visi", "Все"),
    "Nothing selected, {group:own}, % of respondents": (
        "Nekas nav izvēlēts, {group}, % no respondentiem",
        "Ничего не выбрано, {group}, % от респондентов"),
    "Nothing selected, {group:own}, n": (
        "Nekas nav izvēlēts, {group}, n", "Ничего не выбрано, {group}, n"),
    "{group:own}, respondents in the base": (
        "{group}, respondenti bāzē", "{group}, респондентов в базе"),
    "Groups of “{group:own}”: {k:n}.": ("Grupas “{group}”: {k}.", "Групп «{group}»: {k}."),
    "The percentages of a group are of its own respondents.": (
        "Grupas procenti ir no tās pašas respondentiem.",
        "Проценты группы считаются от её собственных респондентов."),
    "The groups are described side by side; differences between them were not tested.": (
        "Grupas ir aprakstītas līdzās; atšķirības starp tām nav pārbaudītas.",
        "Группы описаны рядом; различия между ними не проверялись."),
    "No group in “{group:own}”: n = {n:n}.": (
        "Nav grupas “{group}”: n = {n}.", "Нет группы в «{group}»: n = {n}."),
    "They are counted among all, not in a group.": (
        "Tie ir ieskaitīti starp visiem, bet ne grupā.", "Они учтены среди всех, но не в группе."),
    "Fewer than {n:n} respondents in: {groups:own}.": (
        "Mazāk par {n} respondentiem: {groups}.", "Меньше {n} респондентов: {groups}."),
    "One person changes a percentage there by more than {n:n} points.": (
        "Viens cilvēks tur maina procentus par vairāk nekā {n} punktiem.",
        "Один человек меняет там процент больше чем на {n} пунктов."),
    "Nobody in the base, left out: {groups:own}.": (
        "Bāzē nav neviena, izlaists: {groups}.", "В базе никого нет, исключено: {groups}."),
    "% of respondents in the group": (
        "% no grupas respondentiem", "% от респондентов группы"),
    "Points are percentages of the respondents of each group; lines are individual 95% intervals "
    "(Wilson).": (
        "Punkti rāda procentus no katras grupas respondentiem, līnijas – individuālus 95% "
        "intervālus (Vilsona).",
        "Точки — проценты от респондентов каждой группы, линии — индивидуальные 95% интервалы "
        "(Уилсона)."),
    "Selected most often, as a percentage of respondents: {answers:own}.": (
        "Visbiežāk izvēlētās atbildes, procentos no respondentiem: {answers}.",
        "Чаще всего выбирали, в процентах от респондентов: {answers}."),
    "A respondent selected {n:n} answers on average.": (
        "Vidēji viens respondents izvēlējās tik atbilžu: {n}.",
        "В среднем один респондент выбрал ответов: {n}."),
    "The numbers describe the people in this table.": (
        "Skaitļi apraksta cilvēkus šajā tabulā.", "Числа описывают людей в этой таблице."),
    "They do not say why an answer was selected, and differences between answers were not tested.": (
        "Tie nerāda, kāpēc atbilde izvēlēta, un atšķirības starp atbildēm nav pārbaudītas.",
        "Они не говорят, почему ответ выбран, и различия между ответами не проверялись."),
    "Base of the percentages of respondents: n = {n:n}, everyone who answered the question, those "
    "who selected nothing included.": (
        "Procentu no respondentiem bāze: n = {n}, visi, kas atbildēja uz jautājumu, arī tie, kas "
        "neko neizvēlējās.",
        "База процентов от респондентов: n = {n}, все, кто ответил на вопрос, включая тех, кто "
        "ничего не выбрал."),
    "Base of the percentages of respondents: n = {n:n}, everyone who selected at least one answer.": (
        "Procentu no respondentiem bāze: n = {n}, visi, kas izvēlējās vismaz vienu atbildi.",
        "База процентов от респондентов: n = {n}, все, кто выбрал хотя бы один ответ."),
    "Base of the percentages of respondents: n = {n:n}, everyone who was asked, those without an "
    "answer included.": (
        "Procentu no respondentiem bāze: n = {n}, visi, kam jautāts, arī tie, kas neatbildēja.",
        "База процентов от респондентов: n = {n}, все, кому задали вопрос, включая тех, кто не "
        "ответил."),
    "One person can select several answers, so the percentages of respondents can add up to more "
    "than 100%; the percentages of responses add up to 100%.": (
        "Viens cilvēks var izvēlēties vairākas atbildes, tāpēc procenti no respondentiem kopā var "
        "pārsniegt 100%; procenti no atbildēm kopā ir 100%.",
        "Один человек может выбрать несколько ответов, поэтому проценты от респондентов в сумме "
        "могут превышать 100%; проценты от ответов в сумме дают 100%."),
    "No answer: n = {n:n}.": ("Nav atbildes: n = {n}.", "Нет ответа: n = {n}."),
    "An answer that was not selected is not a missing answer; these people gave none at all.": (
        "Neizvēlēta atbilde nav trūkstoša atbilde; šie cilvēki neatbildēja vispār.",
        "Невыбранный ответ — не пропуск; эти люди не ответили вообще."),
    "Incomplete, left out: n = {n:n}.": (
        "Nepilnīga atbilde, izlaista: n = {n}.", "Неполный ответ, исключён: n = {n}."),
    "There is a code for some answers and none for others.": (
        "Dažām atbildēm kods ir, citām nav.", "У одних ответов код есть, у других нет."),
    "Incomplete, counted: n = {n:n}.": (
        "Nepilnīga atbilde, ieskaitīta: n = {n}.", "Неполный ответ, учтён: n = {n}."),
    "The answers without a code were counted as not selected.": (
        "Atbildes bez koda uzskatītas par neizvēlētām.",
        "Ответы без кода посчитаны как невыбранные."),
    "People with “not selected” for every answer were counted as no answer.": (
        "Cilvēki, kuriem visas atbildes ir “nav izvēlēta”, uzskatīti par neatbildējušiem.",
        "Люди, у которых все ответы «не выбраны», посчитаны как не ответившие."),
    "People without any code were counted as having selected nothing.": (
        "Cilvēki bez neviena koda uzskatīti par tādiem, kas neko neizvēlējās.",
        "Люди без единого кода посчитаны как ничего не выбравшие."),
    "Not asked, but with an answer in the data: n = {n:n}.": (
        "Nav jautāts, bet datos ir atbilde: n = {n}.",
        "Вопрос не задавали, но в данных есть ответ: n = {n}."),
    "They were not counted; check the rule for who was asked.": (
        "Tie nav ieskaitīti; pārbaudiet nosacījumu, kam jautāts.",
        "Они не учтены; проверьте условие, кому задавали вопрос."),
    "“{none:own}” together with another answer: n = {n:n}.": (
        "“{none}” kopā ar citu atbildi: n = {n}.", "«{none}» вместе с другим ответом: n = {n}."),
    "The other answers were counted.": (
        "Ieskaitītas pārējās atbildes.", "Учтены остальные ответы."),
    "The same answer given twice by one person: n = {n:n}.": (
        "Viens cilvēks vienu atbildi devis divreiz: n = {n}.",
        "Один человек дал один и тот же ответ дважды: n = {n}."),
    "It was counted once.": ("Tā ieskaitīta vienreiz.", "Он учтён один раз."),
    "The intervals are Wilson score intervals, one for each percentage of respondents.": (
        "Intervāli ir Vilsona intervāli, pa vienam katram procentam no respondentiem.",
        "Интервалы — интервалы Уилсона, по одному для каждого процента от респондентов."),
    "They hold for a random sample and do not correct for people who did not take part or did not "
    "answer.": (
        "Tie der nejaušai izlasei un neņem vērā tos, kas nepiedalījās vai neatbildēja.",
        "Они верны для случайной выборки и не учитывают тех, кто не участвовал или не ответил."),
    "Respondents in the base": ("Respondenti bāzē", "Респондентов в базе"),
    "Selected answers in total": ("Izvēlēto atbilžu kopskaits", "Всего выбрано ответов"),
    "Answers per respondent, mean": (
        "Atbildes uz vienu respondentu, vidēji", "Ответов на респондента, в среднем"),
    "Nothing selected, % of respondents": (
        "Nekas nav izvēlēts, % no respondentiem", "Ничего не выбрано, % от респондентов"),
    "{answer:own}, % of respondents": (
        "{answer}, % no respondentiem", "{answer}, % от респондентов"),
    "{answer:own}, % of responses": ("{answer}, % no atbildēm", "{answer}, % от ответов"),
    "{answer:own}, n": ("{answer}, n", "{answer}, n"),
    "% of respondents (N = {n:n})": ("% no respondentiem (N = {n})", "% от респондентов (N = {n})"),
    "Nothing selected": ("Nekas nav izvēlēts", "Ничего не выбрано"),
    "Bars are percentages of the respondents in the base; lines are individual 95% intervals "
    "(Wilson).": (
        "Stabiņi rāda procentus no bāzē iekļautajiem respondentiem, līnijas – individuālus 95% "
        "intervālus (Vilsona).",
        "Столбцы — проценты от респондентов в базе, линии — индивидуальные 95% интервалы "
        "(Уилсона)."),
    "One person can select several answers, so the bars can add up to more than 100%.": (
        "Viens cilvēks var izvēlēties vairākas atbildes, tāpēc stabiņi kopā var pārsniegt 100%.",
        "Один человек может выбрать несколько ответов, поэтому столбцы в сумме могут превышать "
        "100%."),
    # ------------------------------------------- the interpretation for a professor
    "Method: {method:t}.": ("Metode: {method}.", "Метод: {method}."),
    "Verified calculation output:": (
        "Pārbaudītie aprēķina rezultāti:", "Проверенные результаты расчёта:"),
    "{name:t}: {value:v}.": ("{name}: {value}.", "{name}: {value}."),
    "{name:t}: {value:v}, {p:p}.": ("{name}: {value}, {p}.", "{name}: {value}, {p}."),
    "{name:t}: {value:v}, 95% CI [{low:n}, {high:n}].": (
        "{name}: {value}, 95% TI [{low}, {high}].", "{name}: {value}, 95% ДИ [{low}, {high}]."),
    "{name:t}: {value:v}, 95% CI [{low:n}, {high:n}], {p:p}.": (
        "{name}: {value}, 95% TI [{low}, {high}], {p}.",
        "{name}: {value}, 95% ДИ [{low}, {high}], {p}."),
    # A test of a family: the adjusted p first, then the other (docs D41).
    "{name:t}: {value:v}, {head:p_head} {p:pv}, p (unadjusted) {raw:pv}.": (
        "{name}: {value}, {head} {p}, p (bez korekcijas) {raw}.",
        "{name}: {value}, {head} {p}, p (без поправки) {raw}."),
    "{name:t}: {value:v}, p (unadjusted) {raw:pv}.": (
        "{name}: {value}, p (bez korekcijas) {raw}.", "{name}: {value}, p (без поправки) {raw}."),
    "{name:t}: {value:v}, individual 95% CI [{low:n}, {high:n}], {head:p_head} {p:pv}, "
    "p (unadjusted) {raw:pv}.": (
        "{name}: {value}, individuālais 95% TI [{low}, {high}], {head} {p}, p (bez korekcijas) "
        "{raw}.",
        "{name}: {value}, индивидуальный 95% ДИ [{low}, {high}], {head} {p}, p (без поправки) {raw}."),
    "{name:t}: {value:v}, individual 95% CI [{low:n}, {high:n}], p (unadjusted) {raw:pv}.": (
        "{name}: {value}, individuālais 95% TI [{low}, {high}], p (bez korekcijas) {raw}.",
        "{name}: {value}, индивидуальный 95% ДИ [{low}, {high}], p (без поправки) {raw}."),
    "{name:t}: {value:status}.": ("{name}: {value}.", "{name}: {value}."),
    "Assumptions: All listed checks have been reviewed by the researcher; this is not an "
    "automated confirmation that they hold.": (
        "Pieņēmumi: pētnieks ir pārskatījis visas uzskaitītās pārbaudes; tas nav automātisks "
        "apstiprinājums, ka pieņēmumi izpildās.",
        "Допущения: исследователь просмотрел все перечисленные проверки; это не автоматическое "
        "подтверждение того, что допущения выполняются."),
    "Assumptions: {n:n} check(s) remain unreviewed: {checks:s}.": (
        "Pieņēmumi: vēl nav pārskatītas pārbaudes ({n}): {checks}.",
        "Допущения: ещё не просмотрены проверки ({n}): {checks}."),
    "Interpretive limitation: {limitation:t}": (
        "Interpretācijas ierobežojums: {limitation}", "Ограничение интерпретации: {limitation}"),
    "Caution: {warning:t}": ("Brīdinājums: {warning}", "Предостережение: {warning}"),
    "Researcher interpretation (editable, unverified):": (
        "Pētnieka interpretācija (rediģējama, nepārbaudīta):",
        "Интерпретация исследователя (редактируемая, не проверена):"),
    # ----------------------------------------------- the Word draft of one result
    "Statistical Analysis Report": (
        "Statistiskās analīzes ziņojums", "Отчёт о статистическом анализе"),
    "Editable APA 7-style research draft · Verify statistical assumptions and journal-specific "
    "requirements before submission.": (
        "Rediģējams pētījuma melnraksts APA 7 stilā · Pirms iesniegšanas pārbaudiet statistiskos "
        "pieņēmumus un izdevuma prasības.",
        "Редактируемый черновик исследования в стиле APA 7 · Перед подачей проверьте "
        "статистические допущения и требования издания."),
    "Draft statistical analysis / APA 7-style": (
        "Statistiskās analīzes melnraksts / APA 7 stils",
        "Черновик статистического анализа / стиль APA 7"),
    "research statistics; working draft": (
        "pētījuma statistika; darba melnraksts", "статистика исследования; рабочий черновик"),
    "Method and research design": ("Metode un pētījuma plāns", "Метод и дизайн исследования"),
    "Selected analysis: {method:t}.": ("Izvēlētā analīze: {method}.", "Выбранный анализ: {method}."),
    "Assumption and data-quality review": (
        "Pieņēmumu un datu kvalitātes pārbaude", "Проверка допущений и качества данных"),
    "Reviewed by researcher: {check:t}": (
        "Pētnieks pārbaudījis: {check}", "Проверено исследователем: {check}"),
    "Not reviewed: {check:t}": ("Vēl nav pārbaudīts: {check}", "Ещё не проверено: {check}"),
    "A checked item records that it was reviewed; it does not establish that the assumption is "
    "satisfied.": (
        "Atzīme nozīmē, ka pārbaude ir veikta; tā nepierāda, ka pieņēmums izpildās.",
        "Отметка означает, что проверка проведена; она не доказывает, что допущение выполняется."),
    "Retain the underlying diagnostics.": (
        "Saglabājiet arī pašas pārbaudes rezultātus.", "Сохраните и сами результаты проверки."),
    "Warnings and limitations": ("Brīdinājumi un ierobežojumi", "Предостережения и ограничения"),
    "Results": ("Rezultāti", "Результаты"),
    "Table {n:n}": ("{n}. tabula", "Таблица {n}"),
    "Verified Statistics From the Current Analysis": (
        "Pārbaudītie šīs analīzes rādītāji", "Проверенные показатели этого анализа"),
    "Parameter": ("Novērtējums", "Оценка"),
    "Estimate": ("Vērtība", "Значение"),
    "N and individual estimates are taken from the completed calculation object; 'Not calculated' "
    "means the quantity was not provided.": (
        "N un atsevišķie novērtējumi ņemti no pabeigtā aprēķina; “Nav aprēķināts” nozīmē, ka šis "
        "lielums nav dots.",
        "N и отдельные оценки взяты из завершённого расчёта; «Не рассчитано» означает, что эта "
        "величина не дана."),
    "Confidence intervals refer only to their labeled estimate, and a researcher's assumption "
    "review is not a model-fit test.": (
        "Ticamības intervāli attiecas tikai uz to novērtējumu, pie kura tie doti, un pētnieka "
        "veiktā pieņēmumu pārbaude nav modeļa atbilstības tests.",
        "Доверительные интервалы относятся только к той оценке, при которой они даны, а проверка "
        "допущений исследователем — не критерий согласия модели."),
    "Figure {n:n}": ("{n}. attēls", "Рисунок {n}"),
    "Researcher interpretation": ("Pētnieka interpretācija", "Интерпретация исследователя"),
    "[Write the substantive conclusion in the context of the hypothesis, design, effect size, "
    "uncertainty, and limitations.]": (
        "[Uzrakstiet saturisku secinājumu, ņemot vērā hipotēzi, pētījuma plānu, efekta lielumu, "
        "nenoteiktību un ierobežojumus.]",
        "[Напишите содержательный вывод с учётом гипотезы, дизайна, размера эффекта, "
        "неопределённости и ограничений.]"),
    "References": ("Izmantotā literatūra", "Список литературы"),
    "Appendix: Original calculation output": (
        "Pielikums: aprēķina teksts", "Приложение: текст расчёта"),
    "The following is the original application output, retained without editing or additional "
    "numerical interpretation.": (
        "Tālāk ir programmas aprēķina teksts. No angļu valodas to pārtulkojusi programma pēc "
        "gataviem teikumiem; skaitļi un mainīgo nosaukumi nav mainīti.",
        "Ниже — текст расчёта программы. С английского его перевела программа по готовым "
        "предложениям; числа и имена переменных не изменены."),
    # --------------------------- the note under the figure of one result, by its method
    "Generated from the current analysis.": (
        "Attēls iegūts no šīs analīzes.", "Рисунок построен по этому анализу."),
    "Interpret plotted estimates with their numerical report, sample size and assumptions.": (
        "Attēlotos novērtējumus interpretējiet kopā ar skaitlisko ziņojumu, izlases apjomu un "
        "pieņēmumiem.",
        "Толкуйте показанные оценки вместе с числовым отчётом, размером выборки и допущениями."),
    "Renumber the figure to match its order in the manuscript.": (
        "Piešķiriet attēlam numuru pēc tā secības darbā.",
        "Дайте рисунку номер по его месту в работе."),
    "Frequencies and distributions are descriptive; confirm the measurement scale and treatment of "
    "missing values.": (
        "Biežumi un sadalījumi ir aprakstoši; apstipriniet mērījumu skalu un to, kā apstrādātas "
        "trūkstošās vērtības.",
        "Частоты и распределения описательные; подтвердите шкалу измерения и обработку "
        "пропусков."),
    "Error bars apply only to the full-scale Cronbach alpha.": (
        "Kļūdu stabiņi attiecas tikai uz visas skalas Kronbaha alfu.",
        "Планки погрешностей относятся только к альфе Кронбаха всей шкалы."),
    "Item-deletion estimates have no displayed confidence intervals.": (
        "Novērtējumiem bez attiecīgā apgalvojuma ticamības intervāli nav rādīti.",
        "Для оценок без соответствующего пункта доверительные интервалы не показаны."),
    "Reliability does not establish construct validity.": (
        "Ticamība nepierāda konstrukta validitāti.", "Надёжность не доказывает конструктную "
        "валидность."),
    "One-factor omega uses a Pearson-based factor model; loadings and correlations depend on "
    "assumptions and complete cases.": (
        "Viena faktora omega izmanto faktoru modeli no Pīrsona korelācijām; slodzes un korelācijas "
        "ir atkarīgas no pieņēmumiem un pilnajiem gadījumiem.",
        "Однофакторная омега использует факторную модель по корреляциям Пирсона; нагрузки и "
        "корреляции зависят от допущений и полных случаев."),
    "EFA estimates common-factor structure, while PCA reduces total variance.": (
        "EFA novērtē kopējo faktoru struktūru, bet PCA apkopo kopējo dispersiju komponentēs.",
        "EFA оценивает структуру общих факторов, а PCA сводит общую дисперсию к компонентам."),
    "Retention and rotation decisions remain exploratory.": (
        "Lēmumi par faktoru skaitu un rotāciju ir tikai izpētei.",
        "Решения о числе факторов и вращении остаются поисковыми."),
    "The plotted relationship is not evidence of causality.": (
        "Attēlotā sakarība nepierāda cēloņsakarību.",
        "Показанная связь не доказывает причинность."),
    "Tied Spearman scores may be jittered for display only; estimates use the original "
    "observations.": (
        "Spīrmena korelācijas attēlā vienādas vērtības var būt nobīdītas tikai pārskatāmībai; "
        "novērtējumos izmantoti sākotnējie novērojumi.",
        "На рисунке корреляции Спирмена совпадающие значения могут быть сдвинуты только для "
        "наглядности; в оценках использованы исходные наблюдения."),
    "Correlations are exploratory associations, not causation.": (
        "Korelācijas ir izpētes saistības, nevis cēloņsakarības.",
        "Корреляции — поисковые связи, а не причинность."),
    "Different pairs may have different effective sample sizes.": (
        "Dažādiem pāriem var būt atšķirīgs izlases apjoms.",
        "У разных пар может быть разный размер выборки."),
    "Compare distributions and assumptions before interpreting between-group differences as "
    "effects.": (
        "Pirms grupu atšķirības interpretējat kā efektus, salīdziniet sadalījumus un pārbaudiet "
        "pieņēmumus.",
        "Прежде чем толковать различия групп как эффекты, сравните распределения и проверьте "
        "допущения."),
    "Connected observations belong to the same participants.": (
        "Savienotie novērojumi pieder vieniem un tiem pašiem dalībniekiem.",
        "Соединённые наблюдения принадлежат одним и тем же участникам."),
    "Within-person changes alone do not establish causation.": (
        "Viena cilvēka vērtību izmaiņas pašas par sevi nepierāda cēloņsakarību.",
        "Изменения значений одного человека сами по себе не доказывают причинность."),
    "Sparse expected counts can invalidate asymptotic chi-square approximations; check the "
    "numerical report.": (
        "Ja sagaidāmie biežumi ir mazi, hī kvadrāta tuvinājums var nebūt derīgs; pārbaudiet "
        "skaitlisko ziņojumu.",
        "Если ожидаемые частоты малы, приближение хи-квадрат может быть непригодным; проверьте "
        "числовой отчёт."),
    "Group comparisons depend on design, distributional assumptions and multiple-test correction; "
    "no causation implied.": (
        "Grupu salīdzinājumi ir atkarīgi no pētījuma plāna, pieņēmumiem par sadalījumiem un "
        "daudzkārtējo salīdzinājumu korekcijas; tie nenorāda uz cēloņsakarību.",
        "Сравнения групп зависят от дизайна, допущений о распределениях и поправки на "
        "множественные сравнения; они не указывают на причинность."),
    "Fitted associations and residual diagnostics are in-sample; they do not establish causality "
    "or external accuracy.": (
        "Modeļa saistības un atlikumu diagnostika attiecas uz šo izlasi; tās nepierāda ne "
        "cēloņsakarību, ne precizitāti ārpus tās.",
        "Связи модели и диагностика остатков относятся к этой выборке; они не доказывают ни "
        "причинность, ни точность вне её."),
    "ROC and calibration are in-sample diagnostics, not external validation or a causal claim.": (
        "ROC un kalibrācija ir diagnostika šajā izlasē, nevis ārēja validācija vai cēlonisks "
        "secinājums.",
        "ROC и калибровка — диагностика на этой выборке, а не внешняя валидация и не причинный "
        "вывод."),
    "Adjusted means depend on covariate reference values and the common-slope or interaction "
    "model.": (
        "Koriģētie vidējie ir atkarīgi no kovariātu atsauces vērtībām un no modeļa: ar kopīgiem "
        "slīpumiem vai ar mijiedarbību.",
        "Скорректированные средние зависят от опорных значений ковариат и от модели: с общими "
        "наклонами или с взаимодействием."),
    "Trajectories describe repeated measurements within participants; check sphericity, "
    "missingness and design.": (
        "Līnijas apraksta vienu un to pašu dalībnieku atkārtotus mērījumus; pārbaudiet sfēriskumu, "
        "trūkstošās vērtības un pētījuma plānu.",
        "Линии описывают повторные измерения одних и тех же участников; проверьте сферичность, "
        "пропуски и дизайн."),
    # ------------------------------------------- what a chart writes under its plot
    "Adjusted means refer to the COMPLETE-CASE grand means of all covariates.": (
        "Koriģētie vidējie aprēķināti pie visu kovariātu kopējiem vidējiem PILNAJOS gadījumos.",
        "Скорректированные средние относятся к общим средним всех ковариат по ПОЛНЫМ случаям."),
    "Displayed 95% group CIs are individual, not multiplicity-adjusted.": (
        "Parādītie grupu 95% TI ir individuāli, bez daudzkārtējo salīdzinājumu korekcijas.",
        "Показанные 95% ДИ групп — индивидуальные, без поправки на множественные сравнения."),
    "In the interaction model, group contrasts vary with covariate values.": (
        "Modelī ar mijiedarbību grupu atšķirības ir atkarīgas no kovariātu vērtībām.",
        "В модели с взаимодействием различия групп зависят от значений ковариат."),
    "Inspect overlap before interpreting adjusted values; association is not causality.": (
        "Pirms interpretējat koriģētās vērtības, pārbaudiet, vai grupas pārklājas; saistība nav "
        "cēloņsakarība.",
        "Прежде чем толковать скорректированные значения, проверьте, перекрываются ли группы; "
        "связь — не причинность."),
    "O denotes observed counts; E denotes expected counts under independence.": (
        "O – novērotais biežums; E – sagaidāmais biežums, ja mainīgie ir neatkarīgi.",
        "O — наблюдаемая частота; E — ожидаемая частота при независимости."),
    "Colors reflect frequencies, not effect size or causation.": (
        "Krāsas rāda biežumus, nevis efekta lielumu vai cēloņsakarību.",
        "Цвета показывают частоты, а не размер эффекта или причинность."),
    "Small expected counts can invalidate the asymptotic test.": (
        "Ja sagaidāmie biežumi ir mazi, asimptotiskais tests var nebūt derīgs.",
        "Если ожидаемые частоты малы, асимптотический критерий может быть непригодным."),
    "Each dot represents a complete pair.": (
        "Katrs punkts ir viens pilns pāris.", "Каждая точка — одна полная пара."),
    "The dashed linear trend is descriptive, not causal.": (
        "Pārtrauktā taisne ir aprakstoša, nevis cēloniska.",
        "Пунктирная прямая описательная, а не причинная."),
    "Tied response pairs are slightly jittered for display only.": (
        "Vienādi atbilžu pāri ir nedaudz nobīdīti tikai pārskatāmībai.",
        "Совпадающие пары ответов немного сдвинуты только для наглядности."),
    "The reported ρ is calculated from the original data.": (
        "Norādītais ρ aprēķināts no sākotnējiem datiem.",
        "Указанный ρ рассчитан по исходным данным."),
    "Spearman’s ρ measures monotonic association, not causation.": (
        "Spīrmena ρ mēra monotonu saistību, nevis cēloņsakarību.",
        "ρ Спирмена измеряет монотонную связь, а не причинность."),
    # A figure drawn for a page (D39): what its cells no longer say themselves.
    "Each coefficient rests on {n:n} complete pairs.": (
        "Pilno pāru skaits katram koeficientam: {n}.",
        "Число полных пар для каждого коэффициента: {n}."),
    "Each coefficient rests on {low:n} to {high:n} complete pairs.": (
        "Pilno pāru skaits katram koeficientam: no {low} līdz {high}.",
        "Число полных пар для каждого коэффициента: от {low} до {high}."),
    "In each cell the observed count stands above the count expected under independence.": (
        "Katrā šūnā augšā ir novērotais biežums, bet zem tā – neatkarības gadījumā sagaidāmais.",
        "В каждой ячейке сверху наблюдаемая частота, а под ней — ожидаемая при независимости."),
    "N is the number of complete paired observations in each cell.": (
        "N ir pilno pāru skaits katrā šūnā.", "N — число полных пар в каждой ячейке."),
    "N/A indicates insufficient data or a constant variable.": (
        "N/A nozīmē, ka datu nepietiek vai mainīgais ir konstants.",
        "N/A означает, что данных недостаточно или переменная постоянна."),
    "No significance tests are displayed.": (
        "Nozīmības testi nav rādīti.", "Проверки значимости не показаны."),
    "The colors show associations, not causation.": (
        "Krāsas rāda saistības, nevis cēloņsakarības.",
        "Цвета показывают связи, а не причинность."),
    "Parallel analysis uses simulated independent-normal PCA eigenvalues (95th percentile, {n:n} "
    "replications, fixed seed).": (
        "Paralēlā analīze izmanto simulētu neatkarīgu normālu datu PCA īpašvērtības (95. "
        "procentile, {n} atkārtojumi, fiksēta sākumvērtība).",
        "Параллельный анализ использует собственные значения PCA для смоделированных независимых "
        "нормальных данных (95-й процентиль, {n} повторений, фиксированное зерно)."),
    "Shown loadings reflect the user-selected model; factors are not automatically retained.": (
        "Parādītās slodzes atbilst lietotāja izvēlētajam modelim; faktoru skaits netiek izvēlēts "
        "automātiski.",
        "Показанные нагрузки относятся к выбранной пользователем модели; число факторов не "
        "выбирается автоматически."),
    "PCA is NOT common factor analysis.": (
        "PCA NAV kopējo faktoru analīze.", "PCA — это НЕ анализ общих факторов."),
    "Correlations are Pearson, not polychoric.": (
        "Izmantotas Pīrsona, nevis polihoriskās korelācijas.",
        "Использованы корреляции Пирсона, а не полихорические."),
    "For oblimin, loadings are PATTERN coefficients; the last plot shows correlations between "
    "extracted factors.": (
        "Oblimin rotācijā rādītas SLODŽU matricas vērtības; pēdējā grafikā ir iegūto faktoru "
        "savstarpējās korelācijas.",
        "При вращении облимин показаны значения матрицы НАГРУЗОК; на последнем графике — "
        "корреляции между извлечёнными факторами."),
    "Boxes show median and interquartile range; whiskers use the 1.5 × IQR convention.": (
        "Kastes rāda mediānu un starpkvartiļu amplitūdu; ūsas – pēc 1.5 × IQR likuma.",
        "Ящики показывают медиану и межквартильный размах; усы — по правилу 1.5 × IQR."),
    "Individual points are horizontally jittered only for visibility.": (
        "Atsevišķie punkti ir horizontāli nobīdīti tikai pārskatāmībai.",
        "Отдельные точки сдвинуты по горизонтали только для наглядности."),
    "All calculations use original observations.": (
        "Visos aprēķinos izmantoti sākotnējie novērojumi.",
        "Во всех расчётах использованы исходные наблюдения."),
    "A plot alone does not establish statistical significance or causation.": (
        "Attēls viens pats nepierāda ne statistisko nozīmību, ne cēloņsakarību.",
        "Сам по себе рисунок не доказывает ни статистическую значимость, ни причинность."),
    "ROC AUC, score distributions and calibration use the SAME observations that fitted the "
    "model.": (
        "ROC AUC, prognožu sadalījumi un kalibrācija aprēķināti no TIEM PAŠIEM novērojumiem, no "
        "kuriem iegūts modelis.",
        "ROC AUC, распределения прогнозов и калибровка рассчитаны по ТЕМ ЖЕ наблюдениям, по "
        "которым получена модель."),
    "They may be optimistic; there is no cross-validation or external test set.": (
        "Tie var būt pārāk optimistiski; šķērsvalidācijas vai ārējas testa izlases nav.",
        "Они могут быть завышены; перекрёстной проверки или внешней тестовой выборки нет."),
    "No classification threshold or causal claim is implied.": (
        "Tie nenorāda ne klasifikācijas slieksni, ne cēloņsakarību.",
        "Они не задают порог классификации и не указывают на причинность."),
    "Complete-case N = {n:n}; standardized McDonald’s ω = {omega:v}.": (
        "Pilno gadījumu N = {n}; standartizētā Makdonalda ω = {omega}.",
        "N полных случаев = {n}; стандартизованная ω Макдональда = {omega}."),
    "Item–rest correlations exclude the item itself.": (
        "Korelācijā ar pārējiem apgalvojumiem pats apgalvojums nav ieskaitīts.",
        "Корреляция пункта с остальными не включает сам пункт."),
    "Pearson factor loadings are descriptive; reverse coding must be confirmed from the scale "
    "manual.": (
        "Faktoru slodzes no Pīrsona korelācijām ir aprakstošas; apgrieztais kodējums jāapstiprina "
        "pēc skalas rokasgrāmatas.",
        "Факторные нагрузки по корреляциям Пирсона описательные; обратное кодирование нужно "
        "подтвердить по руководству к шкале."),
    "The figure does not prove scale validity.": (
        "Attēls nepierāda skalas validitāti.", "Рисунок не доказывает валидность шкалы."),
    "Bootstrap percentile 95% CI [{low:n}, {high:n}] based on {ok:n}/{all:n} valid refits.": (
        "Butstrapa procentiļu 95% TI [{low}, {high}], derīgi atkārtotie novērtējumi: {ok}/{all}.",
        "Процентильный бутстреп-95% ДИ [{low}, {high}], пригодных повторных оценок: {ok}/{all}."),
    "Boxes display medians and interquartile ranges.": (
        "Kastes rāda mediānas un starpkvartiļu amplitūdas.",
        "Ящики показывают медианы и межквартильные размахи."),
    "Points are individual observations with display-only horizontal jitter.": (
        "Punkti ir atsevišķi novērojumi; horizontālā nobīde ir tikai pārskatāmībai.",
        "Точки — отдельные наблюдения; горизонтальный сдвиг сделан только для наглядности."),
    "The figure does not identify significant pairs or imply causality.": (
        "Attēls nenorāda ne pārus ar nozīmīgu atšķirību, ne cēloņsakarību.",
        "Рисунок не указывает ни на пары со значимым различием, ни на причинность."),
    "Each pair is the same participant.": (
        "Katrs pāris ir viens un tas pats dalībnieks.", "Каждая пара — один и тот же участник."),
    "Connecting lines show individual changes when N ≤ {n:n}.": (
        "Savienojošās līnijas rāda atsevišķu dalībnieku izmaiņas, ja N ≤ {n}.",
        "Соединяющие линии показывают изменения отдельных участников, если N ≤ {n}."),
    "Jitter is visual only; all statistics use the original measurements.": (
        "Nobīde ir tikai attēlā; visi rādītāji aprēķināti no sākotnējiem mērījumiem.",
        "Сдвиг есть только на рисунке; все показатели рассчитаны по исходным измерениям."),
    "The plot does not imply causation.": (
        "Attēls nenorāda uz cēloņsakarību.", "Рисунок не указывает на причинность."),
    "Diagonal in the first plot indicates perfect predictions; the second plot helps inspect "
    "variance and nonlinearity.": (
        "Pirmajā grafikā diagonāle atbilst precīzai prognozei; otrais grafiks palīdz pārbaudīt "
        "dispersiju un nelinearitāti.",
        "На первом графике диагональ соответствует точному прогнозу; второй график помогает "
        "проверить дисперсию и нелинейность."),
    "The third plot shows residual departures from normality.": (
        "Trešais grafiks rāda atlikumu novirzes no normālā sadalījuma.",
        "Третий график показывает отклонения остатков от нормального распределения."),
    "Diagnostics do not establish causality or independence.": (
        "Diagnostika nepierāda ne cēloņsakarību, ne neatkarību.",
        "Диагностика не доказывает ни причинность, ни независимость."),
    "Lines connect scores from the same person.": (
        "Līnijas savieno viena cilvēka vērtības.", "Линии соединяют значения одного человека."),
    "Means are descriptive, not corrected within-person confidence intervals.": (
        "Vidējie ir aprakstoši; tie nav koriģēti ticamības intervāli viena cilvēka vērtībām.",
        "Средние описательные; это не скорректированные доверительные интервалы для значений "
        "одного человека."),
    "The first–last distribution is not a model assumption test.": (
        "Pirmā un pēdējā mērījuma starpību sadalījums nav modeļa pieņēmumu tests.",
        "Распределение разностей первого и последнего измерения — не проверка допущений модели."),
    "Neither this plot nor a significant test demonstrates causality.": (
        "Ne šis attēls, ne nozīmīgs testa rezultāts nepierāda cēloņsakarību.",
        "Ни этот рисунок, ни значимый результат критерия не доказывают причинность."),
    "Error bars indicate the 95% CI for the full scale only.": (
        "Kļūdu stabiņi rāda 95% TI tikai visai skalai.",
        "Планки погрешностей показывают 95% ДИ только для всей шкалы."),
    "Dashed lines mark common .70 and .90 heuristics, not validity cutoffs.": (
        "Pārtrauktās līnijas rāda ierastos orientierus .70 un .90, nevis validitātes robežas.",
        "Пунктирные линии показывают обычные ориентиры .70 и .90, а не границы валидности."),
    "Boxplots show medians, IQR, whiskers and outliers.": (
        "Kastes diagrammas rāda mediānas, IQR, ūsas un izlēcējus.",
        "Ящичковые диаграммы показывают медианы, IQR, усы и выбросы."),
    "Q–Q compares the outcome (or group-mean-centered residuals) with a normal distribution.": (
        "Q–Q grafiks salīdzina mainīgo (vai novirzes no grupu vidējiem) ar normālo sadalījumu.",
        "График Q–Q сравнивает переменную (или отклонения от групповых средних) с нормальным "
        "распределением."),
    "These diagnostics do not validate a statistical model by themselves.": (
        "Šī diagnostika pati par sevi neapstiprina statistisko modeli.",
        "Сама по себе эта диагностика не подтверждает статистическую модель."),
    # ------------------------------ a Chart Studio view in words, and its warnings
    "Histogram of {name} (N = {n:n}); {k:n} bins of width {w:n}.": (
        "Histogramma: {name} (N = {n}); intervālu skaits: {k}, platums: {w}.",
        "Гистограмма: {name} (N = {n}); число интервалов: {k}, ширина: {w}."),
    "Frequency polygon of {name} (N = {n:n}); {k:n} bins of width {w:n}.": (
        "Biežumu poligons: {name} (N = {n}); intervālu skaits: {k}, platums: {w}.",
        "Полигон частот: {name} (N = {n}); число интервалов: {k}, ширина: {w}."),
    "Overlaid histograms of {name} for each level of {group}: {sizes:sizes}; {k:n} bins of width "
    "{w:n}.": (
        "Vienā attēlā {name} histogrammas katrai grupai ({group}): {sizes}; intervālu skaits: {k}, "
        "platums: {w}.",
        "На одном рисунке гистограммы {name} для каждой группы ({group}): {sizes}; число "
        "интервалов: {k}, ширина: {w}."),
    "Overlaid frequency polygons of {name} for each level of {group}: {sizes:sizes}; {k:n} bins of "
    "width {w:n}.": (
        "Vienā attēlā {name} biežumu poligoni katrai grupai ({group}): {sizes}; intervālu skaits: "
        "{k}, platums: {w}.",
        "На одном рисунке полигоны частот {name} для каждой группы ({group}): {sizes}; число "
        "интервалов: {k}, ширина: {w}."),
    "Overlaid histograms of {n:n} variables on one axis: {sizes:sizes}; {k:n} bins of width "
    "{w:n}.": (
        "Histogrammas uz vienas ass (mainīgo skaits: {n}): {sizes}; intervālu skaits: {k}, "
        "platums: {w}.",
        "Гистограммы на одной оси (число переменных: {n}): {sizes}; число интервалов: {k}, "
        "ширина: {w}."),
    "Overlaid frequency polygons of {n:n} variables on one axis: {sizes:sizes}; {k:n} bins of "
    "width {w:n}.": (
        "Biežumu poligoni uz vienas ass (mainīgo skaits: {n}): {sizes}; intervālu skaits: {k}, "
        "platums: {w}.",
        "Полигоны частот на одной оси (число переменных: {n}): {sizes}; число интервалов: {k}, "
        "ширина: {w}."),
    "A sequence of {n:n} figures, one {plot:plot} per variable: {names:names}.": (
        "Attēlu virkne, skaits: {n}; katram mainīgajam viena {plot}: {names}.",
        "Ряд рисунков, число: {n}; для каждой переменной одна {plot}: {names}."),
    "A sequence of {n:n} figures, one {plot:plot} per variable: {names:names}, each split by "
    "{group}.": (
        "Attēlu virkne, skaits: {n}; katram mainīgajam viena {plot}, sadalīta grupās ({group}): "
        "{names}.",
        "Ряд рисунков, число: {n}; для каждой переменной одна {plot}, разделённая по группам "
        "({group}): {names}."),
    "Figure {i:n} of {n:n}: {plot:plot} of {name} (N = {k:n}).": (
        "{i}. attēls no {n}: {plot}, {name} (N = {k}).",
        "Рисунок {i} из {n}: {plot}, {name} (N = {k})."),
    "Figure {i:n} of {n:n}: {plot:plot} of {name} for each level of {group}: {sizes:sizes}.": (
        "{i}. attēls no {n}: {plot}, {name} katrai grupai ({group}): {sizes}.",
        "Рисунок {i} из {n}: {plot}, {name} для каждой группы ({group}): {sizes}."),
    "{plots:Plots} in {n:n} panels, one per variable: {sizes:sizes}.": (
        "{plots} (paneļu skaits: {n}), katram mainīgajam savs panelis: {sizes}.",
        "{plots} (число панелей: {n}), своя панель для каждой переменной: {sizes}."),
    "{plots:Plots} in {n:n} panels, one per variable: {sizes:sizes}; each panel split by "
    "{group}.": (
        "{plots} (paneļu skaits: {n}), katram mainīgajam savs panelis: {sizes}; katrs panelis "
        "sadalīts grupās ({group}).",
        "{plots} (число панелей: {n}), своя панель для каждой переменной: {sizes}; каждая панель "
        "разделена по группам ({group})."),
    "{plots:Plots} of {name} for each level of {group}: {sizes:sizes}.": (
        "{plots}: {name} katrai grupai ({group}): {sizes}.",
        "{plots}: {name} для каждой группы ({group}): {sizes}."),
    "{plots:Plots} of {n:n} variables on one axis, each split by {group} ({levels:names}): "
    "{names:names}.": (
        "{plots} uz vienas ass (mainīgo skaits: {n}), katrs mainīgais sadalīts grupās {group} "
        "({levels}): {names}.",
        "{plots} на одной оси (число переменных: {n}), каждая переменная разделена по группам "
        "{group} ({levels}): {names}."),
    "{plots:Plot} of {name} (N = {n:n}).": ("{plots}: {name} (N = {n}).", "{plots}: {name} (N = {n})."),
    "{plots:Plots} of {n:n} variables on one axis: {sizes:sizes}.": (
        "{plots} uz vienas ass (mainīgo skaits: {n}): {sizes}.",
        "{plots} на одной оси (число переменных: {n}): {sizes}."),
    "Scatterplot of {y} (vertical axis) against {x} (horizontal axis) for {n:n} complete pairs.": (
        "Izkliedes diagramma: {y} (vertikālā ass) un {x} (horizontālā ass), pilno pāru skaits: {n}.",
        "Диаграмма рассеяния: {y} (вертикальная ось) и {x} (горизонтальная ось), число полных пар: "
        "{n}."),
    "Scatterplot of {y} (vertical axis) against {x} (horizontal axis) for {n:n} complete pairs, "
    "coloured and shaped by {group}.": (
        "Izkliedes diagramma: {y} (vertikālā ass) un {x} (horizontālā ass), pilno pāru skaits: "
        "{n}; krāsa un forma rāda grupu ({group}).",
        "Диаграмма рассеяния: {y} (вертикальная ось) и {x} (горизонтальная ось), число полных пар: "
        "{n}; цвет и форма показывают группу ({group})."),
    "Correlation heatmap of {n:n} variables ({names:names}) showing {method:coefficient} for each "
    "pair; pairwise-complete N = {k:n} for every pair.": (
        "Korelāciju siltumkarte (mainīgo skaits: {n}): {names}; katram pārim {method}; pilno pāru "
        "skaits N = {k} visiem pāriem.",
        "Тепловая карта корреляций (число переменных: {n}): {names}; для каждой пары {method}; "
        "число полных пар N = {k} для всех пар."),
    "Correlation heatmap of {n:n} variables ({names:names}) showing {method:coefficient} for each "
    "pair; pairwise-complete N from {a:n} to {b:n}, stated per cell.": (
        "Korelāciju siltumkarte (mainīgo skaits: {n}): {names}; katram pārim {method}; pilno pāru "
        "skaits N ir no {a} līdz {b}, tas dots katrā šūnā.",
        "Тепловая карта корреляций (число переменных: {n}): {names}; для каждой пары {method}; "
        "число полных пар N от {a} до {b}, оно указано в каждой ячейке."),
    "Correlation heatmap of {n:n} variables ({names:names}) showing {method:coefficient} for each "
    "pair; pairwise N not supplied.": (
        "Korelāciju siltumkarte (mainīgo skaits: {n}): {names}; katram pārim {method}; pāru skaits "
        "N nav dots.",
        "Тепловая карта корреляций (число переменных: {n}): {names}; для каждой пары {method}; "
        "число пар N не указано."),
    "Coefficients range from {low:n} to {high:n}.": (
        "Koeficienti ir no {low} līdz {high}.", "Коэффициенты от {low} до {high}."),
    "Normal Q–Q plot of {name} (N = {n:n}).": (
        "Normālais Q–Q grafiks: {name} (N = {n}).", "Нормальный график Q–Q: {name} (N = {n})."),
    "Normal Q–Q plots in {n:n} panels, one per variable: {sizes:sizes}.": (
        "Normālie Q–Q grafiki (paneļu skaits: {n}), katram mainīgajam savs panelis: {sizes}.",
        "Нормальные графики Q–Q (число панелей: {n}), своя панель для каждой переменной: "
        "{sizes}."),
    "Normal Q–Q plots in {n:n} panels, one per level of {group}: {sizes:sizes}.": (
        "Normālie Q–Q grafiki (paneļu skaits: {n}), katrai grupai ({group}) savs panelis: {sizes}.",
        "Нормальные графики Q–Q (число панелей: {n}), своя панель для каждой группы ({group}): "
        "{sizes}."),
    "Line chart of the mean of {y} at each of {n:n} ordered values of {x}.": (
        "Līniju diagramma: {y} vidējais katrai {x} vērtībai pēc kārtas, vērtību skaits: {n}.",
        "Линейный график: среднее {y} при каждом значении {x} по порядку, число значений: {n}."),
    "Line chart of the mean of {y} at each of {n:n} ordered values of {x} (order: "
    "{order:names}).": (
        "Līniju diagramma: {y} vidējais katrai {x} vērtībai pēc kārtas, vērtību skaits: {n} "
        "(secība: {order}).",
        "Линейный график: среднее {y} при каждом значении {x} по порядку, число значений: {n} "
        "(порядок: {order})."),
    "Line chart of the mean of {y} at each of {n:n} ordered values of {x}, one line per level of "
    "{group} ({levels:names}).": (
        "Līniju diagramma: {y} vidējais katrai {x} vērtībai pēc kārtas, vērtību skaits: {n}; "
        "katrai grupai ({group}) sava līnija: {levels}.",
        "Линейный график: среднее {y} при каждом значении {x} по порядку, число значений: {n}; у "
        "каждой группы ({group}) своя линия: {levels}."),
    "Line chart of the mean of {y} at each of {n:n} ordered values of {x}, one line per level of "
    "{group} ({levels:names}) (order: {order:names}).": (
        "Līniju diagramma: {y} vidējais katrai {x} vērtībai pēc kārtas, vērtību skaits: {n} "
        "(secība: {order}); katrai grupai ({group}) sava līnija: {levels}.",
        "Линейный график: среднее {y} при каждом значении {x} по порядку, число значений: {n} "
        "(порядок: {order}); у каждой группы ({group}) своя линия: {levels}."),
    "Line chart of the means of {k:n} variables ({names:names}) at each of {n:n} ordered values of "
    "{x}.": (
        "Līniju diagramma: mainīgo ({names}) vidējie katrai {x} vērtībai pēc kārtas; mainīgo "
        "skaits: {k}, vērtību skaits: {n}.",
        "Линейный график: средние переменных ({names}) при каждом значении {x} по порядку; число "
        "переменных: {k}, число значений: {n}."),
    "Line chart of the means of {k:n} variables ({names:names}) at each of {n:n} ordered values of "
    "{x} (order: {order:names}).": (
        "Līniju diagramma: mainīgo ({names}) vidējie katrai {x} vērtībai pēc kārtas; mainīgo "
        "skaits: {k}, vērtību skaits: {n} (secība: {order}).",
        "Линейный график: средние переменных ({names}) при каждом значении {x} по порядку; число "
        "переменных: {k}, число значений: {n} (порядок: {order})."),
    "Small multiples: one histogram of {name} per level of {group} ({sizes:sizes}), with shared "
    "axes.": (
        "Atsevišķi paneļi ar kopīgām asīm: {name} histogramma katrai grupai ({group}): {sizes}.",
        "Отдельные панели с общими осями: гистограмма {name} для каждой группы ({group}): {sizes}."),
    "Small multiples: boxplots of {names:names} in one panel per level of {group} "
    "({levels:names}), with a shared value axis.": (
        "Atsevišķi paneļi ar kopīgu vērtību asi: kastes diagrammas ({names}) katrai grupai "
        "({group}): {levels}.",
        "Отдельные панели с общей осью значений: ящичковые диаграммы ({names}) для каждой группы "
        "({group}): {levels}."),
    "Values are shown as z-scores (each variable centred and scaled), not on the raw scale.": (
        "Vērtības rādītas kā z vērtības (katrs mainīgais centrēts un standartizēts), nevis "
        "sākotnējā skalā.",
        "Значения показаны как z-оценки (каждая переменная центрирована и нормирована), а не в "
        "исходной шкале."),
    "Standardized display: values shown as z-scores (each variable centred and scaled); not the "
    "raw scale.": (
        "Standartizēts attēlojums: vērtības rādītas kā z vērtības (katrs mainīgais centrēts un "
        "standartizēts), nevis sākotnējā skalā.",
        "Стандартизованный вид: значения показаны как z-оценки (каждая переменная центрирована и "
        "нормирована), а не в исходной шкале."),
    "Each variable is centred at its mean and divided by its standard deviation over all of its "
    "non-missing values.": (
        "No katra mainīgā vērtībām atņemts tā vidējais, un starpība dalīta ar tā standartnovirzi; "
        "abi aprēķināti no visām esošajām vērtībām.",
        "Из значений каждой переменной вычтено её среднее, и разность разделена на её стандартное "
        "отклонение; оба рассчитаны по всем имеющимся значениям."),
    "Standardization does not change correlation coefficients; the heatmap ignores it.": (
        "Standartizācija korelācijas koeficientus nemaina; siltumkartē tā nav ņemta vērā.",
        "Стандартизация не меняет коэффициенты корреляции; тепловая карта её не учитывает."),
    "{a} (range {a_low:n}–{a_high:n}) and {b} (range {b_low:n}–{b_high:n}) differ markedly in range "
    "(more than {k:n} times); the variables are not comparable on one axis; consider panels or an "
    "explicit standardization.": (
        "Mainīgajiem {a} (diapazons {a_low}–{a_high}) un {b} (diapazons {b_low}–{b_high}) ir ļoti "
        "atšķirīgs diapazons (vairāk nekā {k} reizes); uz vienas ass tos nevar salīdzināt; "
        "apsveriet paneļus vai standartizāciju.",
        "У переменных {a} (диапазон {a_low}–{a_high}) и {b} (диапазон {b_low}–{b_high}) сильно "
        "различается диапазон (более чем в {k} раза); на одной оси их нельзя сравнить; рассмотрите "
        "панели или стандартизацию."),
    "The variables have different declared units ({units:own}); they are not comparable on one "
    "axis; consider panels.": (
        "Mainīgajiem norādītas dažādas mērvienības ({units}); uz vienas ass tos nevar salīdzināt; "
        "apsveriet paneļus.",
        "У переменных указаны разные единицы измерения ({units}); на одной оси их нельзя сравнить; "
        "рассмотрите панели."),
    "{n:n} of {rows:n} rows lack {x} or {y} and are left out; the scatterplot shows {k:n} complete "
    "pairs.": (
        "Rindas, kurās nav {x} vai {y}, ir izlaistas: {n} no {rows}; izkliedes diagrammā pilno pāru "
        "skaits ir {k}.",
        "Строки, где нет {x} или {y}, пропущены: {n} из {rows}; на диаграмме рассеяния число полных "
        "пар — {k}."),
    "{n:n} of {rows:n} rows lack {x:names}, {y} or {group} and are left out; the scatterplot shows "
    "{k:n} complete pairs.": (
        "Rindas, kurās nav {x}, {y} vai {group}, ir izlaistas: {n} no {rows}; izkliedes diagrammā "
        "pilno pāru skaits ir {k}.",
        "Строки, где нет {x}, {y} или {group}, пропущены: {n} из {rows}; на диаграмме рассеяния "
        "число полных пар — {k}."),
    "The line for {y} uses {n:n} of {rows:n} rows; rows lacking {names:names} are left out.": (
        "Līnijai {y} izmantotas rindas: {n} no {rows}; rindas, kurās trūkst kāda no šiem "
        "mainīgajiem, ir izlaistas: {names}.",
        "Для линии {y} взято строк: {n} из {rows}; строки, где нет хотя бы одной из этих "
        "переменных, пропущены: {names}."),
    "The line for {y} uses {n:n} of {rows:n} rows; rows lacking {names:names} or {group} are left "
    "out.": (
        "Līnijai {y} izmantotas rindas: {n} no {rows}; rindas, kurās trūkst kāda no šiem "
        "mainīgajiem, ir izlaistas: {names}, {group}.",
        "Для линии {y} взято строк: {n} из {rows}; строки, где нет хотя бы одной из этих "
        "переменных, пропущены: {names}, {group}."),
    "Missing values left out (available cases): {parts:parts}.": (
        "Trūkstošās vērtības ir izlaistas (pieejamie gadījumi): {parts}.",
        "Пропущенные значения не взяты (доступные случаи): {parts}."),
    "{n:n} of {rows:n} rows have no {group} value and are left out of the grouped display.": (
        "Rindas bez {group} vērtības attēlā pa grupām ir izlaistas: {n} no {rows}.",
        "Строки без значения {group} на рисунке по группам пропущены: {n} из {rows}."),
    "The single-axis layout does not split by {group}; choose the by-group layout to compare its "
    "groups.": (
        "Izkārtojumā uz vienas ass dalījuma pa grupām ({group}) nav; lai grupas salīdzinātu, "
        "izvēlieties izkārtojumu pa grupām.",
        "В расположении на одной оси нет деления по группам ({group}); чтобы сравнить группы, "
        "выберите расположение по группам."),
    "Small groups of {group}: {sizes:sizes}.": (
        "Mazas grupas ({group}): {sizes}.", "Малые группы ({group}): {sizes}."),
    "Summaries of fewer than {n:n} observations are unstable; consider showing the individual "
    "points.": (
        "Ja novērojumu ir mazāk par {n}, kopsavilkuma rādītāji ir nestabili; apsveriet iespēju "
        "rādīt atsevišķos punktus.",
        "Если наблюдений меньше {n}, сводные показатели неустойчивы; рассмотрите возможность "
        "показать отдельные точки."),
    "No complete observations for {group} = {levels:names}; those boxes, lines or panels stay "
    "empty.": (
        "Nav pilnu novērojumu, kad {group} = {levels}; šīs kastes, līnijas vai paneļi paliek tukši.",
        "Нет полных наблюдений при {group} = {levels}; эти ящики, линии или панели остаются "
        "пустыми."),
    "No density curve for {name}: fewer than {n:n} observations (n = {k:n}).": (
        "Blīvuma līknes nav ({name}): novērojumu ir mazāk par {n} (n = {k}).",
        "Нет кривой плотности ({name}): наблюдений меньше {n} (n = {k})."),
    "No density curve for {name}: all of its values are equal.": (
        "Blīvuma līknes nav ({name}): visas vērtības ir vienādas.",
        "Нет кривой плотности ({name}): все значения одинаковы."),
    "No violin for {name}: fewer than {n:n} observations (n = {k:n}); its median and quartiles are "
    "shown.": (
        "Vijoles nav ({name}): novērojumu ir mazāk par {n} (n = {k}); rādīta mediāna un kvartiles.",
        "Нет «скрипки» ({name}): наблюдений меньше {n} (n = {k}); показаны медиана и квартили."),
    "No violin for {name}: all of its values are equal; its median and quartiles are shown.": (
        "Vijoles nav ({name}): visas vērtības ir vienādas; rādīta mediāna un kvartiles.",
        "Нет «скрипки» ({name}): все значения одинаковы; показаны медиана и квартили."),
    "No Q–Q plot for {name}: fewer than {n:n} observations (n = {k:n}).": (
        "Q–Q grafika nav ({name}): novērojumu ir mazāk par {n} (n = {k}).",
        "Нет графика Q–Q ({name}): наблюдений меньше {n} (n = {k})."),
    "No {line:trend}: fewer than {n:n} complete pairs (n = {k:n}).": (
        "{line}: nav, jo pilno pāru ir mazāk par {n} (n = {k}).",
        "{line}: нет, так как полных пар меньше {n} (n = {k})."),
    "No {line:trend}: {x} has no variation.": (
        "{line}: nav, jo {x} vērtības neatšķiras.", "{line}: нет, так как значения {x} не различаются."),
    "Pairwise-complete N varies from {a:n} to {b:n}; each cell states its N.": (
        "Pilno pāru skaits N ir no {a} līdz {b}; katrā šūnā dots savs N.",
        "Число полных пар N от {a} до {b}; в каждой ячейке указано своё N."),
    "No coefficient for {pairs:pairs}: not available in the supplied matrix; shown as N/A.": (
        "Koeficienta nav ({pairs}): dotajā matricā tā nav; rādīts N/A.",
        "Нет коэффициента ({pairs}): его нет в данной матрице; показано N/A."),
    "No coefficient for {pairs:pairs}: fewer than {n:n} complete pairs or a variable without "
    "variation; shown as N/A.": (
        "Koeficienta nav ({pairs}): pilno pāru ir mazāk par {n} vai kāda mainīgā vērtības "
        "neatšķiras; rādīts N/A.",
        "Нет коэффициента ({pairs}): полных пар меньше {n} или значения одной из переменных не "
        "различаются; показано N/A."),
}

# What a cell of a table can hold besides numbers and the researcher's names.
CELLS: dict[str, tuple[str, str]] = {
    "Component {i:n}": ("{i}. komponente", "Компонента {i}"),
    "Intercept": ("Konstante", "Константа"),
    "Constant": ("Konstante", "Константа"),
    "Hedges’ g (pooled-SD)": ("Hedžesa g (apvienotā SD)", "g Хеджеса (объединённое SD)"),
    "Rank-biserial r": ("Rangu biseriālais r", "Рангово-бисериальный r"),
    "a group with fewer than 5 values: exploratory": (
        "grupā ir mazāk par 5 vērtībām: tikai izpētei",
        "в группе меньше 5 значений: только для поиска"),
    "{used:n} of {possible:n}": ("{used} no {possible}", "{used} из {possible}"),
    "{factor} = {level} (vs {reference})": (
        "{factor} = {level} (pret {reference})", "{factor} = {level} (относительно {reference})"),
    "C({factor}, reference {reference})": (
        "C({factor}, atsauce {reference})", "C({factor}, опорная {reference})"),
    "{name} (mean {value:n})": ("{name} (vidējais {value})", "{name} (среднее {value})"),
    "{name} (with its products)": ("{name} (ar tā reizinājumiem)", "{name} (с его произведениями)"),
    "“{name:own}”": ("“{name}”", "«{name}»"),         # a category in the table of McNemar (D55)
}

CELLS |= model_phrases.CELLS

# Why a cell holds no number (never read in the first column, where "Not
# applicable" is an answer in the researcher's data).
STATUS: dict[str, tuple[str, str]] = {
    "Calculation failed": ("Neizdevās aprēķināt", "Не удалось рассчитать"),
    "Unavailable": ("Nav pieejams", "Недоступно"),
    "Not applicable": ("Nav piemērojams", "Неприменимо"),
    "Not calculated": ("Nav aprēķināts", "Не рассчитано"),
    "Not captured": ("Nav iegūts", "Не получено"),
    "not defined": ("nav definēts", "не определено"),
}

# Words of the engine in one column. A group the researcher called "No" or
# "small" is never in these columns.
COLUMNS: dict[str, dict[str, tuple[str, str]]] = {
    "Sig.": {"Yes": ("Jā", "Да"), "No": ("Nē", "Нет")},
    "Answer": {"Total": ("Kopā", "Всего"),
               "Nothing selected": ("Nekas nav izvēlēts", "Ничего не выбрано"),
               "Respondents, n": ("Respondenti, n", "Респонденты, n")},
    "Respondents": {
        "Rows in the data": ("Rindas datos", "Строк в данных"),
        "Not asked": ("Nav jautāts", "Вопрос не задавали"),
        "Asked": ("Jautāts", "Вопрос задали"),
        "No answer": ("Nav atbildes", "Нет ответа"),
        "Incomplete answer, left out": (
            "Nepilnīga atbilde, izlaista", "Неполный ответ, исключён"),
        "Answered the question": ("Atbildēja uz jautājumu", "Ответили на вопрос"),
        "of these, nothing selected": ("no tiem neko neizvēlējās", "из них ничего не выбрали"),
        "of these, at least one answer": (
            "no tiem izvēlējās vismaz vienu atbildi", "из них выбрали хотя бы один ответ")},
    "Magnitude": {
        "negligible": ("niecīga", "пренебрежимо малая"), "small": ("vāja", "слабая"),
        "moderate": ("mērena", "умеренная"), "large": ("cieša", "сильная")},
    "Kind": {"factor": ("faktors", "фактор"), "product": ("reizinājums", "произведение")},
    "Flags": {
        "possibly reverse-keyed, not recoded": (
            "iespējams, apgriezts, nav pārkodēts", "возможно, обратный, не перекодирован"),
        "listed as reverse-keyed, appears not recoded": (
            "norādīts kā apgriezts, šķiet, nav pārkodēts",
            "указан как обратный, похоже, не перекодирован"),
        "floor effect": ("grīdas efekts", "эффект пола"),
        "ceiling effect": ("griestu efekts", "эффект потолка"),
        "values outside the stated codes": (
            "vērtības ārpus norādītajiem kodiem", "значения вне указанных кодов")},
}

# Lists of words a field of a sentence can hold: (English, LV, RU).
WORDS: dict[str, tuple[tuple[str, str, str], ...]] = {
    "scale": (("nominal", "nominālā skala", "номинальная шкала"),
              ("ordinal", "ordinālā skala", "порядковая шкала")),
    "alpha": (
        ("Negative; check item coding and covariances",
         "negatīva; pārbaudiet apgalvojumu kodējumu un kovariācijas",
         "отрицательная; проверьте кодирование пунктов и ковариации"),
        ("Low", "zema", "низкая"), ("Questionable", "apšaubāma", "сомнительная"),
        ("Often acceptable", "bieži uzskatāma par pietiekamu", "часто считается приемлемой"),
        ("Good", "laba", "хорошая"),
        ("Very high / excellent", "ļoti augsta / teicama", "очень высокая / отличная"),
        ("Very high; check possible item redundancy",
         "ļoti augsta; pārbaudiet, vai apgalvojumi neatkārto cits citu",
         "очень высокая; проверьте, не повторяют ли пункты друг друга")),
    "status": (("Not applicable", "nav piemērojams", "неприменимо"),
               ("Not calculated", "nav aprēķināts", "не рассчитано"),
               ("Unavailable", "nav pieejams", "недоступно"),
               ("Calculation failed", "neizdevās aprēķināt", "не удалось рассчитать"),
               ("Not captured", "nav iegūts", "не получено")),
    "bound": (("given", "norādīts", "указан"), ("observed", "novērots", "наблюдался")),
    "p_head": (("p (Holm)", "p (Holma korekcija)", "p (поправка Холма)"),
               ("p (BH)", "p (Benjamini–Hohberga korekcija)", "p (поправка Бенджамини–Хохберга)"),
               ("p (Bonferroni)", "p (Bonferroni korekcija)", "p (поправка Бонферрони)")),
    "rotation": (("none", "nav", "нет"), ("varimax", "Varimax", "варимакс"),
                 ("oblimin", "Oblimin", "облимин")),
    "correlation": (("Pearson", "Pīrsona", "Пирсона"), ("Spearman", "Spīrmena", "Спирмена"),
                    ("Kendall", "Kendala", "Кендалла")),
    "bandwidth": (("Scott", "Skota", "Скотта"), ("Silverman", "Silvermena", "Сильвермана")),
    "direction": (("positive", "pozitīva", "положительной"),
                  ("negative", "negatīva", "отрицательной"),
                  ("approximately zero", "aptuveni nulle", "примерно нулевой")),
    "symbol": (("r", "r", "r"), ("ρ", "ρ", "ρ"), ("τ", "τ", "τ")),
    "coefficient": (("Pearson’s r", "Pīrsona r", "r Пирсона"),
                    ("Spearman’s ρ", "Spīrmena ρ", "ρ Спирмена"),
                    ("Pearson r", "Pīrsona r", "r Пирсона"),
                    ("Spearman ρ", "Spīrmena ρ", "ρ Спирмена"),
                    ("Kendall’s τ-b", "Kendala τ-b", "τ-b Кендалла"),
                    ("Kendall τ-b", "Kendala τ-b", "τ-b Кендалла")),
    "adjustment": (
        ("Holm (1979) step-down; familywise error rate",
         "Holma (1979) metode; ierobežo kļūdas risku visai saimei",
         "метод Холма (1979); ограничивает риск ошибки для всего семейства"),
        ("Benjamini–Hochberg (1995) step-up; false discovery rate",
         "Benjamini–Hohberga (1995) metode; ierobežo kļūdaino atradņu daļu",
         "метод Бенджамини–Хохберга (1995); ограничивает долю ложных находок"),
        ("Bonferroni; familywise error rate",
         "Bonferroni metode; ierobežo kļūdas risku visai saimei",
         "метод Бонферрони; ограничивает риск ошибки для всего семейства"),
        ("No adjustment (raw p-values only)", "nav (tikai nekoriģētās p vērtības)",
         "нет (только нескорректированные p-значения)")),
    "mwu": (("asymptotic", "asimptotisks", "асимптотический"), ("exact", "eksakts", "точный")),
    "posthoc": (("Tukey HSD / Tukey–Kramer", "Tjūkija HSD / Tjūkija–Krāmera",
                 "HSD Тьюки / Тьюки–Крамера"),
                ("Games–Howell", "Games–Howell", "Games–Howell"),
                ("Dunn–Holm", "Danna tests ar Holma korekciju", "критерий Данна с поправкой Холма")),
    "omnibus": (("welch", "Velča ANOVA", "ANOVA Уэлча"),
                ("anova", "vienfaktora ANOVA", "однофакторный ANOVA"),
                ("kruskal", "Kraskela–Volisa tests", "критерий Краскела–Уоллиса")),
    "change": (("increase", "pieaugums", "увеличение"), ("decrease", "samazinājums", "уменьшение")),
    "rank": (("higher", "augstākām", "высоким"), ("lower", "zemākām", "низким")),
    "reference": (("first", "pirmā kategorija", "первая категория"),
                  ("last", "pēdējā kategorija", "последняя категория"),
                  ("most_frequent", "biežākā kategorija", "самая частая категория"),
                  ("named by the researcher", "norādījis pētnieks", "указана исследователем")),
    "plot": (("boxplot", "kastes diagramma", "ящичковая диаграмма"),
             ("violin plot", "vijoles diagramma", "скрипичная диаграмма")),
    "Plot": (("Boxplot", "Kastes diagramma", "Ящичковая диаграмма"),
             ("Violin plot", "Vijoles diagramma", "Скрипичная диаграмма")),
    "Plots": (("Boxplots", "Kastes diagrammas", "Ящичковые диаграммы"),
              ("Violin plots", "Vijoles diagrammas", "Скрипичные диаграммы")),
    "trend": (("OLS trend line", "OLS tendences taisne", "Линия тренда OLS"),
              ("LOWESS curve", "LOWESS līkne", "Кривая LOWESS")),
    "effect": (("Hedges’ g (pooled-SD)", "Hedžesa g (apvienotā SD)", "g Хеджеса (объединённое SD)"),
               ("Rank-biserial r", "rangu biseriālais r", "рангово-бисериальный r"),
               ("Effect", "Efekts", "Эффект")),
}

# What stands between the names of a list (the kinds ``names``, ``sizes``,
# ``parts`` and ``pairs`` of ``result_language``): {n} and {m} are numbers.
JOINTS: dict[str, tuple[str, str]] = {
    "; and {n} more pairs": ("; un vēl pāri: {n}", "; и ещё пар: {n}"),
    " and {n} more": (" un vēl {n}", " и ещё {n}"),
    " and ": (" un ", " и "),
    "(n = {n} each)": ("(katrā n = {n})", "(в каждой n = {n})"),
    "{n} of {m}": ("{n} no {m}", "{n} из {m}"),
}

# ---------------------------------------------------------------------------
# A few analyses write their report in the language of the program: the path
# models (process_text) and the batches. Their own texts are the source here,
# so nothing is translated twice. Every row holds the text as the analysis
# writes it and as a report has it, both in (English, LV, RU).
# ---------------------------------------------------------------------------
_LANGUAGES = ("en", "lv", "ru")
_KINDS = {**dict.fromkeys(
    ("est", "low", "high", "dr2", "ab", "direct", "total", "value", "w", "level", "model", "n",
     "excluded", "seed", "resamples", "valid", "count", "invalid", "replications", "alpha"), "n"),
    "p": "p", "where": "t", "path": "t", "state": "t", "test": "t", "values": "l",
    "terms": "terms",
    # the batches
    "sym": "symbol", "ci": "t", "plabel": "p_label", "padj": "v", "direction": "sign",
    "magnitude": "size", "note": "t"}
# The path models were written before the Handbook: a report uses its words.
_REPORT_WORDS = {
    "lv": (("procentiļu bootstrap)", "procentiļu butstraps)"), ("bootstrap", "butstrapa"),
           ("Bootstrap", "Butstrapa")),
    "ru": (),
}
_HEADS = {"bp": "df", "сс": "df", "Скорректированный R²": "Скорр. R²"}
_WHERE = ("w.minus", "w.mean", "w.plus", "w.p16", "w.p50", "w.p84", "w.low", "w.high", "w.chosen")
_PROCESS_CELLS = ("q.", "w.", "cell.", "sensitivity.focal.")


def _fields(text: str) -> str:
    """``text`` with the kinds of its fields."""
    text = text.replace("p = {p}", "p = {p:v}")          # elsewhere {p} is the whole "p = .013"
    for name, kind in _KINDS.items():
        text = text.replace("{" + name + "}", "{" + name + ":" + kind + "}")
    return text


def _in_report(language: str, text: str) -> str:
    for old, new in _REPORT_WORDS.get(language, ()):
        text = text.replace(old, new)
    return _HEADS.get(text, text)


def _row(texts) -> tuple[tuple[str, ...], tuple[str, ...]]:
    return (tuple(map(_fields, texts)),
            tuple(_in_report(language, text) for language, text in zip(_LANGUAGES, texts)))


@lru_cache(maxsize=None)
def _process() -> dict[str, tuple]:
    """The rows of the path models by their key in ``process_text``."""
    from process_text import TEXT

    rows = {}
    for key, english in TEXT["en"].items():
        texts = [TEXT[language][key] for language in _LANGUAGES]
        if key == "methods.covariates":                  # written inside "methods"
            continue
        if key == "methods":                             # the sentence before "{se}"
            texts = [text.replace(" {se}", "") for text in texts]
            rows[key] = (_row([text.replace("{covariates}", "") for text in texts]),
                         _row([text.replace("{covariates}", TEXT[language]["methods.covariates"])
                               for text, language in zip(texts, _LANGUAGES)]))
        elif isinstance(english, tuple):
            rows[key] = tuple(_row(cells) for cells in zip(*texts))
        else:
            rows[key] = (_row(texts),)
    # "Model 7: … — X = hours; M = stress; W = age; Y = exam; covariates: sex"
    for roles in ("M = {m}; ", "W = {w}; ", "M = {m}; W = {w}; "):
        for covariates in ("", "; covariates: {c}"):
            text = "{model:t} — X = {x}; " + roles + "Y = {y}" + covariates
            rows[f"roles {roles}{covariates}"] = (((text,) * 3, tuple(
                text.replace("covariates", word)
                for word in ("covariates", "kovariāti", "ковариаты"))),)
    return rows


@lru_cache(maxsize=None)
def _batches() -> tuple:
    from batch_correlation import TEMPLATES
    from batch_groups import GROUP_TEMPLATES

    rows = []
    for key in ("assoc", "no_evidence", "failed", "ci", "ci_one", "no_ci"):
        texts = [TEMPLATES[language][key] for language in _LANGUAGES]
        if key == "assoc":              # with a word for the size of r and ρ, and without (τ)
            rows += [_row([text.replace("{magnitude}", size) for text in texts])
                     for size in ("{magnitude} ", "")]
        else:
            rows.append(_row(texts))
    for key in ("difference", "no_evidence", "failed"):
        rows.append(_row([GROUP_TEMPLATES[language][key] for language in _LANGUAGES]))
    # What stands for {test}: the same in every language but the effect's name.
    rows += [((text,) * 3, (text,) * 3) for text in (
        "H({df:n}) = {h:n}, η²_H = {eta:n}", "{test:statistic} = {t:n}, {effect:effect} = {size:n}")]
    return tuple(rows)


@lru_cache(maxsize=None)
def sentences() -> dict[str, tuple[str, str]]:
    """:data:`SENTENCES`, and the checks of every method with why it is used and
    what it cannot show, which have a table of their own."""
    from interpretation_i18n import ASSUMPTION_TEXT, METHOD_TEXT
    from interpretation_wizard import METHOD_PROFILES

    found = {check: (texts["lv"], texts["ru"]) for check, texts in ASSUMPTION_TEXT.items()}
    for section, profile in METHOD_PROFILES.items():
        for name in ("rationale", "limitation"):
            found[getattr(profile, name)] = tuple(
                METHOD_TEXT[section][language][name] for language in _LANGUAGES[1:])
    # Who is counted: the rows of its table, and the same words as estimates.
    # The essential methods first: what stands in both is said as here (docs D55).
    return {**found, **COLUMNS["Respondents"], **refusal_phrases.SENTENCES,
            **essential_phrases.sentences(),
            **model_phrases.sentences(), **SENTENCES}


def engine_sentences() -> tuple:
    """What the engine itself writes in all three languages."""
    return (*(row for rows in _process().values() for row in rows), *_batches())


def engine_cells() -> tuple:
    return tuple(row for key, rows in _process().items() if key.startswith(_PROCESS_CELLS)
                 and key not in _WHERE for row in rows)


@lru_cache(maxsize=None)
def columns() -> dict[str, dict[str, tuple[str, str, str]]]:
    """Column → the words the engine writes in it → their three languages."""
    from process_text import TEXT

    found = {column: {word: (word, *translations) for word, translations in words.items()}
             for column, words in (COLUMNS | essential_phrases.COLUMNS | model_phrases.COLUMNS).items()}
    where = {}
    for key in _WHERE:
        texts = tuple(TEXT[language][key] for language in _LANGUAGES)
        where.update(dict.fromkeys(texts, texts))
    place = TEXT["en"]["table.conditional.columns"].index("Where")
    for language in _LANGUAGES:
        found[TEXT[language]["table.conditional.columns"][place]] = where
    return found


@lru_cache(maxsize=None)
def words() -> dict[str, tuple[tuple[str, str, str], ...]]:
    from batch_correlation import MAGNITUDE_WORDS, P_LABELS, TEMPLATES

    def rows(tables):
        return tuple(tuple(tables[language][key].strip() for language in _LANGUAGES)
                     for key in tables["en"])

    signs = {language: {key: TEMPLATES[language][key] for key in ("positive", "negative")}
             for language in _LANGUAGES}
    return {**WORDS, **essential_phrases.WORDS, "p_label": rows(P_LABELS),
            "size": rows(MAGNITUDE_WORDS), "sign": rows(signs),
            "statistic": (("t", "t", "t"), ("U", "U", "U"))}


# Words of two and more letters that are the same in all three languages.
SYMBOLS = frozenset(
    "AIC AUC ANCOVA ANOVA APA BH EFA GG GVIF HC HSD II III IQR KMO MSA Mdn ML OLS OR PC PCA PROCESS "
    "ROC SciPy SD SE SMD VIF df dz log ns nan inf".split())
