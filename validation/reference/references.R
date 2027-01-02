# The reference values of the validation lab, calculated by R and its packages alone.
#
#     Rscript references.R WORK [PART OF]        WORK holds scenarios.json and a CSV file for each data set
#
# Most functions are those of the package for an independent statistical review (review/reference/*.R): they are
# read from there, not copied. What is here are the general forms of what those scripts write out for one data set
# only: several answers, models with categories, paths, plans. Nothing of SAYVIQ is read, called or copied; the
# program's numbers are not in WORK. `keep` says for each value how far the program may be away from it.

if (nzchar(Sys.getenv("R_REFERENCE_LIB"))) .libPaths(c(.libPaths(), Sys.getenv("R_REFERENCE_LIB")))
suppressMessages({ library(jsonlite); library(car); library(emmeans); library(GPArotation) })
emm_options(msg.interaction = FALSE, msg.nesting = FALSE)
given <- commandArgs(TRUE); work <- normalizePath(given[1]); part <- if (length(given) > 2) as.integer(given[2:3]) else c(1L, 1L)
self <- normalizePath(sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE)[1]))
review <- normalizePath(file.path(dirname(self), "..", "..", "review", "reference"))

# ---- the functions of the review package, each script in a room of its own
shared <- new.env(); before <- setwd(review); sys.source("common.R", shared); setwd(before)
shared$as_given <- shared$keep; shared$loose <- 1
shared$keep <- function(case, how, values, relative = 1e-8, absolute = 1e-10, ...) {
  values <- unlist(values); values[!is.finite(values)] <- NA; names(values) <- sub("[.]x$", "", names(values))
  none <- names(values)[values %in% 0 & grepl("^(V|w|effect|eta:.*):high$", names(values))]          # not even the upper limit is above 0: no interval
  values <- values[!names(values) %in% c(none, sub("high$", "low", none))]; if (any(names(values) == "largest_residual")) absolute <- 1e-6
  if (any(!is.na(values))) as_given(case, how, values, relative * loose, absolute * loose, ...) }
environment(shared$keep) <- shared; keep <- shared$keep; with_prefix <- shared$with_prefix
functions_of <- function(script) { room <- new.env(parent = shared)
  for (x in parse(file.path(review, script), encoding = "UTF-8")) if (is.call(x) && identical(x[[1]], as.name("<-")) && is.name(x[[2]]) &&
    !any(grepl("read\\(", deparse(x[[3]])))) suppressWarnings(try(eval(x, room), silent = TRUE))
  room }
D <- functions_of("01_description.R"); L <- functions_of("02_reliability.R"); A <- functions_of("03_association.R"); C <- functions_of("04_categories.R")
G <- functions_of("05_groups.R"); W <- functions_of("06_repeated.R"); M <- functions_of("07_models.R"); P <- functions_of("08_paths.R")
L$rest <- function(x, j) round(rowSums(x[, -j]), 8)          # sums of decimals: equal ones have to be equal
drop_kept <- function(case, pattern) shared$kept <- lapply(shared$kept, function(k) k[!(k$case == case & grepl(pattern, k$quantity)), ])
three <- c("", ":low", ":high"); quiet <- suppressWarnings; x_sign <- "\u00d7"
r_name <- c(holm = "holm", bh = "BH", bonferroni = "bonferroni", none = "none")
r_side <- c("two-sided" = "two.sided", greater = "greater", less = "less")
or <- function(value, other) if (is.null(value) || !length(value)) other else value
tails_of <- function(v) quantile(v, c(.025, .975), names = FALSE)
# How far two percentile limits lie apart by chance: one from `program` draws, one from these.
by_chance <- function(drawn, program) apply(replicate(300, tails_of(sample(drawn, program, TRUE))), 1, sd) * sqrt(1 + program / length(drawn))

ref <- list()
# ================================================================== description
ref$descriptive <- function(s, d, o) if (s$level$y == "scale") keep(s$id, "mean, sd, quantile(type = 7), G1 and G2 by formula", D$describe(d$y), relative = 1e-8) else D$frequencies(s$id, d$y)
ref$explore <- function(s, d, o) keep(s$id, "shapiro.test; anova of the distances from the group medians",
  if (is.null(s$roles$group)) { if (sum(!is.na(d$y)) <= 5000) D$explore(d$y) else c(n = sum(!is.na(d$y))) } else D$explore(d$y, d$group), relative = 1e-6)
ref$descriptives_many <- function(s, d, o) for (v in s$roles$variables) { found <- D$describe(d[[v]])[c("n", "missing", "mean", "sd", "median", "q1", "q3", "min", "max")]
  if (v == or(s$words, "")) found["missing"] <- found["missing"] - 1                    # "missing" counts empty cells: a word is none
  keep(s$id, "mean, sd, quantile(type = 7)", with_prefix(v, found)) }

# ================================================================== reliability, factors
ref$alpha <- function(s, d, o) L$scale_alpha(s$id, L$complete(d, s$roles$items))
omega_interval <- function(s, x, program) { drawn <- replicate(1500, tryCatch(L$omega(x[sample(nrow(x), replace = TRUE), ]), error = function(e) NA)); drawn <- drawn[is.finite(drawn)]
  keep(s$id, "percentile bootstrap, 1,500 samples of its own", setNames(tails_of(drawn), c("omega:low", "omega:high")), error = by_chance(drawn, program)) }
ref$omega <- function(s, d, o) { x <- L$complete(d, s$roles$items); L$scale_omega(s$id, x); if (o$ci != "0") omega_interval(s, x, as.integer(o$ci)) }
ref$item_diagnostics <- function(s, d, o) { x <- L$complete(d, s$roles$items); L$items(s$id, x); if (o$ci != "0") omega_interval(s, x, as.integer(o$ci)) }
ref$factor <- function(s, d, o) { x <- L$complete(d, s$roles$items); k <- as.integer(o$count); L$start(s$id, x); names <- colnames(x); r <- cor(x)
  if (o$method == "pca") { e <- eigen(r, TRUE); l <- e$vectors[, 1:k, drop = FALSE] %*% diag(sqrt(e$values[1:k]), k); t <- L$tidy(l)
    keep(s$id, "eigen(cor(x)): vectors times the root of the values", L$named(t(t(l[, t$o, drop = FALSE]) * t$s), "loading", names), relative = 1e-6, absolute = 1e-7); return(invisible()) }
  l <- L$axes(r, k); keep(s$id, "principal axes until nothing changes", setNames(1 - rowSums(l^2), paste0("uniqueness:", names)), absolute = 2e-4)
  if (o$rotation == "oblimin") { q <- GPArotation::oblimin(l, normalize = FALSE, eps = 1e-10, maxit = 1e5); t <- L$tidy(q$loadings); p <- t(t(unclass(q$loadings)[, t$o]) * t$s); phi <- q$Phi[t$o, t$o] * outer(t$s, t$s)
    between <- unlist(lapply(2:k, function(j) setNames(phi[seq_len(j - 1), j], paste0("factor_correlation:", seq_len(j - 1), ":", j))))
    keep(s$id, "principal axes, then GPArotation::oblimin(normalize = FALSE)", c(L$named(p, "loading", names), L$named(p %*% phi, "structure", names), between), absolute = 5e-4) }
  else { v <- if (o$rotation == "varimax") unclass(varimax(l, normalize = FALSE, eps = 1e-14)$loadings) else l; t <- L$tidy(v)
    keep(s$id, "principal axes, then varimax(normalize = FALSE) where it is asked for", L$named(t(t(v[, t$o, drop = FALSE]) * t$s), "loading", names), absolute = 5e-4) } }

