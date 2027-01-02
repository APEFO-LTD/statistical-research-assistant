---
title: Tutorial 1: First look at a dataset
summary: Open the sample, confirm the levels, describe the variables and find an unusual value. About 10 minutes.
keywords: tutorial, beginner, practice, sample data, example, first steps, handbook study
---
You will meet the *Handbook study*: {{study.rows}} invented students with {{study.columns}} variables. They answered six items on stress and five on engagement, and they wrote two exams.

## 1. Open the data

1. Press *Open the sample data* at the top of this article. Reading the printed manual? Go to *Data*, choose *Handbook study* under *Sample dataset* and press *Load sample data*.
2. Check the summary: {{study.rows}} rows and {{study.columns}} variables.

## 2. Confirm the measurement levels

1. Look at the suggested levels. Is `works` (0 = no job, 1 = job) nominal? Are the answers `stress_1` to `stress_6` ordinal?
2. Tick *I checked these levels against the questionnaire or codebook*.
3. Press *Use suggestions for unconfirmed variables*.

`student_id` becomes an identifier. The analyses will not offer it.

## 3. Describe several variables at once

1. Go to *Analyze*, choose *All methods* and open *Descriptive statistics of many variables*.
2. Select `age`, `sleep_hours`, `study_hours`, `exam_1` and `exam_2`, and run it.

You should see for `sleep_hours` a mean of {{sleep.mean}} and a standard deviation of {{sleep.sd}}, with {{sleep.n}} values: {{sleep.missing}} students left it empty.

## 4. Find the unusual value

1. Open *Explore distributions* with `study_hours`.
2. One point lies above the rest: {{hours.max}} hours a week. The mean is {{hours.mean}}.

Is it an error? Nothing says so: the value is possible. Keep it, and remember it for later.

> [!TIP]
> Write one sentence for your report now, while you see the numbers: who took part, how old they were and how much they slept. Compare it with the example in [Describing a sample](describe-sample.md).
