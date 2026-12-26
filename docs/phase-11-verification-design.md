# Phase 11 — Technical Discovery and Verification Design

**Document:** `docs/phase-11-verification-design.md`\
**Phase:** 11 — Energy Balance and Model Verification\
**Step:** Step 3 — Owner Decision Formalization and Tolerance Calibration Plan\
**Date:** 2026-12-26\
**Mode:** Documentation-only design formalization; no implementation performed\
**Status:** OD-1 and OD-2 approved; OD-3 numeric calibration values not yet approved (Owner Decision Record and OD-3 calibration plan included)\
**Final recommendation:** `READY_FOR_IMPLEMENTATION_WITH_OWNER_DECISIONS`

---

## 1. Executive Summary

Phase 11 must provide an independent post-solve verification layer that checks whether an accepted optimization solution satisfies the approved V1 mathematical model and constraints. The layer must verify the actual solved dispatch; it must not rebuild or re-solve the optimization model and must not rely on the Pyomo constraint objects as the verification calculation.

The existing implementation is structurally suitable for independent verification:

- Phase 08 implements the approved MR-01 electrical balance (including `pv_to_battery_kw`) and Solar Surplus Charging constraints in `src/optimization/optimization_model.py`.
- Phase 09 implements HiGHS-only solving, strict `OPTIMAL` acceptance and accepted-solution handoff in `src/optimization/solver.py`.
- Phase 10 extracts full-precision values from the actual accepted solved model and currently forces `validation_status="not_validated"` in `src/optimization/result_processor.py` and `src/optimization/result_exporter.py`.
- `optimization.validation_residual_tolerance_kw` already exists in the configuration schema and is validated as a finite non-negative number or `null`, but it is not read by Phases 08–10. No numeric value is configured in `config/system_config.example.yaml`.

The proposed design defines independent residuals for electrical balance, PV allocation, Solar Surplus Charging, battery SOC dynamics and limits, charge/discharge limits and exclusivity, terminal SOC policies, grid import/export, objective and cost reconciliation, solver/workflow integrity and total energy accounting. It proposes a pure-Python verification layer consuming the accepted solved-model values, original validated intervals, validated configuration and solver/workflow metadata.

The following owner-confirmed design directions are applied in this refinement:

1. **MR-01 balance:** verification uses the approved electrical balance including PV-to-battery allocation (`P_PV,load + P_PV,charge + P_grid + P_discharge = L + P_charge`); the task-summary equation omitting `P_PV,charge` is not used.
2. **Existing kW tolerance key:** retain `optimization.validation_residual_tolerance_kw` as the primary power residual tolerance; no second kW tolerance key is introduced.
3. **Unit distinction:** kW, kWh and RM residuals are kept explicitly separate and never collapsed into one scalar.
4. **Two-stage handoff unchanged:** `solver.py` and the accepted-solution handoff are not modified. Stage 2 verification uses the accepted Stage 2 solution plus recorded Stage 1 objective metadata; the Stage 1 model is not required.
5. **Binary mode:** `battery_mode` is checked by exact binary membership; no dimensionless tolerance key is introduced.
6. **Deferred engineering decisions:** R-07 and D-08 remain deferred; mathematical verification does not claim physical engineering correctness.
7. **Phase 10 output unchanged:** `validation_status="not_validated"` remains unchanged; a separate Phase 11 verification report/status is produced before any future Phase 10 export change is considered.

Owner decisions **OD-1** and **OD-2** are now **APPROVED** and recorded formally below; **OD-3** (numeric tolerance values) remains **NOT YET APPROVED** pending execution of the tolerance calibration plan. No numeric tolerance values are invented or approved by this design step.

- **OD-1 — APPROVED (layered kWh tolerance policy):**
  1. Per-interval SOC transition residual `SOC-02`: `τ_kWh,interval = τ_kW × Δt` (derived from existing kW tolerance and model `Δt`).
  2. Stored-energy state checks `SOC-03`/`BAT-05`: use a separate explicit kWh tolerance key `optimization.validation_residual_tolerance_kwh`; do not automatically reuse the interval transition tolerance.
  3. Daily aggregate energy checks: define tolerance according to the actual residual calculation and horizon; do not automatically multiply a single-interval tolerance by 24 without technical justification. Formalized with explicit aggregate kWh key `optimization.validation_residual_tolerance_kwh_aggregate` to be calibrated under OD-3.
  4. `SOC-01` initial SOC configuration check remains exact configuration validation where appropriate; no flow-derived tolerance.
- **OD-2 — APPROVED (fail-closed RM reconciliation):**
  1. Introduce explicit `optimization.validation_residual_tolerance_rm`; do not reuse Stage 2 ε or kW/kWh tolerances.
  2. If the RM tolerance is null/unavailable, relevant required RM checks are `NOT_RUN` (never silent `PASSED`).
  3. Stage 2 primary-cost limit check (`OBJ-04`) is separate from solver-objective reconciliation checks (`OBJ-03` primary-stage recorded objective RM; `OBJ-05` Stage 2 curtailment objective kWh).
- **OD-3 — NOT YET APPROVED (tolerance calibration plan):**
  - Numeric values for all required tolerance keys must be selected from documented calibration evidence, recommended by the calibration report, and explicitly owner-approved/configured before any verification report may be `PASSED` or Phase 11 accepts constraint verification.
  - Until then, implementation must handle null/unset tolerances as fail-closed (`NOT_RUN`, overall `NOT_RUN`), and no numeric value may be assumed, borrowed from solver tolerance/ε, or invented.

Full formal decision record and OD-3 calibration plan are in the **Owner Decision Record and OD-3 Tolerance Calibration Plan** section at the end of this document; technical details are in §§7.2–7.6.

The design also records discrepancies discovered during discovery, notably the task-summary electrical-balance equation omitting `P_PV,charge` versus the approved MR-01 equation/implementation, unit distinctions between kW/kWh/RM, and stale documentation wording in `docs/04` and `docs/05`. Proposed documentation corrections are listed in §11.3 and are not applied in this documentation-only design step.

No source code, tests, configuration, datasets, optimization outputs or other documentation were modified. Only this design document was updated. No automated tests or optimization experiments were executed in this read-only design step.

---

## 2. Existing Implementation Assessment

### 2.1 Files inspected

**Implementation**
- `src/optimization/optimization_model.py` — V1 Pyomo model construction and constraints.
- `src/optimization/solver.py` — HiGHS integration, status/termination mapping, Stage 1/Stage 2 workflow and `AcceptedSolution` handoff.
- `src/optimization/result_processor.py` — accepted-solution validation, interval extraction, energy/cost/SOC calculations and summary construction.
- `src/optimization/result_exporter.py` — CSV/JSON serialization, output flags, rounding and file safety; enforces `validation_status="not_validated"`.
- `src/optimization/data_validator.py` — input and configuration validation, including `validation_residual_tolerance_kw`.
- `config/system_config.example.yaml` — illustrative configuration; relevant tolerance and SOC keys inspected.
- `config/system_config.yaml` — empty placeholder; inspected only, not modified.

**Tests**
- `tests/test_optimization_model.py`
- `tests/test_solver.py`
- `tests/test_results.py`
- `tests/test_data_validator.py` (tolerance/config/dataset validation relevant to this assessment)

**Documentation and data context**
- `docs/04-optimization-model.md`
- `docs/05-input-dataset-specification.md`
- `docs/optimization-engine.md`
- `docs/solver-configuration.md`
- `docs/phase-08-final-review.md`
- `docs/phase-09-final-review.md`
- `docs/phase-10-final-review.md`
- `docs/decision-log.md`
- `docs/project-status.md`
- `PROJECT-ROADMAP.md`
- `docs/sample-data-assumptions.md`
- `docs/functional-requirements.md`, `docs/non-functional-requirements.md`, `docs/requirements.md` (verification and tolerance requirement references)
- `docs/phase-05-owner-decision-brief.md`, `docs/phase-05-closure-assessment.md` (history of ε/τ governance)
- `data/synthetic/*.csv` inventory, headers and read-only profile summaries (not modified)
- `scripts/generate_synthetic_data.py` referenced only via sample-data documentation; not opened or run; datasets were not regenerated or modified

### 2.2 Actual implementation mapping

| Element | Actual implementation | Verified observation |
|---|---|---|
| Time horizon | `model.T = 1..24`; `model.delta_t_hours = simulation.interval_minutes / 60` | V1 validated interval is 60 minutes, so `Δ t = 1.0 h`; intervals are 1-based in model order. |
| Building load | `model.building_load_kw[t]` [kW] | From validated interval `building_load_kw`; no load shedding variable. |
| Available PV | `model.pv_available_kw[t]` [kW] | From validated interval input at the AC modeling boundary. |
| Grid tariff | `model.grid_tariff_rm_per_kwh[t]` [RM/kWh] | From validated interval input; negative tariffs rejected. |
| PV to load | `model.pv_to_load_kw[t]` [kW] | Non-negative continuous variable. |
| PV to battery | `model.pv_to_battery_kw[t]` [kW] | Non-negative continuous variable; fixed `(0, 0)` when battery disabled. |
| PV curtailment | `model.pv_curtailed_kw[t]` [kW] | Non-negative continuous variable. |
| Grid import | `model.grid_import_kw[t]` [kW] | Non-negative continuous variable; no grid export variable exists. |
| Battery charge | `model.battery_charge_kw[t]` [kW] | Non-negative continuous variable; fixed `(0, 0)` when disabled. |
| Battery discharge | `model.battery_discharge_kw[t]` [kW] | Non-negative continuous variable; fixed `(0, 0)` when disabled. |
| Battery SOC | `model.battery_soc_kwh[t]` [kWh] | Created only when battery enabled; bounds `[minimum_soc_kwh, maximum_soc_kwh]`. |
| Battery mode | `model.battery_mode[t]` | Binary variable created only when battery enabled. |
| Battery parameters | `battery_initial_soc_kwh`, `battery_maximum_charge_power_kw`, `battery_maximum_discharge_power_kw`, `battery_charging_efficiency`, `battery_discharging_efficiency` | Created only when battery enabled. |
| Degradation cost parameter | `model.battery_degradation_cost_rm_per_kwh` [RM/kWh AC-side throughput] | `battery.degradation_cost_rm_per_kwh` when enabled; `0.0` when disabled. |
| Grid import limit | `model.grid_maximum_import_power_kw` [kW] | From `grid.maximum_import_power_kw`; non-negative. |
| Optional PV inverter limit | `model.pv_inverter_limit` [kW] | Created only when `solar.max_ac_output_kw` is non-null; constraint `pv_to_load_kw[t] + pv_to_battery_kw[t] <= max_ac_output_kw`. D-08/R-07 remain open. |
| Primary cost expression | `model.primary_cost_rm` [RM] | `sum_t Δt × (grid_tariff[t] × grid_import_kw[t] + C_deg × (charge[t] + discharge[t]))`. |
| Stage 1 objective | `model.objective = minimize(primary_cost_rm)` | Unit RM. |
| Stage 2 objective | `minimize(sum_t pv_curtailed_kw[t] × Δt)` subject to `primary_cost_rm <= stage1_optimal_cost_rm + ε` | Objective is curtailed PV energy [kWh]; `ε` is RM. |

### 2.3 Constraints actually constructed

The implementation constructs these constraints, matching `docs/04` §§8.1–8.12 except for the pending engineered topology assumptions noted below:

1. `pv_allocation_balance[t]`: `pv_to_load_kw[t] + pv_to_battery_kw[t] + pv_curtailed_kw[t] == pv_available_kw[t]`.
2. `electrical_energy_balance[t]`: `pv_to_load_kw[t] + pv_to_battery_kw[t] + grid_import_kw[t] + battery_discharge_kw[t] == building_load_kw[t] + battery_charge_kw[t]` (MR-01 approved form, including PV-to-battery).
3. `pv_serves_building_load_first[t]`: `pv_to_load_kw[t] == pv_load_min_kw[t]`, where `pv_load_min_kw[t] = min(building_load_kw[t], pv_available_kw[t])`.
4. `pv_charging_surplus_limit[t]`: `pv_to_battery_kw[t] <= pv_surplus_max_kw[t]`, where `pv_surplus_max_kw[t] = max(0, pv_available_kw[t] - building_load_kw[t])`.
5. `solar_charging_allocation_equality[t]`: `battery_charge_kw[t] == pv_to_battery_kw[t]`.
6. `battery_charge_limit[t]` (enabled only): `battery_charge_kw[t] <= battery_maximum_charge_power_kw × battery_mode[t]`.
7. `battery_discharge_limit[t]` (enabled only): `battery_discharge_kw[t] <= battery_maximum_discharge_power_kw × (1 - battery_mode[t])`.
8. `battery_soc_dynamics[t]` (enabled only): `battery_soc_kwh[t] == previous_soc + η_c × battery_charge_kw[t] × Δt - battery_discharge_kw[t] × Δt / η_d`, where `previous_soc = battery_initial_soc_kwh` for `t=1`, otherwise `battery_soc_kwh[t-1]`.
9. `terminal_soc_constraint` (enabled only): cyclic `SOC_24 == E0`; minimum `SOC_24 >= terminal_soc_minimum_kwh`; target `SOC_24 == terminal_soc_target_kwh`.
10. `grid_import_limit[t]`: `grid_import_kw[t] <= grid_maximum_import_power_kw`.
11. `pv_inverter_limit[t]` (optional, only when `solar.max_ac_output_kw` is configured): `pv_to_load_kw[t] + pv_to_battery_kw[t] <= max_ac_output_kw`.

Disabled battery: `battery_soc_kwh`, `battery_mode`, SOC dynamics, battery charge/discharge limits and terminal SOC constraint are not created; `pv_to_battery_kw`, `battery_charge_kw`, `battery_discharge_kw` have bounds `(0, 0)`. Phase 10 extraction treats an unloaded fixed-zero variable with bounds `(0, 0)` as `0.0`; verification must use the same convention without fabricating values.

### 2.4 Solver/workflow handoff actually available

`solve_optimization()` returns `OptimizationSolveResult` with:

