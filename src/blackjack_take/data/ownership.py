"""Load and validate the hand-built ownership table (property -> parent company, dated).

Columns: property, area, parent_company, start, end, source.
`start` is the first month owned; `end` is the first month NOT owned (exclusive), so back-to-back
spells share a boundary date. Leave `end` blank if still owned.
`area` must be a name from config.BJ_SHEETS. One row per ownership spell per property.
"""

import pandas as pd

from blackjack_take import config

COLUMNS = ["property", "area", "parent_company", "start", "end", "source"]


def load_ownership(path=config.OWNERSHIP_CSV) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str).apply(lambda c: c.str.strip())
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"ownership file missing columns: {sorted(missing)}")
    df["start"] = pd.to_datetime(df["start"])
    df["end"] = pd.to_datetime(df["end"])  # blank -> NaT (still owned)
    return df[COLUMNS]


def validate_ownership(df: pd.DataFrame) -> list[str]:
    """Return a list of problems (empty list = OK)."""
    problems = []
    for col in ["property", "area", "parent_company", "start"]:
        n = int(df[col].isna().sum())
        if n:
            problems.append(f"{n} rows missing {col}")
    bad_areas = sorted(set(df["area"].dropna()) - set(config.BJ_SHEETS.values()))
    if bad_areas:
        problems.append(f"unknown areas: {bad_areas}")
    parents = sorted(set(df["area"].dropna()) & set(config.PARENT_AREAS))
    if parents:
        problems.append(f"use leaf areas, not parents: {parents}")
    if (df["end"] < df["start"]).any():
        problems.append("rows with end before start")
    # overlapping ownership spells for the same property
    for prop, g in df.sort_values("start").groupby("property"):
        ends = g["end"].fillna(pd.Timestamp.max)
        if (g["start"].iloc[1:].to_numpy() < ends.iloc[:-1].to_numpy()).any():
            problems.append(f"overlapping spells: {prop}")
    return problems


def owner_at(df: pd.DataFrame, month) -> pd.DataFrame:
    """Rows of the ownership table in force in `month` (`end` exclusive)."""
    m = pd.Timestamp(month)
    return df[(df["start"] <= m) & (df["end"].isna() | (df["end"] > m))]


def build_property_panel(sqft=None, master=None, owners=None) -> pd.DataFrame:
    """One row per property-fiscal-year with pit sq ft, NGCB area and parent company.

    Owner is the spell in force on 1 Jan of the fiscal year's second calendar year (the FY
    midpoint; FY2025 = Jul 2024-Jun 2025 -> 2025-01-01). Properties or years with no spell
    default to the property's own name ("independent"); `owner_source` records which case.
    Area comes from property_master.csv. Only rows with pit space > 0 are kept.
    """
    from blackjack_take.data.load import load_sqft

    sqft = load_sqft() if sqft is None else sqft
    master = pd.read_csv(config.PROPERTY_MASTER_CSV) if master is None else master
    owners = load_ownership() if owners is None else owners
    df = sqft[sqft["pit"] > 0].merge(
        master[["raw_name", "county", "property", "area"]],
        left_on=["property_raw", "county"],
        right_on=["raw_name", "county"],
        how="left",
    )
    if df["property"].isna().any():
        missing = sorted(df.loc[df["property"].isna(), "property_raw"].unique())
        raise ValueError(f"names missing from property_master.csv: {missing[:10]}")
    parent, source = [], []
    for prop, fy in zip(df["property"], df["fy"]):
        spell = owner_at(
            owners[owners["property"] == prop], pd.Timestamp(year=int(fy), month=1, day=1)
        )
        own = owners[owners["property"] == prop]
        mid = pd.Timestamp(year=int(fy), month=1, day=1)
        if len(spell) == 1:
            parent.append(spell["parent_company"].iloc[0])
            source.append("spell")
        elif len(own) and mid < own["start"].min():  # opened part-way through this FY
            parent.append(own.sort_values("start")["parent_company"].iloc[0])
            source.append("first spell (opened mid-FY)")
        else:
            parent.append(prop)
            source.append(
                "independent default"
                if not (owners["property"] == prop).any()
                else "no spell covers year"
            )
    df["parent_company"], df["owner_source"] = parent, source
    cols = ["fy", "property_raw", "county", "property", "area", "parent_company", "owner_source",
            "pit", "slots", "total"]  # fmt: skip
    return df[cols].reset_index(drop=True)
