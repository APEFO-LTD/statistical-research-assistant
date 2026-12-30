# Mediation, moderation and conditional processes: regressions by lm, the products of paths by a bootstrap of
# its own. Base R; car for the tests with HC3.
source("common.R"); needs("car"); d <- read("paths.csv"); x <- "\u00d7"
tail_f <- function(f, a, b) pf(f, a, b, lower.tail = FALSE)

# One regression of the system. `terms`: the program's names of the coefficients, in the order of the formula.
equation <- function(case, key, m, terms, hc3 = FALSE, binary = character()) { s <- summary(m); f <- s$fstatistic; e <- resid(m); n <- length(e); X <- model.matrix(m); p <- ncol(X); a <- summary(lm(e^2 ~ X[, -1])); y <- model.response(model.frame(m)); v <- if (hc3) car::hccm(m, type = "hc3") else vcov(m); se <- sqrt(diag(v)); df <- m$df.residual; b <- coef(m); half <- qt(.975, df) * se
  keep(case, "summary(lm); Koenker's test; shapiro.test; cooks.distance above 4 / n; hatvalues above 2 p / n", with_prefix(paste0("[", key, "] model"), c(r2 = s$r.squared, F = f[[1]], df1 = f[[2]], df2 = f[[3]], p = tail_f(f[[1]], f[[2]], f[[3]]), mse = s$sigma^2,
    breusch_pagan_p = pchisq(n * a$r.squared, p - 1, lower.tail = FALSE), shapiro_p = shapiro.test(e)$p.value, cook_above = sum(cooks.distance(m) > 4 / n), leverage_above = sum(hatvalues(m) > 2 * p / n))), relative = 1e-6)
  for (i in seq_along(b)) { name <- paste0("[", key, "] ", terms[i]); keep(case, if (hc3) "coef(lm), car::hccm(type = \"hc3\")" else "summary(lm), confint", with_prefix(name, c(b = b[[i]], se = se[[i]], t = b[[i]] / se[[i]], p = 2 * pt(-abs(b[[i]] / se[[i]]), df), low = b[[i]] - half[[i]], high = b[[i]] + half[[i]])))
    if (i > 1) { keep(case, "1 / (1 - R squared) of each column on the others", setNames(1 / (1 - summary(lm(X[, i] ~ X[, -i] - 1 + 1))$r.squared), paste0(name, ":vif")), relative = 1e-7)
      if (!terms[i] %in% binary && !grepl("[*]", terms[i])) keep(case, "b sd(x) / sd(y)", setNames(b[[i]] * sd(X[, i]) / sd(y), paste0(name, ":beta"))) } }
  list(m = m, b = setNames(b, terms), v = matrix(v, p, p, dimnames = list(terms, terms)), df = df) }
path <- function(case, name, q, term) { b <- q$b[[term]]; se <- sqrt(q$v[term, term]); half <- qt(.975, q$df) * se; keep(case, "lm", with_prefix(name, c(value = b, se = se, t = b / se, p = 2 * pt(-abs(b / se), q$df), low = b - half, high = b + half))) }
# An effect at a value u of the moderator: b1 + b3 u, with its variance from the covariances of the coefficients.
at <- function(q, one, product, u) { b <- q$b[[one]] + u * q$b[[product]]; se <- sqrt(q$v[one, one] + u^2 * q$v[product, product] + 2 * u * q$v[one, product]); half <- qt(.975, q$df) * se; c(value = b, se = se, t = b / se, p = 2 * pt(-abs(b / se), q$df), low = b - half, high = b + half) }
places <- function(w) if (length(unique(w)) == 2) c(w.low = min(w), w.high = max(w)) else { q <- quantile(w, c(.16, .5, .84), names = FALSE); c(w.minus = mean(w) - sd(w), w.mean = mean(w), w.plus = mean(w) + sd(w), w.p16 = q[1], w.p50 = q[2], w.p84 = q[3]) }
product_test <- function(case, name, full, without, hc3 = FALSE, term = NULL) { a <- anova(without, full); change <- summary(full)$r.squared - summary(without)$r.squared; keep(case, "anova of the models with and without the product", with_prefix(name, c(r2_change = change, F = a[2, "F"], df1 = 1, df2 = full$df.residual, p = a[2, "Pr(>F)"], f2 = change / (1 - summary(full)$r.squared))), relative = 1e-7)
  if (hc3) { w <- car::linearHypothesis(full, paste(term, "= 0"), vcov. = car::hccm(full, type = "hc3")); keep(case, "car::linearHypothesis with HC3", with_prefix(name, c(robust_F = w[2, "F"], robust_p = w[2, "Pr(>F)"]))) } }

