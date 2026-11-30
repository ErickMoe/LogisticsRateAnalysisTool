from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd
import streamlit as st

from rate_analysis.constants import (
    ERROR_SEVERITY,
    REQUIRED_COLUMNS,
    SUPPORTED_FILE_TYPES,
    WARNING_SEVERITY,
)
from rate_analysis.display_formatting import (
    prepare_valid_rates_for_display,
)
from rate_analysis.import_result import RateImportResult
from rate_analysis.models.rate_card import RateCard
from rate_analysis.pages.rate_import_state import (
    RateImportFormValues,
)
from rate_analysis.validation_summary import ValidationSummary


def render_page_header() -> None:
    """
    Render the rate-import page heading.
    """
    st.title("Rate Analysis Tool")

    st.write(
        "Import and validate carrier transportation rates."
    )


def render_import_form() -> tuple[
    RateImportFormValues,
    Any,
    bool,
]:
    """
    Render the complete rate-card import form.

    Returns:
        Metadata form values
        Uploaded file
        Whether the form was submitted
    """
    st.subheader("Rate Card Details")

    with st.form(
        key="rate_card_import_form",
        clear_on_submit=False,
    ):
        metadata_columns = st.columns([2, 1])

        with metadata_columns[0]:
            rate_card_name = st.text_input(
                label="Rate Card Name",
                placeholder="Example: UPS OCT 2027",
                help=(
                    "Enter a descriptive name that identifies this "
                    "complete set of carrier rates."
                ),
            )

        with metadata_columns[1]:
            effective_date = st.date_input(
                label="Effective Date",
                value=None,
                help=(
                    "Enter the date on which the imported rates "
                    "become effective."
                ),
            )

        st.subheader("Carrier Rate File")

        uploaded_file = st.file_uploader(
            label="Upload a carrier rate workbook",
            type=SUPPORTED_FILE_TYPES,
            help=(
                "Supported formats: Excel .xlsx and "
                "comma-delimited .csv. For Excel files, the first "
                "worksheet will be imported."
            ),
        )

        required_columns = ", ".join(REQUIRED_COLUMNS)

        st.caption(
            f"Required columns: {required_columns}"
        )

        submitted = st.form_submit_button(
            label="Import and Validate Rate Card",
            type="primary",
        )

    form_values = RateImportFormValues(
        rate_card_name=rate_card_name,
        effective_date=_normalize_date_input(effective_date),
    )

    return form_values, uploaded_file, submitted


def _normalize_date_input(
    value: Any,
) -> date | None:
    """
    Normalize Streamlit's date input into one date or None.
    """
    if value is None:
        return None

    if isinstance(value, date):
        return value

    return None


def render_form_errors(
    errors: list[str],
) -> None:
    """
    Render metadata-form validation errors.
    """
    st.error("Rate card details are incomplete.")

    for error_message in errors:
        st.write(f"- {error_message}")


def render_missing_file_error() -> None:
    """
    Render the required-file validation message.
    """
    st.error("A carrier rate file is required.")


def render_empty_state() -> None:
    """
    Render initial instructions before form submission.
    """
    st.info(
        "Enter the rate-card details, upload an XLSX or CSV file, "
        "and select Import and Validate Rate Card."
    )


def render_import_errors(
    result: RateImportResult,
) -> None:
    """
    Render file-reading or structural validation errors.
    """
    st.error("Validation Failed")

    for error_message in result.errors:
        st.write(f"- {error_message}")

    if result.detected_columns:
        with st.expander(
            "Detected Columns",
            expanded=True,
        ):
            for column_name in result.detected_columns:
                st.write(f"- {column_name}")


def render_rate_card_summary(
    rate_card: RateCard,
    valid_rates: pd.DataFrame,
) -> None:
    """
    Render identifying metadata and a high-level description of
    the imported carrier rates.
    """
    st.subheader("Rate Card Summary")

    carriers = _get_unique_display_values(
        valid_rates,
        "Carrier",
    )

    services = _get_unique_display_values(
        valid_rates,
        "Service",
    )

    zones = _get_unique_display_values(
        valid_rates,
        "Zone",
    )

    summary_columns = st.columns(2)

    with summary_columns[0]:
        st.markdown("**Rate Card Name**")
        st.write(rate_card.name)

        st.markdown("**Effective Date**")
        st.write(rate_card.display_effective_date)

    with summary_columns[1]:
        st.markdown("**Carriers**")
        st.write(
            ", ".join(carriers)
            if carriers
            else "None"
        )

        st.markdown("**Services**")
        st.write(
            ", ".join(services)
            if services
            else "None"
        )

        st.markdown("**Zones**")
        st.write(
            ", ".join(zones)
            if zones
            else "None"
        )


