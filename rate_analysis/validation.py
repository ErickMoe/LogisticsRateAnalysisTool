from __future__ import annotations

from decimal import Decimal
from typing import Any

import pandas as pd

from rate_analysis.constants import (
    CURRENCY_PRECISION,
    ERROR_SEVERITY,
    ISSUE_COLUMNS,
    WARNING_SEVERITY,
    WEIGHT_PRECISION,
)
from rate_analysis.normalization import (
    display_source_value,
    normalize_text,
    normalize_zone,
    parse_decimal,
)


def add_issue(
    issues: list[dict[str, Any]],
    excel_row: int,
    field: str,
    severity: str,
    value: Any,
    message: str,
) -> None:
    """
    Add one validation issue to the issue collection.
    """
    issues.append(
        {
            "Excel Row": excel_row,
            "Field": field,
            "Severity": severity,
            "Value": display_source_value(value),
            "Message": message,
        }
    )


def validate_rate_data(
    source_data: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Normalize and validate carrier rate rows.

    Returns:
        normalized_data:
            One normalized record for every source row.

        valid_rates:
            Normalized records that contain no blocking errors.

        issues_data:
            Every validation error and warning.
    """
    normalized_records: list[dict[str, Any]] = []
    issues: list[dict[str, Any]] = []

    for dataframe_index, source_row in source_data.iterrows():
        excel_row = dataframe_index + 2

        normalized_record = _validate_rate_row(
            source_row=source_row,
            excel_row=excel_row,
            issues=issues,
        )

        normalized_records.append(normalized_record)

    normalized_data = pd.DataFrame(normalized_records)

    _validate_duplicate_rate_keys(
        normalized_records=normalized_records,
        issues=issues,
    )

    issues_data = _build_issues_dataframe(issues)

    valid_rates = _build_valid_rates_dataframe(
        normalized_data=normalized_data,
        issues_data=issues_data,
    )

    return normalized_data, valid_rates, issues_data


def _validate_rate_row(
    source_row: pd.Series,
    excel_row: int,
    issues: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Normalize and validate one carrier-rate row.
    """
    carrier = normalize_text(source_row["Carrier"])
    service = normalize_text(source_row["Service"])
    zone = normalize_zone(source_row["Zone"])

    weight_break, weight_error = parse_decimal(
        source_row["Weight Break (lb)"],
        WEIGHT_PRECISION,
    )

    list_rate, list_rate_error = parse_decimal(
        source_row["List Rate"],
        CURRENCY_PRECISION,
    )

    oct_rate, oct_rate_error = parse_decimal(
        source_row["OCT Rate"],
        CURRENCY_PRECISION,
    )

    _validate_required_text(
        issues=issues,
        excel_row=excel_row,
        field="Carrier",
        source_value=source_row["Carrier"],
        normalized_value=carrier,
    )

    _validate_required_text(
        issues=issues,
        excel_row=excel_row,
        field="Service",
        source_value=source_row["Service"],
        normalized_value=service,
    )

    _validate_required_text(
        issues=issues,
        excel_row=excel_row,
        field="Zone",
        source_value=source_row["Zone"],
        normalized_value=zone,
    )

    _validate_positive_weight(
        issues=issues,
        excel_row=excel_row,
        source_value=source_row["Weight Break (lb)"],
        normalized_value=weight_break,
        parsing_error=weight_error,
    )

    _validate_nonnegative_rate(
        issues=issues,
        excel_row=excel_row,
        field="List Rate",
        source_value=source_row["List Rate"],
        normalized_value=list_rate,
        parsing_error=list_rate_error,
    )

    _validate_nonnegative_rate(
        issues=issues,
        excel_row=excel_row,
        field="OCT Rate",
        source_value=source_row["OCT Rate"],
        normalized_value=oct_rate,
        parsing_error=oct_rate_error,
    )

    _validate_oct_rate_relationship(
        issues=issues,
        excel_row=excel_row,
        source_value=source_row["OCT Rate"],
        list_rate=list_rate,
        oct_rate=oct_rate,
    )

    return {
        "Excel Row": excel_row,
        "Carrier": carrier,
        "Service": service,
        "Zone": zone,
        "Weight Break (lb)": weight_break,
        "List Rate": list_rate,
        "OCT Rate": oct_rate,
    }


def _validate_required_text(
    issues: list[dict[str, Any]],
    excel_row: int,
    field: str,
    source_value: Any,
    normalized_value: str | None,
) -> None:
    """
    Validate one required text field.
    """
    if normalized_value is not None:
        return

    add_issue(
        issues=issues,
        excel_row=excel_row,
        field=field,
        severity=ERROR_SEVERITY,
        value=source_value,
        message=f"{field} is required.",
    )


def _validate_positive_weight(
    issues: list[dict[str, Any]],
    excel_row: int,
    source_value: Any,
    normalized_value: Decimal | None,
    parsing_error: str | None,
) -> None:
    """
    Validate the weight-break value.
    """
    if parsing_error is not None:
        add_issue(
            issues=issues,
            excel_row=excel_row,
            field="Weight Break (lb)",
            severity=ERROR_SEVERITY,
            value=source_value,
            message=parsing_error,
        )
        return

    if normalized_value is not None and normalized_value <= 0:
        add_issue(
            issues=issues,
            excel_row=excel_row,
            field="Weight Break (lb)",
            severity=ERROR_SEVERITY,
            value=source_value,
            message="Weight Break (lb) must be greater than zero.",
        )


def _validate_nonnegative_rate(
    issues: list[dict[str, Any]],
    excel_row: int,
    field: str,
    source_value: Any,
    normalized_value: Decimal | None,
    parsing_error: str | None,
) -> None:
    """
    Validate List Rate or OCT Rate.
    """
    if parsing_error is not None:
        add_issue(
            issues=issues,
            excel_row=excel_row,
            field=field,
            severity=ERROR_SEVERITY,
            value=source_value,
            message=parsing_error,
        )
        return

    if normalized_value is not None and normalized_value < 0:
        add_issue(
            issues=issues,
            excel_row=excel_row,
            field=field,
            severity=ERROR_SEVERITY,
            value=source_value,
            message=f"{field} cannot be negative.",
        )


def _validate_oct_rate_relationship(
    issues: list[dict[str, Any]],
    excel_row: int,
    source_value: Any,
    list_rate: Decimal | None,
    oct_rate: Decimal | None,
) -> None:
    """
    Warn when the OCT rate is greater than the list rate.
    """
    if list_rate is None or oct_rate is None:
        return

    if list_rate < 0 or oct_rate < 0:
        return

    if oct_rate <= list_rate:
        return

    add_issue(
        issues=issues,
        excel_row=excel_row,
        field="OCT Rate",
        severity=WARNING_SEVERITY,
        value=source_value,
        message="OCT Rate exceeds List Rate.",
    )


def _validate_duplicate_rate_keys(
    normalized_records: list[dict[str, Any]],
    issues: list[dict[str, Any]],
) -> None:
    """
    Detect duplicate carrier, service, zone, and weight combinations.
    """
    duplicate_groups: dict[
        tuple[str, str, str, Decimal],
        list[int],
    ] = {}

    for record in normalized_records:
        carrier = record["Carrier"]
        service = record["Service"]
        zone = record["Zone"]
        weight_break = record["Weight Break (lb)"]

        if (
            carrier is None
            or service is None
            or zone is None
            or weight_break is None
            or weight_break <= 0
        ):
            continue

        rate_key = (
            carrier.casefold(),
            service.casefold(),
            zone.casefold(),
            weight_break,
        )

        duplicate_groups.setdefault(
            rate_key,
            [],
        ).append(record["Excel Row"])

    for duplicate_rows in duplicate_groups.values():
        if len(duplicate_rows) <= 1:
            continue

        row_list = ", ".join(
            str(row_number)
            for row_number in duplicate_rows
        )

        for duplicate_row in duplicate_rows:
            other_rows = [
                row_number
                for row_number in duplicate_rows
                if row_number != duplicate_row
            ]

            other_row_list = ", ".join(
                str(row_number)
                for row_number in other_rows
            )

            add_issue(
                issues=issues,
                excel_row=duplicate_row,
                field="Rate Key",
                severity=ERROR_SEVERITY,
                value=f"Rows {row_list}",
                message=(
                    "Duplicate Carrier, Service, Zone, and "
                    "Weight Break combination. Also found on "
                    f"Excel row(s): {other_row_list}."
                ),
            )


def _build_issues_dataframe(
    issues: list[dict[str, Any]],
) -> pd.DataFrame:
    """
    Build and sort the validation-issues DataFrame.
    """
    issues_data = pd.DataFrame(
        issues,
        columns=ISSUE_COLUMNS,
    )

    if issues_data.empty:
        return issues_data

    return issues_data.sort_values(
        by=[
            "Excel Row",
            "Severity",
            "Field",
        ],
        ascending=[
            True,
            True,
            True,
        ],
    ).reset_index(drop=True)


def _build_valid_rates_dataframe(
    normalized_data: pd.DataFrame,
    issues_data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Exclude rows with blocking errors and sort the remaining rates.
    """
    rows_with_errors: set[int] = set()

    if not issues_data.empty:
        rows_with_errors = set(
            issues_data.loc[
                issues_data["Severity"] == ERROR_SEVERITY,
                "Excel Row",
            ].tolist()
        )

    valid_rates = normalized_data.loc[
        ~normalized_data["Excel Row"].isin(rows_with_errors)
    ].copy()

    if valid_rates.empty:
        return valid_rates

    valid_rates["_CarrierSort"] = (
        valid_rates["Carrier"]
        .astype(str)
        .str.casefold()
    )

    valid_rates["_ServiceSort"] = (
        valid_rates["Service"]
        .astype(str)
        .str.casefold()
    )

    valid_rates["_ZoneSort"] = (
        valid_rates["Zone"]
        .astype(str)
        .str.casefold()
    )

    valid_rates = valid_rates.sort_values(
        by=[
            "_CarrierSort",
            "_ServiceSort",
            "_ZoneSort",
            "Weight Break (lb)",
        ]
    )

    valid_rates = valid_rates.drop(
        columns=[
            "_CarrierSort",
            "_ServiceSort",
            "_ZoneSort",
        ]
    )

    return valid_rates.reset_index(drop=True)