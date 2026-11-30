from typing import Any

import pandas as pd

from rate_analysis.constants import REQUIRED_COLUMNS


def format_weight(value: Any) -> str:
    """
    Display a weight break with four decimal places.
    """
    if value is None or pd.isna(value):
        return ""

    return f"{value:.4f}"


def format_currency(value: Any) -> str:
    """
    Display a monetary value with two decimal places.
    """
    if value is None or pd.isna(value):
        return ""

    return f"${value:,.2f}"


def prepare_valid_rates_for_display(
    valid_rates: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepare normalized rates for Streamlit display.

    This returns a new DataFrame and does not change the normalized data.
    """
    display_data = valid_rates[
        REQUIRED_COLUMNS
    ].copy()

    display_data["Weight Break (lb)"] = display_data[
        "Weight Break (lb)"
    ].apply(format_weight)

    display_data["List Rate"] = display_data[
        "List Rate"
    ].apply(format_currency)

    display_data["OCT Rate"] = display_data[
        "OCT Rate"
    ].apply(format_currency)

    return display_data