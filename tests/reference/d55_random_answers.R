# The other half of tools/compare_essentials_with_r.py --answers: random questions
# with several answers in uneven groups, tested by the package MRCV (Bilder and
# Loughin's second-order correction). R_REFERENCE_LIB can name a folder with it.

if (nzchar(Sys.getenv("R_REFERENCE_LIB"))) .libPaths(c(.libPaths(), Sys.getenv("R_REFERENCE_LIB")))
if (!suppressWarnings(suppressMessages(requireNamespace("MRCV", quietly = TRUE)))) { cat("MRCV is not installed: nothing was compared\n"); quit(status = 2) }
suppressMessages({ library(jsonlite); library(MRCV) })
questions <- fromJSON("answers.json", simplifyVector = FALSE); worst <- c(sum = 0, corrected = 0, df = 0, p = 0, answers = 0); bad <- 0
for (one in questions) {
  chosen <- do.call(rbind, lapply(one$chosen, unlist)); d <- data.frame(group = factor(unlist(one$group)), chosen)
  invisible(capture.output(m <- MI.test(d, I = 1, J = ncol(chosen), type = "rs2", add.constant = FALSE)))
  each <- pchisq(as.vector(m$general$X.sq.S.ij), nlevels(d$group) - 1, lower.tail = FALSE)
  gap <- c(abs(m$general$X.sq.S - one$sum) / max(1, one$sum), abs(m$rs2$X.sq.S.rs2 - one$corrected) / max(1, one$corrected),
           abs(m$rs2$df.rs2 - one$df), abs(m$rs2$p.value.rs2 - one$p), max(abs(each - unlist(one$each))))
  worst <- pmax(worst, gap); if (max(gap) > 1e-9) { bad <- bad + 1; if (bad < 5) print(gap) }
}
cat(length(questions), "questions with several answers compared,", bad, "differ\n"); print(signif(worst, 2)); quit(status = as.integer(bad > 0))
