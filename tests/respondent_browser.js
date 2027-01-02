// Answers the page for participants in a browser, as a person would, and tells
// tests/test_respondent_page.py what happened.
//   node tests/respondent_browser.js <what.json> <told.json>
// Needs Playwright. Opens files of this computer only, with the network off.
const { readFileSync, writeFileSync } = require('fs');
const { pathToFileURL } = require('url');
const http = require('http');
const playwright = require('playwright');

const what = JSON.parse(readFileSync(process.argv[2], 'utf8'));
// Safari on a Mac stops at fields of text only: Option and Tab reach every
// control there, and so does Tab after a setting of Safari.
const TAB = process.platform === 'darwin' && what.engine === 'webkit' ? 'Alt+Tab' : 'Tab';
const axe = what.axe ? readFileSync(what.axe, 'utf8') : '';
const VIEWS = { small: [320, 568], phone: [390, 844], desktop: [1280, 800] };
const told = {};
let browser;

async function open(file, { view = 'desktop', language, ...more } = {}) {
  const [width, height] = VIEWS[view], touch = view !== 'desktop';
  const context = await browser.newContext({ viewport: { width, height }, acceptDownloads: true, hasTouch: touch,
    ...(touch && what.engine !== 'firefox' ? { isMobile: true } : {}), ...more });
  const page = await context.newPage(), seen = { requests: [], messages: [], dialogs: [] };
  page.on('request', (one) => seen.requests.push(one.url()));
  page.on('console', (one) => seen.messages.push(`${one.type()}: ${one.text()}`));
  page.on('pageerror', (one) => seen.messages.push(`error: ${one}`));
  page.on('dialog', (one) => { seen.dialogs.push(one.type()); one.dismiss().catch(() => {}); });
  await page.goto(pathToFileURL(file).href);
  await context.setOffline(true);
  return { page, context, seen };
}

// After a press that brings a new screen the page takes no other for 0.3 seconds
// (the second press of two): a person is not that fast, this program is.
const settled = (page) => page.waitForFunction(() => !document.querySelector('main[data-fresh]'));
const press_ = async (page, at) => { await page.click(at); await settled(page); };
const box = (questions, key) => `#q-${questions.findIndex((one) => one.key === key) + 1}`;
const rating = (question) => ['likert5', 'likert7', 'rating_scale'].includes(question.kind);
const codes = (question) => question.kind === 'rating_scale'
  ? Object.keys(question.value_labels).sort((a, b) => a - b) : Array.from({ length: +question.kind.slice(-1) }, (_, i) => String(i + 1));

async function answer(page, questions, key, value, comma) {
  const question = questions.find((one) => one.key === key), at = box(questions, key);
  if (question.kind === 'consent') return page.check(`${at}-field`);
  if (question.kind === 'multiple_choice') {
    for (const one of value) await page.locator(`${at} input`).nth(question.options.indexOf(one)).check();
    return undefined;
  }
  const all = rating(question) ? [...codes(question), ...Object.keys(question.missing_options ?? {})]
    : question.kind === 'yes_no' ? ['Yes', 'No'] : question.options;
  if (all?.length) return page.locator(`${at} input`).nth(all.indexOf(String(value))).check();
  const text = question.kind === 'number' && comma ? String(value).replace('.', ',') : String(value);
  return page.fill(`${at}-field`, text);
}

const shown = (page) => page.evaluate(() => [...document.querySelectorAll('.question')].filter((one) => one.offsetParent !== null).map((one) => +one.id.slice(2) - 1));

async function look(page) {
  const wide = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  if (!axe) return { wide, axe: null };
  const found = await page.evaluate(async (source) => {
    if (!window.axe) (0, eval)(source);                 // the page itself may not run it
    const { violations } = await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] });
    return violations.map((one) => `${one.id}: ${one.nodes[0].target} (${one.nodes.length})`);
  }, axe);
  return { wide, axe: found };
}

async function kept(page) {
  return page.evaluate(async () => ({ local: localStorage.length, session: sessionStorage.length, cookie: document.cookie,
    databases: indexedDB.databases ? (await indexedDB.databases()).length : 0, state: JSON.stringify(history.state), address: location.hash + location.search }))
    .catch((error) => ({ refused: String(error).slice(0, 120) }));
}

