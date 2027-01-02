# Installing SAYVIQ

| You want to | Go to |
|---|---|
| use the program on Windows | [Windows, with the installer](#windows-with-the-installer) (from the first public preview on) |
| try it today, or work on it | [From source](#from-source): Windows, macOS, Linux |
| read scans | [Reading scans](#reading-scans) |
| know where your data are | [Your data](#your-data) |
| find out why it does not start | [When something goes wrong](#when-something-goes-wrong) |

## Windows, with the installer

**There is no public release yet.** When the first preview is published, it will be on the page [Releases](https://github.com/APEFO-LTD/statistical-research-assistant/releases), and nowhere else. Installers that the automatic checks build are for testing within the project and are not offered.

What to expect then:

1. **You need** Windows 10 or newer, 64-bit, and about 400 MB for the program. Python, the statistical packages and the OCR engine are inside; nothing else has to be installed.
2. **Download** the file `StatisticalResearchAssistant-<version>-Setup.exe`. The installer still carries the program's former name.
3. **Compare its SHA-256** with the one on the page of the release, in PowerShell:

   ```powershell
   Get-FileHash .\StatisticalResearchAssistant-<version>-Setup.exe
   ```

4. **Start it.** The first previews are not signed, so Windows SmartScreen warns before they start (*More info → Run anyway*). Do that only when the SHA-256 is the same.
5. It installs for you alone and asks for no administrator rights.

**Updates** arrive inside the program: it says that a new version is there, checks its signature and its SHA-256, keeps a copy of your projects and installs it when you say so. The question to GitHub can be switched off under *Settings → Updates*. More: [`IN_APP_UPDATES.md`](IN_APP_UPDATES.md).

**To remove it,** use *Settings → Apps* of Windows. Your research data stay unless you ask twice for their deletion. More about the installer: [`WINDOWS_INSTALLER.md`](WINDOWS_INSTALLER.md).

## From source

You need [Git](https://git-scm.com/) and [Python 3.12](https://www.python.org/downloads/). Another version of Python does not work with the locked packages. The packages are installed with their SHA-256 (`--require-hashes`), so what arrives is what was tested. The first start fetches the program's window (Flet) once and needs the network for it; after that the program works without one.

### Windows

```powershell
git clone https://github.com/APEFO-LTD/statistical-research-assistant.git
cd statistical-research-assistant
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements.txt
python app.py
```

When PowerShell refuses to run `Activate.ps1`, allow it for this window alone:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

### macOS

With Apple silicon. On a Mac with an Intel processor one of the locked packages (`cryptography`) has no ready file, and nobody has tried it there.

```bash
git clone https://github.com/APEFO-LTD/statistical-research-assistant.git
cd statistical-research-assistant
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python app.py
```

An automatic check starts the program this way on a Mac and repeats its calculations. Nobody has worked with it there, and there is no package for a Mac.

### Linux

The same commands as on macOS. The automatic checks run all tests of the program on Ubuntu, but **they open no window**. If it does not start, or looks wrong, [tell us](https://github.com/APEFO-LTD/statistical-research-assistant/issues/new/choose) which system it was.

## Reading scans

The program for Windows brings its own OCR engine. From source it uses [Tesseract 5](https://tesseract-ocr.github.io/) with its data for English, Latvian and Russian (`eng`, `lav`, `rus`), when it is there. Everything else works without it.

- **macOS:** `brew install tesseract tesseract-lang`
- **Ubuntu or Debian:** `sudo apt install tesseract-ocr tesseract-ocr-lav tesseract-ocr-rus`
- **Windows:** install it, and either add its folder to `PATH` or set `TESSERACT_CMD` to the full path of `tesseract.exe` before you start the program

*Settings → Offline OCR engine* says which engine was found and which languages it has. The pages are read on your computer and go nowhere.

## Your data

| | Where projects, questionnaires and answers are |
|---|---|
| **Installed on Windows** | `%LOCALAPPDATA%\StatisticalResearchAssistant`. *Settings → Projects and data folder* shows the folder and opens it |
| **From source** | the folder `data` beside the program. Git ignores it. Never put the answers of participants anywhere else in the repository |

The data are **not encrypted**, and neither are backups. Keep them on an encrypted disk (BitLocker, FileVault) when they are about people.

## The first study

Open *Help* with **F1**: the Research Handbook begins with [the path of a study](../handbook/en/study-path.md). The [first tutorial](../handbook/en/tutorial-first-look.md) takes about ten minutes and uses invented data that come with the program (*Home → Try a sample study*).

## When something goes wrong

| What you see | What helps |
|---|---|
| `py` or `python3.12` is not found | Python 3.12 is not installed, or not on the `PATH` |
| *THESE PACKAGES DO NOT MATCH THE HASHES* | The file was changed on its way, or the version of Python is another one. Do not go around it; check the version with `python --version` |
| No window at the first start | The window is fetched once: try again with a connection. Behind a proxy, set `HTTPS_PROXY` first |
| The installed program does not start | `%LOCALAPPDATA%\StatisticalResearchAssistant\logs\startup.log` has one line for each start, and no research data. Add it to your [report](https://github.com/APEFO-LTD/statistical-research-assistant/issues/new/choose) |
| Scans are not read | See [Reading scans](#reading-scans) |

To work on the program and run its tests: [`CONTRIBUTING.md`](../CONTRIBUTING.md).
