# A questionnaire that fits the person and the phone, and a Theme Studio (D57)

2026-12-30. **S1 to S6 are in the program, as an experiment for invented answers.** S7 was tried on a copy and waits (section 0.3); S8 needs people. The owner approved the plan on this day and asked for its implementation together with the study around the questionnaire (D56C, [`REMOTE_COLLECTION_D56C.md`](./REMOTE_COLLECTION_D56C.md)). Sections 1 to 16 are the plan as it was approved, with the reasons; section 0 says what became of it. What was drawn and counted for it: [`measurements/d57/README.md`](./measurements/d57/README.md).

## 0. What was built

### 0.1 The slices

| | State | Where | Held by |
|---|---|---|---|
| **S1** Layers and formats | built | `questionnaire_flow.py` and `respondent/flow.mjs`, `questionnaire_presentation.py`, `survey_forms.py`; formats in [`QUESTIONNAIRE_AS_A_FILE.md`](./QUESTIONNAIRE_AS_A_FILE.md), 3.5 to 3.8 | the two languages held equal on random questionnaires; files, keys and a database of the trial build read as before |
| **S2** Ways of showing | built: by section, compact scale, one question, as written, and each section in its own way; auto-advance, off unless switched on | `respondent/ways.mjs`, `parts.mjs`, `page.mjs` | `tests/test_page_ways.py`: 101 combinations in three browser engines (section 0.2) |
| **S3** Themes | built: a format, five themes, light, dark or as the device says, contrast by WCAG 2.2 with the nearest readable colours, files, a shelf for one's own | `questionnaire_theme.py` | `tests/test_questionnaire_theme.py`; hostile files change nothing but looks |
| **S4** Theme Studio | built: the view *Appearance* in the workspace and for a published version; the preview is the page itself in a window of the browser that follows the settings, as a phone, a small phone, a tablet and a computer, upright and on its side | `workspace_appearance.py`, `page_preview.py` | `tests/test_appearance.py`, `tests/test_page_preview.py` |
| **S5** Welcome, end, logo, background | built, with the information, the choices and the receipt of D56C on the same page | the same, and `workspace_information.py` | `tests/test_page_ways.py`: no theme and no way hides what has to be told |
| **S6** Research integrity | built: limits of an instrument with their source, forms with number and fingerprint, a column in the table, sentences in the report | `survey_provenance.py`, `workspace_care.py` | `tests/test_care.py`, `tests/test_appearance.py` |
| **S7** Preview inside the program | **waits**: section 0.3 | – | – |
| **S8** People and phones | **waits for people**: the materials are ready in [`USABILITY_TRIAL_D57.md`](./USABILITY_TRIAL_D57.md) | – | – |

### 0.2 How it was tried

`tests/test_page_ways.py` walks an invented person through ten questionnaires (the seven of the plan, 200 items, scales with 2 to 11 answers, every kind of question), five ways of showing, five themes, light and dark, ten sizes from 320 to 1920 pixels upright and on their side, and three languages. All combinations would be 15,000; 101 were chosen by a rule so that every value meets every other value at least once. The usual run takes a sixth of them; all 101 passed in Chromium, Firefox and WebKit. Beside them: taps, two taps for one, keys alone, turning the phone in the middle, letters twice as large, an older browser, and a browser that refuses an entry in its history.

| 60 items at 390 × 844 pixels | Taps | Screens of scrolling |
|---|---|---|
| as written, as the page of D56B did | 67 | 20.4 |
| compact scale | 67 | **7.6** |
| one question at a time | 121 | 0 |
| one question, going on by itself | **62** | 0 |

**A browser that is told to be a phone is not a phone, and no person took part.** Nothing here says that a questionnaire is easier, quicker or better liked in one way than in another.

### 0.3 The preview inside the program (S7)

**The preview stays a window of the browser. A preview inside the program was tried on a copy, works there in a browser, and cannot be tried here where it is needed: in the packaged program on Windows.**

What was tried on 2026-12-30, on a copy that was thrown away afterwards:

