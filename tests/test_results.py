"""Tests for Phase 10 result processing and export."""

from __future__ import annotations

import copy
import csv
import datetime
import json
import sys
import tempfile
import unittest
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from optimization.data_loader import load_csv_dataset, load_yaml_config  # noqa: E402
from optimization.data_validator import (  # noqa: E402
    ValidatedInterval,
    validate_dataset,
)
from optimization.result_exporter import (  # noqa: E402
    CSV_COLUMNS,
    OutputFileExistsError,
    export_results,
    round_for_serialization,
    serialize_csv_number,
)

try:
    import pyomo.environ as pyo  # noqa: F401

    from optimization.optimization_model import (  # noqa: E402
        ModelBuildError,
        build_optimization_model,
    )
    from optimization.result_processor import (  # noqa: E402
        AcceptedSolutionError,
        DatasetMetadata,
        DatasetMetadataError,
        NoValidDispatchError,
        ProcessedOptimizationResults,
        ResultProcessingError,
        extract_results,
    )
    from optimization.solver import (  # noqa: E402
        AcceptedSolution,
        RunOutcome,
        SolveStatus,
        solve_optimization,
    )

    PYO_AVAILABLE = True
except ImportError:  # pragma: no cover - exercised only without Pyomo
    PYO_AVAILABLE = False


LOCAL_TZ = datetime.timezone(datetime.timedelta(hours=8))
START = datetime.datetime(2026, 1, 1, 0, 0, 0, tzinfo=LOCAL_TZ)
FIXED_TIMESTAMP = datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=LOCAL_TZ)
FIXED_RUN_ID = "runphase10"


def example_config() -> dict:
    return copy.deepcopy(load_yaml_config(ROOT / "config/system_config.example.yaml"))


def daily_intervals() -> list[ValidatedInterval]:
    config = example_config()
    return validate_dataset(
        load_csv_dataset(ROOT / "data/synthetic/daily_input.csv"), config
    )


def disabled_battery_config() -> dict:
    config = example_config()
    config["battery"] = {"enabled": False}
    config["simulation"]["terminal_soc_policy"] = "cyclic"
    config["simulation"]["terminal_soc_minimum_kwh"] = None
    config["simulation"]["terminal_soc_target_kwh"] = None
    return config


def infeasible_intervals() -> list[ValidatedInterval]:
    return [
        ValidatedInterval(
            timestamp=START + datetime.timedelta(hours=index),
            building_load_kw=100.0,
            pv_available_kw=0.0,
            grid_tariff_rm_per_kwh=0.5,
        )
        for index in range(24)
    ]


def metadata() -> object:
    return DatasetMetadata("daily_input", "synthetic")


def process_with_fixed_ids(
    solve_result: object,
    intervals: list[ValidatedInterval],
    config: dict,
) -> ProcessedOptimizationResults:
    return extract_results(
        solve_result,
        intervals,
        config,
        metadata(),
        run_id=FIXED_RUN_ID,
        run_timestamp=FIXED_TIMESTAMP,
    )