# The bootstrap: people drawn with replacement, every regression again; percentile limits of type 7. The program draws
# 5,000 samples with its own random numbers; here are 10,000 others, and `error` says how far two such runs lie apart.
draws <- 10000
boot <- function(case, data, statistic) { found <- t(replicate(draws, statistic(data[sample(nrow(data), replace = TRUE), ]))); point <- statistic(data); three <- function(v) c(sd(v), quantile(v, c(.025, .975), names = FALSE))
  for (k in colnames(found)) { error <- apply(replicate(200, three(sample(found[, k], 5000, TRUE))), 1, sd) * sqrt(1 + 5000 / draws); keep(case, "product of the coefficients of lm", setNames(point[[k]], paste0(k, ":value"))); keep(case, "percentile bootstrap, 10,000 samples of its own", setNames(three(found[, k]), paste0(k, c(":se", ":low", ":high"))), error = error) } }
beta <- function(y, ...) .lm.fit(cbind(1, ...), y)$coefficients

# ---- Model 4: two mediators side by side, two covariates
u <- na.omit(d[c("x", "m1", "m2", "y", "w", "female")]); case <- "MED-01"; keep(case, "length", c(n = nrow(u))); set.seed(808)
m0 <- equation(case, "m0", lm(m1 ~ x + w + female, u), c("const", "x", "c0", "c1"), binary = "c1"); m1 <- equation(case, "m1", lm(m2 ~ x + w + female, u), c("const", "x", "c0", "c1"), binary = "c1")
y <- equation(case, "y", lm(y ~ x + m1 + m2 + w + female, u), c("const", "x", "m0", "m1", "c0", "c1"), binary = "c1"); total <- equation(case, "total", lm(y ~ x + w + female, u), c("const", "x", "c0", "c1"), binary = "c1")
path(case, "a:m0", m0, "x"); path(case, "b:m0", y, "m0"); path(case, "a:m1", m1, "x"); path(case, "b:m1", y, "m1"); path(case, "direct", y, "x"); path(case, "total", total, "x")
stopifnot(all.equal(total$b[["x"]], y$b[["x"]] + m0$b[["x"]] * y$b[["m0"]] + m1$b[["x"]] * y$b[["m1"]]))          # total = direct + indirect
boot(case, u, function(s) { a1 <- beta(s$m1, s$x, s$w, s$female)[2]; a2 <- beta(s$m2, s$x, s$w, s$female)[2]; b <- beta(s$y, s$x, s$m1, s$m2, s$w, s$female)[3:4]; one <- a1 * b[1]; two <- a2 * b[2]; k <- sd(s$x) / sd(s$y)
  c("indirect:m0" = one, "indirect:m1" = two, indirect_total = one + two, "indirect_std:m0" = one * k, "indirect_std:m1" = two * k, indirect_std_total = (one + two) * k) })

