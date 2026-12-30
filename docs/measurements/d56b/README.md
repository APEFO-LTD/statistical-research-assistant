# What was tried for D56B

The page for participants, the files and the import (`docs/QUESTIONNAIRE_AS_A_FILE.md`), measured on 2026-12-30 on this project's development computer: Linux, Python 3.12, `cryptography` 50.0.2, node 22. **Every answer is invented.** No hosted check was run: the allowance of GitHub Actions is used up. Nothing here was tried on Windows, on a Mac or on a real phone.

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
- An independent opinion of any kind: no security reviewer, no lawyer, no statistician has seen this phase.

## How to repeat it

    python -m unittest tests.test_respondent_rules tests.test_survey_keys tests.test_survey_responses \
        tests.test_respondent_journey tests.test_respondent_page tests.test_given_out
    SRA_RULE_CASES=120000 SRA_SEED=7 python -m unittest tests.test_respondent_rules

With Firefox, WebKit and the accessibility rules, as in the first lines of `tests/test_respondent_page.py`:

    SRA_BROWSERS="chromium,firefox=/path/to/firefox,webkit=/path/to/pw_run.sh" SRA_AXE=/path/to/axe.min.js \
        python -m unittest tests.test_respondent_page

The comparison with other libraries, the 91 changes and the search in the profiles were done once by hand and are not in the repository.
