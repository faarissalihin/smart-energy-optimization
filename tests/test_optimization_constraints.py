"""Tests for Phase 11 independent post-solve model verification."""

from __future__ import annotations

import copy
import datetime
import math
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from optimization.data_loader import load_csv_dataset, load_yaml_config  # noqa: E402
from optimization.data_validator import (  # noqa: E402
    ValidatedInterval,
    ValidationError,
    validate_config,
    validate_dataset,
)

try:
    import pyomo.environ as pyo  # noqa: F401
    from pyomo.contrib.solver.solvers.highs import Highs  # noqa: E402

    import optimization.model_verification as model_verification_module  # noqa: E402

    from optimization.model_verification import (  # noqa: E402
        CheckResult,
        DispatchSnapshot,
        VerificationEligibilityError,
        VerificationReport,
        VerificationStatus,
        _CallTraceGuard,
        verify_optimization_result,
    )
    from optimization.optimization_model import build_optimization_model  # noqa: E402
    from optimization.result_processor import (  # noqa: E402
        DatasetMetadata,
        extract_results,
    )
    from optimization.solver import (  # noqa: E402
        AcceptedSolution,
        OptimizationSolveResult,
        RunOutcome,
        SolveStatus,
        StageSolveResult,
        solve_optimization,
        solve_stage,
    )

    PYO_AVAILABLE = True
except ImportError:  # pragma: no cover - only when Pyomo is unavailable
    PYO_AVAILABLE = False


TEST_TOL_KW = 1e-5
TEST_TOL_KWH = 1e-5
TEST_TOL_AGG = 1e-4
TEST_TOL_RM = 1e-5

LOCAL_TZ = datetime.timezone(datetime.timedelta(hours=8))
FIXED_TIMESTAMP = datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=LOCAL_TZ)

EXPECTED_CHECK_IDS = (
    "WF-01",
    "WF-02",
    "WF-03",
    "WF-04",
    "WF-05",
    "WF-06",
    "WF-07",
    "EB-01",
    "EB-02",
    "PV-01",
    "PV-02",
    "PV-03",
    "SC-01",
    "SC-02",
    "NG-01",
    "PV-04",
    "GR-01",
    "GR-02",
    "GR-03",
    "GR-04",
    "SOC-01",
    "SOC-02",
    "SOC-03",
    "BAT-01",
    "BAT-02",
    "BAT-03",
    "BAT-04",
    "BAT-05",
    "BAT-06",
    "BAT-07",
    "OBJ-01",
    "OBJ-02",
    "OBJ-03",
    "OBJ-04",
    "OBJ-05",
    "OBJ-06",
    "EA-01",
    "EA-02",
    "EA-03",
    "EA-04",
    "EA-05",
)


def example_config() -> dict:
    return copy.deepcopy(load_yaml_config(ROOT / "config/system_config.example.yaml"))


def config_with_test_tolerances(config: dict | None = None, **overrides: float | None) -> dict:
    cfg = example_config() if config is None else copy.deepcopy(config)
    values: dict[str, float | None] = {
        "validation_residual_tolerance_kw": TEST_TOL_KW,
        "validation_residual_tolerance_kwh": TEST_TOL_KWH,
        "validation_residual_tolerance_kwh_aggregate": TEST_TOL_AGG,
        "validation_residual_tolerance_rm": TEST_TOL_RM,
    }
    values.update(overrides)
    cfg["optimization"].update(values)
    return cfg


def disabled_battery_config(config: dict | None = None) -> dict:
    cfg = example_config() if config is None else copy.deepcopy(config)
    cfg["battery"] = {"enabled": False}
    cfg["simulation"]["terminal_soc_policy"] = "cyclic"
    cfg["simulation"]["terminal_soc_minimum_kwh"] = None
    cfg["simulation"]["terminal_soc_target_kwh"] = None
    return cfg


def intervals_from_dataset(filename: str, config: dict) -> list[ValidatedInterval]:
    return validate_dataset(
        load_csv_dataset(ROOT / "data/synthetic" / filename), config
    )


def check_by_id(report: VerificationReport, check_id: str) -> CheckResult:
    for check in report.checks:
        if check.check_id == check_id:
            return check
    raise AssertionError(f"Missing check {check_id}")


def extract_processed(
    result: OptimizationSolveResult,
    intervals: list[ValidatedInterval],
    config: dict,
    run_id: str = "verifyref",
):
    return extract_results(
        result,
        intervals,
        config,
        DatasetMetadata("daily_input", "synthetic"),
        run_id=run_id,
        run_timestamp=FIXED_TIMESTAMP,
    )


def _base_primary_cost(intervals: list[ValidatedInterval], config: dict) -> float:
    dt = float(config["simulation"]["interval_minutes"]) / 60.0
    total = 0.0
    for interval in intervals:
        pv_load = min(interval.building_load_kw, interval.pv_available_kw)
        grid = max(0.0, interval.building_load_kw - pv_load)
        total += interval.grid_tariff_rm_per_kwh * grid * dt
    return total


def make_manual_result(
    intervals: list[ValidatedInterval],
    config: dict,
    *,
    stage: str = "primary",
    stage1_objective_rm: float | None = None,
    mutate: object | None = None,
) -> OptimizationSolveResult:
    """Build a solved-like handoff with deterministic known dispatch values."""
    validate_config(config)
    battery_enabled = bool(config["battery"]["enabled"])
    dt = float(config["simulation"]["interval_minutes"]) / 60.0
    base_cost = _base_primary_cost(intervals, config)
    if stage == "curtailment":
        epsilon = config["optimization"].get("stage2_objective_tolerance_rm")
        if epsilon is None:
            raise AssertionError("manual stage2 requires epsilon")
        stage1_obj = base_cost if stage1_objective_rm is None else stage1_objective_rm
        model = build_optimization_model(
            intervals,
            config,
            stage="curtailment",
            stage1_optimal_cost_rm=stage1_obj,
        )
    else:
        stage1_obj = base_cost if stage1_objective_rm is None else stage1_objective_rm
        model = build_optimization_model(intervals, config, stage="primary")

    total_curtail = 0.0
    for t, interval in enumerate(intervals, start=1):
        load = interval.building_load_kw
        pv = interval.pv_available_kw
        pv_load = min(load, pv)
        grid = max(0.0, load - pv_load)
        pv_curt = pv - pv_load
        model.pv_to_load_kw[t].value = pv_load
        model.pv_curtailed_kw[t].value = pv_curt
        model.grid_import_kw[t].value = grid
        model.pv_to_battery_kw[t].value = 0.0
        model.battery_charge_kw[t].value = 0.0
        model.battery_discharge_kw[t].value = 0.0
        if battery_enabled:
            model.battery_soc_kwh[t].value = float(config["battery"]["initial_soc_kwh"])
            model.battery_mode[t].value = 0
        total_curtail += pv_curt * dt

    if mutate is not None:
        mutate(model)

    def stage_result(stage_name: str, objective: float) -> StageSolveResult:
        return StageSolveResult(
            stage=stage_name,
            solver_name="highs",
            solver_version=(1, 16, 1),
            status=SolveStatus.OPTIMAL,
            accepted=True,
            termination_condition="convergenceCriteriaSatisfied",
            raw_termination_condition="convergenceCriteriaSatisfied",
            objective_value=objective,
            objective_bound=objective,
            runtime_seconds=0.0,
            solution_loaded=True,
        )

    if stage == "curtailment":
        stage1_res = stage_result("primary", stage1_obj)
        stage2_res = stage_result("curtailment", total_curtail)
        outcome = RunOutcome.OPTIMAL_TWO_STAGE
        accepted = AcceptedSolution(
            stage="curtailment",
            model=model,
            stage_result=stage2_res,
            outcome=outcome,
        )
        return OptimizationSolveResult(
            outcome=outcome,
            stage1=stage1_res,
            stage2=stage2_res,
            selected_stage="curtailment",
            fallback_used=False,
            complete=True,
            two_stage_complete=True,
            valid_dispatch_available=True,
            accepted_solution=accepted,
        )
    stage1_res = stage_result("primary", stage1_obj)
    outcome = RunOutcome.STAGE1_ONLY_STAGE2_NOT_CONFIGURED
    accepted = AcceptedSolution(
        stage="primary",
        model=model,
        stage_result=stage1_res,
        outcome=outcome,
    )
    return OptimizationSolveResult(
        outcome=outcome,
        stage1=stage1_res,
        stage2=None,
        selected_stage="primary",
        fallback_used=False,
        complete=True,
        two_stage_complete=False,
        valid_dispatch_available=True,
        accepted_solution=accepted,
    )


