# Shared setup for all figures. Run every script from the repository root, e.g.
#   source("r-scripts/01_trend_by_paradigm.R")
# Input: fulltext/final/included_studies.csv (made by fulltext/final/merge_final.py)

pkgs <- c("readr", "dplyr", "tidyr", "ggplot2", "stringr", "forcats", "scales")
missing <- setdiff(pkgs, rownames(installed.packages()))
if (length(missing)) install.packages(missing)
invisible(lapply(pkgs, library, character.only = TRUE))

dat_all <- read_csv("fulltext/final/included_studies.csv", show_col_types = FALSE)
# Eligibility already restricts publication year to 2015-2025 (later issue years excluded as E8)
dat <- dat_all |> filter(year >= 2015, year <= 2025)
message(nrow(dat), " included studies plotted (", nrow(dat_all) - nrow(dat), " outside 2015-2025 left out)")

dir.create("figures", showWarnings = FALSE)

# one row per value of a multi-valued field ("fMRI; sMRI")
explode <- function(df, col) {
  df |> separate_rows({{ col }}, sep = ";\\s*") |> filter(!is.na({{ col }}), {{ col }} != "")
}

lab_paradigm <- c(classical_ML = "Classical ML", deep_learning = "Deep learning", hybrid = "Hybrid")
# palette "ocean breeze": #BFDFD2 #51999F #4198AC #7BC0CD #DBCB92 #ECB66C #EA9E58 #ED8D5A
pal8 <- c(mint = "#BFDFD2", teal = "#51999F", blue = "#4198AC", sky = "#7BC0CD",
          sand = "#DBCB92", amber = "#ECB66C", apricot = "#EA9E58", coral = "#ED8D5A")
pal_paradigm <- c("Classical ML" = "#4198AC", "Deep learning" = "#ED8D5A", "Hybrid" = "#ECB66C")
pal_task <- c("Classification" = "#4198AC", "Outcome prediction" = "#ED8D5A", "Severity regression" = "#7BC0CD",
              "Segmentation" = "#ECB66C", "Detection / localisation" = "#51999F", "Subtyping" = "#DBCB92",
              "Feature extraction" = "#BFDFD2")
grad_cool <- c("#F2F8F6", "#BFDFD2", "#7BC0CD", "#4198AC")   # heatmap
grad_warm <- c("#DBCB92", "#ECB66C", "#EA9E58", "#ED8D5A")   # map
lab_category <- c(NDD = "NDD", NDD_OUTCOME = "NDD outcome", CBM = "CBM", IEM = "IEM")
lab_modality <- c(sMRI = "sMRI", fMRI = "fMRI", dMRI = "dMRI", MRS = "MRS", PET = "PET", CT = "CT",
                  cranial_US = "Cranial US", fetal_US = "Fetal US", fetal_MRI = "Fetal MRI", fNIRS = "fNIRS",
                  other = "Other")
lab_task <- c(classification = "Classification", outcome_prediction = "Outcome prediction",
              severity_regression = "Severity regression", segmentation = "Segmentation",
              detection_localisation = "Detection / localisation", subtyping = "Subtyping",
              feature_extraction = "Feature extraction")

theme_paper <- theme_classic(base_size = 10) +
  theme(axis.text = element_text(colour = "black"), legend.key.size = unit(0.4, "cm"),
        plot.title = element_blank(), strip.background = element_blank(),
        strip.text = element_text(face = "bold"))

save_fig <- function(p, name, width, height) {
  ggsave(file.path("figures", paste0(name, ".png")), p, width = width, height = height, units = "cm", dpi = 300)
  ggsave(file.path("figures", paste0(name, ".pdf")), p, width = width, height = height, units = "cm")
}
