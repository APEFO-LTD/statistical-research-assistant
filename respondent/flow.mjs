// From the questions and the way they are shown to a list of screens (docs D57).
// questionnaire_flow.py does the same for the program, and
// tests/test_questionnaire_flow.py holds the two equal. No line here draws or
// stores anything, knows an answer, or decides which question is asked.

const RATED = new Set(["likert5", "likert7", "rating_scale"]);

// Neighbours of one section on one page, as they were written.
export function blocks(questions) {
  const found = [];
  for (const question of questions) {
    const page = question.page || 1, section = question.section || "", last = found[found.length - 1];
    if (last && last.page === page && last.section === section) last.items.push(question);
    else found.push({ page, section, items: [question] });
  }
  return found;
}

// All screens, whoever answers: {way, page, items}.
export function screens(questions, presentation) {
  const found = [], own = new Map(Object.entries(presentation.sections));
  for (const { page, items } of blocks(questions)) {
    const way = own.get(items[0].key) ?? presentation.way, last = found[found.length - 1];
    if (way === "single") found.push(...items.map((one) => ({ way, page, items: [one] })));
    else if (way === "classic" && last && last.way === way && last.page === page) last.items.push(...items);
    else found.push({ way, page, items: [...items] });
  }
  return found;
}

// The places of the screens that ask this person something.
export const open = (all, asked) => all.flatMap(({ items }, place) => (items.some((one) => asked.has(one.key)) ? [place] : []));

// What makes two scales the same to a reader: codes, words and reasons.
function answers(question) {
  if (!RATED.has(question.kind)) return null;
  return JSON.stringify([question.kind, Object.entries(question.value_labels ?? {}).sort(([a], [b]) => (a < b ? -1 : 1)),
    question.min_label || "", question.max_label || "", Object.entries(question.missing_options ?? {})]);
}

// What is drawn together: in the compact way neighbours with the same answers.
export function groups(screen) {
  if (screen.way !== "compact") return screen.items.map((one) => ({ scale: false, items: [one] }));
  const runs = [];
  for (const question of screen.items) {
    const same = answers(question), last = runs[runs.length - 1];
    if (last && same !== null && last.same === same) last.items.push(question);
    else runs.push({ same, items: [question] });
  }
  return runs.map(({ items }) => ({ scale: items.length > 1, items }));
}

// Whether an answer ends this screen, so that the next one can come by itself.
export const goesOn = (screen) => screen.way === "single" && (RATED.has(screen.items[0].kind) || ["single_choice", "yes_no"].includes(screen.items[0].kind));
