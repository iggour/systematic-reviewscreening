# Country of the corresponding author
source("r-scripts/00_setup.R")
geo <- c("rnaturalearth", "rnaturalearthdata", "sf")
missing <- setdiff(geo, rownames(installed.packages()))
if (length(missing)) install.packages(missing)
invisible(lapply(geo, library, character.only = TRUE))

cn <- dat |>
  filter(!is.na(corresponding_country), corresponding_country != "") |>
  count(country = corresponding_country) |>
  mutate(country = recode(country, "United States" = "United States of America", "Turkey" = "Turkey",
                          "Hong Kong" = "China"))

world <- ne_countries(scale = "medium", returnclass = "sf") |> filter(admin != "Antarctica")
unmatched <- setdiff(cn$country, world$admin)
if (length(unmatched)) message("Countries not matched to the map (fix in recode): ", paste(unmatched, collapse = ", "))

map <- world |> left_join(cn, by = c("admin" = "country"))
p <- ggplot(map) +
  geom_sf(aes(fill = n), colour = "white", linewidth = 0.1) +
  coord_sf(crs = "+proj=robin") +
  scale_fill_gradientn(colours = grad_warm, trans = "log10", na.value = "grey92", name = "Studies") +
  theme_void(base_size = 10) + theme(legend.position = "right")

save_fig(p, "fig_country_map", 17, 9)
