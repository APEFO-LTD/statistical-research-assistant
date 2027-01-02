"""R code that calculates the models with categories (docs D55C) again from the
exported table, with base R (package stats) only. ``essential_r.script`` calls
these two; ``tests/test_essential_r.py`` runs what they write.
"""

from __future__ import annotations


def logistic_model(roles, options, result, r):
    i, q, string = result.inputs, result.quantity, r["string"]
    outcome, codes = roles["outcome"], {}
    short = {name: f"x{k}" for k, name in enumerate(i["predictors"], start=1)}
    short |= {name: f"f{k}" for k, name in enumerate(i["factors"], start=1)}
    lines = [f"y <- {r['txt'](outcome)}"]
    for name in i["factors"]:
        # The reference category first: R takes the first one for it.
        order = [q_code for q_code in i["codes"][name] if q_code != i["references"][name]]
        codes[name] = [i["references"][name], *order]
        lines.append(f"{short[name]} <- {r['levels'](name, codes[name])}   "
                     f"# {_plain(name)}: the reference category first")
    columns = [f"{short[name]} = {r['num'](name)}" for name in i["predictors"]]
    columns += [f"{short[name]} = factor({r['txt'](name)}, levels = {short[name]})" for name in i["factors"]]
    if i["predictors"]:
        lines.append("# " + ", ".join(f"{short[name]}: {_plain(name)}" for name in i["predictors"]))
    lines += [f"d <- data.frame(y = y, {', '.join(columns)})", "d <- d[complete.cases(d), ]",
              f"d$y <- as.integer(d$y %in% {r['levels'](outcome, [i['event']])})"]
    for name in i.get("centred") or ():
        lines.append(f"d${short[name]} <- d${short[name]} - mean(d${short[name]})    # mean-centred: "
                     f"{_plain(name)}")
    terms = [short[name] for name in (*i["predictors"], *i["factors"])]
    product = sorted((short[name] for name in i["product"]), key=terms.index)
    whole = [*terms, *([":".join(product)] if product else [])]

    def model(parts) -> str:
        return (f"glm(y ~ {' + '.join(parts) or '1'}, family = binomial, data = d, "
                "control = glm.control(epsilon = 1e-14, maxit = 100))")

    lines += [f"m <- {model(whole)}", "print(summary(m))",
              "# The covariances at the final estimates (summary has those of the step before)",
              "X <- model.matrix(m); p <- as.vector(plogis(X %*% coef(m)))",
              "V <- solve(crossprod(X * sqrt(p * (1 - p)))); b <- coef(m); se <- sqrt(diag(V))",
              "wald <- function(l) { e <- sum(l * b); s <- sqrt(drop(l %*% V %*% l))",
              "  c(e = e, low = e - qnorm(0.975) * s, high = e + qnorm(0.975) * s, p = 2 * pnorm(-abs(e / s))) }",
              "check(\"n\", nrow(d)); check(\"events\", sum(d$y))",
              "check(\"chi2\", m$null.deviance - m$deviance); check(\"df\", m$df.null - m$df.residual)",
              "check(\"p\", pchisq(m$null.deviance - m$deviance, m$df.null - m$df.residual, "
              "lower.tail = FALSE))"]
    chi2 = q("chi2")
    expected = {"n": q("n").value, "events": q("events").value, "chi2": chi2.value, "df": q("df").value,
                "p": chi2.p}
    named = _coefficients(i, short, codes, product, terms)
    ratios = [one for one in result.quantities if one.key.startswith("or:")]
    for number, (one, place) in enumerate(zip(ratios, named), start=1):
        lines += [f"w <- wald(as.numeric(names(b) == {place}))    # {_plain(one.key[3:])}",
                  f"check(\"or[{number}]\", exp(w[[\"e\"]])); check(\"or_low[{number}]\", exp(w[[\"low\"]]))",
                  f"check(\"or_high[{number}]\", exp(w[[\"high\"]])); check(\"or_p[{number}]\", w[[\"p\"]])"]
        expected |= {f"or[{number}]": one.value, f"or_low[{number}]": one.ci_low,
                     f"or_high[{number}]": one.ci_high, f"or_p[{number}]": one.p}
    lines.append("# Each predictor as a whole: the model without it (and without its product)")
    for number, one in enumerate((x for x in result.quantities if x.key.startswith("lr:")), start=1):
        name = one.key[3:]
        gone = {":".join(product)} if name not in short else \
            {short[name], *([":".join(product)] if short[name] in product else [])}
        lines += [f"w <- {model([part for part in whole if part not in gone])}",
                  f"check(\"lr[{number}]\", w$deviance - m$deviance)"]
        expected[f"lr[{number}]"] = one.value
    if i["compare"]:
        more, wanted = _adjusted(i, result, short, codes)
        lines += more
        expected |= wanted
    return lines, expected


def _plain(name: str) -> str:
    """A name inside a comment: on one line."""
    return " ".join(str(name).split())


