"""Interval result extraction and daily summary calculation for V1.

The processor consumes the accepted solved Pyomo model handed off by
``solve_optimization()`` and never rebuilds or re-solves the model. All
internal calculations use full solver-solution precision; serialization
rounding belongs to ``result_exporter.py``.
"""

from __future__ import annotations

import math
import re
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from pyomo.environ import value as pyomo_value

from optimization.data_validator import ValidatedInterval, validate_config
from optimization.solver import (
    AcceptedSolution,
    OptimizationSolveResult,
    RunOutcome,
    SolveStatus,
    StageSolveResult,
)


# Established by docs/05-input-dataset-specification.md §7.  The owner's
# example term "real" is not one of the documented classifications; see
# docs/phase-10-implementation-report.md for the recorded terminology
# discrepancy.
DATASET_TYPES: frozenset[str] = frozenset(
    {"synthetic", "historical", "forecast", "scenario"}
)
RUN_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
EXPECTED_V1_INTERVALS = 24


class ResultProcessingError(ValueError):
    """Raised when accepted solver results cannot be processed."""


class NoValidDispatchError(ResultProcessingError):
    """Raised when extraction is requested for NO_VALID_DISPATCH/no valid model."""


class DatasetMetadataError(ResultProcessingError):
    """Raised when explicit dataset metadata is missing or invalid."""


class AcceptedSolutionError(ResultProcessingError):
    """Raised when the accepted-solution handoff is missing or inconsistent."""


@dataclass(frozen=True)
class DatasetMetadata:
    """Explicit provenance metadata supplied by the caller."""

    dataset_id: str
    dataset_type: str

    def __post_init__(self) -> None:
        if not isinstance(self.dataset_id, str) or not self.dataset_id.strip():
            raise DatasetMetadataError(
                "dataset_id is required and must be a non-empty string"
            )
        if not isinstance(self.dataset_type, str) or not self.dataset_type.strip():
            raise DatasetMetadataError(
                "dataset_type is required and must be a non-empty string; "
                f"allowed: {', '.join(sorted(DATASET_TYPES))}"
            )
        normalized_type = self.dataset_type.strip().lower()
        if normalized_type not in DATASET_TYPES:
            raise DatasetMetadataError(
                f"dataset_type {self.dataset_type!r} is not a documented dataset "
                f"classification (docs/05 §7); allowed: {', '.join(sorted(DATASET_TYPES))}"
            )
        object.__setattr__(self, "dataset_id", self.dataset_id.strip())
        object.__setattr__(self, "dataset_type", normalized_type)


@dataclass(frozen=True)
class IntervalResult:
    """One hourly interval record matching the documented output columns."""

    timestamp: datetime
    building_load_kw: float
    pv_available_kw: float
    pv_to_load_kw: float
    pv_to_battery_kw: float
    pv_curtailed_kw: float
    grid_import_kw: float
    battery_charge_kw: float
    battery_discharge_kw: float
    battery_soc_kwh: float | None
    battery_soc_percent: float | None
    grid_cost_rm: float
    battery_degradation_cost_rm: float


@dataclass(frozen=True)
class ProcessedOptimizationResults:
    """In-memory processed result ready for serialization/export."""

    run_id: str
    run_timestamp: datetime
    intervals: tuple[IntervalResult, ...]
    summary: dict[str, Any]


def validate_run_id(run_id: str) -> str:
    """Validate a path-safe non-empty run identifier."""
    if not isinstance(run_id, str) or not run_id.strip():
        raise ResultProcessingError("run_id must be a non-empty string")
    cleaned = run_id.strip()
    if not RUN_ID_PATTERN.fullmatch(cleaned):
        raise ResultProcessingError(
            "run_id must contain only letters, digits, underscores or hyphens "
            "and start with a letter or digit"
        )
    return cleaned


def _project_timezone(config: Mapping[str, Any]) -> ZoneInfo:
    return ZoneInfo(str(config["project"]["timezone"]))


def _resolve_run_id(run_id: str | None) -> str:
    if run_id is None:
        return uuid.uuid4().hex[:12]
    return validate_run_id(run_id)


