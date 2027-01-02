---
title: Меню SPSS и где найти то же здесь
summary: Частые команды меню SPSS и их место в этой программе, включая то, чего нет.
keywords: меню SPSS, Analyze, Transform, Data, Graphs, соответствие, где найти, crosstabs, frequencies, recode, compute, select cases, SPSS menu
---
В левом столбце — команды английского меню SPSS [@spssdocs].

| В SPSS | Здесь |
|---|---|
| Variable View: Measure | *Данные → Переменные*, уровень измерения |
| Transform → Recode into Different Variables | *Данные → Подготовка*, перекодировка |
| Transform → Compute, `MEAN.5(…)` | *Данные → Шкалы*, среднее с минимумом отвеченных пунктов |
| Frequencies, Descriptives | *Описательная статистика*, одна переменная или много |
| Explore | *Изучение распределений* |
| Multiple Response → Define Variable Sets, Frequencies | *Данные → Несколько ответов* и *Вопросы с несколькими ответами* |
| Multiple Response → Crosstabs | Там же, *Также для каждой группы по*; с критерием для групп, если выбрать его |
| Crosstabs с хи-квадрат | *Критерий независимости хи-квадрат* |
| One-Sample T Test | *Одна выборка относительно известного значения*, *t* |
| One-Sample Proportions | *Одна доля* |
| Independent-Samples Proportions | *Две независимые доли* |
| Independent-Samples T Test | *Две независимые группы*, *t* Уэлча |
| Paired-Samples T Test | *Два связанных измерения* |
| One-Way ANOVA с post hoc | *Три или более группы* и его попарные сравнения |
| Univariate с ковариатой | *ANCOVA* |
| Univariate с двумя фиксированными факторами | *Две группирующие переменные (двухфакторный ANOVA)* |
| Repeated Measures, один фактор | *Три или более повторных измерения* |
| Nonparametric: 2 Independent Samples | *Две независимые группы*, *U* Манна–Уитни |
| Nonparametric: K Independent Samples | *Три или более группы*, критерий Краскела–Уоллиса |
| Nonparametric: 2 Related Samples | *Два связанных измерения*, критерий Уилкоксона |
| Nonparametric: K Related Samples | *Три или более повторных измерения*, критерий Фридмана |
| Nonparametric: Chi-Square | *Распределение относительно ожидаемого* |
| Nonparametric: 2 Related Samples, McNemar | *Изменение доли у одних и тех же людей* |
| Correlate → Bivariate | *Корреляция* или таблица многих корреляций |
| Correlate → Partial | *Частная корреляция* |
| Regression → Linear | *Линейная регрессия*; с категориями — *Линейная модель с категориальными ковариатами* |
| Regression → Binary Logistic | *Бинарная логистическая регрессия*; с категориями — *Логистическая регрессия с категориальными предикторами* |
| Dimension Reduction → Factor | *Поисковый факторный / компонентный анализ* |
| Scale → Reliability Analysis | *Качество шкалы: α, ω и диагностика пунктов* |
| Модели 1, 4, 7 и 14 PROCESS | *Модерация*, *Медиация*, *Условный процесс* |
| Chart Builder | *Редактировать график* у результата |

## Чего здесь нет

- Select Cases, Split File и Weight Cases: подготовьте подвыборку до открытия файла.
- ANOVA с тремя и более факторами, MANOVA, смешанные планы и смешанные модели.
- Критерии для более чем двух категорий у одних и тех же людей, такие как McNemar–Bowker и *Q* Кокрена.
- Порядковая и мультиномиальная регрессия, анализ дожития, кластерный анализ.
- Синтаксис и макросы.

Если вам нужно что-то из этого, оставайтесь в SPSS или возьмите для этого шага R, jamovi или JASP и скажите об этом в отчёте.

> [!NOTE]
> SPSS и PROCESS — продукты других компаний и авторов. Эта программа с ними не связана и полностью не заменяет ни один из них.
