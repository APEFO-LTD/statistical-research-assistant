# Descriptive statistics, and the tests that describe a distribution. R alone, no package.
source("common.R")

# ---- the formulas: quantiles of type 7, G1 and G2 as Joanes and Gill (1998) name them
describe <- function(x) {
  missing <- sum(is.na(x)); x <- x[!is.na(x)]; n <- length(x); d <- x - mean(x); q <- quantile(x, c(.05, .10, .25, .5, .75, .90, .95), names = FALSE)
  g1 <- mean(d^3) / mean(d^2)^1.5; g2 <- mean(d^4) / mean(d^2)^2 - 3
  c(n = n, missing = missing, mean = mean(x), sd = sd(x), se_mean = sd(x) / sqrt(n), median = q[4], q1 = q[3], q3 = q[5], iqr = q[5] - q[3],
    min = min(x), max = max(x), p5 = q[1], p10 = q[2], p90 = q[6], p95 = q[7],
    skewness = if (n > 2) g1 * sqrt(n * (n - 1)) / (n - 2) else NA, kurtosis = if (n > 3) (n - 1) / ((n - 2) * (n - 3)) * ((n + 1) * g2 + 6) else NA)
}
h <- read("handbook_study.csv"); ties <- read("small_ties.csv"); unequal <- read("unequal.csv"); units <- read("units.csv")
missing <- read("missing.csv"); counts <- read("counts.csv"); workshop <- read("sample_workshop.csv")
how <- "mean, sd, quantile(type = 7), G1 and G2 by formula"
keep("DES-01", how, describe(h$exam_2)); keep("DES-03", how, describe(unequal$typed))

frequencies <- function(case, x) { there <- x[!is.na(x)]; t <- table(there); n <- length(there); keep(case, "table", c(n = n, missing = sum(is.na(x)), categories = length(t), mode_count = max(t)))
  for (k in names(t)) { keep(case, "table", setNames(t[[k]], paste0("category ", k, ":n"))); keep(case, "table; the program shows one decimal", setNames(100 * t[[k]] / n, paste0("category ", k, ":percent")), absolute = .05000001) } }
frequencies("DES-02", ties$answer); frequencies("DES-07", counts$site); frequencies("DES-08", workshop$ready_before)

# ---- where a computer runs out of digits the answer is known without it
even <- describe(read("constructed_mean.csv")$even); known <- c(mean = 10000000.2, sd = 0.1)      # by construction, for any number of pairs
keep("DES-04", "known by construction", known, relative = 1e-7)
keep("DES-04", how, even[setdiff(names(even), c("mean", "sd", "skewness", "kurtosis"))], relative = 1e-7)
keep("DES-04", "known by construction", c(skewness = 0), absolute = 1e-5)
keep("DES-04", "known by construction", c(kurtosis = { n <- 1001; g2 <- n * (n - 1) / (n - 1)^2 - 3; (n - 1) / ((n - 2) * (n - 3)) * ((n + 1) * g2 + 6) }), absolute = 1e-5)
plain <- describe(units$y); shift <- c("mean", "median", "q1", "q3", "min", "max", "p5", "p10", "p90", "p95")
moved <- plain; moved[shift] <- moved[shift] + 1e9          # adding a number moves the places and leaves the spread alone
keep("DES-05", "the values of y, moved by 1,000,000,000", moved, relative = 1e-7, absolute = 1e-6)
scaled <- plain; there <- !names(plain) %in% c("n", "missing", "skewness", "kurtosis"); scaled[there] <- plain[there] * 1e-9
keep("DES-06", "the values of y, in units 1,000,000,000 times larger", scaled, absolute = 1e-20)
several <- c("n", "missing", "mean", "sd", "median", "q1", "q3", "min", "max")
for (v in c("x", "y", "z", "first_half")) keep("DMA-01", how, with_prefix(v, describe(missing[[v]])[several]))

# ---- distributions: Shapiro-Wilk on the values, or on what is left after the group means;
# ---- Levene's test with the medians (Brown and Forsythe, 1974) as an analysis of variance
explore <- function(y, g = NULL) {
  use <- !is.na(y) & (if (is.null(g)) TRUE else !is.na(g)); y <- y[use]
  if (is.null(g)) { s <- shapiro.test(y); return(c(n = length(y), W = unname(s$statistic), "W:p" = s$p.value)) }
  g <- factor(g[use]); s <- shapiro.test(y - ave(y, g)); a <- anova(lm(abs(y - ave(y, g, FUN = median)) ~ g))
  c(n = length(y), W = unname(s$statistic), "W:p" = s$p.value, levene = a[1, "F value"], "levene:p" = a[1, "Pr(>F)"])
}
how <- "shapiro.test; anova of the distances from the group medians"
keep("EXP-01", how, explore(h$exam_2, h$faculty), relative = 1e-6); keep("EXP-02", how, explore(unequal$y, unequal$group), relative = 1e-6)
keep("EXP-03", "shapiro.test", explore(unequal$skewed), relative = 1e-6); keep("EXP-04", how, explore(ties$seconds, ties$group2), relative = 1e-6)
write_kept("results_01_description.csv")