# ================================================================== associations
ref$correlation <- function(s, d, o) if (o$method == "pearson") keep(s$id, "cor.test", A$pearson(d, s$roles$x, s$roles$y), absolute = 1e-12) else A$by_order(s$id, d, s$roles$x, s$roles$y)
ref$matrix <- function(s, d, o) A$matrix_of(s$id, d, s$roles$items, o$method)
# A column with a word in it, or with one value only, has no correlation, and its pairs are in no family of tests.
usable <- function(s, d, names, with = NULL) Filter(function(v) { own <- na.omit(d[c(v, with)])[[1]]; v != or(s$words, "") && length(own) >= 5 && length(unique(own)) > 1 }, names)
ref$correlation_table <- function(s, d, o) { listwise <- o$missing == "listwise"; items <- if (listwise) s$roles$items else usable(s, d, s$roles$items)
  A$table_of(s$id, d, items, o$method, r_name[[o$adjust]], listwise)
  for (v in setdiff(s$roles$items, items)) { x <- d[[v]][!is.na(d[[v]])]; keep(s$id, "length, mean, sd", with_prefix(v, c(n = length(x), mean = mean(x), sd = sd(x)))) } }
ref$partial_correlation <- function(s, d, o) A$partial(s$id, d, s$roles$x, s$roles$ys, s$roles$controls, o$method, r_name[[o$adjust]])
ref$batch_correlation <- function(s, d, o) { if (o$method != "kendall") { ys <- usable(s, d, s$roles$ys, s$roles$x)
    for (v in setdiff(s$roles$ys, ys)) keep(s$id, "complete pairs", setNames(sum(complete.cases(d[c(s$roles$x, v)])), paste0(v, ":n"))); s$roles$ys <- ys }
  else { p <- numeric()                                 # R decides itself: an exact p below 50 people without ties
    for (y in s$roles$ys) { two <- A$pairwise(d, s$roles$x, y); t <- quiet(cor.test(two$x, two$y, method = "kendall")); p[y] <- t$p.value
      keep(s$id, "cor.test(method = \"kendall\")", with_prefix(y, c(n = nrow(two), r = unname(t$estimate), p = t$p.value)))
      l <- A$limits(two, function(a, b) if (min(a) == max(a) || min(b) == max(b)) NA else cor(a, b, method = "kendall"))
      keep(s$id, "percentile bootstrap, 10,000 samples of its own", with_prefix(y, c(low = l$at[1], high = l$at[2])), error = l$error) }
    return(keep(s$id, "p.adjust", setNames(p.adjust(p, r_name[[o$adjust]]), paste0(s$roles$ys, ":p_adjusted")))) }
  if (o$method != "spearman" || o$spearman_p == "asymptotic") return(A$several(s$id, d, s$roles$x, s$roles$ys, o$method, r_name[[o$adjust]]))
  # p by permutation: both tails counted, the observed order among them. The p after the adjustment follows from those.
  p <- e <- numeric()
  for (y in s$roles$ys) { two <- A$pairwise(d, s$roles$x, y); a <- rank(two$x); b <- rank(two$y); r <- cor(a, b); drawn <- replicate(20000, cor(sample(a), b)); p[y] <- (1 + sum(abs(drawn) >= abs(r) - 1e-12)) / 20001
    e[y] <- sqrt(max(p[y], 1e-4) * (1 - p[y]) * (1 / 1999 + 1 / 20000)); keep(s$id, "cor of ranks", with_prefix(y, c(n = nrow(two), r = r))); keep(s$id, "20,000 random orders", setNames(p[y], paste0(y, ":p")), error = e[[y]])
    l <- A$limits(two, A$rho); keep(s$id, "percentile bootstrap, 10,000 samples of its own", with_prefix(y, c(low = l$at[1], high = l$at[2])), error = l$error) }
  keep(s$id, "p.adjust of the p by random orders", setNames(p.adjust(p, r_name[[o$adjust]]), paste0(names(p), ":p_adjusted")), error = length(p) * max(e)) }

# ================================================================== categories
ref$chi <- function(s, d, o) C$independence(s$id, d$a, d$b)
ref$goodness_of_fit <- function(s, d, o) { e <- unlist(fromJSON(o$expected)$values); C$fit(s$id, d$y, e / sum(e), or(o$p_value, "asymptotic") == "monte_carlo") }
ref$one_proportion <- function(s, d, o) { y <- d$y[!is.na(d$y)] == o$category; n <- length(y); x <- sum(y); p0 <- as.numeric(o$reference); v <- C$share(x, n); b <- binom.test(x, n, p0 / 100)
  keep(s$id, "prop.test(correct = FALSE)$conf.int", c(n = n, count = x, setNames(v, paste0("share", three)), reference = p0, setNames(v - p0, paste0("difference", three))))
  keep(s$id, "binom.test", c(share_exact = v[1], "share_exact:low" = 100 * b$conf.int[1], "share_exact:high" = 100 * b$conf.int[2], "difference:p" = binom.test(x, n, p0 / 100, alternative = r_side[[or(o$alternative, "two-sided")]])$p.value)) }
