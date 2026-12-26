# V1 Optimization Engine

**Document:** `docs/optimization-engine.md`  
**Phase:** 08 — Optimization Engine Development  
**Status:** Phase 08 Completed — accepted by project owner on 2026-12-25 (D-22)  
**Date:** 2026-12-25  
**Implementation:** `src/optimization/optimization_model.py`  
**Mathematical source of truth:** `docs/04-optimization-model.md`  
**Input specification:** `docs/05-input-dataset-specification.md`

---

## 1. Purpose and Scope

This module constructs the approved V1 Mixed-Integer Linear Programming (MILP)
optimization model using Pyomo. It converts validated hourly input intervals and
validated YAML configuration into an inspectable `ConcreteModel`.

Phase 08 covers model construction only. Solver selection, solver availability
checks, solving, status handling, result extraction, export and post-solve
verification belong to later phases (Phases 09–11).

The model follows the approved V1 mathematical specification, including:

- MR-01 corrected electrical energy balance (`docs/04` §8.2).
- MR-02 Solar Surplus Charging (`docs/04` §8.3).
- Disabled-battery behavior (`docs/04` §8.12; D-06).
- Stage 1 cost minimization and Stage 2 PV curtailment minimization with an
  explicitly configured tolerance ε (`docs/04` §7.2; D-05).

No mathematical formula, engineering value, synthetic dataset or example
configuration was changed in this phase.

---

## 2. Dependency and Execution Boundary

| Item | Requirement |
|---|---|
| Python | 3.12 (tested with Python 3.12.3) |
| Optimization modeling library | Pyomo (tested with Pyomo 6.11.0) |
| Solver backend | HiGHS via `highspy==1.16.1` (pinned in `requirements.txt`; Phase 09) |
| Input loader/validator | `src/optimization/data_loader.py`, `src/optimization/data_validator.py` |
| Solver integration | `src/optimization/solver.py` (Phase 09; see `docs/solver-configuration.md`) |

`optimization_model.py` imports Pyomo and raises a clear `ImportError` message
if Pyomo is unavailable. The model module does not import or invoke a solver;
solver execution is isolated in `src/optimization/solver.py` (Phase 09).
Pyomo and the pinned HiGHS backend `highspy==1.16.1` are external dependencies
installed in the project virtual environment; see `requirements.txt` and
`docs/solver-configuration.md`.

### Public API

```python
from optimization.optimization_model import (
    ModelBuildError,
    build_optimization_model,
)
```

```python
build_optimization_model(
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    *,
    stage: str = "primary",
    stage1_optimal_cost_rm: float | None = None,
) -> pyomo.environ.ConcreteModel
```

- `intervals`: validated hourly intervals from `validate_dataset()`.
- `config`: validated V1 configuration mapping.
- `stage="primary"`: builds the Stage 1 cost-minimization model.
- `stage="curtailment"`: builds the Stage 2 PV-curtailment model and requires
  a configured `stage2_objective_tolerance_rm` and a finite, non-negative
  `stage1_optimal_cost_rm`.
- `ModelBuildError`: raised for model-construction errors such as a missing
  Stage 2 tolerance, invalid Stage 1 cost, invalid stage name, or interval
  count mismatch.
- `ValidationError`: raised by `validate_config()` if the supplied configuration
  is invalid.

---

## 3. Time Index and Parameters

The model uses `model.T = {1, ..., N}`, where `N` is the number of validated
intervals. For V1, `N = 24` and `Δ t = 1 hour`, as required by the validated
configuration; the implementation derives `delta_t_hours` from
`simulation.interval_minutes` rather than hard-coding it in equations.

