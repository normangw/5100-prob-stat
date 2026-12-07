import pandas as pd
import pytest

from blackjack_take import config
from blackjack_take.data.load import load_blackjack
from blackjack_take.data.processed import blackjack_monthly, fred_monthly

pytestmark = pytest.mark.skipif(not config.BJ_XLSX.exists(), reason="raw data not present")


@pytest.fixture(scope="module")
def bj():
    return blackjack_monthly()


def test_full_monthly_grid(bj):
    assert bj.groupby("area").size().nunique() == 1
    sw = bj[bj["area"] == "Statewide"]
    assert (sw["month"].diff().dropna().dt.days.between(28, 31)).all()


def test_covid_months_na_but_totals_kept(bj):
    sw = bj[bj["area"] == "Statewide"].set_index("month")
    covid = pd.date_range("2020-03-01", "2020-06-01", freq="MS")
    assert list(sw.index[sw["covid_na"]]) == list(covid)
    assert (
        sw.loc[covid, ["win_per_game_per_day", "hold", "real_win_per_game_per_day"]]
        .isna()
        .all()
        .all()
    )
    assert sw.loc["2020-03-01", "win"] > 0  # reported dollars stay for annual totals
    assert sw.drop(covid)["real_win_per_game_per_day"].notna().all()


def test_matches_loader_outside_covid(bj):
    ref = load_blackjack()
    m = bj.merge(ref, on=["month", "area"], suffixes=("", "_ref"))
    m = m[~m["covid_na"] & ~m["closed"]]
    for c in ["win_per_game_per_day", "real_win_per_game_per_day"]:
        assert (m[c] - m[f"{c}_ref"]).abs().max() < 1e-3


def test_fred_oct_2025_filled():
    f = fred_monthly().set_index("month")
    assert f.loc["2025-10-01"].notna().all()
    assert f.loc[:"2026-09-01"].notna().all().all()
