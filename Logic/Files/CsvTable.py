"""Helpers for reading the CSV data tables that ship with the server.

The original loaders opened files relative to the process working directory.
Resolving paths against this module makes the data layer usable from tests
and from any launch directory.
"""
import csv
from pathlib import Path

CSV_LOGIC_DIR = Path(__file__).resolve().parent / "assets" / "csv_logic"
HEADER_ROWS = 2


def read_rows(filename: str):
    """Return every row of a CSV table, including the two header rows."""
    path = CSV_LOGIC_DIR / filename
    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        return list(csv.reader(csv_file, delimiter=","))


def data_rows(filename: str):
    """Return only the data rows, which start after the two header rows."""
    return read_rows(filename)[HEADER_ROWS:]
