"""The key of a collection: what participants seal their answers for, and what
opens them (docs D56B).

- A collection has a key pair (P-256). The public half is in the page for
  participants, the private half stays with the researcher.
- A response is sealed with HPKE (RFC 9180, base mode, DHKEM(P-256,
  HKDF-SHA256), HKDF-SHA256, AES-256-GCM): in the browser by
  ``respondent/seal.mjs``, opened here by the library ``cryptography``.
- The private key is kept by the operating system (``secret_store``), never in
  a project, a backup, a questionnaire file or the page.
- **A copy under a password** is a file of its own: the key as a JWK
  (RFC 7517), locked as a JWE (RFC 7516) with PBES2-HS512+A256KW and A256GCM
  (RFC 7518). Other programs that know these standards open it too.

Nothing here invents a method: the order of the steps is that of the
standards, and the tests hold it against published vectors and against files
that other software made.
"""

from __future__ import annotations

import base64
import binascii
import json
import os
import re
import unicodedata

INFO = "sayviq-response/1 {collection} {fingerprint}"
PASSWORD_LEAST, PASSWORD_MOST = 12, 200         # characters
ROUNDS = 600_000                                # PBKDF2 with HMAC-SHA-512
ROUNDS_KNOWN = (100_000, 10_000_000)            # what a copy may ask for
ALG, ENC = "PBES2-HS512+A256KW", "A256GCM"
_ID = re.compile(r"[0-9a-f]{32}")
PUBLIC_BYTES, SEALED_LEAST = 65, 65 + 16


class KeyProblem(ValueError):
    """``qcol.key.<reason>``: a copy that cannot be read, a wrong password, a
    key of another collection."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


class NotOpened(ValueError):
    """The message was changed, or sealed for another key or collection."""


def to_text(data: bytes) -> str:
    """base64url without padding (RFC 4648), as the page writes it."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def from_text(text: str) -> bytes:
    """The bytes of a base64url text that is written in the one usual way."""
    try:
        data = base64.b64decode(text + "=" * (-len(text) % 4), altchars=b"-_", validate=True)
    except (binascii.Error, ValueError) as error:
        raise ValueError("not base64url") from error
    if to_text(data) != text:
        raise ValueError("not base64url")
    return data


# ---------------------------------------------------------------- key pairs
def new_key():
    from cryptography.hazmat.primitives.asymmetric import ec

    return ec.generate_private_key(ec.SECP256R1())


def public_text(key) -> str:
    """The public half as the page carries it: the point, uncompressed."""
    from cryptography.hazmat.primitives import serialization as s

    return to_text(key.public_key().public_bytes(s.Encoding.X962, s.PublicFormat.UncompressedPoint))


def _public(text: str):
    from cryptography.hazmat.primitives.asymmetric import ec

    return ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), from_text(text))


def _scalar(key) -> str:
    return to_text(key.private_numbers().private_value.to_bytes(32, "big"))


def _from_scalar(text: str):
    from cryptography.hazmat.primitives.asymmetric import ec

    data = from_text(text)
    if len(data) != 32:
        raise ValueError("not a P-256 key")
    return ec.derive_private_key(int.from_bytes(data, "big"), ec.SECP256R1())


# ----------------------------------------------------------------- messages
def _suite():
    from cryptography.hazmat.primitives import hpke

    return hpke.Suite(hpke.KEM.P256, hpke.KDF.HKDF_SHA256, hpke.AEAD.AES_256_GCM)


def info(collection: str, fingerprint: str) -> bytes:
    """What a message is bound to: this format, collection and content."""
    return INFO.format(collection=collection, fingerprint=fingerprint).encode("ascii")


def seal(public: str, bound: bytes, message: bytes) -> bytes:
    """As the page seals. The program needs it to try a key, and to make
    invented responses."""
    return _suite().encrypt(message, _public(public), info=bound)


def open_sealed(key, bound: bytes, sealed: bytes) -> bytes:
    from cryptography.exceptions import InvalidTag

    if len(sealed) < SEALED_LEAST:
        raise NotOpened("too short")
    try:
        return _suite().decrypt(sealed, key, info=bound)
    except (InvalidTag, ValueError) as error:
        raise NotOpened("changed, or sealed for another key") from error


def fits(key, public: str) -> bool:
    """Whether ``key`` opens what is sealed for ``public``. It is tried."""
    test, bound = os.urandom(32), b"sayviq key check"
    try:
        return open_sealed(key, bound, seal(public, bound, test)) == test
    except ValueError:
        return False


