# Reference values for the models of D55C, calculated in R alone.
#
#   Rscript tests/reference/d55c_reference.R > tests/reference/d55c_reference.json     (in the repository's folder)
#
# Nothing of the program is used here, and the program uses nothing of this:
# tests/test_logistic_model.py and tests/test_factorial_anova.py compare the
# engine with the stored results and need no R. The data are
# examples/handbook_study.csv (invented), R's own warpbreaks, or written out in
# the result. Packages: jsonlite, car, emmeans (versions are in the output).

suppressMessages({ library(jsonlite); library(car); library(emmeans) })
emm_options(msg.interaction = FALSE)
out <- list(); keep <- function(...) out[[length(out) + 1]] <<- list(...)
study <- read.csv("examples/handbook_study.csv", stringsAsFactors = FALSE)
study$faculty <- factor(study$faculty); study$course_format <- factor(study$course_format); study$works <- factor(study$works)
rows <- function(x) unname(as.list(as.data.frame(t(x))))

# ----------------------------------------------------- logistic regression
logit <- function(name, formula, data, focus, reduced, by = NULL, at = list()) {
  data <- na.omit(data[all.vars(formula)])
  m <- glm(formula, binomial, data, control = glm.control(epsilon = 1e-14, maxit = 100))
  y <- m$y; p <- fitted(m)
  whole <- lapply(names(reduced), function(term) {
    w <- glm(reduced[[term]], binomial, data, control = glm.control(epsilon = 1e-14, maxit = 100))
    list(term = term, chi2 = w$deviance - m$deviance, df = w$df.residual - m$df.residual,
         p = pchisq(w$deviance - m$deviance, w$df.residual - m$df.residual, lower.tail = FALSE)) })
  inflation <- suppressMessages(vif(m)); if (!is.matrix(inflation)) inflation <- cbind(GVIF = inflation)
  means <- lapply(c("equal", "proportional"), function(w) {
    spec <- if (is.null(by)) as.formula(paste("~", focus)) else as.formula(paste("~", focus, "|", by))
    e <- suppressMessages(emmeans(m, spec, weights = w, at = at)); s <- as.data.frame(summary(e, type = "response"))
    d <- as.data.frame(summary(pairs(e, adjust = "none"), type = "response", infer = c(TRUE, TRUE)))
    list(weights = w, share = s$prob, low = s$asymp.LCL, high = s$asymp.UCL,
         ratio = d$odds.ratio, ratio_low = d$asymp.LCL, ratio_high = d$asymp.UCL, p = d$p.value,
         holm = p.adjust(d$p.value, "holm")) })
  keep(test = "logistic", name = name, n = length(y), events = sum(y), b = unname(coef(m)),
       se = unname(sqrt(diag(vcov(m)))), z = unname(summary(m)$coefficients[, 3]), p = unname(summary(m)$coefficients[, 4]),
       chi2 = m$null.deviance - m$deviance, df = m$df.null - m$df.residual,
       mcfadden = 1 - m$deviance / m$null.deviance, aic = AIC(m),
       auc = mean(outer(p[y == 1], p[y == 0], function(a, b) (a > b) + (a == b) / 2)),
       whole = whole, gvif = unname(inflation[, 1]), means = means)
}
logit("main", passed_first_try ~ study_hours + faculty + course_format, study, "faculty",
      list(study_hours = . ~ . - study_hours, faculty = . ~ . - faculty, course_format = . ~ . - course_format) |>
        lapply(function(f) update(passed_first_try ~ study_hours + faculty + course_format, f)))
f <- passed_first_try ~ sleep_hours + faculty * course_format
logit("two factors", f, study, "faculty",
      list(sleep_hours = update(f, . ~ . - sleep_hours), faculty = passed_first_try ~ sleep_hours + course_format,
           course_format = passed_first_try ~ sleep_hours + faculty, product = passed_first_try ~ sleep_hours + faculty + course_format),
      by = "course_format")
used <- na.omit(study[c("passed_first_try", "study_hours", "course_format", "works")])
f <- passed_first_try ~ study_hours + course_format + works + course_format:study_hours
logit("factor and number", f, study, "course_format",
      list(study_hours = passed_first_try ~ course_format + works, course_format = passed_first_try ~ study_hours + works,
           works = passed_first_try ~ study_hours * course_format, product = passed_first_try ~ study_hours + course_format + works),
      by = "study_hours", at = list(study_hours = mean(used$study_hours) + c(-1, 0, 1) * sd(used$study_hours)))
