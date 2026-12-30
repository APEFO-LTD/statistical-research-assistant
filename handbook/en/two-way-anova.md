---
title: Two grouping variables at once
summary: Two-way ANOVA: the difference by each variable, whether one difference depends on the other, and what Type II and Type III mean.
keywords: two-way ANOVA, factorial ANOVA, two factors, interaction, main effect, simple effects, Type II, Type III, sums of squares, unequal groups, estimated marginal means, partial eta squared
---
Use a two-way ANOVA when a quantitative outcome is compared by two grouping variables, such as faculty and course format. It answers three questions. Does the outcome differ by the first variable? Does it differ by the second? And does one difference depend on the other? The last one is the *interaction*, and two separate tests cannot answer it.

On the *Analyze* page choose *Compare groups* and add a *second group variable*.

## Read the interaction first

Suppose that online students score lower in one faculty and the same in another. Then no single difference between the formats exists, and a sentence about the format has to name the faculty. If the difference is about the same everywhere, one average difference describes the data well.

- **With an interaction** compare the categories within each category of the other variable. These comparisons are called *simple effects*.
- **Without one** the averages are enough. A non-significant interaction does not prove that there is none: finding an interaction takes many more people than finding a difference.

> [!WARNING]
> *Significant in one group but not in the other* is no interaction. Only the test of the interaction compares the two differences [@gelman2006].

## Type II or Type III

The program asks for the kind of the *sums of squares* and does not choose it for you. When every combination has the same number of people, both kinds give the same result. Otherwise they answer different questions:

| Kind | What is tested | When it fits |
|---|---|---|
| Type II | Each variable after the other one, as if there were no interaction | You ask about each variable and expect no interaction; it then finds differences more easily [@langsrud2003] |
| Type III | Each variable after the other one and the interaction; every combination counts the same | You ask about an average in which every group has the same weight; SPSS uses it by default |

Decide before you see the result, and name the type in the report. The test of the interaction is the same in both.

## Example

The *Handbook study*: outcome `exam_2`, group variables `faculty` and `course_format`, Type III.

> Exam marks differed by course format, *F*(1, {{two.error}}) = {{two.format_f|local}}, *p* {{two.format_p|local}}, partial η² = {{two.format_eta|local}}, 95% CI [{{two.format_low|local}}, {{two.format_high|local}}], and by faculty, *F*(2, {{two.error}}) = {{two.faculty_f|local}}, *p* {{two.faculty_p|local}}, partial η² = {{two.faculty_eta|local}}, 95% CI [{{two.faculty_low|local}}, {{two.faculty_high|local}}]. The interaction was not significant, *F*(2, {{two.error}}) = {{two.both_f|local}}, *p* {{two.both_p|local}}, partial η² = {{two.both_eta|local}}, 95% CI [{{two.both_low|local}}, {{two.both_high|local}}]. Averaged over the faculties, on-site students scored {{two.gap|local}} points higher than online students, 95% CI [{{two.gap_low|local}}, {{two.gap_high|local}}].

Within the faculties the difference was {{two.social_gap}} points in the social sciences (*p* {{two.social_p}}), {{two.business_gap}} in business (*p* {{two.business_p}}) and {{two.engineering_gap}} in engineering (*p* {{two.engineering_p}}; Holm’s correction). It would be wrong to write that the format matters in the social sciences only: the interaction, which compares these three differences, is not significant.

## Which means are compared

*Comparison of means* adds estimated means and the differences between them:

- **Averaged over the other variable.** You say how: every category with the same weight, or as often as it occurs in your data. The first answers a question about the categories themselves, the second one about people like yours [@searle1980].
- **Within each category of the other variable.** Choose it when the interaction is your question.

All differences in one table are one family and are corrected together. Their intervals are not corrected.

## How to read it

- *Partial η²* is the share of the variance that a variable explains after the other effects are taken out. It is not the η² of a one-way ANOVA, and the values do not add up to 100%.
- The 95% interval can begin at 0 although *p* is below .05, because the *F* test matches the 90% interval [@steiger2004].
- In the figure, lines that run side by side mean no interaction in your sample. Lines that cross or spread suggest one; the test says whether chance alone could have made it.

## What it needs

- 2–6 groups in each variable and at least two people in every combination. If nobody is in a combination, the program stops and says so; join categories.
- Different people in all combinations. A group variable together with repeated measurements needs a mixed model, which this program does not have.
- Similar spreads. The program shows Levene’s test and says when the combinations are very unequal in size, because then unequal spreads do more harm.
- No covariate. For two grouping variables with a covariate take *Linear model with categorical covariates*.