// One person, from the first screen to the saved file.
async function person({ file, questions, given, language, view, looked, chosen = {} }) {
  const { page, context, seen } = await open(file, { view, ...(looked && axe ? { bypassCSP: true } : {}) }), asked = [], looks = [], remembered = [];
  const look_ = async () => {
    remembered.push(...await page.$$eval('input, textarea, select', (all) => all.filter((one) => !one.readOnly && one.getAttribute('autocomplete') !== 'off').map((one) => one.id || one.name)));
    if (looked) looks.push(await look(page));
  };
  await page.waitForSelector('#next'); await look_(); await press_(page, '#next');
  for (const [id, yes] of Object.entries(chosen)) await page.locator(`#choice-${id} input`).nth(yes ? 0 : 1).check();
  if (Object.keys(chosen).length) { await look_(); await press_(page, '#next'); }
  while (!await page.$('#save')) {
    for (let again = true; again;) {                      // an answer can bring up another question
      again = false;
      for (const at of await shown(page)) {
        const { key } = questions[at];
        if (asked.includes(key)) continue;
        asked.push(key); again = true;
        if (Object.hasOwn(given, key)) await answer(page, questions, key, given[key], language !== 'en');
      }
    }
    await look_(); await press_(page, '#next');
    if (await page.$('.summary')) throw new Error(`stopped: ${await page.textContent('.summary')}`);
  }
  await look_();
  const review = await page.locator('dl > div').evaluateAll((all) => all.map((one) => [one.querySelector('dt').textContent, one.querySelector('dd').innerText]));
  const [saved] = await Promise.all([page.waitForEvent('download'), page.click('#save')]);
  const content = readFileSync(await saved.path(), 'utf8'); await look_();
  const text = await page.inputValue('#as-text', { timeout: 2000 }).catch(() => '');
  await settled(page); const [kept_] = await Promise.all([page.waitForEvent('download'), page.click('#receipt')]);
  const receipt = { name: kept_.suggestedFilename(), text: readFileSync(await kept_.path(), 'utf8'), lines: await page.evaluate(() => document.getElementById('number').getClientRects().length) };
  const out = { content, text, receipt, name: saved.suggestedFilename(), code: await page.textContent('#number'), asked, review, looks, remembered, kept: await kept(page), ...seen };
  await context.close();
  return out;
}

