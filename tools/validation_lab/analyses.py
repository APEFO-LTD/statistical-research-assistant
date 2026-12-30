"""The statistical scenarios: a data design, a method with its options, and
what is expected of it.

What is expected was written before the program was asked: from the definitions
(``review/documents/definitions.md``), the limits that the program documents,
and what is known about the data by construction. ``says`` is a part of the
sentence with which the program has to refuse, or of a warning that a result
has to carry.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json

FULL, QUICK = "full", "quick"


@dataclass(frozen=True)
class Scenario:
    id: str                         # method/what is special
    method: str
    design: str                     # the research design, in words
    maker: str                      # the function of ``designs``
    given: dict                     # what it is told
    roles: dict
    options: dict = field(default_factory=dict)
    expect: str = "result"          # "result" or "refusal"
    says: tuple = ()
    levels: dict = field(default_factory=dict)      # where they are not what the data suggest
    confirm: bool | tuple = True    # what has to be confirmed is; or not at all; or all but these
    loose: float = 1.0              # so many times the usual tolerance, with the reason in ``why``
    apart: str = ""                 # a pattern: quantities without a reference, with the reason in ``why``
    why: str = ""
    seed: int = 0

    @property
    def configuration(self) -> str:
        """What makes it different from others: everything but the seed."""
        return json.dumps([self.method, self.maker, self.given, self.roles, self.options, self.levels,
                           self.confirm], sort_keys=True, default=str)


class _Book:
    """Collects the scenarios of one method."""

    def __init__(self, method: str, design: str, maker: str, roles: dict, levels: dict | None = None, loose: float = 1.0,
                 **options):
        self.levels, self.loose = levels or {}, loose
        self.method, self.design, self.maker, self.roles, self.options = method, design, maker, roles, options
        self.found: list[Scenario] = []

    def __call__(self, name: str, given: dict, /, why: str = "", *, design: str = "", maker: str = "", roles: dict | None = None,
                 refuse: str | None = None, warn: tuple | str = (), levels: dict | None = None, confirm: bool | tuple = True,
                 loose: float = 0, apart: str = "", **options) -> None:
        self.found.append(Scenario(
            f"{self.method}/{name}", self.method, design or self.design, maker or self.maker, given,
            roles or self.roles, {**self.options, **options}, "result" if refuse is None else "refusal",
            (refuse,) if refuse else ((warn,) if isinstance(warn, str) else tuple(warn)), {**self.levels, **(levels or {})}, confirm, loose or self.loose, apart, why))


def _scenarios() -> list[Scenario]:
    books: list[_Book] = []

    def book(*args, **options) -> _Book:
        books.append(_Book(*args, **options))
        return books[-1]

    # ================================================== description and distributions
    s = book("descriptive", "one group, one measurement", "one", {"variable": "y"})
    s("normal", {"n": 30})
    s("skewed-gaps", {"n": 50, "shape": "skewed", "missing": .1}, "a tenth is missing at random")
    s("heavy-tails", {"n": 100, "shape": "heavy"})
    s("bounded", {"n": 250, "shape": "bounded"})
    s("two-peaks", {"n": 100, "shape": "peaks"})
    s("floor", {"n": 50, "shape": "floor"}, "about half of the people have the lowest value")
    s("ceiling", {"n": 50, "shape": "ceiling"})
    s("negative", {"n": 20, "place": -40})
    s("extreme-value", {"n": 30, "extreme": 4000.0}, "one valid value far away")
    s("constant", {"n": 10, "constant": 7.0}, "no spread, so no skewness")
    s("large-numbers", {"n": 50, "place": 1e9, "decimals": 1}, "a shift of a billion takes digits away", loose=1e4)
    s("small-units", {"n": 30, "place": .005, "spread": .001, "decimals": 6})
    s("n1", {"n": 1})
    s("n2", {"n": 2})
    s("n3", {"n": 3})
    s("n1000", {"n": 1000})
    s("n5000", {"n": 5000, "shape": "skewed"})
    s("nobody", {"n": 0}, refuse="No valid numerical observations", design="an empty table")
    s("all-missing", {"n": 20, "missing": 1.0}, refuse="No valid numerical observations", design="an empty variable")
    s("ordinal-5", {"n": 50, "scale": 5}, levels={"y": "ordinal"})
    s("nominal-3", {"counts": {"north": 12, "south": 7, "west": 1}, "missing": 3}, maker="categories")
    s("nominal-one", {"counts": {"yes": 9}}, "one category only", maker="categories")

    s = book("explore", "one group, or groups side by side", "groups", {"variable": "y", "group": "group"})
    s("two-groups", {"sizes": [20, 20], "shifts": [0, .5]})
    s("unequal-spread", {"sizes": [30, 30, 30], "spreads": [1, 2, 4]})
    s("skewed-8-groups", {"sizes": [10] * 8, "shape": "skewed"})
    s("uneven-groups", {"sizes": [90, 8], "shifts": [0, 1], "missing": .05})
    s("one-group", {"n": 40, "shape": "heavy"}, maker="one", roles={"variable": "y"})
    s("ties", {"n": 60, "spread": 2, "decimals": 0}, maker="one", roles={"variable": "y"})
    s("ordinal", {"n": 60, "scale": 5}, maker="one", roles={"variable": "y"}, levels={"y": "ordinal"}, refuse="block.level_for_role")
    s("n5", {"n": 5}, maker="one", roles={"variable": "y"})
    s("n4", {"n": 4}, maker="one", roles={"variable": "y"}, refuse="At least five valid observations")
    s("n5001", {"n": 5001}, "beyond 5,000 values the p of Shapiro and Wilk is not known, and R does not calculate it", maker="one",
      roles={"variable": "y"}, apart="^W",
      warn="more than 5,000 values")
    s("constant", {"n": 20, "constant": 3.0}, maker="one", roles={"variable": "y"}, refuse="no variation")
    s("9-groups", {"sizes": [6] * 9}, refuse="2–8 groups")
    s("small-group", {"sizes": [20, 2]}, refuse="at least three observations")

    s = book("descriptives_many", "several measurements of one group", "cloud", {"variables": ["x", "y", "z1", "z2"]})
    s("four-variables", {"n": 60, "others": 2})
    s("gaps", {"n": 80, "others": 2, "missing": .2})
    s("one-constant", {"n": 30, "others": 2, "constant": True})
    s("n2", {"n": 2, "others": 2})
    s("gaps-by-value", {"n": 200, "others": 2, "missing": .5, "how": "by itself"}, "half is missing, the high values first (MNAR)")

    # ================================================== reliability and structure
    q = lambda k: {"items": [f"q{i + 1}" for i in range(k)]}  # noqa: E731
    even = lambda k, load: [[load]] * k  # noqa: E731
    s = book("alpha", "a scale of items for one construct", "items", q(4))
    s("strong", {"n": 100, "loadings": even(4, .8)})
    s("weak", {"n": 100, "loadings": even(4, .3)})
    s("unlike-items", {"n": 60, "loadings": [[.9], [.7], [.4], [.2]], "missing": .05})
    s("3-items-yes-no", {"n": 80, "loadings": even(3, .6), "scale": 2}, roles=q(3))
    s("12-items", {"n": 250, "loadings": even(12, .5), "scale": 7}, roles=q(12))
    s("30-items", {"n": 150, "loadings": even(30, .4)}, roles=q(30))
    s("two-factors", {"n": 120, "loadings": [[.8, 0]] * 3 + [[0, .8]] * 3}, "two constructs in one scale", roles=q(6))
    s("item-not-turned", {"n": 100, "loadings": even(4, .7), "turned": (1,)}, "a reverse-keyed item was left as it is")
    s("two-not-turned", {"n": 100, "loadings": even(4, .7), "turned": (0, 1)}, "alpha is below zero", warn="Negative alpha")
    s("n5", {"n": 5, "loadings": even(4, .7)})
    s("n4", {"n": 4, "loadings": even(4, .7)}, refuse="At least five complete responses")
    s("two-items", {"n": 40, "loadings": even(4, .7)}, roles=q(2), refuse="block.need_items")
    s("constant-item", {"n": 40, "loadings": even(4, .7), "constant": True}, refuse="no variation")
    s("not-confirmed", {"n": 40, "loadings": even(4, .7)}, confirm=False, refuse="construct")

    s = book("omega", "a scale with one factor", "items", q(4), ci="0")
    s("strong", {"n": 120, "loadings": even(4, .8), "scale": 0})
    s("weak", {"n": 250, "loadings": even(5, .45), "scale": 7}, roles=q(5))
    s("unlike-items", {"n": 200, "loadings": [[.9], [.75], [.6], [.45], [.3]], "scale": 0}, roles=q(5))
    s("12-items", {"n": 300, "loadings": even(12, .6)}, roles=q(12))
    s("two-factors", {"n": 200, "loadings": [[.8, 0]] * 3 + [[.0, .8]] * 3, "between": .5}, roles=q(6))
    s("n30", {"n": 30, "loadings": even(4, .75), "scale": 0})
    s("n29", {"n": 29, "loadings": even(4, .75), "scale": 0}, refuse="At least 30 listwise complete")
    s("interval", {"n": 150, "loadings": even(4, .7), "scale": 0}, ci="200")
    s("interval-500", {"n": 80, "loadings": [[.8], [.7], [.6]], "scale": 0}, roles=q(3), ci="500")
    s("copied-item", {"n": 60, "loadings": even(4, .7), "copied": True}, refuse="singular or nearly singular")
    s("constant-item", {"n": 60, "loadings": even(4, .7), "constant": True}, refuse="no variation")
    s("13-items", {"n": 200, "loadings": even(13, .6)}, roles=q(13), refuse="block.max_items")

    s = book("item_diagnostics", "a scale, item by item", "items", q(5), ci="0")
    s("five-items", {"n": 90, "loadings": [[.8], [.7], [.6], [.5], [.4]], "scale": 7})
    s("looks-like-totals", {"n": 90, "loadings": even(5, .7), "scale": 0}, "values with decimals between 10 and 90",
      confirm=("items_not_totals",), refuse="total or derived scores")
    s("ordinal", {"n": 150, "loadings": even(6, .65), "scale": 5}, roles=q(6))
    s("interval", {"n": 120, "loadings": even(4, .7), "scale": 7}, roles=q(4), ci="300")
    s("yes-no", {"n": 200, "loadings": even(5, .7), "scale": 2})
    s("item-not-turned", {"n": 150, "loadings": even(5, .7), "turned": (2,), "scale": 7}, warn="q3")
    s("constant-item", {"n": 90, "loadings": even(5, .7), "constant": True}, refuse="No variation")
    s("two-items", {"n": 60, "loadings": even(5, .7)}, roles=q(2), refuse="block.need_items")

    s = book("factor", "items and the factors behind them", "items", q(6))
    two, three = [[.8, 0]] * 3 + [[0, .8]] * 3, [[.8, 0, 0]] * 3 + [[0, .8, 0]] * 3 + [[0, 0, .8]] * 3
    s("one-factor", {"n": 200, "loadings": even(6, .7), "scale": 0}, method="efa", count="1", rotation="none")
    s("one-factor-ordinal", {"n": 300, "loadings": even(6, .7), "scale": 5}, method="efa", count="1", rotation="none")
    s("two-varimax", {"n": 300, "loadings": two, "scale": 0}, method="efa", count="2", rotation="varimax")
    s("two-oblimin", {"n": 300, "loadings": two, "between": .4, "scale": 0}, method="efa", count="2", rotation="oblimin")
    s("two-unrotated", {"n": 300, "loadings": two, "between": .3, "scale": 0}, method="efa", count="2", rotation="none")
    s("cross-loadings", {"n": 400, "loadings": [[.7, 0], [.7, 0], [.5, .4], [.4, .5], [0, .7], [0, .7]], "scale": 0},
      method="efa", count="2", rotation="oblimin")
    s("three-varimax", {"n": 400, "loadings": three, "scale": 0}, roles=q(9), method="efa", count="3", rotation="varimax")
    s("three-oblimin", {"n": 400, "loadings": three, "between": .3, "scale": 0}, roles=q(9), method="efa", count="3",
      rotation="oblimin")
    s("components-1", {"n": 100, "loadings": even(6, .6)}, method="pca", count="1", rotation="none")
    s("components-2", {"n": 150, "loadings": two, "scale": 0}, method="pca", count="2", rotation="none")
    s("components-5", {"n": 150, "loadings": two, "scale": 0}, method="pca", count="5", rotation="none")
    s("n60-gaps", {"n": 66, "loadings": even(5, .7), "scale": 0, "missing": .01}, roles=q(5), method="efa", count="1",
      rotation="none")
    s("n59", {"n": 59, "loadings": even(5, .7), "scale": 0}, roles=q(5), method="efa", count="1", rotation="none",
      refuse="at least 60 listwise complete")
    s("turned-one-factor", {"n": 200, "loadings": even(6, .7), "scale": 0}, method="efa", count="1", rotation="oblimin",
      refuse="at least two factors")
    s("turned-components", {"n": 200, "loadings": two, "scale": 0}, method="pca", count="2", rotation="varimax",
      refuse="without rotation")
    s("copied-item", {"n": 200, "loadings": even(6, .7), "copied": True}, method="efa", count="1", rotation="none",
      refuse="singular or nearly singular")
    s("constant-item", {"n": 200, "loadings": even(6, .7), "constant": True}, method="efa", count="1", rotation="none",
      refuse="Constant items")
    s("as-many-as-items", {"n": 200, "loadings": even(3, .7), "scale": 0}, roles=q(3), method="efa", count="3",
      rotation="none", refuse="fewer than the item count")

    # ================================================== associations
    xy = {"x": "x", "y": "y"}
    s = book("correlation", "two measurements of the same people", "cloud", xy)
    for how in ("pearson", "spearman"):
        s(f"{how}-positive", {"n": 50, "r": .5}, method=how)
        s(f"{how}-negative", {"n": 30, "r": -.7}, method=how)
        s(f"{how}-none", {"n": 100, "r": 0}, method=how)
        s(f"{how}-weak-n1000", {"n": 1000, "r": .1}, method=how)
        s(f"{how}-gaps", {"n": 60, "r": .5, "missing": .2}, "missing at random (MCAR)", method=how)
        s(f"{how}-n5", {"n": 5, "r": .5}, method=how)
        s(f"{how}-n4", {"n": 4, "r": .5}, method=how, refuse="At least five complete pairs")
        s(f"{how}-constant", {"n": 20, "constant": True}, method=how, refuse="variation")
    s("pearson-gaps-by-x", {"n": 80, "r": .6, "missing": .3, "how": "by x"}, "missing by another variable (MAR)", method="pearson")
    s("pearson-gaps-by-itself", {"n": 80, "r": .6, "missing": .3, "how": "by itself"}, "missing by its own value (MNAR)",
      method="pearson")
    s("pearson-exact", {"n": 20, "relation": "exact"}, "every point lies on one line: r = 1", method="pearson")
    s("pearson-extreme", {"n": 40, "r": .6, "extreme": True}, "one point far away", method="pearson")
    s("pearson-curved", {"n": 100, "relation": "curved"}, "a U: strongly dependent, and r near 0", method="pearson")
    s("spearman-curved", {"n": 100, "relation": "curved"}, method="spearman")
    s("spearman-bent", {"n": 60, "relation": "bent"}, "it rises everywhere and is no line", method="spearman")
    s("spearman-ties", {"n": 80, "r": .5, "scale": 5}, method="spearman", levels={"x": "ordinal", "y": "ordinal"})
    s("spearman-yes-no-ties", {"n": 60, "r": .6, "scale": 2}, method="spearman", levels={"x": "ordinal", "y": "ordinal"})
    s("pearson-of-ranks", {"n": 40, "scale": 5}, "Pearson for an ordinal variable", method="pearson",
      levels={"x": "ordinal", "y": "ordinal"}, refuse="quantitative")

    many = {"items": ["x", "y", "z1", "z2"]}
    s = book("matrix", "several measurements of the same people", "cloud", many)
    s("pearson-4", {"n": 60, "others": 2}, method="pearson")
    s("spearman-4", {"n": 60, "others": 2, "scale": 7}, method="spearman", levels=dict.fromkeys(("x", "y", "z1", "z2"), "ordinal"))
    s("pearson-gaps", {"n": 60, "others": 2, "missing": .3}, "every pair has its own people", method="pearson")
    s("spearman-8", {"n": 100, "others": 6}, method="spearman", roles={"items": ["x", "y", *(f"z{k}" for k in range(1, 7))]})
    s("9-variables", {"n": 100, "others": 7}, method="spearman", roles={"items": ["x", "y", *(f"z{k}" for k in range(1, 8))]},
      refuse="block.max_items")

    s = book("correlation_table", "a table of correlations with tests", "cloud", many)
    for how, adjust, missing in (("pearson", "holm", "pairwise"), ("pearson", "bh", "listwise"), ("pearson", "bonferroni", "pairwise"),
                                 ("spearman", "bh", "pairwise"), ("spearman", "holm", "listwise"),
                                 ("spearman", "bonferroni", "pairwise")):
        s(f"{how}-{adjust}-{missing}", {"n": 70, "others": 2, "missing": .15}, method=how, adjust=adjust, missing=missing)
    s("n1000", {"n": 1000, "r": .1, "others": 1}, roles={"items": ["x", "y", "z1"]}, method="pearson")
    s("listwise-too-few", {"n": 8, "others": 2, "missing": .6}, method="pearson", missing="listwise", refuse="rows have every variable")

    s = book("partial_correlation", "an association with other variables held constant", "cloud",
             {"x": "x", "ys": ["y"], "controls": ["z1"]}, adjust="holm")
    s("pearson-one", {"n": 80}, method="pearson")
    s("spearman-one", {"n": 80, "scale": 7}, method="spearman", levels=dict.fromkeys(("x", "y", "z1"), "ordinal"))
    for adjust in ("holm", "bh", "bonferroni", "none"):
        s(f"three-{adjust}", {"n": 60, "others": 4, "missing": .05}, method="pearson", adjust=adjust,
          roles={"x": "x", "ys": ["y", "z1", "z2"], "controls": ["z3", "z4"]})
    s("five-controls", {"n": 50, "others": 5}, method="pearson", roles={"x": "x", "ys": ["y"], "controls": [f"z{k}" for k in range(1, 6)]})
    s("n-small", {"n": 7, "others": 1}, method="pearson")
    s("spearman-three", {"n": 70, "others": 3}, method="spearman", adjust="bh",
      roles={"x": "x", "ys": ["y", "z1"], "controls": ["z2", "z3"]})
    s("control-is-x", {"n": 40, "relation": "exact"}, "the control determines x", method="pearson",
      roles={"x": "x", "ys": ["z1"], "controls": ["y"]}, refuse="determine")
    s("constant-control", {"n": 40, "constant": True}, method="pearson", roles={"x": "x", "ys": ["z1"], "controls": ["y"]},
      refuse="same value in every complete row")

    several = {"x": "x", "ys": ["y", "z1", "z2"]}
    s = book("batch_correlation", "one measurement with several others", "cloud", several)
    for how, adjust, p in (("pearson", "holm", "asymptotic"), ("pearson", "bonferroni", "asymptotic"), ("spearman", "bh", "asymptotic"),
                           ("spearman", "holm", "permutation"), ("kendall", "none", "asymptotic"), ("kendall", "bh", "asymptotic")):
        s(f"{how}-{adjust}-{p}", {"n": 50, "others": 2, "missing": .05}, method=how, adjust=adjust, spearman_p=p)
    s("kendall-ties", {"n": 60, "others": 2, "scale": 5}, method="kendall", adjust="holm",
      levels=dict.fromkeys(("x", "y", "z1", "z2"), "ordinal"))
    s("spearman-ties", {"n": 60, "others": 2, "scale": 4}, method="spearman", adjust="bonferroni", spearman_p="asymptotic",
      levels=dict.fromkeys(("x", "y", "z1", "z2"), "ordinal"))

    # ================================================== categories
    ab = {"a": "a", "b": "b"}
    s = book("chi", "two category variables", "table", ab)
    s("2x2", {"counts": [[30, 20], [18, 32]]})
    s("2x2-sparse", {"counts": [[9, 1], [3, 7]]}, "expected counts below 5: Fisher's test too")
    s("2x2-zero-cell", {"counts": [[12, 0], [5, 9]]})
    s("3x4", {"counts": [[20, 12, 9, 14], [8, 15, 17, 10], [11, 9, 13, 22]], "missing": 4})
    s("independent", {"counts": [[20, 40], [10, 20], [30, 60]]}, "no association at all: chi-square is 0")
    s("perfect", {"counts": [[25, 0, 0], [0, 25, 0], [0, 0, 25]]}, "V is 1")
    s("5x5-sparse", {"counts": [[3, 1, 0, 2, 1], [1, 4, 1, 0, 0], [0, 2, 5, 1, 1], [1, 0, 1, 3, 2], [2, 1, 0, 1, 4]]}, warn="expected")
    s("n10", {"counts": [[3, 2], [1, 4]]})
    s("n9", {"counts": [[3, 2], [1, 3]]}, refuse="At least ten complete")
    s("one-row", {"counts": [[12, 8]]}, refuse="2 to 10 observed categories")
    s("11-columns", {"counts": [[3] * 11, [2] * 11]}, refuse="2 to 10 observed categories")
    s("n2000", {"counts": [[500, 500], [470, 530]]}, "a small difference in a large sample")

    s = book("goodness_of_fit", "a distribution against an expected one", "categories", {"variable": "y"})
    equal = lambda *names: json.dumps({"kind": "share", "values": {n: 100 / len(names) for n in names}})  # noqa: E731
    share = lambda **values: json.dumps({"kind": "share", "values": values})  # noqa: E731
    s("equal", {"counts": {"a": 30, "b": 22, "c": 18}}, expected=equal("a", "b", "c"))
    s("unequal", {"counts": {"a": 50, "b": 30, "c": 20}}, expected=share(a=60, b=25, c=15))
    s("as-expected", {"counts": {"a": 60, "b": 25, "c": 15}}, "chi-square is 0", expected=share(a=60, b=25, c=15))
    s("monte-carlo", {"counts": {"a": 8, "b": 3, "c": 1, "d": 6}}, expected=equal("a", "b", "c", "d"), p_value="monte_carlo")
    s("two-categories", {"counts": {"a": 40, "b": 60}}, expected=equal("a", "b"))
    s("small-expected", {"counts": {"a": 9, "b": 5, "c": 1}}, expected=share(a=60, b=35, c=5), warn="expected")
    s("n4", {"counts": {"a": 3, "b": 1}}, expected=equal("a", "b"), refuse="At least five values")
    s("wrong-sum", {"counts": {"a": 30, "b": 20}}, expected=share(a=60, b=30), refuse="expected.sum")

    s = book("one_proportion", "one share against a known one", "categories", {"variable": "y"}, category="yes")
    s("two-sided", {"counts": {"yes": 34, "no": 26}}, reference="50")
    s("greater", {"counts": {"yes": 34, "no": 26}}, reference="50", alternative="greater")
    s("less", {"counts": {"yes": 12, "no": 48}, "missing": 5}, reference="30", alternative="less")
    s("everybody", {"counts": {"yes": 20}}, "100 per cent", reference="90")
    s("rare", {"counts": {"yes": 1, "no": 199}}, reference="2")
    s("nobody", {"counts": {"no": 25, "maybe": 3, "yes": 0}}, "the category does not occur", reference="10",
      refuse="block.choose_option")
    s("n5", {"counts": {"yes": 4, "no": 1}}, reference="50")
    s("n4", {"counts": {"yes": 3, "no": 1}}, reference="50", refuse="At least five values")
    s("reference-0", {"counts": {"yes": 10, "no": 10}}, reference="0", refuse="block.option_between")

    yes = {"outcome": "answer", "group": "group"}
    s = book("two_proportions", "a share in two independent groups", "shares", yes, category="yes")
    for test in ("fisher", "z"):
        for side in ("two-sided", "greater", "less"):
            s(f"{test}-{side}", {"yes": [28, 15], "sizes": [40, 40]}, test=test, alternative=side)
    s("uneven-groups", {"yes": [9, 60], "sizes": [12, 150], "missing": 3}, test="fisher")
    s("none-in-one", {"yes": [0, 7], "sizes": [20, 20]}, test="fisher")
    s("all-in-one", {"yes": [15, 6], "sizes": [15, 15]}, test="fisher")
    s("no-difference", {"yes": [10, 20], "sizes": [20, 40]}, test="z")
    s("n3", {"yes": [3, 1], "sizes": [3, 3]}, test="fisher")
    s("n2", {"yes": [2, 1], "sizes": [2, 8]}, test="fisher", refuse="At least three people per group")
    s("nobody-at-all", {"yes": [0, 0], "sizes": [20, 20]}, test="fisher", refuse="block.choose_option")
    s("three-groups", {"yes": [5, 6, 7], "sizes": [10, 10, 10]}, test="fisher", refuse="Exactly two groups")

    ba = {"before": "before", "after": "after"}
    s = book("mcnemar", "the same people, yes or no twice", "changes", ba, category="yes")
    for test in ("exact", "midp"):
        for side in ("two-sided", "greater", "less"):
            s(f"{test}-{side}", {"both": 20, "gained": 14, "lost": 5, "none": 21}, test=test, alternative=side)
    s("chi2", {"both": 30, "gained": 25, "lost": 12, "none": 40}, test="chi2")
    s("corrected", {"both": 30, "gained": 25, "lost": 12, "none": 40, "missing": 6}, test="corrected")
    s("one-direction", {"both": 10, "gained": 8, "lost": 0, "none": 12}, "nobody went back", test="exact")
    s("nobody-changed", {"both": 12, "gained": 0, "lost": 0, "none": 13}, "no change at all", test="exact")
    s("chi2-one-sided", {"both": 10, "gained": 8, "lost": 2, "none": 12}, test="chi2", alternative="greater", refuse="two-sided")
    s("n4", {"both": 1, "gained": 1, "lost": 1, "none": 1}, test="exact", refuse="At least five complete pairs")

    k3 = {"items": ["a1", "a2", "a3"]}
    s = book("multiple_response", "a question that allows several answers", "answers", k3)
    s("answered", {"n": 80, "likely": [.6, .4, .2]}, base="answered")
    s("selecting-by-frequency", {"n": 80, "likely": [.2, .5, .3]}, base="selecting", order="frequency")
    s("asked-with-gaps", {"n": 120, "likely": [.6, .4, .2], "skipped": .15, "asked": .8}, base="asked",
      roles={**k3, "asked": "asked"})
    s("none-of-these", {"n": 100, "likely": [.3, .2, .1], "none": True}, base="answered", roles={"items": ["a1", "a2", "a3", "none"]},
      none="none")
    s("ten-answers", {"n": 150, "likely": [.05 * k for k in range(1, 11)]}, roles={"items": [f"a{k}" for k in range(1, 11)]})
    s("groups", {"n": 160, "likely": [.5, .4, .3], "groups": 3, "differ": .1}, roles={**k3, "group": "group"}, compare="none")
    for adjust in ("holm", "bh", "bonferroni"):
        s(f"compared-{adjust}", {"n": 200, "likely": [.5, .4, .3], "groups": 2, "differ": .15, "linked": True},
          roles={**k3, "group": "group"}, compare="asymptotic", adjust=adjust)
    s("compared-permutation", {"n": 90, "likely": [.5, .3, .15], "groups": 3, "differ": .12}, roles={**k3, "group": "group"},
      compare="permutation", adjust="holm")
    s("nobody-answered", {"n": 30, "likely": [.5, .4, .3], "skipped": 1.0}, refuse="Nobody answered")
    s("compared-everyone-alike", {"n": 60, "likely": [0, 0, 0], "groups": 2, "everyone": 0}, roles={**k3, "group": "group"},
      compare="asymptotic", refuse="Everyone gave the same answers")

    # ================================================== one sample and groups
    y = {"variable": "y"}
    s = book("one_sample", "one group against a known value", "one", y)
    for test in ("t", "wilcoxon", "sign"):
        for side in ("two-sided", "greater", "less"):
            s(f"{test}-{side}", {"n": 24, "place": 52}, method=test, reference="50", alternative=side)
    s("t-n3", {"n": 3}, method="t", reference="50")
    s("t-n2", {"n": 2}, method="t", reference="50", refuse="At least three values")
    s("t-n1000", {"n": 1000, "place": 50.5, "missing": .1}, method="t", reference="50")
    s("t-constant", {"n": 20, "constant": 50.0}, method="t", reference="45", refuse="so its mean cannot be tested")
    s("wilcoxon-ties", {"n": 30, "scale": 5}, method="wilcoxon", reference="3", levels={"y": "ordinal"})
    s("wilcoxon-skewed-n100", {"n": 100, "shape": "skewed"}, method="wilcoxon", reference="48")
    s("wilcoxon-all-above", {"n": 10, "place": 90}, "every value is above", method="wilcoxon", reference="30")
    s("wilcoxon-4-differ", {"n": 4}, method="wilcoxon", reference="50", refuse="at least five values that differ")
    s("sign-ties", {"n": 40, "scale": 5}, method="sign", reference="3", levels={"y": "ordinal"})
    s("sign-n1000", {"n": 1000, "shape": "heavy"}, method="sign", reference="50")
    s("sign-all-equal", {"n": 20, "constant": 50.0}, method="sign", reference="50", refuse="at least five values that differ")

    g = {"outcome": "y", "group": "group"}
    s = book("groups", "two independent groups", "groups", g)
    for test in ("welch", "mannwhitney"):
        s(f"{test}-balanced", {"sizes": [20, 20], "shifts": [0, .5]}, method=test)
        s(f"{test}-no-effect", {"sizes": [50, 50]}, method=test)
        s(f"{test}-large-effect", {"sizes": [20, 20], "shifts": [0, 3]}, method=test)
        s(f"{test}-uneven", {"sizes": [10, 100], "shifts": [.8, 0], "spreads": [3, 1]}, "the small group has the larger spread", method=test)
        s(f"{test}-skewed-gaps", {"sizes": [30, 40], "shifts": [0, .4], "shape": "skewed", "missing": .1, "no_group": 4}, method=test)
        s(f"{test}-n3", {"sizes": [3, 3], "shifts": [0, 1]}, method=test)
        s(f"{test}-n2", {"sizes": [2, 12]}, method=test, refuse="At least three observations per group")
        s(f"{test}-constant", {"sizes": [10, 10], "constant": ["a", "b"]}, method=test, refuse="no variation")
    s("welch-heavy", {"sizes": [60, 60], "shifts": [0, .3], "shape": "heavy"}, method="welch")
    s("welch-n2000", {"sizes": [1000, 1000], "shifts": [0, .1]}, method="welch")
    s("mannwhitney-ties", {"sizes": [35, 25], "shifts": [0, .6], "scale": 5}, method="mannwhitney", levels={"y": "ordinal"})
    s("mannwhitney-no-overlap", {"sizes": [12, 12], "shifts": [0, 9]}, "every value of one group is above the other", method="mannwhitney")
    s("welch-of-ranks", {"sizes": [20, 20], "scale": 5}, method="welch", levels={"y": "ordinal"}, refuse="quantitative outcome")
    s("welch-one-constant", {"sizes": [12, 12], "shifts": [0, 1], "constant": ["a"]}, "one group has no spread", method="welch")
    s("clustered", {"sizes": [24, 24], "shifts": [0, .5]}, "people in classes; the design is not independent, and the table cannot show it",
      design="clustered observations, not confirmed as independent", method="welch", confirm=False, refuse="independent groups")

    s = book("omnibus", "three and more independent groups", "groups", g)
    for test in ("anova", "welch", "kruskal"):
        s(f"{test}-3", {"sizes": [20, 20, 20], "shifts": [0, .5, 1]}, method=test)
        s(f"{test}-no-effect", {"sizes": [25] * 4}, method=test)
        s(f"{test}-uneven", {"sizes": [8, 20, 45], "shifts": [0, .3, .9], "spreads": [2, 1, .5], "missing": .05}, method=test)
        s(f"{test}-8-groups", {"sizes": [12] * 8, "shifts": [0, .2, .4, .6, .8, 1, .5, 0]}, method=test)
        s(f"{test}-constant", {"sizes": [8] * 3, "constant": ["a", "b", "c"]}, method=test, refuse="no variation")
    s("kruskal-ties", {"sizes": [20, 25, 30], "shifts": [0, .4, .8], "scale": 5}, method="kruskal", levels={"y": "ordinal"})
    s("kruskal-small", {"sizes": [4, 4, 4], "shifts": [0, 1, 2]}, "every division of twelve people counted", method="kruskal")
    s("anova-n1500", {"sizes": [500, 500, 500], "shifts": [0, .1, .1]}, method="anova")
    s("9-groups", {"sizes": [8] * 9}, method="anova", refuse="block.group_count")
    s("two-groups", {"sizes": [10, 10]}, method="anova", refuse="block.two_groups_for_omnibus")

    s = book("batch_groups", "several outcomes in the same groups", "groups", {"group": "group", "outcomes": ["y1", "y2", "y3"]})
    for adjust in ("holm", "bh", "bonferroni", "none"):
        s(f"three-groups-{adjust}", {"sizes": [15, 20, 25], "shifts": [0, .5, 1], "outcomes": 3, "missing": .03}, adjust=adjust)
    s("two-mannwhitney", {"sizes": [25, 30], "shifts": [0, .6], "outcomes": 3}, adjust="holm", two_group_method="mannwhitney")
    s("two-welch", {"sizes": [25, 30], "shifts": [0, .6], "spreads": [1, 2], "outcomes": 3}, adjust="bh", two_group_method="welch")
    s("ties", {"sizes": [20, 20, 20], "shifts": [0, .5, .9], "scale": 5, "outcomes": 2}, adjust="holm",
      roles={"group": "group", "outcomes": ["y1", "y2"]}, levels={"y1": "ordinal", "y2": "ordinal"})

    # ================================================== the same people again
    s = book("paired", "the same people before and after", "pairs", ba)
    for test in ("paired_t", "wilcoxon"):
        s(f"{test}-change", {"n": 30}, method=test)
        s(f"{test}-no-change", {"n": 40, "change": 0}, method=test)
        s(f"{test}-large", {"n": 20, "change": -2.5, "r": .9}, method=test)
        s(f"{test}-gaps", {"n": 60, "missing": .1, "shape": "skewed"}, method=test)
        s(f"{test}-n5", {"n": 5, "change": 1}, method=test)
        s(f"{test}-n4", {"n": 4, "change": 1}, method=test, refuse="At least five complete paired")
    s("paired_t-exactly", {"n": 20, "exactly": 5.0}, "everybody changes by five", method="paired_t", refuse="Difference scores have no variation")
    s("wilcoxon-ties", {"n": 50, "scale": 5}, method="wilcoxon", levels={"before": "ordinal", "after": "ordinal"})
    s("wilcoxon-many-same", {"n": 60, "same": .6}, "more than half do not change", method="wilcoxon")
    s("wilcoxon-n200", {"n": 200, "change": .15}, method="wilcoxon")
    s("wilcoxon-nothing-changes", {"n": 20, "exactly": 0.0}, method="wilcoxon", refuse="nonzero differences")

    t = lambda k: {"measures": [f"t{i + 1}" for i in range(k)]}  # noqa: E731
    s = book("repeated", "the same people at three and more times", "waves", t(3))
    for test in ("rm_anova", "friedman"):
        s(f"{test}-3", {"n": 25, "means": [0, .4, .6]}, method=test)
        s(f"{test}-no-effect", {"n": 40, "means": [0, 0, 0, 0]}, roles=t(4), method=test)
        s(f"{test}-fading", {"n": 40, "means": [0, .3, .5, .6, .6], "r": .8, "fading": True, "spreads": [1, 1, 2, 2, 3]},
          "sphericity is broken", roles=t(5), method=test)
        s(f"{test}-8-times", {"n": 20, "means": [.1 * k for k in range(8)], "missing": .01}, roles=t(8), method=test)
        s(f"{test}-n8", {"n": 8, "means": [0, 1, 2]}, method=test)
        s(f"{test}-n7", {"n": 7, "means": [0, 1, 2]}, method=test, refuse="At least eight complete")
    s("friedman-ties", {"n": 40, "means": [0, .3, .8], "scale": 5}, method="friedman", levels=dict.fromkeys(("t1", "t2", "t3"), "ordinal"))
    s("rm_anova-exactly", {"n": 12, "means": [0, .5, 1], "exactly": True}, "everybody changes by the same", method="rm_anova",
      refuse="within-subject error variance")

    # ================================================== models
    x = lambda k: {"outcome": "y", "predictors": [f"x{i + 1}" for i in range(k)]}  # noqa: E731
    s = book("regression", "an outcome and quantitative predictors", "model", x(2))
    s("one", {"n": 40, "effects": (.6,)}, roles=x(1))
    s("two", {"n": 60, "effects": (.5, .3)})
    s("five-gaps", {"n": 120, "effects": (.5, .3, 0, -.4, .1), "missing": .02}, roles=x(5))
    s("no-effect", {"n": 80, "effects": (0, 0)})
    s("near", {"n": 80, "effects": (.5, .3), "near": .97}, "the predictors go together by .97", warn="VIF")
    s("uneven", {"n": 100, "effects": (.5, .3), "uneven": True}, "the spread grows with x1", hc3="no")
    s("uneven-hc3", {"n": 100, "effects": (.5, .3), "uneven": True}, hc3="yes")
    s("skewed-hc3", {"n": 60, "effects": (.5, .3), "shape": "skewed"}, hc3="yes")
    s("extreme", {"n": 40, "effects": (.5, .3), "extreme": True}, "one person with great weight", warn="Cook")
    s("n15", {"n": 15, "effects": (.5, .3)})
    s("n14", {"n": 14, "effects": (.5, .3)}, refuse="need at least 15")
    s("copied", {"n": 40, "effects": (.5, .3), "copied": True}, refuse="perfectly collinear")
    s("constant-predictor", {"n": 40, "effects": (.5, .3), "constant": True}, refuse="meaningful variation")
    s("exact", {"n": 40, "effects": (.5, .3), "exact": True}, "y is a sum of the predictors: what is left over are rounding errors, and so is every test of them",
      warn="gives the outcome exactly", apart="^F$|^F:p$|^breusch|^shapiro|^cook|:[tp]$")
    s("six-predictors", {"n": 200, "effects": (.1,) * 6}, roles=x(6), refuse="block.max_items")

    s = book("logistic", "a yes-or-no outcome and quantitative predictors", "events", x(2), levels={"y": "nominal"}, loose=10)
    s("one", {"n": 100, "effects": (.8,)}, roles=x(1))
    s("two", {"n": 150, "effects": (.8, -.5)})
    s("four-gaps", {"n": 300, "effects": (.6, -.4, 0, .3), "missing": .02}, roles=x(4))
    s("no-effect", {"n": 200, "effects": (0, 0)})
    s("rare", {"n": 600, "effects": (.6, .3), "level": -2.6}, "about one in twelve has the event")
    s("near", {"n": 300, "effects": (.6, .3), "near": .95})
    s("n50", {"n": 50, "effects": (.5,)}, roles=x(1))
    s("n49", {"n": 49, "effects": (.5,)}, roles=x(1), refuse="need at least 50")
    s("too-few-events", {"n": 100, "effects": (.3, .3), "level": -3.0}, refuse="Too few events")
    s("separated", {"n": 100, "effects": (.5, .5), "apart": "completely"}, refuse="Perfect separation")

    lm = {**x(2), "factors": ["f"]}
    s = book("logistic_model", "a yes-or-no outcome, categories and products", "events", lm, event="yes")
    base = {"n": 400, "effects": (.6, -.4), "factor": (0, .5, 1), "codes": ("yes", "no")}
    refs = lambda **r: json.dumps(r)  # noqa: E731
    s("factor", base, references=refs(f="a"))
    s("factor-other-reference", base, references=refs(f="c"))
    s("two-factors", {**base, "second": (0, -.5)}, roles={**lm, "factors": ["f", "g"]}, references=refs(f="a", g="p"))
    for weights, adjust in (("equal", "holm"), ("proportional", "bh"), ("equal", "bonferroni"), ("proportional", "none")):
        s(f"compared-{weights}-{adjust}", {**base, "second": (0, -.5, .4), "missing": .02}, roles={**lm, "factors": ["f", "g"]},
          references=refs(f="a", g="p"), compare="f", weights=weights, adjust=adjust)
    s("product-numbers", base, roles={**lm, "product_a": "x1", "product_b": "x2"}, references=refs(f="a"), center="yes")
    s("product-category", base, roles={**lm, "product_a": "f", "product_b": "x1"}, references=refs(f="b"), compare="f", center="yes")
    s("product-categories", {**base, "n": 600, "second": (0, .6)}, roles={**lm, "factors": ["f", "g"], "product_a": "f", "product_b": "g"},
      references=refs(f="a", g="p"), compare="f")
    s("separated-category", {**base, "apart": "category"}, "nobody in category a has the event", references=refs(f="b"),
      refuse="uasi-complete separation")
    s("too-few", {**base, "n": 40}, references=refs(f="a"), refuse="Too few people")

    fab = {"outcome": "y", "a": "a", "b": "b"}
    s = book("factorial", "two category variables and their product", "cells", fab)
    six = [[10, 14, 9], [12, 8, 15]]
    for squares in ("II", "III"):
        s(f"type-{squares}", {"sizes": six, "main_a": [0, 3], "main_b": [0, 1, 2], "together": 1.0}, squares=squares)
        for compare, focus in (("marginal", "a"), ("marginal", "b"), ("simple", "a"), ("simple", "b")):
            s(f"{squares}-{compare}-{focus}", {"sizes": six, "main_a": [0, 3], "main_b": [0, 1, 2], "together": .8, "missing": .02},
              squares=squares, compare=compare, focus=focus, adjust={"a": "holm", "b": "bh"}[focus],
              **({"weights": {"a": "equal", "b": "proportional"}[focus]} if compare == "marginal" else {}))
    s("balanced", {"sizes": [[10, 10], [10, 10]], "main_a": [0, 2]}, "balanced: both types agree", squares="III")
    s("uncorrected-3x3", {"sizes": [[6, 7, 8], [9, 6, 7], [7, 8, 6]], "main_b": [0, 2, 4]}, squares="II", compare="marginal", focus="b",
      weights="equal", adjust="none")
    s("bonferroni-5x2", {"sizes": [[6, 5]] * 5, "main_a": [0, 1, 2, 3, 4]}, squares="III", compare="marginal", focus="a", weights="equal",
      adjust="bonferroni")
    s("empty-cell", {"sizes": [[10, 0], [10, 10]]}, squares="III", refuse="has nobody in it")
    s("one-in-a-cell", {"sizes": [[10, 1], [10, 10]]}, squares="II", refuse="at least two people")

    cov = {"outcome": "y", "group": "group", "covariates": ["x1"]}
    s = book("ancova", "groups with a covariate", "model", cov)
    s("two-groups", {"n": 60, "effects": (.6,), "group": (0, 4)}, mode="ancova")
    s("three-two-covariates", {"n": 120, "effects": (.5, .3), "group": (0, 3, 6)}, roles={**cov, "covariates": ["x1", "x2"]}, mode="ancova")
    s("six-groups-gaps", {"n": 260, "effects": (.5,), "group": (0, 1, 2, 3, 4, 5), "missing": .01}, mode="ancova")
    s("no-effect", {"n": 100, "effects": (.5,), "group": (0, 0, 0)}, mode="ancova")
    s("own-slopes", {"n": 150, "effects": (.3,), "group": (0, 0), "product": .9}, "the slopes differ", mode="interaction")
    s("own-slopes-refused", {"n": 150, "effects": (.3,), "group": (0, 0), "product": .9}, mode="ancova", refuse="interaction detected")
    s("few", {"n": 14, "effects": (.5,), "group": (0, 4)}, mode="ancova", refuse="At least eight complete")

    s = book("linear_model", "an outcome, numbers, categories and a product", "model", lm)
    base = {"n": 150, "effects": (.5, .3), "factor": (0, 3, 6)}
    for reference in ("first", "last", "most_frequent"):
        s(f"reference-{reference}", base, reference=reference)
    s("two-factors-gaps", {**base, "second": (0, 4), "missing": .02}, roles={**lm, "factors": ["f", "g"]})
    s("product-numbers", {**base, "factor": (), "product": .3}, roles={**x(2), "product_a": "x1", "product_b": "x2"}, center="yes")
    s("product-numbers-not-centred", {**base, "factor": (), "product": .3}, roles={**x(2), "product_a": "x1", "product_b": "x2"}, center="no")
    s("product-category-hc3", {**base, "product": .4, "uneven": True}, roles={**lm, "product_a": "x1", "product_b": "f"}, center="yes", hc3="yes")
    s("product-categories", {**base, "second": (0, 4)}, roles={**lm, "factors": ["f", "g"], "product_a": "f", "product_b": "g"})
    s("only-categories", base, roles={"outcome": "y", "factors": ["f"]})
    s("bound-categories", {**base, "second": (0, 2, 4), "bind": True}, "one category of g occurs only with one of f",
      roles={**lm, "factors": ["f", "g"]}, refuse="collinear")
    s("yes-no-outcome", {**base}, roles={"outcome": "y", "predictors": ["x1"]}, maker="events",
      refuse="logistic regression")

    med = {"x": "x", "mediators": ["m1"], "y": "y"}
    s = book("mediation", "a cause, mediators and an outcome", "paths", med, resamples="1000")
    s("one-mediator", {"n": 150})
    s("two-covariates", {"n": 200}, roles={**med, "mediators": ["m1", "m2"], "covariates": ["c1", "c2"]})
    s("no-indirect", {"n": 150, "a": (0, 0)}, "the cause does not move the mediator")
    s("hc3", {"n": 150, "uneven": True}, hc3="yes")
    s("5000", {"n": 80, "missing": .02}, resamples="5000")
    s("too-few", {"n": 12}, refuse="Not enough complete cases")

    mod = {"x": "x", "w": "w", "y": "y"}
    s = book("moderation", "an effect that depends on a third variable", "paths", mod)
    s("numbers", {"n": 200, "on_c": .4})
    s("centred", {"n": 200, "on_c": .4}, center="mean")
    s("no-product", {"n": 200, "on_c": 0})
    s("two-groups-hc3", {"n": 160, "on_c": .5, "binary": True, "uneven": True}, hc3="yes")
    s("covariates-gaps", {"n": 220, "on_c": .3, "missing": .02}, roles={**mod, "covariates": ["c1"]}, center="mean", hc3="yes")

    cp = {**med, "w": "w"}
    s = book("conditional_process", "a mediated effect that depends on a third variable", "paths", cp, resamples="1000")
    s("model-7", {"n": 200, "on_a": .3}, method="7")
    s("model-7-covariate", {"n": 200, "on_a": .3}, method="7", roles={**cp, "covariates": ["c1"]})
    s("model-7-two-values", {"n": 200, "on_a": .4, "binary": True}, method="7")
    s("model-14", {"n": 200, "on_b": .3}, method="14")
    s("model-14-centred-hc3", {"n": 200, "on_b": .3, "uneven": True}, method="14", center="mean", hc3="yes")
    s("model-not-chosen", {"n": 200}, refuse="block.choose_option")
    # ================================================== the rarer options
    s = book("factor", "items and the factors behind them", "items", q(12))
    s("four-factors", {"n": 500, "loadings": [[.8 if k == i // 3 else 0 for k in range(4)] for i in range(12)], "scale": 0}, method="efa", count="4", rotation="varimax")
    s = book("mediation", "a cause, mediators and an outcome", "paths", med)
    s("10000", {"n": 100}, resamples="10000")
    s("sensitivity", {"n": 100}, "the power of the study is simulated beside the result", resamples="1000", sensitivity="500")
    s = book("conditional_process", "a mediated effect that depends on a third variable", "paths", cp)
    s("10000", {"n": 120, "on_a": .3}, method="7", resamples="10000")
    s("sensitivity", {"n": 120, "on_b": .3}, method="14", resamples="1000", sensitivity="500")
    s = book("moderation", "an effect that depends on a third variable", "paths", mod)
    s("sensitivity", {"n": 120, "on_c": .4}, sensitivity="500")

    # ================================================== a word among the numbers
    five, both = {"n": 90, "loadings": even(5, .7), "scale": 7}, {"sizes": [20, 20, 20], "shifts": [0, .5, 1]}
    for method, maker, given, roles, column, options, sentence in (
            ("explore", "groups", both, {"variable": "y", "group": "group"}, "y", {}, "non-numeric values"),
            ("alpha", "items", five, q(5), "q1", {}, "non-numeric responses"), ("omega", "items", five, q(5), "q1", {}, "non-numeric responses"),
            ("item_diagnostics", "items", five, q(5), "q1", {"ci": "0"}, "non-numeric responses"),
            ("factor", "items", five, q(5), "q1", {"method": "efa", "count": "1", "rotation": "none"}, "non-numeric responses"),
            ("correlation", "cloud", {"n": 40}, xy, "y", {"method": "pearson"}, "non-numeric responses"), ("matrix", "cloud", {"n": 40, "others": 2}, many, "y", {"method": "pearson"}, "non-numeric responses"),
            
            ("partial_correlation", "cloud", {"n": 40}, {"x": "x", "ys": ["y"], "controls": ["z1"]}, "y", {"method": "pearson"}, "holds text"), 
            ("one_sample", "one", {"n": 30}, {"variable": "y"}, "y", {"method": "t", "reference": "50"}, "holds text"), ("groups", "groups", {"sizes": [20, 20]}, g, "y", {"method": "welch"}, "non-numeric responses"),
            ("omnibus", "groups", both, g, "y", {"method": "anova"}, "non-numeric responses"), 
            ("paired", "pairs", {"n": 30}, ba, "before", {"method": "paired_t"}, "block.identifier"), ("repeated", "waves", {"n": 30, "means": [0, 0, 0]}, t(3), "t2", {"method": "rm_anova"}, "non-numeric responses"),
            ("regression", "model", {"n": 60}, x(2), "x1", {}, "non-numeric responses"), ("logistic", "events", {"n": 120}, x(2), "x1", {}, "non-numeric responses"),
            ("ancova", "model", {"n": 60, "effects": (.6,), "group": (0, 4)}, cov, "x1", {"mode": "ancova"}, "quantitative numeric data"), ("linear_model", "model", {"n": 60, "factor": (0, 1)}, lm, "x1", {}, "Non-numeric values"),
            ("logistic_model", "events", {"n": 300, "codes": ("yes", "no"), "factor": (0, 1)}, lm, "x1", {"event": "yes", "references": refs(f="a")}, "holds text"),
            ("mediation", "paths", {"n": 80}, med, "m1", {"resamples": "1000"}, "Non-numeric values")):
        levels = {column: "scale", **({"y": "nominal"} if method == "logistic" else {})}
        book(method, "a word among the numbers", maker, roles, levels=levels)("word-among-numbers", {**given, "words": column}, "one person typed a word", refuse=sentence, **options)
    # These leave the word out or the pair uncalculated, and say so.
    for method, maker, given, roles, column, options, sentence in (
            ("correlation_table", "cloud", {"n": 40, "others": 2}, many, "y", {"method": "pearson"}, "are text, not numbers"),
            ("correlation_table", "cloud", {"n": 40, "others": 2}, many, "y", {"method": "pearson", "missing": "listwise"}, "non-numeric value(s) were left out"),
            ("descriptives_many", "cloud", {"n": 40, "others": 2}, {"variables": ["x", "y", "z1"]}, "y", {}, "non-numeric value(s) were left out"),
            ("batch_correlation", "cloud", {"n": 40, "others": 2}, several, "y", {"method": "kendall"}, "non-numeric value(s) were left out"),
            ("batch_correlation", "cloud", {"n": 40, "others": 2}, several, "y", {"method": "pearson"}, "Pairs whose calculation failed"),
            ("batch_groups", "groups", {**both, "outcomes": 2}, {"group": "group", "outcomes": ["y1", "y2"]}, "y1", {}, "non-numeric value(s) were left out")):
        name = "-".join(("word-left-out", *(value for key, value in options.items() if len(value) > 2)))
        book(method, "a word among the numbers", maker, roles, levels={column: "scale"})(name, {**given, "words": column}, "one person typed a word", warn=sentence, **options)

    # ================================================== the same value for everybody, too few people, too many categories
    def refused(key: str, name: str, maker: str, given: dict, roles: dict, sentence: str, why: str = "", /, *, levels: dict | None = None, **options) -> None:
        book(key, "data that the method cannot answer about", maker, roles, levels=levels)(name, given, why, refuse=sentence, **options)

    for method, maker, given, roles, options, sentence in (
            ("alpha", "items", {"n": 0, "loadings": even(4, .7)}, q(4), {}, ""), ("correlation", "cloud", {"n": 0}, xy, {"method": "pearson"}, "At least five complete pairs"),
            ("groups", "groups", {"sizes": [0, 0]}, g, {"method": "welch"}, ""), ("regression", "model", {"n": 0}, x(2), {}, ""), ("paired", "pairs", {"n": 0}, ba, {"method": "paired_t"}, "At least five complete paired"),
            ("one_sample", "one", {"n": 0}, {"variable": "y"}, {"method": "t", "reference": "50"}, "At least three values")):
        refused(method, "nobody", maker, given, roles, sentence, "an empty table", **options)
    refused("regression", "constant-outcome", "model", {"n": 40, "flat": {"y": 5}}, x(2), "outcome needs meaningful variation")
    refused("logistic", "everybody-has-the-event", "events", {"n": 120, "flat": {"y": 1}}, x(2), "", levels={"y": "nominal"})
    refused("logistic", "yes-no-predictor", "events", {"n": 120, "flat": {"x2": 1}}, x(2), "varied quantitative measurements", levels={"y": "nominal"})
    refused("logistic_model", "three-outcomes", "events", {"n": 300, "factor": (0, 1), "renamed": {"y": 3}}, lm, "block.two_categories", event="k00", references=refs(f="a"))
    refused("logistic_model", "13-categories", "events", {"n": 600, "codes": ("yes", "no"), "factor": (0, 1), "renamed": {"f": 13}}, lm, "at most", event="yes", references=refs(f="k00"))
    refused("linear_model", "constant-predictor", "model", {"n": 60, "flat": {"x2": 4.0}, "factor": (0, 1)}, lm, "no variation among the complete cases")
    refused("linear_model", "one-category", "model", {"n": 60, "factor": (0, 1), "flat": {"f": "a"}}, lm, "only one category")
    refused("linear_model", "13-categories", "model", {"n": 200, "factor": (0, 1), "renamed": {"f": 13}}, lm, "at most")
    refused("linear_model", "too-few", "model", {"n": 12, "factor": (0, 1, 2)}, lm, "Not enough complete cases")
    refused("factorial", "constant-outcome", "cells", {"sizes": six, "flat": {"y": 20}}, fab, "at least three different values", squares="III")
    refused("factorial", "7-categories", "cells", {"sizes": [[20, 20], [20, 20]], "renamed": {"a": 7}}, fab, "block.group_count_factorial", squares="III")
    refused("ancova", "7-groups", "model", {"n": 200, "effects": (.5,), "group": (0, 1), "renamed": {"group": 7}}, cov, "2–6 observed categories", mode="ancova")
    refused("ancova", "constant-outcome", "model", {"n": 60, "effects": (.5,), "group": (0, 1), "flat": {"y": 5}}, cov, "meaningful variation", mode="ancova")
    refused("ancova", "constant-covariate", "model", {"n": 60, "effects": (.5,), "group": (0, 1), "flat": {"x1": 5}}, cov, "at least four distinct values", mode="ancova")
    refused("omnibus", "anova-one-constant-group", "groups", {"sizes": [10, 10, 10], "shifts": [0, 1, 2], "constant": ["a"]}, g, "nonzero within-group variation", method="anova")
    refused("omnibus", "welch-one-constant-group", "groups", {"sizes": [10, 10, 10], "shifts": [0, 1, 2], "constant": ["a"]}, g, "nonzero within-group variation", method="welch")
    refused("repeated", "nothing-changes", "waves", {"n": 12, "means": [0, 0, 0], "flat": {"t1": 5, "t2": 5, "t3": 5}}, t(3), "no variation", method="friedman")
    refused("two_proportions", "everybody", "shares", {"yes": [20, 20], "sizes": [20, 20]}, yes, "nothing to compare", category="yes", test="fisher")
    refused("mcnemar", "three-answers", "changes", {"both": 10, "gained": 5, "lost": 5, "none": 10, "renamed": {"after": 3}}, ba, "", category="yes", test="exact")
    refused("chi", "identifier-like", "table", {"counts": [[20] * 2, [20] * 2], "renamed": {"a": 40}}, ab, "2 to 10 observed categories", "forty categories with two people each")
    refused("multiple_response", "13-groups", "answers", {"n": 130, "likely": [.5, .4, .3], "groups": 2, "renamed": {"group": 13}}, {**k3, "group": "group"}, "answers.need.groups", compare="none")
    refused("multiple_response", "one-group", "answers", {"n": 60, "likely": [.5, .4, .3], "groups": 2, "flat": {"group": "g1"}}, {**k3, "group": "group"}, "At least two groups", compare="asymptotic")
    refused("multiple_response", "compared-among-those-asked", "answers", {"n": 100, "likely": [.5, .4, .3], "groups": 2, "asked": .8}, {**k3, "group": "group", "asked": "asked"},
            "choose another base", "somebody without an answer has not refused every answer", compare="asymptotic", base="asked")
    refused("mediation", "yes-no-outcome", "paths", {"n": 100, "renamed": {}, "flat": {}, "binary": True}, {"x": "x", "mediators": ["m1"], "y": "c2"}, "at least three values", "a 0/1 outcome needs another model", levels={"c2": "scale"}, resamples="1000")
    refused("mediation", "constant-mediator", "paths", {"n": 100, "flat": {"m1": 5.0}}, med, "", resamples="1000")
    refused("one_sample", "t-of-ranks", "one", {"n": 30, "scale": 5}, {"variable": "y"}, "quantitative variable", levels={"y": "ordinal"}, method="t", reference="3")
    refused("paired", "t-of-ranks", "pairs", {"n": 30, "scale": 5}, ba, "quantitative outcome", levels={"before": "ordinal", "after": "ordinal"}, method="paired_t")
    refused("repeated", "anova-of-ranks", "waves", {"n": 30, "means": [0, .5, 1], "scale": 5}, t(3), "quantitative outcome", levels=dict.fromkeys(("t1", "t2", "t3"), "ordinal"), method="rm_anova")
    refused("omnibus", "anova-of-ranks", "groups", {**both, "scale": 5}, g, "quantitative outcome", levels={"y": "ordinal"}, method="anova")
    refused("alpha", "items-that-cancel", "items", {"n": 60, "loadings": even(4, .7), "scale": 7, "then": (("line", "q2", "q1", -1, 8), ("line", "q4", "q3", -1, 8))}, q(4), "no variation", "the total is the same for everybody")
    refused("partial_correlation", "one-control-is-the-other", "cloud", {"n": 60, "others": 2, "then": (("line", "z2", "z1", 2, 5),)}, {"x": "x", "ys": ["y"], "controls": ["z1", "z2"]}, "leave one of them out", method="pearson")
    refused("repeated", "constant-differences", "waves", {"n": 30, "means": [0, .5, 1], "then": (("line", "t2", "t1", 1, 3),)}, t(3), "constant difference scores", "everybody rises by three", method="rm_anova")
    refused("factorial", "same-within-every-cell", "cells", {"sizes": six, "main_a": [0, 1], "main_b": [0, 1, 2], "spread": 0}, fab, "", squares="III")
    refused("ancova", "too-few-for-the-interaction", "model", {"n": 24, "effects": (.5,), "group": (0, 1)}, cov, "Not enough complete cases for the group-by-covariate check", mode="interaction")
    refused("logistic", "separated-together", "events", {"n": 120, "apart": "together"}, x(2), "", "no predictor separates the outcome alone, two together do", levels={"y": "nominal"})
    refused("logistic_model", "separated-together", "events", {"n": 300, "apart": "together", "codes": ("yes", "no"), "factor": (0, 1)}, lm, "", "two predictors together", event="yes", references=refs(f="a"))
    both_factors = {"predictors": ["x1"], "factors": ["f", "f2"]}
    refused("logistic_model", "one-factor-is-the-other", "events", {"n": 300, "codes": ("yes", "no"), "factor": (0, 1, .5), "then": (("line", "f2", "f", None, 0),)}, {**lm, **both_factors}, "determine one another",
            "a category that occurs only together with another", event="yes", references=refs(f="a", f2="a"))
    refused("logistic_model", "nobody-is-complete", "events", {"n": 300, "codes": ("yes", "no"), "factor": (0, 1), "then": (("empty", "x1", 0, .5), ("empty", "x2", .5, 1))}, lm, "", "half of the people lack x1, the others x2", event="yes", references=refs(f="a"))
    refused("logistic_model", "nobody-in-the-reference", "events", {"n": 300, "codes": ("yes", "no"), "factor": (0, 1, .5), "then": (("empty where", "x1", "f", "a"),)}, lm, "reference category", event="yes", references=refs(f="a"))
    refused("logistic_model", "too-many-columns", "events", {"n": 900, "codes": ("yes", "no"), "factor": (0, 1), "second": (0, 1), "renamed": {"f": 12, "g": 11}},
            {"outcome": "y", "predictors": ["x1"], "factors": ["f", "g"], "product_a": "f", "product_b": "g"}, "", "twelve categories, eleven, and their product", event="yes", references=refs(f="k00", g="k00"))
    refused("linear_model", "one-factor-is-the-other", "model", {"n": 120, "factor": (0, 1, .5), "then": (("line", "f2", "f", None, 0),)}, {**lm, **both_factors}, "")
    # Half of the people lack one variable, the others another one: the reason has to be that.
    half = lambda one, two: (("empty", one, 0, .5), ("empty", two, .5, 1))  # noqa: E731
    lacks = "half of the people lack one variable, the others another one"
    for method, maker, given, roles, options, sentence, levels in (
            ("linear_model", "model", {"n": 120, "factor": (0, 1), "then": half("x1", "x2")}, lm, {}, "No row has a value of every variable", None),
            ("ancova", "model", {"n": 60, "effects": (.5,), "group": (0, 1), "then": half("x1", "y")}, cov, {"mode": "ancova"}, "No row has a value of every variable", None),
            ("regression", "model", {"n": 60, "then": half("x1", "x2")}, x(2), {}, "Not enough complete cases", None), ("logistic", "events", {"n": 120, "then": half("x1", "x2")}, x(2), {}, "Not enough complete observations", {"y": "nominal"}),
            ("mediation", "paths", {"n": 80, "then": half("x", "m1")}, med, {"resamples": "1000"}, "Not enough complete cases: 0", None), ("moderation", "paths", {"n": 80, "then": half("x", "w")}, mod, {}, "Not enough complete cases: 0", None),
            ("conditional_process", "paths", {"n": 80, "then": half("x", "w")}, cp, {"method": "7", "resamples": "1000"}, "Not enough complete cases: 0", None),
            ("paired", "pairs", {"n": 30, "then": half("before", "after")}, ba, {"method": "paired_t"}, "At least five complete paired", None),
            ("alpha", "items", {"n": 60, "loadings": even(4, .7), "scale": 7, "then": half("q1", "q2")}, q(4), {}, "At least five complete responses", None),
            ("omega", "items", {"n": 60, "loadings": even(4, .7), "scale": 7, "then": half("q1", "q2")}, q(4), {}, "listwise complete participants", None),
            ("factor", "items", {"n": 60, "loadings": even(4, .7), "scale": 7, "then": half("q1", "q2")}, q(4), {"method": "efa", "count": "1", "rotation": "none"}, "listwise complete participants", None),
            ("partial_correlation", "cloud", {"n": 40, "then": half("x", "z1")}, {"x": "x", "ys": ["y"], "controls": ["z1"]}, {"method": "pearson"}, "complete rows are needed", None),
            ("mcnemar", "changes", {"both": 10, "gained": 5, "lost": 5, "none": 10, "then": half("before", "after")}, ba, {"category": "yes"}, "At least five complete pairs", None),
            ("groups", "groups", {"sizes": [20, 20], "then": half("group", "y")}, g, {"method": "welch"}, "with complete outcome data", None)):
        refused(method, "nobody-is-complete", maker, given, roles, sentence, lacks, levels=levels, **options)
    refused("mediation", "the-mediator-is-the-cause", "paths", {"n": 100, "then": (("line", "m1", "x", 2, 1),)}, med, "cannot be calculated", resamples="1000")
    s = book("mediation", "a cause, mediators and an outcome", "paths", med)
    s("two-groups-as-the-cause", {"n": 120, "then": (("halves", "x", 50),)}, "an experiment with two conditions", resamples="1000", warn="X has two values")
    s("two-groups-robust", {"n": 120, "a": (.8, .4), "uneven": True, "then": (("halves", "x", 50),)}, "the same with standard errors for unequal spreads", resamples="5000", hc3="yes", warn="X has two values")
    refused("multiple_response", "nobody-has-a-group", "answers", {"n": 60, "likely": [.5, .4, .3], "groups": 2, "then": (("empty", "group", 0, 1),)}, {**k3, "group": "group"}, "", compare="none")
    # One person who alone decides a coefficient: 0/0 in Cook's distance and in HC3.
    alone, says = "one person is the only one of a category or with another value", "alone decide a coefficient"
    s = book("linear_model", "a person who alone decides a coefficient", "model", lm)
    s("only-one-of-a-category", {"n": 60, "factor": (0, 1), "flat": {"f": "a"}, "then": (("first", "f", "b"),)}, alone, warn=says)
    s = book("mediation", "a person who alone decides a coefficient", "paths", med)
    s("only-one-differs", {"n": 60, "then": (("but one", "x", 50.0),)}, alone, resamples="1000", warn=says)
    refused("linear_model", "robust-with-one-of-a-category", "model", {"n": 60, "factor": (0, 1), "flat": {"f": "a"}, "then": (("first", "f", "b"),)}, lm, "Robust standard errors (HC3) cannot be calculated", alone, hc3="yes")
    refused("mediation", "robust-with-one-who-differs", "paths", {"n": 60, "then": (("but one", "x", 50.0),)}, med, "Robust standard errors (HC3) cannot be calculated", alone, resamples="1000", hc3="yes")
    refused("conditional_process", "robust-with-one-who-differs", "paths", {"n": 60, "then": (("but one", "x", 50.0),)}, cp, "", alone, method="14", resamples="1000", hc3="yes")
    refused("regression", "robust-with-two-who-differ", "model", {"n": 60, "then": (("but one", "x1", 50.0), ("but one", "x2", 50.0), ("second", "x1", 47.0), ("second", "x2", 55.0))}, x(2), "Robust standard errors (HC3) cannot be calculated", "two people decide two coefficients", hc3="yes")
    s = book("batch_correlation", "one measurement with several others", "cloud", several)
    s("one-with-four-values", {"n": 40, "others": 2, "then": (("empty", "y", .1, 1),)}, "one pair has too few people, the others can be calculated", method="pearson", adjust="bh", warn="complete pairs are needed")
    s = book("batch_groups", "groups compared on several measurements", "groups", {"group": "group", "outcomes": ["y1", "y2"]})
    s("one-outcome-lacks-a-group", {**both, "outcomes": 2, "then": (("empty where", "y2", "group", "a"),)}, "y2 was not asked in one group", warn="groups with values")
    s("one-outcome-constant", {**both, "outcomes": 2, "flat": {"y2": 5}}, warn="no variation")
    s = book("batch_correlation", "one measurement with several others", "cloud", several)
    s("one-constant", {"n": 30, "others": 2, "constant": True}, "one pair cannot be calculated, the others can", method="pearson", adjust="holm", warn="Pairs whose calculation failed")

    # ================================================== a design that nobody has confirmed
    found = [one for b in books for one in b.found]
    first: dict[str, Scenario] = {}
    for one in found:
        if one.expect == "result" and (one.method != "multiple_response" or one.options.get("compare") == "asymptotic"):
            first.setdefault(one.method, one)
    from dataclasses import replace

    for method, one in first.items():
        if method not in ("descriptive", "explore", "descriptives_many"):       # they ask for nothing: they test nothing
            found.append(replace(one, id=f"{method}/nothing-confirmed", design="a design that nobody has confirmed", confirm=False, expect="refusal", says=("Review" if method == "regression" else "onfirm",),
                                 why="independence, the same people, the construct: the table does not show it", loose=1.0, apart=""))
    return found


# ------------------------------------------------------------- planning a sample
def _plans() -> list[Scenario]:
    found = []

    def plan(name: str, *, refuse: str | None = None, why: str = "", **told) -> None:
        found.append(Scenario(f"planner/{name}", "planner", "a study before there are data", "", {}, {}, told,
                              "result" if refuse is None else "refusal", (refuse,) if refuse else (), why=why))

    for design, values in (("one_mean", {"d": .4}), ("two_means", {"d": .5}), ("paired_means", {"d": .3}), ("correlation", {"r": .3})):
        for side in ("two-sided", "one-sided"):
            plan(f"{design}-{side}", design=design, way="r" if design == "correlation" else "d", values=values, side=side)
    plan("one_mean-raw", design="one_mean", way="raw", values={"difference": 3, "sd": 10}, power=.9, dropout=20)
    plan("two_means-raw-uneven", design="two_means", way="raw", values={"difference": 5, "sd": 8, "sd2": 14}, ratio=1.5, power=.9)
    plan("two_means-large", design="two_means", way="d", values={"d": 2.0})
    plan("two_means-small", design="two_means", way="d", values={"d": .1}, power=.8)
    plan("paired-sds", design="paired_means", way="sds", values={"difference": 3, "sd": 9, "sd2": 11, "r": .6})
    plan("anova-f", design="anova", way="f", values={"f": .25}, groups=3)
    plan("anova-eta2", design="anova", way="eta2", values={"eta2": .06}, groups=5, alpha=.01)
    plan("anova-means", design="anova", way="means", values={"means": [50, 52, 56], "sd": 10}, groups=3, power=.9)
    plan("share-exact", design="one_proportion", values={"reference": 50, "share": 65})
    plan("share-one-sided", design="one_proportion", values={"reference": 80, "share": 90}, side="one-sided")
    plan("shares-fisher", design="two_proportions", values={"share": 30, "share2": 60}, test="fisher")
    plan("shares-z", design="two_proportions", values={"share": 60, "share2": 75}, test="z", dropout=10)
    plan("changes-exact", design="paired_proportions", values={"gained": 30, "lost": 10})
    plan("detect-mean", design="two_means", question="detect", way="d", values={"d": .4}, n=64)
    plan("detect-r", design="correlation", question="detect", way="r", values={"r": .2}, n=85)
    plan("width-mean", design="one_mean", question="width", way="raw", values={"sd": 10}, width=2.0)
    plan("width-share", design="one_proportion", question="width", values={"share": 30}, width=5.0)
    plan("width-r", design="correlation", question="width", values={"r": .4}, width=.1, level=.99)
    plan("no-effect", design="two_means", way="d", values={"d": 0}, refuse="zero")
    plan("same-shares", design="two_proportions", values={"share": 40, "share2": 40}, refuse="same")
    plan("no-spread", design="one_mean", way="raw", values={"difference": 3}, refuse="missing")
    plan("no-people", design="two_means", question="detect", way="d", values={"d": .4}, refuse="missing")
    plan("two-people", design="one_mean", question="detect", way="d", values={"d": .4}, n=2, refuse="range")
    plan("no-width", design="one_mean", question="width", way="raw", values={"sd": 10}, refuse="missing")
    plan("width-of-an-anova", design="anova", question="width", way="f", values={"f": .25}, width=1.0, refuse="question")
    plan("one-sided-anova", design="anova", way="f", values={"f": .25}, side="one-sided", refuse="side")
    plan("another-way", design="correlation", way="d", values={"d": .4}, refuse="way")
    plan("r-of-one", design="correlation", values={"r": 1.0}, refuse="range")
    plan("r-of-zero", design="correlation", values={"r": 0}, refuse="zero")
    plan("raw-zero", design="one_mean", way="raw", values={"difference": 0, "sd": 5}, refuse="zero")
    plan("spread-below-zero", design="one_mean", way="raw", values={"difference": 3, "sd": -1}, refuse="range")
    plan("share-over-100", design="one_proportion", values={"reference": 50, "share": 120}, refuse="range")
    plan("words-for-a-number", design="one_mean", way="d", values={"d": "large"}, refuse="number")
    plan("power-of-30", design="one_mean", way="d", values={"d": .5}, power=.3, refuse="range")
    plan("words-among-means", design="anova", way="means", values={"means": [50, "x", 55], "sd": 10}, groups=3, refuse="number")
    plan("20-groups", design="anova", way="f", values={"f": .25}, groups=20, refuse="range")
    plan("same-means", design="anova", way="means", values={"means": [50, 50, 50], "sd": 10}, groups=3, refuse="same")
    plan("two-means-for-three-groups", design="anova", way="means", values={"means": [50, 55], "sd": 10}, groups=3, refuse="means")
    plan("no-means", design="anova", way="means", values={"sd": 10}, groups=3, refuse="missing")
    plan("as-many-gained-as-lost", design="paired_proportions", values={"gained": 20, "lost": 20}, refuse="same")
    plan("more-than-everybody-changes", design="paired_proportions", values={"gained": 70, "lost": 40}, refuse="sum")
    plan("reference-is-the-share", design="one_proportion", values={"reference": 50, "share": 50}, refuse="same")
    plan("level-of-80", design="one_mean", question="width", way="raw", values={"sd": 10}, width=2.0, level=.8, refuse="level")
    plan("too-many", design="two_means", way="d", values={"d": .003}, refuse="too_many")
    return found


def scenarios() -> list[Scenario]:
    """Every statistical scenario, each with a seed of its own that depends on
    its name alone."""
    import hashlib
    from dataclasses import replace

    found = [replace(one, seed=int(hashlib.sha256(one.id.encode()).hexdigest()[:8], 16)) for one in (*_scenarios(), *_plans())]
    names = [one.id for one in found]
    if len(set(names)) != len(names):
        raise ValueError(f"twice: {sorted({n for n in names if names.count(n) > 1})}")
    return found
