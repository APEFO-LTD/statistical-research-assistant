# Remote collection: threats, data protection, tests (D56A)

Belongs to `docs/REMOTE_COLLECTION.md`, 2026-12-30; the states in sections 3 and 6 were brought up to D56B, D56B.1, D56B.2, D57 and D56C on the same day. It is written **before** anything can be reached from outside, and it is the list that the phases are held against. It is preparation by the project itself: **no lawyer and no data protection officer has read it, and no independent security specialist has approved it**; it is no legal advice.

**An independent local review of D56B** (commit `d26cd61`) repeated tests of its own choice, among them 24,000 random comparisons of the rules, the way of 1,000 invented people and the published vector of the encryption, and found three faults in the copy of a key and in the place of a collection. They were reproduced here and repaired in D56B.1 (threats 18 and 19). A second local review, of `d481fcb`, confirmed these repairs one step after another and found two more: answers that look the same shared a column, and two recoveries at once could leave a key that does not fit (threats 20 and 21, repaired in D56B.2). It is no approval of the security, and neither was the first: the review that section 7 asks for has not taken place.

## 1. What is protected, and who takes part

| Worth protecting | Why |
|---|---|
| The answers | they can be about health, beliefs or work, and can point to a person even without a name |
| That somebody took part at all | the topic alone can say something about them |
| The list of codes and names | it turns codes into people |
| The key of the study | it opens every response |
| The questionnaire and the information as published | answers to other words are other data |
| The numbers of the study | invented, doubled or lost responses change the result |

| Who | Holds | May |
|---|---|---|
| **Respondent** | their answers, until they send them; the code of their response | read, answer, stop, ask for deletion |
| **Researcher** | the questionnaire, the key, the opened responses, the list of codes if there is one | everything of the study |
| **Institution** (the controller, as a rule, together with or instead of the researcher) | the responsibility | decides why and how |
| **Operator of the box** | sealed responses, the page | run it on instruction; never open a response |
| **SAYVIQ** (the owner) | the program | nothing: receives no response, no statistics and no message that a study exists |

## 2. Where trust changes hands

```mermaid
flowchart LR
  A[Researcher's computer<br/>key, table, list of codes] -->|1 page, public key| B[Web server of the institution<br/>not trusted with answers]
  B -->|2 page over HTTPS| C[Browser of the respondent<br/>may be shared, old, or watched]
  C -->|3 sealed response| B
  B -->|4 sealed responses against a secret| A
  A -->|5 tables, reports, backups| D[Everything that is written later]
```

Everything that crosses line 3 or 4 is treated as written by a stranger, although it is sealed: anybody who has the page can seal.

## 3. Threats

*Covered* means that a test at every run holds it; *covered in the prototype* that it was tried once in D56A (`docs/measurements/d56/README.md`); *planned* names the phase that has to show it; *remains* is what no measure here takes away.

**For the questionnaire as a file (D56B), the three that a researcher has to know before anything else:** somebody can change the file before a participant opens it (threat 2); a device can be watched (threat 9); without the key and its copy the answers are lost (threat 11). Sealing does not show who answered, does not stop invented responses (threat 4), and does not make a study anonymous (threat 6).

