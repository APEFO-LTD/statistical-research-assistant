# Statistical definitions

What SAYVIQ calculates, by which formula, under which assumptions, and in which file. Every definition here is the one that the reference scripts in `reference/` calculate again in R, with the numbers in `comparison.csv`. Texts in the program are not part of this document.

## 1. What holds for every method

**Notation.** $n$: people with every value that the method needs. $s$: standard deviation with $n-1$. $\bar x$: mean. $R_i$: rank, equal values share their mean rank. $\Phi$, $t_\nu$, $\chi^2_\nu$, $F_{a,b}$: distributions; $q_{.975}$: the 97.5 per cent point of the one that is named.

**Level.** Tests are two-sided at .05 and intervals have 95 per cent, unless a one-sided test was chosen before the analysis. An interval is always two-sided.

**Missing values.** Complete cases of the variables of one analysis. A matrix of correlations uses the people of each pair; the table of 4.3 can use only people with every value instead, and says which. Nothing is imputed. Every result states how many people were left out.

**Several tests.** The procedures are Holm (1979), Benjamini–Hochberg (1995) and Bonferroni. The family is one table: all pairs, all outcomes or all answers in it. The unadjusted $p$ stands beside the adjusted one. Intervals are individual unless the text says simultaneous.

**Chance in a result.** Permutations and bootstrap samples use a fixed seed, stored with the result, so that the same data give the same number. A permutation $p$ counts the observed order among the drawn ones and is never 0 (Phipson & Smyth, 2010). Percentile limits are quantiles of type 7 (Hyndman & Fan, 1996).

**Effect sizes with an interval** from a non-central distribution: the interval holds every size of the effect with which the observed statistic would be neither among its lowest nor among its highest 2.5 per cent (Smithson, 2003; Steiger, 2004).

**Precision.** Numbers are kept with all digits of double precision and rounded only where they are written. How many of them are right was tried on data whose answer is known by construction (after Simon & Lesage, 1989, and Wampler, 1970), counted as McCullough (1998) counts digits.

**What the program never does.** It does not choose another test because a test of an assumption has a small $p$ (one model is refused for such a reason: 7.3). It does not remove outliers, does not recode items, does not join categories and does not decide a hypothesis.

## 2. Description

### 2.1 One variable (`descriptive`) and many variables (`descriptives_many`)

**Quantitative.** $n$, missing, mean, $s$, standard error $s/\sqrt n$, median, quartiles and the 5th, 10th, 90th and 95th percentiles (type 7: linear between the ordered values), minimum, maximum. Skewness $G_1$ and excess kurtosis $G_2$, corrected for bias (Joanes & Gill, 1998), with $m_k$ the $k$-th central moment with divisor $n$:

$$G_1=\frac{\sqrt{n(n-1)}}{n-2}\,\frac{m_3}{m_2^{3/2}},\qquad G_2=\frac{n-1}{(n-2)(n-3)}\left[(n+1)\left(\frac{m_4}{m_2^{2}}-3\right)+6\right].$$

**Categorical.** Counts and percentages of the people with an answer.

**Code.** `stat_results.py`, `variable_tables.py`. Up to 60 variables in one table, each with its own $n$.

### 2.2 The shape of a distribution (`explore`)

**Normality.** The Shapiro–Wilk $W$ (1965) of the values, or, with groups, of what is left after the group means are subtracted. Algorithm: SciPy's `shapiro` (Royston's AS R94, as in R).

**Spreads.** Levene's test with medians (Brown & Forsythe, 1974): a one-way analysis of variance of $|x_{ij}-\tilde x_j|$.

**Use.** Shown with a boxplot and a normal Q–Q plot as something to look at. No other method reads these $p$-values.

**Refused.** Fewer than 5 values; fewer than 2 or more than 8 groups; a group with fewer than 3 values. **Code.** `explore_analysis.py`.

## 3. Scales and factors

### 3.1 Cronbach's alpha (`alpha`)

Cronbach (1951):

$$\alpha=\frac{k}{k-1}\left(1-\frac{\sum_j s_j^2}{s_{\text{total}}^2}\right)$$

with the interval of Feldt (1965; Feldt et al., 1987): $1-(1-\alpha)\,q$, where $q$ is the 97.5 and the 2.5 per cent point of $F_{n-1,\,(n-1)(k-1)}$. $\alpha$ without each item is shown from four items on.

**Assumptions.** Items of one construct, coded in one direction, with equal loadings (essential tau-equivalence); the interval also takes normal, equally correlated items. **Refused.** Fewer than 3 items or 5 complete people. **Code.** `cronbach.py`, `reliability.py`.

### 3.2 McDonald's omega (`omega`)

