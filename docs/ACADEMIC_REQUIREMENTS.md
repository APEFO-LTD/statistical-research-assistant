# Academic requirements: inventory and profile design

**Status: research and design.** The inventory is in the program as an article of the Research Handbook (*Requirements of your university*, EN, LV and RU) and in the PDF manuals. The optional profiles of section 4 are a design; no code changes a report because of them yet.

**What this is not.** It is not an official source. No university has reviewed, approved or endorsed this program, the Handbook or this inventory, and no profile guarantees that a thesis will be accepted. Rules change, and a programme may have its own. The current document of the programme, its director and the supervisor decide.

## 1. How it was made

- Read on 2026-12-22, only from the universities' own sites (`lu.lv`, `bf.lu.lv`, `rsu.lv`, `ebooks.rtu.lv`, `du.lv`). Nothing comes from other students' theses, forums or summaries.
- 12 documents of 4 universities, 45 rules. Each rule has its clause or page, so it can be checked. A page number is the page of the PDF file, which can differ from the number printed on the page.
- Only what touches statistics, numbers, tables, the sample, reproducibility, AI tools, ethics and the size of the thesis was noted. Title pages, binding and defence procedure were left out.
- The rules are paraphrased in three languages; the documents are in Latvian. The LV and RU wording is a draft without native review, like the rest of the Handbook.
- Every rule was compared with the text of its cited clause or page a second time before this document was written; two were made more exact (biology, sample sizes; RTU DITEF, AI tools).

The data are in `handbook/academic_requirements.json`. The table below, the Handbook's article and the manuals are made from that one file.

## 2. Inventory

<!-- inventory: tools/requirements_table.py -->
### University of Latvia (LU)