| Mathematical symbol | Pyomo component | Source / calculation |
|---|---|---|
| \(T\) | `model.T` | `1..len(intervals)` |
| \(\Delta t\) | `model.delta_t_hours` | `simulation.interval_minutes / 60` |
| \(L_t\) | `model.building_load_kw[t]` | validated interval input |
| \(PV^{avail}_t\) | `model.pv_available_kw[t]` | validated interval input |
| \(C^{grid}_t\) | `model.grid_tariff_rm_per_kwh[t]` | validated interval input |
| \(PV^{load,min}_t\) | `model.pv_load_min_kw[t]` | `min(L_t, PV_available_t)` |
| \(PV^{surplus,max}_t\) | `model.pv_surplus_max_kw[t]` | `max(0, PV_available_t - L_t)` |
| \(P^{grid,max}\) | `model.grid_maximum_import_power_kw` | `grid.maximum_import_power_kw` |
| \(C^{deg}\) | `model.battery_degradation_cost_rm_per_kwh` | configured degradation cost when battery enabled; 0 parameter when disabled |

Battery parameters (`battery_initial_soc_kwh`,
`battery_maximum_charge_power_kw`, `battery_maximum_discharge_power_kw`,
`battery_charging_efficiency`, `battery_discharging_efficiency`) are created
only when the battery is enabled, consistent with the disabled-battery
formulation in `docs/04` §8.12.

---

## 4. Decision Variables

All documented V1 decision variables are non-negative continuous variables
except the binary battery operating mode.

| Mathematical symbol | Pyomo variable | Type / bounds | Notes |
|---|---|---|---|
| \(P^{PV,load}_t\) | `pv_to_load_kw[t]` | Continuous, ≥ 0 | Direct PV to building load |
| \(P^{PV,charge}_t\) | `pv_to_battery_kw[t]` | Continuous, ≥ 0 | PV to battery; fixed to 0 when battery disabled |
| \(P^{PV,curt}_t\) | `pv_curtailed_kw[t]` | Continuous, ≥ 0 | Curtailed PV |
| \(P^{grid}_t\) | `grid_import_kw[t]` | Continuous, ≥ 0 | Grid import; upper limit via constraint |
| \(P^{charge}_t\) | `battery_charge_kw[t]` | Continuous, ≥ 0 | Fixed to 0 when battery disabled |
| \(P^{discharge}_t\) | `battery_discharge_kw[t]` | Continuous, ≥ 0 | Fixed to 0 when battery disabled |
| \(SOC_t\) | `battery_soc_kwh[t]` | Continuous, bounds `[E_min, E_upper]` | Omitted when battery disabled |
| \(y_t\) | `battery_mode[t]` | Binary | Omitted when battery disabled |

No undocumented decision variables are introduced.

---

## 5. Constraints

Every constraint name is traceable to `docs/04-optimization-model.md`.

| Documented constraint | Mathematical equation | Pyomo component | Applies when |
|---|---|---|---|
| PV allocation balance (§8.1) | \(P^{PV,load}_t + P^{PV,charge}_t + P^{PV,curt}_t = PV^{avail}_t\) | `pv_allocation_balance[t]` | Always |
| Electrical energy balance (§8.2, MR-01) | \(P^{PV,load}_t + P^{PV,charge}_t + P^{grid}_t + P^{discharge}_t = L_t + P^{charge}_t\) | `electrical_energy_balance[t]` | Always |
| PV serves building load first (§8.3) | \(P^{PV,load}_t = PV^{load,min}_t\) | `pv_serves_building_load_first[t]` | Always |
| PV surplus charging limit (§8.3) | \(P^{PV,charge}_t \le PV^{surplus,max}_t\) | `pv_charging_surplus_limit[t]` | Always |
| Solar charging equality (§8.3) | \(P^{charge}_t = P^{PV,charge}_t\) | `solar_charging_allocation_equality[t]` | Always |
| Battery charging limit (§8.6) | \(P^{charge}_t \le P^{charge,max} y_t\) | `battery_charge_limit[t]` | Battery enabled |
| Battery discharging limit (§8.7) | \(P^{discharge}_t \le P^{discharge,max}(1-y_t)\) | `battery_discharge_limit[t]` | Battery enabled |
| Battery SOC dynamics (§8.4) | \(SOC_t = SOC_{t-1} + \eta_c P^{charge}_t \Delta t - P^{discharge}_t \Delta t / \eta_d\) | `battery_soc_dynamics[t]` | Battery enabled |
| Terminal SOC policy (§8.11) | Cyclic: \(SOC_N = E^0\); Minimum: \(SOC_N \ge E^{terminal,min}\); Target: \(SOC_N = E^{terminal,target}\) | `terminal_soc_constraint` | Battery enabled |
| Grid import limit (§8.8) | \(P^{grid}_t \le P^{grid,max}\) | `grid_import_limit[t]` | Always |
| Optional PV inverter limit (§8.9) | \(P^{PV,load}_t + P^{PV,charge}_t \le P^{PV,max}\) | `pv_inverter_limit[t]` | Only when `solar.max_ac_output_kw` is non-null |