McDonald (1999). One factor by maximum likelihood on the Pearson correlations, standardized loadings $\lambda_j$, uniquenesses $\psi_j$:

$$\omega=\frac{(\sum\lambda_j)^2}{(\sum\lambda_j)^2+\sum\psi_j}.$$

The direction of the factor is the one in which the loadings add up to a positive number; an item with a negative loading stays negative and is named. Interval, on request: percentile bootstrap of people (200 or 500 samples, seed 20261103), given when at least 90 per cent of the samples have a valid solution.

**Assumptions.** One factor; linear relations between items treated as quantitative; no correlated errors. **Refused.** Fewer than 3 or more than 12 items, fewer than $\max(30,5k)$ people, a uniqueness at 0 (Heywood case). **Code.** `omega_analysis.py`, `omega_bootstrap.py` (`statsmodels` `Factor`).

### 3.3 Item by item (`item_diagnostics`)

For each item: mean, $s$, $G_1$, $G_2$, the correlation with the sum of the *other* items, $\alpha$ and $\omega$ without it, its loading, the percentages at the lowest and highest answer (marked from 15 per cent on; Terwee et al., 2007). An item with a negative correlation or loading is named as possibly not recoded; nothing is recoded. **Code.** `item_diagnostics.py`.

### 3.4 Principal components and exploratory factors (`factor`)

Pearson correlations of complete people. The researcher chooses the number of components or factors.

- **Is there anything to factor.** Kaiser–Meyer–Olkin measure (Kaiser, 1974) for all and for each item; Bartlett's (1950) test $\chi^2=-(n-1-\tfrac{2k+5}{6})\ln|R|$ with $k(k-1)/2$ degrees of freedom.
- **How many.** Parallel analysis (Horn, 1965; Glorfeld, 1995): the 95th percentile of each eigenvalue of $R$ in 150 samples of independent normal values of the same size (seed 20261103). The eigenvalues are those of the full correlation matrix also when factors, not components, are extracted.
- **Components.** Eigenvectors times the root of the eigenvalues, no rotation.
- **Factors.** Principal axes: squared multiple correlations as first communalities, repeated until they settle. Rotation: none, varimax (Kaiser, 1958) or direct oblimin with $\gamma=0$ (quartimin; Jennrich & Sampson, 1966), both **without Kaiser's normalization**. For oblimin: pattern, structure $P\Phi$ and factor correlations $\Phi$.

The order and the sign of factors have no meaning and can differ from other software. **Refused.** Fewer than 3 or more than 12 items, more than 5 factors, fewer than $\max(60,8k)$ people, a singular matrix. **Code.** `factor_exploration.py`.

## 4. Association

### 4.1 Two variables (`correlation`)

**Pearson.** $r$; $t=r\sqrt{(n-2)/(1-r^2)}$ with $n-2$ degrees of freedom; Fisher's (1915) interval $\tanh\!\big(\operatorname{artanh} r\pm z_{.975}/\sqrt{n-3}\big)$. Assumes a straight relation, independent people and, for the $p$ and the interval, a bivariate normal population.

**Spearman** (1904). $r$ of the ranks. $p$ from 1,999 random orders of one variable (seed 2026) for up to 500 pairs: twice the smaller tail, the observed order counted in each, so never below .001; the result says so when it is reached. Beyond 500 pairs the $t$ distribution. No interval in this method (see 4.3).

**Refused.** Fewer than 5 pairs, a constant. **Code.** `correlation.py`.

### 4.2 A matrix without tests (`matrix`)

Pearson or Spearman coefficients of 2 to 8 variables, each pair with its own $n$. **Code.** `correlation_matrix.py`.

### 4.3 A table with intervals and tests (`correlation_table`) and one variable with several (`batch_correlation`)

**Pearson** as above. **Spearman:** $p$ from $t$ with $n-2$ degrees of freedom (in the table) or by permutation as in 4.1 (one with several; the $t$ version can be chosen); interval: percentile bootstrap of 2,000 samples of pairs, with a seed for each pair of variables. **Kendall's** $\tau_b$ (one with several): corrected for ties (Kendall, 1945); $p$ exact without ties below 50 pairs, otherwise the normal approximation; the same bootstrap interval. All $p$-values of a table are one family. In the table the people are those of each pair, or those with every variable, as chosen. **Code.** `variable_tables.py`, `batch_correlation.py`.

### 4.4 Partial correlation (`partial_correlation`)

The correlation of what is left of $x$ and of $y$ after a linear regression on $k$ control variables; $t$ with $n-2-k$ degrees of freedom; Fisher's interval with $1/\sqrt{n-k-3}$. **Spearman:** the same with the ranks of *all* variables; interval by a percentile bootstrap of rows (2,000 samples, ranked again in each, seed 55).

