# What the hosted checks show, and what they do not

GitHub runs these checks for a push to a pull request, those that its files concern, and all but two of them for every merge into `main`. They are easy to misread, because the same program is looked at in four different ways. This page keeps them apart. It names no result: the results, commit by commit, are in [`product/sai/IMPLEMENTATION_STATUS.md`](product/sai/IMPLEMENTATION_STATUS.md) (*Tests and CI*).

## Four things that are not the same

| | What runs | What it can show | What it cannot |
|---|---|---|---|
| **The desktop program** | The program that people start, in a window of its own that the system draws | That it is installed, starts, draws itself, reacts to buttons, writes its files and calculates there | What a person thinks of it, small letters, colours, a screen reader |
| **The harness** | The same Python code builds every page, and the tests call the handlers of its buttons. There is no window | That the logic, the numbers, the texts and the order of the steps are right, on the system where it runs | Whether the native window draws a page or hands a click over |
| **The web mode of the toolkit** | The program's pages, drawn by Flet's web client in a browser | Pictures, narrow and wide, light and dark, three languages, rules of accessibility | The native client, the dialogs of the system |
| **A browser engine with the page for participants** | The HTML file that participants get (experimental). It is **not** the program | That the questionnaire works in this engine on this system | Safari itself, a phone, a person |

A green check of the last three says nothing about the desktop program on a computer, and none of the four replaces a person ([`OWNER_ACCEPTANCE.md`](OWNER_ACCEPTANCE.md), [`USABILITY_TRIAL_D57.md`](USABILITY_TRIAL_D57.md)).

## The desktop program

| System | From source, in a native window | Packaged | Installed | Somebody presses its buttons |
|---|---|---|---|---|
| **Windows** (Server 2025, 64-bit) | – | started, both interfaces; calculations and OCR repeated inside; four sizes of the display | installed for one person without administrator rights, updated, removed, installed again; the research data stay | **yes**, by a driver that uses UI Automation and the real dialogs of Windows: the journeys, once in the packaged and once in the installed program |
| **macOS** (26, Apple silicon) | started | built there, started, calculations repeated inside. **The package is thrown away: none is offered**, signed or notarised | – | **no** |
| **Linux** | – | – | – | no |

Windows is the system that the program is built for. That it starts on a Mac is shown so that a change that breaks it is seen; it is no promise. The Mac has no journeys, no dialogs, no OCR engine of its own and no check of the Keychain. A program for macOS is planned (`ROADMAP.md`).

## Every check

| Check | Machine | Way | What it does |
|---|---|---|---|
| `gui-journeys` | Windows | **program**, packaged | Builds the program as it is distributed and walks through all journeys of `tools/windows_gui_e2e.py`: imports, analyses, reports, questionnaires, keys, restarts |
| `installer` | Windows | **program**, installed | Builds the installer, installs, walks through the same journeys, updates, removes, installs again |
| `update` | Windows | **program**, installed | An update inside the program from version A to B, with refusals and a download that breaks off |
| `rehearsal` | Windows | **program**, installed | Every step of `release.yml` with a key that is thrown away: build, list of parts, installer, a start of the installed program, manifest for updates, sources of the OCR engine, text of the page. **It asks first whether a part has a known weakness,** so it can fail on a day when nothing here has changed: then no release could be made either. It may only read the repository |
| `native-dpi` | Windows | **program**, packaged | Starts at 100, 125, 150 and 175 % of the system's display scale |
| `windows-ocr-bundle` | Windows | **program**, packaged | Real OCR, the calculations inside the package against those from source, a secure connection in memory, the versions of OpenSSL and SQLite that it runs with, start of both interfaces, list of parts and licences, size |
| `packaging-ab` | Windows | **program**, packaged | Size and start of other ways of packaging; for information |
| `build (a)`, `build (b)`, `compare` | Windows | build only | Two clean machines build one commit; every difference has to be explained |
| `macos-application` | macOS | **program**, from source and packaged | Starts in a native window, shows the workspace, calculates. Nothing is pressed |
| `macos-tests` | macOS | harness | Every test module |
| `unittest` | Linux | harness | Every test, with a real OCR engine |
| `pruned-runtime` | Linux | harness | The same with the packages cut down as in the package for Windows |
| `windows-sqlite` | Windows | harness | Files of projects that are open elsewhere |
| `windows-research-journey` | Windows | harness | Pages and projects on Windows, keys of the assistant in the real Credential Manager |
| `windows-participants` | Windows | harness, then **browser engines** | Keys of questionnaires in the real Credential Manager, also with two programs at once, answers taken back; then the page for participants in Chromium, Firefox and Microsoft Edge |
| `mac-participants` | macOS | **browser engines** | The page for participants in WebKit and Chromium |
| `linux-participants` | Linux | **browser engines** | The page for participants in Chromium, Firefox and WebKit |
| `workspace-screenshots` | Linux | web mode | Pictures of every page and checks of its states in Chromium |