Notes:

- No extra battery inverter constraint is added; battery charging/discharging
  limits use the configured battery maximum charge/discharge power parameters
  (`docs/04` §8.10). No verified topology or equipment ratings are invented.
- When `battery.enabled: false`, `pv_to_battery_kw`, `battery_charge_kw` and
  `battery_discharge_kw` are fixed to zero, and `battery_soc_kwh`,
  `battery_mode`, SOC dynamics, charge/discharge limits and the terminal SOC
  constraint are omitted consistently (`docs/04` §8.12; D-06).
- There is no grid export variable and no export constraint; V1 permits import
  only.
- No artificial load-shedding variable or constraint is introduced.

---

## 6. Objective Functions

### 6.1 Stage 1 — Primary cost minimization

`model.primary_cost_rm` is a Pyomo `Expression` implementing `docs/04` §7.1:

\[
Z = \sum_{t \in T} \Delta t \left[
C^{grid}_t P^{grid}_t
+ C^{deg} \left( P^{charge}_t + P^{discharge}_t \right)
\right]
\]

For `stage="primary"`, `model.objective` minimizes `model.primary_cost_rm`.
The objective includes grid electricity cost and configured battery degradation
cost on the AC-side throughput basis (D-09). `C_deg = 0` remains for initial
technical tests only and is not evidence that cycling has zero cost.

### 6.2 Stage 2 — PV curtailment minimization

For `stage="curtailment"`, the same primary cost expression and all original
constraints are retained, and an extra documented constraint is added:

\[
Z \le Z^* + \epsilon
\]

where `ε = optimization.stage2_objective_tolerance_rm` in RM and `Z*` is the
supplied Stage 1 optimal cost. The Stage 2 objective minimizes:

\[
\sum_{t \in T} P^{PV,curt}_t \Delta t
\]

The Stage 2 model is not built when `stage2_objective_tolerance_rm` is unset
(`null`/`None`); `ModelBuildError` is raised instead. No hidden numeric default
is substituted for ε. The solver execution order and Stage 1 optimal-cost
capture are Phase 09 responsibilities.

`validation_residual_tolerance_kw` (τ) is **not** used by model construction.
Post-solve residual validation and its unset/τ behavior belong to Phase 11.
`solver_feasibility_tolerance` semantics are resolved in Phase 09 (R-08; D-23):
`null` leaves HiGHS tolerance options unset and uses HiGHS defaults; numeric
mapping is documented in `docs/solver-configuration.md`.

---

## 7. Disabled Battery Behavior

When `battery.enabled: false` (validated configuration permits only
`terminal_soc_policy: cyclic` and null/omitted terminal values under R-06):

- `pv_to_battery_kw[t]`, `battery_charge_kw[t]` and `battery_discharge_kw[t]`
  have bounds `(0, 0)`.
