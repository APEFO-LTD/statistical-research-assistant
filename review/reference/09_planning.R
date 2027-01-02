# How many people: power calculated from its definition. Base R, no package. The tests of counts are the exact ones:
# every possible sample gets its p-value and its chance, so the power goes up and down a little while people are added;
# the number wanted is the one from which on it stays at the goal.
source("common.R")
tails <- function(side) if (side == "two-sided") 2 else 1
t_power <- function(shift, df, side = "two-sided", alpha = .05) { cut <- qt(alpha / tails(side), df, lower.tail = FALSE); pt(cut, df, shift, lower.tail = FALSE) + (if (side == "two-sided") pt(-cut, df, shift) else 0) }
first <- function(power, goal, from) { n <- from; while (power(n) < goal) n <- n + 1; n }                                       # rises all the time
settled <- function(power, goal, from, to) { p <- sapply(from:to, power); stopifnot(tail(p, 50) >= goal); (from:to)[max(which(p < goal))] + 1 }          # goes up and down
plan <- function(case, how, people, recruit = people, ...) keep(case, how, c(setNames(people, paste0("people:", seq_along(people))), setNames(recruit, paste0("recruit:", seq_along(recruit))), ...), relative = 1e-7)

one <- function(n) t_power(5 / 12 * sqrt(n), n - 1); n <- first(one, .8, 2); plan("PLN-01", "non-central t with n - 1 df", n, ceiling(n / .9), power = one(n))
welch <- function(n, gap, s1, s2, ratio) { m <- ceiling(ratio * n); a <- s1^2 / n; b <- s2^2 / m; t_power(gap / sqrt(a + b), (a + b)^2 / (a^2 / (n - 1) + b^2 / (m - 1))) }
f <- function(n) welch(n, 5, 8, 14, 2); n <- first(f, .9, 2); plan("PLN-02", "non-central t with Welch's df at the assumed spreads", c(n, 2 * n), power = f(n))
dz <- 3 / sqrt(81 + 121 - 2 * .6 * 9 * 11); f <- function(n) t_power(dz * sqrt(n), n - 1, "one-sided"); n <- first(f, .8, 2); plan("PLN-03", "SD of the changes from the two spreads and r; non-central t", n, power = f(n))
# r in a normal population: given the values of x, the t of the slope is non-central; averaged over the chi-square of their spread.
exact_r <- function(rho, n) { cut <- qt(.975, n - 2); g <- function(s) sapply(s, function(one) { shift <- rho / sqrt(1 - rho^2) * sqrt(one); (pt(cut, n - 2, shift, lower.tail = FALSE) + pt(-cut, n - 2, shift)) * dchisq(one, n - 1) })
  integrate(g, qchisq(1e-13, n - 1), qchisq(1e-13, n - 1, lower.tail = FALSE), rel.tol = 1e-10, subdivisions = 500)$value }