| | Result |
|---|---|
| The toolkit as it is (Flet 1.1.2) | Its web view has no part for Windows |
| The next one (Flet 1.2.2, with `flet-webview` 1.2.2) | Has one: the page is drawn by the Edge WebView2 runtime of the computer |
| The program with Flet 1.2.2, unchanged | It starts, and the page *Appearance* looks the same. The 110 test modules that draw pages, 1,907 tests, pass as they do with 1.1.2 (on `b174e55` three of them failed with both, for two reasons that have nothing to do with the toolkit and are repaired). These tests look at what the program builds, not at how the client draws it on Windows |
| The live preview inside the page *Appearance*, with Flet 1.2.2, in the browser mode of the toolkit | Works, with 13 lines of code and no second renderer: the same window of `page_preview.py`. A question was answered in it; the theme and the way of showing were changed beside it; the page followed, and the answer stayed |
| The same in the packaged program on Windows | **Not tried** |

**What blocks it, exactly**

1. **The toolkit would have to be raised from 1.1.2 to 1.2.2 for the whole program.** That is the client that draws every page, the start, the windows for files, the names that a screen reader is told and the 35 journeys for Windows. What was checked on Windows was checked with 1.1.2. The build (`flet build windows`) and the journeys need a Windows computer; there is none here, and the hosted ones may not be used now.
2. **The part for Windows is new native code**, fetched during the build (`webview_all_windows` 1.5.4, MIT, with WebView2 1.0.3650 and WIL from NuGet). The size of the installer, the list of parts and licences (SBOM) and the reproducible build would have to be checked again.
3. **What a screen reader finds is not known.** On Windows the page inside the program is a picture that the runtime draws. In the source of that part there is nothing that hands the page's own names to a screen reader (`AutomationProvider`, `WM_GETOBJECT`). The window of the browser gives them all. Therefore the button that opens the browser would stay even with a preview inside.
4. **WebView2 may be missing** on Windows 10; the program would need the window of the browser there anyway.

**When (2026-12-31):** after the first public preview. The hosted checks on Windows can be used now, so it can be tried where it is needed. But Flet 1.2.0 came out on 2026-12-24 and had three repairs by 2026-12-30 (1.2.3), it brings another Flutter, and it changes the lists of choices on every page. To take it now would mean to accept and to check the whole program again shortly before its first preview. **What has to happen first:** the owner's yes to the newer toolkit, a Windows computer or the hosted checks, then all journeys and the state checks with the newer version before anything is built on it. Nothing in the program waits for this: the window of the browser shows the same page, follows every change, and shows more of it at once than the 370 pixels beside the settings.

### 0.4 What is different from the plan

- **The names on the page.** The way that keeps the pages as they were written is *As written*; a version that was published before keeps it.
- **Constraints are called limits** and have fields (ways, no going on by itself, no pictures), a source and the researcher's yes; the form notes it and the report says it.
- **A semantic differential** and ends that differ from row to row were not drawn in a way of their own: a scale with words at its ends is shown as every scale. It stays on the list of section 10.
- **The preview shows the whole questionnaire** from the start, with the answers that the researcher gives in it kept while settings change. A single question or a branch is reached by answering, not by a choice in the studio.
- **A second tap** within a third of a second after a screen came does nothing. The walks showed that a double tap could answer the next question.
- **No answer looks chosen before it is.** When the next question came by itself, the mouse that had answered the last one lay on one of its answers, and that answer lit up in the colour of a chosen one: a suggestion. A mouse is answered only after it has moved, with a line and not with that colour, and a finger leaves no trace.
- **A file has about 85 KB** for 13 questions, where the page of D56B had 55.

## 1. In short

- **Two experiences, one questionnaire.** The researcher keeps a scientific workspace. The participant gets a calm page made for a phone first.
- **One page for participants everywhere.** The page of D56B (`respondent/`) becomes the renderer for the file, for the preview, and later for a link and a web workspace. It is extended, not replaced; no second engine, no framework.
- **A way of showing is a layer of its own.** It never touches the words, their order, the names, the codes, the scoring or the rules. A fingerprint of the content proves it: it is the same before and after.
- **One question on a screen is not the answer to everything.** For 60 items of one scale on a phone the compact scale needs nine screens of scrolling where today's page needs 25, with the same presses. One question at a time needs none, and shows 60 screens (section 3).
- **No claim that two ways of showing measure the same.** Studies find no or small effects on the scores of their own questionnaires, and clear ones on missing answers and on what people think of the page (section 9). The program keeps the way with the version and with every response, and says so.
- Typeform is a reference for how little stands between a person and an answer. Nothing of its look, words or code is taken. The look is our own: answers of a scale stand on an axis, as they do today.

