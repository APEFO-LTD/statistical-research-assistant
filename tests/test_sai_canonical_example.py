"""The canonical SAI example in the documents is the engine's own result.

``docs/product/sai/canonical_example.json`` is what every presentation mode
(Guided, Standard, Expert) and every SAI document shows for "the same
analysis". This test recomputes it with the engine and fails if the document
and the engine drift apart (IMPLEMENTATION_DECISIONS.md D1).
"""

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "product" / "sai"


class CanonicalExampleTests(unittest.TestCase):
    def test_the_documented_example_is_what_the_engine_computes(self):
        spec = importlib.util.spec_from_file_location("canonical_example", DOC / "canonical_example.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        documented = json.loads((DOC / "canonical_example.json").read_text(encoding="utf-8"))
        self.assertEqual(module.compute(), documented)

    def test_the_example_is_reported_as_suppression_not_partial_mediation(self):
        data = json.loads((DOC / "canonical_example.json").read_text(encoding="utf-8"))
        self.assertTrue(data["indirect_ci_excludes_zero"])
        self.assertLess(data["direct_c_prime"]["value"] * data["indirect_ab"]["value"], 0)
        self.assertIn("no causal claim", data["design"])


if __name__ == "__main__":
    unittest.main()