- `battery_soc_kwh`, `battery_mode`, `battery_soc_dynamics`,
  `battery_charge_limit`, `battery_discharge_limit` and
  `terminal_soc_constraint` are not created.
- PV allocation and Solar Surplus Charging constraints still apply; excess PV
  is curtailed and grid import supplies remaining load within the configured
  grid limit.
- `battery_degradation_cost_rm_per_kwh` is a 0.0 parameter, so the objective
  contains no battery degradation cost.
- SOC and SOC% are not fabricated by this module; downstream reporting must
  follow D-06/Phase 10 (`null` for SOC, never SOC 0 or 0%).

---

## 8. Model Construction and Solver Separation

- Model construction is isolated in `src/optimization/optimization_model.py`.
- The module does not call `SolverFactory`, inspect solver availability,
  execute a solve, capture solver status or export results.
- The returned `ConcreteModel` can be inspected and tested independently using
  Pyomo expression, bound and constraint-component checks; no solver is
  required for construction tests.
- Phase 09 implements HiGHS execution in `src/optimization/solver.py`:
  Stage 1/Stage 2 orchestration, solver availability, status/termination/runtime
  capture, strict `OPTIMAL` acceptance and explicit Stage 1 fallback when a
  configured Stage 2 fails to reach `OPTIMAL` (see
  `docs/solver-configuration.md`). Infeasibility is not hidden by relaxing
  constraints or tolerances.

---

## 9. Tests and Verification

Automated model-construction tests are in `tests/test_optimization_model.py`.
They verify without executing a solver:

- time index, parameters, documented variable names and constraint names;
- variable non-negativity, SOC bounds and binary battery mode;
- a feasible enabled-battery dispatch with PV surplus charging, battery
  discharge and cyclic terminal SOC, checking every constraint and objective
  cost;
- electrical balance includes PV-to-battery supply (MR-01);
- cyclic, minimum and target terminal SOC constraints;
- disabled-battery zero bounds, omitted SOC/terminal constraints and feasible
  dispatch;
- optional PV inverter limit activation only when configured;
- Stage 2 refusal when ε is unset, Stage 2 objective/cost-limit behavior, and
  rejection of missing/invalid Stage 1 cost, invalid stage and interval count
  mismatch;
- configuration validation invoked before model construction.

Run from repository root:

```bash
python3 -m unittest discover -s tests -v
```

The test suite requires Pyomo for the model-construction tests. If Pyomo is not
installed in the default interpreter, those tests are skipped with an explicit
reason; they are not reported as passed. Phase 08 verified the model tests with
Pyomo 6.11.0; Phase 09 verified the full suite with real HiGHS/highspy 1.16.1
(80 tests passed; see `docs/project-status.md` §11 and
`docs/solver-configuration.md`).

---

## 10. Limitations and Deferred Items

- Phase 08 performed no solver execution; Phase 09 integrates HiGHS in
  `src/optimization/solver.py`. Solver result extraction/export remains Phase 10;
  no optimality/infeasibility claim may be converted into a valid dispatch
  without the solver status checks in Phase 09.
- No result extraction, daily summary, CSV/JSON export, or performance
  indicator calculation is implemented (Phase 10).
- No post-solve residual verification or τ validation is implemented
  (Phase 11).
- No actual building data, verified equipment specifications or verified
  electrical topology are used. The common AC bus remains a temporary
  modeling assumption (D-08); inverter constraints remain inactive unless a
  limit is explicitly configured.
- `solar.max_ac_output_kw` tolerance (R-07) remains deferred; when a limit is
  configured, the current comparison remains strict/exact and no hidden
  tolerance is introduced.
- `solver_feasibility_tolerance: null` semantics (R-08) are resolved in Phase 09:
  null means no explicit HiGHS tolerance option is set and HiGHS defaults apply;
  numeric mapping to verified HiGHS options is documented in
  `docs/solver-configuration.md`.
- `pytest` is not installed; tests use standard-library `unittest`.
