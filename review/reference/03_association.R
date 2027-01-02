# Correlations. Base R, no package.
source("common.R")
h <- read("handbook_study.csv"); ties <- read("small_ties.csv"); m <- read("missing.csv"); units <- read("units.csv"); near <- read("collinear.csv"); u <- read("unequal.csv")
pairwise <- function(d, x, y) na.omit(data.frame(x = d[[x]], y = d[[y]]))

# ---- Pearson's r with Fisher's interval (cor.test); p of Spearman's rho by permutation
pearson <- function(d, x, y) { p <- pairwise(d, x, y); t <- cor.test(p$x, p$y); c(n = nrow(p), r = unname(t$estimate), "r:low" = t$conf.int[1], "r:high" = t$conf.int[2], p = t$p.value) }
keep("COR-01", "cor.test", pearson(h, "study_hours", "exam_2")); keep("COR-03", "cor.test", pearson(m, "x", "y"))
keep("COR-04", "cor.test of x and y before the shift", pearson(units, "x", "y"), relative = 1e-7)
keep("COR-06", "cor.test", pearson(u, "y", "typed")); keep("COR-07", "cor.test", pearson(near, "x", "almost"), absolute = 1e-13)
# All orders of the values are equally likely when nothing is associated. The program draws 1,999 of them, here are
# 20,000 others; p is twice the smaller tail, the observed order counted in each.
by_order <- function(case, d, x, y) { p <- pairwise(d, x, y); a <- rank(p$x); b <- rank(p$y); r <- cor(a, b); drawn <- replicate(20000, cor(sample(a), b))
  tail <- min(1 + sum(drawn >= r - 1e-12), 1 + sum(drawn <= r + 1e-12)) / 20001
  keep(case, "cor(method = \"spearman\")", c(n = nrow(p), r = cor(p$x, p$y, method = "spearman")))
  keep(case, "20,000 random orders", c(p = min(1, 2 * tail)), error = 2 * sqrt(tail * (1 - tail) * (1 / 1999 + 1 / 20000))) }
set.seed(303); by_order("COR-02", h, "stress_1", "exam_2"); by_order("COR-05", ties, "before", "after")

# ---- tables of correlations: each pair with its own people, or only people with every value
matrix_of <- function(case, d, names, method) for (i in 2:length(names)) for (j in 1:(i - 1)) { p <- pairwise(d, names[j], names[i])
  keep(case, "cor on the complete pairs", setNames(c(cor(p$x, p$y, method = method), nrow(p)), paste0(names[j], "~", names[i], c("", ":n")))) }
matrix_of("MAT-01", h, c("study_hours", "sleep_hours", "exam_1", "exam_2"), "pearson"); matrix_of("MAT-02", m, c("x", "y", "z"), "spearman")
# Spearman's p by the t distribution with n - 2 degrees of freedom; its interval by a percentile bootstrap of pairs.
by_t <- function(r, n) 2 * pt(-abs(r) * sqrt((n - 2) / (1 - r^2)), n - 2)
limits <- function(p, statistic, program = 2000, draws = 10000) { drawn <- replicate(draws, { k <- sample(nrow(p), replace = TRUE); statistic(p$x[k], p$y[k]) }); drawn <- drawn[is.finite(drawn)]
  two <- function(v) quantile(v, c(.025, .975), names = FALSE); list(at = two(drawn), error = apply(replicate(300, two(sample(drawn, program, TRUE))), 1, sd) * sqrt(1 + program / draws)) }
rho <- function(x, y) if (min(x) == max(x) || min(y) == max(y)) NA else cor(rank(x), rank(y))
table_of <- function(case, d, names, method, adjust, listwise = FALSE) {
  if (listwise) d <- na.omit(d[names]); pairs <- combn(names, 2); p <- numeric()
  for (k in seq_len(ncol(pairs))) { name <- paste(pairs[, k], collapse = "~"); two <- pairwise(d, pairs[1, k], pairs[2, k])
    if (method == "pearson") { t <- cor.test(two$x, two$y); p[name] <- t$p.value; keep(case, "cor.test", setNames(c(t$estimate, t$conf.int), paste0(name, c("", ":low", ":high")))) }
    else { r <- rho(two$x, two$y); p[name] <- by_t(r, nrow(two)); keep(case, "cor of ranks", setNames(r, name)); l <- limits(two, rho); keep(case, "percentile bootstrap, 10,000 samples of its own", setNames(l$at, paste0(name, c(":low", ":high"))), error = l$error) } }
  keep(case, if (method == "pearson") "cor.test" else "t with n - 2 df", setNames(p, paste0(names(p), ":p_unadjusted"))); keep(case, "p.adjust", setNames(p.adjust(p, adjust), paste0(names(p), ":p")))
  for (v in names) { x <- d[[v]][!is.na(d[[v]])]; keep(case, "length, mean, sd", with_prefix(v, c(n = length(x), mean = mean(x), sd = sd(x)))) } }