const scenes = {
  // Everything that can be missing or not clear, and what is said.
  async mistakes({ file, questions }) {
    const { page, context, seen } = await open(file), out = {}, at = (key) => box(questions, key);
    const error = async (key) => (await page.isVisible(`${at(key)} .error`)) ? page.textContent(`${at(key)} .error`) : '';
    await press_(page, '#next'); await press_(page, '#next');
    out.consent = await error('consent'); out.focus = await page.evaluate(() => document.activeElement.className);
    out.described = await page.getAttribute(`${at('consent')}-field`, 'aria-describedby') === `${at('consent').slice(1)}-error`;
    await page.click('.summary button'); out.linked = await page.evaluate(() => document.activeElement.id);
    await page.check(`${at('consent')}-field`); out.taken_back = [await error('consent'), await page.$$eval('.summary', (all) => all.length)];
    await press_(page, '#next'); await press_(page, '#next');
    out.required = [await error('programme'), await error('works'), await page.$$eval('.summary li', (all) => all.length)];
    await answer(page, questions, 'programme', 'Business'); out.one_left = [await error('programme'), await error('works') !== '', await page.$$eval('.summary li', (all) => all.length)];
    await answer(page, questions, 'works', 'Yes'); out.numbers = {};
    for (const text of ['many', '1,000', '25 h', '2000000000000', '-4', '12 500', '38']) {
      await page.fill(`${at('hours')}-field`, text); await press_(page, '#next');
      out.numbers[text] = await error('hours') || 'taken';
      if (await page.isVisible('#back') && !await page.$(at('hours'))) await press_(page, '#back');
    }
    await page.fill(`${at('tired')}-field`, 'x'.repeat(2001)); out.count = await page.textContent(`${at('tired')} .count`); await press_(page, '#next');
    out.long = await error('tired'); out.whole = (await page.inputValue(`${at('tired')}-field`)).length;
    await page.fill(`${at('tired')}-field`, ''); await press_(page, '#next');
    out.next_page = await page.isVisible(at('sources')); out.messages = seen.messages; await context.close(); return out;
  },
  // A question that is not asked has no answer in the file, and its text is there again when it is asked.
  async hidden({ file, questions }) {
    const { page, context } = await open(file), out = {}, at = (key) => box(questions, key), set = (key, value) => answer(page, questions, key, value);
    await press_(page, '#next'); await set('consent', true); await press_(page, '#next');
    await set('programme', 'Something else'); await set('other', 'Kept text'); await set('programme', 'Business');
    out.gone = !await page.isVisible(at('other')); await set('programme', 'Something else'); out.back = await page.inputValue(`${at('other')}-field`);
    await set('programme', 'Business'); await set('works', 'Yes'); await set('hours', 30); await set('tired', 'Never sent'); await set('works', 'No');
    out.cascade = [await page.isVisible(at('hours')), await page.isVisible(at('tired'))];
    await press_(page, '#next'); await set('sources', ['University library', 'Open-access journals']); await page.locator(`${at('sources')} input`).nth(3).check();
    out.none = await page.$$eval(`${at('sources')} input`, (all) => all.map((one) => one.checked));
    for (const key of ['calm_1', 'calm_2', 'calm_3']) await set(key, 3); await press_(page, '#next'); await set('mood', 2); out.clear = await page.isVisible(`${at('mood')} .clear`);
    await page.click(`${at('mood')} .clear`); out.cleared = await page.$$eval(`${at('mood')} input`, (all) => all.filter((one) => one.checked).length); await set('sure', 7); await press_(page, '#next');
    // From the look at all: another answer, which asks something new that has to be answered.
    out.listed = await page.$$eval('dt', (all) => all.map((one) => one.textContent)); await page.locator('dl .link').nth(1).click(); await settled(page);
    out.on_question = await page.evaluate(() => document.activeElement.closest('.question').id); out.label = await page.textContent('#next');
    await set('programme', 'Something else'); await page.fill(`${at('other')}-field`, ''); await press_(page, '#next'); out.asked_again = await page.isVisible(`${at('other')} .error`);
    await set('other', 'Data science'); await press_(page, '#next'); const [saved] = await Promise.all([page.waitForEvent('download'), page.click('#save')]);
    out.content = readFileSync(await saved.path(), 'utf8'); await context.close(); return out;
  },
  // The buttons of the browser itself.
  async history({ file, questions }) {
    const { page, context } = await open(file), out = {}, at = (key) => box(questions, key), set = (key, value) => answer(page, questions, key, value);
    await press_(page, '#next'); await set('consent', true); await press_(page, '#next'); await set('programme', 'Business'); await set('works', 'No'); await press_(page, '#next');
    await page.goBack(); await page.waitForSelector(at('works')); out.back = await page.locator(`${at('works')} input`).nth(1).isChecked();
    await page.goBack(); await page.waitForSelector(at('consent')); out.further = await page.isChecked(`${at('consent')}-field`);
    await page.goForward(); await page.waitForSelector(at('works')); out.forward = await page.locator(`${at('programme')} input`).nth(0).isChecked();
    await page.goBack(); await page.waitForSelector(at('consent')); await page.uncheck(`${at('consent')}-field`); await page.goForward(); await page.waitForSelector('.summary').catch(() => {});
    out.not_past = [await page.isVisible(at('consent')), await page.isVisible('.summary')]; await context.close(); return out;
  },
  // Nothing but a keyboard.
  async keyboard({ file, questions }) {
    const { page, context } = await open(file), out = { focus: [] }, press = (...keys) => keys.reduce((done, key) => done.then(() => page.keyboard.press(key)), Promise.resolve());
    const at = () => page.evaluate(() => { const one = document.activeElement; return `${one.closest('.question')?.id ?? ''} ${one.id || one.className || one.tagName}`.trim(); });
    const to = async (id, most = 40) => { for (let n = 0; n < most; n++) { if (await page.evaluate((id) => document.activeElement.id === id || document.activeElement.closest('.question')?.id === id, id)) return true; await press(TAB); } return false; };
    const seen = () => page.evaluate(() => { const style = getComputedStyle(document.activeElement); return style.outlineStyle !== 'none' && parseFloat(style.outlineWidth) >= 2; });
    out.first = await to('next'); out.outline = [await seen()]; await press('Enter'); out.heading = await at();
    await to('q-1'); out.outline.push(await seen()); await press('Space'); await to('next'); await press('Enter');
    await to('q-2'); await press('Space', 'ArrowDown', 'ArrowDown', 'ArrowDown'); await to('q-3'); await page.keyboard.type('Datu zinātne'); await press('Enter'); out.stays = await page.isVisible('#q-3');
    await to('q-4'); await press('Space'); await to('q-5'); await page.keyboard.type('21'); await to('q-6'); await page.keyboard.type('Long'); await press('Enter'); await page.keyboard.type('days'); await to('next'); await press('Enter');
    await to('q-7'); await press('Space', TAB, TAB, 'Space'); for (const id of ['q-8', 'q-9', 'q-10']) { await to(id); await press('Space', 'ArrowDown'); } await to('next'); await press('Enter');
    await to('q-13'); await press('Space', 'ArrowDown', 'ArrowDown'); out.outline.push(await seen()); await to('next'); await press('Enter'); out.review = await at();
    out.reached = await to('save', 60); const [saved] = await Promise.all([page.waitForEvent('download'), press('Enter')]); out.content = readFileSync(await saved.path(), 'utf8');
    out.end = await at(); out.again = await to('again'); await context.close(); return out;
  },
  // Words of the questionnaire that would be HTML, a script or a style.
  async hostile({ file, questions }) {
    const { page, context, seen } = await open(file), out = {}; await page.waitForSelector('#next');        // encryption is tried before the first screen comes
    out.title = await page.textContent('h1'); out.about = await page.textContent('.about'); await press_(page, '#next');
    out.prompt = await page.textContent('#q-1 legend'); out.options = await page.$$eval('#q-1 label', (all) => all.map((one) => one.textContent)); out.section = await page.textContent('section h2');
    await page.locator('#q-1 input').nth(1).check(); await page.fill('#q-2-field', '<img src=x onerror=alert(1)>'); await page.locator('#q-3 input').nth(0).check(); await press_(page, '#next'); out.review = await page.$$eval('dd:not(.change)', (all) => all.map((one) => one.innerText));
    const [saved] = await Promise.all([page.waitForEvent('download'), page.click('#save')]); out.content = readFileSync(await saved.path(), 'utf8'); out.returns = await page.textContent('ol strong');
    out.elements = await page.evaluate(() => ({ img: document.images.length, frames: document.querySelectorAll('iframe, object, embed, link[rel=stylesheet]').length, scripts: document.scripts.length, attacked: Boolean(window.attacked) }));
    out.dialogs = seen.dialogs; out.messages = seen.messages; await context.close(); return out;
  },
  // Every way out of the page is closed. A server on this computer listens:
  // a page without the policy reaches it, the page for participants does not.
  async network({ file, free }) {
    const heard = [], server = http.createServer((ask, back) => { heard.push(ask.url); back.writeHead(200, { 'Access-Control-Allow-Origin': '*' }); back.end('x'); });
    await new Promise((done) => server.listen(0, '127.0.0.1', done));
    const home = `http://127.0.0.1:${server.address().port}`, attempt = async (home) => {
      const no = () => 'blocked', told = {}, wait = (made) => Promise.race([made, new Promise((done) => setTimeout(() => done('blocked'), 1200))]);
      told.fetch = await wait(fetch(`${home}/fetch`).then(() => 'sent', no)); told.file = await wait(fetch('page.html').then(() => 'read', no));
      told.image = await wait(new Promise((done) => { const one = new Image(); one.onload = one.onerror = () => done('ended'); one.src = `${home}/image`; }));
      told.request = await wait(new Promise((done) => { try { const one = new XMLHttpRequest(); one.onload = () => done('sent'); one.onerror = () => done('blocked'); one.open('GET', `${home}/request`); one.send(); } catch { done('blocked'); } }));
      told.socket = await wait(new Promise((done) => { try { const one = new WebSocket(`${home.replace('http', 'ws')}/socket`); one.onopen = one.onerror = () => done('ended'); } catch { done('blocked'); } }));
      const script = document.createElement('script'); script.src = `${home}/script`; document.body.append(script);
      const style = document.createElement('link'); style.rel = 'stylesheet'; style.href = `${home}/style`; document.head.append(style);
      const inline = document.createElement('script'); inline.textContent = 'window.attacked = true'; document.body.append(inline); told.inline = window.attacked ? 'run' : 'blocked';
      const frame = document.createElement('iframe'); frame.src = `${home}/frame`; document.body.append(frame);
      try { navigator.sendBeacon(`${home}/beacon`, 'x'); } catch { /* refused */ }
      const form = document.createElement('form'); form.action = `${home}/form`; form.target = 'other'; document.body.append(form); try { form.submit(); } catch { /* refused */ }
      await new Promise((done) => setTimeout(done, 700)); return told;
    };
    const out = {};
    for (const [name, from] of [['page', file], ['free', free]]) {
      heard.length = 0; const { page, context } = await open(from); await context.setOffline(false);
      out[name] = { told: await page.evaluate(attempt, home), heard: [...new Set(heard)].sort() }; await context.close();
    }
    server.closeAllConnections(); server.close(); return out;
  },
  // A browser that cannot encrypt says so before the first question; one that fails at the end keeps the answers.
  async broken({ file, questions, given }) {
    const out = {}; let one = await browser.newContext(); let page = await one.newPage();
    await page.addInitScript(() => Object.defineProperty(Crypto.prototype, 'subtle', { get: () => undefined })); await page.goto(pathToFileURL(file).href); out.none = await page.innerText('main'); out.no_button = await page.$$eval('button', (all) => all.length); await one.close();
    one = await browser.newContext({ javaScriptEnabled: false }); page = await one.newPage(); await page.goto(pathToFileURL(file).href); out.still = await page.innerText('main'); await one.close();
    one = await browser.newContext({ acceptDownloads: true }); page = await one.newPage(); const saved = []; page.on('download', (d) => saved.push(d)); await page.goto(pathToFileURL(file).href); await press_(page, '#next');
    while (!await page.$('#save')) { for (let round = 0; round < 3; round++) for (const at of await shown(page)) { const { key } = questions[at]; if (Object.hasOwn(given, key)) await answer(page, questions, key, given[key]); } await press_(page, '#next'); }
    await page.evaluate(() => { window.real = SubtleCrypto.prototype.encrypt; SubtleCrypto.prototype.encrypt = () => Promise.reject(new DOMException('x', 'OperationError')); });
    await page.click('#save'); await page.waitForSelector('.summary'); out.failed = await page.textContent('.summary'); out.files = saved.length; out.answers = await page.$$eval('dd:not(.change)', (all) => all.length);
    await page.evaluate(() => { SubtleCrypto.prototype.encrypt = window.real; }); const [file_] = await Promise.all([page.waitForEvent('download'), page.click('#save')]); out.content = readFileSync(await file_.path(), 'utf8'); await one.close(); return out;
  },
  // The look that a researcher takes before anything is given out: it saves nothing and encrypts nothing.
  async preview({ file, questions, given }) {
    const { page, context, seen } = await open(file), out = {}; let files = 0; page.on('download', () => { files++; });
    await page.evaluate(() => { window.sealed = 0; const real = SubtleCrypto.prototype.encrypt; SubtleCrypto.prototype.encrypt = function (...all) { window.sealed++; return real.apply(this, all); }; });
    out.ribbon = await page.textContent('.ribbon'); await press_(page, '#next');
    while (!await page.$('#save')) { for (let round = 0; round < 3; round++) for (const at of await shown(page)) { const { key } = questions[at]; if (Object.hasOwn(given, key)) await answer(page, questions, key, given[key]); } await press_(page, '#next'); }
    await page.click('#save'); await page.waitForSelector('#save', { state: 'detached' }); await page.waitForTimeout(300); out.end = await page.innerText('main'); out.sealed = await page.evaluate(() => window.sealed); out.files = files; out.messages = seen.messages; await context.close(); return out;
  },
  // The end: the same file again, as text, and handed to another program.
  async ending({ file, questions, given }) {
    const out = {}, one = await browser.newContext({ acceptDownloads: true }), page = await one.newPage();
    await page.addInitScript(() => { navigator.canShare = (data) => data.files?.length === 1; navigator.share = async (data) => { window.shared = [data.files[0].name, data.files[0].type, await data.files[0].text()]; }; });
    let asked = 0; page.on('dialog', (dialog) => { asked++; dialog.dismiss().catch(() => {}); }); await page.goto(pathToFileURL(file).href); await press_(page, '#next');
    while (!await page.$('#save')) { for (let round = 0; round < 3; round++) for (const at of await shown(page)) { const { key } = questions[at]; if (Object.hasOwn(given, key)) await answer(page, questions, key, given[key]); } await press_(page, '#next'); }
    const read = async (button) => { const [saved] = await Promise.all([page.waitForEvent('download'), page.click(button)]); return [saved.suggestedFilename(), readFileSync(await saved.path(), 'utf8')]; };
    out.first = await read('#save'); await settled(page); out.title = await page.textContent('h1'); out.not_sent = await page.textContent('.not-sent');
    out.order = await page.evaluate(() => [...document.querySelectorAll('main > *')].map((one) => one.className || one.tagName).filter((name) => ['not-sent', 'how'].includes(name)));
    out.again = await read('#again'); await page.click('#share'); await page.waitForFunction(() => window.shared); out.shared = await page.evaluate(() => window.shared);
    await page.click('summary'); out.text = await page.inputValue('#as-text'); const before = await page.textContent('.said-all'); await page.click('#copy'); await page.waitForFunction((before) => document.querySelector('.said-all').textContent !== before, before).catch(() => {}); out.said = await page.textContent('.said-all');
    await page.goBack().catch(() => {}); await page.waitForTimeout(150); out.stays = await page.isVisible('#number'); out.fields = await page.$$eval('.question', (all) => all.length); await one.close(); return out;
  },
};

