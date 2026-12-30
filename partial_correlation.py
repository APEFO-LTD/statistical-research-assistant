"""Correlation of two variables with others held constant (docs D55).

**Partial Pearson r**: the correlation of what is left of x and of y when the
control variables have explained what they can of each, by linear regression.
With k control variables and n complete rows: t with n − 2 − k degrees of
freedom, and Fisher's z interval with the standard error 1 / √(n − k − 3).

**Partial Spearman ρ** is another quantity: the same calculation with the
ranks of every variable, control variables included. It answers for monotonic
relations between ranks. It is *not* the rank correlation of the residuals,
which some programs call by the same name. Its p uses the t approximation; its
interval is a percentile bootstrap over rows, ranked again in every resample.

Every row of a table uses the rows of the data that have x, that y and all
control variables. The correlation without control variables beside it is of
the same rows, so that the two can be compared.

Control variables that determine each other, or determine x or y, leave
nothing to calculate. They are named and refused, never dropped in silence.

``tests/test_partial_correlation.py`` compares with R's ``ppcor``, with the
recursive formula and with the residuals of two regressions.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from lazy_module import OnFirstUse
from proportions import LEVEL, Z95
from stat_results import Quantity, StructuredResult, Table, _provenance
from variable_rules import looks_like_identifier

stats = OnFirstUse("scipy.stats")

METHODS = {"pearson": "Partial Pearson’s r", "spearman": "Partial Spearman’s ρ"}
MAX_OTHERS, MAX_CONTROLS = 20, 8
RESAMPLES, SEED = 2000, 55
DETERMINED = 1e-9                   # a share of variance that is only rounding


# ------------------------------------------------------------- the calculation
def _standard(columns: np.ndarray) -> np.ndarray:
    centred = columns - columns.mean(axis=0)
    return centred / np.sqrt((centred ** 2).sum(axis=0))


def determined(controls: np.ndarray, names: list[str]) -> tuple[str, list[str]] | None:
    """(name, the ones before it) of the first control variable that the ones
    before it determine, or None."""
    z = _standard(controls)
    basis = np.empty((len(z), 0))
    for index, name in enumerate(names):
        left = z[:, index] - basis @ (basis.T @ z[:, index])
        left -= basis @ (basis.T @ left)            # once more: the first pass loses digits
        size = float(left @ left)
        if size < DETERMINED:
            return name, names[:index]
        basis = np.column_stack([basis, left / math.sqrt(size)])
    return None


def residuals(x: np.ndarray, controls: np.ndarray) -> np.ndarray:
    """What is left of ``x`` after the linear regression on ``controls``."""
    q, _ = np.linalg.qr(_standard(controls))
    left = x - x.mean()
    left = left - q @ (q.T @ left)
    left = left - q @ (q.T @ left)
    return left - left.mean()


def partial(x: np.ndarray, y: np.ndarray, controls: np.ndarray) -> tuple[float, float, float]:
    """(r, the share of x and the share of y that the controls explain)."""
    a, b = residuals(x, controls), residuals(y, controls)
    kept = [float(left @ left) / float(((v - v.mean()) ** 2).sum()) for left, v in ((a, x), (b, y))]
    if min(kept) < DETERMINED:
        return math.nan, 1 - kept[0], 1 - kept[1]
    r = float(a @ b / math.sqrt((a @ a) * (b @ b)))
    return max(-1.0, min(1.0, r)), 1 - kept[0], 1 - kept[1]


def _bootstrap(rows: np.ndarray, seed) -> tuple[float, float] | None:
    """The percentile interval of the partial correlation of the ranks of the
    first two columns; None when too many resamples cannot be calculated."""
    chance = np.random.default_rng(seed)
    n, found = len(rows), []
    size = max(1, min(RESAMPLES, 4_000_000 // rows.size))
    for start in range(0, RESAMPLES, size):
        index = chance.integers(0, n, size=(min(size, RESAMPLES - start), n))
        ranks = stats.rankdata(rows[index], axis=1)
        ranks -= ranks.mean(axis=1, keepdims=True)
        cross = np.einsum("bij,bik->bjk", ranks, ranks)
        scale = np.sqrt(np.einsum("bjj->bj", cross))
        with np.errstate(all="ignore"):
            cross = cross / (scale[:, :, None] * scale[:, None, :])
        usable = np.isfinite(cross).all(axis=(1, 2))
        usable[usable] = np.linalg.cond(cross[usable]) < 1e10
        inverse = np.linalg.inv(cross[usable])
        found.append(-inverse[:, 0, 1] / np.sqrt(inverse[:, 0, 0] * inverse[:, 1, 1]))
    values = np.concatenate(found)
    if len(values) < 0.9 * RESAMPLES:
        return None
    low, high = np.percentile(values, [100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2])
    return float(low), float(high)


# ---------------------------------------------------------------- the analysis
def _numbers(df: pd.DataFrame, name: str) -> pd.Series:
    if name not in df.columns:
        raise ValueError(f"Unknown variable: {name}")
    if looks_like_identifier(name):
        raise ValueError(f"{name} is an identifier, not a research measurement.")
    numeric = pd.to_numeric(df[name], errors="coerce")
    if (df[name].notna() & numeric.isna()).any():
        raise ValueError(f"{name} holds text, not numbers.")
    if np.isinf(numeric.dropna().to_numpy(dtype=float)).any():
        raise ValueError("Infinite values are not supported.")
    return numeric.astype(float)


def _p(value) -> str:
    from decimals import p_value

    if value is None:
        return "—"
    return "< .001" if value < 0.001 else p_value(value).replace("0.", ".", 1)


def analyze(df: pd.DataFrame, x: str, others, controls, *, method: str = "pearson",
            adjust: str = "holm", assumptions_confirmed: bool = False,
            controls_confirmed: bool = False):
    """``x`` with each of ``others``, holding ``controls`` constant, as a
    :class:`stat_results.StructuredResult`."""
    from multiple_comparisons import INDIVIDUAL, PROCEDURES, adjust as adjust_family, p_heads

    others, controls = [str(n) for n in others], [str(n) for n in controls]
    if method not in METHODS:
        raise ValueError("Choose Pearson or Spearman.")
    if adjust not in PROCEDURES:
        raise ValueError(f"Unknown adjustment: {adjust}")
    if not 1 <= len(others) <= MAX_OTHERS:
        raise ValueError(f"Choose 1–{MAX_OTHERS} variables to correlate with {x}.")
    if not 1 <= len(controls) <= MAX_CONTROLS:
        raise ValueError(f"Choose 1–{MAX_CONTROLS} control variables.")
    if len({x, *others, *controls}) != 1 + len(others) + len(controls):
        raise ValueError("Choose each variable only once.")
    if not controls_confirmed:
        raise ValueError("Confirm why the control variables are in the analysis.")
    if method == "pearson" and not assumptions_confirmed:
        raise ValueError("Confirm the Pearson linearity and outlier review first.")
    columns = {name: _numbers(df, name) for name in (x, *others, *controls)}
    k = len(controls)
    # What every pair needs is said once, for the analysis and not for a pair.
    held = pd.DataFrame({name: columns[name] for name in controls}).dropna()
    for name in controls:
        if held[name].nunique() < 2:
            raise ValueError(f"{name} has the same value in every complete row, so it cannot be "
                             "held constant.")
    bound = determined(held.to_numpy(), controls)
    if bound:
        raise ValueError(f"The control variable {bound[0]} is determined by {', '.join(bound[1])}: "
                         "leave one of them out.")
    symbol = "r" if method == "pearson" else "ρ"
    found = [_row(columns, x, y, controls, method) for y in others]
    family = adjust_family([row.get("p") for row in found], adjust)
    if all("note" in row for row in found):
        raise ValueError(found[0]["note"])
    alone = len(others) == 1
    heads = ("p",) if alone else p_heads(adjust)
    rows, quantities, explained = [], [], []
    for y, row, adjusted in zip(others, found, family.adjusted):
        key, label = f"{x}~{y}", f"Partial {symbol}({x}, {y})"
        if "note" in row:
            rows.append((x, y, str(row["n"]), *("—" for _ in range(4 + len(heads)))))
            quantities.append(Quantity.missing(key, label, "failed", row["note"]))
            continue
        limits = row["limits"]
        rows.append((x, y, str(row["n"]), f"{row['plain']:.2f}", f"{row['r']:.2f}",
                     "—" if limits is None else f"[{limits[0]:.2f}, {limits[1]:.2f}]",
                     str(row["df"]), *(_p(row["p"]), _p(adjusted))[:len(heads)]))
        quantities.append(Quantity(
            key, label, row["r"], ci_low=limits and limits[0], ci_high=limits and limits[1],
            ci_level=LEVEL if limits else None, ci_method=row["ci_method"], p=row["p"],
            p_method=row["p_method"], **({} if alone else {
                "adjustment": adjust, "p_unadjusted": row["p"], "p_adjusted": adjusted})))
        explained += [Quantity(f"zero:{key}", f"{symbol}({x}, {y}) without control variables",
                               row["plain"]),
                      Quantity(f"n:{key}", f"Complete rows for {y}", row["n"], integer=True),
                      Quantity(f"df:{key}", f"Degrees of freedom for {y}", row["df"], integer=True),
                      Quantity(f"share:{key}", f"Share of {y} that the control variables explain, %",
                               100 * row["share_y"], digits=1)]
    first = next(row for row in found if "note" not in row)
    own = pd.DataFrame({name: columns[name] for name in (x, *controls)}).dropna().to_numpy()
    own = stats.rankdata(own, axis=0) if method == "spearman" else own
    share_x = partial(own[:, 0], own[:, 0], own[:, 1:])[1]
    explained.insert(0, Quantity("share:x", f"Share of {x} that the control variables explain, %",
                                 100 * share_x, digits=1))
    held_text = ", ".join(controls)
    interval = "95% CI" if alone else "Individual 95% CI"
    table = Table(f"{METHODS[method]}: {x}, holding {held_text} constant",
                  ("Variable 1", "Variable 2", "N", f"{symbol} without control variables",
                   f"Partial {symbol}", interval, "df", *heads), tuple(rows))
    notes = [f"Control variables: {held_text}. N is the number of rows with both variables and every "
             "control variable; both correlations of a row are of the same people.",
             f"p: {first['p_method']}. CI: {first['ci_method']}{'' if alone else '; ' + INDIVIDUAL}."]
    if not alone:
        notes.append(f"Every p of the table is one family: {family.description}; "
                     f"{family.family_size} tests.")
    if method == "spearman":
        notes.append("Partial Spearman’s ρ is the partial correlation of the ranks. Partial "
                     "Pearson’s r and the rank correlation of residuals are other quantities.")
    high = [y for y, row in zip(others, found) if "note" not in row and row["share_y"] > 0.9]
    if share_x > 0.9:
        high.insert(0, x)
    if high:
        notes.append(f"The control variables explain more than 90% of {', '.join(high)}: little is "
                     "left to correlate, and the result depends on small differences.")
    failed = [y for y, row in zip(others, found) if "note" in row]
    if failed:
        notes.append("Not calculated: " + "; ".join(
            f"{y}: {row['note']}" for y, row in zip(others, found) if "note" in row))
    if len({row["n"] for row in found if "note" not in row}) > 1:
        notes.append("The rows of the table rest on different numbers of people, because values are "
                     "missing in different variables.")
    notes.append("Holding a variable constant is not an experiment: other causes can remain, and a "
                 "control variable that both variables influence creates a relation of its own.")
    return StructuredResult(
        "partial_correlation", f"{METHODS[method]}: {x} with "
        f"{others[0] if alone else str(len(others)) + ' variables'}, holding {held_text} constant",
        {"n_total": int(len(df)), **({"n_used": first["n"]} if alone else {})},
        {"x": x, "others": others, "controls": controls, "method": method, "adjust": adjust,
         "level": LEVEL, "missing": "complete rows for each pair",
         **({"seed": SEED, "resamples": RESAMPLES} if method == "spearman" else {})},
        tuple(quantities), diagnostics=tuple(explained), warnings=tuple(notes), tables=(table,),
        provenance=_provenance())


def _row(columns, x: str, y: str, controls: list[str], method: str) -> dict:
    """One pair; ``note`` says why there is no number."""
    from batch_correlation import _pair_seed

    frame = pd.DataFrame({name: columns[name] for name in (x, y, *controls)}).dropna()
    n, k = len(frame), len(controls)
    if n < k + 5:
        return {"n": n, "note": f"at least {k + 5} complete rows are needed with {k} control "
                                f"variables (found {n})"}
    values = frame.to_numpy()
    for index, name in enumerate((x, y, *controls)):
        if np.ptp(values[:, index]) == 0:
            return {"n": n, "note": f"{name} has the same value in every complete row"}
    used = stats.rankdata(values, axis=0) if method == "spearman" else values
    bound = determined(used[:, 2:], controls)
    if bound:
        return {"n": n, "note": f"{bound[0]} is determined by {', '.join(bound[1])} in these rows"}
    r, share_x, share_y = partial(used[:, 0], used[:, 1], used[:, 2:])
    if math.isnan(r):
        whole = x if 1 - share_x < DETERMINED else y
        return {"n": n, "note": f"the control variables determine {whole}; nothing is left of it"}
    df = n - 2 - k
    t = math.copysign(math.inf, r) if abs(r) >= 1 else r * math.sqrt(df / (1 - r * r))
    if method == "pearson":
        z, half = math.atanh(max(-1 + 1e-15, min(1 - 1e-15, r))), Z95 / math.sqrt(n - k - 3)
        limits, ci_method = (math.tanh(z - half), math.tanh(z + half)), \
            "Fisher z transformation with n − k − 3"
    else:
        limits = _bootstrap(values, _pair_seed(SEED, x, y))
        ci_method = f"percentile bootstrap, {RESAMPLES:,} resamples of rows, seed {SEED}"
    plain = float(np.corrcoef(used[:, 0], used[:, 1])[0, 1])
    return {"n": n, "r": r, "plain": plain, "df": df, "p": 2 * float(stats.t.sf(abs(t), df)),
            "limits": limits, "share_x": share_x, "share_y": share_y, "ci_method": ci_method,
            "p_method": "two-sided t test with n − 2 − k degrees of freedom" + (
                ", an approximation for ranks" if method == "spearman" else "")}


def left_over(df: pd.DataFrame, x: str, y: str, controls, method: str
              ) -> tuple[np.ndarray, np.ndarray]:
    """What the control variables leave of ``x`` and of ``y`` for each complete
    row, in the units of the variable or of its ranks: the points of the figure
    for one pair."""
    values = pd.DataFrame({name: _numbers(df, name) for name in (x, y, *controls)}
                          ).dropna().to_numpy()
    if method == "spearman":
        values = stats.rankdata(values, axis=0)
    return residuals(values[:, 0], values[:, 2:]), residuals(values[:, 1], values[:, 2:])


# ------------------------------------------------------------------- in words
def sentences(result) -> list[str]:
    from correlation_reporting import apa_p_value

    i, symbol = result.inputs, "r" if result.inputs["method"] == "pearson" else "ρ"
    held, alone, found = ", ".join(i["controls"]), len(i["others"]) == 1, []
    for y in i["others"]:
        key = f"{i['x']}~{y}"
        q = result.quantity(key)
        if not q.ok:
            found.append(f"{i['x']} and {y}: not calculated.")
            continue
        around = f", 95% CI [{q.ci_low:.2f}, {q.ci_high:.2f}]" if q.has_ci else ""
        p = q.p if alone else q.p_adjusted if q.p_adjusted is not None else q.p
        how = "" if alone or i["adjust"] == "none" else " (adjusted)"
        found.append(f"{i['x']} and {y}, holding {held} constant: {symbol}"
                     f"({result.quantity('df:' + key).value}) = {q.value:.2f}{around}, "
                     f"{apa_p_value(p)}{how}; without control variables {symbol} = "
                     f"{result.quantity('zero:' + key).value:.2f}.")
    found.append("A partial correlation is an association among people who are alike in the control "
                 "variables as far as straight lines describe it; it does not show a cause.")
    return found
