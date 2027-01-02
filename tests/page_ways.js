// Walks through pages for participants in many shapes and tells
// tests/test_page_ways.py what it found. A browser that is told to be a phone
// is no phone, and no person takes part.
//   node tests/page_ways.js <what.json> <told.json>
const { readFileSync, writeFileSync } = require('fs');
const { pathToFileURL } = require('url');
const playwright = require('playwright');

const what = JSON.parse(readFileSync(process.argv[2], 'utf8')), axe = what.axe ? readFileSync(what.axe, 'utf8') : '';
let browser;
// Safari on a Mac stops at fields of text only: Option and Tab reach every
// control there, and so does Tab after a setting of Safari.
const TAB = process.platform === 'darwin' && what.engine === 'webkit' ? 'Alt+Tab' : 'Tab';

async function open(file, width, height, more = {}) {
  const touch = Math.min(width, height) < 700;
  const context = await browser.newContext({ viewport: { width, height }, acceptDownloads: true, hasTouch: touch, ...(touch && what.engine !== 'firefox' ? { isMobile: true } : {}), ...more });
  const page = await context.newPage(), said = [];
  page.on('console', (one) => said.push(one.text())); page.on('pageerror', (one) => said.push(String(one)));
  // When the timer of a new screen was set, and how much later it came.
  await page.addInitScript(() => { const real = window.setTimeout; window.timers = []; window.setTimeout = (does, ms, ...more) => { if (ms !== 300) return real(does, ms, ...more); const set = performance.now(), entry = [Math.round(set), 'waits']; window.timers.push(entry); window.timers.splice(0, window.timers.length - 6);
    return real(() => { entry[1] = Math.round((performance.now() - set) * 10) / 10; does(); entry.push('fresh' in document.querySelector('main').dataset); }, ms); }; });
  await page.goto(pathToFileURL(file).href); await context.setOffline(true);
  await page.waitForSelector('#next');                                     // the page tries its encryption before it shows anything
  return { page, context, said };
}

