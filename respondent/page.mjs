// The page for participants (docs D56B): information, one screen for each page
// of the questionnaire, a look at all answers, and the encrypted file.
//
// The answers stand in this page's memory and nowhere else: no storage of the
// browser, no address, no log, no connection. What the page shows from the
// questionnaire is always shown as text, never as HTML.
import { asked, choose, clean, codes, Invalid, isRating, LIMITS, size, strip, typedNumber, typedText } from "./rules.mjs";
import { canSeal, fromText, newIdentifier, responseFile, seal, today } from "./seal.mjs";

const study = JSON.parse(document.getElementById("study").textContent);
const { questions, texts, collection } = study;
const main = document.querySelector("main");
const typed = new Map();                        // what stands in the fields, by question
let at = 0;                                     // 0 the information, then the pages, then the look at all
let returning = false;                          // from the look at all, to change something
let finished = null;                            // the file, once it was made
let complaints = new Map();                     // what this screen has marked as missing or not clear

// ------------------------------------------------------------------ small parts
function text(name, values = {}) {
  return texts[name].replace(/\{(\w+)\}/g, (whole, key) => (key in values ? String(values[key]) : whole));
}

function element(tag, properties = {}, ...children) {
  const made = document.createElement(tag);
  for (const [name, value] of Object.entries(properties)) {
    if (/^aria[A-Z]/.test(name)) made.setAttribute(`aria-${name.slice(4).toLowerCase()}`, value);
    else if (name in made) made[name] = value;
    else made.setAttribute(name, value);
  }
  made.append(...children);
  return made;
}

// Words of the questionnaire: in its own language, not in that of the page.
const words = (tag, content, properties = {}) =>
  element(tag, { textContent: content, dir: "auto", ...(study.language ? { lang: study.language } : {}), ...properties });

const button = (label, onclick, properties = {}) => element("button", { type: "button", textContent: label, onclick, ...properties });
const sign = ["lv", "ru"].includes(document.documentElement.lang) ? "," : ".";       // of decimals

// ---------------------------------------------------------------- the answers
// What stands in a field as the file writes it: {answer}, or {reason} when it
// cannot be one.
function given(question) {
  const raw = typed.get(question.key) ?? null;
  if (raw === null || raw === "" || raw === false) return { answer: null };
  if (question.kind === "number") {
    if (strip(raw) === "") return { answer: null };
    const number = typedNumber(raw, sign);
    return "value" in number ? { answer: number.value } : { reason: number.reason };
  }
  if (question.kind in LIMITS) return { answer: typedText(raw) || null };
  if (isRating(question)) return { answer: codes(question).map(String).includes(raw) ? Number(raw) : raw };
  return { answer: raw };
}

// The questions that are asked after these answers, and their answers.
function standing() {
  const all = Object.create(null), answers = Object.create(null);
  for (const question of questions) all[question.key] = given(question).answer ?? null;
  const seen = asked(questions, all);
  for (const key of seen) if (all[key] !== null) answers[key] = all[key];
  return { seen, answers };
}

// Pages without a question for this person are left out.
function pages(seen = standing().seen) {
  return [...new Set(questions.filter((one) => seen.has(one.key)).map((one) => one.page ?? 1))];
}

// What is missing or not clear on these pages: question → reason.
function problems(numbers) {
  const { seen } = standing(), found = new Map();
  for (const question of questions) {
    if (!seen.has(question.key) || !numbers.includes(question.page ?? 1)) continue;
    const { answer, reason } = given(question);
    if (reason) { found.set(question, reason); continue; }
    try {
      clean(question, answer);
    } catch (error) {
      if (!(error instanceof Invalid)) throw error;
      found.set(question, error.reason);
    }
  }
  return found;
}

function explained(question, reason) {
  if (question.kind === "consent") return text("error.consent");
  if (reason === "text") return text("error.text", { count: size(typedText(typed.get(question.key))), most: LIMITS[question.kind] });
  if (reason === "number" && Number.isFinite(given(question).answer ?? NaN)) return text("error.large");
  return text(`error.${reason}` in texts ? `error.${reason}` : "error.option");
}

// ------------------------------------------------------------- one question
const place = (question) => `q-${questions.indexOf(question) + 1}`;

function heading(question, tag, properties = {}) {
  const made = words(tag, question.prompt, properties);
  if (question.required) {
    made.append(element("span", { className: "star", textContent: " *", ariaHidden: "true" }),
      element("span", { className: "unseen", textContent: ` (${text("required")})` }));
  }
  return made;
}

