from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from rate_analysis.models.rate_card import RateCard


@dataclass(frozen=True)
class ComparisonSummary:
    """
    Contains high-level counts from a rate-card comparison.
    """

    baseline_rows: int
    proposed_rows: int
    matched_rows: int
    added_rows: int
    removed_rows: int

    @property
    def total_comparison_rows(self) -> int:
        """
        Return the total number of rows in the comparison.
        """
        return (
            self.matched_rows
            + self.added_rows
            + self.removed_rows
        )


@dataclass(frozen=True)
class RateCardComparisonResult:
    """
    Contains the complete result of comparing two validated rate cards.
    """

    baseline_rate_card: RateCard
    proposed_rate_card: RateCard
    comparison_data: pd.DataFrame
    matched_rates: pd.DataFrame
    added_rates: pd.DataFrame
    removed_rates: pd.DataFrame
    summary: ComparisonSummary

    @property
    def has_changes(self) -> bool:
        """
        Return True when any rates were added, removed, or changed.
        """
        if self.summary.added_rows > 0:
            return True

        if self.summary.removed_rows > 0:
            return True

        if self.matched_rates.empty:
            return False

        return bool(
            self.matched_rates["Has Rate Change"].any()
        )
