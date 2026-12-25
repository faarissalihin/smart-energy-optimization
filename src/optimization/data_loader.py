"""Raw CSV and YAML loading for the V1 optimization inputs.

Loading only reads and parses files. Schema and value validation is performed
by ``optimization.data_validator``. Missing values are returned as-is so the
validator can reject them rather than silently replacing them.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import yaml


class DataLoadError(Exception):
    """Raised when an input file cannot be read or parsed."""


def load_csv_dataset(path: str | Path) -> list[dict[str, Any]]:
    """Load raw rows from a CSV dataset without modifying values.

    Args:
        path: Path to the CSV file.

    Returns:
        List of row dictionaries in file order. Values remain raw strings or
        ``None`` when a cell/column is missing.

    Raises:
        DataLoadError: If the file is missing, unreadable, malformed or has no
            header row.
    """
    csv_path = Path(path)
    if not csv_path.is_file():
        raise DataLoadError(f"CSV file not found: {csv_path}")

    try:
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                raise DataLoadError(f"CSV file has no header row: {csv_path}")
            if len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise DataLoadError(f"CSV file has duplicate column names: {csv_path}")
            blank_positions = [
                index + 1
                for index, name in enumerate(reader.fieldnames)
                if not isinstance(name, str) or not name.strip()
            ]
            if blank_positions:
                positions = ", ".join(str(position) for position in blank_positions)
                raise DataLoadError(
                    f"CSV file has empty/blank column name(s) at position(s) {positions}: {csv_path}"
                )
            return [dict(row) for row in reader]
    except DataLoadError:
        raise
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise DataLoadError(f"Unable to read CSV file {csv_path}: {exc}") from exc


def load_yaml_config(path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file as a mapping.

    Args:
        path: Path to the YAML configuration file.

    Returns:
        Parsed configuration dictionary.

    Raises:
        DataLoadError: If the file is missing, unreadable, invalid YAML or
            does not contain a top-level mapping.
    """
    config_path = Path(path)
    if not config_path.is_file():
        raise DataLoadError(f"YAML configuration file not found: {config_path}")

    try:
        with config_path.open("r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise DataLoadError(
            f"Unable to read YAML configuration {config_path}: {exc}"
        ) from exc

    if not isinstance(data, dict):
        raise DataLoadError(
            f"YAML configuration must contain a top-level mapping: {config_path}"
        )
    return data