function answered(question, value) {
  if (value === null) typed.delete(question.key);
  else typed.set(question.key, value);
  refresh();
  if (complaints.size) settle();
}

function choice(question, type, value, label, inScale = false) {
  const input = element("input", { type, name: place(question), value, autocomplete: "off" });
  const chosen = typed.get(question.key);
  input.checked = Array.isArray(chosen) ? chosen.includes(value) : chosen === value;
  input.addEventListener("change", () => {
    if (type === "radio") return answered(question, value);
    const now = choose(question, typed.get(question.key), value, input.checked);
    for (const other of input.closest("fieldset").querySelectorAll("input")) other.checked = now.includes(other.value);
    return answered(question, now.length ? now : null);
  });
  return element("label", { className: inScale ? "choice step" : "choice" }, input, words("span", label));
}

function options(question) {
  if (question.kind === "yes_no") return [choice(question, "radio", "Yes", text("yes")), choice(question, "radio", "No", text("no"))];
  if (!isRating(question)) {
    return question.options.map((one) => choice(question, question.kind === "multiple_choice" ? "checkbox" : "radio", one, one));
  }
  // A scale stands on an axis; "do not know" is not a part of it.
  const labels = question.value_labels ?? {}, all = codes(question), last = all[all.length - 1];
  const name = (code) => labels[code] || (code === 1 ? question.min_label : "") || (code === last && question.kind !== "rating_scale" ? question.max_label : "");
  const scale = all.map((code) => choice(question, "radio", String(code), name(code) ? `${code} — ${name(code)}` : String(code), true));
  const missing = Object.entries(question.missing_options ?? {}).map(([code, label]) => choice(question, "radio", code, label));
  return [element("div", { className: "scale" }, ...scale), ...missing];
}

function field(question) {
  const id = place(question), { kind } = question, wrong = element("p", { className: "error", id: `${id}-error`, hidden: true });
  if (kind === "consent") {
    const input = element("input", { type: "checkbox", id: `${id}-field`, autocomplete: "off", required: true });
    input.checked = typed.get(question.key) === true;
    input.addEventListener("change", () => answered(question, input.checked || null));
    return element("div", { className: "question", id }, element("label", { className: "choice" }, input, heading(question, "span")), wrong);
  }
  if (["single_choice", "multiple_choice", "yes_no"].includes(kind) || isRating(question)) {
    const group = element("fieldset", { className: "question", id }, heading(question, "legend"),
      element("div", { className: "options" }, ...options(question)));
    if (!question.required && kind !== "multiple_choice") {
      group.append(button(text("clear"), () => {
        for (const input of group.querySelectorAll("input")) input.checked = false;
        answered(question, null);
        group.querySelector("input").focus();
      }, { className: "link clear", hidden: true, "aria-describedby": `${id}-legend` }));
      group.querySelector("legend").id = `${id}-legend`;
    }
    group.append(wrong);
    return group;
  }
  const input = kind === "long_text" ? element("textarea", { rows: 5 }) : element("input", { type: kind === "date" ? "date" : "text" });
  input.id = `${id}-field`;
  input.setAttribute("autocomplete", "off");
  input.setAttribute("spellcheck", "false");            // some browsers send texts to a spelling service
  if (kind === "number") input.setAttribute("inputmode", "decimal");
  if (kind === "date") input.max = "9999-12-31";
  input.value = typed.get(question.key) ?? "";
  const count = element("p", { className: "hint count", hidden: true });
  const changed = () => {
    // A date that is not complete has no value: it is a mistake, not "no answer".
    answered(question, input.validity.badInput ? "?" : input.value || null);
    if (kind in LIMITS) {
      const used = size(typedText(input.value));
      count.hidden = used < LIMITS[kind] * 0.8;
      count.textContent = text("count", { count: used, most: LIMITS[kind] });
    }
  };
  input.addEventListener("input", changed);
  input.addEventListener("change", changed);
  const parts = [heading(question, "label", { htmlFor: input.id }), input];
  if (kind === "number") {
    // The number pad of some phones has no minus.
    const minus = button("\u2212", () => {
      input.value = /^\s*[-\u2212]/.test(input.value) ? input.value.replace(/^\s*[-\u2212]/, "") : `-${input.value}`;
      changed();
      input.focus();
    }, { className: "minus", ariaLabel: text("minus") });
    parts.splice(1, 1, element("div", { className: "beside" }, input, minus),
      element("p", { className: "hint", id: `${id}-hint`, textContent: text("number") }));
  }
  return element("div", { className: `question ${kind}`, id }, ...parts, count, wrong);
}

