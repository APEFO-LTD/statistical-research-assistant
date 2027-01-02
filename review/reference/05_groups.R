# One sample against a value, and independent groups. Base R, no package.
source("common.R")
h <- read("handbook_study.csv"); w <- read("sample_workshop.csv"); ties <- read("small_ties.csv"); units <- read("units.csv"); u <- read("unequal.csv"); classes <- read("clustered.csv"); made <- read("constructed_groups.csv")
three <- c("", ":low", ":high"); inverted <- function(f, low, high) uniroot(f, c(low, high), tol = 1e-13, maxiter = 5000)$root

# ---- intervals of effect sizes: every size of the effect with which the observed statistic is not among its extreme 2.5 per cent
from_t <- function(t, df) c(inverted(function(d) pt(t, df, d) - .975, t - 40, t + 40), inverted(function(d) pt(t, df, d) - .025, t - 40, t + 40))
from_f <- function(f, a, b) sapply(c(.975, .025), function(p) if (pf(f, a, b) < p) 0 else inverted(function(l) pf(f, a, b, l) - p, 0, 60 * f * a + 300))
on_logit <- function(p, v) { half <- qnorm(.975) * sqrt(v) / (p * (1 - p)); 2 * plogis(qlogis(p) + c(-1, 1) * half) - 1 }     # of 2p - 1

# ---- one sample: t test; signed ranks with the exact distribution of the observed ranks, ties and all; sign test
one <- function(case, x, mu, method, side = "two.sided", move = 0) { x <- x[!is.na(x)]; n <- length(x); moved <- c("mean", "median", "reference", "median:low", "median:high")
  put <- function(how, v, ...) { v[names(v) %in% moved] <- v[names(v) %in% moved] + move; keep(case, how, v, ...) }; loose <- if (move) 1e-6 else 1e-8
  put("mean, sd, median, IQR", c(n = n, mean = mean(x), sd = sd(x), median = median(x), iqr = IQR(x), reference = mu), relative = loose, absolute = if (move) 1e-6 else 1e-10)
  if (method == "t") { t <- t.test(x, mu = mu, alternative = side); d <- (mean(x) - mu) / sd(x)
    keep(case, "t.test", c(setNames(c(mean(x) - mu, t.test(x, mu = mu)$conf.int - mu), paste0("difference", three)), t = unname(t$statistic), "t:p" = t$p.value, df = n - 1), relative = loose)
    keep(case, "inversion of pt in its non-centrality", setNames(c(d, from_t(d * sqrt(n), n - 1) / sqrt(n)), paste0("d", three)), relative = max(1e-6, loose)); return(invisible()) }
  e <- round(x - mu, 10); e <- e[e != 0]; m <- length(e)
  if (method == "wilcoxon") { s <- signed(e); means <- sort(outer(x, x, "+")[upper.tri(diag(n), TRUE)] / 2); k <- max(1, qsignrank(.025, n))
    keep(case, "exact distribution of the observed ranks", c(w = s$plus, "w:p" = unname(s$p[side]), n_ranked = m, zeros = n - m)); keep(case, "leaving out one value at a time, logit scale", setNames(c(s$r, s$limits), paste0("r", three)))
    keep(case, "median and qsignrank limits of the averages of two values", setNames(c(median(means), means[k], means[length(means) + 1 - k]), paste0("pseudomedian", three))) }
  else { b <- binom.test(sum(e > 0), m); k <- qbinom(.025, n, .5); s <- sort(x)
    keep(case, "binom.test", c(above = sum(e > 0), below = sum(e < 0), equal = n - m, share = 100 * mean(e > 0), "share:low" = 100 * b$conf.int[1], "share:high" = 100 * b$conf.int[2], "share:p" = b$p.value))
    keep(case, "order statistics by qbinom", c("median:low" = s[max(1, k)], "median:high" = s[n + 1 - max(1, k)])) } }
# W+, its p when each rank has either sign with the same chance (the ranks as they are, equal ones too), and the matched-pairs r
signed <- function(e) { r <- rank(abs(e)); plus <- sum(r[e > 0]); d <- 1; for (k in round(2 * r)) d <- (c(d, rep(0, k)) + c(rep(0, k), d)) / 2; at <- round(2 * plus) + 1; low <- sum(d[1:at]); high <- sum(d[at:length(d)])
  share <- plus / sum(r); left <- sapply(seq_along(e), function(i) { q <- rank(abs(e[-i])); sum(q[e[-i] > 0]) / sum(q) }); n <- length(e)
  list(plus = plus, r = 2 * share - 1, limits = if (share > 0 && share < 1) on_logit(share, (n - 1) / n * sum((left - mean(left))^2)) else c(NA, NA), p = c(two.sided = min(1, 2 * min(low, high)), less = low, greater = high)) }
