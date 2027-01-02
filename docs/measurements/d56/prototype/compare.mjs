// The same questionnaires and answers by both versions of the rules (prototype of docs D56A).
import { readFileSync } from "node:fs"; import { response, asked } from "./rules.mjs";
const v = JSON.parse(readFileSync(process.argv[2], "utf8")); let same = 0; const wrong = [];
const sorted = (o) => o && JSON.stringify(Object.entries(o).sort(([a], [b]) => a < b ? -1 : 1));
for (const one of v) { let mine = null, why = null; try { mine = response(one.questions, one.answers); } catch (e) { why = e.message; }
  const seen = one.asked && JSON.stringify([...asked(one.questions, one.answers)].sort()) === JSON.stringify(one.asked);
  if (sorted(mine) === sorted(one.cleaned) && (seen || mine === null)) same++; else wrong.push({ why, error: one.error, mine, theirs: one.cleaned, seen }); }
console.log(same, "of", v.length, "the same"); const kinds = {}; for (const w of wrong) { const k = `${w.why ?? "accepted"} | ${w.error ?? "accepted"} | asked ${w.seen}`.replace(/q\d+/g, "q"); kinds[k] = (kinds[k] ?? 0) + 1; } console.log(kinds);