- `outcome`: `OPTIMAL_TWO_STAGE`, `STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `STAGE1_FALLBACK` or `NO_VALID_DISPATCH`.
- `stage1`: `StageSolveResult` metadata (`status`, `accepted`, termination, objective value/bound, runtime, solution-loading flag, tolerance configuration and applied options).
- `stage2`: `StageSolveResult | None`.
- Workflow flags: `selected_stage`, `fallback_used`, `complete`, `two_stage_complete`, `valid_dispatch_available`, Stage 2 skip/failure metadata.
- `accepted_solution`: `AcceptedSolution(stage, model, stage_result, outcome)` for accepted outcomes; `None` for `NO_VALID_DISPATCH`.

Outcome-to-model mapping verified in implementation:

| Outcome | `accepted_solution.stage` | Accepted model | Notes |
|---|---|---|---|
| `OPTIMAL_TWO_STAGE` | `"curtailment"` | solved Stage 2 model | Stage 1 model is not retained in `accepted_solution`. |
| `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` | `"primary"` | solved Stage 1 model | ε is unset; Stage 2 not built. |
| `STAGE1_FALLBACK` | `"primary"` | solved Stage 1 model | Failed/non-optimal Stage 2 model is never selected. |
| `NO_VALID_DISPATCH` | n/a | `None` | Extraction/verification must not pass; no valid dispatch exists. |

Phase 10 extraction validates handoff consistency, model/interval consistency, full-precision values, costs, SOC and summary fields. Its cost consistency check (`math.isclose(..., rel_tol=1e-9, abs_tol=1e-9)`) is an internal arithmetic guard only and is **not** an approved Phase 11 numerical tolerance or residual-validation policy.

### 2.5 Discrepancies discovered

| ID | Discrepancy / observation | Impact |
|---|---|---|
| D-11-01 | The Phase 11 task text states the balance as `P(PV,load) + P(grid) + P(discharge) = L + P(charge)`, which omits `P(PV,charge)` on the supply side. The approved MR-01 equation in `docs/04` §8.2 and the implementation is `P(PV,load) + P(PV,charge) + P(grid) + P(discharge) = L + P(charge)`. With the Solar Surplus equality `P(charge) = P(PV,charge)`, the full balance simplifies to `P(PV,load) + P(grid) + P(discharge) = L`, not the task text's `L + P(charge)`. | The verification design must use the approved MR-01 full balance and separately verify Solar Surplus equality. The task-summary form must not replace the approved equation. No model change is proposed. |
| D-11-02 | `optimization.validation_residual_tolerance_kw` exists in the configuration schema and is validated as finite non-negative or `null` (`data_validator.py`), but no Phase 08/09/10 source module reads it; no numeric value is configured (`null` in example config). | Phase 11 must consume it and fail closed when unset; it must not reinterpret solver or ε tolerances as τ. |
| D-11-03 | τ is defined in **kW** and is referenced for energy/PV balance checks, while SOC transition/limit/terminal checks are in **kWh**; `docs/04` §12.3, FR-035 and NFR-004 mention SOC checks within τ without specifying an energy conversion. | Resolved by approved OD-1 layered policy: derived interval conversion `τ_kWh,interval = τ_kW × Δt` for `SOC-02`; separate state kWh key for `SOC-03`/`BAT-05`; aggregate checks define tolerance from actual residual/horizon without automatic N×; `SOC-01` exact config. See §7.3. |
| D-11-04 | No validation tolerance in **RM** exists for independent cost/objective reconciliation. `stage2_objective_tolerance_rm` ε is the Stage 2 primary-cost relaxation limit, and the Phase 10 `math.isclose(..., 1e-9)` guard is an unapproved internal comparison tolerance. | Resolved by approved OD-2 fail-closed policy: introduce `optimization.validation_residual_tolerance_rm`; null/unavailable → relevant checks `NOT_RUN`; keep ε and cost-limit check separate from solver-objective reconciliation; no hidden RM tolerance. |
| D-11-05 | `AcceptedSolution` retains only the selected model. For `OPTIMAL_TWO_STAGE`, the accepted model is Stage 2; the Stage 1 solved dispatch/model is not retained. Only Stage 1 solver metadata (`objective_value`) remains. | Accepted limitation under the confirmed direction to keep Stage 1 handoff unchanged: Stage 2 dispatch/objective/cost limit can be verified against recorded Stage 1 objective metadata, but Stage 1 dispatch/objective cannot be independently recomputed. See §8.3. |
| D-11-06 | `battery_mode` is dimensionless binary; τ is kW and there is no dimensionless integrality tolerance key. | Resolved by confirmed direction: exact binary membership (`y_t ∈ {0,1}`) is required; no dimensionless tolerance key is introduced. |
| D-11-07 | `docs/05` §5.2 still contains a pre-D-25 sentence saying the owner decision on `dataset_type="real"` is required; D-25 (2026-12-26) and Phase 10 implementation/closure state that only `synthetic`, `historical`, `forecast`, `scenario` are accepted and `real` is rejected. | Documentation inconsistency only; proposed precise replacement is recorded in §11.3. Not applied in this step; not a Phase 11 blocker. |
| D-11-08 | `docs/04` header status remains “Draft — Updated with approved Phase 05 decisions ... subject to engineering review” while implementation and final reviews treat it as the mathematical source of truth. | Documentation status cleanup proposed in §11.3; mathematical content and approved decisions are unchanged. Not applied in this step. |

---

## 3. Mathematical Verification Equations

All symbols below refer to actual implementation components. Verification uses the **accepted solver solution** and original validated intervals/configuration; it does not evaluate Pyomo constraint expressions.

### 3.1 Electrical energy balance (MR-01)

For each interval \(t \in \{1,\ldots,24\}\), with \(\Delta t\) in hours:

\[
r^{EB}_t =
P^{PV,load}_t + P^{PV,charge}_t + P^{grid}_t + P^{discharge}_t
- L_t - P^{charge}_t \quad [\text{kW}]
\]

Acceptance: \(\max_t |r^{EB}_t| \le \tau_{kW}\).

The simplified post-substitution form

\[
r^{EB,s}_t = P^{PV,load}_t + P^{grid}_t + P^{discharge}_t - L_t
\]

is valid only when `SC-01` (`P_charge = P_PV,charge`) also passes; report it as a diagnostic only, not as the primary verification residual. The task-summary equation omitting `P_PV,charge` is not used (D-11-01).

### 3.2 PV allocation and Solar Surplus Charging

\[
r^{PV}_t = P^{PV,load}_t + P^{PV,charge}_t + P^{PV,curt}_t - PV^{avail}_t \quad [\text{kW}]
\]

\[
r^{PV,min}_t = P^{PV,load}_t - \min(L_t, PV^{avail}_t) \quad [\text{kW}]
\]

\[
v^{PV,surplus}_t = \max\left(0,\; P^{PV,charge}_t - \max(0, PV^{avail}_t - L_t)\right) \quad [\text{kW}]
\]

\[
r^{SC}_t = P^{charge}_t - P^{PV,charge}_t \quad [\text{kW}]
\]

\[
v^{NG}_t = \max(0, P^{grid}_t, P^{discharge}_t) \quad \text{only when } PV^{avail}_t \ge L_t \quad [\text{kW}]
\]

The last condition is a consequence of load-first PV service plus balance and Solar Surplus equality; it independently checks that surplus PV does not induce grid import or discharge. When \(PV^{avail}_t < L_t\), `PV-03` and `SC-01` force `pv_to_battery_kw = battery_charge_kw = 0` within tolerance, and grid import/discharge may supply the deficit.

### 3.3 Battery SOC transition, limits and terminal policy

For enabled battery, \(SOC_0 = E^0\):

\[
r^{SOC}_t = SOC_t - SOC_{t-1} - \eta_c P^{charge}_t \Delta t
+ \frac{P^{discharge}_t \Delta t}{\eta_d} \quad [\text{kWh}]
\]

\[
v^{SOC,min}_t = \max(0, E^{min} - SOC_t), \qquad
v^{SOC,max}_t = \max(0, SOC_t - E^{upper}) \quad [\text{kWh}]
\]

Terminal policy:

- cyclic: \(r^{term}_N = SOC_N - E^0\)
- minimum: \(v^{term}_N = \max(0, E^{terminal,min} - SOC_N)\)
- target: \(r^{term}_N = SOC_N - E^{terminal,target}\)

All terminal residuals/violations are in kWh. Under **approved OD-1**, the checks have distinct residual interpretations:

- per-interval SOC transition residual `SOC-02`: \(\tau_{kWh,interval} = \tau_{kW} \times \Delta t\) (approved dimensional conversion of interval power residual to interval energy);
- stored-energy state checks `SOC-03` and `BAT-05`: \(\tau_{kWh,state}\) from the separate explicit key `optimization.validation_residual_tolerance_kwh`; do not automatically reuse `τ_kWh,interval` or assume identical residual interpretation;
- initial SOC relation `SOC-01`: exact configuration/bound check (the input validator already enforces it); no flow-derived tolerance is applied.

For V1 `Δt = 1 h` the numeric magnitude of the interval conversion is unchanged, but the unit and residual interpretation are explicit. `nominal_capacity_kwh` is the SOC% reporting denominator only; it is not substituted for `E_upper`.

Battery power limits and mode:

\[
v^{charge}_t = \max(0, P^{charge}_t - P^{charge,max} y_t) \quad [\text{kW}]
\]

\[
v^{discharge}_t = \max(0, P^{discharge}_t - P^{discharge,max}(1 - y_t)) \quad [\text{kW}]
\]

\[
v^{excl}_t = \min(P^{charge}_t, P^{discharge}_t) \quad [\text{kW}]
\]

Mode binary violation: \(v^{mode}_t = \min(|y_t|, |1 - y_t|)\) [dimensionless]. Acceptance is exact zero (`y_t ∈ {0,1}`) per the confirmed design direction.

Disabled battery: SOC dynamics, SOC bounds, terminal SOC, mode, charge/discharge power limits and exclusivity are `NOT_APPLICABLE`; fixed-zero flows are checked directly.

### 3.4 Grid import/export

\[
v^{grid,min}_t = \max(0, -P^{grid}_t) \quad [\text{kW}]
\]

\[
v^{grid,max}_t = \max(0, P^{grid}_t - P^{grid,max}) \quad [\text{kW}]
\]

Grid export: V1 model has no export variable and configuration validation requires `grid.export_enabled: false`; export is structurally absent. Mathematical grid-import balance consistency is `EB-01`; no grid charging is enforced by `SC-01` + `PV-03` (and `PV-02`).

### 3.5 Objective and cost reconciliation

For each interval:

\[
C^{grid,calc}_t = C^{grid}_t \times P^{grid}_t \times \Delta t \quad [\text{RM}]
\]

\[
C^{deg,calc}_t = C^{deg} \times (P^{charge}_t + P^{discharge}_t) \times \Delta t \quad [\text{RM}]
\]

\[
Z^{primary,calc} = \sum_t (C^{grid,calc}_t + C^{deg,calc}_t) \quad [\text{RM}]
\]

For Stage 2, denote the dimensionally distinct quantities explicitly:

- \(Z^{stage1,opt}_{primary}\) [RM] — recorded Stage 1 optimal primary operating cost (`solve_result.stage1.objective_value`);
- \(Z^{stage2,primary,calc}\) [RM] — Stage 2 primary operating cost independently recalculated from the accepted Stage 2 dispatch (`Z^{primary,calc}` evaluated on Stage 2 values);
- \(Z^{stage2,curtail,calc}\) [kWh] — Stage 2 curtailment objective independently recalculated as \(\sum_t P^{PV,curt}_t \Delta t\);
- \(\epsilon\) [RM] — `optimization.stage2_objective_tolerance_rm`, the allowed Stage 2 primary-cost relaxation relative to \(Z^{stage1,opt}_{primary}\);
- `stage2.objective_value` [kWh] — solver-reported Stage 2 curtailment objective (not an RM cost quantity).

Stage 1/primary or fallback accepted model (`STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `STAGE1_FALLBACK`): reconcile recalculated primary cost \(Z^{primary,calc}\) [RM] with recorded primary-stage solver objective `stage1.objective_value` [RM] within τ_RM (`OBJ-03`).

Stage 2 accepted model (`OPTIMAL_TWO_STAGE`) — two distinct checks:

1. **Stage 2 primary-cost limit check (`OBJ-04`) [RM]:** recompute \(Z^{stage2,primary,calc}\) [RM] from accepted Stage 2 dispatch and check:
   \[
   v^{S2}_{cost} = \max\left(0,\; Z^{stage2,primary,calc} - \left(Z^{stage1,opt}_{primary} + \epsilon\right)\right) \quad [\text{RM}]
   \]
   against τ_RM. ε is part of the constraint limit; τ_RM is the residual tolerance. This is the only comparison of Stage 2 primary cost with the Stage 1 primary-cost optimum.
2. **Stage 2 solver-objective reconciliation (`OBJ-05`) [kWh]:** independently compute curtailment objective \(Z^{stage2,curtail,calc}\) [kWh] and compare with recorded solver objective `stage2.objective_value` [kWh]:
   \[
   r^{S2}_{curt} = Z^{stage2,curtail,calc} - \texttt{stage2.objective\_value} \quad [\text{kWh}]
   \]
   against `τ_kWh,aggregate`. Stage 2 solver objective is curtailment energy, not primary cost; it must never be compared with \(Z^{stage1,opt}_{primary}\) [RM], \(Z^{stage2,primary,calc}\) [RM] or \(\epsilon\) [RM]. There is no recorded Stage 2 primary-cost solver objective; the Stage 2 cost-limit check (`OBJ-04`) and solver-objective reconciliation (`OBJ-05`) remain separate.

Only grid import cost and battery degradation cost are included; no demand, fixed, tax, export-credit or other unmodeled billing components may be added (D-MR-07).

### 3.6 Total energy accounting

Using full-precision interval values and \(\Delta t\):

\[
E^{load} = \sum_t L_t \Delta t,\quad
E^{PV,avail} = \sum_t PV^{avail}_t \Delta t,\quad
E^{grid} = \sum_t P^{grid}_t \Delta t
\]

and similarly for PV-to-load, PV-to-battery, curtailed PV, battery charge and discharge. These daily quantities are sums over \(N\) intervals; a per-interval power tolerance does not by itself bound a single-day sum. Checks:

\[
\left|E^{PV,load}+E^{PV,charge}+E^{PV,curt}-E^{PV,avail}\right| \le \tau_{kWh,aggregate}
\]

\[
\left|E^{PV,load}+E^{PV,charge}+E^{grid}+E^{discharge}-E^{load}-E^{charge}\right| \le \tau_{kWh,aggregate}
\]

For enabled battery:

\[
\left|SOC_N - E^0 - \left(\eta_c E^{charge} - \frac{E^{discharge}}{\eta_d}\right)\right| \le \tau_{kWh,aggregate}
\]

where `τ_kWh,aggregate` is the explicit aggregate kWh tolerance from `optimization.validation_residual_tolerance_kwh_aggregate` (approved OD-1 policy; numeric value OD-3 pending), defined according to the actual aggregate residual calculation and horizon. It is **not** automatically `N_intervals × τ_kWh,interval`; no factor of 24 is assumed without technical justification. For cyclic terminal policy, `SOC_N - E0` must also satisfy the terminal check using \(\tau_{kWh,state}\); for minimum/target policies the terminal residual is the policy residual described in §3.3 with \(\tau_{kWh,state}\).

---

## 4. Variable and Configuration Mapping

### 4.1 Model variables and parameters

| Mathematical quantity | Implementation name | Unit | Availability | Notes |
|---|---|---|---|---|
| \(t\) / interval index | `model.T` (`1..24`) | index | Always | Validated V1 daily horizon. |
| \(\Delta t\) | `model.delta_t_hours` | h | Always | `simulation.interval_minutes / 60`; V1 = 1.0. |
| \(L_t\) | `model.building_load_kw[t]` / `ValidatedInterval.building_load_kw` | kW | Always | Input, non-negative. |
| \(PV^{avail}_t\) | `model.pv_available_kw[t]` / `ValidatedInterval.pv_available_kw` | kW | Always | Input at AC boundary; non-negative. |
| \(C^{grid}_t\) | `model.grid_tariff_rm_per_kwh[t]` / `ValidatedInterval.grid_tariff_rm_per_kwh` | RM/kWh | Always | Input non-negative; no negative tariff. |
| \(PV^{load,min}_t\) | `model.pv_load_min_kw[t]` | kW | Always | `min(L_t, PVavail_t)`; derived input. |
| \(PV^{surplus,max}_t\) | `model.pv_surplus_max_kw[t]` | kW | Always | `max(0, PVavail_t - L_t)`; derived input. |
| \(P^{grid,max}\) | `model.grid_maximum_import_power_kw` | kW | Always | `grid.maximum_import_power_kw`; non-negative. |
| \(C^{deg}\) | `model.battery_degradation_cost_rm_per_kwh` | RM/kWh | Always | Configured value when enabled; `0.0` when disabled. |
| \(P^{PV,load}_t\) | `model.pv_to_load_kw[t]` | kW | Always | Continuous, non-negative. |
| \(P^{PV,charge}_t\) | `model.pv_to_battery_kw[t]` | kW | Always | Continuous, non-negative; fixed `(0,0)` when disabled. |
| \(P^{PV,curt}_t\) | `model.pv_curtailed_kw[t]` | kW | Always | Continuous, non-negative. |
| \(P^{grid}_t\) | `model.grid_import_kw[t]` | kW | Always | Continuous, non-negative; no export variable. |
| \(P^{charge}_t\) | `model.battery_charge_kw[t]` | kW | Always | Continuous, non-negative; fixed `(0,0)` when disabled. |
| \(P^{discharge}_t\) | `model.battery_discharge_kw[t]` | kW | Always | Continuous, non-negative; fixed `(0,0)` when disabled. |
| \(SOC_t\) | `model.battery_soc_kwh[t]` | kWh | Enabled only | Bounds `[minimum_soc_kwh, maximum_soc_kwh]`; absent when disabled. |
| \(y_t\) | `model.battery_mode[t]` | binary/dimensionless | Enabled only | Absent when disabled. |
| \(E^0\) | `model.battery_initial_soc_kwh` / `battery.initial_soc_kwh` | kWh | Enabled only | Not a decision variable; config validated within SOC bounds. |
| \(E^{min}, E^{upper}\) | `battery.minimum_soc_kwh`, `battery.maximum_soc_kwh` | kWh | Enabled config | Also bounds on `battery_soc_kwh`. |
| \(E^{max}\) | `battery.nominal_capacity_kwh` | kWh | Enabled config | SOC% reporting denominator only, not upper operation limit. |
| \(P^{charge,max}, P^{discharge,max}\) | `model.battery_maximum_charge_power_kw`, `model.battery_maximum_discharge_power_kw` | kW | Enabled only | Configured limits. |
| \(\eta_c, \eta_d\) | `model.battery_charging_efficiency`, `model.battery_discharging_efficiency` | dimensionless | Enabled only | Config validated `0 < eta <= 1`. |
| Terminal policy | `simulation.terminal_soc_policy` (`cyclic`, `minimum`, `target`) | — | Config | Optional values: `simulation.terminal_soc_minimum_kwh`, `simulation.terminal_soc_target_kwh` [kWh]. |
| Optional PV inverter limit | `solar.max_ac_output_kw` / `model.pv_inverter_limit` | kW | Only if configured | Constraint `pv_to_load_kw + pv_to_battery_kw <= max_ac_output_kw`; D-08/R-07 remain open. |
| Primary cost | `model.primary_cost_rm` / `StageSolveResult.objective_value` (Stage 1) | RM | Always / accepted stage | Model expression; independent verifier recomputes from dispatch. |
| Stage 2 curtailment objective | `model.objective` expression / `stage2.objective_value` | kWh | Stage 2 only | Minimize `sum pv_curtailed_kw * delta_t_hours`. |
| Stage 2 cost limit | `stage1.objective_value + stage2_objective_tolerance_rm` | RM | Stage 2 only | Constraint `primary_cost_rm <= limit`; verify independently from cost recomputation. |

### 4.2 Configuration keys and tolerances