The other two jobs of `release.yml` write a draft of a release and tell installed previews of a published one. They run only when the owner starts them. A draft is made only from `main`, and only when every check that a release rests on has passed on that very commit: `tools/release_checks.py` has their list ([`INTEGRATION_PLAN.md`](INTEGRATION_PLAN.md)). The rule that protects `main` asks for five of them before a pull request is merged, those that start for every change ([`.github/rulesets/main.json`](../.github/rulesets/main.json)).

In a pull request every check runs on the merge of its head with the branch that it goes into. A commit with `[skip ci]` in its message starts none; the last commit with checks is named in `IMPLEMENTATION_STATUS.md`.

**CodeQL** is not in this list, because it has no workflow here: GitHub runs it by the settings of the repository, for a pull request into `main` and once a week. It reads the code for weaknesses and runs nothing. What it finds is for the maintainers, under *Security → Code scanning*; what became of its first 19 findings is in [`INTEGRATION_PLAN.md`](INTEGRATION_PLAN.md), section 2.

## When a check stops

- **It was cancelled, and nobody cancelled it.** GitHub had no free computer: *The job was not acquired by Runner of type hosted*. That happened to two checks on a Mac on 2026-12-31. Run them again; until then they count as not passed, also for a release.
- **A journey stopped, and the picture shows the right page.** The program answered later than the driver looked. The driver waits as a person does: until a page has its title, and while a button is grey, which Windows does not say (it looks at the colour of the words). Eighteen of the journeys also run on Linux in the harness with a program that answers three seconds late (`tests/test_busy_computer.py`), so that such a haste is found there. *is still grey* or *the title of the page is not there* in the log says where to look.
- **A wait in a test of the page for participants ran out, and the page is right.** On a busy Windows, Firefox kept a page, or the answer about it, waiting for up to fifty seconds. The page had gone on in time; the test learned it late. The module was run again and again on GitHub's Windows to find that out (2027-01-02): [19 of 58](https://github.com/APEFO-LTD/statistical-research-assistant/actions/runs/53314820611) runs stopped. With the setting that Mozilla uses for its own automated runs it was [2 of 56](https://github.com/APEFO-LTD/statistical-research-assistant/actions/runs/53318562863), and with two browsers at a time as well, instead of four on four processors, [none of 46](https://github.com/APEFO-LTD/statistical-research-assistant/actions/runs/53322618031). In all three the wait in question was cut off after 15 seconds instead of 30, to see more. No assertion and no waiting time was changed.
- **It passes the second time.** That is written down with the reason, or as not explained. An assertion is not made weaker for it.

## Not covered by any check

- A person in front of any of it, on any system; a screen reader; colours and small letters as people see them.
- The desktop program on Windows 10 and on Windows 11 for people: the hosted machine is a Windows Server.
- An Intel Mac; the Keychain of a Mac; a package for a Mac that is signed.
- Safari itself, Google Chrome itself, any phone or tablet.
- Microsoft Word, IBM SPSS Statistics and Excel opening what the program writes.
- A real provider of an assistant: the checks speak to simulated ones.
- The signed channel of updates with the owner's key: the check makes a key of its own and throws it away.
