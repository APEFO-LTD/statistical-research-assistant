# What the reference scripts share. They use R and its packages only: nothing of
# SAYVIQ is read, called or copied here. Each script reads the CSV files, does
# the calculation and keeps the numbers under the names of review/cases.json.

if (!l10n_info()[["UTF-8"]]) invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))          # names with a multiplication sign
if (nzchar(Sys.getenv("R_REFERENCE_LIB"))) .libPaths(c(.libPaths(), Sys.getenv("R_REFERENCE_LIB")))
here <- normalizePath(getwd())                       # run_all.R starts in this folder
folders <- file.path(here, c("../datasets", "../../examples"))

needs <- function(...) for (p in c(...)) if (!requireNamespace(p, quietly = TRUE))
  stop("Install the package first: install.packages(\"", p, "\")", call. = FALSE)

read <- function(name) {
  file <- file.path(folders, name); file <- file[file.exists(file)][1]
  read.csv(file, fileEncoding = "UTF-8-BOM", na.strings = "", check.names = FALSE, stringsAsFactors = FALSE)
}

kept <- list()
# values: a named vector. How: the function or formula. The program's number agrees
# when it differs by no more than `relative` of the value or, unless it is a p-value, by
# no more than `absolute`. `error` is for quantities with chance in them: the standard error of the
# difference between two runs, of which four are allowed.
keep <- function(case, how, values, relative = 1e-8, absolute = 1e-10, error = NULL, p_absolute = 1e-300) {
  values <- unlist(values); values <- values[!is.na(values)]
  if (is.null(error)) { small <- grepl("(^|[:_ ])p(_adjusted|_unadjusted|_uncorrected|_asymptotic|_raw)?$", names(values)); absolute <- ifelse(small, p_absolute, absolute) }          # a p of 1e-20 has to agree too
  within <- if (is.null(error)) pmax(relative * abs(values), absolute) else pmax(4 * rep_len(unlist(error), length(values)), absolute)
  kept[[length(kept) + 1]] <<- data.frame(case, quantity = names(values), reference = unname(values), within = unname(within), how)
}
# Numbers that mean nothing in a case (the p-value of rounding errors): named, with the reason, not compared.
undefined <- function(case, why, quantities) kept[[length(kept) + 1]] <<- data.frame(case, quantity = quantities, reference = NA, within = NA, how = why)
write_kept <- function(name) {
  all <- do.call(rbind, kept); none <- is.na(all$reference); digits <- function(x, n) ifelse(none, "", trimws(formatC(x, digits = n, format = "g", width = 1)))
  all$reference <- digits(all$reference, 17); all$within <- digits(all$within, 3)
  double <- duplicated(all[c("case", "quantity")]); if (any(double)) stop("kept twice: ", paste(all$case[double], all$quantity[double], collapse = "; "))
  quoted <- function(x) ifelse(grepl("[,\"]", x), paste0("\"", gsub("\"", "\"\"", x), "\""), x)
  file <- file(name, "wb"); on.exit(close(file))
  writeLines(enc2utf8(c(paste(names(all), collapse = ","), do.call(paste, c(lapply(all, quoted), sep = ",")))), file, sep = "\n", useBytes = TRUE)
  cat(name, ": ", nrow(all), " numbers of ", length(unique(all$case)), " cases\n", sep = "")
}
with_prefix <- function(prefix, values) setNames(values, paste0(prefix, ":", names(values)))