| Key | Unit | Existing validation/behavior | Phase 11 relevance |
|---|---|---|---|
| `optimization.solver` | — | Must equal `"highs"` (`SUPPORTED_SOLVERS={"highs"}`). | Solver/workflow integrity check; no rebuild/re-solve. |
| `optimization.objective` | — | Must equal `"minimize_operating_cost"`. | Stage 1 objective context. |
| `optimization.secondary_objective` | — | Must equal `"minimize_pv_curtailment"`. | Stage 2 objective context. |
| `optimization.stage2_objective_tolerance_rm` | RM | Finite non-negative or `null`; Stage 2 blocked when unset. | ε; not a residual validation tolerance; used in Stage 2 cost-limit check. |
| `optimization.validation_residual_tolerance_kw` | kW | Finite non-negative or `null`; schema exists; **not used** by Phases 08–10; example config is `null`. | Approved primary τ for all power residuals (balance, PV allocation, grid import limit, battery power limits, optional inverter limit); must block PASSED when unset; no second kW key; numeric value OD-3 pending. |
| `optimization.validation_residual_tolerance_kwh` (approved OD-1; schema implemented in Phase 11 Step 4, value OD-3 pending) | kWh | Explicit stored-energy state tolerance key; finite non-negative or `null`; no numeric value approved yet. | Applies to `SOC-03` and `BAT-05`; do not automatically reuse derived `τ_kWh,interval`; null/unset ⇒ required state checks `NOT_RUN`, overall not `PASSED`; numeric value OD-3. |
| `optimization.validation_residual_tolerance_kwh_aggregate` (approved OD-1 aggregate policy; schema implemented in Phase 11 Step 4, value OD-3 pending) | kWh | Explicit aggregate kWh tolerance key; finite non-negative or `null`; no numeric value approved yet. | Applies to horizon-summed `EA-01`–`EA-04` and Stage 2 curtailment objective `OBJ-05` if gated; define from actual residual calculation and horizon, not automatic `24 × τ_kWh,interval`; null/unset ⇒ checks `NOT_RUN`, overall not `PASSED`; numeric value OD-3. |
| `optimization.validation_residual_tolerance_rm` (approved OD-2; schema implemented in Phase 11 Step 4, value OD-3 pending) | RM | Explicit RM validation key for fail-closed cost/objective reconciliation; finite non-negative or `null`; no numeric value approved yet. | Applies to `OBJ-01`–`OBJ-04`; null/unavailable ⇒ relevant required checks `NOT_RUN`, overall not `PASSED`; never use ε or Phase 10 `math.isclose(1e-9)`; numeric value OD-3. |
| `optimization.solver_feasibility_tolerance` | solver-specific | `null` leaves HiGHS options unset (HiGHS defaults); numeric finite ≥ `1e-10` maps to `primal_feasibility_tolerance` and `mip_feasibility_tolerance` only. Verified defaults in Phase 09: primal `1e-7`, MIP `1e-6` (highspy 1.16.1). | Record in report; **must not** be used as independent residual tolerance or conflated with τ/ε. |
| `solar.max_ac_output_kw` | kW | Finite non-negative or `null`; input validator strictly rejects `pv_available_kw > max_ac_output_kw` (R-07 tolerance unresolved); model constraint optional. | Conditional `PV-04` check; D-08 topology assumption remains; R-07 not resolved. |
| `simulation.terminal_soc_policy` and terminal keys | — / kWh | `cyclic`, `minimum`, `target`; policy-specific value validation; disabled battery allows only cyclic and null terminal values. | Terminal SOC check logic; disabled battery `NOT_APPLICABLE`. |
| `battery.enabled` and battery keys | — / kWh / kW / dimensionless / RM/kWh | Enabled requires complete numeric parameters (`nominal > 0`, SOC bounds and initial SOC valid, efficiencies `(0,1]`, power limits nonnegative); disabled requires zero flows/SOC omitted and cyclic-only policy. | Determines applicability of battery checks; disabled behavior check. |
| `grid.import_enabled`, `grid.export_enabled`, `grid.maximum_import_power_kw` | — / kW | Import must be true; export must be false; max import finite nonnegative. | Grid checks and structural export check. |

### 4.3 Solver/workflow metadata mapping

| Verification input | Source field | Use |
|---|---|---|
| Outcome | `OptimizationSolveResult.outcome` | Eligibility and selected workflow mapping. |
| Stage 1 result | `OptimizationSolveResult.stage1` (`StageSolveResult`) | Accepted/OPTIMAL status, objective value, runtime, tolerance metadata. |
| Stage 2 result | `OptimizationSolveResult.stage2` | Stage 2 acceptance/non-optimal diagnostics; optional for Stage 1-only/fallback. |
| Selected stage | `OptimizationSolveResult.selected_stage` | Must match accepted model stage mapping. |
| Valid dispatch flag | `OptimizationSolveResult.valid_dispatch_available` | Must be true; false means no validation pass. |
| Accepted handoff | `OptimizationSolveResult.accepted_solution` (`AcceptedSolution`) | Stage, actual solved model and accepted `StageSolveResult`; source of variable values. |
| Applied solver options | `StageSolveResult.solver_tolerance_config`, `applied_solver_options` | Report configured solver tolerance metadata; not verification acceptance threshold. |
| Stage 2 failure metadata | `stage2_failure_kind`, `stage2_failure_message`, `stage2_skipped_reason` | Workflow diagnostic/report context. |

---

## 5. Independent Residual Calculation Methodology

### 5.1 Independence principle

The verifier must consume values, not Pyomo constraint definitions:

1. **Inputs:** `OptimizationSolveResult` (with accepted handoff), original validated `Sequence[ValidatedInterval]`, validated configuration mapping, and optionally Phase 10 `ProcessedOptimizationResults` for full-precision processed-result reconciliation (serialized CSV/JSON export-file reconciliation is excluded from the current implementation scope; see EA-05 note).
2. **Neutral snapshot:** a verifier adapter reads the accepted model’s variable and parameter values into plain Python floats (and, for disabled battery fixed-zero variables with bounds `(0, 0)`, records exact `0.0` only for those fixed-zero variables; absent SOC/mode are `None` and checks are `NOT_APPLICABLE`). It must not evaluate `model.electrical_energy_balance`, `model.pv_allocation_balance`, `model.battery_soc_dynamics`, `model.primary_cost_rm`, `pyo.value(constraint.body)` or other Pyomo constraint expressions as the acceptance calculation.
3. **Independent arithmetic:** all residuals are calculated directly from the formulas in §3 using the snapshot, original interval inputs/configuration and model parameter values (or config values where documented). Pyomo model objects never enter the report schema or serialized output.
4. **No reconstruction/re-solve:** the verifier must not call `build_optimization_model()` or any HiGHS/solver API. It validates the existing handoff and reads the already-solved model. Tests should patch the builder and solver to fail if called during verification.
5. **No rounded values:** verification uses full-precision floats from the solved model. Phase 10 serialization rounding (`Decimal` six-decimal `ROUND_HALF_UP`) is not used for residual calculations. The original design proposal for optional output reconciliation also included comparing deterministic serialized values to expected rounded forms; the current Phase 11 implementation reconciles full-precision processed values only and explicitly excludes serialized CSV/JSON export-file/rounded-value reconciliation (not implemented or claimed).

### 5.2 Residual/violation conventions

- Equality residual: signed difference `lhs - rhs`; reported residual is absolute value; check uses `max_t |residual_t| <= tolerance`.
- Inequality/lower/upper-bound residual: non-negative violation `max(0, violating_expression)`; check uses `max_t violation_t <= tolerance`.
- Non-negativity residual: `max(0, -value)` for each non-negative variable.
- A check passes only if every applicable interval satisfies its threshold. A check with no applicable intervals is `NOT_APPLICABLE` (for example disabled-battery SOC checks or Stage 2 checks in Stage 1-only mode), not `PASSED` by default.
- If a required tolerance is `null`/missing, checks requiring that tolerance are `NOT_RUN` with a diagnostics message; overall verification cannot be `PASSED` or `"validated"`.
- All residual arrays and maxima preserve full precision; report serialization, if added later, must round only at serialization using the Phase 10 policy (not part of this Phase 11 design implementation).
- `maximum_absolute_residual` is reported **per check** and by unit (`kW`, `kWh`, `RM`, dimensionless). A single cross-unit number would be misleading; the report may include a `maximum_absolute_residual_by_unit` mapping and should not merge kW, kWh and RM into one scalar.

### 5.3 Tolerance application summary

| Residual unit | Source | Proposed acceptance | Status |
|---|---|---|---|
| kW (electrical balance, PV allocation/Solar Surplus, grid limit, battery power limits, optional inverter limit) | `optimization.validation_residual_tolerance_kw` (τ_kW) | `max residual/violation <= τ_kW` | Existing key reused for all power residuals; no second kW key; numeric value OD-3; null blocks pass. |
| kWh — per-interval SOC transition | Derived `τ_kWh,interval = τ_kW × Δt` (OD-1 approved) | `max |SOC transition residual| <= τ_kWh,interval` | Approved; null τ_kW blocks pass; numeric τ_kW OD-3 pending. |
| kWh — stored-energy state (SOC bounds/terminal) | Explicit `optimization.validation_residual_tolerance_kwh` (OD-1 approved) | `max state violation <= τ_kWh,state` | Approved separate key; do not reuse interval transition tolerance; null blocks pass; numeric value OD-3 pending. |
| kWh — daily aggregate energy totals / Stage 2 curtailment objective | Explicit `optimization.validation_residual_tolerance_kwh_aggregate` (OD-1 approved residual/horizon-based policy) | `max aggregate residual <= τ_kWh,aggregate` | Approved policy; do not auto-multiply by 24; residual/horizon-based calibration; null blocks pass; numeric value OD-3 pending. |
| RM (grid/degradation/total cost, Stage 2 cost limit, output cost reconciliation) | Explicit `optimization.validation_residual_tolerance_rm` (OD-2 approved fail-closed) | `max residual/violation <= τ_RM` | Approved key/policy; null/unavailable blocks required checks (`NOT_RUN`, no PASSED); never use ε or Phase 10 `math.isclose(1e-9)`; numeric value OD-3 pending. |
| Dimensionless (binary mode) | No validation key | Exact `y_t in {0,1}` | Confirmed design direction; no nonzero dimensionless tolerance key. |
| Solver-specific feasibility | `optimization.solver_feasibility_tolerance` / HiGHS defaults | Not a verification threshold | Record metadata only; must not be substituted for τ. |
| Stage 2 objective relaxation | `optimization.stage2_objective_tolerance_rm` (ε) | Bound in `Z <= Z* + ε`; verify separately with RM tolerance | Not a substitute for τ_RM/τ_kW. |

---

## 6. Constraint Verification Matrix

Notation: `τ_kW` = configured `validation_residual_tolerance_kw`; `τ_kWh,interval` = derived `τ_kW × Δt` for `SOC-02` (approved OD-1); `τ_kWh,state` = explicit `optimization.validation_residual_tolerance_kwh` for `SOC-03`/`BAT-05` (approved OD-1); `τ_kWh,aggregate` = explicit `optimization.validation_residual_tolerance_kwh_aggregate` for `EA-01`–`EA-04`/`OBJ-05` (approved OD-1 policy; residual/horizon-defined, not automatic N×); `τ_RM` = explicit `optimization.validation_residual_tolerance_rm` for RM checks (approved OD-2 fail-closed). Numeric values for all keys are OD-3 pending; “Always” means applied for every accepted solution; conditions further restrict applicability. All equations use full-precision accepted-solution values.

### 6.1 Solver, workflow and model consistency checks

| Check ID | Mathematical rule | Source variable / parameter | Unit | Residual / violation calculation | Acceptance condition | Applicable battery/workflow conditions |
|---|---|---|---|---|---|---|
| `WF-01` | Only an accepted `OPTIMAL` solution is eligible; `NO_VALID_DISPATCH` cannot be validated. | `solve_result.outcome`, `valid_dispatch_available`, `accepted_solution` | status / boolean | Eligibility predicate; reject if no accepted solution or `NO_VALID_DISPATCH` | Eligible: outcome in accepted set, `valid_dispatch_available=true`, accepted handoff present; otherwise raise/report not valid (never PASSED) | Always; precondition. |
| `WF-02` | Outcome-to-model mapping: `OPTIMAL_TWO_STAGE` → Stage 2 `curtailment`; `STAGE1_ONLY_STAGE2_NOT_CONFIGURED`/`STAGE1_FALLBACK` → Stage 1 `primary`. | `outcome`, `selected_stage`, `accepted_solution.stage`, `stage_result` | status / boolean | Match predicate; `accepted_solution.stage` equals expected; accepted stage result `status=OPTIMAL`, `accepted=true`, `solution_loaded=true` | Exact mapping and accepted metadata match; no failed Stage 2 selected | Always; accepted outcomes only. |
| `WF-03` | Accepted stage must be solved/loaded with finite variables/objective; no missing values. | All required model variables/parameters; `stage_result.objective_value`; `solver_message` | mixed | Missing/non-finite value count; finite objective predicate | Zero missing/unloaded required values; finite numbers for all applicable quantities; accepted stage objective finite | Always; `NO_VALID_DISPATCH` rejected. Disabled fixed-zero variables may be `None` only for fixed-zero bounds and are interpreted as zero per §5.1. |
| `WF-04` | Verification inputs match the solved model: 24 intervals, `T=1..24`, model parameters match original intervals/config, `delta_t_hours = interval_minutes/60`. | `model.T`, model input params, `ValidatedInterval`, config | count / kW / RM/kWh / h | Count mismatch; parameter mismatch/aggregate absolute deviation where numeric | Horizon/count/order match; model input values equal supplied validated inputs/config within an explicitly documented structural comparison (no τ substitution; exact or approved float-identity rule); Δt matches | Always; precondition. |
| `WF-05` | Verification must not rebuild or re-solve the model. | Verification architecture / call instrumentation | calls | Count calls to `build_optimization_model` and solver; model object identity check | Zero builder calls and zero solver calls during verification; uses existing `accepted_solution.model` | Always; architecture invariant. |
| `WF-06` | Two-stage workflow metadata consistency for `OPTIMAL_TWO_STAGE`. | `outcome`, `selected_stage`, `fallback_used`, `complete`, `two_stage_complete`, `valid_dispatch_available`, `stage1`, `stage2`, `accepted_solution`, failure metadata | status / boolean | Predicate: outcome=`OPTIMAL_TWO_STAGE`, selected_stage=`curtailment`, fallback_used=false, complete=true, two_stage_complete=true, valid_dispatch_available=true, stage1/stage2 both accepted OPTIMAL with stage names `primary`/`curtailment`, stage2 failure metadata null | All exact predicates pass; else FAILED | `OPTIMAL_TWO_STAGE` only; other outcomes use Stage 1 mapping checks (`WF-01`/`WF-02`) and Stage 2-specific checks are `NOT_APPLICABLE`. |
| `WF-07` | Recorded Stage 1 objective metadata is finite non-negative and usable as Stage 2 cost-limit reference. | `solve_result.stage1.objective_value`, `stage1.accepted`, `stage1.status`, `stage2.stage_result.objective_value` | RM (Stage 1), kWh (Stage 2 curtailment) | Missing/non-finite/negative Stage 1 cost check; Stage 2 objective finite check | Stage 1 recorded objective finite and non-negative, Stage 1 accepted OPTIMAL; Stage 2 accepted objective finite; no independent Stage 1 dispatch recomputation is claimed | `OPTIMAL_TWO_STAGE`; Stage 1-only/fallback verify accepted primary objective value in `OBJ-03`. |

### 6.2 Electrical balance, PV allocation, Solar Surplus and grid checks

| Check ID | Mathematical rule | Source variable / parameter | Unit | Residual / violation calculation | Acceptance condition | Applicable battery/workflow conditions |
|---|---|---|---|---|---|---|
| `EB-01` | Approved MR-01 electrical energy balance: `Ppvload + Ppvcharge + Pgrid + Pdischarge = L + Pcharge`. | `pv_to_load_kw[t]`, `pv_to_battery_kw[t]`, `grid_import_kw[t]`, `battery_discharge_kw[t]`, `building_load_kw[t]`, `battery_charge_kw[t]` | kW | `r = Ppvload + Ppvcharge + Pgrid + Pdischarge - L - Pcharge`; `max(abs(r_t))` | `<= τ_kW` | Always, both enabled and disabled battery. |
| `EB-02` | Simplified diagnostic balance under Solar Surplus equality: `Ppvload + Pgrid + Pdischarge = L`. | Same as `EB-01`, restricted to valid `SC-01` | kW | `r_s = Ppvload + Pgrid + Pdischarge - L`; report only when `SC-01` passes | Diagnostic accepted `<= τ_kW`; does not replace `EB-01` | Always; diagnostic only. |
| `PV-01` | PV allocation: `Ppvload + Ppvcharge + Ppvcurt = PVavail`. | `pv_to_load_kw[t]`, `pv_to_battery_kw[t]`, `pv_curtailed_kw[t]`, `pv_available_kw[t]` | kW | `r = Ppvload + Ppvcharge + Ppvcurt - PVavail`; `max(abs(r_t))` | `<= τ_kW` | Always. |
| `PV-02` | PV serves building load first: `Ppvload = min(L, PVavail)`. | `pv_to_load_kw[t]`, `building_load_kw[t]`, `pv_available_kw[t]` | kW | `r = Ppvload - min(L, PVavail)`; `max(abs(r_t))` | `<= τ_kW` | Always. |
| `PV-03` | PV-to-battery is limited to PV surplus: `0 <= Ppvcharge <= max(0, PVavail - L)`. | `pv_to_battery_kw[t]`, `pv_available_kw[t]`, `building_load_kw[t]` | kW | `v = max(0, Ppvcharge - max(0, PVavail - L))`; lower side covered by `NG-01` | `max(v_t) <= τ_kW` | Always; when battery disabled `Ppvcharge` fixed zero. |
| `SC-01` | Solar Surplus charging equality: `Pcharge = Ppvcharge`. | `battery_charge_kw[t]`, `pv_to_battery_kw[t]` | kW | `r = Pcharge - Ppvcharge`; `max(abs(r_t))` | `<= τ_kW` | Always; disabled both fixed zero. |
| `SC-02` | When `PVavail >= L`, grid import and battery discharge are zero. | `grid_import_kw[t]`, `battery_discharge_kw[t]`, `pv_available_kw[t]`, `building_load_kw[t]` | kW | For intervals with `PVavail >= L`: `v = max(0, Pgrid, Pdischarge)` | `max(v_t) <= τ_kW`; if no interval has surplus, `NOT_APPLICABLE` | Enabled and disabled battery (disabled discharge fixed zero). |
| `NG-01` | Non-negativity of all power flows. | `pv_to_load_kw`, `pv_to_battery_kw`, `pv_curtailed_kw`, `grid_import_kw`, `battery_charge_kw`, `battery_discharge_kw` | kW | For each value: `v = max(0, -value)`; max over t/variables | `<= τ_kW` | Always; disabled fixed-zero variables expected zero. |
| `PV-04` | Optional PV inverter limit when configured: `Ppvload + Ppvcharge <= solar.max_ac_output_kw`. | `pv_to_load_kw[t]`, `pv_to_battery_kw[t]`, `solar.max_ac_output_kw` | kW | `v = max(0, Ppvload + Ppvcharge - max_ac_output_kw)`; `max(v_t)` | `<= τ_kW` if limit configured; otherwise `NOT_APPLICABLE`. R-07 input tolerance and D-08 physical topology remain unresolved/deferred; mathematical constraint check only. | Only when `solar.max_ac_output_kw` is non-null; D-08/R-07 gate for engineering interpretation. |
| `GR-01` | Grid import non-negative. | `grid_import_kw[t]` | kW | `v = max(0, -Pgrid)`; max over t | `<= τ_kW` | Always; overlaps `NG-01` by design. |
| `GR-02` | Grid import does not exceed configured limit: `Pgrid <= Pgrid_max`. | `grid_import_kw[t]`, `grid.maximum_import_power_kw` / `grid_maximum_import_power_kw` | kW | `v = max(0, Pgrid - Pgrid_max)`; max over t | `<= τ_kW` | Always; if grid limit is zero, import must be zero within tolerance. |
| `GR-03` | No grid export: no export variable exists; `grid.export_enabled` is false. | config `grid.export_enabled`; model variable set | — / kW | Structural predicate: export flag false and no export power variable; mathematical export = 0 | PASSED if structural absence and config false; otherwise FAILED | Always. |
| `GR-04` | No unintended grid charging / grid-import consistency. | `Pcharge`, `Ppvcharge`, `PVavail`, `L`, `Pgrid`, `EB-01`, `SC-01`, `PV-03` | kW | Cross-check: `Pcharge` cannot exceed PV surplus via `PV-03` + `SC-01`; electrical balance ensures grid supply only serves load/balance; no separate grid-charge variable exists | Derived check: `PV-03`, `SC-01`, `EB-01` all PASSED and no grid-charging path in accepted model | Always; report cross-reference diagnostics. |

