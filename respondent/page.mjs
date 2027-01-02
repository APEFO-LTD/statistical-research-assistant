// The page for participants (docs D56B, D57): the information, choices, one
// screen after another, a look at all answers, and the encrypted file.
//
// The answers stand in this page's memory and nowhere else: no storage of the
// browser, no address, no log, no connection.
import { asked, clean, Invalid } from "./rules.mjs";
import { canSeal, fromText, newIdentifier, responseFile, seal, today } from "./seal.mjs";
import { blocks, goesOn, open, screens } from "./flow.mjs";
import { button, day, element, explained, given, place, questions, shown, study, text, texts, typed, words } from "./parts.mjs";
import { drawn, saying, settled } from "./ways.mjs";

const { collection, presentation, information } = study;
const main = document.querySelector("main");
const all = screens(questions, presentation), choices = information?.choices ?? [];
const chosen = new Map();                       // the choices: id → true or false
// Where a person can be: 0 the information, 1 the choices if there are any,
// then the screens, then the look at all answers.
const FIRST = choices.length ? 2 : 1, LAST = FIRST + all.length;
const PAUSE = 260;                              // ms: so long a chosen answer is seen before the next question comes
// ms after a new screen in which a press is not taken: it is the second of two
// and meant the screen before. After a screen that came by itself only the
// buttons wait so long: who answers in a rhythm loses nothing.
const FRESH = 300, SOON = 100;
let at = 0;
let returning = false;                          // from the look at all, to change something
let finished = null;                            // the file, once it was made
let complaints = new Map();                     // what this screen has marked as missing or not clear
let going = presentation.auto_advance;          // on by itself; a person can switch it off
let hand = false, moving = 0, guard = 0, drawnAt = 0, unanswered = false, itself = false, pressed = false, quiet = 0;

const here = () => all[at - FIRST];             // the screen, when there is one
const placeOf = (question) => FIRST + all.findIndex(({ items }) => items.includes(question));

// The questions that are asked after these answers, and their answers.
function standing() {
  const every = Object.create(null), answers = Object.create(null);
  for (const question of questions) every[question.key] = given(question).answer ?? null;
  const seen = asked(questions, every);
  for (const key of seen) if (every[key] !== null) answers[key] = every[key];
  return { seen, answers };
}

// Screens without a question for this person are left out.
const numbers = (seen = standing().seen) => open(all, seen).map((one) => one + FIRST);

// What is missing or not clear on these screens: question → reason.
function problems(where_) {
  const { seen } = standing(), found = new Map();
  for (const number of where_) {
    for (const question of all[number - FIRST]?.items ?? []) {
      if (!seen.has(question.key)) continue;
      const { answer, reason } = given(question);
      if (reason) { found.set(question, reason); continue; }
      try {
        clean(question, answer);
      } catch (error) {
        if (!(error instanceof Invalid)) throw error;
        found.set(question, error.reason);
      }
    }
  }
  return found;
}

function answered(question, value) {
  if (value === null) typed.delete(question.key);
  else typed.set(question.key, value);
  // A field that is left because the screen goes says so while it is going.
  if (!here()?.items.includes(question) || !document.getElementById(place(question))) return;
  refresh();
  if (complaints.size) settle();
  clearTimeout(moving);
  // Only a finger or a mouse goes on by itself, and only after the first
  // answer: with the arrow keys a person walks over the answers and has chosen
  // none yet, and who came back to change something decides when to go on.
  if (going && hand && unanswered && value !== null && !returning && goesOn(here())) {
    moving = setTimeout(() => {
      if (following() === LAST) return;
      itself = true;
      forward();
      itself = false;
    }, PAUSE);
  }
}

// After an answer other questions may be asked, or none of a screen.
function refresh() {
  const { seen } = standing();
  for (const question of here()?.items ?? []) {
    const there = document.getElementById(place(question));
    if (!there) continue;
    there.hidden = !seen.has(question.key);
    const clear = there.querySelector(".clear");
    if (clear) clear.hidden = !typed.has(question.key);
    for (const label of there.querySelectorAll("label.choice")) label.classList.toggle("on", label.querySelector("input").checked);
    saying(question, there, typed.get(question.key));
  }
  for (const one of main.querySelectorAll("section.block, .compact")) one.hidden = !one.querySelector(".question:not([hidden])");
  main.querySelector(".where")?.replaceChildren(...where(numbers(seen)));
}

