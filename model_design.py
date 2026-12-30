"""The columns of a model with quantitative and categorical predictors, and the
means it estimates (docs D55C).

A categorical variable enters only as 0/1 columns, one for each category but
the reference category, and **the reference category is named by the
researcher**: there is no rule that picks one. A product of two predictors
gives the products of their columns, from mean-centred numbers when the
researcher asks for that.

:func:`grid` builds the rows of the model for the categories of one variable,
with the quantitative predictors at their means and the other categorical ones
averaged. How they are averaged is the researcher's choice and is stated with
the result:

* ``equal``: every combination of the other categories counts the same;
* ``proportional``: as often as it occurs in the data.

These are the two definitions of R's ``emmeans``, with which the results are
compared.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product as every_pair

import numpy as np
import pandas as pd

from response_sets import code_text, group_labels
from variable_rules import looks_like_identifier

WEIGHTS = ("equal", "proportional")
MAX_CATEGORIES = 12
SMALL_CATEGORY = 5


@dataclass(frozen=True)
class Term:
    """A predictor or a product, with its columns."""

    name: str                       # "age", "faculty", "faculty × age"
    kind: str                       # quantitative | factor | product
    sources: tuple[str, ...]
    columns: tuple[int, ...]        # places in the matrix; 0 is the constant


@dataclass
class Design:
    n_total: int
    frame: pd.DataFrame             # the complete rows: numbers, and codes as text
    matrix: np.ndarray
    names: tuple[str, ...]          # of the columns, "Constant" first
    # What each column but the constant stands for: (variable, category,
    # reference category); a number and a product have no category.
    columns: tuple[tuple[str, str, str], ...]
    terms: tuple[Term, ...]
    references: dict[str, str]
    labels: dict[str, dict[str, str]]       # factor → {code: label}, in their order
    counts: dict[str, dict[str, int]]
    means: dict[str, float]         # of the columns: 0 for a centred predictor
    spreads: dict[str, float]
    centred: dict[str, float] = field(default_factory=dict)     # predictor → the mean taken from it

    @property
    def n(self) -> int:
        return len(self.frame)

    def product(self) -> Term | None:
        return next((t for t in self.terms if t.kind == "product"), None)


@dataclass(frozen=True)
class Situation:
    """Where the categories of a variable are compared."""

    words: str = ""                 # "course_format = online"; "" for the whole model
    held: tuple[tuple[str, str], ...] = ()      # (factor, code)
    at: tuple[tuple[str, float], ...] = ()      # (quantitative predictor, value)


def column(df: pd.DataFrame, name: str) -> pd.Series:
    if name not in df.columns:
        raise ValueError(f"Unknown variable: {name}")
    if looks_like_identifier(name):
        raise ValueError(f"{name} looks like an identifier, not a measurement.")
    return df[name]


def numbers(df: pd.DataFrame, name: str) -> pd.Series:
    raw = column(df, name)
    found = pd.to_numeric(raw, errors="coerce")
    if (raw.notna() & found.isna()).any():
        raise ValueError(f"{name} holds text, not numbers.")
    if np.isinf(found.dropna().to_numpy(dtype=float)).any():
        raise ValueError("Infinite values are not supported.")
    return found.astype(float)


def codes(df: pd.DataFrame, name: str) -> pd.Series:
    """The categories as text, missing ones as None."""
    found = column(df, name).map(code_text).astype(object)
    return found.where(found != "", None)


def build(df: pd.DataFrame, outcome: pd.Series, predictors, factors, *, references: dict,
          product=None, labels: dict | None = None, centre: bool = False) -> Design:
    """The model's columns for the rows where everything is known. ``outcome``
    is kept beside them as the column "" and is no part of the model.
    ``centre``: the mean of these rows is taken from the quantitative
    predictors of the product, so that 0 is a value in the middle of the data."""
    predictors, factors = tuple(predictors), tuple(factors)
    names = [outcome.name, *predictors, *factors]
    if not predictors and not factors:
        raise ValueError("Choose at least one predictor.")
    if len(names) != len(set(names)):
        raise ValueError("A variable was chosen twice (a variable has one role in the model).")
    if product and (len(set(product)) != 2 or not set(product) <= {*predictors, *factors}):
        raise ValueError("A product needs two different predictors of the model.")
    parts = {name: numbers(df, name) for name in predictors}
    parts |= {name: codes(df, name) for name in factors}
    frame = pd.DataFrame({"": outcome, **parts}, index=df.index).dropna().reset_index(drop=True)
    if frame.empty:
        raise ValueError("No row has a value of every variable of the model.")
    arrays, titles, about, terms = [np.ones(len(frame))], ["Constant"], [], []
    means, spreads, known, counts, stated, centred = {}, {}, {}, {}, {}, {}
    pieces: dict[str, list[tuple[int, str]]] = {}
    for name in predictors:
        values = frame[name].to_numpy(dtype=float)
        if np.unique(values).size < 2:
            raise ValueError(f"{name} has no variation among the complete cases.")
        means[name], spreads[name] = float(values.mean()), float(values.std(ddof=1))
        if centre and name in (product or ()):
            values, centred[name], means[name] = values - means[name], means[name], 0.0
        pieces[name] = [(len(arrays), name)]
        terms.append(Term(name, "quantitative", (name,), (len(arrays),)))
        arrays.append(values)
        titles.append(name)
        about.append((name, "", ""))
    for name in factors:
        there = group_labels(df[name], (labels or {}).get(name))
        found = frame[name].value_counts().to_dict()
        order = [code for code in there if code in found]
        reference = str(references.get(name) or "")
        if reference not in there:
            raise ValueError(f"Choose the reference category of {name}.")
        if len(order) < 2:
            raise ValueError(f"{name} has only one category among the complete cases.")
        if len(order) > MAX_CATEGORIES:
            raise ValueError(f"{name} has {len(order)} categories; at most {MAX_CATEGORIES} are "
                             "supported. Is it really a category variable?")
        if reference not in order:
            raise ValueError(f"Nobody with a value of every variable of the model is in the reference "
                             f"category “{there[reference]}” of {name}. Choose another one.")
        stated[name], counts[name] = reference, {code: int(found[code]) for code in order}
        known[name] = {code: there[code] for code in order}
        first, pieces[name] = len(arrays), []
        for code in order:
            if code == reference:
                continue
            pieces[name].append((len(arrays), f"{name} = {there[code]}"))
            arrays.append((frame[name] == code).to_numpy(dtype=float))
            titles.append(f"{name} = {there[code]} (vs {there[reference]})")
            about.append((name, there[code], there[reference]))
        terms.append(Term(name, "factor", (name,), tuple(range(first, len(arrays)))))
    if product:
        a, b = product
        first = len(arrays)
        for (i, x), (j, y) in every_pair(pieces[a], pieces[b]):
            arrays.append(arrays[i] * arrays[j])
            titles.append(f"{x} × {y}")
            about.append((f"{a} × {b}", "", ""))
        terms.append(Term(f"{a} × {b}", "product", (a, b), tuple(range(first, len(arrays)))))
    matrix = np.column_stack(arrays)
    if np.linalg.matrix_rank(matrix / np.abs(matrix).max(axis=0).clip(1e-300)) < matrix.shape[1]:
        raise ValueError("The predictors determine one another (for example a category that occurs "
                         "only together with another). Remove one of them.")
    return Design(len(df), frame, matrix, tuple(titles), tuple(about), tuple(terms), stated, known,
                  counts, means, spreads, centred)


# ------------------------------------------------------------- the reference grid
def _average(design: Design, others: list[str], weights: str) -> dict[tuple, float]:
    """{(codes of ``others``): weight}; the weights add up to 1."""
    combinations = list(every_pair(*(design.labels[name] for name in others)))
    if weights == "equal" or not others:
        return {chosen: 1 / len(combinations) for chosen in combinations}
    seen = design.frame.groupby(others, sort=False).size()
    return {key if isinstance(key, tuple) else (key,): float(count) / design.n
            for key, count in seen.items()}


def _row(design: Design, chosen: dict[str, str], values: dict[str, float]) -> np.ndarray:
    """The model's row for one combination of categories and numbers."""
    found, blocks = np.zeros(design.matrix.shape[1]), {}
    found[0] = 1.0
    for term in design.terms:
        if term.kind == "quantitative":
            block = np.array([values[term.name]])
        elif term.kind == "factor":
            block = np.array([float(chosen[term.name] == code) for code in design.labels[term.name]
                              if code != design.references[term.name]])
        else:
            block = np.outer(*(blocks[name] for name in term.sources)).ravel()
        blocks[term.name] = block
        found[list(term.columns)] = block
    return found


