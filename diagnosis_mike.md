# Diagnosis: Mike's part (visualization + HHI), 2026-11-30

Read-only pass over `main` (a1fc007) and every remote branch. Nothing was modified, committed or pushed.
Data was inspected in R 4.3.2 (readxl/dplyr). Inspection scripts were kept out of the repo.

## 1. What's been done

All 6 commits are **Norman's**. Zichen and Jason have no commits on any branch.

| Where | File | What it does | Runs? |
|---|---|---|---|
| main | `src/blackjack_take/config.py` | Sheet→area map, `LEAF_AREAS`, shock windows (GFC 2008-01..2009-12, COVID 2020-03..2020-12), `PERIODS`, alpha, seed | n/a |
| main | `src/blackjack_take/data/load.py` | `load_blackjack()`: reads TL040, closure zeros → NaN + `closed` flag, full monthly grid, `win_per_game_per_day = win/count/days_in_month`, `hold`, CPI-deflated `real_*` (Dec-2025 $). `period_means()`, `shock_split()` | **Not run**: needs `uv`, which isn't installed here (no Homebrew either). The CLAUDE.md says not to use the anaconda Python |
| main | `src/blackjack_take/data/hhi.py` | `hhi()` on the 0-10,000 scale (renormalises shares), `hhi_by_group()` sums to parent first | not run |
| main | `src/blackjack_take/data/ownership.py` | load/validate dated ownership spells, `owner_at()` | not run |
| main | `src/.../stats/hypothesis.py` | H1 Welch/MWU, H2 permutation, H3 ANOVA/KW, assumption-gated. **Scaffold functions only; nothing calls them, no results saved** | not run |
| main | `src/.../ts/diagnostics.py` | ADF/KPSS, STL, SARIMA pre-shock (placeholder order), CCF, ruptures breaks. **Scaffold only, no outputs** | not run |
| main | `tests/*.py` | loader, assumptions, ownership validator tests | not run |
| `origin/sqft-loader-property-master-draft` (3 commits, 2026-11-28, **unmerged**) | `load_sqft()`, `build_property_panel()`, `data/external/{ownership,property_master,property_panel,wikipedia_casinos_districts}.csv`, `README.md`, `needs_review.md` | Ownership draft + pit-sq-ft share basis (details in §3) | panel CSV is committed, so it is readable without running code |
| same branch | `CLAUDE.md` | Adds **"Analysis code is R in `.qmd` files only (no standalone `.R`)."** | — |
| `origin/blackjack-by-area-data`, `origin/remove-legacy-proxy` | — | already merged into main | — |

Other files: `notebooks/`, `reports/figures`, `reports/tables` and `data/{interim,processed}` are all empty.
The README provenance table is stale: it still says "blackjack-only: request pending", but that data is in.

## 2. NGCB blackjack data check (`data/raw/Copy of Device Summary … 11.19.26.xlsx`, TL040 "001 - Twenty One")

- 22 area sheets plus a `Report` cover sheet. Columns are `Period` (MM/YYYY), `Count`, `Drop` and `Win`. Every sheet runs **01/1995–09/2026** (381 months), except Churchill, which ends 01/2025.
- **Units:** Win is in whole dollars in every year. Statewide monthly median runs from $80M (1995) to $117M (2006), with no thousands break. Count is the number of games (tables), not units.
- **Win per game per day:** this isn't a column in the source. It is derived in `load_blackjack()` and divides by `days_in_month`. I spot-checked it by hand:
  - Strip 2008-12: 66,414,886 / 1,385 / 31 = **1,546.87**
  - Reno 2015-07: 3,257,421 / 206 / 31 = **510.09**
  - Statewide 2020-07: 53,965,181 / 1,768 / 31 = **984.62**
- **Area names:** one fixed sheet per area across all 31 years, so there are no renames or splits to reconcile. Hierarchy: Clark equals the sum of its 7 sub-areas (max diff 3e-8). Statewide exceeds the sum of the area sheets by up to $378k a month, because small counties (Mineral, Lyon, Humboldt, …) have no sheet. That is expected.
- **Gaps and duplicates:** no duplicated months.
  - Apr–May 2020: Count = 0 in 20–21 sheets. The loader already turns these into NaN.
  - Mesquite: Apr–May 2020 are absent rather than zero.
  - **Churchill: missing 2003-10 and 2020-05 → 2022-06 (26 months), and ends 2025-01.** Churchill's median is 4 games, so it falls below `MIN_MEDIAN_GAMES` anyway.
- **Other table games (craps/roulette/baccarat benchmark): not in the repo.** The workbook is blackjack-only.
- **CPI:** `CPIAUCSL.csv` runs 1990-01 to 2026-10, with one blank (Oct 2025, shutdown) that the loader interpolates.
- **Processed data:** none saved. `data/processed` is empty and gitignored, so every consumer must run `load_blackjack()`, which can't run here (no `uv`).

## 3. Ownership / HHI inputs (draft branch only; `main` has a header-only `ownership.csv`)