f <- function(n) exact_r(.3, n); n <- first(f, .8, 60); stopifnot(f(60) < .8); plan("PLN-04", "integral of the non-central t over the spread of x", n, power = f(n))
means <- c(50, 52, 54, 58); f <- function(n) power.anova.test(4, n, between.var = var(means), within.var = 100)$power; n <- first(f, .8, 2); plan("PLN-05", "power.anova.test", rep(n, 4), power = f(n))
# p of the exact binomial test, two-sided: all counts that are not likelier than the observed one (as binom.test).
binomial_p <- function(n, p0) { d <- dbinom(0:n, n, p0); sapply(d, function(one) min(1, sum(d[d <= one * (1 + 1e-7)]))) }
share_power <- function(n, p0, p1) sum(dbinom(0:n, n, p1)[binomial_p(n, p0) <= .05])
stopifnot(all.equal(binomial_p(23, .3), sapply(0:23, function(x) binom.test(x, 23, .3)$p.value)))
f <- function(n) share_power(n, .5, .65); n <- settled(f, .8, 5, 400); plan("PLN-06", "every sample of n people, p as in binom.test", n, power = f(n))
# Fisher's test: for every total of successes the p of every table with that total.
fisher_power <- function(n, p1, p2) { sum(sapply(0:(2 * n), function(k) { a <- max(0, k - n):min(n, k); d <- dhyper(a, n, n, k); p <- sapply(d, function(one) sum(d[d <= one * (1 + 1e-7)])); sum((dbinom(a, n, p1) * dbinom(k - a, n, p2))[p <= .05]) })) }
f <- function(n) fisher_power(n, .6, .75); n <- settled(f, .8, 120, 260); stopifnot(f(119) < .8); plan("PLN-07", "every pair of samples, p as in fisher.test", c(n, n), power = f(n))
f <- function(n) power.prop.test(n = n, p1 = .6, p2 = .75)$power; n <- first(f, .8, 10); plan("PLN-08", "power.prop.test", c(n, n), power = f(n))
# McNemar's exact test: first how many people change, then how many of them in one direction.
change_power <- function(n, gained, lost) sum(sapply(1:n, function(k) dbinom(k, n, gained + lost) * share_power(k, .5, gained / (gained + lost))))
f <- function(n) change_power(n, .25, .10); n <- settled(f, .8, 60, 260); stopifnot(f(59) < .8); plan("PLN-09", "every number of changes and of gains among them, p as in binom.test", n, power = f(n))
f <- function(n) t_power(4 * sqrt(n / 2), 2 * n - 2); n <- first(f, .8, 2); plan("PLN-10", "non-central t with 2 n - 2 df", c(n, n), power = f(n))
root <- function(g, low, high) uniroot(g, c(low, high), tol = 1e-12)$root
plan("PLN-11", "non-central t, uniroot", c(64, 64), power = t_power(.4 * sqrt(32), 126), "detect:d" = root(function(d) t_power(d * sqrt(32), 126) - .8, .1, 2))
plan("PLN-12", "integral as in PLN-04, uniroot", 85, power = exact_r(.2, 85), "detect:r" = root(function(r) exact_r(r, 85) - .8, .1, .6))
plan("PLN-13", "every sample of 80 people, uniroot", 80, power = share_power(80, .5, .6), "detect:given" = .5, "detect:above" = root(function(p) share_power(80, .5, p) - .8, .51, .9), "detect:below" = root(function(p) share_power(80, .5, p) - .8, .1, .49))
# Precision: the interval that is to be expected.
half <- function(n) qt(.975, n - 1) * 10 / sqrt(n); n <- 2; while (half(n) > 2) n <- n + 1; plan("PLN-14", "half of the t interval; chance from pchisq of the spread", n, width = half(n), as_narrow = pchisq((n - 1) * (2 / half(n))^2, n - 1))
wilson <- function(p, n) sort(Re(polyroot(c(p^2, -2 * p - qnorm(.975)^2 / n, 1 + qnorm(.975)^2 / n))))          # the shares that a score test does not reject
f <- function(n) 100 * diff(wilson(.3, n)) / 2; n <- 2; while (f(n) > 5) n <- n + 1; plan("PLN-15", "half of Wilson's interval at the expected share", n, width = f(n))
f <- function(n) diff(tanh(atanh(.4) + c(-1, 1) * qnorm(.995) / sqrt(n - 3))) / 2; n <- 5; while (f(n) > .1) n <- n + 1; plan("PLN-16", "half of Fisher's interval at the expected r", n, width = f(n))
f <- function(n) { a <- wilson(.6, n); b <- wilson(.75, n); 100 * (sqrt((.6 - a[1])^2 + (b[2] - .75)^2) + sqrt((a[2] - .6)^2 + (.75 - b[1])^2)) / 2 }; n <- 2; while (f(n) > 10) n <- n + 1; plan("PLN-17", "half of Newcombe's interval at the expected shares", c(n, n), width = f(n))
write_kept("results_09_planning.csv")
