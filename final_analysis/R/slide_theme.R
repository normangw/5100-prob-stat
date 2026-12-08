# Shared plot style for the hypothesis and time series notebooks.
# One theme and one palette, so every figure in the report and the slides looks the same.
# Source it from a notebook with: source(file.path(root, "R/slide_theme.R"))

library(ggplot2)
library(scales)

# Palette (checked for color-blind separation): blue and orange carry the two main series
# or the two crises, gray is the neutral "other" category.
col_blue   <- "#257de0"
col_orange <- "#f47230"
col_gray   <- "#9c9c9c"
col_ink    <- "#2b2b2b"
col_band   <- "#f4723033"   # translucent orange for the Great Recession band
col_closed <- "#9c9c9c55"   # translucent gray for the COVID closure band

theme_slide <- function(base_size = 16) {
  theme_minimal(base_size = base_size, base_family = "Arial") +
    theme(
      plot.title = element_text(face = "bold", size = rel(1.15), colour = col_ink,
                                margin = margin(b = 6)),
      plot.subtitle = element_text(colour = "grey35", size = rel(0.85),
                                   margin = margin(b = 12), lineheight = 1.1),
      plot.caption = element_text(colour = "grey45", size = rel(0.6), hjust = 0,
                                  margin = margin(t = 12)),
      plot.title.position = "plot",
      plot.caption.position = "plot",
      axis.title = element_text(colour = "grey30", size = rel(0.85)),
      axis.text = element_text(colour = "grey30", size = rel(0.85)),
      panel.grid.minor = element_blank(),
      panel.grid.major = element_line(colour = "grey90", linewidth = 0.4),
      strip.text = element_text(face = "bold", size = rel(0.95), colour = col_ink, hjust = 0),
      legend.position = "top",
      legend.justification = "left",
      legend.title = element_blank(),
      legend.text = element_text(size = rel(0.85)),
      plot.margin = margin(16, 20, 12, 16)
    )
}
theme_set(theme_slide())

# Every slide figure is also written as a 16:9 PNG (3000 x 1688 px) for Canva.
save_slide <- function(plot, name, dir = file.path(root, "reports/figures/slides")) {
  dir.create(dir, showWarnings = FALSE, recursive = TRUE)
  ggsave(file.path(dir, paste0(name, ".png")), plot,
         width = 10, height = 5.625, dpi = 300, bg = "white")
  plot
}

# p-values: three decimals, or scientific notation when very small
fmt_p <- function(p) ifelse(p < 0.001, format(signif(p, 2), scientific = TRUE), sprintf("%.3f", p))

# Short source lines used under the charts
src_ngcb <- "Source: Nevada Gaming Control Board (blackjack, monthly); FRED CPI-U. Dec 2025 dollars."
src_fred <- "Source: FRED, Nevada unemployment rate (NVUR, seasonally adjusted)."
