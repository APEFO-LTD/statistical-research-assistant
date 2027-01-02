# The other half of tools/compare_essentials_with_r.py --effects: the intervals of
# effect sizes on random data. The limits come from uniroot() on pt, pf and pchisq
# with their non-centrality, the rank-biserial r of two groups from the package
# nparcomp (logit), that of pairs from leaving out one difference after another.
# R_REFERENCE_LIB can name a folder with the package.

if (nzchar(Sys.getenv("R_REFERENCE_LIB"))) .libPaths(c(.libPaths(), Sys.getenv("R_REFERENCE_LIB")))
suppressMessages(library(jsonlite)); ranks <- suppressWarnings(suppressMessages(requireNamespace("nparcomp", quietly = TRUE)))
turned <- function(share, ends) uniroot(share, ends, tol = 1e-12)$root
t_limits <- function(t, df) { ends <- c(min(-5, t - 10), min(37.5, max(5, 2 * t + 10))); sapply(c(.975, .025), function(w) turned(function(nc) pt(t, df, nc) - w, ends)) }
limits <- function(p, x, top) sapply(c(.975, .025), function(w) if (p(x, 0) < w) 0 else turned(function(nc) p(x, nc) - w, c(0, top)))
none <- function(effect) c(effect, NA, NA)
calculated <- list(
  welch = function(one) { a <- unlist(one$a); b <- unlist(one$b); n <- length(a) + length(b); k <- sqrt(length(a) * length(b) / n)
    t <- unname(t.test(a, b, var.equal = TRUE)$statistic); if (abs(t) > 30) return(NULL); c(t / k * (1 - 3 / (4 * n - 9)), t_limits(t, n - 2) / k) },
  mannwhitney = function(one) { if (!ranks) return(NULL); a <- unlist(one$a); b <- unlist(one$b)
    r <- 2 * unname(wilcox.test(a, b)$statistic) / (length(a) * length(b)) - 1; if (abs(r) == 1) return(none(r))
    d <- data.frame(value = c(b, a), group = factor(rep(c("1", "2"), c(length(b), length(a)))))
    invisible(capture.output(l <- nparcomp::npar.t.test(value ~ group, d, method = "logit", info = FALSE, rounds = 12)$Analysis)); c(r, 2 * l$Lower - 1, 2 * l$Upper - 1) },
  paired_t = function(one) { d <- unlist(one$b) - unlist(one$a); t <- unname(t.test(d)$statistic); if (abs(t) > 30) return(NULL); c(t, t_limits(t, length(d) - 1)) / sqrt(length(d)) },
  wilcoxon = function(one) { d <- round(unlist(one$b) - unlist(one$a), 10); d <- d[d != 0]; n <- length(d); r <- rank(abs(d)); share <- sum(r[d > 0]) / sum(r)
    if (share %in% 0:1) return(none(2 * share - 1))
    without <- sapply(seq_len(n), function(i) { sums <- outer(d[-i], d[-i], "+"); above <- (sums > 0) + (sums == 0) / 2; sum(above[upper.tri(above, diag = TRUE)]) / (n * (n - 1) / 2) })
    half <- qnorm(.975) * sqrt((n - 1) / n * sum((without - mean(without))^2)) / (share * (1 - share)); c(2 * share - 1, 2 * plogis(qlogis(share) + c(-half, half)) - 1) },
  anova = function(one) { a <- summary(aov(unlist(one$a) ~ factor(unlist(one$b))))[[1]]; f <- a$`F value`[1]; n <- length(one$a)
    l <- limits(function(x, nc) if (nc) pf(x, a$Df[1], a$Df[2], nc) else pf(x, a$Df[1], a$Df[2]), f, 40 * f * a$Df[1] + 200); e <- a$`Sum Sq`[1] / sum(a$`Sum Sq`); if (l[2] == 0) none(e) else c(e, l / (l + n)) },
  chi2 = function(one) { t <- table(unlist(one$a), unlist(one$b)); g <- chisq.test(t, correct = FALSE); x <- unname(g$statistic); k <- sum(t) * (min(dim(t)) - 1)
    l <- limits(function(x, nc) if (nc) pchisq(x, g$parameter, nc) else pchisq(x, g$parameter), x, 10 * x + 100); if (l[2] == 0) none(sqrt(x / k)) else pmin(1, sqrt(c(x, l) / k)) })
worst <- list(); bad <- 0; count <- 0
for (one in fromJSON("effects.json", simplifyVector = FALSE)) {
  r <- suppressWarnings(calculated[[one$kind]](one)); if (is.null(r)) next
  p <- c(one$effect, if (is.null(one$low)) c(NA, NA) else c(one$low, one$high)); count <- count + 1
  gap <- if (any(is.na(r) != is.na(p))) Inf else max(abs(r - p), na.rm = TRUE); worst[[one$kind]] <- max(gap, worst[[one$kind]])
  if (gap > 1e-6) { bad <- bad + 1; if (bad < 8) cat(one$kind, "program", p, "R", r, "\n") }
}
cat(count, "intervals of effect sizes compared,", bad, "beyond 1e-6\n"); print(signif(unlist(worst), 2)); if (!ranks) cat("nparcomp is not installed: the rank-biserial r of two groups was left out\n"); quit(status = as.integer(bad > 0))