- **Mapping exists:** `property_panel.csv` has 4,723 rows, one per property × fiscal year (FY1995–FY2025, July–June). Columns are `area`, `parent_company`, `owner_source` and `pit`/`slots`/`total` sq ft, with no NAs.
- **Time-varying:** yes. `ownership.csv` has 193 dated spells (`start`, with `end` exclusive) for 87 properties and 74 parents. The owner in each FY is taken from the spell in force on 1 Jan.
- **Share basis:** **pit-game square feet** from NGCB TL101, per property per FY. That pit space covers blackjack, craps, roulette and baccarat. It is the only per-property measure in the repo (slots and total sq ft are also available). There are no per-property blackjack table counts, rooms or revenue. The panel's pit total equals the NGCB TL101 statewide total in every FY (Norman's test), so sq-ft coverage is 100%.
- **The problem is ownership verification, not coverage.** Only **66 of 193 spells (34%) are verified**; the rest are labelled "model-knowledge draft … UNVERIFIED" by Norman. The share of pit space whose owner comes from a verified spell, by area:

| Area | owner from a spell | owner from a **verified** spell | area guessed (`DEFAULT`) |
|---|---|---|---|
| Las Vegas Strip | 94% | **8%** | 0% |
| Bal. of Clark | 68% | 27% | 7% |
| Reno | 77% | 18% | 11% |
| Downtown LV | 72% | 14% | 0% |
| Laughlin | 71% | 26% | 0% |
| Boulder Strip | 89% | 5% | 0% |
| North Las Vegas | 90% | 21% | 0% |
| Sparks / South Shore LT | 70% / 87% | 0% / 0% | 0% |
| All rural areas (Elko, Wendover, Mesquite, Nye, Carson, N. Shore, Bal. Washoe, Churchill) | **0%**: every property is its own owner | 0% | 0% |

- Known issues Norman already lists in `needs_review.md`:
  - Caesars/Park Place date is off by a year.
  - Tropicana LV owner chain is likely wrong after 2009.
  - Strat after 2008 is likely wrong.
  - Rio sale date is uncertain.
  - Silver Legacy, Eldorado and Circus Circus Reno may be double-counting Reno pit space.
  - 30 large properties default to "independent" (Peppermill, Plaza, El Cortez, Silverton, …).
  - The Monte Carlo JV is treated as one firm before 2005.
- Douglas County (excluding South Shore LT) has no leaf sheet, so its properties can't be matched to a blackjack series. That is fine for H2.

## 4. Supporting series

| Series | Status |
|---|---|
| LVCVA monthly visitor volume | **missing** |
| FRED `NVUR` NV unemployment | **missing** |
| FRED `CPIAUCSL` | present, 1990-01..2026-10 |

## 5. Data readiness

| Input I need | Exists? | Path | Coverage | Issues | Blocker? |
|---|---|---|---|---|---|
| Monthly BJ win + games by area | Y | `data/raw/Copy of Device Summary…xlsx` | 1995-01..2026-09, 22 areas | Churchill gaps; closure months | N |
| Win/game/day (nominal + real) | Y (derived in `load_blackjack`) | `src/.../data/load.py` | same | No saved processed file, and the Python env can't run here | N for R (formula is 1 line); see decision D1 |
| CPI | Y | `data/raw/CPIAUCSL.csv` | 1990..2026-10 | Oct-2025 interpolated | N |
| Shock/event windows | Y | `config.SHOCKS`, `PERIODS` | — | GFC window (2008-01..2009-12) ≠ NBER recession (2007-12..2009-06). Pick one for the figures (D4) | N |
| Property → area | Y (draft branch) | `data/external/property_master.csv` | 100% of pit sq ft; 1.5% area-guessed | unmerged | N |
| Property → parent, time-varying | Y (draft branch) | `data/external/ownership.csv`, `property_panel.csv` | 80% of pit sq ft has a spell | **66% of spells unverified; Strip only 8% verified**; flagged wrong rows | **Y** |
| Share basis | Y (draft branch) | `property_panel.csv` (`pit`) | 100%, FY1995-2025 | Pit sq ft is a proxy for capacity across all pit games, not BJ win | N (document it) |
| LVCVA visitors | N | — | — | — | **Y** (fig 8) |
| FRED NVUR | N | — | — | — | **Y** (fig 8) |
| Other table games | N | — | — | — | **Y** (fig 9) |
| H1–H3 results (Zichen) | N | — | — | No code or saved output | **Y** (fig 12) |
| SARIMA fcst, breaks, STL, CCF (Jason) | N | — | — | Only scaffold functions | **Y** (figs 10–11) |
| Statewide HHI series (for Jason) | N | — | — | Depends on the ownership blocker | **Y** |

## 6. Blockers: what I need from each teammate

