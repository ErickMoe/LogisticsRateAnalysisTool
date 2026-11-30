from __future__ import annotations

import streamlit as st

from rate_analysis.import_service import import_rate_file
from rate_analysis.pages.rate_import_state import (
    validate_rate_import_form,
)
from rate_analysis.ui import (
    render_empty_state,
    render_form_errors,
    render_import_errors,
    render_import_form,
    render_missing_file_error,
    render_page_header,
    render_rate_card_summary,
    render_results_tabs,
    render_summary_metrics,
    render_validation_status,
)


def render_rate_import_page() -> None:
    """
    Render and control the carrier-rate import page.
    """
    render_page_header()

    form_values, uploaded_file, submitted = render_import_form()

    if not submitted:
        render_empty_state()
        return

    form_result = validate_rate_import_form(form_values)

    if not form_result.is_valid:
        render_form_errors(form_result.errors)
        return

    if uploaded_file is None:
        render_missing_file_error()
        return

    result = import_rate_file(
        uploaded_file=uploaded_file,
        rate_card=form_result.rate_card,
    )

    if result.has_file_errors:
        render_import_errors(result)
        return

    if not result.succeeded:
        st.error(
            "The carrier-rate import ended without producing "
            "a validation result."
        )
        return

    render_rate_card_summary(
        rate_card=result.rate_card,
        valid_rates=result.valid_rates,
    )

    render_validation_status(result.summary)
    render_summary_metrics(result.summary)

    render_results_tabs(
        source_data=result.source_data,
        valid_rates=result.valid_rates,
        validation_issues=result.validation_issues,
    )