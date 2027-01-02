"""How often do the intervals of the effect sizes hold the true value? (docs D55)

A 95 % interval should hold it in 95 of 100 samples. This tool draws samples
from populations whose effect is known, asks ``effect_intervals`` for the
interval of each and counts. For the two rank-biserial correlations it also
counts the usual interval (Fisher's z with the variance that holds when there
is no difference), which was not taken because of these numbers.

    python tools/measure_effect_intervals.py             # writes the result, about a minute
    python tools/measure_effect_intervals.py --quick     # a tenth of the samples, writes nothing

The seeds are fixed. ``docs/measurements/d55/README.md`` explains the result.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TARGET = ROOT / "docs" / "measurements" / "d55" / "effect_intervals.json"
SAMPLES, CUTS = 1200, np.array([-1.0, -0.3, 0.4, 1.2])      # an item with five answers


# --------------------------------------------------- the interval not taken
def usual_two(share: float, n1: int, n2: int):
    r = 2 * share - 1
    if abs(r) >= 1:
        return None
    half = 1.96 * math.sqrt((n1 + n2 + 1) / (3 * n1 * n2))
    return tuple(math.tanh(math.atanh(r) + side * half) for side in (-1, 1))


def usual_signed(share: float, n: int):
    r = 2 * share - 1
    if abs(r) >= 1:
        return None
    half = 1.96 * math.sqrt((2 * n ** 3 + 3 * n ** 2 + n) / 6) / ((n * n + n) / 2)
    return tuple(math.tanh(math.atanh(r) + side * half) for side in (-1, 1))


# ------------------------------------------------------------- one scenario
def _two_groups(rng, kind, shift, n1, n2):
    from scipy import stats

    def draw(middle, n):
        z = rng.normal(middle, 1, n)
        return {"normal": z, "five answers": np.searchsorted(CUTS, z).astype(float),
                "lognormal": np.exp(1.2 * z)}[kind]

    if kind == "five answers":
        chance = [np.diff([0, *stats.norm.cdf(CUTS - middle), 1]) for middle in (shift, 0)]
        above = sum(chance[0][i] * (chance[1][:i].sum() + chance[1][i] / 2) for i in range(5))
    else:
        above = float(stats.norm.cdf(shift / math.sqrt(2)))
    return 2 * above - 1, lambda: (draw(shift, n1), draw(0, n2))


def rank_two(rng, samples, kind, shift, n1, n2):
    import effect_intervals as ei

    truth, pair = _two_groups(rng, kind, shift, n1, n2)
    for _ in range(samples):
        a, b = pair()
        share = float((np.sign(a[:, None] - b[None, :]) / 2 + 0.5).mean())
        yield truth, ei.rank_biserial(a, b), usual_two(share, n1, n2)


def rank_signed(rng, samples, kind, shift, n):
    import effect_intervals as ei

    def draw(count):
        if kind == "skewed":
            return rng.exponential(1, count) - 1 + shift
        z = rng.normal(shift, 1, count)
        return np.round(1.5 * z) if kind == "rounded" else z

    big = np.sort(draw(6000))                   # the population, by a large sample
    big = big[big != 0]
    truth = 1 - float((np.searchsorted(big, -big, "left") +
                       np.searchsorted(big, -big, "right")).mean()) / len(big)
    for _ in range(samples):
        d = draw(n)
        d = d[d != 0]
        if len(d) < 3:
            continue
        yield truth, ei.rank_biserial_paired(d), usual_signed(ei.signed_share(d), len(d))


def hedges(rng, samples, kind, delta, n1, n2):
    import effect_intervals as ei

    spread = 2.0 if kind == "SD twice as large" else 1.0
    # δ is defined by a common SD; without one the pooled SD of the design stands for it.
    common = math.sqrt(((n1 - 1) * spread ** 2 + (n2 - 1)) / (n1 + n2 - 2))
    for _ in range(samples):
        a, b = rng.normal(delta * common, spread, n1), rng.normal(0, 1, n2)
        pooled = math.sqrt(((n1 - 1) * a.var(ddof=1) + (n2 - 1) * b.var(ddof=1)) / (n1 + n2 - 2))
        yield delta, ei.standardized_two(a.mean() - b.mean(), pooled, n1, n2), None


def cohen_one(rng, samples, kind, delta, n):
    import effect_intervals as ei

    for _ in range(samples):
        x = rng.normal(delta, 1, n) if kind == "normal" else \
            (rng.exponential(1, n) - 1) + delta
        yield delta, ei.standardized_one(x.mean(), x.std(ddof=1), n), None


def eta(rng, samples, kind, share, n):
    import effect_intervals as ei

    between = math.sqrt(share / (1 - share) * 1.5)          # variance of −x, 0, x is 2x²/3
    means, spreads = np.array([-between, 0, between]), np.array(
        [1.0, 1.0, 1.0] if kind == "equal variances" else [0.6, 1.0, 1.28])
    for _ in range(samples):
        groups = rng.normal(means[:, None], spreads[:, None], (3, n))
        inside = groups.var(axis=1, ddof=1).mean()
        f = n * groups.mean(axis=1).var(ddof=1) / inside
        yield share, ei.eta_squared(f, 2, 3 * n - 3, 3 * n), None


def cramer(rng, samples, size, v, n):
    import effect_intervals as ei

    table = np.full((size, size), 1 / size ** 2) * (1 - v) + np.eye(size) / size * v
    for _ in range(samples):
        counts = rng.multinomial(n, table.ravel()).reshape(size, size).astype(float)
        rows, columns = counts.sum(axis=1), counts.sum(axis=0)
        if (rows == 0).any() or (columns == 0).any():
            continue
        expected = np.outer(rows, columns) / n
        yield v, ei.cramers_v(float(((counts - expected) ** 2 / expected).sum()),
                              (size - 1) ** 2, n, size), None


def cohen_w(rng, samples, kind, w, n):
    import effect_intervals as ei

    expected = np.full(4, 0.25) if kind == "equal shares" else np.array([0.4, 0.3, 0.2, 0.1])
    apart = np.array([1, -1, 1, -1]) * np.sqrt(expected)
    apart -= apart @ np.sqrt(expected) * np.sqrt(expected)
    real = expected + w * apart / np.linalg.norm(apart) * np.sqrt(expected)
    for _ in range(samples):
        counts = rng.multinomial(n, real)
        chi2 = float(((counts - n * expected) ** 2 / (n * expected)).sum())
        yield w, ei.cohens_w(chi2, 3, n), None


SCENARIOS = {
    "rank-biserial r, two groups": (rank_two, [
        (kind, shift, *n) for kind in ("normal", "five answers", "lognormal")
        for shift in (0, 0.5, 1.2, 2.0) for n in ((8, 8), (12, 30), (40, 40))]),
    "rank-biserial r, signed ranks": (rank_signed, [
        (kind, shift, n) for kind in ("normal", "rounded", "skewed")
        for shift in (0, 0.4, 0.9) for n in (10, 25, 60)]),
    "Hedges' g": (hedges, [
        (kind, delta, *n) for kind in ("equal SDs", "SD twice as large")
        for delta in (0, 0.5, 1.2) for n in ((10, 10), (15, 40), (60, 60))]),
    "Cohen's d of one sample and dz": (cohen_one, [
        (kind, delta, n) for kind in ("normal", "exponential")
        for delta in (0, 0.5, 1.2) for n in (10, 30, 100)]),
    "eta squared, three groups": (eta, [
        (kind, share, n) for kind in ("equal variances", "unequal variances")
        for share in (0, 0.06, 0.2) for n in (10, 40)]),
    "Cramér's V": (cramer, [(size, v, n) for size in (2, 3) for v in (0, 0.1, 0.3)
                            for n in (60, 200, 800)]),
    "Cohen's w": (cohen_w, [(kind, w, n) for kind in ("equal shares", "unequal shares")
                            for w in (0, 0.2, 0.4) for n in (60, 200, 800)]),
}


def measure(job) -> dict:
    name, place, samples = job
    os.environ["OMP_NUM_THREADS"] = "1"
    run, scenarios = SCENARIOS[name]
    scenario = scenarios[place]
    rng = np.random.default_rng([55, list(SCENARIOS).index(name), place])
    held = usual = none = count = 0
    truth = 0.0
    for truth, limits, other in run(rng, samples, *scenario):
        count += 1
        if limits is None:
            none += 1
            continue
        held += limits[0] <= truth <= limits[1]
        usual += other is not None and other[0] <= truth <= other[1]
    given = count - none
    found = {"effect": name, "scenario": list(scenario), "true": round(truth, 3), "samples": count,
             "without interval": none, "held": round(held / given, 3) if given else None}
    if name.startswith("rank"):
        found["usual held"] = round(usual / given, 3) if given else None
    return found


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quick", action="store_true", help="a tenth of the samples; no file")
    quick = parser.parse_args(argv).quick
    samples = SAMPLES // 10 if quick else SAMPLES
    jobs = [(name, place, samples) for name, (_, scenarios) in SCENARIOS.items()
            for place in range(len(scenarios))]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        rows = list(pool.map(measure, jobs, chunksize=2))
    for name in SCENARIOS:
        mine = [row for row in rows if row["effect"] == name]
        for key in ("held", "usual held"):
            values = [row[key] for row in mine if row.get(key) is not None]
            if values:
                print(f"{name:32} {key:11} least {min(values):.3f}  mean {np.mean(values):.3f}  "
                      f"most {max(values):.3f}  ({len(values)} scenarios)")
    if not quick:
        TARGET.write_text(json.dumps({"samples": SAMPLES, "seed": 55, "scenarios": rows},
                                     ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("written", TARGET.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
