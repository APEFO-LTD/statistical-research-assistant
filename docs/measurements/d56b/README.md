# What was tried for D56B and D56B.1

The page for participants, the files and the import (`docs/QUESTIONNAIRE_AS_A_FILE.md`), measured on 2026-12-30 on this project's development computer: Linux, Python 3.12, `cryptography` 50.0.2, node 22. **Every answer is invented.** Nothing of what is measured here was tried on Windows, on a Mac or on a real phone; what the hosted checks tried there later is in `docs/product/sai/IMPLEMENTATION_STATUS.md`.

| Question | What came out |
|---|---|
| Do the two versions of the rules, Python and JavaScript, judge alike? | 12,000 invented responses to random questionnaires at every run of the tests, and 680,000 more with six other seeds: the same questions asked, the same answers taken with the same stored value, the same refused for the same reason. All 11 kinds of questions and all conditions take part |
| Would the comparison notice a mistake? | The JavaScript was changed in one place at a time, 91 ways. 89 were noticed. The other two are in one line that no valid questionnaire reaches |
| Is the encryption the standard's? | Each step gives the values of the published test vector of RFC 9180 for this suite. Two libraries that have nothing to do with ours agree: `@hpke/core` 1.10.1 opened 300 of 300 responses of the page, and the program 300 of 300 of its own. `jose` 6.3.1 opens the copy of a key, and the program opens one that `jose` wrote |
| Is a changed file noticed? | One byte changed at each place of a file in turn: none opens. Nor does one for another collection, another version or another key |
| Do answers from files give the same results as typed ones? | 1,000 invented people, sealed by the page's own code and typed into a second copy of the questionnaire: the same table, metadata, sets of several answers, codebook, exported CSV and scale scores, and seven analyses with the same numbers to the last digit |
| Can a response be counted twice, or an import stop half way? | The same files again: nothing new. Two windows at the same time: once. An error in the middle of storing: nothing stored |
| How fast is the import? | 1,000 files of 2.9 KB each: read and checked in 0.15 s, stored in 0.01 s. The copy of a key takes 0.3 s to open |
| Does the page work in more than one browser? | Chromium 159.0.8154.112, Firefox 155.0 and WebKit 26.6 at 1280, 390 and 320 pixels: in each of them nine invented people answer (three languages, six random questionnaires), and what they answered arrives; once also with 24 random questionnaires in each. Nine scenes more: missing and unclear answers, questions for some people only, back and forward, the keyboard alone, hostile words, no way out, no encryption or no scripts or an error while sealing, the preview, the end |
| Is it accessible? | axe-core finds nothing against WCAG 2.2 A and AA or its best practices, on every screen, in three languages and three engines. That is an automatic check: **no person with a screen reader has used it** |
| Can anything leave the page? | A script inside the page tried nine ways to reach a server that listened on this computer. From a page without the security policy the server heard them; from the page for participants nothing, in all three engines |
| Does the browser keep the answers? | An ordinary form as a control: Chromium and Firefox wrote its texts and its choices to their profile on disk, to bring the page back after a crash. Of the page for participants nothing was found in either profile, because every field forbids it; a test holds that. Private windows, extensions and WebKit were not looked at |
| What of hostile texts in a table or a report? | Formulas, HTML, Word markup, letters from right to left, 500 characters: they come back unchanged from the exported CSV, no cell of the CSV begins a formula, no cell of a workbook is one, and the Word report shows them as text |
| How large is the file? | About 55 KB for 13 questions |

## What it does not show

- Anything about a real iPhone, iPad or Android phone, about Safari, Edge or Chrome as people have them, about a slow device or a long questionnaire on it.
- That people understand the page. Nobody but its makers has read it. The Latvian and Russian texts were not read by native speakers.
- That the encryption is safe against somebody who changes the page itself: it is not (`docs/REMOTE_COLLECTION_SECURITY.md`, threat 2).
- An independent approval of any kind: no security specialist, no lawyer and no statistician has approved this phase. A local review of it found what the next section is about.

## D56B.1: what a review found, before and after

