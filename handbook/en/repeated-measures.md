---
title: Three or more repeated measurements
summary: Repeated-measures ANOVA and the Friedman test for the same people on 3–8 occasions.
keywords: repeated measures ANOVA, within subjects, Friedman, sphericity, Greenhouse-Geisser, Kendall W, partial eta squared, longitudinal, occasions
---
Each person has 3–8 values of the same measure, one column per occasion.

## Which test

- **Repeated-measures ANOVA:** the outcome is quantitative. It compares the means of the occasions.
- **Friedman:** the outcome is ordinal. It compares the ranks within each person [@friedman1937].

Both use only people measured on every occasion.

## Sphericity, handled for you

Repeated-measures ANOVA assumes that the differences between occasions vary equally (*sphericity*). The program does not test this and then decide. It always corrects the degrees of freedom by the method of Greenhouse and Geisser [-@gg]. The factor ε says how strong the correction was: 1 means none.

## Example

The sample *Three occasions* holds the stress of 32 invented people before, during and after a course (`stress_before`, `stress_mid`, `stress_after`); one of them misses a value.

> Stress differed between the occasions, *F*({{rm.df1|local}}, {{rm.df2|local}}) = {{rm.f|local}}, *p* {{rm.p|local}} (Greenhouse–Geisser corrected, ε = {{rm.epsilon|local}}), partial η² = {{rm.eta2|local}}, *N* = {{rm.n}}.

For Friedman: χ²({{friedman.df}}, *N* = {{friedman.n}}) = {{friedman.chi2}}, *p* {{friedman.p}}, Kendall’s *W* = {{friedman.w}}.

## Which occasions differ

The program compares every pair of occasions, with paired *t* tests or Wilcoxon tests, and corrects the *p*-values by the method of Holm [-@holm].

> [!NOTE]
> Two factors (for example time and group) need a mixed design, which this program does not have. Comparing the groups at each occasion separately does not answer whether they changed differently.
