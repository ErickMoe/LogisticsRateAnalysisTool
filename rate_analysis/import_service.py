from __future__ import annotations

from typing import Any

import pandas as pd

from rate_analysis.constants import REQUIRED_COLUMNS
from rate_analysis.file_reader import read_rate_file
from rate_analysis.import_result import RateImportResult
from rate_analysis.models.rate_card import RateCard
from rate_analysis.validation import validate_rate_data
from rate_analysis.validation_summary import (
    build_validation_summary,
)


def import_rate_file(
    uploaded_file: Any,
    rate_card: RateCard,
) -> RateImportResult:
    """
    Read, structurally validate, normalize, and validate one
    uploaded carrier-rate file.

    The rate-card metadata is preserved with the completed result.

    This service contains no Streamlit calls.
    """
    read_result = _read_uploaded_file(
        uploaded_file=uploaded_file,
        rate_card=rate_card,
    )

    if isinstance(read_result, RateImportResult):
        return read_result

    source_data = read_result

    structural_errors = _validate_file_structure(source_data)

    if structural_errors:
        return RateImportResult(
            rate_card=rate_card,
            source_data=source_data,
            errors=structural_errors,
            detected_columns=[
                str(column)
                for column in source_data.columns
            ],
        )

    normalized_data, valid_rates, validation_issues = (
        validate_rate_data(source_data)
    )

    summary = build_validation_summary(
        source_data=source_data,
        valid_rates=valid_rates,
        validation_issues=validation_issues,
    )

    return RateImportResult(
        rate_card=rate_card,
        source_data=source_data,
        normalized_data=normalized_data,
        valid_rates=valid_rates,
        validation_issues=validation_issues,
        summary=summary,
        detected_columns=[
            str(column)
            for column in source_data.columns
        ],
    )


def _read_uploaded_file(
    uploaded_file: Any,
    rate_card: RateCard,
) -> pd.DataFrame | RateImportResult:
    """
    Read the uploaded file and convert expected exceptions into an
    import result that the UI can display.
    """
    try:
        return read_rate_file(uploaded_file)

    except pd.errors.EmptyDataError:
        return RateImportResult(
            rate_card=rate_card,
            errors=[
                (
                    "The uploaded file is empty or does not contain "
                    "readable data."
                )
            ],
        )

    except UnicodeDecodeError:
        return RateImportResult(
            rate_card=rate_card,
            errors=[
                (
                    "The CSV encoding could not be read. Save the "
                    "file as a UTF-8 CSV and upload it again."
                )
            ],
        )

    except PermissionError:
        return RateImportResult(
            rate_card=rate_card,
            errors=[
                (
                    "The file could not be accessed. Close the file "
                    "in Excel and upload it again."
                )
            ],
        )

    except ValueError as error:
        return RateImportResult(
            rate_card=rate_card,
            errors=[str(error)],
        )

    except Exception as error:
        return RateImportResult(
            rate_card=rate_card,
            errors=[
                (
                    "The carrier rate file could not be read. "
                    f"Details: {error}"
                )
            ],
        )


def _validate_file_structure(
    source_data: pd.DataFrame,
) -> list[str]:
    """
    Validate file-level requirements before row validation.

    Return an empty list when the structure is valid.
    """
    errors: list[str] = []

    if source_data.empty:
        errors.append(
            "The uploaded file contains headers but no carrier "
            "rate rows."
        )

        return errors

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in source_data.columns
    ]

    if missing_columns:
        formatted_columns = ", ".join(missing_columns)

        errors.append(
            "Required columns are missing: "
            f"{formatted_columns}."
        )

    return errors