function mark(found) {
  for (const question of here()?.items ?? []) {
    const there = document.getElementById(place(question));
    const wrong = there.querySelector(".error"), reason = found.get(question), inputs = there.querySelectorAll("input, textarea");
    wrong.hidden = !reason;
    wrong.textContent = reason ? explained(question, reason) : "";
    there.classList.toggle("wrong", Boolean(reason));
    const described = [reason ? wrong.id : "", there.querySelector(`#${there.id}-hint`)?.id ?? ""].filter(Boolean).join(" ");
    for (const one of there.tagName === "FIELDSET" ? [there] : inputs) {
      if (described) one.setAttribute("aria-describedby", described);
      else one.removeAttribute("aria-describedby");
    }
    for (const input of inputs) {
      if (reason) input.setAttribute("aria-invalid", "true");
      else input.removeAttribute("aria-invalid");
    }
  }
}

// What was marked is taken back as soon as it is right. Nothing new is marked
// while a person is still answering.
function settle() {
  const now = problems([at]);
  for (const question of [...complaints.keys()]) {
    if (now.has(question)) complaints.set(question, now.get(question));
    else complaints.delete(question);
  }
  mark(complaints);
  listed(complaints);
}

// ----------------------------------------------------------------- the screens
const STEPS_MOST = 24;                          // more steps than this are no steps to the eye

function where(places) {
  const now = places.indexOf(at) + 1, count = places.length, made = [words("span", study.title, { className: "study" })];
  if (!presentation.progress || count < 2) return made;
  made.push(element("span", { textContent: text(here().way === "classic" ? "page" : "place", { page: now, pages: count }) }));
  if (study.progress === "words") return made;
  const axis = element("span", { className: "axis", ariaHidden: "true" });
  if (study.progress === "steps" && count <= STEPS_MOST) {
    for (let one = 1; one <= count; one++) axis.append(element("i", { className: one <= now ? "on" : "" }));
  } else {
    const done = element("i", { className: "on" }), left = element("i", {});
    done.style.flexGrow = String(now);
    left.style.flexGrow = String(count - now);
    axis.append(done, left);
    axis.classList.add("whole");
  }
  return [...made, axis];
}

function screen(title, ...parts) {
  complaints = new Map();
  clearTimeout(moving);
  const top = element("h1", { tabIndex: -1 }, title);
  main.replaceChildren(top, ...parts);
  document.title = at === 0 ? study.title : `${top.textContent} · ${study.title}`;
  drawnAt = performance.now();
  // The guard belongs to this screen. That of the screen before goes with it:
  // left to its own clock it could stay for good, and "Next" did nothing more.
  clearTimeout(guard);
  delete main.dataset.fresh;
  if (hand && pressed) {
    main.dataset.fresh = "";
    quiet = itself ? SOON : FRESH;
    guard = setTimeout(() => { delete main.dataset.fresh; }, FRESH);
  }
  top.focus({ preventScroll: true });
  window.scrollTo(0, 0);
  return top;
}

const steps = (...parts) => element("div", { className: "steps" }, ...parts);
const passage = (name, content, more = "") => [element("h3", { textContent: text(`told.${name}`) }),
  words("p", content, { className: "about" }), ...(more ? [element("p", { className: "until", textContent: more })] : [])];

// What a participant is told before the first question (docs D56C). It stands
// open: no look folds it, shortens it or takes its colour away.
function told() {
  if (!information) return [];
  const until = { kept: information.kept_until && text("told.kept_until", { day: day(information.kept_until) }),
    withdraw: information.withdraw_until ? text("told.withdraw_until", { day: day(information.withdraw_until) }) : text("told.withdraw_never") };
  return [element("section", { className: "told", id: "told" }, element("h2", { textContent: text("told.title") }),
    ...information.fields.flatMap(({ name, content }) => passage(name, content, until[name] ?? "")))];
}

