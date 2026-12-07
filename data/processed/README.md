# data/processed

Clean, machine-readable tables built from `data/raw` by code. Read these in notebooks instead of parsing the workbooks.

Rebuild after any raw-data change:

```
uv run python -m blackjack_take.data.processed
```

Source: `src/blackjack_take/data/processed.py`. Dates are ISO (`YYYY-MM-01` for months). An empty cell means NA.

| File | Rows | One row per | Source |
|---|---|---|---|
| `blackjack_monthly.csv` | 8,382 | area x month, 1995-01 to 2026-09 (22 areas, full grid) | NGCB TL040 device workbook (blackjack only) |
| `fred_monthly.csv` | 382 | month, 1995-01 to 2026-10 | FRED `CPIAUCSL`, `CUUR0400SA0`, `NVUR` |
| `sqft_property_fy.csv` | 8,283 | property x fiscal year, FY1995-FY2025 | NGCB TL101 square-footage workbook |
| `sqft_statewide_fy.csv` | 31 | fiscal year | sum of `sqft_property_fy.csv`, checked against the TL101 Totals rows |

## blackjack_monthly.csv

| Column | Meaning |
|---|---|
| `month`, `area` | month start; area label from `config.BJ_SHEETS` |
| `is_leaf` | TRUE for non-overlapping areas (`config.LEAF_AREAS`). Never mix a parent area with its children in one test. |
| `count`, `drop`, `win` | as reported by NGCB. Apr-May 2020 have count 0. Empty means the month is missing from the sheet (Mesquite and Churchill gaps). Use these for dollar totals. |
| `closed` | count is 0 or missing |
| `covid_na` | Mar-Jun 2020: closure plus the partial months around it |
| `days_in_month` | calendar days |
| `win_per_game_per_day` | win / count / days_in_month, nominal $ |
| `hold` | win / drop (a share, not %) |
| `real_win_per_game_per_day` | in Dec 2025 prices, national CPI (headline series) |
| `real_win_per_game_per_day_west` | in Dec 2025 prices, CPI West (sensitivity check only) |

Every rate column is NA when `closed` or `covid_na` is TRUE. This follows the project rule that Mar-Jun 2020 are never zero, interpolated or rescaled, and that series stay monthly.

## fred_monthly.csv

`cpi` (CPI-U, SA, national), `cpi_west` (CPI-U West, NSA), `nv_unemployment` (%, SA). Oct 2025 was never published because of the federal shutdown, so it is linearly interpolated in all three series. Nothing else is filled.

## Not here

Readable inputs that were not generated from `data/raw` by code stay in `data/external`: the LVCVA annual table, the ownership drafts and the property panel. Analysis outputs that notebooks write here (e.g. `hhi_*.csv`) stay gitignored. Only the files listed above are committed.