def _get_unique_display_values(
    dataframe: pd.DataFrame,
    column_name: str,
) -> list:
    """
    Return unique nonblank values sorted case-insensitively.
    """
    if dataframe.empty or column_name not in dataframe.columns:
        return []

    values = {
        str(value).strip()
        for value in dataframe[column_name].dropna()
        if str(value).strip()
    }

    return sorted(
        values,
        key=str.casefold,
    )


def render_validation_status(
    summary: ValidationSummary,
) -> None:
    """
    Render the file-level validation status.
    """
    if summary.has_errors:
        st.error(
            "Validation Failed: "
            f"{summary.error_rows:,} row(s) contain blocking errors. "
            "Correct the errors and upload the file again."
        )

    elif summary.has_warnings:
        st.warning(
            "File Valid With Warnings: "
            f"All {summary.valid_rows:,} row(s) are usable, but "
            f"{summary.warning_rows:,} row(s) should be reviewed."
        )

    else:
        st.success(
            "File Valid: "
            f"All {summary.valid_rows:,} carrier rate row(s) "
            "passed validation."
        )


def render_summary_metrics(
    summary: ValidationSummary,
) -> None:
    """
    Render the five validation summary metrics.
    """
    metric_columns = st.columns(5)

    metric_columns[0].metric(
        label="Rows Loaded",
        value=f"{summary.rows_loaded:,}",
    )

    metric_columns[1].metric(
        label="Valid Rows",
        value=f"{summary.valid_rows:,}",
    )

    metric_columns[2].metric(
        label="Rows with Errors",
        value=f"{summary.error_rows:,}",
    )

    metric_columns[3].metric(
        label="Rows with Warnings",
        value=f"{summary.warning_rows:,}",
    )

    metric_columns[4].metric(
        label="Duplicate Rows",
        value=f"{summary.duplicate_rows:,}",
    )


def render_results_tabs(
    source_data: pd.DataFrame,
    valid_rates: pd.DataFrame,
    validation_issues: pd.DataFrame,
) -> None:
    """
    Render validated rates, validation issues, and source data.
    """
    valid_rates_tab, issues_tab, source_tab = st.tabs(
        [
            "Valid Rates",
            "Validation Issues",
            "Source Preview",
        ]
    )

    with valid_rates_tab:
        _render_valid_rates_tab(valid_rates)

    with issues_tab:
        _render_validation_issues_tab(validation_issues)

    with source_tab:
        _render_source_preview_tab(source_data)


def _render_valid_rates_tab(
    valid_rates: pd.DataFrame,
) -> None:
    """
    Render normalized rows without blocking errors.
    """
    st.subheader("Normalized Valid Rates")

    st.caption(
        "Rows with blocking errors are excluded. Rows with warnings "
        "remain available for review."
    )

    if valid_rates.empty:
        st.warning(
            "No valid carrier rate rows are available."
        )
        return

    valid_display_data = prepare_valid_rates_for_display(
        valid_rates
    )

    st.dataframe(
        valid_display_data,
        width="stretch",
        hide_index=True,
    )


def _render_validation_issues_tab(
    validation_issues: pd.DataFrame,
) -> None:
    """
    Render validation issues with a severity filter.
    """
    st.subheader("Validation Issues")

    if validation_issues.empty:
        st.success(
            "No validation errors or warnings were found."
        )
        return

    severity_filter = st.selectbox(
        label="Severity",
        options=[
            "All",
            ERROR_SEVERITY,
            WARNING_SEVERITY,
        ],
    )

    if severity_filter == "All":
        filtered_issues = validation_issues.copy()

    else:
        filtered_issues = validation_issues.loc[
            validation_issues["Severity"]
            == severity_filter
        ].copy()

    st.caption(
        f"Displaying {len(filtered_issues):,} of "
        f"{len(validation_issues):,} validation issue(s)."
    )

    st.dataframe(
        filtered_issues,
        width="stretch",
        hide_index=True,
    )


def _render_source_preview_tab(
    source_data: pd.DataFrame,
) -> None:
    """
    Render source values exactly as imported.
    """
    st.subheader("Original Uploaded Data")

    st.caption(
        "This view shows the source values as they were read "
        "from the uploaded file."
    )

    source_preview = source_data.copy()

    source_preview.insert(
        loc=0,
        column="Excel Row",
        value=range(
            2,
            len(source_preview) + 2,
        ),
    )

    st.dataframe(
        source_preview,
        width="stretch",
        hide_index=True,
    )