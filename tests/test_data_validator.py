"""Tests for V1 CSV dataset and YAML configuration validation."""

from __future__ import annotations

import copy
import datetime
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from optimization.data_loader import load_csv_dataset, load_yaml_config  # noqa: E402
from optimization.data_validator import (  # noqa: E402
    REQUIRED_CSV_COLUMNS,
    ValidatedInterval,
    ValidationError,
    validate_config,
    validate_dataset,
)


def make_rows(count: int = 24) -> list[dict[str, str]]:
    start = datetime.datetime(
        2026, 1, 1, 0, 0, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=8))
    )
    rows: list[dict[str, str]] = []
    for index in range(count):
        timestamp = (start + datetime.timedelta(hours=index)).isoformat()
        rows.append(
            {
                "timestamp": timestamp,
                "building_load_kw": "100",
                "pv_available_kw": "10",
                "grid_tariff_rm_per_kwh": "0.50",
            }
        )
    return rows


def example_config() -> dict:
    config = load_yaml_config(ROOT / "config/system_config.example.yaml")
    return copy.deepcopy(config)


class DatasetValidatorTests(unittest.TestCase):
    def test_all_synthetic_csvs_validate_with_example_config(self) -> None:
        config = example_config()
        for path in sorted((ROOT / "data/synthetic").glob("*.csv")):
            with self.subTest(file=path.name):
                rows = load_csv_dataset(path)
                records = validate_dataset(rows, config)
                self.assertEqual(len(records), 24)
                self.assertIsInstance(records[0], ValidatedInterval)

    def test_valid_rows_are_parsed_to_typed_records(self) -> None:
        records = validate_dataset(make_rows(), example_config())
        self.assertEqual(len(records), 24)
        self.assertEqual(records[0].building_load_kw, 100.0)
        self.assertEqual(records[0].pv_available_kw, 10.0)
        self.assertEqual(records[0].grid_tariff_rm_per_kwh, 0.5)
        self.assertEqual(records[0].timestamp.utcoffset(), datetime.timedelta(hours=8))

    def test_missing_required_column_rejected(self) -> None:
        rows = make_rows()
        for row in rows:
            row.pop("pv_available_kw")
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("Missing required column" in error for error in context.exception.errors)
        )

    def test_unexpected_column_rejected(self) -> None:
        rows = make_rows()
        for row in rows:
            row["extra_column"] = "1"
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("Unexpected column" in error for error in context.exception.errors)
        )

    def test_column_order_rejected(self) -> None:
        rows = make_rows()
        for row in rows:
            reordered = {
                "building_load_kw": row["building_load_kw"],
                "timestamp": row["timestamp"],
                "pv_available_kw": row["pv_available_kw"],
                "grid_tariff_rm_per_kwh": row["grid_tariff_rm_per_kwh"],
            }
            row.clear()
            row.update(reordered)
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("column order" in error for error in context.exception.errors)
        )

    def test_missing_value_rejected_not_replaced_with_zero(self) -> None:
        rows = make_rows()
        rows[3]["building_load_kw"] = ""
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("empty/missing" in error for error in context.exception.errors)
        )

    def test_none_value_rejected(self) -> None:
        rows = make_rows()
        rows[3]["pv_available_kw"] = None  # type: ignore[assignment]
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("missing" in error.lower() for error in context.exception.errors)
        )

    def test_invalid_numeric_values_rejected(self) -> None:
        for bad_value in ("abc", "nan", "inf", "Infinity"):
            with self.subTest(value=bad_value):
                rows = make_rows()
                rows[2]["building_load_kw"] = bad_value
                with self.assertRaises(ValidationError) as context:
                    validate_dataset(rows)
                self.assertTrue(
                    any(
                        "not numeric" in error or "finite" in error
                        for error in context.exception.errors
                    )
                )

    def test_negative_values_rejected(self) -> None:
        for column in REQUIRED_CSV_COLUMNS[1:]:
            with self.subTest(column=column):
                rows = make_rows()
                rows[1][column] = "-1"
                with self.assertRaises(ValidationError) as context:
                    validate_dataset(rows)
                self.assertTrue(
                    any("non-negative" in error for error in context.exception.errors)
                )

    def test_duplicate_timestamp_rejected(self) -> None:
        rows = make_rows()
        rows[1]["timestamp"] = rows[0]["timestamp"]
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("duplicate timestamp" in error.lower() for error in context.exception.errors)
        )

    def test_irregular_interval_rejected(self) -> None:
        rows = make_rows()
        timestamp = datetime.datetime.fromisoformat(rows[2]["timestamp"])
        rows[2]["timestamp"] = (
            timestamp + datetime.timedelta(hours=1)
        ).isoformat()
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("Expected 60-minute interval" in error for error in context.exception.errors)
        )

    def test_naive_timestamp_rejected(self) -> None:
        rows = make_rows()
        rows[0]["timestamp"] = "2026-01-01T00:00:00"
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("timezone offset" in error for error in context.exception.errors)
        )

    def test_inconsistent_timezone_offset_rejected(self) -> None:
        rows = make_rows()
        rows[1]["timestamp"] = "2026-01-01T01:00:00+00:00"
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("inconsistent timezone offset" in error for error in context.exception.errors)
        )

    def test_wrong_record_count_rejected(self) -> None:
        with self.assertRaises(ValidationError) as context:
            validate_dataset(make_rows(23), example_config())
        self.assertTrue(
            any("Expected exactly 24 hourly records" in error for error in context.exception.errors)
        )

    def test_out_of_order_timestamps_rejected(self) -> None:
        rows = make_rows()
        rows[1], rows[2] = rows[2], rows[1]
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any("chronological" in error for error in context.exception.errors)
        )

    def test_pv_exceeding_configured_max_ac_output_rejected(self) -> None:
        config = example_config()
        config["solar"]["max_ac_output_kw"] = 5
        with self.assertRaises(ValidationError) as context:
            validate_dataset(make_rows(), config)
        self.assertTrue(
            any("exceeds configured solar.max_ac_output_kw" in error for error in context.exception.errors)
        )

    def test_later_row_with_extra_column_rejected(self) -> None:
        rows = make_rows()
        rows[1]["extra_column"] = "1"
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any(
                "Row 2" in error
                and "inconsistent CSV column structure" in error
                and "unexpected column" in error
                for error in context.exception.errors
            )
        )

    def test_middle_row_missing_required_column_rejected(self) -> None:
        rows = make_rows()
        rows[10].pop("pv_available_kw")
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any(
                "Row 11" in error
                and "missing required column" in error
                and "pv_available_kw" in error
                for error in context.exception.errors
            )
        )

    def test_later_row_with_inconsistent_column_order_rejected(self) -> None:
        rows = make_rows()
        row = rows[5]
        rows[5] = {
            "building_load_kw": row["building_load_kw"],
            "timestamp": row["timestamp"],
            "pv_available_kw": row["pv_available_kw"],
            "grid_tariff_rm_per_kwh": row["grid_tariff_rm_per_kwh"],
        }
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows)
        self.assertTrue(
            any(
                "Row 6" in error
                and "inconsistent CSV column structure" in error
                and "column order" in error
                for error in context.exception.errors
            )
        )

    def test_daily_dataset_00_to_23_same_local_day_accepted(self) -> None:
        records = validate_dataset(make_rows(), example_config())
        self.assertEqual(len(records), 24)
        self.assertEqual(records[0].timestamp.hour, 0)
        self.assertEqual(records[-1].timestamp.hour, 23)

    def test_dataset_starting_at_01_00_rejected(self) -> None:
        start = datetime.datetime(
            2026, 1, 1, 1, 0, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=8))
        )
        rows = make_rows()
        for index, row in enumerate(rows):
            row["timestamp"] = (start + datetime.timedelta(hours=index)).isoformat()
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows, example_config())
        self.assertTrue(
            any("First timestamp must start at 00:00" in error for error in context.exception.errors)
        )

    def test_cross_midnight_18_to_17_rejected(self) -> None:
        start = datetime.datetime(
            2026, 1, 1, 18, 0, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=8))
        )
        rows = make_rows()
        for index, row in enumerate(rows):
            row["timestamp"] = (start + datetime.timedelta(hours=index)).isoformat()
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows, example_config())
        self.assertTrue(
            any(
                "same local calendar date" in error or "First timestamp must start at 00:00" in error
                for error in context.exception.errors
            )
        )

    def test_24_records_with_changed_local_date_rejected(self) -> None:
        rows = make_rows()
        rows[-1]["timestamp"] = "2026-01-02T23:00:00+08:00"
        with self.assertRaises(ValidationError) as context:
            validate_dataset(rows, example_config())
        self.assertTrue(
            any("same local calendar date" in error for error in context.exception.errors)
        )

    def test_local_calendar_date_uses_project_timezone_not_utc(self) -> None:
        rows = make_rows()
        records = validate_dataset(rows, example_config())
        first = records[0].timestamp
        utc_first = first.astimezone(datetime.timezone.utc)
        local_tz = datetime.timezone(datetime.timedelta(hours=8))
        self.assertEqual(first.astimezone(local_tz).date(), datetime.date(2026, 1, 1))
        self.assertEqual(utc_first.date(), datetime.date(2025, 12, 31))
        self.assertEqual(len(records), 24)

    def test_zero_grid_tariff_accepted(self) -> None:
        rows = make_rows()
        for row in rows:
            row["grid_tariff_rm_per_kwh"] = "0.00"
        records = validate_dataset(rows, example_config())
        self.assertEqual(len(records), 24)
        self.assertTrue(all(record.grid_tariff_rm_per_kwh == 0.0 for record in records))

    def test_csv_file_with_extra_field_on_second_row_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ragged.csv"
            lines = ["timestamp,building_load_kw,pv_available_kw,grid_tariff_rm_per_kwh"]
            for index, row in enumerate(make_rows()):
                suffix = ",extra" if index == 1 else ""
                lines.append(
                    f"{row['timestamp']},{row['building_load_kw']},{row['pv_available_kw']},"
                    f"{row['grid_tariff_rm_per_kwh']}{suffix}"
                )
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            rows = load_csv_dataset(path)
            with self.assertRaises(ValidationError) as context:
                validate_dataset(rows)
            self.assertTrue(
                any(
                    "Row 2" in error
                    and "inconsistent CSV column structure" in error
                    for error in context.exception.errors
                )
            )