### 6.3 Battery SOC, limits, mode and terminal checks

| Check ID | Mathematical rule | Source variable / parameter | Unit | Residual / violation calculation | Acceptance condition | Applicable battery/workflow conditions |
|---|---|---|---|---|---|---|
| `SOC-01` | Initial SOC satisfies bounds: `E_min <= E0 <= E_upper`. | `battery.initial_soc_kwh`, `battery.minimum_soc_kwh`, `battery.maximum_soc_kwh` | kWh | Config/initial violation: `v = max(0, E_min - E0, E0 - E_upper)`; source is configuration, not solved flow | Exact configuration relation `v == 0` (existing validator rejects invalid config before verification); no flow-derived τ applied | Enabled battery only; disabled `NOT_APPLICABLE`. |
| `SOC-02` | SOC transition equation for every interval, with `SOC_0 = E0`. | `battery_soc_kwh[t]`, initial SOC, `battery_charge_kw[t]`, `battery_discharge_kw[t]`, `η_c`, `η_d`, `Δt` | kWh | `r_t = SOC_t - SOC_{t-1} - η_c*Pcharge_t*Δt + Pdischarge_t*Δt/η_d`; `max(abs(r_t))` | `<= τ_kWh,interval = τ_kW × Δt` (OD-1; valid interval energy-flow conversion) | Enabled battery only; disabled `NOT_APPLICABLE`. |
| `SOC-03` | SOC stays within `[E_min, E_upper]`. | `battery_soc_kwh[t]`, `battery.minimum_soc_kwh`, `battery.maximum_soc_kwh` | kWh | `v_min_t = max(0, E_min - SOC_t)`, `v_max_t = max(0, SOC_t - E_upper)`; max both | Each `<= τ_kWh,state` (OD-1; stored-energy state tolerance separate from interval transition) | Enabled battery only; disabled `NOT_APPLICABLE`. `nominal_capacity_kwh` not substituted for `E_upper`. |
| `BAT-01` | Charge power limit: `Pcharge <= Pcharge_max * y`. | `battery_charge_kw[t]`, `battery_maximum_charge_power_kw`, `battery_mode[t]` | kW | `v_t = max(0, Pcharge_t - Pcharge_max*y_t)` | `<= τ_kW` | Enabled battery only; disabled `NOT_APPLICABLE` (fixed-zero check `BAT-06`). |
| `BAT-02` | Discharge power limit: `Pdischarge <= Pdischarge_max*(1-y)`. | `battery_discharge_kw[t]`, `battery_maximum_discharge_power_kw`, `battery_mode[t]` | kW | `v_t = max(0, Pdischarge_t - Pdischarge_max*(1-y_t))` | `<= τ_kW` | Enabled battery only; disabled `NOT_APPLICABLE`. |
| `BAT-03` | Battery mode is binary (`y_t ∈ {0,1}`). | `battery_mode[t]` | dimensionless | `v_t = min(abs(y_t), abs(1 - y_t))` | Exact zero `== 0` (`y_t ∈ {0,1}`) required; no dimensionless tolerance key | Enabled battery only; disabled `NOT_APPLICABLE`. |
| `BAT-04` | Charge/discharge mutual exclusivity: no simultaneous positive charging and discharging. | `battery_charge_kw[t]`, `battery_discharge_kw[t]` | kW | `v_t = min(Pcharge_t, Pdischarge_t)` (plus existence of mode constraints) | `<= τ_kW` | Enabled battery only; disabled `NOT_APPLICABLE`. |
| `BAT-05` | Terminal SOC policy: cyclic `SOC_N = E0`; minimum `SOC_N >= E_terminal,min`; target `SOC_N = E_terminal,target`. | `battery_soc_kwh[N]`, `battery.initial_soc_kwh`, policy and terminal config values | kWh | Cyclic/target: `abs(SOC_N - target/initial)`; minimum: `max(0, E_terminal,min - SOC_N)` | `<= τ_kWh,state` (OD-1; stored-energy state tolerance separate from interval transition) | Enabled battery only; disabled `NOT_APPLICABLE`. Policy must be validated. |
| `BAT-06` | Disabled battery flows are fixed zero: `Ppvcharge = Pcharge = Pdischarge = 0`. | `pv_to_battery_kw[t]`, `battery_charge_kw[t]`, `battery_discharge_kw[t]` | kW | `v_t = max(abs(Ppvcharge_t), abs(Pcharge_t), abs(Pdischarge_t))` (after fixed-zero handling); max over t | `<= τ_kW` | Disabled battery only; enabled `NOT_APPLICABLE`. |
| `BAT-07` | Disabled battery has no SOC/mode/terminal constraints and cannot be reported as SOC zero. | Model component absence, config `battery.enabled=false`, Phase 10 processed fields | status | Structural predicate: SOC/mode/terminal components absent; SOC/SOC% extraction fields `None`/`null` (when processed supplied) | PASSED for structural absence and null reporting; not interpreted as 0% | Disabled battery only; enabled `NOT_APPLICABLE`. |

### 6.4 Objective, cost and total energy checks

| Check ID | Mathematical rule | Source variable / parameter | Unit | Residual / violation calculation | Acceptance condition | Applicable battery/workflow conditions |
|---|---|---|---|---|---|---|
| `OBJ-01` | Interval/daily grid energy cost: `Cgrid_t = tariff_t * Pgrid_t * Δt`; no demand/fixed/tax/export components. | `grid_tariff_rm_per_kwh[t]`, `grid_import_kw[t]`, `Δt`; optional processed interval/summary costs | RM | `Cgrid_calc_t` computed independently; `abs(Cgrid_calc_t - reported_t)` and total residual vs processed summary where supplied | `<= τ_RM` (OD-2 approved fail-closed; numeric value OD-3 pending); null/unavailable ⇒ `NOT_RUN`; structural component-scope check must pass | Always; disabled battery degradation is zero. |
| `OBJ-02` | Battery degradation cost: `Cdeg_t = Cdeg * (Pcharge_t + Pdischarge_t) * Δt` on AC-side throughput basis. | `battery_degradation_cost_rm_per_kwh`, `battery_charge_kw[t]`, `battery_discharge_kw[t]`, `Δt` | RM | Independent `Cdeg_calc_t`; compare interval/summary if supplied and model `primary_cost_rm` contribution | `<= τ_RM`; disabled battery `Cdeg=0` and flows zero → expected zero cost (still subject to tolerance) | Always; enabled/disabled; D-09 non-zero calibration remains provisional. |
| `OBJ-03` | **Solver-objective reconciliation (primary cost, RM):** recalculated primary operating cost `Zcalc = sum(Cgrid_calc) + sum(Cdeg_calc)` [RM] reconciled with **recorded primary-stage solver objective** `stage1.objective_value` [RM]. Does not include Stage 2 cost-limit check (that is `OBJ-04`). | `building_load`/`PV`/tariff/dispatch flows; `solve_result.stage1.objective_value` [RM]; optional processed summary `cost_rm` for output reconciliation | RM | `r = Zcalc - stage1.objective_value`; `abs(r)`; optional `abs(Zcalc - processed_total)` | `<= τ_RM` (OD-2 approved fail-closed; numeric OD-3 pending); if `τ_RM` null/unavailable, `NOT_RUN` | `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` and `STAGE1_FALLBACK` (accepted primary-stage solver objective exists). For `OPTIMAL_TWO_STAGE`, `NOT_APPLICABLE` for recorded primary-cost objective reconciliation because Stage 2 solver objective is curtailment [kWh], reconciled by `OBJ-05`; Stage 2 cost-limit is `OBJ-04`. |
| `OBJ-04` | **Stage 2 primary-cost limit check (RM):** `Z2_primary_calc <= Z1_stage1_opt + ε` where ε = `stage2_objective_tolerance_rm` [RM]. Separate from solver-objective reconciliation. | `Z2_primary_calc` from Stage 2 dispatch [RM], `solve_result.stage1.objective_value` (`Z1_stage1_opt`, RM), `optimization.stage2_objective_tolerance_rm` (ε, RM) | RM | `v = max(0, Z2_primary_calc - (Z1_stage1_opt + ε))`; `max(v)` | `<= τ_RM` (OD-2 fail-closed; numeric OD-3 pending); ε must be configured finite non-negative and recorded Stage 1 optimum finite; null `τ_RM` ⇒ `NOT_RUN` | `OPTIMAL_TWO_STAGE` only; otherwise `NOT_APPLICABLE`. Does not independently recompute Stage 1 dispatch; confirmed Stage 1 handoff limitation (see §8.3). Never compares Stage 2 curtailment [kWh] with `Z1_stage1_opt` or ε [RM]. |
| `OBJ-05` | **Stage 2 solver-objective reconciliation (curtailment, kWh):** `Z2_curtail_calc = sum(pv_curtailed_kw[t] * Δt)` [kWh] reconciled with recorded solver objective `stage2.objective_value` [kWh]. Separate from `OBJ-04` cost-limit check. | `pv_curtailed_kw[t]`, `Δt`, `solve_result.stage2.objective_value` [kWh] | kWh | `r = Z2_curtail_calc - stage2.objective_value`; `abs(r)` (both kWh) | `<= τ_kWh,aggregate` (OD-1 aggregate kWh key; numeric OD-3 pending); null ⇒ `NOT_RUN`; never compared with RM costs or ε | `OPTIMAL_TWO_STAGE` only; otherwise `NOT_APPLICABLE`. |
| `OBJ-06` | Billing scope: only grid import energy cost and configured battery degradation cost are included; no demand, fixed, tax or export-credit components. | Independent cost formulas; Phase 10 `cost_rm` keys if supplied | RM/status | Structural predicate on calculation schema/keys; no additional cost component allowed | PASSED when scope matches; numeric residual checks remain `OBJ-01`–`OBJ-05` | Always; D-MR-07 retained. |
| `EA-01` | Daily building and PV energy totals: `sum(P * Δt)` for load and available PV; compare to processed summary when supplied. | `building_load_kw[t]`, `pv_available_kw[t]`, `Δt`, optional processed `energy_kwh` | kWh | `abs(Ecalc - Eprocessed)` if supplied; independent sums reported; per-interval allocation identity `PV-01` remains primary | `<= τ_kWh,aggregate` if aggregate comparison gated; otherwise totals reported diagnostic; per-interval `PV-01` still required; null aggregate key ⇒ NOT_RUN if gated | Always. |
| `EA-02` | Total PV allocation accounting: `E_PVload + E_PVcharge + E_PVcurt = E_PVavail`. | PV flow variables, `Δt`, optional processed energy totals | kWh | `r = E_PVload + E_PVcharge + E_PVcurt - E_PVavail`; `abs(r)` (sum over N intervals) | `<= τ_kWh,aggregate` (explicit aggregate key; residual/horizon-defined per approved OD-1; not automatic N×; numeric OD-3 pending) | Always. |
| `EA-03` | Total electrical energy accounting: supply `E_PVload + E_PVcharge + E_grid + E_discharge` equals demand `E_load + E_charge`. | Dispatch variables, `Δt` | kWh | `r = E_PVload + E_PVcharge + E_grid + E_discharge - E_load - E_charge`; `abs(r)` (sum over N intervals) | `<= τ_kWh,aggregate` (explicit aggregate key; residual/horizon-defined; not automatic N×; numeric OD-3 pending) | Always; derived from interval residuals but independently summed. |
| `EA-04` | Daily battery energy transition: `SOC_N - E0 = η_c E_charge - E_discharge/η_d`. | SOC endpoints, initial SOC, efficiencies, charge/discharge, `Δt` | kWh | `r = SOC_N - E0 - (η_c E_charge - E_discharge/η_d)`; `abs(r)` (sum over N intervals) | `<= τ_kWh,aggregate` (explicit aggregate key; residual/horizon-defined; not automatic N×; numeric OD-3 pending) | Enabled battery only; disabled `NOT_APPLICABLE`. |
| `EA-05` | Output reconciliation (optional; original design proposal). **Current implementation scope:** structural/field-completeness reconciliation of supplied full-precision `ProcessedOptimizationResults` fields (`unit="status"` in implementation, no mixed-unit numeric residual); rounded serialized CSV/JSON export-file reconciliation originally proposed is explicitly outside current Phase 11 implementation scope and is not implemented or claimed. | Optional `ProcessedOptimizationResults` intervals/summary | kW, kWh, RM (unit-specific comparisons under status check) | Original proposal: compare processed full-precision fields and deterministic six-decimal `ROUND_HALF_UP` serialized values to expected rounded forms. Current implementation: compare supplied full-precision processed fields (interval flows/costs/SOC, summary energy totals incl. `pv_energy_utilized`, summary `cost_rm.total_operating`, summary SOC endpoints and `validation_status`) against independent calculations using relevant unit tolerances; serialized export comparison is not performed. | Full-precision reconciliation within relevant tolerances (`τ_kW`, `τ_kWh,state`/`τ_kWh,aggregate`, `τ_RM` as applicable); serialized equality was an original design proposal and is not implemented/claimed. | Only when processed results are supplied; not a substitute for model checks; serialized CSV/JSON export reconciliation excluded. |

---

## 7. Numerical Tolerance Design

### 7.1 Existing tolerances are not interchangeable

| Tolerance | Key | Unit | Current implementation behavior | Phase 11 rule |
|---|---|---|---|---|
| Solver feasibility tolerance | `optimization.solver_feasibility_tolerance` | Solver-specific / dimensionless HiGHS options | `null`/omitted → leave HiGHS options unset (HiGHS defaults; Phase 09 verified `primal_feasibility_tolerance=1e-7`, `mip_feasibility_tolerance=1e-6` for highspy 1.16.1); numeric finite ≥ `1e-10` maps to those two options only; metadata records `highs_defaults`/`configured` and applied options. | Do not use as an independent verification acceptance threshold. Report configured metadata and applied options for diagnostics. Solver `OPTIMAL` is necessary but not sufficient for validation. |
| Stage 2 objective tolerance ε | `optimization.stage2_objective_tolerance_rm` | RM | Must be finite non-negative or `null`; Stage 2 model is not built when null; Stage 2 adds `primary_cost_rm <= Z1* + ε`; only `OPTIMAL` Stage 2 accepted. | Use ε solely as the allowed Stage 2 primary-cost relaxation limit in `OBJ-04`. Do not use as an arbitrary cost residual or energy residual tolerance. |
| Validation residual tolerance τ_kW | `optimization.validation_residual_tolerance_kw` | kW | Schema and validator exist (finite non-negative or `null`); no Phase 08/09/10 code reads it; example value `null`; docs/04 §12 and D-05 say validation must not pass when unset and no hidden default may substitute. | Single primary tolerance for **all power residuals** (electrical balance, PV allocation/Solar Surplus, grid import limit, battery power limits, optional inverter limit); null/unset → required checks `NOT_RUN`, overall `NOT_RUN`, `validation_status="not_validated"`; never fall back to solver tolerance/ε or introduce a second kW key. |
| Approved energy tolerances τ_kWh,interval / τ_kWh,state / τ_kWh,aggregate | `τ_kWh,interval = τ_kW × Δt` for `SOC-02`; explicit `optimization.validation_residual_tolerance_kwh` for stored-energy state `SOC-03`/`BAT-05`; explicit `optimization.validation_residual_tolerance_kwh_aggregate` for horizon-summed `EA-01`–`EA-04`/`OBJ-05` (residual/horizon-defined, not automatic N×) | kWh | OD-1 approved; state/aggregate keys are implemented as optional null-valued configuration keys in Phase 11 (schema/validator present); no Phase 08–10 code uses them; OD-3 numeric values remain pending. | Residual interpretations differ across flow, stored-energy state and aggregate/objective checks; numeric values OD-3 pending; null source blocks PASSED. |
| Approved cost tolerance τ_RM | `optimization.validation_residual_tolerance_rm` | RM | OD-2 approved fail-closed; no existing validation residual key in RM; ε is not a substitute; Phase 10 `math.isclose(1e-9)` is internal only. | Required by cost/objective reconciliation checks; numeric value OD-3 pending; null/unavailable → relevant checks `NOT_RUN`, no PASSED. |
| Binary mode membership | No numeric tolerance key | dimensionless | Model variable `battery_mode[t]` is binary. | Exact membership `y_t ∈ {0,1}` confirmed; no dimensionless tolerance added. |

### 7.2 Refined tolerance proposal by residual type

No numeric tolerance value is selected by this design. The following table defines the configuration and mathematical policy for owner approval; null/unset behavior is fail-closed.

