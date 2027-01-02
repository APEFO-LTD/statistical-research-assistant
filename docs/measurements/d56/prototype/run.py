"""Everything that docs/measurements/d56/README.md reports, on this computer only (prototype of docs D56A).

    python docs/measurements/d56/prototype/run.py [axe.min.js]

Needs node with Playwright (NODE_PATH) and the program's own libraries. Every answer is invented. The box
listens on 127.0.0.1 for the length of the run and keeps its files in a temporary folder.
"""
import glob, gzip, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE)]
import survey_storage as ss  # noqa: E402
from cryptography.exceptions import InvalidTag  # noqa: E402
from cryptography.hazmat.primitives import hpke, serialization as s  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import ec  # noqa: E402
from make_page import page  # noqa: E402

BOX = "http://127.0.0.1:8765/s1"
SUITE = hpke.Suite(hpke.KEM.P256, hpke.KDF.HKDF_SHA256, hpke.AEAD.AES_256_GCM)
agree = {str(i): t for i, t in enumerate(("Strongly disagree", "Disagree", "Neither", "Agree", "Strongly agree"), 1)}
Q = [{"key": "consent", "prompt": "I have read the information about the study and agree to take part.", "kind": "consent", "required": True, "page": 1},
     {"key": "programme", "prompt": "What do you study?", "kind": "single_choice", "options": ["Business", "Engineering", "Social sciences", "Something else"], "required": True, "page": 2},
     {"key": "other", "prompt": "Which programme?", "kind": "short_text", "required": True, "page": 2, "condition": {"question": "programme", "operator": "equals", "value": "Something else"}},
     {"key": "works", "prompt": "Do you have a job beside your studies?", "kind": "yes_no", "required": True, "page": 2},
     {"key": "hours", "prompt": "How many hours a week do you work?", "kind": "number", "required": False, "page": 2, "condition": {"question": "works", "operator": "equals", "value": "Yes"}},
     {"key": "tired", "prompt": "What makes long hours hard?", "kind": "long_text", "required": False, "page": 2, "condition": {"question": "hours", "operator": "greater", "value": 20}},
     {"key": "sources", "prompt": "Where did you look for literature last month?", "kind": "multiple_choice", "options": ["University library", "Academic search engine", "Open-access journals", "None of these"], "none_option": "None of these", "required": True, "page": 3},
     *[{"key": f"calm_{i}", "prompt": t, "kind": "rating_scale", "value_labels": agree, "missing_options": {"DK": "I do not know", "PNA": "I prefer not to answer"}, "required": True, "page": 3, "scale_id": "calm", "reverse_scored": i == 3} for i, t in enumerate(("I slept well before the last examination.", "I knew what to expect.", "I was afraid to fail."), 1)],
     {"key": "examined", "prompt": "When was the last examination?", "kind": "date", "required": False, "page": 4}, {"key": "sure", "prompt": "How sure are you of your answers?", "kind": "likert7", "min_label": "not at all", "max_label": "completely", "required": True, "page": 4}]


def node(*arguments) -> str:
    env = {**os.environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()}
    done = subprocess.run(["node", *map(str, arguments)], capture_output=True, text=True, env=env, cwd=HERE, encoding="utf-8")
    if done.returncode: raise SystemExit(done.stderr[-2000:])
    return done.stdout.strip()


def opened(definition, about, key, name: str | None, sealed: bytes) -> tuple[str, dict]:
    """A sealed response, checked by the program's own rules: (identifier, clean answers)."""
    r = json.loads(SUITE.decrypt(sealed, key, info=f"sayviq-response/1 s1 {about['fingerprint']}".encode()))
    if r.get("format") != "sayviq-response" or r.get("format_version") != 1: raise ValueError("this format is not known")
    if r["questionnaire"] != about: raise ValueError("answers to another version")
    if name and r["response_id"] != name: raise ValueError("the identifier inside is another one")
    answers, clean = r["answers"], {}
    if set(answers) - {q["key"] for q in definition.questions}: raise ValueError("unknown questions")
    for q in definition.questions:
        given = answers.get(q["key"])
        if ss.question_is_visible(q, clean): clean[q["key"]] = ss._clean_answer(q, True if q["kind"] == "consent" and given == 1 else given)
        elif given is not None: raise ValueError(f"an answer to {q['key']}, which was not asked")
        else: clean[q["key"]] = None
    return r["response_id"], clean