| # | Threat | Answer of the design | State |
|---|---|---|---|
| 1 | Somebody reads responses on the way or in the box, its backups or after a break-in | sealed on the device for the researcher's key (HPKE); the box has no key | Covered for files (D56B: the published vector of the standard, two independent libraries, every byte changed). The box: covered in the prototype |
| 2 | **The operator, or whoever takes over the web server, changes the page** so that it sends the answers elsewhere | the page as a file avoids the server; the program compares the page on the server with its own copy, on demand and before every import; the institution runs it, not a stranger; the guide asks for a server of its own | Not covered for a file (D56B): **remains** that whoever passes the file on can change it, and a changed page can send the answers elsewhere before they are sealed. A participant cannot see it. The program knows the SHA-256 of every page it made; the researcher is told to give the file out themselves, from a place that only they can write to. For the server: planned (D56D). **Remains:** a page that is changed for one visitor only is not seen by a comparison. Encryption in a web page protects from a curious operator, not from a malicious one, and the texts say so |
| 3 | A response is changed, or taken from another study | authenticated encryption; the study and the fingerprint of the questionnaire are part of it | Covered (D56B) |
| 4 | Invented responses, or one person many times | codes with one response each; a limit for each hour; the report of the import shows bursts and equal answers; nothing is deleted silently | A copy of a response counts once: covered (D56B). Codes for invited people: planned (D56D). **Remains:** with a file or an open link anybody can answer any number of times, and the texts say so |
| 5 | A response that is built to do harm: scripts in text, formulas, huge or broken files, unknown questions | size limit in the box; checked by the program's own rules; unknown questions refused; text is shown as text; formula protection in every table that is written (exists) | Covered (D56B): every field missing, wrong, unknown or from a later version, files that are too large, 12,000 random sets of answers at every run, and hostile texts through CSV, workbook and Word report |
| 6 | The answers show who somebody is: rare combinations, free text, small groups | the program asks at publication whether each background question is needed; counts small groups after the import; free text is marked; no word *anonymous* | Partly covered (D56C): known cases are found. Questions that ask for a name, an address, a code, a day of birth, an exact age or place are named before publishing; the number of people in small groups is counted for the questions that the researcher chooses. **Remains:** a question that asks in other words is not found, free text is not read, and no program can decide whether somebody can be recognised |
| 7 | The address, the browser or the hour of a visit joins the answers | the page asks nothing about the device; the response holds the day only; the box writes no addresses, and names arrive in an order that says nothing | Covered for files (D56B): the response holds the day only, names of files are not stored, and responses are stored in the order of their random identifiers. **Remains:** a mail or a message in which the file comes names its sender, so the researcher can know who sent it. Box: covered in the prototype; **remains:** the web server before it and the network keep their own logs, which only its operator can switch off |
| 8 | The length of a sealed response tells which way somebody went through the questions | filled up to a multiple of 2 KB before sealing | Partly covered (D56B): short answers all make files of one length. **Remains:** this makes the length coarser and does not take it away. A long text makes a longer file, so the length can show that somebody wrote much, and with it which way they took |
| 9 | Somebody else uses the same device: shared computer, browser history, saved form | nothing is stored in the browser; the browser is told not to fill in; the last page says to close the window; no answers in the address | Covered (D56B): nothing is stored in the browser, every field forbids it to remember, and no trace was found in the profiles of Chromium and Firefox. **Remains:** a device that is watched; the questionnaire's file and the saved file stay in the folder for downloads, and the history of the browser names the study: it can be seen that somebody took part, though not what they answered |
| 10 | The connection breaks, or the box is stopped in the middle | the answers stay in the page and can be sent again; the same response sent twice counts once; written to a new name and then renamed | Covered for files (D56B): the page keeps the answers when sealing or saving fails, says so, and saves again. Box: covered in the prototype for repetition; being killed at any moment planned (D56D) |
| 11 | The researcher loses the key | no collection opens before a copy of the key was saved **and read back**; the box deletes nothing that was not confirmed as stored | Covered (D56B): no file for participants before the copy was opened with its password and its key was tried; the copy brings a collection back on another computer, and another copy with a new password can be saved as long as the key is here. **Remains:** without the key and its copy the responses are lost for ever, which is also what protects them |
| 12 | The researcher's computer is lost or read | the key is kept by the operating system's store where there is one; the project is as safe as that computer | Covered (D56B): the key is in the store of the operating system and in no project, backup, page or log. **Remains:** answers that were taken stand in the project in readable form, as today for every project |
| 13 | A link goes to people it was not meant for | codes; closing at once; the page says what the study is before it asks anything | Partly covered (D56C): the page says what the study is before the first question. Codes and closing: planned (D56D) |
| 14 | A false page imitates a study to collect answers or passwords | the page never asks for a password, a payment or an identity number; the information names the institution and a way to ask it; hosted under the institution's address | Partly covered (D56C): the information names who is responsible and how to reach them, and no file is made without it. **Remains:** whoever copies the page can write other names into it, and the program cannot know whether what a researcher writes is true. The address: planned (D56D) |
| 15 | The box is flooded | limits for size, number and time; closed by itself at its end; it stands alone and takes nothing else with it | Size covered; the rest planned (D56D). **Remains:** somebody with means can make a small server unreachable |
| 16 | Somebody withdraws, and their answers live on in tables, files and backups | deletion by the code of the response reaches the project and marks results that used it; what was exported is listed for the researcher | Covered (D56C): every version of every table of every project, the bin and the program's own copies are cleaned in one step that is done or not begun; the data folder is searched byte by byte in the tests; results are marked and enter a new report only after a yes. **Remains:** files that were already given away, backups, mails and copies of the system, which the program names; a single value that a result shows, such as the largest one; what a disk keeps of a deleted file |
| 17 | A part of the program or of its libraries is attacked before it reaches the user | one page without libraries; no new library in the program; locked versions with checksums (exists) | As today |
| 18 | The copy of a key was changed, or holds another key: answers can no longer be opened, or a working key is replaced | everything that the copy says is locked together with the key, and compared after opening; the key is tried on the public key that this computer knows; nothing is changed before that, and what fails is taken back | Covered (D56B.1). **Until then it was not:** only the key itself was protected. **Remains:** a copy from before D56B.1 protects the key and the identifier only. It is used after the researcher has agreed, is marked, and the program asks for a new one. Whoever has the password can make a copy that says something else, and the program cannot know who made one |
| 19 | Answers to one version, or of one study, join the table of another | a collection stands only under the version that it names (identity, version, fingerprint); the same words are not enough; the original version can be put back beside, if the researcher says so | Covered (D56B.1). **Until then the same words were enough.** Responses that came under a wrong version in that way stay where they are, are counted on the page, and no more are taken |
| 20 | Two answers that look the same: people cannot choose between them, or the table joins what they chose | such labels are not published and an older version with them is not given out; an answer is its place in the published version, not its text with the spaces put in order | Covered (D56B.2). **Until then answers that differ in spaces only were counted as one.** The stored responses were right. A table that was made before is named; it is not changed |
| 21 | Two windows, or two programs, change a collection or the store of keys at the same time | one at a time, for the person on this computer; everything is worked out again under the lock; the definition in the database is compared in the writing transaction; a key that may work for another data folder is not replaced; a failed step gives back only what it changed itself | Covered with a stand-in for the store, with threads and with separate processes, and on Windows with two programs and the real Credential Manager (D56B.2; first run on 2026-12-30). **Until then a working key could be replaced.** **Remains:** the database and the store of the operating system cannot be changed in one step: a program that is killed between them leaves a key without its collection, and opening the copy again completes it. An earlier version of the program does not wait for others. The keychains of other systems have not been tried |
| 22 | The code on a receipt leads somebody to a row in a table that was published | tables and exports carry a number in place of the identifier; which number belongs to which code stands in the database of the questionnaire only | Covered (D56C): no exported file of any kind holds a code, searched inside workbooks and bundles too. Tables of the trial build get numbers when their project opens. **Remains:** tables that the trial build exported hold the identifiers; a backup of a project holds the codes, and is not made to be given away |
| 23 | A theme or a picture from somebody else carries a script, an address or hidden data into the page | a theme is a list of checked values without a field for a style sheet, a script or an address; pictures are read and written anew; the page's security policy forbids every connection | Covered (D57): hostile files change nothing but looks |
| 24 | The preview of the page is reached by another program or another person | it listens on this computer only, answers an address with a random word only, and shows a page without a key that saves nothing | Covered (D57). **Remains:** a program that runs under the same account can read what that account can read |

