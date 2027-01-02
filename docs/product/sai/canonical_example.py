"""The one canonical SAI example: a mediation (Model 4) on synthetic data.

Every SAI document, mockup caption and presentation mode (Guided, Standard,
Expert) that shows "the same analysis" must show the numbers this script
computes with the program's own engine. Nothing here is real participant data.

    python docs/product/sai/canonical_example.py            # print the JSON
    python docs/product/sai/canonical_example.py --write    # refresh canonical_example.json

The specification is the one of the Stage 37 acceptance scenario
(``tests/test_stage37_master_acceptance.py``, the reviewer's reference values):
the v1 synthetic fixture (``tests/fixtures/stage37/generate_master_fixture.py``,
180 synthetic cases), complete cases on X, M, W and Y (n = 175), Model 4 with
X = SYN_LON_TOTAL, M = SYN_COPE_DIM1_MEAN, Y = SYN_WELL_0_100, no covariates,
percentile bootstrap with the engine's defaults (B = 5000, seed 37066, 95 %).
The design is cross-sectional: the result describes an association pattern,
never a causal effect.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = HERE / "canonical_example.json"


def compute() -> dict:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "tests" / "fixtures" / "stage37"))
    import pandas as pd

    import generate_master_fixture as fixture
    from process_models import ProcessSpec, fit_process

    with tempfile.TemporaryDirectory() as folder:
        csv, spec_path = fixture.generate(Path(folder))
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        raw = pd.read_csv(csv)
    names = {key: spec[key].split()[0] for key in ("X", "M", "W", "Y")}
    core = raw.dropna(subset=[names[k] for k in ("X", "M", "W", "Y")])
    model = ProcessSpec("4", names["X"], names["Y"], (names["M"],))
    result = fit_process(core, model)

    def estimate(key: str) -> dict:
        e = result.estimate(key)
        out = {"value": round(e.value, 4)}
        if e.p is not None:
            out["p"] = round(e.p, 4)
        if e.ci_low is not None:
            out["ci"] = [round(e.ci_low, 4), round(e.ci_high, 4)]
            out["ci_method"] = e.ci_method
        return out

    indirect = result.estimate("indirect:m0")
    return {
        "dataset": "tests/fixtures/stage37/generate_master_fixture.py (v1, synthetic, 180 cases)",
        "complete_cases_on": [names[k] for k in ("X", "M", "W", "Y")],
        "n": result.n,
        "model": "4",
        "x": names["X"], "m": names["M"], "y": names["Y"], "covariates": [],
        "bootstrap": {"resamples": model.resamples, "seed": model.seed, "level": model.level,
                      "interval": "percentile"},
        "a": estimate("a:m0"),
        "b": estimate("b:m0"),
        "direct_c_prime": estimate("direct"),
        "total_c": estimate("total"),
        "indirect_ab": estimate("indirect:m0"),
        "indirect_ci_excludes_zero": bool(indirect.excludes_zero),
        "design": "cross-sectional; associations only, no causal claim",
    }


def main() -> int:
    data = compute()
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if "--write" in sys.argv:
        OUT.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
