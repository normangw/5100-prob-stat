Hypothesis Testing

All tests read `data/processed/blackjack_monthly.csv` (column `real_win_per_game_per_day`) and
`data/external/property_panel.csv`, the same tables as the EDA and time series notebooks.
Markets: the 13 non-overlapping NGCB areas with a median of at least 20 tables a month.

- H1: Paired t-test (Wilcoxon signed-rank as check) - take before and after the 2008 and COVID crises
- H3: Chi-square goodness of fit (exact binomial as check) - how many markets recovered
- H2: One-way ANOVA (Kruskal-Wallis, no-Strip ANOVA and a permutation test as checks) - ownership concentration (HHI) and take
- H4: Bootstrap confidence interval (t interval as comparison) - change in blackjack hold

Shared plot style: `R/slide_theme.R`. Slide-ready PNGs are written to `reports/figures/slides/`.
