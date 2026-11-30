from __future__ import annotations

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
from rate_analysis.validation_summary import ValidationSummary


def render_page_header() -> None:
    """
    Render the rate-import page heading.
    """
    st.title("Rate Analysis Tool")

    st.write(
        "Import and validate carrier transportation rates."
    )


def render_file_uploader() -> Any:
    """
    Render and return the carrier-rate file uploader.
    """
    st.subheader("Carrier Rate File")

    uploaded_file = st.file_uploader(
        label="Upload a carrier rate workbook",
        type=SUPPORTED_FILE_TYPES,
        help=(
            "Supported formats: Excel .xlsx and comma-delimited .csv. "
            "For Excel files, the first worksheet will be imported."
        ),
    )

    required_columns = ", ".join(REQUIRED_COLUMNS)

    st.caption(
        f"Required columns: {required_columns}"
    )

    return uploaded_file


def render_empty_state() -> None:
    """
    Render the page before a file has been uploaded.
    """
    st.info(
        "Upload an XLSX or CSV carrier rate file "
        "to begin validation."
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
        with st.expander("Detected Columns", expanded=True):
            for column_name in result.detected_columns:
                st.write(f"- {column_name}")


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
            validation_issues["Severity"] == severity_filter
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