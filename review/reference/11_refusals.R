# Where the program refuses to calculate (../program/refusals.csv): what R does with the same data.
#
#     Rscript 11_refusals.R          prints a line for each case and writes refusals.csv
source("common.R"); near <- read("collinear.csv"); apart <- read("separated.csv"); missing <- read("missing.csv")
said <- character(); tell <- function(case, text) { said[case] <<- text; cat(case, ": ", text, "\n", sep = "") }
heard <- function(expression) { found <- character(); withCallingHandlers(value <- expression, warning = function(w) { found <<- c(found, conditionMessage(w)); invokeRestart("muffleWarning") }); list(value = value, warnings = unique(found)) }
short <- function(x) formatC(x, digits = 3, format = "g")
tell("DES-90", paste0("mean(numeric()) is ", mean(missing$nothing, na.rm = TRUE), "; there is nothing to describe."))
weeks <- read("small_ties.csv")[paste0("week", 1:3)]; f <- try(factanal(weeks, 1), silent = TRUE)
tell("OMG-90", if (inherits(f, "try-error")) paste("factanal stops:", trimws(sub(".*: *\n?", "", as.character(f)))) else paste0("factanal gives a model of 12 people with the uniquenesses ", paste(short(f$uniquenesses), collapse = ", "), if (any(f$uniquenesses < .006)) "; one is at its limit (a Heywood case)." else "; the program asks for 30 people."))
tell("COR-90", paste("cor.test stops:", conditionMessage(attr(try(cor.test(missing$first_half, missing$second_half), silent = TRUE), "condition"))))
e <- resid(lm(x ~ double, near)); tell("PAR-90", paste0("what lm leaves of x is rounding (largest residual ", short(max(abs(e))), "); a correlation of it means nothing."))
for (case in c("REG-90", "REG-91")) { m <- lm(as.formula(paste("y ~ x +", if (case == "REG-90") "double" else "almost")), near); tell(case, paste0("lm gives the second predictor no coefficient (", names(coef(m))[3], " = ", coef(m)[[3]], ") and calculates without it.")) }
d <- read("sample_ancova_interaction.csv"); a <- anova(lm(wellbeing ~ age + group, d), lm(wellbeing ~ age * group, d)); tell("ANC-90", paste0("lm calculates it; the slopes differ between the groups, F(", a[2, "Df"], ", ", a[2, "Res.Df"], ") = ", short(a[2, "F"]), ", p = ", short(a[2, "Pr(>F)"]), "."))
large <- function(case, formula) { g <- heard(glm(formula, binomial, apart)); b <- summary(g$value)$coefficients; tell(case, paste0("glm warns (", paste(sub(".*: ", "", g$warnings), collapse = "; "), ") and gives b = ", short(b[nrow(b), 1]), " with SE = ", short(b[nrow(b), 2]), "; a larger number of steps gives a larger b.")) }
large("LGT-90", passed_by_hours ~ hours); large("LGT-91", passed ~ part + other)
g <- glm(passed ~ hours + course, binomial, apart); b <- summary(g)$coefficients; tell("LGM-90", paste0("glm gives courseC b = ", short(b["courseC", 1]), " with SE = ", short(b["courseC", 2]), " and no warning; the likelihood grows without end in that direction."))
file <- file("refusals.csv", "wb"); writeLines(c("case,in_R", paste0(names(said), ",\"", gsub("\"", "\"\"", said), "\"")), file, sep = "\n"); close(file)
