from datetime import date
from decimal import Decimal

import pandas as pd
import pytest

from rate_analysis.comparison import compare_rate_cards
from rate_analysis.models.rate_card import RateCard


def build_rate_dataframe(
    rows: list[dict],
) -> pd.DataFrame:
    """
    Build normalized comparison input for tests.
    """
    return pd.DataFrame(rows)


@pytest.fixture
def baseline_rate_card() -> RateCard:
    return RateCard(
        name="Test Carrier 2026",
        effective_date=date(2026, 1, 1),
    )


@pytest.fixture
def proposed_rate_card() -> RateCard:
    return RateCard(
        name="Test Carrier 2027",
        effective_date=date(2027, 1, 1),
    )


@pytest.fixture
def baseline_rates() -> pd.DataFrame:
    return build_rate_dataframe(
        [
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "2",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("10.00"),
                "OCT Rate": Decimal("8.00"),
            },
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "3",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("11.00"),
                "OCT Rate": Decimal("9.00"),
            },
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "4",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("12.00"),
                "OCT Rate": Decimal("10.00"),
            },
        ]
    )


@pytest.fixture
def proposed_rates() -> pd.DataFrame:
    return build_rate_dataframe(
        [
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "2",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("10.50"),
                "OCT Rate": Decimal("8.40"),
            },
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "3",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("11.00"),
                "OCT Rate": Decimal("9.00"),
            },
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "5",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("13.00"),
                "OCT Rate": Decimal("11.00"),
            },
        ]
    )


def test_comparison_summary_counts(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
    baseline_rates: pd.DataFrame,
    proposed_rates: pd.DataFrame,
) -> None:
    result = compare_rate_cards(
        baseline_rate_card=baseline_rate_card,
        baseline_rates=baseline_rates,
        proposed_rate_card=proposed_rate_card,
        proposed_rates=proposed_rates,
    )

    assert result.summary.baseline_rows == 3
    assert result.summary.proposed_rows == 3
    assert result.summary.matched_rows == 2
    assert result.summary.added_rows == 1
    assert result.summary.removed_rows == 1
    assert result.summary.total_comparison_rows == 4


def test_matched_rate_changes_are_calculated(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
    baseline_rates: pd.DataFrame,
    proposed_rates: pd.DataFrame,
) -> None:
    result = compare_rate_cards(
        baseline_rate_card=baseline_rate_card,
        baseline_rates=baseline_rates,
        proposed_rate_card=proposed_rate_card,
        proposed_rates=proposed_rates,
    )

    zone_two = result.matched_rates.loc[
        result.matched_rates["Zone"] == "2"
    ].iloc[0]

    assert zone_two["Baseline List Rate"] == Decimal("10.00")
    assert zone_two["Proposed List Rate"] == Decimal("10.50")
    assert zone_two["List Rate Change"] == Decimal("0.50")
    assert (
        zone_two["List Rate Change Percent"]
        == Decimal("0.0500")
    )

    assert zone_two["Baseline OCT Rate"] == Decimal("8.00")
    assert zone_two["Proposed OCT Rate"] == Decimal("8.40")
    assert zone_two["OCT Rate Change"] == Decimal("0.40")
    assert (
        zone_two["OCT Rate Change Percent"]
        == Decimal("0.0500")
    )

    assert bool(zone_two["Has Rate Change"]) is True


def test_unchanged_rate_is_not_marked_changed(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
    baseline_rates: pd.DataFrame,
    proposed_rates: pd.DataFrame,
) -> None:
    result = compare_rate_cards(
        baseline_rate_card=baseline_rate_card,
        baseline_rates=baseline_rates,
        proposed_rate_card=proposed_rate_card,
        proposed_rates=proposed_rates,
    )

    zone_three = result.matched_rates.loc[
        result.matched_rates["Zone"] == "3"
    ].iloc[0]

    assert zone_three["List Rate Change"] == Decimal("0.00")
    assert (
        zone_three["List Rate Change Percent"]
        == Decimal("0.0000")
    )

    assert zone_three["OCT Rate Change"] == Decimal("0.00")
    assert (
        zone_three["OCT Rate Change Percent"]
        == Decimal("0.0000")
    )

    assert bool(zone_three["Has Rate Change"]) is False


def test_added_rate_is_identified(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
    baseline_rates: pd.DataFrame,
    proposed_rates: pd.DataFrame,
) -> None:
    result = compare_rate_cards(
        baseline_rate_card=baseline_rate_card,
        baseline_rates=baseline_rates,
        proposed_rate_card=proposed_rate_card,
        proposed_rates=proposed_rates,
    )

    added_rate = result.added_rates.iloc[0]

    assert added_rate["Zone"] == "5"
    assert added_rate["Comparison Status"] == "Added"
    assert pd.isna(added_rate["Baseline List Rate"])
    assert added_rate["Proposed List Rate"] == Decimal("13.00")
    assert added_rate["List Rate Change"] is None
    assert added_rate["List Rate Change Percent"] is None
    assert bool(added_rate["Has Rate Change"]) is True


def test_removed_rate_is_identified(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
    baseline_rates: pd.DataFrame,
    proposed_rates: pd.DataFrame,
) -> None:
    result = compare_rate_cards(
        baseline_rate_card=baseline_rate_card,
        baseline_rates=baseline_rates,
        proposed_rate_card=proposed_rate_card,
        proposed_rates=proposed_rates,
    )

    removed_rate = result.removed_rates.iloc[0]

    assert removed_rate["Zone"] == "4"
    assert removed_rate["Comparison Status"] == "Removed"
    assert removed_rate["Baseline List Rate"] == Decimal("12.00")
    assert pd.isna(removed_rate["Proposed List Rate"])
    assert removed_rate["List Rate Change"] is None
    assert removed_rate["List Rate Change Percent"] is None
    assert bool(removed_rate["Has Rate Change"]) is True