def changed(key, info: bytes, sealed: bytes) -> str:
    """The same message with one byte changed, at every place in turn: none may open."""
    opened = 0
    for place in range(len(sealed)):
        other = bytearray(sealed); other[place] ^= 1
        try: SUITE.decrypt(bytes(other), key, info=info); opened += 1
        except (InvalidTag, ValueError): pass
    return f"{opened} of {len(sealed)} opened"


def ask(path="", method="GET", data=None) -> tuple[int, bytes]:
    try:
        with urllib.request.urlopen(urllib.request.Request(BOX + path, method=method, data=data, headers={"Authorization": "Bearer test-secret"})) as answer: return answer.status, answer.read()
    except urllib.error.HTTPError as error: return error.code, b""


def main() -> None:
    with tempfile.TemporaryDirectory() as made:
        folder, store = Path(made), Path(made) / "store"; store.mkdir()
        for seed in (1, 2, 3):
            print("rules:", subprocess.run([sys.executable, HERE / "vectors.py", "24000", str(seed), folder / "v.json"], capture_output=True, text=True, check=True).stdout.strip(), "|", node("compare.mjs", folder / "v.json").replace("\n", " "))
        survey = ss.get_survey(store, getattr(created := ss.create_survey(store, "An invented survey of students", "This is a test with invented answers. No person is asked. Taking part is voluntary; you can stop at any time.", Q), "survey_id", created))
        key = ec.generate_private_key(ec.SECP256R1()); public = key.public_key().public_bytes(s.Encoding.X962, s.PublicFormat.UncompressedPoint)
        about = {"identity": survey.family, "version": survey.version, "fingerprint": ss.fingerprint(survey.title, survey.description, list(survey.questions))}
        for name, box in (("offline", ""), ("online", BOX)): (folder / f"{name}.html").write_text(page(survey, about, public, "s1", box), encoding="utf-8")
        whole = (folder / "offline.html").read_bytes(); print("page:", len(whole), "bytes,", len(gzip.compress(whole)), "compressed")
        for name, seen in json.loads(node("browser.js", folder, *sys.argv[1:2])).items(): print("browser:", name, seen)
        for file in sorted(glob.glob(str(folder / "*.sayviq-response"))):
            ss.submit_response(store, survey.survey_id, {**opened(survey, about, key, None, Path(file).read_bytes())[1], "consent": True})
        print("a row in the program:", ss.response_table(store, survey.survey_id).frame.iloc[-1].drop("response_id").to_dict())
        box = subprocess.Popen([sys.executable, HERE / "box.py", folder / "box"])
        try:
            time.sleep(1); print("box:", node("respondents.mjs", 500, folder).replace("\n", " ")); want = json.loads((folder / "expected.json").read_text(encoding="utf-8"))
            start, got, refused = time.time(), {}, {}
            for name in json.loads(ask()[1]):
                try: got[name] = opened(survey, about, key, name, ask("/" + name)[1])[1]
                except Exception as error: refused[want["bad"].get(name, name)] = f"{type(error).__name__}: {error}"[:80]
            print("import:", len(got), "responses in", round(time.time() - start, 2), "s, the same as answered:", got == want["expected"])
            for what, why in refused.items(): print("  refused:", what, "|", why)
            print("with one byte changed:", changed(key, f"sayviq-response/1 s1 {about['fingerprint']}".encode(), ask("/" + next(iter(got)))[1]))
            blob = b"".join(path.read_bytes() for path in (folder / "box").iterdir()); print("answers that can be read in the box:", [w for w in ("Māksla", "University", "calm_1", "consent") if w.encode() in blob], "| not refused:", set(want["bad"].values()) - set(refused))
            for name in got: ask("/" + name, "DELETE")
            print("left in the box:", len(json.loads(ask()[1])), "(the refused ones)"); ask("/close", "POST", b""); print("after closing:", ask("/" + "0" * 32, "PUT", b"x" * 200)[0])
        finally: box.terminate(); box.wait()


if __name__ == "__main__": main()
