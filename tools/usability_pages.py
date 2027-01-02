"""What a trial with people and phones needs (docs/USABILITY_TRIAL_D57.md):
an invented questionnaire in three languages and four ways of showing, a page
to begin with, and a sheet for the person who watches.

    python tools/usability_pages.py <folder>
    python tools/usability_pages.py <folder> --serve      # for phones in the same room

**The pages are previews: they have no key, make no file and send nothing.**
Whoever tries them gives invented answers, and nothing of what they tap is
kept anywhere. ``--serve`` hands the folder out in the network of this
computer for as long as the trial lasts, because an iPhone does not open a
page from a file; it takes nothing back.
"""

from __future__ import annotations

from functools import partial
import html
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socket
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import questionnaire_presentation as qp  # noqa: E402
import survey_form  # noqa: E402
from survey_rules import validate_questions  # noqa: E402

LANGUAGES = ("en", "lv", "ru")
# The letter stands on the page, not the way: who tries it is not told what is expected of it.
WAYS = {"A": {"way": "classic"}, "B": {"way": "compact"}, "C": {"way": "single", "auto_advance": True}, "D": {"way": "section"}}
TITLE = ("An invented study about invented neighbours", "Izdomāts pētījums par izdomātiem kaimiņiem", "Вымышленное исследование о вымышленных соседях")
ABOUT = ("Please answer as somebody you make up. Nothing is saved.", "Lūdzu, atbildiet kā cilvēks, kuru izdomājat. Nekas netiek saglabāts.", "Пожалуйста, отвечайте за человека, которого вы придумали. Ничего не сохраняется.")
SCALE = (("disagree", "rather disagree", "neither", "rather agree", "agree"), ("nepiekrītu", "drīzāk nepiekrītu", "ne tā, ne tā", "drīzāk piekrītu", "piekrītu"),
         ("не согласен(на)", "скорее не согласен(на)", "ни то ни другое", "скорее согласен(на)", "согласен(на)"))
HEADS = (("About you", "The neighbours", "To end with"), ("Par jums", "Kaimiņi", "Nobeigumam"), ("О вас", "Соседи", "В заключение"))
ITEMS = (
    ("My neighbours greet me on the stairs.", "Kaimiņi mani sveicina kāpnēs.", "Соседи здороваются со мной на лестнице."),
    ("I know the names of most of them.", "Es zinu vairuma kaimiņu vārdus.", "Я знаю имена большинства соседей."),
    ("Their dog barks at the moon.", "Viņu suns rej uz mēnesi.", "Их собака лает на луну."),
    ("I would lend them my ladder.", "Es viņiem aizdotu savas kāpnes.", "Я дал(а) бы им свою лестницу."),
    ("The house is quiet after ten in the evening.", "Pēc desmitiem vakarā mājā ir klusums.", "После десяти вечера в доме тихо."),
    ("We water each other's flowers.", "Mēs aplejam cits cita puķes.", "Мы поливаем цветы друг друга."),
    ("I hear more of their music than I want to.", "Es dzirdu viņu mūziku vairāk, nekā gribētu.", "Я слышу их музыку чаще, чем хотелось бы."),
    ("Somebody would notice if I were away for a week.", "Kāds pamanītu, ja es nedēļu būtu prom.", "Кто-нибудь заметил бы, если бы меня не было неделю."),
    ("The lift is a good place to talk.", "Lifts ir laba vieta sarunām.", "Лифт — хорошее место для разговоров."),
    ("I am glad when a parcel is left with me for them.", "Man patīk, ka viņu sūtījumus atstāj pie manis.", "Мне приятно, когда посылку для них оставляют у меня."),
    ("We agree about the bicycles in the hall.", "Par velosipēdiem kāpņu telpā mēs esam vienojušies.", "Насчёт велосипедов в подъезде мы договорились."),
    ("I would move here again.", "Es šeit pārceltos vēlreiz.", "Я бы переехал(а) сюда снова."))
TEXTS = {
    "home": ("How long has this person lived in the house, in years?", "Cik gadu šis cilvēks dzīvo mājā?", "Сколько лет этот человек живёт в доме?"),
    "floor": ("On which floor?", "Kurā stāvā?", "На каком этаже?"), "low": ("Ground floor", "Pirmajā stāvā", "На первом"), "middle": ("In the middle", "Vidū", "Посередине"), "top": ("At the top", "Augšā", "Наверху"),
    "pets": ("Which animals live in the flat?", "Kādi dzīvnieki dzīvo dzīvoklī?", "Какие животные живут в квартире?"), "cat": ("A cat", "Kaķis", "Кошка"), "dog": ("A dog", "Suns", "Собака"), "fish": ("Fish", "Zivis", "Рыбки"), "none": ("None", "Nekādi", "Никаких"),
    "wish": ("What would make the house better?", "Kas padarītu māju labāku?", "Что сделало бы дом лучше?"),
    "start": ("Pages for the trial", "Lapas izmēģinājumam", "Страницы для пробы"),
    "pick": ("Open the page with the letter that you are told.", "Atveriet lapu ar burtu, ko jums nosauks.", "Откройте страницу с буквой, которую вам назовут."),
    "note": ("These are previews: they save nothing and send nothing.", "Tie ir priekšskatījumi: tie neko nesaglabā un nenosūta.", "Это предпросмотр: страницы ничего не сохраняют и не отправляют.")}