// Inside the page: answers every question once, scrolls only as far as brings
// it into view, and measures each screen. Presses are those of a person; the
// clicks themselves are made by the program, without waiting.
function walk({ questions, given, comma }) {
  const told = { presses: 0, scrolled: 0, around: 0, screens: 0, wide: 0, small: [], low: [], covered: 0, asked: [], compact: 0, lists: 0, untold: 0, informed: '', doubled: [], alone: 0 };
  const rated = (q) => ['likert5', 'likert7', 'rating_scale'].includes(q.kind), there = (id) => document.getElementById(id);
  const codes = (q) => (q.kind === 'rating_scale' ? Object.keys(q.value_labels).sort((a, b) => a - b) : Array.from({ length: +q.kind.slice(-1) }, (_, i) => String(i + 1)));
  const reach = (one) => {                                  // as much scrolling as is needed, and no more
    const box = one.getBoundingClientRect(), head = one.closest('.compact')?.querySelector('.head.stays')?.offsetHeight ?? 0;
    const by = box.bottom > innerHeight ? box.bottom - innerHeight + 8 : box.top < head ? box.top - head - 8 : 0;
    if (by) { const before = scrollY; scrollBy(0, by); told[there('told') || there('save') ? 'around' : 'scrolled'] += Math.abs(scrollY - before); }
    const now = one.getBoundingClientRect(), at = document.elementFromPoint(now.left + now.width / 2, now.top + now.height / 2);
    if (at && !one.contains(at) && !at.contains(one)) told.covered++;
  };
  const press = (one) => { reach(one); told.presses++; one.click(); };
  const looked = () => {
    if (!told.screens) told.informed = document.body.innerText;           // what is hidden or folded is not in it
    const line = document.querySelector('.ribbon')?.getBoundingClientRect(); if (!line || line.height < 12 || line.width < 100) told.untold++;
    const twice = document.body.innerText.match(/.{0,30}[^.]\.\.(?!\.)/); if (twice) told.doubled.push(twice[0]);      // "2028 г.." where a day ends a sentence
    for (const star of document.querySelectorAll('.star')) if (star.offsetParent !== null) { const at = document.createRange(); at.selectNodeContents(star.parentElement); if (star.getBoundingClientRect().right - at.getBoundingClientRect().left < 16) told.alone++; }
    told.screens++; told.wide = Math.max(told.wide, document.documentElement.scrollWidth - innerWidth);
    for (const one of document.querySelectorAll('main button, main .choice, main input:not([type=radio], [type=checkbox]), main textarea, main summary')) {
      if (one.offsetParent === null) continue;
      const { width, height } = one.getBoundingClientRect();
      if (width < 24 || height < 24) told.small.push(`${one.className || one.tagName} ${Math.round(width)}×${Math.round(height)}`);
      if (one.matches('.scale .choice, .choice, #next, #back') && height < 43.5) told.low.push(`${one.className || one.id} ${Math.round(width)}×${Math.round(height)}`);
    }
    for (const one of document.querySelectorAll('.compact')) if (one.offsetParent !== null) (getComputedStyle(one.querySelector('.head')).display === 'none' ? told.lists++ : told.compact++);
  };
  const enter = (field, value) => { reach(field); told.presses++; field.focus(); field.value = value; field.dispatchEvent(new Event('input', { bubbles: true })); field.dispatchEvent(new Event('change', { bubbles: true })); };
  looked();
  for (let n = 0; !there('save') && n < 900; n++) {
    for (const [id, yes] of Object.entries(window.choicesOf ?? {})) { const one = there(`choice-${id}`); if (one) press(one.querySelectorAll('input')[yes ? 0 : 1].closest('label')); }
    if (document.querySelector('.question[id^="q-"]')) {
      for (let again = true; again;) {
        again = false;
        for (const box of document.querySelectorAll('.question[id^="q-"]')) {
          const place = +box.id.slice(2) - 1, q = questions[place];
          if (box.offsetParent === null || told.asked.includes(q.key)) continue;
          told.asked.push(q.key); again = true;
          if (!Object.hasOwn(given, q.key)) continue;
          const value = given[q.key], fields = [...box.querySelectorAll('input, textarea')];
          if (q.kind === 'consent') press(fields[0].closest('label'));
          else if (q.kind === 'multiple_choice') for (const one of value) press(fields[q.options.indexOf(one)].closest('label'));
          else if (rated(q) || q.kind === 'yes_no' || q.kind === 'single_choice') {
            const all = rated(q) ? [...codes(q), ...Object.keys(q.missing_options ?? {})] : q.kind === 'yes_no' ? ['Yes', 'No'] : q.options;
            press(fields[all.indexOf(String(value))].closest('label'));
          } else enter(fields[0], q.kind === 'number' && comma ? String(value).replace('.', ',') : String(value));
        }
      }
      looked();
    }
    press(there('next'));
    if (document.querySelector('.summary')) throw new Error(`stopped: ${document.querySelector('.summary').textContent}`);
  }
  looked();
  told.scrolled /= innerHeight; told.around /= innerHeight; told.small = [...new Set(told.small)].slice(0, 5); told.low = [...new Set(told.low)].slice(0, 5);
  return told;
}

async function one({ name, file, questions, given, chosen, language, width, height, look, picture }) {
  const { page, context, said } = await open(file, width, height, look ? { bypassCSP: true } : {});
  try {
    await page.evaluate((chosen) => { window.choicesOf = chosen; }, chosen);
    const rules = [];
    if (look && axe) {
      // Three screens: the information, the first with questions, and the look at all answers.
      await page.evaluate(axe);
      const check = async (at) => { const found = await page.evaluate(async () => (await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] })).violations.map((v) => `${v.id}: ${v.nodes[0].target}`)); if (found.length) rules.push(`${at}: ${found}`); };
      await check('information'); await page.evaluate(() => document.getElementById('next').click()); if (Object.keys(chosen).length) { await check('choices'); await page.evaluate(() => document.getElementById('next').click()); }
      await check('questions'); if (picture) await page.screenshot({ path: picture });
      // Back to the information, and not before it is there: the way back that came during the walk took its last screen away.
      await page.evaluate((steps) => history.go(-steps), Object.keys(chosen).length ? 2 : 1);
      await page.waitForFunction(() => history.state?.at === 0 && document.getElementById('next') && !document.querySelector('.question[id^="q-"], [id^="choice-"]'));
    }
    const told = await page.evaluate(walk, { questions, given, comma: language !== 'en' });
    const [saved] = await Promise.all([page.waitForEvent('download', { timeout: 15000 }), page.evaluate(() => document.getElementById('save').click())]);
    told.content = readFileSync(await saved.path(), 'utf8'); told.rules = rules; told.said = said; told.end = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    return told;
  } catch (error) { return { stopped: `${name}: ${String(error.stack ?? error).slice(0, 700)}` }; } finally { await context.close(); }
}