**Refused.** Controls that determine one another, or $x$ or $y$ (more than $1-10^{-9}$ of the variance); fewer than $k+5$ people. **Code.** `partial_correlation.py`.

## 5. Counts and shares

### 5.1 Two categorical variables (`chi`)

Pearson's (1900) $\chi^2=\sum (O-E)^2/E$ with $(r-1)(c-1)$ degrees of freedom, no continuity correction. Cramér's $V=\sqrt{\chi^2/(n\,(m-1))}$, $m=\min(r,c)$, with the interval of $\sqrt{\lambda/(n(m-1))}$ from the non-central $\chi^2$. In a 2 × 2 table with an expected count below 5 Fisher's exact $p$ stands beside it. **Refused.** Fewer than 10 people, more than 10 categories. **Code.** `chi_square.py`.

### 5.2 One share (`one_proportion`)

Wilson's (1927) interval; the interval of Clopper and Pearson (1934) beside it; against a known share the exact binomial test, whose two-sided $p$ adds up all counts that are not likelier than the observed one. **Code.** `proportions.py`, `categorical_tests.py`.

### 5.3 Two independent shares (`two_proportions`)

Difference $p_1-p_2$ with Newcombe's (1998) hybrid interval (method 10); ratio with Koopman's (1984) score interval; odds ratio with the score interval of Miettinen and Nurminen (1985), variance factor $N/(N-1)$. Test: Fisher's exact test, or the $z$ test with the pooled share. With a 0 in a table the limits that exist are given and the others are named as not available. **Code.** `proportions.py`, `categorical_tests.py`.

### 5.4 The same people, two shares (`mcnemar`)

McNemar (1947): $b$ people changed to the category and $c$ from it. Exact binomial test of $b$ out of $b+c$ (default), mid-$p$, $\chi^2=(b-c)^2/(b+c)$, or with the correction $(|b-c|-1)^2/(b+c)$. The change of the share with Newcombe's (1998) interval for pairs (method 10, with his correction of $\varphi$); $b/c$ with the limits of the exact test. **Refused.** More than two categories. **Code.** `categorical_tests.py`.

### 5.5 A distribution against an expected one (`goodness_of_fit`)

$\chi^2=\sum (O-E)^2/E$ with $k-1$ degrees of freedom, or its $p$ from 10,000 random samples of the expected distribution (seed 55). Cohen's (1988) $w=\sqrt{\chi^2/n}$ with its interval. The expected shares are always stated by the researcher, also when they are equal. **Code.** `categorical_tests.py`.

### 5.6 A question with several answers (`multiple_response`)