def questions(language: str) -> list[dict]:
    at = LANGUAGES.index(language)
    t, heads = (lambda name: TEXTS[name][at]), HEADS[at]
    scale = {str(code): word for code, word in enumerate(SCALE[at], 1)}
    return validate_questions([
        {"key": "years", "kind": "number", "prompt": t("home"), "section": heads[0], "page": 1},
        {"key": "floor", "kind": "single_choice", "prompt": t("floor"), "options": [t("low"), t("middle"), t("top")], "section": heads[0], "page": 1},
        {"key": "pets", "kind": "multiple_choice", "prompt": t("pets"), "options": [t("cat"), t("dog"), t("fish"), t("none")], "none_option": t("none"), "section": heads[0], "page": 1},
        *({"key": f"n{number}", "kind": "rating_scale", "prompt": item[at], "value_labels": scale, "section": heads[1], "page": 2} for number, item in enumerate(ITEMS, 1)),
        {"key": "wish", "kind": "long_text", "prompt": t("wish"), "section": heads[2], "page": 3}])


def page(language: str, letter: str) -> str:
    at, asked = LANGUAGES.index(language), questions(language)
    return survey_form.page(TITLE[at], ABOUT[at], asked, collection=None, language=language, asks_in=language, presentation=qp.checked(WAYS[letter], asked))


def begin() -> str:
    """The first page: three languages, four letters, nothing else."""
    parts = []
    for at, language in enumerate(LANGUAGES):
        links = " ".join(f'<a href="{letter}_{language}.html">{letter}</a>' for letter in WAYS)
        parts.append(f'<section lang="{language}"><h2>{html.escape(TEXTS["start"][at])}</h2><p>{html.escape(TEXTS["pick"][at])}</p><p class="letters">{links}</p><p>{html.escape(TEXTS["note"][at])}</p></section>')
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Pages for the trial</title><style>'
            "body{font:18px/1.5 system-ui,sans-serif;max-width:34rem;margin:1.5rem auto;padding:0 1rem;color:#1d2733}section{border-bottom:1px solid #9aa7b5;padding-bottom:1rem}"
            ".letters a{display:inline-block;min-width:3.5rem;padding:.8rem 0;margin:.2rem;text-align:center;border:2px solid #14375e;border-radius:.5rem;color:#14375e;font-size:1.4rem;text-decoration:none}"
            f"</style></head><body>{''.join(parts)}</body></html>")


