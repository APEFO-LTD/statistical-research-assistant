# Data sets with certified answers: the Statistical Reference Datasets of NIST, Standard Reference Database 140,
# https://www.itl.nist.gov/div898/strd/. They were made to show how many digits a program gets right.
#
#     Rscript 10_nist.R [folder]
#
# The files belong to NIST and are not part of this package. The script gets them from nist.gov into `folder`
# (default: a temporary one), reads the certified values in them, calculates the same with R and counts the digits
# that R and SAYVIQ (../program/nist.csv) have in common with the certified values.
folder <- commandArgs(trailingOnly = TRUE); folder <- if (length(folder)) folder[1] else tempdir()
site <- "https://www.itl.nist.gov/div898/strd/"
sets <- rbind(data.frame(kind = "univ", where = "univ/data/", name = c("PiDigits", "Lottery", "Lew", "Mavro", "Michelso", paste0("NumAcc", 1:4)), degree = NA),
  data.frame(kind = "anova", where = "anova/", name = c("SiRstv", paste0("SmLs0", 1:9), "AtmWtAg"), degree = NA),
  data.frame(kind = "lls", where = "lls/data/LINKS/DATA/", name = c("Norris", "Pontius", "Longley", paste0("Wampler", 1:5), "Filip"), degree = c(1, 2, 0, 5, 5, 5, 5, 5, 10)))
program <- read.csv("../program/nist.csv", colClasses = c(program = "character")); number <- function(x) as.numeric(gsub("D", "E", x))
right <- function(got, certified) ifelse(got == certified, 15, pmin(15, pmax(0, round(-log10(abs(got - certified) / ifelse(certified == 0, 1, abs(certified))), 1))))
out <- list()
for (i in seq_len(nrow(sets))) { set <- sets[i, ]; file <- file.path(folder, paste0(set$name, ".dat")); if (!file.exists(file)) download.file(paste0(site, set$where, set$name, ".dat"), file, quiet = TRUE, mode = "wb")
  text <- readLines(file, warn = FALSE); d <- read.table(text = text[61:length(text)]); mine <- program[program$dataset == set$name, ]; times <- mine$times[1]
  if (set$kind == "univ") { last <- function(what) number(sub(" *[(]exact[)] *", "", sub(".*: *", "", grep(what, text, value = TRUE)[1]))); certified <- c(mean = last("Sample Mean"), sd = last("Sample Standard Deviation")); r <- c(mean = mean(d[[1]]), sd = sd(d[[1]])) }
  else if (set$kind == "anova") { f <- strsplit(trimws(grep("^Between", text, value = TRUE)), " +")[[1]]; certified <- c(F = number(tail(f, 1)), r2 = number(sub(".*R-Squared *", "", grep("Certified R-Squared", text, value = TRUE)))); a <- anova(lm(d[[2]] ~ factor(d[[1]]))); r <- c(F = a[1, "F value"], r2 = a[1, 2] / sum(a[, 2])) }
  else { b <- do.call(rbind, strsplit(trimws(grep("^ +B[0-9]+ +", text, value = TRUE)), " +")); x <- if (set$degree) sapply(seq_len(set$degree), function(k) d[[2]]^k) else as.matrix(d[-1]); k <- seq_len(nrow(b)) - 1
    m <- lm.fit(cbind(1, x), d[[1]], tol = 1e-12); p <- nrow(b); n <- nrow(d); s <- sqrt(sum(m$residuals^2) / (n - p)) * sqrt(diag(chol2inv(m$qr$qr[, seq_len(p)])))
    certified <- setNames(c(number(b[, 2]), number(b[, 3])), c(paste0("b", k), paste0("se", k))); r <- setNames(c(m$coefficients, if (m$rank == p) s else rep(NA, p)), names(certified))
    # Rows given to the program twice or three times keep b and make every standard error smaller by a known factor.
    scale <- sqrt((n - p) / (times * n - p)) }
  got <- setNames(suppressWarnings(as.numeric(mine$program)), mine$quantity)[names(certified)]; if (set$kind == "lls") got <- got / ifelse(grepl("^se", names(certified)), scale, 1)
  if (set$kind == "lls") { part <- function(v) c(b = min(right(v, certified)[grepl("^b", names(certified))]), se = if (any(certified[grepl("^se", names(certified))] > 0)) min(right(v, certified)[grepl("^se", names(certified)) & certified > 0]) else NA); mine_right <- part(got); r_right <- part(r) } else { mine_right <- right(got, certified); r_right <- right(r, certified) }
  out[[i]] <- data.frame(dataset = set$name, quantity = names(mine_right), digits_R = unname(r_right), digits_SAYVIQ = unname(mine_right), note = if ("refused" %in% mine$quantity) "refused as collinear: see the documentation" else if (isTRUE(times > 1)) paste("rows given", times, "times") else "") }
out <- do.call(rbind, out); print(out, row.names = FALSE, right = FALSE); write.csv(out, "nist_digits.csv", row.names = FALSE, na = "")