// --------------------------------------------------- with a finger and with keys
const settled = (page) => page.waitForFunction(() => !document.querySelector('main[data-fresh]'), undefined, { timeout: 15000 }).catch(async (error) => {
  const told = await page.evaluate(() => Promise.race([new Promise((done) => requestAnimationFrame(() => done('frames come'))), new Promise((done) => setTimeout(() => done('no frame in two seconds'), 2000))])
    .then((frames) => ({ frames, fresh: 'fresh' in document.querySelector('main').dataset, now: Math.round(performance.now()), seen: document.visibilityState, focus: document.hasFocus(), asked: document.querySelector('.question')?.id, timers: window.timers }))).catch((other) => String(other));
  console.error('DIAGNOSIS ' + JSON.stringify(told)); throw new Error(`DIAGNOSIS ${JSON.stringify(told)} ${error.message}`);
});
const at = (page) => page.evaluate(() => [...document.querySelectorAll('.question[id^="q-"]')].filter((one) => one.offsetParent !== null).map((one) => +one.id.slice(2)));
// An overloaded computer can hold the page for a third of a second between the
// finger down and up. Firefox makes no click of that, the page rightly chooses
// nothing, and a person taps again. So does this, and only where no click came:
// a click that the page does not follow stays a failure.
async function tapped(page, touch) {
  // A click can also come late, when the next touch has begun. The page has gone on then, and there is nothing left to touch.
  await page.evaluate(() => { window.clicks = 0; addEventListener('click', () => { window.clicks += 1; }, { capture: true, once: true }); });
  for (let n = 0; n < 5; n++) {
    const failed = await touch(n ? { timeout: 5000 } : {}).then(() => null, (error) => error);
    if (await page.waitForFunction(() => window.clicks > 0, undefined, { polling: 20, timeout: 4000 }).then(() => true, () => false)) return;
    if (failed) throw failed;
  }
  throw new Error('five taps in a row were no click');
}
const tap = (page, place) => tapped(page, (how) => page.locator(place).tap(how));
// The page has its new size and has drawn itself once with it.
const sized = async (page, width, height) => {
  await page.setViewportSize({ width, height });
  await page.waitForFunction(([width, height]) => innerWidth === width && innerHeight === height, [width, height]);
  await page.evaluate(() => new Promise((done) => requestAnimationFrame(() => setTimeout(done, 50))));
};
// Where something stands. While one question gives way to the next, what was
// found can be gone before it is measured: then the next one is measured.
const placed = async (one) => { for (let n = 0; n < 40; n++) { const box = await one.boundingBox(); if (box) return box; await one.page().waitForTimeout(25); } throw new Error('it stands nowhere for a second'); };

