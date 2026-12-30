"""The key of a collection and the sealing of responses (docs D56B).

The steps of HPKE in the page are held against a published test vector; what
the page seals is opened by the library of the program, and nothing else opens
it. The copy of a key is opened by a second program (WebCrypto in node), and
the program opens one that another software made.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import secret_store  # noqa: E402
import survey_keys as keys  # noqa: E402

NODE = shutil.which("node")
FIXTURES = ROOT / "tests" / "fixtures"
PASSWORD = "četri vārdi pēc kārtas"
COLLECTION = "0123456789abcdef" * 2


def page(**ask) -> dict:
    """What ``respondent/seal.mjs`` answers."""
    with tempfile.TemporaryDirectory() as folder:
        there, back = Path(folder) / "ask.json", Path(folder) / "told.json"
        there.write_text(json.dumps(ask), encoding="utf-8")
        subprocess.run([NODE, str(ROOT / "tests" / "respondent_seal.mjs"), str(there), str(back)],
                       check=True, capture_output=True, timeout=120)
        return json.loads(back.read_text(encoding="utf-8"))


class FakeStore:
    """A credential store of an operating system, for the tests."""

    def __init__(self):
        self.kept: dict[str, str] = {}

    def set(self, target, secret):
        self.kept[target] = secret

    def get(self, target):
        return self.kept.get(target)

    def remove(self, target):
        return self.kept.pop(target, None) is not None


@unittest.skipUnless(NODE, "node is not installed")
class PageSealsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vector = json.loads((FIXTURES / "hpke_vector.json").read_text(encoding="utf-8"))
        cls.key = keys.new_key()
        cls.messages = [os.urandom(size) for size in (0, 1, 15, 16, 17, 2048, 70_000)]
        cls.told = page(vector=cls.vector, seal=[
            {"key": keys.public_text(cls.key), "info": b"sayviq".hex(), "message": m.hex()}
            for m in cls.messages])

    def test_every_step_is_that_of_the_published_vector(self):
        made, wanted = self.told["vector"], self.vector
        for name in ("enc", "shared_secret", "key", "base_nonce"):
            self.assertEqual(made[name], wanted[name], name)
        self.assertEqual(made["ct"], wanted["enc"] + wanted["encryptions"][0]["ct"])

    def test_the_library_of_the_program_opens_the_vector_s_message(self):
        """The same keys and the same message without additional data, which
        the library does not take."""
        from cryptography.hazmat.primitives.asymmetric import ec

        key = ec.derive_private_key(int(self.vector["skRm"], 16), ec.SECP256R1())
        self.assertEqual(
            keys.open_sealed(key, bytes.fromhex(self.vector["info"]), bytes.fromhex(self.told["vector"]["without"])),
            bytes.fromhex(self.vector["encryptions"][0]["pt"]))

    def test_messages_of_every_length(self):
        for message, sealed in zip(self.messages, self.told["sealed"], strict=True):
            self.assertEqual(keys.open_sealed(self.key, b"sayviq", keys.from_text(sealed)), message)

    def test_an_identifier_is_random_and_a_day_has_no_hour(self):
        found = page(days=["2026-01-05T00:30:00", "2026-12-31T23:59:59"])
        self.assertEqual(len(set(found["identifiers"])), 50)
        for identifier in found["identifiers"]:
            self.assertRegex(identifier, r"^[0-9a-f]{32}$")
        self.assertEqual(found["days"], ["2026-01-05", "2026-12-31"])


class OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = keys.new_key()
        cls.bound = keys.info(COLLECTION, "f" * 64)
        cls.sealed = keys.seal(keys.public_text(cls.key), cls.bound, b"answers")

    def test_only_this_key_and_this_study_open_it(self):
        self.assertEqual(keys.open_sealed(self.key, self.bound, self.sealed), b"answers")
        for key, bound in ((keys.new_key(), self.bound), (self.key, keys.info(COLLECTION, "e" * 64)),
                           (self.key, keys.info("0" * 32, "f" * 64)), (self.key, b"")):
            with self.assertRaises(keys.NotOpened):
                keys.open_sealed(key, bound, self.sealed)

    def test_one_changed_byte_anywhere_and_it_does_not_open(self):
        for place in range(len(self.sealed)):
            changed = bytearray(self.sealed)
            changed[place] ^= 1
            with self.assertRaises(keys.NotOpened, msg=str(place)):
                keys.open_sealed(self.key, self.bound, bytes(changed))
        for cut in (self.sealed[:-1], self.sealed[1:], self.sealed + b"\0", b"", os.urandom(200)):
            with self.assertRaises(keys.NotOpened):
                keys.open_sealed(self.key, self.bound, cut)

    def test_the_same_message_is_never_sealed_alike(self):
        again = keys.seal(keys.public_text(self.key), self.bound, b"answers")
        self.assertNotEqual(again, self.sealed)

    def test_a_key_is_tried(self):
        self.assertTrue(keys.fits(self.key, keys.public_text(self.key)))
        self.assertFalse(keys.fits(keys.new_key(), keys.public_text(self.key)))
        self.assertFalse(keys.fits(self.key, "AAAA"))

    def test_base64url_has_one_way(self):
        self.assertEqual(keys.from_text(keys.to_text(b"\xff\xfe\xfd\xfc")), b"\xff\xfe\xfd\xfc")
        for text in ("__79_B", "//79/A", "__79 _A", "__79_A==", "é", "A"):
            with self.assertRaises(ValueError, msg=text):
                keys.from_text(text)


class CopyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = keys.new_key()
        cls.locked = keys.lock(cls.key, PASSWORD, COLLECTION)

    def reason(self, locked, password=PASSWORD) -> str:
        with self.assertRaises(keys.KeyProblem) as caught:
            keys.unlock(locked, password)
        return caught.exception.reason

    def test_the_copy_gives_the_key_back(self):
        opened = keys.unlock(self.locked, PASSWORD)
        self.assertTrue(keys.fits(opened.key, keys.public_text(self.key)))
        self.assertEqual((opened.collection, opened.about), (COLLECTION, {}))
        # The same letters, composed in another way by another keyboard.
        self.assertNotEqual(unicodedata.normalize("NFD", PASSWORD), PASSWORD)
        self.assertTrue(keys.fits(keys.unlock(self.locked, unicodedata.normalize("NFD", PASSWORD)).key,
                                  keys.public_text(self.key)))

    def test_a_wrong_password_does_not(self):
        for password in ("", PASSWORD[:-1], PASSWORD + " ", PASSWORD.upper()):
            self.assertEqual(self.reason(self.locked, password), "password", password)

    def test_nothing_readable_is_in_it(self):
        scalar = keys._scalar(self.key)
        self.assertNotIn(scalar, self.locked)
        for part in self.locked.split("."):
            self.assertNotIn(keys.from_text(scalar), keys.from_text(part))
            self.assertNotIn(b'"d"', keys.from_text(part))

    def test_a_damaged_copy_is_refused(self):
        parts = self.locked.split(".")
        for place in range(1, 5):
            data = bytearray(keys.from_text(parts[place]))
            data[0] ^= 1
            changed = [*parts[:place], keys.to_text(bytes(data)), *parts[place + 1:]]
            self.assertEqual(self.reason(".".join(changed)), "password", place)
        for text in ("", "a.b.c.d.e", ".".join(parts[:4]), self.locked + ".AA", "{}", "....", "é" * 40):
            self.assertEqual(self.reason(text), "copy", text)

    def test_a_copy_cannot_ask_for_less_or_for_ever(self):
        header = json.loads(keys.from_text(self.locked.split(".")[0]))
        for changed in ({"p2c": 1}, {"p2c": 10 ** 12}, {"p2c": "600000"}, {"p2c": True}, {"alg": "none"},
                        {"alg": "dir"}, {"enc": "A128GCM"}, {"p2s": "AA"}, {"crit": ["x"]}):
            forged = keys.to_text(json.dumps({**header, **changed}).encode())
            self.assertEqual(self.reason(".".join((forged, *self.locked.split(".")[1:]))), "copy", str(changed))

    def test_a_password_has_to_be_long_enough(self):
        for password, reason in (("short", "short"), ("a" * 40, "same"), ("x1" * 200, "long"), (PASSWORD, "")):
            self.assertEqual(keys.password_problem(password), reason)
        with self.assertRaises(keys.KeyProblem):
            keys.lock(self.key, "short", COLLECTION)

    def test_a_copy_that_other_software_made(self):
        made = json.loads((FIXTURES / "key_copy_by_jose.json").read_text(encoding="utf-8"))
        self.assertEqual(keys._scalar(keys.unlock(made["locked"], made["password"]).key), made["d"])

    def test_a_whole_copy_of_format_2_that_other_software_made(self):
        """With all that stands beside the key in the locked part (docs D56B.1)."""
        import survey_collection as sc

        made = json.loads((FIXTURES / "key_copy_2_by_jose.json").read_text(encoding="utf-8"))
        copy = sc.read_copy(json.dumps(made["file"]).encode())
        self.assertEqual((keys._scalar(copy.open(made["password"])), copy.protected), (made["d"], True))
        made["file"]["collection"]["created_on"] = "2026-12-30"
        with self.assertRaises(keys.KeyProblem) as caught:
            sc.read_copy(json.dumps(made["file"]).encode()).open(made["password"])
        self.assertEqual(caught.exception.reason, "changed")

    @unittest.skipUnless(NODE, "node is not installed")
    def test_another_program_opens_the_copy(self):
        about = {"format": "sayviq-key", "format_version": 2, "title": "Miers pirms eksāmena"}
        whole = keys.lock(self.key, PASSWORD, COLLECTION, about)
        jwk, inside = page(opened=[{"locked": one, "password": PASSWORD} for one in (self.locked, whole)])["opened"]
        for key in (jwk, inside.pop("key")):
            self.assertEqual((key["kty"], key["crv"], key["kid"], key["d"]),
                             ("EC", "P-256", COLLECTION, keys._scalar(self.key)))
        self.assertEqual(inside, about)


class StoreTests(unittest.TestCase):
    def test_the_operating_system_keeps_it(self):
        store, key = FakeStore(), keys.new_key()
        with mock.patch.object(secret_store, "_BACKEND", store):
            self.assertIsNone(keys.kept(COLLECTION))
            self.assertTrue(keys.keep(COLLECTION, key))
            self.assertEqual(list(store.kept), [f"StatisticalResearchAssistant/collection/{COLLECTION}"])
            self.assertTrue(keys.fits(keys.kept(COLLECTION), keys.public_text(key)))
            keys.forget(COLLECTION)
            self.assertIsNone(keys.kept(COLLECTION))

    @unittest.skipUnless(sys.platform == "win32", "the Credential Manager of Windows")
    def test_the_real_credential_manager_of_windows(self):
        """No stand-in: a key is kept, read by another program, exchanged for
        another one, and gone. The name belongs to this test alone."""
        name, first, second = os.urandom(16).hex(), keys.new_key(), keys.new_key()
        other = lambda: subprocess.run([sys.executable, "-c", "import sys, secret_store; print(secret_store.get_collection_key(sys.argv[1]))", name],  # noqa: E731
                                       cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        with mock.patch.object(secret_store, "_BACKEND", secret_store._WindowsCredentials()):
            self.addCleanup(secret_store._WindowsCredentials().remove, secret_store._collection(name))
            self.assertIsNone(keys.kept(name))
            for key in (first, second):
                self.assertTrue(keys.keep(name, key))
                self.assertTrue(keys.fits(keys.kept(name), keys.public_text(key)))
                self.assertEqual(other(), keys._scalar(key))
            keys.forget(name)
            self.assertIsNone(keys.kept(name))
            self.assertEqual(other(), "None")

    def test_without_a_store_it_is_not_kept_anywhere(self):
        with mock.patch.object(secret_store, "backend", side_effect=secret_store.SecretStoreUnavailable):
            self.assertFalse(keys.keep(COLLECTION, keys.new_key()))
            self.assertIsNone(keys.kept(COLLECTION))
            keys.forget(COLLECTION)

    def test_a_name_is_an_identifier(self):
        for name in ("", "../x", "A" * 32, "0" * 31):
            with self.assertRaises(ValueError):
                secret_store.set_collection_key(name, "x")


if __name__ == "__main__":
    unittest.main()
