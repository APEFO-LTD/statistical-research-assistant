"""Research-method glossary with checked bibliographic references.

Explanations are contextual aids, not automated validity decisions.
All references are external scholarly sources; no network connection needed.
"""

from dataclasses import dataclass
from localization import tr


@dataclass(frozen=True)
class Source:
    """A source as APA 7 writes it in a list of references, with asterisks
    around what stands in italics (the journal and its volume, a book)."""

    apa: str
    url: str

    @property
    def label(self) -> str:
        """The entry as plain text."""
        return self.apa.replace("*", "")


# Checked against the publishers' records (docs/HANDBOOK_CORRECTIONS.md). The
# Handbook adds its own in handbook/references.json; no entry stands in both.
SOURCES = {
    "cronbach": Source(
        "Cronbach, L. J. (1951). Coefficient alpha and the internal structure of tests. "
        "*Psychometrika*, *16*(3), 297–334.",
        "https://doi.org/10.1007/BF02310555",
    ),
    "omega": Source(
        "Hayes, A. F., & Coutts, J. J. (2020). Use omega rather than Cronbach’s alpha for "
        "estimating reliability. But… *Communication Methods and Measures*, *14*(1), "
        "1–24.",
        "https://doi.org/10.1080/19312458.2020.1718629",
    ),
    "factor": Source(
        "Fabrigar, L. R., Wegener, D. T., MacCallum, R. C., & Strahan, E. J. (1999). "
        "Evaluating the use of exploratory factor analysis in psychological research. "
        "*Psychological Methods*, *4*(3), 272–299.",
        "https://doi.org/10.1037/1082-989X.4.3.272",
    ),
    "effect": Source(
        "Lakens, D. (2013). Calculating and reporting effect sizes to facilitate "
        "cumulative science: A practical primer for t-tests and ANOVAs. *Frontiers in "
        "Psychology*, *4*, Article 863.",
        "https://doi.org/10.3389/fpsyg.2013.00863",
    ),
    "wilson1927": Source(
        "Wilson, E. B. (1927). Probable inference, the law of succession, and statistical "
        "inference. *Journal of the American Statistical Association*, *22*(158), 209–212.",
        "https://doi.org/10.1080/01621459.1927.10502953",
    ),
    "uncertainty": Source(
        "Cumming, G. (2014). The new statistics: Why and how. *Psychological Science*, "
        "*25*(1), 7–29.",
        "https://doi.org/10.1177/0956797613504966",
    ),
    "pvalue": Source(
        "Wasserstein, R. L., & Lazar, N. A. (2016). The ASA statement on *p*-values: "
        "Context, process, and purpose. *The American Statistician*, *70*(2), 129–133.",
        "https://doi.org/10.1080/00031305.2016.1154108",
    ),
    "holm": Source(
        "Holm, S. (1979). A simple sequentially rejective multiple test procedure. "
        "*Scandinavian Journal of Statistics*, *6*(2), 65–70.",
        "https://www.jstor.org/stable/4615733",
    ),
    "shapiro": Source(
        "Shapiro, S. S., & Wilk, M. B. (1965). An analysis of variance test for normality "
        "(complete samples). *Biometrika*, *52*(3–4), 591–611.",
        "https://doi.org/10.1093/biomet/52.3-4.591",
    ),
    "spearman": Source(
        "Spearman, C. (1904). The proof and measurement of association between two "
        "things. *The American Journal of Psychology*, *15*(1), 72–101.",
        "https://doi.org/10.2307/1412159",
    ),
    "gg": Source(
        "Greenhouse, S. W., & Geisser, S. (1959). On methods in the analysis of profile "
        "data. *Psychometrika*, *24*(2), 95–112.",
        "https://doi.org/10.1007/BF02289823",
    ),
    "apa": Source(
        "American Psychological Association. (2020). *Publication manual of the American "
        "Psychological Association* (7th ed.).",
        "https://doi.org/10.1037/0000165-000",
    ),
    "bilder2004": Source(
        "Bilder, C. R., & Loughin, T. M. (2004). Testing for marginal independence between "
        "two categorical variables with multiple responses. *Biometrics*, *60*(1), 241–248.",
        "https://doi.org/10.1111/j.0006-341X.2004.00147.x",
    ),
    "brown2001": Source(
        "Brown, L. D., Cai, T. T., & DasGupta, A. (2001). Interval estimation for a "
        "binomial proportion. *Statistical Science*, *16*(2), 101–133.",
        "https://doi.org/10.1214/ss/1009213286",
    ),
    "mcnemar1947": Source(
        "McNemar, Q. (1947). Note on the sampling error of the difference between "
        "correlated proportions or percentages. *Psychometrika*, *12*(2), 153–157.",
        "https://doi.org/10.1007/BF02295996",
    ),
    "newcombe1998": Source(
        "Newcombe, R. G. (1998). Interval estimation for the difference between "
        "independent proportions: Comparison of eleven methods. *Statistics in Medicine*, "
        "*17*(8), 873–890.",
        "https://doi.org/10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I",
    ),
    "wilcoxon1945": Source(
        "Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics "
        "Bulletin*, *1*(6), 80–83.",
        "https://doi.org/10.2307/3001968",
    ),
    "appelbaum2018": Source(
        "Appelbaum, M., Cooper, H., Kline, R. B., Mayo-Wilson, E., Nezu, A. M., & Rao, S. "
        "M. (2018). Journal article reporting standards for quantitative research in "
        "psychology: The APA Publications and Communications Board task force report. "
        "*American Psychologist*, *73*(1), 3–25.",
        "https://doi.org/10.1037/amp0000191",
    ),
    "brown1974": Source(
        "Brown, M. B., & Forsythe, A. B. (1974). Robust tests for the equality of "
        "variances. *Journal of the American Statistical Association*, *69*(346), "
        "364–367.",
        "https://doi.org/10.1080/01621459.1974.10482955",
    ),
    "cochran1954": Source(
        "Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. "
        "*Biometrics*, *10*(4), 417–451.",
        "https://doi.org/10.2307/3001616",
    ),
    "cohen1988": Source(
        "Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2nd "
        "ed.). Routledge.",
        "https://doi.org/10.4324/9780203771587",
    ),
    "cohen2003": Source(
        "Cohen, J., Cohen, P., West, S. G., & Aiken, L. S. (2003). *Applied multiple "
        "regression/correlation analysis for the behavioral sciences* (3rd ed.). "
        "Routledge.",
        "https://doi.org/10.4324/9780203774441",
    ),
    "davies1998": Source(
        "Davies, H. T. O., Crombie, I. K., & Tavakoli, M. (1998). When can odds ratios "
        "mislead? *BMJ*, *316*(7136), 989–991.",
        "https://doi.org/10.1136/bmj.316.7136.989",
    ),
    "divine2018": Source(
        "Divine, G. W., Norton, H. J., Barón, A. E., & Juarez-Colunga, E. (2018). The "
        "Wilcoxon–Mann–Whitney procedure fails as a test of medians. *The American "
        "Statistician*, *72*(3), 278–286.",
        "https://doi.org/10.1080/00031305.2017.1305291",
    ),
    "greenland2016": Source(
        "Greenland, S., Senn, S. J., Rothman, K. J., Carlin, J. B., Poole, C., Goodman, "
        "S. N., & Altman, D. G. (2016). Statistical tests, *P* values, confidence "
        "intervals, and power: A guide to misinterpretations. *European Journal of "
        "Epidemiology*, *31*(4), 337–350.",
        "https://doi.org/10.1007/s10654-016-0149-3",
    ),
    "guthrie2020": Source(
        "Guthrie, W. F. (2020). *NIST/SEMATECH e-handbook of statistical methods* (NIST "
        "Handbook 151). National Institute of Standards and Technology.",
        "https://doi.org/10.18434/M32189",
    ),
    "hanley1982": Source(
        "Hanley, J. A., & McNeil, B. J. (1982). The meaning and use of the area under a "
        "receiver operating characteristic (ROC) curve. *Radiology*, *143*(1), 29–36.",
        "https://doi.org/10.1148/radiology.143.1.7063747",
    ),
    "horn1965": Source(
        "Horn, J. L. (1965). A rationale and test for the number of factors in factor "
        "analysis. *Psychometrika*, *30*(2), 179–185.",
        "https://doi.org/10.1007/BF02289447",
    ),
    "howard1962": Source(
        "Howard, K. I., & Forehand, G. A. (1962). A method for correcting item-total "
        "correlations for the effect of relevant item inclusion. *Educational and "
        "Psychological Measurement*, *22*(4), 731–735.",
        "https://doi.org/10.1177/001316446202200407",
    ),
    "kendall1939": Source(
        "Kendall, M. G., & Babington Smith, B. (1939). The problem of *m* rankings. *The "
        "Annals of Mathematical Statistics*, *10*(3), 275–287.",
        "https://doi.org/10.1214/aoms/1177732186",
    ),
    "kopalle1997": Source(
        "Kopalle, P. K., & Lehmann, D. R. (1997). Alpha inflation? The impact of "
        "eliminating scale items on Cronbach’s alpha. *Organizational Behavior and Human "
        "Decision Processes*, *70*(3), 189–197.",
        "https://doi.org/10.1006/obhd.1997.2702",
    ),
    "obrien2007": Source(
        "O’Brien, R. M. (2007). A caution regarding rules of thumb for variance inflation "
        "factors. *Quality & Quantity*, *41*(5), 673–690.",
        "https://doi.org/10.1007/s11135-006-9018-6",
    ),
    "rodgers1988": Source(
        "Rodgers, J. L., & Nicewander, W. A. (1988). Thirteen ways to look at the "
        "correlation coefficient. *The American Statistician*, *42*(1), 59–66.",
        "https://doi.org/10.1080/00031305.1988.10475524",
    ),
    "schafer2002": Source(
        "Schafer, J. L., & Graham, J. W. (2002). Missing data: Our view of the state of "
        "the art. *Psychological Methods*, *7*(2), 147–177.",
        "https://doi.org/10.1037/1082-989X.7.2.147",
    ),
    "fox1992": Source(
        "Fox, J., & Monette, G. (1992). Generalized collinearity diagnostics. *Journal of the "
        "American Statistical Association*, *87*(417), 178–183.",
        "https://doi.org/10.1080/01621459.1992.10475190",
    ),
    "langsrud2003": Source(
        "Langsrud, Ø. (2003). ANOVA for unbalanced data: Use Type II instead of Type III sums of "
        "squares. *Statistics and Computing*, *13*(2), 163–167.",
        "https://doi.org/10.1023/A:1023260610025",
    ),
    "searle1980": Source(
        "Searle, S. R., Speed, F. M., & Milliken, G. A. (1980). Population marginal means "
        "in the linear model: An alternative to least squares means. *The American "
        "Statistician*, *34*(4), 216–221.",
        "https://doi.org/10.1080/00031305.1980.10483031",
    ),
}