def grid(design: Design, focus: str, weights: str, where: Situation = Situation()
         ) -> dict[str, np.ndarray]:
    """{category of ``focus``: row}, in one situation."""
    if weights not in WEIGHTS:
        raise ValueError("Choose how the other category variables are averaged.")
    held, values = dict(where.held), {**design.means, **dict(where.at)}
    others = [name for name in design.labels if name != focus and name not in held]
    average = _average(design, others, weights)
    return {code: sum(weight * _row(design, {focus: code, **held, **dict(zip(others, chosen))}, values)
                      for chosen, weight in average.items())
            for code in design.labels[focus]}


def situations(design: Design, focus: str) -> list[Situation]:
    """Where the categories of ``focus`` are compared: once over everything; or,
    when it is part of the product, in each category of the other variable or
    at its mean and one SD below and above."""
    product = design.product()
    if product is None or focus not in product.sources:
        return [Situation()]
    other = next(name for name in product.sources if name != focus)
    if other in design.labels:
        return [Situation(f"{other} = {label}", held=((other, code),))
                for code, label in design.labels[other].items()]
    mean, spread = design.means[other], design.spreads[other]
    return [Situation(f"{other} = {words}", at=((other, mean + step * spread),))
            for step, words in ((-1, "mean − 1 SD"), (0, "mean"), (1, "mean + 1 SD"))]