## 2. What was there before

| Part | State | In D57 |
|---|---|---|
| Rules: which question is asked, what is an answer (`survey_rules.py`, `respondent/rules.mjs`) | one set, held equal in two languages by random questionnaires at every run | **untouched** |
| The page for participants (`respondent/page.mjs`, 504 lines; `page.css`, 103) | one screen for each page of the questionnaire, a list of answers for every scale, a look at all answers, the encrypted file | split into parts (section 4), gains ways of showing |
| Putting the page together (`survey_form.py`) | one HTML file, its script and style named by their SHA-256 in the security policy | gains the presentation and the theme as data and as values of the style |
| The form inside the program (`RespondentForm` in `workspace_builder.py`, with parts of `survey_ui.py`) | **a second drawing** of the questionnaire, for the quick preview at 390 and 760 pixels and for answers typed on the researcher's computer | keeps the classic way only; gives its place to the page where a web view can be embedded (section 5) |
| Published versions (`survey_storage.py`) | never change; fingerprint over title, description and questions | the fingerprint stays as it is; presentation and theme get fingerprints of their own |
| Contrast (`workspace_tokens.contrast_ratio`) | holds the colours of the program to WCAG at every run | the same function judges a researcher's theme |
| Tests of the page | three browser engines, 320, 390 and 1280 pixels, keyboard, axe, no network, 1,000 invented people | the same for each way of showing |
| Registry of what the program can do, compared with the website (D47) | exists | gains the entries of section 13 |

Missing: themes, a way of showing that is chosen, auto-advance, landscape as a case of its own, a dark look, a welcome and a thank-you of the researcher's own words, pictures.

## 3. What was counted

