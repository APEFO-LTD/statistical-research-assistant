"""The live preview of the page for participants (docs D57, S4): a window in the
browser of this computer that shows the real page beside the settings, as a
phone, a tablet and a computer, and follows every change.

**It is the page itself**, made by ``survey_form.made`` and drawn by
``respondent/``, not an imitation: what is seen here is what participants see.
A preview has no key and makes no file, so nothing that is tried in it can get
among the answers.

The program listens for the browser on 127.0.0.1 only, on a port that the
system chooses, for as long as the program runs. Whoever asks has to know a
random word of the address and has to ask for this address: a page from the
internet that is open in the same browser can do neither. Nothing is sent
anywhere, and nothing is stored.

When only the look changed, the window sets the new values in the page that is
there: what was answered stays, and so does the place. When the questions or
the way of showing changed, the page is loaded again and gets both back.
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import os
import re
import secrets
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WAITS = 20                               # seconds that a question for news waits for some
# (name, width, height in CSS pixels, usually shown)
DEVICES = (("phone", 390, 844, True), ("small", 320, 568, False), ("tablet", 768, 1024, False), ("computer", 1280, 800, True))

_STYLE = """
:root { color-scheme: light dark; --page: #eef1f5; --ink: #18212c; --muted: #536071; --bar: #ffffff; --line: #c9d1dc; --accent: #163a5f; --on: #ffffff; }
@media (prefers-color-scheme: dark) { :root { --page: #0f141a; --ink: #eef2f7; --muted: #a5b0bf; --bar: #18202a; --line: #33404f; --accent: #9cc2ee; --on: #0d1a29; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--ink); font: 15px/1.5 "Segoe UI", system-ui, sans-serif; }
header { position: sticky; top: 0; z-index: 1; display: flex; flex-wrap: wrap; gap: 8px 14px; align-items: center; padding: 10px 18px; background: var(--bar); border-bottom: 1px solid var(--line); }
h1 { flex: 1 1 220px; margin: 0; font-size: 16px; }
button { min-height: 36px; padding: 4px 14px; border: 1px solid var(--line); border-radius: 6px; background: transparent; color: inherit; font: inherit; cursor: pointer; }
button[aria-pressed=true] { background: var(--accent); border-color: var(--accent); color: var(--on); }
button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
#said { flex: 1 1 100%; margin: 0; color: var(--muted); font-size: 13px; }
main { display: flex; flex-wrap: wrap; gap: 26px; justify-content: center; align-items: flex-start; padding: 22px; }
figure { margin: 0; }
figcaption { margin-bottom: 6px; color: var(--muted); font-size: 13px; }
.screen { overflow: hidden; border: 1px solid var(--line); border-radius: 14px; background: #fff; }
iframe { display: block; border: 0; transform-origin: 0 0; background: #fff; }
"""

_SCRIPT = """
const told = JSON.parse(document.getElementById("told").textContent), main = document.querySelector("main");
const shown = new Set(told.devices.filter((one) => one[3]).map((one) => one[0])), turned = new Set();
let page = 0, look = null, seen = 0;
const make = (tag, properties = {}, ...children) => { const one = Object.assign(document.createElement(tag), properties); one.append(...children); return one; };
const frames = () => [...document.querySelectorAll("iframe")];
const state = (frame) => { try { return frame.contentWindow.sayviqPreview?.get(); } catch { return null; } };
function dress(frame) {
  const root = frame.contentDocument?.documentElement;
  if (!look || !root) return;
  const dark = look.device && matchMedia("(prefers-color-scheme: dark)").matches;
  for (const [name, value] of Object.entries({ ...look.values, ...(dark ? look.dark : {}) })) root.style.setProperty(name, value);
  root.style.colorScheme = dark || look.values["--dark"] ? "only dark" : "only light";
  for (const [name, value] of Object.entries(look.shape)) root.dataset[name] = value;
}
function load(frame, kept) {
  frame.onload = () => { dress(frame); if (kept && !kept.finished) try { frame.contentWindow.sayviqPreview?.set(kept); } catch { /* it starts again */ } };
  frame.src = `page?${page}`;
}
// Side by side where it can be: the wide screens share what the phones leave,
// and stand below them only when they would get too small to be read.
function sizes(screens) {
  const room = innerWidth - 60, most = screens.map(([width, height]) => Math.min(1, room / width, Math.max(420, innerHeight - 170) / height));
  const wide = screens.map(([width]) => width > 900), taken = screens.reduce((sum, [width], n) => sum + 28 + (wide[n] ? 0 : width * most[n]), 0);
  const share = (room - taken) / screens.reduce((sum, [width], n) => sum + (wide[n] ? width : 0), 0);
  return most.map((one, n) => (wide[n] && share >= .4 ? Math.min(one, share) : one));
}
function draw() {
  const kept = new Map(frames().map((frame) => [frame.name, state(frame)]));
  const there = told.devices.filter(([name]) => shown.has(name)).map(([name, w, h]) => [name, ...(turned.has(name) ? [h, w] : [w, h])]), scales = sizes(there.map(([, ...size]) => size));
  main.replaceChildren(...there.map(([name, width, height], n) => {
    const scale = scales[n];
    const frame = make("iframe", { name, width, height, title: told.names[name] });
    frame.style.transform = `scale(${scale})`;
    const box = make("div", { className: "screen" }, frame);
    box.style.width = `${width * scale + 2}px`; box.style.height = `${height * scale + 2}px`;
    load(frame, kept.get(name) ?? null);
    return make("figure", {}, make("figcaption", { textContent: `${told.names[name]} · ${width} × ${height}` }), box);
  }));
}
const bar = document.getElementById("bar");
for (const [name] of told.devices) {
  const one = make("button", { type: "button", textContent: told.names[name], onclick: () => { if (shown.has(name)) shown.delete(name); else shown.add(name); one.setAttribute("aria-pressed", shown.has(name)); draw(); } });
  one.setAttribute("aria-pressed", shown.has(name)); bar.append(one);
}
const turn = make("button", { type: "button", textContent: told.turn, onclick: () => { for (const name of ["phone", "small", "tablet"]) { if (turned.has(name)) turned.delete(name); else turned.add(name); } turn.setAttribute("aria-pressed", turned.size > 0); draw(); } });
turn.setAttribute("aria-pressed", "false");
bar.append(turn, make("button", { type: "button", textContent: told.restart, onclick: () => { for (const frame of frames()) load(frame, null); } }));
let wide = innerWidth;
addEventListener("resize", () => { if (Math.abs(innerWidth - wide) > 40) { wide = innerWidth; draw(); } });
const said = document.getElementById("said");
async function follow() {
  for (;;) {
    try {
      const news = await (await fetch(`news?${seen}`, { cache: "no-store" })).json();
      said.textContent = told.imitates;
      if (news.seen !== seen) {
        seen = news.seen; look = news.look; document.querySelector("h1").textContent = news.title;
        if (news.page !== page) { const first = page === 0; page = news.page; if (first) draw(); else for (const frame of frames()) load(frame, state(frame)); }
        else frames().forEach(dress);
      }
    } catch { said.textContent = told.waits; await new Promise((done) => setTimeout(done, 1500)); }
  }
}
follow();
"""


def _hash(text: str) -> str:
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii") + "'"


def values(theme: dict) -> dict:
    """The look as the window sets it in a page that is there."""
    import questionnaire_theme as qt

    def scheme(name: str) -> dict[str, str]:
        return {f"--{key}": value for key, value in {**theme[name], "told": qt.told(theme[name]), "star": qt.star(theme[name])}.items()}

    first = qt.schemes_of(theme)[0]
    own = dict(part.split(":", 1) for part in qt.css({**theme, "background": None}).split("{", 1)[1].split("}", 1)[0].split(";") if part.startswith("--"))
    return {"values": {**{name: value for name, value in own.items()}, **scheme(first), **({"--dark": "1"} if first == "dark" else {})},
            "dark": scheme("dark"), "device": theme["scheme"] == "device",
            "shape": {"answers": theme["shape"]["answers"], "buttons": theme["shape"]["buttons"]}}


class Preview:
    """What the window shows now. One for a running program."""

    def __init__(self, words):
        self.words = words                       # name → text, in the language of the interface
        self.word = secrets.token_urlsafe(18)
        self._news = threading.Condition()
        self._page, self._look, self._title, self._seen, self._number = b"", {}, "", 0, 0
        self._content = ""
        self._server: ThreadingHTTPServer | None = None

    # -------------------------------------------------------------- what it shows
    def show(self, page: str, look: dict, title: str) -> None:
        """``page``: the preview as ``survey_form`` makes it; ``look``: its
        :func:`values`."""
        # The same page in another look is no other page: its style stands
        # between two marks, and its policy names the style.
        begin, end = page.index("<style>"), page.index("</style>")
        policy = page.index('content="', page.index("Content-Security-Policy"))
        content = page[:policy] + page[page.index('"', policy + 9):begin] + page[end:]
        picture = "background-image" in page[begin:end]
        content = f"{content}{hashlib.sha256(page[begin:end].encode()).hexdigest() if picture else ''}{look['device']}"
        for name in ("answers", "buttons"):
            content = content.replace(f'data-{name}="{look["shape"][name]}"', "", 1)
        content = re.sub(r'"form":"[0-9a-f]{64}",', "", content, count=1)      # it names the look too
        with self._news:
            if content != self._content:
                self._content, self._number = content, self._number + 1
            self._page, self._look, self._title, self._seen = page.encode("utf-8"), look, title, self._seen + 1
            self._news.notify_all()

    # --------------------------------------------------------------- the server
    @property
    def address(self) -> str:
        return f"http://127.0.0.1:{self._server.server_port}/{self.word}/" if self._server else ""

    def start(self) -> str:
        """The address of the window; the server is started when it is asked for."""
        if self._server is None:
            preview = self

            class Answers(BaseHTTPRequestHandler):
                def do_GET(self):  # noqa: N802 - the name of the library
                    preview._answer(self)

                def log_message(self, *_):       # nothing is written down
                    pass

            self._server = ThreadingHTTPServer(("127.0.0.1", 0), Answers)
            self._server.daemon_threads = True
            threading.Thread(target=self._server.serve_forever, daemon=True, name="preview").start()
        return self.address

    def stop(self) -> None:
        server, self._server = self._server, None
        if server is not None:
            with self._news:
                self._news.notify_all()
            server.shutdown()
            server.server_close()

    def _answer(self, ask) -> None:
        path, _, more = ask.path.partition("?")
        if ask.headers.get("Host") != f"127.0.0.1:{self._server.server_port if self._server else 0}" or \
                not secrets.compare_digest(path.split("/")[1] if path.count("/") > 1 else "", self.word):
            ask.send_error(404)
            return
        name = path.split("/", 2)[2]
        if name == "":
            self._send(ask, self.window().encode("utf-8"), "text/html; charset=utf-8")
        elif name == "page":
            self._send(ask, self._page, "text/html; charset=utf-8")
        elif name == "news":
            seen = int(more) if more.isdigit() and len(more) < 12 else 0
            with self._news:
                self._news.wait_for(lambda: self._seen != seen or self._server is None, timeout=WAITS)
                said = {"seen": self._seen, "page": self._number, "look": self._look, "title": self._title}
            self._send(ask, json.dumps(said).encode("utf-8"), "application/json")
        else:
            ask.send_error(404)

    def _send(self, ask, content: bytes, kind: str) -> None:
        try:
            ask.send_response(200)
            for name, value in (("Content-Type", kind), ("Content-Length", str(len(content))), ("Cache-Control", "no-store"),
                                ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"), ("X-Frame-Options", "SAMEORIGIN")):
                ask.send_header(name, value)
            ask.end_headers()
            ask.wfile.write(content)
        except (BrokenPipeError, ConnectionResetError):
            pass                                 # the window was closed

    def window(self) -> str:
        """The page around the previews."""
        words = {name: self.words(f"qlook.window.{name}") for name in ("turn", "restart", "waits", "imitates")}
        told = json.dumps({"devices": DEVICES, "names": {name: self.words(f"qlook.window.{name}") for name, *_ in DEVICES}, **words},
                          ensure_ascii=False).replace("<", "\\u003c")
        policy = (f"default-src 'none'; script-src {_hash(_SCRIPT)}; style-src {_hash(_STYLE)}; frame-src 'self'; connect-src 'self'; "
                  "base-uri 'none'; form-action 'none'")
        title = html.escape(self._title)
        return (f'<!doctype html>\n<html><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{policy}">'
                f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{_STYLE}</style></head>'
                f'<body><header><h1>{title}</h1><div id="bar"></div><p id="said" role="status">{html.escape(words["imitates"])}</p></header><main></main>'
                f'<script type="application/json" id="told">{told}</script><script>{_SCRIPT}</script></body></html>')


def open_address(address: str) -> None:
    """Open the window in the browser that the system uses."""
    if not re.fullmatch(r"http://127\.0\.0\.1:\d+/[\w-]+/", address):
        raise ValueError("not an address of a preview")
    if os.name == "nt":
        os.startfile(address)  # noqa: S606 - an address of this program on this computer
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", address])


__all__ = ["DEVICES", "Preview", "open_address", "values"]