# The score test of a ratio as in review/reference/04_categories.R, also where everyone in a group has the event: the
# most likely share is then 1, nobody is away from it, and that group adds nothing.
one_side <- function(x, n, p) if (p * (1 - p) < 1e-12) { if (abs(x - n * p) < 1e-6) 0 else Inf } else (x - n * p)^2 / (n * p * (1 - p))
ratio_test <- function(theta, x1, n1, x2, n2) { a <- theta * (n1 + n2); b <- -(theta * n1 + x1 + n2 + theta * x2); q <- (-b - sqrt(b^2 - 4 * a * (x1 + x2))) / (2 * a); one_side(x1, n1, min(1, theta * q)) + one_side(x2, n2, q) }
ref$two_proportions <- function(s, d, o) { use <- !is.na(d$answer) & !is.na(d$group); y <- d$answer[use] == o$category; g <- factor(d$group[use]); n <- as.vector(table(g)); x <- as.vector(tapply(y, g, sum)); p <- x / n; t <- rbind(x, n - x); side <- r_side[[or(o$alternative, "two-sided")]]
  ratio <- p[1] / p[2]; odds <- (x[1] * (n[2] - x[2])) / ((n[1] - x[1]) * x[2]); all <- function(estimate, score) if (is.finite(estimate)) c(estimate, C$score_limits(score, estimate, x[1], n[1], x[2], n[2])) else rep(NA, 3)
  keep(s$id, "prop.test(correct = FALSE)$conf.int", c(n = sum(n), setNames(C$share(x[1], n[1]), paste0("share:0", three)), setNames(C$share(x[2], n[2]), paste0("share:1", three)), smallest = min(quiet(chisq.test(t))$expected)))
  keep(s$id, "Newcombe's method 10 from the two intervals of Wilson", setNames(100 * c(p[1] - p[2], C$newcombe(x[1], n[1], x[2], n[2])), paste0("difference", three)))
  keep(s$id, "inversion of Koopman's score test", setNames(all(ratio, ratio_test), paste0("ratio", three)), relative = 1e-6); keep(s$id, "inversion of the score test of Miettinen and Nurminen", setNames(all(odds, C$odds_score), paste0("odds_ratio", three)), relative = 1e-6)
  if (o$test == "fisher") keep(s$id, "fisher.test", c("difference:p" = fisher.test(t, alternative = side)$p.value)) else { m <- sum(x) / sum(n); keep(s$id, "prop.test(correct = FALSE)", c(z = (p[1] - p[2]) / sqrt(m * (1 - m) * sum(1 / n)), "z:p" = prop.test(x, n, alternative = side, correct = FALSE)$p.value)) } }
ref$mcnemar <- function(s, d, o) { side <- or(o$alternative, "two-sided"); if (!any(d$before != d$after, na.rm = TRUE)) return(tryCatch(C$change(s$id, d$before, d$after, "none"), error = function(e) NULL)); if (side == "two-sided") return(C$change(s$id, d$before, d$after, o$test))
  C$change(s$id, d$before, d$after, "none"); use <- !is.na(d$before) & !is.na(d$after); b <- d$before[use] == "yes"; a <- d$after[use] == "yes"; up <- sum(a & !b); down <- sum(b & !a)
  p <- binom.test(up, up + down, alternative = r_side[[side]])$p.value; keep(s$id, "binom.test", c("change:p" = if (o$test == "midp") p - dbinom(up, up + down, .5) / 2 else p)) }

# A question with several answers, a column of 0 and 1 for each: shares of people and of answers; groups by
# Bilder and Loughin's (2004) sum of chi-squares with the correction of Rao and Scott.
ref$multiple_response <- function(s, d, o) { none <- or(o$none, ""); names <- setdiff(s$roles$items, none); case <- s$id; put <- if (is.null(s$roles$asked)) rep(TRUE, nrow(d)) else d$asked %in% "yes"
  all <- as.matrix(d[put, names, drop = FALSE]); there <- complete.cases(all); chosen <- all[there, , drop = FALSE]; some <- rowSums(chosen) > 0; base <- or(o$base, "answered")
  of <- switch(base, answered = nrow(chosen), selecting = sum(some), asked = sum(put)); total <- sum(chosen)
  keep(case, "counts", c(rows = nrow(d), no_answer = sum(!there), answered = nrow(chosen), nothing_selected = sum(!some), selecting = sum(some), respondents = of, responses = total, mean = total / of))
  if (!is.null(s$roles$asked)) keep(case, "counts", c(asked = sum(put), not_asked = sum(!put)))
  if (base != "selecting") keep(case, "prop.test(correct = FALSE)$conf.int", setNames(C$share(sum(!some), of), paste0("nothing", three)))
  for (a in names) keep(case, "counts; prop.test(correct = FALSE)$conf.int", c(setNames(C$share(sum(chosen[, a]), of), paste0("respondents:", a, three)), setNames(c(sum(chosen[, a]), 100 * sum(chosen[, a]) / total), paste0(c("n:", "responses:"), a))))
  if (is.null(s$roles$group)) return(invisible())
  group <- factor(d$group[put][there]); size <- as.vector(table(group)); g <- length(size); k <- length(names)
  for (i in seq_len(g)) { one <- chosen[group == levels(group)[i], , drop = FALSE]; n <- nrow(one); keep(case, "counts", setNames(n, paste0("by:", i - 1)))
    for (a in names) keep(case, "counts; prop.test(correct = FALSE)$conf.int", setNames(c(C$share(sum(one[, a]), n), sum(one[, a])), paste0("by:", i - 1, ":", a, c(three, ":n"))))
    keep(case, "counts; prop.test(correct = FALSE)$conf.int", setNames(c(C$share(sum(rowSums(one) == 0), n), sum(rowSums(one) == 0)), paste0("by:", i - 1, ":nothing", c(three, ":n")))) }
  if (or(o$compare, "none") == "none") return(invisible())
  n <- sum(size); each <- function(f) sapply(names, function(a) unname(quiet(chisq.test(f, factor(chosen[, a]), correct = FALSE))$statistic)); seen <- each(group); q <- colMeans(chosen)
  within <- matrix(0, g * k, g * k); for (i in 1:g) { at <- (i - 1) * k + 1:k; one <- chosen[group == levels(group)[i], , drop = FALSE]; within[at, at] <- crossprod(scale(one, scale = FALSE)) / nrow(one) / size[i] }
  centre <- diag(g * k) - kronecker(matrix(size / n, g, g, byrow = TRUE), diag(k)); weight <- rep(size, each = k) / rep(q * (1 - q), g)
  lambda <- Re(eigen(diag(weight) %*% centre %*% within %*% t(centre))$values); free <- (g - 1) * k; if (g > 2) keep(case, "chisq.test of each answer by group; the value is Cramer's V", setNames(sqrt(seen / n), paste0("compare:", names)))
  else for (a in names) { x <- as.vector(tapply(chosen[, a], group, sum)); keep(case, "the difference of the two shares; Newcombe's method 10", setNames(100 * c(x[1] / size[1] - x[2] / size[2], C$newcombe(x[1], size[1], x[2], size[2])), paste0("compare:", a, three))) }
  keep(case, "sum of the chi-squares, corrected by the eigenvalues of its quadratic form", c(whole = sum(seen), whole_corrected = free * sum(seen) / sum(lambda^2), whole_df = free^2 / sum(lambda^2))[if (o$compare == "asymptotic") 1:3 else 1], relative = 1e-7)
  if (o$compare == "asymptotic") { p <- pchisq(seen, g - 1, lower.tail = FALSE); after <- p.adjust(p, r_name[[o$adjust]]); keep(case, "chisq.test, p.adjust", c(setNames(p, paste0("compare:", names, ":p_unadjusted")), setNames(after, paste0("compare:", names, ":p_adjusted")), setNames(p, paste0("compare:", names, ":p"))))
    keep(case, "pchisq with the corrected degrees of freedom", c("whole_corrected:p" = pchisq(free * sum(seen) / sum(lambda^2), free^2 / sum(lambda^2), lower.tail = FALSE)), relative = 1e-7) }
  else { drawn <- replicate(6000, each(sample(group))); p <- (1 + rowSums(drawn >= seen - 1e-9)) / 6001; e <- sqrt(pmax(p, 1e-3) * (1 - p) * (1 / 9999 + 1 / 6000)); after <- p.adjust(p, r_name[[o$adjust]])
    keep(case, "6,000 random divisions into groups", c(setNames(p, paste0("compare:", names, ":p_unadjusted")), setNames(p, paste0("compare:", names, ":p"))), error = c(e, e)); keep(case, "p.adjust of the p by random divisions", setNames(after, paste0("compare:", names, ":p_adjusted")), error = k * max(e))
    whole <- (1 + sum(colSums(drawn) >= sum(seen) - 1e-9)) / 6001; keep(case, "the sum of the chi-squares; 6,000 random divisions", c(whole_corrected = sum(seen))); keep(case, "6,000 random divisions into groups", c("whole_corrected:p" = whole), error = sqrt(max(whole, 1e-3) * (1 - whole) * (1 / 9999 + 1 / 6000))) } }