function start() {
  const { welcome = {} } = study, parts = [];
  if (study.logo) parts.push(element("img", { className: "logo", src: study.logo.image, alt: study.logo.says }));
  if (study.description) parts.push(words("p", study.description, { className: "about" }));
  if (welcome.heading) parts.push(words("h2", welcome.heading));
  if (welcome.text) parts.push(words("p", welcome.text, { className: "about" }));
  parts.push(...told());
  const list = element("ul", { className: "how" }, ...["offline", "sealed", "back", "keep"].map((name) => element("li", { textContent: text(`start.${name}`) })));
  parts.push(element("section", { className: "told" }, element("h2", { textContent: text("start.how") }), list,
    ...(questions.some((question) => question.required) ? [element("p", { textContent: text("start.required") })] : [])));
  if (presentation.auto_advance && all.some(goesOn)) {
    const input = element("input", { type: "checkbox", id: "advance", checked: going, autocomplete: "off" });
    input.addEventListener("change", () => { going = input.checked; input.parentElement.classList.toggle("on", going); });
    parts.push(element("label", { className: `choice advance${going ? " on" : ""}` }, input, element("span", { textContent: text("start.advance") })));
  }
  parts.push(steps(button(welcome.begin || text("start.begin"), forward, { className: "main", id: "next" })));
  const top = screen(words("span", study.title), ...parts);
  if (!typed.size && !chosen.size) top.blur();         // the page has only just opened
}

// Things that a person may refuse and still take part. Nothing is chosen in
// advance, and "no" is as near as "yes".
function choosing() {
  const fields = choices.map(({ id, content }) => {
    const pick = (value, label) => {
      const input = element("input", { type: "radio", name: `choice-${id}`, value: String(value), checked: chosen.get(id) === value, autocomplete: "off" });
      input.addEventListener("change", () => {
        chosen.set(id, value);
        for (const one of input.closest("fieldset").querySelectorAll("label")) one.classList.toggle("on", one.querySelector("input").checked);
      });
      return element("label", { className: `choice${input.checked ? " on" : ""}` }, input, element("span", { textContent: label }));
    };
    return element("fieldset", { className: "question", id: `choice-${id}` }, words("legend", content),
      element("div", { className: "options" }, pick(true, text("yes")), pick(false, text("no"))));
  });
  screen(text("choices.title"), element("p", { textContent: text("choices.body") }),
    element("form", { noValidate: true, autocomplete: "off", onsubmit: (event) => event.preventDefault() }, ...fields),
    steps(button(text("back"), back, { id: "back" }), button(text(returning ? "review.return" : "next"), forward, { className: "main", id: "next" })));
}

function questionScreen() {
  const { way, page, items } = here(), first = all.findIndex((one) => one.page === page) === at - FIRST;
  const headed = questions.find((question) => (question.page ?? 1) === page && question.page_title)?.page_title;
  const section = way === "classic" ? "" : items[0].section ?? "", title = (way === "classic" || first ? headed : "") || (way === "single" ? "" : section);
  const places = numbers(), spoken = text(way === "classic" ? "page_name" : "place", { page: places.indexOf(at) + 1, pages: places.length });
  const form = drawn(here(), answered);
  if (way === "single") {
    // Enter goes on from every field but a long text; so does the keyboard of a phone.
    form.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" || event.isComposing || !event.target.matches("input")) return;
      event.preventDefault();
      forward();
    });
    form.addEventListener("submit", forward);
  }
  const top = screen(title && way !== "single" ? words("span", title) : spoken, element("div", { id: "problems" }), form,
    steps(button(text("back"), back, { id: "back" }), button(text(returning ? "review.return" : "next"), forward, { className: "main", id: "next" })));
  if (!title || way === "single") top.classList.add("unseen");             // the line above says the same
  if (way === "single" && (title || section)) top.after(words("p", title || section, { className: "part" }));
  if (title && title === section) form.querySelector("h2")?.remove();      // it is the head of this screen
  main.dataset.way = way;
  main.prepend(element("p", { className: "where" }));
  unanswered = way === "single" && !typed.has(items[0].key);
  refresh();
  settled(main);
  if (way === "single" && !hand) form.querySelector("input:checked, input, textarea")?.focus({ preventScroll: true });
}

