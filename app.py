import streamlit as st

from rate_analysis.pages.rate_import_page import (
    render_rate_import_page,
)


st.set_page_config(
    page_title="Rate Analysis Tool",
    page_icon="📦",
    layout="wide",
)


def main() -> None:
    """
    Start the Rate Analysis Tool.
    """
    render_rate_import_page()


if __name__ == "__main__":
    main()