def _resolve_run_timestamp(
    config: Mapping[str, Any], run_timestamp: datetime | None
) -> datetime:
    timezone = _project_timezone(config)
    if run_timestamp is None:
        return datetime.now(timezone)
    if (
        not isinstance(run_timestamp, datetime)
        or run_timestamp.tzinfo is None
        or run_timestamp.utcoffset() is None
    ):
        raise ResultProcessingError(
            "run_timestamp must be a timezone-aware datetime when supplied"
        )
    return run_timestamp.astimezone(timezone)


def _extract_numeric_value(element: Any, label: str) -> float | None:
    if isinstance(element, (int, float)) and not isinstance(element, bool):
        number = float(element)
    else:
        raw_value = getattr(element, "value", None)
        if raw_value is None:
            return None
        number = float(raw_value)
    if not math.isfinite(number):
        raise ResultProcessingError(f"{label} is not finite")
    return number


def _model_scalar(model: Any, name: str) -> float:
    component = getattr(model, name, None)
    if component is None:
        raise ResultProcessingError(f"Solved model is missing parameter '{name}'")
    number = _extract_numeric_value(component, f"Solved model parameter '{name}'")
    if number is None:
        raise ResultProcessingError(f"Solved model parameter '{name}' has no value")
    return number


def _model_number(
    model: Any,
    name: str,
    time_index: int,
    *,
    allow_fixed_zero: bool = False,
) -> float:
    component = getattr(model, name, None)
    if component is None:
        raise ResultProcessingError(
            f"Solved model is missing required component '{name}'"
        )
    try:
        element = component[time_index]
    except (KeyError, IndexError, TypeError) as exc:
        raise ResultProcessingError(
            f"Solved model component '{name}' has no index {time_index}"
        ) from exc
    number = _extract_numeric_value(element, f"Solved model value '{name}[{time_index}]'")
    if number is None:
        if allow_fixed_zero and getattr(element, "bounds", None) == (0, 0):
            return 0.0
        raise ResultProcessingError(
            f"Solved model value '{name}[{time_index}]' has not been loaded"
        )
    return number


def _validate_accepted_solution(
    solve_result: OptimizationSolveResult,
) -> AcceptedSolution:
    if not isinstance(solve_result, OptimizationSolveResult):
        raise AcceptedSolutionError("solve_result must be an OptimizationSolveResult")

    if (
        solve_result.outcome == RunOutcome.NO_VALID_DISPATCH
        or not solve_result.valid_dispatch_available
    ):
        raise NoValidDispatchError(
            "No valid dispatch is available for extraction "
            f"(outcome={solve_result.outcome.value})"
        )

    accepted = solve_result.accepted_solution
    if accepted is None:
        raise AcceptedSolutionError(
            "Accepted solve result has no accepted_solution model handoff"
        )
    if not isinstance(accepted, AcceptedSolution):
        raise AcceptedSolutionError("accepted_solution has an invalid type")
    if accepted.outcome != solve_result.outcome:
        raise AcceptedSolutionError(
            "accepted_solution.outcome does not match solve_result.outcome"
        )
    if accepted.stage != solve_result.selected_stage:
        raise AcceptedSolutionError(
            "accepted_solution.stage does not match solve_result.selected_stage"
        )
    if accepted.stage not in ("primary", "curtailment"):
        raise AcceptedSolutionError(
            f"accepted_solution.stage is invalid: {accepted.stage!r}"
        )
    expected_stage = (
        "curtailment"
        if solve_result.outcome == RunOutcome.OPTIMAL_TWO_STAGE
        else "primary"
    )
    if accepted.stage != expected_stage:
        raise AcceptedSolutionError(
            f"outcome {solve_result.outcome.value} requires accepted_solution.stage "
            f"{expected_stage!r}, got {accepted.stage!r}"
        )
    if (
        not isinstance(accepted.stage_result, StageSolveResult)
        or not accepted.stage_result.accepted
        or accepted.stage_result.status != SolveStatus.OPTIMAL
    ):
        raise AcceptedSolutionError(
            "accepted_solution.stage_result must be an accepted OPTIMAL result"
        )
    if accepted.model is None:
        raise AcceptedSolutionError("accepted_solution.model is missing")
    return accepted


