"""HiGHS solver integration for the V1 optimization model.

Model construction remains in ``optimization_model.py``. This module owns
solver availability checks, HiGHS execution, status classification, runtime
capture and the Stage 1 -> Stage 2 workflow.
"""

from __future__ import annotations

import math
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from typing import Any

from pyomo.contrib.solver.common.results import SolutionStatus, TerminationCondition
from pyomo.contrib.solver.solvers.highs import Highs

from optimization.data_validator import ValidatedInterval, validate_config
from optimization.optimization_model import build_optimization_model


SOLVER_NAME = "highs"
SOLVER_FEASIBILITY_TOLERANCE_OPTIONS: tuple[str, ...] = (
    "primal_feasibility_tolerance",
    "mip_feasibility_tolerance",
)
MIN_HIGHS_FEASIBILITY_TOLERANCE = 1e-10


class SolveStatus(str, Enum):
    """Classified outcome of one solver execution."""

    OPTIMAL = "optimal"
    FEASIBLE_NOT_OPTIMAL = "feasible_not_optimal"
    INFEASIBLE = "infeasible"
    UNBOUNDED = "unbounded"
    INFEASIBLE_OR_UNBOUNDED = "infeasible_or_unbounded"
    NO_SOLUTION = "no_solution"
    SOLVER_UNAVAILABLE = "solver_unavailable"
    SOLVER_ERROR = "solver_error"


class RunOutcome(str, Enum):
    """Overall workflow outcome, distinct from individual stage status."""

    OPTIMAL_TWO_STAGE = "optimal_two_stage"
    STAGE1_FALLBACK = "stage1_fallback_stage2_not_optimal"
    STAGE1_ONLY_STAGE2_NOT_CONFIGURED = "stage1_only_stage2_not_configured"
    NO_VALID_DISPATCH = "no_valid_dispatch"


class Stage2FailureKind(str, Enum):
    """Diagnostic categories for a failed/non-optimal Stage 2."""

    MODEL_CONSTRUCTION = "model_construction_failure"
    SOLVER_EXECUTION = "solver_execution_failure"
    NON_OPTIMAL = "non_optimal_stage2_result"


class SolverIntegrationError(RuntimeError):
    """Base error for solver integration failures."""


class SolverConfigurationError(SolverIntegrationError):
    """Missing, unsupported or invalid solver configuration."""


class SolverUnavailableError(SolverIntegrationError):
    """Configured solver or required backend package is unavailable."""


class SolverExecutionError(SolverIntegrationError):
    """Solver execution failed unexpectedly."""


@dataclass(frozen=True)
class SolverAvailability:
    """Availability information for a configured solver."""

    solver_name: str
    available: bool
    version: tuple[int, ...] | None
    reason: str | None = None


@dataclass(frozen=True)
class StageSolveResult:
    """Structured result of one Stage 1 or Stage 2 solve attempt."""

    stage: str
    solver_name: str
    solver_version: tuple[int, ...] | None
    status: SolveStatus
    accepted: bool
    termination_condition: str
    raw_termination_condition: str
    objective_value: float | None
    objective_bound: float | None
    runtime_seconds: float
    solution_loaded: bool
    solver_message: str | None = None
    solver_tolerance_config: str = "highs_defaults"
    applied_solver_options: tuple[tuple[str, float], ...] = ()


@dataclass(frozen=True)
class AcceptedSolution:
    """Reference to the actual accepted solved Pyomo model.

    ``model`` is an in-memory handoff for downstream extraction only; it must
    never be serialized directly into exported CSV/JSON data.
    """

    stage: str
    model: Any
    stage_result: StageSolveResult
    outcome: RunOutcome


@dataclass(frozen=True)
class OptimizationSolveResult:
    """Structured Stage 1/Stage 2 workflow result for downstream phases."""

    outcome: RunOutcome
    stage1: StageSolveResult | None
    stage2: StageSolveResult | None
    selected_stage: str | None
    fallback_used: bool
    complete: bool
    two_stage_complete: bool
    valid_dispatch_available: bool
    stage2_skipped_reason: str | None = None
    stage2_failure_kind: Stage2FailureKind | None = None
    stage2_failure_message: str | None = None
    accepted_solution: AcceptedSolution | None = None