| Tolerance item | Configuration key | Unit | Mathematical meaning | Applicable checks | Reuse existing key or need new key | Behavior when configuration is null/unset | Explicit owner decision required? |
|---|---|---|---|---|---|---|---|
| Electrical balance tolerance | `optimization.validation_residual_tolerance_kw` (τ_kW) | kW | Absolute per-interval electrical-balance residual `abs(Ppvload + Ppvcharge + Pgrid + Pdischarge - L - Pcharge) <= τ_kW`. | `EB-01` (MR-01 full balance); `EB-02` simplified diagnostic only if `SC-01` passes; `NG-01` non-negativity flows shared. | Reuse existing key. No second kW key needed; all power residuals share the same physical kW scale. | `EB-01` and all τ_kW-dependent power checks `NOT_RUN`; report overall `NOT_RUN`; `validation_status` unchanged (`not_validated`); no hidden default. | Numeric value only (OD-3); key/unit/scope reuse confirmed by owner direction. |
| PV allocation tolerance | `optimization.validation_residual_tolerance_kw` (τ_kW) | kW | Max absolute allocation equality residuals and non-negative inequality violations: PV allocation `PV-01`, load-first `PV-02`, surplus limit `PV-03`, charging equality `SC-01`, surplus no-grid/discharge `SC-02`, non-negativity `NG-01`, optional inverter `PV-04`. | `PV-01`, `PV-02`, `PV-03`, `SC-01`, `SC-02`, `NG-01`, optional `PV-04`. | Reuse existing kW key; no new kW key needed. | All listed τ_kW-dependent checks `NOT_RUN`; report overall `NOT_RUN`; no hidden default. | Numeric value only (OD-3); key/unit reuse confirmed; R-07/D-08 remain deferred for `PV-04` interpretation. |
| Battery SOC transition tolerance | **APPROVED OD-1:** derived `τ_kWh,interval = τ_kW × Δt` | kWh | Absolute per-interval SOC transition residual `abs(SOC_t - SOC_{t-1} - η_c Pcharge_t Δt + Pdischarge_t Δt/η_d) <= τ_kWh,interval`, with `SOC_0 = E0`. Equivalently `abs(residual_kWh) / Δt <= τ_kW`. | `SOC-02` only (per-interval energy-flow residual). Daily `EA-04` is an aggregate check treated separately. | Reuse existing kW key through explicit multiplication by `Δt`; no new interval kWh key. | If τ_kW is null: `SOC-02` `NOT_RUN`; enabled-battery verification cannot be `PASSED`; overall `NOT_RUN`. | Approved; only numeric τ_kW value OD-3 pending. |
| SOC bound / stored-energy state tolerance | **APPROVED OD-1:** explicit separate key `optimization.validation_residual_tolerance_kwh` (τ_kWh,state) | kWh | Max stored-energy bound violation `max(0, E_min - SOC_t, SOC_t - E_upper) <= τ_kWh,state`; terminal policy uses same state tolerance. Not an interval flow residual; derived `τ_kW × Δt` is not automatically equivalent or reused. | `SOC-03` (SOC bounds), `BAT-05` (terminal policy). `SOC-01` (initial SOC config range) is an exact configuration check, no flow-derived tolerance. | New separate state kWh key; do not automatically reuse interval transition tolerance. | If state key is null/unavailable: `SOC-03`/`BAT-05` `NOT_RUN`; enabled-battery verification cannot be `PASSED`; overall `NOT_RUN`. | Approved key/policy; numeric value OD-3 pending. |
| Daily aggregate energy tolerance | **APPROVED OD-1:** explicit `optimization.validation_residual_tolerance_kwh_aggregate` (τ_kWh,aggregate) | kWh | Tolerance defined according to actual residual calculation and horizon for horizon-summed energy checks `EA-01`–`EA-04` and Stage 2 curtailment objective `OBJ-05`; residual is not automatically single-interval tolerance × 24; exact residual formula and horizon documented per check in §7.6. | `EA-01`–`EA-04` (if gated), `OBJ-05`. | New explicit aggregate kWh key; no automatic `24 × τ_kWh,interval` derivation without technical justification. | If aggregate key is null/unavailable: gated aggregate/objective checks `NOT_RUN`; no overall `PASSED` while gated. | Approved policy; numeric value and final residual/horizon calibration evidence OD-3 pending. |
| Grid import limit tolerance | `optimization.validation_residual_tolerance_kw` (τ_kW) | kW | Non-negative violation `max(0, Pgrid_t - grid_maximum_import_power_kw) <= τ_kW`; lower-bound violation `max(0, -Pgrid_t) <= τ_kW`; optional cross-checks `GR-03` (no export) and `GR-04` (balance/no grid charging). | `GR-01`, `GR-02`, shared `NG-01`; `GR-03` structural; `GR-04` cross-reference. | Reuse existing kW key; no new kW key needed. | All τ_kW-dependent grid checks `NOT_RUN`; report overall `NOT_RUN`; no hidden default. | Numeric value only (OD-3); key/unit reuse confirmed by owner direction. |
| Cost/objective reconciliation tolerance | **APPROVED OD-2:** explicit `optimization.validation_residual_tolerance_rm` (τ_RM) | RM | Fail-closed max residual/violation for cost/objective reconciliation checks `OBJ-01`–`OBJ-04`; Stage 2 cost-limit check (`OBJ-04`) is separate from solver-objective reconciliation (`OBJ-03` primary-stage RM, `OBJ-05` Stage 2 curtailment kWh); Stage 2 curtailment uses `τ_kWh,aggregate`, not τ_RM. | `OBJ-01` (grid cost), `OBJ-02` (degradation cost), `OBJ-03` (primary cost vs recorded primary solver objective), `OBJ-04` (Stage 2 primary-cost limit), optional `EA-05` cost reconciliation. | New explicit RM key approved; ε (`stage2_objective_tolerance_rm`) is a Stage 2 optimization relaxation parameter, not a cost verification tolerance; Phase 10 `math.isclose(1e-9)` is not an approved policy. | If τ_RM is null/unavailable: relevant required RM checks `NOT_RUN`; overall cannot be `PASSED` (fail-closed); no report-only alternative selected. | Approved key/policy; numeric value OD-3 pending. |

Additional tolerance rules:

- **Aggregate energy checks (`EA-01`–`EA-04`) and Stage 2 curtailment objective (`OBJ-05`)** are sums over intervals, not single interval residuals. Approved OD-1 requires defining their tolerance from the actual residual calculation and horizon; do **not** automatically multiply single-interval tolerance by 24. Use explicit `optimization.validation_residual_tolerance_kwh_aggregate` (numeric value and calibration evidence OD-3 pending) or, where a check is not gated, report as diagnostic with clear limitation while per-interval checks remain primary. Unit stays kWh; never compare with RM costs or ε.
- **No missing tolerance may silently produce `PASSED`:** any required check whose tolerance is null/missing/unavailable must be `NOT_RUN`, causing overall `NOT_RUN` under the precedence rules in §9.2. No fallback, inferred value, or cross-unit reuse is permitted.
- `battery_mode` exact membership is confirmed; there is no dimensionless verification tolerance key.
- `solver_feasibility_tolerance` is reported from configuration/applied options only; it is never used as τ_kW/τ_kWh/τ_RM.
- `stage2_objective_tolerance_rm` ε is used only as the Stage 2 primary-cost relaxation limit in `OBJ-04`; it does not replace τ_RM, τ_kW or any kWh tolerance.
- `PV-04` (optional PV inverter limit) uses τ_kW for the mathematical post-solve violation check only while R-07/D-08 remain deferred; no R-07 input-tolerance or physical-topology interpretation is claimed.

### 7.3 Approved OD-1 layered kWh policy and residual interpretation

**OD-1 is APPROVED.** The derived conversion `τ_kWh,interval = τ_kW × Δt` is dimensionally valid (`kW × h = kWh`) for a **per-interval energy-flow residual**, because dividing the energy residual by `Δt` recovers a power-equivalent residual in kW. It is not universally interchangeable across all SOC/energy constraints. The approved layered policy assigns each residual type as follows:

| Check group | Residual nature and unit | Approved OD-1 treatment |
|---|---|---|
| `SOC-02` per-interval SOC transition | Per-interval energy-flow residual: `SOC_t - SOC_{t-1} - η_c Pcharge_t Δt + Pdischarge_t Δt/η_d` [kWh]. | **Derived tolerance approved:** `τ_kWh,interval = τ_kW × Δt`; equivalently `abs(r_kWh) / Δt <= τ_kW`. No new interval kWh config key; numeric τ_kW value OD-3 pending. |
| `SOC-03` SOC bounds and `BAT-05` terminal SOC | Stored-energy state residual: bound/equality violation of `battery_soc_kwh[t]` [kWh]; not an interval power flow. | **Separate explicit kWh tolerance approved:** `optimization.validation_residual_tolerance_kwh` (`τ_kWh,state`). Do not automatically reuse `τ_kWh,interval`; numeric value OD-3 pending. |
| `SOC-01` initial SOC bounds | Configuration input relation `E_min <= E0 <= E_upper` [kWh], not a solved flow/state value. | **Exact configuration validation retained:** existing `validate_config` enforces bounds; no flow-derived tolerance; invalid config raises `ValidationError` before verification. |
| `EA-02`, `EA-03`, `EA-04` daily energy totals | Sum over `N_intervals` of per-interval energy residuals [kWh]; aggregate residual equals sum of interval residuals and depends on horizon/data. | **Explicit aggregate kWh tolerance approved policy:** `optimization.validation_residual_tolerance_kwh_aggregate` (`τ_kWh,aggregate`) defined from actual residual calculation and horizon. Do **not** automatically multiply `τ_kWh,interval` by 24; residual definition/horizon must be documented and calibrated (OD-3). If not gated, report as diagnostic with limitation while per-interval checks remain primary. |
| `EA-01` daily totals vs processed output | Output reconciliation of summed load/PV energy [kWh], not a model constraint residual. | Use explicit `τ_kWh,aggregate` if gated; otherwise diagnostic with limitation. Not a substitute for per-interval checks. |
| `OBJ-05` Stage 2 curtailment objective | Sum over `N_intervals` of `Ppvcurt_t × Δt` vs recorded `stage2.objective_value` [kWh]; solver-objective reconciliation, not a constraint residual. | Use explicit `τ_kWh,aggregate` (residual/horizon-calibrated under OD-3) if gated; never compare with Stage 1/Stage 2 RM costs or ε. Separate from Stage 2 cost-limit check `OBJ-04`. |

**Consequences of OD-1 approval:**

- There is no automatic horizon multiplication: aggregate tolerance is an explicit configurable value defined from the actual residual formula and horizon (for V1 24 hourly intervals, the formula and horizon must be recorded in calibration evidence before value approval).
- `τ_kWh,interval = τ_kW × Δt` is derived, not a separately configured value; `τ_kWh,state` and `τ_kWh,aggregate` are explicit separate keys with no numeric values selected yet (OD-3 pending).
- V1 `Δt = 1 h` makes some magnitudes numerically equal, but units and residual interpretations remain explicit and distinct; a missing tolerance source yields `NOT_RUN`, never silent `PASSED`.

### 7.4 No hidden defaults and tolerance reporting

All tolerance keys remain nullable in configuration for Phase 10 compatibility, but verification must fail closed:

- no numeric default is substituted for any null/missing tolerance;
- no tolerance is widened automatically to make a check pass;
- a required check with a null/missing/unavailable tolerance is `NOT_RUN`; no such state may silently yield `PASSED` (overall status follows §9.2);
- configured and applied tolerances are reported separately from solver metadata;
- numeric tolerance values are not selected in this design step (OD-3 pending).

The verification report must distinguish:

- `tolerances.validation_residual_tolerance_kw`: configured numeric value or `null`, and whether it was applied;
- derived `tolerances.kWh_interval = τ_kW × Δt`: derived value/source, not separately configured;
- `tolerances.validation_residual_tolerance_kwh`: configured state kWh value or `null` (approved OD-1 separate state key);
- `tolerances.validation_residual_tolerance_kwh_aggregate`: configured aggregate kWh value or `null` (approved OD-1 aggregate key; residual/horizon definition recorded);
- `tolerances.validation_residual_tolerance_rm`: configured RM value or `null` (approved OD-2 fail-closed key);
- `tolerances.stage2_objective_tolerance_rm`: configured ε or `null` (used only for Stage 2 cost-limit check `OBJ-04`, never as verification tolerance);
- `tolerances.solver_feasibility_tolerance`: configured value or `null`;
- `solver_tolerance_config` and `applied_solver_options` copied from the accepted `StageSolveResult` (never presented as τ).

### 7.5 Cost/objective reconciliation policy (OD-2 — APPROVED fail-closed)

**OD-2 is APPROVED: fail-closed RM reconciliation verification.**

| Policy | Status | Meaning | Effect on `verification_status` |
|---|---|---|---|
| **Fail-closed RM reconciliation verification** | **APPROVED** | New explicit `optimization.validation_residual_tolerance_rm` key (RM, finite non-negative or null, no hidden default). Cost/objective checks are required gating checks. If key null/unavailable: all required RM checks `NOT_RUN`. If configured: residual/violation `<= τ_RM` required; violation makes check `FAILED`. | Any RM check fails → `FAILED`; no failure but required RM tolerance null/unavailable → `NOT_RUN`; `PASSED` only when all required RM checks pass. |
| Report-only RM reconciliation | Not selected; rejected by OD-2 | Informational RM residuals with non-gating cost checks; overall `PASSED` would not attest cost reconciliation. | Not applicable because OD-2 selects fail-closed verification. |

**Required separation of checks:**

