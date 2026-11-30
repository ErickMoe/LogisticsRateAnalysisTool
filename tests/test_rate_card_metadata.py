from datetime import date

import pytest

from rate_analysis.models.rate_card import RateCard
from rate_analysis.pages.rate_import_state import (
    RateImportFormResult,
    RateImportFormValues,
    validate_rate_import_form,
)


@pytest.mark.parametrize(
    (
        "rate_card_name",
        "effective_date",
        "expected_name",
    ),
    [
        (
            "UPS OCT 2027",
            date(2027, 1, 1),
            "UPS OCT 2027",
        ),
        (
            "USPS Ground Advantage 2027",
            date(2027, 2, 15),
            "USPS Ground Advantage 2027",
        ),
        (
            "  FedEx 2027 Contract Rates  ",
            date(2027, 3, 1),
            "FedEx 2027 Contract Rates",
        ),
    ],
)
def test_valid_metadata_creates_rate_card(
    rate_card_name: str,
    effective_date: date,
    expected_name: str,
) -> None:
    values = RateImportFormValues(
        rate_card_name=rate_card_name,
        effective_date=effective_date,
    )

    result = validate_rate_import_form(values)

    assert result.is_valid is True
    assert result.errors == []
    assert result.rate_card is not None
    assert result.rate_card.name == expected_name
    assert result.rate_card.effective_date == effective_date


@pytest.mark.parametrize(
    "rate_card_name",
    [
        "",
        " ",
        "     ",
        "\t",
        "\n",
        " \t \n ",
    ],
)
def test_blank_rate_card_name_is_rejected(
    rate_card_name: str,
) -> None:
    values = RateImportFormValues(
        rate_card_name=rate_card_name,
        effective_date=date(2027, 1, 1),
    )

    result = validate_rate_import_form(values)

    assert result.is_valid is False
    assert result.rate_card is None
    assert result.errors == [
        "Rate Card Name is required.",
    ]


def test_missing_effective_date_is_rejected() -> None:
    values = RateImportFormValues(
        rate_card_name="UPS OCT 2027",
        effective_date=None,
    )

    result = validate_rate_import_form(values)

    assert result.is_valid is False
    assert result.rate_card is None
    assert result.errors == [
        "Effective Date is required.",
    ]


def test_missing_name_and_date_return_both_errors() -> None:
    values = RateImportFormValues(
        rate_card_name="   ",
        effective_date=None,
    )

    result = validate_rate_import_form(values)

    assert result.is_valid is False
    assert result.rate_card is None
    assert result.errors == [
        "Rate Card Name is required.",
        "Effective Date is required.",
    ]


def test_valid_result_property_requires_rate_card() -> None:
    result = RateImportFormResult(
        rate_card=None,
        errors=[],
    )

    assert result.is_valid is False


def test_valid_result_property_requires_no_errors() -> None:
    result = RateImportFormResult(
        rate_card=RateCard(
            name="UPS OCT 2027",
            effective_date=date(2027, 1, 1),
        ),
        errors=["Unexpected metadata error."],
    )

    assert result.is_valid is False


def test_rate_card_is_immutable() -> None:
    rate_card = RateCard(
        name="UPS OCT 2027",
        effective_date=date(2027, 1, 1),
    )

    with pytest.raises(AttributeError):
        rate_card.name = "Changed Name"


@pytest.mark.parametrize(
    (
        "effective_date",
        "expected_display",
    ),
    [
        (
            date(2027, 1, 1),
            "January 1, 2027",
        ),
        (
            date(2027, 2, 9),
            "February 9, 2027",
        ),
        (
            date(2027, 11, 30),
            "November 30, 2027",
        ),
    ],
)
def test_display_effective_date(
    effective_date: date,
    expected_display: str,
) -> None:
    rate_card = RateCard(
        name="Test Rate Card",
        effective_date=effective_date,
    )

    assert rate_card.display_effective_date == expected_display