def _exception_message(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {exc}"


def _finite_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _safe_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _enum_name(value: Any) -> str:
    return getattr(value, "name", str(value))


def check_solver_availability(solver_name: str) -> SolverAvailability:
    """Check whether the configured V1 solver is available.

    Raises:
        SolverConfigurationError: If ``solver_name`` is not supported by V1.
    """
    if solver_name != SOLVER_NAME:
        raise SolverConfigurationError(
            f"Unsupported V1 solver {solver_name!r}; only {SOLVER_NAME!r} is supported"
        )

    try:
        solver = Highs()
        availability = solver.available()
        if not availability:
            return SolverAvailability(
                solver_name=SOLVER_NAME,
                available=False,
                version=None,
                reason=(
                    "HiGHS Python backend 'highspy' is not available "
                    f"({availability})"
                ),
            )
        return SolverAvailability(
            solver_name=SOLVER_NAME,
            available=True,
            version=tuple(solver.version()),
            reason=None,
        )
    except Exception as exc:  # pragma: no cover - defensive environment failure
        return SolverAvailability(
            solver_name=SOLVER_NAME,
            available=False,
            version=None,
            reason=f"HiGHS availability check failed: {_exception_message(exc)}",
        )


def _solver_tolerance_configuration(
    config: Mapping[str, Any],
) -> tuple[str, dict[str, float]]:
    optimization = config["optimization"]
    value = optimization.get("solver_feasibility_tolerance")
    if value is None:
        return "highs_defaults", {}

    number = _finite_float(value)
    if number is None:
        raise SolverConfigurationError(
            "optimization.solver_feasibility_tolerance must be a finite number or null"
        )
    if number < MIN_HIGHS_FEASIBILITY_TOLERANCE:
        raise SolverConfigurationError(
            "optimization.solver_feasibility_tolerance must be at least "
            f"{MIN_HIGHS_FEASIBILITY_TOLERANCE} for the mapped HiGHS options "
            f"{', '.join(SOLVER_FEASIBILITY_TOLERANCE_OPTIONS)}"
        )

    options = {
        option_name: number for option_name in SOLVER_FEASIBILITY_TOLERANCE_OPTIONS
    }
    return "configured", options


def _create_highs_solver(options: Mapping[str, float]) -> Highs:
    solver = Highs()
    solver.config.raise_exception_on_nonoptimal_result = False
    solver.config.load_solutions = False
    if options:
        try:
            solver.config.solver_options.set_value(dict(options))
        except Exception as exc:
            raise SolverConfigurationError(
                f"Unable to configure HiGHS solver options: {_exception_message(exc)}"
            ) from exc
    return solver


def _map_result_status(results: Any) -> SolveStatus:
    solution_status = getattr(results, "solution_status", None)
    termination = getattr(results, "termination_condition", None)

    if (
        solution_status == SolutionStatus.optimal
        and termination == TerminationCondition.convergenceCriteriaSatisfied
    ):
        return SolveStatus.OPTIMAL
    if termination == TerminationCondition.unbounded:
        return SolveStatus.UNBOUNDED
    if termination == TerminationCondition.provenInfeasible:
        return SolveStatus.INFEASIBLE
    if termination == TerminationCondition.infeasibleOrUnbounded:
        return SolveStatus.INFEASIBLE_OR_UNBOUNDED
    if termination in (
        TerminationCondition.error,
        TerminationCondition.licensingProblems,
        TerminationCondition.interrupted,
    ):
        return SolveStatus.SOLVER_ERROR
    if solution_status == SolutionStatus.feasible:
        return SolveStatus.FEASIBLE_NOT_OPTIMAL
    if solution_status == SolutionStatus.infeasible:
        return SolveStatus.INFEASIBLE
    if termination in (
        TerminationCondition.maxTimeLimit,
        TerminationCondition.iterationLimit,
        TerminationCondition.objectiveLimit,
        TerminationCondition.minStepLength,
        TerminationCondition.unknown,
        TerminationCondition.locallyInfeasible,
    ):
        return SolveStatus.NO_SOLUTION
    return SolveStatus.SOLVER_ERROR


def _stage_exception_result(
    *,
    stage: str,
    availability: SolverAvailability,
    tolerance_config: str,
    applied_options: tuple[tuple[str, float], ...],
    runtime_seconds: float,
    exc: BaseException,
) -> StageSolveResult:
    message = _exception_message(exc)
    return StageSolveResult(
        stage=stage,
        solver_name=SOLVER_NAME,
        solver_version=availability.version,
        status=SolveStatus.SOLVER_ERROR,
        accepted=False,
        termination_condition="solver_exception",
        raw_termination_condition=message,
        objective_value=None,
        objective_bound=None,
        runtime_seconds=runtime_seconds,
        solution_loaded=False,
        solver_message=message,
        solver_tolerance_config=tolerance_config,
        applied_solver_options=applied_options,
    )


def solve_stage(
    model: Any,
    config: Mapping[str, Any],
    *,
    stage: str,
) -> StageSolveResult:
    """Solve one already-built model stage with HiGHS.

    Non-optimal and failed outcomes are returned as structured results. Only an
    accepted ``OPTIMAL`` outcome is loaded into the model.
    """
    if stage not in ("primary", "curtailment"):
        raise SolverConfigurationError("stage must be 'primary' or 'curtailment'")

    validate_config(config)
    solver_name = config["optimization"]["solver"]
    if solver_name != SOLVER_NAME:
        raise SolverConfigurationError(
            f"Unsupported V1 solver {solver_name!r}; only {SOLVER_NAME!r} is supported"
        )

    availability = check_solver_availability(solver_name)
    if not availability.available:
        raise SolverUnavailableError(availability.reason or "HiGHS is unavailable")

    tolerance_config, options = _solver_tolerance_configuration(config)
    applied_options = tuple(sorted(options.items()))
    try:
        solver = _create_highs_solver(options)
    except SolverConfigurationError:
        raise
    except Exception as exc:
        raise SolverExecutionError(
            f"Unable to create HiGHS solver: {_exception_message(exc)}"
        ) from exc

    started = time.perf_counter()
    try:
        results = solver.solve(model)
    except Exception as exc:
        runtime = time.perf_counter() - started
        return _stage_exception_result(
            stage=stage,
            availability=availability,
            tolerance_config=tolerance_config,
            applied_options=applied_options,
            runtime_seconds=runtime,
            exc=exc,
        )
    runtime = time.perf_counter() - started

    status = _map_result_status(results)
    objective_value = _finite_float(getattr(results, "incumbent_objective", None))
    objective_bound = _safe_float(getattr(results, "objective_bound", None))
    termination = _enum_name(getattr(results, "termination_condition", None))
    raw_termination = str(getattr(results, "termination_condition", None))
    solver_message: str | None = None
    accepted = False
    solution_loaded = False

    if status == SolveStatus.SOLVER_ERROR:
        solver_log = getattr(results, "solver_log", None)
        if isinstance(solver_log, str) and solver_log.strip():
            solver_message = solver_log.strip().splitlines()[-1].strip()
        else:
            solver_message = f"HiGHS reported {termination}"

    if status == SolveStatus.OPTIMAL:
        if objective_value is None:
            status = SolveStatus.SOLVER_ERROR
            solver_message = (
                "HiGHS reported optimal termination without a finite objective value"
            )
        else:
            try:
                results.solution_loader.load_vars()
            except Exception as exc:
                status = SolveStatus.SOLVER_ERROR
                solver_message = f"Failed to load HiGHS solution: {_exception_message(exc)}"
            else:
                accepted = True
                solution_loaded = True

    return StageSolveResult(
        stage=stage,
        solver_name=SOLVER_NAME,
        solver_version=availability.version,
        status=status,
        accepted=accepted,
        termination_condition=termination,
        raw_termination_condition=raw_termination,
        objective_value=objective_value,
        objective_bound=objective_bound,
        runtime_seconds=runtime,
        solution_loaded=solution_loaded,
        solver_message=solver_message,
        solver_tolerance_config=tolerance_config,
        applied_solver_options=applied_options,
    )


def _stage2_failure_kind(result: StageSolveResult) -> Stage2FailureKind:
    if result.status in (SolveStatus.SOLVER_ERROR, SolveStatus.SOLVER_UNAVAILABLE):
        return Stage2FailureKind.SOLVER_EXECUTION
    return Stage2FailureKind.NON_OPTIMAL


def solve_optimization(
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
) -> OptimizationSolveResult:
    """Execute the V1 Stage 1/Stage 2 workflow using HiGHS.

    Preflight configuration/unavailability errors raise the documented solver
    exceptions. Solver outcomes are represented in the returned result.
    """
    validate_config(config)
    solver_name = config["optimization"]["solver"]
    availability = check_solver_availability(solver_name)
    if not availability.available:
        raise SolverUnavailableError(availability.reason or "HiGHS is unavailable")

    stage1_model = build_optimization_model(intervals, config, stage="primary")
    stage1 = solve_stage(stage1_model, config, stage="primary")
    if not stage1.accepted:
        return OptimizationSolveResult(
            outcome=RunOutcome.NO_VALID_DISPATCH,
            stage1=stage1,
            stage2=None,
            selected_stage=None,
            fallback_used=False,
            complete=False,
            two_stage_complete=False,
            valid_dispatch_available=False,
        )

    optimization = config["optimization"]
    epsilon = optimization.get("stage2_objective_tolerance_rm")
    if epsilon is None:
        return OptimizationSolveResult(
            outcome=RunOutcome.STAGE1_ONLY_STAGE2_NOT_CONFIGURED,
            stage1=stage1,
            stage2=None,
            selected_stage="primary",
            fallback_used=False,
            complete=True,
            two_stage_complete=False,
            valid_dispatch_available=True,
            stage2_skipped_reason="stage2_objective_tolerance_rm is not configured",
            accepted_solution=AcceptedSolution(
                stage="primary",
                model=stage1_model,
                stage_result=stage1,
                outcome=RunOutcome.STAGE1_ONLY_STAGE2_NOT_CONFIGURED,
            ),
        )

    try:
        stage2_model = build_optimization_model(
            intervals,
            config,
            stage="curtailment",
            stage1_optimal_cost_rm=stage1.objective_value,
        )
    except Exception as exc:
        return OptimizationSolveResult(
            outcome=RunOutcome.STAGE1_FALLBACK,
            stage1=stage1,
            stage2=None,
            selected_stage="primary",
            fallback_used=True,
            complete=False,
            two_stage_complete=False,
            valid_dispatch_available=True,
            stage2_failure_kind=Stage2FailureKind.MODEL_CONSTRUCTION,
            stage2_failure_message=_exception_message(exc),
            accepted_solution=AcceptedSolution(
                stage="primary",
                model=stage1_model,
                stage_result=stage1,
                outcome=RunOutcome.STAGE1_FALLBACK,
            ),
        )

    tolerance_config, tolerance_options = _solver_tolerance_configuration(config)
    try:
        stage2 = solve_stage(stage2_model, config, stage="curtailment")
    except Exception as exc:
        stage2 = _stage_exception_result(
            stage="curtailment",
            availability=availability,
            tolerance_config=tolerance_config,
            applied_options=tuple(sorted(tolerance_options.items())),
            runtime_seconds=0.0,
            exc=exc,
        )

    if stage2.accepted and stage2.status == SolveStatus.OPTIMAL:
        return OptimizationSolveResult(
            outcome=RunOutcome.OPTIMAL_TWO_STAGE,
            stage1=stage1,
            stage2=stage2,
            selected_stage="curtailment",
            fallback_used=False,
            complete=True,
            two_stage_complete=True,
            valid_dispatch_available=True,
            accepted_solution=AcceptedSolution(
                stage="curtailment",
                model=stage2_model,
                stage_result=stage2,
                outcome=RunOutcome.OPTIMAL_TWO_STAGE,
            ),
        )

    failure_kind = _stage2_failure_kind(stage2)
    failure_message = stage2.solver_message or (
        f"Stage 2 did not reach OPTIMAL ({stage2.status.value}; "
        f"termination={stage2.termination_condition})"
    )
    return OptimizationSolveResult(
        outcome=RunOutcome.STAGE1_FALLBACK,
        stage1=stage1,
        stage2=stage2,
        selected_stage="primary",
        fallback_used=True,
        complete=False,
        two_stage_complete=False,
        valid_dispatch_available=True,
        stage2_failure_kind=failure_kind,
        stage2_failure_message=failure_message,
        accepted_solution=AcceptedSolution(
            stage="primary",
            model=stage1_model,
            stage_result=stage1,
            outcome=RunOutcome.STAGE1_FALLBACK,
        ),
    )
