from pathlib import Path
from typing import Any

import pandas as pd


def read_rate_file(uploaded_file: Any) -> pd.DataFrame:
    """
    Read the first worksheet of an XLSX file or a CSV file.

    Column values are read as generic objects. Field-specific
    normalization and validation happen in separate modules.
    """
    file_extension = Path(uploaded_file.name).suffix.lower()

    uploaded_file.seek(0)

    if file_extension == ".xlsx":
        dataframe = pd.read_excel(
            uploaded_file,
            engine="openpyxl",
            dtype=object,
        )

    elif file_extension == ".csv":
        dataframe = pd.read_csv(
            uploaded_file,
            dtype=object,
        )

    else:
        raise ValueError(
            f"Unsupported file type: {file_extension}"
        )

    uploaded_file.seek(0)

    dataframe.columns = [
        str(column).strip()
        for column in dataframe.columns
    ]

    return dataframe