| Level | Applies to | Document (link) and its date | What it asks for |
|---|---|---|---|
| Whole university | Whole university: final examinations: all study programmes except doctoral studies and residency. | [Nolikums par noslēguma pārbaudījumiem Latvijas Universitātē](https://www.lu.lv/fileadmin/user_upload/LU.LV/www.lu.lv/Studijas/Studiju_reglaments/2026_nosleguma_parabudijumu_nolikums.doc); Senate, 27.12.2011, with amendments up to 29.06.2026 | • Each faculty’s study council approves the guidelines for theses. Look for the one of your programme. *(clause 5.1)*<br>• The thesis is written in Latvian. Other languages are allowed for foreign students, for language and culture programmes and in cases set by law. *(clause 5.4–5.5)*<br>• The topic is approved at least 10 weeks before submission for bachelor’s and professional programmes, and 20 weeks for master’s programmes. *(clause 4.6)*<br>• After a breach of academic integrity the defence may be refused; a new attempt is possible after 11 months at the earliest. *(clause 5.18)* |
| Faculty | Faculty of Economics and Social Sciences: economics and management: programmes in economics and in management, administration and real estate. | [Metodiskie norādījumi noslēguma darbu izstrādāšanai un aizstāvēšanai](https://www.lu.lv/fileadmin/user_upload/lu_portal/eszf.lu.lv/2_STUDIJAS/dokumenti/metodiskie_noradijumi_nosleguma_darbu_izstradasanai.pdf); faculty council, 14.10.2025 | • Use quantitative and qualitative methods; statistical methods as far as possible. Describe the method clearly; for a well-known one a reference is enough. *(PDF p. 13)*<br>• A hypothesis is required only in a master’s thesis. *(PDF p. 10)*<br>• Table title above, figure title below, the data source under both. Analyse the numbers in the text; do not retell the table. *(PDF pp. 16–17)*<br>• 60–80 pages for a bachelor’s and 80–100 for a master’s thesis, without appendices. *(PDF pp. 7–8)*<br>• For AI tools the guide refers to the university’s guidelines of 2024. *(PDF p. 13)* |
| Faculty | Biology: course papers and theses in biology. It was approved by the Faculty of Biology; check whether your programme still uses it. | [Metodiskie norādījumi kursa un noslēguma darba izstrādāšanai un aizstāvēšanai](https://www.bf.lu.lv/fileadmin/user_upload/LU.LV/Apaksvietnes/Fakultates/www.bf.lu.lv/Metodiskie_noradijumi_LU_BF_2023.pdf); faculty council, 20.04.2023 | • Give the sample size behind percentages and shares, in the figure or in its title. *(PDF p. 14)*<br>• The number of decimals follows the precision of the measurement. *(PDF p. 13)*<br>• 30–40 pages for a bachelor’s and 45–55 for a master’s thesis, without appendices. *(PDF p. 5)* |

### Rīga Stradiņš University (RSU)

| Level | Applies to | Document (link) and its date | What it asks for |
|---|---|---|---|
| Whole university | Whole university: regulation on theses: qualification papers, student research papers, diploma, bachelor’s and master’s theses. | [Nolikums par kvalifikācijas darba, studējošā pētnieciskā darba, diplomdarba, bakalaura darba un maģistra darba izstrādāšanu un aizstāvēšanu](https://www.rsu.lv/sites/default/files/imce/Dokumenti/Nolikumi/nolikums_par_kvalif_darba_stud_petn_petnieciska_projekta_bak_darba_un_mag_darba.pdf); Senate, 14.10.2025 | • A quantitative study uses at least: descriptive statistics in a qualification paper; also inferential tests of differences in a bachelor’s or diploma thesis; also analytical methods in a master’s or student research paper. The clause adds that this depends on the field, and that in the social sciences it may differ or not be required. *(clause 24)*<br>• If you used generative AI for text, images or other content, list the tools and describe how you used them, preferably in the introduction. *(clause 25)*<br>• Biomedical studies and studies with data of identified or identifiable people need the permission of the Research Ethics Committee. *(clause 16.1)*<br>• A table or figure larger than a third of a page usually goes to the appendix. The faculty sets the length of the thesis. *(clause 23)* |
| Programme | Psychology, bachelor’s programme: course papers and bachelor’s theses in psychology. | [Metodiskie norādījumi kursa un bakalaura darbu izstrādei RSU bakalaura psiholoģijas studiju programmā](https://www.rsu.lv/sites/default/files/imce/Dokumenti/studijas/psb_md_bakalaura_kursa_darbi_2023_2024.pdf); edition of 2022, published for the study year 2023/2024 | • Usually at least 30 people in each compared group, and at least 50 in a correlational study. Clinical and experimental studies may have fewer. *(PDF p. 33)*<br>• Name the program and its version, and the method used for each hypothesis. Begin the results with the reliability of the instruments; it is required for an instrument you adapted or developed. *(PDF p. 36)*<br>• Give M and SD (also Mdn when the distribution is clearly skewed), degrees of freedom, p, the direction of the effect and usually an effect size (d, R², η²). *(PDF p. 37)*<br>• Two decimals, up to three for p. In Latvian a decimal comma with a zero before it: r = 0,47, p < 0,001. *(PDF pp. 37 and 54)*<br>• Tables in APA style with horizontal lines only. In a correlation table each coefficient appears once, with a dash on the diagonal. *(PDF pp. 54–55)*<br>• 40–50 pages for an academic and 30–40 for a professional bachelor’s thesis, without appendices. *(PDF p. 11)* |
| Programme | Psychology, arts therapies and supervision, master’s programmes: master’s theses in these programmes. It is the third edition, of 2020; ask whether a newer one applies. | [Metodiskie norādījumi maģistra darbu izstrādei RSU psiholoģijas, mākslu terapijas un supervīzijas studiju programmās](https://www.rsu.lv/sites/default/files/book_download/noradijumi_magistra_darbu_izstradei_2020.pdf); third edition, 2020 | • For a regression give R², F with degrees of freedom and p; for a stepwise method also the change at each step. *(PDF p. 92)*<br>• With a one-way ANOVA the effect size η² is recommended. *(PDF p. 90)*<br>• In Latvian a decimal comma with a zero before it; the same number of decimals for measures of one kind. *(PDF p. 39)*<br>• 50–70 pages; not more than 70 without appendices. *(PDF p. 35)* |

### Riga Technical University (RTU)

| Level | Applies to | Document (link) and its date | What it asks for |
|---|---|---|---|
| Faculty | Faculty of Engineering Economics and Management: study papers and theses of the faculty (IEVF). | [Studiju un noslēguma darbu noformēšanas metodiskie norādījumi](https://ebooks.rtu.lv/wp-content/uploads/sites/32/2026/01/Studiju-un-nosleguma-darbu-noformesanas-metodiskie-noradijumi.pdf); faculty methodology commission, 28.10.2025; published 2026 | • In tables not more than two decimals unless they are really needed; avoid very large numbers by using larger units. *(PDF p. 11)*<br>• Table number and title above the table. A table larger than two thirds of a page goes to the appendix. *(PDF pp. 10–11)*<br>• Times New Roman or Calibri, 12 points, spacing 1.5; top margin 30 mm, the others 20 mm. *(PDF pp. 8–9)*<br>• AI tools may help to structure ideas, search the literature and draw charts; the student remains the author. *(PDF p. 18)* |
| Faculty | Faculty of Computer Science, Information Technology and Energy: bachelor’s, master’s, diploma and qualification theses of the faculty (DITEF). A programme may add rules. | [Studiju noslēguma darba noformēšanas norādījumi](https://ebooks.rtu.lv/wp-content/uploads/sites/32/2025/01/DITEF-Studiju-nosleguma-darba-noformesanas-noradijumi.pdf); faculty council, 09.10.2024; published 2025 | • At least 50 pages for a bachelor’s and 70 for a master’s thesis; better not more than 80 and 100. *(PDF p. 5)*<br>• References by LVS ISO 690; another recognised style, such as APA or IEEE, is allowed if used throughout. *(PDF pp. 26 and 40)*<br>• Content made by an AI tool needs a reference to the tool, and the tool’s answer goes into an appendix as a screenshot. Such tools may not write the aim, the tasks or the conclusions. *(PDF pp. 28–29)* |

### Daugavpils University (DU)

| Level | Applies to | Document (link) and its date | What it asks for |
|---|---|---|---|
| Whole university | Whole university: regulation on studies: all study programmes. | [Nolikums par studijām Daugavpils Universitātē](https://du.lv/wp-content/uploads/2025/03/Nolikums-par-studijam-Daugavpils-Universitate.pdf); Senate, 03.04.2024, amended 29.10.2024 | • A plagiarised thesis means removal from the examination; a new attempt is possible in the next academic year at the earliest. *(clause 14.12)* |
| Programme | Psychology: study papers, bachelor’s and master’s theses in psychology. | [Metodiskie norādījumi zinātniskā darba izstrādei psiholoģijā](https://du.lv/wp-content/uploads/2023/12/Metodiskie-noradijumi-zin-darba-izstrade-PSIHOLOGIJA_2023.pdf); council of the study field, 30.11.2023 | • In a quantitative study one sample should preferably have at least 50 people; experimental and clinical groups may be smaller. *(PDF p. 8)*<br>• Name the program with its version and the main methods. If you adapted a questionnaire, begin the results with its psychometric properties. *(PDF pp. 7 and 9)*<br>• Two decimals in tables; a decimal comma with a zero before it. *(PDF p. 15)*<br>• Tables with horizontal lines only, at most one page long, following the APA forms. *(PDF p. 15)*<br>• About 50–60 pages and at least 50 sources for a bachelor’s, 60–70 pages and at least 60 sources for a master’s thesis. *(PDF p. 11)* |
| Programme | Nursing, professional bachelor’s programme: study papers and bachelor’s theses in nursing. | [Studiju un noslēguma darbu noformēšanas metodiskie norādījumi (studiju virziens “Veselības aprūpe”)](https://du.lv/wp-content/uploads/2026/03/Metodiskie-noradijumi-VAK-2025.pdf); Department of Health Care, 17.09.2025 | • The reviewer checks that the results were analysed with methods that fit the aim: descriptive statistics, frequencies, a correlation analysis if needed, and comparisons in experimental studies. *(PDF p. 49)*<br>• The study needs the approval of the university’s ethics committee (BMPĒK). *(PDF pp. 8 and 49)*<br>• 40–50 pages are recommended for the bachelor’s thesis, without appendices. *(PDF p. 48)* |
| Programme | Information technology: study papers and theses of the study field information technology and computer science. | [Metodiskie norādījumi studiju un noslēguma darbu noformēšanai un aizstāvēšanai](https://du.lv/wp-content/uploads/2026/05/IT_metodiskie_noteikumi.pdf); council of the study field, 11.05.2026 | • 40–60 pages for a bachelor’s thesis and 30–40 for a qualification paper; left margin 30 mm, the others 20 mm. *(PDF p. 10)*<br>• References in APA style. *(PDF p. 8)*<br>• For AI tools the guide refers to a separate document of the university. *(PDF p. 9)* |

### Documents that could not be read

- University of Latvia (LU): Prasības noslēguma darbu izstrādāšanai un aizstāvēšanai Latvijas Universitātē (rector's order No. 1/38, 03.02.2012) (cited by the biology (2023) and geology (2025) guides; its text was not found on lu.lv).
- University of Latvia (LU): Psychology: guides for bachelor's (2021, 2024) and master's (2013) theses, izpf.lu.lv (listed by a web search; the files answered 404 on 2026-12-22).
- Riga Technical University (RTU): Regulation on Final Examinations at Riga Technical University (Senate, 26.04.2021, minutes No. 649) (listed by a web search; rtu.lv refused the download (403) on 2026-12-22).
<!-- /inventory -->

### What differs, and at which level

- **Whole university.** Only RSU sets minimum statistical methods by type of thesis (clause 24), and it says itself that in the social sciences they may differ or not be required. LU, RTU and DU leave methods to faculties and programmes; their general regulations settle language, deadlines, integrity and who approves the guidelines.
- **Faculty.** Form and length. They contradict each other, so no "Latvian thesis format" exists: the left margin is 20 mm at RTU IEVF, 30 mm at LU ESZF and 31.8 mm at RTU DITEF; a table that takes more than a third of a page (RSU) or more than two thirds (RTU IEVF) goes to the appendix.
- **Programme.** The detailed statistical rules are here, and only the psychology programmes of RSU and DU have them: minimum samples, what to report for each test, decimals, the correlation table.
- **Common ground** of the psychology guides: name the program and its version; report the reliability of an adapted instrument first; two decimals, a decimal comma and a zero before it in Latvian; APA tables with horizontal lines.
- **Numbers in Latvian differ from the program's.** The program writes `p = .013` in every language, as APA does in English. The RSU and DU psychology guides ask for `p = 0,013`.

## 3. The program against these requirements

What the program does today, checked in the code on 2026-12-22.

| Requirement | Asked by | Today | Gap |
|---|---|---|---|
| Name and version of the program | RSU and DU psychology | In every report and result | None |
| Method named for each hypothesis | RSU psychology | The report's hypotheses and tests sections | None |
| Reliability before the results | RSU and DU psychology | Report sections 5 and 6 come before the tests | None |
| *M*, *SD*, *df*, *p*, direction, effect size | RSU psychology | In the report text of the method | Intervals for *g*, rank-biserial *r*, η² and *V* are not computed |
| Sample size behind each number | LU biology, RSU psychology | *n* in every result and table | None |
| Tables with horizontal lines only | RSU and DU psychology | Word tables are written this way | None |
| Times New Roman 12 | LU, RSU, RTU, DU | The Word report's font | None |
| Line spacing 1.5 | LU, RSU, RTU, DU | Double, as APA 7 asks | Setting |
| Margins 20–30 mm by faculty | LU ESZF, RTU, DU | 25.4 mm on every side | Setting |
| Figure title below the figure | LU ESZF, RTU | Above, as APA 7 asks | Setting |
| Decimal comma with a zero before it | RSU and DU psychology | Point, no zero, in every language | Setting; must cover text, tables and chart labels together |
| Correlation table with each coefficient once | RSU psychology | A list of pairs, or a square matrix | A triangular Word table |
| Minimum sample (30 per group, 50 for correlations) | RSU and DU psychology | Sample sizes are shown, not compared with a guide | A note, never a block |
| AI tools listed in the thesis | RSU, RTU DITEF | AI drafts are marked and recorded in the project | A ready sentence for the report |
| Minimum methods by type of thesis | RSU (health sciences) | Not checked | A note, never a block |

None of the gaps is a missing statistical method.

## 4. Design: optional Academic Requirements Profiles

### Principles

1. **Off until chosen.** No profile is active by default, none is guessed from the language, the country or the data.
2. **Never touches the statistics.** A profile cannot choose, change, run or hide an analysis, recode data, move α or drop a result. It changes how a finished report looks, and it reminds.
3. **Every value shows its origin.** Each setting is shown with the document, clause or page, and date it came from; a tap opens the source.
4. **The researcher's word is last.** Any value can be changed, and a profile can be written from nothing (*My programme*).
5. **No promise.** The profile's page and its notes say that the university has not reviewed it. The words *approved*, *compliant*, *accepted* and *official* are not used for the program or its report.
6. **A profile grows old.** The date it was read is always visible; after 12 months it says so.

### Data

One profile is one object of `academic_requirements.json`, as it is today:

| Field | Meaning |
|---|---|
| `id`, `university`, `scope` | `scope`: `institution`, `faculty` or `programme` |
| `title`, `applies` | Whom the document is for, in three languages |
| `document` | `title`, `url`, `approved_on`, `amended_on`, `language`, and the approval in words |
| `rules` | For people: the paraphrased rule, its clause or page, its kind (`statistics`, `numbers`, `tables`, `sample`, `form`, `ai`, `ethics`, `integrity`, `process`) |
| `settings` | For the program: only values a document states (see below); a document that is silent leaves the key out |

`settings` in use: `font`, `font_size_pt`, `line_spacing`, `margins_mm`, `pages`, `citation`, `decimal_mark`, `leading_zero`, `decimals`, `p_decimals`, `table_title`, `figure_title`, `correlation_table`, `minimum_sample`, `minimum_sources`, `minimum_statistics`, `software_and_version`, `reliability_of_scales`, `ai_disclosure`.

### Layers

A programme belongs to a faculty and a university. The chosen profile is read from the general to the specific, and a more specific document replaces a value of a more general one:

`RSU regulation (2025)` → `RSU bachelor psychology guide (2022)` → `changes made by the researcher`

Each value keeps the name of the layer it came from. When a general document is newer than a specific one and they disagree, as RSU's can, both are shown and the researcher chooses.

### Where a setting acts

| Kind | Settings | Effect |
|---|---|---|
| Appearance | `font`, `font_size_pt`, `line_spacing`, `margins_mm`, `table_title`, `figure_title` | The Word report's styles |
| Numbers | `decimal_mark`, `leading_zero`, `decimals`, `p_decimals` | How saved numbers are written in the Word report, its tables and its figures. Rounding only; the project keeps full precision, and the provenance says which style was used |
| Tables | `correlation_table` | One triangle of the matrix with dashes on the diagonal |
| Notes | `minimum_sample`, `minimum_statistics`, `reliability_of_scales`, `software_and_version`, `ai_disclosure` | A checklist beside the report: met, not met, or cannot be known by the program. It never blocks an export |
| Shown only | `pages`, `minimum_sources`, `citation` | Listed for the researcher; the program cannot measure them |

### In the project

The project keeps the profile's `id`, the date it was read, the layers used, and each value the researcher changed, so a report made later looks the same after the profile is updated. An older version of the program ignores the field and opens the project (additive, project format 6 stays). A supervisor who opens the package sees which profile was used.

### On screen

*Reports* gets one line, *Requirements of my programme: none*, with a choice of the profiles and *My programme*. The chosen profile opens a panel with three parts: what it changes in the report, what to check yourself, and the source with its dates. No new page.

### Acceptance

- The same project exported with and without a profile has the same numbers; only their notation and the layout differ (a test compares the values).
- No profile changes a method, an option, a confirmation or a stored result (a test compares the project files).
- Every active value names its document and clause.
- A profile whose link no longer answers, or that was read more than 12 months ago, says so and still works offline.

### Order of work

1. Number style and figure-title position in the Word report, as settings of their own (useful without any profile).
2. The profile choice, its layers and its panel.
3. The checklist.
4. The triangular correlation table.

This is a later milestone. It needs the owner's decision on which programmes to support first; the evidence points to psychology at RSU and DU.

## 5. Keeping it true

- Once a year, before the autumn semester, open every link, compare the date of the document and read the cited clauses again. Then change the rules, the dates and `read_on` in the JSON file.
- Run `python tools/requirements_table.py` and `python tools/build_handbook_pdf.py`. `tests/test_research_handbook.py` fails if either was forgotten.
- A new university starts with its general regulation, then the faculty, then the programme. A document that cannot be read is listed as such, never replaced by a summary from elsewhere.
- Before any partner or marketing text mentions a university, the owner needs that university's written consent. Its logo is never used.
