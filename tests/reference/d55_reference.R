# Reference values for the methods of D55, calculated in R alone.
#
#   Rscript tests/reference/d55_reference.R > tests/reference/d55_reference.json
#
# Nothing of the program is used here, and the program uses nothing of this:
# the file with the results is what tests/test_one_sample.py,
# tests/test_categorical_tests.py, tests/test_proportions.py,
# tests/test_effect_intervals.py, tests/test_partial_correlation.py and
# tests/test_response_tests.py compare the engine with. The data are written
# out in the file (or are examples/handbook_study.csv), so the tests need no R.
# Packages: jsonlite, coin, contingencytables, exact2x2, nparcomp, ppcor, MRCV
# (versions are in the output).

if (nzchar(Sys.getenv("R_REFERENCE_LIB"))) .libPaths(c(.libPaths(), Sys.getenv("R_REFERENCE_LIB")))
suppressMessages({
  library(jsonlite); library(coin); library(contingencytables); library(exact2x2); library(nparcomp)
})
out <- list()
keep <- function(...) out[[length(out) + 1]] <<- list(...)
num <- function(x) if (is.infinite(x)) ifelse(x > 0, "Inf", "-Inf") else unname(x)
sides <- c("two.sided", "greater", "less")

# ---------------------------------------------------------------- one sample
samples <- list(
  normal = c(52.1, 47.3, 58.9, 61.2, 49.5, 55.5, 43.8, 57.7, 50.2, 53.4, 46.1, 59.3, 51.8, 48.8),
  ties   = c(3, 5, 4, 4, 2, 5, 3, 4, 5, 5, 1, 4, 3, 4, 5, 2, 4, 4),
  small  = c(2.5, 3.1, 4.7, 5.2, 1.9, 3.3),
  skewed = c(0.2, 0.4, 0.5, 0.9, 1.1, 1.6, 2.7, 4.8, 9.5, 17.3, 0.3, 0.7),
  long   = round(qnorm(ppoints(60), 101.5, 14.2), 1))
references <- list(normal = 50, ties = 3, small = 3, skewed = 1, long = 100)
inverted <- function(t, df, wanted) uniroot(function(nc) pt(t, df, nc) - wanted, c(-60, 60), tol = 1e-13)$root
for (name in names(samples)) for (side in sides) {
  x <- samples[[name]]; mu <- references[[name]]; n <- length(x)
  t <- t.test(x, mu = mu, alternative = side); both <- t.test(x, mu = mu)
  d <- (mean(x) - mu) / sd(x)
  keep(test = "t", data = name, side = side, reference = mu, t = num(t$statistic), df = num(t$parameter),
       p = t$p.value, low = both$conf.int[1] - mu, high = both$conf.int[2] - mu, d = d,
       d_low = inverted(d * sqrt(n), n - 1, 0.975) / sqrt(n),
       d_high = inverted(d * sqrt(n), n - 1, 0.025) / sqrt(n))
  e <- round(x - mu, 10); e <- e[e != 0]; m <- length(e)
  # The exact distribution of the observed ranks, equal distances included.
  w <- wilcoxsign_test(e ~ rep(0, m), distribution = "exact", zero.method = "Wilcoxon", alternative = side)
  r <- rank(abs(e)); plus <- sum(r[e > 0])
  keep(test = "wilcoxon", data = name, side = side, reference = mu, w = plus, n = m,
       p = as.numeric(pvalue(w)), r = 2 * plus / sum(r) - 1)
  s <- binom.test(sum(e > 0), m, alternative = side)
  keep(test = "sign", data = name, side = side, reference = mu, above = sum(e > 0), n = m, p = s$p.value,
       low = binom.test(sum(e > 0), m)$conf.int[1], high = binom.test(sum(e > 0), m)$conf.int[2])
}
for (name in c("normal", "small", "long")) {       # no value equal to the reference, no ties among the data
  x <- samples[[name]]; x <- x + seq_along(x) * 1e-7
  h <- suppressWarnings(wilcox.test(x, mu = 0, conf.int = TRUE, exact = TRUE))
  k <- qbinom(0.025, length(x), 0.5); s <- sort(x)
  keep(test = "estimate", data = name, x = x, pseudomedian = unname(h$estimate), low = h$conf.int[1],
       high = h$conf.int[2], median_low = s[max(k, 1)], median_high = s[length(x) - max(k, 1) + 1])
}

