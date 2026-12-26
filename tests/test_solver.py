"""Tests for Phase 09 HiGHS solver integration and Stage 1/2 workflow."""

from __future__ import annotations

import copy
import datetime
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from optimization.data_loader import load_csv_dataset, load_yaml_config  # noqa: E402
from optimization.data_validator import (  # noqa: E402
    ValidatedInterval,
    validate_dataset,
)

try:
    import pyomo  # noqa: F401
    from pyomo.contrib.solver.common.base import Availability  # noqa: E402
    from pyomo.contrib.solver.common.results import (  # noqa: E402
        SolutionStatus,
        TerminationCondition,
    )
    from pyomo.contrib.solver.solvers.highs import Highs  # noqa: E402

    from optimization.optimization_model import (  # noqa: E402
        ModelBuildError,
        build_optimization_model,
    )
    from optimization.solver import (  # noqa: E402
        SOLVER_FEASIBILITY_TOLERANCE_OPTIONS,
        RunOutcome,
        SolveStatus,
        SolverConfigurationError,
        SolverUnavailableError,
        Stage2FailureKind,
        _create_highs_solver,
        _map_result_status,
        _solver_tolerance_configuration,
        check_solver_availability,
        solve_optimization,
    )

    PYO_AVAILABLE = True
except ImportError:  # pragma: no cover - exercised only in interpreters without Pyomo
    PYO_AVAILABLE = False


LOCAL_TZ = datetime.timezone(datetime.timedelta(hours=8))
START = datetime.datetime(2026, 1, 1, 0, 0, 0, tzinfo=LOCAL_TZ)


def example_config() -> dict:
    return copy.deepcopy(load_yaml_config(ROOT / "config/system_config.example.yaml"))


def daily_intervals() -> list[ValidatedInterval]:
    config = example_config()
    return validate_dataset(
        load_csv_dataset(ROOT / "data/synthetic/daily_input.csv"), config
    )


def load_intervals(
    load_kw: float = 100.0, pv_kw: float = 0.0
) -> list[ValidatedInterval]:
    return [
        ValidatedInterval(
            timestamp=START + datetime.timedelta(hours=index),
            building_load_kw=load_kw,
            pv_available_kw=pv_kw,
            grid_tariff_rm_per_kwh=0.5,
        )
        for index in range(24)
    ]


def disabled_battery_config() -> dict:
    config = example_config()
    config["battery"] = {"enabled": False}
    config["simulation"]["terminal_soc_policy"] = "cyclic"
    config["simulation"]["terminal_soc_minimum_kwh"] = None
    config["simulation"]["terminal_soc_target_kwh"] = None
    return config


