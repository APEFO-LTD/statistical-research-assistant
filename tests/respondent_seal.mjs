// Seals what tests/test_survey_keys.py and others ask for, as the page does.
import { readFileSync, writeFileSync } from "node:fs";
import * as page from "../respondent/seal.mjs";

const [, , from, to] = process.argv;
const { vector, seal = [], files = [], opened = [], days = [] } = JSON.parse(readFileSync(from, "utf8"));
const hex = (text) => Uint8Array.from(text.match(/../g) ?? [], (two) => parseInt(two, 16));
const toHex = (data) => Buffer.from(data).toString("hex");
const curve = { name: "ECDH", namedCurve: "P-256" };
const back = {};

if (vector) {
  const point = hex(vector.pkEm), jwk = { kty: "EC", crv: "P-256", x: page.toText(point.slice(1, 33)),
    y: page.toText(point.slice(33)), ext: true };
  const pair = { publicKey: await crypto.subtle.importKey("jwk", jwk, curve, true, []),
    privateKey: await crypto.subtle.importKey("jwk", { ...jwk, d: page.toText(hex(vector.skEm)) }, curve, false,
      ["deriveBits"]) };
  const made = await page.schedule(hex(vector.pkRm), hex(vector.info), pair), first = vector.encryptions[0];
  back.vector = { enc: toHex(made.enc), shared_secret: toHex(made.shared), key: toHex(made.key),
    base_nonce: toHex(made.nonce), ct: toHex(await page.seal(hex(vector.pkRm), hex(vector.info), hex(first.pt), pair,
      hex(first.aad))), without: toHex(await page.seal(hex(vector.pkRm), hex(vector.info), hex(first.pt), pair)) };
}
back.sealed = await Promise.all(seal.map(async ({ key, info, message }) => page.toText(
  await page.seal(page.fromText(key), hex(info), hex(message)))));
back.files = [];
for (const { study, answers, identifier, day } of files) {
  back.files.push(await page.responseFile(study, answers, identifier ?? page.newIdentifier(), day ?? page.today()));
}
// The copy of a key, opened with nothing but the functions of WebCrypto.
back.opened = await Promise.all(opened.map(async ({ locked, password }) => {
  const [header, wrapped, nonce, sealed, tag] = locked.split("."), said = JSON.parse(Buffer.from(header, "base64url"));
  const salt = Buffer.concat([Buffer.from(said.alg), Buffer.from([0]), Buffer.from(said.p2s, "base64url")]);
  const typed = await crypto.subtle.importKey("raw", new TextEncoder().encode(password), "PBKDF2", false, ["deriveKey"]);
  const outer = await crypto.subtle.deriveKey({ name: "PBKDF2", hash: "SHA-512", salt, iterations: said.p2c }, typed,
    { name: "AES-KW", length: 256 }, false, ["unwrapKey"]);
  const inner = await crypto.subtle.unwrapKey("raw", Buffer.from(wrapped, "base64url"), outer, "AES-KW", "AES-GCM",
    false, ["decrypt"]);
  return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM",
    iv: Buffer.from(nonce, "base64url"), additionalData: Buffer.from(header) }, inner,
  Buffer.concat([Buffer.from(sealed, "base64url"), Buffer.from(tag, "base64url")]))));
}));
back.identifiers = Array.from({ length: 50 }, () => page.newIdentifier());
back.days = days.map((moment) => page.today(new Date(moment)));
writeFileSync(to, JSON.stringify(back));