# ---- Model 1: the effect of x at values of w, and where it stops being significant (Johnson and Neyman)
moderated <- function(case, data, w_name, y_name, covariates = character(), center = FALSE, hc3 = FALSE) { u <- na.omit(data[c("x", w_name, y_name, covariates)]); keep(case, "length", c(n = nrow(u))); w <- u[[w_name]]; p <- places(w); keep(case, "mean, sd, quantile(type = 7)", p); cw <- if (center) mean(w) else 0
  u$X <- u$x - (if (center) mean(u$x) else 0); u$W <- w - cw; u$Y <- u[[y_name]]; right <- paste(c("X", "W", "X:W", covariates), collapse = " + "); m <- lm(as.formula(paste("Y ~ X + W +", paste(c(covariates, "X:W"), collapse = " + "))), u)
  place <- c("(Intercept)" = "const", X = "x", W = "w", "X:W" = "x*w", setNames(paste0("c", seq_along(covariates) - 1), covariates)); q <- equation(case, "y", m, unname(place[names(coef(m))]), hc3, binary = c(if (length(covariates)) "c0", if (length(p) == 2) "w"))
  path(case, "b:x", q, "x"); path(case, "b:w", q, "w"); path(case, "interaction", q, "x*w"); for (k in names(p)) keep(case, "b1 + b3 w, variance from vcov", with_prefix(paste0("cond:x@", k), at(q, "x", "x*w", p[[k]] - cw)))
  product_test(case, paste("product x", x, w_name, "on", y_name), m, update(m, . ~ . - X:W), hc3, "X:W")
  if (length(p) == 6) { f <- function(v) abs(at(q, "x", "x*w", v - cw)[["t"]]) - qt(.975, q$df); grid <- seq(min(w), max(w), length.out = 2001); g <- sapply(grid, f); k <- which(diff(sign(g)) != 0)
    for (i in seq_along(k)) { r <- uniroot(f, grid[k[i] + 0:1], tol = 1e-13)$root; keep(case, "where |t| crosses its critical value (uniroot)", with_prefix(paste0("johnson_neyman:", i), c(w = r, share_below = mean(w < r))), relative = 1e-7) } } }
moderated("MOD-01", d, "w", "m1", "female"); moderated("MOD-02", d, "female", "y", center = TRUE, hc3 = TRUE)

# ---- Models 7 and 14: one path depends on w
u <- na.omit(d[c("x", "m1", "w", "y", "female")]); p <- places(u$w); set.seed(809)
process <- function(case, m, y, a, b, moderated_path, statistic) { keep(case, "length", c(n = nrow(u))); keep(case, "mean, sd, quantile(type = 7)", p); path(case, "a:m0", m, a); path(case, "b:m0", y, b); path(case, "direct", y, "x"); q <- if (moderated_path == "a") m else y
  path(case, "interaction:m0", q, if (moderated_path == "a") "x*w" else "m0*w"); for (k in names(p)) keep(case, "b1 + b3 w, variance from vcov", with_prefix(paste0("cond:", moderated_path, ":m0@", k), at(q, if (moderated_path == "a") "x" else "m0", if (moderated_path == "a") "x*w" else "m0*w", p[[k]]))); boot(case, u, statistic) }
conditional <- function(index, value) c("index:m0" = index, setNames(value, paste0("cond_indirect:m0@", names(p))))
m <- equation("CPR-01", "m0", lm(m1 ~ x + w + I(x * w) + female, u), c("const", "x", "w", "x*w", "c0"), binary = "c0"); y <- equation("CPR-01", "y", lm(y ~ x + m1 + female, u), c("const", "x", "m0", "c0"), binary = "c0")
process("CPR-01", m, y, "x", "m0", "a", function(s) { a <- beta(s$m1, s$x, s$w, s$x * s$w, s$female); b <- beta(s$y, s$x, s$m1, s$female)[3]; conditional(a[4] * b, (a[2] + a[4] * p) * b) }); product_test("CPR-01", paste("product x", x, "w on m1"), m$m, lm(m1 ~ x + w + female, u))
m <- equation("CPR-02", "m0", lm(m1 ~ x + female, u), c("const", "x", "c0"), binary = "c0"); y <- equation("CPR-02", "y", lm(y ~ x + m1 + w + I(m1 * w) + female, u), c("const", "x", "m0", "w", "m0*w", "c0"), binary = "c0")
process("CPR-02", m, y, "x", "m0", "b", function(s) { a <- beta(s$m1, s$x, s$female)[2]; b <- beta(s$y, s$x, s$m1, s$w, s$m1 * s$w, s$female); conditional(a * b[5], a * (b[3] + b[5] * p)) }); product_test("CPR-02", paste("product m1", x, "w on y"), y$m, lm(y ~ x + m1 + w + female, u))
write_kept("results_08_paths.csv")
