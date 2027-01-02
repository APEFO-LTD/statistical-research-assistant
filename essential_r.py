"""R code that calculates the essential methods (docs D55) again from the
exported table, with base R (package stats) only.

:func:`script` gives the lines after the header of ``export_bundle`` and the
engine's unrounded numbers they have to give; ``tests/test_essential_r.py``
runs every script and compares. A number whose calculation needs another
package, such as the interval of an effect size, is not in the script.
"""

from __future__ import annotations

from model_r import factorial, logistic_model

SIDES = {"two-sided": "two.sided", "greater": "greater", "less": "less"}
# Equal differences have to be equal: as ``rounding.tidy`` does it, 14 digits of the largest number.
TIDY = "near <- 13 - floor(log10(max(abs(c(x, m)))))"


def _value(value: float) -> str:
    """A number as R reads it, with every digit it has."""
    return repr(float(value))


def script(method: str, roles: dict, options: dict, result, *, levels, string
           ) -> tuple[str, dict] | None:
    """(the script's own lines, {check: engine's number}); None for a method
    that is not here. ``levels(column, codes)``: codes as the CSV holds them;
    ``string``: a text as an R literal."""
    write = {"one_sample": _one_sample, "one_proportion": _one_proportion,
             "two_proportions": _two_proportions, "mcnemar": _mcnemar,
             "goodness_of_fit": _goodness_of_fit, "partial_correlation": _partial,
             "logistic_model": logistic_model, "factorial": factorial}.get(method)
    if write is None:
        return None
    names = {"num": lambda name: f"num({string(name)})", "txt": lambda name: f"txt({string(name)})",
             "levels": levels, "string": string}
    lines, expected = write(roles, options, result, names)
    return "\n".join(lines) + "\n", {k: float(v) for k, v in expected.items()}


def _one_sample(roles, options, result, r):
    q, i, side = result.quantity, result.inputs, SIDES[result.inputs["alternative"]]
    lines = [f"x <- {r['num'](roles['variable'])}", "x <- x[!is.na(x)]",
             f"m <- {_value(i['reference'])}"]
    expected = {"n": q("n").value}
    if i["method"] == "t":
        lines += [f"res <- t.test(x, mu = m, alternative = \"{side}\")", "print(res)",
                  "ci <- t.test(x, mu = m)$conf.int - m      # two-sided, also beside a one-sided test",
                  "check(\"t\", unname(res$statistic)); check(\"df\", unname(res$parameter))",
                  "check(\"p\", res$p.value); check(\"difference\", mean(x) - m)",
                  "check(\"ci_low\", ci[1]); check(\"ci_high\", ci[2])",
                  "check(\"d\", (mean(x) - m) / sd(x))"]
        gap = q("difference")
        expected |= {"t": q("t").value, "df": q("df").value, "p": q("t").p, "difference": gap.value,
                     "ci_low": gap.ci_low, "ci_high": gap.ci_high, "d": q("d").value}
    elif i["method"] == "sign":
        lines += [TIDY, "d <- round(x - m, near)",
                  f"res <- binom.test(sum(d > 0), sum(d != 0), alternative = \"{side}\")",
                  "print(res)", "check(\"above\", sum(d > 0)); check(\"below\", sum(d < 0))",
                  "check(\"p\", res$p.value); check(\"median\", median(x))"]
        expected |= {"above": q("above").value, "below": q("below").value, "p": q("share").p,
                     "median": q("median").value}
    else:
        lines += [TIDY, "d <- round(x - m, near); d <- d[d != 0]", "r <- rank(abs(d)); w <- sum(r[d > 0])",
                  "# The exact distribution of the rank sum of these ranks, equal ranks included;",
                  "# the normal approximation with the correction for ties beyond 400 values.",
                  "if (length(d) <= 400) {", "  shares <- 1",
                  "  for (k in round(2 * r)) shares <- (c(shares, numeric(k)) + c(numeric(k), shares)) / 2",
                  "  at <- round(2 * w) + 1",
                  "  below <- sum(shares[1:at]); above <- sum(shares[at:length(shares)])",
                  "} else {", "  n <- length(d); ties <- table(r)",
                  "  z <- (w - n * (n + 1) / 4) /",
                  "    sqrt(n * (n + 1) * (2 * n + 1) / 24 - sum(ties^3 - ties) / 48)",
                  "  below <- pnorm(z); above <- pnorm(z, lower.tail = FALSE)", "}",
                  f"p <- min(1, switch(\"{side}\", less = below, greater = above, "
                  "2 * min(below, above)))",
                  "check(\"w\", w); check(\"p\", p); check(\"ranked\", length(d))",
                  "check(\"rank_biserial\", 2 * w / sum(r) - 1)"]
        expected |= {"w": q("w").value, "p": q("w").p, "ranked": q("n_ranked").value,
                     "rank_biserial": q("r").value}
    return [*lines, "check(\"n\", length(x))"], expected