table_of("CTB-01", m, c("x", "y", "z"), "pearson", "holm"); table_of("CTB-02", m, c("x", "y", "z"), "pearson", "BH", listwise = TRUE)
set.seed(304); table_of("CTB-03", h, c("stress_1", "study_hours", "exam_1", "exam_2"), "spearman", "bonferroni")

# ---- partial correlation: what two regressions on the controls leave over; Spearman's is that of the ranks
rest_r <- function(d) { z <- as.matrix(d[-(1:2)]); cor(resid(lm(d[[1]] ~ z)), resid(lm(d[[2]] ~ z))) }
ranked <- function(d) { d[] <- lapply(d, rank); d }
share <- function(v, z) 100 * summary(lm(v ~ as.matrix(z)))$r.squared          # per cent of v that the controls explain
partial <- function(case, d, x, ys, controls, method, adjust = "holm") { p <- numeric(); spearman <- method == "spearman"
  for (y in ys) { name <- paste0(x, "~", y); rows <- na.omit(d[c(x, y, controls)]); use <- if (spearman) ranked(rows) else rows; n <- nrow(use); k <- length(controls); df <- n - 2 - k
    r <- rest_r(use); p[name] <- 2 * pt(-abs(r) * sqrt(df / (1 - r^2)), df)
    keep(case, "cor of the residuals of lm; t with n - 2 - k df", setNames(c(r, p[name], cor(use[[1]], use[[2]]), n, df, share(use[[2]], use[controls])), c(name, paste0(name, ":p"), paste0(c("zero:", "n:", "df:", "share:"), name))), relative = 1e-7)
    if (spearman) { drawn <- replicate(4000, rest_r(ranked(rows[sample(n, replace = TRUE), ]))); two <- function(v) quantile(v, c(.025, .975), names = FALSE)
      keep(case, "percentile bootstrap of rows, 4,000 samples of its own", setNames(two(drawn), paste0(name, c(":low", ":high"))), error = apply(replicate(300, two(sample(drawn, 2000, TRUE))), 1, sd) * sqrt(1.5)) }
    else keep(case, "Fisher's z with n - k - 3", setNames(tanh(atanh(r) + c(-1, 1) * qnorm(.975) / sqrt(n - k - 3)), paste0(name, c(":low", ":high"))), relative = 1e-7) }
  if (length(ys) > 1) keep(case, "p.adjust", c(setNames(p, paste0(names(p), ":p_unadjusted")), setNames(p.adjust(p, adjust), paste0(names(p), ":p_adjusted"))), relative = 1e-7)
  use <- na.omit(d[c(x, controls)]); if (spearman) use <- ranked(use); keep(case, "R squared of lm, per cent", c("share:x" = share(use[[x]], use[controls])), relative = 1e-7) }
partial("PAR-01", h, "exam_1", c("exam_2", "study_hours"), c("sleep_hours", "age"), "pearson"); partial("PAR-03", near, "x", "y", "near", "pearson")
set.seed(306); partial("PAR-02", h, "stress_1", "exam_2", "study_hours", "spearman")

# ---- one variable with several others
several <- function(case, d, x, ys, method, adjust) { p <- numeric()
  for (y in ys) { two <- pairwise(d, x, y); n <- nrow(two)
    if (method == "pearson") { t <- cor.test(two$x, two$y); p[y] <- t$p.value; keep(case, "cor.test", with_prefix(y, c(n = n, r = unname(t$estimate), low = t$conf.int[1], high = t$conf.int[2], p = t$p.value))) }
    else { f <- if (method == "spearman") rho else function(a, b) if (min(a) == max(a) || min(b) == max(b)) NA else cor(a, b, method = "kendall"); r <- f(two$x, two$y)
      p[y] <- if (method == "spearman") by_t(r, n) else cor.test(two$x, two$y, method = "kendall", exact = FALSE)$p.value
      keep(case, if (method == "spearman") "cor of ranks; t with n - 2 df" else "cor.test(method = \"kendall\", exact = FALSE)", with_prefix(y, c(n = n, r = r, p = unname(p[y]))))
      l <- limits(two, f); keep(case, "percentile bootstrap, 10,000 samples of its own", with_prefix(y, c(low = l$at[1], high = l$at[2])), error = l$error) } }
  keep(case, "p.adjust", setNames(p.adjust(p, adjust), paste0(ys, ":p_adjusted"))) }
several("BCO-01", h, "study_hours", c("exam_1", "exam_2", "sleep_hours"), "pearson", "holm")
set.seed(305); several("BCO-02", h, "stress_1", c("exam_1", "exam_2", "engagement_1"), "spearman", "BH"); several("BCO-03", ties, "seconds", c("before", "after", "answer"), "kendall", "bonferroni")
write_kept("results_03_association.csv")
