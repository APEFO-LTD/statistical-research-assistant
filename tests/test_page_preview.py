"""The live preview (docs D57, S4): what the window in the browser gets, who
can ask for it, and that it follows a change without losing what was tried."""

from __future__ import annotations

import http.client
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import page_preview  # noqa: E402
import questionnaire_presentation as qp  # noqa: E402
import questionnaire_theme as qt  # noqa: E402
import respondent_cases as cases  # noqa: E402
import survey_form  # noqa: E402
from test_respondent_page import engines, node_path  # noqa: E402
from workspace_text import T  # noqa: E402


def page(way: str = "section", **theme) -> tuple[str, dict]:
    made = qt.checked({**qt.built_in(), **theme})
    return survey_form.page("An invented survey", "", cases.every_kind(), collection=None, theme=made,
                            presentation=qp.checked({"way": way})), page_preview.values(made)


class Served(unittest.TestCase):
    def setUp(self):
        self.preview = page_preview.Preview(lambda key: T[key][0])
        self.preview.show(*page(), "Preview")
        self.address = self.preview.start()
        self.addCleanup(self.preview.stop)
        self.port, self.word = int(self.address.split(":")[2].split("/")[0]), self.address.split("/")[3]

    def ask(self, path: str, method: str = "GET", host: str = "") -> tuple[int, dict, bytes]:
        one = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        self.addCleanup(one.close)
        one.putrequest(method, path, skip_host=True)
        one.putheader("Host", host or f"127.0.0.1:{self.port}")
        one.endheaders()
        answer = one.getresponse()
        return answer.status, dict(answer.getheaders()), answer.read()


class ServerTests(Served):
    def test_it_listens_on_this_computer_only(self):
        self.assertEqual(self.preview._server.server_address[0], "127.0.0.1")
        self.assertRegex(self.address, r"^http://127\.0\.0\.1:\d+/[\w-]{20,}/$")

    def test_the_page_is_the_page(self):
        status, heads, body = self.ask(f"/{self.word}/page")
        self.assertEqual((status, body.decode()), (200, page()[0]))
        self.assertEqual((heads["Cache-Control"], heads["X-Content-Type-Options"], heads["Referrer-Policy"]), ("no-store", "nosniff", "no-referrer"))
        self.assertNotIn("Access-Control-Allow-Origin", heads)

    def test_who_does_not_know_the_word_gets_nothing(self):
        for path in ("/", "/page", "/x/page", f"/{self.word[:-1]}/page", f"/{self.word}", f"/{self.word}/../page", f"/{self.word}/other"):
            self.assertEqual(self.ask(path)[0], 404, path)

    def test_another_name_for_this_computer_gets_nothing(self):
        """A page on the internet can let its own name point to 127.0.0.1. Its
        browser says that name, and gets no answer."""
        for host in ("example.org", f"localhost:{self.port}", f"example.org:{self.port}", "127.0.0.1"):
            self.assertEqual(self.ask(f"/{self.word}/page", host=host)[0], 404, host)

    def test_nothing_can_be_sent_to_it(self):
        for method in ("POST", "PUT", "DELETE", "OPTIONS"):
            self.assertEqual(self.ask(f"/{self.word}/news", method=method)[0], 501, method)

    def test_the_window_runs_nothing_but_its_own_script(self):
        body = self.ask(f"/{self.word}/")[2].decode()
        self.assertIn("default-src 'none'; script-src 'sha256-", body)
        self.assertEqual(body.count("<script"), 2)
        self.preview.show(*page(), "</title><script>alert(1)</script>")
        self.assertEqual(self.ask(f"/{self.word}/")[2].decode().count("<script"), 2)

    def test_only_an_address_of_a_preview_is_opened(self):
        for address in ("file:///etc/passwd", "http://example.org/", "http://127.0.0.1:80/x/../", "calc.exe", "http://127.0.0.1:1/x/ & calc"):
            with self.assertRaises(ValueError, msg=address):
                page_preview.open_address(address)


