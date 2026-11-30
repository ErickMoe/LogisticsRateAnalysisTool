from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

import pandas as pd

from rate_analysis.comparison_result import (
    ComparisonSummary,
    RateCardComparisonResult,
)
from rate_analysis.constants import REQUIRED_COLUMNS
from rate_analysis.models.rate_card import RateCard


RATE_KEY_COLUMNS = [
    "Carrier",
    "Service",
    "Zone",
    "Weight Break (lb)",
]

RATE_VALUE_COLUMNS = [
    "List Rate",
    "OCT Rate",
]

COMPARISON_COLUMNS = [
    "Carrier",
    "Service",
    "Zone",
    "Weight Break (lb)",
    "Baseline List Rate",
    "Proposed List Rate",
    "List Rate Change",
    "List Rate Change Percent",
    "Baseline OCT Rate",
    "Proposed OCT Rate",
    "OCT Rate Change",
    "OCT Rate Change Percent",
    "Comparison Status",
    "Has Rate Change",
]

CURRENCY_PRECISION = Decimal("0.01")
PERCENT_PRECISION = Decimal("0.0001")


def compare_rate_cards(
    baseline_rate_card: RateCard,
    baseline_rates: pd.DataFrame,
    proposed_rate_card: RateCard,
    proposed_rates: pd.DataFrame,
) -> RateCardComparisonResult:
    """
    Compare two validated carrier rate cards.

    Rates are matched by:
        Carrier
        Service
        Zone
        Weight Break (lb)

    The function expects normalized and validated rate DataFrames.
    It does not perform import validation.
    """
    _validate_comparison_input(
        dataframe=baseline_rates,
        input_name="baseline_rates",
    )

    _validate_comparison_input(
        dataframe=proposed_rates,
        input_name="proposed_rates",
    )

    _validate_rate_card_order(
        baseline_rate_card=baseline_rate_card,
        proposed_rate_card=proposed_rate_card,
    )

    baseline_prepared = _prepare_rate_data(
        dataframe=baseline_rates,
        rate_prefix="Baseline",
    )

    proposed_prepared = _prepare_rate_data(
        dataframe=proposed_rates,
        rate_prefix="Proposed",
    )

    comparison_data = baseline_prepared.merge(
        proposed_prepared,
        how="outer",
        on=RATE_KEY_COLUMNS,
        indicator=True,
        validate="one_to_one",
    )

    comparison_data["Comparison Status"] = (
        comparison_data["_merge"].map(
            {
                "both": "Matched",
                "right_only": "Added",
                "left_only": "Removed",
            }
        )
    )

    comparison_data = comparison_data.drop(
        columns=["_merge"]
    )

    comparison_data = _calculate_rate_changes(
        comparison_data
    )

    comparison_data = _sort_comparison_data(
        comparison_data
    )

    comparison_data = comparison_data[
        COMPARISON_COLUMNS
    ].reset_index(drop=True)

    matched_rates = _filter_comparison_status(
        comparison_data=comparison_data,
        status="Matched",
    )

    added_rates = _filter_comparison_status(
        comparison_data=comparison_data,
        status="Added",
    )

    removed_rates = _filter_comparison_status(
        comparison_data=comparison_data,
        status="Removed",
    )

    summary = ComparisonSummary(
        baseline_rows=len(baseline_rates),
        proposed_rows=len(proposed_rates),
        matched_rows=len(matched_rates),
        added_rows=len(added_rates),
        removed_rows=len(removed_rates),
    )

    return RateCardComparisonResult(
        baseline_rate_card=baseline_rate_card,
        proposed_rate_card=proposed_rate_card,
        comparison_data=comparison_data,
        matched_rates=matched_rates,
        added_rates=added_rates,
        removed_rates=removed_rates,
        summary=summary,
    )


def _validate_comparison_input(
    dataframe: pd.DataFrame,
    input_name: str,
) -> None:
    """
    Confirm that comparison input contains the core rate columns.
    """
    if dataframe is None:
        raise ValueError(
            f"{input_name} cannot be None."
        )

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in dataframe.columns
    ]

    if missing_columns:
        formatted_columns = ", ".join(missing_columns)

        raise ValueError(
            f"{input_name} is missing required columns: "
            f"{formatted_columns}."
        )

    _validate_unique_rate_keys(
        dataframe=dataframe,
        input_name=input_name,
    )


def _validate_unique_rate_keys(
    dataframe: pd.DataFrame,
    input_name: str,
) -> None:
    """
    Prevent ambiguous comparisons caused by duplicate rate keys.
    """
    if dataframe.empty:
        return

    duplicate_mask = dataframe.duplicated(
        subset=RATE_KEY_COLUMNS,
        keep=False,
    )

    if not duplicate_mask.any():
        return

    duplicate_count = int(duplicate_mask.sum())

    raise ValueError(
        f"{input_name} contains {duplicate_count} row(s) "
        "with duplicate rate keys."
    )


def _validate_rate_card_order(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
) -> None:
    """
    Ensure that the proposed card is not effective before the baseline.

    Equal dates are allowed because contract revisions can share an
    effective date.
    """
    if (
        proposed_rate_card.effective_date
        < baseline_rate_card.effective_date
    ):
        raise ValueError(
            "The proposed rate card cannot be effective before "
            "the baseline rate card."
        )