1. **Stage 2 primary-cost limit check (`OBJ-04`):** compares recalculated `Z2_primary_calc` [RM] against the constraint limit `Z1_stage1_opt + ε` [RM], where ε is `optimization.stage2_objective_tolerance_rm`; violation is checked against `τ_RM` [RM]. ε is the allowed optimization relaxation in the limit, not a verification tolerance. `OBJ-04` does not reconcile against a recorded Stage 2 solver objective.
2. **Recalculated cost vs recorded solver objective reconciliation:**
   - `OBJ-03` [RM]: primary-stage accepted outcomes (`STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `STAGE1_FALLBACK`) reconcile recalculated primary cost against recorded `stage1.objective_value` [RM] within `τ_RM`; not applicable to two-stage primary cost because Stage 2 solver objective is curtailment [kWh].
   - `OBJ-05` [kWh]: `OPTIMAL_TWO_STAGE` reconciles recalculated curtailment objective against recorded `stage2.objective_value` [kWh] within `τ_kWh,aggregate`; separate from `OBJ-04` and never compared with RM quantities.
3. **Missing RM tolerance:** if `τ_RM` is null/unavailable, `OBJ-01`–`OBJ-04` applicable checks are `NOT_RUN` and overall cannot be `PASSED`. No ε, kW/kWh tolerance, solver tolerance, or Phase 10 `math.isclose(1e-9)` substitute is permitted.

### 7.6 OD-3 tolerance calibration and approval plan — NOT YET APPROVED

**OD-3 numeric values are NOT YET APPROVED.** No numeric tolerance values are invented or selected. Before any verification report may be `PASSED` or Phase 11 constraint verification accepted, numeric values must be calibrated, documented, recommended and explicitly approved by the project owner. The calibration plan below defines the required keys, evidence and method.

#### 7.6.1 Required tolerance keys and scope

| Key | Unit | Status | Applicable checks / residual meaning |
|---|---|---|---|
| `optimization.validation_residual_tolerance_kw` | kW | Existing schema; value OD-3 pending | All power residual/violation checks: `EB-01` (MR-01 balance), `PV-01`–`PV-04`, `SC-01`–`SC-02`, `NG-01`, `BAT-01`–`BAT-04`, `BAT-06`, `GR-01`–`GR-02`. Single kW key; no second kW key. `WF-04` structural model/input consistency is not a τ substitution. |
| `optimization.validation_residual_tolerance_kwh` | kWh | Approved OD-1 separate state key; schema implemented (optional null-valued); value pending OD-3 | Stored-energy state checks `SOC-03` (SOC bounds) and `BAT-05` (terminal SOC policy). Does not reuse derived interval tolerance; state residual definition explicitly documented. |
| `optimization.validation_residual_tolerance_kwh_aggregate` | kWh | Approved OD-1 aggregate policy; schema implemented (optional null-valued); value pending OD-3 | Horizon-summed energy/objective checks `EA-01`–`EA-04` (if gated) and `OBJ-05` (Stage 2 curtailment solver-objective reconciliation). Tolerance defined from actual residual formula and horizon; no automatic `N × τ_kWh,interval` multiplication. Calibration must determine whether one aggregate value is defensible for all listed checks or whether a separate key/scope is recommended by evidence. |
| `optimization.validation_residual_tolerance_rm` | RM | Approved OD-2 fail-closed key; schema implemented (optional null-valued); value pending OD-3 | Cost/objective RM checks `OBJ-01` (grid cost), `OBJ-02` (degradation cost), `OBJ-03` (primary cost vs recorded primary solver objective), `OBJ-04` (Stage 2 primary-cost limit), optional `EA-05` RM output reconciliation. Separate from ε and kWh/kW tolerances. |
| Derived `τ_kWh,interval = τ_kW × Δt` | kWh | Approved OD-1 derivation; no separate numeric value | `SOC-02` per-interval transition only; derived from approved `τ_kW` and model `Δt`. |
| `optimization.stage2_objective_tolerance_rm` (ε) | RM | Existing Stage 2 optimization tolerance | Not a verification residual key; only constraint limit in `OBJ-04`. Must be configured before Stage 2, finite non-negative; cannot replace τ_RM. |
| `optimization.solver_feasibility_tolerance` | Solver-specific | Existing solver option key | Not a verification residual key; recorded metadata only; cannot replace any τ key. |

#### 7.6.2 Required solver metadata for calibration evidence

For every evidence run, record:

- solver name/version (`highs`, `highspy` version), Pyomo version, Python/project runtime;
- `OptimizationSolveResult.outcome`, `selected_stage`, `fallback_used`, `complete`, `two_stage_complete`, `valid_dispatch_available`;
- Stage 1/Stage 2 `status`, `accepted`, `termination_condition`, `raw_termination_condition`, `objective_value`, `objective_bound`, `runtime_seconds`, `solution_loaded`, `solver_message`;
- `solver_tolerance_config` and `applied_solver_options` (including whether HiGHS defaults apply), configured `solver_feasibility_tolerance` (null or numeric) and relevant solver option semantics;
- configured `stage2_objective_tolerance_rm` (ε) or null, configured verification tolerance values (null/diagnostic or candidate), and unit keys;
- model horizon (`T`, interval count), `delta_t_hours`/`interval_minutes`, scenario/config ID, dataset ID/type/classification (synthetic for software/method validation; approved real-building operational dataset classification per D-25 for production calibration evidence); no confidential data committed to repository.

#### 7.6.3 Representative operating scales

The existing synthetic profiles/configurations may be used to validate the calibration methodology, software behavior, boundary/mutation tests and operating-scale sensitivity; no dataset regeneration is required for that software/method validation purpose. **Synthetic-only records do not establish production calibration evidence.** Production OD-3 calibration evidence requires approved real-building operational data and engineering/meter metadata per `docs/phase-11-od3-calibration-protocol.md` §4 (where applicable; synthetic fixtures remain supplementary software-test evidence only). Document operating ranges for both the software-validation synthetic set and the approved real-building calibration dataset separately:

- building load, PV availability, grid import, PV-to-load, PV-to-battery, curtailment, battery charge/discharge [kW];
- SOC initial/min/max/final, nominal capacity, efficiency factors, Δt, horizon [kWh/h];
- grid tariffs [RM/kWh], degradation cost [RM/kWh], interval and daily energy totals [kWh], cost totals [RM];
- case coverage: Stage 1-only, `OPTIMAL_TWO_STAGE`, `STAGE1_FALLBACK`, disabled battery, enabled battery cyclic/minimum/target where feasible, solar surplus/charging/curtailment, solar deficit/grid import, TOU tariff; include low-load/high-load/low-solar/high-load grid-limit cases where test configs exist;
- scale sensitivity: near-zero values, maximum values, small/large cost totals and horizon effects on aggregate residuals, evaluated on approved real-building evidence for production calibration (synthetic scale sensitivity is supplementary software-test evidence only). Real-building evidence must include approved timestamps/timezone/interval resolution, meter accuracy/resolution/boundaries, load/PV/tariff/battery metadata where applicable, and uncertainty/model-physical assumption records per `docs/phase-11-od3-calibration-protocol.md`.

#### 7.6.4 Residual measurements to collect

For each calibration case and each matrix check ID, capture full-precision residuals/violations (not serialized rounded values):

- per-interval residual array, signed/absolute convention from §5.2, unit, applicable/not-applicable status;
- per-check maximum absolute residual/violation, interval index of maximum, count of nonzero/near-boundary residuals;
- distribution summary (minimum, median, p95, maximum; or equivalent documented summary) separated by unit (`kW`, `kWh`, `RM`) and check group;
- aggregate residuals for `EA-01`–`EA-04` and `OBJ-05` with explicit horizon and residual formula used (sum vs direct recomputation), demonstrating why a chosen aggregate tolerance is justified rather than assumed `24×`;
- null-tolerance diagnostic run showing `NOT_RUN` and no `PASSED`;
- test comparison against solver feasibility metadata and objective values for `OBJ-03`/`OBJ-04`/`OBJ-05`.

#### 7.6.5 Floating-point and solver feasibility considerations

- HiGHS feasibility options (`primal_feasibility_tolerance=1e-7`, `mip_feasibility_tolerance=1e-6` defaults for verified highspy 1.16.1; configured numeric mapping to those two options only) govern solver acceptance; they are not verification tolerances and must not be copied into τ keys.
- Account for floating-point roundoff in additions/multiplications, efficiency division (`/η_d`), cost products, SOC accumulation across 24 intervals and near-zero values; document observed orders of magnitude and avoid tolerances so large they hide meaningful violations.
- Account for horizon summation and objective scale when calibrating aggregate kWh key; do not assume `24 × τ_kWh,interval` without residual-calculation justification.
- Consider multiple operating scales (synthetic profiles/fixtures such as up to ~1000 kW grid-limit scenarios are software/method validation context only; production calibration requires approved real-building operating-scale evidence) and stability across scenario/config changes; absolute tolerances have unit-specific physical meaning.
- If evidence indicates one aggregate kWh tolerance cannot defensibly cover both daily totals and Stage 2 curtailment objective, document and recommend separate key/scope for owner approval rather than silently widening one tolerance.

#### 7.6.6 Boundary and mutation test evidence

Before recommending values, tests must demonstrate:

1. **Known feasible/boundary cases:** synthetic known-dispatch fixtures with exact equations pass; residuals at/just below candidate tolerance pass; residuals just above candidate tolerance fail. These synthetic boundary fixtures are software/methodology test evidence only, not production calibration data.
2. **Mutation cases:** perturb each variable/constraint independently by meaningful amounts above candidate tolerance (electrical balance term, PV allocation term, Solar Surplus equality/limit, SOC transition/bound/terminal, charge/discharge limits/exclusivity/mode, grid import/limit, cost components/objective/cost-limit/curtailment objective); verification must return `FAILED` for applicable checks. Meaningful violations must be clearly above numerical noise.
3. **Dimension/unit boundaries:** cross-unit confusion tests (Stage 2 curtailment kWh vs Stage 2/Stage 1 RM; ε vs τ_RM; kW vs kWh) ensure no cross-unit comparison; Stage 2 cost-limit `OBJ-04` and solver-objective reconciliation `OBJ-03`/`OBJ-05` fail independently.
4. **Missing-tolerance tests:** for each required key, null/unset/omitted yields `NOT_RUN` for dependent checks and overall `NOT_RUN`; no fallback to solver tolerance/ε/other tolerance; never `PASSED`.
5. **Workflow/battery applicability tests:** Stage 1-only/two-stage/fallback, disabled battery (`SOC-03`/`BAT-05` `NOT_APPLICABLE`, `BAT-06` applicable), optional inverter `NOT_APPLICABLE`; `NOT_APPLICABLE` does not prevent `PASSED` and does not mask failure/not-run.
6. **Real HiGHS integration evidence:** run accepted real HiGHS solutions (not mocks) across currently available synthetic representative profiles/configs to validate software/solver behavior (and, for production calibration, approved real-building scenarios/configs); report solver metadata and residuals; synthetic software evidence is not a substitute for production real-building calibration evidence, and unit/mock tests are complementary but not substitutes for real solver evidence.

#### 7.6.7 Evidence package, recommendation and owner approval process

Before approving numeric values, prepare and retain a calibration evidence record containing:

- required keys/units/check scope table from §7.6.1;
- scenario/config matrix and solver metadata from §§7.6.2–7.6.3 (separating synthetic software/method-validation evidence from approved real-building production calibration evidence);
- residual measurements/statistics from §7.6.4;
- floating-point/solver feasibility analysis from §7.6.5;
- boundary/mutation and missing-tolerance test results from §7.6.6 (synthetic fixtures as methodology/software tests only);
- uncertainty-separation analysis (solver, floating-point/decimal, measurement, input/timestamp/interval, model-structure and physical-system/engineering) and explicit model/physical assumptions/limitations per `docs/phase-11-od3-calibration-protocol.md` §6, including approved meter/engineering metadata where applicable;
- approved real-building data provenance/quality/confidentiality record and any engineering-validation approvals for physical/topology/tariff assumptions (or explicit unresolved limitations preventing production approval);
- candidate numeric value per key, rationale/headroom over observed residual scale, and confirmation that meaningful violations remain detectable (no excessive tolerance);
- owner approval date/decision and exact configuration values/keys, or explicit rejection/request for more evidence. Synthetic-only evidence is insufficient for production OD-3 value approval.

Application rule: keep configuration values `null` until owner approval; implementation handles `null`/unavailable as `NOT_RUN` with no `PASSED`. Any change to τ_kW, state kWh, aggregate kWh, RM or derived interval convention requires re-approval with updated evidence. Numeric values are not selected by the design or implementation agent.

---

## 8. Verification Architecture and Proposed API

### 8.1 Architecture

Proposed new Phase 11 module: `src/optimization/model_verification.py` (implementation not authorized yet). Responsibilities:

1. **Eligibility/handoff validation:** validate `OptimizationSolveResult`/`AcceptedSolution` mapping, outcome/stage, accepted OPTIMAL status and no-valid-dispatch rejection. Reuse the security/validation mindset of Phase 10 but do not call result extraction/export as the verification engine.
2. **Neutral snapshot adapter:** read accepted model variable/parameter values into pure Python records (`DispatchSnapshot`, `ModelContext`) from `accepted_solution.model`; handle disabled fixed-zero variables as exact zero per documented bounds; do not evaluate Pyomo constraint bodies or expressions as acceptance checks.
3. **Pure residual checks:** implement each check in the matrix using formulas in §3; return per-interval residuals/violations and per-check status.
4. **Tolerance/configuration handling:** read `config["optimization"]["validation_residual_tolerance_kw"]` and the approved optional verification keys implemented in Phase 11 (`validation_residual_tolerance_kwh`, `_kwh_aggregate`, `_rm`), call `validate_config(config)` for input schema validity, fail closed when tolerances are unset; never call solver/builder.
5. **Report construction:** aggregate overall status with clear precedence; report configured/applied tolerances, maximum absolute residuals by unit, failed check IDs and diagnostics; optionally reconcile supplied `ProcessedOptimizationResults` without mutating it.

Independence boundary: the verifier may import `ValidatedInterval`, `validate_config`, `OptimizationSolveResult`/`AcceptedSolution` types and read solved model values, but mathematical checks must be implemented from the approved equations directly; they must not import or call `build_optimization_model()`, `solve_stage()` or `solve_optimization()`. It must not serialize Pyomo models.

### 8.2 Proposed public API

```python
def verify_optimization_result(
    solve_result: OptimizationSolveResult,
    intervals: Sequence[ValidatedInterval],
    config: Mapping[str, Any],
    *,
    processed_results: ProcessedOptimizationResults | None = None,
) -> VerificationReport:
    """Independently verify the accepted solved dispatch against V1 constraints."""
```

Proposed supporting API/types (implemented in Phase 11 with `src/optimization/model_verification.py`; original design names retained for traceability):

- `VerificationError(ValueError)` — base error for invalid verification requests.
- `VerificationEligibilityError(VerificationError)` — no valid dispatch, invalid/missing accepted handoff or inconsistent outcome/stage; verification cannot proceed. `NO_VALID_DISPATCH` must never yield a PASSED report.
- Optional `verify_dispatch_snapshot(snapshot, ...)` internal/unit-test entry taking plain values to prove pure-Python independence.
- `VerificationReport` — immutable report; see §9.
- No `build_optimization_model` or solver imports/calls in the pure verification functions.

Behavioral rules:

- Call `validate_config(config)`; malformed config raises existing `ValidationError`.
- If `solve_result` is `NO_VALID_DISPATCH`, missing accepted solution or inconsistent workflow: raise `VerificationEligibilityError`; never PASSED. If workflow is eligible but required tolerances are unset, return a `NOT_RUN` report with applicable diagnostics.
- If `outcome` is `OPTIMAL_TWO_STAGE`, verify the accepted Stage 2 model dispatch and Stage 2 objective/cost-limit checks using recorded Stage 1 objective metadata; the Stage 1 model is intentionally not needed (§8.3).
- If `outcome` is `STAGE1_ONLY_STAGE2_NOT_CONFIGURED` or `STAGE1_FALLBACK`, verify the accepted Stage 1 model; Stage 2-specific checks are `NOT_APPLICABLE`, fallback metadata reported but not treated as two-stage optimal.
- If `processed_results` is supplied, reconcile only after independent calculations; do not use processed values as source for model checks.

### 8.3 Two-stage verification without Stage 1 model handoff

Under the confirmed direction, `src/optimization/solver.py` and the accepted-solution handoff remain unchanged. For `OPTIMAL_TWO_STAGE`, `accepted_solution.model` is the solved Stage 2 model selected by the solver; the Stage 1 model/dispatch is not available.

Independent verification of the selected Stage 2 dispatch proceeds as follows:

1. **Eligibility and workflow metadata (`WF-01`–`WF-07`):**
   - outcome is `OPTIMAL_TWO_STAGE`;
   - `accepted_solution.outcome` equals outcome, `accepted_solution.stage` equals `selected_stage` equals `"curtailment"`;
   - `accepted_solution.stage_result` and `stage2` are accepted `OPTIMAL` with `solution_loaded=true` and finite objective;
   - `stage1` is accepted `OPTIMAL` with stage `"primary"`, `valid_dispatch_available=true`, `fallback_used=false`, `complete=true`, `two_stage_complete=true`;
   - Stage 2 failure metadata is absent; no failed/non-optimal Stage 2 result was selected.
2. **Stage 2 dispatch feasibility (`EB-01`, `PV-01`–`PV-04`, `SC-01`–`SC-02`, `NG-01`, `SOC-01`–`SOC-03`, `BAT-01`–`BAT-06`, `GR-01`–`GR-04`):** apply the same independent formulas to the Stage 2 model values loaded into `accepted_solution.model`; all constraints and bounds are verified directly from plain values, not from Pyomo Stage 2 constraint objects.
3. **Dimensionally consistent Stage 2 quantities:**

   | Quantity | Symbol | Unit | Source / role |
   |---|---|---|---|
   | Stage 1 optimal primary cost | `Z1_stage1_opt` | RM | Recorded `solve_result.stage1.objective_value`; bound reference only, not independently recomputed from Stage 1 dispatch. |
   | Stage 2 primary cost recalculated from accepted dispatch | `Z2_primary_calc` | RM | Independent grid + degradation cost calculation from Stage 2 dispatch values. |
   | Stage 2 curtailment objective recalculated | `Z2_curtail_calc` | kWh | Independent `sum_t pv_curtailed_kw[t] * Δt` from Stage 2 dispatch. |
   | Stage 2 solver-reported curtailment objective | `stage2.objective_value` | kWh | Solver metadata; compared only with `Z2_curtail_calc`, never with RM quantities. |
   | Stage 2 objective tolerance ε | `epsilon_rm` | RM | Configured `optimization.stage2_objective_tolerance_rm`; used only in the Stage 2 primary-cost limit rule. |

4. **Stage 2 solver-objective reconciliation (`OBJ-05`, kWh — separate from cost-limit check):** independently compute `Z2_curtail_calc = sum_t pv_curtailed_kw[t] * Δt` [kWh] from the accepted Stage 2 dispatch and compare with recorded `stage2.objective_value` [kWh] using `τ_kWh,aggregate` (approved OD-1 aggregate key; numeric OD-3 pending; null ⇒ `NOT_RUN`). This confirms the solver-reported curtailment objective matches the dispatch. **Do not compare `stage2.objective_value` or `Z2_curtail_calc` [kWh] with `Z1_stage1_opt`, `Z2_primary_calc` or `epsilon_rm` [RM].**
5. **Stage 2 primary-cost limit relative to recorded Stage 1 optimum plus ε (`OBJ-04`, RM — separate from solver-objective reconciliation):**
   - independently recompute `Z2_primary_calc = sum_t (grid_tariff[t]*grid_import_kw[t] + C_deg*(charge[t]+discharge[t])) * Δt` [RM] from the Stage 2 dispatch;
   - read recorded `Z1_stage1_opt = solve_result.stage1.objective_value` [RM] (verified finite/non-negative metadata in `WF-07`) and configured `epsilon_rm = optimization.stage2_objective_tolerance_rm` [RM] (must be finite non-negative; Stage 2 only exists when ε was configured);
   - check the primary-cost limit [RM] using approved OD-2 fail-closed `τ_RM` (key `optimization.validation_residual_tolerance_rm`; null/unavailable ⇒ `NOT_RUN`):
     `max(0, Z2_primary_calc - (Z1_stage1_opt + epsilon_rm)) <= τ_RM` (`OBJ-04`);
     passing demonstrates the selected Stage 2 dispatch respects the documented cost relaxation relative to the **recorded** Stage 1 optimum. This is the only check comparing Stage 2 primary cost with the Stage 1 primary-cost optimum; ε is part of the constraint limit, not a substitute for τ_RM.
   - **No recorded Stage 2 primary-cost solver objective exists** (Stage 2 solver objective is curtailment [kWh]). `OBJ-03` recorded-primary-solver-objective reconciliation [RM] applies to primary-stage outcomes (`STAGE1_ONLY_STAGE2_NOT_CONFIGURED`, `STAGE1_FALLBACK`); it is `NOT_APPLICABLE` for two-stage. `OBJ-04` and `OBJ-05` are distinct checks: passing one does not imply the other.
6. **Workflow metadata consistency (`WF-06`, `WF-07`):** verify outcome/stage flags, solver/termination/objective metadata, no fallback, no Stage 2 failure diagnostics, and finite Stage 1/Stage 2 objectives. Report `workflow` in the verification report for audit.

Notation warning: Stage 1 optimal primary cost (`Z1_stage1_opt`, RM), Stage 2 recalculated primary cost (`Z2_primary_calc`, RM), Stage 2 curtailment objective (`Z2_curtail_calc`/`stage2.objective_value`, kWh) and ε (`epsilon_rm`, RM) must remain distinct in report fields, residual keys and diagnostics. No cross-unit comparison is permitted. Stage 2 cost-limit verification (`OBJ-04`) is separate from solver-objective reconciliation (`OBJ-03` primary cost / `OBJ-05` curtailment).

Limitations (documented honestly; no `solver.py` change):

- **Stage 1 dispatch feasibility is not independently rechecked.** Stage 1 constraints and Stage 1 objective recomputation cannot be performed without the Stage 1 model/dispatch, which is not retained. Verification relies on Phase 09's accepted Stage 1 `OPTIMAL` metadata as the recorded optimum `Z1*`. It cannot detect corruption of the recorded Stage 1 objective value after solve beyond type/finite/non-negative checks.
- **Stage 2 cost-limit verification uses recorded Stage 1 objective metadata** as the bound reference; if that metadata differs from the value used when Stage 2 was constructed, independent verification would not detect it from the Stage 2 model alone without inspecting Stage 2 internals. The report must state this metadata dependency.
- **Stage 2 curtailment objective verification (`OBJ-05`)** is an energy quantity [kWh] and confirms reported curtailment objective equals recomputed curtailment energy; it does not by itself prove global optimality beyond solver `OPTIMAL` status/termination and must not be compared with Stage 1/Stage 2 RM costs or ε.
- Stage 1-only and `STAGE1_FALLBACK` have the accepted Stage 1 model in `accepted_solution.model`; for those outcomes `OBJ-03` independently reconciles recalculated primary cost against recorded `stage1.objective_value` [RM], and Stage 2-specific checks (`OBJ-04`, `OBJ-05`) are `NOT_APPLICABLE`. For `OPTIMAL_TWO_STAGE`, `OBJ-03` (primary-cost solver-objective reconciliation) is `NOT_APPLICABLE` because no Stage 2 primary-cost solver objective is recorded.
- No model rebuild, re-solve or Stage 1 model retention is introduced.

### 8.4 Proposed report schema

`VerificationReport` fields (units explicit; no Pyomo objects):

| Field | Type / content |
|---|---|
| `verification_status` / `overall_status` | `PASSED`, `FAILED` or `NOT_RUN` (see §9.2); separate from Phase 10 `validation_status`. |
| `workflow` | outcome, selected stage, complete/two_stage_complete/fallback_used, valid_dispatch_available, stage1/stage2 status/termination/runtime summary. |
| `checks` | tuple/list of `CheckResult` objects in stable order (matrix check IDs). |
| `tolerances` | configured `validation_residual_tolerance_kw` (or null), derived `τ_kWh,interval`, explicit state/aggregate kWh keys (or null), explicit `validation_residual_tolerance_rm` (or null), ε, solver tolerance config/applied options; residual/horizon definition for aggregate key; explicit “not configured” states. |
| `maximum_absolute_residual` / `maximum_absolute_residual_by_unit` | Per-check maxima and unit-keyed maxima (`kW`, `kWh`, `RM`, dimensionless); never combine incompatible units into one misleading scalar. |
| `failed_constraints` | tuple of failed check IDs/diagnostic labels; empty when none. |
| `diagnostics` | tuple of human-readable messages including unset tolerances, disabled battery N/A, Stage 2 fallback/unavailable, R-07/D-08 limitations. |
| `recomputed` | optional full-precision energy/cost totals and interval dispatch snapshot summary for audit (not exported automatically). |

`CheckResult` fields:

- `check_id` (e.g. `EB-01`, `PV-01`, `SOC-02`)
- `description` / mathematical rule reference
- `status`: `PASSED`, `FAILED`, `NOT_RUN`, `NOT_APPLICABLE`
- `unit`: `kW`, `kWh`, `RM`, `dimensionless`, `status`
- `tolerance`: applied numeric tolerance or `None` with reason
- `residuals`: per-interval signed/absolute residuals or non-negative violations (or `None` for structural checks)
- `maximum_absolute_residual`: max absolute residual/violation or `None`
- `failed_intervals`: indices exceeding acceptance (or violating structural predicate)
- `acceptance_condition`: textual/mathematical rule
- `applicability`: reason (e.g. battery enabled, battery disabled, Stage 2 only, max AC limit not configured)
- `diagnostic`: clear message for `NOT_RUN`/`FAILED`/`NOT_APPLICABLE`.

---

## 9. Verification Status and Reporting Schema

### 9.1 Individual check status

| Status | Meaning |
|---|---|
| `PASSED` | Check was executed for all applicable intervals/conditions and every residual/violation satisfied its acceptance condition. |
| `FAILED` | Check was executed and at least one applicable interval/condition violated its acceptance condition or structural rule. |
| `NOT_RUN` | Check could not be evaluated because a required prerequisite/tolerance/input was missing (for example τ_kW unset, energy tolerance source unset, RM cost tolerance unset/unapproved, missing required metadata, or verification not requested). Not a pass. |
| `NOT_APPLICABLE` | Check does not apply under the actual configuration/outcome (for example SOC/mode/terminal checks with disabled battery, Stage 2 checks in Stage 1-only mode, optional inverter check with `max_ac_output_kw: null`). Include reason. |

### 9.2 Phase 11 verification result status and transitions

The Phase 11 report has a separate `verification_status` (report-level `overall_status`). Proposed values are `PASSED`, `FAILED` and `NOT_RUN`; `NOT_APPLICABLE` is a check-level status only.

**Confirmed overall status precedence (required checks):**

1. Any required check `FAILED` → overall `FAILED`.
2. No `FAILED` checks but at least one required check `NOT_RUN` → overall `NOT_RUN`.
3. All required checks `PASSED` or `NOT_APPLICABLE` → overall `PASSED`.

`NOT_APPLICABLE` checks do not cause a failure and do not prevent `PASSED`; they are excluded from the `FAILED` and `NOT_RUN` counts and require a recorded reason. Core accepted-solution checks (`EB-01`, `PV-01`, `GR-02`, etc.) are always applicable, so an accepted-solution verification cannot be entirely `NOT_APPLICABLE`.

**Missing-tolerance guard:** any required check whose tolerance key is null, omitted, or unavailable is `NOT_RUN`, which forces overall `NOT_RUN`; no silent `PASSED` is possible. OD-2 is approved fail-closed, so RM checks (`OBJ-01`–`OBJ-04`) are required gating checks and a null/unavailable `τ_RM` forces `NOT_RUN`.

| Report status | Transition condition |
|---|---|
| `PASSED` | Eligibility/workflow checks pass; no required check is `FAILED` or `NOT_RUN`; every required check is `PASSED` or genuinely `NOT_APPLICABLE` with recorded reason; required tolerances are configured (`τ_kW`, approved state/aggregate kWh keys where applicable, and `τ_RM` for required RM checks). |
| `FAILED` | Eligibility is valid and one or more required checks is `FAILED` (including workflow metadata inconsistency or residual/violation above acceptance). `FAILED` takes precedence over `NOT_RUN` when an actual failure is known. |
| `NOT_RUN` | Eligibility is valid, no required check is `FAILED`, but one or more required checks is `NOT_RUN` because a required tolerance is null/omitted/unavailable (`τ_kW`, state kWh, aggregate kWh, or `τ_RM`), required accepted metadata/input is missing, or verification cannot execute required checks. If `NO_VALID_DISPATCH` or invalid/missing accepted handoff prevents verification, raise `VerificationEligibilityError` (or, if a report is required, return `NOT_RUN` with diagnostics); never return `PASSED`. |
| Check-level `NOT_APPLICABLE` | Applies to a specific check only (e.g., SOC/mode/terminal checks when `battery.enabled=false`; Stage 2 checks in `STAGE1_ONLY_STAGE2_NOT_CONFIGURED`/`STAGE1_FALLBACK`; `PV-04` when `max_ac_output_kw` is null; `OBJ-03` in `OPTIMAL_TWO_STAGE`). It does not cause failure or prevent `PASSED`, but must include the reason. |

### 9.3 Phase 10 `validation_status` remains unchanged

`result_processor.extract_results()` continues to emit `"validation_status": "not_validated"`, and `result_exporter.py` continues to reject any summary whose `validation_status` is not `"not_validated"`. No source change is authorized in this step, and Phase 11 implementation must not modify Phase 10 output behavior.

- The Phase 11 verification result is a **separate** report/status (`verification_status` in the Phase 11 verification report), not written into Phase 10 CSV/JSON and not used to alter Phase 10 `validation_status`.
- No mapping from Phase 11 report status to Phase 10 `validation_status` is implemented in Phase 11; even a Phase 11 `PASSED` report does not change the exported Phase 10 field.
- Any future proposal to integrate verification status into Phase 10 exports must come after the separate Phase 11 verification report exists and requires separate explicit owner approval; it is out of scope for this design implementation.
- If verification cannot run or is not run, the separate report is `NOT_RUN` (or eligibility error); Phase 10 remains `"not_validated"`. Solver `OPTIMAL` status never suffices for a Phase 11 `PASSED` result.

---

## 10. Dataset and Test Coverage Assessment

All existing files in `data/synthetic/` are synthetic development data; none were modified or regenerated. Existing Phase 08/09/10 tests pass as recorded previously (97 tests at Phase 10 closure; not rerun in this discovery step).

### 10.1 Existing synthetic dataset suitability

| Dataset | Profile summary (read-only) | Useful verification coverage | Configuration / caveats |
|---|---|---|---|
| `data/synthetic/daily_input.csv` | 24 h; load 380–820 kW; PV 0–95 kW; PV < load every interval (no surplus); flat 0.50 RM/kWh. | PV allocation, load-first, grid import/balance, energy/cost totals, Stage 1-only baseline, two-stage baseline (PV below load; curtailment likely zero), disabled? no (battery enabled in example). | Example config cyclic; PV never exceeds load; battery may idle under cyclic/flat tariff; good for non-surplus/grid-import coverage. |
| `scenario_solar_surplus.csv` | 7 intervals PV > load; PV up to 100 kW; load 40–85 kW; surplus up to 60 kW > 50 kW charge limit; 16 deficit intervals. | Solar Surplus Charging, PV load-first, charging/curtailment, `SC-01`/`PV-03`/`SC-02`, charge limit binding potential, energy totals, cost recalculation. | Configure degradation/ε/tariff as needed; actual charging vs curtailment depends on objective/SOC/terminal policy; solver outcome not verified yet. |
| `scenario_tou_tariff.csv` | Same load/PV shape as solar surplus; tariff 0.20–0.85 RM/kWh. | Time-varying grid cost and degradation cost reconciliation, Stage 2 curtailment (with ε configured), objective cost checks. | Stage 2 requires explicit ε; synthetic tariff only, not actual utility tariff. |
| `scenario_battery_disabled.csv` | 7 surplus intervals, load 40–85 kW, PV up to 100 kW. | Disabled battery: fixed zero flows, no SOC/mode/terminal constraints, `null` SOC/SOC%, PV-first/curtailment, grid deficit; `BAT-06`/`BAT-07`. | Requires `battery.enabled: false` and cyclic-only policy; Phase 09 review recorded no real optimal disabled-battery LP solve yet (LOW-02). |
| `scenario_battery_soc_limits.csv` | High load morning/evening, midday PV surplus; load 30–140 kW; PV up to 100 kW. | SOC lower/upper bounds, SOC dynamics, cyclic/minimum/target terminal policies, energy accounting. | Designed with illustrative bounds/initial SOC 75; actual reachability/binding depends on solver/objective; cyclic infeasibility possible under variants. |
| `scenario_battery_power_limits.csv` | Strong midday surplus and high evening load; load 25–140 kW; PV up to 100 kW. | Charge/discharge maximum power limits, mode exclusivity, curtailment/energy totals. | Actual limit binding depends on dispatch; test may assert verification regardless of binding and use known dispatch unit tests for binding cases. |
| `scenario_solar_deficit.csv` | PV 0–15 kW throughout; normal load 380–820 kW; PV < load always. | Low/zero-surplus PV allocation, grid import/balance, zero PV-to-battery/charge, grid import limit; with cyclic battery may idle. | For battery discharge coverage, use approved non-cyclic policy or documented test config/initial SOC; no dataset change. |
| `scenario_low_solar.csv` | PV 0–38 kW; load 380–820 kW; PV < load always. | Low-solar grid import, PV allocation/balance, cost reconciliation. | No surplus; battery may idle under cyclic/flat tariff. |
| `scenario_low_load.csv` | Load 247–533 kW; PV 0–95 kW; PV < load always. | Low-demand grid/balance/cost checks. | Baseline PV < load. |
| `scenario_high_load.csv` | Load 437–943 kW; PV 0–95 kW; PV < load always; max deficit 856 kW < 1000 kW example limit. | High-load grid import/limit check, energy/cost totals. | To test binding grid import limit, use a documented test config override (e.g. lower limit) or an infeasibility test; do not treat override as engineering limit. |

### 10.2 Required scenario coverage and gaps

| Required verification scenario | Existing asset | Status / gap |
|---|---|---|
| Solar surplus with battery charging | `scenario_solar_surplus.csv`, `scenario_tou_tariff.csv` | Dataset exists; need verification tests asserting `PV-*`, `SC-*`, battery charge/SOC checks and actual charging behavior under chosen test config. |
| Battery discharging | `scenario_battery_power_limits.csv`, `scenario_battery_soc_limits.csv`, `scenario_solar_deficit.csv` (with policy/initial SOC override) | Need real accepted dispatch that actually discharges (cyclic/flat may idle); test unit known-dispatch fixtures plus solver-backed scenario. |
| No solar generation | No full-day zero-PV CSV; `daily_input.csv` has zero PV only at night; `scenario_solar_deficit.csv` has very low PV (0–15 kW). | Missing full-day no-solar dataset. Use in-test synthetic/validated fixture (do not regenerate project datasets) or explicit documented test override; assert grid-only/PV zero behavior. |
| Disabled battery | `scenario_battery_disabled.csv` | Dataset exists; real optimal disabled-battery solve/verification test missing (Phase 09 LOW-02). |
| Grid import only | `daily_input.csv` (PV < load, battery may idle) / grid-only fixture | Need explicit grid-only/no-PV or battery-disabled configuration test; `daily_input` still has PV. |
| Battery cyclic terminal SOC | Example config + `scenario_battery_soc_limits.csv` / solver tests | Phase 08 tests constraint form; Phase 09/10 real solve exists for example config; need Phase 11 terminal verification tests including boundary/mutation. |
| Battery minimum terminal SOC | No dataset-specific; config override on existing data | Existing Phase 08 test checks constraint model bounds only; no real HiGHS accepted solve/verification test recorded. Add test with documented synthetic values. |
| Battery target terminal SOC | No dataset-specific; config override on existing data | Same gap as minimum; add real solve + verification tests; ensure feasible/infeasible cases tested. |
| Stage 1 fallback | Existing solver tests force Stage 2 model/execution/non-optimal failure with real Stage 1 | Need verification tests that fallback accepted Stage 1 is verified, Stage 2 checks N/A, failed Stage 2 never selected. |
| Two-stage optimal | `daily_input.csv` with `stage2_objective_tolerance_rm=0.01` (existing test) and surplus/TOU data | Need real two-stage verification test with curtailment > 0 profile, Stage 2 cost limit/curtailment checks and `OBJ-05`. |
| Initial SOC at minimum/maximum | No dedicated dataset; config overrides (`initial_soc_kwh = E_min/E_upper`) | Missing test cases; add unit/config tests and real solve where feasible; do not present values as engineering specs. |
| Charge/discharge power limit reached | `scenario_battery_power_limits.csv` intended; no recorded real binding proof | Need solver-backed test or known dispatch fixture demonstrating limit binding; verification must check `BAT-01/BAT-02`. |
| Grid import limit reached | `scenario_high_load.csv` max deficit below example 1000 kW | Missing dataset/test with realistic? Test with documented config override to reach limit and infeasibility case; preserve no invented engineering limit. |
| Terminal SOC infeasibility | No dedicated dataset/test; existing real infeasible Stage 1 test in `tests/test_solver.py` uses disabled battery with zero grid import limit, not an unreachable terminal SOC | Add explicit terminal SOC infeasibility solver test and verify `NO_VALID_DISPATCH` cannot be validated. |
| Invalid input / solver failure/unavailable | Existing Phase 07/09 tests | Add verification-layer refusal/report tests; no PASSED on failed/unavailable solver or missing dispatch. |
| Tolerance unset / boundary | No Phase 11 tests yet | Missing tests for τ null (`NOT_RUN`), exact boundary pass/fail, RM/energy tolerance decisions, and no hidden defaults. |

### 10.3 Required test layers for Phase 11 (future implementation)

1. **Pure unit tests** with known synthetic dispatch snapshots (no Pyomo/solver) for every matrix check and formula, including exact/failing boundaries and mutation of each constraint.
2. **Real HiGHS integration tests** using accepted solver outcomes (Stage1-only, Stage2 optimal, Stage1 fallback, disabled battery, cyclic/minimum/target SOC, surplus/charging/curtailment, deficit/grid import, TOU tariff).
3. **Eligibility/error tests:** `NO_VALID_DISPATCH`, missing/inconsistent accepted handoff, wrong stage/outcome, wrong interval count, non-finite/missing values, no builder/solver calls during verification.
4. **Report/status tests:** PASSED/FAILED/NOT_RUN/NOT_APPLICABLE precedence, maximum residual by unit, configured/applied tolerance metadata, diagnostic messages, optional processed-result reconciliation.
5. **Documentation/test report** `docs/model-verification-report.md` after implementation approval; tests must not modify datasets or generate project output files.

---

## 11. Deferred Assumptions and Limitations

### 11.1 Deferred engineering assumptions preserved

- **R-07 (deferred):** optional `solar.max_ac_output_kw` numerical validation tolerance remains unresolved. `data_validator.py` currently rejects `pv_available_kw > max_ac_output_kw` strictly with no tolerance; `optimization_model.py` adds `pv_inverter_limit` only when configured. Phase 11 must not select an R-07 tolerance or claim the configured limit is verified equipment data. `PV-04` is a mathematical check only and remains conditional/deferred for engineering interpretation.
- **D-08 (pending engineering validation):** the common AC bus, physical AC/DC topology, inverter arrangement/efficiency scope and equipment ratings are unverified temporary assumptions. `pv_inverter_limit`/battery inverter constraints are not verified physical topology. Phase 11 mathematical verification cannot validate physical installation correctness.
- **D-06 (provisional):** disabled-battery behavior (zero flows, null SOC/SOC%, no terminal SOC constraint) is preserved; verification reports battery checks `NOT_APPLICABLE` and checks fixed-zero flows, never interprets null SOC as 0%.
- **D-09 (provisional/deferred):** degradation cost AC-throughput basis retained; `C_deg = 0.0` is initial-test only and not evidence of zero cycling cost; calibration/economic validation remains deferred.
- **D-MR-07:** V1 energy-only hourly tariff; no demand/fixed/tax/complex billing; no real-world savings/payback claims.
- **R-04/R-05/R-06 (resolved Phase 07, not changed):** daily local calendar day/timezone, positive nominal capacity when enabled, disabled battery cyclic-only policy remain input validation constraints.

### 11.2 Distinction between verification levels

| Level | What Phase 11 can verify | What it cannot verify |
|---|---|---|
| Mathematical model verification | Accepted dispatch satisfies documented equations/constraints/objective formulas within approved tolerances; independent residuals/reconciliation. | That the model represents a real building or that verified equipment topology exists. |
| Numerical solver verification | Only accepted `OPTIMAL` HiGHS results eligible; finite values; status/termination/metadata consistency; no rebuild/re-solve. | Global optimality beyond solver status/termination; solver correctness for arbitrary data; physical feasibility. |
| Physical engineering validation | Conditional mathematical checks of configured limits/topology assumptions only; report D-08/R-07 limits. | Actual AC/DC topology, inverter sizing/ratings, meter calibration, installation safety, real equipment limits; requires engineering review/data (D-08/R-07 and later phases). |
| Real-world operational validation | Nothing beyond synthetic/validated test data. | Actual building energy performance, measured savings, payback or financial claims; requires verified baseline/data/assumptions and later phases. |

No claim of physical engineering validation or real-world savings is made by this design.

### 11.3 Proposed documentation cleanup (not applied in this step)

These are documentation-only corrections to align existing files with already-approved decisions/implementation. They do not change the mathematical model or any approved decision; they are proposed here for separate documentation maintenance and are not applied in this step.

1. **`docs/05-input-dataset-specification.md` §5.2, Optimization bullet (stale `real` wording):**
   - Current sentence:
     > Dataset metadata must be supplied explicitly as `dataset_id` and `dataset_type`; use documented dataset classifications (`synthetic`, `historical`, `forecast`, `scenario`). Do not infer classification from CSV contents or filenames. The example term `real` is not an established classification in §7; an owner decision is required if it should be added or aliased.
   - Proposed replacement:
     > Dataset metadata must be supplied explicitly as `dataset_id` and `dataset_type`; use the documented dataset classifications (`synthetic`, `historical`, `forecast`, `scenario`; owner decision D-25). Do not infer classification from CSV contents or filenames. The generic label `real` is not an approved classification or alias and must be rejected.
2. **`docs/04-optimization-model.md` document status header:**
   - Current line:
     > **Status:** Draft — Updated with approved Phase 05 decisions (MR-01, MR-02); subject to engineering review
   - Proposed replacement:
     > **Status:** V1 mathematical specification approved for implementation, incorporating approved Phase 05 decisions (MR-01, MR-02) and subsequent approved decisions; physical engineering assumptions (including D-08 topology and R-07 inverter-limit/tolerance) remain unverified and deferred
   - Rationale: the mathematical content is the implemented source of truth per `AGENTS.md` and Phase 08/09/10 reviews, while physical topology/equipment validation (D-08/R-07 and later phases) remains outstanding. No equation or approved decision changes.

No other documentation mismatch relevant to Phase 11 was identified in the inspected files.

---

## 12. Risks and Unresolved Owner Decisions

### 12.1 Owner decision status

- **OD-1 — APPROVED:** layered kWh policy (derived interval transition for `SOC-02`; separate explicit state kWh key for `SOC-03`/`BAT-05`; explicit aggregate kWh tolerance defined from actual residual/horizon for daily sums/`OBJ-05`, no automatic `24×`; `SOC-01` exact config).
- **OD-2 — APPROVED:** fail-closed RM verification with explicit `optimization.validation_residual_tolerance_rm`; null/unavailable → relevant required checks `NOT_RUN`; Stage 2 cost-limit check (`OBJ-04`) separate from solver-objective reconciliation (`OBJ-03` primary RM / `OBJ-05` curtailment kWh).
- **OD-3 — NOT YET APPROVED:** numeric tolerance values for the approved keys remain unconfigured; calibration plan in §7.6 and Owner Decision Record/calibration plan section below must be executed and values owner-approved before any `PASSED` or Phase 11 acceptance.

All other prior items are resolved by confirmed design directions, approved OD-1/OD-2, or documented limitations: MR-01 balance is fixed; existing `validation_residual_tolerance_kw` is retained as the single kW tolerance; Stage 1 handoff remains unchanged with the two-stage limitation documented (§8.3); exact binary membership is required; Phase 10 `validation_status` remains unchanged; R-07 and D-08 remain deferred. Documentation cleanup proposals in §11.3 are editorial alignment with already-approved decisions, not new engineering decisions; they are not applied here.

### 12.2 Risks and implementation constraints

- **Do not substitute solver feasibility tolerance or ε for verification tolerances:** solver defaults (HiGHS) and Stage 2 ε (RM) have different purposes/units; doing so would hide residual errors or allow invalid dispatch to appear valid.
- **Do not report verification `PASSED` merely because solver status is `OPTIMAL`:** solver OPTIMAL is necessary, not sufficient; all applicable independent checks must pass under configured owner-approved tolerances.
- **Do not rebuild/re-solve:** `AcceptedSolution` model handoff must be consumed directly; Stage 1 fallback/Stage 2 selection integrity must be preserved; no optimization experiment/output in this design.
- **Do not evaluate Pyomo constraint bodies as verification arithmetic:** independence requirement; Pyomo constraint object presence only for structural checks (e.g., disabled component absence), not as residual calculation.
- **Disabled battery pitfalls:** absent SOC/mode parameters must not be accessed or defaulted to 0% SOC; fixed-zero flows may have unloaded `None` values only where bounds are `(0,0)`; handle explicitly.
- **Unit clarity:** `nominal_capacity_kwh` (SOC% denominator) ≠ `maximum_soc_kwh` (`E_upper`); kW (power) ≠ kWh (energy) ≠ RM (cost); Stage 2 objective is curtailment [kWh], not cost [RM].
- **R-07/D-08:** physical topology/inverter limits unverified; mathematical verification is not physical engineering validation; no real-world savings claims.
- **Stage 1 verification limitation in two-stage mode:** confirmed handoff unchanged; only Stage 2 model accepted; Stage 1 objective is recorded metadata; do not fabricate Stage 1 dispatch or claim independent Stage 1 objective verification.
- **Report unit-aware maxima:** do not collapse kW/kWh/RM residuals into one number; keep per-unit maxima and per-check maxima.
- **Phase 10 output boundary:** `validation_status="not_validated"` remains unchanged; Phase 11 verification status is separate; no output export mapping is implemented in Phase 11.

---

## 13. Implementation Recommendations

1. **Apply approved OD-1 and OD-2 in implementation; execute OD-3 calibration and obtain numeric value approval before any `PASSED` result/phase acceptance.** Do not select numeric tolerance values or modify `validation_status` in this design step. Proposed documentation cleanup in §11.3 may be applied separately through documentation maintenance without changing the mathematical model or approved decisions.
2. After approval to implement, implement `src/optimization/model_verification.py` with:
   - eligibility/handoff validation matching accepted outcomes and rejecting `NO_VALID_DISPATCH`;
   - neutral snapshot adapter from `accepted_solution.model` (no rebuild/re-solve; no Pyomo constraint-body evaluation as verification math);
   - independent pure-Python checks for every matrix ID in §6, including Stage 2 dispatch/cost-limit/curtailment checks in §8.3 using recorded Stage 1 objective metadata;
   - fail-closed tolerance handling using existing `validation_residual_tolerance_kw`, approved OD-1 state/aggregate kWh keys, and approved OD-2 `validation_residual_tolerance_rm`; null/unavailable ⇒ relevant required checks `NOT_RUN`; no hidden defaults or second kW key;
   - `VerificationReport`/`CheckResult` dataclasses and statuses in §§8–9 with separate `verification_status`;
   - exact `battery_mode ∈ {0,1}` check; unit-aware residual maxima, failed check list and diagnostics; no Pyomo serialization.
3. Keep Phase 10 behavior unchanged: `validation_status="not_validated"` remains; do not modify `result_processor.py` or `result_exporter.py` for validation status. Phase 11 produces a separate verification report; any future integration into Phase 10 exports is out of scope and requires separate explicit owner approval.
4. Add `tests/test_optimization_constraints.py`:
   - pure unit tests with deterministic dispatch fixtures for every check, exact boundaries, mutated failures, disabled battery, optional inverter limit, Stage 2 cost limit (`OBJ-04`) separately from solver-objective reconciliation (`OBJ-03`/`OBJ-05`), two-stage workflow metadata and report schema;
   - real HiGHS integration/calibration evidence tests for Stage 1-only, Stage 2 optimal, Stage 1 fallback, disabled battery, cyclic/minimum/target terminal SOC, solar surplus charging/curtailment, deficit/grid import and TOU cost reconciliation;
   - eligibility/error tests for `NO_VALID_DISPATCH`, missing/invalid handoff, interval/model mismatch, non-finite/missing values, null τ_kW/state/aggregate/RM tolerance → `NOT_RUN`/no `PASSED`;
   - tests patching `build_optimization_model` and solver to fail if verification reconstructs/re-solves; tests confirming no project output files are generated.
5. Execute the OD-3 calibration plan (§7.6): collect solver metadata, operating scales, full-precision residual distributions and mutation/boundary/real-HiGHS evidence; prepare an evidence package with candidate values and rationale; obtain explicit owner approval/configuration before any `PASSED` result. Produce `docs/model-verification-report.md` after implementation approval with actual test evidence (distinguish unit/mock vs real HiGHS tests; do not report skipped/unrun as passed). Do not modify datasets or generate CSV/JSON files during tests; use temporary directories and synthetic fixtures.
6. Preserve deferred items: R-07, D-08, D-06, D-09, D-MR-07, Phase 10 LOW-01–LOW-04 follow-ups (not marked resolved by Phase 11 design). Do not modify `src/optimization/solver.py` or retain a Stage 1 model handoff. Phase 12 must not start until Phase 11 is separately approved/completed.

---

## Owner Decision Record and OD-3 Tolerance Calibration Plan

### OD-1 — Layered kWh tolerance policy: APPROVED

| Item | Approved design |
|---|---|
| SOC transition residual (`SOC-02`) | `τ_kWh,interval = τ_kW × Δt`; valid per-interval energy-flow conversion; derived from existing `optimization.validation_residual_tolerance_kw`; no new kW key. |
| Stored-energy state checks (`SOC-03`, `BAT-05`) | Use separate explicit kWh tolerance `optimization.validation_residual_tolerance_kwh` (`τ_kWh,state`); do not automatically reuse `τ_kWh,interval`. |
| Daily aggregate energy checks (`EA-01`–`EA-04`, `OBJ-05`) | Tolerance defined according to actual residual calculation and horizon via explicit `optimization.validation_residual_tolerance_kwh_aggregate` (`τ_kWh,aggregate`); do **not** automatically multiply single-interval tolerance by 24 without technical justification. |
| SOC-01 configuration check | Retain exact configuration validation (`E_min <= E0 <= E_upper`); no flow-derived tolerance. |
| Numeric values | Not approved in OD-1; OD-3 calibration/approval pending. Missing/null required tolerance ⇒ `NOT_RUN`, never `PASSED`. |

### OD-2 — RM reconciliation policy: APPROVED

| Item | Approved design |
|---|---|
| Policy | Fail-closed RM verification (report-only policy rejected). |
| Key | New explicit `optimization.validation_residual_tolerance_rm` (RM, finite nonnegative or null); never reuse ε or kW/kWh tolerances. |
| Null/unavailable behavior | Relevant required RM checks `NOT_RUN`; overall `verification_status` cannot be `PASSED`. |
| Stage 2 primary-cost limit check | `OBJ-04`: `max(0, Z2_primary_calc - (Z1_stage1_opt + ε)) <= τ_RM`, where ε is `stage2_objective_tolerance_rm` (limit parameter) and τ_RM is verification tolerance. |
| Solver-objective reconciliation | Separate checks: `OBJ-03` primary-stage recalculated primary cost [RM] vs recorded `stage1.objective_value` [RM] within `τ_RM`; `OBJ-05` Stage 2 recalculated curtailment [kWh] vs recorded `stage2.objective_value` [kWh] within `τ_kWh,aggregate`. `OBJ-04` is not solver-objective reconciliation. |
| Numeric value | Not approved in OD-2; OD-3 calibration/approval pending. Missing/null ⇒ `NOT_RUN`, never `PASSED`. |

### OD-3 — Numeric tolerance values: NOT YET APPROVED — calibration plan

**Status:** No numeric tolerance values are approved or selected. The following plan (details in §7.6) must be executed before recommending values to the owner; then owner approval/configuration is required before any verification report may be `PASSED`.

1. **Required keys / units / checks:**

   | Key | Unit | Applies to | Status |
   |---|---|---|---|
   | `optimization.validation_residual_tolerance_kw` | kW | All power residual/violation checks (`EB-01`, `PV-*`, `SC-*`, `NG-01`, `BAT-01`–`BAT-04`, `BAT-06`, `GR-*`); single kW key | Value pending OD-3 |
   | `optimization.validation_residual_tolerance_kwh` | kWh | Stored-energy state checks `SOC-03`, `BAT-05` | Key approved OD-1; value pending OD-3 |
   | `optimization.validation_residual_tolerance_kwh_aggregate` | kWh | Gated horizon-summed energy/objective checks `EA-01`–`EA-04`, `OBJ-05`; residual/horizon-defined, not auto `24×` | Key approved OD-1; value pending OD-3 |
   | `optimization.validation_residual_tolerance_rm` | RM | `OBJ-01`–`OBJ-04` cost/objective reconciliation; fail-closed | Key approved OD-2; value pending OD-3 |
   | Derived `τ_kWh,interval = τ_kW × Δt` | kWh | `SOC-02` only | Derived; no separate config value |
   | `optimization.stage2_objective_tolerance_rm` (ε) | RM | Stage 2 cost-limit constraint only (`OBJ-04` limit) | Existing optimization parameter; not verification tolerance |
   | `optimization.solver_feasibility_tolerance` | Solver-specific | HiGHS solver settings only | Not verification tolerance |

2. **Required solver metadata:** solver/backend versions; outcome/stage/fallback/completion flags; Stage 1/Stage 2 status, acceptance, termination, objective/bound, runtime, solution_loaded, diagnostics; `solver_tolerance_config`, `applied_solver_options`, whether HiGHS defaults apply; configured ε; horizon/Δt; scenario/config/dataset ID and synthetic classification.
3. **Representative operating scales:** load/PV/grid/battery flows [kW]; SOC/initial/min/max/final/capacity [kWh]; Δt/horizon [h]; tariffs/degradation [RM/kWh]; daily energy [kWh]; daily cost [RM]; Stage 1-only, two-stage, fallback, disabled battery, cyclic/minimum/target SOC where feasible, solar surplus/curtailment, deficit/grid import, TOU and load/grid-limit variations.
4. **Residual measurements:** full-precision per-interval residuals/violations per check ID, maximum absolute residual, interval index, distribution summary (min/median/p95/max), unit-separated; aggregate residuals with explicit formula/horizon; diagnostic null-tolerance runs confirming `NOT_RUN`/no `PASSED`.
5. **Floating-point and solver feasibility:** document HiGHS default feasibility settings (Phase 09 verified `primal_feasibility_tolerance=1e-7`, `mip_feasibility_tolerance=1e-6` for highspy 1.16.1) and numeric mapping only as metadata; analyze floating roundoff, efficiency division, 24-interval accumulation, objective/cost scale and near-zero values; ensure tolerance exceeds numerical noise while remaining far below meaningful violations; no copying solver tolerance/ε into τ; no automatic `24×` aggregate assumption.
6. **Boundary and mutation tests:** known feasible fixtures pass at/below candidate tolerance; just-above tolerance fails; each constraint/variable mutation by meaningful amount above tolerance triggers `FAILED`; cross-unit tests (kWh curtailment vs RM costs, ε vs τ_RM) ensure separation; `OBJ-04` cost limit and `OBJ-03`/`OBJ-05` solver-objective reconciliation fail independently; null/missing tolerance tests produce `NOT_RUN` and never `PASSED`; disabled-battery/N/A and workflow applicability tests; real HiGHS integration evidence (unit/mock tests complementary, not substitutes).
7. **Evidence package / recommendation / approval:** compile scenario matrix, solver metadata, residual measurements/statistics, floating-point analysis, boundary/mutation results, candidate values with rationale/headroom and justification that violations remain detectable; recommend values to project owner; obtain explicit owner approval/configuration; record approval date/scope and review triggers (dataset/config/solver/Δt changes). Keep all values `null` until approved; any change requires re-approval with updated evidence.

### Final unresolved decisions

- **OD-3 — numeric tolerance values:** still requires calibration evidence and explicit owner approval/configuration for `validation_residual_tolerance_kw`, `validation_residual_tolerance_kwh`, `validation_residual_tolerance_kwh_aggregate`, and `validation_residual_tolerance_rm`. No other design decision remains unresolved.

---

## Final Recommendation

**`READY_FOR_IMPLEMENTATION_WITH_OWNER_DECISIONS`**

OD-1 and OD-2 are approved; implementation may proceed using the approved layered kWh policy and fail-closed RM policy, with missing/null tolerances handled as `NOT_RUN` (never silent `PASSED`). The sole remaining owner decision is **OD-3**: approve/configure numeric tolerance values after executing the calibration plan and reviewing its evidence; no verification report may be `PASSED` or Phase 11 constraint verification accepted until those values are approved.

The design remains consistent with: MR-01 full electrical balance; single existing kW tolerance; explicit kW/kWh/RM unit separation; Stage 2 primary-cost limit (`OBJ-04`) separate from solver-objective reconciliation (`OBJ-03`/`OBJ-05`); dimensionally distinct Stage 2 primary cost (RM) vs curtailment objective (kWh) vs Stage 1 optimum/ε (RM); overall precedence FAILED → NOT_RUN → PASSED/`NOT_APPLICABLE` eligibility; unchanged Stage 1 handoff; exact binary mode membership; preserved R-07/D-08; unchanged Phase 10 `validation_status`; and a separate Phase 11 verification report (mathematical verification is not physical engineering validation).

No source code, tests, configuration, datasets, optimization outputs or other documentation were modified; only `docs/phase-11-verification-design.md` was updated. No implementation, Phase 12 work, commit or push was performed. No automated tests or solver experiments were executed in this documentation-only step.
