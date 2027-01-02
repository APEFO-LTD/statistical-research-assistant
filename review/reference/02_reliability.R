# Reliability of a scale and exploratory factors. Base R; GPArotation for the oblique rotation.
source("common.R"); needs("GPArotation")
h <- read("handbook_study.csv"); stress <- paste0("stress_", 1:6); engagement <- paste0("engagement_", 1:5)
complete <- function(d, items) as.matrix(na.omit(d[items]))

# ---- Cronbach's alpha with the interval of Feldt (1965; Feldt, Woodruff and Salih, 1987)
alpha <- function(x) { k <- ncol(x); k / (k - 1) * (1 - sum(apply(x, 2, var)) / var(rowSums(x))) }
with_interval <- function(x) { a <- alpha(x); n <- nrow(x); k <- ncol(x)
  c(n = n, alpha = a, "alpha:low" = 1 - (1 - a) * qf(.975, n - 1, (n - 1) * (k - 1)), "alpha:high" = 1 - (1 - a) * qf(.025, n - 1, (n - 1) * (k - 1))) }
without <- function(x, f) setNames(sapply(seq_len(ncol(x)), function(j) f(x[, -j])), colnames(x))
scale_alpha <- function(case, x) { keep(case, "variances by var, interval by qf", with_interval(x))
  if (ncol(x) > 3) keep(case, "the same without one item", setNames(without(x, alpha), paste0("alpha_without:", colnames(x)))) }
scale_alpha("ALP-01", complete(h, engagement)); scale_alpha("ALP-02", complete(h, stress)); scale_alpha("ALP-03", complete(read("small_ties.csv"), paste0("week", 1:3)))

# ---- McDonald's omega: one factor, maximum likelihood, on the correlations (factanal)
one_factor <- function(x) {                          # as precise as the optimizer can get
  for (factr in c(10, 1e3, 1e5, 1e7)) { f <- try(factanal(covmat = cor(x), n.obs = nrow(x), factors = 1, rotation = "none", control = list(opt = list(factr = factr, maxit = 1000))), silent = TRUE)
    if (!inherits(f, "try-error")) break }
  l <- drop(unclass(loadings(f))); if (sum(l) < 0) l <- -l; list(l = l, u = f$uniquenesses) }
omega <- function(x) { f <- one_factor(x); sum(f$l)^2 / (sum(f$l)^2 + sum(f$u)) }
rest <- function(x, j) rowSums(x[, -j]); how <- "factanal(factors = 1) on cor(x)"
scale_omega <- function(case, x) { f <- one_factor(x); e <- eigen(cor(x), TRUE, TRUE)$values; left <- cor(x) - tcrossprod(f$l); diag(left) <- 0
  keep(case, how, c(omega = omega(x), largest_residual = max(abs(left))), relative = 1e-5); keep(case, "eigen(cor(x))", c(n = nrow(x), "eigenvalue:1" = e[1], "eigenvalue:2" = e[2]))
  for (j in seq_len(ncol(x))) { keep(case, "mean, sd, cor", with_prefix(colnames(x)[j], c(mean = mean(x[, j]), sd = sd(x[, j]), item_rest = cor(x[, j], rest(x, j)),
      item_rest_spearman = cor(x[, j], rest(x, j), method = "spearman"))))
    keep(case, how, with_prefix(colnames(x)[j], c(loading = unname(f$l[j]), uniqueness = unname(f$u[j]))), relative = 1e-4) } }
scale_omega("OMG-01", complete(h, engagement)); scale_omega("OMG-03", complete(h, stress))
x <- complete(read("sample_omega_bootstrap.csv"), paste0("wellbeing_q", 1:4)); scale_omega("OMG-02", x)
# The interval is a bootstrap of 500 samples in the program and of 4,000 here: other samples, so other limits within chance.
set.seed(20261230); again <- replicate(4000, omega(x[sample(nrow(x), replace = TRUE), ])); limits <- quantile(again, c(.025, .975), names = FALSE)
halves <- replicate(200, quantile(sample(again, 500, TRUE), c(.025, .975), names = FALSE))       # how much a limit of 500 samples varies
keep("OMG-02", "percentile bootstrap, 4,000 samples of its own", c("omega:low" = limits[1], "omega:high" = limits[2]), error = apply(halves, 1, sd) * sqrt(1 + 500 / 4000))

# ---- item by item
shape <- function(v) { n <- length(v); d <- v - mean(v); g1 <- mean(d^3) / mean(d^2)^1.5; g2 <- mean(d^4) / mean(d^2)^2 - 3
  c(skewness = g1 * sqrt(n * (n - 1)) / (n - 2), kurtosis = (n - 1) / ((n - 2) * (n - 3)) * ((n + 1) * g2 + 6)) }
items <- function(case, x) { a <- with_interval(x); keep(case, "alpha as above", a); keep(case, how, c(omega = omega(x)), relative = 1e-5)
  l <- one_factor(x)$l; less <- without(x, alpha); less_omega <- without(x, omega)
  for (j in seq_len(ncol(x))) { v <- x[, j]; name <- colnames(x)[j]
    keep(case, "mean, sd, cor, G1 and G2; share of the lowest and highest answer", with_prefix(name, c(mean = mean(v), sd = sd(v), item_rest = cor(v, rest(x, j)), alpha_without = unname(less[j]), shape(v),
      floor_percent = 100 * mean(v == min(x)), ceiling_percent = 100 * mean(v == max(x)))))
    keep(case, how, with_prefix(name, c(omega_without = unname(less_omega[j]), loading = unname(l[j]))), relative = 1e-4) } }
