# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

DSAN 5100 Group 6, "Dealing the House's Edge": how Nevada's blackjack take (win per game per day) changed 2000-2026, and whether economic shocks (2008-09, 2020) and ownership concentration (HHI) explain it. Proposal: `docs/proposal/Group 6.pdf`. Test-selection and assumption cheatsheet (R-flavoured): `docs/references/stats-test-cheatsheet.html`.

- H1: win/game/day lower in shock periods. Welch t, Wilcoxon rank-sum as check.
- H2: above-median-HHI areas have higher win/game. Permutation test.
- H3: win/game differs across areas. One-way ANOVA, Kruskal-Wallis backup.
- Time series: ADF/KPSS, STL, ACF/PACF, SARIMA fit on pre-shock data vs. actual, structural breaks, cross-correlation with FRED Nevada unemployment (monthly) and LVCVA visitors (annual only, so aggregate take to calendar years).

## Final project requirements (course rubric, minimum)

**Hypothesis testing:** use each of these at least once or twice:
- t-tests
- chi-square tests
- bootstrap methods
- ANOVA

Test every assumption (normality, equal variances, etc.). When one fails, use the appropriate non-parametric alternative. H1-H3 cover the t-test, permutation and ANOVA but not yet chi-square or bootstrap. Add both, e.g. chi-square on counts of above/below-median take months by shock period or area, and bootstrap CIs for the H1/H2 effect sizes.

**Time series:** analyze at least two time-varying variables with TS EDA, ARIMA and model diagnostics. Required steps, in order:
1. **Visuals:** use at least two visualization tools, and **Plotly is required for one figure** (others: ggplot, Seaborn, Tableau). Tell a time-based story that marks the real-world events explaining shifts (GFC 2008-09, COVID 2020 closure, post-2021).
2. **EDA:** plot each series and describe trend, seasonality, variability and unusual behavior.
3. **Classical decomposition:** summarize what the trend, seasonal and remainder components show.
4. **Lag plots and ACF:** explain the relationships (seasonality, high correlation) and whether the series looks stationary.
5. **ADF test:** compare the result with the ACF.
6. **Log transform:** apply only if needed to reduce variability. Show the differenced plot before and after the log.
7. **ACF/PACF of the differenced series:** identify candidate (p, d, q). Fit several models by hand and show the AIC/BIC table.
8. **auto.arima():** compare its pick with the manual models.
9. **Diagnostics with `sarima()` on at least two models:** interpret the residual plot, residual ACF, residual distribution, Q-Q plot, Ljung-Box and the t-table of coefficient significance.
10. **Benchmarks:** compare the best model with simple benchmarks (mean, naive, seasonal naive, drift). Plot the forecasts and compare error measures (MAE, MSE/RMSE).
11. **Final forecast:** plot it for the best model, with a short interpretation of what it says about future behavior.

The rubric requires `auto.arima()` (forecast package) and Plotly, so both are allowed despite the package preference below.

## Commands

Use uv. Do not use the system anaconda Python: it has a broken NumPy 2 / NumPy 1 compiled-module mix.

```
uv sync                                   # create .venv from pyproject.toml
uv run pytest                             # all tests
uv run pytest tests/test_assumptions.py::test_hhi_monopoly_and_equal_split   # one test
uv run ruff check . && uv run ruff format .
uv run jupyter lab                        # notebooks/
```

## Architecture

Pipeline: `data/raw` (immutable) -> `src/blackjack_take/data` (load/clean, HHI) -> `data/processed` -> `stats` and `ts` -> `reports/{figures,tables}`. Notebooks in `notebooks/` call the package; logic lives in `src/`, not notebooks.

- `config.py` is the single place for sheet-to-area map, shock/period windows, alpha, seed, permutation count. Blackjack-only workbook, CPI and area mappings (`BJ_SHEETS`, `LEAF_AREAS`) live here.
- `stats/assumptions.py` returns `AssumptionReport` objects; `stats/hypothesis.py` (H1-H3) and `ts/diagnostics.py` run them before computing and return them alongside results. Keep that coupling.

## Data (data/raw)

**Read the processed tables, not the workbooks.** `data/processed/` holds committed, machine-readable CSVs built by `uv run python -m blackjack_take.data.processed` (columns in `data/processed/README.md`): `blackjack_monthly.csv` (area x month, reported count/drop/win plus rate columns already NA for closed and Mar-Jun 2020 months), `fred_monthly.csv` (CPI, CPI West, NVUR), `sqft_property_fy.csv`, `sqft_statewide_fy.csv`. Rebuild and commit them whenever a raw file changes. Other notebook outputs written there (e.g. `hhi_*.csv`) stay gitignored. LVCVA, ownership and the property panel stay in `data/external`.

Primary: `Copy of Device Summary 1995 to 09.30.26 - NWang 11.19.26.xlsx` (NGCB TL040, **blackjack only**, "001 - Twenty One"). One sheet per area (Statewide + 21), header on row 2: `Period` (`MM/YYYY`), `Count` (games), `Drop`, `Win`; monthly 01/1995-09/2026. Load with `data.load.load_blackjack()`.