**The tests that hold the covered lines for files** (D56B). A line without a test may not say *covered*.

| # | Tests |
|---|---|
| 1 | `test_survey_keys`: `test_every_step_is_that_of_the_published_vector`, `test_only_this_key_and_this_study_open_it`; `test_survey_responses`: `test_the_private_key_is_nowhere_in_the_database`; `test_given_out`: `test_a_project_s_file_takes_the_collection_along_but_not_the_key` |
| 3 | `test_survey_keys`: `test_one_changed_byte_anywhere_and_it_does_not_open`; `test_survey_responses`: `test_a_changed_character_anywhere`, `test_sealed_for_somebody_else`, `test_another_version_and_another_questionnaire` |
| 5 | `test_survey_responses`: `test_what_is_no_response_file`, `test_what_stands_inside_is_checked_part_by_part`, `test_every_rule_of_the_questionnaire_holds`; `test_respondent_rules`: `test_the_same_answers_are_taken_and_refused`; `test_given_out`: `test_texts_of_strangers_in_tables_and_reports`; `test_respondent_page`: `test_words_of_the_questionnaire_do_nothing` |
| 7 | `test_survey_keys`: `test_an_identifier_is_random_and_a_day_has_no_hour`; `test_survey_responses`: `test_the_order_of_the_files_says_nothing`; `test_respondent_page`: `test_it_asks_nobody_and_keeps_nothing`, `test_the_policy_lets_nothing_out` |
| 8 | `test_respondent_journey`: `test_the_length_of_a_file_says_less`, `test_a_length_still_shows_a_long_text` |
| 9 | `test_respondent_page`: `test_nothing_is_kept_and_nobody_is_asked` |
| 10 | `test_respondent_page`: `test_a_browser_that_cannot_encrypt`, `test_the_end_gives_one_file_in_every_way`; `test_survey_responses`: `test_the_same_file_again_is_no_second_respondent`, `test_all_or_nothing` |
| 11 | `test_given_out`: `test_the_copy_is_opened_before_anything_is_given_out`, `test_without_a_saved_copy_nothing_stays`, `test_the_key_is_gone_and_its_copy_brings_it_back`, `test_on_another_computer`, `test_another_copy_when_the_password_is_forgotten`; `test_key_recovery`: `test_a_key_that_is_gone_or_broken_comes_back` |
| 12 | `test_survey_keys`: `test_the_operating_system_keeps_it`, `test_without_a_store_it_is_not_kept_anywhere`, `test_nothing_readable_is_in_it` |
| 18 | `test_key_recovery`: `test_no_part_of_the_definition_can_be_changed`, `test_a_key_of_another_copy_cannot_be_put_into_it`, `test_it_cannot_be_passed_off_as_one_of_the_older_format`, `test_another_key_pair_with_the_same_identifier`, `test_the_right_key_with_another_definition`, `test_a_wrong_password_and_a_damaged_copy`, `test_the_program_is_stopped_while_the_key_is_stored`, `test_the_database_is_busy`, `test_the_version_cannot_appear`, `test_it_still_opens_and_says_what_it_does_not_protect`; `test_given_out`: `test_a_changed_copy_is_told_as_such`, `test_a_copy_with_another_key_changes_nothing`, `test_a_copy_of_the_trial_version` |
| 19 | `test_key_recovery`: `test_another_version_with_the_same_words_does_not_get_it`, `test_an_independent_study_with_the_same_words_stays_apart`, `test_the_same_version_under_another_local_number`, `test_a_version_number_that_other_words_have`, `test_a_collection_that_a_trial_build_put_under_the_wrong_version`; `test_given_out`: `test_a_copy_of_another_version_is_asked_about`, `test_a_key_under_the_wrong_version_is_told` |
| 20 | `test_answer_identity`: `test_three_people_who_choose_three_different_answers`, `test_two_answers_that_differ_in_spaces_only`, `test_every_pair_has_two_columns_in_the_order_of_the_questionnaire`, `test_answers_that_look_the_same_are_not_published`, `test_it_is_not_given_out_to_anybody_new`, `test_a_table_in_which_answers_were_joined_is_named_and_made_again` |
| 6 | `test_keeping_and_least`: `test_known_cases_are_found`, `test_ordinary_questions_are_left_alone`, `test_against_another_way_of_counting`; `test_care`: `test_the_reasons_go_with_the_version`, `test_small_groups` |
| 13 | `test_page_ways`: `test_what_has_to_be_told_is_seen_in_every_look`; `test_appearance`: `test_step_by_step_until_nothing_is_missing` |
| 14 | `test_page_ways`: `test_what_has_to_be_told_is_seen_in_every_look`; `test_appearance`: `test_step_by_step_until_nothing_is_missing` |
| 16 | `test_withdrawal`: `test_the_answers_are_in_no_file_any_more`, `test_only_this_row_has_gone_from_every_version`, `test_results_are_marked_and_no_others`, `test_done_or_not_begun`, `test_the_same_file_is_not_taken_in_again`, `test_what_a_backup_brings_back_goes_again`, `test_numbers_of_another_computer_are_not_ours`; `test_care`: `test_a_marked_result_enters_no_new_report_in_silence` |
| 22 | `test_care`: `test_no_export_of_any_kind`, `test_a_table_of_the_trial_build_gets_numbers_when_its_project_opens`, `test_a_table_whose_questionnaire_is_not_here` |
| 23 | `test_questionnaire_theme`: `test_no_text_of_a_theme_gets_into_the_style`, `test_only_what_the_format_knows`, `test_a_picture_is_written_anew_without_what_stood_beside_it`, `test_an_address_is_no_picture` |
| 24 | `test_page_preview`: `test_it_listens_on_this_computer_only`, `test_who_does_not_know_the_word_gets_nothing`, `test_another_name_for_this_computer_gets_nothing`, `test_nothing_can_be_sent_to_it` |
| 21 | `test_recovery_at_once`: `test_two_key_pairs_for_an_unknown_collection`, `test_two_versions_put_back_at_once`, `test_a_recovery_that_fails_does_not_take_the_key_of_the_other`, `test_a_key_of_another_data_folder_is_not_replaced`, `test_a_store_that_cannot_be_read_is_not_an_empty_one`, `test_an_older_program_that_does_not_wait`, `test_the_second_process_decided_before_the_first_one_wrote`, `test_again_and_again_at_the_same_moment`, `test_a_process_that_is_killed_holds_up_nobody` |

