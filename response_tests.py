"""Do groups answer a question with several answers differently? (docs D55)

A person who can select several answers is in the table several times, so the
usual χ² test of answers by groups counts more answers than there are people
and is wrong. Here every person counts once for every answer: selected or not.

* **Each answer**: the share of a group's people who selected it, compared
  between the groups. Pearson's χ² of the table *selected / not selected* by
  group; all p-values of the question are one family (Holm, Bonferroni or
  Benjamini–Hochberg), whatever the answers have to do with each other.
* **The whole question**: *multiple marginal independence* (Agresti & Liu,
  1999), that every answer has the same share in all groups. The statistic is
  the sum of the χ² of the answers. The answers of one person depend on each
  other, so the sum has no χ² distribution; it gets the second-order
  correction of Rao & Scott as Bilder & Loughin (2004) give it, from the
  covariances of the answers within the groups.
* **By permutation**: the groups are given out anew among the same people,
  whose answers stay together. This holds for small counts too. Its null
  hypothesis is a little stricter: the same pattern of answers in all groups,
  not only the same shares.

An answer that everyone or nobody selected cannot differ and is not tested.
The people of the base are compared; *everyone who was asked* is no base for
a test, because someone without an answer has not refused every answer.

``tests/test_response_tests.py`` compares with R's ``MRCV`` (Koziol & Bilder)
on their published example, and with simulated samples.
"""

from __future__ import annotations

import math

import numpy as np

from lazy_module import OnFirstUse
from proportions import LEVEL, newcombe
from stat_results import Quantity, Table

stats = OnFirstUse("scipy.stats")

COMPARE = ("none", "asymptotic", "permutation")
DRAWS, SEED = 10_000, 55
FEWER_DRAWS, WORK = 2_000, 3_000_000        # for large samples, where it takes long
SMALL = 5


# ------------------------------------------------------------- the calculation
def answer_chi2(chosen: np.ndarray, group: np.ndarray, groups: int) -> np.ndarray:
    """Pearson's χ² of every column of ``chosen`` (people by answers) with the
    group of each person (0 … groups − 1)."""
    inside = np.eye(groups)[group]
    return _chi2(inside.T @ chosen, inside.sum(axis=0), chosen.mean(axis=0))


def _chi2(counts, sizes, share):
    """Σ over groups of (count − n·p)² / (n·p·(1 − p)); ``counts`` may have
    more axes in front."""
    expected = sizes[:, None] * share
    return ((counts - expected) ** 2 / (expected * (1 - share))).sum(axis=-2)


def rao_scott(chosen: np.ndarray, group: np.ndarray, groups: int, total: float
              ) -> tuple[float, float, float]:
    """(corrected statistic, its degrees of freedom, p) for the sum of the χ²
    of all answers: Bilder & Loughin (2004), second-order correction."""
    n, answers = chosen.shape
    share = chosen.mean(axis=0)
    parts = np.array([(group == g).sum() / n for g in range(groups)])
    size = groups * answers
    spread = np.zeros((size, size))             # of the shares of the groups, times n
    for g in range(groups):
        at = slice(g * answers, (g + 1) * answers)
        spread[at, at] = np.cov(chosen[group == g], rowvar=False, bias=True).reshape(
            answers, answers) / parts[g]
    apart = np.eye(size) - np.kron(np.tile(parts, (groups, 1)), np.eye(answers))
    around = apart @ spread @ apart.T           # of their distances from the common share
    weights = np.concatenate([(share * (1 - share)) / part for part in parts])
    scaled = around / weights[:, None]
    squares = float(np.einsum("ij,ji->", scaled, scaled))       # Σ λ² of its eigenvalues
    free = (groups - 1) * answers
    corrected, df = free * total / squares, free * free / squares
    return corrected, df, float(stats.chi2.sf(corrected, df))


