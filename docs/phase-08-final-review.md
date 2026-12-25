# Phase 08 — Final Technical Review

**Document:** `docs/phase-08-final-review.md`  
**Phase:** 08 — Optimization Engine Development  
**Review date:** 2026-12-25  
**Status:** Accepted by project owner on 2026-12-25 — Phase 08 Completed (D-22)  
**Reviewed files:** `src/optimization/optimization_model.py`, `tests/test_optimization_model.py`, `docs/04-optimization-model.md`, `docs/optimization-engine.md`, `src/optimization/data_validator.py`  
**Related tests:** `tests/test_optimization_model.py`, `tests/test_data_validator.py`

---

## 1. Summary Decision

**Decision: `READY_TO_ACCEPT` for Phase 08.**

All four requested technical areas were verified against the approved mathematical specification and code. No **BLOCKING**, **HIGH** or **MEDIUM** issue was found. Three **LOW** test-coverage gaps and two deferred engineering/tolerance items are recorded for later phases; none prevents acceptance of the model-construction deliverables.

The verification was read-only: no code, configuration, dataset, existing documentation, solver integration or Git history was changed. Only this review report was created.

Test evidence: with Pyomo 6.11.0, `python3 -m unittest discover -s tests` completed with **65 tests passed, 0 failed, 0 skipped**. No solver was executed.

---

## 2. Technical Findings and Evidence

### 2.1 PV Inverter Constraint

**Result: SATISFIED — consistent with the V1 AC-boundary model, subject to pending physical topology validation (D-08).**

**Equation verified**

`src/optimization/optimization_model.py` lines 270–283 create the optional constraint:

```python
solar_max_ac_output_kw = solar.get("max_ac_output_kw")
if solar_max_ac_output_kw is not None:
    max_ac_output_kw = float(solar_max_ac_output_kw)

    def pv_inverter_limit_rule(m, t):
        return (
            m.pv_to_load_kw[t] + m.pv_to_battery_kw[t]
            <= max_ac_output_kw
        )

    model.pv_inverter_limit = pyo.Constraint(model.T, rule=pv_inverter_limit_rule)
```

A read-only Pyomo inspection with `max_ac_output_kw = 80.0` produced:

```text
pv_inverter_limit[1]:
    pv_to_load_kw[1] + pv_to_battery_kw[1] <= 80.0
    upper bound = 80.0
```

This matches the documented equations:

- `docs/04-optimization-model.md` §8.9 (lines 435–450):  
  \(P^{PV,load}_t + P^{PV,charge}_t \le P^{PV,max}\).
- `docs/optimization-engine.md` §5 (line 148): the same equation mapped to `pv_inverter_limit[t]`.

**Consistency with the AC boundary and other constraints**

- `solar.input_power_boundary` must equal `"ac"`; otherwise validation rejects the configuration (`data_validator.py` lines 213–217).
- `pv_to_battery_kw` is linked to battery charging by `solar_charging_allocation_equality` (`optimization_model.py` lines 207–212), so the inverter constraint limits both PV-to-load and PV-to-battery paths.
- `PV allocation` and `electrical_energy_balance` remain unchanged; curtailment is not counted as delivered PV in the inverter equation.
- The example configuration keeps `max_ac_output_kw: null`, so the constraint is absent unless explicitly configured. Test `test_optional_pv_inverter_limit_is_added_only_when_configured` (`tests/test_optimization_model.py` lines 272–281) confirms the component is absent with null and present with 24 indexed constraints when configured.

**Unverified physical assumptions / observations**

- **D-08 / INV-07:** The common AC bus is a temporary mathematical modeling boundary, not verified electrical topology. It is not verified whether PV and battery share the same inverter, use separate inverters, or use a hybrid topology. `docs/04` §8.9 explicitly states that this equation is appropriate only when the variables pass through the same relevant PV inverter boundary.
- The actual equipment AC output limit is not verified; `max_ac_output_kw` is an explicit configuration input and must not be treated as actual equipment data.
- The implementation activates the constraint whenever `max_ac_output_kw` is non-null; it does not verify engineering justification or topology. Verification of that justification remains an owner/engineering gate (D-08).
- `data_validator.py` lines 673–676 reject `pv_available_kw > max_ac_output_kw` strictly (R-07 deferred). Because `pv_to_load_kw + pv_to_battery_kw <= pv_available_kw` follows from PV allocation, the model inverter constraint is currently non-binding for validated inputs except at equality. This is consistent with the current specification but should be revisited if R-07 or the physical inverter boundary changes.

---

### 2.2 Battery SOC and Capacity

