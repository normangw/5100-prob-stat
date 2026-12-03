# Figure captions (draft)

All values are blackjack win per game per day, inflation-adjusted to December 2025 dollars with CPI-U, unless stated otherwise. The figures are in `reports/figures/`, made by `notebooks/mike/02_viz.qmd`.

**Fig 1. Take by market area, 2000-2026** (`fig01_take_timeline.html` / `.png`; Plotly).
Report: Results, first figure. Slides: headline slide.
The Las Vegas Strip earns about 2.3 times as much per blackjack table per day as the next-highest market (median about $2,450 vs about $1,050 for South Shore Lake Tahoe). That gap has held for the whole period. Every market dips during the Great Recession and the COVID closure. On the Strip the post-2021 rebound briefly passed its 2007 peak in real terms before easing back.

**Fig 2. Statewide take, 12-month rolling mean.**
Report: Results (trend). Slides: "has the take changed?"
In nominal dollars the statewide take per table roughly doubled, from about $870 to about $1,780 a day. After inflation it is about where it was in 2000, at about $1,700. The real series peaks in 2007 (about $2,000), falls about 30% by 2010-12, and hits its low just after the 2020 closure. It then spikes in 2022 and has since drifted back toward its long-run level.

**Fig 3. Seasonality: year × month heatmap.**
Report: Analysis, About the Data/EDA, or Appendix. Slides: optional.
Colour changes far more from one row (year) to the next than across a row (month). Most of the variation is year-to-year, with only a weak month-of-year pattern. The trend dominates the seasonal pattern; see `notebooks/01_ts_eda.qmd` for the decomposition. The two closure months (Apr-May 2020) are blank.

**Fig 4. Distribution by market area (supports H3).**
Report: Results, next to the H3 test. Slides: H3 slide.
The Strip's distribution barely overlaps any other market's. The other twelve markets cluster between about $550 and $1,050 median. South Shore Lake Tahoe and North Shore Lake Tahoe are the most volatile, with occasional negative months when players won. Each box has 319 months, but those months are autocorrelated, which is why H3 uses one value per area per period.

**Fig 5. Shock vs. other months, statewide (supports H1).**
Report: Results, next to the H1 test. Slides: H1 slide.
Median take was $1,658 in non-shock months and $1,557 in the 2008-09 crisis window. In Mar-Dec 2020 it was $1,305, with the Apr-May closure months excluded and the partial months (Mar, Jun 2020) divided by days open. The COVID drop is much clearer than the GFC drop, but it rests on only 8 months. The windows match `config.SHOCKS`, which differ from the NBER recession dates shaded in figs 1-2.

**Fig 6. HHI over time by market area** (`fig06_hhi_timeline`).
Report: Results, before H2. Slides: H2 slide.
Most of the nine markets with mapped ownership are "highly concentrated" under the 2023 DOJ/FTC guidelines (HHI above 1,800). The Strip is the clear exception before 2005. Its HHI rose from about 980 in FY2000 to about 1,220 after MGM bought Mirage Resorts, and to about 2,160 after the 2005 MGM–Mandalay and Harrah's–Caesars mergers. It has since drifted back to about 1,600. Ownership records are mostly unverified, so treat these levels as provisional.

**Fig 7. HHI vs. take by area (supports H2).** (`fig07_hhi_vs_take`)
Report: Results, next to the H2 test. Slides: H2 slide.
The four above-median-HHI markets (Sparks, Boulder Strip, North Las Vegas, South Shore Lake Tahoe) do not earn more per table than the less concentrated ones. The Strip, one of the least concentrated markets, earns by far the most. With nine areas, this is descriptive only; size, tourism mix and table limits differ far more across markets than ownership does.

**Not yet built:** fig 8 visitors/unemployment (LVCVA is annual only), fig 9 other table games (no data), figs 10–12 (teammates' saved outputs).