@dataclass(frozen=True)
class Term:
    key: str
    symbol: str
    en: str
    lv: str
    ru: str
    source: str

    def explanation(self, language: str) -> str:
        if language == "lv":
            return self.lv
        if language == "ru":
            return self.ru
        return self.en

    def name(self, language: str) -> str:
        """What the term is called in a note on a method (docs D36). The
        glossary of the Handbook keeps ``symbol``, the name SPSS and English
        textbooks use."""
        return {"en": self.symbol, **dict(zip(("lv", "ru"), NAMES.get(self.key, ())))}.get(
            language, self.symbol)


TERMS = {
    term.key: term for term in [
        Term("n", "N", "Sample size. State how many independent observations "
             "contributed to this estimate; missing values may reduce N.",
             "Izlases apjoms. Norādiet analīzē izmantoto novērojumu skaitu; "
             "trūkstošas vērtības var samazināt N.",
             "Размер выборки. Указывайте число наблюдений в анализе; "
             "пропуски могут уменьшать N.", "appelbaum2018"),
        Term("missing", "Missing", "Absent responses; identify the mechanism "
             "and whether deletion or coding affects estimates.",
             "Trūkstošas atbildes; pārbaudiet iemeslus un ietekmi uz rezultātu.",
             "Пропущенные ответы; уточните причину и влияние на расчёты.",
             "schafer2002"),
        Term("share", "% of respondents", "The people who selected an answer, of all in the "
             "base. When people select several, these percentages add up to more than 100%; "
             "percentages of responses add up to 100%. The interval is Wilson's.",
             "Cilvēki, kas izvēlējās atbildi, no visiem bāzē. Ja drīkst izvēlēties vairākas "
             "atbildes, šie procenti kopā pārsniedz 100%; procenti no atbildēm kopā ir 100%. "
             "Intervāls ir Vilsona intervāls.",
             "Люди, выбравшие ответ, от всех в базе. Если можно выбрать несколько ответов, эти "
             "проценты в сумме больше 100%; проценты от ответов в сумме дают 100%. Интервал — "
             "интервал Уилсона.", "wilson1927"),
        Term("mean", "M", "Arithmetic mean of numeric scores. It may be "
             "misleading for heavily skewed or merely ordinal data.",
             "Aritmētiskais vidējais. Var būt maldinošs asimetriskiem "
             "vai tikai ordināliem datiem.",
             "Среднее арифметическое. Может вводить в заблуждение при "
             "асимметрии и чисто порядковых данных.", "guthrie2020"),
        Term("median", "Mdn", "The middle ordered value; less sensitive to "
             "extreme observations than the mean.",
             "Sakārtotu datu vidējā vērtība; mazāk jutīga pret izlēcējiem.",
             "Серединное значение упорядоченных данных; устойчивее к выбросам.",
             "guthrie2020"),
        Term("sd", "SD", "Sample standard deviation: variation around the "
             "mean in the original units, not a confidence interval.",
             "Standartnovirze: izkliede ap vidējo sākotnējās mērvienībās.",
             "Стандартное отклонение: разброс значений вокруг среднего.",
             "uncertainty"),
        Term("ci", "95% CI", "Interval from a repeated-sampling procedure. "
             "A 95% confidence level describes long-run coverage, not a "
             "95% probability that a fixed parameter lies in this interval.",
             "Intervāls no atkārtotas izlases metodes; 95% attiecas uz "
             "ilgtermiņa pārklājumu, ne parametra varbūtību.",
             "Доверительный интервал: 95% относится к частоте покрытия "
             "при повторных выборках, а не вероятности фиксированного параметра.",
             "uncertainty"),
        Term("se", "SE", "Standard error describes sampling uncertainty of "
             "an estimator; do not confuse it with SD of observations.",
             "Standartkļūda raksturo novērtējuma izlases nenoteiktību, nevis SD.",
             "Стандартная ошибка оценки; это не SD наблюдений.", "uncertainty"),
        Term("p", "p", "Probability of data at least this incompatible with "
             "the null model, under its assumptions. Not the probability "
             "that the hypothesis is true or the effect is important.",
             "Varbūtība datiem pie nulles modeļa pieņēmumiem; tā nav "
             "hipotēzes patiesuma vai efekta nozīmīguma varbūtība.",
             "Вероятность столь же экстремальных данных при нулевой модели; "
             "не вероятность истинности гипотезы или важности эффекта.",
             "pvalue"),
        Term("effect", "Effect size", "Quantifies how large an association or "
             "difference is. Interpret in the units, design and domain.",
             "Efekta lielums raksturo atšķirības vai saistības apjomu kontekstā.",
             "Размер эффекта характеризует величину различия или связи.",
             "effect"),
        Term("normality", "Shapiro–Wilk W", "Checks a specific normality null "
             "model; sample size influences sensitivity. Inspect Q–Q plots.",
             "Normalitātes tests; jutība atkarīga no izlases apjoma. "
             "Pārbaudiet arī Q–Q grafiku.",
             "Проверяет гипотезу нормальности; чувствителен к объёму выборки. "
             "Изучайте также Q–Q график.", "shapiro"),
        Term("levene", "Levene / Brown–Forsythe", "Assesses group-variance "
             "heterogeneity; a large p is not proof of equal variances.",
             "Pārbauda grupu dispersiju atšķirības; liels p nepierāda "
             "dispersiju vienādību.",
             "Проверяет неоднородность дисперсий; большое p не доказывает "
             "их равенство.", "brown1974"),
        Term("alpha", "Cronbach’s α", "Internal-consistency coefficient under "
             "specific assumptions. It does not establish scale validity, "
             "unidimensionality or test–retest stability.",
             "Iekšējās saskaņotības koeficients ar pieņēmumiem; tas "
             "nepierāda validitāti, viendimensionalitāti vai stabilitāti.",
             "Коэффициент внутренней согласованности; не доказывает валидность, "
             "одномерность или стабильность измерения.", "cronbach"),
        Term("omega", "McDonald’s ω", "Model-based internal-consistency "
             "estimate using factor loadings. Check one-factor model fit "
             "and data type; not evidence of construct validity.",
             "Uz faktoru slodzēm balstīts saskaņotības novērtējums; "
             "pārbaudiet modeļa pieņēmumus un datu tipu.",
             "Модельная оценка согласованности на основе факторных нагрузок; "
             "проверьте допущения и тип данных.", "omega"),
        Term("itemrest", "Item–rest r / ρ", "Association of an item with the "
             "total of the other items, excluding the item itself.",
             "Apgalvojuma korelācija ar pārējo apgalvojumu summu, bez paša "
             "apgalvojuma.",
             "Корреляция пункта с суммой остальных пунктов, без самого пункта.",
             "howard1962"),
        Term("alphadelete", "α if deleted", "Recomputed coefficient without "
             "one item; changes do not alone justify dropping an item.",
             "Koeficients bez viena apgalvojuma; izmaiņas vien nav pamats to "
             "izņemt.",
             "Коэффициент без одного пункта; изменение само по себе не основание "
             "удалять пункт.", "kopalle1997"),
        Term("loading", "Factor loading", "Association between an observed "
             "variable and a factor in a specified exploratory model.",
             "Novērotā mainīgā saistība ar faktoru konkrētā modelī.",
             "Связь наблюдаемой переменной с фактором в выбранной модели.",
             "factor"),
        Term("eigen", "Eigenvalue", "Amount of variance summarized by a "
             "component or factor criterion; alone is not enough to "
             "choose dimensionality.",
             "Dispersijas apjoma rādītājs; viens pats nenosaka faktoru skaitu.",
             "Показатель объясняемой дисперсии; одного недостаточно для "
             "выбора числа факторов.", "factor"),
        Term("parallel", "Parallel analysis", "Compares observed eigenvalues "
             "with values from simulated random datasets.",
             "Salīdzina empīriskās īpašvērtības ar nejaušu datu rezultātiem.",
             "Сравнивает собственные значения с моделированными случайными "
             "данными.", "horn1965"),
        Term("r", "Pearson r", "Linear association of quantitative variables "
             "from −1 to 1; not causation.",
             "Lineāra saistība starp kvantitatīviem mainīgajiem; "
             "nepierāda cēloņsakarību.",
             "Линейная связь количественных переменных; не причинность.",
             "rodgers1988"),
        Term("rho", "Spearman ρ", "Rank-based monotonic association; appropriate "
             "when a monotonic relation is scientifically meaningful.",
             "Rangu korelācija monotonai saistībai.",
             "Ранговая корреляция монотонной связи.", "spearman"),
        Term("t", "t", "Standardized test statistic for a mean difference "
             "under a chosen t-test design; report degrees of freedom.",
             "Standartizēta vidējo starpības testa statistika; "
             "norādiet brīvības pakāpes.",
             "Статистика проверки разности средних; указывайте степени свободы.",
             "effect"),
        Term("d", "Cohen’s d / Hedges’ g", "Standardized mean difference; "
             "the denominator and small-sample correction depend on design.",
             "Standartizēta vidējo starpība; definīcija atkarīga no pētījuma plāna.",
             "Стандартизованная разность средних; формула зависит от дизайна.",
             "effect"),
        Term("u", "Mann–Whitney U", "Rank-based comparison of two independent "
             "groups; not automatically a test of medians.",
             "Rangu salīdzinājums divām neatkarīgām grupām; "
             "ne vienmēr mediānu tests.",
             "Ранговое сравнение двух независимых групп; не всегда тест медиан.",
             "divine2018"),
        Term("w", "Kendall’s W", "Effect-size-style agreement measure for "
             "Friedman/repeated ranks, from 0 to 1.",
             "Saskaņotības rādītājs atkārtotām rangotām atbildēm (0–1).",
             "Мера согласованности рангов в повторных измерениях (0–1).",
             "kendall1939"),
        Term("f", "F", "Variance-ratio test statistic; its interpretation "
             "depends on design and numerator/denominator df.",
             "Dispersiju attiecības statistika; nepieciešamas divas "
             "brīvības pakāpes.",
             "Отношение дисперсий; указывайте степени свободы числителя "
             "и знаменателя.", "effect"),
        Term("eta", "η² / partial η²", "Proportion of variance attributed "
             "to a term under a specific model; partial and total η² "
             "are not interchangeable.",
             "Dispersijas daļa konkrētā modelī; η² un daļējais η² "
             "nav savstarpēji aizvietojami.",
             "Доля дисперсии в конкретной модели; η² и частичная η² "
             "не взаимозаменяемы.", "effect"),
        Term("holm", "Holm adjusted p", "Sequential familywise multiple-test "
             "correction. State the tested family.",
             "Secīga korekcija vairākiem testiem; definējiet testu saimi.",
             "Поправка на множественные сравнения; укажите семейство тестов.",
             "holm"),
        Term("chi", "χ²", "Compares observed and expected categorical counts; "
             "inspect sparse expected cells.",
             "Salīdzina novērotos un sagaidāmos kategoriju biežumus; "
             "pārbaudiet šūnas ar mazu sagaidāmo biežumu.",
             "Сравнивает наблюдаемые и ожидаемые частоты; проверяйте "
             "малые ожидаемые значения.", "cochran1954"),
        Term("cramer", "Cramér’s V", "Nonnegative association-size measure "
             "for contingency tables; magnitude depends on table structure.",
             "Saistības lielums kontingenču tabulām; atkarīgs no "
             "tabulas struktūras.",
             "Мера силы связи в таблицах сопряжённости; зависит от "
             "структуры таблицы.", "cohen1988"),
        Term("b", "B / β", "Regression coefficient: B is an unstandardized "
             "conditional slope; standardized β depends on measurement SDs.",
             "Regresijas koeficients: B ir slīpums oriģinālajās mērvienībās, "
             "β — standartizēts.",
             "Коэффициент регрессии: B — наклон в исходных единицах, "
             "β — стандартизованный.", "cohen2003"),
        Term("r2", "R² / adjusted R²", "Variance explained in-sample. "
             "Adjusted R² penalizes predictor count; neither proves "
             "predictive validity outside the sample.",
             "Izlasē izskaidrotā dispersija; koriģētais R² ņem vērā "
             "prediktoru skaitu.",
             "Объяснённая дисперсия в выборке; скорректированный R² "
             "учитывает число предикторов.", "cohen2003"),
        Term("vif", "VIF", "Variance inflation factor for collinear "
             "predictors; investigate design and estimation instability.",
             "Prediktoru multikolinearitātes rādītājs; pārbaudiet "
             "novērtējumu stabilitāti.",
             "Показатель мультиколлинеарности; проверьте устойчивость "
             "оценок.", "obrien2007"),
        Term("or", "Odds ratio (OR)", "Exponentiated logistic coefficient: "
             "multiplicative change in odds per unit of predictor; not "
             "a risk ratio unless special conditions hold.",
             "Loģistiskā koeficienta eksponente; izredžu attiecība, "
             "ne automātiski riska attiecība.",
             "Экспонента логистического коэффициента; отношение шансов, "
             "не автоматически отношение рисков.", "davies1998"),
        Term("roc", "ROC / AUC", "In-sample discrimination between binary "
             "outcome classes; not calibrated probability or external validation.",
             "Bināro klašu atšķiršana izlasē; ne ārēja validācija.",
             "Разделение бинарных классов в выборке; не внешняя валидация.",
             "hanley1982"),
        Term("gg", "Greenhouse–Geisser ε", "Correction for repeated-measures "
             "sphericity violations; interpretation requires within-subject design.",
             "Korekcija sfēriskuma pieņēmumam atkārtotos mērījumos.",
             "Коррекция нарушений сферичности повторных измерений.",
             "gg"),
        Term("proportion", "Proportion, %", "Share of one category among the "
             "values. Wilson’s interval stays between 0 and 100% and holds "
             "for small samples too.",
             "Vienas kategorijas daļa starp vērtībām. Vilsona intervāls "
             "paliek starp 0 un 100% un der arī mazām izlasēm.",
             "Доля одной категории среди значений. Интервал Уилсона остаётся "
             "между 0 и 100% и годится и для малых выборок.", "brown2001"),
        Term("difference", "Difference of proportions", "Difference between two "
             "shares in percentage points. Their ratio says nothing about how "
             "common the category is.",
             "Divu daļu starpība procentpunktos. To attiecība neko nesaka "
             "par to, cik bieži kategorija sastopama.",
             "Разность двух долей в процентных пунктах. Их отношение ничего "
             "не говорит о том, насколько часта категория.", "newcombe1998"),
        Term("mcnemar", "McNemar’s test", "Compares the share of a category in "
             "the same people at two times; only those who changed count.",
             "Salīdzina kategorijas daļu tiem pašiem cilvēkiem divos laikos; "
             "nozīme ir tikai tiem, kuru atbilde mainījās.",
             "Сравнивает долю категории у одних и тех же людей в два момента; "
             "важны только те, у кого ответ изменился.", "mcnemar1947"),
        Term("signed", "Wilcoxon W⁺", "Sum of the ranks of the distances above "
             "the reference value. The test asks whether the values lie "
             "symmetrically around it; it is not always a test of the median.",
             "To attālumu rangu summa, kuri ir virs atsauces vērtības. Tests "
             "jautā, vai vērtības ap to izvietotas simetriski; tas ne vienmēr "
             "ir mediānas tests.",
             "Сумма рангов расстояний выше опорного значения. Критерий "
             "спрашивает, симметрично ли значения расположены вокруг него; "
             "это не всегда проверка медианы.", "wilcoxon1945"),
        Term("cohenw", "Cohen’s w", "Size of the departure of the observed "
             "shares from the expected ones; 0 means none.",
             "Cik ļoti novērotās daļas atšķiras no sagaidāmajām; 0 nozīmē, "
             "ka atšķirības nav.",
             "Насколько наблюдаемые доли отличаются от ожидаемых; 0 означает, "
             "что отличия нет.", "cohen1988"),
        Term("partial", "Partial r / ρ", "Correlation of what is left of two "
             "variables when the control variables have explained what they "
             "can; it is not evidence of a cause.",
             "Korelācija tam, kas paliek no diviem mainīgajiem, kad kontroles "
             "mainīgie izskaidrojuši, ko var; tā nepierāda cēloni.",
             "Корреляция того, что остаётся от двух переменных, когда "
             "контрольные переменные объяснили что могли; причины она не "
             "доказывает.", "cohen2003"),
        Term("raoscott", "Rao–Scott correction", "Corrects χ² when one person can "
             "give several answers, because those answers are not independent.",
             "Koriģē χ², ja viens cilvēks var dot vairākas atbildes, jo šīs "
             "atbildes nav neatkarīgas.",
             "Исправляет χ², когда один человек может дать несколько ответов: "
             "такие ответы не независимы.", "bilder2004"),
        Term("gvif", "GVIF", "Generalized variance inflation factor: how much "
             "a predictor with one or several columns overlaps with the "
             "others; 1 means not at all. GVIF^(1/(2·df)) is its value for "
             "one column.",
             "Vispārinātais dispersijas inflācijas faktors: cik daudz "
             "prediktors ar vienu vai vairākām kolonnām pārklājas ar "
             "pārējiem; 1 nozīmē, ka nemaz. GVIF^(1/(2·df)) ir tā vērtība "
             "vienai kolonnai.",
             "Обобщённый фактор инфляции дисперсии: насколько предиктор с "
             "одним или несколькими столбцами перекрывается с остальными; "
             "1 — совсем нет. GVIF^(1/(2·df)) — его значение для одного "
             "столбца.", "fox1992"),
        Term("squares", "Type II / Type III", "Two kinds of sums of squares of "
             "an ANOVA with two variables. With unequal groups they answer "
             "different questions: without the interaction (II), or with it "
             "and every combination alike (III).",
             "Divi kvadrātu summu veidi ANOVA ar diviem mainīgajiem. Ja "
             "grupas ir nevienādas, tie atbild uz dažādiem jautājumiem: bez "
             "mijiedarbības (II) vai ar to un visām kombinācijām vienādi (III).",
             "Два вида сумм квадратов ANOVA с двумя переменными. При неравных "
             "группах они отвечают на разные вопросы: без взаимодействия (II) "
             "или с ним и всеми сочетаниями наравне (III).", "langsrud2003"),
        Term("adjusted", "Adjusted means", "Model-estimated group means at "
             "specified covariate values; not raw group means.",
             "Modeļa grupu vidējie pie noteiktām kovariātu vērtībām.",
             "Модельные средние групп при заданных ковариатах; "
             "не исходные средние.", "searle1980"),
    ]
}