one("ONE-01", w$test_score, 60, "t"); one("ONE-02", h$exam_2, 57.5, "wilcoxon", "greater"); one("ONE-03", ties$before, 3, "wilcoxon"); one("ONE-04", ties$before, 3, "sign")
one("ONE-05", units$y, 50, "t", move = 1e9); one("ONE-06", units$y, 50, "t")

# ---- two groups: Welch's t test with Hedges' g; Mann-Whitney with the rank-biserial correlation
welch <- function(a, b) { t <- t.test(a, b); n <- length(a); m <- length(b); df <- n + m - 2; d <- (mean(a) - mean(b)) / sqrt(((n - 1) * var(a) + (m - 1) * var(b)) / df); f <- sqrt(n * m / (n + m))
  list(t = unname(t$statistic), df = unname(t$parameter), p = t$p.value, difference = mean(a) - mean(b), limits = as.vector(t$conf.int), g = d * (1 - 3 / (4 * (n + m) - 9)), g_limits = from_t(d * f, df) / f) }
ranks <- function(a, b) { exact <- !anyDuplicated(c(a, b)) && min(length(a), length(b)) <= 8; t <- wilcox.test(a, b, exact = exact, correct = TRUE); over <- outer(a, b, function(x, y) (x > y) + (x == y) / 2)
  p <- mean(over); list(U = unname(t$statistic), p = t$p.value, r = 2 * p - 1, limits = if (p > 0 && p < 1) on_logit(p, var(rowMeans(over)) / length(a) + var(colMeans(over)) / length(b)) else c(NA, NA)) }
split_by <- function(y, g) { use <- !is.na(y) & !is.na(g); split(y[use], factor(g[use])) }
two <- function(case, y, g, method, move = 0) { s <- split_by(y, g); loose <- if (move) 1e-6 else 1e-8
  for (k in names(s)) keep(case, "length, mean, sd, median", with_prefix(k, c(n = length(s[[k]]), mean = mean(s[[k]]) + move, sd = sd(s[[k]]), median = median(s[[k]]) + move)), relative = loose)
  if (method == "welch") { t <- welch(s[[1]], s[[2]]); keep(case, "t.test", c(statistic = t$t, df = t$df, p = t$p, setNames(c(t$difference, t$limits), paste0("difference", three))), relative = loose)
    keep(case, "g = J d; limits of d by inversion of pt", setNames(c(t$g, t$g_limits), paste0("effect", three)), relative = max(1e-6, loose)) }
  else { t <- ranks(s[[1]], s[[2]]); keep(case, "wilcox.test: exact without ties and with up to 8 in a group, else normal with corrections", c(statistic = t$U, p = t$p)); keep(case, "r = 2 P(A > B) + P(A = B) - 1; DeLong's variance, logit scale", setNames(c(t$r, t$limits), paste0("effect", three))) } }
two("GRP-01", h$exam_2, h$course_format, "welch"); two("GRP-02", h$exam_2, h$course_format, "mannwhitney"); two("GRP-03", u$y, u$pair, "welch")
two("GRP-04", ties$seconds, ties$group2, "mannwhitney"); two("GRP-05", ties$answer, ties$group2, "mannwhitney"); two("GRP-06", units$y, units$group, "welch", move = 1e9); two("GRP-07", units$y, units$group, "welch"); two("GRP-08", classes$score, classes$method, "welch")

# ---- three and more groups. Dunn (1964) from the mean ranks of all groups, with the correction for ties
dunn <- function(s) { x <- unlist(s, use.names = FALSE); g <- rep(names(s), lengths(s)); r <- tapply(rank(x), factor(g, names(s)), mean); n <- length(x); t <- table(x); v <- n * (n + 1) / 12 - sum(t^3 - t) / (12 * (n - 1))
  pairs <- combn(names(s), 2); d <- r[pairs[1, ]] - r[pairs[2, ]]; z <- d / sqrt(v * (1 / lengths(s)[pairs[1, ]] + 1 / lengths(s)[pairs[2, ]])); p <- 2 * pnorm(-abs(z)); list(names = paste(pairs[1, ], "-", pairs[2, ]), d = d, z = z, p = p, holm = p.adjust(p, "holm"), ranks = r) }
