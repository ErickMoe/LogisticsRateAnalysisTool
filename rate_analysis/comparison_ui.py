from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd
import streamlit as st

from rate_analysis.comparison_display import (
    prepare_comparison_for_display,
)
from rate_analysis.comparison_result import (
    RateCardComparisonResult,
)
from rate_analysis.constants import (
    REQUIRED_COLUMNS,
    SUPPORTED_FILE_TYPES,
)
from rate_analysis.import_result import RateImportResult
from rate_analysis.models.rate_card import RateCard
from rate_analysis.pages.rate_import_state import (
    RateImportFormValues,
)


def render_comparison_page_header() -> None:
    """
    Render the rate-card comparison page heading.
    """
    st.title("Rate Card Comparison")

    st.write(
        "Compare a baseline carrier rate card against a proposed "
        "rate card using carrier, service, zone, and weight break."
    )


def render_comparison_form() -> tuple[
    RateImportFormValues,
    Any,
    RateImportFormValues,
    Any,
    bool,
]:
    """
    Render baseline and proposed rate-card inputs.

    Returns:
        Baseline metadata
        Baseline uploaded file
        Proposed metadata
        Proposed uploaded file
        Submission status
    """
    with st.form(
        key="rate_card_comparison_form",
        clear_on_submit=False,
    ):
        baseline_column, proposed_column = st.columns(2)

        with baseline_column:
            st.subheader("Baseline Rate Card")

            baseline_name = st.text_input(
                label="Baseline Rate Card Name",
                placeholder="Example: UPS OCT 2026",
                key="comparison_baseline_name",
            )

            baseline_effective_date = st.date_input(
                label="Baseline Effective Date",
                value=None,
                key="comparison_baseline_effective_date",
            )

            baseline_file = st.file_uploader(
                label="Baseline Rate File",
                type=SUPPORTED_FILE_TYPES,
                key="comparison_baseline_file",
                help=(
                    "Upload the current or earlier carrier rate card."
                ),
            )

        with proposed_column:
            st.subheader("Proposed Rate Card")

            proposed_name = st.text_input(
                label="Proposed Rate Card Name",
                placeholder="Example: UPS OCT 2027",
                key="comparison_proposed_name",
            )

            proposed_effective_date = st.date_input(
                label="Proposed Effective Date",
                value=None,
                key="comparison_proposed_effective_date",
            )

            proposed_file = st.file_uploader(
                label="Proposed Rate File",
                type=SUPPORTED_FILE_TYPES,
                key="comparison_proposed_file",
                help=(
                    "Upload the proposed or later carrier rate card."
                ),
            )

        required_columns = ", ".join(REQUIRED_COLUMNS)

        st.caption(
            f"Both files require these columns: {required_columns}"
        )

        submitted = st.form_submit_button(
            label="Compare Rate Cards",
            type="primary",
        )

    baseline_values = RateImportFormValues(
        rate_card_name=baseline_name,
        effective_date=_normalize_date_input(
            baseline_effective_date
        ),
    )

    proposed_values = RateImportFormValues(
        rate_card_name=proposed_name,
        effective_date=_normalize_date_input(
            proposed_effective_date
        ),
    )

    return (
        baseline_values,
        baseline_file,
        proposed_values,
        proposed_file,
        submitted,
    )


def render_comparison_empty_state() -> None:
    """
    Render instructions before comparison submission.
    """
    st.info(
        "Enter metadata and upload a file for both the baseline and "
        "proposed rate cards, then select Compare Rate Cards."
    )


def render_comparison_input_errors(
    baseline_errors: list[str],
    proposed_errors: list[str],
    baseline_file_missing: bool,
    proposed_file_missing: bool,
) -> None:
    """
    Render metadata and missing-file errors for both cards.
    """
    st.error(
        "The comparison cannot run until both rate-card inputs "
        "are complete."
    )

    if baseline_errors or baseline_file_missing:
        st.markdown("**Baseline Rate Card**")

        for error_message in baseline_errors:
            st.write(f"- {error_message}")

        if baseline_file_missing:
            st.write("- Baseline Rate File is required.")

    if proposed_errors or proposed_file_missing:
        st.markdown("**Proposed Rate Card**")

        for error_message in proposed_errors:
            st.write(f"- {error_message}")

        if proposed_file_missing:
            st.write("- Proposed Rate File is required.")


def render_comparison_import_errors(
    baseline_result: RateImportResult,
    proposed_result: RateImportResult,
) -> None:
    """
    Render import or validation failures for either rate card.
    """
    st.error(
        "Both rate cards must pass validation before they can "
        "be compared."
    )

    baseline_column, proposed_column = st.columns(2)

    with baseline_column:
        _render_one_import_status(
            title="Baseline Rate Card",
            result=baseline_result,
        )

    with proposed_column:
        _render_one_import_status(
            title="Proposed Rate Card",
            result=proposed_result,
        )