def _validate_intervals_against_model(
    intervals: Sequence[ValidatedInterval],
    model: Any,
) -> list[int]:
    expected_count = int(len(model.T))
    if expected_count != EXPECTED_V1_INTERVALS:
        raise ResultProcessingError(
            f"Solved model must contain {EXPECTED_V1_INTERVALS} intervals; "
            f"found {expected_count}"
        )
    if len(intervals) != expected_count:
        raise ResultProcessingError(
            f"Expected {expected_count} validated intervals for the solved model; "
            f"received {len(intervals)}"
        )
    time_indices = sorted(int(t) for t in model.T)
    if time_indices != list(range(1, expected_count + 1)):
        raise ResultProcessingError(
            "Solved model time indices must be contiguous starting at 1"
        )
    for time_index, interval in zip(time_indices, intervals, strict=True):
        model_load = _model_number(model, "building_load_kw", time_index)
        model_pv = _model_number(model, "pv_available_kw", time_index)
        model_tariff = _model_number(
            model, "grid_tariff_rm_per_kwh", time_index
        )
        if (
            not math.isclose(
                model_load, interval.building_load_kw, rel_tol=1e-12, abs_tol=1e-12
            )
            or not math.isclose(
                model_pv, interval.pv_available_kw, rel_tol=1e-12, abs_tol=1e-12
            )
            or not math.isclose(
                model_tariff,
                interval.grid_tariff_rm_per_kwh,
                rel_tol=1e-12,
                abs_tol=1e-12,
            )
        ):
            raise ResultProcessingError(
                "Supplied validated intervals do not match the solved model inputs"
            )
    return time_indices


def _stage_summary(stage_result: StageSolveResult | None) -> dict[str, Any] | None:
    if stage_result is None:
        return None
    return {
        "status": stage_result.status.value,
        "termination_condition": stage_result.termination_condition,
        "runtime_seconds": stage_result.runtime_seconds,
    }


def _ratio_percent(numerator: float, denominator: float) -> float | None:
    if denominator == 0:
        return None
    return numerator / denominator * 100.0


