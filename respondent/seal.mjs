// A response becomes a file that only the researcher can open (docs D56B).
//
// HPKE, RFC 9180, base mode, one message: DHKEM(P-256, HKDF-SHA256),
// HKDF-SHA256, AES-256-GCM. Every calculation is one of the browser's own
// (WebCrypto); here they are only put in the order that the standard gives.
// tests/test_survey_keys.py compares each step with the published test vectors.
// The program opens the message with its library (survey_keys.py).

const bytes = (text) => new TextEncoder().encode(text);
const two = (number) => new Uint8Array([number >> 8, number & 255]);
const NOTHING = new Uint8Array(0);
const CURVE = { name: "ECDH", namedCurve: "P-256" };
const KEM = join(bytes("KEM"), two(0x0010));
const HPKE = join(bytes("HPKE"), two(0x0010), two(0x0001), two(0x0002));

function join(...parts) {
  const whole = new Uint8Array(parts.reduce((length, part) => length + part.length, 0));
  let at = 0;
  for (const part of parts) { whole.set(part, at); at += part.length; }
  return whole;
}

async function hmac(key, message) {
  const made = await crypto.subtle.importKey("raw", key.length ? key : new Uint8Array(32),
    { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return new Uint8Array(await crypto.subtle.sign("HMAC", made, message));
}

// LabeledExtract and LabeledExpand, RFC 9180, section 4.
const extract = (suite, salt, label, material) =>
  hmac(salt, join(bytes("HPKE-v1"), suite, bytes(label), material));

async function expand(suite, secret, label, info, length) {
  const labelled = join(two(length), bytes("HPKE-v1"), suite, bytes(label), info);
  let block = NOTHING, made = NOTHING;
  for (let count = 1; made.length < length; count++) {
    block = await hmac(secret, join(block, labelled, new Uint8Array([count])));
    made = join(made, block);
  }
  return made.slice(0, length);
}

// Encap and KeySchedule, sections 4.1 and 5.1: from the researcher's public
// key and a key pair that is used once, the key and the nonce of the message.
export async function schedule(publicKey, info, pair) {
  const theirs = await crypto.subtle.importKey("raw", publicKey, CURVE, false, []);
  const enc = new Uint8Array(await crypto.subtle.exportKey("raw", pair.publicKey));
  const dh = new Uint8Array(await crypto.subtle.deriveBits({ name: "ECDH", public: theirs }, pair.privateKey, 256));
  const shared = await expand(KEM, await extract(KEM, NOTHING, "eae_prk", dh), "shared_secret",
    join(enc, publicKey), 32);
  const context = join(new Uint8Array([0]), await extract(HPKE, NOTHING, "psk_id_hash", NOTHING),
    await extract(HPKE, NOTHING, "info_hash", info));
  const secret = await extract(HPKE, shared, "secret", NOTHING);
  return { enc, shared, key: await expand(HPKE, secret, "key", context, 32),
    nonce: await expand(HPKE, secret, "base_nonce", context, 12) };
}

export async function seal(publicKey, info, message, pair, additional = NOTHING) {
  const once = pair ?? await crypto.subtle.generateKey(CURVE, false, ["deriveBits"]);
  const { enc, key, nonce } = await schedule(publicKey, info, once);
  const made = await crypto.subtle.importKey("raw", key, "AES-GCM", false, ["encrypt"]);
  return join(enc, new Uint8Array(await crypto.subtle.encrypt(
    { name: "AES-GCM", iv: nonce, additionalData: additional }, made, message)));
}

// A browser offers encryption to pages from a file and over HTTPS only.
export const canSeal = () => Boolean(globalThis.crypto && crypto.subtle && crypto.getRandomValues);

export function toText(data) {                                       // base64url, RFC 4648
  let binary = "";
  for (let at = 0; at < data.length; at += 8192) binary += String.fromCharCode(...data.subarray(at, at + 8192));
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

export function fromText(text) {
  const binary = atob(text.replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(binary, (one) => one.charCodeAt(0));
}

const FULL = 2048;                              // steps, so that a length tells less; a long text still shows
export const newIdentifier = () =>
  [...crypto.getRandomValues(new Uint8Array(16))].map((one) => one.toString(16).padStart(2, "0")).join("");

// The day by the clock of this device; the hour is not written.
export function today(now = new Date()) {
  const [year, month, day] = [now.getFullYear(), now.getMonth() + 1, now.getDate()];
  return `${String(year).padStart(4, "0")}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
}

// The text of the file: sayviq-response.2.<collection>.<sealed>. It says in
// which form the questions were shown, which information was, and what was
// chosen (docs D57, D56C). Nothing about the device or the hour is in it.
export async function responseFile(study, answers, identifier, day) {
  const text = JSON.stringify({
    format: "sayviq-response", format_version: 2, collection: study.collection,
    questionnaire: study.questionnaire, response_id: identifier, completed_on: day,
    page: study.page, form: study.form, information: study.information, choices: study.choices, answers,
  });
  const plain = bytes(text), full = new Uint8Array(Math.ceil(plain.length / FULL) * FULL).fill(0x20);
  full.set(plain);
  const info = bytes(`sayviq-response/2 ${study.collection} ${study.questionnaire.fingerprint}`);
  return `sayviq-response.2.${study.collection}.${toText(await seal(fromText(study.key), info, full))}`;
}
