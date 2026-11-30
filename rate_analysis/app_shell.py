from __future__ import annotations

import streamlit as st

from rate_analysis.pages.rate_comparison_page import (
    render_rate_comparison_page,
)
from rate_analysis.pages.rate_import_page import (
    render_rate_import_page,
)


IMPORT_PAGE = "Import and Validate"
COMPARISON_PAGE = "Compare Rate Cards"


def run_application() -> None:
    """
    Render application navigation and the selected page.
    """
    with st.sidebar:
        st.title("Rate Analysis Tool")

        selected_page = st.radio(
            label="Navigation",
            options=[
                IMPORT_PAGE,
                COMPARISON_PAGE,
            ],
        )

        st.divider()

        st.caption(
            "Carrier-agnostic rate import and comparison."
        )

    if selected_page == COMPARISON_PAGE:
        render_rate_comparison_page()
        return

    render_rate_import_page()