# The terms that are words, in Latvian and Russian; the others are symbols.
NAMES: dict[str, tuple[str, str]] = {
    "missing": ("Trūkstošās vērtības", "Пропуски"),
    "share": ("% no respondentiem", "% от респондентов"),
    "ci": ("95% TI", "95% ДИ"),
    "effect": ("Efekta lielums", "Размер эффекта"),
    "normality": ("Šapiro–Vilka W", "W Шапиро–Уилка"),
    "levene": ("Levēna (Brauna–Forsaita) tests", "Критерий Левена (Брауна–Форсайта)"),
    "alpha": ("Kronbaha α", "α Кронбаха"),
    "omega": ("Makdonalda ω", "ω Макдональда"),
    "itemrest": ("Apgalvojuma r / ρ ar pārējiem", "r / ρ пункта с остальными"),
    "alphadelete": ("α bez apgalvojuma", "α без пункта"),
    "loading": ("Faktora slodze", "Факторная нагрузка"),
    "eigen": ("Īpašvērtība", "Собственное значение"),
    "parallel": ("Paralēlā analīze", "Параллельный анализ"),
    "r": ("Pīrsona r", "r Пирсона"),
    "rho": ("Spīrmena ρ", "ρ Спирмена"),
    "d": ("Koena d / Hedžesa g", "d Коэна / g Хеджеса"),
    "u": ("Manna–Vitnija U", "U Манна–Уитни"),
    "w": ("Kendala W", "W Кендалла"),
    "eta": ("η² / daļējais η²", "η² / частичная η²"),
    "holm": ("p ar Holma korekciju", "p с поправкой Холма"),
    "cramer": ("Kramēra V", "V Крамера"),
    "r2": ("R² / koriģētais R²", "R² / скорректированный R²"),
    "or": ("Izredžu attiecība (OR)", "Отношение шансов (OR)"),
    "gg": ("Grīnhausa–Geisera ε", "ε Гринхауса–Гейссера"),
    "adjusted": ("Koriģētie vidējie", "Скорректированные средние"),
    "squares": ("II tips / III tips", "Тип II / тип III"),
    "proportion": ("Daļa, %", "Доля, %"),
    "difference": ("Daļu starpība", "Разность долей"),
    "mcnemar": ("Maknemara tests", "Критерий Мак-Немара"),
    "signed": ("Vilkoksona W⁺", "W⁺ Уилкоксона"),
    "cohenw": ("Koena w", "w Коэна"),
    "partial": ("Parciālais r / ρ", "Частная r / ρ"),
    "raoscott": ("Rao–Skota korekcija", "Поправка Рао–Скотта"),
}