# ------------------------------------------- the copy of a key, by a password
def password_problem(password: str) -> str:
    """Why a password will not do: ``short``, ``long``, ``same`` or nothing."""
    if len(password) < PASSWORD_LEAST:
        return "short"
    if len(password) > PASSWORD_MOST:
        return "long"
    return "same" if len(set(password)) < 5 else ""


def _from_password(password: str, salt: bytes, rounds: int) -> bytes:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

    # The same letters give the same key, however a keyboard composes them.
    typed = unicodedata.normalize("NFC", password).encode("utf-8")
    return PBKDF2HMAC(hashes.SHA512(), 32, ALG.encode("ascii") + b"\x00" + salt, rounds).derive(typed)


def lock(key, password: str, collection: str) -> str:
    """The private key as a JWE under ``password``."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.keywrap import aes_key_wrap

    if password_problem(password):
        raise KeyProblem("password_" + password_problem(password))
    point = from_text(public_text(key))
    jwk = {"kty": "EC", "crv": "P-256", "x": to_text(point[1:33]), "y": to_text(point[33:]),
           "d": _scalar(key), "kid": collection, "use": "enc"}
    salt, content, nonce = os.urandom(16), os.urandom(32), os.urandom(12)
    header = to_text(json.dumps({"alg": ALG, "enc": ENC, "kid": collection, "cty": "jwk+json",
                                 "p2s": to_text(salt), "p2c": ROUNDS},
                                separators=(",", ":")).encode("ascii"))
    sealed = AESGCM(content).encrypt(nonce, json.dumps(jwk, separators=(",", ":")).encode("ascii"),
                                     header.encode("ascii"))
    wrapped = aes_key_wrap(_from_password(password, salt, ROUNDS), content)
    return ".".join((header, *map(to_text, (wrapped, nonce, sealed[:-16], sealed[-16:]))))


def unlock(locked: str, password: str):
    """The private key in a JWE, or a :class:`KeyProblem`: ``copy`` when it
    is not one that this program knows, ``password`` when it does not open."""
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.keywrap import InvalidUnwrap, aes_key_unwrap

    try:
        header, *parts = locked.split(".")
        wrapped, nonce, sealed, tag = map(from_text, parts)
        said = json.loads(from_text(header))
        salt, rounds = from_text(said["p2s"]), said["p2c"]
        known = (said["alg"], said["enc"]) == (ALG, ENC) and type(rounds) is int and \
            ROUNDS_KNOWN[0] <= rounds <= ROUNDS_KNOWN[1] and len(salt) >= 8 and \
            len(wrapped) == 40 and len(nonce) == 12 and len(tag) == 16 and "crit" not in said
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError) as error:
        raise KeyProblem("copy") from error
    if not known:
        raise KeyProblem("copy")
    try:
        content = aes_key_unwrap(_from_password(password[:PASSWORD_MOST], salt, rounds), wrapped)
        jwk = json.loads(AESGCM(content).decrypt(nonce, sealed + tag, header.encode("ascii")))
    except (InvalidUnwrap, InvalidTag) as error:
        raise KeyProblem("password") from error
    except ValueError as error:
        raise KeyProblem("copy") from error
    try:
        if (jwk["kty"], jwk["crv"]) != ("EC", "P-256"):
            raise ValueError("another kind of key")
        key = _from_scalar(jwk["d"])
        if from_text(public_text(key))[1:] != from_text(jwk["x"]) + from_text(jwk["y"]):
            raise ValueError("the halves do not belong together")
    except (ValueError, KeyError, TypeError) as error:
        raise KeyProblem("copy") from error
    return key


# ------------------------------------------------- kept by the operating system
def keep(collection: str, key) -> bool:
    """Give the key to the credential store of this computer. False: there is
    none, and the copy has to be opened each time."""
    import secret_store

    try:
        secret_store.set_collection_key(collection, _scalar(key))
        return kept(collection) is not None
    except (secret_store.SecretStoreUnavailable, OSError):
        return False


def kept(collection: str):
    """The key that this computer keeps, or None."""
    import secret_store

    try:
        text = secret_store.get_collection_key(collection)
        return _from_scalar(text) if text else None
    except (secret_store.SecretStoreUnavailable, OSError, ValueError):
        return None


def forget(collection: str) -> None:
    import secret_store

    try:
        secret_store.remove_collection_key(collection)
    except (secret_store.SecretStoreUnavailable, OSError):
        pass
