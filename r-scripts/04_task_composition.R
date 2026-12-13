# Relative composition of AI tasks within each disease category
source("r-scripts/00_setup.R")

n_cat <- dat |> count(category, name = "n_studies")
tc <- dat |>
  explode(task) |>
  distinct(id, category, task) |>
  count(category, task) |>
  left_join(n_cat, by = "category") |>
  mutate(cat_lab = factor(paste0(lab_category[category], "\n(n=", n_studies, ")"),
                          levels = paste0(lab_category[names(lab_category)], "\n(n=",
                                          n_cat$n_studies[match(names(lab_category), n_cat$category)], ")")),
         task = factor(lab_task[task], levels = lab_task))

p <- ggplot(tc, aes(cat_lab, n, fill = task)) +
  geom_col(position = "fill", width = 0.7) +
  scale_y_continuous(labels = percent, expand = c(0, 0)) +
  scale_fill_manual(values = pal_task, name = NULL) +
  labs(x = NULL, y = "Share of task mentions") +
  theme_paper

save_fig(p, "fig_task_composition", 14, 9)