function review() {
  const { seen, answers } = standing(), parts = [], places = numbers(seen);
  const change = (label, target, question) => button(text("review.change"), () => { returning = true; go(target, question); },
    { className: "link", ariaLabel: `${text("review.change")}: ${label}` });
  if (choices.length) {
    parts.push(element("h2", { textContent: text("choices.title") }), element("dl", { className: "chosen" }, ...choices.map(({ id, content }) =>
      element("div", {}, words("dt", content), element("dd", { textContent: text(chosen.get(id) ? "yes" : "no") }), element("dd", { className: "change" }, change(content, 1))))));
  }
  for (const { page, section, items } of blocks(questions)) {
    const mine = items.filter((question) => seen.has(question.key));
    if (!mine.length) continue;
    const title = section || questions.find((question) => (question.page ?? 1) === page && question.page_title)?.page_title;
    const list = element("dl", {}, ...mine.map((question) => element("div", {}, words("dt", question.prompt), shown(question, answers[question.key]),
      element("dd", { className: "change" }, change(question.prompt, placeOf(question), question)))));
    parts.push(title ? words("h2", title) : element("h2", { textContent: text("page_name", { page: places.indexOf(placeOf(mine[0])) + 1 }) }), list);
  }
  screen(text("review.title"), element("p", { textContent: text("review.body") }), element("div", { id: "problems" }), ...parts,
    steps(button(text("back"), back, { id: "back" }), button(text("review.save"), finish, { className: "main", id: "save" })));
}

function show(question) {
  delete main.dataset.way;
  if (finished) return ending();
  if (at === 0) start();
  else if (at === LAST) review();
  else if (at < FIRST) choosing();
  else questionScreen();
  if (question) document.getElementById(place(question))?.querySelector("input:checked, input, textarea")?.focus();
  return undefined;
}

// ---------------------------------------------------------------- going about
function listed(found) {
  const box = document.getElementById("problems");
  if (!found.size) { box.replaceChildren(); return; }
  const list = element("ul", {}, ...[...found.keys()].map((question) => element("li", {}, words("button", question.prompt, {
    type: "button", className: "link", onclick: () => {
      const there = document.getElementById(place(question));
      there.scrollIntoView({ block: "center" });
      there.querySelector("input, textarea").focus({ preventScroll: true });
    } }))));
  if (box.firstChild) box.querySelector("ul").replaceWith(list);
  else box.append(element("div", { className: "summary", role: "alert", tabIndex: -1 }, element("strong", { textContent: text("error.title") }), list));
}

function complain(found) {
  complaints = found;
  mark(found);
  listed(found);
  document.getElementById("problems").firstChild.focus();
  window.scrollTo(0, 0);
}

// To another screen. The browser's own Back button does the same.
function go(target, question = null, remember = true) {
  at = target;
  main.dataset.still = "";
  pressed = remember;                                   // the browser's own button stands somewhere else
  if (at === LAST) returning = false;
  if (remember) entered();
  show(question);
}

// Safari takes a hundred entries in half a minute and then an error. Without
// an entry the browser's own back button passes this screen by; nothing else
// is different, and nobody stands still.
function entered() {
  try {
    history.pushState({ at }, "");
  } catch { /* the screen is shown all the same */ }
}

// The next place that asks this person something.
function following() {
  if (at === 0 && choices.length) return 1;
  return numbers().find((number) => number > at) ?? LAST;
}

function forward() {
  const found = problems(returning ? numbers() : [at]);
  if (found.size) {
    const first = Math.min(...[...found.keys()].map(placeOf));
    if (first !== at) go(first);
    complain(problems([first]));
    return;
  }
  go(returning ? LAST : following());
}

function back() {
  returning = false;
  go([...numbers()].reverse().find((number) => number < at) ?? (at > 1 && choices.length ? 1 : 0));
}

