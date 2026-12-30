# What the validation lab covers

Written by `python tools/lab.py regression`; the explanation is in `README.md`, every single scenario in `manifest.json`, the inventory in `inventory.json`. All data are invented. Agreement with R says that the program calculates what the definitions say. **It does not say that a method suits a study, and nobody outside the project has reviewed it.**

Suite: regression. 2026-12-30. R version 4.3.3 (2024-02-29).

## What is counted

Seeds, people and compared numbers are no scenarios: a scenario is counted once for what is different about it.

| | |
|---|---:|
| Distinct questionnaire structures | 52 |
| Definitions of questionnaires that have to be refused | 69 |
| Distinct research designs | 42 |
| Distinct statistical configurations | 733 |
| Relations that have to hold when the data change | 122 |
| Generated data sets | 539 |
| Invented participants in statistical data | 70,099 |
| Invented participants who answer questionnaires | 1,220 |
| Numbers compared with a reference | 16,171 |
| Numbers compared by a relation | 2,223 |
| Cells and counts of questionnaires compared with the oracle | 64,769 |
| Valid calculations | 668 |
| Expected refusals | 308 |
| Unexpected failures | 0 |

## How the scenarios ended

| | Scenarios |
|---|---:|
| Agrees with the reference | 668 |
| Refused as expected | 308 |

## Methods and their options

The scenarios of the lab and the cases of `review/`. *Refusals* are data that the method has to refuse. An option in **bold** is reached by no scenario.