# P(studentized range > q), integrated here: R's own ptukey is right to about 1e-10, which is not enough for a p far below that.
range_tail <- function(q, k, df) { tail <- function(w) sapply(w, function(v) integrate(function(z) k * dnorm(z) * pnorm(z)^(k - 1) * -expm1((k - 1) * log1p(-pnorm(z - v) / pnorm(z))), -8, 40, rel.tol = 1e-11, subdivisions = 5000)$value)
  integrate(function(s) 2 * df * s * dchisq(df * s^2, df) * tail(q * s), sqrt(qchisq(1e-16, df) / df), sqrt(qchisq(1e-16, df, lower.tail = FALSE) / df), rel.tol = 1e-10, subdivisions = 2000)$value }
omnibus <- function(case, y, g, method, relative = 1e-8, far = FALSE) { s <- split_by(y, g); x <- unlist(s, use.names = FALSE); f <- factor(rep(names(s), lengths(s))); n <- length(x); k <- length(s); pairs <- combn(names(s), 2)
  if (method == "kruskal") { t <- kruskal.test(x, f); H <- unname(t$statistic); keep(case, "kruskal.test; (H - k + 1) / (n - k)", c(n = n, statistic = H, df1 = k - 1, effect = max(0, (H - k + 1) / (n - k))))
    if (min(lengths(s)) >= 5) { d <- dunn(s); keep(case, "kruskal.test", c(p = t$p.value)); for (i in seq_along(d$names)) keep(case, "Dunn's z, p.adjust(\"holm\")", with_prefix(d$names[i], c(difference = unname(d$d[i]), statistic = unname(d$z[i]), p_adjusted = unname(d$holm[i])))) }
    else { # every division of the people into groups of these sizes, not a sample of them
      r <- rank(x); H0 <- sum(tapply(r, f, function(v) sum(v)^2 / length(v))); size <- lengths(s); first <- combn(n, size[1]); hit <- all <- 0
      for (i in seq_len(ncol(first))) { rest <- setdiff(seq_len(n), first[, i]); second <- combn(rest, size[2]); a <- colSums(matrix(r[second], size[2])); b <- sum(r[first[, i]]); H1 <- b^2 / size[1] + a^2 / size[2] + (sum(r) - a - b)^2 / size[3]; hit <- hit + sum(H1 >= H0 - 1e-9); all <- all + length(H1) }
      keep(case, "kruskal.test", c(p_asymptotic = t$p.value)); keep(case, paste("all", format(all, big.mark = ","), "divisions into groups"), c(p = hit / all), error = sqrt(hit / all * (1 - hit / all) / 9999)) }
    return(invisible()) }
  a <- anova(lm(x ~ f)); eta <- a[1, 2] / sum(a[, 2]); t <- oneway.test(x ~ f, var.equal = method == "anova"); F <- unname(t$statistic)
  keep(case, "oneway.test; the share of the sum of squares between the groups", c(n = n, statistic = F, df1 = k - 1, df2 = unname(t$parameter[2]), p = t$p.value, effect = eta), relative = relative)
  if (method == "anova") { l <- from_f(F, k - 1, n - k); keep(case, "lambda / (lambda + n), lambda by inversion of pf", c("effect:low" = l[1] / (l[1] + n), "effect:high" = l[2] / (l[2] + n)), relative = max(1e-6, relative))
    q <- TukeyHSD(aov(x ~ f))$f; for (i in seq_len(ncol(pairs))) { name <- paste(pairs[1, i], "-", pairs[2, i]); row <- q[paste(pairs[2, i], pairs[1, i], sep = "-"), ]
      keep(case, "TukeyHSD(aov())", with_prefix(name, c(difference = -row[["diff"]], low = -row[["upr"]], high = -row[["lwr"]])), relative = 1e-5, absolute = 1e-6)
      if (!far) keep(case, "TukeyHSD(aov())", with_prefix(name, c(p_adjusted = row[["p adj"]])), relative = 1e-5)
      else { m <- lengths(s)[pairs[, i]]; keep(case, "the studentized range integrated (range_tail)", with_prefix(name, c(p_adjusted = range_tail(abs(row[["diff"]]) / sqrt(a[2, 3] * sum(1 / m) / 2), k, n - k))), relative = max(1e-6, 100 * relative), p_absolute = 1e-13) } } }          # the program has no digits left below that; it shows < .001
  else for (i in seq_len(ncol(pairs))) { a <- s[[pairs[1, i]]]; b <- s[[pairs[2, i]]]; v <- var(a) / length(a); o <- var(b) / length(b); df <- (v + o)^2 / (v^2 / (length(a) - 1) + o^2 / (length(b) - 1)); d <- mean(a) - mean(b); half <- qtukey(.95, k, df) * sqrt((v + o) / 2)
    keep(case, "Games-Howell: ptukey and qtukey with Welch's df", with_prefix(paste(pairs[1, i], "-", pairs[2, i]), c(difference = d, low = d - half, high = d + half, p_adjusted = ptukey(abs(d) / sqrt((v + o) / 2), k, df, lower.tail = FALSE))), relative = 1e-5, absolute = 1e-6) } }