const scenes = {
  // A tap on one answer brings the next question; nothing else does.
  async advance({ file }) {
    const { page, context } = await open(file, 390, 844), out = {};
    out.told = await page.isChecked('#advance'); await tap(page, '#next'); await settled(page);
    // What is there right after the answer is noted in the page: asked from outside, an overloaded computer would tell it when the next question has come.
    await page.evaluate(() => addEventListener('change', () => setTimeout(() => { window.first = [[...document.querySelectorAll('.question[id^="q-"]')].filter((one) => one.offsetParent !== null).map((one) => +one.id.slice(2)), document.querySelectorAll('#q-1 input')[1]?.checked]; }, 0), { once: true }));
    await tap(page, '#q-1 .choice >> nth=1'); await page.waitForFunction(() => document.querySelector('#q-2')); out.seen_first = await page.evaluate(() => window.first); out.after_a_tap = await at(page);
    await settled(page); await tap(page, '#q-2 .choice >> nth=0'); await tap(page, '#q-2 .choice >> nth=2'); await page.waitForTimeout(500); out.several = await at(page);         // several answers: it waits
    await tap(page, '#next'); await settled(page); await page.fill('#q-3-field', '12'); await page.waitForTimeout(450); out.number = await at(page); out.pad = await page.getAttribute('#q-3-field', 'inputmode');
    await tap(page, '#next'); await settled(page); await page.fill('#q-4-field', 'words'); await page.waitForTimeout(450); out.words = await at(page);
    await tap(page, '#next'); await settled(page); await page.locator('#q-5 input').nth(0).focus(); await page.keyboard.press('Space'); for (const key of ['ArrowDown', 'ArrowDown']) await page.keyboard.press(key); await page.waitForTimeout(500);
    out.arrows = [await at(page), await page.isChecked('#q-5 input >> nth=2')]; await tap(page, '#next'); await page.waitForFunction(() => document.querySelector('#q-6'));
    await settled(page); await tap(page, '#back'); await settled(page); await tap(page, '#q-5 .choice >> nth=4'); await page.waitForTimeout(500); out.changed = [await at(page), await page.isChecked('#q-5 input >> nth=4')];
    await tap(page, '#next'); await settled(page); await tap(page, '#q-6 .choice >> nth=0'); await page.waitForTimeout(500); out.last = [await at(page), await page.$$eval('#save', (all) => all.length)];     // never on to the end by itself
    await tap(page, '#next'); await page.waitForSelector('#save'); out.review = await page.locator('dl > div').count();
    await settled(page); await tap(page, 'dl .link >> nth=0'); await settled(page); await tap(page, '#q-1 .choice >> nth=0'); await page.waitForTimeout(500); out.from_review = await at(page);
    await context.close(); return out;
  },
  // A person can switch it off before the first question.
  async off({ file }) {
    const { page, context } = await open(file, 390, 844), out = {};
    await tap(page, '.advance'); out.told = await page.isChecked('#advance'); await tap(page, '#next'); await settled(page); await tap(page, '#q-1 .choice >> nth=1'); await page.waitForTimeout(500); out.stays = await at(page);
    await context.close(); return out;
  },
  // The next question comes under the finger or the mouse that answered the
  // last one. None of its answers may look chosen, or it suggests itself.
  async rests({ file }) {
    const out = {};
    for (const [hand, width, height] of [['finger', 390, 844], ['mouse', 1280, 800]]) {
      const { page, context } = await open(file, width, height), press = (x, y) => (hand === 'mouse' ? page.mouse.click(x, y) : tapped(page, () => page.touchscreen.tap(x, y)));
      await page.evaluate(() => { window.looks = () => [...[...document.querySelectorAll('.question')].find((one) => one.offsetParent !== null).querySelectorAll('.choice')].map((one) => { const drawn = getComputedStyle(one); return `${drawn.backgroundColor} ${drawn.boxShadow}`; });
        addEventListener('change', () => setTimeout(() => { window.answered = window.looks(); }, 80), { once: true }); });           // before the next question comes, however slow the computer
      const looks = () => page.evaluate(() => window.looks());
      const middle = async (place) => { const box = await placed(page.locator(place)); return [box.x + box.width / 2, box.y + box.height / 2]; };
      await press(...await middle('#next')); await settled(page); const [x, y] = await middle('#q-1 .choice >> nth=3');
      await press(x, y); await page.waitForFunction(() => document.querySelector('#q-2')); const chosen = await page.evaluate(() => window.answered[3]); await settled(page); await page.waitForTimeout(250);
      out[hand] = { chosen, comes: await looks() };
      if (hand === 'mouse') { await page.mouse.move(x + 4, y + 2); await page.waitForTimeout(80); out.moved = await looks(); }
      await context.close();
    }
    return out;
  },
  // Two taps for one, a quick rhythm, and nothing lost or skipped.
  async taps({ file }) {
    // Two taps are two for one only when they come within a quarter of a second,
    // and an overloaded computer brings the second later: such a try says
    // nothing about the page, and a new person begins.
    const out = {}; let page, context;
    for (let n = 0; out.next_twice === undefined || out.answer_twice === undefined; n++) {
      if (n === 8) throw new Error('eight times the second tap came too late');
      await context?.close(); ({ page, context } = await open(file, 390, 844)); delete out.next_twice; delete out.answer_twice;
      await page.evaluate(() => { window.touched = []; window.clicked = 0; addEventListener('pointerdown', () => window.touched.push(performance.now()), true); addEventListener('click', ({ target }) => { if (target.tagName !== 'INPUT') window.clicked += 1; }, true); });
      const quick = async (place, pause) => { const box = await placed(page.locator(place)), x = box.x + box.width / 2, y = box.y + box.height / 2; await page.evaluate(() => { window.touched.length = 0; window.clicked = 0; }); await page.touchscreen.tap(x, y); await page.waitForTimeout(pause); await page.touchscreen.tap(x, y); };
      const close = (clicks = 2) => page.evaluate((clicks) => window.touched.length === 2 && window.touched[1] - window.touched[0] < 250 && window.clicked === clicks, clicks);
      // Where the first tap has changed the page, WebKit makes no click of the second.
      await quick('#next', 90); await page.waitForTimeout(350); if (!await close(what.engine === 'webkit' ? 1 : 2)) continue; out.next_twice = await at(page);
      await quick('#q-1 .choice >> nth=3', 120); await page.waitForTimeout(700); if (!await close()) continue; out.answer_twice = await at(page);
    }
    // From here ten taps on the same place, half a second apart. A tap within a
    // tenth of a second after its question came is no answer, by the rule of the
    // page. Only an overloaded computer brings one: it is made again. Any other
    // tap that the page does not follow stops the scene.
    await page.evaluate(() => { new MutationObserver(() => { window.came = performance.now(); }).observe(document.querySelector('main'), { childList: true }); addEventListener('click', () => { window.soon = performance.now() - window.came < 120; }, true); });
    for (let n = 2, late = 0; n < 12; n++) {
      const [before] = await at(page), box = await placed(page.locator('.question:not([hidden]) .choice').nth(3));
      await tapped(page, () => page.touchscreen.tap(box.x + 30, box.y + box.height / 2)); await page.waitForTimeout(450);
      if ((await at(page))[0] !== before) continue;
      if (await page.evaluate(() => window.soon)) { n--; if (++late > 20) throw new Error('twenty taps came too soon'); continue; }
      await page.waitForFunction((before) => !document.querySelector(`#q-${before}`), before, { timeout: 5000 });
    }
    out.rhythm = await at(page); out.typed = await page.evaluate(() => document.querySelectorAll('.where').length);
    await page.evaluate(() => { while (!document.getElementById('save')) { const open = document.querySelector('.question input:checked'); if (!open) document.querySelector('.question input').click(); document.getElementById('next').click(); } });
    out.answers = await page.locator('dl > div dd:first-of-type').allTextContents(); await context.close(); return out;
  },
  // Keys alone, one question at a time: the field is ready, Enter goes on, and arrows never do.
  async keys({ file }) {
    const { page, context } = await open(file, 1280, 800), out = { focus: [] }, active = () => page.evaluate(() => `${document.activeElement.closest('.question')?.id ?? ''} ${document.activeElement.type ?? document.activeElement.tagName}`.trim());
    const press = async (...all) => { for (const key of all) await page.keyboard.press(key); };
    for (let n = 0; n < 30 && !await page.evaluate(() => document.activeElement.id === 'next'); n++) await press(TAB);
    await press('Enter'); out.focus.push(await active()); await press('Space', 'ArrowDown'); await page.waitForTimeout(450); out.stays = await at(page); await press('Enter'); out.focus.push(await active());
    await press('Space', TAB, TAB, 'Space'); await press('Enter'); out.focus.push(await active()); await page.keyboard.type('12'); await press('Enter'); out.focus.push(await active()); await page.keyboard.type('some words'); await press('Enter'); out.focus.push(await active());
    await press('Space', 'Enter'); out.focus.push(await active()); await press('Enter'); out.wrong = [await at(page), await page.evaluate(() => document.activeElement.className), await page.isVisible('#q-6 .error')];
    await page.locator('#q-6 input').nth(1).focus(); await press('Space'); out.mended = await page.isVisible('#q-6 .error'); await press('Enter'); out.end = await page.evaluate(() => document.activeElement.tagName); out.review = await page.locator('dl > div').count(); await context.close(); return out;
  },
  // Safari refuses more than a hundred entries in half a minute: the page goes on without them.
  async refused({ file }) {
    const { page, context, said } = await open(file, 390, 844), out = {};
    await page.evaluate(() => { history.pushState = () => { throw new DOMException('too many', 'SecurityError'); }; });
    await tap(page, '#next'); await settled(page); await tap(page, '#q-1 .choice >> nth=1'); await page.waitForFunction(() => document.querySelector('#q-2')); out.on = await at(page);
    await settled(page); await tap(page, '#back'); await settled(page); out.back = [await at(page), await page.isChecked('#q-1 input >> nth=1')]; out.said = said;
    await context.close(); return out;
  },
  // Turned on its side and made narrow while somebody answers: the same fields, the same answers, the same focus.
  async turned({ file }) {
    const { page, context } = await open(file, 390, 844), out = {}, state = () => page.evaluate(() => ({ row: getComputedStyle(document.querySelector('.head')).display !== 'none', chosen: [...document.querySelectorAll('input:checked')].map((one) => `${one.name} ${one.value}`), focus: `${document.activeElement.name} ${document.activeElement.value}`, wide: document.documentElement.scrollWidth - innerWidth, same: window.mark?.isConnected }));
    await page.evaluate(() => document.getElementById('next').click()); await tap(page, '#q-2 .choice >> nth=3'); await tap(page, '#q-5 .choice >> nth=1'); await page.evaluate(() => { window.mark = document.querySelector('#q-5'); });
    out.upright = await state(); await sized(page, 844, 390); out.side = await state(); await sized(page, 200, 600); out.narrow = await state();
    await sized(page, 390, 844); out.back = await state(); await context.close(); return out;
  },
  // The head of a scale stays in sight and never covers what has the keyboard.
  async head({ file }) {
    const { page, context } = await open(file, 390, 700), out = { hidden: [], places: [] }; await page.evaluate(() => document.getElementById('next').click());
    const look = () => page.evaluate(async () => { await new Promise(requestAnimationFrame); const head = document.querySelector('.head').getBoundingClientRect(), at = document.activeElement, one = (at.closest('label') ?? at).getBoundingClientRect();
      return { on: at.name || at.className, under: one.bottom > head.top ? Math.round(Math.max(0, head.bottom - one.top)) : 0, below: Math.round(Math.max(0, one.bottom - innerHeight)), head: Math.round(head.top) }; });
    const seen = async (when) => { const found = await look(); if (found.under || found.below) out.hidden.push({ when, ...found }); return found; };
    // The page brings an answer into sight in the frame after the key. A slow
    // computer draws it late: without waiting, that came after the next step.
    const move = async (key) => { for (let n = 0; n < 9; n++) { await page.keyboard.press(key); if (await page.evaluate(async () => { await new Promise(requestAnimationFrame); return document.activeElement.type === 'radio'; })) return; } throw new Error(`${key} comes to no answer`); };
    await page.locator('#q-1 input').nth(0).focus();
    for (let n = 0; n < 9; n++) { await page.keyboard.press('Space'); out.places.push((await seen('walk')).head); await move(TAB); }
    out.stays = await page.evaluate(() => document.querySelector('.head').classList.contains('stays'));
    // The next answer stands across the lower edge, the one before across the
    // head: whatever the letters of a system measure, the keyboard brings it out.
    for (const share of [.1, .5, .9]) {
      await page.locator('#q-3 input').nth(0).focus(); await sized(page, 390, 700); await page.evaluate(() => scrollTo(0, 0));
      await sized(page, 390, Math.round(await page.evaluate((share) => { const one = document.querySelector('#q-4 label').getBoundingClientRect(); return one.top + one.height * share; }, share)));
      out.across = [...out.across ?? [], (await page.evaluate(() => Math.round(document.querySelector('#q-4 label').getBoundingClientRect().bottom - innerHeight)))]; await move(TAB); await seen(`forward, ${share} of it in sight`);
      await sized(page, 390, 700); await page.locator('#q-8 input').nth(0).focus();
      await page.evaluate((share) => { const one = document.querySelector('#q-7 label').getBoundingClientRect(), head = document.querySelector('.head').getBoundingClientRect(); scrollBy(0, one.bottom - one.height * share - (head.bottom - head.top)); }, share);
      out.across.push(await page.evaluate(() => Math.round(document.querySelector('.head').getBoundingClientRect().bottom - document.querySelector('#q-7 label').getBoundingClientRect().top))); await move(`Shift+${TAB}`); await seen(`backward, ${share} of it in sight`);
    }
    await context.close(); return out;
  },
  // The same with the arrow keys, from one answer of a question to the next.
  async arrows({ file }) {
    const { page, context } = await open(file, 390, 700), out = { hidden: [], across: [], chosen: [] }; await page.evaluate(() => document.getElementById('next').click());
    const step = async (key, from, share) => { await page.locator('#q-2 input').nth(from).focus(); out.across.push(await page.evaluate(([way, to, share]) => {
      const one = document.querySelectorAll('#q-2 label')[to].getBoundingClientRect(); scrollBy(0, way === 'Down' ? one.top + one.height * share - innerHeight : one.bottom - one.height * share);
      const now = document.querySelectorAll('#q-2 label')[to].getBoundingClientRect(); return Math.round(way === 'Down' ? now.bottom - innerHeight : -now.top); }, [key, key === 'Down' ? from + 1 : from - 1, share]));
      await page.keyboard.press(`Arrow${key}`);
      const found = await page.evaluate(async () => { await new Promise(requestAnimationFrame); const at = document.activeElement, one = at.closest('label').getBoundingClientRect(); return { place: [...document.querySelectorAll('#q-2 input')].findIndex((input) => input === at && at.checked) + 1, above: Math.round(Math.max(0, -one.top)), below: Math.round(Math.max(0, one.bottom - innerHeight)) }; });
      out.chosen.push(`${key} ${found.place}`); if (found.above || found.below) out.hidden.push({ key, share, ...found }); };
    for (const share of [.1, .5, .9]) { await step('Down', 3, share); await step('Up', 3, share); }
    await context.close(); return out;
  },
  // Letters twice as large on a narrow phone.
  async large({ file }) {
    const { page, context } = await open(file, 320, 640), out = {}; const wide = () => page.evaluate(() => { document.documentElement.style.fontSize = '34px'; dispatchEvent(new Event('resize')); return document.documentElement.scrollWidth - innerWidth; });
    out.start = await wide(); await page.evaluate(() => document.getElementById('next').click()); out.questions = await wide(); out.list = await page.evaluate(() => getComputedStyle(document.querySelector('.head')).display); await context.close(); return out;
  },
  // Without the newest part of the style language the scale is a list, and everything works.
  async older({ file }) {
    const { page, context } = await open(file, 390, 844, { bypassCSP: true }), out = {};
    await page.evaluate(() => { for (const sheet of document.styleSheets) for (let n = sheet.cssRules.length - 1; n >= 0; n--) if (sheet.cssRules[n].constructor.name === 'CSSContainerRule') sheet.deleteRule(n); });
    await page.evaluate(() => document.getElementById('next').click()); out.head = await page.evaluate(() => getComputedStyle(document.querySelector('.head')).display); out.text = await page.locator('#q-1 .choice').nth(0).innerText();
    await tap(page, '#q-1 .choice >> nth=2'); out.chosen = await page.isChecked('#q-1 input >> nth=2'); await context.close(); return out;
  },
};