| Method | Results | Refusals | Numbers compared | Options and optional roles: scenarios |
|---|---:|---:|---:|---|
| `descriptive` Descriptive statistics | 28 | 3 | 427 | no option |
| `explore` Explore distributions (boxplot, Q–Q) | 12 | 6 | 48 | role group: 10 |
| `alpha` Cronbach’s α | 13 | 9 | 135 | no option |
| `omega` McDonald’s ω + item analysis | 11 | 8 | 409 | ci = 0: 16; ci = 200: 1; ci = 500: 2 |
| `item_diagnostics` Scale quality: α, ω and item diagnostics | 7 | 5 | 397 | ci = 0: 11; ci = 300: 1 |
| `factor` Exploratory factor / component analysis | 17 | 9 | 909 | method = efa: 21; method = pca: 5; count = 1: 12; count = 2: 9; count = 3: 3; count = 4: 1; count = 5: 1; rotation = none: 16; rotation = varimax: 5; rotation = oblimin: 5 |
| `correlation` Correlation (Pearson / Spearman) | 28 | 9 | 116 | method = spearman: 14; method = pearson: 23 |
| `matrix` Correlation matrix | 6 | 3 | 110 | method = spearman: 4; method = pearson: 5 |
| `descriptives_many` Descriptive statistics of many variables | 7 | 0 | 243 | no option |
| `multiple_response` Questions with several answers | 12 | 7 | 775 | base = answered: 16; base = selecting: 1; base = asked: 2; order = listed: 18; order = frequency: 1; compare = none: 10; compare = asymptotic: 8; compare = permutation: 1; adjust = holm: 17; adjust = bh: 1; adjust = bonferroni: 1; role asked: 2; role group: 12 |
| `one_sample` One sample against a known value (t / Wilcoxon / sign test) | 22 | 8 | 336 | method = t: 14; method = wilcoxon: 9; method = sign: 7; reference (typed or picked): 30; alternative = two-sided: 23; alternative = greater: 4; alternative = less: 3 |
| `one_proportion` One proportion | 8 | 4 | 104 | category (typed or picked): 12; reference (typed or picked): 12; alternative = two-sided: 10; alternative = greater: 1; alternative = less: 1 |
| `goodness_of_fit` Distribution against an expected one (chi-square goodness of fit) | 8 | 3 | 126 | expected (typed or picked): 11; p_value = asymptotic: 9; p_value = monte_carlo: 2 |
| `correlation_table` Correlation matrix with CIs and adjusted p | 12 | 2 | 435 | method = pearson: 10; method = spearman: 4; adjust = holm: 8; adjust = bh: 3; adjust = bonferroni: 3; missing = pairwise: 9; missing = listwise: 5 |
| `partial_correlation` Partial correlation | 12 | 7 | 220 | method = pearson: 16; method = spearman: 3; adjust = holm: 15; adjust = bh: 2; adjust = bonferroni: 1; adjust = none: 1 |
| `chi` Chi-square test of independence | 12 | 5 | 274 | no option |
| `groups` Two independent groups (Welch t / Mann–Whitney U) | 25 | 10 | 379 | method = mannwhitney: 13; method = welch: 22 |
| `two_proportions` Two independent proportions | 14 | 5 | 251 | category (typed or picked): 19; test = fisher: 14; test = z: 5; alternative = two-sided: 14; alternative = greater: 2; alternative = less: 3 |
| `omnibus` Three or more groups (ANOVA / Welch ANOVA / Kruskal–Wallis) | 24 | 10 | 796 | method = kruskal: 9; method = welch: 8; method = anova: 17 |
| `paired` Two paired measurements (paired t / Wilcoxon) | 16 | 9 | 254 | method = wilcoxon: 12; method = paired_t: 13 |
| `mcnemar` Change of a share in the same people (McNemar) | 14 | 5 | 232 | category (typed or picked): 19; test = exact: 10; test = midp: 4; test = chi2: 3; test = corrected: 2; alternative = two-sided: 14; alternative = greater: 3; alternative = less: 2 |
| `repeated` Three or more repeated measurements (RM ANOVA / Friedman) | 14 | 8 | 656 | method = friedman: 10; method = rm_anova: 12 |
| `regression` Linear regression | 15 | 12 | 470 | hc3 = no: 23; hc3 = yes: 4 |
| `logistic` Binary logistic regression | 9 | 11 | 294 | no option |
| `logistic_model` Logistic regression with categorical predictors | 13 | 12 | 975 | event (typed or picked): 25; references (typed or picked): 25; compare (typed or picked): 8; weights = equal: 3; weights = proportional: 2; center = no: 22; center = yes: 3; adjust = holm: 22; adjust = bh: 1; adjust = bonferroni: 1; adjust = none: 1; role predictors: 25; role factors: 25; role product_a: 6; role product_b: 6 |
| `factorial` Two grouping variables (two-way ANOVA) | 15 | 6 | 687 | squares = II: 9; squares = III: 12; compare = none: 9; compare = marginal: 7; compare = simple: 5; focus (typed or picked): 12; weights = equal: 5; weights = proportional: 2; adjust = holm: 14; adjust = bh: 4; adjust = bonferroni: 1; adjust = none: 2 |
| `ancova` ANCOVA / general linear model | 7 | 10 | 397 | mode = ancova: 14; mode = interaction: 3 |
| `batch_correlation` Correlations: one variable with several | 15 | 1 | 255 | method = spearman: 4; method = pearson: 7; method = kendall: 5; adjust = holm: 8; adjust = bh: 4; adjust = bonferroni: 3; adjust = none: 1; spearman_p = permutation: 8; spearman_p = asymptotic: 8 |
| `batch_groups` Groups compared on several outcomes | 14 | 1 | 671 | adjust = holm: 8; adjust = bh: 3; adjust = bonferroni: 2; adjust = none: 2; two_group_method = mannwhitney: 13; two_group_method = welch: 2 |
| `linear_model` Linear model with categorical covariates | 13 | 11 | 773 | reference = first: 22; reference = last: 1; reference = most_frequent: 1; center = no: 21; center = yes: 3; hc3 = no: 21; hc3 = yes: 3; role predictors: 22; role factors: 21; role product_a: 5; role product_b: 5 |
| `mediation` Mediation (structure of PROCESS Model 4) | 11 | 8 | 1,456 | resamples = 5000: 3; resamples = 10000: 1; resamples = 1000: 15; hc3 = no: 16; hc3 = yes: 3; sensitivity = 0: 18; sensitivity = 500: 1; role covariates: 2 |
| `moderation` Moderation (structure of PROCESS Model 1) | 8 | 2 | 827 | center = no: 7; center = mean: 3; hc3 = no: 7; hc3 = yes: 3; sensitivity = 0: 9; sensitivity = 500: 1; role covariates: 2 |
| `conditional_process` Conditional process (structure of PROCESS Model 7 or 14) | 9 | 4 | 1,546 | method = 7: 7; method = 14: 5; resamples = 5000: 2; resamples = 10000: 1; resamples = 1000: 10; center = no: 12; center = mean: 1; hc3 = no: 11; hc3 = yes: 2; sensitivity = 0: 12; sensitivity = 500: 1; role covariates: 3 |
| `planner` How many people | 43 | 26 | 188 | designs, ways and questions: see `manifest.json` |

## Checks of assumptions, and what is said about them

| Check | Scenarios in which its number is compared |
|---|---:|
| Shapiro–Wilk on what is left over | 75 |
| Levene (Brown–Forsythe) | 29 |
| Breusch–Pagan (Koenker) | 56 |
| Cook's distance | 63 |
| Leverage | 41 |
| VIF and GVIF | 68 |
| KMO | 17 |
| Bartlett's test | 17 |
| Parallel analysis | 17 |
| Greenhouse–Geisser ε | 6 |
| Expected counts | 26 |
| Largest residual of a factor model | 11 |
| Equal slopes (ANCOVA) | 24 |
| Johnson–Neyman | 5 |
| Skewness and kurtosis | 26 |
| Floor and ceiling | 7 |
| Unequal spreads corrected (HC3) | 6 |