class NewsTests(Served):
    def news(self, seen: int) -> dict:
        return json.loads(self.ask(f"/{self.word}/news?{seen}")[2])

    def test_a_colour_is_no_new_page(self):
        first = self.news(0)
        theme = qt.built_in()
        self.preview.show(*page(light={**theme["light"], "accent": "#7a1f3d"}, shape={**theme["shape"], "buttons": "outlined", "answers": "framed", "corners": 16}), "Preview")
        now = self.news(first["seen"])
        self.assertEqual(now["page"], first["page"])
        self.assertEqual((now["look"]["values"]["--accent"], now["look"]["values"]["--round"], now["look"]["shape"]), ("#7a1f3d", "16px", {"answers": "framed", "buttons": "outlined"}))

    def test_another_way_of_showing_is_a_new_page(self):
        first = self.news(0)
        self.preview.show(*page("single"), "Preview")
        self.assertEqual(self.news(first["seen"])["page"], first["page"] + 1)
        self.preview.show(*page("single", progress="bar"), "Preview")
        self.assertEqual(self.news(0)["page"], first["page"] + 2, "the bar is drawn by the page")

    def test_a_question_for_news_waits_for_them(self):
        seen, told = self.news(0)["seen"], []
        waiting = threading.Thread(target=lambda: told.append((self.news(seen), time.monotonic())))
        started = time.monotonic()
        waiting.start()
        time.sleep(.4)
        self.preview.show(*page("compact"), "Preview")
        waiting.join(10)
        self.assertEqual(told[0][0]["seen"], seen + 1)
        self.assertGreater(told[0][1] - started, .35)

    def test_a_window_that_goes_away_is_no_fault(self):
        """How a system says that nobody is there any more differs: 10053 on
        Windows, a reset or a broken pipe elsewhere."""
        class Gone:
            def __init__(self, reason):
                self.reason = reason

            def send_response(self, *_):
                raise self.reason

        for reason in (ConnectionAbortedError(10053, "aborted"), ConnectionResetError(104, "reset"), BrokenPipeError(32, "pipe")):
            with self.subTest(reason=type(reason).__name__):
                self.preview._send(Gone(reason), b"", "text/plain")

    def test_a_closed_program_lets_go(self):
        seen = self.news(0)["seen"]
        waiting = threading.Thread(target=lambda: self.news(seen))
        waiting.start()
        time.sleep(.2)
        started = time.monotonic()
        self.preview.stop()
        waiting.join(10)
        self.assertLess(time.monotonic() - started, 5, "nobody waits for news of a program that has ended")
        self.assertEqual(self.preview.address, "")