def _prepare_rate_data(
    dataframe: pd.DataFrame,
    rate_prefix: str,
) -> pd.DataFrame:
    """
    Select comparison fields and rename rate-value columns.
    """
    prepared_data = dataframe[
        RATE_KEY_COLUMNS + RATE_VALUE_COLUMNS
    ].copy()

    prepared_data = prepared_data.rename(
        columns={
            "List Rate": f"{rate_prefix} List Rate",
            "OCT Rate": f"{rate_prefix} OCT Rate",
        }
    )

    return prepared_data


def _calculate_rate_changes(
    comparison_data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Calculate rate changes for matched comparison rows.
    """
    result = comparison_data.copy()

    list_change_values: list[Decimal | None] = []
    list_change_percent_values: list[Decimal | None] = []
    oct_change_values: list[Decimal | None] = []
    oct_change_percent_values: list[Decimal | None] = []
    has_rate_change_values: list[bool] = []

    for _, row in result.iterrows():
        if row["Comparison Status"] != "Matched":
            list_change_values.append(None)
            list_change_percent_values.append(None)
            oct_change_values.append(None)
            oct_change_percent_values.append(None)
            has_rate_change_values.append(True)
            continue

        baseline_list_rate = _to_decimal(
            row["Baseline List Rate"]
        )

        proposed_list_rate = _to_decimal(
            row["Proposed List Rate"]
        )

        baseline_oct_rate = _to_decimal(
            row["Baseline OCT Rate"]
        )

        proposed_oct_rate = _to_decimal(
            row["Proposed OCT Rate"]
        )

        list_change = _calculate_currency_change(
            baseline_value=baseline_list_rate,
            proposed_value=proposed_list_rate,
        )

        list_change_percent = _calculate_percent_change(
            baseline_value=baseline_list_rate,
            proposed_value=proposed_list_rate,
        )

        oct_change = _calculate_currency_change(
            baseline_value=baseline_oct_rate,
            proposed_value=proposed_oct_rate,
        )

        oct_change_percent = _calculate_percent_change(
            baseline_value=baseline_oct_rate,
            proposed_value=proposed_oct_rate,
        )

        list_change_values.append(list_change)
        list_change_percent_values.append(
            list_change_percent
        )

        oct_change_values.append(oct_change)
        oct_change_percent_values.append(
            oct_change_percent
        )

        has_rate_change_values.append(
            list_change != Decimal("0.00")
            or oct_change != Decimal("0.00")
        )

    result["List Rate Change"] = list_change_values

    result["List Rate Change Percent"] = (
        list_change_percent_values
    )

    result["OCT Rate Change"] = oct_change_values

    result["OCT Rate Change Percent"] = (
        oct_change_percent_values
    )

    result["Has Rate Change"] = has_rate_change_values

    return result


def _to_decimal(
    value: Any,
) -> Decimal:
    """
    Convert a normalized DataFrame value to Decimal.
    """
    if isinstance(value, Decimal):
        return value

    return Decimal(str(value))


def _calculate_currency_change(
    baseline_value: Decimal,
    proposed_value: Decimal,
) -> Decimal:
    """
    Calculate proposed minus baseline currency.
    """
    return (
        proposed_value - baseline_value
    ).quantize(
        CURRENCY_PRECISION,
        rounding=ROUND_HALF_UP,
    )


def _calculate_percent_change(
    baseline_value: Decimal,
    proposed_value: Decimal,
) -> Decimal | None:
    """
    Calculate rate change as a decimal percentage.

    Example:
        0.0500 represents 5.00%.

    Percentage change is undefined when the baseline is zero.
    """
    if baseline_value == 0:
        return None

    return (
        (proposed_value / baseline_value)
        - Decimal("1")
    ).quantize(
        PERCENT_PRECISION,
        rounding=ROUND_HALF_UP,
    )


def _filter_comparison_status(
    comparison_data: pd.DataFrame,
    status: str,
) -> pd.DataFrame:
    """
    Return comparison records with one status.
    """
    return comparison_data.loc[
        comparison_data["Comparison Status"] == status
    ].copy().reset_index(drop=True)


def _sort_comparison_data(
    comparison_data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Sort comparison rows by rate key.
    """
    sorted_data = comparison_data.copy()

    sorted_data["_CarrierSort"] = (
        sorted_data["Carrier"]
        .astype(str)
        .str.casefold()
    )

    sorted_data["_ServiceSort"] = (
        sorted_data["Service"]
        .astype(str)
        .str.casefold()
    )

    sorted_data["_ZoneSort"] = (
        sorted_data["Zone"]
        .astype(str)
        .str.casefold()
    )

    sorted_data = sorted_data.sort_values(
        by=[
            "_CarrierSort",
            "_ServiceSort",
            "_ZoneSort",
            "Weight Break (lb)",
        ]
    )

    return sorted_data.drop(
        columns=[
            "_CarrierSort",
            "_ServiceSort",
            "_ZoneSort",
        ]
    )