- **Closure zeros:** Apr-May 2020 have Count = 0 everywhere. The loader sets them to NaN and flags `closed`; never treat them as zero take.
- **Gaps:** Mesquite (379 rows) and Churchill (334, ends 2025-01) are missing months. The loader reindexes to a full grid so they are explicit NaN.
- **Hierarchy (verified exact):** Clark = Bal. of Clark + Downtown + Strip + North LV + Laughlin + Boulder + Mesquite. Washoe = Bal. + Reno + Sparks + North Shore LT. Elko County = Bal. + Wendover. South Shore LT sits inside Douglas. Never mix a parent with its child in ANOVA/permutation: use `config.LEAF_AREAS` (via `eligible_leaf_areas`, median games >= `MIN_MEDIAN_GAMES`).
- **Derived:** `win_per_game_per_day = Win / Count / days_in_month`; `hold = Win/Drop`. No per-day column in the source.
- **Real dollars:** `data/raw/CPIAUCSL.csv` (FRED CPI-U SA, national, proxy for NV prices). Oct 2025 CPI was never published (shutdown) and is interpolated. `real_win_per_game_per_day` is in `config.CPI_BASE` prices; use it for long-run comparisons and report nominal as a check. In real terms the post-2021 jump is mostly inflation (about 1,700 in 2008, 2025 and 2026).
- **Deflator check:** `data/raw/CUUR0400SA0.csv` holds FRED CPI-U West (NSA; Oct 2025 interpolated). It is a sensitivity check only. Real take under the West index correlates 0.99 with the national series, so conclusions do not depend on the deflator.
- Game count fell from about 3,600 (2000) to about 1,950, so take per game also moves with supply. Total real win was the same in 2019 and 2023 ($1,419M/yr) while take per game rose 20%, so the post-2021 jump comes from fewer tables. Report take per game next to total real win and hold % (the supply-robust check), and control for game count in H1.
- **Square footage (TL101):** `data/raw/Listing of Financial Statements Square Footage ...xlsx`, pit/slot/etc. sq ft per property, FY1995-FY2025, county only. Fiscal year is 1 Jul - 30 Jun (FY2025 = Jul 2024 - Jun 2025; `config.SQFT_FY_END_MONTH`). Load with `load_sqft()`. Area and owner come from `data/external/` (`property_master.csv`, `ownership.csv`, `property_panel.csv`; owners are an unverified draft, see `data/external/README.md` and `needs_review.md`).
- **Ownership/HHI:** HHI = sum of squared parent-company shares of pit sq ft within leaf area and FY, from `property_panel.csv` (`data/hhi.py`). Only rows whose `source` starts with `verified 2026-11`/`verified 2026-12` are checked against a source; the rest are drafts. Ownership mapping is Norman's task.
- **Unemployment:** `data/raw/NVUR.csv` (FRED Nevada unemployment rate, SA, monthly from 1976). Load with `load_nvur()`; Oct 2025 is interpolated (shutdown). Only feeds the cross-correlation step, not H1-H3.
- **Visitors:** `data/external/lvcva_historic_1970_2025.csv`, parsed with pypdf from the LVCVA "Historic Tourism Statistics" PDF in `data/raw` and checked against it. **Annual only** (visitors, convention attendance, rooms, occupancy, room tax, air passengers, I-15 traffic, Clark gaming revenue); `flags` marks LVCVA revised/estimated cells. Load with `load_lvcva()`. Monthly visitor cross-correlation needs LVCVA's monthly executive summaries, which are not in the repo.
- Analysis code is R in `.qmd` files only (no standalone `.R`).
- Monthly observations are autocorrelated: use `period_means()` (one value per area/period) for area-level tests.

## Statistical rigor policy (applies to ALL tests, ANOVA, regressions, and time-series models)

No p-value, coefficient, or forecast may be reported until its assumptions have been checked and the result recorded next to it. When a check fails, state the fallback used and report both primary and fallback results.

