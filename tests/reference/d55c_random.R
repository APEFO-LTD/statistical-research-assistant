# The other half of tools/compare_models_with_r.py: the same random data in R.
#
# glm, car and emmeans calculate what the engine has written into cases.json,
# and every number is compared: 1e-9 relative (1e-6 for GVIF, because car takes
# glm's covariance, which glm keeps from the step before its last one; elsewhere
# the covariance is calculated here from the last fit). emmeans has no odds ratio
# below 2.2e-16; a lower limit under it is compared as that.

suppressMessages({ library(jsonlite); library(car); library(emmeans) }); emm_options(msg.interaction = FALSE)
cases <- fromJSON("cases.json", simplifyVector = FALSE); worst <- list(); bad <- character(); count <- 0
num <- function(x) if (is.null(x)) NA else as.numeric(x)
see <- function(name, key, mine, theirs, tol) { count <<- count + 1; gap <- abs(mine - theirs) / max(1, abs(theirs)); kind <- sub(":.*", "", key)
  if (is.na(gap)) { bad <<- c(bad, paste(name, key, mine, theirs)); return() }
  if (is.null(worst[[kind]]) || gap > worst[[kind]]) worst[[kind]] <<- gap
  if (gap > tol) bad <<- c(bad, sprintf("%s %s: %g / %g", name, key, mine, theirs)) }
