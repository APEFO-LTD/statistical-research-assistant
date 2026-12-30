// The ways of showing (docs D57, S2): how the questions of a screen are drawn.
// Which questions stand on it is decided in flow.mjs, and what an answer is in
// rules.mjs; here is only what the eye sees. A screen is drawn once. After that
// questions appear and go in their place: nothing is drawn anew under a finger.
import { codes } from "./rules.mjs";
import { groups } from "./flow.mjs";
import { element, field, named, words } from "./parts.mjs";

const HEAD_MOST = 0.3;                          // of the window: a taller head of a scale does not stay in sight

// The answers of a scale above its items, for the eye: every answer has its
// full name for a program that reads aloud.
function head(question) {
  return element("ol", { className: "head", ariaHidden: "true" }, ...codes(question).filter((code) => named(question, code) && named(question, code) !== String(code))
    .map((code) => element("li", {}, element("b", { textContent: `${code} ` }), words("span", named(question, code)))));
}

function group({ scale, items }, answered) {
  const fields = items.map((question) => field(question, answered));
  if (!scale) return fields;
  return [element("div", { className: `compact n${codes(items[0]).length}` }, head(items[0]), ...fields)];
}

// The questions of a screen, under the names of their sections.
export function drawn(screen, answered) {
  const form = element("form", { noValidate: true, autocomplete: "off", className: screen.way }), parts = [];
  for (const one of groups(screen)) {
    const name = one.items[0].section ?? "", before = parts[parts.length - 1];
    if (!before || before.name !== name) parts.push({ name, groups: [] });
    parts[parts.length - 1].groups.push(one);
  }
  form.append(...parts.map((part) => element("section", { className: "block" },
    ...(part.name && screen.way !== "single" ? [words("h2", part.name)] : []), ...part.groups.flatMap((one) => group(one, answered)))));
  form.addEventListener("submit", (event) => event.preventDefault());
  return form;
}

// The head of a scale stays in sight while its items are, unless it is so tall
// that it would cover them. What has the keyboard is never under it.
export function settled(main) {
  const heads = [...main.querySelectorAll(".head")], tallest = Math.max(0, ...heads.map((one) => one.offsetHeight));
  for (const one of heads) one.classList.toggle("stays", one.offsetHeight > 0 && one.offsetHeight <= innerHeight * HEAD_MOST);
  document.documentElement.style.scrollPaddingTop = tallest && tallest <= innerHeight * HEAD_MOST ? `${tallest + 16}px` : "";
}

// The words of what was chosen on an axis, where only the codes stand.
export function saying(question, there, value) {
  const line = there.querySelector(".said");
  if (line) line.textContent = value && !(value in (question.missing_options ?? {})) ? named(question, Number(value)) : "";
}
