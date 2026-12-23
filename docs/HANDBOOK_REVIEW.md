# Research Handbook: review record

The corrections of version 1.1 (2026-12-23), from 16 later findings, are in [HANDBOOK_CORRECTIONS.md](HANDBOOK_CORRECTIONS.md).

One independent, read-only review of the milestone on 2026-12-22, at commit `28c3cbb`, by a second language model. It is not a review by a statistician, a university or a native speaker. Its scope: scientific accuracy, usability for students, and the academic requirements. It reported no blocking finding, 8 major and 17 minor ones.

Every finding was checked against the code, the documents of the universities and the engine's numbers before anything was changed. Accepted corrections were made once, in English, Latvian and Russian. There was no second review.

| # | Severity | Where | Finding | Outcome |
|---|---|---|---|---|
| 1 | Major | Requirements, LU biology | Three rules were missing: tests behind claims, marked differences and *n*, no AI | Added (PDF pp. 4, 9, 13–14). The guide *recommends* *n* on charts and percentages without decimals, and is quoted so |
| 2 | Major | Requirements, LU ESZF | A reference to AI use is mandatory; the paraphrase only named the guidelines | Corrected (PDF pp. 12–13) |
| 3 | Major | Requirements, RTU IEVF | The duty to describe and cite AI use was missing | Corrected (PDF pp. 18, 25–26) |
| 4 | Major | *Effect sizes*, *Report wording* | After Kruskal–Wallis the program reports (*H* − *k* + 1)/(*N* − *k*), which is η²H; the Handbook called it ε² | The Handbook names η²H and its formula, and says that textbooks use ε² for another one. The program's own label *Rank ε²* is unchanged: `STAGE36_STATISTICAL_VALIDATION.md`, point 6, leaves it to a separate, reviewed change, because saved reports carry it |
| 5 | Major | *ANCOVA* | The example adjusted for an exam that could itself follow from the course format | The article now states the assumption that makes the adjustment fair, and what happens without it |
| 6 | Major | *Tutorial 3*, last part | A student has no file from which to delete a row | Rewritten as four steps and walked through with the program's own export and import (`test_tutorial_3_without_the_unusual_value`). The finding said the levels must be confirmed again; they need not: the workbook's codebook keeps them |
| 7 | Major | Profile design | Stored values had lost *usually*, *preferably*, exceptions and the difference between a rule and an example | `terms` added to the data and its test; the checklist never says *not met* |
| 8 | Major | *Glossary* | Degrees of freedom, residual, rank, bootstrap and construct were used but not explained | Added; *Two independent groups* explains the decimal *df* where it first appears |
| 9 | Minor | *Logistic regression* | Two-valued predictors are refused; the limits were vague | The article says so and gives the program's exact limits |
| 10 | Minor | *Item analysis* | The 15% convention belongs to total scores | Said in the article |
| 11 | Minor | *Linear regression* | "Close to 0" read a wide interval as a small effect | The interval is shown and called uncertain |
| 12 | Minor | *Moderation* | Simple slopes and Johnson–Neyman differ for a two-valued moderator | Corrected |
| 13 | Minor | *Many tests* | One position in an open debate was stated as settled | Corrected |
| 14 | Minor | Requirements, RSU 2025 | Responsibility for plagiarism was left out | Added (clause 25) |
| 15 | Minor | Requirements, DU nursing | A condition and the significance values were dropped | Added (PDF p. 49). The finding doubted that the form is the reviewer's; it is (appendix 15) |
| 16 | Minor | Requirements, DU psychology | Single spacing "unlike APA" and black-and-white figures were missing | Added (PDF pp. 15–16) |
| 17 | Minor | Requirements, RTU DITEF | The four conditions for AI-generated content were missing | Added (PDF pp. 28–29) |
| 18 | Minor | `ACADEMIC_REQUIREMENTS.md` | Two table rows and an "only" said too much | Corrected |
| 19 | Minor | Requirements, *Consent and privacy* | The LU guidelines on AI were not in the inventory | Added, and the matching document of DU (2025); both forbid giving personal data to AI systems, and the article on privacy says so |
| 20 | Minor | Latvian *Mediation*, *Confidence intervals* | Two sentences said something else than the English | Corrected; the English and Russian mediation sentence too |
| 21 | Minor | *Factor analysis* | The program's floors read like a recommendation | Corrected |
| 22 | Minor | *How many participants?* | No sample size for a correlation | Added; a test calculates these numbers and the table for two groups |
| 23 | Minor | *Which method*, *Three or more groups* | "Very small groups" suggested ranks for every small sample | The program's rule is given (fewer than five values), with the warning |
| 24 | Minor | Requirements, RSU psychology 2022 | The guide rests on an older regulation | Added. The finding named the wrong regulation: the guide rests on that of 2022, which was replaced in 2023 and again in 2025 |
| 25 | Minor | Profile design | A programme's guide would silently override a university's regulation | Changed: neither replaces the other; both are shown and the researcher chooses |

Found on the way, by taking screenshots of a Welch ANOVA for the product website: the result was named *Welch independent-samples t test* on the Results page, in the exported workbook, in the Word draft and in an AI request. Fixed in `10ce6df`, with a test that failed before.

## Still open

- A review by a statistician and by native speakers of Latvian and Russian.
- The program's label *Rank ε²* (finding 4): the owner's decision.
