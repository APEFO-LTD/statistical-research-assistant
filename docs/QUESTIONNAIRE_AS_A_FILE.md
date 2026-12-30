# A questionnaire as a file for participants (D56B, D57, D56C)

2026-12-30. **Experimental, for invented answers only.** The researcher gives a published questionnaire out as one HTML file; participants answer in a browser, without the program and without a network, and give an encrypted file back; the program checks each file and adds the answers to the responses of that version. No server, no account, no cost, nothing online.

**D56B.1, the same day,** repaired three faults that an independent local review of D56B had found and that were reproduced here: what a copy of a key says was not protected, a copy with another key could replace a working one, and a collection of version 1 could be attached to version 2 with the same words (sections 3.3 and 3.4). The review is no approval of the security. **D56B.2** repaired two more, of a second review: answers that look the same, and two windows at once.

**Since D57 and D56C, the same day,** the page can be shown in four ways and in a theme of the researcher ([`QUESTIONNAIRE_EXPERIENCE_D57.md`](./QUESTIONNAIRE_EXPERIENCE_D57.md)), participants are told what the study is before the first question, and answers can be taken back and have a last day ([`DATA_LIFECYCLE.md`](./DATA_LIFECYCLE.md)). The formats of the collection and of a response went to version 2 for it, once and together. Files and collections of version 1 are read as before (`tests/test_older_collections.py`, with real files of the trial build).

The gate before the first real participant is in [`REMOTE_COLLECTION_SECURITY.md`](./REMOTE_COLLECTION_SECURITY.md), section 7. Until it is passed every page that the program makes says that it is a trial (`survey_form.TRIAL`), and so does the page of the program. The decision and the phases: [`REMOTE_COLLECTION.md`](./REMOTE_COLLECTION.md). What was measured: [`measurements/d56b/README.md`](./measurements/d56b/README.md). For researchers: the Handbook, *A questionnaire as a file for participants*.

## 1. The way

| | The researcher | What the program does |
|---|---|---|
| 1 | writes or imports a questionnaire | the workspace that exists (D45 to D53) |
| 2 | tries it: *Preview*, *See it in the browser*; chooses how it looks: *Appearance* | the same page as participants get, without a key; it saves nothing. A window with four sizes follows the settings |
| 3 | *Publish locally…* | the version is fixed: identity, version, fingerprint (D45) |
| 4 | *Give out as a file…*, *Create the key…* | makes a key pair, saves its copy under a password, and opens this copy again before anything can be given out |
| | *Open the copy of a key…*, after a loss or on another computer | works out what the copy can do here, says it, and changes nothing before that (section 3.4) |
| 5 | writes *Information for participants*: who, why, how long, how to take answers back, and what may be refused | no file is made while a needed field is empty |
| 5a | *Save the file for participants…* | writes one HTML file, and keeps the form and the text that it shows |
| 6 | passes the file on, and gets files back | nothing |
| 7 | *Choose the files…* | reads all of them, stores nothing, and says what is new, known, twice, refused and why |
| 8 | *Add … to the responses* | stores all that is new in one step, or nothing |
| 9 | *Analyze responses* | the table, codebook, scales and analyses that exist; a column for each choice, and one for the form as soon as there is more than one |
| 10 | *Care of the answers* | how long they are kept, taking one back, the end of the study, small groups, what was done ([`DATA_LIFECYCLE.md`](./DATA_LIFECYCLE.md)) |

## 2. Where it is in the code

| Part | File |
|---|---|
| Which question is asked, what is a valid answer | `survey_rules.py`, moved out of `survey_storage.py` without a change; the same in `respondent/rules.mjs` |
| The key, its copy, sealing and opening | `survey_keys.py`; sealing in the browser: `respondent/seal.mjs` |
| The collection, what a copy of its key can do here, and how each response came | `survey_collection.py`, three tables in the database of the questionnaire |
| Reading, checking and taking files | `survey_responses.py` |
| The page | `survey_form.py` puts it together from `respondent/`: `rules.mjs` (what is an answer), `seal.mjs` (encryption), `flow.mjs` (which screens there are; its twin is `questionnaire_flow.py`), `parts.mjs` and `ways.mjs` (how a question and a screen are drawn), `page.mjs` (going about), `page.css` |
| Way of showing, theme, form, information | `questionnaire_presentation.py`, `questionnaire_theme.py`, `survey_forms.py`, `survey_information.py` |
| The researcher's page | `workspace_collection.py`, with `workspace_information.py`, `workspace_appearance.py` and `workspace_care.py`; the preview that follows: `page_preview.py` |
| All texts, English, Latvian and Russian | `collection_text.py`, `appearance_text.py`, `care_text.py` |