# ================================================================== one sample, groups, the same people again
ref$one_sample <- function(s, d, o) { side <- r_side[[or(o$alternative, "two-sided")]]; mu <- as.numeric(o$reference); G$one(s$id, d$y, mu, o$method, side)
  if (o$method == "sign" && side != "two.sided") { drop_kept(s$id, "^share:p$"); e <- round(d$y[!is.na(d$y)] - mu, 10); keep(s$id, "binom.test", c("share:p" = binom.test(sum(e > 0), sum(e != 0), alternative = side)$p.value)) } }
ref$groups <- function(s, d, o) G$two(s$id, d$y, d$group, o$method)
ref$omnibus <- function(s, d, o) G$omnibus(s$id, d$y, d$group, o$method)
ref$batch_groups <- function(s, d, o) { outcomes <- G$by(d, s$roles$outcomes, "group")
  # An outcome that nobody of a group has is compared between the others, and one without variation or with two groups left is in no family.
  outcomes <- lapply(outcomes, function(y) y[lengths(y) > 0]); if (length(unique(na.omit(d$group))) > 2) outcomes <- Filter(function(y) length(y) > 2 && min(lengths(y)) > 1 && length(unique(unlist(y))) > 1, outcomes)
  if (length(outcomes[[1]]) == 2) G$batch_two(s$id, outcomes, r_name[[o$adjust]], o$two_group_method) else { G$batch(s$id, outcomes, r_name[[o$adjust]]); G$permuted(s$id, outcomes) } }
ref$paired <- function(s, d, o) W$paired(s$id, d$before, d$after, if (o$method == "paired_t") "t" else "wilcoxon")
ref$repeated <- function(s, d, o) W$repeated(s$id, d[s$roles$measures], if (o$method == "rm_anova") "anova" else "friedman")

# ================================================================== models
plus <- function(...) paste(c(...), collapse = " + ")
ref$regression <- function(s, d, o) M$regression(s$id, d, as.formula(paste("y ~", plus(s$roles$predictors))), o$hc3 == "yes")
ref$logistic <- function(s, d, o) M$logistic(s$id, d, as.formula(paste("y ~", plus(s$roles$predictors))))
ref$ancova <- function(s, d, o) M$covariance(s$id, d, "y", s$roles$covariates, o$mode == "interaction")

# Columns of a model matrix under the program's names: "f = b (vs a)", "x1 \u00d7 f=b", "f = b \u00d7 g = q".
factor_in <- function(p, factors) factors[vapply(factors, function(f) startsWith(p, f), logical(1))]
labels_of <- function(m, factors, product, sign) sapply(names(coef(m))[-1], function(name) { parts <- strsplit(name, ":", fixed = TRUE)[[1]]
  one <- sapply(parts, function(p) { f <- factor_in(p, factors); if (!length(f)) return(c(p, p)); value <- substring(p, nchar(f) + 1); c(paste0(f, " = ", value, " (vs ", levels(m$model[[f]])[1], ")"), paste0(f, sign, value)) })
  if (length(parts) == 1) one[1, 1] else { order <- match(product, sapply(parts, function(p) { f <- factor_in(p, factors); if (length(f)) f else p })); paste(one[2, order], collapse = paste0(" ", x_sign, " ")) } })
ref$linear_model <- function(s, d, o) { factors <- or(s$roles$factors, character()); numbers <- or(s$roles$predictors, character()); product <- c(s$roles$product_a, s$roles$product_b); d <- na.omit(d[c("y", numbers, factors)])
  for (f in factors) { there <- sort(unique(d[[f]])); first <- switch(or(o$reference, "first"), first = there[1], last = there[length(there)], most_frequent = names(which.max(table(d[[f]])))); d[[f]] <- factor(d[[f]], c(first, setdiff(there, first))) }
  if (or(o$center, "no") == "yes") for (v in intersect(product, numbers)) d[[v]] <- d[[v]] - mean(d[[v]])
  whole <- c(numbers, factors, if (length(product)) paste(product, collapse = ":")); f <- as.formula(paste("y ~", plus(whole))); m <- lm(f, d); names <- c("Constant", unname(labels_of(m, factors, product, "=")))
  without <- function(gone) { left <- setdiff(whole, gone); as.formula(paste("y ~", if (length(left)) plus(left) else "1")) }; blocks <- list(); joined <- paste(product, collapse = ":")
  for (f1 in factors) blocks[[if (f1 %in% product) paste(f1, "(with its products)") else f1]] <- without(c(f1, if (f1 %in% product) joined))
  if (length(product)) blocks[[paste(product, collapse = paste0(" ", x_sign, " "))]] <- without(joined)
  M$linear(s$id, d, f, names, blocks, hc3 = or(o$hc3, "no") == "yes", relative = 1e-7); far <- cooks.distance(m)
  if (anyNA(far)) keep(s$id, no_distance, c(cook_above = sum(far > 4 / nobs(m), na.rm = TRUE), cook_largest = max(far, na.rm = TRUE))) }

