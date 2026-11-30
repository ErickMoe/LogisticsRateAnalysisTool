from __future__ import annotations

import streamlit as st

from rate_analysis.comparison import compare_rate_cards
from rate_analysis.comparison_ui import (
    render_comparison_card_summary,
    render_comparison_empty_state,
    render_comparison_error,
    render_comparison_form,
    render_comparison_import_errors,
    render_comparison_input_errors,
    render_comparison_page_header,
    render_comparison_summary,
    render_comparison_tabs,
)
from rate_analysis.import_service import import_rate_file
from rate_analysis.pages.rate_import_state import (
    validate_rate_import_form,
)


def render_rate_comparison_page() -> None:
    """
    Render and control the rate-card comparison page.
    """
    render_comparison_page_header()

    (
        baseline_values,
        baseline_file,
        proposed_values,
        proposed_file,
        submitted,
    ) = render_comparison_form()

    if not submitted:
        render_comparison_empty_state()
        return

    baseline_form_result = validate_rate_import_form(
        baseline_values
    )

    proposed_form_result = validate_rate_import_form(
        proposed_values
    )

    baseline_file_missing = baseline_file is None
    proposed_file_missing = proposed_file is None

    if (
        not baseline_form_result.is_valid
        or not proposed_form_result.is_valid
        or baseline_file_missing
        or proposed_file_missing
    ):
        render_comparison_input_errors(
            baseline_errors=baseline_form_result.errors,
            proposed_errors=proposed_form_result.errors,
            baseline_file_missing=baseline_file_missing,
            proposed_file_missing=proposed_file_missing,
        )
        return

    baseline_result = import_rate_file(
        uploaded_file=baseline_file,
        rate_card=baseline_form_result.rate_card,
    )

    proposed_result = import_rate_file(
        uploaded_file=proposed_file,
        rate_card=proposed_form_result.rate_card,
    )

    if not _is_analysis_ready(baseline_result):
        render_comparison_import_errors(
            baseline_result=baseline_result,
            proposed_result=proposed_result,
        )
        return

    if not _is_analysis_ready(proposed_result):
        render_comparison_import_errors(
            baseline_result=baseline_result,
            proposed_result=proposed_result,
        )
        return

    try:
        comparison_result = compare_rate_cards(
            baseline_rate_card=baseline_result.rate_card,
            baseline_rates=baseline_result.valid_rates,
            proposed_rate_card=proposed_result.rate_card,
            proposed_rates=proposed_result.valid_rates,
        )

    except ValueError as error:
        render_comparison_error(error)
        return

    except Exception as error:
        st.error(
            "An unexpected error occurred while comparing "
            "the rate cards."
        )
        st.exception(error)
        return

    render_comparison_card_summary(
        baseline_rate_card=(
            comparison_result.baseline_rate_card
        ),
        proposed_rate_card=(
            comparison_result.proposed_rate_card
        ),
    )

    render_comparison_summary(comparison_result)
    render_comparison_tabs(comparison_result)


def _is_analysis_ready(result) -> bool:
    """
    Return True when an imported rate card can be compared.

    Warnings are allowed. Blocking errors are not.
    """
    if not result.succeeded:
        return False

    if result.summary is None:
        return False

    return not result.summary.has_errors