// When the next question does not come, the error tells what the page looked like
// and what it had been given. (On 2026-12-31 it was a tap that Firefox made no
// click of, on an overloaded Windows; see `tapped`.)
const WATCHED = ['pointerdown', 'pointerup', 'pointercancel', 'touchend', 'mousedown', 'mouseup', 'click', 'change'];
async function watch(page) {
  await page.evaluate((kinds) => { window.noticed = []; for (const kind of kinds) addEventListener(kind, (event) => {
    window.noticed.push(`${Math.round(performance.now())} ${kind} ${event.target.id || event.target.className || event.target.tagName}`); window.noticed.splice(0, window.noticed.length - 20); }, true); }, WATCHED);
}
async function stands(page) {
  return JSON.stringify(await page.evaluate(() => ({ now: Math.round(performance.now()), seen: document.visibilityState, asked: [...document.querySelectorAll('.question')].map((one) => one.id),
    chosen: [...document.querySelectorAll('input')].findIndex((one) => one.checked), marks: Object.keys(document.querySelector('main').dataset), noticed: window.noticed })));
}

// How far a way is: taps and scrolling, as docs/measurements/d57 counted them on a drawing.
async function measured({ file, questions, given, language, advance }) {
  const { page, context } = await open(file, 390, 844);
  try {
    if (!advance) { const told = await page.evaluate(walk, { questions, given, comma: language !== 'en' }); return { presses: told.presses, scrolled: told.scrolled + told.around, screens: told.screens }; }
    // Going on by itself: real taps, and a wait for the next question.
    let presses = 1; await watch(page); await tap(page, '#next');
    for (;;) {
      await settled(page); const [place] = await at(page), q = questions[place - 1], codes = Object.keys(q.value_labels ?? {});
      await tap(page, `#q-${place} .choice >> nth=${codes.indexOf(String(given[q.key]))}`); presses++;
      if (place === questions.length) break;
      await page.waitForFunction((place) => document.querySelector(`#q-${place}`), place + 1, { polling: 50 })
        .catch(async (error) => { throw new Error(`after question ${place}: ${await stands(page)} ${error.message}`); });
    }
    await tap(page, '#next'); presses++; await page.waitForSelector('#save');
    return { presses, scrolled: 0, screens: questions.length + 2 };
  } catch (error) { return { stopped: String(error.stack ?? error).slice(0, 2600) }; } finally { await context.close(); }
}

