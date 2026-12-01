"""Load NGCB blackjack (TL040), CPI, NV unemployment and LVCVA visitor data into tidy frames."""

import pandas as pd

from blackjack_take import config


def load_cpi(path=config.CPI_CSV) -> pd.Series:
    """FRED CPIAUCSL indexed by month start.

    Oct 2025 was never published (federal shutdown), so FRED has a blank there; it is linearly
    interpolated between Sep and Nov 2025. Any other gap is left as NaN.
    """
    cpi = pd.read_csv(path, parse_dates=["observation_date"]).set_index("observation_date")
    s = pd.to_numeric(cpi["CPIAUCSL"], errors="coerce").rename("cpi")
    gap = s.index == pd.Timestamp("2025-10-01")
    return s.where(~gap, s.interpolate(method="time"))


def load_nvur(path=config.NVUR_CSV) -> pd.Series:
    """FRED NVUR (Nevada unemployment rate, %, SA) indexed by month start.

    Oct 2025 was never published (federal shutdown) and is interpolated, as in `load_cpi`.
    """
    df = pd.read_csv(path, parse_dates=["observation_date"]).set_index("observation_date")
    s = pd.to_numeric(df["NVUR"], errors="coerce").rename("nv_unemployment")
    gap = s.index == pd.Timestamp("2025-10-01")
    return s.where(~gap, s.interpolate(method="time"))


def load_lvcva(path=config.LVCVA_CSV) -> pd.DataFrame:
    """LVCVA annual Las Vegas tourism statistics, one row per calendar year (1970-2025).

    Annual only: there is no monthly visitor series here. Blank = N/A in the source (occupancy
    before 1983, I-15 traffic before 1973). `flags` lists columns the LVCVA marks revised or
    estimated, e.g. "air_passengers:revised;auto_traffic_i15_daily:estimate".
    """
    return pd.read_csv(path, dtype={"flags": str}).fillna({"flags": ""}).set_index("year")


def _load_bj_sheet(sheet: str, area: str, path) -> pd.DataFrame:
    raw = pd.read_excel(path, sheet_name=sheet, header=config.BJ_HEADER_ROW - 1)
    raw["month"] = pd.to_datetime(raw["Period"], format="%m/%Y", errors="coerce")
    raw = raw.dropna(subset=["month"]).set_index("month")
    out = raw[["Count", "Drop", "Win"]].apply(pd.to_numeric, errors="coerce")
    out.columns = ["count", "drop", "win"]
    out.insert(0, "area", area)
    return out


def load_blackjack(
    areas=None, path=config.BJ_XLSX, start=config.BJ_SERIES_START, end=None
) -> pd.DataFrame:
    """Long frame [month, area, count, drop, win, win_per_game_per_day, hold, closed, cpi,
    real_win_per_game_per_day] on a full monthly grid per area.

    - Months with Count == 0 (the Apr-May 2020 closure) become NaN and are flagged `closed`.
    - Months absent from a sheet (e.g. Mesquite, Churchill) are explicit NaN rows.
    - win_per_game_per_day = win / count / days_in_month.
    - `end` defaults to the last month present in the data (never pads future months).
    - real_* is deflated by national CPI to config.CPI_BASE prices; nominal kept alongside.
    """
    wanted = {s: a for s, a in config.BJ_SHEETS.items() if areas is None or a in areas}
    sheets = {a: _load_bj_sheet(sh, a, path) for sh, a in wanted.items()}
    end = end or max(d.index.max() for d in sheets.values())
    grid = pd.date_range(start, end, freq="MS")
    cpi = load_cpi()
    deflator = cpi / cpi.loc[config.CPI_BASE]
    frames = []
    for area, raw in sheets.items():
        d = raw.reindex(grid)
        d["area"] = area
        d["closed"] = d["count"].fillna(0).eq(0)
        d.loc[d["closed"], ["count", "drop", "win"]] = float("nan")
        d["win_per_game_per_day"] = d["win"] / d["count"] / d.index.days_in_month
        d["hold"] = d["win"] / d["drop"]
        d["cpi"] = cpi.reindex(grid)
        d["real_win_per_game_per_day"] = d["win_per_game_per_day"] / deflator.reindex(grid)
        frames.append(d.rename_axis("month").reset_index())
    return pd.concat(frames, ignore_index=True)


def eligible_leaf_areas(df: pd.DataFrame, min_median_games: int = config.MIN_MEDIAN_GAMES):
    """Non-overlapping areas with a median monthly game count above the noise threshold."""
    med = df[df["area"].isin(config.LEAF_AREAS)].groupby("area")["count"].median()
    return sorted(med[med >= min_median_games].index)


def period_means(df: pd.DataFrame, value: str = "real_win_per_game_per_day") -> pd.DataFrame:
    """One value per area and config.PERIODS window (rows with NaN skipped). Use this for
    area-level permutation/ANOVA so each unit contributes one independent number per period."""
    parts = []
    for label, lo, hi in config.PERIODS:
        sub = df[(df["month"] >= lo) & (df["month"] <= hi)]
        m = sub.groupby("area")[value].mean().rename(value).reset_index()
        m["period"] = label
        parts.append(m)
    return pd.concat(parts, ignore_index=True)


def shock_split(
    df: pd.DataFrame,
    area: str = "Statewide",
    value: str = "real_win_per_game_per_day",
    start=config.START,
):
    """(shock, other) arrays for H1. Closure months are NaN and drop out automatically."""
    s = df[(df["area"] == area) & (df["month"] >= start)].set_index("month")[value].dropna()
    in_shock = pd.Series(False, index=s.index)
    for _, lo, hi in config.SHOCKS:
        in_shock |= (s.index >= lo) & (s.index <= hi)
    return s[in_shock].to_numpy(), s[~in_shock].to_numpy()


def load_sqft(path=config.SQFT_XLSX) -> pd.DataFrame:
    """Long frame [fy, property_raw, county, pit, slots, keno, bingo, race_sports, poker, total]
    (square feet) from NGCB TL101, one row per property-year. The 'Totals' row of each sheet
    is dropped (it is checked against the property sum, see sqft_totals)."""
    xl = pd.ExcelFile(path)
    frames = []
    for sheet in xl.sheet_names:
        d = pd.read_excel(xl, sheet_name=sheet, header=config.SQFT_HEADER_ROW - 1)
        d.insert(0, "fy", int(sheet))
        frames.append(d)
    raw = pd.concat(frames, ignore_index=True)
    raw.columns = [
        "fy", "property_raw", "county", "pit", "slots", "keno", "bingo", "race_sports",
        "poker", "total",
    ]  # fmt: skip
    totals = raw["property_raw"].str.startswith("Totals", na=False)
    out = raw[~totals & raw["county"].notna()].reset_index(drop=True)
    out.attrs["totals"] = raw[totals].set_index("fy")[["pit", "slots", "total"]]
    return out


def sqft_statewide(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Statewide square footage by fiscal year (sum of properties; equals the TL101 Totals row)."""
    df = load_sqft() if df is None else df
    return df.groupby("fy")[["pit", "slots", "total"]].sum()