SCREEN_TERMS = {
    "home": ("n", "missing", "effect", "p", "ci"),
    "dataset": ("n", "missing", "mean", "sd"),
    "preparation": ("missing", "mean", "sd"),
    "survey": ("missing", "alpha", "omega", "itemrest"),
    "descriptive": ("n", "missing", "mean", "median", "sd", "normality", "levene"),
    "multiple_response": ("n", "missing", "share", "ci", "raoscott"),
    "one_sample": ("t", "d", "signed", "p", "ci"),
    "one_proportion": ("proportion", "p", "ci"),
    "goodness_of_fit": ("chi", "cohenw", "p", "ci"),
    "two_proportions": ("proportion", "difference", "or", "p", "ci"),
    "mcnemar": ("mcnemar", "proportion", "difference", "p", "ci"),
    "partial_correlation": ("partial", "holm", "p", "ci"),
    "reliability": ("alpha", "omega", "ci", "itemrest", "alphadelete"),
    "factor": ("loading", "eigen", "parallel", "ci"),
    "correlation": ("r", "rho", "p", "ci"),
    "matrix": ("r", "rho", "p", "holm"),
    "groups": ("t", "d", "u", "p", "ci"),
    "paired": ("t", "d", "p", "ci"),
    "chi": ("chi", "cramer", "p"),
    "omnibus": ("f", "eta", "holm", "p"),
    "regression": ("b", "r2", "vif", "se", "ci"),
    "logistic": ("b", "or", "roc", "ci", "p"),
    "logistic_model": ("b", "or", "gvif", "roc", "holm", "p", "ci"),
    "factorial": ("f", "eta", "squares", "holm", "p", "ci"),
    "ancova": ("f", "eta", "adjusted", "p", "ci"),
    "repeated": ("f", "w", "gg", "eta", "holm"),
}