addEventListener("pointerdown", () => { hand = true; }, true);
// A mouse that rests where a question has come says nothing about its answers.
let rested = "";
addEventListener("pointermove", ({ clientX, clientY }) => {
  const now = `${clientX} ${clientY}`;
  if (rested && now !== rested) delete main.dataset.still;
  rested = now;
}, { passive: true });
// What a key has brought the focus to is shown as a whole. Firefox leaves it as
// it stands when a part of it is in sight. After the browser's own step, so
// that where it does better, nothing changes.
let walking = false;
addEventListener("keydown", ({ key }) => { hand = false; walking = /^(Tab|Arrow)/.test(key); }, true);
addEventListener("focusin", ({ target }) => {
  if (walking && !hand) requestAnimationFrame(() => (target.closest("label") ?? target).scrollIntoView({ block: "nearest" }));
  walking = false;
});
// The second press of two meant what stood there before.
addEventListener("click", (event) => {
  if (!event.isTrusted || !hand || !("fresh" in main.dataset)) return;      // the page itself presses its link to the file
  if (performance.now() - drawnAt < quiet || event.target.closest?.("#next, #back, #save")) {
    event.preventDefault();
    event.stopPropagation();
  }
}, true);
let wide = innerWidth, high = innerHeight;
addEventListener("resize", () => {
  if (innerWidth !== wide || innerHeight !== high) { wide = innerWidth; high = innerHeight; settled(main); }
});

addEventListener("popstate", (event) => {
  const target = event.state?.at ?? 0;
  if (target > at) {                                    // forward again: not past what is not clear
    const found = problems(numbers().filter((number) => number < target));
    const first = found.size ? Math.min(...[...found.keys()].map(placeOf)) : 0;
    go(first || target, null, false);
    if (first) complain(problems([first]));
    return;
  }
  go(target, null, false);
});

addEventListener("beforeunload", (event) => {
  if (typed.size && !finished && !study.preview) event.preventDefault();
});

// ------------------------------------------------------------------- the file
async function finish() {
  const found = problems(numbers());
  if (found.size) { returning = true; forward(); return; }
  const save = document.getElementById("save"), box = document.getElementById("problems");
  if (study.preview) { finished = { preview: true }; ending(); return; }
  save.disabled = true;
  box.replaceChildren(element("p", { role: "status", textContent: text("saving") }));
  try {
    const identifier = newIdentifier(), on = today();
    const content = await responseFile({ collection: collection.id, questionnaire: collection.questionnaire, key: collection.public_key,
      page: study.page, form: study.form, information: information?.fingerprint ?? null,
      choices: Object.fromEntries(choices.map(({ id }) => [id, chosen.get(id) ?? null])) }, standing().answers, identifier, on);
    finished = { content, on, name: `sayviq-answers-${identifier.slice(0, 8)}.txt`, short: identifier.slice(0, 8),
      number: identifier.slice(0, 16).toUpperCase().match(/.{4}/g).join("-") };
    typed.clear();                                      // they are in the file now
  } catch (error) {
    save.disabled = false;
    box.replaceChildren(element("div", { className: "summary", role: "alert", tabIndex: -1,
      textContent: text("failed", { reason: error?.name ?? "?" }) }));
    box.firstChild.focus();
    return;
  }
  ending();
  download(finished.name, finished.content);
}

function download(name, content) {
  const address = URL.createObjectURL(new Blob([content], { type: "text/plain" }));
  const link = element("a", { href: address, download: name, hidden: true });
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(address), 60_000);
}

// What a person needs to take the answers back, and none of the answers.
function receipt() {
  const said = Object.fromEntries((information?.fields ?? []).map(({ name, content }) => [name, content]));
  const lines = [study.title, "", text("receipt.saved", { day: day(finished.on) }), `${text("done.number")} ${finished.number}`, ""];
  for (const name of ["responsible", "contact", "office", "withdraw"]) if (said[name]) lines.push(`${text(`told.${name}`)}`, said[name], "");
  if (information) lines.push(information.withdraw_until ? text("receipt.until", { day: day(information.withdraw_until) }) : text("told.withdraw_never"), "");
  return [...lines, text("receipt.none"), ""].join("\r\n");
}