omnibus("OMN-01", h$exam_2, h$faculty, "welch"); omnibus("OMN-02", h$exam_2, h$faculty, "anova"); omnibus("OMN-03", h$exam_2, h$faculty, "kruskal")
omnibus("OMN-04", u$y, u$group, "welch"); omnibus("OMN-05", u$y, u$group, "anova"); omnibus("OMN-06", ties$answer, ties$group3, "kruskal")
stopifnot(all.equal(oneway.test(plain ~ group, made, var.equal = TRUE)$statistic[["F"]], 47.5))          # as constructed: F = 47.5, eta squared = 2 / 3
for (case in c("OMN-07", "OMN-08", "OMN-09")) omnibus(case, made$plain, made$group, "anova", relative = if (case == "OMN-09") 1e-5 else 1e-7, far = TRUE)          # a shift changes nothing

# ---- one grouping with several outcomes
batch <- function(case, outcomes, adjust, all_pairs = FALSE) { found <- lapply(outcomes, function(y) { x <- unlist(y, use.names = FALSE); t <- kruskal.test(x, factor(rep(names(y), lengths(y)))); list(H = unname(t$statistic), p = t$p.value, n = length(x), k = length(y)) })
  p <- sapply(found, `[[`, "p"); after <- p.adjust(p, adjust)
  for (o in names(outcomes)) { f <- found[[o]]; keep(case, "kruskal.test, p.adjust", with_prefix(o, c(H = f$H, df = f$k - 1, p = f$p, p_adjusted = unname(after[o]), eta2 = max(0, (f$H - f$k + 1) / (f$n - f$k)), epsilon2 = f$H / (f$n - 1)))); d <- dunn(outcomes[[o]])
    for (g in names(outcomes[[o]])) keep(case, "median, mean rank", with_prefix(paste0(o, ":", g), c(median = median(outcomes[[o]][[g]]), mean_rank = d$ranks[[g]])))
    for (i in seq_along(d$names)) keep(case, "Dunn's z, p.adjust(\"holm\")", with_prefix(paste0(o, ":", d$names[i]), c(mean_rank_difference = unname(d$d[i]), z = unname(d$z[i]), p_raw = unname(d$p[i]), p_adjusted = unname(d$holm[i])))) } }
by <- function(d, names, g) sapply(names, function(v) split_by(d[[v]], d[[g]]), simplify = FALSE); exams <- c("exam_1", "exam_2", "study_hours")
permuted <- function(case, outcomes) for (o in names(outcomes)) { y <- outcomes[[o]]; r <- rank(unlist(y, use.names = FALSE)); f <- rep(seq_along(y), lengths(y)); size <- lengths(y); H <- function(g) sum(rowsum(r, g)^2 / size); seen <- H(f); p <- mean(replicate(20000, H(sample(f))) >= seen - 1e-9)
  keep(case, "20,000 random divisions into groups", with_prefix(o, c(p_permutation = (20000 * p + 1) / 20001)), error = sqrt(max(p, 1e-4) * (1 - p) * (1 / 9999 + 1 / 20000))) }
set.seed(505); permuted("BGR-01", by(h, exams, "faculty")); permuted("BGR-04", by(u, c("y", "skewed"), "group"))
batch("BGR-01", by(h, exams, "faculty"), "holm"); batch("BGR-04", by(u, c("y", "skewed"), "group"), "none")
batch_two <- function(case, outcomes, adjust, method) { found <- lapply(outcomes, function(s) if (method == "welch") welch(s[[1]], s[[2]]) else ranks(s[[1]], s[[2]])); after <- p.adjust(sapply(found, `[[`, "p"), adjust)
  for (o in names(outcomes)) { f <- found[[o]]; keep(case, "as for two groups, p.adjust", with_prefix(o, if (method == "welch") c(statistic = f$t, df = f$df, p = f$p, p_adjusted = unname(after[o]), effect = f$g, effect_low = f$g_limits[1], effect_high = f$g_limits[2], difference = f$difference, low = f$limits[1], high = f$limits[2])
    else c(statistic = f$U, p = f$p, p_adjusted = unname(after[o]), effect = f$r, effect_low = f$limits[1], effect_high = f$limits[2])), relative = 1e-6) } }
batch_two("BGR-02", by(h, exams, "course_format"), "BH", "ranks"); batch_two("BGR-03", by(h, exams, "course_format"), "bonferroni", "welch")
write_kept("results_05_groups.csv")