An independent local review of `d26cd61` repeated tests of its own choice and reproduced three faults with the files of the demonstration. The same day they were reproduced here, repaired, and tried again. The same computer; every answer invented; no hosted check.

| With the 47 files of the demonstration | `d26cd61` | D56B.1 |
|---|---|---|
| The identifier in the copy of the key is changed, nothing else | opened, attached, *ready*; of 40 responses 0 taken, 40 refused as *unknown collection* | refused: the file was changed. Nothing is stored |
| A copy with the same identifier and another valid key | attached to the collection that is here; the working key was written over; 0 of 40 open | refused: another key. The key that works stays, all 40 open |
| A copy of version 1 on the page of version 2 with the same words | attached; a response to version 1 stored under version 2 | nothing without a yes; then version 1 stands beside version 2 with its own responses |

| Question | What came out |
|---|---|
| Do the new tests see the faults? | `tests/test_key_recovery.py` has 32 tests. On the program of `d26cd61` 29 of them do not pass; on this one all do |
| What if the program is killed while a key is brought back? | 228 times at a random moment (`SIGKILL`), half of them with a version to be put back: every time all of it was there or nothing, the 200 responses that were here were the same, every database was whole, and a second try worked. In 21 cases the key was in the store and the collection was not yet there; opening the copy again puts that right |
| Do other programs open the new copy? | `jose` 6.3.1 opens one of ours and finds inside what stands outside; the program opens one that `jose` wrote. The functions of WebCrypto open both kinds |
| What of what is already on the disk? | A project of `1686ab8`, before D56B: the same table. A project of `d26cd61`: the same table, collection and key, its copy of format 1 opens, and three more of its files are taken. A project of this version in those two programs: the questionnaire and all responses as ever; `d26cd61` says of the new copy that a newer version made it |
| The 47 files again, through the page of the program | with the new files and with those that were handed over before: 40 new, 2 twice, 5 refused, each for its reason; the second time 0 new, 42 known; `hours`: *n* = 27, *M* = 18.09, *SD* = 9.09 |
| A thousand people again, four times with other seeds (1000, 20261231, 56001, 987654321) | Each time all arrive once; 13,000 answers, empty cells and reasons are held against what was given, one by one; the same table, codebook, exported CSV and scale scores as typed ones; **all 33 methods** give the same report, tables and summary. For the seed 20261231: 9,800 answers, 2,719 empty cells, 481 reasons (*do not know* 240, *prefer not to answer* 241), 21 columns |
| The rules in both languages again | 480,000 invented responses with four new seeds (4711, 20270101, 31337, 8675309): no difference |
| What does the length of a file still tell? | The files of 1,000 people, with answers of 138 to 1,225 bytes, all have 2,890 characters. One long answer of 1,000 Latvian letters: 5,621; of 2,000: 8,351. So a length shows that somebody wrote much |
| Do the longest texts fit a small phone? | Every title, question, label and answer as long as a questionnaire may have it, with words of 34 letters without a break: nothing wider than the screen at 320 pixels in Latvian and at 390 in Russian, in three engines. Without the rule that breaks long words the page cannot be answered at all, and the test says so |

## How to repeat it

    python -m unittest tests.test_respondent_rules tests.test_survey_keys tests.test_survey_responses \
        tests.test_key_recovery tests.test_respondent_journey tests.test_respondent_page tests.test_given_out
    SRA_RULE_CASES=120000 SRA_SEED=7 python -m unittest tests.test_respondent_rules
    SRA_SEED=20261231 python -m unittest tests.test_respondent_journey

With Firefox, WebKit and the accessibility rules, as in the first lines of `tests/test_respondent_page.py`:

    SRA_BROWSERS="chromium,firefox=/path/to/firefox,webkit=/path/to/pw_run.sh" SRA_AXE=/path/to/axe.min.js \
        python -m unittest tests.test_respondent_page

The comparison with other libraries, the 91 changes, the search in the profiles, the 228 interruptions and the projects of other versions were done once by hand and are not in the repository.