# ------------------------------------------------------------- one proportion
for (case in list(c(7, 20, .5), c(0, 12, .1), c(12, 12, .8), c(3, 150, .05), c(61, 97, .5), c(1, 9, .3), c(480, 1000, .5))) {
  x <- case[1]; n <- case[2]; p0 <- case[3]
  w <- Wilson_score_CI_1x2(x, n); e <- binom.test(x, n)$conf.int
  keep(test = "one_proportion", x = x, n = n, p0 = p0, wilson = c(w$lower, w$upper), exact = c(e[1], e[2]),
       p = sapply(sides, function(side) binom.test(x, n, p0, alternative = side)$p.value))
}

# ------------------------------------------------ two independent proportions
for (case in list(c(14, 31, 15, 27), c(3, 10, 0, 12), c(0, 15, 6, 14), c(25, 25, 18, 24), c(88, 200, 61, 190), c(1, 60, 7, 55), c(45, 52, 9, 48))) {
  t <- matrix(c(case[1], case[2] - case[1], case[3], case[4] - case[3]), 2, byrow = TRUE)
  a <- Newcombe_hybrid_score_CI_2x2(t); k <- Koopman_asymptotic_score_CI_2x2(t)
  m <- MiettinenNurminen_asymptotic_score_CI_OR_2x2(t)
  z <- suppressWarnings(prop.test(case[c(1, 3)], case[c(2, 4)], correct = FALSE))
  keep(test = "two_proportions", table = case, newcombe = c(a$lower, a$upper), koopman = sapply(c(k$lower, k$upper), num),
       miettinen = sapply(c(m$lower, m$upper), num), chi2 = unname(z$statistic), p_z = z$p.value,
       p_z_greater = suppressWarnings(prop.test(case[c(1, 3)], case[c(2, 4)], correct = FALSE, alternative = "greater"))$p.value,
       p_fisher = sapply(sides, function(side) fisher.test(t, alternative = side)$p.value))
}

# ------------------------------------------------------------- the same people
for (case in list(c(14, 7, 27, 12), c(21, 9, 2, 32), c(1, 0, 6, 5), c(50, 3, 3, 40), c(59, 6, 16, 80), c(0, 12, 30, 0), c(33, 0, 0, 9))) {
  t <- matrix(case, 2, byrow = TRUE)                 # rows: before yes/no, columns: after yes/no
  i <- Newcombe_square_and_add_CI_paired_2x2(t)      # of before minus after
  lost <- case[2]; gained <- case[3]
  row <- list(test = "mcnemar", table = case, change = c(-i$upper, -i$lower))
  if (lost + gained > 0) {
    b <- binom.test(gained, lost + gained)$conf.int
    row <- c(row, list(
      exact = binom.test(gained, lost + gained)$p.value,
      exact_greater = binom.test(gained, lost + gained, alternative = "greater")$p.value,
      midp = exact2x2(t, paired = TRUE, midp = TRUE)$p.value, midp_again = McNemar_midP_test_paired_2x2(t)$midP,
      chi2 = unname(mcnemar.test(t, correct = FALSE)$statistic), p_chi2 = mcnemar.test(t, correct = FALSE)$p.value,
      corrected = unname(mcnemar.test(t)$statistic), p_corrected = mcnemar.test(t)$p.value,
      odds = sapply(b / (1 - b), num)))
  }
  out[[length(out) + 1]] <- row
}

