from __future__ import annotations

from typing import Any

import pandas as pd


COMPARISON_DISPLAY_COLUMNS = [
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
]


def format_weight(value: Any) -> str:
    """
    Display a weight break using four decimal places.
    """
    if _is_missing(value):
        return ""

    return f"{value:.4f}"


def format_currency(value: Any) -> str:
    """
    Display a monetary value using two decimal places.
    """
    if _is_missing(value):
        return ""

    return f"${value:,.2f}"


def format_percent(value: Any) -> str:
    """
    Display a decimal ratio as a percentage.

    Example:
        Decimal("0.0500") becomes "5.00%".
    """
    if _is_missing(value):
        return ""

    return f"{value:.2%}"


def prepare_comparison_for_display(
    comparison_data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Return a display-safe copy of comparison data.

    The original comparison DataFrame remains unchanged.
    """
    if comparison_data.empty:
        return pd.DataFrame(
            columns=COMPARISON_DISPLAY_COLUMNS
        )

    display_data = comparison_data[
        COMPARISON_DISPLAY_COLUMNS
    ].copy()

    display_data["Weight Break (lb)"] = display_data[
        "Weight Break (lb)"
    ].apply(format_weight)

    currency_columns = [
        "Baseline List Rate",
        "Proposed List Rate",
        "List Rate Change",
        "Baseline OCT Rate",
        "Proposed OCT Rate",
        "OCT Rate Change",
    ]

    for column_name in currency_columns:
        display_data[column_name] = display_data[
            column_name
        ].apply(format_currency)

    percent_columns = [
        "List Rate Change Percent",
        "OCT Rate Change Percent",
    ]

    for column_name in percent_columns:
        display_data[column_name] = display_data[
            column_name
        ].apply(format_percent)

    return display_data


def _is_missing(value: Any) -> bool:
    """
    Return True for None, NaN, or pandas missing values.
    """
    if value is None:
        return True

    try:
        missing_result = pd.isna(value)

        if isinstance(missing_result, bool):
            return missing_result

    except (TypeError, ValueError):
        pass

    return False