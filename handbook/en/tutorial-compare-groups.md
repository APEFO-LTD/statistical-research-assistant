---
title: Tutorial 3: Compare two groups, then three
summary: A question, a recommended method, a result with its interval, and the pairwise comparisons. About 15 minutes.
keywords: tutorial, t test, Welch, ANOVA, Games-Howell, compare groups, practice, handbook study
---
## 1. Two groups

*Did on-site and online students reach different marks in the second exam?*

1. Open the sample *Handbook study* and confirm the levels as in [Tutorial 1](tutorial-first-look.md).
2. Go to *Analyze*, stay with *By question* and choose *Compare groups*.
3. Choose `exam_2` as the outcome and `course_format` as the group variable.
4. Read why the program recommends Welch’s *t* test.
5. Confirm that the groups are independent and that you reviewed the distributions, and run it.

You should see *t*({{welch.df}}) = {{welch.t}}, *p* {{welch.p}}, a mean difference of {{welch.diff}} points with a 95% CI from {{welch.low}} to {{welch.high}}, and *g* = {{welch.g}}.

Say it in one sentence before you read on. Did you name the direction and the units? Compare with [Two independent groups](two-groups.md).

## 2. Three groups

*Do the students of the three faculties study a different number of hours?*

1. Choose *Compare groups* again, now with `study_hours` and `faculty`.
2. Confirm the design and run Welch’s ANOVA: *F*({{anova.df1}}, {{anova.df2}}) = {{anova.f}}, *p* {{anova.p}}.
3. On the result open *Tables* and press *Run post-hoc comparisons*.

Engineering differs from both other faculties. Business and social sciences do not differ significantly (*p* {{gh.bs_p}}).

## 3. The unusual value

In Tutorial 1 you found a student with {{hours.max}} study hours, an engineering student. Would the conclusion change without this person? The program has no filter for single rows, so make a second file:

1. On *Data* open *Export* and save the sample as an Excel workbook.
2. Open the workbook in a spreadsheet program. On the sheet *Data* delete the row with {{hours.max}} in `study_hours`, and save the file under a new name.
3. Open the new file here. It has {{without.n}} rows, and the levels you confirmed come with it.
4. Repeat *Compare groups* with `study_hours` and `faculty`, and the post-hoc comparisons.

Welch’s *F* is now {{without.f}}, and the same two pairs differ. Now you can write that the conclusion does not depend on one person.
