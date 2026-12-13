# Annual number of included studies by AI paradigm, 2015-2025
source("r-scripts/00_setup.R")

trend <- dat |>
  filter(ai_paradigm %in% names(lab_paradigm)) |>
  count(year, ai_paradigm) |>
  complete(year = 2015:2025, ai_paradigm = names(lab_paradigm), fill = list(n = 0)) |>
  mutate(paradigm = factor(lab_paradigm[ai_paradigm], levels = lab_paradigm))

p <- ggplot(trend, aes(year, n, colour = paradigm)) +
  geom_line(linewidth = 0.8) +
  geom_point(size = 1.6) +
  scale_x_continuous(breaks = 2015:2025) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.05)), limits = c(0, NA)) +
  scale_colour_manual(values = pal_paradigm) +
  labs(x = "Publication year", y = "Number of studies", colour = NULL) +
  theme_paper + theme(legend.position = c(0.2, 0.85), axis.text.x = element_text(angle = 45, hjust = 1))

save_fig(p, "fig_trend_by_paradigm", 14, 9)