@unittest.skipIf(not PYO_AVAILABLE, "Pyomo is not installed")
class ResultHandoffTests(unittest.TestCase):
    def test_stage1_only_handoff_uses_solved_stage1_model(self) -> None:
        config = example_config()
        intervals = daily_intervals()
        result = solve_optimization(intervals, config)
        self.assertEqual(result.outcome, RunOutcome.STAGE1_ONLY_STAGE2_NOT_CONFIGURED)
        self.assertIsNotNone(result.accepted_solution)
        self.assertEqual(result.accepted_solution.stage, "primary")
        self.assertIs(result.accepted_solution.stage_result, result.stage1)
        self.assertEqual(result.accepted_solution.outcome, result.outcome)
        self.assertIsNotNone(result.accepted_solution.model.pv_to_load_kw[1].value)

        with patch(
            "optimization.solver.build_optimization_model",
            side_effect=AssertionError("extraction must not rebuild a model"),
        ), patch(
            "optimization.solver.Highs.solve",
            side_effect=AssertionError("extraction must not re-solve"),
        ):
            processed = process_with_fixed_ids(result, intervals, config)
        self.assertEqual(len(processed.intervals), 24)
        self.assertEqual(result.accepted_solution.stage, "primary")

    def test_two_stage_optimal_handoff_uses_solved_stage2_model(self) -> None:
        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        intervals = daily_intervals()
        result = solve_optimization(intervals, config)
        self.assertEqual(result.outcome, RunOutcome.OPTIMAL_TWO_STAGE)
        self.assertIsNotNone(result.accepted_solution)
        self.assertEqual(result.accepted_solution.stage, "curtailment")
        self.assertIs(result.accepted_solution.stage_result, result.stage2)
        self.assertEqual(result.accepted_solution.outcome, result.outcome)
        processed = process_with_fixed_ids(result, intervals, config)
        self.assertEqual(processed.summary["workflow"]["outcome"], "optimal_two_stage")
        self.assertTrue(processed.summary["workflow"]["two_stage_complete"])
        self.assertEqual(
            processed.summary["solver"]["stage2"]["status"],
            SolveStatus.OPTIMAL.value,
        )

    def test_stage1_fallback_handoff_uses_solved_stage1_model(self) -> None:
        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        intervals = daily_intervals()
        real_builder = build_optimization_model

        def fail_stage2(*args, **kwargs):
            if kwargs.get("stage") == "curtailment":
                raise ModelBuildError("forced stage 2 construction failure")
            return real_builder(*args, **kwargs)

        with patch("optimization.solver.build_optimization_model", side_effect=fail_stage2):
            result = solve_optimization(intervals, config)
        self.assertEqual(result.outcome, RunOutcome.STAGE1_FALLBACK)
        self.assertIsNotNone(result.accepted_solution)
        self.assertEqual(result.accepted_solution.stage, "primary")
        self.assertIs(result.accepted_solution.stage_result, result.stage1)
        self.assertEqual(result.accepted_solution.outcome, result.outcome)
        self.assertTrue(result.fallback_used)
        processed = process_with_fixed_ids(result, intervals, config)
        self.assertEqual(processed.summary["workflow"]["selected_stage"], "primary")
        self.assertTrue(processed.summary["workflow"]["fallback_used"])
        self.assertFalse(processed.summary["workflow"]["complete"])

    def test_no_valid_dispatch_has_no_accepted_solution_and_rejects_extraction(self) -> None:
        config = disabled_battery_config()
        config["grid"]["maximum_import_power_kw"] = 0
        intervals = infeasible_intervals()
        result = solve_optimization(intervals, config)
        self.assertEqual(result.outcome, RunOutcome.NO_VALID_DISPATCH)
        self.assertIsNone(result.accepted_solution)
        self.assertFalse(result.valid_dispatch_available)
        with self.assertRaises(NoValidDispatchError):
            process_with_fixed_ids(result, intervals, config)

    def test_missing_or_inconsistent_accepted_solution_rejected(self) -> None:
        config = example_config()
        intervals = daily_intervals()
        result = solve_optimization(intervals, config)
        missing = replace(result, accepted_solution=None)
        with self.assertRaises(AcceptedSolutionError):
            process_with_fixed_ids(missing, intervals, config)
        wrong_outcome = replace(
            result,
            accepted_solution=replace(
                result.accepted_solution,
                outcome=RunOutcome.STAGE1_FALLBACK,
            ),
        )
        with self.assertRaises(AcceptedSolutionError):
            process_with_fixed_ids(wrong_outcome, intervals, config)
        wrong_stage = replace(
            result,
            accepted_solution=AcceptedSolution(
                stage="curtailment",
                model=result.accepted_solution.model,
                stage_result=result.stage1,
                outcome=result.outcome,
            ),
        )
        with self.assertRaises(AcceptedSolutionError):
            process_with_fixed_ids(wrong_stage, intervals, config)

    def test_wrong_interval_count_or_mismatched_inputs_rejected(self) -> None:
        config = example_config()
        intervals = daily_intervals()
        result = solve_optimization(intervals, config)
        with self.assertRaises(ResultProcessingError):
            process_with_fixed_ids(result, intervals[:23], config)
        changed = list(intervals)
        changed[0] = replace(changed[0], building_load_kw=changed[0].building_load_kw + 1)
        with self.assertRaises(ResultProcessingError):
            process_with_fixed_ids(result, changed, config)