# Logistic model with categories: Wald limits, likelihood-ratio tests of every predictor, adjusted shares (emmeans).
ref$logistic_model <- function(s, d, o) { factors <- or(s$roles$factors, character()); numbers <- or(s$roles$predictors, character()); product <- c(s$roles$product_a, s$roles$product_b); case <- s$id; d <- na.omit(d[c("y", numbers, factors)]); first <- fromJSON(o$references)
  for (f in factors) d[[f]] <- factor(d[[f]], c(first[[f]], setdiff(sort(unique(d[[f]])), first[[f]]))); if (or(o$center, "no") == "yes") for (v in intersect(product, numbers)) d[[v]] <- d[[v]] - mean(d[[v]])
  d$event <- as.numeric(d$y == o$event); whole <- c(numbers, factors, if (length(product)) paste(product, collapse = ":")); fit <- function(terms) glm(reformulate(if (length(terms)) terms else "1", "event"), binomial, d, control = M$exactly); m <- fit(whole)
  x <- model.matrix(m); p <- fitted(m); v <- solve(crossprod(x, x * (p * (1 - p)))); b <- coef(m); se <- sqrt(diag(v)); lr <- m$null.deviance - m$deviance; df <- m$df.null - m$df.residual; half <- qnorm(.975) * se; wald <- 2 * pnorm(-abs(b / se))
  keep(case, "glm(binomial)", c(n = nrow(d), events = sum(d$event), chi2 = lr, df = df, "chi2:p" = pchisq(lr, df, lower.tail = FALSE), mcfadden = 1 - m$deviance / m$null.deviance, aic = AIC(m), auc = M$auc(m)), relative = 1e-7)
  keep(case, "coef(glm), the covariance from the last step", c(constant = b[[1]], "constant:low" = (b - half)[[1]], "constant:high" = (b + half)[[1]], "constant:p" = wald[[1]]), relative = 1e-6); label <- labels_of(m, factors, product, " = ")
  for (i in seq_along(label)) keep(case, "exp of b and its limits", setNames(c(exp(b[i + 1] + c(0, -half[i + 1], half[i + 1])), wald[i + 1]), paste0("or:", label[i], c(three, ":p"))), relative = 1e-6)
  g <- suppressMessages(vif(m)); if (!is.matrix(g)) g <- cbind(g)
  for (t in whole) { inside <- strsplit(t, ":", fixed = TRUE)[[1]]; w <- fit(whole[!(whole == t | (length(inside) == 1 & grepl(":", whole, fixed = TRUE) & t %in% product))]); gap <- w$deviance - m$deviance; k <- w$df.residual - m$df.residual; name <- paste(inside, collapse = paste0(" ", x_sign, " "))
    keep(case, "two glm, with and without it", setNames(c(gap, pchisq(gap, k, lower.tail = FALSE), k), paste0(c("lr:", "lr:", "df:"), name, c("", ":p", ""))), relative = 1e-6); row <- intersect(c(t, paste(rev(inside), collapse = ":")), rownames(g))[1]; keep(case, "car::vif", setNames(g[row, 1], paste0("gvif:", name)), relative = 1e-5) }
  focus <- or(o$compare, ""); if (!nzchar(focus)) return(invisible()); by <- if (focus %in% product) setdiff(product, focus) else NULL; at <- if (!is.null(by) && by %in% numbers) setNames(list(mean(d[[by]]) + c(-1, 0, 1) * sd(d[[by]])), by) else list()
  e <- suppressMessages(emmeans(m, as.formula(paste("~", focus, if (!is.null(by)) paste("|", by))), weights = if (nzchar(or(o$weights, ""))) o$weights else "equal", at = at, vcov. = v)); t <- as.data.frame(summary(e, type = "response")); two <- as.data.frame(summary(pairs(e, adjust = "none"), type = "response", infer = TRUE))
  two$after <- p.adjust(two$p.value, r_name[[o$adjust]]); place <- function(rows) if (is.null(by)) rep(0, nrow(rows)) else if (length(at)) match(rows[[by]], sort(unique(t[[by]]))) - 1 else match(as.character(rows[[by]]), sort(levels(d[[by]]))) - 1; t$k <- place(t); two$k <- place(two)
  for (i in seq_len(nrow(t))) keep(case, "emmeans", setNames(100 * c(t$prob[i], t$asymp.LCL[i], t$asymp.UCL[i]), paste0("share:", t$k[i], ":", t[[focus]][i], three)), relative = 1e-6); order <- sort(levels(d[[focus]]))
  for (i in seq_len(nrow(two))) { ab <- strsplit(as.character(two$contrast[i]), " / ", fixed = TRUE)[[1]]; value <- c(two$odds.ratio[i], two$asymp.LCL[i], two$asymp.UCL[i]); if (match(ab[1], order) > match(ab[2], order)) { ab <- rev(ab); value <- 1 / value[c(1, 3, 2)] }
    keep(case, "pairs(emmeans), p.adjust", setNames(c(value, two$after[i], two$p.value[i], two$after[i]), paste0("pair:", two$k[i], ":", ab[1], ":", ab[2], c(three, ":p", ":p_unadjusted", ":p_adjusted"))), relative = 1e-6) } }