A drawing that can be pressed ([`measurements/d57/concept/`](./measurements/d57/concept/), throwaway, with the program's own rules) was walked through by an invented person, in Chromium that was told to be a phone. **A simulation: no phone and no person.** It shows lengths and presses, not ease or time.

| At 390 pixels: presses · scrolling in screens of the phone | Today | Section | Compact scale | One question, going on by itself |
|---|---|---|---|---|
| 5 questions | 6 · 0.9 | 6 · 0.7 | 6 · 0.7 | 7 · 0 |
| 20 with branches, 16 were asked | 19 · 5.0 | 19 · 5.1 | 19 · 2.1 | 19 · 0 |
| 60 items with 5 answers | 66 · 25.3 | 66 · 27.5 | 66 · 8.6 | 60 · 0 |
| 120 items with 5, 4, 7 and 11 answers | 132 · 64.6 | 132 · 71.8 | 132 · 40.8 | 120 · 1.6 |

![Today's page, the compact scale, one question at a time and a section](./measurements/d57/ways.webp)

What follows from it:

- Today's page is longest where researchers need it most, for long scales.
- The compact scale takes about a third of the way and as many presses. Where an answer would be narrower than 44 pixels it gives the list back by itself: 11 answers on every phone, 7 answers at 320.
- One question at a time costs no scrolling and one press for each answer with auto-advance, two without. For 60 or 120 items it is many screens: fine for short questionnaires and for questions that need thought.
- Every way gave the same answers for the same presses, after one repair of the drawing: it had been drawn anew when a field was left, and the press that left it was lost. **Nothing is drawn anew under a finger:** questions appear and go in their place, as on today's page.

## 4. Six layers, kept apart

| Layer | Holds | Who changes it | Fingerprint |
|---|---|---|---|
| Content | title, instructions, questions, answers, order, sections | the researcher, until it is published | exists: `fingerprint` |
| Scoring and coding | codes, reversed items, scales, missing reasons | the same | part of the content's, as today |
| Rules | who is asked what | the same | part of the content's, as today |
| **Presentation** | the way for the whole and for each section, auto-advance, progress, constraints of the instrument | the researcher, also after publishing: that makes a new *form* of the same version | new |
| **Theme** | colours, letters, spaces, pictures | the same | new |
| **Form** | presentation + theme + the texts of welcome and thanks + the language of the buttons + the version of the page | made when a file is saved | new, over all of them |

- `sayviq-presentation` 1 and `sayviq-theme` 1 are JSON files with a version, checked field by field like a questionnaire file: known names, numbers within limits, colours as `#rrggbb`. No style sheet, no script and no address can stand in them.
- **A published version keeps every form that it was given out in.** Saving another file with another look adds a form. It never writes over one, and it is no new version of the questionnaire.
- **A response names its form** (`sayviq-response` 2, together with D56C). The table gets a column for it as soon as there is more than one, the page of the responses says how many came in which, and the report names it.
- A response of format 1 counts as *the page of D56B*. Nothing that exists is rewritten.

## 5. One renderer, four places

```mermaid
flowchart LR
  V[Published version] --> P[Page maker<br/>survey_form.py]
  F[Form: presentation, theme, texts] --> P
  R[respondent/<br/>rules · flow · ways · parts · look · seal] --> P
  P --> A[File for participants<br/>D56B]
  P --> B[Preview: browser now,<br/>inside the program later]
  P --> C[Page on a server<br/>D56D, later]
  P --> D[Web workspace<br/>D60, later]
```

| Module of `respondent/` | Does |
|---|---|
| `rules.mjs`, `seal.mjs` | as today, unchanged |
| `flow.mjs` | from questions, answers and presentation to a list of screens; forward, back, change an answer, what is missing. No document, no style: it runs in node and is tested there |
| `ways.mjs` | draws a screen: list, compact scale, single question |
| `parts.mjs` | one question of each kind, its error, its name for a screen reader |
| `page.mjs` | puts them together: information, screens, the look at all answers, the end |

- **What decides stays out of what draws.** `flow.mjs` gets a twin in Python for the workspace (which screens there are, how many), and random questionnaires hold the two equal, as they do for the rules.
- **The preview is the page.** Today it opens in the browser of the system, and a change needs a new press. For a preview beside the settings the program needs an embedded web view. *Read on 2026-12-30:* the web view of our toolkit works on Windows since Flet 1.2.0 of 2026-12-24 and needs Microsoft's WebView2 there; the version that the program uses, 1.1.2, has it for macOS and the web only. So:
  1. first the browser: a window of the size of a phone, which reloads by itself when a setting changes;
  2. then, after a trial on Windows, the embedded view, if the owner agrees to the newer toolkit and one more part of it;
  3. **never** an imitation drawn with the program's own controls. It would differ from what participants see, and nobody would notice.
- What it shows: one question, the whole questionnaire, a branch (the researcher sets the answer that opens it), the welcome and the end; as a phone, a tablet or a computer, in portrait and landscape.
- A preview says that it is one, on every screen, has no key and makes no file. Answers of a preview cannot reach the table: there is no way for them to get there.

## 6. Ways of showing

| Way | A screen is | For | Not for |
|---|---|---|---|
| **One question** | one question | short questionnaires; questions about the person; words and numbers on a phone | scales of more than about 20 items |
| **Section** | one section, answers as a list | most questionnaires | |
| **Compact scale** | a section; items with the same answers stand under each other, their answers on one axis | long scales | answers that differ from item to item; more answers than fit |
| **Classic** | everything, or the pages as they were written | paper-like forms; a researcher who wants it as it is today | |
| **Mixed** | each section in its own way | real studies: questions about the person one by one, scales compact, an open question alone | |

**Rules that hold for every way**

1. The words, their order, names, codes, scoring and rules are those of the version. A test compares the answers of one invented person in every way: the same bytes.
2. The compact scale shows the words of all answers above the block, in sight as long as one of its items is; the word of the chosen one under the item; and every answer has its full name for a screen reader. Numbers never stand alone.
3. A target is at least 44 × 44 CSS pixels where it can be, never under 24 × 24 (WCAG 2.2, 2.5.8). When answers do not fit, the list comes back by itself. Nothing is made smaller to fit, and nothing scrolls sideways.
4. *Do not know* and *prefer not to answer* stand beside the axis, never on it.
5. The standard for a new questionnaire is *Section*, with *compact* proposed, and explained, for ten or more neighbours with the same answers. The program proposes; it never changes the way of a questionnaire by itself.

**Going on by itself (auto-advance)**, only in *One question*, off unless the researcher switches it on:

- after a tap or a click on a single answer, a rating or yes/no; the chosen answer is seen for about a quarter of a second first;
- never after the arrow keys, which walk over the answers; never while somebody types, chooses several, or has something to complete; never past a question that is not clear, nor on to the end of the questionnaire;
- *Back* is always there, and going back never goes on by itself again;
- the page says so before the first question, and a participant can switch it off there (WCAG 3.2.2);
- *Next* stays, for everybody who does not tap. It comes at the end of the questions and does not float over them: in an experiment on phones a button that was always in sight led to clearly more missing answers [2].

## 7. On a phone

- Written for 320 to 430 pixels first; wider screens get space, not more columns.
- Portrait and landscape: nothing is locked. In landscape the words of a scale take one line, and the head of the page gives its height to the question.
- The keyboard of the phone: the right one for each kind (numbers, text), the field stays in sight above it, *Next* on it goes on, and it closes when a question without a field comes.
- Progress: *3 of 12* with a bar, over the screens that are still open for this person. When a rule opens more questions the number may grow; it never says a percentage that it cannot know. It can be switched off.
- Changing an answer: *Back* on every screen, and the look at all answers at the end, as today. Nothing given is lost.
- No gesture is needed for anything. No animation is; with *reduced motion* there is none.
- The limits of a **file** on a phone stay what they are (D56B): an iPhone shows only a preview of it. D57 makes the page good on phones; reaching them needs a link (D56D).

## 8. Theme Studio

A view *Appearance* beside *Build*, *Logic*, *Preview* and *Responses*, with the page beside the settings ([picture](./measurements/d57/theme-studio.webp)).

- **Settings:** accent, background, text, hints, lines; light, dark, or as the device says; font family, size (16 to 22), headings, line spacing; space between questions; width and density; corners and buttons; progress (bar, steps, none); logo and background picture; the texts of the welcome and of the end.
- **Five themes to begin with:** SAYVIQ Default, Academic, Minimal, Modern, High Contrast, each light and dark. They exist as values in the drawing, and all ten pass the contrast that is asked for ([table](./measurements/d57/README.md)). A theme of one's own begins as a copy of one of them; it can be saved, used for other questionnaires, saved as a file and opened.
- **Contrast is measured while a colour is chosen** (WCAG 2.2, 1.4.3 and 1.4.11: 4.5 : 1 for text, 3 : 1 for edges and marks). A warning names the pair and the number and offers the nearest colour that passes. *Save* is not refused, but the file for participants asks once more and the form notes it.
- **Fonts:** families that the device has, with a fallback for each system. No font is loaded and none is put into the file.
- **Pictures:** PNG, JPEG or WebP, read and written anew by the program (so that no hidden data travels along), at most 200 KB each, inside the file. No SVG and no address. A picture behind text gets a plain surface under the text. A logo of a university needs its permission, and the program asks who gave it.
- **What a theme cannot do:** hide, shorten, fold or restyle into something else the line of the trial, the information for participants, the consent, errors, or what a file cannot do; give answers a colour, a size or a picture of their own. In two experiments two hues at the ends of a scale moved answers to one side [6]; hearts and stars gave lower means than words [5].

## 9. Research integrity

- **What studies say, and what they do not.** One, four, ten or forty items on a screen gave the same mean on a scale of forty items, but more items meant more missing answers, a shorter time and a poorer opinion of the layout [1]. On phones, grids and single items gave mixed results; the button that was always visible is the clear one [2]. Going on by itself was quicker on computers and tablets and not on phones, and people changed fewer answers [3]; in a study of the general population it was quicker, and the answers *don't know* did not grow [4]. A review of studies up to 2016 asks for questions that fit the width and for simple kinds of questions on phones [7]. Each is about its own questionnaire and people. **None shows that a given instrument measures the same in two ways of showing, and no text of the program will say so.**
- **A standardised instrument can bring its limits:** `constraints` in its presentation, with the source: *only as a list*, *not one by one*, *order of answers fixed*, *no colour*. The studio then shows which settings are closed, and why. The researcher can open them; the form notes it and the report says it.
- **Responses in more than one form** are named when the analysis begins, once, with the numbers. Comparing them is a question for the researcher; the program offers the column and draws no conclusion.
- A change of the look during a collection is allowed, noted and visible. A change of the words is a new version, as always.

## 10. Kinds of questions

| Kind | Today | In D57 | Later, each on its own |
|---|---|---|---|
| One answer, yes/no | yes | a row that can be pressed anywhere | |
| Several answers, with *none of these* | yes | the same; the number chosen | at most *n* answers |
| Short and long text, number, date | yes | the right keyboard, limits said before they are reached | units beside a number; time |
| Likert 5 and 7; a scale with its own codes and words, 2 to 11 | yes | list or compact | |
| Semantic differential (two ends, no words between) | as a scale with own codes; words only at the ends for Likert 7 | drawn between its two ends, in the compact way too | ends that differ from row to row |
| Items under one head (matrix) | as single items with the same answers | the compact scale draws them together; on a phone never a table | |
| Consent | yes | with the information of D56C | |
| Questions about the person | as ordinary questions | | ready-made ones, with *prefer not to answer* (with D56C, section 7) |
| Sections with a rule | a rule for each question; an empty page is left out | | one rule for a section |
| *Do not know*, *prefer not to answer* | for scales | the same place in every way | for numbers and choices; *not applicable* as a reason of its own |
| Visual analogue scale | no | no | a line that can be used with the keyboard, without a mark at the start |
| Ranking | no | no | with buttons, never by dragging alone |

The last column is a list of proposals: each changes the questionnaire file, the rules in both languages, the table and the codebook, and needs its own decision.

## 11. Accessibility

WCAG 2.2 AA is the engineering aim, not a statement that it is met. At every run: axe on every screen of every way, theme and language; the whole questionnaire by keyboard alone; focus always seen: what Tab or an arrow has come to stands on the screen as a whole and never under the head of a scale (2.4.11); targets (2.5.8); text at 200 % and 320 pixels without sideways scrolling (1.4.4, 1.4.10); errors in words beside the question (3.3.1); an answer that was given is not asked for again (3.3.7); no context changes without a word before it (3.2.2); no motion that is needed. **A person with a screen reader is part of the acceptance and cannot be replaced by a test.**

## 12. Slices

| | What | Done when | Size |
|---|---|---|---|
| **S1** | The six layers: `flow` out of the page, presentation 1, forms with a version, the column in the table. The look stays as it is | the file of today comes out the same but for its data; every way gives the same answers; projects of D56B open | medium |
| **S2** | *Compact scale* and *One question*, mixed by section; auto-advance; phone in both directions | section 14 holds for all seven questionnaires in three engines | large |
| **S3** | Themes: format, five built in, contrast, light and dark, own themes, files | all pairs of the ten themes pass; a hostile theme file changes nothing but looks | medium |
| **S4** | The view *Appearance*, with the preview in the browser that follows | a theme is made, seen on three sizes and saved without a file being written by hand | medium |
| **S5** | Welcome, end, logo, background; together with C1 of D56C | what a participant has to be told is there in every theme and way | small |
| **S6** | Constraints of instruments; responses in several forms; words in the report | the journey from a constrained instrument to the report | small |
| **S7** | The preview inside the program | after a trial on Windows and the owner's yes to the newer toolkit | to be found out |
| **S8** | Trial with people: five or more with their own phones, invented answers | what they do is written down and compared with section 14 | people, not code |

Order: S1 first. Then S2, which helps participants most, before S3 to S5, which please researchers. C1 of D56C goes with S1 or S5, because both change what the page and the response hold: **one change of the formats, not two.**

## 13. Website, documents, videos

- **Registry** (`capabilities.json`): one entry each for kinds of questions, ways of showing, themes, devices (with *how it was tried*), accessibility, a file, a link. The comparison with the website exists and fails when a page says more than the registry. As long as nothing is built they say *planned*.
- The table of kinds of questions on the website is made from the code (`survey_rules.ALLOWED_TYPES`), as the table of methods is.
- **Videos**, for the list of D58: creating a questionnaire; importing a scientific questionnaire; making it look like yours; a survey for phones; Likert scales and conditions; giving a questionnaire out; taking answers back and analysing them. English narration first, with English, Latvian and Russian subtitles; other voices later. Recorded when a slice is accepted, not before.

## 14. How it is tried, and when it is good enough

Seven invented questionnaires (they exist: `concept/questionnaires.py`): 5 questions; 20 with branches; 60 items; 120 items in four scales with 5, 4, 7 and 11 answers; about the person; three languages; very long words. Widths: 320, 375, 390, 430, 768, 1024, 1920 CSS pixels, portrait and landscape for phones.

| Measured | Good enough | How |
|---|---|---|
| Presses for 60 items | 60 and one for each screen; in *One question* with auto-advance 61 | simulation, every run |
| Scrolling for 60 items at 390 pixels | not more than half of today's in *Compact* | simulation, every run |
| Scrolling in *One question* | none, unless the question itself is taller than the screen | simulation, every run |
| Sideways scrolling, cut-off words | none, anywhere | three engines, every run |
| Targets | 44 × 44 in the compact scale; nowhere under 24 × 24 | every run |
| The same answers in every way | byte for byte, 1,000 invented people | every run |
| The same table, scores and 33 methods | as from typed answers | every run |
| Accessibility | no finding of axe; keyboard alone to the end | every run |
| Size of the file | under 100 KB without pictures | every run |
| Changed by accident, lost, stuck | nobody is stuck; accidental changes are not more than with today's page | people with phones (S8) |
| Time | said as it is measured, for the people who were there | people with phones (S8) |

**A browser that is told to be a phone is not a phone.** Reports name the two apart, and no device is called supported before a person has gone through a questionnaire on it.

## 15. What only the owner could decide

*Decided on 2026-12-30: 1 and 2 as recommended; for 3 the owner asked for a trial on a copy and no blind upgrade (section 0.3). 4 and 5 are open.*

1. Whether S1 begins, and whether together with C1 of D56C (*recommended*).
2. Whether auto-advance is offered at all in the first round. *Recommended:* yes, switched off.
3. Whether the toolkit is raised to a version with a web view for Windows (S7). *Recommended:* after a trial of its own; the rest does not wait for it.
4. Whether the five themes are the right ones, and their names.
5. Who the people of S8 are. No data of theirs is kept.

## 16. Not planned

Smileys, stars, hearts, or a slider in the place of a scale; answers that move or play a sound; an editor for style sheets or scripts; fonts, pictures or counters from elsewhere; watching how people move through a questionnaire; a statement that a way of showing is validated.

## Sources

Read on 2026-12-30: the entries in the register of Crossref and the abstracts; the full texts were not read, and what is said above is what the abstracts say.

1. Toepoel, V., Das, M., & van Soest, A. (2009). Design of web questionnaires: The effects of the number of items per screen. *Field Methods, 21*(2), 200–213. <https://doi.org/10.1177/1525822X08330261>
2. Revilla, M., & Couper, M. P. (2018). Comparing grids with vertical and horizontal item-by-item formats for PCs and smartphones. *Social Science Computer Review, 36*(3), 349–368. <https://doi.org/10.1177/0894439317715626>
3. Selkälä, A., & Couper, M. P. (2018). Automatic versus manual forwarding in web surveys. *Social Science Computer Review, 36*(6), 669–689. <https://doi.org/10.1177/0894439317736831>
4. Bakker, J., de Haan, M., Schouten, B., Struminskaya, B., Lugtig, P., Toepoel, V., Giesen, D., & Meertens, V. (2022). Testing the effects of automated navigation in a general population web survey. *Methods, Data, Analyses, 16*(1), 107–128. <https://doi.org/10.12758/mda.2021.10>
5. Toepoel, V., Vermeeren, B., & Metin, B. (2019). Smileys, stars, hearts, buttons, tiles or grids: Influence of response format on substantive response, questionnaire experience and response time. *Bulletin of Sociological Methodology, 142*(1), 57–74. <https://doi.org/10.1177/0759106319834665>
6. Tourangeau, R., Couper, M. P., & Conrad, F. (2007). Color, labels, and interpretive heuristics for response scales. *Public Opinion Quarterly, 71*(1), 91–112. <https://doi.org/10.1093/poq/nfl046>
7. Antoun, C., Katz, J., Argueta, J., & Wang, L. (2018). Design heuristics for effective smartphone questionnaires. *Social Science Computer Review, 36*(5), 557–574. <https://doi.org/10.1177/0894439317727072>
8. W3C, *Web Content Accessibility Guidelines 2.2*: <https://www.w3.org/TR/WCAG22/>; targets: <https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum>
9. Flet, the web view and its platforms: <https://pypi.org/project/flet-webview/> (1.1.2 and 1.2.0 compared)
