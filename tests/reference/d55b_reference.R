# Reference values for the research planner (D55B), calculated in R alone.
#
#   Rscript tests/reference/d55b_reference.R > tests/reference/d55b_reference.json
#
# Nothing of the program is used here, and the program uses nothing of this:
# tests/test_sample_planning.py compares the planner with the stored results
# and needs no R. Exact tests of counts are calculated by brute force: R's own
# test on every possible sample, weighted with the chance of that sample.
# Packages: jsonlite, pwr, exact2x2 (versions are in the output).

if (nzchar(Sys.getenv("R_REFERENCE_LIB"))) .libPaths(c(.libPaths(), Sys.getenv("R_REFERENCE_LIB")))
suppressMessages({ library(jsonlite); library(pwr); library(exact2x2) })
out <- list()
keep <- function(...) out[[length(out) + 1]] <<- list(...)
sided <- function(side) if (side == "two-sided") "two.sided" else "greater"

# ---------------------------------------------------------------- t tests
for (d in c(.2, .35, .5, .8, 1.3)) for (goal in c(.8, .95)) for (side in c("two-sided", "one-sided")) {
  for (type in c("two.sample", "one.sample")) {
    n <- pwr.t.test(d = d, power = goal, type = type, alternative = sided(side))$n
    whole <- ceiling(n)
    s <- power.t.test(n = whole, delta = d, sd = 1, type = type, strict = TRUE,
                      alternative = if (side == "two-sided") "two.sided" else "one.sided")$power
    keep(test = "t", type = type, d = d, goal = goal, side = side, alpha = .05, n = whole, power = s)
  }
}
keep(test = "t", type = "two.sample", d = .5, goal = .9, side = "two-sided", alpha = .01,
     n = ceiling(pwr.t.test(d = .5, power = .9, sig.level = .01)$n),
     power = power.t.test(n = ceiling(pwr.t.test(d = .5, power = .9, sig.level = .01)$n), delta = .5,
                          sig.level = .01, strict = TRUE)$power)

# ----------------------------------- Welch's t test, unequal spreads and sizes
welch <- function(gap, s1, s2, n1, n2, alpha, side) {
  a <- s1^2 / n1; b <- s2^2 / n2; df <- (a + b)^2 / (a^2 / (n1 - 1) + b^2 / (n2 - 1)); shift <- gap / sqrt(a + b)
  cut <- qt(alpha / (if (side == "two-sided") 2 else 1), df, lower.tail = FALSE)
  pt(cut, df, shift, lower.tail = FALSE) + (if (side == "two-sided") pt(-cut, df, shift) else 0)
}
for (case in list(c(5, 8, 14, 52, 104), c(5, 14, 8, 30, 90), c(4, 10, 10, 40, 80), c(6, 5, 15, 25, 25)))
  for (side in c("two-sided", "one-sided"))
    keep(test = "welch", gap = case[1], sd = case[2], sd2 = case[3], n = case[4], n2 = case[5], side = side,
         power = welch(case[1], case[2], case[3], case[4], case[5], .05, side))

# ------------------------------------------------------------- correlation
# Exact in a bivariate normal population, by integrating over the spread of x.
exact_r <- function(rho, n, alpha, side) {
  cut <- qt(alpha / (if (side == "two-sided") 2 else 1), n - 2, lower.tail = FALSE)
  g <- function(s) sapply(s, function(one) {
    shift <- rho / sqrt(1 - rho^2) * sqrt(one)
    (pt(cut, n - 2, shift, lower.tail = FALSE) + (if (side == "two-sided") pt(-cut, n - 2, shift) else 0)) *
      dchisq(one, n - 1) })
  integrate(g, qchisq(1e-13, n - 1), qchisq(1e-13, n - 1, lower.tail = FALSE), rel.tol = 1e-10, subdivisions = 500)$value
}
for (rho in c(.1, .3, .5, .8)) for (side in c("two-sided", "one-sided")) {
  near <- pwr.r.test(r = rho, power = .8, alternative = sided(side))$n
  n <- max(5, floor(near) - 3); while (exact_r(rho, n, .05, side) < .8) n <- n + 1
  keep(test = "correlation", r = rho, side = side, n = n, power = exact_r(rho, n, .05, side), pwr_n = near)
}

# ------------------------------------------------------------------- ANOVA
for (case in list(c(3, .1), c(3, .25), c(3, .4), c(4, .25), c(5, .25), c(10, .25), c(2, .25), c(6, .33)))
  for (goal in c(.8, .95)) {
    n <- ceiling(pwr.anova.test(k = case[1], f = case[2], power = goal)$n)
    keep(test = "anova", groups = case[1], f = case[2], goal = goal, n = n,
         power = power.anova.test(groups = case[1], n = n, between.var = case[2]^2 * case[1] / (case[1] - 1),
                                  within.var = 1)$power)
  }