Percentages of people (with Wilson's interval) and of all answers given. **Groups:** for each answer Pearson's $\chi^2$ of selected or not by group, with $V$; all answers together (multiple marginal independence; Agresti & Liu, 1999) by the sum of these $\chi^2$ with the second-order correction of Rao and Scott as in Bilder and Loughin (2004), or by 10,000 random divisions of the people into groups (seed 55). **Code.** `response_sets.py`, `response_tests.py`.

## 6. Means and ranks of groups

### 6.1 One sample against a value (`one_sample`)

- **$t$ test:** $t=(\bar x-\mu_0)/(s/\sqrt n)$; Cohen's $d=(\bar x-\mu_0)/s$ with the interval from the non-central $t$.
- **Wilcoxon signed ranks** (1945): values equal to $\mu_0$ are left out; $p$ is exact from all signs of the observed ranks, equal ranks included, up to 400 values, then the normal approximation corrected for ties. Median of the averages of two values (Hodges & Lehmann, 1963) with its interval. Rank-biserial $r=2W^+/\sum R-1$ with an interval from leaving out one value at a time, on the logit scale of $(r+1)/2$.
- **Sign test:** exact binomial; median with the interval of the ordered values.

**Refused.** Fewer than 3 values ($t$) or 5 that differ from $\mu_0$ (ranks and signs). **Code.** `one_sample.py`.

### 6.2 Two independent groups (`groups`)

**Welch's $t$ test** (1947):

$$t=\frac{\bar x_1-\bar x_2}{\sqrt{s_1^2/n_1+s_2^2/n_2}},\qquad \nu=\frac{(s_1^2/n_1+s_2^2/n_2)^2}{\frac{(s_1^2/n_1)^2}{n_1-1}+\frac{(s_2^2/n_2)^2}{n_2-1}}$$

with the interval of the difference. Student's test with a pooled variance is not offered. Effect size: Hedges' $g=J\,(\bar x_1-\bar x_2)/s_{\text{pooled}}$, $J=1-3/(4N-9)$ (Hedges, 1981). Its interval is that of $\delta$ from the non-central $t$ with $N-2$ degrees of freedom; it assumes equal variances and is **not** multiplied by $J$.

**Mann–Whitney.** $U$ (1947); exact without ties when the smaller group has up to 8 people, otherwise the normal approximation with corrections for ties and continuity. Rank-biserial $r=2U/(n_1n_2)-1=P(A>B)-P(B>A)$, with DeLong's (1988) variance on the logit scale. It is a statement about order, not about medians.

**Refused.** Fewer than 3 people in a group. **Code.** `group_comparison.py`, `effect_intervals.py`.

### 6.3 Three to eight groups (`omnibus`), and which of them differ

| Test | Statistic | Effect size | Pairs |
|:--|:--|:--|:--|
| Analysis of variance | $F_{k-1,\,n-k}$ | $\eta^2=SS_b/SS_t$, interval of $\lambda/(\lambda+n)$ from the non-central $F$ | Tukey–Kramer (Kramer, 1956), simultaneous intervals |
| Welch's analysis of variance (1951) | Welch's $F$ | $\eta^2$ as a description, no interval | Games–Howell (1976), simultaneous intervals |
| Kruskal–Wallis (1952), corrected for ties | $H\sim\chi^2_{k-1}$ | $\varepsilon^2=(H-k+1)/(n-k)$, not below 0, no interval | Dunn (1964) with all ranks, Holm |

With a group of fewer than 5 people the $p$ of Kruskal–Wallis comes from 9,999 random divisions (seed 36), with the approximation beside it. The pairs are calculated when the researcher asks for them; they do not depend on the $p$ of the first test.

**Refused.** Fewer than 5 people per group for means and for all pairs, fewer than 2 for ranks. **Code.** `omnibus_analysis.py`, `posthoc_analysis.py` (SciPy `tukey_hsd`).

### 6.4 Several outcomes, one grouping (`batch_groups`)

Two groups: 6.2 for every outcome. Three to eight: Kruskal–Wallis, with $\varepsilon^2=(H-k+1)/(n-k)$ under the name $\eta^2_H$ and $\varepsilon^2_R=H/(n-1)$. The outcomes are one family. Dunn's pairs are shown for the outcomes whose adjusted $p$ is below .05. **Code.** `batch_groups.py`.

### 6.5 Two grouping variables (`factorial`)

Least squares with a mean for every combination. Type II: each variable after the other, without the interaction. Type III: each after the other and the interaction, with sum-to-zero columns. The researcher chooses. All $F$ against the mean square within the combinations. Partial $\eta^2=SS/(SS+SS_w)$ with the interval of $\lambda/(\lambda+n)$. Means averaged *equally* or *as often as the categories occur*, or within the other variable; their differences with $t$ intervals and an adjusted $p$ (one family). Levene's test with medians beside it. **Refused.** A combination with fewer than 2 people. **Code.** `factorial_anova.py`, `model_design.py`.

### 6.6 The same people twice (`paired`)

**$t$ test** of the changes; $d_z=\bar d/s_d$ with the interval from the non-central $t$ with $n-1$ degrees of freedom. **Wilcoxon signed ranks,** zeros left out: exact for up to 50 changes without ties and zeros and for up to 13 pairs in any case, otherwise the normal approximation corrected for ties (the rule of SciPy, `method="auto"`); the statistic is the smaller rank sum; matched-pairs rank-biserial $r$ with the interval of 6.1. **Refused.** Fewer than 5 pairs, or 5 changes that are not 0. **Code.** `paired_analysis.py`.

### 6.7 The same people three to eight times (`repeated`)

**Analysis of variance** within people, $F=MS_{\text{time}}/MS_{\text{time}\times\text{person}}$. The $p$ that is reported *always* has both degrees of freedom multiplied by the $\hat\varepsilon$ of Greenhouse and Geisser (1959; Box, 1954); no test of sphericity decides about it. Partial $\eta^2$ without an interval. Pairs: paired $t$ tests, $d_z$, Holm. **Friedman's** test (1937) corrected for ties, Kendall's $W=\chi^2/(n(k-1))$; pairs: Wilcoxon signed ranks, Holm. **Refused.** Fewer than 8 people. **Code.** `repeated_analysis.py`.

## 7. Models

### 7.1 Can the coefficients be told apart

Every model refuses a predictor that the constant and the predictors before it determine, exactly or but for its rounding: when less than $10^{-7}$ of the length of its column is left over by them. This is the rule of R's `lm`, which gives such a column no coefficient. The variance inflation factor $1/(1-R_j^2)$ is shown for the rest, with a remark above 5. **Code.** `model_design.py`.

### 7.2 Linear regression (`regression`, `linear_model`)

Least squares; $R^2$, adjusted $R^2$, $F$; $t$ tests and intervals of the coefficients with $n-p$ degrees of freedom. On request standard errors HC3 (MacKinnon & White, 1985; Long & Ervin, 2000): $(X'X)^{-1}X'\operatorname{diag}\!\big(e_i^2/(1-h_i)^2\big)X(X'X)^{-1}$. Beside it: Shapiro–Wilk on the residuals, the studentized Breusch–Pagan test (Koenker, 1981), the number of people with Cook's $D>4/n$ and, in `linear_model`, with leverage above $2p/n$. None of them changes the analysis.

`linear_model` also has categories as 0/1 columns against a reference category, one product of two predictors, centring on request, standardized coefficients $b\,s_x/s_y$ of the quantitative predictors, and for each categorical predictor and the product the change of $R^2$, its $F$ and Cohen's $f^2=\Delta R^2/(1-R^2)$; with HC3 also Wald's $F$.

**Refused.** `regression`: more than 5 predictors, fewer than $\max(15,5(k+1))$ people. `linear_model`: more than 10 quantitative and 4 categorical predictors, a variable with more than 12 categories, fewer than $\max(15,5p)$ people. **Code.** `regression_analysis.py`, `linear_model.py` (`statsmodels` `OLS`).

### 7.3 Analysis of covariance (`ancova`)

Group (2 to 6) and 1 to 3 covariates centred at their means. $F$ of the group against the model without it, partial $\eta^2$, adjusted means at the means of the covariates with intervals, all pairs with Holm's adjusted $p$ and individual intervals. **The model with equal slopes is refused when the products of group and covariates have $p<.05$ together**; the model with the products is then offered, in which the means hold at the means of the covariates. Shapiro–Wilk and Brown–Forsythe on the residuals beside it.

**Refused.** Fewer than 8 people in a group, fewer than $\max(40,6k(q+1))$ in all. **Code.** `ancova_analysis.py`.

### 7.4 Logistic regression (`logistic`, `logistic_model`)

$$\ln\frac{P(\text{event})}{1-P(\text{event})}=b_0+\sum_j b_jx_j$$

by maximum likelihood; Wald's $z$ and intervals, exponentiated for the odds ratios; likelihood ratio $\chi^2$ of the model, McFadden's $R^2$, AIC, and the area under the ROC curve in the same sample (Hanley & McNeil, 1982).

**Separation.** Before the model is estimated, a linear programme looks for a combination of the predictors that splits the outcomes (Albert & Anderson, 1984). If there is one, the estimates are infinite and the analysis is refused with the names of the predictors. `logistic` also refuses when the log-odds at the means, or the effect of one standard deviation of what a predictor has of its own, has a limit beyond ±22.

`logistic_model` has categories against a reference category that the researcher names, one product, likelihood ratio tests of each predictor (together with its product), the generalized variance inflation factor (Fox & Monette, 1992), and on request the adjusted percentages of one categorical predictor with odds ratios between its categories. It warns when the standard error of a log odds ratio, per standard deviation or against the reference category, is above 2.

**Refused.** `logistic`: fewer than $\max(50,12(k+1))$ people or $\max(10,5k)$ in the rarer outcome. `logistic_model`: fewer than 10 people or 5 for each column in the rarer outcome, more than 24 columns. **Code.** `logistic_analysis.py` (`statsmodels` `Logit`), `logistic_model.py` (Newton's method).

### 7.5 Mediation, moderation and both (`mediation`, `moderation`, `conditional_process`)

Least-squares regressions as in Hayes (2022), with up to 4 mediators side by side and 8 covariates in every equation; HC3 on request.

| Model | Equations | Quantity |
|:--|:--|:--|
| 4 (`mediation`) | $M_j=i_j+a_jX+\ldots$; $Y=i+c'X+\sum b_jM_j+\ldots$ | indirect $a_jb_j$, their sum, direct $c'$, total $c$ |
| 1 (`moderation`) | $Y=i+b_1X+b_2W+b_3XW+\ldots$ | effect of $X$ at $W$: $b_1+b_3W$ |
| 7 | $M_j=i_j+a_{1j}X+a_{2j}W+a_{3j}XW+\ldots$ | $(a_{1j}+a_{3j}W)\,b_j$, index $a_{3j}b_j$ (Hayes, 2015) |
| 14 | $Y=i+c'X+\sum(b_{1j}M_j+b_{3j}M_jW)+b_2W+\ldots$ | $a_j(b_{1j}+b_{3j}W)$, index $a_jb_{3j}$ |

**Indirect effects** have a percentile bootstrap interval of people (5,000 samples by default, 1,000 or 10,000 on request, seed 37066; Preacher & Hayes, 2008) and no $p$; the standardized one is multiplied by $s_X/s_Y$ of each sample. **Effects at values of $W$:** the mean and one $s$ below and above, and the 16th, 50th and 84th percentiles; with two values of $W$, these two; standard errors from the covariances of the coefficients. **Johnson–Neyman** (Bauer & Curran, 2005): the values of $W$ within the data at which $p=.05$. On request a simulation shows the power for assumed effects at the size of the sample.

**Assumptions.** Those of 7.2 for every equation, and for a causal reading no unmeasured common causes of $X$, $M$ and $Y$ and the right order in time, which the data cannot show. The program calls the effects statistical. **Refused.** Fewer than $\max(20,5p)$ complete people. **Code.** `process_models.py`.

## 8. How many people (`planner`)

| Design | Power |
|:--|:--|
| One mean, paired means | non-central $t$ with $n-1$ degrees of freedom |
| Two means | non-central $t$ with Welch's $\nu$ at the assumed spreads and sizes |
| Correlation | exact for a bivariate normal population: the non-central $t$ averaged over the $\chi$ distribution of the spread of $x$ |
| 3 to 12 means | non-central $F$, $\lambda=f^2N$, equal groups |
| One share | exact binomial test, every possible count |
| Two shares | Fisher's exact test, every possible pair of counts; or the $z$ test by its normal approximation |
| Two shares of the same people | McNemar's exact test, every number of changes |

Three questions: how many people reach the power; which effect a given number can find; how many make the interval as narrow as wanted. The power of an exact test goes up and down as people are added; the number given is the one from which on it stays at the goal in the sizes looked at (5 per cent and at least 12 beyond the crossing). People to recruit: $\lceil n/(1-\text{loss})\rceil$ in each group. No power is calculated from an observed effect (Hoenig & Heisey, 2001). **Code.** `sample_planning.py`.

## 9. References

Checked at Crossref, except books and reports without a DOI.

- Agresti, A., & Liu, I.-M. (1999). Modeling a categorical variable allowing arbitrarily many category choices. *Biometrics*, *55*(3), 936–943. https://doi.org/10.1111/j.0006-341X.1999.00936.x
- Albert, A., & Anderson, J. A. (1984). On the existence of maximum likelihood estimates in logistic regression models. *Biometrika*, *71*(1), 1–10. https://doi.org/10.1093/biomet/71.1.1
- Bartlett, M. S. (1950). Tests of significance in factor analysis. *British Journal of Statistical Psychology*, *3*(2), 77–85. https://doi.org/10.1111/j.2044-8317.1950.tb00285.x
- Bauer, D. J., & Curran, P. J. (2005). Probing interactions in fixed and multilevel regression: Inferential and graphical techniques. *Multivariate Behavioral Research*, *40*(3), 373–400. https://doi.org/10.1207/s15327906mbr4003_5
- Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: A practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society: Series B (Methodological)*, *57*(1), 289–300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
- Bilder, C. R., & Loughin, T. M. (2004). Testing for marginal independence between two categorical variables with multiple responses. *Biometrics*, *60*(1), 241–248. https://doi.org/10.1111/j.0006-341X.2004.00147.x
- Box, G. E. P. (1954). Some theorems on quadratic forms applied in the study of analysis of variance problems, II. *The Annals of Mathematical Statistics*, *25*(3), 484–498. https://doi.org/10.1214/aoms/1177728717
- Brown, M. B., & Forsythe, A. B. (1974). Robust tests for the equality of variances. *Journal of the American Statistical Association*, *69*(346), 364–367. https://doi.org/10.1080/01621459.1974.10482955
- Clopper, C. J., & Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika*, *26*(4), 404–413. https://doi.org/10.1093/biomet/26.4.404
- Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2nd ed.). Routledge. https://doi.org/10.4324/9780203771587
- Cronbach, L. J. (1951). Coefficient alpha and the internal structure of tests. *Psychometrika*, *16*(3), 297–334. https://doi.org/10.1007/BF02310555
- DeLong, E. R., DeLong, D. M., & Clarke-Pearson, D. L. (1988). Comparing the areas under two or more correlated receiver operating characteristic curves: A nonparametric approach. *Biometrics*, *44*(3), 837–845. https://doi.org/10.2307/2531595
- Dunn, O. J. (1964). Multiple comparisons using rank sums. *Technometrics*, *6*(3), 241–252. https://doi.org/10.1080/00401706.1964.10490181
- Feldt, L. S. (1965). The approximate sampling distribution of Kuder–Richardson reliability coefficient twenty. *Psychometrika*, *30*(3), 357–370. https://doi.org/10.1007/BF02289499
- Feldt, L. S., Woodruff, D. J., & Salih, F. A. (1987). Statistical inference for coefficient alpha. *Applied Psychological Measurement*, *11*(1), 93–103. https://doi.org/10.1177/014662168701100107
- Fisher, R. A. (1915). Frequency distribution of the values of the correlation coefficient in samples from an indefinitely large population. *Biometrika*, *10*(4), 507–521. https://doi.org/10.1093/biomet/10.4.507
- Fox, J., & Monette, G. (1992). Generalized collinearity diagnostics. *Journal of the American Statistical Association*, *87*(417), 178–183. https://doi.org/10.1080/01621459.1992.10475190
- Friedman, M. (1937). The use of ranks to avoid the assumption of normality implicit in the analysis of variance. *Journal of the American Statistical Association*, *32*(200), 675–701. https://doi.org/10.1080/01621459.1937.10503522
- Games, P. A., & Howell, J. F. (1976). Pairwise multiple comparison procedures with unequal *N*'s and/or variances: A Monte Carlo study. *Journal of Educational Statistics*, *1*(2), 113–125. https://doi.org/10.3102/10769986001002113
- Glorfeld, L. W. (1995). An improvement on Horn's parallel analysis methodology for selecting the correct number of factors to retain. *Educational and Psychological Measurement*, *55*(3), 377–393. https://doi.org/10.1177/0013164495055003002
- Greenhouse, S. W., & Geisser, S. (1959). On methods in the analysis of profile data. *Psychometrika*, *24*(2), 95–112. https://doi.org/10.1007/BF02289823
- Hanley, J. A., & McNeil, B. J. (1982). The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology*, *143*(1), 29–36. https://doi.org/10.1148/radiology.143.1.7063747
- Hayes, A. F. (2015). An index and test of linear moderated mediation. *Multivariate Behavioral Research*, *50*(1), 1–22. https://doi.org/10.1080/00273171.2014.962683
- Hayes, A. F. (2022). *Introduction to mediation, moderation, and conditional process analysis: A regression-based approach* (3rd ed.). Guilford Press.
- Hedges, L. V. (1981). Distribution theory for Glass's estimator of effect size and related estimators. *Journal of Educational Statistics*, *6*(2), 107–128. https://doi.org/10.3102/10769986006002107
- Hodges, J. L., Jr., & Lehmann, E. L. (1963). Estimates of location based on rank tests. *The Annals of Mathematical Statistics*, *34*(2), 598–611. https://doi.org/10.1214/aoms/1177704172
- Hoenig, J. M., & Heisey, D. M. (2001). The abuse of power: The pervasive fallacy of power calculations for data analysis. *The American Statistician*, *55*(1), 19–24. https://doi.org/10.1198/000313001300339897
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, *6*(2), 65–70. https://www.jstor.org/stable/4615733
- Horn, J. L. (1965). A rationale and test for the number of factors in factor analysis. *Psychometrika*, *30*(2), 179–185. https://doi.org/10.1007/BF02289447
- Hyndman, R. J., & Fan, Y. (1996). Sample quantiles in statistical packages. *The American Statistician*, *50*(4), 361–365. https://doi.org/10.1080/00031305.1996.10473566
- Jennrich, R. I., & Sampson, P. F. (1966). Rotation for simple loadings. *Psychometrika*, *31*(3), 313–323. https://doi.org/10.1007/BF02289465
- Joanes, D. N., & Gill, C. A. (1998). Comparing measures of sample skewness and kurtosis. *Journal of the Royal Statistical Society: Series D (The Statistician)*, *47*(1), 183–189. https://doi.org/10.1111/1467-9884.00122
- Kaiser, H. F. (1958). The varimax criterion for analytic rotation in factor analysis. *Psychometrika*, *23*(3), 187–200. https://doi.org/10.1007/BF02289233
- Kaiser, H. F. (1974). An index of factorial simplicity. *Psychometrika*, *39*(1), 31–36. https://doi.org/10.1007/BF02291575
- Kendall, M. G. (1945). The treatment of ties in ranking problems. *Biometrika*, *33*(3), 239–251. https://doi.org/10.1093/biomet/33.3.239
- Koenker, R. (1981). A note on studentizing a test for heteroscedasticity. *Journal of Econometrics*, *17*(1), 107–112. https://doi.org/10.1016/0304-4076(81)90062-2
- Koopman, P. A. R. (1984). Confidence intervals for the ratio of two binomial proportions. *Biometrics*, *40*(2), 513–517. https://doi.org/10.2307/2531405
- Kramer, C. Y. (1956). Extension of multiple range tests to group means with unequal numbers of replications. *Biometrics*, *12*(3), 307–310. https://doi.org/10.2307/3001469
- Kruskal, W. H., & Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. *Journal of the American Statistical Association*, *47*(260), 583–621. https://doi.org/10.1080/01621459.1952.10483441
- Long, J. S., & Ervin, L. H. (2000). Using heteroscedasticity consistent standard errors in the linear regression model. *The American Statistician*, *54*(3), 217–224. https://doi.org/10.1080/00031305.2000.10474549
- MacKinnon, J. G., & White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. *Journal of Econometrics*, *29*(3), 305–325. https://doi.org/10.1016/0304-4076(85)90158-7
- Mann, H. B., & Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. *The Annals of Mathematical Statistics*, *18*(1), 50–60. https://doi.org/10.1214/aoms/1177730491
- McCullough, B. D. (1998). Assessing the reliability of statistical software: Part I. *The American Statistician*, *52*(4), 358–366. https://doi.org/10.1080/00031305.1998.10480597
- McDonald, R. P. (1999). *Test theory: A unified treatment*. Lawrence Erlbaum Associates.
- McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, *12*(2), 153–157. https://doi.org/10.1007/BF02295996
- Miettinen, O., & Nurminen, M. (1985). Comparative analysis of two rates. *Statistics in Medicine*, *4*(2), 213–226. https://doi.org/10.1002/sim.4780040211
- Newcombe, R. G. (1998). Improved confidence intervals for the difference between binomial proportions based on paired data. *Statistics in Medicine*, *17*(22), 2635–2650. https://doi.org/10.1002/(SICI)1097-0258(19981130)17:22<2635::AID-SIM954>3.0.CO;2-C
- Newcombe, R. G. (1998). Interval estimation for the difference between independent proportions: Comparison of eleven methods. *Statistics in Medicine*, *17*(8), 873–890. https://doi.org/10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I
- Pearson, K. (1900). On the criterion that a given system of deviations from the probable in the case of a correlated system of variables is such that it can be reasonably supposed to have arisen from random sampling. *The London, Edinburgh, and Dublin Philosophical Magazine and Journal of Science*, *50*(302), 157–175. https://doi.org/10.1080/14786440009463897
- Phipson, B., & Smyth, G. K. (2010). Permutation *P*-values should never be zero: Calculating exact *P*-values when permutations are randomly drawn. *Statistical Applications in Genetics and Molecular Biology*, *9*(1), Article 39. https://doi.org/10.2202/1544-6115.1585
- Preacher, K. J., & Hayes, A. F. (2008). Asymptotic and resampling strategies for assessing and comparing indirect effects in multiple mediator models. *Behavior Research Methods*, *40*(3), 879–891. https://doi.org/10.3758/BRM.40.3.879
- Shapiro, S. S., & Wilk, M. B. (1965). An analysis of variance test for normality (complete samples). *Biometrika*, *52*(3–4), 591–611. https://doi.org/10.1093/biomet/52.3-4.591
- Simon, S. D., & Lesage, J. P. (1989). Assessing the accuracy of ANOVA calculations in statistical software. *Computational Statistics & Data Analysis*, *8*(3), 325–332. https://doi.org/10.1016/0167-9473(89)90048-0
- Smithson, M. (2003). *Confidence intervals*. SAGE. https://doi.org/10.4135/9781412983761
- Spearman, C. (1904). The proof and measurement of association between two things. *The American Journal of Psychology*, *15*(1), 72–101. https://doi.org/10.2307/1412159
- Steiger, J. H. (2004). Beyond the *F* test: Effect size confidence intervals and tests of close fit in the analysis of variance and contrast analysis. *Psychological Methods*, *9*(2), 164–182. https://doi.org/10.1037/1082-989X.9.2.164
- Terwee, C. B., Bot, S. D. M., de Boer, M. R., van der Windt, D. A. W. M., Knol, D. L., Dekker, J., Bouter, L. M., & de Vet, H. C. W. (2007). Quality criteria were proposed for measurement properties of health status questionnaires. *Journal of Clinical Epidemiology*, *60*(1), 34–42. https://doi.org/10.1016/j.jclinepi.2006.03.012
- Wampler, R. H. (1970). A report on the accuracy of some widely used least squares computer programs. *Journal of the American Statistical Association*, *65*(330), 549–565. https://doi.org/10.1080/01621459.1970.10481103
- Welch, B. L. (1947). The generalization of ‘Student's’ problem when several different population variances are involved. *Biometrika*, *34*(1–2), 28–35. https://doi.org/10.1093/biomet/34.1-2.28
- Welch, B. L. (1951). On the comparison of several mean values: An alternative approach. *Biometrika*, *38*(3–4), 330–336. https://doi.org/10.1093/biomet/38.3-4.330
- Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin*, *1*(6), 80–83. https://doi.org/10.2307/3001968
- Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, *22*(158), 209–212. https://doi.org/10.1080/01621459.1927.10502953
