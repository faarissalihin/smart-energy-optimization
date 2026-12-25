"""Independent construction and constraint tests for the V1 Pyomo model.

These tests do not execute a solver. They verify model structure, variable
bounds, constraint equations and Stage 2 construction directly.
"""

from __future__ import annotations

import copy
import datetime
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from optimization.data_loader import load_csv_dataset, load_yaml_config  # noqa: E402
from optimization.data_validator import (  # noqa: E402
    ValidatedInterval,
    ValidationError,
    validate_dataset,
)

try:
    import pyomo.environ as pyo
except ImportError:  # pragma: no cover - exercised when Pyomo is unavailable
    pyo = None

if pyo is not None:
    from optimization.optimization_model import (  # noqa: E402
        ModelBuildError,
        build_optimization_model,
    )


LOCAL_TZ = datetime.timezone(datetime.timedelta(hours=8))
START = datetime.datetime(2026, 1, 1, 0, 0, 0, tzinfo=LOCAL_TZ)


def example_config() -> dict:
    return copy.deepcopy(load_yaml_config(ROOT / "config/system_config.example.yaml"))


def make_intervals(
    load_values: list[float] | None = None,
    pv_values: list[float] | None = None,
    tariff: float = 0.5,
) -> list[ValidatedInterval]:
    loads = load_values or [100.0] * 24
    pvs = pv_values or [10.0] * 24
    return [
        ValidatedInterval(
            timestamp=START + datetime.timedelta(hours=index),
            building_load_kw=loads[index],
            pv_available_kw=pvs[index],
            grid_tariff_rm_per_kwh=tariff,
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


def set_surplus_discharge_schedule(model: object) -> None:
    """Set a feasible enabled-battery dispatch with surplus charging and discharge."""
    for t in model.T:
        if t == 1:
            model.pv_to_load_kw[t].value = 50.0
            model.pv_to_battery_kw[t].value = 20.0
            model.pv_curtailed_kw[t].value = 30.0
            model.grid_import_kw[t].value = 0.0
            model.battery_charge_kw[t].value = 20.0
            model.battery_discharge_kw[t].value = 0.0
            model.battery_mode[t].value = 1
            model.battery_soc_kwh[t].value = 94.0
        elif t == 2:
            model.pv_to_load_kw[t].value = 10.0
            model.pv_to_battery_kw[t].value = 0.0
            model.pv_curtailed_kw[t].value = 0.0
            model.grid_import_kw[t].value = 71.95
            model.battery_charge_kw[t].value = 0.0
            model.battery_discharge_kw[t].value = 18.05
            model.battery_mode[t].value = 0
            model.battery_soc_kwh[t].value = 75.0
        else:
            model.pv_to_load_kw[t].value = 10.0
            model.pv_to_battery_kw[t].value = 0.0
            model.pv_curtailed_kw[t].value = 0.0
            model.grid_import_kw[t].value = 90.0
            model.battery_charge_kw[t].value = 0.0
            model.battery_discharge_kw[t].value = 0.0
            model.battery_mode[t].value = 0
            model.battery_soc_kwh[t].value = 75.0


@unittest.skipIf(pyo is None, "Pyomo is not installed")
class OptimizationModelTests(unittest.TestCase):
    def assertAllConstraintsSatisfied(self, model: object, tolerance: float = 1e-9) -> None:
        for constraint in model.component_data_objects(
            pyo.Constraint, active=True, descend_into=True
        ):
            body = pyo.value(constraint.body)
            if constraint.lower is not None:
                self.assertGreaterEqual(
                    body,
                    constraint.lower - tolerance,
                    msg=f"Lower bound violated: {constraint.name}",
                )
            if constraint.upper is not None:
                self.assertLessEqual(
                    body,
                    constraint.upper + tolerance,
                    msg=f"Upper bound violated: {constraint.name}",
                )

    def test_example_daily_input_builds_documented_model_components(self) -> None:
        config = example_config()
        intervals = validate_dataset(
            load_csv_dataset(ROOT / "data/synthetic/daily_input.csv"), config
        )
        model = build_optimization_model(intervals, config)

        self.assertEqual(list(model.T), list(range(1, 25)))
        self.assertEqual(pyo.value(model.delta_t_hours), 1.0)
        self.assertEqual(pyo.value(model.building_load_kw[1]), intervals[0].building_load_kw)
        self.assertEqual(len(model.pv_to_load_kw), 24)

        variable_names = {component.name for component in model.component_objects(pyo.Var)}
        self.assertEqual(
            variable_names,
            {
                "pv_to_load_kw",
                "pv_to_battery_kw",
                "pv_curtailed_kw",
                "grid_import_kw",
                "battery_charge_kw",
                "battery_discharge_kw",
                "battery_mode",
                "battery_soc_kwh",
            },
        )
        constraint_names = {
            component.name for component in model.component_objects(pyo.Constraint)
        }
        self.assertEqual(
            constraint_names,
            {
                "pv_allocation_balance",
                "electrical_energy_balance",
                "pv_serves_building_load_first",
                "pv_charging_surplus_limit",
                "solar_charging_allocation_equality",
                "battery_charge_limit",
                "battery_discharge_limit",
                "battery_soc_dynamics",
                "terminal_soc_constraint",
                "grid_import_limit",
            },
        )
        self.assertEqual(model.objective.sense, pyo.minimize)
        self.assertIn("primary_cost_rm", model.component_map(pyo.Expression))

    def test_variable_domains_and_bounds_match_specification(self) -> None:
        config = example_config()
        model = build_optimization_model(make_intervals(), config)

        for name in (
            "pv_to_load_kw",
            "pv_to_battery_kw",
            "pv_curtailed_kw",
            "grid_import_kw",
            "battery_charge_kw",
            "battery_discharge_kw",
        ):
            variable = getattr(model, name)[1]
            self.assertEqual(variable.lb, 0)
            self.assertTrue(variable.is_continuous())
        self.assertTrue(model.battery_mode[1].is_binary())
        self.assertEqual(model.battery_soc_kwh[1].bounds, (15.0, 135.0))
        self.assertEqual(model.pv_surplus_max_kw[1], 0.0)
        self.assertEqual(model.pv_load_min_kw[1], 10.0)

    def test_constraints_accept_feasible_dispatch_and_cost_matches_formula(self) -> None:
        config = example_config()
        config["battery"]["degradation_cost_rm_per_kwh"] = 0.1
        intervals = make_intervals(
            load_values=[50.0] + [100.0] * 23,
            pv_values=[100.0] + [10.0] * 23,
        )
        model = build_optimization_model(intervals, config)
        set_surplus_discharge_schedule(model)

        self.assertAlmostEqual(
            pyo.value(model.pv_allocation_balance[1].body),
            model.pv_allocation_balance[1].upper,
        )
        self.assertAlmostEqual(
            pyo.value(model.electrical_energy_balance[1].body),
            model.electrical_energy_balance[1].upper,
        )
        self.assertAllConstraintsSatisfied(model)
        expected_cost = 1025.975 + 0.1 * (20.0 + 18.05)
        self.assertAlmostEqual(pyo.value(model.primary_cost_rm), expected_cost)

    def test_terminal_soc_cyclic_minimum_and_target(self) -> None:
        base_config = example_config()
        intervals = make_intervals()

        model = build_optimization_model(intervals, base_config)
        self.assertEqual(model.terminal_soc_constraint.lower, 75.0)
        self.assertEqual(model.terminal_soc_constraint.upper, 75.0)

        minimum_config = copy.deepcopy(base_config)
        minimum_config["simulation"]["terminal_soc_policy"] = "minimum"
        minimum_config["simulation"]["terminal_soc_minimum_kwh"] = 20.0
        minimum_model = build_optimization_model(intervals, minimum_config)
        self.assertEqual(minimum_model.terminal_soc_constraint.lower, 20.0)
        self.assertIsNone(minimum_model.terminal_soc_constraint.upper)

        target_config = copy.deepcopy(base_config)
        target_config["simulation"]["terminal_soc_policy"] = "target"
        target_config["simulation"]["terminal_soc_target_kwh"] = 60.0
        target_model = build_optimization_model(intervals, target_config)
        self.assertEqual(target_model.terminal_soc_constraint.lower, 60.0)
        self.assertEqual(target_model.terminal_soc_constraint.upper, 60.0)

    def test_disabled_battery_fixes_flows_and_omits_soc_and_terminal_constraint(self) -> None:
        intervals = make_intervals(
            load_values=[50.0] + [100.0] * 23,
            pv_values=[100.0] + [10.0] * 23,
        )
        model = build_optimization_model(intervals, disabled_battery_config())

        self.assertEqual(model.pv_to_battery_kw[1].bounds, (0, 0))
        self.assertEqual(model.battery_charge_kw[1].bounds, (0, 0))
        self.assertEqual(model.battery_discharge_kw[1].bounds, (0, 0))
        variable_names = {component.name for component in model.component_objects(pyo.Var)}
        self.assertNotIn("battery_soc_kwh", variable_names)
        self.assertNotIn("battery_mode", variable_names)
        constraint_names = {
            component.name for component in model.component_objects(pyo.Constraint)
        }
        self.assertNotIn("terminal_soc_constraint", constraint_names)
        self.assertNotIn("battery_soc_dynamics", constraint_names)
        self.assertNotIn("battery_charge_limit", constraint_names)
        self.assertNotIn("battery_discharge_limit", constraint_names)

        for t in model.T:
            model.pv_to_battery_kw[t].value = 0.0
            model.battery_charge_kw[t].value = 0.0
            model.battery_discharge_kw[t].value = 0.0
            if t == 1:
                model.pv_to_load_kw[t].value = 50.0
                model.pv_curtailed_kw[t].value = 50.0
                model.grid_import_kw[t].value = 0.0
            else:
                model.pv_to_load_kw[t].value = 10.0
                model.pv_curtailed_kw[t].value = 0.0
                model.grid_import_kw[t].value = 90.0
        self.assertAllConstraintsSatisfied(model)
        self.assertAlmostEqual(pyo.value(model.primary_cost_rm), 1035.0)

    def test_optional_pv_inverter_limit_is_added_only_when_configured(self) -> None:
        intervals = make_intervals()
        model = build_optimization_model(intervals, example_config())
        self.assertNotIn("pv_inverter_limit", {c.name for c in model.component_objects(pyo.Constraint)})

        config = example_config()
        config["solar"]["max_ac_output_kw"] = 80.0
        limited_model = build_optimization_model(intervals, config)
        self.assertIn("pv_inverter_limit", {c.name for c in limited_model.component_objects(pyo.Constraint)})
        self.assertEqual(len(limited_model.pv_inverter_limit), 24)

    def test_stage2_requires_configured_epsilon(self) -> None:
        config = example_config()
        self.assertIsNone(config["optimization"]["stage2_objective_tolerance_rm"])
        with self.assertRaises(ModelBuildError) as context:
            build_optimization_model(
                make_intervals(),
                config,
                stage="curtailment",
                stage1_optimal_cost_rm=100.0,
            )
        self.assertIn("stage2_objective_tolerance_rm", str(context.exception))

    def test_stage2_curtails_subject_to_primary_cost_limit(self) -> None:
        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        intervals = make_intervals(
            load_values=[50.0] + [100.0] * 23,
            pv_values=[100.0] + [10.0] * 23,
        )
        model = build_optimization_model(
            intervals,
            config,
            stage="curtailment",
            stage1_optimal_cost_rm=1025.975,
        )
        self.assertIn("stage2_cost_limit", model.component_map(pyo.Constraint))
        set_surplus_discharge_schedule(model)

        self.assertAllConstraintsSatisfied(model)
        self.assertAlmostEqual(pyo.value(model.objective.expr), 30.0)
        self.assertAlmostEqual(model.stage2_cost_limit.upper, 1025.985)
        self.assertAlmostEqual(pyo.value(model.stage2_cost_limit.body), 1025.975)

    def test_stage2_rejects_missing_or_invalid_stage1_cost_and_invalid_stage(self) -> None:
        config = example_config()
        config["optimization"]["stage2_objective_tolerance_rm"] = 0.01
        invalid_costs = [None, True, "100", float("nan"), float("inf"), -1.0]
        for cost in invalid_costs:
            with self.subTest(cost=cost):
                with self.assertRaises(ModelBuildError):
                    build_optimization_model(
                        make_intervals(),
                        config,
                        stage="curtailment",
                        stage1_optimal_cost_rm=cost,
                    )
        with self.assertRaises(ModelBuildError):
            build_optimization_model(
                make_intervals(),
                config,
                stage="unknown",
                stage1_optimal_cost_rm=100.0,
            )

    def test_interval_count_mismatch_rejected(self) -> None:
        intervals = make_intervals()[:23]
        with self.assertRaises(ModelBuildError) as context:
            build_optimization_model(intervals, example_config())
        self.assertIn("Expected 24 validated intervals", str(context.exception))

    def test_invalid_configuration_rejected_before_model_construction(self) -> None:
        config = example_config()
        config["battery"]["nominal_capacity_kwh"] = 0
        with self.assertRaises(ValidationError):
            build_optimization_model(make_intervals(), config)


if __name__ == "__main__":
    unittest.main()