// After an answer other questions may be asked, or none of a page.
function refresh() {
  const { seen } = standing();
  for (const question of questions) {
    const there = document.getElementById(place(question));
    if (!there) continue;
    there.hidden = !seen.has(question.key);
    const clear = there.querySelector(".clear");
    if (clear) clear.hidden = !typed.has(question.key);
    for (const label of there.querySelectorAll("label.choice")) label.classList.toggle("on", label.querySelector("input").checked);
  }
  for (const section of main.querySelectorAll("section.block")) section.hidden = !section.querySelector(".question:not([hidden])");
  const place_ = main.querySelector(".where");
  if (place_) place_.replaceChildren(...where(pages(seen)));
}

function mark(found) {
  for (const question of questions) {
    const there = document.getElementById(place(question));
    if (!there) continue;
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
  const now = problems([currentPage()]);
  for (const question of [...complaints.keys()]) {
    if (now.has(question)) complaints.set(question, now.get(question));
    else complaints.delete(question);
  }
  mark(complaints);
  listed(complaints);
}

// ----------------------------------------------------------------- the screens
function where(numbers) {
  const now = numbers.indexOf(currentPage()) + 1, axis = element("span", { className: "axis", ariaHidden: "true" });
  for (let one = 1; one <= numbers.length; one++) axis.append(element("i", { className: one <= now ? "on" : "" }));
  return [words("span", study.title, { className: "study" }),
    element("span", { textContent: text("page", { page: now, pages: numbers.length }) }), axis];
}

function currentPage() {
  return allPages()[at - 1];
}

const allPages = () => [...new Set(questions.map((question) => question.page ?? 1))];
const last = () => allPages().length + 1;

function screen(title, ...parts) {
  complaints = new Map();
  const top = element("h1", { tabIndex: -1 }, title);
  main.replaceChildren(top, ...parts);
  document.title = at === 0 ? study.title : `${top.textContent} · ${study.title}`;
  top.focus({ preventScroll: true });
  window.scrollTo(0, 0);
  return top;
}

function information() {
  const parts = [];
  if (study.description) parts.push(words("p", study.description, { className: "about" }));
  const list = element("ul", { className: "how" }, ...["offline", "sealed", "back", "keep"].map((name) => element("li", { textContent: text(`start.${name}`) })));
  parts.push(element("h2", { textContent: text("start.how") }), list);
  if (questions.some((question) => question.required)) parts.push(element("p", { textContent: text("start.required") }));
  parts.push(element("div", { className: "steps" }, button(text("start.begin"), forward, { className: "main", id: "next" })));
  const top = screen(words("span", study.title), ...parts);
  if (!typed.size) top.blur();                         // the page has only just opened
}

function questionPage() {
  const number = currentPage(), mine = questions.filter((question) => (question.page ?? 1) === number), blocks = [];
  for (const question of mine) {
    const name = question.section ?? "", before = blocks[blocks.length - 1];
    if (!before || before.name !== name) blocks.push({ name, items: [] });
    blocks[blocks.length - 1].items.push(field(question));
  }
  const title = mine.find((question) => question.page_title)?.page_title;
  const form = element("form", { noValidate: true, autocomplete: "off" }, ...blocks.map(({ name, items }) =>
    element("section", { className: "block" }, ...(name ? [words("h2", name)] : []), ...items)));
  form.addEventListener("submit", (event) => event.preventDefault());
  const top = screen(title ? words("span", title) : text("page_name", { page: pages().indexOf(number) + 1 }), element("div", { id: "problems" }), form,
    element("div", { className: "steps" }, button(text("back"), back, { id: "back" }),
      button(text(returning ? "review.return" : "next"), forward, { className: "main", id: "next" })));
  if (!title) top.classList.add("unseen");              // the line above says the same
  main.prepend(element("p", { className: "where" }));
  refresh();
}

function shown(question, answer) {
  const { kind } = question;
  if (answer === undefined) return element("dd", { className: "none", textContent: text("review.none") });
  if (kind === "consent") return element("dd", { textContent: "✓" });
  if (kind === "yes_no") return element("dd", { textContent: text(answer === "Yes" ? "yes" : "no") });
  if (kind === "number") return element("dd", { textContent: String(answer).replace(".", sign) });
  if (kind === "date") {
    const day = new Date(`${answer}T00:00:00Z`);
    return element("dd", { textContent: new Intl.DateTimeFormat(document.documentElement.lang, { dateStyle: "long", timeZone: "UTC" }).format(day) });
  }
  if (kind === "multiple_choice") return element("dd", {}, ...answer.map((one) => words("div", one)));
  if (!isRating(question)) return words("dd", answer);
  const chosen = options(question).flatMap((one) => [...one.querySelectorAll("input"), ...(one.matches("label") ? [one.querySelector("input")] : [])])
    .find((input) => input.value === String(answer));
  return words("dd", chosen.closest("label").textContent);
}

function review() {
  const { seen, answers } = standing(), parts = [];
  for (const number of pages(seen)) {
    const mine = questions.filter((question) => (question.page ?? 1) === number && seen.has(question.key));
    const title = mine.find((question) => question.page_title)?.page_title, list = element("dl", {});
    for (const question of mine) {
      const change = button(text("review.change"), () => { returning = true; go(allPages().indexOf(number) + 1, question); },
        { className: "link", ariaLabel: `${text("review.change")}: ${question.prompt}` });
      list.append(element("div", {}, words("dt", question.prompt), shown(question, answers[question.key]),
        element("dd", { className: "change" }, change)));
    }
    parts.push(title ? words("h2", title) : element("h2", { textContent: text("page_name", { page: pages(seen).indexOf(number) + 1 }) }), list);
  }
  screen(text("review.title"), element("p", { textContent: text("review.body") }), element("div", { id: "problems" }), ...parts,
    element("div", { className: "steps" }, button(text("back"), back, { id: "back" }),
      button(text("review.save"), finish, { className: "main", id: "save" })));
}

function show(question) {
  if (finished) return ending();
  if (at === 0) information();
  else if (at < last()) questionPage();
  else review();
  if (question) document.getElementById(place(question))?.querySelector("input, textarea")?.focus();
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
  if (at === last()) returning = false;
  if (remember) history.pushState({ at }, "");
  show(question);
}

function forward() {
  const all = allPages();
  const checked = returning ? all : at === 0 ? [] : [currentPage()];
  const found = problems(checked);
  if (found.size) {
    const first = Math.min(...[...found.keys()].map((question) => question.page ?? 1));
    if (at === 0 || first !== currentPage()) go(all.indexOf(first) + 1);
    complain(problems([first]));
    return;
  }
  if (returning) { go(last()); return; }
  const open = pages();                                 // the next page that asks this person something
  let next = at + 1;
  while (next < last() && !open.includes(all[next - 1])) next++;
  go(next);
}

function back() {
  const all = allPages(), open = pages();
  returning = false;
  let before = at - 1;
  while (before > 0 && !open.includes(all[before - 1])) before--;
  go(before);
}

addEventListener("popstate", (event) => {
  const target = event.state?.at ?? 0;
  if (target > at) {                                    // forward again: not past what is not clear
    const all = allPages(), found = problems(all.slice(0, target - 1));
    const first = found.size ? Math.min(...[...found.keys()].map((question) => question.page ?? 1)) : 0;
    go(first ? all.indexOf(first) + 1 : target, null, false);
    if (first) complain(problems([first]));
    return;
  }
  go(target, null, false);
});

addEventListener("beforeunload", (event) => {
  if (typed.size && !finished) event.preventDefault();
});

// ------------------------------------------------------------------- the file
async function finish() {
  const found = problems(allPages());
  if (found.size) { returning = true; forward(); return; }
  const save = document.getElementById("save"), box = document.getElementById("problems");
  if (study.preview) { finished = { preview: true }; ending(); return; }
  save.disabled = true;
  box.replaceChildren(element("p", { role: "status", textContent: text("saving") }));
  try {
    const identifier = newIdentifier();
    const content = await responseFile({ collection: collection.id, questionnaire: collection.questionnaire,
      key: collection.public_key, page: study.page }, standing().answers, identifier, today());
    finished = { content, name: `sayviq-answers-${identifier.slice(0, 8)}.txt`,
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
  download();
}

function download() {
  const address = URL.createObjectURL(new Blob([finished.content], { type: "text/plain" }));
  const link = element("a", { href: address, download: finished.name, hidden: true });
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(address), 60_000);
}

function ending() {
  if (finished.preview) {
    screen(text("preview.end"), element("p", { textContent: text("preview.end_body") }), returnsWords());
    return;
  }
  const said = element("p", { role: "status", className: "said" });
  const step = (...parts) => element("li", {}, ...parts);
  const again = [button(text("done.again"), () => { download(); said.textContent = text("done.saved"); }, { id: "again" })];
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
    element("p", { className: "hint" }, `${text("done.number")} `, element("b", { id: "number", textContent: finished.number })),
    element("p", { className: "hint", textContent: text("done.number_body") }));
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
}

begin();
