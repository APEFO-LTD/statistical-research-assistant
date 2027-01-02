# Calculates every reference value again and compares:
#
#     Rscript run_all.R          in this folder; a minute or two
#
# R 4.1 or later, with the packages car, emmeans and GPArotation. No internet connection is needed; the comparison
# with the data sets of NIST (10_nist.R) needs one and is started by hand.
if (nzchar(Sys.getenv("R_REFERENCE_LIB"))) .libPaths(c(.libPaths(), Sys.getenv("R_REFERENCE_LIB")))
scripts <- sort(list.files(pattern = "^0[1-9]_.*[.]R$"))
failed <- character()
for (s in scripts) { cat("----", s, "\n"); if (system2(file.path(R.home("bin"), "Rscript"), s) != 0) failed <- c(failed, s) }
if (length(failed)) stop("stopped with an error: ", paste(failed, collapse = ", "))
cat("---- versions\n"); versions <- c(R = R.version.string, sapply(c("car", "emmeans", "GPArotation"), function(p) if (requireNamespace(p, quietly = TRUE)) as.character(packageVersion(p)) else "missing"))
writeLines(paste(names(versions), versions, sep = ": "), "versions.txt"); cat(readLines("versions.txt"), sep = "\n")
setwd(".."); quit(status = system2(file.path(R.home("bin"), "Rscript"), "compare.R"))
