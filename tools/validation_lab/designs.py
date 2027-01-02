"""Invented data for the lab, the same on every computer.

Each function makes one kind of data set from a seed and from what is said
about it. The numbers come from Python's own generator (MT19937, whose
``random()`` does not change between versions) and are rounded, so that the
last digits of a processor make no difference. ``validation/reference`` keeps the SHA-256 of
every table that R has seen.

A table is ``{column: [values]}``; ``None`` is an empty cell.
"""

from __future__ import annotations

import math
import random
from statistics import NormalDist

_NORMAL = NormalDist()
LETTERS = "abcdefghijkl"


class Chance:
    def __init__(self, seed: int):
        self._random = random.Random(seed)

    def share(self) -> float:
        return self._random.random()

    def z(self) -> float:
        return _NORMAL.inv_cdf(min(max(self.share(), 1e-12), 1 - 1e-12))

    def pick(self, count: int) -> int:
        return min(int(self.share() * count), count - 1)

    def order(self, things: list) -> list:
        """The same things in another order (not ``shuffle``, which may change)."""
        return [thing for _, thing in sorted(((self.share(), place), thing) for place, thing in enumerate(things))]

    def shaped(self, shape: str) -> float:
        """One value with a place near 0 and a spread near 1."""
        if shape == "normal":
            return self.z()
        if shape == "skewed":
            return math.exp(0.8 * self.z()) - 1
        if shape == "heavy":                       # Student's t with three degrees of freedom
            return self.z() / math.sqrt(sum(self.z() ** 2 for _ in range(3)) / 3)
        if shape == "bounded":
            return math.sqrt(12) * (self.share() - 0.5)
        if shape == "peaks":
            return (1.5 if self.share() < 0.5 else -1.5) + 0.4 * self.z()
        if shape == "floor":                       # half of the people have the lowest value
            return max(0.0, self.z())
        if shape == "ceiling":
            return min(0.0, self.z())
        raise ValueError(shape)


def _holes(c: Chance, values: list, share: float) -> list:
    return [None if share and c.share() < share else value for value in values]


def points(value: float, count: int) -> int:
    """A value with place 0 and spread 1 on a scale of 1 to ``count``."""
    return max(1, min(count, 1 + int((value + 1.8) / 3.6 * count))) if value > -1.8 else 1


