"""Random questionnaires and answers: what the program's own rules say of them (prototype of docs D56A)."""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from survey_storage import validate_questions, question_is_visible, _clean_answer, questions_asked
R = random.Random(int(sys.argv[2])); KINDS = ["likert5","likert7","single_choice","multiple_choice","yes_no","number","short_text","long_text","date","consent","rating_scale"]
WORDS = ["Never","Sometimes","Often","Always","Nekad","Bieži","Никогда","Часто","None of these","A, B","“quoted”","😀 smile"]
def question(i, before):
    k = R.choice(KINDS); q = {"key": f"q{i}", "prompt": f"Question {i}?", "kind": k, "required": R.random() < .4, "page": 1 + i // 4}
    if k in ("single_choice","multiple_choice"):
        q["options"] = R.sample(WORDS, R.randint(2, 6))
        if k == "multiple_choice" and R.random() < .4: q["none_option"] = R.choice(q["options"])
    if k == "rating_scale": q["value_labels"] = {str(c): R.choice(WORDS) + str(c) for c in sorted(R.sample(range(-3, 11), R.randint(2, 7)))}
    if k in ("likert5","likert7","rating_scale") and R.random() < .4: q["missing_options"] = {"DK": "Don't know", "PNA": "Prefer not"}
    if k == "consent": q["required"] = True
    parents = [p for p in before if p["kind"] in ("single_choice","yes_no","number","likert5","likert7","rating_scale")]
    if parents and R.random() < .5:
        p = R.choice(parents); numeric = p["kind"] in ("number","likert5","likert7","rating_scale"); op = R.choice(["equals","not_equals","greater","less"] if numeric else ["equals","not_equals"])
        value = R.choice(p["options"]) if p["kind"] == "single_choice" else R.choice(["Yes","No"]) if p["kind"] == "yes_no" else R.choice([3, 2.5, 0, -1]) if p["kind"] == "number" else int(R.choice(list(p.get("value_labels") or [1,2,3,4,5])))
        q["condition"] = {"question": p["key"], "operator": op, "value": value}; q["required"] = q["required"] and k != "consent"
    return q
JUNK = [None, "", "  ", "x", 0, 6, 8, -4, True, False, [], ["x"], "DK", "PNA", "3", "2.50", "1e3", ".5", "5.", "+7", "1e13", "nan", "inf", "0x10", "2026-02-30", "2026-12-31", "31.12.2026", "Yes", "yes", {"a": 1}, "a" * 501, "ж" * 2001, "😀" * 500, " text "]
def answer(q):
    if R.random() < .22: return R.choice(JUNK)
    k = q["kind"]
    if k in ("likert5","likert7","rating_scale"):
        c = R.choice(list(q["value_labels"]) if k == "rating_scale" else [str(n) for n in range(1, int(k[-1]) + 1)]); return R.choice([c, int(c), *q.get("missing_options", {})])
    if k == "single_choice": return R.choice(q["options"])
    if k == "multiple_choice": return R.sample(q["options"], R.randint(0, len(q["options"])))
    return {"yes_no": R.choice(["Yes","No"]), "number": R.choice(["12", 3, 2.5, "-1", "0", 7]), "short_text": "short", "long_text": "a\nlonger text", "date": "2026-10-05", "consent": True}[k]
out, made = [], 0
while len(out) < int(sys.argv[1]):
    before = []
    for i in range(R.randint(2, 14)): before.append(question(i, before))
    try: qs = validate_questions(before)
    except ValueError: continue
    made += 1
    for _ in range(12):
        a = {q["key"]: answer(q) for q in qs if R.random() < .93}; cleaned, error = {}, None
        try:
            for q in qs: cleaned[q["key"]] = _clean_answer(q, a.get(q["key"])) if question_is_visible(q, cleaned) else None
        except ValueError as e: error = str(e); cleaned = None
        try: seen = sorted(questions_asked(qs, a))
        except TypeError: seen = None
        out.append({"questions": qs, "answers": a, "cleaned": cleaned, "error": error, "asked": seen})
json.dump(out, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False); print(made, "questionnaires,", len(out), "sets of answers,", sum(v["cleaned"] is not None for v in out), "valid")