**Result: SATISFIED — configuration relationships, initial SOC, and Pyomo SOC bounds are correctly enforced.**

**Configuration validation evidence**

`src/optimization/data_validator.py` validates the enabled-battery parameters in `_validate_config_errors`:

- `nominal_capacity_kwh` must be finite and greater than zero (`positive=True`) — lines 235–241.
- `minimum_soc_kwh`, `maximum_soc_kwh` and `initial_soc_kwh` must be finite and non-negative — lines 242–262.
- Relationships are enforced at lines 302–321:
  - `maximum_soc_kwh <= nominal_capacity_kwh` — lines 302–306;
  - `minimum_soc_kwh <= maximum_soc_kwh` — lines 307–311;
  - `initial_soc_kwh >= minimum_soc_kwh` — lines 312–316;
  - `initial_soc_kwh <= maximum_soc_kwh` — lines 317–321.

Together with the non-negative check, this enforces:

\[
0 \le E^{min} \le E^{upper} \le E^{max}
\]

and

\[
E^{min} \le E^0 \le E^{upper}
\]

A read-only mutation check confirmed the expected validation messages:

```text
minimum_soc_kwh=-1: REJECTED -> must be non-negative
minimum_soc_kwh=140: REJECTED -> must not exceed maximum_soc_kwh
maximum_soc_kwh=160: REJECTED -> must not exceed nominal_capacity_kwh
initial_soc_kwh=5: REJECTED -> must not be below minimum_soc_kwh
initial_soc_kwh=140: REJECTED -> must not exceed maximum_soc_kwh
nominal_capacity_kwh=0: REJECTED -> must be greater than zero
```

Existing regression tests cover combinations in `tests/test_data_validator.py`:

- `test_invalid_battery_config_rejected` lines 363–381 covers `minimum_soc_kwh > maximum_soc_kwh`, `maximum_soc_kwh > nominal`, and `initial_soc_kwh < minimum_soc_kwh`;
- `test_zero_nominal_battery_capacity_with_positive_bounds_rejected` lines 520–530 and `test_enabled_zero_capacity_with_all_zero_soc_rejected` lines 532–549 cover R-05.

**Pyomo model evidence**

`src/optimization/optimization_model.py` lines 139–145 creates:

```python
model.battery_soc_kwh = pyo.Var(
    model.T,
    bounds=(
        float(battery["minimum_soc_kwh"]),
        float(battery["maximum_soc_kwh"]),
    ),
)
```

`battery_initial_soc_kwh` is created at lines 146–148 as a parameter and is used in the first-interval SOC equation (`soc_dynamics_rule`, lines 231–243). Read-only inspection with `minimum_soc_kwh=20`, `maximum_soc_kwh=120`, `initial_soc_kwh=120` produced:

```text
SOC var bounds t=1:  (20.0, 120.0)
SOC var bounds t=24: (20.0, 120.0)
initial param:       120.0
```

Test `test_variable_domains_and_bounds_match_specification` (`tests/test_optimization_model.py` lines 172–190) asserts the example configuration's SOC bounds `(15.0, 135.0)` and binary mode domain. The initial SOC is not a decision variable; its permitted range is enforced by configuration validation before model construction. No separate Pyomo initial-SOC constraint is required or added.

**Observation:** Existing `test_invalid_battery_config_rejected` does not contain a dedicated case for `initial_soc_kwh > maximum_soc_kwh` or negative `minimum_soc_kwh`; the code path is present and was verified by the read-only mutation check above. This is a test-coverage gap only (LOW-02).

---

### 2.3 Disabled Battery

**Result: SATISFIED — all battery flows are fixed to zero; SOC, binary mode, terminal SOC and degradation cost do not affect the model; tests verify the behavior.**

**Model evidence**

In `src/optimization/optimization_model.py`:

- `battery_enabled = bool(battery["enabled"])` — line 76.
- When disabled, degradation cost is set to `0.0` — lines 123–127:
  ```python
  model.battery_degradation_cost_rm_per_kwh = pyo.Param(
      initialize=float(battery["degradation_cost_rm_per_kwh"])
      if battery_enabled
      else 0.0
  )
  ```
- Disabled battery flows are fixed to zero with bounds `(0, 0)` — lines 161–165:
  ```python
  model.pv_to_battery_kw = pyo.Var(model.T, bounds=(0, 0))
  model.battery_charge_kw = pyo.Var(model.T, bounds=(0, 0))
  model.battery_discharge_kw = pyo.Var(model.T, bounds=(0, 0))
  ```
