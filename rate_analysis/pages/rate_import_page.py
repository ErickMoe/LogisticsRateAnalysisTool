from __future__ import annotations

import streamlit as st

from rate_analysis.import_service import import_rate_file
from rate_analysis.ui import (
    render_empty_state,
    render_file_uploader,
    render_import_errors,
    render_page_header,
    render_results_tabs,
    render_summary_metrics,
    render_validation_status,
)


def render_rate_import_page() -> None:
    """
    Render and control the carrier-rate import page.
    """
    render_page_header()

    uploaded_file = render_file_uploader()

    if uploaded_file is None:
        render_empty_state()
        return

    result = import_rate_file(uploaded_file)

    if result.has_file_errors:
        render_import_errors(result)
        return

    if not result.succeeded:
        st.error(
            "The carrier-rate import ended without producing "
            "a validation result."
        )
        return

    render_validation_status(result.summary)
    render_summary_metrics(result.summary)

    render_results_tabs(
        source_data=result.source_data,
        valid_rates=result.valid_rates,
        validation_issues=result.validation_issues,
    )