# --------------------------------------------- one share, exact binomial test
for (case in list(c(50, 65, 97), c(50, 65, 96), c(20, 35, 60), c(5, 15, 48), c(90, 75, 55), c(50, 80, 23)))
  for (side in c("two-sided", "one-sided")) {
    p0 <- case[1] / 100; p1 <- case[2] / 100; n <- case[3]
    how <- if (side == "two-sided") "two.sided" else if (p1 > p0) "greater" else "less"
    p <- sapply(0:n, function(x) binom.test(x, n, p0, alternative = how)$p.value)
    keep(test = "one_share", reference = case[1], share = case[2], n = n, side = side,
         power = sum(dbinom(0:n, n, p1)[p <= .05]))
  }

# ------------------------------------------------ two shares, Fisher and z
fisher_power <- function(p1, p2, n1, n2, how) {
  total <- 0
  for (a in 0:n1) for (b in 0:n2) {
    p <- fisher.test(matrix(c(a, n1 - a, b, n2 - b), 2), alternative = how)$p.value
    if (p <= .05) total <- total + dbinom(a, n1, p1) * dbinom(b, n2, p2)
  }
  total
}
for (case in list(c(20, 60, 22, 22), c(60, 20, 15, 30), c(10, 50, 25, 13), c(0, 30, 24, 24)))
  for (side in c("two-sided", "one-sided")) {
    how <- if (side == "two-sided") "two.sided" else if (case[1] > case[2]) "greater" else "less"
    keep(test = "fisher", share = case[1], share2 = case[2], n = case[3], n2 = case[4], side = side,
         power = fisher_power(case[1] / 100, case[2] / 100, case[3], case[4], how))
  }
for (case in list(c(60, 75, 164, 164), c(30, 40, 370, 370), c(5, 12, 150, 300)))
  keep(test = "fisher", share = case[1], share2 = case[2], n = case[3], n2 = case[4], side = "two-sided",
       power = power2x2(case[1] / 100, case[2] / 100, case[3], case[4], strict = TRUE)$power)
for (case in list(c(60, 75), c(30, 40), c(5, 12), c(50, 80), c(1, 3))) for (side in c("two-sided", "one-sided")) {
  n <- ceiling(power.prop.test(p1 = case[1] / 100, p2 = case[2] / 100, power = .8,
                               alternative = if (side == "two-sided") "two.sided" else "one.sided")$n)
  keep(test = "z", share = case[1], share2 = case[2], side = side, n = n,
       power = power.prop.test(n = n, p1 = case[1] / 100, p2 = case[2] / 100,
                               alternative = if (side == "two-sided") "two.sided" else "one.sided")$power)
}

# --------------------------------------------------- paired shares, McNemar
for (case in list(c(25, 10, 40), c(5, 30, 35), c(40, 20, 45), c(12, 0, 30))) for (side in c("two-sided", "one-sided")) {
  g <- case[1] / 100; l <- case[2] / 100; n <- case[3]; total <- 0
  for (a in 0:n) for (b in 0:(n - a)) if (a + b > 0) {
    p <- binom.test(a, a + b, alternative = if (side == "two-sided") "two.sided" else if (g > l) "greater" else "less")$p.value
    if (p <= .05) total <- total + dmultinom(c(a, b, n - a - b), prob = c(g, l, 1 - g - l))
  }
  keep(test = "mcnemar", gained = case[1], lost = case[2], n = n, side = side, power = total)
}

# ------------------------------------------------------- widths of intervals
for (n in c(12, 99, 400)) for (level in c(.9, .95, .99)) {
  z <- qnorm(.5 + level / 2)
  keep(test = "width", design = "one_mean", n = n, level = level, sd = 10, width = qt(.5 + level / 2, n - 1) * 10 / sqrt(n))
  a <- 8^2 / n; b <- 14^2 / (2 * n); df <- (a + b)^2 / (a^2 / (n - 1) + b^2 / (2 * n - 1))
  keep(test = "width", design = "two_means", n = n, level = level, sd = 8, sd2 = 14, ratio = 2,
       width = qt(.5 + level / 2, df) * sqrt(a + b))
  keep(test = "width", design = "correlation", n = n, level = level, r = .3,
       width = diff(tanh(atanh(.3) + c(-1, 1) * z / sqrt(n - 3))) / 2)
  # A share whose expected count is whole, so that R's own Wilson interval can be used.
  w <- prop.test(n / 4, n, conf.level = level, correct = FALSE)$conf.int
  keep(test = "width", design = "one_proportion", n = n, level = level, share = 25, width = 100 * diff(w) / 2)
  v <- prop.test(n / 2, n, conf.level = level, correct = FALSE)$conf.int
  low <- sqrt((.25 - w[1])^2 + (v[2] - .5)^2); high <- sqrt((w[2] - .25)^2 + (.5 - v[1])^2)
  keep(test = "width", design = "two_proportions", n = n, level = level, share = 25, share2 = 50, width = 100 * (low + high) / 2)
}
keep(test = "assurance", n = 99, sd = 10, width = 2, level = .95,
     chance = pchisq(98 * (2 * sqrt(99) / (qt(.975, 98) * 10))^2, 98))

versions <- sapply(c("jsonlite", "pwr", "exact2x2"), function(p) as.character(packageVersion(p)))
cat(toJSON(list(made_by = "tests/reference/d55b_reference.R", r = R.version.string, packages = as.list(versions),
                results = out), auto_unbox = TRUE, digits = NA, pretty = TRUE), "\n")