def _coefficients(i, short, codes, product, terms) -> list[str]:
    """R's names of the coefficients, in the order of the program's."""
    def of(name) -> list[str]:
        if name not in codes:
            return [f"\"{short[name]}\""]
        return [f"paste0(\"{short[name]}\", {short[name]}[{k + 2}])" for k in range(len(codes[name]) - 1)]

    found = [place for name in (*i["predictors"], *i["factors"]) for place in of(name)]
    if product:
        a, b = i["product"]
        turned = terms.index(short[a]) > terms.index(short[b])      # R keeps the order of the formula
        found += [f"paste0({y}, \":\", {x})" if turned else f"paste0({x}, \":\", {y})"
                  for x in of(a) for y in of(b)]
    return found


def _adjusted(i, result, short, codes):
    """The rows of the reference grid, the percentages and the odds ratios."""
    focus, product = i["compare"], i["product"]
    factors, others = i["factors"], [name for name in i["factors"] if name != focus]
    along = next((name for name in product if name != focus), None) if focus in product else None
    lines = ["# Adjusted percentages: quantitative predictors at their means, other categories averaged",
             f"grid <- expand.grid(list({', '.join(f'{short[n]} = {short[n]}' for n in factors)}), "
             "stringsAsFactors = FALSE)"]
    for name in factors:
        lines.append(f"grid${short[name]} <- factor(grid${short[name]}, levels = {short[name]})")
    lines += [f"grid${short[name]} <- mean(d${short[name]})" for name in i["predictors"]]
    if i["weights"] == "proportional":
        weighed = [short[name] for name in others if name != along]
        if weighed:
            key = ", ".join(f"%s${name}" for name in weighed)
            lines += [f"seen <- table(paste({key.replace('%s', 'd')}, sep = \"\\r\"))",
                      f"grid$w <- as.vector(seen[paste({key.replace('%s', 'grid')}, sep = \"\\r\")])",
                      "grid$w[is.na(grid$w)] <- 0"]
        else:
            lines.append("grid$w <- 1")
    else:
        lines.append("grid$w <- 1")
    lines += ["rows <- function(grid) { X <- model.matrix(delete.response(terms(m)), grid, xlev = m$xlevels)",
              f"  t(sapply({short[focus]}, function(k) {{ here <- grid${short[focus]} == k",
              "    colSums(X[here, , drop = FALSE] * grid$w[here]) / sum(grid$w[here]) })) }"]
    if along is None:
        places = ["grid"]
    elif along in codes:
        # The program lists the categories in their own order, not the reference first.
        places = [f"grid[grid${short[along]} == {short[along]}[{codes[along].index(code) + 1}], ]"
                  for code in i["codes"][along]]
    else:
        x = short[along]
        places = [f"transform(grid, {x} = mean(d${x}) + ({step}) * sd(d${x}))" for step in (-1, 0, 1)]
    order = [codes[focus].index(code) + 1 for code in i["codes"][focus]]
    expected, checks, ps = {}, [], []
    for number, place in enumerate(places):
        checks.append(f"L <- rows({place})[c({', '.join(map(str, order))}), , drop = FALSE]")
        for k, code in enumerate(i["codes"][focus], start=1):
            one, name = result.quantity(f"share:{number}:{code}"), f"{number + 1},{k}"
            checks += [f"w <- wald(L[{k}, ]); check(\"share[{name}]\", 100 * plogis(w[[\"e\"]]))",
                       f"check(\"share_low[{name}]\", 100 * plogis(w[[\"low\"]])); "
                       f"check(\"share_high[{name}]\", 100 * plogis(w[[\"high\"]]))"]
            expected |= {f"share[{name}]": one.value, f"share_low[{name}]": one.ci_low,
                         f"share_high[{name}]": one.ci_high}
        size = len(order)
        for x in range(1, size + 1):
            for y in range(x + 1, size + 1):
                one = result.quantity(f"pair:{number}:{i['codes'][focus][x - 1]}:{i['codes'][focus][y - 1]}")
                ps.append(one)
                checks += [f"w <- wald(L[{x}, ] - L[{y}, ]); check(\"pair[{len(ps)}]\", exp(w[[\"e\"]])); "
                           "raw <- c(raw, w[[\"p\"]])"]
                expected[f"pair[{len(ps)}]"] = one.value
    adjust = {"holm": "holm", "bh": "BH", "bonferroni": "bonferroni"}.get(i["adjust"], "none")
    checks.append(f"for (k in seq_along(raw)) check(paste0(\"pair_p[\", k, \"]\"), "
                  f"p.adjust(raw, \"{adjust}\")[k])")
    expected |= {f"pair_p[{k}]": one.p for k, one in enumerate(ps, start=1)}
    return [*lines, "raw <- c()", *checks], expected


