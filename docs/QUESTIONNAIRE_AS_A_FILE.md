# A questionnaire as a file for participants (D56B, D56B.1)

2026-12-30. **Experimental, for invented answers only.** The researcher gives a published questionnaire out as one HTML file; participants answer in a browser, without the program and without a network, and give an encrypted file back; the program checks each file and adds the answers to the responses of that version. No server, no account, no cost, nothing online.

**D56B.1, the same day,** repaired three faults that an independent local review of D56B had found and that were reproduced here: what a copy of a key says was not protected, a copy with another key could replace a working one, and a collection of version 1 could be attached to version 2 with the same words (sections 3.3 and 3.4). The review is no approval of the security.

The gate before the first real participant is in [`REMOTE_COLLECTION_SECURITY.md`](./REMOTE_COLLECTION_SECURITY.md), section 7. Until it is passed every page that the program makes says that it is a trial (`survey_form.TRIAL`), and so does the page of the program. The decision and the phases: [`REMOTE_COLLECTION.md`](./REMOTE_COLLECTION.md). What was measured: [`measurements/d56b/README.md`](./measurements/d56b/README.md). For researchers: the Handbook, *A questionnaire as a file for participants*.

## 1. The way

| | The researcher | What the program does |
|---|---|---|
| 1 | writes or imports a questionnaire | the workspace that exists (D45 to D53) |
| 2 | tries it: *Preview*, *See it in the browser* | the same page as participants get, without a key; it saves nothing |
| 3 | *Publish locally…* | the version is fixed: identity, version, fingerprint (D45) |
| 4 | *Give out as a file…*, *Create the key…* | makes a key pair, saves its copy under a password, and opens this copy again before anything can be given out |
| | *Open the copy of a key…*, after a loss or on another computer | works out what the copy can do here, says it, and changes nothing before that (section 3.4) |
| 5 | *Save the file for participants…* | writes one HTML file |
| 6 | passes the file on, and gets files back | nothing |
| 7 | *Choose the files…* | reads all of them, stores nothing, and says what is new, known, twice, refused and why |
| 8 | *Add … to the responses* | stores all that is new in one step, or nothing |
| 9 | *Analyze responses* | the table, codebook, scales and analyses that exist |

## 2. Where it is in the code

| Part | File |
|---|---|
| Which question is asked, what is a valid answer | `survey_rules.py`, moved out of `survey_storage.py` without a change; the same in `respondent/rules.mjs` |
| The key, its copy, sealing and opening | `survey_keys.py`; sealing in the browser: `respondent/seal.mjs` |
| The collection, what a copy of its key can do here, and how each response came | `survey_collection.py`, three tables in the database of the questionnaire |
| Reading, checking and taking files | `survey_responses.py` |
| The page | `survey_form.py` puts it together from `respondent/` (three scripts, one style) |
| The researcher's page | `workspace_collection.py` |
| All texts, English, Latvian and Russian | `collection_text.py` |

Reused as they are: published versions and their table, codebook and scales (`survey_storage.py`), conditions (`questionnaire_logic.py`), questions with several answers (`response_sets.py`), the key store of the operating system (`secret_store.py`), HPKE and AES from `cryptography`, which the package has for the signature of updates. No library was added.

## 3. The three files

They are text, have a version, and hold what is named here and nothing else. A later version is refused as such.

### 3.1 The definition of a collection: `sayviq-collection` 1

It stands in the page and in the copy of the key, and never changes.

    {"format": "sayviq-collection", "format_version": 1,
     "id": "<32 hex>", "created_on": "2026-12-30",
     "questionnaire": {"identity": "<32 hex>", "version": 1, "fingerprint": "<64 hex>"},
     "public_key": "<P-256 point, uncompressed, base64url>"}

**It stands only under the version that it names:** the same identity, the same version and the same fingerprint (`survey_collection.belongs`). The number that a version has in the database of one computer is no part of it, so one version on two computers is one version. The same words under another version number, or of another questionnaire, are something else.

What belongs to a study around it (information for participants, codes, opening and closing) is not in version 1: that is D56C.

### 3.2 A response: `sayviq-response` 1

One response for each file. The file is one line of text, so that it survives as an attachment and as a message:

    sayviq-response.1.<id of the collection>.<base64url of the sealed message>

The name is `sayviq-answers-<first 8 signs of the identifier>.txt`; the import does not look at it. The sealed message is a JSON object, filled with spaces to a multiple of 2,048 bytes. **This makes what a length tells coarser; it does not take it away.** The files of 1,000 invented people, whose answers took between 138 and 1,225 bytes, all had 2,890 characters; a written answer of 1,000 Latvian letters makes 5,621, one of 2,000 makes 8,351. Who sees the file and knows the questionnaire can tell that somebody wrote much, and so, perhaps, which way they took. In the message:

