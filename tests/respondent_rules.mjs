// What the page's rules say of the cases that tests/test_respondent_rules.py wrote.
import { readFileSync, writeFileSync } from "node:fs";
import * as rules from "../respondent/rules.mjs";

const [, , from, to] = process.argv;
const cases = JSON.parse(readFileSync(from, "utf8"));

function judged({ questions, answers }) {
  const seen = [...rules.asked(questions, answers)];
  try {
    return { seen, stored: rules.response(questions, answers) };
  } catch (error) {
    if (!(error instanceof rules.Invalid)) throw error;
    return { seen, question: error.question, reason: error.reason };
  }
}

writeFileSync(to, JSON.stringify({
  responses: cases.responses.map(judged),
  choices: cases.choices.map(({ question, steps }) => {
    let chosen = [];
    return steps.map(([option, ticked]) => (chosen = rules.choose(question, chosen, option, ticked)));
  }),
  numbers: cases.numbers.map((text) => rules.typedNumber(text)),
  comma: cases.numbers.map((text) => rules.typedNumber(text, ",")),
  spaces: Array.from({ length: 0x10000 }, (_, code) => code)
    .filter((code) => rules.strip(String.fromCharCode(code)) === ""),
  sizes: cases.texts.map((text) => rules.size(text)),
  texts: cases.texts.map((text) => rules.typedText(text)),
}));
