# Counts and shares. Base R, no package. Shares are per cent, as the program gives them.
source("common.R")
w <- read("sample_workshop.csv"); counts <- read("counts.csv"); h <- read("handbook_study.csv"); students <- read("sample_students.csv")
z95 <- qnorm(.975); inverted <- function(f, low, high) uniroot(f, c(low, high), tol = 1e-14, maxiter = 5000)$root
wilson <- function(x, n) { l <- prop.test(x, n, correct = FALSE)$conf.int; c(if (x == 0) 0 else l[1], if (x == n) 1 else l[2]) }       # prop.test gives Wilson's (1927) interval
share <- function(x, n) { l <- suppressWarnings(wilson(x, n)); 100 * c(x / n, l) }
three <- c("", ":low", ":high"); quiet <- suppressWarnings

# ---- a table of two variables; the interval of V from the non-central chi-square distribution (Steiger, 2004)
beyond <- function(x, df, wanted) if (pchisq(x, df) < wanted) 0 else inverted(function(l) pchisq(x, df, l) - wanted, 0, 10 * x + 100)
independence <- function(case, a, b) { t <- table(a, b); g <- quiet(chisq.test(t, correct = FALSE)); x <- unname(g$statistic); df <- unname(g$parameter); k <- sum(t) * (min(dim(t)) - 1)
  keep(case, "chisq.test(correct = FALSE)", c(n = sum(t), chi2 = x, df = df, p = g$p.value, V = sqrt(x / k)))
  keep(case, "inversion of pchisq in its non-centrality", c("V:low" = sqrt(beyond(x, df, .975) / k), "V:high" = min(1, sqrt(beyond(x, df, .025) / k))), relative = 1e-6)
  for (i in rownames(t)) for (j in colnames(t)) keep(case, "table; expected counts of chisq.test", setNames(c(t[i, j], g$expected[i, j]), paste0(c("count:", "expected:"), i, ":", j)))
  if (all(dim(t) == 2) && any(g$expected < 5)) keep(case, "fisher.test", c("fisher:p" = fisher.test(t)$p.value)) }
independence("CHI-01", h$faculty, h$course_format); independence("CHI-02", counts$site, counts$stage); independence("CHI-03", counts$arm, counts$healed)

# ---- two independent shares. Difference: Newcombe (1998), method 10. Ratio: Koopman (1984). Odds ratio: Miettinen and Nurminen (1985).
# The last two are the values that a score test does not reject; the test needs the most likely shares with that ratio.
newcombe <- function(x1, n1, x2, n2) { a <- wilson(x1, n1); b <- wilson(x2, n2); p <- x1 / n1; q <- x2 / n2; p - q + c(-1, 1) * c(sqrt((p - a[1])^2 + (b[2] - q)^2), sqrt((a[2] - p)^2 + (q - b[1])^2)) }
ratio_score <- function(theta, x1, n1, x2, n2) { a <- theta * (n1 + n2); b <- -(theta * n1 + x1 + n2 + theta * x2); q <- (-b - sqrt(b^2 - 4 * a * (x1 + x2))) / (2 * a); p <- theta * q
  (x1 - n1 * p)^2 / (n1 * p * (1 - p)) + (x2 - n2 * q)^2 / (n2 * q * (1 - q)) }
odds_score <- function(theta, x1, n1, x2, n2) { m <- x1 + x2; N <- n1 + n2; a <- n2 * (theta - 1); b <- n1 * theta + n2 - m * (theta - 1); q <- if (abs(a) < 1e-12) m / N else (-b + sqrt(b^2 + 4 * a * m)) / (2 * a); p <- q * theta / (1 + q * (theta - 1))
  (x1 - n1 * p)^2 * (1 / (n1 * p * (1 - p)) + 1 / (n2 * q * (1 - q))) * (N - 1) / N }
score_limits <- function(score, estimate, ...) { f <- function(l) score(exp(l), ...) - z95^2; middle <- log(estimate)
  c(if (estimate == 0) 0 else exp(inverted(f, middle - 15, middle)), if (is.infinite(estimate)) NA else exp(inverted(f, if (estimate == 0) -15 else middle, if (estimate == 0) 15 else middle + 15))) }