- **t-tests / ANOVA / permutation:** independence, normality of residuals (Shapiro + Q-Q; at large n lean on CLT), equal variance (Brown-Forsythe; use Welch if violated), outliers (|z|>3; verify data error, report with and without). Monthly observations are autocorrelated, so independence usually fails: say so, attach Ljung-Box, and treat p-values as optimistic (consider block permutation or aggregating to one value per area/period).
- **Permutation test:** state exchangeability; permute at the unit that is exchangeable (area), fixed `config.SEED`, +1 correction in p-value.
- **Post hoc:** correct for multiple comparisons (Tukey after ANOVA, Dunn with Holm after Kruskal-Wallis). H1-H3 are three tests: say whether familywise correction is applied.
- **Regression (any OLS/ARIMAX/ownership or visitors/unemployment on take):** linearity and residual-vs-fitted plot, residual normality, homoskedasticity (Breusch-Pagan), residual autocorrelation (Durbin-Watson/Ljung-Box; use HAC/Newey-West SEs if present), multicollinearity (VIF), influential points (Cook's distance). Regressing non-stationary series on each other is spurious: confirm stationarity (ADF **and** KPSS) or difference/cointegrate first.
- **Time series:** stationarity before ARIMA/SARIMA and cross-correlation; after fitting, residuals must be white (Ljung-Box), roughly normal, and homoskedastic (ARCH-LM). Choose orders from ACF/PACF plus AIC, not the placeholder defaults. Structural-break dates are exploratory unless a formal test is reported.
- Report effect sizes and confidence intervals with every p-value; never infer causation from shock-period or HHI comparisons (confounded, small number of markets).

## Course time-series methods (DSAN 5100 TS notes, Dr. Purna Gamage)

Source: `https://drpurnagamage.georgetown.domains/DSAN5100_2026_TS/docs/` (needs Georgetown login). Pages: Intro (components, decomposition, lag, ACF/PACF), TS Data Visualization, Time Series Modeling (regression residuals, stationarity, white noise, ADF, Ljung-Box, ARMA), ARIMA/SARIMA. References: Shumway & Stoffer, Hyndman & Athanasopoulos (fpp), Box et al. Match the time-series write-up to this workflow and vocabulary.

- **Packages the course uses:** `forecast` (`autoplot`, `gglagplot`, `ggAcf`, `ggPacf`, `Arima`, `auto.arima`, `checkresiduals`, `forecast`, `accuracy`, benchmarks `meanf`/`naive`/`snaive`/`rwf`), `astsa` (`sarima(x, p, d, q, P, D, Q, S)` for fit + diagnostics, datasets), `tseries::adf.test`, `imputeTS::na_interpolation`, `car::vif`, base `decompose`, `Box.test(type = "Ljung-Box")`; also `fable`/`feasts`/`tsibble`, `prophet`, `seasonal` (X-11) in the ARIMA page. **User preference:** use TSA and astsa (plus `tseries::adf.test`/`kpss.test`), `forecast` for `ggAcf`/`ggPacf`/`gglagplot`/`auto.arima`/benchmarks, fpp3, and Plotly for the required interactive figure; do not add packages the user has not learned (no `urca`, `strucchange`, no Box-Cox).
- **COVID months:** Mar-Jun 2020 are NA in the EDA (closure plus partial months); never interpolate them, never rescale by open days, and keep every series monthly (frequency 12). Methods that cannot take NA (`decompose`, `adf.test`, `kpss.test`, `prewhiten`, `lag2.plot`) run on the pre-COVID (1995-01..2020-02) or post-COVID (2020-07..) segment.
- **Not covered in the course:** KPSS, cross-correlation/CCF, prewhitening, STL, structural-break tests. KPSS is still required by the rigor policy above as a companion to ADF; CCF/prewhitening use `astsa::ccf2` / `TSA::prewhiten`.
- **EDA order:** plot the series and describe trend, seasonality, cyclic and irregular components -> classical `decompose()` (additive vs multiplicative chosen by whether the seasonal swing grows with the level; note the drawbacks: lost end values, fixed seasonal pattern, not robust to outliers; course compares with X-11) -> lag plots (white noise = no structure; seasonality = tight clusters at the seasonal lag) -> ACF/PACF (significant if outside +-1.96/sqrt(n); slow decay = trend/non-stationary; spikes at 12, 24, 36 = seasonality) -> ADF.
- **ADF reading:** H0 = unit root (non-stationary); p < 0.05 = evidence of stationarity. Always compare with the ACF.
- **Log transform:** only when variance grows with the level (heteroscedasticity) and the series is strictly positive. Decide by plotting `diff(x)` vs `diff(log(x))`; diff(log) is approximately the percent change. Back-transform forecasts with `exp()`.
- **Differencing:** use the minimum order that gives a near-stationary series (constant mean, ACF decays to zero quickly). Many positive ACF lags (10+) -> difference more; strongly negative lag-1 ACF -> over-differenced; between two orders pick the lower SD and parsimony. For seasonal data try ordinary, seasonal (lag 12), then both.
- **Order selection:** q from ACF spikes and p from PACF spikes of the stationary series (Q, P from seasonal lags) -> loop over (p, d, q) with `Arima()` and tabulate AIC/BIC/AICc -> check `auto.arima()` -> shortlist.
- **Diagnostics (`sarima` output):** residual plot around zero, residual ACF with no significant spikes, near-normal Q-Q, Ljung-Box p-values mostly > 0.05, significant coefficients. Then fit the final model, forecast, compare with benchmarks (mean, naive, seasonal naive, drift) using accuracy metrics, and plot fitted vs original.
- **Need for TS models:** fit a simple regression first; if residuals are autocorrelated (ACF, Ljung-Box), time-series modeling is needed.