// Firefox takes pages that it believes to stand behind others for less
// important, and on a busy Windows such a page or the answer about it was kept
// waiting for up to fifty seconds (2027-01-02: 19 of 58 runs, with this 2 of
// 56). Mozilla switches it off for its own automated runs, "to not cause
// stalled processes in background tabs when the overall CPU load on the machine
// is high". The page of a person who answers stands in front.
const SETTINGS = { firefox: { firefoxUserPrefs: { 'dom.ipc.processPriorityManager.enabled': false, 'threads.lower_mainthread_priority_in_background.enabled': false } } };
(async () => {
  browser = await playwright[what.engine].launch({ ...SETTINGS[what.engine], ...(what.executable ? { executablePath: what.executable } : {}) });
  told.version = browser.version();
  try {
    told.people = []; told.seconds = {};
    const timed = async (name, work) => { const start = Date.now(); const made = await work(); told.seconds[name] = (Date.now() - start) / 1000; if (process.env.SRA_LOUD) console.error(what.engine, name, told.seconds[name]); return made; };
    // Several at the same time: each has a window of its own.
    const waiting = [...(what.people ?? []).map((one, n) => async () => { told.people[n] = await timed(one.study, () => person(one)); }),
      ...Object.entries(what.scenes ?? {}).map(([name, data]) => async () => { told[name] = await timed(name, () => scenes[name](data).catch((error) => ({ stopped: String(error.stack ?? error).slice(0, 900) }))); })];
    await Promise.all(Array.from({ length: what.together ?? 4 }, async () => { while (waiting.length) await waiting.shift()(); }));
  } finally { await browser.close(); }
  writeFileSync(process.argv[3], JSON.stringify(told));
  process.exit(0);                                      // a connection of the test server may still be open
})().catch((error) => { console.error(String(error.stack ?? error).slice(0, 2500)); process.exit(1); });