ref$factorial <- function(s, d, o) { case <- s$id; d <- na.omit(d[c("y", "a", "b")]); d$a <- factor(d$a); d$b <- factor(d$b); contrasts(d$a) <- contr.sum(nlevels(d$a)); contrasts(d$b) <- contr.sum(nlevels(d$b)); m <- lm(y ~ a * b, d); n <- nrow(d); keep(case, "length", c(n = n))
  t <- Anova(m, type = c(II = 2, III = 3)[[o$squares]])[c("a", "b", "a:b", "Residuals"), ]; for (i in 1:3) { f <- t[i, "F value"]; l <- M$from_f(f, t[i, "Df"], t[4, "Df"]); name <- c("a", "b", paste("a", x_sign, "b"))[i]
    keep(case, "car::Anova", setNames(c(f, t[i, "Pr(>F)"], t[i, 1] / (t[i, 1] + t[4, 1])), paste0(c("f:", "f:", "eta:"), name, c("", ":p", "")))); keep(case, "lambda / (lambda + n), lambda by inversion of pf", setNames(l / (l + n), paste0("eta:", name, three[-1])), relative = 1e-6) }
  w <- leveneTest(m); keep(case, "car::leveneTest", c(levene = w[1, "F value"], "levene:p" = w[1, "Pr(>F)"])); if (or(o$compare, "none") == "none") return(invisible()); focus <- o$focus; other <- setdiff(c("a", "b"), focus); simple <- o$compare == "simple"
  e <- if (simple) emmeans(m, as.formula(paste("~", focus, "|", other))) else emmeans(m, as.formula(paste("~", focus)), weights = o$weights); t <- as.data.frame(summary(e)); p <- as.data.frame(summary(pairs(e, adjust = "none"), infer = TRUE)); p$after <- p.adjust(p$p.value, r_name[[o$adjust]])
  place <- function(rows) if (simple) match(as.character(rows[[other]]), levels(d[[other]])) - 1 else rep(0, nrow(rows)); t$k <- place(t); p$k <- place(p)
  for (i in seq_len(nrow(t))) keep(case, "emmeans", setNames(c(t$emmean[i], t$lower.CL[i], t$upper.CL[i]), paste0("mean:", t$k[i], ":", t[[focus]][i], three)))
  for (i in seq_len(nrow(p))) { ab <- strsplit(as.character(p$contrast[i]), " - ", fixed = TRUE)[[1]]; keep(case, "pairs(emmeans), p.adjust", setNames(c(p$estimate[i], p$lower.CL[i], p$upper.CL[i], p$after[i], p$p.value[i], p$after[i]), paste0("pair:", p$k[i], ":", ab[1], ":", ab[2], c(three, ":p", ":p_unadjusted", ":p_adjusted")))) }; if (nrow(p) == 1) drop_kept(case, "^pair:.*:p_") }

# ================================================================== paths
draws <- 4000
boot <- function(case, data, statistic, program) { found <- t(replicate(draws, statistic(data[sample(nrow(data), replace = TRUE), ]))); if (nrow(found) == 1) found <- t(found); point <- statistic(data); colnames(found) <- names(point); found <- found[complete.cases(found), , drop = FALSE]; each <- function(v) c(sd(v), tails_of(v))
  for (k in names(point)) { error <- apply(replicate(200, each(sample(found[, k], program, TRUE))), 1, sd) * sqrt(1 + program / draws); keep(case, "product of the coefficients of lm", setNames(point[[k]], paste0(k, ":value"))); keep(case, "percentile bootstrap, 4,000 samples of its own", setNames(each(found[, k]), paste0(k, c(":se", ":low", ":high"))), error = error) } }
beta <- function(y, ...) .lm.fit(cbind(1, ...), y)$coefficients
no_distance <- "cooks.distance; none for a person who alone decides a coefficient"
two_valued <- function(v) length(unique(v)) == 2
equation <- function(s, key, u, outcome, terms, hc3) { m <- lm(as.formula(paste(outcome, "~", plus(terms))), u); names <- c("const", names(terms)); binary <- names(terms)[sapply(terms, function(t) t %in% names(u) && two_valued(u[[t]]))]; found <- P$equation(s$id, key, m, names, hc3, binary = binary); far <- cooks.distance(m)
  if (anyNA(far)) keep(s$id, no_distance, setNames(sum(far > 4 / nobs(m), na.rm = TRUE), paste0("[", key, "] model:cook_above"))); if (length(terms) == 1) drop_kept(s$id, paste0("^\\[", key, "\\].*:vif$")); found }
covariates_of <- function(s) { v <- or(s$roles$covariates, character()); setNames(v, if (length(v)) paste0("c", seq_along(v) - 1) else character()) }
ref$mediation <- function(s, d, o) { r <- s$roles; cov <- covariates_of(s); hc3 <- or(o$hc3, "no") == "yes"; u <- na.omit(d[c("x", r$mediators, "y", cov)]); case <- s$id; keep(case, "length", c(n = nrow(u))); k <- length(r$mediators); keys <- paste0("m", seq_len(k) - 1); m <- list()
  for (i in seq_len(k)) m[[i]] <- equation(s, keys[i], u, r$mediators[i], c(x = "x", cov), hc3); y <- equation(s, "y", u, "y", c(x = "x", setNames(r$mediators, keys), cov), hc3); whole <- equation(s, "total", u, "y", c(x = "x", cov), hc3)
  for (i in seq_len(k)) { P$path(case, paste0("a:", keys[i]), m[[i]], "x"); P$path(case, paste0("b:", keys[i]), y, keys[i]) }; P$path(case, "direct", y, "x"); P$path(case, "total", whole, "x"); C1 <- as.matrix(u[cov]); u$row <- seq_len(nrow(u))
  two <- two_valued(u$x)                                # of two groups: in standard deviations of y only; a sample of one group has no path
  boot(case, u, function(v) { z <- as.matrix(v[cov]); a <- sapply(r$mediators, function(n) beta(v[[n]], v$x, z)[2]); b <- beta(v$y, v$x, as.matrix(v[r$mediators]), z)[1 + seq_len(k) + 1]; one <- unname(a) * b; f <- (if (two) 1 else sd(v$x)) / sd(v$y)
    if (min(v$x) == max(v$x)) one <- one * NA
    c(setNames(one, paste0("indirect:", keys)), if (k > 1) c(indirect_total = sum(one)), setNames(one * f, paste0("indirect_std:", keys)), if (k > 1) c(indirect_std_total = sum(one) * f)) }, as.integer(o$resamples)) }
