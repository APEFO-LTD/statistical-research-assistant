// walk.js <folder of pages> <file for the numbers>: an invented person goes
// through every page of the folder that has a questionnaire in its name, at the
// widths that are asked for. It counts presses and the way that has to be
// scrolled, and keeps the answers, so that the ways to show a questionnaire can
// be compared. A simulation in one browser engine: no phone and no person.
const { chromium } = require("playwright");
const { readdirSync, writeFileSync } = require("node:fs");
const [, , folder, target, only = ""] = process.argv;
const SIZES = { 320: 568, 375: 667, 390: 700, 430: 760, 768: 1024, 1024: 700, 1920: 950 };
const wanted = (name, width) => width === 390 || /^likert60/.test(name);

(async () => {
  const browser = await chromium.launch(), found = [];
  const jobs = readdirSync(folder).filter((name) => /^(short|branching|likert60|scales120|about_you|languages|long_words)-/.test(name) && name.includes(only))
    .flatMap((name) => Object.entries(SIZES).filter(([width]) => wanted(name, +width)).map(([width, height]) => ({ name, width: +width, height })));
  await Promise.all([0, 1, 2].map(async () => {
    for (let job = jobs.shift(); job; job = jobs.shift()) found.push(await walk(browser, job));
  }));
  await browser.close();
  writeFileSync(target, JSON.stringify(found.sort((a, b) => a.name.localeCompare(b.name) || a.width - b.width), null, 1));
  console.log(found.length, "walks");
})().catch((error) => { console.error(String(error).slice(0, 900)); process.exit(1); });

async function walk(browser, { name, width, height }) {
  const touch = width < 1000, today = name.includes("-today");
  const context = await browser.newContext({ viewport: { width, height }, hasTouch: touch, isMobile: touch });
  const page = await context.newPage();
  await page.goto(`file://${folder}/${name}`);
  const press = async (place) => { taps += 1; await (touch ? place.tap() : place.click()); };
  let taps = 0, scrolled = 0, tall = 0, least = Infinity, wide = 0, screens = 0;
  if (today) await page.locator("#next").click();               // past the information, which the drawings do not have
  for (let guard = 0; guard < 400; guard++) {
    const seen = await page.evaluate(() => {
      const shown = (one) => one.offsetParent !== null;
      const size = [...document.querySelectorAll("label.pick, label.choice, .steps button")].filter(shown).map((one) => { const box = one.getBoundingClientRect(); return Math.min(box.width, box.height); });
      return { asks: [...document.querySelectorAll(".question")].filter(shown).map((one) => one.id), tall: document.documentElement.scrollHeight,
        least: Math.min(...size), wide: document.documentElement.scrollWidth - innerWidth, end: !document.querySelector(".question"), save: Boolean(document.querySelector("#save")) };
    });
    if (seen.end) break;
    screens += 1; tall += seen.tall; least = Math.min(least, seen.least); wide = Math.max(wide, seen.wide);
    const screen = seen.asks[0], done = new Set();
    let moved = false;
    for (;;) {
      const next = await page.evaluate((done) => [...document.querySelectorAll(".question")].find((one) => one.offsetParent !== null && !done.includes(one.id))?.id, [...done]);
      if (!next) break;
      done.add(next);
      const box = page.locator(`[id="${next}"]`);
      scrolled += await box.evaluate((one) => {                    // as little as shows the whole question, or its start if it is taller
        const { top, bottom } = one.getBoundingClientRect(), before = scrollY, head = document.querySelector(".legend")?.getBoundingClientRect().height ?? 0;
        if (bottom > innerHeight) scrollBy(0, Math.min(bottom - innerHeight, top - head)); else if (top < 0) scrollBy(0, top);
        return Math.abs(scrollY - before);
      });
      const picks = box.locator("label.pick, label.choice"), count = await picks.count();
      if (count) {
        // The answer follows from the words of the question, so that it is the same on every page.
        const key = [...(await box.locator("legend").textContent()).slice(0, 60).replace(/ \*.*/, "")].reduce((sum, one) => (sum * 31 + one.charCodeAt(0)) % 9973, 7);
        await press(picks.nth(key % count));
        await page.waitForTimeout(name.includes("-focus") ? 300 : 0);
        if (name.includes("-focus")) { moved = await page.evaluate((id) => document.querySelector(".question")?.id !== id, next); if (moved) break; }
      } else {
        const text = box.locator("input, textarea"), kind = await text.getAttribute("inputmode"), type = await text.getAttribute("type");
        taps += 1; await text.fill(type === "date" ? "2026-09-01" : kind === "decimal" ? "23" : "An invented answer");
      }
    }
    if (moved) continue;
    const forward = page.locator("#next");
    scrolled += await forward.evaluate((one) => { const { bottom } = one.getBoundingClientRect(), before = scrollY; if (bottom > innerHeight) scrollBy(0, bottom - innerHeight); return scrollY - before; });
    await press(forward);
    if (today && await page.locator("#save").count()) break;
  }
  const answers = today ? null : await page.evaluate(() => { const all = concept.given(); return Object.fromEntries(concept.seen().map((key) => [key, all[key] ?? null])); });
  await context.close();
  return { name: name.replace(".html", ""), width, height, screens, taps, scrolled: Math.round(scrolled), tall, least: Math.round(least * 10) / 10, wide, answers };
}
