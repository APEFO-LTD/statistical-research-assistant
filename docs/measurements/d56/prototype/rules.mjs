// The rules of survey_storage.py in JavaScript: which question is asked, and what a valid answer is.
// A throwaway prototype of docs D56A. The program checks every response again with its own rules.
const RATING = new Set(["likert5", "likert7", "rating_scale"]);
const length = (text) => [...text].length;                       // characters, as Python counts them
export const codes = (q) => q.kind === "rating_scale" ? Object.keys(q.value_labels).map(Number).sort((a, b) => a - b)
  : Array.from({ length: Number(q.kind.slice(-1)) }, (_, i) => i + 1);

export function visible(q, earlier) {
  const rule = q.condition; if (!rule) return true;
  const parent = earlier[rule.question] ?? null, { operator, value } = rule; if (parent === null) return false;
  if (typeof value === "number" && typeof parent !== "number") return false;        // "Don't know" is no score
  if (operator === "equals") return same(parent, value);
  if (operator === "not_equals") return !same(parent, value);
  if (typeof parent !== "number") return false;
  return operator === "greater" ? parent > value : parent < value;
}
const same = (a, b) => typeof a === typeof b && a === b;

export function context(q, value) {
  if (value === null || value === undefined || value === "") return null;
  if (RATING.has(q.kind)) return /^\s*[+-]?\d+\s*$/.test(String(value)) ? parseInt(value, 10) : null;
  if (q.kind === "number") return decimal(value);
  return value;
}
const decimal = (value) => typeof value !== "boolean" && /^\s*[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?\s*$/.test(String(value)) ? Number(value) : null;

export function asked(questions, answers) {
  const earlier = {}, found = new Set();
  for (const q of questions) if (visible(q, earlier)) { found.add(q.key); earlier[q.key] = context(q, answers[q.key]); } else earlier[q.key] = null;
  return found;
}

export class Invalid extends Error { constructor(key, why) { super(`${key}: ${why}`); this.key = key; this.why = why; } }
export function clean(q, answer) {
  const wrong = (why) => { throw new Invalid(q.key, why); }, { kind } = q;
  if (answer === null || answer === undefined || (typeof answer === "string" && !answer.trim()) || (kind === "multiple_choice" && Array.isArray(answer) && !answer.length))
    return q.required ? wrong("required") : null;
  if (RATING.has(kind)) {
    if (typeof answer === "string" && answer in (q.missing_options ?? {})) return answer;
    return typeof answer !== "boolean" && codes(q).map(String).includes(String(answer)) ? Number(answer) : wrong("code");
  }
  if (kind === "single_choice") return typeof answer === "string" && q.options.includes(answer) ? answer : wrong("option");
  if (kind === "multiple_choice") {
    if (!Array.isArray(answer) || new Set(answer.map(String)).size !== answer.length) wrong("distinct");
    if (answer.some((v) => typeof v !== "string" || !q.options.includes(v))) wrong("option");
    return q.none_option && answer.includes(q.none_option) && answer.length > 1 ? wrong("none") : answer;
  }
  if (kind === "yes_no") return answer === "Yes" || answer === "No" ? answer : wrong("option");
  if (kind === "number") { const n = decimal(answer); return n === null || !Number.isFinite(n) || Math.abs(n) > 1e12 ? wrong("number") : n; }
  if (kind === "short_text" || kind === "long_text") return typeof answer === "string" && length(answer.trim()) <= (kind === "short_text" ? 500 : 2000) ? answer.trim() : wrong("text");
  if (kind === "date") {
    const m = typeof answer === "string" && /^(\d{4})-(\d\d)-(\d\d)$/.exec(answer.trim()); if (!m) wrong("date");
    const d = new Date(`${m[0]}T00:00:00Z`); return !Number.isNaN(d) && d.toISOString().startsWith(m[0]) && m[1] !== "0000" ? m[0] : wrong("date");
  }
  if (kind === "consent") return answer === true ? 1 : wrong("consent");
  return wrong("kind");
}
export function response(questions, answers) {
  const known = new Set(questions.map((q) => q.key)); for (const key of Object.keys(answers)) if (!known.has(key)) throw new Invalid(key, "unknown");
  const cleaned = {}; for (const q of questions) cleaned[q.key] = visible(q, cleaned) ? clean(q, answers[q.key]) : null;
  return cleaned;
}
