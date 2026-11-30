from __future__ import annotations

from typing import Any

import pandas as pd

from rate_analysis.constants import REQUIRED_COLUMNS
from rate_analysis.file_reader import read_rate_file
from rate_analysis.import_result import RateImportResult
from rate_analysis.validation import validate_rate_data
from rate_analysis.validation_summary import (
    build_validation_summary,
)


def import_rate_file(
    uploaded_file: Any,
) -> RateImportResult:
    """
    Read, structurally validate, normalize, and validate one
    uploaded carrier-rate file.

    This service contains no Streamlit calls. It can therefore be
    reused by tests, command-line tools, or another user interface.
    """
    source_data = _read_uploaded_file(uploaded_file)

    if isinstance(source_data, RateImportResult):
        return source_data

    structural_errors = _validate_file_structure(source_data)

    if structural_errors:
        return RateImportResult(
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
) -> pd.DataFrame | RateImportResult:
    """
    Read the uploaded file and convert expected exceptions into an
    import result that the UI can display.
    """
    try:
        return read_rate_file(uploaded_file)

    except pd.errors.EmptyDataError:
        return RateImportResult(
            errors=[
                (
                    "The uploaded file is empty or does not contain "
                    "readable data."
                )
            ]
        )

    except UnicodeDecodeError:
        return RateImportResult(
            errors=[
                (
                    "The CSV encoding could not be read. Save the "
                    "file as a UTF-8 CSV and upload it again."
                )
            ]
        )

    except PermissionError:
        return RateImportResult(
            errors=[
                (
                    "The file could not be accessed. Close the file "
                    "in Excel and upload it again."
                )
            ]
        )

    except ValueError as error:
        return RateImportResult(
            errors=[str(error)]
        )

    except Exception as error:
        return RateImportResult(
            errors=[
                (
                    "The carrier rate file could not be read. "
                    f"Details: {error}"
                )
            ]
        )


def _validate_file_structure(
    source_data: pd.DataFrame,
) -> list[str]:
    """
    Validate file-level requirements before row validation.

    Returns an empty list when the structure is valid.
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