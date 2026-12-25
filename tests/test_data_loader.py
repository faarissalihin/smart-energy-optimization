"""Tests for raw CSV and YAML loading."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from optimization.data_loader import (  # noqa: E402
    DataLoadError,
    load_csv_dataset,
    load_yaml_config,
)


class DataLoaderTests(unittest.TestCase):
    def test_load_csv_dataset_returns_rows_in_order(self) -> None:
        rows = load_csv_dataset(ROOT / "data/synthetic/daily_input.csv")
        self.assertEqual(len(rows), 24)
        self.assertEqual(
            list(rows[0].keys()),
            [
                "timestamp",
                "building_load_kw",
                "pv_available_kw",
                "grid_tariff_rm_per_kwh",
            ],
        )
        self.assertEqual(rows[0]["timestamp"], "2026-01-01T00:00:00+08:00")
        self.assertEqual(rows[0]["building_load_kw"], "420")
        self.assertEqual(rows[6]["pv_available_kw"], "5")

    def test_load_yaml_config_returns_mapping(self) -> None:
        config = load_yaml_config(ROOT / "config/system_config.example.yaml")
        self.assertIsInstance(config, dict)
        self.assertEqual(config["optimization"]["solver"], "highs")
        self.assertTrue(config["battery"]["enabled"])

    def test_missing_csv_file_raises(self) -> None:
        with self.assertRaises(DataLoadError) as context:
            load_csv_dataset(ROOT / "data/synthetic/does_not_exist.csv")
        self.assertIn("CSV file not found", str(context.exception))

    def test_missing_yaml_file_raises(self) -> None:
        with self.assertRaises(DataLoadError) as context:
            load_yaml_config(ROOT / "config/does_not_exist.yaml")
        self.assertIn("YAML configuration file not found", str(context.exception))

    def test_empty_csv_file_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "empty.csv"
            path.write_text("", encoding="utf-8")
            with self.assertRaises(DataLoadError) as context:
                load_csv_dataset(path)
            self.assertIn("no header row", str(context.exception))

    def test_duplicate_csv_header_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate_header.csv"
            path.write_text("timestamp,timestamp\n2026-01-01T00:00:00+08:00,1\n", encoding="utf-8")
            with self.assertRaises(DataLoadError) as context:
                load_csv_dataset(path)
            self.assertIn("duplicate column names", str(context.exception))

    def test_blank_column_name_in_csv_header_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "blank_column.csv"
            path.write_text(
                "timestamp,,building_load_kw,pv_available_kw,grid_tariff_rm_per_kwh\n"
                "2026-01-01T00:00:00+08:00,,100,10,0.50\n",
                encoding="utf-8",
            )
            with self.assertRaises(DataLoadError) as context:
                load_csv_dataset(path)
            self.assertIn("empty/blank column name", str(context.exception))

    def test_whitespace_column_name_in_csv_header_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "whitespace_column.csv"
            path.write_text(
                "timestamp,building_load_kw,   ,pv_available_kw,grid_tariff_rm_per_kwh\n"
                "2026-01-01T00:00:00+08:00,100, ,10,0.50\n",
                encoding="utf-8",
            )
            with self.assertRaises(DataLoadError) as context:
                load_csv_dataset(path)
            self.assertIn("empty/blank column name", str(context.exception))

    def test_invalid_yaml_syntax_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.yaml"
            path.write_text("project: [unclosed\n", encoding="utf-8")
            with self.assertRaises(DataLoadError) as context:
                load_yaml_config(path)
            self.assertIn("Unable to read YAML configuration", str(context.exception))

    def test_non_mapping_yaml_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "list.yaml"
            path.write_text("- item1\n- item2\n", encoding="utf-8")
            with self.assertRaises(DataLoadError) as context:
                load_yaml_config(path)
            self.assertIn("top-level mapping", str(context.exception))


if __name__ == "__main__":
    unittest.main()
