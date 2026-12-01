# About the Data → Market concentration (HHI), draft

*Provisional: as of 1 Dec 2026 only 75 of 195 ownership spells are source-verified. Every HHI row carries `owner_verified_share`. Code: `notebooks/mike/01_hhi.qmd`.*

We measure ownership concentration in each market area with the Herfindahl-Hirschman Index:

$$HHI_{a,t} = \sum_{f} s_{f,a,t}^2,$$

Here $s_{f,a,t}$ is parent company $f$'s share of market area $a$ in fiscal year $t$. With shares as fractions, HHI runs from near 0 (many small firms) to 1 (one firm). With shares in percent, the same index runs from 0 to 10,000; that is the scale the U.S. DOJ/FTC 2023 Merger Guidelines use. Under those guidelines a market above 1,800 is "highly concentrated", and one between 1,000 and 1,800 is "moderately concentrated". We report HHI on the 0-10,000 scale so these bands apply directly; the 0-1 value is the 0-10,000 value divided by 10,000.

**Share basis.** The NGCB publishes blackjack win by market area, not by casino, so per-casino blackjack revenue isn't available. Instead, we use each property's pit-game floor area, in square feet, from NGCB report TL101 (fiscal years 1995-2025). Pit floor area includes blackjack, craps, roulette and baccarat tables. It is a measure of table-game capacity rather than of blackjack revenue: two casinos with the same pit area can win very different amounts. As a sensitivity check we recompute HHI using total casino floor area. Summed over properties, pit square footage equals the NGCB statewide total in every year, so every licensed property is included.

**Ownership timing.** Each property is linked to its parent company through dated ownership spells (start and end month), so mergers and sales change HHI in the year they close. The owner for a fiscal year (July-June) is the one in place on 1 January of that year. Properties under the same parent count as one firm. HHI is therefore annual; it changes when a deal closes, not month to month.

**Areas.** We use the NGCB's non-overlapping market areas only, so no casino is counted in both a county total and one of its sub-areas. Each property is assigned to an area from its NGCB reporting district.

**Robustness.** HHI from pit floor area and HHI from total casino floor area agree closely: across area-years r = 0.92 (Pearson) and 0.96 (Spearman), and the ranking of areas by mean HHI has Spearman ρ = 0.93.

**H2 split.** For each area we take its mean HHI over FY2000–FY2025. The median is taken across the nine eligible areas whose ownership is mapped (median HHI ≈ 2,000), and an area is "above median" if its mean HHI is strictly greater. Four areas are above: Sparks, Boulder Strip, North Las Vegas and South Shore Lake Tahoe. The median area itself (Laughlin) counts as below.

**Limitations.**
1. Pit floor area is a proxy for blackjack market share, not a measure of it.
2. In rural areas the parent companies have not been mapped, so each casino is treated as its own firm. HHI there reflects the number of casinos, not real ownership, and these areas are excluded from H2.
3. Joint ventures are treated as one firm.
4. Ownership dates come from licensing records and news reports and may be off by a few months.
5. With about a dozen market areas, the comparison between high-HHI and low-HHI areas (H2) has little power, and it cannot separate concentration from everything else that differs between, say, the Strip and Laughlin.