**Not defended against**, and to be told to researchers: a device with spying software; a state or a company that controls the respondent's network and device; a researcher who breaks their own promise.

## 4. What European law asks

The texts were read on 2026-12-30 (sources in section 8). *Draft* marks guidance that was open for consultation and may change.

| Question | What the text says | What follows for the design |
|---|---|---|
| Are sealed or coded answers personal data? | For whoever can join them to a person, yes. A key kept apart does not make them anonymous (GDPR, Art. 4(1), 4(5), recital 26). For somebody who cannot, they need not be (Court of Justice, C‑413/23 P, 4 September 2025, point 86) – but what participants are told is judged from the controller's side at the time of collection (points 111 and 112) | Treated as personal data everywhere, also in the box. The operator of a box is named in the information for participants |
| When may a study be called anonymous? | When nobody is identifiable by means reasonably likely to be used (recital 26). The draft guidelines on anonymisation name three criteria. Answers to an opinion survey can meet one of them, *no linkage*, provided they hold no demographic data that can be traced to a person (02/2026, point 65); and totals of a small team can point to each member (example 17) | The program never says it. It helps to judge: which questions are background, how small the groups are |
| Who answers for it? | The controller decides why and how (Art. 4(7), 24). Somebody who only stores encrypted data for others is still a processor and needs a contract (Art. 28; EDPB guidelines 07/2020, example on hosting) | The institution is the controller. A box run by the owner would make the owner a processor **even without the key**. This is the reason for D56F being a decision of its own |
| On which basis? | Consent, or another basis such as a task in the public interest (Art. 6); health, beliefs and the like need more (Art. 9). Consent has to be provable, and as easy to withdraw as to give (Art. 7) | The researcher or institution states the basis; the program does not choose it. Consent to take part and the legal basis are shown as two things |
| What has to be told? | Who, how to reach them and the data protection officer, why, on which basis, who receives the data, how long, which rights, the right to complain (Art. 13) | Fields that must be filled before a collection opens |
| Withdrawal and deletion | After a withdrawal data are deleted unless another basis allows keeping them; research has an exception only where deletion would make its aim impossible or seriously harm it (Art. 7(3), 17(3)(d); draft guidelines 1/2026 on research, points 115 and following). Who cannot find a person's data says so and need not collect more to find them (Art. 11) | The code of a response lets a person be found without a name. Who does not keep it cannot be found in an open study, and the page says this **before** the first question |
| As little as needed, protected by design | Art. 5(1)(c), 25, 32 (encryption and pseudonymisation are named), 89(1): what can be done without identifying people is done so | No address, no hour, no device, codes instead of names, sealed on the device |
| How long | not longer than the purpose needs, longer only for research with safeguards (Art. 5(1)(e)) | A date in the information; the box deletes by itself; the program reminds |
| Assessment before the start | Required where a high risk is likely (Art. 35). The Latvian Data State Inspectorate requires it, among others, for research without the person's consent that also meets one of nine criteria (such as sensitive data, vulnerable people, new technology), and for services of the information society offered directly to children | The guide for institutions brings a prepared description of the processing. The institution makes the assessment |
| A loss of data | Told to the authority within 72 hours unless a risk is unlikely (Art. 33); people need not be told where the data are unintelligible to whoever has them, for example encrypted (Art. 34(3)(a)) | A step in the guide |
| Children | Where a service of the information society rests on their consent: from 16, or as low as 13 by national law (Art. 8); in Latvia 13 (Personal Data Processing Law, section 33) | Studies with children stay outside until a lawyer has said how |
| Rights in Latvia | Access, correction, restriction and objection may be limited for research in the public interest where they would prevent it (section 31) | Nothing is limited by the program |
| Cookies and storage on the device | only with consent unless strictly necessary (Directive 2002/58/EC, Art. 5(3)) | The page stores nothing |
| Accessibility | Public bodies: perceivable, operable, understandable, robust (Directive (EU) 2016/2102, Art. 4) | WCAG 2.2 AA as a criterion of every phase |
| Software that is sold or offered in the Union | Cyber Resilience Act (Regulation (EU) 2024/2847): duties to report from 11 September 2026, the rest from 11 December 2027. *Remote data processing* made by the producer belongs to the product (Art. 3(2)) | Whether and how it applies to SAYVIQ is a question for the lawyer, whether or not a box exists |
| What may change | The proposed Digital Omnibus would change the GDPR, among others for research. The EDPB and the EDPS advised against a new definition of personal data (joint opinion 2/2026). No adopted text was found | The design rests on the law in force and does not need a relief |