ctl <- glm.control(epsilon = 1e-14, maxit = 100)
for (case in cases) {
  d <- na.omit(read.csv(paste0(case$name, ".csv"), stringsAsFactors = FALSE, na.strings = c("NA", ""))); Q <- setNames(case$q, sapply(case$q, function(q) q[[1]])); val <- function(k, i = 2) num(Q[[k]][[i]])
  if (case$kind == "logistic") {
    for (v in c("f", "g")) { there <- sort(unique(d[[v]])); d[[v]] <- factor(d[[v]], levels = c(case$refs[[v]], setdiff(there, case$refs[[v]]))) }
    if (case$centre) for (v in intersect(c("x", "z"), unlist(case$product))) d[[v]] <- d[[v]] - mean(d[[v]])
    d$y01 <- as.numeric(d$y == "yes"); vars <- c("x", "z", "f", "g"); pr <- unlist(case$product); terms <- c(vars, if (length(pr)) paste(pr, collapse = ":"))
    fit <- function(t) glm(reformulate(if (length(t)) t else "1", "y01"), binomial, d, control = ctl); m <- fit(terms); b <- coef(m); X <- model.matrix(m); fp <- fitted(m); V <- solve(crossprod(X, X * (fp * (1 - fp)))); se <- sqrt(diag(V))
    see(case$name, "n", val("n"), nrow(d), 0); see(case$name, "events", val("events"), sum(d$y01), 0); see(case$name, "chi2", val("chi2"), m$null.deviance - m$deviance, 1e-7)
    for (k in grep("^or:", names(Q), value = TRUE)) {
      part <- strsplit(sub("^or:", "", k), " × ", fixed = TRUE)[[1]]; part <- sub(" \\(vs .*\\)$", "", part); part <- gsub(" = ", "", part)
      name <- intersect(c(paste(part, collapse = ":"), paste(rev(part), collapse = ":")), names(b))[1]
      see(case$name, "or", log(val(k)), b[[name]], 1e-9); see(case$name, "or_low", log(val(k, 3)), b[[name]] - qnorm(.975) * se[[name]], 1e-9); see(case$name, "or_high", log(val(k, 4)), b[[name]] + qnorm(.975) * se[[name]], 1e-9)
      see(case$name, "or_p", val(k, 5), 2 * pnorm(-abs(b[[name]] / se[[name]])), 1e-9) }
    g <- suppressMessages(vif(m)); if (!is.matrix(g)) g <- cbind(g, 1)
    for (k in grep("^lr:", names(Q), value = TRUE)) {
      t <- strsplit(sub("^lr:", "", k), " × ", fixed = TRUE)[[1]]; inside <- function(x) { p <- strsplit(x, ":", fixed = TRUE)[[1]]; if (length(t) == 2) length(p) == 2 else t %in% p }
      w <- fit(terms[!sapply(terms, inside)]); see(case$name, "lr", val(k), w$deviance - m$deviance, 1e-9); see(case$name, "lr_p", val(k, 5), pchisq(w$deviance - m$deviance, w$df.residual - m$df.residual, lower.tail = FALSE), 1e-9)
      name <- sub("^lr:", "", k); see(case$name, "df", val(paste0("df:", name)), w$df.residual - m$df.residual, 0)
      row <- intersect(c(paste(t, collapse = ":"), paste(rev(t), collapse = ":")), rownames(g))[1]; see(case$name, "gvif", val(paste0("gvif:", name)), g[row, 1], 1e-6) }
    by <- if (length(pr) && "f" %in% pr) setdiff(pr, "f") else NULL; at <- list(); if (identical(by, "x")) at <- list(x = mean(d$x) + c(-1, 0, 1) * sd(d$x))
    e <- suppressMessages(emmeans(m, if (is.null(by)) ~f else as.formula(paste("~ f |", by)), weights = case$weights, at = at, vcov. = V)); s <- as.data.frame(summary(e, type = "response"))
    p <- as.data.frame(summary(pairs(e, adjust = "none"), type = "response", infer = c(TRUE, TRUE))); p$adj <- p.adjust(p$p.value, c(holm = "holm", bh = "BH", bonferroni = "bonferroni", none = "none")[[case$adjust]])
    place <- function(x) if (is.null(by)) rep(0, nrow(x)) else if (by == "x") match(x$x, sort(unique(s$x))) - 1 else match(as.character(x$g), sort(levels(d$g))) - 1
    s$k <- place(s); p$k <- place(p)
    for (i in seq_len(nrow(s))) { k <- paste0("share:", s$k[i], ":", s$f[i]); see(case$name, "share", val(k), 100 * s$prob[i], 1e-9); see(case$name, "share_low", val(k, 3), 100 * s$asymp.LCL[i], 1e-9); see(case$name, "share_high", val(k, 4), 100 * s$asymp.UCL[i], 1e-9) }
    for (i in seq_len(nrow(p))) { ab <- strsplit(as.character(p$contrast[i]), " / ", fixed = TRUE)[[1]]; k <- paste0("pair:", p$k[i], ":", ab[1], ":", ab[2]); turn <- 1
      if (is.null(Q[[k]])) { k <- paste0("pair:", p$k[i], ":", ab[2], ":", ab[1]); turn <- -1 }
      see(case$name, "pair", turn * log(val(k)), log(p$odds.ratio[i]), 1e-9); see(case$name, "pair_p", val(k, 5), p$adj[i], 1e-9); lim <- pmax(sort(turn * log(c(val(k, 3), val(k, 4)))), log(.Machine$double.eps)); see(case$name, "pair_low", lim[1], log(p$asymp.LCL[i]), 1e-9); see(case$name, "pair_high", lim[2], log(p$asymp.UCL[i]), 1e-9) }
  } else {
    d$a <- factor(d$a); d$b <- factor(d$b); contrasts(d$a) <- contr.sum(nlevels(d$a)); contrasts(d$b) <- contr.sum(nlevels(d$b)); m <- lm(y ~ a * b, d)
    t <- Anova(m, type = c(II = 2, III = 3)[[case$squares]]); for (r in c("a", "b", "a:b")) { k <- paste0("f:", sub(":", " × ", r)); see(case$name, "f", val(k), t[r, "F value"], 1e-8); see(case$name, "f_p", val(k, 5), t[r, "Pr(>F)"], 1e-8); see(case$name, "eta", val(sub("^f", "eta", k)), t[r, "Sum Sq"] / (t[r, "Sum Sq"] + t["Residuals", "Sum Sq"]), 1e-8) }
    other <- setdiff(c("a", "b"), case$focus); simple <- case$compare == "simple"
    e <- if (simple) emmeans(m, as.formula(paste("~", case$focus, "|", other))) else emmeans(m, as.formula(paste("~", case$focus)), weights = case$weights)
    s <- as.data.frame(summary(e)); p <- as.data.frame(summary(pairs(e, adjust = "none"), infer = c(TRUE, TRUE))); p$adj <- p.adjust(p$p.value, c(holm = "holm", bh = "BH", bonferroni = "bonferroni")[[case$adjust]])
    place <- function(x) if (simple) match(as.character(x[[other]]), levels(d[[other]])) - 1 else rep(0, nrow(x)); s$k <- place(s); p$k <- place(p)
    for (i in seq_len(nrow(s))) { k <- paste0("mean:", s$k[i], ":", s[[case$focus]][i]); see(case$name, "mean", val(k), s$emmean[i], 1e-8); see(case$name, "mean_low", val(k, 3), s$lower.CL[i], 1e-8); see(case$name, "mean_high", val(k, 4), s$upper.CL[i], 1e-8) }
    for (i in seq_len(nrow(p))) { ab <- strsplit(as.character(p$contrast[i]), " - ", fixed = TRUE)[[1]]; k <- paste0("pair:", p$k[i], ":", ab[1], ":", ab[2]); see(case$name, "gap", val(k), p$estimate[i], 1e-8); see(case$name, "gap_low", val(k, 3), p$lower.CL[i], 1e-8); see(case$name, "gap_high", val(k, 4), p$upper.CL[i], 1e-8); see(case$name, "gap_p", val(k, 5), p$adj[i], 1e-8) }
  }
}
cat(length(cases), "data sets,", count, "numbers compared,", length(bad), "beyond the tolerance\n"); if (length(bad)) print(head(bad, 20)); print(signif(unlist(worst), 2)); quit(status = length(bad) > 0)
