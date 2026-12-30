# What was drawn and counted for the plan of D57

2026-12-30, on this project's development computer (Linux, Chromium 159). It belongs to [`../../QUESTIONNAIRE_EXPERIENCE_D57.md`](../../QUESTIONNAIRE_EXPERIENCE_D57.md).

**A throwaway drawing and a simulation.** The drawing can be pressed, uses the program's own rules (`respondent/rules.mjs`) and lacks most of what the page for participants does. An invented person walks through it: a program that presses, in a browser that is told to be a phone. **No phone and no person took part.** The numbers show presses and lengths. They do not show how easy it is, how long it takes, or what people think of it.

## Four ways, 390 × 700 pixels

![Today's page, the compact scale, one question at a time and a section](./ways.webp)

Presses · scrolling, in screens of the phone. The first column is the page of the program as it is (`survey_form.page`), after its information; the others are the drawing. Every question is answered once, and only as much is scrolled as brings it into view.

| Invented questionnaire | Today | Section | Compact scale | One question, going on by itself |
|---|---|---|---|---|
| Short: 5 questions | 6 · 0.9 | 6 · 0.7 | 6 · 0.7 | 7 · 0 |
| With branches: 20 questions, 16 were asked | 19 · 5.0 | 19 · 5.1 | 19 · 2.1 | 19 · 0 |
| About the person: 7 questions | 7 · 1.6 | 7 · 1.5 | 7 · 1.5 | 9 · 0 |
| Three languages: 9 items | 12 · 2.5 | 12 · 2.5 | 12 · 0 | 9 · 0 |
| Very long questions and answers: 4 | 5 · 3.2 | 5 · 3.0 | 5 · 1.6 | 4 · 0.2 |
| **60 items with 5 answers** | **66 · 25.3** | 66 · 27.5 | **66 · 8.6** | **60 · 0** |
| 120 items: 30 each with 5, 4, 7 and 11 answers | 132 · 64.6 | 132 · 71.8 | 132 · 40.8 | 120 · 1.6 |

- Presses on a page with several questions are one for each answer, one for each field, and one for *Next*. Going on by itself saves the *Next* after an answer, not after a field.
- 11 answers do not fit side by side on a phone at 44 pixels each, so this scale falls back to the list. That is why 120 items gain less.
- Without going on by itself, *One question* needs two presses for each answer: 120 for 60 items.

## 60 items at seven widths

| Width | Today | Section | Compact scale | One question |
|---|---|---|---|---|
| 320 | 66 · 35.1 | 66 · 37.3 | 66 · 12.0 | 60 · 0 |
| 375 | 66 · 26.9 | 66 · 29.2 | 66 · 9.4 | 60 · 0 |
| 390 | 66 · 25.3 | 66 · 27.5 | 66 · 8.6 | 60 · 0 |
| 430 | 66 · 22.9 | 66 · 24.7 | 66 · 7.2 | 60 · 0 |
| 768 | 66 · 13.9 | 66 · 15.4 | 66 · 2.2 | 60 · 0 |
| 1024 | 66 · 23.1 | 66 · 25.3 | 66 · 6.1 | 60 · 0 |
| 1920 | 66 · 15.4 | 66 · 17.1 | 66 · 2.9 | 60 · 0 |

![The drawing at 320, 768 and 1024 pixels and in landscape](./widths.webp)

On all 65 walks nothing was wider than the screen, no target was smaller than 44 pixels, and **the four ways gave the same answers** for every questionnaire.

**What the walk found.** In the first drawing the answers differed: a screen was drawn anew when a field was left, and leaving a field is the press on something else. The press was lost. Today's page does not do that. It is a rule of the plan now: nothing is drawn anew under a finger.

## Five looks

![Five themes, light and dark](./themes.webp)

The contrast of each pair that has to be read, calculated as WCAG 2.2 defines it. All pass.

| Theme | text on page (4.5:1) | text on card (4.5:1) | ink on chosen (4.5:1) | muted on page (4.5:1) | accent on page (4.5:1) | button text on accent (4.5:1) | edge on page (3:1) | accent on chosen (3:1) | focus on page (3:1) | focus on card (3:1) |
|---|---|---|---|---|---|---|---|---|---|---|
| SAYVIQ Default, light | 12.8 | 12.8 | 15.1 | 6.3 | 11.6 | 11.6 | 4.6 | 9.9 | 8.7 | 8.7 |
| SAYVIQ Default, dark | 13.9 | 12.6 | 11.8 | 8.6 | 9.8 | 9.5 | 5.9 | 6.9 | 14.3 | 12.9 |
| Academic, light | 14.9 | 14.9 | 15.9 | 7.2 | 10.0 | 10.0 | 4.9 | 8.4 | 10.0 | 10.0 |
| Academic, dark | 14.0 | 12.7 | 11.4 | 8.5 | 11.3 | 10.5 | 5.9 | 7.7 | 14.9 | 13.5 |
| Minimal, light | 13.6 | 13.6 | 15.7 | 6.7 | 18.1 | 18.1 | 4.6 | 15.7 | 18.1 | 18.1 |
| Minimal, dark | 13.7 | 13.7 | 12.8 | 8.2 | 17.2 | 17.2 | 5.8 | 12.8 | 18.7 | 18.7 |
| Modern, light | 10.8 | 11.8 | 13.5 | 5.8 | 6.7 | 7.2 | 4.5 | 6.0 | 6.7 | 7.2 |
| Modern, dark | 13.5 | 11.7 | 11.1 | 8.2 | 10.8 | 9.8 | 5.6 | 7.3 | 14.8 | 12.9 |
| High Contrast, light | 21.0 | 21.0 | 18.6 | 15.1 | 11.5 | 11.5 | 21.0 | 10.2 | 7.3 | 7.3 |
| High Contrast, dark | 21.0 | 21.0 | 11.6 | 17.1 | 16.5 | 16.5 | 21.0 | 9.1 | 13.7 | 13.7 |

## The Theme Studio

![A mock-up of the view Appearance: settings at the left, the page in two phones at the right, a warning about contrast](./theme-studio.webp)

A picture only: the settings do nothing. What stands in the phones is the drawing.

## Counted on the page itself, after it was built

2026-12-30. `tests/test_page_ways.py` counts this at every run (`test_sixty_items_on_a_phone`), in a browser that is told to be a phone of 390 × 844 pixels; the drawing above was counted at 390 × 700, so the two tables cannot be compared line by line. Taps · scrolling in screens; two taps belong to the beginning and the end.

| Invented questionnaire | As written | By section | Compact scale | One question |
|---|---|---|---|---|
| Short: 5 questions | 7 · 0.6 | 7 · 0.6 | 7 · 0.6 | 11 · 0 |
| With branches: 20 questions, 11 were asked | 16 · 2.1 | 16 · 2.1 | 16 · 1.1 | 24 · 0 |
| **60 items with 5 answers** | 67 · 20.4 | 67 · 20.6 | 67 · 7.6 | 121 · 0 |
| 120 items: 30 each with 5, 4, 7 and 11 answers | 133 · 52.5 | 133 · 52.8 | 133 · 31.4 | 241 · 0.6 |

With going on by itself the 60 items take **62 taps** and no scrolling: one for each answer, one to begin and one at the end. The invented person of this table is another one than above, so other branches were opened. Still a simulation: no phone, no person, no time.

## How to repeat it

    cd docs/measurements/d57/concept
    python make.py /tmp/pages
    NODE_PATH=$(npm root -g) node walk.js /tmp/pages /tmp/walks.json      # some minutes; a third argument takes a part
    python table.py /tmp/walks.json
    python themes.py
