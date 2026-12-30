// The screens as the participant's page makes them, for tests/test_questionnaire_flow.py.
//   node tests/respondent_flow.mjs <cases.json> <told.json>
import { readFileSync, writeFileSync } from "node:fs";
import * as flow from "../respondent/flow.mjs";
import * as rules from "../respondent/rules.mjs";

const [, , from, to] = process.argv;
writeFileSync(to, JSON.stringify(JSON.parse(readFileSync(from, "utf8")).map(({ questions, presentation, people }) => {
  const all = flow.screens(questions, presentation);
  return {
    screens: all.map(({ way, page, items }) => [way, page, items.map((one) => one.key)]),
    groups: all.map((screen) => flow.groups(screen).map((group) => [group.scale, group.items.map((one) => one.key)])),
    open: people.map((answers) => flow.open(all, rules.asked(questions, answers))),
    alone: all.map((screen) => flow.goesOn(screen)),
  };
})));