@unittest.skipIf(not PYO_AVAILABLE, "Pyomo is not installed")
class Phase11VerificationBaseTests(unittest.TestCase):
    def test_all_check_ids_and_stage1_only_real_highs_passes(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_processed(result, intervals, config, "stage1ref")
        report = verify_optimization_result(
            result, intervals, config, processed_results=processed
        )
        self.assertEqual(report.verification_status, VerificationStatus.PASSED)
        self.assertEqual(report.overall_status, VerificationStatus.PASSED)
        self.assertEqual(
            tuple(check.check_id for check in report.checks), EXPECTED_CHECK_IDS
        )
        self.assertEqual(report.failed_constraints, ())
        self.assertEqual(check_by_id(report, "EB-01").status, VerificationStatus.PASSED)
        for check_id in ("OBJ-01", "OBJ-02", "OBJ-03", "EA-01", "EA-05"):
            self.assertEqual(
                check_by_id(report, check_id).status,
                VerificationStatus.PASSED,
                msg=check_id,
            )
        self.assertEqual(check_by_id(report, "OBJ-04").status, VerificationStatus.NOT_APPLICABLE)
        self.assertEqual(check_by_id(report, "OBJ-05").status, VerificationStatus.NOT_APPLICABLE)
        self.assertEqual(
            report.tolerances["derived_kwh_interval"],
            TEST_TOL_KW * 1.0,
        )
        self.assertGreater(report.recomputed["energy_kwh"]["building_load"], 0.0)
        self.assertGreater(report.recomputed["cost_rm"]["total_operating"], 0.0)

    def test_missing_processed_reference_makes_obj01_obj02_not_run(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = make_manual_result(intervals, config)
        report = verify_optimization_result(result, intervals, config)
        self.assertEqual(report.verification_status, VerificationStatus.NOT_RUN)
        self.assertEqual(report.failed_constraints, ())
        for check_id in ("OBJ-01", "OBJ-02"):
            check = check_by_id(report, check_id)
            self.assertEqual(check.status, VerificationStatus.NOT_RUN)
            self.assertIsNone(check.residuals)
            self.assertIsNone(check.maximum_absolute_residual)
            self.assertIn("processed_results", check.diagnostic or "")
        self.assertEqual(check_by_id(report, "OBJ-03").status, VerificationStatus.PASSED)
        self.assertEqual(check_by_id(report, "EB-01").status, VerificationStatus.PASSED)
        self.assertEqual(check_by_id(report, "EA-01").status, VerificationStatus.NOT_APPLICABLE)
        self.assertEqual(check_by_id(report, "EA-05").status, VerificationStatus.NOT_APPLICABLE)

    def test_missing_tolerances_fail_closed_and_structural_checks_run(self) -> None:
        config = example_config()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = make_manual_result(intervals, config)
        report = verify_optimization_result(result, intervals, config)
        self.assertEqual(report.verification_status, VerificationStatus.NOT_RUN)
        self.assertNotEqual(report.verification_status, VerificationStatus.PASSED)
        for check_id in ("WF-01", "WF-02", "WF-03", "WF-04", "WF-05", "SOC-01", "BAT-03", "GR-03", "OBJ-06"):
            self.assertEqual(
                check_by_id(report, check_id).status,
                VerificationStatus.PASSED,
                msg=check_id,
            )
        for check_id in (
            "EB-01",
            "PV-01",
            "SC-01",
            "GR-01",
            "GR-02",
            "SOC-02",
            "SOC-03",
            "BAT-01",
            "BAT-05",
            "OBJ-03",
            "EA-02",
            "EA-03",
            "EA-04",
        ):
            self.assertEqual(
                check_by_id(report, check_id).status,
                VerificationStatus.NOT_RUN,
                msg=check_id,
            )
        self.assertIsNone(report.tolerances["derived_kwh_interval"])
        self.assertTrue(any("null/missing" in message for message in report.diagnostics))

    def test_each_missing_tolerance_only_blocks_dependent_checks(self) -> None:
        base_config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", base_config)

        with self.subTest(missing="kw"):
            config = copy.deepcopy(base_config)
            config["optimization"]["validation_residual_tolerance_kw"] = None
            result = make_manual_result(intervals, config)
            report = verify_optimization_result(result, intervals, config)
            self.assertEqual(report.verification_status, VerificationStatus.NOT_RUN)
            for check_id in ("EB-01", "PV-01", "SOC-02", "GR-02", "GR-04"):
                self.assertEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.NOT_RUN,
                    msg=check_id,
                )
            for check_id in ("SOC-03", "BAT-05", "OBJ-03", "EA-02", "EA-03", "EA-04"):
                self.assertEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.PASSED,
                    msg=check_id,
                )

        with self.subTest(missing="kwh_state"):
            config = copy.deepcopy(base_config)
            config["optimization"]["validation_residual_tolerance_kwh"] = None
            result = make_manual_result(intervals, config)
            report = verify_optimization_result(result, intervals, config)
            self.assertEqual(report.verification_status, VerificationStatus.NOT_RUN)
            self.assertEqual(
                check_by_id(report, "SOC-03").status, VerificationStatus.NOT_RUN
            )
            self.assertEqual(
                check_by_id(report, "BAT-05").status, VerificationStatus.NOT_RUN
            )
            self.assertEqual(
                check_by_id(report, "SOC-02").status, VerificationStatus.PASSED
            )
            self.assertEqual(
                check_by_id(report, "EB-01").status, VerificationStatus.PASSED
            )

        with self.subTest(missing="kwh_aggregate"):
            config = copy.deepcopy(base_config)
            config["optimization"][
                "validation_residual_tolerance_kwh_aggregate"
            ] = None
            result = make_manual_result(intervals, config)
            report = verify_optimization_result(result, intervals, config)
            self.assertEqual(report.verification_status, VerificationStatus.NOT_RUN)
            for check_id in ("EA-02", "EA-03", "EA-04"):
                self.assertEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.NOT_RUN,
                    msg=check_id,
                )
            self.assertEqual(
                check_by_id(report, "EB-01").status, VerificationStatus.PASSED
            )
            self.assertEqual(
                check_by_id(report, "SOC-03").status, VerificationStatus.PASSED
            )

        with self.subTest(missing="rm"):
            config = copy.deepcopy(base_config)
            config["optimization"]["validation_residual_tolerance_rm"] = None
            result = make_manual_result(intervals, config)
            report = verify_optimization_result(result, intervals, config)
            self.assertEqual(report.verification_status, VerificationStatus.NOT_RUN)
            for check_id in ("OBJ-01", "OBJ-02", "OBJ-03"):
                self.assertEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.NOT_RUN,
                    msg=check_id,
                )
            self.assertEqual(
                check_by_id(report, "EB-01").status, VerificationStatus.PASSED
            )
            self.assertEqual(
                check_by_id(report, "EA-02").status, VerificationStatus.PASSED
            )

    def test_invalid_tolerance_values_rejected(self) -> None:
        for key in (
            "validation_residual_tolerance_kw",
            "validation_residual_tolerance_kwh",
            "validation_residual_tolerance_kwh_aggregate",
            "validation_residual_tolerance_rm",
        ):
            for bad_value in ("bad", -1.0, float("nan"), float("inf"), True):
                with self.subTest(key=key, value=bad_value):
                    config = example_config()
                    config["optimization"][key] = bad_value
                    with self.assertRaises(ValidationError):
                        validate_config(config)
            with self.subTest(key=key, value="missing_allowed"):
                config = example_config()
                config["optimization"].pop(key, None)
                validate_config(config)

    def test_disabled_battery_real_highs_and_not_applicable(self) -> None:
        config = disabled_battery_config(config_with_test_tolerances())
        intervals = intervals_from_dataset("scenario_battery_disabled.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_processed(result, intervals, config, "disabledref")
        report = verify_optimization_result(
            result, intervals, config, processed_results=processed
        )
        self.assertEqual(report.verification_status, VerificationStatus.PASSED)
        for check_id in (
            "SOC-01",
            "SOC-02",
            "SOC-03",
            "BAT-01",
            "BAT-02",
            "BAT-03",
            "BAT-04",
            "BAT-05",
            "EA-04",
        ):
            self.assertEqual(
                check_by_id(report, check_id).status,
                VerificationStatus.NOT_APPLICABLE,
                msg=check_id,
            )
        for check_id in ("BAT-06", "BAT-07", "EB-01", "PV-01", "GR-02"):
            self.assertEqual(
                check_by_id(report, check_id).status,
                VerificationStatus.PASSED,
                msg=check_id,
            )
        self.assertEqual(
            check_by_id(report, "PV-04").status, VerificationStatus.NOT_APPLICABLE
        )
        self.assertEqual(report.recomputed["cost_rm"]["battery_degradation"], 0.0)

    def test_two_stage_real_highs_separates_cost_limit_and_curtailment(self) -> None:
        config = config_with_test_tolerances()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        intervals = intervals_from_dataset("scenario_solar_surplus.csv", config)
        result = solve_optimization(intervals, config)
        self.assertEqual(result.outcome, RunOutcome.OPTIMAL_TWO_STAGE)
        processed = extract_processed(result, intervals, config, "twostageref")
        report = verify_optimization_result(
            result, intervals, config, processed_results=processed
        )
        self.assertEqual(report.verification_status, VerificationStatus.PASSED)
        self.assertEqual(
            check_by_id(report, "OBJ-03").status, VerificationStatus.NOT_APPLICABLE
        )
        self.assertEqual(check_by_id(report, "OBJ-04").status, VerificationStatus.PASSED)
        self.assertEqual(check_by_id(report, "OBJ-05").status, VerificationStatus.PASSED)
        self.assertIn("stage2_curtailment_calc_kwh", report.recomputed)
        self.assertIn("stage2_primary_limit_rm", report.recomputed)

        # Violate OBJ-04 only by lowering recorded Stage 1 optimum.
        low_stage1 = replace(
            result.stage1,
            objective_value=float(result.stage1.objective_value) - 1.0,
        )
        result_low = replace(result, stage1=low_stage1)
        report_low = verify_optimization_result(
            result_low, intervals, config, processed_results=processed
        )
        self.assertEqual(report_low.verification_status, VerificationStatus.FAILED)
        self.assertEqual(
            check_by_id(report_low, "OBJ-04").status, VerificationStatus.FAILED
        )
        self.assertEqual(
            check_by_id(report_low, "OBJ-05").status, VerificationStatus.PASSED
        )
        self.assertEqual(
            check_by_id(report_low, "OBJ-03").status, VerificationStatus.NOT_APPLICABLE
        )

        # Violate OBJ-05 only by altering recorded Stage 2 curtailment objective.
        changed_stage2 = replace(
            result.stage2,
            objective_value=float(result.stage2.objective_value) + 1.0,
        )
        result_obj = replace(result, stage2=changed_stage2)
        report_obj = verify_optimization_result(
            result_obj, intervals, config, processed_results=processed
        )
        self.assertEqual(report_obj.verification_status, VerificationStatus.FAILED)
        self.assertEqual(
            check_by_id(report_obj, "OBJ-05").status, VerificationStatus.FAILED
        )
        self.assertEqual(
            check_by_id(report_obj, "OBJ-04").status, VerificationStatus.PASSED
        )

    def test_stage1_fallback_real_highs_passed(self) -> None:
        config = config_with_test_tolerances()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        intervals = intervals_from_dataset("daily_input.csv", config)
        real_builder = build_optimization_model

        def fail_stage2(*args: object, **kwargs: object) -> object:
            if kwargs.get("stage") == "curtailment":
                raise RuntimeError("forced stage2 construction failure")
            return real_builder(*args, **kwargs)

        with patch("optimization.solver.build_optimization_model", side_effect=fail_stage2):
            result = solve_optimization(intervals, config)
        self.assertEqual(result.outcome, RunOutcome.STAGE1_FALLBACK)
        processed = extract_processed(result, intervals, config, "fallbackref")
        report = verify_optimization_result(
            result, intervals, config, processed_results=processed
        )
        self.assertEqual(report.verification_status, VerificationStatus.PASSED)
        self.assertEqual(check_by_id(report, "OBJ-03").status, VerificationStatus.PASSED)
        for check_id in ("OBJ-04", "OBJ-05", "WF-06", "WF-07"):
            self.assertEqual(
                check_by_id(report, check_id).status,
                VerificationStatus.NOT_APPLICABLE,
                msg=check_id,
            )
        self.assertTrue(report.workflow["fallback_used"])
        self.assertEqual(report.workflow["outcome"], RunOutcome.STAGE1_FALLBACK.value)


@unittest.skipIf(not PYO_AVAILABLE, "Pyomo is not installed")
class Phase11VerificationEligibilityTests(unittest.TestCase):
    def test_no_valid_dispatch_and_invalid_handoff_rejected(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        good = make_manual_result(intervals, config)

        no_dispatch = replace(
            good,
            outcome=RunOutcome.NO_VALID_DISPATCH,
            valid_dispatch_available=False,
            accepted_solution=None,
            selected_stage=None,
        )
        with self.assertRaises(VerificationEligibilityError):
            verify_optimization_result(no_dispatch, intervals, config)

        with self.subTest(case="missing_accepted_solution"):
            bad = replace(good, accepted_solution=None)
            with self.assertRaises(VerificationEligibilityError):
                verify_optimization_result(bad, intervals, config)

        with self.subTest(case="wrong_handoff_stage"):
            bad_accepted = replace(good.accepted_solution, stage="curtailment")
            bad = replace(good, accepted_solution=bad_accepted)
            with self.assertRaises(VerificationEligibilityError):
                verify_optimization_result(bad, intervals, config)

        with self.subTest(case="non_optimal_stage_result"):
            bad_stage = replace(
                good.accepted_solution.stage_result,
                status=SolveStatus.FEASIBLE_NOT_OPTIMAL,
                accepted=False,
            )
            bad_accepted = replace(good.accepted_solution, stage_result=bad_stage)
            bad = replace(good, accepted_solution=bad_accepted)
            with self.assertRaises(VerificationEligibilityError):
                verify_optimization_result(bad, intervals, config)

        with self.subTest(case="missing_model"):
            bad_accepted = replace(good.accepted_solution, model=None)
            bad = replace(good, accepted_solution=bad_accepted)
            with self.assertRaises(VerificationEligibilityError):
                verify_optimization_result(bad, intervals, config)

        with self.subTest(case="invalid_type"):
            with self.assertRaises(VerificationEligibilityError):
                verify_optimization_result("not-a-result", intervals, config)

    def test_missing_nonfinite_solution_values_failed(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        for label, mutate in (
            ("missing", lambda model: setattr(model.pv_to_load_kw[1], "value", None)),
            ("nan", lambda model: setattr(model.pv_to_load_kw[1], "value", float("nan"))),
            ("inf", lambda model: setattr(model.grid_import_kw[1], "value", float("inf"))),
        ):
            with self.subTest(case=label):
                result = make_manual_result(intervals, config, mutate=mutate)
                report = verify_optimization_result(result, intervals, config)
                self.assertEqual(report.verification_status, VerificationStatus.FAILED)
                self.assertEqual(
                    check_by_id(report, "WF-03").status, VerificationStatus.FAILED
                )
                self.assertEqual(
                    check_by_id(report, "EB-01").status, VerificationStatus.NOT_RUN
                )

        with self.subTest(case="invalid_stage_objective"):
            result = make_manual_result(intervals, config)
            bad_stage = replace(result.stage1, objective_value=float("nan"))
            bad = replace(
                result,
                stage1=bad_stage,
                accepted_solution=replace(
                    result.accepted_solution, stage_result=bad_stage
                ),
            )
            report = verify_optimization_result(bad, intervals, config)
            self.assertEqual(report.verification_status, VerificationStatus.FAILED)
            self.assertEqual(
                check_by_id(report, "WF-03").status, VerificationStatus.FAILED
            )

    def test_wf04_model_input_mismatch_failed(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = make_manual_result(intervals, config)

        with self.subTest(case="interval_count_mismatch"):
            report = verify_optimization_result(result, intervals[:-1], config)
            self.assertEqual(report.verification_status, VerificationStatus.FAILED)
            self.assertEqual(
                check_by_id(report, "WF-04").status, VerificationStatus.FAILED
            )
            self.assertEqual(
                check_by_id(report, "EB-01").status, VerificationStatus.NOT_RUN
            )

        with self.subTest(case="input_value_mismatch"):
            changed = list(intervals)
            changed[0] = replace(changed[0], building_load_kw=changed[0].building_load_kw + 1.0)
            report = verify_optimization_result(result, changed, config)
            self.assertEqual(report.verification_status, VerificationStatus.FAILED)
            self.assertEqual(
                check_by_id(report, "WF-04").status, VerificationStatus.FAILED
            )

    def test_wf06_wf07_two_stage_metadata_failures(self) -> None:
        config = config_with_test_tolerances()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        intervals = intervals_from_dataset("scenario_solar_surplus.csv", config)
        result = make_manual_result(intervals, config, stage="curtailment")

        with self.subTest(case="workflow_flag_mismatch"):
            bad = replace(result, complete=False)
            report = verify_optimization_result(bad, intervals, config)
            self.assertEqual(report.verification_status, VerificationStatus.FAILED)
            self.assertEqual(
                check_by_id(report, "WF-06").status, VerificationStatus.FAILED
            )

        with self.subTest(case="invalid_stage1_objective"):
            bad_stage1 = replace(result.stage1, objective_value=-1.0)
            bad = replace(result, stage1=bad_stage1)
            report = verify_optimization_result(bad, intervals, config)
            self.assertEqual(report.verification_status, VerificationStatus.FAILED)
            self.assertEqual(
                check_by_id(report, "WF-07").status, VerificationStatus.FAILED
            )

    def test_no_rebuild_or_resolve_during_verification(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = make_manual_result(intervals, config)
        processed = extract_processed(result, intervals, config, "norebuildref")
        with patch(
            "optimization.solver.build_optimization_model",
            side_effect=AssertionError("model rebuilt during verification"),
        ), patch(
            "optimization.solver.Highs.solve",
            side_effect=AssertionError("solver invoked during verification"),
        ):
            report = verify_optimization_result(
                result, intervals, config, processed_results=processed
            )
        self.assertEqual(report.verification_status, VerificationStatus.PASSED)
        self.assertEqual(check_by_id(report, "WF-05").status, VerificationStatus.PASSED)


@unittest.skipIf(not PYO_AVAILABLE, "Pyomo is not installed")
class Phase11VerificationCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = config_with_test_tolerances()
        self.intervals = intervals_from_dataset("daily_input.csv", self.config)
        self.result = make_manual_result(self.intervals, self.config)

    def _verify_mutated(
        self,
        config: dict | None = None,
        intervals: list[ValidatedInterval] | None = None,
        mutate: object | None = None,
        *,
        stage: str = "primary",
    ) -> VerificationReport:
        cfg = self.config if config is None else config
        ivs = self.intervals if intervals is None else intervals
        result = make_manual_result(ivs, cfg, stage=stage, mutate=mutate)
        return verify_optimization_result(result, ivs, cfg)

    def test_balance_pv_and_solar_surplus_mutations_fail_expected_checks(self) -> None:
        mutations = [
            ("EB-01", lambda model: setattr(model.grid_import_kw[1], "value", model.grid_import_kw[1].value + 1.0)),
            ("PV-01", lambda model: setattr(model.pv_curtailed_kw[1], "value", model.pv_curtailed_kw[1].value + 1.0)),
            ("PV-02", lambda model: setattr(model.pv_to_load_kw[1], "value", model.pv_to_load_kw[1].value + 1.0)),
            ("SC-01", lambda model: setattr(model.battery_charge_kw[1], "value", model.battery_charge_kw[1].value + 1.0)),
            ("NG-01", lambda model: setattr(model.pv_curtailed_kw[1], "value", -1.0)),
            ("GR-01", lambda model: setattr(model.grid_import_kw[1], "value", -1.0)),
            ("GR-02", lambda model: setattr(model.grid_import_kw[1], "value", 1001.0)),
        ]
        for check_id, mutate in mutations:
            with self.subTest(check_id=check_id):
                report = self._verify_mutated(mutate=mutate)
                self.assertEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.FAILED,
                    msg=check_id,
                )

        # Surplus-specific checks: PV-03, SC-02, PV-04 and GR-04 derived check.
        surplus_config = config_with_test_tolerances()
        surplus_config["solar"]["max_ac_output_kw"] = 100.0
        surplus_intervals = intervals_from_dataset(
            "scenario_solar_surplus.csv", surplus_config
        )
        def first_surplus_interval(model: object) -> int:
            for t in model.T:
                if float(model.pv_available_kw[t]) >= float(model.building_load_kw[t]):
                    return t
            raise AssertionError("expected a surplus interval")

        def mutate_surplus_grid(model: object) -> None:
            t = first_surplus_interval(model)
            model.grid_import_kw[t].value = 10.0

        def mutate_pv_battery_100(model: object) -> None:
            model.pv_to_battery_kw[1].value = 100.0
            model.battery_charge_kw[1].value = 100.0

        def mutate_pv_inverter_limit(model: object) -> None:
            t = first_surplus_interval(model)
            pv_load = float(model.pv_to_load_kw[t].value)
            model.pv_to_battery_kw[t].value = 101.0 - pv_load
            model.battery_charge_kw[t].value = 101.0 - pv_load

        for check_id, mutate, limit in (
            ("PV-03", mutate_pv_battery_100, 200.0),
            ("SC-02", mutate_surplus_grid, 100.0),
            ("PV-04", mutate_pv_inverter_limit, 100.0),
            ("GR-04", mutate_surplus_grid, 100.0),
        ):
            with self.subTest(check_id=check_id):
                cfg = copy.deepcopy(surplus_config)
                cfg["solar"]["max_ac_output_kw"] = limit
                report = self._verify_mutated(
                    config=cfg, intervals=surplus_intervals, mutate=mutate
                )
                self.assertEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.FAILED,
                    msg=check_id,
                )

    def test_optional_inverter_limit_pass_and_structural_grid_export_failure(self) -> None:
        config = config_with_test_tolerances()
        config["solar"]["max_ac_output_kw"] = 100.0
        intervals = intervals_from_dataset("scenario_solar_surplus.csv", config)
        result = make_manual_result(intervals, config)
        report = verify_optimization_result(result, intervals, config)
        self.assertEqual(check_by_id(report, "PV-04").status, VerificationStatus.PASSED)

        def add_export(model: object) -> None:
            model.grid_export_kw = pyo.Var(model.T, domain=pyo.NonNegativeReals)

        report_export = self._verify_mutated(
            config=config, intervals=intervals, mutate=add_export
        )
        self.assertEqual(
            check_by_id(report_export, "GR-03").status,
            VerificationStatus.FAILED,
        )

    def test_battery_soc_mode_limits_and_terminal_mutations(self) -> None:
        mutations = [
            (
                "SOC-02",
                lambda model: setattr(
                    model.battery_soc_kwh[1],
                    "value",
                    model.battery_soc_kwh[1].value + 1.0,
                ),
            ),
            (
                "SOC-03",
                lambda model: setattr(model.battery_soc_kwh[1], "value", 136.0),
            ),
            (
                "BAT-01",
                lambda model: setattr(model.battery_charge_kw[1], "value", 1.0),
            ),
            (
                "BAT-02",
                lambda model: setattr(model.battery_discharge_kw[1], "value", 60.0),
            ),
            (
                "BAT-03",
                lambda model: setattr(model.battery_mode[1], "value", 0.5),
            ),
            (
                "BAT-04",
                lambda model: (
                    setattr(model.battery_charge_kw[1], "value", 1.0),
                    setattr(model.battery_discharge_kw[1], "value", 1.0),
                    setattr(model.battery_mode[1], "value", 0.5),
                ),
            ),
            (
                "BAT-05",
                lambda model: setattr(model.battery_soc_kwh[24], "value", 76.0),
            ),
        ]
        for check_id, mutate in mutations:
            with self.subTest(check_id=check_id):
                report = self._verify_mutated(mutate=mutate)
                self.assertEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.FAILED,
                    msg=check_id,
                )

    def test_disabled_battery_fixed_zero_and_null_reporting_failures(self) -> None:
        config = disabled_battery_config(config_with_test_tolerances())
        intervals = intervals_from_dataset("scenario_battery_disabled.csv", config)
        result = make_manual_result(intervals, config)

        def violate_fixed_zero(model: object) -> None:
            model.pv_to_battery_kw[1].value = 0.5

        report = self._verify_mutated(
            config=config, intervals=intervals, mutate=violate_fixed_zero
        )
        self.assertEqual(check_by_id(report, "BAT-06").status, VerificationStatus.FAILED)

        processed = extract_results(
            result,
            intervals,
            config,
            DatasetMetadata("disabled", "synthetic"),
            run_id="disabledcheck",
            run_timestamp=FIXED_TIMESTAMP,
        )
        bad_interval = replace(processed.intervals[0], battery_soc_kwh=0.0)
        bad_processed = replace(
            processed,
            intervals=(bad_interval,) + processed.intervals[1:],
        )
        report_null = verify_optimization_result(
            result, intervals, config, processed_results=bad_processed
        )
        self.assertEqual(check_by_id(report_null, "BAT-07").status, VerificationStatus.FAILED)

    def test_derived_soc_interval_tolerance_and_state_tolerance_are_separate(self) -> None:
        config = config_with_test_tolerances(
            validation_residual_tolerance_kw=0.5,
            validation_residual_tolerance_kwh=0.1,
            validation_residual_tolerance_kwh_aggregate=10.0,
            validation_residual_tolerance_rm=10.0,
        )
        intervals = intervals_from_dataset("daily_input.csv", config)

        def mutate_soc(delta: float) -> object:
            def mutate(model: object) -> None:
                model.battery_soc_kwh[1].value = (model.battery_soc_kwh[1].value or 0.0) + delta

            return mutate

        for delta, expected_status in ((0.25, VerificationStatus.PASSED), (0.5, VerificationStatus.PASSED), (0.5001, VerificationStatus.FAILED)):
            with self.subTest(delta=delta):
                report = self._verify_mutated(
                    config=config, intervals=intervals, mutate=mutate_soc(delta)
                )
                self.assertEqual(
                    check_by_id(report, "SOC-02").status,
                    expected_status,
                )

        # 0.2 at the final SOC is within derived kw*dt=0.5 but exceeds separate
        # state tolerance 0.1 (BAT-05 cyclic terminal check).
        def mutate_last_soc(model: object) -> None:
            model.battery_soc_kwh[24].value = (
                model.battery_soc_kwh[24].value or 0.0
            ) + 0.2

        report = self._verify_mutated(
            config=config, intervals=intervals, mutate=mutate_last_soc
        )
        self.assertEqual(check_by_id(report, "SOC-02").status, VerificationStatus.PASSED)
        self.assertEqual(check_by_id(report, "BAT-05").status, VerificationStatus.FAILED)

    def test_residual_boundaries_and_full_precision(self) -> None:
        config = config_with_test_tolerances(
            validation_residual_tolerance_kw=0.5,
            validation_residual_tolerance_kwh=10.0,
            validation_residual_tolerance_kwh_aggregate=100.0,
            validation_residual_tolerance_rm=10.0,
        )
        intervals = intervals_from_dataset("daily_input.csv", config)

        def mutate_grid(delta: float) -> object:
            def mutate(model: object) -> None:
                model.grid_import_kw[1].value = (model.grid_import_kw[1].value or 0.0) + delta

            return mutate

        for delta, expected in (
            (0.25, VerificationStatus.PASSED),
            (0.5, VerificationStatus.PASSED),
            (0.5001, VerificationStatus.FAILED),
        ):
            with self.subTest(delta=delta):
                report = self._verify_mutated(
                    config=config, intervals=intervals, mutate=mutate_grid(delta)
                )
                eb = check_by_id(report, "EB-01")
                self.assertEqual(eb.status, expected)
                self.assertAlmostEqual(eb.maximum_absolute_residual or 0.0, abs(delta), places=12)
                if expected == VerificationStatus.FAILED:
                    self.assertIn(1, eb.failed_intervals)

        # Full precision preservation: a 1e-7 residual is not rounded away.
        config_tight = copy.deepcopy(config)
        config_tight["optimization"]["validation_residual_tolerance_kw"] = 1e-8
        report_tight = self._verify_mutated(
            config=config_tight, intervals=intervals, mutate=mutate_grid(1e-7)
        )
        self.assertEqual(
            check_by_id(report_tight, "EB-01").status, VerificationStatus.FAILED
        )
        self.assertGreater(
            check_by_id(report_tight, "EB-01").maximum_absolute_residual or 0.0,
            9e-8,
        )

    def test_primary_cost_reconciliation_and_processed_output_checks(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_results(
            result,
            intervals,
            config,
            DatasetMetadata("daily_input", "synthetic"),
            run_id="verifycost",
            run_timestamp=FIXED_TIMESTAMP,
        )
        report = verify_optimization_result(
            result, intervals, config, processed_results=processed
        )
        self.assertEqual(report.verification_status, VerificationStatus.PASSED)
        for check_id in ("OBJ-01", "OBJ-02", "OBJ-03", "EA-01", "EA-05"):
            self.assertEqual(
                check_by_id(report, check_id).status,
                VerificationStatus.PASSED,
                msg=check_id,
            )

        with self.subTest(case="obj03_objective_mismatch"):
            bad_stage = replace(result.stage1, objective_value=float(result.stage1.objective_value) + 1.0)
            bad_result = replace(result, stage1=bad_stage)
            report_bad = verify_optimization_result(bad_result, intervals, config)
            self.assertEqual(report_bad.verification_status, VerificationStatus.FAILED)
            self.assertEqual(
                check_by_id(report_bad, "OBJ-03").status, VerificationStatus.FAILED
            )

        with self.subTest(case="processed_grid_cost_mismatch"):
            bad_interval = replace(processed.intervals[0], grid_cost_rm=processed.intervals[0].grid_cost_rm + 1.0)
            bad_processed = replace(
                processed, intervals=(bad_interval,) + processed.intervals[1:]
            )
            report_bad = verify_optimization_result(
                result, intervals, config, processed_results=bad_processed
            )
            self.assertEqual(
                check_by_id(report_bad, "OBJ-01").status, VerificationStatus.FAILED
            )
            self.assertEqual(
                check_by_id(report_bad, "EA-05").status, VerificationStatus.FAILED
            )

        with self.subTest(case="processed_summary_energy_mismatch"):
            bad_summary = copy.deepcopy(processed.summary)
            bad_summary["energy_kwh"]["building_load"] += 1.0
            bad_processed = replace(processed, summary=bad_summary)
            report_bad = verify_optimization_result(
                result, intervals, config, processed_results=bad_processed
            )
            self.assertEqual(
                check_by_id(report_bad, "EA-01").status, VerificationStatus.FAILED
            )
            self.assertEqual(
                check_by_id(report_bad, "EA-05").status, VerificationStatus.FAILED
            )

        with self.subTest(case="processed_extra_cost_component"):
            bad_summary = copy.deepcopy(processed.summary)
            bad_summary["cost_rm"]["demand_charge"] = 1.0
            bad_processed = replace(processed, summary=bad_summary)
            report_bad = verify_optimization_result(
                result, intervals, config, processed_results=bad_processed
            )
            self.assertEqual(
                check_by_id(report_bad, "OBJ-06").status, VerificationStatus.FAILED
            )

        with self.subTest(case="processed_validation_status_must_remain_not_validated"):
            bad_summary = copy.deepcopy(processed.summary)
            bad_summary["validation_status"] = "passed"
            bad_processed = replace(processed, summary=bad_summary)
            report_bad = verify_optimization_result(
                result, intervals, config, processed_results=bad_processed
            )
            self.assertEqual(
                check_by_id(report_bad, "EA-05").status, VerificationStatus.FAILED
            )

    def test_battery_terminal_policy_minimum_and_target(self) -> None:
        base = config_with_test_tolerances(
            validation_residual_tolerance_kw=0.11,
            validation_residual_tolerance_kwh=0.5,
            validation_residual_tolerance_kwh_aggregate=0.77,
            validation_residual_tolerance_rm=1.23,
        )
        intervals = intervals_from_dataset("daily_input.csv", base)

        def make_policy_result(policy: str, value: float | None = None):
            cfg = copy.deepcopy(base)
            cfg["simulation"]["terminal_soc_policy"] = policy
            cfg["simulation"]["terminal_soc_minimum_kwh"] = (
                value if policy == "minimum" else None
            )
            cfg["simulation"]["terminal_soc_target_kwh"] = (
                value if policy == "target" else None
            )
            return cfg, make_manual_result(intervals, cfg)

        # Default manual SOC remains initial 75 kWh.
        for policy, value, expected in (
            ("minimum", 70.0, VerificationStatus.PASSED),
            ("minimum", 80.0, VerificationStatus.FAILED),
            ("target", 75.0, VerificationStatus.PASSED),
            ("target", 80.0, VerificationStatus.FAILED),
        ):
            with self.subTest(policy=policy, value=value):
                cfg, result = make_policy_result(policy, value)
                report = verify_optimization_result(result, intervals, cfg)
                check = check_by_id(report, "BAT-05")
                self.assertEqual(check.status, expected)
                if expected == VerificationStatus.FAILED:
                    self.assertGreater(check.maximum_absolute_residual or 0.0, 0.5)

        # Exact state-tolerance boundaries for minimum and target policies.
        for policy in ("minimum", "target"):
            for delta, expected in (
                (0.25, VerificationStatus.PASSED),
                (0.5, VerificationStatus.PASSED),
                (0.5001, VerificationStatus.FAILED),
            ):
                with self.subTest(policy=policy, boundary_delta=delta):
                    cfg, result = make_policy_result(policy, 75.0 + delta)
                    report = verify_optimization_result(result, intervals, cfg)
                    check = check_by_id(report, "BAT-05")
                    self.assertEqual(check.status, expected)
                    self.assertIsNotNone(check.residuals)
                    self.assertEqual(len(check.residuals or ()), 24)
                    self.assertAlmostEqual(
                        check.maximum_absolute_residual or 0.0, delta, places=9
                    )
                    if expected == VerificationStatus.FAILED:
                        self.assertEqual(check.failed_intervals, (24,))
                        self.assertIn("Residual exceeds tolerance", check.diagnostic or "")
                    else:
                        self.assertEqual(check.failed_intervals, ())
                        self.assertIsNone(check.diagnostic)

        # Missing/malformed terminal configuration is rejected by validation.
        for policy, minimum, target in (
            ("minimum", None, None),
            ("target", None, None),
            ("invalid", 20.0, None),
        ):
            with self.subTest(policy=policy, case="missing_config"):
                cfg = copy.deepcopy(base)
                cfg["simulation"]["terminal_soc_policy"] = policy
                cfg["simulation"]["terminal_soc_minimum_kwh"] = minimum
                cfg["simulation"]["terminal_soc_target_kwh"] = target
                valid_result = make_manual_result(intervals, base)
                with self.assertRaises(ValidationError):
                    verify_optimization_result(valid_result, intervals, cfg)

        # Missing terminal SOC state value fails WF-03, not a silent pass.
        cfg, result = make_policy_result("target", 75.0)
        result.accepted_solution.model.battery_soc_kwh[24].value = None
        report_missing = verify_optimization_result(result, intervals, cfg)
        self.assertEqual(report_missing.verification_status, VerificationStatus.FAILED)
        self.assertEqual(
            check_by_id(report_missing, "WF-03").status, VerificationStatus.FAILED
        )

    def test_tolerance_boundaries_for_remaining_numeric_checks(self) -> None:
        # Distinct test-only tolerances per key catch cross-key substitution.
        config = config_with_test_tolerances(
            validation_residual_tolerance_kw=0.5,
            validation_residual_tolerance_kwh=0.75,
            validation_residual_tolerance_kwh_aggregate=1.25,
            validation_residual_tolerance_rm=1.5,
        )
        intervals = intervals_from_dataset("daily_input.csv", config)

        def set_var(name: str, index: int, value: float):
            def mutate(model: object) -> None:
                getattr(model, name)[index].value = value

            return mutate

        def add_var(name: str, index: int, delta: float):
            def mutate(model: object) -> None:
                var = getattr(model, name)[index]
                var.value = (var.value or 0.0) + delta

            return mutate

        def same_surplus_index(model: object) -> int:
            for t in model.T:
                if float(model.pv_available_kw[t]) >= float(
                    model.building_load_kw[t]
                ):
                    return int(t)
            raise AssertionError("no surplus interval")

        def assert_boundary(
            report: VerificationReport,
            check_id: str,
            delta: float,
            expected: VerificationStatus,
            *,
            scalar: bool = False,
            failed_interval: int | None = 1,
        ) -> None:
            check = check_by_id(report, check_id)
            self.assertEqual(check.status, expected, msg=check_id)
            self.assertIsNotNone(check.maximum_absolute_residual)
            self.assertAlmostEqual(
                check.maximum_absolute_residual or 0.0, delta, places=9
            )
            if expected == VerificationStatus.FAILED:
                if scalar:
                    self.assertEqual(check.failed_intervals, ())
                    self.assertIn("scalar residual", check.diagnostic or "")
                else:
                    self.assertIn(
                        failed_interval,
                        check.failed_intervals,
                        msg=check_id,
                    )
                    self.assertIn(
                        "Residual exceeds tolerance",
                        check.diagnostic or "",
                        msg=check_id,
                    )
            else:
                self.assertEqual(check.failed_intervals, ())
                self.assertIsNone(check.diagnostic, msg=check_id)

        # kW interval checks: below / equal / above tau_kW = 0.5.
        for check_id, factory, failed_interval in (
            ("EB-02", lambda d: add_var("grid_import_kw", 1, d), 1),
            ("PV-01", lambda d: add_var("pv_curtailed_kw", 1, d), 1),
            ("PV-02", lambda d: add_var("pv_to_load_kw", 1, d), 1),
            ("SC-01", lambda d: add_var("battery_charge_kw", 1, d), 1),
            ("BAT-01", lambda d: add_var("battery_charge_kw", 1, d), 1),
            (
                "BAT-02",
                lambda d: set_var("battery_discharge_kw", 1, 50.0 + d),
                1,
            ),
            (
                "BAT-04",
                lambda d: (
                    set_var("battery_charge_kw", 1, d),
                    set_var("battery_discharge_kw", 1, d),
                ),
                1,
            ),
            ("GR-01", lambda d: set_var("grid_import_kw", 1, -d), 1),
            ("NG-01", lambda d: set_var("pv_curtailed_kw", 1, -d), 1),
        ):
            for delta, expected in (
                (0.25, VerificationStatus.PASSED),
                (0.5, VerificationStatus.PASSED),
                (0.5001, VerificationStatus.FAILED),
            ):
                with self.subTest(check_id=check_id, delta=delta):
                    mutation = factory(delta)
                    if check_id == "BAT-04":
                        def combined(model: object, mutation=mutation) -> None:
                            mutation[0](model)
                            mutation[1](model)

                        mutate = combined
                    else:
                        mutate = mutation
                    report = self._verify_mutated(
                        config=config, intervals=intervals, mutate=mutate
                    )
                    assert_boundary(
                        report,
                        check_id,
                        delta,
                        expected,
                        failed_interval=failed_interval,
                    )

        # PV-04 optional inverter limit boundary (configured max 500 kW).
        pv04_cfg = copy.deepcopy(config)
        pv04_cfg["solar"]["max_ac_output_kw"] = 500.0
        pv04_intervals = intervals_from_dataset("daily_input.csv", pv04_cfg)
        for delta, expected in (
            (0.25, VerificationStatus.PASSED),
            (0.5, VerificationStatus.PASSED),
            (0.5001, VerificationStatus.FAILED),
        ):
            with self.subTest(check_id="PV-04", delta=delta):
                report = self._verify_mutated(
                    config=pv04_cfg,
                    intervals=pv04_intervals,
                    mutate=set_var("pv_to_load_kw", 1, 500.0 + delta),
                )
                assert_boundary(report, "PV-04", delta, expected, failed_interval=1)

        # Surplus-only kW checks: PV-03 and SC-02.
        surplus_cfg = config_with_test_tolerances(
            validation_residual_tolerance_kw=0.5,
            validation_residual_tolerance_kwh=0.75,
            validation_residual_tolerance_kwh_aggregate=1.25,
            validation_residual_tolerance_rm=1.5,
        )
        surplus_intervals = intervals_from_dataset(
            "scenario_solar_surplus.csv", surplus_cfg
        )

        def surplus_mutation(delta: float):
            def mutate(model: object) -> None:
                for t in model.T:
                    if float(model.pv_available_kw[t]) >= float(
                        model.building_load_kw[t]
                    ):
                        surplus = float(model.pv_available_kw[t]) - float(
                            model.building_load_kw[t]
                        )
                        model.pv_to_battery_kw[t].value = surplus + delta
                        return
                raise AssertionError("no surplus interval")

            return mutate

        def sc02_mutation(delta: float):
            def mutate(model: object) -> None:
                model.grid_import_kw[same_surplus_index(model)].value = delta

            return mutate

        for check_id, factory in (
            ("PV-03", surplus_mutation),
            ("SC-02", sc02_mutation),
        ):
            for delta, expected in (
                (0.25, VerificationStatus.PASSED),
                (0.5, VerificationStatus.PASSED),
                (0.5001, VerificationStatus.FAILED),
            ):
                with self.subTest(check_id=check_id, delta=delta):
                    report = self._verify_mutated(
                        config=surplus_cfg,
                        intervals=surplus_intervals,
                        mutate=factory(delta),
                    )
                    check = check_by_id(report, check_id)
                    self.assertEqual(check.status, expected)
                    self.assertAlmostEqual(
                        check.maximum_absolute_residual or 0.0, delta, places=9
                    )
                    if expected == VerificationStatus.FAILED:
                        self.assertTrue(check.failed_intervals)
                        self.assertIn(
                            "Residual exceeds tolerance",
                            check.diagnostic or "",
                        )
                    else:
                        self.assertEqual(check.failed_intervals, ())
                        self.assertIsNone(check.diagnostic)

        # GR-02 with dispatched grid equal to configured maximum (1000 kW).
        grid_cfg = config_with_test_tolerances(
            validation_residual_tolerance_kw=0.5,
            validation_residual_tolerance_kwh=0.75,
            validation_residual_tolerance_kwh_aggregate=1.25,
            validation_residual_tolerance_rm=1.5,
        )
        grid_cfg["grid"]["maximum_import_power_kw"] = 1000.0
        grid_intervals = [
            replace(
                intervals[0],
                timestamp=intervals[0].timestamp + datetime.timedelta(hours=i),
                building_load_kw=1000.0,
                pv_available_kw=0.0,
                grid_tariff_rm_per_kwh=0.5,
            )
            for i in range(24)
        ]
        for delta, expected in (
            (0.25, VerificationStatus.PASSED),
            (0.5, VerificationStatus.PASSED),
            (0.5001, VerificationStatus.FAILED),
        ):
            with self.subTest(check_id="GR-02", delta=delta):
                report = self._verify_mutated(
                    config=grid_cfg,
                    intervals=grid_intervals,
                    mutate=set_var("grid_import_kw", 1, 1000.0 + delta),
                )
                assert_boundary(report, "GR-02", delta, expected, failed_interval=1)

        # BAT-06 disabled battery fixed-zero boundary.
        disabled_cfg = disabled_battery_config(
            config_with_test_tolerances(
                validation_residual_tolerance_kw=0.5,
                validation_residual_tolerance_kwh=0.75,
                validation_residual_tolerance_kwh_aggregate=1.25,
                validation_residual_tolerance_rm=1.5,
            )
        )
        disabled_intervals = intervals_from_dataset(
            "scenario_battery_disabled.csv", disabled_cfg
        )
        for delta, expected in (
            (0.25, VerificationStatus.PASSED),
            (0.5, VerificationStatus.PASSED),
            (0.5001, VerificationStatus.FAILED),
        ):
            with self.subTest(check_id="BAT-06", delta=delta):
                report = self._verify_mutated(
                    config=disabled_cfg,
                    intervals=disabled_intervals,
                    mutate=set_var("pv_to_battery_kw", 1, delta),
                )
                assert_boundary(report, "BAT-06", delta, expected, failed_interval=1)

        # State kWh check SOC-03 boundary against tau_kWh,state = 0.75.
        for delta, expected in (
            (0.375, VerificationStatus.PASSED),
            (0.75, VerificationStatus.PASSED),
            (0.7501, VerificationStatus.FAILED),
        ):
            with self.subTest(check_id="SOC-03", delta=delta):
                report = self._verify_mutated(
                    config=config,
                    intervals=intervals,
                    mutate=set_var("battery_soc_kwh", 1, 135.0 + delta),
                )
                assert_boundary(report, "SOC-03", delta, expected, failed_interval=1)

        # Aggregate kWh scalar checks EA-02, EA-03, EA-04 against 1.25.
        for check_id, mutate in (
            ("EA-02", add_var("pv_curtailed_kw", 1, 0.0)),
            ("EA-03", add_var("grid_import_kw", 1, 0.0)),
            ("EA-04", set_var("battery_soc_kwh", 24, 0.0)),
        ):
            for delta, expected in (
                (0.625, VerificationStatus.PASSED),
                (1.25, VerificationStatus.PASSED),
                (1.2501, VerificationStatus.FAILED),
            ):
                with self.subTest(check_id=check_id, delta=delta):
                    if check_id == "EA-02":
                        actual_mutate = add_var("pv_curtailed_kw", 1, delta)
                    elif check_id == "EA-03":
                        actual_mutate = add_var("grid_import_kw", 1, delta)
                    else:
                        actual_mutate = set_var(
                            "battery_soc_kwh", 24, 75.0 + delta
                        )
                    report = self._verify_mutated(
                        config=config, intervals=intervals, mutate=actual_mutate
                    )
                    assert_boundary(
                        report, check_id, delta, expected, scalar=True
                    )

        # RM scalar check OBJ-03 boundary against tau_RM = 1.5.
        def report_with_stage1_obj(cfg: dict, ivs: list, delta: float):
            result = make_manual_result(ivs, cfg)
            altered = replace(
                result,
                stage1=replace(
                    result.stage1,
                    objective_value=float(result.stage1.objective_value) + delta,
                ),
            )
            return verify_optimization_result(altered, ivs, cfg)

        for delta, expected in (
            (0.75, VerificationStatus.PASSED),
            (1.5, VerificationStatus.PASSED),
            (1.5001, VerificationStatus.FAILED),
        ):
            with self.subTest(check_id="OBJ-03", delta=delta):
                report = report_with_stage1_obj(config, intervals, delta)
                check = check_by_id(report, "OBJ-03")
                self.assertEqual(check.status, expected)
                self.assertEqual(check.failed_intervals, ())
                self.assertAlmostEqual(
                    check.maximum_absolute_residual or 0.0, delta, places=9
                )
                if expected == VerificationStatus.FAILED:
                    self.assertIn("scalar residual", check.diagnostic or "")
                else:
                    self.assertIsNone(check.diagnostic)

        # Stage 2 boundaries: OBJ-04 uses tau_RM (1.5); OBJ-05 uses
        # tau_kWh,aggregate (1.25), not RM/epsilon.
        two_stage_cfg = copy.deepcopy(config)
        two_stage_cfg["optimization"]["stage2_objective_tolerance_rm"] = 0.0
        base_cost = _base_primary_cost(intervals, two_stage_cfg)
        for delta, expected in (
            (0.75, VerificationStatus.PASSED),
            (1.5, VerificationStatus.PASSED),
            (1.5001, VerificationStatus.FAILED),
        ):
            with self.subTest(check_id="OBJ-04", delta=delta):
                result_04 = make_manual_result(
                    intervals,
                    two_stage_cfg,
                    stage="curtailment",
                    stage1_objective_rm=base_cost - delta,
                )
                report_04 = verify_optimization_result(
                    result_04, intervals, two_stage_cfg
                )
                check = check_by_id(report_04, "OBJ-04")
                self.assertEqual(check.status, expected)
                self.assertEqual(check.failed_intervals, ())
                self.assertAlmostEqual(
                    check.maximum_absolute_residual or 0.0, delta, places=9
                )
                if expected == VerificationStatus.FAILED:
                    self.assertIn("scalar residual", check.diagnostic or "")
                else:
                    self.assertIsNone(check.diagnostic)

        for delta, expected in (
            (0.625, VerificationStatus.PASSED),
            (1.25, VerificationStatus.PASSED),
            (1.2501, VerificationStatus.FAILED),
        ):
            with self.subTest(check_id="OBJ-05", delta=delta):
                result_05 = make_manual_result(
                    intervals,
                    two_stage_cfg,
                    stage="curtailment",
                    stage1_objective_rm=base_cost,
                )
                altered_stage2 = replace(
                    result_05.stage2,
                    objective_value=float(result_05.stage2.objective_value) + delta,
                )
                report_05 = verify_optimization_result(
                    replace(result_05, stage2=altered_stage2),
                    intervals,
                    two_stage_cfg,
                )
                check = check_by_id(report_05, "OBJ-05")
                self.assertEqual(check.status, expected)
                self.assertEqual(check.failed_intervals, ())
                self.assertAlmostEqual(
                    check.maximum_absolute_residual or 0.0, delta, places=9
                )
                if expected == VerificationStatus.FAILED:
                    self.assertIn("scalar residual", check.diagnostic or "")
                else:
                    self.assertIsNone(check.diagnostic)

    def test_obj04_nonzero_epsilon_cost_limit_boundaries(self) -> None:
        config = config_with_test_tolerances(
            validation_residual_tolerance_kw=0.17,
            validation_residual_tolerance_kwh=0.31,
            validation_residual_tolerance_kwh_aggregate=0.63,
            validation_residual_tolerance_rm=0.5,
        )
        epsilon = 2.0
        config["optimization"]["stage2_objective_tolerance_rm"] = epsilon
        intervals = intervals_from_dataset("daily_input.csv", config)
        base_cost = _base_primary_cost(intervals, config)

        # limit = stage1_objective + epsilon = base_cost + offset.
        for offset, delta, expected in (
            (1.0, 0.0, VerificationStatus.PASSED),       # below limit
            (0.0, 0.0, VerificationStatus.PASSED),       # equal to limit
            (-0.25, 0.25, VerificationStatus.PASSED),    # above limit, within tau_RM
            (-0.5, 0.5, VerificationStatus.PASSED),      # above limit, equal to tau_RM
            (-0.5001, 0.5001, VerificationStatus.FAILED),  # above tau_RM
        ):
            with self.subTest(offset=offset):
                stage1_obj = base_cost - epsilon + offset
                result = make_manual_result(
                    intervals,
                    config,
                    stage="curtailment",
                    stage1_objective_rm=stage1_obj,
                )
                report = verify_optimization_result(result, intervals, config)
                check = check_by_id(report, "OBJ-04")
                self.assertEqual(check.status, expected)
                self.assertEqual(check.unit, "RM")
                self.assertEqual(check.failed_intervals, ())
                self.assertAlmostEqual(
                    check.maximum_absolute_residual or 0.0, delta, places=9
                )
                if expected == VerificationStatus.FAILED:
                    self.assertIn("scalar residual", check.diagnostic or "")
                else:
                    self.assertIsNone(check.diagnostic)

    def test_tolerance_key_substitution_detection(self) -> None:
        intervals = intervals_from_dataset(
            "daily_input.csv", config_with_test_tolerances()
        )
        delta = 0.5

        def add_var(name: str, index: int, amount: float):
            def mutate(model: object) -> None:
                var = getattr(model, name)[index]
                var.value = (var.value or 0.0) + amount

            return mutate

        def set_var(name: str, index: int, value: float):
            def mutate(model: object) -> None:
                getattr(model, name)[index].value = value

            return mutate

        # Each configuration uses distinct values for all four keys. In the
        # first config only the intended key admits residual 0.5; in the
        # second config only the intended key rejects residual 0.5.
        cases = (
            (
                "EB-01",
                "kw",
                add_var("grid_import_kw", 1, delta),
                False,
            ),
            (
                "SOC-03",
                "kwh",
                set_var("battery_soc_kwh", 1, 135.0 + delta),
                False,
            ),
            (
                "EA-02",
                "agg",
                add_var("pv_curtailed_kw", 1, delta),
                True,
            ),
            (
                "OBJ-03",
                "rm",
                None,
                True,
            ),
        )
        for check_id, intended_key, mutate, scalar in cases:
            with self.subTest(check_id=check_id):
                if intended_key == "kw":
                    pass_keys = dict(kw=1.0, kwh=0.2, agg=0.3, rm=0.4)
                    fail_keys = dict(kw=0.1, kwh=1.0, agg=1.5, rm=2.0)
                elif intended_key == "kwh":
                    pass_keys = dict(kw=0.2, kwh=1.0, agg=0.3, rm=0.4)
                    fail_keys = dict(kw=1.0, kwh=0.1, agg=1.5, rm=2.0)
                elif intended_key == "agg":
                    pass_keys = dict(kw=0.2, kwh=0.3, agg=1.0, rm=0.4)
                    fail_keys = dict(kw=1.0, kwh=1.5, agg=0.1, rm=2.0)
                else:
                    pass_keys = dict(kw=0.2, kwh=0.3, agg=0.4, rm=1.0)
                    fail_keys = dict(kw=1.0, kwh=1.5, agg=2.0, rm=0.1)

                for keys, expected in (
                    (pass_keys, VerificationStatus.PASSED),
                    (fail_keys, VerificationStatus.FAILED),
                ):
                    cfg = config_with_test_tolerances(
                        validation_residual_tolerance_kw=keys["kw"],
                        validation_residual_tolerance_kwh=keys["kwh"],
                        validation_residual_tolerance_kwh_aggregate=keys["agg"],
                        validation_residual_tolerance_rm=keys["rm"],
                    )
                    if check_id == "OBJ-03":
                        result = make_manual_result(intervals, cfg)
                        altered = replace(
                            result,
                            stage1=replace(
                                result.stage1,
                                objective_value=float(result.stage1.objective_value)
                                + delta,
                            ),
                        )
                        report = verify_optimization_result(altered, intervals, cfg)
                    else:
                        assert mutate is not None
                        report = self._verify_mutated(
                            config=cfg, intervals=intervals, mutate=mutate
                        )
                    check = check_by_id(report, check_id)
                    self.assertEqual(check.status, expected)
                    self.assertAlmostEqual(
                        check.maximum_absolute_residual or 0.0, delta, places=9
                    )
                    if expected == VerificationStatus.FAILED:
                        if scalar:
                            self.assertEqual(check.failed_intervals, ())
                            self.assertIn("scalar residual", check.diagnostic or "")
                        else:
                            self.assertIn(1, check.failed_intervals)
                    else:
                        self.assertEqual(check.failed_intervals, ())

        # OBJ-05 must read tau_kWh,aggregate, not kW/state/RM/epsilon.
        two_stage_cases = (
            (dict(kw=0.2, kwh=0.3, agg=1.0, rm=2.0), VerificationStatus.PASSED),
            (dict(kw=1.0, kwh=1.5, agg=0.1, rm=2.0), VerificationStatus.FAILED),
        )
        for keys, expected in two_stage_cases:
            with self.subTest(check_id="OBJ-05", expected=expected.value):
                cfg = config_with_test_tolerances(
                    validation_residual_tolerance_kw=keys["kw"],
                    validation_residual_tolerance_kwh=keys["kwh"],
                    validation_residual_tolerance_kwh_aggregate=keys["agg"],
                    validation_residual_tolerance_rm=keys["rm"],
                )
                cfg["optimization"]["stage2_objective_tolerance_rm"] = 3.0
                base_cost = _base_primary_cost(intervals, cfg)
                result = make_manual_result(
                    intervals,
                    cfg,
                    stage="curtailment",
                    stage1_objective_rm=base_cost,
                )
                altered = replace(
                    result,
                    stage2=replace(
                        result.stage2,
                        objective_value=float(result.stage2.objective_value) + delta,
                    ),
                )
                report = verify_optimization_result(altered, intervals, cfg)
                check = check_by_id(report, "OBJ-05")
                self.assertEqual(check.status, expected)
                self.assertEqual(check.failed_intervals, ())
                self.assertAlmostEqual(
                    check.maximum_absolute_residual or 0.0, delta, places=9
                )
                if expected == VerificationStatus.FAILED:
                    self.assertIn("scalar residual", check.diagnostic or "")
                else:
                    self.assertIsNone(check.diagnostic)

    def test_eb02_na_and_failure(self) -> None:
        config = config_with_test_tolerances(validation_residual_tolerance_kw=0.5)
        intervals = intervals_from_dataset("daily_input.csv", config)
        report = self._verify_mutated(config=config, intervals=intervals)
        self.assertEqual(check_by_id(report, "EB-02").status, VerificationStatus.PASSED)

        def add_grid(model: object) -> None:
            model.grid_import_kw[1].value = (model.grid_import_kw[1].value or 0.0) + 1.0

        def add_charge(model: object) -> None:
            model.battery_charge_kw[1].value = (
                model.battery_charge_kw[1].value or 0.0
            ) + 1.0

        report_fail = self._verify_mutated(
            config=config, intervals=intervals, mutate=add_grid
        )
        self.assertEqual(
            check_by_id(report_fail, "EB-02").status, VerificationStatus.FAILED
        )
        report_na = self._verify_mutated(
            config=config, intervals=intervals, mutate=add_charge
        )
        self.assertEqual(
            check_by_id(report_na, "SC-01").status, VerificationStatus.FAILED
        )
        self.assertEqual(
            check_by_id(report_na, "EB-02").status, VerificationStatus.NOT_APPLICABLE
        )

    def test_sc02_no_surplus_not_applicable_and_surplus_pass(self) -> None:
        config = config_with_test_tolerances()
        daily = intervals_from_dataset("daily_input.csv", config)
        report_daily = self._verify_mutated(config=config, intervals=daily)
        self.assertEqual(
            check_by_id(report_daily, "SC-02").status,
            VerificationStatus.NOT_APPLICABLE,
        )
        surplus = intervals_from_dataset("scenario_solar_surplus.csv", config)
        report_surplus = self._verify_mutated(config=config, intervals=surplus)
        self.assertEqual(
            check_by_id(report_surplus, "SC-02").status, VerificationStatus.PASSED
        )

    def test_soc01_configuration_failure_rejected(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = make_manual_result(intervals, config)
        for initial_soc in (10.0, 140.0):
            with self.subTest(initial_soc=initial_soc):
                bad = copy.deepcopy(config)
                bad["battery"]["initial_soc_kwh"] = initial_soc
                with self.assertRaises(ValidationError):
                    verify_optimization_result(result, intervals, bad)

    def test_wf06_wf07_missing_and_nonfinite_metadata(self) -> None:
        config = config_with_test_tolerances()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = make_manual_result(intervals, config, stage="curtailment")

        cases = [
            ("stage1_none", replace(result, stage1=None), VerificationStatus.FAILED),
            ("stage2_none", replace(result, stage2=None), VerificationStatus.FAILED),
            (
                "stage1_objective_nan",
                replace(
                    result,
                    stage1=replace(result.stage1, objective_value=float("nan")),
                ),
                VerificationStatus.PASSED,
            ),
            (
                "stage1_objective_inf",
                replace(
                    result,
                    stage1=replace(result.stage1, objective_value=float("inf")),
                ),
                VerificationStatus.PASSED,
            ),
            (
                "stage2_objective_nan",
                replace(
                    result,
                    stage2=replace(result.stage2, objective_value=float("nan")),
                ),
                VerificationStatus.PASSED,
            ),
            (
                "stage2_objective_none",
                replace(result, stage2=replace(result.stage2, objective_value=None)),
                VerificationStatus.PASSED,
            ),
        ]
        for label, altered, expected_wf06 in cases:
            with self.subTest(case=label):
                report = verify_optimization_result(altered, intervals, config)
                self.assertEqual(
                    report.verification_status, VerificationStatus.FAILED
                )
                self.assertEqual(
                    check_by_id(report, "WF-06").status,
                    expected_wf06,
                )
                self.assertEqual(
                    check_by_id(report, "WF-07").status,
                    VerificationStatus.FAILED,
                )

    def test_stage2_positive_and_negative_infinity_objective_metadata(self) -> None:
        config = config_with_test_tolerances()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = make_manual_result(intervals, config, stage="curtailment")
        for label, value in (
            ("positive_infinity", float("inf")),
            ("negative_infinity", float("-inf")),
        ):
            with self.subTest(case=label):
                altered = replace(
                    result,
                    stage2=replace(result.stage2, objective_value=value),
                )
                report = verify_optimization_result(altered, intervals, config)
                self.assertEqual(
                    report.verification_status, VerificationStatus.FAILED
                )
                self.assertEqual(
                    check_by_id(report, "WF-06").status,
                    VerificationStatus.PASSED,
                )
                wf07 = check_by_id(report, "WF-07")
                self.assertEqual(wf07.status, VerificationStatus.FAILED)
                self.assertIn("finite", wf07.diagnostic or "")
                obj05 = check_by_id(report, "OBJ-05")
                self.assertEqual(obj05.status, VerificationStatus.NOT_RUN)
                self.assertIn(
                    "stage2 objective metadata missing/invalid",
                    obj05.diagnostic or "",
                )

    def test_wf05_runtime_trace_guard_detects_builder_call(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        observed: list[str] = []
        with _CallTraceGuard(observed):
            build_optimization_model(intervals, config)
        self.assertTrue(
            any(
                "optimization.optimization_model.build_optimization_model" in call
                for call in observed
            )
        )

    def test_wf05_guard_detects_monitored_project_and_highs_entry_points(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)

        model_for_stage = build_optimization_model(
            intervals, config, stage="primary"
        )
        observed_stage: list[str] = []
        with _CallTraceGuard(observed_stage):
            stage_result = solve_stage(model_for_stage, config, stage="primary")
        self.assertTrue(stage_result.accepted)
        self.assertIn("optimization.solver.solve_stage", observed_stage)
        self.assertIn(
            "pyomo.contrib.solver.common.persistent.solve", observed_stage
        )
        self.assertIn(
            "pyomo.contrib.solver.solvers.highs._solve", observed_stage
        )

        model_for_highs = build_optimization_model(
            intervals, config, stage="primary"
        )
        observed_highs: list[str] = []
        with _CallTraceGuard(observed_highs):
            highs_result = Highs().solve(model_for_highs)
        self.assertIsNotNone(highs_result.termination_condition)
        self.assertIn(
            "pyomo.contrib.solver.common.persistent.solve", observed_highs
        )
        self.assertIn(
            "pyomo.contrib.solver.solvers.highs._solve", observed_highs
        )

        observed_workflow: list[str] = []
        with _CallTraceGuard(observed_workflow):
            workflow_result = solve_optimization(intervals, config)
        self.assertTrue(workflow_result.valid_dispatch_available)
        self.assertIn(
            "optimization.solver.solve_optimization", observed_workflow
        )
        self.assertIn("optimization.solver.solve_stage", observed_workflow)
        self.assertIn(
            "optimization.optimization_model.build_optimization_model",
            observed_workflow,
        )
        self.assertIn(
            "pyomo.contrib.solver.common.persistent.solve", observed_workflow
        )
        self.assertIn(
            "pyomo.contrib.solver.solvers.highs._solve", observed_workflow
        )

    def test_wf05_verification_reports_failed_when_monitored_call_occurs(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = make_manual_result(intervals, config)
        processed = extract_processed(result, intervals, config, "wf05failref")
        real_impl = model_verification_module._verify_optimization_result_impl

        def impl_with_unexpected_builder_call(*args: object, **kwargs: object):
            build_optimization_model(intervals, config)
            return real_impl(*args, **kwargs)

        with patch.object(
            model_verification_module,
            "_verify_optimization_result_impl",
            side_effect=impl_with_unexpected_builder_call,
        ):
            report = verify_optimization_result(
                result, intervals, config, processed_results=processed
            )
        check = check_by_id(report, "WF-05")
        self.assertEqual(check.status, VerificationStatus.FAILED)
        self.assertEqual(report.verification_status, VerificationStatus.FAILED)
        self.assertIn("WF-05", report.failed_constraints)
        self.assertIn(
            "optimization.optimization_model.build_optimization_model",
            check.diagnostic or "",
        )

    def test_wf05_profile_hook_restoration_and_nested_guards(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        prior_profile = sys.getprofile()
        previous_events: list[str] = []

        def previous_hook(frame: object, event: str, arg: object) -> None:
            previous_events.append(event)

        sys.setprofile(previous_hook)
        try:
            outer_observed: list[str] = []
            inner_observed: list[str] = []
            outer_guard = _CallTraceGuard(outer_observed)
            inner_guard = _CallTraceGuard(inner_observed)
            with outer_guard:
                self.assertIs(sys.getprofile(), outer_guard._profile_callback)
                with inner_guard:
                    self.assertIs(
                        sys.getprofile(), inner_guard._profile_callback
                    )
                    build_optimization_model(intervals, config)
                self.assertIs(sys.getprofile(), outer_guard._profile_callback)
            self.assertIs(sys.getprofile(), previous_hook)
            self.assertTrue(previous_events)
            self.assertIn(
                "optimization.optimization_model.build_optimization_model",
                outer_observed,
            )
            self.assertIn(
                "optimization.optimization_model.build_optimization_model",
                inner_observed,
            )

            repeated_observed: list[str] = []
            repeated_guard = _CallTraceGuard(repeated_observed)
            with repeated_guard:
                with repeated_guard:
                    build_optimization_model(intervals, config)
                self.assertIs(
                    sys.getprofile(), repeated_guard._profile_callback
                )
            self.assertIs(sys.getprofile(), previous_hook)
            self.assertIn(
                "optimization.optimization_model.build_optimization_model",
                repeated_observed,
            )

            build_optimization_model(intervals, config)
            self.assertIs(sys.getprofile(), previous_hook)
        finally:
            sys.setprofile(prior_profile)

    def test_wf05_profile_hook_restoration_after_exception(self) -> None:
        prior_profile = sys.getprofile()
        previous_events: list[str] = []

        def previous_hook(frame: object, event: str, arg: object) -> None:
            previous_events.append(event)

        sys.setprofile(previous_hook)
        try:
            observed: list[str] = []
            with self.assertRaises(RuntimeError):
                with _CallTraceGuard(observed):
                    raise RuntimeError("forced verification failure")
            self.assertIs(sys.getprofile(), previous_hook)
            self.assertTrue(previous_events)

            sys.setprofile(None)
            with self.assertRaises(RuntimeError):
                with _CallTraceGuard(observed):
                    raise RuntimeError("forced verification failure without prior hook")
            self.assertIsNone(sys.getprofile())
        finally:
            sys.setprofile(prior_profile)

    def test_wf05_unrelated_profile_events_do_not_false_fail(self) -> None:
        prior_profile = sys.getprofile()
        previous_events: list[str] = []

        def previous_hook(frame: object, event: str, arg: object) -> None:
            previous_events.append(event)

        sys.setprofile(previous_hook)
        try:
            observed: list[str] = []
            with _CallTraceGuard(observed):
                total = sum(index * index for index in range(10))

                def unrelated_helper() -> int:
                    return total + 1

                self.assertEqual(unrelated_helper(), 286)
            self.assertEqual(observed, [])
            self.assertTrue(previous_events)
            self.assertIs(sys.getprofile(), previous_hook)
        finally:
            sys.setprofile(prior_profile)

    def test_malformed_processed_results_structured_failures(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_processed(result, intervals, config, "malformedref")

        with self.subTest(case="summary_none"):
            bad = replace(processed, summary=None)
            report = verify_optimization_result(
                result, intervals, config, processed_results=bad
            )
            self.assertEqual(report.verification_status, VerificationStatus.FAILED)
            for check_id in ("OBJ-01", "OBJ-02", "OBJ-03", "OBJ-06", "EA-01", "EA-05"):
                self.assertNotEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.PASSED,
                    msg=check_id,
                )

        with self.subTest(case="cost_rm_none"):
            summary = copy.deepcopy(processed.summary)
            summary["cost_rm"] = None
            report = verify_optimization_result(
                result,
                intervals,
                config,
                processed_results=replace(processed, summary=summary),
            )
            self.assertEqual(report.verification_status, VerificationStatus.FAILED)
            for check_id in ("OBJ-01", "OBJ-02", "OBJ-03", "OBJ-06", "EA-05"):
                self.assertNotEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.PASSED,
                    msg=check_id,
                )

        with self.subTest(case="energy_kwh_none"):
            summary = copy.deepcopy(processed.summary)
            summary["energy_kwh"] = None
            report = verify_optimization_result(
                result,
                intervals,
                config,
                processed_results=replace(processed, summary=summary),
            )
            self.assertEqual(report.verification_status, VerificationStatus.FAILED)
            self.assertEqual(
                check_by_id(report, "EA-01").status, VerificationStatus.FAILED
            )
            self.assertEqual(
                check_by_id(report, "EA-05").status, VerificationStatus.FAILED
            )

        with self.subTest(case="intervals_none"):
            bad = replace(processed, intervals=None)
            report = verify_optimization_result(
                result, intervals, config, processed_results=bad
            )
            self.assertEqual(report.verification_status, VerificationStatus.FAILED)
            self.assertEqual(
                check_by_id(report, "OBJ-01").status, VerificationStatus.FAILED
            )
            self.assertEqual(
                check_by_id(report, "EA-05").status, VerificationStatus.FAILED
            )

        with self.subTest(case="malformed_interval_row"):
            bad = replace(processed, intervals=(object(),) + processed.intervals[1:])
            report = verify_optimization_result(
                result, intervals, config, processed_results=bad
            )
            self.assertNotEqual(report.verification_status, VerificationStatus.PASSED)
            self.assertEqual(
                check_by_id(report, "OBJ-01").status, VerificationStatus.FAILED
            )
            self.assertIn(
                "Malformed interval reference row",
                check_by_id(report, "OBJ-01").diagnostic or "",
            )
            self.assertEqual(
                check_by_id(report, "EA-05").status, VerificationStatus.FAILED
            )

        with self.subTest(case="EA05_structural_no_mixed_numeric_residual"):
            report = verify_optimization_result(
                result, intervals, config, processed_results=processed
            )
            ea05 = check_by_id(report, "EA-05")
            self.assertEqual(ea05.status, VerificationStatus.PASSED)
            self.assertEqual(ea05.unit, "status")
            self.assertIsNone(ea05.residuals)
            self.assertIsNone(ea05.maximum_absolute_residual)

        with self.subTest(case="scalar_and_aggregate_diagnostics"):
            bad_stage = replace(
                result.stage1,
                objective_value=float(result.stage1.objective_value) + 1.0,
            )
            report_scalar = verify_optimization_result(
                replace(result, stage1=bad_stage), intervals, config
            )
            obj03 = check_by_id(report_scalar, "OBJ-03")
            self.assertEqual(obj03.status, VerificationStatus.FAILED)
            self.assertEqual(obj03.failed_intervals, ())
            self.assertIn("scalar residual", obj03.diagnostic or "")

            def mutate_curtailed(model: object) -> None:
                model.pv_curtailed_kw[1].value = (
                    model.pv_curtailed_kw[1].value or 0.0
                ) + 1.0

            report_agg = self._verify_mutated(
                config=config, intervals=intervals, mutate=mutate_curtailed
            )
            ea02 = check_by_id(report_agg, "EA-02")
            self.assertEqual(ea02.status, VerificationStatus.FAILED)
            self.assertEqual(ea02.failed_intervals, ())
            self.assertIn("scalar residual", ea02.diagnostic or "")

    def test_ea05_rejects_boolean_and_string_numeric_fields(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_processed(result, intervals, config, "ea05types")

        zero_curt_index = next(
            index
            for index, row in enumerate(processed.intervals)
            if row.pv_curtailed_kw == 0.0
        )
        for label, bad_value, expected_fragment in (
            ("bool_false", False, "invalid type"),
            ("numeric_string", "0.0", "invalid type"),
            ("none", None, "missing"),
        ):
            with self.subTest(field="pv_curtailed_kw", case=label):
                changed = replace(
                    processed.intervals[zero_curt_index],
                    pv_curtailed_kw=bad_value,
                )
                bad_processed = replace(
                    processed,
                    intervals=(
                        processed.intervals[:zero_curt_index]
                        + (changed,)
                        + processed.intervals[zero_curt_index + 1 :]
                    ),
                )
                report = verify_optimization_result(
                    result, intervals, config, processed_results=bad_processed
                )
                check = check_by_id(report, "EA-05")
                self.assertEqual(check.status, VerificationStatus.FAILED)
                self.assertIn(expected_fragment, check.diagnostic or "")
                self.assertEqual(check.unit, "status")
                self.assertIsNone(check.residuals)
                self.assertIsNone(check.maximum_absolute_residual)

        for label, bad_value in (
            ("soc_bool", False),
            ("soc_numeric_string", "75.0"),
        ):
            with self.subTest(field="battery_soc_kwh", case=label):
                changed = replace(
                    processed.intervals[0], battery_soc_kwh=bad_value
                )
                bad_processed = replace(
                    processed,
                    intervals=(changed,) + processed.intervals[1:],
                )
                report = verify_optimization_result(
                    result, intervals, config, processed_results=bad_processed
                )
                check = check_by_id(report, "EA-05")
                self.assertEqual(check.status, VerificationStatus.FAILED)
                self.assertIn("invalid type", check.diagnostic or "")

    def test_ea05_rejects_nonfinite_and_negative_numeric_fields(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_processed(result, intervals, config, "ea05nonfinite")

        # Interval numeric field cases.
        for label, value, fragment in (
            ("nan", float("nan"), "invalid/non-finite"),
            ("positive_inf", float("inf"), "invalid/non-finite"),
            ("negative_inf", float("-inf"), "invalid/non-finite"),
            ("negative", -0.25, "negative"),
        ):
            with self.subTest(scope="interval", case=label):
                changed = replace(
                    processed.intervals[0], pv_curtailed_kw=value
                )
                bad_processed = replace(
                    processed,
                    intervals=(changed,) + processed.intervals[1:],
                )
                report = verify_optimization_result(
                    result,
                    intervals,
                    config,
                    processed_results=bad_processed,
                )
                check = check_by_id(report, "EA-05")
                self.assertEqual(check.status, VerificationStatus.FAILED)
                self.assertIn(fragment, check.diagnostic or "")

        # Summary energy, cost and SOC numeric fields.
        for scope, mutate_summary, fragment in (
            (
                "energy_nan",
                lambda s: s["energy_kwh"].__setitem__(
                    "building_load", float("nan")
                ),
                "invalid/non-finite",
            ),
            (
                "energy_positive_inf",
                lambda s: s["energy_kwh"].__setitem__(
                    "building_load", float("inf")
                ),
                "invalid/non-finite",
            ),
            (
                "energy_negative_inf",
                lambda s: s["energy_kwh"].__setitem__(
                    "building_load", float("-inf")
                ),
                "invalid/non-finite",
            ),
            (
                "energy_negative",
                lambda s: s["energy_kwh"].__setitem__("building_load", -1.0),
                "negative",
            ),
            (
                "cost_nan",
                lambda s: s["cost_rm"].__setitem__(
                    "total_operating", float("nan")
                ),
                "invalid/non-finite",
            ),
            (
                "cost_positive_inf",
                lambda s: s["cost_rm"].__setitem__(
                    "total_operating", float("inf")
                ),
                "invalid/non-finite",
            ),
            (
                "cost_negative_inf",
                lambda s: s["cost_rm"].__setitem__(
                    "total_operating", float("-inf")
                ),
                "invalid/non-finite",
            ),
            (
                "cost_negative",
                lambda s: s["cost_rm"].__setitem__("total_operating", -1.0),
                "negative",
            ),
            (
                "soc_nan",
                lambda s: s["soc"].__setitem__("final_kwh", float("nan")),
                "invalid/non-finite",
            ),
            (
                "soc_positive_inf",
                lambda s: s["soc"].__setitem__("final_kwh", float("inf")),
                "invalid/non-finite",
            ),
            (
                "soc_negative_inf",
                lambda s: s["soc"].__setitem__("final_kwh", float("-inf")),
                "invalid/non-finite",
            ),
            (
                "soc_negative",
                lambda s: s["soc"].__setitem__("final_kwh", -1.0),
                "negative",
            ),
        ):
            with self.subTest(scope=scope):
                summary = copy.deepcopy(processed.summary)
                mutate_summary(summary)
                report = verify_optimization_result(
                    result,
                    intervals,
                    config,
                    processed_results=replace(processed, summary=summary),
                )
                check = check_by_id(report, "EA-05")
                self.assertEqual(check.status, VerificationStatus.FAILED)
                self.assertIn(fragment, check.diagnostic or "")

        # Boolean and numeric-string rejection in summary fields too.
        for scope, mutate_summary in (
            (
                "energy_bool",
                lambda s: s["energy_kwh"].__setitem__("building_load", False),
            ),
            (
                "energy_numeric_string",
                lambda s: s["energy_kwh"].__setitem__("building_load", "1.0"),
            ),
            (
                "cost_bool",
                lambda s: s["cost_rm"].__setitem__("total_operating", False),
            ),
            (
                "cost_numeric_string",
                lambda s: s["cost_rm"].__setitem__("total_operating", "1.0"),
            ),
            (
                "soc_bool",
                lambda s: s["soc"].__setitem__("final_kwh", False),
            ),
            (
                "soc_numeric_string",
                lambda s: s["soc"].__setitem__("final_kwh", "75.0"),
            ),
        ):
            with self.subTest(scope=scope):
                summary = copy.deepcopy(processed.summary)
                mutate_summary(summary)
                report = verify_optimization_result(
                    result,
                    intervals,
                    config,
                    processed_results=replace(processed, summary=summary),
                )
                check = check_by_id(report, "EA-05")
                self.assertEqual(check.status, VerificationStatus.FAILED)
                self.assertIn("invalid type", check.diagnostic or "")

    def test_ea05_reconciles_required_processed_field_coverage(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_processed(result, intervals, config, "ea05fields")

        with self.subTest(case="pv_energy_utilized_missing"):
            summary = copy.deepcopy(processed.summary)
            del summary["energy_kwh"]["pv_energy_utilized"]
            report = verify_optimization_result(
                result,
                intervals,
                config,
                processed_results=replace(processed, summary=summary),
            )
            check = check_by_id(report, "EA-05")
            self.assertEqual(check.status, VerificationStatus.FAILED)
            self.assertIn("pv_energy_utilized", check.diagnostic or "")

        with self.subTest(case="summary_total_operating_mismatch"):
            summary = copy.deepcopy(processed.summary)
            summary["cost_rm"]["total_operating"] += 1.0
            report = verify_optimization_result(
                result,
                intervals,
                config,
                processed_results=replace(processed, summary=summary),
            )
            check = check_by_id(report, "EA-05")
            self.assertEqual(check.status, VerificationStatus.FAILED)
            self.assertIn("cost_rm.total_operating", check.diagnostic or "")

        with self.subTest(case="summary_soc_final_mismatch"):
            summary = copy.deepcopy(processed.summary)
            summary["soc"]["final_kwh"] += 1.0
            report = verify_optimization_result(
                result,
                intervals,
                config,
                processed_results=replace(processed, summary=summary),
            )
            check = check_by_id(report, "EA-05")
            self.assertEqual(check.status, VerificationStatus.FAILED)
            self.assertIn("soc.final_kwh", check.diagnostic or "")

        with self.subTest(case="summary_soc_missing"):
            summary = copy.deepcopy(processed.summary)
            del summary["soc"]
            report = verify_optimization_result(
                result,
                intervals,
                config,
                processed_results=replace(processed, summary=summary),
            )
            check = check_by_id(report, "EA-05")
            self.assertEqual(check.status, VerificationStatus.FAILED)
            self.assertIn("summary soc", check.diagnostic or "")

        with self.subTest(case="disabled_summary_soc_not_null"):
            disabled_cfg = disabled_battery_config(config_with_test_tolerances())
            disabled_intervals = intervals_from_dataset(
                "scenario_battery_disabled.csv", disabled_cfg
            )
            disabled_result = solve_optimization(
                disabled_intervals, disabled_cfg
            )
            disabled_processed = extract_processed(
                disabled_result,
                disabled_intervals,
                disabled_cfg,
                "ea05disabledsoc",
            )
            summary = copy.deepcopy(disabled_processed.summary)
            summary["soc"]["final_kwh"] = 0.0
            report = verify_optimization_result(
                disabled_result,
                disabled_intervals,
                disabled_cfg,
                processed_results=replace(
                    disabled_processed, summary=summary
                ),
            )
            check = check_by_id(report, "EA-05")
            self.assertEqual(check.status, VerificationStatus.FAILED)
            self.assertIn("must be null", check.diagnostic or "")

    def test_obj01_obj02_malformed_missing_invalid_and_tolerance_semantics(self) -> None:
        config = config_with_test_tolerances(validation_residual_tolerance_rm=0.5)
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_processed(result, intervals, config, "objrowsem")

        # Present but malformed interval rows -> FAILED (invalid precedence).
        for label, bad_row in (
            ("object", object()),
            ("non_mapping_tuple", ("not", "a", "row")),
        ):
            with self.subTest(case=label):
                bad_processed = replace(
                    processed,
                    intervals=(bad_row,) + processed.intervals[1:],
                )
                report = verify_optimization_result(
                    result, intervals, config, processed_results=bad_processed
                )
                for check_id in ("OBJ-01", "OBJ-02"):
                    check = check_by_id(report, check_id)
                    self.assertEqual(check.status, VerificationStatus.FAILED)
                    self.assertIn(
                        "Malformed interval reference row",
                        check.diagnostic or "",
                    )

        # Genuinely unavailable required fields -> NOT_RUN.
        with self.subTest(case="missing_required_interval_field"):
            changed = replace(processed.intervals[0], grid_cost_rm=None)
            bad_processed = replace(
                processed,
                intervals=(changed,) + processed.intervals[1:],
            )
            report = verify_optimization_result(
                result, intervals, config, processed_results=bad_processed
            )
            check = check_by_id(report, "OBJ-01")
            self.assertEqual(check.status, VerificationStatus.NOT_RUN)
            self.assertIsNone(check.residuals)
            self.assertIn("Missing independent reference field", check.diagnostic or "")

        with self.subTest(case="missing_required_summary_field"):
            summary = copy.deepcopy(processed.summary)
            summary["cost_rm"].pop("grid_import")
            report = verify_optimization_result(
                result,
                intervals,
                config,
                processed_results=replace(processed, summary=summary),
            )
            check = check_by_id(report, "OBJ-01")
            self.assertEqual(check.status, VerificationStatus.NOT_RUN)
            self.assertIsNone(check.residuals)

        # Present but invalid reference field types -> FAILED.
        for label, bad_value in (("string", "not-a-number"), ("boolean", True)):
            with self.subTest(case=f"invalid_value_{label}"):
                changed = replace(
                    processed.intervals[0], grid_cost_rm=bad_value
                )
                bad_processed = replace(
                    processed,
                    intervals=(changed,) + processed.intervals[1:],
                )
                report = verify_optimization_result(
                    result,
                    intervals,
                    config,
                    processed_results=bad_processed,
                )
                check = check_by_id(report, "OBJ-01")
                self.assertEqual(check.status, VerificationStatus.FAILED)
                self.assertIn(
                    "Invalid/non-finite reference field",
                    check.diagnostic or "",
                )

        # Mixed missing and invalid reference data -> FAILED.
        with self.subTest(case="mixed_missing_and_invalid"):
            summary = copy.deepcopy(processed.summary)
            summary["cost_rm"].pop("grid_import")
            changed = replace(
                processed.intervals[0], grid_cost_rm=float("nan")
            )
            bad_processed = replace(
                processed,
                intervals=(changed,) + processed.intervals[1:],
                summary=summary,
            )
            report = verify_optimization_result(
                result, intervals, config, processed_results=bad_processed
            )
            check = check_by_id(report, "OBJ-01")
            self.assertEqual(check.status, VerificationStatus.FAILED)
            self.assertIn(
                "Invalid/non-finite reference field", check.diagnostic or ""
            )

        # Missing RM tolerance with otherwise valid references -> NOT_RUN.
        with self.subTest(case="missing_rm_tolerance_valid_reference"):
            no_rm = copy.deepcopy(config)
            no_rm["optimization"]["validation_residual_tolerance_rm"] = None
            report = verify_optimization_result(
                result, intervals, no_rm, processed_results=processed
            )
            for check_id in ("OBJ-01", "OBJ-02"):
                check = check_by_id(report, check_id)
                self.assertEqual(check.status, VerificationStatus.NOT_RUN)
                self.assertIsNone(check.residuals)
                self.assertIsNone(check.maximum_absolute_residual)
            self.assertEqual(
                report.verification_status, VerificationStatus.NOT_RUN
            )

    def test_obj01_obj02_reference_boundaries_and_missing_reference_fields(self) -> None:
        config = config_with_test_tolerances(validation_residual_tolerance_rm=0.5)
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_processed(result, intervals, config, "objref")

        def with_cost_delta(component: str, delta: float):
            summary = copy.deepcopy(processed.summary)
            first = processed.intervals[0]
            if component == "grid":
                changed = replace(
                    first, grid_cost_rm=first.grid_cost_rm + delta
                )
                summary["cost_rm"]["grid_import"] += delta
            else:
                changed = replace(
                    first,
                    battery_degradation_cost_rm=(
                        first.battery_degradation_cost_rm + delta
                    ),
                )
                summary["cost_rm"]["battery_degradation"] += delta
            return replace(
                processed,
                intervals=(changed,) + processed.intervals[1:],
                summary=summary,
            )

        # Matching independent references pass for both components.
        report = verify_optimization_result(
            result, intervals, config, processed_results=processed
        )
        self.assertEqual(check_by_id(report, "OBJ-01").status, VerificationStatus.PASSED)
        self.assertEqual(check_by_id(report, "OBJ-02").status, VerificationStatus.PASSED)
        self.assertGreaterEqual(
            check_by_id(report, "OBJ-01").maximum_absolute_residual or 0.0, 0.0
        )

        # Below, equal and above RM tolerance.
        for component, check_id in (("grid", "OBJ-01"), ("degradation", "OBJ-02")):
            for delta, expected in (
                (0.25, VerificationStatus.PASSED),
                (0.5, VerificationStatus.PASSED),
                (0.5001, VerificationStatus.FAILED),
            ):
                with self.subTest(component=component, delta=delta):
                    reference = with_cost_delta(component, delta)
                    report_delta = verify_optimization_result(
                        result, intervals, config, processed_results=reference
                    )
                    check = check_by_id(report_delta, check_id)
                    self.assertEqual(check.status, expected)
                    self.assertIsNotNone(check.residuals)
                    self.assertTrue(
                        any(
                            abs(value - delta) < 1e-9
                            for value in (check.residuals or ())
                            if value is not None
                        )
                    )

        # Missing reference fields are NOT_RUN, not PASSED/zero residuals.
        missing_cases = [
            (
                "OBJ-01",
                replace(
                    processed,
                    intervals=(replace(processed.intervals[0], grid_cost_rm=None),)
                    + processed.intervals[1:],
                ),
            ),
            (
                "OBJ-02",
                replace(
                    processed,
                    intervals=(
                        replace(
                            processed.intervals[0],
                            battery_degradation_cost_rm=None,
                        ),
                    )
                    + processed.intervals[1:],
                ),
            ),
        ]
        for check_id, reference in missing_cases:
            with self.subTest(check_id=check_id, case="interval_null"):
                report_missing = verify_optimization_result(
                    result, intervals, config, processed_results=reference
                )
                check = check_by_id(report_missing, check_id)
                self.assertEqual(check.status, VerificationStatus.NOT_RUN)
                self.assertIsNone(check.residuals)
                self.assertNotEqual(report_missing.verification_status, VerificationStatus.PASSED)

        for component, check_id, summary_key in (
            ("grid", "OBJ-01", "grid_import"),
            ("degradation", "OBJ-02", "battery_degradation"),
        ):
            with self.subTest(check_id=check_id, case="summary_field_missing"):
                summary = copy.deepcopy(processed.summary)
                summary["cost_rm"].pop(summary_key)
                report_missing = verify_optimization_result(
                    result,
                    intervals,
                    config,
                    processed_results=replace(processed, summary=summary),
                )
                check = check_by_id(report_missing, check_id)
                self.assertEqual(check.status, VerificationStatus.NOT_RUN)
                self.assertIsNone(check.residuals)
                self.assertEqual(
                    report_missing.verification_status,
                    VerificationStatus.NOT_RUN,
                )

        # Null/missing RM tolerance is NOT_RUN even with a valid reference.
        no_rm = copy.deepcopy(config)
        no_rm["optimization"]["validation_residual_tolerance_rm"] = None
        report_no_rm = verify_optimization_result(
            result, intervals, no_rm, processed_results=processed
        )
        for check_id in ("OBJ-01", "OBJ-02"):
            check = check_by_id(report_no_rm, check_id)
            self.assertEqual(check.status, VerificationStatus.NOT_RUN)
            self.assertIsNone(check.residuals)
        self.assertEqual(report_no_rm.verification_status, VerificationStatus.NOT_RUN)

    def test_obj01_obj02_invalid_or_nonfinite_reference_fails(self) -> None:
        config = config_with_test_tolerances(validation_residual_tolerance_rm=0.5)
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        processed = extract_processed(result, intervals, config, "objbadref")

        invalid_interval_cases = [
            ("OBJ-01", "grid_cost_rm", float("nan")),
            ("OBJ-01", "grid_cost_rm", float("inf")),
            ("OBJ-01", "grid_cost_rm", -1.0),
            ("OBJ-02", "battery_degradation_cost_rm", float("nan")),
            ("OBJ-02", "battery_degradation_cost_rm", float("inf")),
            ("OBJ-02", "battery_degradation_cost_rm", -1.0),
        ]
        for check_id, field, bad_value in invalid_interval_cases:
            with self.subTest(check_id=check_id, field=field, value=bad_value):
                changed = replace(processed.intervals[0], **{field: bad_value})
                reference = replace(
                    processed,
                    intervals=(changed,) + processed.intervals[1:],
                )
                report = verify_optimization_result(
                    result, intervals, config, processed_results=reference
                )
                check = check_by_id(report, check_id)
                self.assertEqual(check.status, VerificationStatus.FAILED)
                self.assertNotEqual(report.verification_status, VerificationStatus.PASSED)

        summary_cases = [
            ("OBJ-01", "grid_import", float("nan")),
            ("OBJ-01", "grid_import", float("inf")),
            ("OBJ-01", "grid_import", "bad"),
            ("OBJ-02", "battery_degradation", float("nan")),
            ("OBJ-02", "battery_degradation", "bad"),
        ]
        for check_id, field, bad_value in summary_cases:
            with self.subTest(check_id=check_id, field=field, value=bad_value):
                summary = copy.deepcopy(processed.summary)
                summary["cost_rm"][field] = bad_value
                report = verify_optimization_result(
                    result,
                    intervals,
                    config,
                    processed_results=replace(processed, summary=summary),
                )
                check = check_by_id(report, check_id)
                self.assertEqual(check.status, VerificationStatus.FAILED)
                self.assertNotEqual(report.verification_status, VerificationStatus.PASSED)

        # Mixed missing + invalid reference fields: FAILED takes precedence.
        mixed_summary = copy.deepcopy(processed.summary)
        mixed_summary["cost_rm"].pop("grid_import")
        mixed_changed = replace(
            processed.intervals[0], grid_cost_rm=float("nan")
        )
        mixed_reference = replace(
            processed,
            intervals=(mixed_changed,) + processed.intervals[1:],
            summary=mixed_summary,
        )
        report_mixed = verify_optimization_result(
            result, intervals, config, processed_results=mixed_reference
        )
        self.assertEqual(
            check_by_id(report_mixed, "OBJ-01").status,
            VerificationStatus.FAILED,
        )

        # Malformed interval count must not pass.
        short = replace(processed, intervals=processed.intervals[:-1])
        report_short = verify_optimization_result(
            result, intervals, config, processed_results=short
        )
        for check_id in ("OBJ-01", "OBJ-02"):
            self.assertEqual(
                check_by_id(report_short, check_id).status,
                VerificationStatus.FAILED,
            )
        self.assertEqual(report_short.verification_status, VerificationStatus.FAILED)

    def test_no_processed_results_never_emits_zeros_or_passed_obj01_obj02(self) -> None:
        config = config_with_test_tolerances()
        intervals = intervals_from_dataset("daily_input.csv", config)
        result = solve_optimization(intervals, config)
        report = verify_optimization_result(result, intervals, config)
        self.assertEqual(report.verification_status, VerificationStatus.NOT_RUN)
        for check_id in ("OBJ-01", "OBJ-02"):
            check = check_by_id(report, check_id)
            self.assertEqual(check.status, VerificationStatus.NOT_RUN)
            self.assertIsNone(check.residuals)
            self.assertIsNone(check.maximum_absolute_residual)
            self.assertNotEqual(check.residuals, (0.0,) * 24)
        self.assertEqual(check_by_id(report, "OBJ-03").status, VerificationStatus.PASSED)
        self.assertEqual(check_by_id(report, "EB-01").status, VerificationStatus.PASSED)

    def test_daily_aggregate_energy_mutations_fail(self) -> None:
        for check_id, mutate in (
            (
                "EA-02",
                lambda model: setattr(model.pv_curtailed_kw[1], "value", model.pv_curtailed_kw[1].value + 1.0),
            ),
            (
                "EA-03",
                lambda model: setattr(model.grid_import_kw[1], "value", model.grid_import_kw[1].value + 1.0),
            ),
            (
                "EA-04",
                lambda model: setattr(model.battery_soc_kwh[24], "value", 76.0),
            ),
        ):
            with self.subTest(check_id=check_id):
                report = self._verify_mutated(mutate=mutate)
                self.assertEqual(
                    check_by_id(report, check_id).status,
                    VerificationStatus.FAILED,
                    msg=check_id,
                )


if __name__ == "__main__":
    unittest.main()