two_shares <- function(case, y, g, test, side = "two.sided") { use <- !is.na(y) & !is.na(g); y <- y[use] == "yes"; g <- factor(g[use]); n <- as.vector(table(g)); x <- as.vector(tapply(y, g, sum)); p <- x / n
  ratio <- p[1] / p[2]; odds <- (x[1] * (n[2] - x[2])) / ((n[1] - x[1]) * x[2]); t <- rbind(x, n - x); d <- 100 * c(p[1] - p[2], newcombe(x[1], n[1], x[2], n[2]))
  keep(case, "prop.test(correct = FALSE)$conf.int", c(n = sum(n), setNames(share(x[1], n[1]), paste0("share:0", three)), setNames(share(x[2], n[2]), paste0("share:1", three)), smallest = min(quiet(chisq.test(t))$expected)))
  keep(case, "Newcombe's method 10 from the two intervals of Wilson", setNames(d, paste0("difference", three)))
  l <- score_limits(ratio_score, ratio, x[1], n[1], x[2], n[2]); keep(case, "inversion of Koopman's score test", setNames(c(ratio, l), paste0("ratio", three)), relative = 1e-6)
  l <- score_limits(odds_score, odds, x[1], n[1], x[2], n[2]); keep(case, "inversion of the score test of Miettinen and Nurminen", setNames(c(odds, l), paste0("odds_ratio", three)), relative = 1e-6)
  if (test == "fisher") keep(case, "fisher.test", c("difference:p" = fisher.test(t, alternative = side)$p.value))
  else { m <- sum(x) / sum(n); keep(case, "prop.test(correct = FALSE)", c(z = (p[1] - p[2]) / sqrt(m * (1 - m) * sum(1 / n)), "z:p" = prop.test(x, n, alternative = side, correct = FALSE)$p.value)) } }
two_shares("TWO-01", w$would_recommend, w$format, "fisher"); two_shares("TWO-02", counts$healed, counts$arm, "fisher"); two_shares("TWO-03", w$would_recommend, w$format, "z", "less")

# ---- one share
one_share <- function(case, y, reference) { y <- y[!is.na(y)] == "yes"; n <- length(y); x <- sum(y); s <- share(x, n); b <- binom.test(x, n, reference / 100)
  keep(case, "prop.test(correct = FALSE)$conf.int", c(n = n, count = x, setNames(s, paste0("share", three)), reference = reference, setNames(s - reference, paste0("difference", three))))
  keep(case, "binom.test", c(share_exact = s[1], "share_exact:low" = 100 * b$conf.int[1], "share_exact:high" = 100 * b$conf.int[2], "difference:p" = b$p.value)) }
one_share("PRP-01", w$would_recommend, 75); one_share("PRP-02", counts$always, 90)

# ---- a distribution against an expected one
fit <- function(case, y, expected, simulated = FALSE) { t <- table(y)[names(expected)]; n <- sum(t); g <- quiet(chisq.test(t, p = expected)); x <- unname(g$statistic); df <- length(t) - 1
  keep(case, "chisq.test(p = )", c(n = n, chi2 = x, df = df, w = sqrt(x / n), if (!simulated) c("chi2:p" = g$p.value)))
  if (simulated) { set.seed(404); p <- quiet(chisq.test(t, p = expected, simulate.p.value = TRUE, B = 1e5))$p.value; keep(case, "chisq.test(simulate.p.value = TRUE, B = 100,000)", c("chi2:p" = p), error = sqrt(p * (1 - p) * (1 / 9999 + 1e-5))) }
  keep(case, "inversion of pchisq in its non-centrality", c("w:low" = sqrt(beyond(x, df, .975) / n), "w:high" = sqrt(beyond(x, df, .025) / n)), relative = 1e-6)
  for (k in names(t)) keep(case, "prop.test(correct = FALSE)$conf.int", setNames(share(t[[k]], n), paste0("share:", k, three))) }
fit("GOF-01", w$programme, c(Business = 1, Engineering = 1, "Social sciences" = 1) / 3); fit("GOF-02", counts$stage, c(early = .5, late = .2, middle = .3), simulated = TRUE)

# ---- the same people before and after. The change: Newcombe (1998), method 10 for paired shares.
change <- function(case, before, after, test) { use <- !is.na(before) & !is.na(after); b <- before[use] == "yes"; a <- after[use] == "yes"; n <- length(b); gained <- sum(a & !b); lost <- sum(b & !a); both <- sum(a & b); none <- n - gained - lost - both
  w1 <- wilson(sum(b), n); w2 <- wilson(sum(a), n); p1 <- mean(b); p2 <- mean(a); cross <- both * none - gained * lost; phi <- (if (cross > 0) max(cross - n / 2, 0) else cross) / sqrt(sum(b) * sum(!b) * sum(a) * sum(!a))
  far <- function(u, v) sqrt(u^2 - 2 * phi * u * v + v^2); limits <- c(p2 - p1 - far(p2 - w2[1], w1[2] - p1), p2 - p1 + far(w2[2] - p2, p1 - w1[1]))
  keep(case, "prop.test(correct = FALSE)$conf.int", c(n = n, setNames(share(sum(b), n), paste0("before", three)), setNames(share(sum(a), n), paste0("after", three)), gained = gained, lost = lost, unchanged = both + none))
  keep(case, "Newcombe's method 10 for pairs", setNames(100 * c(p2 - p1, limits), paste0("change", three)))
  if (lost > 0) { o <- binom.test(gained, gained + lost)$conf.int; keep(case, "limits of binom.test as odds", c(odds_ratio = gained / lost, "odds_ratio:low" = o[1] / (1 - o[1]), "odds_ratio:high" = o[2] / (1 - o[2]))) }
  exact <- binom.test(gained, gained + lost)$p.value
  if (test == "exact") keep(case, "binom.test", c("change:p" = exact))
  if (test == "midp") keep(case, "binom.test less half of the chance of the observed counts", c("change:p" = exact - dbinom(gained, gained + lost, .5)))
  if (test %in% c("chi2", "corrected")) { m <- mcnemar.test(table(b, a), correct = test == "corrected"); keep(case, "mcnemar.test", c(chi2 = unname(m$statistic), "change:p" = m$p.value)) } }
