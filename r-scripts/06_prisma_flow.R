# PRISMA 2020 flow diagram (databases only), numbers from fulltext/final/prisma_counts_all.json
source("r-scripts/00_setup.R")
if (!requireNamespace("jsonlite", quietly = TRUE)) install.packages("jsonlite")
pc <- jsonlite::fromJSON("fulltext/final/prisma_counts_all.json")
f <- function(x) format(x, big.mark = ",")

reason_lab <- c(E1_NOT_AI = "Not an AI model", E2_NOT_NEUROIMAGING = "No quantitative brain imaging",
                E3_NOT_PAEDIATRIC = "Not paediatric", E4A_ACQUIRED_INJURY = "Acquired brain injury",
                E4B_EPILEPSY_NO_DEV_CAUSE = "Epilepsy without developmental cause", E4C_CEREBRAL_PALSY = "Cerebral palsy",
                E4D_PSYCHIATRIC_NON_NDD = "Psychiatric disorder (non-NDD)", E4E_NO_TARGET_DISORDER = "No target disorder",
                E4F_OTHER_CONDITION = "Other condition", E5_PUBLICATION_TYPE = "Publication type",
                E6_ANIMAL = "Animal study", E7_NOT_ENGLISH = "Not in English", E8_PUBLISHED_AFTER_2025 = "Published after 2025",
                NOT_CODED = "Not coded")
ftr <- sort(unlist(pc$ft_excluded_by_reason), decreasing = TRUE)
ft_txt <- paste0(reason_lab[names(ftr)], " (n = ", f(ftr), ")", collapse = "\n")
cat_lab <- c(NDD = "NDD", NDD_OUTCOME = "NDD outcome", CBM = "CBM", IEM = "IEM")
inc <- unlist(pc$included_by_category)[names(cat_lab)]

boxes <- tibble::tribble(
  ~x,  ~y,   ~w,  ~h,  ~side, ~label,
  3.6, 10.0, 4.6, 1.4, FALSE, paste0("Records identified from databases (n = ", f(pc$identified_total), ")\n",
                                     paste0(names(pc$identified), " (n = ", f(unlist(pc$identified)), ")", collapse = "\n")),
  9.2, 10.0, 5.0, 1.0, TRUE,  paste0("Records removed before screening:\nDuplicates (n = ", f(pc$duplicates_removed), ")"),
  3.6, 8.1,  4.6, 0.7, FALSE, paste0("Records screened (title/abstract)\n(n = ", f(pc$screened), ")"),
  9.2, 8.1, 5.0, 0.7, TRUE,  paste0("Records excluded\n(n = ", f(pc$ta_excluded), ")"),
  3.6, 6.6,  4.6, 0.7, FALSE, paste0("Reports sought for retrieval\n(n = ", f(pc$sought), ")"),
  9.2, 6.6, 5.0, 1.1, TRUE,  paste0("Reports not retrieved (n = ", f(pc$not_retrieved + pc$unreadable), ")\nNot available (n = ",
                                     f(pc$not_retrieved), ")\nImage-only PDF (n = ", f(pc$unreadable), ")"),
  3.6, 5.0,  4.6, 0.7, FALSE, paste0("Reports assessed for eligibility\n(n = ", f(pc$assessed), ")"),
  9.2, 4.3, 5.0, 3.0, TRUE,  paste0("Reports excluded (n = ", f(pc$ft_excluded), ")\n", ft_txt),
  3.6, 1.6,  4.6, 1.4, FALSE, paste0("Studies included in review (n = ", f(pc$included), ")\n",
                                     paste0(cat_lab, " (n = ", f(inc), ")", collapse = "\n"))
)
phases <- tibble::tribble(~ymin, ~ymax, ~label,
                          9.2, 10.8, "Identification", 2.6, 8.6, "Screening", 0.8, 2.4, "Included")
arrows <- tibble::tribble(~x, ~y, ~xend, ~yend,
  3.6, 9.3, 3.6, 8.45,  5.9, 10.0, 6.7, 10.0,  3.6, 7.75, 3.6, 6.95,  5.9, 8.1, 6.7, 8.1,
  3.6, 6.25, 3.6, 5.35, 5.9, 6.6, 6.7, 6.6,    3.6, 4.65, 3.6, 2.3,  5.9, 5.0, 6.7, 5.0)

p <- ggplot() +
  geom_rect(data = phases, aes(xmin = 0.3, xmax = 0.8, ymin = ymin, ymax = ymax), fill = "#4198AC") +
  geom_text(data = phases, aes(x = 0.55, y = (ymin + ymax) / 2, label = label), angle = 90, colour = "white",
            fontface = "bold", size = 3) +
  geom_rect(data = boxes, aes(xmin = x - w / 2, xmax = x + w / 2, ymin = y - h / 2, ymax = y + h / 2,
                              colour = side), fill = "white", linewidth = 0.5) +
  geom_text(data = boxes, aes(x = x, y = y, label = label), size = 2.6, lineheight = 0.95) +
  geom_segment(data = arrows, aes(x = x, y = y, xend = xend, yend = yend),
               arrow = arrow(length = unit(0.15, "cm"), type = "closed"), linewidth = 0.4) +
  scale_colour_manual(values = c(`FALSE` = "#4198AC", `TRUE` = "#ED8D5A"), guide = "none") +
  coord_cartesian(xlim = c(0.2, 11.8), ylim = c(0.7, 10.8), expand = FALSE) +
  theme_void()

save_fig(p, "fig_prisma_flow", 18, 19)
