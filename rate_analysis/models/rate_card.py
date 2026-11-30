from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class RateCard:
    """
    Identifies one imported carrier rate card.

    The rate-card metadata applies to the imported rate set as a whole,
    so it is intentionally stored separately from individual rate rows.
    """

    name: str
    effective_date: date

    @property
    def display_effective_date(self) -> str:
        """
        Return the effective date in a user-friendly format.

        Example:
            January 1, 2027
        """
        return (
            f"{self.effective_date.strftime('%B')} "
            f"{self.effective_date.day}, "
            f"{self.effective_date.year}"
        )