class ConfigValidatorTests(unittest.TestCase):
    def test_example_config_passes(self) -> None:
        validate_config(example_config())

    def test_missing_section_rejected(self) -> None:
        config = example_config()
        config.pop("solar")
        with self.assertRaises(ValidationError) as context:
            validate_config(config)
        self.assertTrue(
            any("section 'solar'" in error for error in context.exception.errors)
        )

    def test_enabled_positive_battery_capacity_accepted(self) -> None:
        config = example_config()
        config["battery"]["nominal_capacity_kwh"] = 150
        validate_config(config)

    def test_invalid_battery_config_rejected(self) -> None:
        base = example_config()
        mutations = [
            ("minimum_soc_kwh", 140),
            ("maximum_soc_kwh", 160),
            ("initial_soc_kwh", 5),
            ("charging_efficiency", 0),
            ("discharging_efficiency", 1.2),
            ("maximum_charge_power_kw", -1),
            ("degradation_cost_rm_per_kwh", -0.1),
            ("maximum_discharge_power_kw", "bad"),
            ("nominal_capacity_kwh", -1),
        ]
        for key, value in mutations:
            with self.subTest(key=key, value=value):
                config = copy.deepcopy(base)
                config["battery"][key] = value
                with self.assertRaises(ValidationError):
                    validate_config(config)

    def test_invalid_solar_config_rejected(self) -> None:
        mutations = [
            ("installed_capacity_kwp", -1),
            ("input_power_boundary", "dc"),
            ("max_ac_output_kw", -5),
        ]
        for key, value in mutations:
            with self.subTest(key=key, value=value):
                config = example_config()
                config["solar"][key] = value
                with self.assertRaises(ValidationError):
                    validate_config(config)

    def test_invalid_grid_config_rejected(self) -> None:
        mutations = [
            ("import_enabled", False),
            ("maximum_import_power_kw", -1),
            ("export_enabled", True),
        ]
        for key, value in mutations:
            with self.subTest(key=key, value=value):
                config = example_config()
                config["grid"][key] = value
                with self.assertRaises(ValidationError):
                    validate_config(config)

    def test_invalid_terminal_soc_config_rejected(self) -> None:
        cases = [
            ("unknown_policy", {"terminal_soc_policy": "unknown"}),
            ("cyclic_with_minimum", {"terminal_soc_minimum_kwh": 20}),
            ("minimum_without_value", {"terminal_soc_policy": "minimum"}),
            ("minimum_out_of_bounds", {"terminal_soc_policy": "minimum", "terminal_soc_minimum_kwh": 5}),
            ("target_without_value", {"terminal_soc_policy": "target"}),
            ("target_with_minimum_value", {"terminal_soc_policy": "target", "terminal_soc_minimum_kwh": 20}),
            ("target_out_of_bounds", {"terminal_soc_policy": "target", "terminal_soc_target_kwh": 140}),
        ]
        for label, values in cases:
            with self.subTest(case=label):
                config = example_config()
                config["simulation"].update(values)
                with self.assertRaises(ValidationError):
                    validate_config(config)

    def test_invalid_simulation_config_rejected(self) -> None:
        for key, value in (("horizon_hours", 12), ("interval_minutes", 30)):
            with self.subTest(key=key):
                config = example_config()
                config["simulation"][key] = value
                with self.assertRaises(ValidationError):
                    validate_config(config)

    def test_glpk_solver_rejected(self) -> None:
        config = example_config()
        config["optimization"]["solver"] = "glpk"
        with self.assertRaises(ValidationError) as context:
            validate_config(config)
        self.assertTrue(
            any("recognized solver (highs)" in error for error in context.exception.errors)
        )

    def test_invalid_optimization_config_rejected(self) -> None:
        config = example_config()
        config["optimization"]["solver"] = "unknown_solver"
        with self.assertRaises(ValidationError):
            validate_config(config)

        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = -0.01
        with self.assertRaises(ValidationError):
            validate_config(config)

        config = example_config()
        config["optimization"]["validation_residual_tolerance_kw"] = "bad"
        with self.assertRaises(ValidationError):
            validate_config(config)

    def test_null_tolerances_allowed_and_missing_treated_as_unset(self) -> None:
        config = example_config()
        self.assertIsNone(config["optimization"]["stage2_objective_tolerance_rm"])
        self.assertIsNone(config["optimization"]["validation_residual_tolerance_kw"])
        validate_config(config)
        config["optimization"].pop("stage2_objective_tolerance_rm")
        config["optimization"].pop("validation_residual_tolerance_kw")
        validate_config(config)

    def test_disabled_battery_minimal_config_accepted(self) -> None:
        config = example_config()
        config["battery"] = {"enabled": False}
        validate_config(config)
        records = validate_dataset(make_rows(), config)
        self.assertEqual(len(records), 24)

    def test_disabled_battery_with_cyclic_policy_accepted(self) -> None:
        config = example_config()
        config["battery"] = {"enabled": False}
        config["simulation"]["terminal_soc_policy"] = "cyclic"
        config["simulation"]["terminal_soc_minimum_kwh"] = None
        config["simulation"]["terminal_soc_target_kwh"] = None
        validate_config(config)

    def test_disabled_battery_with_minimum_policy_rejected(self) -> None:
        config = example_config()
        config["battery"] = {"enabled": False}
        config["simulation"]["terminal_soc_policy"] = "minimum"
        config["simulation"]["terminal_soc_minimum_kwh"] = None
        with self.assertRaises(ValidationError) as context:
            validate_config(config)
        self.assertTrue(
            any(
                "battery.enabled is false requires simulation.terminal_soc_policy to be 'cyclic'"
                in error
                for error in context.exception.errors
            )
        )

    def test_disabled_battery_with_target_policy_rejected(self) -> None:
        config = example_config()
        config["battery"] = {"enabled": False}
        config["simulation"]["terminal_soc_policy"] = "target"
        config["simulation"]["terminal_soc_target_kwh"] = None
        with self.assertRaises(ValidationError) as context:
            validate_config(config)
        self.assertTrue(
            any(
                "battery.enabled is false requires simulation.terminal_soc_policy to be 'cyclic'"
                in error
                for error in context.exception.errors
            )
        )

    def test_disabled_battery_with_non_null_terminal_values_rejected(self) -> None:
        for key in ("terminal_soc_minimum_kwh", "terminal_soc_target_kwh"):
            with self.subTest(key=key):
                config = example_config()
                config["battery"] = {"enabled": False}
                config["simulation"]["terminal_soc_policy"] = "cyclic"
                config["simulation"][key] = 20
                with self.assertRaises(ValidationError) as context:
                    validate_config(config)
                self.assertTrue(
                    any(
                        key in error and "must be null or omitted" in error
                        for error in context.exception.errors
                    )
                )

    def test_zero_nominal_battery_capacity_with_positive_bounds_rejected(self) -> None:
        config = example_config()
        config["battery"]["nominal_capacity_kwh"] = 0
        with self.assertRaises(ValidationError) as context:
            validate_config(config)
        self.assertTrue(
            any(
                "nominal_capacity_kwh must be greater than zero" in error
                for error in context.exception.errors
            )
        )

    def test_enabled_zero_capacity_with_all_zero_soc_rejected(self) -> None:
        config = example_config()
        config["battery"].update(
            {
                "nominal_capacity_kwh": 0,
                "minimum_soc_kwh": 0,
                "maximum_soc_kwh": 0,
                "initial_soc_kwh": 0,
            }
        )
        with self.assertRaises(ValidationError) as context:
            validate_config(config)
        self.assertTrue(
            any(
                "nominal_capacity_kwh must be greater than zero" in error
                for error in context.exception.errors
            )
        )

    def test_timezone_database_unavailable_gives_clear_error(self) -> None:
        config = example_config()
        with patch("optimization.data_validator.available_timezones", return_value=set()):
            with self.assertRaises(ValidationError) as context:
                validate_config(config)
        self.assertTrue(
            any("Timezone database is unavailable" in error for error in context.exception.errors)
        )


if __name__ == "__main__":
    unittest.main()
