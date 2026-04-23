from __future__ import annotations

import csv
from pathlib import Path


def parse_incident_csv(file_path: str) -> list[dict[str, str]]:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    if not path.is_file():
        raise ValueError(f"Path is not a file: {file_path}")

    with path.open(mode="r", encoding="utf-8", newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        return [dict(row) for row in reader]