Reused as they are: published versions and their table, codebook and scales (`survey_storage.py`), conditions (`questionnaire_logic.py`), questions with several answers (`response_sets.py`), the key store of the operating system (`secret_store.py`), HPKE and AES from `cryptography`, which the package has for the signature of updates. No library was added.

## 3. The files and their parts

They are text, have a version, and hold what is named here and nothing else. A later version is refused as such.

### 3.1 The definition of a collection: `sayviq-collection` 2

It stands in the page and in the copy of the key, and never changes.

    {"format": "sayviq-collection", "format_version": 2,
     "id": "<32 hex>", "created_on": "2026-12-30",
     "questionnaire": {"identity": "<32 hex>", "version": 1, "fingerprint": "<64 hex>"},
     "public_key": "<P-256 point, uncompressed, base64url>"}

**It stands only under the version that it names:** the same identity, the same version and the same fingerprint (`survey_collection.belongs`). The number that a version has in the database of one computer is no part of it, so one version on two computers is one version. The same words under another version number, or of another questionnaire, are something else.

**Version 2** has the same fields as version 1. The number says what its pages do: they show the information, and every response names it and the form. So a collection of version 2 takes responses of version 2 only and refuses one that says less; a collection of version 1 can have old pages out there and takes both. A collection stays in the version in which it was made.

What a participant is told, how the page looks and what happens to the answers later are not part of it: they can change while the collection runs, and have numbers of their own (3.5 to 3.8).

### 3.2 A response: `sayviq-response` 2

One response for each file. The file is one line of text, so that it survives as an attachment and as a message:

    sayviq-response.2.<id of the collection>.<base64url of the sealed message>

The name is `sayviq-answers-<first 8 signs of the identifier>.txt`; the import does not look at it. The sealed message is a JSON object, filled with spaces to a multiple of 2,048 bytes. **This makes what a length tells coarser; it does not take it away.** The files of 1,000 invented people, whose answers took between 138 and 1,225 bytes, all had 2,890 characters; a written answer of 1,000 Latvian letters makes 5,621, one of 2,000 makes 8,351. Who sees the file and knows the questionnaire can tell that somebody wrote much, and so, perhaps, which way they took. In the message:

| Field | Holds |
|---|---|
| `format`, `format_version` | `sayviq-response`, 2 |
| `collection`, `questionnaire` | as in the definition |
| `response_id` | 128 random bits, made by the page |
| `completed_on` | the day by the clock of the device; no hour |
| `page` | the version of the page that wrote it |
| `form` | the fingerprint of the form in which the questions were shown (since version 2) |
| `information` | the fingerprint of the text that this person was told (since version 2) |
| `choices` | what could be refused → `true`, `false`, or `null` where nothing was chosen (since version 2) |
| `answers` | question → answer, only those that were given: a code or a number is a number, consent is `true`, a date is `2026-12-30`, several answers are a list in the order of the questionnaire, "do not know" is its code |

It names no device, browser, address, language or time of day.

