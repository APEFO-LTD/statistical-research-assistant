// A drawing of D57 that can be pressed: four ways to show one questionnaire.
// Throwaway: nothing of it is in the program, it saves and sends nothing, and
// it lacks most of what the page for participants does (errors beside the
// question, the look at all answers, the encrypted file). The rules are those
// of respondent/rules.mjs, unchanged: a way to show a question decides nothing
// about which one is asked and what an answer means.
import { asked, choose, codes, isRating } from "./rules.mjs";

const study = JSON.parse(document.getElementById("study").textContent);
const { questions, mode, sections = {}, advance = true } = study;
const say = { yes: "Yes", no: "No", back: "Back", next: "Next", finish: "Finish", ...study.words };
const main = document.querySelector("main"), given = Object.create(null);
const FINGER = 44;                              // the least width of an answer in a row, in CSS pixels
const PAUSE = 260;                              // so long the chosen answer is seen before the next question comes
let at = 0, byPointer = false, moving = 0;

const make = (tag, properties = {}, ...children) => {
  const made = document.createElement(tag);
  for (const [name, value] of Object.entries(properties)) name in made ? (made[name] = value) : made.setAttribute(name, value);
  made.append(...children);
  return made;
};
const wayOf = (question) => sections[question.section ?? ""] ?? mode;
const single = (question) => ["single_choice", "yes_no"].includes(question.kind) || isRating(question);
const answers = () => Object.fromEntries(questions.map((one) => [one.key, given[one.key] ?? null]));
const seen = () => asked(questions, answers());

// ------------------------------------------------------------ which screens there are
function screens() {
  const open = seen(), all = [];
  for (const question of questions) {
    if (!open.has(question.key)) continue;
    const way = wayOf(question), last = all[all.length - 1];
    const together = last && last.way === way && way !== "focus" && (way === "classic" || last.page === (question.page ?? 1));
    if (together) last.items.push(question);
    else all.push({ way, page: question.page ?? 1, items: [question] });
  }
  return all;
}

// ------------------------------------------------------------------- one question
const labels = (question) => question.kind === "yes_no" ? { Yes: say.yes, No: say.no } : isRating(question)
  ? Object.fromEntries(codes(question).map((code) => [code, (question.value_labels ?? {})[code] ?? (code === 1 ? question.min_label : code === codes(question).at(-1) ? question.max_label : "") ?? ""]))
  : Object.fromEntries(question.options.map((one) => [one, one]));
const order = (question) => isRating(question) ? codes(question).map(String) : Object.keys(labels(question));

function answered(question, value) {
  given[question.key] = value === null || value === "" ? null : isRating(question) ? Number(value) : value;
  document.dispatchEvent(new CustomEvent("given", { detail: question.key }));
  const box = document.getElementById(`q-${question.key}`), said = box?.querySelector(".said");
  for (const label of box?.querySelectorAll("label.pick") ?? []) label.classList.toggle("on", label.querySelector("input").checked);
  if (said) said.textContent = labels(question)[value] ?? "";
  // Only a finger or a mouse goes on by itself: with the arrow keys a person
  // walks over the answers and has chosen none yet.
  if (wayOf(question) === "focus" && advance && single(question) && byPointer) {
    clearTimeout(moving);
    moving = setTimeout(() => go(at + 1), PAUSE);
  } else if (wayOf(question) !== "focus") redraw(question);
}

function pick(question, value, text, compact) {
  const many = question.kind === "multiple_choice";
  const input = make("input", { type: many ? "checkbox" : "radio", name: question.key, value });
  input.checked = many ? (given[question.key] ?? []).includes(value) : String(given[question.key] ?? "") === value;
  input.addEventListener("change", () => {
    if (!many) return answered(question, value);
    const now = choose(question, given[question.key] ?? undefined, value, input.checked);
    for (const other of input.closest("fieldset").querySelectorAll("input")) other.checked = now.includes(other.value);
    return answered(question, now.length ? now : null);
  });
  const name = isRating(question) && text && text !== value ? `${value} — ${text}` : text || value;
  const label = make("label", { className: `pick${input.checked ? " on" : ""}` }, input, make("span", { textContent: compact ? value : name }));
  if (compact) input.setAttribute("aria-label", name);
  return label;
}

