"""V1 MILP optimization model construction using Pyomo.

This module builds the approved V1 model from validated hourly intervals and
configuration. Solver execution is intentionally kept in a separate module
(Phase 09). The model follows `docs/04-optimization-model.md`, including the
approved MR-01 electrical balance correction and MR-02 Solar Surplus Charging
policy.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

try:
    import pyomo.environ as pyo
except ImportError as exc:  # pragma: no cover - exercised only without Pyomo
    raise ImportError(
        "Pyomo is required to build the V1 optimization model. "
        "Install the project dependencies before using optimization_model."
    ) from exc

from optimization.data_validator import ValidatedInterval, validate_config


class ModelBuildError(ValueError):
    """Raised when the model cannot be constructed from the supplied inputs."""


def _nonempty_mapping(config: Mapping[str, Any], section: str) -> Mapping[str, Any]:
    value = config.get(section)
    if not isinstance(value, Mapping):
        raise ModelBuildError(f"Configuration section '{section}' is missing")
    return value


def build_optimization_model(
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    *,
    stage: str = "primary",
    stage1_optimal_cost_rm: float | None = None,
) -> pyo.ConcreteModel:
    """Build a V1 ConcreteModel without solving it.

    Args:
        intervals: Validated hourly intervals from ``data_validator``.
        config: Validated V1 configuration mapping.
        stage: ``"primary"`` for the cost-minimization model or ``"curtailment"``
            for the Stage 2 PV-curtailment model.
        stage1_optimal_cost_rm: Required for ``stage="curtailment"``. The Stage 2
            cost limit is this value plus the configured
            ``stage2_objective_tolerance_rm`` (no hidden default).

    Returns:
        A Pyomo ``ConcreteModel`` ready for independent inspection/testing.
    """
    validate_config(config)
    if not intervals:
        raise ModelBuildError("At least one validated interval is required")
    simulation = _nonempty_mapping(config, "simulation")
    horizon = int(simulation["horizon_hours"])
    if len(intervals) != horizon:
        raise ModelBuildError(
            f"Expected {horizon} validated intervals, received {len(intervals)}"
        )
    if stage not in ("primary", "curtailment"):
        raise ModelBuildError("stage must be 'primary' or 'curtailment'")

    solar = _nonempty_mapping(config, "solar")
    battery = _nonempty_mapping(config, "battery")
    grid = _nonempty_mapping(config, "grid")
    optimization = _nonempty_mapping(config, "optimization")

    battery_enabled = bool(battery["enabled"])
    delta_t_hours = float(simulation["interval_minutes"]) / 60.0
    horizon_times = range(1, len(intervals) + 1)

    model = pyo.ConcreteModel(name="V1SmartEnergyOptimization")
    model.stage = stage
    model.T = pyo.Set(initialize=horizon_times)

    model.delta_t_hours = pyo.Param(initialize=delta_t_hours)
    model.building_load_kw = pyo.Param(
        model.T,
        initialize={t: intervals[t - 1].building_load_kw for t in horizon_times},
    )
    model.pv_available_kw = pyo.Param(
        model.T,
        initialize={t: intervals[t - 1].pv_available_kw for t in horizon_times},
    )
    model.grid_tariff_rm_per_kwh = pyo.Param(
        model.T,
        initialize={t: intervals[t - 1].grid_tariff_rm_per_kwh for t in horizon_times},
    )

    # Derived input parameters for Solar Surplus Charging (docs/04 §8.3).
    model.pv_load_min_kw = pyo.Param(
        model.T,
        initialize={
            t: min(
                intervals[t - 1].building_load_kw,
                intervals[t - 1].pv_available_kw,
            )
            for t in horizon_times
        },
    )
    model.pv_surplus_max_kw = pyo.Param(
        model.T,
        initialize={
            t: max(
                0.0,
                intervals[t - 1].pv_available_kw
                - intervals[t - 1].building_load_kw,
            )
            for t in horizon_times
        },
    )
    model.grid_maximum_import_power_kw = pyo.Param(
        initialize=float(grid["maximum_import_power_kw"])
    )
    model.battery_degradation_cost_rm_per_kwh = pyo.Param(
        initialize=float(battery["degradation_cost_rm_per_kwh"])
        if battery_enabled
        else 0.0
    )

    # Decision variables with traceable names from docs/04 §14.
    model.pv_to_load_kw = pyo.Var(model.T, domain=pyo.NonNegativeReals)
    model.pv_curtailed_kw = pyo.Var(model.T, domain=pyo.NonNegativeReals)
    model.grid_import_kw = pyo.Var(model.T, domain=pyo.NonNegativeReals)

    if battery_enabled:
        model.pv_to_battery_kw = pyo.Var(model.T, domain=pyo.NonNegativeReals)
        model.battery_charge_kw = pyo.Var(model.T, domain=pyo.NonNegativeReals)
        model.battery_discharge_kw = pyo.Var(model.T, domain=pyo.NonNegativeReals)
        model.battery_mode = pyo.Var(model.T, domain=pyo.Binary)
        model.battery_soc_kwh = pyo.Var(
            model.T,
            bounds=(
                float(battery["minimum_soc_kwh"]),
                float(battery["maximum_soc_kwh"]),
            ),
        )
        model.battery_initial_soc_kwh = pyo.Param(
            initialize=float(battery["initial_soc_kwh"])
        )
        model.battery_maximum_charge_power_kw = pyo.Param(
            initialize=float(battery["maximum_charge_power_kw"])
        )
        model.battery_maximum_discharge_power_kw = pyo.Param(
            initialize=float(battery["maximum_discharge_power_kw"])
        )
        model.battery_charging_efficiency = pyo.Param(
            initialize=float(battery["charging_efficiency"])
        )
        model.battery_discharging_efficiency = pyo.Param(
            initialize=float(battery["discharging_efficiency"])
        )
    else:
        # Battery flows are fixed to zero when disabled (docs/04 §8.12).
        model.pv_to_battery_kw = pyo.Var(model.T, bounds=(0, 0))
        model.battery_charge_kw = pyo.Var(model.T, bounds=(0, 0))
        model.battery_discharge_kw = pyo.Var(model.T, bounds=(0, 0))

    # PV allocation: PV to load + PV to battery + PV curtailed = available PV.
    def pv_allocation_rule(m: pyo.ConcreteModel, t: int) -> Any:
        return (
            m.pv_to_load_kw[t]
            + m.pv_to_battery_kw[t]
            + m.pv_curtailed_kw[t]
            == m.pv_available_kw[t]
        )

    model.pv_allocation_balance = pyo.Constraint(model.T, rule=pv_allocation_rule)

    # Electrical energy balance (approved MR-01 corrected balance).
    def electrical_balance_rule(m: pyo.ConcreteModel, t: int) -> Any:
        return (
            m.pv_to_load_kw[t]
            + m.pv_to_battery_kw[t]
            + m.grid_import_kw[t]
            + m.battery_discharge_kw[t]
            == m.building_load_kw[t] + m.battery_charge_kw[t]
        )

    model.electrical_energy_balance = pyo.Constraint(
        model.T, rule=electrical_balance_rule
    )

    # Solar Surplus Charging policy (approved MR-02, docs/04 §8.3).
    def pv_serves_load_first_rule(m: pyo.ConcreteModel, t: int) -> Any:
        return m.pv_to_load_kw[t] == m.pv_load_min_kw[t]

    model.pv_serves_building_load_first = pyo.Constraint(
        model.T, rule=pv_serves_load_first_rule
    )

    def pv_surplus_limit_rule(m: pyo.ConcreteModel, t: int) -> Any:
        return m.pv_to_battery_kw[t] <= m.pv_surplus_max_kw[t]

    model.pv_charging_surplus_limit = pyo.Constraint(
        model.T, rule=pv_surplus_limit_rule
    )

    def solar_charging_equality_rule(m: pyo.ConcreteModel, t: int) -> Any:
        return m.battery_charge_kw[t] == m.pv_to_battery_kw[t]

    model.solar_charging_allocation_equality = pyo.Constraint(
        model.T, rule=solar_charging_equality_rule
    )

    if battery_enabled:
        def charge_limit_rule(m: pyo.ConcreteModel, t: int) -> Any:
            return m.battery_charge_kw[t] <= (
                m.battery_maximum_charge_power_kw * m.battery_mode[t]
            )

        model.battery_charge_limit = pyo.Constraint(model.T, rule=charge_limit_rule)

        def discharge_limit_rule(m: pyo.ConcreteModel, t: int) -> Any:
            return m.battery_discharge_kw[t] <= (
                m.battery_maximum_discharge_power_kw * (1 - m.battery_mode[t])
            )

        model.battery_discharge_limit = pyo.Constraint(
            model.T, rule=discharge_limit_rule
        )

        def soc_dynamics_rule(m: pyo.ConcreteModel, t: int) -> Any:
            previous_soc = (
                m.battery_initial_soc_kwh if t == 1 else m.battery_soc_kwh[t - 1]
            )
            return m.battery_soc_kwh[t] == (
                previous_soc
                + m.battery_charging_efficiency
                * m.battery_charge_kw[t]
                * m.delta_t_hours
                - m.battery_discharge_kw[t]
                * m.delta_t_hours
                / m.battery_discharging_efficiency
            )

        model.battery_soc_dynamics = pyo.Constraint(
            model.T, rule=soc_dynamics_rule
        )

        policy = simulation["terminal_soc_policy"]
        last_time = len(intervals)

        def terminal_soc_rule(m: pyo.ConcreteModel) -> Any:
            if policy == "cyclic":
                return m.battery_soc_kwh[last_time] == m.battery_initial_soc_kwh
            if policy == "minimum":
                return m.battery_soc_kwh[last_time] >= float(
                    simulation["terminal_soc_minimum_kwh"]
                )
            return m.battery_soc_kwh[last_time] == float(
                simulation["terminal_soc_target_kwh"]
            )

        model.terminal_soc_constraint = pyo.Constraint(rule=terminal_soc_rule)

    def grid_import_limit_rule(m: pyo.ConcreteModel, t: int) -> Any:
        return m.grid_import_kw[t] <= m.grid_maximum_import_power_kw

    model.grid_import_limit = pyo.Constraint(model.T, rule=grid_import_limit_rule)

    # Optional PV inverter limit (docs/04 §8.9): active only when configured.
    solar_max_ac_output_kw = solar.get("max_ac_output_kw")
    if solar_max_ac_output_kw is not None:
        max_ac_output_kw = float(solar_max_ac_output_kw)

        def pv_inverter_limit_rule(m: pyo.ConcreteModel, t: int) -> Any:
            return (
                m.pv_to_load_kw[t] + m.pv_to_battery_kw[t]
                <= max_ac_output_kw
            )

        model.pv_inverter_limit = pyo.Constraint(
            model.T, rule=pv_inverter_limit_rule
        )

    # Primary cost expression used by both stages.
    def build_primary_cost_expression(m: pyo.ConcreteModel) -> Any:
        return sum(
            m.delta_t_hours
            * (
                m.grid_tariff_rm_per_kwh[t] * m.grid_import_kw[t]
                + m.battery_degradation_cost_rm_per_kwh
                * (m.battery_charge_kw[t] + m.battery_discharge_kw[t])
            )
            for t in m.T
        )

    model.primary_cost_rm = pyo.Expression(expr=build_primary_cost_expression(model))

    if stage == "primary":
        model.objective = pyo.Objective(
            expr=model.primary_cost_rm, sense=pyo.minimize
        )
    else:
        epsilon = optimization.get("stage2_objective_tolerance_rm")
        if epsilon is None:
            raise ModelBuildError(
                "stage2_objective_tolerance_rm must be configured before "
                "building the Stage 2 curtailment model"
            )
        if (
            stage1_optimal_cost_rm is None
            or isinstance(stage1_optimal_cost_rm, bool)
            or not isinstance(stage1_optimal_cost_rm, (int, float))
            or not math.isfinite(float(stage1_optimal_cost_rm))
        ):
            raise ModelBuildError(
                "stage1_optimal_cost_rm must be a finite number for Stage 2"
            )
        stage1_cost_rm = float(stage1_optimal_cost_rm)
        if stage1_cost_rm < 0:
            raise ModelBuildError(
                "stage1_optimal_cost_rm must be non-negative for Stage 2"
            )
        cost_limit_rm = stage1_cost_rm + float(epsilon)

        model.stage2_cost_limit = pyo.Constraint(
            expr=model.primary_cost_rm <= cost_limit_rm
        )
        model.objective = pyo.Objective(
            expr=sum(
                model.pv_curtailed_kw[t] * model.delta_t_hours for t in model.T
            ),
            sense=pyo.minimize,
        )

    return model