change("MCN-01", w$ready_before, w$ready_after, "exact"); change("MCN-02", w$ready_before, w$ready_after, "chi2"); change("MCN-03", w$ready_before, w$ready_after, "corrected"); change("MCN-04", counts$before, counts$after, "midp")

# ---- a question with several answers: shares of the people, shares of all answers given
answers <- paste0("sources_", 1:5); all <- as.matrix(students[answers]); answered <- complete.cases(students[c(answers, "sources_6")]); chosen <- all[answered, ]; group <- factor(students$programme[answered])
several <- function(case, none_offered) { n <- nrow(chosen); given <- sum(chosen); selecting <- sum(rowSums(chosen) > 0)
  keep(case, "counts; prop.test(correct = FALSE)$conf.int", c(respondents = n, responses = given, mean = given / n, rows = nrow(all), no_answer = nrow(all) - n, answered = n, nothing_selected = n - selecting, selecting = selecting, setNames(share(n - selecting, n), paste0("nothing", three))))
  for (a in answers) keep(case, "counts; prop.test(correct = FALSE)$conf.int", c(setNames(share(sum(chosen[, a]), n), paste0("respondents:", a, three)), setNames(c(sum(chosen[, a]), 100 * sum(chosen[, a]) / given), paste0(c("n:", "responses:"), a)))) }
several("MRE-01"); several("MRE-02"); p <- numeric(); total <- 0
for (i in seq_along(levels(group))) { one <- chosen[group == levels(group)[i], ]; n <- nrow(one); keep("MRE-02", "counts", setNames(n, paste0("by:", i - 1)))
  for (a in answers) keep("MRE-02", "counts; prop.test(correct = FALSE)$conf.int", setNames(c(share(sum(one[, a]), n), sum(one[, a])), paste0("by:", i - 1, ":", a, c(three, ":n"))))
  keep("MRE-02", "counts; prop.test(correct = FALSE)$conf.int", setNames(c(share(sum(rowSums(one) == 0), n), sum(rowSums(one) == 0)), paste0("by:", i - 1, ":nothing", c(three, ":n")))) }
for (a in answers) { g <- quiet(chisq.test(group, chosen[, a], correct = FALSE)); p[a] <- g$p.value; total <- total + unname(g$statistic); keep("MRE-02", "chisq.test of each answer by group; the value is Cramer's V", setNames(c(sqrt(unname(g$statistic) / nrow(chosen)), p[a], p[a]), paste0("compare:", a, c("", ":p", ":p_unadjusted")))) }
keep("MRE-02", "p.adjust", setNames(p.adjust(p, "holm"), paste0("compare:", answers, ":p_adjusted")))
# All answers together: the sum of the five chi-squares with the second-order correction of Rao and Scott, as Bilder and Loughin (2004) give it.
size <- as.vector(table(group)); n <- sum(size); g <- length(size); k <- length(answers); q <- colMeans(chosen)
within <- matrix(0, g * k, g * k); for (i in 1:g) { at <- (i - 1) * k + 1:k; one <- chosen[group == levels(group)[i], ]; within[at, at] <- crossprod(scale(one, scale = FALSE)) / nrow(one) / size[i] }      # covariances of the shares
centre <- diag(g * k) - kronecker(matrix(size / n, g, g, byrow = TRUE), diag(k)); weight <- rep(size, each = k) / rep(q * (1 - q), g)
lambda <- Re(eigen(diag(weight) %*% centre %*% within %*% t(centre))$values); free <- (g - 1) * k          # the sum of the lambda if the groups were alike
keep("MRE-02", "sum of the chi-squares, corrected by the eigenvalues of its quadratic form", c(whole = total, whole_corrected = free * total / sum(lambda^2), whole_df = free^2 / sum(lambda^2),
  "whole_corrected:p" = pchisq(free * total / sum(lambda^2), free^2 / sum(lambda^2), lower.tail = FALSE)), relative = 1e-7)
write_kept("results_04_categories.csv")