@unittest.skipIf(not PYO_AVAILABLE, "Pyomo is not installed")
class ResultProcessingTests(unittest.TestCase):
    def test_extracts_24_ordered_intervals_with_energy_cost_and_soc(self) -> None:
        config = example_config()
        intervals = daily_intervals()
        result = solve_optimization(intervals, config)
        processed = process_with_fixed_ids(result, intervals, config)
        self.assertEqual(len(processed.intervals), 24)
        self.assertEqual(
            [row.timestamp for row in processed.intervals],
            [interval.timestamp for interval in intervals],
        )
        for row in processed.intervals:
            self.assertIsNotNone(row.battery_soc_kwh)
            self.assertIsNotNone(row.battery_soc_percent)
            self.assertGreaterEqual(row.grid_cost_rm, 0.0)
            self.assertGreaterEqual(row.battery_degradation_cost_rm, 0.0)

        delta = 1.0
        expected_energy = {
            "building_load": sum(r.building_load_kw * delta for r in processed.intervals),
            "pv_available": sum(r.pv_available_kw * delta for r in processed.intervals),
            "pv_to_load": sum(r.pv_to_load_kw * delta for r in processed.intervals),
            "pv_to_battery": sum(r.pv_to_battery_kw * delta for r in processed.intervals),
            "pv_energy_utilized": sum(
                (r.pv_to_load_kw + r.pv_to_battery_kw) * delta
                for r in processed.intervals
            ),
            "pv_curtailed": sum(r.pv_curtailed_kw * delta for r in processed.intervals),
            "grid_import": sum(r.grid_import_kw * delta for r in processed.intervals),
            "battery_charge": sum(r.battery_charge_kw * delta for r in processed.intervals),
            "battery_discharge": sum(
                r.battery_discharge_kw * delta for r in processed.intervals
            ),
        }
        for key, expected in expected_energy.items():
            self.assertAlmostEqual(processed.summary["energy_kwh"][key], expected)

        expected_grid_cost = sum(r.grid_cost_rm for r in processed.intervals)
        expected_deg_cost = sum(
            r.battery_degradation_cost_rm for r in processed.intervals
        )
        self.assertAlmostEqual(
            processed.summary["cost_rm"]["grid_import"], expected_grid_cost
        )
        self.assertAlmostEqual(
            processed.summary["cost_rm"]["battery_degradation"], expected_deg_cost
        )
        self.assertAlmostEqual(
            processed.summary["cost_rm"]["total_operating"],
            expected_grid_cost + expected_deg_cost,
        )
        self.assertAlmostEqual(
            processed.summary["cost_rm"]["total_operating"],
            float(pyo.value(result.accepted_solution.model.primary_cost_rm)),
        )
        self.assertEqual(processed.summary["validation_status"], "not_validated")
        self.assertEqual(processed.summary["dataset_id"], "daily_input")
        self.assertEqual(processed.summary["dataset_type"], "synthetic")
        self.assertEqual(processed.summary["solver"]["status"], "optimal")
        self.assertNotIn("demand_charge", processed.summary["cost_rm"])

    def test_disabled_battery_extracts_null_soc_and_zero_flows(self) -> None:
        config = disabled_battery_config()
        intervals = daily_intervals()
        result = solve_optimization(intervals, config)
        processed = process_with_fixed_ids(result, intervals, config)
        for row in processed.intervals:
            self.assertIsNone(row.battery_soc_kwh)
            self.assertIsNone(row.battery_soc_percent)
            self.assertEqual(row.battery_charge_kw, 0.0)
            self.assertEqual(row.battery_discharge_kw, 0.0)
            self.assertEqual(row.pv_to_battery_kw, 0.0)
            self.assertEqual(row.battery_degradation_cost_rm, 0.0)
        self.assertIsNone(processed.summary["soc"]["initial_kwh"])
        self.assertIsNone(processed.summary["soc"]["final_kwh"])
        self.assertFalse(processed.summary["simulation"]["battery_enabled"])
        self.assertEqual(processed.summary["energy_kwh"]["battery_charge"], 0.0)
        self.assertEqual(processed.summary["energy_kwh"]["battery_discharge"], 0.0)
        self.assertEqual(processed.summary["cost_rm"]["battery_degradation"], 0.0)


