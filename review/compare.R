# Puts the numbers of SAYVIQ (program/) next to the reference values made by R (reference/).
#
#     Rscript compare.R           in this folder; writes comparison_again.csv
#
# A number agrees when it differs from the reference value by no more than `within`, which the
# reference script states with every value. `digits` is the number of leading digits the two have
# in common, as McCullough (1998) counts them (15 is the most that is shown). A number that has no
# partner on the other side is a difference too; the few that mean nothing in their case, such as the
# p-value of rounding errors, are named with the reason in the column `how`. This is a comparison of numbers, no judgement
# of the methods.

if (!l10n_info()[["UTF-8"]]) invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))          # names with a multiplication sign
table <- function(file) read.csv(file, fileEncoding = "UTF-8", stringsAsFactors = FALSE, colClasses = "character")
program <- table("program/results.csv")
reference <- do.call(rbind, lapply(sort(list.files("reference", "^results_.*[.]csv$", full.names = TRUE)), table))
both <- merge(program, reference, by = c("case", "quantity"), all = TRUE, sort = FALSE)
p <- as.numeric(both$program); r <- as.numeric(both$reference); away <- abs(p - r)
both$difference <- formatC(p - r, digits = 3, format = "g"); both$digits <- ifelse(away == 0, 15, pmin(15, floor(ifelse(r == 0, -log10(away), -log10(away / abs(r))))))
both$agrees <- ifelse(!is.na(both$how) & both$reference == "", "not defined", ifelse(is.na(p) | is.na(r), "no partner", ifelse(away <= as.numeric(both$within), "yes", "NO")))
place <- order(match(both$case, unique(c(program$case, reference$case))), match(paste(both$case, both$quantity), paste(program$case, program$quantity)))
both <- both[place, c("case", "quantity", "program", "reference", "difference", "within", "digits", "agrees", "how")]
write.csv(both, "comparison_again.csv", row.names = FALSE, na = "", fileEncoding = "UTF-8")
bad <- both[both$agrees %in% c("NO", "no partner"), ]
cat(nrow(both), "numbers of", length(unique(both$case)), "cases;", sum(both$agrees == "yes"), "agree,", sum(both$agrees == "NO"), "differ,",
    sum(both$agrees == "no partner"), "have no partner,", sum(both$agrees == "not defined"), "mean nothing in their case (see how)\n")
if (nrow(bad)) { print(head(bad[c("case", "quantity", "program", "reference", "within", "agrees")], as.numeric(Sys.getenv("SHOW", "60"))), row.names = FALSE, right = FALSE); quit(status = 1) }
