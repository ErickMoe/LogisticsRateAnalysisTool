from decimal import Decimal


REQUIRED_COLUMNS = [
    "Carrier",
    "Service",
    "Zone",
    "Weight Break (lb)",
    "List Rate",
    "OCT Rate",
]

ISSUE_COLUMNS = [
    "Excel Row",
    "Field",
    "Severity",
    "Value",
    "Message",
]

SUPPORTED_FILE_TYPES = [
    "xlsx",
    "csv",
]

WEIGHT_PRECISION = Decimal("0.0001")
CURRENCY_PRECISION = Decimal("0.01")

ERROR_SEVERITY = "Error"
WARNING_SEVERITY = "Warning"