def test_zero_baseline_rate_has_no_percent_change(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
) -> None:
    baseline_rates = build_rate_dataframe(
        [
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "2",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("0.00"),
                "OCT Rate": Decimal("0.00"),
            }
        ]
    )

    proposed_rates = build_rate_dataframe(
        [
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "2",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("1.00"),
                "OCT Rate": Decimal("0.50"),
            }
        ]
    )

    result = compare_rate_cards(
        baseline_rate_card=baseline_rate_card,
        baseline_rates=baseline_rates,
        proposed_rate_card=proposed_rate_card,
        proposed_rates=proposed_rates,
    )

    compared_rate = result.matched_rates.iloc[0]

    assert compared_rate["List Rate Change"] == Decimal("1.00")
    assert compared_rate["List Rate Change Percent"] is None
    assert compared_rate["OCT Rate Change"] == Decimal("0.50")
    assert compared_rate["OCT Rate Change Percent"] is None


def test_rate_decrease_is_calculated(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
) -> None:
    baseline_rates = build_rate_dataframe(
        [
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "2",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("10.00"),
                "OCT Rate": Decimal("8.00"),
            }
        ]
    )

    proposed_rates = build_rate_dataframe(
        [
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "2",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("9.00"),
                "OCT Rate": Decimal("7.20"),
            }
        ]
    )

    result = compare_rate_cards(
        baseline_rate_card=baseline_rate_card,
        baseline_rates=baseline_rates,
        proposed_rate_card=proposed_rate_card,
        proposed_rates=proposed_rates,
    )

    compared_rate = result.matched_rates.iloc[0]

    assert compared_rate["List Rate Change"] == Decimal("-1.00")
    assert (
        compared_rate["List Rate Change Percent"]
        == Decimal("-0.1000")
    )

    assert compared_rate["OCT Rate Change"] == Decimal("-0.80")
    assert (
        compared_rate["OCT Rate Change Percent"]
        == Decimal("-0.1000")
    )


def test_duplicate_rate_keys_are_rejected(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
    proposed_rates: pd.DataFrame,
) -> None:
    duplicate_baseline_rates = build_rate_dataframe(
        [
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "2",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("10.00"),
                "OCT Rate": Decimal("8.00"),
            },
            {
                "Carrier": "Test Carrier",
                "Service": "Ground",
                "Zone": "2",
                "Weight Break (lb)": Decimal("1.0000"),
                "List Rate": Decimal("10.50"),
                "OCT Rate": Decimal("8.25"),
            },
        ]
    )

    with pytest.raises(
        ValueError,
        match="duplicate rate keys",
    ):
        compare_rate_cards(
            baseline_rate_card=baseline_rate_card,
            baseline_rates=duplicate_baseline_rates,
            proposed_rate_card=proposed_rate_card,
            proposed_rates=proposed_rates,
        )


def test_missing_required_column_is_rejected(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
    baseline_rates: pd.DataFrame,
    proposed_rates: pd.DataFrame,
) -> None:
    invalid_proposed_rates = proposed_rates.drop(
        columns=["OCT Rate"]
    )

    with pytest.raises(
        ValueError,
        match="missing required columns: OCT Rate",
    ):
        compare_rate_cards(
            baseline_rate_card=baseline_rate_card,
            baseline_rates=baseline_rates,
            proposed_rate_card=proposed_rate_card,
            proposed_rates=invalid_proposed_rates,
        )


def test_proposed_card_before_baseline_is_rejected(
    baseline_rates: pd.DataFrame,
    proposed_rates: pd.DataFrame,
) -> None:
    baseline_rate_card = RateCard(
        name="Test Carrier 2027",
        effective_date=date(2027, 1, 1),
    )

    proposed_rate_card = RateCard(
        name="Test Carrier 2026",
        effective_date=date(2026, 1, 1),
    )

    with pytest.raises(
        ValueError,
        match=(
            "proposed rate card cannot be effective before "
            "the baseline rate card"
        ),
    ):
        compare_rate_cards(
            baseline_rate_card=baseline_rate_card,
            baseline_rates=baseline_rates,
            proposed_rate_card=proposed_rate_card,
            proposed_rates=proposed_rates,
        )


def test_result_detects_changes(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
    baseline_rates: pd.DataFrame,
    proposed_rates: pd.DataFrame,
) -> None:
    result = compare_rate_cards(
        baseline_rate_card=baseline_rate_card,
        baseline_rates=baseline_rates,
        proposed_rate_card=proposed_rate_card,
        proposed_rates=proposed_rates,
    )

    assert result.has_changes is True


def test_identical_cards_have_no_changes(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
    baseline_rates: pd.DataFrame,
) -> None:
    proposed_rates = baseline_rates.copy()

    result = compare_rate_cards(
        baseline_rate_card=baseline_rate_card,
        baseline_rates=baseline_rates,
        proposed_rate_card=proposed_rate_card,
        proposed_rates=proposed_rates,
    )

    assert result.summary.matched_rows == 3
    assert result.summary.added_rows == 0
    assert result.summary.removed_rows == 0
    assert result.has_changes is False