@unittest.skipIf(not PYO_AVAILABLE, "Pyomo is not installed")
class ResultExportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = example_config()
        self.intervals = daily_intervals()
        self.solve_result = solve_optimization(self.intervals, self.config)
        self.processed = process_with_fixed_ids(
            self.solve_result, self.intervals, self.config
        )

    def test_export_csv_and_json_with_shared_run_id_and_schema(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            export = export_results(self.processed, self.config, output_dir=tmp)
            self.assertIsNotNone(export.csv_path)
            self.assertIsNotNone(export.json_path)
            self.assertEqual(export.csv_path.name, "optimization_results_20260102_030405_runphase10.csv")
            self.assertEqual(
                export.json_path.name, "optimization_summary_20260102_030405_runphase10.json"
            )
            self.assertEqual(export.csv_path.parent, Path(tmp))
            self.assertEqual(export.json_path.parent, Path(tmp))
            with export.csv_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 24)
            self.assertEqual(tuple(rows[0].keys()), CSV_COLUMNS)
            self.assertEqual(rows[0]["timestamp"], "2026-01-01T00:00:00+08:00")
            summary = json.loads(export.json_path.read_text(encoding="utf-8"))
            self.assertEqual(summary["run_id"], FIXED_RUN_ID)
            self.assertEqual(summary["export_timestamp"], FIXED_TIMESTAMP.isoformat())
            self.assertEqual(summary["dataset_id"], "daily_input")
            self.assertEqual(summary["dataset_type"], "synthetic")
            self.assertEqual(summary["validation_status"], "not_validated")
            self.assertIsInstance(summary["energy_kwh"]["building_load"], (int, float))
            self.assertIsInstance(summary["cost_rm"]["total_operating"], (int, float))
            self.assertNotIsInstance(summary["energy_kwh"]["building_load"], str)
            self.assertNotIn("accepted_solution", summary)
            self.assertNotIn("model", summary)

    def test_export_uses_project_timezone_for_filename_and_metadata(self) -> None:
        utc_timestamp = datetime.datetime(
            2026, 1, 2, 1, 4, 5, tzinfo=datetime.timezone.utc
        )
        processed = extract_results(
            self.solve_result,
            self.intervals,
            self.config,
            metadata(),
            run_id=FIXED_RUN_ID,
            run_timestamp=utc_timestamp,
        )
        with tempfile.TemporaryDirectory() as tmp:
            export = export_results(processed, self.config, output_dir=tmp)
            self.assertEqual(
                export.csv_path.name,
                "optimization_results_20260102_090405_runphase10.csv",
            )
            self.assertEqual(
                export.json_path.name,
                "optimization_summary_20260102_090405_runphase10.json",
            )
            summary = json.loads(export.json_path.read_text(encoding="utf-8"))
            self.assertEqual(
                summary["export_timestamp"], "2026-01-02T09:04:05+08:00"
            )

    def test_output_flag_truth_table(self) -> None:
        cases = [
            (True, True, True, True, True),
            (True, True, False, False, True),
            (True, False, True, True, False),
            (True, False, False, False, False),
            (False, True, True, False, True),
            (False, True, False, False, True),
            (False, False, True, False, False),
            (False, False, False, False, False),
        ]
        for save_intervals, save_summary, export_csv, expect_csv, expect_json in cases:
            with self.subTest(
                save_intervals=save_intervals,
                save_summary=save_summary,
                export_csv=export_csv,
            ):
                config = copy.deepcopy(self.config)
                config["output"].update(
                    {
                        "save_interval_results": save_intervals,
                        "save_daily_summary": save_summary,
                        "export_csv": export_csv,
                    }
                )
                with tempfile.TemporaryDirectory() as tmp:
                    export = export_results(self.processed, config, output_dir=tmp)
                    files = list(Path(tmp).iterdir())
                    self.assertEqual(export.csv_path is not None, expect_csv)
                    self.assertEqual(export.json_path is not None, expect_json)
                    self.assertEqual(len(files), int(expect_csv) + int(expect_json))
                    if not expect_csv:
                        self.assertIsNotNone(export.csv_skipped_reason)
                    if not expect_json:
                        self.assertIsNotNone(export.json_skipped_reason)

    def test_existing_target_file_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp)
            target = output_dir / "optimization_results_20260102_030405_runphase10.csv"
            target.write_text("keep-me", encoding="utf-8")
            with self.assertRaises(OutputFileExistsError):
                export_results(self.processed, self.config, output_dir=output_dir)
            self.assertEqual(target.read_text(encoding="utf-8"), "keep-me")
            self.assertFalse(
                (output_dir / "optimization_summary_20260102_030405_runphase10.json").exists()
            )

    def test_no_valid_dispatch_produces_no_files(self) -> None:
        config = disabled_battery_config()
        config["grid"]["maximum_import_power_kw"] = 0
        intervals = infeasible_intervals()
        result = solve_optimization(intervals, config)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(NoValidDispatchError):
                extract_results(
                    result,
                    intervals,
                    config,
                    metadata(),
                    run_id=FIXED_RUN_ID,
                    run_timestamp=FIXED_TIMESTAMP,
                )
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_reproducible_export_and_no_model_json(self) -> None:
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            export1 = export_results(self.processed, self.config, output_dir=first)
            export2 = export_results(self.processed, self.config, output_dir=second)
            self.assertEqual(
                export1.csv_path.read_bytes(), export2.csv_path.read_bytes()
            )
            self.assertEqual(
                export1.json_path.read_bytes(), export2.json_path.read_bytes()
            )
            summary = json.loads(export1.json_path.read_text(encoding="utf-8"))
            self.assertNotIn("model", summary)
            self.assertNotIn("accepted_solution", summary)

    def test_dataset_metadata_validation(self) -> None:
        for dataset_id, dataset_type in [
            ("", "synthetic"),
            ("id", ""),
            ("id", "not-a-dataset-type"),
            ("id", "real"),
        ]:
            with self.subTest(dataset_id=dataset_id, dataset_type=dataset_type):
                with self.assertRaises(DatasetMetadataError):
                    DatasetMetadata(dataset_id, dataset_type)
        self.assertEqual(
            DatasetMetadata("  dataset-1  ", "Synthetic").dataset_id, "dataset-1"
        )
        self.assertEqual(
            DatasetMetadata("dataset-1", "Synthetic").dataset_type, "synthetic"
        )

    def test_rounding_serialization_boundaries_and_nulls(self) -> None:
        self.assertEqual(round_for_serialization(1.2345675), Decimal("1.234568"))
        self.assertEqual(round_for_serialization(-0.0000001), Decimal("0.000000"))
        self.assertEqual(serialize_csv_number(1.2345675), "1.234568")
        self.assertEqual(serialize_csv_number(1.2), "1.2")
        self.assertEqual(serialize_csv_number(None), "null")
        self.assertEqual(
            round_for_serialization(0.0000015), Decimal("0.000002")
        )

    def test_export_rounding_does_not_mutate_internal_values(self) -> None:
        processed = ProcessedOptimizationResults(
            run_id="precision1",
            run_timestamp=FIXED_TIMESTAMP,
            intervals=(
                replace(
                    self.processed.intervals[0],
                    grid_import_kw=1.2345678,
                    grid_cost_rm=1.2345678,
                ),
            ),
            summary={
                "run_id": "precision1",
                "dataset_id": "precision_ds",
                "dataset_type": "synthetic",
                "validation_status": "not_validated",
                "value": 1.2345678,
            },
        )
        with tempfile.TemporaryDirectory() as tmp:
            export = export_results(processed, self.config, output_dir=tmp)
            self.assertAlmostEqual(processed.intervals[0].grid_import_kw, 1.2345678)
            self.assertAlmostEqual(processed.summary["value"], 1.2345678)
            with export.csv_path.open("r", encoding="utf-8", newline="") as handle:
                row = next(csv.DictReader(handle))
            self.assertEqual(row["grid_import_kw"], "1.234568")
            self.assertEqual(row["grid_cost_rm"], "1.234568")
            summary = json.loads(export.json_path.read_text(encoding="utf-8"))
            self.assertEqual(summary["value"], 1.234568)


if __name__ == "__main__":
    unittest.main()
