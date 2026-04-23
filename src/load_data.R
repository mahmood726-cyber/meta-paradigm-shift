library(tools)

args <- commandArgs(trailingOnly = FALSE)
file_arg <- grep("^--file=", args, value = TRUE)
if (length(file_arg) == 0) {
  stop("Run this script with Rscript so the script path can be resolved.")
}

script_path <- normalizePath(sub("^--file=", "", file_arg[1]), winslash = "/", mustWork = TRUE)
project_root <- normalizePath(file.path(dirname(script_path), ".."), winslash = "/", mustWork = TRUE)
projects_root <- normalizePath(file.path(project_root, ".."), winslash = "/", mustWork = TRUE)
data_dir <- file.path(projects_root, "Pairwise70", "data")
output_dir <- file.path(project_root, "data")

if (!dir.exists(data_dir)) {
  stop(sprintf("Pairwise70 data directory not found at %s", data_dir))
}

if (!dir.exists(output_dir)) dir.create(output_dir, recursive = TRUE)

files <- list.files(data_dir, pattern = "\\.rda$", full.names = TRUE)
cat(sprintf("Found %d .rda files. Starting full-scale export...\n", length(files)))

for (f in files) {
  base_name <- file_path_sans_ext(basename(f))
  # Clear objects from previous load to maintain clean workspace
  rm(list = setdiff(ls(), c("f", "base_name", "files", "data_dir", "output_dir")))
  
  tryCatch({
    load(f)
    objs <- setdiff(ls(), c("f", "base_name", "files", "data_dir", "output_dir"))
    if (length(objs) > 0) {
      write.csv(get(objs[1]), file.path(output_dir, paste0(base_name, ".csv")), row.names = FALSE)
    }
  }, error = function(e) {
    cat(sprintf("Error processing %s: %s\n", base_name, e$message))
  })
}
cat("Full-scale export completed.\n")