**Norman**
- "Can you merge `sqft-loader-property-master-draft` into main (or tell me it's still moving)? `property_panel.csv` is the HHI input and it isn't on main yet."
- "Before I publish HHI to Zichen and Jason, the Strip ownership needs sourcing. Right now only 8% of Strip pit sq ft comes from a verified spell. Priority list by pit size:
  - MGM (Mandalay merger 2005-04, Cosmopolitan 2022-05, Mirage→Hard Rock 2022-12)
  - Caesars (Harrah's 2005-06, Eldorado 2020-07)
  - Wynn/Encore, Venetian/Palazzo (LVS→Apollo 2022-02), Tropicana (post-2009 chain, Bally's, closed 2024-04), Strat (ACEP, not Icahn)
  - Station/Boyd in the locals markets.

  A `source` URL per spell is enough."
- "Please fix the three rows you already flag as likely wrong: the Caesars World date (Dec 1999), the Tropicana LV chain and Strat after 2008. Also settle the Silver Legacy/Eldorado/Circus Reno double count."
- "Are Peppermill, Plaza, El Cortez and Silverton really independent? They're in the top 30 by pit sq ft."
- "Can you write `load_blackjack()` out to `data/processed/blackjack_monthly.csv`? Better still, add a `make_processed.py`, so the R `.qmd` files all read one cleaned file instead of each re-parsing the xlsx."
- "Please download LVCVA monthly visitor volume (2000–2026) and FRED `NVUR` into `data/raw/`."
- "Optional: NGCB TL040 for craps (002?), roulette and baccarat by area. The proposal uses them as a benchmark."
- "Churchill is missing 2020-05..2022-06. Is that true in NGCB, or was it lost in the export?"

**Zichen**
- "When H1–H3 run, please save one tidy CSV at `reports/tables/hypothesis_results.csv` with columns `hypothesis, test, primary(Y/N), statistic, df, p_value, effect_name, effect_size, ci_low, ci_high, n, assumption_notes`. I'll build the summary figure and table from it."
- "For H2, I'll give you `hhi_area_summary.csv` (area, mean_hhi, above_median_hhi), with the median taken across leaf areas of each area's mean HHI. Is that the definition you want, or per period (`period_means`)?"
- "`stats/hypothesis.py` is Python, but the team convention on Norman's branch is R `.qmd`. Which are you using?"

**Jason**
- "Please save the following as CSVs in `reports/tables/`, so I can draw the figures without rerunning your models:
  - `sarima_forecast.csv` with columns `cutoff, month, actual, mean, lo95, hi95, model_order`, for the 2008 and 2020 cutoffs
  - `breaks.csv` with `series, break_month, method, ci_low, ci_high, test_p`
  - `stl_statewide.csv` with `month, trend, seasonal, remainder`
  - `ccf.csv` with `x, y, lag, ccf, ci`"
- "Statewide HHI will come from me as `hhi_statewide_period.csv` (fiscal year). It is annual, not monthly, because the share basis is TL101 by FY."

## 7. Decisions I make myself (recommended defaults)

| # | Decision | Default | Why |
|---|---|---|---|
| D1 | How R gets clean monthly data | Read the xlsx in R using the same rules as `load_blackjack()`: Count 0 → NA, full grid, ÷ days in month, CPI → Dec-2025 $. Cross-check 3 values. Switch to Norman's processed CSV once it exists | The Python env can't run here, no processed file exists, and the formula is one line |
| D2 | Nominal or real | Real (Dec-2025 $) in the headline figures, nominal in the appendix | CLAUDE.md: the post-2021 jump is mostly inflation |
| D3 | Share basis | Pit sq ft. Sensitivity check with total sq ft | It's the only per-property measure. Slots are irrelevant to blackjack |
| D4 | Event shading | NBER recession 2007-12..2009-06. COVID closure 2020-03-17 → reopening 2020-06-04, with a lighter band for recovery through 2021-06. Note that H1 uses `config.SHOCKS` | The prompt asks for NBER dates. Say clearly that H1's window differs |
| D5 | HHI period | Fiscal year (not monthly) | TL101 is annual. Monthly HHI would just be step functions |
| D6 | HHI scale | Store and report 0–10,000. Also store `hhi_frac = hhi/10000` | The DOJ/FTC 2023 bands (1,000 / 1,800) are on 0–10,000 |
| D7 | Area set | `config.LEAF_AREAS` with median games ≥ 20. Drop "Other (no area sheet)" and Churchill | Avoids parent/child double counting. The tiny areas are noise |
| D8 | Rural areas | Report their HHI but mark it "ownership not mapped (property = firm)", and exclude them from H2 unless Norman maps them | Otherwise their HHI only counts properties, which biases H2 |
| D9 | Code format | R `.qmd` in `notebooks/mike/`, figures in `reports/figures/` | Matches the repo layout and the convention on Norman's branch. Your prompt's `analysis/mike/*.R` conflicts with that convention |

## 8. Gate outcome

- **HHI is blocked.** The mapping, share basis and area link all exist, but only on an unmerged draft branch. Most of the ownership spells there are unverified model knowledge, and three rows are flagged as likely wrong. Building H2 inputs on that would be the fabricated-ownership case the gate rules out. So figures 6–7 and all HHI CSVs are on hold.
- **Unblocked:** figures 1–5 (win per game per day EDA and storytelling), the captions for those figures, and a draft of the HHI methods paragraph (method only, no numbers).
- **Blocked:** figures 6–7 (HHI), 8 (LVCVA/NVUR), 9 (other games), 10–11 (Jason) and 12 (Zichen).