## 5. How long, and how things are deleted

| Where | Until | Deleted by |
|---|---|---|
| The respondent's browser | the window is closed | nothing is stored |
| The box: a sealed response | the program confirms that it is stored, at the latest 30 days after closing (to be set, shown to participants) | the box itself; a record of numbers only |
| The box: the collection and its page | closing, plus the same time | the box itself; the guide names its backups |
| The project: a response | the date in the information | the researcher, with a reminder; one response by its code; a whole study in one step |
| The project: results and reports | the researcher decides | a result that used a deleted response is marked: it says how many were withdrawn after it, and is not changed silently |
| The list of codes and names | the end of the last measurement | the researcher: the program does not hold it, and reminds |
| The key | the last import, plus the time for questions | the researcher, in one step, with the question whether everything was fetched |

## 6. How it is tested, with invented answers only

*State after D57 and D56C:* the same levels hold for the new page, its ways of showing and its themes, and for taking answers back. *State after D56B.1:* levels 1, 2 and 3 are done for files, level 4 but for a real iPhone and a real Android phone, level 7 for the lines above that say *covered*. Levels 5, 6 and 8 belong to later phases. All of it ran on the project's own computer, and since 2026-12-30 on hosted Windows machines too, with the real Credential Manager.

**No answer of a person at any level.** Respondents are made from a questionnaire by a seed: valid and invalid, complete and broken off, all kinds of questions, three languages, letters of every script, very long text.

