# Into `main`, and to a first public preview

For the owner and for reviewers. State of 2027-01-02.

## 1. In short

- **The whole program is in `main`.** The owner decided on 2027-01-02 to merge pull request [#82](https://github.com/APEFO-LTD/statistical-research-assistant/pull/82), with a merge commit, so that the history and every commit that the records name are kept (D66).
- **That was a decision about the source code.** It is no acceptance of the program, no approval of a method and no release. What people still have to look at is as open as before: section 4.
- **The first public preview is prepared and not published.** It needs one key and the owner's word: section 5.

## 2. What the merge did

```mermaid
graph BT
  main["main: 3aa939c"]
  stack["32 stacked branches, #15 to #71 (Stages 32 to 37)"] --> integration
  parts["Stage 37 in parts, #73 to #78"] --> integration["claude/stage37-integration, #79"]
  brand["gemini/sai-product-ux-strategy, #81"] --> sai
  integration --> sai["claude/sai-continuation, #82"]
  main -- "taken in on 2026-12-31 (908940d)" --> sai
  sai == "merged on 2027-01-02" ==> after["main: the whole program"]
  review["claude/stage37-review, #72: documents of November"] -. "what is still of use: STAGE374_REVIEW_RECORD.md" .-> sai
```

| | |
|---|---|
| **Before it** | `8cb5454` had passed all 20 hosted checks: 3,958 tests on Linux and on a Mac, and all 37 journeys through the packaged and the installed program on Windows. After that commit only these changed: documents and pictures, the register of capabilities and the tool that writes the public pages from it, tests, forms for reports, the list of files that stay out of the package, and the repairs named in the next two rows |
| **What GitHub's own analysis found** | CodeQL looked at the whole program for the first time and named 19 places. One was a real slip: a Latin *a* in a range of Cyrillic letters, by which a Russian title page in capitals was read as a rule for the text. It is repaired, with a test, and another test looks for the same slip everywhere. Two were in the server that plays GitHub for the check of updates, and are closed. The others are no fault: nine in the prototype of D56A, which takes names of 32 hexadecimal digits only and was never part of the program; three ranges of control characters that are meant; four in tests with made-up data |
| **The files** | `main` had been taken into the branch before, so the merge left exactly the files of the branch. Nothing of `main` was lost: its licence and the introduction of its README are there |
| **What an automatic reviewer found** | The repository has one that reads every new pull request (an AI model, no person and no validation). It named seven places. Each was reproduced here with a test before it was repaired: two tables with the same text and other types shared the types of the first; the mark that a withdrawal still waits went with another study; 0 % against 100 % was called decided with three people a group at any α; the corrected test of groups divided by zero when all in a group had answered alike; a scale checked in a pilot study was shown as checked in the main study; the resampling of a very large table asked for gigabytes at once; a reply without text did not count against the daily limit of tokens. None of them was a wrong number in a usual study |
| **Published by it** | the history was looked through for keys, personal data, private documents and the wording of questionnaires that belong to somebody (all 4,642 versions of its files). Nothing was found. Test keys are made up, people and studies are invented |
| **How it went in** | through pull request [#84](https://github.com/APEFO-LTD/statistical-research-assistant/pull/84), the same commit as #82: the automation that works here cannot take the mark *draft* off a pull request. GitHub shows both as merged, by [`60f024e`](https://github.com/APEFO-LTD/statistical-research-assistant/commit/60f024e96b35f21b4e7c9c2d3719fe2b81530b79) |
| **The checks on `main`** | on `60f024e` 17 of the 18 passed that a release rests on, with all 37 journeys through the packaged and the installed program on Windows (`macos-application` at the second try: for the first GitHub had no free Mac). `windows-participants` stopped, and looking for the reason brought out a fault of the page for participants: after *Next* and, within a third of a second, the browser's own way back its buttons did nothing any more. It is repaired with a test. What had stopped the check was another thing, in the test itself ([`CI_COVERAGE.md`](CI_COVERAGE.md), *When a check stops*). Both came into `main` with pull request [#85](https://github.com/APEFO-LTD/statistical-research-assistant/pull/85), and every check runs once more on that commit. The results stand beside [the commit on GitHub](https://github.com/APEFO-LTD/statistical-research-assistant/commits/main), and `tools/release_checks.py` reads them from there before it lets a release begin |
| **The other pull requests** | the 40 open ones from #15 to #81 are closed: each head is in `main`. #72 was closed without merging; [`STAGE374_REVIEW_RECORD.md`](STAGE374_REVIEW_RECORD.md) keeps what it found and says what became of it. **All branches stay** |
| **The way back** | `git revert -m 1 <the merge>` gives `main` its old files in one commit. Nothing outside depends on `main` before the first release |

Anybody can repeat the comparison:

```bash
git fetch origin '+refs/heads/*:refs/remotes/origin/*'
for b in $(git branch -r --format='%(refname:short)' | grep -v HEAD); do
  echo "$(git rev-list --count origin/main..$b) commits outside main: $b"
done
```

Thirteen branches of November (`feature/…`, `fix/…`) show commits outside: they were squashed into `main` at the time, as #1 to #13. `claude/stage37-review` shows its three.

## 3. How `main` is protected

The rule is in [`.github/rulesets/main.json`](../.github/rulesets/main.json): changes by pull request only, no rewriting of the history, no deletion, and five checks that every pull request has (`unittest`, `pruned-runtime`, `windows-sqlite`, `windows-research-journey`, `linux-participants`). Nobody else has to approve, because one person works here; an administrator can let a pull request through when GitHub has no free computer, but cannot push to `main` past it. A test keeps the rule from asking for a check that some pull requests never get.

**It works as soon as the owner imports it:** *Settings → Rules → Rulesets → New ruleset → Import a ruleset*, then the file, then *Create*. A rule cannot be created by the automation that works on this repository.

Weaknesses are reported in private: [`SECURITY.md`](../SECURITY.md).

## 4. What is open behind each issue

The merge closed none of them. *Automatic* names what the checks show; *Open* is what no check can show. An issue stays open until the owner closes it.

| Issue | What it asks for | Automatic | Open |
|---|---|---|---|
| [#80](https://github.com/APEFO-LTD/statistical-research-assistant/issues/80) scales crash, migration window unreadable | no crash in long work with 98 variables, contrast, one corrected installer | both repaired with tests that failed before; the journeys *psychometrics* and *variable-picker*, and *installed-data* for the window that takes over older data | **the owner's own word**, on Windows |
| [#62](https://github.com/APEFO-LTD/statistical-research-assistant/issues/62) release candidate | every journey, installer, update, numbers and three languages from one commit; a person's acceptance beside it | the round of the candidate | **the owner's scenarios 1 to 71** ([`OWNER_ACCEPTANCE.md`](OWNER_ACCEPTANCE.md)) |
| [#14](https://github.com/APEFO-LTD/statistical-research-assistant/issues/14), [#18](https://github.com/APEFO-LTD/statistical-research-assistant/issues/18), [#20](https://github.com/APEFO-LTD/statistical-research-assistant/issues/20), [#31](https://github.com/APEFO-LTD/statistical-research-assistant/issues/31) import of questionnaires | scans, scales in a table, versions kept apart, nothing published unconfirmed | ten journeys with invented documents; real OCR | the owner's own documents, on the owner's computer only |
| [#16](https://github.com/APEFO-LTD/statistical-research-assistant/issues/16), [#17](https://github.com/APEFO-LTD/statistical-research-assistant/issues/17) black window, slow start | a visible window at once | the start is photographed twice a second; four sizes of the display | a computer of a person, Windows 10 and 11 |
| [#19](https://github.com/APEFO-LTD/statistical-research-assistant/issues/19), [#30](https://github.com/APEFO-LTD/statistical-research-assistant/issues/30), [#32](https://github.com/APEFO-LTD/statistical-research-assistant/issues/32), [#68](https://github.com/APEFO-LTD/statistical-research-assistant/issues/68), [#70](https://github.com/APEFO-LTD/statistical-research-assistant/issues/70) the workspace | few decisions, no jump, no lost work | journeys, the harness, pictures | *"Never claim design is approved without user evaluation"* (#19): nobody has evaluated it |
| [#24](https://github.com/APEFO-LTD/statistical-research-assistant/issues/24), [#39](https://github.com/APEFO-LTD/statistical-research-assistant/issues/39), [#40](https://github.com/APEFO-LTD/statistical-research-assistant/issues/40) projects | nothing mixed, nothing lost through an update | journeys *project-a* and *project-b*; update, removal and new installation keep the data | – |
| [#23](https://github.com/APEFO-LTD/statistical-research-assistant/issues/23) size | smaller, without a change of a number | a limit for the size, the numbers inside the package against those from source | – |
| [#41](https://github.com/APEFO-LTD/statistical-research-assistant/issues/41), [#63](https://github.com/APEFO-LTD/statistical-research-assistant/issues/63), [#66](https://github.com/APEFO-LTD/statistical-research-assistant/issues/66) methods, hypotheses | independent numbers, no advice by a p value, a whole study | R and formulas written apart (`validation/`, `review/`), journeys | **a statistician outside the project** |
| [#42](https://github.com/APEFO-LTD/statistical-research-assistant/issues/42), [#67](https://github.com/APEFO-LTD/statistical-research-assistant/issues/67) reports and exchange | files that open elsewhere with the same numbers | the files are read back by other libraries, also by GNU PSPP | Microsoft Word, Excel and IBM SPSS Statistics themselves |
| [#43](https://github.com/APEFO-LTD/statistical-research-assistant/issues/43), [#69](https://github.com/APEFO-LTD/statistical-research-assistant/issues/69) assistant, library | nothing leaves without consent, every answer has its source | simulated providers; the library without a network | a real provider, with the owner's key |
| [#44](https://github.com/APEFO-LTD/statistical-research-assistant/issues/44) installer | one click, no loss, signed before a public release | installed, updated, removed on a clean Windows | **the certificate**, for a stable version |
| [#45](https://github.com/APEFO-LTD/statistical-research-assistant/issues/45) updates | A to B, refusals, rollback | with a key that is made for the check | **the owner's key**, and a first published manifest |
| [#46](https://github.com/APEFO-LTD/statistical-research-assistant/issues/46) display, themes, accessibility | 125 % and 150 % in the real program | `native-dpi` | **a screen reader**; a screen in front of a person |

## 5. The first public preview

A preview is an unsigned *pre-release* on GitHub. It is not built by hand: `release.yml` makes a draft, the owner reads it and publishes it, or does not.

| | |
|---|---|
| **Version** | `1.0.0-preview.300`. Higher than every installer that was built for testing: those are numbered by their run and are below 300. Whoever tried one is offered this one |
| **Ready** | the notes in three languages (`release-notes/1.0.0-preview.300.json`); the installer and its checks; the workflow, which writes a draft only from `main` and only after passed checks; a **rehearsal** of all of it in every pull request, with a key that is thrown away and without the right to write anything; the page of the release, written from the register, so that it cannot promise more; the list of parts with their licences, and the texts of all of them in the installed program; **a question to the open lists of known weaknesses** about every Python package, OpenSSL and SQLite, on the day itself: one that is known stops the draft, unless a reason is written down (`tools/known_weaknesses.py`); **the sources of the OCR engine's libraries under the GPL and the LGPL** as a file of the release |
| **Missing: a key** | the secret `SRA_UPDATE_SIGNING_KEY`. Without it no release is built, because an installed program could not check its own updates. The owner makes it once, on the owner's computer: [`IN_APP_UPDATES.md`](IN_APP_UPDATES.md), *Owner setup*. Never in a chat or a file of the repository |
| **Missing: the owner's word** | 1. *to publish*; 2. *on the name:* the program calls itself SAYVIQ, the installer, its folder and its shortcuts still *Statistical Research Assistant*. A check of SAYVIQ as a trademark is open (D44), and a public release under it is hard to take back |
| **Would be good first** | the owner's scenarios ([`OWNER_ACCEPTANCE.md`](OWNER_ACCEPTANCE.md)); somebody who has never seen the program and installs it on Windows 11; a screen reader |
| **Not needed for a preview** | a certificate, a package for a Mac, the statistician's review. The page says that they are missing |

Then:

1. Add the key as a secret.
2. Look at the checks of the last commit on `main`. One that GitHub had no computer for is cancelled, not passed: run it again ([`CI_COVERAGE.md`](CI_COVERAGE.md), *When a check stops*).
3. *Actions → Release (draft) → Run workflow*, on `main`, with the version and *preview*. It stops at once and names every check that is missing, still runs or did not pass.
4. Read the draft. Install its file on a computer that has never seen the program.
5. Publish. A second workflow then tells installed previews of it. On the same day the changes ([`CHANGELOG.md`](../CHANGELOG.md)), the README and the [installation guide](INSTALLATION.md) say that there is a release, and so does the product's website, where it is published by then.
6. **When it is wrong:** take the release back into a draft and publish the next, higher version. The program never installs an older one ([`STAGE368_RELEASE_CHECKLIST.md`](STAGE368_RELEASE_CHECKLIST.md), section 7).

**A stable version** needs more: a certificate for signing, the owner's acceptance, native readers.

## 6. Risks that remain

| Risk | What limits it | Whose |
|---|---|---|
| Nobody has worked with the whole program on a real Windows computer | 71 written scenarios, invented files for them | the owner |
| A method is right in its numbers and wrong in its advice | the package in `review/`; the page says that no statistician has looked | a statistician |
| The questionnaire as a file is taken for a safe way to collect real answers | it is called a trial in the program, on every page and in the release | the owner; a security specialist and a lawyer before any real use |
| Windows warns before an unsigned installer, and people learn to click it away | the SHA-256 beside it, the words on the page | the owner: a certificate |
| The Latvian and Russian texts mislead | they are called drafts | native readers |
| The key for updates gets lost or known | lost: no update can be offered to those who have the program; known: somebody could offer one of their own | the owner: one copy on paper or in a safe |
| A newer toolkit changes what was checked | the version is locked (Flet 1.1.2). **The preview inside the program (D57, S7) waits for this reason:** it needs Flet 1.2, which came out on 2026-12-24, had three repairs within the next six days, brings another Flutter and changes the lists on every page. It comes after the first preview, with every check and the scenarios again | this work, then the owner |
| A file made to do harm: a PDF, a picture, a project package | current parts, asked about at every release; limits of size, pages and time; a package from somebody else cannot make the program do anything (D64). The part that draws PDFs runs in the program's own process | this work; a security specialist |
| `main` can be changed by a push, and its history rewritten | the rule is ready as a file (section 3) | the owner: two minutes in the settings |

## 7. For a reviewer: where to begin

| To see | Look at, or run |
|---|---|
| what the program claims, and who checked it | [`product/capabilities.json`](product/capabilities.json); `independent_validation` in it is empty and waits for entries such as yours |
| what each hosted check really runs | [`CI_COVERAGE.md`](CI_COVERAGE.md) |
| the last round, commit by commit, with what failed before | [`product/sai/IMPLEMENTATION_STATUS.md`](product/sai/IMPLEMENTATION_STATUS.md), *Tests and CI* |
| the program on Windows and on a Mac in pictures | the artifacts of a round: `windows-gui-e2e` and `windows-installer-evidence` (every step of every journey), `macos-application-evidence` |
| what a release would consist of | the artifact `release-rehearsal`: its page, its list of parts, its manifest |
| whether the numbers are right | `python tools/lab.py regression` (about a minute), [`../validation/README.md`](../validation/README.md); with R and without the program: [`../review/README.md`](../review/README.md) |
| why something is as it is | [`product/sai/IMPLEMENTATION_DECISIONS.md`](product/sai/IMPLEMENTATION_DECISIONS.md), D1 to D66 |

From source, without the hosted checks, in PowerShell or a shell with Python 3.12:

```bash
python -m pip install --require-hashes -r requirements.txt -r requirements-dev.txt
python -m unittest discover -s tests
```

What helps most is what no check can do: install the preview on a computer that has never seen it, work through a study with the Handbook beside it, and write down every place where the program was not understood.