GUIDE_LABELS = {
    "en": {
        "title": "Understanding the statistics · Sources",
        "caution": "Definitions are educational. Verify coding, study design, "
                   "model assumptions and complete-case handling before drawing conclusions.",
        "reference": "Scientific source",
    },
    "lv": {
        "title": "Statistikas skaidrojumi · Avoti",
        "caution": "Skaidrojumi ir informatīvi. Pirms secinājumiem pārbaudiet "
                   "kodēšanu, pētījuma plānu un modeļa pieņēmumus.",
        "reference": "Zinātniskais avots",
    },
    "ru": {
        "title": "Объяснение показателей · Источники",
        "caution": "Пояснения учебные. Перед выводами проверьте кодирование, "
                   "дизайн исследования, допущения модели и пропуски.",
        "reference": "Научный источник",
    },
}


def method_guide_items(screen: str, language: str = "en") -> list[dict[str, str]]:
    """Structured explanations with reproducible original-source references."""
    if language not in GUIDE_LABELS:
        language = "en"
    output = []
    for key in SCREEN_TERMS.get(screen, ()):
        item = TERMS[key]
        source = SOURCES[item.source]
        output.append({
            "key": key,
            "symbol": item.name(language),
            "explanation": item.explanation(language),
            "reference": source.label,
            "url": source.url,
        })
    return output


def method_guide_text(screen: str, language: str = "en") -> str:
    """Copyable methodological notes; never introduce artificial statistics."""
    language = language if language in GUIDE_LABELS else "en"
    labels = GUIDE_LABELS[language]
    lines = [labels["title"], labels["caution"], ""]
    for item in method_guide_items(screen, language):
        lines.extend([
            f"{item['symbol']} — {item['explanation']}",
            f"{labels['reference']}: {item['reference']}",
            item["url"],
            "",
        ])
    return "\n".join(lines).rstrip()