def _one_proportion(roles, options, result, r):
    q, i, name = result.quantity, result.inputs, roles["variable"]
    share, exact = q("share"), q("share_exact")
    lines = [f"v <- {r['txt'](name)}", "v <- v[!is.na(v)]",
             f"k <- sum(v %in% {r['levels'](name, [i['category']])}); n <- length(v)",
             "wilson <- prop.test(k, n, correct = FALSE)$conf.int",
             "exact <- binom.test(k, n)$conf.int",
             "check(\"n\", n); check(\"count\", k); check(\"share\", 100 * k / n)",
             "check(\"ci_low\", 100 * wilson[1]); check(\"ci_high\", 100 * wilson[2])",
             "check(\"exact_low\", 100 * exact[1]); check(\"exact_high\", 100 * exact[2])"]
    expected = {"n": q("n").value, "count": q("count").value, "share": share.value,
                "ci_low": share.ci_low, "ci_high": share.ci_high, "exact_low": exact.ci_low,
                "exact_high": exact.ci_high}
    if i["reference"] is not None:
        lines += [f"res <- binom.test(k, n, p = {_value(i['reference'])} / 100, "
                  f"alternative = \"{SIDES[i['alternative']]}\")", "print(res)",
                  "check(\"p\", res$p.value)"]
        expected["p"] = q("difference").p
    return lines, expected


def _two_proportions(roles, options, result, r):
    q, i, side = result.quantity, result.inputs, SIDES[result.inputs["alternative"]]
    group, outcome, gap = roles["group"], roles["outcome"], q("difference")
    lines = [f"g <- {r['txt'](group)}; v <- {r['txt'](outcome)}", "keep <- !is.na(g) & !is.na(v)",
             f"hit <- v[keep] %in% {r['levels'](outcome, [i['category']])}",
             f"g <- factor(g[keep], levels = {r['levels'](group, i['group_codes'])})",
             "x <- as.vector(tapply(hit, g, sum)); n <- as.vector(tapply(hit, g, length))",
             "# Newcombe's interval of the difference, from the Wilson interval of each share",
             "w <- sapply(1:2, function(k) prop.test(x[k], n[k], correct = FALSE)$conf.int)",
             "p <- x / n; apart <- p[1] - p[2]",
             "check(\"difference\", 100 * apart)",
             "check(\"ci_low\", 100 * (apart - sqrt((p[1] - w[1, 1])^2 + (w[2, 2] - p[2])^2)))",
             "check(\"ci_high\", 100 * (apart + sqrt((w[2, 1] - p[1])^2 + (p[2] - w[1, 2])^2)))"]
    expected = {"difference": gap.value, "ci_low": gap.ci_low, "ci_high": gap.ci_high}
    if i["test"] == "z":
        lines += [f"res <- prop.test(x, n, correct = FALSE, alternative = \"{side}\")", "print(res)",
                  "check(\"z_squared\", unname(res$statistic)); check(\"p\", res$p.value)"]
        expected |= {"z_squared": q("z").value ** 2, "p": q("z").p}
    else:
        lines += [f"res <- fisher.test(rbind(x, n - x), alternative = \"{side}\")", "print(res)",
                  "check(\"p\", res$p.value)"]
        expected["p"] = gap.p
    return lines, expected


