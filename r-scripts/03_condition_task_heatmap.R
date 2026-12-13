# Target condition x AI task, grouped by disease category
source("r-scripts/00_setup.R")

ct <- dat |>
  explode(task) |>
  distinct(id, category, condition_group, task) |>
  count(category, condition_group, task) |>
  complete(nesting(category, condition_group), task = names(lab_task), fill = list(n = 0)) |>
  mutate(category = factor(lab_category[category], levels = lab_category),
         task = factor(lab_task[task], levels = lab_task))
order_cg <- dat |> count(condition_group) |> arrange(n) |> pull(condition_group)
ct <- ct |> mutate(condition_group = factor(condition_group, levels = order_cg))

p <- ggplot(ct, aes(task, condition_group, fill = ifelse(n > 0, n, NA))) +
  geom_tile(colour = "white", linewidth = 0.4) +
  geom_text(aes(label = ifelse(n > 0, n, "")), size = 2.4,
            colour = ifelse(ct$n > 150, "white", "black")) +
  scale_fill_gradientn(colours = grad_cool[-1], trans = "log10", na.value = "grey97", name = "Studies") +
  facet_grid(category ~ ., scales = "free_y", space = "free_y") +
  labs(x = NULL, y = NULL) +
  theme_paper + theme(axis.text.x = element_text(angle = 45, hjust = 1), axis.line = element_blank(),
                      axis.ticks = element_blank(), strip.text.y = element_text(angle = 0))

save_fig(p, "fig_condition_task_heatmap", 17, 12)
