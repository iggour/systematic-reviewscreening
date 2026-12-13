# Rebuild every figure: Rscript r-scripts/run_all.R   (from the repository root)
for (f in sprintf("r-scripts/%s", c("01_trend_by_paradigm.R", "02_modality_task_bubble.R",
                                    "03_condition_task_heatmap.R", "04_task_composition.R", "05_country_map.R", "06_prisma_flow.R"))) {
  message("== ", f); source(f, local = new.env())
}