ref$moderation <- function(s, d, o) { cov <- covariates_of(s); case <- s$id; hc3 <- or(o$hc3, "no") == "yes"; u <- na.omit(d[c("x", "w", "y", cov)]); keep(case, "length", c(n = nrow(u))); w <- u$w; p <- P$places(w); keep(case, "mean, sd, quantile(type = 7)", p); centre <- or(o$center, "no") == "mean"; cw <- if (centre) mean(w) else 0
  u$X <- u$x - (if (centre) mean(u$x) else 0); u$W <- w - cw; u$XW <- u$X * u$W; q <- equation(s, "y", u, "y", c(x = "X", w = "W", "x*w" = "XW", cov), hc3)
  P$path(case, "b:x", q, "x"); P$path(case, "b:w", q, "w"); P$path(case, "interaction", q, "x*w"); for (k in names(p)) keep(case, "b1 + b3 w, variance from vcov", with_prefix(paste0("cond:x@", k), P$at(q, "x", "x*w", p[[k]] - cw)))
  P$product_test(case, paste("product x", x_sign, "w on y"), q$m, update(q$m, . ~ . - XW), hc3, "XW"); if (length(p) != 6) return(invisible())
  f <- function(v) abs(P$at(q, "x", "x*w", v - cw)[["t"]]) - qt(.975, q$df); grid <- seq(min(w), max(w), length.out = 2001); g <- sapply(grid, f); at <- which(diff(sign(g)) != 0)
  for (i in seq_along(at)) { r <- uniroot(f, grid[at[i] + 0:1], tol = 1e-13)$root; keep(case, "where |t| crosses its critical value (uniroot)", with_prefix(paste0("johnson_neyman:", i), c(w = r, share_below = mean(w < r))), relative = 1e-6) } }
ref$conditional_process <- function(s, d, o) { cov <- covariates_of(s); case <- s$id; hc3 <- or(o$hc3, "no") == "yes"; seven <- o$method == "7"; med <- s$roles$mediators[1]; u <- na.omit(d[c("x", med, "w", "y", cov)]); keep(case, "length", c(n = nrow(u))); p <- P$places(u$w); keep(case, "mean, sd, quantile(type = 7)", p)
  centre <- or(o$center, "no") == "mean"; cw <- if (centre) mean(u$w) else 0; u$W <- u$w - cw; first <- if (seven) "x" else med; u$F <- u[[first]] - (if (centre) mean(u[[first]]) else 0); u$FW <- u$F * u$W
  if (seven) { a <- equation(s, "m0", u, med, c(x = "F", w = "W", "x*w" = "FW", cov), hc3); y <- equation(s, "y", u, "y", c(x = "x", m0 = med, cov), hc3); q <- a; one <- "x"; both <- "x*w" }
  else { a <- equation(s, "m0", u, med, c(x = "x", cov), hc3); y <- equation(s, "y", u, "y", c(x = "x", m0 = "F", w = "W", "m0*w" = "FW", cov), hc3); q <- y; one <- "m0"; both <- "m0*w" }
  P$path(case, "a:m0", a, "x"); P$path(case, "b:m0", y, "m0"); P$path(case, "direct", y, "x"); P$path(case, "interaction:m0", q, both); side <- if (seven) "a" else "b"
  for (k in names(p)) keep(case, "b1 + b3 w, variance from vcov", with_prefix(paste0("cond:", side, ":m0@", k), P$at(q, one, both, p[[k]] - cw)))
  P$product_test(case, paste("product", if (seven) "x" else med, x_sign, "w on", if (seven) med else "y"), q$m, update(q$m, . ~ . - FW), hc3, "FW")
  boot(case, u, function(v) { z <- as.matrix(v[cov]); if (seven) { a <- beta(v[[med]], v$x, v$w, v$x * v$w, z); b <- beta(v$y, v$x, v[[med]], z)[3]; c("index:m0" = a[4] * b, setNames((a[2] + a[4] * p) * b, paste0("cond_indirect:m0@", names(p)))) }
    else { a <- beta(v[[med]], v$x, z)[2]; b <- beta(v$y, v$x, v[[med]], v$w, v[[med]] * v$w, z); c("index:m0" = a * b[5], setNames(a * (b[3] + b[5] * p), paste0("cond_indirect:m0@", names(p)))) } }, as.integer(o$resamples)) }

