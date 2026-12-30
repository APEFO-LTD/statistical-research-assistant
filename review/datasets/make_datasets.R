# The invented data of the review package that the program's own examples do not
# have: small samples with ties, empty cells, unequal spreads, missing values,
# separation, collinearity, awkward units, and tables whose answer is known by
# construction. Nobody was asked anything: every value is typed here or drawn from
# a fixed seed.
#
#     Rscript make_datasets.R [folder]        writes the files (default: this folder)

RNGkind("Mersenne-Twister", "Inversion", "Rejection")
folder <- commandArgs(trailingOnly = TRUE); folder <- if (length(folder)) folder[1] else "."
# The shortest decimal number that is read back as the same number.
shortest <- function(x) { out <- formatC(x, digits = 15, format = "g", width = 1)
  for (d in 16:17) { off <- !is.na(x) & suppressWarnings(as.numeric(out)) != x; out[off] <- formatC(x[off], digits = d, format = "g", width = 1) }
  trimws(out) }
save <- function(data, name) {
  text <- data; for (v in names(text)) if (is.numeric(text[[v]])) text[[v]] <- ifelse(is.na(data[[v]]), "", shortest(data[[v]]))
  text[is.na(text)] <- ""; file <- file(file.path(folder, name), "wb"); on.exit(close(file))
  writeLines(c(paste(names(text), collapse = ","), do.call(paste, c(text, sep = ","))), file, sep = "\n")
}

# ---- small_ties.csv: 12 people, ties in every ordinal variable, changes of zero
save(data.frame(
  person = 1:12, group3 = rep(c("a", "b", "c"), c(2, 4, 6)), group2 = rep(c("x", "y"), c(5, 7)),
  answer = c(2, 3, 3, 3, 4, 2, 5, 4, 4, 5, 5, 4),
  before = c(3, 4, 2, 5, 4, 3, 4, 2, 5, 3, 4, 4), after = c(4, 3, 3, 5, 6, 3, 6, 4, 4, 5, 4, 7),
  seconds = c(12.1, 14.7, 9.8, 11.3, 15.2, 18.4, 13.9, 20.6, 17.1, 16.5, 19.3, 21.8),
  week1 = c(2, 3, 1, 4, 2, 3, 2, 1, 3, 2, 3, 2), week2 = c(3, 3, 2, 4, 3, 4, 2, 3, 4, 2, 3, 3),
  week3 = c(4, 3, 3, 5, 3, 4, 3, 3, 5, 4, 2, 4)), "small_ties.csv")

# ---- counts.csv: 40 people, cells with nobody
# healed: 0 of 20 in arm A, 5 of 20 in arm B. before/after: 6 change to yes, none back.
# colour: red 25, blue 15; green was possible and nobody chose it. always: yes from all.
save(data.frame(
  person = 1:40, arm = rep(c("A", "B"), each = 20), healed = c(rep("no", 20), rep(c("yes", "no"), c(5, 15))),
  before = rep(c("yes", "no", "no"), c(10, 6, 24)), after = rep(c("yes", "yes", "no"), c(10, 6, 24)),
  colour = rep(c("red", "blue"), c(25, 15)), always = "yes",
  site = rep(c("north", "south", "east", "west"), c(17, 13, 6, 4)),
  stage = c(rep(c("early", "middle", "late"), c(9, 5, 3)), rep(c("early", "middle", "late"), c(4, 6, 3)),
            rep(c("early", "middle", "late"), c(1, 2, 3)), rep(c("early", "middle", "late"), c(0, 1, 3)))), "counts.csv")

# ---- unequal.csv: the smallest group has the largest spread; a skewed variable; one slip of the keyboard
set.seed(501); n <- c(small = 8, middle = 20, large = 60); group <- rep(names(n), n)
y <- round(rnorm(sum(n), c(small = 54, middle = 51, large = 50)[group], c(small = 12, middle = 4, large = 1.5)[group]), 2)
typed <- y; typed[40] <- y[40] * 10
save(data.frame(person = seq_along(y), group, pair = ifelse(group == "middle", NA, group), y,
                skewed = round(exp(rnorm(sum(n), c(small = 1, middle = .6, large = .4)[group], .9)), 2), typed), "unequal.csv")

# ---- missing.csv: values that are missing where another variable is high, a column with nothing, two halves
set.seed(502); x <- round(rnorm(80, 50, 10), 1); y <- round(.6 * x + rnorm(80, 10, 8), 1); z <- round(rnorm(80, 5, 2), 1)
y[order(x, decreasing = TRUE)[1:25]] <- NA; z[sample(80, 10)] <- NA
save(data.frame(person = 1:80, x, y, z, nothing = NA_real_, first_half = c(round(rnorm(40), 2), rep(NA, 40)),
                second_half = c(rep(NA, 40), round(rnorm(40), 2)), group = ifelse(1:80 %in% c(7, 22, 61), NA, rep(c("p", "q"), 40))), "missing.csv")