@unittest.skipUnless("chromium" in engines(), "no browser is here")
class WindowTests(Served):
    """The window in a browser, while the settings change."""

    SCRIPT = """
const { chromium } = require('playwright'), { readFileSync, writeFileSync } = require('fs');
const [, , address, folder] = process.argv, told = {};
const wait = async (name) => { for (let n = 0; n < 200; n++) { try { return readFileSync(`${folder}/${name}`, 'utf8'); } catch { await new Promise((done) => setTimeout(done, 50)); } } throw new Error(`no ${name}`); };
(async () => {
  const browser = await chromium.launch(), page = await (await browser.newContext({ viewport: { width: 1500, height: 900 } })).newPage(), said = [];
  page.on('console', (one) => said.push(one.text())); page.on('pageerror', (one) => said.push(String(one))); page.on('dialog', (one) => { said.push('dialog'); one.dismiss(); });
  await page.goto(address); const phone = () => page.frame({ name: 'phone' });
  await page.waitForFunction(() => document.querySelectorAll('iframe').length === 2);
  told.devices = await page.$$eval('iframe', (all) => all.map((one) => [one.name, one.width, one.height]));
  await phone().waitForSelector('#next'); told.wide = await phone().evaluate(() => innerWidth);
  const places = () => page.$$eval('.screen', (all) => all.map((one) => { const at = one.getBoundingClientRect(); return [Math.round(at.top), Math.round(at.width), Math.round(at.right)]; }));
  told.rows = {}; for (const width of [1500, 1360, 1100, 700]) { await page.setViewportSize({ width, height: 900 }); await page.waitForTimeout(700); told.rows[width] = await places(); }
  await page.setViewportSize({ width: 1500, height: 900 }); await page.waitForTimeout(700); await phone().waitForSelector('#next');
  const settled = () => phone().waitForFunction(() => !document.querySelector('main[data-fresh]'));
  await phone().click('#next'); await settled(); await phone().check('#q-1-field'); await phone().click('#next'); await phone().waitForSelector('#q-2'); await settled();
  await phone().locator('#q-2 input').nth(1).check(); const accent = () => phone().evaluate(() => getComputedStyle(document.querySelector('#next')).backgroundColor);
  told.before = await accent(); writeFileSync(`${folder}/ready_1`, ''); await wait('changed_1');
  await phone().waitForFunction((before) => getComputedStyle(document.querySelector('#next')).backgroundColor !== before, told.before);
  told.after = await accent(); told.stays = await phone().locator('#q-2 input').nth(1).isChecked();
  writeFileSync(`${folder}/ready_2`, ''); await wait('changed_2'); await page.waitForTimeout(900);
  told.way = await phone().evaluate(() => document.querySelector('main').dataset.way); told.back = await phone().evaluate(() => window.sayviqPreview.get().typed);
  await page.click('text=Small phone'); await page.waitForFunction(() => document.querySelectorAll('iframe').length === 3);
  await page.click('text=Turn on its side'); told.turned = await page.$$eval('iframe', (all) => all.map((one) => [one.name, one.width, one.height]));
  await page.waitForTimeout(400); await page.click('text=From the beginning'); await page.waitForTimeout(500); told.restarted = await phone().evaluate(() => window.sayviqPreview.get().at);
  told.said = said; writeFileSync(`${folder}/told.json`, JSON.stringify(told)); await browser.close();
})().catch((error) => { console.error(error); process.exit(1); });
"""

    def test_it_follows_and_loses_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "window.js"
            script.write_text(self.SCRIPT, encoding="utf-8")
            going = subprocess.Popen([shutil.which("node"), str(script), self.address, folder], stderr=subprocess.PIPE, text=True,
                                     env={**os.environ, "NODE_PATH": node_path()})
            self.addCleanup(going.kill)

            def until(name: str) -> None:
                end = time.monotonic() + 40
                while not (Path(folder) / name).exists():
                    self.assertIsNone(going.poll(), going.stderr.read()[-2000:] if going.poll() else name)
                    self.assertLess(time.monotonic(), end, name)
                    time.sleep(.05)

            until("ready_1")
            self.preview.show(*page(light={**qt.built_in()["light"], "accent": "#7a1f3d"}), "Preview")
            (Path(folder) / "changed_1").touch()
            until("ready_2")
            self.preview.show(*page("single", light={**qt.built_in()["light"], "accent": "#7a1f3d"}), "Preview")
            (Path(folder) / "changed_2").touch()
            self.assertEqual(going.wait(60), 0, going.stderr.read()[-2000:])
            told = json.loads((Path(folder) / "told.json").read_text(encoding="utf-8"))
        self.assertEqual(told["devices"], [["phone", "390", "844"], ["computer", "1280", "800"]])
        self.assertEqual(told["wide"], 390, "a page in the window is as wide as the device, however small it is drawn")
        for width in ("1500", "1360", "1100"):
            (top, phone, _), (beside, computer, right) = told["rows"][width]
            self.assertEqual(top, beside, f"{width}: the phone and the computer stand side by side")
            self.assertGreater(phone, 320, "the phone is not made small for the computer")
            self.assertGreater(computer, 510, "and the computer can still be read")
            self.assertLessEqual(right, int(width))
        self.assertLess(told["rows"]["700"][0][0], told["rows"]["700"][1][0], "in a narrow window one stands below the other")
        self.assertEqual((told["before"], told["after"], told["stays"]), ("rgb(22, 58, 95)", "rgb(122, 31, 61)", True))
        self.assertEqual(told["way"], "single")
        self.assertIn(["programme", cases.every_kind()[1]["options"][1]], told["back"], "answers that were tried come back after another way was chosen")
        self.assertEqual(told["turned"], [["phone", "844", "390"], ["small", "568", "320"], ["computer", "1280", "800"]])
        self.assertEqual((told["restarted"], told["said"]), (0, []))


if __name__ == "__main__":
    unittest.main()
