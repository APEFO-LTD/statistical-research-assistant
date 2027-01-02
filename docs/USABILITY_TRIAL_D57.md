# A trial of the page for participants, with people and real devices (D57, S8)

2026-12-30. **Prepared, not done.** No person has tried the page, and no real phone, no Mac, no Windows computer and no screen reader. What the program's own tests do is a browser that is told how large a screen is. This page is what the owner and testers need to do the rest; the results go into the tables at its end and nowhere else.

**What the trial can show:** whether people get to the end alone, where they stop, what they touch by accident, and whether the page works on their devices. **What it cannot show:** that one way of showing is better in general, that a questionnaire measures the same in two ways, or that the page is accessible to everybody. Five people find many faults and prove nothing.

## 1. What is needed

- Five people or more who have not seen the program, with **their own** phones: at least one iPhone or iPad, two Android phones of different makers, one computer. Different ages. If you can, somebody who uses a screen reader, and somebody who has made the letters of their phone larger.
- One person who watches and writes. Half an hour for each person.
- The pages and the sheets:

```bash
python tools/usability_pages.py trial-pages --serve
```

It writes twelve pages (four letters in three languages), a page to begin with, and three sheets for the person who watches, and hands them out **in the network of your own computer** until you press Ctrl+C. On a phone in the same Wi-Fi open the address that it shows. The pages are previews: they have no key, make no file and send nothing.

*Why not the file itself:* an iPhone shows only a preview of a page that comes as a file and runs nothing in it. How the file behaves on each device is a question of its own (section 4).

## 2. What people are told

Say it in your own words, and ask for a yes:

- We try the page, not you. There are no right answers, and nothing you do can break anything.
- Please answer as a person whom you make up. Nothing that you tap is saved.
- I write down what the page does and where it is in the way: no name, no age, no sound, no picture of you.
- You can stop at any time and need not say why.

Do not take children. Do not promise that the trial is anonymous: you know who was there. Keep the sheets until the results are in the tables below, then throw them away.

## 3. How it goes

Each person gets **two** pages of the same questionnaire. The letters say nothing about the page; do not explain them. The order changes, because the second page is always easier than the first:

| Person | First | Second |
|---|---|---|
| 1 | A | B |
| 2 | B | C |
| 3 | C | A |
| 4 | B | A |
| 5 | C | B |
| 6 | A | C |
| 7 … | as 1 … | as 1 … |

(A: pages as they were written, as the first version had them. B: the scale side by side. C: one question at a time, which goes on by itself after a tap. D, one section at a time, is for whoever wants to look at it.)

Four steps for each page: open it and begin; answer to the end; go back and change one answer in the middle; look through all answers and finish. Take the time with a watch. Do not help before the person asks or has stood still for a minute. Afterwards ask the three questions on the sheet.

## 4. How the file behaves on each device

With the page of a real collection and **invented answers** (`14_page_for_participants_lv.html` of `tools/acceptance_files.py`, or your own from the program). For each device: does it open by a tap, does the questionnaire begin, can the file with the answers be saved, where is it, can it be sent back, does the program take it.

| Device and system | Browser or app | Opens | Begins | Saves | Taken in | Date, by whom |
|---|---|---|---|---|---|---|
| Windows 10 or 11 | Edge | | | | | *pending* |
| Windows 10 or 11 | Chrome | | | | | *pending* |
| Windows 10 or 11 | Firefox | | | | | *pending* |
| macOS | Safari | | | | | *pending* |
| iPhone or iPad | Files, Mail | | | | | *pending; a preview that cannot be answered is expected* |
| Android | Files, then Chrome | | | | | *pending* |
| Android | a messenger | | | | | *pending* |
| Windows, Narrator or NVDA | Edge or Firefox | | | | | *pending* |
| iPhone, VoiceOver; Android, TalkBack | the pages of section 1 | | | | | *pending* |

## 5. When it is good enough

From the plan ([`QUESTIONNAIRE_EXPERIENCE_D57.md`](./QUESTIONNAIRE_EXPERIENCE_D57.md), section 14). Every person counts, not an average.

| | Good enough |
|---|---|
| Got to the end alone | everybody. One person who does not is a fault to be looked at |
| Answers that were not meant, and questions passed by | on B and C not more than on A |
| Sideways movement, or making the page larger to read it | nobody |
| Knew how much was left | everybody |
| With a screen reader, or letters twice as large | to the end, alone |
| Time | written down as it was. No target, and no comparison in a text for the public |

What was in somebody's way becomes a line in the list of faults, whatever the average says. A fault that stops somebody is repaired before the word *experimental* is taken away.

## 6. Results

*None yet.*

| Person | Device, system, browser | Pages | Alone to the end | Not meant | Stood still at | Said |
|---|---|---|---|---|---|---|
| | | | | | | |

| What was in the way | How many | Repaired in |
|---|---|---|
| | | |

Written by, on: *open*