**Encryption.** HPKE ([RFC 9180](https://www.rfc-editor.org/rfc/rfc9180.html)), base mode, one message: DHKEM(P-256, HKDF-SHA256), HKDF-SHA256, AES-256-GCM. `info` is `sayviq-response/2 <collection> <fingerprint>` (`/1` for version 1), so a message for another collection or for other content does not open. The sealed message is the encapsulated key (65 bytes) followed by the ciphertext. The browser calculates with its own functions (WebCrypto), the program with `cryptography`.

### 3.3 The copy of a key: `sayviq-key` 2

    {"format": "sayviq-key", "format_version": 2, "made_with": "…", "title": "…",
     "collection": {…}, "key": "<JWE>"}

`key` is a JWE in compact form (RFC 7516, 7518): PBES2-HS512+A256KW with 600,000 rounds, A256GCM, `kid` the identifier of the collection. Locked in it stands **everything that the file says beside it, and the private key** as a JWK (RFC 7517):

    {"format": "sayviq-key", "format_version": 2, "made_with": "…", "title": "…",
     "collection": {…}, "key": {"kty": "EC", "crv": "P-256", "x": …, "y": …, "d": …, "kid": …, "use": "enc"}}

A password has 12 to 200 characters. The title and the definition can be read without it, so that a researcher sees what a copy belongs to; **they are believed only after the locked part has said the same.** When the two differ in anything, or the private key does not fit the public key beside it, the copy is refused as changed and nothing is taken from it. Readable replicas of what is locked, compared after opening, are what RFC 7519 describes in section 5.3; no method of our own was added. What it does not show is who made the copy: whoever has the password can make another.

**Format 1** (D56B, for some hours) locked the key and the identifier only. Such a copy still opens, and the program says what it cannot confirm:

- the identifier and the public key are compared with the locked part, and a difference is refused;
- where this computer knows the collection, its own record is the measure and not the file;
- where it does not, the researcher is told that the title, the questionnaire, the version and the day were not protected, and has to agree. The collection keeps the mark `unprotected`, and the page asks for another copy until one in format 2 was opened.

A copy in format 2 cannot be passed off as one in format 1: what is locked in it would still say what it is.

### 3.4 What an opened copy of a key can do

`survey_collection.recovery` works it out and changes nothing; `recover` does it, all of it or nothing. The collection that a copy names …

| … | What happens |
|---|---|
| is here in its place, with this public key | its key is kept again if it was lost or does not fit. A key that fits is not touched |
| is here with **another public key** | refused: another key |
| is here with another questionnaire, version, content or day | refused: the copy and this computer contradict each other |
| is here on the page of another version | refused, and the place is named |
| is not here, and this page is the version that it names | attached |
| is not here, and the version that it names is on another page | refused, and that version is named |
| is not here, nor is its version, but this page has the same words | **the researcher is asked:** the original version can be put back beside this one, with its own identity, number and responses. Nothing that is here changes |
| … and its number belongs to other words here | refused |
| is not here, and this page has other words | refused |

- The key goes into the store of the operating system and the collection into the database in one step; when anything fails, or the program is stopped by an error, both are as before. The version that is put back is made in a folder of its own and appears at the end by a new name. A power cut between the two can leave a key without a collection in the store; opening the copy again puts it right.
- A version that was put back says so instead of the day on which it was published, which is not known here.
- D56B could put a collection under a wrong version. Such a collection takes no more answers; the page says which version its participants answered and how many of their responses stand in this table. They are neither moved nor deleted.
- An unchanged file of a published version keeps its version number when it is published on another computer, if the number is free there ([`QUESTIONNAIRE_EXCHANGE.md`](./QUESTIONNAIRE_EXCHANGE.md)).

The private key itself is kept by the Windows Credential Manager (entry `StatisticalResearchAssistant/collection/<id>`). Where a system has no such store, the copy is opened before each import. The key is never in a project file, a questionnaire file, the page, a log or a message.

### 3.5 The way of showing: `sayviq-presentation` 1

    {"format": "sayviq-presentation", "format_version": 1, "way": "section",
     "sections": {"<first question of a section>": "compact"}, "auto_advance": false, "progress": true,
     "limits": {"ways": ["classic", "section"], "no_advance": true, "no_pictures": false,
                "source": "…", "opened": false}}

`way` is `section`, `compact`, `single` or `classic`; `sections` names those that have a way of their own. `limits` are the rules of a standardised instrument with their source, or `{}`. **It holds nothing about the questions:** their words, order, names, codes, scoring and rules are those of the version, and the fingerprint of the version does not know the presentation.

### 3.6 The look: `sayviq-theme` 1

Eleven colours for light and for dark, letters (family of the device, size, headings, line spacing), shape (width, density, corners, buttons), progress (steps, bar, words), a logo with its description and who allowed it, a picture behind the page. Checked field by field: known names, numbers within limits, colours as `#rrggbb`, pictures as PNG, JPEG or WebP that the program writes anew and that have at most 200 KB. **There is no field for a style sheet, a script or an address,** and only checked values reach the page. A theme can be saved as a file (`….theme.json`) and opened; its file is a stranger's file and is read as one.

### 3.7 What participants are told: `sayviq-information` 1

`fields` (`responsible`, `contact`, `purpose`, `asked`, `kept`, `withdraw`, and `office`, `basis`, `recipients`, `rights`, `complaint`), `kept_until`, `withdraw_until` (`""`: cannot be taken back), `choices` (`id`, `content`). Who allowed a logo and what the researcher noted for themselves is not in the page.

### 3.8 The form: `sayviq-form` 1

What was given out: the presentation, the theme, the words of the welcome and of the end, the language of the questions and of the buttons, how the file is given back, the version of the page, and the fingerprint of the information. It gets the next number when anything of it changed. **None is ever written over,** so it can be said later what a person saw. Forms and informations stand in the database of the questionnaire (tables `forms` and `information`) and travel with a project's backup.

## 4. The page

- One HTML file of about 85 KB for 13 questions (100 KB is the limit that a test holds), without fonts, libraries, statistics, cookies or addresses. Its security policy names its one script and its one style by their SHA-256 and forbids every connection, form, frame and object.
- First the welcome, *About this study* and how it works; then the choices, if there are any; then the questions, by section, as a compact scale, one at a time or as they were written; then a look at all answers with *Change*, then the file and the receipt.
- **One question can go on by itself** after a tap on a single answer. It is off unless the researcher switches it on, the page says so before the first question, and a participant can switch it off there. It never goes on after the arrow keys, while somebody types or chooses several, on a second visit, or to the end.
- The compact scale gives the list back by itself where an answer would be narrower than 44 pixels, and in a browser that does not know its style.
- A second tap within a third of a second after a screen came does nothing: it was meant for the screen before. Going back, in the page and in the browser, loses nothing. A question that is no longer asked is not sent; its answer is there again if the question comes back.
- What is missing or not clear is said beside the question, and in a list that leads to it. A number that can be read in two ways ("1,250" on an English page, "1.250" on a Latvian or Russian one) is asked again, never guessed.
- The last screen says that one step is left: a file was saved, nothing was sent, and the researcher has the answers only when the file was given back. It names the file, says in the researcher's words how to give it back, and has three other ways: save it again, hand it to another app where the browser offers that, or copy it as text. It shows a random code of the response and offers a receipt: the study, how to reach the researcher, until when answers can be taken back, the code, and no answer.
- Before the file for participants can be saved, the researcher's page says for whom it is (people with a computer), that nothing real but browser engines on Linux was tried, and that it is no online survey.
- Nothing is written to the storage of the browser, and every field forbids the browser to remember it.
- **What stays out of the file:** which scale an item belongs to, which items are reversed, the source of the questionnaire, names of files, projects, data, other responses, the private key.
- The page speaks English, Latvian or Russian; the questionnaire keeps its own language and wording. The researcher states both, *Language of the questions* and *Language of the buttons*, and both are noted with the saved page. When they differ, the page marks the questions with their language, so that a screen reader reads them right.
- The longest words and labels that a questionnaire may have wrap at 320 pixels; nothing is cut off and nothing has to be moved sideways.
- The page may be stricter than the program, never more generous: numbers are written with digits, a sign and one decimal mark.

## 5. The import

Every file is treated as written by a stranger: whoever has the page can seal. The program never repairs, leaves out, recodes or reinterprets an answer.

| Said as | When |
|---|---|
| **New** | everything fits |
| **Stored before**, **Twice among these** | the same identifier with the same answers. It is counted once, however often it comes |
| Refused: no response at all | larger than 3 MB, unreadable, empty, an archive, another kind of file, the questionnaire's page itself |
| Refused: cannot be opened | cut off or damaged, changed on the way or sealed for another key, the key is not here, written by a later version |
| Refused: belongs elsewhere | another version of this questionnaire, another questionnaire of this computer, a collection that this computer does not have, a collection that D56B put under a wrong version here |
| Refused: does not fit | a field missing, unknown or of a wrong form; the name of the question and what is wrong: needs an answer, unknown code or answer, several answers that exclude each other, a number, text or date that is none, no consent, a question that does not exist or was not asked, an answer in another form |
| Refused: contradiction | the same identifier with other answers. The program does not decide which one is right, and takes none |
| Refused: taken back, or its time was over | with the day ([`DATA_LIFECYCLE.md`](./DATA_LIFECYCLE.md), section 3) |
| Taken with a note | the day lies in the future or before the collection: the clock of a device can be wrong; the form or the information is not known here, because the page was made on another computer |

Nothing is stored before the researcher says so. Then all that is new is stored in one transaction, in the order of the random identifiers; what another window stored in the meantime is not stored again. For each response the collection, the questionnaire that it answered (identity, version, fingerprint), the day, the day of the import, the version of the page, the form, the information and the choices are kept; for each import the numbers. The table has a number for each response (`response_number`) and never the identifier: a receipt shows its first signs. Names of files are shown and never stored, because they can name a person.

A response that was typed into the program and the same response that came as a file give the same row, codebook, sets, scores and results (`tests/test_respondent_journey.py`, 1,000 invented people).

## 6. Where the file opens

*Tried* means by us, at every run of the tests or by hand. *Read* means that others report it or that it follows from source code: it may be different on a given device. **No real iPhone, iPad or Android phone was used by us, and no person has sat in front of the page on Windows or on a Mac:** there the tests run on machines of GitHub. A browser engine that is told to look like a phone is not a phone.

| Way | What happens | How we know |
|---|---|---|
| **Computer:** saved, then opened in a browser | works: Chromium 159, Firefox 155 and WebKit 26.6, the engine of Safari, at 1280, 390 and 320 pixels; on Windows the same Chromium and Firefox and Microsoft Edge 159 itself, on a Mac the same WebKit and Chromium | tried by the tests: on Linux, and since 2026-12-30 on Windows Server 2025 and on macOS 26. By a person, on Windows and in Safari on a Mac: pending (`OWNER_ACCEPTANCE.md`, scenario 48) |
| **Safari on a Mac,** with the keyboard alone | Tab stops at fields of text only. Option and Tab together reach the answers and the buttons, and so does Tab after a setting of Safari (*Press Tab to highlight each item on a webpage*) | tried by the tests in WebKit on macOS 26, with Option and Tab. The rest is read: reports in WebKit's own list of faults [11, 12] |
| **iPhone, iPad:** a tap in Files, Mail or a messenger | a preview (Quick Look) that draws the page and runs no script. The page then says that the questionnaire has not started and asks for a computer | read: tests of others on iOS 26.3, 27.2 and iPadOS 26.5 in Apple's simulator [1, 2]. No statement of Apple was found. What the page shows without scripts: tried in three engines |
| **iPhone, iPad:** opening the file in Safari | not offered by the system | read: users in Apple's community [3], and [1] |
| **Android:** Files → *Open with* → Chrome | the page's script runs, at an address that begins with `content://` | read: a test of others with Android 16 in Google's emulator [4]. Chromium counts `content` among its local addresses [5], and offers encryption to those [6]. **Whether the file with the answers can be saved from there was not found anywhere** |
| **Android:** the system's own *HTML Viewer* | nothing can be answered: scripts are switched off | read, in its source code [7], and [4] |
| **E-mail:** as an attachment | can be held back. Gmail and Outlook do not name `.html` among the types they block [8, 9], but an administrator can add it [10], and web pages in attachments are a common way of fraud, so that filters and careful people distrust them | read |
| **E-mail, messenger:** opened without saving | what opens it is a preview of the mail program or the app, which often runs no script. Save the file first | not looked into for each program |
| **A shared folder, a course page, a USB stick** | the file is downloaded and opened from the computer, as in the first line. A preview inside the web page of the service is no way to answer | not tried with a named service |
| **Printed on paper** | not supported; the page is not made for it | – |

**Not supported,** and said so in the program and in the Handbook: answering on an iPhone or iPad, answering inside a mail program or a messenger, one file for several people one after the other without opening it anew, going on later with a half-finished questionnaire (closing the page loses the answers, and the browser asks before it), recognising who answered.

For a study whose participants have only phones the honest advice stays: the survey system of the institution, and the import of its table (D42).

Sources, read on 2026-12-30:

1. Convika, *How to open an HTML file on iPhone*: <https://convika.com/guides/open-html-file-on-iphone/>. A company that sells a way around the problem; its tests are described step by step
2. The same, *How to run a local HTML file with its JavaScript on iPhone or iPad*: <https://convika.com/guides/run-html-file-with-javascript-on-iphone-ipad/>
3. Apple Community, *How to open local html files in safari*: <https://discussions.apple.com/thread/256102223>. Users, not Apple
4. Convika, *How to open an HTML file on Android in Chrome mobile*: <https://convika.com/guides/open-html-file-on-android/>
5. Chromium, `chrome/common/chrome_content_client.cc`, `AddAdditionalSchemes` (main, version 162.0.8249): <https://github.com/chromium/chromium/blob/main/chrome/common/chrome_content_client.cc>
6. Chromium, `is_potentially_trustworthy.cc` (120.0.6099.109): <https://github.com/chromium/chromium/blob/120.0.6099.109/services/network/public/cpp/is_potentially_trustworthy.cc>; encryption needs such an address: <https://developer.mozilla.org/en-US/docs/Web/API/Crypto/subtle>
7. Android, `HTMLViewerActivity.java`: <https://android.googlesource.com/platform/packages/apps/HTMLViewer/+/refs/heads/main/src/com/android/htmlviewer/HTMLViewerActivity.java>
8. Google, *File types blocked in Gmail*: <https://support.google.com/mail/answer/6590>
9. Microsoft, *Blocked attachments in Outlook*: <https://support.microsoft.com/en-us/office/blocked-attachments-in-outlook-434752e1-02d3-4e90-9124-8b81e49a8519>
10. Microsoft, `Set-MalwareFilterPolicy`: <https://learn.microsoft.com/en-us/powershell/module/exchangepowershell/set-malwarefilterpolicy>
11. WebKit, bug 236725, *AX: clicking an input radio/checkbox should focus it*: <https://bugs.webkit.org/show_bug.cgi?id=236725>
12. WebKit, bug 272584, *Radio buttons are not focusable in tab order or by clicking*: <https://bugs.webkit.org/show_bug.cgi?id=272584>

## 7. What it does not do

- It does not say who answered, whether everybody answered once, or whether somebody invented a response. Whoever has the page can seal.
- It does not make a study anonymous.
- It does not hide that somebody wrote a long text (section 3.2).
- It does not show that a page was changed on its way to a participant. A changed page could send answers elsewhere, and encryption does not help against that. The program knows the SHA-256 of every page it made, which helps the researcher and not the participant.
- It does not protect a device that is watched, and it does not bring back answers when the key and its copy are lost.
- It does not reach what left the program: exports, backups, mails ([`DATA_LIFECYCLE.md`](./DATA_LIFECYCLE.md), section 4).
- It does not show that a questionnaire measures the same in two ways of showing.

The whole list, with what was done about each: [`REMOTE_COLLECTION_SECURITY.md`](./REMOTE_COLLECTION_SECURITY.md), section 3.

## 8. Tests

    python -m unittest tests.test_respondent_rules tests.test_survey_keys tests.test_survey_responses \
        tests.test_key_recovery tests.test_respondent_journey tests.test_respondent_page tests.test_given_out \
        tests.test_questionnaire_flow tests.test_questionnaire_theme tests.test_page_ways tests.test_older_collections \
        tests.test_appearance tests.test_withdrawal tests.test_care

They need node, and for the page node with Playwright. Without them the tests that need them are skipped and say so. More browser engines, accessibility rules and other random numbers: the first lines of `tests/test_respondent_page.py` and `tests/test_respondent_rules.py`.

A demonstration with a questionnaire, a public key and the files of 40 invented people:

    python tools/demonstration_study.py <folder>