def _mcnemar(roles, options, result, r):
    q, i, before, after = result.quantity, result.inputs, roles["before"], roles["after"]
    lines = [f"a <- {r['txt'](before)}; b <- {r['txt'](after)}", "keep <- !is.na(a) & !is.na(b)",
             f"a <- a[keep] %in% {r['levels'](before, [i['category']])}",
             f"b <- b[keep] %in% {r['levels'](after, [i['category']])}",
             "gained <- sum(!a & b); lost <- sum(a & !b); changed <- gained + lost",
             "check(\"n\", length(a)); check(\"gained\", gained); check(\"lost\", lost)",
             "check(\"change\", 100 * (gained - lost) / length(a))"]
    expected = {"n": q("n").value, "gained": q("gained").value, "lost": q("lost").value,
                "change": q("change").value}
    if q("change").p is None:
        return lines, expected
    side = SIDES[i["alternative"]]
    if i["test"] == "exact":
        lines.append(f"p <- binom.test(gained, changed, alternative = \"{side}\")$p.value")
    elif i["test"] == "midp":
        lines += ["half <- dbinom(gained, changed, 0.5) / 2",
                  "below <- pbinom(gained, changed, 0.5) - half",
                  "above <- pbinom(gained - 1, changed, 0.5, lower.tail = FALSE) - half",
                  f"p <- min(1, switch(\"{side}\", less = below, greater = above, "
                  "2 * min(below, above)))"]
    else:
        lines += ["cells <- table(factor(a, c(TRUE, FALSE)), factor(b, c(TRUE, FALSE)))",
                  f"res <- mcnemar.test(cells, correct = {'TRUE' if i['test'] == 'corrected' else 'FALSE'})",
                  "print(res)", "check(\"chi2\", unname(res$statistic)); p <- res$p.value"]
        expected["chi2"] = q("chi2").value
    return [*lines, "check(\"p\", p)"], expected | {"p": q("change").p}


def _goodness_of_fit(roles, options, result, r):
    q, i, name = result.quantity, result.inputs, roles["variable"]
    total = sum(i["expected_counts"])
    shares = ", ".join(_value(count / total) for count in i["expected_counts"])
    lines = [f"v <- {r['txt'](name)}", "v <- v[!is.na(v)]",
             f"counts <- as.vector(table(factor(v, levels = {r['levels'](name, i['codes'])})))",
             f"res <- suppressWarnings(chisq.test(counts, p = c({shares}), rescale.p = TRUE))",
             "print(res)",
             "check(\"chi2\", unname(res$statistic)); check(\"df\", unname(res$parameter))",
             "check(\"w\", sqrt(unname(res$statistic) / sum(counts)))"]
    expected = {"chi2": q("chi2").value, "df": q("df").value, "w": q("w").value}
    if i["p_value"] == "asymptotic":        # R draws other samples for a simulated p
        lines.append("check(\"p\", res$p.value)")
        expected["p"] = q("chi2").p
    return lines, expected


def _partial(roles, options, result, r):
    q, i = result.quantity, result.inputs
    ranks, x = i["method"] == "spearman", roles["x"]
    held = ", ".join(r["num"](name) for name in i["controls"])
    lines = [f"x <- {r['num'](x)}", f"held <- cbind({held})",
             "# What is left of both variables after a regression on the control variables",
             "partial <- function(y, change) {", "  keep <- complete.cases(x, y, held)",
             "  h <- apply(held[keep, , drop = FALSE], 2, change)",
             "  r <- cor(resid(lm(change(x[keep]) ~ h)), resid(lm(change(y[keep]) ~ h)))",
             "  n <- sum(keep); df <- n - 2 - ncol(h); half <- qnorm(0.975) / sqrt(n - ncol(h) - 3)",
             "  c(r = r, n = n, df = df, p = 2 * pt(-abs(r) * sqrt(df / (1 - r^2)), df),",
             "    low = tanh(atanh(r) - half), high = tanh(atanh(r) + half))", "}"]
    expected = {}
    for number, name in enumerate(i["others"], start=1):
        key = f"{x}~{name}"
        found = q(key)
        if not found.ok:
            continue
        lines += [f"res <- partial({r['num'](name)}, {'rank' if ranks else 'identity'})", "print(res)",
                  f"check(\"r[{number}]\", res[\"r\"]); check(\"n[{number}]\", res[\"n\"])",
                  f"check(\"df[{number}]\", res[\"df\"]); check(\"p[{number}]\", res[\"p\"])"]
        expected |= {f"r[{number}]": found.value, f"n[{number}]": q(f"n:{key}").value,
                     f"df[{number}]": q(f"df:{key}").value, f"p[{number}]": found.p}
        if not ranks:                       # with ranks the interval is a bootstrap
            lines.append(f"check(\"ci_low[{number}]\", res[\"low\"]); "
                         f"check(\"ci_high[{number}]\", res[\"high\"])")
            expected |= {f"ci_low[{number}]": found.ci_low, f"ci_high[{number}]": found.ci_high}
    return lines, expected