# ------------------------------------------------------------- one variable
def one(seed: int, n: int, *, shape: str = "normal", place: float = 50.0, spread: float = 10.0,
        decimals: int = 1, missing: float = 0.0, scale: int = 0, extreme: float | None = None,
        constant: float | None = None) -> dict:
    """``scale``: answers of 1 to so many points. ``extreme``: one valid value
    far from the others."""
    c = Chance(seed)
    if constant is not None:
        y = [constant] * n
    elif scale:
        y = [points(c.shaped(shape), scale) for _ in range(n)]
    else:
        y = [round(place + spread * c.shaped(shape), decimals) for _ in range(n)]
    if extreme is not None and n:
        y[n // 2] = extreme
    return {"y": _holes(c, y, missing)}


def categories(seed: int, counts: dict, *, missing: int = 0) -> dict:
    """A category variable with exactly these counts."""
    y = [name for name, n in counts.items() for _ in range(n)] + [None] * missing
    return {"y": Chance(seed).order(y)}


# ------------------------------------------------------------------- groups
def groups(seed: int, sizes: list, *, shifts: list | None = None, spreads: list | None = None,
           shape: str = "normal", place: float = 50.0, spread: float = 10.0, decimals: int = 1,
           missing: float = 0.0, no_group: int = 0, scale: int = 0, constant: list | None = None,
           outcomes: int = 1) -> dict:
    """Independent groups a, b, c, … ``shifts`` and ``spreads`` are in units of
    ``spread``. ``no_group``: people without a group. ``constant``: groups in
    which everyone has the same value."""
    c = Chance(seed)
    shifts, spreads = shifts or [0] * len(sizes), spreads or [1] * len(sizes)
    rows = []
    for k, size in enumerate(sizes):
        for _ in range(size):
            row = [LETTERS[k]]
            for o in range(outcomes):
                value = shifts[k] * (1 if o % 2 == 0 else -0.5) + spreads[k] * c.shaped(shape)
                if constant and LETTERS[k] in constant:
                    value = shifts[k]
                row.append(points(value, scale) if scale else round(place + spread * value, decimals))
            rows.append(row)
    rows += [[None] + [round(place + spread * c.z(), decimals) for _ in range(outcomes)] for _ in range(no_group)]
    rows = c.order(rows)
    names = ["y"] if outcomes == 1 else [f"y{o + 1}" for o in range(outcomes)]
    return {"group": [row[0] for row in rows],
            **{name: _holes(c, [row[o + 1] for row in rows], missing) for o, name in enumerate(names)}}


def cells(seed: int, sizes: list, *, main_a: list | None = None, main_b: list | None = None,
          together: float = 0.0, spread: float = 4.0, decimals: int = 1, missing: float = 0.0) -> dict:
    """Two category variables with ``sizes[i][j]`` people in each combination.
    ``together``: how far the effect of ``a`` depends on ``b``."""
    c, rows = Chance(seed), []
    for i, row in enumerate(sizes):
        for j, size in enumerate(row):
            middle = 20 + (main_a or [0] * len(sizes))[i] + (main_b or [0] * len(row))[j] + together * i * j
            rows += [(LETTERS[i], "pqrstu"[j], round(middle + spread * c.z(), decimals)) for _ in range(size)]
    rows = c.order(rows)
    return {"a": [r[0] for r in rows], "b": [r[1] for r in rows], "y": _holes(c, [r[2] for r in rows], missing)}


# ------------------------------------------------ the same people again
def pairs(seed: int, n: int, *, change: float = 0.5, r: float = 0.6, shape: str = "normal",
          decimals: int = 1, same: float = 0.0, missing: float = 0.0, scale: int = 0,
          exactly: float | None = None) -> dict:
    """``same``: the share of people whose value does not change. ``exactly``:
    everybody changes by this."""
    c, before, after = Chance(seed), [], []
    for _ in range(n):
        first = c.z()
        second = r * first + math.sqrt(1 - r * r) * c.shaped(shape) + change
        if scale:
            first, second = points(first, scale), points(second, scale)
        else:
            first, second = round(50 + 10 * first, decimals), round(50 + 10 * second, decimals)
        if exactly is not None:
            second = round(first + exactly, decimals)
        elif same and c.share() < same:
            second = first
        before.append(first)
        after.append(second)
    return {"before": _holes(c, before, missing), "after": _holes(c, after, missing)}


def waves(seed: int, n: int, means: list, *, r: float = 0.6, fading: bool = False, spreads: list | None = None,
          decimals: int = 1, missing: float = 0.0, scale: int = 0, exactly: bool = False) -> dict:
    """The same people at several times. ``fading``: neighbouring times are
    alike, distant ones are not, so the sphericity of the design is broken."""
    c, k = Chance(seed), len(means)
    spreads = spreads or [1] * k
    columns = {f"t{t + 1}": [] for t in range(k)}
    for _ in range(n):
        person, last = c.z(), None
        for t in range(k):
            own = c.z()
            if fading:
                value = own if last is None else r * last + math.sqrt(1 - r * r) * own
                last = value
            else:
                value = math.sqrt(r) * person + math.sqrt(1 - r) * own
            value = means[t] + spreads[t] * (person if exactly else value)
            columns[f"t{t + 1}"].append(points(value, scale) if scale else round(50 + 10 * value, decimals))
    return {name: _holes(c, values, missing) for name, values in columns.items()}


def changes(seed: int, both: int, gained: int, lost: int, none: int, *, missing: int = 0,
            codes: tuple = ("yes", "no")) -> dict:
    """Yes or no twice, with exactly these numbers of people."""
    yes, no = codes
    rows = [(yes, yes)] * both + [(no, yes)] * gained + [(yes, no)] * lost + [(no, no)] * none + [(yes, None)] * missing
    rows = Chance(seed).order(rows)
    return {"before": [r[0] for r in rows], "after": [r[1] for r in rows]}


# --------------------------------------------------------- tables of counts
def table(seed: int, counts: list, *, rows: str = LETTERS, columns: str = "pqrstuvwxyz", missing: int = 0) -> dict:
    """Two category variables with exactly these counts."""
    people = [(rows[i], columns[j]) for i, row in enumerate(counts) for j, n in enumerate(row) for _ in range(n)]
    people += [(rows[0], None)] * missing
    people = Chance(seed).order(people)
    return {"a": [p[0] for p in people], "b": [p[1] for p in people]}


def shares(seed: int, yes: list, sizes: list, *, missing: int = 0) -> dict:
    """Yes or no in groups g1, g2, …: exactly ``yes[k]`` of ``sizes[k]``."""
    people = [(f"g{k + 1}", "yes" if i < y else "no") for k, (y, n) in enumerate(zip(yes, sizes)) for i in range(n)]
    people += [("g1", None)] * missing
    people = Chance(seed).order(people)
    return {"group": [p[0] for p in people], "answer": [p[1] for p in people]}


def answers(seed: int, n: int, likely: list, *, groups: int = 0, differ: float = 0.0, none: bool = False,
            skipped: float = 0.0, linked: bool = False, asked: float = 1.0, everyone: int | None = None) -> dict:
    """A question with several answers: a column of 0 and 1 for each.
    ``linked``: the second answer goes with the first. ``everyone``: an answer
    that all give. ``asked``: the share of people to whom the question was put."""
    c = Chance(seed)
    names = [f"a{k + 1}" for k in range(len(likely))] + (["none"] if none else [])
    rows = []
    for _ in range(n):
        group = c.pick(groups) if groups else 0
        put = c.share() < asked
        row: dict = {"group": f"g{group + 1}", "asked": "yes" if put else "no"}
        if not put or c.share() < skipped:
            row.update(dict.fromkeys(names))
        else:
            given = [int(p > 0 and c.share() < min(0.97, max(0.02, p + differ * (
                group - (groups - 1) / 2 if groups else 0) * (1 if k % 2 else -1)))) for k, p in enumerate(likely)]
            if linked and given[0]:
                given[1] = 1
            if everyone is not None:
                given[everyone] = 1
            row.update(zip(names, given))
            if none:
                row["none"] = int(not any(given))
        rows.append(row)
    return {name: [row[name] for row in rows] for name in ("group", "asked", *names)}


# ------------------------------------------------------------- associations
def cloud(seed: int, n: int, *, r: float = 0.5, relation: str = "straight", decimals: int = 1, scale: int = 0,
          missing: float = 0.0, how: str = "random", extreme: bool = False, others: int = 1,
          constant: bool = False) -> dict:
    """x and y, and more columns (z1, …) that go with both. ``relation``:
    straight, curved (a U), bent (it only rises), exact. ``how`` values are
    missing: at random, by x (MAR), or by the missing value itself (MNAR)."""
    c, rows = Chance(seed), []
    for _ in range(n):
        x = c.z()
        noise = math.sqrt(max(0.0, 1 - r * r)) * c.z()
        y = {"straight": r * x + noise, "curved": x * x - 1 + 0.5 * noise, "bent": math.exp(1.2 * x) + 0.2 * noise,
             "exact": 2 * x if r >= 0 else -2 * x}[relation]
        row = [x, y] + [0.4 * x + 0.3 * y + 0.8 * c.z() for _ in range(others)]
        rows.append([points(v, scale) if scale else round(50 + 10 * v, decimals) for v in row])
    if relation == "exact":
        for row in rows:
            row[1] = round(2 * row[0] - 30, decimals) if r >= 0 else round(200 - 2 * row[0], decimals)
    if extreme and rows:
        rows[0][0], rows[0][1] = 140.0, 15.0
    names = ["x", "y"] + [f"z{k + 1}" for k in range(others)]
    out = {name: [row[k] for row in rows] for k, name in enumerate(names)}
    if constant:
        out["y"] = [7] * n
    if missing:
        measure = {"random": None, "by x": out["x"], "by itself": list(out["y"])}[how]
        limit = sorted(measure)[int((1 - missing) * (n - 1))] if measure else 0
        out["y"] = [None if (c.share() < missing if measure is None else measure[k] > limit) else v
                    for k, v in enumerate(out["y"])]
        if how == "random":
            out["z1"] = _holes(c, out["z1"], missing)
    return out


def items(seed: int, n: int, loadings: list, *, between: float = 0.0, scale: int = 5, missing: float = 0.0,
          turned: tuple = (), copied: bool = False, constant: bool = False) -> dict:
    """Items q1, q2, … of one or more factors: ``loadings[item][factor]``.
    ``between``: the correlation of the factors. ``turned``: items keyed the
    other way round and not turned back. ``scale`` 0: values with decimals."""
    c, factors = Chance(seed), len(loadings[0])
    columns = {f"q{i + 1}": [] for i in range(len(loadings))}
    for _ in range(n):
        shared = c.z()
        f = [math.sqrt(between) * shared + math.sqrt(1 - between) * c.z() for _ in range(factors)]
        for i, row in enumerate(loadings):
            common = sum(a * b for a, b in zip(row, f))
            left = 1 - sum(a * a for a in row) - 2 * between * sum(
                row[a] * row[b] for a in range(factors) for b in range(a))
            value = common + math.sqrt(max(0.05, left)) * c.z()
            value = -value if i in turned else value
            columns[f"q{i + 1}"].append(points(value, scale) if scale else round(50 + 10 * value, 1))
    if copied:
        columns["q2"] = list(columns["q1"])
    if constant:
        columns["q2"] = [3] * n
    return {name: _holes(c, values, missing) for name, values in columns.items()}


# ------------------------------------------------------------------- models
def model(seed: int, n: int, *, effects: tuple = (0.5, 0.3), factor: tuple = (), second: tuple = (),
          product: float = 0.0, noise: float = 1.0, near: float = 0.0, copied: bool = False,
          uneven: bool = False, shape: str = "normal", extreme: bool = False, missing: float = 0.0,
          constant: bool = False, exact: bool = False, bind: bool = False, group: tuple = ()) -> dict:
    """An outcome y with predictors x1, x2, … and perhaps category variables f
    and g (their effects by category). ``near``: x2 goes with x1 by this
    correlation. ``uneven``: the spread of what is left over grows with x1.
    ``bind``: a category of g occurs only with one of f. ``group``: as
    ``factor``, under the name of a grouping variable."""
    c, columns = Chance(seed), {f"x{k + 1}": [] for k in range(len(effects))}
    extra = {name: [] for name, there in (("f", factor), ("g", second), ("group", group)) if there}
    y = []
    for _ in range(n):
        x = [c.z() for _ in effects]
        if near and len(x) > 1:
            x[1] = near * x[0] + math.sqrt(1 - near * near) * x[1]
        x = [round(50 + 10 * v, 1) for v in x]
        if copied:
            x[1] = x[0]
        if constant:
            x[-1] = 4.0
        for name, values in zip(columns, x):
            columns[name].append(values)
        own = sum(b * (v - 50) for b, v in zip(effects, x))
        chosen = {name: c.pick(len(there)) for name, there in (("f", factor), ("g", second), ("group", group)) if there}
        if bind and chosen["f"] == 0:
            chosen["g"] = 0
        elif bind:
            chosen["g"] = 1 + c.pick(len(second) - 1)
        for name, there in (("f", factor), ("g", second), ("group", group)):
            if there:
                own += there[chosen[name]]
                extra[name].append(LETTERS[chosen[name]] if name != "g" else "pqrstu"[chosen[name]])
        if product:
            own += product * (x[0] - 50) * ((x[1] - 50) / 10 if len(x) > 1 and not extra else
                                            chosen.get("f", chosen.get("group", 0)))
        spread = noise * 10 * (0.2 + abs(x[0] - 30) / 15 if uneven else 1)
        y.append(own + (0 if exact else spread * c.shaped(shape)))
    if extreme and n:
        columns["x1"][0], y[0] = 130.0, -80.0
    out = {**columns, **extra, "y": [round(100 + v, 4 if exact else 1) for v in y]}
    return {name: _holes(c, values, missing) for name, values in out.items()}


def events(seed: int, n: int, *, effects: tuple = (0.5, 0.3), level: float = 0.0, factor: tuple = (),
           second: tuple = (), apart: str = "", codes: tuple = (1, 0), near: float = 0.0,
           missing: float = 0.0) -> dict:
    """A binary outcome. ``level``: the log odds in the middle. ``apart``: the
    predictors split the outcome ``completely`` or ``almost``; ``together``: two
    of them do it, neither does alone."""
    c, columns, out = Chance(seed), {f"x{k + 1}": [] for k in range(len(effects))}, []
    extra = {name: [] for name, there in (("f", factor), ("g", second)) if there}
    for _ in range(n):
        x = [c.z() for _ in effects]
        if near and len(x) > 1:
            x[1] = near * x[0] + math.sqrt(1 - near * near) * x[1]
        own = level + sum(b * v for b, v in zip(effects, x))
        x = [round(50 + 10 * v, 1) for v in x]
        for name, value in zip(columns, x):
            columns[name].append(value)
        for name, there in (("f", factor), ("g", second)):
            if there:
                k = c.pick(len(there))
                own += there[k]
                extra[name].append(LETTERS[k] if name == "f" else "pqrstu"[k])
        event = c.share() < 1 / (1 + math.exp(-own))
        if apart == "completely":
            event = x[0] > 50
        elif apart == "almost":
            event = x[0] > 50 if abs(x[0] - 50) > 0.05 else c.share() < 0.5
        elif apart == "together":
            event = x[0] + x[1] > 100
        elif apart == "category" and extra["f"][-1] == "a":
            event = False
        out.append(codes[0] if event else codes[1])
    return {name: _holes(c, values, missing) for name, values in {**columns, **extra, "y": out}.items()}


def paths(seed: int, n: int, *, a: tuple = (0.5, 0.3), b: tuple = (0.4, 0.3), direct: float = 0.2,
          on_a: float = 0.0, on_b: float = 0.0, on_c: float = 0.0, binary: bool = False, missing: float = 0.0,
          uneven: bool = False, shape: str = "normal") -> dict:
    """A cause x, mediators m1 and m2, an outcome y, a moderator w (two values
    with ``binary``), a covariate c1 and a 0/1 covariate c2."""
    c = Chance(seed)
    out: dict = {name: [] for name in ("x", "m1", "m2", "w", "c1", "c2", "y")}
    for _ in range(n):
        x, w, c1, c2 = c.z(), (float(c.share() < 0.5) if binary else c.z()), c.z(), float(c.share() < 0.4)
        m = [(a[k] + (on_a * w if k == 0 else 0)) * x + 0.2 * w + 0.2 * c1 + 0.8 * c.shaped(shape) for k in range(2)]
        spread = 0.8 * (0.3 + abs(x)) if uneven else 0.8
        y = ((direct + on_c * w) * x + (b[0] + on_b * w) * m[0] + b[1] * m[1] + 0.2 * w + 0.2 * c1 - 0.2 * c2
             + spread * c.shaped(shape))
        for name, value in zip(out, (x, *m, w, c1, c2, y)):
            out[name].append(value if name == "c2" or name == "w" and binary else round(10 * value + 50, 1))
    return {name: _holes(c, values, missing) for name, values in out.items()}


MAKERS = {name: made for name, made in list(globals().items())
          if callable(made) and getattr(made, "__module__", "") == __name__ and name[0].islower()
          and name not in ("points",)}