| Level | What | When |
|---|---|---|
| 1. The rules | random questionnaires and sets of answers through both languages: the same questions asked, the same answers accepted, the same values. A difference where the page is stricter is on a list; any other difference fails | every run of the tests |
| 2. The files | every field missing, wrong, too long, from a later version; changed at every byte | every run |
| 3. The import | 1,000 invented responses against the same answers typed in the program: the same table, codebook, scale scores, and the same numbers of an analysis | every run |
| 4. The page | three browser engines, two phone sizes and a desktop, keyboard only, axe without a finding, no network; no request but the ones named; texts in EN, LV, RU | every run; a real iPhone and a real Android phone by a person before each release |
| 5. The box | on this computer: 20 at a time, repeated, out of order, too large, too many, closed, wrong secret; killed at random moments 200 times; the disk full; its files, logs and backups searched for every invented word | every run |
| 6. The whole way | a study from publication to the Word report: page, 500 respondents with codes, some sent twice, some withdrawn, some false; what comes out is known in advance and compared to the last cell | every run |
| 7. The threats | one test for each line of section 3 that says *covered*; a line without a test may not say so | every run |
| 8. People | the independent reviewer of the security, with the prototype of an attack for lines 2, 4, 5 and 15; a person with a screen reader | once before the gate |

