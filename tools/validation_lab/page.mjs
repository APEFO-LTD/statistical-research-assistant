// The participant's side of the validation lab, with the page's own code: which questions are asked, what the page
// takes, and the sealed file. Reads {forms: [{questions, study, day, people: [{identifier, answers}]}]}.
import { readFileSync, writeFileSync } from "node:fs";
import * as rules from "../../respondent/rules.mjs";
import { responseFile } from "../../respondent/seal.mjs";

const [, , from, to] = process.argv;
const { forms } = JSON.parse(readFileSync(from, "utf8"));
const back = [];
for (const { questions, study, day, people } of forms) {
  const files = [], asked = [], refused = [];
  for (const { identifier, answers } of people) {
    asked.push([...rules.asked(questions, answers)]);
    try {
      const taken = rules.response(questions, answers);
      for (const [key, value] of Object.entries(taken)) if (value === null && (answers[key] ?? null) !== null) throw new Error(`${key} was lost`);
      files.push(await responseFile(study, answers, identifier, day));
    } catch (error) {
      refused.push(`${identifier}: ${error.message}`);
      files.push("");
    }
  }
  back.push({ files, asked, refused });
}
writeFileSync(to, JSON.stringify(back));