f <- passed_first_try ~ study_hours * sleep_hours + works + faculty
logit("two numbers", f, study, "works",
      list(study_hours = passed_first_try ~ sleep_hours + works + faculty, sleep_hours = passed_first_try ~ study_hours + works + faculty,
           works = passed_first_try ~ study_hours * sleep_hours + faculty, faculty = passed_first_try ~ study_hours * sleep_hours + works,
           product = passed_first_try ~ study_hours + sleep_hours + works + faculty))

# -------------------------------------------------------------- separation
# Small random tables. Where a combination of predictors splits the outcomes
# the coefficients of glm grow without end; where none does they settle.
set.seed(55)
for (k in 1:80) {
  n <- 14; g <- sample(c("a", "b", "c"), n, TRUE); x <- round(rnorm(n), 1); y <- as.numeric(runif(n) < plogis(1.8 * x + (g == "b")))
  if (length(unique(g)) < 3 || length(unique(y)) < 2 || qr(model.matrix(~ x + g))$rank < 4) next
  size <- function(steps) max(abs(suppressWarnings(coef(glm(y ~ x + g, binomial, control = glm.control(epsilon = 1e-300, maxit = steps))))))
  early <- size(12); late <- size(24)
  if (is.na(early) || is.na(late)) next
  keep(test = "separation", x = x, g = g, y = y, grows = late - early > 0.5)
}

# ----------------------------------------------------------- two-way ANOVA
two_way <- function(name, data, outcome, a, b) {
  # Categories in the order of their codes, as the program has them.
  data <- na.omit(data.frame(y = data[[outcome]], a = factor(as.character(data[[a]])), b = factor(as.character(data[[b]]))))
  contrasts(data$a) <- contr.sum(nlevels(data$a)); contrasts(data$b) <- contr.sum(nlevels(data$b))
  m <- lm(y ~ a * b, data); n <- nrow(data)
  limit <- function(f, d1, d2, wanted) if (pf(f, d1, d2) < wanted) 0 else uniroot(function(nc) pf(f, d1, d2, nc) - wanted, c(0, 60 * f * d1 + 300), tol = 1e-13)$root
  tests <- lapply(2:3, function(type) {
    t <- Anova(m, type = type); t <- t[rownames(t) %in% c("a", "b", "a:b", "Residuals"), ]
    s <- t[["Sum Sq"]]; d <- t[["Df"]]; f <- t[["F value"]][1:3]
    lapply(1:3, function(i) { low <- limit(f[i], d[i], d[4], .975); high <- limit(f[i], d[i], d[4], .025)
      list(type = c("", "II", "III")[type], effect = c("a", "b", "interaction")[i], ss = s[i], df = d[i], error = s[4], df_error = d[4],
           f = f[i], p = t[["Pr(>F)"]][i], eta = s[i] / (s[i] + s[4]), low = low / (low + n), high = high / (high + n)) }) })
  picture <- function(e) { s <- as.data.frame(summary(e)); d <- as.data.frame(summary(pairs(e, adjust = "none"), infer = c(TRUE, TRUE)))
    list(mean = s$emmean, se = s$SE, low = s$lower.CL, high = s$upper.CL, gap = d$estimate, gap_low = d$lower.CL, gap_high = d$upper.CL,
         p = d$p.value, holm = p.adjust(d$p.value, "holm")) }
  keep(test = "factorial", name = name, n = n, tests = unlist(tests, recursive = FALSE),
       equal = picture(emmeans(m, ~ a, weights = "equal")), proportional = picture(emmeans(m, ~ a, weights = "proportional")),
       simple = picture(emmeans(m, ~ a | b)), levene = leveneTest(m)[1, "Pr(>F)"])
}
two_way("study", study, "exam_2", "faculty", "course_format")
two_way("warpbreaks", warpbreaks, "breaks", "tension", "wool")
set.seed(8); d <- data.frame(y = round(rnorm(31, 20, 4), 1), a = rep(c("p", "q"), c(13, 18)), b = sample(c("u", "v", "w"), 31, TRUE, c(.5, .3, .2)))
keep(test = "data", name = "uneven", y = d$y, a = d$a, b = d$b); two_way("uneven", d, "y", "a", "b")
keep(test = "data", name = "warpbreaks", y = warpbreaks$breaks, a = as.character(warpbreaks$tension), b = as.character(warpbreaks$wool))

versions <- sapply(c("jsonlite", "car", "emmeans"), function(p) as.character(packageVersion(p)))
cat(toJSON(list(made_by = "tests/reference/d55c_reference.R", r = R.version.string, packages = as.list(versions), results = out),
           auto_unbox = TRUE, digits = NA, pretty = TRUE), "\n")