Levels 1 to 7 need no service: the box listens on 127.0.0.1 inside the test. The checks on GitHub get no address that can be reached from outside.

## 7. The gate before the first real participant

All of these, in writing. Until then the program itself says that remote collection is for trying out with invented answers. For the form as a file alone, without any server, 4 and 5 and the phase D56D fall away; the others do not.

1. D56B, D56C and D56D have met their criteria, and every threat that says *planned* says *covered* or is accepted by name.
2. An independent person has reviewed the security of page, encryption, import and box; what they found is repaired or accepted. *The local review of D56B is not this review: it had neither the box nor the study around the page before it.*
3. A lawyer or a data protection officer has read the information for participants, the roles and the contract for processors, and has said whether an assessment under Art. 35 is needed.
4. The institution that runs the first box has agreed, with a person who answers for it.
5. A trial with invented answers on that box went from the first link to the deletion of everything.
6. The owner has approved it.

## 8. Sources

Read in the original on 2026-12-30.

- Regulation (EU) 2016/679 (GDPR): <https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng>
- Court of Justice, 4 September 2025, *EDPS v SRB*, C‑413/23 P: <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62023CJ0413>. It concerns Regulation 2018/1725, whose definition of personal data the Court calls essentially identical (point 52)
- EDPB guidelines 05/2020 on consent, version 1.1: <https://www.edpb.europa.eu/system/files/documents/files/file1/edpb_guidelines_202005_consent_en.pdf>
- EDPB guidelines 07/2020 on controller and processor, final: <https://www.edpb.europa.eu/system/files/documents/2023-10/EDPB_guidelines_202007_controllerprocessor_final_en.pdf>
- EDPB guidelines 01/2025 on pseudonymisation, *draft of 16 January 2025; no final version was found*: <https://www.edpb.europa.eu/system/files/2025-01/edpb_guidelines_202501_pseudonymisation_en.pdf>
- EDPB guidelines 1/2026 on personal data for scientific research, *draft of 15 April 2026*: <https://www.edpb.europa.eu/system/files/2026-05/edpb_guidelines_202601_scientificresearch_en.pdf>
- EDPB guidelines 02/2026 on anonymisation, *draft of 7 July 2026, consultation closed on 30 October 2026*: <https://www.edpb.europa.eu/system/files/2026-07/edpb_guidelines_202602_anonymisation_v1_en_0.pdf>
- EDPB and EDPS on the Digital Omnibus, joint opinion 2/2026, press release of 11 February 2026: <https://www.edps.europa.eu/system/files/2026-02/edpb-edps_press_release_joint_opinion_on_digital_omnibus_EN.pdf>
- Latvia, Personal Data Processing Law, sections 31 and 33: <https://likumi.lv/ta/en/en/id/300099-personal-data-processing-law>
- Latvia, Data State Inspectorate, processing that needs an assessment (18 December 2018; offered on its page, updated 11 February 2026): <https://www.dvi.gov.lv/lv/novertejums-par-ietekmi-uz-datu-aizsardzibu-nida>
- Directive 2002/58/EC as amended by Directive 2009/136/EC; Directive (EU) 2016/2102; Regulation (EU) 2024/2847: <https://eur-lex.europa.eu>
- RFC 9180, Hybrid Public Key Encryption: <https://www.rfc-editor.org/rfc/rfc9180.html>
- Secure contexts, which browsers ask for encryption: <https://developer.mozilla.org/en-US/docs/Web/API/Crypto/subtle>, and own measurement
