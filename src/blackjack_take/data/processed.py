"""Write machine-readable CSVs to data/processed from the raw workbooks and FRED files.

Run with `uv run python -m blackjack_take.data.processed`. data/raw is never modified.

Outputs (one tidy table each, ISO dates, NA as empty cell):
- blackjack_monthly.csv: one row per area x month on the full 1995-01.. grid.
- fred_monthly.csv: national CPI, CPI West, Nevada unemployment, one row per month.
- sqft_property_fy.csv / sqft_statewide_fy.csv: NGCB TL101 square footage.
"""

import pandas as pd

from blackjack_take import config
from blackjack_take.data.load import _load_bj_sheet, load_cpi, load_nvur, load_sqft

COVID_NA = pd.date_range("2020-03-01", "2020-06-01", freq="MS")  # closure + partial months


def load_cpi_west(path=config.CPI_WEST_CSV) -> pd.Series:
    """FRED CUUR0400SA0 (CPI-U West, NSA). Oct 2025 (shutdown) interpolated, as in load_cpi."""
    df = pd.read_csv(path, parse_dates=["observation_date"]).set_index("observation_date")
    s = pd.to_numeric(df["CUUR0400SA0"], errors="coerce").rename("cpi_west")
    gap = s.index == pd.Timestamp("2025-10-01")
    return s.where(~gap, s.interpolate(method="time"))


def fred_monthly() -> pd.DataFrame:
    """[month, cpi, cpi_west, nv_unemployment] from 1995-01 to the last published month."""
    df = pd.concat([load_cpi(), load_cpi_west(), load_nvur()], axis=1, sort=True)
    df = df[df.index >= config.BJ_SERIES_START].dropna(how="all")
    return df.rename_axis("month").reset_index()


def blackjack_monthly(path=config.BJ_XLSX) -> pd.DataFrame:
    """Long table, one row per area and month (1995-01 to the last month in the workbook).

    - count, drop, win: as reported by NGCB (Apr-May 2020 have count 0). Empty = month absent
      from the sheet (Mesquite, Churchill gaps). Use these for dollar totals.
    - closed: count == 0 or absent. covid_na: Mar-Jun 2020 (closure plus partial months).
    - Rate columns (win_per_game_per_day, hold, real_*) are NA whenever closed or covid_na, so
      they never show zero take or a partial-month rate. Frequency stays monthly.
    - real_* are in config.CPI_BASE prices: national CPI (headline) and CPI West (check).
    """
    sheets = {a: _load_bj_sheet(sh, a, path) for sh, a in config.BJ_SHEETS.items()}
    end = max(d.index.max() for d in sheets.values())
    grid = pd.date_range(config.BJ_SERIES_START, end, freq="MS")
    fred = fred_monthly().set_index("month").reindex(grid)
    defl = fred["cpi"] / fred.loc[config.CPI_BASE, "cpi"]
    defl_w = fred["cpi_west"] / fred.loc[config.CPI_BASE, "cpi_west"]
    frames = []
    for area, raw in sheets.items():
        d = raw.reindex(grid)
        d["area"] = area
        d["is_leaf"] = area in config.LEAF_AREAS
        d["closed"] = d["count"].fillna(0).eq(0)
        d["covid_na"] = d.index.isin(COVID_NA)
        ok = ~(d["closed"] | d["covid_na"])
        d["days_in_month"] = d.index.days_in_month
        wpgd = d["win"] / d["count"] / d["days_in_month"]
        d["win_per_game_per_day"] = wpgd.where(ok)
        d["hold"] = (d["win"] / d["drop"]).where(ok)
        d["real_win_per_game_per_day"] = (wpgd / defl).where(ok)
        d["real_win_per_game_per_day_west"] = (wpgd / defl_w).where(ok)
        frames.append(d.rename_axis("month").reset_index())
    cols = [
        "month", "area", "is_leaf", "count", "drop", "win", "closed", "covid_na",
        "days_in_month", "win_per_game_per_day", "hold", "real_win_per_game_per_day",
        "real_win_per_game_per_day_west",
    ]  # fmt: skip
    out = pd.concat(frames, ignore_index=True)[cols]
    out["count"] = out["count"].astype("Int64")
    rates = [c for c in cols if c.startswith(("win_per", "real_"))]
    return out.round({**dict.fromkeys(rates, 4), "hold": 6})


def sqft_statewide_fy(sqft: pd.DataFrame) -> pd.DataFrame:
    """Statewide sq ft by fiscal year (sum of properties; checked against the TL101 Totals row)."""
    out = sqft.groupby("fy")[["pit", "slots", "total"]].sum()
    totals = sqft.attrs["totals"]
    assert (out.sub(totals[["pit", "slots", "total"]]).abs() < 1).all().all(), "Totals mismatch"
    return out.reset_index()


def make_processed(out_dir=config.PROCESSED_DIR) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    sqft = load_sqft()
    tables = {
        "blackjack_monthly.csv": blackjack_monthly(),
        "fred_monthly.csv": fred_monthly(),
        "sqft_property_fy.csv": sqft.copy(),  # load_sqft already returns the tidy columns
        "sqft_statewide_fy.csv": sqft_statewide_fy(sqft),
    }
    for name, df in tables.items():
        df.to_csv(out_dir / name, index=False, date_format="%Y-%m-%d")
    return {name: df.shape for name, df in tables.items()}


if __name__ == "__main__":
    for name, shape in make_processed().items():
        print(f"{name}: {shape[0]} rows x {shape[1]} cols")
