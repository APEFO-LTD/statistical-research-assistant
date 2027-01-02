// The respondent's page (prototype of docs D56A): one screen per page of the questionnaire, plain HTML controls.
import { visible, context, clean, codes } from "./rules.mjs"; import { seal } from "./seal.mjs";
const study = JSON.parse(document.getElementById("study").textContent), T = study.texts, qs = study.questions, answers = {}, main = document.querySelector("main");
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
const earlierUpTo = () => { const e = {}; for (const q of qs) e[q.key] = visible(q, e) ? context(q, answers[q.key]) : null; return e; };
let page = 1, errors = {}, unsent = false; const pages = [...new Set(qs.map((q) => q.page ?? 1))];
function field(q) {
  const id = `f-${q.key}`, wrong = errors[q.key], change = (v) => { answers[q.key] = v; unsent = true; refresh(); };
  const choice = (type, name, value, label) => { const i = el("input", { type, name, value, id: `${id}-${value}` }); i.checked = type === "checkbox" ? (answers[q.key] ?? []).includes(value) : answers[q.key] === value;
    i.onchange = () => { if (type === "radio") return change(value); const none = q.none_option, now = new Set(answers[q.key] ?? []); i.checked ? now.add(value) : now.delete(value); if (i.checked && none) value === none ? now.forEach((v) => v !== none && now.delete(v)) : now.delete(none);
      change(q.options.filter((o) => now.has(o))); main.querySelectorAll(`[name="${id}"]`).forEach((b) => { b.checked = answers[q.key].includes(b.value); }); }; return el("label", { className: "choice" }, i, el("span", { textContent: label })); };
  const box = (body, group) => { const n = el(group ? "fieldset" : "div", { className: "q", id: `q-${q.key}` }), name = el(group ? "legend" : "label", { textContent: q.prompt + (q.required ? " *" : "") }); if (!group) name.htmlFor = id; n.append(name, ...body); if (wrong) n.append(el("p", { className: "error", id: `${id}-error`, textContent: wrong })); return n; };
  const input = (type, more = {}) => { const i = el(type === "area" ? "textarea" : "input", type === "area" ? { id, ...more } : { id, type, ...more }); i.value = answers[q.key] ?? ""; i.oninput = () => change(i.value); if (wrong) { i.setAttribute("aria-invalid", "true"); i.setAttribute("aria-describedby", `${id}-error`); } return i; };
  if (["likert5", "likert7", "rating_scale"].includes(q.kind)) { const label = (c) => q.value_labels?.[c] ?? (c === 1 ? q.min_label : q.kind.endsWith(String(c)) ? q.max_label : "") ?? "";
    return box([...codes(q).map((c) => choice("radio", id, String(c), label(c) ? `${c} – ${label(c)}` : String(c))), ...Object.entries(q.missing_options ?? {}).map(([c, l]) => choice("radio", id, c, l))], true); }
  if (q.kind === "single_choice") return box(q.options.map((o) => choice("radio", id, o, o)), true); if (q.kind === "multiple_choice") return box(q.options.map((o) => choice("checkbox", id, o, o)), true);
  if (q.kind === "yes_no") return box([choice("radio", id, "Yes", T.yes), choice("radio", id, "No", T.no)], true);
  if (q.kind === "consent") { const i = el("input", { type: "checkbox", id, checked: answers[q.key] === true }); i.onchange = () => change(i.checked ? true : null); return box([el("label", { className: "choice" }, i, el("span", { textContent: T.agree }))], true); }
  return box([q.kind === "number" ? input("text", { inputMode: "decimal" }) : q.kind === "date" ? input("date") : input(q.kind === "long_text" ? "area" : "text", { maxLength: q.kind === "long_text" ? 2000 : 500 })]);
}
function refresh() { const e = earlierUpTo(); for (const q of qs.filter((q) => (q.page ?? 1) === pages[page - 1])) { const there = main.querySelector(`#q-${CSS.escape(q.key)}`), show = visible(q, e); if (there) there.hidden = !show; } }
function check(upTo) { errors = {}; const c = {}; for (const q of qs) { if ((q.page ?? 1) > upTo) break; if (!visible(q, c)) { c[q.key] = null; continue; } try { c[q.key] = clean(q, answers[q.key]); } catch (x) { errors[q.key] = T.errors[x.why] ?? T.errors.option; c[q.key] = null; } } return c; }
function draw(focus) {
  main.replaceChildren(el("p", { className: "step", textContent: `${T.page} ${page} / ${pages.length}` }), el("progress", { max: pages.length, value: page, ariaLabel: T.page }));
  if (page === 1) main.append(el("h1", { textContent: study.title }), el("p", { className: "info", textContent: study.description }));
  const bad = Object.keys(errors).length; if (bad) main.append(el("p", { className: "summary", role: "alert", textContent: T.fix }));
  main.append(...qs.filter((q) => (q.page ?? 1) === pages[page - 1]).map(field)); const row = el("div", { className: "row" }); if (page > 1) row.append(el("button", { type: "button", textContent: T.back, onclick: () => { page--; errors = {}; draw(true); } }));
  row.append(el("button", { type: "button", className: "main", id: "next", textContent: page < pages.length ? T.next : study.drop ? T.send : T.save, onclick: forward })); main.append(row); refresh(); if (focus) { const at = bad ? main.querySelector(`#q-${CSS.escape(Object.keys(errors)[0])} input, #q-${CSS.escape(Object.keys(errors)[0])} textarea`) : main.querySelector("legend, label, h1"); at.tabIndex = at.tabIndex; at.focus({ preventScroll: false }); scrollTo(0, bad ? scrollY : 0); }
}
async function forward() { const cleaned = check(pages[page - 1]); if (Object.keys(errors).length) return draw(true); if (page < pages.length) { page++; return draw(true); }
  const response = { format: "sayviq-response", format_version: 1, questionnaire: study.questionnaire, response_id: [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, "0")).join(""), completed_on: new Date().toISOString().slice(0, 10), answers: cleaned };
  const sealed = await seal(Uint8Array.from(atob(study.key), (c) => c.charCodeAt(0)), new TextEncoder().encode(`sayviq-response/1 ${study.id} ${study.questionnaire.fingerprint}`), new TextEncoder().encode(JSON.stringify(response)));
  if (study.drop) { const r = await fetch(`${study.drop}/${response.response_id}`, { method: "PUT", body: sealed }); if (!r.ok) { main.prepend(el("p", { className: "summary", role: "alert", textContent: T.failed })); return; } }
  else { const a = el("a", { href: URL.createObjectURL(new Blob([sealed])), download: `${study.id}_${response.response_id.slice(0, 8)}.sayviq-response` }); document.body.append(a); a.click(); a.remove(); }
  unsent = false; main.replaceChildren(el("h1", { textContent: T.thanks, tabIndex: -1 }), el("p", { textContent: T.code }), el("p", { className: "code", textContent: response.response_id.slice(0, 16) })); main.querySelector("h1").focus(); }
addEventListener("beforeunload", (e) => { if (unsent) e.preventDefault(); }); draw(false);