def extract_results(
    solve_result: OptimizationSolveResult,
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    dataset_metadata: DatasetMetadata,
    *,
    run_id: str | None = None,
    run_timestamp: datetime | None = None,
) -> ProcessedOptimizationResults:
    """Extract accepted solved-model values and calculate daily summary data.

    Values returned in ``ProcessedOptimizationResults`` retain full internal
    precision. Rounding is performed only by ``result_exporter`` during
    serialization.
    """
    validate_config(config)
    if not isinstance(dataset_metadata, DatasetMetadata):
        raise DatasetMetadataError(
            "dataset_metadata must be a DatasetMetadata instance"
        )

    accepted = _validate_accepted_solution(solve_result)
    model = accepted.model
    time_indices = _validate_intervals_against_model(intervals, model)

    simulation = config["simulation"]
    battery = config["battery"]
    battery_enabled = bool(battery["enabled"])
    delta_t_hours = _model_scalar(model, "delta_t_hours")
    degradation_cost_rm_per_kwh = _model_scalar(
        model, "battery_degradation_cost_rm_per_kwh"
    )

    nominal_capacity_kwh: float | None = None
    if battery_enabled:
        nominal_capacity_kwh = float(battery["nominal_capacity_kwh"])
        if not math.isfinite(nominal_capacity_kwh) or nominal_capacity_kwh <= 0:
            raise ResultProcessingError(
                "battery.nominal_capacity_kwh must be positive when battery is enabled"
            )

    interval_results: list[IntervalResult] = []
    for time_index, interval in zip(time_indices, intervals, strict=True):
        building_load_kw = _model_number(
            model, "building_load_kw", time_index
        )
        pv_available_kw = _model_number(
            model, "pv_available_kw", time_index
        )
        pv_to_load_kw = _model_number(model, "pv_to_load_kw", time_index)
        pv_to_battery_kw = _model_number(
            model,
            "pv_to_battery_kw",
            time_index,
            allow_fixed_zero=not battery_enabled,
        )
        pv_curtailed_kw = _model_number(
            model, "pv_curtailed_kw", time_index
        )
        grid_import_kw = _model_number(model, "grid_import_kw", time_index)
        battery_charge_kw = _model_number(
            model,
            "battery_charge_kw",
            time_index,
            allow_fixed_zero=not battery_enabled,
        )
        battery_discharge_kw = _model_number(
            model,
            "battery_discharge_kw",
            time_index,
            allow_fixed_zero=not battery_enabled,
        )

        if battery_enabled:
            battery_soc_kwh: float | None = _model_number(
                model, "battery_soc_kwh", time_index
            )
            battery_soc_percent: float | None = (
                battery_soc_kwh / nominal_capacity_kwh * 100.0
            )
        else:
            battery_soc_kwh = None
            battery_soc_percent = None

        grid_cost_rm = (
            grid_import_kw
            * _model_number(model, "grid_tariff_rm_per_kwh", time_index)
            * delta_t_hours
        )
        battery_degradation_cost_rm = (
            degradation_cost_rm_per_kwh
            * (battery_charge_kw + battery_discharge_kw)
            * delta_t_hours
        )

        interval_results.append(
            IntervalResult(
                timestamp=interval.timestamp,
                building_load_kw=building_load_kw,
                pv_available_kw=pv_available_kw,
                pv_to_load_kw=pv_to_load_kw,
                pv_to_battery_kw=pv_to_battery_kw,
                pv_curtailed_kw=pv_curtailed_kw,
                grid_import_kw=grid_import_kw,
                battery_charge_kw=battery_charge_kw,
                battery_discharge_kw=battery_discharge_kw,
                battery_soc_kwh=battery_soc_kwh,
                battery_soc_percent=battery_soc_percent,
                grid_cost_rm=grid_cost_rm,
                battery_degradation_cost_rm=battery_degradation_cost_rm,
            )
        )

    total_building_load_kwh = sum(
        row.building_load_kw * delta_t_hours for row in interval_results
    )
    total_pv_available_kwh = sum(
        row.pv_available_kw * delta_t_hours for row in interval_results
    )
    total_pv_to_load_kwh = sum(
        row.pv_to_load_kw * delta_t_hours for row in interval_results
    )
    total_pv_to_battery_kwh = sum(
        row.pv_to_battery_kw * delta_t_hours for row in interval_results
    )
    total_pv_curtailed_kwh = sum(
        row.pv_curtailed_kw * delta_t_hours for row in interval_results
    )
    total_grid_import_kwh = sum(
        row.grid_import_kw * delta_t_hours for row in interval_results
    )
    total_battery_charge_kwh = sum(
        row.battery_charge_kw * delta_t_hours for row in interval_results
    )
    total_battery_discharge_kwh = sum(
        row.battery_discharge_kw * delta_t_hours for row in interval_results
    )
    total_grid_cost_rm = sum(row.grid_cost_rm for row in interval_results)
    total_degradation_cost_rm = sum(
        row.battery_degradation_cost_rm for row in interval_results
    )
    total_operating_cost_rm = total_grid_cost_rm + total_degradation_cost_rm

    # Arithmetic consistency guard against the selected model's primary cost
    # expression; this is not Phase 11 residual/feasibility validation.
    try:
        model_primary_cost = float(pyomo_value(model.primary_cost_rm))
    except Exception as exc:
        raise ResultProcessingError(
            f"Unable to evaluate selected model primary_cost_rm: {exc}"
        ) from exc
    if not math.isclose(
        total_operating_cost_rm,
        model_primary_cost,
        rel_tol=1e-9,
        abs_tol=1e-9,
    ):
        raise ResultProcessingError(
            "Calculated operating cost does not match selected model primary_cost_rm "
            f"({total_operating_cost_rm} vs {model_primary_cost})"
        )

    initial_soc_kwh: float | None
    final_soc_kwh: float | None
    if battery_enabled:
        initial_soc_kwh = float(battery["initial_soc_kwh"])
        final_soc_kwh = _model_number(
            model, "battery_soc_kwh", time_indices[-1]
        )
    else:
        initial_soc_kwh = None
        final_soc_kwh = None

    resolved_run_id = _resolve_run_id(run_id)
    local_run_timestamp = _resolve_run_timestamp(config, run_timestamp)
    first_timestamp = intervals[0].timestamp
    last_timestamp = intervals[-1].timestamp

    workflow = solve_result
    stage1 = solve_result.stage1
    if stage1 is None:
        raise AcceptedSolutionError(
            "Accepted solve result is missing stage1 metadata"
        )
    selected_stage_result = accepted.stage_result
    total_runtime_seconds = stage1.runtime_seconds
    if solve_result.stage2 is not None:
        total_runtime_seconds += solve_result.stage2.runtime_seconds

    summary: dict[str, Any] = {
        "run_id": resolved_run_id,
        "dataset_id": dataset_metadata.dataset_id,
        "dataset_type": dataset_metadata.dataset_type,
        "export_timestamp": local_run_timestamp.isoformat(),
        "simulation": {
            "start": first_timestamp.isoformat(),
            "end": last_timestamp.isoformat(),
            "interval_count": len(interval_results),
            "interval_minutes": int(simulation["interval_minutes"]),
            "timezone": str(config["project"]["timezone"]),
            "project_name": str(config["project"]["name"]),
            "project_version": str(config["project"]["version"]),
            "terminal_soc_policy": str(simulation["terminal_soc_policy"]),
            "battery_enabled": battery_enabled,
        },
        "energy_kwh": {
            "building_load": total_building_load_kwh,
            "pv_available": total_pv_available_kwh,
            "pv_to_load": total_pv_to_load_kwh,
            "pv_to_battery": total_pv_to_battery_kwh,
            "pv_energy_utilized": (
                total_pv_to_load_kwh + total_pv_to_battery_kwh
            ),
            "pv_curtailed": total_pv_curtailed_kwh,
            "grid_import": total_grid_import_kwh,
            "battery_charge": total_battery_charge_kwh,
            "battery_discharge": total_battery_discharge_kwh,
        },
        "cost_rm": {
            "grid_import": total_grid_cost_rm,
            "battery_degradation": total_degradation_cost_rm,
            "total_operating": total_operating_cost_rm,
        },
        "soc": {
            "initial_kwh": initial_soc_kwh,
            "final_kwh": final_soc_kwh,
        },
        "indicators": {
            "pv_self_consumption_percent": _ratio_percent(
                total_pv_to_load_kwh + total_pv_to_battery_kwh,
                total_pv_available_kwh,
            ),
            "pv_curtailment_percent": _ratio_percent(
                total_pv_curtailed_kwh, total_pv_available_kwh
            ),
            "grid_dependency_percent": _ratio_percent(
                total_grid_import_kwh, total_building_load_kwh
            ),
        },
        "solver": {
            "name": selected_stage_result.solver_name,
            "status": selected_stage_result.status.value,
            "termination_condition": selected_stage_result.termination_condition,
            "runtime_seconds": total_runtime_seconds,
            "stage1": _stage_summary(stage1),
            "stage2": _stage_summary(solve_result.stage2),
        },
        "workflow": {
            "outcome": workflow.outcome.value,
            "complete": workflow.complete,
            "two_stage_complete": workflow.two_stage_complete,
            "selected_stage": workflow.selected_stage,
            "fallback_used": workflow.fallback_used,
            "valid_dispatch_available": workflow.valid_dispatch_available,
            "stage2_skipped_reason": workflow.stage2_skipped_reason,
            "stage2_failure_kind": (
                workflow.stage2_failure_kind.value
                if workflow.stage2_failure_kind is not None
                else None
            ),
            "stage2_failure_message": workflow.stage2_failure_message,
        },
        "validation_status": "not_validated",
    }

    return ProcessedOptimizationResults(
        run_id=resolved_run_id,
        run_timestamp=local_run_timestamp,
        intervals=tuple(interval_results),
        summary=summary,
    )
