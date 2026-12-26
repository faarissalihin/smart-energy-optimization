"""Independent post-solve verification for V1 optimization results.

This module verifies an accepted solved dispatch against the approved V1
mathematical model without rebuilding or re-solving the optimization model.
Mathematical residuals are computed directly from solved variable values and
validated inputs; Pyomo constraint bodies are never used as verification
arithmetic. Phase 10 export schemas and validation_status are not modified.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from typing import Any, TYPE_CHECKING

from optimization.data_validator import ValidatedInterval, validate_config
from optimization.solver import (
    AcceptedSolution,
    OptimizationSolveResult,
    RunOutcome,
    SolveStatus,
    StageSolveResult,
)

if TYPE_CHECKING:  # pragma: no cover - typing only
    from optimization.result_processor import ProcessedOptimizationResults


EXPECTED_INTERVAL_COUNT = 24


class VerificationError(ValueError):
    """Base error for invalid Phase 11 verification requests."""


class VerificationEligibilityError(VerificationError):
    """Raised when no eligible accepted solution exists for verification."""


class VerificationStatus(str, Enum):
    """Status for a verification check or overall verification report."""

    PASSED = "PASSED"
    FAILED = "FAILED"
    NOT_RUN = "NOT_RUN"
    NOT_APPLICABLE = "NOT_APPLICABLE"


@dataclass(frozen=True)
class CheckResult:
    """Structured result for one independent verification check."""

    check_id: str
    description: str
    status: VerificationStatus
    unit: str
    tolerance: float | None
    residuals: tuple[float | None, ...] | None
    maximum_absolute_residual: float | None
    failed_intervals: tuple[int, ...]
    acceptance_condition: str
    applicability: str | None = None
    diagnostic: str | None = None


@dataclass(frozen=True)
class VerificationReport:
    """Structured independent verification report (separate from Phase 10)."""

    verification_status: VerificationStatus
    checks: tuple[CheckResult, ...]
    tolerances: dict[str, Any]
    maximum_absolute_residual_by_unit: dict[str, float | None]
    failed_constraints: tuple[str, ...]
    diagnostics: tuple[str, ...]
    workflow: dict[str, Any]
    recomputed: dict[str, Any]

    @property
    def overall_status(self) -> VerificationStatus:
        """Alias used by design documentation."""
        return self.verification_status


@dataclass(frozen=True)
class DispatchSnapshot:
    """Plain-Python snapshot of accepted solved-model values.

    Constructed by reading variable/parameter values from the actual accepted
    solved model; no Pyomo constraint bodies or expressions are evaluated here.
    """

    time_indices: tuple[int, ...]
    component_names: frozenset[str]
    delta_t_hours: float
    building_load_kw: tuple[float, ...]
    pv_available_kw: tuple[float, ...]
    grid_tariff_rm_per_kwh: tuple[float, ...]
    pv_to_load_kw: tuple[float, ...]
    pv_to_battery_kw: tuple[float, ...]
    pv_curtailed_kw: tuple[float, ...]
    grid_import_kw: tuple[float, ...]
    battery_charge_kw: tuple[float, ...]
    battery_discharge_kw: tuple[float, ...]
    battery_soc_kwh: tuple[float, ...] | None
    battery_mode: tuple[float, ...] | None
    battery_initial_soc_kwh: float | None
    battery_maximum_charge_power_kw: float | None
    battery_maximum_discharge_power_kw: float | None
    battery_charging_efficiency: float | None
    battery_discharging_efficiency: float | None
    grid_maximum_import_power_kw: float
    battery_degradation_cost_rm_per_kwh: float
    has_soc_component: bool
    has_mode_component: bool
    has_terminal_soc_constraint: bool


_CHECK_SPECS: dict[str, tuple[str, str, str]] = {
    "WF-01": (
        "Accepted OPTIMAL workflow eligibility",
        "status",
        "Outcome is accepted, valid_dispatch_available is true, accepted handoff present",
    ),
    "WF-02": (
        "Outcome-to-model stage mapping",
        "status",
        "OPTIMAL_TWO_STAGE -> curtailment; Stage1-only/fallback -> primary; accepted OPTIMAL stage result",
    ),
    "WF-03": (
        "Solved values and objective finite/loaded",
        "status",
        "No missing/unloaded required values; accepted stage objective finite",
    ),
    "WF-04": (
        "Verification inputs match solved model",
        "status",
        "24 intervals T=1..24, model inputs/delta_t match validated intervals/config",
    ),
    "WF-05": (
        "No monitored model rebuild or re-solve call during verification",
        "calls",
        "Zero monitored Python builder/solver entry-point calls in current thread "
        "during verification; consumes accepted_solution.model directly",
    ),
    "WF-06": (
        "Two-stage workflow metadata consistency",
        "status",
        "All two-stage workflow flags and accepted Stage 1/2 OPTIMAL metadata consistent",
    ),
    "WF-07": (
        "Recorded Stage 1/Stage 2 objective metadata",
        "status",
        "Stage 1 accepted OPTIMAL with finite non-negative objective; Stage 2 objective finite",
    ),
    "EB-01": (
        "Electrical energy balance (MR-01)",
        "kW",
        "max |Ppvload + Ppvcharge + Pgrid + Pdischarge - L - Pcharge| <= tau_kW",
    ),
    "EB-02": (
        "Simplified electrical balance diagnostic",
        "kW",
        "When SC-01 PASSED: max |Ppvload + Pgrid + Pdischarge - L| <= tau_kW (diagnostic only)",
    ),
    "PV-01": (
        "PV allocation balance",
        "kW",
        "max |Ppvload + Ppvcharge + Ppvcurt - PVavail| <= tau_kW",
    ),
    "PV-02": (
        "PV serves building load first",
        "kW",
        "max |Ppvload - min(L, PVavail)| <= tau_kW",
    ),
    "PV-03": (
        "PV-to-battery limited to PV surplus",
        "kW",
        "max max(0, Ppvcharge - max(0, PVavail - L)) <= tau_kW",
    ),
    "SC-01": (
        "Solar Surplus charging equality",
        "kW",
        "max |Pcharge - Ppvcharge| <= tau_kW",
    ),
    "SC-02": (
        "No grid import/discharge when PV covers load",
        "kW",
        "For PVavail >= L: max max(0, Pgrid, Pdischarge) <= tau_kW",
    ),
    "NG-01": (
        "Non-negativity of power flows",
        "kW",
        "Max non-negativity violation across all power flows <= tau_kW",
    ),
    "PV-04": (
        "Optional PV inverter limit",
        "kW",
        "If solar.max_ac_output_kw configured: max(0, Ppvload + Ppvcharge - limit) <= tau_kW",
    ),
    "GR-01": (
        "Grid import non-negative",
        "kW",
        "max max(0, -Pgrid) <= tau_kW",
    ),
    "GR-02": (
        "Grid import limit",
        "kW",
        "max max(0, Pgrid - grid_maximum_import_power_kw) <= tau_kW",
    ),
    "GR-03": (
        "No grid export",
        "status",
        "grid.export_enabled false and no export variable in accepted model",
    ),
    "GR-04": (
        "No unintended grid charging consistency",
        "status",
        "PV-03, SC-01, EB-01 PASSED and no grid-charging variable path exists",
    ),
    "SOC-01": (
        "Initial SOC configuration bounds",
        "kWh",
        "Exact E_min <= E0 <= E_upper configuration relation",
    ),
    "SOC-02": (
        "Battery SOC transition",
        "kWh",
        "max |SOC_t - SOC_{t-1} - eta_c Pcharge dt + Pdischarge dt/eta_d| <= tau_kW * dt",
    ),
    "SOC-03": (
        "Battery SOC state bounds",
        "kWh",
        "max max(0, E_min - SOC_t, SOC_t - E_upper) <= tau_kWh,state",
    ),
    "BAT-01": (
        "Battery charge power limit",
        "kW",
        "max max(0, Pcharge - Pcharge_max * y) <= tau_kW",
    ),
    "BAT-02": (
        "Battery discharge power limit",
        "kW",
        "max max(0, Pdischarge - Pdischarge_max * (1-y)) <= tau_kW",
    ),
    "BAT-03": (
        "Battery mode binary membership",
        "dimensionless",
        "Exact y_t in {0,1} for all intervals",
    ),
    "BAT-04": (
        "Battery charge/discharge exclusivity",
        "kW",
        "max min(Pcharge, Pdischarge) <= tau_kW",
    ),
    "BAT-05": (
        "Terminal SOC policy",
        "kWh",
        "Cyclic/target residual or minimum violation <= tau_kWh,state",
    ),
    "BAT-06": (
        "Disabled battery fixed-zero flows",
        "kW",
        "max(max abs(Ppvcharge, Pcharge, Pdischarge)) <= tau_kW",
    ),
    "BAT-07": (
        "Disabled battery structural/null reporting",
        "status",
        "SOC/mode/terminal components absent and processed SOC fields null when supplied",
    ),
    "OBJ-01": (
        "Grid energy cost reconciliation",
        "RM",
        "Grid cost calculation and optional processed grid-cost comparison <= tau_RM",
    ),
    "OBJ-02": (
        "Battery degradation cost reconciliation",
        "RM",
        "Degradation cost calculation and optional processed cost comparison <= tau_RM",
    ),
    "OBJ-03": (
        "Primary solver-objective reconciliation",
        "RM",
        "Primary-stage recalculated primary cost vs recorded stage1.objective_value <= tau_RM",
    ),
    "OBJ-04": (
        "Stage 2 primary-cost limit",
        "RM",
        "max(0, Z2_primary_calc - (Z1_stage1_opt + epsilon)) <= tau_RM",
    ),
    "OBJ-05": (
        "Stage 2 curtailment solver-objective reconciliation",
        "kWh",
        "|Z2_curtail_calc - stage2.objective_value| <= tau_kWh,aggregate",
    ),
    "OBJ-06": (
        "Cost/billing component scope",
        "status",
        "Only grid import + battery degradation modeled; no demand/fixed/tax/export credits",
    ),
    "EA-01": (
        "Daily load/PV energy totals reconciliation",
        "kWh",
        "Optional processed summary load/PV energy totals within tau_kWh,aggregate",
    ),
    "EA-02": (
        "Total PV allocation energy accounting",
        "kWh",
        "|E_PVload + E_PVcharge + E_PVcurt - E_PVavail| <= tau_kWh,aggregate",
    ),
    "EA-03": (
        "Total electrical energy accounting",
        "kWh",
        "|E_PVload + E_PVcharge + E_grid + E_discharge - E_load - E_charge| <= tau_kWh,aggregate",
    ),
    "EA-04": (
        "Daily battery energy transition accounting",
        "kWh",
        "|SOC_N - E0 - (eta_c E_charge - E_discharge/eta_d)| <= tau_kWh,aggregate",
    ),
    "EA-05": (
        "Optional processed/exported structural/field-completeness reconciliation",
        "status",
        "Processed fields/totals match independent calculations within unit-specific tolerances; no single mixed-unit numeric residual",
    ),
}
_CHECK_ORDER: tuple[str, ...] = tuple(_CHECK_SPECS)


def _make_check(
    check_id: str,
    status: VerificationStatus,
    *,
    tolerance: float | None = None,
    residuals: Sequence[float | None] | None = None,
    failed_intervals: Sequence[int] = (),
    applicability: str | None = None,
    diagnostic: str | None = None,
) -> CheckResult:
    description, unit, acceptance = _CHECK_SPECS[check_id]
    residual_tuple = tuple(residuals) if residuals is not None else None
    max_residual: float | None = None
    if residual_tuple is not None:
        numeric = [float(v) for v in residual_tuple if v is not None]
        if numeric:
            max_residual = max(abs(v) for v in numeric)
    return CheckResult(
        check_id=check_id,
        description=description,
        status=status,
        unit=unit,
        tolerance=tolerance,
        residuals=residual_tuple,
        maximum_absolute_residual=max_residual,
        failed_intervals=tuple(failed_intervals),
        acceptance_condition=acceptance,
        applicability=applicability,
        diagnostic=diagnostic,
    )


def _not_run(
    check_id: str,
    tolerance_label: str,
    *,
    applicability: str | None = None,
) -> CheckResult:
    return _make_check(
        check_id,
        VerificationStatus.NOT_RUN,
        tolerance=None,
        applicability=applicability,
        diagnostic=f"{tolerance_label} is null/missing; required check not run",
    )


def _not_applicable(check_id: str, reason: str) -> CheckResult:
    return _make_check(
        check_id,
        VerificationStatus.NOT_APPLICABLE,
        applicability=reason,
        diagnostic=reason,
    )


def _scalar_check(
    check_id: str,
    residual: float,
    tolerance: float | None,
    *,
    tolerance_label: str,
    applicability: str | None = None,
    failure_subject: str,
) -> CheckResult:
    """Evaluate a scalar/aggregate residual without fabricating interval indices."""
    if tolerance is None:
        return _not_run(check_id, tolerance_label, applicability=applicability)
    value = float(residual)
    failed = abs(value) > tolerance
    description, unit, acceptance = _CHECK_SPECS[check_id]
    return CheckResult(
        check_id=check_id,
        description=description,
        status=VerificationStatus.FAILED if failed else VerificationStatus.PASSED,
        unit=unit,
        tolerance=tolerance,
        residuals=(value,),
        maximum_absolute_residual=abs(value),
        failed_intervals=(),
        acceptance_condition=acceptance,
        applicability=applicability,
        diagnostic=(
            f"{failure_subject} scalar residual {value} exceeds tolerance {tolerance}"
            if failed
            else None
        ),
    )


_WF05_SCOPE_DESCRIPTION = (
    "monitored current-thread Python call trace (sys.setprofile) for "
    "optimization.optimization_model.build_optimization_model, "
    "optimization.solver.solve_stage, optimization.solver.solve_optimization, "
    "pyomo.contrib.solver.common.persistent.solve and "
    "pyomo.contrib.solver.solvers.highs._solve"
)


def _wf05_check(unexpected_calls: Sequence[str]) -> CheckResult:
    calls = tuple(dict.fromkeys(unexpected_calls))
    if calls:
        return _make_check(
            "WF-05",
            VerificationStatus.FAILED,
            applicability=f"runtime call-trace guard: {_WF05_SCOPE_DESCRIPTION}",
            diagnostic=(
                "Unexpected monitored Python model/solver entry-point call(s) "
                "captured during verification: " + ", ".join(calls)
            ),
        )
    return _make_check(
        "WF-05",
        VerificationStatus.PASSED,
        applicability=f"runtime call-trace guard: {_WF05_SCOPE_DESCRIPTION}",
        diagnostic=(
            "No monitored Python builder/solver entry-point calls observed in the "
            "current thread during verification."
        ),
    )


class _CallTraceGuard:
    """Current-thread Python call-trace guard for monitored builder/solver calls.

    Uses ``sys.setprofile`` to observe Python ``call`` events in the current
    thread only; it does not patch, rebuild or solve any model. It preserves
    and chains to any previously installed profile hook and restores it on
    normal or exceptional exit. Calls in other threads, native extensions,
    subprocesses or unmonitored wrappers are outside this guard's scope.
    """

    _MONITORED_ENTRY_POINTS: frozenset[tuple[str, str]] = frozenset(
        {
            ("optimization.optimization_model", "build_optimization_model"),
            ("optimization.solver", "solve_stage"),
            ("optimization.solver", "solve_optimization"),
            ("pyomo.contrib.solver.common.persistent", "solve"),
            ("pyomo.contrib.solver.solvers.highs", "_solve"),
        }
    )

    def __init__(self, observed_calls: list[str]) -> None:
        self._observed_calls = observed_calls
        self._profile_callback = self._profile
        self._previous_profiles: list[Any] = []

    def _profile(self, frame: Any, event: str, arg: Any) -> None:
        if event == "call":
            module = frame.f_globals.get("__name__", "")
            function = frame.f_code.co_name
            if (module, function) in self._MONITORED_ENTRY_POINTS:
                self._observed_calls.append(f"{module}.{function}")
        previous = (
            self._previous_profiles[-1] if self._previous_profiles else None
        )
        if previous is not None and previous is not self._profile_callback:
            previous(frame, event, arg)

    def __enter__(self) -> "_CallTraceGuard":
        self._previous_profiles.append(sys.getprofile())
        sys.setprofile(self._profile_callback)
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        previous = (
            self._previous_profiles.pop() if self._previous_profiles else None
        )
        sys.setprofile(previous)


def _numeric_check(
    check_id: str,
    residual_values: Sequence[float | None],
    tolerance: float | None,
    time_indices: Sequence[int],
    *,
    tolerance_label: str,
    applicability: str | None = None,
) -> CheckResult:
    if tolerance is None:
        return _not_run(check_id, tolerance_label, applicability=applicability)
    values = tuple(float(v) if v is not None else None for v in residual_values)
    failed = tuple(
        index
        for index, value in zip(time_indices, values)
        if value is not None and abs(value) > tolerance
    )
    status = VerificationStatus.FAILED if failed else VerificationStatus.PASSED
    return _make_check(
        check_id,
        status,
        tolerance=tolerance,
        residuals=values,
        failed_intervals=failed,
        applicability=applicability,
        diagnostic=(
            f"Residual exceeds tolerance {tolerance} at interval(s): "
            + ", ".join(str(index) for index in failed)
            if failed
            else None
        ),
    )


_MISSING = object()


def _cost_component_reference_check(
    check_id: str,
    *,
    computed_intervals: Sequence[float],
    computed_total: float,
    processed_results: ProcessedOptimizationResults | None,
    interval_field: str,
    summary_field: str,
    tolerance: float | None,
    time_indices: Sequence[int],
) -> CheckResult:
    """Reconcile an independently recomputed cost component with processed reference data.

    OBJ-01/OBJ-02 require an external processed interval/summary reference. A
    missing processed reference or genuinely unavailable field is NOT_RUN;
    malformed interval rows, malformed structures and invalid reference values
    are FAILED; no synthetic self-comparison residual is ever produced.
    """
    tolerance_label = "optimization.validation_residual_tolerance_rm"
    if tolerance is None:
        return _not_run(
            check_id,
            tolerance_label,
            applicability="requires processed independent cost reference and RM tolerance",
        )
    if processed_results is None:
        return _make_check(
            check_id,
            VerificationStatus.NOT_RUN,
            tolerance=tolerance,
            applicability="requires processed interval and summary cost reference",
            diagnostic=(
                "No independent processed_results reference supplied; "
                "OBJ check cannot run without an external cost reference"
            ),
        )
    if not hasattr(processed_results, "intervals") or not hasattr(
        processed_results, "summary"
    ):
        return _make_check(
            check_id,
            VerificationStatus.FAILED,
            tolerance=tolerance,
            applicability="requires processed interval and summary cost reference",
            diagnostic="Malformed processed_results reference object: missing intervals/summary",
        )
    processed_intervals = processed_results.intervals
    try:
        interval_count = len(processed_intervals)
    except TypeError:
        return _make_check(
            check_id,
            VerificationStatus.FAILED,
            tolerance=tolerance,
            applicability="requires processed interval and summary cost reference",
            diagnostic="Malformed processed_results.intervals is not a sequence",
        )
    if interval_count != len(time_indices):
        return _make_check(
            check_id,
            VerificationStatus.FAILED,
            tolerance=tolerance,
            applicability="processed interval/summary reference reconciliation",
            diagnostic=(
                f"Malformed processed reference: {interval_count} intervals "
                f"for {len(time_indices)} model intervals"
            ),
        )
    summary = processed_results.summary
    if not isinstance(summary, Mapping):
        return _make_check(
            check_id,
            VerificationStatus.FAILED,
            tolerance=tolerance,
            applicability="processed interval/summary reference reconciliation",
            diagnostic="Malformed processed_results.summary is not a mapping",
        )

    missing_fields: list[str] = []
    invalid_fields: list[str] = []
    malformed_rows: list[int] = []
    interval_refs: list[float] = []
    for index, row in enumerate(processed_intervals):
        if isinstance(row, Mapping):
            value = row.get(interval_field, _MISSING)
        else:
            try:
                value = getattr(row, interval_field)
            except (AttributeError, TypeError):
                malformed_rows.append(index)
                continue
        label = f"intervals[{index}].{interval_field}"
        if value is _MISSING or value is None:
            missing_fields.append(label)
            continue
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(float(value))
            or float(value) < 0
        ):
            invalid_fields.append(label)
            continue
        interval_refs.append(float(value))

    cost_summary = summary.get("cost_rm", _MISSING)
    summary_value: Any = _MISSING
    if cost_summary is _MISSING:
        missing_fields.append("summary.cost_rm")
    elif not isinstance(cost_summary, Mapping):
        return _make_check(
            check_id,
            VerificationStatus.FAILED,
            tolerance=tolerance,
            applicability="processed interval/summary reference reconciliation",
            diagnostic="Malformed processed reference: summary.cost_rm is not a mapping",
        )
    else:
        summary_value = cost_summary.get(summary_field, _MISSING)
        if summary_value is _MISSING or summary_value is None:
            missing_fields.append(f"summary.cost_rm.{summary_field}")
        elif (
            isinstance(summary_value, bool)
            or not isinstance(summary_value, (int, float))
            or not math.isfinite(float(summary_value))
            or float(summary_value) < 0
        ):
            invalid_fields.append(f"summary.cost_rm.{summary_field}")
        else:
            summary_value = float(summary_value)

    if malformed_rows:
        return _make_check(
            check_id,
            VerificationStatus.FAILED,
            tolerance=tolerance,
            applicability="processed interval/summary reference reconciliation",
            diagnostic=(
                "Malformed interval reference row(s) at index: "
                + ", ".join(str(index) for index in malformed_rows)
            ),
        )
    if invalid_fields:
        return _make_check(
            check_id,
            VerificationStatus.FAILED,
            tolerance=tolerance,
            applicability="processed interval/summary reference reconciliation",
            diagnostic=(
                "Invalid/non-finite reference field(s): "
                + ", ".join(sorted(set(invalid_fields)))
            ),
        )
    if missing_fields:
        return _make_check(
            check_id,
            VerificationStatus.NOT_RUN,
            tolerance=tolerance,
            applicability="requires processed interval and summary cost reference",
            diagnostic=(
                "Missing independent reference field(s): "
                + ", ".join(sorted(set(missing_fields)))
            ),
        )

    if len(interval_refs) != len(time_indices):
        # Defensive: only expected when an earlier missing/invalid field was
        # already returned; retain structured failure if reached.
        return _make_check(
            check_id,
            VerificationStatus.FAILED,
            tolerance=tolerance,
            applicability="processed interval/summary reference reconciliation",
            diagnostic="Incomplete independent processed cost reference",
        )

    interval_diffs = [
        abs(float(computed_intervals[i]) - interval_refs[i])
        for i in range(len(time_indices))
    ]
    summary_diff = abs(float(computed_total) - float(summary_value))
    failed_intervals = tuple(
        time_index
        for time_index, diff in zip(time_indices, interval_diffs, strict=True)
        if diff > tolerance
    )
    summary_failed = summary_diff > tolerance
    status = (
        VerificationStatus.FAILED
        if failed_intervals or summary_failed
        else VerificationStatus.PASSED
    )
    diagnostic = None
    if summary_failed:
        diagnostic = (
            f"Summary cost residual {summary_diff} exceeds tolerance {tolerance}"
        )
    description, unit, acceptance = _CHECK_SPECS[check_id]
    maximum_residual = max(
        max(interval_diffs) if interval_diffs else 0.0,
        summary_diff,
    )
    return CheckResult(
        check_id=check_id,
        description=description,
        status=status,
        unit=unit,
        tolerance=tolerance,
        residuals=tuple(interval_diffs),
        maximum_absolute_residual=maximum_residual,
        failed_intervals=failed_intervals,
        acceptance_condition=acceptance,
        applicability=(
            "processed interval/summary independent cost reference reconciliation"
        ),
        diagnostic=diagnostic,
    )


def _extract_numeric(element: Any, label: str) -> float:
    if isinstance(element, bool):
        raise VerificationError(f"{label} is a boolean, not a numeric value")
    if isinstance(element, (int, float)):
        number = float(element)
    else:
        raw = getattr(element, "value", None)
        if raw is None:
            raise VerificationError(f"{label} has no loaded value")
        if isinstance(raw, bool):
            raise VerificationError(f"{label} is a boolean, not a numeric value")
        try:
            number = float(raw)
        except (TypeError, ValueError) as exc:
            raise VerificationError(f"{label} is not numeric") from exc
    if not math.isfinite(number):
        raise VerificationError(f"{label} is not finite")
    return number


def _read_scalar(model: Any, name: str) -> float:
    component = getattr(model, name, None)
    if component is None:
        raise VerificationError(f"Solved model is missing parameter '{name}'")
    return _extract_numeric(component, f"Solved model parameter '{name}'")


def _read_series(
    model: Any,
    name: str,
    time_indices: Sequence[int],
    *,
    element_kind: str = "value",
    allow_fixed_zero: bool = False,
) -> tuple[float, ...]:
    component = getattr(model, name, None)
    if component is None:
        raise VerificationError(f"Solved model is missing required component '{name}'")
    values: list[float] = []
    for time_index in time_indices:
        try:
            element = component[time_index]
        except (KeyError, IndexError, TypeError) as exc:
            raise VerificationError(
                f"Solved model component '{name}' has no index {time_index}"
            ) from exc
        try:
            values.append(
                _extract_numeric(element, f"Solved model value '{name}[{time_index}]'")
            )
        except VerificationError:
            if (
                allow_fixed_zero
                and getattr(element, "value", None) is None
                and getattr(element, "bounds", None) == (0, 0)
            ):
                values.append(0.0)
            else:
                raise
    return tuple(values)


def _component_names(model: Any) -> frozenset[str]:
    names: set[str] = set()
    try:
        for component in model.component_objects():
            name = getattr(component, "name", None)
            if isinstance(name, str):
                names.add(name)
    except Exception:
        pass
    return frozenset(names)


def _read_model_snapshot(model: Any, config: Mapping[str, Any]) -> DispatchSnapshot:
    if not hasattr(model, "T"):
        raise VerificationError("Solved model is missing time set 'T'")
    try:
        time_indices = tuple(sorted(int(t) for t in model.T))
    except Exception as exc:
        raise VerificationError(f"Unable to read solved model time set: {exc}") from exc
    if not time_indices:
        raise VerificationError("Solved model time set is empty")

    delta_t_hours = _read_scalar(model, "delta_t_hours")
    names = _component_names(model)
    battery_enabled = bool(config["battery"]["enabled"])

    building_load = _read_series(model, "building_load_kw", time_indices)
    pv_available = _read_series(model, "pv_available_kw", time_indices)
    grid_tariff = _read_series(model, "grid_tariff_rm_per_kwh", time_indices)
    pv_to_load = _read_series(model, "pv_to_load_kw", time_indices)
    pv_to_battery = _read_series(
        model,
        "pv_to_battery_kw",
        time_indices,
        allow_fixed_zero=not battery_enabled,
    )
    pv_curtailed = _read_series(model, "pv_curtailed_kw", time_indices)
    grid_import = _read_series(model, "grid_import_kw", time_indices)
    battery_charge = _read_series(
        model,
        "battery_charge_kw",
        time_indices,
        allow_fixed_zero=not battery_enabled,
    )
    battery_discharge = _read_series(
        model,
        "battery_discharge_kw",
        time_indices,
        allow_fixed_zero=not battery_enabled,
    )
    grid_max = _read_scalar(model, "grid_maximum_import_power_kw")
    degradation_cost = _read_scalar(model, "battery_degradation_cost_rm_per_kwh")

    has_soc = "battery_soc_kwh" in names or hasattr(model, "battery_soc_kwh")
    has_mode = "battery_mode" in names or hasattr(model, "battery_mode")
    has_terminal = (
        "terminal_soc_constraint" in names
        or hasattr(model, "terminal_soc_constraint")
    )

    if battery_enabled:
        soc = _read_series(model, "battery_soc_kwh", time_indices)
        mode = _read_series(model, "battery_mode", time_indices)
        initial_soc = _read_scalar(model, "battery_initial_soc_kwh")
        max_charge = _read_scalar(model, "battery_maximum_charge_power_kw")
        max_discharge = _read_scalar(model, "battery_maximum_discharge_power_kw")
        eta_c = _read_scalar(model, "battery_charging_efficiency")
        eta_d = _read_scalar(model, "battery_discharging_efficiency")
    else:
        soc = None
        mode = None
        initial_soc = None
        max_charge = None
        max_discharge = None
        eta_c = None
        eta_d = None

    return DispatchSnapshot(
        time_indices=time_indices,
        component_names=names,
        delta_t_hours=delta_t_hours,
        building_load_kw=building_load,
        pv_available_kw=pv_available,
        grid_tariff_rm_per_kwh=grid_tariff,
        pv_to_load_kw=pv_to_load,
        pv_to_battery_kw=pv_to_battery,
        pv_curtailed_kw=pv_curtailed,
        grid_import_kw=grid_import,
        battery_charge_kw=battery_charge,
        battery_discharge_kw=battery_discharge,
        battery_soc_kwh=soc,
        battery_mode=mode,
        battery_initial_soc_kwh=initial_soc,
        battery_maximum_charge_power_kw=max_charge,
        battery_maximum_discharge_power_kw=max_discharge,
        battery_charging_efficiency=eta_c,
        battery_discharging_efficiency=eta_d,
        grid_maximum_import_power_kw=grid_max,
        battery_degradation_cost_rm_per_kwh=degradation_cost,
        has_soc_component=has_soc,
        has_mode_component=has_mode,
        has_terminal_soc_constraint=has_terminal,
    )


def _validate_eligibility(solve_result: Any) -> AcceptedSolution:
    if not isinstance(solve_result, OptimizationSolveResult):
        raise VerificationEligibilityError(
            "solve_result must be an OptimizationSolveResult"
        )
    if (
        solve_result.outcome == RunOutcome.NO_VALID_DISPATCH
        or not solve_result.valid_dispatch_available
    ):
        raise VerificationEligibilityError(
            "No valid dispatch is available for verification "
            f"(outcome={solve_result.outcome.value})"
        )
    accepted = solve_result.accepted_solution
    if not isinstance(accepted, AcceptedSolution):
        raise VerificationEligibilityError(
            "Accepted solve result has no accepted_solution model handoff"
        )
    if accepted.outcome != solve_result.outcome:
        raise VerificationEligibilityError(
            "accepted_solution.outcome does not match solve_result.outcome"
        )
    if accepted.stage != solve_result.selected_stage:
        raise VerificationEligibilityError(
            "accepted_solution.stage does not match solve_result.selected_stage"
        )
    expected_stage = (
        "curtailment"
        if solve_result.outcome == RunOutcome.OPTIMAL_TWO_STAGE
        else "primary"
    )
    if accepted.stage != expected_stage:
        raise VerificationEligibilityError(
            f"outcome {solve_result.outcome.value} requires accepted stage "
            f"{expected_stage!r}, got {accepted.stage!r}"
        )
    if (
        not isinstance(accepted.stage_result, StageSolveResult)
        or not accepted.stage_result.accepted
        or accepted.stage_result.status != SolveStatus.OPTIMAL
    ):
        raise VerificationEligibilityError(
            "accepted_solution.stage_result must be an accepted OPTIMAL result"
        )
    if accepted.model is None:
        raise VerificationEligibilityError("accepted_solution.model is missing")
    return accepted


def _tolerance_map(config: Mapping[str, Any], snapshot: DispatchSnapshot | None) -> dict[str, Any]:
    opt = config["optimization"]
    kw = opt.get("validation_residual_tolerance_kw")
    kwh_state = opt.get("validation_residual_tolerance_kwh")
    kwh_aggregate = opt.get("validation_residual_tolerance_kwh_aggregate")
    rm = opt.get("validation_residual_tolerance_rm")
    kw_value = float(kw) if kw is not None else None
    derived = (
        kw_value * snapshot.delta_t_hours
        if kw_value is not None and snapshot is not None
        else None
    )
    return {
        "validation_residual_tolerance_kw": kw_value,
        "validation_residual_tolerance_kwh": (
            float(kwh_state) if kwh_state is not None else None
        ),
        "validation_residual_tolerance_kwh_aggregate": (
            float(kwh_aggregate) if kwh_aggregate is not None else None
        ),
        "validation_residual_tolerance_rm": (
            float(rm) if rm is not None else None
        ),
        "derived_kwh_interval": derived,
        "stage2_objective_tolerance_rm": (
            float(opt.get("stage2_objective_tolerance_rm"))
            if opt.get("stage2_objective_tolerance_rm") is not None
            else None
        ),
        "solver_feasibility_tolerance": (
            float(opt.get("solver_feasibility_tolerance"))
            if opt.get("solver_feasibility_tolerance") is not None
            else None
        ),
        "solver_tolerance_config": None,
    }


def _base_report(
    *,
    checks: Sequence[CheckResult],
    tolerances: Mapping[str, Any],
    workflow: Mapping[str, Any],
    recomputed: Mapping[str, Any],
    extra_diagnostics: Sequence[str] = (),
) -> VerificationReport:
    failed = tuple(c.check_id for c in checks if c.status == VerificationStatus.FAILED)
    if failed:
        overall = VerificationStatus.FAILED
    elif any(c.status == VerificationStatus.NOT_RUN for c in checks):
        overall = VerificationStatus.NOT_RUN
    else:
        overall = VerificationStatus.PASSED

    by_unit: dict[str, float | None] = {}
    for check in checks:
        if check.unit in ("status", "dimensionless", "mixed", "calls"):
            continue
        current = by_unit.get(check.unit)
        value = check.maximum_absolute_residual
        if value is None:
            by_unit.setdefault(check.unit, current)
        elif current is None or value > current:
            by_unit[check.unit] = value

    diagnostics: list[str] = []
    for check in checks:
        if check.diagnostic and check.status != VerificationStatus.PASSED:
            diagnostics.append(f"{check.check_id}: {check.diagnostic}")
    diagnostics.extend(extra_diagnostics)

    return VerificationReport(
        verification_status=overall,
        checks=tuple(checks),
        tolerances=dict(tolerances),
        maximum_absolute_residual_by_unit=by_unit,
        failed_constraints=failed,
        diagnostics=tuple(dict.fromkeys(diagnostics)),
        workflow=dict(workflow),
        recomputed=dict(recomputed),
    )


def _failure_report(
    solve_result: OptimizationSolveResult,
    *,
    tolerances: Mapping[str, Any],
    workflow: Mapping[str, Any],
    recomputed: Mapping[str, Any],
    failed_check_id: str,
    diagnostic: str,
    observed_calls: Sequence[str] = (),
) -> VerificationReport:
    checks: list[CheckResult] = []
    for check_id in _CHECK_ORDER:
        if check_id == failed_check_id:
            checks.append(
                _make_check(
                    check_id,
                    VerificationStatus.FAILED,
                    diagnostic=diagnostic,
                )
            )
        elif check_id == "WF-05":
            checks.append(_wf05_check(observed_calls))
        elif check_id in ("WF-01", "WF-02"):
            checks.append(
                _make_check(
                    check_id,
                    VerificationStatus.PASSED,
                    applicability="eligible accepted solution",
                )
            )
        else:
            checks.append(
                _make_check(
                    check_id,
                    VerificationStatus.NOT_RUN,
                    diagnostic=f"not evaluated because {failed_check_id} failed: {diagnostic}",
                )
            )
    return _base_report(
        checks=checks,
        tolerances=tolerances,
        workflow=workflow,
        recomputed=recomputed,
    )


def _stage_summary(stage: StageSolveResult | None) -> dict[str, Any] | None:
    if stage is None:
        return None
    return {
        "stage": stage.stage,
        "status": stage.status.value,
        "accepted": stage.accepted,
        "termination_condition": stage.termination_condition,
        "objective_value": stage.objective_value,
        "runtime_seconds": stage.runtime_seconds,
        "solution_loaded": stage.solution_loaded,
    }


def _workflow_summary(solve_result: OptimizationSolveResult) -> dict[str, Any]:
    return {
        "outcome": solve_result.outcome.value,
        "selected_stage": solve_result.selected_stage,
        "fallback_used": solve_result.fallback_used,
        "complete": solve_result.complete,
        "two_stage_complete": solve_result.two_stage_complete,
        "valid_dispatch_available": solve_result.valid_dispatch_available,
        "stage2_skipped_reason": solve_result.stage2_skipped_reason,
        "stage2_failure_kind": (
            solve_result.stage2_failure_kind.value
            if solve_result.stage2_failure_kind is not None
            else None
        ),
        "stage2_failure_message": solve_result.stage2_failure_message,
        "stage1": _stage_summary(solve_result.stage1),
        "stage2": _stage_summary(solve_result.stage2),
    }


def _check_workflow_04(
    snapshot: DispatchSnapshot,
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
) -> tuple[CheckResult, list[str]]:
    errors: list[str] = []
    if len(snapshot.time_indices) != EXPECTED_INTERVAL_COUNT:
        errors.append(
            f"expected {EXPECTED_INTERVAL_COUNT} intervals, got {len(snapshot.time_indices)}"
        )
    if snapshot.time_indices != tuple(range(1, EXPECTED_INTERVAL_COUNT + 1)):
        errors.append("model time indices must be contiguous 1..24")
    if len(intervals) != len(snapshot.time_indices):
        errors.append(
            f"invalid interval count: {len(intervals)} validated intervals for "
            f"{len(snapshot.time_indices)} model intervals"
        )
    expected_dt = float(config["simulation"]["interval_minutes"]) / 60.0
    if snapshot.delta_t_hours != expected_dt:
        errors.append(
            f"delta_t_hours {snapshot.delta_t_hours!r} does not match "
            f"simulation interval_minutes {config['simulation']['interval_minutes']!r}"
        )
    if len(intervals) == len(snapshot.time_indices):
        for t, interval in zip(snapshot.time_indices, intervals, strict=True):
            expected = (
                ("building_load_kw", snapshot.building_load_kw[t - 1], interval.building_load_kw),
                ("pv_available_kw", snapshot.pv_available_kw[t - 1], interval.pv_available_kw),
                (
                    "grid_tariff_rm_per_kwh",
                    snapshot.grid_tariff_rm_per_kwh[t - 1],
                    interval.grid_tariff_rm_per_kwh,
                ),
            )
            for name, model_value, input_value in expected:
                if model_value != input_value:
                    errors.append(
                        f"{name}[{t}] model value {model_value} does not match "
                        f"validated interval {input_value}"
                    )
    if snapshot.grid_maximum_import_power_kw != float(
        config["grid"]["maximum_import_power_kw"]
    ):
        errors.append(
            "grid_maximum_import_power_kw does not match grid.maximum_import_power_kw"
        )
    if bool(config["battery"]["enabled"]):
        battery = config["battery"]
        checks = (
            ("battery_initial_soc_kwh", snapshot.battery_initial_soc_kwh, battery["initial_soc_kwh"]),
            (
                "battery_maximum_charge_power_kw",
                snapshot.battery_maximum_charge_power_kw,
                battery["maximum_charge_power_kw"],
            ),
            (
                "battery_maximum_discharge_power_kw",
                snapshot.battery_maximum_discharge_power_kw,
                battery["maximum_discharge_power_kw"],
            ),
            (
                "battery_charging_efficiency",
                snapshot.battery_charging_efficiency,
                battery["charging_efficiency"],
            ),
            (
                "battery_discharging_efficiency",
                snapshot.battery_discharging_efficiency,
                battery["discharging_efficiency"],
            ),
            (
                "battery_degradation_cost_rm_per_kwh",
                snapshot.battery_degradation_cost_rm_per_kwh,
                battery["degradation_cost_rm_per_kwh"],
            ),
        )
        for name, model_value, config_value in checks:
            if model_value != float(config_value):
                errors.append(f"{name} does not match configured value {config_value}")
    else:
        if snapshot.battery_degradation_cost_rm_per_kwh != 0.0:
            errors.append(
                "battery_degradation_cost_rm_per_kwh must be 0.0 when battery disabled"
            )
    status = VerificationStatus.FAILED if errors else VerificationStatus.PASSED
    return (
        _make_check(
            "WF-04",
            status,
            diagnostic="; ".join(errors) if errors else None,
        ),
        errors,
    )


def _check_workflow_06(solve_result: OptimizationSolveResult) -> CheckResult:
    if solve_result.outcome != RunOutcome.OPTIMAL_TWO_STAGE:
        return _not_applicable(
            "WF-06", "not an OPTIMAL_TWO_STAGE workflow"
        )
    errors: list[str] = []
    if solve_result.selected_stage != "curtailment":
        errors.append("selected_stage must be 'curtailment'")
    if solve_result.fallback_used:
        errors.append("fallback_used must be false")
    if not solve_result.complete:
        errors.append("complete must be true")
    if not solve_result.two_stage_complete:
        errors.append("two_stage_complete must be true")
    if not solve_result.valid_dispatch_available:
        errors.append("valid_dispatch_available must be true")
    if solve_result.stage2_failure_kind is not None:
        errors.append("stage2_failure_kind must be null")
    if solve_result.stage2_failure_message is not None:
        errors.append("stage2_failure_message must be null")
    if solve_result.stage2_skipped_reason is not None:
        errors.append("stage2_skipped_reason must be null")
    stage1 = solve_result.stage1
    stage2 = solve_result.stage2
    if (
        not isinstance(stage1, StageSolveResult)
        or stage1.stage != "primary"
        or not stage1.accepted
        or stage1.status != SolveStatus.OPTIMAL
    ):
        errors.append("stage1 must be accepted OPTIMAL primary stage")
    if (
        not isinstance(stage2, StageSolveResult)
        or stage2.stage != "curtailment"
        or not stage2.accepted
        or stage2.status != SolveStatus.OPTIMAL
    ):
        errors.append("stage2 must be accepted OPTIMAL curtailment stage")
    accepted = solve_result.accepted_solution
    if (
        not isinstance(accepted, AcceptedSolution)
        or accepted.outcome != solve_result.outcome
        or accepted.stage != "curtailment"
    ):
        errors.append("accepted_solution must be two-stage curtailment handoff")
    return _make_check(
        "WF-06",
        VerificationStatus.FAILED if errors else VerificationStatus.PASSED,
        diagnostic="; ".join(errors) if errors else None,
    )


def _check_workflow_07(solve_result: OptimizationSolveResult) -> CheckResult:
    if solve_result.outcome != RunOutcome.OPTIMAL_TWO_STAGE:
        return _make_check(
            "WF-07",
            VerificationStatus.NOT_APPLICABLE,
            applicability="two-stage objective metadata check only; primary-stage objective checked in OBJ-03",
        )
    errors: list[str] = []
    stage1 = solve_result.stage1
    stage2 = solve_result.stage2
    if not isinstance(stage1, StageSolveResult):
        errors.append("stage1 metadata missing")
    else:
        if not stage1.accepted or stage1.status != SolveStatus.OPTIMAL:
            errors.append("stage1 not accepted OPTIMAL")
        objective = stage1.objective_value
        if (
            objective is None
            or isinstance(objective, bool)
            or not isinstance(objective, (int, float))
            or not math.isfinite(float(objective))
            or float(objective) < 0
        ):
            errors.append("stage1.objective_value must be finite non-negative [RM]")
    if not isinstance(stage2, StageSolveResult):
        errors.append("stage2 metadata missing")
    else:
        if not stage2.accepted or stage2.status != SolveStatus.OPTIMAL:
            errors.append("stage2 not accepted OPTIMAL")
        objective = stage2.objective_value
        if (
            objective is None
            or isinstance(objective, bool)
            or not isinstance(objective, (int, float))
            or not math.isfinite(float(objective))
        ):
            errors.append("stage2.objective_value must be finite [kWh]")
    return _make_check(
        "WF-07",
        VerificationStatus.FAILED if errors else VerificationStatus.PASSED,
        diagnostic="; ".join(errors) if errors else None,
    )


def _evaluate_checks(
    solve_result: OptimizationSolveResult,
    snapshot: DispatchSnapshot,
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    tolerances: Mapping[str, Any],
    processed_results: ProcessedOptimizationResults | None,
    observed_calls: Sequence[str] = (),
) -> list[CheckResult]:
    checks: list[CheckResult] = []
    n = len(snapshot.time_indices)
    time_indices = snapshot.time_indices
    dt = snapshot.delta_t_hours
    kw_tol = tolerances["validation_residual_tolerance_kw"]
    kwh_state_tol = tolerances["validation_residual_tolerance_kwh"]
    kwh_agg_tol = tolerances["validation_residual_tolerance_kwh_aggregate"]
    rm_tol = tolerances["validation_residual_tolerance_rm"]
    derived_interval_tol = tolerances["derived_kwh_interval"]
    battery_enabled = bool(config["battery"]["enabled"])
    battery = config["battery"]
    simulation = config["simulation"]

    checks.append(
        _make_check(
            "WF-01",
            VerificationStatus.PASSED,
            applicability="eligible accepted solution",
        )
    )
    checks.append(
        _make_check(
            "WF-02",
            VerificationStatus.PASSED,
            applicability="outcome-to-stage mapping validated",
        )
    )
    checks.append(
        _make_check(
            "WF-03",
            VerificationStatus.PASSED,
            applicability="all required solved values loaded and finite",
        )
    )
    wf04, wf04_errors = _check_workflow_04(snapshot, intervals, config)
    checks.append(wf04)
    checks.append(_check_workflow_06(solve_result))
    checks.append(_check_workflow_07(solve_result))

    # Physical arrays (time order matches time_indices).
    load = snapshot.building_load_kw
    pv_avail = snapshot.pv_available_kw
    pv_load = snapshot.pv_to_load_kw
    pv_batt = snapshot.pv_to_battery_kw
    pv_curt = snapshot.pv_curtailed_kw
    grid = snapshot.grid_import_kw
    charge = snapshot.battery_charge_kw
    discharge = snapshot.battery_discharge_kw

    eb01 = _numeric_check(
        "EB-01",
        [
            pv_load[i] + pv_batt[i] + grid[i] + discharge[i] - load[i] - charge[i]
            for i in range(n)
        ],
        kw_tol,
        time_indices,
        tolerance_label="optimization.validation_residual_tolerance_kw",
        applicability="approved MR-01 balance including PV-to-battery",
    )
    checks.append(eb01)

    pv01 = _numeric_check(
        "PV-01",
        [
            pv_load[i] + pv_batt[i] + pv_curt[i] - pv_avail[i]
            for i in range(n)
        ],
        kw_tol,
        time_indices,
        tolerance_label="optimization.validation_residual_tolerance_kw",
    )
    checks.append(pv01)
    checks.append(
        _numeric_check(
            "PV-02",
            [
                pv_load[i] - min(load[i], pv_avail[i])
                for i in range(n)
            ],
            kw_tol,
            time_indices,
            tolerance_label="optimization.validation_residual_tolerance_kw",
        )
    )
    checks.append(
        _numeric_check(
            "PV-03",
            [
                max(0.0, pv_batt[i] - max(0.0, pv_avail[i] - load[i]))
                for i in range(n)
            ],
            kw_tol,
            time_indices,
            tolerance_label="optimization.validation_residual_tolerance_kw",
        )
    )
    sc01 = _numeric_check(
        "SC-01",
        [charge[i] - pv_batt[i] for i in range(n)],
        kw_tol,
        time_indices,
        tolerance_label="optimization.validation_residual_tolerance_kw",
    )
    checks.append(sc01)
    surplus_intervals = [i for i in range(n) if pv_avail[i] >= load[i]]
    if not surplus_intervals:
        checks.append(_not_applicable("SC-02", "no interval with PVavail >= load"))
    else:
        sc02_residuals: list[float | None] = []
        for i in range(n):
            if pv_avail[i] >= load[i]:
                sc02_residuals.append(max(0.0, grid[i], discharge[i]))
            else:
                sc02_residuals.append(None)
        checks.append(
            _numeric_check(
                "SC-02",
                sc02_residuals,
                kw_tol,
                time_indices,
                tolerance_label="optimization.validation_residual_tolerance_kw",
                applicability="intervals where PVavail >= building load",
            )
        )
    checks.append(
        _numeric_check(
            "NG-01",
            [
                max(
                    0.0,
                    -pv_load[i],
                    -pv_batt[i],
                    -pv_curt[i],
                    -grid[i],
                    -charge[i],
                    -discharge[i],
                )
                for i in range(n)
            ],
            kw_tol,
            time_indices,
            tolerance_label="optimization.validation_residual_tolerance_kw",
        )
    )
    if sc01.status == VerificationStatus.PASSED:
        checks.append(
            _numeric_check(
                "EB-02",
                [
                    pv_load[i] + grid[i] + discharge[i] - load[i]
                    for i in range(n)
                ],
                kw_tol,
                time_indices,
                tolerance_label="optimization.validation_residual_tolerance_kw",
                applicability="diagnostic valid because SC-01 PASSED",
            )
        )
    else:
        checks.append(
            _not_applicable(
                "EB-02",
                "simplified diagnostic requires SC-01 PASSED",
            )
        )

    max_ac = config["solar"].get("max_ac_output_kw")
    if max_ac is None:
        checks.append(_not_applicable("PV-04", "solar.max_ac_output_kw is null"))
    else:
        max_ac_value = float(max_ac)
        checks.append(
            _numeric_check(
                "PV-04",
                [
                    max(0.0, pv_load[i] + pv_batt[i] - max_ac_value)
                    for i in range(n)
                ],
                kw_tol,
                time_indices,
                tolerance_label="optimization.validation_residual_tolerance_kw",
                applicability=(
                    "mathematical optional PV inverter limit check; "
                    "R-07/D-08 remain deferred"
                ),
            )
        )

    checks.append(
        _numeric_check(
            "GR-01",
            [max(0.0, -grid[i]) for i in range(n)],
            kw_tol,
            time_indices,
            tolerance_label="optimization.validation_residual_tolerance_kw",
        )
    )
    checks.append(
        _numeric_check(
            "GR-02",
            [
                max(0.0, grid[i] - snapshot.grid_maximum_import_power_kw)
                for i in range(n)
            ],
            kw_tol,
            time_indices,
            tolerance_label="optimization.validation_residual_tolerance_kw",
        )
    )
    export_enabled = config["grid"].get("export_enabled")
    export_names = [
        name
        for name in snapshot.component_names
        if "export" in name.lower()
    ]
    gr03_ok = export_enabled is False and not export_names
    checks.append(
        _make_check(
            "GR-03",
            VerificationStatus.PASSED if gr03_ok else VerificationStatus.FAILED,
            applicability="structural absence of grid export variable",
            diagnostic=(
                None
                if gr03_ok
                else "grid.export_enabled must be false and no export variable may exist"
            ),
        )
    )
    grid_charge_names = [
        name
        for name in snapshot.component_names
        if "grid_charge" in name.lower() or "grid_to_battery" in name.lower()
    ]
    pv03 = next(c for c in checks if c.check_id == "PV-03")
    dep_statuses = [eb01.status, pv03.status, sc01.status]
    if grid_charge_names:
        gr04_status = VerificationStatus.FAILED
        gr04_diag = f"unexpected grid charging component: {', '.join(grid_charge_names)}"
    elif any(s == VerificationStatus.FAILED for s in dep_statuses):
        gr04_status = VerificationStatus.FAILED
        gr04_diag = "dependent EB-01/PV-03/SC-01 check failed"
    elif any(s == VerificationStatus.NOT_RUN for s in dep_statuses):
        gr04_status = VerificationStatus.NOT_RUN
        gr04_diag = "dependent EB-01/PV-03/SC-01 check is NOT_RUN"
    else:
        gr04_status = VerificationStatus.PASSED
        gr04_diag = None
    checks.append(
        _make_check(
            "GR-04",
            gr04_status,
            applicability="derived no-grid-charging path check",
            diagnostic=gr04_diag,
        )
    )

    # SOC-01 exact config relation and SOC/battery checks.
    if not battery_enabled:
        checks.append(_not_applicable("SOC-01", "battery disabled"))
        checks.append(_not_applicable("SOC-02", "battery disabled"))
        checks.append(_not_applicable("SOC-03", "battery disabled"))
        checks.append(_not_applicable("BAT-01", "battery disabled"))
        checks.append(_not_applicable("BAT-02", "battery disabled"))
        checks.append(_not_applicable("BAT-03", "battery disabled"))
        checks.append(_not_applicable("BAT-04", "battery disabled"))
        checks.append(_not_applicable("BAT-05", "battery disabled"))
        checks.append(
            _numeric_check(
                "BAT-06",
                [
                    max(
                        abs(pv_batt[i]),
                        abs(charge[i]),
                        abs(discharge[i]),
                    )
                    for i in range(n)
                ],
                kw_tol,
                time_indices,
                tolerance_label="optimization.validation_residual_tolerance_kw",
                applicability="battery disabled fixed-zero flows",
            )
        )
        structural_ok = (
            snapshot.battery_soc_kwh is None
            and snapshot.battery_mode is None
            and not snapshot.has_soc_component
            and not snapshot.has_mode_component
            and not snapshot.has_terminal_soc_constraint
        )
        proc_soc_ok = True
        if processed_results is not None:
            proc_intervals = getattr(processed_results, "intervals", _MISSING)
            try:
                proc_rows = list(proc_intervals)
            except TypeError:
                proc_soc_ok = False
                proc_rows = []
            if not proc_soc_ok:
                pass
            else:
                for row in proc_rows:
                    if (
                        getattr(row, "battery_soc_kwh", None) is not None
                        or getattr(row, "battery_soc_percent", None) is not None
                    ):
                        proc_soc_ok = False
                        break
        checks.append(
            _make_check(
                "BAT-07",
                VerificationStatus.PASSED
                if structural_ok and proc_soc_ok
                else VerificationStatus.FAILED,
                applicability="battery disabled structural/null reporting",
                diagnostic=(
                    None
                    if structural_ok and proc_soc_ok
                    else "disabled battery must omit SOC/mode/terminal components and report null SOC"
                ),
            )
        )
    else:
        e_min = float(battery["minimum_soc_kwh"])
        e_max = float(battery["maximum_soc_kwh"])
        e0 = float(battery["initial_soc_kwh"])
        soc01_violation = max(0.0, e_min - e0, e0 - e_max)
        checks.append(
            _make_check(
                "SOC-01",
                VerificationStatus.FAILED
                if soc01_violation != 0.0
                else VerificationStatus.PASSED,
                residuals=(soc01_violation,),
                failed_intervals=(),
                applicability="exact configuration initial SOC bounds",
                diagnostic=(
                    f"Scalar initial SOC configuration violation {soc01_violation} kWh"
                    if soc01_violation != 0.0
                    else None
                ),
            )
        )
        soc = snapshot.battery_soc_kwh
        mode = snapshot.battery_mode
        assert soc is not None and mode is not None
        eta_c = snapshot.battery_charging_efficiency
        eta_d = snapshot.battery_discharging_efficiency
        initial = snapshot.battery_initial_soc_kwh
        max_charge = snapshot.battery_maximum_charge_power_kw
        max_discharge = snapshot.battery_maximum_discharge_power_kw
        assert (
            eta_c is not None
            and eta_d is not None
            and initial is not None
            and max_charge is not None
            and max_discharge is not None
        )
        if derived_interval_tol is None:
            checks.append(
                _not_run(
                    "SOC-02",
                    "optimization.validation_residual_tolerance_kw",
                    applicability="SOC transition uses derived tau_kW * delta_t",
                )
            )
        else:
            soc02_residuals = []
            for i in range(n):
                prev = initial if i == 0 else soc[i - 1]
                r = (
                    soc[i]
                    - prev
                    - eta_c * charge[i] * dt
                    + discharge[i] * dt / eta_d
                )
                soc02_residuals.append(r)
            checks.append(
                _numeric_check(
                    "SOC-02",
                    soc02_residuals,
                    derived_interval_tol,
                    time_indices,
                    tolerance_label="derived tau_kWh,interval from validation_residual_tolerance_kw",
                    applicability="per-interval SOC transition residual",
                )
            )
        soc03_residuals = [
            max(0.0, e_min - soc[i], soc[i] - e_max)
            for i in range(n)
        ]
        checks.append(
            _numeric_check(
                "SOC-03",
                soc03_residuals,
                kwh_state_tol,
                time_indices,
                tolerance_label="optimization.validation_residual_tolerance_kwh",
                applicability="stored-energy SOC bounds",
            )
        )
        checks.append(
            _numeric_check(
                "BAT-01",
                [max(0.0, charge[i] - max_charge * mode[i]) for i in range(n)],
                kw_tol,
                time_indices,
                tolerance_label="optimization.validation_residual_tolerance_kw",
            )
        )
        checks.append(
            _numeric_check(
                "BAT-02",
                [
                    max(0.0, discharge[i] - max_discharge * (1.0 - mode[i]))
                    for i in range(n)
                ],
                kw_tol,
                time_indices,
                tolerance_label="optimization.validation_residual_tolerance_kw",
            )
        )
        mode_residuals = [min(abs(mode[i]), abs(1.0 - mode[i])) for i in range(n)]
        failed_mode = tuple(
            idx
            for idx, value in zip(time_indices, mode_residuals)
            if value != 0.0
        )
        checks.append(
            _make_check(
                "BAT-03",
                VerificationStatus.FAILED if failed_mode else VerificationStatus.PASSED,
                tolerance=0.0,
                residuals=tuple(mode_residuals),
                failed_intervals=failed_mode,
                applicability="exact binary membership y_t in {0,1}",
                diagnostic=(
                    "battery_mode contains non-binary value(s)"
                    if failed_mode
                    else None
                ),
            )
        )
        checks.append(
            _numeric_check(
                "BAT-04",
                [min(charge[i], discharge[i]) for i in range(n)],
                kw_tol,
                time_indices,
                tolerance_label="optimization.validation_residual_tolerance_kw",
            )
        )
        policy = simulation["terminal_soc_policy"]
        last_soc = soc[-1]
        terminal_residuals: list[float | None] = [None] * (n - 1)
        if policy == "cyclic":
            r = abs(last_soc - initial)
        elif policy == "minimum":
            term_min = float(simulation["terminal_soc_minimum_kwh"])
            r = max(0.0, term_min - last_soc)
        else:
            term_target = float(simulation["terminal_soc_target_kwh"])
            r = abs(last_soc - term_target)
        terminal_residuals.append(r)
        checks.append(
            _numeric_check(
                "BAT-05",
                terminal_residuals,
                kwh_state_tol,
                time_indices,
                tolerance_label="optimization.validation_residual_tolerance_kwh",
                applicability=f"terminal SOC policy {policy!r}",
            )
        )
        checks.append(_not_applicable("BAT-06", "battery enabled"))
        checks.append(_not_applicable("BAT-07", "battery enabled"))

    # Objective and costs.
    grid_costs = [
        snapshot.grid_tariff_rm_per_kwh[i] * grid[i] * dt for i in range(n)
    ]
    deg_costs = [
        snapshot.battery_degradation_cost_rm_per_kwh
        * (charge[i] + discharge[i])
        * dt
        for i in range(n)
    ]
    z_primary_calc = sum(grid_costs) + sum(deg_costs)

    checks.append(
        _cost_component_reference_check(
            "OBJ-01",
            computed_intervals=grid_costs,
            computed_total=sum(grid_costs),
            processed_results=processed_results,
            interval_field="grid_cost_rm",
            summary_field="grid_import",
            tolerance=rm_tol,
            time_indices=time_indices,
        )
    )
    checks.append(
        _cost_component_reference_check(
            "OBJ-02",
            computed_intervals=deg_costs,
            computed_total=sum(deg_costs),
            processed_results=processed_results,
            interval_field="battery_degradation_cost_rm",
            summary_field="battery_degradation",
            tolerance=rm_tol,
            time_indices=time_indices,
        )
    )

    if solve_result.outcome == RunOutcome.OPTIMAL_TWO_STAGE:
        checks.append(
            _make_check(
                "OBJ-03",
                VerificationStatus.NOT_APPLICABLE,
                applicability=(
                    "Stage 2 solver objective is curtailment kWh; "
                    "no recorded Stage 2 primary-cost objective"
                ),
            )
        )
    else:
        p_rm = float(rm_tol) if rm_tol is not None else None
        if p_rm is None:
            checks.append(
                _not_run(
                    "OBJ-03",
                    "optimization.validation_residual_tolerance_rm",
                )
            )
        else:
            recorded = solve_result.stage1.objective_value if solve_result.stage1 else None
            if (
                recorded is None
                or isinstance(recorded, bool)
                or not isinstance(recorded, (int, float))
                or not math.isfinite(float(recorded))
            ):
                checks.append(
                    _make_check(
                        "OBJ-03",
                        VerificationStatus.FAILED,
                        tolerance=p_rm,
                        diagnostic="recorded Stage 1 primary solver objective is missing/non-finite",
                    )
                )
            else:
                residual = abs(z_primary_calc - float(recorded))
                malformed_processed: str | None = None
                if processed_results is not None:
                    summary = getattr(processed_results, "summary", _MISSING)
                    if not isinstance(summary, Mapping):
                        malformed_processed = "malformed processed_results.summary"
                    else:
                        cost_summary = summary.get("cost_rm", _MISSING)
                        if not isinstance(cost_summary, Mapping):
                            malformed_processed = "missing/invalid processed summary.cost_rm"
                        else:
                            summary_total = cost_summary.get("total_operating", _MISSING)
                            if (
                                summary_total is _MISSING
                                or summary_total is None
                                or isinstance(summary_total, bool)
                                or not isinstance(summary_total, (int, float))
                                or not math.isfinite(float(summary_total))
                                or float(summary_total) < 0
                            ):
                                malformed_processed = (
                                    "missing/invalid processed summary.cost_rm.total_operating"
                                )
                            else:
                                processed_res = abs(
                                    z_primary_calc - float(summary_total)
                                )
                                residual = max(residual, processed_res)
                if malformed_processed is not None:
                    checks.append(
                        _make_check(
                            "OBJ-03",
                            VerificationStatus.FAILED,
                            tolerance=p_rm,
                            diagnostic=malformed_processed,
                        )
                    )
                else:
                    checks.append(
                        _scalar_check(
                            "OBJ-03",
                            residual,
                            p_rm,
                            tolerance_label="optimization.validation_residual_tolerance_rm",
                            applicability="primary-stage cost vs recorded solver objective",
                            failure_subject="Primary solver-objective",
                        )
                    )

    if solve_result.outcome != RunOutcome.OPTIMAL_TWO_STAGE:
        checks.append(_not_applicable("OBJ-04", "not OPTIMAL_TWO_STAGE"))
    else:
        p_rm = float(rm_tol) if rm_tol is not None else None
        epsilon = tolerances["stage2_objective_tolerance_rm"]
        stage1 = solve_result.stage1
        z1 = stage1.objective_value if isinstance(stage1, StageSolveResult) else None
        if p_rm is None:
            checks.append(
                _not_run(
                    "OBJ-04",
                    "optimization.validation_residual_tolerance_rm",
                )
            )
        elif (
            epsilon is None
            or not math.isfinite(epsilon)
            or epsilon < 0
            or z1 is None
            or isinstance(z1, bool)
            or not isinstance(z1, (int, float))
            or not math.isfinite(float(z1))
            or float(z1) < 0
        ):
            checks.append(
                _make_check(
                    "OBJ-04",
                    VerificationStatus.NOT_RUN,
                    tolerance=p_rm,
                    diagnostic="epsilon or recorded Stage 1 optimum missing/invalid",
                )
            )
        else:
            violation = max(0.0, z_primary_calc - (float(z1) + epsilon))
            checks.append(
                _scalar_check(
                    "OBJ-04",
                    violation,
                    p_rm,
                    tolerance_label="optimization.validation_residual_tolerance_rm",
                    applicability="Stage 2 primary-cost limit vs Stage 1 optimum + epsilon",
                    failure_subject="Stage 2 primary-cost limit",
                )
            )

    z_curt = sum(pv_curt[i] * dt for i in range(n))
    if solve_result.outcome != RunOutcome.OPTIMAL_TWO_STAGE:
        checks.append(_not_applicable("OBJ-05", "not OPTIMAL_TWO_STAGE"))
    else:
        p_kwh = float(kwh_agg_tol) if kwh_agg_tol is not None else None
        stage2 = solve_result.stage2
        stage2_obj = stage2.objective_value if isinstance(stage2, StageSolveResult) else None
        if p_kwh is None:
            checks.append(
                _not_run(
                    "OBJ-05",
                    "optimization.validation_residual_tolerance_kwh_aggregate",
                )
            )
        elif (
            stage2_obj is None
            or isinstance(stage2_obj, bool)
            or not isinstance(stage2_obj, (int, float))
            or not math.isfinite(float(stage2_obj))
        ):
            checks.append(
                _make_check(
                    "OBJ-05",
                    VerificationStatus.NOT_RUN,
                    tolerance=p_kwh,
                    diagnostic="stage2 objective metadata missing/invalid",
                )
            )
        else:
            residual = abs(z_curt - float(stage2_obj))
            checks.append(
                _scalar_check(
                    "OBJ-05",
                    residual,
                    p_kwh,
                    tolerance_label="optimization.validation_residual_tolerance_kwh_aggregate",
                    applicability="Stage 2 curtailment objective reconciliation [kWh]",
                    failure_subject="Stage 2 curtailment solver-objective",
                )
            )

    obj_scope_ok = True
    obj_scope_diagnostic: str | None = None
    if processed_results is not None:
        summary = getattr(processed_results, "summary", _MISSING)
        if not isinstance(summary, Mapping):
            obj_scope_ok = False
            obj_scope_diagnostic = "malformed processed_results.summary"
        else:
            cost_summary = summary.get("cost_rm", _MISSING)
            if cost_summary is _MISSING or cost_summary is None:
                obj_scope_ok = False
                obj_scope_diagnostic = "missing processed summary.cost_rm mapping"
            elif not isinstance(cost_summary, Mapping):
                obj_scope_ok = False
                obj_scope_diagnostic = "malformed processed summary.cost_rm mapping"
            elif not set(cost_summary.keys()).issubset(
                {"grid_import", "battery_degradation", "total_operating"}
            ):
                obj_scope_ok = False
                obj_scope_diagnostic = "unexpected cost component present"
    checks.append(
        _make_check(
            "OBJ-06",
            VerificationStatus.PASSED if obj_scope_ok else VerificationStatus.FAILED,
            applicability="only grid import and battery degradation costs",
            diagnostic=obj_scope_diagnostic,
        )
    )

    # Daily aggregate energy totals.
    total_pv_load = sum(pv_load[i] * dt for i in range(n))
    total_pv_batt = sum(pv_batt[i] * dt for i in range(n))
    total_pv_curt = sum(pv_curt[i] * dt for i in range(n))
    total_pv_avail = sum(pv_avail[i] * dt for i in range(n))
    total_grid = sum(grid[i] * dt for i in range(n))
    total_charge = sum(charge[i] * dt for i in range(n))
    total_discharge = sum(discharge[i] * dt for i in range(n))
    total_load = sum(load[i] * dt for i in range(n))

    if processed_results is None:
        checks.append(
            _not_applicable(
                "EA-01",
                "no processed summary supplied for load/PV energy comparison",
            )
        )
    else:
        p_kwh = float(kwh_agg_tol) if kwh_agg_tol is not None else None
        if p_kwh is None:
            checks.append(
                _not_run(
                    "EA-01",
                    "optimization.validation_residual_tolerance_kwh_aggregate",
                )
            )
        else:
            summary = getattr(processed_results, "summary", _MISSING)
            if not isinstance(summary, Mapping):
                checks.append(
                    _make_check(
                        "EA-01",
                        VerificationStatus.FAILED,
                        tolerance=p_kwh,
                        diagnostic="malformed processed_results.summary mapping",
                    )
                )
            else:
                summary_energy = summary.get("energy_kwh", _MISSING)
                if not isinstance(summary_energy, Mapping):
                    checks.append(
                        _make_check(
                            "EA-01",
                            VerificationStatus.FAILED,
                            tolerance=p_kwh,
                            diagnostic="missing/invalid processed summary.energy_kwh mapping",
                        )
                    )
                else:
                    load_raw = summary_energy.get("building_load", _MISSING)
                    pv_raw = summary_energy.get("pv_available", _MISSING)
                    invalid_fields: list[str] = []
                    for field_name, value in (
                        ("building_load", load_raw),
                        ("pv_available", pv_raw),
                    ):
                        if (
                            value is _MISSING
                            or value is None
                            or isinstance(value, bool)
                            or not isinstance(value, (int, float))
                            or not math.isfinite(float(value))
                            or float(value) < 0
                        ):
                            invalid_fields.append(field_name)
                    if invalid_fields:
                        checks.append(
                            _make_check(
                                "EA-01",
                                VerificationStatus.FAILED,
                                tolerance=p_kwh,
                                diagnostic=(
                                    "missing/invalid processed summary.energy_kwh field(s): "
                                    + ", ".join(invalid_fields)
                                ),
                            )
                        )
                    else:
                        load_res = abs(total_load - float(load_raw))
                        pv_res = abs(total_pv_avail - float(pv_raw))
                        max_res = max(load_res, pv_res)
                        failed = max_res > p_kwh
                        checks.append(
                            _make_check(
                                "EA-01",
                                VerificationStatus.FAILED
                                if failed
                                else VerificationStatus.PASSED,
                                tolerance=p_kwh,
                                residuals=(load_res, pv_res),
                                failed_intervals=(),
                                applicability="daily aggregate load/PV totals vs processed summary",
                                diagnostic=(
                                    f"Daily aggregate energy residual exceeds tolerance: "
                                    f"building_load={load_res}, pv_available={pv_res}"
                                    if failed
                                    else None
                                ),
                            )
                        )

    checks.append(
        _scalar_check(
            "EA-02",
            total_pv_load + total_pv_batt + total_pv_curt - total_pv_avail,
            kwh_agg_tol,
            tolerance_label="optimization.validation_residual_tolerance_kwh_aggregate",
            applicability="daily aggregate PV allocation energy sum [kWh]",
            failure_subject="Daily aggregate PV allocation energy",
        )
    )
    checks.append(
        _scalar_check(
            "EA-03",
            total_pv_load
            + total_pv_batt
            + total_grid
            + total_discharge
            - total_load
            - total_charge,
            kwh_agg_tol,
            tolerance_label="optimization.validation_residual_tolerance_kwh_aggregate",
            applicability="daily aggregate electrical energy balance sum [kWh]",
            failure_subject="Daily aggregate electrical energy balance",
        )
    )
    if not battery_enabled:
        checks.append(_not_applicable("EA-04", "battery disabled"))
    else:
        soc = snapshot.battery_soc_kwh
        assert soc is not None
        eta_c = snapshot.battery_charging_efficiency
        eta_d = snapshot.battery_discharging_efficiency
        initial = snapshot.battery_initial_soc_kwh
        assert eta_c is not None and eta_d is not None and initial is not None
        residual = abs(
            soc[-1] - initial - (eta_c * total_charge - total_discharge / eta_d)
        )
        checks.append(
            _scalar_check(
                "EA-04",
                residual,
                kwh_agg_tol,
                tolerance_label="optimization.validation_residual_tolerance_kwh_aggregate",
                applicability="daily aggregate battery energy transition sum [kWh]",
                failure_subject="Daily aggregate battery energy transition",
            )
        )

    if processed_results is None:
        checks.append(
            _not_applicable(
                "EA-05",
                "no processed results supplied for output reconciliation",
            )
        )
    else:
        checks.append(
            _check_output_reconciliation(
                snapshot,
                intervals,
                processed_results,
                config,
                tolerances,
                grid_costs,
                deg_costs,
                z_primary_calc,
                total_load,
                total_pv_avail,
            )
        )

    # Build WF-05 after all check computation so any unexpected builder/solver
    # calls during this verification invocation are captured.
    checks.append(_wf05_check(observed_calls))
    # Stable output order matches _CHECK_ORDER.
    by_id = {check.check_id: check for check in checks}
    return [by_id[check_id] for check_id in _CHECK_ORDER]


def _check_output_reconciliation(
    snapshot: DispatchSnapshot,
    intervals: Sequence[ValidatedInterval],
    processed_results: ProcessedOptimizationResults,
    config: Mapping[str, Any],
    tolerances: Mapping[str, Any],
    grid_costs: Sequence[float],
    deg_costs: Sequence[float],
    z_primary_calc: float,
    total_load: float,
    total_pv_avail: float,
) -> CheckResult:
    """Reconcile supplied full-precision processed fields as a status check.

    Only in-memory ``ProcessedOptimizationResults`` full-precision fields are
    reconciled here. Numeric fields must be int/float (not bool), finite and
    non-negative; numeric strings and booleans are rejected rather than
    coerced. This check covers interval fields, summary energy totals including
    ``pv_energy_utilized``, summary ``cost_rm.total_operating`` (grid and
    degradation summary component totals are reconciled by ``OBJ-01``/
    ``OBJ-02``), summary SOC endpoints and Phase 10 ``validation_status``.
    Serialized CSV/JSON exports, summary indicators and solver/workflow
    metadata are outside this check; this is not a claim of complete
    export-file verification. The check keeps ``unit="status"`` with no
    mixed-unit numeric residual.
    """
    applicability = (
        "structural/field-completeness reconciliation of supplied full-precision "
        "processed fields across independent unit-specific comparisons; no single "
        "mixed-unit numeric residual; serialized exports and non-model metadata "
        "are not reconciled"
    )
    kw_tol = tolerances["validation_residual_tolerance_kw"]
    state_tol = tolerances["validation_residual_tolerance_kwh"]
    agg_tol = tolerances["validation_residual_tolerance_kwh_aggregate"]
    rm_tol = tolerances["validation_residual_tolerance_rm"]
    n = len(snapshot.time_indices)
    errors: list[str] = []
    missing: list[str] = []
    processed_intervals = getattr(processed_results, "intervals", _MISSING)
    try:
        interval_count = len(processed_intervals)
    except TypeError:
        return _make_check(
            "EA-05",
            VerificationStatus.FAILED,
            diagnostic="malformed processed_results.intervals reference",
            applicability=applicability,
        )
    if interval_count != n or len(intervals) != n:
        return _make_check(
            "EA-05",
            VerificationStatus.FAILED,
            diagnostic="processed interval count does not match solved model",
            applicability=applicability,
        )
    summary = getattr(processed_results, "summary", _MISSING)
    if not isinstance(summary, Mapping):
        return _make_check(
            "EA-05",
            VerificationStatus.FAILED,
            diagnostic="malformed processed_results.summary reference",
            applicability=applicability,
        )
    if kw_tol is None:
        missing.append("validation_residual_tolerance_kw")
    if rm_tol is None:
        missing.append("validation_residual_tolerance_rm")
    if state_tol is None and bool(config["battery"]["enabled"]):
        missing.append("validation_residual_tolerance_kwh")
    if agg_tol is None:
        missing.append("validation_residual_tolerance_kwh_aggregate")
    if missing:
        return _make_check(
            "EA-05",
            VerificationStatus.NOT_RUN,
            diagnostic="missing tolerance(s): " + ", ".join(missing),
            applicability=applicability,
        )
    assert kw_tol is not None and rm_tol is not None and agg_tol is not None

    def checked_number(
        raw: Any, label: str, *, nonnegative: bool = True
    ) -> float | None:
        if raw is _MISSING or raw is None:
            errors.append(f"{label} missing")
            return None
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            errors.append(f"{label} invalid type (boolean/non-numeric unsupported)")
            return None
        value = float(raw)
        if not math.isfinite(value):
            errors.append(f"{label} invalid/non-finite")
            return None
        if nonnegative and value < 0:
            errors.append(f"{label} negative")
            return None
        return value

    battery_enabled = bool(config["battery"]["enabled"])
    pv_load = snapshot.pv_to_load_kw
    pv_batt = snapshot.pv_to_battery_kw
    pv_curt = snapshot.pv_curtailed_kw
    grid = snapshot.grid_import_kw
    charge = snapshot.battery_charge_kw
    discharge = snapshot.battery_discharge_kw
    for i, row in enumerate(processed_intervals):
        try:
            if row.timestamp != intervals[i].timestamp:
                errors.append(f"interval {i + 1} timestamp differs from validated input")
            expected_flows = (
                ("building_load_kw", snapshot.building_load_kw[i], row.building_load_kw, kw_tol),
                ("pv_available_kw", snapshot.pv_available_kw[i], row.pv_available_kw, kw_tol),
                ("pv_to_load_kw", pv_load[i], row.pv_to_load_kw, kw_tol),
                ("pv_to_battery_kw", pv_batt[i], row.pv_to_battery_kw, kw_tol),
                ("pv_curtailed_kw", pv_curt[i], row.pv_curtailed_kw, kw_tol),
                ("grid_import_kw", grid[i], row.grid_import_kw, kw_tol),
                ("battery_charge_kw", charge[i], row.battery_charge_kw, kw_tol),
                ("battery_discharge_kw", discharge[i], row.battery_discharge_kw, kw_tol),
                ("grid_cost_rm", grid_costs[i], getattr(row, "grid_cost_rm", _MISSING), rm_tol),
                ("battery_degradation_cost_rm", deg_costs[i], getattr(row, "battery_degradation_cost_rm", _MISSING), rm_tol),
            )
        except (AttributeError, TypeError):
            errors.append(f"interval {i + 1} malformed processed reference row")
            continue
        for field, expected, actual, tol in expected_flows:
            actual_number = checked_number(
                actual, f"interval {i + 1} {field}"
            )
            if actual_number is None:
                continue
            if abs(actual_number - expected) > tol:
                errors.append(
                    f"interval {i + 1} {field} differs by {abs(actual_number - expected)}"
                )
        if battery_enabled:
            assert state_tol is not None
            soc = snapshot.battery_soc_kwh
            assert soc is not None
            soc_number = checked_number(
                getattr(row, "battery_soc_kwh", _MISSING),
                f"interval {i + 1} battery_soc_kwh",
            )
            if soc_number is not None and abs(soc_number - soc[i]) > state_tol:
                errors.append(f"interval {i + 1} battery_soc_kwh differs")
            nominal_capacity = float(config["battery"]["nominal_capacity_kwh"])
            expected_pct = soc[i] / nominal_capacity * 100.0
            pct_tol = state_tol / nominal_capacity * 100.0
            pct_number = checked_number(
                getattr(row, "battery_soc_percent", _MISSING),
                f"interval {i + 1} battery_soc_percent",
            )
            if pct_number is not None and abs(pct_number - expected_pct) > pct_tol:
                errors.append(f"interval {i + 1} battery_soc_percent differs")
        else:
            if (
                getattr(row, "battery_soc_kwh", None) is not None
                or getattr(row, "battery_soc_percent", None) is not None
            ):
                errors.append(f"interval {i + 1} disabled battery SOC must be null")

    total_pv_load = sum(pv_load[i] * snapshot.delta_t_hours for i in range(n))
    total_pv_batt = sum(pv_batt[i] * snapshot.delta_t_hours for i in range(n))
    energy = summary.get("energy_kwh", _MISSING)
    totals = (
        ("building_load", total_load),
        ("pv_available", total_pv_avail),
        ("pv_to_load", total_pv_load),
        ("pv_to_battery", total_pv_batt),
        ("pv_energy_utilized", total_pv_load + total_pv_batt),
        ("pv_curtailed", sum(pv_curt[i] * snapshot.delta_t_hours for i in range(n))),
        ("grid_import", sum(grid[i] * snapshot.delta_t_hours for i in range(n))),
        ("battery_charge", sum(charge[i] * snapshot.delta_t_hours for i in range(n))),
        ("battery_discharge", sum(discharge[i] * snapshot.delta_t_hours for i in range(n))),
    )
    if not isinstance(energy, Mapping):
        errors.append("summary energy_kwh missing/invalid mapping")
    else:
        for field, expected in totals:
            actual = checked_number(
                energy.get(field, _MISSING),
                f"summary energy_kwh.{field}",
            )
            if actual is not None and abs(actual - expected) > agg_tol:
                errors.append(
                    f"summary energy_kwh.{field} differs by {abs(actual - expected)}"
                )
    cost_summary = summary.get("cost_rm", _MISSING)
    if not isinstance(cost_summary, Mapping):
        errors.append("summary cost_rm missing/invalid mapping")
    else:
        # Grid/degradation component summary totals are reconciled by OBJ-01/
        # OBJ-02; EA-05 reconciles the total operating cost here.
        total_operating = checked_number(
            cost_summary.get("total_operating", _MISSING),
            "summary cost_rm.total_operating",
        )
        if (
            total_operating is not None
            and abs(total_operating - z_primary_calc) > rm_tol
        ):
            errors.append("summary cost_rm.total_operating differs")
    soc_summary = summary.get("soc", _MISSING)
    if not isinstance(soc_summary, Mapping):
        errors.append("summary soc missing/invalid mapping")
    elif battery_enabled:
        assert state_tol is not None
        soc = snapshot.battery_soc_kwh
        assert soc is not None
        initial_expected = snapshot.battery_initial_soc_kwh
        assert initial_expected is not None
        for field, expected in (
            ("initial_kwh", float(initial_expected)),
            ("final_kwh", soc[-1]),
        ):
            actual = checked_number(
                soc_summary.get(field, _MISSING),
                f"summary soc.{field}",
            )
            if actual is not None and abs(actual - expected) > state_tol:
                errors.append(f"summary soc.{field} differs")
    else:
        for field in ("initial_kwh", "final_kwh"):
            if field not in soc_summary:
                errors.append(f"summary soc.{field} missing")
            elif soc_summary.get(field) is not None:
                errors.append(
                    f"summary soc.{field} must be null when battery disabled"
                )
    if summary.get("validation_status") != "not_validated":
        errors.append("Phase 10 validation_status must remain 'not_validated'")
    return _make_check(
        "EA-05",
        VerificationStatus.FAILED if errors else VerificationStatus.PASSED,
        diagnostic="; ".join(errors[:10]) if errors else None,
        applicability=applicability,
    )

def verify_optimization_result(
    solve_result: OptimizationSolveResult,
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    *,
    processed_results: ProcessedOptimizationResults | None = None,
) -> VerificationReport:
    """Independently verify an accepted solved dispatch against V1 constraints.

    The function validates configuration, eligibility and handoff metadata,
    builds a plain-Python snapshot from the actual accepted solved model and
    evaluates the approved Phase 11 check matrix. It never rebuilds, re-solves
    or serializes the Pyomo model.
    """
    observed_calls: list[str] = []
    with _CallTraceGuard(observed_calls):
        return _verify_optimization_result_impl(
            solve_result,
            intervals,
            config,
            processed_results=processed_results,
            observed_calls=observed_calls,
        )


def _verify_optimization_result_impl(
    solve_result: OptimizationSolveResult,
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    *,
    processed_results: ProcessedOptimizationResults | None = None,
    observed_calls: list[str],
) -> VerificationReport:
    validate_config(config)
    accepted = _validate_eligibility(solve_result)
    workflow = _workflow_summary(solve_result)
    stage_objective = accepted.stage_result.objective_value
    if (
        not accepted.stage_result.solution_loaded
        or stage_objective is None
        or isinstance(stage_objective, bool)
        or not isinstance(stage_objective, (int, float))
        or not math.isfinite(float(stage_objective))
    ):
        tolerance_config = _tolerance_map(config, None)
        tolerance_config.update(
            {
                "solver_tolerance_config": accepted.stage_result.solver_tolerance_config,
                "applied_solver_options": dict(
                    accepted.stage_result.applied_solver_options
                ),
                "derived_kwh_interval": None,
            }
        )
        return _failure_report(
            solve_result,
            tolerances=tolerance_config,
            workflow=workflow,
            recomputed={"energy_kwh": {}, "cost_rm": {}},
            failed_check_id="WF-03",
            diagnostic=(
                "Accepted stage solution is not loaded or objective value is "
                "missing/non-finite"
            ),
            observed_calls=observed_calls,
        )
    tolerance_config = _tolerance_map(config, None)
    solver_meta = {
        "solver_tolerance_config": accepted.stage_result.solver_tolerance_config,
        "applied_solver_options": dict(accepted.stage_result.applied_solver_options),
    }
    tolerance_config.update(solver_meta)

    recomputed: dict[str, Any] = {
        "energy_kwh": {},
        "cost_rm": {},
    }

    try:
        snapshot = _read_model_snapshot(accepted.model, config)
    except (VerificationError, TypeError, ValueError) as exc:
        diagnostic = f"Solved model values missing/invalid: {exc}"
        return _failure_report(
            solve_result,
            tolerances=tolerance_config,
            workflow=workflow,
            recomputed=recomputed,
            failed_check_id="WF-03",
            diagnostic=diagnostic,
            observed_calls=observed_calls,
        )

    tolerances = _tolerance_map(config, snapshot)
    tolerances.update(solver_meta)
    wf04, wf04_errors = _check_workflow_04(snapshot, intervals, config)
    if wf04_errors:
        checks: list[CheckResult] = []
        for check_id in _CHECK_ORDER:
            if check_id == "WF-04":
                checks.append(wf04)
            elif check_id == "WF-05":
                checks.append(_wf05_check(observed_calls))
            elif check_id in ("WF-01", "WF-02", "WF-03"):
                checks.append(
                    _make_check(
                        check_id,
                        VerificationStatus.PASSED,
                        applicability="eligible accepted solution",
                    )
                )
            elif check_id == "WF-06":
                checks.append(_check_workflow_06(solve_result))
            elif check_id == "WF-07":
                checks.append(_check_workflow_07(solve_result))
            else:
                checks.append(
                    _make_check(
                        check_id,
                        VerificationStatus.NOT_RUN,
                        diagnostic="not evaluated because WF-04 model/input consistency failed",
                    )
                )
        return _base_report(
            checks=checks,
            tolerances=tolerances,
            workflow=workflow,
            recomputed=recomputed,
        )

    checks = _evaluate_checks(
        solve_result,
        snapshot,
        intervals,
        config,
        tolerances,
        processed_results,
        observed_calls,
    )
    recomputed = _recomputed_summary(snapshot, config, solve_result, processed_results)
    extra_diagnostics = []
    if any(
        value is None
        for value in (
            tolerances["validation_residual_tolerance_kw"],
            tolerances["validation_residual_tolerance_kwh"],
            tolerances["validation_residual_tolerance_kwh_aggregate"],
            tolerances["validation_residual_tolerance_rm"],
        )
    ):
        extra_diagnostics.append(
            "One or more verification tolerances are null/missing; dependent checks "
            "are NOT_RUN and no PASSED result is possible until OD-3 values are approved."
        )
    if bool(config["battery"]["enabled"]):
        extra_diagnostics.append(
            "Derived tau_kWh,interval = validation_residual_tolerance_kw * delta_t_hours "
            "is used for SOC-02 only; state/aggregate checks use separate keys."
        )
    else:
        extra_diagnostics.append(
            "Battery disabled: SOC/mode/terminal checks are NOT_APPLICABLE; "
            "null SOC is not interpreted as 0%."
        )
    if config["solar"].get("max_ac_output_kw") is None:
        extra_diagnostics.append(
            "Optional PV inverter limit not configured (PV-04 NOT_APPLICABLE); "
            "R-07/D-08 remain deferred."
        )
    else:
        extra_diagnostics.append(
            "PV-04 is mathematical only; R-07/D-08 physical interpretation remains deferred."
        )
    if solve_result.outcome == RunOutcome.OPTIMAL_TWO_STAGE:
        extra_diagnostics.append(
            "Stage 1 dispatch feasibility/objective is not independently recomputed; "
            "recorded Stage 1 objective metadata is used as the cost-limit reference."
        )
    extra_diagnostics.append(
        "WF-05 uses current-thread sys.setprofile Python call tracing over "
        "monitored builder/solver entry points; other threads, native/subprocess "
        "paths and unmonitored wrappers are outside its scope."
    )
    extra_diagnostics.append(
        "Mathematical verification only; no physical engineering validation, "
        "topology verification or real-world savings claim."
    )
    return _base_report(
        checks=checks,
        tolerances=tolerances,
        workflow=workflow,
        recomputed=recomputed,
        extra_diagnostics=extra_diagnostics,
    )


def _recomputed_summary(
    snapshot: DispatchSnapshot,
    config: Mapping[str, Any],
    solve_result: OptimizationSolveResult,
    processed_results: ProcessedOptimizationResults | None,
) -> dict[str, Any]:
    dt = snapshot.delta_t_hours
    n = len(snapshot.time_indices)
    pv_load = snapshot.pv_to_load_kw
    pv_batt = snapshot.pv_to_battery_kw
    pv_curt = snapshot.pv_curtailed_kw
    grid = snapshot.grid_import_kw
    charge = snapshot.battery_charge_kw
    discharge = snapshot.battery_discharge_kw
    energy = {
        "building_load": sum(snapshot.building_load_kw[i] * dt for i in range(n)),
        "pv_available": sum(snapshot.pv_available_kw[i] * dt for i in range(n)),
        "pv_to_load": sum(pv_load[i] * dt for i in range(n)),
        "pv_to_battery": sum(pv_batt[i] * dt for i in range(n)),
        "pv_curtailed": sum(pv_curt[i] * dt for i in range(n)),
        "grid_import": sum(grid[i] * dt for i in range(n)),
        "battery_charge": sum(charge[i] * dt for i in range(n)),
        "battery_discharge": sum(discharge[i] * dt for i in range(n)),
    }
    energy["pv_energy_utilized"] = energy["pv_to_load"] + energy["pv_to_battery"]
    grid_cost = sum(
        snapshot.grid_tariff_rm_per_kwh[i] * grid[i] * dt for i in range(n)
    )
    deg_cost = sum(
        snapshot.battery_degradation_cost_rm_per_kwh
        * (charge[i] + discharge[i])
        * dt
        for i in range(n)
    )
    cost = {
        "grid_import": grid_cost,
        "battery_degradation": deg_cost,
        "total_operating": grid_cost + deg_cost,
    }
    recomputed: dict[str, Any] = {
        "energy_kwh": energy,
        "cost_rm": cost,
        "primary_cost_calc_rm": cost["total_operating"],
    }
    if solve_result.outcome == RunOutcome.OPTIMAL_TWO_STAGE:
        recomputed["stage2_curtailment_calc_kwh"] = sum(
            pv_curt[i] * dt for i in range(n)
        )
        stage1 = solve_result.stage1
        stage1_objective = (
            stage1.objective_value
            if isinstance(stage1, StageSolveResult)
            else None
        )
        recomputed["stage2_primary_limit_rm"] = (
            (float(stage1_objective) if stage1_objective is not None else 0.0)
            + (
                float(config["optimization"]["stage2_objective_tolerance_rm"])
                if config["optimization"].get("stage2_objective_tolerance_rm")
                is not None
                else 0.0
            )
        )
    if processed_results is not None:
        recomputed["processed_results_supplied"] = True
    return recomputed