def _render_one_import_status(
    title: str,
    result: RateImportResult,
) -> None:
    """
    Render one upload's processing status.
    """
    st.markdown(f"### {title}")

    if result.has_file_errors:
        for error_message in result.errors:
            st.write(f"- {error_message}")

        if result.detected_columns:
            with st.expander(
                "Detected Columns",
                expanded=False,
            ):
                for column_name in result.detected_columns:
                    st.write(f"- {column_name}")

        return

    if result.summary is None:
        st.write(
            "- File processing did not produce a validation summary."
        )
        return

    if result.summary.has_errors:
        st.write(
            f"- {result.summary.error_rows:,} row(s) contain "
            "blocking errors."
        )

        if result.validation_issues is not None:
            error_issues = result.validation_issues.loc[
                result.validation_issues["Severity"] == "Error"
            ]

            st.dataframe(
                error_issues,
                width="stretch",
                hide_index=True,
            )

        return

    st.success(
        f"{result.summary.valid_rows:,} row(s) passed validation."
    )


def render_comparison_error(
    error: Exception,
) -> None:
    """
    Render a comparison-engine error.
    """
    st.error("The rate cards could not be compared.")

    st.write(str(error))


def render_comparison_card_summary(
    baseline_rate_card: RateCard,
    proposed_rate_card: RateCard,
) -> None:
    """
    Render baseline and proposed card identities.
    """
    st.subheader("Comparison")

    baseline_column, proposed_column = st.columns(2)

    with baseline_column:
        st.markdown("**Baseline Rate Card**")
        st.write(baseline_rate_card.name)
        st.caption(
            baseline_rate_card.display_effective_date
        )

    with proposed_column:
        st.markdown("**Proposed Rate Card**")
        st.write(proposed_rate_card.name)
        st.caption(
            proposed_rate_card.display_effective_date
        )


def render_comparison_summary(
    result: RateCardComparisonResult,
) -> None:
    """
    Render comparison counts and overall status.
    """
    summary = result.summary

    if result.has_changes:
        st.warning(
            "Differences were found between the baseline and "
            "proposed rate cards."
        )
    else:
        st.success(
            "No rate differences were found between the two cards."
        )

    metric_columns = st.columns(5)

    metric_columns[0].metric(
        label="Baseline Rows",
        value=f"{summary.baseline_rows:,}",
    )

    metric_columns[1].metric(
        label="Proposed Rows",
        value=f"{summary.proposed_rows:,}",
    )

    metric_columns[2].metric(
        label="Matched",
        value=f"{summary.matched_rows:,}",
    )

    metric_columns[3].metric(
        label="Added",
        value=f"{summary.added_rows:,}",
    )

    metric_columns[4].metric(
        label="Removed",
        value=f"{summary.removed_rows:,}",
    )


def render_comparison_tabs(
    result: RateCardComparisonResult,
) -> None:
    """
    Render complete, matched, added, and removed results.
    """
    all_tab, matched_tab, added_tab, removed_tab = st.tabs(
        [
            "All Comparison Results",
            "Matched Rates",
            "Added Rates",
            "Removed Rates",
        ]
    )

    with all_tab:
        _render_comparison_table(
            title="All Comparison Results",
            data=result.comparison_data,
            empty_message="No comparison rows are available.",
        )

    with matched_tab:
        _render_matched_rates(result.matched_rates)

    with added_tab:
        _render_comparison_table(
            title="Added Rates",
            data=result.added_rates,
            empty_message=(
                "No rate keys were added in the proposed card."
            ),
        )

    with removed_tab:
        _render_comparison_table(
            title="Removed Rates",
            data=result.removed_rates,
            empty_message=(
                "No rate keys were removed from the proposed card."
            ),
        )


def _render_matched_rates(
    matched_rates: pd.DataFrame,
) -> None:
    """
    Render matched rates with a change-status filter.
    """
    st.subheader("Matched Rates")

    if matched_rates.empty:
        st.info("No matching rate keys were found.")
        return

    change_filter = st.selectbox(
        label="Matched Rate Filter",
        options=[
            "All Matched Rates",
            "Changed Rates",
            "Unchanged Rates",
        ],
        key="matched_rate_filter",
    )

    if change_filter == "Changed Rates":
        filtered_data = matched_rates.loc[
            matched_rates["Has Rate Change"]
        ].copy()

    elif change_filter == "Unchanged Rates":
        filtered_data = matched_rates.loc[
            ~matched_rates["Has Rate Change"]
        ].copy()

    else:
        filtered_data = matched_rates.copy()

    st.caption(
        f"Displaying {len(filtered_data):,} of "
        f"{len(matched_rates):,} matched rate(s)."
    )

    if filtered_data.empty:
        st.info(
            "No matched rates meet the selected filter."
        )
        return

    display_data = prepare_comparison_for_display(
        filtered_data
    )

    st.dataframe(
        display_data,
        width="stretch",
        hide_index=True,
    )


def _render_comparison_table(
    title: str,
    data: pd.DataFrame,
    empty_message: str,
) -> None:
    """
    Render one formatted comparison table.
    """
    st.subheader(title)

    if data.empty:
        st.info(empty_message)
        return

    display_data = prepare_comparison_for_display(data)

    st.dataframe(
        display_data,
        width="stretch",
        hide_index=True,
    )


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