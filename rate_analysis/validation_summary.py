from dataclasses import dataclass

import pandas as pd

from rate_analysis.constants import (
    ERROR_SEVERITY,
    WARNING_SEVERITY,
)


@dataclass(frozen=True)
class ValidationSummary:
    rows_loaded: int
    valid_rows: int
    error_rows: int
    warning_rows: int
    duplicate_rows: int

    @property
    def has_errors(self) -> bool:
        return self.error_rows > 0

    @property
    def has_warnings(self) -> bool:
        return self.warning_rows > 0


def build_validation_summary(
    source_data: pd.DataFrame,
    valid_rates: pd.DataFrame,
    validation_issues: pd.DataFrame,
) -> ValidationSummary:
    """
    Calculate unique row counts for errors, warnings, and duplicates.
    """
    if validation_issues.empty:
        rows_with_errors: set[int] = set()
        rows_with_warnings: set[int] = set()
        duplicate_rows: set[int] = set()

    else:
        rows_with_errors = set(
            validation_issues.loc[
                validation_issues["Severity"] == ERROR_SEVERITY,
                "Excel Row",
            ].tolist()
        )

        rows_with_warnings = set(
            validation_issues.loc[
                validation_issues["Severity"] == WARNING_SEVERITY,
                "Excel Row",
            ].tolist()
        )

        duplicate_rows = set(
            validation_issues.loc[
                validation_issues["Field"] == "Rate Key",
                "Excel Row",
            ].tolist()
        )

    return ValidationSummary(
        rows_loaded=len(source_data),
        valid_rows=len(valid_rates),
        error_rows=len(rows_with_errors),
        warning_rows=len(rows_with_warnings),
        duplicate_rows=len(duplicate_rows),
    )