- The enabled-only branch creates `battery_mode`, `battery_soc_kwh`, battery parameters, charge/discharge limits, SOC dynamics and terminal SOC constraint — lines 134–160 and 214–263. None of these are created when disabled.
- PV allocation, electrical balance, Solar Surplus Charging equality and grid import limit remain active. Since `battery_charge_kw = pv_to_battery_kw = battery_discharge_kw = 0`, PV surplus is curtailed and grid import supplies remaining load.
- The primary cost expression (`optimization_model.py` lines 285–297) still contains structurally zero battery throughput terms when disabled, but all battery flows are fixed to zero and `C_deg = 0.0`; therefore they cannot affect the objective or constraints.

**Configuration validator evidence**

`data_validator.py` enforces the R-06 disabled-battery rules and tests cover them:

- `test_disabled_battery_minimal_config_accepted` (`tests/test_data_validator.py` lines 459–464);
- `test_disabled_battery_with_cyclic_policy_accepted` lines 466–472;
- `test_disabled_battery_with_minimum_policy_rejected` lines 474–487;
- `test_disabled_battery_with_target_policy_rejected` lines 489–502;
- `test_disabled_battery_with_non_null_terminal_values_rejected` lines 504–518.

**Model test evidence**

`test_disabled_battery_fixes_flows_and_omits_soc_and_terminal_constraint` (`tests/test_optimization_model.py` lines 236–270) verifies:

- `pv_to_battery_kw`, `battery_charge_kw` and `battery_discharge_kw` all have bounds `(0, 0)`;
- `battery_soc_kwh` and `battery_mode` are not present as variables;
- `terminal_soc_constraint`, `battery_soc_dynamics`, `battery_charge_limit` and `battery_discharge_limit` are not present as constraints;
- a dispatch with all battery flows set to zero satisfies every active constraint;
- the primary cost equals grid-only cost `1035.0` (with zero degradation cost).

Read-only inspection additionally confirmed `battery_degradation_cost_rm_per_kwh = 0.0` for the disabled model. **Minor test improvement:** the test does not explicitly assert the zero degradation parameter or the absence of enabled-only parameters; adding those assertions would make the proof more direct (LOW-03).

---

### 2.4 Stage 2 Objective

**Result: SATISFIED — Stage 2 cost constraint, mandatory epsilon, invalid-input handling and tests are correct.**

**Model evidence**

`src/optimization/optimization_model.py` lines 303–334:

```python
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
```

This implements `docs/04-optimization-model.md` §7.2 (lines 236–255):

\[
Z \le Z^* + \epsilon, \qquad \min Z_2 = \sum_{t\in T} P^{PV,curt}_t \Delta t
\]

Read-only Pyomo inspection with `stage2_objective_tolerance_rm = 0.01` and `stage1_optimal_cost_rm = 100.0` produced:

```text
stage2_cost_limit:
    primary_cost_rm <= 100.01
    upper bound = 100.01
stage2 objective:
    pv_curtailed_kw[1] + ... + pv_curtailed_kw[24]
```

**Mandatory epsilon and no hidden default**

- `epsilon = optimization.get("stage2_objective_tolerance_rm")` returns `None` when the key is null or absent.
- `epsilon is None` raises `ModelBuildError` before any Stage 2 model is returned (lines 304–309).
- No numeric fallback is assigned.
- `data_validator.py` validates non-null `stage2_objective_tolerance_rm` as finite and non-negative (lines 350–360), and `tests/test_data_validator.py` tests negative values at lines 440–443 and missing/null tolerance handling at lines 450–457.
- `stage1_optimal_cost_rm` rejects `None`, booleans, strings, `NaN`, infinity and negative values.

**Test evidence**

`tests/test_optimization_model.py`:

- `test_stage2_requires_configured_epsilon` lines 283–293: confirms `stage2_objective_tolerance_rm` is null in the example configuration and Stage 2 raises `ModelBuildError`.
- `test_stage2_curtails_subject_to_primary_cost_limit` lines 295–314: with `Z* = 1025.975` and `ε = 0.01`, confirms:
  - `stage2_cost_limit` exists;
  - upper bound is `1025.985` (`Z* + ε`);
  - primary cost body is `1025.975`;
  - all constraints are satisfied at the test dispatch;
  - Stage 2 objective equals `30.0` kWh of curtailment.
- `test_stage2_rejects_missing_or_invalid_stage1_cost_and_invalid_stage` lines 316–335: rejects `None`, `True`, `"100"`, `NaN`, `+inf`, `-1.0` and unknown stage.
- `test_interval_count_mismatch_rejected` lines 337–341 verifies horizon mismatch rejection.
- `test_invalid_configuration_rejected_before_model_construction` lines 343–347 verifies `validate_config()` is called before building the model.