items("ITM-01", complete(h, engagement)); items("ITM-02", complete(h, stress))

# ---- is there anything to factor: KMO (Kaiser, 1974) and Bartlett's test; parallel analysis (Horn, 1965)
start <- function(case, x) { r <- cor(x); n <- nrow(x); k <- ncol(x); q <- solve(r); partial <- -cov2cor(q); diag(r) <- diag(partial) <- 0
  one <- rowSums(r^2) / (rowSums(r^2) + rowSums(partial^2)); chi2 <- -(n - 1 - (2 * k + 5) / 6) * determinant(cor(x))$modulus[1]; df <- k * (k - 1) / 2
  keep(case, "solve, cov2cor, determinant, pchisq", c(n = n, kmo = sum(r^2) / (sum(r^2) + sum(partial^2)), setNames(one, paste0("kmo:", colnames(x))), bartlett = chi2, "bartlett:df" = df, "bartlett:p" = pchisq(chi2, df, lower.tail = FALSE)))
  keep(case, "eigen(cor(x))", setNames(eigen(cor(x), TRUE, TRUE)$values, paste0("eigenvalue:", 1:k)))
  # The program draws 150 normal samples, here are 2,000 others: a threshold of 150 samples varies as `error` says.
  noise <- replicate(2000, eigen(cor(matrix(rnorm(n * k), n)), TRUE, TRUE)$values); limit <- apply(noise, 1, quantile, .95)
  vary <- apply(noise, 1, function(v) sd(replicate(200, quantile(sample(v, 150, TRUE), .95)))) * sqrt(1 + 150 / 2000)
  keep(case, "95th percentile in 2,000 samples of normal noise", setNames(limit, paste0("parallel_threshold:", 1:k)), error = vary) }
# Order and direction of factors mean nothing: the largest sum of squared loadings first, its largest loading positive.
tidy <- function(l) { o <- order(-colSums(l^2)); s <- apply(l[, o, drop = FALSE], 2, function(v) sign(v[which.max(abs(v))])); list(o = o, s = s) }
named <- function(l, what, items) unlist(lapply(seq_len(ncol(l)), function(k) setNames(l[, k], paste0(what, ":", items, ":", k))))
# Principal axes: the communalities on the diagonal, repeated until nothing changes.
axes <- function(r, k) { h2 <- 1 - 1 / diag(solve(r)); repeat { diag(r) <- h2; e <- eigen(r, TRUE); l <- e$vectors[, 1:k, drop = FALSE] %*% diag(sqrt(e$values[1:k]), k)
  if (max(abs(rowSums(l^2) - h2)) < 1e-13) return(l); h2 <- rowSums(l^2) } }
set.seed(20261231)
x <- complete(read("sample_factor.csv"), c(paste0("wellbeing_q", 1:3), paste0("workstress_q", 1:3))); start("FAC-01", x)
e <- eigen(cor(x), TRUE); l <- e$vectors[, 1:2] %*% diag(sqrt(e$values[1:2])); t <- tidy(l); keep("FAC-01", "eigen(cor(x)): vectors times the root of the values", named(t(t(l[, t$o]) * t$s), "loading", colnames(x)), relative = 1e-7)
x <- complete(h, c(stress, engagement)); l <- axes(cor(x), 2)
start("FAC-02", x); q <- GPArotation::oblimin(l, normalize = FALSE, eps = 1e-10, maxit = 1e5); phi <- q$Phi; t <- tidy(q$loadings); p <- t(t(unclass(q$loadings)[, t$o]) * t$s); phi <- phi[t$o, t$o] * outer(t$s, t$s)
how <- "principal axes until nothing changes, then GPArotation::oblimin(normalize = FALSE)"
keep("FAC-02", how, c(named(p, "loading", colnames(x)), named(p %*% phi, "structure", colnames(x)), setNames(1 - rowSums(l^2), paste0("uniqueness:", colnames(x))), "factor_correlation:1:2" = phi[1, 2]), absolute = 1e-4)
start("FAC-03", x); v <- unclass(varimax(l, normalize = FALSE, eps = 1e-14)$loadings); t <- tidy(v)
keep("FAC-03", "principal axes until nothing changes, then varimax(normalize = FALSE)", c(named(t(t(v[, t$o]) * t$s), "loading", colnames(x)), setNames(1 - rowSums(l^2), paste0("uniqueness:", colnames(x)))), absolute = 1e-4)
x <- complete(h, stress); start("FAC-04", x); l <- axes(cor(x), 1); t <- tidy(l)
keep("FAC-04", "principal axes until nothing changes", c(named(l * t$s, "loading", colnames(x)), setNames(1 - rowSums(l^2), paste0("uniqueness:", colnames(x)))), absolute = 1e-4)
write_kept("results_02_reliability.csv")
