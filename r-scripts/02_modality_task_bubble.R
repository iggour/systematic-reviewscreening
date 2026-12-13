# Imaging modality x AI task (a study counts once in every modality-task pair it reports)
source("r-scripts/00_setup.R")

mt <- dat |>
  explode(modality) |> explode(task) |>
  distinct(id, modality, task) |>
  count(modality, task) |>
  mutate(modality = factor(lab_modality[modality], levels = lab_modality),
         task = factor(lab_task[task], levels = rev(lab_task))) |>
  filter(!is.na(modality), !is.na(task))

p <- ggplot(mt, aes(modality, task)) +
  geom_point(aes(size = n), shape = 21, fill = "#7BC0CD", colour = "#4198AC", stroke = 0.2, alpha = 0.85) +
  geom_text(aes(label = n), size = 2.4) +
  scale_size_area(max_size = 14, guide = "none") +
  scale_x_discrete(drop = FALSE) +
  labs(x = "Imaging modality", y = NULL) +
  theme_paper + theme(axis.text.x = element_text(angle = 45, hjust = 1), panel.grid.major = element_line(colour = "grey92"))

save_fig(p, "fig_modality_task_bubble", 16, 10)