@unittest.skipIf(not PYO_AVAILABLE, "Pyomo is not installed")
class SolverIntegrationTests(unittest.TestCase):
    def assertNoStage2Failure(self, result: object) -> None:
        self.assertIsNone(result.stage2_failure_kind)
        self.assertIsNone(result.stage2_failure_message)

    def assertFallbackMetadata(self, result: object) -> None:
        self.assertEqual(result.outcome, RunOutcome.STAGE1_FALLBACK)
        self.assertEqual(result.selected_stage, "primary")
        self.assertTrue(result.fallback_used)
        self.assertFalse(result.complete)
        self.assertFalse(result.two_stage_complete)
        self.assertTrue(result.valid_dispatch_available)
        self.assertIsNotNone(result.stage1)
        self.assertEqual(result.stage1.status, SolveStatus.OPTIMAL)
        self.assertTrue(result.stage1.accepted)

    def test_highs_available_and_real_solver_returns_optimal_stage1(self) -> None:
        availability = check_solver_availability("highs")
        self.assertTrue(availability.available)
        self.assertEqual(availability.version, (1, 16, 1))

        result = solve_optimization(daily_intervals(), example_config())
        self.assertEqual(result.outcome, RunOutcome.STAGE1_ONLY_STAGE2_NOT_CONFIGURED)
        self.assertTrue(result.complete)
        self.assertFalse(result.two_stage_complete)
        self.assertEqual(result.selected_stage, "primary")
        self.assertFalse(result.fallback_used)
        self.assertTrue(result.valid_dispatch_available)
        self.assertIsNone(result.stage2)
        self.assertEqual(result.stage1.status, SolveStatus.OPTIMAL)
        self.assertTrue(result.stage1.accepted)
        self.assertTrue(result.stage1.solution_loaded)
        self.assertIsNotNone(result.stage1.objective_value)
        self.assertGreaterEqual(result.stage1.runtime_seconds, 0.0)
        self.assertNoStage2Failure(result)

    def test_highs_unavailable_raises_clear_error(self) -> None:
        class UnavailableHighs:
            def available(self) -> Availability:
                return Availability.NotFound

        with patch("optimization.solver.Highs", UnavailableHighs):
            availability = check_solver_availability("highs")
            self.assertFalse(availability.available)
            self.assertIn("highspy", availability.reason or "")
            with self.assertRaises(SolverUnavailableError) as context:
                solve_optimization(daily_intervals(), example_config())
        self.assertIn("highspy", str(context.exception))

    def test_stage1_infeasible_returns_no_valid_dispatch_real_solver(self) -> None:
        config = disabled_battery_config()
        config["grid"]["maximum_import_power_kw"] = 0
        result = solve_optimization(load_intervals(load_kw=100.0, pv_kw=0.0), config)
        self.assertEqual(result.outcome, RunOutcome.NO_VALID_DISPATCH)
        self.assertEqual(result.stage1.status, SolveStatus.INFEASIBLE)
        self.assertFalse(result.stage1.accepted)
        self.assertFalse(result.stage1.solution_loaded)
        self.assertFalse(result.complete)
        self.assertFalse(result.two_stage_complete)
        self.assertFalse(result.valid_dispatch_available)
        self.assertIsNone(result.selected_stage)
        self.assertFalse(result.fallback_used)
        self.assertIsNone(result.stage2)

    def test_stage1_non_optimal_returns_no_valid_dispatch(self) -> None:
        fake_results = SimpleNamespace(
            solution_status=SolutionStatus.feasible,
            termination_condition=TerminationCondition.maxTimeLimit,
            incumbent_objective=100.0,
            objective_bound=90.0,
            solver_log="mock time limit",
        )
        with patch.object(Highs, "solve", return_value=fake_results):
            result = solve_optimization(daily_intervals(), example_config())
        self.assertEqual(result.outcome, RunOutcome.NO_VALID_DISPATCH)
        self.assertEqual(result.stage1.status, SolveStatus.FEASIBLE_NOT_OPTIMAL)
        self.assertFalse(result.stage1.accepted)
        self.assertFalse(result.stage1.solution_loaded)
        self.assertFalse(result.complete)
        self.assertFalse(result.two_stage_complete)
        self.assertFalse(result.valid_dispatch_available)
        self.assertIsNone(result.selected_stage)
        self.assertFalse(result.fallback_used)
        self.assertIsNone(result.stage2)

    def test_stage2_not_configured_returns_stage1_only_complete(self) -> None:
        config = example_config()
        self.assertIsNone(config["optimization"]["stage2_objective_tolerance_rm"])
        result = solve_optimization(daily_intervals(), config)
        self.assertEqual(result.outcome, RunOutcome.STAGE1_ONLY_STAGE2_NOT_CONFIGURED)
        self.assertTrue(result.complete)
        self.assertFalse(result.two_stage_complete)
        self.assertEqual(result.selected_stage, "primary")
        self.assertFalse(result.fallback_used)
        self.assertTrue(result.valid_dispatch_available)
        self.assertIsNone(result.stage2)
        self.assertIn(
            "stage2_objective_tolerance_rm",
            result.stage2_skipped_reason or "",
        )
        self.assertNoStage2Failure(result)

    def test_stage2_optimal_returns_real_two_stage_result(self) -> None:
        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        result = solve_optimization(daily_intervals(), config)
        self.assertEqual(result.outcome, RunOutcome.OPTIMAL_TWO_STAGE)
        self.assertTrue(result.complete)
        self.assertTrue(result.two_stage_complete)
        self.assertEqual(result.selected_stage, "curtailment")
        self.assertFalse(result.fallback_used)
        self.assertTrue(result.valid_dispatch_available)
        self.assertIsNotNone(result.stage1)
        self.assertIsNotNone(result.stage2)
        self.assertEqual(result.stage1.status, SolveStatus.OPTIMAL)
        self.assertEqual(result.stage2.status, SolveStatus.OPTIMAL)
        self.assertTrue(result.stage2.accepted)
        self.assertTrue(result.stage2.solution_loaded)
        self.assertIsNotNone(result.stage2.objective_value)
        self.assertGreaterEqual(result.stage2.runtime_seconds, 0.0)
        self.assertNoStage2Failure(result)

    def test_stage2_model_construction_failure_returns_stage1_fallback(self) -> None:
        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        real_builder = build_optimization_model

        def fail_stage2(*args, **kwargs):
            if kwargs.get("stage") == "curtailment":
                raise ModelBuildError("forced stage 2 model construction failure")
            return real_builder(*args, **kwargs)

        with patch("optimization.solver.build_optimization_model", side_effect=fail_stage2):
            result = solve_optimization(daily_intervals(), config)

        self.assertFallbackMetadata(result)
        self.assertIsNone(result.stage2)
        self.assertEqual(result.stage2_failure_kind, Stage2FailureKind.MODEL_CONSTRUCTION)
        self.assertIn("forced stage 2", result.stage2_failure_message or "")

    def test_stage2_solver_execution_error_returns_stage1_fallback(self) -> None:
        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        original_solve = Highs.solve
        call_count = {"count": 0}

        def fail_on_stage2(self, model, **kwargs):
            call_count["count"] += 1
            if call_count["count"] == 2:
                raise RuntimeError("forced stage 2 solver execution failure")
            return original_solve(self, model, **kwargs)

        with patch.object(Highs, "solve", fail_on_stage2):
            result = solve_optimization(daily_intervals(), config)

        self.assertFallbackMetadata(result)
        self.assertIsNotNone(result.stage2)
        self.assertEqual(result.stage2.status, SolveStatus.SOLVER_ERROR)
        self.assertFalse(result.stage2.accepted)
        self.assertFalse(result.stage2.solution_loaded)
        self.assertEqual(result.stage2_failure_kind, Stage2FailureKind.SOLVER_EXECUTION)
        self.assertIn("forced stage 2", result.stage2_failure_message or "")

    def test_stage2_non_optimal_result_returns_stage1_fallback(self) -> None:
        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        fake_results = SimpleNamespace(
            solution_status=SolutionStatus.feasible,
            termination_condition=TerminationCondition.maxTimeLimit,
            incumbent_objective=12.0,
            objective_bound=10.0,
            solver_log="mock stage 2 time limit",
        )
        original_solve = Highs.solve
        call_count = {"count": 0}

        def non_optimal_on_stage2(self, model, **kwargs):
            call_count["count"] += 1
            if call_count["count"] == 2:
                return fake_results
            return original_solve(self, model, **kwargs)

        with patch.object(Highs, "solve", non_optimal_on_stage2):
            result = solve_optimization(daily_intervals(), config)

        self.assertFallbackMetadata(result)
        self.assertIsNotNone(result.stage2)
        self.assertEqual(result.stage2.status, SolveStatus.FEASIBLE_NOT_OPTIMAL)
        self.assertFalse(result.stage2.accepted)
        self.assertFalse(result.stage2.solution_loaded)
        self.assertEqual(result.stage2_failure_kind, Stage2FailureKind.NON_OPTIMAL)
        self.assertIsNotNone(result.stage2_failure_message)

    def test_stage1_fallback_preserves_metadata_for_all_failure_kinds(self) -> None:
        # Model-construction failure case is covered explicitly above; this test
        # checks the shared fallback metadata across a non-optimal Stage 2.
        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        fake_results = SimpleNamespace(
            solution_status=SolutionStatus.noSolution,
            termination_condition=TerminationCondition.maxTimeLimit,
            incumbent_objective=None,
            objective_bound=0.0,
            solver_log="mock no solution",
        )
        original_solve = Highs.solve
        call_count = {"count": 0}

        def no_solution_on_stage2(self, model, **kwargs):
            call_count["count"] += 1
            if call_count["count"] == 2:
                return fake_results
            return original_solve(self, model, **kwargs)

        with patch.object(Highs, "solve", no_solution_on_stage2):
            result = solve_optimization(daily_intervals(), config)

        self.assertFallbackMetadata(result)
        self.assertEqual(result.stage2.status, SolveStatus.NO_SOLUTION)
        self.assertEqual(result.stage2_failure_kind, Stage2FailureKind.NON_OPTIMAL)

    def test_solver_feasibility_tolerance_null_does_not_set_highs_options(self) -> None:
        config = example_config()
        self.assertIsNone(config["optimization"]["solver_feasibility_tolerance"])
        tolerance_config, options = _solver_tolerance_configuration(config)
        self.assertEqual(tolerance_config, "highs_defaults")
        self.assertEqual(options, {})
        solver = _create_highs_solver(options)
        self.assertEqual(dict(solver.config.solver_options), {})

        result = solve_optimization(daily_intervals(), config)
        self.assertTrue(result.stage1.accepted)
        self.assertEqual(result.stage1.solver_tolerance_config, "highs_defaults")
        self.assertEqual(result.stage1.applied_solver_options, ())

    def test_numeric_solver_feasibility_tolerance_maps_to_verified_highs_options(self) -> None:
        config = example_config()
        config["optimization"]["solver_feasibility_tolerance"] = 1e-6
        tolerance_config, options = _solver_tolerance_configuration(config)
        self.assertEqual(tolerance_config, "configured")
        self.assertEqual(
            options,
            {
                "primal_feasibility_tolerance": 1e-6,
                "mip_feasibility_tolerance": 1e-6,
            },
        )
        self.assertEqual(
            set(options),
            set(SOLVER_FEASIBILITY_TOLERANCE_OPTIONS),
        )
        expected = tuple(sorted(options.items()))
        result = solve_optimization(daily_intervals(), config)
        self.assertTrue(result.stage1.accepted)
        self.assertEqual(result.stage1.solver_tolerance_config, "configured")
        self.assertEqual(result.stage1.applied_solver_options, expected)

        too_small = example_config()
        too_small["optimization"]["solver_feasibility_tolerance"] = 1e-12
        with self.assertRaises(SolverConfigurationError):
            solve_optimization(daily_intervals(), too_small)

    def test_glpk_rejected_by_solver_preflight(self) -> None:
        with self.assertRaises(SolverConfigurationError):
            check_solver_availability("glpk")

    def test_status_mapping_distinguishes_required_solver_outcomes(self) -> None:
        cases = [
            (
                SolutionStatus.optimal,
                TerminationCondition.convergenceCriteriaSatisfied,
                SolveStatus.OPTIMAL,
            ),
            (
                SolutionStatus.feasible,
                TerminationCondition.maxTimeLimit,
                SolveStatus.FEASIBLE_NOT_OPTIMAL,
            ),
            (
                SolutionStatus.noSolution,
                TerminationCondition.provenInfeasible,
                SolveStatus.INFEASIBLE,
            ),
            (
                SolutionStatus.noSolution,
                TerminationCondition.unbounded,
                SolveStatus.UNBOUNDED,
            ),
            (
                SolutionStatus.noSolution,
                TerminationCondition.infeasibleOrUnbounded,
                SolveStatus.INFEASIBLE_OR_UNBOUNDED,
            ),
            (
                SolutionStatus.noSolution,
                TerminationCondition.maxTimeLimit,
                SolveStatus.NO_SOLUTION,
            ),
            (
                SolutionStatus.noSolution,
                TerminationCondition.error,
                SolveStatus.SOLVER_ERROR,
            ),
        ]
        for solution_status, termination, expected in cases:
            with self.subTest(termination=termination):
                fake = SimpleNamespace(
                    solution_status=solution_status,
                    termination_condition=termination,
                )
                self.assertEqual(_map_result_status(fake), expected)


if __name__ == "__main__":
    unittest.main()
