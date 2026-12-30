# A questionnaire of D56B, as it was

Made on 2026-12-30 with the program at commit `d481fcb`, before the formats changed (D57 S1, D56C C1). Every word and every answer is invented, and the key opens nothing but these two files. The password of the copy is `seven invented words`.

| File | What it is |
|---|---|
| `survey_….sqlite3` | the published questionnaire with its collection (`sayviq-collection` 1) and the note of its page |
| `copy.key.json` | the copy of the private key (`sayviq-key` 2) |
| `page.html` | the file for participants (page 1), byte for byte |
| `answers_1.txt`, `answers_2.txt` | `sayviq-response` 1, saved by Chromium from that page |

`tests/test_older_collections.py` opens them with the program of today.
