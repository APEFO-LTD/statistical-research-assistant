// HPKE (RFC 9180), base mode, one message: DHKEM(P-256, HKDF-SHA256), HKDF-SHA256, AES-256-GCM, with the
// functions every browser has (WebCrypto). The program opens it with cryptography's hpke.Suite. Prototype of docs D56A.
const subtle = globalThis.crypto.subtle, text = new TextEncoder(), two = (n) => new Uint8Array([n >> 8, n & 255]);
const join = (...parts) => { const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0)); let at = 0; for (const p of parts) { out.set(p, at); at += p.length; } return out; };
const KEM = join(text.encode("KEM"), two(0x0010)), SUITE = join(text.encode("HPKE"), two(0x0010), two(0x0001), two(0x0002)), NOTHING = new Uint8Array(0);
async function hmac(key, data) { const k = await subtle.importKey("raw", key.length ? key : new Uint8Array(32), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]); return new Uint8Array(await subtle.sign("HMAC", k, data)); }
const extract = (suite, salt, label, ikm) => hmac(salt, join(text.encode("HPKE-v1"), suite, text.encode(label), ikm));
async function expand(suite, prk, label, info, size) { const full = join(two(size), text.encode("HPKE-v1"), suite, text.encode(label), info); let block = NOTHING, out = NOTHING;
  for (let i = 1; out.length < size; i++) { block = await hmac(prk, join(block, full, new Uint8Array([i]))); out = join(out, block); } return out.slice(0, size); }
export async function seal(publicKey, info, message) {
  const curve = { name: "ECDH", namedCurve: "P-256" }, theirs = await subtle.importKey("raw", publicKey, curve, false, []), mine = await subtle.generateKey(curve, true, ["deriveBits"]);
  const enc = new Uint8Array(await subtle.exportKey("raw", mine.publicKey)), dh = new Uint8Array(await subtle.deriveBits({ name: "ECDH", public: theirs }, mine.privateKey, 256));
  const shared = await expand(KEM, await extract(KEM, NOTHING, "eae_prk", dh), "shared_secret", join(enc, publicKey), 32);
  const context = join(new Uint8Array([0]), await extract(SUITE, NOTHING, "psk_id_hash", NOTHING), await extract(SUITE, NOTHING, "info_hash", info)), secret = await extract(SUITE, shared, "secret", NOTHING);
  const key = await subtle.importKey("raw", await expand(SUITE, secret, "key", context, 32), "AES-GCM", false, ["encrypt"]), iv = await expand(SUITE, secret, "base_nonce", context, 12);
  return join(enc, new Uint8Array(await subtle.encrypt({ name: "AES-GCM", iv }, key, message)));
}