**Observation:** A missing-key `stage2_objective_tolerance_rm` case is not separately tested at model build (explicit null is tested); both use the same `.get()` path. This is a LOW test-coverage note, not a functional defect.

---

## 3. Issues and Recommendations

| ID | Severity | Type | Finding | Recommendation |
|---|---|---|---|---|
| LOW-01 | LOW | Test coverage | `test_optional_pv_inverter_limit_is_added_only_when_configured` checks component presence and count, but does not assert the constraint equation `pv_to_load_kw + pv_to_battery_kw <= max_ac_output_kw` or its bound. The implementation is correct and was verified read-only. | Add an explicit constraint-expression/bound assertion in Phase 11/16 verification tests. |
| LOW-02 | LOW | Test coverage | `test_invalid_battery_config_rejected` does not explicitly include `initial_soc_kwh > maximum_soc_kwh` or negative SOC bounds; the validator implements those checks and they were verified read-only. | Add regression cases for both mutations. |
| LOW-03 | LOW | Test coverage | Disabled-battery model test proves fixed-zero flows, omitted SOC/mode/terminal components and grid-only cost, but does not explicitly assert `battery_degradation_cost_rm_per_kwh == 0.0` or absence of enabled-only parameters. Code behavior is correct. | Add explicit assertions to strengthen the disabled-battery test. |
| INFO-01 | Deferred / accepted assumption | Engineering / R-07 | PV inverter constraint relies on the temporary common AC bus assumption (D-08); PV/battery topology and actual inverter rating are unverified. The strict `pv_available_kw <= max_ac_output_kw` validation rule (R-07 deferred) makes the model constraint non-binding for validated inputs except at equality. | Carry topology validation and R-07 to a later approved phase; do not treat the configured limit as verified equipment data. |
| INFO-02 | Deferred | Solver tolerance | `solver_feasibility_tolerance: null` semantics remain unresolved (R-08). Not used by Phase 08 model construction. | Resolve and document in Phase 09 solver integration; do not introduce a hidden default. |

**Issue summary:** No BLOCKING, HIGH or MEDIUM issues were found. LOW items are test-strengthening recommendations only; current implementation behavior was verified as correct.

---

## 4. Items to Carry into Phase 09

1. **Solver execution and separation**
   - Integrate the configured solver (HiGHS preferred) without moving solver calls into `optimization_model.py`.
   - Check solver availability and report clear errors when unavailable.

2. **Stage 1 → Stage 2 workflow**
   - Solve the Stage 1 `primary` model first and obtain the optimal primary cost \(Z^*\).
   - Convert \(Z^*\) to a finite, non-negative Python number before passing `stage1_optimal_cost_rm` to Stage 2.
   - Refuse Stage 2 when `stage2_objective_tolerance_rm` is null/omitted; do not substitute ε, τ or a solver tolerance.
   - Preserve both primary operating cost and total curtailed PV energy for reporting.

3. **Solver status and failure handling**
   - Distinguish optimal, feasible-but-not-proven-optimal, infeasible, unbounded and solver failure results.
   - Capture solver status, termination condition and runtime.
   - Never present an infeasible/failed run as a valid dispatch schedule.

4. **Tolerance governance**
   - Resolve R-08 (`solver_feasibility_tolerance: null` semantics) explicitly during Phase 09.
   - Keep ε (RM), τ (kW) and solver feasibility tolerance separate; do not reintroduce hidden defaults.
   - Post-solve residual validation with τ remains Phase 11.

5. **Deferred technical assumptions**
   - Keep R-07 (`max_ac_output_kw` numeric tolerance) deferred unless the owner decides otherwise.
   - Do not activate or rely on PV inverter constraints for real data without verified topology/equipment information (D-08).
   - Preserve disabled-battery semantics into result processing (Phase 10): no fabricated SOC; report `null`/not applicable where required (D-06).

6. **Test strengthening (non-blocking)**
   - Add the LOW-01/LOW-02/LOW-03 assertions during Phase 11/16 test work.

---

## 5. Review Closure

This review found Phase 08 model construction ready for acceptance (`READY_TO_ACCEPT`) subject to project owner approval. No solver was run, no Phase 09 work was started, and no code, configuration, dataset or existing documentation was changed. This report is the only file created by the review.

**Post-review closure (2026-12-25):** The project owner accepted this review and marked Phase 08 Completed under D-22. LOW-01–LOW-03, R-07, R-08 and D-08 remain open follow-ups; Phase 09 remains pending/not started.