def permutation(chosen: np.ndarray, group: np.ndarray, groups: int, observed: np.ndarray,
                draws: int, seed: int = SEED) -> tuple[np.ndarray, float]:
    """(p of each answer, p of the whole question): the share of new divisions
    of the same people with a χ² at least as large, the observed one counted."""
    chance = np.random.default_rng(seed)
    inside, sizes, share = np.eye(groups)[group], np.bincount(group, minlength=groups), \
        chosen.mean(axis=0)
    n, one, whole = len(group), np.zeros(chosen.shape[1]), 0
    step = max(1, min(draws, 2_000_000 // max(1, n * groups)))
    for start in range(0, draws, step):
        order = np.argsort(chance.random((min(step, draws - start), n)), axis=1)
        found = _chi2(np.swapaxes(inside[order], 1, 2) @ chosen, sizes, share)
        one += (found >= observed * (1 - 1e-9)).sum(axis=0)
        whole += int((found.sum(axis=1) >= observed.sum() * (1 - 1e-9)).sum())
    return (one + 1) / (draws + 1), (whole + 1) / (draws + 1)


# ---------------------------------------------------------------- the analysis
def _p(value: float) -> str:
    from decimals import p_value

    return "< .001" if value < 0.001 else p_value(value).replace("0.", ".", 1)


def compare(df, definition, group: str, base: str, names: dict[str, str], *, method: str,
            adjust: str = "holm") -> dict:
    """The comparison as quantities, tables and notes for the result of
    ``response_sets.analyze``. ``names``: {code of a group: its name}."""
    from multiple_comparisons import PROCEDURES, adjust as adjust_family, p_heads
    from response_sets import IN_BASE, codes_of, indicators

    if method not in COMPARE[1:]:
        raise ValueError("Choose how the groups are compared.")
    if adjust not in PROCEDURES or adjust == "none":
        raise ValueError("The answers of one question are tested as one family: choose an "
                         "adjustment.")
    if base == "asked":
        raise ValueError("Groups are compared among people who answered. Someone without an answer "
                         "has not refused every answer: choose another base for the percentages.")
    picked, state, _ = indicators(df, definition)
    codes = codes_of(df[group]).to_numpy(dtype=object)
    inside = np.isin(state, IN_BASE[base]) & (codes != "")
    present = [code for code in names if (inside & (codes == code)).any()]
    if len(present) < 2:
        raise ValueError(f"At least two groups of “{group}” with answers are needed.")
    place = {code: number for number, code in enumerate(present)}
    where = np.array([place[code] for code in codes[inside]])
    rows, answers, k = picked[inside].astype(float), definition.counted_answers(), len(present)
    share, sizes = rows.mean(axis=0), np.bincount(where, minlength=k)
    varies = (share > 0) & (share < 1)
    if not varies.any():
        raise ValueError("Everyone gave the same answers, so there is nothing to compare.")
    tested = [a for a, yes in zip(answers, varies) if yes]
    chosen, n = rows[:, varies], len(rows)
    found = answer_chi2(chosen, where, k)
    total, free = float(found.sum()), (k - 1) * len(tested)
    smallest = float((sizes.min() * np.minimum(share[varies], 1 - share[varies])).min())
    if method == "asymptotic" and not any(np.ptp(chosen[where == g], axis=0).any() for g in range(k)):
        raise ValueError("Within every group all people gave the same answers. The Rao–Scott correction needs "
                         "differences within a group: compare the groups by permutations.")
    if method == "asymptotic":
        raw = [float(stats.chi2.sf(x, k - 1)) for x in found]
        corrected, df_whole, p_whole = rao_scott(chosen, where, k, total)
        p_method = "Pearson’s χ² distribution"
        whole_method = "Rao–Scott second-order correction"
    else:
        draws = DRAWS if n * k * len(tested) * DRAWS <= WORK * 1000 else FEWER_DRAWS
        each, p_whole = permutation(chosen, where, k, found, draws)
        raw, corrected, df_whole = [float(p) for p in each], total, None
        p_method = whole_method = f"{draws:,} permutations of the groups, seed {SEED}"
    family = adjust_family(raw, adjust)
    first, two = [names[code] for code in present], k == 2
    heads = ("Answer", *((f"Difference {first[0]} − {first[1]}, percentage points", "95% CI") if two
                         else ("Cramér’s V",)), "χ²", "df", *p_heads(adjust))
    lines, quantities = [], []
    counts = np.eye(k)[where].T @ chosen
    for at, (answer, chi2, p, adjusted) in enumerate(zip(tested, found, raw, family.adjusted)):
        shown: tuple[str, ...]
        if two:
            pair = (int(counts[0, at]), int(sizes[0]), int(counts[1, at]), int(sizes[1]))
            low, high = (100 * x for x in newcombe(*pair))
            gap = 100 * (pair[0] / pair[1] - pair[2] / pair[3])
            shown = (f"{gap:.1f}", f"[{low:.1f}, {high:.1f}]")
            quantity = dict(label=f"{answer.label}: difference {first[0]} − {first[1]}, percentage "
                                  "points", value=gap, ci_low=low, ci_high=high, ci_level=LEVEL,
                            ci_method="Newcombe hybrid score interval", digits=1)
        else:
            v = math.sqrt(chi2 / n)
            shown = (f"{v:.2f}",)
            quantity = dict(label=f"{answer.label}: Cramér’s V", value=v)
        lines.append((answer.label, *shown, f"{chi2:.2f}", str(k - 1), _p(p), _p(adjusted)))
        quantities.append(Quantity(f"compare:{answer.code}", p=p, p_method=p_method,
                                   adjustment=adjust, p_unadjusted=p, p_adjusted=adjusted, **quantity))
    quantities += [
        Quantity("whole", "Whole question: sum of the χ² of the answers", total),
        Quantity("whole_corrected", "Whole question: corrected statistic", corrected, p=p_whole,
                 p_method=whole_method)]
    if df_whole is not None:
        quantities.append(Quantity("whole_df", "Whole question: corrected degrees of freedom", df_whole))
    whole = (("Sum of χ²", "Corrected statistic", "df", "p"),
             ((f"{total:.2f}", f"{corrected:.2f}", f"{df_whole:.2f}", _p(p_whole)),)) \
        if df_whole is not None else (("Sum of χ²", "Answers", "p"),
                                      ((f"{total:.2f}", str(len(tested)), _p(p_whole)),))
    notes = [f"Each answer is compared between the groups as selected or not selected, one person "
             f"counted once: n = {n}. p of an answer: {p_method}. All answers are one family: "
             f"{family.description}; {len(tested)} tests.",
             "Whole question: whether every answer has the same share in all groups (multiple marginal "
             f"independence). p: {whole_method}."]
    left = [a.label for a, yes in zip(answers, varies) if not yes]
    if left:
        notes.append(f"Not tested, because everyone or nobody selected it: {', '.join(left)}.")
    if method == "asymptotic" and smallest < SMALL:
        notes.append(f"The smallest expected count is {smallest:.1f}. Below 5 the χ² distribution is a "
                     "poor approximation: choose the permutation test.")
    notes.append("The groups must be different people. A difference between groups does not show why it "
                 "is there.")
    return {"quantities": quantities, "notes": notes, "p_method": p_method, "groups": first,
            "tables": [Table(f"Comparison of the groups of “{group}”", heads, tuple(lines)),
                       Table("The whole question", *whole)],
            "inputs": {"compare": method, "adjust": adjust, **({"seed": SEED, "resamples": draws}
                                                               if method == "permutation" else {})}}


def sentences(result) -> list[str]:
    """What the comparison says: the whole question first, then its answers."""
    whole = result.quantity("whole_corrected")
    different = [q for q in (*result.quantities, *result.diagnostics)
                 if q.key.startswith("compare:") and q.p_adjusted < 0.05]
    df = result.quantity("whole_df")
    from correlation_reporting import apa_p_value

    said = f"Whole question: {'corrected ' if df is not None else ''}χ² = {whole.value:.2f}" + (
        f", df = {df.value:.2f}" if df is not None else "") + f", {apa_p_value(whole.p)}."
    found = [said]
    if different:
        labels = ", ".join(q.label.rsplit(": ", 1)[0] for q in different)
        found.append(f"After the adjustment for the number of answers the groups differ at the .05 "
                     f"level in: {labels}.")
    else:
        found.append("After the adjustment for the number of answers no single answer differs between the "
                     "groups at the .05 level. This does not show that the groups answer alike.")
    return found
