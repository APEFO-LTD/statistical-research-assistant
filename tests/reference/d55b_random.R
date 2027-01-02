# The other half of tools/compare_plans_with_r.py: the power of the planned
# samples, calculated in R. Exact tests are counted out over every possible
# sample with R's own test; the largest ones are left out, because that takes long.

suppressMessages({ library(jsonlite); library(pwr) })
plans <- fromJSON("plans.json", simplifyVector = FALSE); worst <- list(); bad <- 0; count <- 0
tails <- function(two, a, df, ncp) if (two) { q <- qt(1 - a / 2, df); pt(q, df, ncp, lower.tail = FALSE) + pt(-q, df, ncp) } else pt(qt(1 - a, df), df, ncp, lower.tail = FALSE)
side <- function(two, up) if (two) "two.sided" else if (up) "greater" else "less"
power <- list(
  one_mean = function(p, v, two, n) power.t.test(n = n, delta = abs(v$d), sd = 1, sig.level = p$alpha, type = "one.sample", alternative = if (two) "two.sided" else "one.sided", strict = TRUE)$power,
  two_means = function(p, v, two, n) { m <- p$sizes[[2]]; df <- (1 / n + 1 / m)^2 / (1 / (n^2 * (n - 1)) + 1 / (m^2 * (m - 1))); tails(two, p$alpha, df, abs(v$d) / sqrt(1 / n + 1 / m)) },
  anova = function(p, v, two, n) pwr.anova.test(k = p$groups, n = n, f = v$f, sig.level = p$alpha)$power,
  # From end to end of the density: over 0 to infinity integrate() can miss a narrow peak.
  correlation = function(p, v, two, n) { r <- abs(v$r); ends <- c(qchisq(1e-17, n - 1), qchisq(1e-17, n - 1, lower.tail = FALSE))
    integrate(function(u) tails(two, p$alpha, n - 2, r / sqrt(1 - r^2) * sqrt(u)) * dchisq(u, n - 1), ends[1], ends[2], rel.tol = 1e-11, subdivisions = 2000)$value },
  one_proportion = function(p, v, two, n) { known <- v$reference / 100; true <- v$share / 100; k <- 0:n
    found <- sapply(k, function(x) binom.test(x, n, known, alternative = side(two, true > known))$p.value <= p$alpha); sum(dbinom(k, n, true)[found]) },
  two_proportions = function(p, v, two, n) { if (p$test == "z" || n > 90) return(NA); a <- v$share / 100; b <- v$share2 / 100; m <- p$sizes[[2]]; s <- 0
    for (x in 0:n) for (y in 0:m) { w <- dbinom(x, n, a) * dbinom(y, m, b); if (w > 1e-13 && fisher.test(matrix(c(x, n - x, y, m - y), 2), alternative = side(two, a > b))$p.value <= p$alpha) s <- s + w }; s },
  paired_proportions = function(p, v, two, n) { if (n > 400) return(NA); g <- v$gained / 100; l <- v$lost / 100; s <- 0
    for (k in 1:n) { x <- 0:k; found <- sapply(x, function(i) binom.test(i, k, .5, alternative = side(two, g > l))$p.value <= p$alpha); s <- s + dbinom(k, n, g + l) * sum(dbinom(x, k, g / (g + l))[found]) }; s })
power$paired_means <- power$one_mean
for (p in plans) {
  r <- power[[p$design]](p, p$values, p$side == "two-sided", p$sizes[[1]]); if (is.na(r)) next
  gap <- abs(r - p$power); count <- count + 1; worst[[p$design]] <- max(gap, worst[[p$design]])
  if (gap > 1e-6) { bad <- bad + 1; if (bad < 8) cat(p$design, toJSON(p$values, auto_unbox = TRUE), p$side, "n", p$sizes[[1]], "program", p$power, "R", r, "\n") }
}
cat(count, "powers compared,", bad, "beyond 1e-6\n"); print(signif(unlist(worst), 2)); quit(status = bad > 0)