// Firefox takes pages that it believes to stand behind others for less
// important, and on a busy Windows such a page or the answer about it was kept
// waiting for up to fifty seconds (2027-01-02: 19 of 58 runs, with this 2 of
// 56). Mozilla switches it off for its own automated runs, "to not cause
// stalled processes in background tabs when the overall CPU load on the machine
// is high". The page of a person who answers stands in front.
const SETTINGS = { firefox: { firefoxUserPrefs: { 'dom.ipc.processPriorityManager.enabled': false, 'threads.lower_mainthread_priority_in_background.enabled': false } } };
(async () => {
  browser = await playwright[what.engine].launch({ ...SETTINGS[what.engine], ...(what.executable ? { executablePath: what.executable } : {}) });
  const told = { walks: [], scenes: {}, measured: {}, version: browser.version() };
  const waiting = [...Object.entries(what.measured).map(([name, data]) => async () => { told.measured[name] = await measured(data); }),
    ...what.walks.map((data, n) => async () => { told.walks[n] = await one(data); }),
    ...Object.entries(what.scenes).map(([name, data]) => async () => { told.scenes[name] = await scenes[name](data).catch((error) => ({ stopped: String(error.stack ?? error).slice(0, 900) })); })];
  await Promise.all(Array.from({ length: what.together }, async () => { while (waiting.length) await waiting.shift()(); }));
  await browser.close(); writeFileSync(process.argv[3], JSON.stringify(told)); process.exit(0);
})().catch((error) => { console.error(String(error.stack ?? error).slice(0, 2500)); process.exit(1); });
