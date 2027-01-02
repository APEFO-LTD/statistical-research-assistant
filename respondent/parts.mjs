// One question of each kind on the page for participants, and the small things
// that the other parts build with (docs D56B, D57). What the page shows from
// the questionnaire is always shown as text, never as HTML.
import { choose, codes, isRating, LIMITS, size, strip, typedNumber, typedText } from "./rules.mjs";

export const study = JSON.parse(document.getElementById("study").textContent);
export const { questions, texts } = study;
export const typed = new Map();                 // what stands in the fields, by question
export const sign = ["lv", "ru"].includes(document.documentElement.lang) ? "," : ".";     // of decimals

export function text(name, values = {}) {
  return texts[name].replace(/\{(\w+)\}/g, (whole, key) => (key in values ? String(values[key]) : whole));
}

export function element(tag, properties = {}, ...children) {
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
export const words = (tag, content, properties = {}) =>
  element(tag, { textContent: content, dir: "auto", ...(study.language ? { lang: study.language } : {}), ...properties });

export const button = (label, onclick, properties = {}) => element("button", { type: "button", textContent: label, onclick, ...properties });

// ---------------------------------------------------------------- the answers
// What stands in a field as the file writes it: {answer}, or {reason} when it
// cannot be one.
export function given(question) {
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

export function explained(question, reason) {
  if (question.kind === "consent") return text("error.consent");
  if (reason === "text") return text("error.text", { count: size(typedText(typed.get(question.key))), most: LIMITS[question.kind] });
  if (reason === "number" && Number.isFinite(given(question).answer ?? NaN)) return text("error.large");
  return text(`error.${reason}` in texts ? `error.${reason}` : "error.option");
}

// ------------------------------------------------------------- one question
export const place = (question) => `q-${questions.indexOf(question) + 1}`;

function heading(question, tag, properties = {}) {
  const made = words(tag, question.prompt, properties);
  if (question.required) {
    made.append(element("span", { className: "star", textContent: "\u00a0*", ariaHidden: "true" }),
      element("span", { className: "unseen", textContent: ` (${text("required")})` }));
  }
  return made;
}

// The words of a code; "" when the questionnaire has none for it.
export function named(question, code) {
  const all = codes(question), last = all[all.length - 1];
  return (question.value_labels ?? {})[code] || (question.kind !== "rating_scale" && ((code === 1 && question.min_label) || (code === last && question.max_label))) || "";
}

// said: the words of an answer that has a code of its own.
function choice(question, answered, type, value, label, said = null) {
  const input = element("input", { type, name: place(question), value, autocomplete: "off" }), chosen = typed.get(question.key);
  input.checked = Array.isArray(chosen) ? chosen.includes(value) : chosen === value;
  input.addEventListener("change", () => {
    if (type === "radio") return answered(question, value);
    const now = choose(question, typed.get(question.key), value, input.checked);
    for (const other of input.closest("fieldset").querySelectorAll("input")) other.checked = now.includes(other.value);
    return answered(question, now.length ? now : null);
  });
  if (said === null) return element("label", { className: "choice" }, input, words("span", label));
  // On an axis the words can step aside and the code stays: they are hidden
  // from the eye then, never from a program that reads the page aloud.
  return element("label", { className: "choice step" }, input, words("span", "", {}));
}

function step(question, answered, code) {
  const made = choice(question, answered, "radio", String(code), "", ""), says = named(question, code), box = made.lastChild;
  box.append(element("b", { className: "code", textContent: String(code) }));
  if (says) box.append(element("span", { className: "says", textContent: ` — ${says}` }));
  return made;
}

export function options(question, answered) {
  if (question.kind === "yes_no") return [choice(question, answered, "radio", "Yes", text("yes")), choice(question, answered, "radio", "No", text("no"))];
  if (!isRating(question)) {
    return question.options.map((one) => choice(question, answered, question.kind === "multiple_choice" ? "checkbox" : "radio", one, one));
  }
  // A scale stands on an axis; "do not know" is not a part of it.
  return [element("div", { className: "scale" }, ...codes(question).map((code) => step(question, answered, code))),
    ...Object.entries(question.missing_options ?? {}).map(([code, label]) => choice(question, answered, "radio", code, label))];
}

export function field(question, answered) {
  const id = place(question), { kind } = question, wrong = element("p", { className: "error", id: `${id}-error`, hidden: true });
  if (kind === "consent") {
    const input = element("input", { type: "checkbox", id: `${id}-field`, autocomplete: "off", required: true });
    input.checked = typed.get(question.key) === true;
    input.addEventListener("change", () => answered(question, input.checked || null));
    return element("div", { className: "question consent", id }, element("label", { className: "choice" }, input, heading(question, "span")), wrong);
  }
  if (["single_choice", "multiple_choice", "yes_no"].includes(kind) || isRating(question)) {
    const group = element("fieldset", { className: `question${isRating(question) ? " rated" : ""}`, id }, heading(question, "legend"),
      element("div", { className: "options" }, ...options(question, answered)));
    if (isRating(question)) group.append(element("p", { className: "said", ariaHidden: "true" }));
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

// What was answered, in the words of the look at all answers.
export function shown(question, answer) {
  const { kind } = question;
  if (answer === undefined) return element("dd", { className: "none", textContent: text("review.none") });
  if (kind === "consent") return element("dd", { textContent: "✓" });
  if (kind === "yes_no") return element("dd", { textContent: text(answer === "Yes" ? "yes" : "no") });
  if (kind === "number") return element("dd", { textContent: String(answer).replace(".", sign) });
  if (kind === "date") return element("dd", { textContent: day(answer) });
  if (kind === "multiple_choice") return element("dd", {}, ...answer.map((one) => words("div", one)));
  if (!isRating(question)) return words("dd", answer);
  if (typeof answer === "string") return words("dd", question.missing_options[answer]);
  return words("dd", named(question, answer) ? `${answer} — ${named(question, answer)}` : String(answer));
}

// A day in words. In Russian a browser writes "2028 г.", which ends a sentence with two full stops.
export function day(written) {
  return new Intl.DateTimeFormat(document.documentElement.lang, { dateStyle: "long", timeZone: "UTC" }).format(new Date(`${written}T00:00:00Z`))
    .replace(/\u0433\.$/, "\u0433\u043e\u0434\u0430");
}
