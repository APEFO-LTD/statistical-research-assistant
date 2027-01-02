# The same people measured two or more times. Base R, no package.
source("common.R")
h <- read("handbook_study.csv"); ties <- read("small_ties.csv"); r <- read("sample_repeated.csv"); three <- c("", ":low", ":high")
inverted <- function(f, low, high) uniroot(f, c(low, high), tol = 1e-13, maxiter = 5000)$root
from_t <- function(t, df) c(inverted(function(d) pt(t, df, d) - .975, t - 40, t + 40), inverted(function(d) pt(t, df, d) - .025, t - 40, t + 40))
on_logit <- function(p, v) { half <- qnorm(.975) * sqrt(v) / (p * (1 - p)); 2 * plogis(qlogis(p) + c(-1, 1) * half) - 1 }

# Wilcoxon's signed ranks, zeros left out. Exact with up to 50 changes without ties and zeros, and for up to 13 people
# with them; the normal distribution with the correction for ties otherwise (the rule of SciPy, which the program uses).
signed <- function(d) { d <- round(d, 10); e <- d[d != 0]; q <- rank(abs(e)); plus <- sum(q[e > 0]); n <- length(e); clean <- n == length(d) && !anyDuplicated(abs(e))
  p <- if ((clean && length(d) <= 50) || length(d) <= 13) { s <- 1; for (k in round(2 * q)) s <- (c(s, rep(0, k)) + c(rep(0, k), s)) / 2; at <- round(2 * plus) + 1; min(1, 2 * min(sum(s[1:at]), sum(s[at:length(s)]))) } else wilcox.test(e, exact = FALSE, correct = FALSE)$p.value
  share <- plus / sum(q); left <- sapply(seq_along(e), function(i) { v <- rank(abs(e[-i])); sum(v[e[-i] > 0]) / sum(v) })
  list(W = min(plus, sum(q) - plus), p = p, r = 2 * share - 1, limits = on_logit(share, (n - 1) / n * sum((left - mean(left))^2))) }
paired <- function(case, before, after, method) { use <- !is.na(before) & !is.na(after); b <- before[use]; a <- after[use]; d <- a - b; n <- length(d)
  keep(case, "mean, sd, median", c(n = n, unchanged = sum(round(d, 10) == 0), "before:mean" = mean(b), "after:mean" = mean(a), "before:sd" = sd(b), "after:sd" = sd(a), "before:median" = median(b), "after:median" = median(a), change = mean(d), "change:median" = median(d)))
  if (method == "t") { t <- t.test(a, b, paired = TRUE); z <- mean(d) / sd(d); keep(case, "t.test(paired = TRUE)", c("change:low" = t$conf.int[1], "change:high" = t$conf.int[2], statistic = unname(t$statistic), df = n - 1, p = t$p.value))
    keep(case, "mean / sd of the changes; limits by inversion of pt", setNames(c(z, from_t(z * sqrt(n), n - 1) / sqrt(n)), paste0("effect", three)), relative = 1e-6) }
  else { s <- signed(d); keep(case, "signed ranks", c(statistic = s$W, p = s$p)); keep(case, "leaving out one pair at a time, logit scale", setNames(c(s$r, s$limits), paste0("effect", three))) } }
paired("PAI-01", h$exam_1, h$exam_2, "t"); paired("PAI-02", h$exam_1, h$exam_2, "wilcoxon"); paired("PAI-03", ties$before, ties$after, "wilcoxon")

repeated <- function(case, d, method) { x <- as.matrix(na.omit(d)); n <- nrow(x); k <- ncol(x); pairs <- combn(colnames(x), 2)
  if (method == "anova") { captured <- capture.output(t <- anova(lm(x ~ 1), X = ~1, test = "Spherical")); F <- t[1, "F"]; e <- as.numeric(sub(".*epsilon: *", "", grep("Greenhouse-Geisser epsilon", attr(t, "heading"), value = TRUE)))
    s <- cov(x); m <- diag(k) - 1 / k; s <- m %*% s %*% m; e <- sum(diag(s))^2 / ((k - 1) * sum(s^2))                     # the epsilon with all its digits (the heading rounds it)
    keep(case, "anova(lm(x ~ 1), X = ~1, test = \"Spherical\")", c(n = n, statistic = F, df1 = k - 1, df2 = (n - 1) * (k - 1), p_uncorrected = t[1, "Pr(>F)"], p = pf(F, e * (k - 1), e * (n - 1) * (k - 1), lower.tail = FALSE), epsilon = e, effect = F / (F + n - 1)))
    stopifnot(all.equal(t[1, "G-G Pr"], pf(F, e * (k - 1), e * (n - 1) * (k - 1), lower.tail = FALSE), tolerance = 1e-6)) }
  else { t <- friedman.test(x); keep(case, "friedman.test; chi-square / (n (k - 1))", c(n = n, statistic = unname(t$statistic), df1 = k - 1, p = t$p.value, p_uncorrected = t$p.value, effect = unname(t$statistic) / (n * (k - 1)))) }
  each <- lapply(seq_len(ncol(pairs)), function(i) { d <- x[, pairs[2, i]] - x[, pairs[1, i]]; if (method == "anova") { t <- t.test(d); c(difference = mean(d), statistic = unname(t$statistic), p = t$p.value, effect = mean(d) / sd(d)) } else { s <- signed(d); c(difference = median(d), statistic = s$W, p = s$p, effect = s$r) } })
  holm <- p.adjust(sapply(each, `[[`, "p"), "holm"); for (i in seq_along(each)) keep(case, if (method == "anova") "t.test of the differences, p.adjust(\"holm\")" else "signed ranks, p.adjust(\"holm\")", with_prefix(paste(pairs[1, i], "-", pairs[2, i]), c(each[[i]], p_adjusted = holm[i]))) }
times <- paste0("stress_", c("before", "mid", "after")); repeated("REP-01", r[times], "anova"); repeated("REP-02", r[times], "friedman"); repeated("REP-03", ties[paste0("week", 1:3)], "friedman")
write_kept("results_06_repeated.csv")