def factorial(roles, options, result, r):
    i, q = result.inputs, result.quantity
    a, b, both = i["a"], i["b"], f"{i['a']} × {i['b']}"
    lines = [f"d <- data.frame(y = {r['num'](i['outcome'])},",
             f"  a = factor({r['txt'](a)}, levels = {r['levels'](a, i['codes'][a])}),   # {_plain(a)}",
             f"  b = factor({r['txt'](b)}, levels = {r['levels'](b, i['codes'][b])}))   # {_plain(b)}",
             "d <- d[complete.cases(d), ]", "full <- lm(y ~ a * b, data = d)",
             "left <- function(formula) deviance(lm(formula, data = d))"]
    if i["squares"] == "II":
        lines += ["# Type II: each variable after the other one, without the interaction",
                  "ss <- c(left(y ~ b), left(y ~ a), left(y ~ a + b)) -",
                  "  c(left(y ~ a + b), left(y ~ a + b), deviance(full))"]
    else:
        lines += ["# Type III: each effect after all the others, categories coded to add up to zero",
                  "contrasts(d$a) <- contr.sum(nlevels(d$a)); contrasts(d$b) <- contr.sum(nlevels(d$b))",
                  "X <- model.matrix(~ a * b, data = d); part <- attr(X, \"assign\")",
                  "without <- function(k) sum(lm.fit(X[, part != k, drop = FALSE], d$y)$residuals^2)",
                  "ss <- c(without(1), without(2), without(3)) - deviance(full)"]
    lines += ["df <- c(nlevels(d$a) - 1, nlevels(d$b) - 1); df <- c(df, prod(df)); rest <- df.residual(full)",
              "ms <- deviance(full) / rest; f <- ss / df / ms; p <- pf(f, df, rest, lower.tail = FALSE)",
              "print(data.frame(effect = c(\"a\", \"b\", \"a:b\"), ss = ss, df = df, F = f, p = p))",
              "for (k in 1:3) { check(paste0(\"f[\", k, \"]\"), f[k]); check(paste0(\"p[\", k, \"]\"), p[k])",
              "  check(paste0(\"eta[\", k, \"]\"), ss[k] / (ss[k] + deviance(full))) }",
              "check(\"n\", nrow(d)); check(\"df_error\", rest)"]
    expected = {"n": q("n").value, "df_error": i["df_error"]}
    for k, name in enumerate((a, b, both), start=1):
        expected |= {f"f[{k}]": q(f"f:{name}").value, f"p[{k}]": q(f"f:{name}").p,
                     f"eta[{k}]": q(f"eta:{name}").value}
    if i["compare"] == "none":
        return lines, expected
    lines += ["cell <- tapply(d$y, list(d$a, d$b), mean); size <- unclass(table(d$a, d$b))"]
    if i["focus"] == b:
        lines.append("cell <- t(cell); size <- t(size)      # the compared variable in the rows")
    share = {"simple": "diag(ncol(cell))",
             "equal": "matrix(1 / ncol(cell), ncol(cell), 1)",
             "proportional": "matrix(colSums(size) / sum(size), ncol(cell), 1)"}[
        "simple" if i["compare"] == "simple" else i["weights"]]
    adjust = {"holm": "holm", "bh": "BH", "bonferroni": "bonferroni"}.get(i["adjust"], "none")
    lines += [f"w <- {share}      # how much each category of the other variable counts",
              "est <- cell %*% w; v <- ms * (1 / size) %*% w^2; half <- qt(0.975, rest)", "raw <- c(); k <- 0",
              "for (s in seq_len(ncol(w))) for (x in seq_len(nrow(cell))) { k <- k + 1",
              "  check(paste0(\"mean[\", k, \"]\"), est[x, s])",
              "  check(paste0(\"mean_low[\", k, \"]\"), est[x, s] - half * sqrt(v[x, s])) }", "k <- 0",
              "for (s in seq_len(ncol(w))) for (x in seq_len(nrow(cell) - 1)) for (y in (x + 1):nrow(cell)) {",
              "  k <- k + 1; gap <- est[x, s] - est[y, s]; se <- sqrt(v[x, s] + v[y, s])",
              "  raw <- c(raw, 2 * pt(-abs(gap / se), rest)); check(paste0(\"gap[\", k, \"]\"), gap)",
              "  check(paste0(\"gap_high[\", k, \"]\"), gap + half * se) }",
              f"for (k in seq_along(raw)) check(paste0(\"gap_p[\", k, \"]\"), p.adjust(raw, \"{adjust}\")[k])"]
    for k, one in enumerate((x for x in result.quantities if x.key.startswith("mean:")), start=1):
        expected |= {f"mean[{k}]": one.value, f"mean_low[{k}]": one.ci_low}
    for k, one in enumerate((x for x in result.quantities if x.key.startswith("pair:")), start=1):
        expected |= {f"gap[{k}]": one.value, f"gap_high[{k}]": one.ci_high, f"gap_p[{k}]": one.p}
    return lines, expected
