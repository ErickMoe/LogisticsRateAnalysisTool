from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from rate_analysis.models.rate_card import RateCard
from rate_analysis.validation_summary import ValidationSummary


@dataclass(frozen=True)
class RateImportResult:
    """
    Contains the complete result of importing and validating
    one carrier-rate file.

    A result can represent:
        A file-reading failure
        A structural validation failure
        A completed row-validation result
    """

    rate_card: RateCard | None = None
    source_data: pd.DataFrame | None = None
    normalized_data: pd.DataFrame | None = None
    valid_rates: pd.DataFrame | None = None
    validation_issues: pd.DataFrame | None = None
    summary: ValidationSummary | None = None
    errors: list[str] = field(default_factory=list)
    detected_columns: list[str] = field(default_factory=list)

    @property
    def succeeded(self) -> bool:
        """
        Return True when metadata and file processing both succeeded.
        """
        return (
            self.rate_card is not None
            and not self.errors
            and self.source_data is not None
            and self.normalized_data is not None
            and self.valid_rates is not None
            and self.validation_issues is not None
            and self.summary is not None
        )

    @property
    def has_file_errors(self) -> bool:
        """
        Return True when reading or structural validation failed.
        """
        return len(self.errors) > 0