function field(question, compact) {
  if (["short_text", "long_text", "number", "date"].includes(question.kind)) {
    const input = make(question.kind === "long_text" ? "textarea" : "input", { id: `q-${question.key}-field`, value: given[question.key] ?? "" });
    if (question.kind === "number") input.setAttribute("inputmode", "decimal");
    if (question.kind === "date") input.type = "date";
    // While somebody types, never when the field is left: leaving it is the
    // press on something else, and a screen that is drawn anew under a finger
    // swallows that press. (The first drawing did; walk.js noticed.)
    input.addEventListener("input", () => {
      given[question.key] = question.kind === "number" ? Number(input.value) || null : input.value || null;
      if (wayOf(question) !== "focus") redraw(question);
    });
    return make("div", { className: "question", id: `q-${question.key}` }, make("label", { className: "ask", htmlFor: input.id, textContent: question.prompt }), input);
  }
  const box = make("fieldset", { className: `question${compact ? " item" : ""}`, id: `q-${question.key}` }, make("legend", { className: "ask", textContent: question.prompt }));
  box.append(make("div", { className: compact ? "row" : "list" }, ...order(question).map((value) => pick(question, value, labels(question)[value], compact))));
  if (compact) box.append(make("p", { className: "said", ariaHidden: "true", textContent: labels(question)[given[question.key]] ?? "" }));
  return box;
}

// Neighbours with the same answers share one legend, if a finger can hit them.
function blocks(screen) {
  const made = [], width = main.clientWidth - parseFloat(getComputedStyle(main).paddingLeft) * 2;
  for (const question of screen.items) {
    const kind = isRating(question) ? JSON.stringify([order(question), labels(question)]) : "", last = made[made.length - 1];
    const fits = screen.way === "compact" && kind && order(question).length * FINGER <= width;
    if (fits && last?.kind === kind) last.items.push(question);
    else made.push({ kind: fits ? kind : "", compact: fits, items: [question] });
  }
  for (const block of made) if (block.compact && block.items.length < 2) block.compact = false;
  return made;
}

function drawn(screen) {
  let part = "";
  return blocks(screen).flatMap(({ compact, items }) => {
    const parts = [];
    for (const question of items) {
      if ((question.section ?? "") !== part) { part = question.section ?? ""; if (screen.way !== "focus") parts.push(make("h2", { textContent: part })); }
      if (compact && question === items[0]) {
        parts.push(make("ol", { className: "legend", ariaHidden: "true" }, ...order(question).map((code) =>
          make("li", {}, make("b", { textContent: code }), ` ${labels(question)[code]}`))));
      }
      parts.push(field(question, compact));
    }
    return compact ? [make("section", { className: "compact" }, ...parts)] : parts;
  });
}

// --------------------------------------------------------------------- going about
function redraw(question) {                     // an answer can open or close others on the same screen
  const now = screens()[at];
  if (now && JSON.stringify(now.items.map((one) => one.key)) !== main.dataset.shown) { const y = scrollY; show(); scrollTo(0, y); const field_ = document.getElementById(`q-${question.key}`)?.querySelector("input,textarea"); field_?.focus({ preventScroll: true }); if (/^(text|textarea)$/.test(field_?.type)) field_.setSelectionRange(field_.value.length, field_.value.length); }
}

function show() {
  const all = screens(), screen = all[at];
  if (!screen) { main.replaceChildren(make("h1", { textContent: "Thank you" }), make("p", { id: "end", textContent: "This drawing saves nothing." })); return; }
  main.dataset.way = screen.way;
  main.dataset.shown = JSON.stringify(screen.items.map((one) => one.key));
  const done = screen.way === "focus" ? questions.indexOf(screen.items[0]) + 1 : screen.page, of = screen.way === "focus" ? questions.length : Math.max(...questions.map((one) => one.page ?? 1));
  main.replaceChildren(
    make("div", { className: "way" }, make("span", { textContent: `${done} / ${of}` }), make("progress", { max: of, value: done, "aria-label": `${done} of ${of}` })),
    ...drawn(screen),
    make("div", { className: "steps" }, make("button", { type: "button", id: "back", textContent: say.back, disabled: at === 0, onclick: () => go(at - 1) }),
      make("button", { type: "button", id: "next", className: "main", textContent: at === all.length - 1 ? say.finish : say.next, onclick: () => go(at + 1) })));
}

function go(target) {
  clearTimeout(moving);
  at = Math.max(0, target);
  show();
  scrollTo(0, 0);
  document.dispatchEvent(new CustomEvent("screen", { detail: at }));
}

addEventListener("pointerdown", () => { byPointer = true; }, true);
addEventListener("keydown", () => { byPointer = false; }, true);
let wide = innerWidth;
addEventListener("resize", () => { if (innerWidth !== wide) { wide = innerWidth; show(); } });
window.concept = { given: () => ({ ...given }), seen: () => [...seen()] };
show();