| Field | Holds |
|---|---|
| `format`, `format_version` | `sayviq-response`, 1 |
| `collection`, `questionnaire` | as in the definition |
| `response_id` | 128 random bits, made by the page |
| `completed_on` | the day by the clock of the device; no hour |
| `page` | the version of the page that wrote it |
| `answers` | question → answer, only those that were given: a code or a number is a number, consent is `true`, a date is `2026-12-30`, several answers are a list in the order of the questionnaire, "do not know" is its code |

It names no device, browser, address, language or time of day.

**Encryption.** HPKE ([RFC 9180](https://www.rfc-editor.org/rfc/rfc9180.html)), base mode, one message: DHKEM(P-256, HKDF-SHA256), HKDF-SHA256, AES-256-GCM. `info` is `sayviq-response/1 <collection> <fingerprint>`, so a message for another collection or for other content does not open. The sealed message is the encapsulated key (65 bytes) followed by the ciphertext. The browser calculates with its own functions (WebCrypto), the program with `cryptography`.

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

### 3.4 What an opened copy can do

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

## 4. The page

- One HTML file of about 55 KB for 13 questions, without fonts, libraries, statistics, cookies or addresses. Its security policy names its one script and its one style by their SHA-256 and forbids every connection, form, frame and object.
- A screen for each page of the questionnaire, then a look at all answers with *Change*, then the file. Going back, in the page and in the browser, loses nothing. A question that is no longer asked is not sent; its answer is there again if the question comes back.
- What is missing or not clear is said beside the question, and in a list that leads to it. A number that can be read in two ways ("1,250" on an English page, "1.250" on a Latvian or Russian one) is asked again, never guessed.
- The last screen says that one step is left: a file was saved, nothing was sent, and the researcher has the answers only when the file was given back. It names the file, says in the researcher's words how to give it back, and has three other ways: save it again, hand it to another app where the browser offers that, or copy it as text. It shows a random code of the response, for questions later.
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
| Taken with a note | the day lies in the future or before the collection: the clock of a device can be wrong |

Nothing is stored before the researcher says so. Then all that is new is stored in one transaction, in the order of the random identifiers; what another window stored in the meantime is not stored again. For each response the collection, the questionnaire that it answered (identity, version, fingerprint), the day, the day of the import and the version of the page are kept; for each import the numbers. Names of files are shown and never stored, because they can name a person.

A response that was typed into the program and the same response that came as a file give the same row, codebook, sets, scores and results (`tests/test_respondent_journey.py`, 1,000 invented people).

## 6. Where the file opens

*Tried* means by us, at every run of the tests or by hand. *Read* means that others report it or that it follows from source code: it may be different on a given device. **No real iPhone, iPad, Android phone, Mac or Windows computer was used by us for this phase**, and a browser engine that is told to look like a phone is not a phone.

| Way | What happens | How we know |
|---|---|---|
| **Computer:** saved, then opened in a browser | works: Chromium 159, Firefox 155 and WebKit 26.6, the engine of Safari, at 1280, 390 and 320 pixels | tried, on Linux. Edge, Chrome and Firefox on Windows and Safari on a Mac: pending (`OWNER_ACCEPTANCE.md`, scenario 48) |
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

## 7. What it does not do

- It does not say who answered, whether everybody answered once, or whether somebody invented a response. Whoever has the page can seal.
- It does not make a study anonymous.
- It does not hide that somebody wrote a long text (section 3.2).
- It does not show that a page was changed on its way to a participant. A changed page could send answers elsewhere, and encryption does not help against that. The program knows the SHA-256 of every page it made, which helps the researcher and not the participant.
- It does not protect a device that is watched, and it does not bring back answers when the key and its copy are lost.
- One response cannot be deleted by itself yet, and nothing reminds of a date (D56C).

The whole list, with what was done about each: [`REMOTE_COLLECTION_SECURITY.md`](./REMOTE_COLLECTION_SECURITY.md), section 3.

## 8. Tests

    python -m unittest tests.test_respondent_rules tests.test_survey_keys tests.test_survey_responses \
        tests.test_key_recovery tests.test_respondent_journey tests.test_respondent_page tests.test_given_out

They need node, and for the page node with Playwright. Without them the tests that need them are skipped and say so. More browser engines, accessibility rules and other random numbers: the first lines of `tests/test_respondent_page.py` and `tests/test_respondent_rules.py`.

A demonstration with a questionnaire, a public key and the files of 40 invented people:

    python tools/demonstration_study.py <folder>