# ================================================================== how many people
first <- function(power, goal, from) { step <- from; while (power(step) < goal) step <- step * 2; low <- max(from, step %/% 2); high <- step; while (high - low > 1) { middle <- (low + high) %/% 2; if (power(middle) < goal) low <- middle else high <- middle }; if (power(low) >= goal) low else high }          # rises all the time
settled <- function(power, goal, from, to) { p <- sapply(from:to, power); stopifnot(tail(p, 40) >= goal); (from:to)[max(which(p < goal))] + 1 }
root <- function(g, low, high) uniroot(g, c(low, high), tol = 1e-12)$root
ref$planner <- function(s, d, o) { v <- o$values; alpha <- or(o$alpha, .05); goal <- or(o$power, .8); two <- or(o$side, "two-sided") == "two-sided"; ratio <- or(o$ratio, 1); keep_plan <- function(how, people, ...) { recruit <- ceiling(people / (1 - or(o$dropout, 0) / 100) - 1e-9); keep(s$id, how, c(setNames(people, paste0("people:", seq_along(people))), setNames(recruit, paste0("recruit:", seq_along(recruit))), ...), relative = 1e-6) }
  by_t <- function(shift, df) { cut <- qt(alpha / (if (two) 2 else 1), df, lower.tail = FALSE); pt(cut, df, shift, lower.tail = FALSE) + (if (two) pt(-cut, df, shift) else 0) }
  exact_r <- function(rho, n) integrate(function(u) sapply(u, function(one) by_t(rho / sqrt(1 - rho^2) * sqrt(one), n - 2)) * dchisq(u, n - 1), qchisq(1e-14, n - 1), qchisq(1e-14, n - 1, lower.tail = FALSE), rel.tol = 1e-10, subdivisions = 1000)$value
  binomial <- function(n, p0, up) { k <- 0:n; w <- dbinom(k, n, p0); if (two) sapply(w, function(one) min(1, sum(w[w <= one * (1 + 1e-7)]))) else if (up) rev(cumsum(rev(w))) else cumsum(w) }
  of_share <- function(n, p0, p1) sum(dbinom(0:n, n, p1)[binomial(n, p0, p1 > p0) <= alpha]); wilson <- function(p, n, z) sort(Re(polyroot(c(p^2, -2 * p - z^2 / n, 1 + z^2 / n)))); question <- or(o$question, "size"); z <- qnorm(1 - (1 - or(o$level, .95)) / 2)
  spread <- if (o$design == "paired_means" && o$way == "sds") sqrt(v$sd^2 + v$sd2^2 - 2 * v$r * v$sd * v$sd2) else v$sd
  if (question == "width") { half <- switch(o$design, one_mean = function(n) qt(1 - (1 - or(o$level, .95)) / 2, n - 1) * v$sd / sqrt(n), one_proportion = function(n) 100 * diff(wilson(v$share / 100, n, z)) / 2, correlation = function(n) diff(tanh(atanh(v$r) + c(-1, 1) * z / sqrt(n - 3))) / 2)
    n <- 5; while (half(n) > o$width) n <- n + 1; return(keep_plan("half of the interval that is to be expected", n, width = half(n), as_narrow = if (o$design == "one_mean") pchisq((n - 1) * (o$width / half(n))^2, n - 1))) }
  if (o$design %in% c("one_mean", "paired_means")) { effect <- if (is.null(v[["d"]])) v$difference / spread else v[["d"]]; f <- function(n) by_t(effect * sqrt(n), n - 1); n <- first(f, goal, 2); return(keep_plan("non-central t with n - 1 df", n, power = f(n))) }
  if (o$design == "two_means") { gap <- if (is.null(v[["d"]])) v$difference else v[["d"]]; s1 <- or(v$sd, 1); s2 <- or(v$sd2, s1); f <- function(n, gap) { m <- ceiling(ratio * n - 1e-9); a <- s1^2 / n; b <- s2^2 / m; by_t(gap / sqrt(a + b), (a + b)^2 / (a^2 / (n - 1) + b^2 / (m - 1))) }
    if (question == "detect") return(keep_plan("non-central t, uniroot", c(o$n, ceiling(ratio * o$n)), power = f(o$n, gap), "detect:d" = root(function(e) f(o$n, e) - goal, .01, 5)))
    n <- first(function(n) f(n, gap), goal, 2); return(keep_plan("non-central t with Welch's df at the assumed spreads", c(n, ceiling(ratio * n - 1e-9)), power = f(n, gap))) }
  if (o$design == "correlation") { if (question == "detect") return(keep_plan("integral of the non-central t, uniroot", o$n, power = exact_r(v$r, o$n), "detect:r" = root(function(r) exact_r(r, o$n) - goal, .01, .95))); f <- function(n) exact_r(v$r, n); n <- first(f, goal, 5); return(keep_plan("integral of the non-central t over the spread of x", n, power = f(n))) }
  if (o$design == "anova") { k <- or(o$groups, 3); f2 <- switch(o$way, f = v$f^2, eta2 = v$eta2 / (1 - v$eta2), means = mean((unlist(v$means) - mean(unlist(v$means)))^2) / v$sd^2); f <- function(n) pf(qf(1 - alpha, k - 1, k * (n - 1)), k - 1, k * (n - 1), f2 * k * n, lower.tail = FALSE); n <- first(f, goal, 2); return(keep_plan("non-central F", rep(n, k), power = f(n))) }
  if (o$design == "one_proportion") { f <- function(n) of_share(n, v$reference / 100, v$share / 100); n <- settled(f, goal, 5, 400); return(keep_plan("every sample of n people, p as in binom.test", n, power = f(n))) }
  if (o$design == "two_proportions" && o$test == "z") { p <- c(v$share, v$share2) / 100; f <- function(n) power.prop.test(n = n, p1 = p[1], p2 = p[2], sig.level = alpha, alternative = if (two) "two.sided" else "one.sided")$power; n <- first(f, goal, 3); return(keep_plan("power.prop.test", c(n, n), power = f(n))) }
  if (o$design == "two_proportions") { p <- c(v$share, v$share2) / 100; f <- function(n) sum(sapply(0:(2 * n), function(k) { a <- max(0, k - n):min(n, k); w <- dhyper(a, n, n, k); seen <- sapply(w, function(one) sum(w[w <= one * (1 + 1e-7)])); sum((dbinom(a, n, p[1]) * dbinom(k - a, n, p[2]))[seen <= alpha]) })); n <- settled(f, goal, 3, 120); return(keep_plan("every pair of samples, p as in fisher.test", c(n, n), power = f(n))) }
  g <- v$gained / 100; l <- v$lost / 100; f <- function(n) sum(sapply(1:n, function(k) dbinom(k, n, g + l) * of_share(k, .5, g / (g + l)))); n <- settled(f, goal, 5, 260); keep_plan("every number of changes and of gains among them", n, power = f(n)) }

# ================================================================== every scenario
told <- fromJSON(file.path(work, "scenarios.json"), simplifyVector = TRUE, simplifyDataFrame = FALSE); mine <- told[seq_along(told) %% part[2] == part[1] %% part[2]]
failed <- character()
for (s in mine) { shared$loose <- or(s$loose, 1); set.seed(s$seed %% 2147483647); d <- if (nzchar(s$csv)) read.csv(file.path(work, s$csv), na.strings = "", check.names = FALSE, stringsAsFactors = FALSE, blank.lines.skip = FALSE) else NULL
  if (!is.null(d)) for (v in names(d)) if (all(is.na(d[[v]]))) d[[v]] <- as.numeric(d[[v]])
  if (nzchar(or(s$words, ""))) d[[s$words]] <- quiet(as.numeric(d[[s$words]]))   # a word among the numbers is no value
  done <- tryCatch({ quiet(ref[[s$method]](s, d, s$options)); "" }, error = function(e) conditionMessage(e)); if (nzchar(done)) failed <- c(failed, paste0(s$id, ": ", done)) }
all <- do.call(rbind, shared$kept); all <- all[!is.na(all$reference), ]; quoted <- function(x) ifelse(grepl("[,\"]", x), paste0("\"", gsub("\"", "\"\"", x), "\""), x)
digits <- function(x, n) trimws(formatC(x, digits = n, format = "g", width = 1)); all$reference <- digits(all$reference, 15); all$within <- digits(all$within, 3)
file <- file(file.path(work, paste0("references_", part[1], ".csv")), "wb"); writeLines(enc2utf8(c("scenario,quantity,reference,within,how", do.call(paste, c(lapply(all, quoted), sep = ",")))), file, sep = "\n", useBytes = TRUE); close(file)
if (part[1] == 1) writeLines(c(R.version.string, sapply(c("car", "emmeans", "GPArotation", "jsonlite"), function(p) paste(p, packageVersion(p)))), file.path(work, "versions.txt"))
writeLines(failed, file.path(work, paste0("failed_", part[1], ".txt"))); cat(nrow(all), "values of", length(unique(all$case)), "scenarios;", length(failed), "without a reference\n"); if (length(failed)) cat(failed, sep = "\n")
