// The rules of a questionnaire in the language of browsers: which question is
// asked, and what a valid answer is (docs D56B). They are those of
// survey_rules.py, which has the last word: the program checks every response
// again when it comes back. tests/test_respondent_rules.py lets both judge the
// same random questionnaires and answers. No line here draws or stores anything.

const RATING = new Set(["likert5", "likert7", "rating_scale"]);
export const LIMITS = { short_text: 500, long_text: 2000 };           // characters
// What Python's str.strip() takes for a space; the browser's trim() differs.
const SPACE = "\\t-\\r\\x1c-\\x20\\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
const AROUND = new RegExp(`^[${SPACE}]+|[${SPACE}]+$`, "g");
// Control characters except the tab and the new line; halves of characters.
const CONTROL = /[\x00-\x08\x0b-\x1f\x7f]/gu, HALF = /[\ud800-\udfff]/gu;

// A variable may be called "constructor": only what was put there is read.
const has = (object, name) => Object.prototype.hasOwnProperty.call(object, name);
const read = (object, name) => (has(object, name) ? object[name] ?? null : null);
export const strip = (text) => text.replace(AROUND, "");
export const size = (text) => [...text].length;                       // as Python counts
export const isRating = (question) => RATING.has(question.kind);

export function codes(question) {
  return question.kind === "rating_scale"
    ? Object.keys(question.value_labels).map(Number).sort((a, b) => a - b)
    : Array.from({ length: Number(question.kind.slice(-1)) }, (_, i) => i + 1);
}

export class Invalid extends Error {
  constructor(question, reason) {
    super(`${question}: ${reason}`);
    this.question = question;
    this.reason = reason;
  }
}

// ------------------------------------------------------ which question is asked
export function visible(question, earlier) {
  const rule = question.condition;
  if (!rule) return true;
  const parent = read(earlier, rule.question);
  if (parent === null) return false;                    // also a question that was not asked
  const { operator, value } = rule;
  if (typeof value === "number" && typeof parent !== "number") return false;   // "do not know" is no score
  if (operator === "equals") return parent === value;
  if (operator === "not_equals") return parent !== value;
  if (typeof parent !== "number") return false;
  return operator === "greater" ? parent > value : parent < value;
}

// The questions that a person sees after these answers.
export function asked(questions, answers) {
  const earlier = {}, found = new Set();
  for (const question of questions) {
    const shown = visible(question, earlier);
    if (shown) found.add(question.key);
    earlier[question.key] = shown ? read(answers, question.key) : null;
  }
  return found;
}

// ------------------------------------------------------- what a valid answer is
// The answer as it is stored, or Invalid. An answer has one way to be written:
// a code and a number are numbers, a date is 2026-12-30, a text has no spaces
// around it, several answers stand in the order of the questionnaire.
export function clean(question, answer) {
  const { kind, key } = question;
  const wrong = (reason) => { throw new Invalid(key, reason); };
  if (answer === null || answer === undefined || (typeof answer === "string" && strip(answer) === "")
      || (kind === "multiple_choice" && Array.isArray(answer) && answer.length === 0)) {
    if (question.required) wrong("required");
    return answer === null || answer === undefined ? null : wrong("form");
  }
  if (RATING.has(kind)) {
    if (typeof answer === "string" && has(question.missing_options ?? {}, answer)) return answer;
    return typeof answer === "number" && codes(question).includes(answer) ? answer : wrong("code");
  }
  if (kind === "single_choice") {
    return typeof answer === "string" && question.options.includes(answer) ? answer : wrong("option");
  }
  if (kind === "multiple_choice") {
    if (!Array.isArray(answer) || new Set(answer.map(String)).size !== answer.length) wrong("distinct");
    if (answer.some((one) => typeof one !== "string" || !question.options.includes(one))) wrong("option");
    if (question.none_option && answer.includes(question.none_option) && answer.length > 1) wrong("none");
    const inOrder = question.options.filter((option) => answer.includes(option));
    return inOrder.every((option, place) => option === answer[place]) ? answer : wrong("form");
  }
  if (kind === "yes_no") return answer === "Yes" || answer === "No" ? answer : wrong("option");
  if (kind === "number") {
    return typeof answer === "number" && Number.isFinite(answer) && Math.abs(answer) <= 1e12 ? answer : wrong("number");
  }
  if (has(LIMITS, kind)) {
    if (typeof answer !== "string" || size(strip(answer)) > LIMITS[kind]) wrong("text");
    return typedText(answer) === answer ? answer : wrong("form");
  }
  if (kind === "date") return typeof answer === "string" && isDate(answer) ? answer : wrong("date");
  if (kind === "consent") return answer === true ? 1 : wrong("consent");
  return wrong("kind");
}

function isDate(text) {
  const parts = /^(\d{4})-(\d\d)-(\d\d)$/.exec(text);
  if (!parts || parts[1] === "0000") return false;
  const day = new Date(`${text}T00:00:00Z`);
  return !Number.isNaN(day.getTime()) && day.toISOString().startsWith(text);
}

// A whole response as it is stored: null for a question that was not asked.
export function response(questions, answers) {
  const known = new Set(questions.map((question) => question.key));
  for (const key of Object.keys(answers)) if (!known.has(key)) throw new Invalid(key, "unknown");
  const cleaned = {};
  for (const question of questions) {
    const given = read(answers, question.key);
    if (visible(question, cleaned)) cleaned[question.key] = clean(question, given);
    else if (given !== null) throw new Invalid(question.key, "not_asked");
    else cleaned[question.key] = null;
  }
  return cleaned;
}

// ----------------------------------------------------- from a field to an answer
// The answers to a question that allows several after one was ticked or
// unticked. "None of these" unticks the others, and any other unticks it.
export function choose(question, chosen, option, ticked) {
  const none = question.none_option;
  let kept = new Set((chosen ?? []).filter((one) => one !== option));
  if (ticked) {
    if (option === none) kept = new Set([option]);
    else { kept.delete(none); kept.add(option); }
  }
  return question.options.filter((one) => kept.has(one));
}

// A typed number: 12.5 and 12,5, also 12 500 with spaces between thousands.
// "1,250" on an English page can be a thousand or one and a quarter, and so can
// "1.250" on a Latvian one: the person is asked, nothing is guessed. sign: how
// the language of the page writes decimals.
export function typedNumber(text, sign = ".") {
  let written = strip(text).replace(/^[\u2212\u2013]/, "-");
  if (/^[+-]?\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?:[.,]\d+)?$/.test(written)) {
    written = written.replace(/[ \u00a0\u202f]/g, "");
  } else {
    const groups = /^[+-]?[1-9]\d{0,2}((?:([.,'\u2019])\d{3})+)([.,]\d+)?$/.exec(written);
    if (groups && (groups[2] !== sign || groups[1].length > 4 || groups[3])) return { reason: "thousands" };
  }
  if (!/^[+-]?(?:\d+[.,]?\d*|[.,]\d+)$/.test(written)) return { reason: "number" };
  return { value: Number(written.replace(",", ".")) };
}

// A typed text as it is kept: without spaces around it, and without characters
// that cannot be written (a paste can bring them; nobody types them).
export function typedText(text) {
  return strip(text.replace(/\r\n?/g, "\n").replace(HALF, "\ufffd").replace(CONTROL, " "));
}
