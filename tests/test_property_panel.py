import pytest

from blackjack_take import config
from blackjack_take.data.load import load_sqft
from blackjack_take.data.ownership import build_property_panel, load_ownership, validate_ownership

pytestmark = pytest.mark.skipif(not config.SQFT_XLSX.exists(), reason="raw data not present")


@pytest.fixture(scope="module")
def panel():
    return build_property_panel()


def test_panel_pit_space_reconciles_with_ngcb_totals(panel):
    totals = load_sqft().attrs["totals"]["pit"]
    assert (panel.groupby("fy")["pit"].sum() == totals).all()


def test_each_property_appears_once_per_year_except_known_dup(panel):
    dup = panel.groupby(["property", "fy"]).size()
    assert set(dup[dup > 1].reset_index()["property"]) <= {"Exchange Club"}


def test_ownership_file_validates_and_known_owner_lookup(panel):
    assert validate_ownership(load_ownership()) == []
    row = panel[(panel["property"] == "MGM Grand") & (panel["fy"] == 2010)].iloc[0]
    assert row["parent_company"] == "MGM Resorts" and row["owner_source"] == "spell"
    caesars = panel[(panel["property"].str.startswith("Caesars Palace"))]
    assert caesars.set_index("fy").loc[2000, "parent_company"] == "Park Place Entertainment"
    assert caesars.set_index("fy").loc[2010, "parent_company"] == "Harrah's/Caesars Entertainment"