303 different sentences of warning and advice came with the results (`inventory.json`). That a check notices something does not make a method right for such data.

## Refusals

The engine has 427 sentences with which it refuses. 229 are about a role, an option or an argument, which the page does not offer in that way; 47 guard against a failure of the arithmetic for which no data are known. Of the 151 about data, the lab reaches 129; 0 more are in a test of the program (`inventory.json` names it).

Reached by neither:

- `cronbach`: α needs at least two items and two complete responses.
- `cronbach`: Feldt's interval needs n ≥ 2 and k ≥ 2.
- `omega_bootstrap`: Invalid bootstrap quantiles.
- `factor_exploration`: KMO is undefined: an item has no usable association with the remaining selected items.
- `factor_exploration`: Correlation determinant must be positive.
- `factor_exploration`: EFA produced an improper uniqueness / Heywood-like solution.
- `response_sets`: “{group}” has {len(names)} different values; at most {MAX_GROUPS} groups can stand side by side.
- `response_sets`: The cells of {column} hold {len(labels)} different answers; a question needs 2–{MAX_ANSWERS}.
- `response_sets`: {len(forms)} answers of {column} look the same: “{form}”. Say whether they are one answer.
- `repeated_analysis`: Cannot estimate Greenhouse–Geisser epsilon.
- `logistic_analysis`: The fitting algorithm reported separation or convergence problems. Results would be unreliable.
- `logistic_analysis`: Extreme coefficient/interval suggests unstable estimation or quasi-separation; revise the model.
- `logistic_analysis`: Predicted probabilities are invalid.
- `logistic_model`: The outcome needs exactly two categories; {outcome} has {len(names)}. Recode it first.
- `factorial_anova`: {name} has {len(there)} categories; at most {MAX_CATEGORIES} are supported here.
- `ancova_analysis`: Insufficient residual degrees of freedom.
- `batch_groups`: No rank variation.
- `batch_groups`: Every group needs at least two values.
- `process_models`: Only {valid} of {spec.resamples} bootstrap resamples could be estimated; the model is not stable enough for a bootstrap.
- `posthoc_analysis`: No rank variation for Dunn comparisons.
- `posthoc_analysis`: Post-hoc requires 3 to 8 valid groups.
- `posthoc_analysis`: Each group must contain at least five values.

## Questionnaires

| Family | Forms | Questions | Why |
|---|---:|---|---|
| counselling | 4 | 7, 13, 1, 6 | three levels of branching; one question; codes from 0 |
| psychometrics | 5 | 20, 60, 20, 8, 6 | items of four scales in turn, some keyed the other way; 60 items; only the ends have words |
| organisation | 3 | 10, 12, 2 |  |
| education | 3 | 8, 4, 6 | a section that some never see; a number decides |
| experiment | 3 | 5, 5, 8 | codes from −3 to 3; codes from −3 to 3 |
| before-after | 3 | 10, 3, 3 |  |
| people-analytics | 2 | 4, 6 | negative and zero codes; labels with numbers and spaces |
| ux | 3 | 10, 15, 3 | five pages with the same branch |
| market | 3 | 3, 2, 2 | labels that differ in accents and capitals only; every sign that separates answers elsewhere; codes with gaps: 1, 2, 4, 8 |
| longitudinal | 2 | 21, 5 | 21 questions on seven pages |
| demographic | 2 | 3, 3 | all optional |
| multilingual | 4 | 4, 4, 4, 2 | letters with marks, labels that differ in one of them; letters with marks, labels that differ in one of them; letters with marks, labels that differ in one of them; six scripts |
| several-answers | 4 | 2, 5, 2, 3 | twelve options, the most there can be; names of columns that would meet |
| many-scales | 2 | 18, 120 | six kinds of codes, also with gaps; 120 items of twelve scales |
| mixed | 2 | 10, 11 | every kind of question once |
| limits | 7 | 1, 200, 20, 10, 3, 3, 11 | the most questions there can be; the most pages there can be; each question hangs on the one before; every text as long as it may be; a branch that no answer opens; two halves, everybody sees one |

Kinds of question, and in how many forms: consent 5, date 5, likert5 1, likert7 2, long_text 12, multiple_choice 14, number 19, rating_scale 32, short_text 7, single_choice 15, yes_no 12.

Reasons why a questionnaire is not published: 41 of 41 are reached.

## Known limits of the comparison

- `form/psychometrics/sixty-items`: 60 items: a score takes at most 30
- `form/limits/200-questions`: 200 items: a score takes at most 30
- `descriptive/large-numbers`: a shift of a billion takes digits away
- `explore/n5001`: beyond 5,000 values the p of Shapiro and Wilk is not known, and R does not calculate it
- `regression/exact`: y is a sum of the predictors: what is left over are rounding errors, and so is every test of them
- `logistic/rare`: about one in twelve has the event
