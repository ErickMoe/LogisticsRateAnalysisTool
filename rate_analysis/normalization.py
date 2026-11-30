from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

import pandas as pd


def is_blank(value: Any) -> bool:
    """
    Return True when an imported value should be treated as missing.
    """
    if value is None:
        return True

    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        pass

    return str(value).strip() == ""


def normalize_text(value: Any) -> str | None:
    """
    Trim surrounding whitespace from a text value.
    """
    if is_blank(value):
        return None

    return str(value).strip()


def normalize_zone(value: Any) -> str | None:
    """
    Preserve zones as text while removing Excel's unnecessary
    decimal suffix from whole-number zones.

    Examples:
        4.0 becomes "4"
        "Local" remains "Local"
        "A" remains "A"
    """
    if is_blank(value):
        return None

    if isinstance(value, int):
        return str(value)

    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    text_value = str(value).strip()

    try:
        numeric_value = Decimal(text_value)

        if numeric_value == numeric_value.to_integral_value():
            return str(int(numeric_value))

    except InvalidOperation:
        pass

    return text_value


def normalize_decimal_text(value: Any) -> str:
    """
    Prepare an imported numeric value for Decimal conversion.

    Removes:
        Dollar signs
        Commas
        Spaces

    Parentheses are interpreted as negative values.

    Examples:
        "$12.50" becomes "12.50"
        "1,245.00" becomes "1245.00"
        "(5.00)" becomes "-5.00"
    """
    text_value = str(value).strip()

    text_value = text_value.replace("$", "")
    text_value = text_value.replace(",", "")
    text_value = text_value.replace(" ", "")

    if (
        text_value.startswith("(")
        and text_value.endswith(")")
    ):
        text_value = f"-{text_value[1:-1]}"

    return text_value


def parse_decimal(
    value: Any,
    precision: Decimal,
) -> tuple[Decimal | None, str | None]:
    """
    Convert an imported value into a normalized Decimal.

    Returns:
        A tuple containing:
        1. The normalized Decimal, or None
        2. An error message, or None
    """
    if is_blank(value):
        return None, "Value is required."

    try:
        decimal_value = Decimal(
            normalize_decimal_text(value)
        )

    except (InvalidOperation, ValueError):
        return None, "Value must be numeric."

    if not decimal_value.is_finite():
        return None, "Value must be a finite number."

    normalized_value = decimal_value.quantize(
        precision,
        rounding=ROUND_HALF_UP,
    )

    return normalized_value, None


def display_source_value(value: Any) -> str:
    """
    Convert a source value into readable validation text.
    """
    if is_blank(value):
        return "(blank)"

    return str(value)