# ------------------------------------------------------------ goodness of fit
chi_limit <- function(x, df, wanted) {
  if (pchisq(x, df) < wanted) return(0)
  uniroot(function(nc) pchisq(x, df, nc) - wanted, c(0, 10 * x + 100), tol = 1e-13)$root
}
for (case in list(list(o = c(38, 12, 10), p = c(.4, .4, .2)), list(o = c(38, 12, 10, 0), p = rep(.25, 4)),
                  list(o = c(8, 12, 10, 9, 11, 10), p = rep(1 / 6, 6)), list(o = c(3, 1, 6), p = c(.2, .3, .5)),
                  list(o = c(210, 190, 205, 395), p = c(.22, .18, .2, .4)))) {
  g <- suppressWarnings(chisq.test(case$o, p = case$p)); n <- sum(case$o); df <- length(case$o) - 1
  # Every possible sample of the expected distribution, for the small case only.
  exact <- if (n <= 10) {
    all <- expand.grid(rep(list(0:n), length(case$o))); all <- all[rowSums(all) == n, ]
    q <- apply(all, 1, function(o) sum((o - n * case$p)^2 / (n * case$p)))
    sum(apply(all, 1, function(o) dmultinom(o, prob = case$p))[q >= unname(g$statistic) - 1e-9])
  } else NA
  keep(test = "goodness_of_fit", observed = case$o, shares = case$p, chi2 = unname(g$statistic), p = g$p.value,
       residuals = unname(g$stdres), w = sqrt(unname(g$statistic) / n), exact = exact,
       w_low = sqrt(chi_limit(unname(g$statistic), df, .975) / n), w_high = sqrt(chi_limit(unname(g$statistic), df, .025) / n))
}

# -------------------------------------------------- intervals of effect sizes
groups <- list(
  even = list(a = c(5.1, 6.3, 4.8, 7.0, 5.9, 6.6, 5.5, 6.1, 4.9, 5.7), b = c(4.2, 5.0, 5.3, 4.4, 6.0, 3.9, 4.7, 5.8, 4.1, 5.2)),
  uneven = list(a = c(12, 15, 11, 18, 14, 13), b = c(10, 9, 14, 12, 8, 11, 13, 10, 7, 12, 11, 9, 10, 15, 12)),
  likert = list(a = c(4, 5, 3, 4, 4, 5, 2, 4, 5, 3, 4, 5), b = c(3, 2, 4, 3, 1, 3, 2, 4, 3, 2, 3, 5, 1)))
for (name in names(groups)) {
  a <- groups[[name]]$a; b <- groups[[name]]$b; n1 <- length(a); n2 <- length(b); f <- sqrt(n1 * n2 / (n1 + n2))
  d <- (mean(a) - mean(b)) / sqrt(((n1 - 1) * var(a) + (n2 - 1) * var(b)) / (n1 + n2 - 2))
  h <- effectsize::hedges_g(a, b); J <- h$Hedges_g / d
  y <- data.frame(v = c(b, a), g = factor(rep(c("1b", "2a"), c(n2, n1))))
  l <- npar.t.test(v ~ g, y, method = "logit", info = FALSE)$Analysis      # P(b < a) + P(a = b) / 2
  keep(test = "two_groups", data = name, a = a, b = b, d = d, d_low = inverted(d * f, n1 + n2 - 2, .975) / f,
       d_high = inverted(d * f, n1 + n2 - 2, .025) / f, effectsize_low = h$CI_low / J, effectsize_high = h$CI_high / J,
       share = l$Estimator, r_low = 2 * l$Lower - 1, r_high = 2 * l$Upper - 1)
}
f_limit <- function(f, a, b, wanted) if (pf(f, a, b) < wanted) 0 else uniroot(function(nc) pf(f, a, b, nc) - wanted, c(0, 40 * f * a + 200), tol = 1e-12)$root
for (case in list(c(8.96, 2, 152), c(1.2, 3, 36), c(0.4, 4, 60), c(25.3, 2, 27), c(3.31, 5, 294))) {
  n <- case[2] + case[3] + 1; low <- f_limit(case[1], case[2], case[3], .975); high <- f_limit(case[1], case[2], case[3], .025)
  keep(test = "eta_squared", f = case[1], df1 = case[2], df2 = case[3], low = low / (low + n), high = high / (high + n))
}
for (case in list(list(t = matrix(c(20, 10, 12, 25, 14, 9), 2)), list(t = matrix(c(30, 5, 8, 27), 2)),
                  list(t = matrix(c(12, 9, 15, 11, 10, 14, 13, 12, 9), 3)), list(t = matrix(c(40, 12, 6, 9, 35, 11, 4, 13, 42), 3)))) {
  g <- suppressWarnings(chisq.test(case$t, correct = FALSE)); x <- unname(g$statistic); df <- unname(g$parameter); n <- sum(case$t)
  k <- min(dim(case$t)) - 1
  keep(test = "cramers_v", table = case$t, chi2 = x, df = df, n = n, v = sqrt(x / (n * k)),
       low = sqrt(chi_limit(x, df, .975) / (n * k)), high = sqrt(chi_limit(x, df, .025) / (n * k)))
}