const thanks = () => {
  const { end = {} } = study;
  return end.heading || end.text ? [element("section", { className: "thanks" }, ...(end.heading ? [words("h2", end.heading)] : []),
    ...(end.text ? [words("p", end.text, { className: "about" })] : []))] : [];
};

function ending() {
  if (finished.preview) {
    screen(text("preview.end"), element("p", { textContent: text("preview.end_body") }), returnsWords(), ...thanks());
    return;
  }
  const said = element("p", { role: "status", className: "said-all" });
  const step = (...parts) => element("li", {}, ...parts);
  const again = [button(text("done.again"), () => { download(finished.name, finished.content); said.textContent = text("done.saved"); }, { id: "again" })];
  const file = typeof File === "function" ? new File([finished.content], finished.name, { type: "text/plain" }) : null;
  if (file && navigator.canShare && navigator.canShare({ files: [file] })) {
    again.push(button(text("done.share"), async () => {
      try {
        await navigator.share({ files: [file] });
      } catch (error) {
        if (error?.name !== "AbortError") said.textContent = text("done.share_failed");
      }
    }, { id: "share" }));
  }
  const area = element("textarea", { readOnly: true, rows: 6, value: finished.content, id: "as-text", spellcheck: false });
  area.addEventListener("focus", () => area.select());
  const asText = element("details", {}, element("summary", { textContent: text("done.text") }),
    element("label", { htmlFor: "as-text", textContent: text("done.text_body") }), area,
    button(text("done.copy"), async () => {
      area.select();
      let copied = false;
      try { await navigator.clipboard.writeText(finished.content); copied = true; } catch { copied = document.execCommand("copy"); }
      said.textContent = text(copied ? "done.copied" : "done.copy_failed");
    }, { id: "copy" }));
  screen(text("done.title"),
    element("p", { className: "file", textContent: finished.name }),
    element("p", { className: "not-sent", textContent: text("done.not_sent") }),
    element("ol", { className: "how" }, step(text("done.find")), step(returnsWords()), step(text("done.close"))),
    element("div", { className: "steps left" }, ...again), said, asText,
    element("section", { className: "code-of" }, element("p", {}, `${text("done.number")} `, element("b", { id: "number", textContent: finished.number })),
      element("p", { className: "hint", textContent: text(information && !information.withdraw_until ? "done.number_never" : "done.number_body") }),
      element("div", { className: "steps left" }, button(text("receipt.save"), () => {
        download(`sayviq-receipt-${finished.short}.txt`, receipt());
        said.textContent = text("receipt.done");
      }, { id: "receipt" }))), ...thanks());
}

const returnsWords = () => (study.returns ? element("span", {}, `${text("done.back")} `, words("strong", study.returns)) : element("span", { textContent: text("done.back_none") }));

// ----------------------------------------------------------------- the start
// Whether this browser can encrypt is tried before the first question.
async function begin() {
  try {
    if (!study.preview) {
      if (!canSeal()) throw new Error("no encryption");
      await seal(fromText(collection.public_key), new Uint8Array(0), new Uint8Array(1));
    }
  } catch {
    screen(text("nocrypto.title"), element("p", { textContent: text("nocrypto.body") }));
    return;
  }
  history.replaceState({ at: 0 }, "");
  show();
  if (study.preview) globalThis.sayviqPreview = lookedAt;       // for the window that shows a preview beside its settings
}

// Where the preview stands and what was tried in it, so that it is there again
// after its settings changed. A page for participants has no such door.
const lookedAt = {
  get: () => ({ at, count: LAST, typed: [...typed], chosen: [...chosen], finished: Boolean(finished) }),
  set: (kept) => {
    for (const [key, value] of kept.typed) if (questions.some((question) => question.key === key)) typed.set(key, value);
    for (const [key, value] of kept.chosen) chosen.set(key, value);
    go(Math.max(0, Math.min(kept.at, LAST)));
  },
};

begin();