# ------------------------------------------------------- the sheet of who watches
SHEET = {
    "title": ("Sheet for the person who watches", "Vērotāja lapa", "Лист наблюдателя"),
    "rule": ("One sheet for each person and each page. No name, no age, no sound, no pictures of people. Do not help before the person asks or has stood still for a minute; then write down what helped.",
             "Viena lapa katram cilvēkam un katrai anketas lapai. Bez vārda, vecuma, skaņas un cilvēku fotogrāfijām. Nepalīdziet, kamēr cilvēks nelūdz vai nav minūti stāvējis uz vietas; tad pierakstiet, kas palīdzēja.",
             "Один лист на каждого человека и каждую страницу. Без имени, возраста, звука и снимков людей. Не помогайте, пока человек не попросит или не простоит минуту на месте; тогда запишите, что помогло."),
    "facts": (("Number of the person", "Phone or computer, and its system", "Browser", "Letter of the page", "First or second page", "Language", "Letters made larger in the device?", "Screen reader?"),
              ("Cilvēka numurs", "Tālrunis vai dators un tā sistēma", "Pārlūks", "Lapas burts", "Pirmā vai otrā lapa", "Valoda", "Vai ierīcē burti palielināti?", "Vai lieto ekrāna lasītāju?"),
              ("Номер человека", "Телефон или компьютер и его система", "Браузер", "Буква страницы", "Первая или вторая страница", "Язык", "Увеличены ли буквы в устройстве?", "Программа чтения с экрана?")),
    "tasks": ("What the person is asked to do", "Kas cilvēkam jādara", "Что человек делает"),
    "steps": (("Open the page and begin", "Answer to the end", "Go back and change one answer in the middle", "Look through all answers and finish"),
              ("Atvērt lapu un sākt", "Atbildēt līdz beigām", "Atgriezties un mainīt vienu atbildi vidū", "Pārskatīt visas atbildes un pabeigt"),
              ("Открыть страницу и начать", "Ответить до конца", "Вернуться и изменить один ответ в середине", "Просмотреть все ответы и закончить")),
    "columns": (("Step", "Done alone / with help / not done", "Minutes and seconds", "What happened"), ("Solis", "Pats / ar palīdzību / nav izdarīts", "Minūtes un sekundes", "Kas notika"),
                ("Шаг", "Сам(а) / с помощью / не сделано", "Минуты и секунды", "Что произошло")),
    "count": (("An answer that the person did not mean (touched by accident)", "A question passed by without wanting to", "Moved sideways or made the page larger", "Asked what a word or a sign means", "Stood still for more than a minute"),
              ("Atbilde, ko cilvēks nav gribējis (netīšs pieskāriens)", "Netīši izlaists jautājums", "Bīdīja lapu uz sāniem vai to palielināja", "Jautāja, ko nozīmē vārds vai zīme", "Vairāk nekā minūti stāvēja uz vietas"),
              ("Ответ, которого человек не хотел (задел случайно)", "Случайно пропущенный вопрос", "Двигал(а) страницу вбок или увеличивал(а)", "Спросил(а), что значит слово или знак", "Больше минуты стоял(а) на месте")),
    "times": ("How often", "Cik reižu", "Сколько раз"),
    "ask": (("What was easy, what was in the way?", "Which of the two pages would you take for a questionnaire with 60 questions? Why?", "Did you know at every moment how much was left?"),
            ("Kas bija viegli, kas traucēja?", "Kuru no abām lapām jūs izvēlētos anketai ar 60 jautājumiem? Kāpēc?", "Vai visu laiku zinājāt, cik vēl palicis?"),
            ("Что было легко, что мешало?", "Какую из двух страниц вы взяли бы для анкеты из 60 вопросов? Почему?", "Знали ли вы всё время, сколько осталось?"))}


def sheet(path: Path, language: str) -> Path:
    from docx import Document

    at, document = LANGUAGES.index(language), Document()
    document.add_heading(SHEET["title"][at], 1)
    document.add_paragraph(SHEET["rule"][at])

    def table(heads, rows):
        made = document.add_table(rows=1 if heads else 0, cols=len(rows[0]))
        made.style = "Table Grid"
        for cell, text in zip(made.rows[0].cells if heads else (), heads or ()):
            cell.text = text
        for row in rows:
            for cell, text in zip(made.add_row().cells, row):
                cell.text = text
        document.add_paragraph()

    table(None, [(name, "") for name in SHEET["facts"][at]])
    document.add_heading(SHEET["tasks"][at], 2)
    table(SHEET["columns"][at], [(step, "", "", "\n\n") for step in SHEET["steps"][at]])
    table(("", SHEET["times"][at]), [(line, "") for line in SHEET["count"][at]])
    for question in SHEET["ask"][at]:
        document.add_paragraph(question).runs[0].bold = True
        document.add_paragraph("\n")
    document.save(path)
    return path


def write(folder: Path) -> list[Path]:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    for name, text in [("index.html", begin()), *((f"{letter}_{language}.html", page(language, letter)) for language in LANGUAGES for letter in WAYS)]:
        (folder / name).write_text(text, encoding="utf-8", newline="\n")
        made.append(folder / name)
    return [*made, *(sheet(folder / f"observer_sheet_{language}.docx", language) for language in LANGUAGES)]


class Handing(SimpleHTTPRequestHandler):
    """Files of one folder, to look at. Nothing can be sent to it, and it
    writes down nobody's address."""

    def list_directory(self, path):
        self.send_error(404)

    def log_message(self, *given):
        pass


def serve(folder: Path, port: int = 8057) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("0.0.0.0", port), partial(Handing, directory=str(folder)))


def _address() -> str:
    """The address of this computer in its own network."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as one:
        try:
            one.connect(("192.0.2.1", 9))           # nothing is sent: it only says which way it would go
            return one.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def main(arguments: list[str]) -> int:
    folders = [one for one in arguments if not one.startswith("--")]
    if len(folders) != 1:
        print(__doc__)
        return 2
    print(f"{len(write(Path(folders[0])))} files in {folders[0]}")
    if "--serve" in arguments:
        server = serve(Path(folders[0]))
        print(f"On a phone in the same network open  http://{_address()}:{server.server_port}/\nPages without answers, for this trial only. End with Ctrl+C.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
