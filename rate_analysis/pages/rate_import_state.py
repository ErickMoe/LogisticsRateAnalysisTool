from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from rate_analysis.models.rate_card import RateCard


@dataclass(frozen=True)
class RateImportFormValues:
    """
    Contains the raw values entered in the rate-card import form.
    """

    rate_card_name: str
    effective_date: date | None


@dataclass(frozen=True)
class RateImportFormResult:
    """
    Contains either a valid RateCard or metadata validation errors.
    """

    rate_card: RateCard | None
    errors: list[str]

    @property
    def is_valid(self) -> bool:
        """
        Return True when valid rate-card metadata was created.
        """
        return self.rate_card is not None and not self.errors


def validate_rate_import_form(
    values: RateImportFormValues,
) -> RateImportFormResult:
    """
    Validate rate-card metadata entered through the import form.
    """
    errors: list[str] = []

    normalized_name = values.rate_card_name.strip()

    if not normalized_name:
        errors.append("Rate Card Name is required.")

    if values.effective_date is None:
        errors.append("Effective Date is required.")

    if errors:
        return RateImportFormResult(
            rate_card=None,
            errors=errors,
        )

    return RateImportFormResult(
        rate_card=RateCard(
            name=normalized_name,
            effective_date=values.effective_date,
        ),
        errors=[],
    )