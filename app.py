import streamlit as st

from rate_analysis.app_shell import run_application


st.set_page_config(
    page_title="Rate Analysis Tool",
    page_icon="📦",
    layout="wide",
)


def main() -> None:
    """
    Start the Rate Analysis Tool.
    """
    run_application()


if __name__ == "__main__":
    main()