# ---- separated.csv: hours decides who passed; course C lost nobody; both together decide where one does not
set.seed(503); hours <- round(runif(60, 0, 20), 1); hours[hours == 10] <- 10.1
course <- rep(c("A", "B", "C"), each = 20); chance <- as.integer(runif(60) < plogis(-1 + .12 * hours)); chance[course == "C"] <- 1L
part <- round(runif(60, 0, 10), 1); other <- round(10 - part + ifelse(chance == 1, 1, -1) * runif(60, .5, 4), 1)
save(data.frame(person = 1:60, hours, passed_by_hours = as.integer(hours > 10), course, passed = chance, part, other,
                noise = round(rnorm(60), 2)), "separated.csv")

# ---- collinear.csv: double is 2 x + 3 exactly, almost is x but for the seventh decimal
set.seed(504); x <- round(rnorm(60, 20, 5), 2); free <- round(rnorm(60, 0, 3), 2)
save(data.frame(person = 1:60, x, double = 2 * x + 3, almost = x + round(rnorm(60), 1) * 1e-6, near = round(x + rnorm(60, 0, .25), 2),
                free, y = round(4 + 1.5 * x - free + rnorm(60, 0, 4), 2)), "collinear.csv")

# ---- units.csv: the same measurement in awkward units, and a year (its zero is 2,000 years away)
set.seed(505); n <- 240; group <- rep(c("new", "old"), n / 2); y <- round(rnorm(n, ifelse(group == "new", 52, 49), 8), 1); x <- round(.4 * y + rnorm(n, 0, 6), 1)
year <- sample(2012:2024, n, TRUE); passed <- as.integer(runif(n) < plogis(ifelse(group == "new", .28, .05) * (year - 2018) + ifelse(group == "new", .2, -.3)))
save(data.frame(person = 1:n, group, y, y_shifted = 1e9 + y, y_tiny = y * 1e-9, y_huge = y * 1e12, x, year, passed), "units.csv")

# ---- paths.csv: x, two mediators, a moderator, a 0/1 covariate and an outcome, with a few gaps
set.seed(507); n <- 200; x <- rnorm(n, 10, 2); w <- rnorm(n, 5, 1.5); female <- rbinom(n, 1, .55)
m1 <- 2 + .5 * x + .3 * w + .10 * (x - 10) * (w - 5) + .4 * female + rnorm(n, 0, 1.5); m2 <- 8 - .3 * x + rnorm(n, 0, 2)
y <- 5 + .3 * x + .6 * m1 - .4 * m2 + .2 * w + .12 * (m1 - 8) * (w - 5) + .5 * female + rnorm(n, 0, 2)
paths <- data.frame(person = 1:n, x = round(x, 2), m1 = round(m1, 2), m2 = round(m2, 2), w = round(w, 2), female, y = round(y, 2))
paths[cbind(c(12, 55, 90, 141, 141, 188), c(2, 7, 3, 4, 7, 5))] <- NA
save(paths, "paths.csv")

# ---- clustered.csv: 12 classes of 10, the method was given to whole classes. The program cannot see this.
set.seed(508); class <- rep(sprintf("class_%02d", 1:12), each = 10); level <- rep(rnorm(12, 0, 5), each = 10)
save(data.frame(pupil = 1:120, class, method = rep(c("new", "usual"), each = 60), score = round(60 + level + rnorm(120, 0, 8), 1)), "clustered.csv")

# ---- constructed.csv: the answers follow from how the numbers are made, without any calculation by a program
# even: 10000000.2 once, then 10000000.1 and 10000000.3 alternately: mean 10000000.2, SD 0.1 (after Simon & Lesage, 1989).
save(data.frame(even = c(10000000.2, rep(c(10000000.1, 10000000.3), 500))), "constructed_mean.csv")
# five groups of 20, value = offset + group / 10 +- 0.1: F(4, 95) = 47.5 and eta squared = 2 / 3 with every offset.
g <- rep(1:5, each = 20); v <- g / 10 + rep(c(-.1, .1), 50)
save(data.frame(group = paste0("g", g), plain = v, plus_million = 1e6 + v, plus_billion = 1e9 + v), "constructed_groups.csv")
# y = 1 + x + x^2 + x^3 + x^4 + x^5 for x = 0 ... 34: every coefficient is 1 and nothing is left over (after Wampler, 1970).
x <- 0:34; powers <- sapply(1:5, function(k) x^k)
save(setNames(data.frame(powers, 1 + rowSums(powers)), c("x1", "x2", "x3", "x4", "x5", "y")), "constructed_powers.csv")