# -------------------------------------------------------- partial correlation
# The data are the example study of the program: Rscript is run in its folder.
study <- read.csv("examples/handbook_study.csv")
for (case in list(list(x = "exam_1", y = "exam_2", z = "study_hours"), list(x = "exam_1", y = "exam_2", z = c("study_hours", "age")),
                  list(x = "sleep_hours", y = "exam_2", z = c("study_hours", "age", "stress_1", "works")),
                  list(x = "stress_1", y = "stress_2", z = c("engagement_1", "sleep_hours")))) for (method in c("pearson", "spearman")) {
  d <- na.omit(study[, c(case$x, case$y, case$z)]); k <- length(case$z); n <- nrow(d)
  p <- ppcor::pcor.test(d[[1]], d[[2]], d[, case$z, drop = FALSE], method = method)
  z <- atanh(p$estimate); half <- qnorm(.975) / sqrt(n - k - 3)
  used <- if (method == "spearman") as.data.frame(lapply(d, rank)) else d
  left <- function(v) resid(lm(used[[v]] ~ as.matrix(used[, case$z])))
  keep(test = "partial", method = method, x = case$x, y = case$y, controls = as.list(case$z), n = n, r = p$estimate, t = p$statistic,
       p = p$p.value, low = tanh(z - half), high = tanh(z + half), again = cor(left(case$x), left(case$y)), plain = cor(used[[1]], used[[2]]),
       share_y = summary(lm(used[[case$y]] ~ as.matrix(used[, case$z])))$r.squared)
}

# ------------------------------------------- groups and questions with several answers
# The farmers of Bilder & Loughin (2004) and Agresti & Liu (1999), as the package has
# them: education (5 groups) by the sources of veterinary information (5 answers).
suppressMessages(library(MRCV))
data(farmer1)
several <- function(d, name, draws) {
  invisible(capture.output(m <- MI.test(d, I = 1, J = ncol(d) - 1, type = "all", B = draws, add.constant = FALSE, plot.hist = FALSE)))
  keep(test = "several_answers", data = name, group = d[[1]], chosen = as.matrix(d[, -1]), each = as.vector(m$general$X.sq.S.ij),
       total = m$general$X.sq.S, corrected = m$rs2$X.sq.S.rs2, df = m$rs2$df.rs2, p = m$rs2$p.value.rs2,
       bootstrap = m$boot$p.value.boot, bonferroni = m$bon$p.value.bon)
}
set.seed(102211); several(farmer1, "farmers", 1999)
set.seed(2); two <- data.frame(g = rep(1:2, c(70, 45)), a = rbinom(115, 1, .4), b = rbinom(115, 1, .6))
two$c <- ifelse(runif(115) < .7, two$a, rbinom(115, 1, .3)); several(two, "two groups", 999)

packages <- c("MRCV", "ppcor", "jsonlite", "coin", "contingencytables", "exact2x2", "nparcomp", "effectsize")
cat(toJSON(list(
  made_by = "tests/reference/d55_reference.R", r = R.version.string,
  packages = sapply(packages, function(p) as.character(packageVersion(p)), simplify = FALSE),
  samples = samples, results = out), auto_unbox = TRUE, digits = NA, pretty = FALSE, null = "null", na = "null"), "\n")
